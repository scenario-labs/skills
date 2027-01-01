// film_core.js: the page side of a film rendered from code. Every value is a function of the film time,
// so frame 812 is the same picture whether it is drawn first, last or twice. No import: pass THREE where it is needed.

// ---------------------------------------------------------------- numbers that never change
export const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const hash = (...k) => { let h = 2166136261; for (const v of k) { h = Math.imul(h ^ (Math.round(v * 1024) | 0), 16777619); h ^= h >>> 13; } h = Math.imul(h ^ (h >>> 15), 2246822507); return ((h ^ (h >>> 13)) >>> 0) / 4294967296; };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
export const span = (t, a, b) => clamp((t - a) / (b - a)); // 0 before a, 1 after b
export const ease = { line: (x) => x, rest: (x) => x * x * x * (x * (6 * x - 15) + 10), out: (x) => 1 - (1 - x) ** 3, in: (x) => x ** 3 }; // rest: speed and acceleration are 0 at both ends
// A slow continuous wander for a hand or a current: smooth noise, same value for the same time. Amplitude 1.
// period: a whole number of units of t after which it repeats, for a loop. 0 never repeats.
export const drift = (t, seed = 0, period = 0) => { let v = 0; for (let k = 0; k < 3; k++) { const x = t * 2 ** k + seed * 17.3, i = Math.floor(x), f = ease.rest(x - i), m = period * 2 ** k, at = (j) => hash(m ? ((j % m) + m) % m : j, seed, k); v += mix(at(i), at(i + 1), f) / 2 ** k; } return (v / 1.75) * 2 - 1; };

// Keys: [[time, value, ease], ...], value a number or an array. The ease belongs to the move that ARRIVES at the key. Held before the first and after the last.
export function keys(list) {
  return (t) => { if (t <= list[0][0]) return list[0][1]; const n = list.length; if (t >= list[n - 1][0]) return list[n - 1][1]; let i = 1; while (list[i][0] < t) i++; const [a, va] = list[i - 1], [b, vb, e = 'rest'] = list[i], k = (typeof e === 'function' ? e : ease[e])((t - a) / (b - a)); return Array.isArray(va) ? va.map((v, j) => mix(v, vb[j], k)) : mix(va, vb, k); };
}

// ---------------------------------------------------------------- the clock
// shots: [{ name, at }] in seconds. Cuts are rounded to whole frames once, here, and nowhere else.
export function timeline({ fps = 30, duration, shots, bpm = 0, first = 0, shutter = 0.5 }) {
  const frames = Math.round(duration * fps), S = shots.map((s, i) => { const a = Math.round(s.at * fps), b = i + 1 < shots.length ? Math.round(shots[i + 1].at * fps) : frames; return { ...s, index: i, first: a, last: b - 1, from: a / fps, to: b / fps }; });
  const at = (t) => { const f = Math.floor(clamp(t, 0, duration) * fps + 1e-6); let i = S.length - 1; while (i > 0 && S[i].first > f) i--; const s = S[i]; return { t, shot: s, local: t - s.from, u: clamp((t - s.from) / (s.to - s.from)), frame: Math.min(f, frames - 1) }; };
  return { fps, duration: frames / fps, frames, shots: S, at, beat: (n) => first + (n * 60) / bpm, bar: (n, per = 4) => first + (n * per * 60) / bpm,
    // The open shutter of one frame, cut in n moments. It opens at the frame and closes before the next one, so it never sees the other side of a cut.
    open: (frame, n = 1, sh = shutter) => (n === 1 ? [frame / fps] : Array.from({ length: n }, (_, i) => (frame + ((i + 0.5) / n) * sh) / fps)) };
}

