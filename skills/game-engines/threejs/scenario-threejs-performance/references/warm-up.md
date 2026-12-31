# Warm-up without a freeze

The first time something is drawn, its program is compiled and its textures and buffers are sent.
When that happens in front of a visitor, the page stops. The fix is to make it happen behind the
loading screen, all of it.

`await renderer.compileAsync(scene, camera)` alone does not do that. It returns, no warning is
printed, and the freeze is still there.

## What `compileAsync` leaves for the first frame

Counted on r188 with a new renderer for each line: programs (WebGL) or pipelines (WebGPU) that the
first real frame still had to create after the promise resolved.

| Case                    | WebGLRenderer | WebGPU             | WebGL 2 fallback |
| ----------------------- | ------------- | ------------------ | ---------------- |
| Object in view          | 0             | 1, the output step | 1                |
| Object out of view      | 0             | **2**              | **2**            |
| `visible = false`       | 0             | **2**              | **2**            |
| Second level of a `LOD` | 0             | **2**              | **2**            |
| Shadow caster           | **1**         | **2**              | **2**            |
| Transmission            | **1**         | **2**              | 1                |
| Post chain with bloom   | **11**        | **10**             | **8**            |
| Light switched on later | **2**         | **3**              | **3**            |

With `warmUp()` below, every line reads 0, except the last. Nothing can prepare a light that does
not exist yet: keep the light count constant, switch with `intensity`, and add
`light.shadow.autoUpdate = light.intensity > 0` so that a dark light stops drawing its shadow map
(unless a material reads that map). The same goes for a lamp inside a hidden group: when the group
appears, the count changes. Keep lamps outside the groups that hide.

Four more things it leaves out:

- **Compute kernels.** The first `renderer.compute()` builds its pipeline on the spot. An explosion
  that starts during play freezes, although the page passed. Give every kernel to
  `warmUp({ kernels })`: it compiles them and runs none. Three kernels made 3 pipelines at their
  first run, then 0.
- **Textures.** They are sent at the first draw. One uncompressed 2048 image blocks the page on
  WebGL. A KTX2 file does not.
- **The driver, on WebGL.** A program that reports ready is still finished at its first real draw,
  in the browser's GPU process. Only a real draw removes it. Hence step 4 below.
- **A render during the wait.** On `WebGLRenderer` r188, drawing while `compileAsync` is pending can
  make it resolve with programs still linking. Stop the loop first, then poll `isReady()`.

## The module

```js
// warmup.js: everything a scene may ever show is compiled, uploaded and drawn once behind the loading screen.
const wait = (ms = 0) => new Promise((ok) => setTimeout(ok, ms));
const drawable = (o) => o.isMesh || o.isPoints || o.isLine || o.isSprite;

// wait until the GPU has finished what was sent
export async function gpuDone(renderer) {
  const gl = renderer.isWebGLRenderer ? renderer.getContext() : renderer.backend.gl;
  if (gl) gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
  else await renderer.backend.device.queue.onSubmittedWorkDone();
}

// every texture a material can reach: slots, ShaderMaterial uniforms, TSL nodes
function texturesOf(material, found) {
  for (const v of Object.values(material)) {
    if (v && v.isTexture) found.add(v);
    else if (v && v.isNode) v.traverse((n) => { if (n.isTextureNode && n.value) found.add(n.value); });
  }
  for (const u of Object.values(material.uniforms || {})) if (u.value && u.value.isTexture) found.add(u.value);
}

/**
 * renderer   WebGLRenderer or WebGPURenderer
 * draw       your real frame, post chain included. Default: renderer.render(scene, camera)
 * passes     WebGPURenderer: the pass(scene, camera) nodes of your RenderPipeline
 * kernels    WebGPURenderer: every compute node that runs later. They are compiled, not run
 * target     WebGLRenderer with a composer: composer.renderTarget1, so that programs match the pass
 * perStep    objects drawn per step
 */
export async function warmUp({ renderer, scene, camera, draw = () => renderer.render(scene, camera), passes = [], kernels = [], target = null, perStep = 2, onProgress = () => {} }) {
  if (renderer.isWebGPURenderer) await renderer.init();
  const native = !!(renderer.backend && renderer.backend.isWebGPUBackend), t0 = performance.now(), undo = [], items = [];
  const redraw = () => { if (renderer.isWebGPURenderer) renderer.updateFrame(); draw(); };          // a pass() draws once per frame number: without a new number the second call shows the old picture

  // 1. show everything and stop culling. Lights stay as they are: one switched on later is a new program for every lit material
  scene.traverse((o) => {
    if (o.isLight) return;
    if (!o.visible) {
      o.visible = true; undo.push(() => { o.visible = false; });
      o.traverse((l) => { if (l.isLight && l.visible) { l.visible = false; undo.push(() => { l.visible = true; }); } });   // its lamps are not in the first frame either: counted here, they would compile every lit material for one lamp too many
    }
    if (o.isLOD) { const auto = o.autoUpdate; o.autoUpdate = false; undo.push(() => { o.autoUpdate = auto; }); }
    if (!drawable(o)) return;
    items.push(o);
    if (o.frustumCulled) { o.frustumCulled = false; undo.push(() => { o.frustumCulled = true; }); }
  });

  // 2. programs and pipelines. Nothing may render while this is pending
  if (passes.length) for (const p of passes) await p.compileAsync(renderer);
  else {
    const old = renderer.getRenderTarget(); if (target) renderer.setRenderTarget(target);
    const compiled = renderer.compileAsync(scene, camera); renderer.setRenderTarget(old); await compiled;
  }
  if (kernels.length) await renderer.compileComputeAsync(kernels);
  if (renderer.isWebGLRenderer) while (renderer.info.programs.some((p) => !p.isReady())) await wait(10);

  // 3. textures, one per task
  const textures = new Set();
  for (const o of items) for (const m of [].concat(o.material)) texturesOf(m, textures);
  for (const t of textures) { if (t.isRenderTargetTexture || !t.source.data) continue; renderer.initTexture(t); await wait(); }

  // 4. WebGL only: the driver finishes a program at its first real draw. A few objects per step, through the real frame
  if (!native) {
    const seen = new Set(), first = items.filter((o) => { const k = [[].concat(o.material).map((m) => m.uuid), o.geometry.uuid, o.receiveShadow, !!o.isInstancedMesh, !!o.isSkinnedMesh].join(); return !seen.has(k) && seen.add(k); });
    const masks = new Map(items.map((o) => [o, o.layers.mask])), hide = (o) => { o.layers.mask = 0; }, show = (o) => { o.layers.mask = masks.get(o); };
    items.forEach(hide);                                                                          // a mask hides one object, not its children
    for (let i = 0; i < first.length; i += perStep) {
      const some = first.slice(i, i + perStep);
      some.forEach(show); redraw(); await gpuDone(renderer); some.forEach(hide);
      onProgress(Math.min(1, (i + perStep) / first.length)); await wait();
    }
    items.forEach(show);
  }

  // 5. one full frame with everything on: shadow passes, effects, environment. Then put the scene back.
  // Frozen shadow maps were drawn above while most objects were hidden: ask for them again, now and for the first real frame
  const refreeze = () => { scene.traverse((o) => { if (o.isLight && o.castShadow && !o.shadow.autoUpdate) o.shadow.needsUpdate = true; }); if (!renderer.shadowMap.autoUpdate) renderer.shadowMap.needsUpdate = true; };
  refreeze(); redraw(); await gpuDone(renderer);
  undo.reverse().forEach((f) => f()); refreeze();
  onProgress(1);
  return { ms: Math.round(performance.now() - t0), objects: items.length, textures: textures.size, programs: renderer.isWebGLRenderer ? renderer.info.programs.length : renderer.info.memory.programs };
}
```

