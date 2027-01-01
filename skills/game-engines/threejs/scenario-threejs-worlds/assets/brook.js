import * as T from 'three/webgpu';
import { vec3, mix, smoothstep } from 'three/tsl';
import { SunLight } from 'three/addons/lights/SunLight.js';
import { SunLightNode } from 'three/addons/lights/SunLightNode.js';
import { U, Sky, nz } from './world/air.js';
import { Land, layerArrays } from './world/land.js';
import { noise, fbm, ridged, step, lerp } from './world/noise.js';
import { rockMaterial } from './world/rock.js';
import { makeStones, makeLitter } from './world/stones.js';
import { Forest, plant, BEECH, SPRUCE } from './world/trees.js';
import { makeGrass } from './world/grass.js';
import { Kit, woodMaterial } from './world/chalet.js';
import { course, makeRiver } from './world/river.js';
import { MOODS } from './world/weather.js';
import { tileTexture } from './world/tiles.js';
import { Walker } from './world/walk.js';

window.__TJ_APP = { ready: false };
const Q = new URLSearchParams(location.search),
  TEX = Q.get('tex') ?? '',
  night = Q.get('mood') === 'night',
  mood = night
    ? { ...MOODS.night, elevation: 34, azimuth: -32, exposure: 0.18, mist: 0.02 }
    : { ...MOODS.afternoon, elevation: 38, azimuth: 74, sun: 6.4, haze: 0.14, wind: 2.2, exposure: 1.4, cloud: 0.35 };

// 1. The place on paper: a valley that climbs away from the first view, with two steps where the water breaks
const floor = (z) => 0.6 + 0.022 * Math.max(0, 70 - z) + 3.4 * step(-52, -68, z) + 4.6 * step(-132, -152, z),
  axis = (z) => -10 + 14 * Math.sin(z / 58 + 0.6) - 0.12 * Math.min(0, z + 60), // the middle of the valley
  dell = (x, z) => {
    const d = Math.abs(x - axis(z) - 3 * noise(z / 21, 5));
    return (
      floor(z) + 0.012 * d + 24 * step(14, 120, d) * (0.75 + 0.35 * noise(x / 60, z / 60)) + 0.45 * noise(x / 15, z / 15) + 0.1 * fbm(x / 3, z / 3, 3)
    );
  },
  river = course(
    [
      [-28, -280, 4.4],
      [-14, -236, 4.6],
      [-30, -196, 4.8],
      [-12, -160, 4.6],
      [-16, -128, 5.4],
      [2, -100, 5.6],
      [-7, -70, 5],
      [-6, -48, 6],
      [-15, -26, 6.4],
      [-6, -4, 6.6],
      [-9, 20, 7],
      [6, 46, 7],
      [-6, 86, 7],
      [-34, 118, 7],
      [-84, 140, 7],
    ],
    { ground: dell, depth: 0.95, bank: 3.6 },
  );
const place = {
  center: [0, -70],
  coarse: (x, z) => {
    const d = Math.abs(x - axis(z));
    return floor(Math.max(-600, z)) + 24 * step(14, 120, d) + 260 * step(110, 1300, Math.hypot(x, z + 70)) * (0.35 + ridged(x / 800, z / 800, 5));
  },
  fine: (x, z) => river.carve(x, z, dell(x, z)),
  level: river.level,
  masks: (x, z, h, up) => {
    const e = river.where(x, z)?.e ?? 99,
      wood = step(-0.12, 0.2, fbm(x / 34 + 3, z / 34, 3) + 0.012 * (Math.abs(x - axis(z)) - 24)) * step(5, 13, e),
      flat = step(0.66, 0.84, up);
    return [flat * step(0.2, 1.1, e) * (1 - 0.85 * wood), Math.hypot(x, z + 70) < 190 ? river.gravel(x, z, h) : 0, 0, flat * wood];
  },
  tone: (p) =>
    mix(
      mix(vec3(0.05, 0.098, 0.014), vec3(0.082, 0.135, 0.022), nz(p.div(9.5), 0).a),
      vec3(0.13, 0.14, 0.038),
      smoothstep(0.5, 0.75, nz(p.div(47), 0).r),
    ), // June
  floor: [0.3, 0.4, 0.62], // last year's leaves, brown
  canopy: [
    [0.07, 0.11, 0.022],
    [0.05, 0.085, 0.018],
    [0.035, 0.055, 0.02],
  ],
  erosion: { drops: 40000, min: 40 },
};

