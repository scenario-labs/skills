// forms.js: stock for hard parts. Real bevels, exact normals, UVs in meters, and an `edge` attribute (1 on a bevel, 0 on a flat face).
// three r188, WebGLRenderer and WebGPURenderer, page or Node. Copy it into the project. Everything stays inside the size you give.
import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
const { BufferGeometry, BufferAttribute, Vector2, Vector3, Matrix4, ShapeUtils } = THREE;
const RAD = Math.PI / 180, EPS = 1e-9;

// ---------------------------------------------------------------- mesh builder
export class Build {
  p = []; n = []; u = []; e = []; i = [];
  v(x, y, z, nx, ny, nz, u = 0, v = 0, e = 0) {
    this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.e.push(e);
    return this.p.length / 3 - 1;
  }
  tri(a, b, c) { this.i.push(a, b, c); }
  quad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  geometry() {
    const g = new BufferGeometry(), count = this.p.length / 3;
    g.setAttribute('position', new BufferAttribute(new Float32Array(this.p), 3));
    g.setAttribute('normal', new BufferAttribute(new Float32Array(this.n), 3));
    g.setAttribute('uv', new BufferAttribute(new Float32Array(this.u), 2));
    g.setAttribute('edge', new BufferAttribute(new Float32Array(this.e), 1));
    g.setIndex(new BufferAttribute(count > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i), 1));
    return g;
  }
}

