---
name: scenario-threejs-performance
description: Use when a three.js or React Three Fiber page is slow, hot, or freezes. Covers low fps, jank, stutter, a freeze the first time the camera turns or an effect appears, "smooth on my laptop, slow on phones", a tab that reloads or a canvas that goes blank on iPhone, a phone that heats up, too many draw calls or triangles, a fan that spins; shader compile stalls, compileAsync that changes nothing, warm-up, loading screen, first picture, LCP; InstancedMesh, BatchedMesh, mergeGeometries, BundleGroup, LOD, culling; many lights, shadow cost, pixel ratio, overdraw, adaptive quality; memory leaks, dispose, texture memory, KTX2, lost WebGL context or WebGPU device; performance budgets, profiling, testing on a real phone, WebGLRenderer or WebGPURenderer slower than expected.
license: MIT
---

# Three.js Performance

A beginner has a list of optimizations. An expert has one number that says which stage is the
slowest, repairs only that one, and measures again, because the limit has moved. Most of the listed
tricks change nothing on a given page, and each one costs days or detail.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## Decide first

| Question                                        | Default                                                            |
| ----------------------------------------------- | ------------------------------------------------------------------ |
| Slow all the time, or frozen at times?          | Measure both. They are two defects with two causes                 |
| On which device must it hold, and for how long? | A mid-range Android phone in portrait, five minutes                |
| Which view is judged?                           | The heaviest one people reach, not the opening one                 |
| What may the picture lose?                      | Nothing visible at full size, near objects included                |
| May the renderer change?                        | No. It rarely repairs a slow page, and it can make it slower       |
| Can the assets be exported again?               | Ask. Without it, texture memory only moves through size and format |

## Workflow

**1. Keep the picture and the start.** Capture the same cameras before touching anything, one of
them as close as a visitor can get.

```
node scripts/tj.mjs capture page.html --out before --cameras cams.json --at 2
```

**2. Check that the machine is quiet.** The same page read 2.3 ms, then 22 ms a minute later,
because another program used the GPU. Close other browsers, calls and recorders. Quote the best of
five tries. Compare before and after inside one run, never with a number from this morning. When
`busyMachine` is true, no time of that run counts. A machine busy from start to end is not detected:
an almost empty page must read under 2 ms. Counts (draws, triangles, programs, bytes) stay true on a
busy machine. _Gate:_ five tries within half of each other.

**3. Measure once, on three profiles.**

```
node scripts/tj.mjs measure page.html --profiles desktop,laptop,phone --budget budget.json
node scripts/limit.mjs page.html                      # this skill: four tests that name the limit
node scripts/first-visit.mjs page.html                # this skill: the freeze a first visitor gets
```

Read the freeze first. Above 50 ms, the page freezes when something first comes into view: step 5.
Trust `first-visit.mjs` over `turn.hitchMs`: the system keeps compiled shaders, so a page tested
before looks smooth, in a fresh browser too. One page read 70 ms where a first visitor gets 1,876.
Then the limit of the steady frame: step 4. `frame.perFrame` lists what reaches the graphics API
once the page is settled (passes, submits, copies, buffer writes, mip chains, pipelines), and the
gate fails when pipelines are still created on every frame. To rank suspects, `--toggle NAME` gives
the cost of one named object, with and without it, alternately.

**4. Repair the stage that limits, and nothing else.**

| The limit is            | Proof                                                             | Do, in this order                                                                              | Stop doing               |
| ----------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------ |
| Main thread, own code   | `cpuMs` is 70% of the frame, mostly `appMs`                       | Raycasts, updates out of view, allocations                                                     | Everything about the GPU |
| Main thread, `render()` | Same, mostly `renderMs`                                           | Share materials, then group objects, then [hidden-costs.md](references/hidden-costs.md)        | Pixel ratio              |
| Pixels                  | Half resolution: under 60% of the time                            | Pixel ratio, blended layers, effects at half size                                              | Merging, instancing      |
| Shading                 | Unlit material: under 60%, and far below the half resolution time | Lights per pixel, glowing things unlit, plainer materials                                      | LOD                      |
| Vertices                | One triangle per draw: under 60%, and unlit stays high            | LOD by zone, fewer shadow casters                                                              | Pixel ratio, draw calls  |
| Submission              | None of these                                                     | Group objects, then what `frame.perFrame` shows: [hidden-costs.md](references/hidden-costs.md) | Simpler shaders          |

