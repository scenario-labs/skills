// A house is made of parts a carpenter could name. Walls have a thickness, windows sit back in them, the roof overhangs and lies on visible beams, the foot goes into the ground.
import { T, S, U, nz } from './air.js';
import { rng, lerp, clamp } from './noise.js';
import { Builder } from './leaf.js';
import { weathered, rockMaterial } from './rock.js';
const { Fn, float, vec2, vec3, vec4, attribute, texture, positionWorld, positionLocal, cameraViewMatrix, normalWorld, smoothstep, mix, varying } = S;
const V = (x, y, z) => new T.Vector3(x, y, z),
  E = (x, y, z) => new T.Quaternion().setFromEuler(new T.Euler(x, y, z)),
  AX = ['x', 'y', 'z'];

// A block with cut edges in 24 vertices and 44 triangles. The light that runs along those edges is what separates a beam from a stripe in a picture
export class Kit {
  constructor(seed = 1) {
    this.r = rng(seed);
    this.wood = new Builder({ position: 3, normal: 3, uv: 2, info: 4 });
    this.stone = new Builder({ position: 3, normal: 3, crack: 1, tone: 1 });
    this.solids = [];
  }
  block(B, at, size, { turn = null, cut = 0.012, rough = 0, grain = null, shelter = 0.5, paint = 0, pale = null } = {}) {
    const h = size.map((s) => s / 2),
      g = grain ?? size.indexOf(Math.max(...size)),
      id = new Map(),
      r = this.r,
      tone = r(),
      off = [r() * 7, 0.06 + 0.16 * r()],
      J = [...Array(8)].map(() => [0, 1, 2].map(() => (r() - 0.5) * 2 * rough)),
      c = Math.min(cut, ...h.map((x) => x * 0.45));
    const vert = (k, a) => {
      const s = [k & 1 ? 1 : -1, k & 2 ? 1 : -1, k & 4 ? 1 : -1],
        p = s.map((q, i) => q * (h[i] - (i === a ? 0 : c)) + J[k][i]),
        n = [0, 0, 0];
      n[a] = s[a];
      const o = [0, 1, 2].filter((i) => i !== g),
        v = a === o[0] ? p[o[1]] : p[o[0]],
        pos = V(...p),
        nor = V(...n);
      if (turn) {
        pos.applyQuaternion(turn);
        nor.applyQuaternion(turn);
      }
      pos.x += at[0];
      pos.y += at[1];
      pos.z += at[2]; // the grain runs along the longest side
      return B.vert({
        position: pos,
        normal: nor,
        uv: a === g ? [p[o[0]] * 3, 0.3 + p[o[1]]] : [p[g] + off[0], off[1] + v * 0.75 + (a === o[0] ? 0.11 : 0)],
        info: [a === g ? 1 : 0, tone, shelter, paint],
        crack: this.joint ?? 0.1,
        tone: pale ?? 0.62 + 0.75 * tone,
      });
    };
    for (let k = 0; k < 8; k++) for (let a = 0; a < 3; a++) id.set(k * 3 + a, vert(k, a));
    const I = (k, a) => id.get(k * 3 + a),
      out = V(0, 0, 0),
      P = B.d.position,
      face = (...q) => {
        const p = q.map((i) => V(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])),
          n = p[1].clone().sub(p[0]).cross(p[2].clone().sub(p[0])),
          m = p
            .reduce((s, v) => s.add(v), V(0, 0, 0))
            .divideScalar(p.length)
            .sub(out.set(...at));
        if (n.dot(m) < 0) q.reverse();
        q.length === 4 ? B.quad(...q) : B.tri(...q);
      };
    for (let a = 0; a < 3; a++) {
      const b = 1 << ((a + 1) % 3),
        d = 1 << ((a + 2) % 3),
        e = 1 << a;
      for (const s of [0, e]) face(I(s, a), I(s | b, a), I(s | b | d, a), I(s | d, a));
      const b1 = (a + 1) % 3,
        d1 = (a + 2) % 3;
      for (const s of [0, b]) for (const t of [0, d]) face(I(s | t, b1), I(s | t | e, b1), I(s | t | e, d1), I(s | t, d1));
    }
    for (let k = 0; k < 8; k++) face(I(k, 0), I(k, 1), I(k, 2));
  }
  beam(at, size, o = {}) {
    this.block(this.wood, at, size, { cut: 0.014, rough: 0.003, ...o });
  }
  bar(a, b, w, t, o = {}) {
    const A = V(...a),
      D = V(...b).sub(A),
      l = D.length();
    this.beam(A.addScaledVector(D, 0.5).toArray(), [w, l, t], { turn: new T.Quaternion().setFromUnitVectors(V(0, 1, 0), D.normalize()), grain: 1, ...o });
  } // from point to point
  log(a, b, rad, o = {}) {
    const A = V(...a),
      D = V(...b)
        .sub(A)
        .normalize(),
      q = new T.Quaternion().setFromUnitVectors(V(0, 1, 0), D),
      B = this.wood,
      l = V(...b).distanceTo(A),
      n = o.sides ?? 9,
      tone = this.r(),
      u0 = this.r() * 5,
      f = this.r() * 6.28,
      row = [0, 1].map((t) =>
        [...Array(n + 1)].map((_, i) => {
          const x = (i / n) * 6.283 + f,
            d = V(Math.cos(x), 0, Math.sin(x)),
            R = rad * (1 + 0.08 * Math.sin(x * 3 + tone * 9));
          return B.vert({
            position: d
              .clone()
              .multiplyScalar(R)
              .setY(t * l)
              .applyQuaternion(q)
              .add(A),
            normal: d.applyQuaternion(q),
            uv: [u0 + t * l, 0.06 + 0.3 * Math.abs((i / n) * 2 - 1)],
            info: [0, tone, o.shelter ?? 0.5, o.paint ?? 0],
          });
        }),
      );
    for (let i = 0; i < n; i++) B.quad(row[0][i], row[1][i], row[1][i + 1], row[0][i + 1]);
    for (const t of [0, 1]) {
      const nn = V(0, t ? 1 : -1, 0).applyQuaternion(q),
        c = B.vert({
          position: V(0, t * l, 0)
            .applyQuaternion(q)
            .add(A),
          normal: nn,
          uv: [0, 0.3],
          info: [1, tone, 0.5, 0],
        }),
        e = [...Array(n + 1)].map((_, i) => {
          const x = (i / n) * 6.283 + f;
          return B.vert({
            position: V(Math.cos(x) * rad, t * l, Math.sin(x) * rad)
              .applyQuaternion(q)
              .add(A),
            normal: nn,
            uv: [Math.cos(x) * 0.5, 0.3 + 0.1 * Math.sin(x)],
            info: [1, tone, 0.5, 0],
          });
        });
      for (let i = 0; i < n; i++) t ? B.tri(c, e[i + 1], e[i]) : B.tri(c, e[i], e[i + 1]);
    }
  }
  masonry(x0, x1, y0, y1, z, axis, holes = []) {
    // courses of stones of unequal length, joints never aligned
    const r = this.r;
    let y = y0,
      row = 0;
    while (y < y1 - 0.02) {
      const h = Math.min(y1 - y, 0.17 + 0.13 * r());
      let x = x0 - (row++ % 2) * 0.12;
      while (x < x1) {
        const w = Math.min(x1 + 0.02 - x, 0.22 + 0.38 * r()),
          cx = x + w / 2,
          cy = y + h / 2;
        if (w > 0.05 && !holes.some(([a, b, c, d]) => cx + w * 0.5 > a && cx - w * 0.5 < b && cy > c && cy < d)) {
          const t = 0.42 + 0.05 * r(),
            s = [w - 0.022, h - 0.02, t],
            at = [cx, cy, z];
          this.block(this.stone, axis === 'x' ? at : [z, cy, cx], axis === 'x' ? s : [t, h - 0.02, w - 0.022], { cut: 0.034, rough: 0.022 });
        }
        x += w;
      }
      y += h;
    }
    const L = cutRow(
        x0 + 0.04,
        x1 - 0.04,
        holes.map(([a, b]) => [a, b]),
      ),
      put = (a, b, c, e) => {
        if (b - a < 0.05 || e - c < 0.05) return;
        const p = [(a + b) / 2, (c + e) / 2, z],
          s = [b - a, e - c, 0.33];
        this.block(this.stone, axis === 'x' ? p : [z, p[1], p[0]], axis === 'x' ? s : [0.33, s[1], s[0]], { pale: 2.1, cut: 0.004 });
      };
    for (const [a, b] of L) put(a, b, y0, y1);
    for (const [a, b, c, e] of holes) {
      put(a, b, y0, c);
      put(a, b, e, y1);
    }
  } // lime mortar 5 cm behind the faces
}
const cutRow = (a, b, holes) => {
  let L = [[a, b]];
  for (const [p, q] of holes)
    L = L.flatMap(([s, e]) =>
      q <= s || p >= e
        ? [[s, e]]
        : [
            [s, p],
            [q, e],
          ],
    ).filter(([s, e]) => e - s > 0.06);
  return L;
};

