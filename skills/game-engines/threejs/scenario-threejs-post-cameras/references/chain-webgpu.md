# The chain on WebGPURenderer

One module for WebGPU and for the WebGL 2 fallback. Every effect is an option, and what is left out
costs nothing. It ran on both backends in six shots of one set, and in the use example below. Costs:
[costs.md](costs.md). Settings: [effects.md](effects.md).

## Contents

- The order, and what breaks when it changes
- Use it, export it, use it in React Three Fiber
- Mirrors, wheels, overlays, cuts
- The module
- Traps this code already handles

## The order, and what breaks when it changes

| #   | Step                                                    | If it sits elsewhere                                 |
| --- | ------------------------------------------------------- | ---------------------------------------------------- |
| 1   | Pre-pass: normals, velocity, depth. Opaque objects only | Occlusion comes too late for the lighting            |
| 2   | Ambient occlusion at half size                          | Multiplied on the finished picture, it dirties lamps |
| 3   | Picture in half float, lamps in a second attachment     | In 8 bits, white paint and lamps are the same value  |
| 4   | Antialiasing over time                                  | After the lens, soft discs shimmer                   |
| 4b  | Wheels and propellers, along their circle               | After the lens, a soft wheel is blurred twice        |
| 5   | Lens blur                                               | After bloom, the glow is blurred twice               |
| 6   | Rain, sparks, dust, as an overlay                       | Before step 4, half of the streaks disappear         |
| 7   | Shutter blur                                            | Before the lens, streaks have no disc                |
| 8   | Bloom, added                                            | After tone mapping, white paper glows                |
| 9   | Tone mapping and sRGB, once                             | Twice: pale picture, gray blacks                     |
| 10  | FXAA or SMAA, LUT, vignette, grain                      | They expect display values                           |
| 11  | Dithering                                               | Anything after it brings the bands back              |

## Use it

Files beside it: `shots.js` from `scripts/`, `chain_webgpu.js` below, `look.js` from
[effects.md](effects.md). `your-scene.js` stands for your own set: it exports `scene` and
`update( t )`. This one lets the block run as it is, on both renderers:

```js your-scene.js
import * as THREE from 'three';

export const scene = new THREE.Scene(), hero = new THREE.Group(); scene.background = new THREE.Color( 0x0c1424 );
const put = ( g, color, x, y, z, more, to = scene ) => { const m = new THREE.Mesh( g, new THREE.MeshStandardMaterial( { color, roughness: 0.7, ...more } ) ); m.position.set( x, y, z ); m.castShadow = m.receiveShadow = true; to.add( m ); return m; };
put( new THREE.BoxGeometry( 40, 0.2, 30 ), 0x3a3d44, 0, - 0.1, 0 ); put( new THREE.BoxGeometry( 24, 5, 0.3 ), 0x6b3f33, 0, 2.5, - 1.2 );
for ( let i = - 5; i < 6; i ++ ) { put( new THREE.BoxGeometry( 1.1, 1.7, 0.06 ), 0x000000, i * 2.1, 2, - 1.03, { emissive: 0xffb469, emissiveIntensity: i % 3 ? 0.5 : 5 } ); put( new THREE.CylinderGeometry( 0.05, 0.05, 1, 12 ), 0x222831, i * 2.1 + 1, 0.5, 2.6 ); }
put( new THREE.CapsuleGeometry( 0.24, 0.95, 8, 24 ), 0xa8452e, 0, 0.75, 1.3, {}, hero ); put( new THREE.SphereGeometry( 0.13, 32, 20 ), 0xd9a07a, 0, 1.6, 1.3, {}, hero ); put( new THREE.BoxGeometry( 0.42, 0.3, 0.2 ), 0x6b4a2c, 0.5, 0.15, 1.7, {}, hero ); scene.add( hero );
const lamp = new THREE.SpotLight( 0xffcf9a, 60, 12, 0.7, 0.6 ); lamp.position.set( 1.5, 4.2, 3.4 ); lamp.target = hero; lamp.castShadow = true; lamp.shadow.mapSize.set( 1024, 1024 ); lamp.shadow.normalBias = 0.02; scene.add( lamp, new THREE.HemisphereLight( 0x8fa8d8, 0x3a2c20, 0.9 ) );
export const update = ( t ) => { hero.rotation.y = 0.1 * Math.sin( t * 0.7 ); };
```

