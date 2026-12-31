// Rock that breaks along joints. One function cuts the mountain wall (blocks of 30 m), the crag beside the path (2 m) and nothing is a noisy blob.
import { T, S, U, nz } from './air.js';
import { noise, fbm, rng, step, clamp, lerp } from './noise.js';
const { Fn, float, int, vec3, texture, positionWorld, normalWorld, attribute, cameraViewMatrix, cameraPosition, smoothstep, mix } = S;

const hash = (a, b, c) => {
  let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
// u runs along the wall, v goes up, both in meters. Long upright columns first, each broken at its own heights, then smaller joints inside. Returns meters out of the wall
export function fracture(u, v, { size = 2.4, tall = 2.2, levels = 3, depth = 0.42, lean = 0.1, seed = 0 } = {}) {
  let out = 0,
    crack = 0,
    w = size,
    a = depth * size;
  for (let L = 0; L < levels; L++) {
    const q = lean * (L % 2 ? -2.2 : 1),
      x = u + v * q + w * 0.55 * noise(u / (w * 2.1) + L * 9 + seed, v / (w * 5)),
      y = v + w * 0.5 * noise(u / (w * 1.3) + 4, v / (w * 2.6) + L * 7 + seed);
    const c = Math.floor(x / w),
      fx = x / w - c,
      h = w * tall * (0.6 + 0.9 * hash(c, L, seed + 1)),
      o = hash(c, L, seed + 2) * 9,
      r = Math.floor(y / h + o),
      fy = y / h + o - r;
    const h1 = hash(c, r, seed + L * 31),
      h2 = hash(c, r, seed + L * 31 + 5),
      h3 = hash(c, r, seed + L * 31 + 9);
    out += a * (h1 - 0.5 + (h2 - 0.5) * (fx - 0.5) * 1.1 + (h3 - 0.62) * (fy - 0.5) * 0.9); // each block sits at its own depth and is tilted its own way
    const e = Math.min(fx, 1 - fx) * w,
      f = Math.min(fy, 1 - fy) * h,
      g = Math.max(Math.exp(-e / (w * 0.035)), 0.7 * Math.exp(-f / (w * 0.035)));
    out -= a * 0.34 * g;
    crack = Math.max(crack, g * (1 - L * 0.22));
    w *= 0.37;
    a *= 0.4;
  }
  return { out, crack };
}
// a wall that follows a base line on the ground: buttresses, ledges, blocks. top(t) is its height along the line, t from 0 to 1
export function crag({ line, top, ground, cell = 0.12, lean = 0.16, size = 2.1, seed = 3, bury = 1.2 }) {
  // a joint needs four mesh cells across it, or it turns into saw teeth
  let levels = 1;
  while (size * 0.37 ** levels > cell * 4) levels++;
  const seg = line.slice(1).map((p, i) => Math.hypot(p[0] - line[i][0], p[1] - line[i][1])),
    L = seg.reduce((a, b) => a + b, 0),
    curve = new T.CatmullRomCurve3(line.map(([x, z]) => new T.Vector3(x, 0, z)));
  const hi = Math.max(...Array.from({ length: 20 }, (_, i) => top(i / 19))),
    nu = Math.round(L / cell),
    nv = Math.round((hi + bury + 2.5) / cell),
    P = new Float32Array((nu + 1) * (nv + 1) * 3),
    C = new Float32Array((nu + 1) * (nv + 1)),
    I = [];
  const p = new T.Vector3(),
    t = new T.Vector3(),
    foot = new Float32Array(nu + 1);
  let k = 0;
  for (let i = 0; i <= nu; i++) {
    curve.getPointAt(i / nu, p);
    curve.getTangentAt(i / nu, t);
    foot[i] = Math.min(...[1, 2, 3.2, 4.5].map((d) => ground(p.x - t.z * d, p.z + t.x * d)));
  } // the foot is measured in front of the wall: a sample that lands on the slope behind it makes a zigzag
  for (let j = 0; j <= nv; j++)
    for (let i = 0; i <= nu; i++) {
      const s = i / nu,
        u = s * L;
      curve.getPointAt(s, p);
      curve.getTangentAt(s, t);
      const nx = -t.z,
        nzz = t.x,
        H = Math.max(0.05, top(s)),
        y0 = foot[i] - bury,
        v = Math.min((j / nv) * (hi + bury + 2.5), H + bury + 2.4);
      const over = Math.max(0, v - H - bury),
        pillar = 1.9 * (1 - Math.abs(noise(u / 7.5 + seed, v / 40)) * 2.4) + 0.9 * noise(u / 3.1, v / 16 + seed),
        rows = v / 3.7 + 0.55 * noise(u / 9, seed + 3),
        shelf = Math.floor(rows) + step(0.0, 0.16, rows % 1);
      const f = fracture(u, v, { size, seed, levels }),
        end = step(0, 0.07, s) * step(1, 0.93, s),
        out = (f.out + pillar - shelf * lean * 3.7 + 0.1 * fbm(u * 1.7, v * 1.7, 3)) * end - (1 - end) * 1.6 - over * over * 0.55 - over * 1.4;
      P[k * 3] = p.x + nx * out;
      P[k * 3 + 1] = y0 + v - over * 0.72;
      P[k * 3 + 2] = p.z + nzz * out;
      C[k] = f.crack;
      k++;
    }
  for (let j = 0; j < nv; j++)
    for (let i = 0; i < nu; i++) {
      const a = j * (nu + 1) + i,
        b = a + 1,
        c = a + nu + 1,
        d = c + 1;
      I.push(a, b, c, b, d, c);
    }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(P, 3));
  g.setAttribute('crack', new T.BufferAttribute(C, 1));
  g.setIndex(I);
  g.computeVertexNormals();
  return g;
}
// a boulder is a ball cut by planes, then chipped. Level 4 = 5,120 triangles, 3 = 1,280, 2 = 320
export function boulder(seed, detail = 4, { flat = 0.72 } = {}) {
  const r = rng(seed * 97 + 5),
    n = [20, 80, 320, 1280, 5120, 20480][detail],
    ico = new T.IcosahedronGeometry(1, Math.round(Math.sqrt(n / 20)) - 1),
    p = ico.attributes.position,
    d = new T.Vector3(),
    C = new Float32Array(p.count);
  const joint = [0, 1, 2].map((i) => new T.Vector3(+(i === 0), +(i === 1), +(i === 2)).applyEuler(new T.Euler(r() * 0.7, r() * 3, r() * 0.7))),
    cuts = []; // rock splits along three families of planes, not at random
  for (let i = 0; i < 15; i++) {
    const v = joint[i % 3]
      .clone()
      .multiplyScalar(i % 6 < 3 ? 1 : -1)
      .add(new T.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(i < 6 ? 0.25 : 1.5))
      .normalize();
    cuts.push([v, i < 6 ? 0.6 + r() * 0.2 : 0.74 + r() * 0.18]);
  }
  cuts.push([new T.Vector3(r() - 0.5, 0.35 + r() * 0.5, r() - 0.5).normalize(), 0.5 + r() * 0.12]); // one corner has broken off
  for (let i = 0; i < p.count; i++) {
    d.fromBufferAttribute(p, i).normalize();
    let k = 1,
      near = 9;
    for (const [v, o] of cuts) {
      const c = d.dot(v);
      if (c > 0.05) {
        const q = o / c;
        if (q < k) {
          near = k - q;
          k = q;
        } else near = Math.min(near, q - k);
      }
    }
    const wear = Math.exp(-near * 40);
    k *=
      1 -
      0.035 * wear +
      0.055 * noise(d.x * 2.1 + seed, d.y * 2.1 + d.z * 1.7) +
      0.03 * noise(d.x * 7 + d.y * 4, d.z * 7 - d.y * 5 + seed) +
      0.014 * noise(d.x * 21 + d.y * 13, d.z * 21 + seed); // edges are worn, faces are rough
    p.setXYZ(i, d.x * k, d.y * k * flat, d.z * k);
    C[i] = 0;
  }
  ico.deleteAttribute('uv');
  ico.setAttribute('crack', new T.BufferAttribute(C, 1));
  return weld(ico);
}
function weld(g) {
  // icosphere faces share no vertices: average the normals by position
  const p = g.attributes.position,
    m = new Map(),
    id = [],
    P = [],
    C = [];
  for (let i = 0; i < p.count; i++) {
    const k = `${Math.round(p.getX(i) * 2e4)},${Math.round(p.getY(i) * 2e4)},${Math.round(p.getZ(i) * 2e4)}`;
    let q = m.get(k);
    if (q === undefined) {
      q = P.length / 3;
      m.set(k, q);
      P.push(p.getX(i), p.getY(i), p.getZ(i));
      C.push(0);
    }
    id.push(q);
  }
  const o = new T.BufferGeometry();
  o.setAttribute('position', new T.Float32BufferAttribute(P, 3));
  o.setAttribute('crack', new T.Float32BufferAttribute(C, 1));
  o.setIndex(id);
  o.computeVertexNormals();
  return o;
}

