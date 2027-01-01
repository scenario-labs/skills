#!/usr/bin/env node
// glb_check.mjs: reads a GLB or glTF and names what is wrong with it for a three.js r188 page. It changes nothing.
import fs from 'node:fs';
import path from 'node:path';
import { EXIT, Usage, io, mainScene, mod, newFile, oldFile, options, run, sharp } from './glb_lib.mjs';

const HELP = `node glb_check.mjs MODEL.glb [MORE.glb ...] [--use single|many|banner] [--height METERS] [--json report.json] [--quiet]
node glb_check.mjs AFTER.glb --against BEFORE.glb    names lost and pivots moved between two versions
node glb_check.mjs --defects                         the list of what it looks for
  --use      single: one product, up to 3 MB, 150,000 triangles, 20 draws, 2048 maps. many: one of several, 1 MB, 40,000, 5 draws, 1024.
             banner: 500 kB, 30,000, 5 draws, 512. Files and triangles: Khronos 3D Commerce, 2020. Draws are working values.
  --height   the real height. A file cannot say how tall the thing is.
Exit code: 0 PASS, 1 FIX, 2 REJECT (unreadable or broken), 3 wrong use or missing package.`;

export const USES = { single: { mb: 3, tris: 150000, draws: 20, side: 2048 }, many: { mb: 1, tris: 40000, draws: 5, side: 1024 }, banner: { mb: 0.5, tris: 30000, draws: 5, side: 512 } };

export const DEFECTS = {
  unreadable: 'not a GLB, cut download, broken JSON', extension: 'a required extension GLTFLoader does not read by itself', 'no-scene': 'no scene', empty: 'no triangles', nan: 'positions that are not numbers', image: 'a texture that cannot be decoded',
  scale: 'wrong size, or centimeters read as meters', 'unit-box': 'normalized to 1 or 2 m by a generator', pivot: 'origin at the center or off to the side', 'part-pivot': 'named parts that turn around a point outside themselves', front: 'does not face +Z', mirrored: 'negative scale', 'uneven-scale': 'different scale per axis',
  doubled: 'the same triangle twice', layers: 'two skins almost on top of each other', winding: 'neighbor faces that point opposite ways', 'inside-out': 'closed shell turned inside out', hidden: 'triangles no outside view can show', crumbs: 'tiny loose pieces', floating: 'parts that touch nothing', shells: 'one mesh made of hundreds of pieces', 'non-manifold': 'edges shared by three faces or more', degenerate: 'triangles without area', mode: 'lines, points or strips',
  unwelded: 'every triangle has its own corners', normals: 'no normals', uv: 'textured but no UV', 'uv-seams': 'texture cut in too many islands to simplify', triangles: 'over the budget', density: 'triangles smaller than two to four pixels', draws: 'too many draw calls', unused: 'vertex data nothing reads', influences: 'more than four bones per vertex, or weights that do not sum to 1',
  'texture-size': 'larger than the use needs', 'not-multiple-4': 'side that block compression refuses', 'flat-texture': 'one value over the whole map', 'normal-map': 'the picture in the normal slot is not a normal map', 'same-texture': 'the same picture stored twice', texels: 'far too sharp or too blurry for its size',
  alpha: 'BLEND without transparency, or on a cut-out', 'double-sided': 'doubleSided on a closed mesh', 'emissive-copy': 'glows with its own color map', 'metal-default': 'metal 1 and rough 1 with no map', transmission: 'real glass: scene drawn twice, materials compiled twice', variants: 'several looks in one file, of which GLTFLoader shows the first',
  'file-size': 'over the budget', names: 'nodes without a name', lights: 'lights left in the file by the exporter', 'dead-clip': 'a clip that moves nothing', lost: 'a named node that disappeared', moved: 'a named node whose pivot or scale changed',
};

// What GLTFLoader r188 reads without a plugin.
const KNOWN = /^(KHR_(binary_glTF|draco_mesh_compression|lights_punctual|materials_(anisotropy|clearcoat|diffuse_roughness|dispersion|emissive_strength|ior|iridescence|sheen|specular|transmission|unlit|volume)|mesh_quantization|meshopt_compression|texture_basisu|texture_transform)|EXT_(materials_bump|mesh_gpu_instancing|meshopt_compression|texture_webp|texture_avif))$/;

