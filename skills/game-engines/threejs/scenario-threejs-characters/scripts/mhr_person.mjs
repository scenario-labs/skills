#!/usr/bin/env node
// mhr_person.mjs: an invented, dressed adult for the web, as one GLB. Separate eyes that turn, real lids, teeth and tongue, and 51 ARKit face shapes.
//
// It drives Human Lab, a person editor that runs in the browser, and adds what its own export leaves out: the face shapes. Then it packs the file.
//
// Credits. Both projects are under the Apache License 2.0: keep these two lines next to any person you publish.
//   Human Lab, Andres Villa Torres, https://github.com/ndr3svt/humanLab (clothes, hair, skin, pictures, export)
//   MHR, Momentum Human Rig, Meta, https://github.com/facebookresearch/MHR (body, face, 127 joints, 72 expressions)
// Modified here, in memory only, the clone is never written to:
//   site/js/out/person.js: reads the face in 51 shapes and writes them as morph targets, and paints the head at 4096 pixels
//   site/js/out/glb.js: writes morph targets
// The mixtures in faceShapes() follow the table MAP of site/js/track/face.js. The two starting recipes use the averages of randomPerson() in site/js/recipe.js.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HELP = `node mhr_person.mjs --print-recipe woman|man [--out recipe.json]
node mhr_person.mjs --lab <folder of the humanLab clone> --recipe recipe.json --out person.glb [--hair fine|light]

  --print-recipe  a starting recipe, to the screen or to a new file. Change it, or open it in Human Lab and save it from there
  --hair          fine (default): about 400,000 triangles, for close shots. light: wide cards, about 90,000, for phones, groups and people seen from 3 m

