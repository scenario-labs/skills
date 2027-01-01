// hands.js: where the head looks, where the hands go, what they hold. All of it runs after mixer.update() and after the feet.
import * as THREE from 'three';
import { UP, worldPos, worldQuat, setWorldQuat, FINGERS } from './rig.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z),
  Q = () => new THREE.Quaternion(),
  clamp = THREE.MathUtils.clamp;
const basis = (f, n) => {
  const z = f.clone().normalize(),
    y = n.clone().projectOnPlane(z).normalize(),
    x = y.clone().cross(z);
  return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
}; // z along the fingers, y out of the palm

// A hand that does nothing, for curl(): most captures of the body hold no fingers, and the flat hand of the rest pose looks like a mannequin. Each finger closes a little more than the one before
export const RELAXED = { Index: [14, 20, 10], Middle: [20, 25, 13], Ring: [25, 29, 15], Pinky: [28, 32, 17], Thumb: [4, 10, 12] };

export class Hands {
  constructor(rig) {
    // call it in rest
    rig.restore();
    this.rig = rig;
    this.h = {};
    for (const s of ['l', 'r']) {
      const H = rig.bone[s + 'Hand'],
        tip = rig.bone[s + 'Middle1'] || rig.bone[s + 'Index1'],
        f = tip ? worldPos(tip).sub(worldPos(H)).normalize() : rig.dir(s + 'Fore'), // no finger bones: the hand goes on along the forearm
        n = rig.palm(s) || V(s === 'l' ? -0.001 : 0.001, -1, 0).applyQuaternion(rig.facing()), // down in T-pose, toward the thigh when the arm hangs
        // axis that bends the elbow forward. From the arm itself: in T-pose, the line between the shoulders is parallel to it
        bend = rig
          .dir(s + 'Arm')
          .cross(V(0, 0, 1).applyQuaternion(rig.facing()))
          .normalize();
      this.h[s] = {
        fwd: f,
        palm: n,
        frame: basis(f, n).invert().multiply(worldQuat(H)),
        palmLength: tip ? worldPos(tip).distanceTo(worldPos(H)) : 0,
        elbow: bend.applyQuaternion(worldQuat(rig.bone[s + 'Arm']).invert()),
        fingers: this.fingers(s),
        foreRest: rig.bone[s + 'Fore'].quaternion.clone(),
        twistAxis: rig.bone[s + 'Hand'].position.clone().normalize(),
      };
    }
  }
  // Hinge of each finger joint, in the bone's own space: across the palm, so that a positive angle closes the hand whatever axes the file uses
  fingers(s) {
    const { rig } = this,
      n = rig.palm(s),
      out = {};
    if (!n) return out;
    for (const f of FINGERS) {
      const bones = [1, 2, 3].map((i) => rig.bone[s + f + i]).filter(Boolean);
      if (!bones.length) continue;
      const d =
          bones.length > 1
            ? worldPos(bones[bones.length - 1])
                .sub(worldPos(bones[0]))
                .normalize()
            : worldPos(bones[0])
                .sub(worldPos(rig.bone[s + 'Hand']))
                .normalize(),
        hinge =
          f === 'Thumb'
            ? d
                .clone()
                .cross(
                  n.clone().add(
                    worldPos(rig.bone[s + 'Pinky1'] || bones[0])
                      .sub(worldPos(rig.bone[s + 'Index1'] || bones[0]))
                      .normalize(),
                  ),
                )
                .normalize()
            : d.clone().cross(n).normalize();
      out[f] = bones.map((b) => ({ b, rest: b.quaternion.clone(), axis: hinge.clone().applyQuaternion(worldQuat(b).invert()) }));
    }
    return out;
  }
  // pose: degrees for each joint, one number or [first, middle, last]. weight blends from the clip (or rest) pose
  curl(s, pose, weight = 1) {
    const F = this.h[s].fingers,
      q = Q();
    for (const f in F) {
      const a = pose[f] ?? pose.all;
      if (a === undefined) continue;
      F[f].forEach((j, i) => {
        const deg = Array.isArray(a) ? (a[i] ?? 0) : a;
        j.b.quaternion.slerp(q.copy(j.rest).multiply(new THREE.Quaternion().setFromAxisAngle(j.axis, deg / 57.2958)), weight);
      });
    }
    this.rig.bone[s + 'Hand'].updateWorldMatrix(false, true);
  }
  // World rotation of the hand bone that points the fingers along fwd with the palm facing palm
  aim(s, fwd, palm) {
    return basis(fwd, palm).multiply(this.h[s].frame);
  }
  // A thin thing between thumb and fingers: letter, card, key, string. Curls the fingers a little, lays the sheet flat on their pads, then lowers the thumb from its root until its pad meets the other face.
  // Returns, in the hand's own frame and in meters: point (under the pads), normal (toward the thumb), along (the way the fingers point), pose, thumb (rotation of the first thumb bone), gap (thumb pad to sheet). Play it with hold()
  pinch(
    s,
    pose = { Index: [6, 6, 2], Middle: [8, 8, 4], Ring: [10, 10, 6], Pinky: [13, 13, 9], Thumb: [0, 6, 14] },
    { radius = null, thickness = 0.0025, inward = 14 } = {},
  ) {
    const { rig } = this,
      B = rig.bone,
      H = B[s + 'Hand'];
    rig.restore();
    const n0 = rig.palm(s),
      side = worldPos(B[s + 'Pinky1'])
        .sub(worldPos(B[s + 'Index1']))
        .normalize(),
      names = ['Index', 'Middle', 'Ring', 'Pinky'].filter((f) => B[s + f + 3]),
      local = {};
    for (const f of [...names, 'Thumb']) {
      const b = B[s + f + 3],
        d = worldPos(b)
          .sub(worldPos(B[s + f + 2]))
          .normalize();
      local[f] = (f === 'Thumb' ? n0.clone().negate() : n0.clone()).projectOnPlane(d).normalize().applyQuaternion(worldQuat(b).invert());
    }
    const thick = this.padThickness(s, local),
      pad = (f) => {
        const b = B[s + f + 3],
          p = worldPos(b),
          d = p.clone().sub(worldPos(B[s + f + 2])),
          l = d.length(),
          n = local[f].clone().applyQuaternion(worldQuat(b));
        return { p: p.addScaledVector(d, 0.6).addScaledVector(n, radius ?? thick[f]), n, d: d.divideScalar(l) };
      },
      mean = (k) =>
        names
          .slice(0, 3)
          .reduce((a, f) => a.add(pad(f)[k]), V())
          .divideScalar(3);
    pose = Object.fromEntries(Object.entries(pose).map(([k, a]) => [k, [...a]]));
    this.curl(s, pose);
    const point = pad(names[0]).p.add(pad(names[1]).p).multiplyScalar(0.5),
      normal = mean('n').projectOnPlane(side).normalize(),
      along = mean('d').projectOnPlane(normal).normalize(),
      T = B[s + 'Thumb1'],
      turn = (axis, a) => {
        setWorldQuat(T, Q().setFromAxisAngle(axis, a).multiply(worldQuat(T)));
        H.updateWorldMatrix(false, true);
      },
      gap = () => pad('Thumb').p.sub(point).dot(normal) - thickness;
    for (let i = 0; i < 5; i++) {
      for (const f of names) {
        const p = pad(f).p;
        pose[f][0] -= (57.3 * p.clone().sub(point).dot(normal)) / p.distanceTo(worldPos(B[s + f + 1]));
      }
      this.curl(s, pose);
    }
    {
      const d = pad('Thumb').p.sub(worldPos(T)).projectOnPlane(normal),
        a = Math.sign(d.clone().cross(along).dot(normal)) * Math.min(d.angleTo(along), inward / 57.3);
      turn(normal, a);
    }
    for (let i = 0; i < 6; i++) {
      const d = pad('Thumb').p.sub(worldPos(T));
      turn(d.clone().cross(normal).normalize(), clamp(-gap() / d.length(), -0.4, 0.4));
    }
    const left = gap(),
      o = worldPos(H),
      inv = worldQuat(H).invert(),
      out = {
        point: point.sub(o).applyQuaternion(inv),
        normal: normal.applyQuaternion(inv),
        along: along.applyQuaternion(inv),
        pose,
        thumb: T.quaternion.clone(),
        gap: left,
      };
    rig.restore();
    return out;
  }
  // From the bone line of each last joint to the skin on its pad side, read on the mesh: a glove is thicker than a hand
  padThickness(s, local) {
    const { rig } = this,
      out = {},
      v = V(),
      sc = V();
    for (const f in local) {
      const b = rig.bone[s + f + 3],
        d = [];
      for (const m of rig.meshes) {
        const i = m.skeleton.bones.indexOf(b),
          g = m.geometry.attributes;
        if (i < 0) continue;
        const M = m.skeleton.boneInverses[i].clone().multiply(m.bindMatrix);
        b.getWorldScale(sc);
        for (let k = 0; k < g.position.count; k++)
          for (let c = 0; c < 4; c++)
            if (g.skinIndex.getComponent(k, c) === i && g.skinWeight.getComponent(k, c) > 0.6)
              d.push(v.fromBufferAttribute(g.position, k).applyMatrix4(M).multiply(sc).dot(local[f]));
      }
      d.sort((a, c) => a - c);
      out[f] = d.length ? Math.max(0.005, d[Math.floor(d.length * 0.97)]) : 0.0085;
    }
    return out;
  }
  hold(s, p, weight = 1) {
    const T = this.rig.bone[s + 'Thumb1'],
      q = T.quaternion.clone();
    this.curl(s, p.pose, weight);
    T.quaternion.copy(q.slerp(p.thumb, weight));
    this.rig.bone[s + 'Hand'].updateWorldMatrix(false, true);
  }
  // Wrist to a place, hand to a direction. The forearm takes its share of the twist, or the wrist collapses past 90 degrees. swing: radians that turn the elbow about the line from shoulder to wrist
  reach(s, wrist, rotation, { weight = 1, swing = 0, forearmShare = 0.5 } = {}) {
    if (weight <= 0) return 0;
    const B = this.rig.bone,
      U = B[s + 'Arm'],
      F = B[s + 'Fore'],
      H = B[s + 'Hand'],
      a = worldPos(U),
      b = worldPos(F),
      c = worldPos(H),
      goal = c.clone().lerp(wrist, weight),
      hq = worldQuat(H),
      u = a.distanceTo(b),
      l = b.distanceTo(c),
      ab = b.clone().sub(a),
      bc = c.clone().sub(b);
    let axis = ab.clone().cross(bc);
    if (axis.length() < 0.15 * u * l) axis = this.h[s].elbow.clone().applyQuaternion(worldQuat(U));
    axis.projectOnPlane(ab).normalize();
    const d = clamp(a.distanceTo(goal), Math.abs(u - l) + 1e-3, (u + l) * 0.995),
      now = Math.atan2(ab.clone().cross(bc).dot(axis), ab.dot(bc)),
      want = Math.PI - Math.acos(clamp((u * u + l * l - d * d) / (2 * u * l), -1, 1));
    setWorldQuat(
      F,
      Q()
        .setFromAxisAngle(axis, want - now)
        .multiply(worldQuat(F)),
    );
    setWorldQuat(U, Q().setFromUnitVectors(worldPos(H).sub(a).normalize(), goal.clone().sub(a).normalize()).multiply(worldQuat(U)));
    if (swing)
      setWorldQuat(
        U,
        Q()
          .setFromAxisAngle(goal.clone().sub(a).normalize(), swing * weight)
          .multiply(worldQuat(U)),
      );
    if (rotation) {
      // keep the twist of the hand about the forearm small: hand it to the forearm first
      const q = hq.slerp(rotation, weight),
        rel = worldQuat(F).invert().multiply(q),
        ax = this.h[s].twistAxis,
        base = this.rig.rest.q[s + 'Fore']
          .clone()
          .invert()
          .multiply(this.rig.rest.q[s + 'Hand']),
        r = rel.multiply(base.invert()),
        t = 2 * Math.atan2(r.x * ax.x + r.y * ax.y + r.z * ax.z, r.w),
        tw = ((t + 3 * Math.PI) % (2 * Math.PI)) - Math.PI;
      this.h[s].twist = tw * 57.3 * (1 - forearmShare);
      setWorldQuat(F, worldQuat(F).multiply(Q().setFromAxisAngle(ax, tw * forearmShare)));
      setWorldQuat(H, q);
    }
    return worldPos(H).distanceTo(wrist);
  }
}