// ---- the look of rock, shared by the ground, the walls and the boulders. N is the geometric normal in world space
export const tri = (tex, layer, P, N, scale, blend = 4) => {
  // one texture along each axis, no UVs, no stretching on a cliff
  const w = N.abs().sub(0.15).max(0).pow(blend).toVar();
  w.divAssign(w.x.add(w.y).add(w.z).max(1e-4));
  const q = P.div(scale),
    A = (uv) => texture(tex.albedo, uv).depth(int(layer)),
    B = (uv) => texture(tex.normal, uv).depth(int(layer));
  const col = A(q.zy).mul(w.x).add(A(q.xz).mul(w.y)).add(A(q.xy).mul(w.z)),
    bx = B(q.zy),
    by = B(q.xz),
    bz = B(q.xy),
    n = (b) => b.xy.mul(2).sub(1);
  const dn = vec3(0, n(bx).y, n(bx).x)
      .mul(w.x)
      .add(vec3(n(by).x, 0, n(by).y.negate()).mul(w.y))
      .add(vec3(n(bz).x, n(bz).y, 0).mul(w.z)),
    r = bx.z.mul(w.x).add(by.z.mul(w.y)).add(bz.z.mul(w.z));
  return { col, dn, r };
};
// crack: 0 to 1 in the joints. seep: strength of the dark water streaks that mark every real wall. Returns color, normal, roughness
export const rockSurface = (tex, P, N, crack, seep, big, fine = 3.4, bump = 0.75, spots = 0) =>
  Fn(() => {
    const near = tri(tex, tex.rock, P, N, float(fine)),
      far = tri(tex, tex.rock, P.add(17), N, float(23).mul(big)),
      dist = P.distance(cameraPosition),
      k = fine > 9 ? float(0.4) : smoothstep(12, 90, dist);
    const n1 = nz(P.xz.div(29).add(P.y.div(41))).a,
      n2 = nz(P.xz.add(P.y.mul(0.7)).div(4.3)).a,
      streak = nz(S.vec2(P.x.add(P.z).div(big.mul(9)), P.y.div(big.mul(130))))
        .a.mul(0.6)
        .add(nz(S.vec2(P.x.sub(P.z).div(big.mul(3.1)), P.y.div(big.mul(60)))).b.mul(0.4));
    const grain = mix(near.col.rgb, far.col.rgb, k.mul(0.65).add(0.2)),
      base = grain
        .mul(vec3(0.6, 0.505, 0.405))
        .mul(n1.mul(0.6).add(0.66))
        .mul(fine > 9 ? 0.66 : 1)
        .toVar();
    base.assign(mix(base, base.mul(vec3(1.18, 0.93, 0.7)), smoothstep(0.52, 0.72, n2).mul(0.55))); // iron stain
    base.mulAssign(
      smoothstep(0.5, 0.64, streak)
        .mul(seep)
        .mul(smoothstep(0.75, 0.35, N.y))
        .mul(0.55)
        .oneMinus(),
    );
    base.mulAssign(crack.mul(0.62).oneMinus());
    const lichen = smoothstep(0.54, 0.66, nz(P.xz.add(P.y).div(1.9)).b.mul(0.55).add(n2.mul(0.5)))
        .mul(smoothstep(-0.2, 0.55, N.y))
        .mul(smoothstep(160, 20, dist)),
      green = nz(P.zy.add(P.x).div(0.83)).b;
    base.assign(mix(base, mix(vec3(0.3, 0.3, 0.23), vec3(0.27, 0.28, 0.09), smoothstep(0.45, 0.6, green)), lichen.mul(0.62)));
    if (spots) {
      // crust lichen: round pale spots and a few yellow-green ones, sharp edged, on every side that sees the sky
      const a = nz(P.xz.add(P.y.mul(0.8)).div(0.62)).b,
        b = nz(P.zy.add(P.x.mul(0.6)).div(0.41)).a,
        big2 = nz(P.xz.add(P.y).div(2.9)).a.sub(0.5).mul(0.3),
        k1 = smoothstep(0.53, 0.57, a.add(big2)).mul(smoothstep(-0.35, 0.25, N.y)),
        k2 = smoothstep(0.58, 0.62, b.sub(big2)).mul(smoothstep(-0.1, 0.4, N.y));
      base.assign(mix(base, vec3(0.4, 0.4, 0.34).mul(grain.x.mul(0.8).add(0.6)), k1.mul(0.7 * spots)));
      base.assign(mix(base, vec3(0.34, 0.33, 0.07).mul(grain.x.mul(0.8).add(0.6)), k2.mul(0.75 * spots)));
    }
    const n = N.add(near.dn.mul(k.oneMinus()).mul(bump)).add(far.dn.mul(0.75)).normalize();
    return S.mat3(base, n, vec3(mix(near.r, far.r, k).clamp(0.55, 0.98), 0, 0));
  })();
