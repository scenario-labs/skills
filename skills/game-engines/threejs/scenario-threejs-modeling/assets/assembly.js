// assembly.js: named parts, joints with limits, an exploded view, picking and export. One table of parts drives all of them.
// Every part is modeled where it sits when the machine is assembled and at rest. A joint matrix is therefore a delta: identity at rest.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const { Matrix4, Vector3, Mesh, InstancedMesh, Group, Raycaster } = THREE, I = new Matrix4(), RAD = Math.PI / 180;
// The wear pattern is keyed on the place in the machine, or two straps cut from one geometry carry the same stain. Grain stays with its plank and is only shifted
function keyed(g, m, i = 0) {
  const a = g.attributes.gp, p = g.attributes.position; if (!a) return g; const e = m.elements, s = i * 0.37 + e[12] * 1.7 + e[13] * 2.3 + e[14] * 3.1;
  if (g.userData.grain) for (let k = 0; k < a.count; k++) a.setXYZ(k, a.getX(k) + s, a.getY(k) + s * 2, a.getZ(k) + s * 3); else a.copyArray(p.array); return g;
}
const ease = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
// How far along a move: [x, y, z] goes straight, [[x, y, z], [x, y, z]] goes along the first leg, then along the second. e from 0 to 1
function gone(m, e) { if (!Array.isArray(m[0])) return [m[0] * e, m[1] * e, m[2] * e]; const l = m.map((a) => Math.hypot(...a)), o = [0, 0, 0]; let d = e * l.reduce((a, b) => a + b, 0); m.forEach((a, i) => { const k = l[i] ? Math.min(1, d / l[i]) : 0; for (let c = 0; c < 3; c++) o[c] += a[c] * k; d = Math.max(0, d - l[i]); }); return o; }

export class Assembly {
  parts = []; joints = new Map(); rules = []; values = {}; open = 0; overlap = 0.35; // overlap: how much a stage starts before the one before it ends. 0 for a page with steps: open = k / stages then shows k stages finished
  // origin: a point on the axis. axis: turning axis or sliding direction. limits: [low, high] in degrees or meters. from: q => value, for a part driven by others
  joint(name, { type = 'turn', parent = null, origin = [0, 0, 0], axis = [0, 1, 0], limits = null, rest = 0, from = null } = {}) {
    if (parent && !this.joints.has(parent)) throw new Error(`joint ${name}: declare its parent ${parent} first`);
    this.joints.set(name, { name, type, parent, origin: new Vector3(...origin), axis: new Vector3(...axis).normalize(), limits, rest, from, matrix: new Matrix4(), local: new Matrix4() }); this.values[name] = rest; return this;
  }
  // at: one matrix, or a list (rivets, bolts): the list becomes one instanced draw. soft: cloth, hoses, chains. clear: glass, what is inside it is meant to be seen
  part(name, geometry, { kind = 'steel', at = I, joint = null, wear = 0, material = null, ...rest } = {}) {
    if (this.parts.some((p) => p.name === name)) throw new Error(`two parts are called ${name}`); if (joint && !this.joints.has(joint)) throw new Error(`part ${name}: no joint ${joint}`);
    if (!geometry.index) geometry.setIndex([...Array(geometry.attributes.position.count).keys()]); // merging refuses a mix of indexed and plain
    const list = Array.isArray(at) ? at : [at]; for (const m of list) if (m.determinant() < 0) throw new Error(`part ${name}: mirror the geometry with mirrored(), not with a negative scale`);
    geometry.computeBoundingBox(); const c = geometry.boundingBox.getCenter(new Vector3()); this.parts.push({ name, geometry, kind, at: list, joint, wear, material, centers: list.map((m) => c.clone().applyMatrix4(m)), ...rest }); return this;
  }
  // The exploded view is a table, first rule = first thing taken off. match: prefix or RegExp. move: [x, y, z], or a list of moves done one after the other ([[0, 0.2, 0], [0.4, 0, 0]]: lift first, then out), or center => one of these. turns: rotations around `axis`, for threads.
  // Rules add up: 'hatch/' leaves as a whole, then 'hatch/gear' leaves the hatch. stage may be shared by several rules.
  explode(stage, match, move, { turns = 0, axis = null } = {}) { this.rules.push({ stage, match, move, turns, axis }); this.stages = Math.max(this.stages || 0, stage + 1); return this; }

