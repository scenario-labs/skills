#!/usr/bin/env node
// glb_low.mjs: the light tier, one small file that stands in for the model during the first second.
import fs from 'node:fs';
import { EXIT, io, mod, newFile, oldFile, options, run, sharp } from './glb_lib.mjs';
import { reducePart } from './glb_reduce.mjs';

const HELP = `node glb_low.mjs REPAIRED.glb OUT_low.glb [--tris 15000] [--tex 512] [--normal 0]
Joins every part, reduces to a triangle count, keeps the color map as a small WebP, packs with meshopt. The defaults suit a subject
that fills the screen, about 250 kB. For one that stays small: --tris 8000 --tex 256. --normal 512 keeps the relief too, rarely worth its bytes. All materials become one shader variant,
so the first picture waits for one program. Names, clips, lights, other looks (variants) and moving parts are lost: it is a picture, not the model. IN is the repaired file, full
detail, before reduction and compression: size, place and colors then match the finished model. Exit code: 0 written, 3 wrong use.`;

// A count, not an error: a generated mesh is often hundreds of loose shells, and an error limit keeps every one of them.
// First try: small shells may go (Prune), texture seams stay. Second try: seams are crossed (Permissive), which tears the picture in shards.
const KEEP = { normals: 0.5, uv: 0.3, error: 1, flags: ['Prune'] }, CROSS = { ...KEEP, flags: ['Prune', 'Permissive'] };

run(import.meta, async (argv) => {
  const o = options(argv, { tris: Number, tex: Number, normal: Number }, HELP), src = oldFile(o._[0]), dst = newFile(o._[1]), tris = o.tris || 15000, side = o.tex || 512, relief = o.normal || 0;
  const IO = await io(), F = await mod('@gltf-transform/functions'), S = await sharp(), { MeshoptEncoder: E } = await mod('meshoptimizer/encoder'), { MeshoptSimplifier } = await mod('meshoptimizer/simplifier'); await MeshoptSimplifier.ready;
  const doc = await IO.read(src), root = doc.getRoot(); for (const e of root.listExtensionsUsed()) if (/draco|meshopt|quantization|variants|lights/i.test(e.extensionName)) e.dispose(); for (const c of root.listAnimations()) c.dispose();
  await doc.transform(F.dequantize(), F.dedup(), F.flatten(), F.palette({ min: 2 }), F.join(), F.weld(), F.prune({ keepAttributes: false }));
  const parts = root.listMeshes().flatMap((m) => m.listPrimitives()).filter((p) => p.getMode() === 4), total = parts.reduce((s, p) => s + p.getIndices().getCount() / 3, 0); let left = 0, torn = 0;
  for (const p of parts) { const goal = Math.max(12, (p.getIndices().getCount() / 3) * Math.min(1, tris / total)); let n = reducePart(doc, F, MeshoptSimplifier, p, goal, KEEP).triangles; if (n > goal * 1.3 && n > 200) { n = reducePart(doc, F, MeshoptSimplifier, p, goal, CROSS).triangles; torn += n; } left += n; }
  for (const p of parts) if (!p.getIndices().getCount()) { const m = root.listMeshes().find((x) => x.listPrimitives().includes(p)); m.removePrimitive(p); if (!m.listPrimitives().length) m.dispose(); } // every shell of a small part may go
  let white = null;
  for (const m of root.listMaterials()) {
    const orm = m.getMetallicRoughnessTexture(); if (orm && !/ktx2/.test(orm.getMimeType())) { const c = (await S(orm.getImage()).stats()).channels, gray = c.length < 3; m.setRoughnessFactor((m.getRoughnessFactor() * c[gray ? 0 : 1].mean) / 255).setMetallicFactor((m.getMetallicFactor() * c[gray ? 0 : 2].mean) / 255); } // a gray PNG has one channel
    if (m.getEmissiveTexture()) m.setEmissiveFactor([0, 0, 0]); // without its map the whole model would glow
    if (!relief) m.setNormalTexture(null); m.setOcclusionTexture(null).setMetallicRoughnessTexture(null).setEmissiveTexture(null).setDoubleSided(false); for (const e of m.listExtensions()) m.setExtension(e.extensionName, null);
    if (!m.getBaseColorTexture()) { white ||= doc.createTexture('white').setMimeType('image/png').setImage(new Uint8Array(await S({ create: { width: 4, height: 4, channels: 3, background: '#fff' } }).png().toBuffer())); m.setBaseColorTexture(white); }
  }
  await doc.transform(F.prune({ keepAttributes: true, keepSolidTextures: true }), F.textureCompress({ encoder: S, targetFormat: 'webp', slots: /color/i, resize: [side, side], quality: 75 }), F.textureCompress({ encoder: S, targetFormat: 'webp', slots: /normal/i, resize: [relief || 4, relief || 4], quality: 70 }), F.reorder({ encoder: E }), F.quantize({ quantizePosition: 12, quantizeNormal: 8, quantizeTexcoord: 11 }), F.meshopt({ encoder: E, level: 'high' }));
  await IO.write(dst, doc); console.log(`  ${Math.round(total)} triangles become ${Math.round(left)}, ${(fs.statSync(src).size / 1e6).toFixed(2)} MB become ${Math.round(fs.statSync(dst).size / 1000)} kB, ${parts.length} draw(s)\n  written: ${dst}${torn > left * 0.2 ? '\n  LOOK: texture seams were crossed to reach the count. If the picture shows shards, bake first: glb_bake.py --tris 8000 --tex 1024, then this script on the result.' : ''}`); return EXIT.ok;
});
