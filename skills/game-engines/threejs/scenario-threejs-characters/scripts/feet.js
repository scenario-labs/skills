// feet.js: feet that hold the ground. plantFeet() corrects a clip once (steps, slopes, slide); Feet does it live, after mixer.update().
import * as THREE from 'three';
import { UP, worldPos, worldQuat, setWorldQuat, setWorldPos, sample } from './rig.js';

const V = () => new THREE.Vector3(),
  Q = () => new THREE.Quaternion(),
  clamp = THREE.MathUtils.clamp,
  smooth = (x) => {
    x = clamp(x, 0, 1);
    return x * x * (3 - 2 * x);
  };

// The knee bends around one axis, kept in the thigh's own space. Read it in rest: a pole vector in the world flips when the leg turns
export function kneeAxis(rig, s) {
  const x = V().subVectors(rig.rest.p.lThigh, rig.rest.p.rThigh).setY(0).normalize();
  return x.applyQuaternion(rig.rest.q[s + 'Thigh'].clone().invert());
}

// Thigh and shin turn so that the ankle reaches target. reach: longest hip to ankle distance allowed, as a share of the leg. Returns knee flexion in radians
export function twoBone(thigh, shin, foot, target, axisInThigh, { reach = 0.995 } = {}) {
  const a = worldPos(thigh),
    b = worldPos(shin),
    c = worldPos(foot),
    u = a.distanceTo(b),
    l = b.distanceTo(c),
    axis = axisInThigh.clone().applyQuaternion(worldQuat(thigh)).normalize();
  const d = clamp(a.distanceTo(target), Math.abs(u - l) + 1e-3, (u + l) * reach),
    ab = b.clone().sub(a),
    bc = c.clone().sub(b);
  axis.projectOnPlane(ab).normalize();
  const now = Math.atan2(ab.clone().cross(bc).dot(axis), ab.dot(bc)),
    want = Math.PI - Math.acos(clamp((u * u + l * l - d * d) / (2 * u * l), -1, 1));
  setWorldQuat(
    shin,
    Q()
      .setFromAxisAngle(axis, want - now)
      .multiply(worldQuat(shin)),
  );
  setWorldQuat(
    thigh,
    Q().setFromUnitVectors(worldPos(foot).sub(a).normalize(), target.clone().sub(a).normalize()).multiply(worldQuat(thigh)),
  );
  return want;
}

// Sole points in the space of the foot and toe bones: heel, ball, tip. From the skin when there is one, from the joints otherwise. Call it in rest
export function soles(rig) {
  const out = {};
  for (const s of ['l', 'r']) {
    const F = rig.bone[s + 'Foot'],
      T = rig.bone[s + 'Toe'],
      pts = [];
    const foot = new Set([F, T]); // every joint under the ankle: detailed rigs share the sole among five of them
    F.traverse((o) => foot.add(o));
    for (const m of rig.meshes) {
      const w = m.geometry.attributes.skinWeight,
        j = m.geometry.attributes.skinIndex,
        ids = m.skeleton.bones.map((b, i) => (foot.has(b) ? i : -1)).filter((i) => i >= 0),
        v = V();
      for (let i = 0; i < w.count; i++) {
        let sum = 0;
        for (let c = 0; c < 4; c++) if (ids.includes(j.getComponent(i, c))) sum += w.getComponent(i, c);
        if (sum > 0.8) pts.push(m.getVertexPosition(i, v).applyMatrix4(m.matrixWorld).clone());
      }
    }
    const ankle = worldPos(F),
      toe = T ? worldPos(T) : ankle.clone().add(V().set(0, 0, 0.12).applyQuaternion(rig.facing())),
      fwd = V().subVectors(toe, ankle).setY(0).normalize(),
      low = pts.length ? Math.min(...pts.map((p) => p.y)) : Math.min(ankle.y, toe.y) - 0.02,
      flat = pts.filter((p) => p.y < low + 0.012),
      along = (p) => p.clone().sub(ankle).dot(fwd),
      z = flat.length ? flat.map(along) : [-0.06, along(toe) + 0.07];
    const at = (d) => ankle.clone().addScaledVector(fwd, d).setY(low),
      inBone = (b, p) => b.worldToLocal(p.clone());
    out[s] = {
      heel: inBone(F, at(Math.min(...z))),
      ball: inBone(F, at(along(toe))),
      tip: inBone(T || F, at(Math.max(...z))),
      length: Math.max(...z) - Math.min(...z),
      low,
    };
  }
  return out;
}
const solePoints = (rig, S, s) => {
  const F = rig.bone[s + 'Foot'],
    T = rig.bone[s + 'Toe'] || F;
  return { heel: F.localToWorld(S[s].heel.clone()), ball: F.localToWorld(S[s].ball.clone()), tip: T.localToWorld(S[s].tip.clone()) };
};

