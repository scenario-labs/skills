// survey.js: from the client's documents to numbers one can defend. A plan that is turned, stretched or photographed, dimensions that disagree, the sun of the place, the camera of a photo, a measure on screen.
// No library. Plan: [ x, y ] in meters, y up the page. World: x, height, -y. Pixels: from the top left of the picture, y down.
const RAD = Math.PI / 180, hyp = Math.hypot;

function gauss(A, b) { // least squares through the normal equations, on rows [ ...coefficients ]
  const n = A[0].length, N = Array.from({ length: n }, (_, i) => Array.from({ length: n + 1 }, (_, j) => A.reduce((s, r, k) => s + r[i] * (j < n ? r[j] : b[k]), 0)));
  for (let i = 0; i < n; i++) { let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(N[k][i]) > Math.abs(N[p][i])) p = k; [N[i], N[p]] = [N[p], N[i]]; if (Math.abs(N[i][i]) < 1e-12) return null; for (let k = 0; k < n; k++) if (k !== i) { const m = N[k][i] / N[i][i]; for (let j = i; j <= n; j++) N[k][j] -= m * N[i][j]; } }
  return N.map((r, i) => r[n] / r[i]);
}

// ---------------------------------------------------------------- pixels of a plan to meters
// pairs: [ { px: [ x, y ], m: [ x, y ] }, ... ] points whose place is printed: corners of the outer rectangle, axes.
// 2 pairs: one scale and a turn, for a flat scan. 3: x and y apart, for a stretched or skewed one. 4 or more: perspective, for a photo of a sheet. kind: 'scan' keeps 4 or more pairs flat.
// Returns to( [ x, y ] ) -> meters. to.misses: millimeters per pair. to.check( [ { name, a, b, m } ] ): every printed dimension against the pixels, and what the misses look like.
export function planMap(pairs, { kind = pairs.length >= 4 ? 'photo' : 'scan' } = {}) {
  if (pairs.length < 2) throw new Error('planMap needs two points or more whose place is printed on the plan');
  const c = [0, 1].map((i) => pairs.reduce((s, p) => s + p.px[i], 0) / pairs.length), k = 1 / Math.max(...pairs.map((p) => hyp(p.px[0] - c[0], p.px[1] - c[1]))), U = pairs.map((p) => [(p.px[0] - c[0]) * k, (p.px[1] - c[1]) * k]), M = pairs.map((p) => p.m); let h;
  if (pairs.length === 2) { const q = gauss(U.flatMap(([u, v]) => [[u, v, 1, 0], [-v, u, 0, 1]]), M.flat()); h = q && [q[0], q[1], q[2], q[1], -q[0], q[3], 0, 0]; } // y turned: pixels go down, the plan goes up
  else if (pairs.length === 3 || kind === 'scan') { const x = gauss(U.map(([u, v]) => [u, v, 1]), M.map((m) => m[0])), y = gauss(U.map(([u, v]) => [u, v, 1]), M.map((m) => m[1])); h = x && y && [...x, ...y, 0, 0]; }
  else { h = gauss(U.flatMap(([u, v], i) => [[u, v, 1, 0, 0, 0, -u * M[i][0], -v * M[i][0]], [0, 0, 0, u, v, 1, -u * M[i][1], -v * M[i][1]]]), M.flat()); }
  if (!h) throw new Error('planMap: the points lie on one line. Take corners of a rectangle');
  if (h[0] * (h[4] - h[5] * h[7]) - h[1] * (h[3] - h[5] * h[6]) + h[2] * (h[3] * h[7] - h[4] * h[6]) > 0) throw new Error('planMap: this plan would come out mirrored. Pixels go down the page, plan y goes up: the lowest point on the page has the smallest y');
  const to = ([x, y]) => { const u = (x - c[0]) * k, v = (y - c[1]) * k, w = h[6] * u + h[7] * v + 1; return [(h[0] * u + h[1] * v + h[2]) / w, (h[3] * u + h[4] * v + h[5]) / w]; };
  to.misses = pairs.map((p) => { const q = to(p.px); return +(hyp(q[0] - p.m[0], q[1] - p.m[1]) * 1000).toFixed(1); });
  to.check = (dims, { limit = 0.01 } = {}) => {
    const rows = dims.map((d) => { const a = to(d.a), b = to(d.b), read = hyp(b[0] - a[0], b[1] - a[1]); return { name: d.name, printed: d.m, read: +read.toFixed(3), off: Math.round((d.m - read) * 1000), ratio: d.m / read, axis: Math.abs(b[0] - a[0]) > Math.abs(b[1] - a[1]) ? 'x' : 'y' }; }), mid = (l) => { const s = l.map((r) => r.ratio).sort((p, q) => p - q); return s.length ? s[s.length >> 1] : null; };
    const X = mid(rows.filter((r) => r.axis === 'x')), Y = mid(rows.filter((r) => r.axis === 'y')); // the usual ratio of each direction, then who leaves it
    const wrong = rows.filter((r) => Math.abs(r.ratio / (r.axis === 'x' ? X : Y) - 1) > limit), stretched = X && Y && Math.abs(X / Y - 1) > limit * 0.5; for (const r of rows) r.ratio = +r.ratio.toFixed(4);
    return { rows, wrong: wrong.map((r) => r.name), verdict: [stretched ? `stretched: x ${X.toFixed(4)}, y ${Y.toFixed(4)}. Give three pairs or more` : null, wrong.length ? `out of line with the others: ${wrong.map((r) => `${r.name}, printed ${r.printed}, read ${r.read}`).join('; ')}` : null].filter(Boolean).join('. ') || 'consistent' };
  }; return to;
}