The clone:    git clone https://github.com/ndr3svt/humanLab && git -C humanLab checkout 31760349996947ee00f7f3dd63dea60ee897bedb
The packages: npm i -D playwright-core three@0.187.0 sharp meshoptimizer @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions
They are looked up in GLB_MODULES, TJ_PLAYWRIGHT, the current folder, then this folder. Without three, the page loads it from the address Human Lab uses.
Needs Google Chrome and the skill scenario-threejs-expert beside this one (or TJ_LIB=/path/tj_lib.mjs).
Exit code: 0 written, 1 failed, 2 wrong use.`;

const COMMIT = '31760349996947ee00f7f3dd63dea60ee897bedb';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const TIME_LIMIT = 240; // seconds for the export in Chrome

class Stop extends Error {
  constructor(message, code = 1) {
    super(message);
    this.code = code;
  }
}

// ---------- the starting recipes ----------
// coef: shape of the body (0 to 19) and of the face (20 to 39), in standard deviations. Averages of each sex plus a few small differences, so that nobody is copied.
// Without coef, Human Lab takes the shape of its default man, also for a woman.
const RECIPES = {
  woman: {
    v: 1,
    sex: 'f',
    coef: {
      ...{ 0: -1, 1: 0.75, 3: 0.3, 5: -0.25 },
      ...{ 20: -1.22, 21: -0.64, 22: -0.41, 23: 0.55, 24: -0.76, 25: -0.5, 26: -0.18, 27: -0.22, 28: 0.29, 29: -0.9 },
      ...{ 30: -1.01, 31: 0.71, 32: -0.89, 33: -0.74, 34: 0.44, 35: 0.28, 36: -0.39, 37: -0.04, 38: 0.57, 39: -0.04 },
    },
    scale: { height: 168, legs: 0.1, arms: 0, shoulders: -0.2, hands: -0.4, neck: -0.1, fingers: 0 },
    face: { edges: 0.6, nose: 1, tip: 0, holes: 1 },
    skin: { tone: 1.35, redness: 0.95, freckles: 0.3, moles: 0.6, stubble: 0, oil: 0.9, relief: 1.1, veins: 0.25, lips: 0.62, sun: 0.3 },
    eyes: { color: '#5d5a34', inner: '#7a5a2c', pupil: 0.36, ring: 0.75, red: 0.2 },
    hair: { style: 'bun', color: '#4a3425', grey: 0, length: 1, volume: 1, density: 1, tie: 0.5, side: 1, seed: 412, brows: 0.6, lashes: 1.3 },
    clothes: { top: 'sweater', bottom: 'chinos', outer: 'none', feet: 'trainers', tee: '#7f8f7c', jeans: '#3a3f4a', shoe: '#eeece7', accent: '#4b5a62' },
    light: 'studio',
  },
  man: {
    v: 1,
    sex: 'm',
    coef: {
      ...{ 0: -0.75, 1: -1.05, 2: 0.3, 4: -0.3 },
      ...{ 20: -0.1, 21: -0.1, 22: -0.5, 23: 0.4, 24: -0.8, 25: -0.7, 26: -0.4, 27: 0.5, 28: 0.3, 29: -0.4 },
      ...{ 30: 0.35, 31: 0.3, 33: -0.45, 35: 0.4, 37: 0.5, 38: -0.3 },
    },
    scale: { height: 179, legs: 0, arms: 0.1, shoulders: 0.2, hands: 0.05, neck: 0.1, fingers: 0 },
    face: { edges: 1.1, nose: 1, tip: 0, holes: 1 },
    skin: { tone: 2.3, redness: 0.9, freckles: 0.1, moles: 0.5, stubble: 0.6, oil: 1, relief: 1.45, veins: 0.5, lips: 0.42, sun: 0.3 },
    eyes: { color: '#38220f', inner: '#4a2c14', pupil: 0.36, ring: 0.75, red: 0.25 },
    hair: { style: 'crop', color: '#1c1614', grey: 0, length: 1, volume: 1, density: 1, side: -1, seed: 87, brows: 1.05, lashes: 1 },
    clothes: { top: 'tee', bottom: 'chinos', outer: 'jacket', feet: 'trainers', tee: '#d9d4c7', jeans: '#5d6048', coat: '#3a5478', shoe: '#3a3d42', accent: '#d9d4c7' },
    light: 'studio',
  },
};

// ---------- the face shapes ----------
// 51 of the 52 ARKit shapes, each as a mixture of the 72 expressions of MHR. 1 is the full shape. tongueOut is missing: MHR has no such expression.
function faceShapes() {
  const shapes = {
    browInnerUp: { innerBrowRaiser_L: 1, innerBrowRaiser_R: 1 },
    cheekPuff: { cheekPuff_L: 1, cheekPuff_R: 1 },
    jawForward: { jawThrust: 1 },
    jawLeft: { jawSidewaysLeft: 1 },
    jawRight: { jawSidewaysRight: 1 },
    jawOpen: { jawDrop: 1 },
    mouthClose: { lipsToward_LB: 1, lipsToward_LT: 1, lipsToward_RB: 1, lipsToward_RT: 1 },
    mouthFunnel: { lipFunneler_LB: 1, lipFunneler_LT: 1, lipFunneler_RB: 1, lipFunneler_RT: 1 },
    mouthPucker: { lipPucker_L: 1, lipPucker_R: 1 },
    mouthLeft: { mouthLeft: 1 },
    mouthRight: { mouthRight: 1 },
    mouthRollLower: { lipSuck_LB: 1, lipSuck_RB: 1 },
    mouthRollUpper: { lipSuck_LT: 1, lipSuck_RT: 1 },
    mouthShrugLower: { chinRaiser_B: 1 },
    mouthShrugUpper: { chinRaiser_T: 0.8 },
  };
  for (const [side, end, inward, outward] of [
    ['Left', '_L', 'Right', 'Left'],
    ['Right', '_R', 'Left', 'Right'],
  ]) {
    const both = {
      browDown: { browLowerer: 0.9 },
      browOuterUp: { outerBrowRaiser: 1 },
      cheekSquint: { cheekRaiser: 1 },
      eyeBlink: { eyesClosed: 1 },
      eyeLookDown: { eyesLookDown: 1 }, // these four move the lids only: turn the eyeball with its pivot
      eyeLookUp: { eyesLookUp: 1 },
      eyeLookIn: { [`eyesLook${inward}`]: 1 },
      eyeLookOut: { [`eyesLook${outward}`]: 1 },
      eyeSquint: { lidTightener: 0.8, cheekRaiser: 0.25 },
      eyeWide: { upperLidRaiser: 1 },
      mouthDimple: { dimpler: 0.8 },
      mouthFrown: { lipCornerDepressor: 1 },
      mouthLowerDown: { lowerLipDepressor: 1 },
      mouthPress: { lipPressor: 0.9 },
      mouthSmile: { lipCornerPuller: 1, cheekRaiser: 0.35 },
      mouthStretch: { lipStretcher: 0.9 },
      mouthUpperUp: { upperLipRaiser: 0.9, nasolabialFurrow: 0.3 },
      noseSneer: { noseWrinkler: 1, nostrilDilator: 0.4 },
    };
    for (const [name, mixture] of Object.entries(both))
      shapes[name + side] = Object.fromEntries(Object.entries(mixture).map(([expression, amount]) => [expression + end, amount]));
  }
  return shapes;
}

// This function is not called here: its text is added to Human Lab's exporter and runs in the page, where THREE, EXPR, flat, pull and faceHairs exist.
// Each shape is set on the living person and read off as the difference to the calm face, in the space of the joint that carries the part.
/* global THREE, EXPR, flat, pull, faceHairs */
function addFaceShapes(shapes, { human, parts, stiff, small, bones, lift, toHead, hairToHead }) {
  const geometry = human.headPart.geo,
    { position, normal, si: joints, sw: weights } = geometry.attributes,
    point = new THREE.Vector3(),
    head = parts.find((part) => part.name === 'Head'),
    followers = Object.entries({
      'Lower teeth': human.mouth.lo[0],
      'Lower gums': human.mouth.lo[1],
      Tongue: human.mouth.tg,
      Mouth: human.mouth.lining,
      'Right eye corner': human.wet[0].car,
      'Left eye corner': human.wet[1].car,
    }).map(([name, mesh]) => ({ part: stiff.find((part) => part.name === name), mesh }));

  const moved = (values, matrix) => {
    const out = new Float32Array(values.length);
    for (let i = 0; i < values.length; i += 3) point.fromArray(values, i).applyMatrix4(matrix).toArray(out, i);
    return out;
  };
  const difference = (a, b) => a.map((value, i) => value - b[i]);
  const readFace = () => {
    human.refresh();
    human.headPart.upload();
    human.faceHair.update();
    const hairs = faceHairs(human);
    return {
      head: pull(flat(position), flat(normal), flat(joints), flat(weights), bones, position.count, lift, 1 / 65535),
      followers: followers.map(({ mesh }) => moved(flat(mesh.geometry.attributes.position), toHead.clone().multiply(mesh.matrix))),
      brows: moved(hairs.Brows.pos, hairToHead),
      lashes: moved(hairs.Lashes.pos, hairToHead),
    };
  };

  human.expr.fill(0);
  const calm = readFace();
  for (const part of [head, ...followers.map((follower) => follower.part), small.Brows, small.Lashes]) part.targets = [];
  for (const mixture of Object.values(shapes)) {
    human.expr.fill(0);
    for (const [expression, amount] of Object.entries(mixture)) {
      const index = EXPR.indexOf(expression);
      if (index < 0) throw new Error(`MHR has no expression ${expression}`);
      human.expr[index] = amount;
    }
    const face = readFace();
    head.targets.push({ pos: difference(face.head.pos, calm.head.pos), nor: difference(face.head.nor, calm.head.nor) });
    followers.forEach(({ part }, i) => part.targets.push({ pos: difference(face.followers[i], calm.followers[i]) }));
    small.Brows.targets.push({ pos: difference(face.brows, calm.brows) });
    small.Lashes.targets.push({ pos: difference(face.lashes, calm.lashes) });
  }
  human.expr.fill(0);
  readFace();
  return Object.keys(shapes);
}

// ---------- the changes to Human Lab ----------
// [text that must be there exactly once, text that takes its place]
const PATCHES = {
  'js/out/person.js': [
    [`import { LOOKS } from '../cloth/material.js';`, `import { LOOKS } from '../cloth/material.js';\nimport { EXPR } from '../face.js';`],
    [`px = eye ?`, `px = k === 'head' ? 4096 : eye ?`],
    [
      `const takes = arms && moves`,
      `const shapeNames = addFaceShapes(${JSON.stringify(faceShapes())}, { human: h, parts, stiff, small, bones, lift, toHead: near(J.c_head).multiply(metre), hairToHead: onHead });
    const takes = arms && moves`,
    ],
    [
      `weights: take(p.weights, 4) }; }`,
      `weights: take(p.weights, 4), targets: p.targets?.map((t) => ({ pos: take(t.pos, 3), nor: take(t.nor, 3) })) }; }`,
    ],
    [`joints: p.joints, weights: p.weights })`, `joints: p.joints, weights: p.weights, targets: p.targets })`],
    [`mesh = F.mesh(p.name, prims);`, `mesh = F.mesh(p.name, prims, p.targets && shapeNames);`],
    [
      `mesh: F.mesh(name, [{ ...G, uv: G.uv && short(G.uv), material }])`,
      `mesh: F.mesh(name, [{ ...G, uv: G.uv && short(G.uv), material }], G.targets && shapeNames)`,
    ],
  ],
  'js/out/glb.js': [
    [`mesh(name, parts) {`, `mesh(name, parts, shapeNames) {`],
    [
      `{ name, primitives: parts.map(`,
      `{ name, ...(shapeNames ? { extras: { targetNames: shapeNames }, weights: shapeNames.map(() => 0) } : {}), primitives: parts.map(`,
    ],
    [
      `material: p.material }; }) });`,
      `material: p.material, ...(p.targets ? { targets: p.targets.map((t) => ({
        POSITION: this.numbers(t.pos, 3, { target: 'vertex', range: true }),
        ...(t.nor ? { NORMAL: this.numbers(t.nor, 3, { target: 'vertex' }) } : {}),
      })) } : {}) }; }) });`,
    ],
  ],
};

// Reads the two files of the clone and returns their changed text. Nothing is written.
function patchedFiles(site) {
  const changed = new Map();
  for (const [name, patches] of Object.entries(PATCHES)) {
    const file = path.join(site, name);
    if (!fs.existsSync(file)) throw new Stop(`Human Lab has no file site/${name}: is --lab the top folder of the clone?`);
    let text = fs.readFileSync(file, 'utf8');
    for (const [before, after] of patches) {
      const times = text.split(before).length - 1;
      if (times !== 1) throw new Stop(`site/${name} is not the one this script knows: this text was found ${times} times instead of once:\n  ${before}`);
      text = text.replace(before, () => after);
    }
    changed.set(`/${name}`, `// MODIFIED by mhr_person.mjs. Original: Human Lab, Andres Villa Torres, Apache License 2.0\n${text}`);
  }
  changed.set('/js/out/person.js', `${changed.get('/js/out/person.js')}\n${addFaceShapes}\n`);
  return changed;
}

