// The air of the place. Every material reads its sun, sky, haze, wind, rain and snow from here and owns none of them.
import * as T from 'three/webgpu';
import * as S from 'three/tsl';
import { sky as skyModel } from 'three/addons/objects/SkyMesh.js';
import { noisePixels, lerp } from './noise.js';
const { Fn, float, vec2, vec3, vec4, uniform, texture, positionWorld, cameraPosition, smoothstep, mix, uv, output } = S;

export const U = {
  time: uniform(0),
  sunDir: uniform(new T.Vector3(0, 1, 0)),
  sunColor: uniform(new T.Color(1, 1, 1)),
  sunE: uniform(5), // sun on a surface that faces it, sky on flat ground = 1
  skyE: uniform(new T.Color(1, 1, 1)),
  windDir: uniform(new T.Vector2(0.86, 0.51)),
  windSpeed: uniform(3), // meters per second
  hazeKm: uniform(0.14),
  hazeH: uniform(900),
  mist: uniform(0),
  mistH: uniform(2.2), // per kilometer at height 0, meters
  wet: uniform(0),
  snow: uniform(0),
  cloud: uniform(0.4),
  stars: uniform(0), // 1 at night: the sun of the kit is then the moon
};
for (const u of Object.values(U)) u.setGroup(S.renderGroup); // one buffer for the whole render. Without it the clock is written once per mesh: 355 writes a frame in the lake, 103 with it
export const noiseMap = (() => {
  const n = 256,
    t = new T.DataTexture(noisePixels(n), n, n);
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.magFilter = T.LinearFilter;
  t.minFilter = T.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
})();
export const nz = (p, lod = null) => (lod === null ? texture(noiseMap, p) : texture(noiseMap, p).level(lod));
// gust fronts of 190 m and 61 m that travel with the wind. The same call bends grass, trees and water. In a vertex stage pass lod 0
export const wind = (p, lod = null) => {
  const s = U.windDir.mul(U.time).mul(U.windSpeed);
  return U.windSpeed.mul(
    nz(p.sub(s).div(190), lod)
      .r.sub(0.2)
      .max(0)
      .mul(1.25)
      .add(nz(p.sub(s.mul(1.3)).div(61), lod).g.mul(0.55))
      .add(0.12),
  );
};

const SHADE = 0.38; // a camera balanced for daylight in a green place never sees shade as blue as the sky model gives it: part of the color goes back to gray
const LW = 512,
  LH = 128,
  lum = (e) => 0.2126 * e[0] + 0.7152 * e[1] + 0.0722 * e[2];
