// building.js: from a plan in meters to walls, openings, frames, stairs and trims, then a check of every room against the plan.
// Plan points are [x, y] on the page, y up the page. World: x, height, -y. One unit is one meter. Outline: counter-clockwise on the page, on the INNER face of the walls.
import * as THREE from 'three';
import { Build, rect, plate, block, ccw, area, at, join, placed, turned, faces } from './forms.js';
const { Vector3, Matrix4 } = THREE, R5 = (v) => +v.toFixed(5), uniq = (a) => [...new Set(a.map(R5))].sort((x, y) => x - y);

// Scale from one length you know (a door leaf is 2.04 m high, a brick course 75 mm, a stair riser 0.17 m): multiply every plan coordinate by this
export const scaleOf = (known, a, b) => known / Math.hypot(b[0] - a[0], b[1] - a[1]);

// ---------------------------------------------------------------- walls
// opening: { x: center along the wall, w, y: sill, h: total height, arch: rise of the arch or 0 }
export function openingLoop(o, seg = 20) {
  seg = 2 * Math.max(2, Math.ceil(seg / 2)); // even: wall() needs a point at the top of the arch
  const a = o.x - o.w / 2, b = o.x + o.w / 2, top = o.y + o.h; if (!o.arch) return [[a, o.y], [b, o.y], [b, top], [a, top]];
  const s = o.w / 2, r = (s * s + o.arch * o.arch) / (2 * o.arch), h = Math.asin(Math.min(1, s / r)), p = [[a, o.y], [b, o.y]]; for (let i = 0; i <= seg; i++) { const t = h - (2 * h * i) / seg; p.push([o.x + Math.sin(t) * r, top - r + Math.cos(t) * r]); } return p;
}
// One wall: x along it, y up, outer face at z = +t / 2. Both faces are a grid cut at every opening edge, so vertices are shared: no crack, no sliver, UVs in meters.
// ends: [outer start, outer end, inner start, inner end]. They make the mitre at a corner. An opening at y = 0 is a door.
// top: [[x, y], ...] from the start of the wall to its end, in place of the flat top at H: a gable is [[0, 2.4], [L / 2, 4.1], [L, 2.4]], a lean-to [[0, 2.2], [L, 3.4]]. Flat beyond its two ends.
export function wall(L, H, t, openings = [], { ends = [0, L, 0, L], seg = 20, cell = 0, caps = [true, true], top = null } = {}) {
  if (top && (top.length < 2 || top.some((p, i) => i && !(p[0] > top[i - 1][0])))) throw new Error('top of a wall: two points or more, [ x, y ], with x growing');
  const topAt = (x) => { if (!top) return H; let i = 1; while (i < top.length - 1 && x > top[i][0]) i++; const [a, b] = [top[i - 1], top[i]], k = Math.min(1, Math.max(0, (x - a[0]) / (b[0] - a[0]))); return a[1] + (b[1] - a[1]) * k; }; if (top) H = Math.max(...top.map((p) => p[1]));
  for (const o of openings) if (o.x - o.w / 2 < Math.max(ends[0], ends[2]) || o.x + o.w / 2 > Math.min(ends[1], ends[3]) || o.y + o.h > Math.min(topAt(o.x - o.w / 2), topAt(o.x + o.w / 2)) + 1e-9) throw new Error(`opening at ${o.x} leaves its wall (length ${L.toFixed(3)}, height ${H})`);
  const g = new Build(), Y = [0, H, ...(top ? [topAt(0), topAt(L)] : [])], cut = top ? top.map((p) => p[0]).filter((x) => x > Math.max(ends[0], ends[2]) && x < Math.min(ends[1], ends[3])) : []; for (const o of openings) { Y.push(o.y, o.y + o.h); if (o.arch) { Y.push(o.y + o.h - o.arch); cut.push(o.x); } cut.push(o.x - o.w / 2, o.x + o.w / 2); }
  const grid = (list) => { let a = uniq(list); if (cell > 0) a = a.flatMap((v, i) => { if (i === a.length - 1) return [v]; const n = Math.max(1, Math.ceil((a[i + 1] - v) / cell)); return Array.from({ length: n }, (_, k) => R5(v + ((a[i + 1] - v) * k) / n)); }); return a; }; // cell: extra rows for vertex light or dirt
  const ys = grid(Y), lo = Math.max(ends[0], ends[2]), hi = Math.min(ends[1], ends[3]), core = grid([lo, hi, ...cut]);
  for (const s of [1, -1]) {
    const xs = uniq([s > 0 ? ends[0] : ends[2], ...core, s > 0 ? ends[1] : ends[3]]), id = new Map(), z = (s * t) / 2, at2 = (x, y) => { const k = `${R5(x)},${R5(y)}`; let i = id.get(k); if (i === undefined) id.set(k, (i = g.v(x, y, z, 0, 0, s, s > 0 ? x : -x, y))); return i; }, T = (a, b, c) => (s > 0 ? g.tri(a, b, c) : g.tri(a, c, b));
    for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < ys.length - 1; j++) {
      const mx = (xs[i] + xs[i + 1]) / 2, my = (ys[j] + ys[j + 1]) / 2; if (openings.some((o) => Math.abs(mx - o.x) < o.w / 2 && my > o.y && my < o.y + o.h)) continue;
      if (top && ys[j + 1] > Math.min(topAt(xs[i]), topAt(xs[i + 1])) + 1e-6) { // the cell meets the slope: keep what lies under it. Its neighbors compute the same points, so no crack
        const q = [[xs[i], ys[j]], [xs[i + 1], ys[j]], [xs[i + 1], ys[j + 1]], [xs[i], ys[j + 1]]], over = q.map((p) => p[1] - topAt(p[0])), keep = []; for (let k = 0; k < 4; k++) { const m = (k + 1) % 4, u = over[k], v = over[m]; if (u <= 1e-6) keep.push(q[k]); if ((u > 1e-6 && v < -1e-6) || (u < -1e-6 && v > 1e-6)) { const w = u / (u - v); keep.push([q[k][0] + (q[m][0] - q[k][0]) * w, q[k][1] + (q[m][1] - q[k][1]) * w]); } }
        const id = keep.map((p) => at2(...p)).filter((v, k, l) => v !== l[(k + 1) % l.length]); for (let k = 1; k < id.length - 1; k++) T(id[0], id[k], id[k + 1]); continue;
      }
      const [a, b, c, d] = [at2(xs[i], ys[j]), at2(xs[i + 1], ys[j]), at2(xs[i + 1], ys[j + 1]), at2(xs[i], ys[j + 1])]; T(a, b, c); T(a, c, d);
    }
    for (const o of openings) if (o.arch) { // the two corners above an arch: fans that use every grid vertex on their straight sides
      const arc = openingLoop(o, seg).slice(2), n = arc.length, half = (n - 1) / 2, q = arc.map((p) => g.v(p[0], p[1], z, 0, 0, s, s > 0 ? p[0] : -p[0], p[1])), yT = o.y + o.h, a = o.x - o.w / 2, b = o.x + o.w / 2, side = ys.filter((y) => y > yT - o.arch - 1e-6 && y < yT + 1e-6), run = (u, v) => xs.filter((x) => x > u - 1e-6 && x < v + 1e-6);
      const R = at2(b, yT), M = at2(a, yT); for (let i = 1; i < half - 1; i++) T(R, q[i + 1], q[i]); for (let i = half + 1; i < n - 2; i++) T(M, q[i + 1], q[i]);
      for (let i = 0; i < side.length - 1; i++) { T(at2(b, side[i]), at2(b, side[i + 1]), q[1]); T(at2(a, side[i + 1]), at2(a, side[i]), q[n - 2]); }
      const r = run(o.x, b).reverse(), l = run(a, o.x).reverse(); for (let i = 0; i < r.length - 1; i++) T(at2(r[i], yT), at2(r[i + 1], yT), q[half - 1]); for (let i = 0; i < l.length - 1; i++) T(at2(l[i], yT), at2(l[i + 1], yT), q[half + 1]);
    }
  }
  for (const o of openings) { // reveals. A door has no reveal at its foot
    const loop = openingLoop(o, seg), n = loop.length, r = o.arch ? ((o.w / 2) ** 2 + o.arch ** 2) / (2 * o.arch) : 0; let s = 0;
    for (let i = o.y < 1e-6 ? 1 : 0; i < n; i++) {
      const p = loop[i], q = loop[(i + 1) % n], bend = r && i >= 2 && i < n - 1, line = [p]; if (!bend) { const k = Math.abs(p[0] - q[0]) < 1e-9 ? 1 : 0, list = (k ? ys : core).filter((v) => v > Math.min(p[k], q[k]) + 1e-6 && v < Math.max(p[k], q[k]) - 1e-6); if (q[k] < p[k]) list.reverse(); for (const v of list) line.push(k ? [p[0], v] : [v, p[1]]); } line.push(q);
      for (let j = 0; j < line.length - 1; j++) { const A = line[j], B = line[j + 1], dx = B[0] - A[0], dy = B[1] - A[1], l = Math.hypot(dx, dy); if (l < 1e-7) continue; const N = (v) => (bend ? [(o.x - v[0]) / r, (o.y + o.h - r - v[1]) / r] : [-dy / l, dx / l]), a = N(A), b = N(B); g.quad(g.v(...A, t / 2, a[0], a[1], 0, 0, s, 1), g.v(...B, t / 2, b[0], b[1], 0, 0, s + l, 1), g.v(...B, -t / 2, b[0], b[1], 0, t, s + l, 1), g.v(...A, -t / 2, a[0], a[1], 0, t, s, 1)); s += l; }
    }
  }
  for (const [y, n] of [[H, 1], [0, -1]]) { // top and foot
    const climb = n > 0 && top ? core.slice(1).flatMap((b, i) => { const a = core[i], u = topAt(a), v = topAt(b); return Math.abs(u - v) < 1e-6 ? [] : ys.filter((q) => q > Math.min(u, v) + 1e-6 && q < Math.max(u, v) - 1e-6).map((q) => a + ((b - a) * (q - u)) / (v - u)); }) : [], line = (climb.length ? uniq([...core, ...climb]) : core).map((x) => [x, x]); /* the slope is cut where it crosses a row of the faces */ line[0] = [ends[0], ends[2]]; line[line.length - 1] = [ends[1], ends[3]]; if (R5(ends[0]) !== R5(ends[2])) line.splice(1, 0, [lo, lo]); if (R5(ends[1]) !== R5(ends[3])) line.splice(-1, 0, [hi, hi]);
    for (let i = 0; i < line.length - 1; i++) { const m = (line[i][0] + line[i + 1][0]) / 2; if (n < 0 && openings.some((q) => q.y < 1e-6 && Math.abs(m - q.x) < q.w / 2)) continue; if (Math.abs(line[i][0] - line[i + 1][0]) + Math.abs(line[i][1] - line[i + 1][1]) < 1e-7) continue; const up = n > 0 && top ? (topAt(line[i + 1][0]) - topAt(line[i][0])) / Math.max(1e-9, line[i + 1][0] - line[i][0]) : 0, nl = Math.hypot(1, up), v = [[line[i][0], t / 2], [line[i + 1][0], t / 2], [line[i + 1][1], -t / 2], [line[i][1], -t / 2]].map((c) => g.v(c[0], n > 0 && top ? topAt(c[0]) : y, c[1], -up / nl, n / nl, 0, c[0], c[1])); if (n > 0) g.quad(...v); else g.quad(v[3], v[2], v[1], v[0]); } }
  for (const [e, i, k, n] of [[0, 0, 2, -1], [1, 1, 3, 1]]) if (caps[e]) for (let j = 0; j < ys.length - 1; j++) { if (ys[j + 1] > topAt(ends[i]) + 1e-6) break; const nl = Math.hypot(t, ends[i] - ends[k]), nx = (n * t) / nl, nz = ((ends[k] - ends[i]) * n) / nl, v = [[ends[i], ys[j], t / 2], [ends[k], ys[j], -t / 2], [ends[k], ys[j + 1], -t / 2], [ends[i], ys[j + 1], t / 2]].map((c) => g.v(...c, nx, 0, nz, c[2], c[1])); if (n > 0) g.quad(...v); else g.quad(v[3], v[2], v[1], v[0]); }
  const out = g.geometry(); out.userData.wall = { t, openings: openings.map((o) => ({ ...o })) }; return out; // checkRooms reads it, to tell a doorway from a wall that is not there
}

