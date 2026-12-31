// spring.js: cape, scarf, hair, tail, antenna. Chains of bones that lag behind the body, keep their length and stay out of capsules. Fixed step, so the result hardly depends on the frame rate.
import * as THREE from 'three';
import { worldPos, worldQuat, setWorldQuat } from './rig.js';

const V = () => new THREE.Vector3(),
  _a = V(),
  _b = V(),
  _c = V(),
  _d = V();
export class Springs {
  // chains: [{ bones: [first, ..., last], tail: [x, y, z] (free end in the last bone's space), stiffness, taper, drag, gravity, radius }]
  // floor(x, z): height of the ground, for a tail or a long coat
  // stiffness, gravity and wind are all accelerations in m/s2: at stiffness 10 a horizontal link holds itself up. drag: share of speed lost at each 1/60 s. apart: smallest distance to the links of the other chains. taper: stiffness left at the end of the chain
  // colliders: [{ from: Object3D, to: Object3D or null, r, a: [x,y,z], b: [x,y,z], plane }] spheres, or capsules when there are two ends. a and b are offsets in meters, in the bone's space
  constructor(chains, colliders = [], { step = 1 / 60, wind = null, floor = null } = {}) {
    this.floor = floor;
    this.step = step;
    this.acc = 0;
    this.pace = 1; // frames per tick, smoothed: under 0.9 the screen is faster than the ticks
    this.time = 0;
    this.wind = wind;
    this.colliders = colliders.map((c) => ({ ...c, a: V().fromArray(c.a || [0, 0, 0]), b: V().fromArray(c.b || [0, 0, 0]) }));
    this.links = [];
    for (const c of chains)
      c.bones.forEach((b, i) => {
        b.updateWorldMatrix(true, false);
        const next = c.bones[i + 1],
          end = next ? next.position.clone() : V().fromArray(c.tail || [0, 0.05, 0]),
          L = b.localToWorld(end.clone()).distanceTo(worldPos(b)),
          at = b.localToWorld(end.clone()),
          t = c.bones.length > 1 ? i / (c.bones.length - 1) : 0;
        this.links.push({
          b,
          c,
          i,
          t,
          end: end.normalize(),
          rest: b.quaternion.clone(),
          L,
          now: at.clone(),
          was: at.clone(),
          goal: b.quaternion.clone(),
          prevGoal: b.quaternion.clone(),
        });
      });
  }
  reset() {
    for (const l of this.links) {
      l.b.quaternion.copy(l.rest);
      l.b.updateWorldMatrix(true, false);
      worldPos(l.b, l.now).addScaledVector(_a.copy(l.end).applyQuaternion(worldQuat(l.b)), l.L);
      l.was.copy(l.now);
      l.out = l.old = null;
    }
    this.acc = 0;
  } // after a teleport, a cut or a seek
  caps() {
    return (this._caps = this.colliders.map((c) => {
      const p = c.from.localToWorld(_a.copy(c.a).divide(c.from.getWorldScale(_b))).clone(),
        q = c.to ? c.to.localToWorld(_a.copy(c.b).divide(c.to.getWorldScale(_b))).clone() : p;
      return { p, q, r: c.r, r2: c.r2 ?? c.r };
    }));
  }
  update(dt) {
    this.acc += Math.min(dt, 0.1);
    if (dt > 0) this.pace += (Math.min(1, dt / this.step) - this.pace) * 0.1;
    let n = 0;
    while (this.acc >= this.step - 1e-9) {
      this.acc -= this.step;
      this.time += this.step;
      n++;
    }
    for (let i = 0; i < n; i++) this.tick(this.step);
    this.apply();
  }
  tick(h) {
    const caps = this.caps(),
      w = V(),
      s = h * 60;
    for (const l of this.links) {
      const { b, c } = l;
      b.quaternion.copy(l.rest);
      b.updateWorldMatrix(true, false);
      const root = worldPos(b),
        dir = _a.copy(l.end).applyQuaternion(worldQuat(b)).clone(),
        drag = c.drag ?? 0.4,
        taper = c.taper ?? 1;
      w.set(0, 0, 0);
      if (this.wind) this.wind(l.now, this.time, w, l);
      const next = l.now
        .clone()
        .addScaledVector(V().subVectors(l.now, l.was), Math.pow(1 - drag, s))
        .addScaledVector(dir, (c.stiffness ?? 4) * THREE.MathUtils.lerp(1, taper, l.t) * h * h)
        .add(_b.set(0, -(c.gravity ?? 9.8) * h * h, 0))
        .addScaledVector(w, h * h);
      const keep = () => next.sub(root).setLength(l.L).add(root);
      keep();
      for (let k = 0; k < 2; k++)
        for (const o of caps) {
          const r = c.radius ?? 0.02,
            t = o.p === o.q ? 0 : THREE.MathUtils.clamp(_c.subVectors(next, o.p).dot(_d.subVectors(o.q, o.p)) / _d.lengthSq(), 0, 1),
            m = _c.lerpVectors(o.p, o.q, t),
            R = r + THREE.MathUtils.lerp(o.r, o.r2, t),
            d = next.distanceTo(m);
          if (d < R && d > 1e-6) {
            next.sub(m).setLength(R).add(m);
            keep();
          }
        }
      // the middle of the link too: with joints 7 to 10 cm apart, cloth cuts across a round body between two free joints
      for (const o of l.i ? caps : []) {
        const mid = _b.lerpVectors(root, next, 0.5),
          t = o.p === o.q ? 0 : THREE.MathUtils.clamp(_c.subVectors(mid, o.p).dot(_d.subVectors(o.q, o.p)) / _d.lengthSq(), 0, 1),
          m = _c.lerpVectors(o.p, o.q, t),
          R = (c.radius ?? 0.02) + THREE.MathUtils.lerp(o.r, o.r2, t),
          d = mid.distanceTo(m);
        if (d < R && d > 1e-6) {
          next.addScaledVector(mid.sub(m).normalize(), (R - d) * 2);
          keep();
        }
      }
      if (this.floor) {
        const y = this.floor(next.x, next.z) + (c.radius ?? 0.02);
        if (next.y < y) {
          next.y = y;
          keep();
        }
      }
      if (c.apart)
        for (const o of this.links)
          if (o.c !== c && o.i > 1 && l.i > 1) {
            const d = next.distanceTo(o.now);
            if (d < c.apart && d > 1e-6) {
              next.addScaledVector(_c.subVectors(next, o.now).normalize(), (c.apart - d) * 0.5);
              keep();
            }
          }
      l.was.copy(l.now);
      l.now.copy(next);
      setWorldQuat(b, new THREE.Quaternion().setFromUnitVectors(dir, next.clone().sub(root).normalize()).multiply(worldQuat(b)));
      l.old = l.out;
      l.out = b.quaternion.clone();
    }
  }
  apply() {
    const fast = THREE.MathUtils.clamp((0.95 - this.pace) / 0.1, 0, 1),
      k = THREE.MathUtils.lerp(1, this.acc / this.step, fast);
    for (const l of this.links) if (l.out) l.old && k < 1 ? l.b.quaternion.slerpQuaternions(l.old, l.out, k) : l.b.quaternion.copy(l.out);
  } // above 60 Hz: drawn between the last two ticks, or cloth follows the body stiffly on one frame and jumps on the next. At 60 and below: the last tick
  deepest() {
    let d = 0;
    for (const o of this.caps())
      for (const l of this.links) {
        const t = o.p === o.q ? 0 : THREE.MathUtils.clamp(_c.subVectors(l.now, o.p).dot(_d.subVectors(o.q, o.p)) / _d.lengthSq(), 0, 1),
          m = _c.lerpVectors(o.p, o.q, t);
        d = Math.max(d, THREE.MathUtils.lerp(o.r, o.r2, t) + (l.c.radius ?? 0.02) - l.now.distanceTo(m));
      }
    return d;
  }
}