// 2. One light, one wind, one haze
const r = new T.WebGPURenderer({ antialias: true, forceWebGL: Q.get('backend') === 'webgl' });
r.setPixelRatio(Math.min(devicePixelRatio, 2));
r.setSize(innerWidth, innerHeight);
document.body.append(r.domElement);
await r.init();
r.toneMapping = T.AgXToneMapping;
r.toneMappingExposure = mood.exposure;
r.shadowMap.enabled = true;
const scene = new T.Scene(),
  cam = new T.PerspectiveCamera(54, innerWidth / innerHeight, 0.1, 24000),
  sky = new Sky(r);
await sky.set({ elevation: mood.elevation, azimuth: mood.azimuth, sun: mood.sun, rayleigh: 1.2, mie: 0.003 });
sky.dome(scene);
scene.fogNode = sky.fogNode();
U.hazeKm.value = mood.haze;
U.mist.value = mood.mist;
U.wet.value = mood.wet;
U.windSpeed.value = mood.wind;
U.cloud.value = mood.cloud;
U.stars.value = mood.stars ?? 0;
SunLight.registerNode(SunLightNode);
const sun = sky.aim(new SunLight());
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.far = 130;
sun.shadow.normalBias = 0.04;
scene.add(sun);

// 3. Ground and stones first: the water has to know which stones stand in it
const land = new Land(place, sky.dir),
  tex = await layerArrays(
    [
      { id: 'turf', rough: [0.8, 0.98] },
      { id: 'needles', rough: [0.7, 0.95], floor: true },
      { id: 'gravel', rough: [0.6, 0.92] },
      { id: 'granite', rough: [0.68, 0.95], rock: true },
    ],
    TEX,
  );
const parts = { ground: land.mesh(tex) },
  along = (s, d) => {
    const i = Math.min(river.length - 1, Math.round(s)),
      [x, z] = river.points[i];
    return [x - river.tangent[1][i] * d, z + river.tangent[0][i] * d];
  }, // d meters to the right of the water's middle, s meters from the source
  S0 = river.where(-6, -4).s;
scene.add(parts.ground, land.sheet(tex));
const clusters = [];
for (let i = 0; i < 46; i++) {
  const s = 20 + ((i * 0.618) % 1) * (S0 + 30),
    i0 = Math.round(s),
    steep = step(0.02, 0.09, river.slope[i0]);
  clusters.push([...along(s, (((i * 0.755) % 1) - 0.5) * 7), 5 + 6 * steep, 1.7, 0.45 + 0.5 * ((i * 0.37) % 1) + 0.35 * steep]);
}
const BRIDGE = S0 - 33,
  onBridge = (x, z) => Math.abs(river.where(x, z)?.s - BRIDGE) < 3;
parts.stones = makeStones(land, rockMaterial(tex, { wetLine: 0.03, land, bump: 1.1, spots: 1.1 }), {
  area: [-60, 50, -170, 40],
  scatter: 520,
  keep: (x, z, s) => !onBridge(x, z) && land.normalAt(x, z, 1).y > 0.75,
  clusters: [...clusters, [...along(S0 - 7, 1.4), 9, 1.8, 0.95], [...along(S0 - 1, -2.6), 8, 1.5, 0.8], [...along(S0 + 3, 2.9), 8, 1.4, 0.6]],
});
parts.river = makeRiver(land, sky, river, { stones: parts.stones.items, banks: 0.9 });
const bark = { map: await tileTexture(TEX, 'bark', 'diff', true), normal: await tileTexture(TEX, 'bark', 'nor') },
  VIEWS = {
    bank: [...along(S0 + 6, 5.2), [-11, 2.6, -40]],
    cascade: [...along(S0 - 40, -4.6), [-4, 5.2, -66]],
    down: [...along(S0 - 31, 0.4), [-9, 1, 12]],
    wood: [-31, -58, [-9, 1.5, -26]],
  },
  open = (x, z) =>
    Object.values(VIEWS).every(([a, b, t]) => {
      const l = Math.hypot(t[0] - a, t[2] - b),
        k = Math.min(1, Math.max(0, ((x - a) * (t[0] - a) + (z - b) * (t[2] - b)) / (l * l)));
      return Math.hypot(x - a - (t[0] - a) * k, z - b - (t[2] - b) * k) > 2.6;
    });
