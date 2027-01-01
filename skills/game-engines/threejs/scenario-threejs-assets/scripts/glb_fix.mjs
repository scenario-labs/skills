#!/usr/bin/env node
// glb_fix.mjs: repairs a GLB. Names, hierarchy, clips and morph targets stay. The input is never touched, the output is always a new file.
import fs from 'node:fs';
import { EXIT, Usage, io, mainScene, mod, newFile, oldFile, options, run, sharp, uncompress, viewer } from './glb_lib.mjs';
import { alphaShare } from './glb_check.mjs';

const HELP = `node glb_fix.mjs IN.glb OUT.glb [repairs]
Need no eye (--safe runs these seven):
  --doubles        repeated triangles go. Of two back-to-back copies one stays, with a doubleSided material
  --alpha          BLEND without transparency becomes OPAQUE, BLEND on a cut-out becomes MASK
  --glow           an emissive map that is the color map again goes
  --metal          metal 1, rough 1 with no map becomes metal 0, rough 0.8
  --unused         vertex data nothing reads goes
  --flat           a texture of one single value becomes a number
  --normals        missing normals are computed, smooth
Need a decision, then a look:
  --height 1.8     real height in meters       --yaw 90   degrees around Y, so that the front faces +Z
  --pivot below    or center, or X,Y,Z from 0 to 1 in the box: 0.5,1,0.5 for a lamp that hangs, 0,0,0.5 for a door
  --name horse     name of the parent node that carries size, turn and pivot (default: intake)
  --hidden         triangles that no outside view shows go. Never on a thing that opens, a cutaway, a room. Needs Chrome
  --crumbs         loose pieces under 1% of the model go. Debris only: on a machine they are its bolts and rivets
  --single-sided   doubleSided off
  --glass          real transmission becomes a plain transparent material
  --lights         lights stored in the file go: they light the whole page and make its materials compile again
  --resize 2048    no texture larger than this, sides rounded to a multiple of 4. Per role: color:2048,normal:1024,orm:1024,emissive:512
  --part-pivot "Wheel:0.5,0.5,0.5;Door:0,0,0.5"   a named part turns around that place of its own box (0 to 1). Try it with glb_look.mjs --turn
  --hinges         a named mesh keeps its pivot through meshopt and quantize: its mesh moves to an unnamed child. Last step
Exit code: 0 written, 3 wrong use.`;

const triangleParts = (root) => root.listMeshes().flatMap((m) => m.listPrimitives()).filter((p) => p.getMode() === 4 && p.getAttribute('POSITION'));
const corners = (p) => { const ix = p.getIndices(), n = ix ? ix.getCount() : p.getAttribute('POSITION').getCount(); return { n: n - (n % 3), at: ix ? (i) => ix.getScalar(i) : (i) => i }; };
const setCorners = (doc, F, p, list) => { const big = p.getAttribute('POSITION').getCount() > 65535; p.setIndices(doc.createAccessor().setType('SCALAR').setArray(big ? new Uint32Array(list) : new Uint16Array(list)).setBuffer(doc.getRoot().listBuffers()[0])); F.compactPrimitive(p); };
// A mesh without a primitive is not valid glTF: the named node stays, its mesh goes.
const dropPart = (root, p) => { for (const m of root.listMeshes()) if (m.listPrimitives().includes(p)) { m.removePrimitive(p); if (!m.listPrimitives().length) m.dispose(); } };
// also: [accessor, step] pairs on which two vertices must agree as well.
function samePlace(p, tol, also = []) { const pos = p.getAttribute('POSITION'), ids = new Map(), out = new Int32Array(pos.getCount()), e = []; for (let i = 0; i < out.length; i++) { pos.getElement(i, e); let k = `${Math.round(e[0] / tol)},${Math.round(e[1] / tol)},${Math.round(e[2] / tol)}`; for (const [A, step] of also) k += `|${A.getElement(i, []).map((v) => Math.round(v / step))}`; let id = ids.get(k); if (id === undefined) ids.set(k, (id = ids.size)); out[i] = id; } return out; }
const spread = (p) => { const pos = p.getAttribute('POSITION'), a = pos.getMin([]), b = pos.getMax([]); return Math.hypot(...b.map((v, i) => v - a[i])) || 1e-9; };

// Bones and morph targets: two triangles that lie on each other at rest can part when the model moves.
const bends = (p, tol) => [...p.listSemantics().filter((s) => /^(JOINTS|WEIGHTS)_/.test(s)).map((s) => [p.getAttribute(s), s[0] === 'J' ? 1 : 1e-3]), ...p.listTargets().map((t) => [t.getAttribute('POSITION'), tol]).filter(([A]) => A)];

