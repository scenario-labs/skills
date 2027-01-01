#!/usr/bin/env node
// Level of a game from a GLB: colliders and marks by name, written to the JSON that the simulation reads. No dependency.
// node level_json.mjs level.glb [level.json] [--force]     exit code 1 when something would be wrong without a message. --force replaces a file that is already there
// COL_box_*  COL_ball_*  COL_cylinder_*  COL_hull_*  COL_mesh_*   colliders. "oneway" in the name: solid only from above. "nocam": the camera ignores it
// MARK_spawn  MARK_patrol_01  MARK_goal ...                      places: an empty, front along +Z of the GLB
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const ARRAY = { 5120: ['Int8', 1], 5121: ['Uint8', 1], 5122: ['Int16', 2], 5123: ['Uint16', 2], 5125: ['Uint32', 4], 5126: ['Float32', 4] };
const SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const round = (x) => +x.toFixed(4);

function read(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32LE(0) !== 0x46546c67) throw new Error(`${file} is not a GLB`);
  const g = {};
  for (let o = 12; o < b.length;) {
    const n = b.readUInt32LE(o),
      type = b.readUInt32LE(o + 4),
      chunk = b.subarray(o + 8, o + 8 + n);
    if (type === 0x4e4f534a) g.json = JSON.parse(chunk);
    else if (type === 0x004e4942) g.bin = Buffer.from(chunk);
    o += 8 + n;
  }
  return g;
}
function values(g, i, scale = true) {
  const a = g.json.accessors[i],
    v = g.json.bufferViews?.[a.bufferView];
  if (!v || v.extensions || a.sparse) return null; // compressed or sparse
  const [name, bytes] = ARRAY[a.componentType],
    n = SIZE[a.type],
    stride = v.byteStride || bytes * n,
    start = (v.byteOffset || 0) + (a.byteOffset || 0),
    data = new DataView(g.bin.buffer, g.bin.byteOffset, g.bin.byteLength),
    max = scale && a.normalized ? { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 }[a.componentType] : 1,
    out = [];
  for (let r = 0; r < a.count; r++) for (let c = 0; c < n; c++) out.push(data['get' + name](start + r * stride + c * bytes, true) / max);
  return out;
}
const mul = (a, b) => Array.from({ length: 16 }, (_, k) => [0, 1, 2, 3].reduce((s, i) => s + a[i * 4 + (k % 4)] * b[(k >> 2) * 4 + i], 0));
function local(n) {
  if (n.matrix) return n.matrix;
  const [x, y, z, w] = n.rotation || [0, 0, 0, 1],
    [a, b, c] = n.scale || [1, 1, 1],
    t = n.translation || [0, 0, 0];
  return [
    (1 - 2 * (y * y + z * z)) * a,
    2 * (x * y + z * w) * a,
    2 * (x * z - y * w) * a,
    0,
    2 * (x * y - z * w) * b,
    (1 - 2 * (x * x + z * z)) * b,
    2 * (y * z + x * w) * b,
    0,
    2 * (x * z + y * w) * c,
    2 * (y * z - x * w) * c,
    (1 - 2 * (x * x + y * y)) * c,
    0,
    ...t,
    1,
  ];
}
const put = (m, x, y, z) => [0, 1, 2].map((k) => m[k] * x + m[4 + k] * y + m[8 + k] * z + m[12 + k]);
// rotation of three unit axes, as a quaternion
function quaternion([a, b, c]) {
  const t = a[0] + b[1] + c[2];
  let q;
  if (t > 0) q = [b[2] - c[1], c[0] - a[2], a[1] - b[0], 1 + t];
  else if (a[0] > b[1] && a[0] > c[2]) q = [1 + a[0] - b[1] - c[2], b[0] + a[1], c[0] + a[2], b[2] - c[1]];
  else if (b[1] > c[2]) q = [b[0] + a[1], 1 + b[1] - a[0] - c[2], c[1] + b[2], c[0] - a[2]];
  else q = [c[0] + a[2], c[1] + b[2], 1 + c[2] - a[0] - b[1], a[1] - b[0]];
  const l = Math.hypot(...q);
  return q.map((x) => +(x / l).toFixed(6)); // finer than the meters: an angle grows along a wall
}

