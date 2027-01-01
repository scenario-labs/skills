import * as T from 'three/webgpu';
import { vec3, mix } from 'three/tsl';
import { SunLight } from 'three/addons/lights/SunLight.js';
import { SunLightNode } from 'three/addons/lights/SunLightNode.js';
import { U, Sky, nz } from './world/air.js';
import { Land, layerArrays } from './world/land.js';
import { noise, fbm, ridged, step } from './world/noise.js';
import { rockMaterial } from './world/rock.js';
import { makeStones } from './world/stones.js';
import { Forest, plant } from './world/trees.js';
import { makeGrass } from './world/grass.js';
import { makeWater, hideFromMirror } from './world/water.js';
import { tileTexture } from './world/tiles.js';
import { Walker } from './world/walk.js';

window.__TJ_APP = { ready: false };
const Q = new URLSearchParams(location.search),
  TEX = Q.get('tex') ?? '';

// 1. The place on paper. shore: meters inland, negative at sea. The beach sweeps from the right of the first view to a headland on the left
const shore = (x, z) => 9 + 15 * Math.sin(z / 41 + 0.4) + 74 * Math.exp(-(((z + 150) / 40) ** 2)) - x + 3 * noise(x / 19, z / 19);
const place = {
  center: [-20, -70],
  coarse: (x, z) => {
    const s = shore(x, z);
    return s < 0 ? -16 : 4 + 150 * step(60, 1500, s) * (0.4 + ridged(x / 700, z / 700, 5));
  },
  fine: (x, z) => {
    const s = shore(x, z),
      head = Math.exp(-(((z + 150) / 34) ** 2));
    if (s < 0) return Math.max(-16, 0.05 * s - 0.0016 * s * s) + 0.05 * noise(x / 2, z / 2);
    return (
      0.075 * Math.min(s, 14) +
      1.3 * step(13, 22, s) * (0.8 + 0.5 * noise(x / 9, z / 9)) +
      0.05 * Math.max(0, s - 22) +
      21 * head * step(3, 26, s) +
      0.5 * fbm(x / 14, z / 14, 3) * step(16, 30, s)
    );
  },
  masks: (x, z, h, up) => {
    const s = shore(x, z) + 2.4 * noise(x / 5, z / 5),
      flat = step(0.7, 0.86, up);
    return [flat * step(14, 21, s), step(20, 15, s), 0, flat * step(-0.32, -0.05, fbm(x / 60 + 7, z / 60, 3)) * step(24, 36, s)];
  },
  erosion: { drops: 30000, min: 40 },
};

// 2. One light, one wind, one haze
const r = new T.WebGPURenderer({ antialias: true, forceWebGL: Q.get('backend') === 'webgl' });
r.setPixelRatio(Math.min(devicePixelRatio, 2));
r.setSize(innerWidth, innerHeight);
document.body.append(r.domElement);
await r.init();
r.toneMapping = T.AgXToneMapping;
r.toneMappingExposure = 0.95;
r.shadowMap.enabled = true;
const scene = new T.Scene(),
  cam = new T.PerspectiveCamera(52, innerWidth / innerHeight, 0.1, 24000),
  sky = new Sky(r);
await sky.set({ elevation: 47, azimuth: 118, sun: 5.6, rayleigh: 1.2, mie: 0.004, overcast: 0 });
sky.dome(scene);
scene.fogNode = sky.fogNode();
U.hazeKm.value = 0.12;
U.windSpeed.value = 5;
U.cloud.value = 0.35;
SunLight.registerNode(SunLightNode);
const sun = sky.aim(new SunLight());
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.far = 130;
sun.shadow.normalBias = 0.04;
scene.add(sun);

