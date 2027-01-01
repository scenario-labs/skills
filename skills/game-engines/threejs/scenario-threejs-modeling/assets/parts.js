// parts.js: named parts made from forms.js. Meters. Small parts stand on y = 0 with their axis along +Y; plates lie in XY with their thickness along +Z.
// Contact rule used everywhere: a seated part sinks SINK into its seat. Two faces in one plane flicker, a gap floats.
import * as THREE from 'three';
import { Build, rect, ngon, disc, arc, fillet, ccw, cw, area, faces, plate, turned, block, sweep, framesOn, Path, at, placed, lay, join, wrap, subdivide } from './forms.js';
const { Vector3, Matrix4, Quaternion } = THREE, PI = Math.PI, RAD = PI / 180;
export const SINK = 0.0003;

// ================================================================ fasteners. d: thread diameter. Proportions of metric hardware
// Hexagon whose corners are cut by a cone, so each side ends in an arc. af: across flats. bore > 0 makes a nut. both: chamfer below too.
export function hex(af, h, { bore = 0, both = false, per = 6, crown = 0.94 } = {}) {
  const g = new Build(), n = per * 6, r = af / 2, rc = r * crown, t = Math.tan(28 * RAD), cn = Math.cos(28 * RAD), sn = Math.sin(28 * RAD), rows = [];
  for (let f = 0; f < 6; f++) for (let k = 0; k <= per; k++) {
    const a = (f * 60 + (k / per) * 60) * RAD, m = (f * 60 + 30) * RAD, R = r / Math.cos(a - m), drop = Math.max(0, R - rc) * t, x = Math.cos(a), z = -Math.sin(a), nx = Math.cos(m), nz = -Math.sin(m), low = both ? drop : 0;
    const e = k === 0 || k === per ? 1 : 0, s = R * a;
    rows.push([g.v(x * R, low, z * R, nx, 0, nz, s, low, 1), g.v(x * R, h * 0.5, z * R, nx, 0, nz, s, h / 2, e), g.v(x * R, h - drop, z * R, nx, 0, nz, s, h - drop, 1),
      g.v(x * R, h - drop, z * R, x * sn, cn, z * sn, s, h - drop, 1), g.v(x * rc, h, z * rc, x * sn, cn, z * sn, s, h, 0.4), g.v(x * rc, h, z * rc, 0, 1, 0, x * rc, z * rc, 0.4),
      g.v(x * R, low, z * R, x * sn, -cn, z * sn, s, 0, 1), g.v(x * rc, 0, z * rc, x * sn, -cn, z * sn, s, 0, 0.4), g.v(x * (both ? rc : R), 0, z * (both ? rc : R), 0, -1, 0, x * r, z * r, 0)]);
  }
  for (let i = 0; i < rows.length - 1; i++) {
    if (i % (per + 1) === per) continue; const A = rows[i], B = rows[i + 1];
    g.quad(A[0], B[0], B[1], A[1]); g.quad(A[1], B[1], B[2], A[2]); if (Math.abs(g.p[A[3] * 3] - g.p[A[4] * 3]) + Math.abs(g.p[A[3] * 3 + 2] - g.p[A[4] * 3 + 2]) > 1e-9) g.quad(A[3], B[3], B[4], A[4]);
    if (both) g.quad(A[7], B[7], B[6], A[6]);
  }
  const ring = (k) => rows.filter((_, i) => i % (per + 1) !== per).map((q) => q[k]);
  for (const [k, y, s] of [[5, h, 1], [8, 0, -1]]) {
    const L = ring(k); if (!bore) { const c = g.v(0, y, 0, 0, s, 0, 0, 0, 0); for (let i = 0; i < n; i++) { const j = (i + 1) % n; if (s > 0) g.tri(L[i], L[j], c); else g.tri(L[j], L[i], c); } continue; }
    const I = L.map((q, i) => { const a = (i / n) * 2 * PI; return g.v(Math.cos(a) * bore, y, -Math.sin(a) * bore, 0, s, 0, Math.cos(a) * bore, Math.sin(a) * bore, 1); });
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; if (s > 0) g.quad(L[i], L[j], I[j], I[i]); else g.quad(L[j], L[i], I[i], I[j]); }
  }
  if (bore) { const W = Array.from({ length: n + 1 }, (_, i) => { const a = (i / n) * 2 * PI, x = Math.cos(a), z = -Math.sin(a); return [g.v(x * bore, 0, z * bore, -x, 0, -z, a * bore, 0, 1), g.v(x * bore, h, z * bore, -x, 0, -z, a * bore, h, 1)]; }); for (let i = 0; i < n; i++) g.quad(W[i + 1][0], W[i][0], W[i][1], W[i + 1][1]); }
  return g.geometry();
}
export const washer = (d, h = 0.2 * d) => turned([[0.54 * d, 0], [1.05 * d, 0], [1.05 * d, h], [0.54 * d, h]], { closed: true, bevel: h * 0.25, bseg: 1 });
export const nut = (d) => hex(1.6 * d, 0.8 * d, { bore: 0.5 * d, both: true });
export const boltHead = (d) => join(turned([[0, 0], [0.76 * d, 0], [0.76 * d, 0.07 * d], [0, 0.07 * d]], { bevel: 0.02 * d, bseg: 1 }), [hex(1.6 * d, 0.6 * d), at(0, 0.05 * d)]);
// Rings, not a helix: nobody sees the difference under 40 px, and it costs a third.
export function rod(d, length, { pitch = 0.17 * d, seg = 20, from = 0 } = {}) {
  const n = Math.max(2, Math.round((length - from) / pitch)), p = [[0, 0], [from ? d / 2 : d * 0.42, 0]]; if (from) p.push([d / 2, from]);
  for (let i = 0; i < n; i++) { const y = from + ((length - from) * (i + 0.5)) / n; p.push([d / 2, y], [d * 0.43, y + (length - from) / n / 2]); } p.push([0, length]);
  return turned(p, { seg, crease: 20 });
}
export const bolt = (d, length) => join([boltHead(d), at(0, 0, 0)], [rod(d, length + SINK * 2, { from: length * 0.35 }), at(0, SINK * 2, 0, 180)]); // head above y = 0, shank below
// Snap head rivet: 1.75 d wide, 0.6 d high. The rim touches the plate at a steep angle, so it casts a line of shadow.
export const rivet = (d, seg = 20) => { const R = 0.875 * d, h = 0.62 * d, s = (R * R + h * h) / (2 * h), p = [[0, -SINK * 3], [R, -SINK * 3], [R, 0]], a0 = Math.asin(Math.min(1, R / s)); for (let i = 1; i <= 5; i++) { const a = a0 * (1 - i / 5); p.push([i === 5 ? 0 : s * Math.sin(a), h - s + s * Math.cos(a)]); } const g = turned(p, { seg, crease: 50 }), P = g.attributes.position, E = g.attributes.edge; for (let i = 0; i < P.count; i++) E.setX(i, Math.max(0, (P.getY(i) / h) * 1.4 - 0.7)); return g; };
// Slotted screw head: a disc under two half discs, so the slot is real
export function screw(d, { slot = 0.22, h = 0.55 } = {}) {
  const R = 0.95 * d, w = (slot * d) / 2, H = h * d, a = Math.asin(w / R) / RAD, half = [...arc(0, 0, R, a, 180 - a, 14)];
  return join(turned([[0, -SINK * 3], [R, -SINK * 3], [R, H * 0.5], [0, H * 0.5]], { seg: 28 }), ...[0, 180].map((q) => [lay(plate(half, { depth: H * 0.55, bevel: 0.05 * d })), at(0, H * 0.45, 0, 0, q)]));
}

