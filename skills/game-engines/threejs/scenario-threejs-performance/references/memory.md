# Memory: textures, targets, leaks, a lost context

A page that dies on a phone rarely had too many triangles. It held too many uncompressed pixels.

## Count it

File size predicts nothing. A 430 KB WebP and a 6,365 KB PNG of the same 2048 picture both take
21.33 MiB on the GPU.

| What                                     | Bytes on the GPU                                                    | 2048 x 2048                              |
| ---------------------------------------- | ------------------------------------------------------------------- | ---------------------------------------- |
| PNG, JPEG, WebP, AVIF                    | width x height x 4 x 1.33                                           | 21.33 MiB                                |
| KTX2 UASTC (close surfaces, normal maps) | width x height x 1.33                                               | 5.33 MiB                                 |
| KTX2 ETC1S (color seen from afar)        | width x height x 0.67                                               | 2.67 MiB                                 |
| Half float target                        | width x height x 8                                                  | 32 MiB, plus depth                       |
| Shadow map of a point light              | six faces, 4 bytes a texel                                          | 96 MiB                                   |
| Canvas                                   | width x height x 4, twice or three times, plus depth, times samples | 56 MiB more for 4 samples at 2560 x 1440 |

The first three rows were read from `info.memory.texturesSize`. The others are arithmetic. A device
can pick another GPU format for the same KTX2 file.

What the counters leave out: the canvas, its multisampled copies, and on `WebGLRenderer` every byte
figure, since `info.memory` only counts textures there. `tj.mjs measure` adds up `textureMB` and
`canvasMB` by itself.

## Reduce it, in this order

1. **Remove copies.** A texture drawn or loaded per object is the most common cause. In the worked
   example, sharing them took 1,254 textures to 25, and 1,021 MiB to 231, with the same picture.
2. **Halve the size** of whatever is never seen close: four times less.
3. **Change the format** to KTX2: four to eight times less, and the upload no longer blocks a frame.
   See `scenario-threejs-assets`.
4. **Reduce targets.** Bloom, blur and AO at half size. No depth buffer where nothing is depth
   tested. `samples` only on the target that draws edges.
5. **Free what is left behind** (below).

## Free a scene

`scene.remove()` frees nothing. Garbage collection does not either: `info` keeps counting, and the
GPU keeps the data until the browser decides.

```js
// release.js: give back what a scene holds. `keep`: a Set of geometries, materials and textures that another scene still uses.
const texturesOf = (m) => {
  const out = [];
  for (const v of Object.values(m)) { if (v && v.isTexture) out.push(v); else if (v && v.isNode) v.traverse((n) => { if (n.isTextureNode && n.value) out.push(n.value); }); }
  for (const u of Object.values(m.uniforms || {})) if (u.value && u.value.isTexture) out.push(u.value);
  return out;
};

export function release(root, { keep = new Set() } = {}) {
  const stay = new Set(keep), seen = new Set(), count = { geometries: 0, materials: 0, textures: 0, others: 0 };
  for (const x of keep) if (x.isMaterial) texturesOf(x).forEach((t) => stay.add(t));               // a material that stays needs its textures
  const pictures = new Set([...stay].filter((x) => x.isTexture).map((t) => t.source));             // clones share one picture: it stays as long as one of them does
  const free = (x, kind) => { if (!x || stay.has(x) || seen.has(x) || !x.dispose) return; seen.add(x); x.dispose(); count[kind]++; };
  const texture = (t) => { if (stay.has(t)) return; free(t, 'textures'); const d = t.source.data; if (d && d.close && !pictures.has(t.source)) d.close(); };   // glTF images are ImageBitmaps
  root.traverse((o) => {
    if (o.geometry) free(o.geometry, 'geometries');
    for (const m of [].concat(o.material || [], o.customDepthMaterial || [], o.customDistanceMaterial || [])) { if (stay.has(m)) continue; texturesOf(m).forEach(texture); free(m, 'materials'); }
    if (o.skeleton) free(o.skeleton, 'others');
    if (o.isInstancedMesh || o.isBatchedMesh || o.isLight) free(o, 'others');                      // instance buffers, shadow maps
  });
  for (const k of ['environment', 'background']) if (root[k] && root[k].isTexture) texture(root[k]);
  root.clear();
  return count;
}
```

`texture.clone()` shares one picture with its source. A clone in `keep` holds the picture for both,
and a material in `keep` holds its textures.

Also, outside the scene graph:

