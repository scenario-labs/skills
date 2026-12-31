#!/usr/bin/env node
// assets_manifest.mjs: one list of every outside asset, with its size for the progress bar and its license for the day someone asks.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { EXIT, Usage, oldFile, options, run } from './glb_lib.mjs';

const HELP = `node assets_manifest.mjs PUBLIC_FOLDER --out assets.json
  First run: writes every model, texture, sky, sound and font with its bytes and its hash. Fields you must fill are empty.
  Next runs: keeps what you wrote, updates bytes and hash, marks files that changed or vanished.
  Fill "origin" with library, generated, made or photo, then:
    library, photo: source (the page), author, license (CC0-1.0, CC-BY-4.0 ...), licenseUrl, changes
    generated:      model, prompt, inputs, date, terms (address of the terms that apply), reviewedBy
    made:           author
Exit code: 0 complete, 1 something is missing, 3 wrong use. It only rewrites a file it made itself.`;

const KIND = { glb: 'model', gltf: 'model', bin: 'model', fbx: 'model', obj: 'model', ktx2: 'texture', webp: 'texture', avif: 'texture', png: 'texture', jpg: 'texture', jpeg: 'texture', hdr: 'sky', exr: 'sky', mp3: 'sound', ogg: 'sound', m4a: 'sound', wav: 'sound', woff2: 'font', woff: 'font', ttf: 'font' };
const NEEDS = { library: ['source', 'author', 'license', 'licenseUrl'], photo: ['source', 'author', 'license'], generated: ['model', 'prompt', 'date', 'terms'], made: ['author'] };
const MARK = 'assets_manifest.mjs';

run(import.meta, async (argv) => {
  const o = options(argv, { out: String }, HELP), folder = oldFile(o._[0]), out = o.out; if (!out) throw new Usage('--out is needed');
  const old = fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, 'utf8')) : { madeBy: MARK, files: {} }; if (old.madeBy !== MARK) throw new Usage(`${out} was not made by this script: choose another name`);
  const files = {}, problems = [];
  for (const f of fs.readdirSync(folder, { recursive: true }).map(String).sort()) {
    const full = path.join(folder, f), kind = KIND[path.extname(f).slice(1).toLowerCase()]; if (!kind || !fs.statSync(full).isFile()) continue;
    const name = f.split(path.sep).join('/'), data = fs.readFileSync(full), sha256 = crypto.createHash('sha256').update(data).digest('hex'), was = old.files[name];
    if (was && was.sha256 !== sha256) problems.push(`${name}: the file changed since the last run, check that its origin still holds`);
    const e = (files[name] = { ...(was || { origin: '' }), kind, bytes: data.length, sha256 }), needs = NEEDS[e.origin];
    if (!needs) problems.push(`${name}: origin is empty, use ${Object.keys(NEEDS).join(', ')}`); else for (const k of needs) if (!e[k]) problems.push(`${name}: ${k} is missing`);
    if (/\bCC[- ]BY/i.test(e.license || '') && !e.credit) problems.push(`${name}: ${e.license} asks for a visible credit, write the line you show in "credit"`); if (/\bNC\b|non.?commercial/i.test(e.license || '')) problems.push(`${name}: ${e.license} forbids commercial use`);
  }
  for (const name of Object.keys(old.files)) if (!files[name]) problems.push(`${name}: listed before, no longer in the folder`);
  fs.writeFileSync(out, JSON.stringify({ madeBy: MARK, files }, null, 2), 'utf8'); console.log(`${Object.keys(files).length} assets in ${out}`); for (const p of problems) console.log(`  MISSING ${p}`); return problems.length ? EXIT.fix : EXIT.ok;
});
