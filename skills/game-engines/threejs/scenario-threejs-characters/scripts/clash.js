// clash.js: does one part of the body pass through another? Skins the mesh on the CPU, labels each vertex with its body part, and measures how deep a part goes behind the surface of another. Then opens the arms by what is missing.
import * as THREE from 'three';
import { UP, worldPos, worldQuat, setWorldQuat, sample } from './rig.js';

const GROUP = {
  lHand: 'lHand',
  lFore: 'lFore',
  lArm: 'lArm',
  rHand: 'rHand',
  rFore: 'rFore',
  rArm: 'rArm',
  head: 'head',
  neck: 'head',
  hips: 'torso',
  spine0: 'torso',
  spine1: 'torso',
  spine2: 'torso',
  lClav: 'torso',
  rClav: 'torso',
  lThigh: 'lThigh',
  lShin: 'lShin',
  lFoot: 'lFoot',
  lToe: 'lFoot',
  rThigh: 'rThigh',
  rShin: 'rShin',
  rFoot: 'rFoot',
  rToe: 'rFoot',
};
const CELL = 0.05;
export const PAIRS = [
  [
    ['lHand', 'lFore'],
    ['torso', 'head', 'lThigh', 'rThigh', 'rHand', 'rFore', 'rArm'],
  ],
  [
    ['rHand', 'rFore'],
    ['torso', 'head', 'lThigh', 'rThigh', 'lArm'],
  ],
  [
    ['lThigh', 'lShin', 'lFoot'],
    ['rThigh', 'rShin', 'rFoot'],
  ],
];

