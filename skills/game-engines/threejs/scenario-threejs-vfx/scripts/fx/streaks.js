// streaks.js: sparks, embers and water drops. A streak joins where the drop was to where it is: it always points along its path.
import * as T from 'three/webgpu';
import {
  Fn, attribute, varying, uv, float, vec2, vec3, vec4, mix, smoothstep, step, exp, max, min, normalize, positionGeometry, cameraViewMatrix,
  cameraWorldMatrix, cameraProjectionMatrix, screenSize,
} from 'three/tsl';
import { fxMaterial, fxTime, fxSun, fxSky, soft, slots, quad } from './core.js';

export function createStreaks(scene, { max: count = 512, order = 14, water = false, depth } = {}) {
  const g = quad(),
    pool = slots(g, ['fxA', 'fxB', 'fxC', 'fxD'], count),
    A = attribute('fxA', 'vec4'),
    B = attribute('fxB', 'vec4'),
    C = attribute('fxC', 'vec4'),
    D = attribute('fxD', 'vec4');
  const at = (t) => {
    const k = max(D.w, 0.001),
      s = exp(k.mul(t).negate()).oneMinus().div(k);
    return A.xyz.add(B.xyz.mul(s)).sub(vec3(0, C.z.mul(0.5).mul(t).mul(t), 0));
  };
  const age = fxTime.sub(A.w),
    u = age.div(B.w),
    live = step(0, u).mul(step(u, 1)),
    vU = varying(vec4(u, C.w, 1, 0)),
    vD = varying(D),
    thin = varying(float(1));
  const m = fxMaterial(
    Fn(() => {
      const p = uv().sub(0.5).mul(2),
        along = p.x.mul(0.5).add(0.5).clamp(),
        across = float(1).sub(p.y.abs()),
        t = vU.x.clamp();
      if (water) {
        // a drop: round head, thin tail
        const wide = smoothstep(0, 0.75, along).mul(smoothstep(1, 0.86, along)),
          k = p.y.abs().div(wide.max(0.05)),
          a = smoothstep(1, 0.55, k)
            .mul(smoothstep(1, 0.8, t))
            .mul(thin)
            .mul(0.85),
          shine = smoothstep(0.55, 0.1, p.y.sub(0.25).abs()).mul(smoothstep(0.5, 0.9, along));
        return vec4(
          fxSky
            .mul(1.1)
            .add(fxSun.mul(shine.mul(1.5).add(0.08)))
            .mul(vD.rgb)
            .mul(a),
          a.mul(0.6),
        );
      }
      const body = smoothstep(0, 1, across).mul(along.pow(1.5)),
        cool = t.oneMinus(); // white first, then the tint, then red
      return vec4(
        mix(vD.rgb.mul(vec3(1, 0.45, 0.3)), mix(vD.rgb, vec3(max(vD.r, max(vD.g, vD.b))), 0.5), cool.pow(2))
          .mul(body)
          .mul(cool.pow(1.3))
          .mul(thin)
          .mul(depth ? soft(float(0.05), depth) : 1),
        0,
      );
    })(),
  );
  m.positionNode = Fn(() => {
    const t1 = min(age, B.w),
      t0 = max(t1.sub(C.y), 0),
      floorY = C.w,
      w1 = at(t1).toVar(),
      w0 = at(t0).toVar();
    w1.y.assign(max(w1.y, floorY));
    w0.y.assign(max(w0.y, floorY));
    const v1 = cameraViewMatrix.mul(vec4(w1, 1)).xyz.toVar(),
      v0 = cameraViewMatrix.mul(vec4(w0, 1)).xyz.toVar(),
      d = v1.xy.sub(v0.xy).add(vec2(1e-5, 0)),
      dir = normalize(d),
      side = vec2(dir.y.negate(), dir.x);
    // never under 1.3 px: a thinner streak flickers. The missing width is taken from the light instead
    const px = v1.z.negate().mul(2).div(cameraProjectionMatrix.element(1).y.mul(screenSize.y)).mul(1.3),
      half = max(C.x, px);
    thin.assign(C.x.div(half));
    const P = mix(v0, v1, positionGeometry.x.mul(0.5).add(0.5)).add(
      vec3(dir.mul(positionGeometry.x).mul(half).add(side.mul(positionGeometry.y).mul(half)), 0),
    );
    return cameraWorldMatrix.mul(vec4(P.mul(live), 1)).xyz; // positionNode, not vertexNode: positionView, hence soft(), only follows the first
  })();
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  const spawn = ({
    at: p,
    vel,
    now = fxTime.value,
    delay = 0,
    life = 0.5,
    width = 0.012,
    stretch = 0.035,
    gravity = 9.8,
    floor = -1e3,
    color = [6, 2.6, 0.5],
    drag = 1.5,
  }) => pool.write(p.x, p.y, p.z, now + delay, ...vel, life, width, stretch, gravity, floor, ...color, drag);
  return { mesh, spawn, clear: pool.clear };
}
