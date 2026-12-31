# Phones, budgets, loading

## Budgets

These are where a design starts. The device decides. **Measured** means measured for this skill.
**Published** means stated by a source, usually without a test. **Working** is a starting value to
replace with your first real reading.

|                                     | Phone, mid-range      | Laptop, integrated | Desktop        | Status                                               |
| ----------------------------------- | --------------------- | ------------------ | -------------- | ---------------------------------------------------- |
| Frame, held for minutes             | 33 ms, 16.7 as a goal | 16.7 ms            | 16.7 or 8.3 ms | Working                                              |
| Draws, shadow passes included       | 100 to 200            | 300                | 1,000          | Phone published, others working                      |
| Triangles, shadow passes included   | 300,000               | 750,000            | 2 million      | Published, no test given                             |
| Pixel ratio                         | 1.5, at most 2        | 1.5                | 2              | Published                                            |
| Blended layers over the full screen | 1 or 2                | 3                  | 4              | Working                                              |
| Lights with a shadow                | 1                     | 1                  | 2              | Phone published, others working                      |
| Point lights reaching one pixel     | 2 to 4                | 8                  | 12             | Working                                              |
| Textures on the GPU                 | 128 MiB               | 256 MiB            | 512 MiB        | Working: half of a published phone failure at 268 MB |
| Download before the first picture   | 3 MB                  | 6 MB               | 10 MB          | Working, between two published sites                 |
| Longest freeze                      | 50 ms                 | 50 ms              | 50 ms          | Published: the long task limit                       |

Pass them to the tool, so that the build fails before a visitor's device does:

```json
{ "phone":   { "sustainedMs": 16, "drawCalls": 200, "triangles": 300000, "textureMB": 128, "hitchMs": 50 },
  "desktop": { "sustainedMs": 8,  "drawCalls": 1000, "triangles": 2000000, "textureMB": 512, "hitchMs": 50 } }
```

**What the phone profile of the toolkit is.** The size, the pixel ratio and a slowed processor. The
GPU, the memory speed and the heat stay those of the computer. A pass there never justifies quoting
a phone frame rate.

## Test on a real phone

1. **Serve it so that the phone gets the same renderer.** WebGPU needs a secure page.
   `http://192.168...` is not one: `navigator.gpu` is missing and WebGPURenderer uses its WebGL 2
   fallback in silence. On Android, `adb reverse tcp:8080 tcp:8080`, then open
   `http://localhost:8080` on the phone: localhost counts as secure. On an iPhone, use HTTPS.
2. **Add the panel**, `scripts/perf_panel.js`, behind a URL switch. It measures on the device, names
   the limit and shows it on the screen. No cable is needed for that part.
   ```js
   if (new URLSearchParams(location.search).has('perf'))
     (await import('./perf_panel.js')).perfPanel({ renderer, scene, camera, frame, unlit: new THREE.MeshBasicMaterial() });   // frame(ms) = your whole frame
   ```
3. **Prepare the phone.** Unplugged, above 50% battery, power saving off, other tabs closed, normal
   brightness. An iPhone in low power mode caps `requestAnimationFrame` at 30 per second, which
   looks like a slow scene.
4. **Measure with the phone cool**, three times, on the heaviest view.
5. **Keep it running for five minutes.** The panel prints the median interval every ten seconds.
   Compare the first thirty seconds with the last. What the phone holds at the end is its frame
   rate. The start is a sprint.
6. **Watch the reload.** An iPhone tab that reloads by itself ran out of memory: see
   [memory.md](memory.md).
7. **Look at it.** Text size, banding in dark gradients, z-fighting: a phone GPU has less precision.

Report the model, the system, the browser, the minutes and the renderer the panel names. No phone at
hand: say that the phone was not tested, and send the link with `?perf`.

## What a phone GPU punishes

It draws the screen in small tiles, from a memory shared with the processor.

- **Each pass costs a store and a reload** of its target. Count passes before draws. Two effects in
  one pass beat two passes.
- **Blended layers add up.** Mist, glass and particles cost their full area each time.
- **`discard`, `alphaTest`, written depth** switch off the hidden surface removal. Draw opaque
  first, then these, then blended.
- **Large textures without mipmaps** read memory all over the place.
- **Per-pass GPU times overlap** and cannot be added. Rank passes by removing one at a time.

## Loading

**First picture.** The page needs a real element before the canvas: a title, or a poster image. A
canvas is not a candidate for Largest Contentful Paint, and neither is a poster that covers the
whole viewport. Inset the poster slightly, or let the title count. Send the poster in the HTML, not
from a script.

**Order.** Page and poster, then the renderer code by `import()`, then the first view, then the
warm-up, then the rest of the scene while the visitor looks at the first view. Below the fold, start
when the section comes near.

**Progress.** `LoadingManager` counts files, and one large file makes a bar that waits at 90%. Weigh
by bytes when sizes are known, and keep the last fifth of the bar for the warm-up, which `warmUp()`
reports through `onProgress`.

**Files.** KTX2 for textures and Meshopt for geometry. Meshopt reduces the download, KTX2 mostly
reduces memory and removes the upload block: the same photo was 664 KB in ETC1S against 430 KB in
WebP. Brotli or gzip on `.glb` and `.wasm`. How to encode, which format by map, and the loader
setup: `scenario-threejs-assets`.

**Metrics.** `performance.mark('first-picture')` at the first useful frame, next to LCP in the
report. `tj.mjs measure` reads it. A warm-up done in one block delays the first tap: spread it.
