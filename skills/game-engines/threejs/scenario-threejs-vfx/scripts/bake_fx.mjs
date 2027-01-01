#!/usr/bin/env node
// Bakes a flipbook of fire, smoke or dust from a small 3D fluid simulation. No dependency, no browser, no license to clear.
//   node bake_fx.mjs explosion|flame|smoke|dust --out assets/explosion [--grid 80] [--frames 64] [--px 160] [--seed 1]
// Writes NAME.png (sheet, 3 channels) and NAME.json (frames, columns, channels, checks). It never overwrites: a taken name gets -2, -3...
// Channels, all linear data (NoColorSpace): R opacity, G light received from above (0 shade, 1 lit), B heat (0 cold, 1 white hot).
// flame loops. explosion, smoke and dust end empty. dust and flame stand on the bottom edge of the frame.
import { deflateSync } from 'node:zlib'; import { writeFileSync, existsSync, mkdirSync } from 'node:fs'; import path from 'node:path';

const KIND = process.argv[2], opt = { out: `./${KIND}`, grid: 80, frames: 64, px: 160, seed: 1 };
const known = ['explosion', 'flame', 'smoke', 'dust'];
if (!known.includes(KIND)) { console.error(`usage: node bake_fx.mjs ${known.join('|')} --out FILE [--grid 80] [--frames 64] [--px 160] [--seed 1]`); process.exit(1); }
for (let i = 3; i < process.argv.length; i += 2) { const k = process.argv[i].replace(/^--/, ''); if (!(k in opt)) { console.error('unknown option --' + k); process.exit(1); } opt[k] = k === 'out' ? process.argv[i + 1] : +process.argv[i + 1]; }

let s = opt.seed * 7919 + 17; const rnd = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const between = (a, b) => a + (b - a) * rnd(), clamp = (v, a, b) => v < a ? a : v > b ? b : v, smooth = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };

// Per effect: tall = height over width; every rate is per frame, lengths are shares of the grid width
const P = {
  explosion: { tall: 1, floor: false, steps: 4, buoy: .0030, drag: .125, swirl: .42, turb: .0026, cool: [.013, .030], fade: .003, thick: 40, shade: .8, glow: 1, grow: [.46, 9] },
  smoke:     { tall: 1, floor: false, steps: 3, buoy: .0020, drag: .070, swirl: .42, turb: .0036, cool: [.02, 0], fade: .004, thick: 24, shade: 1.5, glow: 0, grow: [.14, 12] },
  dust:      { tall: .5, floor: true, steps: 3, buoy: .0004, drag: .080, swirl: .34, turb: .0042, cool: [.05, 0], fade: .008, thick: 20, shade: 1.3, glow: 0, grow: [.20, 9] },
  flame:     { tall: 1.5, floor: true, steps: 3, buoy: .019, drag: .02, swirl: .46, turb: .0060, cool: [.0165, .0135], fade: .03, thick: 22, shade: .5, glow: 1, grow: [0, 1] },
}[KIND];
const NX = opt.grid, NY = Math.round(opt.grid * P.tall), NZ = KIND === 'flame' ? Math.round(NX * .7) : NX, N = NX * NY * NZ, SX = 1, SY = NX, SZ = NX * NY;
const F = () => new Float32Array(N); let u = F(), v = F(), w = F(), d = F(), T = F(), u2 = F(), v2 = F(), w2 = F(), d2 = F(), T2 = F(); const p = F(), div = F(), cx = F(), cy = F(), cz = F(), cm = F(), a1 = F(), a2 = F();
const DT = 1 / P.steps;

// Backward trace, shared weights for several fields; order 2 keeps the edges of density and heat sharp
function advect(out, src, dt, order2) {
  const n = src.length; for (let z = 0; z < NZ; z++) for (let y = 0; y < NY; y++) for (let x = 0, i = z * SZ + y * SY; x < NX; x++, i++) {
    let X = clamp(x - dt * u[i], 0, NX - 1.001), Y = clamp(y - dt * v[i], 0, NY - 1.001), Z = clamp(z - dt * w[i], 0, NZ - 1.001); const xi = X | 0, yi = Y | 0, zi = Z | 0; X -= xi; Y -= yi; Z -= zi;
    const k = zi * SZ + yi * SY + xi, X1 = 1 - X, Y1 = 1 - Y, Z1 = 1 - Z;
    for (let f = 0; f < n; f++) { const s = src[f], q = s[k], r = s[k + 1], t = s[k + SY], o = s[k + SY + 1], a = s[k + SZ], b = s[k + SZ + 1], c = s[k + SZ + SY], e = s[k + SZ + SY + 1];
      out[f][i] = Z1 * (Y1 * (X1 * q + X * r) + Y * (X1 * t + X * o)) + Z * (Y1 * (X1 * a + X * b) + Y * (X1 * c + X * e));
      if (order2) { order2[f * 2][i] = Math.min(q, r, t, o, a, b, c, e); order2[f * 2 + 1][i] = Math.max(q, r, t, o, a, b, c, e); } } } }
