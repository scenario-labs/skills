// Autumn meadow: real blades that grow in tussocks, seed stalks above them, and red shrubs with real leaves.
// The CPU lists the 4 m tiles in view, one draw per level of detail reads that list, the vertex stage builds each blade: no compute, no buffer per blade, same code on both backends.
import { T, S, U, nz, wind } from './air.js';
import { rng, noise, clamp, lerp } from './noise.js';
import { throughLight, Builder, send, watch } from './leaf.js';
import { weathered } from './rock.js';
import { meadow } from './land.js';
const {
  Fn,
  float,
  int,
  uint,
  vec2,
  vec3,
  vec4,
  uniformArray,
  instanceIndex,
  attribute,
  cameraPosition,
  cameraViewMatrix,
  positionWorld,
  smoothstep,
  mix,
  hash,
  varying,
} = S;
const TS = 4,
  LEVELS = [
    { far: 7, seg: 7 },
    { far: 15, seg: 5 },
    { far: 32, seg: 3 },
    { far: 68, seg: 2 },
    { far: 140, seg: 1 },
  ],
  CAP = 1000,
  EYE = 6;
const blade = (seg) => {
  const P = [],
    I = [];
  for (let i = 0; i < seg; i++) P.push(-1, i / seg, 0, 1, i / seg, 0);
  P.push(0, 1, 0);
  for (let i = 0; i < seg - 1; i++) {
    const a = i * 2;
    I.push(a, a + 1, a + 2, a + 2, a + 1, a + 3);
  }
  const a = (seg - 1) * 2;
  I.push(a, a + 1, a + 2);
  const g = new T.InstancedBufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
  g.setIndex(I);
  return g;
};
const list = (n) =>
  uniformArray(
    Array.from({ length: n }, () => new T.Vector4()),
    'vec4',
  );
// centers of tussocks, one per cell. A plain jittered grid shows rows from above and under snow: this one is turned, bent by a slow noise and staggered. Returns center and two random numbers
const tussock = Fn(([p, cell]) => {
  const bend = nz(p.div(11), 0).rg.sub(0.5).mul(cell.mul(3.2)),
    w = p.add(bend),
    q = vec2(w.x.mul(0.829).add(w.y.mul(0.559)), w.y.mul(0.829).sub(w.x.mul(0.559)))
      .div(cell)
      .toVar();
  q.x.addAssign(hash(uint(q.y.floor().add(4096))).mul(7));
  const c = q.floor().toVar(),
    k = uint(c.x.add(4096))
      .mul(uint(8191))
      .add(uint(c.y.add(4096)))
      .toVar(),
    a = hash(k).toVar(),
    b = hash(k.add(uint(77777)));
  const o = q.fract().sub(vec2(a, b).mul(0.86).add(0.07)).mul(cell).toVar();
  return vec4(p.sub(vec2(o.x.mul(0.829).sub(o.y.mul(0.559)), o.x.mul(0.559).add(o.y.mul(0.829)))), hash(k.add(uint(31337))), a);
}).setLayout({
  name: 'tussock',
  type: 'vec4',
  inputs: [
    { name: 'p', type: 'vec2' },
    { name: 'cell', type: 'float' },
  ],
});

