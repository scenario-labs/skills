// shapes.js: shapes drawn by a formula, no texture to make. A standing portal, a healing veil, a ring of signs for the floor.
import * as T from 'three/webgpu';
import {
  Fn, uniform, uv, texture, vec2, vec3, vec4, mix, smoothstep, step, abs, sin, cos, atan, length, fract, floor, pow, positionWorld,
  cameraPosition, normalWorld, normalize, dot, select, frontFacing, modelWorldMatrixInverse, float,
} from 'three/tsl';
import { fxMaterial, fxTime, soft } from './core.js';

// Portal: one field gives the rim, its tongues and the hole. open: 0 to 1. The place behind is a picture (map), seen with parallax
export function createPortal(scene, { noise, width = 1.3, height = 2.1, color = [0.35, 0.9, 3.2], map, order = 9 }) {
  const open = uniform(0),
    tint = uniform(new T.Vector3(...color)),
    R = Math.min(width, height) / 2;
  const m = fxMaterial(
    Fn(() => {
      const p = uv().sub(0.5).mul(2.8).toVar(),
        a = atan(p.y, p.x),
        r = length(p).add(1e-4),
        turn = fxTime.mul(0.9),
        dir = p.div(r);
      const n = texture(noise, dir.mul(0.32).add(vec2(turn.mul(0.13), r.mul(0.55).sub(turn.mul(0.35))))),
        n2 = texture(noise, dir.mul(0.9).add(vec2(r.mul(0.8).sub(turn.mul(0.8)), 0.37)));
      const edge = r.sub(open).add(n.r.sub(0.5).mul(0.2)).add(n2.b.sub(0.5).mul(0.12)).toVar(); // 0 on the rim, under 0 inside
      const eye = modelWorldMatrixInverse.mul(vec4(cameraPosition, 1)).xyz,
        look = eye.xy.div(eye.z.abs().max(0.2)).negate(); // depth: the inside slides against the rim when the camera moves
      const inside = smoothstep(0.0, -0.1, edge),
        q = p.add(look.mul(0.55)),
        qr = length(q),
        swirl = texture(noise, vec2(atan(q.y, q.x).div(6.2832).mul(2).add(qr.mul(0.9)).sub(turn.mul(0.12)), qr.mul(0.6).add(turn.mul(0.25))));
      const place = map
        ? texture(
            map,
            p
              .mul(0.36)
              .add(look.mul(0.22))
              .add(0.5)
              .add(
                n.rb
                  .sub(0.5)
                  .mul(0.03)
                  .mul(smoothstep(-0.5, 0, edge)),
              ),
          ).rgb
        : tint
            .mul(swirl.r.mul(swirl.r).mul(0.5))
            .mul(smoothstep(0, 0.9, qr))
            .add(tint.mul(0.012));
      const rim = smoothstep(0.13, 0, abs(edge)),
        hot = smoothstep(0.035, 0, abs(edge.add(0.012))),
        tongue = smoothstep(0.34, 0, edge)
          .mul(step(0, edge))
          .mul(smoothstep(0.45, 0.75, n2.b)),
        haze = smoothstep(0.0, -0.45, edge).oneMinus().mul(inside);
      const light = tint.mul(rim.mul(rim).mul(0.9).add(tongue.mul(0.8)).add(haze.mul(0.35))).add(mix(tint, vec3(tint.z), 0.7).mul(hot).mul(1.5)),
        alive = smoothstep(0, 0.06, open),
        box = smoothstep(1.4, 1.2, r); // box: the tongues fade before the edge of the quad
      return vec4(place.mul(inside).add(light).mul(alive).mul(box), inside.mul(alive).add(rim.mul(0.25).mul(alive)).clamp());
    })(),
  );
  const mesh = new T.Mesh(new T.PlaneGeometry(1, 1), m);
  mesh.scale.set(width * 1.4, height * 1.4, 1);
  mesh.renderOrder = order;
  mesh.visible = false;
  scene.add(mesh);
  // 0.45 s to open with one overshoot, 0.25 s to close: it closes faster than it opens
  function at(time, life) {
    const x = Math.min(1, Math.max(0, time / 0.45)),
      grow = 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2,
      end = Math.min(1, Math.max(0, (life - time) / 0.25));
    open.value = time < 0 || time > life ? 0 : grow * end ** 1.6;
    mesh.visible = open.value > 0.002;
    return open.value;
  }
  return { mesh, at, open, radius: R };
}