`tj.mjs measure` can say `gpu: vertices` when the cost is shading on small triangles: run
`limit.mjs` before starting any LOD work. Details, manual method and misleading numbers:
[references/diagnosis.md](references/diagnosis.md). Fixes:
[many-objects.md](references/many-objects.md),
[pixels-and-lights.md](references/pixels-and-lights.md), and the costs that three.js does not
announce, each with its count and its cure: [hidden-costs.md](references/hidden-costs.md). _Gate:_
the time of that stage moved. If it did not, undo the change.

**5. Remove the freezes.** `await renderer.compileAsync(scene, camera)` is not a warm-up. On
`WebGPURenderer` it skips everything out of view or hidden. On `WebGLRenderer` it skips shadow
materials and every post effect. It never sends textures, and on WebGL the driver still finishes
each program at its first real draw. Use `warmUp()` from
[references/warm-up.md](references/warm-up.md) behind the loading screen, with the final lights,
everything that may appear in the scene, and the loop stopped. It moves the wait behind the loading
bar and does not remove it, so build fewer kinds of materials too. _Gate:_ `first-visit.mjs` passes:
under 50 ms.

**6. Measure again, choose again.** Back to step 3. Stop when the budget holds on the weakest
profile, or when a fix costs more in code or in picture quality than it brings.

**7. Check memory and exits.** `textureMB` plus `canvasMB` against the budget. `--cycles 5` when
scenes come and go. `--loss` for a lost context. See [references/memory.md](references/memory.md).

**8. Prove that the picture is the same.** Capture the same cameras, run
`tj.mjs compare before/x.png after/x.png` on each, then open the nearest and most detailed crop at
full size, side by side. An average passes while a pot on the front table has facets.

**9. Test on a real phone.** The phone profile slows the processor and keeps your GPU. It never
proves a phone frame rate. Method and on-screen panel:
[references/phones-and-budgets.md](references/phones-and-budgets.md). No phone: write "not tested on
a phone" and send the test link.

A complete example, with the numbers of each step:
[references/rescue-example.md](references/rescue-example.md).

## Numbers

| Value                                     | Relative to                                                                             |
| ----------------------------------------- | --------------------------------------------------------------------------------------- |
| Under 8 ms sustained                      | Desktop frame that leaves room at 60 per second (working value)                         |
| 100 to 200 draws, shadow passes included  | Mid-range phone (published)                                                             |
| 300,000 triangles, shadow passes included | Mid-range phone (published, no test given)                                              |
| Pixel ratio 1.5, at most 2                | Phone. A ratio of 3 draws 2.25 times the pixels of 2                                    |
| 128 MiB of textures                       | Phone (working value). One 2048 PNG, JPEG or WebP is 21.33 MiB, in KTX2 2.67 to 5.33    |
| 2.1, 5.4 and 5.3 ms                       | 5,000 separate meshes on WebGLRenderer, WebGPU, WebGL 2 fallback. Desktop, best of five |
| 0.1 ms                                    | The same 5,000 as one `InstancedMesh`, on all three                                     |
| 50 ms                                     | Longest freeze (the long task limit)                                                    |
| About 16                                  | Live WebGL contexts in one page before the oldest goes blank                            |

Budgets for three device classes, each marked measured, published or working:
[references/phones-and-budgets.md](references/phones-and-budgets.md).

## What goes wrong