export function makeGrass(
  land,
  { density = 420, height = 0.36, cell = 0.46, bunch = 0.62, stalks = 5, width = 0.0034, pixel = 0.00058, mask = 0, tint = land.place.tone ?? meadow, dry = 1 } = {},
) {
  const g = new T.Group();
  g.name = 'grass';
  const share = (d) => Math.min(1, (EYE / Math.max(EYE, d)) ** 1.42),
    sets = []; // the share of blades kept at a distance falls smoothly: no ring of missing grass
  const alive = (root, h) => smoothstep(0.28, 0.6, land.mapB(root).level(0).element(mask).sub(h.mul(0.3)));
  LEVELS.forEach((L, li) => {
    const near = li ? LEVELS[li - 1].far : 0,
      per = Math.ceil(density * TS * TS * share(near)),
      tiles = list(CAP),
      geo = blade(L.seg),
      m = new T.MeshPhysicalNodeMaterial({ metalness: 0, side: T.DoubleSide }),
      v = (n) => varying(n, 'g' + li + v.n++);
    v.n = 0;
    const vN = v(vec3(0)),
      vC = v(vec3(0)),
      vT = v(vec4(0)),
      vR = v(vec2(0));
    m.positionNode = Fn(() => {
      const id = instanceIndex.mod(uint(per)).toVar(),
        tile = tiles.element(int(instanceIndex.div(uint(per)))).toVar(),
        sd = id.add(uint(tile.z)).toVar(),
        h1 = hash(sd).toVar(),
        h2 = hash(sd.add(uint(7919))).toVar(),
        h3 = hash(sd.add(uint(15485863))).toVar(),
        h4 = hash(sd.add(uint(32452843))).toVar(),
        h5 = hash(sd.add(uint(49979687))).toVar();
      const free = tile.xy.add(vec2(h1, h2).mul(TS)).toVar(),
        tu = tussock(free, cell).toVar(),
        out = free.sub(tu.xy).toVar(),
        own = S.step(h5, bunch).toVar(),
        big = tu.z.mul(1.25).add(0.16).toVar(),
        root = mix(free, tu.xy.add(out.mul(0.34)), own).toVar(),
        t = attribute('position').y,
        side = attribute('position').x; // most blades belong to a tussock and lean away from its heart, the rest is short turf
      const d = root.distance(cameraPosition.xz).toVar(),
        sh = float(EYE).div(d.max(EYE)).pow(1.42),
        rank = float(id)
          .add(0.5)
          .div(density * TS * TS),
        fade = sh.sub(rank).div(sh.mul(0.22)).saturate().toVar(),
        patch = nz(root.div(13.7), 0).a.toVar(); // a blade shrinks away before it is dropped
      const H = float(height)
          .mul(mix(h3.mul(0.35).add(0.18), big.mul(h3.mul(0.6).add(0.62)), own))
          .mul(patch.mul(1.3).add(0.35))
          .mul(alive(mix(root, tu.xy, own), h4.mul(own.oneMinus())))
          .mul(S.step(0.27, land.mapB(root).level(0).element(mask)))
          .mul(fade)
          .toVar(),
        dead = S.step(0.68, h4).toVar();
      const a = h3.mul(40).toVar(),
        f = mix(
          vec2(S.cos(a), S.sin(a)),
          out
            .normalize()
            .add(vec2(S.cos(a), S.sin(a)).mul(0.45))
            .normalize(),
          own,
        ).toVar(),
        lean = H.mul(mix(h2.mul(0.5).add(0.16), out.length().div(cell).mul(1.05).add(h2.mul(0.45)), own))
          .mul(dead.mul(0.65).add(1))
          .min(H.mul(1.25))
          .toVar();
      const w = wind(root, 0).div(9).toVar(),
        bob = S.sin(U.time.mul(h1.mul(1.4).add(2.6)).add(h3.mul(6.28)).add(t.mul(1.6)))
          .mul(w)
          .mul(0.16),
        push = U.windDir.mul(w.mul(0.62).add(bob)).mul(H).mul(U.snow.mul(-0.7).add(1)).toVar(),
        sag = lean
          .mul(lean)
          .div(H.max(0.01))
          .mul(0.55)
          .add(U.snow.add(U.wet.mul(0.35)).mul(H).mul(0.3))
          .toVar(); // snow and rain weigh the tips down
      const p1 = vec3(push.x.mul(0.12), H.mul(0.45), push.y.mul(0.12)).toVar(),
        p2 = vec3(f.x.mul(lean).mul(0.35).add(push.x.mul(0.5)), H.mul(0.86), f.y.mul(lean).mul(0.35).add(push.y.mul(0.5))).toVar(),
        p3 = vec3(f.x.mul(lean).add(push.x), H.sub(sag).sub(push.length().mul(0.38)).max(H.mul(0.12)), f.y.mul(lean).add(push.y)).toVar();
      const u = t.oneMinus(),
        c = p1
          .mul(u.mul(u).mul(t).mul(3))
          .add(p2.mul(u.mul(t).mul(t).mul(3)))
          .add(p3.mul(t.mul(t).mul(t)))
          .toVar(),
        tg = p1
          .mul(u.mul(u))
          .mul(3)
          .add(p2.sub(p1).mul(u.mul(t).mul(6)))
          .add(p3.sub(p2).mul(t.mul(t).mul(3)))
          .add(vec3(0, 1e-4, 0))
          .normalize()
          .toVar();
      const P = vec3(root.x, land.height(root).sub(0.02), root.y).add(c).toVar(),
        V = cameraPosition.sub(P).normalize().toVar(),
        s0 = vec3(f.y.negate(), 0, f.x).toVar(),
        nb = s0.cross(tg).normalize().toVar(),
        face = S.sign(nb.dot(V)).toVar();
      nb.mulAssign(face);
      const wd = float(width).mul(h3.mul(0.7).add(0.65)).mul(sh.max(0.02).pow(-0.42)),
        sv = mix(
          tg
            .cross(V)
            .normalize()
            .mul(S.sign(tg.cross(V).dot(s0))),
          s0,
          nb.dot(V).abs().mul(1.4).saturate(),
        ).normalize(); // seen on edge a blade turns a little; far away it never gets thinner than a pixel
      P.addAssign(
        sv
          .mul(side)
          .mul(wd.max(P.distance(cameraPosition).mul(pixel)))
          .mul(t.mul(t).mul(0.6).oneMinus())
          .mul(S.step(0.004, H)),
      );
      const up = land.normal(land.mapA(root).level(0));
      vN.assign(
        nb
          .add(s0.mul(side.mul(0.55).mul(face)))
          .normalize()
          .mul(0.62)
          .add(up.mul(mix(0.5, 1.6, smoothstep(12, 90, d))))
          .normalize(),
      );
      vT.assign(vec4(t, own, out.length().div(cell), h4));
      vR.assign(root);
      const base = tint(root).toVar(),
        straw = vec3(0.46, 0.34, 0.165),
        rust = vec3(0.33, 0.15, 0.038),
        live = mix(base.mul(vec3(1.06, 1.02, 0.74)), rust, smoothstep(0.45, 0.9, tu.w.mul(0.55).add(patch.mul(0.55))).mul(dry)); // dry: straw and rust, 1 in autumn, 0.2 in June
      vC.assign(mix(live, straw, dead.mul(0.6).add(t.mul(t).mul(0.42)).mul(dry)).mul(h1.mul(0.4).add(0.8)));
      return P;
    })();
    const dist = positionWorld.distance(cameraPosition),
      t = vT.x,
      hide = mix(
        mix(float(0.14), float(0.68), smoothstep(5, 55, dist)),
        1,
        t
          .mul(mix(float(1), float(1.4), vT.z))
          .saturate()
          .pow(0.85),
      ),
      soil = tint(vR).mul(vec3(0.62, 0.52, 0.42)),
      col = mix(soil, vC, smoothstep(-0.02, 0.5, t)); // the foot of a tussock sees no sky
    const lit = throughLight(vN.normalize(), col.mul(hide.mul(0.55).add(0.45)), vec3(1.1, 1.12, 0.62)),
      e = weathered(lit.color, float(0.75), t.mul(0.8).add(0.1), positionWorld, float(0.32));
    m.colorNode = e.col;
    m.normalNode = cameraViewMatrix.transformDirection(lit.normal);
    m.aoNode = hide;
    m.roughnessNode = mix(float(0.8), float(0.42), U.wet);
    m.specularIntensityNode = mix(float(0.35), float(1), U.wet).mul(smoothstep(60, 8, dist));
    m.receivedShadowNode = Fn(([s]) => s.mul(land.sunVis(vR)).mul(mix(hide, float(1), 0.35)));
    const mesh = new T.Mesh(geo, m);
    mesh.frustumCulled = false;
    mesh.receiveShadow = true;
    mesh.name = 'grass' + li;
    g.add(mesh);
    sets.push({ L, per, tiles, geo, mesh, n: 0 });
  });

  // seed stalks: a thin stem and a loose head of twelve small ears, only where the eye can tell
  let st = null;
  if (stalks) {
    const B = new Builder({ position: 3, part: 2 }),
      q = (a, b, c, d, k) => B.quad(...[a, b, c, d].map((p) => B.vert({ position: p, part: k })));
    for (const [x, z] of [
      [1, 0],
      [0, 1],
    ])
      q([-0.0011 * x, 0, -0.0011 * z], [0.0011 * x, 0, 0.0011 * z], [0.0006 * x, 1, 0.0006 * z], [-0.0006 * x, 1, -0.0006 * z], [0, 0]);
    const r = rng(5);
    for (let i = 0; i < 14; i++) {
      const a = i * 2.4,
        y = 0.74 + (0.26 * i) / 14,
        l = 0.035 * (1.15 - i / 16),
        c = Math.cos(a),
        s = Math.sin(a),
        e = [c * l, y + 0.012 - l * 0.25, s * l],
        w = 0.0045;
      q([0, y, 0], [c * l * 0.5 - s * w, y + 0.01, s * l * 0.5 + c * w], e, [c * l * 0.5 + s * w, y + 0.008, s * l * 0.5 - c * w], [1, r()]);
    }
    const geo = B.geometry(T.InstancedBufferGeometry),
      per = Math.round(stalks * TS * TS),
      tiles = list(240),
      m = new T.MeshPhysicalNodeMaterial({ side: T.DoubleSide, roughness: 0.85 }),
      vP = varying(vec2(0), 'sP'),
      vR = varying(vec3(0), 'sR');
    m.specularIntensity = 0.3;
    m.positionNode = Fn(() => {
      const id = instanceIndex.mod(uint(per)),
        tile = tiles.element(int(instanceIndex.div(uint(per)))),
        sd = id.add(uint(tile.z)).add(uint(99991)).toVar(),
        h1 = hash(sd).toVar(),
        h2 = hash(sd.add(uint(7919))).toVar(),
        h3 = hash(sd.add(uint(15485863))).toVar(),
        free = tile.xy.add(vec2(h1, h2).mul(TS)),
        tu = tussock(free, cell).toVar(),
        root = tu.xy.add(free.sub(tu.xy).mul(0.25)).toVar(),
        d = root.distance(cameraPosition.xz),
        H = float(height)
          .mul(h3.mul(0.7).add(1.35))
          .mul(nz(root.div(13.7), 0).a.mul(1.1).add(0.5))
          .mul(alive(tu.xy, float(0.3)))
          .mul(S.step(0.35, tu.z))
          .mul(smoothstep(30, 20, d))
          .toVar(),
        p = attribute('position').toVar(),
        t = p.y,
        a = h1.mul(6.283),
        w = wind(root, 0).div(9),
        f = vec2(S.cos(h3.mul(33)), S.sin(h3.mul(33))),
        push = U.windDir
          .mul(
            w.mul(0.55).add(
              S.sin(U.time.mul(h2.add(1.8)).add(h3.mul(6.28)))
                .mul(w)
                .mul(0.2),
            ),
          )
          .add(f.mul(0.16))
          .mul(H);
      vP.assign(attribute('part'));
      vR.assign(vec3(root.x, t, root.y));
      const k = S.step(0.01, H).mul(d.mul(0.05).add(1)),
        x = vec3(
          p.x
            .mul(S.cos(a))
            .sub(p.z.mul(S.sin(a)))
            .mul(k),
          t.mul(H),
          p.x
            .mul(S.sin(a))
            .add(p.z.mul(S.cos(a)))
            .mul(k),
        );
      return vec3(root.x, land.height(root), root.y)
        .add(x)
        .add(vec3(push.x, push.length().mul(-0.25), push.y).mul(t.mul(t)));
    })();
    const L = throughLight(
      vec3(0, 1, 0).add(positionWorld.sub(cameraPosition).normalize().mul(-0.5)).normalize(),
      mix(vec3(0.3, 0.2, 0.085), vec3(0.42, 0.27, 0.12), vP.x).mul(vP.y.mul(0.4).add(0.8)),
      vec3(1.2, 1.1, 0.8),
    );
    m.colorNode = weathered(L.color, float(0.8), vP.x.mul(0.5), positionWorld, float(0.1)).col;
    m.normalNode = cameraViewMatrix.transformDirection(L.normal);
    m.receivedShadowNode = Fn(([s]) => s.mul(land.sunVis(vR.xz)));
    const mesh = new T.Mesh(geo, m);
    mesh.frustumCulled = false;
    mesh.receiveShadow = true;
    mesh.name = 'stalks';
    g.add(mesh);
    st = { geo, mesh, tiles, per };
  }

  const fr = new T.Frustum(),
    pm = new T.Matrix4(),
    box = new T.Box3(),
    lens = new T.Vector3(),
    far = LEVELS.at(-1).far;
  const moved = watch();
  g.update = (cam) => {
    if (!moved(cam)) return;
    pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    fr.setFromProjectionMatrix(pm, cam.coordinateSystem, cam.reversedDepth);
    for (const s of sets) s.n = 0;
    cam.getWorldPosition(lens); // cam.position is local: wrong when the camera rides on something
    const cx = lens.x,
      cz = lens.z,
      i0 = Math.floor((cx - far) / TS),
      i1 = Math.floor((cx + far) / TS),
      j0 = Math.floor((cz - far) / TS),
      j1 = Math.floor((cz + far) / TS);
    for (let j = j0; j <= j1; j++)
      for (let i = i0; i <= i1; i++) {
        const x = i * TS,
          z = j * TS,
          d = Math.hypot(Math.max(x - cx, 0, cx - x - TS), Math.max(z - cz, 0, cz - z - TS));
        if (d > far || Math.hypot(x + 2 - land.cx, z + 2 - land.cz) > land.R - 3) continue;
        let m = 0;
        for (let b = 0; b <= 4; b += 2) for (let a = 0; a <= 4; a += 2) m = Math.max(m, land.mask(mask, x + a, z + b));
        if (m < 0.27) continue;
        const y = land.heightAt(x + 2, z + 2);
        box.min.set(x - 0.4, y - 2, z - 0.4);
        box.max.set(x + TS + 0.4, y + 2.6, z + TS + 0.4);
        if (!fr.intersectsBox(box)) continue;
        const s = sets[LEVELS.findIndex((l) => d <= l.far)];
        if (s.n < CAP) s.tiles.array[s.n++].set(x, z, ((i + 512) * 73856 + (j + 512) * 135443) % 4000000, 0);
      }
    if (st) {
      let k = 0;
      for (const s of sets.slice(0, 3)) for (let i = 0; i < s.n && k < 240; i++) st.tiles.array[k++].copy(s.tiles.array[i]);
      st.geo.instanceCount = k * st.per;
      st.mesh.visible = k > 0;
    }
    let n = 0,
      tr = 0;
    for (const s of sets) {
      s.geo.instanceCount = s.n * s.per;
      s.mesh.visible = s.n > 0;
      n += s.n * s.per;
      tr += s.n * s.per * (s.L.seg * 2 - 1);
    }
    g.stats = { blades: n, triangles: tr };
  };
  return g;
}