function doubles(doc, F) {
  let same = 0, back = 0;
  for (const p of triangleParts(doc.getRoot())) {
    const { n, at } = corners(p), tol = spread(p) * 1e-5, id = samePlace(p, tol, bends(p, tol)), seen = new Map(), keep = []; let two = false;
    for (let i = 0; i < n; i += 3) {
      const t = [at(i), at(i + 1), at(i + 2)], [a, b, c] = t.map((v) => id[v]); if (a === b || b === c || a === c) continue;
      const key = [a, b, c].sort((x, y) => x - y).join(), turn = (a < b) + (b < c) + (c < a) === 2 ? 1 : -1, first = seen.get(key);
      if (first === undefined) { seen.set(key, turn); keep.push(...t); } else if (first === turn) same++; else { back++; two = true; }
    }
    if (keep.length < n) { setCorners(doc, F, p, keep); if (two) p.getMaterial()?.setDoubleSided(true); }
  }
  return `doubled triangles removed: ${same} repeated, ${back} back to back`;
}

function crumbs(doc, F, b) {
  const root = doc.getRoot(), parts = triangleParts(root), size = Math.hypot(...b.max.map((v, i) => v - b.min[i])), scaleOf = new Map(); let gone = 0, pieces = 0; const all = parts.reduce((s, p) => s + corners(p).n / 3, 0);
  mainScene(doc).traverse((n) => { if (n.getMesh()) for (const p of n.getMesh().listPrimitives()) scaleOf.set(p, Math.max(...n.getWorldScale().map(Math.abs))); });
  for (const p of parts) {
    const { n, at } = corners(p), id = samePlace(p, spread(p) * 1e-5), up = Int32Array.from(id.keys()), find = (i) => { while (up[i] !== i) { up[i] = up[up[i]]; i = up[i]; } return i; }, pos = p.getAttribute('POSITION'), shells = new Map(), e = [], keep = [];
    for (let i = 0; i < n; i += 3) { const [a, c, d] = [id[at(i)], id[at(i + 1)], id[at(i + 2)]]; up[find(a)] = find(c); up[find(c)] = find(d); }
    for (let i = 0; i < n; i++) { const k = find(id[at(i)]); let s = shells.get(k); if (!s) shells.set(k, (s = { n: 0, lo: [Infinity, Infinity, Infinity], hi: [-Infinity, -Infinity, -Infinity] })); s.n += 1 / 3; pos.getElement(at(i), e); for (let c = 0; c < 3; c++) { s.lo[c] = Math.min(s.lo[c], e[c]); s.hi[c] = Math.max(s.hi[c], e[c]); } }
    for (const s of shells.values()) { s.crumb = s.n < all * 0.002 && Math.hypot(...s.hi.map((v, c) => v - s.lo[c])) * (scaleOf.get(p) || 1) < size * 0.01; if (s.crumb) pieces++; }
    for (let i = 0; i < n; i += 3) if (shells.get(find(id[at(i)])).crumb) gone++; else keep.push(at(i), at(i + 1), at(i + 2));
    if (!keep.length) dropPart(root, p); else if (keep.length < n) setCorners(doc, F, p, keep);
  }
  return `loose pieces removed: ${pieces} (${gone} triangles)`;
}