// ---------------------------------------------------------------- outlines: arrays of [x, y], counter-clockwise = solid
export const rect = (w, h, cx = 0, cy = 0) => [[cx - w / 2, cy - h / 2], [cx + w / 2, cy - h / 2], [cx + w / 2, cy + h / 2], [cx - w / 2, cy + h / 2]];
export const ngon = (n, r, a0 = 0, cx = 0, cy = 0) => Array.from({ length: n }, (_, i) => {
  const a = a0 + (i / n) * Math.PI * 2; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
});
// Circle with exact normals. Segments follow the size: 0.4 mm of flatness error, never under 16, always a multiple of 4.
export const disc = (r, cx = 0, cy = 0, seg = 0) => {
  const n = seg || Math.min(160, Math.max(16, Math.ceil(Math.PI / Math.acos(Math.max(0.5, 1 - 0.0004 / r)) / 4) * 4));
  return ngon(n, r, 0, cx, cy).map((p) => { p.n = [(p[0] - cx) / r, (p[1] - cy) / r]; return p; });
};
export const arc = (cx, cy, r, a0, a1, n = 12) => Array.from({ length: n + 1 }, (_, i) => {
  const a = (a0 + ((a1 - a0) * i) / n) * RAD, s = Math.sign(a1 - a0), p = [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  p.n = [Math.cos(a) * s, Math.sin(a) * s]; return p; // a1 > a0: solid inside the arc. a1 < a0: solid outside
});
export const area = (pts) => { let s = 0; for (let i = 0, n = pts.length; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
// Reversing an outline also turns the normals its arcs carry. Forget it and every round hole is lit from inside.
const back = (pts) => pts.slice().reverse().map((p) => { if (!p.n) return p; const q = p.slice(); q.n = [-p.n[0], -p.n[1]]; q.e = p.e; return q; });
export const ccw = (pts) => (area(pts) < 0 ? back(pts) : pts), cw = (pts) => (area(pts) > 0 ? back(pts) : pts);

// Round the corners. A point is [x, y] or [x, y, r]: its own r wins, 0 keeps the corner sharp. Arc points carry their exact normal.
export function fillet(pts, r = 0, { seg = 4, closed = true, minTurn = 12 } = {}) {
  const n = pts.length, out = [];
  for (let i = 0; i < n; i++) {
    const p = pts[i], a = closed ? pts[(i - 1 + n) % n] : pts[i - 1], b = closed ? pts[(i + 1) % n] : pts[i + 1], want = p[2] ?? r;
    const keep = () => { const q = p.slice(0, 2); if (p.n) q.n = p.n; if (p.e) q.e = p.e; out.push(q); };
    if (!a || !b || !(want > 0) || p.n) { keep(); continue; }
    let ax = p[0] - a[0], ay = p[1] - a[1], bx = b[0] - p[0], by = b[1] - p[1];
    const la = Math.hypot(ax, ay), lb = Math.hypot(bx, by); ax /= la; ay /= la; bx /= lb; by /= lb;
    const turn = Math.atan2(ax * by - ay * bx, ax * bx + ay * by);
    if (Math.abs(turn) < minTurn * RAD) { keep(); continue; }
    const k = Math.tan(Math.abs(turn) / 2), cut = Math.min(want * k, la * 0.499, lb * 0.499), R = cut / k, s = Math.sign(turn);
    const cx = p[0] - ax * cut - ay * R * s, cy = p[1] - ay * cut + ax * R * s;
    const m = Math.max(1, Math.round(seg * Math.max(0.5, Math.abs(turn) / (Math.PI / 2))));
    for (let j = 0; j <= m; j++) {
      const t = (turn * j) / m, c = Math.cos(t), q = Math.sin(t), nx = ay * c + ax * q, ny = -ax * c + ay * q;
      const o = [cx + nx * R * s, cy + ny * R * s]; o.n = [nx, ny]; o.e = Math.min(1, 0.005 / Math.max(R, 1e-4)); out.push(o); // a wide radius is not a worn edge
    }
  }
  return out;
}

// Columns: every outline point with the normals it needs. A corner sharper than `crease` gets two, a softer one shares one.
function columns(pts, closed, crease) {
  const n = pts.length, cos = Math.cos(crease * RAD), segs = closed ? n : n - 1, sn = [], info = [];
  for (let i = 0; i < segs; i++) {
    const a = pts[i], b = pts[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; sn.push([dy / l, -dx / l, l]);
  }
  for (let i = 0; i < n; i++) {
    const s0 = closed ? sn[(i - 1 + n) % n] : sn[i - 1], s1 = sn[i], p = pts[i];
    let u = s0 || s1, w = s1 || s0;
    if (p.n) { // an exact normal holds only for the sides that follow it: an arc that ends on a flat keeps its corner
      const fit = (q) => q[0] * p.n[0] + q[1] * p.n[1] >= cos, fu = fit(u), fw = fit(w);
      if (fu && fw) { info.push({ m: p.n, a: p.n, b: p.n }); continue; } if (fu) u = p.n; if (fw) w = p.n;
    }
    const d = u[0] * w[0] + u[1] * w[1], k = 1 / Math.max(0.15, 1 + d), m = [(u[0] + w[0]) * k, (u[1] + w[1]) * k];
    if (d >= cos) { const l = Math.hypot(m[0], m[1]) || 1, q = [m[0] / l, m[1] / l]; info.push({ m, a: q, b: q }); } else info.push({ m, a: u, b: w });
  }
  const cols = [], strips = []; let s = 0, last = -1, lastN = null;
  const col = (i, nn, at) => cols.push({ x: pts[i][0], y: pts[i][1], nx: nn[0], ny: nn[1], mx: info[i].m[0], my: info[i].m[1], s: at, e: pts[i].e || 0 }) - 1;
  for (let i = 0; i < segs; i++) {
    const j = (i + 1) % n, a = last >= 0 && lastN === info[i].b ? last : col(i, info[i].b, s);
    s += sn[i][2]; const b = col(j, info[j].a, s); strips.push([a, b]); last = b; lastN = info[j].a;
  }
  return { cols, strips, length: s, info };
}

// Where the bevel is wider than a short side next to a sharp notch (the inside of an N), or than the radius of a corner, the inset outline would cross
// itself. Every run of sides that turned around is gathered in one point.
function settle(L, { info, cols, strips }, d) {
  const n = L.length, Q = L.map((p, i) => [p[0] - info[i].m[0] * d, p[1] - info[i].m[1] * d]), group = Array.from({ length: n }, (_, i) => i), root = (i) => { while (group[i] !== i) i = group[i]; return i; }; let hit = false;
  for (let it = 0; it < 12; it++) {
    let bad = 0;
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; if (root(i) !== root(j) && (Q[j][0] - Q[i][0]) * (L[j][0] - L[i][0]) + (Q[j][1] - Q[i][1]) * (L[j][1] - L[i][1]) < 1e-12) { group[root(j)] = root(i); bad++; } }
    if (!bad) break; hit = true; const sum = new Map();
    for (let i = 0; i < n; i++) { const r = root(i), s = sum.get(r) || [0, 0, 0]; s[0] += L[i][0] - info[i].m[0] * d; s[1] += L[i][1] - info[i].m[1] * d; s[2]++; sum.set(r, s); }
    for (let i = 0; i < n; i++) { const s = sum.get(root(i)); Q[i] = [s[0] / s[2], s[1] / s[2]]; }
  }
  if (!hit) return; const M = L.map((p, i) => [(p[0] - Q[i][0]) / d, (p[1] - Q[i][1]) / d]);
  info.forEach((q, i) => { q.m = M[i]; }); strips.forEach(([a, b], i) => { [cols[a].mx, cols[a].my] = M[i]; [cols[b].mx, cols[b].my] = M[(i + 1) % n]; });
}

// ---------------------------------------------------------------- flat stock: any outline, holes, bevel on both faces. XY plane, thickness along +Z
// seg 1 is one chamfer strip whose normals run from face to face: it shades as a round edge up to about 25 px wide.
// Triangles of an outline with holes. The triangulator of three drops points that lie in line, so two windows on one sill line, or a letter N, leave cracks.
// A shift of a millionth of the size, used for the triangulation only, keeps every point.
export function faces(outline, holes = []) {
  const xy = (p) => (p.isVector2 ? [p.x, p.y] : p), all = [outline, ...holes], X = outline.map((p) => xy(p)[0]), e = (Math.max(...X) - Math.min(...X) || 1) * 1e-6; let k = 0; const move = (L) => L.map((p) => { const q = xy(p), a = ++k * 2.399963; return new Vector2(q[0] + Math.cos(a) * e, q[1] + Math.sin(a) * e); }), M = all.map(move); return ShapeUtils.triangulateShape(M[0], M.slice(1));
}
// band: support ring beside the bevel, so `edge` fades over that distance and not over the whole face. Keep corner radii above bevel + band.
export function plate(outline, { holes = [], depth = 0.02, bevel = 0, seg = 1, crease = 30, band = 0, center = false } = {}) {
  const g = new Build(), b = Math.min(bevel, depth / 2 - 1e-6), rows = [], z0 = center ? -depth / 2 : 0;
  if (b > 0) {
    for (let k = 0; k <= seg; k++) { const a = ((k / seg) * Math.PI) / 2; rows.push({ in: b * (1 - Math.sin(a)), z: b * (1 - Math.cos(a)), r: Math.sin(a), nz: -Math.cos(a), e: 1 }); }
    if (band > 0 && depth - 2 * b > 2.2 * band) rows.push({ in: 0, z: b + band, r: 1, nz: 0, e: 0 }, { in: 0, z: depth - b - band, r: 1, nz: 0, e: 0 });
    for (let k = 0; k <= seg; k++) { const a = ((k / seg) * Math.PI) / 2; rows.push({ in: b * (1 - Math.cos(a)), z: depth - b + b * Math.sin(a), r: Math.cos(a), nz: Math.sin(a), e: 1 }); }
  } else rows.push({ in: 0, z: 0, r: 1, nz: 0, e: 0 }, { in: 0, z: depth, r: 1, nz: 0, e: 0 });
  let t = 0; rows.forEach((r, i) => { if (i) t += Math.hypot(r.in - rows[i - 1].in, r.z - rows[i - 1].z); r.t = t; });
  const loops = [ccw(outline), ...holes.map(cw)], capLoops = [];
  for (const L of loops) {
    const c = columns(L, true, crease); if (b > 0) settle(L, c, b + band);
    const id = rows.map((r) => c.cols.map((q) => g.v(q.x - q.mx * r.in, q.y - q.my * r.in, z0 + r.z, q.nx * r.r, q.ny * r.r, r.nz, q.s, r.t, Math.max(r.e, q.e * 0.999))));
    for (let k = 0; k < rows.length - 1; k++) for (const [x, y] of c.strips) g.quad(id[k][x], id[k][y], id[k + 1][y], id[k + 1][x]);
    capLoops.push(L.map((p, i) => ({ x: p[0], y: p[1], m: c.info[i].m })));
  }
  const inset = (d) => capLoops.map((L) => L.map((q) => new Vector2(q.x - q.m[0] * d, q.y - q.m[1] * d)));
  const cap = (z, s) => {
    let ring = inset(b), e = 0; // without a band the face starts at 0: the wear stops at the bevel, sharp but right
    if (b > 0 && band > 0) {
      const inner = inset(b + band);
      ring.forEach((L, i) => {
        const A = L.map((q) => g.v(q.x, q.y, z, 0, 0, s, q.x, q.y, 1)), C = inner[i].map((q) => g.v(q.x, q.y, z, 0, 0, s, q.x, q.y, 0)), n = L.length;
        for (let j = 0; j < n; j++) { const k = (j + 1) % n; if (s > 0) g.quad(A[j], A[k], C[k], C[j]); else g.quad(A[k], A[j], C[j], C[k]); }
      });
      ring = inner; e = 0;
    }
    const base = g.p.length / 3; ring.flat().forEach((q) => g.v(q.x, q.y, z, 0, 0, s, q.x, q.y, e));
    for (const f of faces(ring[0], ring.slice(1))) { if (s > 0) g.tri(base + f[0], base + f[1], base + f[2]); else g.tri(base + f[2], base + f[1], base + f[0]); }
  };
  cap(z0, -1); cap(z0 + depth, 1);
  return g.geometry();
}

// ---------------------------------------------------------------- turned stock: profile of [radius, y] or [radius, y, cornerRadius], bottom to top on the outside
// Rows beside every rounded corner, or `edge` would run from one corner to the next and the whole side would count as worn
function supports(pts, band, closed) {
  const o = [], n = pts.length;
  pts.forEach((p, i) => {
    o.push(p); const q = pts[(i + 1) % n]; if (i === n - 1 && !closed) return;
    const l = Math.hypot(q[0] - p[0], q[1] - p[1]), at = (d) => [p[0] + ((q[0] - p[0]) * d) / l, p[1] + ((q[1] - p[1]) * d) / l];
    const d = Math.min(band, l * 0.3); if (l < 1e-6 || (p.n && q.n && p.e && q.e && l < band)) return;
    if (p.e) o.push(at(d)); if (q.e) o.push(at(l - d));
  });
  return o;
}
// closed: the profile is a ring (tube, washer) and never touches the axis. start and length cut a sector, in radians, from +Z toward +X.
// step: longest distance between two rows, meters. A shaft has vertices at its ends only, so a value baked per vertex (occlusion) runs from one end to the other. 0 adds no row.
export function turned(profile, { seg = 0, bevel = 0, bseg = 2, crease = 30, closed = false, start = 0, length = Math.PI * 2, band = 0.004, step = 0 } = {}) {
  let pts = bevel > 0 || profile.some((p) => p[2] > 0) ? fillet(profile, bevel, { seg: bseg, closed }) : profile;
  if (step > 0) pts = pts.flatMap((p, i) => { const q = pts[(i + 1) % pts.length], k = i === pts.length - 1 && !closed ? 1 : Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / step - 1e-6); return [p, ...Array.from({ length: Math.max(0, k - 1) }, (_, j) => [p[0] + ((q[0] - p[0]) * (j + 1)) / k, p[1] + ((q[1] - p[1]) * (j + 1)) / k])]; });
  if (band > 0) pts = supports(pts, band, closed);
  const c = columns(pts, closed, crease), g = new Build(), R = Math.max(...pts.map((p) => p[0])), id = [], full = length > 6.28;
  const n = seg || Math.max(full ? 16 : 2, Math.ceil(((disc(R).length * length) / (Math.PI * 2)) / (full ? 4 : 1)) * (full ? 4 : 1));
  for (let j = 0; j <= n; j++) {
    const a = start + (length * j) / n, s = Math.sin(a), k = Math.cos(a);
    id.push(c.cols.map((q) => g.v(q.x * s, q.y, q.x * k, q.nx * s, q.ny, q.nx * k, a * R, q.s, q.e)));
  }
  for (let j = 0; j < n; j++) for (const [lo, up] of c.strips) {
    const A = id[j][lo], B = id[j + 1][lo], C = id[j + 1][up], D = id[j][up];
    if (c.cols[lo].x < EPS && c.cols[up].x < EPS) continue;
    if (c.cols[lo].x < EPS) g.tri(A, C, D); else if (c.cols[up].x < EPS) g.tri(A, B, C); else g.quad(A, B, C, D);
  }
  if (!full && closed) for (const [j, s] of [[0, -1], [n, 1]]) { // the two cut faces of a sector
    const a = start + (length * j) / n, sn = Math.sin(a), cs = Math.cos(a), P = ccw(pts.map((p) => [p[0], p[1]])), base = g.p.length / 3;
    P.forEach((p) => g.v(p[0] * sn, p[1], p[0] * cs, cs * s, 0, -sn * s, p[0], p[1], 0));
    for (const f of faces(P)) { if (s < 0) g.tri(base + f[0], base + f[1], base + f[2]); else g.tri(base + f[2], base + f[1], base + f[0]); }
  }
  return g.geometry();
}

// ---------------------------------------------------------------- box with round edges: 44 triangles at seg 1. Centered
export function block(w, h, d, bevel = 0.01, { seg = 1, band = 0 } = {}) {
  const g = new Build(), H = [w / 2, h / 2, d / 2], b = Math.min(bevel, H[0] - 1e-6, H[1] - 1e-6, H[2] - 1e-6), I = H.map((v) => v - b);
  const put = (core, n, uv, e) => g.v(core[0] + n[0] * b, core[1] + n[1] * b, core[2] + n[2] * b, n[0], n[1], n[2], uv[0], uv[1], e);
  for (let ax = 0; ax < 3; ax++) for (const s of [-1, 1]) { // six faces
    const U = (ax + 1) % 3, V = (ax + 2) % 3, n = [0, 0, 0]; n[ax] = s;
    const mk = (u, v, e) => { const c = [0, 0, 0]; c[ax] = I[ax] * s; c[U] = u; c[V] = v; return put(c, n, [u, v], e); };
    const u = I[U], v = I[V], ring = (x, y, e) => [mk(-x, -y, e), mk(x, -y, e), mk(x, y, e), mk(-x, y, e)];
    let A = ring(u, v, band > 0 ? 1 : 0);
    if (band > 0 && u > band * 1.2 && v > band * 1.2) {
      const C = ring(u - band, v - band, 0);
      for (let j = 0; j < 4; j++) { const k = (j + 1) % 4; if (s > 0) g.quad(A[j], A[k], C[k], C[j]); else g.quad(A[k], A[j], C[j], C[k]); }
      A = C;
    }
    if (s > 0) g.quad(A[0], A[1], A[2], A[3]); else g.quad(A[3], A[2], A[1], A[0]);
  }
  for (let ax = 0; ax < 3; ax++) for (const su of [-1, 1]) for (const sv of [-1, 1]) { // twelve edges
    const U = (ax + 1) % 3, V = (ax + 2) % 3, col = [];
    for (let k = 0; k <= seg; k++) {
      const a = ((k / seg) * Math.PI) / 2, n = [0, 0, 0]; n[U] = Math.cos(a) * su; n[V] = Math.sin(a) * sv;
      col.push([-1, 1].map((s) => { const c = [0, 0, 0]; c[ax] = I[ax] * s; c[U] = I[U] * su; c[V] = I[V] * sv; return put(c, n, [c[ax], I[V] * sv + a * b * sv], 1); }));
    }
    for (let k = 0; k < seg; k++) { const [A, B] = col[k], [D, C] = col[k + 1]; if (su * sv > 0) g.quad(A, D, C, B); else g.quad(A, B, C, D); }
  }
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) { // eight corners
    const s = [sx, sy, sz], c = I.map((v, i) => v * s[i]), row = [], flip = sx * sy * sz < 0;
    for (let i = 0; i <= seg; i++) { row.push([]); for (let j = 0; j <= seg - i; j++) {
      let n = [i, j, seg - i - j].map((v) => Math.sin(((v / seg) * Math.PI) / 2)); const l = Math.hypot(...n); n = n.map((v, q) => (v / l) * s[q]);
      row[i].push(put(c, n, [c[0] + n[0] * b, c[1] + n[1] * b], 1));
    } }
    const T = (a, k, q) => (flip ? g.tri(a, q, k) : g.tri(a, k, q));
    for (let i = 0; i < seg; i++) for (let j = 0; j < seg - i; j++) { T(row[i][j], row[i + 1][j], row[i][j + 1]); if (j < seg - i - 1) T(row[i + 1][j], row[i + 1][j + 1], row[i][j + 1]); }
  }
  return g.geometry();
}

// ---------------------------------------------------------------- sweep along a curve
// Frames that do not twist by themselves (double reflection). up: start normal. closed: the last frame is turned back onto the first.
export function frames(P, T, { up = null, closed = false, twist = 0 } = {}) {
  const n = P.length, N = [], a = new Vector3(), b = new Vector3(), t = new Vector3();
  const r = up ? new Vector3(...(up.isVector3 ? up.toArray() : up)) : Math.abs(T[0].y) < 0.9 ? new Vector3(0, 1, 0) : new Vector3(1, 0, 0);
  r.addScaledVector(T[0], -r.dot(T[0])).normalize(); N.push(r.clone());
  for (let i = 0; i < n - 1; i++) {
    a.subVectors(P[i + 1], P[i]); const c1 = a.lengthSq() || 1;
    r.addScaledVector(a, (-2 / c1) * a.dot(r)); t.copy(T[i]).addScaledVector(a, (-2 / c1) * a.dot(T[i]));
    b.subVectors(T[i + 1], t); const c2 = b.lengthSq(); if (c2 > 1e-14) r.addScaledVector(b, (-2 / c2) * b.dot(r));
    r.addScaledVector(T[i + 1], -r.dot(T[i + 1])).normalize(); N.push(r.clone());
  }
  let fix = 0; if (closed) { const e = N[n - 1]; fix = Math.atan2(a.crossVectors(e, N[0]).dot(T[0]), e.dot(N[0])); }
  return N.map((q, i) => { const nn = q.clone().applyAxisAngle(T[i], ((fix + twist) * i) / (n - 1)); return { p: P[i], t: T[i], n: nn, b: new Vector3().crossVectors(T[i], nn) }; });
}
export function framesOn(curve, steps, o = {}) {
  const P = [], T = []; for (let i = 0; i <= steps; i++) { P.push(curve.getPointAt(i / steps)); T.push(curve.getTangentAt(i / steps).normalize()); }
  if (o.closed) { P[steps].copy(P[0]); T[0].add(T[steps]).normalize(); T[steps].copy(T[0]); } // three takes a one sided tangent at both ends: a closed loop would not meet
  return frames(P, T, o);
}
// section: outline around the curve (x along the normal, y along the binormal). size: number or t => scale.
export function sweep(curve, { section = disc(1, 0, 0, 12), size = 0.01, steps = 48, twist = 0, up = null, closed = false, caps = true, crease = 40 } = {}) {
  const F = framesOn(curve, steps, { closed, twist, up }), S = F.map((_, i) => (typeof size === 'function' ? size(closed && i === steps ? 0 : i / steps) : size)); // a closed sweep ends with the size it began with
  const sec = ccw(section), c = columns(sec, true, crease), g = new Build(), L = [0];
  for (let i = 1; i <= steps; i++) L.push(L[i - 1] + F[i].p.distanceTo(F[i - 1].p));
  const id = F.map((f, i) => {
    const a = Math.max(0, i - 1), k = Math.min(steps, i + 1), slope = (S[k] - S[a]) / (L[k] - L[a] || 1);
    return c.cols.map((q) => {
      const sl = -slope * (q.x * q.nx + q.y * q.ny), l = Math.hypot(1, sl), p = f.p.clone().addScaledVector(f.n, q.x * S[i]).addScaledVector(f.b, q.y * S[i]);
      const m = f.n.clone().multiplyScalar(q.nx).addScaledVector(f.b, q.ny).addScaledVector(f.t, sl).multiplyScalar(1 / l);
      return g.v(p.x, p.y, p.z, m.x, m.y, m.z, L[i], q.s * S[i], q.e);
    });
  });
  for (let i = 0; i < steps; i++) for (const [a, k] of c.strips) g.quad(id[i][a], id[i][k], id[i + 1][k], id[i + 1][a]);
  if (caps && !closed) for (const [i, s] of [[0, -1], [steps, 1]]) {
    if (S[i] < EPS) continue; const f = F[i], base = g.p.length / 3;
    for (const q of sec) { const v = f.p.clone().addScaledVector(f.n, q[0] * S[i]).addScaledVector(f.b, q[1] * S[i]); g.v(v.x, v.y, v.z, f.t.x * s, f.t.y * s, f.t.z * s, q[0] * S[i], q[1] * S[i], 0); }
    for (const t of faces(sec)) { if (s > 0) g.tri(base + t[0], base + t[1], base + t[2]); else g.tri(base + t[2], base + t[1], base + t[0]); }
  }
  return g.geometry();
}
// Curve from a function t => [x, y, z], 0 to 1
export class Path extends THREE.Curve { constructor(f, divisions = 200) { super(); this.f = f; this.arcLengthDivisions = divisions; } getPoint(t, o = new Vector3()) { return o.set(...this.f(t)); } }
// Straight runs joined by arcs of radius r: pipes and conduits. points: [[x, y, z], ...]
export function piped(points, r = 0.05) {
  const P = points.map((p) => new Vector3(...p)), c = new THREE.CurvePath(); let at = P[0];
  for (let i = 1; i < P.length - 1; i++) {
    const a = P[i - 1].clone().sub(P[i]), b = P[i + 1].clone().sub(P[i]), la = a.length(), lb = b.length(); a.normalize(); b.normalize();
    const cut = Math.min(r / Math.tan(a.angleTo(b) / 2), la * 0.49, lb * 0.49), p = P[i].clone().addScaledVector(a, cut), q = P[i].clone().addScaledVector(b, cut), R = cut * Math.tan(a.angleTo(b) / 2);
    const m = a.clone().add(b).normalize().multiplyScalar(R / Math.sin(a.angleTo(b) / 2)).add(P[i]), u = p.clone().sub(m), w = q.clone().sub(m), ang = u.angleTo(w), ax = u.clone().cross(w).normalize();
    if (p.distanceTo(at) > 1e-6) c.add(new THREE.LineCurve3(at, p)); c.add(new Path((t) => u.clone().applyAxisAngle(ax, ang * t).add(m).toArray(), 24)); at = q;
  }
  c.add(new THREE.LineCurve3(at, P.at(-1))); c.arcLengthDivisions = 400; return c;
}

// ---------------------------------------------------------------- edit finished geometry
// A true left hand from a right hand. A negative scale turns instances, batches and baked geometry inside out; this does not.
export function mirrored(source, axis = 'x') {
  const g = source.clone(), k = 'xyz'.indexOf(axis);
  for (const name of ['position', 'normal']) { const at = g.attributes[name]; for (let i = 0; i < at.count; i++) at.setComponent(i, k, -at.getComponent(i, k)); }
  if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]);
  const x = g.index; for (let i = 0; i < x.count; i += 3) { const a = x.getX(i + 1); x.setX(i + 1, x.getX(i + 2)); x.setX(i + 2, a); }
  g.boundingBox = g.boundingSphere = null; return g;
}
// matrix from position, rotation in degrees (XYZ), scale
export const at = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => new Matrix4().compose(new Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx * RAD, ry * RAD, rz * RAD)), new Vector3(s, s, s));
export const placed = (g, m) => g.clone().applyMatrix4(m);
export const lay = (g) => g.rotateX(-Math.PI / 2); // plate thickness from +Z to +Y: a flat part seated on y = 0
// One geometry from several: [geometry, geometry, [geometry, matrix], ...]. Parts that never move apart and share a material.
export const join = (...list) => mergeGeometries(list.map((q) => {
  const g = Array.isArray(q) ? placed(q[0], q[1]) : q.clone(), n = g.attributes.position.count;
  for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'edge'].includes(k)) g.deleteAttribute(k);
  if (!g.index) g.setIndex([...Array(n).keys()]); for (const [k, s] of [['uv', 2], ['edge', 1]]) if (!g.attributes[k]) g.setAttribute(k, new BufferAttribute(new Float32Array(n * s), s)); // three's own shapes have no edge
  return g;
}));

