// tj_lib.mjs: server, browser and image helpers behind tj.mjs. Node 20+, playwright or playwright-core, Google Chrome.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import zlib from 'node:zlib';
import { pipeline } from 'node:stream';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const HERE = path.dirname(fileURLToPath(import.meta.url));
const PROBE = fs.readFileSync(path.join(HERE, 'tj_probe.js'), 'utf8');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.svg': 'image/svg+xml', '.ktx2': 'image/ktx2', '.hdr': 'application/octet-stream', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.mp4': 'video/mp4', '.woff2': 'font/woff2' };

// Device profiles. cpu is a slowdown of this machine's main thread; the GPU is NOT slowed, so a phone's GPU cost is never measured here.
export const PROFILES = {
  desktop: { viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, cpu: 1 },
  laptop: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, cpu: 2 },
  phone: { viewport: { width: 412, height: 915 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true, cpu: 4, net: { latency: 60, downloadThroughput: 1.6e6, uploadThroughput: 0.75e6 }, userAgent: 'Mozilla/5.0 (Linux; Android 15; Pixel 7a) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Mobile Safari/537.36' },
  shot: { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1, cpu: 1 },
};

export function playwright() {
  const tried = [process.env.TJ_PLAYWRIGHT, process.cwd(), HERE].filter(Boolean);
  for (const base of tried) for (const name of ['playwright', 'playwright-core']) {
    try { return createRequire(path.join(path.resolve(base), 'x.js'))(name); } catch { /* next */ }
  }
  throw new Error('Playwright not found. In the project: npm i -D playwright-core (it drives the installed Google Chrome, no browser download). Or set TJ_PLAYWRIGHT to a folder that has it.');
}

export async function serve(root, { port = 0, isolate = false } = {}) {
  root = fs.realpathSync(path.resolve(root)); const packed = new Map();
  const srv = http.createServer((q, s) => {
    let f; try { f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); } catch { s.writeHead(400); return s.end(); }
    const broken = () => { if (s.headersSent) return s.destroy(); s.writeHead(500); s.end('cannot read the file'); }; // unreadable, or gone since the test: answer, and keep serving
    if (f !== root && !f.startsWith(root + path.sep)) { s.writeHead(403); return s.end(); }
    if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
    if (!fs.existsSync(f)) { s.writeHead(404); return s.end('not found'); }
    const h = { 'content-type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store' };
    if (isolate) { h['cross-origin-opener-policy'] = 'same-origin'; h['cross-origin-embedder-policy'] = 'require-corp'; }
    // text and WebAssembly travel compressed, as on any host; models and textures do not, unless the host is told to
    if (/\bbr\b/.test(q.headers['accept-encoding'] || '') && /\.(?:html|m?js|css|json|gltf|svg|wasm)$/i.test(f)) {
      let body; try { const m = fs.statSync(f).mtimeMs, k = packed.get(f); body = k && k.m === m ? k.body : zlib.brotliCompressSync(fs.readFileSync(f), { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } }); packed.set(f, { m, body }); } catch { return broken(); }
      s.writeHead(200, { ...h, 'content-encoding': 'br', 'content-length': body.length }); return s.end(body);
    }
    const file = fs.createReadStream(f); file.once('error', broken); file.once('open', () => { s.writeHead(200, h); pipeline(file, s, () => {}); });
  });
  await new Promise((ok, no) => { srv.once('error', no); srv.listen(port, '127.0.0.1', ok); });
  return { url: `http://127.0.0.1:${srv.address().port}/`, close: () => srv.close() };
}

// A URL is used as it is; a folder or an .html file is served over http from its folder (or --root).
export async function target(what, { root, isolate } = {}) {
  if (/^(https?|file):/.test(what)) return { url: what, close() {} };
  const abs = path.resolve(what); if (!fs.existsSync(abs)) throw new Error(`not found: ${what}`);
  const isDir = fs.statSync(abs).isDirectory(), base = root ? path.resolve(root) : isDir ? abs : path.dirname(abs);
  const s = await serve(base, { isolate });
  return { url: s.url + path.relative(base, isDir ? path.join(abs, 'index.html') : abs).split(path.sep).map(encodeURIComponent).join('/'), close: s.close };
}

