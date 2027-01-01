# Toolkit

Files: [tj.mjs](../scripts/tj.mjs) (commands), [tj_lib.mjs](../scripts/tj_lib.mjs) (browser, server,
image functions to import), [tj_probe.js](../scripts/tj_probe.js) (runs inside the page),
[tj_lint.mjs](../scripts/tj_lint.mjs) (source rules).

## Start

```bash
npm i -D playwright            # Chrome itself must be installed; no browser download is needed
TJ=<skills>/scenario-threejs-expert/scripts/tj.mjs   # the full path where the skills are installed
node "$TJ" doctor              # WebGPU, WebGL 2, or software rendering
node "$TJ" lint src
node "$TJ" capture index.html --out captures/01-blockout --cameras cameras.json --ref reference.png
```

`PAGE` is a URL, an `.html` file or a folder. For a file, the tool serves its folder; use
`--root DIR` when the page imports from above it. `--param key=value` adds a query parameter.
`--backend webgl` hides WebGPU, so a page made with `WebGPURenderer` runs on its fallback. Nothing
is overwritten: a second run writes `name-2.png`.

The server sends files and builds nothing: the page needs its own import map for `three`. Stay in
your project and give the full path of the script, as above. Do not copy it: the scripts import each
other. An agent that opens a new shell for each command exports `TJ_PLAYWRIGHT` in each command.

## How it sees a page

The probe loads before the page. It finds renderers and scenes through the same events the three.js
developer tools use, in minified builds too, with no change to the page. It then takes over
`requestAnimationFrame`, `performance.now` and `Date`, seeds `Math.random`, and advances frames by
hand.

What stays outside its control: video elements, CSS animations, workers with their own clock, and
random numbers from `crypto`.

A page can help with `window.__TJ_APP`: `ready` (a promise, or `true` when done), `seek(t)`
(seconds), `cameras` (named views, captured when no camera file is given:
`{ position, target, fov }`, or a function that moves the camera or returns that object), `state()`
(plain object, for your own playtest), `mount()` and `unmount()` (build and release the scene, for
the leak test), `draw()` (for a page that draws on demand, so that it can be timed). `__TJ.now()` is
the real clock while the tool controls time.

Each picture is taken with the CSS fades of the page finished. A fade driven by your own clock may
still be running: make `ready` wait for its end, or the loading overlay washes out the capture.

For an effect, set `__TJ_APP.events = { impact: 1.2 }` (seconds) and run
`capture PAGE --event impact --at -0.06,0,0.017,0.033,0.066,0.13,0.25,0.45,0.9`: the sheet shows the
strip around that moment.

Name the root of your subject and pass `--focus NAME`. Without it `--orbit` frames everything except
meshes named floor, ground, sky, sea, terrain, water, backdrop, or marked `userData.backdrop`.
Without `ready`, the tool waits for the first drawn frame and for the network to go quiet. Without
`seek`, a page only runs forward: give the times of `--at` in rising order.

A budget file, with `all` and one block per profile. Keys: `sustainedMs`, `serialMs`, `cpuMs`,
`gpuMs`, `frameP95Ms`, `drawCalls`, `triangles`, `textureMB`, `transferMB`, `firstDrawMs`,
`firstPictureMs`, `readyMs`, `megapixels`, `hitchMs`, `turnExtraMs`, `revealMs`, `canvasMB`,
`lcpMs`, `blockedMs`, `external`. Three keys have a limit even when the file does not name them:
`hitchMs` 100, `turnExtraMs` 300, `revealMs` 100. Naming `hitchMs` or `turnExtraMs` replaces both
limits of the turn.

```json
{ "all": { "drawCalls": 150, "external": 0, "hitchMs": 30 }, "phone": { "transferMB": 5, "megapixels": 3 } }
```

A cameras file:

```json
{ "hero": { "position": [3, 1.6, 5], "target": [0, 1, 0], "fov": 35 },
  "detail": { "position": [0.6, 1.2, 0.9], "target": [0, 1.1, 0], "fov": 28 } }
```

