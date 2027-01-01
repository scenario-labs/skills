// creature.js: any number of legs, wings, a tail. One clock moves the whole body: legs, back, head and wings are read from the same phase, then springs add what lags.
import * as THREE from 'three';
import { UP, worldPos, worldQuat, setWorldQuat, setWorldPos } from './rig.js';
import { twoBone } from './feet.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z),
  Q = () => new THREE.Quaternion(),
  { clamp, lerp } = THREE.MathUtils,
  frac = (x) => x - Math.floor(x),
  ease = (x) => {
    x = clamp(x, 0, 1);
    return x * x * (3 - 2 * x);
  };

// When each foot lands, as a share of the cycle, and how long it stays down (duty). Keys: l or r, then the row from the front
export const GAITS = {
  walk4: { duty: 0.68, offset: { l2: 0, l1: 0.25, r2: 0.5, r1: 0.75 } }, // hind foot, then the front foot of the same side
  trot4: { duty: 0.5, offset: { l2: 0, r1: 0, r2: 0.5, l1: 0.5 } },
  gallop4: { duty: 0.3, offset: { l2: 0, r2: 0.12, l1: 0.42, r1: 0.55 } },
  tripod6: { duty: 0.55, offset: { l1: 0, r2: 0, l3: 0, r1: 0.5, l2: 0.5, r3: 0.5 } }, // three feet always make a triangle
  wave6: { duty: 0.8, offset: { l3: 0, l2: 0.17, l1: 0.33, r3: 0.5, r2: 0.67, r1: 0.83 } },
};