export async function browser({ headed = false } = {}) {
  const { chromium } = playwright();
  const args = ['--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--mute-audio', '--enable-precise-memory-info', '--enable-webgpu-developer-features'];
  if (process.platform === 'linux') args.push('--enable-unsafe-webgpu', '--enable-features=Vulkan');
  let last; // several Chromes starting at once can kill one another's launch: retry before giving up
  for (let i = 0; i < 4; i++) {
    try { return await chromium.launch({ channel: 'chrome', headless: !headed, args }); } catch (e) { last = String(e.message || e).split('\n')[0]; if (/not found|ENOENT|install/i.test(last)) break; await new Promise((r) => setTimeout(r, 500 * (i + 1) + Math.random() * 500)); }
  }
  try { return await chromium.launch({ headless: !headed, args }); } catch { throw new Error(`Chrome did not start: ${last}. Without Google Chrome, run npx playwright install chromium.`); }
}

// Open a page with the probe inside. backend: auto | webgpu | webgl (webgl hides navigator.gpu, so WebGPURenderer takes its fallback).
export async function openPage(b, url, { profile = 'shot', size, dpr, backend = 'auto', hold = false, seed = null, throttle = false, offline = false, params = {} } = {}) {
  const p = { ...PROFILES[profile] }; if (!PROFILES[profile]) throw new Error(`unknown profile ${profile}: ${Object.keys(PROFILES).join(', ')}`);
  if (size) p.viewport = size; if (dpr) p.deviceScaleFactor = dpr;
  const { cpu, net, ...ctxOpts } = p; if (offline) ctxOpts.offline = true; const ctx = await b.newContext(ctxOpts); const page = await ctx.newPage();
  const log = { errors: [], warnings: [], failed: [], bytes: {}, requests: 0, open: 0, external: [] };
  page.on('console', (m) => { const t = m.text().slice(0, 400), src = (m.location() || {}).url || ''; if (/favicon\.ico/.test(src)) return; if (m.type() === 'error') log.errors.push(/^Failed to load resource/.test(t) && src ? `${t} ${src.slice(0, 160)}` : t); /* the message does not name the file */ else if (m.type() === 'warning') log.warnings.push(t); });
  page.on('pageerror', (e) => log.errors.push(String(e).slice(0, 400)));
  page.on('request', () => { log.open++; }); page.on('requestfinished', () => { log.open--; }); page.on('requestfailed', () => { log.open--; });
  page.on('requestfailed', (r) => log.failed.push(`${r.url().slice(0, 160)} ${(r.failure() || {}).errorText || ''}`));
  const origin = new URL(url).origin; const cdp = await ctx.newCDPSession(page); await cdp.send('Network.enable'); const kinds = new Map();
  cdp.on('Network.responseReceived', (e) => { kinds.set(e.requestId, { type: kindOf(e.response.url, e.type), url: e.response.url }); });
  cdp.on('Network.loadingFinished', (e) => { const k = kinds.get(e.requestId); if (!k || /^(data|blob):/.test(k.url)) return; log.requests++; log.bytes[k.type] = (log.bytes[k.type] || 0) + e.encodedDataLength; if (/^https?:/.test(k.url) && new URL(k.url).origin !== origin) log.external.push(k.url.slice(0, 160)); });
  if (throttle) { if (cpu > 1) await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu }); if (net) await cdp.send('Network.emulateNetworkConditions', { offline: false, ...net }); }
  await page.addInitScript({ content: `window.__TJ_CFG=${JSON.stringify({ hold, seed, noWebGPU: backend === 'webgl' })};\n${PROBE}` });
  const u = new URL(url); for (const [k, v] of Object.entries(params)) u.searchParams.set(k, v);
  await page.goto(u.href, { waitUntil: 'load', timeout: 60000 });
  return { page, ctx, cdp, log, close: () => ctx.close() };
}
const kindOf = (url, type) => { const e = path.extname(new URL(url, 'http://x').pathname).toLowerCase(); if (['.glb', '.gltf', '.bin', '.fbx', '.obj', '.ply', '.spz', '.splat', '.sog'].includes(e)) return 'models'; if (['.ktx2', '.png', '.jpg', '.jpeg', '.webp', '.avif', '.hdr', '.exr'].includes(e)) return 'images'; if (['.mp3', '.ogg', '.wav', '.m4a', '.mp4', '.webm'].includes(e)) return 'media'; return ({ Script: 'scripts', Document: 'html', Stylesheet: 'css', Font: 'fonts' })[type] || (e === '.wasm' ? 'wasm' : 'other'); };

