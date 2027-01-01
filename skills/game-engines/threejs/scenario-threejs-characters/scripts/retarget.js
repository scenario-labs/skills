// retarget.js: play one skeleton's clip on another. World rotations are carried over as differences from a common stance, so bone axes, names, scale and rest pose may all differ.
import * as THREE from 'three';
import { worldPos, worldQuat, setWorldQuat, angleAbout, sample } from './rig.js';

const DEG = 180 / Math.PI,
  CHAIN = [
    ['lClav', 'lArm'],
    ['lArm', 'lFore'],
    ['lFore', 'lHand'],
    ['rClav', 'rArm'],
    ['rArm', 'rFore'],
    ['rFore', 'rHand'],
    ['lThigh', 'lShin'],
    ['lShin', 'lFoot'],
    ['rThigh', 'rShin'],
    ['rShin', 'rFoot'],
  ];
export const SEGMENTS = [
  ['lArm', 'lFore'],
  ['lFore', 'lHand'],
  ['rArm', 'rFore'],
  ['rFore', 'rHand'],
  ['lThigh', 'lShin'],
  ['lShin', 'lFoot'],
  ['rThigh', 'rShin'],
  ['rShin', 'rFoot'],
  ['neck', 'head'],
  ['spine0', 'neck'],
];

// Turns the target's limbs until its rest pose equals the source's rest pose, then rolls the palms. Both rigs must stand in rest. Returns the stance; the target is left in it.
// Collar bones are left alone: their length and slope differ between rigs and turning them lifts the shoulders.
export function alignStance(source, target, { palms = true, forearmShare = 0.5 } = {}) {
  const turned = {},
    rolled = {};
  for (const [a, b] of CHAIN) {
    if (/Clav/.test(a) || !source.bone[a] || !source.bone[b] || !target.bone[a] || !target.bone[b]) continue;
    const s = source.dir(a, b),
      t = target.dir(a, b);
    turned[a] = s.angleTo(t) * DEG;
    setWorldQuat(target.bone[a], new THREE.Quaternion().setFromUnitVectors(t, s).multiply(worldQuat(target.bone[a])));
  }
  if (palms)
    for (const s of ['l', 'r']) {
      const a = source.palm(s),
        b = target.palm(s);
      if (!a || !b) continue;
      const axis = target.dir(s + 'Fore', s + 'Hand'),
        w = angleAbout(b, a, axis);
      rolled[s] = w * DEG;
      // a wrist that takes the whole roll collapses: the forearm takes its share, as in a real arm
      setWorldQuat(
        target.bone[s + 'Fore'],
        new THREE.Quaternion().setFromAxisAngle(axis, w * forearmShare).multiply(worldQuat(target.bone[s + 'Fore'])),
      );
      setWorldQuat(
        target.bone[s + 'Hand'],
        new THREE.Quaternion().setFromAxisAngle(axis, w * (1 - forearmShare)).multiply(worldQuat(target.bone[s + 'Hand'])),
      );
    }
  return { pose: target.snapshot(), turned, rolled };
}