```js
// WebGLRenderer, no effects
await warmUp({ renderer, scene, camera, onProgress: (x) => { bar.style.width = `${x * 100}%`; } });

// WebGLRenderer with EffectComposer: programs depend on the target they draw into
await warmUp({ renderer, scene, camera, draw: () => composer.render(), target: composer.renderTarget1 });

// WebGPURenderer with a RenderPipeline: compile through the pass, after setMRT() and getTextureNode()
await warmUp({ renderer, scene, camera, draw: () => pipeline.render(), passes: [scenePass], kernels: [spawn, move] });

renderer.setAnimationLoop(frame);            // only now
```

## Before you call it

1. Every light, the environment, the fog, the shadow settings and the tone mapping are final. Each
   one is part of every program.
2. Everything that may appear later is in the scene, hidden if needed: menus, effects, the next
   room, the second state of a door, the winning screen. One pooled instance of each kind is enough.
3. The loop is stopped.
4. The loading screen covers the canvas. The module draws the scene in pieces, and that is visible.
5. **`draw()` really draws.** On `WebGPURenderer` a `pass()` draws once per frame number, and the
   number moves with the display. The module calls `renderer.updateFrame()` before each draw. Code
   of your own that draws twice in a row needs it too.
6. **Turn your own culling off too.** Zones, chunks, rooms and portals that skip what is behind the
   camera also skip it here. This happened in the worked example: a view test added to the light
   zones brought the freeze back, without a message. Give such code an `all` switch for the warm-up.
7. The page is not in a hidden tab: timers slow down there, and the warm-up takes far longer.

A scene in chapters warms the first one up behind the loading screen, and the next ones while the
visitor reads. Call it with a group for `scene` only when that group holds the same lights: programs
compiled under another light count are useless.

## Prove it

```
node scripts/first-visit.mjs page.html                    # this skill: exit code 2 above 50 ms
node scripts/tj.mjs measure page.html --profiles desktop
```

- `turn.hitchMs`: the worst frame of a first full turn, minus the second turn. Above 30, something
  was prepared too late.
- `reveal.hitchMs`: the cost of showing at once everything that starts hidden.
- **A fresh browser is not a first visit.** The system also keeps compiled shaders, below the
  browser (seen on macOS). From the second test on, `turn.hitchMs` reads a small freeze where a
  visitor gets a long one. `first-visit.mjs` adds one instruction with a random constant to each
  fragment shader, so that no cache knows it. The picture stays the same. It works on
  `WebGLRenderer`, WebGPU and the fallback.

The worked example on `WebGLRenderer`, worst frame of the first turn:

|                              | New shaders, as a first visitor | Known shaders, as your second test |
| ---------------------------- | ------------------------------- | ---------------------------------- |
| Without warm-up              | 1,876 ms                        | 70 ms                              |
| With warm-up                 | 10 ms                           | 9 ms                               |
| Page ready, without and with | 3.9 s, 9.0 s                    | 0.9 s, 2.3 s                       |

The last line is the price: the wait moves behind the loading bar, and the bar must show progress.
On `WebGPURenderer` the same page went from 1,982 to 9 ms, and was ready in 1.9 s instead of 0.9.

## Fewer programs first

A warm-up hides a cost, it does not remove it. Two materials with different _features_ are two
programs: a map or none, a normal map or none, double sided or not, instanced or not. Give the odd
one out a flat 1 x 1 map, and two programs become one. Changing a color, a number or the picture
inside a map never creates one. The exception is a number that switches a feature on when it leaves
0: `transmission`, `clearcoat`, `sheen`, `alphaTest`. List `renderer.info.programs` on WebGLRenderer
and ask of each one why it exists.