// Where a handle sits in a fist, in the hand's own frame: +Y runs from little finger to index (blade up), +Z is the edge. Read from the knuckles, so it does not depend on the axes of the file.
// tilt: a fist holds a handle askew, 15 to 20 degrees. out: palm to the center of the handle, meters. along: share of the palm
export function grip(rig, s, { tilt = 18, out = 0.028, along = 0.92 } = {}) {
  rig.restore();
  const H = rig.bone[s + 'Hand'],
    w = worldPos(H),
    at = (n) => worldPos(rig.bone[s + n]).sub(w),
    m = at('Middle1'),
    d = m.clone().normalize(),
    up = at('Index1').sub(at('Pinky1')).projectOnPlane(d).normalize(),
    n = rig.palm(s).projectOnPlane(d).normalize();
  const y = up.clone().applyAxisAngle(d.clone().cross(up).normalize(), (s === 'r' ? -tilt : tilt) / 57.2958),
    z = d.clone().projectOnPlane(y).normalize(),
    q = Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(y.clone().cross(z), y, z)),
    p = w
      .clone()
      .addScaledVector(d, m.length() * along)
      .addScaledVector(n, out);
  void up;
  const inv = worldQuat(H).invert();
  return { position: p.sub(w).applyQuaternion(inv), rotation: inv.multiply(q) };
}