// ================================================================ gears. m: module (pitch diameter / teeth). Tooth 0 points to +X, axis +Z, centered on z = 0
export function gearOutline(m, z, { pressure = 20, backlash = 0.05, root = 1.25, tip = 1 } = {}) {
  const rp = (m * z) / 2, rb = rp * Math.cos(pressure * RAD), ra = rp + tip * m, rf = rp - root * m, inv = (a) => Math.tan(a) - a, half = PI / (2 * z) - (backlash * m) / (2 * rp), a0 = half + inv(pressure * RAD), out = [], r0 = Math.max(rb, rf + 0.12 * m);
  for (let i = 0; i < z; i++) {
    const c = (i / z) * 2 * PI, side = []; for (let k = 0; k <= 5; k++) { const r = r0 + ((ra - r0) * k) / 5; side.push([r, a0 - inv(Math.acos(Math.min(1, rb / r)))]); }
    const pt = (r, a) => [Math.cos(a) * r, Math.sin(a) * r], f = side[0][1], g = PI / z - f; // f: half the tooth at the foot of its flank, g: half the gap there. Above 108 teeth the root circle is outside the base circle
    out.push(pt(rf, c - PI / z + g * 0.55), pt(rf, c - f - g * 0.12)); for (const [r, a] of side) out.push(pt(r, c - a)); for (const [r, a] of side.reverse()) out.push(pt(r, c + a)); out.push(pt(rf, c + f + g * 0.12));
  }
  return out;
}
// Rim, thinner web, hub. holes: number of lightening holes in the web. spokes work with a plain ring: pass web 0 and add your own.
export function gear({ m, z, width, bore = 0, hub = 0, hubWidth = width, web = 0, rim = 0, holes = 0, bevel = 0.08 * m, ...tooth }) {
  const o = gearOutline(m, z, tooth), rf = (m * z) / 2 - 1.25 * m, b = bore > 0 ? [disc(bore)] : []; if (!web) return plate(o, { holes: b, depth: width, bevel, center: true, crease: 25 });
  const R = rim || rf - 2 * m, H = hub || bore * 1.8, L = holes ? ring(holes, (R + H) / 2, 0.5).map((q) => disc((R - H) * 0.32, q[0], q[1])) : [];
  return join(plate(o, { holes: [disc(R)], depth: width, bevel, center: true, crease: 25 }), plate(disc(R + bevel * 2), { holes: [disc(H - bevel * 2), ...L], depth: web, bevel: Math.min(bevel, web / 4), center: true }), plate(disc(H), { holes: b, depth: hubWidth, bevel: bevel * 2, center: true }));
}
export const gearDistance = (m, z1, z2) => (m * (z1 + z2)) / 2;
// Angle of a gear with z2 teeth that meshes with a gear of z1 teeth turned by a1. direction: angle of the line from the first axis to the second. Radians.
export const meshAngle = (z1, a1, z2, direction) => { const p = ((direction - a1) * z1) / (2 * PI), f = p - Math.floor(p); return direction + PI - ((0.5 - f) * 2 * PI) / z2 + ((Math.floor(p) * 2 * PI) / z2); };
// Rack along +X, pitch line on y = 0, teeth toward +Y, gap 0 centered on x = 0. A pinion turned by a, above it at y = m * z / 2, needs the rack at rackShift( m, z, a ).
export function rack(m, teeth, width, { body = 2 * m, pressure = 20, backlash = 0.05, bevel = 0.06 * m } = {}) {
  const p = PI * m, t = Math.tan(pressure * RAD), h = p / 4 - (backlash * m) / 2, o = [[-p * 0.5, -1.25 * m - body], [teeth * p - p * 0.5, -1.25 * m - body]], top = [];
  for (let i = 0; i < teeth; i++) { const c = (i + 0.5) * p; top.push([c - h - 1.25 * m * t, -1.25 * m], [c - h + m * t, m], [c + h - m * t, m], [c + h + 1.25 * m * t, -1.25 * m]); }
  o[0][0] = Math.min(o[0][0] + p * 0.2, top[0][0] - 1e-4); o[1][0] = Math.max(o[1][0] - p * 0.2, top.at(-1)[0] + 1e-4); o.push([o[1][0], -1.25 * m], ...top.reverse(), [o[0][0], -1.25 * m]);
  return plate(o, { depth: width, bevel, center: true });
}
export const rackShift = (m, z, a) => ((m * z) / 2) * (a + PI / 2); // tooth 0 pointing down (a = -90 degrees) falls in gap 0

// ================================================================ wheels and knobs, axis +Y
// Rim R, tube radius r, spokes that taper toward the rim, hub [radius, height] with its middle on y = 0, dish: rim above the hub
export function handwheel({ R, r, spokes = 5, hub = [R * 0.2, R * 0.3], bore = 0, dish = 0, curve = 0, flat = 0.7, start = 0 }) {
  const list = [sweep(new Path((t) => [Math.sin(t * 2 * PI) * R, dish, Math.cos(t * 2 * PI) * R]), { section: disc(1, 0, 0, 16), size: r, steps: Math.max(48, Math.round(R * 600)), closed: true })];
  const [hr, hh] = hub, S = sweep(new Path((t) => { const q = hr * 0.8 + t * (R - r * 0.3 - hr * 0.8), a = curve * t * t; return [Math.sin(a) * q, dish * t, Math.cos(a) * q]; }), { section: ngon(16, 1).map((p) => [p[0] * flat, p[1]]), size: (t) => r * (1.25 - 0.45 * t + 0.35 * Math.max(0, t - 0.85) / 0.15), steps: 14, up: new Vector3(0, 1, 0) });
  for (let i = 0; i < spokes; i++) list.push([S, at(0, 0, 0, 0, start + (i * 360) / spokes)]);
  list.push(turned(bore ? [[bore, -hh / 2], [hr, -hh / 2], [hr, hh * 0.2, hr * 0.3], [hr * 0.7, hh / 2], [bore, hh / 2]] : [[0, -hh / 2], [hr, -hh / 2], [hr, hh * 0.2, hr * 0.3], [hr * 0.7, hh / 2], [0, hh / 2]], { closed: bore > 0, bevel: hr * 0.08, bseg: 2 }));
  return join(...list);
}
// Fluted knob or cast rosette: radius swings between R and R - depth
export const knob = (R, h, { flutes = 8, depth = R * 0.16, bore = 0, bevel = Math.min(h * 0.28, (1.25 * R) / flutes) } = {}) => { // a bevel wider than the flutes would fold on itself
  const n = flutes * 10, o = Array.from({ length: n }, (_, i) => { const a = (i / n) * 2 * PI, r = R - depth * (0.5 - 0.5 * Math.cos(a * flutes)) ** 1.6; return [Math.cos(a) * r, Math.sin(a) * r]; });
  return lay(plate(o, { holes: bore ? [disc(bore)] : [], depth: h, bevel, seg: 3, crease: 60 }));
};

