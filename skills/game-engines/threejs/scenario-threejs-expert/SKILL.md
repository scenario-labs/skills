---
name: scenario-threejs-expert
description: Use when building, fixing or judging anything made with three.js in the browser, before any other three.js skill, or when choosing between three.js and Blender, Unreal, Unity, Godot or Roblox for a 3D request. Covers a 3D scene, product viewer, configurator, walkable house, 3D map or data view, game, world, landing page or film in three.js, React Three Fiber, WebGL or WebGPU; matching a reference picture; choosing WebGLRenderer or WebGPURenderer; code from memory that breaks on r180 to r188; a black canvas, washed-out colors, a look that says default three.js; capturing, measuring and comparing a page in Chrome. Leads the scenario-threejs-* team and routes to its specialists.
license: MIT
---

# Three.js Expert

An expert build starts from a picture to match and a device to run on, and ends with proof: captures
next to the reference, and numbers from the page. You already know three.js. This skill adds the
order of work, the tools that show what was really drawn, and the r188 facts that memory gets wrong.

If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap. The `scenario-threejs-*` skills are
installed locally: `skill_get` cannot fetch them.

## Is three.js the right tool?

Decide this before anything else. The question is where people will see the result.

| The result is                                                                                                                                 | Use                                                                                   |
| --------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Opened from a link or inside a site: product viewer, configurator, landing page, walk-through, 3D map or data view, small game, playable demo | **three.js**                                                                          |
| A film made from data, or in many versions                                                                                                    | **three.js**, rendered frame by frame                                                 |
| A picture, a film with path-traced light, a sculpt, a rig, a simulation                                                                       | Blender: `scenario-blender-expert`                                                    |
| An installed game where realism sells, on PC or console                                                                                       | Unreal Engine: `scenario-unreal-expert`                                               |
| An installed game, phones first, or many platforms and consoles                                                                               | Unity: `scenario-unity-expert`. Open source, 2D or modest 3D: `scenario-godot-expert` |
| Played inside Roblox                                                                                                                          | `scenario-roblox-expert`                                                              |

- **Why three.js wins on the web:** about 160 KB to download for a viewer, against 8 to 12 MB for a
  small scene exported from an engine. It lives beside HTML text, forms and prices, and an agent can
  build, run and check all of it without an editor.
- **Blender and three.js go together:** Blender makes and bakes the model, three.js shows it.
- **Say it early when three.js is the wrong base:** consoles, artists who edit levels by hand, large
  photoreal worlds with dynamic light, online play that needs a trusted server, one perfect still.
- The user names a tool, or the game already lives in an engine: stay there. A page about that game
  is still three.js.

Doubtful cases, pairs of tools and sources:
[references/choose-the-tool.md](references/choose-the-tool.md).

## Five rules

1. **The bar is a picture, never an adjective.** Get or generate a reference before modeling.
   "Realistic" cannot be checked; a side-by-side can.
2. **Aim high from the first version.** A cube, a row of spheres or an empty room proves nothing.
   The first build already has the real subject, its parts, its materials and its light.
3. **Look at what was drawn.** Code that runs without an error can draw a black, flat or empty
   frame. No claim about a picture without opening a capture.
4. **Measure cost on the device class that matters,** with frames run back to back. The display's
   refresh rate hides the cost.
5. **Use judgment, not a score.** Correct what a fresh eye can point out. Stop when the rest is
   taste, or when a round changes nothing visible.

## 1. Settle these first

Ask only what cannot be found or defaulted. Write the answers at the top of the work.

| Question                                  | Default                                                                                      |
| ----------------------------------------- | -------------------------------------------------------------------------------------------- |
| What picture must it match?               | Generate two or three candidates (section 6), show them, keep one                            |
| Where does it run?                        | A laptop with integrated graphics, and a mid-range Android phone in portrait                 |
| How is it delivered?                      | A static folder. One HTML file only when asked: `scenario-threejs-architecture`              |
| What moves, and who controls it?          | Orbit for an object, walk for a space, a timeline for a film                                 |
| Which renderer?                           | See the table below                                                                          |
| What may be generated, what must be code? | Regular, mechanical, repeated: code. Organic, one-off, characters, photo textures: generated |

| Use                       | When                                                                                                                                                   |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `WebGLRenderer`           | Existing ShaderMaterial, `onBeforeCompile` or EffectComposer code; brand colors that must stay exact beside tone-mapped objects; the smallest download |
| `WebGPURenderer` with TSL | Compute (particles, water, grass), node post effects such as AO, SSR or TRAA, a new project. It falls back to WebGL 2 by itself, so test both          |

`WebGPURenderer` and `WebGLRenderer` are two pipelines. Choose once, before the materials.

## 2. Work in passes

Each pass ends with the same cameras captured again. Do not start the next pass on a wrong base:
lighting does not fix bad proportions, and post effects do not fix bad lighting.

1. **Contract.** Half a page: reference, what must be recognizable, devices, budgets, delivery, what
   is out of scope. Template: [references/method.md](references/method.md).
