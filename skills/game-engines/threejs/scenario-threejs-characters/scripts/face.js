// face.js: blink, gaze, expression and speech on a face with ARKit shapes, or with the 15 visemes for the speech alone. The sound is the clock.
import * as THREE from 'three';
import { worldPos, worldQuat } from './rig.js';

const { clamp, lerp } = THREE.MathUtils,
  smooth = (a, b, x) => {
    x = clamp((x - a) / (b - a), 0, 1);
    return x * x * (3 - 2 * x);
  };

// The 15 mouth shapes of speech, written with ARKit shapes. Small values: on a full 1 the jaw of most files is a scream
export const VISEMES = {
  sil: {},
  PP: { mouthPressLeft: 0.35, mouthPressRight: 0.35, mouthRollLower: 0.3, mouthRollUpper: 0.25 },
  FF: { jawOpen: 0.06, mouthRollLower: 0.55, mouthUpperUpLeft: 0.2, mouthUpperUpRight: 0.2 },
  TH: { jawOpen: 0.16, tongueOut: 0.25, mouthLowerDownLeft: 0.15, mouthLowerDownRight: 0.15 },
  DD: { jawOpen: 0.12, mouthLowerDownLeft: 0.2, mouthLowerDownRight: 0.2 },
  kk: { jawOpen: 0.18, mouthStretchLeft: 0.12, mouthStretchRight: 0.12 },
  CH: { jawOpen: 0.1, mouthFunnel: 0.45, mouthShrugUpper: 0.15 },
  SS: { jawOpen: 0.05, mouthStretchLeft: 0.25, mouthStretchRight: 0.25, mouthLowerDownLeft: 0.2, mouthLowerDownRight: 0.2 },
  nn: { jawOpen: 0.13, mouthLowerDownLeft: 0.12, mouthLowerDownRight: 0.12 },
  RR: { jawOpen: 0.14, mouthFunnel: 0.25, mouthPucker: 0.12 },
  aa: { jawOpen: 0.48, mouthLowerDownLeft: 0.15, mouthLowerDownRight: 0.15 },
  E: { jawOpen: 0.28, mouthStretchLeft: 0.2, mouthStretchRight: 0.2, mouthSmileLeft: 0.12, mouthSmileRight: 0.12 },
  I: { jawOpen: 0.18, mouthStretchLeft: 0.28, mouthStretchRight: 0.28, mouthSmileLeft: 0.12, mouthSmileRight: 0.12 },
  O: { jawOpen: 0.32, mouthFunnel: 0.5 },
  U: { jawOpen: 0.14, mouthPucker: 0.6, mouthFunnel: 0.2 },
};
const SPELL = [
  ['tion', 'CH nn'],
  ['igh', 'aa I'],
  ['th', 'TH'],
  ['ch', 'CH'],
  ['sh', 'CH'],
  ['ph', 'FF'],
  ['ck', 'kk'],
  ['ng', 'nn kk'],
  ['wh', 'U'],
  ['ee', 'I'],
  ['ea', 'I'],
  ['oo', 'U'],
  ['ou', 'aa U'],
  ['ow', 'O U'],
  ['ai', 'E I'],
  ['ay', 'E I'],
  ['oa', 'O'],
  ['ar', 'aa RR'],
  ['ll', 'nn'],
  ['ss', 'SS'],
  ['tt', 'DD'],
  ['pp', 'PP'],
  ['a', 'aa'],
  ['b', 'PP'],
  ['c', 'kk'],
  ['d', 'DD'],
  ['e', 'E'],
  ['f', 'FF'],
  ['g', 'kk'],
  ['h', ''],
  ['i', 'I'],
  ['j', 'CH'],
  ['k', 'kk'],
  ['l', 'nn'],
  ['m', 'PP'],
  ['n', 'nn'],
  ['o', 'O'],
  ['p', 'PP'],
  ['q', 'kk'],
  ['r', 'RR'],
  ['s', 'SS'],
  ['t', 'DD'],
  ['u', 'U'],
  ['v', 'FF'],
  ['w', 'U'],
  ['x', 'kk SS'],
  ['y', 'I'],
  ['z', 'SS'],
];
const LONG = { aa: 1.7, E: 1.4, I: 1.4, O: 1.7, U: 1.4, PP: 1, FF: 1 };

