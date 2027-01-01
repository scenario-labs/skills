// Trees in four levels: real needles or leaves, bent cards baked from them, a light tree, then a lit picture. Every level keeps its trunk.
import { T, S, U, nz, wind } from './air.js';
import { rng, noise, step, clamp, lerp } from './noise.js';
import { throughLight, ign, bakeTiles, atlas, Builder, tube, send, watch } from './leaf.js';
import { weathered } from './rock.js';
const {
  Fn,
  float,
  int,
  vec2,
  vec3,
  vec4,
  attribute,
  texture,
  uv,
  varying,
  positionWorld,
  cameraPosition,
  cameraViewMatrix,
  smoothstep,
  mix,
  uniform,
} = S;
const UP = new T.Vector3(0, 1, 0),
  V = (x, y, z) => new T.Vector3(x, y, z),
  TAU = Math.PI * 2,
  CUT = 0.42,
  FOLD = { side: 0.3, sag: 0.22 };

export const LARCH = {
  name: 'larch',
  height: [14, 20],
  crown: 0.1,
  branches: 116,
  spread: 0.2,
  needle: [0.017, 0.0019],
  tuft: 12,
  gap: 0.0115,
  twigs: 42,
  colors: [
    [0.6, 0.27, 0.022],
    [0.76, 0.4, 0.035],
    [0.52, 0.31, 0.035],
  ],
  wood: [0.2, 0.15, 0.11],
  through: [1.25, 1.1, 0.62],
  rise: (t) => lerp(-0.3, 0.75, t ** 1.4),
  profile: (t) => (1 - t) ** 0.82 * (0.72 + 0.28 * step(0, 0.16, t)),
};
export const PINE = {
  name: 'pine',
  height: [11, 17],
  crown: 0.07,
  branches: 104,
  spread: 0.235,
  needle: [0.026, 0.0019],
  tuft: 18,
  gap: 0.02,
  twigs: 28,
  colors: [
    [0.052, 0.078, 0.022],
    [0.072, 0.1, 0.028],
    [0.09, 0.1, 0.026],
  ],
  wood: [0.17, 0.13, 0.1],
  through: [0.85, 1.05, 0.45],
  rise: (t) => lerp(0.05, 0.95, t ** 1.2),
  profile: (t) => (1 - t) ** 0.6 * (0.66 + 0.34 * step(0, 0.25, t)),
};

// what makes a forest edge: open old larches, dark narrow spruces, a few dead ones. Far banks need silhouettes that differ, more than detail
export const OPEN = {
  ...LARCH,
  name: 'openLarch',
  height: [15, 21],
  crown: 0.2,
  branches: 62,
  spread: 0.27,
  rise: (t) => lerp(-0.42, 0.7, t ** 1.5),
  profile: (t) => (1 - t) ** 0.72 * (0.42 + 0.58 * Math.abs(Math.sin(t * 15 + 0.6))),
};
export const SPRUCE = {
  ...PINE,
  name: 'spruce',
  height: [15, 22],
  crown: 0.05,
  branches: 112,
  spread: 0.155,
  colors: [
    [0.03, 0.05, 0.02],
    [0.042, 0.064, 0.022],
    [0.055, 0.07, 0.024],
  ],
  rise: (t) => lerp(-0.45, 0.6, t ** 1.3),
  profile: (t) => (1 - t) ** 0.85 * (0.7 + 0.3 * Math.abs(Math.sin(t * 23))),
};
export const SNAG = {
  ...LARCH,
  name: 'snag',
  height: [9, 15],
  crown: 0.22,
  branches: 34,
  spread: 0.15,
  tuft: 1,
  twigs: 22,
  colors: [
    [0.2, 0.17, 0.14],
    [0.26, 0.23, 0.2],
    [0.16, 0.13, 0.1],
  ],
  wood: [0.26, 0.23, 0.2],
  through: [0.2, 0.2, 0.2],
  profile: (t) => (1 - t) ** 0.4 * (0.25 + 0.75 * Math.abs(Math.sin(t * 31))),
};

// A tree with a crown and no leader: the trunk forks into limbs, limbs fork again, and leaves lie in flat sprays along them.
// limbs: [how many leave the trunk, how many leave each of them]. fork: where the first one leaves, share of the height. leaf: length and width on a branch of one meter
export const BEECH = {
  name: 'beech',
  height: [15, 21],
  crown: 0.14,
  branches: 480,
  spread: 0.37,
  limbs: [10, 5],
  fork: 0.19,
  leaf: [0.052, 0.037],
  gap: 0.024,
  twigs: 15,
  colors: [
    [0.075, 0.15, 0.018],
    [0.1, 0.19, 0.024],
    [0.06, 0.125, 0.02],
  ],
  wood: [0.2, 0.195, 0.18],
  bark: [0.62, 0.62, 0.6], // what the bark texture is multiplied by, smooth and gray
  relief: 0.35,
  through: [1.7, 1.75, 0.5],
};
export const COPPER = {
  ...BEECH,
  name: 'copper beech',
  colors: [
    [0.42, 0.16, 0.022],
    [0.5, 0.25, 0.03],
    [0.33, 0.1, 0.018],
  ],
  through: [1.35, 1.1, 0.5],
};

