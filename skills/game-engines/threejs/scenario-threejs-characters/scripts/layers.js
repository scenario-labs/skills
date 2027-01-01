// layers.js: who drives which bone, and how much. Clips keep explicit weights and times; the mixer only samples them.
import * as THREE from 'three';
import { worldPos, worldQuat, setWorldQuat, sample } from './rig.js';

const { clamp, lerp, smoothstep } = THREE.MathUtils,
  UP = new THREE.Vector3(0, 1, 0);

// Tracks that never move keep one key: without it, a bone would lose its weight in a blend. Drops positions and scales of every bone but the hips.
// inPlace: 'loop' takes the straight line of travel out and keeps the sway of the hips: walk, run. true pins the hips over their rest place, sway included: when the character receives all of that movement from elsewhere (dash, dodge, rootMotion)
export function slim(rig, clip, { inPlace = false } = {}) {
  const hips = rig.bone.hips.name,
    still = (t) => {
      const n = t.getValueSize();
      for (let i = n; i < t.values.length; i++) if (Math.abs(t.values[i] - t.values[i % n]) > 1e-4) return false;
      return true;
    };
  const c = clip.clone();
  c.tracks = c.tracks.filter((t) => t.name.endsWith('.quaternion') || t.name === hips + '.position');
  const lost = c.tracks.filter((t) => still(t) && !t.name.startsWith(hips)).length;
  for (const t of c.tracks)
    if (still(t)) {
      t.times = t.times.slice(0, 1);
      t.values = t.values.slice(0, t.getValueSize());
    }
  if (inPlace) {
    const t = c.tracks.find((k) => k.name === hips + '.position'),
      parent = rig.bone.hips.parent,
      rest = rig.rest.p.hips.clone().setY(0);
    rig.restore();
    const p = Array.from(t.times, (_, i) => parent.localToWorld(new THREE.Vector3().fromArray(t.values, i * 3))),
      travel = p[p.length - 1].clone().sub(p[0]).setY(0),
      sway = p.map((a, i) =>
        (inPlace === 'loop'
          ? a.clone().addScaledVector(travel, -(t.times[i] - t.times[0]) / (t.times[p.length - 1] - t.times[0] || 1))
          : rest.clone()
        ).setY(0),
      ),
      middle = sway.reduce((m, a) => m.add(a), new THREE.Vector3()).divideScalar(p.length);
    p.forEach((a, i) => parent.worldToLocal(sway[i].sub(middle).add(rest).setY(a.y)).toArray(t.values, i * 3));
  }
  return Object.assign(c, { still: lost });
}

// Ground speed, stride and contacts of a walk or run that stays in place. phase 0 = the left foot reaches furthest forward
export function gait(rig, clip, { fps = 240, band = 0.012 } = {}) {
  const P = { l: [], r: [] };
  sample(rig, clip, fps, () => {
    for (const s of ['l', 'r']) P[s].push(worldPos(rig.bone[s + 'Toe'] || rig.bone[s + 'Foot']));
  });
  const n = P.l.length - 1,
    speeds = [],
    on = {},
    front = {};
  for (const s of ['l', 'r']) {
    const p = P[s],
      low = Math.min(...p.map((v) => v.y));
    on[s] = p.map((v, i) => {
      const w = p[(i + 1) % n],
        back = (v.z - w.z) * fps,
        down = v.y < low + band && w.y < low + band && back > 0;
      if (down) speeds.push(back);
      return down;
    });
    front[s] = p.indexOf(p.reduce((a, b) => (b.z > a.z ? b : a))) / n;
  }
  speeds.sort((a, b) => a - b);
  const speed = speeds[speeds.length >> 1] || 0;
  return {
    speed,
    stride: speed * clip.duration,
    start: front.l,
    duration: clip.duration,
    contact: (s, phase) => on[s][Math.floor(((((phase + front.l) % 1) + 1) % 1) * n)],
  };
}

// One clip becomes two: legs (hips included) and the rest. Three.js has no mask, a clip with fewer tracks is the mask
export function split(rig, clip) {
  const legs = new Set();
  const add = (o) => {
    if (o) {
      legs.add(o.name);
      if (o !== rig.bone.hips) o.children.forEach(add);
    }
  };
  [rig.bone.hips, rig.bone.lThigh, rig.bone.rThigh].forEach(add);
  const part = (keep) => {
    const c = clip.clone();
    c.tracks = c.tracks.filter((t) => legs.has(t.name.slice(0, t.name.lastIndexOf('.'))) === keep);
    c.name += keep ? '_legs' : '_torso';
    return c;
  };
  return { legs: part(true), torso: part(false) };
}

