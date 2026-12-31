import * as T from 'three/webgpu';
import * as S from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { SunLight } from 'three/addons/lights/SunLight.js';
import { SunLightNode } from 'three/addons/lights/SunLightNode.js';
import { U, Sky } from './world/air.js';
import { Land, layerArrays } from './world/land.js';
import { place, CRAG, shore, pathDist, pathPoints, houseDist, CHALET } from './world/place.js';
import { crag, rockMaterial } from './world/rock.js';
import { Forest, plant, LARCH, PINE, OPEN, SPRUCE, SNAG } from './world/trees.js';
import { noise, toLine } from './world/noise.js';
import { makeGrass, makeShrubs, drifts } from './world/grass.js';
import { chalet, buildHouse, woodMaterial, jetty, fence } from './world/chalet.js';
import { makeFall, MOODS } from './world/weather.js';
import { Walker, stroll, EYE } from './world/walk.js';
import { tileTexture } from './world/tiles.js';
import { makeStones, makeLitter } from './world/stones.js';
import { makeWater, hideFromMirror } from './world/water.js';
window.__TJ_APP = { ready: false };
const Q = new URLSearchParams(location.search),
  q = (k, d) => {
    const v = Q.get(k);
    return v === null ? d : isNaN(+v) || v === '' ? v : +v;
  },
  LITE = q('lite', 0) ? 1 : 0, // ?lite=1: the version for weak machines, one switch for ten settings
  of = (full, lite) => (LITE ? lite : full),
  TEX = q('tex', ''); // every setting can be tried in the address: ?mood=rain&view=path
// two plans of the same lake. a: even light from the side, wide view. b: low sun behind the house, dark water, the bank as a diagonal. ?plan=a or b
const B = q('plan', 'b') === 'b',
  mood = { ...MOODS[q('mood', 'afternoon')], ...(B && !Q.has('mood') ? { elevation: 18, azimuth: -65, sun: 6.4, haze: 0.06, exposure: 1.1, wind: 3.4 } : {}) };
const on = (k, d = 1) => q(k, d) !== 0,
  log = [],
  t0 = performance.now(),
  mark = (n) => log.push([n, Math.round(performance.now() - t0)]);
// the jetty leaves the bank where the line from the house meets the shore. A search that finds no water must stop the page: a jetty in a meadow gives no error
const PIER = (() => {
  const dir = [Math.sin(1.22), Math.cos(1.22)],
    at = (l) => [CHALET.x + dir[0] * l, CHALET.z + dir[1] * l];
  let l = 5;
  while (shore(...at(l)) > 0.4) if ((l += 0.25) > 40) throw new Error('the jetty never reaches the water');
  return { dir, from: at(l - 1), to: at(l + 9) };
})();
const r = new T.WebGPURenderer({ antialias: !on('post', of(1, 0)), forceWebGL: Q.get('backend') === 'webgl' || !!q('gl', 0) });
r.setPixelRatio(Math.min(devicePixelRatio, q('dpr', of(2, 1.25))));
r.setSize(innerWidth, innerHeight);
document.body.append(r.domElement);
await r.init();
r.toneMapping = T.AgXToneMapping;
r.toneMappingExposure = q('exp', mood.exposure);
r.shadowMap.enabled = true;
mark('renderer');
const scene = new T.Scene(),
  cam = new T.PerspectiveCamera(52, innerWidth / innerHeight, 0.1, 24000),
  sky = new Sky(r);