// words: [{ word, start, end }] from any speech recognizer with word times. English spelling, no dictionary: right on the lips that show (P B M F V O U), approximate inside the mouth
export function visemesFromWords(words, { sounds = {} } = {}) {
  const cues = [];
  words.forEach(({ word, start, end }, k) => {
    let w = word.toLowerCase().replace(/[^a-z]/g, ''),
      list = [];
    if (Object.hasOwn(sounds, w) && sounds[w]) list = sounds[w].split(' ');
    else {
      if (w.length > 2 && w.endsWith('e') && /[aiou][^aeiou]e$/.test(w)) w = w.slice(0, -1);
      if (w === 'i') list = ['aa', 'I'];
      while (w) {
        const [s, v] = SPELL.find(([x]) => w.startsWith(x));
        if (v && list.length < 24) list.push(...v.split(' '));
        w = w.slice(s.length);
      }
    }
    const total = list.reduce((s, v) => s + (LONG[v] || 0.8), 0);
    let t = start;
    for (const v of list) {
      const d = ((LONG[v] || 0.8) / total) * (end - start);
      cues.push({ v, start: t, end: t + d });
      t += d;
    }
    const next = words[k + 1]?.start ?? Infinity;
    if (next - end > 0.12) cues.push({ v: 'sil', start: end, end: Math.min(next, end + 0.5) });
  });
  return cues;
}

// Loudness of a decoded sound at 100 values per second, 1 = loud speech. AudioBuffer in, or { getChannelData, sampleRate }
export function loudness(buffer) {
  const d = buffer.getChannelData(0),
    n = Math.floor(buffer.sampleRate / 100),
    out = new Float32Array(Math.ceil(d.length / n));
  for (let i = 0; i < out.length; i++) {
    let s = 0,
      m = 0;
    for (let j = Math.max(0, i * n - n); j < Math.min(d.length, i * n + n); j++) {
      s += d[j] * d[j];
      m++;
    }
    out[i] = Math.sqrt(s / m);
  }
  const top = [...out].sort((a, b) => a - b)[Math.floor(out.length * 0.95)] || 1;
  return out.map((x) => Math.min(1.2, x / top));
}