// Veil: light that climbs behind a body, faint in front of it. An open cylinder whose silhouette fades, broken by the noise
export function createVeil(scene, { noise, color = [0.35, 1.9, 0.75], radius = 0.55, height = 2, order = 11, depth }) {
  const u = uniform(0),
    tint = uniform(new T.Vector3(...color)),
    g = new T.CylinderGeometry(radius, radius * 0.92, height, 48, 1, true).translate(0, height / 2, 0);
  const m = fxMaterial(
    Fn(() => {
      const h = uv().y,
        a = uv().x,
        threads = texture(noise, vec2(a.mul(5), h.mul(0.22).sub(fxTime.mul(0.42)))),
        broad = texture(noise, vec2(a.mul(2), h.mul(0.35).sub(fxTime.mul(0.25))));
      const front = u.mul(1.7),
        body = smoothstep(front, front.sub(0.35), h).mul(smoothstep(front.sub(1.05), front.sub(0.45), h)),
        facing = abs(dot(normalize(normalWorld.xz), normalize(cameraPosition.xz.sub(positionWorld.xz)))),
        k = pow(smoothstep(0.42, 0.85, threads.b), 2)
          .mul(0.8)
          .add(smoothstep(0.45, 0.8, broad.r).mul(0.18))
          .mul(body)
          .mul(smoothstep(1, 0.45, h))
          .mul(smoothstep(0.08, 0.6, facing))
          .mul(select(frontFacing, 0.22, 1)) // the side in front of the body stays faint: the face must read
          .mul(depth ? soft(float(0.15), depth) : 1); // depth: only when the veil is drawn in the half-size pass
      return vec4(tint.mul(k), k.mul(0.12));
    })(),
  );
  const mesh = new T.Mesh(g, m);
  mesh.renderOrder = order;
  mesh.visible = false;
  scene.add(mesh);
  return {
    mesh,
    at(share) {
      u.value = share;
      mesh.visible = share > 0 && share < 1;
    },
  };
}

// A ring of signs, for createGroundMarks( { paint: rune() } ): it is drawn, tightens, then dies in one frame at the release
export const rune =
  ({ color = [1, 0.36, 0.06], signs = 8 } = {}) =>
  (q, t, seed, u) => {
    const a = atan(q.y, q.x),
      d = length(q),
      ink = (x, w) => smoothstep(w, w * 0.3, abs(x)),
      spin = t.mul(0.9).add(t.mul(t).mul(0.7));
    const ring = ink(d.sub(0.86), 0.012)
        .add(ink(d.sub(0.8), 0.006))
        .add(ink(d.sub(0.47), 0.01)),
      ticks = step(0.72, fract(a.add(spin).mul(36 / 6.2832)))
        .mul(ink(d.sub(0.83), 0.02))
        .mul(0.7);
    const turn = a.sub(spin.mul(0.6)).mul(signs / 6.2832),
      cell = fract(turn).sub(0.5),
      id = floor(turn),
      x = cell.mul(d.mul(6.2832 / signs)).mul(9),
      y = d.sub(0.645).mul(9);
    const sign = ink(abs(x).add(abs(y)).sub(0.62), 0.1)
      .add(ink(x.sub(sin(id.mul(4.1)).mul(0.3)), 0.07).mul(step(abs(y), 0.75)))
      .add(ink(y.sub(cos(id.mul(2.7)).mul(0.3)), 0.07).mul(step(abs(x), 0.5)));
    const drawn = smoothstep(-0.02, 0.02, smoothstep(0, 0.35, u).mul(6.6).sub(a.add(3.1416))),
      end = smoothstep(1, 0.93, u),
      k = ring.add(ticks).add(sign.mul(0.9)).clamp().mul(drawn).mul(end),
      halo = smoothstep(1, 0.4, d).mul(0.1).mul(u).mul(end);
    return vec4(vec3(...color).mul(k.mul(u.mul(4.5).add(1.2)).add(halo.mul(3))), k.mul(0.35));
  };

// A warning on the floor, for createGroundMarks( { paint: zone() } ). Its edge is the radius given to put(), its fill reaches the edge at the end of the life: the moment of the hit.
// angle: 360 is a circle, 60 a cone that opens along +z of the mark, turned by the turn of put()
export const zone =
  ({ color = [1.1, 0.06, 0.03], angle = 360 } = {}) =>
  (q, t, seed, u) => {
    const r = length(q),
      half = (angle * Math.PI) / 360,
      side = float(half).sub(abs(atan(q.x, q.y))), // 0 on the two straight edges of a cone
      inside = step(r, 1).mul(angle < 360 ? smoothstep(0, 0.02, side) : 1),
      rim = smoothstep(0.94, 0.955, r).max(angle < 360 ? smoothstep(0.03, 0.018, r.mul(sin(side.clamp(0, 1.57)))) : 0),
      front = step(r, u).mul(smoothstep(u.sub(0.12), u, r).mul(0.3).add(0.3)),
      k = rim
        .max(front.add(0.1))
        .mul(inside)
        .mul(smoothstep(0, 0.08, t));
    return vec4(vec3(...color).mul(k), k.mul(0.75));
  };
