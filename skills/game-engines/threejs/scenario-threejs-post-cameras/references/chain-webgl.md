# The chain on WebGLRenderer

The same order on `EffectComposer`, with `n8ao` for the occlusion. three.js r188 has no official
occlusion pass for this renderer. Settings mean the same as in [chain-webgpu.md](chain-webgpu.md):
meters, f-number, millimeters.

There is no velocity buffer here. So there is no temporal antialiasing and no shutter blur. For an
exported film, average 16 or more sub-frames instead.

## Use it

Files beside it: `shots.js` from `scripts/`, `chain_webgl.js` below, `your-scene.js` from
[chain-webgpu.md](chain-webgpu.md).

```js use
import * as THREE from 'three';
import { createChainGL } from './chain_webgl.js';
import { createShot } from './shots.js';
import { scene, update } from './your-scene.js';

const renderer = new THREE.WebGLRenderer( { antialias: false } );
renderer.shadowMap.enabled = true; renderer.toneMapping = THREE.AgXToneMapping; renderer.setPixelRatio( Math.min( devicePixelRatio, 2 ) ); renderer.setSize( innerWidth, innerHeight ); document.body.append( renderer.domElement );
const camera = new THREE.PerspectiveCamera( 40, innerWidth / innerHeight, 0.1, 200 ), shot = createShot( { from: { position: [ 3.7, 1.42, 0.62 ], target: [ - 0.35, 1.32, 1.02 ], mm: 50, focus: 3.7 }, to: { position: [ 3.15, 1.42, 0.68 ], focus: 3.2 }, seconds: 4.5 } );
const chain = createChainGL( renderer, scene, camera, { dof: { focus: 3.7, stop: 1.8, max: 14 } } );
const timer = new THREE.Timer(); timer.connect( document );
renderer.setAnimationLoop( () => { timer.update(); const t = timer.getElapsed(); chain.focus = shot.apply( camera, t % 4.5 ).focus; update( t ); chain.render( timer.getDelta(), t ); } );
addEventListener( 'resize', () => { camera.aspect = innerWidth / innerHeight; renderer.setSize( innerWidth, innerHeight ); const s = renderer.getDrawingBufferSize( new THREE.Vector2() ); chain.setSize( s.x, s.y ); } );
```

`n8ao` also imports `postprocessing` and `three/examples/jsm/`. A bundler finds them. A page with an
import map must list both, or nothing loads. Install all three together:
`npm i three@0.188 n8ao postprocessing@^6.39.7`. Earlier versions of `postprocessing` refuse three
0.188, and npm stops.

## The module