const round = (v, n = 3) => (Number.isFinite(v) ? +v.toFixed(n) : v), percent = (v) => `${(100 * v).toFixed(v < 0.1 ? 1 : 0)}%`, MB = (b) => round(b / 1e6, 2), MiB = (b) => round(b / 1048576, 1);
const apply = (m, [x, y, z]) => [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]];
const multiply = (a, b) => { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const determinant = (w) => w[0] * (w[5] * w[10] - w[6] * w[9]) - w[4] * (w[1] * w[10] - w[2] * w[9]) + w[8] * (w[1] * w[6] - w[2] * w[5]);
const seeThrough = (m) => !!m && (m.getAlphaMode() !== 'OPAQUE' || !!m.getExtension('KHR_materials_transmission'));
const isTriangles = (p) => p.getMode() === 4 && !!p.getAttribute('POSITION');

function readHeader(file, add) {
  const raw = fs.readFileSync(file), glb = /\.glb$/i.test(file); let json;
  if (glb) {
    if (raw.length < 20 || raw.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB (the first four bytes are wrong)');
    if (raw.readUInt32LE(8) > raw.length) throw new Error(`cut short: the header says ${raw.readUInt32LE(8)} bytes, the file has ${raw.length}`);
    json = JSON.parse(raw.subarray(20, 20 + raw.readUInt32LE(12)).toString('utf8'));
  } else json = JSON.parse(raw.toString('utf8'));
  const odd = (json.extensionsRequired || []).filter((e) => !KNOWN.test(e)); if (odd.length) add('REJECT', 'extension', `GLTFLoader r188 does not read ${odd.join(', ')} by itself`, 'convert the file, or register the plugin');
  const files = new Set([...(json.buffers || []), ...(json.images || [])].map((x) => x.uri).filter((u) => u && !/^data:/i.test(u))); // a .gltf keeps its data beside it
  return { json, bytes: [...files].reduce((s, u) => s + fs.statSync(path.join(path.dirname(file), decodeURIComponent(u))).size, raw.length) };
}

// One list of triangles in world space. Skinned meshes stand in their bind pose.
function gather(nodes, F, add) {
  const G = { V: [], P: [], owner: [], prims: [], centers: [], unused: new Map(), nan: 0, noNormal: 0, noUV: 0, heavy: 0, badWeights: 0 }, mirrored = [], uneven = []; let draws = 0, triangles = 0, vertices = 0, morphs = 0;
  const waste = (k, b) => G.unused.set(k, (G.unused.get(k) || 0) + b);
  for (const n of nodes) {
    const mesh = n.getMesh(); if (!mesh) continue;
    const w = n.getWorldMatrix(), s = n.getWorldScale().map(Math.abs), skin = n.getSkin(), flip = determinant(w) < 0 && !skin, name = n.getName() || mesh.getName(), first = G.P.length / 3;
    const bones = skin && skin.listJoints().map((j, i) => multiply(j.getWorldMatrix(), skin.getInverseBindMatrices()?.getElement(i, []) || [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]));
    if (determinant(w) < 0) mirrored.push(name); if (Math.max(...s) / Math.min(...s) > 1.02) uneven.push(name);
    for (const p of mesh.listPrimitives()) {
      draws++; if (!isTriangles(p)) { add('NOTE', 'mode', `"${name}" has a primitive of mode ${p.getMode()}, not triangles`); continue; }
      const pos = p.getAttribute('POSITION'), index = p.getIndices(), count = index ? index.getCount() : pos.getCount(), base = G.V.length / 3, joints = p.getAttribute('JOINTS_0'), weights = p.getAttribute('WEIGHTS_0'), mat = p.getMaterial(), q = [], jj = [], ww = [];
      for (let i = 0; i < pos.getCount(); i++) {
        pos.getElement(i, q); let v;
        if (bones && joints && weights) { joints.getElement(i, jj); weights.getElement(i, ww); v = [0, 0, 0]; let sum = 0; for (let k = 0; k < 4; k++) if (ww[k] > 0) { sum += ww[k]; const t = apply(bones[jj[k]], q); for (let c = 0; c < 3; c++) v[c] += t[c] * ww[k]; } if (Math.abs(sum - 1) > 0.02) G.badWeights++; } else v = apply(w, q);
        if (!v.every(Number.isFinite)) { G.nan++; v = [0, 0, 0]; } G.V.push(...v);
      }
      for (let i = 0; i + 2 < count; i += 3) { const t = [0, 1, 2].map((k) => base + (index ? index.getScalar(i + k) : i + k)); if (flip) t.reverse(); G.P.push(...t); G.owner.push(G.prims.length); }
      triangles += Math.floor(count / 3); vertices += pos.getCount(); morphs = Math.max(morphs, p.listTargets().length); if (!p.getAttribute('NORMAL')) G.noNormal++; if (skin && p.getAttribute('JOINTS_1')) G.heavy++;
      const sets = new Set(), extended = !!mat && mat.listExtensions().length > 0; if (mat) for (const slot of ['BaseColor', 'Normal', 'MetallicRoughness', 'Occlusion', 'Emissive']) if (mat[`get${slot}Texture`]()) sets.add(mat[`get${slot}TextureInfo`]().getTexCoord());
      const uv = sets.size ? p.getAttribute(`TEXCOORD_${[...sets][0]}`) : null; if ([...sets].some((k) => !p.getAttribute(`TEXCOORD_${k}`))) G.noUV++;
      for (const sem of p.listSemantics()) {
        const A = p.getAttribute(sem), bytes = A.getByteLength(), t = /^TEXCOORD_(\d)$/.exec(sem);
        if (t && !sets.has(+t[1]) && !extended) waste(sem, bytes); if (sem === 'TANGENT' && !(mat && (mat.getNormalTexture() || extended))) waste(sem, bytes); if (/^(JOINTS|WEIGHTS)_/.test(sem) && !skin) waste(sem, bytes);
        if (/^COLOR_/.test(sem)) { const e = []; let white = true; for (let i = 0; i < A.getCount() && white; i += Math.max(1, A.getCount() >> 9)) { A.getElement(i, e); white = e.every((x) => x >= 0.996); } if (white) waste(`${sem} (all white)`, bytes); }
      }
      const tile = mat?.getBaseColorTextureInfo()?.getExtension('KHR_texture_transform')?.getScale(); G.prims.push({ mat, uv, base, tile: tile ? Math.abs(tile[0] * tile[1]) : 1 });
    }
    if (G.P.length / 3 > first) { const c = [0, 0, 0]; for (let i = first * 3; i < G.P.length; i += 3) for (let k = 0; k < 3; k++) c[k] += G.V[G.P[i] * 3 + k]; G.centers.push([name, c.map((v) => v / (G.P.length / 3 - first))]); }
  }
  if (mirrored.length) add('NOTE', 'mirrored', `${mirrored.length} node(s) with a negative scale (${mirrored.slice(0, 3).join(', ')})`, 'three.js draws it well; instancing and physics do not. Apply it in Blender');
  if (uneven.length) add('NOTE', 'uneven-scale', `${uneven.length} node(s) scaled unevenly (${uneven.slice(0, 3).join(', ')})`, 'apply the scale before parenting or physics');
  if (G.nan) add('REJECT', 'nan', `${G.nan} vertices are not finite numbers`, 'export again');
  if (G.noNormal) add('NOTE', 'normals', `${G.noNormal} primitive(s) without normals: three.js shades them flat`, 'glb_fix.mjs --normals');
  if (G.noUV) add('FIX', 'uv', `${G.noUV} textured primitive(s) without the UV set they need`, 'unwrap and bake: glb_bake.py');
  if (G.heavy) add('FIX', 'influences', `${G.heavy} skinned primitive(s) use more than four bones per vertex: GLTFLoader reads four`, 'limit to four influences and normalize in Blender');
  if (G.badWeights) add('FIX', 'influences', `${G.badWeights} vertices whose four weights do not sum to 1: they shrink toward the origin`, 'normalize the weights');
  Object.assign(F, { drawCalls: draws, triangles, vertices, vertsPerTri: round(vertices / Math.max(1, triangles), 2), morphTargets: morphs }); return G;
}

function partPivots(nodes, add) {
  const parts = nodes.filter((n) => n.getName() && n.getMesh() && !n.getSkin()), astray = parts.length < 2 ? [] : parts.filter((n) => {
    const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity]; for (const p of n.getMesh().listPrimitives()) { const q = p.getAttribute('POSITION'); if (!q) continue; const a = q.getMinNormalized([]), b = q.getMaxNormalized([]); for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], a[i]); hi[i] = Math.max(hi[i], b[i]); } }
    const slack = 0.05 * Math.hypot(...hi.map((h, i) => h - lo[i])); return hi.some((h, i) => h + slack < 0 || lo[i] - slack > 0);
  });
  if (astray.length) add('NOTE', 'part-pivot', `${astray.length} of ${parts.length} named parts turn around a point outside themselves (${astray.slice(0, 3).map((n) => n.getName()).join(', ')})`, 'glb_fix.mjs --part-pivot "Name:0.5,0.5,0.5" for each part code turns');
}

