#!/usr/bin/env node
// rigcheck.mjs: reads a rigged GLB as it is on disk, before a loader repairs it in silence.
//   node rigcheck.mjs hero.glb [more.glb]     errors, warnings, facts. Exit code 1 when an error is found
//   node rigcheck.mjs --selftest hero.glb     plants 9 faults in copies held in memory, and tells which ones it finds
// Compressed files (Draco, Meshopt) must be decompressed first: npx @gltf-transform/cli copy in.glb out.glb
import fs from 'node:fs';
import path from 'node:path';

// ---------- raw GLB ----------
const ARRAY = {
  5120: ['Int8', 1, 127],
  5121: ['Uint8', 1, 255],
  5122: ['Int16', 2, 32767],
  5123: ['Uint16', 2, 65535],
  5125: ['Uint32', 4, 1],
  5126: ['Float32', 4, 1],
};
const SIZE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };

export function readGLB(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32LE(0) !== 0x46546c67) throw new Error(`${file} is not a GLB`);
  const g = { bytes: b.length };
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

// get(row, column) and set(row, column, value) through stride and normalization. null when the data is compressed
function accessor(g, i) {
  if (i === undefined) return null;
  const a = g.json.accessors[i],
    view = g.json.bufferViews?.[a.bufferView];
  if (!view || view.extensions) return null;
  const [name, bytes, top] = ARRAY[a.componentType],
    n = SIZE[a.type],
    stride = view.byteStride || bytes * n;
  const start = (view.byteOffset || 0) + (a.byteOffset || 0),
    max = a.normalized ? top : 1;
  const data = new DataView(g.bin.buffer, g.bin.byteOffset, g.bin.byteLength);
  return {
    count: a.count,
    n,
    get: (r, c) => data['get' + name](start + r * stride + c * bytes, true) / max,
    set: (r, c, x) => data['set' + name](start + r * stride + c * bytes, max === 1 ? x : Math.round(x * max), true),
  };
}

// ---------- 4x4 matrices, column major ----------
const IDENTITY = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const mul = (a, b) =>
  Array.from({ length: 16 }, (_, i) => {
    const c = i >> 2,
      r = i & 3;
    return a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
  });
const det3 = (m) => m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5]);
function inverse(m) {
  const [a, b, c, , d, e, f, , g, h, i, , x, y, z] = m,
    A = e * i - f * h,
    B = f * g - d * i,
    C = d * h - e * g,
    det = a * A + b * B + c * C;
  const o = [
    A / det,
    (c * h - b * i) / det,
    (b * f - c * e) / det,
    0,
    B / det,
    (a * i - c * g) / det,
    (c * d - a * f) / det,
    0,
    C / det,
    (b * g - a * h) / det,
    (a * e - b * d) / det,
    0,
    0,
    0,
    0,
    1,
  ];
  for (let k = 0; k < 3; k++) o[12 + k] = -(o[k] * x + o[4 + k] * y + o[8 + k] * z);
  return o;
}
function localMatrix(n) {
  if (n.matrix) return n.matrix;
  const [x, y, z, w] = n.rotation || [0, 0, 0, 1],
    [a, b, c] = n.scale || [1, 1, 1],
    [p, q, r] = n.translation || [0, 0, 0];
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
    p,
    q,
    r,
    1,
  ];
}
function worlds(json) {
  const world = [],
    parent = [],
    N = json.nodes,
    child = new Set(N.flatMap((n) => n.children || []));
  const go = (i, m, p) => {
    parent[i] = p;
    world[i] = mul(m, localMatrix(N[i]));
    for (const c of N[i].children || []) go(c, world[i], i);
  };
  N.forEach((_, i) => {
    if (!child.has(i)) go(i, IDENTITY, -1);
  });
  return { world, parent };
}
const axes = (m) => {
  const s = [0, 4, 8].map((c) => Math.hypot(m[c], m[c + 1], m[c + 2]));
  return [0, 1, 2, 4, 5, 6, 8, 9, 10].map((k) => m[k] / s[k >> 2]);
};
const matrixAt = (a, k) => Array.from({ length: 16 }, (_, c) => a.get(k, c));