export function chalet({ w = 7, d = 9, base = 2.1, wall = 4.2, pitch = 0.47, over = 1.15, seed = 11 } = {}) {
  // front looks along +z. Returns a Kit with wood, stone, glass and cloth
  const k = new Kit(seed),
    r = k.r,
    X = w / 2,
    Z = d / 2,
    H = 0.2,
    top = base + wall,
    ridge = top + X * pitch,
    sl = Math.atan(pitch),
    glass = [],
    cloth = new Builder({ position: 3, normal: 3, uv: 2 });
  k.glass = glass;
  k.cloth = cloth;
  const B0 = [[1.75, 0.8, 0.95, 0.65]],
    F = [
      [-1.95, 1.0, 3.0, 1.15],
      [1.95, 1.0, 3.0, 1.15],
      [-1.95, 0.95, 5.05, 1.1],
      [1.95, 0.95, 5.05, 1.1],
      [0, 1.05, 4.5, 1.85, 'door'],
      [0, 0.7, 6.65, 0.6],
    ],
    Sd = [
      [-2.7, 0.95, 3.0, 1.15],
      [0.2, 0.95, 3.0, 1.15],
      [2.7, 0.95, 3.0, 1.15],
      [-1.4, 0.9, 5.0, 1.05],
      [2.0, 0.9, 5.0, 1.05],
    ]; // [center, width, sill, height]
  // stone foot, sunk 0.7 m: the ground never shows a gap
  k.masonry(-X - 0.02, X + 0.02, -0.7, base, Z - 0.12, 'x', [
    [-1.75, -0.65, -1, 1.98],
    [1.35, 2.15, 0.95, 1.6],
  ]);
  k.masonry(-X - 0.02, X + 0.02, -0.7, base, -Z + 0.12, 'x');
  for (const s of [-1, 1]) k.masonry(-Z + 0.3, Z - 0.3, -0.7, base, s * (X - 0.12), 'z', [[1.3, 2.0, 0.9, 1.5]]);
  k.beam([-1.2, 2.02, Z - 0.05], [1.5, 0.2, 0.5]);
  k.beam([-1.2, 0.95, Z - 0.16], [1.12, 2.0, 0.06], { grain: 1, shelter: 0.7 });
  for (const x of [-1.6, -1.33, -1.07, -0.8]) k.beam([x, 0.95, Z - 0.115], [0.255, 1.98, 0.035], { shelter: 0.75 });
  for (const y of [0.35, 1.55]) k.beam([-1.2, y, Z - 0.085], [1.05, 0.13, 0.03], { shelter: 0.6 });
  k.beam([-0.86, 0.95, Z - 0.055], [0.03, 0.16, 0.05], { paint: 2 });
  for (const [x, y, z] of [[1.75, 0.92, Z + 0.02]]) k.block(k.stone, [x, y, z], [1.0, 0.09, 0.56], { cut: 0.015, rough: 0.004 });
  for (let i = 0; i < 3; i++) k.block(k.stone, [-1.2 + 0.03 * i, 0.02 - i * 0.15, Z + 0.34 + i * 0.33], [1.7 + i * 0.16, 0.2, 0.5], { cut: 0.03, rough: 0.02 }); // doorstep
  // log walls: rows of the two directions are half a row apart, so the ends cross at the corners as they do in real life
  const rows = Math.round(wall / H),
    under = (y) => clamp((y - base) / wall);
  for (let i = 0; i <= rows + 8; i++) {
    const y = base + H * (i + 0.5),
      half = y < top ? X + 0.24 : (ridge - y - 0.06) / pitch;
    if (half < 0.3) break;
    for (const s of [-1, 1]) {
      const holes = (
        s > 0
          ? F
          : [
              [0, 0.9, 3.0, 1.1],
              [-1.9, 0.9, 5, 1.05],
              [1.9, 0.9, 5, 1.05],
            ]
      )
        .filter(([, , a, h]) => y > a && y < a + h)
        .map(([c, ww]) => [c - ww / 2, c + ww / 2]);
      for (const [a, b] of cutRow(-half - (y < top ? 0.05 * r() : 0), half + (y < top ? 0.05 * r() : 0), holes))
        k.beam([(a + b) / 2, y, s * Z + (r() - 0.5) * 0.008], [b - a, H - 0.006, 0.17], { cut: 0.022, shelter: 0.35 + 0.6 * under(y) });
    }
  }
  for (let i = 0; i < rows; i++) {
    const y = base + H * (i + 1);
    for (const s of [-1, 1]) {
      const holes = Sd.filter(([, , a, h]) => y > a && y < a + h).map(([c, ww]) => [c - ww / 2, c + ww / 2]);
      for (const [a, b] of cutRow(-Z - 0.24 - 0.05 * r(), Z + 0.24 + 0.05 * r(), holes))
        k.beam([s * X + (r() - 0.5) * 0.008, y, (a + b) / 2], [0.17, H - 0.006, b - a], { cut: 0.022, shelter: 0.45 + 0.5 * under(y) });
    }
  }
  // windows: frame in the thickness of the wall, casement 7 cm behind the face, cross bars, glass, linen, shutters on battens
  const win = (put, ww, hh, door) => {
    const b = (x, y, z, sx, sy, sz, o) => put((p, s, q) => k.beam(p, s, q), x, y, z, sx, sy, sz, { cut: 0.006, rough: 0.001, shelter: 0.9, ...o }),
      f = 0.075;
    for (const s of [-1, 1]) b(s * (ww / 2 - 0.02), hh / 2, 0.01, f + 0.03, hh + 0.08, 0.26, { paint: 0.6 });
    b(0, hh - 0.01, 0.02, ww + 0.2, f + 0.04, 0.27, { paint: 0.6 });
    b(0, 0, 0.05, ww + 0.26, 0.055, 0.34, { paint: 0.6 });
    const iw = ww - 0.13,
      ih = hh - 0.13;
    for (const s of [-1, 1]) {
      b(s * (iw / 2 - 0.03), hh / 2, -0.05, 0.06, ih, 0.05, { paint: 1 });
      b(s * 0.03, hh / 2, -0.045, 0.05, ih, 0.05, { paint: 1 });
    }
    for (const y of [0.09, hh - 0.09]) b(0, y, -0.05, iw, 0.06, 0.05, { paint: 1 });
    const n = door ? 4 : 3;
    for (let i = 1; i < n; i++) b(0, 0.09 + ((ih - 0.06) * i) / n, -0.05, iw, 0.024, 0.03, { paint: 1 });
    if (door) b(0, 0.34, -0.055, iw - 0.05, 0.5, 0.035, { paint: 1 });
    put((p, s, q) => glass.push({ p, s, q }), 0, hh / 2, -0.06, iw, ih, 0.004);
    for (const s of [-1, 1]) put((p, s2, q) => curtain(p, s2, q), s * iw * 0.42, hh * 0.52, -0.17, iw * 0.17, ih, 0.01);
    if (!door && hh > 0.8)
      for (const s of [-1, 1]) {
        const cx = s * (ww / 2 + 0.3),
          sw = 0.52;
        for (let i = 0; i < 4; i++) b(cx + ((i - 1.5) * sw) / 4, hh / 2, 0.125, sw / 4 - 0.006, hh + 0.04, 0.026, { grain: 1, paint: 3 });
        for (const y of [0.18, hh - 0.18]) b(cx, y, 0.15, sw - 0.04, 0.075, 0.022, { paint: 3 });
      }
  };
  const curtain = (p, s, q) => {
    const n = 14,
      row = [0, 1].map((t) =>
        [...Array(n + 1)].map((_, i) => {
          const u = i / n - 0.5,
            z = 0.022 * Math.sin(i * 1.9 + p[0] * 5) * (1.2 - t * 0.5),
            v = V(u * s[0], (t - 0.5) * s[1], z),
            m = V(-0.5 * Math.cos(i * 1.9 + p[0] * 5), 0, 1).normalize();
          if (q) {
            v.applyQuaternion(q);
            m.applyQuaternion(q);
          }
          return cloth.vert({ position: v.add(V(...p)), normal: m, uv: [i / n, t] });
        }),
      );
    for (let i = 0; i < n; i++) cloth.quad(row[0][i], row[0][i + 1], row[1][i + 1], row[1][i]);
  };
  const QY = E(0, Math.PI / 2, 0),
    QN = E(0, -Math.PI / 2, 0),
    QB = E(0, Math.PI, 0),
    on =
      (o, q) =>
      (fn, x, y, z, sx, sy, sz, opt = {}) => {
        const p = V(x, y, z);
        if (q) p.applyQuaternion(q);
        fn([p.x + o[0], p.y + o[1], p.z + o[2]], [sx, sy, sz], fn.length > 2 && opt.cut !== undefined ? { ...opt, turn: q } : q);
      };
  for (const [c, ww, y, h, dr] of F) win(on([c, y, Z], null), ww, h, dr);
  for (const [c, ww, y, h] of B0) win(on([c, y, Z - 0.02], null), ww, h);
  for (const s of [-1, 1]) win(on([s * (X - 0.02), 0.9, 1.65], s > 0 ? QY : QN), 0.7, 0.6);
  for (const s of [-1, 1]) for (const [c, ww, y, h] of Sd) win(on([s * X, y, c], s > 0 ? QY : QN), ww, h);
  for (const [c, ww, y, h] of [
    [0, 0.9, 3.0, 1.1],
    [-1.9, 0.9, 5, 1.05],
    [1.9, 0.9, 5, 1.05],
  ])
    win(on([c, y, -Z], QB), ww, h);
  // balcony: beams come out of the wall, planks lie across, the rail stands on posts
  const by = 4.32,
    bz = Z + 1.25;
  for (const x of [-X + 0.2, -1.9, 0, 1.9, X - 0.2]) {
    k.beam([x, by - 0.13, Z + 0.5], [0.15, 0.19, 1.75], { shelter: 0.8 });
    if (Math.abs(x) !== 1.9) k.bar([x, by - 0.85, Z + 0.1], [x, by - 0.22, Z + 0.85], 0.11, 0.11, { shelter: 0.85 });
  }
  for (let i = 0; i < 8; i++) k.beam([0, by, Z + 0.16 + i * 0.148], [w + 0.5, 0.045, 0.142], { shelter: 0.7 });
  const rail = (a, b) => {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]),
      n = Math.round(L / 0.155),
      al = Math.abs(b[0] - a[0]) > 0.1;
    for (const [y, s] of [
      [1.02, 0.09],
      [0.16, 0.06],
    ])
      k.beam([(a[0] + b[0]) / 2, by + y, (a[1] + b[1]) / 2], al ? [L + 0.12, s, 0.1] : [0.1, s, L + 0.12], { shelter: 0.5 });
    for (let i = 0; i <= n; i++) {
      const t = i / n,
        x = lerp(a[0], b[0], t),
        z = lerp(a[1], b[1], t),
        post = i % 10 === 0 || i === n;
      k.beam([x, by + (post ? 0.55 : 0.59), z], post ? [0.11, 1.12, 0.11] : al ? [0.115, 0.82, 0.026] : [0.026, 0.82, 0.115], { shelter: 0.5, paint: 0 });
    }
  };
  rail([-X - 0.2, bz], [X + 0.2, bz]);
  rail([-X - 0.2, Z + 0.2], [-X - 0.2, bz]);
  rail([X + 0.2, Z + 0.2], [X + 0.2, bz]);
  for (const x of [-2.3, 2.3]) {
    k.beam([x, by + 0.86, bz + 0.17], [1.5, 0.2, 0.22], { shelter: 0.3 });
  } // window boxes on the rail
  // roof: purlins, rafters, boards, then slabs one by one in lapped rows
  const Lz = d + over * 2 + 0.3,
    slope = Math.hypot(1, pitch),
    run = X + over;
  for (const x of [-X, -X / 2, 0, X / 2, X]) k.beam([x, ridge - Math.abs(x) * pitch - 0.02, 0.1], [0.2, 0.24, Lz - 0.2], { shelter: 0.9 });
  for (const s of [-1, 1]) {
    const turn = E(0, 0, -s * sl);
    for (let i = 0; i <= 13; i++) {
      const z = -Lz / 2 + 0.15 + ((Lz - 0.3) * i) / 13 + 0.1;
      k.beam([(s * run) / 2, ridge - (run / 2) * pitch + 0.19, z], [run * slope, 0.15, 0.12], { turn, shelter: 0.85 });
    }
    for (let i = 0; i < 26; i++) {
      const x = ((i + 0.5) / 26) * run;
      k.beam([s * x, ridge - x * pitch + 0.285, 0.1], [(run * slope) / 26 - 0.006, 0.028, Lz], { turn, shelter: 0.9 });
    }
    k.bar([s * 0.02, ridge + 0.27, Lz / 2 + 0.12], [s * run, ridge - run * pitch + 0.27, Lz / 2 + 0.12], 0.035, 0.26, { shelter: 0.3 });
    const n = 15,
      ex = (run * slope) / n;
    for (let i = 0; i <= n; i++) {
      let z = -Lz / 2 - 0.06;
      const x = (run * slope - ex * (i - 0.15)) / slope;
      while (z < Lz / 2 + 0.2) {
        const ww = 0.3 + 0.34 * r(),
          th = 0.022 + 0.02 * r();
        if (x > 0.02)
          k.block(k.stone, [s * x, ridge - x * pitch + 0.335 + 0.014 * r(), z + ww / 2], [ex * 1.7, th, ww - 0.012], {
            turn: E((r() - 0.5) * 0.03, (r() - 0.5) * 0.05, -s * (sl - 0.055) + (r() - 0.5) * 0.02),
            cut: 0.008,
            rough: 0.012,
          });
        z += ww;
      }
    }
  }
  for (let z = -Lz / 2; z < Lz / 2 + 0.1; z += 0.5)
    k.block(k.stone, [0, ridge + 0.4, z + 0.25], [0.46, 0.05, 0.49], { cut: 0.015, rough: 0.015, turn: E(0, 0, (r() - 0.5) * 0.08) });
  // chimney, wood pile, bench
  {
    const cx = 1.5,
      cz = -1.6,
      y0 = ridge - cx * pitch - 0.2;
    for (let y = y0; y < ridge + 1.05; y += 0.17)
      for (let i = 0; i < 4; i++) {
        const a = (i * Math.PI) / 2 + ((y / 0.17) & 1 ? 0.0 : 0.0),
          o = V(0.17, 0, 0.29).applyAxisAngle(V(0, 1, 0), a);
        k.block(k.stone, [cx + o.x, y + 0.085, cz + o.z], i % 2 ? [0.32, 0.158, 0.56] : [0.56, 0.158, 0.32], { cut: 0.018, rough: 0.012 });
      }
    k.block(k.stone, [cx, ridge + 1.22, cz], [1.15, 0.06, 1.15], { cut: 0.015, rough: 0.02 });
    for (const [a, b] of [
      [0.35, 0.35],
      [-0.35, 0.35],
      [0.35, -0.35],
      [-0.35, -0.35],
    ])
      k.block(k.stone, [cx + a, ridge + 1.13, cz + b], [0.14, 0.14, 0.14], { rough: 0.01 });
  }
  for (let j = 0; j < 9; j++) {
    const n = 23 - (j % 2);
    for (let i = 0; i < n; i++) {
      const rad = 0.062 + 0.018 * r(),
        z = -Z + 0.7 + (i + (j % 2) * 0.5) * 0.142;
      k.log([X + 0.16 + 0.04 * r(), 0.1 + j * 0.128, z], [X + 0.62 + 0.06 * r(), 0.1 + j * 0.128, z + 0.02 * r()], rad, { sides: 6, shelter: 0.8, paint: 4 });
    }
  }
  for (const z of [-Z + 0.55, -Z + 3.95]) k.beam([X + 0.4, 0.62, z], [0.12, 1.35, 0.12]);
  k.beam([X + 0.4, 0.03, -Z + 2.25], [0.5, 0.05, 3.5]);
  k.beam([1.7, 0.45, Z + 0.55], [1.9, 0.06, 0.36], { shelter: 0.3 });
  for (const x of [1.0, 2.4]) k.beam([x, 0.21, Z + 0.55], [0.09, 0.44, 0.3]);
  k.size = { w, d, ridge, run, Lz, by, bz };
  k.solids.push({ x: 0, z: 0, hx: X + 0.2, hz: Z + 0.2 }, { x: X + 0.4, z: -Z + 2.25, hx: 0.35, hz: 1.8 }, { x: 1.7, z: Z + 0.55, hx: 0.95, hz: 0.2 });
  return k;
}
// Wood by age: amber where the eaves keep it dry, burnt brown in the sun, silver where rain reaches, paint on frames and shutters
export function woodMaterial(tex, land) {
  const m = new T.MeshPhysicalNodeMaterial({ metalness: 0 }),
    i = attribute('info'),
    end = varying(i.x),
    tone = varying(i.y),
    dry = varying(i.z),
    paint = varying(i.w),
    q = S.uv(),
    t = texture(tex.map, q),
    P = positionWorld,
    N = normalWorld,
    l = t.rgb.dot(vec3(0.33)).div(0.2).toVar(),
    n = nz(P.xz.add(P.y.mul(1.7)).div(2.3)).a,
    fine = nz(q.mul(vec2(0.7, 5))).b;
  const amber = vec3(0.36, 0.15, 0.048),
    burnt = vec3(0.165, 0.07, 0.03),
    silver = vec3(0.27, 0.215, 0.16),
    age = dry.add(n.sub(0.5).mul(0.3)).add(tone.sub(0.5).mul(0.3)),
    raw = mix(mix(silver, burnt, smoothstep(0.12, 0.42, age)), amber, smoothstep(0.62, 0.98, age))
      .mul(l.mul(0.75).add(0.25))
      .mul(tone.mul(0.4).add(0.8)),
    cut = mix(vec3(0.36, 0.22, 0.11), vec3(0.17, 0.12, 0.085), smoothstep(0.3, 0.7, n));
  const is = (a) => smoothstep(0.3, 0.1, paint.sub(a).abs()),
    worn = smoothstep(0.4, 0.62, fine.mul(0.6).add(n.mul(0.5))),
    white = mix(vec3(0.62, 0.58, 0.5), raw, worn.mul(0.55)),
    red = mix(vec3(0.23, 0.022, 0.014), raw, worn.mul(0.5)),
    split = mix(vec3(0.36, 0.23, 0.12), vec3(0.2, 0.15, 0.11), tone).mul(l.mul(0.6).add(0.4));
  let c = mix(mix(raw, cut, end), white, is(1));
  c = mix(c, raw.mul(1.25), is(0.6));
  c = mix(c, vec3(0.02, 0.02, 0.022), is(2));
  c = mix(c, red, is(3));
  c = mix(c, mix(split, vec3(0.42, 0.29, 0.16).mul(tone.mul(0.5).add(0.7)), end), is(4));
  const e = weathered(
      c,
      mix(float(0.82), float(0.6), is(1)),
      N.y,
      P,
      dry
        .mul(1.6)
        .min(1)
        .max(smoothstep(0.95, 0.5, N.y)),
    ),
    b = texture(tex.normal, q).xy.mul(2).sub(1),
    side = N.cross(vec3(0.01, 1, 0.02)).normalize();
  m.colorNode = e.col;
  m.roughnessNode = e.rough;
  m.specularIntensityNode = float(0.7);
  m.normalNode = cameraViewMatrix.transformDirection(
    N.add(
      side
        .mul(b.x)
        .add(vec3(0, b.y, 0))
        .mul(0.45),
    ).normalize(),
  );
  m.receivedShadowNode = land.sunLit();
  return m;
}
export function buildHouse(k, land, { at, turn, wood, rock, glow = 0.0, sky = null }) {
  const g = new T.Group();
  g.name = 'chalet';
  g.position.set(...at);
  g.rotation.y = turn;
  const add = (geo, m, name, cast = true) => {
    const o = new T.Mesh(geo, m);
    o.castShadow = cast;
    o.receiveShadow = true;
    o.name = name;
    g.add(o);
    return o;
  };
  add(k.wood.geometry(), wood, 'house wood');
  add(k.stone.geometry(), rock, 'house stone');
  if (k.cloth) {
    const cm = new T.MeshPhysicalNodeMaterial({ side: T.DoubleSide, roughness: 0.95 });
    cm.colorNode = vec3(0.3, 0.265, 0.21); // linen in a dark room: white cloth makes a window look papered over
    cm.receivedShadowNode = land.sunLit();
    add(k.cloth.geometry(), cm, 'linen');
  }
  if (k.glass?.length) {
    const box = new T.BoxGeometry(k.size.w - 0.5, k.size.by + 1.8 - 2.2, k.size.d - 0.5),
      dm = new T.MeshBasicNodeMaterial({ side: T.DoubleSide });
    dm.colorNode = vec3(0.012, 0.009, 0.007)
      .mul(U.skyE)
      .add(vec3(1.0, 0.42, 0.12).mul(glow));
    const room = new T.Mesh(box, dm);
    room.position.y = 4.15;
    room.name = 'room';
    if (glow > 0.1) {
      // at night one floor is lived in. The rest gets what comes up the stairs: a house lit in every window looks like a lantern
      const up = room.clone();
      up.material = new T.MeshBasicNodeMaterial({ side: T.DoubleSide, color: new T.Color(1, 0.42, 0.12).multiplyScalar(glow * 0.05) });
      room.scale.y = 0.45;
      room.position.y = k.size.by - 0.9;
      up.scale.y = 0.42;
      up.position.y = k.size.by + 0.85;
      const sill = new T.Mesh(new T.BoxGeometry(k.size.w - 0.16, 0.5, k.size.d - 0.16), new T.MeshBasicNodeMaterial({ color: 0x000000 })); // closes the joint between stone and wood, or a bright line runs along the wall
      sill.position.y = 2.32;
      g.add(up, sill);
    }
    g.add(room); // a dark room behind the glass: without it a window shows the inside of the far wall
    const gm = new T.MeshBasicNodeMaterial({ transparent: true }),
      pg = new T.PlaneGeometry(1, 1),
      o = new T.InstancedMesh(pg, gm, k.glass.length),
      M = new T.Matrix4();
    // old panes are never parallel: each one mirrors its own piece of the world, sky in one, trees in the next. The rest of the glass shows the room
    gm.colorNode = Fn(() => {
      const id = S.varying(S.hash(S.instanceIndex.add(3))),
        P = positionWorld,
        V = P.sub(S.cameraPosition).normalize(),
        bent = nz(P.xz.add(P.y).div(1.7)).rg.sub(0.5).mul(0.12),
        N = S.normalWorld.add(vec3(id.sub(0.5).mul(0.3).add(bent.x), S.fract(id.mul(17)).sub(0.45).mul(0.2).add(bent.y), 0)).normalize(),
        R = V.reflect(N).toVar(),
        az = S.atan(R.x, R.z),
        trees = nz(vec2(az.mul(0.9), 0.3)).b.mul(0.5).add(nz(vec2(az.mul(4), 0.7)).a.mul(0.16)).sub(0.12),
        open = smoothstep(-0.015, 0.02, R.y.sub(trees)),
        light = sky ? sky.color(vec3(R.x, R.y.abs().max(0.03), R.z).normalize(), float(1)) : U.skyE.div(Math.PI);
      return vec4(mix(vec3(0.03, 0.028, 0.012).mul(U.skyE), light, open), N.dot(V.negate()).abs().oneMinus().pow(5).mul(0.85).add(0.15));
    })();
    k.glass.forEach(({ p, s, q }, i) => {
      M.compose(V(...p), q ?? new T.Quaternion(), V(s[0], s[1], 1));
      o.setMatrixAt(i, M);
    });
    o.name = 'glass';
    o.renderOrder = 6;
    g.add(o);
  }
  g.updateMatrixWorld(true);
  g.solids = k.solids.map((s) => ({ ...s, inv: g.matrixWorld.clone().invert() }));
  return g;
}
// planks on posts that go down to the lake bed; every post is measured, none hangs
export function jetty(land, { from, dir, length = 9, width = 1.5, y = 0.42, seed = 4 }) {
  const k = new Kit(seed),
    r = k.r,
    D = V(dir[0], 0, dir[1]).normalize(),
    N = V(-D.z, 0, D.x),
    yaw = Math.atan2(D.x, D.z),
    q = E(0, yaw, 0),
    at = (l, s, h) => [from[0] + D.x * l + N.x * s, h, from[1] + D.z * l + N.z * s];
  k.feet = [];
  for (let l = 0; l < length; l += 0.158)
    k.beam(at(l, (r() - 0.5) * 0.05, y + (r() - 0.5) * 0.006), [width + (r() - 0.5) * 0.08, 0.045, 0.145], {
      turn: E(0, yaw + (r() - 0.5) * 0.02, 0),
      shelter: 0.1,
    });
  for (const s of [-1, 1]) k.beam(at(length / 2 - 0.05, s * width * 0.36, y - 0.11), [0.12, 0.16, length + 0.1], { turn: q, shelter: 0.1 });
  for (let l = 0.3; l < length + 0.3; l += 2.1)
    for (const s of [-1, 1]) {
      const p = at(Math.min(l, length - 0.15), s * (width / 2 + 0.02), 0),
        b = land.heightAt(p[0], p[2]);
      k.feet.push([p[0], p[2], b]);
      k.log([p[0], b - 0.5, p[2]], [p[0] + (r() - 0.5) * 0.05, y + 0.28 + 0.22 * r(), p[2] + (r() - 0.5) * 0.05], 0.085, { shelter: 0.1 });
    }
  return k;
}
// split rails between posts, following the ground
export function fence(land, pts, { gap = 2.5, h = 1.0, seed = 9 } = {}) {
  const k = new Kit(seed),
    r = k.r,
    P = [];
  let left = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i],
      [bx, bz] = pts[i + 1],
      L = Math.hypot(bx - ax, bz - az);
    while (left < L) {
      P.push([lerp(ax, bx, left / L), lerp(az, bz, left / L)]);
      left += gap;
    }
    left -= L;
  }
  k.feet = P.map(([x, z]) => [x, z, land.heightAt(x, z)]);
  P.forEach(([x, z], i) => {
    const y = land.heightAt(x, z),
      t = [x + (r() - 0.5) * 0.1, y + h + 0.12 * r(), z + (r() - 0.5) * 0.1];
    k.log([x, y - 0.4, z], t, 0.06 + 0.015 * r(), { sides: 7, shelter: 0.1 });
    if (!P[i + 1]) return;
    const [u, w] = P[i + 1],
      v = land.heightAt(u, w);
    for (const f of [0.42, 0.86])
      k.log(
        [x - (u - x) * 0.05, y + h * f + (r() - 0.5) * 0.08, z - (w - z) * 0.05],
        [u + (u - x) * 0.05, v + h * f + (r() - 0.5) * 0.08, w + (w - z) * 0.05],
        0.038 + 0.012 * r(),
        { sides: 6, shelter: 0.1 },
      );
  });
  return k;
}