// Contact labels for a clip that has none: a point is down when it is slow and low, majority of 5 frames. At 30 fps or more.
// Low against the floor of the take, which rises or sinks in many captures (10 cm in 7 s was seen): the lowest that the same point gets within 0.67 s, as long as that is within drift meters of the rest. A take on stairs: drift: Infinity
export function findContacts(rig, clip, { fps = 60, speed = 0.4, height = 0.05, drift = 0.12 } = {}) {
  const S = soles(rig),
    P = { l: [], r: [] };
  sample(rig, clip, fps, () => {
    for (const s of ['l', 'r']) P[s].push(solePoints(rig, S, s));
  });
  const out = { fps };
  for (const s of ['l', 'r']) {
    out[s] = {};
    for (const k of ['heel', 'ball']) {
      const p = P[s].map((x) => x[k]),
        n = p.length,
        reach = Math.round(fps * 0.67),
        floor = p.map((_, i) => {
          let y = Infinity;
          for (let j = Math.max(0, i - reach); j <= Math.min(n - 1, i + reach); j++) y = Math.min(y, p[j].y);
          return y - S[s].low > drift ? S[s].low : y;
        }),
        raw = p.map((x, i) => {
          const a = p[Math.max(0, i - 1)],
            b = p[Math.min(n - 1, i + 1)];
          return x.y - floor[i] < height && (a.distanceTo(b) * fps) / (Math.min(n - 1, i + 1) - Math.max(0, i - 1)) < speed;
        });
      out[s][k] = raw.map((_, i) => {
        let c = 0,
          m = 0;
        for (let j = i - 2; j <= i + 2; j++)
          if (raw[j] !== undefined) {
            c += raw[j];
            m++;
          }
        return c > m / 2;
      });
    }
  }
  return out;
}
// Labels written by npz_to_glb.mjs: gltf.asset.extras
export const contactsFrom = ({ fps, contacts: c }) => ({
  fps,
  l: { heel: [...c[0]].map(Number).map(Boolean), ball: [...c[1]].map(Number).map(Boolean) },
  r: { heel: [...c[3]].map(Number).map(Boolean), ball: [...c[4]].map(Number).map(Boolean) },
});