// Ready = the app says so (window.__TJ_APP.ready), or it draws, the network is quiet and the resource counts stop moving.
export async function ready(pg, { timeout = 60000, quiet = 700 } = {}) {
  const t0 = Date.now(); let last = '', since = Date.now(), reqs = -1;
  for (;;) {
    const s = await pg.page.evaluate(() => window.__TJ && window.__TJ.status());
    if (s && s.appReady === true && s.drew) return { ...s, how: 'app' };
    if (s && s.readyError) return { ...s, how: 'rejected' };
    const key = s ? JSON.stringify([s.mem, s.tris, s.drew]) : ''; if (key !== last || pg.log.requests !== reqs) { last = key; reqs = pg.log.requests; since = Date.now(); }
    if (s && s.drew && s.appReady === undefined && Date.now() - since > quiet) return { ...s, how: 'settled', stillLoading: pg.log.open };
    if (Date.now() - t0 > timeout) return { ...(s || {}), how: 'timeout' };
    await new Promise((r) => setTimeout(r, 100));
  }
}

const dataUrl = (f) => `data:${MIME[path.extname(f).toLowerCase()] || 'image/png'};base64,${fs.readFileSync(f).toString('base64')}`;

// Numbers on images, computed in the browser so no image library is needed.
// A picture of the page with its CSS fades finished: a loading screen caught halfway washes out the whole capture. Endless animations stay as they are.
export const endFades = (page) => page.evaluate(async () => { for (let i = 0; i < 3; i++) { for (const a of document.getAnimations()) { try { a.finish(); } catch { /* endless */ } } await new Promise((r) => setTimeout(r, 0)); } });
export async function shoot(page, path) { await endFades(page); return page.screenshot({ path }); }

export async function imageStats(b, files) {
  const page = await b.newPage(); const out = [];
  for (const f of files) out.push({ file: f, ...(await page.evaluate(async (u) => {
    const i = new Image(); i.src = u; await i.decode(); const w = 160, h = Math.max(1, Math.round(160 * i.height / i.width)), c = new OffscreenCanvas(w, h), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0, w, h);
    const d = x.getImageData(0, 0, w, h).data, L = [], bins = new Set(); let sat = 0, clip = 0, crush = 0, mag = 0;
    for (let k = 0; k < d.length; k += 4) { const [r, g, bl] = [d[k], d[k + 1], d[k + 2]], mx = Math.max(r, g, bl), mn = Math.min(r, g, bl); L.push(0.2126 * r + 0.7152 * g + 0.0722 * bl); sat += mx ? (mx - mn) / mx : 0; if (mn > 250) clip++; if (mx < 6) crush++; if (r > 200 && bl > 200 && g < 60) mag++; bins.add(((r >> 4) << 8) | ((g >> 4) << 4) | (bl >> 4)); }
    let edge = 0; for (let y = 1; y < h; y++) for (let k = 1; k < w; k++) { const q = y * w + k; edge += Math.abs(L[q] - L[q - 1]) + Math.abs(L[q] - L[q - w]); } const n = L.length, mean = L.reduce((a, v) => a + v, 0) / n, sd = Math.sqrt(L.reduce((a, v) => a + (v - mean) ** 2, 0) / n), s = [...L].sort((a, v) => a - v);
    return { width: i.width, height: i.height, mean: +mean.toFixed(1), contrast: +sd.toFixed(1), detail: +(edge / n).toFixed(2), p5: +s[Math.floor(n * 0.05)].toFixed(0), p95: +s[Math.floor(n * 0.95)].toFixed(0), saturation: +(sat / n).toFixed(3), clippedWhite: +(clip / n).toFixed(4), crushedBlack: +(crush / n).toFixed(4), magenta: +(mag / n).toFixed(4), colors: bins.size };
  }, dataUrl(f))) });
  await page.close();
  for (const o of out) { o.flags = []; if (o.contrast < 2 || o.colors < 4) o.flags.push('blank'); if (o.mean < 8) o.flags.push('near-black'); if (o.mean > 245) o.flags.push('near-white'); if (o.clippedWhite > 0.05) o.flags.push('blown-highlights'); if (o.crushedBlack > 0.4) o.flags.push('crushed-blacks'); if (o.magenta > 0.02) o.flags.push('magenta (missing texture or shader?)'); if (o.p95 - o.p5 < 40 && o.contrast >= 2) o.flags.push('flat-values'); }
  return out;
}