// A small reaction laid over whatever plays: a flinch, a breath, a nod. angles: { spine1: [pitch, yaw, roll], ... } degrees in the character's own axes, pitch forward. An additive clip: right for a few degrees, wrong for an attack (the pose below shows through)
export function reaction(rig, angles, { rise = 0.07, fall = 0.4, name = 'reaction' } = {}) {
  rig.restore();
  const n = 16,
    times = Array.from({ length: n + 1 }, (_, i) => (i / n) * (rise + fall)),
    face = worldQuat(rig.root),
    tracks = [];
  for (const k in angles) {
    const b = rig.bone[k],
      w = worldQuat(b),
      [x, y, z] = angles[k].map((a) => a / 57.3),
      turn = face
        .clone()
        .multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'YXZ')))
        .multiply(face.clone().invert()),
      d = w.clone().invert().multiply(turn).multiply(w),
      one = new THREE.Quaternion(),
      v = [];
    for (const t of times) {
      const e = t < rise ? smoothstep(t, 0, rise) : 1 - smoothstep(t, rise, rise + fall);
      v.push(...one.clone().slerp(d, e).toArray());
    }
    tracks.push(new THREE.QuaternionKeyframeTrack(b.name + '.quaternion', times, v));
  }
  const c = new THREE.AnimationClip(name, rise + fall, tracks);
  c.blendMode = THREE.AdditiveAnimationBlendMode;
  return c;
}

export class Layers {
  // clips: { idle, walk, run, ... } already on this rig, walk and run in place. events: { slash: [[0.66, 'hit']] }, seconds in the clip
  constructor(rig, clips, { events = {} } = {}) {
    Object.assign(this, {
      rig,
      events,
      mixer: new THREE.AnimationMixer(rig.root),
      a: {},
      clips,
      phase: 0,
      time: 0,
      speed: 0,
      moving: 0,
      run: 0,
      base: null,
      act: null,
      was: [],
      freeze: 0,
      fired: [],
    });
    this.gaits = {};
    for (const k of ['walk', 'run']) if (clips[k]) this.gaits[k] = gait(rig, clips[k]);
    for (const k in clips) this.a[k] = this.actions(k);
    this.chest = {};
    this.spine = rig.bone.spine0;
    for (const k in clips) if (!['idle', 'walk', 'run'].includes(k)) this.aim(k);
  }
  actions(name) {
    const { legs, torso } = split(this.rig, this.clips[name]);
    return [legs, torso].map((c) => {
      const a = this.mixer.clipAction(c);
      a.play();
      a.timeScale = 0;
      a.setEffectiveWeight(0);
      return a;
    });
  }
  // where the chest of a clip points, in the character's space. An attack made standing keeps its aim when the hips below are running.
  // Sampling puts the rig in its rest pose, at its first place: done for every clip at load. A clip added later gets the pose on screen back
  aim(name) {
    if (!this.chest[name]) {
      const o = [],
        now = this.rig.snapshot(),
        kept = this.rig.kept;
      this.rig.restore();
      sample(this.rig, this.clips[name], 60, () => o.push(worldQuat(this.rig.root).invert().multiply(worldQuat(this.spine))));
      this.chest[name] = o;
      this.rig.restore(now).kept = kept;
    }
    return this.chest[name];
  }
  // one-shot. where: 'whole', 'torso', or 'auto': torso while the feet walk, whole body at rest. Starts from the weights on screen: the clip it replaces keeps fading from where it is
  play(name, { fade = 0.12, out = 0.2, where = 'auto', rate = 1, from = 0, to = this.clips[name].duration } = {}) {
    this.aim(name);
    if (this.act) this.was.push(this.act);
    // the same attack again while the last one fades: an action holds one time and one weight, so it gets a second one
    const used = new Set(this.was.map((x) => x.slot));
    let slot = name;
    for (let i = 2; used.has(slot); i++) slot = name + '#' + i;
    this.a[slot] ??= this.actions(name);
    this.act = { name, slot, t: from, to, fade, out, where, rate, w: 0 };
    return this.act;
  }
  react(clip, weight = 1) {
    return this.mixer.clipAction(clip).reset().setLoop(THREE.LoopOnce, 1).setEffectiveTimeScale(1).setEffectiveWeight(weight).play();
  } // clip from reaction()
  pause(seconds) {
    this.freeze = Math.max(this.freeze, seconds);
  } // hit pause: the act and the walk hold together
  set(k, t, legs, torso) {
    const [a, b] = this.a[k];
    a.time = b.time = t;
    a.setEffectiveWeight(legs);
    b.setEffectiveWeight(torso);
  }