// What BVHLoader returns, { skeleton, clip }, made into a character that new Rig() reads: { root, clip, unit, twice }. The file has no unit and its hips at height 0.
// unit: meters for one unit of the file, by default the one of meters, inches and centimeters that gives the most human height. pose: 'first' when the rest pose of the file is not one a body can take, and the first frame is
export function bvhActor({ skeleton, clip }, { unit, pose = 'rest', twice } = {}) {
  const top = skeleton.bones[0],
    offset = top.position.clone(),
    body = new THREE.Group(),
    root = new THREE.Group(),
    clean = THREE.PropertyBinding.sanitizeNodeName;
  root.add(body.add(top));
  top.traverse((b) => (b.name = clean(b.name))); // the loader leaves the colon of "mixamorig:Hips", which no track can address
  clip = clip.clone();
  clip.tracks = clip.tracks.filter((t) => {
    const i = t.name.lastIndexOf('.'),
      name = clean(t.name.slice(0, i)),
      key = t.name.slice(i + 1);
    if (key === 'position' && name !== top.name) return false; // constant offsets
    t.name = name + '.' + key;
    if (pose === 'first') root.getObjectByName(name)[key].fromArray(t.values);
    return true;
  });
  top.position.set(0, 0, 0);
  root.updateWorldMatrix(true, true);
  const y = [];
  top.traverse((b) => y.push(worldPos(b).y));
  const low = Math.min(...y),
    high = Math.max(...y) - low;
  unit ??= [1, 0.0254, 0.01].reduce((a, b) => (Math.abs(Math.log((high * a) / 1.7)) < Math.abs(Math.log((high * b) / 1.7)) ? a : b));
  // Some captures write the height of the hips in the channel and again in the offset of the root, and the loader adds the two: the body floats one leg length up.
  // A channel that already holds a height makes the offset a repeat. It is a guess: a take on a platform half a leg high looks the same. Say twice: false for that one
  const travel = clip.tracks.find((t) => t.name === top.name + '.position');
  if (!travel) twice = false;
  if (twice === undefined) {
    const heights = Array.from({ length: travel.values.length / 3 }, (_, i) => travel.values[i * 3 + 1] - offset.y).sort((a, b) => a - b);
    twice = offset.y > -0.2 * low && heights[heights.length >> 1] > -0.25 * low;
  }
  if (twice) {
    travel.values = travel.values.slice();
    for (let i = 0; i < travel.values.length; i++) travel.values[i] -= offset.getComponent(i % 3);
    if (pose === 'first') root.getObjectByName(top.name).position.fromArray(travel.values);
  }
  top.position.y = -low; // standing on the ground: a height of 0 would scale the travel by infinity
  body.scale.setScalar(unit);
  root.updateWorldMatrix(true, true);
  return { root, clip, unit, twice };
}

// clip on source to clip on target. hips: scale of the hip travel, by default the ratio of hip heights. inPlace drops all horizontal movement, sway included: for a walk or a run, leave it off and use slim() with inPlace 'loop'. fingers: false keeps the target's own hands. shoulders: false carries the collar bones over as they are
export function retarget(
  source,
  target,
  clip,
  { fps = 30, align = true, palms = true, forearmShare, hips, inPlace = false, fingers = false, shoulders = true, name } = {},
) {
  source.restore();
  target.restore();
  const S = source.snapshot(),
    stance = align ? alignStance(source, target, { palms, forearmShare }) : { pose: target.snapshot(), turned: {}, rolled: {} },
    T = stance.pose;
  target.restore();
  const keys = target.order.filter((k) => source.bone[k] && (fingers || !/\d$/.test(k) || /spine/.test(k))),
    k0 = hips ?? T.p.hips.y / S.p.hips.y,
    n = Math.round(clip.duration * fps) + 1,
    times = new Float32Array(n),
    Q = Object.fromEntries(keys.map((k) => [k, new Float32Array(n * 4)])),
    H = new Float32Array(n * 3),
    prev = {},
    q = new THREE.Quaternion(),
    inv = Object.fromEntries(keys.map((k) => [k, S.q[k].clone().invert()]));
  if (!(k0 > 0 && Number.isFinite(k0)))
    throw new Error(
      'retarget: the hips of the source are at height 0 or below in its rest pose. Stand it on the ground first (bvhActor for a BVH), or pass hips',
    );
  sample(source, clip, fps, (i, t) => {
    times[i] = Math.min(t, clip.duration);
    for (const k of keys) {
      const b = target.bone[k];
      q.copy(worldQuat(source.bone[k])).multiply(inv[k]).multiply(T.q[k]);
      if (k === 'hips') {
        const d = worldPos(source.bone.hips).sub(S.p.hips).multiplyScalar(k0);
        if (inPlace) d.x = d.z = 0;
        b.position.copy(b.parent.worldToLocal(d.add(T.p.hips)));
        b.position.toArray(H, i * 3);
      }
      setWorldQuat(b, q);
      const o = b.quaternion;
      if (prev[k] && prev[k].dot(o) < 0) o.set(-o.x, -o.y, -o.z, -o.w);
      prev[k] = o.clone();
      o.toArray(Q[k], i * 4);
    }
  });
  target.restore();
  const tracks = keys.map((k) => new THREE.QuaternionKeyframeTrack(`${target.bone[k].name}.quaternion`, times, Q[k]));
  tracks.push(new THREE.VectorKeyframeTrack(`${target.bone.hips.name}.position`, times, H));
  let out = new THREE.AnimationClip(name ?? clip.name, clip.duration, tracks),
    settled = null;
  if (shoulders) ({ clip: out, settled } = settleShoulders(target, out, { fps }));
  out.userData = { ...clip.userData, hipScale: k0 };
  return { clip: out, turned: stance.turned, rolled: stance.rolled, hipScale: k0, settled };
}