export async function sheet(b, out, items, { cols, tile = 480 } = {}) {
  cols = cols || Math.min(4, Math.ceil(Math.sqrt(items.length))); const page = await b.newPage({ viewport: { width: Math.min(1600, cols * tile + 8), height: 400 } });
  await page.setContent(`<style>body{margin:4px;background:#fff;font:13px/1.3 system-ui;color:#111}.g{display:grid;grid-template-columns:repeat(${cols},1fr);gap:6px}img{width:100%;display:block}figure{margin:0}figcaption{padding:3px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}</style><div class="g">${items.map((i) => `<figure><img src="${dataUrl(i.file)}"><figcaption>${String(i.label || path.basename(i.file)).replace(/[<>&]/g, '')}</figcaption></figure>`).join('')}</div>`);
  await page.waitForFunction(() => [...document.images].every((i) => i.complete)); fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  await page.locator('body').screenshot({ path: out, type: /\.jpe?g$/i.test(out) ? 'jpeg' : 'png' }); await page.close(); return out;
}

// Reference against capture: a sheet to look at, and signals that point the eye. The signals never decide a match alone.
export async function compare(b, ref, shot, out) {
  const page = await b.newPage({ viewport: { width: 1600, height: 900 } });
  await page.setContent('<style>body{margin:8px;background:#fff;font:13px system-ui;width:1584px}.r{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-bottom:8px}canvas{width:100%;display:block}b{display:block;padding:3px 0}.p{display:flex;height:34px}.p i{flex:1}</style><div id="a"></div>');
  const m = await page.evaluate(async ([ru, su]) => {
    const load = async (u) => { const i = new Image(); i.src = u; await i.decode(); return i; }; const R = await load(ru), T = await load(su), W = 640, H = Math.round(W * R.height / R.width);
    // the capture is fitted inside the reference's frame, never cropped
    const put = (i, w = W, h = H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); const s = Math.min(w / i.width, h / i.height); x.drawImage(i, (w - i.width * s) / 2, (h - i.height * s) / 2, i.width * s, i.height * s); return c; };
    const lab = (r, g, b) => { const f = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }, [R_, G, B] = [f(r), f(g), f(b)], k = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116), x = k((0.4124 * R_ + 0.3576 * G + 0.1805 * B) / 0.95047), y = k(0.2126 * R_ + 0.7152 * G + 0.0722 * B), z = k((0.0193 * R_ + 0.1192 * G + 0.9505 * B) / 1.08883); return [116 * y - 16, 500 * (x - y), 200 * (y - z)]; };
    const px = (c) => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, o = []; for (let i = 0; i < d.length; i += 4) o.push(lab(d[i], d[i + 1], d[i + 2])); return o; };
    const A = put(R), B = put(T), small = (i) => px(put(i, 32, Math.max(1, Math.round(32 * H / W)))), a = small(R), s = small(T);
    const dE = a.map((p, i) => Math.hypot(p[0] - s[i][0], p[1] - s[i][1], p[2] - s[i][2])), mean = (v) => v.reduce((x, y) => x + y, 0) / v.length;
    const hist = (p) => { const h = new Array(20).fill(0); p.forEach((q) => h[Math.min(19, Math.max(0, Math.floor(q[0] / 5)))]++); let c = 0; return h.map((v) => (c += v / p.length)); }; const pa = px(put(R, 160, Math.round(160 * H / W))), pb = px(put(T, 160, Math.round(160 * H / W))), ha = hist(pa), hb = hist(pb);
    const pal = (p, k = 6) => { let c = Array.from({ length: k }, (_, i) => p[Math.floor((i + 0.5) * p.length / k)].slice()), n; for (let it = 0; it < 12; it++) { const s2 = c.map(() => [0, 0, 0]); n = new Array(k).fill(0); p.forEach((q) => { let bi = 0, bd = 1e9; c.forEach((z, i) => { const d = (q[0] - z[0]) ** 2 + (q[1] - z[1]) ** 2 + (q[2] - z[2]) ** 2; if (d < bd) { bd = d; bi = i; } }); n[bi]++; for (let j = 0; j < 3; j++) s2[bi][j] += q[j]; }); c = c.map((z, i) => (n[i] ? s2[i].map((v) => v / n[i]) : z)); } return c.map((z, i) => ({ lab: z, share: n[i] / p.length })).sort((x, y) => y.share - x.share); };
    const PA = pal(pa), PB = pal(pb), css = (z) => `lab(${z.lab[0]}% ${z.lab[1]} ${z.lab[2]})`, palGap = mean(PA.map((x) => Math.min(...PB.map((y) => Math.hypot(...x.lab.map((v, i) => v - y.lab[i]))))));
    const edge = (c) => { const w = c.width, h = c.height, p = px(c), e = new Float32Array(w * h); for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const g = (dx, dy) => p[(y + dy) * w + x + dx][0]; e[y * w + x] = Math.hypot(g(1, 0) - g(-1, 0), g(0, 1) - g(0, -1)); } return e; };
    const ea = edge(A), eb = edge(B), over = document.createElement('canvas'); over.width = W; over.height = H; const ox = over.getContext('2d'), im = ox.createImageData(W, H); for (let i = 0; i < ea.length; i++) { const p = Math.min(255, ea[i] * 9), q = Math.min(255, eb[i] * 9); im.data[i * 4] = 255 - q; im.data[i * 4 + 1] = 255 - Math.max(p, q) * 0.8; im.data[i * 4 + 2] = 255 - p; im.data[i * 4 + 3] = 255; } ox.putImageData(im, 0, 0);
    const gray = (c) => { const o = document.createElement('canvas'); o.width = 96; o.height = Math.round(96 * H / W); const x = o.getContext('2d'); x.filter = 'grayscale(1) blur(1px)'; x.drawImage(c, 0, 0, o.width, o.height); o.style.imageRendering = 'auto'; return o; };
    const root = document.getElementById('a'), row = (cells) => { const r = document.createElement('div'); r.className = 'r'; cells.forEach(([t, n]) => { const d = document.createElement('div'), h = document.createElement('b'); h.textContent = t; d.append(h, n); r.append(d); }); root.append(r); }, strip = (P) => { const d = document.createElement('div'); d.className = 'p'; P.forEach((z) => { const i = document.createElement('i'); i.style.background = css(z); i.style.flex = String(Math.max(0.04, z.share)); d.append(i); }); return d; };
    row([['Reference', A], ['Capture', B], ['Edges: reference in orange-red, capture in blue, both dark', over]]); row([['Reference values', gray(A)], ['Capture values', gray(B)], ['Palettes: reference above, capture below', (() => { const d = document.createElement('div'); d.append(strip(PA), strip(PB)); return d; })()]]);
    const gx = 4, gy = 3, zones = []; const sw = 32, sh = Math.max(1, Math.round(32 * H / W)); for (let y = 0; y < gy; y++) for (let x = 0; x < gx; x++) { const v = []; for (let j = Math.floor(y * sh / gy); j < Math.floor((y + 1) * sh / gy); j++) for (let i = x * sw / gx; i < (x + 1) * sw / gx; i++) v.push(dE[j * sw + i]); zones.push({ zone: `${['top', 'middle', 'bottom'][y]} ${['left', 'center-left', 'center-right', 'right'][x]}`, dE: +mean(v).toFixed(1) }); }
    const la = mean(pa.map((p) => p[0])), lb = mean(pb.map((p) => p[0])), ch = (p) => mean(p.map((q) => Math.hypot(q[1], q[2])));
    return { aspectReference: +(R.width / R.height).toFixed(3), aspectCapture: +(T.width / T.height).toFixed(3), layoutColorGap: +mean(dE).toFixed(1), valueDistance: +(mean(ha.map((v, i) => Math.abs(v - hb[i]))) * 100).toFixed(1), lightness: { reference: +la.toFixed(1), capture: +lb.toFixed(1) }, chroma: { reference: +ch(pa).toFixed(1), capture: +ch(pb).toFixed(1) }, paletteGap: +palGap.toFixed(1), detail: { reference: +mean([...ea]).toFixed(2), capture: +mean([...eb]).toFixed(2) }, worstZones: zones.sort((x, y) => y.dE - x.dE).slice(0, 3) };
  }, [dataUrl(ref), dataUrl(shot)]);
  if (out) { fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true }); await page.locator('#a').screenshot({ path: out }); } await page.close();
  const hints = []; if (Math.abs(m.aspectReference - m.aspectCapture) > 0.05) hints.push('frame shapes differ: capture at the reference aspect first'); if (m.lightness.capture - m.lightness.reference > 6) hints.push('capture is lighter'); if (m.lightness.reference - m.lightness.capture > 6) hints.push('capture is darker'); if (m.chroma.capture < m.chroma.reference * 0.75) hints.push('capture is less saturated'); if (m.chroma.capture > m.chroma.reference * 1.33) hints.push('capture is more saturated'); if (m.detail.capture < m.detail.reference * 0.6) hints.push('capture has far less detail: missing parts, bevels or surface texture'); if (m.valueDistance > 12) hints.push('value structure differs: compare the gray thumbnails');
  return { ...m, hints };
}

