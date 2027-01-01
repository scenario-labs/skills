# Port a WebGLRenderer page to WebGPURenderer and TSL

One worked example, printed in full: a snow garden at night with a stone lantern and a pond. The old
page has the four things that do not survive a renderer change: a patched `MeshStandardMaterial`,
two `ShaderMaterial`, 60,000 snowflakes moved in JavaScript, and an `EffectComposer`. The "After"
blocks below, joined in order, are the page that was measured. `G` stands for the geometry, camera
and lights of the page: a port does not touch them.

## Contents

- [Order and proof](#order-and-proof)
- [1. Freeze the old page](#1-freeze-the-old-page)
- [2. Renderer](#2-renderer)
- [3. onBeforeCompile to node slots](#3-onbeforecompile-to-node-slots)
- [4. ShaderMaterial to a node material](#4-shadermaterial-to-a-node-material)
- [5. ShaderMaterial with a vertex stage](#5-shadermaterial-with-a-vertex-stage)
- [6. JavaScript particles to compute](#6-javascript-particles-to-compute)
- [7. EffectComposer to RenderPipeline](#7-effectcomposer-to-renderpipeline)
- [Differences that are not your mistake](#differences-that-are-not-your-mistake)
- [GLSL to TSL](#glsl-to-tsl)

## Order and proof

Port one system at a time, behind a query parameter that draws only that system (`?parts=pond`).
Compare each one alone, tone mapping off, before the next. Post comes last because it hides errors
in everything below it.

```bash
node scripts/port_pair.mjs old.html new.html --root . --out captures/port \
  --case "stone:parts=stone&tone=none" --case "pond:parts=pond&tone=none" --case "all:"
```

`filled` is the share of the frame that is wrong as an area, once lines one pixel wide are removed.
`over8` counts every pixel off by more than 8 levels, silhouettes included.

| Step                                    | `filled` | `over8` | Reading                                              |
| --------------------------------------- | -------- | ------- | ---------------------------------------------------- |
| Patched stone, alone                    | 0.02%    | 2.0%    | The filled part is the snow's own shadow, see step 3 |
| Pond, alone                             | 0        | 0.08%   | Only the outline                                     |
| Flame, alone                            | 0.02%    | 0.05%   | Additive glow, blended in another color space        |
| Snowfall, alone, straight to the canvas | 3.5%     | 16%     | Every flake brighter: blending, not a bug            |
| Snowfall through post on both pages     | 0        | 0.42%   | Same positions after 180 steps                       |
| Whole page                              | 0.02%    | 0.9%    | 0 and 0.8% with the shadow kept as before            |

The fallback gave the same `filled` values, and a lower `over8` (0.3 to 0.4% for the whole page),
because it shares the old rasterizer.

The same measurement on three deliberate mistakes shows what the gate sees:

| Mistake                                 | `filled` | `over2` | Seen by eye                        |
| --------------------------------------- | -------- | ------- | ---------------------------------- |
| Bloom strength copied as is             | 24.7%    | 53%     | A little less glow. Easy to accept |
| `colorNode` built from `material.color` | 40.7%    | 66%     | Granite texture gone               |
| Vignette not flipped                    | 0.02%    | 20%     | Almost nothing                     |
| None                                    | 0.02%    | 3%      |                                    |

That is why the tool has two limits: `--max` on `filled`, and `--max2` on `over2` for faint errors
over a wide area.

## 1. Freeze the old page

A moving page cannot be compared. Before any change, give the old page fixed steps, seeded random
numbers and one state to show. Keep the seed of each system separate: here the flakes first shared
one generator with the stone texture, and drawing the parts alone changed every flake.

```js
// before and after: the state depends on the step number only
let step = 0;
for ( ; step < 180; step ++ ) fall( step * STEP );
const frame = () => { uTime.value = step * STEP; draw(); };
```

## 2. Renderer

```js
// after 1: renderer
import * as THREE from 'three/webgpu';
import { Fn, If, Loop, float, vec2, vec3, vec4, uniform, uv, color, mix, smoothstep, sin, cos, exp, atan, mod, distance, length, normalize, reflect, dot, max, pow, pow2, positionLocal, positionGeometry, positionWorld, normalLocal, modelWorldMatrix, cameraPosition, materialColor, materialRoughness, instanceIndex, instancedArray, screenUV, pass } from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';

const STEP = 1 / 60, uTime = uniform( 0 );
const renderer = new THREE.WebGPURenderer( { antialias: true } );
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
renderer.setSize( innerWidth, innerHeight );
document.body.append( renderer.domElement );
await renderer.init();                       // before the first compute() and before reading renderer.backend
```

Point `three` itself at the WebGPU build, in the import map or the bundler alias. Otherwise addons
that import `three` bring a second copy of the library.

## 3. onBeforeCompile to node slots

`onBeforeCompile` is ignored without a word. The page still draws, with the plain material.

```glsl
// before: vertex, after #include <begin_vertex>
vec3 up = normalize( ( modelMatrix * vec4( normal, 0.0 ) ).xyz );
vUp = up.y;
transformed += normal * 0.022 * smoothstep( uSnow, uSnow + 0.25, up.y );
vWorld = ( modelMatrix * vec4( position, 1.0 ) ).xyz;
// before: fragment, after #include <color_fragment>
float snow = smoothstep( uSnow, uSnow + 0.22, vUp + grain( vWorld ) * 0.09 );
diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.86, 0.9, 0.98 ), snow );
```

```js
// after 2: snow settles on upward faces
const uSnow = uniform( .55 );
const grain = Fn( ( [ p ] ) => sin( p.x.mul( 31 ).add( sin( p.z.mul( 23 ) ) ) ).mul( sin( p.z.mul( 37 ).add( sin( p.y.mul( 29 ) ) ) ) ) )
	.setLayout( { name: 'grain', type: 'float', inputs: [ { name: 'p', type: 'vec3' } ] } );

function snowy( m ) {
	const up = modelWorldMatrix.mul( vec4( normalLocal, 0 ) ).xyz.normalize().y;
	const vUp = up.toVarying(), vWorld = modelWorldMatrix.mul( vec4( positionGeometry, 1 ) ).xyz.toVarying();
	const snow = smoothstep( uSnow, uSnow.add( .22 ), vUp.add( grain( vWorld ).mul( .09 ) ) );
	m.positionNode = positionLocal.add( normalLocal.mul( .022 ).mul( smoothstep( uSnow, uSnow.add( .25 ), up ) ) );
	m.castShadowPositionNode = positionLocal;                       // keeps the shadow of the old page, see below
	m.colorNode = mix( materialColor, vec3( .86, .9, .98 ), snow );  // materialColor is color x map
	m.roughnessNode = mix( materialRoughness, .62, snow );
	m.emissiveNode = vec3( .012, .018, .035 ).mul( snow );
	return m;
}
const stone = snowy( new THREE.MeshStandardNodeMaterial( { ...G.granite(), color: 0xc9ccd2, roughness: 1 } ) );
const bamboo = snowy( new THREE.MeshStandardNodeMaterial( { color: 0x8a7440, roughness: .55 } ) );
const soil = snowy( new THREE.MeshStandardNodeMaterial( { color: 0x3b4028, roughness: .95 } ) );
```

- **A slot replaces, it does not patch.** Start from `materialColor`, `materialRoughness`,
  `materialEmissive`, or the map and the factor are lost.
- **`positionGeometry` is the attribute. `positionLocal` already contains the displacement** in
  every slot that runs after `positionNode`. A pattern that must stay on the surface reads
  `positionGeometry`.
- **The shadow follows `positionNode` now.** The old patch never reached the depth material. The new
  shadow is the more correct one. For a strict comparison set
  `castShadowPositionNode = positionLocal`: `filled` went from 0.02% to 0. Then remove the line.
- After a large displacement the normals are still those of the flat surface, as before. Recompute
  them in `normalNode` when the relief should catch light.

| GLSL chunk that was patched                      | Slot                                                                     |
| ------------------------------------------------ | ------------------------------------------------------------------------ |
| `begin_vertex`                                   | `positionNode`, for a plain mesh. Instanced, skinned, morphed: see below |
| `project_vertex`                                 | `vertexNode`, the full clip position                                     |
| `map_fragment`, `color_fragment`                 | `colorNode`                                                              |
| `roughnessmap_fragment`, `metalnessmap_fragment` | `roughnessNode`, `metalnessNode`                                         |
| `normal_fragment_maps`                           | `normalNode`, in view space                                              |
| `emissivemap_fragment`                           | `emissiveNode`                                                           |
| `aomap_fragment`                                 | `aoNode`                                                                 |
| `opaque_fragment`, `fog_fragment`                | `outputNode`, starting from `output`                                     |
| `clipping_planes_fragment`                       | `maskNode`, or `ClippingGroup`                                           |

**`positionNode` runs last, `begin_vertex` ran first.** Morph, skin and instance matrix have already
been applied, and the slot replaces their result.

- Start from `positionLocal`. With `positionGeometry`, every instance and its shadow land on the
  origin, and a skinned body goes back to its bind pose.
- An offset written in object space no longer follows the instance. On an instance scaled by 3 and
  turned by 90 degrees, `vec3( 0, .5, 0 )` moved the mesh .5 up. The old patch moved it 1.5 to the
  side. Turn and scale the offset yourself, or put it in the geometry.
- `normalLocal` is already rotated, and its length is 1. An offset along it only needs the scale:
  `normalLocal.mul( offset * scale )`.

## 4. ShaderMaterial to a node material

`ShaderMaterial` gives one console error and an invisible or black object. Use
`MeshBasicNodeMaterial` and `colorNode`. The `tonemapping_fragment` and `colorspace_fragment` lines
disappear: the renderer does both once, at the end.

```js
// after 3: the pond, a full fragment shader with a loop
const uDeep = uniform( new THREE.Color( 0x0b2630 ) ), uSky = uniform( new THREE.Color( 0x5f7db8 ) ), uFire = uniform( new THREE.Color( 0xff8a35 ) );
const uLamp = uniform( G.LAMP ), uMoon = uniform( new THREE.Vector3( - 4.5, 7, 3.2 ).normalize() );

const ripples = Fn( ( [ p ] ) => {
	const s = float( 0 ).toVar();
	Loop( 3, ( { i } ) => {
		const k = float( i );                                                     // i is an integer
		const c = vec2( sin( k.mul( 2.4 ) ).mul( .8 ), cos( k.mul( 1.9 ) ).mul( .55 ) );
		const t = mod( uTime.mul( .35 ).add( k.mul( .33 ) ), 1 ), d = distance( p, c ).sub( t.mul( 1.6 ) );
		s.addAssign( sin( d.mul( 34 ) ).mul( exp( pow2( d.mul( 7 ) ).negate() ) ).mul( t.oneMinus() ) );   // pow2, because d can be negative
	} );
	return s.add( sin( p.x.mul( 9 ).add( uTime.mul( 1.3 ) ) ).mul( sin( p.y.mul( 11 ).sub( uTime ) ) ).mul( .18 ) );
} );

const pondMaterial = new THREE.MeshBasicNodeMaterial();
pondMaterial.colorNode = Fn( () => {
	const p = positionGeometry.xy, e = .004, a = ripples( p ).toVar();
	const n = normalize( vec3( ripples( p.add( vec2( e, 0 ) ) ).sub( a ).div( e ).mul( - .045 ), 1, ripples( p.add( vec2( 0, e ) ) ).sub( a ).div( e ).mul( .045 ) ) ).toVar();
	const v = normalize( cameraPosition.sub( positionWorld ) );
	const fresnel = pow( max( dot( n, v ), 0 ).oneMinus(), 5 ).mul( .97 ).add( .03 );
	const r = reflect( v.negate(), n ).toVar(), l = max( dot( r, normalize( uLamp.sub( positionWorld ) ) ), 0 ).toVar();
	const c = mix( uDeep, uSky, fresnel ).toVar();
	c.addAssign( uFire.mul( pow( l, 60 ).mul( 3 ).add( pow( l, 8 ).mul( .22 ) ) ) );
	c.addAssign( vec3( .62, .72, 1 ).mul( pow( max( dot( r, uMoon ), 0 ), 220 ).mul( 2 ) ) );
	const q = length( p.div( vec2( 1.75, 1.3 ) ) ).toVar();
	If( q.greaterThan( .93 ), () => {                                             // the rim of ice
		c.assign( mix( c, vec3( .5, .58, .7 ), smoothstep( .93, .97, q.add( sin( atan( p.y, p.x ).mul( 23 ) ).mul( .02 ) ) ) ) );
	} );
	return c;
} )();                                                                            // the second pair of parentheses is required
```

- A uniform object of the old page becomes `uniform( value )`. Keep `uTime.value = t`. A `Color` or
  `Vector3` given to `uniform()` is read by reference, so changing the object works.
- `Fn( () => { ... } )` is a function. The slot needs its result: `Fn( () => { ... } )()`.
- Lights, shadows and fog come for free: change the class to `MeshStandardNodeMaterial` and keep the
  node.
- `fragmentNode` skips lighting, `alphaTest` and `maskNode`. Fog still applies on top: set
  `material.fog = false` when the shader has its own. `vertexNode` replaces the projection. Use them
  only for a shader that must own everything.

## 5. ShaderMaterial with a vertex stage

```js
// after 4: the flame, moved in the vertex stage, added to the picture
const flameMaterial = new THREE.MeshBasicNodeMaterial( { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide } );
{
	const y = uv().y, w = mix( .42, .05, pow( y, .8 ) ).mul( smoothstep( 0, .16, y ) );
	const d = uv().x.sub( .5 ).abs().div( max( w, .001 ) ), a = smoothstep( 1, .25, d ).mul( smoothstep( 1, .7, y ) );
	flameMaterial.positionNode = positionLocal.add( vec3( sin( uTime.mul( 7 ).add( y.mul( 5 ) ) ).mul( .014 ).mul( y ), 0, 0 ) );
	flameMaterial.colorNode = mix( vec3( 1, .28, .04 ), vec3( 1, .86, .5 ), smoothstep( .9, .1, d.add( y.mul( .5 ) ) ) ).mul( a ).mul( sin( uTime.mul( 13 ) ).mul( .3 ).add( 2.6 ) );
	flameMaterial.opacityNode = a;
}
```

Varyings need no declaration: `uv()`, `positionWorld` and any `attribute()` read in the fragment are
interpolated. Write `.toVarying()` to compute something once per vertex, and only when it is smooth
across the triangle.

## 6. JavaScript particles to compute

```js
// after 5: snowfall. The flakes buffer is x, y, z and one random number, 60,000 times
const flakes = instancedArray( G.flakes( G.FLAKES ), 'vec4' ), uStepTime = uniform( 0 );
const snowfall = Fn( () => {
	const f = flakes.element( instanceIndex ), p = f.toVar();                     // copy, change the copy, write once
	p.x.addAssign( sin( uStepTime.mul( .5 ) ).mul( .3 ).add( .35 ).add( sin( uStepTime.mul( 1.4 ).add( p.w.mul( 40 ) ) ).mul( .3 ) ).mul( STEP ) );
	p.y.subAssign( p.w.mul( .5 ).add( .45 ).mul( STEP ) );
	If( p.y.lessThan( 0 ), () => { p.y.addAssign( G.BOX.y ); } );
	If( p.x.greaterThan( G.BOX.x / 2 ), () => { p.x.subAssign( G.BOX.x ); } );
	f.assign( p );
} )().compute( G.FLAKES ).setName( 'snowfall' );

const flakeMaterial = new THREE.SpriteNodeMaterial( { transparent: true, depthWrite: false } ), at = flakes.toAttribute();
flakeMaterial.positionNode = at.xyz;
flakeMaterial.scaleNode = float( .02 );                                           // meters: gl_PointSize was .02 x height / 2 x projection / depth
flakeMaterial.colorNode = vec3( .3, .38, .58 ).add( vec3( 1, .5, .2 ).mul( .9 ).div( pow2( distance( at.xyz, uLamp ) ).mul( 5 ).add( 1 ) ) ).toVarying();
flakeMaterial.opacityNode = smoothstep( 1, .3, length( uv().sub( .5 ) ).mul( 2 ) ).mul( .8 );
const snow = new THREE.Sprite( flakeMaterial );
snow.count = G.FLAKES;                                                            // one sprite, drawn 60,000 times
snow.frustumCulled = false;                                                       // its bounding sphere is that of a single sprite
const fall = ( t ) => { uStepTime.value = t; renderer.compute( snowfall ); };
```

- `Points` draws 1-pixel points here, whatever the size. `gl_PointCoord` becomes `uv()`.
- `instancedArray`, never `attributeArray`: see the silent failures in [tsl.md](tsl.md).
- `.toAttribute()` reads the buffer as an instance attribute. It works on both backends and on
  devices without vertex storage buffers.
- Copy the seeds from the old page. Same seeds, same steps, same picture: this is the only proof
  that the motion is the same.

Cost of the whole page, ms per frame sustained, two runs at 1920 x 1080 on a shared desktop:

| Flakes                     | Old page   | WebGPU   | Fallback |
| -------------------------- | ---------- | -------- | -------- |
| 60,000                     | 1.1, 1.1   | 0.6, 0.6 | 3.8, 1.8 |
| 300,000                    | 2.3, 5.8   | 0.7, 0.6 | 4.3, 5.1 |
| Page code alone at 300,000 | 1.8 to 1.9 | 0.1      | 0.1      |

## 7. EffectComposer to RenderPipeline

```js
// after 6: scene, then bloom, then the custom pass. Tone mapping and sRGB are applied after outputNode
const scene = new THREE.Scene(), camera = G.camera();
G.lights( scene );
for ( const [ geometry, material ] of [ [ G.lantern(), stone ], [ G.stones(), stone ], [ G.fence(), bamboo ], [ G.ground(), soil ] ] ) {
	const mesh = new THREE.Mesh( geometry, material ); mesh.castShadow = mesh.receiveShadow = true; scene.add( mesh );
}
const pond = new THREE.Mesh( G.pond(), pondMaterial ); pond.rotation.x = - Math.PI / 2; pond.position.set( 1.75, .05, 1.5 );
const flame = new THREE.Mesh( G.flame(), flameMaterial ); flame.position.copy( G.LAMP ).y -= .02; flame.rotation.y = .25;
scene.add( pond, flame, snow );

const pipeline = new THREE.RenderPipeline( renderer );
const beauty = pass( scene, camera, { samples: 4 } ).getTextureNode();
const lit = beauty.add( bloom( beauty, .5 * 3, .5, .9 ) );                        // UnrealBloomPass( size, .5, .5, .9 ): strength x 3
const vUv = vec2( screenUV.x, screenUV.y.oneMinus() );                            // screenUV starts at the top, vUv at the bottom
const vignette = smoothstep( .95, .3, length( vUv.sub( vec2( .42, .52 ) ).mul( vec2( 1.25, 1 ) ) ) );
pipeline.outputNode = vec4( lit.rgb.mul( vec3( .92, .98, 1.1 ) ).mul( mix( .35, 1, vignette ) ), 1 );
const draw = () => pipeline.render();
```

- **Bloom strength times 3.** In r188 `UnrealBloomPass` multiplies its strength by 3 inside its last
  shader. `bloom()` does not. Radius and threshold carry over unchanged.
- **`screenUV` starts at the top left.** Any gradient, scanline or light position written for `vUv`
  needs `y.oneMinus()`. A centered vignette hides the mistake.
- **There is no `OutputPass`.** The pipeline adds tone mapping and sRGB. For a pass that must run
  after them (FXAA, sharpening of the final picture), set `pipeline.outputColorTransform = false`
  and call `renderOutput( node )` where they belong.
- `pass()` renders in linear half float. Anything tuned on an 8-bit sRGB target needs a second look.
- Replacing `outputNode` later needs `pipeline.needsUpdate = true`.

## Differences that are not your mistake

| Seen                                                             | Why                                                                                           | Do                                                      |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Background darker than its hex                                   | WebGPURenderer tone maps the background. WebGLRenderer does not, without a composer           | Compare with `NoToneMapping`. Then pick the color again |
| Soft transparent objects brighter, 4 to 5 levels on average here | WebGLRenderer blends on the canvas after sRGB encoding. WebGPURenderer blends in linear light | Compare through post on both. Then lower the opacity    |
| Lines one pixel wide on silhouettes                              | Another rasterizer and sample pattern                                                         | Accept: `filled` ignores them                           |
| Different shadow softness                                        | Different filters                                                                             | Compare with one hard shadow, then tune `radius`        |

## GLSL to TSL

| GLSL                                | TSL                                                      | Note                                                                                                                        |
| ----------------------------------- | -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `a * b + c`                         | `a.mul( b ).add( c )`                                    | JavaScript operators give NaN                                                                                               |
| `a < b ? x : y`                     | `select( a.lessThan( b ), x, y )`                        | `a < b` is always false                                                                                                     |
| `if ( ... ) { }`                    | `If( cond, () => { } ).ElseIf( ... ).Else( ... )`        | inside a `Fn`                                                                                                               |
| `for ( int i = 0; i < n; i ++ )`    | `Loop( n, ( { i } ) => { } )`                            | a JavaScript `for` unrolls, which is fine for small fixed counts                                                            |
| `float x = 1.0; x += y;`            | `const x = float( 1 ).toVar(); x.addAssign( y );`        |                                                                                                                             |
| `mod( a, b )`, `atan( y, x )`       | `mod( a, b )`, `atan( y, x )`                            | same order                                                                                                                  |
| `pow( x, 2.0 )` with x below 0      | `pow2( x )`                                              | undefined in both languages, right by luck on some GPUs                                                                     |
| `mix( vec3, vec3, step )`           | `mix( a, b, t )`, or `t.mix( a, b )`                     | the method takes the factor first                                                                                           |
| `texture2D( map, vUv )`             | `texture( map )`                                         | with `uv()` written out, `repeat` and `offset` are lost                                                                     |
| `gl_FragCoord.xy / size`            | `screenUV`, flipped in y                                 |                                                                                                                             |
| `gl_PointCoord`                     | `uv()` on a `Sprite`                                     |                                                                                                                             |
| `modelMatrix`, `viewMatrix`         | `modelWorldMatrix`, `cameraViewMatrix`                   |                                                                                                                             |
| `normalMatrix * normal`             | `normalView`                                             |                                                                                                                             |
| `dFdx`, `dFdy`, `fwidth`            | same names                                               | fragment only                                                                                                               |
| `discard`                           | `maskNode`, or `Discard( cond )`                         | `maskNode` cuts the shadow too. `Discard()` in `colorNode` does it only with `alphaTest`, `alphaHash` or `transparent`      |
| a long GLSL function, kept as it is | `glslFn()` and `wgslFn()`, chosen with `isWebGPUBackend` | `glslFn` runs on the fallback only, `wgslFn` on WebGPU only. The other backend draws black. In TSL, one version serves both |
| `#define`, `#ifdef`                 | a JavaScript `if` around the nodes                       | decided when the material is built                                                                                          |