// A strip of cloth driven by one chain: scarf end, ribbon, belt, narrow flag. Rows of vertices are skinned to the bones along its length. Returns { mesh, bones, tail }
export function ribbon({ length = 0.6, width = 0.12, segments = 8, across = 4, thickness = 0.012, material, taper = 0, curl = 0.01 } = {}) {
  const bones = [],
    seg = length / segments,
    rows = segments * 3;
  for (let i = 0; i < segments; i++) {
    const b = new THREE.Bone();
    b.name = `ribbon${i}`;
    b.position.set(0, i ? -seg : 0, 0);
    if (i) bones[i - 1].add(b);
    bones.push(b);
  }
  const pos = [],
    uv = [],
    idx = [],
    si = [],
    sw = [],
    ring = (across + 1) * 2;
  for (let r = 0; r <= rows; r++) {
    const y = r / rows,
      w = width * (1 - taper * y),
      f = Math.min(segments - 1e-4, y * segments),
      i = Math.floor(f),
      t = f - i;
    for (let k = 0; k < ring; k++) {
      const front = k <= across,
        u = front ? k / across : 1 - (k - across - 1) / across,
        z = (front ? 1 : -1) * thickness * 0.5 * Math.sin(Math.PI * (0.15 + 0.7 * u)) + curl * Math.cos((u - 0.5) * Math.PI);
      pos.push((u - 0.5) * w, -y * length, z);
      uv.push(u, 1 - y);
      const a = i,
        b = Math.min(segments - 1, i + 1),
        wb = t < 0.5 ? 0 : t - 0.5,
        prev = Math.max(0, i - 1),
        wp = t < 0.5 ? 0.5 - t : 0;
      si.push(a, b, prev, 0);
      const wa = 1 - wb - wp;
      sw.push(wa, wb, wp, 0);
    }
  }
  for (let r = 0; r < rows; r++)
    for (let k = 0; k < ring; k++) {
      const a = r * ring + k,
        b = r * ring + ((k + 1) % ring),
        c = a + ring,
        d = b + ring;
      idx.push(a, c, b, b, c, d);
    }
  for (const r of [0, rows])
    for (let k = 0; k < across; k++) {
      const a = r * ring + k,
        b = a + 1,
        c = r * ring + ring - 1 - k,
        d = c - 1;
      r ? idx.push(a, c, b, b, c, d) : idx.push(a, b, c, b, d, c);
    }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4));
  g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
  g.setIndex(idx);
  g.computeVertexNormals();
  const mesh = new THREE.SkinnedMesh(g, material || new THREE.MeshStandardMaterial({ side: THREE.DoubleSide }));
  mesh.add(bones[0]);
  mesh.updateMatrixWorld(true);
  mesh.bind(new THREE.Skeleton(bones));
  mesh.frustumCulled = false;
  mesh.castShadow = mesh.receiveShadow = true;
  return { mesh, bones, tail: [0, -seg, 0] };
}