export class Clash {
  // step: use one vertex in step for the part that moves in; the surface it is tested against always keeps every vertex
  constructor(rig, { step = 2, touch = 0.03 } = {}) {
    this.rig = rig;
    this.step = step;
    this.parts = {};
    this.n = 0;
    const at = new Map();
    for (const k in rig.bone) if (rig.bone[k] && GROUP[k]) at.set(rig.bone[k], GROUP[k]);
    this.sets = [];
    for (const m of rig.meshes) {
      const g = m.geometry,
        n = g.attributes.position.count,
        sk = m.skeleton,
        label = sk.bones.map((b) => {
          while (b && !at.has(b)) b = b.parent;
          return b ? at.get(b) : 'torso';
        }),
        si = g.attributes.skinIndex,
        sw = g.attributes.skinWeight,
        idx = new Uint16Array(n * 4),
        wgt = new Float32Array(n * 4),
        part = new Array(n);
      for (let i = 0; i < n; i++) {
        let best = -1;
        for (let c = 0; c < 4; c++) {
          idx[i * 4 + c] = si.getComponent(i, c);
          const w = (wgt[i * 4 + c] = sw.getComponent(i, c));
          if (w > best) {
            best = w;
            part[i] = label[idx[i * 4 + c]];
          }
        }
        (this.parts[part[i]] ??= []).push(this.n + i);
      }
      const p0 = new Float32Array(n * 3),
        n0 = new Float32Array(n * 3),
        v = new THREE.Vector3(),
        nm = new THREE.Matrix3().getNormalMatrix(m.bindMatrix);
      for (let i = 0; i < n; i++) {
        v.fromBufferAttribute(g.attributes.position, i)
          .applyMatrix4(m.bindMatrix)
          .toArray(p0, i * 3);
        v.fromBufferAttribute(g.attributes.normal, i)
          .applyMatrix3(nm)
          .normalize()
          .toArray(n0, i * 3);
      }
      this.sets.push({ m, n, from: this.n, idx, wgt, p0, n0 });
      this.n += n;
    }
    this.p = new Float32Array(this.n * 3);
    this.nrm = new Float32Array(this.n * 3);
    rig.restore();
    this.pose();
    this.skip = {};
    // parts that already touch in rest (thigh and torso, both thighs at the crotch) are neighbors there, not a clash
    for (const [A, B] of PAIRS) {
      const grid = this.grid(B);
      for (const a of A) for (const i of this.parts[a] || []) if (this.near(grid, i, touch)) this.skip[i] = true;
    }
    // the top of a trouser leg folds into the other one at the crotch in every stride: cloth, not a fault
    for (const s of ['l', 'r']) {
      const a = rig.rest.p[s + 'Thigh'],
        d = rig.rest.p[s + 'Shin'].clone().sub(a),
        v = new THREE.Vector3();
      for (const i of this.parts[s + 'Thigh'] || [])
        if (
          v
            .fromArray(this.p, i * 3)
            .sub(a)
            .dot(d) /
            d.lengthSq() <
          0.33
        )
          this.skip[i] = true;
    }
  }
  pose() {
    for (const s of this.sets) {
      s.m.skeleton.update();
      const M = s.m.skeleton.boneMatrices,
        inv = new THREE.Matrix4().multiplyMatrices(s.m.matrixWorld, s.m.bindMatrixInverse).elements,
        { idx, wgt, p0, n0 } = s;
      for (let i = 0; i < s.n; i++) {
        let x = 0,
          y = 0,
          z = 0,
          a = 0,
          b = 0,
          c = 0;
        const o = i * 3,
          px = p0[o],
          py = p0[o + 1],
          pz = p0[o + 2],
          nx = n0[o],
          ny = n0[o + 1],
          nz = n0[o + 2];
        for (let k = 0; k < 4; k++) {
          const w = wgt[i * 4 + k];
          if (!w) continue;
          const e = idx[i * 4 + k] * 16;
          x += w * (M[e] * px + M[e + 4] * py + M[e + 8] * pz + M[e + 12]);
          y += w * (M[e + 1] * px + M[e + 5] * py + M[e + 9] * pz + M[e + 13]);
          z += w * (M[e + 2] * px + M[e + 6] * py + M[e + 10] * pz + M[e + 14]);
          a += w * (M[e] * nx + M[e + 4] * ny + M[e + 8] * nz);
          b += w * (M[e + 1] * nx + M[e + 5] * ny + M[e + 9] * nz);
          c += w * (M[e + 2] * nx + M[e + 6] * ny + M[e + 10] * nz);
        }
        const q = (s.from + i) * 3,
          l = Math.hypot(a, b, c) || 1;
        this.p[q] = inv[0] * x + inv[4] * y + inv[8] * z + inv[12];
        this.p[q + 1] = inv[1] * x + inv[5] * y + inv[9] * z + inv[13];
        this.p[q + 2] = inv[2] * x + inv[6] * y + inv[10] * z + inv[14];
        this.nrm[q] = a / l;
        this.nrm[q + 1] = b / l;
        this.nrm[q + 2] = c / l;
      }
    }
    return this;
  }
  grid(parts) {
    const g = new Map();
    for (const k of parts)
      for (const i of this.parts[k] || []) {
        const h = key(this.p[i * 3], this.p[i * 3 + 1], this.p[i * 3 + 2]);
        let c = g.get(h);
        if (!c) g.set(h, (c = []));
        c.push(i);
      }
    return g;
  }
  near(g, i, r) {
    return this.closest(g, this.p[i * 3], this.p[i * 3 + 1], this.p[i * 3 + 2], r) >= 0;
  }
  closest(g, x, y, z, r) {
    let best = r * r,
      at = -1;
    const cx = Math.floor(x / CELL),
      cy = Math.floor(y / CELL),
      cz = Math.floor(z / CELL),
      p = this.p;
    for (let a = -1; a <= 1; a++)
      for (let b = -1; b <= 1; b++)
        for (let c = -1; c <= 1; c++) {
          const l = g.get(hash(cx + a, cy + b, cz + c));
          if (l)
            for (const j of l) {
              const d = (p[j * 3] - x) ** 2 + (p[j * 3 + 1] - y) ** 2 + (p[j * 3 + 2] - z) ** 2;
              if (d < best) {
                best = d;
                at = j;
              }
            }
        }
    return at;
  }
  // the same for points of another object (cloth, a weapon, a prop), world coordinates in a flat array: how deep they go in the body, meters
  inside(points, B = Object.keys(this.parts), grid = this.grid(B)) {
    let d = 0;
    const p = this.p,
      N = this.nrm;
    for (let i = 0; i < points.length; i += 3) {
      const j = this.closest(grid, points[i], points[i + 1], points[i + 2], CELL);
      if (j >= 0)
        d = Math.max(
          d,
          -(
            (points[i] - p[j * 3]) * N[j * 3] +
            (points[i + 1] - p[j * 3 + 1]) * N[j * 3 + 1] +
            (points[i + 2] - p[j * 3 + 2]) * N[j * 3 + 2]
          ),
        );
    }
    return d;
  }
  // deepest point of parts A behind the surface of parts B, in meters: { depth, part, other, point, normal }
  depth(A, B, grid = this.grid(B)) {
    let d = 0,
      r = { depth: 0 };
    const p = this.p,
      N = this.nrm;
    for (const k of A) {
      const list = this.parts[k] || [];
      for (let u = 0; u < list.length; u += this.step) {
        const i = list[u];
        if (this.skip[i]) continue;
        const j = this.closest(grid, p[i * 3], p[i * 3 + 1], p[i * 3 + 2], CELL);
        if (j < 0) continue;
        const e = -(
          (p[i * 3] - p[j * 3]) * N[j * 3] +
          (p[i * 3 + 1] - p[j * 3 + 1]) * N[j * 3 + 1] +
          (p[i * 3 + 2] - p[j * 3 + 2]) * N[j * 3 + 2]
        );
        if (e > d) {
          d = e;
          r = { depth: e, part: k, i, j };
        }
      }
    }
    if (r.j !== undefined) {
      r.other = Object.keys(this.parts).find((k) => B.includes(k) && this.parts[k].includes(r.j));
      r.point = new THREE.Vector3().fromArray(p, r.i * 3);
      r.normal = new THREE.Vector3().fromArray(N, r.j * 3);
    }
    return r;
  }
}
const hash = (x, y, z) => (x * 73856093) ^ (y * 19349663) ^ (z * 83492791),
  key = (x, y, z) => hash(Math.floor(x / CELL), Math.floor(y / CELL), Math.floor(z / CELL));

