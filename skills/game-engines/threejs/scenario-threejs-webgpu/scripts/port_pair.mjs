#!/usr/bin/env node
// port_pair.mjs: the page before the port and the page after it, on the same frame, on WebGPU and on the WebGL 2 fallback.
// Uses tj_lib.mjs from the skill scenario-threejs-expert (sibling folder, or its path in TJ_LIB).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HELP = `node port_pair.mjs OLD.html NEW.html --root DIR --out DIR
  [--case "name:key=value&key=value"]...  one comparison per case, the query goes to both pages (default: one case, no query)
  [--backends auto,webgl] [--settle 1] [--size 1280x720] [--max 0.002] [--max2 0.1] [--tol 8]
Reports, per case and backend: over2 and over8 (share of pixels that differ by more than 2 and 8 levels), filled (over8 that is left after
removing one pixel around every edge: a wrong area, where silhouettes and grain vanish), shift (mean new minus old, R G B), and the worst area.
Exit code 2 when filled is above --max, when over2 is above --max2 (a faint error over a wide area: a flipped gradient, a color space), when a page logs an error or is not ready in time, or when a frame is one flat color.
Nothing is overwritten: a second run in the same folder writes name-2.png.`;
const argv = process.argv.slice(2), pos = [], opt = { case: [] };
for (let i = 0; i < argv.length; i++) { const a = argv[i]; if (!a.startsWith('--')) { pos.push(a); continue; } const k = a.slice(2); if (!['root', 'out', 'case', 'backends', 'settle', 'size', 'max', 'max2', 'tol'].includes(k)) { console.error(`unknown option ${a}\n\n${HELP}`); process.exit(1); } if (k === 'case') opt.case.push(argv[++i]); else opt[k] = argv[++i]; }
if (pos.length < 2 || !opt.out) { console.error(HELP); process.exit(1); }
const here = path.dirname(fileURLToPath(import.meta.url)), lib = process.env.TJ_LIB || path.resolve(here, '../../scenario-threejs-expert/scripts/tj_lib.mjs');
if (!fs.existsSync(lib)) { console.error(`tj_lib.mjs not found at ${lib}: install the skill scenario-threejs-expert next to this one, or set TJ_LIB`); process.exit(1); }
const L = await import(pathToFileURL(lib).href);
const max = Number(opt.max ?? 0.002), max2 = Number(opt.max2 ?? 0.1), tol = Number(opt.tol ?? 8), settle = Number(opt.settle ?? 1), [w, h] = (opt.size || '1280x720').split('x').map(Number), dir = path.resolve(opt.out); fs.mkdirSync(dir, { recursive: true });
const free = (name) => { let f = path.join(dir, name + '.png'), i = 2; while (fs.existsSync(f)) f = path.join(dir, `${name}-${i++}.png`); return f; };
const cases = (opt.case.length ? opt.case : ['page:']).map((c) => { const i = c.indexOf(':'); return { name: c.slice(0, i).replace(/[^\w-]/g, '_') || 'page', params: Object.fromEntries(new URLSearchParams(c.slice(i + 1))) }; });

const b = await L.browser({}), oldPage = await L.target(pos[0], { root: opt.root }), newPage = await L.target(pos[1], { root: opt.root }), rows = [], sheet = [], bad = [];
async function still(t, file, backend, params) {
  const pg = await L.openPage(b, t.url, { profile: 'shot', size: { width: w, height: h }, hold: true, seed: 1, backend, params }), st = await L.ready(pg);
  await pg.page.evaluate((n) => window.__TJ.step(n, 0.001), settle); await pg.page.screenshot({ path: file }); const inPage = await pg.page.evaluate(() => window.__TJ.status().errors); await pg.close();
  // two loading screens are alike: a page that is not ready fails, whatever the pictures say
  const late = st.how === 'timeout' ? ['not ready in time: the picture shows an unfinished page'] : st.how === 'rejected' ? [`failed to load: ${st.readyError}`] : [];
  return { backend: st.backend || backend, ready: st.how, errors: [...new Set([...late, ...pg.log.errors, ...inPage.map((e) => e.split('\n')[0])])].slice(0, 4) };
}
const url = (f) => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
async function compare(a, c, out) {
  const page = await b.newPage({ viewport: { width: w, height: h } }); await page.setContent('<body style="margin:0"><canvas id="c" style="display:block"></canvas>');
  const m = await page.evaluate(async ([u, v, tol]) => {
    const get = async (s) => { const i = new Image(); i.src = s; await i.decode(); const k = new OffscreenCanvas(i.width, i.height), x = k.getContext('2d'); x.drawImage(i, 0, 0); return x.getImageData(0, 0, i.width, i.height); };
    const A = await get(u), B = await get(v), W = A.width, H = A.height, n = W * H, hard = new Uint8Array(n), shift = [0, 0, 0]; if (B.width !== W || B.height !== H) return { error: 'the two stills have different sizes' };
    const cv = document.getElementById('c'); cv.width = W; cv.height = H; const x = cv.getContext('2d'), D = x.createImageData(W, H); let over2 = 0, over8 = 0, filled = 0, flatA = true, flatB = true;
    for (let i = 0, p = 0; p < n; p++, i += 4) { let e = 0; for (let k = 0; k < 3; k++) { const d = B.data[i + k] - A.data[i + k]; shift[k] += d; if (Math.abs(d) > e) e = Math.abs(d); D.data[i + k] = Math.min(255, Math.abs(d) * 8); if (Math.abs(A.data[i + k] - A.data[k]) > 3) flatA = false; if (Math.abs(B.data[i + k] - B.data[k]) > 3) flatB = false; } D.data[i + 3] = 255; if (e > 2) over2++; if (e > tol) { over8++; hard[p] = 1; } }
    const C = 40, cells = new Map(); for (let y = 1; y < H - 1; y++) for (let q = 1; q < W - 1; q++) { const p = y * W + q; let all = 1; for (let j = -1; j < 2 && all; j++) for (let i = -1; i < 2; i++) if (!hard[p + j * W + i]) { all = 0; break; } if (all) { filled++; const k = `${Math.floor(q / C)},${Math.floor(y / C)}`; cells.set(k, (cells.get(k) || 0) + 1); } }
    x.putImageData(D, 0, 0); const top = [...cells].sort((s, t) => t[1] - s[1])[0], r = (z) => +(z / n).toFixed(5);
    return { over2: r(over2), over8: r(over8), filled: r(filled), shift: shift.map((s) => +(s / n).toFixed(2)), worst: top ? { x: +top[0].split(',')[0] * C, y: +top[0].split(',')[1] * C, size: C, share: +(top[1] / C / C).toFixed(2) } : null, flat: flatA ? 'old' : flatB ? 'new' : null };
  }, [url(a), url(c), tol]);
  await page.locator('#c').screenshot({ path: out }); await page.close(); return m;
}
try {
  for (const c of cases) {
    const a = free(`${c.name}_old`), first = await still(oldPage, a, 'auto', c.params); sheet.push({ file: a, label: `${c.name}: old, ${first.backend}` }); first.errors.forEach((e) => bad.push(`${c.name} old: ${e}`));
    for (const k of (opt.backends || 'auto,webgl').split(',')) {
      const f = free(`${c.name}_new_${k}`), r = await still(newPage, f, k, c.params), d = free(`${c.name}_diff_${k}`), m = await compare(a, f, d); rows.push({ case: c.name, backend: r.backend, ready: r.ready, ...m, errors: r.errors }); sheet.push({ file: f, label: `${c.name}: new, ${r.backend}` }, { file: d, label: `difference x8, filled ${m.filled}` });
      r.errors.forEach((e) => bad.push(`${c.name} ${r.backend}: ${e}`)); if (m.error) bad.push(`${c.name}: ${m.error}`); if (m.flat) bad.push(`${c.name} ${r.backend}: the ${m.flat} frame is one flat color`); if (m.filled > max) bad.push(`${c.name} ${r.backend}: ${(m.filled * 100).toFixed(2)}% of the frame is a wrong area (limit ${max * 100}%), worst at ${m.worst.x},${m.worst.y}`); else if (m.over2 > max2) bad.push(`${c.name} ${r.backend}: ${(m.over2 * 100).toFixed(1)}% of the frame is off by a few levels (limit ${max2 * 100}%), mean shift ${m.shift.join(', ')}: look at the difference image`);
    }
  }
  const per = 1 + (opt.backends || 'auto,webgl').split(',').length * 2, s = await L.sheet(b, free('pairs'), sheet, { cols: per, tile: 320 });
  console.log(JSON.stringify({ old: pos[0], new: pos[1], rows, sheet: s, gate: { pass: !bad.length, failed: bad } }, null, 1)); process.exitCode = bad.length ? 2 : 0;
} finally { await b.close(); oldPage.close(); newPage.close(); }
