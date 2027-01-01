---
name: scenario-threejs-webgpu
description: Use when a three.js page uses or should move to WebGPURenderer, TSL, node materials or compute shaders. Covers choosing WebGPU or WebGL; porting ShaderMaterial, onBeforeCompile, GLSL, EffectComposer or Points to nodes and RenderPipeline; writing Fn, If, Loop, uniform, instancedArray and compute kernels; GPU particles, flocks, boids, cloth, snow, ripples; the WebGL 2 fallback. Also for symptoms such as "it works on WebGPU but not on WebGL", particles stuck in one place, a compute that writes zeros, a black or missing node material, a branch that never changes, NaN colors, "Fn() was declared but not invoked", bloom weaker after the port, an upside down vignette, WebGPU slower than WebGL, a long freeze on the first frame, a frozen canvas on iPhone.
license: MIT
---

# Three.js WebGPU, TSL and compute

Expert work here means one page that is right on two backends. `WebGPURenderer` runs on WebGPU, or
on its own WebGL 2 fallback, and the fallback fails without a message. So every material and kernel
is proved on both, by picture and by number.

Load `scenario-threejs-expert` first: toolkit, method and general traps. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot
fetch them.

All facts are for r188. "Fallback" always means `WebGPURenderer` on WebGL 2, not `WebGLRenderer`.

## 1. Decide first

| Situation                                                         | Use                                             | Why                                                                                                      |
| ----------------------------------------------------------------- | ----------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| Built-in materials, ordinary scene, widest reach                  | `WebGLRenderer`                                 | Under half the processor time for separate meshes, about half the script weight                          |
| A working page with GLSL patches and a composer                   | Stay, unless a row below applies                | Each shader and each pass must be rewritten                                                              |
| 100,000 or more moving elements, or elements that read each other | `WebGPURenderer` and compute                    | 300,000 particles: 1.0 ms per frame, 11 in JavaScript                                                    |
| Custom materials that must work with lights, shadows and post     | `WebGPURenderer` and TSL                        | One graph for materials, passes and compute                                                              |
| Thousands of separate still meshes                                | Either, instanced. Or a `BundleGroup` on WebGPU | 4,000 meshes: 8.5 ms of processor time, 0.7 bundled. The whole frame gains less. Nothing on the fallback |

Say the cost out loud before a port: the page gets heavier to download, separate objects cost more,
and each shader is written again. "WebGPU is faster" is only true when the work moves to the GPU.
Full tables: [references/numbers.md](references/numbers.md).

| Question                                          | Default                                                                             |
| ------------------------------------------------- | ----------------------------------------------------------------------------------- |
| Must the fallback look the same, or only as good? | The same for materials. A designed reduced version for atomics and storage textures |
| Which devices?                                    | Both backends on a laptop, then a real phone over HTTPS                             |
| Is there an old page to match?                    | Keep it running beside the new one until the port is signed off                     |
| How many elements?                                | Set one count per backend, chosen on a measured frame                               |

`navigator.gpu` exists only on HTTPS and localhost. A phone opened on `http://192.168.x.x` tests the
fallback without saying so. Print `renderer.backend.isWebGPUBackend` on the page while testing.

## 2. Work in this order

1. **Prove the riskiest piece alone.** The one kernel or material the page depends on, at full
   count, on both backends. _Gate:_ it draws, and its cost fits the budget.
2. **Set up.** `await renderer.init()` before the first `compute()` and before reading
   `renderer.backend`. Point `three` at `three/webgpu`. _Gate:_ one copy of three.js in the page.
3. **Write nodes, then check them.** Keep [references/tsl.md](references/tsl.md) open: names, slots,
   and what fails silently. _Gate:_ [`tsl_check.mjs`](scripts/tsl_check.mjs) reports no error.
4. **Port one system at a time**, in the order of section 3. _Gate:_
   [`port_pair.mjs`](scripts/port_pair.mjs) passes for that system alone.
5. **Move the simulation to compute.** Fixed steps, one pass per frame, own element only unless the
   pattern says otherwise: [references/compute.md](references/compute.md). _Gate:_ after 120 steps
   all values are finite, distinct and inside bounds, on both backends.
6. **Design the reduced version** when the kernel cannot run on the fallback. _Gate:_ a fresh eye
   judges it alone and finds it good.
7. **Warm up.** `await scenePass.compileAsync( renderer )`, then one hidden `pipeline.render()`.
   Objects hidden or out of view are skipped: `warmUp()` of `scenario-threejs-performance` shows
   them. _Gate:_ the first visible frame costs about the same as the next.