function placement(G, F, height, add) {
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity]; for (const i of G.P) for (let k = 0; k < 3; k++) { const v = G.V[i * 3 + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; }
  const size = hi.map((h, k) => h - lo[k]), big = Math.max(...size), center = hi.map((h, k) => (h + lo[k]) / 2), side = [center[0] / big, center[2] / big].map(Math.abs), floor = Math.abs(lo[1] / big);
  Object.assign(F, { sizeM: size.map((v) => round(v)), min: lo.map((v) => round(v)), max: hi.map((v) => round(v)) });
  if (height && Math.abs(size[1] / height - 1) > 0.05) add('FIX', 'scale', `height is ${round(size[1])} m, expected ${height} m`, `glb_fix.mjs --height ${height}`);
  if (!height && (big < 0.02 || big > 200)) add('FIX', 'scale', `the largest side is ${round(big, 4)} m: centimeters or millimeters read as meters`, 'glb_fix.mjs --height with the real height');
  else if (!height && size.some((v) => Math.abs(v - 1) < 0.003 || Math.abs(v - 2) < 0.006)) add('NOTE', 'unit-box', `${size.map((v) => round(v)).join(' x ')} m: normalized by a generator, not a real size`, 'glb_fix.mjs --height with the real height');
  F.pivot = floor < 0.01 && side.every((v) => v < 0.03) ? 'bottom center' : Math.abs(center[1] / big) < 0.02 && side.every((v) => v < 0.03) ? 'center' : `off: center at (${center.map((v) => round(v, 2)).join(', ')}), lowest point at y ${round(lo[1], 2)}`;
  if (F.pivot === 'center') add('NOTE', 'pivot', 'the origin is at the center: on a floor the model sinks by half its height', 'glb_fix.mjs --pivot below, unless it hangs or is held');
  else if (F.pivot !== 'bottom center') add(floor < 0.01 && side.every((v) => v < 0.12) ? 'NOTE' : 'FIX', 'pivot', `pivot ${F.pivot}`, 'glb_fix.mjs --pivot below');
  return { size, big, center, lo, diag: Math.hypot(...size) };
}

