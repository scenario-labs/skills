#!/usr/bin/env node
// Text-to-motion models often return NPZ (NumPy arrays), which no web loader reads. This writes the take as a GLB: a skeleton in T-pose plus one clip.
//   node npz_to_glb.mjs take.npz out.glb [--fps 30] [--name walk] [--skeleton FILE.json]
// Expects local_rot_mats [frames, joints, 3, 3], root_positions [frames, 3], posed_joints [frames, joints, 3], optional foot_contacts [frames, 6].
// Contact flags go to asset.extras.contacts as six strings of 0 and 1: left heel, toe, toe end, right heel, toe, toe end.
import fs from 'node:fs';

const hand = (s) =>
  [
    'Thumb1',
    'Thumb2',
    'Thumb3',
    'ThumbEnd',
    ...['Index', 'Middle', 'Ring', 'Pinky'].flatMap((f) => ['1', '2', '3', '4', 'End'].map((n) => f + n)),
  ].map((n, i) => [`${s}Hand${n}`, /1$/.test(n) ? `${s}Hand` : null]);
const arm = (s) => [
  [`${s}Shoulder`, 'Chest'],
  [`${s}Arm`, `${s}Shoulder`],
  [`${s}ForeArm`, `${s}Arm`],
  [`${s}Hand`, `${s}ForeArm`],
  ...hand(s),
];
const leg = (s) => [
  [`${s}Leg`, 'Hips'],
  [`${s}Shin`, `${s}Leg`],
  [`${s}Foot`, `${s}Shin`],
  [`${s}ToeBase`, `${s}Foot`],
  [`${s}ToeEnd`, `${s}ToeBase`],
];
// 77 joints, in the order the arrays use. A null parent means the joint before it.
const SOMA77 = [
  ['Hips', undefined],
  ['Spine1', 'Hips'],
  ['Spine2', 'Spine1'],
  ['Chest', 'Spine2'],
  ['Neck1', 'Chest'],
  ['Neck2', 'Neck1'],
  ['Head', 'Neck2'],
  ['HeadEnd', 'Head'],
  ['Jaw', 'Head'],
  ['LeftEye', 'Head'],
  ['RightEye', 'Head'],
  ...arm('Left'),
  ...arm('Right'),
  ...leg('Left'),
  ...leg('Right'),
].map(([n, p], i, a) => [n, p === null ? a[i - 1][0] : p]);

