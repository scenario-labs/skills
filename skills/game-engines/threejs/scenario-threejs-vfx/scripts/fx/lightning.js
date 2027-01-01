// lightning.js: a jagged core with branches, a smooth halo, and a schedule. New path at every stroke, never a tween between two paths.
import * as T from 'three/webgpu';
import {
  Fn, attribute, varying, float, vec3, vec4, mix, smoothstep, max, normalize, cross, length, cameraPosition, cameraProjectionMatrix, screenSize,
  uniform, exp,
} from 'three/tsl';
import { fxMaterial } from './core.js';

const rng = (s) => () => {
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
// midpoint displacement: each halving moves the middle by a share of the segment that is left. .5 keeps kinks at every scale
function jag(a, b, levels, amount, rnd) {
  let pts = [a, b];
  for (let l = 0; l < levels; l++) {
    const out = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      const p = pts[i - 1],
        q = pts[i],
        d = p.distanceTo(q) * amount * (1 + l * 0.12),
        m = p.clone().lerp(q, 0.5 + (rnd() - 0.5) * 0.3);
      m.x += (rnd() - 0.5) * d * 2;
      m.z += (rnd() - 0.5) * d * 2;
      m.y += (rnd() - 0.5) * d * 0.5;
      out.push(m, q);
    }
    pts = out;
  }
  return pts;
}

export function createLightning(scene, { levels = 7, branches = 7, core = 0.024, halo = 0.55, color = [0.55, 0.75, 1.6], order = 16 } = {}) {
  const N = 2 ** levels + 1,
    B = 2 ** (levels - 2) + 1,
    H = 13,
    rows = N + branches * B + H,
    g = new T.BufferGeometry(),
    pos = new Float32Array(rows * 6),
    tan = new Float32Array(rows * 6),
    info = new Float32Array(rows * 8),
    idx = [];
  let r0 = 0;
  for (const n of [N, ...Array(branches).fill(B), H]) {
    for (let j = 0; j < n - 1; j++) {
      const a = (r0 + j) * 2;
      idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3);
    }
    r0 += n;
  }
  g.setIndex(idx);
  [
    ['position', pos, 3],
    ['tangentDir', tan, 3],
    ['info', info, 4],
  ].forEach(([k, d, n]) => g.setAttribute(k, new T.BufferAttribute(d, n)));
  const uPower = uniform(0),
    uReach = uniform(0),
    uColor = uniform(new T.Vector3(...color)),
    info4 = attribute('info', 'vec4'),
    v = varying(info4),
    thin = varying(float(1));
  const m = fxMaterial(
    Fn(() => {
      const across = v.x.abs().oneMinus(),
        shown = smoothstep(v.y.sub(0.02), v.y, uReach),
        isHalo = v.w,
        main = v.z;
      const line = smoothstep(0, 0.55, across),
        glow = exp(v.x.mul(v.x).mul(-5.5))
          .sub(0.004)
          .max(0)
          .mul(smoothstep(0, 0.06, v.y))
          .mul(smoothstep(1, 0.72, v.y).mul(0.94).add(0.06))
          .mul(smoothstep(1, 0.97, v.y));
      const white = mix(uColor.mul(4), vec3(9, 9.6, 11), smoothstep(0.05, 0.5, uPower)),
        c = mix(mix(uColor.mul(5), white, main).mul(line).mul(thin), uColor.mul(glow).mul(0.75), isHalo);
      return vec4(c.mul(uPower).mul(shown), 0);
    })(),
  );
  m.positionNode = Fn(() => {
    const p = attribute('position', 'vec3'),
      eye = cameraPosition.sub(p),
      side = normalize(cross(attribute('tangentDir', 'vec3'), eye));
    const z = length(eye),
      px = z.mul(2.6).div(cameraProjectionMatrix.element(1).y.mul(screenSize.y)); // half width in meters of 1.3 pixel
    const want = mix(float(core).mul(mix(0.45, info4.y.mul(-0.45).add(1.2), info4.z)), float(halo), info4.w),
      w = max(want, px);
    thin.assign(want.div(w).mul(0.5).add(0.5));
    return p.add(side.mul(w).mul(info4.x));
  })();
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  mesh.visible = false;
  scene.add(mesh);
  const t = new T.Vector3();
  let shape = null;
  function put(row, pts, from, to, main, isHalo) {
    pts.forEach((p, j) => {
      t.subVectors(pts[Math.min(pts.length - 1, j + 1)], pts[Math.max(0, j - 1)]).normalize();
      for (const o of [0, 1]) {
        const i = (row + j) * 2 + o;
        p.toArray(pos, i * 3);
        t.toArray(tan, i * 3);
        info.set([o * 2 - 1, from + ((to - from) * j) / (pts.length - 1), main, isHalo], i * 4);
      }
    });
    return row + pts.length;
  }
  function path(from, to, seed) {
    const key = seed + from.toArray().join() + to.toArray().join();
    if (key === shape) return;
    shape = key;
    const rnd = rng(seed),
      main = jag(from, to, levels, 0.16, rnd);
    let row = put(0, main, 0, 1, 1, 0);
    for (let k = 0; k < branches; k++) {
      const i = Math.floor((0.12 + (0.74 * (k + rnd())) / branches) * (N - 1)),
        p = main[i],
        left = to.distanceTo(p),
        a = rnd() * 6.28,
        len = left * (0.2 + 0.35 * rnd()),
        q = p.clone().add(
          t
            .set(Math.cos(a) * 0.6, -1, Math.sin(a) * 0.6)
            .normalize()
            .multiplyScalar(len),
        );
      const u = i / (N - 1);
      row = put(row, jag(p, q, levels - 2, 0.2, rnd), u, Math.min(1, u + 0.35), 0.25, 0);
    }
    // the halo follows the smoothed path: on the jagged one its wide strip folds over itself and shows bright triangles
    const soft = Array.from({ length: H }, (_, j) => {
      const c = (j / (H - 1)) * (N - 1),
        s = new T.Vector3();
      let w = 0;
      for (let k = -5; k <= 5; k++) {
        const i = Math.round(c + k);
        if (i < 0 || i >= N) continue;
        s.add(main[i]);
        w++;
      }
      return s.multiplyScalar(1 / w);
    });
    put(row, soft, 0, 1, 1, 1);
    for (const k in g.attributes) g.attributes[k].needsUpdate = true;
  }
  // time since the call: leader goes down in 60 ms, first stroke, then two weaker ones on NEW paths with dark gaps
  const strokes = [
    [0.06, 1, 0.055],
    [0.15, 0.55, 0.04],
    [0.235, 0.3, 0.05],
  ];
  // count: 1 stroke instead of 3 when the player asks for fewer flashes
  function at(time, from, to, seed = 1, count = 3) {
    let power = 0,
      reach = 1,
      n = 0;
    if (time >= 0 && time < 0.06) {
      reach = (time / 0.06) ** 1.4;
      power = 0.16;
    }
    for (const [i, [s, p, d]] of strokes.slice(0, count).entries())
      if (time >= s) {
        n = i;
        power = p * Math.exp(-(time - s) / d) * (time - s < 0.02 ? 1 : 0.8);
      }
    if (time > 0.42 || time < 0) power = 0;
    mesh.visible = power > 0.004;
    if (mesh.visible) path(from, to, seed * 31 + n);
    uPower.value = power;
    uReach.value = reach * 1.03;
    return time < 0.06 ? 0 : power;
  } // returns the light to give the scene
  return { mesh, at };
}
