// inspect_core.mjs: what a demanding modeler looks for, as code. Floating parts, inside out faces, faces in one plane, overlaps, cracks, thin shells, parts under the ground,
// collisions over a motion, and detail per screen area. checker( THREE, { MeshBVH } ) returns the functions, so it works with the page's own three or with one found by Node.
// A part: { name, geometry (BufferGeometry), matrix (Matrix4, world), joint?, axis?: { type, origin, axis }, soft?, clear?, via?: 'mesh' | 'instance' | 'batch', side?: 'front' | 'back' | 'double' }. Units: meters.
export const DEFAULTS = {
  ground: 0, // height of the floor, or null when the object hangs or is centered on the origin
  touch: null, // two parts closer than this hold each other. null: 0.02 % of the object, from 0.2 to 1 mm
  near: null, // a part that floats closer than this is reported as a gap. null: 0.4 % of the object, 25 mm at most
  flicker: null, // two faces in one plane closer than this fight for the pixel. null: 0.005 % of the object, 0.1 mm at most
  thin: null, // a wall thinner than this. null: 0.01 % of the object, 0.5 mm at most
  allow: [], // pairs that may overlap: [["shaft", "plug"], ...], prefixes or RegExp
  anchors: [], // parts held from outside: a chain that leaves the picture, a lamp on a ceiling that is not modeled
  soft: [], // cloth, hoses, chains: never reported as overlaps
};