await sky.set({
  elevation: q('el', mood.elevation),
  azimuth: q('az', mood.azimuth),
  sun: q('sun', mood.sun),
  rayleigh: q('ray', 1.25),
  mie: q('mie', B ? 0.0022 : 0.004), // less haze around a sun that is in the picture, or a third of the sky is white
  overcast: q('over', mood.overcast),
});
sky.dome(scene);
scene.fogNode = sky.fogNode();
U.hazeKm.value = q('haze', mood.haze);
U.mist.value = q('mist', mood.mist);
U.wet.value = q('wet', mood.wet);
U.snow.value = q('snow', mood.snow);
U.windSpeed.value = q('wind', mood.wind);
U.cloud.value = q('cloud', mood.cloud);
U.stars.value = mood.stars ?? 0;
mark('sky');
SunLight.registerNode(SunLightNode);
const sun = new SunLight(0xffffff, 1);
sun.castShadow = on('shadows');
sun.shadow.mapSize.setScalar(of(2048, 1024));
sun.shadow.camera.far = q('shadowfar', 130);
sun.shadow.normalBias = 0.04;
sun.shadow.bias = -0.0004;
scene.add(sun);
sky.aim(sun);
const land = new Land(place, sky.dir);
mark('land');
const tex = await layerArrays(
  [
    { id: 'turf', rough: [0.8, 0.98] },
    { id: 'needles', rough: [0.7, 0.95], floor: true },
    { id: 'gravel', rough: [0.6, 0.92] },
    { id: 'granite', rough: [0.68, 0.95], rock: true },
  ],
  TEX,
);
mark('textures');
const ground = land.mesh(tex);
scene.add(ground);
if (on('far')) scene.add(land.sheet(tex, LITE ? { spokes: 720, rows: 160 } : {}));
mark('sheet');
const parts = { ground };
if (on('rock')) {
  const cm = rockMaterial(tex, { seep: 1, land, sharp: q('sharp', 0.65) }),
    wall = new T.Mesh(crag({ line: CRAG.line, top: CRAG.top, ground: (x, z) => land.heightAt(x, z) }), cm);
  wall.castShadow = wall.receiveShadow = true;
  wall.name = 'crag';
  scene.add(wall);
  const keep = (x, z, s) => pathDist(x, z) > 0.75 + s && houseDist(x, z) > 1.2 + s;
  parts.stones = makeStones(land, rockMaterial(tex, { wetLine: 0, land, warm: [1.2, 1.08, 0.92], bump: 1.25, spots: 1.25 }), {
    keep,
    scatter: 1100,
    area: [-90, 60, -100, 40],
    clusters: [
      [4.6, -2.2, 12, 2.6, 1.05],
      [-4.8, 2.2, 9, 2.2, 0.7],
      [9.5, -4.5, 10, 3.2, 0.8],
      [-12, -6.5, 14, 3, 0.95],
      [-20, -17, 14, 4, 1.1],
      [-27.5, -41, 12, 4, 1.2],
      [-30, -50, 14, 4, 1.4],
      [-47, -28, 10, 4, 1.2],
      [-60, -76, 26, 5, 1.3],
      [-45, -84, 26, 5, 1.1],
      [-26, -92, 22, 7, 1.9],
      [-8, -118, 26, 9, 2.6],
      [14, -150, 24, 9, 2.4],
      [62, -166, 26, 12, 2.8],
      [110, -158, 22, 10, 2.4],
      [30, 6, 12, 5, 1.0],
      [-14, 12, 7, 3, 0.6],
      ...(B
        ? [
            [14.7, -7.9, 8, 1.5, 1.02],
            [17.7, -7.3, 10, 1.8, 0.62],
            [11.3, -9.7, 12, 2, 0.66],
            [7.2, -11.3, 10, 2, 0.78],
            [16, -10.8, 80, 5.5, 0.36],
          ]
        : []),
    ],
  });
  scene.add(parts.stones);
  mark('rock');
}
if (on('trees')) {
  const bark = { map: await tileTexture(TEX, 'bark', 'diff', true), normal: await tileTexture(TEX, 'bark', 'nor') },
    up = (x, z) => land.normalAt(x, z, 1).y,
    near = (x, z) => Math.hypot(x - place.center[0], z - place.center[1]) < 205;
  const SIGHT = [
    [[0, 5], [CHALET.x, CHALET.z]],
    [[15, -1.2], [CHALET.x, CHALET.z]],
  ]; // chance never plants a tree in front of the lens or between it and the house: those trees are placed by hand
  const chance = (x, z) => {
    if (SIGHT.some((l) => toLine(l, x, z)[0] < 7 || Math.hypot(l[0][0] - x, l[0][1] - z) < 15)) return 0;
    const h = land.heightAt(x, z);
    if (h < 0.9 || up(x, z) < 0.74 || pathDist(x, z) < 1.7 || houseDist(x, z) < 4.5) return 0;
    if (near(x, z)) return land.mask(3, x, z) * 0.95 + (shore(x, z) > 6 ? (z < -140 || x > 120 ? 0.3 : 0.012) : 0); // the far bank is wooded down to the stones
    return h > 290 ? 0 : place.masks(x, z, h, up(x, z))[3] * 0.8 + 0.03;
  };
  const wild = (x, z) => Math.hypot(x - 5, z + 12) > 150, // out of the walk: other silhouettes, uneven heights, saplings at the foot
    shapes = [
      [LARCH, 1],
      [LARCH, 2],
      [LARCH, 3],
      [PINE, 4],
      [OPEN, 5],
      [OPEN, 6],
      [SPRUCE, 7],
      [SPRUCE, 8],
      [SNAG, 9],
    ];
  const pick = (x, z, r) => {
      if (wild(x, z)) {
        const dark = 0.34 + 0.75 * noise(x / 46, z / 46 + 3),
          k = r();
        return k < 0.035 ? 8 : k < 0.035 + dark * 0.55 ? 6 + ((r() * 2) | 0) : k < 0.035 + dark * 0.75 ? 3 : k < 0.72 ? 4 + ((r() * 2) | 0) : (r() * 3) | 0;
      }
      const p = 0.16 + 0.5 * Math.max(0, Math.sin(x * 0.021 + 1.3) * Math.sin(z * 0.027));
      return r() < p ? 3 : (r() * 3) | 0;
    },
    spots = plant(land, {
      count: q('treecount', of(12000, 4000)),
      size: (x, z, r) => (wild(x, z) ? (r() < 0.3 ? 0.22 + 0.3 * r() : 0.55 + 0.85 * r() ** 1.5) : 0.55 + 0.7 * r()),
      box: [-560, 760, -960, 330],
      chance,
      pick,
      hand: [
        [-52.5, -52, 1.05, 0],
        [-49, -56, 0.95, 3],
        [-31, -48.6, 1.1, 1],
        [-29.5, -44.5, 0.9, 2],
        [-21, -9, 0.82, 1],
        [-33.5, -20, 1.12, 0],
        [-38, -14, 0.95, 2],
        [-36, -27, 0.8, 3],
        [13.5, 9, 0.92, 2],
      ],
    });
  parts.trees = await new Forest(r, land, { spots, shapes, bark, ...(LITE ? { lens: 2, levels: [5, 20, 60] } : {}) }).build();
  scene.add(parts.trees.group);
  parts.trees.update.bind(parts.trees);
  mark('trees');
}
if (on('house')) {
  const wood = woodMaterial({ map: await tileTexture(TEX, 'wood', 'diff', true), normal: await tileTexture(TEX, 'wood', 'nor') }, land),
    rock = rockMaterial(tex, { big: 0.35, land, tone: S.varying(S.attribute('tone')), warm: [1.28, 1.12, 0.92] }),
    k = chalet();
  parts.house = buildHouse(k, land, { sky, at: [CHALET.x, CHALET.y, CHALET.z], turn: CHALET.turn, wood, rock, glow: q('glow', mood.glow ?? 0.012) });
  scene.add(parts.house);
  if (mood.stars) {
    // a lantern under the balcony. No castShadow: the materials of the kit multiply every shadow by the map of the sun behind the hills
    const lamp = new T.PointLight(0xffb878, 130, 26),
      bulb = new T.Mesh(new T.SphereGeometry(0.09, 16, 12), new T.MeshBasicNodeMaterial({ color: new T.Color(1, 0.55, 0.2).multiplyScalar(90) }));
    lamp.position.set(-0.95, 3.35, k.size.bz - 0.25);
    const hook = new T.Mesh(new T.CylinderGeometry(0.008, 0.008, 0.8), new T.MeshStandardNodeMaterial({ color: 0x0c0b0a }));
    hook.position.y = 0.46;
    lamp.add(bulb, hook);
    parts.house.add(lamp);
  }
  const { from, dir } = PIER,
    dock = jetty(land, { from, dir, y: Math.max(0.42, land.heightAt(...from) + 0.06), length: 10 }),
    side = pathPoints
      .map(([x, z], i) => {
        const [a, b] = pathPoints[Math.min(i + 1, pathPoints.length - 1)],
          [c, d] = pathPoints[Math.max(0, i - 1)],
          L = Math.hypot(a - c, b - d);
        return [x + ((b - d) / L) * 1.75, z - ((a - c) / L) * 1.75];
      })
      .filter((_, i) => i > 66 && i < 98),
    rails = fence(land, side);
  for (const [k2, n] of [
    [dock, 'jetty'],
    [rails, 'fence'],
  ]) {
    const o = new T.Mesh(k2.wood.geometry(), wood);
    o.castShadow = o.receiveShadow = true;
    o.name = n;
    scene.add(o);
    o.userData.feet = k2.feet;
  }
  parts.house.deck = (x, z) => {
    const a = x - from[0],
      b = z - from[1],
      n = Math.hypot(...dir),
      l = (a * dir[0] + b * dir[1]) / n,
      s = Math.abs(a * dir[1] - b * dir[0]) / n;
    return l > -0.1 && l < 10 && s < 0.75 ? Math.max(0.42, land.heightAt(...from) + 0.06) + 0.03 : -1e9;
  };
  parts.house.feet = [...dock.feet, ...rails.feet];
  mark('house');
}
if (on('grass')) {
  parts.grass = makeGrass(land, { density: q('density', of(420, 140)) });
  scene.add(parts.grass);
  mark('grass');
}
if (on('litter')) {
  parts.litter = makeLitter(land, LITE ? { pebbles: 700, leaves: 1400 } : {});
  scene.add(parts.litter);
}
if (on('shrubs')) {
  const base = (x, z) => (shore(x, z) < 1.8 || pathDist(x, z) < 1.15 || houseDist(x, z) < 1.4 || land.heightAt(x, z) < 0.3 ? 0 : 1),
    wild = drifts(land, {
      count: 2600,
      box: [-110, 60, -150, 45],
      chance: (x, z) => base(x, z) * Math.max(land.mask(3, x, z) * 0.35, 0.9 * Math.max(0, Math.sin(x * 0.13 + 2) * Math.sin(z * 0.11 + 1) - 0.45)),
    }),
    hand = [
      [-2.1, 2.2, 1.9, 0.1],
      [-2.9, 1.5, 1.6, 0.3],
      [-1.5, 1.4, 1.3, 0.2],
      [-3.4, 2.6, 1.7, 0.55],
      [2.7, 2.1, 1.3, 0.15],
      [3.4, 1.4, 1.1, 0.4],
      [2.2, 1.3, 0.8, 0.25],
      [3.9, 2.6, 1.4, 0.6],
      [5.6, 0.2, 1.1, 0.1],
      [-5.6, -0.3, 1.2, 0.2],
      [-6.3, 0.7, 1.4, 0.45],
    ].map(([x, z, s, tone]) => ({ x, z, s, tone }));
  if (B)
    for (let i = 0; i < 22; i++) {
      const a = (-68 + 40 * ((i * 0.618) % 1)) * (Math.PI / 180),
        d = 2.1 + 3.4 * ((i * 0.755 + 0.2) % 1);
      hand.push({ x: 15 + Math.sin(a) * d, z: -1.2 - Math.cos(a) * d, s: 1.15 + 0.7 * ((i * 0.37) % 1), tone: 0.05 + 0.4 * ((i * 0.53) % 1) });
    } // one mass of red in the lower left corner of the first view
  parts.shrubs = makeShrubs(land, { spots: [...hand, ...wild] });
  scene.add(parts.shrubs);
  mark('shrubs');
}
if (on('water')) {
  parts.water = makeWater(land, sky, { sea: on('sea', 0), mirror: on('mirror'), refraction: on('refr', of(1, 0)), depthTest: on('wdt'), needles: on('raft') ? tex : null,
    ...(B ? { body: [[0.013, 0.021, 0.0095], [0.0022, 0.0062, 0.0034]], clear: [0.55, 0.26, 0.42] } : {}), resolution: of(0.5, 0.25) });
  scene.add(parts.water);
}
land.clear([
  ...(parts.stones?.items ?? []).map((s) => [s.x, s.z, s.s * 0.75]),
  ...(parts.trees?.spots ?? []).filter((t) => Math.hypot(t.x, t.z) < 200).map((t) => [t.x, t.z, 0.45]),
  ...(parts.shrubs?.items ?? []).map((s) => [s.x, s.z, s.s * 0.42]),
]);
if (mood.fall && on('fall')) {
  const h = parts.house;
  parts.fall = makeFall(land, {
    kind: mood.fall,
    roof: h ? { inverse: S.uniform(new T.Matrix4().copy(h.matrixWorld).invert()), size: S.uniform(new T.Vector3(4.4, 7, 5.5)) } : null,
  });
  scene.add(parts.fall);
}
const VIEWS = {
  shore: B ? [[15, 1.65, -1.2], [-6.5, -1.2, -57.2], 52] : [[0, 1.65, 5], [-12, 13.5, -100], 56],
  path: [[-24.5, 1.65, -10], [-34, 3, -40], 55],
  chalet: [[-24, 1.65, -34], [-41, 5, -46], 45],
  wood: [[-46, 1.65, -34], [-60, 5, -60], 60],
  dock: [[-28.2, 1.65, -22.6], [-34.6, 3.7, -35], 58],
  front: [[-31, 1.65, -33], [-41, 4.6, -45], 58],
  wallnear: [[-35.2, 1.65, -38.2], [-39.5, 4.4, -43.5], 50],
  high: [[-120, 62, 40], [20, 0, -80], 45],
  cragnear: [[-46, 1.65, -77], [-50, 5, -92], 60],
  crag: [[-52, 1.65, -72], [-66, 7, -86], 60],
  down: [[0, 60, 20], [0, 0, 19], 45],
  wall: [[0, 1.65, 5], [420, 300, -1000], 26],
};
const setView = (n) => {
  const [p, t, f] = VIEWS[n];
  cam.fov = f;
  cam.position.set(p[0], (n === 'high' || n === 'down' ? 0 : Math.max(0, land.heightAt(p[0], p[2]))) + p[1], p[2]);
  cam.lookAt(...t);
  cam.updateProjectionMatrix();
  cam.updateMatrixWorld();
};
if (parts.water)
  hideFromMirror(
    parts.water,
    LITE
      ? [
          ...scene.children.filter((o) => o.isMesh || o.isGroup).filter((o) => !['ground', 'mountains', 'forest', 'sky'].includes(o.name)),
          ...(parts.trees?.group.children ?? []).filter((o) => o.name !== 'far trees'),
        ]
      : [parts.grass, parts.shrubs, parts.litter, parts.fall].filter(Boolean),
  ); // light version: the lake shows the sky, the ranges and the far trees, for a few draws