// Walls of a building. outline: inner faces, counter-clockwise. partitions: [{ name, from, to, t }] on their center line, they stop on the faces they meet.
// openings: { name of wall: [...] }, x measured from the start of the wall. Returns [{ name, geometry, matrix, length }] and a frame to hang things on: local x along, y up, z = 0 on the inner face, +z into the room.
// tops: { name of wall: [[x, y], ...] } for gables and lean-tos, see wall().
export function walls({ outline, height, t = 0.25, partitions = [], openings = {}, names = [], tops = {} }, o = {}) {
  if (area(outline) < 0 && (names.length || Object.keys(openings).length || Object.keys(tops).length)) throw new Error('walls: this outline runs clockwise, so names and openings would land on other walls. List it counter-clockwise on the page, y up. If you did, y still points down as in a scan: use ( bottom - y ), or the house comes out mirrored');
  const P = ccw(outline), n = P.length, out = [], dir = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, l]; }, M = (p, d, off) => new Matrix4().makeBasis(new Vector3(d[0], 0, -d[1]), new Vector3(0, 1, 0), new Vector3(d[1], 0, d[0])).setPosition(p[0] + d[1] * off, 0, -(p[1] - d[0] * off));
  const known = new Set([...P.map((_, i) => names[i] || `wall ${i + 1}`), ...partitions.map((p) => p.name)]); for (const k of [...Object.keys(openings), ...Object.keys(tops)]) if (!known.has(k)) throw new Error(`openings or a top given for "${k}", which is no wall: ${[...known].join(', ')}`);
  for (let i = 0; i < n; i++) {
    const a = P[(i - 1 + n) % n], p = P[i], q = P[(i + 1) % n], b = P[(i + 2) % n], d0 = dir(a, p), d = dir(p, q), d1 = dir(q, b), half = (u, v) => Math.tan(Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]) / 2) * t, name = names[i] || `wall ${i + 1}`; // outer face is longer by t tan( half turn ) at each corner
    out.push({ name, geometry: wall(d[2], height, t, openings[name] || [], { ...o, top: tops[name], ends: [-half(d0, d), d[2] + half(d, d1), 0, d[2]] }), matrix: M(p, d, t / 2), inner: M(p, d, 0).multiply(new Matrix4().makeRotationY(Math.PI)), length: d[2], t, dir: d, from: p, openings: openings[name] || [] });
  }
  for (const w of partitions) { const d = dir(w.from, w.to); out.push({ name: w.name, geometry: wall(d[2], w.height || height, w.t || t, openings[w.name] || [], { ...o, top: tops[w.name] }), matrix: M(w.from, d, 0), inner: M(w.from, d, -(w.t || t) / 2).multiply(new Matrix4().makeRotationY(Math.PI)), length: d[2], t: w.t || t, dir: d, from: w.from, openings: openings[w.name] || [], partition: true }); }
  return out;
}
// Matrix for something set in an opening or on a wall: x along the wall from its start, y up, z out of the inner face into the room (z = -t is the outer face)
export const onWall = (w, x, y, z = 0) => new Matrix4().copy(w.matrix).multiply(at(x, y, -w.t / 2 - z, 0, 180));