// ---------------------------------------------------------------- things that have a memory
// A simulation stepped once at a constant tick into an array, then read at any time. step(state, dt, t, i) must use rng(), never Math.random or a clock.
// quats: offsets of quaternions inside one record; they are blended on the short way and normalized.
export function bake({ duration, tick = 1 / 120, size, start, step, read, quats = [] }) {
  const n = Math.ceil(duration / tick) + 2, data = new Float32Array(n * size), s = start();
  for (let i = 0; i < n; i++) { read(s, data, i * size); step(s, tick, i * tick, i); }
  return { data, ticks: n, bytes: data.byteLength, at(t, out = new Float32Array(size)) { const x = clamp(t / tick, 0, n - 1.0001), i = Math.floor(x), k = x - i, a = i * size, b = a + size; for (let j = 0; j < size; j++) out[j] = mix(data[a + j], data[b + j], k);
    for (const q of quats) { let d = 0; for (let j = q; j < q + 4; j++) d += data[a + j] * data[b + j]; let l = 0; for (let j = q; j < q + 4; j++) { out[j] = mix(data[a + j], d < 0 ? -data[b + j] : data[b + j], k); l += out[j] ** 2; } l = Math.sqrt(l); for (let j = q; j < q + 4; j++) out[j] /= l; } return out; } };
}

// An effect that reads its own last picture (trails, feedback, eye adaptation): replay the shot up to the frame asked for.
// draw(frame) draws one frame into the history. reset() must really EMPTY it: build the effect again, or clear its targets.
// Asked in order it draws once per frame; asked out of order it starts again at the first frame of the shot. A finite `memory` is faster and only close.
// before: frames drawn ahead of the first one of the shot. For a loop, one full turn; draw() then gets negative numbers.
export function replay({ time, draw, reset, memory = Infinity, before = 0 }) {
  let last = -9; return (f) => { const s = time.at((f + 0.5) / time.fps).shot; let n = 0; if (f !== last + 1 || f === s.first) { reset(); for (let k = Math.max(s.first - before, f - memory); k < f; k++, n++) draw(k); } draw(f); last = f; return n; };
}

// A clip on a skeleton at a given second, forward or backward. A finished LoopOnce action stays paused: after it, mixer.setTime() puts the FIRST pose on screen, whatever the second.
export function poseClip(action, t, { loop = false, weight = 1 } = {}) {
  const d = action.getClip().duration; action.enabled = true; action.paused = false; if (!action.isRunning()) action.play(); action.setEffectiveTimeScale(1); action.setEffectiveWeight(weight); action.time = loop ? ((t % d) + d) % d : clamp(t, 0, d); return action;
} // then once per frame: mixer.update( 0 )

// ---------------------------------------------------------------- the open shutter
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
// Moves the picture by less than a pixel, so the moments of one shutter also smooth the edges. n = 1 leaves the camera alone.
export function jitter(camera, i, n, w, h) { if (n === 1) { camera.clearViewOffset(); return; } camera.setViewOffset(w, h, halton(i + 1, 2) - 0.5, halton(i + 1, 3) - 0.5, w, h); }

// The same moments also open the lens: call it instead of jitter(), after the camera is placed. radius and focus in meters.
// A real lens has radius = millimeters / ( 2000 * f-number ): 50 mm at f/2 is 0.0125. Take 24 moments, or the blur shows separate copies.
export function openLens(camera, i, n, w, h, { radius = 0, focus = 1 } = {}) {
  if (n === 1 || !radius) { jitter(camera, i, n, w, h); return; }
  const a = i * 2.39996, r = radius * Math.sqrt((i + 0.5) / n), x = Math.cos(a) * r, y = Math.sin(a) * r, px = h / (2 * Math.tan((camera.fov * Math.PI) / 360)) / focus;
  camera.translateX(x); camera.translateY(y); camera.updateMatrixWorld(); camera.setViewOffset(w, h, halton(i + 1, 2) - 0.5 - x * px, halton(i + 1, 3) - 0.5 + y * px, w, h);
}

