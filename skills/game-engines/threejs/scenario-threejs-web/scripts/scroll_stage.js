// scroll_stage.js: a page drives a picture. One fixed canvas behind normal HTML, one key per section, no dependency.
// Works with WebGLRenderer and WebGPURenderer (after await renderer.init()). Copy it into the project.
//
//   <section data-key> <div class="copy">text</div> <div data-slot><img src="still.webp" alt="..."></div> </section>
//
// The slot is an empty box that CSS puts where the subject must stand when its section is centered. CSS owns the composition, in every format.
// A key is a plain object: az, el (degrees), dist (scene units), at [x, y, z], fov (degrees, across the short side of the slot), and your own numbers.
// The distance never depends on the screen: the slot shows the same picture at every size, only larger or smaller. One still fits all screens.

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const ease = (t) => t * t * t * (t * (6 * t - 15) + 10);
export const mix = (a, b, t) => (typeof a === 'number' ? a + (b - a) * t : Array.isArray(a) ? a.map((v, i) => mix(v, b[i], t)) : t < 0.5 ? a : b);
// the state between two keys. A name missing from one of them keeps the value of the other
export function mixKeys(a, b, t) { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = mix(a[k] ?? b[k], b[k] ?? a[k], t); return o; }

// Put what the camera sees through its square view into the slot, without moving the camera. W, H: canvas in CSS pixels. slot: { cx, cy, w, h }.
export function aim(camera, s, slot, W, H) {
  const az = s.az * Math.PI / 180, el = s.el * Math.PI / 180, [x, y, z] = s.at || [0, 0, 0], q = Math.max(1, Math.min(slot.w, slot.h));
  camera.position.set(x + Math.sin(az) * Math.cos(el) * s.dist, y + Math.sin(el) * s.dist, z + Math.cos(az) * Math.cos(el) * s.dist); camera.lookAt(x, y, z);
  camera.fov = s.fov; camera.zoom = 1; camera.setViewOffset(q, q, q / 2 - slot.cx, q / 2 - slot.cy, W, H); // it also updates the projection
}