// ================================================================ tubes, hoses, cables, chains
// Ribbed hose: the rib is in the geometry, 6 rings per rib. pitch and depth in meters.
export function hose(curve, R, { pitch = R * 0.45, depth = R * 0.12, around = 16 } = {}) {
  const L = curve.getLength(), ribs = Math.round(L / pitch); return sweep(curve, { section: disc(1, 0, 0, around), steps: ribs * 6, size: (t) => R - depth * (0.5 + 0.5 * Math.cos(t * ribs * 2 * PI)) ** 2 });
}
// Hanging cable between two points: length > distance gives the sag, or else it is straight. Slack needs two ends that are not one above the other
export function hanging(a, b, length) {
  const A = new Vector3(...a), B = new Vector3(...b), h = Math.hypot(B.x - A.x, B.z - A.z), v = B.y - A.y; if (length < A.distanceTo(B) * (1 + 1e-6)) return new Path((t) => [A.x + (B.x - A.x) * t, A.y + v * t, A.z + (B.z - A.z) * t]);
  if (h < 1e-4) throw new Error('hanging: one end is right above the other, so the slack would fold onto itself. Move one end aside by the width of the loop, or give the distance as length');
  const k = Math.sqrt(length * length - v * v) / h; let s = Math.min(Math.sqrt(6 * Math.max(1e-9, k - 1)), 2 * Math.log(2 * k)); // both lie above the root
  for (let i = 0; i < 40; i++) s -= (Math.sinh(s) / s - k) / ((s * Math.cosh(s) - Math.sinh(s)) / (s * s)); const c = h / (2 * s), x0 = h / 2 - c * Math.asinh(v / (2 * c * Math.sinh(h / (2 * c)))), y0 = A.y - c * Math.cosh(x0 / c); // catenary
  return new Path((t) => [A.x + (B.x - A.x) * t, y0 + c * Math.cosh((t * h - x0) / c), A.z + (B.z - A.z) * t]);
}
export const link = (r, length, width, steps = 40) => { const w = width / 2 - r, l = length / 2 - w - r; return sweep(new Path((t) => { const p = 2 * PI * w + 4 * l, q = (t % 1) * p; if (q < l) return [w, q, 0]; if (q < l + PI * w) { const a = (q - l) / w; return [Math.cos(a) * w, l + Math.sin(a) * w, 0]; } if (q < 3 * l + PI * w) return [-w, 2 * l + PI * w - q, 0]; if (q < 3 * l + 2 * PI * w) { const a = (q - 3 * l - PI * w) / w; return [-Math.cos(a) * w, -l - Math.sin(a) * w, 0]; } return [w, q - 4 * l - 2 * PI * w, 0]; }), { section: disc(1, 0, 0, 10), size: r, steps, closed: true }); };
// Chain on a curve: every other link turns by 90 degrees. step = inner length of a link
export function chainOn(curve, length, r) {
  const step = length - 2 * r, n = Math.round(curve.getLength() / step), F = framesOn(curve, n * 2), out = []; for (let i = 0; i < n; i++) { const f = F[i * 2 + 1], x = i % 2 ? f.b : f.n; out.push(new Matrix4().makeBasis(x, f.t, new Vector3().crossVectors(x, f.t)).setPosition(f.p)); } return out;
}
export const spring = (R, r, height, turns, steps = turns * 26) => sweep(new Path((t) => { const a = t * turns * 2 * PI; return [Math.cos(a) * R, r + (height - 2 * r) * t, Math.sin(a) * R]; }), { section: disc(1, 0, 0, 10), size: r, steps });
// Saddle over one or several tubes lying on the plane y = 0 along Z. gap: distance between tube centers. Returns the strap, and the seats of its screws.
export function saddle({ r, count = 1, gap = 2 * r, width = 0.03, thick = 0.003, foot = 0.03, lift = r, bevel = 0.0006 }) {
  const X = ((count - 1) * gap) / 2, Ro = r + thick, y = lift, f = X + Ro + foot, k = Math.min(Ro * 0.98, y), o = [[-f, 0], [-X - r, 0], ...arc(-X, y, r, 180, 90, 10).map((p) => p), ...(count > 1 ? arc(X, y, r, 90, 0, 10) : arc(X, y, r, 90, 0, 10)), [X + r, 0], [f, 0], [f, thick], [X + Ro, thick, thick * 0.8], ...arc(X, y, Ro, 0, 90, 10), ...arc(-X, y, Ro, 90, 180, 10), [-X - Ro, thick, thick * 0.8], [-f, thick]];
  const clean = o.filter((p, i) => { const q = o[(i + 1) % o.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-6; });
  return { strap: plate(fillet(clean, 0, { seg: 3 }), { depth: width, bevel, center: true }), seats: [-1, 1].flatMap((s) => (width > 0.035 ? [-0.25, 0.25] : [0]).map((z) => [s * (X + Ro + foot * 0.55), thick, z * width])) };
}

// ================================================================ panels, vents, gauges
// Louvered vent: frame with one opening, blades at an angle, screws at the corners are up to you
export function louver(w, h, { rim = 0.018, depth = 0.012, blades = 6, angle = 35, thick = 0.0016, bevel = 0.0012, corner = 0.008 } = {}) {
  const iw = w - 2 * rim, ih = h - 2 * rim, p = ih / blades, B = block(iw + 0.002, p * 1.12, thick, thick * 0.3), list = [plate(fillet(rect(w, h), corner), { holes: [fillet(rect(iw, ih), corner * 0.3, { seg: 2 })], depth, bevel })];
  for (let i = 0; i < blades; i++) list.push([B, at(0, -ih / 2 + p * (i + 0.5), depth * 0.45, angle)]); return join(...list);
}
// Pressed panel: raised rim, sunk field, one groove line. Returns the geometry and the four screw seats.
export function panel(w, h, { rim = 0.02, depth = 0.008, sink = 0.004, corner = 0.012, bevel = 0.0012 } = {}) {
  const i = rim * 0.5; return { geometry: join(plate(fillet(rect(w, h), corner), { holes: [fillet(rect(w - 2 * rim, h - 2 * rim), corner * 0.6)], depth, bevel }), plate(fillet(rect(w - 2 * rim + 0.004, h - 2 * rim + 0.004), corner * 0.6), { depth: depth - sink, bevel: bevel * 0.5 })), seats: [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [a * (w / 2 - i), b * (h / 2 - i), depth]) };
}
// Dial instrument, face toward +Z, back on z = 0, every piece in its place. Angles in degrees, clockwise from start. label: i => text of a major mark. angle( share ): needle, radians
export function gauge(R, { depth = R * 0.55, start = 225, sweepAngle = 270, major = 6, minor = 5, label = null, unit = '', case: lip = 0.13 } = {}) {
  const r = R * (1 - lip), z = depth * 0.62, marks = [], n = (major - 1) * minor;
  const body = turned([[0, 0], [R * 0.8, 0], [R * 0.92, depth * 0.12], [R * 0.92, depth * 0.6], [R, depth * 0.64], [R, depth, R * 0.07], [r, depth, R * 0.05], [r, z - 0.001], [0, z - 0.001]], { bevel: R * 0.02, bseg: 2 }).rotateX(PI / 2);
  const dir = (k) => (start - (sweepAngle * k) / n) * RAD; for (let k = 0; k <= n; k++) { const a = dir(k), big = k % minor === 0, l = r * (big ? 0.15 : 0.08), w = r * (big ? 0.026 : 0.013), c = r * 0.93 - l / 2; marks.push([flat([{ outline: rect(l, w), holes: [] }]), new Matrix4().makeRotationZ(a).setPosition(Math.cos(a) * c, Math.sin(a) * c, z + 0.0002)]); }
  if (label) for (let i = 0; i < major; i++) { const a = dir(i * minor); marks.push([flat(letters(label(i), { height: r * 0.15, weight: 0.13 })), at(Math.cos(a) * r * 0.62, Math.sin(a) * r * 0.62 - r * 0.075, z + 0.0002)]); } if (unit) marks.push([flat(letters(unit, { height: r * 0.095, weight: 0.13 })), at(0, -r * 0.34, z + 0.0002)]);
  const needle = join(plate(fillet([[-r * 0.24, -r * 0.03], [0, -r * 0.045], [r * 0.8, -r * 0.008], [r * 0.8, r * 0.008], [0, r * 0.045], [-r * 0.24, r * 0.03]], r * 0.006), { depth: r * 0.012, bevel: r * 0.003 }), [turned([[0, 0], [r * 0.09, 0], [r * 0.09, r * 0.04], [0, r * 0.05]], { bevel: r * 0.01 }), at(0, 0, 0, 90)], [turned([[0, -r * 0.05 - 0.0006], [r * 0.035, -r * 0.05 - 0.0006], [r * 0.035, 0.0002], [0, 0.0002]]), at(0, 0, 0, 90)]); // hub, and the spindle that holds it to the dial
  return { body, dial: lay(turned([[0, -0.001], [r - 0.0002, -0.001], [r - 0.0002, 0], [0, 0]])).rotateX(PI).applyMatrix4(at(0, 0, z)), marks: join(...marks), needle: needle.applyMatrix4(at(0, 0, z + r * 0.05)), glass: turned([[0, depth * 0.9], [r, depth * 0.9], [r, depth * 0.93], [0, depth * 0.96]], {}).rotateX(PI / 2), angle: (k) => (start - sweepAngle * k) * RAD };
}

// ================================================================ text without a font file
// Single stroke capitals and digits, the lettering of engraving machines and castings. 'l': polyline, 'a': arc cx cy rx ry from to. Cap height 1.
const F = { A: [0.7, ['l', 0, 0, 0.35, 1, 0.7, 0], ['l', 0.12, 0.33, 0.58, 0.33]], B: [0.62, ['l', 0.36, 0, 0, 0, 0, 1, 0.34, 1], ['a', 0.34, 0.76, 0.22, 0.24, 90, -90], ['l', 0, 0.52, 0.36, 0.52], ['a', 0.36, 0.26, 0.26, 0.26, 90, -90]], C: [0.66, ['a', 0.37, 0.5, 0.37, 0.5, 48, 312]], D: [0.66, ['l', 0.28, 0, 0, 0, 0, 1, 0.28, 1], ['a', 0.28, 0.5, 0.38, 0.5, 90, -90]], E: [0.52, ['l', 0.52, 0, 0, 0, 0, 1, 0.52, 1], ['l', 0, 0.52, 0.44, 0.52]], F: [0.5, ['l', 0, 0, 0, 1, 0.5, 1], ['l', 0, 0.5, 0.42, 0.5]], G: [0.73, ['a', 0.37, 0.5, 0.37, 0.5, 48, 350], ['l', 0.42, 0.46, 0.73, 0.46, 0.73, 0.1]], H: [0.64, ['l', 0, 0, 0, 1], ['l', 0.64, 0, 0.64, 1], ['l', 0, 0.52, 0.64, 0.52]], I: [0, ['l', 0, 0, 0, 1]], J: [0.4, ['l', 0.4, 1, 0.4, 0.22], ['a', 0.2, 0.22, 0.2, 0.22, 0, -170]], K: [0.62, ['l', 0, 0, 0, 1], ['l', 0.58, 1, 0, 0.38], ['l', 0.2, 0.59, 0.62, 0]], L: [0.5, ['l', 0, 1, 0, 0, 0.5, 0]], M: [0.8, ['l', 0, 0, 0, 1, 0.4, 0.28, 0.8, 1, 0.8, 0]], N: [0.66, ['l', 0, 0, 0, 1, 0.66, 0, 0.66, 1]], O: [0.76, ['a', 0.38, 0.5, 0.38, 0.5, 0, 360]], P: [0.6, ['l', 0, 0, 0, 1, 0.34, 1], ['a', 0.34, 0.73, 0.26, 0.27, 90, -90], ['l', 0.34, 0.46, 0, 0.46]], Q: [0.76, ['a', 0.38, 0.5, 0.38, 0.5, 0, 360], ['l', 0.46, 0.26, 0.76, -0.05]], R: [0.62, ['l', 0, 0, 0, 1, 0.34, 1], ['a', 0.34, 0.74, 0.26, 0.26, 90, -90], ['l', 0.34, 0.48, 0, 0.48], ['l', 0.32, 0.48, 0.62, 0]], S: [0.58, ['a', 0.29, 0.755, 0.26, 0.245, 28, 270], ['a', 0.29, 0.255, 0.29, 0.255, 90, -152]], T: [0.62, ['l', 0, 1, 0.62, 1], ['l', 0.31, 1, 0.31, 0]], U: [0.64, ['l', 0, 1, 0, 0.32], ['a', 0.32, 0.32, 0.32, 0.32, 180, 360], ['l', 0.64, 0.32, 0.64, 1]], V: [0.68, ['l', 0, 1, 0.34, 0, 0.68, 1]], W: [0.98, ['l', 0, 1, 0.24, 0, 0.49, 0.8, 0.74, 0, 0.98, 1]], X: [0.62, ['l', 0, 0, 0.62, 1], ['l', 0, 1, 0.62, 0]], Y: [0.62, ['l', 0, 1, 0.31, 0.48, 0.62, 1], ['l', 0.31, 0.48, 0.31, 0]], Z: [0.58, ['l', 0, 1, 0.58, 1, 0, 0, 0.58, 0]],
  0: [0.58, ['a', 0.29, 0.5, 0.29, 0.5, 0, 360]], 1: [0.24, ['l', 0, 0.8, 0.24, 1, 0.24, 0]], 2: [0.56, ['a', 0.28, 0.72, 0.27, 0.28, 165, -32], ['l', 0.509, 0.572, 0, 0, 0.56, 0]], 3: [0.55, ['a', 0.27, 0.76, 0.24, 0.24, 150, -90], ['a', 0.27, 0.26, 0.28, 0.26, 90, -152]], 4: [0.6, ['l', 0.44, 0, 0.44, 1, 0, 0.28, 0.6, 0.28]], 5: [0.55, ['l', 0.5, 1, 0.09, 1, 0.04, 0.52], ['a', 0.27, 0.32, 0.28, 0.32, 142, -145]], 6: [0.55, ['a', 0.28, 0.3, 0.27, 0.3, 0, 360], ['a', 0.56, 0.3, 0.55, 0.7, 100, 180]], 7: [0.54, ['l', 0, 1, 0.54, 1, 0.17, 0]], 8: [0.54, ['a', 0.27, 0.76, 0.23, 0.24, 0, 360], ['a', 0.27, 0.26, 0.27, 0.26, 0, 360]], 9: [0.55, ['a', 0.28, 0.7, 0.27, 0.3, 0, 360], ['a', 0, 0.7, 0.55, 0.7, -80, 0]],
  '.': [0, ['l', 0, 0.02, 0, 0.03]], ',': [0.05, ['l', 0.05, 0.05, 0, -0.14]], '-': [0.32, ['l', 0, 0.46, 0.32, 0.46]], ':': [0, ['l', 0, 0.12, 0, 0.13], ['l', 0, 0.62, 0, 0.63]], '/': [0.4, ['l', 0, -0.05, 0.4, 1.05]], '+': [0.44, ['l', 0, 0.5, 0.44, 0.5], ['l', 0.22, 0.28, 0.22, 0.72]], '°': [0.2, ['a', 0.1, 0.9, 0.1, 0.1, 0, 360]], "'": [0, ['l', 0, 0.8, 0, 1]], ' ': [0.3] };
// Outlines of a line of text: [{ outline, holes }], centered on x, baseline on y = 0. weight: stroke width over cap height. Lower case becomes capitals.
// field: your own sampler (x, y) => positive inside, for any other shape. In a page, canvasLetters() traces any loaded font instead.
export function letters(text, { height = 0.02, weight = 0.14, spacing = 0.2, detail = 34 } = {}) {
  const S = []; let x = 0; for (const ch of String(text).toUpperCase()) { const [w, ...strokes] = F[ch] || F['-']; for (const [k, ...v] of strokes) { const p = []; if (k === 'l') for (let i = 0; i < v.length; i += 2) p.push([x + v[i], v[i + 1]]); else { const n = Math.max(6, Math.ceil(Math.abs(v[5] - v[4]) / 14)); for (let i = 0; i <= n; i++) { const a = (v[4] + ((v[5] - v[4]) * i) / n) * RAD; p.push([x + v[0] + Math.cos(a) * v[2], v[1] + Math.sin(a) * v[3]]); } } for (let i = 0; i < p.length - 1; i++) S.push([...p[i], ...p[i + 1]]); } x += w + spacing + weight * 0.6; }
  const W = x - spacing - weight * 0.6, h = weight / 2, c = 1 / detail, x0 = -h - 2 * c, y0 = -0.2 - h, nx = Math.ceil((W + 2 * h + 4 * c) / c), ny = Math.ceil((1.3 + 2 * h) / c), f = new Float32Array((nx + 1) * (ny + 1)).fill(-1);
  for (const [ax, ay, bx, by] of S) { const dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy || 1e-12, m = h + 3 * c, i0 = Math.max(0, Math.floor((Math.min(ax, bx) - m - x0) / c)), i1 = Math.min(nx, Math.ceil((Math.max(ax, bx) + m - x0) / c)), j0 = Math.max(0, Math.floor((Math.min(ay, by) - m - y0) / c)), j1 = Math.min(ny, Math.ceil((Math.max(ay, by) + m - y0) / c)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const px = x0 + i * c - ax, py = y0 + j * c - ay, t = Math.max(0, Math.min(1, (px * dx + py * dy) / l2)), d = h - Math.hypot(px - dx * t, py - dy * t), k = j * (nx + 1) + i; if (d > f[k]) f[k] = d; } }
  return trace(f, nx + 1, ny + 1, { tolerance: 0.004 / c }).map((s) => ({ outline: s.outline.map((p) => [(x0 + p[0] * c - W / 2) * height, (y0 + p[1] * c) * height]), holes: s.holes.map((H) => H.map((p) => [(x0 + p[0] * c - W / 2) * height, (y0 + p[1] * c) * height])) }));
}
// Any font the page can draw, brand marks included: draw it big, trace its alpha. Load the font first (document.fonts.load).
export function canvasLetters(text, { height = 0.02, font = '700 200px sans-serif', px = 200 } = {}) {
  const cv = document.createElement('canvas'), c = cv.getContext('2d', { willReadFrequently: true }); c.font = font; const m = c.measureText(text), w = Math.ceil(m.width) + 40, h = Math.ceil(px * 1.6); cv.width = w; cv.height = h; c.font = font; c.fillText(text, 20, px * 1.15);
  const d = c.getImageData(0, 0, w, h).data, f = new Float32Array(w * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) f[(h - 1 - y) * w + x] = d[(y * w + x) * 4 + 3] / 255 - 0.5; const cap = c.measureText('H').actualBoundingBoxAscent, k = height / cap, by = h - 1 - px * 1.15;
  return trace(f, w, h, { tolerance: 0.35 }).map((s) => ({ outline: s.outline.map((p) => [(p[0] - w / 2) * k, (p[1] - by) * k]), holes: s.holes.map((H) => H.map((p) => [(p[0] - w / 2) * k, (p[1] - by) * k])) }));
}
// Contours of a sampled field (positive inside), in cells: closed loops, holes given to the shape that contains them
export function trace(f, w, h, { tolerance = 0.2, small = 3 } = {}) {
  const next = new Map(), pts = [], id = new Map(), P = (k, a, b, x0, y0, x1, y1) => { let i = id.get(k); if (i === undefined) { const t = Math.min(0.98, Math.max(0.02, a / (a - b))); id.set(k, (i = pts.push([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t]) - 1)); } return i; };
  for (let y = 0; y < h - 1; y++) for (let x = 0; x < w - 1; x++) {
    const a = f[y * w + x], b = f[y * w + x + 1], c = f[(y + 1) * w + x + 1], d = f[(y + 1) * w + x], code = (a > 0) | ((b > 0) << 1) | ((c > 0) << 2) | ((d > 0) << 3); if (!code || code === 15) continue;
    const S = () => P(`h${x},${y}`, a, b, x, y, x + 1, y), E = () => P(`v${x + 1},${y}`, b, c, x + 1, y, x + 1, y + 1), N = () => P(`h${x},${y + 1}`, d, c, x, y + 1, x + 1, y + 1), W = () => P(`v${x},${y}`, a, d, x, y, x, y + 1), L = (i, j) => next.set(i, j);
    if (code === 1) L(S(), W()); else if (code === 2) L(E(), S()); else if (code === 3) L(E(), W()); else if (code === 4) L(N(), E()); else if (code === 5) { L(S(), E()); L(N(), W()); } else if (code === 6) L(N(), S()); else if (code === 7) L(N(), W()); else if (code === 8) L(W(), N()); else if (code === 9) L(S(), N()); else if (code === 10) { L(E(), N()); L(W(), S()); } else if (code === 11) L(E(), N()); else if (code === 12) L(W(), E()); else if (code === 13) L(S(), E()); else L(W(), S());
  }
  const loops = [], seen = new Set(); for (const s of next.keys()) { if (seen.has(s)) continue; const L = []; let i = s; while (i !== undefined && !seen.has(i)) { seen.add(i); L.push(pts[i]); i = next.get(i); } if (i === s) { const q = simplify(L, tolerance); if (q.length > 2 && Math.abs(area(q)) > small) loops.push(q); } }
  const inside = (p, L) => { let c = false; for (let i = 0, j = L.length - 1; i < L.length; j = i++) if (L[i][1] > p[1] !== L[j][1] > p[1] && p[0] < ((L[j][0] - L[i][0]) * (p[1] - L[i][1])) / (L[j][1] - L[i][1]) + L[i][0]) c = !c; return c; };
  const outer = loops.filter((L) => area(L) > 0).map((L) => ({ outline: L, holes: [] })); for (const H of loops.filter((L) => area(L) < 0)) { const o = outer.filter((s) => inside(H[0], s.outline)).sort((a, b) => area(a.outline) - area(b.outline))[0]; if (o) o.holes.push(H); } return outer;
}
function simplify(L, tol) { // Douglas-Peucker on a closed loop, split at its two far points
  let b = 0, m = 0; L.forEach((p, i) => { const d = Math.hypot(p[0] - L[0][0], p[1] - L[0][1]); if (d > m) { m = d; b = i; } }); const run = (i, j) => { const A = L[i], B = L[j % L.length], l = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1; let k = -1, w = tol; for (let q = i + 1; q < j; q++) { const d = Math.abs((L[q][0] - A[0]) * (B[1] - A[1]) - (L[q][1] - A[1]) * (B[0] - A[0])) / l; if (d > w) { w = d; k = q; } } return k < 0 ? [A] : [...run(i, k), ...run(k, j)]; }; return [...run(0, b), ...run(b, L.length)];
}
export const raised = (shapes, depth, bevel = 0) => join(...shapes.map((s) => plate(s.outline, { holes: s.holes, depth, bevel, crease: 35 })));
// Printed mark: one face, no thickness. Lift it 0.2 mm off its support, or it flickers.
export function flat(shapes) { const g = new Build(); for (const s of shapes) { const o = ccw(s.outline), H = s.holes.map(cw), base = g.p.length / 3; [o, ...H].flat().forEach((p) => g.v(p[0], p[1], 0, 0, 0, 1, p[0], p[1], 0)); for (const f of faces(o, H)) g.tri(base + f[0], base + f[1], base + f[2]); } return g.geometry(); }
// Engraving: the plate is cut through, and a dark filler closes the back `cut` below the face. Islands (the middle of an O) come back as small plates.
export function engraved(outline, shapes, { depth = 0.003, cut = 0.0008, bevel = 0.0004, holes = [], band = 0 } = {}) {
  const face = [plate(outline, { holes: [...holes, ...shapes.map((s) => s.outline)], depth, bevel, band }), ...shapes.flatMap((s) => s.holes.map((h) => plate(h, { depth, bevel: bevel * 0.5 })))]; let x0 = 9, x1 = -9, y0 = 9, y1 = -9; for (const s of shapes) for (const p of s.outline) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
  return { face: join(...face), fill: placed(plate(rect(x1 - x0 + 0.004, y1 - y0 + 0.004), { depth: depth - cut - 0.0004 }), at((x0 + x1) / 2, (y0 + y1) / 2, 0.0004)) };
}

// ================================================================ arrays: they return points or matrices, never meshes
export function ring(n, r, phase = 0) { return Array.from({ length: n }, (_, i) => { const a = ((i + phase) / n) * 2 * PI; return [Math.cos(a) * r, Math.sin(a) * r, a]; }); }
// Matrix that puts a small part (axis +Y) on a point, axis along the normal. turn: degrees around it
export const seat = (p, n, turn = 0, s = 1) => new Matrix4().compose(p.isVector3 ? p : new Vector3(...p), new Quaternion().setFromUnitVectors(new Vector3(0, 1, 0), (n.isVector3 ? n.clone() : new Vector3(...n)).normalize()).multiply(new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), turn * RAD)), new Vector3(s, s, s));
// Seats around a turned body: radius( y ), height y, count, degrees. The normal follows the slope.
export const around = (radius, y, n, { from = 0, span = 360, lift = 0, turn = 0, face = false } = {}) => Array.from({ length: n }, (_, i) => { const a = (from + (span * i) / (span >= 360 ? n : Math.max(1, n - 1))) * RAD, r = typeof radius === 'function' ? radius(y) : radius, d = typeof radius === 'function' ? (radius(y + 1e-4) - radius(y - 1e-4)) / 2e-4 : 0, l = Math.hypot(1, d), N = new Vector3(Math.sin(a) / l, -d / l, Math.cos(a) / l), p = new Vector3(Math.sin(a) * r, y, Math.cos(a) * r).addScaledVector(N, lift); if (!face) return seat(p, N, turn); const x = new Vector3(Math.cos(a), 0, -Math.sin(a)); return new Matrix4().makeBasis(x, new Vector3().crossVectors(N, x), N).setPosition(p); });
// Evenly along a curve. align: the part's +Y follows the tangent, else its +Y follows the frame normal
export const along = (curve, n, { from = 0, to = 1, align = false, up = null } = {}) => { const F = framesOn(curve, 400, { up }); return Array.from({ length: n }, (_, i) => { const f = F[Math.round((from + ((to - from) * i) / Math.max(1, n - 1)) * 400)]; return align ? new Matrix4().makeBasis(f.b, f.t, f.n).setPosition(f.p) : new Matrix4().makeBasis(f.b.clone().negate(), f.n, f.t).setPosition(f.p); }); };
// Scales, suckers, studs or tiles on a limb that bends and tapers. radius( t ): limb. size( t ): part. rows: angles in degrees around the limb, from `up`.
// The step follows the size, so the parts shrink with the limb and never overlap more than `pack` says (1 = touching, 0.7 = overlapping scales).
export function onLimb(curve, { radius, size, rows = [0], pack = 1, stagger = 0.5, from = 0, to = 1, up = null, sink = 0, lean = 0 }) {
  const L = curve.getLength(), F = framesOn(curve, 600, { up }), out = [];
  rows.forEach((deg, k) => { let s = from * L + size(from) * 0.5 * pack + (k % 2) * stagger * size(from) * pack, i = 0; while (s < to * L) { const t = s / L, d = size(t); if (s + d * 0.5 * pack > to * L) break; const f = F[Math.round(t * 600)], a = deg * RAD, N = f.n.clone().multiplyScalar(Math.cos(a)).addScaledVector(f.b, Math.sin(a)), T = f.t.clone(), X = new Vector3().crossVectors(N, T), Q = new Matrix4().makeRotationAxis(X, lean * RAD); N.applyMatrix4(Q); T.applyMatrix4(Q); out.push({ matrix: new Matrix4().makeBasis(X.clone().multiplyScalar(d), N.clone().multiplyScalar(d), T.clone().multiplyScalar(d)).setPosition(f.p.clone().addScaledVector(f.n, Math.cos(a) * (radius(t) - sink)).addScaledVector(f.b, Math.sin(a) * (radius(t) - sink))), t, size: d, row: k, index: i++ }); s += d * pack; } });
  return out; // model the part at diameter 1, +Y away from the limb, +Z toward its tip
}
// Links of a limb that bends and tapers: armor plates, vertebrae, bellows, segments of a tail. length and gap are in radii, so the links shrink with the limb. hollow: the most a limb may turn under one link, radians. Where it turns more, the link gets shorter and its neighbors do not pile up in the hollow.
// Returns { from, to (meters along the curve), r, size, joint, origin, axis, out }. joint: a matrix in the middle of the gap before the link, +Y away from the limb, +Z toward its tip. origin and axis go to Assembly.joint(). out: away from the limb, for the exploded view. The skin of each link: onto( plate( ... ), curve, { radius, from } ).
export function links(curve, { radius, length = 1.7, gap = 0.3, from = 0, to = 1, up = null, hollow = 0.6, min = 0.5 } = {}) {
  const L = curve.getLength(), N = 600, F = framesOn(curve, N, { up }), at = (s) => F[Math.round(Math.min(1, Math.max(0, s / L)) * N)], out = []; let s = from * L;
  const turn = (a, b) => { let k = 0; for (let i = Math.round((a / L) * N); i < Math.min(N, Math.round((b / L) * N)); i++) k += F[i].t.angleTo(F[i + 1].t); return k; };
  while (s < to * L) { const r = radius(s / L), g = r * gap, a = s + g; let l = r * length; while (l > r * min && turn(a, a + l) > hollow) l *= 0.9; if (a + l > to * L) break; const f = at(s + g / 2), m = at(a + l / 2); out.push({ from: a, to: a + l, r: radius((a + l / 2) / L), size: l, joint: new Matrix4().makeBasis(f.b.clone().negate(), f.n, f.t).setPosition(f.p), origin: f.p.toArray(), axis: f.b.toArray(), out: m.n.clone() }); s = a + l; }
  return out;
}

