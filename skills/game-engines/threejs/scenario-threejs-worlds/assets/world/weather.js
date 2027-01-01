// Rain and snow in the air: a box of drops that wraps around the camera, no particle memory, no compute. What falls also shows on the ground: raise U.wet or U.snow with it.
import { T, S, U, nz, wind } from './air.js';
const { Fn, float, uint, vec2, vec3, vec4, uniform, instanceIndex, attribute, hash, positionWorld, cameraPosition, smoothstep, mix, varying } = S;
const quad = () => {
  const g = new T.InstancedBufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return g;
};

export const MOODS = {
  // one row sets sky, sun, haze, ground and what falls. Numbers are read by the page, nothing else changes
  afternoon: {
    elevation: 19,
    azimuth: -80,
    sun: 5.6,
    overcast: 0,
    haze: 0.15,
    mist: 0,
    wet: 0,
    snow: 0,
    wind: 3,
    cloud: 0.4,
    exposure: 1.15,
    fall: null,
  },
  dawn: {
    elevation: 7,
    azimuth: 62,
    sun: 3.4,
    overcast: 0,
    haze: 0.22,
    mist: 0.055,
    wet: 0.25,
    snow: 0,
    wind: 0.8,
    cloud: 0.25,
    exposure: 1.25,
    fall: null,
  },
  rain: {
    elevation: 28,
    azimuth: -86,
    sun: 5,
    overcast: 0.93,
    haze: 0.85,
    mist: 0.012,
    wet: 0.85,
    snow: 0,
    wind: 5.5,
    cloud: 0.9,
    exposure: 1.75,
    fall: 'rain',
  },
  snow: {
    elevation: 24,
    azimuth: -86,
    sun: 5,
    overcast: 0.9,
    haze: 1.1,
    mist: 0,
    wet: 0.1,
    snow: 0.8,
    wind: 1.6,
    cloud: 0.9,
    exposure: 1.4,
    fall: 'snow',
  },
  // the moon takes the place of the sun: same colors, same shadows, a short exposure. Stars, and windows and lamps (glow) far above the sky, say that it is night
  night: {
    elevation: 27,
    azimuth: -38,
    sun: 4.4,
    overcast: 0,
    haze: 0.16,
    mist: 0.03,
    wet: 0.2,
    snow: 0,
    wind: 1.1,
    cloud: 0.3,
    exposure: 0.1,
    fall: null,
    stars: 1,
    glow: 14,
    saturation: 0.82,
  },
};

