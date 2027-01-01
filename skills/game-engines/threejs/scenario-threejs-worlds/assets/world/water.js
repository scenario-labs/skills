// One water surface at height 0, for a lake or a sea. Depth comes from the ground, so color, waves, shore line and foam agree with the bed.
import { T, S, U, nz, wind } from './air.js';
const {
  Fn,
  float,
  int,
  vec2,
  vec3,
  vec4,
  uniform,
  texture,
  positionWorld,
  positionLocal,
  cameraPosition,
  smoothstep,
  mix,
  screenUV,
  viewportSharedTexture,
  viewportDepthTexture,
  linearDepth,
  reflector,
  varying,
} = S;
// wavelength in meters, steepness, angle off the wind. No two lengths share a simple ratio, or the pattern comes back
const SWELL = [
  [61, 0.1, 0.12],
  [37, 0.13, -0.28],
  [23.3, 0.15, 0.38],
  [14.1, 0.16, -0.55],
  [8.7, 0.15, 0.71],
  [5.3, 0.14, -0.12],
  [3.1, 0.12, 0.95],
  [1.9, 0.1, -0.86],
];

export function makeWater(
  land,
  sky,
  {
    sea = false,
    mirror = true,
    refraction = true,
    depthTest = true,
    needles = null,
    scale = 0.4,
    clear = [0.62, 0.23, 0.26],
    body = [
      [0.016, 0.036, 0.029],
      [0.0035, 0.0125, 0.0145],
    ],
    resolution = 0.5,
    deep = 18,
  } = {},
) {
  // rings around the camera: fine at the feet, one ring per degree far away. A lake without swell needs the same plane, it costs 60,000 triangles or nothing
  const P = [],
    I = [],
    n = sea ? 256 : 64,
    R = [0];
  for (let r = 0.8; r < (sea ? 13000 : 900); r *= sea ? (r < 14 ? 1.12 : 1.036) : 1.5) R.push(r);
  for (const r of R) for (let i = 0; i <= n; i++) P.push(Math.sin((i / n) * Math.PI * 2) * r, 0, Math.cos((i / n) * Math.PI * 2) * r);
  for (let j = 0; j < R.length - 1; j++)
    for (let i = 0; i < n; i++) {
      const a = j * (n + 1) + i,
        b = a + 1,
        c = a + n + 1;
      I.push(a, c, b, b, c, c + 1);
    }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
  g.setIndex(I);
  const m = new T.MeshBasicNodeMaterial(),
    center = uniform(new T.Vector2()),
    at = varying(vec2(0), 'wAt');
  const depthAt = (p) => mix(float(deep), land.height(p).negate(), land.near(p)),
    blow = Math.atan2(U.windDir.value.y, U.windDir.value.x),
    trains = sea
      ? SWELL.map(([L, q, o]) => {
          const a = blow + o * 0.8,
            k = (2 * Math.PI) / L;
          return { L, k, w: Math.sqrt(9.81 * k), a: ((q * scale) / k) * 0.62, d: vec2(Math.cos(a), Math.sin(a)) };
        })
      : [];
  // a wave fades when the mesh or the pixel has fewer than four samples for it, and dies over a shallow bed
  const swell = (p, depth, cell) => {
    const off = vec3(0).toVar(),
      sl = vec2(0).toVar(),
      pinch = float(0).toVar(),
      bend = nz(p.div(410), 0).r.mul(9).toVar();
    for (const w of trains) {
      const fade = smoothstep(2, 4, float(w.L).div(cell)).mul(smoothstep(w.L * 0.03, w.L * 0.28 + 0.3, depth)),
        ph = w.d.dot(p).mul(w.k).add(bend).sub(U.time.mul(w.w)),
        s = S.sin(ph),
        c = S.cos(ph),
        A = fade.mul(w.a);
      off.addAssign(vec3(w.d.x.mul(c).mul(A).mul(-0.9), s.mul(A), w.d.y.mul(c).mul(A).mul(-0.9)));
      sl.addAssign(w.d.mul(c.mul(A).mul(w.k)));
      pinch.addAssign(s.mul(A).mul(w.k));
    }
    return { off, sl, pinch };
  };
  m.positionNode = Fn(() => {
    const p = positionLocal.xz.add(center).toVar();
    at.assign(p);
    const q = vec3(p.x, 0, p.y);
    return sea ? q.add(swell(p, depthAt(p).max(0), positionLocal.xz.length().mul(0.036).max(0.12)).off) : q;
  })();
  const ref = mirror ? reflector({ resolutionScale: resolution, bounces: false, generateMipmaps: false }) : null;
  if (ref) ref.target.rotateX(-Math.PI / 2);
  m.colorNode = Fn(() => {
    const p = at.toVar(),
      dist = positionWorld.distance(cameraPosition).toVar(),
      V = cameraPosition.sub(positionWorld).normalize().toVar(),
      depth = depthAt(p).add(positionWorld.y).toVar(),
      d0 = depth.max(0),
      px = dist.mul(0.0011).div(V.y.max(0.05)).toVar(); // px: ground covered by one pixel, along the view
    const patch = smoothstep(0.38, 0.64, nz(p.sub(U.windDir.mul(U.time).mul(U.windSpeed).mul(0.35)).div(vec2(170, 95))).a).toVar(),
      w = wind(p).div(6).saturate().mul(patch.mul(0.85).add(0.15)).toVar(),
      sl = vec2(0).toVar(); // cat's paws: wind touches a lake in patches, glass between them
    const ripple = (L, speed, dx, dy, amp, lo, hi) => {
      const q = vec2(p.x.mul(dx).sub(p.y.mul(dy)), p.x.mul(dy).add(p.y.mul(dx)))
          .div(L)
          .sub(vec2(U.time.mul(speed / L), 0)),
        e = 1 / 256,
        h = nz(q).g,
        f = smoothstep(hi, lo, px);
      sl.addAssign(
        vec2(nz(q.add(vec2(e, 0))).g.sub(h), nz(q.add(vec2(0, e))).g.sub(h))
          .mul(amp)
          .mul(f),
      );
    };
    ripple(1.3, 0.22, 0.64, 0.77, 1.1, 0.001, 0.02);
    ripple(2.1, 0.28, -0.5, 0.87, 1.0, 0.002, 0.03);
    ripple(4.7, 0.4, 0.86, 0.51, 1.5, 0.004, 0.07);
    ripple(11.3, 0.6, -0.2, 0.98, 1.6, 0.01, 0.16);
    ripple(29, 0.9, 0.51, 0.86, 1.5, 0.03, 0.5);
    sl.mulAssign(sea ? w.mul(1.5).add(0.35) : w.mul(1.25).add(0.1));
    const sw = sea ? swell(p, d0, px.mul(1.4).max(0.25)) : null;
    if (sw) sl.addAssign(sw.sl);
    const ring = (o) => {
      const c = p.mul(1.7).add(o),
        id = c.floor(),
        f = c.fract().sub(0.5),
        h = S.hash(
          id.x
            .mul(57)
            .add(id.y.mul(113))
            .add(o * 31),
        ),
        t = U.time.mul(0.9).add(h.mul(7)).fract(),
        q = f.sub(vec2(h.sub(0.5), h.mul(7.3).fract().sub(0.5)).mul(0.4)),
        l = q.length(),
        k = l.sub(t.mul(0.42)).mul(46);
      return q.div(l.max(0.01)).mul(S.sin(k)).mul(k.mul(k).mul(-0.12).exp()).mul(t.oneMinus()).mul(0.5);
    };
    sl.addAssign(
      ring(0)
        .add(ring(3.7))
        .add(ring(8.1))
        .mul(U.wet)
        .mul(smoothstep(24, 6, dist)),
    ); // rain rings
    const N = vec3(sl.x.negate(), 1, sl.y.negate()).normalize().toVar(),
      nv = N.dot(V).max(0.02),
      rough = smoothstep(0.01, 0.9, px).mul(w).toVar(),
      fres = float(0.02)
        .add(
          nv
            .oneMinus()
            .pow(mix(5, 6.2, rough))
            .mul(0.98),
        )
        .toVar();
    const Rr = V.negate().reflect(N).toVar();
    Rr.y.assign(Rr.y.abs().max(0.02));
    const refl = sky.color(Rr, float(1.2).add(rough.mul(3))).toVar();
    if (ref) {
      const shift = vec2(N.x.mul(0.3), N.z.mul(0.62))
          .mul(smoothstep(420, 6, dist).mul(0.55).add(0.05))
          .toVar(),
        smear = rough.mul(0.016).add(w.mul(0.005)).toVar(),
        sum = vec3(0).toVar();
      for (const [k, q] of [
        [0, 0.34],
        [1, 0.26],
        [2, 0.19],
        [3, 0.13],
        [4, 0.08],
      ])
        sum.addAssign(ref.sample(ref.uvNode.add(vec2(shift.x, shift.y.negate().max(smear.negate()).add(smear.mul(k))))).rgb.mul(q));
      refl.assign(sum);
    } // small waves stretch a reflection down, never sideways as much. Samples go one way only, away from the far bank: the other way they leave the lake and draw a white line along it
    const lit = land.sunVis(p),
      H = V.add(U.sunDir).normalize(),
      sp = mix(1400, 160, rough).toVar(),
      sun = N.dot(H)
        .max(0)
        .pow(sp)
        .mul(sp.add(8).div(8 * Math.PI))
        .mul(U.sunE)
        .mul(U.sunColor)
        .mul(lit)
        .mul(0.7);
    const path = d0.mul(float(1).div(V.y.max(0.2)).min(3.4).add(1)).toVar(),
      Tr = path
        .mul(vec3(...clear))
        .negate()
        .exp()
        .toVar(),
      E = U.skyE.add(U.sunColor.mul(U.sunE).mul(U.sunDir.y).mul(lit)).toVar(),
      scat = mix(vec3(...body[0]), vec3(...body[1]), smoothstep(0.6, 7, d0))
        .mul(E)
        .mul(0.75);
    const bent = screenUV.add(N.xz.mul(d0.mul(0.06).min(0.03)).mul(smoothstep(90, 3, dist))).toVar(); // refraction moves the picture of the bed
    const under = refraction
        ? viewportSharedTexture(depthTest ? linearDepth(viewportDepthTexture(bent)).lessThan(linearDepth()).select(screenUV, bent) : bent).rgb // a post or a reed in front of the water stays out of it
        : vec3(0.12, 0.11, 0.07).mul(E).div(Math.PI),
      c = mix(under.mul(Tr).add(scat.mul(Tr.oneMinus())), refl, fres)
        .add(sun)
        .toVar();
    if (needles) {
      const q = p.sub(U.windDir.mul(U.time).mul(0.012)),
        raft = smoothstep(
          0.5,
          0.6,
          nz(q.div(3.7))
            .a.add(smoothstep(1.3, 0.1, depth).mul(0.22))
            .add(nz(q.div(0.9)).b.sub(0.5).mul(0.16)),
        )
          .mul(smoothstep(1.5, 0.25, depth))
          .mul(smoothstep(0.05, 0.012, px)),
        t = texture(needles.albedo, q.div(0.8)).depth(int(needles.floor)),
        k = raft.mul(smoothstep(0.5, 0.62, t.a)).mul(smoothstep(0.02, 0.08, depth));
      c.assign(mix(c, t.rgb.mul(vec3(0.72, 0.62, 0.5)).mul(E.div(Math.PI)), k));
    } // the wind packs fallen needles along the bank. They go before a needle is smaller than a pixel, or the raft turns to specks
    if (sea) {
      const a1 = nz(p.div(5.3).add(U.time.mul(0.014))).a,
        a2 = nz(p.div(1.35).sub(U.time.mul(0.02))).b,
        lace = a1.mul(0.62).add(a2.mul(0.5)).oneMinus().toVar(),
        band = smoothstep(0.55, 1, depth.mul(3.1).add(U.time.mul(0.62)).add(a1.mul(3.2)).fract()).mul(smoothstep(1.55, 0.15, depth)),
        f = band.add(smoothstep(0.17, 0, depth).mul(0.85)).add(smoothstep(0.46, 0.8, sw.pinch.add(w.mul(0.12))).mul(smoothstep(1, 5, depth)));
      c.assign(
        mix(
          c,
          vec3(0.72).mul(E).div(Math.PI),
          smoothstep(lace, lace.add(0.42), f)
            .mul(smoothstep(900, 120, dist).mul(0.75).add(0.25))
            .mul(0.93),
        ),
      );
    } // breakers ride toward the beach on bands of equal depth
    return vec4(c, smoothstep(-0.005, sea ? 0.06 : 0.035, depth)); // the edge fades over two centimeters of depth: no polygon line on the shore
  })();
  m.transparent = true;
  m.depthWrite = true;
  const o = new T.Mesh(g, m);
  o.frustumCulled = false;
  o.name = 'water';
  o.renderOrder = 5;
  if (ref) o.add(ref.target);
  o.mirror = ref;
  const lens = new T.Vector3();
  o.update = (cam) => {
    cam.getWorldPosition(lens);
    center.value.set(lens.x, lens.z);
    ref?.target.position.set(lens.x, 0, lens.z - 20);
  };
  return o;
}
// grass and small things are not worth a second drawing in the mirror. Hide them during the mirror's own render: with layers the two cameras have different masks and every shadow map is drawn twice
export function hideFromMirror(water, objects) {
  const base = water.mirror?.reflector;
  if (!base) return;
  const draw = base.updateBefore;
  base.updateBefore = function (frame) {
    const seen = objects.filter((o) => o.visible);
    for (const o of seen) o.visible = false;
    try {
      return draw.call(this, frame);
    } finally {
      for (const o of seen) o.visible = true;
    }
  };
}
