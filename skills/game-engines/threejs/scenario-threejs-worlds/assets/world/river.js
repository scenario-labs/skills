// A river: one line on the map carves its bed, sets its level and carries its water. The ripples live in river coordinates, so they follow every bend.
import { T, S, U, nz } from './air.js';
import { noise, step, clamp, lerp, smooth } from './noise.js';
const {
  Fn,
  float,
  vec2,
  vec3,
  attribute,
  varying,
  positionWorld,
  cameraPosition,
  cameraViewMatrix,
  smoothstep,
  mix,
  screenUV,
  viewportSharedTexture,
  viewportDepthTexture,
  linearDepth,
} = S;

// points: [x, z, width] from the source down, or [x, z, width, level]. Without levels they are read from ground(x, z), and never rise.
// depth: middle of a pool. bank: meters from the water to the untouched ground. A bend needs a radius over 1.5 widths
export function course(points, { ground = null, depth = 0.9, bank = 4, cut = 0.4 } = {}) {
  const fine = smooth(points, 12),
    P = [fine[0]];
  for (const q of fine) {
    // one sample per meter
    let l = Math.hypot(q[0] - P.at(-1)[0], q[1] - P.at(-1)[1]);
    while (l >= 1) {
      const p = P.at(-1);
      P.push(p.map((v, k) => lerp(v, q[k], 1 / l)));
      l -= 1;
    }
  }
  const n = P.length,
    at = (i) => P[clamp(i, 0, n - 1)],
    mean = (f, r) =>
      Float32Array.from({ length: n }, (_, i) => {
        let s = 0;
        for (let k = -r; k <= r; k++) s += f[clamp(i + k, 0, n - 1)];
        return s / (2 * r + 1);
      }),
    fall = (f) => f.forEach((v, i) => i && (f[i] = Math.min(v, f[i - 1]))),
    tx = new Float32Array(n),
    tz = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const [a, b] = [at(i - 1), at(i + 1)],
      l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    tx[i] = (b[0] - a[0]) / l;
    tz[i] = (b[1] - a[1]) / l;
  }
  let Y = Float32Array.from(
    P,
    ([x, z, w, y], i) => y ?? Math.min(...[-0.5, -0.25, 0, 0.25, 0.5].map((k) => ground(x - tz[i] * w * k, z + tx[i] * w * k))) - cut,
  );
  fall(Y);
  Y = mean(Y, 3);
  fall(Y);
  const slope = mean(
      Float32Array.from(Y, (_, i) => (Y[clamp(i - 1, 0, n - 1)] - Y[clamp(i + 1, 0, n - 1)]) / 2),
      2,
    ),
    bend = mean(
      Float32Array.from(P, (_, i) =>
        clamp((tx[Math.max(0, i - 2)] * tz[Math.min(n - 1, i + 2)] - tz[Math.max(0, i - 2)] * tx[Math.min(n - 1, i + 2)]) * P[i][2] * 0.35, -1, 1),
      ),
      4,
    ), // + turns right
    cell = new Map(),
    REACH = Math.max(...P.map((p) => p[2])) / 2 + bank * 1.8 + 7,
    C = 8;
  P.forEach(([x, z], i) => {
    if (i % 4) return;
    for (let a = Math.floor((x - REACH) / C); a <= (x + REACH) / C; a++)
      for (let b = Math.floor((z - REACH) / C); b <= (z + REACH) / C; b++) {
        const k = a * 65536 + b;
        (cell.get(k) ?? cell.set(k, []).get(k)).push(i);
      }
  });
  // where a point stands: d meters right of the middle line, s meters from the source, e meters out of the water. null when far
  const where = (x, z) => {
    const L = cell.get(Math.floor(x / C) * 65536 + Math.floor(z / C));
    if (!L) return null;
    let best = 1e9,
      k = 0;
    for (const i of L) {
      const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2;
      if (d < best) {
        best = d;
        k = i;
      }
    }
    best = 1e9;
    let o = null;
    for (let i = Math.max(0, k - 4); i < Math.min(n - 1, k + 4); i++) {
      const [ax, az] = P[i],
        dx = P[i + 1][0] - ax,
        dz = P[i + 1][1] - az,
        l = Math.hypot(dx, dz) || 1,
        t = clamp(((x - ax) * dx + (z - az) * dz) / (l * l)),
        qx = x - ax - dx * t,
        qz = z - az - dz * t,
        d = Math.hypot(qx, qz);
      if (d < best) {
        best = d;
        o = { i, t, d: d * (Math.sign(dx * qz - dz * qx) || 1) };
      }
    }
    const g = (f) => lerp(f[o.i], f[Math.min(n - 1, o.i + 1)], o.t),
      half = lerp(P[o.i][2], P[Math.min(n - 1, o.i + 1)][2], o.t) / 2;
    return { d: o.d, s: o.i + o.t, e: Math.abs(o.d) - half, half, level: g(Y), slope: g(slope), bend: g(bend) };
  };
  return {
    points: P,
    length: n - 1,
    levels: Y,
    tangent: [tx, tz],
    slope,
    where,
    // call it last in fine(x, z): the bed is deep outside a bend, flat inside, shallow where the water runs fast
    carve(x, z, h) {
      const q = where(x, z);
      if (!q) return h;
      const k = q.d / q.half,
        out = -q.bend * Math.sign(q.d), // + on the outside of the bend
        fast = step(0.012, 0.05, q.slope),
        pool = 0.62 + 0.55 * noise(q.s / 13, 4);
      if (q.e < 0)
        return (
          q.level +
          0.05 -
          depth * (1 - 0.55 * fast) * pool * (1 - k * k) ** 0.8 * (1 - 0.75 * q.bend * k) -
          0.05 * (1 - k * k) +
          0.09 * noise(x / 0.9, z / 0.9) * step(0, 0.25, 1 - Math.abs(k))
        );
      const wide = bank * (1 - 0.6 * out), // a steep bank outside, a gravel bar inside
        land = Math.max(h, q.level + 0.3);
      return lerp(lerp(q.level + 0.05, land, step(0, wide, q.e)), h, step(wide, wide + 6, q.e));
    },
    // for masks(), shore. h: height of the ground there. Where the square runs into the wide ground the bed closes, and gravel without water looks like a road
    gravel: (x, z, h = -1e9) => {
      const q = where(x, z);
      return q ? step(1.1 + 1.6 * Math.max(0, q.bend * Math.sign(q.d)), 0.2, q.e + 0.5 * noise(x / 1.7, z / 1.7)) * step(1.4, 0.7, h - q.level) : 0;
    },
    level: (x, z) => {
      const q = where(x, z);
      return q ? lerp(q.level, -50, step(2.5, 6.5, q.e)) : -50;
    }, // for place.level: the wet band, the pebbles and the walker read it
  };
}