  // limits may be a function of the other joints: that is an interlock (a door that opens only when its bolts are back)
  limitsOf(j) { return typeof j.limits === 'function' ? j.limits(this.values) : j.limits; }
  setPose(q = {}) {
    for (const [k, v] of Object.entries(q)) { const j = this.joints.get(k); if (!j) throw new Error(`no joint ${k}`); if (j.from) throw new Error(`${k} is driven by other joints`); const l = this.limitsOf(j); this.values[k] = l ? Math.min(l[1], Math.max(l[0], v)) : v; }
    for (const j of this.joints.values()) { // local: this joint alone. matrix: with its parents
      if (j.from) { const v = j.from(this.values); const l = this.limitsOf(j); if (l && (v < l[0] - 1e-6 || v > l[1] + 1e-6)) throw new Error(`${j.name} driven to ${v.toFixed(4)}, outside ${l}`); this.values[j.name] = v; }
      const d = this.values[j.name] - j.rest; if (j.type === 'turn') j.matrix.makeTranslation(j.origin).multiply(new Matrix4().makeRotationAxis(j.axis, d * RAD)).multiply(new Matrix4().makeTranslation(-j.origin.x, -j.origin.y, -j.origin.z)); else j.matrix.makeTranslation(j.axis.x * d, j.axis.y * d, j.axis.z * d);
      j.local.copy(j.matrix); if (j.parent) j.matrix.premultiply(this.joints.get(j.parent).matrix);
    } return this;
  }
  // World matrix of copy i of a part, joints and explode included
  // A rule that takes everything on a joint takes its axis too: an exploded gear turns on itself, it does not circle its old shaft. A rule that takes some of its parts moves them inside the joint, which goes on carrying them.
  matrixOf(p, i = 0, out = new Matrix4(), overlap = this.overlap) {
    out.copy(p.at[i]); const J = this.joints;
    if (this.open > 0) {
      const n = this.stages || 1, w = 1 / (n - (n - 1) * overlap); const inside = new Vector3(), carried = new Map(); let spin = null;
      for (const r of p.rules) { const s = r.stage * w * (1 - overlap), e = ease((this.open - s) / w); if (!e) continue; const m = typeof r.move === 'function' ? r.move(p.centers[i], p, i) : r.move; const j = p.axes[i].get(r), v = j ? carried.get(j) || carried.set(j, new Vector3()).get(j) : inside; const q = gone(m, e); v.x += q[0]; v.y += q[1]; v.z += q[2]; if (r.turns) spin = [r, e, Array.isArray(m[0]) ? m[0] : m]; }
      if (spin) { const [r, e, m] = spin, a = new Vector3(...(r.axis || m)).normalize(), c = p.centers[i]; out.premultiply(new Matrix4().makeTranslation(-c.x, -c.y, -c.z)).premultiply(new Matrix4().makeRotationAxis(a, e * r.turns * 2 * Math.PI)).premultiply(new Matrix4().makeTranslation(c)); }
      out.premultiply(new Matrix4().makeTranslation(inside)); if (carried.size) { for (let j = p.joint; j; j = J.get(j).parent) { out.premultiply(J.get(j).local); if (carried.has(j)) out.premultiply(new Matrix4().makeTranslation(carried.get(j))); } return out; }
    } if (p.joint) out.premultiply(this.joints.get(p.joint).matrix); return out;
  }
  // material: one for all, or part => material. Two sets of meshes: `parts` for the exploded view and picking, `merged` (one mesh per joint and material) for everything else.
  // batch: true, for hundreds of parts that move and answer a click on WebGLRenderer: one BatchedMesh per material draws them all, shut and open, and there is no merged set. Copies and parts that share a geometry share its vertices. tint() colors a part.
  build(material, { shadows = true, batch = false } = {}) {
    const pick = (p) => p.material || (typeof material === 'function' ? material(p) : material), root = new Group(), parts = new Group(), merged = new Group(); root.add(merged, parts); parts.visible = false; parts.name = 'parts'; merged.name = 'merged';
    for (const p of this.parts) p.rules = this.rules.filter((r) => (r.match instanceof RegExp ? r.match.test(p.name) : p.name.startsWith(r.match)));
    // Which joint moves with which rule: the outermost one whose parts all leave together, or else its own when the part sits on the axis and only spins
    const chain = (p) => { const c = []; for (let j = p.joint; j; j = this.joints.get(j).parent) c.push(j); return c; }, whole = new Map(this.rules.map((r) => [r, new Set([...this.joints.keys()].filter((j) => this.parts.every((p) => p.rules.includes(r) || !chain(p).includes(j))))])), d = new Vector3();
    for (const p of this.parts) { const c = chain(p).reverse(), j = p.joint && this.joints.get(p.joint), size = p.geometry.boundingBox.getSize(new Vector3()).length() / 2; p.axes = p.centers.map((q) => { const spins = j && j.type === 'turn' && d.subVectors(q, j.origin).addScaledVector(j.axis, -d.dot(j.axis)).length() < size * 0.15; return new Map(p.rules.map((r) => [r, c.find((n) => whole.get(r).has(n)) || (spins ? p.joint : null)])); }); }
    const placedOnce = (p) => { let g = p.geometry; if (!g.attributes.gp) return g; g = new THREE.BufferGeometry(); g.userData = p.geometry.userData; g.setIndex(p.geometry.index); for (const [k, a] of Object.entries(p.geometry.attributes)) g.setAttribute(k, k === 'gp' ? a.clone() : a); const q = p.geometry.attributes.position.clone().applyMatrix4(p.at[0]); if (g.userData.grain) keyed(g, p.at[0]); else g.attributes.gp.copyArray(q.array); return g; };
    this.group = () => { // built on first use: a page that never explodes does not pay for it
      if (parts.children.length) return parts; if (batch) return batched(); for (const p of this.parts) { const g = placedOnce(p); // copies of one instanced part share the stain of the first, here only
      const m = p.at.length > 1 ? new InstancedMesh(g, pick(p), p.at.length) : new Mesh(g, pick(p)); m.name = p.name; m.userData.part = p; m.matrixAutoUpdate = false; if (p.at.length > 1) m.frustumCulled = false; m.castShadow = shadows && !p.noShadow; m.receiveShadow = shadows; p.mesh = m; parts.add(m); } return parts;
    };
    const batched = () => {
      const bins = new Map(), white = new THREE.Color(1, 1, 1); for (const p of this.parts) { const mat = pick(p), key = `${mat.uuid}|${p.noShadow ? 1 : 0}|${Object.keys(p.geometry.attributes).sort()}`; (bins.get(key) || bins.set(key, { mat, shadow: !p.noShadow, list: [] }).get(key)).list.push(p); }
      for (const { mat, shadow, list } of bins.values()) { const G = new Map(); for (const p of list) if (!G.has(p.geometry)) G.set(p.geometry, placedOnce(p)); const sum = (f) => [...G.keys()].reduce((s, g) => s + f(g), 0), b = new THREE.BatchedMesh(list.reduce((s, p) => s + p.at.length, 0), sum((g) => g.attributes.position.count), sum((g) => g.index.count), mat), id = new Map([...G].map(([g, q]) => [g, b.addGeometry(q)]));
        b.name = 'batch'; b.userData.parts = []; b.userData.names = []; b.sortObjects = b.perObjectFrustumCulled = b.frustumCulled = false; b.castShadow = shadows && shadow; b.receiveShadow = shadows; // the list of draws is then written once, not at each frame
        for (const p of list) { p.mesh = b; p.ids = p.at.map((_, copy) => { const k = b.addInstance(id.get(p.geometry)); b.userData.parts[k] = { part: p, copy }; b.userData.names[k] = p.at.length > 1 ? `${p.name} ${copy + 1}` : p.name; b.setColorAt(k, white); return k; }); } parts.add(b); } return parts; // colors from the start: the first setColorAt() changes the shader, and the first click would freeze
    }; this.batch = batch;
    const bins = new Map(); if (!batch) for (const p of this.parts) { const mat = pick(p), key = `${p.joint || ''}|${mat.uuid}|${p.noShadow ? 1 : 0}|${Object.keys(p.geometry.attributes).sort()}`, b = bins.get(key) || { joint: p.joint, mat, list: [], shadow: !p.noShadow }; p.at.forEach((m, i) => b.list.push(keyed(p.geometry.clone().applyMatrix4(m), m, i))); bins.set(key, b); }
    for (const b of bins.values()) { const m = new Mesh(mergeGeometries(b.list), b.mat); m.name = `merged ${b.joint || 'fixed'}`; m.userData.joint = b.joint; m.matrixAutoUpdate = false; m.castShadow = shadows && b.shadow; m.receiveShadow = shadows; merged.add(m); }
    this.root = root; this.merged = merged; this.setPose(); this.update(); return root;
  }
  update(open = this.open, { parts = open > 0 } = {}) {
    parts ||= this.batch; this.open = open; if (parts) this.group(); this.merged.visible = !parts; this.root.children[1].visible = parts;
    if (parts && this.batch) { const m = new Matrix4(); for (const p of this.parts) for (let i = 0; i < p.at.length; i++) p.mesh.setMatrixAt(p.ids[i], this.matrixOf(p, i, m)); for (const b of this.root.children[1].children) b.boundingSphere = b.boundingBox = null; }
    else if (parts) for (const p of this.parts) { if (p.at.length > 1) { const m = new Matrix4(); for (let i = 0; i < p.at.length; i++) p.mesh.setMatrixAt(i, this.matrixOf(p, i, m)); p.mesh.instanceMatrix.needsUpdate = true; p.mesh.boundingSphere = null; p.mesh.boundingBox = null; p.mesh.matrix.identity(); } else this.matrixOf(p, 0, p.mesh.matrix); p.mesh.matrixWorldNeedsUpdate = true; } // stale bounds pick the wrong part
    else for (const m of this.merged.children) { m.matrix.copy(m.userData.joint ? this.joints.get(m.userData.joint).matrix : I); m.matrixWorldNeedsUpdate = true; } return this;
  }
  // Behind the loading screen, once lights, shadows and environment are final: builds the separate parts and draws them once, shut. The picture is the same as the merged one, and the first opening does not freeze. draw: your real frame, effects included
  async prepare(renderer, scene, camera, draw = () => renderer.render(scene, camera)) {
    const t0 = performance.now(), was = this.open, culled = []; this.update(0, { parts: true }); this.group().traverse((o) => { if (o.isMesh && o.frustumCulled) { o.frustumCulled = false; culled.push(o); } }); // what is outside the picture must be sent too
    try { await renderer.compileAsync(scene, camera); if (renderer.updateFrame) renderer.updateFrame(); draw(); const gl = renderer.isWebGLRenderer ? renderer.getContext() : renderer.backend.gl; if (gl) gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); else await renderer.backend.device.queue.onSubmittedWorkDone(); } finally { culled.forEach((o) => { o.frustumCulled = true; }); this.update(was); }
    return Math.round(performance.now() - t0); // ms
  }
  // Names of the parts that leave the picture, as posed and opened now. Look at the last exploded view with it. margin: share of the picture kept free on each side
  outOfFrame(camera, margin = 0.03) {
    camera.updateMatrixWorld(); const out = new Set(), m = new Matrix4(), v = new Vector3(), k = 1 - 2 * margin; for (const p of this.parts) { const b = p.geometry.boundingBox; for (let i = 0; i < p.at.length; i++) { this.matrixOf(p, i, m).premultiply(this.root.matrixWorld); for (let c = 0; c < 8; c++) { v.set(c & 1 ? b.max.x : b.min.x, c & 2 ? b.max.y : b.min.y, c & 4 ? b.max.z : b.min.z).applyMatrix4(m).applyMatrix4(camera.matrixWorldInverse); const front = v.z < 0; v.applyMatrix4(camera.projectionMatrix); if (!front || Math.abs(v.x) > k || Math.abs(v.y) > k) { out.add(p.name); break; } } } } return [...out];
  }
  // { part, copy } under a ray. Works on the exploded or the closed machine: parts are tested, whatever is drawn.
  pick(raycaster) { const g = this.group(), was = g.visible; if (!was) this.update(this.open, { parts: true }); g.updateMatrixWorld(true); const h = raycaster.intersectObject(g, true)[0]; if (!was) this.update(this.open, { parts: false }); return h ? { ...(h.batchId === undefined ? { part: h.object.userData.part, copy: h.instanceId ?? 0 } : h.object.userData.parts[h.batchId]), point: h.point } : null; }
  // Color of a part, multiplied with its material: tint( 'lid/bolts', 0xffb060 ), or a THREE.Color above 1 to brighten. Without a color: as before. copy: one copy only. Needs build( ..., { batch: true } )
  tint(name, color = 0xffffff, copy = null) { if (!this.batch) throw new Error('tint() needs build( material, { batch: true } )'); const c = color.isColor ? color : new THREE.Color(color); for (const p of this.parts) if (p.name === name) p.ids.forEach((k, i) => { if (copy === null || copy === i) p.mesh.setColorAt(k, c); }); return this; }
  // Names that no touch can reach from this camera, at the current opening: rays aimed at `points` places of each copy, a little inside its corners
  untouched(camera, points = 12) {
    const ray = new Raycaster(), v = new Vector3(), c = new Vector3(), m = new Matrix4(), shown = this.group().visible; this.update(this.open, { parts: true }); camera.updateMatrixWorld(); this.root.updateMatrixWorld(true);
    const seen = (p) => p.at.some((_, i) => { this.matrixOf(p, i, m).premultiply(this.root.matrixWorld); const a = p.geometry.attributes.position, step = Math.max(1, Math.floor(a.count / points)); p.geometry.boundingBox.getCenter(c);
      for (let k = 0; k < a.count; k += step) { v.fromBufferAttribute(a, k).lerp(c, 0.05).applyMatrix4(m).project(camera); if (Math.abs(v.x) > 1 || Math.abs(v.y) > 1 || v.z > 1) continue; ray.setFromCamera(v, camera); if (this.pick(ray)?.part === p) return true; } return false; });
    const lost = this.parts.filter((p) => !seen(p)).map((p) => p.name); if (!shown) this.update(this.open, { parts: false }); return lost;
  }
  // Named nodes with a pivot per joint, for GLTFExporter: a joint node turns around its own origin in any other program
  exportRoot() {
    const root = new Group(), node = new Map(); root.name = 'assembly'; for (const j of this.joints.values()) { const g = new Group(), o = j.parent ? this.joints.get(j.parent).origin : new Vector3(); g.name = j.name; g.position.copy(j.origin).sub(o); g.userData = { type: j.type, axis: j.axis.toArray(), limits: j.limits }; (j.parent ? node.get(j.parent) : root).add(g); node.set(j.name, g); }
    for (const p of this.parts) p.at.forEach((m, i) => { const q = new Mesh(p.geometry, p.exportMaterial || new THREE.MeshStandardMaterial()), o = p.joint ? this.joints.get(p.joint).origin : new Vector3(); q.name = p.at.length > 1 ? `${p.name} ${i + 1}` : p.name; new Matrix4().makeTranslation(-o.x, -o.y, -o.z).multiply(m).decompose(q.position, q.quaternion, q.scale); (p.joint ? node.get(p.joint) : root).add(q); }); return root;
  }
  // What the checks read: one entry per physical part. matrix and axis: where it stands now in the world, with the pose, the opening and the place of the root. rest: where it was modeled. list( 0 ): as if the machine were shut
  list(open = this.open) {
    const was = this.open; this.open = open; this.root?.updateWorldMatrix(true, false);
    const out = this.parts.flatMap((p) => p.at.map((rest, i) => { const matrix = this.matrixOf(p, i), j = this.joints.get(p.joint); if (this.root) matrix.premultiply(this.root.matrixWorld); const D = j && matrix.clone().multiply(rest.clone().invert()); /* what moved the part moved its axis */ return { name: p.at.length > 1 ? `${p.name} ${i + 1}` : p.name, geometry: p.geometry, matrix, rest, joint: p.joint, axis: j ? { type: j.type, origin: j.origin.clone().applyMatrix4(D), axis: j.axis.clone().transformDirection(D) } : null, soft: p.soft, clear: p.clear || p.glass, side: 'front' }; }));
    this.open = was; return out;
  }
  // The whole motion as matrices, for the collision check: poses( 60, ( t, a ) => a.setPose( { hinge: t * 110 } ) ). The first pose must be the rest pose.
  poses(steps, drive) { const was = { ...this.values }, out = []; for (let s = 0; s <= steps; s++) { drive(s / steps, this); out.push({ t: s / steps, matrices: this.parts.flatMap((p) => p.at.map((m) => (p.joint ? this.joints.get(p.joint).matrix.clone().multiply(m) : m.clone()))) }); } Object.assign(this.values, was); this.setPose(); return out; }
  count() { return this.parts.reduce((s, p) => s + p.at.length, 0); }
}