A whole film on a richer set, with a wet floor and a visitor: [sequence.md](sequence.md).

```js use
import * as THREE from 'three/webgpu';
import { createChain, createLut } from './chain_webgpu.js';
import { createShot, createHandheld } from './shots.js';
import { look } from './look.js';
import { scene, update } from './your-scene.js';

const renderer = new THREE.WebGPURenderer( { antialias: false } );          // the chain has its own antialiasing
renderer.shadowMap.enabled = true; renderer.toneMapping = THREE.AgXToneMapping; renderer.setPixelRatio( Math.min( devicePixelRatio, 2 ) ); renderer.setSize( innerWidth, innerHeight );
document.body.append( renderer.domElement ); await renderer.init();

const camera = new THREE.PerspectiveCamera( 40, innerWidth / innerHeight, 0.1, 200 );
const shots = [
	createShot( { from: { position: [ 3.7, 1.42, 0.62 ], target: [ - 0.35, 1.32, 1.02 ], mm: 50, focus: 3.7 }, to: { position: [ 3.15, 1.42, 0.68 ], focus: 3.2 }, seconds: 4.5, handheld: createHandheld( { amount: 0.35 } ) } ),
	createShot( { from: { position: [ - 1.75, 0.42, 2.95 ], target: [ 1.7, 0.6, 0.55 ], mm: 32, focus: 2.6 }, seconds: 3 } ),
];
const chain = createChain( renderer, scene, camera, { dof: { focus: 3.7, stop: 1.8, max: 14 }, lut: createLut( look ) } );
shots[ 0 ].apply( camera, 0 ); update( 0 ); await chain.compile();

let index = 0, start = 0; const timer = new THREE.Timer(); timer.connect( document );
renderer.setAnimationLoop( () => {
	timer.update(); const t = timer.getElapsed(), dt = Math.min( timer.getDelta(), 0.1 );
	if ( t - start > shots[ index ].seconds ) { index = ( index + 1 ) % shots.length; start = t; chain.cut(); }
	const { focus } = shots[ index ].apply( camera, t - start ); chain.uniforms.focus.value = focus;
	update( t ); chain.render( dt, t );
} );
addEventListener( 'resize', () => { camera.aspect = innerWidth / innerHeight; renderer.setSize( innerWidth, innerHeight ); } );   // apply() sets the lens for the new shape
```

- Change `chain.uniforms.focus.value`, `.bloom.value`, `.vignette.value`, `.grain.value` at any
  time. Other options need a new chain: `chain.dispose()`, then `createChain()`.
- The f-number and the lens in millimeters decide the blur. `max` is a safety limit in pixels at
  1080 lines.
- `chain.cut()` belongs to the frame where the camera jumps, before `render()`. It switches the
  shutter blur off, refuses the whole temporal history, and restarts the jitter. The frame is then
  the one that a fresh page would draw: without grain, 0 pixels differ by more than 6 levels, on
  both backends, with `traa` and `taau`. With the blur alone switched off, 2% of the pixels keep a
  trace of the last shot with `traa`, 7% with `taau`.
- `mirrors: [ createMirror( floor ) ]` for a mirror or a wet floor: [mirror.md](mirror.md).
- `wheels` blurs what spins too fast for velocity:
  `[ { node, axis: new THREE.Vector3( 1, 0, 0 ), radius: 0.35, width: 0.13, turns: () => speed / ( 2 * Math.PI * 0.34 ) } ]`.
  `width` is half the wheel width plus a margin. Call `spins( alloy, rubber )` on the materials that
  turn, before the first frame. The caliper has its own material and stays sharp.
- A canvas over a page: the chain writes alpha 1, so the page behind it disappears. For a
  transparent canvas, use `finish( ..., { page } )` of `scenario-threejs-look`.
- `overlay` takes a second `Scene`. Give it additive materials with `depthWrite: false`. It is
  tested against the depth of the pre-pass, or of the picture when there is no pre-pass, so what is
  behind a wall stays hidden. The first frame after a start or a resize has no depth yet: draw two
  before a capture. Widen each streak with its own circle of confusion, or rain stays sharp in front
  of a soft street.

### Export frame by frame

Any scene and chain of this page, on `WebGPURenderer`, after `await renderer.init()`. `aa: 'msaa'`,
`motion: null`.