// A triangle that never wins a pixel in 400 views goes, unless it is smaller than three pixels and touches a surface that is seen.
async function hidden(doc, F, b, views = 400, size = 2048) {
  const root = doc.getRoot(), diag = Math.hypot(...b.max.map((v, i) => v - b.min[i])), tol = diag * 1e-5, P = [], clear = [], own = [], key = [], ids = new Map(), e = [];
  mainScene(doc).traverse((n) => {
    if (!n.getMesh() || n.getSkin()) return; const w = n.getWorldMatrix();
    for (const p of n.getMesh().listPrimitives()) {
      if (p.getMode() !== 4) continue; const { n: count, at } = corners(p), pos = p.getAttribute('POSITION'), m = p.getMaterial(), glass = !!m && (m.getAlphaMode() !== 'OPAQUE' || !!m.getExtension('KHR_materials_transmission'));
      for (let i = 0; i < count; i += 3) { for (let k = 0; k < 3; k++) { pos.getElement(at(i + k), e); const v = [0, 1, 2].map((r) => w[r] * e[0] + w[4 + r] * e[1] + w[8 + r] * e[2] + w[12 + r]); P.push(...v); const s = v.map((x) => Math.round(x / tol)).join(); let id = ids.get(s); if (id === undefined) ids.set(s, (id = ids.size)); key.push(id); } clear.push(glass ? 1 : 0); own.push([p, i]); }
    }
  });
  const v = await viewer(); let out; try { out = Buffer.from(await v.call('seen', Buffer.from(new Float32Array(P).buffer).toString('base64'), Buffer.from(new Uint8Array(clear)).toString('base64'), views, size), 'base64'); } finally { await v.close(); }
  if (v.errors.length) throw new Error(`the browser reported an error, so nothing was removed: ${v.errors[0]}`);
  const seen = new Uint8Array(ids.size); own.forEach((_, t) => { if (out[t]) for (let k = 0; k < 3; k++) seen[key[t * 3 + k]] = 1; });
  // one mesh used by several nodes: a triangle goes only when it is hidden in every copy
  const uses = new Map(), dead = new Map(), count = (M, p, i) => { let k = M.get(p); if (!k) M.set(p, (k = new Map())); k.set(i, (k.get(i) || 0) + 1); };
  own.forEach(([p, i], t) => { count(uses, p, i); if (out[t]) return; const side = Math.max(...[0, 1, 2].map((k) => Math.hypot(...[0, 1, 2].map((x) => P[t * 9 + k * 3 + x] - P[t * 9 + ((k + 1) % 3) * 3 + x])))), tiny = side < (diag * 3) / size; if (!(tiny && [0, 1, 2].some((k) => seen[key[t * 3 + k]]))) count(dead, p, i); });
  let gone = 0; for (const [p, d] of dead) { const { n, at } = corners(p), keep = []; for (let i = 0; i < n; i += 3) if (d.get(i) === uses.get(p).get(i)) gone++; else keep.push(at(i), at(i + 1), at(i + 2)); if (!keep.length) dropPart(root, p); else if (keep.length < n) setCorners(doc, F, p, keep); }
  return `hidden triangles removed: ${gone} of ${own.length} (${views} views of ${size} pixels)`;
}

function materialRepairs(root, on, log) {
  for (const m of root.listMaterials()) {
    const name = `material ${m.getName() || `number ${root.listMaterials().indexOf(m)}`}`, x = m.getExtension('KHR_materials_transmission');
    if (on('glow') && m.getEmissiveTexture() && m.getEmissiveTexture() === m.getBaseColorTexture()) { m.setEmissiveTexture(null).setEmissiveFactor([0, 0, 0]); log.push(`${name}: emissive copy of the color map removed`); }
    if (on('metal') && !m.getMetallicRoughnessTexture() && m.getMetallicFactor() === 1 && m.getRoughnessFactor() === 1 && !m.listExtensions().length) { m.setMetallicFactor(0).setRoughnessFactor(0.8); log.push(`${name}: metal 0, rough 0.8 instead of the empty default`); }
    if (on('single-sided') && m.getDoubleSided()) { m.setDoubleSided(false); log.push(`${name}: one side only, look for holes`); }
    if (on('glass') && x) { const f = x.getTransmissionFactor(), c = m.getBaseColorFactor(); m.setExtension('KHR_materials_transmission', null).setExtension('KHR_materials_volume', null); if (f > 0) m.setAlphaMode('BLEND').setBaseColorFactor([c[0], c[1], c[2], Math.max(0.15, 1 - f * 0.75)]); log.push(`${name}: transmission replaced by transparency`); }
  }
}
async function alpha(root, S, log) {
  for (const m of root.listMaterials()) {
    if (m.getAlphaMode() === 'OPAQUE' || m.getBaseColorFactor()[3] < 0.99) continue; const t = m.getBaseColorTexture(); if (t && /ktx2/.test(t.getMimeType())) continue;
    const { clear, half } = t ? await alphaShare(S, t.getImage()) : { clear: 0, half: 0 }, to = clear + half === 0 ? 'OPAQUE' : m.getAlphaMode() === 'BLEND' && half < 0.02 ? 'MASK' : null; if (!to) continue;
    log.push(`${m.getName()}: ${m.getAlphaMode()} becomes ${to}`); m.setAlphaMode(to); if (to === 'MASK') m.setAlphaCutoff(0.5);
  }
}
const ROLES = { color: 'BaseColor', normal: 'Normal', orm: 'MetallicRoughness', ao: 'Occlusion', emissive: 'Emissive' };
async function resize(root, S, text, log) {
  const plain = /^\d+$/.test(text) ? Number(text) : null, sides = new Map(); if (!plain) for (const part of text.split(',')) { const [role, side] = part.split(':'); if (!ROLES[role] || !(Number(side) > 0)) throw new Usage(`--resize: ${part} is not role:side. Roles: ${Object.keys(ROLES).join(', ')}`); for (const m of root.listMaterials()) { const t = m[`get${ROLES[role]}Texture`](); if (t) sides.set(t, Math.max(sides.get(t) || 0, Number(side))); } }
  for (const t of root.listTextures()) {
    const side = plain || sides.get(t); if (!side) continue;
    const [w, h] = t.getSize() || [0, 0], type = t.getMimeType().replace('image/', ''); if (!w) continue; if (/ktx2/.test(type)) { if (Math.max(w, h) > side) log.push(`NOT resized, already KTX2: ${t.getName() || w + 'x' + h}. Start from the PNG, JPEG or WebP source`); continue; } const k = Math.min(1, side / Math.max(w, h)), W = Math.max(4, Math.round((w * k) / 4) * 4), H = Math.max(4, Math.round((h * k) / 4) * 4); if (W === w && H === h) continue;
    const s = S(t.getImage()).resize(W, H, { fit: 'fill', kernel: 'lanczos3' }), out = type === 'jpeg' ? s.jpeg({ quality: 95, chromaSubsampling: '4:4:4' }) : type === 'webp' ? s.webp({ lossless: true }) : type === 'avif' ? s.avif({ lossless: true }) : s.png(); t.setImage(new Uint8Array(await out.toBuffer())); log.push(`${t.getName() || 'texture'}: ${w}x${h} becomes ${W}x${H}`);
  }
}