// one branch, one meter long, lying along +x. The card is a picture of this geometry, seen from above
function branch(sp, seed) {
  const r = rng(seed * 71 + 3),
    B = new Builder({ position: 3, normal: 3, color: 3 }),
    wood = (a, b, w0, w1) => {
      const pts = [
        a,
        a
          .clone()
          .lerp(b, 0.5)
          .add(V(0, 0.004, 0)),
        b,
      ];
      tube({ vert: (o) => B.vert({ position: o.position, normal: o.normal, color: sp.wood }), quad: B.quad.bind(B) }, pts, (t) => lerp(w0, w1, t), 4);
    };
  // alternate leaves in one plane, each folded along its rib, turned to the light and a little down at the tip
  const leaves = (p, dir, k) => {
    const flat = V(dir.x, 0, dir.z).normalize(),
      side = V(-flat.z, 0, flat.x);
    for (const s of [-1, 1]) {
      const c = sp.colors[Math.min(2, (r() * 3) | 0)],
        t = 0.75 + 0.5 * r(),
        col = c.map((q) => q * t),
        a = 0.75 + 0.45 * r(),
        e = flat
          .clone()
          .multiplyScalar(Math.cos(a))
          .addScaledVector(side, s * Math.sin(a))
          .add(V(0, -0.12 - 0.35 * r(), 0))
          .normalize(),
        w = V(-e.z, (r() - 0.5) * 0.9, e.x).normalize(),
        n = w.clone().cross(e).normalize();
      if (n.y < 0) n.negate();
      const l = sp.leaf[0] * k * (0.65 + 0.5 * r()),
        h = sp.leaf[1] * 0.5 * k * (0.75 + 0.35 * r()),
        o = p.clone().addScaledVector(e, 0.005),
        v = (x, y, d) =>
          B.vert({
            position: o
              .clone()
              .addScaledVector(e, x * l)
              .addScaledVector(w, y * h)
              .addScaledVector(n, d * h),
            normal: n
              .clone()
              .addScaledVector(w, -y * 0.35)
              .add(V(0, 0.35, 0))
              .normalize(),
            color: col,
          }),
        [q0, q1, q2, q3, q4, q5] = [v(0, 0, 0), v(0.3, 0.85, 0.3), v(0.68, 0.72, 0.25), v(1, 0, -0.25), v(0.68, -0.72, 0.25), v(0.3, -0.85, 0.3)];
      B.tri(q0, q1, q2);
      B.tri(q0, q2, q3);
      B.tri(q0, q3, q4);
      B.tri(q0, q4, q5);
    }
  };
  const needles = (p, dir, k) => {
    if (sp.leaf) return leaves(p, dir, k);
    const n = Math.round(sp.tuft * (0.7 + 0.6 * r())),
      c = sp.colors[Math.min(2, (r() * 3) | 0)],
      tint = 0.72 + 0.5 * r();
    for (let i = 0; i < n; i++) {
      const a = r() * TAU,
        e = V(Math.cos(a), r() * 1.1 - 0.25, Math.sin(a))
          .normalize()
          .lerp(dir, 0.35)
          .normalize(),
        l = sp.needle[0] * (0.7 + 0.5 * r()) * k,
        s = e
          .clone()
          .cross(V(r() - 0.5, r() - 0.5, r() - 0.5))
          .normalize()
          .multiplyScalar(sp.needle[1] * 0.5),
        col = c.map((q) => q * tint * (0.85 + 0.3 * r())),
        nn = e
          .clone()
          .multiplyScalar(0.55)
          .add(V(0, 0.75, 0))
          .normalize(),
        v = (q) => B.vert({ position: q, normal: nn, color: col });
      B.tri(v(p.clone().sub(s)), v(p.clone().add(s)), v(p.clone().addScaledVector(e, l)));
    }
  };
  if (sp.leaf) {
    // a spray: a crooked axis, side twigs of very unequal length, some missing. A regular outline makes each branch look like one giant leaf
    const line = (from, a, l, n, droop) => {
        const P = [from.clone()];
        let q = a;
        for (let i = 0; i < n; i++) {
          q += (r() - 0.5) * 0.5 - a * 0.12;
          P.push(
            P.at(-1)
              .clone()
              .add(V((Math.cos(q) * l) / n, (-droop * l * (i + 0.5)) / n, (Math.sin(q) * l) / n)),
          );
        }
        return { P, a: q };
      },
      twig = (from, a, l, w, deep) => {
        const n = Math.max(2, Math.round(l / 0.07)),
          t = line(from, a, l, n, 0.12 + 0.3 * r());
        for (let i = 0; i < n; i++) wood(t.P[i], t.P[i + 1], w * (1 - (0.8 * i) / n), w * (1 - (0.8 * (i + 1)) / n));
        const m = Math.max(2, Math.round(l / sp.gap));
        for (let i = 1; i <= m; i++) {
          const x = (i / m) * n * 0.999,
            j = x | 0;
          if (i / m < 0.25 && deep) continue;
          leaves(t.P[j].clone().lerp(t.P[j + 1], x - j), t.P[j + 1].clone().sub(t.P[j]).normalize(), 0.8 + 0.35 * r());
        }
        if (deep)
          for (let i = 1; i <= n; i++)
            if (r() < 0.86)
              twig(
                t.P[i],
                a * (i === n ? 0.6 : 1) + (i % 2 ? 1 : -1) * (0.55 + 0.4 * r()),
                l * (0.3 + 0.25 * r()) * (1 - (0.35 * i) / n),
                w * 0.55,
                false,
              );
      },
      main = line(V(0, 0, 0), 0, 0.8, 10, 0.02);
    for (let i = 0; i < 10; i++) wood(main.P[i], main.P[i + 1], 0.0075 * (1 - i / 11), 0.0075 * (1 - (i + 1) / 11));
    for (let i = 1; i <= sp.twigs; i++) {
      if (r() < 0.12) continue;
      const x = 1 + (8.9 * (i - 0.6 * r())) / sp.twigs,
        j = x | 0,
        s = i % 2 ? 1 : -1;
      twig(
        main.P[j].clone().lerp(main.P[Math.min(10, j + 1)], x - j),
        s * (0.55 + 0.4 * r()),
        (0.1 + 0.27 * r() ** 0.8) * (1.1 - 0.05 * x),
        0.0034,
        true,
      );
    }
    twig(main.P[10], main.a * 0.4, 0.16, 0.002, true);
    return B.geometry();
  }
  const axis = (x) => V(x, 0, 0.035 * Math.sin(x * 5 + seed) * x);
  for (let i = 0; i < 6; i++) wood(axis(i / 6), axis((i + 1) / 6), 0.0075 * (1 - i / 6.6), 0.0075 * (1 - (i + 1) / 6.6));
  for (let x = 0.16; x < 1; x += sp.gap * 0.8) needles(axis(x).add(V(0, 0.006, 0)), V(1, 0.1, 0), 1);
  for (let i = 0; i < sp.twigs; i++) {
    const x = 0.09 + (0.86 * (i + 0.5 * r())) / sp.twigs,
      side = i % 2 ? 1 : -1,
      l = (0.1 + 0.26 * Math.sin(Math.PI * Math.min(1, x * 1.05 + 0.06)) ** 0.8) * (0.65 + 0.5 * r()),
      a = side * (0.75 + 0.35 * r()),
      p0 = axis(x),
      end = p0.clone().add(V(Math.cos(a) * l, -0.03 - l * (0.12 + 0.3 * r()), Math.sin(a) * l));
    wood(p0, end, 0.0026, 0.001);
    const dir = end.clone().sub(p0).normalize(),
      n = Math.max(2, Math.round(l / sp.gap));
    for (let k = 1; k <= n; k++) {
      const t = k / n;
      needles(
        p0
          .clone()
          .lerp(end, t)
          .add(V((r() - 0.5) * 0.008, 0.002, (r() - 0.5) * 0.008)),
        dir,
        1,
      );
    }
    if (l > 0.1)
      for (let q = 0; q < 3; q++) {
        const t = 0.2 + 0.22 * q + 0.1 * r(),
          b0 = p0.clone().lerp(end, t),
          b = a + (r() < 0.5 ? 1 : -1) * (0.6 + 0.3 * r()),
          e2 = b0.clone().add(V(Math.cos(b) * l * 0.42, -0.03 - 0.04 * r(), Math.sin(b) * l * 0.42));
        wood(b0, e2, 0.002, 0.001);
        const m = Math.max(2, Math.round((l * 0.42) / sp.gap));
        for (let k = 1; k <= m; k++) needles(b0.clone().lerp(e2, k / m), dir, 0.9);
      }
  }
  return B.geometry();
}
// the same bend for the needles and for the card, so changing level moves nothing
const bend = (x, z, len) => -FOLD.sag * x * x * len - FOLD.side * z * z * len * 1.6 - Math.abs(z) * len * 0.1;

