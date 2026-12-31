// hold.js: effects that last as long as the player wants. A beam with a start, a steady middle and an end; a shield that answers where it is hit.
import * as T from 'three/webgpu';
import {
  Fn, Loop, uniform, uniformArray, varying, texture, float, int, vec2, vec3, vec4, mix, smoothstep, abs, acos, cross, dot, exp, normalize, max,
  positionGeometry, positionLocal, cameraPosition, normalView, positionViewDirection, cameraProjectionMatrix, screenSize, length,
} from 'three/tsl';
import { fxMaterial, fxTime, gapBehind } from './core.js';

// Beam: one flat strip that faces the camera. width: half width of the bright core, in meters. The noise runs along it, the path and the brightness stay still
export function createBeam(scene, { noise, width = 0.05, color = [0.35, 0.9, 3.2], order = 13 } = {}) {
  const a = uniform(new T.Vector3()),
    b = uniform(new T.Vector3()),
    power = uniform(0),
    tint = uniform(new T.Vector3(...color)),
    wide = 5; // the strip is 5 cores wide: the rest is halo
  const reach = length(b.sub(a)),
    more = width * wide, // meters added at both ends, for the glow of the muzzle and of the contact
    across = varying(positionGeometry.y.mul(2)),
    along = varying(
      positionGeometry.x
        .add(0.5)
        .mul(reach.add(more * 2))
        .sub(more),
    ),
    thin = varying(float(1));
  const m = fxMaterial(
    Fn(() => {
      const n = texture(noise, vec2(along.mul(0.35).sub(fxTime.mul(4)), across.mul(0.12))),
        y = abs(across).mul(wide),
        inside = smoothstep(-0.02, 0.05, along).mul(smoothstep(-0.02, 0.05, reach.sub(along))),
        core = smoothstep(1, 0.2, y.div(n.r.mul(1.5).add(0.25))).mul(inside), // the width breathes with the noise: an even edge looks like a neon tube
        glow = exp(y.mul(y).mul(-0.32)).sub(0.0004).max(0).mul(n.b.mul(1.1).add(0.15)).mul(inside);
      const ball = (d, r) => smoothstep(1, 0, length(vec2(d, across.mul(more))).div(r)).pow(2),
        ends = ball(reach.sub(along), more).add(ball(along, more * 0.55).mul(0.6));
      const c = mix(tint, vec3(max(tint.x, max(tint.y, tint.z))), 0.6)
        .mul(core.add(ends.mul(0.8)))
        .add(tint.mul(glow.add(ends)).mul(0.6));
      return vec4(c, core.mul(0.35)).mul(power).mul(thin);
    })(),
  );
  m.positionNode = Fn(() => {
    const dir = normalize(b.sub(a)),
      p = mix(a.sub(dir.mul(more)), b.add(dir.mul(more)), positionGeometry.x.add(0.5)),
      eye = cameraPosition.sub(p),
      side = normalize(cross(dir, eye)),
      px = length(eye).mul(2.6).div(cameraProjectionMatrix.element(1).y.mul(screenSize.y)), // never thinner than 1.3 pixel, the missing width is taken from the light
      half = max(float(width), px);
    thin.assign(float(width).div(half).min(1));
    return p.add(side.mul(half.mul(wide)).mul(positionGeometry.y.mul(2)));
  })();
  const mesh = new T.Mesh(new T.PlaneGeometry(1, 1), m);
  mesh.frustumCulled = false;
  mesh.renderOrder = order;
  mesh.visible = false;
  scene.add(mesh);
  return {
    mesh,
    // since: when it started. until: when it was released, Infinity while it is held. Gives its strength, 0 to 1
    at(now, from, to, since, until = Infinity) {
      const p = Math.min(1, Math.max(0, (now - since) / 0.08)) * Math.min(1, Math.max(0, 1 - (now - until) / 0.12));
      power.value = p;
      mesh.visible = p > 0.002;
      a.value.copy(from);
      b.value.copy(to);
      return p;
    },
  };
}

// Shield: a ball seen by its rim, by the line where it cuts the floor and the bodies, and by the ring of each hit. The middle stays clear: the player sees who is inside
export function createShield(scene, { noise, radius = 1.2, color = [0.25, 0.75, 2.4], hits = 4, order = 12, depth } = {}) {
  const power = uniform(0),
    tint = uniform(new T.Vector3(...color)),
    rows = Array.from({ length: hits }, () => new T.Vector4(0, 1, 0, -1e6)), // direction in the space of the ball, time
    data = uniformArray(rows, 'vec4'),
    v = new T.Vector3();
  let next = 0;
  const m = fxMaterial(
    Fn(() => {
      const n = normalize(positionLocal),
        rim = float(1)
          .sub(abs(dot(normalView, positionViewDirection)))
          .max(0)
          .pow(3),
        cut = smoothstep(0.14, 0, gapBehind(depth).max(0)),
        flow = texture(noise, vec2(n.x.add(n.z).mul(0.6), n.y.mul(0.6).sub(fxTime.mul(0.08)))),
        veins = smoothstep(0.1, 0, abs(flow.b.sub(0.5))),
        blow = float(0).toVar();
      Loop({ start: int(0), end: int(hits), type: 'int' }, ({ i }) => {
        const h = data.element(i),
          age = fxTime.sub(h.w).max(0),
          d = acos(dot(n, h.xyz).clamp(-0.9999, 0.9999)).mul(radius), // meters along the ball, from the point that was hit
          ring = d.sub(age.mul(3.5)).div(0.16);
        blow.addAssign(
          exp(ring.mul(ring).negate())
            .add(smoothstep(0.7, 0, d).mul(veins).mul(1.6))
            .mul(exp(age.mul(-5)))
            .mul(smoothstep(0, 0.001, age)),
        );
      });
      const k = rim.mul(veins.mul(0.5).add(0.5)).add(cut.mul(0.8)).add(blow).add(0.015);
      return vec4(tint.mul(k), k.mul(0.2).min(0.6)).mul(power);
    })(),
  );
  const mesh = new T.Mesh(new T.SphereGeometry(radius, 48, 32), m);
  mesh.renderOrder = order;
  mesh.visible = false;
  scene.add(mesh);
  return {
    mesh,
    // p: world position of the blow
    hit(p, now = fxTime.value) {
      mesh.updateWorldMatrix(true, false);
      mesh.worldToLocal(v.copy(p)).normalize();
      rows[next++ % hits].set(v.x, v.y, v.z, now);
    },
    at(now, since, until = Infinity) {
      const p = Math.min(1, Math.max(0, (now - since) / 0.2)) * Math.min(1, Math.max(0, 1 - (now - until) / 0.15));
      power.value = p;
      mesh.visible = p > 0.002;
      return p;
    },
  };
}