// One parent node carries scale, turn and pivot, so clips and names stay as they were.
function place(doc, F, { height, yaw = 0, pivot, name = 'intake' }) {
  const scene = mainScene(doc), b = F.getBounds(scene), size = b.max.map((v, i) => v - b.min[i]), s = height ? height / size[1] : 1, a = (yaw * Math.PI) / 180, at = !pivot ? null : pivot === 'below' ? [0.5, 0, 0.5] : pivot === 'center' ? [0.5, 0.5, 0.5] : pivot.split(',').map(Number);
  if (at && (at.length !== 3 || !at.every(Number.isFinite))) throw new Usage('--pivot is below, center or three numbers from 0 to 1');
  const t = at ? at.map((v, i) => -(b.min[i] + v * size[i]) * s) : [0, 0, 0], g = doc.createNode(name).setScale([s, s, s]).setRotation([0, Math.sin(a / 2), 0, Math.cos(a / 2)]).setTranslation([t[0] * Math.cos(a) + t[2] * Math.sin(a), t[1], -t[0] * Math.sin(a) + t[2] * Math.cos(a)]);
  for (const n of scene.listChildren()) { scene.removeChild(n); g.addChild(n); } scene.addChild(g); return `parent node "${name}": scale ${s.toFixed(4)}, turned ${yaw} degrees, pivot ${pivot || 'kept'}`;
}

// What belongs to the mesh goes with it to its new node: morph weights, the clips that drive them, instances.
const channelsOf = (doc, n) => doc.getRoot().listAnimations().flatMap((a) => a.listChannels()).filter((c) => c.getTargetNode() === n);
function carry(doc, n, child) {
  const X = 'EXT_mesh_gpu_instancing'; child.setMesh(n.getMesh()).setWeights(n.getWeights()).setExtension(X, n.getExtension(X)); n.setMesh(null).setWeights([]).setExtension(X, null);
  for (const c of channelsOf(doc, n)) if (c.getTargetPath() === 'weights') c.setTargetNode(child); return child;
}