let pipe = null;
if (on('post', of(1, 0))) {
  pipe = new T.RenderPipeline(r);
  const c = S.pass(scene, cam, { samples: 4 }).getTextureNode('output');
  pipe.outputNode = S.vec4(
    S.saturation(c.add(bloom(c.min(q('cap', 6)), B ? 0.05 : 0.1, 0.6, 1.8)).rgb, q('sat', mood.saturation ?? 1.12))
      .max(0)
      .div(0.18)
      .pow(q('contrast', B ? 1.38 : 1.16))
      .mul(0.18)
      .mul(S.vec3(1.05, 1.0, 0.93)),
    1,
  );
}
const update = () => {
    cam.updateMatrixWorld();
    for (const p of Object.values(parts)) p.update?.(cam);
  },
  draw = () => {
    update();
    pipe ? pipe.render() : r.render(scene, cam);
  };
setView(q('view', 'shore'));
for (let i = 0; i < 3; i++) {
  draw();
  await new Promise(requestAnimationFrame);
}
mark('first frame');
const count = () => {
  const i = r.info,
    auto = i.autoReset;
  i.autoReset = false;
  i.reset();
  draw();
  const o = { calls: i.render.drawCalls, triangles: i.render.triangles, trees: parts.trees?.stats, grass: parts.grass?.stats };
  i.autoReset = auto;
  return o;
};
// what a check or a walker has to know about the place
const near = (t) => Math.hypot(t.x + 20, t.z + 20) < 110,
  trees = (parts.trees?.spots ?? []).filter(near).map((t) => ({ x: t.x, z: t.z, y: t.y, r: 0.16 * t.s, trunk: 0.24 * t.s })),
  stones = (parts.stones?.items ?? []).map((t) => ({ ...t })),
  shrubs = (parts.shrubs?.items ?? []).filter(near).map((t) => ({ x: t.x, z: t.z, y: t.y, r: 0.1 })),
  foot = ([x, z, y]) => ({ x, z, y: y - 0.4, r: 0.06, sink: 0.6 }),
  feet = (n) => (scene.getObjectByName(n)?.userData.feet ?? []).map(foot),
  posts = feet('fence'),
  jettyPosts = feet('jetty');