// Split every edge longer than max. The choice depends on the edge alone, so neighbors agree and no crack opens.
export function subdivide(g, max, iterations = 7) {
  const names = Object.keys(g.attributes), D = Object.fromEntries(names.map((n) => [n, { a: Array.from(g.attributes[n].array), s: g.attributes[n].itemSize }]));
  let I = g.index ? Array.from(g.index.array) : [...Array(g.attributes.position.count).keys()]; const P = D.position.a, m2 = max * max;
  for (let it = 0; it < iterations; it++) {
    const mid = new Map(), out = []; let any = false, count = P.length / 3;
    const long = (a, b) => (P[a * 3] - P[b * 3]) ** 2 + (P[a * 3 + 1] - P[b * 3 + 1]) ** 2 + (P[a * 3 + 2] - P[b * 3 + 2]) ** 2 > m2;
    const M = (a, b) => {
      const k = a < b ? a * 4294967 + b : b * 4294967 + a; let i = mid.get(k); if (i !== undefined) return i; i = count++; mid.set(k, i);
      for (const n of names) { const { a: A, s } = D[n]; let l = 0; for (let c = 0; c < s; c++) { const v = (A[a * s + c] + A[b * s + c]) / 2; A.push(v); l += v * v; } if (n === 'normal') { l = Math.sqrt(l) || 1; for (let c = 0; c < 3; c++) A[i * 3 + c] /= l; } }
      return i;
    };
    for (let t = 0; t < I.length; t += 3) {
      const a = I[t], b = I[t + 1], c = I[t + 2], x = long(a, b), y = long(b, c), z = long(c, a), n = x + y + z; if (!n) { out.push(a, b, c); continue; }
      any = true; const p = x && M(a, b), q = y && M(b, c), r = z && M(c, a);
      if (n === 3) out.push(a, p, r, p, b, q, r, q, c, p, q, r);
      else if (n === 1) { if (x) out.push(a, p, c, p, b, c); else if (y) out.push(a, b, q, a, q, c); else out.push(a, b, r, r, b, c); }
      else if (!x) out.push(a, b, q, a, q, r, r, q, c); else if (!y) out.push(b, c, r, b, r, p, p, r, a); else out.push(c, a, p, c, p, q, q, p, b);
    }
    I = out; if (!any) break;
  }
  const o = new BufferGeometry(); for (const n of names) o.setAttribute(n, new BufferAttribute(new Float32Array(D[n].a), D[n].s)); o.setIndex(I); return o;
}
// Cut every triangle at the planes axis = v. Shared edges are cut at the same point, so no crack opens and no useless triangle appears.
export function slice(g, axis, values) {
  const names = Object.keys(g.attributes), D = names.map((n) => ({ n, a: Array.from(g.attributes[n].array), s: g.attributes[n].itemSize })), P = D.find((d) => d.n === 'position').a, k = 'xyz'.indexOf(axis);
  let I = g.index ? Array.from(g.index.array) : [...Array(g.attributes.position.count).keys()], count = P.length / 3;
  for (const v of values) {
    const cut = new Map(), out = [], side = (i) => { const d = P[i * 3 + k] - v; return Math.abs(d) < 1e-7 ? 0 : Math.sign(d); };
    const M = (a, b) => {
      const h = a < b ? a * 4294967 + b : b * 4294967 + a; let i = cut.get(h); if (i !== undefined) return i; i = count++; cut.set(h, i);
      const t = (v - P[a * 3 + k]) / (P[b * 3 + k] - P[a * 3 + k]);
      for (const d of D) { const w = []; for (let c = 0; c < d.s; c++) w.push(d.a[a * d.s + c] * (1 - t) + d.a[b * d.s + c] * t); const l = d.n === 'normal' ? Math.hypot(...w) || 1 : 1; for (const x of w) d.a.push(x / l); }
      return i;
    };
    for (let t = 0; t < I.length; t += 3) {
      let q = [I[t], I[t + 1], I[t + 2]], s = q.map(side); if (Math.max(...s) < 1 || Math.min(...s) > -1) { out.push(...q); continue; }
      const zero = s.indexOf(0), r = zero >= 0 ? zero : s[0] === s[1] ? 2 : s[1] === s[2] ? 0 : 1; // r: the corner on the plane, or alone on its side
      q = [q[r], q[(r + 1) % 3], q[(r + 2) % 3]];
      if (zero >= 0) { const m = M(q[1], q[2]); out.push(q[0], q[1], m, q[0], m, q[2]); } else { const m = M(q[0], q[1]), n = M(q[0], q[2]); out.push(q[0], m, n, m, q[1], q[2], m, q[2], n); }
    }
    I = out;
  }
  const o = new BufferGeometry(); for (const d of D) o.setAttribute(d.n, new BufferAttribute(new Float32Array(d.a), d.s)); o.setIndex(I); return o;
}
// Bend a flat part (XY, thickness +Z) around the Y axis: x becomes arc length at radius R, z the height above it. Name plates, bands, straps, lettering.
export function wrap(g, R, step = Math.sqrt(0.0032 * R)) { // default step: 0.4 mm of flatness error
  g.computeBoundingBox(); const { min, max } = g.boundingBox, n = Math.ceil((max.x - min.x) / step), o = slice(g, 'x', Array.from({ length: n - 1 }, (_, i) => min.x + ((max.x - min.x) * (i + 1)) / n)), P = o.attributes.position, N = o.attributes.normal;
  for (let i = 0; i < P.count; i++) {
    const a = P.getX(i) / R, r = R + P.getZ(i), s = Math.sin(a), c = Math.cos(a), nx = N.getX(i), nz = N.getZ(i);
    P.setXYZ(i, s * r, P.getY(i), c * r); N.setXYZ(i, nx * c + nz * s, N.getY(i), nz * c - nx * s);
  }
  return o;
}

