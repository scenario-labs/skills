// perf_panel.js: names what limits a frame, on the device that shows the page. For a real phone, or a page the toolkit cannot open.
// No dependency. Load it only when asked, after the scene is ready:
//   if (new URLSearchParams(location.search).has('perf')) (await import('./perf_panel.js')).perfPanel({ renderer, scene, camera, frame, unlit: new THREE.MeshBasicMaterial() });
// unlit: a plain material for the test that separates shading from vertices. frame(ms): your complete frame, updates and render() included. resize(dpr): only when setPixelRatio() is not enough (composer, own targets).

const now = () => performance.now(), wait = (ms = 0) => new Promise((ok) => setTimeout(ok, ms));
const at = (list, q) => { const s = [...list].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(s.length * q))] : null; };
const r1 = (x) => (x === null ? null : Math.round(x * 10) / 10);
const glOf = (r) => (r.isWebGLRenderer ? r.getContext() : r.backend.gl || null);

// WebGPURenderer draws a pass(), a bloom or a temporal effect once per frame number, and the number moves with the display. Frames sent back to back need their own.
const newFrame = (r) => { if (r.isWebGPURenderer) r.updateFrame(); };

async function gpuDone(r) {
  const gl = glOf(r);
  if (gl) gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); else await r.backend.device.queue.onSubmittedWorkDone();
}

// Time per frame when frames follow each other: the pace of the slowest stage. On WebGL the flush keeps frames apart; without it several
// can end in one pass where only the last picture is shaded, and the result reads far too low.
export async function sustained(renderer, frame, n = 30, tries = 5) {
  const gl = glOf(renderer), times = [];
  for (let k = 0; k < tries; k++) {
    await gpuDone(renderer); const a = now();
    for (let i = 0; i < n; i++) { newFrame(renderer); frame(now()); if (gl) gl.flush(); if (i % 3 === 2) await wait(); }
    await gpuDone(renderer); times.push((now() - a) / n); await wait(50);
  }
  return { best: Math.min(...times), tries: times.map(r1), busy: Math.min(...times) > 2 && Math.max(...times) > Math.min(...times) * 1.5 };   // the best try is the least disturbed one
}

export async function measureHere({ renderer, scene, camera, frame, resize = null, unlit = null, n = 30 }) {
  const dpr = renderer.getPixelRatio(), size = (x) => (resize ? resize(x) : renderer.setPixelRatio(x)), cpu = [], inRender = [], own = renderer.render;
  let spent = 0, depth = 0, aim = null; const one = () => { newFrame(renderer); frame(now()); };
  renderer.render = function (...a) {
    if (aim && a[1] === camera) { camera.quaternion.copy(aim); camera.updateMatrixWorld(); }                  // here and not before frame(): controls would turn the camera back
    const t = now(); depth++; try { return own.apply(this, a); } finally { if (--depth === 0) spent += now() - t; }   // a pass is drawn inside the render() of its pipeline: counted once
  };
  const out = { device: navigator.userAgent, screen: `${innerWidth} x ${innerHeight} at ${devicePixelRatio}`, renderer: renderer.isWebGLRenderer ? 'WebGLRenderer' : renderer.backend.isWebGPUBackend ? 'WebGPURenderer, WebGPU' : 'WebGPURenderer, WebGL 2 fallback', secure: isSecureContext, megapixels: r1(renderer.domElement.width * renderer.domElement.height / 1e6) };
  try {
    for (let i = 0; i < 20; i++) { one(); await gpuDone(renderer); await wait(); }                              // settle clocks and caches
    for (let i = 0; i < n; i++) { spent = 0; newFrame(renderer); const a = now(); frame(now()); cpu.push(now() - a); inRender.push(spent); await gpuDone(renderer); if (i % 5 === 4) await wait(); }
    const full = await sustained(renderer, frame, n);
    size(dpr / 2); await wait(200); const small = await sustained(renderer, frame, n); size(dpr); await wait(200);
    const old = new Map(); scene.traverse(({ geometry: g }) => { if (g && !old.has(g)) old.set(g, { ...g.drawRange, groups: g.groups.map((x) => [x, x.start, x.count]) }); });
    // same draws, one triangle each: with several materials, every group that was drawn keeps its own draw
    const single = (on) => old.forEach((r, g) => { for (const [x, start, count] of r.groups) { const drawn = Math.min(start + count, r.start + r.count) >= Math.max(start, r.start); x.start = !on ? start : drawn ? 0 : Infinity; x.count = on ? 3 : count; } g.setDrawRange(on ? 0 : r.start, on ? 3 : r.count); });
    single(true); const calls = await sustained(renderer, frame, n); single(false);
    let plain = null; if (unlit) { const was = scene.overrideMaterial; scene.overrideMaterial = unlit; one(); await gpuDone(renderer); plain = await sustained(renderer, frame, n); scene.overrideMaterial = was; one(); await gpuDone(renderer); }
    const main = at(cpu, 0.5), draw = at(inRender, 0.5);
    Object.assign(out, { sustainedMs: r1(full.best), sustainedTries: full.tries, busyDevice: full.busy, cpuMs: r1(main), renderMs: r1(draw), ownCodeMs: r1(Math.max(0, main - draw)), halfResolutionMs: r1(small.best), oneTriangleMs: r1(calls.best), unlitMs: plain && r1(plain.best) });
    const f = full.best;
    out.limit = out.busyDevice ? 'unknown: the tries differ by more than half, something else uses this device. Close it and measure again' : f < 3 ? 'nothing yet' : main >= f * 0.7 ? (draw > main / 2 ? 'main thread, inside render(): too many separate objects' : 'main thread, your own code') : small.best < f * 0.6 ? `GPU, pixels${plain && plain.best < small.best * 0.3 ? ', and mostly their shading (lights, material features)' : ''}` : plain && plain.best < f * 0.6 ? 'GPU, shading: lights and materials, on small triangles' : calls.best < f * 0.6 ? (plain ? 'GPU, vertices' : 'GPU, vertices or shading: pass `unlit` to separate them') : 'submission: draw calls, state changes, uploads';
    // two turns on the spot, through your own frame: what the first costs more than the second was prepared too late
    const q0 = camera.quaternion.clone(), up = camera.up.clone().normalize(), turn = q0.clone(), laps = [[], []];
    for (const lap of laps) for (let i = 1; i <= 24; i++) { aim = turn.setFromAxisAngle(up, i / 24 * Math.PI * 2).multiply(q0); const a = now(); one(); await gpuDone(renderer); lap.push(now() - a); if (i % 6 === 0) await wait(); }
    aim = null; camera.quaternion.copy(q0); camera.updateMatrixWorld();
    out.firstTurnWorstMs = r1(at(laps[0], 1)); out.secondTurnWorstMs = r1(at(laps[1], 1));
  } finally { renderer.render = own; }
  return out;
}

