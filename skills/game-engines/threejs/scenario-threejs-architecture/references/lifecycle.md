# Life cycle: build, release, lose, recover

`core/dispose.js`, `core/stage.js` and `core/app.js` of the skeleton do everything on this page.
Read it to check another project, or to explain a leak.

## What to release

Removing an object from the scene frees nothing. three.js keeps geometries, textures, programs and
shadow maps until `dispose()`.

| Object                                                       | Call                                                                                                                                                                | Often forgotten                       |
| ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------- |
| Geometry, material                                           | `.dispose()`                                                                                                                                                        | Materials in an array                 |
| Texture                                                      | `.dispose()`, and `.source.data.close()` when the picture is an `ImageBitmap` from a GLB. Close it only with the last user: a file kept in a cache comes back white | Yes, `close()`                        |
| `scene.environment`, `scene.background`                      | `.dispose()`. The filtered copy goes with it                                                                                                                        | **Yes: 39 MB each time for a 2K sky** |
| Light with a shadow                                          | `light.dispose()`                                                                                                                                                   | **Yes: 17 MB for a 2048 map**         |
| `InstancedMesh`, `BatchedMesh`                               | `.dispose()`: buffers of the instances                                                                                                                              | Yes                                   |
| `SkinnedMesh`                                                | `skeleton.dispose()`: bone texture                                                                                                                                  | Yes                                   |
| Render target, pass, `RenderPipeline`                        | `.dispose()`                                                                                                                                                        | Yes                                   |
| Compute kernel, storage buffer (`instancedArray`, `storage`) | `kernel.dispose()`, `buffer.value.dispose()`                                                                                                                        | Yes                                   |
| Controls, `Timer`, loaders with workers                      | `.dispose()`                                                                                                                                                        | Yes                                   |
| Listeners                                                    | One `AbortController`, `{ signal }` on each, one `abort()`                                                                                                          |                                       |
| `ResizeObserver`, `IntersectionObserver`                     | `.disconnect()`                                                                                                                                                     |                                       |
| `WebGLRenderer`                                              | `.setAnimationLoop(null)`, `.dispose()`, then `.forceContextLoss()`                                                                                                 | The last one                          |
| `WebGPURenderer`                                             | `.setAnimationLoop(null)`, `await .dispose()`                                                                                                                       | The `await`                           |

- **Shared material still in use elsewhere?** Disposing it is safe: it comes back at the next frame,
  at the cost of one upload. When the app closes, dispose it too: one left alive keeps in memory
  every `WebGLRenderer` that drew it. 8 of 8 old renderers stayed, 1 of 8 after.
- **One `Scene` for all worlds.** `WebGPURenderer` keeps a background sphere for each `Scene` it has
  drawn with an environment behind: about 38 KB per world, for good. The stage owns the scene and
  the world fills it.
- **The JavaScript heap does not show any of this.** Its graph stays flat while the graphics card
  fills up.

Without release, the Wave Box, a small scene, kept 792 geometries and 426 MB after 20 returns on
WebGPU. With it: 0 and 0. Dropped renderers are worse: 20 of them held 3.0 GB on WebGL, with a
warning about contexts, and 3.7 GB on WebGPU without any message.

## Prove it

`window.__TJ_APP.mount()` and `unmount()` are in `main.js`. Run both renderers, because each hides
something from the other:

```bash
node "$E/scripts/tj.mjs" measure dist/index.html --root . --cycles 20
node "$E/scripts/tj.mjs" measure dist-webgpu/index.html --root . --cycles 20
node "$E/scripts/tj.mjs" measure dist/index.html --root . --cycles 5 --param whole=1    # the whole page, renderer included
```

_Pass:_ everything under `cycles.grew` is 0, and `renderersMade` equals `renderersDisposed`. A leak
ends with exit code 2.

## Hot reload

The rule is a boundary: one module accepts the edit, and it knows how to release the old version.

```js
if (import.meta.hot) {
  import.meta.hot.accept('./world.js', (next) => { if (next) app.open(next); });  // undefined after a typing error
}
```

`app.open(next)` closes the old world with its own `dispose`, then builds the new one on the same
stage, with the same state. Camera, sliders and clock stay.

- `import.meta.hot.accept()` alone, pasted without release, is worse than nothing: ten saves gave 11
  renderers, 11 canvases and 11 loops. The computer's fans tell you first.
- An edit in `core/` loads the page again. That is right: the stage itself changed.
- _Gate:_ ten saves, one typing error, one repair. One canvas, one renderer, camera unchanged, 0
  page loads.

## Time, size, visibility

| Event                                | What the stage does                                                                                                                    |
| ------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| Tab hidden, laptop asleep, long task | `timer.connect(document)`, and a step of 0.1 s at most. After a stall of 3 seconds the world moved by 0.11                             |
| Element resized                      | `ResizeObserver` on the host. `setSize(w, h, false)`: CSS owns the size on the page. Draw at once, because `setSize` clears the canvas |
| Host hidden, size 0                  | Keep the last size. An aspect of 0 / 0 gives an empty picture until the next resize                                                    |
| Window moved to another screen, zoom | Compare `devicePixelRatio` in each frame. No event covers all cases                                                                    |
| Scrolled away                        | `IntersectionObserver`: 0 draws, then on again                                                                                         |
| Nothing moves                        | `params.loop: 'demand'`: 0 draws in a second at rest, one after a change                                                               |

Cap the pixel ratio at 2, or 1.25 to 1.5 on a weak phone. A ratio of 3 has 2.25 times the pixels
of 2.

## Lost graphics

|                    | `WebGLRenderer`                                                                                                     | `WebGPURenderer`                                                 |
| ------------------ | ------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| When               | Too many contexts, driver reset, phone in the background                                                            | Driver reset, card changed, browser process gone                 |
| What three.js does | Sends geometries, textures and programs again. What was drawn once stays empty                                      | Logs one error, then `render()` returns without drawing, forever |
| What you do        | On `webglcontextrestored`, draw again what was drawn once, then ask for one frame, or an on-demand page stays empty | Build a new stage: `renderer.onDeviceLost = ...`                 |

Drawn once means: a PMREM made with `fromScene()`, such as `RoomEnvironment`, a baked target, a
shadow map with `autoUpdate = false`. No error tells you. An environment loaded from a file comes
back by itself, which is why the skeleton needs nothing more. Code: `memory.md` in
`scenario-threejs-performance`.

On `WebGPURenderer`:

```js
const report = renderer.onDeviceLost;
renderer.onDeviceLost = (info) => { report.call(renderer, info); rebuild(); };   // keep the default: it marks the renderer as lost
```

`rebuild()` in `app.js` keeps values, clock and camera. It was tested by ending the graphics process
of Chrome: a new renderer, the same view, frames again, plain and in React.

Test WebGL with `tj.mjs measure --loss`: the picture after must equal the picture before. Safari on
iPhone reports a lost WebGPU device in another way: see `scenario-threejs-webgpu`.
