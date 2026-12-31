# Diagnosis: which number proves which limit

A frame passes through stages that work at the same time: your code, `render()`, the browser's GPU
process, the vertex stage, the pixel stage. The slowest one sets the frame rate. Making another one
faster changes nothing, and it looks like bad luck.

## The order

| Step | Question                                    | Proof                                                       | Reference                                      |
| ---- | ------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------- |
| 1    | Is the machine quiet?                       | Five tries agree within half. `busyMachine: false`          | below                                          |
| 2    | Does it freeze, or is it slow all the time? | `first-visit.mjs`, then `turn.hitchMs` and `reveal.hitchMs` | [warm-up.md](warm-up.md)                       |
| 3    | What limits the steady frame?               | `frame.bound`                                               | the table below                                |
| 4    | Will the tab survive?                       | `memory.textureMB` plus `canvasMB`, and `--cycles 5`        | [memory.md](memory.md)                         |
| 5    | Is the wait a download?                     | `load.transferMB`, `load.firstPictureMs`                    | [phones-and-budgets.md](phones-and-budgets.md) |
| 6    | Does it hold?                               | Five minutes on a real phone                                | [phones-and-budgets.md](phones-and-budgets.md) |

A freeze and a low frame rate are two defects with two causes. Report them apart. A report of "3 fps
on the first turn, fine after" is a compilation, and no amount of merging repairs it.

## The four limits

```
node scripts/tj.mjs measure page.html --profiles desktop,laptop,phone
```

The tool sends frames back to back, repeats at half the resolution, then with one triangle per draw.
What moves the time names the limit. Three of its answers can be used as they are. `gpu: vertices`
needs a fourth test.

| `bound`         | What it saw                                 | Look first at                                                                          | Changes nothing           |
| --------------- | ------------------------------------------- | -------------------------------------------------------------------------------------- | ------------------------- |
| `main thread`   | `cpuMs` at 70% or more of `sustainedMs`     | `appMs` against `renderMs`: your loop, or too many objects                             | Pixel ratio, texture size |
| `gpu: pixels`   | Half resolution takes under 60% of the time | [pixels-and-lights.md](pixels-and-lights.md)                                           | Merging, instancing       |
| `gpu: vertices` | One triangle per draw takes under 60%       | **The unlit test below, before anything else**                                         | Pixel ratio, draw calls   |
| `submission`    | None of the three                           | Draw calls, state changes, buffers sent each frame: [many-objects.md](many-objects.md) | Simpler shaders           |

**After each fix, measure again before choosing the next one.** The limit moves. In
[rescue-example.md](rescue-example.md) it moved from the main thread to the shading after one fix.

### The fourth test: vertices or shading?

One triangle per draw removes the vertices, and the pixels they would have covered. Small triangles
also keep their pixel cost at half resolution, because a GPU shades blocks of 2 x 2 pixels, even for
a triangle that covers one. So expensive shading on dense geometry reads as "vertices".

Draw the same triangles with a plain material:

```
node scripts/limit.mjs page.html          # all four tests, alternating inside one page
```

By hand: `scene.overrideMaterial = new THREE.MeshBasicMaterial()`, then measure again.

| Unlit time             | The limit is                                 | Do                                                                      |
| ---------------------- | -------------------------------------------- | ----------------------------------------------------------------------- |
| Close to the full time | Really the vertices                          | LOD, fewer casters, simplify                                            |
| Far below it           | Shading: lights per pixel, material features | [pixels-and-lights.md](pixels-and-lights.md). Leave the triangles alone |

In the worked example, 27.8 million triangles took 84 ms lit by sixty lamps and 5.6 ms unlit. LOD
first would have been days of work on the wrong stage. `perf_panel.js` runs this test when it
receives an `unlit` material. Its verdicts were checked on six built-in causes and three backends:
17 right answers, and one refusal on a disturbed run. The same six causes drawn through a `pass()`
with a bloom, on both backends of `WebGPURenderer`: 11 right answers and one refusal.

## The busy machine trap

The same page, the same code, read 2.3 ms per frame, then 22 ms within the same minute. Another
browser was using the GPU. A before and after taken an hour apart can show any gain you like.

- **Close what draws:** other browser windows, video calls, screen recorders, a 3D editor, another
  agent running a browser. Check the load of the machine first.
- **Quote the best of five tries.** Interference only adds time, so the lowest try is the nearest to
  the truth. A median of disturbed tries is a disturbed figure.