8. **Prove both backends** with section 4. _Gate:_ no console message, no wrong area,
   `frame.sustainedMs` inside the budget.

## 3. Port order

Freeze the old page first: fixed steps, seeded random numbers, one seed per system. Then compare
after every step. Complete before and after code: [references/port.md](references/port.md).

| Step | Old                          | New                                                               | Proof                                             |
| ---- | ---------------------------- | ----------------------------------------------------------------- | ------------------------------------------------- |
| 1    | `WebGLRenderer`              | `WebGPURenderer`, built-in materials untouched                    | Whole page, tone mapping off                      |
| 2    | `onBeforeCompile`            | Node slots, starting from `materialColor` and `materialRoughness` | That object alone                                 |
| 3    | `ShaderMaterial`             | `MeshBasicNodeMaterial` with `colorNode`, `positionNode`          | That object alone                                 |
| 4    | `Points` moved in JavaScript | `instancedArray`, a kernel, a `Sprite` with a count               | Same seeds, 180 steps, through post on both pages |
| 5    | `EffectComposer`             | `RenderPipeline`, `pass()`, node effects                          | Whole page                                        |

Four values change even when the code is right:

- **Bloom strength times 3.** `UnrealBloomPass` multiplies its strength by 3 inside. `bloom()` does
  not. Copied as is, a quarter of the frame was wrong.
- **`screenUV` starts at the top.** `vUv` started at the bottom. Flip y for vignettes, gradients and
  light positions.
- **The background is tone mapped.** Pick its color again, or it comes out darker.
- **Soft transparency drawn straight to the canvas gets brighter**, because blending is now in
  linear light. Compare through post, then lower the opacity.

A worked page with a patched stone, a pond, a flame, 60,000 flakes and bloom ended with 0% wrong
area on both backends. Under 1% of its pixels were off, all on silhouettes.

## 4. Prove it

Run from the page's folder. `$W` is the folder of this skill, `$E` the folder of
`scenario-threejs-expert`.

```bash
# TSL mistakes that give no error, then outdated API
node "$W/scripts/tsl_check.mjs" src
node "$E/scripts/tj.mjs" lint src
# old page against new page, on both backends
node "$W/scripts/port_pair.mjs" old.html new.html --root . --out captures/port --case "pond:parts=pond&tone=none" --case "all:"
# no old page: the two backends against each other, then the cost of each
node "$E/scripts/tj.mjs" backends index.html --root . --out captures/both
node "$E/scripts/tj.mjs" measure index.html --root . --backend webgl
```

- `port_pair.mjs` needs the toolkit of `scenario-threejs-expert` beside this skill, or `TJ_LIB` set
  to its `tj_lib.mjs`. It writes both stills, the difference times 8, and one sheet, under new names
  at each run. Open the sheet it names.
- Read `filled` first: the share of the frame that is wrong as an area, once thin lines are removed.
  Then `over2`: a faint error over a wide area. A flipped vignette gave 0.02% and 20%.
- `tsl_check.mjs` reads text, so it cannot know everything. It found all 30 mistakes planted in test
  files. Its rules were tuned until the 254 official `webgpu_*` examples gave no report. On 125
  other files it gave 14 reports, all real. A comment `tsl-ok` skips a line.
- Use `frame.sustainedMs` as the budget figure. The serial figure reads high on WebGPU.
- Exact equality between backends is not the goal: 300,000 particles differed on 0.08% of the
  pixels.

## 5. Numbers

| Value                                           | Relative to                                                                                                                        |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| 4 buffers per kernel, read or written           | Fallback limit. A fifth leaves all of them at zero. Buffers that are only read do not count with `.setPBO( true )`                 |
| 8 buffers per kernel                            | WebGPU by default. More, if the device has it: `new WebGPURenderer( { requiredLimits: { maxStorageBuffersPerShaderStage: 10 } } )` |
| 30,000 elements                                 | Below this, JavaScript stays near 2 ms per frame when elements ignore each other. Compute is optional                              |
| 200,000 birds with neighbors, 2 to 5 ms         | A lit coast with shadows, a mirror and bloom, 1920 x 1080, desktop GPU                                                             |
| 45,000 larger birds on the fallback             | Same dark mass in the sky, no neighbor reads                                                                                       |
| 21 kernels: 0.42 ms apart, 0.10 in one array    | `renderer.compute( [ a, b, c ] )` shares one pass. No gain on the fallback                                                         |
| First visible frame: 137 to 176 ms cold, 2 warm | WebGPU. On the fallback 4,900 cold, 4 warm                                                                                         |
| 1,000 node materials: 1,040 ms, one shared: 56  | First frame. Vary by object with `uniform().onObjectUpdate()`                                                                      |
| 3 steps at most to catch up per frame           | Fixed step of 1/60 s, so a hidden tab does not blow up the simulation                                                              |
| 1/256                                           | Fixed point for atomic sums of speeds. Atomics hold integers only                                                                  |

