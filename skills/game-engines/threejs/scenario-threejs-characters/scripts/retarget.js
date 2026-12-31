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

// What BVHLoader returns, { skeleton, clip }, made into a character that new Rig() reads: { root, clip, unit }. The file has no unit and its hips at height 0.
// unit: meters for one unit of the file, by default the one of meters, inches and centimeters that gives the most human height. pose: 'first' when the rest pose of the file is not one a body can take, and the first frame is
export function bvhActor({ skeleton, clip }, { unit, pose = 'rest' } = {}) {
  const top = skeleton.bones[0],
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
  top.position.y = -low; // standing on the ground: a height of 0 would scale the travel by infinity
  body.scale.setScalar(unit);
  root.updateWorldMatrix(true, true);
  return { root, clip, unit };
}

// clip on source to clip on target. hips: scale of the hip travel, by default the ratio of hip heights. inPlace drops all horizontal movement, sway included: for a walk or a run, leave it off and use slim() with inPlace 'loop'. fingers: false keeps the target's own hands
export function retarget(
  source,
  target,
  clip,
  { fps = 30, align = true, palms = true, forearmShare, hips, inPlace = false, fingers = false, name } = {},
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
  const out = new THREE.AnimationClip(name ?? clip.name, clip.duration, tracks);
  out.userData = { ...clip.userData, hipScale: k0 };
  return { clip: out, turned: stance.turned, rolled: stance.rolled, hipScale: k0 };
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
