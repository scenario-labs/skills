# Prove a chain

An effect that nobody can name and nobody misses should go. `scripts/prove_chain.mjs` renders one
frame with everything on, then once with each effect off. It writes the difference maps, a sheet and
the numbers.

## The page tells the script how

```js contract
// chain and film are yours. rebuild( without ) builds the chain again without these effects.
// renderer: your WebGPURenderer after init(), or a WebGLRenderer. draw( t, dt ) places everything for time t and calls chain.render( dt, t ).
export function exposeProof( { renderer, effects, rebuild, draw } ) {
	const without = new Set(), nodes = renderer.isWebGPURenderer; let now = 0; renderer.setAnimationLoop?.( null ); if ( nodes ) renderer.frameAutoUpdate = false;   // frames are stepped here
	const step = async ( t, dt ) => { if ( nodes ) renderer.updateFrame( dt || 1 / 60 ); await draw( t, dt ); };   // without updateFrame() the scene passes keep one picture, and every effect seems to do nothing
	window.__TJ_POST = {
		renderer: ! nodes ? 'webgl' : renderer.backend.isWebGPUBackend ? 'webgpu' : 'webgl2 fallback', effects,   // e.g. [ 'ao', 'dof', 'bloom', 'grain' ]
		async set( name, on ) { on ? without.delete( name ) : without.add( name ); await rebuild( [ ...without ] ); },
		async frame( t ) { now = t; for ( let i = 24; i >= 0; i -- ) await step( t - i / 60, 1 / 60 ); },   // temporal passes need their history
		async hold( n ) { for ( let i = 0; i < n; i ++ ) await step( now, 0 ); },   // time stands still, frames go on
	};
}
```

```bash
node "$W/scripts/prove_chain.mjs" page.html --at 2.4,9 --size 1280x720 --out captures/proof
node "$W/scripts/prove_chain.mjs" page.html --at 2.4 --backend webgl --out captures/proof-fallback
```

It needs the toolkit of `scenario-threejs-expert` beside this skill, or `TJ_LIB` set to its
`tj_lib.mjs`. State the renderer in the page: two runs with the same numbers may be the same
renderer twice.

## Read it

| Number                                   | Good                                      | If not                                                                     |
| ---------------------------------------- | ----------------------------------------- | -------------------------------------------------------------------------- |
| Share of pixels an effect changes        | Between 0.2% and 25% in at least one shot | Below: it shows nothing, remove it. Above: it is a filter                  |
| Mean, per effect                         | Within 8%, except the LUT                 | Bloom or vignette sets the exposure. Lower it, then fix the light          |
| Darkest 5% of the picture                | Raised by 3 levels at most                | Haze: bloom                                                                |
| Flat steps, grain off                    | Under 12 pixels, 1 to 2 with dithering    | Bands in dark skies                                                        |
| Still frame, grain off: pixels that move | Under 0.2%                                | 0.1% is the jitter of TRAA. More: passes of different sizes, or no history |

Then look at the maps. Occlusion must draw contacts, not outlines around people. Lens blur must
leave the subject gray, which means unchanged. Bloom must sit around lamps only. Antialiasing must
draw lines, not areas.

Grain and dithering change no pixel by more than 6 levels when they are right. Judge them at full
size, on the darkest gradient.

## Cuts and thin lines

One command, two proofs. Paste this block, call it once, and open the page with the script.

