// sheets.js: flipbook particles for fire, smoke and dust. One draw call per sheet, whatever the number of effects.
import * as T from 'three/webgpu';
import {
  Fn, attribute, varying, uv, texture, float, vec2, vec3, vec4, mix, smoothstep, floor, fract, step, sin, cos, exp, log, max, min, select,
  positionGeometry, cameraWorldMatrix,
} from 'three/tsl';
import { fxMaterial, fxTime, fxSun, fxSky, soft, fireColor, slots, quad } from './core.js';

export function createSheet(scene, { map, info, noise, max: count = 128, order = 10, depth, fade = 0.5, curl = 0.07, edge = 0.62, light }) {
  map.colorSpace = T.NoColorSpace;
  map.wrapS = map.wrapT = T.ClampToEdgeWrapping;
  const g = quad(),
    pool = slots(g, ['fxA', 'fxB', 'fxC', 'fxD', 'fxE'], count),
    stands = info.stands === 'bottom edge',
    N = info.frames;
  const A = attribute('fxA', 'vec4'),
    B = attribute('fxB', 'vec4'),
    C = attribute('fxC', 'vec4'),
    D = attribute('fxD', 'vec4'),
    E = attribute('fxE', 'vec4');
  const age = fxTime.sub(A.w),
    u = age.div(B.w).toVar(),
    live = step(0, u).mul(step(u, 0.9999));
  const vU = varying(vec4(u, C.w, D.x, D.w)),
    vE = varying(E),
    vS = varying(vec2(age, B.w.sub(age))),
    vFlip = varying(step(0.5, fract(C.w.mul(13.7))));
  // closed form: drag eats the push, size follows a log curve (half of the growth in the first sixth of the life)
  const travel = select(D.y.greaterThan(0.001), exp(D.y.mul(age).negate()).oneMinus().div(max(D.y, 0.001)), age),
    size = mix(C.x, C.y, log(u.clamp().mul(30).add(1)).div(Math.log(31))).mul(live);
  const center = A.xyz
      .add(B.xyz.mul(travel))
      .add(vec3(0, D.z.mul(age), 0))
      .toVar(),
    right = cameraWorldMatrix.element(0).xyz,
    up = stands ? vec3(0, 1, 0) : cameraWorldMatrix.element(1).xyz;
  const p = stands ? positionGeometry.xy.add(vec2(0, 1)) : positionGeometry.xy,
    c = cos(C.z),
    s = sin(C.z),
    tall = info.frame[1] / info.frame[0];
  const q = vec2(p.x.mul(c).sub(p.y.mul(s)), p.x.mul(s).add(p.y.mul(c)))
    .mul(vec2(1, tall))
    .mul(size);
  const m = fxMaterial(
    Fn(() => {
      const t = vU.x.clamp(),
        frame = (
          info.loop
            ? fxTime
                .mul(30)
                .add(vU.y.mul(N * 7))
                .mod(N)
            : t.mul(N - 1)
        ).toVar(),
        f0 = floor(frame),
        k = fract(frame);
      const x = mix(uv().x, uv().x.oneMinus(), vFlip),
        warp = texture(
          noise,
          uv()
            .mul(vec2(1.1, 1.1 * tall))
            .add(vec2(vU.y.mul(5.3), fxTime.mul(-0.12))),
        ),
        wx = warp.b.sub(0.5).mul(curl),
        wy = warp.r.sub(0.5).mul(curl); // the lookup is bent a little: round lobes get folds the bake is too coarse to hold
      const cell = (f) => {
        const col = f.mod(info.cols),
          row = floor(f.div(info.cols));
        return vec2(
          col.add(x.add(wx).clamp(0.004, 0.996)).div(info.cols),
          float(1).sub(row.add(uv().y.oneMinus().add(wy).clamp(0.004, 0.996)).div(info.rows)),
        );
      };
      const next = info.loop ? f0.add(1).mod(N) : min(f0.add(1), N - 1),
        tex = mix(texture(map, cell(f0)), texture(map, cell(next)), k).toVar();
      // grain: the sheet gives the big forms, scrolling noise gives the edge the sheet has no pixels for
      const n = texture(
          noise,
          uv()
            .mul(vec2(0.55, 0.55 * tall))
            .add(vec2(vU.y, vU.y.mul(3.1).sub(fxTime.mul(info.loop ? 0.55 : 0.06)))),
        ),
        grain = n.b.mul(0.6).add(n.r.mul(0.4));
      const a = smoothstep(0.03, edge, tex.r.sub(grain.oneMinus().mul(tex.r.oneMinus()).mul(0.75)))
        .mul(tex.r.mul(0.35).add(0.65))
        .mul(vE.w)
        .toVar();
      // an opacity that dies in the last fifth of the life hides a sheet that does not end empty
      a.mulAssign(info.loop ? smoothstep(0, 0.15, vS.x).mul(smoothstep(0, 0.25, vS.y)) : smoothstep(1, 0.85, t)); // a loop fades in seconds: its life can be endless
      if (fade) a.mulAssign(soft(float(fade), depth));
      const lit = vE.rgb.mul(fxSun.mul(tex.g.mul(grain.mul(0.55).add(0.72)).pow(1.2)).add(fxSky.mul(tex.g.mul(0.5).add(0.5)))).toVar(),
        heat = tex.b.mul(vU.z).mul(grain.mul(1.1).add(0.42));
      const burn = light ? light(tex.g) : vec3(0);
      lit.mulAssign(smoothstep(0.45, 0.12, heat)); // burning gas shows its own light, not the light it receives: without this line fire turns salmon
      return vec4(lit.mul(vU.w).add(vE.rgb.mul(burn).mul(vU.w)).add(fireColor(heat)).mul(a), a.mul(vU.w));
    })(),
  );
  m.positionNode = Fn(() => center.add(right.mul(q.x)).add(up.mul(q.y)))();
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  // cover: 1 hides what is behind (smoke, dust), 0 only adds light (flame at night), .5 for a flame that must hold in daylight
  // turn: keep it under .35 rad, the light of the sheet comes from above. Variety comes from the mirror, the seed and the grain
  mesh.userData.spawn = ({
    at,
    vel = [0, 0, 0],
    now = fxTime.value,
    delay = 0,
    life = 1,
    size = [0.5, 1.5],
    turn = 0,
    seed = Math.random(),
    heat = 1,
    drag = 3,
    rise = 0,
    cover = 1,
    tint = [1, 1, 1],
    opacity = 1,
  }) => pool.write(at.x, at.y, at.z, now + delay, ...vel, life, size[0], size[1], turn, seed, heat, drag, rise, cover, ...tint, opacity);
  return { mesh, spawn: mesh.userData.spawn, clear: pool.clear };
}
export async function loadSheet(url) {
  const [map, info] = await Promise.all([new T.TextureLoader().loadAsync(url + '.png'), fetch(url + '.json').then((r) => r.json())]);
  return { map, info };
}