## Reading the numbers

| Field                                           | How to read it                                                                                                                                                                                                                                                                                                                                                                |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `frame.sustainedMs`                             | Time per frame when frames follow each other without a pause. Compare this one with the budget: 16.7 ms is 60 fps, 8 ms leaves room. It is the best of five tries (`sustainedTries`)                                                                                                                                                                                          |
| `frame.busyMachine`                             | True when the five tries differ by more than half: another program uses the GPU. No timing of that run counts, `bound` and `hitchMs` included                                                                                                                                                                                                                                 |
| `frame.bound`                                   | What limits the frame: pixels, vertices, or submission. Found by elimination, see below                                                                                                                                                                                                                                                                                       |
| `frame.appMs`, `renderMs`                       | Processor time of the page's own code, and of `render()`                                                                                                                                                                                                                                                                                                                      |
| `frame.gpuMs`, `serialMs`                       | GPU time alone, and one frame with a full wait for the GPU. `serialMs` reads high on WebGPU                                                                                                                                                                                                                                                                                   |
| `paced.medianMs`, `worstMs`, `over50`           | What the display delivers. Headless Chrome stays near 60 fps, so a good median hides the margin. The worst frame does not lie                                                                                                                                                                                                                                                 |
| `frame.drawCalls`, `triangles`, `renderPasses`  | One complete frame, all passes, shadows included                                                                                                                                                                                                                                                                                                                              |
| `load.firstDrawMs`, `firstPictureMs`, `readyMs` | First draw call, even of an almost empty scene. First useful picture, when the page calls `performance.mark('first-picture')`. Complete picture                                                                                                                                                                                                                               |
| `load.transferMB`, `external`, `externalCount`  | Bytes on the wire: text and WebAssembly are compressed by the test server, models and textures are not. Five of the addresses on other hosts, and how many there are: the budget key `external` limits the count                                                                                                                                                              |
| `turn.hitchMs`, `extraMs`                       | Worst frame and total time of the first full turn, minus the second. Above 30 ms or 300 ms respectively, something is prepared only when it first comes into view                                                                                                                                                                                                             |
| `reveal.hitchMs`                                | Freeze when objects that start with `visible = false` are first shown. The gate fails above 100 ms                                                                                                                                                                                                                                                                            |
| `frame.bundledMeshes`                           | Meshes drawn from render bundles. They are missing from the draw call and triangle counts                                                                                                                                                                                                                                                                                     |
| `load.lcpMs`, `blockedMs`                       | Largest Contentful Paint, empty when the page is only a canvas, and time lost in long tasks                                                                                                                                                                                                                                                                                   |
| `memory.textureMB`                              | On `WebGLRenderer` an estimate from texture sizes, on `WebGPURenderer` the renderer's own count                                                                                                                                                                                                                                                                               |
| `memory.texturesGrew`, `geometriesGrew`         | Counted while the page idles. The gate fails when they grow in both halves of the wait: something is created and never released. Growth that stops is a note: the page said it was ready too early                                                                                                                                                                            |
| `toggle.costMs`                                 | With `--toggle NAME`: cost of one object or effect, measured with and without it, alternately. Two separate runs cannot be subtracted on a machine that does other work                                                                                                                                                                                                       |
| `frame.screenCopies`, `depthCopies`             | Copies of the picture or of its depth per frame, made by refraction and soft particles                                                                                                                                                                                                                                                                                        |
| `frame.perFrame`                                | What reaches the graphics API per frame once settled: passes, submits, copies, writes, mip chains, pipelines. On a still page, pipelines must be 0 or the gate fails                                                                                                                                                                                                          |
| `cycles`                                        | With `--cycles 5`: what remains after the page leaves its scene and comes back, plus renderers made and disposed. Needs `__TJ_APP.unmount()` and `mount()`                                                                                                                                                                                                                    |
| `loss`                                          | With `--loss`, WebGL only: the context is taken away and given back. The page must draw again, and the picture must be the same (`changedShare`)                                                                                                                                                                                                                              |
| `paced.frames`                                  | Frames drawn while nothing moves. A still viewer that draws on demand should read 0                                                                                                                                                                                                                                                                                           |
| `pixels.megapixels`                             | Pixels actually drawn. On a phone, 1 to 3 is normal and 14 means the viewport tag is missing                                                                                                                                                                                                                                                                                  |
| `flickeringShare`                               | Share of pixels that jump under a tiny drift. Open the map: thin geometry, grass and z-fighting have different patterns. Fine grain moves by several pixels at the default drift and reads as flicker: a rug gave 17.5% at 0.002 and 0.05% at 0.0002. Use `--drift 0.0002` there                                                                                              |
| `image.flags` in `capture`                      | Blank, almost black, almost white or magenta frames                                                                                                                                                                                                                                                                                                                           |
| `ends` in `capture --ends`                      | The tool zooms out and drags with the mouse until the camera stops, both ways, high and low. `turn` is the angle between the ends, `tilt` the one of a camera that only goes up and down. The gate fails on a picture that keeps under 30% of the detail of the opening view: the lens is against a wall or behind it. A wall seen from behind can pass, so open the pictures |
| `color-texture-not-srgb` in `audit`             | A picture in a color slot without `SRGBColorSpace`. A map computed in code as a linear multiplier of `material.color` is right without it: declare it with `texture.userData.linear = true`                                                                                                                                                                                   |

