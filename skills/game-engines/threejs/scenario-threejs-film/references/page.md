# The film page

One page that draws any second of the film on demand. It imports `scripts/film_core.js`: copy that
file into the project. Everything below ran on r188.

## The contract

`film.mjs` reads one object. Nothing else on the page matters to it.

| `window.FILM`                              | Meaning                                                                                              |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| `fps`, `duration`, `frames`, `shots`, `at` | Spread the result of `timeline()`                                                                    |
| `canvas`, `gl`                             | The canvas, and its WebGL 2 context. Leave `gl` out with `WebGPURenderer`                            |
| `resize( w, h )`                           | Sets the drawing buffer and every target. The pixel ratio stays 1                                    |
| `seek( seconds, { samples, text } )`       | Draws one frame. `samples: 'film'` means the number your shot needs. `text: false` leaves titles out |
| `texts( t )`                               | `[ { text, box: [ left, top, right, bottom ], height } ]`, all from 0 to 1                           |
| `subject( t )`                             | `[ { name, box } ]`: what a title must not cover                                                     |
| `events`                                   | `[ { t, name, kind } ]`. `kind: 'hit'` is checked against the sound                                  |
| `dark`, `light`                            | `[ [ from, to ] ]` in seconds: darkness and flashes made on purpose                                  |
| `read()`                                   | Optional. Returns RGBA rows, top row first                                                           |

## A complete page, WebGLRenderer

`set.js` is your scene: `createSet()` loads everything, then returns
`{ scene, pose( t ), subject }`. `pose( t )` places every object for one second and keeps no memory.
`subject` is a list of points on the hero, for instance `hull( object )` of `framing.js` in
`scenario-threejs-post-cameras`. The corners of its box are too loose for a title.

