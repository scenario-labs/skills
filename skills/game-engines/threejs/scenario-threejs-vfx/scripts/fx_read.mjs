#!/usr/bin/env node
// fx_read.mjs: can the player still see the target through the effect, and does the effect separate from the set? Works on pixels.
//   node fx_read.mjs PAGE.html|URL --at 0,.05,.1,.2,.4 [--event impact] [--out DIR] [--root DIR] [--backend webgpu|webgl] [--profile shot] [--param k=v] [--min 12] [--overdraw]
// The page exposes window.__TJ_APP = { ready, seek( t ), events: { impact: 2.12 }, fx: { show( on ), mask(), overdraw() } }: see createProbe in references/check.md.
// Passes when the kept share of the outline is never under 50% for more than 50 ms, and at least 70% from 100 ms after the event.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const LIB = process.env.TJ_LIB ? pathToFileURL(process.env.TJ_LIB) : new URL('../../scenario-threejs-expert/scripts/tj_lib.mjs', import.meta.url);
const L = await import(LIB).catch(() => { console.error('This script needs the skill scenario-threejs-expert next to scenario-threejs-vfx, or TJ_LIB=/path/tj_lib.mjs.'); process.exit(2); });
const argv = process.argv.slice(2), what = argv[0], opt = (k, d) => { const i = argv.indexOf('--' + k); return i < 0 ? d : argv[i + 1]; }, all = (k) => argv.flatMap((a, i) => (a === '--' + k ? [argv[i + 1]] : []));
if (!what || what.startsWith('--')) { console.error('usage: node fx_read.mjs PAGE --at 0,.05,.1,.2,.4 [--event impact] [--out DIR] [--root DIR] [--backend webgpu|webgl] [--param k=v] [--min 12] [--overdraw]'); process.exit(1); }
const min = +opt('min', 12), out = opt('out'), b = await L.browser(), t = await L.target(what, { root: opt('root') });