export class Sky {
  constructor(renderer) {
    this.r = renderer;
    this.gain = uniform(0.1);
    this.rt = new T.RenderTarget(LW, LH, {
      type: T.HalfFloatType,
      depthBuffer: false,
      minFilter: T.LinearMipmapLinearFilter,
      magFilter: T.LinearFilter,
      generateMipmaps: true,
      wrapS: T.RepeatWrapping,
    });
    this.dir = new T.Vector3();
    this.over = uniform(0);
    const q = uv(),
      a = q.x.sub(0.5).mul(Math.PI * 2),
      y = q.y.mul(q.y),
      c = y.mul(y).oneMinus().max(0).sqrt(),
      d = vec3(S.sin(a).mul(c), y, S.cos(a).mul(c));
    this.model = skyModel(d);
    this.model.cloudCoverage.value = 0;
    this.model.showSunDisc.value = 0;
    const m = new T.NodeMaterial();
    m.fragmentNode = vec4(mix(this.model.rgb, vec3(0.3, 0.325, 0.36).mul(d.y.mul(2).add(1)).mul(0.45), this.over), 1);
    this.bake = new T.QuadMesh(m); // an overcast sky is three times brighter overhead than at the horizon
  }
  // rows are the square root of the elevation: half of them sit under 15 degrees, where haze and water look
  lut(d, lod = 0) {
    const a = S.atan(d.x, d.z)
      .div(Math.PI * 2)
      .add(0.5);
    return texture(
      this.rt.texture,
      vec2(
        a,
        d.y
          .max(0)
          .sqrt()
          .clamp(0.5 / LH, 1 - 0.5 / LH),
      ),
    ).level(lod).rgb;
  }
  color(d, lod) {
    return this.lut(d, lod).mul(this.gain);
  }
  // elevation and azimuth in degrees (0 = -z, 90 = +x). sun = direct light on a surface facing it, in units of the light of the whole sky on flat ground
  async set({ elevation = 22, azimuth = -90, sun = 4.6, rayleigh = 1.6, mie = 0.004, g = 0.86, overcast = 0 } = {}) {
    const el = (elevation * Math.PI) / 180,
      az = (azimuth * Math.PI) / 180,
      n = this.model,
      r = this.r;
    this.dir.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
    U.sunDir.value.copy(this.dir);
    n.sunPosition.value.copy(this.dir);
    n.rayleigh.value = rayleigh;
    n.mieCoefficient.value = mie;
    n.mieDirectionalG.value = g;
    this.over.value = overcast;
    const old = r.getRenderTarget();
    r.setRenderTarget(this.rt);
    this.bake.render(r);
    r.setRenderTarget(old);
    // sum the light of the dome on flat ground. Rows come back bottom first or top first depending on the backend: the horizon is the bright side, except under overcast
    const px = await r.readRenderTargetPixelsAsync(this.rt, 0, 0, LW, LH),
      F = T.DataUtils.fromHalfFloat,
      E = [0, 0, 0],
      at = (i, j, k) => F(px[(j * LW + i) * 4 + k]);
    const row = (j) => {
        let s = 0;
        for (let i = 0; i < LW; i++) s += at(i, j, 2);
        return s;
      },
      flip = row(2) < row(LH - 3) !== overcast > 0.5;
    for (let j = 0; j < LH; j++) {
      const v = ((flip ? LH - 1 - j : j) + 0.5) / LH,
        w = v * v * ((2 * v) / LH) * ((2 * Math.PI) / LW);
      for (let i = 0; i < LW; i++) for (let k = 0; k < 3; k++) E[k] += at(i, j, k) * w;
    }
    const gain = 1 / lum(E);
    this.gain.value = gain;
    U.skyE.value.setRGB(...E.map((e) => lerp(e * gain, 1, SHADE)));
    // the sun loses blue on the same path through the same air
    const sy = Math.sin(el),
      air = 1 / (sy + 0.02739 / (sy * (sy * 26 + 18.6) + 1)),
      R = [5.8e-6, 13.56e-6, 30.27e-6].map((b) => b * rayleigh),
      M = [0.451, 0.681, 1].map((k) => k * 1.416 * mie),
      O = [0.3125, 1, 0.04375].map((k) => (k * 0.016) / Math.sqrt(sy * sy + 0.004));
    let c = R.map((b, k) => Math.exp(-(b * 8400 * air * 0.55 + M[k] * air + O[k])));
    const l = lum(c);
    c = c.map((v) => v / l);
    U.sunColor.value.setRGB(...c);
    U.sunE.value = sun * (1 - overcast);
    this.env();
    return this;
  }
  // give a lamp the sun of the sky: direction, color, strength. A sun behind full cloud would still draw its shadow maps
  aim(sun) {
    sun.color.copy(U.sunColor.value);
    sun.intensity = U.sunE.value;
    sun.position.copy(this.dir).multiplyScalar(100);
    sun.shadow.autoUpdate = U.sunE.value > 0.02;
    return sun;
  }
  env() {
    // ambient light and reflections: the same dome, with lit ground below the horizon
    if (!this.pm) {
      const e = new T.Scene(),
        m = new T.NodeMaterial(),
        d = positionWorld.sub(cameraPosition).normalize(),
        ground = vec3(0.17, 0.145, 0.09)
          .mul(U.skyE.add(U.sunColor.mul(U.sunE).mul(U.sunDir.y).mul(0.6)))
          .div(Math.PI);
      m.side = T.BackSide;
      const sk = this.color(vec3(d.x, d.y.max(0), d.z));
      m.fragmentNode = vec4(mix(ground, mix(sk, vec3(lumN(sk)), SHADE), smoothstep(-0.06, 0.02, d.y)), 1);
      e.add(new T.Mesh(new T.SphereGeometry(10, 48, 24), m));
      this.pm = new T.PMREMGenerator(this.r);
      this.envScene = e;
    }
    this.envTarget = this.pm.fromScene(this.envScene, 0, 0.1, 100, { renderTarget: this.envTarget ?? null });
    if (this.scene) this.scene.environment = this.envTarget.texture; // same target each time: a new texture would rebuild every lit object
  }
  // level rays take the sky behind the point, so the last ridge melts into it. Rays that look down see air lit by the whole sky: its mean, half desaturated
  haze(d) {
    const up = this.color(vec3(d.x, d.y.abs().max(0.012), d.z), float(2.5)),
      mean = U.skyE.div(Math.PI),
      pale = mix(vec3(lumN(mean)), mean, 0.5);
    return mix(up, pale, d.y.negate().smoothstep(0.04, 0.45));
  }
  // density falls with height; the integral along the view ray has a closed form (Quilez). A second, thin layer lies on the lake
  fogNode() {
    const d = positionWorld.sub(cameraPosition).toVar(),
      t = d.length().max(1e-3).toVar(),
      v = d.div(t).toVar(),
      y0 = cameraPosition.y.max(0);
    const along = (H) => {
      const b = float(1).div(H),
        k = v.y.mul(b).mul(t).toVar(),
        a = k.abs().lessThan(1e-3).select(float(1), k.negate().exp().oneMinus().div(k));
      return t.mul(y0.mul(b).negate().exp()).mul(a);
    };
    const od = along(U.hazeH).mul(U.hazeKm).mul(0.001),
      Tr = od
        .mul(vec3(0.8, 1, 1.32))
        .negate()
        .exp()
        .toVar(); // blue is lost first: far rock turns warm in the sun, blue in the shade
    const drift = nz(positionWorld.xz.sub(U.windDir.mul(U.time).mul(U.windSpeed).mul(0.4)).div(150)).a,
      mt = along(U.mistH).mul(U.mist).mul(drift.mul(2.2).sub(0.45).max(0.02)).negate().exp().toVar();
    const glow = v.dot(U.sunDir).max(0).pow(6).mul(0.34).add(0.1),
      fogC = U.skyE.div(Math.PI).mul(0.95).add(U.sunColor.mul(U.sunE).mul(glow).div(Math.PI));
    const c = output.rgb.mul(Tr).add(this.haze(v).mul(Tr.oneMinus()));
    return vec4(mix(fogC, c, mt), output.a);
  }
  // the dome: table, sun disc, and one flat layer of cloud lit by its own shadow
  dome(scene, { height = 2600, size = 1 } = {}) {
    this.scene = scene;
    if (this.envTarget) scene.environment = this.envTarget.texture;
    const dens = (p) => {
      const w = U.windDir.mul(U.time).mul(9),
        q = p.add(w).div(size),
        big = nz(q.div(15000)).a,
        mid = nz(q.div(5200)).a,
        fine = nz(q.div(1500)).a,
        tiny = nz(q.div(420)).a;
      return smoothstep(
        U.cloud.oneMinus().mul(0.62).add(0.12),
        U.cloud.oneMinus().mul(0.62).add(0.62),
        big.mul(0.52).add(mid.mul(0.3)).add(fine.mul(0.16)).add(tiny.mul(0.07)),
      );
    };
    const m = new T.NodeMaterial();
    m.side = T.BackSide;
    m.depthWrite = false;
    m.fog = false;
    m.fragmentNode = Fn(() => {
      const d = positionWorld.sub(cameraPosition).normalize().toVar(),
        up = vec3(d.x, d.y.max(0), d.z),
        base = this.color(up).toVar(),
        mu = d.dot(U.sunDir).toVar();
      base.addAssign(
        U.sunColor
          .mul(U.sunE)
          .mul(smoothstep(0.9999, 0.99997, mu).mul(260).add(mu.max(0).pow(1800).mul(1.6)))
          .mul(this.over.oneMinus()),
      ); // the disc is clipped by the tone map on purpose
      base.addAssign(
        starry(d)
          .mul(U.stars)
          .mul(smoothstep(0, 0.32, d.y))
          .mul(mu.max(0).pow(24).oneMinus()),
      ); // the air near the horizon and the glow of the moon put the weak ones out
      const k = d.y.max(0).add(0.055),
        p = d.xz.div(k).mul(height).toVar(),
        a = dens(p).toVar(),
        s = U.sunDir.xz.normalize().mul(260),
        od = dens(p.add(s))
          .add(dens(p.add(s.mul(2.4))).mul(1.2))
          .add(a.mul(0.6));
      const phase = mu.max(0).pow(9).mul(1.5).add(0.3),
        lit = U.sunColor.mul(U.sunE).mul(od.mul(1.55).negate().exp()).mul(phase).mul(0.62).add(U.skyE.mul(0.29)),
        far = smoothstep(0.015, 0.16, d.y);
      return vec4(mix(this.haze(d), mix(base, lit, a.mul(far).mul(0.92)), smoothstep(-0.004, 0.01, d.y)), 1);
    })();
    const o = new T.Mesh(new T.SphereGeometry(1, 64, 32), m);
    o.scale.setScalar(20000);
    o.frustumCulled = false;
    o.renderOrder = 1; // after the opaque things, so hidden sky is never shaded
    o.name = 'sky';
    scene.add(o);
    this.mesh = o;
    return o;
  }
}
// one star in some cells of a grid laid through the dome. The cells cut the sphere at any depth, so sizes and strengths vary by themselves
const starry = Fn(([d]) => {
  const p = d.mul(170).toVar(),
    c = p.floor().add(512).toVar(),
    k = S.uint(c.x)
      .mul(S.uint(73856093))
      .bitXor(S.uint(c.y).mul(S.uint(19349663)))
      .bitXor(S.uint(c.z).mul(S.uint(83492791)))
      .toVar(),
    a = S.hash(k).toVar(),
    o = vec3(S.hash(k.add(S.uint(11))), S.hash(k.add(S.uint(23))), S.hash(k.add(S.uint(37))))
      .mul(0.6)
      .add(0.2),
    r = p.fract().distance(o),
    on = S.step(0.93, a).mul(smoothstep(0.18, 0.04, r)),
    tint = mix(vec3(1, 0.8, 0.62), vec3(0.72, 0.84, 1), S.hash(k.add(S.uint(53)))),
    beat = S.sin(
      U.time
        .mul(
          S.hash(k.add(S.uint(71)))
            .mul(5)
            .add(3),
        )
        .add(a.mul(900)),
    )
      .mul(0.18)
      .add(0.82);
  return tint.mul(on).mul(a.sub(0.93).div(0.07).pow(7).mul(60).add(2.2)).mul(beat);
});
const lumN = (c) => c.dot(vec3(0.2126, 0.7152, 0.0722));
export { lumN, T, S };