// Limbs aim at points spread over an egg-shaped crown. The trunk forks, each limb forks, and every end carries leafy branches: nothing starts in the air
function crown(k, r) {
  const { sp, H, trunk, rad } = k,
    R = H * sp.spread,
    [n, m] = sp.limbs,
    mid = H * (sp.crown + 1) * 0.53,
    tall = (H * (1 - sp.crown)) / 2,
    shell = (i, n, f) => {
      const y = 0.97 - (1.72 * (i + 0.5)) / n,
        a = i * 2.399 + (r() - 0.5) * 0.7,
        q = Math.sqrt(1 - Math.min(1, y * y)) * (y < 0 ? 1.08 : 0.94) * f;
      return V(Math.cos(a) * q * R, mid + y * tall * f, Math.sin(a) * q * R);
    },
    limb = (from, to, w, f, up) => {
      const b = from
          .clone()
          .lerp(to, 0.45)
          .add(V(0, up * from.distanceTo(to), 0)),
        pts = Array.from({ length: 7 }, (_, i) => {
          const t = i / 6,
            p = from
              .clone()
              .multiplyScalar((1 - t) ** 2)
              .addScaledVector(b, 2 * t * (1 - t))
              .addScaledVector(to, t * t);
          return p.add(
            V(noise(t * 4, seedOf(from)), noise(t * 4 + 9, seedOf(to)), noise(seedOf(to), t * 4)).multiplyScalar(
              0.07 * from.distanceTo(to) * Math.sin(t * Math.PI),
            ),
          );
        });
      const o = {
        pts,
        w,
        f,
        at: (t) => {
          const x = clamp(t) * 6,
            i = Math.min(5, x | 0);
          return pts[i].clone().lerp(pts[i + 1], x - i);
        },
        dir: (t) => {
          const i = Math.min(5, (clamp(t) * 6) | 0);
          return pts[i + 1].clone().sub(pts[i]).normalize();
        },
      };
      k.limbs.push(o);
      return o;
    },
    seedOf = (p) => p.x * 0.31 + p.z * 0.17 + 5;
  k.limbs = [];
  k.heart = V(0, mid - tall * 0.25, 0);
  const ends = [];
  for (let i = 0; i < n; i++) {
    const far = shell(i, n, 0.62),
      t = clamp(lerp(sp.fork, 0.72, 1 - (i + 0.5) / n) + 0.04 * (r() - 0.5), sp.fork, 0.76),
      a = limb(trunk(t), far, rad(t) * 0.62, 0.45, 0.12);
    ends.push(a);
    for (let j = 0; j < m; j++) {
      const s = 0.3 + (0.62 * (j + r() * 0.6)) / m,
        from = a.at(s),
        away = far
          .clone()
          .sub(k.heart)
          .normalize()
          .multiplyScalar(0.55)
          .add(V(r() - 0.5, r() * 0.7 - 0.2, r() - 0.5).multiplyScalar(1.5))
          .normalize(),
        to = from.clone().addScaledVector(away, R * (0.42 + 0.28 * r()));
      ends.push(limb(from, to, a.w * (1 - 0.62 * s) * 0.6, 0.3, 0.06));
    }
  }
  const L = [];
  for (let i = 0; i < sp.branches; i++) {
    const a = ends[i % ends.length],
      s = 0.36 + 0.64 * ((Math.floor(i / ends.length) + r()) / Math.ceil(sp.branches / ends.length)) ** 0.8,
      o = i % 17 === 0 ? trunk(0.72 + 0.27 * r()) : a.at(s),
      out = o.clone().sub(k.heart).normalize().addScaledVector(a.dir(s), 0.8),
      yaw = Math.atan2(out.z, out.x) + (r() - 0.5) * 2.6 * (1.25 - s),
      rise = clamp(0.4 * out.y + 0.08 + (r() - 0.5) * 0.7, -0.5, 1.1),
      len = R * (0.22 + 0.19 * r());
    L.push({ o, t: o.y / H, len, yaw, rise, roll: (r() - 0.5) * 0.7, v: (r() * 4) | 0, h: r() });
  }
  k.day = (p) => clamp(0.12 + 0.95 * Math.hypot((p.x - k.heart.x) / R, (p.y - k.heart.y) / (tall * 1.2), (p.z - k.heart.z) / R) ** 1.7);
  k.L = L;
}
function skeleton(sp, seed) {
  // where each branch leaves the trunk, how long, which way
  const r = rng(seed * 13 + 1),
    H = lerp(...sp.height, r()),
    lean = V((r() - 0.5) * 0.05 * H, 0, (r() - 0.5) * 0.05 * H),
    R0 = H * 0.0135 + 0.06,
    trunk = (t) => V(lean.x * t * t + 0.05 * noise(t * 5, seed) * H * 0.06, H * t, lean.z * t * t + 0.05 * noise(seed, t * 5) * H * 0.06),
    rad = (t, a = 0) => R0 * (1 - 0.93 * t) * (1 + 0.55 * Math.max(0, 1 - t * 16) ** 2 * (1 + 0.4 * Math.sin(a * 5 + seed))),
    L = [];
  if (sp.limbs) {
    const k = { sp, seed, H, trunk, rad };
    crown(k, r);
    return k;
  }
  for (let i = 0; i < sp.branches; i++) {
    const t = sp.crown + (1 - sp.crown) * ((i + r() * 0.7) / sp.branches) ** 0.92,
      len = H * sp.spread * sp.profile((t - sp.crown) / (1 - sp.crown)) * (0.56 + 0.62 * r()) + 0.22;
    if (t > 0.985) continue;
    L.push({ t, len, yaw: i * 2.399 + (r() - 0.5) * 0.9, rise: sp.rise(t) + (r() - 0.5) * 0.28, roll: (r() - 0.5) * 0.5, v: (r() * 4) | 0, h: r() });
  }
  return { sp, seed, H, trunk, rad, L };
}
const frame = (k, b) => {
  const o = b.o ?? k.trunk(b.t),
    d = V(Math.cos(b.yaw) * Math.cos(b.rise), Math.sin(b.rise), Math.sin(b.yaw) * Math.cos(b.rise)),
    s = V(-Math.sin(b.yaw), 0, Math.cos(b.yaw)),
    n = s.clone().cross(d).normalize().multiplyScalar(-1);
  if (n.y < 0) n.multiplyScalar(-1);
  const q = new T.Quaternion().setFromAxisAngle(d, b.roll);
  s.applyQuaternion(q);
  n.applyQuaternion(q);
  return { o, d, s, n };
};
// a few trees of a wild bank lean. The first four shapes, those of the walk, stand straight
const tilt = (id, shape) => {
  const k = id.y.mul(37).fract().sub(0.5).mul(2),
    a = k.pow(5).mul(0.2).mul(S.step(3.5, shape));
  return vec3(S.cos(id.x).mul(a), 0, S.sin(id.x).mul(a));
};
const SPEC = { position: 3, normal: 3, uv: 2, bt: 4, bn: 4, info: 4 }; // the middle of the branch rides in the fourth components: WebGPU binds 8 vertex buffers, not one more
const MID = () => vec3(attribute('bt').w, attribute('bn').w, attribute('info').w); // info: sway, daylight in the crown, random

