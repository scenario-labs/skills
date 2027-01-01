#!/usr/bin/env node
// glb_look.mjs: several versions of one model, same cameras, same light, in one picture. The first file is the reference.
import path from 'node:path';
import fs from 'node:fs';
import { EXIT, newFile, oldFile, options, run, sharp, viewer } from './glb_lib.mjs';

const HELP = `node glb_look.mjs REFERENCE.glb [OTHER.glb ...] --out sheet.png
  Default views: front left, right, back right, back, above, below. One row per file, with its difference to the first.
  --views "x,y,z;x,y,z"   directions from the model to the camera
  --fill 0.3 --at 0.5,0.9,0.8   a close view: the part at that place of the box (0 to 1), 1 / fill times closer
  --flat                  color map alone, no light: every shadow or highlight that stays is painted in
  --turn "Name:y:40"      turns a named part before the picture, to test its pivot
  --size 700              pixels per view    --singles   also write every view as its own file
Exit code: 0 done, 1 the part to turn is missing or the page reported an error: do not judge by that sheet, 3 wrong use. A number never decides alone: it ranks versions of one model. Open the sheet.`;

export async function difference(a, b) {
  const S = await sharp(), A = await S(a).removeAlpha().raw().toBuffer(), B = await S(b).removeAlpha().raw().toBuffer(), n = A.length / 3; let se = 0, big = 0;
  for (let i = 0; i < n; i++) { let d = 0; for (let k = 0; k < 3; k++) { const e = Math.abs(A[i * 3 + k] - B[i * 3 + k]); se += e * e; d = Math.max(d, e); } if (d > 16) big++; }
  return { dB: +(10 * Math.log10(65025 / Math.max(1e-9, se / (n * 3)))).toFixed(1), over16: +((100 * big) / n).toFixed(2) };
}

export async function sheet(rows, out, tile) {
  const S = await sharp(), cols = Math.max(...rows.map((r) => r.length)), H = tile + 28, parts = [], esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  for (const [y, r] of rows.entries()) for (const [x, c] of r.entries()) {
    parts.push({ input: await S(c.png).resize(tile, tile).png().toBuffer(), left: x * tile, top: y * H + 28 });
    parts.push({ input: Buffer.from(`<svg width="${tile}" height="28"><rect width="100%" height="100%" fill="#111"/><text x="8" y="19" font-family="Helvetica,Arial,sans-serif" font-size="14" fill="#fff">${esc(c.label)}</text></svg>`), left: x * tile, top: y * H });
  }
  await S({ create: { width: cols * tile, height: rows.length * H, channels: 3, background: '#222' } }).composite(parts).toFile(out);
}

run(import.meta, async (argv) => {
  const o = options(argv, { out: String, views: String, fill: Number, at: String, flat: Boolean, turn: String, size: Number, singles: Boolean }, HELP), files = o._.map(oldFile), out = newFile(o.out), size = o.size || 700;
  const NAMES = { '-0.8,0.25,1': 'front left', '1,0.1,0': 'right side', '0.9,0.3,-1': 'back right', '-0.2,0.15,-1': 'back', '0.1,1,0.15': 'above', '0.25,-0.9,0.35': 'below' }, dirs = (o.views || Object.keys(NAMES).join(';')).split(';'), at = (o.at || '0.5,0.5,0.5').split(',').map(Number);
  const v = await viewer({ width: size, height: size }), rows = [], table = []; let box, bad = false; const ref = [];
  try {
    await v.call('init', size, size);
    for (const f of files) {
      const s = await v.call('load', v.url(f)), row = []; box ||= s.box;
      if (o.turn) { const [n, axis, deg] = o.turn.split(':'); if (!(await v.call('turn', n, axis, +deg))) { bad = true; table.push({ file: path.basename(f), problem: `no part named ${n}: nothing was turned` }); } }
      for (const [i, d] of dirs.entries()) {
        const png = Buffer.from(await v.call('shot', { box, dir: d.split(',').map(Number), fill: o.fill || 1, at, flat: !!o.flat }), 'base64'), diff = ref[i] ? await difference(ref[i], png) : null; ref[i] ||= png;
        row.push({ png, label: `${path.basename(f)}  ${NAMES[d] || d}${diff ? `  ${diff.dB} dB, ${diff.over16}% off` : ''}` }); if (o.singles) fs.writeFileSync(newFile(out.replace(/(\.\w+)$/, `_${rows.length}_${i}.png`)), png);
      }
      rows.push(row); table.push({ file: path.basename(f), MB: +(fs.statSync(f).size / 1e6).toFixed(2), triangles: s.triangles, draws: s.draws, textures: s.textures, gpuMiB: s.gpuMiB });
    }
  } finally { await v.close(); }
  console.table(table); if (v.errors.length) { bad = true; console.log('page errors:', [...new Set(v.errors)].slice(0, 5)); }
  await sheet(rows, out, Math.min(size, Math.floor(2400 / dirs.length))); console.log(`written: ${out}`); return bad ? EXIT.fix : EXIT.ok;
});