export function makeFall(land, { kind = 'rain', count = kind === 'rain' ? 9000 : 12000, box = kind === 'rain' ? 22 : 18, roof = null } = {}) {
  // roof: { inverse Matrix4, size Vector3 }, nothing falls under it
  const g = new T.Group(),
    rain = kind === 'rain',
    geo = quad(),
    m = new T.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, fog: false }),
    v = varying(vec3(0)),
    speed = rain ? 8.5 : 1.15;
  geo.instanceCount = count;
  g.name = kind;
  m.positionNode = Fn(() => {
    const i = instanceIndex,
      r = vec3(hash(i), hash(i.add(uint(7919))), hash(i.add(uint(15485863)))).toVar(),
      f = r.x.mul(0.35).add(0.82).toVar(),
      w = U.windDir.mul(U.windSpeed).mul(rain ? 0.55 : 0.8),
      sway = rain ? vec2(0) : vec2(S.sin(U.time.mul(1.3).add(r.z.mul(40))), S.cos(U.time.mul(1.1).add(r.x.mul(50)))).mul(0.35);
    const vel = vec3(w.x, float(-speed), w.y).mul(f).toVar(),
      home = r
        .mul(box)
        .add(vel.mul(U.time))
        .add(vec3(sway.x, 0, sway.y)),
      c = cameraPosition.sub(box / 2),
      p = home.sub(c).div(box).fract().mul(box).add(c).toVar(); // every drop lives in the box around the lens: walk and the box walks too
    const d = p.distance(cameraPosition).toVar(),
      to = p.sub(cameraPosition).normalize(),
      dir = vel.normalize(),
      side = dir.cross(to).normalize(),
      q = attribute('position'),
      len = rain ? float((speed / 60) * 1.6) : float(0),
      wide = rain ? float(0.0014).max(d.mul(0.00068)) : float(0.0075).mul(f).max(d.mul(0.0011)),
      up = side.cross(to).normalize();
    const ground = land.height(p.xz),
      open = S.step(ground, p.y)
        .mul(smoothstep(0.25, 0.8, d))
        .mul(smoothstep(box * 0.5, box * 0.36, d))
        .toVar();
    if (roof) {
      const h = roof.inverse.mul(vec4(p, 1)).xyz.abs();
      open.mulAssign(S.step(h.x, roof.size.x).mul(S.step(h.z, roof.size.z)).mul(S.step(h.y, roof.size.y)).oneMinus());
    }
    v.assign(vec3(q.x, q.y, open.mul(rain ? float(0.0011).div(wide).max(0.35) : 1)));
    return rain
      ? p.add(side.mul(q.x.mul(wide))).add(dir.mul(q.y.mul(len)))
      : p.add(side.mul(q.x.mul(wide))).add(up.mul(q.y.sub(0.5).mul(2).mul(wide)));
  })();
  const look = positionWorld.sub(cameraPosition).normalize(),
    glow = look.dot(U.sunDir).max(0).pow(8).mul(1.2).add(1),
    a = rain
      ? v.x
          .abs()
          .oneMinus()
          .mul(smoothstep(0, 0.3, v.y))
          .mul(smoothstep(1, 0.6, v.y))
          .mul(0.62)
      : smoothstep(1, 0.35, vec2(v.x, v.y.sub(0.5).mul(2)).length()).mul(0.9);
  m.colorNode = U.skyE.mul(rain ? 0.52 : 0.46).mul(glow);
  m.opacityNode = a.mul(v.z);
  const o = new T.Mesh(geo, m);
  o.frustumCulled = false;
  o.renderOrder = 9;
  o.name = kind;
  g.add(o);
  if (rain) {
    const n = 1400,
      sg = quad(),
      sm = new T.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide }),
      sv = varying(vec3(0));
    sg.instanceCount = n; // a splash is a small crown that lives a sixth of a second, somewhere else each time
    sm.positionNode = Fn(() => {
      const i = instanceIndex,
        life = U.time.mul(6).add(hash(i.add(uint(99))).mul(17)),
        k = life.floor(),
        t = life.fract(),
        s = i.add(uint(k.mod(4096)).mul(uint(1597))),
        a = hash(s).mul(6.283),
        r = hash(s.add(uint(7919)))
          .sqrt()
          .mul(9)
          .add(0.4),
        p = cameraPosition.xz.add(vec2(S.cos(a), S.sin(a)).mul(r)),
        y = land.height(p),
        wet = S.step(y, 0),
        base = vec3(p.x, y.max(0), p.y).toVar(),
        to = base.sub(cameraPosition).normalize(),
        side = vec3(to.z, 0, to.x.negate()).normalize(),
        q = attribute('position'),
        sz = t.mul(0.8).add(0.35).mul(0.026);
      if (roof) {
        const h = roof.inverse.mul(vec4(base, 1)).xyz.abs();
        base.y.addAssign(S.step(h.x, roof.size.x).mul(S.step(h.z, roof.size.z)).mul(-50));
      }
      sv.assign(vec3(q.x, q.y, t));
      return base.add(side.mul(q.x.mul(sz))).add(vec3(0, q.y.mul(sz).mul(1.2), 0));
    })();
    const u = sv.x,
      y = sv.y,
      arc = y.sub(u.mul(u).mul(0.7).add(0.12)).abs(),
      beads = nz(vec2(u.mul(0.9), sv.z.mul(0.2))).b;
    sm.colorNode = U.skyE.mul(0.4);
    sm.opacityNode = smoothstep(0.2, 0.02, arc)
      .mul(smoothstep(0.4, 0.6, beads))
      .mul(sv.z.oneMinus())
      .mul(0.55);
    const s = new T.Mesh(sg, sm);
    s.frustumCulled = false;
    s.renderOrder = 8;
    s.name = 'splashes';
    g.add(s);
  }
  return g;
}