// Capsules measured on the skin of a character in rest: limbs, head, and a torso made of two columns because a chest is wider than it is deep. margin: cloth thickness, meters
export function bodyColliders(rig, { margin = 0.004, arms = true, legs = true } = {}) {
  rig.restore();
  const own = new Map(),
    v = V(),
    B = rig.bone;
  for (const m of rig.meshes) {
    const j = m.geometry.attributes.skinIndex,
      w = m.geometry.attributes.skinWeight;
    for (let i = 0; i < j.count; i++) {
      let k = 0;
      for (let c = 1; c < 4; c++) if (w.getComponent(i, c) > w.getComponent(i, k)) k = c;
      const b = m.skeleton.bones[j.getComponent(i, k)];
      if (!own.has(b)) own.set(b, []);
      own.get(b).push(m.getVertexPosition(i, v).applyMatrix4(m.matrixWorld).clone());
    }
  }
  const pts = (...k) => k.flatMap((n) => own.get(B[n]) || []),
    top = (a, share) => a.sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * share))] || 0.05,
    local = (b, p) => p.clone().applyMatrix4(b.matrixWorld.clone().invert()).multiply(b.getWorldScale(V())).toArray(),
    out = [];
  const limb = (k, next, parts) => {
    if (!B[k] || !B[next]) return;
    const p = worldPos(B[k]),
      q = worldPos(B[next]),
      d = q.clone().sub(p),
      L = d.lengthSq(),
      near = [],
      far = [];
    for (const x of pts(...parts)) {
      const t = x.clone().sub(p).dot(d) / L;
      if (t < 0 || t > 1) continue;
      (t < 0.5 ? near : far).push(x.distanceTo(p.clone().addScaledVector(d, t)));
    }
    out.push({ name: k, from: B[k], to: B[next], r: top(near, 0.9) + margin, r2: top(far, 0.9) + margin });
  };
  if (arms)
    for (const s of ['l', 'r']) {
      limb(s + 'Arm', s + 'Fore', [s + 'Arm']);
      limb(s + 'Fore', s + 'Hand', [s + 'Fore']);
    }
  if (legs)
    for (const s of ['l', 'r']) {
      limb(s + 'Thigh', s + 'Shin', [s + 'Thigh']);
      limb(s + 'Shin', s + 'Foot', [s + 'Shin']);
    }
  const chest = B.spine2 || B.spine1 || B.spine0,
    body = pts('hips', 'spine0', 'spine1', 'spine2', 'neck'),
    across = V().subVectors(rig.rest.p.lArm, rig.rest.p.rArm).setY(0).normalize(),
    front = V().set(-across.z, 0, across.x),
    slice = (y) => {
      const s = body.filter((p) => Math.abs(p.y - y) < 0.04),
        c = worldPos(B.hips);
      if (!s.length) return null;
      const x = s.map((p) => p.clone().sub(c).dot(across)),
        z = s.map((p) => p.clone().sub(c).dot(front)),
        z0 = Math.min(...z),
        z1 = Math.max(...z),
        w = Math.max(...x.map(Math.abs));
      return {
        r: (z1 - z0) / 2,
        mid: c
          .clone()
          .setY(y)
          .addScaledVector(front, (z0 + z1) / 2),
        w,
      };
    };
  const shoulder = rig.rest.p.lArm.y,
    up = slice(shoulder - 0.07),
    low = slice(rig.rest.p.hips.y);
  if (up && low)
    for (const k of [-1, 1]) {
      const at = (s) => s.mid.clone().addScaledVector(across, k * Math.max(0.01, Math.min(s.w, 0.2) - s.r));
      out.push({
        name: 'torso' + k,
        from: chest,
        to: B.hips,
        r: up.r + margin,
        r2: low.r + margin,
        a: local(chest, at(up)),
        b: local(B.hips, at(low)),
      });
    }
  const skull = pts('head');
  if (skull.length) {
    const c = skull.reduce((a, p) => a.add(p), V()).divideScalar(skull.length);
    out.push({
      name: 'head',
      from: B.head,
      r:
        top(
          skull.map((p) => p.distanceTo(c)),
          0.9,
        ) + margin,
      a: local(B.head, c),
    });
  }
  return out;
}