// Vertices merged by position, then edges, shells, doubles and UV seams.
function topology(G, B, F, add) {
  const { V, P, prims, owner } = G, tol = B.diag * 1e-5, at = new Map(), W = [], idOf = new Int32Array(V.length / 3);
  for (let i = 0; i < idOf.length; i++) { const k = `${Math.round(V[i * 3] / tol)},${Math.round(V[i * 3 + 1] / tol)},${Math.round(V[i * 3 + 2] / tol)}`; let id = at.get(k); if (id === undefined) { at.set(k, id = W.length / 3); W.push(V[i * 3], V[i * 3 + 1], V[i * 3 + 2]); } idOf[i] = id; }
  const nW = W.length / 3, nT = P.length / 3, up = Int32Array.from({ length: nW }, (_, i) => i), find = (i) => { while (up[i] !== i) { up[i] = up[up[i]]; i = up[i]; } return i; };
  const keep = new Uint8Array(nT), areaOf = new Float64Array(prims.length), uvArea = new Float64Array(prims.length), faces = new Map(), edges = new Map(), uvAt = new Map(), u = [[], [], []]; let flat = 0, area = 0, same = 0, back = 0, shared = 0, seams = 0;
  for (let t = 0; t < nT; t++) {
    const ids = [0, 1, 2].map((k) => idOf[P[t * 3 + k]]), [a, b, c] = ids, e = [0, 1, 2].map((k) => W[b * 3 + k] - W[a * 3 + k]), f = [0, 1, 2].map((k) => W[c * 3 + k] - W[a * 3 + k]), l = Math.hypot(e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]);
    if (a === b || b === c || a === c || l < 1e-14 * B.diag * B.diag) { flat++; continue; }
    keep[t] = 1; area += l / 2; areaOf[owner[t]] += l / 2; const pr = prims[owner[t]];
    if (pr.uv) { for (let k = 0; k < 3; k++) pr.uv.getElement(P[t * 3 + k] - pr.base, u[k]); uvArea[owner[t]] += (pr.tile * Math.abs((u[1][0] - u[0][0]) * (u[2][1] - u[0][1]) - (u[1][1] - u[0][1]) * (u[2][0] - u[0][0]))) / 2; }
    const key = [...ids].sort((x, y) => x - y).join(), turn = (a < b) + (b < c) + (c < a) === 2 ? 1 : -1, seen = faces.get(key); if (seen === undefined) faces.set(key, turn); else if (seen === turn) same++; else back++;
    for (const [i, j, x, y] of [[a, b, 0, 1], [b, c, 1, 2], [c, a, 2, 0]]) {
      const forward = i < j, k = forward ? i * nW + j : j * nW + i; edges.set(k, (edges.get(k) || 0) + (forward ? 1 : 1024));
      if (pr.uv) { const w = forward ? [u[x][0], u[x][1], u[y][0], u[y][1]] : [u[y][0], u[y][1], u[x][0], u[x][1]], o = uvAt.get(k); if (!o) uvAt.set(k, w); else { shared++; if (o.some((v, q) => Math.abs(v - w[q]) > 1e-4)) seams++; } }
    }
    up[find(a)] = find(b); up[find(b)] = find(c);
  }
  let open = 0, multi = 0, wind = 0; for (const e of edges.values()) { const f = e % 1024, b = Math.floor(e / 1024); if (f + b === 1) open++; else if (f + b > 2) multi++; else if (f !== 1) wind++; }
  const shells = new Map();
  for (let t = 0; t < nT; t++) if (keep[t]) {
    const id = find(idOf[P[t * 3]]); let s = shells.get(id); if (!s) shells.set(id, (s = { n: 0, lo: [Infinity, Infinity, Infinity], hi: [-Infinity, -Infinity, -Infinity], volume: 0 })); s.n++;
    const [i, j, l] = [0, 1, 2].map((k) => idOf[P[t * 3 + k]] * 3); for (const v of [i, j, l]) for (let k = 0; k < 3; k++) { s.lo[k] = Math.min(s.lo[k], W[v + k]); s.hi[k] = Math.max(s.hi[k], W[v + k]); }
    s.volume += (W[i] * (W[j + 1] * W[l + 2] - W[j + 2] * W[l + 1]) - W[i + 1] * (W[j] * W[l + 2] - W[j + 2] * W[l]) + W[i + 2] * (W[j] * W[l + 1] - W[j + 1] * W[l])) / 6;
  }
  const list = [...shells.values()].sort((a, b) => b.n - a.n), E = Math.max(1, edges.size), gap = B.diag * 0.004;
  const crumbs = list.filter((s) => s.n < nT * 0.002 && Math.hypot(...s.hi.map((h, k) => h - s.lo[k])) < B.diag * 0.01), loose = list.length < 3000 ? list.slice(1).filter((s) => !list.some((o) => o !== s && s.lo.every((v, k) => v - gap <= o.hi[k] && s.hi[k] + gap >= o.lo[k]))) : [], inverted = list.filter((s) => s.volume < 0 && s.n > nT * 0.02 && open / E < 0.02).length;
  Object.assign(F, { shells: list.length, openEdges: round(open / E, 4), uvSeams: shared ? round(seams / shared, 3) : null, doubledSame: same, doubledBack: back, crumbs: crumbs.length, floating: loose.length, areaM2: round(area, 3), weldedVertices: nW });
  if (same + back) add(same + back > nT * 0.001 ? 'FIX' : 'NOTE', 'doubled', `${same} triangles repeated, ${back} back-to-back copies (${percent((same + back) / nT)}): flicker, double cost`, 'glb_fix.mjs --doubles');
  if (multi / E > 0.001) add('NOTE', 'non-manifold', `${multi} edges shared by three faces or more (${percent(multi / E)})`, 'matters for a remesh, a boolean or a physics hull only');
  if (wind / E > 0.002) add('FIX', 'winding', `${wind} edges join faces that point opposite ways: holes with FrontSide`, 'Blender: recalculate normals outside');
  if (inverted) add('FIX', 'inside-out', `${inverted} closed shell(s) turned inside out`, 'flip the normals');
  if (flat > nT * 0.001) add('NOTE', 'degenerate', `${flat} triangles without area`, 'gltf-transform weld, then simplify');
  if (crumbs.length) add('NOTE', 'crumbs', `${crumbs.length} loose pieces under 1% of the model: debris, or bolts and rivets`, 'look, then glb_fix.mjs --crumbs only for debris');
  if (loose.length) add('NOTE', 'floating', `${loose.length} part(s) touch nothing`, 'look: a strap in the air, or a real separate part');
  if (list.length > 200 && F.drawCalls < 10) add('NOTE', 'shells', `${list.length} separate shells in ${F.drawCalls} mesh(es)`, 'parts that move must be split by hand');
  if (F.uvSeams > 0.05) add('NOTE', 'uv-seams', `${percent(F.uvSeams)} of shared edges are UV seams: ${F.uvSeams > 0.2 ? 'simplify stalls or tears the texture' : 'try simplify, then look close'}`, F.uvSeams > 0.2 ? 'reduce with glb_bake.py' : 'glb_look.mjs --fill 0.3 after simplify');
  if (F.vertices > F.triangles * 2.2) add('FIX', 'unwelded', `${F.vertsPerTri} vertices per triangle: every triangle has its own corners`, 'gltf-transform weld. Flat shaded normals never merge');
  return { W, idOf, keep, areaOf, uvArea, area, nT, closed: open / E < 0.005 && !inverted && wind / E < 0.002 };
}