// Rewrites the legs of a clip: each planted foot keeps one place, its sole lies on ground(x, z), swings clear the next step, the hips rise with the feet and come down, slowly, where a leg is too short.
export function plantFeet(
  rig,
  clip,
  { contacts, ground = () => 0, fps = 60, clear = 0.02, minPhase = 0.07, flatten = 1, reach = 0.99, lift = 0.1, settle = 0.35 } = {},
) {
  rig.restore();
  const S = soles(rig),
    C = contacts || findContacts(rig, clip),
    raw = [],
    ax = { l: kneeAxis(rig, 'l'), r: kneeAxis(rig, 'r') },
    base = S.l.low;
  const n = sample(rig, clip, fps, () => {
    const f = { hips: worldPos(rig.bone.hips) };
    for (const s of ['l', 'r'])
      f[s] = {
        ...solePoints(rig, S, s),
        ankle: worldPos(rig.bone[s + 'Foot']),
        hip: worldPos(rig.bone[s + 'Thigh']),
        q: worldQuat(rig.bone[s + 'Foot']),
        t: rig.bone[s + 'Toe'] && worldQuat(rig.bone[s + 'Toe']),
        toe: worldPos(rig.bone[s + 'Toe'] || rig.bone[s + 'Foot']),
      };
    raw.push(f);
  });
  const flag = (s, k, i) => !!C[s][k][Math.min(C[s][k].length - 1, Math.round((i / fps) * C.fps))],
    out = { l: [], r: [] },
    plants = { l: [], r: [] },
    flat = { l: [], r: [] };
  const box = (a, r) =>
      a.map((_, i) => {
        let x = 0,
          m = 0;
        for (let j = Math.max(0, i - r); j <= Math.min(a.length - 1, i + r); j++) {
          x += a[j];
          m++;
        }
        return x / m;
      }),
    most = (a, r) => a.map((_, i) => Math.max(...a.slice(Math.max(0, i - r), i + r + 1)));
  for (const s of ['l', 'r']) {
    const heel = raw.map((_, i) => flag(s, 'heel', i)),
      ball = raw.map((_, i) => flag(s, 'ball', i)),
      on = heel.map((h, i) => h || ball[i]),
      P = [];
    let a = -1;
    for (let i = 0; i <= n; i++) {
      if (i < n && on[i] && a < 0) a = i;
      if ((i === n || !on[i]) && a >= 0) {
        if (i - a >= minPhase * fps) P.push([a, i - 1]);
        else on.fill(false, a, i);
        a = -1;
      }
    }
    // the foot is flat when both ends are down: its pitch and roll go, its heading stays
    flat[s] = box(
      raw.map((_, i) => (heel[i] && ball[i] ? flatten : 0)),
      Math.round(fps * 0.04),
    );
    const fixed = raw.map((f, i) => {
      const r = f[s],
        yawed = V().subVectors(r.ball, r.heel).setY(0).normalize(),
        restFwd = rig.rest.p[s + 'Toe']
          ? V()
              .subVectors(rig.rest.p[s + 'Toe'], rig.rest.p[s + 'Foot'])
              .setY(0)
              .normalize()
          : V().set(0, 0, 1).applyQuaternion(rig.facing()), // no toe bone: the way the character faces, as in soles()
        level = Q()
          .setFromUnitVectors(restFwd, yawed)
          .multiply(rig.rest.q[s + 'Foot']),
        q = r.q.clone().slerp(level, flat[s][i]),
        turn = q.clone().multiply(r.q.clone().invert()),
        t =
          r.t &&
          r.t.clone().slerp(
            Q()
              .setFromUnitVectors(restFwd, yawed)
              .multiply(rig.rest.q[s + 'Toe']),
            flat[s][i],
          ),
        move = (p) => p.clone().sub(r.ankle).applyQuaternion(turn).add(r.ankle),
        tip = r.t ? r.tip.clone().sub(r.toe).applyQuaternion(t.clone().multiply(r.t.clone().invert())).add(move(r.toe)) : move(r.tip);
      return { q, t, heel: move(r.heel), ball: move(r.ball), tip };
    });
    const cor = new Array(n).fill(null);
    for (const [i0, i1] of P) {
      // one place for the ball while it is down; heel-only frames before and after pivot on the heel
      const m = V();
      let c = 0;
      for (let i = i0; i <= i1; i++)
        if (ball[i]) {
          m.add(fixed[i].ball);
          c++;
        }
      const key = c ? 'ball' : 'heel';
      if (!c)
        for (let i = i0; i <= i1; i++) {
          m.add(fixed[i].heel);
          c++;
        }
      m.divideScalar(c);
      const y = ground(m.x, m.z);
      plants[s].push({ from: i0 / fps, to: i1 / fps, x: m.x, y, z: m.z });
      let first = i0,
        last = i1;
      if (key === 'ball') {
        while (!ball[first]) first++;
        while (!ball[last]) last--;
      }
      const put = (i, p, k) => {
        const low = Math.min(fixed[i].heel.y, fixed[i].ball.y, fixed[i].tip.y);
        cor[i] = V().set(p.x - fixed[i][k].x, y + base - low, p.z - fixed[i][k].z);
      };
      for (let i = first; i <= last; i++) put(i, m, key);
      const h0 = fixed[first].heel.clone().add(cor[first]),
        h1 = fixed[last].heel.clone().add(cor[last]);
      for (let i = i0; i < first; i++) put(i, h0, 'heel');
      for (let i = last + 1; i <= i1; i++) put(i, h1, 'heel');
    }
    const known = cor.map((c, i) => (c ? i : -1)).filter((i) => i >= 0);
    for (let i = 0; i < n; i++)
      if (!cor[i]) {
        let p = -1,
          q = -1;
        for (const k of known) {
          if (k < i) p = k;
          else {
            q = k;
            break;
          }
        }
        cor[i] = p < 0 ? (q < 0 ? V() : cor[q].clone()) : q < 0 ? cor[p].clone() : cor[p].clone().lerp(cor[q], smooth((i - p) / (q - p)));
      }
    // swinging feet stay above whatever is under them. The margin grows over a tenth of a second from the contact: given at once, the foot jumps and the knee snaps
    const ramp = on.map((_, i) => {
      let d = 0;
      const far = Math.round(fps * 0.1);
      while (d < far && !on[i - d] && !on[i + d]) d++;
      return smooth(d / far);
    });
    const need = fixed.map((f, i) =>
        on[i]
          ? 0
          : Math.max(
              0,
              ...['heel', 'ball', 'tip'].map((k) => ground(f[k].x + cor[i].x, f[k].z + cor[i].z) + base + clear * ramp[i] - f[k].y - cor[i].y),
            ),
      ),
      up = box(most(need, Math.round(fps * 0.05)), Math.round(fps * 0.05));
    out[s] = fixed.map((f, i) => ({
      ...f,
      c: cor[i].setY(cor[i].y + (on[i] ? 0 : Math.max(up[i] * ramp[i], need[i]))),
      ankle: raw[i][s].ankle.clone().add(cor[i]),
    }));
    out[s].on = on;
    out[s].ball_ = ball;
  }
  // the hips follow the mean of both feet, smoothed over a third of a second, then come down where a leg would be too short
  const mid = (k) =>
      box(
        box(
          raw.map((_, i) => (out.l[i].c[k] + out.r[i].c[k]) / 2),
          Math.round(fps * 0.14),
        ),
        Math.round(fps * 0.1),
      ),
    hx = mid('x'),
    hy = mid('y'),
    hz = mid('z');
  const leg = {};
  for (const s of ['l', 'r'])
    leg[s] = rig.rest.p[s + 'Thigh'].distanceTo(rig.rest.p[s + 'Shin']) + rig.rest.p[s + 'Shin'].distanceTo(rig.rest.p[s + 'Foot']);
  const drop = raw.map((f, i) => {
      let d = 0;
      for (const s of ['l', 'r']) {
        const h = f[s].hip,
          a = out[s][i].ankle,
          x = h.x + hx[i] - a.x,
          z = h.z + hz[i] - a.z,
          max = Math.max(leg[s] * reach, 0),
          dy = Math.sqrt(Math.max(1e-6, max * max - x * x - z * z));
        d = Math.max(d, h.y + hy[i] - a.y - dy);
      }
      return d;
    }),
    // spread over settle seconds on each side, about one step: lowered and raised within a step, the body bounces (7 cm of travel where the capture had 5)
    low = box(most(drop, Math.round(fps * settle)), Math.round(fps * settle)).map((d) => Math.max(d, 0));
  // write the clip back
  const names = ['hips', ...['l', 'r'].flatMap((s) => ['Thigh', 'Shin', 'Foot', 'Toe'].map((k) => s + k))].filter((k) => rig.bone[k]),
    times = new Float32Array(n),
    data = Object.fromEntries(names.map((k) => [k, new Float32Array(n * 4)])),
    hp = new Float32Array(n * 3),
    prev = {},
    flex = { l: [], r: [] },
    was = { l: [], r: [] };
  let missed = 0;
  sample(rig, clip, fps, (i, t) => {
    times[i] = Math.min(t, clip.duration);
    setWorldPos(rig.bone.hips, raw[i].hips.clone().add(V().set(hx[i], hy[i] - low[i], hz[i])));
    rig.bone.hips.position.toArray(hp, i * 3);
    for (const s of ['l', 'r']) {
      const o = out[s][i],
        b = rig.bone;
      was[s].push(rig.dir(s + 'Thigh').angleTo(rig.dir(s + 'Shin')));
      flex[s].push(twoBone(b[s + 'Thigh'], b[s + 'Shin'], b[s + 'Foot'], o.ankle, ax[s]));
      missed = Math.max(missed, worldPos(b[s + 'Foot']).distanceTo(o.ankle));
      setWorldQuat(b[s + 'Foot'], o.q);
      if (o.t) setWorldQuat(b[s + 'Toe'], o.t);
    }
    for (const k of names) {
      const o = rig.bone[k].quaternion.clone();
      if (prev[k] && prev[k].dot(o) < 0) o.set(-o.x, -o.y, -o.z, -o.w);
      prev[k] = o;
      o.toArray(data[k], i * 4);
    }
  });
  const mine = new Set(names.map((k) => rig.bone[k].name + '.quaternion')).add(rig.bone.hips.name + '.position'),
    tracks = clip.tracks.filter((t) => !mine.has(t.name));
  for (const k of names) tracks.push(new THREE.QuaternionKeyframeTrack(rig.bone[k].name + '.quaternion', times, data[k]));
  tracks.push(new THREE.VectorKeyframeTrack(rig.bone.hips.name + '.position', times, hp));
  const c = new THREE.AnimationClip(clip.name + '_planted', clip.duration, tracks),
    snap = (a) => Math.max(...a.slice(1).map((x, i) => Math.abs(x - a[i]))) * (180 / Math.PI) * (fps / 60);
  return {
    clip: c,
    plants,
    dropCm: +(Math.max(...low) * 100).toFixed(1),
    missedCm: +(missed * 100).toFixed(2),
    kneeDegPerFrame: +Math.max(snap(flex.l), snap(flex.r)).toFixed(1),
    kneeDegPerFrameBefore: +Math.max(snap(was.l), snap(was.r)).toFixed(1),
  };
}