  // speed: ground speed in m/s. Returns the events passed during this frame
  update(dt, speed) {
    this.fired.length = 0;
    if (this.freeze > 0) {
      const hold = Math.min(this.freeze, dt);
      this.freeze -= hold;
      dt -= hold * 0.94;
    }
    this.time += dt;
    this.speed = speed;
    const { walk, run } = this.gaits;
    this.run = walk && run ? smoothstep(speed, walk.speed * 1.05, run.speed * 0.95) : 0;
    const want = walk ? smoothstep(speed, 0.05, walk.speed * 0.7) : 0;
    this.moving += (want - this.moving) * (1 - Math.exp(-14 * dt)); // idle comes back on its own clock, the legs are held by Feet
    if (walk) this.phase = (this.phase + (speed * dt) / lerp(walk.stride, run ? run.stride : walk.stride, this.run)) % 1;
    let legs = 1,
      torso = 1;
    const acts = this.act ? [this.act, ...this.was] : this.was;
    for (const k in this.a) this.set(k, this.a[k][0].time, 0, 0);
    for (const x of acts) {
      const t0 = x.t;
      x.t = Math.min(x.to, x.t + dt * x.rate);
      if (x === this.act) for (const [at, name] of this.events[x.name] || []) if (t0 < at && x.t >= at) this.fired.push(name); // an act that was replaced fades in silence
      const ends = x !== this.act || x.t >= x.to - x.out * x.rate;
      x.w = clamp(x.w + (ends ? -dt / x.out : dt / x.fade), 0, 1);
      const w = x.w * x.w * (3 - 2 * x.w),
        l = x.where === 'whole' ? w : x.where === 'torso' ? 0 : w * (1 - this.moving);
      x.legs = legs * l;
      x.torso = torso * w;
      this.set(x.slot, x.t, x.legs, x.torso);
      legs *= 1 - l;
      torso *= 1 - w;
    }
    if (this.act && this.act.w === 0 && this.act.t > this.act.fade) this.act = null;
    this.was = this.was.filter((x) => x.w > 0);
    const m = this.moving,
      put = (k, t, w) => this.set(k, t, w * legs, w * torso);
    if (this.a.idle) put('idle', this.time % this.clips.idle.duration, 1 - m);
    if (walk) put('walk', ((this.phase + walk.start) % 1) * walk.duration, m * (1 - this.run));
    if (run) put('run', ((this.phase + run.start) % 1) * run.duration, m * this.run);
    this.rig.undo();
    this.mixer.update(dt);
    this.rig.keep();
    this.rig.root.updateWorldMatrix(true, true);
    for (const x of acts) {
      const k = x.torso * (1 - x.legs);
      if (k < 0.01) continue;
      const o = this.aim(x.name),
        i = Math.min(o.length - 1, Math.round(x.t * 60));
      setWorldQuat(this.spine, worldQuat(this.spine).slerp(worldQuat(this.rig.root).multiply(o[i]), k));
    }
    return this.fired;
  }
  contacts = (s) => (this.moving < 0.5 ? undefined : (this.run > 0.5 ? this.gaits.run : this.gaits.walk)?.contact(s, this.phase));
  // the foot to start on: the phase where the foot that is behind leaves the ground
  startOn(s) {
    this.phase = s === 'l' ? 0.62 : 0.12;
  }
}