```js export.js
import { time } from 'three/tsl';

export function exporter( renderer, chain, update, fps ) {
	let now = 0; renderer.frameAutoUpdate = false; time.onRenderUpdate( () => now );
	return ( f ) => { now = f / fps; renderer.updateFrame( 1 / fps ); update( now ); chain.render( 1 / fps, now ); };   // draws frame f
}
```

- Without `updateFrame()` the scene passes are not drawn again, and only the grain moves.
- Without the line on `time`, the TSL clock advances with every picture drawn. A material that uses
  it (water, fire, an addon) then changes with the order of capture.
- Take `aa: 'msaa'` or `'smaa'`, `motion: null`, and average sub-frames. A temporal history and a
  velocity both remember the picture before. The averaging tool is in `scenario-threejs-film`.

Tested with the same six pictures in two orders, on both backends: 0 levels of difference.

### In React Three Fiber

Fiber draws the scene by itself, over the chain, until one `useFrame` has a positive priority. Here
that is the `1` at the end.

```jsx fiber
import { useEffect, useRef } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import * as THREE from 'three/webgpu';
import { createChain } from './chain_webgpu.js';

export function Post( { options } ) {
	const { gl, scene, camera } = useThree(), chain = useRef( null );
	useEffect( () => { const c = chain.current = createChain( gl, scene, camera, options ); return () => { chain.current = null; c.dispose(); }; }, [ gl, scene, camera, options ] );
	useFrame( ( { clock }, dt ) => chain.current?.render( dt, clock.elapsedTime ), 1 );
	return null;
}
const options = { dof: null, motion: null };                               // outside the component, or each render builds a new chain
const start = ( forceWebGL ) => async ( props ) => { const r = new THREE.WebGPURenderer( { ...props, antialias: false, forceWebGL } ); await r.init(); return r; };
export const Stage = ( { children, forceWebGL = false } ) => <Canvas dpr={ [ 1, 2 ] } gl={ start( forceWebGL ) } onCreated={ ( { gl } ) => { gl.toneMapping = THREE.AgXToneMapping; } }>{ children }<Post options={ options } /></Canvas>;   // Fiber sets ACES after gl(), so the tone mapping is chosen here
```

## The module