// A low shrub: woody shoots that fan out from the foot, small leaves in two rows along each. Two versions, the light one has a fifth of the leaves, five times larger
function shrub(seed, light) {
  const r = rng(seed),
    B = new Builder({ position: 3, normal: 3, info: 3 }),
    n = light ? 30 : 58,
    V = (x, y, z) => new T.Vector3(x, y, z),
    C = V(0, -0.25, 0);
  for (let i = 0; i < n; i++) {
    const a = r() * 6.283,
      tilt = 0.15 + 1.15 * Math.sqrt(r()),
      L = (0.3 + 0.34 * r()) * (1.12 - tilt * 0.28),
      d = V(Math.cos(a) * Math.sin(tilt), Math.cos(tilt), Math.sin(a) * Math.sin(tilt)),
      o = V(Math.cos(a) * 0.1 * r(), 0, Math.sin(a) * 0.1 * r()),
      at = (t) =>
        o
          .clone()
          .addScaledVector(d, L * t)
          .add(V(0, 0.06 * t * t, 0)),
      h = r();
    const side = V(-d.z, 0, d.x).normalize().multiplyScalar(0.0018),
      stem = (p, w, t) => B.vert({ position: p.clone().addScaledVector(side, w), normal: V(0, 1, 0), info: [0, t, h] });
    if (!light) B.quad(stem(at(0), -1, 0), stem(at(0), 1, 0), stem(at(1), 0.5, 1), stem(at(1), -0.5, 1));
    const m = light ? 5 : 15;
    for (let k = 0; k < m; k++) {
      const t = 0.22 + (0.78 * (k + 0.6 * r())) / m,
        p = at(t),
        b = a + (k % 2 ? 1 : -1) * (0.9 + 0.7 * r()),
        e = V(Math.cos(b), 0.35 + 0.5 * r(), Math.sin(b))
          .addScaledVector(d, 0.5)
          .normalize(),
        l = (light ? 0.06 : 0.028) * (0.75 + 0.55 * r()),
        s = e
          .clone()
          .cross(V(r() - 0.5, 1, r() - 0.5))
          .normalize(),
        up = s.clone().cross(e).normalize(),
        nn = p
          .clone()
          .sub(C)
          .normalize()
          .multiplyScalar(0.7)
          .add(up.multiplyScalar(up.y < 0 ? -0.6 : 0.6))
          .normalize(),
        v = (x, y, z) =>
          B.vert({
            position: p
              .clone()
              .addScaledVector(e, x * l)
              .addScaledVector(s, y * l)
              .add(V(0, z * l, 0)),
            normal: nn,
            info: [1, clamp(p.y / 0.5) * 0.6 + 0.4 * Math.min(1, Math.hypot(p.x, p.z) / 0.35), clamp(h * 0.55 + r() * 0.45)],
          });
      const A = v(0, 0, 0),
        T1 = v(1, 0, -0.12),
        Lf = v(0.45, 0.32, 0.1),
        Rt = v(0.45, -0.32, 0.1);
      B.tri(A, Lf, T1);
      B.tri(A, T1, Rt);
    }
  }
  return B.geometry(T.InstancedBufferGeometry);
}
export function makeShrubs(
  land,
  {
    spots,
    kinds = 4,
    near = 13,
    far = 85,
    cap = 1400,
    colors = [
      [0.3, 0.012, 0.01],
      [0.42, 0.055, 0.012],
      [0.46, 0.155, 0.02],
      [0.1, 0.085, 0.018],
    ],
  } = {},
) {
  // spots: [{ x, z, s, tone 0..1 }]
  const g = new T.Group(),
    m = new T.MeshPhysicalNodeMaterial({ side: T.DoubleSide, metalness: 0 }),
    at = attribute('at'),
    id = attribute('id'),
    info = varying(attribute('info')),
    vid = varying(id),
    sets = [];
  g.name = 'shrubs';
  const turn = (p) => {
    const c = S.cos(id.x),
      s = S.sin(id.x);
    return vec3(p.x.mul(c).add(p.z.mul(s)), p.y, p.z.mul(c).sub(p.x.mul(s)));
  };
  m.positionNode = Fn(() => {
    const p = turn(attribute('position')).mul(at.w),
      w = wind(at.xz, 0).div(9),
      t = attribute('info').y,
      k = w
        .mul(
          S.sin(U.time.mul(3.1).add(attribute('info').z.mul(30)).add(id.y.mul(9)))
            .mul(0.03)
            .add(0.05),
        )
        .mul(t);
    return at.xyz.add(p).add(vec3(U.windDir.x.mul(k), 0, U.windDir.y.mul(k)));
  })();
  const [c0, c1, c2, c3] = colors.map((c) => vec3(...c)),
    tone = vid.y.mul(0.75).add(info.z.mul(0.5)),
    leaf = mix(mix(mix(c0, c1, smoothstep(0.15, 0.45, tone)), c2, smoothstep(0.55, 0.85, tone)), c3, smoothstep(0.98, 1.12, tone)),
    col = mix(vec3(0.12, 0.075, 0.05), leaf, info.x),
    day = info.y.mul(0.85).add(0.15),
    L = throughLight(varying(turn(attribute('normal'))).normalize(), col.mul(day.mul(0.7).add(0.3)), mix(vec3(0.5), vec3(1.25, 0.75, 0.4), info.x), 0.5),
    e = weathered(L.color, float(0.6), info.y.mul(0.8), positionWorld, float(0.1));
  m.colorNode = e.col;
  m.normalNode = cameraViewMatrix.transformDirection(L.normal);
  m.aoNode = day;
  m.roughnessNode = mix(float(0.55), float(0.3), U.wet);
  m.specularIntensityNode = mix(float(0.12), float(1), U.wet); // against the sun the sheen of a leaf at a flat angle turns red to pink
  m.receivedShadowNode = land.sunLit();
  for (let k = 0; k < kinds; k++)
    for (const l of [0, 1]) {
      const geo = shrub(40 + k, !!l),
        a = (n) => {
          const b = new T.InstancedBufferAttribute(new Float32Array(cap * 4), 4);
          geo.setAttribute(n, b);
          return b;
        },
        o = new T.Mesh(geo, m);
      o.frustumCulled = false;
      o.castShadow = !l;
      o.receiveShadow = true;
      o.name = `shrub${k}_${l}`;
      g.add(o);
      sets.push({ k, l, o, at: a('at'), id: a('id'), n: 0 });
    }
  const L0 = spots.map((s, i) => ({
      ...s,
      y:
        Math.min(
          ...[
            [0, 0],
            [0.12, 0],
            [-0.12, 0],
            [0, 0.12],
            [0, -0.12],
          ].map(([a, b]) => land.heightAt(s.x + a, s.z + b)),
        ) - 0.02,
      k: i % kinds,
      yaw: (i * 2.399) % 6.283,
    })),
    fr = new T.Frustum(),
    pm = new T.Matrix4(),
    sp = new T.Sphere(),
    lens = new T.Vector3();
  g.items = L0;
  const moved = watch();
  g.update = (cam) => {
    if (!moved(cam)) return;
    pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    fr.setFromProjectionMatrix(pm, cam.coordinateSystem, cam.reversedDepth);
    for (const s of sets) s.n = 0;
    cam.getWorldPosition(lens);
    for (const p of L0) {
      const d = Math.hypot(p.x - lens.x, p.y - lens.y, p.z - lens.z);
      if (d > far) continue;
      sp.center.set(p.x, p.y + 0.3, p.z);
      sp.radius = p.s * 0.8 + (d < near ? 0.8 : 0);
      if (!fr.intersectsSphere(sp)) continue;
      const s = sets[p.k * 2 + (d > near * (0.85 + p.tone * 0.3) ? 1 : 0)],
        grow = 1 - clamp((d - far * 0.8) / (far * 0.2));
      if (s.n < cap) {
        s.at.setXYZW(s.n, p.x, p.y, p.z, p.s * grow);
        s.id.setXYZW(s.n++, p.yaw, p.tone, 0, 0);
      }
    }
    for (const s of sets) {
      s.o.geometry.instanceCount = s.n;
      s.o.visible = s.n > 0;
      send(s.at, s.n);
      send(s.id, s.n);
    }
  };
  return g;
}
// shrubs grow in drifts: a patch, then a few around it. keep(x, z) refuses the path, the water and the house
export function drifts(land, { count, box, chance, seed = 3, size = [0.7, 1.5] }) {
  const r = rng(seed),
    out = [];
  for (let i = 0; i < count * 30 && out.length < count; i++) {
    const x = lerp(box[0], box[1], r()),
      z = lerp(box[2], box[3], r());
    if (r() > chance(x, z)) continue;
    out.push({ x, z, s: lerp(...size, r() ** 1.5), tone: clamp(0.45 + 0.75 * noise(x * 0.09 + 3, z * 0.09) + 0.3 * (r() - 0.5)) });
  }
  return out;
}
