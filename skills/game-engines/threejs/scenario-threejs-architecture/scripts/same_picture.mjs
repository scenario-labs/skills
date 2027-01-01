#!/usr/bin/env node
// same_picture.mjs: does a page still draw the same picture after a change?
// Uses the toolkit of scenario-threejs-expert (tj_lib.mjs): put that skill beside this one, or set TJ_LIB to the file.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const HELP = `node same_picture.mjs freeze PAGE --out DIR      stills of the page, kept as the reference
node same_picture.mjs check  BEFORE AFTER --out DIR   compare; BEFORE and AFTER are a page or a frozen folder
  PAGE is an .html file, a folder with index.html, or a URL (file:// included, to test a file as it is delivered)
  --root DIR       server root for pages that import from above their folder
  --cameras FILE   named views { "hero": { "position": [..], "target": [..], "fov": 35 } }; default: the page's own camera
  --at 0,2,5       times in seconds (default 0)
  --tol 2          levels of 255 that count as equal (default 2)
  --max 0          share of pixels allowed to differ (default 0). A texture format or a renderer needs more: say why
  --click A;B      before each still: click these in order. A CSS selector (#mood), or a point of the page (640,300)
  --hide SELECTOR  HTML to leave out of the pictures, when only the 3D must stay the same
  --size 1280x720  --seed 1  --settle 12  --backend auto|webgl  --param k=v (both pages)  --param-after k=v
  --software       draw without the graphics card, as a build server does
Exit code 0: same picture. 2: a gate failed. 1: the tool could not run. Nothing is overwritten.`;

const argv = process.argv.slice(2), cmd = argv[0], pos = [], opt = { param: [], 'param-after': [] };
for (let i = 1; i < argv.length; i++) { const a = argv[i]; if (!a.startsWith('--')) pos.push(a); else { const k = a.slice(2); if (k === 'software') opt[k] = true; else if (Array.isArray(opt[k])) opt[k].push(argv[++i]); else opt[k] = argv[++i]; } }
const known = [...HELP.matchAll(/--([a-z-]+)/g)].map((m) => m[1]), odd = Object.keys(opt).filter((k) => !known.includes(k));
if (odd.length || !['freeze', 'check'].includes(cmd) || pos.length < (cmd === 'check' ? 2 : 1) || !opt.out) { console.error((odd.length ? `unknown option --${odd[0]}\n\n` : '') + HELP); process.exit(1); }

const libFile = process.env.TJ_LIB || path.join(import.meta.dirname, '../../scenario-threejs-expert/scripts/tj_lib.mjs');
if (!fs.existsSync(libFile)) { console.error(`toolkit not found at ${libFile}: install scenario-threejs-expert beside this skill, or set TJ_LIB`); process.exit(1); }
const L = await import(pathToFileURL(libFile).href);

const stop = (why) => { console.error(why); process.exit(1); }; // before any picture: a gate must not pass on what it cannot read
const num = (k, d, hi) => { const v = opt[k] === undefined ? d : opt[k].trim() ? Number(opt[k]) : NaN; if (!(v >= 0 && v <= hi)) stop(`--${k} "${opt[k]}" is not a number from 0 to ${hi}`); return v; };
const pairs = (l) => Object.fromEntries(l.map((p) => [p.slice(0, p.indexOf('=')), p.slice(p.indexOf('=') + 1)])), n = (v, d) => (v === undefined ? d : Number(v));
const size = opt.size ? { width: +opt.size.split('x')[0], height: +opt.size.split('x')[1] } : undefined, tol = num('tol', 2, 255), max = num('max', 0, 1), times = (opt.at || '0').split(',').map(Number), clicks = (opt.click || '').split(';').map((c) => c.trim()).filter(Boolean);
if (!times.every(Number.isFinite)) stop(`--at "${opt.at}" is not a list of seconds`);
let views = { app: null }; try { if (opt.cameras) views = JSON.parse(fs.readFileSync(opt.cameras, 'utf8')); } catch (e) { stop(`${opt.cameras}: ${e.message}`); }
if (!Object.keys(views).length) stop(`${opt.cameras} names no camera`);
for (const v of Object.keys(views)) if (/[\\/]/.test(v)) stop(`camera "${v}": a name becomes a file name, so no slash in it`);
const free = (d) => { let o = d, i = 2; while (fs.existsSync(o)) o = `${d}-${i++}`; fs.mkdirSync(o, { recursive: true }); return o; }, out = free(path.resolve(opt.out));

async function launch() {
  if (!opt.software) return L.browser();
  return L.playwright().chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader'] });
}

// a still is taken once two pictures in a row agree within one level: WebGPURenderer can change a few edges just after its first frames
async function settled(b, pg) {
  let a = await pg.page.screenshot(), far = 0;
  for (let i = 0; i < 8; i++) { await pg.page.evaluate(() => window.__TJ.step(2, 1e-6)); const c = await pg.page.screenshot(); if (a.equals(c)) return { png: c }; const d = await pixels(b, a, c, 1); if (!d.changedPixels) return { png: c }; far = d.maxLevel; a = c; }
  return { png: a, moving: far };
}

async function shoot(b, what, dir, params) {
  if (fs.existsSync(path.join(what, 'frozen.json'))) {
    const old = JSON.parse(fs.readFileSync(path.join(what, 'frozen.json'), 'utf8')); if (!old.shots?.length) throw new Error(`${what} holds no picture: freeze it again`);
    if (old.shots.some((s) => path.basename(s.file) !== s.file)) throw new Error(`${what}/frozen.json names a file outside its folder`); return { dir: what, ...old };
  }
  fs.mkdirSync(dir, { recursive: true }); const t = await L.target(what, { root: opt.root }), pg = await L.openPage(b, t.url, { hold: true, seed: n(opt.seed, 1), size, backend: opt.backend || 'auto', params });
  try {
    const st = await L.ready(pg), rec = { page: what, backend: st.backend, ready: st.how, shots: [], problems: [] };
    if (st.how === 'timeout' || st.how === 'rejected') throw new Error(`${what} never became ready: ${st.readyError || pg.log.errors[0] || pg.log.failed[0] || 'no draw call'}`);
    let now = 0;
    for (const c of clicks) {
      const [x, y] = c.split(',').map(Number);
      if (Number.isFinite(x) && Number.isFinite(y)) { await pg.page.mouse.move(x, y); await pg.page.evaluate(() => window.__TJ.step(2)); await pg.page.mouse.click(x, y); } else await pg.page.click(c, { timeout: 5000 });
      await pg.page.evaluate(() => window.__TJ.step(2));
    }
    if (opt.hide) await pg.page.addStyleTag({ content: `${opt.hide}{visibility:hidden!important}` });
    if (clicks.length) { await pg.page.mouse.move(1, 1); await pg.page.evaluate(() => window.__TJ.step(2)); }
    for (const at of times) {
      if (st.hasSeek) await pg.page.evaluate((x) => window.__TJ.seek(x), at); else if (at > now) await pg.page.evaluate((k) => window.__TJ.step(k), Math.round((at - now) * 60)); now = at;
      for (const [name, v] of Object.entries(views)) {
        await pg.page.evaluate((x) => window.__TJ.view(x), v); const f = await pg.page.evaluate((k) => window.__TJ.step(k, 1e-6), n(opt.settle, 12)), s = await settled(b, pg), file = `${name}_t${at}.png`;
        fs.writeFileSync(path.join(dir, file), s.png); rec.shots.push({ file, drawCalls: f && f.calls, triangles: f && Math.round(f.tris) }); if (s.moving) rec.problems.push(`${file}: the picture never stops changing (by ${s.moving} levels): time or random numbers outside the clock`);
      }
    }
    const m = await pg.page.evaluate(() => window.__TJ.status().mem); Object.assign(rec, { geometries: m && m.geometries, textures: m && m.textures }); if (pg.log.errors.length) rec.problems.push(`console: ${pg.log.errors[0]}`); if (pg.log.failed.length) rec.problems.push(`request failed: ${pg.log.failed[0]}`); rec.external = [...new Set(pg.log.external.map((u) => new URL(u).host))];
    fs.writeFileSync(path.join(dir, 'frozen.json'), JSON.stringify(rec, null, 1)); return { dir, ...rec };
  } finally { await pg.close(); t.close(); }
}

// numbers on two PNG buffers, computed in an empty page so that no image library is needed; file = where to write the difference map, 8 times brighter
let pad = null;
async function pixels(b, one, two, tol, file) {
  pad ??= await (await b.newContext({ viewport: { width: 1400, height: 1000 } })).newPage(); await pad.setContent('<body style="margin:0"><canvas id=c></canvas>');
  const r = await pad.evaluate(async ([u, v, tol]) => {
    const get = async (z) => { const i = new Image(); i.src = `data:image/png;base64,${z}`; await i.decode(); const k = new OffscreenCanvas(i.width, i.height), x = k.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, i.width, i.height); }, A = await get(u), B = await get(v);
    if (A.width !== B.width || A.height !== B.height) return { error: `sizes differ: ${A.width}x${A.height} and ${B.width}x${B.height}` };
    const w = A.width, h = A.height, c = document.getElementById('c'); c.width = w; c.height = h; const x = c.getContext('2d'), im = x.createImageData(w, h); let mx = 0, bad = 0, sum = 0, x0 = w, y0 = h, x1 = -1, y1 = -1;
    for (let i = 0; i < A.data.length; i += 4) { let e = 0; for (let j = 0; j < 3; j++) { const d = Math.abs(A.data[i + j] - B.data[i + j]); im.data[i + j] = Math.min(255, d * 8); if (d > e) e = d; } im.data[i + 3] = 255; sum += e; if (e > mx) mx = e; if (e > tol) { bad++; const p = i / 4, X = p % w, Y = (p / w) | 0; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); } }
    x.putImageData(im, 0, 0); return { maxLevel: mx, meanLevel: +(sum / (w * h)).toFixed(3), changedPixels: bad, changedShare: bad / (w * h), ...(bad ? { where: [x0, y0, x1, y1] } : {}) };
  }, [one.toString('base64'), two.toString('base64'), tol]);
  if (file && r.changedPixels) { await pad.locator('#c').screenshot({ path: file }); r.map = file; }
  return r;
}

const b = await launch(); let code = 0;
try {
  const common = pairs(opt.param);
  if (cmd === 'freeze') { const r = await shoot(b, pos[0], out, common); console.log(JSON.stringify(r, null, 1)); code = r.problems.length ? 2 : 0; }
  else {
    const A = await shoot(b, pos[0], path.join(out, 'before'), common), B = await shoot(b, pos[1], path.join(out, 'after'), { ...common, ...pairs(opt['param-after']) }), res = { before: { page: pos[0], backend: A.backend, geometries: A.geometries, textures: A.textures, external: A.external }, after: { page: pos[1], backend: B.backend, geometries: B.geometries, textures: B.textures, external: B.external }, shots: [] }, bad = [...B.problems];
    for (const s of A.shots) {
      const o = B.shots.find((q) => q.file === s.file); if (!o) { bad.push(`${s.file}: missing after the change`); continue; }
      const d = await pixels(b, fs.readFileSync(path.join(A.dir, s.file)), fs.readFileSync(path.join(B.dir, s.file)), tol, path.join(out, `diff_${s.file}`)), row = { shot: s.file.replace('.png', ''), ...d, ...(d.error ? {} : { changedShare: +d.changedShare.toPrecision(4) }), drawCalls: [s.drawCalls, o.drawCalls], triangles: [s.triangles, o.triangles] }; res.shots.push(row);
      if (d.error || d.changedShare > max) bad.push(`${row.shot}: ${d.error || `${d.changedPixels} pixels differ by more than ${tol} levels (${+(d.changedShare * 100).toFixed(4)}%), largest ${d.maxLevel}`}`);
    }
    res.worst = { maxLevel: Math.max(...res.shots.map((s) => s.maxLevel ?? 255)), changedShare: Math.max(...res.shots.map((s) => s.changedShare ?? 1)) }; res.gate = { pass: !bad.length, failed: bad }; fs.writeFileSync(path.join(out, 'result.json'), JSON.stringify(res, null, 1)); console.log(JSON.stringify(res, null, 1)); code = bad.length ? 2 : 0;
  }
} catch (e) { console.error(e.message); code = 1; } finally { await b.close(); }
process.exit(code);
