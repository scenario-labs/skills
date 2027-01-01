#!/usr/bin/env node
// glb_reduce.mjs: fewer triangles, same UVs, same textures, same names. It weighs the normals too, so smooth paint keeps smooth highlights.
import fs from 'node:fs';
import { EXIT, Usage, io, mod, newFile, oldFile, options, run, uncompress } from './glb_lib.mjs';

const HELP = `node glb_reduce.mjs IN.glb OUT.glb --tris 100000 [--normals 0.2] [--error 0.02] [--geometry-only]
  --tris     triangles in the whole file, shared between parts by their count
  --normals  how much a change of shading weighs against a change of shape. 0 looks at the shape alone
  --error    stop when the shape moves by this share of the part's size, even above --tris
  --geometry-only  no textures in the output: a second level of detail that shares the maps of the first, since the UVs are the same
For a texture cut in few islands (glb_check: uv-seams under 5%). Over 20% use glb_bake.py. Skins and morph targets are kept.
Exit code: 0 written, 1 written but it stalled above 1.2 times the asked count, 3 wrong use.`;

// Keeps a subset of the old vertices, so UVs, bone weights and morph targets stay exact.
export function reducePart(doc, F, S, p, count, { normals = 0.2, uv = 0, error = 0.02, flags = [] } = {}) {
  const pos = p.getAttribute('POSITION'), nor = normals ? p.getAttribute('NORMAL') : null, tex = uv ? p.getAttribute('TEXCOORD_0') : null, N = pos.getCount(), w = (nor ? 3 : 0) + (tex ? 2 : 0), xyz = new Float32Array(N * 3), at = new Float32Array(N * Math.max(1, w)), e = [];
  for (let i = 0; i < N; i++) { pos.getElement(i, e); xyz.set(e.slice(0, 3), i * 3); let o = i * w; if (nor) { nor.getElement(i, e); for (let k = 0; k < 3; k++) at[o++] = e[k]; } if (tex) { tex.getElement(i, e); at[o++] = e[0]; at[o++] = e[1]; } }
  const weights = w ? [...(nor ? [normals, normals, normals] : []), ...(tex ? [uv, uv] : [])] : [0], all = new Uint32Array(p.getIndices().getArray()), goal = Math.min(all.length, Math.max(12, Math.floor(count) * 3)), [out, moved] = S.simplifyWithAttributes(all, xyz, 3, at, Math.max(1, w), weights, null, goal, error, flags);
  p.setIndices(doc.createAccessor().setType('SCALAR').setArray(out).setBuffer(doc.getRoot().listBuffers()[0])); F.compactPrimitive(p); return { triangles: out.length / 3, moved };
}

run(import.meta, async (argv) => {
  const o = options(argv, { tris: Number, normals: Number, error: Number, 'geometry-only': Boolean }, HELP), src = oldFile(o._[0]), dst = newFile(o._[1]); if (!o.tris) throw new Usage('--tris is needed');
  const IO = await io(), F = await mod('@gltf-transform/functions'), { MeshoptSimplifier: S } = await mod('meshoptimizer/simplifier'); await S.ready;
  const doc = await IO.read(src), root = doc.getRoot(); uncompress(doc); await doc.transform(F.dequantize(), F.weld());
  const parts = root.listMeshes().flatMap((m) => m.listPrimitives()).filter((p) => p.getMode() === 4), total = parts.reduce((s, p) => s + p.getIndices().getCount() / 3, 0); let left = 0, worst = 0;
  for (const p of parts) { const r = reducePart(doc, F, S, p, (p.getIndices().getCount() / 3) * Math.min(1, o.tris / total), { normals: o.normals ?? 0.2, error: o.error ?? 0.02 }); left += r.triangles; worst = Math.max(worst, r.moved); }
  if (o['geometry-only']) for (const t of root.listTextures()) t.dispose();
  await doc.transform(F.prune({ propertyTypes: ['Accessor'], keepAttributes: true, keepLeaves: true, keepExtras: true })); await IO.write(dst, doc);
  const stalled = left > o.tris * 1.2; console.log(`  ${Math.round(total)} triangles become ${left}, largest move ${(worst * 100).toFixed(2)}% of the part\n  written: ${dst}, ${(fs.statSync(dst).size / 1e6).toFixed(2)} MB${stalled ? '\n  STALLED above the asked count: too many seams or loose shells. Bake instead, or raise --error and look.' : ''}`);
  return stalled ? EXIT.fix : EXIT.ok;
});
