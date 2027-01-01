// tj_probe.js: injected into the page before any script (Playwright addInitScript). Works on any three.js page,
// bundled or not, because every renderer and scene announces itself on window.__THREE_DEVTOOLS__.
// The page may help by setting window.__TJ_APP = { ready: true, seek(t), cameras: {name: {position, target, fov}}, state() }.
(() => {
  if (window.__TJ) return;
  const cfg = window.__TJ_CFG || {};
  const real = { now: performance.now.bind(performance), raf: window.requestAnimationFrame.bind(window), Date: window.Date };

  // ---------- clock: live (real time) or held (time moves only when step() is called) ----------
  const clock = { held: !!cfg.hold, t: 0, off: 0 };
  const now = () => (clock.held ? clock.t : real.now() + clock.off);
  const epoch = cfg.hold ? 1767225600000 : real.Date.now() - real.now();
  performance.now = now;
  window.Date = class extends real.Date {
    constructor(...a) { if (a.length) super(...a); else super(epoch + now()); }
    static now() { return epoch + now(); }
  };
  if (cfg.seed !== undefined && cfg.seed !== null) {
    let s = cfg.seed >>> 0; window.__TJ_RESEED = () => { s = cfg.seed >>> 0; };
    Math.random = () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  // ready may be a boolean or a promise
  const appReady = (app) => { const v = app.ready; if (!v || typeof v.then !== 'function') return v; if (S.readyFrom !== v) { S.readyFrom = v; S.readyDone = false; v.then(() => { S.readyDone = true; }, (e) => { S.readyError = String(e && e.message || e); S.errors.push(`ready was rejected: ${S.readyError}`); }); } return S.readyDone; };
  if (cfg.noWebGPU) { try { delete Navigator.prototype.gpu; } catch { /* not configurable */ } try { Object.defineProperty(navigator, 'gpu', { value: undefined, configurable: true }); } catch { /* already gone */ } }

  // largest contentful paint and long tasks, in real time
  const vitals = { lcp: null, blocked: 0, longest: 0 };
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) vitals.lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true }); } catch { /* not supported */ }
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) { vitals.blocked += Math.max(0, e.duration - 50); vitals.longest = Math.max(vitals.longest, e.duration); } }).observe({ type: 'longtask', buffered: true }); } catch { /* not supported */ }

  // ---------- what reaches the graphics API: some costs of three.js show nowhere else ----------
  const api = { passes: 0, submits: 0, copies: 0, bufferWrites: 0, bufferBytes: 0, textureWrites: 0, mipmaps: 0, pipelines: 0 };
  const tap = (C, names, f) => { const P = C && C.prototype; if (P) for (const m of names) { const o = P[m]; if (typeof o === 'function') P[m] = function (...a) { f(a, m); return o.apply(this, a); }; } };
  const bytesOf = (d, from, size) => { if (!d || typeof d === 'number') return 0; const el = d.BYTES_PER_ELEMENT || 1; return size ? size * el : d.byteLength - (from || 0) * el; };
  tap(window.GPUCommandEncoder, ['beginRenderPass'], () => { api.passes++; }); tap(window.GPUCommandEncoder, ['copyTextureToTexture'], () => { api.copies++; }); tap(window.GPUQueue, ['submit'], () => { api.submits++; });
  tap(window.GPUQueue, ['writeBuffer'], (a) => { api.bufferWrites++; api.bufferBytes += bytesOf(a[2], a[3], a[4]); }); tap(window.GPUQueue, ['writeTexture', 'copyExternalImageToTexture'], () => { api.textureWrites++; });
  tap(window.GPUDevice, ['createRenderPipeline', 'createRenderPipelineAsync', 'createComputePipeline', 'createComputePipelineAsync'], () => { api.pipelines++; });
  tap(window.WebGL2RenderingContext, ['bindFramebuffer'], () => { api.passes++; }); tap(window.WebGL2RenderingContext, ['copyTexSubImage2D', 'copyTexImage2D', 'blitFramebuffer'], () => { api.copies++; }); tap(window.WebGL2RenderingContext, ['generateMipmap'], () => { api.mipmaps++; }); tap(window.WebGL2RenderingContext, ['linkProgram'], () => { api.pipelines++; });
  tap(window.WebGL2RenderingContext, ['bufferData', 'bufferSubData'], (a, m) => { const d = a[m === 'bufferData' ? 1 : 2]; if (typeof d !== 'number') { api.bufferWrites++; api.bufferBytes += bytesOf(d, a[3], a[4]); } }); tap(window.WebGL2RenderingContext, ['texImage2D', 'texSubImage2D', 'texSubImage3D', 'compressedTexSubImage2D', 'compressedTexSubImage3D'], () => { api.textureWrites++; });

  // ---------- frames ----------
  const S = { renderers: [], scenes: [], revisions: [], frames: [], total: 0, disposed: 0, firstDraw: null, lastAppFrame: null, override: null, errors: [], pumping: false };
  let cur = null, queue = [], ids = 0;
  const open = (t) => { cur = { t, cpu: 0, render: 0, renders: 0, calls: 0, tris: 0, lines: 0, points: 0, mainTris: -1, main: null }; };
  const close = (ts) => {
    if (!cur) return;
    if (cur.renders) { cur.dt = S.lastAppFrame === null ? 0 : ts - S.lastAppFrame; S.lastAppFrame = ts; S.total++; S.frames.push(cur); if (S.frames.length > 3000) S.frames.shift(); S.last = cur; if (cur.main) S.main = cur.main; }
    cur = null;
  };
  const run = (ts) => {
    const batch = queue; queue = []; open(ts);
    const c0 = real.now();
    for (const q of batch) { try { q.cb(ts); } catch (e) { S.errors.push(String((e && e.stack) || e).slice(0, 400)); setTimeout(() => { throw e; }); } }
    // a page that draws on demand has nothing queued: it can lend its draw function to the timings
    const app = window.__TJ_APP; if (S.pumping && !cur.renders && app && typeof app.draw === 'function') app.draw();
    cur.cpu = real.now() - c0; const f = cur; close(ts); return f;
  };
  window.requestAnimationFrame = (cb) => { queue.push({ id: ++ids, cb }); return ids; };
  window.cancelAnimationFrame = (id) => { queue = queue.filter((q) => q.id !== id); };
  const drive = () => { real.raf(drive); if (S.pumping) return; if (clock.held) clock.t += 1e-6; /* never 0: apps divide by dt */ if (queue.length) run(now()); };
  real.raf(drive);

  // ---------- three.js hooks ----------
  const bus = window.__THREE_DEVTOOLS__ || (window.__THREE_DEVTOOLS__ = new EventTarget());
  bus.addEventListener('register', (e) => S.revisions.push(e.detail.revision));
  bus.addEventListener('observe', (e) => {
    const o = e.detail;
    if (o.isScene) S.scenes.push(o);
    else if (o.isWebGLRenderer || o.isWebGPURenderer || o.isRenderer) hook(o);
  });
  const lens = new Map(); // camera -> { own, forced }: a view that sets a lens gives it back when the view ends
  const place = (cam, o) => {
    const M = cam.matrixWorld.constructor, V = cam.position.constructor;
    const p = new V(...o.position), t = new V(...(o.target || [0, 0, 0])), m = new M().lookAt(p, t, new V(...(o.up || [0, 1, 0]))).setPosition(p);
    if (cam.parent) { cam.parent.updateWorldMatrix(true, false); m.premultiply(cam.parent.matrixWorld.clone().invert()); }
    m.decompose(cam.position, cam.quaternion, cam.scale); cam.matrix.copy(m); cam.updateMatrixWorld(true);
    if (o.fov && cam.isPerspectiveCamera && cam.fov !== o.fov) { if (!lens.has(cam)) lens.set(cam, { own: cam.fov }); lens.get(cam).forced = cam.fov = o.fov; cam.updateProjectionMatrix(); }
  };
  function hook(r) {
    const gpu = !!r.isWebGPURenderer || !r.isWebGLRenderer; let depth = 0;
    S.renderers.push(r); if (typeof r.dispose === 'function') { const d = r.dispose; r.dispose = function (...a) { S.disposed++; return d.apply(this, a); }; }
    if (typeof r.copyFramebufferToTexture === 'function') { const copy = r.copyFramebufferToTexture; r.copyFramebufferToTexture = function (...a) { if (cur) { cur.copies = (cur.copies || 0) + 1; if (a.some((x) => x && x.isDepthTexture)) cur.depthCopies = (cur.depthCopies || 0) + 1; } return copy.apply(this, a); }; }
    const orig = r.render;
    r.render = function (scene, camera, ...rest) {
      const cam = camera && (camera.isPerspectiveCamera || camera.isOrthographicCamera);
      const user = scene && scene.isScene && cam;
      if (user && S.override && (!S.main || camera === S.main.camera)) place(camera, S.override);
      // render calls nest (reflectors, pass nodes): only the outermost one adds to the frame, and it alone may reset the counters
      const i = r.info.render, key = gpu ? 'drawCalls' : 'calls', auto = !gpu && depth === 0 && r.info.autoReset;
      if (auto) { r.info.reset(); r.info.autoReset = false; }
      const b = { c: i[key], t: i.triangles, l: i.lines, p: i.points }, c0 = real.now(); let out;
      depth++; try { out = orig.call(this, scene, camera, ...rest); } finally { depth--; if (auto) r.info.autoReset = true; }
      const loose = !cur; if (loose) open(now());
      const d = { c: i[key] - b.c, t: i.triangles - b.t, l: i.lines - b.l, p: i.points - b.p }; cur.renders++;
      if (depth === 0) { cur.render += real.now() - c0; cur.calls += d.c; cur.tris += d.t; cur.lines += d.l; cur.points += d.p; }
      if (user && d.t + d.p + d.l > cur.mainTris) { cur.mainTris = d.t + d.p + d.l; cur.main = { renderer: r, scene, camera, target: !!(r.getRenderTarget && r.getRenderTarget()) }; }
      if (S.firstDraw === null && cur.calls > 0) S.firstDraw = real.now();
      if (loose) { cur.cpu = cur.render; close(now()); }
      return out;
    };
  }

  // ---------- GPU sync and timing ----------
  const glOf = (r) => (r.isWebGLRenderer ? r.getContext() : r.backend && r.backend.gl) || null;
  const sync = async (r) => {
    const gl = glOf(r);
    if (gl) { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); return; }
    if (r.backend && r.backend.device) {
      let timer; const late = new Promise((ok) => { timer = setTimeout(() => { S.errors.push('the GPU did not finish within 30 s'); ok(); }, 30000); });
      try { await Promise.race([r.backend.device.queue.onSubmittedWorkDone(), late]); } finally { clearTimeout(timer); }
    }
  };
  const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
  // a pause without the 4 ms floor of setTimeout
  const breathe = () => new Promise((ok) => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); ok(); }; c.port2.postMessage(0); });
  // GPU time of fn(), as a promise: the caller keeps drawing meanwhile, because a GPU left idle between samples slows its clock
  function gpuTimed(r, fn) {
    if (r.isWebGLRenderer) {
      const gl = glOf(r), ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); if (!ext) { fn(); return Promise.resolve(null); }
      const q = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); try { fn(); } finally { gl.endQuery(ext.TIME_ELAPSED_EXT); }
      return (async () => { for (let i = 0; i < 100; i++) { await wait(4); if (gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) { const ns = gl.getQueryParameter(q, gl.QUERY_RESULT), bad = gl.getParameter(ext.GPU_DISJOINT_EXT); gl.deleteQuery(q); return bad ? null : ns / 1e6; } } return null; })();
    }
    if (!r.backend || !r.backend.beginTimer) { fn(); return Promise.resolve(null); }
    // r188 reads the queries back when the next frame starts, so ask for it here: awaiting alone would never return
    const m = r.backend.beginTimer(); fn(); const p = r.backend.endTimer(m); if (r.backend.resolveTimestamps) r.backend.resolveTimestamps();
    return Promise.race([p, wait(1500)]).then((o) => (o ? o.delta : null));
  }
  const med = (a) => { const s = a.filter((x) => x !== null && Number.isFinite(x)).sort((x, y) => x - y); return s.length ? s[s.length >> 1] : null; };

  // ---------- scene facts ----------
  const BYTES = { 1009: 1, 1010: 1, 1011: 2, 1012: 2, 1013: 4, 1014: 4, 1015: 4, 1016: 2 };
  const CHANNELS = { 1021: 1, 1022: 3, 1023: 4, 1028: 1, 1029: 1, 1030: 2, 1031: 2, 1033: 4 };
  const vram = (t) => {
    if (t.isCompressedTexture || t.isCompressedArrayTexture || t.isCompressedCubeTexture) return (Array.isArray(t.image) ? t.image : [t]).reduce((n, i) => n + (i.mipmaps || []).reduce((m, x) => m + ((x.data && x.data.byteLength) || 0), 0), 0);
    const im = Array.isArray(t.image) ? t.image[0] : t.image; if (!im) return 0;
    const w = im.videoWidth || im.naturalWidth || im.width || 0, h = im.videoHeight || im.naturalHeight || im.height || 0;
    return Math.round(w * h * (im.depth || 1) * (CHANNELS[t.format] || 4) * (BYTES[t.type] || 1) * (t.generateMipmaps ? 4 / 3 : 1) * (Array.isArray(t.image) ? t.image.length : 1));
  };
  const size = (t) => { const i = Array.isArray(t.image) ? t.image[0] : t.image; return i ? [i.videoWidth || i.naturalWidth || i.width || 0, i.videoHeight || i.naturalHeight || i.height || 0] : [0, 0]; };
  const trisOf = (o) => { const g = o.geometry; if (!g || !g.attributes || !g.attributes.position) return 0; const n = Math.min((g.index ? g.index.count : g.attributes.position.count), g.drawRange.count) / 3; return Math.round(n * (o.isInstancedMesh ? o.count : 1)); };
  // triangles of a BatchedMesh, instance by instance
  const batchTris = (o) => { let n = 0; try { for (let i = 0; i < o.instanceCount; i++) if (o.getVisibleAt(i)) n += o.getGeometryRangeAt(o.getGeometryIdAt(i)).count / 3; } catch { return 0; } return Math.round(n); };
  // share of triangles whose winding disagrees with their normals, and share of mirrored copies: both are drawn inside out
  function insideOut(o) {
    const g = o.geometry, p = g.attributes.position, nr = g.attributes.normal, out = { against: 0, mirrored: 0 }; if (!p || !p.array) return out;
    const V = o.position.constructor, M = o.matrix.constructor, a = new V(), b = new V(), c = new V(), n = new V(), m = new M(), at = (i) => (g.index ? g.index.getX(i) : i);
    if (nr && !o.isBatchedMesh) { const total = Math.floor((g.index ? g.index.count : p.count) / 3), step = Math.max(1, Math.floor(total / 1500)); let bad = 0, seen = 0; for (let t = 0; t < total; t += step) { const i = at(t * 3), j = at(t * 3 + 1), k = at(t * 3 + 2); a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, j).sub(a); c.fromBufferAttribute(p, k).sub(a); b.cross(c); if (b.lengthSq() < 1e-20) continue; n.fromBufferAttribute(nr, i); seen++; if (b.dot(n) < 0) bad++; } out.against = seen ? bad / seen : 0; }
    if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, m); if (m.determinant() < 0) out.mirrored++; }
    if (o.isBatchedMesh) try { for (let i = 0; i < o.instanceCount; i++) if (o.getVisibleAt(i) && o.getMatrixAt(i, m).determinant() < 0) out.mirrored++; } catch { /* deleted instance */ }
    return out;
  }
  const COLOR_SLOTS = ['map', 'emissiveMap', 'sheenColorMap', 'specularColorMap'];
  const DATA_SLOTS = ['normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'bumpMap', 'displacementMap', 'alphaMap', 'clearcoatNormalMap', 'clearcoatRoughnessMap', 'transmissionMap', 'thicknessMap', 'iridescenceMap', 'anisotropyMap'];
  const label = (o) => { const p = []; for (let n = o; n && !n.isScene; n = n.parent) p.unshift(n.name || n.type); return p.slice(-4).join('/'); };

  function audit() {
    if (!S.main) return { error: 'no scene rendered yet' };
    const { scene, camera, renderer } = S.main;
    const find = [], add = (severity, rule, where, message) => find.push({ severity, rule, where, message });
    const f = { objects: 0, meshes: 0, instanced: 0, batched: 0, bundled: 0, skinned: 0, points: 0, lights: 0, shadowLights: 0, transparent: 0, triangles: 0, materials: 0, geometries: 0, textures: 0, textureBytes: 0 };
    const mats = new Set(), geos = new Set(), texs = new Map(), pairs = new Map(), byGeo = new Map(), byMat = new Map(), heavy = [];
    let castShadow = 0, receiveShadow = 0, shadeable = 0;
    scene.updateMatrixWorld();
    scene.traverse((o) => {
      f.objects++;
      if (o.matrixWorld.elements.some((x) => !Number.isFinite(x))) add('error', 'nan-matrix', label(o), 'world matrix holds NaN or Infinity');
      if (o.isLight) { f.lights++; if (o.castShadow) { f.shadowLights++; const s = o.shadow, c = s && s.camera; if (c && c.isOrthographicCamera) { const w = c.right - c.left, px = s.mapSize.x / w; if (px < 20) add('warn', 'shadow-density', label(o), `shadow camera is ${w.toFixed(1)} units wide on a ${s.mapSize.x} map: ${px.toFixed(1)} texels per unit; fit the frustum before raising the map size`); } } }
      if (!(o.isMesh || o.isPoints || o.isLine || o.isSprite) || !o.visible) return;
      f.meshes++; if (o.isInstancedMesh) f.instanced++; if (o.isBatchedMesh) f.batched++; if (o.isSkinnedMesh) f.skinned++; if (o.isPoints) f.points++; if (o.castShadow) castShadow++; if (o.receiveShadow) receiveShadow++; if ((Array.isArray(o.material) ? o.material : [o.material]).some((m) => m && (m.lights === true || m.isMeshStandardMaterial || m.isMeshLambertMaterial || m.isMeshPhongMaterial || m.isMeshToonMaterial))) shadeable++;
      const t = o.isBatchedMesh ? batchTris(o) : o.isMesh ? trisOf(o) : 0;
      if (o.isMesh && o.geometry && !(o.material && o.material.side === 2)) { const w = insideOut(o); if (w.mirrored) add('error', 'mirrored-copies', label(o), `${w.mirrored} copies have a negative scale: they are drawn inside out. Mirror the geometry and flip its winding instead`); if (w.against > 0.5) add('error', 'normals-against-faces', label(o), `${Math.round(w.against * 100)}% of the triangles turn away from their normals: faces vanish or light comes from the wrong side`); } f.triangles += t; if (t) heavy.push([t, label(o)]);
      if (o.geometry) geos.add(o.geometry);
      const ms = Array.isArray(o.material) ? o.material : [o.material];
      if (ms.length > 1) add('info', 'multi-material', label(o), `${ms.length} material groups: one draw call each`);
      for (const m of ms) {
        if (!m) continue; if (!mats.has(m) && m.isNodeMaterial && m.premultipliedAlpha && m.transparent) add('warn', 'premultiplied-node-material', label(o), 'premultipliedAlpha on a node material multiplies the color once more. If your color is already multiplied, embers vanish and smoke turns dark: use CustomBlending with OneFactor and OneMinusSrcAlphaFactor');
        if (!mats.has(m) && m.transparent && m.side === 2 && !m.forceSinglePass && !o.isSprite) add('info', 'transparent-two-passes', label(o), 'transparent and double-sided: drawn twice. forceSinglePass = true when order does not show');
        mats.add(m); if (m.transparent) f.transparent++;
        const k = (o.geometry ? o.geometry.uuid : '') + m.uuid; if (o.isMesh && !o.isInstancedMesh && !o.isBatchedMesh && !o.isSkinnedMesh) { const e = pairs.get(k) || { n: 0, where: label(o) }; e.n++; pairs.set(k, e); if (o.geometry) { const g = byGeo.get(o.geometry) || { n: 0, mats: new Set(), where: label(o) }; g.n++; g.mats.add(m); byGeo.set(o.geometry, g); const h = byMat.get(m) || { n: 0, geos: new Set(), where: label(o) }; h.n++; h.geos.add(o.geometry); byMat.set(m, h); } }
        for (const s of Object.keys(m)) { const x = m[s]; if (x && x.isTexture && !texs.has(x)) texs.set(x, { slot: s, mat: m.name || m.type }); }
      }
      if (o.matrixWorld.determinant() < 0 && o.isInstancedMesh) add('warn', 'negative-scale-instances', label(o), 'mirrored instanced mesh: faces are drawn inside out');
    });
    for (const [t, w] of texs) {
      const [x, y] = size(t); f.textures++; f.textureBytes += vram(t);
      if (COLOR_SLOTS.includes(w.slot) && t.colorSpace !== 'srgb' && t.type === 1009 && !t.isRenderTargetTexture && !(t.userData && t.userData.linear)) add('error', 'color-texture-not-srgb', `${w.mat}.${w.slot}`, `colorSpace is "${t.colorSpace}": colors come out washed; set THREE.SRGBColorSpace. Only a map whose values were computed as linear multipliers of material.color keeps it: declare it with texture.userData.linear = true`);
      if (DATA_SLOTS.includes(w.slot) && t.colorSpace === 'srgb') add('error', 'data-texture-srgb', `${w.mat}.${w.slot}`, 'data map flagged sRGB: values are bent; use NoColorSpace');
      if (Math.max(x, y) > 2048) add('warn', 'texture-over-2k', `${w.mat}.${w.slot}`, `${x}x${y}, about ${(vram(t) / 1048576).toFixed(0)} MB on the GPU`);
      if (!t.isCompressedTexture && x * y >= 1024 * 1024 && !t.isRenderTargetTexture && !t.isDataTexture) w.big = true;
    }
    const big = [...texs.values()].filter((w) => w.big).length; if (big > 4) add('info', 'uncompressed-textures', 'scene', `${big} textures of 1K or more are uncompressed on the GPU: KTX2 cuts their memory 4 to 8 times`);
    for (const e of pairs.values()) if (e.n >= 20) add('warn', 'repeat-not-instanced', e.where, `${e.n} meshes share one geometry and one material: use InstancedMesh`);
    for (const e of byGeo.values()) if (e.n >= 20 && e.mats.size > 1 && e.n / e.mats.size < 20) add('warn', 'repeat-many-materials', e.where, `${e.n} meshes share one geometry but use ${e.mats.size} materials: one InstancedMesh with a color per instance, or a palette texture`);
    for (const e of byMat.values()) if (e.geos.size >= 40) add('info', 'one-material-many-geometries', e.where, `${e.geos.size} geometries share one material: merge what never moves, or use BatchedMesh`);
    f.bundled = bundled(scene); if (f.bundled) add('info', 'bundled-draws', 'scene', `${f.bundled} meshes are drawn from render bundles: the draw call count does not include them`);
    if (mats.size > 60) add('warn', 'many-materials', 'scene', `${mats.size} materials: share them, one program and fewer state changes`);
    // a scene can pass every other check with no shadow at all: things then float
    if (f.lights && shadeable > 1) { const why = renderer.shadowMap && !renderer.shadowMap.enabled ? 'renderer.shadowMap.enabled is false' : !f.shadowLights ? 'no light has castShadow' : !castShadow ? 'no mesh has castShadow' : !receiveShadow ? 'no mesh has receiveShadow' : null; if (why) add('warn', 'no-cast-shadow', 'scene', `nothing casts a shadow on screen (${why}): fine only when the light is baked`); }
    if (f.shadowLights > 2) add('warn', 'many-shadow-lights', 'scene', `${f.shadowLights} shadow-casting lights: each redraws ${castShadow} casters (a point light six times)`);
    if (camera.isPerspectiveCamera && camera.far / camera.near > 1e5) add('warn', 'depth-range', 'camera', `near ${camera.near}, far ${camera.far}: ratio over 100,000 gives z-fighting; raise near, or use a reversed depth buffer`);
    const metal = [...mats].some((m) => m.metalness > 0.5); if (metal && !scene.environment && ![...mats].some((m) => m.envMap)) add('error', 'metal-without-environment', 'scene', 'metals reflect nothing: set scene.environment');
    if (renderer.toneMapping === 0 && mats.size) add('info', 'no-tone-mapping', 'renderer', 'toneMapping is NoToneMapping: highlights clip per channel; choose one on purpose');
    f.materials = mats.size; f.geometries = geos.size;
    heavy.sort((a, b) => b[0] - a[0]);
    return { facts: f, heaviest: heavy.slice(0, 8).map(([t, w]) => ({ triangles: t, where: w })), findings: find };
  }

  const bundled = (scene) => { let n = 0; scene.traverse((o) => { if (o.isBundleGroup) o.traverse((x) => { if (x.isMesh || x.isPoints || x.isLine) n++; }); }); return n; };

  // bounds of what is really there: skydomes and ground planes many times larger than the median mesh are left out
  function bounds(name) {
    if (!S.main) return null;
    const { scene } = S.main, V = scene.position.constructor, list = [];
    const root = name ? scene.getObjectByName(name) : scene; if (!root) return null;
    const BACK = /^(?:floor|ground|sky|sea|backdrop|terrain|water)/i;
    root.traverse((o) => {
      if (!name && (o.userData.backdrop || BACK.test(o.name))) return;
      if (!o.isMesh || !o.visible || !o.geometry || !o.geometry.attributes.position) return;
      const g = o.isInstancedMesh || o.isSkinnedMesh || o.isBatchedMesh ? o : o.geometry; if (!g.boundingBox) { try { g.computeBoundingBox(); } catch { return; } }
      if (!g.boundingBox) return; const b = g.boundingBox.clone().applyMatrix4(o.matrixWorld), s = new V(); b.getSize(s); if (Number.isFinite(s.length())) list.push({ b, r: s.length() / 2 });
    });
    if (!list.length) return null;
    const m = med(list.map((x) => x.r)), keep = name ? list : list.filter((x) => x.r <= Math.max(m * 12, 1e-6)), all = (keep.length ? keep : list);
    const box = all[0].b.clone(); all.forEach((x) => box.union(x.b)); const c = new V(), s = new V(); box.getCenter(c); box.getSize(s);
    return { center: c.toArray(), size: s.toArray(), radius: s.length() / 2, min: box.min.toArray(), max: box.max.toArray() };
  }

  const q = (a, p) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.min(s.length - 1, Math.floor(p * s.length))] : null; };
  const r2 = (x) => (x === null || x === undefined ? null : Math.round(x * 100) / 100);

  window.__TJ = {
    S, audit, bounds,
    status() {
      const app = window.__TJ_APP || {}, m = S.main, r = m && m.renderer, l = S.last;
      let backend = null; if (r) backend = r.isWebGLRenderer ? 'webgl2 (WebGLRenderer)' : r.backend && r.backend.isWebGPUBackend ? 'webgpu (WebGPURenderer)' : 'webgl2 (WebGPURenderer fallback)';
      return { revisions: S.revisions, renderers: S.renderers.length, frames: S.total, drew: !!(l && l.calls), calls: l && l.calls, tris: l && Math.round(l.tris), appReady: appReady(app), readyError: S.readyError, hasSeek: typeof app.seek === 'function', cameras: app.cameras ? Object.keys(app.cameras) : [], backend, errors: S.errors.slice(0, 5), mem: r ? { textures: r.info.memory.textures, geometries: r.info.memory.geometries } : null };
    },
    hold() { if (!clock.held) { clock.t = real.now() + clock.off; clock.held = true; } },
    release() { if (clock.held) { clock.off = clock.t - real.now(); clock.held = false; } },
    // advance n frames of dt milliseconds with the clock held, waiting for the GPU after each batch
    async step(n = 1, dt = 1000 / 60) {
      this.hold(); if (!S.stepped && window.__TJ_RESEED) window.__TJ_RESEED(); S.stepped = true; S.pumping = true; let f = null;
      try { for (let i = 0; i < n; i++) { clock.t += dt; f = run(clock.t); if (i % 8 === 7) { await wait(0); } } if (S.main) await sync(S.main.renderer); } finally { S.pumping = false; }
      return f && { calls: f.calls, tris: f.tris };
    },
    seek(t) { const a = window.__TJ_APP; return a && a.seek ? a.seek(t) : null; },
    view(o) { S.override = o; if (!o || !o.fov) { for (const [cam, l] of lens) if (cam.fov === l.forced) { cam.fov = l.own; cam.updateProjectionMatrix(); } lens.clear(); } },
    camera() { const c = S.main && S.main.camera; if (!c) return null; c.updateMatrixWorld(); const e = c.matrixWorld.elements; return { position: [e[12], e[13], e[14]], direction: [-e[8], -e[9], -e[10]], fov: c.fov, near: c.near, far: c.far, aspect: c.aspect }; },
    paced() {
      const fs = S.frames.slice(1), dt = fs.map((f) => f.dt).filter((x) => x > 0);
      return { frames: fs.length, medianMs: r2(q(dt, 0.5)), p95Ms: r2(q(dt, 0.95)), worstMs: r2(q(dt, 1)), over50: dt.filter((x) => x > 50).length };
    },
    clear() { S.frames.length = 0; },
    // true cost of a frame, free of the display cap: run app frames back to back and wait for the GPU each time
    async cost(n = 40) {
      if (!S.main) return null; const r = S.main.renderer, cpu = [], gpu = [], serial = [], rend = [], was = clock.held; let drawn = 0; this.hold(); S.pumping = true;
      try {
        for (let i = 0; i < n; i++) { clock.t += 1000 / 60; const a = real.now(); const f = run(clock.t); await sync(r); serial.push(real.now() - a); cpu.push(f.cpu); rend.push(f.render); if (f.renders) drawn++; if (i % 10 === 9) await wait(0); }
        const timed = []; for (let i = 0; i < n; i++) { clock.t += 1000 / 60; try { timed.push(gpuTimed(r, () => run(clock.t))); } catch { timed.push(null); } await sync(r); }
        gpu.push(...(await Promise.all(timed)).slice(n >> 2));
      } finally { S.pumping = false; if (!was) this.release(); }
      const st = await this.steady(), sustainedMs = st.best, c = med(cpu), g = med(gpu), draw = med(rend);
      const bound = sustainedMs < 3 ? 'nothing (under 3 ms)' : c >= sustainedMs * 0.7 ? 'main thread' : 'to separate';
      const perFrame = await this.calls(), l = S.last; return { sustainedMs: r2(sustainedMs), sustainedTries: st.tries, busyMachine: Math.max(...st.tries) > 1.5 && st.spread > 1.5, framesDrawn: drawn, bound, cpuMs: r2(c), renderMs: r2(draw), appMs: r2(Math.max(0, c - draw)), cpuP95: r2(q(cpu, 0.95)), gpuMs: r2(g), serialMs: r2(med(serial)), ...(bundled(S.main.scene) ? { bundledMeshes: bundled(S.main.scene) } : {}), drawCalls: l.calls, triangles: Math.round(l.tris), renderPasses: l.renders, screenCopies: l.copies || 0, depthCopies: l.depthCopies || 0, perFrame };
    },
    // calls per frame once everything is settled
    async calls(n = 10) {
      await this.sustained(6); const a = { ...api }; await this.sustained(n); const o = {}; for (const k in api) o[k] = Math.round(((api[k] - a[k]) / n) * 10) / 10;
      o.bufferKB = Math.round(o.bufferBytes / 102.4) / 10; delete o.bufferBytes; return o;
    },
    // time per frame when frames follow each other without a pause: the real ceiling, GPU process included
    async sustained(n = 60) {
      // WebGL: frames sent without a break can end in one render pass, where the last one hides the others and only it is shaded. A flush after each keeps them apart
      const r = S.main.renderer, gl = glOf(r), was = clock.held; this.hold(); S.pumping = true;
      try { await sync(r); const a = real.now(); for (let i = 0; i < n; i++) { clock.t += 1000 / 60; run(clock.t); if (gl) gl.flush(); if (i % 3 === 2) await breathe(); } await sync(r); return (real.now() - a) / n; } finally { S.pumping = false; if (!was) this.release(); }
    },
    // the best of several tries is the cost of the page; the gap between tries is the rest of the machine
    async steady(tries = 5, n = 24) {
      const a = []; for (let i = 0; i < tries; i++) { a.push(await this.sustained(n)); await wait(120); }
      return { best: Math.min(...a), spread: Math.max(...a) / Math.max(0.1, Math.min(...a)), tries: a.map(r2) };
    },
    // for a page that sets its own pixel ratio: ask its renderer for half of it, then put it back. A composer keeps its own size
    async halfPixels() {
      const r = S.main.renderer, el = r.domElement, w = el.width, old = r.getPixelRatio(); r.setPixelRatio(old / 2); const changed = el.width < w * 0.8;
      try { await this.sustained(6); return changed ? r2((await this.steady(3)).best) : null; } finally { r.setPixelRatio(old); }
    },
    // cost of one object or effect: the same frame with and without it, turn by turn, so that the rest of the machine weighs on both
    async toggle(name, rounds = 5) {
      const o = S.main && S.main.scene.getObjectByName(name); if (!o) return null; const was = o.visible, on = [], off = [];
      try { for (let i = 0; i < rounds; i++) { o.visible = true; on.push(await this.sustained(24)); o.visible = false; off.push(await this.sustained(24)); await wait(60); } } finally { o.visible = was; }
      const a = Math.min(...on), z = Math.min(...off); return { name, withMs: r2(a), withoutMs: r2(z), costMs: r2(a - z), triesWith: on.map(r2), triesWithout: off.map(r2) };
    },
    // same draw calls with one triangle each: what remains is the cost of the calls
    async fewVertices() {
      const old = new Map(); S.main.scene.traverse((o) => { if (o.geometry && !old.has(o.geometry)) old.set(o.geometry, { ...o.geometry.drawRange }); });
      old.forEach((_, g) => g.setDrawRange(0, 3)); try { return r2((await this.steady(3)).best); } finally { old.forEach((d, g) => g.setDrawRange(d.start, d.count)); }
    },
    // objects that start hidden (menus, effects, next rooms) are compiled and uploaded when they first appear: show them all once and time it
    async reveal() {
      if (!S.main) return null; const { scene, renderer: r } = S.main, hidden = [];
      scene.traverse((o) => { if (o.visible || o.isLight) return; let light = false, draws = false; o.traverse((x) => { light = light || x.isLight; draws = draws || x.isMesh || x.isPoints || x.isLine || x.isSprite; }); if (draws && !light) hidden.push(o); });
      if (!hidden.length) return { hidden: 0, hitchMs: 0 };
      const was = clock.held, frame = async () => { hidden.forEach((o) => { o.visible = true; }); clock.t += 1000 / 60; const a = real.now(); run(clock.t); await sync(r); return real.now() - a; };
      this.hold(); S.pumping = true; let first, second; try { first = await frame(); second = await frame(); } finally { hidden.forEach((o) => { o.visible = false; }); S.pumping = false; if (!was) this.release(); }
      return { hidden: hidden.length, firstMs: r2(first), secondMs: r2(second), hitchMs: r2(Math.max(0, first - second)), sample: hidden.slice(0, 4).map(label) };
    },
    vitals: () => ({ lcpMs: r2(vitals.lcp), blockedMs: Math.round(vitals.blocked), longestTaskMs: Math.round(vitals.longest) }),
    // leak test: the page leaves its scene and comes back n times. Counts must be the same after the second and the last return.
    async cycles(n = 5) {
      const a = window.__TJ_APP || {}, r = S.main && S.main.renderer; if (typeof a.mount !== 'function' || typeof a.unmount !== 'function' || !r) return null;
      const KEYS = ['textures', 'geometries', 'attributes', 'programs', 'total'], made = S.renderers.length, gone = S.disposed, out = []; for (let i = 0; i < n; i++) { await a.unmount(); await wait(50); await a.mount(); await wait(300); const m = (S.main ? S.main.renderer : r).info.memory; const programs = r.isWebGLRenderer ? (S.main.renderer.info.programs || []).length : m.programs; out.push({ ...m, programs }); }
      // counters start again with a new renderer, so renderers are counted too
      const x = out[Math.min(1, n - 1)], y = out[n - 1], grew = {}; for (const k of KEYS) if (Number.isFinite(x[k]) && Number.isFinite(y[k])) grew[k] = y[k] - x[k];
      return { cycles: n, grew, renderersMade: S.renderers.length - made, renderersDisposed: S.disposed - gone };
    },
    // context loss, as a phone does it: take the WebGL context away, give it back, and see whether the page draws again without errors
    async loss() {
      const r = S.main && S.main.renderer, gl = r && glOf(r), ext = gl && gl.getExtension('WEBGL_lose_context'); if (!ext) return { tested: false, why: gl ? 'no WEBGL_lose_context' : 'not a WebGL context' };
      const errs = S.errors.length; ext.loseContext(); await wait(500); try { ext.restoreContext(); } catch { /* the page may have replaced the canvas */ } await wait(1000);
      const now2 = S.main.renderer, before = S.total; await wait(1000); const l = S.last;
      return { tested: true, framesAfter: S.total - before, drawsAfter: l ? l.calls : 0, newRenderer: now2 !== r, lost: !!(glOf(now2) && glOf(now2).isContextLost()), errors: S.errors.slice(errs, errs + 3) };
    },
    // hitch test: turn the camera a full circle twice. The first turn compiles and uploads what was never on screen, the second shows the normal cost.
    async turn(steps = 24) {
      if (!S.main) return null; const c = S.main.camera, r = S.main.renderer, V = c.position.constructor; c.updateWorldMatrix(true, false); const p = new V().setFromMatrixPosition(c.matrixWorld), d = new V(); c.getWorldDirection(d); const yaw = Math.atan2(d.x, d.z), pitch = Math.asin(Math.max(-0.95, Math.min(0.95, d.y))), old = S.override, was = clock.held, laps = [[], []];
      this.hold(); S.pumping = true;
      try { for (const lap of laps) for (let i = 1; i <= steps; i++) { const a = yaw + (i / steps) * Math.PI * 2, k = Math.cos(pitch); S.override = { position: p.toArray(), target: [p.x + Math.sin(a) * k, p.y + Math.sin(pitch), p.z + Math.cos(a) * k] }; clock.t += 1000 / 60; const t = real.now(); run(clock.t); await sync(r); lap.push(real.now() - t); if (i % 6 === 0) await wait(0); } } finally { S.pumping = false; S.override = old; if (!was) this.release(); }
      return { firstTurnWorstMs: r2(q(laps[0], 1)), secondTurnWorstMs: r2(q(laps[1], 1)), hitchMs: r2(Math.max(0, q(laps[0], 1) - q(laps[1], 1))), extraMs: r2(Math.max(0, laps[0].reduce((x, y) => x + y, 0) - laps[1].reduce((x, y) => x + y, 0))) };
    },
    memory() {
      if (!S.main) return null; const r = S.main.renderer, m = r.info.memory, a = audit(), gl = r.isWebGLRenderer ? glOf(r) : null, el = r.domElement, samples = Math.max(1, gl ? gl.getParameter(gl.SAMPLES) : r.samples || 0);
      let shadow = 0; S.main.scene.traverse((o) => { if (o.isLight && o.castShadow && o.shadow && o.shadow.map) { const x = o.shadow.map; shadow += x.width * x.height * 4 * (o.isPointLight ? 6 : 1); } });
      const scn = ['environment', 'background'].map((k) => S.main.scene[k]).filter((x) => x && x.isTexture).reduce((n, x) => n + vram(x), 0);
      return { geometries: m.geometries, textures: m.textures, programs: r.isWebGLRenderer ? (r.info.programs || []).length : m.programs, gpuBytes: m.total || null, canvasBytes: el.width * el.height * 8 * samples + (samples > 1 ? el.width * el.height * 4 : 0), samples, textureBytes: m.texturesSize || (a.facts && a.facts.textureBytes + scn + shadow) || null, textureBytesFrom: m.texturesSize ? 'renderer.info' : 'estimate: materials, environment and shadow maps, no render targets', jsHeap: performance.memory ? performance.memory.usedJSHeapSize : null };
    },
    now: () => real.now(), // the real clock, while performance.now is held
    firstDraw: () => S.firstDraw,
    // the page's own mark for the first picture a visitor can use: performance.mark('first-picture')
    firstPicture: () => { const m = performance.getEntriesByName('first-picture')[0]; return m ? Math.round(m.startTime) : null; },
  };
})();
