// Gates for a place made of splats. Each returns { ok, ... } with the numbers behind the answer. Run them on the page itself, once it has drawn a frame.
import { T } from './air.js';
import { footing } from './splat.js';
const f = (v, n = 3) => +v.toFixed(n);

// Does an object stand on the scanned floor? The lowest point in each quarter of its footprint, against the floor under it. object: a mesh or a group, or { geometry, part, cut } for a part of a joined scan. cut: the height up to which its own ground was cut away.
export function contact(object, floor, { gap = 0.015, sink = 0.03 } = {}) {
  const feet = footing(object, floor); // judged as measured, rounded for the report only
  return {
    ok: feet.every((p) => p && p.gap <= gap && p.gap >= -sink),
    feet: feet.map((p) => p && { x: f(p.x, 2), z: f(p.z, 2), gap: f(p.gap, 4) }),
    limits: { gap, sink },
  };
}

// Can a visitor enter an object, or come to where the scan has no ground? Random walks, then straight runs at every object and at the edge, at 60 and at 10 frames per second.
// solids: what the walker was given. edge: meters of scanned floor that must be left around the body.
export function escape(walker, floor, { solids = walker.solids, start = [0, 0], walks = 1000, seconds = 30, charges = 72, edge = 0.15, seed = 1 } = {}) {
  const keep = { p: walker.p.clone(), y: walker.y, yaw: walker.yaw, way: walker.way },
    rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647,
    v = new T.Vector3(),
    bad = { object: 0, edge: 0 },
    first = [],
    seen = new Set(),
    ring = Array.from({ length: 8 }, (_, i) => [Math.sin((i * Math.PI) / 4) * edge, Math.cos((i * Math.PI) / 4) * edge]),
    inside = (x, z) => solids.some((s) => (v.set(x, 0, z).applyMatrix4(s.inv), Math.abs(v.x - s.x) < s.hx && Math.abs(v.z - s.z) < s.hz)),
    held = (x, z) => ring.every(([a, b]) => floor.found[floor.id(x + a, z + b)] === 1),
    put = (x, z, yaw) => {
      walker.p.set(x, 0, z);
      walker.y = null;
      walker.yaw = yaw;
    },
    step = (dt, kind) => {
      walker.move(dt, 1, 0);
      const { x, z } = walker.p;
      seen.add(floor.id(x, z));
      const why = inside(x, z) ? 'object' : held(x, z) ? null : 'edge';
      if (!why) return true;
      bad[why]++;
      if (first.length < 5) first.push({ kind, why, x: f(x, 2), z: f(z, 2) });
      return false;
    };
  let meters = 0,
    runs = 0;
  walker.way = 0;
  for (let n = 0; n < walks; n++) {
    put(...start, rnd() * 6.283);
    const dt = n % 2 ? 1 / 60 : 0.1;
    for (let t = 0, turn = 0; t < seconds; t += dt) {
      if ((turn -= dt) < 0) {
        turn = 0.5 + rnd() * 3;
        walker.yaw += (rnd() - 0.5) * 4;
      }
      if (!step(dt, 'walk')) break;
    }
  }
  const open = [];
  floor.open.forEach((o, c) => o && open.push([((c % floor.n) + 0.5) * floor.cell - floor.half, (Math.floor(c / floor.n) + 0.5) * floor.cell - floor.half]));
  const free = open.filter(([x, z]) => !inside(x, z));
  const run = (x, z, yaw, dt) => {
    put(x, z, yaw);
    runs++;
    for (let t = 0; t < 6; t += dt) if (!step(dt, 'charge')) break;
  };
  for (const s of solids) {
    const c = new T.Vector3(s.x, 0, s.z).applyMatrix4(s.inv.clone().invert());
    for (let i = 0; i < charges; i++) {
      const a = (i / charges) * 6.283,
        at = [1, 1.5, 2, 3].map((d) => [c.x + Math.sin(a) * (d + Math.min(s.hx, s.hz)), c.z + Math.cos(a) * (d + Math.min(s.hx, s.hz))]).find(([x, z]) => floor.isOpen(x, z) && !inside(x, z));
      if (at) run(...at, Math.atan2(at[0] - c.x, at[1] - c.z), i % 2 ? 1 / 60 : 0.1); // the walker goes to -z at yaw 0
    }
  }
  for (let i = 0; i < charges * 4 && free.length; i++) run(...free[Math.floor(rnd() * free.length)], (i / charges) * 6.283, i % 2 ? 1 / 60 : 0.1);
  meters = walker.way;
  walker.p.copy(keep.p);
  Object.assign(walker, { y: keep.y, yaw: keep.yaw, way: keep.way });
  const share = free.filter(([x, z]) => seen.has(floor.id(x, z))).length / Math.max(1, free.length); // a walker that is stuck passes everything else
  return { ok: !bad.object && !bad.edge && share > 0.5 && runs >= charges * 4, bad, first, walks, charges: runs, km: f(meters / 1000, 1), floorVisited: f(share, 2) };
}

