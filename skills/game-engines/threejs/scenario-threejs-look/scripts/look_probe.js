// look_probe.js: a photographer's light meter inside any three.js page. Needs the lead's tj_probe.js in the page first
// (scenario-threejs-expert), which finds the renderer, the scene and the camera, in minified builds too.
// Everything it changes (materials, light intensities, tone mapping, fog) is put back before it returns.
(() => {
  if (window.__LOOK) return;
  const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
  const lum = (r, g, b) => 0.2126 * r + 0.7152 * g + 0.0722 * b;
  const round = (x, n = 3) => (Number.isFinite(x) ? +x.toFixed(n) : null);
  const quant = (sorted, p) => sorted[Math.min(sorted.length - 1, Math.floor(p * sorted.length))];
  // WebGPURenderer uploads light values once per animation frame: a change read in the same tick shows the old light
  const settle = async () => { for (let i = 0; i < 2; i++) await new Promise((r) => requestAnimationFrame(r)); };
  const label = (o) => { const p = []; for (let n = o; n && !n.isScene; n = n.parent) p.unshift(n.name || n.type); return p.slice(-3).join('/'); };
  const climb = (obj, method) => { let P = Object.getPrototypeOf(obj), hit = null; while (P && P !== Object.prototype) { if (Object.prototype.hasOwnProperty.call(P, method)) hit = P; P = Object.getPrototypeOf(P); } return hit && hit.constructor; };
  const main = () => { const m = window.__TJ && window.__TJ.S.main; if (!m) throw new Error('no scene rendered yet'); return m; };
  const shown = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
  const mats = (o) => (Array.isArray(o.material) ? o.material : [o.material]).filter(Boolean);
  const isGlass = (m) => (m.transparent && (m.opacity < 0.95 || m.blending === 2 || m.blending === 5 || m.isShadowMaterial)) || m.transmission > 0;

  // the page may be bundled: take the constructors from the objects that are already there
  function kit(scene) {
    const T = (window.__TJ_APP && window.__TJ_APP.THREE) || window.THREE;
    if (T && T.Mesh && T.MeshStandardMaterial) return { Mesh: T.Mesh, Geometry: T.BufferGeometry, Material: T.MeshStandardMaterial };
    let mesh = null, std = null;
    scene.traverse((o) => { if (!o.isMesh) return; mesh = mesh || o; for (const m of mats(o)) if (m.isMeshStandardMaterial && (!std || std.isMeshPhysicalMaterial)) std = m; });
    if (!mesh || !std) throw new Error('the meter needs one MeshStandardMaterial or MeshPhysicalMaterial in the scene, or window.__TJ_APP.THREE = THREE');
    const Material = std.isMeshPhysicalMaterial ? Object.getPrototypeOf(std.constructor) : std.constructor;
    return { Mesh: climb(mesh, 'updateMorphTargets') || mesh.constructor, Geometry: climb(mesh.geometry, 'setIndex'), Material };
  }
  function sphere(K, r, w = 64, h = 48) {
    const g = new K.Geometry(), pos = [], nor = [], uv = [], ix = [];
    for (let y = 0; y <= h; y++) for (let x = 0; x <= w; x++) { const a = (x / w) * Math.PI * 2, b = (y / h) * Math.PI, n = [-Math.cos(a) * Math.sin(b), Math.cos(b), Math.sin(a) * Math.sin(b)]; nor.push(...n); pos.push(n[0] * r, n[1] * r, n[2] * r); uv.push(x / w, 1 - y / h); }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const a = y * (w + 1) + x, b = a + w + 1; ix.push(a, b, a + 1, b, b + 1, a + 1); }
    g.setIndex(ix); const A = Object.getPrototypeOf(g.index.constructor);
    g.setAttribute('position', new A(new Float32Array(pos), 3)); g.setAttribute('normal', new A(new Float32Array(nor), 3)); g.setAttribute('uv', new A(new Float32Array(uv), 2)); return g;
  }

  // run fn with a linear, untouched output, then restore the renderer and the scene
  async function neutral(fn, { fog = true, background = false } = {}) {
    const { renderer: r, scene: s } = main(), keep = { tm: r.toneMapping, ex: r.toneMappingExposure, fog: s.fog, fogNode: s.fogNode, bg: s.background, bgNode: s.backgroundNode, om: s.overrideMaterial, rt: r.getRenderTarget(), ac: r.autoClear, main: window.__TJ.S.main, mrt: r.getMRT ? r.getMRT() : undefined };
    if (fog) { s.fog = null; if ('fogNode' in s) s.fogNode = null; }
    if (background) { s.background = null; if ('backgroundNode' in s) s.backgroundNode = null; }
    let clear = null; if (background) { let C = null; s.traverse((o) => { if (!C && o.isMesh) for (const m of mats(o)) if (m.color) C = m.color.constructor; }); if (C) { clear = [r.getClearColor(new C()), r.getClearAlpha()]; r.setClearColor(new C(0, 0, 0), 0); } }
    s.overrideMaterial = null; r.setRenderTarget(null); if (r.setMRT) r.setMRT(null); r.autoClear = true;
    r.toneMapping = 1; /* LinearToneMapping: exposure only, then a clamp */ r.toneMappingExposure = 1;
    try { return await fn(r, s); } finally {
      r.toneMapping = keep.tm; r.toneMappingExposure = keep.ex; s.fog = keep.fog; if ('fogNode' in s) s.fogNode = keep.fogNode; s.background = keep.bg; if ('backgroundNode' in s) s.backgroundNode = keep.bgNode; s.overrideMaterial = keep.om; r.setRenderTarget(keep.rt); if (r.setMRT) r.setMRT(keep.mrt || null); r.autoClear = keep.ac; if (clear) r.setClearColor(clear[0], clear[1]); window.__TJ.S.main = keep.main; await settle();
    }
  }
  const canvasOf = () => main().renderer.domElement;
  // read in the same tick as the render: neither canvas keeps its picture afterwards
  function read(r, s, c) { r.render(s, c); const cv = r.domElement, k = Math.min(1, 1600 / cv.width), w = Math.round(cv.width * k), h = Math.round(cv.height * k), o = new OffscreenCanvas(w, h), x = o.getContext('2d', { willReadFrequently: true }); if (k < 1) x.imageSmoothingEnabled = false; x.drawImage(cv, 0, 0, w, h); return { w, h, d: x.getImageData(0, 0, w, h).data, url: () => { const e = document.createElement('canvas'); e.width = w; e.height = h; e.getContext('2d').drawImage(o, 0, 0); return e.toDataURL('image/png'); } }; }
  // bracket two exposures, as a photographer does: linear values from about 0.0003 to 16
  async function hdr(r, s, c) {
    r.toneMappingExposure = 1; await settle(); const a = read(r, s, c); r.toneMappingExposure = 1 / 16; await settle(); const b = read(r, s, c); r.toneMappingExposure = 1;
    const L = new Float32Array(a.w * a.h), rgb = new Float32Array(L.length * 3); for (let i = 0; i < L.length; i++) { for (let j = 0; j < 3; j++) { const p = a.d[i * 4 + j]; rgb[i * 3 + j] = p < 250 ? lin(p) : lin(b.d[i * 4 + j]) * 16; } L[i] = lum(rgb[i * 3], rgb[i * 3 + 1], rgb[i * 3 + 2]); } return { w: a.w, h: a.h, L, rgb };
  }

  const lightsOf = (s) => { const l = []; s.traverse((o) => { if (o.isLight && shown(o) && o.intensity > 0) l.push(o); }); return l; };
  const ambient = (l) => l.isAmbientLight || l.isHemisphereLight || l.isLightProbe || /Probe/.test(l.type);

  // ---------- 1. the ball: how much light, from where, in which proportion ----------
  // at: where the subject stands. subject: name of the object that the ball replaces. Without both, the ball stands at the center of what is drawn.
  // No name given: the subject is what the camera frames whole. Ground, walls and sky run out of the frame, so they drop out by themselves.
  function box(subject) {
    if (subject) return window.__TJ.bounds(subject);
    const { scene, camera } = main(), V = camera.position.constructor, u = [], p = new V(); camera.updateMatrixWorld();
    scene.traverse((o) => {
      if (!o.isMesh || !shown(o) || !o.geometry) return; const g = o.isInstancedMesh || o.isSkinnedMesh || o.isBatchedMesh ? o : o.geometry; if (!g.boundingBox) { try { g.computeBoundingBox(); } catch { return; } } if (!g.boundingBox || g.boundingBox.isEmpty()) return;
      const x = g.boundingBox.clone().applyMatrix4(o.matrixWorld); for (let i = 0; i < 8; i++) { p.set(i & 1 ? x.max.x : x.min.x, i & 2 ? x.max.y : x.min.y, i & 4 ? x.max.z : x.min.z).applyMatrix4(camera.matrixWorldInverse); if (p.z > -camera.near) return; p.applyMatrix4(camera.projectionMatrix); if (Math.abs(p.x) > 1.05 || Math.abs(p.y) > 1.05) return; } u.push(x);
    });
    if (!u.length) return window.__TJ.bounds(null); const b = u[0].clone(); u.forEach((x) => b.union(x)); const c = b.getCenter(new V()), z = b.getSize(new V()); return { center: c.toArray(), size: z.toArray(), min: b.min.toArray(), max: b.max.toArray(), radius: z.length() / 2, guessed: u.length };
  }

  const names = (scene) => { const l = new Set(); scene.traverse((o) => { if (o.name && (o.isMesh || o.isGroup)) l.add(o.name); }); return [...l].slice(0, 40).join(', ') || 'none, give your meshes a name'; };
  async function ball({ at, subject, radius, ratio, chrome = true } = {}) {
    const { scene, camera } = main(), K = kit(scene), b = box(subject || null); if (!b && (subject || !at)) throw new Error(subject ? `no object named ${subject}. Names in the scene: ${names(scene)}` : 'nothing to measure: no mesh is framed whole. Give --subject or --at');
    const P = at || b.center, R = radius || (b ? b.radius * 0.2 : 0.1), V = camera.position.constructor;
    // hide what the ball replaces. A room keeps its walls: give --at and only what touches the ball goes
    const hide = [], root = subject ? scene.getObjectByName(subject) : null;
    if (root) hide.push(root); else { const cut = at ? null : b; scene.traverse((o) => { if (!(o.isMesh || o.isPoints || o.isLine || o.isSprite) || !shown(o) || !o.geometry) return; const g = o.isInstancedMesh || o.isSkinnedMesh || o.isBatchedMesh ? o : o.geometry; if (!g.boundingBox) { try { g.computeBoundingBox(); } catch { return; } } if (!g.boundingBox) return; const x = g.boundingBox.clone().applyMatrix4(o.matrixWorld), m = 1.6 * R; const near = x.min.x < P[0] + m && x.max.x > P[0] - m && x.min.y < P[1] + m && x.max.y > P[1] - m && x.min.z < P[2] + m && x.max.z > P[2] - m; const size = x.min.distanceTo(x.max) / 2; if (cut ? size <= cut.radius * 1.05 : near && size < 12 * R) hide.push(o); }); }
    // a shadow map that is drawn once keeps the shadow of what the ball replaces: ask for a new one, and again at the end
    const fresh = (r) => { scene.traverse((l) => { if (l.isLight && l.castShadow && l.shadow && l.shadow.autoUpdate === false) l.shadow.needsUpdate = true; }); if (r.shadowMap && r.shadowMap.autoUpdate === false) r.shadowMap.needsUpdate = true; };
    const was = hide.map((o) => o.visible), geo = sphere(K, R), grey = new K.Material({ roughness: 1, metalness: 0 }), mirror = new K.Material({ roughness: 0.05, metalness: 1 }); grey.color.setRGB(0.18, 0.18, 0.18); mirror.color.setRGB(1, 1, 1);
    const o = new K.Mesh(geo, grey); o.position.set(...P); o.receiveShadow = true; o.castShadow = false; o.frustumCulled = false; o.name = '__look_ball';
    const eye = new V().setFromMatrixPosition(camera.matrixWorld), dir = eye.clone().sub(o.position).normalize(), c = camera.clone(); let d;
    if (c.isPerspectiveCamera) { c.fov = 20; c.clearViewOffset && c.clearViewOffset(); const half = Math.min(10, (Math.atan(Math.tan(Math.PI / 18) * c.aspect) * 180) / Math.PI); d = R / Math.sin((half * 0.84 * Math.PI) / 180); c.near = d - 1.5 * R; c.far = d * 4; } else { const a = (c.right - c.left) / (c.top - c.bottom), t = R * 1.19 * Math.max(1, 1 / a); c.zoom = 1; c.top = t; c.bottom = -t; c.left = -t * a; c.right = t * a; d = R * 4; c.near = R; c.far = R * 12; }
    c.position.copy(o.position).addScaledVector(dir, d); c.lookAt(o.position); c.updateProjectionMatrix(); c.updateMatrixWorld(true);
    const lights = lightsOf(scene), power = lights.map((l) => l.intensity), env = scene.environmentIntensity, hasEnv = !!(scene.environment || scene.environmentNode); let out;
    try {
      hide.forEach((x) => { x.visible = false; }); scene.add(o); o.updateMatrixWorld(true); fresh(main().renderer);
      out = await neutral(async (r, s) => {
        // mean linear value over 90 % of the disc, and the two sides of the ball
        const meter = async () => { await settle(); let k = 1, g; for (;;) { r.toneMappingExposure = k; if (k !== 1) await settle(); g = read(r, s, c); const m = disc(g); if (m.max < 0.99 || k < 0.01) return { v: m.mean / k, lit: m.lit / k, shade: m.shade / k, rgb: m.rgb.map((x) => x / k), g }; k /= 8; } };
        const disc = (g) => { const q = o.position.clone().add(new V(0, 1, 0).applyQuaternion(c.quaternion).multiplyScalar(R)).project(c), rad = (q.y * g.h) / 2 * 0.9, v = []; let mr = 0, mg = 0, mb = 0, max = 0; for (let y = -rad; y <= rad; y += 2) for (let x = -rad; x <= rad; x += 2) { if (x * x + y * y > rad * rad) continue; const i = (Math.round(g.h / 2 + y) * g.w + Math.round(g.w / 2 + x)) * 4, a = lin(g.d[i]), b2 = lin(g.d[i + 1]), c2 = lin(g.d[i + 2]); mr += a; mg += b2; mb += c2; max = Math.max(max, a, b2, c2); v.push(lum(a, b2, c2)); } const n = v.length; v.sort((a, b2) => a - b2); const part = (f, t) => { const z = v.slice(Math.floor(f * n), Math.ceil(t * n)); return z.reduce((a, b2) => a + b2, 0) / z.length; }; return { mean: v.reduce((a, b2) => a + b2, 0) / n, lit: part(0.9, 1), shade: part(0, 0.1), rgb: [mr / n, mg / n, mb / n], max }; };
        const all = await meter(), rows = [], set = (only) => { lights.forEach((l, i) => { l.intensity = only === l ? power[i] : 0; }); scene.environmentIntensity = only === 'environment' ? env : 0; };
        if (hasEnv) { set('environment'); rows.push({ light: 'environment', id: 'environment', type: 'environment', intensity: env, value: (await meter()).v, amb: true }); }
        for (const l of lights.slice(0, 24)) { set(l); rows.push({ light: l.name || label(l), id: l.uuid, type: l.type, intensity: l.intensity, value: (await meter()).v, amb: ambient(l) }); }
        // the strongest lamp again, without shadows on the ball: how much of it is stopped on the way
        const top = rows.map((x, i) => ({ ...x, l: lights[i - (hasEnv ? 1 : 0)] })).filter((x) => !x.amb && x.l && x.l.castShadow).sort((a, b2) => b2.value - a.value); let blocked = null;
        if (r.shadowMap && r.shadowMap.enabled) for (const x of top.slice(0, 2)) { set(x.l); o.receiveShadow = false; grey.needsUpdate = true; const open = (await meter()).v; if (open > 0.02) { const share = 1 - x.value / open; if (!blocked || open > blocked.open) blocked = { light: x.light, open, share }; } } o.receiveShadow = true; grey.needsUpdate = true;
        lights.forEach((l, i) => { l.intensity = power[i]; }); scene.environmentIntensity = env; await settle();
        const pic = { grey: all.g.url() }; if (chrome) { o.material = mirror; await settle(); r.toneMapping = 7; r.toneMappingExposure = 1.22; await settle(); pic.chrome = read(r, s, c).url(); }
        return { all, rows, pic, blocked };
      });
    } finally { scene.remove(o); hide.forEach((x, i) => { x.visible = was[i]; }); lights.forEach((l, i) => { l.intensity = power[i]; }); scene.environmentIntensity = env; fresh(main().renderer); geo.dispose(); grey.dispose(); mirror.dispose(); await settle(); }
    const { all, rows, pic, blocked } = out, key = rows.filter((x) => !x.amb).sort((a, b2) => b2.value - a.value)[0], fill = key ? all.v - key.value : all.v, sum = rows.reduce((a, x) => a + x.value, 0), peak = Math.max(...all.rgb);
    const res = { ...(b && b.guessed ? { subject: `not named: the ${b.guessed} meshes framed whole by the camera` } : {}), at: P.map((x) => round(x)), radius: round(R, 4), hidden: hide.length, value: round(all.v, 4), stopsFromCorrect: round(Math.log2(all.v / 0.18), 2), litSideToShadeSide: round(all.lit / Math.max(all.shade, 1e-4), 1), cast: all.rgb.map((x) => round(x / peak, 2)), key: key ? key.light : null, keyToFill: key ? round(all.v / Math.max(fill, 1e-4), 2) : 1, lights: rows.map((x) => ({ light: x.light, type: x.type, intensity: round(x.intensity, 4), value: round(x.value, 4), share: round(x.value / all.v, 2) })) };
    if (Math.abs(sum - all.v) > 0.08 * all.v) res.note = `the lights measured one by one add up to ${round(sum, 3)}: some light is not in this list (more than 24 lights, light nodes, a light map or per material envMap)`;
    if (blocked && blocked.share > 0.35) res.inShadow = { light: blocked.light, stopped: round(blocked.share, 2), valueWithoutShadow: round(blocked.open, 4) };
    if (ratio && key && fill > 1e-4) res.solve = { forRatio: ratio, multiplyKeyBy: round((0.18 - 0.18 / ratio) / key.value, 3), multiplyFillBy: round(0.18 / ratio / fill, 3), key: key.light, keyIntensity: round(key.intensity * (0.18 - 0.18 / ratio) / key.value, 4), environmentIntensity: hasEnv ? round(env * (0.18 / ratio / fill), 4) : null };
    return { ...res, pictures: pic, ids: { key: key && key.id, lights: rows.map((x) => x.id) } }; // ids: names can be missing, or shared by two lights
  }

  // ---------- 2. which pixel belongs to what ----------
  async function masks() {
    const { scene, camera } = main(), K = kit(scene), list = [], swap = [], off = [], made = [];
    scene.traverse((o) => { if (!shown(o)) return; if (o.isPoints || o.isLine || o.isSprite || (o.isMesh && mats(o).every(isGlass))) { off.push(o); return; } if (o.isMesh && o.geometry) list.push(o); });
    const lights = lightsOf(scene), power = lights.map((l) => l.intensity), env = scene.environmentIntensity; let ids, metal = null, paint = null; const mapped = list.some((o) => mats(o).some((m) => m.metalnessMap));
    const clad = (fn) => { for (const [o, m] of swap) o.material = m; swap.length = 0; list.forEach((o, i) => { swap.push([o, o.material]); const one = (m) => { const n = new K.Material(); made.push(n); n.color.setRGB(0, 0, 0); n.roughness = 1; n.metalness = 0; n.side = m.side; if (m.alphaTest > 0) { n.alphaTest = m.alphaTest; n.map = m.map; n.alphaMap = m.alphaMap; } if (m.positionNode) n.positionNode = m.positionNode; fn(n, m, i); return n; }; o.material = Array.isArray(o.material) ? o.material.map(one) : one(o.material); }); };
    try {
      off.forEach((o) => { o.visible = false; }); lights.forEach((l) => { l.intensity = 0; }); scene.environmentIntensity = 0;
      await neutral(async (r, s) => {
        // the number of the mesh, in red and green: 32 steps each hold 1,023 meshes. Above that, 64 steps each and 6 of blue hold 24,575
        const big = list.length > 1023, B = big ? 64 : 32, q = 256 / B; if (list.length > 24575) throw new Error(`${list.length} meshes are visible, and the masks can number 24,575: hide what is far, or group it`);
        clad((n, m, i) => { const k = i + 1; n.emissive.setRGB(lin((k % B) * q + q / 2), lin((Math.floor(k / B) % B) * q + q / 2), lin(big ? 104 + 8 * Math.floor(k / (B * B)) : 128)); }); await settle(); const a = read(r, s, camera);
        ids = { w: a.w, h: a.h, id: new Int32Array(a.w * a.h) }; for (let i = 0; i < ids.id.length; i++) ids.id[i] = a.d[i * 4 + 2] > 100 && a.d[i * 4 + 2] < 150 ? Math.floor(a.d[i * 4] / q) + Math.floor(a.d[i * 4 + 1] / q) * B + (big ? Math.round((a.d[i * 4 + 2] - 104) / 8) * B * B : 0) : 0;
        if (mapped) { clad((n, m) => { n.emissive.setRGB(0, 0, m.metalness || 0); if (m.metalnessMap) n.emissiveMap = m.metalnessMap; }); await settle(); const g = read(r, s, camera); metal = new Uint8Array(ids.id.length); for (let i = 0; i < metal.length; i++) metal[i] = lin(g.d[i * 4 + 2]) > 0.5 ? 1 : 0; }
        // base colors alone, as the camera sees them: maps without any light
        clad((n, m) => { if (m.color) n.emissive.copy(m.color); if (m.map) n.emissiveMap = m.map; }); await settle(); paint = read(r, s, camera).d;
      }, { background: true });
    } finally { for (const [o, m] of swap) o.material = m; made.forEach((m) => m.dispose()); off.forEach((o) => { o.visible = true; }); lights.forEach((l, i) => { l.intensity = power[i]; }); scene.environmentIntensity = env; await settle(); }
    // antialiased borders mix two numbers: keep a pixel only when its four neighbors agree
    const { w, h, id } = ids, clean = new Int32Array(id.length); for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x, v = id[i]; if (v && v <= list.length && id[i - 1] === v && id[i + 1] === v && id[i - w] === v && id[i + w] === v) clean[i] = v; }
    if (!metal) { metal = new Uint8Array(id.length); const yes = list.map((o) => mats(o).some((m) => m.metalness >= 0.5)); for (let i = 0; i < clean.length; i++) if (clean[i] && yes[clean[i] - 1]) metal[i] = 1; }
    const emits = list.map((o) => mats(o).some((m) => m.isMeshBasicMaterial || (m.emissive && m.emissiveIntensity * Math.max(m.emissive.r, m.emissive.g, m.emissive.b) > 0.5 && !m.emissiveMap)));
    return { w, h, id: clean, raw: id, list, metal, emits, paint };
  }

  // ---------- 3. the picture as shown, with its masks. shot: data URL of a screenshot of the canvas ----------
  async function picture(shot, { subject, brands = [] } = {}) {
    const M = await masks(), { scene, camera, renderer } = main(), i = new Image(); i.src = shot; await i.decode(); const o = new OffscreenCanvas(M.w, M.h), x = o.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0, M.w, M.h); const d = x.getImageData(0, 0, M.w, M.h).data, n = M.w * M.h;
    const root = subject ? scene.getObjectByName(subject) : null, b = box(subject || null), inside = M.list.map((m) => { if (root) { for (let p = m; p; p = p.parent) if (p === root) return true; return false; } const g = m.isInstancedMesh || m.isSkinnedMesh || m.isBatchedMesh ? m : m.geometry; const q = g.boundingBox && g.boundingBox.clone().applyMatrix4(m.matrixWorld); return !!q && q.min.distanceTo(q.max) / 2 <= b.radius * 1.05; });
    const Ls = (Y) => (Y > 0.008856 ? 116 * Math.cbrt(Y) - 16 : 903.3 * Y), all = [], sub = [], rest = []; let clip = 0, clipSub = 0, dark = 0, darkSub = 0, lamp = 0;
    for (let k = 0; k < n; k++) { const r = d[k * 4], g = d[k * 4 + 1], bl = d[k * 4 + 2], v = M.id[k] || M.raw[k], src = v && M.emits[v - 1], Y = lum(lin(r), lin(g), lin(bl)), L = lum(r, g, bl), c = Math.max(r, g, bl) >= 254; all.push(L); if (src) lamp++; else if (c && M.raw[k]) clip++; if (L < 10) dark++; if (v && inside[v - 1]) { sub.push(Y); if (c && !src) clipSub++; if (L < 10) darkSub++; } else rest.push(Y); }
    all.sort((a, z) => a - z); const mean = (a) => (a.length ? a.reduce((p, q) => p + q, 0) / a.length : null), sorted = [...sub].sort((a, z) => a - z);
    const out = { size: [M.w, M.h], mean: round(mean(all), 1), p5: round(quant(all, 0.05), 0), p95: round(quant(all, 0.95), 0), clipped: round(clip / n, 4), dark: round(dark / n, 4), lightSources: round(lamp / n, 4), toneMapping: ['none', 'linear', 'reinhard', 'cineon', 'aces', 'custom', 'agx', 'neutral'][renderer.toneMapping] || String(renderer.toneMapping), exposure: round(renderer.toneMappingExposure, 3), fov: camera.fov || null };
    out.subject = sub.length ? { share: round(sub.length / n, 3), clipped: round(clipSub / sub.length, 4), dark: round(darkSub / sub.length, 4), stops: round(Math.log2(Math.max(quant(sorted, 0.95), 1e-4) / Math.max(quant(sorted, 0.05), 1e-3)), 1), lightness: round(Ls(mean(sub)), 1), background: rest.length ? round(Ls(mean(rest)), 1) : null } : null;
    // metal in scene-linear values, before the tone curve and post effects
    const H = await neutral((r, s) => hdr(r, s, camera), { fog: false }), per = new Map(), every = []; for (let k = 0; k < n; k++) { if (!M.metal[k] || !M.id[k]) continue; const v = M.id[k]; if (!per.has(v)) per.set(v, []); per.get(v).push(H.L[k]); every.push(H.L[k]); }
    // clouds in the base color, at the size at which this view shows the part: squares of a sixth of it, lightest against darkest. Grain and scratches average out
    const clouds = (v) => { const at = []; let x0 = M.w, x1 = 0, y0 = M.h, y1 = 0; for (let k = 0; k < n; k++) if (M.id[k] === v) { at.push(k); const px = k % M.w, py = (k / M.w) | 0; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py); } const step = Math.max(5, Math.sqrt(at.length) / 6), C = new Map(); for (const k of at) { const c = Math.floor((k % M.w - x0) / step) + 1000 * Math.floor((((k / M.w) | 0) - y0) / step); let e = C.get(c); if (!e) C.set(c, e = [0, 0]); e[0]++; e[1] += lum(lin(M.paint[k * 4]), lin(M.paint[k * 4 + 1]), lin(M.paint[k * 4 + 2])); } const v2 = [...C.values()].filter((e) => e[0] > 0.6 * step * step).map((e) => e[1] / e[0]).sort((p, q) => p - q); return v2.length > 5 && v2[0] > 0 ? round(quant(v2, 0.95) / quant(v2, 0.05) - 1, 2) : null; };
    const range = (a) => { a.sort((p, q) => p - q); const lo = Math.max(quant(a, 0.05), 5e-4), hi = quant(a, 0.95); return { low: round(lo, 4), high: round(hi, 3), stops: round(Math.log2(Math.max(hi, lo) / lo), 1) }; };
    out.metal = every.length > 200 ? { share: round(every.length / n, 3), ...range(every), parts: [...per].filter(([, a]) => a.length > Math.max(150, n * 0.0004)).sort((p, q) => q[1].length - p[1].length).slice(0, 12).map(([v, a]) => ({ part: label(M.list[v - 1]), share: round(a.length / n, 4), roughness: round(Math.max(...mats(M.list[v - 1]).map((m) => m.roughness ?? 0)), 2), ...range(a), clouds: clouds(v) })) } : null;
    out.brand = brands.map(({ name, hex, x: bx, y: by, r: br = 6 }) => { const T = [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16)), px = []; let patch = null;
      if (Number.isFinite(bx)) { const k2 = M.w / canvasOf().getBoundingClientRect().width, cx = Math.round(bx * k2), cy = Math.round(by * k2); patch = [bx, by]; for (let yy = cy - br; yy <= cy + br; yy++) for (let xx = cx - br; xx <= cx + br; xx++) px.push(yy * M.w + xx); } else for (let k = 0; k < n; k++) { const v = M.id[k]; if (v && (M.list[v - 1].name === name || mats(M.list[v - 1]).some((m) => m.name === name))) px.push(k); }
      if (!px.length) return { name, asked: hex, error: 'no visible pixel with this mesh or material name' };
      const col = (q) => [0, 1, 2].map((j) => px.map((k) => d[k * 4 + j]).sort((p, z) => p - z)[Math.min(px.length - 1, Math.floor(q * px.length))]), med = col(0.5), exact = px.filter((k) => T.every((t, j) => Math.abs(d[k * 4 + j] - t) <= 1)).length / px.length; let best = 1e9, bh = null; const step = Math.max(1, Math.floor(px.length / 4000)); for (let k = 0; k < px.length; k += step) { const c = [0, 1, 2].map((j) => d[px[k] * 4 + j]), e = dE(c, T); if (e < best) { best = e; bh = c; } }
      // the same color on large faces: squares of a thirtieth of the picture. A tenth of them, the lightest, stands for a top face in full light
      const side = Math.max(4, Math.round(M.w / 30)), S = new Map(); for (const k of px) { const c = Math.floor((k % M.w) / side) + 1000 * Math.floor(((k / M.w) | 0) / side); if (!S.has(c)) S.set(c, []); S.get(c).push(k); } const mid = (q) => { const a = q.sort((p, z) => p - z); return a[a.length >> 1]; }, star = (c) => Ls(lum(...c.map(lin))), sq = [...S].filter(([, q]) => q.length > 0.5 * side * side).map(([c, q]) => { const m = [0, 1, 2].map((j) => mid(q.map((k) => d[k * 4 + j]))); return { m, L: star(m), at: [((c % 1000) + 0.5) * side, (Math.floor(c / 1000) + 0.5) * side].map((v) => Math.round((v * canvasOf().getBoundingClientRect().width) / M.w)) }; }).sort((p, z) => z.L - p.L);
      const face = (q) => { if (!q.length) return null; const m = [0, 1, 2].map((j) => mid(q.map((e) => e.m[j]))); const a = m.map(lin), t = T.map(lin), hi = t.indexOf(Math.max(...t)), lo = t.indexOf(Math.min(...t)), k = (a[hi] - a[lo]) / Math.max(t[hi] - t[lo], 1e-4); return { median: toHex(m), lighterThanAsked: round(star(m) - star(T), 1), pale: t[hi] - t[lo] > 0.02 ? round(Math.max(0, a[lo] - k * t[lo]), 3) : null, /* the face is the asked color times a light, plus this much colorless light */ at: q[q.length >> 1].at }; }, tenth = Math.max(1, Math.round(sq.length / 10)), faces = sq.length > 3 ? { squares: sq.length, lightest: face(sq.slice(0, tenth)), darkest: face(sq.slice(-tenth)) } : null;
      const alb = M.id[px[0]] ? mats(M.list[M.id[px[0]] - 1])[0] : null, fix = alb && alb.color ? '#' + [alb.color.r, alb.color.g, alb.color.b].map((v, j) => { const w = Math.min(1, v * lin(T[j]) / Math.max(lin(med[j]), 1e-4)); return Math.round((w <= 0.0031308 ? 12.92 * w : 1.055 * w ** (1 / 2.4) - 0.055) * 255).toString(16).padStart(2, '0'); }).join('') : null;
      return { name: name || 'patch', patch, asked: hex, median: toHex(med), deltaE2000: round(dE(med, T), 1), light: round(lum(...med.map(lin)) / Math.max(lum(...T.map(lin)), 1e-4), 2), colorAlone: round(alone(med, T), 1), closestPixel: toHex(bh), closestDeltaE: round(best, 1), exactShare: round(exact, 3), pixels: px.length, nextBaseColor: fix, faces }; });
    return out;
  }
  const toHex = (c) => '#' + c.map((v) => v.toString(16).padStart(2, '0')).join('');
  // the difference that is left once both have the same brightness: small in shade, large when the color itself is wrong
  const alone = (a, b) => { const x = a.map(lin), k = lum(...b.map(lin)) / Math.max(lum(...x), 1e-5); return dE(x.map((v) => { const w = Math.min(1, v * k); return 255 * (w <= 0.0031308 ? 12.92 * w : 1.055 * w ** (1 / 2.4) - 0.055); }), b); };
  function dE(a, b) { // CIEDE2000
    const lab = (c) => { const [r, g, bl] = c.map(lin), f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116), x = f((0.4124 * r + 0.3576 * g + 0.1805 * bl) / 0.95047), y = f(lum(r, g, bl)), z = f((0.0193 * r + 0.1192 * g + 0.9505 * bl) / 1.08883); return [116 * y - 16, 500 * (x - y), 200 * (y - z)]; };
    const [L1, a1, b1] = lab(a), [L2, a2, b2] = lab(b), D = Math.PI / 180, C = (Math.hypot(a1, b1) + Math.hypot(a2, b2)) / 2, G = 0.5 * (1 - Math.sqrt(C ** 7 / (C ** 7 + 25 ** 7))), p1 = a1 * (1 + G), p2 = a2 * (1 + G), c1 = Math.hypot(p1, b1), c2 = Math.hypot(p2, b2), hu = (x, y) => (x || y ? (Math.atan2(y, x) / D + 360) % 360 : 0), h1 = hu(p1, b1), h2 = hu(p2, b2); let dh = h2 - h1; if (c1 * c2 === 0) dh = 0; else if (dh > 180) dh -= 360; else if (dh < -180) dh += 360; let H = h1 + h2; if (c1 * c2 !== 0) H = Math.abs(h1 - h2) <= 180 ? H / 2 : H < 360 ? (H + 360) / 2 : (H - 360) / 2;
    const Lm = (L1 + L2) / 2, Cm = (c1 + c2) / 2, T = 1 - 0.17 * Math.cos((H - 30) * D) + 0.24 * Math.cos(2 * H * D) + 0.32 * Math.cos((3 * H + 6) * D) - 0.2 * Math.cos((4 * H - 63) * D), SL = 1 + (0.015 * (Lm - 50) ** 2) / Math.sqrt(20 + (Lm - 50) ** 2), SC = 1 + 0.045 * Cm, SH = 1 + 0.015 * Cm * T, RT = -2 * Math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)) * Math.sin(60 * D * Math.exp(-(((H - 275) / 25) ** 2))), l = (L2 - L1) / SL, c = (c2 - c1) / SC, h = (2 * Math.sqrt(c1 * c2) * Math.sin((dh / 2) * D)) / SH; return Math.sqrt(l * l + c * c + h * h + RT * c * h);
  }

  // ---------- 4. shadows: stripes, settings in meters, closed meshes drawn double sided ----------
  async function shadows() {
    const { scene, camera } = main(), lights = lightsOf(scene).filter((l) => l.castShadow && l.shadow), out = { lights: [], doubleSided: [] }, M = await masks(), fine = M.list.map((o) => o.isInstancedMesh && o.count > 2000); out.leftOut = M.list.filter((_, i) => fine[i]).map(label); // pile, grass and leaves shade themselves pixel by pixel: those are not stripes
    const closed = (g) => { const p = g.attributes.position, ix = g.index; if (!p || (ix ? ix.count : p.count) > 180000) return null; const key = (i) => `${Math.round(p.getX(i) * 1e5)},${Math.round(p.getY(i) * 1e5)},${Math.round(p.getZ(i) * 1e5)}`, seen = new Map(), at = (i) => (ix ? ix.getX(i) : i), num = new Map(), nid = (k) => { let v = num.get(k); if (v === undefined) num.set(k, v = num.size); return v; }; let e = 0; for (let i = 0; i < (ix ? ix.count : p.count); i += 3) { const v = [0, 1, 2].map((j) => nid(key(at(i + j)))); if (v[0] === v[1] || v[1] === v[2] || v[0] === v[2]) continue; for (let j = 0; j < 3; j++) { const a = v[j], b = v[(j + 1) % 3], k = a < b ? `${a}_${b}` : `${b}_${a}`; seen.set(k, (seen.get(k) || 0) + 1); e++; } } let open = 0; for (const c of seen.values()) if (c === 1) open++; return e ? open / seen.size < 0.002 : null; }; const geos = new Map();
    scene.traverse((o) => { if (o.isMesh && shown(o) && mats(o).some((m) => m.side === 2)) { let c = geos.get(o.geometry); if (c === undefined) geos.set(o.geometry, c = closed(o.geometry)); if (c) out.doubleSided.push(label(o)); } });
    for (const l of lights) {
      const s = l.shadow, c = s.camera, w = c.isOrthographicCamera ? (c.right - c.left) / c.zoom : 2 * Math.tan((c.fov * Math.PI) / 360) * (l.target ? new camera.position.constructor().setFromMatrixPosition(l.matrixWorld).distanceTo(new camera.position.constructor().setFromMatrixPosition(l.target.matrixWorld)) : c.far / 2), texel = w / s.mapSize.x, need = texel * Math.max(1.5, s.radius);
      const keep = s.intensity; const R = await neutral(async (r, sc) => { const on = await hdr(r, sc, camera); s.intensity = 0; await settle(); const no = await hdr(r, sc, camera); s.intensity = keep; await settle(); return { on, no }; });
      // a stripe is a pixel that darkens while the median of its neighbors does not (or the reverse)
      const W = R.on.w, H = R.on.h, S = new Float32Array(W * H).fill(-1); for (let k = 0; k < S.length; k++) { const id = M.id[Math.min(M.h - 1, Math.floor((((k / W) | 0) * M.h) / H)) * M.w + Math.floor(((k % W) * M.w) / W)]; if (R.no.L[k] > 0.004 && !(id && fine[id - 1])) S[k] = Math.min(1.2, R.on.L[k] / R.no.L[k]); } const where = new Map(); let n = 0, seen = 0, bad = 0, shade = 0; const v = new Array(25);
      for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) { const k = y * W + x; if (S[k] < 0) continue; let m = 0; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) v[m++] = S[k + j * W + i]; if (Math.min(...v) < 0) continue; const id = M.id[Math.floor((y * M.h) / H) * M.w + Math.floor((x * M.w) / W)]; n++; if (id) seen++; /* the background has no shadow: a view of it proves nothing */ if (S[k] < 0.9) shade++; const q = v.slice().sort((a, b) => a - b), med = q[12]; if (Math.abs(S[k] - med) > 0.08 && q[20] - q[4] > 0.05) { bad++; where.set(id, (where.get(id) || 0) + 1); } }
      out.lights.push({ light: l.name || label(l), type: l.type, mapSize: s.mapSize.x, coverageAtSubject: round(w, 3), texel: round(texel, 5), radius: s.radius, softness: round(texel * (1.7 + 1.35 * s.radius), 4), bias: s.bias, normalBias: s.normalBias, normalBiasIfStriped: round(need, 5), measuredPixels: seen, shadedShare: seen ? round(shade / n, 3) : null, speckle: seen ? round(bad / n, 4) : null, ...(bad ? { mostlyOn: label(M.list[[...where].sort((a, b) => b[1] - a[1])[0][0] - 1] || scene) || 'a mesh without a name' } : {}) });
    }
    return out;
  }
  // a low close view of the foot of the subject, seen from the side of the page camera
  function footView(subject) { const b = box(subject || null), { camera } = main(), e = camera.matrixWorld.elements, dx = e[12] - b.center[0], dz = e[14] - b.center[2], l = Math.hypot(dx, dz) || 1, D = b.radius * 5.2, t = [b.center[0], b.min[1] + b.size[1] * 0.1, b.center[2]]; return { position: [t[0] + (dx / l) * D * 0.97, t[1] + D * 0.2, t[2] + (dz / l) * D * 0.97], target: t, fov: 11 }; }
  window.__LOOK = { ball, masks, picture, shadows, footView, dE };
})();