```js chain_webgl.js
// chain_webgl.js: the same order for WebGLRenderer. No velocity buffer here: no temporal antialiasing and no shutter blur (for a film, average sub-frames).
// Renderer: new THREE.WebGLRenderer( { antialias: false } ), toneMapping and exposure set. Lengths in meters.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { Pass, FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { LUTPass } from 'three/addons/postprocessing/LUTPass.js';
import { N8AOPass } from 'n8ao';

const vertexShader = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1. ); }';

// Draws the scene once in a half float target with samples and a depth texture, and hands the resolved picture to the composer.
class ScenePass extends Pass {
	constructor( scene, camera, samples ) { super(); this.scene = scene; this.camera = camera; this.needsSwap = false; this.target = new THREE.WebGLRenderTarget( 1, 1, { type: THREE.HalfFloatType, samples, depthTexture: new THREE.DepthTexture( 1, 1 ) } ); this.quad = new FullScreenQuad( new THREE.MeshBasicMaterial( { map: this.target.texture, toneMapped: false, depthTest: false, depthWrite: false } ) ); }
	setSize( w, h ) { this.target.setSize( w, h ); }
	render( renderer, write, read ) { renderer.setRenderTarget( this.target ); renderer.clear(); renderer.render( this.scene, this.camera ); renderer.setRenderTarget( this.renderToScreen ? null : read ); this.quad.render( renderer ); }
	dispose() { this.target.dispose(); this.quad.material.dispose(); this.quad.dispose(); }
}
const LENS_RADIUS = { uniforms: { tDiffuse: { value: null }, tDepth: { value: null }, texel: { value: new THREE.Vector2() }, near: { value: 0.1 }, far: { value: 100 }, focus: { value: 8 }, power: { value: 0 }, disc: { value: 12 } }, vertexShader, fragmentShader: /* glsl */`
	#include <packing>
	uniform sampler2D tDiffuse, tDepth; uniform vec2 texel; uniform float near, far, focus, power, disc; varying vec2 vUv;
	float z( vec2 o ) { return - perspectiveDepthToViewZ( texture2D( tDepth, vUv + o * texel ).r, near, far ); }
	void main() { float d = max( .01, min( z( vec2( 0. ) ), min( min( z( vec2( 1. ) ), z( vec2( - 1., 1. ) ) ), min( z( vec2( 1., - 1. ) ), z( vec2( - 1. ) ) ) ) ) );
		gl_FragColor = vec4( texture2D( tDiffuse, vUv ).rgb, clamp( ( d - focus ) / d * power, - disc, disc ) ); }` };
const LENS = { uniforms: { tDiffuse: { value: null }, texel: { value: new THREE.Vector2() }, disc: { value: 12 } }, vertexShader, fragmentShader: /* glsl */`
	uniform sampler2D tDiffuse; uniform vec2 texel; uniform float disc; varying vec2 vUv;
	vec2 spiral( float i ) { return vec2( cos( i * 2.39996 ), sin( i * 2.39996 ) ); }
	void main() { vec4 c = texture2D( tDiffuse, vUv ); float own = abs( c.a ), front = 0.;
		for ( int i = 0; i < 16; i ++ ) { float f = float( i ) + .5; front = max( front, - texture2D( tDiffuse, vUv + spiral( f ) * sqrt( f / 16. ) * disc * texel ).a ); }
		float reach = max( own, front ), backW = 1., nearW = 0., cover = 0.; vec3 back = c.rgb, near = vec3( 0. );
		if ( reach > .7 ) for ( int i = 0; i < 48; i ++ ) { float f = float( i ) + .5, r = sqrt( f / 48. ) * reach; vec4 s = texture2D( tDiffuse, vUv + spiral( f ) * r * texel );
			float b = clamp( min( max( s.a, 0. ), own ) - r + 1., 0., 1. ), n = clamp( - s.a - r + 1., 0., 1. ); back += s.rgb * b; backW += b; near += s.rgb * n; nearW += n; cover += n * reach * reach / max( s.a * s.a, 1. ); }
		gl_FragColor = vec4( mix( back / backW, near / max( nearW, 1e-3 ), clamp( cover / 48., 0., 1. ) ), 1. ); }` };
const FINISH = { uniforms: { tDiffuse: { value: null }, vignette: { value: 0 }, grain: { value: 0 }, tick: { value: 0 }, dither: { value: 1 } }, vertexShader, fragmentShader: /* glsl */`
	uniform sampler2D tDiffuse; uniform float vignette, grain, dither; uniform int tick; varying vec2 vUv;
	float hash( uint n ) { n = n * 747796405u + 2891336453u; n = ( ( n >> ( ( n >> 28u ) + 4u ) ) ^ n ) * 277803737u; return float( ( n >> 22u ) ^ n ) / 4294967295.; }
	void main() { vec3 c = texture2D( tDiffuse, vUv ).rgb; c *= 1. - vignette * smoothstep( .25, .72, length( ( vUv - .5 ) * vec2( 1., .8 ) ) );
		uvec2 p = uvec2( gl_FragCoord.xy ); uint s = p.x + p.y * 4099u + uint( tick ) * 7919u; float l = dot( c, vec3( .2126, .7152, .0722 ) );
		c += ( hash( s ) + hash( s + 1000000u ) - 1. ) * grain * ( .4 + .6 * ( 1. - l ) ) * ( .25 + .75 * smoothstep( 0., .12, l ) );
		c += dither * ( hash( s + 2000000u ) + hash( s + 3000000u ) - 1. ) / 255.; gl_FragColor = vec4( c, 1. ); }` };

export function createChainGL( renderer, scene, camera, {
	samples = 4, smaa = false,                                     // take smaa instead when samples = 0
	ao = { radius: 0.5, falloff: 1, intensity: 2.5, half: true },
	dof = { focus: 8, stop: 2.8, max: 14 }, bloom = { strength: 0.035, radius: 0.55, threshold: 1 },   // lamps are above 1 in linear light, paper is not
	lut = null, vignette = 0.12, grain = 0.03, dithering = true,
} = {} ) {
	const size = renderer.getDrawingBufferSize( new THREE.Vector2() ), passes = {};
	const composer = new EffectComposer( renderer, new THREE.WebGLRenderTarget( size.x, size.y, { type: THREE.HalfFloatType } ) ); composer.setPixelRatio( 1 );
	if ( ao ) { const p = passes.scene = new N8AOPass( scene, camera, size.x, size.y ); Object.assign( p.configuration, { gammaCorrection: false, aoRadius: ao.radius, distanceFalloff: ao.falloff, intensity: ao.intensity, halfRes: ao.half } ); p.beautyRenderTarget.samples = samples; }
	else passes.scene = new ScenePass( scene, camera, samples );
	if ( dof ) { passes.radius = new ShaderPass( LENS_RADIUS ); passes.lens = new ShaderPass( LENS ); passes.radius.uniforms.tDepth.value = ( passes.scene.target || passes.scene.beautyRenderTarget ).depthTexture; }
	if ( bloom ) passes.bloom = new UnrealBloomPass( size.clone(), bloom.strength / 3, bloom.radius, bloom.threshold );   // this pass multiplies its strength by 3 inside, bloom() of WebGPURenderer does not
	passes.output = new OutputPass(); if ( smaa ) passes.smaa = new SMAAPass();
	if ( lut ) passes.lut = new LUTPass( { lut, intensity: 1 } );
	if ( vignette || grain || dithering ) { passes.finish = new ShaderPass( FINISH ); Object.assign( passes.finish.uniforms, { vignette: { value: vignette }, grain: { value: grain }, dither: { value: dithering ? 1 : 0 }, tick: { value: 0 } } ); }
	for ( const p of Object.values( passes ) ) composer.addPass( p );
	return { composer, passes, focus: dof?.focus,
		render( dt, t = 0 ) {
			if ( dof ) { const w = renderer.getDrawingBufferSize( size ).x, h = size.y, u = passes.radius.uniforms, mm = camera.getFocalLength(), F = Math.max( this.focus * 1000, mm * 2 ); u.texel.value.set( 1 / w, 1 / h ); passes.lens.uniforms.texel.value.set( 1 / w, 1 / h ); u.near.value = camera.near; u.far.value = camera.far; u.focus.value = this.focus; u.disc.value = passes.lens.uniforms.disc.value = dof.max * h / 1080; u.power.value = mm * mm / dof.stop / ( F - mm ) / 72 * Math.max( w, h ); }
			if ( passes.finish ) passes.finish.uniforms.tick.value = Math.floor( t * 24 ); composer.render( dt );
		},
		setSize( w, h ) { composer.setSize( w, h ); },
		dispose() { for ( const p of Object.values( passes ) ) p.dispose?.(); composer.dispose(); },
	};
}
```