// The page as people see it, for minutes: median interval every 10 s. A phone that heats shows it here, never in a short test.
export function hold(frame, renderer, minutes = 5, show = () => {}) {
  return new Promise((ok) => {
    const rows = [], t0 = now(); let last = 0, buf = [], mark = t0;
    renderer.setAnimationLoop((t) => {
      frame(t); const n = now(); if (last && document.visibilityState === 'visible') buf.push(n - last); last = n;
      if (n - mark > 10000) { rows.push({ s: Math.round((n - t0) / 1000), medianMs: r1(at(buf, 0.5)), p95Ms: r1(at(buf, 0.95)) }); buf = []; mark = n; show(rows); }
      if (n - t0 > minutes * 60000) { renderer.setAnimationLoop(null); const m = (l) => at(l.map((x) => x.medianMs), 0.5); ok({ minutes, firstMs: m(rows.slice(0, 3)), lastMs: m(rows.slice(-3)), rows }); }
    });
  });
}

export function perfPanel(page) {
  const box = document.createElement('div'); box.style.cssText = 'position:fixed;left:8px;right:8px;bottom:8px;max-height:60vh;overflow:auto;z-index:99999;padding:12px;border-radius:10px;background:#fff;color:#111;font:14px/1.45 ui-monospace,monospace;white-space:pre-wrap;box-shadow:0 2px 18px #0006';
  const text = document.createElement('div'), bar = document.createElement('div'); let last = null; text.textContent = 'Ready. Close other tabs, unplug the phone, then measure.';
  const button = (label, f) => { const b = document.createElement('button'); b.textContent = label; b.style.cssText = 'font:600 15px system-ui;padding:10px 14px;margin:8px 8px 0 0;border:1px solid #888;border-radius:8px;background:#f2f2f2;color:#111'; b.onclick = f; bar.append(b); return b; };
  const show = (o) => { last = o; text.textContent = JSON.stringify(o, null, 1); console.log('PERF ' + JSON.stringify(o)); window.__PERF = o; };
  // one run at a time: a second one would take the animation loop of the first, which would then never end
  const run = async (f) => { runs.forEach((b) => { b.disabled = true; }); try { page.renderer.setAnimationLoop(null); text.textContent = 'Measuring. Do not touch the screen.'; await wait(300); show(await f()); } catch (e) { show({ error: String(e) }); } finally { page.renderer.setAnimationLoop(page.frame); runs.forEach((b) => { b.disabled = false; }); } };
  const runs = [button('Measure', () => run(() => measureHere(page))), button('Hold 5 min', () => run(() => hold(page.frame, page.renderer, 5, (rows) => { text.textContent = JSON.stringify(rows.slice(-6), null, 1); })))];
  button('Copy', () => navigator.clipboard && navigator.clipboard.writeText(JSON.stringify(last))); box.append(text, bar); document.body.append(box);
}