// snow and rain fall on everything the same way: call it last in every material
export const weathered = (col, rough, up, P, shelter = float(0)) => {
  const n = nz(P.xz.div(3.1)).a,
    s = smoothstep(0.02, 0.22, U.snow.mul(1.35).add(n.sub(0.5).mul(0.5)).add(up.sub(1).mul(1.1)).sub(shelter))
      .mul(S.step(0.001, U.snow))
      .toVar(),
    w = U.wet.mul(up.mul(0.4).add(0.6)).mul(shelter.oneMinus().max(0));
  return { col: mix(col.mul(w.mul(0.48).oneMinus()), vec3(0.8, 0.83, 0.88), s), rough: mix(mix(rough, float(0.25), w.mul(0.7)), float(0.75), s), snow: s };
};
export function rockMaterial(tex, { seep = 0, big = 1, wetLine = null, land = null, sharp = 0, tone = null, warm = [1, 1, 1], bump = 0.75, spots = 0 } = {}) {
  const m = new T.MeshStandardNodeMaterial({ metalness: 0 }),
    P = positionWorld,
    N = sharp
      ? normalWorld
          .mul(1 - sharp)
          .add(P.dFdx().cross(P.dFdy()).normalize().mul(sharp))
          .normalize()
      : normalWorld,
    R = rockSurface(tex, P, N, attribute('crack'), float(seep), float(big), 3.4, bump, spots).toVar(),
    up = N.y;
  let c = R[0].mul(vec3(...warm)),
    rough = R[2].x,
    ao = attribute('crack').mul(0.7).oneMinus();
  if (land)
    ao = ao.mul(
      smoothstep(-0.12, 0.5, P.y.sub(land.height(P.xz)))
        .mul(0.65)
        .add(0.35),
    ); // contact shade where stone meets soil
  if (land && spots) {
    const foot = P.y.sub(land.height(P.xz)).add(nz(P.xz.div(0.9)).a.sub(0.5).mul(0.22));
    c = mix(c, mix(vec3(0.045, 0.036, 0.02), vec3(0.1, 0.11, 0.03), nz(P.xz.div(0.5)).b), smoothstep(0.13, 0.02, foot).mul(S.step(0.05, P.y)));
  } // soil and moss climb the foot of a stone that has lain there for centuries
  if (tone) c = c.mul(tone);
  if (wetLine !== null) {
    const y = (land?.above?.(P) ?? P.y).sub(wetLine),
      k = smoothstep(0.22, 0.04, y.add(nz(P.xz.div(1.7)).a.sub(0.5).mul(0.12)));
    c = c.mul(mix(1, 0.42, k));
    rough = mix(rough, float(0.18), k.mul(smoothstep(-0.03, 0.01, y))); // under water a stone has no shine: with it, it mirrors a sky it cannot see and turns pale blue
  }
  const turf = smoothstep(0.8, 0.93, up.add(nz(P.xz.div(2.3)).a.sub(0.5).mul(0.3))).mul(seep),
    g = mix(vec3(0.2, 0.15, 0.06), vec3(0.11, 0.12, 0.035), nz(P.xz.div(5)).r);
  c = mix(c, g, turf.mul(0.85)); // grass holds on every ledge
  const e = weathered(c, rough, up, P);
  m.colorNode = e.col.mul(ao.mul(0.35).add(0.65));
  m.roughnessNode = e.rough;
  m.aoNode = ao;
  m.normalNode = cameraViewMatrix.transformDirection(R[1]);
  if (land) m.receivedShadowNode = land.sunLit();
  return m;
}
