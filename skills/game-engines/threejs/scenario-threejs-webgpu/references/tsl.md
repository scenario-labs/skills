# TSL reference for three.js r188

Every name here was checked against the r188 exports, and every block marked `run` ran on WebGPU and
on the WebGL 2 fallback. Import from `three/tsl`. Classes come from `three/webgpu`, effects from
`three/addons/tsl/`.

## Contents

- [How to read TSL](#how-to-read-tsl)
- [Mistakes that give no error](#mistakes-that-give-no-error)
- [What the fallback does in silence](#what-the-fallback-does-in-silence)
- [Types and operators](#types-and-operators)
- [Functions and control flow](#functions-and-control-flow)
- [Inputs](#inputs)
- [Material slots](#material-slots)
- [Textures](#textures)
- [Storage and compute](#storage-and-compute)
- [Passes and effects](#passes-and-effects)

## How to read TSL

JavaScript runs once and builds a graph. The GPU runs the graph for every vertex, pixel or element.
So a JavaScript `for`, `if` or variable is decided at build time, and only nodes change afterwards.
Two consequences explain most mistakes:

- A `const` without `.toVar()` is a formula. It is computed where it is used, with the values of
  that moment.
- A node is an object. It is always true, never smaller than anything, and `node * 2` is NaN.

## Mistakes that give no error

`scripts/tsl_check.mjs` finds the ones marked yes in the Check column. The others need a look at the
picture.

| Seen                                                                    | Cause                                                                                     | Fix                                                                           | Check |
| ----------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- | ----- |
| A branch never changes                                                  | `if ( node )`, `node ? a : b`, `u > .3`                                                   | `If()` in a `Fn`, or `select( u.greaterThan( .3 ), a, b )`                    | yes   |
| Black or NaN color                                                      | `sin( time ) * .5`, `Math.abs( node )`                                                    | `.mul( .5 )`, `node.abs()`                                                    | yes   |
| A value changes after a later assignment                                | a formula was read after its variable changed                                             | `.toVar()` at the point where you keep the value                              | yes   |
| Two variables move together                                             | `const b = a` points at the same variable                                                 | `const b = a.toVar()`                                                         | no    |
| Early exit ignored                                                      | `return` inside `If()` in a `Fn` without a layout                                         | one result variable, or `.setLayout()`                                        | yes   |
| All particles alike                                                     | `Math.random()` inside a `Fn`                                                             | `hash( instanceIndex )`                                                       | yes   |
| Everything on element 0, or steps                                       | `instanceIndex.mul( .5 )` is integer math                                                 | `float( instanceIndex ).mul( .5 )`                                            | yes   |
| A direction or an offset drawn into a float target has no negative side | `colorNode` ends with `max( 0 )` in every material, float target or not                   | `fragmentNode = vec4( v, 0, 1 )`, an MRT attachment, or store `v * 0.5 + 0.5` | no    |
| One element reads far away                                              | `instanceIndex.sub( 1 ).max( 0 )` wraps at 0                                              | `int( instanceIndex ).sub( 1 ).max( 0 )`                                      | yes   |
| Texture ignores `repeat`                                                | `texture( map, uv() )`                                                                    | `texture( map )`                                                              | yes   |
| Map or factor lost                                                      | `colorNode = color( ... )` replaces color x map                                           | start from `materialColor`                                                    | no    |
| Pattern slides over a moving surface                                    | `positionLocal` already holds the displacement                                            | `positionGeometry`                                                            | no    |
| Picture upside down in one effect                                       | `screenUV` starts at the top                                                              | `screenUV.y.oneMinus()`                                                       | no    |
| New node has no effect                                                  | the material was already built                                                            | `material.needsUpdate = true`                                                 | no    |
| Object vanishes                                                         | `screenUV` or `Discard()` used in `positionNode`                                          | move it to `colorNode` or `maskNode`                                          | no    |
| Freeze when many objects appear                                         | one material each, one build each                                                         | one shared material, `uniform().onObjectUpdate()`                             | no    |
| Hundreds of buffer writes per frame                                     | an animated `uniform()` is written once per mesh that reads it                            | `uniform( 0 ).setGroup( renderGroup )` when all meshes share the value        | no    |
| A computed `StorageTexture` keeps its first picture when small          | a classic material is not refreshed after `compute()`, so its mips stay old               | `colorNode = texture( map )`, or `generateMipmaps = false`                    | no    |
| `static` gains nothing, `BundleGroup` little                            | one node on the material: each object is updated again in each frame, inside a bundle too | classic properties (`map`, `color`) when the node only repeats them           | no    |

## What the fallback does in silence

The fallback runs a kernel as a vertex shader with transform feedback. One run writes one element:
its own.

| Code                                                    | WebGPU                | Fallback                                     | Fix                                                            |
| ------------------------------------------------------- | --------------------- | -------------------------------------------- | -------------------------------------------------------------- |
| Kernel over `attributeArray()`                          | 1, 2, 3, 4            | 1, 1, 1, 1: every run is number 0            | `instancedArray()`, for meshes too                             |
| `buffer.element( other ).assign()`                      | writes there          | writes its own element                       | turn it around: each element gathers                           |
| Read `buffer.element( other )`                          | reads it              | reads its own, or 0 in a material            | `.setPBO( true )` on the buffer                                |
| 5 buffers in one kernel, read or written                | fine up to 8          | all stay 0, one browser warning              | `.setPBO( true )` on those only read, pack in `vec4`, or split |
| Two writes to one element of a `.setPBO( true )` buffer | both count            | only the last: `+ 1` then `+ 10` gives 10    | work in a `.toVar()`, write once                               |
| Barriers                                                | wait                  | nothing happens                              | harmless                                                       |
| `geometry.setIndirect()`                                | GPU decides the count | ignored: everything is drawn                 | gate                                                           |
| Atomics, structs in storage                             | fine                  | shader error, zeros                          | gate, and design another way                                   |
| `storageTexture()`, `workgroupArray()`, subgroups       | fine                  | throws or logs an error                      | gate                                                           |
| A shader fails                                          | error, object missing | error, and the object wears another material | read the first console error                                   |

Gate once, after `init()`, in plain JavaScript:

```js
// run: gate
const full = renderer.backend.isWebGPUBackend === true;       // false on the fallback
const COUNT = full ? 200000 : 45000;
let closing = false;                                          // set to true before your own renderer.dispose()
renderer.backend.device?.lost.then( ( info ) => { if ( ! closing ) document.body.dataset.gpu = `lost: ${ info.message }`; } );   // Safari on iPhone: onDeviceLost stays silent there
```

There is a third configuration: WebGPU in compatibility mode, on older Android devices, where
`renderer.backend.compatibilityMode` is true. A vertex shader may then have no storage buffer at
all. Read compute results with `.toAttribute()`, which needs none.

## Types and operators

```js
// run: types
const a = float( 1 ), b = vec3( 1, .5, 0 ), c = color( 0xff8a35 ), i = int( 3 ), j = uint( 7 ), k = ivec3( 1, 2, 3 ), m = mat3( 1, 0, 0, 0, 1, 0, 0, 0, 1 );   // color( 0x... ) and color( '#...' ) convert from sRGB. color( r, g, b ) with three numbers and vec3() do not
const sum = a.add( 2 ).sub( .5 ).mul( 3 ).div( 2 ).negate().abs();
const packed = vec4( b.zyx, a ), part = packed.xy.add( packed.zw );
const test = sum.greaterThan( 1 ).and( b.x.lessThanEqual( 1 ) ).or( j.equal( 7 ).not() );
const value = select( test, sum, 0 ).toVar();                 // both sides are computed
const whole = i.mod( 2 ).add( int( j.shiftRight( 1 ) ) ).add( k.y );
material.colorNode = m.mul( b ).mul( value.mul( .1 ) ).add( c.mul( .5 ) ).mul( part.x ).add( float( whole ).mul( .01 ) ).saturate();
```

- **Math:**
  `sin cos tan asin acos atan pow pow2 pow3 sqrt inverseSqrt exp log2 abs sign floor ceil round fract mod min max clamp saturate mix step smoothstep oneMinus reciprocal remap remapClamp length lengthSq distance dot cross normalize reflect refract dFdx dFdy fwidth`.
  Constants: `PI`, `TWO_PI`, `HALF_PI`.
- **Order of arguments:** as a function, GLSL order: `mix( a, b, t )`, `smoothstep( low, high, x )`,
  `step( edge, x )`. As a method, the value comes first: `t.mix( a, b )`,
  `x.smoothstep( low, high )`.
- **Conversions:** `.toFloat() .toInt() .toUint() .toVec3() .toColor()`. A plain number next to an
  integer node becomes an integer: write `float( i ).mul( .1 )`.
- **Random and noise:** `hash( seed )` 0 to 1, `rand( vec2 )`, `mx_noise_float( p )` about -1 to 1,
  `mx_noise_vec3`, `mx_fractal_noise_float( p, octaves )`, `mx_worley_noise_float( p )`,
  `triNoise3D( p, speed, time )`. Addons: `curlNoise` in `tsl/math/curlNoise.js`, `voronoi2d` in
  `tsl/math/voronoiNoise.js`.
- **Waves over time:** `oscSine()`, `oscTriangle()`, `oscSawtooth()`, 0 to 1.

## Functions and control flow

```js
// run: functions
const uLimit = uniform( .8 );
const height = Fn( ( [ p, gain ] ) => {                       // with a layout: one native function, early return allowed
	If( p.y.lessThan( 0 ), () => { return float( 0 ); } );
	return sin( p.x.mul( 5 ) ).mul( gain );
} ).setLayout( { name: 'height', type: 'float', inputs: [ { name: 'p', type: 'vec3' }, { name: 'gain', type: 'float' } ] } );

material.colorNode = Fn( () => {                              // without a layout: collect in a variable, return once
	const total = float( 0 ).toVar();
	Loop( { start: int( 0 ), end: int( 8 ), type: 'int', condition: '<' }, ( { i } ) => {
		If( i.equal( 6 ), () => { Break(); } );
		total.addAssign( height( positionLocal.add( float( i ).mul( .1 ) ), .2 ).abs() );
	} );
	If( total.greaterThan( uLimit ), () => { total.assign( uLimit ); } )
		.ElseIf( total.lessThan( .1 ), () => { total.assign( .1 ); } )
		.Else( () => { total.mulAssign( .9 ); } );
	Discard( uv().x.lessThan( .01 ) );
	return vec3( total );
} )();                                                        // called: the slot needs the result
```

- `Loop( n, ( { i } ) => { } )`, `Loop( w, h, ( { i, j } ) => { } )`,
  `Loop( condition, () => { } )`, `Break()`, `Continue()`.
- `Switch( k ).Case( 0, 1, f ).Case( 2, g ).Default( h )`.
- Assignments: `.assign() .addAssign() .subAssign() .mulAssign() .divAssign()`, on a whole variable
  or one part: `p.y.assign( 0 )`. They work on `.toVar()` variables and storage elements, never on
  `uv()`, attributes or uniforms.
- A plain JavaScript function that returns nodes is fine for small helpers. It is copied at each
  call. A `Fn` with a layout is written once.

## Inputs

```js
// run: inputs
const uTint = uniform( new THREE.Color( 0xd8c49a ) ).onObjectUpdate( ( { object }, self ) => { if ( object.userData.tint ) self.value.copy( object.userData.tint ); } );   // one material, one color per object
const uList = uniformArray( [ new THREE.Vector4( 1, 0, 0, 1 ), new THREE.Vector4( 0, 1, 0, 1 ) ], 'vec4' );
const up = normalWorld.y.toVarying(), near = vertexStage( positionView.z.negate() );      // computed per vertex, then interpolated
const facing = dot( normalView, positionViewDirection ).saturate();
material.colorNode = mix( uTint, uList.element( int( time.mod( 2 ) ) ).rgb, up.mul( .2 ).saturate() ).mul( facing ).mul( smoothstep( 90, 1, near ) );
mesh.userData.tint = new THREE.Color( 0x7aa0d8 );
```

- **Position:** `positionGeometry` (attribute), `positionLocal` (after `positionNode`),
  `positionWorld`, `positionView`, `positionViewDirection`. **Normal:** `normalGeometry`,
  `normalLocal`, `normalView`, `normalWorld`, `faceDirection`.
- **Matrices:** `modelWorldMatrix`, `modelViewMatrix`, `cameraViewMatrix`, `cameraProjectionMatrix`,
  `cameraWorldMatrix`. **Camera:** `cameraPosition`, `cameraNear`, `cameraFar`.
- **Screen:** `screenUV`, `screenCoordinate`, `screenSize`, `viewportLinearDepth`,
  `viewportSharedTexture()`, `viewportDepthTexture()`.
- **Mesh:** `uv()`, `uv( 1 )`, `attribute( 'name', 'float' )`, `vertexColor()`, `instanceIndex`,
  `vertexIndex`, `instanceColor`.
- **Time:** `time`, `deltaTime`. For anything simulated use your own `uniform` and fixed steps, or a
  hidden tab makes it jump.
- **Written in `positionNode`, read in `colorNode`:** `varyingProperty( 'vec3', 'vLight' )`.

## Material slots

| Slot                                                                                 | Start from                                             | Note                                                                                                            |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------- |
| `positionNode`                                                                       | `positionLocal`                                        | last word: after morph, skin and instance matrix. Also moves the shadow, unless `castShadowPositionNode` is set |
| `vertexNode`                                                                         |                                                        | replaces the clip position                                                                                      |
| `normalNode`                                                                         | `normalView`                                           | view space. `normalMap( texture( n ) )`, `bumpMap( height )`                                                    |
| `colorNode`                                                                          | `materialColor`                                        | color x map                                                                                                     |
| `opacityNode`                                                                        | `materialOpacity`                                      | needs `transparent = true`                                                                                      |
| `alphaTestNode`, `maskNode`                                                          |                                                        | cut out. `maskNode` is true where the surface stays, and cuts the shadow too. `opacityNode` never does          |
| `roughnessNode`, `metalnessNode`, `aoNode`                                           | `materialRoughness`, `materialMetalness`, `materialAO` |                                                                                                                 |
| `emissiveNode`                                                                       | `materialEmissive`                                     |                                                                                                                 |
| `envNode`                                                                            |                                                        | environment for one material                                                                                    |
| `sheenNode`, `clearcoatNode`, `iridescenceNode`, `transmissionNode`, `thicknessNode` |                                                        | on `MeshPhysicalNodeMaterial`                                                                                   |
| `outputNode`                                                                         | `output`                                               | after lighting, before tone mapping: custom fog, dither                                                         |
| `fragmentNode`                                                                       |                                                        | replaces light, `alphaTest` and `maskNode`. Fog still applies: `material.fog = false` stops it                  |
| `scaleNode`, `rotationNode`, `sizeNode`                                              |                                                        | sprites and points                                                                                              |
| `scene.fogNode`, `scene.backgroundNode`, `scene.environmentNode`                     |                                                        | `fog( color, rangeFogFactor( near, far ) )`, `densityFogFactor( d )`                                            |

A normal given in world space needs the view matrix first:
`cameraViewMatrix.mul( vec4( n, 0 ) ).xyz.normalize()`. On a double-sided surface add
`.mul( faceDirection )`.

## Textures

```js
// run: textures
map.repeat.set( 3, 1 );
const base = texture( map );                                  // repeat and offset apply
const soft = texture( map, uv().mul( 2 ) ).level( 2 ), same = base.sample( uv().add( .1 ) );
const raw = textureLoad( map, ivec2( 4, 4 ) );                // one texel, no filter
const bump = triplanarTexture( texture( map ), null, null, float( .5 ) );
material.colorNode = base.rgb.add( soft.rgb ).add( same.rgb ).add( raw.rgb ).add( bump.rgb ).div( 5 );
material.normalNode = bumpMap( texture( map ).r.mul( .02 ) );
```

`texture( map )` reads `map.colorSpace`: set sRGB on color maps only. `cubeTexture()`, `texture3D()`
and `textureSize()` exist too. In a loop or an `If()`, give the level: `.level( 0 )` or
`.grad( dx, dy )`.

## Storage and compute

- `instancedArray( count or typed array, 'vec4' )`: `.element( i )`, `.toAttribute()`,
  `.setPBO( true )`, `.toAtomic()`, `.setName( 'x' )`. `.value` is the buffer attribute. Prefer
  `vec4`: a `vec3` array is padded to 16 bytes on WebGPU anyway.
- `Fn( ... )().compute( count )`, `.computeKernel( [ 8, 8 ] )` with the size given at dispatch,
  `.setName( 'x' )` for the inspector. `kernel.count = n` changes the count without a rebuild.
- `renderer.compute( kernel )` or `renderer.compute( [ a, b, c ] )`: one pass, in order.
- WebGPU only: `atomicAdd atomicSub atomicMax atomicMin atomicLoad atomicStore atomicExchange`,
  `storageTexture()` with `textureStore()`, `workgroupArray()`, `struct()` in storage.
- `storage( attribute, 'vec4' ).toReadOnly()` wraps an existing `StorageBufferAttribute`. Read-only
  is required for vertex and index data read in a vertex shader.

Recipes with full code: [compute.md](compute.md).

## Passes and effects

```js
// run: passes
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { vignette } from 'three/addons/tsl/display/CRT.js';

const pipeline = new THREE.RenderPipeline( renderer ), scenePass = pass( scene, camera, { samples: 4 } );
scenePass.setMRT( mrt( { output, emissive, normal: normalView } ) );
const beauty = scenePass.getTextureNode( 'output' ), glow = bloom( scenePass.getTextureNode( 'emissive' ), .8, .5, 0 );   // only what emits glows
const graded = beauty.rgb.add( glow.rgb ).mul( vignette( vec3( 1 ), float( .35 ), float( .6 ) ) );
pipeline.outputNode = vec4( graded, 1 );
await scenePass.compileAsync( renderer );
pipeline.render();
```

`pass()` takes a depth texture too: `scenePass.getTextureNode( 'depth' )`,
`scenePass.getLinearDepthNode()`. Effects in `three/addons/tsl/display/`: `ao` (GTAONode), `ssr`,
`ssgi`, `dof` (DepthOfFieldNode), `traa`, `fxaa`, `smaa`, `motionBlur`, `godrays`, `outline`,
`lut3D`, `film`, `chromaticAberration`, `gaussianBlur`, `denoise`, `vignette` and `scanlines` (CRT).
Which effect, in which order: `scenario-threejs-post-cameras`.