// ================================================================ soft covers
// Padded part: box with a crown on both faces and round corners, its seam cord, both measured. w x h in XY, thickness d along Z. crown: how much the middle rises
export function pad(w, h, d, { crown = 0.3, corner = Math.min(w, h) * 0.18, n = 22, cord = 0.004, sag = 0, power = 2.4 } = {}) {
  const line = fillet(rect(w, h), corner, { seg: 10 }), far = Math.max(w, h) / n, rim = line.flatMap((p, i) => { const q = line[(i + 1) % line.length], k = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / far)); return Array.from({ length: k }, (_, j) => [p[0] + ((q[0] - p[0]) * j) / k, p[1] + ((q[1] - p[1]) * j) / k]); }), g = new Build(), M = rim.length, rings = 14, dip = (x, y) => sag * Math.exp(-((x / (w * 0.32)) ** 2 + (y / (h * 0.32)) ** 2)), edge = (q) => Math.max(0, 1 - q ** 14) ** 0.5, H = (q, x, y) => (d / 2) * edge(q) * (1 - crown + crown * Math.max(0, 1 - Math.abs((2 * x) / w) ** power) * Math.max(0, 1 - Math.abs((2 * y) / h) ** power)), out = []; // the crown follows x and y, not the rings: rings leave a ridge on each diagonal
  const P = (s, j, k) => { const q = 1 - (1 - j / rings) ** 1.7, p = rim[k % M], x = p[0] * q, y = p[1] * q; return new Vector3(x, y, s * H(q, x, y) - (s > 0 ? dip(x, y) * edge(q) : 0)); };
  for (const s of [1, -1]) { const id = []; for (let j = 0; j <= rings; j++) { id.push([]); for (let k = 0; k <= M; k++) { const p = P(s, j, k), a = P(s, Math.min(rings, j + 1), k).sub(P(s, Math.max(0, j - 1), k)), b = P(s, Math.max(1, j), k + 1).sub(P(s, Math.max(1, j), k - 1 + M)), N = j === 0 ? new Vector3(0, 0, s) : a.cross(b).normalize().multiplyScalar(s); id[j].push(g.v(p.x, p.y, p.z, N.x, N.y, N.z, p.x, p.y, j === rings ? 1 : j === rings - 1 ? 0.4 : 0)); } } for (let j = 0; j < rings; j++) for (let k = 0; k < M; k++) { const [A, B, C, D] = [id[j][k], id[j + 1][k], id[j + 1][k + 1], id[j][k + 1]]; if (j === 0) { if (s > 0) g.tri(A, B, C); else g.tri(A, C, B); } else if (s > 0) g.quad(A, B, C, D); else g.quad(D, C, B, A); } } out.push(g.geometry());
  // the seam follows the outline itself: a spline through its points overshoots at the corners and folds the cord
  const L = [0]; for (let i = 0; i < M; i++) { const p = rim[i], q = rim[(i + 1) % M]; L.push(L[i] + Math.hypot(q[0] - p[0], q[1] - p[1])); } const c = new Path((t) => { const l = (((t % 1) + 1) % 1) * L[M]; let i = 0; while (L[i + 1] < l) i++; const u = (l - L[i]) / (L[i + 1] - L[i] || 1), p = rim[i], q = rim[(i + 1) % M]; return [p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, 0]; }, 800);
  return { cover: out[0], cord: sweep(c, { section: disc(1, 0, 0, 10), size: cord, steps: 200, closed: true }) };
}
// A thin shelf needs a deep box (down to the floor, say): a point that falls past the middle of a collider leaves by the wrong side.
// grip: 1 holds where it lies, 0 slides like silk on ice. More than half of a rag must lie on the table or it slides off.
// Cloth that falls and rests: tarpaulin, rag, dust sheet. colliders: functions that push a point out. Runs once at build time, about 0.3 s for 44 x 44.
// r: how far the cloth stays off the sides. On top it lies 0.2 mm above, so that it touches.
const LIE = 0.0002;
export const collide = { floor: (y) => (p) => { if (p.y < y) { p.y = y; return true; } }, box: (min, max, r = 0.004) => (p) => { if (p.x <= min[0] - r || p.x >= max[0] + r || p.y <= min[1] - r || p.y >= max[1] + LIE || p.z <= min[2] - r || p.z >= max[2] + r) return; const d = [p.x - min[0] + r, max[0] + r - p.x, p.y - min[1] + r, max[1] + LIE - p.y, p.z - min[2] + r, max[2] + r - p.z], k = d.indexOf(Math.min(...d)); const a = 'xyz'[k >> 1]; p[a] += k % 2 ? d[k] : -d[k]; return true; }, cylinder: (x, z, R, y0, y1, r = 0.004) => (p) => { const dx = p.x - x, dz = p.z - z, l = Math.hypot(dx, dz) || 1e-6; if (l >= R + r || p.y <= y0 - r || p.y >= y1 + LIE) return; if (y1 + LIE - p.y < R + r - l) p.y = y1 + LIE; else { p.x = x + (dx / l) * (R + r); p.z = z + (dz / l) * (R + r); } return true; } };
export function drape(w, h, { origin = [0, 1, 0], turn = 0, cells = 40, colliders = [], steps = 420, thick = 0.0016, pins = [], stiff = 0.35, grip = 0.96, seed = 1 } = {}) {
  const nx = Math.max(8, Math.round((cells * w) / Math.max(w, h))), ny = Math.max(8, Math.round((cells * h) / Math.max(w, h))), id = (i, j) => j * (nx + 1) + i, P = [], Q = [], fix = new Set(), sx = w / nx, sy = h / ny, c = Math.cos(turn * RAD), s = Math.sin(turn * RAD); let r = seed; const rnd = () => ((r = (r * 16807) % 2147483647) / 2147483647 - 0.5) * 0.004;
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const x = -w / 2 + i * sx, z = -h / 2 + j * sy, p = new Vector3(origin[0] + x * c - z * s, origin[1] + rnd(), origin[2] + x * s + z * c); P.push(p); Q.push(p.clone()); } for (const [u, v] of pins) fix.add(id(Math.round(u * nx), Math.round(v * ny)));
  const E = [], add = (a, b, k) => E.push([a, b, P[a].distanceTo(P[b]), k]); for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { if (i < nx) add(id(i, j), id(i + 1, j), 1); if (j < ny) add(id(i, j), id(i, j + 1), 1); if (i < nx && j < ny) { add(id(i, j), id(i + 1, j + 1), 0.6); add(id(i + 1, j), id(i, j + 1), 0.6); } if (i < nx - 1) add(id(i, j), id(i + 2, j), stiff); if (j < ny - 1) add(id(i, j), id(i, j + 2), stiff); }
  const reach = [...fix].map((k) => [k, P.map((p) => p.distanceTo(P[k]) * 1.01)]); // no point gets further from a pin than the cloth allows: without it a pinned cloth hangs like rubber
  const d = new Vector3(), g = 9.81 / 3600; for (let it = 0; it < steps; it++) { const late = it > steps * 0.7, damp = late ? 0.9 : 0.985, G = late ? g * 0.05 : g, hold = late ? grip * 0.5 : grip; // the last third with little weight lets the threads go back to their length
    P.forEach((p, i) => { if (fix.has(i)) return; d.subVectors(p, Q[i]).multiplyScalar(damp); Q[i].copy(p); p.add(d); p.y -= G; }); for (let q = 0; q < 5; q++) { for (const [a, b, L, k] of E) { d.subVectors(P[b], P[a]); const l = d.length() || 1e-9; const A = fix.has(a) ? 0 : 1, B = fix.has(b) ? 0 : 1; if (!A && !B) continue; d.multiplyScalar((((l - L) / l) * k) / (A + B)); if (A) P[a].add(d); if (B) P[b].sub(d); } for (const [k, R] of reach) P.forEach((p, i) => { const l = p.distanceTo(P[k]); if (l > R[i]) p.sub(P[k]).multiplyScalar(R[i] / l).add(P[k]); }); P.forEach((p, i) => { for (const f of colliders) if (f(p)) Q[i].lerp(p, hold); }); } }
  const long = E.map(([a, b, L]) => P[a].distanceTo(P[b]) / L).sort((a, b) => a - b), stretch = long[Math.floor(long.length * 0.99)]; // userData.stretch: over 1.1 it reads as rubber, so more cells per meter or fewer pins
  for (let k = 0; k < 2; k++) { const S = P.map((p) => p.clone()); P.forEach((p, q) => { const i = q % (nx + 1), j = (q / (nx + 1)) | 0; if (i > 0 && j > 0 && i < nx && j < ny && !fix.has(q)) p.lerp(S[q - 1].clone().add(S[q + 1]).add(S[q - nx - 1]).add(S[q + nx + 1]).multiplyScalar(0.25), 0.4); }); } // folds sharper than a cell read as creases in paper
  const N = P.map(() => new Vector3()), f = new Vector3(); for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) for (const t of [[id(i, j), id(i, j + 1), id(i + 1, j + 1)], [id(i, j), id(i + 1, j + 1), id(i + 1, j)]]) { f.subVectors(P[t[1]], P[t[0]]).cross(d.subVectors(P[t[2]], P[t[0]])); for (const v of t) N[v].add(f); } N.forEach((v) => v.normalize()); const b = new Build(), side = (k) => P.map((p, q) => { const i = q % (nx + 1), j = (q / (nx + 1)) | 0, m = N[q], e = i === 0 || j === 0 || i === nx || j === ny ? 1 : 0; return b.v(p.x + m.x * thick * k, p.y + m.y * thick * k, p.z + m.z * thick * k, m.x * (k ? 1 : -1), m.y * (k ? 1 : -1), m.z * (k ? 1 : -1), i * sx, j * sy, e); }), T = side(1), U = side(0);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const [A, B, C, D] = [id(i, j), id(i + 1, j), id(i + 1, j + 1), id(i, j + 1)]; b.quad(T[A], T[D], T[C], T[B]); b.quad(U[A], U[B], U[C], U[D]); }
  const hem = (a, q) => { const m = P[q].clone().sub(P[a]).cross(N[a]).negate().normalize(), v = (k, u) => b.v(P[k].x + N[k].x * thick * u, P[k].y + N[k].y * thick * u, P[k].z + N[k].z * thick * u, m.x, m.y, m.z, 0, 0, 1); b.quad(v(a, 1), v(q, 1), v(q, 0), v(a, 0)); }; for (let i = 0; i < nx; i++) { hem(id(i, 0), id(i + 1, 0)); hem(id(i + 1, ny), id(i, ny)); } for (let j = 0; j < ny; j++) { hem(id(0, j + 1), id(0, j)); hem(id(nx, j), id(nx, j + 1)); } const out = b.geometry(); out.userData.stretch = stretch; return out;
}
export { wrap, subdivide };

