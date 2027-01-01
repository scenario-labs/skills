#!/usr/bin/env node
// first-visit.mjs PAGE [--root DIR] [--param k=v] [--profile desktop] [--size 1920x1080] [--backend webgl] [--repeats 2] [--max 50]
// The freeze a first visitor gets. A fresh browser is not a first visit: compiled shaders are also kept below the browser, so the second
// test of a page on one machine hides the freeze. Here every fragment shader gets one more instruction with a random constant. No cache has
// seen it, the picture stays the same. Prints each run with new shaders next to the same run with known ones. Exit code 2: a freeze above --max.
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), lib = process.env.TJ_LIB || path.resolve(here, '../../scenario-threejs-expert/scripts/tj_lib.mjs');
if (!fs.existsSync(lib)) { console.error(`toolkit not found: ${lib}. Install scenario-threejs-expert, or set TJ_LIB`); process.exit(1); }
const L = await import(pathToFileURL(lib)), argv = process.argv.slice(2), opt = {}, params = {}; let page = null;
for (let i = 0; i < argv.length; i++) { const a = argv[i]; if (a === '--param') { const [k, ...v] = argv[++i].split('='); params[k] = v.join('='); } else if (a.startsWith('--')) opt[a.slice(2)] = argv[++i]; else page = a; }
if (!page) { console.error('usage: first-visit.mjs PAGE [--root DIR] [--param k=v] [--profile NAME] [--size WxH] [--backend webgl] [--repeats N] [--max MS]'); process.exit(1); }

function newShaders(salt) {                                     // runs in the page, before its scripts
  window.__newShaders = 0;
  const line = (target) => `\n${target} += ${target} < -${salt.toFixed(3)} ? 1.0 : 0.0;\n`, P = window.WebGL2RenderingContext && WebGL2RenderingContext.prototype;
  if (P) {
    const own = P.shaderSource;
    P.shaderSource = function (shader, src) {                   // GLSL: before the last brace, main() comes last in three.js
      const out = src.match(/layout\s*\(\s*location\s*=\s*0\s*\)\s*out\s+(?:highp\s+)?vec4\s+(\w+)\s*;/), end = src.lastIndexOf('}');
      if (out && end > 0) { src = src.slice(0, end) + line(`${out[1]}.r`) + src.slice(end); window.__newShaders++; }
      return own.call(this, shader, src);
    };
  }
  if (window.GPUDevice) {
    const own = GPUDevice.prototype.createShaderModule;
    GPUDevice.prototype.createShaderModule = function (d) {     // WGSL: before `return output;` of the fragment stage
      const out = d.code.includes('@fragment') && d.code.match(/@location\(\s*0\s*\)\s*(\w+)\s*:\s*vec4/), end = d.code.lastIndexOf('return output;');
      if (!out || end < 0 || !/var<private>\s+output/.test(d.code)) return own.call(this, d);
      window.__newShaders++; const t = `output.${out[1]}.r`;
      return own.call(this, { ...d, code: `${d.code.slice(0, end)}${t} += select( 0.0, 1.0, ${t} < -${salt.toFixed(3)} );\n\t${d.code.slice(end)}` });
    };
  }
}

let failed = null; const target = await L.target(page, opt), rows = [], [width, height] = (opt.size || '').split('x').map(Number), url = new URL(target.url);
for (const [k, v] of Object.entries(params)) url.searchParams.set(k, v);
for (let k = 0; k < Number(opt.repeats || 2); k++) for (const fresh of [true, false]) {
  if (failed) break;
  const browser = await L.browser(opt); try {
    const pg = await L.openPage(browser, 'about:blank', { profile: opt.profile || 'desktop', throttle: true, backend: opt.backend, ...(width ? { size: { width, height } } : {}) });
    if (fresh) await pg.page.addInitScript(newShaders, 1000 + Math.random() * 1e6);
    const t0 = Date.now(); await pg.page.goto(url.href); const st = await L.ready(pg, { timeout: 180000 }), readyMs = Date.now() - t0;
    if (st.how === 'rejected' || st.how === 'timeout') { failed = st.readyError ? `the page failed to load: ${st.readyError}` : 'the page is not ready after 180 s. Set window.__TJ_APP.ready to true, or to a promise, when it is'; continue; }
    await pg.page.waitForTimeout(500);
    const r = await pg.page.evaluate(async () => { const J = window.__TJ, turn = await J.turn(), show = await J.reveal(); return { worstFrameOfFirstTurnMs: turn.firstTurnWorstMs, secondTurnMs: turn.secondTurnWorstMs, revealMs: show ? show.hitchMs : 0, shaders: window.__newShaders || 0 }; });
    const { shaders: renewed, ...rest } = r; rows.push({ shaders: fresh ? 'new' : 'known', readyMs, ...rest, ...(fresh ? { newShaders: renewed } : {}) });
  } finally { await browser.close(); }
}
target.close(); if (failed) { console.error(`first-visit: ${failed}`); process.exit(1); }
const first = rows.filter((r) => r.shaders === 'new'), best = (key) => Math.min(...first.map((r) => r[key]));
const freezeMs = Math.min(...first.map((r) => Math.max(0, r.worstFrameOfFirstTurnMs - r.secondTurnMs, r.revealMs)));   // each visit on its own: the best parts of two visits are no visit
const out = { page, freezeMs: Math.round(freezeMs * 10) / 10, readyMs: best('readyMs'), runs: rows, gate: { pass: freezeMs <= Number(opt.max || 50), failed: freezeMs > Number(opt.max || 50) ? [`a first visitor waits ${Math.round(freezeMs)} ms in one frame: see references/warm-up.md`] : [] } };
if (rows.some((r) => r.shaders === 'new' && !r.newShaders)) out.gate = { pass: false, failed: ['no shader could be renewed on this page: the result is not a first visit'] };
console.log(JSON.stringify(out, null, 1)); process.exit(out.gate.pass ? 0 : 2);