// Moves the origin of a node, not what it shows: its geometry and its children go back by the same step.
function partPivot(doc, F, text) {
  const done = []; for (const item of text.split(';')) {
    const cut = item.lastIndexOf(':'), name = item.slice(0, cut), at = item.slice(cut + 1).split(',').map(Number), n = doc.getRoot().listNodes().find((x) => x.getName() === name); if (!n || at.length !== 3 || at.some((v) => !Number.isFinite(v))) throw new Usage(`--part-pivot: "${item}". Use "Name:X,Y,Z", with a name of the file`);
    if (n.getSkin() || doc.getRoot().listSkins().some((s) => s.listJoints().includes(n))) throw new Usage(`--part-pivot: "${name}" is a skinned mesh or a bone, change its pivot where it was made`);
    if (channelsOf(doc, n).some((k) => k.getTargetPath() !== 'weights')) throw new Usage(`--part-pivot: a clip moves "${name}", change its pivot where the clip was made`);
    const [t, r, k] = [n.getTranslation(), n.getRotation(), n.getScale()], up = n.getParentNode(); if (up) up.removeChild(n); n.setTranslation([0, 0, 0]).setRotation([0, 0, 0, 1]).setScale([1, 1, 1]); const b = F.getBounds(n); if (up) up.addChild(n);
    const c = b.min.map((v, i) => v + (b.max[i] - v) * at[i]), [x, y, z, w] = r, v = c.map((q, i) => q * k[i]), u = [y * v[2] - z * v[1] + w * v[0], z * v[0] - x * v[2] + w * v[1], x * v[1] - y * v[0] + w * v[2]], turned = [v[0] + 2 * (y * u[2] - z * u[1]), v[1] + 2 * (z * u[0] - x * u[2]), v[2] + 2 * (x * u[1] - y * u[0])];
    // A clip writes over the translation of its node: such a child goes under a node that holds the step back.
    const held = doc.createNode().setTranslation(c.map((q) => -q)); for (const child of n.listChildren()) if (channelsOf(doc, child).some((k) => k.getTargetPath() === 'translation')) held.addChild(child); else child.setTranslation(child.getTranslation().map((q, i) => q - c[i]));
    if (n.getMesh()) carry(doc, n, held); if (held.getMesh() || held.listChildren().length) n.addChild(held); else held.dispose();
    n.setTranslation(t.map((q, i) => q + turned[i])).setRotation(r).setScale(k); done.push(name);
  }
  return `pivot moved inside: ${done.join(', ')}`;
}
function hinges(doc) {
  let n = 0; for (const x of doc.getRoot().listNodes()) if (x.getMesh() && x.getName() && !x.getSkin()) { x.addChild(carry(doc, x, doc.createNode(''))); n++; }
  return `${n} named parts keep their pivot through meshopt`;
}

run(import.meta, async (argv) => {
  const SAFE = ['doubles', 'alpha', 'glow', 'metal', 'unused', 'flat', 'normals'], spec = Object.fromEntries([...SAFE, 'safe', 'hidden', 'crumbs', 'single-sided', 'glass', 'lights', 'hinges'].map((k) => [k, Boolean])), o = options(argv, { ...spec, height: Number, yaw: Number, pivot: String, name: String, resize: String, 'part-pivot': String }, HELP);
  const src = oldFile(o._[0]), dst = newFile(o._[1]), on = (k) => o[k] || (o.safe && SAFE.includes(k)), IO = await io(), F = await mod('@gltf-transform/functions'), S = await sharp(), doc = await IO.read(src), root = doc.getRoot(), log = [], b = F.getBounds(mainScene(doc));
  for (const e of uncompress(doc)) log.push(`${e} removed: compress again at the end`);
  if (on('doubles')) log.push(doubles(doc, F)); if (on('crumbs')) log.push(crumbs(doc, F, b)); if (on('hidden')) log.push(await hidden(doc, F, b));
  if (on('normals')) { const without = triangleParts(root).filter((p) => !p.getAttribute('NORMAL')); if (without.length) { await doc.transform(F.weld()); await doc.transform(F.normals({ overwrite: false })); log.push(`normals computed for ${without.length} primitive(s)`); } }
  if (o.lights) { const lit = root.listNodes().filter((n) => n.getExtension('KHR_lights_punctual')); root.listExtensionsUsed().find((e) => e.extensionName === 'KHR_lights_punctual')?.dispose(); log.push(`lights removed: ${lit.length}`); }
  materialRepairs(root, on, log); if (on('alpha')) await alpha(root, S, log);
  if (on('flat') || on('unused')) await doc.transform(F.prune({ keepAttributes: !on('unused'), keepSolidTextures: !on('flat'), keepLeaves: true, keepExtras: true }));
  if (o.resize) await resize(root, S, o.resize, log); if (o.height || o.yaw || o.pivot || o.name) log.push(place(doc, F, o)); if (o['part-pivot']) log.push(partPivot(doc, F, o['part-pivot'])); if (o.hinges) log.push(hinges(doc));
  await doc.transform(F.prune({ propertyTypes: ['Accessor'], keepAttributes: true, keepLeaves: true, keepExtras: true })); // buffers of what was removed
  await IO.write(dst, doc); console.log([...log, `written: ${dst}, ${(fs.statSync(dst).size / 1e6).toFixed(2)} MB`].map((l) => `  ${l}`).join('\n')); return EXIT.ok;
});