export function checker(THREE, { MeshBVH }) {
  const { Vector3, Matrix4, Box3, Ray, Triangle } = THREE, DS = THREE.DoubleSide, hits = (r, n) => (r instanceof RegExp ? r.test(n) : n.startsWith(r)), any = (l, n) => l.some((r) => hits(r, n)), mm = (v) => +(v * 1000).toFixed(v < 0.01 ? 2 : 1), R = (v, n = 3) => +v.toFixed(n);

  // one id per place, by distance
  function weld(P, tol) {
    const n = P.length / 3, id = new Int32Array(n), cell = new Map(), c = tol * 4, X = [], h = (i, j, k) => Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ Math.imul(k, 83492791); let next = 0;
    for (let v = 0; v < n; v++) {
      const x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2], a = [x, y, z].map((q) => Math.floor((q - tol) / c)), b = [x, y, z].map((q) => Math.floor((q + tol) / c)); let hit = -1;
      for (let i = a[0]; i <= b[0] && hit < 0; i++) for (let j = a[1]; j <= b[1] && hit < 0; j++) for (let k = a[2]; k <= b[2] && hit < 0; k++) for (const q of cell.get(h(i, j, k)) || []) if (Math.abs(X[q * 3] - x) < tol && Math.abs(X[q * 3 + 1] - y) < tol && Math.abs(X[q * 3 + 2] - z) < tol) { hit = q; break; }
      if (hit < 0) { hit = next++; X.push(x, y, z); const key = h(Math.floor(x / c), Math.floor(y / c), Math.floor(z / c)), L = cell.get(key); if (L) L.push(hit); else cell.set(key, [hit]); } id[v] = hit;
    } return id;
  }
  const find = (p, i) => { while (p[i] !== i) i = p[i] = p[p[i]]; return i; };

  // A mesh that holds many things becomes one part per connected shell. Shells that touch stay apart: the contact graph joins them again.
  function split(part, { min = 4 } = {}) {
    const P = part.geometry.attributes.position, X = part.geometry.index, n = X ? X.count : P.count, ix = (i) => (X ? X.getX(i) : i), arr = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) arr.set([P.getX(i), P.getY(i), P.getZ(i)], i * 3);
    const id = weld(arr, 1e-5), up = Int32Array.from({ length: P.count }, (_, i) => i); for (let i = 0; i < n; i += 3) { const a = find(up, id[ix(i)]), b = find(up, id[ix(i + 1)]), c = find(up, id[ix(i + 2)]); up[b] = a; up[find(up, c)] = find(up, a); }
    const bins = new Map(); for (let i = 0; i < n; i += 3) { const k = find(up, id[ix(i)]), L = bins.get(k) || []; L.push(ix(i), ix(i + 1), ix(i + 2)); bins.set(k, L); } if (bins.size < 2) return [part];
    return [...bins.values()].filter((l) => l.length >= min * 3).map((l, k) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', part.geometry.attributes.position); if (part.geometry.attributes.normal) g.setAttribute('normal', part.geometry.attributes.normal); g.setIndex(l); return { ...part, name: `${part.name}#${k + 1}`, geometry: g, piece: true }; });
  }

  // World space copy, tree, and everything that needs only the part itself
  function prepare(parts, o) {
    const box = new Box3(), out = parts.map((p) => {
      const P = p.geometry.attributes.position, N = p.geometry.attributes.normal, X = p.geometry.index, n = X ? X.count : P.count, used = new Map(), pos = [], nor = [], idx = new Uint32Array(n - (n % 3)), v = new Vector3(), nm = new THREE.Matrix3().getNormalMatrix(p.matrix), det = p.matrix.determinant();
      for (let i = 0; i < idx.length; i++) { const q = X ? X.getX(i) : i; let k = used.get(q); if (k === undefined) { used.set(q, (k = pos.length / 3)); v.fromBufferAttribute(P, q).applyMatrix4(p.matrix); pos.push(v.x, v.y, v.z); if (N) { v.fromBufferAttribute(N, q).applyMatrix3(nm).normalize(); nor.push(v.x, v.y, v.z); } } idx[i] = k; }
      const flip = (det < 0 && p.via !== 'instance' && p.via !== 'batch') !== (p.side === 'back'); if (flip) for (let i = 0; i < idx.length; i += 3) { const t = idx[i]; idx[i] = idx[i + 1]; idx[i + 1] = t; } // three turns a mirrored Mesh back by itself, not a mirrored instance. A back side material is seen from inside
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeBoundingBox(); const q = { ...p, g, pos: g.attributes.position.array, nor: N ? new Float32Array(nor) : null, idx, box: g.boundingBox.clone(), det, tris: idx.length / 3 };
      if (idx.length) { q.bvh = new MeshBVH(g, { maxLeafSize: 6, indirect: true }); g.boundsTree = q.bvh; box.union(q.box); } return q;
    }).filter((p) => p.bvh);
    const size = box.getSize(new Vector3()).length(), cap = (v, lo, hi) => Math.min(hi, Math.max(lo, v)), t = { touch: o.touch ?? cap(size * 2e-4, 2e-4, 1e-3), near: o.near ?? cap(size * 4e-3, 1e-3, 0.025), flicker: o.flicker ?? cap(size * 5e-5, 1e-5, 1e-4), thin: o.thin ?? cap(size * 1e-4, 5e-5, 5e-4) }; // caps: in a building the size of the whole says nothing about a joint
    for (const p of out) topology(p, Math.min(1e-5, size * 1e-5)); return { list: out, box, size, ...t };
  }
  function topology(p, tol) {
    const id = weld(p.pos, tol), E = new Map(), a = new Vector3(), b = new Vector3(), c = new Vector3(), m = new Vector3(), up = Int32Array.from({ length: id.length }, (_, i) => i), X = p.idx; let area = 0, bad = 0; const triArea = new Float32Array(p.tris);
    for (let t = 0; t < p.tris; t++) {
      const i = [X[t * 3], X[t * 3 + 1], X[t * 3 + 2]], k = i.map((q) => id[q]); a.fromArray(p.pos, i[0] * 3); b.fromArray(p.pos, i[1] * 3); c.fromArray(p.pos, i[2] * 3); b.sub(a); c.sub(a); m.crossVectors(b, c); const s = m.length() / 2; triArea[t] = s; area += s; if (k[0] === k[1] || k[1] === k[2] || k[0] === k[2]) continue;
      if (p.nor && s > 1e-14) { let d = 0; for (const q of i) d += m.x * p.nor[q * 3] + m.y * p.nor[q * 3 + 1] + m.z * p.nor[q * 3 + 2]; if (d < 0) bad += s; }
      for (let e = 0; e < 3; e++) { const u = k[e], w = k[(e + 1) % 3], key = u < w ? u * 4194304 + w : w * 4194304 + u, q = E.get(key) || [0, i[e], i[(e + 1) % 3]]; q[0] += u < w ? 1 : -1; q[3] = (q[3] || 0) + 1; E.set(key, q); up[find(up, u)] = find(up, w); }
    }
    const open = [...E.values()].filter((q) => q[0] !== 0), shells = new Map(); for (const q of open) { const s = find(up, id[q[1]]); shells.set(s, (shells.get(s) || 0) + 1); }
    const vol = new Map(), o = p.box.min; for (let t = 0; t < p.tris; t++) { const [i, j, k] = [X[t * 3], X[t * 3 + 1], X[t * 3 + 2]], s = find(up, id[i]), q = vol.get(s) || { v: 0, box: new Box3(), area: 0, t }; a.fromArray(p.pos, i * 3); b.fromArray(p.pos, j * 3); c.fromArray(p.pos, k * 3); q.box.expandByPoint(a).expandByPoint(b).expandByPoint(c); q.area += triArea[t]; a.sub(o); b.sub(o); c.sub(o); q.v += a.dot(b.cross(c)) / 6; vol.set(s, q); }
    Object.assign(p, { id, area, badShare: area ? bad / area : 0, triArea, edges: E.size, openEdges: open, volumes: [...vol].map(([s, q]) => ({ ...q, open: shells.get(s) || 0 })) }); p.closed = p.volumes.every((s) => !s.open); p.volume = p.volumes.reduce((s, q) => s + (q.open ? 0 : Math.max(0, q.v)), 0); const z = p.box.getSize(new Vector3()); p.minSize = Math.min(z.x, z.y, z.z);
  }

  const ray = new Ray(), q0 = {}, tmp = new Vector3(), tri = new Triangle(), fN = new Vector3();
  const faceNormal = (p, t, out) => { tri.a.fromArray(p.pos, p.idx[t * 3] * 3); tri.b.fromArray(p.pos, p.idx[t * 3 + 1] * 3); tri.c.fromArray(p.pos, p.idx[t * 3 + 2] * 3); return tri.getNormal(out); };
  // Is a point inside a closed part. Two skew rays must agree, a single one can graze an edge
  function inside(p, x, y, z) { let yes = 0; for (const d of [[0.5773, 0.6123, 0.5401], [-0.7211, 0.4177, -0.5528]]) { ray.origin.set(x, y, z); ray.direction.set(...d).normalize(); const h = p.bvh.raycastFirst(ray, DS); if (h && faceNormal(p, h.faceIndex, fN).dot(ray.direction) > 0) yes++; } return yes === 2; }
  // Points spread over a part: vertices and triangle centers, thinned to n
  function samples(p, n, box = null) { const L = [], c = new Vector3(), all = p.pos.length / 3, s1 = Math.max(1, Math.floor(all / n)); for (let i = 0; i < all; i += box ? 1 : s1) { c.fromArray(p.pos, i * 3); if (!box || box.containsPoint(c)) L.push(c.x, c.y, c.z); } const s2 = Math.max(1, Math.floor(p.tris / n)); for (let t = 0; t < p.tris; t += box ? 1 : s2) { c.set(0, 0, 0); for (let e = 0; e < 3; e++) c.add(tmp.fromArray(p.pos, p.idx[t * 3 + e] * 3)); c.multiplyScalar(1 / 3); if (!box || box.containsPoint(c)) L.push(c.x, c.y, c.z); } const k = L.length / 3; if (k <= n) return L; const out = []; for (let i = 0; i < n; i++) { const j = Math.floor((i * k) / n) * 3; out.push(L[j], L[j + 1], L[j + 2]); } return out; }
  const I = new Matrix4();
  function distance(a, b, max) { // shortest from points of one to the surface of the other, both ways. Infinity when beyond max
    let best = Infinity; for (const [p, q] of [[a, b], [b, a]]) { const bx = q.box.clone().expandByScalar(max), S = samples(p, 500, bx); for (let i = 0; i < S.length; i += 3) { const h = q.bvh.closestPointToPoint(tmp.set(S[i], S[i + 1], S[i + 2]), q0, 0, Math.min(max, best)); if (h && h.distance < best) best = h.distance; } } return best;
  }
  function depth(a, b, n = 260) { // how far points of a sit inside b, and which share of them
    if (!b.closed) return { depth: 0, share: 0 }; const S = samples(a, n), k = S.length / 3; let d = 0, c = 0; const mid = new Vector3(); for (let i = 0; i < S.length; i += 3) { tmp.set(S[i], S[i + 1], S[i + 2]); if (!b.box.containsPoint(tmp) || !inside(b, S[i], S[i + 1], S[i + 2])) continue; c++; mid.add(tmp.set(S[i], S[i + 1], S[i + 2])); const h = b.bvh.closestPointToPoint(tmp.set(S[i], S[i + 1], S[i + 2]), q0); if (h && h.distance > d) d = h.distance; } return { depth: d, share: k ? c / k : 0, mid: c ? mid.divideScalar(c) : null };
  }
  // How far the skin of a hard part goes into a cushion, whatever its own thickness: a thin rail has no vertex inside. Its triangles are cut down to 1 cm where the cushion is
  function sunk(h, c, step = 0.01) {
    if (!c.closed) return 0; let d = 0, left = 40000; const b = new Box3(), m = new Vector3(), at = (i) => new Vector3().fromArray(h.pos, i * 3);
    const cut = (x, y, z) => { if (left-- < 0 || !b.makeEmpty().expandByPoint(x).expandByPoint(y).expandByPoint(z).intersectsBox(c.box)) return; const e = [x.distanceTo(y), y.distanceTo(z), z.distanceTo(x)], k = e.indexOf(Math.max(...e)); if (e[k] > step) { const [p, q, r] = [[x, y, z], [y, z, x], [z, x, y]][k], half = p.clone().add(q).multiplyScalar(0.5); cut(p, half, r); cut(half, q, r); return; }
      m.copy(x).add(y).add(z).multiplyScalar(1 / 3); const near = c.bvh.closestPointToPoint(m, q0); if (near && near.distance > d && inside(c, m.x, m.y, m.z)) d = near.distance; };
    for (let t = 0; t < h.tris; t++) cut(at(h.idx[t * 3]), at(h.idx[t * 3 + 1]), at(h.idx[t * 3 + 2])); return d;
  }
  function pairs(list, pad) { // sweep along x
    const L = list.map((p, i) => i).sort((i, j) => list[i].box.min.x - list[j].box.min.x), out = [], bx = new Box3(); for (let a = 0; a < L.length; a++) { const p = list[L[a]]; bx.copy(p.box).expandByScalar(pad); for (let b = a + 1; b < L.length; b++) { const q = list[L[b]]; if (q.box.min.x > bx.max.x) break; if (bx.intersectsBox(q.box)) out.push([L[a], L[b]]); } } return out;
  }

  // A shaft in its bearing: what the two parts share lies around the axis of the joint, so it does not stop the turn
  const coaxial = (p, s, mid) => { const j = p.axis; if (!j || j.type === 'slide') return false; const d = new Vector3().copy(j.axis).normalize(); return [s.box.getCenter(new Vector3()), mid].some((q) => { if (!q) return false; const c = q.clone().sub(j.origin); return c.addScaledVector(d, -c.dot(d)).length() < s.minSize * 0.25; }); };

  function inspect(parts, options = {}) {
    const o = { ...DEFAULTS, ...options }, W = prepare(parts, o), L = W.list, F = [], say = (level, check, part, text, more = {}) => F.push({ level, check, part, text, ...more }), n = L.length, near = Array.from({ length: n }, () => new Set()), t0 = performance.now(); if (!n) return { findings: [{ level: 'error', check: 'empty', part: '', text: 'no triangles found' }], parts: 0 };
    const allowed = (a, b) => o.allow.some(([x, y]) => (hits(x, a) && hits(y, b)) || (hits(x, b) && hits(y, a))), soft = (p) => p.soft || any(o.soft, p.name), cushion = (p) => any(o.cushion || [], p.name);
    // ---- each part alone
    for (const p of L) {
      if (p.det < 0 && (p.via === 'instance' || p.via === 'batch')) say('error', 'inside out', p.name, `negative scale in ${p.via === 'batch' ? 'a BatchedMesh' : 'an InstancedMesh'}: this copy is drawn inside out. Mirror the geometry and turn its faces`);
      const flipped = p.volumes.filter((s) => !s.open && s.v < -1e-12 && !(p.det < 0 && p.via !== 'mesh' && p.via) && !p.volumes.some((q) => q !== s && q.v > -s.v && q.box.clone().expandByScalar(1e-6).containsBox(s.box))); // a cavity is a negative shell inside a positive one
      if (flipped.length && p.side !== 'double') say('error', 'inside out', p.name, `${flipped.length === p.volumes.length ? 'the closed shell is' : `${flipped.length} of ${p.volumes.length} closed shells are`} inside out (volume ${flipped[0].v.toExponential(1)} m3)`);
      else if (p.nor && p.badShare > 0.02) say('error', 'inside out', p.name, `${Math.round(p.badShare * 100)} % of the surface has normals against its faces: it is lit from behind`);
      if (o.ground !== null && p.box.min.y < o.ground - W.touch) { let c = 0; for (let i = 1; i < p.pos.length; i += 3) if (p.pos[i] < o.ground - W.touch) c++; say('error', 'below the ground', p.name, `${mm(o.ground - p.box.min.y)} mm under the ground, ${Math.round((300 * c) / p.pos.length)} % of its vertices`); }
      const ends = p.openEdges.length; if (ends && ends / p.edges < 0.06) { // nearly closed: a crack or a missing face, not a sheet
        let len = 0; for (const e of p.openEdges) len += tmp.fromArray(p.pos, e[1] * 3).distanceTo(fN.fromArray(p.pos, e[2] * 3)); if (len > W.size * 1e-3) say('error', 'crack', p.name, `${ends} open edges, ${mm(len)} mm in all, in a mesh that is closed elsewhere: missing face, T-junction or vertices that do not meet`); }
      p.sheet = ends / p.edges >= 0.06 && p.volumes.filter((s) => s.open).reduce((s, q) => s + q.area, 0) / (p.area || 1) > 0.5;
    }
    // ---- who touches whom
    const P = pairs(L, W.near), meet = new Map(); for (const [i, j] of P) { const a = L[i], b = L[j], cross = a.box.intersectsBox(b.box) && a.bvh.intersectsGeometry(b.g, I); let d = 0; if (!cross) d = distance(a, b, W.near); if (d <= (cushion(a) || cushion(b) ? Math.max(W.touch, 5e-3) : W.touch) || (!cross && a.closed && b.closed && (inside(b, ...a.pos.slice(0, 3)) || inside(a, ...b.pos.slice(0, 3))))) { near[i].add(j); near[j].add(i); meet.set(`${i},${j}`, cross); } else if (d < W.near) { (a.gaps ||= []).push([d, j]); (b.gaps ||= []).push([d, i]); } }
    const held = new Uint8Array(n), queue = []; let seed = 'ground'; L.forEach((p, i) => { if (any(o.anchors, p.name) || (o.ground !== null && p.box.min.y <= o.ground + W.touch)) { held[i] = 1; queue.push(i); } });
    if (!queue.length) { seed = 'largest part'; const i = L.reduce((b, p, k) => (p.box.getSize(tmp).length() > L[b].box.getSize(fN).length() ? k : b), 0); held[i] = 1; queue.push(i); if (o.ground !== null) say('error', 'floating', 'everything', `nothing touches the ground at y = ${o.ground}: the lowest point is ${mm(W.box.min.y - o.ground)} mm above it`); }
    while (queue.length) for (const j of near[queue.pop()]) if (!held[j]) { held[j] = 1; queue.push(j); }
    const seen = new Uint8Array(n); for (let i = 0; i < n; i++) if (!held[i] && !seen[i]) { // one finding per group that holds together but hangs on nothing
      const G = [], st = [i]; seen[i] = 1; while (st.length) { const k = st.pop(); G.push(k); for (const j of near[k]) if (!seen[j]) { seen[j] = 1; st.push(j); } } let best = null; for (const k of G) for (const [d, j] of L[k].gaps || []) if (held[j] && (!best || d < best[0])) best = [d, j, k];
      const names = G.map((k) => L[k].name), c = G.reduce((b, k) => b.union(L[k].box), new Box3()).getCenter(new Vector3()).toArray().map((v) => R(v)); say('error', best ? 'gap' : 'floating', names[0], best ? `${L[best[2]].name} stops ${mm(best[0])} mm short of ${L[best[1]].name}${G.length > 1 ? `, ${G.length} parts hang on it` : ''}` : `${G.length > 1 ? `${G.length} parts hold together but hang` : 'hangs'} in the air at ${c}, nothing within ${mm(W.near)} mm`, { parts: names.slice(0, 12), at: c });
    }
    // ---- parts of one joint are one rigid piece: what does not touch the rest of it moves by magic
    const byJoint = new Map(); L.forEach((p, i) => { if (p.joint) (byJoint.get(p.joint) || byJoint.set(p.joint, []).get(p.joint)).push(i); });
    for (const [j, list] of byJoint) { const left = new Set(list), islands = []; while (left.size) { const st = [left.values().next().value], G = []; left.delete(st[0]); while (st.length) { const k = st.pop(); G.push(k); for (const q of near[k]) if (left.delete(q)) st.push(q); } islands.push(G); } if (islands.length < 2) continue; islands.sort((a, b) => b.length - a.length); for (const G of islands.slice(1)) say('error', 'apart', L[G[0]].name, `moves with joint ${j} but touches no other part of it (${L[islands[0][0]].name} and ${islands[0].length - 1} more): nothing carries it`, { parts: G.map((k) => L[k].name).slice(0, 12) }); }
    // ---- two faces in one plane, copies, overlaps, parts nobody can see
    for (const [i, j] of P) {
      const a = L[i], b = L[j]; if (a.box.distanceToPoint(b.box.getCenter(tmp)) > W.size || allowed(a.name, b.name)) continue; if (!near[i].has(j)) continue;
      const zone = a.box.clone().intersect(b.box.clone().expandByScalar(W.flicker)).expandByScalar(W.flicker); let shared = 0, where = null;
      for (const [p, q] of [[a, b], [b, a]]) { let s = 0; const cn = new Vector3(), nn = new Vector3(), c = new Vector3(); for (let t = 0; t < p.tris; t++) { const ar = p.triArea[t]; if (ar < 1e-10) continue; faceNormal(p, t, nn); let got = 0, k = 0; const w = ar > 1e-4 ? [[1 / 3, 1 / 3], [0.6, 0.2], [0.2, 0.6], [0.2, 0.2]] : [[1 / 3, 1 / 3]]; for (const [u, v] of w) { k++; c.copy(tri.a).multiplyScalar(1 - u - v).addScaledVector(tri.b, u).addScaledVector(tri.c, v); if (!zone.containsPoint(c)) continue; const h = q.bvh.closestPointToPoint(c, q0, 0, W.flicker); if (!h || h.distance > W.flicker) continue; faceNormal(q, h.faceIndex, cn); faceNormal(p, t, nn); if (cn.dot(nn) < 0.9995) continue; ray.origin.copy(c).addScaledVector(nn, W.flicker * 3); ray.direction.copy(nn); let hid = false; for (const m of new Set([i, j, ...near[i], ...near[j]])) { if (L[m].bvh.raycastFirst(ray, DS, 0, W.near) || (m !== i && m !== j && L[m].closed && L[m].box.containsPoint(ray.origin) && inside(L[m], ...ray.origin.toArray()))) { hid = true; break; } ray.origin.copy(c).addScaledVector(nn, W.flicker * 3); ray.direction.copy(nn); } if (!hid) { got++; where ||= c.toArray().map((v2) => R(v2)); } } s += (ar * got) / k; } shared = Math.max(shared, s); } // covered faces do not flicker
      const small = Math.min(a.area, b.area); if (shared > small * 0.004 && shared > 2e-6 * W.size * W.size * 0.1) { const twin = shared > small * 0.45 && Math.abs(a.area - b.area) < small * 0.01; say('error', twin ? 'twice' : 'flicker', a.name, twin ? `${b.name} is the same surface in the same place` : `${R(shared * 1e4, 2)} cm2 in one plane with ${b.name}, less than ${mm(W.flicker)} mm apart: the two will flicker`, { other: b.name, at: where }); }
      const cross = meet.get(`${i},${j}`); if ((cushion(a) || cushion(b)) && !soft(a) && !soft(b)) { const [h, c] = cushion(b) ? [a, b] : [b, a], d = cross || h.box.intersectsBox(c.box) ? Math.max(depth(h, c).depth, depth(c, h).depth, sunk(h, c)) : 0; if (d > 2e-3) say('error', 'cut', h.name, `cuts ${mm(d)} mm into ${c.name}: cloth gives way, so build the hard part first and settle() the cushion against it`, { other: c.name, depth: d }); continue; }
      if (soft(a) || soft(b)) continue; const [s, l] = a.volume < b.volume ? [a, b] : [b, a]; if (!s.closed || !l.closed) continue; const D = depth(s, l);
      if (D.share > 0.98 && !cross) say('note', 'hidden', s.name, `sits whole inside ${l.name}: nobody sees it`, { other: l.name });
      else if (l.clear || s.clear) continue; else if (cross && (s.volume > l.volume * 0.03 || (a.joint || null) !== (b.joint || null))) { const back = depth(l, s), d = Math.max(D.depth, back.depth), lim = Math.max(Math.min(W.size * 1e-3, 2e-3), s.minSize * 0.16); if (d <= lim) continue; const jam = 'joint' in a && 'joint' in b && (a.joint || null) !== (b.joint || null) && ![a, b].some((p) => coaxial(p, s, D.mid || back.mid)); if (jam) say('error', 'jammed', s.name, `runs ${mm(d)} mm into ${l.name}, which moves on another joint: one of them cannot move`, { other: l.name, depth: d }); else if (s.volume > l.volume * 0.03) say('note', 'overlap', s.name, `runs ${mm(d)} mm into ${l.name}, ${Math.round(D.share * 100)} % of it is inside`, { other: l.name, depth: d }); }
    }
    // Distance to where the ray leaves the solid: a part made of several closed shells is entered and left more than once
    const through = (p) => { const H = p.bvh.raycast(ray, DS, 0, W.size).sort((x, y) => x.distance - y.distance); let level = 1; for (const h of H) { level += faceNormal(p, h.faceIndex, fN).dot(ray.direction) > 0 ? -1 : 1; if (level <= 0) return h.distance; } return Infinity; };
    // ---- walls: how thick is the part under a point of its skin
    for (const p of L) {
      if (p.sheet) { if (p.side === 'double' || soft(p)) continue; let on = 0, k = 0; const S = samples(p, 40), i = L.indexOf(p); for (let q = 0; q < S.length; q += 3) { k++; for (const j of near[i]) { const h = L[j].bvh.closestPointToPoint(tmp.set(S[q], S[q + 1], S[q + 2]), q0, 0, W.near); if (h && h.distance < W.near) { on++; break; } } } if (on / k < 0.8) say('warn', 'thin', p.name, 'a sheet with no thickness and a one sided material: it vanishes from behind. Give it a back, or use a double sided material'); continue; }
      // 90 points spread by area, not by triangle: small raised letters would outvote the block they stand on
      let thin = 0, tot = 0, least = Infinity, sum = 0, next = p.area / 180; const nn = new Vector3(); for (let t = 0; t < p.tris; t++) { sum += p.triArea[t]; if (sum < next) continue; while (next <= sum) next += p.area / 90; faceNormal(p, t, nn); ray.origin.copy(tri.a).add(tri.b).add(tri.c).multiplyScalar(1 / 3).addScaledVector(nn, -W.size * 1e-7); ray.direction.copy(nn).negate(); const d = through(p), w = Math.max(p.triArea[t], p.area / 90); tot += w; if (d < W.thin) { thin += w; least = Math.min(least, d); } }
      if (thin / tot > 0.6) say('warn', 'thin', p.name, `${Math.round((100 * thin) / tot)} % of it is thinner than ${mm(W.thin)} mm (least ${mm(least)} mm): it will look like paper and alias at a distance`);
    }
    // the same thing said of twenty copies is one finding
    const base = (t) => t.replace(/ \d+$/, ''), groups = new Map(), order = { error: 0, warn: 1, note: 2 }; for (const f of F) { const k = `${f.check}|${base(f.part)}|${base(f.other || '')}`, g = groups.get(k); if (!g) groups.set(k, { ...f, all: [f.part] }); else { g.all.push(f.part); if ((f.depth || 0) > (g.depth || 0)) Object.assign(g, { text: f.text, depth: f.depth, at: f.at }); } }
    if (o.group !== false) { F.length = 0; for (const g of groups.values()) F.push(g.all.length > 1 ? { ...g, copies: g.all.length } : g); } F.sort((a, b) => order[a.level] - order[b.level]);
    return { parts: n, triangles: L.reduce((s, p) => s + p.tris, 0), size: W.box.getSize(new Vector3()).toArray().map((v) => R(v)), from: seed, limits: { touchMm: mm(W.touch), gapMm: mm(W.near), flickerMm: mm(W.flicker), thinMm: mm(W.thin) }, count: F.reduce((c, f) => ({ ...c, [f.check]: (c[f.check] || 0) + 1 }), {}), findings: F, ms: Math.round(performance.now() - t0), world: W };
  }

  // Do two solids share room here, and how deep. A bar can run through a plate with no vertex inside: points of a grid in the zone where the boxes meet are tested against both. D brings a into the space of b
  function common(a, b, D, steps = 14) {
    if (!a.closed || !b.closed) return 0; const inv = D.clone().invert(), zone = a.box.clone().applyMatrix4(D).intersect(b.box); if (zone.isEmpty()) return 0; const z = zone.getSize(new Vector3()), most = Math.max(z.x, z.y, z.z), n = [z.x, z.y, z.z].map((v) => Math.max(3, Math.ceil((steps * v) / most))), p = new Vector3(), q = new Vector3(); let d = 0;
    for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++) { p.set(zone.min.x + (z.x * (i + 0.5)) / n[0], zone.min.y + (z.y * (j + 0.5)) / n[1], zone.min.z + (z.z * (k + 0.5)) / n[2]); const h = b.bvh.closestPointToPoint(p, q0).distance; if (h <= d || !inside(b, p.x, p.y, p.z)) continue; q.copy(p).applyMatrix4(inv); const g = a.bvh.closestPointToPoint(q, q0).distance; if (Math.min(h, g) > d && inside(a, q.x, q.y, q.z)) d = Math.min(h, g); } return d;
  }

  // The whole motion, or the opening of an exploded view (options.opening: true, or { count, overlap } of its stages). poses: [{ t, matrices: [Matrix4 per part, same order as parts] }], the first one is the rest pose. Only pairs that move against each other are tested, against what they already share at rest: a pin in its bore must go a quarter deeper than at rest, plus the tolerance, to count.
  function collide(parts, poses, options = {}) {
    const o = { ...DEFAULTS, tolerance: null, ...options }, W = prepare(parts.map((p, i) => ({ ...p, matrix: poses[0].matrices[i], order: i })), o), L = W.list, tol = o.tolerance ?? W.size * 2e-4, worst = new Map(), D = new Matrix4(), back = new Matrix4(), S = L.map((p) => samples(p, 1400)), rest = new Map(), met = new Map(), graze = new Map(), steps = o.opening && o.opening.count ? o.opening : null, allowed = (a, b) => o.allow.some(([x, y]) => (hits(x, a) && hits(y, b)) || (hits(x, b) && hits(y, a)));
    const inv = L.map((p) => p.matrix.clone().invert()), key = (m) => m.elements.map((v) => Math.round(v * 1e6)).join(), v = new Vector3(); let tested = 0;
    const deep = (i, j, M, limit) => { // points of i, moved by M into the space of j
      let d = 0, at = null; const q = L[j], P = S[i]; if (!q.closed) return [0]; for (let k = 0; k < P.length; k += 3) { v.set(P[k], P[k + 1], P[k + 2]).applyMatrix4(M); if (!q.box.containsPoint(v)) continue; const x = v.x, y = v.y, z = v.z, h = q.bvh.closestPointToPoint(v, q0); if (h.distance <= Math.max(d, limit)) continue; if (inside(q, x, y, z)) { d = h.distance; at = [x, y, z]; } } return [d, at]; };
    poses.forEach((pose, s) => {
      const T = L.map((p, i) => pose.matrices[p.order].clone().multiply(inv[i])), id = T.map(key), boxes = L.map((p, i) => p.box.clone().applyMatrix4(T[i])), order = L.map((_, i) => i).sort((i, j) => boxes[i].min.x - boxes[j].min.x);
      for (let a = 0; a < order.length; a++) for (let b = a + 1; b < order.length; b++) {
        const i = order[a], j = order[b]; if (boxes[j].min.x > boxes[i].max.x) break; if (s > 0 && id[i] === id[j]) continue; if (!boxes[i].intersectsBox(boxes[j]) || L[i].soft || L[j].soft || any(o.soft, L[i].name) || any(o.soft, L[j].name) || allowed(L[i].name, L[j].name)) continue; const k = `${Math.min(i, j)},${Math.max(i, j)}`;
        if (s === 0) { rest.set(k, null); continue; } D.copy(T[j]).invert().multiply(T[i]); tested++; if (!L[j].bvh.intersectsGeometry(L[i].g, D)) continue;
        if (!rest.get(k)) rest.set(k, Math.max(deep(i, j, I, 0)[0], deep(j, i, I, 0)[0])); const r0 = rest.get(k) * 1.25 + tol, x = deep(i, j, D, r0), y = deep(j, i, back.copy(D).invert(), r0); let d = Math.max(x[0], y[0]);
        if (d <= r0 && !rest.get(k)) { if (!met.has(k)) met.set(k, L[j].bvh.intersectsGeometry(L[i].g, I)); if (!met.get(k)) { d = common(L[i], L[j], D); if (d <= tol) graze.set([L[i].name, L[j].name].map((t) => t.replace(/ \d+$/, '')).sort().join(' and '), pose.t); else y[1] = null; } } if (d <= r0) continue; const w = worst.get(k); if (!w) worst.set(k, { from: pose.t, to: pose.t, depth: d - rest.get(k), t: pose.t, a: L[i].name, b: L[j].name, at: ((x[0] > y[0] ? x[1] : y[1]) || L[j].box.getCenter(v).toArray()).map((q) => R(q)) }); else { w.to = pose.t; if (d - rest.get(k) > w.depth) Object.assign(w, { depth: d - rest.get(k), t: pose.t }); }
      }
    });
    const base = (t) => t.replace(/ \d+$/, ''), seen = new Map(); for (const w of [...worst.values()].sort((x, y) => y.depth - x.depth)) { const k = [base(w.a), base(w.b)].sort().join('|'), g = seen.get(k); if (g) g.copies++; else seen.set(k, { ...w, copies: 1 }); }
    const stage = (t) => { const w = 1 / (steps.count - (steps.count - 1) * steps.overlap), l = []; for (let k = 0; k < steps.count; k++) { const a = k * w * (1 - steps.overlap); if (t > a + 1e-9 && t <= a + w + 1e-9) l.push(k); } return l; }; // the rules at work at that moment, numbered as in explode( stage, ... )
    return { poses: poses.length, pairsTested: tested, toleranceMm: mm(tol), collisions: [...seen.values()].sort((a, b) => (o.opening ? a.from - b.from : 0)).map((w) => ({ copies: w.copies, level: 'error', check: 'collision', part: w.a, other: w.b, text: `${w.a} runs ${mm(w.depth)} mm into ${w.b}, worst at t = ${R(w.t, 2)}, from ${R(w.from, 2)} to ${R(w.to, 2)}${steps ? `, stage ${stage(w.from).join(' and ')}` : ''}`, depthMm: mm(w.depth), at: w.at })), ...(o.opening && graze.size ? { touching: [...graze.keys()].slice(0, 12) } : {}) };
  }

  // Detail per screen area, from the real geometry: where does the eye find an edge, where is there nothing to look at. camera: { matrixWorld, projectionMatrixInverse } or a Camera
  function density(parts, camera, options = {}) {
    const { cols = 240, aspect = 1, tile = 12, angle = 16, world = null } = options, W = world || prepare(parts, { ...DEFAULTS, ...options }), L = W.list, rows = Math.round(cols / aspect), id = new Int32Array(cols * rows).fill(-1), N = new Float32Array(cols * rows * 3), dist = new Float32Array(cols * rows), o = new Vector3().setFromMatrixPosition(camera.matrixWorld), d = new Vector3(), t = new Vector3(), M = new Matrix4().multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse);
    const balls = L.map((p) => p.box.getBoundingSphere(new THREE.Sphere()));
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { const k = y * cols + x; d.set(((x + 0.5) / cols) * 2 - 1, 1 - ((y + 0.5) / rows) * 2, 0.5).applyMatrix4(M).sub(o).normalize(); ray.origin.copy(o); ray.direction.copy(d); let best = Infinity; for (let i = 0; i < L.length; i++) { if (ray.distanceSqToPoint(balls[i].center) > balls[i].radius ** 2 || !ray.intersectBox(L[i].box, t)) continue; if (t.distanceTo(o) > best) continue; const h = L[i].bvh.raycastFirst(ray, DS, 0, best); if (h && h.distance < best) { best = h.distance; id[k] = i; faceNormal(L[i], h.faceIndex, fN); N[k * 3] = fN.x; N[k * 3 + 1] = fN.y; N[k * 3 + 2] = fN.z; dist[k] = h.distance; } } }
    const cos = Math.cos((angle * Math.PI) / 180), edge = new Uint8Array(cols * rows); let on = 0, edges = 0; const touch = (a, b) => id[a] !== id[b] || N[a * 3] * N[b * 3] + N[a * 3 + 1] * N[b * 3 + 1] + N[a * 3 + 2] * N[b * 3 + 2] < cos; for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { const k = y * cols + x; if (id[k] < 0) continue; on++; if ((x + 1 < cols && touch(k, k + 1)) || (y + 1 < rows && touch(k, k + cols))) { edge[k] = 1; edges++; } }
    const tc = Math.ceil(cols / tile), tr = Math.ceil(rows / tile), tiles = [], blank = new Uint8Array(tc * tr), own = new Map(); for (let j = 0; j < tr; j++) for (let i = 0; i < tc; i++) { let c = 0, e = 0, k = 0; const names = new Map(); for (let y = j * tile; y < Math.min(rows, (j + 1) * tile); y++) for (let x = i * tile; x < Math.min(cols, (i + 1) * tile); x++) { k++; const q = y * cols + x; if (id[q] >= 0) { c++; names.set(id[q], (names.get(id[q]) || 0) + 1); } e += edge[q]; } if (c / k > 0.85) { tiles.push(e / c); if (e <= 1) { blank[j * tc + i] = 1; own.set(j * tc + i, [...names].sort((a, b) => b[1] - a[1])[0][0]); } } }
    const seen = new Uint8Array(tc * tr), areas = []; for (let k = 0; k < blank.length; k++) if (blank[k] && !seen[k]) { const st = [k], G = []; seen[k] = 1; while (st.length) { const q = st.pop(); G.push(q); const x = q % tc; for (const r of [x ? q - 1 : -1, x + 1 < tc ? q + 1 : -1, q - tc, q + tc]) if (r >= 0 && r < blank.length && blank[r] && !seen[r]) { seen[r] = 1; st.push(r); } } const c = new Map(); G.forEach((q) => c.set(own.get(q), (c.get(own.get(q)) || 0) + 1)); areas.push({ part: L[[...c].sort((a, b) => b[1] - a[1])[0][0]].name, share: R((G.length * tile * tile) / on), at: [R(G.reduce((s, q) => s + (q % tc) + 0.5, 0) / G.length / tc, 2), R(G.reduce((s, q) => s + Math.floor(q / tc) + 0.5, 0) / G.length / tr, 2)] }); }
    areas.sort((a, b) => b.share - a.share); const vis = new Set(id); vis.delete(-1); tiles.sort((a, b) => a - b); return { cover: R(on / (cols * rows)), partsSeen: vis.size, parts: L.length, edgeShare: R(edges / (on || 1)), medianTile: R(tiles[Math.floor(tiles.length / 2)] || 0), blankShare: R((blank.reduce((s, v) => s + v, 0) * tile * tile) / (on || 1)), blank: areas.slice(0, 6) };
  }
  return { inspect, collide, density, split, prepare };
}