// 1 for an arm that hangs along the body, 0 for one held level or higher. Read against the trunk, so a person who bends or crawls is not mistaken for one who stands
const hang = (rig, s) => Math.max(0, -rig.dir(s + 'Arm', s + 'Fore').dot(rig.dir('hips', rig.bone.neck ? 'neck' : 'head'))); // some bodies have no neck bone

// Where the shoulders sit while the arms hang, against the rest pose. apart: distance between the two shoulder joints, 1 is the rest. lower: meters under the base of the neck, rest removed.
// A take that starts from a T-pose, moved to a body that rests with its arms half down, lowers them twice: 0.72 and 0.05 were measured, and the person looks like a bottle
export function shoulderReport(rig, clip, { fps = 15 } = {}) {
  const read = () => {
    const l = worldPos(rig.bone.lArm),
      r = worldPos(rig.bone.rArm),
      n = worldPos(rig.bone.neck ?? rig.bone.head),
      up = n.clone().sub(worldPos(rig.bone.spine2 ?? rig.bone.spine1 ?? rig.bone.spine0)).normalize();
    return { apart: l.distanceTo(r), lower: n.clone().sub(l.add(r).multiplyScalar(0.5)).dot(up) };
  };
  rig.restore();
  const rest = read(),
    sum = { apart: 0, lower: 0, n: 0 };
  sample(rig, clip, fps, () => {
    if (Math.min(hang(rig, 'l'), hang(rig, 'r')) < 0.8) return;
    const now = read();
    sum.apart += now.apart;
    sum.lower += now.lower;
    sum.n++;
  });
  if (!sum.n) return { frames: 0, apart: null, lower: null, ok: null };
  const apart = +(sum.apart / sum.n / rest.apart).toFixed(3),
    lower = +(sum.lower / sum.n - rest.lower).toFixed(3);
  return { frames: sum.n, apart, lower, ok: apart > 0.93 && lower < 0.1 * rest.apart };
}

// Puts the usual place of the collar bones back near the rest pose, keeps what they do around it, and leaves the arms where they point.
// A body already at rest with low arms has little left to lower, a T-pose has more: allowed is that amount, in degrees. Nothing changes when the clip stays within it
export function settleShoulders(rig, clip, { fps = 30, level = 18, low = 6 } = {}) {
  const sides = ['l', 'r'].filter((s) => rig.bone[s + 'Clav'] && rig.bone[s + 'Arm'] && rig.bone[s + 'Fore']),
    settled = {};
  if (sides.length < 2) return { clip, settled: null };
  rig.restore();
  const info = sides.map((s) => {
    const c = rig.bone[s + 'Clav'],
      rest = c.quaternion.clone(),
      // turn about the axis that looks forward, in the frame of the chest: the shoulder goes straight down
      axis = new THREE.Vector3(0, 0, 1).applyQuaternion(worldQuat(c.parent).invert()),
      share = 1 - Math.asin(Math.min(1, hang(rig, s))) / (Math.PI / 2);
    return { s, c, a: rig.bone[s + 'Arm'], rest, axis, allowed: low + (level - low) * share, drop: 3 + 7 * share, sum: new THREE.Vector4(), hung: 0 };
  });
  sample(rig, clip, fps, () => {
    for (const k of info) {
      const q = k.c.quaternion.clone().multiply(k.rest.clone().invert()),
        v = new THREE.Vector4(q.x, q.y, q.z, q.w);
      if (v.w < 0) v.negate();
      const h = hang(rig, k.s);
      if (h > 0.8) k.hung++;
      k.sum.addScaledVector(v, Math.exp(-(((1 - h) / 0.25) ** 2)));
    }
  });
  // arms that never hang in this clip say nothing about where the shoulders rest
  if (info.some((k) => k.hung < 5)) return { clip, settled: null };
  let change = false;
  for (const k of info) {
    k.sum.normalize();
    k.usual = new THREE.Quaternion(k.sum.x, k.sum.y, k.sum.z, k.sum.w);
    const deg = 2 * Math.acos(Math.min(1, k.sum.w)) * DEG;
    settled[k.s] = +deg.toFixed(1);
    if (deg > k.allowed) change = true;
  }
  if (!change) return { clip, settled: null };
  const n = Math.round(clip.duration * fps) + 1,
    times = new Float32Array(n),
    Q = {};
  for (const k of info) {
    Q[k.c.name] = new Float32Array(n * 4);
    Q[k.a.name] = new Float32Array(n * 4);
    k.put = new THREE.Quaternion().setFromAxisAngle(k.axis, (k.s === 'l' ? -k.drop : k.drop) / DEG);
    k.usual.invert();
  }
  const write = (b, i) => {
    const o = b.quaternion,
      to = Q[b.name];
    if (i && o.x * to[i * 4 - 4] + o.y * to[i * 4 - 3] + o.z * to[i * 4 - 2] + o.w * to[i * 4 - 1] < 0) o.set(-o.x, -o.y, -o.z, -o.w);
    o.toArray(to, i * 4);
  };
  sample(rig, clip, fps, (i, t) => {
    times[i] = Math.min(t, clip.duration);
    for (const k of info) {
      const arm = worldQuat(k.a),
        live = k.c.quaternion.clone().multiply(k.rest.clone().invert()).multiply(k.usual);
      k.c.quaternion.copy(k.put).multiply(live).multiply(k.rest);
      write(k.c, i);
      k.c.updateWorldMatrix(false, true);
      setWorldQuat(k.a, arm);
      write(k.a, i);
    }
  });
  const out = clip.clone();
  out.tracks = out.tracks.filter((t) => !Q[t.name.slice(0, t.name.lastIndexOf('.'))] || !t.name.endsWith('.quaternion'));
  for (const name in Q) out.tracks.push(new THREE.QuaternionKeyframeTrack(`${name}.quaternion`, times, Q[name]));
  return { clip: out, settled };
}