const lo = [F(), F()], hi = [F(), F()];
function advectSharp() { advect([a1, a2], [d, T], DT, [lo[0], hi[0], lo[1], hi[1]]); const b1 = d2, b2 = T2; advect([b1, b2], [a1, a2], -DT); for (let i = 0; i < N; i++) { b1[i] = clamp(a1[i] + .5 * (d[i] - b1[i]), lo[0][i], hi[0][i]); b2[i] = clamp(a2[i] + .5 * (T[i] - b2[i]), lo[1][i], hi[1][i]); } [d, d2] = [d2, d]; [T, T2] = [T2, T]; }

// Slowly turning noise force: breaks the symmetry of the blobs
const waves = Array.from({ length: 10 }, () => { const k = between(6, 26) / NX, a = between(0, 6.28), b = Math.acos(between(-1, 1)), dir = [Math.sin(b) * Math.cos(a), Math.cos(b), Math.sin(b) * Math.sin(a)], e = between(0, 6.28), q = [Math.cos(e), Math.sin(e), between(-1, 1)], c = dir[0] * q[0] + dir[1] * q[1] + dir[2] * q[2]; return { k: dir.map((x) => x * k), a: q.map((x, i) => (x - c * dir[i])), w: between(-.25, .25), o: between(0, 6.28) }; });
function forces(t, expand) {
  const B = P.buoy * NX * DT, keep = Math.exp(-P.drag * DT), eps = P.swirl * DT;
  for (let z = 1; z < NZ - 1; z++) for (let y = 1; y < NY - 1; y++) for (let x = 1, i = z * SZ + y * SY + 1; x < NX - 1; x++, i++) { const a = (w[i + SY] - w[i - SY] - v[i + SZ] + v[i - SZ]) * .5, b = (u[i + SZ] - u[i - SZ] - w[i + 1] + w[i - 1]) * .5, c = (v[i + 1] - v[i - 1] - u[i + SY] + u[i - SY]) * .5; cx[i] = a; cy[i] = b; cz[i] = c; cm[i] = Math.sqrt(a * a + b * b + c * c); }
  const A = P.turb * NX * DT;
  for (let z = 2; z < NZ - 2; z++) for (let y = 2; y < NY - 2; y++) for (let x = 2, i = z * SZ + y * SY + 2; x < NX - 2; x++, i++) { const m = d[i] + T[i]; if (m < .003) { u[i] *= keep; v[i] *= keep; w[i] *= keep; continue; }
    let gx = cm[i + 1] - cm[i - 1], gy = cm[i + SY] - cm[i - SY], gz = cm[i + SZ] - cm[i - SZ]; const l = eps / (Math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-4); gx *= l; gy *= l; gz *= l;
    let fx = 0, fy = 0, fz = 0; for (const q of waves) { const h = Math.sin(q.k[0] * x + q.k[1] * y + q.k[2] * z + q.o + q.w * t); fx += q.a[0] * h; fy += q.a[1] * h; fz += q.a[2] * h; } const g = A * Math.min(1, m);
    u[i] = u[i] * keep + gy * cz[i] - gz * cy[i] + fx * g; v[i] = v[i] * keep + gz * cx[i] - gx * cz[i] + fy * g + B * T[i] + (KIND === 'smoke' ? B * .5 * d[i] : 0) - (KIND === 'dust' ? .0022 * NX * DT * d[i] : 0); w[i] = w[i] * keep + gx * cy[i] - gy * cx[i] + fz * g; }
  if (P.floor) for (let z = 0; z < NZ; z++) for (let x = 0; x < NX; x++) { const i = z * SZ + x; if (v[i] < 0) v[i] = 0; if (v[i + SY] < 0) v[i + SY] *= .3; }
  // pressure: the flow leaves no gap; hot gas in its first frames expands
  for (let z = 1; z < NZ - 1; z++) for (let y = P.floor ? 0 : 1; y < NY - 1; y++) for (let x = 1, i = z * SZ + y * SY + 1; x < NX - 1; x++, i++) div[i] = (u[i + 1] - u[i - 1] + (y ? v[i + SY] - v[i - SY] : v[i + SY] + v[i]) + w[i + SZ] - w[i - SZ]) * .5 - expand * Math.max(T[i], d[i]);
  p.fill(0); for (let k = 0; k < 26; k++) for (let c = 0; c < 2; c++) for (let z = 1; z < NZ - 1; z++) for (let y = P.floor ? 0 : 1; y < NY - 1; y++) { const r = z * SZ + y * SY, dn = y ? -SY : 0; for (let x = 1 + ((y + z + c) & 1), i = r + x; x < NX - 1; x += 2, i += 2) p[i] += 1.72 * ((p[i - 1] + p[i + 1] + p[i + dn] + p[i + SY] + p[i - SZ] + p[i + SZ] - div[i]) / 6 - p[i]); }
  for (let z = 1; z < NZ - 1; z++) for (let y = P.floor ? 0 : 1; y < NY - 1; y++) for (let x = 1, i = z * SZ + y * SY + 1; x < NX - 1; x++, i++) { u[i] -= .5 * (p[i + 1] - p[i - 1]); v[i] -= .5 * (p[i + SY] - (y ? p[i - SY] : p[i])); w[i] -= .5 * (p[i + SZ] - p[i - SZ]); }
}
const blob = (X, Y, Z, r, vel, dens, heat, soft = .45) => { for (let z = Math.max(1, Z - r | 0); z < Math.min(NZ - 1, Z + r + 1); z++) for (let y = Math.max(P.floor ? 0 : 1, Y - r | 0); y < Math.min(NY - 1, Y + r + 1); y++) for (let x = Math.max(1, X - r | 0); x < Math.min(NX - 1, X + r + 1); x++) { const q = Math.hypot(x - X, y - Y, z - Z) / r, k = 1 - smooth(1 - soft, 1, q); if (k <= 0) continue; const i = z * SZ + y * SY + x; d[i] = Math.max(d[i], dens * k); T[i] = Math.max(T[i], heat * k); u[i] += (vel[0] - u[i]) * k; v[i] += (vel[1] - v[i]) * k; w[i] += (vel[2] - w[i]) * k; } };
const onSphere = (i, n) => { const y = 1 - 2 * (i + .5) / n, a = i * 2.39996 + between(-.5, .5), r = Math.sqrt(1 - y * y); return [Math.cos(a) * r, y, Math.sin(a) * r]; };