```js chain_webgpu.js
// chain_webgpu.js: one post chain for WebGPURenderer, on WebGPU and on its WebGL 2 fallback. Every effect can be left out.
// Renderer: new WebGPURenderer( { antialias: false } ), toneMapping and exposure set, await renderer.init(). Lengths in meters.
import * as THREE from 'three/webgpu';
import { pass, mrt, output, emissive, normalView, velocity, packNormalToRGB, unpackRGBToNormal, sample, screenUV, screenCoordinate, builtinAOContext, renderOutput, convertToTexture, rtt, uv, hash, interleavedGradientNoise, perspectiveDepthToViewZ, getViewPosition, getScreenPosition, Loop, If, uint, dither, luminance, uniform, texture3D, float, vec2, vec3, vec4, mix, Fn } from 'three/tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { traa } from 'three/addons/tsl/display/TRAANode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { lut3D } from 'three/addons/tsl/display/Lut3DNode.js';
import { taau } from 'three/addons/tsl/display/TAAUNode.js';
import { fxaa } from 'three/addons/tsl/display/FXAANode.js';
import { smaa } from 'three/addons/tsl/display/SMAANode.js';
import { LUTCubeLoader } from 'three/addons/loaders/LUTCubeLoader.js';

export function createChain( renderer, scene, camera, {
	aa = 'traa',                                                   // traa | msaa | smaa | fxaa | taau | none
	scale = aa === 'taau' ? 0.67 : 1,                              // share of the width that is drawn; taau rebuilds the rest
	ao: AO = { radius: 0.5, scale: 1.4, samples: 16, resolution: 0.5, picture: 0.25 },   // picture: share that is also multiplied on the image
	wheels = null,                                                 // [ { node, axis: new Vector3( 1, 0, 0 ), radius, width, turns: () => turns per second } ]: what spins too fast for velocity. Mark its materials with spins()
	mirrors = [],                                                  // what createMirror() of mirror.js returned: the chain tells each one how the camera moved
	overlay = null,                                                // a second Scene for rain, sparks, dust: anything fast and transparent
	dof: DOF = { focus: 8, stop: 2.8, max: 14 },                   // meters, f-number, longest radius in pixels at 1080 lines
	motion = { shutter: 180, fps: 24, samples: 16, max: 0.05 },    // degrees, frames per second of the film, taps, longest smear as a share of the frame
	bloom: BLOOM = { strength: 0.035, radius: 0.55, from: 'emissive' },   // from: emissive | picture (sun glints: only what is above 1)
	lut = null, lutAmount = 1, vignette = 0.12, grain = 0.03, dithering = true,
} = {} ) {
	const pipeline = new THREE.RenderPipeline( renderer ), u = {}, temporal = aa === 'traa' || aa === 'taau', nodes = {}, passes = [];
	// An effect that reads neighbors makes a full-size texture of a formula, and forgets it on dispose. Because it is made here, it is freed
	const texture = ( node, size = 1 ) => { const t = convertToTexture( node, null, null, { resolutionScale: size } ); if ( t !== node ) nodes[ 'texture' + Object.keys( nodes ).length ] = t; return t; };

	// 1. pre-pass: normals, velocity, depth. It draws the opaque scene once more, so it exists only when something reads it
	let depth, motionVectors, occlusion = null, pre = null;
	if ( temporal || AO || motion || wheels ) {
		pre = pass( scene, camera, { type: THREE.UnsignedByteType, samples: 0 } ); pre.name = 'pre-pass'; pre.transparent = false; passes.push( pre );
		pre.setMRT( mrt( { output: packNormalToRGB( normalView ), velocity, ...( wheels ? { spin: vec4( 0 ) } : {} ) } ) );
		const v = pre.getTexture( 'velocity' ); v.type = THREE.HalfFloatType; v.format = THREE.RGFormat;
		pre.setResolutionScale( scale ); depth = pre.getTextureNode( 'depth' ); motionVectors = pre.getTextureNode( 'velocity' );
	}
	// 2. occlusion, before the lighting that uses it
	if ( AO ) {
		const normal = sample( ( uv ) => unpackRGBToNormal( pre.getTextureNode().sample( uv ) ) );
		nodes.ao = ao( depth, normal, camera ); nodes.ao.resolutionScale = ( AO.resolution ?? 0.5 ) * scale; nodes.ao.radius.value = AO.radius; nodes.ao.scale.value = AO.scale; nodes.ao.samples.value = AO.samples ?? 16;
		nodes.ao.useTemporalFiltering = temporal;                    // without a temporal pass the pattern would stay visible
		occlusion = nodes.ao.getTextureNode().sample( screenUV ).r;
	}
	// 3. the picture, in linear light, half float; lamps go to their own attachment
	const main = pass( scene, camera, { samples: aa === 'msaa' ? 4 : 0 } ); main.name = 'picture'; main.setResolutionScale( scale ); passes.push( main );   // one scale for every pass, or edges crawl
	if ( BLOOM && BLOOM.from !== 'picture' ) {
		const both = mrt( { output, emissive: vec4( emissive, output.a ) } ); both.setBlendMode( 'emissive', new THREE.BlendMode( THREE.NormalBlending ) );   // without it, glass and smoke write black over the lamp behind them
		main.setMRT( both );
	}
	if ( occlusion ) main.contextNode = builtinAOContext( occlusion );
	let c = main.getTextureNode( 'output' );
	if ( occlusion && AO.picture ) c = c.mul( vec4( vec3( mix( float( 1 ), occlusion, AO.picture ) ), 1 ) );

	// 4. antialiasing first: every later effect receives stable edges
	if ( temporal ) {
		c = nodes.traa = ( aa === 'taau' ? taau : traa )( texture( c, scale ), depth, motionVectors, camera );   // same size as depth and velocity: a formula turned into a texture is full size by default
		u.behind = nodes.traa.depthThreshold = uniform( 0.0005 ); u.edge = nodes.traa.edgeDepthDiff = uniform( 0.001 );   // the values of three.js, as uniforms: a cut can refuse the whole history
	}
	// 4b. what spins, along its own circle, before the lens
	if ( wheels ) { u.wheels = wheels.map( () => ( { center: uniform( new THREE.Vector3() ), axis: uniform( new THREE.Vector3( 1, 0, 0 ) ), sweep: uniform( 0 ) } ) ); u.project = uniform( new THREE.Matrix4() ); u.unproject = uniform( new THREE.Matrix4() ); c = nodes.spin = rtt( spinBlur( texture( c ), depth, pre.getTextureNode( 'spin' ), wheels, u ) ); nodes.spin.name = 'spin'; }
	// 5. the lens
	if ( DOF ) { u.focus = uniform( DOF.focus ); u.power = uniform( 0 ); u.disc = uniform( 1 ); u.texel = uniform( new THREE.Vector2() ); u.near = uniform( camera.near ); u.far = uniform( camera.far ); c = lens( c, depth || main.getTextureNode( 'depth' ), u, nodes ); }
	// rain and sparks: tested against the depth of the pre-pass, or of the picture when there is no pre-pass, added after the temporal pass, which would erase them
	if ( overlay ) { const o = pass( overlay, camera, { samples: ! pre && aa === 'msaa' && renderer.backend.isWebGPUBackend ? 4 : 0, depthTexture: ( pre || main ).getTexture( 'depth' ), autoClearDepth: false } ); o.name = 'overlay'; o.setResolutionScale( scale ); passes.push( o ); c = vec4( c.rgb.add( o.getTextureNode().rgb ), 1 ); }
	// 6. the shutter. velocity is in -1..1 with y up: half of it, y flipped, is an offset in the picture
	if ( motion ) {
		u.blur = uniform( 0 ); const still = texture( c ), n = motion.samples;
		c = Fn( () => { const v = motionVectors.sample( uv() ).xy.mul( vec2( 0.5, - 0.5 ) ).mul( u.blur ).mul( wheels ? pre.getTextureNode( 'spin' ).sample( uv() ).r.oneMinus() : 1 ), l = v.length().max( 1e-6 ), smear = v.mul( l.min( motion.max ).div( l ) ).toVar(), start = interleavedGradientNoise( screenCoordinate.xy ), own = motionVectors.sample( uv() ).xy.length().max( 1e-6 ), sum = still.sample( uv() ).rgb.mul( 0.05 ).toVar(), all = float( 0.05 ).toVar();
			Loop( n, ( { i } ) => { const at = uv().add( smear.mul( float( i ).add( start ).div( n ).sub( 0.5 ) ) ), w = motionVectors.sample( at ).xy.length().div( own ).clamp( 0, 1 ).toVar(); sum.addAssign( still.sample( at ).rgb.mul( w ) ); all.addAssign( w ); } ); return vec4( sum.div( all ), 1 ); } )();
		// the start differs per pixel: noise hidden by the grain instead of separate copies. Taps on things that stand still do not count: no ghost of a still object in a moving one
	}
	// 7. glow, in linear light, added
	if ( BLOOM ) { const src = BLOOM.from === 'picture' ? texture( c ) : main.getTextureNode( 'emissive' ); nodes.bloom = bloom( src, BLOOM.strength, BLOOM.radius, BLOOM.from === 'picture' ? 1 : 0 ); u.bloom = nodes.bloom.strength; c = c.add( nodes.bloom ); }
	// 8. tone mapping and sRGB, once
	pipeline.outputColorTransform = false; c = renderOutput( c );
	// 9. everything that expects display values
	if ( aa === 'fxaa' ) c = nodes.fxaa = fxaa( texture( c ) ); if ( aa === 'smaa' ) c = nodes.smaa = smaa( texture( c ) );
	if ( lut ) { nodes.lut = lut3D( c, texture3D( lut ), lut.image.width, uniform( lutAmount ) ); c = nodes.lut; }
	if ( vignette ) { u.vignette = uniform( vignette ); const d = screenUV.sub( 0.5 ).mul( vec2( 1, 0.8 ) ).length(); c = vec4( c.rgb.mul( d.smoothstep( 0.25, 0.72 ).mul( u.vignette ).oneMinus() ), 1 ); }
	if ( grain ) {
		u.grain = uniform( grain ); u.tick = uniform( 0 ); const base = c;
		c = Fn( () => { const b = base.toVar(), p = screenCoordinate.xy.floor(), s = uint( p.x ).add( uint( p.y ).mul( 4099 ) ).add( uint( u.tick ).mul( 7919 ) ).toVar(), n = hash( s ).add( hash( s.add( uint( 1000003 ) ) ) ).sub( 1 ), l = luminance( b.rgb );
			return vec4( b.rgb.add( n.mul( u.grain ).mul( l.oneMinus().mul( 0.6 ).add( 0.4 ) ).mul( l.smoothstep( 0, 0.12 ).mul( 0.75 ).add( 0.25 ) ) ), 1 ); } )();   // zero mean, strongest in the middle tones. Integers: a float seed runs out of precision after a minute and neighbors get the same grain
	}
	// 10. last thing before 8 bits
	if ( dithering ) c = dither( c );
	pipeline.outputNode = c;

	let afterCut = true;                                             // the first frame is a cut too
	return { pipeline, uniforms: u, nodes, passes,
		// dt: seconds since the last frame. t: time of the film, for the grain
		render( dt, t = 0 ) {
			if ( DOF ) { const s = renderer.getDrawingBufferSize( new THREE.Vector2() ), mm = camera.getFocalLength(), F = Math.max( u.focus.value * 1000, mm * 2 ); u.texel.value.set( 1 / s.x, 1 / s.y ); u.near.value = camera.near; u.far.value = camera.far; u.disc.value = DOF.max * s.y / 1080; u.power.value = mm * mm / DOF.stop / ( F - mm ) / 72 * Math.max( s.x, s.y ); }
			if ( u.blur ) u.blur.value = afterCut || dt <= 0 ? 0 : Math.min( 4, motion.shutter / 360 / motion.fps / dt );
			if ( wheels ) { camera.updateMatrixWorld(); u.project.value.copy( camera.projectionMatrix ); u.unproject.value.copy( camera.projectionMatrixInverse ); wheels.forEach( ( w, i ) => { const k = u.wheels[ i ]; w.node.updateWorldMatrix( true, false ); k.center.value.setFromMatrixPosition( w.node.matrixWorld ).applyMatrix4( camera.matrixWorldInverse ); k.axis.value.copy( w.axis ).transformDirection( w.node.matrixWorld ).transformDirection( camera.matrixWorldInverse ); k.sweep.value = THREE.MathUtils.clamp( w.turns() * Math.PI * 2 * ( motion ? motion.shutter / 360 / motion.fps : 1 / 48 ), - Math.PI * 2, Math.PI * 2 ); } ); }
			if ( u.tick ) u.tick.value = Math.floor( t * 24 );
			for ( const m of mirrors ) m.update( camera, afterCut );
			if ( temporal ) { u.behind.value = afterCut ? - 2 : 0.0005; u.edge.value = afterCut ? 2 : 0.001; if ( afterCut ) nodes.traa._jitterIndex = 0; }   // at a cut no pixel keeps its past, and the frame is the one a fresh page would draw
			afterCut = false; pipeline.render();
		},
		cut() { afterCut = true; },                                   // call it before render() on the frame where the camera jumps: no shutter blur, no history
		async compile() { for ( const p of passes ) await p.compileAsync( renderer ); },
		dispose() { pipeline.dispose(); for ( const p of passes ) p.dispose(); for ( const n of Object.values( nodes ) ) n.dispose?.(); },
	};
}

// Rim, tire, propeller: say which materials turn. The caliper, the hub cap that stays level and the bodywork are left out and stay sharp
export const spins = ( ...materials ) => { for ( const m of materials ) { m.mrtNode = mrt( { spin: vec4( 1 ) } ); m.needsUpdate = true; } };

// Blur along the circle around an axle. A velocity is a straight line: it fails beyond some 10 degrees in one exposure. Each pixel of the wheel is found in 3D, turned around the axle, and projected again.
// A gap between two spokes keeps what stands still behind it. Behind a spoke, the nearest gap tells what is there. Bodywork in front is neither blurred nor smeared in.
export function spinBlur( picture, depth, spin, wheels, u, taps = 24 ) {
	const turn = ( p, a, angle ) => { const c = angle.cos(), s = angle.sin(); return p.mul( c ).add( a.cross( p ).mul( s ) ).add( a.mul( a.dot( p ) ).mul( c.oneMinus() ) ); };
	const seen = ( at ) => getViewPosition( at, depth.sample( at ).r, u.unproject );
	return Fn( () => {
		const own = picture.sample( uv() ).rgb.toVar(), out = own.toVar(), mine = spin.sample( uv() ).r.greaterThan( 0.5 ).toVar(), here = seen( uv() ).toVar(), ray = getViewPosition( uv(), float( 0.5 ), u.unproject ).normalize().toVar(), start = interleavedGradientNoise( screenCoordinate.xy );
		wheels.forEach( ( w, i ) => {
			const { center, axis, sweep } = u.wheels[ i ], facing = ray.dot( axis ).toVar(), slope = facing.abs().max( 1e-4 ).mul( facing.lessThan( 0 ).select( - 1, 1 ) ), front = ( at ) => at.sub( center ).dot( axis ).mul( facing.lessThan( 0 ).select( 1, - 1 ) ).greaterThan( w.width );   // width: half the wheel width, with a margin
			const point = mine.select( here, ray.mul( center.dot( axis ).div( slope ) ) ).toVar(), p = point.sub( center ).toVar(), along = p.dot( axis ).toVar(), r = p.sub( axis.mul( along ) ).length();   // on the wheel, or where a gap crosses its plane
			If( r.lessThan( w.radius * 1.03 ).and( along.abs().lessThan( w.width ) ).and( mine.or( front( here ).not() ) ).and( sweep.abs().greaterThan( 0.002 ) ), () => {
				const sum = vec3( 0 ).toVar(), hits = float( 0 ).toVar(), gaps = float( 0 ).toVar(), still = vec3( 0 ).toVar(), all = float( 0 ).toVar();
				Loop( taps, ( { i: k } ) => {
					const away = float( k ).add( start ).div( taps ).sub( 0.5 ).toVar(), q = turn( p, axis, sweep.mul( away ) ).add( center ).toVar(), at = getScreenPosition( q, u.project ).toVar(), hit = spin.sample( at ).r.greaterThan( 0.5 ).toVar();
					If( hit, () => { sum.addAssign( picture.sample( at ).rgb ); hits.addAssign( 1 ); } ).ElseIf( front( seen( at ) ).not(), () => { const k2 = away.mul( away ).add( 1e-4 ).reciprocal(); still.addAssign( picture.sample( at ).rgb.mul( k2 ) ); all.addAssign( k2 ); gaps.addAssign( 1 ); } );
				} );
				If( hits.greaterThan( 0 ), () => { out.assign( sum.add( mine.select( still.div( all.max( 1e-6 ) ), own ).mul( gaps ) ).div( hits.add( gaps ) ) ); } );
			} );
		} );
		return vec4( out, 1 );
	} )();
}

// Depth of field with the numbers of a real lens: radius = power * ( z - focus ) / z. A tap counts only if its own disc reaches the pixel,
// so a sharp subject never leaks into a soft background, and a soft foreground does cover what is behind it. 48 taps on a spiral.
// The nearest of five depths decides: a softened edge pixel then stays with the sharp subject, and the outline does not turn into stairs.
export function lens( picture, depth, u, nodes, taps = 48 ) {
	const far = ( o ) => perspectiveDepthToViewZ( depth.sample( uv().add( vec2( ...o ).mul( u.texel ) ) ).r, u.near, u.far ).negate();   // not cameraNear: in a post pass that is the camera of the quad
	const z = [ [ 1, 1 ], [ - 1, 1 ], [ 1, - 1 ], [ - 1, - 1 ] ].reduce( ( a, o ) => a.min( far( o ) ), far( [ 0, 0 ] ) ).max( 0.01 ), radius = z.sub( u.focus ).div( z ).mul( u.power ).clamp( u.disc.negate(), u.disc );   // negative in front of the focus
	const packed = nodes.packed = rtt( vec4( picture.rgb, radius ) ); packed.name = 'lens, radius';
	const spiral = ( i ) => vec2( i.mul( 2.39996 ).cos(), i.mul( 2.39996 ).sin() );
	// how far a soft foreground reaches into this pixel: the smallest radius around it, at an eighth of the size
	const front = nodes.front = rtt( Fn( () => { const m = packed.sample( uv() ).a.toVar(); Loop( 24, ( { i } ) => { const f = float( i ).add( 0.5 ); m.assign( m.min( packed.sample( uv().add( spiral( f ).mul( f.div( 24 ).sqrt().mul( u.disc ) ).mul( u.texel ) ) ).a ) ); } ); return vec4( m.negate().max( 0 ), 0, 0, 1 ); } )(), null, null, { resolutionScale: 0.125 } ); front.name = 'lens, foreground';
	return nodes.dof = rtt( Fn( () => {
		const c = packed.sample( uv() ).toVar(), own = c.a.abs(), reach = own.max( front.sample( uv() ).r ).toVar(), back = c.rgb.toVar(), backW = float( 1 ).toVar(), near = vec3( 0 ).toVar(), nearW = float( 0 ).toVar(), cover = float( 0 ).toVar();
		If( reach.greaterThan( 0.7 ), () => {
			Loop( taps, ( { i } ) => {
				const f = float( i ).add( 0.5 ), r = f.div( taps ).sqrt().mul( reach ), s = packed.sample( uv().add( spiral( f ).mul( r ).mul( u.texel ) ) ).toVar();
				const b = s.a.max( 0 ).min( own ).sub( r ).add( 1 ).clamp( 0, 1 ), n = s.a.negate().sub( r ).add( 1 ).clamp( 0, 1 );
				back.addAssign( s.rgb.mul( b ) ); backW.addAssign( b ); near.addAssign( s.rgb.mul( n ) ); nearW.addAssign( n ); cover.addAssign( n.mul( reach.mul( reach ) ).div( s.a.mul( s.a ).max( 1 ) ) );
			} );
		} );
		return vec4( mix( back.div( backW ), near.div( nearW.max( 1e-3 ) ), cover.div( taps ).clamp( 0, 1 ) ), 1 );
	} )() );
}

// A lookup table written in code: f( [ r, g, b ] ) in display values 0..1 returns the graded color. 33 steps, half float, so dark ramps stay smooth.
export function createLut( f, size = 33 ) {
	const data = new Uint16Array( size ** 3 * 4 ); let i = 0; const H = THREE.DataUtils.toHalfFloat, n = size - 1;
	for ( let b = 0; b < size; b ++ ) for ( let g = 0; g < size; g ++ ) for ( let r = 0; r < size; r ++ ) { const c = f( [ r / n, g / n, b / n ] ); data[ i ++ ] = H( c[ 0 ] ); data[ i ++ ] = H( c[ 1 ] ); data[ i ++ ] = H( c[ 2 ] ); data[ i ++ ] = H( 1 ); }
	const t = new THREE.Data3DTexture( data, size, size, size ); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping; t.needsUpdate = true; return t;
}

// A .cube file from a grading tool, for a picture that is already tone mapped and in sRGB. Half float: the default 8 bits cause banding, and 32 bits cannot be filtered on every phone.
export async function loadLook( url ) {
	const { texture3D: t } = await new LUTCubeLoader().setType( THREE.FloatType ).loadAsync( url ); t.image.data = Uint16Array.from( t.image.data, THREE.DataUtils.toHalfFloat ); t.type = THREE.HalfFloatType; t.needsUpdate = true; return t;
}
```