export class Face {
  // root: head or whole character that faces +Z, in rest. eyes: { left, right } nodes that turn, whatever their axes, optional. head: the node that carries the eyes, when root is the character. seed: same blinks at every run
  // shapes: one entry per viseme, for a head that names them otherwise: { aa: { MouthOpen: 0.6 }, ... }
  constructor(root, { eyes, head = root, shapes, seed = 7, blinkEvery = [2.2, 5.5] } = {}) {
    this.eyes = eyes;
    this.head = head;
    this.blinkEvery = blinkEvery;
    this.seed = seed;
    this.parts = [];
    this.value = {};
    this.mood = {};
    this.now = {};
    const plain = (n) => n.replace(/^.*\./, '').replace(/_L$/, 'Left').replace(/_R$/, 'Right');
    root.traverse((o) => {
      if (o.morphTargetInfluences)
        for (const n in o.morphTargetDictionary)
          ((this.now[plain(n)] = 0), this.parts.push({ o, i: o.morphTargetDictionary[n], n: plain(n) }));
    }); // head, teeth, tongue and beard all listen
    const own = Object.keys(VISEMES).filter((v) => this.has('viseme_' + v));
    this.shapes =
      shapes || (this.has('jawOpen') || !own.length ? VISEMES : Object.fromEntries(own.map((v) => [v, { ['viseme_' + v]: 1 }])));
    if (!Object.values(this.shapes).some((o) => Object.keys(o).some((n) => this.has(n))))
      console.warn(
        'Face: no jawOpen, no viseme_* on this head: speech will move nothing. Shapes found: ' +
          (Object.keys(this.now).join(', ') || 'none'),
      );
    this.t = 0;
    this.next = 1.2;
    this.blinkAt = -9;
    this.look = new THREE.Vector2();
    this.aim = new THREE.Vector2();
    this.dart = new THREE.Vector2();
    this.dartAt = 0.8;
    this.cues = null;
    root.updateWorldMatrix(true, true);
    const q = worldQuat(root),
      seen = (o) => worldQuat(o).invert().multiply(q); // the axes of the face, in the space of o
    this.front = seen(head);
    if (eyes)
      this.sockets = [eyes.left, eyes.right].map((e) => ({
        e,
        rest: (e.userData.rest ??= e.quaternion.clone()),
        place: (e.userData.place ??= e.position.clone()),
        axes: seen(e.parent),
        // what an eye gives way when the lid shuts on it: 1 mm between eyes that are 63 mm apart, in the units of its parent
        back: this.has('eyeBlinkLeft')
          ? (worldPos(eyes.left).distanceTo(worldPos(eyes.right)) * 0.016) / e.parent.getWorldScale(new THREE.Vector3()).x
          : 0,
      }));
  }
  random() {
    this.seed = (this.seed * 16807) % 2147483647;
    return this.seed / 2147483647;
  }
  has(name) {
    return name in this.now;
  }
  say(cues, loud) {
    this.cues = cues;
    this.loud = loud;
  }
  // gaze: world point. The eyes jump there in 50 ms, they never glide. Beyond 20 degrees to the side and 11 up the head must do the rest (LookAt in hands.js): further, the cornea comes through the lid
  gaze(point) {
    this.head.updateWorldMatrix(true, true);
    const c = worldPos(this.eyes.left).add(worldPos(this.eyes.right)).multiplyScalar(0.5),
      p = point.clone().sub(c).applyQuaternion(worldQuat(this.head).multiply(this.front).invert());
    const was = this.aim.clone();
    this.aim.set(clamp(Math.atan2(p.x, p.z), -0.35, 0.35), clamp(Math.atan2(p.y, Math.hypot(p.x, p.z)), -0.35, 0.2));
    if (was.distanceTo(this.aim) > 0.3) this.blinkAt = this.t;
  } // a wide jump of the eyes comes with a blink
  // audioTime: seconds of the sound being heard (audio.currentTime, or context time minus start time). Leave it out when nobody speaks
  update(dt, audioTime) {
    this.t += dt;
    const v = {},
      add = (o, k = 1) => {
        for (const n in o) v[n] = (v[n] || 0) + o[n] * k;
      };
    if (this.t >= this.next) {
      this.blinkAt = this.t;
      this.next = this.t + lerp(...this.blinkEvery, this.random()) * (this.random() < 0.12 ? 0.12 : 1);
    } // one blink in eight is double
    const b = this.t - this.blinkAt,
      lid = b < 0.07 ? smooth(0, 0.07, b) : 1 - smooth(0.1, 0.26, b); // shuts in 70 ms, opens in 160
    if (this.t >= this.dartAt) {
      this.dart.set((this.random() - 0.5) * 0.05, (this.random() - 0.5) * 0.03);
      this.dartAt = this.t + 0.5 + this.random() * 1.6;
    }
    this.look.lerp(this.aim.clone().add(this.dart), 1 - Math.exp(-dt / 0.016));
    // A shut lid is flat and a cornea is not. So the eye comes halfway back to the front and gives way a little, as a real one does.
    // Without this, a look to the side or up pushed the iris 2 to 4 mm through the lid in the middle of a blink
    const shut = Math.min(1, lid * 2),
      x = this.look.x * (1 - shut / 2),
      y = this.look.y * (1 - shut / 2);
    const turn = new THREE.Quaternion().setFromEuler(new THREE.Euler(-y, x, 0, 'YXZ'));
    for (const { e, rest, place, axes, back } of this.sockets || []) {
      e.quaternion.copy(axes).multiply(turn).multiply(axes.clone().invert()).multiply(rest); // turned about the axes of the face, not those of the bone
      if (back) e.position.set(0, 0, -back * shut).applyQuaternion(axes).add(place);
    }
    const h = clamp(x / 0.5, -1, 1),
      down = clamp(-y / 0.4, 0, 1),
      up = clamp(y / 0.4, 0, 1) * (1 - shut); // this shape lifts the lid: it would undo the blink
    add({
      eyeLookInRight: Math.max(0, h),
      eyeLookOutLeft: Math.max(0, h),
      eyeLookInLeft: Math.max(0, -h),
      eyeLookOutRight: Math.max(0, -h),
      eyeLookDownLeft: down,
      eyeLookDownRight: down,
      eyeLookUpLeft: up,
      eyeLookUpRight: up,
    }); // lids follow the eyeball
    for (const k in { ...this.value, ...this.mood }) this.value[k] = lerp(this.value[k] || 0, this.mood[k] ?? 0, 1 - Math.exp(-7 * dt)); // a shape taken out of the mood goes back to 0
    add(this.value);
    this.mouth = 0;
    if (this.cues && audioTime !== undefined) {
      const w = {};
      let sum = 0;
      for (const c of this.cues) {
        if (audioTime < c.start - 0.09 || audioTime > c.end + 0.09) continue;
        const k = Math.min(smooth(c.start - 0.08, c.start + 0.015, audioTime), 1 - smooth(c.end - 0.03, c.end + 0.07, audioTime));
        if (k > 0) {
          w[c.v] = Math.max(w[c.v] || 0, k);
        }
      }
      for (const k in w) sum += w[k]; // the mouth is ready 60 ms before the sound
      const shut = Math.max(w.PP || 0, (w.FF || 0) * 0.8),
        loud = this.loud ? this.loud[clamp(Math.round(audioTime * 100), 0, this.loud.length - 1)] : 0.8;
      const s = {};
      const open = (1 - shut) * (0.55 + 0.55 * loud),
        whole = this.shapes !== VISEMES; // shapes that open the mouth and form the sound at once: loudness scales all of it
      for (const k in w)
        for (const n in this.shapes[k])
          s[n] =
            (s[n] || 0) +
            ((this.shapes[k][n] * w[k]) / Math.max(1, sum - shut * 0.5)) *
              (k === 'PP' ? Math.max(1, sum - shut * 0.5) : whole && k !== 'FF' ? open : 1);
      if (s.jawOpen && !whole) s.jawOpen *= open;
      add(s);
      this.mouth = whole ? Math.max(0, ...Object.values(s)) : s.jawOpen || 0;
    }
    v.eyeBlinkLeft = Math.max(v.eyeBlinkLeft || 0, lid * (1 - down * 0.25));
    v.eyeBlinkRight = Math.max(v.eyeBlinkRight || 0, lid * (1 - down * 0.25));
    v.eyeWideLeft = (v.eyeWideLeft || 0) * (1 - lid);
    v.eyeWideRight = (v.eyeWideRight || 0) * (1 - lid);
    const k = 1 - Math.exp(-dt / 0.022);
    for (const n in this.now) {
      const g = clamp(v[n] || 0, 0, 1);
      this.now[n] += (g - this.now[n]) * (/^eye(Blink|LookUp)/.test(n) ? 1 : k);
    }
    for (const p of this.parts) p.o.morphTargetInfluences[p.i] = this.now[p.n];
  }
  // For a film: play the face once from the first frame, keep save() for every frame, and load() draws any of them on its own
  save() {
    return {
      shapes: this.parts.map((p) => p.o.morphTargetInfluences[p.i]),
      eyes: (this.sockets || []).map(({ e }) => [e.quaternion.clone(), e.position.clone()]),
    };
  }
  load({ shapes, eyes }) {
    this.parts.forEach((p, i) => (p.o.morphTargetInfluences[p.i] = shapes[i]));
    (this.sockets || []).forEach(({ e }, i) => (e.quaternion.copy(eyes[i][0]), e.position.copy(eyes[i][1])));
  }
}