function start() {
  const c = [NX / 2, NY / 2, NZ / 2];
  if (KIND === 'explosion') for (let i = 0; i < 70; i++) { const q = onSphere(i, 70), far = i % 7 === 0 ? 1.5 : 1, r = NX * between(.028, .070), sp = NX * between(.06, .17) * far, R = NX * between(.05, .095); blob(c[0] + q[0] * R, NY * .46 + q[1] * R, c[2] + q[2] * R, r / Math.sqrt(far), q.map((x) => x * sp), 1, between(.55, 1.25), .3); }
  if (KIND === 'smoke') for (let i = 0; i < 26; i++) { const q = onSphere(i, 26), r = NX * between(.05, .10), sp = NX * between(.020, .058); blob(c[0] + q[0] * NX * .09, NY * .40 + q[1] * NX * .08, c[2] + q[2] * NX * .09, r, [q[0] * sp, q[1] * sp + NX * .006, q[2] * sp], between(.7, 1), .6); }
  if (KIND === 'dust') for (let i = 0; i < 34; i++) { const a = i / 34 * 6.283 + between(-.12, .12), r = NX * between(.028, .055), sp = NX * between(.050, .125), up = i % 3 ? between(0, .12) : between(.15, .42); blob(c[0] + Math.cos(a) * NX * .12, r * .6, c[2] + Math.sin(a) * NX * .12, r, [Math.cos(a) * sp, sp * up, Math.sin(a) * sp], between(.6, 1), .2); }
}
// Eleven small burners of uneven strength; the picture starts above them, so they never show as a row of balls
function burner(t) { for (let i = 0; i < 11; i++) { const a = i * 2.4 + .3 * Math.sin(t * .07 + i), q = NX * .185 * Math.sqrt(i / 11), f = .62 + .38 * Math.sin(t * (.31 + i * .043) + i * 2.1) * Math.sin(t * .17 + i * 1.3), k = 1 - .45 * i / 11; blob(NX / 2 + Math.cos(a) * q, NX * .04, NZ / 2 + Math.sin(a) * q, NX * .058 * (.75 + .45 * f), [Math.cos(a) * NX * -.004, NX * .026 * f * k, Math.sin(a) * NX * -.004], .5, (.62 + .5 * f) * k ** .5, .7); } }