- **Compare inside one run.** Before and after open one after the other, or alternate, in the same
  minute. Never compare with a number from this morning, or from another machine.
- **Read `busyMachine`.** When it is true, the tries differ by more than half, and no time of that
  run counts: `bound` and `hitchMs` included.
- **It has a blind spot.** A machine that is busy during all five tries looks steady and slow.
  Measure an almost empty page first: it reads under 2 ms on a quiet desktop. When it does not,
  wait.
- **Counts do not lie.** Draw calls, triangles, programs, textures and bytes are the same on a busy
  machine. When times cannot be trusted, argue with counts and say so.

## What does this one thing cost?

`tj.mjs measure page.html --toggle NAME` draws the frame with and without one named object or
effect, alternately. Two separate runs cannot be subtracted. Use it to rank suspects once the limit
is known: the mist, the reflection, the crowd.

## What still happens when nothing moves?

`frame.perFrame` counts what reaches the graphics API on a settled page: passes, submits, copies,
buffer writes, mip chains, pipelines. Anything there on a still page is work for nothing. Pipelines
must read 0. The usual sources and their cures: [hidden-costs.md](hidden-costs.md).

## Numbers that mislead

| Number                                              | Why                                                                                                               |
| --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Frames per second                                   | Capped by the display. 60 can hide 3 ms or 16 ms, and a drop to 30 can be 17 ms                                   |
| A picture score such as an average color difference | It passed a version whose pots were faceted at close range. Open the hardest crop at full size                    |
| `renderer.info.render.calls` after a composer       | It holds the last pass only. Set `info.autoReset = false`, reset once per frame                                   |
| `renderer.info.render.calls` on WebGPURenderer      | It counts calls to `render()`. Read `drawCalls`                                                                   |
| Draws of a `BundleGroup` or a `BatchedMesh`         | Thousands of objects read as one. The work is still there                                                         |
| Time around `render()` on WebGPURenderer            | The first use of a pipeline freezes the picture while the main thread stays free                                  |
| GPU timer                                           | It under-reports vertex work: 2.9 ms on a page that could not sustain better than 5.3                             |
| Back-to-back frames on WebGL without `gl.flush()`   | The browser joins frames and shades only the last: 0.3 ms where the truth was 6                                   |
| Processor slowdown in developer tools               | It slows your code only. The GPU, the bandwidth and the heat are unchanged                                        |
| `turn.hitchMs` on a page tested before              | Compiled shaders are kept, even for a fresh browser: 70 ms read, 1,876 for a first visitor. Use `first-visit.mjs` |

## By hand, when the tool cannot open the page

A page behind a login, inside an app, or on a phone. `scripts/perf_panel.js` runs the same tests
inside the page: one import, the renderer, the scene, the camera and the function that draws one
frame. On `WebGPURenderer` it gives each frame its own number, so a `pass()`, a bloom or an
occlusion is really drawn each time. A stopwatch of your own needs `renderer.updateFrame()` before
each frame too, or it times one triangle.

```js
const { measureHere } = await import('./perf_panel.js');
renderer.setAnimationLoop(null);                                     // nothing else may draw
const unlit = new THREE.MeshBasicMaterial();
console.log(await measureHere({ renderer, scene, camera, frame, unlit }));  // frame(ms): updates and render
renderer.setAnimationLoop(frame);
```

Without access to the code, in this order, watching the time of a frame in the performance tab:

1. Make the window a quarter of its area. Much faster: pixels.
2. Turn the camera to an empty side. Much faster: objects, triangles or pixels. No change: your own
   code or something drawn everywhere.
3. Record three seconds. Long yellow blocks inside `render`: separate objects. Outside it:
   application code. An idle main thread and a late picture: the GPU or its process.
4. Record the first turn after a fresh load. One long block: compilation or an upload.

## What the main thread hides

When `appMs` is the larger part, the renderer is innocent. Usual causes, most frequent first:

- raycasting every triangle on `pointermove`: at most once per frame, against simple shapes, or
  `three-mesh-bvh` with `firstHitOnly`;
- updates for things nobody sees: three.js skips the draw, your loop goes on computing the mixer,
  the physics and the matrices. Stop them by zone;
- new `Vector3`, arrays or closures each frame: the collector stops the page for several ms, seen as
  a regular spike;
- React state set in the frame loop;
- instance matrices all written again when three of them moved.