2. **Space.** One layout file in meters holds every position, size, opening and camera. All parts
   read it. Without it, parts made by two builders do not fit together.
3. **Blockout.** Real proportions, final camera and lens. Compare silhouettes with the reference.
   This is the cheapest moment to be wrong.
4. **Form.** Secondary shapes, thickness, bevels, joints, what holds what. Everything visible is
   supported by something.
5. **Material and light together.** Environment first, then the key light, then materials judged
   under that light: `scenario-threejs-look`.
6. **Motion and interaction.** Time comes from one clock, in seconds, never from frame counts.
7. **Finish.** Post effects, sound, loading, resize, pause when hidden, reduced motion.
8. **Proof.** Section 4, then the report.

**Before the first complete capture, read [references/first-take.md](references/first-take.md):**
what reviewers pointed out first in thirteen builds (flat light, blown-out metal, parts that nothing
holds, backgrounds that look like clay), with what to do from the start and how to check it. Aim to
be right on the first take, not to be corrected.

Split a large subject into pieces that can be judged alone (a room, a part, a district). Test a
piece on its own page before it joins the build.

## 3. The toolkit

[`scripts/tj.mjs`](scripts/tj.mjs) drives the installed Chrome through Playwright. It needs Node 22
or later and `playwright` in the project, or `TJ_PLAYWRIGHT` set to a folder that has it. Run
`node scripts/tj.mjs` for the full help. Every command prints JSON; exit code 2 means a gate failed.
Details, page contract and limits: [references/toolkit.md](references/toolkit.md).

| Command                                                        | Purpose                                                                                                   |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `doctor`                                                       | See whether this machine has real WebGPU and WebGL 2, or software rendering                               |
| `lint DIR`                                                     | Find outdated APIs, and calls that fail silently, before opening a browser                                |
| `capture PAGE --out DIR --cameras cams.json --ref ref.png`     | Take the same stills each pass, with a contact sheet and a side-by-side                                   |
| `capture PAGE --orbit 8`                                       | See an object from all sides, back and top included                                                       |
| `capture PAGE --ends`                                          | Drag to every limit of the visitor's camera: in a room, neither end is inside or behind a wall            |
| `measure PAGE --profiles desktop,laptop,phone --budget b.json` | Frame cost and what limits it, draw calls, textures, load, stalls on the first turn and on hidden objects |
| `offline FILE.html`                                            | A single file opened from the disk with the network cut: requests that left it, errors, picture           |
| `audit PAGE`                                                   | Color space, shadows, instancing, depth range, texture sizes                                              |
| `flicker PAGE`                                                 | Shimmer, crawl and z-fighting under a slow drift                                                          |
| `backends PAGE`                                                | WebGPU against the WebGL 2 fallback, with the difference                                                  |
| `seek PAGE --at 0,4,9`                                         | Films: the same time must give the same picture in any order                                              |

The tools control the clock and seed `Math.random`, so two runs of a page that uses them give the
same picture. Give the page this hook; it costs nothing in production:

```js
window.__TJ_APP = {
  ready: assetsLoaded,                       // promise: first complete frame is possible
  seek: (t) => timeline.setTime(t),          // optional: films and cutscenes
  cameras: { hero: { position: [3, 1.6, 5], target: [0, 1, 0], fov: 35 } },
  state: () => ({ hp: player.hp, won }),     // optional: games
};
```

## 4. Prove it

Run the four checks, open the images, then report.

1. `lint`: no error. A warning is fixed or explained.
2. `capture` with the reference cameras: open the side-by-side at full size, then one close-up of
   the most difficult part and one view from an angle nobody asked for. If the visitor can turn the
   camera, add `--ends`.
3. `measure` against the budget on each device profile. The phone profile throttles the processor
   but does not imitate a phone GPU. Say so, and ask for a real phone when it matters.
4. `backends` when the page uses `WebGPURenderer`.

First, go through the gate at the end of [references/first-take.md](references/first-take.md)
yourself. Then a **fresh critic**: a new agent, or a new context, that gets only the reference, the
captures and the question "which defects would a paying client point out, worst first?" It names
symptoms, never causes, and never sees the builder's reasons. Fix the biggest gap, capture again.
One or two rounds. Keep every version and ship the best one, which is not always the last.

**A plan is held to the same rule as a build.** For each sentence of the request, give the decision,
the setting or the code, and the check with its number. Write out the code of the parts that carry
the result, not only their names. Run each block once, alone, as pasted: a forgotten switch
(`shadowMap.enabled`) or a face turned away draws nothing and gives no message. Details:
[references/method.md](references/method.md).

A passing gate is not a good picture. It proves that nothing is broken. The side-by-side says
whether it is good.

## 5. What memory gets wrong on r188

These raise no error, or a mild one, and spoil the result. The complete list by area is in
[references/r188-changes.md](references/r188-changes.md).