function checkCommit(lab) {
  const git = (...args) => execFileSync('git', ['--no-optional-locks', '-C', lab, ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  let commit, edited;
  try {
    commit = git('rev-parse', 'HEAD');
    edited = git('status', '--porcelain', '--', 'site');
  } catch (error) {
    throw new Stop(`git could not read ${lab}: ${String(error.stderr || error.message).split('\n')[0]}. --lab must be a git clone of https://github.com/ndr3svt/humanLab`);
  }
  if (commit !== COMMIT) throw new Stop(`The clone is at commit ${commit}. This script was written for ${COMMIT}. Run: git -C <clone> checkout ${COMMIT}`);
  if (edited) throw new Stop(`The clone has changes of its own in site/. Use an untouched clone. Changed:\n${edited}`);
}

// ---------- packages ----------
function locate(name) {
  for (const folder of [process.env.GLB_MODULES, process.env.TJ_PLAYWRIGHT, process.cwd(), HERE].filter(Boolean)) {
    try {
      return createRequire(path.join(path.resolve(folder), 'x.js')).resolve(name);
    } catch {
      /* next folder */
    }
  }
  return null;
}
async function load(name) {
  const file = locate(name);
  if (!file) throw new Stop(`Package ${name} was not found. Run: npm i -D ${name}   or set GLB_MODULES to a folder that has it.`);
  return import(pathToFileURL(file).href);
}

async function browserTools() {
  const file = process.env.TJ_LIB || path.join(HERE, '../../scenario-threejs-expert/scripts/tj_lib.mjs');
  if (!fs.existsSync(file)) throw new Stop('tj_lib.mjs was not found: put the skill scenario-threejs-expert beside this one, or set TJ_LIB to its tj_lib.mjs.');
  return import(pathToFileURL(file).href);
}

// Returns { name, webp(bytes, side, quality), blue(bytes): the average of the blue channel, 0 to 255 }
async function pictureTool() {
  if (locate('sharp')) {
    const sharp = (await load('sharp')).default;
    const webp = (bytes, side, quality) =>
      sharp(bytes).resize({ width: side, height: side, fit: 'inside', withoutEnlargement: true }).webp({ quality, effort: 5, smartSubsample: true }).toBuffer();
    return { name: 'sharp', webp, blue: async (bytes) => (await sharp(bytes).stats()).channels[2].mean };
  }
  try {
    execFileSync('magick', ['-version'], { stdio: 'ignore' });
  } catch {
    throw new Stop('Neither sharp nor ImageMagick 7 (the command magick) was found, and the pictures need one of them. Run: npm i -D sharp');
  }
  const convert = (bytes, side, quality) =>
    execFileSync('magick', ['-', '-resize', `${side}x${side}>`, '-quality', String(quality), '-define', 'webp:use-sharp-yuv=1', 'webp:-'], {
      input: bytes,
      maxBuffer: 2 ** 28,
      timeout: 30000, // seen once: the command hung at its start and never came back
    });
  const webp = (...picture) => {
    try {
      return convert(...picture);
    } catch {
      return convert(...picture);
    }
  };
  const blue = (bytes) => Number(execFileSync('magick', ['-', '-resize', '64x64!', '-format', '%[fx:255*mean.b]', 'info:'], { input: bytes, encoding: 'utf8', timeout: 30000 }));
  return { name: 'ImageMagick', webp, blue };
}

// Human Lab loads three 0.187.0 from a public address. A local 0.187 does the same without a network. Never 0.188 here: with it the relief of the clothes
// comes out black, without any message, and the clothes are then lit as if they faced nowhere. The finished person is fine in three 0.188.
function findThree() {
  const file = locate('three/webgpu'),
    version = file && JSON.parse(fs.readFileSync(path.join(path.dirname(file), '../package.json'), 'utf8')).version;
  if (/^0\.187\./.test(version || '')) return { version: `${version}, local`, folder: path.dirname(file), url: '/three-build/' };
  return { version: '0.187.0, from cdn.jsdelivr.net', folder: null, url: 'https://cdn.jsdelivr.net/npm/three@0.187.0/build/' };
}

// ---------- the export, in Chrome ----------
const exportPage = (threeUrl, hair) => `<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><canvas id="view"></canvas>
<script type="importmap">{ "imports": { "three": "${threeUrl}three.webgpu.js", "three/webgpu": "${threeUrl}three.webgpu.js", "three/tsl": "${threeUrl}three.tsl.js" } }</script>
<script type="module">
  import { HumanLab } from './js/api.js';
  import { exportPerson } from './js/out/person.js';
  const say = (step) => (window.STEP = step);
  const base64 = (bytes) => new Promise((done) => {
    const reader = new FileReader();
    reader.onload = () => done(reader.result.split(',')[1]);
    reader.readAsDataURL(new Blob([bytes]));
  });
  try {
    say('Opening Human Lab');
    const lab = await HumanLab.create({ canvas: document.querySelector('#view'), base: './data/', physics: 'sync' });
    lab.load(await window.giveRecipe());
    say('Sewing the clothes');
    await lab.ready;
    lab.human.face.auto = false;
    for (let i = 0; i < 60; i++) lab.step(1 / 60); // one second for cloth and hair to settle
    const file = await exportPerson(lab, { pose: 'arms', hair: '${hair}', size: 2048, moves: true }, say);
    for (let at = 0; at < file.length; at += 24e6) await window.takeBytes(await base64(file.subarray(at, at + 24e6)));
    window.RESULT = { ok: true };
  } catch (error) {
    window.RESULT = { error: String(error?.stack || error) };
  }
</script>`;

async function exportFromHumanLab({ site, recipe, hair, three, tools }) {
  const changed = patchedFiles(site),
    pieces = [],
    problems = [],
    server = await tools.serve(site);
  let chrome;
  try {
    chrome = await tools.browser();
    const page = await chrome.newPage({ viewport: { width: 1200, height: 800 } }),
      origin = new URL(server.url).origin;
    page.on('pageerror', (error) => problems.push(String(error?.stack || error)));
    page.on('console', (message) => message.type() === 'warning' && message.text().startsWith('sewing') && console.error(`  Human Lab says: ${message.text()}`));
    await page.route(
      (url) => url.origin === origin,
      (route) => {
        const name = new URL(route.request().url()).pathname;
        if (name === '/mhr_person.html') return route.fulfill({ contentType: 'text/html; charset=utf-8', body: exportPage(three.url, hair) });
        if (changed.has(name)) return route.fulfill({ contentType: 'text/javascript; charset=utf-8', body: changed.get(name) });
        if (three.folder && name.startsWith(three.url)) return route.fulfill({ path: path.join(three.folder, path.basename(name)) });
        return route.continue();
      },
    );
    await page.exposeFunction('giveRecipe', () => recipe);
    await page.exposeFunction('takeBytes', (text) => void pieces.push(Buffer.from(text, 'base64')));
    await page.goto(`${server.url}mhr_person.html`);
    const start = Date.now();
    let step = '';
    for (;;) {
      const now = await page.evaluate(() => ({ step: window.STEP || '', result: window.RESULT || null }));
      if (now.step !== step) console.error(`  ${String(Math.round((Date.now() - start) / 1000)).padStart(3)} s  ${(step = now.step)}`);
      if (now.result?.ok) return Buffer.concat(pieces);
      const problem = now.result?.error || problems[0];
      if (problem) throw new Stop(`Human Lab stopped at "${step || 'the start'}": ${problem}`);
      if (Date.now() - start > TIME_LIMIT * 1000) throw new Stop(`No file after ${TIME_LIMIT} seconds. Last step: "${step}". Is the graphics card busy, or missing?`);
      await new Promise((next) => setTimeout(next, 250));
    }
  } finally {
    await chrome?.close();
    server.close();
  }
}

// ---------- names ----------
// What Human Lab calls a part, and its name in the file. cloth_ marks what may be replaced by another outfit.
const PARTS = {
  Head: 'skin',
  Arms: 'skin_arms',
  Body: 'skin_body',
  Feet: 'skin_feet',
  Nails: 'nails',
  'Left eye': 'eye_L',
  'Right eye': 'eye_R',
  'Left eye corner': 'lacrimal_L',
  'Right eye corner': 'lacrimal_R',
  Lashes: 'lashes',
  Brows: 'brows',
  Hair: 'hair',
  'Upper teeth': 'teeth_upper',
  'Lower teeth': 'teeth_lower',
  'Upper gums': 'gums_upper',
  'Lower gums': 'gums_lower',
  Tongue: 'tongue',
  Mouth: 'mouth',
  Top: 'cloth_top',
  'Top, buttons and zips': 'cloth_top_buttons',
  Bottom: 'cloth_bottom',
  'Bottom, buttons and zips': 'cloth_bottom_buttons',
  'Outer layer': 'cloth_outer',
  'Outer layer, buttons and zips': 'cloth_outer_buttons',
  Shoes: 'cloth_shoes',
  'Hair tie': 'cloth_tie',
};

// The joints of MHR under the names of Rig in rig.js. Written into the file: new Rig(gltf.scene, { bones: gltf.scene.userData.bones })
function humanoidBones() {
  const bones = { hips: 'root', spine0: 'c_spine0', spine1: 'c_spine1', spine2: 'c_spine3', neck: 'c_neck', head: 'c_head', jaw: 'c_jaw' };
  for (const side of ['l', 'r']) {
    const limbs = { Thigh: 'upleg', Shin: 'lowleg', Foot: 'foot', Toe: 'ball', Clav: 'clavicle', Arm: 'uparm', Fore: 'lowarm', Hand: 'wrist', Eye: 'eye' };
    for (const [slot, joint] of Object.entries(limbs)) bones[side + slot] = `${side}_${joint}`;
    for (const finger of ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky'])
      for (const n of [1, 2, 3]) bones[side + finger + n] = `${side}_${finger.toLowerCase()}${n}`;
  }
  return bones;
}

function nameParts(root) {
  for (const mesh of root.listMeshes()) {
    const name = PARTS[mesh.getName()];
    if (!name) throw new Stop(`Human Lab wrote a part this script does not know: ${mesh.getName()}`);
    const nodes = mesh.listParents().filter((parent) => parent.propertyType === 'Node');
    for (const node of nodes) node.setName(name);
    mesh.setName(name);
    for (const primitive of mesh.listPrimitives()) primitive.getMaterial().setName(name);
  }
}

// ---------- the eyes ----------
// Each eyeball gets a parent, eye_L_pivot and eye_R_pivot, that stands straight when the head does: rotation.y looks left and right, rotation.x up and down.
function addEyePivots(doc, transformMesh) {
  for (const side of ['L', 'R']) {
    const eye = doc.getRoot().listNodes().find((node) => node.getName() === `eye_${side}`),
      joint = eye.getParentNode(),
      [x, y, z, w] = joint.getWorldRotation(),
      pivot = doc.createNode(`eye_${side}_pivot`).setRotation([-x, -y, -z, w]);
    transformMesh(eye.getMesh(), rotationMatrix(x, y, z, w));
    joint.addChild(pivot);
    pivot.addChild(eye);
  }
}
const rotationMatrix = (x, y, z, w) => [
  ...[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0],
  ...[2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0],
  ...[2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0],
  ...[0, 0, 0, 1],
];

// ---------- packing ----------
// Longest side in pixels and WebP quality, by the kind of picture. The face is what people look at.
function pictureSize(name) {
  const face = name.startsWith('Head');
  if (/colour$/.test(name)) return face ? [3072, 90] : / eye /.test(name) ? [1024, 92] : [2048, 85];
  if (/relief$/.test(name)) return [2048, face ? 93 : 88];
  if (/roughness$/.test(name)) return [1024, 80];
  return [1024, 90];
}

async function packPictures(root, tool) {
  for (const texture of root.listTextures()) {
    const name = texture.getName(),
      [side, quality] = pictureSize(name);
    // a flat surface is (128, 128, 255) in a normal map
    if (/relief$/.test(name) && (await tool.blue(texture.getImage())) < 180) throw new Stop(`The picture "${name}" is not a normal map: its blue is under 180. The browser failed to draw it. Nothing was written.`);
    texture.setImage(new Uint8Array(await tool.webp(texture.getImage(), side, quality))).setMimeType('image/webp');
  }
}

// Face shapes stay plain numbers. Packed as short integers, GLTFLoader gives them as InterleavedBufferAttribute, which has no id. WebGPURenderer r188 tells the shapes
// of two meshes apart by that id (renderers/common/RenderObject.js), so lashes, teeth and tongue would all move with the shapes of the first mesh drawn.
// Rounded, they still shrink well: 1/32768 of half the part, well under a hundredth of a millimeter on a head.
function unpackShapes(root) {
  const done = new Set(),
    value = [0, 0, 0];
  for (const mesh of root.listMeshes())
    for (const primitive of mesh.listPrimitives())
      for (const target of primitive.listTargets())
        for (const semantic of target.listSemantics()) {
          const accessor = target.getAttribute(semantic),
            steps = semantic === 'POSITION' ? 32768 : 256;
          if (done.has(accessor)) continue;
          done.add(accessor);
          const plain = new Float32Array(accessor.getCount() * 3);
          for (let i = 0; i < accessor.getCount(); i++) {
            accessor.getElement(i, value);
            for (let axis = 0; axis < 3; axis++) plain[i * 3 + axis] = Math.round(value[axis] * steps) / steps;
          }
          accessor.setNormalized(false).setArray(plain);
        }
}

// Height of the body from the sole to the top of the skull, hair left out. Read before packing, while the numbers are still meters.
function heightOf(root) {
  let low = Infinity,
    high = -Infinity;
  for (const mesh of root.listMeshes()) {
    if (!/^(skin|cloth)/.test(mesh.getName())) continue;
    for (const primitive of mesh.listPrimitives()) {
      const position = primitive.getAttribute('POSITION');
      low = Math.min(low, position.getMin([])[1]);
      if (mesh.getName() === 'skin') high = Math.max(high, position.getMax([])[1]);
    }
  }
  return high - low;
}

async function pack(raw, tool) {
  const { NodeIO, Logger } = await load('@gltf-transform/core'),
    { ALL_EXTENSIONS, EXTMeshoptCompression, EXTTextureWebP } = await load('@gltf-transform/extensions'),
    { dedup, prune, quantize, reorder, resample, transformMesh } = await load('@gltf-transform/functions'),
    { MeshoptEncoder, MeshoptDecoder } = await load('meshoptimizer');
  await MeshoptEncoder.ready;
  await MeshoptDecoder.ready;
  const quiet = new Logger(Logger.Verbosity.ERROR);
  const io = new NodeIO()
    .setLogger(quiet)
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
  const doc = (await io.readBinary(new Uint8Array(raw))).setLogger(quiet),
    root = doc.getRoot();

  nameParts(root);
  addEyePivots(doc, transformMesh);
  const height = heightOf(root),
    joints = new Set(root.listSkins().flatMap((skin) => skin.listJoints().map((joint) => joint.getName()))),
    wanted = Object.entries(humanoidBones()),
    bones = Object.fromEntries(wanted.filter(([, joint]) => joints.has(joint))),
    unmapped = wanted.filter(([, joint]) => !joints.has(joint)).map(([slot, joint]) => `${slot} (${joint})`);
  root.listScenes()[0].listChildren()[0].setName('person');
  root.listScenes()[0].setExtras({ bones });
  Object.assign(root.getAsset(), {
    generator: 'Human Lab exporter, modified by mhr_person.mjs',
    copyright: 'Human Lab, Andres Villa Torres, Apache-2.0. MHR, Meta, Apache-2.0',
  });

  await packPictures(root, tool);
  doc.createExtension(EXTTextureWebP).setRequired(true);
  await doc.transform(
    resample(),
    dedup(),
    prune({ keepLeaves: true, keepAttributes: true }), // all 127 joints stay
    reorder({ encoder: MeshoptEncoder, target: 'size' }),
    quantize({ quantizePosition: 16, quantizeNormal: 10, quantizeTexcoord: 14 }),
  );
  unpackShapes(root);
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const bytes = await io.writeBinary(doc);

  const order = Object.values(PARTS),
    parts = root
      .listMeshes()
      .map((mesh) => ({
        name: mesh.getName(),
        triangles: mesh.listPrimitives().reduce((sum, primitive) => sum + primitive.getIndices().getCount() / 3, 0),
        shapes: mesh.listPrimitives()[0].listTargets().length,
      }))
      .sort((a, b) => order.indexOf(a.name) - order.indexOf(b.name));
  return { bytes, parts, height, unmapped, mapped: Object.keys(bones).length, joints: joints.size, clips: root.listAnimations().map((clip) => clip.getName()) };
}

function printSummary({ bytes, parts, height, unmapped, mapped, joints, clips }, out) {
  const count = (n) => n.toLocaleString('en-US');
  console.log('part                   triangles  shapes');
  for (const part of parts) console.log(`${part.name.padEnd(22)} ${count(part.triangles).padStart(9)}  ${String(part.shapes || '-').padStart(6)}`);
  console.log(`${'total'.padEnd(22)} ${count(parts.reduce((sum, part) => sum + part.triangles, 0)).padStart(9)}`);
  console.log(`size    ${(bytes.length / 1e6).toFixed(1)} MB`);
  console.log(`height  ${height.toFixed(2)} m with shoes, without hair`);
  console.log(`clips   ${clips.join(', ')}`);
  console.log(`bones   ${mapped} of ${joints} joints mapped, the rest are twists and ends. Not mapped: ${unmapped.join(', ') || 'none'}`);
  console.log(`written ${out}`);
}

// ---------- command line ----------
function readOptions(args) {
  const known = ['lab', 'recipe', 'out', 'hair', 'print-recipe'],
    options = { hair: 'fine' };
  for (let i = 0; i < args.length; i += 2) {
    const name = args[i].replace(/^--/, '');
    if (!args[i].startsWith('--') || !known.includes(name)) throw new Stop(`Unknown option ${args[i]}\n\n${HELP}`, 2);
    if (args[i + 1] === undefined) throw new Stop(`--${name} needs a value\n\n${HELP}`, 2);
    options[name] = args[i + 1];
  }
  if (!['light', 'fine'].includes(options.hair)) throw new Stop('--hair is light or fine', 2);
  return options;
}

const refuseToOverwrite = (file) => {
  if (fs.existsSync(file)) throw new Stop(`${file} exists already. Choose a new name: this script never overwrites a file.`, 2);
};

function readRecipe(file) {
  let recipe;
  try {
    recipe = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new Stop(`The recipe could not be read: ${error.message}`, 2);
  }
  if (!recipe?.coef) throw new Stop('The recipe has no coef: Human Lab would give everybody the shape of its default man. Start from --print-recipe woman or man.', 2);
  return { ...recipe, name: 'Person' };
}

async function main(args) {
  if (!args.length || args.includes('--help') || args.includes('-h')) return console.log(HELP);
  const options = readOptions(args);
  if (options['print-recipe']) {
    const recipe = RECIPES[options['print-recipe']];
    if (!recipe) throw new Stop('--print-recipe is woman or man', 2);
    const text = `${JSON.stringify(recipe, null, 2)}\n`;
    if (!options.out) return process.stdout.write(text);
    refuseToOverwrite(options.out);
    fs.writeFileSync(options.out, text);
    return console.log(`written ${options.out}`);
  }
  for (const name of ['lab', 'recipe', 'out']) if (!options[name]) throw new Stop(`--${name} is missing\n\n${HELP}`, 2);
  refuseToOverwrite(options.out);

  // everything that can fail early is tried before Chrome opens
  const recipe = readRecipe(options.recipe),
    site = path.join(path.resolve(options.lab), 'site');
  checkCommit(path.resolve(options.lab));
  patchedFiles(site);
  const tools = await browserTools(),
    tool = await pictureTool(),
    three = findThree();
  for (const name of ['@gltf-transform/core', '@gltf-transform/extensions', '@gltf-transform/functions', 'meshoptimizer']) await load(name);

  console.error(`three ${three.version}. Pictures: ${tool.name}. The export takes 15 to 30 seconds on a recent laptop.`);
  const raw = await exportFromHumanLab({ site, recipe, hair: options.hair, three, tools });
  console.error(`  packing ${(raw.length / 1e6).toFixed(1)} MB`);
  const result = await pack(raw, tool);
  fs.mkdirSync(path.dirname(path.resolve(options.out)), { recursive: true });
  fs.writeFileSync(options.out, result.bytes, { flag: 'wx' });
  printSummary(result, options.out);
}

main(process.argv.slice(2)).catch((error) => {
  console.error(error instanceof Stop ? error.message : error);
  process.exitCode = error.code === 2 ? 2 : 1;
});