// Both characters play their clip together: angle between each limb of one and the other, and between their palms about the forearm. Degrees.
export function retargetError(source, target, a, b, { fps = 15 } = {}) {
  const A = [],
    keys = SEGMENTS.filter(([x, y]) => source.bone[x] && source.bone[y] && target.bone[x] && target.bone[y]),
    read = (r) => ({
      d: keys.map(([x, y]) => r.dir(x, y)),
      palm: ['l', 'r'].map((s) => r.palm(s)),
      axis: ['l', 'r'].map((s) => r.dir(s + 'Fore', s + 'Hand')),
    });
  sample(source, a, fps, (i) => {
    A[i] = read(source);
  });
  const limb = keys.map(() => 0),
    worst = keys.map(() => 0),
    roll = [];
  let n = 0;
  sample(target, b, fps, (i) => {
    const s = A[i];
    if (!s) return;
    const t = read(target);
    n++;
    keys.forEach((_, k) => {
      const e = s.d[k].angleTo(t.d[k]) * DEG;
      limb[k] += e;
      worst[k] = Math.max(worst[k], e);
    });
    s.palm.forEach((p, k) => {
      if (p && t.palm[k]) roll.push(Math.abs(angleAbout(p, t.palm[k], t.axis[k])) * DEG);
    });
  });
  const mean = (v) => v.reduce((x, y) => x + y, 0) / v.length;
  return {
    meanDeg: +mean(limb.map((x) => x / n)).toFixed(2),
    maxDeg: +Math.max(...worst).toFixed(1),
    palmMeanDeg: roll.length ? +mean(roll).toFixed(1) : null,
    palmMaxDeg: roll.length ? +Math.max(...roll).toFixed(1) : null,
    perLimb: Object.fromEntries(keys.map(([x], k) => [x, +(limb[k] / n).toFixed(1)])),
  };
}

// Offsets for SkeletonUtils.retargetClip, for code that already uses it: inverse(source rest) * (target rest), both rigs in the same stance
export function offsetsFor(source, target) {
  source.restore();
  target.restore();
  alignStance(source, target);
  const o = {};
  for (const k of target.order)
    if (source.bone[k])
      o[target.bone[k].name] = new THREE.Matrix4().makeRotationFromQuaternion(
        worldQuat(source.bone[k]).invert().multiply(worldQuat(target.bone[k])),
      );
  target.restore();
  return o;
}