// The same flat part bent onto a limb that curves and tapers: armor, borders, straps, name bands. y runs along the curve and starts at `from` (meters), x goes around, z is the height above the skin.
// radius( t ): the limb, t from 0 to 1. up: where the middle of the part looks. turn: degrees around the limb. flare: meters that the far end stands off, so that it covers the next plate. Keep the width under 6 x radius.
export function onto(g, curve, { radius, from = 0, up = null, turn = 0, flare = 0, step = 0 } = {}) {
  g.computeBoundingBox(); const { min, max } = g.boundingBox, L = curve.getLength(), N = 600, F = framesOn(curve, N, { up }), R = (s) => radius(Math.min(1, Math.max(0, s / L))), len = max.y - min.y, r0 = R(from + len / 2), d = step || Math.min(Math.sqrt(0.0032 * r0), r0 * 0.22), cuts = (a, b, n) => Array.from({ length: Math.max(0, n - 1) }, (_, i) => a + ((b - a) * (i + 1)) / n);
  const o = slice(slice(g, 'x', cuts(min.x, max.x, Math.ceil((max.x - min.x) / d))), 'y', cuts(min.y, max.y, Math.ceil(len / (r0 * 0.35)))), P = o.attributes.position, M = o.attributes.normal, mix = (k, i, q) => F[i][k].clone().lerp(F[i + 1][k], q);
  const place = (x, y, z) => { const s = from + y - min.y, f = Math.min(1, Math.max(0, s / L)) * N, i = Math.min(N - 1, Math.floor(f)), q = f - i, a = x / r0 + turn * RAD, h = R(s) + z + flare * ((y - min.y) / (len || 1)) ** 2; return mix('p', i, q).addScaledVector(mix('n', i, q).normalize(), Math.cos(a) * h).addScaledVector(mix('b', i, q).normalize(), Math.sin(a) * h); };
  const e = r0 * 0.01, v = [0, 1, 2].map(() => new Vector3()), n = new Vector3(), c = new Vector3();
  for (let i = 0; i < P.count; i++) {
    const p = [P.getX(i), P.getY(i), P.getZ(i)]; for (let k = 0; k < 3; k++) { const a = p.slice(), b = p.slice(); a[k] -= e; b[k] += e; v[k].copy(place(...b)).sub(place(...a)); }
    n.set(0, 0, 0); for (let k = 0; k < 3; k++) n.addScaledVector(c.crossVectors(v[(k + 1) % 3], v[(k + 2) % 3]), M.getComponent(i, k)); n.normalize(); const q = place(...p); P.setXYZ(i, q.x, q.y, q.z); M.setXYZ(i, n.x, n.y, n.z); // the normal follows the bend exactly
  }
  o.boundingBox = o.boundingSphere = null; return o;
}

