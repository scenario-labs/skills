# Compute recipes for three.js r188

Each block marked `run` ran on WebGPU and on the WebGL 2 fallback. They assume `renderer` after
`await renderer.init()`, `scene`, `camera`, and the imports of [tsl.md](tsl.md).

## Contents

- [Pick the pattern](#pick-the-pattern)
- [Fixed steps](#fixed-steps)
- [Neighbors on a mesh: cloth](#neighbors-on-a-mesh-cloth)
- [Neighbors in space: a grid](#neighbors-in-space-a-grid)
- [A reduced version for the fallback](#a-reduced-version-for-the-fallback)
- [Drawing the result](#drawing-the-result)
- [Warm up](#warm-up)
- [Release](#release)
- [Check and time](#check-and-time)

## Pick the pattern

| Each element needs                                     | Pattern                                                                         | Fallback                           |
| ------------------------------------------------------ | ------------------------------------------------------------------------------- | ---------------------------------- |
| Only itself, time, a few uniforms                      | one buffer, one kernel. Full code in [port.md](port.md), step 6                 | same code                          |
| Fixed neighbors: cloth, rope, ripples                  | one kernel reads positions and writes velocities, the next one moves the points | same code, with `.setPBO( true )`  |
| Neighbors that change: flocks, crowds, fluids          | write into a grid with atomics, blur it, read it back                           | not possible: another design       |
| A number for the whole set: how many are alive, bounds | atomics, then a small readback                                                  | count in JavaScript, or do without |

For elements that only need themselves, a frame took 0.6 ms in compute and 1.5 to 2.1 in JavaScript
at 30,000, then 1.0 and 11 at 300,000. Elements that read each other belong in compute at any count.

## Fixed steps

A simulation tied to the frame time runs differently at 60 and 120 Hz, and breaks after a hidden
tab.

```js
// run: steps
const uTime = uniform( 0 ), STEP = 1 / 60;
const heat = instancedArray( 4096, 'float' ), kernels = [ Fn( () => {
	const h = heat.element( instanceIndex ); h.assign( h.mul( .98 ).add( hash( instanceIndex.add( uint( uTime.mul( 60 ) ) ) ).mul( .02 ) ) );
} )().compute( 4096 ).setName( 'heat' ) ];
let debt = 0, last = 0, ticks = 0;
const advance = () => { uTime.value = ticks ++ * STEP; renderer.compute( kernels ); };
const onFrame = ( now ) => {                                        // the callback of setAnimationLoop
	debt = Math.min( debt + ( last ? ( now - last ) / 1000 : 0 ), 3 * STEP ); last = now;                  // never more than 3 steps to catch up
	while ( debt >= STEP - 1e-6 ) { advance(); debt -= STEP; }
	renderer.render( scene, camera );
};
for ( let i = 0; i < 600; i ++ ) { advance(); if ( i % 120 === 119 ) await renderer.getArrayBufferAsync( heat.value, null, 0, 16 ); }   // start in the middle of the action
onFrame( 0 ); onFrame( 17 );
```

- **One array, one pass.** 21 kernels took 0.42 ms as 21 calls of `renderer.compute()`, and 0.10 ms
  as one array. Same result. No gain on the fallback.
- **A uniform has one value for the whole array.** Two kernels that need two values need two calls,
  or two uniforms.
- **Simulate ahead before the first frame**, so the page opens on a formed shape. Wait for the GPU
  every 120 steps with a small readback. Without it, one capture of 200,000 birds came out empty,
  without an error, after 1,560 queued steps.

## Neighbors on a mesh: cloth

A door curtain of 37 x 49 points, pinned at the top, in gusts of wind. Two kernels: the first reads
all positions and writes only velocities, the second moves. No buffer is read and written by
neighbors in the same kernel, so there is no race and no second copy to swap.

```js
// run: cloth
const C = 37, R = 49, N = C * R, W = .86, H = 1.12, DX = W / ( C - 1 ), DY = H / ( R - 1 ), SUB = 10, DT = 1 / 60 / SUB, uT = uniform( 0 );
const seed = new Float32Array( N * 4 ), uvs = new Float32Array( N * 2 ), index = [];
for ( let r = 0; r < R; r ++ ) for ( let c = 0; c < C; c ++ ) {
	const i = r * C + c, u = c / ( C - 1 );
	seed.set( [ u * W * .93 - .4, 2.1 - r * DY, 1.2 + Math.sin( u * Math.PI * 5 ) * .022, 0 ], i * 4 ); uvs.set( [ u, 1 - r / ( R - 1 ) ], i * 2 );   // hung 7% narrower than it is: it makes folds
	if ( c < C - 1 && r < R - 1 ) index.push( i, i + C, i + 1, i + 1, i + C, i + C + 1 );
}
const pos = instancedArray( seed, 'vec4' ).setPBO( true ), vel = instancedArray( N, 'vec4' ), pin = instancedArray( seed.slice(), 'vec4' ).setPBO( true );

const cell = ( i ) => { const k = int( i ); return { k, c: k.mod( C ), r: k.div( C ) }; };
const near = ( { k, c, r }, dc, dr ) => {                            // outside the cloth: the point itself, so no force
	const x = c.add( dc ), y = r.add( dr ), ok = x.greaterThanEqual( 0 ).and( x.lessThan( C ) ).and( y.greaterThanEqual( 0 ) ).and( y.lessThan( R ) );
	return pos.element( select( ok, k.add( dc + dr * C ), k ) ).xyz;
};
const LINKS = [ [ 1, 0 ], [ - 1, 0 ], [ 0, 1 ], [ 0, - 1 ], [ 1, 1 ], [ - 1, - 1 ], [ 1, - 1 ], [ - 1, 1 ], [ 2, 0 ], [ - 2, 0 ], [ 0, 2 ], [ 0, - 2 ] ];

const forces = Fn( () => {
	const me = cell( instanceIndex ), p = pos.element( instanceIndex ).xyz.toVar(), v = vel.element( instanceIndex ).xyz.toVar(), f = vec3( 0, - 9.81, 0 ).toVar();
	for ( const [ dc, dr ] of LINKS ) {                               // a JavaScript loop: 12 springs written out in the kernel
		const rest = Math.hypot( dc * DX, dr * DY ), k = Math.max( Math.abs( dc ), Math.abs( dr ) ) === 2 ? 500 : dc && dr ? 5200 : 26000;      // bend, shear, stretch
		const d = near( me, dc, dr ).sub( p ).toVar(), l = length( d ).toVar();
		f.addAssign( d.mul( select( l.greaterThan( 1e-5 ), l.sub( rest ).div( l.max( 1e-5 ) ).mul( k ), 0 ) ) );
	}
	const n = cross( near( me, 1, 0 ).sub( near( me, - 1, 0 ) ), near( me, 0, 1 ).sub( near( me, 0, - 1 ) ) ).add( vec3( 0, 0, 1e-7 ) ).normalize();
	const gust = mx_noise_float( vec3( p.x.mul( .9 ).sub( uT.mul( 1.1 ) ), p.y.mul( .8 ), uT.mul( .45 ) ) );
	const wind = vec3( .5, .1, 2.6 ).mul( gust.mul( 1.5 ).add( .45 ) );
	f.addAssign( n.mul( dot( n, wind.sub( v ) ) ).mul( 7 ) );         // wind pushes along the normal: this gives the billow
	v.addAssign( f.mul( DT ) ); v.mulAssign( .9965 );
	vel.element( instanceIndex ).assign( vec4( select( me.r.equal( 0 ), vec3( 0 ), v ), 0 ) );
} )().compute( N ).setName( 'cloth forces' );

const move = Fn( () => {                                             // the tether: never farther from the rod than the cloth is long
	const me = cell( instanceIndex ), p = pos.element( instanceIndex ), v = vel.element( instanceIndex ), sewn = pin.element( me.c ).xyz;
	const d = p.xyz.add( v.xyz.mul( DT ) ).sub( sewn ).toVar(), reach = float( me.r ).mul( DY * 1.004 );
	const next = sewn.add( d.mul( min( 1, reach.div( length( d ).max( 1e-5 ) ) ) ) ).toVar();
	v.assign( vec4( next.sub( p.xyz ).div( DT ), 0 ) ); p.assign( vec4( next, 0 ) );
} )().compute( N ).setName( 'cloth move' );

const frame = Array( SUB ).fill( [ forces, move ] ).flat();
for ( let t = 0; t < 120; t ++ ) { uT.value = t / 60; renderer.compute( frame ); }

const g = new THREE.BufferGeometry();
g.setAttribute( 'position', new THREE.BufferAttribute( new Float32Array( N * 3 ), 3 ) ); g.setAttribute( 'uv', new THREE.BufferAttribute( uvs, 2 ) ); g.setIndex( index );
const silk = new THREE.MeshPhysicalNodeMaterial( { color: 0x14275c, side: THREE.DoubleSide, roughness: .62, sheen: 1, sheenRoughness: .35 } ), here = cell( vertexIndex );
silk.positionNode = pos.element( vertexIndex ).xyz;
const nW = cross( near( here, 0, 1 ).sub( near( here, 0, - 1 ) ), near( here, 1, 0 ).sub( near( here, - 1, 0 ) ) ).normalize().toVarying();
silk.normalNode = cameraViewMatrix.mul( vec4( nW.normalize(), 0 ) ).xyz.normalize().mul( faceDirection );
const cloth = new THREE.Mesh( g, silk ); cloth.frustumCulled = false; cloth.castShadow = true; scene.add( cloth );

const result = async () => {                                         // the numbers to look at: finite, moved, not stretched
	const a = new Float32Array( await renderer.getArrayBufferAsync( pos.value ) ); let low = 9, side = 0;
	for ( let i = 0; i < N; i ++ ) { low = Math.min( low, a[ i * 4 + 1 ] ); side = Math.max( side, Math.abs( a[ i * 4 + 2 ] - 1.2 ) ); }
	return { finite: a.every( Number.isFinite ), low: + low.toFixed( 3 ), billow: + side.toFixed( 3 ), limit: 2.1 - H * 1.004 };
};
```

- Springs alone cannot hold this curtain. With 49 rows, the top spring carries 48 points: it
  stretched by 60% at 10 steps per frame. The tether costs one read and holds each column at 1.004
  times its length. A single row can still stretch, 13% at worst here.
- Stiffness is limited by the step: above about `1 / DT²` divided by the number of links, it
  explodes. Add steps before you add stiffness.
- Normals come from the same buffer, in the vertex shader. Without them a moving cloth is lit like a
  flat sheet.
- The panel with a printed crest, a lantern behind and 5,439 points ran at 0.7 to 0.8 ms per frame
  on WebGPU, with 21 kernels per frame.

## Neighbors in space: a grid

For birds, fish, crowds or fluid. Comparing each element with all others is out of reach at 200,000.
A grid turns "who is near me" into eight reads.

```js
// run: grid
const COUNT = 20000, CELL = 4, D = 32, CELLS = D ** 3, FIX = 256, DT = 1 / 60, full = renderer.backend.isWebGPUBackend === true;
const uMin = uniform( new THREE.Vector3( - D * CELL / 2, - D * CELL / 2, - D * CELL / 2 ) ), uT = uniform( 0 );
const p0 = new Float32Array( COUNT * 4 ), v0 = new Float32Array( COUNT * 4 );
for ( let i = 0; i < COUNT; i ++ ) { const a = i * 2.399963, z = 1 - 2 * ( i + .5 ) / COUNT, q = Math.sqrt( 1 - z * z ), r = 24 * Math.cbrt( ( i * .618034 ) % 1 ); p0.set( [ r * q * Math.cos( a ), r * z * .5, r * q * Math.sin( a ), ( i * .7548777 ) % 1 ], i * 4 ); v0.set( [ 12, 0, 4, 0 ], i * 4 ); }
const pos = instancedArray( p0, 'vec4' ), vel = instancedArray( v0, 'vec4' ), kernels = [];
const at = ( c ) => { const q = c.clamp( ivec3( 0 ), ivec3( D - 1 ) ); return q.x.add( q.y.mul( D ) ).add( q.z.mul( D * D ) ); };
let field;

if ( full ) {
	const sums = instancedArray( CELLS * 4, 'int' ).toAtomic(), raw = instancedArray( CELLS, 'vec4' ); field = instancedArray( CELLS, 'vec4' );
	kernels.push( Fn( () => {                                          // 1. each bird adds its velocity and itself to its cell
		const p = pos.element( instanceIndex ).xyz, v = vel.element( instanceIndex ).xyz.toVar(), c = at( ivec3( p.sub( uMin ).div( CELL ).floor() ) ).mul( 4 ).toVar();
		[ v.x, v.y, v.z, 1 ].forEach( ( n, k ) => atomicAdd( sums.element( c.add( k ) ), int( float( n ).mul( FIX ) ) ) );   // atomics are integers: 1/256 steps
	} )().compute( COUNT ).setName( 'birds to grid' ) );
	kernels.push( Fn( () => {                                          // 2. back to floats. The exchange also clears the cell for the next step
		const c = int( instanceIndex ).mul( 4 ).toVar(), take = ( k ) => float( atomicExchange( sums.element( c.add( k ) ), int( 0 ) ) ).div( FIX );
		raw.element( instanceIndex ).assign( vec4( take( 0 ), take( 1 ), take( 2 ), take( 3 ) ) );
	} )().compute( CELLS ).setName( 'grid to float' ) );
	kernels.push( Fn( () => {                                          // 3. blur over 27 cells: mean velocity, birds per cell
		const i = int( instanceIndex ).toVar(), c = ivec3( i.mod( D ), i.div( D ).mod( D ), i.div( D * D ) ).toVar(), s = vec4( 0 ).toVar();
		for ( let z = - 1; z <= 1; z ++ ) for ( let y = - 1; y <= 1; y ++ ) for ( let x = - 1; x <= 1; x ++ ) s.addAssign( raw.element( at( c.add( ivec3( x, y, z ) ) ) ).mul( ( 2 - Math.abs( x ) ) * ( 2 - Math.abs( y ) ) * ( 2 - Math.abs( z ) ) / 64 ) );
		field.element( instanceIndex ).assign( vec4( s.xyz.div( s.w.max( .001 ) ), s.w ) );
	} )().compute( CELLS ).setName( 'grid blur' ) );
}
const read = ( p ) => {                                              // smooth read between 8 cells
	const g = p.sub( uMin ).div( CELL ).sub( .5 ).toVar(), b = ivec3( g.floor() ).toVar(), f = g.fract().toVar(), s = vec4( 0 ).toVar();
	for ( let k = 0; k < 8; k ++ ) { const o = [ k & 1, k >> 1 & 1, k >> 2 ]; s.addAssign( field.element( at( b.add( ivec3( ...o ) ) ) ).mul( o[ 0 ] ? f.x : f.x.oneMinus() ).mul( o[ 1 ] ? f.y : f.y.oneMinus() ).mul( o[ 2 ] ? f.z : f.z.oneMinus() ) ); }
	return s;
};
kernels.push( Fn( () => {                                            // 4. the birds
	const P = pos.element( instanceIndex ), V = vel.element( instanceIndex ), p = P.xyz.toVar(), v = V.xyz.toVar(), a = vec3( 0 ).toVar();
	a.addAssign( vec3( sin( p.z.mul( .11 ).add( uT ) ), cos( p.x.mul( .13 ) ).mul( .5 ), sin( p.y.mul( .12 ).sub( uT ) ) ).mul( 9 ) );         // a slow swirl
	if ( full ) { const n = read( p ).toVar(), dx = read( p.add( vec3( CELL, 0, 0 ) ) ).w, dy = read( p.add( vec3( 0, CELL, 0 ) ) ).w, dz = read( p.add( vec3( 0, 0, CELL ) ) ).w;
		a.addAssign( n.xyz.sub( v ).mul( 2.1 ) );                      // fly like the neighbors
		a.subAssign( vec3( dx, dy, dz ).sub( n.w ).mul( .5 ) );        // away from the crowd
		a.subAssign( p.mul( .5 ) );                                      // home: keeps them inside the grid
	} else { const seat = vec3( sin( P.w.mul( 397 ).add( uT.mul( .3 ) ) ), sin( P.w.mul( 911 ) ).mul( .5 ), cos( P.w.mul( 397 ).add( uT.mul( .3 ) ) ) ).mul( hash( instanceIndex ).pow( .42 ).mul( 26 ) ); a.addAssign( seat.sub( p ).mul( 1.6 ) ); }
	v.addAssign( a.mul( DT ) ); const s = length( v ).max( .01 ).toVar(); v.mulAssign( clamp( s, 9, 20 ).div( s ) );
	P.assign( vec4( p.add( v.mul( DT ) ), P.w ) ); V.assign( vec4( v, 0 ) );
} )().compute( COUNT ).setName( 'birds' ) );
for ( let t = 0; t < 240; t ++ ) { uT.value = t / 60; renderer.compute( kernels ); }

const result = async () => {                                         // finite, together, and flying the same way as the cloud turns
	const a = new Float32Array( await renderer.getArrayBufferAsync( pos.value ) ); let far = 0; for ( let i = 0; i < COUNT; i ++ ) far = Math.max( far, Math.hypot( a[ i * 4 ], a[ i * 4 + 1 ], a[ i * 4 + 2 ] ) );
	return { full, finite: a.every( Number.isFinite ), farthest: + far.toFixed( 1 ) };
};
```

- `if ( full )` is a JavaScript value: the kernel is built with one branch or the other. That is the
  right use of `if`.
- Cell size is about the distance at which birds react. Smaller cells give streaks, larger ones a
  fog that moves as one.
- Fixed point 256: 32-bit sums overflow above 8,000,000 units per cell. At speed 21 that is about
  390,000 birds in one cell.
- To pack a flock without collapse, compare the density with a rest density: push out above it, pull
  in slightly below it. This makes the dark folds of a real murmuration. A plain repulsion gives an
  even cloud.
- 200,000 birds, 112,896 cells, five kernels, with a lit coast, shadows, a mirror and bloom at 1920
  x 1080: 2 to 5 ms sustained, 2.5 to 3.5 ms of GPU.

## A reduced version for the fallback

The same page without atomics is a design task. Decide what the viewer must still see, then find a
rule where each element needs only itself.

| Full version                    | Reduced version that kept the picture                                                        |
| ------------------------------- | -------------------------------------------------------------------------------------------- |
| Birds read their neighbors      | Each bird follows a seat inside the moving shape. The shape is 7 uniforms, set in JavaScript |
| 200,000 birds of 0.72 m         | 45,000 birds of 1.25 m. Same dark mass in the sky: the covered area is what counts           |
| Water mirror at 0.6 of the size | 0.4                                                                                          |
| Pixel ratio up to 2             | up to 1.5                                                                                    |

Judge the reduced version alone, as if the other did not exist. A thin copy of the full one is a
failure even when it runs.

## Drawing the result

| Drawn as     | How                                                                | Note                                                      |
| ------------ | ------------------------------------------------------------------ | --------------------------------------------------------- |
| Soft dots    | `Sprite` + `SpriteNodeMaterial`, `sprite.count = n`                | `scaleNode` in meters                                     |
| Small meshes | `Mesh` + `mesh.count = n`, position built from `pos.toAttribute()` | 6 triangles make a bird, 1.2 million triangles at 200,000 |
| One surface  | `pos.element( vertexIndex )`                                       | the buffer needs `.setPBO( true )` for the fallback       |

Always set `frustumCulled = false`, or a correct `boundingSphere`: three.js does not know where the
GPU moved things. The count of a `Mesh` can change each frame with `mesh.count`.

## Warm up

The first frame builds every shader. `renderer.compileAsync( scene, camera )` prepares the scene for
the canvas. When the page draws through `pass()`, that is the wrong target, and the frame builds
again.

```js
// run: warm
import { bloom } from 'three/addons/tsl/display/BloomNode.js';

const pipeline = new THREE.RenderPipeline( renderer ), scenePass = pass( scene, camera );
pipeline.outputNode = scenePass.getTextureNode().add( bloom( scenePass.getTextureNode(), .6, .4, 1 ) );
await scenePass.compileAsync( renderer );                            // same target and same outputs as the real pass
pipeline.render();                                                   // hidden behind the loading screen: shadow maps, mirrors, bloom
```

First visible frame of the coast page, in ms, two runs each with a new browser:

| Warm-up                                       | WebGPU   | Fallback     |
| --------------------------------------------- | -------- | ------------ |
| None                                          | 176, 137 | 4,946, 4,912 |
| `renderer.compileAsync( scene, camera )`      | 93, 104  | 447, 223     |
| `scenePass.compileAsync( renderer )`          | 19, 28   | 1,995, 861   |
| The same, then one hidden `pipeline.render()` | 2, 2     | 4, 3         |

The work still takes time, up to 3 s on the fallback: show a loading state.

- **Kernels need their own.**
  `await renderer.compileComputeAsync( kernels, ( e ) => show( e.loaded / e.total ) )` builds them
  without blocking the page. The first `compute()` then builds nothing.
- **Both `compileAsync()` calls skip what is hidden or out of view.** An explosion with
  `visible = false`, or a room behind the camera, still freezes the page the first time it appears.
  `warmUp()` of `scenario-threejs-performance` shows everything for one hidden frame.

## Release

```js
// run: release
const cloud = instancedArray( 10000, 'vec4' ), drift = Fn( () => { cloud.element( instanceIndex ).x.addAssign( .1 ); } )().compute( 10000 ), used = () => renderer.info.memory.storageAttributesSize;
renderer.compute( drift ); const running = used();
drift.dispose();                                                     // the pipeline and the uniforms
cloud.value.dispose();                                               // the buffer: 160,000 bytes here
const result = () => ( { freed: running - used() } );
```

Removing the mesh from the scene frees neither. Do both when an effect or a level ends.

## Check and time

```js
// run: check
const N = 1000, out = instancedArray( N, 'float' );
renderer.compute( Fn( () => { out.element( instanceIndex ).assign( float( instanceIndex ).add( 1 ) ); } )().compute( N ) );
const a = new Float32Array( await renderer.getArrayBufferAsync( out.value ) );
const result = () => ( { finite: a.every( Number.isFinite ), different: new Set( a.slice( 0, N ) ).size } );   // 1 instead of 1000: every run was element 0
```

- Count finite values, distinct values and bounds after 120 steps, on both backends. Exact equality
  is not expected.
- Never read a buffer back before its first run: WebGPU throws, and the fallback breaks the next
  kernel on it.
- A `vec3` buffer reads back as 4 numbers per element on WebGPU and 3 on the fallback. Use `vec4`.
- `getArrayBufferAsync` in every frame stalls the page. Use it for tests, or a few bytes now and
  then.
- GPU time: `const timer = new THREE.GPUTimer( renderer )`, `timer.begin()`, draw,
  `await timer.end()`, then `.delta` in ms. On the fallback, `start` and `end` are null, and the
  whole result is null without the timer extension of the browser. The result comes with the next
  frame, so never wait for it with the loop stopped.
- Whole frames: `tj.mjs measure` of `scenario-threejs-expert`. Compare `frame.sustainedMs` with the
  budget.