// Every frame of a clip: which parts pass through which, how deep, when. limit: depth that counts, meters
export function clashReport(rig, clip, { fps = 30, limit = 0.005, pairs = PAIRS, clash = new Clash(rig) } = {}) {
  const hits = {};
  let frames = 0,
    bad = 0,
    max = 0;
  sample(rig, clip, fps, (i, t) => {
    frames++;
    clash.pose();
    let any = false;
    for (const [A, B] of pairs) {
      const r = clash.depth(A, B);
      if (r.depth > limit) {
        any = true;
        const k = `${r.part} in ${r.other}`,
          h = (hits[k] ??= { frames: 0, cm: 0, at: 0 });
        h.frames++;
        if (r.depth * 100 > h.cm) {
          h.cm = +(r.depth * 100).toFixed(1);
          h.at = +t.toFixed(2);
        }
        max = Math.max(max, r.depth);
      }
    }
    bad += any;
  });
  return { frames, bad, maxCm: +(max * 100).toFixed(1), hits };
}

// Swings each upper arm away from the body by what the hand and forearm are missing, smoothed over time. Works on clips made for a slimmer body, the usual case after a retarget.
export function openArms(
  rig,
  clip,
  {
    fps = 30,
    margin = 0.008,
    rounds = 4,
    maxDeg = 35,
    against = ['torso', 'lThigh', 'rThigh', 'head'],
    held = {},
    clash = new Clash(rig),
  } = {},
) {
  // held: { r: [points of the object in the hand, in meters in the hand's own frame] }. A letter or a sword counts as part of the hand that carries it
  const M = new THREE.Matrix4(),
    v = new THREE.Vector3(),
    one = new THREE.Vector3(1, 1, 1),
    carried = (s) => {
      const h = rig.bone[s + 'Hand'];
      M.compose(worldPos(h), worldQuat(h), one);
      return held[s].flatMap((p) => v.copy(p).applyMatrix4(M).toArray());
    };
  let c;
  const n = Math.round(clip.duration * fps) + 1,
    add = { l: new Array(n).fill(0), r: new Array(n).fill(0) },
    names = ['lArm', 'rArm'].map((k) => rig.bone[k].name + '.quaternion');
  const apply = (s, a) => {
    // turn about the axis that moves the hand sideways, away from the hips
    const S = worldPos(rig.bone[s + 'Arm']),
      h = worldPos(rig.bone[s + 'Hand']).sub(S),
      side = worldPos(rig.bone.lArm)
        .sub(worldPos(rig.bone.rArm))
        .setY(0)
        .normalize()
        .multiplyScalar(s === 'l' ? 1 : -1),
      axis = h.clone().cross(side).normalize();
    if (axis.lengthSq() > 0.5)
      setWorldQuat(rig.bone[s + 'Arm'], new THREE.Quaternion().setFromAxisAngle(axis, a).multiply(worldQuat(rig.bone[s + 'Arm'])));
  };
  const arms = [rig.bone.lArm, rig.bone.rArm],
    run = (each) =>
      sample(rig, clip, fps, (i, t) => {
        const own = arms.map((b) => b.quaternion.clone());
        for (const s of ['l', 'r']) if (add[s][i] > 1e-4) apply(s, add[s][i]);
        rig.root.updateWorldMatrix(true, true);
        each(i, t);
        arms.forEach((b, k) => b.quaternion.copy(own[k])); // the mixer writes a bone only when its value changed: on a held arm, corrections would add up
      });
  for (let k = 0; k < rounds; k++) {
    const need = { l: new Array(n).fill(0), r: new Array(n).fill(0) };
    let worst = 0;
    run((i) => {
      clash.pose();
      const g = clash.grid(against);
      for (const s of ['l', 'r']) {
        const r = clash.depth([s + 'Hand', s + 'Fore'], against, g);
        if (r.depth > 0.002) {
          const arm = Math.max(0.15, worldPos(rig.bone[s + 'Arm']).distanceTo(r.point));
          need[s][i] = (r.depth + margin) / arm;
          worst = Math.max(worst, r.depth);
        }
        if (held[s]) {
          const d = clash.inside(carried(s), against, g);
          if (d > 0.001) {
            need[s][i] = Math.max(
              need[s][i],
              (d + margin) / (worldPos(rig.bone[s + 'Arm']).distanceTo(worldPos(rig.bone[s + 'Hand'])) + 0.08),
            );
            worst = Math.max(worst, d);
          }
        }
      }
    });
    if (worst < 0.003) break;
    for (const s of ['l', 'r']) {
      const w = Math.round(fps * 0.13),
        wide = need[s].map((_, i) => Math.max(...need[s].slice(Math.max(0, i - w), i + w + 1))),
        soft = wide.map((_, i) => {
          let x = 0,
            m = 0;
          for (let j = Math.max(0, i - w); j <= Math.min(n - 1, i + w); j++) {
            const q = 1 + Math.cos((Math.PI * (j - i)) / (w + 1));
            x += wide[j] * q;
            m += q;
          }
          return x / m;
        });
      add[s] = add[s].map((a, i) => Math.min(maxDeg / 57.3, a + soft[i]));
    }
  }
  const times = new Float32Array(n),
    Q = [new Float32Array(n * 4), new Float32Array(n * 4)],
    prev = [];
  run((i, t) => {
    times[i] = Math.min(t, clip.duration);
    ['l', 'r'].forEach((s, k) => {
      const o = rig.bone[s + 'Arm'].quaternion.clone();
      if (prev[k] && prev[k].dot(o) < 0) o.set(-o.x, -o.y, -o.z, -o.w);
      prev[k] = o;
      o.toArray(Q[k], i * 4);
    });
  });
  const tracks = clip.tracks.filter((t) => !names.includes(t.name));
  names.forEach((nm, k) => tracks.push(new THREE.QuaternionKeyframeTrack(nm, times, Q[k])));
  c = new THREE.AnimationClip(clip.name + '_open', clip.duration, tracks);
  return { clip: c, maxDeg: { l: +(Math.max(...add.l) * 57.3).toFixed(1), r: +(Math.max(...add.r) * 57.3).toFixed(1) } };
}