function cards(k, { along = 5, every = 1, wide = 1, keel = true } = {}) {
  // a branch is a bent strip with a spine, plus a keel so that it has a side view
  const B = new Builder(SPEC),
    H = k.H;
  k.L.forEach((b, i) => {
    if (i % every) return;
    const f = frame(k, b),
      len = b.len * (every > 1 ? 1.12 : 1),
      W = len * 0.5 * wide,
      u0 = (b.v % 2) * 0.5,
      v0 = Math.floor(b.v / 2) * 0.5,
      mid = f.o.clone().addScaledVector(f.d, len * 0.5),
      reach = Math.max(0.4, H * k.sp.spread * 0.9);
    const put = (x, z, y = 0, flat = z) => {
      const p = f.o
          .clone()
          .addScaledVector(f.d, x * len)
          .addScaledVector(f.s, z * W * 2)
          .addScaledVector(f.n, y)
          .add(V(0, bend(x, z * wide, len), 0)),
        out = k.heart ? p.clone().sub(k.heart) : V(p.x - f.o.x, 0, p.z - f.o.z),
        day = k.day?.(p) ?? clamp(0.16 + (0.7 * out.length()) / reach + 0.34 * b.t ** 1.5);
      return B.vert({
        position: p,
        normal: out
          .normalize()
          .multiplyScalar(0.8)
          .add(V(0, 0.45 + 0.5 * b.t, 0))
          .normalize(),
        uv: [u0 + (0.012 + 0.976 * x) * 0.5, v0 + (0.5 - flat) * 0.5],
        bt: [f.d.x, f.d.y, f.d.z, mid.x],
        bn: [f.n.x, f.n.y, f.n.z, mid.y],
        info: [clamp(b.t * 0.5 + x * 0.55), day, b.h, mid.z],
      });
    };
    let a = null;
    for (let j = 0; j <= along; j++) {
      const x = j / along,
        q = [put(x, -0.5), put(x, 0), put(x, 0.5)];
      if (a) {
        B.quad(a[0], q[0], q[1], a[1]);
        B.quad(a[1], q[1], q[2], a[2]);
      }
      a = q;
    }
    if (keel) {
      a = null;
      const n = Math.max(1, along >> 1);
      for (let j = 0; j <= n; j++) {
        const x = 0.08 + (0.92 * j) / n,
          h = W * 0.52,
          q = [put(x, 0, -h * 1.15, -0.5 * 0.8), put(x, 0, h * 0.75, 0.5 * 0.8)];
        if (a) B.quad(a[0], q[0], q[1], a[1]);
        a = q;
      }
    }
  });
  return B.geometry(T.InstancedBufferGeometry);
}
function trunk(k, sides, segs, stubs) {
  const B = new Builder({ position: 3, normal: 3, uv: 2, info: 3 }),
    r = rng(k.seed + 90),
    pts = [];
  for (let i = 0; i <= segs; i++) pts.push(k.trunk((i / segs) ** 1.15 * 0.985).add(V(0, i ? 0 : -0.5, 0)));
  tube({ vert: (o) => B.vert(o), quad: B.quad.bind(B) }, pts, k.rad, sides, (f) => ({ info: [f * f * 0.5, 0.55 + 0.45 * f, 0.5] }));
  for (const l of k.limbs ?? [])
    if (stubs || l.f > 0.4)
      tube(
        { vert: (o) => B.vert(o), quad: B.quad.bind(B) },
        l.pts,
        (f) => Math.max(0.006, l.w * (1 - 0.93 * f) * (1 + 0.5 * (1 - Math.min(1, f * 7)) ** 2)),
        Math.max(4, sides >> (l.f > 0.4 ? 0 : 1)),
        (f) => ({ info: [l.f * f * 0.6, 0.5 + 0.3 * f, 0.5] }),
      );
  for (let i = 0; i < (k.limbs ? 0 : stubs); i++) {
    const t = 0.05 + 0.5 * r(),
      a = r() * TAU,
      l = (0.25 + 0.9 * r()) * (1 - t),
      o = k.trunk(t),
      e = V(Math.cos(a) * l, -0.12 * l + 0.1 * r(), Math.sin(a) * l);
    tube(
      { vert: (q) => B.vert(q), quad: B.quad.bind(B) },
      [
        o,
        o
          .clone()
          .addScaledVector(e, 0.5)
          .add(V(0, 0.03, 0)),
        o.clone().add(e),
      ],
      (f) => 0.017 * (1 - 0.75 * f),
      4,
      () => ({ info: [0.1, 0.6, 0.5] }),
    );
  } // dead twigs under the crown
  for (const b of k.L)
    if (stubs) {
      const f = frame(k, b);
      tube(
        { vert: (q) => B.vert(q), quad: B.quad.bind(B) },
        [0, 0.4, 0.8].map((x) =>
          f.o
            .clone()
            .addScaledVector(f.d, x * b.len)
            .add(V(0, bend(x, 0, b.len), 0)),
        ),
        (q) => b.len * 0.0075 * (1.35 - q) + 0.003,
        4,
        () => ({ info: [clamp(b.t * 0.5), 0.6, 0.5] }),
      );
    }
  return B.geometry(T.InstancedBufferGeometry);
}