// ---------------------------------------------------------------- wood and other maps with a direction
// Lays the UVs of one part so that the grain of a wood map (drawn along v, as most wood pictures are) follows its length. axis: 'x', 'y', 'z', or null for the longest side. 'curve': the part comes from sweep(), whose u runs along the curve. from: meters, another place on the board for each part.
export function grained(g, axis = null, from = 0) {
  const P = g.attributes.position, U = g.attributes.uv; if (axis === 'curve') { for (let i = 0; i < U.count; i++) U.setXY(i, U.getY(i) + from, U.getX(i)); return g; }
  g.computeBoundingBox(); const s = g.boundingBox.getSize(new Vector3()).toArray(), a = axis ? 'xyz'.indexOf(axis) : s.indexOf(Math.max(...s)), b = (a + 1) % 3, c = (a + 2) % 3; // 0.8: the two sides across the grain share one direction of the map, with no seam and no stretched bevel
  for (let i = 0; i < U.count; i++) U.setXY(i, P.getComponent(i, b) * 0.8 + P.getComponent(i, c) + from * 0.37, P.getComponent(i, a) + from); return g;
}

// ---------------------------------------------------------------- normals for geometry that comes from elsewhere (CSG, ExtrudeGeometry, a generated mesh)
// Weight = area of the whole flat region a triangle belongs to: a cap cut into slivers still wins over its bevel. Returns non-indexed geometry.
export function weightedNormals(source, { crease = 40, cut = 0.2, tol = 1e-5 } = {}) {
  const g = source.index ? source.toNonIndexed() : source.clone(), P = g.attributes.position, nv = P.count, nf = nv / 3, k = 1 / tol;
  const fn = new Float64Array(nf * 3), fa = new Float64Array(nf), key = new Int32Array(nv), map = new Map(), a = new Vector3(), b = new Vector3(), c = new Vector3();
  for (let i = 0; i < nv; i++) { const s = `${Math.round(P.getX(i) * k)},${Math.round(P.getY(i) * k)},${Math.round(P.getZ(i) * k)}`; let d = map.get(s); if (d === undefined) map.set(s, (d = map.size)); key[i] = d; }
  for (let f = 0; f < nf; f++) { a.fromBufferAttribute(P, f * 3); b.fromBufferAttribute(P, f * 3 + 1).sub(a); c.fromBufferAttribute(P, f * 3 + 2).sub(a); a.crossVectors(b, c); const l = a.length(); fa[f] = l / 2; if (l > 0) a.multiplyScalar(1 / l); fn.set([a.x, a.y, a.z], f * 3); }
  const dot = (i, j) => fn[i * 3] * fn[j * 3] + fn[i * 3 + 1] * fn[j * 3 + 1] + fn[i * 3 + 2] * fn[j * 3 + 2];
  const parent = Int32Array.from({ length: nf }, (_, i) => i), find = (x) => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; }, edges = new Map(), W = new Float64Array(nf);
  for (let f = 0; f < nf; f++) for (let e = 0; e < 3; e++) { const u = key[f * 3 + e], v = key[f * 3 + ((e + 1) % 3)], h = Math.min(u, v) * map.size + Math.max(u, v), o = edges.get(h); if (o === undefined) edges.set(h, f); else if (dot(f, o) > 0.99999) parent[find(f)] = find(o); }
  for (let f = 0; f < nf; f++) W[find(f)] += fa[f]; const region = W.map((_, f) => W[find(f)]), near = Array.from({ length: map.size }, () => []);
  for (let i = 0; i < nv; i++) near[key[i]].push((i / 3) | 0);
  const N = new Float32Array(nv * 3), cos = Math.cos(crease * RAD);
  for (let i = 0; i < nv; i++) {
    const f = (i / 3) | 0, L = near[key[i]].filter((o) => fa[o] > 0 && dot(f, o) > cos), top = Math.max(...L.map((o) => region[o])); let x = 0, y = 0, z = 0;
    for (const o of L) if (region[o] >= top * cut) { x += fn[o * 3] * region[o]; y += fn[o * 3 + 1] * region[o]; z += fn[o * 3 + 2] * region[o]; }
    const l = Math.hypot(x, y, z) || 1; N.set([x / l, y / l, z / l], i * 3);
  }
  g.setAttribute('normal', new BufferAttribute(N, 3)); return mergeVertices(g, 1e-6); // indexed again, like every other form
}

