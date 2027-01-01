// studio.js: a photo studio in code, for WebGLRenderer and WebGPURenderer. Copy it into the project and pass your own THREE namespace.
// Units are meters. Card values are linear radiance: 1 is white paper in an evenly lit white room, a softbox is 3 to 12.

// Soft card: bright core, darker rim, so a reflection carries a gradient and not a cut-out rectangle. soft: 0 hard edge, 0.95 very soft.
const maps = new WeakMap();
function falloff(T, soft) {
  let own = maps.get(T); if (!own) maps.set(T, own = {}); if (own[soft]) return own[soft];
  const n = 64, d = new Float32Array(n * n * 4);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = Math.abs((x / (n - 1)) * 2 - 1), v = Math.abs((y / (n - 1)) * 2 - 1), f = 1 - soft * Math.min(1, Math.hypot(u, v) / 1.2) ** 2, i = (y * n + x) * 4; d[i] = d[i + 1] = d[i + 2] = f; d[i + 3] = 1; }
  const t = new T.DataTexture(d, n, n, T.RGBAFormat, T.FloatType); t.needsUpdate = true; return (own[soft] = t);
}

// The scene to prefilter: a dark room and its cards. card: { w, h, at: [x, y, z], v, soft, tint, look: [x, y, z] }. v: 0 is a black flag.
export function studioScene(T, cards, { room = 0.004, size = [12, 8, 12] } = {}) {
  const s = new T.Scene(); s.add(new T.Mesh(new T.BoxGeometry(...size), new T.MeshBasicMaterial({ color: new T.Color().setScalar(room), side: T.BackSide })));
  for (const c of cards) {
    const m = new T.MeshBasicMaterial({ side: T.DoubleSide, color: new T.Color(c.tint ?? 0xffffff).multiplyScalar(c.v) }); if (c.soft && c.v > 0) m.map = falloff(T, c.soft);
    const q = new T.Mesh(new T.PlaneGeometry(c.w, c.h), m); q.position.set(...c.at); q.lookAt(...(c.look || [0, 0, 0])); q.name = c.name || 'card'; s.add(q);
  }
  return s;
}

// Prefilter it. On WebGPURenderer call this after await renderer.init(). size 512 keeps card edges crisp in a mirror finish.
export function studioEnvironment(T, renderer, cards, { size = 256, ...room } = {}) {
  const s = studioScene(T, cards, room), p = new T.PMREMGenerator(renderer), t = p.fromScene(s, 0, 0.1, 30, { size }).texture;
  s.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); p.dispose(); return t;
}

// A flat glossy face shows one small part of the studio: the direction that mirrors the camera. Put a card there, with its edge on that direction.
// normal and point in world space. shift: 0 centers the card (flat white face), 0.5 puts its edge there (gradient), above 0.6 the face stays dark.
export function aimCard(T, camera, point, normal, { w = 2.8, h = 3.6, v = 2.6, distance = 4.5, shift = 0.5, up = 0, soft = 0.95, tint, name } = {}) {
  camera.updateMatrixWorld(); const eye = new T.Vector3().setFromMatrixPosition(camera.matrixWorld), d = point.clone().sub(eye).normalize().reflect(normal.clone().normalize());
  const y = Math.abs(d.y) > 0.95 ? new T.Vector3(0, 0, -1) : new T.Vector3(0, 1, 0), side = new T.Vector3().crossVectors(d, y).normalize(), top = new T.Vector3().crossVectors(side, d).normalize();
  // measured from the capture point, not from the face: an environment map stores directions, it has no position
  return { w, h, v, soft, tint, name: name || 'aimed', at: d.multiplyScalar(distance).addScaledVector(side, shift * w).addScaledVector(top, up * h).toArray() };
}

// Set for a subject at the origin with the camera on +Z. Start here, then aim one card per flat hero face.
export const PRODUCT_CARDS = [
  { name: 'overhead bank', w: 6, h: 3.5, at: [0, 3.9, 0.3], v: 5, soft: 0.8 },
  { name: 'side bank', w: 3, h: 4.5, at: [-4.4, 1.9, 1.6], v: 6, soft: 0.85 },
  { name: 'opposite strip', w: 1, h: 5, at: [4.4, 2, 0.2], v: 12, soft: 0.6 },
  { name: 'front fill', w: 8, h: 3.5, at: [0.8, 2.2, 5.6], v: 1.1, soft: 0.9 },
  { name: 'back edge', w: 5, h: 0.5, at: [0, 2.6, -5], v: 10, soft: 0.5 },
  { name: 'floor bounce', w: 9, h: 9, at: [0, -3.4, 0], v: 0.25, soft: 0.8 },
];

// Share of all directions, seen from the origin, that hit a lit card. 0.15 to 0.40 works for metal.
export function coverage(T, scene, n = 4000) {
  const rc = new T.Raycaster(), o = new T.Vector3(), cards = scene.children.filter((c) => c.geometry.type === 'PlaneGeometry' && c.material.color.r > 0); scene.updateMatrixWorld(true); let k = 0;
  for (let i = 0; i < n; i++) { const y = 1 - (2 * (i + 0.5)) / n, a = i * 2.399963, q = Math.sqrt(1 - y * y); rc.set(o, new T.Vector3(q * Math.cos(a), y, q * Math.sin(a))); if (rc.intersectObjects(cards, false).length) k++; } return k / n;
}