// Rays from up to 9,000 triangles: can any of 48 directions leave the model? An estimate. It says whether to look, never what to delete.
async function visibility(G, T, B, F, twoSided, add) {
  const THREE = await mod('three'), { MeshBVH } = await mod('three-mesh-bvh'), solid = [], origin = [], tested = [];
  for (let t = 0; t < T.nT; t++) if (T.keep[t]) { const v = [0, 1, 2].map((k) => T.idOf[G.P[t * 3 + k]]); tested.push([v, t]); if (!seeThrough(G.prims[G.owner[t]].mat)) { solid.push(...v); origin.push(t); } }
  F.hiddenTriangles = 0; F.nearLayers = 0; if (!solid.length) return;
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(T.W), 3)); geo.setIndex(solid); const bvh = new MeshBVH(geo, { indirect: true }), ray = new THREE.Ray(), P = (i) => new THREE.Vector3(T.W[i * 3], T.W[i * 3 + 1], T.W[i * 3 + 2]);
  const dirs = Array.from({ length: 48 }, (_, i) => { const y = 1 - (2 * i + 1) / 48, a = i * 2.399963, q = Math.sqrt(1 - y * y); return new THREE.Vector3(Math.cos(a) * q, y, Math.sin(a) * q); }), step = Math.max(1, Math.floor(tested.length / 9000)); let hidden = 0, layers = 0, n = 0, last = null;
  for (let i = 0; i < tested.length; i += step) {
    const [ids, t] = tested[i], [a, b, c] = ids.map(P), mid = a.clone().add(b).add(c).divideScalar(3), nor = b.clone().sub(a).cross(c.clone().sub(a)).normalize(), points = [mid], g = Math.min(24, Math.ceil(Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)) / (B.diag * 0.04))); n++;
    // a large triangle is often seen through a small gap: one more point for each 4% of the model
    if (g > 1) for (let x = 0; x <= g; x++) for (let y = 0; y <= g - x; y++) points.push(a.clone().multiplyScalar(x / g).addScaledVector(b, y / g).addScaledVector(c, (g - x - y) / g).lerp(mid, 0.04));
    let seen = false; for (const o of points) { for (const d of last ? [last, ...dirs] : dirs) { const s = nor.dot(d); if (Math.abs(s) < 0.05 || (!twoSided && s < 0)) continue; ray.origin.copy(o).addScaledVector(nor, Math.sign(s) * B.diag * 2e-5); ray.direction.copy(d); if (!bvh.raycastFirst(ray, THREE.DoubleSide)) { seen = true; last = d; break; } } if (seen) break; } if (!seen) hidden++;
    for (const s of [1, -1]) { ray.origin.copy(mid).addScaledVector(nor, s * B.diag * 2e-7); ray.direction.copy(nor).multiplyScalar(s); if (bvh.raycast(ray, THREE.DoubleSide, 0, B.diag * 5e-4).some((q) => origin[q.faceIndex] !== t && Math.abs(q.face.normal.dot(nor)) > 0.98)) { layers++; break; } }
  }
  F.hiddenTriangles = round(hidden / n, 3); F.nearLayers = round(layers / n, 3);
  if (F.nearLayers > 0.02) add('FIX', 'layers', `about ${percent(F.nearLayers)} of triangles lie under 0.05% of the size from a parallel one: flicker at a distance`, 'bake to a new mesh, or delete the inner layer');
  if (F.hiddenTriangles > 0.1) add(F.hiddenTriangles > 0.25 ? 'FIX' : 'NOTE', 'hidden', `about ${percent(F.hiddenTriangles)} of triangles cannot be seen from outside`, 'glb_fix.mjs --hidden, only when nothing opens');
}

// The axis comes from mirror symmetry, the sign only from part names or from feet.
function facing(G, T, B, F, add) {
  const cell = B.diag * 0.02, cells = new Set(), pts = []; for (let t = 0; t < T.nT; t += Math.max(1, Math.floor(T.nT / 40000))) if (T.keep[t]) { const q = [0, 1, 2].map((k) => [0, 1, 2].reduce((s, c) => s + T.W[T.idOf[G.P[t * 3 + c]] * 3 + k], 0) / 3); pts.push(q); cells.add(q.map((v) => Math.floor(v / cell)).join()); }
  const mirror = (axis) => { let hit = 0; for (const q of pts) { const m = [...q]; m[axis] = 2 * B.center[axis] - m[axis]; const c = m.map((v) => Math.floor(v / cell)); let ok = false; for (let i = 0; i < 27 && !ok; i++) ok = cells.has(`${c[0] + (i % 3) - 1},${c[1] + (Math.floor(i / 3) % 3) - 1},${c[2] + Math.floor(i / 9) - 1}`); if (ok) hit++; } return hit / pts.length; };
  const mx = mirror(0), mz = mirror(2); let axis = Math.abs(mx - mz) < 0.02 ? null : mx > mz ? 2 : 0, sign = 0, why = '';
  const named = (re) => G.centers.filter(([n]) => re.test(n)).map(([, c]) => c), front = named(/front|head_?light|windshield|grille|nose|\beye|face|visor|cockpit/i), back = named(/back|rear|tail|exhaust|trunk/i);
  if ((front.length && back.length) || front.length > 2) { const mean = (l) => [0, 2].map((k) => (l.length ? l.reduce((s, c) => s + c[k] - B.center[k], 0) / l.length : 0)), f = mean(front), b = mean(back), d = [f[0] - b[0], f[1] - b[1]], k = Math.abs(d[0]) > Math.abs(d[1]) ? 0 : 1; if (Math.abs(d[k]) > B.big * 0.08 && Math.abs(d[k]) > 2 * Math.abs(d[1 - k])) { axis = k * 2; sign = Math.sign(d[k]); why = 'part names'; } }
  if (!sign && axis !== null && B.size[1] > Math.max(B.size[0], B.size[2]) * 0.95) { const band = (a, b) => { const l = pts.filter((q) => q[1] > B.lo[1] + B.size[1] * a && q[1] < B.lo[1] + B.size[1] * b); return l.length ? l.reduce((s, q) => s + q[axis], 0) / l.length : 0; }, d = band(0, 0.04) - band(0.1, 0.22); if (Math.abs(d) > B.size[1] * 0.01) { sign = Math.sign(d); why = 'feet longer that way, which only means something for a standing figure'; } }
  F.front = axis === null ? 'unknown, look at it' : sign ? `${sign > 0 ? '+' : '-'}${'XYZ'[axis]}, guessed from ${why}` : `along ${'XYZ'[axis]}, which end is unknown: look at both`;
  if (sign && !(axis === 2 && sign > 0)) add('NOTE', 'front', `seems to face ${sign > 0 ? '+' : '-'}${'XYZ'[axis]}; the glTF front is +Z`, `look, then glb_fix.mjs --yaw ${axis === 2 ? 180 : sign > 0 ? -90 : 90}`);
  if (!sign && axis === 0) add('NOTE', 'front', 'is longest along X; the glTF front is +Z', 'look at both ends, then glb_fix.mjs --yaw 90 (faces -X) or --yaw -90 (faces +X)');
}