// Floor, ceiling, landing. Its top is at `top`. slope: [along x, along y] of the plan, rise per meter: a ceiling under a roof. `top` is then the height above the origin of the plan, t is measured upright
export const slab = (poly, t, { holes = [], top = 0, bevel = 0, slope = null } = {}) => { const g = placed(plate(poly, { holes, depth: t, bevel }), at(0, top - t, 0, -90)); return slope ? g.applyMatrix4(new Matrix4().set(1, 0, 0, 0, slope[0], 1, -slope[1], 0, 0, 0, 1, 0, 0, 0, 0, 1)) : g; };

// ---------------------------------------------------------------- profile along a broken line, mitred at every corner: skirting, cornice, casing, handrail
// profile: [[out, up], ...] counter-clockwise, `out` away from the wall. points: [[x, y, z], ...]. up: the side `up` points to.
export function trim(profile, points, { up = [0, 1, 0], closed = false } = {}) {
  const P = points.map((p) => new Vector3(...p)), U = new Vector3(...up), n = P.length, g = new Build(), Q = ccw(profile), m = closed ? n : n - 1; let run = 0;
  const seg = Array.from({ length: m }, (_, i) => { const d = P[(i + 1) % n].clone().sub(P[i]), l = d.length(); d.normalize(); const u = U.clone().addScaledVector(d, -U.dot(d)).normalize(); return { d, l, u, o: new Vector3().crossVectors(d, u) }; });
  const cutAt = (i, k) => { const a = seg[(i - 1 + m) % m], b = seg[i % m]; if (!closed && (k === 0 || k === m)) return null; const N = a.d.clone().add(b.d).normalize(); return N; };
  for (let i = 0; i < m; i++) {
    const s = seg[i], A = P[i], B = P[(i + 1) % n], n0 = cutAt(i, i), n1 = cutAt(i + 1, i + 1), slide = (base, q, N) => { const v = base.clone().addScaledVector(s.o, q[0]).addScaledVector(s.u, q[1]); if (N) v.addScaledVector(s.d, -v.clone().sub(base).dot(N) / s.d.dot(N)); return v; };
    for (let k = 0; k < Q.length; k++) { const a = Q[k], b = Q[(k + 1) % Q.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), N = s.o.clone().multiplyScalar((b[1] - a[1]) / l).addScaledVector(s.u, -(b[0] - a[0]) / l), V = [slide(A, a, n0), slide(A, b, n0), slide(B, b, n1), slide(B, a, n1)].map((v, j) => g.v(v.x, v.y, v.z, N.x, N.y, N.z, run + (j < 2 ? 0 : s.l), j === 1 || j === 2 ? l : 0, 0)); g.quad(V[3], V[2], V[1], V[0]); }
    if (!closed) for (const [e, base, sg] of [[0, A, -1], [m - 1, B, 1]]) if (i === e) { const I = Q.map((q) => { const v = slide(base, q, null); return g.v(v.x, v.y, v.z, s.d.x * sg, s.d.y * sg, s.d.z * sg, q[0], q[1], 0); }); for (const f of faces(Q)) { if (sg < 0) g.tri(I[f[0]], I[f[1]], I[f[2]]); else g.tri(I[f[2]], I[f[1]], I[f[0]]); } }
    run += s.l;
  } return g.geometry();
}
export const PROFILES = { // [out from the wall, up], meters
  skirting: [[0, 0], [0.018, 0], [0.018, 0.085], [0.013, 0.094], [0.007, 0.1], [0, 0.1]], cornice: [[0, 0], [0.012, 0], [0.018, 0.012], [0.05, 0.05], [0.055, 0.062], [0.055, 0.075], [0, 0.075]], casing: [[0, 0], [0.02, 0], [0.022, 0.012], [0.016, 0.03], [0.016, 0.06], [0.01, 0.07], [0, 0.07]], rail: [[-0.022, -0.02], [0.022, -0.02], [0.026, 0.004], [0.016, 0.022], [-0.016, 0.022], [-0.026, 0.004]],
};
// Skirting along one wall, in the frame of onWall( w, 0, 0 ), broken at every door
export function skirting(w, profile = PROFILES.skirting, { casing = 0.07 } = {}) { const D = w.openings.filter((o) => o.y < 1e-6).sort((a, b) => a.x - b.x), out = []; let x = 0; for (const o of [...D, { x: w.length, w: -2 * casing }]) { const e = o.x - o.w / 2 - casing; if (e - x > 0.02) out.push(trim(profile, [[-e, 0, 0], [-x, 0, 0]])); x = o.x + o.w / 2 + casing; } return out.length ? join(...out) : null; }