More on some of them:

- **`bound`:** the tool draws again with half the pixels each way (`halfResolutionMs`), then with
  the same draw calls and one triangle each (`callsOnlyMs`). The change that lowers the time names
  the limit. Submission is work on draw calls, state changes and uploads in the browser's GPU
  process. Neither the page nor a GPU timer shows it.
- **`busyMachine`:** a machine that is busy all along is not detected. Close other browsers first.
- **`turn`:** a low value proves nothing on a page already tested, because the system keeps compiled
  shaders. For a real first visit, use `first-visit.mjs` of `scenario-threejs-performance`.
- **`cycles`:** it counts textures, geometries and programs, and on `WebGPURenderer` attributes and
  bytes. A leak rarely shows while the page idles.
- **`loss`:** a phone does this. An environment made once is lost without an error. A lost WebGPU
  device is not covered.

The `phone` profile is 412 by 915 CSS pixels at a device pixel ratio of 2.625, with touch input, a
12 Mbit/s network and a processor slowed by a factor of four. The GPU is still the one in this
machine. It finds missing viewport tags, wrong layouts and heavy scripts. It does not prove a frame
rate on a phone. Workers are not slowed: multiply their time yourself.

Exit codes: 0 passed, 1 the tool could not run, 2 a gate failed (`lint` included, when no file it
found uses three.js), 3 only timings failed and the machine was busy (`gate.notJudged`): run again
before you change the page.

`offline FILE.html` opens the file from the disk with the network cut. Use it for every single-file
delivery: a page that works on a server can fail there. `--absent "lil-gui,stats-gl"` fails when a
word is still in the file.

`textureMB` is not the same quantity on the two renderers, so give each its own budget file.

## Limits

- Your own back-to-back timing on WebGL needs `gl.flush()` after each frame. Without it, a page with
  6 ms of GPU work per frame read 0.3 ms.
- Software rendering (`doctor` says so) gives usable pictures and useless timings.
- GPU time on `WebGPURenderer` comes from `GPUTimer`. Its result arrives when the next frame starts:
  awaiting it with the loop stopped never returns.
- With a composer on `WebGLRenderer`, `renderer.info` read after the frame shows the last pass only.
  The tool adds the passes up. Your own overlay must do the same.
- Several Chrome windows started at the same moment can fail. The tool tries again.
- Two tools measuring on one GPU at once spoil each other's timings: one page read 2.3 ms alone and
  22 ms beside other browsers. Measure alone.
