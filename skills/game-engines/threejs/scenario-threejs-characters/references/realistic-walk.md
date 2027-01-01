# A realistic person who walks: the complete page

The example to start from. One capture of one walk, played once, filmed whole and then close: body,
face, feet. It was run as printed here, on a free person. Change the person, the place and the
shots, keep the order.

Contents: [files](#files), [the page](#the-page), [what decides](#what-decides), [check](#check),
[what stays weak](#what-stays-weak).

## Files

| File         | From                                                                                                                                                                                   |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `person.glb` | `node scripts/mhr_person.mjs --print-recipe woman > recipe.json`, then `--lab <clone of Human Lab> --recipe recipe.json --out person.glb`. Or your own file with eyes, lids and shapes |
| `walk.bvh`   | One straight walk of 4 s or more, by one person, on flat ground. The ACCAD library is free with credit                                                                                 |
| `sky.jpg`    | A 360 degree picture of the place with a low sun (`scenario-skyboxes`, `scenario-threejs-look`)                                                                                        |
| `scripts/`   | The scripts of this skill, and `film_core.js` of `scenario-threejs-film`                                                                                                               |

## The page

```html
<!doctype html><meta charset="utf-8"><style>html, body { margin: 0; background: #000 }</style>
<script type="importmap">{ "imports": {
  "three": "./node_modules/three/build/three.webgpu.js", "three/webgpu": "./node_modules/three/build/three.webgpu.js",
  "three/tsl": "./node_modules/three/build/three.tsl.js", "three/addons/": "./node_modules/three/examples/jsm/" } }</script>
<script type="module" src="./walk.js"></script>
```

```js
// walk.js
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { BVHLoader } from 'three/addons/loaders/BVHLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Rig } from './scripts/rig.js';
import { bvhActor, retarget, retargetError, shoulderReport } from './scripts/retarget.js';
import { findContacts, plantFeet, footReport } from './scripts/feet.js';
import { openArms, clashReport } from './scripts/clash.js';
import { Hands, RELAXED } from './scripts/hands.js';
import { Face } from './scripts/face.js';
import { PeopleStage, followSun } from './scripts/people_stage.js';
import { dress } from './scripts/dress.js';
import { timeline, poseClip, ease } from './scripts/film_core.js';

const FPS = 30, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), { lerp, degToRad } = THREE.MathUtils;

// 1. The movement: one capture, nothing glued, nothing slowed. In a product, do this part offline and ship the clip
const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('./person.glb'), root = gltf.scene, hero = new Rig(root);
const take = bvhActor(await new BVHLoader().loadAsync('./walk.bvh')), actor = new Rig(take.root);
const moved = retarget(actor, hero, take.clip, { fps: 60 }).clip, contacts = findContacts(hero, moved), planted = plantFeet(hero, moved, { contacts });
const clip = openArms(hero, planted.clip, { fps: 30, maxDeg: 8 }).clip; // 8 for soft wide clothes, 35 for a stiff coat
const REPORT = { error: retargetError(actor, hero, take.clip, moved), shoulders: shoulderReport(hero, moved), knee: planted.kneeDegPerFrame, feet: footReport(hero, planted.clip, { contacts }), clothes: clashReport(hero, clip, { fps: 30 }) };
console.log(REPORT);

// 2. The place. The sun stands where it is in the picture of the sky, and it lights the side that the camera sees
const stage = await new PeopleStage({ exposure: 0.68, contrast: 1.05, lens: { keep: 0.45, depth: 5, size: 10 } }).init(), { renderer, scene, camera } = stage;
renderer.frameAutoUpdate = false; // this page decides when a frame starts
document.body.append(renderer.domElement);
const sky = await new THREE.TextureLoader().loadAsync('./sky.jpg');
sky.mapping = THREE.EquirectangularReflectionMapping;
sky.colorSpace = THREE.SRGBColorSpace;
scene.background = scene.environment = sky;
scene.backgroundRotation.y = scene.environmentRotation.y = degToRad(118.5); // brings the sun of this picture to SUN
scene.environmentIntensity = 1.15;
const SUN = { side: 37, height: 13 }, toSun = V().setFromSphericalCoords(1, degToRad(90 - SUN.height), degToRad(90 - SUN.side)); // side: 0 is +X, 90 is +Z, where she walks to
const sun = new THREE.DirectionalLight(0xffd9ae, 5);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow, { bias: -0.0004, normalBias: 0.02, radius: 2 });
const ground = new THREE.Mesh(new THREE.CircleGeometry(80, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardNodeMaterial({ color: 0x6d675e, roughness: 0.95 })); // your place goes here: flat under her feet
ground.receiveShadow = true;
scene.add(sun, sun.target, ground);

// 3. The person walks toward +Z
const steps = [...planted.plants.l, ...planted.plants.r].sort((a, b) => a.from - b.from), a = steps[0], b = steps.at(-1), holder = new THREE.Group();
if (!a) throw new Error('No foot contact found: the floor of this take is too far from the rest. Try findContacts(hero, moved, { drift: Infinity })');
holder.rotation.y = -Math.atan2(b.x - a.x, b.z - a.z);
holder.position.copy(V(a.x, 0, a.z).applyAxisAngle(V(0, 1, 0), holder.rotation.y)).negate();
holder.add(root);
scene.add(holder);
const EYES = { L: 'eye_L_pivot', R: 'eye_R_pivot' }; // the two nodes that turn, as your file names them
const person = dress(root, [sun]), hands = new Hands(hero), eye = (s) => root.getObjectByName(EYES[s]);
if (!eye('L') || !eye('R')) throw new Error(`No node ${EYES.L} or ${EYES.R} in this file: correct EYES`);
if (person.missing.length) console.warn('no material for', person.missing);
const face = new Face(root, { head: hero.bone.head, eyes: { left: eye('L'), right: eye('R') }, seed: 23, blinkEvery: [1.6, 3.4] });
face.mood = { eyeSquintLeft: 0.18, eyeSquintRight: 0.14, browInnerUp: 0.16, mouthSmileLeft: 0.13, mouthSmileRight: 0.11 }; // small and not symmetrical
const mixer = new THREE.AnimationMixer(root), action = mixer.clipAction(clip);
function body(t) {
  poseClip(action, t);
  mixer.update(0);
  for (const s of ['l', 'r']) hands.curl(s, RELAXED); // after the mixer. Flat hands look like a shop dummy
  holder.updateMatrixWorld(true);
}

// 4. Eyes and lids remember the frame before. Played once from the start and written down, any second can be drawn on its own
const N = Math.floor(clip.duration * FPS), track = [], at = (bone) => hero.bone[bone].getWorldPosition(V());
for (let i = 0; i <= N; i++) {
  const t = i / FPS;
  body(t);
  const h = at('head');
  face.gaze(t > 2.3 && t < 3.6 ? V(h.x + 7, 1.9, h.z + 16) : V(0, 0.9, h.z + 9)); // the path ahead, once a look at the view
  for (let k = 0; k < 4; k++) face.update(1 / FPS / 4);
  track.push({ hips: at('hips'), eyes: eye('L').getWorldPosition(V()).add(eye('R').getWorldPosition(V())).multiplyScalar(0.5), feet: at('lFoot').add(at('rFoot')).multiplyScalar(0.5),
    face: face.save() });
}
const speed = (track[N].hips.z - track[0].hips.z) / (N / FPS);
// The camera follows an average and not the head: the head then moves in the frame, as it does for a camera operator
function mean(key, t, reach) {
  const sum = V(), from = Math.round((t - reach) * FPS), to = Math.round((t + reach) * FPS);
  for (let i = from; i <= to; i++) {
    const j = Math.min(N, Math.max(0, i));
    sum.add(track[j][key]);
    sum.z += ((i - j) / FPS) * speed;
  }
  return sum.multiplyScalar(1 / (to - from + 1));
}

// 5. Shots: the whole walk in one take, then close shots of the same take. side: where the camera stands, 90 is straight ahead of her
const L = Math.min(clip.duration, 6.6), around = (side, d, y) => V(Math.cos(degToRad(side)) * d, y, Math.sin(degToRad(side)) * d);
const film = timeline({ fps: FPS, duration: L + 4.6, shots: [{ name: 'walk', at: 0, take: 0 }, { name: 'face', at: L, take: 1.5 }, { name: 'feet', at: L + 2.6, take: 1 }] });
const SHOTS = { // keep: depth in meters that stays sharp. reach: contact shade. box: half the width of the shadow map
  walk(t) { const k = ease.rest(Math.min(1, t / L)), h = mean('hips', t, 0.7); return { pos: h.clone().add(around(lerp(112, 98, k), lerp(7.4, 2.9, k), lerp(0.75, 0.42, k))), aim: h.clone().add(V(lerp(-0.9, 0, k), 0.3, 0)), fov: 30, keep: lerp(5, 1.2, k), reach: 0.04, box: 5, sharp: 'eyes' }; },
  face(t) { const e = mean('eyes', t, 0.28); return { pos: e.clone().add(around(92, 2.1, 0.02)), aim: e.clone().add(V(0, -0.035, 0)), fov: 10.5, keep: 0.45, reach: 0.016, box: 1.4, sharp: 'eyes' }; },
  feet(t) { const f = mean('feet', t, 0.5).setY(0); return { pos: f.clone().add(around(64, 2.2, 0.3)), aim: f.clone().add(V(0, 0.22, 0)), fov: 26, keep: 2.5, reach: 0.04, box: 3, sharp: 'feet' }; },
};
function pose(t) {
  const { shot, local } = film.at(t), time = shot.take + local, now = track[Math.min(N, Math.round(time * FPS))], s = SHOTS[shot.name](time);
  body(time);
  face.load(now.face);
  Object.assign(camera, { fov: s.fov, near: 0.05, far: 400 });
  camera.position.copy(s.pos);
  camera.lookAt(s.aim);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  stage.look = now[s.sharp];
  stage.lens.keep.value = s.keep;
  stage.contact.reach.value = s.reach;
  followSun(sun, toSun, now.hips, s.box);
  holder.updateMatrixWorld(true);
}
function resize(w, h) {
  stage.resize(w, h, 1);
  if (!stage.pipeline) stage.build();
}
function seek(t) { // nothing awaited between render() and the copy of the canvas, or one frame in two is white
  pose(Math.min(film.frames - 1, Math.round(t * FPS)) / FPS);
  renderer.updateFrame(1 / FPS);
  person.update(camera);
  stage.render();
}
resize(innerWidth, innerHeight);
pose(0);
await renderer.compileAsync(scene, camera);
for (const shot of film.shots) seek(shot.at ?? shot.from); // warm up each shot
window.REPORT = REPORT;
window.FILM = { ...film, canvas: renderer.domElement, resize, seek, events: [], dark: [], light: [], texts: () => [], subject: () => [] }; // read by film.mjs
window.__TJ_APP = { ready: Promise.resolve(true) };
if (!new URLSearchParams(location.search).has('w') && !navigator.webdriver) renderer.setAnimationLoop((ms) => seek((ms / 1000) % film.duration)); // a visitor sees it play
```

## What decides

Each line comes from a first take that looked clumsy or fake.

| Do                                                                                    | Or else                                                                                                                   |
| ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| A flat path for a walk recorded on flat ground. Stairs want a take recorded on stairs | The knees rise like in a parade                                                                                           |
| One take for the whole shot. Close shots show the same take again                     | The body restarts at each join                                                                                            |
| `plantFeet` with its defaults: hips lowered over one step, clearance given in 0.1 s   | 7.3 cm of bounce in the hips, a knee that snaps by 13 degrees in a frame. Now 5.7 and 8.6, for 4.9 and 6.6 in the capture |
| `RELAXED` fingers after the mixer                                                     | Flat hands                                                                                                                |
| Gaze on the path, one look aside, blinks, a smile that is not symmetrical             | A sleepwalker                                                                                                             |
| Camera 55 to 65 degrees from the sun, on the lit side                                 | A gray face in front of a bright place                                                                                    |
| One exposure for the whole scene: the forehead as gray as in the photo                | Body too dark as soon as the sky looks right                                                                              |
| `followSun()`: 1.4 m around a face, 3 to 5 around a body                              | Steps on the cheek, or shadow edges that crawl                                                                            |
| Anything tall out of the line between the sun and the path                            | A low sun throws the shadow of a signpost over the eyes and of a bench over the legs. It looks like a fault of the skin   |
| The camera over the path, no sharp grass in front of it                               | Blades flicker in front of the feet                                                                                       |
| Hair hidden under a hat, neck hidden by a scarf                                       | Hair through the wool                                                                                                     |
| Arms opened as little as the clothes allow: `maxDeg` 8 for a soft sweater             | The default clears every centimeter and she walks like a cowboy                                                           |

## Check

1. Read `window.REPORT`. _Gate: `error.meanDeg` under 4, `shoulders.ok` true, slide under 1 cm on
   average, `knee` under 10 degrees per frame._ `palmMeanDeg` is null for a capture without fingers:
   look at the hands. Soft clothes may keep frames in `clothes`: look at the deepest one.
2. From your project:
   `TJ_PLAYWRIGHT=<folder with Playwright> node <skills>/scenario-threejs-film/scripts/film.mjs stills walk.html --per-shot 4`.
   The script stays in its skill, the page is a path from where you are. _Gate: lit face, both eyes
   alive, hands at rest, soles flat on the ground._
3. `render`, `join`, then `check film.mp4 --film <dir>/film.json`. Watch it once at normal speed
   before you show it: a contact sheet hides clumsy movement.

## What stays weak

The free person has a young, generic face, smooth clothes and brows that look drawn when the lens is
very close. Her sweater touches the sleeves. Cloth does not swing by itself: add `springs` for a
scarf or a bag. Say so, and keep the closest shot at the width of the face.