// WebGLRenderer. shutter.frame(times, (t, i, n, target) => draw the LINEAR scene at t into target, (texture) => tone map to the canvas)
// The mean is taken in linear light, before tone mapping: a lamp that crosses the frame keeps its brightness.
export function createShutter(THREE, renderer, w, h) {
  const make = (type, depth) => new THREE.WebGLRenderTarget(w, h, { type, depthBuffer: depth, generateMipmaps: false }), sum = make(THREE.FloatType, false); let one = make(THREE.HalfFloatType, true), size = [w, h];
  const quad = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)), new THREE.ShaderMaterial({ uniforms: { map: { value: null }, k: { value: 1 } }, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform sampler2D map;uniform float k;void main(){gl_FragColor=texelFetch(map,ivec2(gl_FragCoord.xy),0)*k;}', blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthTest: false, depthWrite: false, toneMapped: false })), cam = new THREE.Camera(); quad.frustumCulled = false;
  renderer.getContext().getExtension('EXT_float_blend');
  return { sum, resize(a, b) { if (a === size[0] && b === size[1]) return; size = [a, b]; sum.setSize(a, b); one.setSize(a, b); },
    frame(times, draw, finish) {
      const n = times.length, auto = renderer.autoClear, c = new THREE.Color(), a = renderer.getClearAlpha(); renderer.getClearColor(c);
      if (n === 1) { draw(times[0], 0, 1, one); finish(one.texture); return; }
      times.forEach((t, i) => { draw(t, i, n, one); renderer.setRenderTarget(sum); renderer.autoClear = false; if (i === 0) { renderer.setClearColor(0, 0); renderer.clear(true, false, false); renderer.setClearColor(c, a); } quad.material.uniforms.map.value = one.texture; quad.material.uniforms.k.value = 1 / n; renderer.render(quad, cam); renderer.autoClear = auto; });
      finish(sum.texture);
    }, dispose() { sum.dispose(); one.dispose(); quad.geometry.dispose(); quad.material.dispose(); } };
}

// The same shutter for WebGPURenderer and its WebGL 2 fallback: THREE from 'three/webgpu', TSL from 'three/tsl', after await renderer.init().
// The renderer must not advance by itself: a pass() draws once per animation frame, so every moment after the first would repeat the first one.
// It also sets the TSL node `time` to the moment, for materials and addons that use it. alpha: true keeps the transparency of the drawing.
export function createShutterGPU(THREE, TSL, renderer, w, h, { alpha = false } = {}) {
  const make = (depthBuffer) => new THREE.RenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer, generateMipmaps: false }), one = make(true), sum = make(false), k = TSL.uniform(1), add = new THREE.NodeMaterial(), map = TSL.texture(one.texture), c = new THREE.Color(); let now = 0; renderer.frameAutoUpdate = false; TSL.time.onRenderUpdate(() => now);
  add.fragmentNode = alpha ? map.mul(k) : TSL.vec4(map.rgb.mul(k), 1); Object.assign(add, { transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: alpha ? THREE.OneFactor : THREE.ZeroFactor, depthTest: false, depthWrite: false, toneMapped: false }); const quad = new THREE.QuadMesh(add);
  return { sum, texture: sum.texture, resize(a, b) { one.setSize(a, b); sum.setSize(a, b); },
    frame(times, draw, finish) { const n = times.length, auto = renderer.autoClear; k.value = 1 / n; times.forEach((t, i) => { now = t; renderer.updateFrame(1 / (60 * n)); draw(t, i, n, one); renderer.setRenderTarget(sum); if (i === 0) { const a = renderer.getClearAlpha(); renderer.getClearColor(c); renderer.setClearColor(0, 0); renderer.clear(true, false, false); renderer.setClearColor(c, a); } renderer.autoClear = false; quad.render(renderer); renderer.autoClear = auto; }); renderer.setRenderTarget(null); finish(sum.texture); },
    dispose() { one.dispose(); sum.dispose(); add.dispose(); } };
}

// Moments needed so that the blur of a moving edge shows no steps. px: speed of the fastest thing you look at, in pixels per frame.
export const moments = (px, shutter = 0.5) => (px < 1 ? 4 : Math.min(64, Math.max(8, Math.ceil(2.1 * Math.sqrt(px * shutter * 2))))); // steps under 12 levels of 255; twice as many for a lamp brighter than white
// Speed on screen of a world point, in pixels per frame. pose(t) puts the scene and the camera at t.
export function speedOnScreen(THREE, camera, pose, point, t, { fps = 30, w = 1920, h = 1080 } = {}) { const p = [0, 1].map((k) => { pose(t + k / fps); camera.updateMatrixWorld(); const v = (typeof point === 'function' ? point() : point).clone().project(camera); return [(v.x * w) / 2, (v.y * h) / 2]; }); return Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]); }