// ================================================================ openings in a round shell, and what stands on them
// Outline of a round branch of radius r on a shell of radius R, unrolled: feed it as a hole to plate(), then wrap( plate, R ). x0: arc position, y0: height
export const shellHole = (r, R, x0 = 0, y0 = 0, n = 72) => Array.from({ length: n }, (_, i) => { const a = (i / n) * 2 * PI; return [x0 + R * Math.asin((Math.cos(a) * r) / R), y0 + Math.sin(a) * r]; });
// Short pipe that stands on a round shell, axis +Z, its foot cut to the shell. r: outer radius, bore: inner, R: shell radius (axis = Y), top: height of its flat end from the shell axis
export function branch(r, bore, R, top, { sink = 0.004, seg = 72, bevel = 0.0015 } = {}) {
  const g = new Build(), foot = (a, q) => Math.sqrt(R * R - (Math.cos(a) * q) ** 2) - sink, col = [];
  for (let i = 0; i <= seg; i++) {
    const a = (i / seg) * 2 * PI, c = Math.cos(a), s = Math.sin(a), P = (q, z, nr, nz, e) => g.v(c * q, s * q, z, c * nr, s * nr, nz, a * q, z, e), zo = foot(a, r), zi = foot(a, bore);
    col.push([P(r, zo, 1, 0, 0), P(r, top - bevel, 1, 0, 1), P(r - bevel, top, 0, 1, 1), P(bore + bevel, top, 0, 1, 1), P(bore, top - bevel, -1, 0, 1), P(bore, zi, -1, 0, 0), P(bore, zi, 0, -1, 0), P(r, zo, 0, -1, 0)]);
  }
  for (let i = 0; i < seg; i++) for (const [a, b] of [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [6, 7]]) g.quad(col[i][a], col[i + 1][a], col[i + 1][b], col[i][b]); return g.geometry();
}
// Curve where that pipe meets the shell: the path of its weld
export const branchSeam = (r, R) => new Path((t) => { const a = t * 2 * PI, x = Math.cos(a) * r; return [x, Math.sin(a) * r, Math.sqrt(R * R - x * x)]; });
// Weld bead: a string of overlapping puddles. step: length of one puddle
export const weld = (curve, r, { step = r * 1.3, closed = true, around = 8 } = {}) => { const n = Math.max(8, Math.round(curve.getLength() / step)); return sweep(curve, { section: disc(1, 0, 0, around), size: (t) => r * (0.92 + 0.1 * Math.abs(Math.sin(t * n * PI)) + 0.05 * Math.sin(t * 28 * PI)), steps: n * 4, closed }); };