// Light sweeps down through the volume, leaning toward the camera and to one side, so the visible side has form
const L = F(); function light() { const sx = .35, sz = .55, k = P.thick / NX * P.shade; for (let z = 0; z < NZ; z++) for (let x = 0; x < NX; x++) L[(NY - 1) * SY + z * SZ + x] = 1; for (let y = NY - 2; y >= 0; y--) for (let z = 0; z < NZ; z++) for (let x = 0; x < NX; x++) { const X = Math.min(NX - 1.001, x + sx), Z = Math.min(NZ - 1.001, z + sz), xi = X | 0, zi = Z | 0, a = X - xi, b = Z - zi, j = (y + 1) * SY + zi * SZ + xi, g = (A) => (A[j] * (1 - a) + A[j + 1] * a) * (1 - b) + (A[j + SZ] * (1 - a) + A[j + SZ + 1] * a) * b; L[y * SY + z * SZ + x] = g(L) * Math.exp(-(g(d) + (P.glow ? g(T) * .3 : 0)) * k); } }
const W = opt.px, H = Math.round(opt.px * P.tall), shots = [];
function shoot() {
  light(); const o = new Float32Array(W * H * 3), sx = (NX - 1.01) / (W - 1), foot = KIND === 'flame' ? NX * .085 : 0, sy = (NY - 1.01 - foot) / (H - 1), k = P.thick / NX;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const X = i * sx, Y = foot + (H - 1 - j) * sy, xi = X | 0, yi = Y | 0, a = X - xi, b = Y - yi, g = (A, q) => (A[q] * (1 - a) + A[q + 1] * a) * (1 - b) + (A[q + SY] * (1 - a) + A[q + SY + 1] * a) * b; let tr = 1, li = 0, he = 0;
    for (let z = NZ - 1; z >= 0 && tr > .01; z--) { const q = z * SZ + yi * SY + xi, D = g(d, q), h = P.glow ? g(T, q) : 0, body = KIND === 'flame' ? smooth(.10, .55, h) * .9 : D; if (body < .002) continue; const t = Math.exp(-body * k); const e = tr * (1 - t); li += e * g(L, q); he += e * h; tr *= t; }
    const c = 1 - tr, n = (j * W + i) * 3; o[n] = c; o[n + 1] = c > .004 ? li / c : -1; o[n + 2] = c > .004 ? he / c : -1; }
  // color channels run past the silhouette, so filtering never pulls black into the edge
  for (let pass = 0; pass < 6; pass++) { const src = o.slice(); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const n = (j * W + i) * 3; if (src[n + 1] >= 0) continue; let a = 0, b = 0, c = 0; for (const [q, r] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { const x = i + q, y = j + r; if (x < 0 || y < 0 || x >= W || y >= H) continue; const m = (y * W + x) * 3; if (src[m + 1] < 0) continue; a += src[m + 1]; b += src[m + 2]; c++; } if (c) { o[n + 1] = a / c; o[n + 2] = b / c; } } }
  return o;
}
function step(t, frame) {
  for (let k = 0; k < P.steps; k++) { const now = t + k * DT; if (KIND === 'flame') burner(now); advect([u2, v2, w2], [u, v, w], DT); [u, u2] = [u2, u]; [v, v2] = [v2, v]; [w, w2] = [w2, w]; advectSharp(); forces(now, Math.max(0, P.grow[0] * (1 - frame / P.grow[1])));
    const f = P.fade * DT; for (let i = 0; i < N; i++) { const h = T[i]; if (h > 0) T[i] = Math.max(0, h - DT * (P.cool[0] * (KIND === 'explosion' ? 2.2 - 1.4 * Math.min(1, d[i]) : 1) + P.cool[1] * h * h)); if (d[i] > 0) d[i] = Math.max(0, d[i] - f * (.25 + d[i])); }
    // open sides: matter that reaches the border is taken away before it can be cut by the frame
    for (let z = 0; z < NZ; z++) for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) { const m = Math.min(x, NX - 1 - x, z, NZ - 1 - z, NY - 1 - y, P.floor ? 99 : y); if (m < 6) { const i = z * SZ + y * SY + x, q = m / 6; d[i] *= .55 + .45 * q; T[i] *= .55 + .45 * q; } } }
}
const t0 = Date.now(), n = opt.frames;
if (KIND === 'flame') { const warm = 40, over = Math.round(n / 3); for (let i = 0; i < warm + n + over; i++) { step(i, i); if (i >= warm) shots.push(shoot()); }
  for (let i = 0; i < over; i++) { const a = shots[i], b = shots[n + i], q = smooth(0, 1, (i + .5) / over); for (let k = 0; k < a.length; k++) a[k] = b[k] * (1 - q) + a[k] * q; } shots.length = n; }
