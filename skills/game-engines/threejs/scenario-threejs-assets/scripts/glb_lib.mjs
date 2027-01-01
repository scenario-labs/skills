// glb_lib.mjs: what the glb_*.mjs scripts share. Node 20 or later, any system.
// Packages are looked up in GLB_MODULES, then the current folder, then this folder, each with its parents:
//   npm i -D @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer draco3dgltf sharp three three-mesh-bvh
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const HERE = path.dirname(fileURLToPath(import.meta.url));

// Exit codes, the same in every script.
export const EXIT = { ok: 0, fix: 1, reject: 2, usage: 3 };
export class Usage extends Error {}

// Runs a command line tool. Any failure that is not a verdict on the file ends with code 3, never with 1 or 2.
export async function run(meta, main) {
  if (!process.argv[1] || fs.realpathSync(process.argv[1]) !== fs.realpathSync(fileURLToPath(meta.url))) return;
  try { process.exitCode = (await main(process.argv.slice(2))) ?? EXIT.ok; }
  catch (e) { console.error(e instanceof Usage ? e.message : `failed: ${e.stack || e}`); process.exitCode = e instanceof Usage && process.argv.some((a) => a === '--help' || a === '-h') ? EXIT.ok : EXIT.usage; }
}

// Strict options: { height: Number, doubles: Boolean, to: String }. A mistyped option stops the run instead of being ignored.
export function options(argv, spec, help) {
  const o = { _: [] };
  if (!argv.length || argv.includes('--help') || argv.includes('-h')) throw new Usage(help);
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]; if (!a.startsWith('--')) { o._.push(a); continue; }
    const k = a.slice(2), type = spec[k]; if (!type) throw new Usage(`unknown option --${k}\n\n${help}`);
    if (type === Boolean) { o[k] = true; continue; }
    const v = argv[++i]; if (v === undefined || (type === Number && !Number.isFinite(Number(v)))) throw new Usage(`--${k} needs a ${type.name.toLowerCase()}`);
    o[k] = type(v);
  }
  return o;
}

// An output is always a new file: nothing is ever overwritten, the input least of all.
export function newFile(f) {
  if (!f) throw new Usage('name an output file');
  if (fs.existsSync(f)) throw new Usage(`${f} exists already. Choose a new name: these scripts never overwrite a file.`);
  fs.mkdirSync(path.dirname(path.resolve(f)), { recursive: true }); return f;
}
export function oldFile(f) { if (!f || !fs.existsSync(f)) throw new Usage(`not found: ${f}`); return f; }

function packageDir(name) {
  for (const start of [process.env.GLB_MODULES, process.cwd(), HERE].filter(Boolean)) {
    for (let d = path.resolve(start); ; d = path.dirname(d)) {
      const dir = path.join(d, 'node_modules', name); if (fs.existsSync(path.join(dir, 'package.json'))) return dir;
      if (d === path.dirname(d)) break;
    }
  }
  throw new Usage(`missing package: ${name}. Run: npm i -D ${name}   or set GLB_MODULES to a folder that has node_modules.`);
}

// Always the ES module build: with require(), three-mesh-bvh would get a second copy of three.js.
export async function mod(spec) {
  const [, name, sub = ''] = /^(@[^/]+\/[^/]+|[^/]+)(\/.*)?$/.exec(spec), dir = packageDir(name), json = JSON.parse(fs.readFileSync(path.join(dir, 'package.json'), 'utf8'));
  const pick = (e) => (typeof e === 'string' ? e : e && (pick(e.import) || pick(e.default) || pick(e.node))), ex = json.exports;
  const file = ex ? pick(typeof ex === 'string' || !Object.keys(ex)[0].startsWith('.') ? ex : ex[`.${sub}`]) : json.module || json.main || 'index.js';
  if (!file) throw new Usage(`package ${name} has no ${spec}`);
  return import(pathToFileURL(path.join(dir, file)).href);
}

let IO;
export async function io() {
  if (IO) return IO;
  const C = await mod('@gltf-transform/core'), X = await mod('@gltf-transform/extensions'), { MeshoptDecoder } = await mod('meshoptimizer/decoder'), { MeshoptEncoder } = await mod('meshoptimizer/encoder'), dr = await mod('draco3dgltf');
  const quiet = new C.Logger(C.Logger.Verbosity.SILENT); C.Logger.DEFAULT_INSTANCE = quiet; await MeshoptDecoder.ready; await MeshoptEncoder.ready;
  IO = new C.NodeIO().setLogger(quiet).registerExtensions(X.ALL_EXTENSIONS).registerDependencies({ 'draco3d.decoder': await (dr.default || dr).createDecoderModule(), 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
  return IO;
}
export const sharp = async () => (await mod('sharp')).default;
export const mainScene = (doc) => doc.getRoot().getDefaultScene() || doc.getRoot().listScenes()[0];
// Compression is the last step of the chain: a file is always repaired uncompressed.
export function uncompress(doc) {
  const out = []; for (const e of doc.getRoot().listExtensionsUsed()) if (/draco|meshopt/i.test(e.extensionName)) { out.push(e.extensionName); e.dispose(); } return out;
}

// Chrome with glb_page.js inside, driven by glb_look.mjs and by glb_fix.mjs --hidden. The browser helper belongs to scenario-threejs-expert.
export async function viewer({ width = 900, height = 900, backend = 'webgl' } = {}) {
  const home = [process.env.TJ_HOME, path.join(HERE, '../../scenario-threejs-expert/scripts')].filter(Boolean).find((d) => fs.existsSync(path.join(d, 'tj_lib.mjs')));
  if (!home) throw new Usage('scenario-threejs-expert was not found beside this skill: install it, or set TJ_HOME to its scripts folder.');
  const lib = await import(pathToFileURL(path.join(home, 'tj_lib.mjs')).href), three = packageDir('three'), files = [];
  const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.wasm': 'application/wasm', '.glb': 'model/gltf-binary' };
  const page = `<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><style>body{margin:0}</style><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script><script type="module" src="/glb_page.js"></script>`;
  const srv = http.createServer((q, s) => {
    const u = decodeURIComponent(new URL(q.url, 'http://x').pathname), n = /^\/model\/(\d+)\//.exec(u); let f = null;
    if (u === '/') { s.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); return s.end(page); }
    if (u === '/glb_page.js') f = path.join(HERE, 'glb_page.js'); else if (n) f = files[+n[1]]; else if (u.startsWith('/three/') && !u.includes('..')) f = path.join(three, u.slice(7));
    if (!f || !fs.existsSync(f)) { s.writeHead(404); return s.end(); }
    s.writeHead(200, { 'content-type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(s);
  });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  let b; const errors = [];
  try {
    b = await lib.browser(); const p = await b.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    p.on('pageerror', (e) => errors.push(String(e))); p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
    await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction(() => window.GLB, null, { timeout: 30000 });
    return { errors, call: (name, ...a) => p.evaluate(([n, x]) => window.GLB[n](...x), [name, a]), url: (f) => `/model/${files.push(path.resolve(f)) - 1}/${encodeURIComponent(path.basename(f))}`, close: async () => { await b.close(); srv.close(); } };
  } catch (e) { await b?.close().catch(() => {}); srv.close(); srv.closeAllConnections(); throw e; } // the caller got no close(): an open server would keep the command running
}