export class Walker {
  // Build it in rest, facing +Z. root: moved by the walker. body: pelvis or thorax bone that carries everything. spine: bones from body to chest. head: optional
  // legs: [{ key: 'l1', upper, lower, foot, sole: Vector3 in world, rest }]. The knee bends the way it is bent in rest: a hind leg and a front leg need no setting
  constructor(
    { root, body, spine = [], neck = [], head, legs, height },
    { gait = 'walk4', stride = 0.9, lift = 0.12, sway = 0.25, bob = 0.03, wave = 0.09, ground = () => 0 } = {},
  ) {
    Object.assign(this, {
      root,
      body,
      spine,
      neck,
      head,
      gait,
      stride,
      lift,
      sway,
      bob,
      wave,
      ground,
      phase: 0,
      speed: 0,
      turn: 0,
      air: 0,
      tuck: 0,
      pitch: 0,
      roll: 0,
      high: 0,
      dy: 0,
      crouch: 0,
      lean: 0,
      sink: 0,
    });
    root.updateWorldMatrix(true, true);
    const inv = root.matrixWorld.clone().invert();
    this.rest = new Map();
    root.traverse((o) => {
      if (o.isBone) this.rest.set(o, { p: o.position.clone(), q: o.quaternion.clone() });
    });
    this.legs = legs.map((l) => {
      const a = worldPos(l.upper),
        b = worldPos(l.lower),
        c = worldPos(l.foot),
        axis = b.clone().sub(a).cross(c.clone().sub(b)).normalize();
      return {
        ...l,
        home: l.sole.clone().applyMatrix4(inv),
        up: c.clone().sub(l.sole),
        size: a.distanceTo(b) + b.distanceTo(c),
        axis: axis.applyQuaternion(worldQuat(l.upper).invert()),
        q: worldQuat(root).invert().multiply(worldQuat(l.foot)),
        at: l.sole.clone(),
        from: l.sole.clone(),
        out: l.sole.clone(),
        down: true,
        s: 0,
      };
    });
    this.bodyQ = worldQuat(root).invert().multiply(worldQuat(body));
    this.bodyP = worldPos(body).applyMatrix4(inv);
    this.length = height || this.bodyP.y;
    void setWorldPos;
  }
  reset() {
    this.root.updateWorldMatrix(true, true);
    for (const l of this.legs) {
      const p = this.root.localToWorld(l.home.clone());
      p.y = this.ground(p.x, p.z);
      l.at.copy(p);
      l.from.copy(p);
      l.out.copy(p);
      l.down = true;
    }
  }
  // speed m/s forward, turn rad/s. air 0..1: feet leave the ground and follow the body. tuck 0..1: legs folded in flight. crouch: meters
  update(dt, { speed = 0, turn = 0, air = 0, tuck = 0, crouch = 0, lift = 0, pitch = 0 } = {}) {
    const { root } = this,
      g = GAITS[this.gait];
    for (const [o, r] of this.rest) {
      o.position.copy(r.p);
      o.quaternion.copy(r.q);
    }
    root.rotateY(turn * dt);
    const fwd = V(0, 0, 1).applyQuaternion(root.quaternion);
    root.position.addScaledVector(fwd, speed * dt);
    root.updateWorldMatrix(true, true);
    const travel = Math.abs(speed) + Math.abs(turn) * this.length * 0.6,
      late = Math.max(
        ...this.legs.map((l) => {
          const h = root.localToWorld(l.home.clone());
          return Math.hypot(h.x - l.at.x, h.z - l.at.z);
        }),
      ),
      rate = travel > 0.05 ? travel / this.stride : late > 0.06 && air < 0.5 ? 0.9 : 0;
    this.phase += rate * dt;
    const cycle = rate > 0 ? 1 / rate : 1; // standing still, the cycle goes on until every foot is home
    const mid = V(),
      rows = {};
    let held = 0;
    for (const l of this.legs) {
      const p = frac(this.phase - g.offset[l.key]),
        down = (rate === 0 || p < g.duty) && air < 0.5,
        home = root.localToWorld(l.home.clone());
      if (down && !l.down) l.at.copy(l.out).setY(this.ground(l.out.x, l.out.z));
      if (!down && l.down) l.from.copy(l.out);
      l.down = down;
      let bend = 0;
      if (down) {
        l.out.copy(l.at);
        bend = rate > 0 ? ease((p / g.duty - 0.7) / 0.3) * 0.45 : 0;
      } else {
        const s = air >= 0.5 ? 1 : (p - g.duty) / (1 - g.duty),
          to = home
            .clone()
            .addScaledVector(fwd, (speed * g.duty * cycle) / 2)
            .applyAxisAngle(UP, 0);
        to.y = this.ground(to.x, to.z);
        l.out.lerpVectors(l.from, to, ease(s));
        l.out.y = lerp(l.from.y, to.y, ease(s * 1.2)) + Math.sin(Math.PI * Math.pow(s, 0.8)) * this.lift;
        bend = lerp(0.45, -0.12, ease(s * 1.3)) * (1 - ease((s - 0.75) / 0.25));
      }
      if (air >= 0.5) {
        l.from.copy(home).setY(l.out.y);
        l.out.x = home.x;
        l.out.z = home.z;
      }
      if (down) {
        mid.add(l.out);
        held++;
      }
      l.bend = bend;
      const row = l.key[1];
      (rows[row] ??= []).push(l);
      l.h = down ? l.at.y : lerp(l.from.y, this.ground(home.x, home.z), 0.5);
    }
    // the body stands on the feet that are down: shifted over them, tilted like the ground under them, late by a spring
    const keys = Object.keys(rows).sort(),
      mean = (a) => a.reduce((s, l) => s + l.h, 0) / a.length,
      front = mean(rows[keys[0]]),
      back = mean(rows[keys.at(-1)]),
      span = Math.abs(rows[keys[0]][0].home.z - rows[keys.at(-1)][0].home.z) || 1,
      level = mean(this.legs),
      left = mean(this.legs.filter((l) => l.key[0] === 'l')),
      right = mean(this.legs.filter((l) => l.key[0] === 'r')),
      wide = Math.abs(this.legs[0].home.x) * 2,
      k = 1 - Math.exp(-9 * dt);
    this.pitch += (Math.atan2(back - front, span) - this.pitch) * k;
    this.roll += (Math.atan2(left - right, wide) * 0.6 - this.roll) * k;
    const want = level - crouch - (rate > 0 ? this.bob * (1 + Math.cos(4 * Math.PI * this.phase)) * 0.5 : 0),
      n = Math.max(1, Math.ceil(dt * 120));
    for (let i = 0; i < n; i++) {
      const h = dt / n;
      this.dy += (220 * (want - this.high) - 24 * this.dy) * h;
      this.high += this.dy * h;
    }
    this.lean += ((held ? clamp(root.worldToLocal(mid.divideScalar(held)).x * this.sway, -0.12, 0.12) : 0) - this.lean) * k;
    const B = this.body,
      bp = this.bodyP.clone();
    bp.x += this.lean;
    const wp = root.localToWorld(bp);
    wp.y = root.position.y * air + this.bodyP.y + this.high * (1 - air) + lift;
    setWorldPos(B, wp);
    const rootQ = worldQuat(root);
    setWorldQuat(
      B,
      rootQ
        .clone()
        .multiply(Q().setFromEuler(new THREE.Euler(this.pitch * (1 - air) + pitch, 0, this.roll * (1 - air) - turn * 0.06)))
        .multiply(this.bodyQ),
    );
    // the back bends from side to side, each bone a little after the one before. The head stays level: it is the last thing an animal lets move
    const go = Math.min(1, travel / 0.6),
      side = (i) => Math.sin(2 * Math.PI * (this.phase - 0.08 * i)) * this.wave * go + turn * 0.1;
    this.spine.forEach((b, i) =>
      setWorldQuat(
        b,
        Q()
          .setFromAxisAngle(UP, side(i) * (i % 2 ? -1 : 1) * 0.7 + turn * 0.08)
          .multiply(worldQuat(b)),
      ),
    );
    this.neck.forEach((b) =>
      setWorldQuat(
        b,
        Q()
          .setFromAxisAngle(UP, turn * 0.22)
          .multiply(worldQuat(b)),
      ),
    );
    if (this.head) {
      const r = this.rest.get(this.head);
      void r;
      const level = rootQ.clone().multiply((this.headQ ??= rootQ.clone().invert().multiply(worldQuat(this.head))));
      setWorldQuat(
        this.head,
        worldQuat(this.head).slerp(
          Q()
            .setFromAxisAngle(UP, turn * 0.25)
            .multiply(level),
          0.8,
        ),
      );
    }
    let need = 0;
    const hockOf = (l) =>
      l.out.clone().add(
        l.up
          .clone()
          .applyQuaternion(rootQ)
          .applyQuaternion(Q().setFromAxisAngle(V(1, 0, 0).applyQuaternion(rootQ), l.bend)),
      );
    for (const l of this.legs)
      if (l.down && air < 0.5) {
        const hip = worldPos(l.upper),
          h = hockOf(l),
          dx = Math.hypot(h.x - hip.x, h.z - hip.z),
          m = l.size * 0.985;
        need = Math.max(need, hip.y - h.y - Math.sqrt(Math.max(1e-4, m * m - dx * dx)));
      }
    this.sink += (Math.min(need, this.length * 0.3) - this.sink) * (1 - Math.exp(-(need > this.sink ? 30 : 6) * dt));
    if (this.sink > 1e-4) {
      const p = worldPos(B);
      p.y -= this.sink;
      setWorldPos(B, p);
    } // low enough for the longest leg
    for (const l of this.legs) {
      const flight = B.localToWorld((l.fly ??= B.worldToLocal(root.localToWorld(l.home.clone()))).clone()),
        folded = flight
          .clone()
          .addScaledVector(UP, this.length * 0.42 * tuck)
          .addScaledVector(fwd, -this.length * 0.5 * tuck),
        sole = l.out.clone().lerp(folded, air),
        side = V(1, 0, 0).applyQuaternion(rootQ),
        pitchQ = Q().setFromAxisAngle(side, lerp(l.bend, 0.5 + tuck * 0.7, air)),
        hock = sole.clone().add(l.up.clone().applyQuaternion(rootQ).applyQuaternion(pitchQ));
      l.miss = 0;
      twoBone(l.upper, l.lower, l.foot, hock, l.axis, { reach: 0.998 });
      l.miss = worldPos(l.foot).distanceTo(hock);
      setWorldQuat(l.foot, pitchQ.multiply(rootQ).multiply(l.q));
    }
    root.updateWorldMatrix(true, true);
  }
}