| Symptom                                                    | Cause                                                     | Fix                                                                                                                                                                    |
| ---------------------------------------------------------- | --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The freeze is still there after `compileAsync`, no warning | Hidden, off-screen, shadow or post programs were left out | `warmUp()`                                                                                                                                                             |
| Smooth in every test, visitors report a freeze             | Compiled shaders were kept from an earlier test           | `first-visit.mjs`                                                                                                                                                      |
| Every fix "gains" something, then nothing                  | Runs taken at different moments on a busy machine         | Best of five, inside one run                                                                                                                                           |
| WebGL frame reads 0.3 ms and the page drags                | Frames sent without `gl.flush()` are joined               | Flush after each frame, as the tools do                                                                                                                                |
| 60 fps, then 30 for no reason                              | A frame that just missed the display refresh              | Read `sustainedMs`, never fps                                                                                                                                          |
| Draws fell from 5,000 to 1, same time                      | `BundleGroup` or `BatchedMesh` hides the count            | Compare times                                                                                                                                                          |
| Instanced copies vanish at the screen edge                 | Bounding sphere computed once, before they moved          | `computeBoundingSphere()`                                                                                                                                              |
| Shadows gone after grouping                                | `SceneOptimizer` returns meshes with shadow flags off     | Set them again, or use `collapse()`                                                                                                                                    |
| Some objects turned dark after zoning lights               | A lit object without a zone gets no lamp                  | Give it a zone; the module names it                                                                                                                                    |
| Frozen shadows wrong after a warm-up                       | The map was drawn while objects were hidden               | `shadow.needsUpdate = true` afterward                                                                                                                                  |
| Freeze when a lamp switches on                             | A new light count recompiles every lit material           | Constant count, `intensity = 0`, and `light.shadow.autoUpdate = light.intensity > 0`: a dark light still draws its shadow map. Not on a light kept at 0 for its shadow |
| Phone is slow, WebGPU expected                             | `http://` on a LAN address has no `navigator.gpu`         | HTTPS, or `adb reverse` with localhost                                                                                                                                 |
| iPhone tab reloads by itself                               | Memory                                                    | Remove copies, halve sizes, KTX2                                                                                                                                       |
| Black canvas after the phone was locked                    | WebGPURenderer does not come back                         | `keepAlive()` in memory.md, pipeline and kernels rebuilt too                                                                                                           |
| An explosion freezes the first time                        | Its kernels were not compiled                             | `warmUp({ kernels })`                                                                                                                                                  |
| Quality jumps up and down                                  | A rule that raises and lowers without memory              | The module in adaptive-quality.md                                                                                                                                      |

## Adaptive quality

Use it when pixels limit the frame and devices vary. Leave it out for a viewer that draws on demand,
for a film, and whenever the limit is not pixels. Two or three levels, pixel ratio and blended
layers only, one raise per session, then no more changes. Module and tests:
[references/adaptive-quality.md](references/adaptive-quality.md).

## Loading

A title or a poster in the HTML comes first, since a canvas does not count as the largest element.
Then the renderer code by `import()`, the first view, the warm-up, and the rest. Mark
`performance.mark('first-picture')`. Meshopt makes geometry smaller on the wire. KTX2 mostly makes
textures smaller on the GPU, and it removes the upload stall. Encoding, formats and loader setup:
`scenario-threejs-assets`.

## Generated assets

A generated model often arrives as one dense mesh with large uncompressed textures. That is a budget
problem before it is a look problem.

- **Where generation wins over code here:** a flat picture of a far city, a crowd or a forest
  instead of its geometry, a baked backdrop, a poster for the first second. Use `scenario-image`,
  `scenario-skyboxes` and `scenario-game-assets`.
- **Lighter mesh:** `scenario-3d` for remeshing to a stated triangle count. Ask for near and far
  versions.
- **How to run it:** `recommend` with quality first, a search for newer models, `model_schema_get`,
  `dry_run`, `model_run`, then `jobs_wait` until nothing is pending. On `no_match`, stop and say so.
  With nobody there to approve a paid run, do not run it: use the simplified original, and list what
  to generate in the report.
- **Before it ships:** triangles against the budget, textures at the size they are seen, scale,
  pivot, one material where possible, and a look from the nearest camera.

## Handoffs

| Need                                             | Skill                           |
| ------------------------------------------------ | ------------------------------- |
| Encode, simplify, LOD files, loading order       | `scenario-threejs-assets`       |
| Structure, cleanup, React Three Fiber re-renders | `scenario-threejs-architecture` |
| Compute, indirect draws, porting                 | `scenario-threejs-webgpu`       |
| Effects at half size, temporal upscaling         | `scenario-threejs-post-cameras` |
| Grass and trees by the thousand, terrain         | `scenario-threejs-worlds`       |
| Light maps, fewer lamps with the same look       | `scenario-threejs-look`         |

All references: [diagnosis](references/diagnosis.md), [warm-up](references/warm-up.md),
[many objects](references/many-objects.md), [pixels and lights](references/pixels-and-lights.md),
[hidden costs](references/hidden-costs.md), [memory](references/memory.md),
[phones, budgets, loading](references/phones-and-budgets.md),
[adaptive quality](references/adaptive-quality.md), [worked example](references/rescue-example.md),
[sources](references/sources.md).

Scripts: [`scripts/limit.mjs`](scripts/limit.mjs) (names the limit from outside),
[`scripts/first-visit.mjs`](scripts/first-visit.mjs) (the freeze with shaders that no cache knows),
[`scripts/perf_panel.js`](scripts/perf_panel.js) (the same tests inside a page, for a phone).

## Report

Give the limit found at each step, the number before and after with the device, the picture side by
side, and what was not tested. A line such as "faster now" is not a result.