// In the page of the judge: three pictures in, numbers out. Lab of the final picture, patches 3 to 7 px each side of the outline.
async function judge([maskUrl, bareUrl, fullUrl, min]) {
  const px = async (u) => { const i = new Image(); i.src = u; await i.decode(); const c = new OffscreenCanvas(i.width, i.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0); return x.getImageData(0, 0, i.width, i.height); };
  const lin = Float32Array.from({ length: 256 }, (_, i) => ((i /= 255) <= .04045 ? i / 12.92 : ((i + .055) / 1.055) ** 2.4)), f = (v) => (v > .008856 ? Math.cbrt(v) : 7.787 * v + 16 / 116);
  const lab = ({ data: d }) => { const n = d.length / 4, q = [new Float32Array(n), new Float32Array(n), new Float32Array(n)]; for (let i = 0; i < n; i++) { const r = lin[d[i * 4]], g = lin[d[i * 4 + 1]], b = lin[d[i * 4 + 2]], x = f((.4124 * r + .3576 * g + .1805 * b) / .9505), y = f(.2126 * r + .7152 * g + .0722 * b), z = f((.0193 * r + .1192 * g + .9505 * b) / 1.089); q[0][i] = 116 * y - 16; q[1][i] = 500 * (x - y); q[2][i] = 200 * (y - z); } return q; };
  const M = await px(maskUrl), w = M.width, h = M.height, m = new Uint8Array(w * h), bare = lab(await px(bareUrl)), full = lab(await px(fullUrl)); let area = 0; for (let i = 0; i < m.length; i++) area += m[i] = M.data[i * 4] > 127 ? 1 : 0;
  const pts = []; let k = 0;
  for (let y = 9; y < h - 9; y++) for (let x = 9; x < w - 9; x++) { const i = y * w + x; if (!m[i] || (m[i - 1] && m[i + 1] && m[i - w] && m[i + w]) || k++ % 3) continue;
    let gx = 0, gy = 0; for (let v = -4; v <= 4; v++) for (let u = -4; u <= 4; u++) if (m[i + v * w + u]) { gx += u; gy += v; } const l = Math.hypot(gx, gy); if (l < 8) continue; gx /= l; gy /= l; const a = [], o = [];
    for (const q of [3, 5, 7]) { const p = Math.round(y + gy * q) * w + Math.round(x + gx * q), r = Math.round(y - gy * q) * w + Math.round(x - gx * q); if (m[p]) a.push(p); if (!m[r]) o.push(r); } if (a.length && o.length) pts.push([a, o]); }
  const mean = (F, s) => s.reduce((t, i) => t + F[i], 0) / s.length, dE = (q, [a, o]) => Math.hypot(...q.map((F) => mean(F, a) - mean(F, o)));
  let seen = 0, kept = 0; for (const p of pts) if (dE(bare, p) >= min) { seen++; if (dE(full, p) >= min) kept++; }
  let n = 0, sum = 0, white = 0, over = 0, burnt = 0; for (let i = 0; i < m.length; i++) { if (m[i] && full[0][i] > 97) burnt++; const d = Math.hypot(...full.map((F, c) => F[i] - bare[c][i])); if (d < 6) continue; n++; sum += d; if (full[0][i] > 97) white++; if (m[i]) over++; }
  return { outline: pts.length, seen, bare: pts.length ? seen / pts.length : 0, kept: seen ? kept / seen : 0, covers: area ? over / area : 0, burnt: area ? burnt / area : 0, screen: n / m.length, contrast: n ? sum / n : 0, white: n ? white / n : 0 };
}
let code = 0;
try {
  const params = Object.fromEntries(all('param').map((p) => p.split(/=(.*)/s).slice(0, 2))), pg = await L.openPage(b, t.url, { profile: opt('profile', 'shot'), backend: opt('backend', 'auto'), params }); await L.ready(pg);
  const has = await pg.page.evaluate(() => ({ seek: !!window.__TJ_APP?.seek, fx: ['show', 'mask'].every((k) => window.__TJ_APP?.fx?.[k]), events: window.__TJ_APP?.events || {} })); if (!has.seek || !has.fx) throw new Error('the page must expose __TJ_APP.seek( t ) and __TJ_APP.fx.show( on ), mask(): see references/check.md');
  const event = opt('event'); if (event && !(event in has.events)) throw new Error(`no event "${event}": ${Object.keys(has.events).join(', ')}`);
  const t0 = event ? has.events[event] : 0, times = opt('at', '0').split(',').map(Number), rows = [], j = await b.newPage(), shot = async () => 'data:image/png;base64,' + (await pg.page.screenshot()).toString('base64');
  for (const dt of times) { const at = t0 + dt, run = (on) => pg.page.evaluate(async ([t, on]) => { __TJ_APP.fx.show(on); await __TJ_APP.seek(t); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); }, [at, on]);
    await run(false); const bare = await shot(); await pg.page.evaluate(async () => { __TJ_APP.fx.mask(); await new Promise((r) => requestAnimationFrame(r)); }); const mask = await shot(); await run(true); const full = await shot(), r = { at: dt, ...(await j.evaluate(judge, [mask, bare, full, min])) };
    if (argv.includes('--overdraw')) r.layers = await pg.page.evaluate(() => __TJ_APP.fx.overdraw()); rows.push(r);
    if (out) { fs.mkdirSync(out, { recursive: true }); for (const [k, u] of Object.entries({ mask, bare, full })) { const f = path.join(out, `${event || 't'}_${dt}_${k}.png`); if (!fs.existsSync(f)) fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); } } }
  const pc = (v) => (v * 100).toFixed(0).padStart(4) + '%', fail = []; console.log('   time  kept  covers  burnt  screen  contrast  white' + (rows[0].layers ? '  layers mean/worst' : ''));
  for (const r of rows) console.log(r.at.toFixed(3).padStart(7), pc(r.kept), ' ' + pc(r.covers), ' ' + pc(r.burnt), ' ' + pc(r.screen), r.contrast.toFixed(0).padStart(8), ' ' + pc(r.white), r.layers ? `   ${r.layers.mean} / ${r.layers.max}` : '');
  const at = (l) => l.map((r) => r.at).join(', ') + ' s', lost = rows.filter((r) => r.outline < 20), blank = rows.filter((r) => r.outline >= 20 && r.seen < 20); // a time without a measure is an error, never a pass
  if (lost.length) throw new Error(`the target was not found in the mask at ${at(lost)}: is it on screen, and does fx.mask() draw it in white?`);
  if (blank.length) throw new Error(`without any effect the target does not separate from the set at ${at(blank)}, so nothing can be compared. Fix the light or the set first`);
  if (rows[0].bare < .6) console.log(`note: without any effect only ${pc(rows[0].bare).trim()} of the outline separates from the set. Fix the light or the set first`);
  let from = null; for (const r of rows) { if (r.kept < .5) { from ??= r.at; if (r.at - from > .05) { fail.push(`under 50% from ${from} to ${r.at} s`); from = 1e9; } } else from = null; if (event && r.at >= .1 && r.kept < .7) fail.push(`${pc(r.kept).trim()} at +${r.at} s, 70% wanted`); }
  if (pg.log.errors.length) fail.push('page error: ' + pg.log.errors[0].slice(0, 160)); console.log(fail.length ? 'FAIL ' + [...new Set(fail)].join('; ') : 'PASS'); code = fail.length ? 1 : 0;
} catch (e) { console.error('ERROR ' + (e.message || e)); code = 2; }
await b.close(); t.close(); process.exit(code);