const height = (x, z) => land.heightAt(x, z),
  walker = new Walker(land, {
    circles: [...trees.map((t) => ({ x: t.x, z: t.z, r: t.trunk })), ...stones.filter((s) => s.s > 0.4).map((s) => ({ x: s.x, z: s.z, r: s.s * 0.8 }))],
    solids: parts.house?.solids ?? [],
    floor: parts.house?.deck,
  });
const world = {
  T,
  S,
  height,
  far: (x, z) => land.wideAt(x, z),
  water: 0,
  area: [-80, 30, -85, 35],
  ground: [ground],
  isPath: (x, z) => pathDist(x, z) < 0.55,
  isBuilding: (x, z) => houseDist(x, z) <= 0,
  items: { trees, stones, shrubs, posts, jettyPosts },
  floats: ['trees', 'stones', 'shrubs', 'posts', 'jettyPosts'],
  dry: ['trees', 'shrubs'],
  wet: ['jettyPosts'],
  walker,
  start: [-6, 9.5],
};
const tour = stroll(land, pathPoints.slice(40), {
  from: 3,
  look: [{ s: 0 }, { s: 5, at: [40, 60, -500] }, { s: 21, at: [CHALET.x, 5.2, CHALET.z] }, { s: 47 }, { s: 56, at: [-36, 5, -45] }, { s: 68 }],
});
let touring = !!q('tour', 0);
const seek = (t) => {
  U.time.value = t;
  if (touring) {
    if (cam.fov !== 58) {
      cam.fov = 58;
      cam.updateProjectionMatrix();
    }
    tour.pose(cam, t);
  }
};
const cameras = Object.fromEntries(
  Object.entries(VIEWS).map(([k, [p, t, f]]) => {
    return [k, { position: [p[0], (k === 'high' || k === 'down' ? 0 : Math.max(0, land.heightAt(p[0], p[2]))) + p[1], p[2]], target: t, fov: f }];
  }),
);
window.APP = { T, S, U, r, scene, cam, sky, land, parts, draw, setView, VIEWS, sun, log };
window.__TJ_APP = {
  ready: true,
  scene,
  camera: cam,
  renderer: r,
  cameras,
  seek,
  duration: touring ? tour.duration : undefined,
  world,
  draw,
  state: () => ({ log: log.at(-1), ...count() }),
};
let last = 0;
addEventListener('resize', () => {
  r.setSize(innerWidth, innerHeight);
  cam.aspect = innerWidth / innerHeight;
  cam.updateProjectionMatrix();
});
// free walk: arrows or WASD, drag to look, Shift to run
const key = {};
let then = 0,
  walking = false;