export function readNpz(file) {
  // NPZ is a ZIP of NPY files; only stored (uncompressed) and deflated members exist
  const b = fs.readFileSync(file),
    out = {};
  let e = b.length - 22;
  while (e >= 0 && b.readUInt32LE(e) !== 0x06054b50) e--;
  if (e < 0) throw new Error('not an NPZ file');
  let o = b.readUInt32LE(e + 16);
  const count = b.readUInt16LE(e + 10);
  for (let i = 0; i < count; i++) {
    const method = b.readUInt16LE(o + 10),
      size = b.readUInt32LE(o + 20),
      nl = b.readUInt16LE(o + 28),
      name = b.toString('utf8', o + 46, o + 46 + nl),
      at = b.readUInt32LE(o + 42),
      start = at + 30 + b.readUInt16LE(at + 26) + b.readUInt16LE(at + 28);
    const raw = b.subarray(start, start + size);
    out[name.replace(/\.npy$/, '')] = npy(method ? inflate(raw) : raw, name);
    o += 46 + nl + b.readUInt16LE(o + 30) + b.readUInt16LE(o + 32);
  }
  return out;
}
const { inflateRawSync: inflate } = await import('node:zlib');
function npy(b, name) {
  const v = b[6],
    hl = v === 1 ? b.readUInt16LE(8) : b.readUInt32LE(8),
    s = v === 1 ? 10 : 12,
    h = b.toString('latin1', s, s + hl),
    type = /'descr': '([^']+)'/.exec(h)[1],
    shape = /'shape': \(([^)]*)\)/
      .exec(h)[1]
      .split(',')
      .map((x) => x.trim())
      .filter(Boolean)
      .map(Number);
  if (/'fortran_order': True/.test(h)) throw new Error(`${name}: column order is not supported`);
  const d = b.subarray(s + hl),
    n = shape.reduce((a, c) => a * c, 1),
    get = {
      '<f4': (i) => d.readFloatLE(i * 4),
      '<f8': (i) => d.readDoubleLE(i * 8),
      '|b1': (i) => d[i],
      '<i8': (i) => Number(d.readBigInt64LE(i * 8)),
      '<i4': (i) => d.readInt32LE(i * 4),
    }[type];
  if (!get) throw new Error(`${name}: type ${type} is not supported`);
  return { shape, data: Float64Array.from({ length: n }, (_, i) => get(i)) };
}
const quat = (m) => {
  // row-major 3x3 to x, y, z, w
  const [a, b, c, d, e, f, g, h, i] = m,
    t = a + e + i;
  let q;
  if (t > 0) {
    const s = Math.sqrt(t + 1) * 2;
    q = [(h - f) / s, (c - g) / s, (d - b) / s, s / 4];
  } else if (a > e && a > i) {
    const s = Math.sqrt(1 + a - e - i) * 2;
    q = [s / 4, (b + d) / s, (c + g) / s, (h - f) / s];
  } else if (e > i) {
    const s = Math.sqrt(1 + e - a - i) * 2;
    q = [(b + d) / s, s / 4, (f + h) / s, (c - g) / s];
  } else {
    const s = Math.sqrt(1 + i - a - e) * 2;
    q = [(c + g) / s, (f + h) / s, s / 4, (d - b) / s];
  }
  const l = Math.hypot(...q);
  return q.map((x) => x / l);
};
export function convert(file, { fps = 30, name = 'take', skeleton = SOMA77 } = {}) {
  const z = readNpz(file),
    L = z.local_rot_mats,
    R = z.root_positions,
    J = z.posed_joints;
  if (!L || !R || !J)
    throw new Error(`arrays found: ${Object.keys(z).join(', ')}. local_rot_mats, root_positions and posed_joints are needed`);
  const [n, nj] = L.shape;
  if (nj !== skeleton.length)
    throw new Error(`the file has ${nj} joints and the skeleton ${skeleton.length}: pass --skeleton with [[name, parentName], ...]`);
  const parent = skeleton.map(([, p]) => skeleton.findIndex(([q]) => q === p)),
    mat = (i, j) => L.data.subarray((i * nj + j) * 9, (i * nj + j) * 9 + 9),
    pos = (i, j) => J.data.subarray((i * nj + j) * 3, (i * nj + j) * 3 + 3);
  // bone offsets: the child's position seen from its parent, read from frame 0 where it is exact and checked on the last frame
  const world = (i) => {
    const W = [];
    for (let j = 0; j < nj; j++) {
      const m = mat(i, j),
        p = W[parent[j]];
      W[j] = p
        ? Array.from(
            { length: 9 },
            (_, k) =>
              p[Math.floor(k / 3) * 3] * m[k % 3] +
              p[Math.floor(k / 3) * 3 + 1] * m[3 + (k % 3)] +
              p[Math.floor(k / 3) * 3 + 2] * m[6 + (k % 3)],
          )
        : [...m];
    }
    return W;
  };
  const offsets = (i) => {
    const W = world(i);
    return parent.map((p, j) => {
      if (p < 0) return [0, 0, 0];
      const a = pos(i, j),
        b = pos(i, p),
        d = [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
        w = W[p];
      return [0, 1, 2].map((k) => w[k] * d[0] + w[3 + k] * d[1] + w[6 + k] * d[2]);
    });
  };
  const off = offsets(0),
    last = offsets(n - 1),
    drift = Math.max(...off.flatMap((o, j) => o.map((x, k) => Math.abs(x - last[j][k]))));
  if (drift > 1e-3)
    throw new Error(`bone lengths change by ${drift.toFixed(4)} m along the take: joint order or rotation layout is not the expected one`);
  const rest = parent.map(() => 0);
  let low = 0;
  parent.forEach((p, j) => {
    rest[j] = (p < 0 ? 0 : rest[p]) + off[j][1];
    low = Math.min(low, rest[j]);
  });
  const bufs = [],
    views = [],
    accs = [];
  let at = 0;
  const put = (arr, type, minmax) => {
    const b = Buffer.from(Float32Array.from(arr).buffer);
    views.push({ buffer: 0, byteOffset: at, byteLength: b.length });
    bufs.push(b);
    at += b.length;
    accs.push({
      bufferView: views.length - 1,
      componentType: 5126,
      count: arr.length / { SCALAR: 1, VEC3: 3, VEC4: 4 }[type],
      type,
      ...(minmax ? { min: [arr[0]], max: [arr[arr.length - 1]] } : {}),
    });
    return accs.length - 1;
  };
  const time = put(
      Array.from({ length: n }, (_, i) => i / fps),
      'SCALAR',
      true,
    ),
    samplers = [],
    channels = [],
    add = (node, path, output) => {
      samplers.push({ input: time, output, interpolation: 'LINEAR' });
      channels.push({ sampler: samplers.length - 1, target: { node, path } });
    };
  add(0, 'translation', put([...R.data], 'VEC3'));
  for (let j = 0; j < nj; j++) {
    const o = [];
    let prev = null;
    for (let i = 0; i < n; i++) {
      let q = quat(mat(i, j));
      if (prev && q.reduce((s, x, k) => s + x * prev[k], 0) < 0) q = q.map((x) => -x);
      prev = q;
      o.push(...q);
    }
    add(j, 'rotation', put(o, 'VEC4'));
  }
  const nodes = skeleton.map(([nm], j) => ({
      name: nm,
      translation: j ? off[j] : [0, -low, 0],
      ...(parent.includes(j) ? { children: parent.map((p, k) => (p === j ? k : -1)).filter((k) => k > 0) } : {}),
    })),
    c = z.foot_contacts;
  const contacts =
    c && Array.from({ length: c.shape[1] }, (_, k) => Array.from({ length: n }, (_, i) => (c.data[i * c.shape[1] + k] ? 1 : 0)).join(''));
  const json = {
    asset: { version: '2.0', generator: 'npz_to_glb.mjs', extras: { fps, contacts } },
    scene: 0,
    scenes: [{ nodes: [0] }],
    nodes,
    animations: [{ name, samplers, channels }],
    accessors: accs,
    bufferViews: views,
    buffers: [{ byteLength: at }],
  };
  let j = Buffer.from(JSON.stringify(json));
  j = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)]);
  const head = (len, tag) => {
      const h = Buffer.alloc(8);
      h.writeUInt32LE(len, 0);
      h.writeUInt32LE(tag, 4);
      return h;
    },
    top = Buffer.alloc(12);
  top.writeUInt32LE(0x46546c67, 0);
  top.writeUInt32LE(2, 4);
  top.writeUInt32LE(28 + j.length + at, 8);
  return {
    glb: Buffer.concat([top, head(j.length, 0x4e4f534a), j, head(at, 0x004e4942), ...bufs]),
    frames: n,
    joints: nj,
    seconds: (n - 1) / fps,
    drift,
    contacts: !!c,
  };
}
if (process.argv[1]?.endsWith('npz_to_glb.mjs')) {
  const a = process.argv.slice(2),
    opt = {},
    files = [];
  for (let i = 0; i < a.length; i++) a[i].startsWith('--') ? (opt[a[i].slice(2)] = a[++i]) : files.push(a[i]);
  if (files.length !== 2) {
    console.log('node npz_to_glb.mjs take.npz out.glb [--fps 30] [--name walk] [--skeleton FILE.json]');
    process.exit(1);
  }
  if (fs.existsSync(files[1])) {
    console.error(`${files[1]} exists: choose another name`);
    process.exit(1);
  }
  const { glb, ...info } = convert(files[0], {
    fps: +(opt.fps || 30),
    name: opt.name,
    ...(opt.skeleton ? { skeleton: JSON.parse(fs.readFileSync(opt.skeleton)) } : {}),
  });
  fs.writeFileSync(files[1], glb);
  console.log(JSON.stringify({ out: files[1], bytes: glb.length, ...info }));
}
