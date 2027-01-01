#!/usr/bin/env node
// tj.mjs: serve, capture, measure, audit and compare any three.js page in the installed Chrome.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import * as L from './tj_lib.mjs';
import { lint } from './tj_lint.mjs';

const HELP = `node tj.mjs <command>
  doctor                              Chrome, Playwright, WebGPU and WebGL 2 on this machine
  serve   DIR [--port N] [--isolate]  static server (correct MIME types, no cache)
  capture PAGE --out DIR              stills from fixed cameras at fixed times, checked, with a contact sheet
          [--cameras FILE.json | --orbit N | --focus NAME] [--at 0,1.5] [--event NAME: --at counts from __TJ_APP.events.NAME] [--settle N] [--seed N] [--size WxH] [--ref IMAGE]
          [--ends] then zoom out and drag the camera to every limit, as a visitor does: the corners of its reach, or 8 pictures around when nothing stops it
  measure PAGE [--profiles desktop,laptop,phone] [--seconds N] [--budget FILE.json] [--out FILE.json]
          [--loss] take the WebGL context away and give it back  [--cycles N] leak test through __TJ_APP.unmount() and mount()
          [--toggle NAME] cost of one named object: the frame with and without it, in turns
  audit   PAGE                        scene facts and findings (color space, instancing, shadows, depth, textures)
  flicker PAGE --out DIR [--frames 12] [--drift 0.002]   shimmer, crawl and z-fighting under a slow camera drift (radians per frame; fine grain such as a rug or cloth: 0.0002)
  backends PAGE --out DIR             the same still on WebGPU and on the WebGL 2 fallback, with the difference
  offline FILE.html [--absent WORD,WORD] [--out DIR]   opens the file from the disk with the network cut, as a person does
  seek    PAGE --at 0,2.5,7 --out DIR the same times rendered in order and out of order must give the same picture (films)
  lint    DIR|FILE [--three DIR]      outdated and silent API in the source, no browser needed
  compare REFERENCE CAPTURE --out FILE.png
  sheet   OUT.png IMAGE...            labeled contact sheet
Shared: --backend auto|webgl (webgl hides WebGPU so WebGPURenderer uses its fallback), --root DIR (server root), --param k=v,
        --headed, --dpr N, --profile NAME, --timeout SECONDS (first draw), --limit SECONDS (whole command, 240). PAGE is a URL, an .html file or a folder. Every command prints JSON; exit code 2 = a gate failed.`;

const argv = process.argv.slice(2), cmd = argv[0], pos = [], opt = { param: [] };
for (let i = 1; i < argv.length; i++) { const a = argv[i]; if (!a.startsWith('--')) { pos.push(a); continue; } const k = a.slice(2); if (['headed', 'isolate', 'moving', 'loss', 'ends'].includes(k)) opt[k] = true; else if (k === 'param') opt.param.push(argv[++i]); else opt[k] = argv[++i]; }
const KNOWN = [...new Set([...HELP.matchAll(/--([a-z][a-z0-9]*)/g)].map((m) => m[1])), 'moving', 'max'], odd = Object.keys(opt).filter((k) => !KNOWN.includes(k));
if (odd.length) { console.error(`unknown option --${odd.join(', --')}. Known: ${KNOWN.map((k) => '--' + k).join(' ')}`); process.exit(1); }
const num = (v, d) => (v === undefined ? d : Number(v)), list = (v, d) => (v === undefined ? d : v.split(',')), print = (o) => console.log(JSON.stringify(o, null, 1));
const params = Object.fromEntries(opt.param.map((p) => [p.slice(0, p.indexOf('=')), p.slice(p.indexOf('=') + 1)]));
const size = opt.size ? { width: +opt.size.split('x')[0], height: +opt.size.split('x')[1] } : undefined;
const free = (f) => { let o = f, i = 2; const e = path.extname(f); while (fs.existsSync(o)) o = f.slice(0, f.length - e.length) + `-${i++}` + e; return o; };
const need = (n, what) => { if (pos.length < n) { console.error(`${cmd}: missing ${what}\n\n${HELP}`); process.exit(1); } };