export class Forest {
  // spots: [{ x, z, y, s, yaw, v }]. v picks a tree shape. levels: distances in meters where the next level starts
  constructor(
    renderer,
    land,
    {
      spots,
      shapes = [
        [LARCH, 1],
        [LARCH, 2],
        [LARCH, 3],
        [PINE, 4],
      ],
      lens = 4.5,
      levels = [14, 48, 120],
      max = 1500,
      bark = null,
    } = {},
  ) {
    Object.assign(this, { r: renderer, land, spots, lens, levels, max, bark });
    this.v = new T.Vector3();
    this.group = new T.Group();
    this.group.name = 'forest';
    this.k = shapes.map(([sp, s]) => skeleton(sp, s));
  }
  async build() {
    const { r, k } = this,
      species = [...new Set(k.map((q) => q.sp))],
      unlit = (f) => {
        const m = new T.NodeMaterial();
        m.side = T.DoubleSide;
        m.fragmentNode = f;
        return m;
      },
      src = new Map(),
      art = new Map();
    for (const sp of species) {
      const G = [1, 2, 3, 4].map((s) => branch(sp, s));
      src.set(sp, G);
      const cam = new T.OrthographicCamera(-0.012, 1.012, 0.5, -0.5, 0, 4);
      cam.position.set(0, 2, 0);
      cam.up.set(0, 0, -1);
      cam.lookAt(0, 0, 0);
      cam.updateMatrixWorld(); // seen from above, x runs right and -z runs up: v falls as z grows
      const shot = async (node) =>
        bakeTiles(
          r,
          G.map((g) => ({ object: new T.Mesh(g, unlit(node)), camera: cam })),
          1024,
          1024,
        );
      const c = await shot(vec4(attribute('color').sqrt(), 1)),
        n = await shot(vec4(S.normalLocal.normalize().mul(0.5).add(0.5), 1));
      art.set(sp, { c: atlas(c, 1024, 1024, 2, { coverage: CUT }), n: atlas(n, 1024, 1024, 2, { fill: [128, 230, 128] }) });
    }
    this.art = art;
    this.sets = [];
    const mk = (geo, mat, name, cast) => {
      const n = this.max;
      geo.setAttribute('at', new T.InstancedBufferAttribute(new Float32Array(n * 4), 4));
      geo.setAttribute('id', new T.InstancedBufferAttribute(new Float32Array(n * 4), 4));
      geo.instanceCount = 0;
      const m = new T.Mesh(geo, mat);
      m.frustumCulled = false;
      m.castShadow = cast;
      m.receiveShadow = true;
      m.name = name;
      this.group.add(m);
      return m;
    };
    const L = this.levels,
      wide = (d) => d * 0.06,
      fades = [
        [null, L[0]],
        [L[0], L[1]],
        [L[1], L[2]],
        [L[2], null],
      ].map(([a, b]) =>
        Fn(() => {
          const d = varying(attribute('at').xyz.distance(cameraPosition)),
            n = ign();
          let k = float(1);
          if (a !== null) k = k.mul(S.step(n, smoothstep(a - wide(a), a + wide(a), d)));
          if (b !== null) k = k.mul(S.step(smoothstep(b - wide(b), b + wide(b), d), n));
          return k;
        }),
      );
    const toLens = (mid) => {
      const p = this.place(mid, vec3(0)),
        E = this.lens;
      return smoothstep(E * 0.88, E * 1.12, varying(p.distance(cameraPosition)));
    }; // 0 = needles, 1 = card
    const crownFade = Fn(() => fades[1]().mul(S.step(ign(), toLens(MID())))),
      needleFade = Fn(() => S.step(toLens(attribute('m0').xyz.add(attribute('m1').xyz.mul(attribute('m2').w.mul(0.5)))), ign()));
    fades[1] = Fn(() => {
      const d = varying(attribute('at').xyz.distance(cameraPosition)),
        b = L[1];
      return S.step(smoothstep(b - wide(b), b + wide(b), d), ign());
    });
    const woodFade = Fn(() => {
      const d = varying(attribute('at').xyz.distance(cameraPosition)),
        a = L[0],
        b = L[1],
        n = ign();
      return S.step(n, smoothstep(a - wide(a), a + wide(a), d)).mul(S.step(smoothstep(b - wide(b), b + wide(b), d), n));
    });
    this.k.forEach((k, i) => {
      const a = art.get(k.sp),
        wood = [0, 1, 2].map((l) => this.woodMat(k.sp, l === 1 ? woodFade : fades[l])),
        leaf = (l) => this.leafMat(k.sp, a, l === 1 ? crownFade : fades[l]);
      const real = src.get(k.sp).map((g, v) => {
        const q = new T.InstancedBufferGeometry();
        q.setAttribute('position', g.attributes.position);
        q.setAttribute('normal', g.attributes.normal);
        q.setAttribute('color', g.attributes.color);
        q.setIndex(g.index);
        const L = k.L.filter((b) => b.v === v),
          F = L.map((b) => ({ b, ...frame(k, b) }));
        return { q, F };
      });
      this.sets.push({
        k,
        spots: this.spots.filter((s) => s.v === i),
        lod: [
          [mk(trunk(k, 12, 18, 26), wood[0], `${k.sp.name}${i}_wood0`, true)],
          [mk(trunk(k, 9, 12, 14), wood[1], `${k.sp.name}${i}_wood1`, true), mk(cards(k), leaf(1), `${k.sp.name}${i}_crown1`, true)],
          [
            mk(trunk(k, 5, 5, 0), wood[2], `${k.sp.name}${i}_wood2`, true),
            mk(cards(k, { along: 2, wide: 1.4 }), leaf(2), `${k.sp.name}${i}_crown2`, true),
          ],
        ],
        real: real.map(({ q, F }, v) => {
          const cap = F.length * 6;
          for (const n of ['m0', 'm1', 'm2', 'at', 'id']) q.setAttribute(n, new T.InstancedBufferAttribute(new Float32Array(cap * 4), 4));
          q.instanceCount = 0;
          const m = new T.Mesh(q, this.needleMat(k.sp, needleFade));
          m.frustumCulled = false;
          m.receiveShadow = true;
          m.name = `${k.sp.name}${i}_needles${v}`;
          this.group.add(m);
          return { m, F, cap };
        }),
      });
    });
    await this.pictures(fades[3], src);
    return this;
  }
  // tree space to world: turn, scale, move, then the wind leans the tree and shakes its branches
  place(pos, info) {
    const a = attribute('at'),
      id = attribute('id'),
      c = S.cos(id.x),
      s = S.sin(id.x),
      q = pos.mul(a.w),
      p = vec3(q.x.mul(c).add(q.z.mul(s)), q.y, q.z.mul(c).sub(q.x.mul(s))).add(a.xyz),
      w = wind(a.xz, 0).div(9),
      k = info.x,
      beat = S.sin(U.time.mul(1.5).add(id.y.mul(40)).add(pos.x.mul(0.7)).add(pos.z.mul(0.5))),
      push = w.mul(k.mul(k)).mul(beat.mul(0.35).add(0.7)).mul(1.1),
      flick = S.sin(U.time.mul(4.3).add(pos.y.mul(3)).add(pos.x.mul(5)))
        .mul(w)
        .mul(k)
        .mul(0.035);
    return p.add(vec3(U.windDir.x.mul(push), push.mul(-0.1).add(flick), U.windDir.y.mul(push))).add(tilt(id, id.w).mul(q.y));
  }
  turn(v) {
    const id = attribute('id'),
      c = S.cos(id.x),
      s = S.sin(id.x);
    return vec3(v.x.mul(c).add(v.z.mul(s)), v.y, v.z.mul(c).sub(v.x.mul(s)));
  }
  woodMat(sp, fade) {
    const m = new T.MeshStandardNodeMaterial({ metalness: 0 }),
      info = attribute('info'),
      N = varying(this.turn(attribute('normal'))).normalize();
    m.positionNode = Fn(() => this.place(attribute('position'), info))();
    let c = vec3(...sp.wood),
      dn = vec3(0),
      rough = float(0.9);
    if (this.bark) {
      const q = uv().mul(vec2(2, 0.9));
      const g = texture(this.bark.map, q).rgb;
      c = (sp.bark ? vec3(g.dot(vec3(0.33))) : g).mul(vec3(...(sp.bark ?? [0.8, 0.6, 0.46])));
      const t = texture(this.bark.normal, q).xy.mul(2).sub(1),
        side = N.cross(vec3(0, 1, 0)).normalize();
      dn = side
        .mul(t.x)
        .add(vec3(0, t.y, 0))
        .mul(1.1 * (sp.relief ?? 1));
    }
    const h = positionWorld.y.sub(varying(attribute('at').y)),
      moss = nz(positionWorld.xz.add(positionWorld.y).div(1.4)).a;
    c = mix(c, vec3(0.3, 0.33, 0.2), smoothstep(0.56, 0.7, moss).mul(0.35))
      .mul(smoothstep(-0.1, 0.9, h).mul(0.5).add(0.5))
      .mul(varying(info.y));
    const e = weathered(c, rough, N.y, positionWorld);
    m.colorNode = e.col;
    m.roughnessNode = e.rough;
    m.normalNode = cameraViewMatrix.transformDirection(N.add(dn).normalize());
    m.maskNode = fade().greaterThan(0.5);
    m.maskShadowNode = S.bool(true);
    m.receivedShadowNode = this.land.sunLit();
    return m;
  }
  shade(m, col, N, day, id) {
    const warm = smoothstep(1.25, 1.7, col.x.div(col.y.max(1e-3))), // a larch turns from yellow to rust, tree by tree. Evergreens keep their green
      tint = mix(mix(vec3(0.86, 0.92, 0.9), vec3(1.14, 1.02, 0.9), id.y), mix(vec3(1.16, 1.3, 1.1), vec3(0.98, 0.7, 0.55), id.y), warm).mul(id.z),
      base = col.mul(tint).mul(day.mul(0.75).add(0.25)),
      t = throughLight(N, base, vec3(...m.through)),
      e = weathered(t.color, float(0.72), N.y.mul(0.5).add(0.5), positionWorld, float(0.9));
    m.colorNode = e.col;
    m.roughnessNode = mix(float(1), float(0.6), U.wet);
    m.specularIntensityNode = mix(float(0.18), float(1), U.wet);
    m.normalNode = cameraViewMatrix.transformDirection(t.normal);
    m.aoNode = day;
    m.emissiveNode = t.color
      .mul(base)
      .mul(U.skyE.add(U.sunColor.mul(U.sunE).mul(0.45)))
      .mul(day.oneMinus().mul(0.5).add(0.35))
      .mul(U.snow.oneMinus())
      .div(Math.PI);
    m.receivedShadowNode = this.land.sunLit();
  }
  leafMat(sp, art, fade) {
    const m = new T.MeshPhysicalNodeMaterial({ side: T.DoubleSide, metalness: 0 });
    m.through = sp.through;
    const info = varying(attribute('info')),
      id = varying(attribute('id')),
      bt = varying(this.turn(attribute('bt').xyz)),
      bn = varying(this.turn(attribute('bn').xyz)),
      crown = varying(this.turn(attribute('normal')));
    m.positionNode = Fn(() => this.place(attribute('position'), attribute('info')))();
    const c = texture(art.c, uv()),
      q = texture(art.n, uv()).xyz.mul(2).sub(1),
      side = bt.cross(bn),
      n = bt.mul(q.x).add(bn.mul(q.y)).add(side.mul(q.z)),
      N = n.mul(0.62).add(crown.mul(0.75)).normalize(),
      P = positionWorld,
      face = P.dFdx().cross(P.dFdy()).normalize(),
      edge = smoothstep(0.02, 0.13, face.dot(P.sub(cameraPosition).normalize()).abs());
    this.shade(m, c.rgb.mul(c.rgb).mul(info.z.mul(0.36).add(0.82)), N, info.y, id);
    m.opacityNode = c.a.mul(edge).mul(smoothstep(12, 60, P.distance(cameraPosition)).mul(0.7).add(1));
    m.alphaTest = CUT;
    m.alphaToCoverage = true;
    m.maskNode = fade().greaterThan(0.5);
    m.maskShadowNode = c.a.greaterThan(CUT);
    return m;
  }
  needleMat(sp, fade) {
    const m = new T.MeshPhysicalNodeMaterial({ side: T.DoubleSide, metalness: 0 });
    m.through = sp.through;
    const p = attribute('position'),
      a = attribute('m0'),
      b = attribute('m1'),
      d = attribute('m2'),
      len = d.w,
      id = varying(attribute('id')),
      day = varying(b.w); // m0 = origin + height share, m1 = direction + daylight, m2 = normal + length
    m.positionNode = Fn(() => {
      const s = b.xyz.cross(d.xyz),
        x = p.x,
        z = p.z,
        y = x
          .mul(x)
          .mul(-FOLD.sag)
          .sub(z.mul(z).mul(FOLD.side * 1.6))
          .sub(z.abs().mul(0.1))
          .mul(len),
        q = a.xyz
          .add(b.xyz.mul(x.mul(len)))
          .add(s.mul(z.mul(len)))
          .add(d.xyz.mul(p.y.mul(len)))
          .add(vec3(0, y, 0));
      return this.place(q, vec3(a.w.mul(0.5).add(x.mul(0.55)).clamp(0, 1), 0, 0));
    })();
    const n = attribute('normal'),
      s = b.xyz.cross(d.xyz),
      N = varying(this.turn(b.xyz.mul(n.x).add(d.xyz.mul(n.y)).add(s.mul(n.z)))).normalize();
    this.shade(m, attribute('color'), N, day, id);
    m.maskNode = fade().greaterThan(0.5);
    m.maskShadowNode = S.bool(true);
    return m;
  }
  async pictures(fade, src) {
    // the last level: eight side views of each tree, with color and normals, on one upright card that turns to the eye
    const w = 256,
      h = 512,
      C = [],
      N = [],
      K = this.k.map((k) => {
        const R = k.H * k.sp.spread * 1.12 + 0.35,
          g = this.needles(k, src.get(k.sp)),
          t = trunk(k, 6, 8, 0);
        t.instanceCount = 1; // an instanced geometry without instanced attributes asks for infinity
        return { k, R, g, t };
      });
    // The pictures are taken from the needles themselves. Cards seen from the side, edge on, give a bare mast or, with their mask lost, a stack of boards.
    // In r188 maskNode is read only when the material builds the color itself: next to a fragmentNode it is ignored, without a word
    const flat = (geo, node, at) => {
      const m = new T.NodeMaterial();
      m.side = T.DoubleSide;
      if (at) m.positionNode = at;
      m.fragmentNode = node;
      const o = new T.Mesh(geo, m);
      o.frustumCulled = false;
      return o;
    };
    for (const pass of [0, 1]) {
      const tiles = [];
      for (const { k, R, g, t } of K) {
        const p = attribute('position'),
          a = attribute('m0'),
          b = attribute('m1'),
          d = attribute('m2'),
          sd = b.xyz.cross(d.xyz),
          n0 = attribute('normal'),
          drop = p.x
            .mul(p.x)
            .mul(-FOLD.sag)
            .sub(p.z.mul(p.z).mul(FOLD.side * 1.6))
            .sub(p.z.abs().mul(0.1))
            .mul(d.w),
          at = a.xyz
            .add(b.xyz.mul(p.x.mul(d.w)))
            .add(sd.mul(p.z.mul(d.w)))
            .add(d.xyz.mul(p.y.mul(d.w)))
            .add(vec3(0, drop, 0)),
          own = varying(b.xyz.mul(n0.x).add(d.xyz.mul(n0.y)).add(sd.mul(n0.z))).normalize(),
          round = varying(vec3(at.x, at.xz.length().mul(0.6).add(0.2), at.z)).normalize(),
          n = own.mul(0.55).add(round.mul(0.8)).normalize(),
          day = varying(b.w.mul(p.x.mul(0.6).add(0.5)).min(1)),
          value = day.mul(day).mul(1.05).add(0.1).mul(varying(a.w).mul(0.7).add(0.62)); // each branch has its own value, and the heart of the crown is dark: from afar, that is what says foliage and not clay
        for (let i = 0; i < 8; i++) {
          const y = (i / 8) * TAU,
            cam = new T.OrthographicCamera(-R, R, k.H * 1.02, -k.H * 0.02, 0, 80);
          cam.position.set(Math.sin(y) * 40, 0, Math.cos(y) * 40);
          cam.lookAt(0, 0, 0);
          cam.updateMatrixWorld();
          const o = new T.Group();
          o.add(
            ...g.map((q) => flat(q, pass ? vec4(n.mul(0.5).add(0.5), 1) : vec4(varying(attribute('color')).mul(value).sqrt(), 1), at)),
            flat(
              t,
              pass
                ? vec4(attribute('normal').mul(0.5).add(0.5), 1)
                : vec4(
                    vec3(...k.sp.wood)
                      .mul(0.5)
                      .sqrt(),
                    1,
                  ),
            ),
          );
          tiles.push({ object: o, camera: cam });
        }
      }
      (pass ? N : C).push(...(await bakeTiles(this.r, tiles, w, h)));
    }
    const cT = atlas(C, w, h, 8, { coverage: 0.4 }),
      nT = atlas(N, w, h, 8, { fill: [128, 200, 128] }),
      rows = K.length,
      g = new T.InstancedBufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3));
    g.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
    g.setIndex([0, 1, 2, 0, 2, 3]);
    const n = this.spots.length;
    for (const k of ['at', 'id']) g.setAttribute(k, new T.InstancedBufferAttribute(new Float32Array(n * 4), 4));
    g.instanceCount = 0;
    const size = S.uniformArray(
        K.map((q) => new T.Vector2(q.R, q.k.H)),
        'vec2',
      ),
      m = new T.MeshPhysicalNodeMaterial({ side: T.DoubleSide, metalness: 0 }),
      at = attribute('at'),
      id = attribute('id'),
      v = id.w,
      sz = size.element(int(v)),
      to = cameraPosition.xz.sub(at.xz),
      yaw = S.atan(to.x, to.y),
      rel = yaw.sub(id.x).div(TAU).add(2).fract().mul(8),
      pick = varying(rel.add(0.5).floor().mod(8)),
      vv = varying(v.floor()),
      lit = varying(v.fract().div(0.9)),
      vid = varying(id),
      turnBy = varying(id.x);
    m.positionNode = Fn(() => {
      const d = to.normalize(),
        right = vec3(d.y, 0, d.x.negate()),
        p = attribute('position'),
        lean = wind(at.xz, 0).div(9).mul(p.y.mul(p.y)).mul(0.5);
      return at.xyz
        .add(right.mul(p.x.mul(sz.x).mul(at.w)))
        .add(vec3(0, p.y.mul(1.04).sub(0.02).mul(sz.y).mul(at.w), 0))
        .add(vec3(U.windDir.x, 0, U.windDir.y).mul(lean))
        .add(tilt(id, v).mul(p.y.mul(sz.y).mul(at.w)));
    })();
    const u = vec2(pick.round().add(uv().x).div(8), vv.round().add(uv().y).div(rows)),
      c = texture(cT, u).bias(-0.8),
      q = texture(nT, u).xyz.mul(2).sub(1),
      cs = S.cos(turnBy),
      sn = S.sin(turnBy),
      Nw = vec3(q.x.mul(cs).add(q.z.mul(sn)), q.y, q.z.mul(cs).sub(q.x.mul(sn))).normalize();
    m.through = [1.15, 1.08, 0.6];
    this.shade(m, c.rgb.mul(c.rgb).mul(mix(0.5, 1.35, smoothstep(0, 0.8, uv().y))), Nw, uv().y.mul(0.6).add(0.4).min(1), vid);
    m.opacityNode = c.a;
    m.alphaTest = 0.4;
    m.alphaToCoverage = true;
    m.maskNode = fade().greaterThan(0.5);
    m.receivedShadowNode = Fn(() => lit); // no shadow map this far: one ray toward the sun per tree, kept in the fraction of id.w
    const o = new T.Mesh(g, m);
    o.name = 'far trees';
    o.frustumCulled = false;
    o.receiveShadow = true;
    this.group.add(o);
    this.far = o;
    this.farArt = [cT, nT];
  }
  // every branch of one tree with all its needles, one instanced geometry per branch drawing
  needles(k, G) {
    return G.map((g, v) => {
      const L = k.L.filter((b) => b.v === v),
        q = new T.InstancedBufferGeometry(),
        M = [0, 1, 2].map(() => new Float32Array(L.length * 4)),
        reach = Math.max(0.4, k.H * k.sp.spread * 0.9);
      for (const n of ['position', 'normal', 'color']) q.setAttribute(n, g.attributes[n]);
      q.setIndex(g.index);
      L.forEach((b, i) => {
        const f = frame(k, b),
          day = k.day?.(f.o.clone().addScaledVector(f.d, b.len * 0.5)) ?? clamp(0.2 + (0.62 * b.len) / reach + 0.34 * b.t ** 1.5);
        M[0].set([f.o.x, f.o.y, f.o.z, b.h], i * 4);
        M[1].set([f.d.x, f.d.y, f.d.z, day], i * 4);
        M[2].set([f.n.x, f.n.y, f.n.z, b.len], i * 4);
      });
      M.forEach((m, i) => q.setAttribute('m' + i, new T.InstancedBufferAttribute(m, 4)));
      q.instanceCount = L.length;
      return q;
    }).filter((q) => q.instanceCount);
  }
  update(cam) {
    const moved = (this.moved ??= watch())(cam),
      turned = this.suns !== this.land.suns;
    if (!moved && !turned) return;
    if (turned) for (const t of this.spots) t.lit = undefined; // land.setSun() was called: each far tree asks for its ray again
    this.suns = this.land.suns;
    const fr = (this.fr ??= new T.Frustum()),
      pm = (this.pm ??= new T.Matrix4()),
      sp = (this.sp ??= new T.Sphere()),
      eye = cam.getWorldPosition((this.at ??= new T.Vector3())),
      L = this.levels,
      w = (d) => d * 0.06,
      FA = this.far.geometry.attributes;
    pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    fr.setFromProjectionMatrix(pm, cam.coordinateSystem, cam.reversedDepth);
    let nf = 0;
    const seen = (this.stats = { real: 0, cards: 0, light: 0, far: 0 });
    this.sets.forEach((s, v) => {
      const n = [0, 0, 0],
        c = [0, 0, 0],
        real = s.real.map(() => 0);
      for (const t of s.spots) {
        const d = Math.hypot(t.x - eye.x, t.y - eye.y, t.z - eye.z),
          H = s.k.H * t.s;
        sp.center.set(t.x, t.y + H * 0.5, t.z);
        sp.radius = H * 0.56 + (d < L[2] ? H * 0.9 : 0);
        if (!fr.intersectsSphere(sp)) continue; // near trees stay in the list a little longer: their shadows are in view before they are
        const put = (g, i) => {
          g.attributes.at.setXYZW(i, t.x, t.y, t.z, t.s);
          g.attributes.id.setXYZW(i, t.yaw, t.hue, t.shade ?? 1, v);
        };
        for (let l = 0; l < 3; l++) {
          const a = l ? L[l - 1] - w(L[l - 1]) : -1,
            b = L[l] + w(L[l]);
          if (d <= b && d >= (l === 1 ? -1 : a) && l && c[l] < this.max) put(s.lod[l][1].geometry, c[l]++);
          if (d < a || d > b || n[l] >= this.max) continue;
          put(s.lod[l][0].geometry, n[l]++);
        }
        if (d < H + this.lens)
          s.real.forEach((q, j) => {
            const A = q.m.geometry.attributes;
            for (const { b, o, d: dir, n: nn } of q.F) {
              const i = real[j];
              if (i >= q.cap) break;
              this.v
                .copy(o)
                .addScaledVector(dir, b.len * 0.5)
                .multiplyScalar(t.s)
                .applyAxisAngle(UP, t.yaw)
                .add(t);
              if (this.v.distanceTo(eye) > this.lens * 1.13) continue;
              const p = o.clone().addScaledVector(dir, b.len),
                day = s.k.day?.(p) ?? clamp(0.16 + (0.62 * b.len) / Math.max(0.4, s.k.H * s.k.sp.spread * 0.9) + 0.34 * b.t ** 1.5);
              A.m0.setXYZW(i, o.x, o.y, o.z, b.t);
              A.m1.setXYZW(i, dir.x, dir.y, dir.z, day);
              A.m2.setXYZW(i, nn.x, nn.y, nn.z, b.len);
              put(q.m.geometry, i);
              real[j]++;
            }
          });
        if (d > L[2] - w(L[2])) {
          FA.at.setXYZW(nf, t.x, t.y, t.z, t.s);
          FA.id.setXYZW(nf, t.yaw, t.hue, t.shade ?? 1, v + 0.9 * (t.lit ??= this.land.sunAt(t.x, t.y + H * 0.6, t.z, this.land.sunDir)));
          nf++;
        }
      }
      s.lod.forEach((ms, l) =>
        ms.forEach((m, i) => {
          const k = i ? c[l] : n[l];
          m.geometry.instanceCount = k;
          m.visible = k > 0;
          send(m.geometry.attributes.at, k);
          send(m.geometry.attributes.id, k);
        }),
      );
      s.real.forEach((q, j) => {
        q.m.geometry.instanceCount = real[j];
        q.m.visible = real[j] > 0;
        for (const k of ['m0', 'm1', 'm2', 'at', 'id']) send(q.m.geometry.attributes[k], real[j]);
      });
      seen.real += real.reduce((a, b) => a + b, 0);
      seen.cards += c[1];
      seen.light += c[2];
    });
    this.far.geometry.instanceCount = nf;
    this.far.visible = nf > 0;
    send(FA.at, nf);
    send(FA.id, nf);
    seen.far = nf;
  }
}
// seats: lowest ground under the foot. gap: no two trunks closer than this
export function plant(land, { count, box, chance, gap = 2.6, seed = 7, pick, size = [0.75, 1.15], hand = [] }) {
  const r = rng(seed),
    out = [],
    cell = new Map(),
    key = (x, z) => `${Math.floor(x / 5)},${Math.floor(z / 5)}`,
    near = (x, z) => {
      for (let i = -1; i < 2; i++)
        for (let j = -1; j < 2; j++) for (const q of cell.get(key(x + i * 5, z + j * 5)) ?? []) if (Math.hypot(q.x - x, q.z - z) < gap) return true;
      return false;
    };
  const add = (x, z, s, v) => {
    const y =
        Math.min(
          ...[
            [0, 0],
            [0.3, 0],
            [-0.3, 0],
            [0, 0.3],
            [0, -0.3],
          ].map(([a, b]) => land.heightAt(x + a * s, z + b * s)),
        ) - 0.06,
      t = { x, z, y, s, v, yaw: r() * TAU, hue: r(), shade: 0.82 + 0.3 * r() };
    out.push(t);
    const k = key(x, z);
    (cell.get(k) ?? cell.set(k, []).get(k)).push(t);
  };
  for (const [x, z, s, v] of hand) add(x, z, s, v);
  for (let i = 0; i < count * 12 && out.length < count; i++) {
    const x = lerp(box[0], box[1], r()),
      z = lerp(box[2], box[3], r()),
      c = chance(x, z);
    if (r() > c || near(x, z)) continue;
    add(x, z, (typeof size === 'function' ? size(x, z, r) : lerp(...size, r())) * (c < 0.35 ? 0.75 : 1), pick(x, z, r));
  }
  return out;
}