// ---------------------------------------------------------------- joinery, centered on x, foot at y = 0, seen from +z
// Glazed frame: outer frame, bars on a grid, one pane. cols and rows count the panes. Bars overlap the glass, the glass stops inside the frame.
export function windowUnit(w, h, { cols = 2, rows = 3, frame = [0.05, 0.07], bar = [0.022, 0.04], bevel = 0.003, arch = 0 } = {}) {
  const [fw, fd] = frame, [bw, bd] = bar, out = openingLoop({ x: 0, w, y: 0, h, arch }), k = (w - 2 * fw) / w, inner = arch ? openingLoop({ x: 0, w: w - 2 * fw, y: fw, h: h - 2 * fw, arch: arch * k }) : rect(w - 2 * fw, h - 2 * fw, 0, h / 2), iw = w - 2 * fw, ih = h - 2 * fw, list = [plate(out, { holes: [inner], depth: fd, bevel, center: true })], top = (x) => { if (!arch) return h - fw; const s = iw / 2, a = arch * k, r = (s * s + a * a) / (2 * a); return h - fw - r + Math.sqrt(r * r - x * x); };
  for (let i = 1; i < cols; i++) { const x = -iw / 2 + (iw * i) / cols, t = top(x) + 0.004; list.push([block(bw, t - fw + 0.004, bd, bevel), at(x, (t + fw - 0.004) / 2, 0)]); }
  for (let j = 1; j < rows; j++) { const y = fw + (ih * j) / rows; let half = iw / 2; if (y > h - fw - arch * k && arch) { const s = iw / 2, a = arch * k, r = (s * s + a * a) / (2 * a), dy = y - (h - fw - r); half = Math.sqrt(Math.max(0, r * r - dy * dy)); } list.push([block(2 * half + 0.008, bw, bd * 0.96, bevel), at(0, y, 0)]); } // a hair thinner than the uprights: no two faces in one plane
  return { frame: join(...list), glass: placed(plate(inner.map((p) => [p[0] * 1.006, (p[1] - h / 2) * 1.006 + h / 2]), { depth: 0.004, center: true }), at(0, 0, 0)) };
}
// Panelled leaf, hinge on the left edge at x = 0, so rotation.y opens it. panels: rows of [height share]
export function doorLeaf(w, h, { thick = 0.04, stile = 0.11, rows = [0.42, 0.58], cols = 2, depth = 0.012, bevel = 0.003 } = {}) {
  const iw = (w - stile * (cols + 1)) / cols, ih = h - stile * (rows.length + 1), holes = [], fill = []; let y = stile; for (const r of rows) { const ph = ih * r; for (let c = 0; c < cols; c++) { const x = stile + c * (iw + stile) + iw / 2; holes.push(rect(iw, ph, x, y + ph / 2)); fill.push([block(iw + 0.01, ph + 0.01, thick - 2 * depth, 0.002), at(x, y + ph / 2, 0)], [block(iw * 0.72, ph - iw * 0.28, thick - depth, 0.008), at(x, y + ph / 2, 0)]); } y += ph + stile; }
  return join(plate(rect(w, h, w / 2, h / 2), { holes, depth: thick, bevel, center: true }), ...fill);
}
// Lining and casing of a door in a wall of thickness t. The leaf closes against the stop.
export function doorFrame(w, h, t, { lining = 0.03, stop = 0.012, casing = PROFILES.casing } = {}) { const L = [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], up = (o, d, z) => placed(plate([[L[0][0] - 0.0005, 0], [L[0][0] + o, 0], [L[0][0] + o, h - o], [L[1][0] - o, h - o], [L[1][0] - o, 0], [L[1][0] + 0.0005, 0], [L[1][0] + 0.0005, h + 0.0005], [L[0][0] - 0.0005, h + 0.0005]], { depth: d, bevel: 0.002, center: true }), at(0, 0, z)), arch = (s) => { const e = 0.004, p = [[w / 2 - lining + e + 0.006, 0, 0], [w / 2 - lining + e + 0.006, h - lining + 0.01, 0], [-w / 2 + lining - e - 0.006, h - lining + 0.01, 0], [-w / 2 + lining - e - 0.006, 0, 0]]; return placed(trim(casing.map(([o, u]) => [u, o]), s > 0 ? p : p.map((q) => [-q[0], q[1], q[2]]), { up: [0, 0, 1] }), at(0, 0, (s * t) / 2 - s * 0.0003, 0, s > 0 ? 0 : 180)); }; return join(up(lining, t + 0.002, 0), up(lining + stop, 0.03, -0.02), arch(1), arch(-1)); }

