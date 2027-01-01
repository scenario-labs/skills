// trails.js: a blade trail (two known edges) and a camera-facing ribbon (one known point) that never twists.
import * as T from 'three/webgpu';
import { Fn, attribute, varying, texture, vec2, vec3, vec4, mix, smoothstep, max, pow, uniform } from 'three/tsl';
import { fxMaterial, fxTime } from './core.js';

const strip = (rows) => {
  const g = new T.BufferGeometry(),
    idx = [];
  for (let j = 0; j < rows - 1; j++) {
    const a = j * 2;
    idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3);
  }
  g.setIndex(idx);
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(rows * 6), 3));
  g.setAttribute('info', new T.BufferAttribute(new Float32Array(rows * 8), 4));
  return g;
};
const spline = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);

// Blade: give the hilt and the tip once per frame. Between two frames a fast sword turns 30 degrees or more: the spline rounds the corners.
export function createBladeTrail(scene, { noise, life = 0.16, samples = 24, between = 5, color = [1.1, 2.6, 5], cover = 0.12, order = 13 }) {
  const rows = (samples - 1) * between + 1,
    g = strip(rows),
    P = g.attributes.position,
    I = g.attributes.info,
    hist = [],
    uColor = uniform(new T.Vector3(...color));
  const m = fxMaterial(
    Fn(() => {
      const i = varying(attribute('info', 'vec4')),
        age = i.x.clamp(),
        v = i.y.clamp(),
        arc = i.z,
        power = i.w; // v: 0 hilt, 1 tip
      const n = texture(noise, vec2(arc.mul(0.35), v.mul(0.9))).r,
        streak = texture(noise, vec2(arc.mul(0.12), v.mul(2.3).add(0.37))).b;
      const eaten = smoothstep(age.mul(1.15).sub(0.12), age.mul(1.15).add(0.22), v.sub(n.sub(0.5).mul(0.35))); // it dies from the hilt to the tip, along the grain
      const edge = smoothstep(0.8, 0.97, v).mul(smoothstep(1, 0.985, v)),
        body = pow(v, 2.2).mul(streak.mul(0.9).add(0.25)),
        lead = smoothstep(0.16, 0, age).mul(0.8).mul(v);
      const a = eaten
          .mul(power)
          .mul(smoothstep(1, 0.7, age))
          .toVar(),
        k = body.mul(0.55).add(edge.mul(1.5)).add(lead).mul(a);
      return vec4(mix(uColor, vec3(max(uColor.x, max(uColor.y, uColor.z))), edge.mul(age.oneMinus()).mul(0.85)).mul(k), k.mul(cover));
    })(),
  );
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  const a = new T.Vector3(),
    b = new T.Vector3();
  // gate: 1 inside the strike window of the clip, 0 outside. A recovery is as fast as a cut: left open, it draws a bigger arc than the hit
  // speed gate: under 6 m/s at the tip a sword leaves no light. Without it an idle pose draws a stain
  function push(hilt, tip, now = fxTime.value, gate = 1) {
    const last = hist[0],
      v = last ? tip.distanceTo(last.t) / Math.max(1e-3, now - last.now) : 0;
    hist.unshift({ h: hilt.clone(), t: tip.clone(), now, p: gate * Math.min(1, Math.max(0, (v - 6) / 8)) });
    if (hist.length > samples) hist.pop();
  }
  function update(now = fxTime.value) {
    const n = hist.length;
    let arc = 0;
    if (n < 2) {
      g.setDrawRange(0, 0);
      return;
    }
    for (let r = 0; r < rows; r++) {
      const f = Math.min(r / between, n - 1.001),
        i = f | 0,
        t = f - i,
        q = [i - 1, i, i + 1, i + 2].map((k) => hist[Math.min(n - 1, Math.max(0, k))]);
      for (const [o, key] of [
        [0, 'h'],
        [1, 't'],
      ]) {
        const [A, B, C, D] = q.map((x) => x[key]);
        P.setXYZ(r * 2 + o, spline(A.x, B.x, C.x, D.x, t), spline(A.y, B.y, C.y, D.y, t), spline(A.z, B.z, C.z, D.z, t));
      }
      a.fromBufferAttribute(P, r * 2 + 1);
      if (r) arc += a.distanceTo(b);
      b.copy(a);
      const age = (now - (q[1].now + (q[2].now - q[1].now) * t)) / life,
        p = q[1].p + (q[2].p - q[1].p) * t;
      I.setXYZW(r * 2, age, 0, arc, p);
      I.setXYZW(r * 2 + 1, age, 1, arc, p);
    }
    P.needsUpdate = I.needsUpdate = true;
    g.setDrawRange(0, (rows - 1) * 6);
  }
  return {
    mesh,
    push,
    update,
    clear: () => {
      hist.length = 0;
    },
    color: uColor,
  };
}