// ---------------------------------------------------------------- ends of a tube that touch nothing: [] is right, 0 is the start of the curve, 1 its end
// curve: the axis of the tube, in the space of the scene. r: its radius. others: closed meshes, without the tube itself. An end is held when a surface lies within 2 r ahead of it, or when it is inside a solid.
export function looseEnds(curve, r, others) {
  const ray = new THREE.Raycaster(), keep = new Map(), list = [].concat(others);
  for (const o of list) { o.updateWorldMatrix(true, true); o.traverse((q) => { if (q.isMesh) for (const m of [].concat(q.material)) if (!keep.has(m)) { keep.set(m, m.side); m.side = THREE.DoubleSide; } }); }
  const loose = [0, 1].filter((t) => {
    const d = curve.getTangentAt(t).multiplyScalar(t ? 1 : -1).normalize(); ray.set(curve.getPointAt(t).addScaledVector(d, -r), d);
    const hits = ray.intersectObjects(list, true), n = new Map(); if (hits.length && hits[0].distance <= 3 * r) return false;
    for (const h of hits) { const k = h.object.uuid + (h.instanceId ?? ''); n.set(k, (n.get(k) ?? 0) + 1); } return ![...n.values()].some((c) => c % 2);
  });
  for (const [m, side] of keep) m.side = side; return loose;
}