```js film-proof.js
// build( { aa } ) returns a new chain without grain: aa false leaves the antialiasing out. pose( t ) puts the camera and everything that moves where they are at time t.
// cuts: the times at which a new shot starts. thin: [ { at, box: [ x, y, w, h ], across: 'y' } ], a box in pixels that one thin line crosses from side to side during a slow move.
export function exposeFilm( { renderer, cuts, thin = [], build, pose } ) {
	const dt = 1 / 60, gpu = renderer.backend.isWebGPUBackend; let n = 0, chain; renderer.setAnimationLoop( null ); renderer.frameAutoUpdate = false;   // frames are stepped here. Without these two lines the scene passes keep one picture
	const tick = ( t, step, cut ) => { renderer.updateFrame( step || dt ); n ++; pose( t ); if ( cut ) chain.cut(); chain.render( step, t ); }, even = () => { while ( n % 12 ) { renderer.updateFrame( dt ); n ++; } };   // the occlusion pattern repeats every 12 frames: both runs must be at the same step
	const done = () => gpu ? renderer.backend.device.queue.onSubmittedWorkDone() : renderer.backend.gl.finish();
	window.__TJ_FILM = { renderer: gpu ? 'webgpu' : 'webgl2 fallback', cuts, thin,
		async cold( t ) { chain = await build( { aa: true } ); tick( t, 0, true ); even(); tick( t, 0, true ); await done(); },   // the first frame only builds the shaders
		async play( t, withCut ) { chain = await build( { aa: true } ); even(); for ( let i = 24; i > 0; i -- ) { tick( t - i * dt, dt, i === 24 ); if ( i % 8 === 0 ) await done(); } tick( t, dt, withCut ); await done(); },
		async drift( t, frames, aa, read ) {
			chain = await build( { aa } ); const c = renderer.domElement, k = new OffscreenCanvas( c.width, c.height ).getContext( '2d', { willReadFrequently: true } );
			for ( let i = - 24; i < frames; i ++ ) { tick( t + i * dt, dt, i === - 24 ); if ( i >= 0 ) { k.drawImage( c, 0, 0 ); read( k.getImageData( 0, 0, c.width, c.height ).data, c.width ); } await done(); }   // the canvas is read right after the drawing, in the same task
		},
	};
}
```

The call for the film of [sequence.md](sequence.md), whose block `film.js` exports what it needs:

```js proof-use
import { exposeFilm } from './film-proof.js';
import { createChain } from './chain_webgpu.js';
import { renderer, set, camera, mirror, shots } from './film.js';
import { createSequence, fitShots } from './sequence.js';

const sequence = createSequence( fitShots( shots, camera.aspect ) ); let chain = null;
exposeFilm( { renderer, cuts: sequence.starts.slice( 1 ), thin: [ { at: 2, box: [ 645, 138, 60, 49 ] } ],
	build( { aa } ) { chain?.dispose(); return chain = createChain( renderer, set.scene, camera, { mirrors: [ mirror ], aa: aa ? 'traa' : 'none', grain: 0, dithering: false } ); },
	pose( t ) { const { focus } = sequence.play( camera, t ); chain.uniforms.focus.value = focus; } } );
```

```bash
node "$W/scripts/prove_cuts.mjs" page.html --size 1280x720 --out captures/cuts
node "$W/scripts/prove_cuts.mjs" page.html --size 1280x720 --backend webgl --out captures/cuts-fallback
```

| Test                   | How                                                                                                                                      | Limit                                                                                                     | The film of five shots                                   |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| A cut leaves no trace  | The first frame after a played cut is compared with a cold start at the same time. Then once more without `cut()`                        | Under 0.2% of the pixels differ by more than 6 levels. Without `cut()`: at least 1%, or the test is blind | 4 cuts, both backends: 0.00%. Without `cut()`: 27 to 41% |
| A thin line stays calm | The light of the line, summed across it in each column of a box, from frame to frame in a slow move. Then once more without antialiasing | Under 10%                                                                                                 | 7%. Without antialiasing: 31%                            |

- `cuts` are the start times of the shots: `sequence.starts.slice( 1 )`.
- That first frame has no history yet, so its edges are rough. The next ones settle. For a still,
  draw 24 frames.
- `box` holds one line on a plain background, with 8 pixels free above and below, even at the end of
  the 40 frames.
- Leave grain and dithering out, as `build()` does. They change every pixel of every frame.
- Exit code 0: both hold. 2: a limit is broken, a test is blind, or the page has errors. The sheet
  shows the three pictures of each cut side by side.

## By eye

1. The frame without the chain. It must already work: light, exposure, subject. If not, stop and go
   to `scenario-threejs-look`.
2. Full-size crops: the outline of the subject, a lamp, the darkest corner.
3. A slow move, watched once at normal speed. Then a fast one.
4. Open all three formats and look.
