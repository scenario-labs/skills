#!/usr/bin/env node
// limit.mjs PAGE [--root DIR] [--param k=v] [--profile desktop] [--size 1920x1080] [--backend webgl] [--tries 5]
// Names what limits a frame with four tests taken in turns inside one page, so that a busy machine disturbs them all alike:
// the full frame, half the pixels each way, the same triangles with a plain material, the same draws with one triangle each.
// Needs the toolkit of scenario-threejs-expert next to this skill (or TJ_LIB = path of its tj_lib.mjs), and Playwright as described there.
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), lib = process.env.TJ_LIB || path.resolve(here, '../../scenario-threejs-expert/scripts/tj_lib.mjs');
if (!fs.existsSync(lib)) { console.error(`toolkit not found: ${lib}. Install scenario-threejs-expert, or set TJ_LIB`); process.exit(1); }
const L = await import(pathToFileURL(lib)), argv = process.argv.slice(2), opt = {}, params = {}; let page = null;
for (let i = 0; i < argv.length; i++) { const a = argv[i]; if (a === '--param') { const [k, ...v] = argv[++i].split('='); params[k] = v.join('='); } else if (a.startsWith('--')) opt[a.slice(2)] = argv[++i]; else page = a; }
if (!page) { console.error('usage: limit.mjs PAGE [--root DIR] [--param k=v] [--profile NAME] [--size WxH] [--backend webgl] [--tries N]'); process.exit(1); }

const target = await L.target(page, opt), browser = await L.browser(opt); let out;
try {
  const [width, height] = (opt.size || '').split('x').map(Number), pg = await L.openPage(browser, target.url, { params, profile: opt.profile || 'desktop', throttle: true, ...(width ? { size: { width, height } } : {}), backend: opt.backend });
  const st = await L.ready(pg, { timeout: 120000 }); if (st.how === 'rejected' || st.how === 'timeout') throw new Error(st.readyError ? `the page failed to load: ${st.readyError}` : 'the page is not ready after 120 s. Set window.__TJ_APP.ready to true, or to a promise, when it is');
  await pg.page.waitForTimeout(500);
  out = await pg.page.evaluate(async (tries) => {
    const J = window.__TJ, { renderer, scene } = J.S.main, ratio = renderer.getPixelRatio(), t = { full: [], half: [], plain: [], one: [] }, one = async () => (await J.steady(1, 12)).best;
    // a plain material: from the page's own three, or from a material of the scene. Neither: switch the lights off instead
    let Basic = null; try { Basic = (await import('three')).MeshBasicMaterial; } catch { scene.traverse((o) => { for (const m of [].concat(o.material || [])) if (m.isMeshBasicMaterial && !m.isNodeMaterial) Basic = m.constructor; }); }
    const flat = Basic && new Basic({ color: 0x777777 }), lights = []; scene.traverse((o) => { if (o.isLight && o.visible) lights.push(o); });
    const plain = (on) => { if (flat) scene.overrideMaterial = on ? flat : null; else lights.forEach((l) => { l.visible = !on; }); };
    const ranges = new Map(); scene.traverse(({ geometry: g }) => { if (g && !ranges.has(g)) ranges.set(g, { ...g.drawRange, groups: g.groups.map((x) => [x, x.start, x.count]) }); });
    // same draws, one triangle each: with several materials, every group that was drawn keeps its own draw
    const single = (on) => ranges.forEach((r, g) => { for (const [x, start, count] of r.groups) { const drawn = Math.min(start + count, r.start + r.count) >= Math.max(start, r.start); x.start = !on ? start : drawn ? 0 : Infinity; x.count = on ? 3 : count; } g.setDrawRange(on ? 0 : r.start, on ? 3 : r.count); });
    const cost = await J.cost(12);
    for (let k = 0; k < tries; k++) {
      t.full.push(await one());
      renderer.setPixelRatio(ratio / 2); await one(); t.half.push(await one()); renderer.setPixelRatio(ratio);
      plain(true); await one(); t.plain.push(await one()); plain(false); await one();
      single(true); await one(); t.one.push(await one()); single(false); await one();
    }
    const best = Object.fromEntries(Object.entries(t).map(([k, v]) => [k, Math.round(Math.min(...v) * 100) / 100])), f = best.full, busy = f > 2 && Math.max(...t.full) > f * 1.5;
    const limit = f < 3 ? 'nothing (under 3 ms)' : cost.cpuMs >= f * 0.7 ? (cost.renderMs > cost.cpuMs / 2 ? 'main thread, inside render(): too many separate objects' : 'main thread, the page\'s own code')
      : best.half < f * 0.6 ? `gpu: pixels${best.plain < best.half * 0.3 ? ', and mostly their shading (lights, material features)' : ''}` : best.plain < f * 0.6 ? 'gpu: shading on small triangles (lights, material features)' : best.one < f * 0.6 ? 'gpu: vertices' : 'submission: draw calls, state changes, uploads';
    return { limit: busy ? `not reliable, the tries differ by more than half. Best guess: ${limit}` : limit, busyMachine: busy, fullMs: f, halfResolutionMs: best.half, plainMaterialMs: best.plain, plainBy: flat ? 'unlit material' : 'lights off', oneTriangleMs: best.one, cpuMs: cost.cpuMs, appMs: cost.appMs, renderMs: cost.renderMs, tries: t.full.map((x) => Math.round(x * 100) / 100), drawCalls: cost.drawCalls, triangles: cost.triangles };
  }, Number(opt.tries || 5));
} catch (e) { console.error(`limit: ${String(e.message || e).split('\n')[0]}`); } finally { await browser.close(); target.close(); }
if (!out) process.exit(1);
console.log(JSON.stringify(out, null, 1)); process.exit(out.busyMachine ? 3 : 0);