function budget(T, B, F, use, limits, add) {
  // seen pixels per seen triangle, when the largest side covers 1,000 pixels; half of the visible surface faces away
  F.pxPerTriangle = round((T.area * (1000 / B.big) ** 2) / (2 * F.triangles), 2);
  if (F.triangles > limits.tris) add('FIX', 'triangles', `${F.triangles} triangles, budget ${limits.tris} (${use})`, `simplify or bake: ratio ${round(limits.tris / F.triangles)}`);
  if (F.pxPerTriangle < 4) add(F.pxPerTriangle < 2 ? 'FIX' : 'NOTE', 'density', `${F.pxPerTriangle} pixels per triangle with the model 1,000 pixels large: finer than a screen shows`, 'reduce, relief goes into a normal map');
  if (F.drawCalls > limits.draws) add(F.drawCalls > limits.draws * 5 ? 'FIX' : 'NOTE', 'draws', `${F.drawCalls} draw calls, target ${limits.draws} (${use})`, 'join what never moves, keep the parts code turns');
}

async function materials(root, G, T, B, F, limits, add) {
  const S = await sharp(), uses = new Map(), use = (t, slot, m) => { if (!t) return; if (!uses.has(t)) uses.set(t, { slots: new Set(), mats: new Set() }); uses.get(t).slots.add(slot); uses.get(t).mats.add(m); }, seen = new Map(), list = []; let gpu = 0, packed = 0;
  for (const m of root.listMaterials()) {
    const n = m.getName(), color = m.getBaseColorTexture(), glow = m.getEmissiveTexture(); use(color, 'color', m); use(m.getNormalTexture(), 'normal', m); use(m.getMetallicRoughnessTexture(), 'metalRough', m); use(m.getOcclusionTexture(), 'ao', m); use(glow, 'emissive', m);
    if (!m.getMetallicRoughnessTexture() && m.getMetallicFactor() === 1 && m.getRoughnessFactor() === 1 && !m.listExtensions().length) add('FIX', 'metal-default', `"${n}" is metal 1, rough 1 with no map: the exporter wrote nothing`, 'glb_fix.mjs --metal');
    if (glow && glow === color && Math.max(...m.getEmissiveFactor()) > 0) add('FIX', 'emissive-copy', `"${n}" glows with its own color map: light and shadow wash out`, 'glb_fix.mjs --glow');
    if (!color && m.getAlphaMode() === 'BLEND' && m.getBaseColorFactor()[3] >= 0.99) add('FIX', 'alpha', `"${n}" is BLEND at full opacity`, 'glb_fix.mjs --alpha');
  }
  for (const t of root.listTextures()) {
    const [w, h] = t.getSize() || [0, 0], q = uses.get(t), slots = q ? [...q.slots].join('+') : 'other', raw = (w * h * 16) / 3, ktx = /ktx2/.test(t.getMimeType()), img = t.getImage(), name = t.getName() || t.getURI() || slots; gpu += ktx ? raw / 4 : raw; packed += raw / 4;
    const e = { name, size: [w, h], type: t.getMimeType().replace('image/', ''), slots, fileMB: MB(img?.byteLength || 0), gpuMiB: MiB(ktx ? raw / 4 : raw) }; list.push(e);
    if (img && !ktx) try {
      const st = await S(img).stats(), c = st.channels, rgb = c.length < 3 ? [c[0], c[0], c[0]] : c.slice(0, 3), id = `${w}x${h}|${c.map((x) => `${x.mean.toFixed(4)},${x.stdev.toFixed(4)}`)}`; e.mean = c.map((x) => round(x.mean, 0));
      if (rgb.every((x) => x.stdev < 1.5) && Math.max(w, h) > 16) add('FIX', 'flat-texture', `"${name}" (${slots}) is one flat value on ${w}x${h}`, 'glb_fix.mjs --flat');
      if (q?.slots.has('normal') && (rgb[2].mean < 170 || Math.abs(rgb[0].mean - 128) > 25 || Math.abs(rgb[1].mean - 128) > 25)) add('FIX', 'normal-map', `"${name}" does not average to the blue of a normal map (${e.mean.slice(0, 3).join(', ')})`, 'wrong map in the slot, or object space normals');
      for (const m of q?.mats || []) if (m.getBaseColorTexture() === t && m.getAlphaMode() !== 'OPAQUE' && m.getBaseColorFactor()[3] === 1) { const { clear, half } = await alphaShare(S, img); if (clear + half === 0) add('FIX', 'alpha', `"${m.getName()}" is ${m.getAlphaMode()} but its texture has no transparent pixel: sorting faults`, 'glb_fix.mjs --alpha'); else if (m.getAlphaMode() === 'BLEND' && half < 0.02) add('FIX', 'alpha', `"${m.getName()}" is BLEND on a cut-out`, 'glb_fix.mjs --alpha turns it into MASK'); }
      // equal averages only name a candidate, a mirrored picture has them too: the pixels decide
      const pixels = (x) => S(x).raw().toBuffer(), like = seen.get(id) || []; let twin = null; for (const o of like) if ((await pixels(o.img)).equals(await pixels(img))) { twin = o; break; }
      if (twin) add('FIX', 'same-texture', `"${name}" is the same picture as "${twin.name}"`, 'gltf-transform dedup'); else seen.set(id, [...like, { name, img }]);
    } catch (x) { add('REJECT', 'image', `"${name}" cannot be decoded: ${String(x.message).slice(0, 80)}`, 'ask for the file again'); }
    if (Math.max(w, h) > limits.side) add('FIX', 'texture-size', `"${name}" (${slots}) is ${w}x${h}: ${e.gpuMiB} MiB on the GPU, budget side ${limits.side}`, `glb_fix.mjs --resize ${limits.side}`);
    if (w % 4 || h % 4) add('FIX', 'not-multiple-4', `"${name}" is ${w}x${h}: block compression needs multiples of 4`, 'glb_fix.mjs --resize 2048');
  }
  const glass = root.listMaterials().filter((m) => m.getExtension('KHR_materials_transmission')?.getTransmissionFactor() > 0), two = root.listMaterials().filter((m) => m.getDoubleSided());
  if (glass.length) add('FIX', 'transmission', `${glass.length} transmissive material(s) (${glass.slice(0, 3).map((m) => m.getName()).join(', ')}): the opaque scene is drawn a second time each frame, and its materials compile twice`, 'glb_fix.mjs --glass, or keep one hero glass and show it from the first picture');
  if (two.length) add(T.closed ? 'FIX' : 'NOTE', 'double-sided', T.closed ? `${two.length} material(s) doubleSided on a closed mesh: striped shadows` : `${two.length} doubleSided material(s), ${percent(F.openEdges)} open edges: real sheets may need it`, 'glb_fix.mjs --single-sided, then look for holes');
  let sharpest = null; G.prims.forEach((p, i) => { const s = p.mat?.getBaseColorTexture()?.getSize(); if (s && T.areaOf[i] > T.area * 0.05) { const d = Math.sqrt((T.uvArea[i] * s[0] * s[1]) / T.areaOf[i]) / (1000 / B.big); sharpest = sharpest === null ? d : Math.min(sharpest, d); } });
  if (sharpest !== null) { F.texelsPerPx = round(sharpest, 2); if (sharpest > 3) add('NOTE', 'texels', `${round(sharpest, 1)} color texels per pixel with the model 1,000 pixels large`, 'halve the texture side'); if (sharpest < 0.5) add('NOTE', 'texels', `${round(sharpest, 2)} color texels per pixel with the model 1,000 pixels large: blurry up close`, 'keep the camera away, or ask for a larger texture'); }
  Object.assign(F, { textures: list, gpuMiB: MiB(gpu), gpuCompressedMiB: MiB(packed), doubleSided: two.length });
}
// Every texel: glb_fix.mjs makes a material opaque on this answer, and a reduced copy can miss thin gaps.
export async function alphaShare(S, img) { const a = await S(img).ensureAlpha().extractChannel(3).raw().toBuffer(); let clear = 0, half = 0; for (const v of a) if (v < 5) clear++; else if (v < 250) half++; return { clear: clear / a.length, half: half / a.length }; }

