// splash.js: a crown of water, its drops, and rings on the surface. The three share one instant and one speed law.
import * as T from 'three/webgpu';
import {
  Fn, varying, texture, uniform, uniformArray, int, vec2, vec3, vec4, mix, smoothstep, step, max, min, pow, sin, cos, exp, length, normalize,
  cross, dot, dFdx, dFdy, Loop, positionView, positionGeometry, cameraViewMatrix, screenUV, viewportTexture,
} from 'three/tsl';
import { fxMaterial, fxTime, fxSun, fxSky } from './core.js';

const G = 9.8,
  behind = viewportTexture(); // one node, one copy of the picture for every water effect. viewportSharedTexture() would copy again at each .sample()
export function createSplash(scene, { noise, streaks, sunDir = new T.Vector3(-0.6, 0.5, -0.6), around = 128, tall = 28, order = 7 }) {
  // rows of the sheet are moments of launch: the rim left first and fastest, the foot leaves last. Each row then follows its own ballistic path
  const g = new T.PlaneGeometry(1, 1, around, tall),
    at = uniform(new T.Vector4(0, 0, 0, -1e6)),
    size = uniform(new T.Vector4(0.5, 4, 1.6, 0.16)),
    seed = uniform(0),
    L = uniform(sunDir.clone().normalize());
  const a = positionGeometry.x.add(0.5).mul(Math.PI * 2),
    h = positionGeometry.y.add(0.5),
    t = fxTime.sub(at.w),
    pour = size.w,
    vS = varying(vec4(0));
  const place = Fn(([ang]) => {
    const ring = texture(noise, vec2(cos(ang), sin(ang)).mul(0.13).add(seed))
        .level(0)
        .r.sub(0.5)
        .clamp(-0.3, 0.3),
      fine = texture(noise, vec2(cos(ang), sin(ang)).mul(0.42).add(seed.mul(1.7)))
        .level(0)
        .b.sub(0.5);
    const fingers = pow(
      sin(ang.mul(11).add(ring.mul(9)))
        .mul(0.5)
        .add(0.5),
      3,
    ).mul(
      sin(ang.mul(4).add(seed.mul(20)))
        .mul(0.3)
        .add(0.7),
    ); // the rim gathers into jets
    const start = h.oneMinus().mul(min(t, pour)),
      fly = t.sub(start).max(0),
      late = start.div(pour),
      up = size.y.mul(late.oneMinus().pow(0.7)).mul(
        min(
          ring
            .mul(0.9)
            .add(1)
            .mul(fingers.mul(0.55).mul(h.pow(4)).add(0.88)),
          1.3,
        ),
      ),
      out = size.z.mul(ring.mul(0.6).add(1)).mul(late.mul(-0.45).add(1));
    const r = size.x.mul(late.mul(0.35).add(1)).add(out.mul(fly)).add(fine.mul(0.05).mul(h)),
      y = up.mul(fly).sub(fly.mul(fly).mul(G / 2));
    vS.assign(vec4(fly, y, fine, fingers));
    return vec3(cos(ang).mul(r), max(y, -0.05), sin(ang).mul(r)).add(at.xyz);
  });
  const m = fxMaterial(
    Fn(() => {
      const age = vS.x,
        n1 = texture(noise, vec2(positionGeometry.x.mul(3), h.mul(0.5).sub(fxTime.mul(0.25)))),
        n2 = texture(noise, vec2(positionGeometry.x.mul(8), h.mul(1.3).add(seed)));
      // the sheet gets thinner as it spreads: holes open, first under the rim, then everywhere
      const holes = smoothstep(0.04, 0.42, age).mul(0.92).mul(h.mul(0.45).add(0.62)),
        thick = n1.r.mul(0.6).add(n2.b.mul(0.4)).sub(holes).toVar(),
        a = smoothstep(-0.06, 0.03, thick)
          .mul(smoothstep(-0.03, 0.03, vS.y))
          .mul(step(0, t))
          .toVar(),
        lip = smoothstep(0.1, 0.0, thick).mul(smoothstep(0, 0.2, age)),
        rim = smoothstep(0.93, 1, h);
      const N = normalize(cross(dFdx(positionView), dFdy(positionView))).toVar(),
        bump = vec3(n1.r.sub(0.5), n1.b.sub(0.5), 0)
          .mul(1.1)
          .add(vec3(n2.b.sub(0.5), n2.r.sub(0.5), 0).mul(0.9)),
        Nw = normalize(N.add(bump)),
        V = normalize(positionView.negate()),
        F = pow(dot(Nw, V).abs().oneMinus().max(0), 3).mul(0.8).add(0.06);
      const under = behind.sample(screenUV.add(Nw.xy.mul(0.035)).clamp(0.002, 0.998)).rgb,
        sky = fxSky.mul(1.6).add(fxSun.mul(0.16)),
        Lv = cameraViewMatrix.mul(vec4(L, 0)).xyz,
        spec = pow(max(dot(normalize(V.add(Lv)), Nw), 0), 70).mul(2.2),
        through = pow(max(dot(V.negate(), Lv), 0), 3).mul(0.5);
      const white = fxSun.mul(0.3).add(fxSky.mul(1.1)),
        body = mix(under.mul(vec3(0.86, 0.95, 0.96)), sky, F).add(fxSun.mul(spec.add(through.mul(n1.r)))),
        c = mix(body, white, max(max(lip.mul(0.85), rim.mul(0.8)), smoothstep(0.35, 0.75, n2.b.mul(n1.r).mul(1.6)).mul(0.35)).clamp());
      return vec4(c.mul(a), a);
    })(),
  );
  m.positionNode = Fn(() => place(a))();
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  // up and out in m/s. Height of the rim = up^2 / 19.6: 4 m/s gives .8 m, reached after up / 9.8 seconds
  function fire({ at: p, radius = 0.4, up = 4, out = 1.6, pour: w = 0.14, now = fxTime.value, drops = 90, rnd = Math.random }) {
    at.value.set(p.x, p.y, p.z, now);
    size.value.set(radius, up, out, w);
    seed.value = rnd();
    for (let i = 0; i < drops; i++) {
      const ang = rnd() * 6.283,
        k = i / drops,
        born = k * w * 1.3 + rnd() * 0.03,
        hard = 1.15 - 0.55 * k,
        v = up * hard * (0.75 + 0.5 * rnd()),
        o = out * (0.8 + 0.9 * rnd()),
        c = Math.cos(ang),
        s = Math.sin(ang);
      streaks.spawn({
        at: { x: p.x + c * radius, y: p.y, z: p.z + s * radius },
        vel: [c * o, v, s * o],
        now: now + born,
        life: Math.min(1.4, (2 * v) / G),
        width: 0.006 + 0.013 * rnd() ** 3,
        stretch: 0.014,
        gravity: G,
        floor: p.y - 0.02,
        color: [1, 1, 1],
        drag: 0.15,
      });
    }
    return (2 * up) / G;
  } // seconds in the air
  return {
    mesh,
    fire,
    clear: () => {
      at.value.w = -1e6;
    },
  };
}

