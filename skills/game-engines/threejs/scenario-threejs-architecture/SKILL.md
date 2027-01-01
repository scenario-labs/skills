---
name: scenario-threejs-architecture
description: Use when a three.js or React Three Fiber project needs structure, delivery or a clean life cycle. Covers starting a project a small team can maintain; splitting a one-file demo, a CodePen or a 2,000-line main.js without changing its picture; folders, one render loop, systems, state, asset manifest; a static site, a component inside another site, one offline HTML file that opens with a double click (file://, base64, Draco, KTX2, CSP); choosing plain three.js or R3F, Next.js, TypeScript, drei, StrictMode, Suspense, frameloop demand; dispose, memory leaks, "too many active WebGL contexts", a tab that dies after a few route changes, lost context or GPU device, resize, pixel ratio, hidden tab; Vite hot reload that keeps the camera; lil-gui panel, stats, inspector kept out of production; budgets and picture tests in continuous integration. Also for "clean up this three.js code", "send it as one file", "put it in our React site", "it works on the server but not from the disk", or "every save resets my camera".
license: MIT
---

# Three.js architecture and delivery

Expert work here means a project that can be edited, closed, moved and sent without its picture
changing. Three things decide it: who owns the loop, what can be rebuilt without losing the camera,
and whether somebody opened the delivery the way its user will.

Load `scenario-threejs-expert` first: toolkit, method and general traps. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot
fetch them.

All facts are for r188, measured in Chrome. `$W` is the folder of this skill, `$E` the folder of
`scenario-threejs-expert`.

## 1. Sort everything by how long it lives

| Lives as long as                          | What                                                                  | Where                   |
| ----------------------------------------- | --------------------------------------------------------------------- | ----------------------- |
| The page                                  | Renderer, canvas, scene object, camera, controls, the only loop, size | `core/stage.js`         |
| The page, until closed                    | Decoded files, by name                                                | `core/assets.js`        |
| One version of the code, a level, a route | Meshes, materials, lights                                             | `world.js`, `systems/`  |
| Longer than all of them                   | Settings and state, plain numbers                                     | `params.js`, `state.js` |

Hot reload, leak-free routes, a panel, a test at a fixed second and a one-file delivery all follow
from this table. If a request is hard to fit, something sits in the wrong row.

## 2. Decide first

| Question                              | Default                                   | Change it when                                                                                          |
| ------------------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| New project, or a demo to take apart? | Copy [assets/skeleton/](assets/skeleton/) | A demo exists: section 4                                                                                |
| Plain three.js or React Three Fiber?  | Plain                                     | The 3D and a React interface share state. A React site around one closed scene needs only a `useEffect` |
| Which renderer?                       | The one the demo uses                     | Never during the split. A port is its own job: `scenario-threejs-webgpu`                                |
| Draw always or on demand?             | On demand if the scene can be still       | Something always moves                                                                                  |
| Who opens it, and how?                | A link: static site                       | A site: component. Email, USB stick, no network: one HTML file                                          |
| KTX2 or WebP?                         | KTX2: about half the graphics memory      | One file with a size limit, or a strict content policy: WebP                                            |
| Framework, event bus, entity system?  | None                                      | Past about 15 systems, first group them in folders                                                      |

Ask one more thing before starting: which browser and which network the user has. That matters more
than the code does. With nobody to ask, assume current browsers and an ordinary connection, and
write the assumption in the report.

## 3. The shape

```
main.js        the page: start, hot reload, test hook        world.js     list of systems
embed.js       the component: show(element, changes)         systems/     one visible thing per file
params.js      every number a person may tune                files.js     the manifest, made from the folder
state.js       what changes while it runs, no three.js       ui.js        words and buttons, inside the host
core/          stage, app, assets, system, input, quality, dispose     dev/panel.js  absent from deliveries
```

A system is a function that fills its own `root` and returns
`{ update(state, dt), picks, dispose }`, all optional.

- **One loop.** Only the stage calls `setAnimationLoop`. Systems get `update`, in the order of the
  list.
- **Systems read, `state.js` writes.** `advance(dt)` says whether anything still moves. `seek(t)`
  sets the state at any given second.
- **A system never imports another one.** What two systems need goes in the state, the materials or
  the shapes.
- **Its own root is its release list.** Everything under it is disposed together.
- **One place for quality.** `quality.js` gives pixel ratio, shadow size and filtering. No
  `isMobile` elsewhere.
- **World code imports `three`.** Only `renderer.webgl.js` or `renderer.webgpu.js` names a renderer,
  and an alias picks one.

Details, contract, TypeScript, and how to replace the example:
[references/skeleton.md](references/skeleton.md).

## 4. Take a demo apart

One cut, one proof, one saved folder. Never two cuts in one proof.

1. **Name the views.** `cameras.json`: hero, one close view per part, one from behind, plus each
   clicked state. _Gate:_ every object is visible in one of them.
2. **Make the demo equal to itself.** Seed the random numbers per section, turn "per frame" into
   "per second", add `seek(t)`. _Gate:_ `same_picture.mjs check demo demo` reports 0 different
   pixels. An untouched demo had up to 12.7%.
3. **Freeze it.** _Gate:_ you looked at the frozen pictures at full size, and they are the demo.
4. **Files and versions**: npm packages at the same version, files from the web copied into the
   project. _Gate:_ 0 pixels.
5. **Values**, then **stage**, then **one easy system**, then **all systems**. _Gate:_ 0 pixels
   after each.
6. **Life cycle**: manifest, `mount`, `dispose`. _Gate:_ under 10 pixels, and nothing left after
   leaving and coming back 20 times.
7. **Compress the files.** _Gate:_ you accept the close view by eye, then write the tolerance down.
8. **Only now** a new three.js version, or another renderer. _Gate:_ the difference map shows edges,
   no filled area.

```bash
node "$W/scripts/same_picture.mjs" freeze demo/index.html --cameras cameras.json --at 0,3.7 --out ref/start
node "$W/scripts/same_picture.mjs" check ref/start dist/index.html --cameras cameras.json --at 0,3.7 --out out/cut-3
node "$W/scripts/same_picture.mjs" check demo/index.html dist/index.html --click "#mood;415,445" --hide "#ui" --at 2 --out out/clicked
```

Why a good cut can still fail, and the compression commands:
[references/take-apart.md](references/take-apart.md).

## 5. Deliver

| Delivery         | Build                      | Proof                                                       |
| ---------------- | -------------------------- | ----------------------------------------------------------- |
| Static site      | `vite build`               | `capture`, `measure --budget`                               |
| Component        | `vite build --mode embed`  | Open and close it 5 times in a page of another site         |
| One offline file | `vite build --mode single` | `tj.mjs offline FILE`, then `same_picture` against the site |

- One file holds everything: models in Draco, KTX2 textures, both decoders, environment, fonts.
  "KTX2 needs external files" is wrong with a bundler.
- Size of one file = code + 1.333 x all other files, decoders included. The decoders alone cost 1.1
  MB.
- From the disk, a neighbor file cannot be read, a module worker does not start, and a path cannot
  be pushed to the browser history. So nothing stays outside.
- Do the offline test from the disk with the network cut. A local server hides every one of these
  faults.

Policies, sizes by part, limits of `file://`: [references/delivery.md](references/delivery.md).

## 6. React

Same systems, another host. [assets/react/](assets/react/) has the scene as one component, and the
scene in `<Canvas>`. Both match the plain page within two pixels, on both renderers.

- Versions that go together: three 0.188.0, react 19.3.1, @react-three/fiber 9.8.2,
  @react-three/drei 10.7.9.
- Create nothing for the graphics card during a render. Move things through refs or one central
  `useFrame`, not through state.
- `frameloop="demand"` and `invalidate()`. `dpr` as a range. Neutral or your own tone mapping,
  because `<Canvas>` starts with ACES.
- Several drei parts load from public servers. Give them your files.
- Next.js and other sites rendered on a server: the scene loads in the browser only, after the page.
  "document is not defined" means the scene loaded on the server.

Rules, costs, Suspense, StrictMode, Next.js, WebGPU in `<Canvas>`:
[references/r3f.md](references/r3f.md).

## 7. Close, lose, recover

_Gate for every delivery:_ `measure --cycles 20` on both renderers, all `grew` values at 0. For the
whole page, the number of renderers made equals the number disposed. The list of what to release:
[references/lifecycle.md](references/lifecycle.md).

Panel, inspector, and the script that runs all checks with exit codes:
[references/dev-and-ci.md](references/dev-and-ci.md).

## 8. Numbers

| Value                                                   | Relative to                                                               |
| ------------------------------------------------------- | ------------------------------------------------------------------------- |
| 0 pixels beyond 2 levels of 255                         | Each cut on the same renderer. Between renderers: tolerance 8, edges only |
| 812 KB code on WebGL, 1,090 on WebGPU, 1,356 with React | The skeleton, minified. Gzip divides this by about 3.6                    |
| 11.7 MB as one file, 9.0 as a site                      | Same theater: 7 models, 9 textures, 600 draw calls                        |
| 426 MB kept after leaving and coming back 20 times      | The small skeleton with its cleanup code removed, WebGPU                  |
| 0 draws per second at rest, 60 in motion                | On-demand loop, WebGL, WebGPU and React                                   |
| 18.2 ms against 2.2                                     | 300 new materials per frame against 300 refs, React on WebGPU             |
| Step of 0.1 s at most                                   | After a 3-second stall the world advances by 0.11 s                       |
| 512 x 256 `.hdr`, 438 KB                                | Same light as a 1K file of 1.7 MB, when the surroundings are blurred      |

## 9. What goes wrong

Silent failures first.

| Seen                                        | Cause                                                      | Fix                                                           |
| ------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------------- |
| Darker picture, no message                  | A file name is wrong, the environment is undefined         | A manifest that throws on an unknown name                     |
| WebGPU page nearly empty, WebGL fine        | KTX2 sides not multiples of 4                              | Resize before encoding. The skeleton refuses the file on both |
| Tab dies after ten routes, heap graph flat  | Environment, shadow maps or renderers not released         | `lifecycle.md`, then `--cycles`                               |
| Canvas frozen after sleep or a driver reset | WebGPU device lost: `render()` returns without drawing     | `renderer.onDeviceLost`, new stage                            |
| WebGPU keeps 38 KB per level                | One background sphere for each `Scene` drawn               | One `Scene` for the life of the stage                         |
| Component imports nothing                   | The bundler emptied an entry that only exports             | `preserveEntrySignatures: 'strict'`                           |
| Laptop fans get louder at each save         | `import.meta.hot.accept()` without release: one more loop  | Accept `world.js`, close the old world                        |
| Works on the server, blank from the disk    | A `fetch` of a neighbor file, a module worker              | Import every file, `worker.format: 'iife'`                    |
| Font differs a little after leaving the CDN | The package has another version of the font                | Keep the exact file                                           |
| Grain upside down after KTX2                | Compressed pictures cannot be flipped on upload            | Flip before encoding                                          |
| React version grayer                        | ACES by default in `<Canvas>`                              | Set `gl.toneMapping`                                          |
| Second route: model white                   | Your cleanup closed the pictures of a cached file          | Leave cached files alone, or `useLoader.clear`                |
| Model gone from the first of two views      | One object has one parent, and it was mounted twice        | `scene.clone()` for each view                                 |
| Page dead from a newsletter link            | The URL carries a parameter the page refuses: `utm_source` | Ignore unknown parameters in a delivery                       |
| Panel found in production                   | It hides behind a query string                             | Build constant, then search the build                         |

## 10. Generated assets

Structure is code. Files win for what code draws badly, and they arrive through the manifest like
any other:

| Need                         | Skill               | Fix before it ships                                                |
| ---------------------------- | ------------------- | ------------------------------------------------------------------ |
| Hero object, prop, furniture | `scenario-3d`       | Meters, origin at the base, textures at 2K at most, Draco and KTX2 |
| Wood, stone, fabric          | `scenario-textures` | Tiling, sides in powers of two, sRGB on color only                 |
| Light and surroundings       | `scenario-skyboxes` | Real light range, then a small `.hdr`                              |

With Scenario MCP: `recommend` with quality priority, then `search` for the newest,
`model_schema_get`, `model_run` with `dry_run`, the real run, and `jobs_wait` until nothing is
pending. Stop on `no_match`. With nobody there to approve a paid run, build with stand-ins under the
final names in the manifest and list what to generate. The swap is then one file. Keep a credits
file beside the assets.

## 11. Handoffs

- Files, compression, loading order: `scenario-threejs-assets`. Freezes at the first turn, phones:
  `scenario-threejs-performance`.
- Renderer port: `scenario-threejs-webgpu`. The look after the port: `scenario-threejs-look`.
- Scroll pages, text and accessibility over 3D: `scenario-threejs-web`. Fixed steps and physics:
  `scenario-threejs-games`.

Sources and licenses: [references/sources.md](references/sources.md).

Files used by the commands above: [scripts/same_picture.mjs](scripts/same_picture.mjs).