parts.trees = await new Forest(r, land, {
  bark,
  shapes: [
    [BEECH, 1],
    [BEECH, 2],
    [BEECH, 3],
    [BEECH, 4],
    [SPRUCE, 5],
  ],
  spots: plant(land, {
    count: 7000,
    gap: 4.2,
    box: [-620, 620, -760, 380],
    chance: (x, z) => {
      const e = river.where(x, z)?.e ?? 99;
      return e < 2.4 || !open(x, z) || onBridge(x, z) || land.normalAt(x, z, 1).y < 0.72
        ? 0
        : Math.hypot(x, z + 70) < 205
          ? 0.75 * land.mask(3, x, z) + 0.02
          : 0.6;
    },
    pick: (x, z, r) => (r() < 0.08 + 0.3 * step(0.1, 0.5, noise(x / 50, z / 50)) ? 4 : (r() * 4) | 0),
    size: (x, z, r) => (r() < 0.22 ? 0.3 + 0.25 * r() : 0.75 + 0.4 * r()),
    hand: [
      [...along(S0 - 16, 6.4), 1.05, 0],
      [...along(S0 - 21, -7.2), 1, 1],
      [...along(S0 - 1, -9), 0.95, 2],
      [...along(S0 - 47, 7.6), 1.1, 3],
    ],
  }),
}).build();
parts.grass = makeGrass(land, { density: 560, height: 0.32, cell: 0.36, dry: 0.1, stalks: 2 });
parts.litter = makeLitter(land, { leaves: 1500 });
scene.add(parts.stones, parts.river, parts.trees.group, parts.grass, parts.litter);

// 4. A footbridge: two beams on stone, planks, a rail, and a lantern that is on at night
const wood = woodMaterial({ map: await tileTexture(TEX, 'wood', 'diff', true), normal: await tileTexture(TEX, 'wood', 'nor') }, land),
  k = new Kit(8),
  [bx, bz] = river.points[Math.round(BRIDGE)],
  half = river.points[Math.round(BRIDGE)][2] / 2 + 1.7,
  yaw = Math.atan2(river.tangent[0][Math.round(BRIDGE)], river.tangent[1][Math.round(BRIDGE)]),
  bridge = new T.Group(),
  low = river.levels[Math.round(BRIDGE)],
  deck = low + 1.25;
bridge.name = 'bridge';
bridge.position.set(bx, 0, bz);
bridge.rotation.y = yaw; // x of the bridge runs across the water
for (const z of [-0.5, 0.5]) k.beam([0, deck - 0.16, z], [half * 2 + 0.6, 0.24, 0.2], { shelter: 0.4 });
for (let x = -half - 0.2; x < half + 0.2; x += 0.158)
  k.beam([x, deck, (k.r() - 0.5) * 0.05], [0.145, 0.05, 1.5 + (k.r() - 0.5) * 0.08], {
    shelter: 0.1,
    turn: new T.Quaternion().setFromEuler(new T.Euler(0, (k.r() - 0.5) * 0.02, 0)),
  });
