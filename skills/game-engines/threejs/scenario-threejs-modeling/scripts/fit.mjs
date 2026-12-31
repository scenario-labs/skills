// fit.mjs: the camera of a picture and the free sizes of its subject, from points you can name in both. No library.
// Input JSON: { image: [w, h], crop?: { full: [w, h], offset: [x, y] }, known: { R: 0.65 }, params: { Yu: [start, spread], ... },
//   points: { "front rivet": { px: [x, y], at: ["0", "Yu", "R"] }, "right edge": { px: [...], at: "side( R, 1, Yu )", weight?: 1, witness?: true } },
//   lens?: 26, fov?: [min, max], roll?: true | false, k1?: true | false | number }
// lens: focal length in 35 mm terms of a real photo (model.mjs lens PHOTO). It sets fov, frees the roll, and frees the bend of the lens from 10 points on.
// fov: range of the VERTICAL angle, degrees. roll: without lens and without roll, the picture is taken as level, unless a tilt explains the misses. k1: x' = x ( 1 + k1 r2 ), x and r in units of the focal length.
// witness: left out of the solve, its miss is the proof that the camera is right.
// at: three expressions, or one that returns [x, y, z]. Helpers: sin, cos (degrees), cyl( radius, degrees from +Z toward +X, y ),
// side( radius, 1 | -1, y ): where a vertical cylinder or a horizontal circle around the Y axis meets its outline, right or left as seen.
const D = Math.PI / 180;

// Vertical angle of a photo, from the 35 mm focal length and the size of the picture as it is displayed. The equivalence is on the diagonal, 43.27 mm
export const fovOf = (mm35, [w, h]) => (2 * Math.atan((h / 2) * (43.267 / (mm35 * Math.hypot(w, h))))) / D;

export function project(cam, X, [w, h], k1 = 0) { // cam: [px, py, pz, yaw, pitch, roll, fov]
  const [px, py, pz, yaw, pitch, roll, fov] = cam, f = h / 2 / Math.tan((fov * D) / 2), dx = X[0] - px, dy = X[1] - py, dz = X[2] - pz;
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll);
  const r = dx * cy - dz * sy, d = -dx * sy - dz * cy, depth = d * cp + dy * sp, u = dy * cp - d * sp; // yaw 0 looks along -Z
  const a = (r * cr + u * sr) / depth, b = (u * cr - r * sr) / depth, s = 1 + k1 * (a * a + b * b); return [w / 2 + f * a * s, h / 2 - f * b * s, depth];
}
function solve(A, b) {
  const n = b.length;
  for (let i = 0; i < n; i++) {
    let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(A[k][i]) > Math.abs(A[p][i])) p = k;
    [A[i], A[p]] = [A[p], A[i]]; [b[i], b[p]] = [b[p], b[i]];
    for (let k = i + 1; k < n; k++) { const m = A[k][i] / A[i][i]; for (let j = i; j < n; j++) A[k][j] -= m * A[i][j]; b[k] -= m * b[i]; }
  }
  const x = new Array(n); for (let i = n - 1; i >= 0; i--) { let s = b[i]; for (let j = i + 1; j < n; j++) s -= A[i][j] * x[j]; x[i] = s / A[i][i]; } return x;
}

