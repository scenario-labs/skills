# A mirror or a wet floor in the chain

`createMirror( mesh, options )` from `scripts/mirror.js` turns a flat plane into a wet floor, a
varnished floor or a mirror, for the chain of [chain-webgpu.md](chain-webgpu.md). WebGPU and the
WebGL 2 fallback gave the same numbers. On `WebGLRenderer`, use the mirror of
`scenario-threejs-look`.

## Contents

- Planar mirror, or screen-space reflections
- Use it
- What a mirror does to each effect
- Blur by distance
- Cost
- Traps

## Planar mirror, or screen-space reflections

| Situation                                                                | Take    | Why                                                                     |
| ------------------------------------------------------------------------ | ------- | ----------------------------------------------------------------------- |
| One flat floor or wall, a place that people look at                      | Planar  | It shows what is outside the frame, behind things, and their undersides |
| A film with cuts                                                         | Planar  | It has no history, so it is right on the first frame after a cut        |
| The camera looks down                                                    | Planar  | See below: half of the reflection is not in the picture                 |
| Thin lamps, wires, letters                                               | Planar  | A ray march steps over them                                             |
| Several planes, stairs, curved or bumpy surfaces                         | `ssr()` | One planar mirror per plane, and each draws the scene again             |
| A scene with thousands of draw calls, and a pre-pass that already exists | `ssr()` | A few full-screen passes, whatever the scene holds                      |
| Reflections so rough that no shape is left                               | Neither | The environment map, plus baked light                                   |

A simple test: a floor seen at 15 degrees below the horizon mirrors what is 15 degrees above it. If
the frame does not reach that high, a screen-space pass has nothing to show. Counted with rays on
the set of [sequence.md](sequence.md):

| Camera                         | Mirrored points outside the frame | Hidden or turned away | Sky |
| ------------------------------ | --------------------------------- | --------------------- | --- |
| 0.55 m high, 28 mm, tilted up  | 0%                                | 0%                    | 0%  |
| 3.4 m high, 32 mm, tilted down | 35%                               | 10%                   | 7%  |

## Use it

Copy `mirror.js`, `shots.js`, `chain_webgpu.js` and `set.js` (the set of [sequence.md](sequence.md),
or yours) beside this block.

```js mirror-use
import * as THREE from 'three/webgpu';
import { createChain } from './chain_webgpu.js';
import { createMirror, puddles } from './mirror.js';
import { setLens } from './shots.js';
import { createSet } from './set.js';

const renderer = new THREE.WebGPURenderer( { antialias: false } );               // no reversedDepthBuffer: the mirror would show hidden things
renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.25; renderer.shadowMap.enabled = true;
renderer.setPixelRatio( Math.min( devicePixelRatio, 2 ) ); renderer.setSize( innerWidth, innerHeight ); document.body.append( renderer.domElement ); await renderer.init();
const set = createSet( renderer ), camera = new THREE.PerspectiveCamera( 40, innerWidth / innerHeight, 0.1, 120 );

const mirror = createMirror( set.floor, { wet: puddles( 1.6, 0.5 ), scale: 0.5 } );   // a dry shop floor with varnish: { wet: 1, rough: 0.03, f0: 0.05, darken: 0 }
const chain = createChain( renderer, set.scene, camera, { aa: 'traa', dof: { focus: 7, stop: 2.8, max: 14 }, mirrors: [ mirror ] } );
const pose = ( t ) => { camera.position.set( 2.6 - 0.3 * Math.sin( t * 0.2 ), 0.55, 7.4 ); camera.lookAt( 0.4, 1.3, 0 ); setLens( camera, 28 ); chain.uniforms.focus.value = 7.6; };
pose( 0 ); await chain.compile(); chain.render( 0, 0 );                          // one picture before the page is shown: compile() does not reach the mirrored scene

const timer = new THREE.Timer(); timer.connect( document );
renderer.setAnimationLoop( () => { timer.update(); const t = timer.getElapsed(); pose( t ); chain.render( Math.min( timer.getDelta(), 0.1 ), t ); } );
addEventListener( 'resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize( innerWidth, innerHeight ); } );
```

| Option                                     | Wet street               | Varnish  | Mirror   |
| ------------------------------------------ | ------------------------ | -------- | -------- |
| `wet`: 0 dry, 1 a pool, a number or a node | `puddles( size, share )` | 1        | 1        |
| `rough`: blur of the pool, in radians      | 0.006                    | 0.03     | 0        |
| `dry`: blur of the damp part               | 0.09                     | not used | not used |
| `f0`: reflectance seen from straight above | 0.03                     | 0.05     | 0.9      |
| `darken`: wet stone is darker              | 0.45                     | 0        | 0        |

