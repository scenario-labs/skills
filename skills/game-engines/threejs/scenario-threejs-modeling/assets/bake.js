// bake.js: seeds, noise and per vertex occlusion, computed once at build time. Needs three-mesh-bvh.
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
// The same name always gives the same number: a part keeps its look when others are added before it
export const named = (text) => { let h = 2166136261; for (const c of text) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h >>> 0) / 4294967296; };

// Occlusion of an assembly into base.w: every part sees every other. items: [{ geometry, matrix }]. Rays start on the surface and stop at `dist`.
// Vertices closer than `cell` that face the same way share one value: larger is faster and softer. receive: false on an item keeps it clean (dials, glass).
// It is a value per vertex: a big face with no vertex inside it spreads what its center sees. Give such a face a few rows.
// A vertex buried in its neighbor sees back faces: it takes the value around it, or its whole triangle would turn black.
export function occlusion(items, { rays = 24, dist = 0.12, extra = [], strength = 1, cell = 0.004 } = {}) {
  const t0 = performance.now(), soup = [...items, ...extra].map(({ geometry: g, matrix }) => { const o = new THREE.BufferGeometry(); o.setAttribute('position', g.attributes.position.clone()); o.setIndex(g.index ? Array.from(g.index.array) : [...Array(g.attributes.position.count).keys()]); return o.applyMatrix4(matrix); });
  const all = mergeGeometries(soup), bvh = new MeshBVH(all, { maxLeafSize: 8 }), dirs = Array.from({ length: rays }, (_, i) => { const u = (i + 0.5) / rays, r = Math.sqrt(u), f = i * 2.399963; return [r * Math.cos(f), r * Math.sin(f), Math.sqrt(1 - u)]; });
  const ray = new THREE.Ray(), n = new THREE.Vector3(), p = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), nm = new THREE.Matrix3(); let cast = 0;
  for (const { geometry: g, matrix, receive = true } of items) {
    if (!receive) continue;
    const P = g.attributes.position, N = g.attributes.normal, B = g.attributes.base, o = new Float32Array(P.count), memo = new Map(); nm.getNormalMatrix(matrix);
    for (let i = 0; i < P.count; i++) {
      p.fromBufferAttribute(P, i).applyMatrix4(matrix); n.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); const key = `${Math.round(p.x / cell)},${Math.round(p.y / cell)},${Math.round(p.z / cell)},${Math.round(n.x * 3)},${Math.round(n.y * 3)},${Math.round(n.z * 3)}`; let v = memo.get(key);
      if (v === undefined) {
        a.set(Math.abs(n.x) < 0.8 ? 1 : 0, Math.abs(n.x) < 0.8 ? 0 : 1, 0).cross(n).normalize(); b.crossVectors(n, a); let h = 0, inside = 0; const f = (i * 0.754877) % 1 * 6.2832, c = Math.cos(f), s = Math.sin(f);
        for (const d of dirs) { const x = d[0] * c - d[1] * s, y = d[0] * s + d[1] * c; ray.origin.copy(p).addScaledVector(n, 3e-4); ray.direction.set(a.x * x + b.x * y + n.x * d[2], a.y * x + b.y * y + n.y * d[2], a.z * x + b.z * y + n.z * d[2]); const q = bvh.raycastFirst(ray, THREE.DoubleSide, 0, dist); cast++; if (q) { h += 1 - (q.distance / dist) ** 2 * 0.6; if (q.face.normal.dot(ray.direction) > 0) inside++; } }
        v = inside > rays * 0.4 ? -1 : 1 - (h / rays) * strength; memo.set(key, v);
      } o[i] = v;
    }
    const X = g.index; for (let it = 0; it < 10 && X; it++) { let left = 0; const add = new Map(); for (let t = 0; t < X.count; t += 3) for (let e = 0; e < 3; e++) { const u = X.getX(t + e), w = X.getX(t + ((e + 1) % 3)); for (const [x, y] of [[u, w], [w, u]]) if (o[x] < 0 && o[y] >= 0) { const q = add.get(x) || [0, 0]; q[0] += o[y]; q[1]++; add.set(x, q); } } for (const [i, q] of add) o[i] = q[0] / q[1]; for (const v of o) if (v < 0) left++; if (!add.size || !left) break; }
    for (let i = 0; i < P.count; i++) B.setW(i, Math.max(0, o[i] < 0 ? 0.55 : o[i]));
  }
  return { ms: Math.round(performance.now() - t0), rays: cast, tris: all.index.count / 3 };
}

// Bake once, ship one byte per vertex: seconds at build time, nothing at load. The byte count tells you when the model changed and the file is stale.
export const packOcclusion = (items) => { const n = items.reduce((s, { geometry: g }) => s + g.attributes.base.count, 0), out = new Uint8Array(n); let k = 0; for (const { geometry: g } of items) for (let i = 0, B = g.attributes.base; i < B.count; i++) out[k++] = Math.round(B.getW(i) * 255); return out; };
export function applyOcclusion(items, bytes) { const n = items.reduce((s, { geometry: g }) => s + g.attributes.base.count, 0); if (bytes.length !== n) return false; let k = 0; for (const { geometry: g } of items) for (let i = 0, B = g.attributes.base; i < B.count; i++) B.setW(i, bytes[k++] / 255); return true; }