for (const z of [-0.68, 0.68]) {
  for (let i = 0; i <= 4; i++) k.beam([-half + (half * i) / 2, deck + 0.42, z], [0.1, 1.15, 0.1], { shelter: 0.1 });
  for (const y of [0.52, 0.98]) k.beam([0, deck + y, z], [half * 2 + 0.3, 0.07, 0.06], { shelter: 0.1 });
}
k.beam([half * 0.5, deck + 1.35, 0.68], [0.09, 1.3, 0.09], { shelter: 0.1 });
k.beam([half * 0.5, deck + 1.97, 0.5], [0.06, 0.06, 0.6], { shelter: 0.1 });
for (const s of [-1, 1]) k.masonry(-0.8, 0.8, low - 0.7, deck - 0.28, s * half, 'z');
const lampAt = new T.Vector3(half * 0.5, deck + 1.78, 0.3).applyAxisAngle(new T.Vector3(0, 1, 0), yaw).add(bridge.position);
for (const [n, m] of [
  ['wood', wood],
  ['stone', rockMaterial(tex, { big: 0.35, land })],
]) {
  const o = new T.Mesh(k[n].geometry(), m);
  o.castShadow = o.receiveShadow = true;
  o.name = 'bridge ' + n;
  bridge.add(o);
}
const bulb = new T.Mesh(
  new T.SphereGeometry(0.08, 16, 12),
  new T.MeshBasicNodeMaterial({ color: new T.Color(1, 0.55, 0.2).multiplyScalar(night ? 90 : 0.1) }),
);
bulb.position.copy(lampAt);
scene.add(bridge, bulb);
if (night) {
  const lamp = new T.PointLight(0xffb878, 170, 30); // no castShadow: see composition.md, night
  lamp.position.copy(lampAt);
  scene.add(lamp);
}
land.clear([
  ...parts.stones.items.map((s) => [s.x, s.z, s.s * 0.75]),
  ...parts.trees.spots.filter((t) => Math.hypot(t.x, t.z) < 160).map((t) => [t.x, t.z, 0.5]),
]);

// 5. Views at eye height, then the loop
const deckAt = (x, z) => {
  const c = Math.cos(yaw),
    s = Math.sin(yaw),
    a = (x - bx) * c - (z - bz) * s,
    b = (x - bx) * s + (z - bz) * c;
  return Math.abs(a) < half + 0.3 && Math.abs(b) < 0.75 ? deck + 0.03 : -1e9;
};
const eye = (x, z) => Math.max(land.heightAt(x, z), deckAt(x, z)) + 1.65,
  setView = (n) => {
    const [x, z, t] = VIEWS[n];
    cam.position.set(x, eye(x, z), z);
    cam.lookAt(...t);
    cam.updateMatrixWorld();
  };
const draw = () => {
  cam.updateMatrixWorld();
  for (const p of Object.values(parts)) p.update?.(cam);
  r.render(scene, cam);
};
setView(Q.get('view') ?? 'bank');
for (let i = 0; i < 3; i++) {
  draw();
  await new Promise(requestAnimationFrame);
}
addEventListener('resize', () => {
  r.setSize(innerWidth, innerHeight);
  cam.aspect = innerWidth / innerHeight;
  cam.updateProjectionMatrix();
});
if (!Q.get('hold'))
  r.setAnimationLoop((t) => {
    if (!window.__TJ_HOLD) U.time.value = t / 1000;
    draw();
  });
const near = parts.trees.spots.filter((t) => Math.hypot(t.x, t.z + 40) < 100),
  world = {
    T,
    S: await import('three/tsl'),
    height: (x, z) => land.heightAt(x, z),
    far: (x, z) => land.wideAt(x, z),
    water: 0,
    area: [-50, 40, -110, 25],
    ground: [parts.ground],
    items: { trees: near.map((t) => ({ x: t.x, z: t.z, y: t.y, r: 0.2 * t.s, trunk: 0.3 * t.s })), stones: parts.stones.items },
    floats: ['trees', 'stones'],
    dry: ['trees'],
    walker: new Walker(land, { circles: near.map((t) => ({ x: t.x, z: t.z, r: 0.3 * t.s })), floor: deckAt }),
    start: VIEWS.bank.slice(0, 2),
  };
window.APP = { T, U, r, scene, cam, sky, sun, draw, setView, land, parts, river };
window.__TJ_APP = {
  ready: true,
  scene,
  camera: cam,
  renderer: r,
  draw,
  seek: (t) => {
    U.time.value = t;
  },
  world,
  cameras: Object.fromEntries(Object.entries(VIEWS).map(([n, [x, z, target]]) => [n, { position: [x, eye(x, z), z], target, fov: 54 }])),
  state: () => ({ trees: parts.trees.stats }),
};