const unready = new Set();
async function open(b, t, o) {
  const pg = await L.openPage(b, t.url, { backend: opt.backend || 'auto', params, ...o }); const st = await L.ready(pg, { timeout: num(opt.timeout, 60) * 1000 });
  if (st.how === 'timeout' && !st.frames) { const e = pg.log.errors.slice(0, 5); await pg.close(); throw new Error(`nothing was drawn in ${num(opt.timeout, 60)} s. Console: ${e.join(' | ') || 'no error'}. Failed requests: ${pg.log.failed.slice(0, 3).join(' | ') || 'none'}`); }
  if (st.how === 'timeout') unready.add(`not ready after ${num(opt.timeout, 60)} s: the result shows an unfinished page`); if (st.how === 'rejected') unready.add(`the page failed to load: ${st.readyError}`);
  return { pg, st };
}
function orbitViews(b, n, fov = 35, aspect = 16 / 9) {
  const [x, y, z] = b.center, half = Math.min(fov, 2 * Math.atan(Math.tan((fov * Math.PI) / 360) * aspect) * 180 / Math.PI) * Math.PI / 360, d = (b.radius / Math.sin(half)) * 1.02, at = (az, el) => ({ position: [x + d * Math.sin(az) * Math.cos(el), y + d * Math.sin(el), z + d * Math.cos(az) * Math.cos(el)], target: [x, y, z], fov });
  const v = { front: at(0, 0.06), right: at(Math.PI / 2, 0.06), back: at(Math.PI, 0.06), left: at(-Math.PI / 2, 0.06), threequarter: at(Math.PI / 5, 0.38), low: at(-Math.PI / 5, -0.12), top: at(0.001, 1.5), rear34: at(Math.PI * 1.2, 0.35) }; return Object.fromEntries(Object.entries(v).slice(0, n));
}
// Where a visitor can take the camera, with the real mouse: zoomed out, then dragged until it stops. shot(name) takes the picture. Returns the turn on each side in degrees, 360 when nothing stops it
async function dragToEnds(pg, vp, shot) {
  const E = (f, a) => pg.page.evaluate(f, a), m = pg.page.mouse, go = (n) => E((k) => window.__TJ.step(k), n), deg = (x) => Math.round(x * 180 / Math.PI); await E(() => window.__TJ.view(null)); await go(2);
  const at = await E(([w, h]) => { const c = window.__TJ.S.main.renderer.domElement, k = [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8]; for (const y of k) for (const x of k) if (document.elementFromPoint(w * x, h * y) === c) return [w * x, h * y]; return [w / 2, h / 2]; }, [vp.width, vp.height]); // a place that no panel covers
  const eye = async () => { const { position: p, direction: d } = await E(() => window.__TJ.camera()); return { p, az: Math.atan2(-d[0], -d[2]), el: Math.asin(Math.max(-1, Math.min(1, -d[1]))) }; }, room = Math.min(at[0], vp.width - at[0]) * 0.9, tall = Math.min(at[1], vp.height - at[1]) * 0.9;
  const drag = async (x, y) => { const a = await eye(); await m.move(...at); await m.down(); await m.move(at[0] + x, at[1] + y, { steps: 4 }); await m.up(); let b = a; for (let i = 0; i < 12; i++) { await go(10); const c = await eye(), still = Math.hypot(...c.p.map((v, k) => v - b.p[k])) < 1e-3 * Math.hypot(...c.p); b = c; if (i && still) break; } let d = b.az - a.az; d -= 2 * Math.PI * Math.round(d / (2 * Math.PI)); return { az: d, el: b.el - a.el }; };
  const push = async (x, y) => { let sum = 0; for (let i = 0; i < 60; i++) { const d = await drag(x, y), v = x ? d.az : d.el; sum += v; if (Math.abs(v) < 0.01 || Math.abs(sum) >= 2 * Math.PI) break; } return sum; }; // until it stops, or once around
  const dx = Math.min(room, vp.height / 8), dy = Math.min(tall, vp.height / 8); await shot('ends_opening'); await m.move(...at); for (let i = 0; i < 10; i++) { await m.wheel(0, 100); await go(2); } await go(30); await E(() => scrollTo(0, 0));
  const first = await push(dx, 0); if (Math.abs(first) < 0.01) { const back = await push(-dx, 0); if (Math.abs(back) < 0.01) { const up = await push(0, dy); if (up) await shot('end_high'); const down = await push(0, -dy); if (down) await shot('end_low'); const tilt = Math.max(Math.abs(up), Math.abs(down)); return tilt < 0.01 ? null : { turn: 0, tilt: deg(tilt) }; } } // the camera only tilts
  if (Math.abs(first) >= 2 * Math.PI) { for (let i = 0; i < 8; i++) { await shot(`around_${i * 45}`); let t = 0; for (let k = 0; k < 20 && t < 0.72; k++) t += Math.abs((await drag(dx, 0)).az); } await push(0, dy); await shot('end_high'); await push(0, -dy); await shot('end_low'); return { turn: 360 }; }
  await push(0, dy); await shot('end_left_high'); await push(0, -dy); await shot('end_left_low'); const turn = await push(-dx, 0); await shot('end_right_low'); await push(0, dy); await shot('end_right_high'); return { turn: deg(Math.abs(turn)) };
}
const gate = (o, checks) => { checks = [...unready, ...checks]; o.gate = { pass: checks.length === 0, failed: checks }; return o; };