```js
// film.js
import * as THREE from 'three';
import { timeline, keys, ease, span, openLens, createShutter } from './film_core.js';
import { createSet } from './set.js';

const canvas = document.querySelector( 'canvas' ), renderer = new THREE.WebGLRenderer( { canvas, antialias: false } );
renderer.setPixelRatio( 1 );                       // the file decides the pixels, not the screen
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.AgXToneMapping;       // targets stay linear, only the last pass uses it
const set = await createSet( renderer ), camera = new THREE.PerspectiveCamera( 30, 1, 0.02, 60 );
const film = timeline( { fps: 30, duration: 6, bpm: 80, shots: [ { name: 'table', at: 0 }, { name: 'dial', at: 3 } ] } );
const TITLE = { text: 'True north', from: 4, to: 6 }, EVENTS = [ { t: 3, name: 'dial', kind: 'cut' }, { t: 4, name: 'title', kind: 'hit' } ];

// Each format has its own framing. [ position, aim, vertical field of view ], at the start and at the end of the shot.
const move = ( a, b ) => { const [ from, to ] = [ a, b ].map( ( k ) => [ ...k[ 0 ], ...k[ 1 ], k[ 2 ] ] ); return ( shot, t ) => keys( [ [ shot.from, from ], [ shot.to, to ] ] )( t ); };
const CAMERA = {
	table: { wide: move( [ [ .52, .3, .86 ], [ - .03, .09, - .08 ], 24 ], [ [ .4, .25, .7 ], [ - .03, .08, - .06 ], 24 ] ),
		tall: move( [ [ .36, .34, .95 ], [ - .09, .1, - .1 ], 34 ], [ [ .26, .28, .8 ], [ - .08, .09, - .08 ], 34 ] ) },
	dial: { wide: move( [ [ - .06, .2, .21 ], [ .03, .02, 0 ], 26 ], [ [ - .1, .17, .18 ], [ .03, .02, 0 ], 26 ] ),
		tall: move( [ [ - .06, .3, .2 ], [ .01, .04, - .02 ], 38 ], [ [ - .1, .27, .17 ], [ .01, .04, - .02 ], 38 ] ) },
};
const NEED = { table: 8, dial: 24 }, OPEN = { dial: .004 }; // moments per frame; radius of the open lens in meters

let W = 1920, H = 1080;
const shutter = createShutter( THREE, renderer, W, H ), last = new THREE.ShaderMaterial( { depthTest: false, depthWrite: false,
	uniforms: { map: { value: null }, title: { value: null }, on: { value: 0 }, frame: { value: 0 } },
	vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4( position.xy, 0., 1. ); }',
	fragmentShader: `varying vec2 vUv; uniform sampler2D map, title; uniform float on, frame;
		float white( vec2 p ){ vec3 q = fract( vec3( p.xyx ) * .1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
		void main(){
			gl_FragColor = vec4( texture2D( map, vUv ).rgb, 1. );
			#include <tonemapping_fragment>
			#include <colorspace_fragment>
			float n = white( gl_FragCoord.xy + frame * vec2( 17.13, 31.7 ) ) + white( gl_FragCoord.xy + 71. + frame * vec2( 7.7, 13.9 ) ) - 1.;
			gl_FragColor.rgb += n * .025;                                    // grain from the frame number: it also hides bands in the dark
			vec4 a = texture2D( title, vUv ) * on;
			gl_FragColor.rgb = gl_FragColor.rgb * ( 1. - a.a ) + a.rgb;      // the texture is premultiplied: never divide by alpha again
		}` } );
const quad = new THREE.Mesh( new THREE.PlaneGeometry( 2, 2 ), last ), flat = new THREE.Camera(); quad.frustumCulled = false;

// Title: drawn once per size, in the free part of the frame.
await document.fonts.load( '80px Georgia' );
const card = document.createElement( 'canvas' ), ink = card.getContext( '2d' ), cardMap = new THREE.CanvasTexture( card ); cardMap.premultiplyAlpha = true; last.uniforms.title.value = cardMap;
let titleBox = [ 0, 0, 0, 0 ], titleHeight = 0;
function drawTitle() {
	const wide = W >= H, s = wide ? H * .09 : W * .12, x = wide ? W * .93 : W / 2, y = wide ? H * .3 : H * .2;
	card.width = W; card.height = H; cardMap.dispose(); ink.font = `${ s }px Georgia`; ink.textAlign = wide ? 'right' : 'center'; ink.fillStyle = '#f3e2c4'; ink.fillText( TITLE.text, x, y );
	const w = ink.measureText( TITLE.text ).width, left = wide ? x - w : x - w / 2; titleBox = [ left / W, ( y - s * .75 ) / H, ( left + w ) / W, ( y + s * .25 ) / H ]; titleHeight = s * .7 / H; cardMap.needsUpdate = true;
}
function resize( w, h ) { W = w; H = h; renderer.setSize( w, h, false ); shutter.resize( w, h ); camera.aspect = w / h; drawTitle(); }
function place( t, cut = t ) {                                       // the shot comes from the frame, never from the moment
	const { shot } = film.at( cut ), v = CAMERA[ shot.name ][ W >= H ? 'wide' : 'tall' ]( shot, t );
	camera.position.set( v[ 0 ], v[ 1 ], v[ 2 ] ); camera.up.set( 0, 1, 0 ); camera.lookAt( v[ 3 ], v[ 4 ], v[ 5 ] ); camera.fov = v[ 6 ]; camera.clearViewOffset(); camera.updateMatrixWorld(); set.pose( t );
	return { shot, lens: { radius: OPEN[ shot.name ] || 0, focus: Math.hypot( v[ 0 ] - v[ 3 ], v[ 1 ] - v[ 4 ], v[ 2 ] - v[ 5 ] ) } };                       // sharp on the point it aims at, in every format
}
function seek( t, { samples = 1, text = true } = {} ) {
	const frame = Math.min( film.frames - 1, Math.round( t * film.fps ) ), at = frame / film.fps, shot = film.at( at ).shot, n = samples === 'film' ? NEED[ shot.name ] : samples;
	shutter.frame( film.open( frame, n ), ( moment, i, count, target ) => {
		openLens( camera, i, count, W, H, place( moment, at ).lens );
		renderer.setRenderTarget( target ); renderer.render( set.scene, camera );
	}, ( picture ) => {
		last.uniforms.map.value = picture; last.uniforms.frame.value = frame; last.uniforms.on.value = text ? ease.rest( span( at, TITLE.from, TITLE.from + .6 ) ) : 0;
		renderer.setRenderTarget( null ); renderer.render( quad, flat );
	} );
}
const project = ( list ) => { const p = list.map( ( v ) => v.clone().project( camera ) ), x = p.map( ( v ) => ( v.x + 1 ) / 2 ), y = p.map( ( v ) => ( 1 - v.y ) / 2 ); return [ Math.min( ...x ), Math.min( ...y ), Math.max( ...x ), Math.max( ...y ) ]; };

resize( W, H ); await renderer.compileAsync( set.scene, camera ); for ( const s of film.shots ) seek( s.from );   // shaders and textures are on the card before frame 0
// Hidden parts, shadow materials and effects are skipped by compileAsync: with those, use warmUp() of scenario-threejs-performance
window.FILM = { ...film, canvas, gl: renderer.getContext(), resize, seek, events: EVENTS, dark: [], light: [],
	texts: ( t ) => ( t >= TITLE.from && t < TITLE.to ? [ { text: TITLE.text, box: titleBox, height: titleHeight } ] : [] ),
	subject: ( t ) => { place( t ); return [ { name: 'hero', box: project( set.subject ) } ]; } };
```

A preview for people calls the same `seek()` from the clock of the audio element:
`FILM.seek( audio.currentTime )`. That loop is the only place where a clock is allowed.

## WebGPURenderer

`await renderer.init()`, then `createShutterGPU( THREE, TSL, renderer, W, H )`. It has the same
`frame()` call, works on WebGPU and on the WebGL 2 fallback, and turns off `frameAutoUpdate`. It
also sets the TSL node `time` to the moment, so water, fire and addons that use `time` follow the
film.

```js
const shutter = createShutterGPU( THREE, TSL, renderer, W, H ), last = new THREE.NodeMaterial();
last.fragmentNode = TSL.texture( shutter.texture ); const screen = new THREE.QuadMesh( last );  // tone mapped on its way to the canvas
shutter.frame( film.open( frame, n ), ( moment, i, count, target ) => {
	openLens( camera, i, count, W, H, place( moment, at ).lens );
	renderer.setRenderTarget( target ); pipeline.render();    // a RenderPipeline with outputColorTransform = false, or renderer.render( scene, camera )
}, () => screen.render( renderer ) );
```

Without `createShutterGPU`, set `renderer.frameAutoUpdate = false` and call
`renderer.updateFrame( 1 / fps )` before **every** picture. Otherwise `pass()` draws once and
repeats: 97% of the pixels were wrong, with no message. Drive `time` too, or it counts every picture
drawn so far:

```js
let now = 0; TSL.time.onRenderUpdate( () => now );            // once. Then now = f / film.fps before each picture
```

Compute shaders keep state on the card. Bake them, or restart them at the first frame of the shot.

**Never `await` between the last render and the moment the canvas is read.** A WebGPU canvas is
empty once its frame is over: one picture in two came out white. Let `seek()` draw and return.

**A realistic person** (`PeopleStage` of `scenario-threejs-characters`) brings its own pipeline,
film curve and lens, so there is no `createShutterGPU` here: `frameAutoUpdate = false`, then for
each picture the pose, `renderer.updateFrame( 1 / fps )`, `person.update( camera )`,
`stage.render()`. The complete page is `references/realistic-walk.md` of that skill.

## Things that have a memory

| Thing                                 | Make it a function of time                                                                                                         |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Random numbers                        | `rng( seed )` for lists made once, `hash( ...keys )` for a value per object and frame. Never `Math.random()`                       |
| Camera operator's hand, current, wind | `drift( t, seed )`                                                                                                                 |
| TSL `time`, in a material or an addon | `createShutterGPU()` sets it. Without it, `TSL.time.onRenderUpdate()` as above. Avoid `deltaTime`: it only makes sense added up    |
| Animation clip                        | `poseClip( action, t )`, then `mixer.update( 0 )`. After a clip that plays once, `mixer.setTime()` going back shows the first pose |
| Physics, debris, ropes                | `bake()`: one run at a constant tick, then `at( t )` in any order                                                                  |
| Sparks, bubbles, dust                 | Birth time and closed-form path. No simulation                                                                                     |
| Trails, feedback, eye adaptation      | `replay()`: empty the history, then play the shot from its first frame                                                             |
| Cloth on a runner, a tail             | Point k is where the neck was k x 12 ms ago, plus a wave                                                                           |
| Footage on a screen in the scene      | Decode it before the film: next section                                                                                            |

```js
const fall = bake( { duration: 6, tick: 1 / 120, size: count * 7, quats: bodies.map( ( _, i ) => i * 7 + 3 ),
	start: () => createBodies( rng( 5 ) ), step: ( state, dt ) => stepBodies( state, dt ),
	read: ( state, data, o ) => state.forEach( ( b, i ) => { data.set( [ b.x, b.y, b.z, b.qx, b.qy, b.qz, b.qw ], o + i * 7 ); } ) } );
const pose = fall.at( t );           // same numbers, whatever was asked before

// Trails with afterImage(). Building the node again is the only public way to empty its history. `now` is the clock of TSL.time, declared above.
let trail = null;
const fresh = () => { trail?.dispose(); trail = afterImage( scenePass.getTextureNode(), .9 ); pipeline.outputNode = trail; pipeline.needsUpdate = true; };
const show = replay( { time: film, reset: fresh, draw: ( f ) => { now = f / film.fps; renderer.updateFrame( 1 / film.fps ); place( f / film.fps ); pipeline.render(); } } );
```

**Leave temporal antialiasing out of a film.** Even with its history rebuilt and the shot replayed,
frames differed by up to 233 levels depending on the order of capture. The moments of the shutter
smooth the edges better.

## A clip that loops

The last frame is the one that leads into the first, never its copy: a copy holds one picture for
two frames. Every motion has to close by itself. A crossfade shows two pictures at once.

| Motion                | Closes when                                                                                                                                         |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Rotation, orbit, wave | It makes a whole number of turns: `2 * Math.PI * turns * t / film.duration`                                                                         |
| Hand, flame, wind     | `drift( t * p / film.duration, seed, p )`, with `p` a whole number                                                                                  |
| `keys()`              | Same value at both ends, and at rest there                                                                                                          |
| Sparks, rain, bubbles | The lifetime divides the duration, and the birth time is taken modulo the duration                                                                  |
| Trails, feedback      | `replay( { ..., before: film.frames } )`: one full turn before frame 0. `place()` then gets negative times, so use the first two rows, not `keys()` |
| Physics               | It does not close. Use a closed path                                                                                                                |

Grain needs nothing: it changes at every frame. `film.mjs check --loop` compares the step from the
last frame to the first with the steps around it.

## Footage inside the scene

Measured on a clip that carries its own frame number, 60 frames requested in a shuffled order:

| Way                                                                                                         | Wrong frames                 |
| ----------------------------------------------------------------------------------------------------------- | ---------------------------- |
| Decoded to `ImageBitmap` with WebCodecs before the film                                                     | 0 of 60                      |
| `<video>` from a Blob, wait for `seeked`, `texture.needsUpdate = true`, seek to the **middle** of the frame | 0                            |
| The same, seek to `n / fps`                                                                                 | 19, one frame early          |
| The same, without `needsUpdate`                                                                             | 43 to 47                     |
| No wait                                                                                                     | 59                           |
| `<video>` from a server without byte ranges                                                                 | 59, always frame 0, no error |

```js
const clip = document.createElement( 'video' ); clip.muted = true; clip.src = URL.createObjectURL( await ( await fetch( 'clip.mp4' ) ).blob() );
await new Promise( ( ok ) => { clip.oncanplaythrough = ok; clip.load(); } );
const screenMap = new THREE.VideoTexture( clip ); screenMap.colorSpace = THREE.SRGBColorSpace;
const showClip = ( n, fps ) => new Promise( ( ok ) => { const t = ( n + .5 ) / fps, end = () => { screenMap.needsUpdate = true; ok(); }; if ( Math.abs( clip.currentTime - t ) < 1e-6 ) return end(); clip.onseeked = end; clip.currentTime = t; } );
```

`seek()` is then `async`, and waits for `showClip()` before it draws. All moments of one frame use
the same footage frame.