// Straight flight along -z, foot at z = 0. rise: total height. Steps follow 2 riser + going = 0.60 to 0.65 m; the number of steps is chosen so. Returns the parts and what it needs on plan.
export function stair({ rise, width = 0.9, going = 0.25, tread = 0.035, nose = 0.02, string = 0.04, open = true, steps = 0, railHeight = 0.9 }) {
  const n = steps || Math.round(rise / (0.63 / 2 - going / 2)), r = rise / n, run = going * (n - 1), slope = Math.atan2(r, going), list = [], step = block(width - 2 * string + 0.03, tread, going + nose, 0.004), len = Math.hypot(run + going, rise + r * 0), pitch = 2 * r + going;
  for (let i = 1; i < n; i++) { list.push([step, at(0, i * r - tread / 2, -(i - 1) * going - going / 2 + nose / 2)]); } if (!open) for (let i = 1; i <= n; i++) list.push([block(width - 2 * string + 0.03, r - tread + 0.004, 0.018, 0.001), at(0, i * r - tread - (r - tread) / 2, -(i - 1) * going - 0.009)]);
  const d = 0.13, x1 = -0.03 + (d + 0.12) / Math.sin(slope), y1 = rise - (d + 0.02) / Math.cos(slope) + r * 0.2, S = [[-0.03, 0], [x1, 0], [run, ((run - x1) * y1) / (run + going - x1)], [run, 0.2 + ((run + 0.03) * (rise - 0.2)) / (run + going - 0.09)], [-0.03, 0.2]]; const st = plate(S, { depth: string, bevel: 0.004, center: true }); // stringer in the plane x = along the run
  for (const s of [-1, 1]) list.push([st, at(s * (width / 2 - string / 2), 0, 0, 0, 90)]);
  const post = turned([[0, 0], [0.016, 0], [0.016, railHeight], [0, railHeight]], { seg: 14, bevel: 0.002 }), rail = [], X = width / 2 - string / 2; for (const s of [-1, 1]) { for (let i = 1; i < n; i += 2) rail.push([post, at(s * X, i * r + 0.02, -(i - 0.5) * going)]); rail.push(trim(PROFILES.rail, [[s * X, r + railHeight + 0.03, -going * 0.2], [s * X, r * (n - 0.3) + railHeight + 0.03, -going * (n - 1.5 + 0.2)]])); }
  return { steps: join(...list), rail: join(...rail), n, riser: r, going, run, rule: pitch, ok: pitch >= 0.59 && pitch <= 0.66 && r <= 0.21 };
}