// Ribbon behind a moving point. The side of each segment is chosen from the tail to the head and carried along: the rails cannot swap.
export function createRibbon(
  scene,
  { noise, width = 0.16, life = 0.6, points = 48, spacing = 0.16, color = [3, 0.9, 0.15], cover = 0.25, order = 11 },
) {
  const g = strip(points),
    P = g.attributes.position,
    I = g.attributes.info,
    hist = [],
    COS = Math.cos((25 * Math.PI) / 180);
  let last,
    count = 0;
  const m = fxMaterial(
    Fn(() => {
      const i = varying(attribute('info', 'vec4')),
        age = i.x.clamp(),
        v = i.y.mul(2).sub(1).abs().oneMinus(),
        n = texture(noise, vec2(i.z.mul(0.3), i.y.mul(0.4).add(0.2)));
      const a = smoothstep(0, 0.5, v.sub(n.r.mul(0.7).mul(age.add(0.2)))).mul(pow(age.oneMinus(), 1.5));
      return vec4(
        vec3(...color)
          .mul(a)
          .mul(v.mul(0.8).add(0.3)),
        a.mul(cover),
      );
    })(),
  );
  const mesh = new T.Mesh(g, m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  scene.add(mesh);
  const dir = new T.Vector3(),
    eye = new T.Vector3(),
    side = new T.Vector3(),
    prev = new T.Vector3(),
    lens = new T.Vector3();
  // keep the PREVIOUS position when the point has moved by one spacing, or turned by 25 degrees: no cut corner, no swimming
  function push(p, now = fxTime.value) {
    if (last) {
      const h = hist[0],
        d = h ? last.p.distanceTo(h.p) : 1e9;
      let turn = false;
      if (h && d > spacing * 0.2) turn = dir.subVectors(last.p, h.p).normalize().dot(eye.subVectors(p, last.p).normalize()) < COS;
      if (d > spacing || turn) {
        hist.unshift(last);
        if (hist.length > points - 1) hist.pop();
      }
    }
    last = { p: p.clone(), now };
  }
  function update(camera, now = fxTime.value) {
    const all = last ? [last, ...hist] : [],
      n = all.length;
    count = n;
    if (n < 2) {
      g.setDrawRange(0, 0);
      return;
    }
    let arc = 0;
    prev.set(0, 0, 0);
    camera.getWorldPosition(lens); // camera.position is local: wrong when the camera rides on something
    const sides = [];
    for (let j = n - 1; j >= 0; j--) {
      dir.subVectors(all[Math.max(0, j - 1)].p, all[Math.min(n - 1, j + 1)].p);
      side.crossVectors(dir, eye.subVectors(lens, all[j].p));
      if (side.lengthSq() < 1e-8) side.copy(prev);
      side.normalize();
      if (side.dot(prev) < 0) side.negate();
      prev.copy(side);
      sides[j] = side.clone();
    }
    for (let j = 0; j < n; j++) {
      const q = all[j],
        age = (now - q.now) / life,
        w = width * (1 - 0.65 * Math.min(1, age));
      if (j) arc += q.p.distanceTo(all[j - 1].p);
      for (const o of [0, 1]) {
        const k = o * 2 - 1;
        P.setXYZ(j * 2 + o, q.p.x + sides[j].x * w * k, q.p.y + sides[j].y * w * k, q.p.z + sides[j].z * w * k);
        I.setXYZW(j * 2 + o, age, o, arc, 1);
      }
    }
    P.needsUpdate = I.needsUpdate = true;
    g.setDrawRange(0, (n - 1) * 6);
  }
  return {
    mesh,
    push,
    update,
    clear: () => {
      hist.length = 0;
      last = null;
    },
    get count() {
      return count;
    },
  };
}