// The travel given back to a loop that stays in place: `cycles` turns of it, `stride` meters each, along +Z. Whole number of frames per turn
export function rollOut(rig, clip, stride, { cycles = 3, fps = 60 } = {}) {
  const N = Math.max(8, Math.round(clip.duration * fps)),
    rate = N / clip.duration,
    hips = rig.bone.hips,
    bones = [...new Set(clip.tracks.filter((t) => t.name.endsWith('.quaternion')).map((t) => t.name.slice(0, -11)))]
      .map((n) => rig.root.getObjectByName(n))
      .filter(Boolean),
    turn = [];
  sample(rig, clip, rate, (i) => i < N && turn.push({ q: bones.map((b) => b.quaternion.clone()), h: worldPos(hips) }));
  const total = N * cycles,
    times = Float32Array.from({ length: total + 1 }, (_, i) => i / rate),
    hp = new Float32Array((total + 1) * 3),
    data = bones.map(() => new Float32Array((total + 1) * 4));
  rig.root.updateWorldMatrix(true, true);
  for (let i = 0; i <= total; i++) {
    const f = turn[i % N];
    f.q.forEach((q, k) => q.toArray(data[k], i * 4));
    hips.parent.worldToLocal(f.h.clone().setZ(f.h.z + (stride * i) / N)).toArray(hp, i * 3);
  }
  const tracks = bones.map((b, k) => new THREE.QuaternionKeyframeTrack(b.name + '.quaternion', times, data[k]));
  tracks.push(new THREE.VectorKeyframeTrack(hips.name + '.position', times, hp));
  return { clip: new THREE.AnimationClip(clip.name, total / rate, tracks), frames: N, fps: rate };
}