// ---------------------------------------------------------------- one id per place. Rounding to a grid is not enough: two copies of a vertex can round to both sides of a border
export function weldIds(P, tol = 1e-5) {
  const n = P.count, id = new Int32Array(n), cell = new Map(), c = tol * 4, X = [], h = (i, j, k) => Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ Math.imul(k, 83492791); let next = 0;
  for (let v = 0; v < n; v++) {
    const x = P.getX(v), y = P.getY(v), z = P.getZ(v), a = [x, y, z].map((q) => Math.floor((q - tol) / c)), b = [x, y, z].map((q) => Math.floor((q + tol) / c)); let hit = -1;
    for (let i = a[0]; i <= b[0] && hit < 0; i++) for (let j = a[1]; j <= b[1] && hit < 0; j++) for (let k = a[2]; k <= b[2] && hit < 0; k++) { const L = cell.get(h(i, j, k)); if (L) for (const q of L) if (Math.abs(X[q * 3] - x) < tol && Math.abs(X[q * 3 + 1] - y) < tol && Math.abs(X[q * 3 + 2] - z) < tol) { hit = q; break; } }
    if (hit < 0) { hit = next++; X.push(x, y, z); const key = h(Math.floor(x / c), Math.floor(y / c), Math.floor(z / c)), L = cell.get(key); if (L) L.push(hit); else cell.set(key, [hit]); } id[v] = hit;
  }
  return id;
}