// 3. Ground, then stones, trees, grass, water. All read land.heightAt
const land = new Land(place, sky.dir);
const tex = await layerArrays([{ id: 'turf' }, { id: 'needles', floor: true }, { id: 'sand', rough: [0.85, 0.98] }, { id: 'granite', rock: true }], TEX);
const parts = { ground: land.mesh(tex, { patches: 0 }) }; // the third layer is pale sand here: in patches under the dune grass it reads as litter
scene.add(parts.ground, land.sheet(tex));
parts.stones = makeStones(land, rockMaterial(tex, { wetLine: 0.25, land }), {
  area: [-70, 30, -140, 20],
  scatter: 160,
  keep: (x, z) => land.normalAt(x, z, 1.5).y > 0.82,
  clusters: [
    [7, -9, 16, 3, 0.9],
    [16, -34, 20, 5, 1.6],
    [40, -128, 40, 16, 3.2],
    [58, -150, 30, 14, 3.4],
  ],
});
const bark = { map: await tileTexture(TEX, 'bark', 'diff', true), normal: await tileTexture(TEX, 'bark', 'nor') };
const lens = (x, z) => Math.hypot(x + 17, z + 2) < 6; // no trunk or branch in front of a chosen view
const chance = (x, z) => (shore(x, z) < 22 || lens(x, z) || land.normalAt(x, z, 1).y < 0.88 ? 0 : Math.max(land.mask(3, x, z), 0.02));
parts.trees = await new Forest(r, land, {
  bark,
  spots: plant(land, {
    count: 5200,
    box: [-420, 60, -460, 200],
    chance,
    pick: () => 3,
    size: [0.6, 1],
    hand: [
      [-19, -14, 0.9, 3],
      [-24, -9, 1, 3],
      [-27, -30, 0.95, 3],
    ],
  }),
}).build();
parts.grass = makeGrass(land, { density: 300, tint: (p) => mix(vec3(0.2, 0.2, 0.085), vec3(0.36, 0.31, 0.15), nz(p.div(13), 0).a) }); // dune grass
parts.water = makeWater(land, sky, {
  sea: true,
  mirror: false,
  clear: [0.34, 0.075, 0.055],
  body: [
    [0.02, 0.085, 0.08],
    [0.004, 0.026, 0.042],
  ],
});
scene.add(parts.stones, parts.trees.group, parts.grass, parts.water);
land.clear([...parts.stones.items.map((s) => [s.x, s.z, s.s * 0.75]), ...parts.trees.spots.filter((t) => t.x > -140).map((t) => [t.x, t.z, 0.45])]);

// 4. Views at eye height, then the loop
const VIEWS = { beach: [-6, 9, [60, 6, -190]], dune: [-17, -2, [40, -2, -110]], wet: [9.5, -14, [40, 1, -120]] };
const setView = (n) => {
  const [x, z, t] = VIEWS[n];
  cam.position.set(x, land.heightAt(x, z) + 1.65, z);
  cam.lookAt(...t);
  cam.updateMatrixWorld();
};
const draw = () => {
  cam.updateMatrixWorld();
  for (const p of Object.values(parts)) p.update?.(cam);
  r.render(scene, cam);
};
setView(Q.get('view') ?? 'beach');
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
const near = parts.trees.spots.filter((t) => Math.hypot(t.x + 20, t.z + 40) < 90),
  world = {
    T,
    S: await import('three/tsl'),
    height: (x, z) => land.heightAt(x, z),
    far: (x, z) => land.wideAt(x, z),
    water: 0,
    area: [-60, 25, -120, 10],
    ground: [parts.ground],
    items: { trees: near.map((t) => ({ x: t.x, z: t.z, y: t.y, r: 0.16 * t.s, trunk: 0.24 * t.s })), stones: parts.stones.items },
    floats: ['trees', 'stones'],
    dry: ['trees'],
    walker: new Walker(land, { circles: near.map((t) => ({ x: t.x, z: t.z, r: 0.24 * t.s })) }),
    start: [-6, 9],
  };
window.APP = { T, U, r, scene, cam, sky, sun, draw, setView, land, parts };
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
  cameras: Object.fromEntries(Object.entries(VIEWS).map(([k, [x, z, target]]) => [k, { position: [x, land.heightAt(x, z) + 1.65, z], target, fov: 52 }])),
  state: () => ({ trees: parts.trees.stats }),
};