// Same correction for a walk or run loop that stays in place: rolled out on the ground, planted, and the middle turn kept, so the loop still closes
export function plantLoop(rig, clip, { stride, fps = 60, ...options }) {
  const long = rollOut(rig, clip, stride, { fps }),
    N = long.frames,
    done = plantFeet(rig, long.clip, { ...options, fps: long.fps, contacts: findContacts(rig, long.clip, { fps: long.fps }) }),
    parent = rig.bone.hips.parent;
  rig.restore();
  rig.root.updateWorldMatrix(true, true);
  const tracks = done.clip.tracks.map((t) => {
    const size = t.getValueSize(),
      v = t.values.slice(N * size, (2 * N + 1) * size);
    if (size === 3)
      for (let i = 0; i <= N; i++) {
        const w = parent.localToWorld(new THREE.Vector3().fromArray(v, i * 3));
        w.z -= (stride * (N + i)) / N;
        parent.worldToLocal(w).toArray(v, i * 3);
      }
    v.copyWithin(N * size, 0, size);
    return new t.constructor(
      t.name,
      Float32Array.from({ length: N + 1 }, (_, i) => i / long.fps),
      v,
    );
  });
  return { ...done, clip: new THREE.AnimationClip(clip.name, clip.duration, tracks), plants: undefined };
}