// Fit the shadow camera on what casts and receives, then choose the map from the softness. A soft edge comes from a smaller map, not from a
// larger radius: PCF has 5 samples, so above radius 2 the penumbra turns into a dot pattern unless TRAA averages it. mapSize is the largest map allowed.
// box: a Box3 around the casters and the ground that must show their shadow. softness: width of the edge, in meters.
// The light itself is left as it is: a spot keeps its angle, and shadow.focus narrows its shadow camera. cone: true closes the spot on the box too, for a key that must not touch the set around the subject: at penumbra 1 the light then falls to 8 % at the corners of the box and to nothing outside.
// reach: least distance of the far plane. A light with a map needs it: outside its shadow camera the map stops and the full light comes back.
// PointLight: six faces of 90 degrees, so six times the draw calls. near: outside the bulb and its shade.
export function fitShadow(T, light, box, { mapSize = 2048, softness = 0.002, margin = 1.1, cone = false, reach = 0, near: least = 0.05 } = {}) {
  const s = light.shadow, c = s.camera, eye = light.getWorldPosition(new T.Vector3()), P = [], land = []; let width, near, far, cut = false;
  const corners = []; for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) corners.push(new T.Vector3(x, y, z));
  if (light.isPointLight) { far = Math.max(...corners.map((p) => p.distanceTo(eye))); near = Math.max(least, box.containsPoint(eye) ? 0 : box.distanceToPoint(eye) * 0.95); c.near = near; c.far = Math.max(far * 1.05, reach); width = 2 * Math.max(near, box.getCenter(new T.Vector3()).distanceTo(eye)); }
  else {
    const at = light.target.getWorldPosition(new T.Vector3()), view = new T.Matrix4().lookAt(eye, at, new T.Vector3(0, 1, 0)).setPosition(eye).invert(); for (const p of corners) P.push(p.clone().applyMatrix4(view));
    near = Math.min(...P.map((p) => -p.z)); far = Math.max(...P.map((p) => -p.z)); const pad = (far - near) * 0.05;
    // the shadow of the top lands beyond the box: the far plane must reach it, or a straight line cuts it
    for (const x of [box.min.x, box.max.x]) for (const z of [box.min.z, box.max.z]) { const p = new T.Vector3(x, box.max.y, z), ray = light.isDirectionalLight ? at.clone().sub(eye) : p.clone().sub(eye); if (ray.y < 0) land.push(-p.addScaledVector(ray, (box.min.y - box.max.y) / ray.y).applyMatrix4(view).z); }
    c.near = Math.max(near - pad, far * 0.01); c.far = Math.max(far, Math.min(4 * far, Math.max(0, ...land)), reach) + pad;
    if (light.isDirectionalLight) { const X = P.map((p) => p.x), Y = P.map((p) => p.y), h = (Math.max(...X.map(Math.abs), ...Y.map(Math.abs))) * margin; c.left = c.bottom = -h; c.right = c.top = h; width = 2 * h; }
    else { const need = Math.min(Math.PI / 3, Math.max(...P.map((p) => Math.atan(Math.hypot(p.x, p.y) / Math.max(-p.z, 1e-6)))) * margin); if (cone) light.angle = need; cut = light.angle < need / margin; s.focus = light.map ? 1 : Math.min(1, need / light.angle); width = 2 * Math.tan(light.angle * s.focus) * eye.distanceTo(at); }
  }
  // measured width of a PCF edge: texel x (1.7 + 1.35 x radius), so 4.4 texels at radius 2
  const n = Math.min(mapSize, Math.max(256, Math.ceil(width / (softness / 4.4) / 64) * 64)), texel = width / n; s.mapSize.set(n, n); s.radius = Math.min(2, Math.max(1, (softness / texel - 1.7) / 1.35)); s.bias = 0; s.normalBias = 0; c.updateProjectionMatrix(); s.needsUpdate = true; light.castShadow = true;
  return { width, mapSize: n, texel, radius: s.radius, edge: texel * (1.7 + 1.35 * s.radius), normalBiasIfStriped: texel * Math.max(1.5, s.radius), cut }; // cut: the cone of the spot is smaller than the box
}

// Seamless paper: floor, curve and wall in one surface, so the picture has no horizon.
export function sweep(T, { floor = 1.2, depth = 0.35, radius = 0.25, height = 0.9, width = 2.4, color = [0.32, 0.31, 0.3], roughness = 0.85 } = {}) {
  const p = [[floor, 0], [-depth, 0]]; for (let i = 1; i <= 32; i++) { const a = (i / 32) * Math.PI / 2; p.push([-depth - Math.sin(a) * radius, radius - Math.cos(a) * radius]); } p.push([-depth - radius, height]);
  const v = [], ix = [], uv = []; let len = 0; p.forEach(([z, y], i) => { if (i) len += Math.hypot(z - p[i - 1][0], y - p[i - 1][1]); for (const x of [-width / 2, width / 2]) { v.push(x, y, z); uv.push(x, len); } if (i) { const k = i * 2; ix.push(k - 2, k - 1, k, k - 1, k + 1, k); } });
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  const m = new T.Mesh(g, new T.MeshStandardMaterial({ color: new T.Color().setRGB(...color), roughness })); m.name = 'sweep'; m.receiveShadow = true; return m;
}

// Clean glass without a transmission pass: black surface that only adds its reflections to what is behind it.
// Flat glass over a dark or medium picture. On a page color or for a dome it burns or turns black: domeGlass() in references/materials.md.
export const reflectionGlass = (T, o = {}) => new T.MeshPhysicalMaterial({ color: 0x000000, roughness: 0.02, ior: 1.52, transparent: true, blending: T.AdditiveBlending, depthWrite: false, ...o });