## 6. What goes wrong

Silent failures first. The complete tables are in [references/tsl.md](references/tsl.md).

| Seen                                                                   | Cause                                                            | Fix                                                                    |
| ---------------------------------------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------------------------------------- |
| Fallback: all particles in one place, or a cloth that never moves      | kernel over `attributeArray()`: every invocation gets index 0    | `instancedArray()`, for meshes too                                     |
| Fallback: neighbors ignored                                            | reading another element returns the current one                  | `.setPBO( true )` on the buffer                                        |
| Fallback: writes land in the wrong place                               | a kernel can only write its own element                          | turn it around: each element gathers                                   |
| Fallback: an object shows the wrong material                           | its shader failed and the previous program stayed in use         | read the first console error                                           |
| Rare flicker, on WebGPU only                                           | neighbors read and written in the same kernel                    | two kernels: forces, then move                                         |
| A branch never changes                                                 | `if ( node )`, `node ? a : b`, `node < 1`                        | `If()` in a `Fn`, or `select()`                                        |
| Black or NaN                                                           | `node * 2`, `Math.sin( node )`                                   | `.mul( 2 )`, `node.sin()`                                              |
| Wrong value after an assignment                                        | a `const` is a formula, computed again later                     | `.toVar()` at the point where the value must be kept                   |
| Black, "declared but not invoked"                                      | the slot received the function                                   | `Fn( () => { ... } )()`                                                |
| Texture or factor gone                                                 | `colorNode` replaces color times map                             | start from `materialColor`                                             |
| Shadow changed after the port                                          | the shadow follows `positionNode` now                            | keep it. `castShadowPositionNode = positionLocal` restores the old one |
| Moving surface lit like a flat one                                     | normals are not recomputed                                       | `normalNode` from two neighbors                                        |
| Strips or quads turned toward the camera draw nothing, with no message | their corners run clockwise on screen: culled                    | `side: THREE.DoubleSide`, or swap the two vectors of the `cross()`     |
| Particles vanish at the edge of the view                               | the bounds are those of one sprite                               | `frustumCulled = false`                                                |
| Second freeze after the loading screen                                 | `renderer.compileAsync()` built for the canvas, not for the pass | compile the pass, then one hidden frame                                |
| Blank canvas after a long simulated start                              | thousands of steps queued at once                                | read 16 bytes back every 120 steps                                     |
| Frozen canvas on iPhone, no callback                                   | Safari reports the lost GPU as a normal end                      | watch `renderer.backend.device?.lost`                                  |

## 7. Generated assets

Nodes and kernels are code: motion, noise, ripples, snow, wind and grading never need a generated
file. Generated media wins for what the nodes read:

| Need                                           | Skill                                 | Fix before it ships                                                  |
| ---------------------------------------------- | ------------------------------------- | -------------------------------------------------------------------- |
| Stone, bark, fabric, printed crest             | `scenario-textures`, `scenario-image` | sRGB on color maps only, tiling checked at 3 x 3, mipmaps on         |
| A sky for light and reflections                | `scenario-skyboxes`                   | Seam, horizon height, real light range for the sun                   |
| A statue or tree that particles leave or avoid | `scenario-3d`                         | Scale in meters, merged vertices, even spacing of the sampled points |

With Scenario MCP: `recommend` with quality priority, then `search` for the newest,
`model_schema_get`, `model_run` with `dry_run`, the real run, and `jobs_wait` until nothing is
pending. Stop on `no_match`. With nobody there to approve a paid run, keep a procedural texture,
finish the page and list what to generate.

## 8. Handoffs

- Light, shadows, tone mapping, material values: `scenario-threejs-look`.
- Ambient occlusion, reflections, depth of field, antialiasing: `scenario-threejs-post-cameras`.
- Effects as a subject, trails, sparks, distortion: `scenario-threejs-vfx`.
- Phones, adaptive quality, stalls, and costs that three.js does not announce:
  `scenario-threejs-performance`.
- Oceans, grass, terrain: `scenario-threejs-worlds`.

References: [port.md](references/port.md) (full port, GLSL to TSL), [tsl.md](references/tsl.md)
(names, slots, silent failures), [compute.md](references/compute.md) (steps, cloth, grid, warm up),
[numbers.md](references/numbers.md) (measurements), [sources.md](references/sources.md).