// Flicker: how much pixels move between frames where nothing should. Takes frames of a still or slowly drifting camera.
export async function flicker(b, files, out) {
  const page = await b.newPage(); await page.setContent('<canvas id=c></canvas>');
  const m = await page.evaluate(async (urls) => {
    let w, h, px = []; for (const u of urls) { const i = new Image(); i.src = u; await i.decode(); w = w || Math.min(960, i.width); h = h || Math.round(w * i.height / i.width); const c = new OffscreenCanvas(w, h), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0, w, h); px.push(x.getImageData(0, 0, w, h).data); }
    // a pixel that goes up then down (or the reverse) between three frames flickers; one that moves steadily does not
    const f = new Float32Array(w * h); for (let t = 1; t < px.length - 1; t++) for (let k = 0; k < f.length; k++) { let v = 0; for (let j = 0; j < 3; j++) { const i = k * 4 + j, a = px[t][i] - px[t - 1][i], c = px[t + 1][i] - px[t][i]; if (a * c < 0) v = Math.max(v, Math.min(Math.abs(a), Math.abs(c))); } f[k] += v; } // per channel: two surfaces of equal brightness can fight too
    const n = px.length - 2, c = document.getElementById('c'); c.width = w; c.height = h; const x = c.getContext('2d'), im = x.createImageData(w, h); let sum = 0, bad = 0; const rows = [0, 0, 0]; for (let k = 0; k < f.length; k++) { const v = f[k] / n; sum += v; if (v > 6) { bad++; rows[Math.floor(3 * Math.floor(k / w) / h)]++; } const g = Math.min(255, v * 12); im.data[k * 4] = 255; im.data[k * 4 + 1] = 255 - g; im.data[k * 4 + 2] = 255 - g; im.data[k * 4 + 3] = 255; } x.putImageData(im, 0, 0);
    return { frames: px.length, meanFlicker: +(sum / f.length).toFixed(3), flickeringShare: +(bad / f.length).toFixed(4), topMiddleBottom: rows.map((r) => +(r / (f.length / 3)).toFixed(4)) };
  }, files.map(dataUrl));
  if (out) await page.locator('#c').screenshot({ path: out }); await page.close(); return m;
}