// ---------- checks ----------
export function check(g) {
  const { json } = g,
    errors = [],
    warnings = [],
    facts = [],
    done = () => ({ errors, warnings, facts }),
    name = (i) => json.nodes[i].name || `#${i}`;
  if (!json.skins?.length) {
    errors.push('no skin: the model is not rigged');
    return done();
  }
  const { world, parent } = worlds(json);
  if (json.skins.some((s) => s.inverseBindMatrices !== undefined && !accessor(g, s.inverseBindMatrices))) {
    errors.push('bind matrices not read: compressed. Nothing was checked. Decompress first');
    return done();
  }
  const binds = json.skins.map((s) => {
    const a = accessor(g, s.inverseBindMatrices);
    return s.joints.map((_, k) => inverse(a ? matrixAt(a, k) : IDENTITY));
  });
  const height = Math.max(
    ...binds.map((b) => Math.max(...[12, 13, 14].map((c) => Math.max(...b.map((m) => m[c])) - Math.min(...b.map((m) => m[c]))))),
  );

  json.nodes.forEach((node, ni) => {
    if (node.skin === undefined || node.mesh === undefined) return;
    const skin = json.skins[node.skin],
      bind = binds[node.skin],
      joints = skin.joints,
      who = node.name || String(ni);

    // rest pose of the nodes against the bind pose of the skin, each relative to its parent joint
    const turned = [];
    joints.forEach((j, k) => {
      if (det3(bind[k]) < 0) errors.push(`${name(j)}: mirrored bind matrix`);
      let p = parent[j],
        pk = -1;
      while (p >= 0 && (pk = joints.indexOf(p)) < 0) p = parent[p];
      if (pk < 0) return;
      const a = axes(mul(inverse(world[p]), world[j])),
        b = axes(mul(inverse(bind[pk]), bind[k])),
        trace = a.reduce((s, x, c) => s + x * b[c], 0);
      turned.push([Math.acos(Math.max(-1, Math.min(1, (trace - 1) / 2))) * 57.2958, name(j)]);
    });
    const over = turned.filter((t) => t[0] > 150),
      moved = turned.filter((t) => t[0] > 5);
    if (over.length)
      errors.push(
        `joint turned over between bind and rest pose: ${over
          .slice(0, 4)
          .map((t) => `${t[1]} ${t[0].toFixed(0)} deg`)
          .join(', ')}`,
      );
    else if (moved.length)
      warnings.push(
        `${who}: rests in another pose than its bind pose (${moved.length} joints, up to ${Math.max(...moved.map((t) => t[0])).toFixed(0)} deg). Choose the pose for retargeting on purpose`,
      );

    json.meshes[node.mesh].primitives.forEach((prim, pi) => {
      const A = prim.attributes,
        tag = `${who}/${pi}`;
      if (A.JOINTS_0 === undefined) {
        errors.push(`${tag}: skin without JOINTS_0`);
        return;
      }
      const J = accessor(g, A.JOINTS_0),
        W = accessor(g, A.WEIGHTS_0),
        X = accessor(g, A.POSITION),
        W1 = accessor(g, A.WEIGHTS_1);
      if (!J || !W || !X) {
        errors.push(`${tag}: weights not read, compressed or missing. Decompress first`);
        return;
      }
      const n = { negative: 0, outside: 0, none: 0, off: 0, dropped: 0, twice: 0 },
        center = joints.map(() => [0, 0, 0, 0]);
      let worst = 0;
      for (let v = 0; v < W.count; v++) {
        let sum = 0,
          extra = 0;
        const seen = [];
        for (let c = 0; c < 4; c++) {
          const w = W.get(v, c),
            j = J.get(v, c);
          if (w < 0 || Number.isNaN(w)) n.negative++;
          if (w > 0) {
            if (j >= joints.length) n.outside++;
            else {
              for (let k = 0; k < 3; k++) center[j][k] += w * X.get(v, k);
              center[j][3] += w;
            }
            if (seen.includes(j)) n.twice++;
            seen.push(j);
          }
          sum += w;
        }
        if (W1) for (let c = 0; c < 4; c++) extra += W1.get(v, c);
        if (extra > 0.02) n.dropped++;
        const e = Math.abs(sum + extra - 1);
        if (sum + extra === 0) n.none++;
        else if (e > 0.01) {
          n.off++;
          worst = Math.max(worst, e);
        }
      }
      if (n.negative) errors.push(`${tag}: ${n.negative} negative or NaN weights`);
      if (n.outside) errors.push(`${tag}: ${n.outside} weights on a joint that does not exist (${joints.length} joints)`);
      if (n.none) errors.push(`${tag}: ${n.none} of ${W.count} vertices have no weight. three gives them whole to the first joint listed`);
      if (n.off)
        (worst > 0.05 || n.off > W.count * 0.01 ? errors : warnings).push(
          `${tag}: ${n.off} of ${W.count} vertices whose weights do not add up to 1 (worst ${worst.toFixed(3)}). three rescales them without a word`,
        );
      if (n.dropped) warnings.push(`${tag}: ${n.dropped} vertices use more than 4 joints. three drops the rest`);
      if (n.twice) warnings.push(`${tag}: ${n.twice} joints listed twice in a vertex`);

      // the skin of a bone must sit along the bone: catches weights painted on another limb
      const far = [];
      joints.forEach((j, k) => {
        const q = center[k];
        if (q[3] < 3) return;
        const o = bind[k],
          c = [q[0] / q[3], q[1] / q[3], q[2] / q[3]];
        let d = Math.hypot(c[0] - o[12], c[1] - o[13], c[2] - o[14]);
        for (const child of json.nodes[j].children || []) {
          const h = joints.indexOf(child);
          if (h < 0) continue;
          const u = [12, 13, 14].map((i) => bind[h][i] - o[i]),
            L = u[0] ** 2 + u[1] ** 2 + u[2] ** 2 || 1;
          const t = Math.max(0, Math.min(1, [0, 1, 2].reduce((s, i) => s + (c[i] - o[12 + i]) * u[i], 0) / L));
          d = Math.min(d, Math.hypot(...[0, 1, 2].map((i) => c[i] - o[12 + i] - t * u[i])));
        }
        far.push([d / height, name(j)]);
      });
      far.sort((a, b) => b[0] - a[0]);
      const lost = far.filter((f) => f[0] > 0.12);
      if (lost.length)
        errors.push(
          `${tag}: skin far from its bone: ${lost
            .slice(0, 3)
            .map((f) => `${f[1]} at ${(f[0] * 100).toFixed(0)}% of the height`)
            .join(', ')}`,
        );
      const tris = (prim.indices !== undefined ? json.accessors[prim.indices].count : W.count) / 3;
      facts.push(
        `${tag}: ${joints.length} joints, ${W.count} vertices, ${tris} triangles, farthest skin center ${((far[0]?.[0] || 0) * 100).toFixed(1)}% of the height, ${prim.targets?.length || 0} morph targets`,
      );
    });
  });

  // sides: a character that faces +Z has its left on +X. Facing is read from ankle to toe
  const at = (re) => {
    const i = json.nodes.findIndex((n) => re.test(n.name || ''));
    return i < 0 ? null : world[i].slice(12, 15);
  };
  const foot = at(/(left.?foot|foot[._]?l)$/i),
    toe = at(/left.?toe(base)?$|toe[._]?l$/i),
    left = at(/left.?(fore|lower).?arm$|(fore|lower).?arm[._]?l$/i),
    right = at(/right.?(fore|lower).?arm$|(fore|lower).?arm[._]?r$/i);
  if (foot && toe && left && right) {
    const f = [toe[0] - foot[0], toe[2] - foot[2]];
    if ((left[0] - right[0]) * f[1] - (left[2] - right[2]) * f[0] < 0)
      errors.push('left and right arms are swapped, or the character is mirrored');
    facts.push(`faces ${Math.abs(f[1]) > Math.abs(f[0]) ? (f[1] > 0 ? '+Z' : '-Z') : f[0] > 0 ? '+X' : '-X'}`);
  } else facts.push('sides not checked: bone names not recognized');

  for (const clip of json.animations || []) {
    const lost = clip.channels.filter((c) => c.target.node === undefined).length,
      joints = new Set(json.skins.flatMap((s) => s.joints));
    const still = clip.channels.filter((c) => {
      if (!joints.has(c.target.node) || c.target.path === 'weights') return false;
      const a = accessor(g, clip.samplers[c.sampler].output);
      if (!a) return false;
      for (let r = 1; r < a.count; r++) for (let k = 0; k < a.n; k++) if (Math.abs(a.get(r, k) - a.get(0, k)) > 1e-4) return false;
      return true;
    }).length;
    if (lost) warnings.push(`clip ${clip.name}: ${lost} channels without a node`);
    if (still > clip.channels.length * 0.4)
      warnings.push(`clip ${clip.name}: ${still} of ${clip.channels.length} tracks never move. Keep one key of each with slim(): a removed track pulls its bone to the rest pose in a blend`);
  }
  if (g.bytes > 8e6) warnings.push(`${(g.bytes / 1e6).toFixed(0)} MB on disk: resize and compress the textures before anything else`);
  return done();
}