// Something held: node follows the bone. Bones often carry a scale of 0.01, so the world size is kept, not the local one. position and rotation are in meters in the hand's own frame
export function attach(node, bone, { position = V(), rotation = Q() } = {}) {
  bone.updateWorldMatrix(true, false);
  const s = bone.getWorldScale(V());
  bone.add(node);
  node.position.copy(position).divide(s);
  node.quaternion.copy(rotation);
  node.scale.set(1 / s.x, 1 / s.y, 1 / s.z);
  return node;
}

// Head and neck turn toward a point, at the speed of a person, inside the range of a neck. The chest takes the first part of a wide turn.
export class LookAt {
  constructor(rig, { share = { spine2: 0.15, neck: 0.35, head: 0.5 }, yaw = 70, up = 40, down = 45, speed = 5 } = {}) {
    rig.restore();
    Object.assign(this, { rig, share, yaw, up, down, speed, y: 0, p: 0, w: 0 });
    this.eye = worldPos(rig.bone.head).sub(worldPos(rig.bone.head));
    this.eyeUp = 0.09 * (rig.height() / 1.6);
  }
  // target: world point, or null to give the head back to the clip. The angle added is the difference with where the clip already looks
  update(dt, target, { weight = 1 } = {}) {
    const { rig } = this,
      B = rig.bone,
      chest = worldQuat(B.spine2 || B.spine0).multiply(rig.rest.q[B.spine2 ? 'spine2' : 'spine0'].clone().invert()),
      head = worldQuat(B.head).multiply(rig.rest.q.head.clone().invert()),
      k = 1 - Math.exp(-this.speed * dt);
    this.w += ((target ? weight : 0) - this.w) * k;
    const ang = (d) => {
        const v = d.clone().applyQuaternion(chest.clone().invert());
        return [Math.atan2(v.x, v.z), Math.asin(clamp(v.y / v.length(), -1, 1))];
      },
      [y0, p0] = ang(V(0, 0, 1).applyQuaternion(head));
    if (target) {
      const e = worldPos(B.head).add(V(0, this.eyeUp, 0.05).applyQuaternion(head)),
        [y1, p1] = ang(target.clone().sub(e));
      this.y += (clamp(y1, -this.yaw / 57.3, this.yaw / 57.3) - this.y) * k;
      this.p += (clamp(p1, -this.down / 57.3, this.up / 57.3) - this.p) * k;
    } else {
      this.y += (y0 - this.y) * k;
      this.p += (p0 - this.p) * k;
    }
    const dy = (this.y - y0) * this.w,
      dp = (this.p - p0) * this.w,
      up = UP.clone().applyQuaternion(chest),
      side = V(1, 0, 0).applyQuaternion(chest).applyAxisAngle(up, this.y);
    for (const b in this.share)
      if (B[b])
        setWorldQuat(
          B[b],
          Q()
            .setFromAxisAngle(side, -dp * this.share[b])
            .multiply(Q().setFromAxisAngle(up, dy * this.share[b]))
            .multiply(worldQuat(B[b])),
        );
  }
}
