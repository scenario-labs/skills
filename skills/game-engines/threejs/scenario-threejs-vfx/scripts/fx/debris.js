// debris.js: solid chips, lit and shadowed like the set. Flight, spin and one bounce in closed form.
import * as T from 'three/webgpu';
import {
  Fn, attribute, varying, vec3, vec4, smoothstep, step, max, min, select, sin, cos, cross, dot, normalize, positionGeometry, normalGeometry,
  transformNormalToView,
} from 'three/tsl';
import { fxTime, slots } from './core.js';
export function createDebris(
  scene,
  { max: count = 64, material = new T.MeshStandardNodeMaterial({ color: 0x8d8578, roughness: 0.9 }), geometry } = {},
) {
  const src = geometry || new T.DodecahedronGeometry(1, 0),
    g = new T.InstancedBufferGeometry();
  if (src.index) g.setIndex(src.index);
  for (const k in src.attributes) g.setAttribute(k, src.attributes[k]);
  const pool = slots(g, ['fxA', 'fxB', 'fxC'], count),
    A = attribute('fxA', 'vec4'),
    B = attribute('fxB', 'vec4'),
    C = attribute('fxC', 'vec4'),
    m = material.clone(),
    G = 9.8;
  const age = fxTime.sub(A.w),
    floorY = C.y,
    v = B.xyz,
    land = v.y
      .add(
        v.y
          .mul(v.y)
          .add(
            A.y
              .sub(floorY)
              .max(0)
              .mul(2 * G),
          )
          .sqrt(),
      )
      .div(G),
    late = age.sub(land).max(0),
    up2 = land.mul(G).sub(v.y).mul(0.32),
    hop = min(late, up2.mul(2 / G));
  const flat = min(age, land).add(hop.mul(0.45)),
    y = select(age.lessThan(land), A.y.add(v.y.mul(age)).sub(age.mul(age).mul(G / 2)), floorY.add(up2.mul(hop)).sub(hop.mul(hop).mul(G / 2))),
    spin = flat.mul(C.w),
    axis = normalize(vec3(sin(C.z.mul(17)), cos(C.z.mul(29)), sin(C.z.mul(41)).add(0.01)));
  const turn = (p) =>
      p
        .mul(cos(spin))
        .add(cross(axis, p).mul(sin(spin)))
        .add(axis.mul(dot(axis, p)).mul(cos(spin).oneMinus())),
    live = step(0, age).mul(smoothstep(B.w, B.w.mul(0.85), age));
  m.positionNode = Fn(() =>
    turn(positionGeometry.mul(vec3(1, 0.7, 0.85).add(sin(C.z.mul(9)).mul(0.2))))
      .mul(C.x)
      .mul(live)
      .add(vec3(A.x.add(v.x.mul(flat)), y, A.z.add(v.z.mul(flat)))),
  )();
  m.normalNode = varying(transformNormalToView(turn(normalGeometry)));
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.castShadow = mesh.receiveShadow = true;
  scene.add(mesh);
  return {
    mesh,
    clear: pool.clear,
    spawn: ({ at, vel, now = fxTime.value, life = 2.5, size = 0.05, floor = 0, seed = Math.random(), spin: w = 9 }) =>
      pool.write(at.x, at.y, at.z, now, ...vel, life, size, floor + size * 0.5, seed, w),
  };
}
