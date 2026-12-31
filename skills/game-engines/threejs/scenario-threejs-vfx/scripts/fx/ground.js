// ground.js: marks on the floor and the light of an effect.
import * as T from 'three/webgpu';
import { DecalGeometry } from 'three/addons/geometries/DecalGeometry.js';
import {
  Fn, uniform, uv, texture, float, vec2, vec3, vec4, smoothstep, step, max, abs, length, dot, cross, normalize, select, screenUV, screenSize,
  cameraWorldMatrix, cameraProjectionMatrixInverse, getViewPosition,
} from 'three/tsl';
import { fxMaterial, fxTime, sceneDepth, fireColor } from './core.js';

// A thin box projected on what is under it, through the depth buffer. No mesh to cut, one draw call, works on any flat or lightly bumpy floor.
export function createGroundMarks(scene, { max: count = 8, thickness = 0.3, paint, depth = sceneDepth }) {
  const unit = new T.BoxGeometry(1, 1, 1),
    marks = [];
  let next = 0;
  for (let i = 0; i < count; i++) {
    const inv = uniform(new T.Matrix4()),
      born = uniform(-1e6),
      life = uniform(1),
      seed = uniform(0),
      world = (o) => {
        const u = screenUV.add(o.div(screenSize));
        return cameraWorldMatrix.mul(vec4(getViewPosition(u, depth.sample(u).r, cameraProjectionMatrixInverse), 1)).xyz;
      };
    const m = fxMaterial(
      Fn(() => {
        const w = world(vec2(0)).toVar(),
          q = inv.mul(vec4(w, 1)).xyz.mul(2).toVar(),
          inside = step(max(abs(q.x), max(abs(q.y), abs(q.z))), 1);
        // the normal comes from the closer neighbor on each axis: the feet and the walls inside the box stay clean
        const pick = (o) => {
            const a = world(o).sub(w).toVar(),
              b = w.sub(world(o.negate())).toVar();
            return select(dot(a, a).lessThan(dot(b, b)), a, b);
          },
          N = normalize(cross(pick(vec2(1, 0)), pick(vec2(0, 1)))),
          k = inside.mul(smoothstep(0.55, 0.85, abs(N.y)));
        return paint(q.xz, fxTime.sub(born), seed, fxTime.sub(born).div(life).clamp()).mul(k);
      })(),
      { depthTest: false, side: T.BackSide },
    );
    const o = new T.Mesh(unit, m);
    o.visible = false;
    o.renderOrder = 1;
    o.frustumCulled = false;
    scene.add(o);
    marks.push({ o, inv, born, life, seed });
  }
  return {
    marks,
    put({ at, radius = 1, life = 6, turn = Math.random() * 6.28, now = fxTime.value }) {
      const k = marks[next++ % count];
      k.o.position.copy(at);
      k.o.rotation.y = turn;
      k.o.scale.set(radius * 2, thickness, radius * 2);
      k.o.updateMatrixWorld();
      k.inv.value.copy(k.o.matrixWorld).invert();
      k.born.value = now;
      k.life.value = life;
      k.seed.value = turn;
      k.o.visible = true;
      k.end = now + life;
      k.from = now;
    },
    update(now = fxTime.value) {
      for (const k of marks) k.o.visible = now >= k.from && now < k.end;
    },
    clear() {
      for (const k of marks) {
        k.o.visible = false;
        k.end = k.from = -1;
      }
    },
  };
}
// paint(q in -1..1, seconds, seed, share of the life) gives a premultiplied color
export const scorch = (noise) => (q, t, seed, u) => {
  const n = texture(noise, q.mul(0.33).add(vec2(seed, seed.mul(1.7)))),
    f = texture(noise, q.mul(0.95).add(seed)).b,
    r = length(q).add(n.r.sub(0.5).mul(0.6)).add(f.sub(0.5).mul(0.22)),
    soot = smoothstep(0.92, 0.3, r)
      .mul(smoothstep(0, 0.06, t))
      .mul(smoothstep(1, 0.75, u)),
    heat = smoothstep(0.09, 0, abs(f.sub(0.5)))
      .mul(smoothstep(0.62, 0.2, r))
      .mul(smoothstep(1.6, 0.1, t))
      .mul(step(0, t));
  return vec4(
    vec3(0.01, 0.008, 0.008)
      .mul(soot)
      .add(fireColor(heat.mul(0.72))),
    soot.mul(0.9),
  );
};

// A mark on a static mesh (wall, column, crate): DecalGeometry cuts the triangles once, then it costs a small mesh. The mesh needs its world matrix
export function markWall(scene, mesh, { at, normal, size = 0.8, turn = 0, seed = 1, now = fxTime.value, life = 20, paint }) {
  const o = new T.Object3D();
  o.position.copy(at);
  o.lookAt(at.clone().add(normal));
  o.rotateZ(turn);
  mesh.updateWorldMatrix(true, false);
  const g = new DecalGeometry(mesh, at, o.rotation, new T.Vector3(size, size, size * 0.5)),
    born = uniform(now),
    age = fxTime.sub(born),
    m = fxMaterial(Fn(() => paint(uv().sub(0.5).mul(2), age, float(seed), age.div(life).clamp()))(), {
      polygonOffset: true,
      polygonOffsetFactor: -4,
      polygonOffsetUnits: -4,
      side: T.FrontSide,
    });
  const d = new T.Mesh(g, m);
  d.renderOrder = 1;
  scene.add(d);
  return d;
} // the owner removes it and disposes the geometry and the material at the end of life

// Effect lights: created once, at load, intensity 0 between two shots. Adding a light later compiles every lit material again.
export function createFxLights(scene, { count = 2, shadow = false } = {}) {
  const pool = Array.from({ length: count }, () => {
      const l = new T.PointLight(0xffffff, 0, 14, 1.8);
      l.castShadow = shadow;
      scene.add(l);
      return { l };
    }),
    list = [];
  // candela for an effect of radius r: about 28 * r * r at night, 4 times more in the sun. attack 1 frame, then a fall in 1 / t
  // hold: seconds at the peak before the fall, for what lasts (portal, beam, healing). Without it a lamp is at 7 % of its peak halfway through its life
  // key: a name, for a lamp that is fired again at each frame. It replaces the last one of that name instead of adding a second
  const fire = ({ at, color = 0xff8a3a, peak = 90, life = 0.5, hold = 0, now = fxTime.value, key }) => {
    const old = key ? list.findIndex((q) => q.key === key) : -1;
    if (old >= 0) list.splice(old, 1);
    list.push({ at: at.clone(), color: new T.Color(color), t: now, life, hold, peak, key });
    if (list.length > 64) list.shift();
  };
  // ten blasts at once: the strongest living ones get the lamps, the others go without. Nobody counts them
  const update = (now = fxTime.value) => {
    const on = [];
    for (const q of list) {
      const u = Math.max(0, now - q.t - q.hold) / q.life;
      if (now >= q.t && u <= 1) on.push([(q.peak * (1 - u) ** 2 * (1 + 0.18 * Math.sin(now * 91))) / (1 + 5 * u), q]);
    }
    on.sort((a, b) => b[0] - a[0]);
    pool.forEach(({ l }, i) => {
      const e = on[i];
      l.intensity = e ? e[0] : 0;
      if (e) {
        l.position.copy(e[1].at);
        l.color.copy(e[1].color);
      }
    });
  };
  return {
    fire,
    update,
    pool,
    clear: () => {
      list.length = 0;
      for (const { l } of pool) l.intensity = 0;
    },
  };
}
