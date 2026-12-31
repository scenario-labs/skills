// slot_views.js: many pictures in the page, one canvas, one scene. Each picture is an HTML box (a slot); moving a picture is moving from one slot to another.
// Needs aim() and mix() from scroll_stage.js. Works with WebGLRenderer and WebGPURenderer.
import { aim, ease, mix, mixKeys } from './scroll_stage.js';

// The canvas is absolute, a little taller than the screen, and follows the page by a whole number of pixels: the browser scrolls it with the text,
// so pictures stay glued to their slots even when a frame is late. A fixed canvas would trail behind the text by a frame.
//   #views { position: absolute; left: 0; top: 0; width: 100%; height: 150lvh; pointer-events: none; }     its parent: position: relative
export function createSlotViews({ renderer, camera, canvas = renderer.domElement, views, prepare, render, bleed = 1.6, maxDpr = 2 }) {
  // views: [{ id, slot: element, key: { az, el, dist, at, fov, ... } }]. prepare(view, key): set the material, the pose. render(): renderer.render(...)
  const reduced = matchMedia('(prefers-reduced-motion: reduce)'), S = { W: 0, H: 0, off: 0, drawn: 0, frames: 0 }, live = new Map(), moves = new Map(); let raf = 0, last = 0, stale = true; renderer.autoClear = false;
  const box = (e) => { const r = e.getBoundingClientRect(); return { cx: r.left + r.width / 2, cy: r.top + r.height / 2, w: r.width, h: r.height }; };
  function measure() { stale = true; invalidate(); }
  function frame(now) {
    raf = 0; const dt = last ? Math.min(0.05, (now - last) / 1000) : 1 / 60; last = now;
    if (stale) { stale = false; S.W = canvas.clientWidth; S.H = canvas.clientHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, maxDpr)); renderer.setSize(S.W, S.H, false); S.off = null; }
    const pad = (S.H - innerHeight) / 2, end = Math.max(0, document.documentElement.scrollHeight - S.H), off = Math.round(Math.min(end, Math.max(0, scrollY - pad))); if (off !== S.off) { S.off = off; canvas.style.transform = `translate3d(0,${off}px,0)`; }
    const down = off - scrollY; renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true); S.drawn = 0; let busy = false;
    for (const v of views) {
      const m = moves.get(v.id), shown = v.slot && v.slot.checkVisibility(); if (!m && !shown) { live.delete(v.id); continue; }
      let slot = shown ? box(v.slot) : m.to, key = v.key; if (m) { m.t = Math.min(1, m.t + dt / m.seconds); const k = ease(m.t); slot = mix2(m.from.slot, m.away ? m.to : slot, k); key = mixKeys(m.from.key, v.key, k); if (m.t === 1) moves.delete(v.id); else busy = true; }
      live.set(v.id, { slot, key }); const q = Math.min(slot.w, slot.h) * bleed, w = Math.max(q, slot.w), h = Math.max(q, slot.h), x = Math.floor(slot.cx - w / 2), y = Math.floor(slot.cy - down - h / 2); if (y > S.H || y + h < 0 || x > S.W || x + w < 0) continue; // off the canvas: not drawn
      const x0 = Math.max(0, x), y0 = Math.max(0, y), x1 = Math.min(S.W, x + w), y1 = Math.min(S.H, y + h); renderer.setScissor(x0, renderer.isWebGLRenderer ? S.H - y1 : y0, x1 - x0, y1 - y0); // WebGLRenderer counts from the bottom, WebGPURenderer from the top
      aim(camera, key, { ...slot, cy: slot.cy - down }, S.W, S.H); prepare(v, key); renderer.clearDepth(); render(); S.drawn++; // the depth of the view before would cut this one where their edges overlap
    }
    renderer.setScissorTest(false); S.frames++; if (busy || api.busy?.(dt)) invalidate(); else last = 0;
  }
  const mix2 = (a, b, k) => ({ cx: mix(a.cx, b.cx, k), cy: mix(a.cy, b.cy, k), w: mix(a.w, b.w, k), h: mix(a.h, b.h, k) });
  function invalidate() { if (!raf) raf = requestAnimationFrame(frame); }
  // Change the page inside change(); every picture then travels from where it was drawn last to its slot in the new page. leave(id): where a picture without a slot goes
  function travel(change, { seconds = 0.9, leave } = {}) {
    const was = new Map([...live].map(([id, l]) => [id, structuredClone(l)])); change(); if (reduced.matches) { moves.clear(); return measure(); }
    for (const v of views) { const from = was.get(v.id), to = v.slot && v.slot.checkVisibility() ? box(v.slot) : null; if (from && to) moves.set(v.id, { from, to, t: 0, seconds }); else if (from) moves.set(v.id, { from, to: leave ? leave(v.id, from.slot) : { ...from.slot, cx: from.slot.cx - innerWidth }, away: true, t: 0, seconds }); else if (to) moves.set(v.id, { from: { slot: leave ? leave(v.id, to) : { ...to, cx: to.cx - innerWidth }, key: v.key }, to, t: 0, seconds }); } measure();
  }
  const off = new AbortController(), o = { signal: off.signal, passive: true }, ro = new ResizeObserver(measure); addEventListener('scroll', invalidate, o); ro.observe(canvas); ro.observe(document.body); invalidate();
  const api = { state: S, invalidate, measure, travel, moving: () => moves.size > 0, busy: null, dispose() { off.abort(); ro.disconnect(); cancelAnimationFrame(raf); } }; return api;
}

// A viewer without OrbitControls: a real range input turns the object, and a drag on the picture moves the same input. Keyboard and screen readers are served by the input,
// and the page keeps its vertical swipe. pad: the slot. range: <input type="range" min="-160" max="160">. onTurn(az, el): draw. Rises and stops at elMin, elMax
export function turntable({ pad, range, onTurn, el = 24, elMin = 8, elMax = 62, degreesPerWidth = 220 }) {
  let az = +range.value, from = null; const min = +range.min, max = +range.max, wrap = max - min >= 360, put = (a, e) => { az = wrap ? min + ((((a - min) % 360) + 360) % 360) : Math.min(max, Math.max(min, a)); el = Math.min(elMax, Math.max(elMin, e)); range.value = Math.round(az); onTurn(az, el); };
  pad.style.touchAction = 'pan-y'; pad.style.cursor = 'grab'; pad.style.userSelect = 'none';
  pad.addEventListener('pointerdown', (e) => { if (e.button) return; from = { x: e.clientX, y: e.clientY, az, el, touch: e.pointerType === 'touch' }; pad.setPointerCapture(e.pointerId); pad.style.cursor = 'grabbing'; });
  pad.addEventListener('pointermove', (e) => { if (!from) return; const w = pad.clientWidth; put(from.az - ((e.clientX - from.x) / w) * degreesPerWidth, from.touch ? from.el : from.el + ((e.clientY - from.y) / w) * 90); });
  for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) pad.addEventListener(n, () => { from = null; pad.style.cursor = 'grab'; }); // pointercancel: the browser took the swipe to scroll
  pad.addEventListener('dragstart', (e) => e.preventDefault()); range.addEventListener('input', () => { put(+range.value, el); });
  return { set: put, get az() { return az; }, get el() { return el; } };
}