else { start(); for (let i = 0; i < n; i++) { shots.push(shoot()); step(i, i); } // last quarter: thin parts go first, then the core, so the sheet ends empty without a gray fade
  for (let i = 0; i < n; i++) { const q = smooth(.62, 1, i / (n - 1)); if (q > 0) for (let k = 0; k < shots[i].length; k += 3) shots[i][k] = clamp((shots[i][k] - q) / Math.max(.05, 1 - q), 0, 1) * (1 - q * q); } }

const cols = Math.ceil(Math.sqrt(n * H / W)), rows = Math.ceil(n / cols), SW = cols * W, SH = rows * H, raw = Buffer.alloc((SW * 3 + 1) * SH), check = { touchesBorder: 0, emptyLast: 0, largest: 0, peakFrame: 0 };
shots.forEach((o, f) => { const X = (f % cols) * W, Y = (f / cols | 0) * H; let cover = 0, edge = 0; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const q = (j * W + i) * 3, r = (Y + j) * (SW * 3 + 1) + 1 + (X + i) * 3; raw[r] = 255 * clamp(o[q], 0, 1); raw[r + 1] = 255 * clamp(o[q + 1], 0, 1); raw[r + 2] = 255 * clamp(o[q + 2], 0, 1); if (o[q] > .1) cover++; if (o[q] > .04 && (i < 1 || i > W - 2 || j < 1 || (!P.floor && j > H - 2))) edge++; } cover /= W * H; if (edge > 2) check.touchesBorder++; if (cover > check.largest) { check.largest = +cover.toFixed(3); check.peakFrame = f; } if (f === n - 1) check.emptyLast = KIND === 'flame' ? null : cover === 0; });
for (let y = SH - 1; y >= 0; y--) { const r = y * (SW * 3 + 1); raw[r] = 1; for (let x = SW * 3; x > 3; x--) raw[r + x] = (raw[r + x] - raw[r + x - 3]) & 255; } // PNG filter "sub"
const crcT = Array.from({ length: 256 }, (_, i) => { for (let k = 0; k < 8; k++) i = i & 1 ? 0xedb88320 ^ (i >>> 1) : i >>> 1; return i >>> 0; }), crc = (b) => { let c = ~0; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0; }, chunk = (t, b) => { const o = Buffer.alloc(12 + b.length); o.writeUInt32BE(b.length); o.write(t, 4); b.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + b.length)), 8 + b.length); return o; };
const head = Buffer.alloc(13); head.writeUInt32BE(SW); head.writeUInt32BE(SH, 4); head[8] = 8; head[9] = 2;
let out = opt.out.replace(/\.png$/, ''); for (let i = 2; existsSync(out + '.png') || existsSync(out + '.json'); i++) out = opt.out.replace(/\.png$/, '') + '-' + i; mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
const png = Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
const meta = { kind: KIND, frames: n, cols, rows, frame: [W, H], sheet: [SW, SH], loop: KIND === 'flame', stands: P.floor ? 'bottom edge' : 'center', channels: { r: 'opacity', g: 'light from above', b: 'heat' }, seed: opt.seed, grid: [NX, NY, NZ], check, kB: Math.round(png.length / 1024), seconds: +((Date.now() - t0) / 1000).toFixed(1) };
writeFileSync(out + '.png', png, { flag: 'wx' }); writeFileSync(out + '.json', JSON.stringify(meta, null, 1), { flag: 'wx' }); console.log(JSON.stringify({ file: out + '.png', ...meta }));