// A constant track still counts when it holds its node away from its place in the file: a pose. q and -q are the same rotation.
const isDead = (clip) => !clip.listChannels().some((c) => {
  const v = c.getSampler()?.getOutput(), n = c.getTargetNode(), to = c.getTargetPath(); if (!v) return false; const a = v.getElement(0, []), off = (b, s = 1) => b.some((x, k) => Math.abs(x - s * a[k]) > 1e-4);
  for (let i = 1; i < v.getCount(); i++) if (off(v.getElement(i, []))) return true; if (!n) return false;
  if (to === 'weights') { const w = n.getWeights().length ? n.getWeights() : n.getMesh()?.getWeights() || []; return (w.length ? w : [0]).some((x) => Math.abs(x - a[0]) > 1e-4); }
  const rest = { translation: n.getTranslation(), rotation: n.getRotation(), scale: n.getScale() }[to]; return !!rest && off(rest) && !(to === 'rotation' && !off(rest, -1));
});

export async function check(file, { use = 'single', height = null } = {}) {
  const limits = USES[use], out = { file: path.basename(file), use, issues: [], facts: {} }, F = out.facts, add = (level, code, text, fix) => out.issues.push({ level, code, text, fix });
  const done = () => { const n = (l) => out.issues.filter((i) => i.level === l).length; out.count = { reject: n('REJECT'), fix: n('FIX'), note: n('NOTE') }; out.verdict = out.count.reject ? 'REJECT' : out.count.fix ? 'FIX' : 'PASS'; return out; };
  let head, doc; try { head = readHeader(file, add); doc = await (await io()).read(file); } catch (e) { if (e instanceof Usage) throw e; add('REJECT', 'unreadable', String(e.message || e).split('\n')[0], 'ask for the file again'); return done(); }
  const root = doc.getRoot(), scene = mainScene(doc); if (!scene) { add('REJECT', 'no-scene', 'no scene in the file', 'export again'); return done(); }
  const images = root.listTextures().reduce((s, t) => s + (t.getImage()?.byteLength || 0), 0), nodes = []; scene.traverse((n) => nodes.push(n));
  Object.assign(F, { fileMB: MB(head.bytes), imagesMB: MB(images), extensions: head.json.extensionsUsed || [], nodes: nodes.length, named: nodes.filter((n) => n.getName()).length, clips: root.listAnimations().length, skins: root.listSkins().length, materials: root.listMaterials().length });
  const G = gather(nodes, F, add); if (!F.triangles) { add('REJECT', 'empty', 'no triangles in the default scene', 'export again'); return done(); }
  partPivots(nodes, add); const B = placement(G, F, height, add), T = topology(G, B, F, add); await visibility(G, T, B, F, root.listMaterials().some((m) => m.getDoubleSided()), add); facing(G, T, B, F, add); budget(T, B, F, use, limits, add); await materials(root, G, T, B, F, limits, add);
  if (G.unused.size) { const bytes = [...G.unused.values()].reduce((a, b) => a + b, 0); add(bytes > 2e5 ? 'FIX' : 'NOTE', 'unused', `vertex data nothing reads: ${[...G.unused].map(([k, v]) => `${k} ${MB(v)} MB`).join(', ')}`, 'glb_fix.mjs --unused'); }
  if (F.fileMB > limits.mb) add('FIX', 'file-size', `${F.fileMB} MB, target ${limits.mb} MB (${use})`, 'triangles and textures first, then meshopt or Draco');
  const lamps = nodes.filter((n) => n.getExtension('KHR_lights_punctual')).map((n) => n.getName() || 'no name'), looks = (head.json.extensions?.KHR_materials_variants?.variants || []).map((v) => v.name);
  if (lamps.length) add('NOTE', 'lights', `${lamps.length} light(s) in the file (${lamps.slice(0, 3).join(', ')}): they light the whole page, and every lit material compiles again when the model arrives`, 'glb_fix.mjs --lights, unless the lamp is the subject');
  if (looks.length) add('NOTE', 'variants', `${looks.length} looks in one file (${looks.slice(0, 5).join(', ')}): GLTFLoader shows the first and says nothing`, 'variantsOf() in loading.md');
  if (F.named < F.nodes * 0.8 && F.nodes > 3) add('NOTE', 'names', `${F.nodes - F.named} of ${F.nodes} nodes have no name: clips and code cannot find them`, 'name them before any optimization');
  for (const a of root.listAnimations()) if (isDead(a)) add('FIX', 'dead-clip', `the clip "${a.getName()}" moves nothing`, 'remove it');
  return done();
}