| From memory                                                   | On r188                                                                                                                                                 |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `new PostProcessing(renderer)`                                | `new RenderPipeline(renderer)`, from `three/webgpu`                                                                                                     |
| `await renderer.renderAsync()`                                | `await renderer.init()` once, then `render()` and `compute()`                                                                                           |
| `PCFSoftShadowMap`                                            | `PCFShadowMap` is soft; set `light.shadow.radius`                                                                                                       |
| `GTAOPass`, `SAOPass`, `SSAOPass`, `SSRPass` on WebGLRenderer | Removed. Use nodes on WebGPURenderer, a baked `aoMap`, or `n8ao` with `postprocessing` 6.39.7 or later: older versions make npm fail on r188            |
| `Clock`                                                       | `Timer`, with `timer.update()` each frame                                                                                                               |
| `RGBELoader`                                                  | `HDRLoader`                                                                                                                                             |
| A composer that ends on `GammaCorrectionShader`               | `OutputPass` last, or `renderer.setEffects([...])`                                                                                                      |
| `LightProbe` for ambient light                                | It lights nothing now. Use an environment map                                                                                                           |
| Hemisphere light as a neutral fill                            | It adds specular on standard materials: lower it when there is an environment                                                                           |
| `toneMapped = false` to protect a color                       | Ignored by WebGPURenderer, and by WebGLRenderer with a composer: the whole image is tone mapped, background included. Use a mask, a second pass or HTML |
| Transparent canvas is opt-in                                  | WebGPURenderer has `alpha: true`: set a background                                                                                                      |
| `Points` with a size                                          | 1 pixel on WebGPURenderer. Use `Sprite` with `PointsNodeMaterial` and `count`                                                                           |
| `renderer.info.render.calls`                                  | On WebGPURenderer read `drawCalls`. On WebGLRenderer with post it shows the last pass only                                                              |
| A patch on shader text (`replace('#include <...>')`)          | A renamed chunk makes it do nothing, silently. Throw when the anchor is missing                                                                         |

Check any name you are not sure of in the installed package, not in memory: `node_modules/three/src`
and `node_modules/three/examples/jsm`. A CDN link carries a pinned version, never `latest`.

## 6. Pictures, models, textures and sound

Every generated asset comes from Scenario MCP. Load the matching skill, let `recommend` pick with
quality first, and look for newer models before the first run of a type. Read `model_schema_get`,
price with `dry_run`, run, then `jobs_wait` until nothing is pending. On `no_match`, stop and say
so. Unattended, start a paid run only inside a budget or a count that the task states. Without one,
stop before the run: report the price, go on with code and stand-ins, and list what to generate.

| Need                                         | Skill                                                           |
| -------------------------------------------- | --------------------------------------------------------------- |
| Reference picture, concept, decals           | `scenario-image`. One look across a set: `scenario-consistency` |
| Model from a picture, rig, remesh, retexture | `scenario-3d`                                                   |
| Tileable material, PBR maps                  | `scenario-textures`                                             |
| Sky and backdrop                             | `scenario-skyboxes`                                             |
| Walkable splat world                         | `scenario-3d-worlds`                                            |
| Sound, music, voice                          | `scenario-audio`                                                |

A generated mesh is a draft. Before it ships: scale in meters, pivot, forward axis, triangle count,
texture size, and a look from below and behind. See `scenario-threejs-assets`.

## 7. Route

Load one or two specialists, not the team.

| The work is about                                                                       | Skill                           |
| --------------------------------------------------------------------------------------- | ------------------------------- |
| Structure, React Three Fiber, Next.js, TypeScript, single HTML, cleanup, control panels | `scenario-threejs-architecture` |
| GLB intake, compression, loading order                                                  | `scenario-threejs-assets`       |
| Geometry in code, exploded models, buildings from plans                                 | `scenario-threejs-modeling`     |
| Light, materials, color, "looks like default three.js"                                  | `scenario-threejs-look`         |
| WebGPU, TSL, compute, porting                                                           | `scenario-threejs-webgpu`       |
| Shaders, particles, fire, trails, distortion                                            | `scenario-threejs-vfx`          |
| AO, bloom, depth of field, framing, camera moves                                        | `scenario-threejs-post-cameras` |
| Slow, hot, stalls, phones                                                               | `scenario-threejs-performance`  |
| Rigged characters, retargeting, crowds                                                  | `scenario-threejs-characters`   |
| Physics, controllers, input, a playable game                                            | `scenario-threejs-games`        |
| Terrain, water, grass, forest, sky, weather                                             | `scenario-threejs-worlds`       |
| Scroll scenes, landing pages                                                            | `scenario-threejs-web`          |
| A film or an ad rendered in code                                                        | `scenario-threejs-film`         |

## 8. Report

Say what was built and where, show the side-by-side, give the measured numbers with the device, and
list what was not matched or not tested. A gap you report is useful. A gap you hide costs another
round.

Sources and licenses: [references/sources.md](references/sources.md).

Files used by the commands above: [scripts/tj_lib.mjs](scripts/tj_lib.mjs),
[scripts/tj_lint.mjs](scripts/tj_lint.mjs), [scripts/tj_probe.js](scripts/tj_probe.js).