// Are the splats drawn from far to near? Reads the order the last frame used. late: share of the splats in view that are drawn after one that is nearer by more than 2% of its distance and 5 cm. missing: splats that the order has dropped
export async function order(object, renderer, camera, { near = 30, limit = 0.01 } = {}) {
  const A = object._sort.orderAttribute,
    O = renderer.backend.isWebGLBackend ? A.array : new Uint32Array(await renderer.getArrayBufferAsync(A)),
    P = object.splatGeometry.attributes.position.array,
    n = P.length / 3,
    had = new Uint8Array(n),
    m = new T.Matrix4().multiplyMatrices(camera.matrixWorldInverse, object.matrixWorld).elements,
    tan = Math.tan((camera.fov * Math.PI) / 360);
  let lost = n,
    seen = 0,
    late = 0,
    low = Infinity;
  for (let i = 0; i < n; i++) {
    const j = O[i];
    if (j < n && !had[j]) {
      had[j] = 1;
      lost--;
    }
    const x = P[j * 3],
      y = P[j * 3 + 1],
      z = P[j * 3 + 2],
      d = -(m[2] * x + m[6] * y + m[10] * z + m[14]);
    if (d < 0.2 || d > near || Math.abs(m[1] * x + m[5] * y + m[9] * z + m[13]) > d * tan || Math.abs(m[0] * x + m[4] * y + m[8] * z + m[12]) > d * tan * camera.aspect) continue;
    seen++;
    if (d > low * 1.02 + 0.05) late++;
    low = Math.min(low, d);
  }
  return { ok: late / Math.max(1, seen) < limit && lost === 0, late: f(late / Math.max(1, seen), 4), missing: lost, inView: seen, limit };
}

// Megabytes of the running page. js: the arrays of the scan, counted. gpu: what the renderer has created, textures and shadow maps included. heap: Chrome only.
export function memory(renderer, objects, { limit = 500 } = {}) {
  const held = new Set(),
    walk = (o, deep) => {
      if (!o || typeof o !== 'object' || deep > 6 || held.has(o)) return;
      if (ArrayBuffer.isView(o)) return void held.add(o.buffer);
      if (o.isObject3D && deep) return;
      held.add(o);
      for (const k of Object.keys(o)) if (k !== 'parent' && k !== 'children') walk(o[k], deep + 1);
    };
  for (const o of [objects].flat()) walk(o, 0);
  let js = 0;
  for (const b of held) if (b instanceof ArrayBuffer) js += b.byteLength;
  const MB = (v) => Math.round(v / 1e6),
    gpu = renderer.info.memory.total;
  return { ok: (js + gpu) / 1e6 < limit, js: MB(js), gpu: MB(gpu), heap: performance.memory ? MB(performance.memory.usedJSHeapSize) : null, limit };
}

// The same neutral patch in two captures, read from the picture. a and b: centers of the patches, both in view and lit alike. Draws one frame, reads px pixels around each, as values from 0 to 255.
export function colorMatch(renderer, scene, camera, a, b, { px = 9, limit = 3 } = {}) {
  renderer.render(scene, camera);
  const { width: w, height: h } = renderer.domElement,
    g = new OffscreenCanvas(w, h).getContext('2d'),
    read = (at) => {
      const p = new T.Vector3(...at).project(camera),
        x = Math.round((p.x * 0.5 + 0.5) * w - px / 2),
        y = Math.round((0.5 - p.y * 0.5) * h - px / 2);
      if (Math.abs(p.x) > 1 || Math.abs(p.y) > 1 || p.z > 1) throw new Error('colorMatch: a patch is outside the picture');
      const D = g.getImageData(x, y, px, px).data;
      return [0, 1, 2].map((k) => D.reduce((s, v, i) => s + (i % 4 === k ? v : 0), 0) / (px * px));
    };
  g.drawImage(renderer.domElement, 0, 0);
  const A = read(a),
    B = read(b),
    difference = A.map((v, k) => f(B[k] - v, 1));
  return { ok: Math.max(...difference.map(Math.abs)) <= limit, a: A.map(Math.round), b: B.map(Math.round), difference, limit };
}