## Traps this code already handles

| Trap                                                                          | What you would see                                                                                                                      |
| ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| `N8AOPass` encodes to sRGB by default, then `OutputPass` does it again        | Pale picture: mean 65 became 137. Set `gammaCorrection = false`                                                                         |
| `N8AOPass` draws the scene itself                                             | With a `RenderPass` before it, twice the draws                                                                                          |
| Its picture target has no samples                                             | Jagged edges. Set `beautyRenderTarget.samples = 4`                                                                                      |
| `UnrealBloomPass` multiplies its strength by 3 internally; `bloom()` does not | Glow three times too strong. The module divides by 3 when it creates the pass. Do the same when you write `passes.bloom.strength` later |
| Its glow has a reach in pixels                                                | A far halo that disappears at 4K. After `chain.setSize( w, h )`: `chain.passes.bloom.setSize( w * 1080 / h, 1080 )`                     |
| 4 samples do not smooth a lamp                                                | Stairs around it. Take `{ samples: 0, smaa: true }`: [antialiasing.md](antialiasing.md)                                                 |
| Bloom has no mask here                                                        | Threshold 1 in linear light: lamps above 1 glow, paper does not                                                                         |
| `SMAAPass` loads two small images after it is created                         | The first frames have no antialiasing. Wait before a capture                                                                            |
| Every pass resets `renderer.info`                                             | The draw count reads 1. Set `info.autoReset = false` and call `info.reset()` once per frame                                             |