// Quarter turn. Foot at z = 0, first flight along -z, then it leaves to the left (turn: 1, toward -x) or to the right (turn: -1, toward +x).
// winders: 0 = a square landing, 3 = three winders of 30 degrees around the newel, which save two goings. lower: risers of the first flight, the last one steps on the turn.
// The turn is a square of side `width` that begins at z = -depth + width. The two outer sides of the turn stand against walls. exit: [x, height, z], the edge of the upper floor, in the middle of the flight.
export function stairTurn({ rise, width = 0.9, going = 0.25, steps = 0, lower = 0, turn = 1, winders = 0, newel = 0.09, railHeight = 0.9, ...o }) {
  if (winders !== 0 && winders !== 3) throw new Error('stairTurn: winders is 0 (a landing) or 3'); const n = steps || Math.round(rise / (0.63 / 2 - going / 2)), r = rise / n, extra = winders ? 2 : 0, k = lower || Math.ceil((n - extra) / 2), m = n - k - extra; if (k < 3 || m < 3) throw new Error(`stairTurn: ${k} risers before the turn and ${m} after it. Each flight needs 3 or more`);
  const z0 = -going * (k - 1), a = stair({ ...o, rise: k * r, steps: k, width, going, railHeight }), b = stair({ ...o, rise: m * r, steps: m, width, going, railHeight }), up = at((-turn * width) / 2, (k + extra) * r, z0 - width / 2, 0, turn * 90), list = [[a.steps, at()], [b.steps, up]], X = (-turn * width) / 2, g = Math.tan(30 * (Math.PI / 180)) * width, high = (k + extra) * r + railHeight + 0.15;
  if (winders) { // seen from above, u away from the newel along x, v along -z
    const fan = [[[0, 0], [width, 0], [width, g]], [[0, 0], [width, g], [width, width], [g, width]], [[0, 0], [g, width], [0, width]]]; for (const [i, f] of fan.entries()) list.push([slab(ccw(f.map(([u, v]) => [X + turn * u, -z0 + v])), r + 0.035, { top: (k + i) * r, bevel: 0.003 }), at()]); // each body reaches under the one before it
  } else list.push([block(width, 0.2, width, 0.004), at(0, k * r - 0.1, z0 - width / 2)]);
  list.push([block(newel, high, newel, 0.006), at(X, high / 2, z0)]); // from the floor to above the handrail: it carries the turn
  const run2 = going * (m - 1); return { steps: join(...list), rail: join([a.rail, at()], [b.rail, up]), n, riser: r, going, lower: k, upper: m, depth: -z0 + width, exit: [X - turn * run2, rise, z0 - width / 2], rule: 2 * r + going, ok: 2 * r + going >= 0.59 && 2 * r + going <= 0.66 && r <= 0.21, walkingLine: winders ? +((width / 2) * (Math.PI / 6)).toFixed(3) : null };
}