// ---------- planted faults ----------
export function selftest(file) {
  const source = readGLB(file),
    copy = () => ({ json: structuredClone(source.json), bin: Buffer.from(source.bin), bytes: source.bytes });
  const plant = (label, want, damage) => {
    const g = copy(),
      { json } = g;
    let best = null; // the largest skinned primitive
    for (const n of json.nodes)
      if (n.skin !== undefined && n.mesh !== undefined)
        for (const p of json.meshes[n.mesh].primitives)
          if (p.attributes.JOINTS_0 !== undefined) {
            const c = json.accessors[p.attributes.POSITION].count;
            if (!best || c > best.c) best = { c, p, skin: json.skins[n.skin] };
          }
    const { p, skin } = best,
      J = accessor(g, p.attributes.JOINTS_0),
      W = accessor(g, p.attributes.WEIGHTS_0),
      bind = accessor(g, skin.inverseBindMatrices);
    if (!J || !W) throw new Error('compressed file: decompress it first');
    const joint = (re) => {
      const i = skin.joints.findIndex((j) => re.test(json.nodes[j].name || ''));
      if (i < 0) throw new Error(`no joint named like ${re}`);
      return i;
    };
    const owned = (k, max) => {
      const o = [];
      for (let v = 0; v < W.count && o.length < max; v++)
        for (let c = 0; c < 4; c++) if (J.get(v, c) === k && W.get(v, c) >= 0.5) o.push(v);
      return o;
    };
    const none = damage({ g, json, skin, J, W, bind, joint, owned, signed: json.accessors[p.attributes.WEIGHTS_0].componentType === 5126 });
    if (none) return { label, skipped: true, message: none };
    const r = check(g),
      hit = [...r.errors, ...r.warnings].find((m) => want.test(m));
    return { label, found: !!hit, message: hit || r.errors[0] || 'nothing reported' };
  };
  const HAND = /right.?hand$|hand[._]?r$/i,
    FOREARM = /left.?(fore|lower).?arm$|(fore|lower).?arm[._]?l$/i,
    FOOT = /left.?foot$|foot[._]?l$/i;
  return [
    plant('200 vertices at 60% of their weight', /add up to 1/, ({ W, joint, owned }) => {
      for (const v of owned(joint(FOREARM), 200)) for (let c = 0; c < 4; c++) W.set(v, c, W.get(v, c) * 0.6);
    }),
    plant('60 vertices without weight', /no weight/, ({ J, W, joint, owned }) => {
      for (const v of owned(joint(HAND), 60))
        for (let c = 0; c < 4; c++) {
          W.set(v, c, 0);
          J.set(v, c, 0);
        }
    }),
    plant('one negative weight', /negative/, ({ W, signed }) => {
      if (!signed) return 'weights are whole numbers without a sign, this fault cannot exist';
      if (W.get(0, 0) >= 0) W.set(0, 0, -0.5);
    }),
    plant('forearm bind turned 180 degrees', /turned over/, ({ bind, joint }) => {
      const k = joint(FOREARM),
        m = matrixAt(bind, k);
      for (let c = 0; c < 4; c++) {
        m[c * 4] *= -1;
        m[c * 4 + 2] *= -1;
      }
      m.forEach((x, c) => bind.set(k, c, x));
    }),
    plant('forearm bind mirrored', /mirrored bind/, ({ bind, joint }) => {
      const k = joint(FOREARM),
        m = matrixAt(bind, k);
      for (let c = 0; c < 4; c++) m[c * 4] *= -1;
      m.forEach((x, c) => bind.set(k, c, x));
    }),
    plant('half of the right hand painted on the left foot', /far from its bone/, ({ J, W, joint, owned }) => {
      const k = joint(FOOT);
      for (const v of owned(joint(HAND), 1e9))
        for (let c = 0; c < 4; c++) {
          J.set(v, c, c ? 0 : k);
          W.set(v, c, c ? 0 : 1);
        }
    }),
    plant('30 weights on a joint that does not exist', /does not exist/, ({ J, W, skin }) => {
      for (let v = 0; v < 30; v++) for (let c = 0; c < 4; c++) if (W.get(v, c) > 0) J.set(v, c, skin.joints.length + 3);
    }),
    plant('arm names exchanged', /swapped/, ({ json }) => {
      for (const n of json.nodes)
        if (/arm|hand|shoulder/i.test(n.name || '')) n.name = n.name.replace(/left|right/i, (s) => (/left/i.test(s) ? 'Right' : 'Left'));
    }),
    plant('no skin at all', /not rigged/, ({ json }) => {
      delete json.skins;
    }),
  ];
}