export function fit(job, { log } = {}) {
  const crop = job.crop, size = crop ? crop.full : job.image, off = crop ? crop.offset : [0, 0], keys = Object.keys(job.params || {}), known = job.known || {}, names = Object.keys(job.points), R = (v, n = 4) => +v.toFixed(n);
  const seen = job.lens ? fovOf(job.lens, size) : null, [f0, f1] = job.fov || (seen ? [seen - 5, seen + 5] : [8, 75]); if (!(f0 < f1)) throw new Error(`fov is a range [ min, max ] of the vertical angle in degrees, not ${JSON.stringify(job.fov)}`);
  const lib = 'const sin = (a) => Math.sin(a * Math.PI / 180), cos = (a) => Math.cos(a * Math.PI / 180), cyl = (r, a, y) => [r * sin(a), y, r * cos(a)], side = (r, s, y) => { const d = Math.hypot(camX, camZ), a = Math.atan2(camX, camZ) + s * Math.acos(Math.min(0.999, r / d)); return [r * Math.sin(a), y, r * Math.cos(a)]; };';
  const make = (at) => new Function('camX', 'camZ', ...Object.keys(known), ...keys, `${lib} return ${Array.isArray(at) ? `[${at.join(',')}]` : at};`);
  const all = names.map((n) => ({ n, px: job.points[n].px.map((v, i) => v + off[i]), w: job.points[n].weight ?? 1, f: make(job.points[n].at) })), held = all.filter((p) => job.points[p.n].witness || !p.w), P = all.filter((p) => !held.includes(p)); if (P.length < 4) throw new Error(`${P.length} points to solve with. Take 8 or more`);
  const unit = Math.max(...size) / 600, K = 7 + keys.length, where = (p, q) => p.f(q[0], q[2], ...Object.values(known), ...q.slice(7, K)), shot = (p, q) => project(q, where(p, q), size, q[K]); // q: camera, free sizes, k1
  const cost = (r) => r.reduce((s, x) => s + x * x, 0), start = keys.map((k) => job.params[k][0]), bent = typeof job.k1 === 'number' ? job.k1 : 0;
  // free: what may move besides place, direction, angle and sizes. drop: a point left out
  const descend = (q, { roll, k1 }, drop = null) => {
    const move = q.map((_, i) => i).filter((i) => (i !== 5 || roll) && (i !== K || k1)), residual = (z) => {
      const r = []; for (const p of P) { if (p === drop) continue; const s = shot(p, z); if (!(s[2] > 0)) { r.push(1e3, 1e3); continue; } r.push(((s[0] - p.px[0]) / unit) * p.w, ((s[1] - p.px[1]) / unit) * p.w); }
      keys.forEach((k, i) => r.push(((z[7 + i] - job.params[k][0]) / job.params[k][1]) * 0.3)); // weak pull toward the first guess
      r.push(z[5] * 20, (z[K] - bent) * 6, seen && !job.fov ? (z[6] - seen) * 0.1 : 0, z[6] < f0 ? (f0 - z[6]) * 50 : z[6] > f1 ? (z[6] - f1) * 50 : 0); return r;
    };
    let r = residual(q), c = cost(r), lam = 1;
    for (let it = 0; it < 300 && lam < 1e9; it++) {
      const J = move.map((i) => { const h = 1e-5 * Math.max(1, Math.abs(q[i])), z = q.slice(); z[i] += h; return residual(z).map((x, k) => (x - r[k]) / h); });
      const A = J.map((ri, i) => J.map((rj, j) => ri.reduce((s, x, k) => s + x * rj[k], 0) * (i === j ? 1 + lam : 1) + (i === j ? 1e-9 : 0))), g = J.map((row) => -row.reduce((s, x, k) => s + x * r[k], 0));
      const d = solve(A, g), z = q.slice(); move.forEach((i, k) => { z[i] += d[k]; }); const rz = residual(z), cz = cost(rz);
      if (cz < c) { const small = c - cz < 1e-10 * c; q = z; r = rz; c = cz; lam *= 0.4; if (small) break; } else lam *= 3;
    } return { c, q };
  };
  const misses = (q, drop = null) => P.filter((p) => p !== drop).map((p) => { const s = shot(p, q); return Math.hypot(s[0] - p.px[0], s[1] - p.px[1]); }), worst = (q, drop) => Math.max(...misses(q, drop));

  const mid = [0, 0, 0]; let extent = 0;
  for (const p of P) { const X = p.f(0, 10, ...Object.values(known), ...start); for (let i = 0; i < 3; i++) mid[i] += X[i] / P.length; } // rough center, camera guessed in front
  for (const p of P) { const X = p.f(0, 10, ...Object.values(known), ...start); extent = Math.max(extent, Math.hypot(X[0] - mid[0], X[1] - mid[1], X[2] - mid[2])); }
  const box = [0, 1].map((i) => Math.max(...P.map((p) => p.px[i])) - Math.min(...P.map((p) => p.px[i]))), span = Math.max(...box) / size[1], free = { roll: job.roll ?? !!seen, k1: job.k1 === undefined ? !!seen && P.length >= 10 : job.k1 === true };
  const angles = seen && !job.fov ? [seen] : [...new Set([(f0 + f1) / 2, ...[15, 35, 55, 80].filter((v) => v > f0 && v < f1)])]; let best = null;
  for (const yaw0 of job.yaw || [0, -45, 45, 90, -90, 180]) for (const el of [5, 30]) for (const fv of angles) {
    const dist = (2 * extent) / (span * 2 * Math.tan((fv * D) / 2)), a = yaw0 * D, e = el * D, r = descend([mid[0] + Math.sin(a) * Math.cos(e) * dist, mid[1] + Math.sin(e) * dist, mid[2] + Math.cos(a) * Math.cos(e) * dist, a, -e, 0, fv, ...start, bent], { roll: free.roll, k1: false });
    if (log) log(`start yaw ${yaw0} fov ${fv.toFixed(0)}: cost ${r.c.toFixed(2)}`); if (Number.isFinite(r.c) && (!best || r.c < best.c)) best = r;
  }
  if (!best) throw new Error('no camera sees all the points: check the signs of "at" (world z is minus the y of a plan) and the first guesses');
  if (free.k1) best = descend(best.q, free);

  // What explains a miss. A tilt nobody mentioned is taken into the answer when it halves the misses; the rest is only said
  const limit = 0.001 * size[0], notes = [], w0 = worst(best.q), share = (v) => `${((100 * v) / size[0]).toFixed(2)}% of the width`;
  if (w0 > limit && P.length >= 6) {
    if (job.roll === undefined && !free.roll) { const r = descend(best.q, { ...free, roll: true }); if (worst(r.q) < w0 * 0.5) { best = r; free.roll = true; notes.push(`tilted by ${(r.q[5] / D).toFixed(2)} degrees: with the roll free the worst miss falls from ${share(w0)} to ${share(worst(r.q))}`); } }
    const w1 = worst(best.q); if (w1 > limit) {
      const tries = [...(free.roll ? [] : [['a tilt: set "roll": true', descend(best.q, { ...free, roll: true }).q, null]]), ...(free.k1 || P.length < 10 ? [] : [['a bent lens: set "k1": true', descend(best.q, { ...free, k1: true }).q, null]]), ...(P.length < 7 ? [] : P.map((p) => [`the point "${p.n}": read it again`, descend(best.q, free, p).q, p]))].map(([t, q, p]) => [t, worst(q, p)]).sort((a, b) => a[1] - b[1]);
      const good = tries.filter((t) => t[1] < w1 * 0.5 && t[1] < Math.max(limit, tries[0][1] * 1.5)).slice(0, 4);
      notes.push(good.length ? `worst miss ${share(w1)}. ${good.length > 1 ? 'Any one of these explains it' : 'Best explained by'}: ${good.map((t) => t[0]).join('; ')} (then ${share(good[0][1])})` : `worst miss ${share(w1)}, and no single cause explains it: a crop, several wrong points, or a wrong idea of the shape`);
    }
  }
  if (Math.min(best.q[6] - f0, f1 - best.q[6]) < 0.05) notes.push(`the angle stopped at the border of its range, ${best.q[6].toFixed(1)} degrees: widen "fov", or give "lens"`);

  const q = best.q, fw = [-Math.sin(q[3]) * Math.cos(q[4]), Math.sin(q[4]), -Math.cos(q[3]) * Math.cos(q[4])], reach = Math.hypot(q[0] - mid[0], q[1] - mid[1], q[2] - mid[2]);
  const cr = Math.cos(q[5]), sr = Math.sin(q[5]), up = [cr * Math.sin(q[4]) * Math.sin(q[3]) - sr * Math.cos(q[3]), cr * Math.cos(q[4]), cr * Math.sin(q[4]) * Math.cos(q[3]) + sr * Math.sin(q[3])]; // the roll, as camera.up
  const at = Object.fromEntries(all.map((p) => [p.n, shot(p, q).slice(0, 2).map((v) => R(v, 1))])), E = misses(q), top = Math.max(...E), missOf = (p) => { const s = shot(p, q); return Math.hypot(s[0] - p.px[0], s[1] - p.px[1]); };
  return {
    camera: { position: q.slice(0, 3).map((v) => R(v)), target: q.slice(0, 3).map((v, i) => R(v + fw[i] * reach)), up: up.map((v) => R(v, 5)), fov: R(q[6], 3), aspect: R(size[0] / size[1]), ...(crop ? { viewOffset: [...crop.full, ...crop.offset, ...job.image] } : {}), ...(free.roll ? { roll: R(q[5] / D, 3) } : {}), ...(q[K] ? { k1: R(q[K], 4) } : {}) },
    sizes: Object.fromEntries(keys.map((k, i) => [k, R(q[7 + i])])), worstPx: R(top, 1), meanPx: R(E.reduce((a, b) => a + b, 0) / E.length, 1), worstShare: R(top / size[0], 5), ...(held.length ? { witness: Object.fromEntries(held.map((p) => [p.n, R(missOf(p), 1)])), witnessShare: R(Math.max(...held.map(missOf)) / size[0], 5) } : {}), ...(notes.length ? { notes } : {}), error: Object.fromEntries(all.map((p) => [p.n, R(missOf(p), 1)])), at,
  };
}