// Names and pivots between two versions of one model. meshopt and quantize move the origin of a named mesh to the middle of the part, without a word.
export async function against(before, after) {
  const IO = await io(), map = async (f) => { const m = new Map(); for (const n of (await IO.read(f)).getRoot().listNodes()) if (n.getName()) m.set(n.getName(), [...(m.get(n.getName()) || []), n]); return m; }, a = await map(before), b = await map(after), lost = [], moved = []; let kept = 0;
  const gap = (n, m) => { const p = n.getWorldTranslation(), q = m.getWorldTranslation(), s = n.getWorldScale(), t = m.getWorldScale(), d = Math.hypot(...p.map((v, i) => v - q[i])), k = Math.max(...s.map((v, i) => Math.abs(t[i] / v - 1))); return { d, k, same: !(d > 1e-3 || k > 1e-3) }; };
  // glTF allows several nodes of one name. Those still in place are paired first, each of the others with the nearest one left.
  for (const [name, list] of a) {
    const left = [...(b.get(name) || [])], rest = list.filter((n) => { const i = left.findIndex((m) => gap(n, m).same); if (i < 0) return true; left.splice(i, 1); kept++; return false; });
    for (const n of rest) { if (!left.length) { lost.push(name); continue; } const g = left.map((m) => gap(n, m)), i = g.reduce((best, x, j) => (x.d < g[best].d ? j : best), 0); moved.push({ name, meters: round(g[i].d), scale: round(g[i].k, 2) }); left.splice(i, 1); }
  }
  return { kept, lost, moved: moved.sort((x, y) => y.meters - x.meters) };
}

function print(o) {
  const f = o.facts; console.log(`\n${o.file}: ${o.verdict}  (${o.count.fix} to fix, ${o.count.note} to note, use: ${o.use})`);
  if (f.textures) {
    console.log(`  file ${f.fileMB} MB, images ${f.imagesMB} | ${f.triangles} triangles, ${f.vertices} vertices, ${f.drawCalls} draws, ${f.materials} materials | textures on the GPU ${f.gpuMiB} MiB, ${f.gpuCompressedMiB} as KTX2`);
    console.log(`  size ${f.sizeM.join(' x ')} m | pivot ${f.pivot} | front ${f.front}`);
    console.log(`  nodes ${f.nodes} (${f.named} named), clips ${f.clips}, skins ${f.skins}, morphs ${f.morphTargets} | shells ${f.shells}, open edges ${percent(f.openEdges)}, UV seams ${f.uvSeams === null ? 'none' : percent(f.uvSeams)}, hidden ${percent(f.hiddenTriangles)} | ${f.pxPerTriangle} px per triangle, ${f.texelsPerPx ?? '-'} texels per px`);
    for (const t of f.textures) console.log(`    ${t.slots.padEnd(14)} ${t.size.join('x').padEnd(10)} ${t.type.padEnd(5)} ${String(t.fileMB).padStart(6)} MB ${String(t.gpuMiB).padStart(6)} MiB  ${t.name}`);
  }
  for (const l of ['REJECT', 'FIX', 'NOTE']) for (const i of o.issues.filter((x) => x.level === l)) console.log(`  ${l.padEnd(6)} ${i.code}: ${i.text}${i.fix ? `  [${i.fix}]` : ''}`);
}

run(import.meta, async (argv) => {
  if (argv.includes('--defects')) { for (const [k, v] of Object.entries(DEFECTS)) console.log(`${k.padEnd(15)} ${v}`); return EXIT.ok; }
  const o = options(argv, { use: String, height: Number, json: String, quiet: Boolean, against: String }, HELP), files = o._.map(oldFile), use = o.use || 'single'; if (!files.length) throw new Usage(HELP); if (!USES[use]) throw new Usage(`--use is one of ${Object.keys(USES).join(', ')}`); if (o.json) newFile(o.json);
  if (o.against) { const r = await against(oldFile(o.against), files[0]); if (o.json) fs.writeFileSync(o.json, JSON.stringify(r, null, 1), 'utf8'); console.log(`${path.basename(files[0])}: ${r.kept} named nodes in place, ${r.lost.length} lost${r.lost.length ? ` (${r.lost.slice(0, 6).join(', ')})` : ''}, ${r.moved.length} moved or rescaled${r.moved.length ? ` (${r.moved.slice(0, 5).map((m) => `${m.name} ${m.meters} m`).join(', ')})` : ''}`); return r.lost.length || r.moved.length ? EXIT.fix : EXIT.ok; }
  const all = []; for (const f of files) { const r = await check(f, { use, height: o.height || null }); all.push(r); if (!o.quiet) print(r); }
  if (o.json) fs.writeFileSync(o.json, JSON.stringify(all, null, 1), 'utf8');
  return all.some((r) => r.verdict === 'REJECT') ? EXIT.reject : all.some((r) => r.verdict === 'FIX') ? EXIT.fix : EXIT.ok;
});