// ---------------------------------------------------------------- dimensions that disagree
// dims: [ { name, from: 'west outer', to: 'west inner', m: 0.35, by: 'plan' } ], along ONE direction, between named faces. Rooms, walls and overall lengths together: chains that must close.
// by: how it was read. sigma: what such a reading may be off, meters. Pixels are a second reading of the same length: add them as rows of their own.
export const SIGMA = { site: 0.003, plan: 0.005, section: 0.005, photo: 0.02, pixels: 0.03, assumed: 0.1 };
// Returns { at: { face: meters }, conflicts, spread }. A conflict names the reading that, left out, lets all others agree. Several names: the documents cannot tell, ask for a measure on site.
export function settle(dims, { sigma = {}, limit = 3 } = {}) {
  const S = { ...SIGMA, ...sigma }, faces = [...new Set(dims.flatMap((d) => [d.from, d.to]))], s = (d) => { const v = d.sigma ?? S[d.by || 'plan']; if (!v) throw new Error(`settle: unknown source "${d.by}" for ${d.name}. Known: ${Object.keys(S).join(', ')}`); return v; };
  const solve = (list) => { // the first face is at 0
    const A = list.map((d) => faces.slice(1).map((f) => ((f === d.to) - (f === d.from)) / s(d))), q = gauss(A, list.map((d) => d.m / s(d))); if (!q) return null;
    const at = Object.fromEntries(faces.map((f, i) => [f, i ? q[i - 1] : 0])), off = (d) => d.m - (at[d.to] - at[d.from]); return { at, off, bad: list.reduce((t, d) => t + (off(d) / s(d)) ** 2, 0), worst: Math.max(...list.map((d) => Math.abs(off(d) / s(d)))) };
  };
  let list = dims.slice(), now = solve(list); if (!now) { const reach = new Set([faces[0]]); for (let k = 0; k < faces.length; k++) for (const d of dims) if (reach.has(d.from) || reach.has(d.to)) { reach.add(d.from); reach.add(d.to); } throw new Error(`settle: nothing ties ${faces.filter((f) => !reach.has(f)).join(', ')} to the rest`); }
  const conflicts = [];
  while (now.worst > limit && conflicts.length < dims.length) {
    const tries = list.map((d) => ({ d, r: solve(list.filter((e) => e !== d)) })).filter((t) => t.r).sort((a, b) => a.r.bad - b.r.bad); if (!tries.length) break;
    const best = tries[0], ties = tries.filter((t) => t.r.worst <= limit && t.r.bad < best.r.bad + limit), who = ties.length ? ties : [best]; // as good an explanation as the best one
    conflicts.push({ suspects: who.map(({ d, r }) => ({ name: d.name, by: d.by || 'plan', printed: d.m, others: +(r.at[d.to] - r.at[d.from]).toFixed(3), gap: Math.round((d.m - r.at[d.to] + r.at[d.from]) * 1000) })), settled: who.length === 1 });
    list = list.filter((d) => d !== best.d); now = best.r;
  }
  return { at: Object.fromEntries(Object.entries(now.at).map(([f, v]) => [f, +v.toFixed(4)])), conflicts, spread: Math.round(Math.max(...list.map((d) => Math.abs(now.off(d)))) * 1000), ok: conflicts.every((c) => c.settled) };
}

// ---------------------------------------------------------------- north and the sun
// date: a Date, or ISO text WITH its zone ( '2026-06-21T14:30:00+02:00' ). lat, lon: degrees, north and east positive. north: degrees clockwise from the top of the page to the north arrow.
// Returns { elevation, bearing, direction }: bearing clockwise from north, direction toward the sun in the world of the plan. Good to about 0.3 degrees, refraction left out.
export function sunOf({ lat, lon, date, north = 0 }) {
  if (typeof date === 'string' && !/(Z|[+-]\d\d:?\d\d)$/.test(date)) throw new Error('sunOf: the date needs its zone, as in 2026-06-21T14:30:00+02:00. A photo without it gives the local time only');
  const t = new Date(date).getTime() / 864e5 + 2440587.5 - 2451545, g = (357.529 + 0.98560028 * t) * RAD, L = (280.459 + 0.98564736 * t + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * RAD, e = (23.439 - 3.6e-7 * t) * RAD, ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)), dec = Math.asin(Math.sin(e) * Math.sin(L));
  if (!Number.isFinite(t)) throw new Error(`sunOf: ${date} is no date`); const H = (280.46062 + 360.98564737 * t + lon) * RAD - ra, f = lat * RAD, up = Math.sin(f) * Math.sin(dec) + Math.cos(f) * Math.cos(dec) * Math.cos(H), E = -Math.cos(dec) * Math.sin(H), N = Math.cos(f) * Math.sin(dec) - Math.sin(f) * Math.cos(dec) * Math.cos(H);
  const el = Math.asin(up), bearing = (Math.atan2(E, N) / RAD + 360) % 360, a = (north + bearing) * RAD; return { elevation: +(el / RAD).toFixed(2), bearing: +bearing.toFixed(2), direction: [Math.sin(a) * Math.cos(el), Math.sin(el), -Math.cos(a) * Math.cos(el)] };
}
// North from a photo: its solved camera, and the compass heading the phone wrote in the file. A phone indoors is off by 10 degrees or more: use it to choose between two readings, not to measure
export const northOf = ({ position: p, target: t }, heading) => (((Math.atan2(t[0] - p[0], p[2] - t[2]) / RAD - heading) % 360) + 360) % 360;