## What a mirror does to each effect

| Effect                                        | Without care                                                                                                                              | What the module does                                                                                                                                                  |
| --------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Depth                                         | The floor writes its own depth, not that of the image. Lens blur treats a mirrored lamp as if it lay on the floor                         | Nothing, and that is right most of the time: the subject and the floor at its feet share the focus. For the reflection of a far lamp in the foreground, raise `rough` |
| Velocity                                      | The floor slides fast in a side track, but the image in it hardly moves. With the velocity of the floor, history lands in the wrong place | It writes the velocity of the image: that of a point as far behind the surface as the object is in front of it                                                        |
| `traa`, error on the floor in a slow track    | 0.47, no better than no antialiasing (0.49)                                                                                               | 0.32                                                                                                                                                                  |
| `taau`, the same                              | 1.76                                                                                                                                      | 0.63                                                                                                                                                                  |
| Shutter blur, track at 2 m/s                  | 0.91, worse than no blur (0.54)                                                                                                           | 0.50                                                                                                                                                                  |
| Bloom from the emissive attachment            | Lamps in the mirror do not glow. With the picture in `emissiveNode`, the whole floor glows                                                | Only the part above 1 goes to the attachment                                                                                                                          |
| Occlusion                                     | It is computed for the floor. The mirrored things have none                                                                               | Keep the `picture` option of the occlusion at 0.25 to 0.3, or the reflection right under the subject goes dark                                                        |
| A cut                                         | The mirror is drawn for the new camera at once                                                                                            | Nothing to do. `chain.cut()` clears the history of the chain                                                                                                          |
| `setViewOffset()`, a panel beside the subject | r188 mirrors the offset with the camera                                                                                                   | Nothing to do. A lamp in the mirror was found 0.1 pixel from its expected place, with and without an offset of 160 pixels, with `traa` and `taau`                     |

Errors are in levels of 255, averaged over the floor, against a settled picture or the average of 48
moments. An object that moves in the mirror has no velocity of its own there: the image is treated
as still, and the color clamp of the temporal pass does the rest.

## Blur by distance

A rough floor keeps the reflection of a stool leg sharp where it stands, and spreads that of a lamp
10 m away. The width of the blur is `rough` times the share of the path that lies behind the
surface: 0 at the contact, near 1 far away. The module reads the depth of the mirrored picture for
that. A tap counts only if the cone of its own distance reaches the pixel, so a far lamp does not
bleed over a near leg.

At a low angle the cone is long and narrow. That is why wet streets show vertical streaks. A round
blur looks like frosted glass.

## Cost

One frame of the set, whole chain:

|                                                              | Draw calls                                 | Triangles |
| ------------------------------------------------------------ | ------------------------------------------ | --------- |
| No mirror                                                    | 254                                        | 62,255    |
| With `createMirror()`                                        | 300                                        | 75,289    |
| Two houses at the back left out: `mirror.hidden.push( ... )` | 292                                        | 75,193    |
| `reflector()` left at `bounces: true`, with a pre-pass       | the mirrored scene is drawn twice: 46 more |           |
| `ssr()` on the picture alone                                 | 6 more, each a full-screen pass            |           |

- The mirror draws every object that its camera sees, once per frame. Shadow maps are shared.
- `scale: 0.5` is a quarter of the pixels of the canvas. It follows the canvas, not the `scale` of
  the chain: with `taau` at 0.67, take 0.35.
- Put grass, small things and houses in the dark in `mirror.hidden`. They are hidden only while the
  mirror renders. Do not use layers for this: a different layer mask makes every shadow map draw
  again, 82 calls here.

## Traps

| Seen                                                                               | Cause                                                                     | Fix                                                                              |
| ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Hidden things show in the mirror                                                   | `reversedDepthBuffer: true`                                               | Ordinary depth, and a larger `near`                                              |
| Every lamp twice on the floor                                                      | The mirror and the highlights of the material both show it                | `specularIntensity = 0`, as the module does                                      |
| The first second stutters                                                          | `compileAsync()` does not reach the mirrored scene                        | Draw one picture before the page is shown                                        |
| Black picture on WebGPU, right on the fallback, "multisampled flag" in the console | `reflector()` with `samples: 4`: its depth is read as an ordinary texture | Leave `samples` at 0, even with `aa: 'msaa'` or on a phone                       |
| The mirror shows nothing                                                           | The plane faces away                                                      | It mirrors on the side of its normal. A floor needs `rotation.x = - Math.PI / 2` |
| The mirror stays sharp and flat, with no puddles                                   | The floor is `transparent`, so it is not in the pre-pass                  | Keep it opaque                                                                   |