// Rings on a flat surface: give the slope to the normal of the water, z is foam. Speed and wavelength are those of short waves, not of a sound
export function createRipples({ max: count = 24 } = {}) {
  const rows = Array.from({ length: count }, () => new T.Vector4(0, 0, -1e6, 0)),
    data = uniformArray(rows, 'vec4'),
    used = uniform(0, 'int');
  let list = [];
  const drop = (x, z, power = 1, now = fxTime.value) => {
    list.push([x, z, now, power]);
    if (list.length > 128) list.shift();
  };
  const update = (now = fxTime.value) => {
    const live = list.filter((q) => q[2] <= now && now - q[2] < 2.6).slice(-count);
    live.forEach((q, i) => rows[i].set(...q));
    used.value = live.length;
  };
  const slope = Fn(([p]) => {
    const s = vec3(0).toVar();
    Loop({ start: int(0), end: used, type: 'int' }, ({ i }) => {
      const q = data.element(i),
        d = p.sub(q.xy),
        r = length(d).add(0.001),
        t = fxTime.sub(q.z),
        front = t.mul(1.15).add(0.12),
        x = r.sub(front),
        amp = q.w
          .mul(exp(t.mul(-1.7)))
          .mul(exp(x.mul(x).mul(-9)))
          .mul(smoothstep(0, 0.05, t))
          .div(r.mul(0.8).add(0.6));
      s.addAssign(
        vec3(
          d
            .div(r)
            .mul(cos(x.mul(26)))
            .mul(amp)
            .mul(0.42),
          amp
            .mul(smoothstep(0.02, 0.16, x.negate().add(0.1)))
            .mul(smoothstep(0.45, 0.1, t))
            .mul(0.6)
            .mul(smoothstep(0, 0.25, r)),
        ),
      );
    });
    return s;
  });
  return {
    drop,
    update,
    slope,
    clear: () => {
      list = [];
    },
  };
}