export class Wings {
  // sides: [{ s: 1 left or -1 right, shoulder, elbow, wrist, fingers: [bones], fold: { shoulder, elbow, wrist, fingers: [...] } }], fold: local quaternions of the closed wing
  constructor(sides, { span = 6, sweep = 0.95 } = {}) {
    this.sides = sides;
    this.sweep = sweep;
    this.beat = 0;
    this.freq = clamp(5.2 / Math.pow(span, 0.75), 0.7, 9);
    this.open = 0;
    this.heave = 0;
    for (const w of sides) w.rest = [w.shoulder, w.elbow, w.wrist, ...w.fingers].map((b) => b.quaternion.clone());
  }
  // open 0..1 spreads, flap 0..1 beats, cup 0..1 pulls the wings forward to brake. Call it after the body has moved
  update(dt, { open = 1, flap = 1, cup = 0, effort = 1 } = {}) {
    this.open += (open - this.open) * (1 - Math.exp(-7 * dt));
    this.beat += dt * this.freq * (0.75 + 0.25 * effort) * (flap > 0.02 ? 1 : 0);
    const c = frac(this.beat),
      t = c < 0.56 ? (c / 0.56) * 0.5 : 0.5 + ((c - 0.56) / 0.44) * 0.5,
      wave = (lag) => Math.cos(2 * Math.PI * (t - lag)),
      up = Math.max(0, -Math.sin(2 * Math.PI * (t - 0.06))); // the stroke down takes 56% of the beat
    this.heave = Math.sin(2 * Math.PI * (t - 0.12)) * flap; // the body rises while the wings go down
    for (const { s, shoulder, elbow, wrist, fingers, rest, fold } of this.sides) {
      const o = this.open,
        at = (a, b) => ease((o - a) / (b - a)),
        all = [shoulder, elbow, wrist, ...fingers],
        closed = [fold.shoulder, fold.elbow, fold.wrist, ...fold.fingers],
        when = [at(0, 0.6), at(0.1, 0.8), at(0.25, 0.95), ...fingers.map(() => at(0.35, 1))];
      all.forEach((b, i) => b.quaternion.copy(closed[i]).slerp(rest[i], when[i]));
      const A = this.sweep * flap * o,
        turn = (b, x, y, z) => b.quaternion.premultiply(Q().setFromEuler(new THREE.Euler(x, y * s, z * s)));
      turn(
        shoulder,
        0.16 * flap * o * Math.sin(2 * Math.PI * t) - cup * 0.55 * o,
        -0.12 * flap * o * Math.sin(2 * Math.PI * t) - cup * 0.5 * o,
        A * 0.62 * wave(0) + 0.1 * o,
      );
      turn(elbow, 0, 0.55 * up * flap * o, A * 0.3 * wave(0.09));
      turn(wrist, 0, 0.7 * up * flap * o, A * 0.28 * wave(0.16));
      fingers.forEach((f, i) => turn(f, 0, -0.1 * i * up * flap * o, A * 0.2 * wave(0.22 + 0.02 * i)));
    }
  }
}

// Local rotations that point each bone of a list along a direction (world, rest facing +Z). Parents first. Used to write a folded wing by hand: poseFrom([[shoulder, elbow, [0.1, 0.2, -1]], ...])
export function poseFrom(list) {
  const saved = list.map(([b]) => b.quaternion.clone()),
    out = list.map(([b, end, dir]) => {
      const e = end.isVector3 ? b.localToWorld(end.clone()) : worldPos(end);
      setWorldQuat(
        b,
        Q()
          .setFromUnitVectors(e.sub(worldPos(b)).normalize(), V(...dir).normalize())
          .multiply(worldQuat(b)),
      );
      return b.quaternion.clone();
    });
  list.forEach(([b], i) => {
    b.quaternion.copy(saved[i]);
    b.updateWorldMatrix(false, true);
  });
  return out;
}