// Largest per-channel difference between two images of the same size, and the share of pixels that differ by more than tol.
export async function difference(b, a, c, tol = 2) {
  const page = await b.newPage(); const m = await page.evaluate(async ([u, v, tol]) => { const get = async (z) => { const i = new Image(); i.src = z; await i.decode(); const k = new OffscreenCanvas(i.width, i.height), x = k.getContext('2d'); x.drawImage(i, 0, 0); return { w: i.width, h: i.height, d: x.getImageData(0, 0, i.width, i.height).data }; }; const A = await get(u), B = await get(v); if (A.w !== B.w || A.h !== B.h) return { error: `sizes differ: ${A.w}x${A.h} and ${B.w}x${B.h}` }; let mx = 0, n = 0, s = 0; for (let i = 0; i < A.d.length; i += 4) { const e = Math.max(Math.abs(A.d[i] - B.d[i]), Math.abs(A.d[i + 1] - B.d[i + 1]), Math.abs(A.d[i + 2] - B.d[i + 2])); s += e; if (e > mx) mx = e; if (e > tol) n++; } return { max: mx, mean: +(s / (A.d.length / 4)).toFixed(3), changedShare: +(n / (A.d.length / 4)).toFixed(5) }; }, [dataUrl(a), dataUrl(c), tol]); await page.close(); return m;
}

export const isMain = (u) => process.argv[1] && u === pathToFileURL(fs.realpathSync(process.argv[1])).href;