- stop the loop first, then `mixer.stopAllAction()` and `mixer.uncacheRoot(root)`;
- render targets, `composer.dispose()` and each pass, `RenderPipeline.dispose()`, `PMREMGenerator`,
  controls, `KTX2Loader.dispose()`;
- listeners, observers, timers and workers: each one can keep the whole scene alive;
- the renderer, only when the canvas goes away: `renderer.dispose()`, then on `WebGLRenderer`
  `renderer.forceContextLoss()`. Without the second call the context stays. A browser keeps about
  16, then takes the oldest one away, which shows as a blank canvas elsewhere on the page.

**Prove it.** Checking for growth on an idle page does not find a leak between scenes. Give the page
`__TJ_APP.mount()` and `unmount()`, then `tj.mjs measure PAGE --cycles 5`. Textures and geometries
must be equal after the second and the fifth return. The first return is not a reference, since
shared assets stay on purpose.

## A lost context

It happens on phones: too much memory, a locked screen, a driver reset. Test it before a user does,
with `tj.mjs measure PAGE --loss`.

| Renderer                        | What comes back                                                                                                                                       |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `WebGLRenderer`                 | It redraws by itself. What was drawn once does not: the PMREM environment, baked targets, frozen shadow maps. Do them again on `webglcontextrestored` |
| `WebGPURenderer`, both backends | Nothing. It stays black, even if the browser restores the context. Build a new renderer on a new canvas and keep the same scene                       |

On `WebGLRenderer`:

```js
renderer.domElement.addEventListener('webglcontextrestored', () => {
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(room, 0.04).texture;
  scene.traverse((o) => { if (o.isLight && o.castShadow) o.shadow.needsUpdate = true; });
  // and every target you draw once
});
```

In the worked example this took the difference after a loss from 7% of the picture to 0.002%. Add
the listener after the renderer is created, so that three.js restores its own state first.

On `WebGPURenderer`, both backends:

```js
// recover.js: WebGPURenderer never draws again after its device or context is lost. The app builds a new renderer and bakes again.
// make()            returns a started renderer: new canvas in the page, size, tone mapping, await init()
// bake(renderer)    everything drawn once: environment, baked targets, frozen shadows
// loop(ms, renderer) the frame
export async function keepAlive({ make, bake = () => {}, loop, onGiveUp = () => {}, tries = 2, onRenderer = () => {} }) {
  let losses = 0, renderer = null;
  const start = async () => {
    renderer = await make(); await bake(renderer); onRenderer(renderer);
    const report = renderer.onDeviceLost;
    renderer.onDeviceLost = async (info) => {
      const old = renderer; report.call(old, info); old.setAnimationLoop(null);        // the default marks the renderer as lost and logs the reason
      try { old.dispose(); } catch { /* the device is gone, nothing to free */ }
      old.domElement.remove();
      if (++losses > tries) onGiveUp(); else await start();        // give up: show a still image, never a black box
    };
    const current = renderer; current.setAnimationLoop((ms) => loop(ms, current));
  };
  await start();
  return { get renderer() { return renderer; }, get losses() { return losses; } };
}
```

```js
const life = await keepAlive({
  make: async () => {
    const r = new THREE.WebGPURenderer({ antialias: true });
    r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.setSize(innerWidth, innerHeight);
    document.querySelector('#stage').append(r.domElement); await r.init(); return r;
  },
  bake: (r) => { scene.environment = new THREE.PMREMGenerator(r).fromScene(room, 0.04).texture; },
  loop: (ms, r) => r.render(scene, camera),
  onGiveUp: () => document.querySelector('#stage').classList.add('still'),   // the poster image
});
```

**With effects or a simulation.** The pipeline, its passes and the content of every storage buffer
belong to the lost renderer. Build the pipeline again in `bake`, and run the kernels that fill the
buffers. The scene, the materials and the kernels themselves are kept.

```js
let pipeline;
const life = await keepAlive({
  make,                                                       // as above
  bake: (r) => {
    pipeline = new THREE.RenderPipeline(r);
    const view = pass(scene, camera).getTextureNode(); pipeline.outputNode = view.add(bloom(view, 0.05));
    r.compute(init);                                          // buffers restart from their CPU values, often zeros
  },
  loop: (ms, r) => { r.compute(step); pipeline.render(); },
});
```

Tested on both backends with 400 particles on a ring. With this code the ring is back after each of
two losses. With the old pipeline the canvas stays black. Without `init` all the particles sit on
one point.

Controls and listeners attached to the old canvas must move to the new one. Attach them to a parent
element from the start, and nothing needs to move.
