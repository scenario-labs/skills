// comet.js: a projectile whose head and trail are ONE distance field in one quad, so there is no joint to see.
import * as T from 'three/webgpu';
import {
  Fn, attribute, varying, texture, float, vec2, vec3, vec4, mix, smoothstep, step, max, length, pow, positionGeometry, cameraViewMatrix,
  cameraWorldMatrix,
} from 'three/tsl';
import { fxMaterial, fxTime, fireColor, slots, quad, soft } from './core.js';

// ramp(heat) gives the color. Path = launch point, speed, gravity: head, middle and end of the tail are the same formula at three times.
export function createComets(scene, { noise, max: count = 16, order = 12, ramp = fireColor, cover = 0.35, depth }) {
  const g = quad(),
    pool = slots(g, ['fxA', 'fxB', 'fxC'], count),
    A = attribute('fxA', 'vec4'),
    B = attribute('fxB', 'vec4'),
    C = attribute('fxC', 'vec4');
  const at = (t) => cameraViewMatrix.mul(vec4(A.xyz.add(B.xyz.mul(t)).sub(vec3(0, C.z.mul(0.5).mul(t).mul(t), 0)), 1)).xyz;
  const age = fxTime.sub(A.w),
    vP = varying(vec4(0)),
    vR = varying(vec4(0));
  const m = fxMaterial(
    Fn(() => {
      const L = vP.z,
        bend = vP.w,
        R = vR.x,
        s = vP.x.negate().div(max(L, 0.001)).clamp().toVar(),
        mid = bend.mul(4).mul(s).mul(s.oneMinus());
      // the flow runs backwards along the tail and grows with the distance to the head: the nose stays clean
      const back = vP.x.sub(fxTime.mul(vR.z)),
        n = texture(noise, vec2(back.mul(0.22), vP.y.mul(0.42)).add(vR.y)),
        n2 = texture(noise, vec2(back.mul(0.6), vP.y.mul(0.9)).add(vR.y.mul(2.3)));
      const wobble = n.r
        .sub(0.5)
        .mul(1.5)
        .add(n2.b.sub(0.5).mul(0.7))
        .mul(smoothstep(0, 0.35, s).mul(0.9).add(0.18))
        .mul(R);
      const d = length(vec2(max(vP.x, vP.x.add(L).min(0)), vP.y.sub(mid).add(wobble))),
        radius = R.mul(mix(1, 0.16, pow(s, 0.55))),
        f = float(1).sub(d.div(radius)).toVar();
      const a = smoothstep(0, 0.28, f.sub(n2.g.mul(s).mul(0.55))).toVar();
      if (depth) a.mulAssign(soft(float(0.12), depth));
      const heat = smoothstep(-0.1, 0.75, f)
        .mul(mix(1.12, 0.42, pow(s, 0.5)))
        .sub(n.b.oneMinus().mul(s).mul(0.25)); // one field gives the shape AND the heat
      return vec4(ramp(heat).mul(a), a.mul(cover));
    })(),
  );
  m.positionNode = Fn(() => {
    const flight = B.w,
      t1 = age.clamp(0, flight),
      t0 = age.sub(C.y).clamp(0, flight),
      H = at(t1).toVar(),
      E = at(t0).toVar(),
      M = at(t1.add(t0).mul(0.5)).toVar(),
      R = C.x.mul(smoothstep(-0.001, 0.05, age));
    const d = H.xy.sub(E.xy),
      L = length(d),
      dir = d.add(vec2(1e-5, 0)).div(max(L, 1e-5)),
      side = vec2(dir.y.negate(), dir.x),
      bend = M.xy.sub(H.xy.add(E.xy).mul(0.5)).dot(side);
    const x = mix(L.negate().sub(R), R.mul(1.15), positionGeometry.x.mul(0.5).add(0.5)),
      y = positionGeometry.y.mul(R.mul(1.5).add(bend.abs())),
      z = mix(E.z, H.z, x.div(max(L, 0.001)).add(1).clamp());
    vP.assign(vec4(x, y, L, bend));
    vR.assign(vec4(R, C.w, length(B.xyz).mul(0.35), 0));
    const gone = step(0, age).mul(step(age, flight.add(C.y))); // after the hit the tail catches up with the head
    return cameraWorldMatrix.mul(vec4(vec3(H.xy.add(dir.mul(x)).add(side.mul(y)), z).mul(gone), 1)).xyz;
  })();
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  const spawn = ({ from, vel, flight, radius = 0.22, tail = 0.16, gravity = 0, seed = Math.random(), now = fxTime.value }) =>
    pool.write(from.x, from.y, from.z, now, vel.x, vel.y, vel.z, flight, radius, tail, gravity, seed);
  return { mesh, spawn, clear: pool.clear };
}
