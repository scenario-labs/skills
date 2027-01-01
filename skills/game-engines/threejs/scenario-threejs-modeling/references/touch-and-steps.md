# A machine that visitors touch and take apart

Load this when parts answer a tap, when buttons open the object step by step, or when part names
come in several languages. Then prove it with `model.mjs touch` and `model.mjs open`.

## Contents

1. The page
2. The first opening
3. The test
4. What it finds
5. Traps

## 1. The page

One module. `A` is an `Assembly` with its `explode` rules. `names` is one table per language:
`{ en: { 'train/pinion': 'Pinion', ... }, fr: { ... } }`, one line per part.

```js
// visitor.js
import * as THREE from 'three';

export function visitor( { renderer, camera, A, names, ms = 900 } ) {
  const canvas = renderer.domElement, $ = ( id ) => document.getElementById( id ), ray = new THREE.Raycaster(), at = new THREE.Vector2(), steps = A.stages;
  let lang = Object.keys( names )[ 0 ], chosen = null, step = 0, open = 0, from = 0, began = - 1e9, down = null;
  A.overlap = 0; // one press plays one full stage

  const nameOf = ( part ) => names[ lang ][ part ] ?? '';
  const say = () => { $( 'name' ).textContent = chosen ? nameOf( chosen ) : ''; $( 'step' ).textContent = `${ Math.round( step ) } / ${ steps }`; };
  const go = ( k ) => { step = Math.min( steps, Math.max( 0, k ) ); from = open; began = performance.now(); say(); }; // starts from where the parts are now: a press during the movement never causes a jump
  $( 'next' ).onclick = () => go( step + 1 ); $( 'back' ).onclick = () => go( step - 1 );
  for ( const l of Object.keys( names ) ) $( l ).onclick = () => { lang = l; document.documentElement.lang = l; say(); };

  canvas.addEventListener( 'pointerdown', ( e ) => { down = e.isPrimary ? [ e.clientX, e.clientY ] : null; } ); // a second finger means a pinch
  canvas.addEventListener( 'pointerup', ( e ) => {
    if ( ! down || Math.hypot( e.clientX - down[ 0 ], e.clientY - down[ 1 ] ) > 8 ) return; // more than 8 px: a drag that turns the camera
    const r = canvas.getBoundingClientRect(); at.set( ( e.clientX - r.left ) / r.width * 2 - 1, 1 - ( e.clientY - r.top ) / r.height * 2 ); // the canvas, not the window
    ray.setFromCamera( at, camera ); chosen = A.pick( ray )?.part.name ?? null; say();
  } );

  const frame = () => { // call it before each render
    const t = Math.min( 1, Math.max( 0, ( performance.now() - began ) / ms ) ); open = t === 1 ? step / steps : from + ( step / steps - from ) * t * t * ( 3 - 2 * t ); A.update( open );
  };
  say();
  window.__TJ_APP = { ...window.__TJ_APP, assembly: A, explode: ( t ) => { step = t * steps; began = - 1e9; }, // what the tests read
    visitor: { label: () => $( 'name' ).textContent, nameOf, step: () => step, steps, next: '#next', back: '#back', languages: Object.fromEntries( Object.keys( names ).map( ( l ) => [ l, `#${ l }` ] ) ) } };
  return { frame, go };
}
```

The page holds the canvas, `#name` with `role="status"`, `#step`, two buttons and one button per
language. Dense parts need a search tree, or one tap causes a visible pause. Use `computeBoundsTree`
and `acceleratedRaycast` from three-mesh-bvh, once per geometry.

## 2. The first opening

When closed, the machine is a few merged meshes. The separate parts are built, sent to the GPU and
compiled on first use, in front of the visitor. Do that work behind the loading screen instead:

```js
scene.add( A.build( material ) ); // then lights, shadows, environment, camera: all final
if ( renderer.isWebGPURenderer ) await renderer.init();
await A.prepare( renderer, scene, camera ); // with effects, a fourth argument: () => pipeline.render(), or () => composer.render()
const v = visitor( { renderer, camera, A, names } );
renderer.setAnimationLoop( () => { v.frame(); controls.update(); renderer.render( scene, camera ); } ); // only now
```

`A.prepare()` draws the separate parts once, in the closed position. That picture is identical to
the merged one, so the visitor sees no change. It works on `WebGLRenderer`, WebGPU and the WebGL 2
fallback. Call it before the loop starts. For rooms, effects and other hidden objects, use
`warmUp()` from `scenario-threejs-performance`. Call it after `A.group()`, so that the parts exist
when it looks for them.

## 3. The test

```bash
node "$M/scripts/model.mjs" touch index.html --root .              # mouse at 1280 x 720, then a finger on a phone screen
node "$M/scripts/model.mjs" open index.html --root . --backend webgl   # the freeze on first opening. Run it again without --backend for WebGPU
```

`touch` drives the real page with real taps and clicks. What is under the finger is computed
independently of the page's own code, from the page's geometry, matrices and camera.

| Test                                                                                                   | Gate                                                                                                                    |
| ------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------- |
| Every part with a visible spot gets a tap there, both shut and open. At the other steps, five parts do | The label is the name of that part                                                                                      |
| `next` to the end, `back` to the start                                                                 | One step per press. Each part is back where it stood at that step on the way forward, within 0.01% of the object's size |
| Two quick presses, and one press each way                                                              | The right step, the same picture                                                                                        |
| A tap while the parts move                                                                             | The name of what was under the finger at that moment                                                                    |
| Each language                                                                                          | No empty name, and the label on screen changes with the button                                                          |
| `open`, with shaders that no cache knows                                                               | The worst frame of the first opening is less than 50 ms longer than that of the second                                  |

Options: `--input mouse` or `--input touch` to run only one of them, `--wait MS` for the time a
label may take (3000), `--step PX` for the grid (6). Exit code 2: something failed. The report gives
the part, the point and the label that appeared instead.

`hidden` lists the names that no step shows from this camera. Give them a step or a view that shows
them, or stop promising them. `small` lists those under 24 px across on the phone: a finger misses
them. Let a tap within 12 px of one count, or bring the camera closer at that step.

## 4. What it finds

| Fault in the page                                                     | Seen as                                        |
| --------------------------------------------------------------------- | ---------------------------------------------- |
| Tap position measured from the window, with the canvas below a header | Wrong names, all shifted the same way          |
| A layer of labels over the canvas                                     | `covered`, with the element that takes the tap |
| Parts tested at their closed position while they are drawn open       | Right when shut, wrong when open               |
| `next` ignored while the parts move                                   | Step 1 after two presses                       |
| `back` leaves a part a little off                                     | The step and the part, with the distance       |
| A name forgotten in one language                                      | The language and the part                      |

## 5. Traps

| Seen                                                            | Cause                                                                        | Fix                                                                      |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| The first opening freezes, but all tests of hidden objects pass | The separate parts do not exist before their first use, so no tool sees them | `A.prepare()`, then `model.mjs open`                                     |
| A tap selects while the visitor turns the object                | `click` fires after a drag                                                   | Ignore it when `pointerdown` and `pointerup` are more than 8 px apart    |
| The label keeps the old language                                | Text written once, at the tap                                                | Store the part, not its text. Rewrite the text when the language changes |
| Step 3 looks different when reached from step 2 and from step 4 | Positions added up with each press                                           | Positions computed from the step number only                             |
| Nothing answers near a button                                   | A transparent box around it takes the tap                                    | `pointer-events: none` on the box, `auto` on the button                  |