export function createScrollStage({ renderer, camera, canvas = renderer.domElement, sections, keys, draw, hold = 0.22, follow = 12, maxDpr = 2, reduced = matchMedia('(prefers-reduced-motion: reduce)') }) {
  const els = [...(typeof sections === 'string' ? document.querySelectorAll(sections) : sections)], n = els.length; if (keys.length !== n) throw new Error(`${n} sections, ${keys.length} keys`);
  const S = { y: 0, target: 0, W: 0, H: 0, dpr: 0, stops: [], frames: 0, resting: false }, jobs = new Set(); let raf = 0, last = 0, stale = true, gone = false;

  // All layout reads happen here, never in a frame. A stop is the scroll range where a section is at rest: one point, a pinned length, or the height a tall section has beyond the screen
  function measure() {
    const W = canvas.clientWidth, H = canvas.clientHeight, turned = S.W && W !== S.W, was = turned && place(S.target); if (!W || !H) return;
    const top = scrollY, end = Math.max(0, document.documentElement.scrollHeight - innerHeight);
    S.stops = els.map((e) => {
      const r = e.getBoundingClientRect(), slotEl = e.querySelector('[data-slot]') || e, s = slotEl.getBoundingClientRect(), pin = slotEl.closest('[data-pin]'); let from, to;
      if (pin) { from = r.top + top; to = from + r.height - pin.offsetHeight; } // the whole pinned length
      else { from = r.top + top + Math.min(0, (r.height - H) / 2); to = from + Math.max(0, r.height - H); } // centered, or read from top to bottom when it is taller than the screen
      from = clamp(from, 0, end); to = clamp(to, from, end);
      return { from, to, pin: !!pin, y: pin ? s.top - pin.getBoundingClientRect().top + s.height / 2 : s.top + top + s.height / 2, slot: { cx: s.left + s.width / 2, w: s.width, h: s.height } };
    });
    S.stops.forEach((c, i) => { if (Math.min(c.slot.w, c.slot.h) < 40) console.warn(`scroll_stage: the slot of section ${i} is ${Math.round(c.slot.w)} x ${Math.round(c.slot.h)}, so its picture is invisible. Give [data-slot] a width and a height.`); });
    stale = stale || W !== S.W || H !== S.H; S.W = W; S.H = H;
    if (turned) { const p = S.stops[was.i], q = S.stops[Math.min(n - 1, was.i + 1)]; scrollTo({ top: was.t ? p.to + (q.from - p.to) * was.t : p.from + (p.to - p.from) * was.local, behavior: 'instant' }); S.y = scrollY; } // a turned phone stays in its section
    read(); invalidate();
  }
  // from pixels to the story: i, the section at rest or being left. t, the way to the next one. local, the way through a pinned section
  function place(y) { const c = S.stops; let i = 0; while (i < n - 1 && y >= c[i + 1].from) i++; const a = c[i], b = c[i + 1]; if (!b || y <= a.to) return { i, t: 0, local: a.pin ? clamp((y - a.from) / Math.max(1, a.to - a.from)) : 0.5 }; return { i, t: (y - a.to) / (b.from - a.to), local: 1 }; }
  function read() { S.target = scrollY; if (reduced.matches) { const p = place(S.target), c = S.stops[p.i + (p.t > 0.5 ? 1 : 0)]; S.target = S.y = (c.from + c.to) / 2; } } // cuts from still to still, no travel

  // Everything on screen comes from y. Nothing is added to what was there before, so the way back is the way there.
  // t: raw way to the next section. k: the same with rests and easing, already applied to s and slot. local: way through a pinned section
  // page: where the page really is. A section taller than the screen carries its slot along with its text
  function stateAt(y, page = y) {
    const p = place(y), j = Math.min(n - 1, p.i + 1), k = ease(clamp((p.t - hold) / (1 - 2 * hold))), at = (c) => ({ ...c.slot, cy: c.pin ? c.y : c.y - clamp(page, c.from, c.to) }), a = at(S.stops[p.i]), b = at(S.stops[j]);
    return { s: mixKeys(keys[p.i], keys[j], k), slot: mixKeys(a, b, k), x: p.i + p.t, i: p.i, t: p.t, k, local: p.local, reduced: reduced.matches, W: S.W, H: S.H };
  }
  function redraw() {
    if (stale) { stale = false; S.dpr = Math.min(devicePixelRatio, maxDpr); renderer.setPixelRatio(S.dpr); renderer.setSize(S.W, S.H, false); } // in the same task as the draw, or the canvas shows one empty frame
    const v = stateAt(S.y, reduced.matches ? scrollY : S.target); aim(camera, v.s, v.slot, S.W, S.H); draw(v); S.frames++; S.view = v;
  }
  // One section at rest, alone on a transparent square, for posters and fallbacks. bleed: how much larger than the slot. Leaves the page as it was
  function still(i, { size = 1400, bleed = 1.6, local = 0.5, type = 'image/webp', quality = 0.86 } = {}) {
    renderer.setPixelRatio(1); renderer.setSize(size, size, false); const q = size / bleed, slot = { cx: size / 2, cy: size / 2, w: q, h: q };
    aim(camera, keys[i], slot, size, size); draw({ s: keys[i], slot, x: i, i, t: 0, k: 0, local, reduced: false, W: size, H: size, still: true });
    const done = new Promise((ok) => canvas.toBlob(ok, type, quality)); stale = true; redraw(); return done; // toBlob reads the pixels before the next draw
  }
  function tick(now) {
    raf = 0; const dt = last ? Math.min(0.1, (now - last) / 1000) : 1 / 60; last = now; const gap = S.target - S.y;
    S.y = reduced.matches || Math.abs(gap) < 0.25 || Math.abs(gap) > 1.5 * S.H ? S.target : S.y + gap * (1 - Math.exp(-dt * follow)); // nearly the same delay at 60 and 120 Hz, lands exactly, and a far jump is a cut
    for (const f of jobs) if (f(dt) === false) jobs.delete(f);
    redraw(); S.resting = S.y === S.target && !jobs.size; if (S.resting) last = 0; else invalidate();
  }
  function invalidate() { S.resting = false; if (!raf) raf = requestAnimationFrame(tick); }
  const onScroll = () => { const was = S.y; read(); if (S.y !== was || S.target !== S.y || S.stops[S.view?.i]?.to > S.stops[S.view?.i]?.from) invalidate(); };

  const off = new AbortController(), o = { signal: off.signal }, ro = new ResizeObserver(measure);
  measure(); S.y = S.target; addEventListener('scroll', onScroll, { ...o, passive: true }); reduced.addEventListener('change', () => { read(); invalidate(); }, o); ro.observe(canvas); ro.observe(document.body);
  return {
    state: S, measure, invalidate, redraw, stateAt, still,
    run(f) { jobs.add(f); invalidate(); return () => jobs.delete(f); }, // f(dt) once per frame until it returns false: a tune that plays, a color that fades
    settled: () => new Promise((ok) => { const w = () => (S.resting || gone ? ok() : setTimeout(w, 30)); w(); }), // a disposed stage answers too
    dispose() { gone = true; off.abort(); ro.disconnect(); cancelAnimationFrame(raf); jobs.clear(); },
  };
}