// Slide, height and drag of the feet of a clip. slide: travel of the ball while it is labeled down, in cm for each contact. sink and float: sole against the ground while planted
export function footReport(rig, clip, { contacts, ground = () => 0, fps = 60 } = {}) {
  rig.restore();
  const S = soles(rig),
    C = contacts || findContacts(rig, clip),
    base = S.l.low,
    slides = [],
    sink = [],
    gap = [];
  let through = 0;
  const P = { l: [], r: [] };
  sample(rig, clip, fps, () => {
    for (const s of ['l', 'r']) P[s].push(solePoints(rig, S, s));
  });
  for (const s of ['l', 'r']) {
    let a = null,
      m = 0,
      len = 0;
    P[s].forEach((p, i) => {
      const on = !!C[s].ball[Math.min(C[s].ball.length - 1, Math.round((i / fps) * C.fps))],
        h = Math.min(...['heel', 'ball', 'tip'].map((k) => p[k].y - base - ground(p[k].x, p[k].z)));
      through = Math.min(through, h);
      if (on) {
        a ??= p.ball;
        m = Math.max(m, Math.hypot(p.ball.x - a.x, p.ball.z - a.z));
        len++;
        h < 0 ? sink.push(-h) : gap.push(h);
      }
      if (!on || i === P[s].length - 1) {
        if (a && len > fps * 0.07) slides.push(m * 100);
        a = null;
        m = 0;
        len = 0;
      }
    });
  }
  const mean = (v) => (v.length ? v.reduce((x, y) => x + y, 0) / v.length : 0),
    r = (x) => +x.toFixed(2);
  return {
    contacts: slides.length,
    slideMeanCm: r(mean(slides)),
    slideMaxCm: r(Math.max(0, ...slides)),
    sinkMaxCm: r(Math.max(0, ...sink) * 100),
    floatMeanCm: r(mean(gap) * 100),
    floatMaxCm: r(Math.max(0, ...gap) * 100),
    deepestCm: r(through * 100),
  };
}

// Live feet, after mixer.update(). Walking: a foot that is down keeps its place. Standing: both feet keep their place and step, one at a time, when the body has moved or turned away from them.
// That second half is what makes stops, small shifts and turns in place look like weight instead of a fade.
export class Feet {
  constructor(
    rig,
    {
      ground = () => 0,
      breakAt = 0.22,
      blend = 0.14,
      speedOn = 0.55,
      speedOff = 1,
      height = 0.045,
      reach = 0.99,
      stepAt = 0.06,
      turnAt = 0.3,
      lift = 0.045,
      sway = 0.022,
    } = {},
  ) {
    Object.assign(this, { rig, ground, breakAt, blend, speedOn, speedOff, height, reach, stepAt, turnAt, lift, sway });
    this.enabled = true;
    const S = soles(rig.restore()),
      R = rig.rest.p;
    this.leg = R.lThigh.distanceTo(R.lShin) + R.lShin.distanceTo(R.lFoot);
    this.f = ['l', 'r'].map((s) => ({ s, sole: S[s], axis: kneeAxis(rig, s), at: V(), atQ: Q(), off: V(), offQ: Q() }));
    this.reset();
  }
  // after a teleport, a cut or a seek
  reset() {
    for (const f of this.f)
      Object.assign(f, { on: false, stood: false, hold: false, step: null, age: 9, last: null, out: null, outQ: null, g: null });
    this.drop = 0;
    this.shift = V();
    this.rest = 9;
    this.yaw = undefined;
    this.spin = 0;
  }

  // What carries the feet has moved by d since the last frame (Vector3, world): raft, lift, train. Before update(): places kept in the world would stay behind the deck
  carry(d) {
    for (const f of this.f) for (const p of [f.at, f.last, f.out, f.step?.p]) p?.add(d);
  }