const run = {
  async doctor() {
    const b = await L.browser(opt), out = { node: process.version, platform: process.platform, chrome: b.version() }; const s = await L.serve(L.HERE), p = await b.newPage(); await p.goto(s.url + 'tj_probe.js');
    Object.assign(out, await p.evaluate(async () => { const gl = document.createElement('canvas').getContext('webgl2'), e = gl && gl.getExtension('WEBGL_debug_renderer_info'), a = navigator.gpu && (await navigator.gpu.requestAdapter()); return { webgl2: gl ? gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER) : null, webglTimer: !!(gl && gl.getExtension('EXT_disjoint_timer_query_webgl2')), webgpu: a ? { vendor: a.info.vendor, architecture: a.info.architecture, fallback: a.info.isFallbackAdapter, timestamps: a.features.has('timestamp-query') } : null }; }));
    out.software = /swiftshader|llvmpipe|software/i.test(out.webgl2 || '') || !!(out.webgpu && out.webgpu.fallback); if (out.software) out.note = 'software rendering: pictures are usable, timings are not'; await b.close(); s.close(); print(out); return 0;
  },
  async serve() { need(1, 'DIR'); const s = await L.serve(pos[0], { port: num(opt.port, 5173), isolate: opt.isolate }); console.log(s.url); return new Promise(() => {}); },
  async capture() {
    need(1, 'PAGE'); const dir = path.resolve(opt.out || 'captures'); fs.mkdirSync(dir, { recursive: true }); const b = await L.browser(opt), t = await L.target(pos[0], opt), out = { page: pos[0], shots: [] };
    try {
      const { pg, st } = await open(b, t, { profile: opt.profile || 'shot', size, dpr: opt.dpr && +opt.dpr, hold: true, seed: num(opt.seed, 1) }); Object.assign(out, { three: st.revisions, backend: st.backend, ready: st.how });
      let views = { app: null }; const vp = pg.page.viewportSize();
      if (opt.cameras) views = JSON.parse(fs.readFileSync(opt.cameras, 'utf8')); else if (opt.orbit || opt.focus) { const bo = await pg.page.evaluate((n) => window.__TJ.bounds(n), opt.focus || null); if (!bo) throw new Error('no bounds: check --focus NAME'); out.bounds = bo; views = orbitViews(bo, num(opt.orbit, 6), 35, vp.width / vp.height); } else if (st.cameras && st.cameras.length) views = { app: null, ...Object.fromEntries(st.cameras.map((n) => [n, { named: n }])) }; // kept in the page: a camera may be a function
      if (!Object.keys(views).length) throw new Error(opt.cameras ? `no camera in ${opt.cameras}: { "hero": { "position": [x, y, z], "target": [x, y, z], "fov": 35 } }` : 'no view to capture: --orbit takes 1 to 8');
      let now = 0, from = 0; if (opt.event) { from = await pg.page.evaluate((n) => { const e = window.__TJ_APP && window.__TJ_APP.events; return e ? e[n] : undefined; }, opt.event); if (!Number.isFinite(from)) throw new Error(`no event ${opt.event}: set window.__TJ_APP.events = { ${opt.event}: seconds }`); out.event = { name: opt.event, at: from }; }
      const times = list(opt.at, ['0']).map(Number); if (!st.hasSeek && times.some((x, i) => i && x < times[i - 1])) throw new Error('--at goes back in time and this page only runs forward: give the times in rising order, or set window.__TJ_APP.seek');
      for (const rel of times) {
        const at = Math.max(0, +(from + rel).toFixed(4));
        if (st.hasSeek) await pg.page.evaluate((x) => window.__TJ.seek(x), at); else if (at > now) await pg.page.evaluate((n) => window.__TJ.step(n), Math.round((at - now) * 60)); now = at;
        for (const [name, v] of Object.entries(views)) {
          await pg.page.evaluate(async (x) => { if (!x || !x.named) return window.__TJ.view(x); const c = window.__TJ_APP.cameras[x.named]; if (typeof c !== 'function') return window.__TJ.view(c); window.__TJ.view(null); const r = await c(); if (r && r.position) window.__TJ.view(r); }, v); await pg.page.evaluate((n) => window.__TJ.step(n, 0.001), num(opt.settle, 12)); // a function moves the camera itself, or returns { position, target, fov }
          const f = free(path.join(dir, `${name}${times.length > 1 ? `_t${at}` : ''}.png`)); await L.shoot(pg.page, f); out.shots.push({ view: name, at, file: f, camera: await pg.page.evaluate(() => window.__TJ.camera()) });
        }
      }
      if (opt.ends) { const { pg: p } = await open(b, t, { profile: opt.profile || 'shot', size, dpr: opt.dpr && +opt.dpr, hold: true, seed: num(opt.seed, 1) }); /* a fresh page: the visitor starts from the opening view */ await p.page.addStyleTag({ content: 'body *{visibility:hidden!important}canvas{visibility:visible!important}' });
        out.ends = await dragToEnds(p, vp, async (name) => { const f = free(path.join(dir, `${name}.png`)); await L.shoot(p.page, f); out.shots.push({ view: name, at: 0, file: f, camera: await p.page.evaluate(() => window.__TJ.camera()) }); }); pg.log.errors.push(...p.log.errors.filter((e) => !pg.log.errors.includes(e))); await p.close(); }
      const stats = await L.imageStats(b, out.shots.map((s) => s.file)); out.shots.forEach((s, i) => { const { file, ...r } = stats[i]; Object.assign(s, { image: r }); });
      if (out.shots.length > 1) out.sheet = await L.sheet(b, free(path.join(dir, 'sheet.png')), out.shots.map((s) => ({ file: s.file, label: `${s.view} t=${s.at}` })));
      if (opt.ref) out.compare = { file: free(path.join(dir, 'compare.png')), ...(await L.compare(b, opt.ref, out.shots[0].file, free(path.join(dir, 'compare.png')))) };
      out.console = { errors: pg.log.errors, warnings: [...new Set(pg.log.warnings)].slice(0, 10), failed: pg.log.failed }; await pg.close();
      const bad = []; out.shots.forEach((s) => s.image.flags.filter((f) => /blank|near-|magenta/.test(f)).forEach((f) => bad.push(`${s.view}: ${f}`))); const seen = new Map(); for (const s of out.shots) { if (s.view === 'app' || /^(ends?|around)_/.test(s.view) || !s.camera) continue; /* a camera that only turns has its high and low ends in one place */ const k = JSON.stringify([s.at, s.camera], (_, v) => (typeof v === 'number' ? Math.round(v * 1e4) : v)), o = seen.get(k); if (o) bad.push(`${s.view} is the same camera as ${o}`); else seen.set(k, s.view); }
      if (opt.ends) { if (!out.ends) bad.push('--ends: a drag does not move the camera'); const o = out.shots.find((s) => s.view === 'ends_opening'); for (const s of out.shots) if (/^(end|around)_/.test(s.view) && s.image.detail < 0.3 * o.image.detail) bad.push(`${s.view}: almost nothing is left in the picture (${Math.round(100 * s.image.detail / o.image.detail)} % of the detail of the opening view). The camera stands against a wall or behind it: limit the orbit`); }
      if (out.console.errors.length) bad.push(`${out.console.errors.length} console errors`); if (out.console.failed.length) bad.push(`${out.console.failed.length} failed requests`); print(gate(out, bad)); return bad.length || unready.size ? 2 : 0;
    } finally { await b.close(); t.close(); }
  },
  async measure() {
    need(1, 'PAGE');
    const t = await L.target(pos[0], opt), bad = [], doubt = [], budget = opt.budget ? JSON.parse(fs.readFileSync(opt.budget, 'utf8')) : {};
    const out = { page: pos[0], date: new Date().toISOString().slice(0, 10), mode: opt.headed ? 'headed' : 'headless (display capped near 60 fps)', runs: [] };
    const mb = (x) => (x ? +(x / 1048576).toFixed(1) : null);
    try {
      for (const profile of list(opt.profiles, ['desktop', 'phone'])) {
        // a browser of its own: the second run in one browser reuses compiled programs and hides the first-use stalls
        const b = await L.browser(opt), fail = (m) => bad.push(`${profile}: ${m}`);
        try {
          const { pg, st } = await open(b, t, { profile, throttle: true, size, dpr: opt.dpr && +opt.dpr }), E = (f, a) => pg.page.evaluate(f, a);
          const r = { profile, backend: st.backend, three: st.revisions, cpuSlowdown: L.PROFILES[profile].cpu }, bytes = Object.entries(pg.log.bytes);
          r.load = {
            firstDrawMs: Math.round(await E(() => window.__TJ.firstDraw())), firstPictureMs: await E(() => window.__TJ.firstPicture()), readyMs: Math.round(await E(() => performance.now())), ready: st.how, ...(await E(() => window.__TJ.vitals())),
            transferMB: +(bytes.reduce((x, [, v]) => x + v, 0) / 1048576).toFixed(2), byType: Object.fromEntries(bytes.map(([k, v]) => [k, +(v / 1048576).toFixed(2)])), requests: pg.log.requests, external: [...new Set(pg.log.external)].slice(0, 5), externalCount: new Set(pg.log.external).size, // five examples, and the full count
          };
          r.start = await E(() => window.__TJ.paced()); await E(() => window.__TJ.clear());
          const h0 = await E(() => window.__TJ.memory()), idle = num(opt.seconds, 4) * 500; await pg.page.waitForTimeout(idle); const hm = await E(() => window.__TJ.memory()); await pg.page.waitForTimeout(idle);
          r.paced = await E(() => window.__TJ.paced()); const h1 = await E(() => window.__TJ.memory());
          r.frame = await E(() => window.__TJ.cost()); r.turn = await E(() => window.__TJ.turn()); r.reveal = await E(() => window.__TJ.reveal());
          if (opt.cycles) { r.cycles = await E((n) => window.__TJ.cycles(n), num(opt.cycles, 5)); if (!r.cycles) fail('--cycles needs window.__TJ_APP.mount and unmount'); else { const c = r.cycles, up = Object.entries(c.grew).filter(([, v]) => v > 0), left = c.renderersMade - c.renderersDisposed; if (up.length) fail(`leak: ${up.map(([k, v]) => (k === 'total' ? `${v} bytes` : `${v} ${k}`)).join(', ')} stay after ${c.cycles} returns`); if (left > 0) fail(`leak: ${c.renderersMade} renderers made and ${c.renderersDisposed} disposed in ${c.cycles} returns`); } }
          if (r.frame.bound === 'to separate') {
            // by elimination: half the pixels each way, then the same calls with one triangle each. What moves the time is what limits the frame
            const base = opt.dpr ? +opt.dpr : L.PROFILES[profile].deviceScaleFactor || 1, half = await open(b, t, { profile, throttle: true, size, dpr: base / 2 });
            const area = () => { const c = window.__TJ.S.main.renderer.domElement; return c.width * c.height; }, small = await half.pg.page.evaluate(async () => { await window.__TJ.cost(8); return (await window.__TJ.steady(3)).best; }), px = await half.pg.page.evaluate(area); await half.pg.close();
            const s = r.frame.sustainedMs, own = px > (await E(area)) * 0.6, reduced = own ? await E(() => window.__TJ.halfPixels()) : +small.toFixed(2), calls = await E(() => window.__TJ.fewVertices());
            r.frame.halfResolutionMs = reduced; r.frame.callsOnlyMs = calls;
            r.frame.bound = reduced !== null && reduced < s * 0.6 ? 'gpu: pixels' : calls < s * 0.6 ? (reduced === null ? 'gpu: pixels or vertices (the canvas ignores the device pixel ratio)' : 'gpu: vertices') : s < 5 && calls >= s && (reduced === null || reduced >= s) ? 'not separated (too close to 3 ms)' : 'submission: draw calls, state changes or uploads, in the browser GPU process';
          }
          const { textureBytes, canvasBytes, ...rest } = h1;
          r.memory = { ...rest, textureMB: mb(textureBytes), canvasMB: mb(canvasBytes), texturesGrew: h1.textures - h0.textures, geometriesGrew: h1.geometries - h0.geometries };
          r.pixels = await E(() => { const c = window.__TJ.S.main.renderer.domElement; return { width: c.width, height: c.height, megapixels: +(c.width * c.height / 1e6).toFixed(2) }; });
          r.errors = [...pg.log.errors, ...(await E(() => window.__TJ.status().errors))].slice(0, 5);
          if (opt.toggle) { r.toggle = await E((n) => window.__TJ.toggle(n), opt.toggle); if (!r.toggle) fail(`no object named ${opt.toggle}`); }
          if (opt.loss) {
            // the clock is held, so the picture before and after must be the same: an environment or a target drawn once is lost without an error
            const pic = async (n) => { const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'tj-')), `${n}.png`); await L.shoot(pg.page, f); return f; };
            await E(() => { window.__TJ.hold(); }); await pg.page.waitForTimeout(200); const before = await pic('before'); r.loss = await E(() => window.__TJ.loss());
            if (r.loss.tested) { const d = await L.difference(b, before, await pic('after'), 12); r.loss.changedShare = d.changedShare; if (r.loss.lost || !r.loss.drawsAfter || !r.loss.framesAfter) fail('the page does not draw again after a lost context'); else if (d.changedShare > 0.02) fail(`after a lost context ${(d.changedShare * 100).toFixed(0)}% of the picture is different: make the environment and the targets drawn once again`); }
          }
          const css = await E(() => innerWidth), wide = L.PROFILES[profile].isMobile && !size && css > pg.page.viewportSize().width * 1.2; await pg.close();
          if (wide) fail(`the page lays out ${css} CSS pixels wide: add <meta name="viewport" content="width=device-width, initial-scale=1">`);
          const f = r.frame, lim = { ...(budget.all || {}), ...(budget[profile] || {}) };
          const val = {
            sustainedMs: f.sustainedMs, serialMs: f.serialMs, cpuMs: f.cpuMs, gpuMs: f.gpuMs, frameP95Ms: r.paced.p95Ms, drawCalls: f.drawCalls, triangles: f.triangles, textureMB: r.memory.textureMB, canvasMB: r.memory.canvasMB,
            transferMB: r.load.transferMB, firstDrawMs: r.load.firstDrawMs, firstPictureMs: r.load.firstPictureMs, readyMs: r.load.readyMs, lcpMs: r.load.lcpMs, blockedMs: r.load.blockedMs, megapixels: r.pixels.megapixels, external: r.load.externalCount,
            hitchMs: r.turn && r.turn.hitchMs, turnExtraMs: r.turn && r.turn.extraMs, revealMs: r.reveal && r.reveal.hitchMs,
          };
          const TIMES = ['sustainedMs', 'serialMs', 'cpuMs', 'gpuMs', 'frameP95Ms', 'hitchMs', 'turnExtraMs', 'revealMs'], late = (m) => (f.busyMachine ? doubt.push(`${profile}: ${m}`) : fail(m));
          for (const [k, v] of Object.entries(lim)) {
            if (!(k in val)) fail(`unknown budget key ${k} (use ${Object.keys(val).join(', ')})`); else if (val[k] === null) fail(`${k} could not be measured here`); else if (val[k] > v) (TIMES.includes(k) ? late : fail)(`${k} ${val[k]} over ${v}`);
          }
          // a leak grows in both halves of the wait; something loaded late grows once
          const twice = (k) => h1[k] > hm[k] && hm[k] > h0[k], added = `${r.memory.texturesGrew} textures and ${r.memory.geometriesGrew} geometries were added while idle`;
          if (twice('textures') || twice('geometries')) fail(`${added}, without stopping: a leak`); else if (r.memory.texturesGrew > 0 || r.memory.geometriesGrew > 0) r.late = `${added}, then it stopped: loaded or built after the page said it was ready`;
          if (r.errors.length) fail('console errors');
          if (lim.hitchMs === undefined && lim.turnExtraMs === undefined && r.turn && (r.turn.hitchMs > 100 || r.turn.extraMs > 300)) late(`the first full turn costs ${r.turn.extraMs} ms more than the second (worst frame ${r.turn.firstTurnWorstMs} ms): prepare programs and textures before the first frame`);
          if (lim.revealMs === undefined && r.reveal && r.reveal.hitchMs > 100) late(`${r.reveal.hitchMs} ms freeze when hidden objects first appear (${r.reveal.sample.join(', ')}): prepare them while loading`);
          r.notes = r.late ? [r.late] : []; delete r.late;
          if (f.busyMachine) r.notes.push(`timings are not reliable: the same frame took ${Math.min(...f.sustainedTries)} to ${Math.max(...f.sustainedTries)} ms. Something else uses the GPU or the processor. Close it and measure again`);
          if (f.bundledMeshes) r.notes.push(`${f.bundledMeshes} meshes are drawn from bundles and are not in drawCalls or triangles`);
          if (st.stillLoading > 0) r.notes.push(`${st.stillLoading} requests were still open when the page looked ready: readyMs and transferMB are too low. Set window.__TJ_APP.ready to a promise`);
          if (f.depthCopies > 2) r.notes.push(`${f.depthCopies} copies of the depth buffer per frame: each soft or refracting material makes its own. Share one node between them`);
          const g = f.perFrame || {};
          if (g.pipelines >= 1) fail(`${g.pipelines} pipelines are created on every frame, although nothing new appears. Usual cause: the same meshes drawn into a HalfFloat target and to the canvas. Give that target colorSpace: THREE.LinearSRGBColorSpace. Second cause: a material changed or cloned each frame`);
          if (g.bufferWrites > 100) r.notes.push(`${g.bufferWrites} buffer writes per frame (${g.bufferKB} KB). An animated uniform read by many meshes is written once per mesh: uniform(...).setGroup(renderGroup). Moving meshes write one each: instance them`); else if (g.bufferKB > 256) r.notes.push(`${g.bufferKB} KB of buffers are sent per frame. ${/WebGLRenderer/.test(st.backend || '') ? 'needsUpdate sends the whole buffer, even when count is low: call addUpdateRange(0, count * itemSize) first' : 'DynamicDrawUsage sends a buffer again even when nothing moved: drop it, and set needsUpdate when data changes'}`);
          if (g.mipmaps >= 1) r.notes.push(`${g.mipmaps} mip chains are rebuilt per frame: generateMipmaps = false on a canvas, video or computed texture shown near its real size`);
          if (!f.framesDrawn) fail(`nothing was drawn during the timing. ${st.how === 'settled' ? 'Either the page was still building (set window.__TJ_APP.ready to a promise) or it' : 'It'} draws on demand: give the tool window.__TJ_APP.draw = () => ...`);
          if (!r.load.lcpMs) r.notes.push('no Largest Contentful Paint: a canvas is never counted, nor an image that covers the whole viewport. Put a title or an inset poster in the HTML');
          if (r.paced.frames === 0) r.notes.push('nothing was drawn while idle: right for a viewer that draws on demand');
          out.runs.push(r);
        } finally { await b.close(); }
      }
      out.note = 'Phone means phone layout, a slowed processor and a slow network. The GPU is the one of this machine: only a real phone proves a phone. Compare sustainedMs with the budget; bound names what limits it.';
      gate(out, bad); if (doubt.length) { out.gate.pass = false; out.gate.notJudged = doubt; out.gate.why = 'the machine was busy: close other browsers and run again'; }
      if (opt.out) fs.writeFileSync(free(path.resolve(opt.out)), JSON.stringify(out, null, 1)); print(out); return bad.length || unready.size ? 2 : doubt.length ? 3 : 0;
    } finally { t.close(); }
  },
  async audit() { need(1, 'PAGE'); const b = await L.browser(opt), t = await L.target(pos[0], opt); try { const { pg, st } = await open(b, t, { profile: opt.profile || 'desktop', size }); const a = await pg.page.evaluate(() => window.__TJ.audit()); a.backend = st.backend; a.three = st.revisions; if (st.revisions.length > 1) a.findings.unshift({ severity: 'error', rule: 'two-three-copies', where: 'bundle', message: `three is loaded ${st.revisions.length} times: instanceof checks and shared state break; dedupe the import map or the bundler` }); a.console = pg.log.errors; await pg.close(); const e = a.findings.filter((f) => f.severity === 'error').map((f) => f.rule); print(gate(a, e)); return e.length || unready.size ? 2 : 0; } finally { await b.close(); t.close(); } },
  async flicker() {
    need(1, 'PAGE'); const dir = path.resolve(opt.out || 'captures'); fs.mkdirSync(dir, { recursive: true }); const b = await L.browser(opt), t = await L.target(pos[0], opt);
    try {
      const { pg, st } = await open(b, t, { profile: opt.profile || 'shot', size, dpr: opt.dpr && +opt.dpr, hold: true, seed: 1 }); await pg.page.evaluate(() => window.__TJ.step(30)); const c = await pg.page.evaluate(() => window.__TJ.camera()), n = num(opt.frames, 12), d = num(opt.drift, 0.002), files = []; if (!(n >= 3)) throw new Error('--frames takes 3 or more: a flicker is a change that comes back');
      for (let i = 0; i < n; i++) { const a = d * i, [x, y, z] = c.direction, dir2 = [x * Math.cos(a) + z * Math.sin(a), y, -x * Math.sin(a) + z * Math.cos(a)]; await pg.page.evaluate((v) => window.__TJ.view(v), { position: c.position, target: c.position.map((p, k) => p + dir2[k]) }); await pg.page.evaluate((f) => window.__TJ.step(1, f), opt.moving ? 1000 / 60 : 0.001); const f = free(path.join(dir, `flicker_${String(i).padStart(2, '0')}.png`)); await L.shoot(pg.page, f); files.push(f); }
      await pg.close(); const map = free(path.join(dir, 'flicker_map.png')), m = await L.flicker(b, files, map), bad = m.flickeringShare > num(opt.max, 0.01) ? [`${(m.flickeringShare * 100).toFixed(1)}% of pixels flicker (limit ${num(opt.max, 0.01) * 100}%): look at the red areas of the map`] : []; print(gate({ page: pos[0], backend: st.backend, map, ...m }, bad)); return bad.length || unready.size ? 2 : 0;
    } finally { await b.close(); t.close(); }
  },
  async backends() {
    need(1, 'PAGE'); const dir = path.resolve(opt.out || 'captures'); fs.mkdirSync(dir, { recursive: true }); const b = await L.browser(opt), t = await L.target(pos[0], opt), out = { page: pos[0], runs: [] }, bad = [];
    try {
      for (const k of ['auto', 'webgl']) { const { pg, st } = await open(b, t, { profile: 'shot', size, hold: true, seed: 1, backend: k }); await pg.page.evaluate((n) => window.__TJ.step(n), num(opt.settle, 60)); const f = free(path.join(dir, `backend_${k}.png`)); await L.shoot(pg.page, f); out.runs.push({ backend: st.backend, file: f, errors: pg.log.errors.slice(0, 5), warnings: [...new Set(pg.log.warnings)].slice(0, 5) }); await pg.close(); }
      const [x, y] = out.runs; if (x.backend === y.backend) bad.push(`both runs used ${x.backend}: this page never takes WebGPU`); out.difference = await L.difference(b, x.file, y.file, 8); const s = await L.imageStats(b, [x.file, y.file]); s.forEach((i, k) => i.flags.filter((f) => /blank|near-/.test(f)).forEach((f) => bad.push(`${out.runs[k].backend}: ${f}`))); out.runs.forEach((r) => { if (r.errors.length) bad.push(`${r.backend}: console errors`); }); if (out.difference.changedShare > num(opt.max, 0.05)) bad.push(`${(out.difference.changedShare * 100).toFixed(1)}% of pixels differ by more than 8 levels`); out.sheet = await L.sheet(b, free(path.join(dir, 'backends.png')), out.runs.map((r) => ({ file: r.file, label: r.backend }))); print(gate(out, bad)); return bad.length || unready.size ? 2 : 0;
    } finally { await b.close(); t.close(); }
  },
  async seek() {
    need(1, 'PAGE'); const dir = path.resolve(opt.out || 'captures'); fs.mkdirSync(dir, { recursive: true }); const b = await L.browser(opt), t = await L.target(pos[0], opt), at = list(opt.at, ['0', '1', '2']).map(Number), out = { page: pos[0], times: [] }, bad = [];
    try {
      const { pg, st } = await open(b, t, { profile: 'shot', size, hold: true, seed: 1 }); if (!st.hasSeek) throw new Error('the page exposes no seek: set window.__TJ_APP = { ready: true, seek(t) { ... } }');
      const shot = async (x, n) => { await pg.page.evaluate((v) => window.__TJ.seek(v), x); await pg.page.evaluate(() => window.__TJ.step(1, 0.001)); const f = free(path.join(dir, `seek_${n}_${x}.png`)); await L.shoot(pg.page, f); return f; };
      await shot(at[0], 'warm'); const A = {}, B = {}; for (const x of at) A[x] = await shot(x, 'a'); for (const x of [...at].reverse()) B[x] = await shot(x, 'b'); await pg.close();
      for (const x of at) { const d = await L.difference(b, A[x], B[x], 2); out.times.push({ at: x, ...d }); if (d.error || d.changedShare > 0.0005) bad.push(`t=${x}: the picture depends on what was rendered before (${(100 * (d.changedShare || 1)).toFixed(2)}% of pixels differ)`); } print(gate(out, bad)); return bad.length || unready.size ? 2 : 0;
    } finally { await b.close(); t.close(); }
  },
  async offline() {
    need(1, 'FILE.html'); const file = path.resolve(pos[0]), b = await L.browser(opt), text = fs.readFileSync(file, 'utf8'), bad = [], dir = path.resolve(opt.out || 'captures/offline'); fs.mkdirSync(dir, { recursive: true });
    try {
      const pg = await L.openPage(b, pathToFileURL(file).href, { backend: opt.backend || 'auto', params, hold: true, seed: 1, offline: true, size, dpr: opt.dpr && +opt.dpr }), st = await L.ready(pg, { timeout: num(opt.timeout, 40) * 1000 });
      const shot = free(path.join(dir, 'offline.png')); await pg.page.evaluate(() => window.__TJ.step(12)); await L.shoot(pg.page, shot); const [image] = await L.imageStats(b, [shot]), refused = [...new Set(pg.log.failed)], words = list(opt.absent, []).filter((w) => text.includes(w));
      const out = { file, sizeMB: +(fs.statSync(file).size / 1048576).toFixed(2), backend: st.backend, ready: st.how, draws: st.calls, refused: refused.slice(0, 10), errors: pg.log.errors.slice(0, 5), stillInFile: words, shot, image }; await pg.close();
      if (!st.drew || st.how === 'timeout' || st.how === 'rejected') bad.push(`nothing complete was drawn (${st.how}${st.readyError ? `: ${st.readyError}` : ''})`); if (refused.length) bad.push(`${refused.length} requests left the file`); if (out.errors.length) bad.push('console errors'); if (image.flags && image.flags.length) bad.push(`picture: ${image.flags.join(', ')}`); if (words.length) bad.push(`still in the file: ${words.join(', ')}`);
      gate(out, bad); print(out); return bad.length ? 2 : 0;
    } finally { await b.close(); }
  },
  async lint() { need(1, 'DIR or FILE'); const r = lint(path.resolve(pos[0]), { three: opt.three && path.resolve(opt.three) }); print(r); return r.gate.pass ? 0 : 2; },
  async compare() { need(2, 'REFERENCE CAPTURE'); const b = await L.browser(opt), f = opt.out ? free(path.resolve(opt.out)) : null; try { print({ file: f, ...(await L.compare(b, pos[0], pos[1], f)) }); return 0; } finally { await b.close(); } },
  async sheet() { need(2, 'OUT.png IMAGE...'); const b = await L.browser(opt); try { print({ file: await L.sheet(b, free(path.resolve(pos[0])), pos.slice(1).map((file) => ({ file }))) }); return 0; } finally { await b.close(); } },
};
if (!run[cmd]) { console.log(HELP); process.exit(cmd && cmd !== 'help' && cmd !== '--help' ? 1 : 0); }
// a page that never yields must not hang the agent
const guard = cmd === 'serve' ? null : setTimeout(() => { console.error(`${cmd}: stopped after ${num(opt.limit, 240)} s (raise with --limit SECONDS)`); process.exit(1); }, num(opt.limit, 240) * 1000);
run[cmd]().then((c) => process.exit(c || 0)).catch((e) => { console.error(`${cmd}: ${e.message}`); process.exit(1); });