// ---------------------------------------------------------------- one geometry, checked at build time. open: edges with one face. bad: normals against their face
export function check(g, tol = 1e-5) {
  const P = g.attributes.position, N = g.attributes.normal, X = g.index, n = X ? X.count : P.count, ix = (i) => (X ? X.getX(i) : i), edges = new Map(), id = weldIds(P, tol);
  const a = new Vector3(), b = new Vector3(), c = new Vector3(), m = new Vector3(); let bad = 0, thin = 0, nan = 0, volume = 0, open = 0;
  for (let i = 0; i < n; i += 3) {
    const I = [ix(i), ix(i + 1), ix(i + 2)], K = I.map((v) => id[v]); a.fromBufferAttribute(P, I[0]); b.fromBufferAttribute(P, I[1]); c.fromBufferAttribute(P, I[2]); for (const v of [a, b, c]) if (Number.isNaN(v.x + v.y + v.z)) nan++;
    volume += a.dot(m.crossVectors(b, c)) / 6; b.sub(a); c.sub(a); m.subVectors(c, b); const side = Math.max(b.length(), c.length(), m.length()); a.crossVectors(b, c); const l = a.length(), flat = !(l > side * 5e-5); if (flat) thin++; // under 0.05 mm high: nobody sees it
    for (const q of I) { m.fromBufferAttribute(N, q); if (Number.isNaN(m.x + m.y + m.z)) nan++; if (!flat && m.dot(a) / l < 0.2) bad++; }
    if (K[0] === K[1] || K[1] === K[2] || K[0] === K[2]) continue;
    for (let e = 0; e < 3; e++) { const h = `${K[e]}>${K[(e + 1) % 3]}`; edges.set(h, (edges.get(h) || 0) + 1); }
  }
  for (const [h, q] of edges) { const [u, v] = h.split('>'), r = edges.get(`${v}>${u}`) || 0; if (r < q) open += q - r; }
  return { tris: n / 3, open, bad, thin, nan, volume };
}