// stones: [{ x, z, s }], those that stand in the water get a cushion before them and a wake behind. banks: how much of the low sky the banks hide, 0 in a plain, 1 in a wood. into: level of the lake it ends in
export function makeRiver(
  land,
  sky,
  river,
  {
    stones = [],
    clear = [0.5, 0.21, 0.27],
    body = [
      [0.02, 0.034, 0.02],
      [0.004, 0.013, 0.01],
    ],
    banks = 0.6,
    mirror = 14,
    into = null,
    across = 28,
    along = 0.4,
    speed = 1,
  } = {},
) {
  const { points: P, levels: Y, slope, tangent } = river,
    B = { position: [], flow: [], riv: [] },
    I = [],
    rocks = stones
      .map((q) => ({ ...q, w: river.where(q.x, q.z) }))
      .filter((q) => q.w && q.w.e < q.s && q.s > 0.16)
      .map((q) => ({ d: q.w.d, s: q.w.s, r: q.s * 0.62 }))
      .sort((a, b) => a.s - b.s),
    rows = Math.floor(river.length / along);
  for (let j = 0; j <= rows; j++) {
    const f = Math.min(river.length - 1e-3, j * along),
      i = f | 0,
      t = f - i,
      g = (a) => lerp(a[i], a[i + 1], t),
      tx = g(tangent[0]),
      tz = g(tangent[1]),
      x = lerp(P[i][0], P[i + 1][0], t),
      z = lerp(P[i][1], P[i + 1][1], t),
      half = lerp(P[i][2], P[i + 1][2], t) / 2,
      fast = step(0.012, 0.06, g(slope)),
      v = Math.min(3.4, 15 * Math.sqrt(Math.max(0.0008, g(slope)))) * speed,
      close = rocks.filter((q) => q.s > f - 7 && q.s < f + 2);
    for (let k = 0; k <= across; k++) {
      const d = ((k / across) * 2 - 1) * (half + 0.9);
      let wake = 0,
        lift = 0;
      for (const q of close) {
        const a = f - q.s,
          w = Math.abs(d - q.d) / q.r;
        if (a > 0) wake = Math.max(wake, Math.exp(-((w / (1 + a * 0.22)) ** 2)) * Math.exp(-a / (q.r * 4.5)));
        else lift = Math.max(lift, Math.exp(-w * w * 0.8 - (a / q.r) ** 2 * 1.4));
      }
      const strong = clamp(v / 1.6);
      B.position.push(x - tz * d, g(Y) + (0.13 * lift - 0.07 * wake) * strong * strong, z + tx * d);
      B.flow.push(tx, tz, v, fast);
      B.riv.push(d, f, half, Math.max(wake, lift * 0.55) * strong);
    }
    if (j)
      for (let k = 0; k < across; k++) {
        const b = j * (across + 1) + k,
          a = b - across - 1;
        I.push(a, a + 1, b, b, a + 1, b + 1);
      }
  }
  const geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.Float32BufferAttribute(B.position, 3));
  geo.setAttribute('flow', new T.Float32BufferAttribute(B.flow, 4));
  geo.setAttribute('riv', new T.Float32BufferAttribute(B.riv, 4));
  geo.setIndex(I);
  const m = new T.MeshPhysicalNodeMaterial({ metalness: 0, roughness: 1, specularIntensity: 0, transparent: true, side: T.DoubleSide }),
    flow = varying(attribute('flow')),
    riv = varying(attribute('riv'));
  // waves that stand still over a rough bed while the water runs through them
  m.positionNode = Fn(() => {
    const f = attribute('flow'),
      r = attribute('riv'),
      h = nz(vec2(r.x.div(3.1), r.y.div(4.3)).add(U.time.mul(0.011)), 0)
        .g.sub(0.5)
        .add(
          nz(vec2(r.x.div(1.3), r.y.div(1.9)).sub(U.time.mul(0.017)), 0)
            .b.sub(0.5)
            .mul(0.6),
        );
    return attribute('position').add(vec3(0, h.mul(f.w.mul(0.34).add(0.015)), 0));
  })();
  const look = Fn(() => {
    const P = positionWorld,
      p = P.xz,
      dist = P.distance(cameraPosition).toVar(),
      V = cameraPosition.sub(P).normalize().toVar(),
      px = dist.mul(0.0011).div(V.y.max(0.05)).toVar(),
      depth = P.y.sub(land.height(p)).toVar(),
      d0 = depth.max(0),
      T1 = flow.xy.normalize().toVar(),
      fast = flow.w,
      k = riv.x.div(riv.z),
      run = flow.z.mul(k.mul(k).mul(0.7).oneMinus().max(0.12)).toVar(), // slow along the banks
      sl = vec2(0).toVar(),
      lace = float(0).toVar(),
      wide = float(0).toVar();
    // The pattern rides with the water for 1.4 s, then starts again. Two of them, half a turn apart, each at zero when it jumps: no stretching, and no jump to see.
    // The start is not the same everywhere, but it changes slowly along the water: a fast change folds the pattern into marble
    for (const o of [0, 0.5]) {
      const t = U.time
          .div(1.4)
          .add(o)
          .add(nz(vec2(riv.x.div(60), riv.y.div(90)), 0).a.mul(2))
          .fract()
          .toVar(),
        w = t.mul(2).sub(1).abs().oneMinus().toVar(),
        q = vec2(riv.x, riv.y.sub(run.mul(t.sub(0.5)).mul(1.4)))
          .add(o * 17.3)
          .toVar();
      for (const [L, a, lo, hi] of [
        [1.1, 1.0, 0.002, 0.03],
        [2.9, 1.3, 0.005, 0.07],
        [7.3, 1.1, 0.012, 0.16],
      ]) {
        const c = q.div(vec2(L, L * 1.8)),
          e = 1 / 256,
          h = nz(c).g;
        sl.addAssign(
          vec2(
            nz(c.add(vec2(e, 0))).g.sub(h),
            nz(c.add(vec2(0, e)))
              .g.sub(h)
              .div(1.8),
          )
            .mul(a)
            .mul(w)
            .mul(smoothstep(hi, lo, px)),
        );
      }
      lace.addAssign(
        nz(q.div(vec2(1.7, 3.4)))
          .a.mul(0.5)
          .add(nz(q.div(vec2(0.5, 0.95))).b.mul(0.5))
          .mul(w),
      );
      wide.addAssign(nz(q.div(vec2(5, 19))).r.mul(w));
    }
    sl.mulAssign(run.mul(0.5).add(fast.mul(2.2)).add(riv.w.mul(1.5)).add(0.25));
    const right = vec2(T1.y.negate(), T1.x),
      s2 = right.mul(sl.x).add(T1.mul(sl.y)).toVar(),
      N = vec3(s2.x.negate(), 1, s2.y.negate()).normalize().toVar(),
      fres = float(0.02).add(N.dot(V).max(0.02).oneMinus().pow(5.2).mul(0.98)).toVar(),
      lit = land.sunVis(p),
      E = U.skyE.add(U.sunColor.mul(U.sunE).mul(U.sunDir.y).mul(lit)).toVar(),
      R = V.negate().reflect(N).toVar();
    R.y.assign(R.y.abs().max(0.02));
    // a river lies between its banks: what it mirrors under 25 degrees is dark slope and trees. With the sky alone it turns into a white strip
    const hidden = smoothstep(
        0.5,
        0.12,
        R.y.add(
          nz(vec2(S.atan(R.x, R.z).mul(1.7), 0.4))
            .a.sub(0.5)
            .mul(0.3),
        ),
      ).mul(banks),
      refl = mix(sky.color(R, float(1.5)), vec3(0.045, 0.05, 0.022).mul(E).div(Math.PI).mul(1.6), hidden).toVar();
    // what stands beside the water is looked up in the picture already drawn: the ray walks until it passes behind something. A falling surface has no flat mirror to render
    if (mirror)
      S.If(fres.greaterThan(0.03), () => {
        const t = float(0.1).toVar();
        S.Loop(mirror, () => {
          const v = cameraViewMatrix.mul(S.vec4(P.add(R.mul(t)), 1)).xyz.toVar(),
            at = S.getScreenPosition(v, S.cameraProjectionMatrix).toVar(),
            gap = S.getViewPosition(at, viewportDepthTexture(at).r, S.cameraProjectionMatrixInverse).z.sub(v.z).toVar(),
            rim = at.sub(0.5).abs().mul(2);
          S.If(
            gap
              .greaterThan(0)
              .and(gap.lessThan(t.mul(0.6).add(0.15)))
              .and(rim.x.max(rim.y).lessThan(1)),
            () => {
              refl.assign(mix(refl, viewportSharedTexture(at).rgb, smoothstep(1, 0.85, rim.x.max(rim.y))));
              S.Break();
            },
          );
          t.mulAssign(1.45);
        });
      });
    const rough = smoothstep(0.01, 0.6, px),
      sp = mix(900, 140, rough),
      glint = N.dot(V.add(U.sunDir).normalize())
        .max(0)
        .pow(sp)
        .mul(sp.add(8).div(8 * Math.PI))
        .mul(U.sunE)
        .mul(U.sunColor)
        .mul(lit)
        .mul(0.5),
      path = d0.mul(float(1).div(V.y.max(0.2)).min(3.4).add(1)),
      Tr = path
        .mul(vec3(...clear))
        .negate()
        .exp()
        .toVar(),
      bent = screenUV.add(N.xz.mul(d0.mul(0.08).min(0.03)).mul(smoothstep(60, 3, dist))).toVar(),
      under = viewportSharedTexture(linearDepth(viewportDepthTexture(bent)).lessThan(linearDepth()).select(screenUV, bent)).rgb;
    // air beaten into the water: on the steep parts, behind and before stones, thin lines on the calm ones
    const beat = fast
        .mul(wide.mul(0.75).add(0.14))
        .add(riv.w.mul(0.42))
        .add(smoothstep(0.1, 0.02, depth).mul(run.mul(0.2).min(0.3)))
        .add(smoothstep(0.55, 0.75, wide).mul(run.mul(0.12).min(0.2))),
      inv = lace.oneMinus(),
      bubbles = nz(vec2(riv.x, riv.y.sub(run.mul(U.time))).div(vec2(0.31, 0.42))).b,
      foam = smoothstep(inv.sub(0.04), inv.add(0.24), beat.add(bubbles.sub(0.5).mul(0.3)))
        .mul(bubbles.mul(0.5).add(0.6))
        .min(1)
        .mul(smoothstep(400, 60, dist).mul(0.5).add(0.5))
        .toVar(),
      deep = mix(vec3(...body[0]), vec3(...body[1]), smoothstep(0.4, 2.5, d0))
        .mul(0.75 * Math.PI)
        .mul(Tr.oneMinus()),
      open = foam.oneMinus();
    return S.mat4(
      S.vec4(mix(deep.mul(fres.oneMinus()), vec3(0.74, 0.77, 0.77), foam), 0),
      S.vec4(mix(under.mul(Tr), refl, fres).add(glint).mul(open), 0),
      S.vec4(N, 0),
      S.vec4(
        smoothstep(-0.005, 0.045, depth)
          .mul(land.near(p))
          .mul(into === null ? 1 : smoothstep(0.01, 0.06, P.y.sub(into))),
        0,
        0,
        0,
      ),
    );
  });
  const R = look().toVar();
  m.colorNode = R[0].xyz; // foam and body are lit by the scene: tree shadows and lamps fall on them
  m.emissiveNode = R[1].xyz; // the bed behind the water and the mirror are pictures already lit
  m.normalNode = cameraViewMatrix.transformDirection(R[2].xyz);
  m.opacityNode = R[3].x;
  m.receivedShadowNode = land.sunLit();
  const o = new T.Mesh(geo, m);
  o.name = 'river';
  o.receiveShadow = true;
  o.renderOrder = 5.5;
  return o;
}