// ---------------------------------------------------------------- the check: every room against the plan
// rooms: [{ name, poly: clear inner outline on the page, height?, at?: [x, y] where the height is taken, open?: [numbers of the sides that have no wall, from 0] }].
// objects: walls, floors and ceilings only, never furniture. Rays leave from 0.3 m in front of each wall, at seven places and three heights. The LARGEST error of a wall counts, so a wall out of square shows.
// A ray through an opening is left out. Walls from wall() know their openings; in a merged shell a ray that finds nothing within 0.5 m of the plan counts as an opening.
// Returns per room: error of each side in mm (positive: too far out), null for a side no ray met, and the clear height at `at`, by default the point farthest from the walls.
export function checkRooms(rooms, objects, { tolerance = 0.005, eye = 1.2, far = 60 } = {}) {
  const ray = new THREE.Raycaster(), N3 = new Vector3(), inv = new Matrix4(), local = new Vector3(), known = [], out = []; for (const o of objects) { o.updateWorldMatrix(true, true); o.traverse((q) => { const w = q.isMesh && q.geometry.userData.wall; if (w && w.openings.length) known.push({ w, inverse: inv.copy(q.matrixWorld).invert().clone() }); }); }
  const hit = (o, d) => { ray.set(o, d); ray.far = far; return ray.intersectObjects(objects, true)[0] || null; }, inOpening = (p) => known.some(({ w, inverse }) => { local.copy(p).applyMatrix4(inverse); return Math.abs(local.z) < w.t / 2 + 0.1 && w.openings.some((o) => Math.abs(local.x - o.x) < o.w / 2 + 0.002 && local.y > o.y - 0.002 && local.y < o.y + o.h + 0.002); });
  const inner = (P) => { // the point farthest from every side: the mean of the corners of an L lies outside it
    const xs = P.map((p) => p[0]), ys = P.map((p) => p[1]), lo = [Math.min(...xs), Math.min(...ys)], hi = [Math.max(...xs), Math.max(...ys)]; let best = null, d = -1; for (let i = 1; i < 32; i++) for (let j = 1; j < 32; j++) { const x = lo[0] + ((hi[0] - lo[0]) * i) / 32, y = lo[1] + ((hi[1] - lo[1]) * j) / 32; let inside = false, e = Infinity;
      for (let k = 0, m = P.length - 1; k < P.length; m = k++) { const [ax, ay] = P[k], [bx, by] = P[m]; if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) inside = !inside; const l = (bx - ax) ** 2 + (by - ay) ** 2, q = Math.min(1, Math.max(0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l)); e = Math.min(e, Math.hypot(x - ax - (bx - ax) * q, y - ay - (by - ay) * q)); } if (inside && e > d) { d = e; best = [x, y]; } } return best;
  };
  for (const r of rooms) {
    if (area(r.poly) < 0 && r.open) throw new Error(`checkRooms: ${r.name} is listed clockwise, so the numbers in "open" name other sides`); const P = ccw(r.poly), n = P.length, errors = []; let ok = true;
    for (let i = 0; i < n; i++) {
      if (r.open?.includes(i)) { errors.push('open'); continue; } const a = P[i], b = P[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], N = [-d[1], d[0]], go = new Vector3(-N[0], 0, N[1]); let worst = null;
      for (const y of [eye, 0.35, 2.05]) for (const s of [0.5, 0.2, 0.8, 0.08, 0.92, 0.35, 0.65]) {
        const x = a[0] + d[0] * l * s, z = a[1] + d[1] * l * s; if (inOpening(new Vector3(x, y, -z))) continue; const h = hit(new Vector3(x + N[0] * 0.3, y, -(z + N[1] * 0.3)), go); if (!h || h.distance > 0.8) continue;
        if (Math.abs(N3.copy(h.face.normal).transformDirection(h.object.matrixWorld).dot(go)) < 0.9) continue; const e = h.distance - 0.3; if (worst === null || Math.abs(e) > Math.abs(worst)) worst = e; // a face that is not upright is a sloped ceiling
      }
      errors.push(worst === null ? null : Math.round(worst * 1000) || 0); if (worst === null || Math.abs(worst) > tolerance) ok = false;
    }
    const c = r.at || inner(P), o = new Vector3(c[0], eye, -c[1]), up = hit(o, new Vector3(0, 1, 0)), down = hit(o, new Vector3(0, -1, 0)), height = up && down ? up.distance + down.distance : null;
    out.push({ room: r.name, area: +Math.abs(area(P)).toFixed(2), wallErrorsMm: errors, height: height && +height.toFixed(3), at: c.map((v) => +v.toFixed(2)), ok: ok && (!r.height || (height !== null && Math.abs(height - r.height) <= tolerance)) });
  } return out;
}