// ---------------------------------------------------------------- the camera of a photo, on the page
// c: `camera` of model.mjs fit. The roll sits in up, a crop in viewOffset. The bend k1 is not in a camera of three.js: straighten the photo first (model.mjs flatten)
export function applyFit(camera, c) {
  camera.position.fromArray(c.position); camera.up.fromArray(c.up || [0, 1, 0]); camera.lookAt(...c.target); camera.fov = c.fov; camera.aspect = c.aspect;
  if (c.viewOffset) camera.setViewOffset(...c.viewOffset); else camera.clearViewOffset(); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); return camera;
}

// ---------------------------------------------------------------- a line read in the picture, thrown back into space
// One picture gives a direction for each pixel and no distance. A plane gives it: arms, hoses, branches and rails lie close to one. camera: the solved camera (applyFit). px: points along the center line, in pixels of the picture [ w, h ].
// at: a point of the plane that you know, such as the collar the hose comes from. heading: degrees of the plane seen from above, from +Z toward +X. rest: height of the lowest point when the line lies on something (its radius above the ground): the heading is then turned, by 30 degrees at most, until it does.
// Returns { points: [ [ x, y, z ] ], heading, low, perPixel }. perPixel: meters that one pixel of error moves the worst point. Above 1 % of the object the plane is seen too much from its edge: turn it, or read the line in another view.
export function traced(camera, px, [w, h], { at, heading, rest = null }) {
  camera.updateMatrixWorld(); const eye = camera.position.clone().setFromMatrixPosition(camera.matrixWorld), dirs = (o, v = 0) => px.map(([x, y]) => eye.clone().set(((x + o) / w) * 2 - 1, 1 - ((y + v) / h) * 2, 0.5).unproject(camera).sub(eye).normalize()), A = dirs(0);
  const cast = (D, deg) => { const a = deg * RAD, n = [Math.cos(a), 0, -Math.sin(a)], k = (at[0] - eye.x) * n[0] + (at[2] - eye.z) * n[2]; return D.map((d) => { const t = k / (d.x * n[0] + d.z * n[2]); return t > 0 && t < 1e4 ? [eye.x + d.x * t, eye.y + d.y * t, eye.z + d.z * t] : null; }); }, low = (P) => (P.some((p) => !p) ? Infinity : Math.min(...P.map((p) => p[1])));
  let best = heading; if (rest !== null) { let miss = Infinity; for (let k = 0; k <= 600; k++) { const deg = heading + (k % 2 ? 0.05 : -0.05) * k, q = Math.abs(low(cast(A, deg)) - rest); if (q < miss - 1e-5) { miss = q; best = deg; } } }
  const P = cast(A, best), near = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([o, v]) => cast(dirs(o, v), best)); if (P.some((p) => !p)) throw new Error(`traced: at heading ${best} the plane does not meet every line of sight. Turn the heading`);
  return { points: P, heading: +best.toFixed(2), low: low(P), perPixel: Math.max(...near.flatMap((Q) => P.map((p, i) => (Q[i] ? Math.hypot(p[0] - Q[i][0], p[1] - Q[i][1], p[2] - Q[i][2]) : Infinity)))) };
}

// ---------------------------------------------------------------- a measure on screen
// hit: what a Raycaster returned. From the face that was clicked, straight across to the next one. Returns { meters, from, to, names } or null. Say the source of the number beside it.
export function across(raycaster, hit, objects, far = 60) {
  const n = hit.normal ? hit.normal.clone() : hit.face.normal.clone(); n.transformDirection(hit.object.matrixWorld); const keep = [raycaster.ray.origin.clone(), raycaster.ray.direction.clone(), raycaster.far];
  raycaster.set(hit.point.clone().addScaledVector(n, 1e-4), n); raycaster.far = far; const q = raycaster.intersectObjects(objects, true)[0]; raycaster.ray.origin.copy(keep[0]); raycaster.ray.direction.copy(keep[1]); raycaster.far = keep[2];
  return q ? { meters: +(q.distance + 1e-4).toFixed(4), from: hit.point.clone(), to: q.point.clone(), names: [hit.object.name, q.object.name] } : null;
}