const enter = () => {
  if (walking || touring) return;
  walking = true;
  walker.p.set(cam.position.x, 0, cam.position.z);
  walker.y = null;
  const e = new T.Euler().setFromQuaternion(cam.quaternion, 'YXZ');
  walker.yaw = e.y;
  walker.pitch = e.x;
};
addEventListener('keydown', (e) => {
  key[e.code] = 1;
  if (/Arrow|Key[WASD]/.test(e.code)) {
    enter();
    e.preventDefault();
  }
});
addEventListener('keyup', (e) => {
  key[e.code] = 0;
});
addEventListener('blur', () => {
  for (const k in key) key[k] = 0;
});
r.domElement.style.touchAction = 'none';
r.domElement.addEventListener('pointermove', (e) => {
  if (!e.buttons) return;
  enter();
  walker.yaw += e.movementX * 0.003;
  walker.pitch = Math.max(-1.2, Math.min(1.2, walker.pitch + e.movementY * 0.003));
});
if (!q('hold', 0))
  r.setAnimationLoop((t) => {
    const dt = Math.min(0.1, (t - then) / 1000);
    then = t;
    if (!window.__TJ_HOLD) {
      seek(touring ? (t / 1000) % tour.duration : t / 1000);
      if (walking)
        walker
          .move(
            dt,
            (key.KeyW || key.ArrowUp ? 1 : 0) - (key.KeyS || key.ArrowDown ? 1 : 0),
            (key.KeyD || key.ArrowRight ? 1 : 0) - (key.KeyA || key.ArrowLeft ? 1 : 0),
            key.ShiftLeft,
          )
          .pose(cam);
    }
    draw();
  });