## Traps this code already handles

| Trap                                                                                                         | What you would see                                                                                                                                        |
| ------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cameraNear` and `cameraFar` inside a post pass belong to the camera of the full-screen quad                 | Everything out of focus. Pass your own near and far                                                                                                       |
| Velocity is stored in -1 to 1 with y up                                                                      | With raw velocity, the blur is worse than none: error 9.3 against 6.4                                                                                     |
| An effect that reads neighbors turns a formula into a hidden full-size texture and forgets it on `dispose()` | One target left behind at each rebuild. Make the texture yourself and dispose it                                                                          |
| A second attachment does not blend unless `setBlendMode()` is called                                         | Glass or smoke in front of a neon wipes its glow                                                                                                          |
| `renderOutput()` with `outputColorTransform` left on                                                         | sRGB twice                                                                                                                                                |
| The history of `traa()` and `taau()` after a cut                                                             | A pale trace of the last shot where both pictures have the same depth. Refuse it with `depthThreshold` and `edgeDepthDiff` given as uniforms              |
| Occlusion noise with no temporal pass                                                                        | Visible pattern. `useTemporalFiltering` follows the antialiasing choice                                                                                   |
| Passes at different sizes with `taau()`                                                                      | Edges crawl with a still camera                                                                                                                           |
| A seed made of floats, `x + y * 4099 + tick * 7919`                                                          | Fine for a minute. After ten, 88% of neighbors have the same grain. Count in `uint`                                                                       |
| A signed value written by `colorNode`                                                                        | The material forces it to 0 or more: half of a motion or of an offset is lost, without a warning. Write it with `fragmentNode`, an attachment, or add 0.5 |
| A minus sign in front of a node in JavaScript                                                                | NaN in the shader. Use `.negate()`                                                                                                                        |