// ---------- command line ----------
if (process.argv[1] && fs.realpathSync(process.argv[1]).endsWith('rigcheck.mjs')) {
  const args = process.argv.slice(2),
    files = args.filter((a) => !a.startsWith('--'));
  if (!files.length) {
    console.log('node rigcheck.mjs hero.glb [more.glb]\nnode rigcheck.mjs --selftest hero.glb');
    process.exit(2);
  }
  let bad = false;
  for (const f of files) {
    if (args.includes('--selftest')) {
      const r = selftest(f),
        tried = r.filter((t) => !t.skipped);
      for (const t of r) console.log(`${t.skipped ? 'n/a   ' : t.found ? 'found ' : 'MISSED'} ${t.label}: ${t.message}`);
      console.log(
        `${path.basename(f)}: ${tried.filter((t) => t.found).length} of ${tried.length} planted faults found; the file itself: ${check(readGLB(f)).errors.length} errors`,
      );
      bad ||= tried.some((t) => !t.found);
      continue;
    }
    const r = check(readGLB(f));
    console.log(`\n${path.basename(f)}: ${r.errors.length ? 'FAIL' : 'pass'}`);
    for (const m of r.errors) console.log(`  ERROR ${m}`);
    for (const m of r.warnings) console.log(`  warn  ${m}`);
    for (const m of r.facts) console.log(`  info  ${m}`);
    bad ||= r.errors.length > 0;
  }
  process.exitCode = bad ? 1 : 0;
}