export function level(file) {
  const g = read(file),
    { json } = g,
    N = json.nodes || [],
    errors = [],
    warnings = [],
    solids = [],
    marks = Object.create(null), // names come from the file: MARK_constructor is a name like any other
    world = [];
  const go = (i, m) => {
    world[i] = mul(m, local(N[i]));
    for (const c of N[i].children || []) go(c, world[i]);
  };
  const child = new Set(N.flatMap((n) => n.children || []));
  N.forEach((_, i) => child.has(i) || go(i, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]));

  N.forEach((n, i) => {
    const name = n.name || '',
      m = world[i];
    if (/^MARK_/i.test(name)) {
      const kind = name.slice(5).replace(/(?<![ ._\d-])[ ._\d-]*\d$/, '');
      (marks[kind] ??= []).push({ name, x: round(m[12]), y: round(m[13]), z: round(m[14]), heading: round(Math.atan2(m[8], m[10])) });
      return;
    }
    if (!/^COL_/i.test(name)) return;
    const shape = name
      .slice(4)
      .match(/^(box|ball|cylinder|hull|mesh)(?![a-z])/i)?.[1]
      .toLowerCase();
    if (!shape) return errors.push(`${name}: no such shape. Use COL_box, COL_ball, COL_cylinder, COL_hull or COL_mesh`);
    if (n.mesh === undefined) return errors.push(`${name}: a collider without a mesh`);
    const points = [],
      index = [];
    for (const p of json.meshes[n.mesh].primitives) {
      const v = p.extensions?.KHR_draco_mesh_compression ? null : values(g, p.attributes.POSITION),
        ix = v && p.indices !== undefined ? values(g, p.indices, false) : v?.slice(v.length / 3).map((_, k) => k);
      if (!v || !ix) return errors.push(`${name}: compressed. Run this before compression`);
      if ((p.mode ?? 4) !== 4) return errors.push(`${name}: not made of triangles`);
      const first = points.length / 3;
      for (const x of v) points.push(x);
      for (const x of p.indices === undefined ? Array.from({ length: v.length / 3 }, (_, k) => k) : ix) index.push(x + first);
    }
    const flags = { ...(/oneway/i.test(name) && { oneWay: true }), ...(/nocam/i.test(name) && { nocam: true }) };
    if (shape === 'hull' || shape === 'mesh') {
      const w = [],
        seen = new Map(),
        to = [];
      for (let k = 0; k < points.length; k += 3) {
        const p = put(m, points[k], points[k + 1], points[k + 2]).map(round),
          key = p.join();
        if (!seen.has(key)) seen.set(key, w.push(...p) / 3 - 1);
        to.push(seen.get(key)); // corners split for normals become one again: a body catches on open seams
      }
      const s = { name, shape, ...flags, points: w };
      if (shape === 'mesh') {
        s.index = [];
        const flip = m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5]) < 0;
        for (let k = 0; k < index.length; k += 3) {
          const [a, b, c] = [to[index[k]], to[index[k + 1]], to[index[k + 2]]];
          if (a !== b && b !== c && a !== c) s.index.push(...(flip ? [a, c, b] : [a, b, c]));
        }
        if (s.index.length > 300000) warnings.push(`${name}: ${s.index.length / 3} triangles. Is this the drawn mesh?`);
      } else if (w.length > 300) warnings.push(`${name}: a hull of ${w.length / 3} points. 40 to 100 are enough`);
      solids.push(s);
      return;
    }
    const low = [Infinity, Infinity, Infinity],
      high = [-Infinity, -Infinity, -Infinity];
    points.forEach((x, k) => {
      low[k % 3] = Math.min(low[k % 3], x);
      high[k % 3] = Math.max(high[k % 3], x);
    });
    const size = [0, 4, 8].map((c) => Math.hypot(m[c], m[c + 1], m[c + 2])),
      axes = [0, 4, 8].map((c, k) => [m[c] / size[k], m[c + 1] / size[k], m[c + 2] / size[k]]),
      dot = (a, b) => Math.abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2]);
    if (Math.max(dot(axes[0], axes[1]), dot(axes[1], axes[2]), dot(axes[0], axes[2])) > 0.01)
      return errors.push(`${name}: sheared by a scaled parent. Apply rotation and scale, or name it COL_hull`);
    const cross = [
      axes[0][1] * axes[1][2] - axes[0][2] * axes[1][1],
      axes[0][2] * axes[1][0] - axes[0][0] * axes[1][2],
      axes[0][0] * axes[1][1] - axes[0][1] * axes[1][0],
    ];
    if (cross[0] * axes[2][0] + cross[1] * axes[2][1] + cross[2] * axes[2][2] < 0) axes[2] = axes[2].map((x) => -x); // mirrored: these shapes are symmetric
    const half = [0, 1, 2].map((k) => round(Math.max(0.01, ((high[k] - low[k]) / 2) * size[k]))),
      s = { name, shape, ...flags, p: put(m, ...[0, 1, 2].map((k) => (low[k] + high[k]) / 2)).map(round), q: quaternion(axes) };
    if (shape === 'box') s.half = half;
    else if (shape === 'ball') s.r = Math.max(...half);
    else Object.assign(s, { h: round(half[1] * 2), r: Math.max(half[0], half[2]) });
    const across = shape === 'ball' ? half : [half[0], half[2]];
    if (shape !== 'box' && Math.max(...across) > Math.min(...across) * 1.05)
      warnings.push(`${name}: not round, the largest radius is taken`);
    if (s.oneWay) s.top = round(s.p[1] + [0, 1, 2].reduce((t, k) => t + Math.abs(axes[k][1]) * half[k], 0));
    solids.push(s);
  });
  for (const k in marks) marks[k].sort((a, b) => a.name.localeCompare(b.name, 'en', { numeric: true }));
  if (!solids.length) errors.push('no node named COL_*: the hero would fall forever');
  if (!marks.spawn) errors.push('no node named MARK_spawn');
  return { level: { solids, marks }, errors, warnings };
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) {
  const args = process.argv.slice(2),
    force = args.includes('--force'),
    [file, out = file?.replace(/(\.glb)?$/i, '.json')] = args.filter((a) => a !== '--force');
  if (!file || path.resolve(out) === path.resolve(file)) {
    console.error('usage: node level_json.mjs level.glb [level.json] [--force]');
    process.exit(2);
  }
  const { level: data, errors, warnings } = level(file);
  for (const w of warnings) console.log('warning  ' + w);
  for (const e of errors) console.log('ERROR    ' + e);
  const count = {};
  for (const s of data.solids) count[s.shape] = (count[s.shape] || 0) + 1;
  const list = (o) =>
    Object.entries(o)
      .map(([k, n]) => `${n} ${k}`)
      .join(', ') || 'none';
  console.log(`colliders: ${list(count)}\nmarks: ${list(Object.fromEntries(Object.entries(data.marks).map(([k, a]) => [k, a.length])))}`);
  if (errors.length) process.exit(1);
  try {
    fs.writeFileSync(out, JSON.stringify(data), { flag: force ? 'w' : 'wx' });
  } catch (e) {
    if (e.code !== 'EEXIST') throw e;
    console.log(`ERROR    ${out} is already there and was not changed. Add --force to replace it, or give another name`);
    process.exit(1);
  }
  console.log(`${out}: ${(fs.statSync(out).size / 1024).toFixed(0)} KB`);
}