  // contacts(side) -> true, false or undefined: labels of the walk or run at its current phase. standing: true once the character has no speed left to walk with.
  // dt 0 is a pause: the feet stay corrected, nothing advances
  update(dt, { contacts, standing = false } = {}) {
    const { rig } = this,
      B = rig.bone,
      base = rig.root.getWorldPosition(V()),
      plan = [];
    this.rest += dt;
    const face = V().set(0, 0, 1).applyQuaternion(rig.root.getWorldQuaternion(Q())),
      yaw = Math.atan2(face.x, face.z),
      d = this.yaw === undefined ? 0 : THREE.MathUtils.euclideanModulo(yaw - this.yaw + Math.PI, 2 * Math.PI) - Math.PI;
    this.yaw = yaw;
    if (dt > 0) this.spin += (d / dt - this.spin) * (1 - Math.exp(-12 * dt)); // a step lands where the body will be, not where it is
    for (const f of this.f) {
      const foot = B[f.s + 'Foot'],
        q = worldQuat(foot),
        ball = foot.localToWorld(f.sole.ball.clone()),
        h = Math.max(0, ball.y - base.y),
        v = !(dt > 0) ? (f.v ?? 9) : f.last ? Math.hypot(ball.x - f.last.x, ball.z - f.last.z) / dt : 9;
      f.v = v;
      f.last = ball.clone();
      const g = this.ground(ball.x, ball.z),
        free = ball.clone().setY(h + g);
      let goal = free,
        goalQ = q,
        cut = false;
      if (standing) {
        if (!f.stood) {
          f.stood = true;
          if (f.on || !f.out || f.out.y - this.ground(f.out.x, f.out.z) < 0.012) {
            f.at.copy(f.out || free);
            f.atQ.copy(f.outQ || q);
            f.step = null;
          } else this.lift0(f, 0.3);
          f.on = true;
        } // a foot still in the air finishes its step
        const other = this.f.find((o) => o !== f),
          away = Math.hypot(free.x - f.at.x, free.z - f.at.z),
          turn = f.atQ.angleTo(q),
          late = (o) => (o.away || 0) / this.stepAt + (o.turn || 0) / this.turnAt;
        f.away = away;
        f.turn = turn;
        if (
          !f.step &&
          !other.step &&
          this.rest > 0.05 &&
          (away > this.stepAt || turn > this.turnAt) &&
          late(f) + (f.s === (this.spin > 0 ? 'l' : 'r') ? 0.6 : 0) >= late(other)
        )
          this.lift0(f, 0);
        if (f.step) {
          const k = f.step,
            size = Math.hypot(free.x - k.p.x, free.z - k.p.z);
          k.t += dt / k.time;
          const t = Math.min(1, k.t),
            e = smooth((t - 0.06 * (1 - k.from)) / 0.8),
            up = Math.sin(Math.PI * Math.min(1, t * 1.05)) * (this.lift + 0.1 * Math.min(0.5, size)) * (1 - k.from),
            side = V().set(1, 0, 0).applyQuaternion(rig.facing()).applyQuaternion(Q().setFromAxisAngle(UP, 0));
          const ahead = clamp(this.spin * (1 - t) * k.time, -0.9, 0.9),
            aim = free.clone().sub(base).applyAxisAngle(UP, ahead).add(base),
            aimQ = Q().setFromAxisAngle(UP, ahead).multiply(q);
          goal = k.p.clone().lerp(aim, e);
          goal.y = THREE.MathUtils.lerp(k.p.y, free.y, e) + Math.max(0, up);
          const pitch =
            (Math.sin(Math.PI * Math.min(1, t * 1.6)) * 0.5 - Math.sin(Math.PI * clamp((t - 0.55) / 0.45, 0, 1)) * 0.18) *
            Math.min(1, size * 4);
          goalQ = k.q.clone().slerp(aimQ, e).premultiply(Q().setFromAxisAngle(side, pitch));
          f.pitch = pitch;
          if (t >= 1) {
            f.step = null;
            f.at.copy(free);
            f.atQ.copy(q);
            goal = f.at.clone();
            goalQ = f.atQ;
            this.rest = 0;
          }
        } else {
          goal = f.at.clone();
          goalQ = f.atQ;
        }
      } else {
        if (f.stood) {
          f.stood = false;
          f.step = null;
          cut = true;
          f.on = false;
        }
        const label = contacts?.(f.s),
          down = label ?? (f.on ? v < this.speedOff && h < this.height * 1.6 : v < this.speedOn && h < this.height),
          was = f.on;
        if (!f.on && down && !f.hold) {
          f.on = true;
          const p = f.out || free;
          f.at.set(p.x, this.ground(p.x, p.z), p.z);
        } else if (f.on && (!down || Math.hypot(free.x - f.at.x, free.z - f.at.z) > this.breakAt)) {
          f.on = false;
          f.hold = down;
        }
        if (!down) f.hold = false;
        if (f.on && this.enabled) goal = f.at.clone().setY(f.at.y + h);
        cut ||= was !== f.on;
      }
      if (cut && f.out) {
        f.off.subVectors(f.out, goal);
        f.offQ.copy(f.outQ).multiply(goalQ.clone().invert());
        f.age = 0;
      }
      f.age += dt;
      const w = 1 - smooth(f.age / this.blend);
      const out = goal.clone().addScaledVector(f.off, w),
        outQ = w > 0 ? Q().slerp(f.offQ, w).multiply(goalQ) : goalQ.clone(),
        low = this.ground(out.x, out.z);
      if (out.y < low) out.y = low;
      f.out = out;
      f.outQ = outQ.clone();
      plan.push({ f, target: out.clone().sub(f.sole.ball.clone().multiply(foot.getWorldScale(V())).applyQuaternion(outQ)), q: outQ });
    }
    // hips: over the standing foot while the other one steps, and low enough for the longer leg
    const lean = V(),
      step = this.f.find((f) => f.step),
      stay = step && this.f.find((f) => f !== step);
    if (stay)
      lean
        .subVectors(stay.out, worldPos(B.hips))
        .setY(0)
        .setLength(this.sway * Math.sin(Math.PI * Math.min(1, step.step.t)))
        .setY(-0.012 * Math.sin(Math.PI * Math.min(1, step.step.t)));
    this.shift.lerp(lean, 1 - Math.exp(-18 * dt));
    let need = 0;
    for (const p of plan) {
      const hip = worldPos(B[p.f.s + 'Thigh']).add(this.shift),
        dx = Math.hypot(p.target.x - hip.x, p.target.z - hip.z),
        m = this.leg * this.reach;
      need = Math.max(need, hip.y - p.target.y - Math.sqrt(Math.max(1e-4, m * m - dx * dx)));
    }
    this.drop += (Math.min(need, 0.35) - this.drop) * (1 - Math.exp(-(need > this.drop ? 24 : 10) * dt));
    const lower = this.shift.clone();
    lower.y -= this.drop;
    if (lower.lengthSq() > 1e-10) setWorldPos(B.hips, worldPos(B.hips).add(lower));
    for (const p of plan) {
      p.f.flex = twoBone(B[p.f.s + 'Thigh'], B[p.f.s + 'Shin'], B[p.f.s + 'Foot'], p.target, p.f.axis);
      setWorldQuat(B[p.f.s + 'Foot'], p.q);
    }
  }
  lift0(f, from) {
    const p = (f.out || f.last).clone(),
      size = (f.away || 0.2) + 0.25 * (f.turn || 0);
    f.step = {
      p,
      q: (f.outQ || worldQuat(this.rig.bone[f.s + 'Foot'])).clone(),
      t: 0,
      from,
      time: clamp(0.24 + 0.4 * size, 0.26, 0.44) * (1 - 0.5 * from),
    };
  }
}

// How far soles rub the ground, live: call it once per frame. cm in total, and the worst speed of a sole point that touches, m/s
export class Rub {
  constructor(rig, { ground = () => 0, touch = 0.012 } = {}) {
    Object.assign(this, { rig, ground, touch, S: soles(rig.restore()), cm: 0, worst: 0, last: null });
  }
  update(dt) {
    const now = {};
    for (const s of ['l', 'r']) {
      const p = solePoints(this.rig, this.S, s);
      now[s] = p;
      if (!this.last) continue;
      let best = null;
      for (const k in p) {
        const y = p[k].y - this.ground(p[k].x, p[k].z),
          was = this.last[s][k].y - this.ground(this.last[s][k].x, this.last[s][k].z);
        if (y < this.touch && was < this.touch && (!best || y < best.y)) best = { k, y };
      }
      if (best) {
        const d = Math.hypot(p[best.k].x - this.last[s][best.k].x, p[best.k].z - this.last[s][best.k].z);
        this.cm += d * 100;
        if (dt > 0) this.worst = Math.max(this.worst, d / dt);
      }
    }
    this.last = now;
  }
}