// Travel hidden in a clip: take it out of the hips and give it to the character. delta(t0, t1): a Vector3 in the character's own axes at t0, loops included.
// turn: the heading goes too. The vector then carries yaw, in radians: position.add(d.applyQuaternion(quaternion)), then rotateY(d.yaw)
export function rootMotion(rig, clip, { fps = 60, turn = false } = {}) {
  rig.restore();
  const p = [],
    yaw = [],
    rest = rig.rest.p.hips.clone().sub(worldPos(rig.root)).setY(0),
    unrest = rig.rest.q.hips.clone().invert(),
    spin = (v, a) => v.applyAxisAngle(UP, a);
  sample(rig, clip, fps, () => {
    const f = new THREE.Vector3(0, 0, 1).applyQuaternion(worldQuat(rig.bone.hips).multiply(unrest)),
      was = yaw[yaw.length - 1] ?? 0,
      a = turn ? Math.atan2(f.x, f.z) : 0;
    yaw.push(was + Math.atan2(Math.sin(a - was), Math.cos(a - was)));
    p.push(worldPos(rig.bone.hips).sub(spin(rest.clone(), a))); // where the character stands, hips over their rest place
  });
  const at = (t) => {
      const x = clamp(t, 0, clip.duration) * fps,
        i = Math.max(0, Math.min(p.length - 2, Math.floor(x)));
      return { p: p[i].clone().lerp(p[i + 1], x - i), yaw: lerp(yaw[i], yaw[i + 1], x - i) };
    },
    leg = (t0, t1) => {
      const a = at(t0),
        b = at(t1);
      return { d: spin(b.p.sub(a.p).setY(0), -a.yaw), yaw: b.yaw - a.yaw };
    },
    still = slim(rig, clip, { inPlace: true });
  if (turn) {
    const t = still.tracks.find((k) => k.name === rig.bone.hips.name + '.quaternion'),
      up = worldQuat(rig.bone.hips.parent),
      down = up.clone().invert(),
      times = Float32Array.from(p, (_, i) => Math.min(i / fps, clip.duration)),
      read = clip.tracks.find((k) => k.name === t.name).createInterpolant(),
      q = new THREE.Quaternion();
    t.values = new Float32Array(times.length * 4);
    t.times = times;
    times.forEach((time, i) => {
      q.setFromAxisAngle(UP, -yaw[i]);
      down
        .clone()
        .multiply(q)
        .multiply(up)
        .multiply(q.fromArray(read.evaluate(time)))
        .toArray(t.values, i * 4);
    });
  }
  return {
    clip: still,
    total: leg(0, clip.duration).d,
    yaw: yaw[0], // heading of the clip when it starts, 0 when it starts straight ahead
    delta(t0, t1) {
      const a = leg(t0, t1 < t0 ? clip.duration : t1);
      if (t1 < t0) {
        const b = leg(0, t1);
        a.d.add(spin(b.d, a.yaw));
        a.yaw += b.yaw;
      }
      return Object.assign(a.d, { yaw: a.yaw });
    },
  };
}

// Lean and settle: the body tips into speed changes and turns, then comes to rest a little late. After Layers.update(), before Feet
export class Weight {
  constructor(rig, { lean = 0.35, max = 0.3, stiffness = 120, damping = 15 } = {}) {
    Object.assign(this, {
      rig,
      lean,
      max,
      stiffness,
      damping,
      v: new THREE.Vector3(),
      x: new THREE.Vector3(),
      dx: new THREE.Vector3(),
      y: 0,
      dy: 0,
    });
    this.bones = ['spine0', 'spine1', 'spine2'].map((k) => rig.bone[k]).filter(Boolean);
  }
  land(speed) {
    this.dy -= clamp(speed * 0.94, 0.6, 5.5);
  } // vertical speed at touchdown, m/s: the hips keep falling at that speed, the legs brake them
  // dt 0 is a pause: the pose is held, nothing advances
  update(dt, velocity) {
    const a = dt > 0 ? velocity.clone().sub(this.v).divideScalar(dt) : new THREE.Vector3();
    if (dt > 0) this.v.copy(velocity);
    const n = Math.ceil(Math.max(0, dt) * 120),
      h = dt / n;
    for (let i = 0; i < n; i++) {
      this.dx
        .addScaledVector(
          a
            .clone()
            .multiplyScalar(this.lean / 9.81)
            .clampLength(0, this.max)
            .sub(this.x),
          this.stiffness * h,
        )
        .multiplyScalar(Math.exp(-this.damping * h));
      this.x.addScaledVector(this.dx, h);
      this.dy += (-59 * this.y - 15.4 * this.dy) * h;
      this.y += this.dy * h;
    }
    const ang = this.x.length(),
      H = this.rig.bone.hips;
    if (this.y < -1e-3) {
      const side = new THREE.Vector3(1, 0, 0).applyQuaternion(this.rig.facing()),
        q = new THREE.Quaternion().setFromAxisAngle(side, (-this.y * 1.3) / this.bones.length);
      for (const b of this.bones) setWorldQuat(b, q.clone().multiply(worldQuat(b)));
    }
    if (ang > 1e-4) {
      const axis = UP.clone().cross(this.x).normalize(),
        q = new THREE.Quaternion().setFromAxisAngle(axis, ang / this.bones.length);
      for (const b of this.bones) setWorldQuat(b, q.clone().multiply(worldQuat(b)));
    }
    const p = worldPos(H).addScaledVector(this.x, -0.12);
    p.y += this.y;
    H.position.copy(H.parent.worldToLocal(p));
    H.updateWorldMatrix(false, true);
  }
}
