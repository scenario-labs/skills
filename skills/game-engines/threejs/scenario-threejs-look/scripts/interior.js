// interior.js: cloth, wool pile, polished tops, stone and window light for a furniture set, in code. Copy it into the project beside studio.js.
// Same functions on WebGPURenderer, its WebGL 2 fallback and WebGLRenderer. Units are meters, UVs too. Reasons and values: references/interior-set.md
import { fitShadow } from './studio.js';

// Defaults keep an approved hex on every large face. PHOTO matches a photograph of the same cloth, where a pile reads half as saturated as its swatch: cloth(THREE, w, hex, PHOTO)
export const PHOTO = { haze: 0.38, veil: 0.1, own: 0.2, base: 1.05 };
// Cloth in code. weave() draws one square of cloth as relief: tone and hollows in map, slopes in normalMap, height for shells. Nothing is colored: the dye is material.color
const WEAVES = {
  boucle: { tile: 0.3, normal: 1.15, hollow: 0.72, sheenRoughness: 0.95, veil: 0.05, own: 0.6, base: 1.7, haze: 0.12, pale: 0.45 },
  wool: { tile: 0.208, normal: 0.8, hollow: 0.5, sheenRoughness: 0.9, veil: 0.14, own: 0.3, base: 1.1, haze: 0.2 },
  linen: { tile: 0.16, normal: 0.7, hollow: 0.45, sheenRoughness: 1, veil: 0.1, own: 0.5, base: 1.1, haze: 0.1 },
  velvet: { tile: 0.36, normal: 1, hollow: 0.25, sheenRoughness: 0.5, veil: 0.7, own: 0.62, base: 0.36, haze: 0.2 },
};
export function weave(THREE, kind, { size = 1024, seed = 1 } = {}) {
  const n = size, { tile, hollow } = WEAVES[kind], px = tile / n, H = new Float32Array(n * n), tone = new Float32Array(n * n).fill(1), mod = (v) => ((v % n) + n) % n, TAU = 2 * Math.PI;
  const random = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const noise = (cell, cellY = cell) => { const f = Math.max(2, Math.round(tile / cell)), g = Math.max(2, Math.round(tile / cellY)), L = Float32Array.from({ length: f * g }, random), s = (t) => t * t * (3 - 2 * t), at = (a, b) => L[(b % g) * f + (a % f)]; return (x, y) => { const X = (mod(x) / n) * f, Y = (mod(y) / n) * g, i = X | 0, j = Y | 0, u = s(X - i), v = s(Y - j); return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v; }; }; // repeats with the tile. cells in meters
  const fiber = noise(0.0005), n1 = noise(0.011), n2 = noise(0.0085), clump = (x, y) => 0.55 * n1(x, y) + 0.45 * n2(y, x), each = (f) => { for (let y = 0, i = 0; y < n; y++) for (let x = 0; x < n; x++, i++) f(x, y, i); };
  if (kind === 'boucle') { // curls of a thick yarn, thrown on a backing. The highest one wins
    const k = Math.round(tile / 0.0062), r = 0.00125 / px, order = Array.from({ length: k * k * 3 }, (_, i) => i % (k * k)); H.fill(-0.0012);
    order.forEach((q, late) => { late = late / order.length; const cx = ((q % k) + random()) * n / k, cy = (((q / k) | 0) + random()) * n / k, R = (0.0021 + 0.0022 * random()) / px, flat = 0.5 + 0.5 * random(), turn = random() * TAU, span = (0.55 + 0.75 * random()) * TAU, low = 0.0012 * late + 0.0095 * (clump(cx, cy) - 0.4), t0 = 0.74 + 0.22 * late + 0.16 * random(), steps = Math.ceil(R * span * 1.3), c = Math.cos(turn), s = Math.sin(turn), e = Math.ceil(r);
      for (let a = 0; a <= steps; a++) { const u = a / steps, f = u * span, g = R * (1 - 0.45 * u), x = Math.cos(f) * g, y = Math.sin(f) * g * flat, X = cx + x * c - y * s, Y = cy + x * s + y * c, z = low + 0.0013 * Math.sin(Math.PI * u);
        for (let j = -e; j <= e; j++) for (let i = -e; i <= e; i++) { const ix = Math.round(X) + i, iy = Math.round(Y) + j, d2 = ((ix - X) ** 2 + (iy - Y) ** 2) / (r * r); if (d2 >= 1) continue; const h = z + 0.0011 * Math.sqrt(1 - d2), id = mod(iy) * n + mod(ix); if (h > H[id]) { H[id] = h; tone[id] = t0 + 0.07 * Math.sin((a * px / 0.0009 + i * 0.35) * 2); } } } });
    each((x, y, i) => { H[i] += 0.00025 * (fiber(x, y) - 0.5); tone[i] *= 0.92 + 0.16 * fiber(y, x); });
  } else if (kind === 'velvet') { const nap = noise(0.05), nap2 = noise(0.018), dot = noise(0.0008); each((x, y, i) => { const X = x + 0.05 * n * (nap2(y, x) - 0.5), Y = y + 0.05 * n * (nap2(x, y) - 0.5), a = nap(X, Y); H[i] = 0.0026 * a + 0.0005 * nap2(X, Y) + 0.0002 * dot(x, y); tone[i] = 0.68 + 0.3 * a + 0.3 * dot(y, x); }); // the nap lies one way, then the other
  } else { // threads that cross: plain weave for linen, broken twill for wool
    const wool = kind === 'wool', k = wool ? 80 : 176, w = n / k, a = Array.from({ length: k }, () => random()), b = Array.from({ length: k }, () => random()), slubX = noise(0.0009, 0.014), slubY = noise(0.014, 0.0009), fuzz = noise(0.0011);
    each((x, y, i) => { const I = (x / w) | 0, J = (y / w) | 0, u = x / w - I - 0.5, v = y / w - J - 0.5, up = wool ? (((I + ((I >> 3) & 1 ? J : k - J)) % 4) < 2) : ((I + J) & 1) === 0, slub = up ? slubX(x, y) : slubY(x, y), across = up ? u : v, along = up ? v : u, fat = 0.8 + 0.5 * slub;
      H[i] = w * px * 0.42 * (Math.sqrt(Math.max(0, 1 - (2 * across / fat) ** 2)) * (wool ? 1 : 0.55 + 0.45 * Math.cos(along * Math.PI)) + (wool ? 0.9 : 0.25) * fuzz(x, y)); tone[i] = (up ? 0.86 + 0.18 * a[I] : (wool ? 0.68 : 0.86) + 0.18 * b[J]) * (0.86 + 0.28 * slub) * (0.94 + 0.12 * fiber(x, y)); });
  }
  // hollows: how far a point lies under the mean of its surroundings
  const box = (A, r) => { const B = new Float32Array(n * n), C = new Float32Array(n * n), m = 2 * r + 1; for (let y = 0; y < n; y++) { let s = 0; for (let x = -r; x <= r; x++) s += A[y * n + mod(x)]; for (let x = 0; x < n; x++) { B[y * n + x] = s / m; s += A[y * n + mod(x + r + 1)] - A[y * n + mod(x - r)]; } } for (let x = 0; x < n; x++) { let s = 0; for (let y = -r; y <= r; y++) s += B[mod(y) * n + x]; for (let y = 0; y < n; y++) { C[y * n + x] = s / m; s += B[mod(y + r + 1) * n + x] - B[mod(y - r) * n + x]; } } return C; };
  if (kind === 'wool') { H.set(box(H, 2)); each((x, y, i) => { H[i] += 0.00022 * (fiber(x, y) - 0.5); }); }
  const mean = box(box(H, Math.max(1, Math.round(n * (kind === 'boucle' ? 0.012 : 0.003)))), Math.max(1, Math.round(n * 0.004))); let deep = 0; each((x, y, i) => { deep += Math.abs(mean[i] - H[i]); }); deep = Math.max(1e-7, deep / (n * n)) * 2.2; if (kind === 'boucle') each((x, y, i) => { tone[i] *= 0.82 + 0.32 * clump(x, y); }); // the valleys between two clumps, still there at 4 m
  const color = new Uint8Array(n * n * 4).fill(255), slope = new Uint8Array(n * n * 4).fill(255), lift = new Uint8Array(n * n * 4).fill(255); let lo = Infinity, hi = -Infinity; for (const h of H) { lo = Math.min(lo, h); hi = Math.max(hi, h); }
  each((x, y, i) => { const o = 1 - hollow * Math.min(1, Math.max(0, 0.42 + (mean[i] - H[i]) / deep * 0.5)) ** 1.3, v = 255 * Math.min(1, tone[i] * o); color[i * 4] = color[i * 4 + 1] = color[i * 4 + 2] = v; lift[i * 4] = lift[i * 4 + 1] = lift[i * 4 + 2] = 255 * (H[i] - lo) / (hi - lo);
    const dx = (H[y * n + mod(x - 1)] - H[y * n + mod(x + 1)]) / (2 * px), dy = (H[mod(y - 1) * n + x] - H[mod(y + 1) * n + x]) / (2 * px), l = Math.hypot(dx, dy, 1); slope[i * 4] = 127.5 + 127.5 * dx / l; slope[i * 4 + 1] = 127.5 + 127.5 * dy / l; slope[i * 4 + 2] = 127.5 + 127.5 / l; });
  const texture = (d) => { const t = new THREE.DataTexture(d, n, n); t.userData.linear = true; /* multiplies material.color in linear light: no color space, and tj audit reads this mark */ t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.setScalar(1 / tile); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; };
  const { pale } = WEAVES[kind]; // a pale yarn lights its own hollows: same drawing, less depth
  return { kind, map: texture(color), pale: pale && texture(color.map((v) => 255 * (v / 255) ** pale)), normalMap: texture(slope), height: texture(lift) };
}
// Material of a weave in a color. UVs in meters. cloth.userData.dye( '#8a4b32' ) changes the color: no texture is made again
export function cloth(THREE, w, hex, options = {}) {
  const k = { ...WEAVES[w.kind], ...options }, m = new THREE.MeshPhysicalMaterial({ map: w.map, aoMap: w.map, normalMap: w.normalMap, normalScale: new THREE.Vector2(k.normal, k.normal), roughness: 1, sheen: 1, sheenRoughness: k.sheenRoughness, sheenColorMap: w.map, vertexColors: true });
  m.userData.dye = (h) => { const c = new THREE.Color(h), gray = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b; const light = gray > 0.25 && w.pale; m.map = m.aoMap = m.sheenColorMap = light || w.map; c.lerp(new THREE.Color(gray, gray, gray), k.haze); m.color.copy(c).multiplyScalar(k.base * (light ? 0.74 : 1)); m.sheenColor.setRGB(1, 0.97, 0.93).multiplyScalar(k.veil * (1 - k.own)).add(c.multiplyScalar(k.veil * k.own * 2)); }; m.userData.dye(hex); return m;
}
// Loops that stand out from the outline, for close views: layers of the same mesh, each cut by the height. count: 3 or 4 layers, one draw each
export function fuzz(THREE, mesh, w, { count = 3, height = 0.0026 } = {}) {
  for (let i = 1; i <= count; i++) { const g = mesh.geometry.clone(), P = g.attributes.position, N = g.attributes.normal; for (let k = 0; k < P.count; k++) P.setXYZ(k, P.getX(k) + N.getX(k) * height * i / count, P.getY(k) + N.getY(k) * height * i / count, P.getZ(k) + N.getZ(k) * height * i / count);
    const m = mesh.material.clone(); m.alphaMap = w.height; m.alphaTest = 0.34 + 0.4 * i / count; m.alphaToCoverage = true; const s = new THREE.Mesh(g, m); s.name = `${mesh.name} fuzz ${i}`; s.receiveShadow = true; mesh.add(s); }
}
// Wool pile: the instanced tufts of a rug. A yarn of three strands, twisted. light: true for a phone, without the relief
export function pileWool(THREE, hex, { light = false } = {}) {
  const n = 64, d = new Uint8Array(n * n * 4).fill(255), b = new Uint8Array(n * n * 4).fill(255), h = (x, y) => Math.abs(Math.sin(Math.PI * (3 * x / n + 2 * y / n))) ** 0.7; for (let y = 0, i = 0; y < n; y++) for (let x = 0; x < n; x++, i += 4) { d[i] = d[i + 1] = d[i + 2] = 255 * (0.8 + 0.2 * h(x, y)); const s = 3 * (h(x - 1, y) - h(x + 1, y)), t = 3 * (h(x, y - 1) - h(x, y + 1)), l = Math.hypot(s, t, 1); b[i] = 127.5 + 127.5 * s / l; b[i + 1] = 127.5 + 127.5 * t / l; b[i + 2] = 127.5 + 127.5 / l; }
  const [map, normalMap] = [d, b].map((q) => { const t = new THREE.DataTexture(q, n, n); t.userData.linear = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; });
  return new THREE.MeshPhysicalMaterial({ color: hex, map, normalMap: light ? null : normalMap, roughness: 1, sheen: 1, sheenRoughness: 0.9, sheenColor: new THREE.Color(0.1, 0.097, 0.09), vertexColors: true });
}

// Polished flat top that mirrors what stands on it, on every renderer. geometry: the flat face, in XY, facing +Z. material: a MeshPhysicalMaterial with the stone in map.
// Objects on layer 1 (rug, blanket, what the top cannot show) stay out of the mirror and cost nothing there. scale: size of the mirror picture. blur: how fast the image softens with height
export async function mirrorTop({ THREE, renderer, scene, camera }, geometry, material, { f0 = 0.05, roughness = 0.05, scale = 0.5, blur = 0.7 } = {}) {
  camera.layers.enable(1); let top; material.specularIntensity = 0; material.roughness = 1; // the mirror replaces the reflection of the environment, or it is counted twice
  if (renderer.isWebGLRenderer) {
    const { Reflector } = await import('three/addons/objects/Reflector.js'), size = renderer.getDrawingBufferSize(new THREE.Vector2()).multiplyScalar(scale).round();
    top = new Reflector(geometry, { textureWidth: size.x, textureHeight: size.y }); const target = top.getRenderTarget(), matrix = top.material.uniforms.textureMatrix; top.material.dispose(); top.material = material;
    target.texture.generateMipmaps = true; target.texture.minFilter = THREE.LinearMipmapLinearFilter; target.depthTexture = new THREE.DepthTexture(size.x, size.y); top.getReflectionCamera(camera).layers.disable(1);
    top.resize = () => { renderer.getDrawingBufferSize(size).multiplyScalar(scale).round(); target.setSize(size.x, size.y); };
    material.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { tMirror: { value: target.texture }, tDepth: { value: target.depthTexture }, uMirror: matrix, uPolish: { value: new THREE.Vector4(f0, roughness, blur, size.y) } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uMirror; varying vec4 vMirror;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMirror = uMirror * vec4(position, 1.);');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tMirror, tDepth; uniform vec4 uPolish; varying vec4 vMirror;').replace('#include <opaque_fragment>', /* glsl */`
        vec2 at = vMirror.xy / vMirror.w; float away = 0.; for (int i = 0; i < 4; i++) { float d = texture2D(tDepth, at + (vec2(i & 1, i >> 1) - .5) * .012).r; away += min(d, .5) / 4.; } // 0 on the top, more with the height of what is mirrored
        float lod = log2(1. + away * uPolish.y * uPolish.z * uPolish.w), step = exp2(lod) / uPolish.w; vec3 seen = vec3(0.);
        for (int i = 0; i < 4; i++) seen += textureLod(tMirror, at + (vec2(i & 1, i >> 1) - .5) * step, lod).rgb / 4.;
        float graze = pow(1. - clamp(dot(normalize(vViewPosition), normal), 0., 1.), 5.); outgoingLight += seen * (uPolish.x + (max(1. - uPolish.y, uPolish.x) - uPolish.x) * graze);
        #include <opaque_fragment>`);
    };
  } else {
    const { reflector, Fn, float, vec2, normalView, positionViewDirection, screenSize } = await import('three/tsl'), mirror = reflector({ resolutionScale: scale, bounces: false, generateMipmaps: true, depth: true, samples: 0 }), depth = mirror.getDepthNode();
    const m = new THREE.MeshPhysicalNodeMaterial(); m.copy(material); top = new THREE.Mesh(geometry, m); top.add(mirror.target); mirror.reflector.getVirtualCamera(camera).layers.disable(1);
    m.emissiveNode = Fn(() => {
      const at = mirror.uvNode, corners = [[-0.5, -0.5], [0.5, -0.5], [-0.5, 0.5], [0.5, 0.5]], away = float(0).toVar(), high = screenSize.y.mul(scale); for (const [x, y] of corners) away.addAssign(depth.sample(at.add(vec2(x, y).mul(0.012))).r.min(0.5).div(4));
      const lod = away.mul(roughness * blur).mul(high).add(1).log2().toVar(), step = lod.exp2().div(high), graze = normalView.dot(positionViewDirection).clamp().oneMinus().pow(5);
      return corners.map(([x, y]) => mirror.sample(at.add(vec2(x, y).mul(step))).level(lod).rgb.div(4)).reduce((a, b) => a.add(b)).mul(graze.mul(Math.max(1 - roughness, f0) - f0).add(f0));
    })();
  }
  return top;
}
// Stone with veins, one square of `tile` meters that repeats. base, cloud, vein: hex colors
export function stone(THREE, { base = '#2b211b', cloud = '#4a392d', vein = '#c9b698', tile = 0.9, size = 1024, veins = 1, grain = 1, seed = 3 } = {}) {
  const n = size, random = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const noise = (f, g = f) => { const L = Float32Array.from({ length: f * g }, () => random() * 6.2832), s = (t) => t * t * t * (t * (6 * t - 15) + 10), at = (a, b, x, y) => { const r = L[(((b % g) + g) % g) * f + (((a % f) + f) % f)]; return Math.cos(r) * x + Math.sin(r) * y; }; return (x, y) => { const X = x * f, Y = y * g, i = Math.floor(X), j = Math.floor(Y), p = X - i, q = Y - j, u = s(p), v = s(q); return 1.5 * ((at(i, j, p, q) * (1 - u) + at(i + 1, j, p - 1, q) * u) * (1 - v) + (at(i, j + 1, p, q - 1) * (1 - u) + at(i + 1, j + 1, p - 1, q - 1) * u) * v); }; };
  const a = noise(3), b = noise(7), c = noise(17), d = noise(43), e = noise(120), A = noise(2, 5), B = noise(9), D = noise(3, 7), E = noise(11), F = noise(19, 27), col = [base, cloud, vein].map((h) => new THREE.Color(h).convertLinearToSRGB().toArray()), px = new Uint8Array(n * n * 4).fill(255);
  for (let j = 0, k = 0; j < n; j++) for (let i = 0; i < n; i++, k += 4) { const x = i / n, y = j / n, wx = x + 0.05 * a(x, y) + 0.03 * b(x, y) + 0.009 * c(x, y), wy = y + 0.05 * a(y, x) + 0.03 * b(y, x) + 0.009 * c(y, x), line = (f, w) => Math.max(0, 1 - Math.abs(f) / w) ** 1.6;
    const cl = Math.min(1, Math.max(0, 0.45 + 0.5 * b(wx, wy) + 0.35 * c(wx, wy) + 0.2 * d(x, y))), v = Math.min(1, veins * (line(A(wx + wy, wy) + 0.3 * B(wx, wy) + 0.1 * F(x, y), 0.02 + 0.05 * Math.max(0, a(y, x))) * 0.95 + line(D(wx - wy, wy) + 0.35 * E(wx, wy) + 0.14 * F(y, x), 0.018) * 0.6 * Math.max(0, 0.5 + 1.4 * b(y, x)) + line(E(wx + 2 * wy, wx) + 0.5 * F(wx, wy), 0.03) * 0.3 * Math.max(0, 0.4 + 1.5 * c(y, x))) * (0.65 + 0.5 * c(y, x))), g = 1 + grain * (0.07 * e(x, y) + 0.05 * d(y, x));
    for (let q = 0; q < 3; q++) px[k + q] = 255 * Math.min(1, ((col[0][q] * (1 - cl) + col[1][q] * cl) * (1 - v) + col[2][q] * v) * g); }
  const t = new THREE.DataTexture(px, n, n); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.setScalar(1 / tile); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}

// Sun through a window: a SpotLight that projects the panes and the leaves outside. from: far away, 6 to 8 m, so that the rays stay nearly parallel. to: middle of the patch.
// box: the furniture, for the shadow, whose camera is the cone of the light: only what stands in the patch casts. room: a Box3 that holds everything the light may reach. pane: size of the lit window in meters, seen at `to`. near, far: meters from the bars and from the leaves to the wall
export function windowLight({ THREE, scene }, { from, to, box, room, intensity = 300, color = 0xfff3e2, pane = [2.7, 2.3], bars = [2, 3], bar = 0.06, near = 4, far = 8, leaves = 90, floor = 0, softness = 0.012, mapSize = 3072, px = 1024, seed = 2 }) {
  const light = new THREE.SpotLight(color, intensity, 0, 0.5, 0.15, 2); light.name = 'key'; light.position.set(...from); light.target.position.set(...to); scene.add(light, light.target); light.updateMatrixWorld(); light.target.updateMatrixWorld();
  const eye = light.position, away = eye.distanceTo(light.target.position), reach = Math.max(...[0, 1, 2, 3, 4, 5, 6, 7].map((i) => eye.distanceTo(new THREE.Vector3(i & 1 ? room.max.x : room.min.x, i & 2 ? room.max.y : room.min.y, i & 4 ? room.max.z : room.min.z))));
  light.angle = Math.atan(0.55 * Math.hypot(...pane) / away); light.map = gobo(THREE, { width: 2 * away * Math.tan(light.angle), pane, bars, bar, near, far, leaves, floor, px, seed }); 
  light.userData.fit = fitShadow(THREE, light, box, { softness, mapSize, reach }); return light; // reach: past the far plane the map stops and the full light comes back
}
// The picture of that window. width: meters that the whole map covers on the wall. The edge of a sun shadow is 0.0093 times the distance, so leaves far outside are softer than the bars
export function gobo(THREE, { width, pane, bars, bar, near, far, leaves, floor, px = 1024, seed = 2 }) {
  const n = px, m = n / width, random = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }, sheet = (draw, soft) => { const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d', { willReadFrequently: true }); draw(g); const d = g.getImageData(0, 0, n, n).data; let A = Float32Array.from({ length: n * n }, (_, i) => d[i * 4] / 255); const r = Math.max(1, Math.round(soft * m / 3)); for (let k = 0; k < 3; k++) for (const [a, b] of [[1, n], [n, 1]]) { const B = new Float32Array(n * n); for (let j = 0; j < n; j++) { let s = 0; const at = (i) => A[j * b + Math.min(n - 1, Math.max(0, i)) * a]; for (let i = -r; i <= r; i++) s += at(i); for (let i = 0; i < n; i++) { B[j * b + i * a] = s / (2 * r + 1); s += at(i + r + 1) - at(i - r); } } A = B; } return A; };
  const [w, h] = pane.map((v) => v * m), x0 = (n - w) / 2, y0 = (n - h) / 2;
  const panes = sheet((g) => { g.fillStyle = '#000'; g.fillRect(0, 0, n, n); g.fillStyle = '#fff'; g.fillRect(x0, y0, w, h); g.fillStyle = '#000'; for (let i = 1; i < bars[0]; i++) g.fillRect(x0 + (w * i) / bars[0] - (bar * m) / 2, y0, bar * m, h); for (let i = 1; i < bars[1]; i++) g.fillRect(x0, y0 + (h * i) / bars[1] - (bar * m) / 2, w, bar * m); }, 0.0093 * near);
  const tree = leaves ? sheet((g) => { g.fillStyle = '#fff'; g.fillRect(0, 0, n, n); g.fillStyle = g.strokeStyle = '#000'; for (let k = 0; k < leaves / 15; k++) { let x = x0 + w * (0.15 + 0.85 * random()), y = y0 - 0.1 * h + 0.5 * h * random(), a = 0.4 + 1.6 * random(); g.lineWidth = 0.02 * m; for (let i = 0; i < 15; i++) { const X = x + Math.cos(a) * 0.075 * m, Y = y + Math.sin(a) * 0.075 * m; g.beginPath(); g.moveTo(x, y); g.lineTo(X, Y); g.stroke(); x = X; y = Y; a += (random() - 0.5) * 0.5; const b = a + (i % 2 ? 1 : -1) * (0.7 + 0.5 * random()), L = (0.09 + 0.05 * random()) * m; g.beginPath(); g.ellipse(x + Math.cos(b) * L / 2, y + Math.sin(b) * L / 2, L / 2, L / 5, b, 0, 7); g.fill(); } } }, 0.0093 * far) : null;
  const d = new Uint8Array(n * n * 4).fill(255); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x, v = 255 * (floor + (1 - floor) * panes[i] * (tree ? tree[i] : 1)), k = ((n - 1 - y) * n + x) * 4; d[k] = d[k + 1] = d[k + 2] = v; }
  const t = new THREE.DataTexture(d, n, n); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
// Opal glass globe with a lamp in it. A flat emissive color reads as a paper disc: the middle, where the bulb shines through, is three times brighter than the rim, and paler.
// The globe casts as a closed ball, so the window gives it a round shadow. Its own light starts outside the glass. box: what its light must shade, six faces of shadow map; leave it out for a light without shadow
export async function globeLamp({ THREE, renderer, scene }, { at, radius = 0.14, candela = 1.2, color = 0xffc489, middle = 2.6, rim = 0.8, reach = 4, box = null } = {}) {
  const gl = renderer.isWebGLRenderer, m = new THREE[gl ? 'MeshPhysicalMaterial' : 'MeshPhysicalNodeMaterial']({ color: 0x3a3632, roughness: 0.12, emissive: 0xffffff }), warm = new THREE.Color(color), hot = warm.clone().lerp(new THREE.Color(1, 0.96, 0.88), 0.75).multiplyScalar(middle), low = warm.clone().multiplyScalar(rim); m.name = 'opal glass';
  if (gl) m.onBeforeCompile = (s) => { s.uniforms.uHot = { value: hot }; s.uniforms.uLow = { value: low }; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uHot, uLow;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance = mix(uLow, uHot, pow(saturate(dot(normal, normalize(vViewPosition))), 2.2));'); };
  else { const { mix, vec3, normalView, positionViewDirection } = await import('three/tsl'); m.emissiveNode = mix(vec3(...low.toArray()), vec3(...hot.toArray()), normalView.dot(positionViewDirection).clamp().pow(2.2)); }
  const globe = new THREE.Mesh(new THREE.SphereGeometry(radius, 64, 40), m), light = new THREE.PointLight(color, candela, reach, 2); globe.name = 'lamp globe'; light.name = 'lamp'; globe.castShadow = true; globe.position.set(...at); light.position.set(...at); scene.add(globe, light); light.updateMatrixWorld();
  if (box) { fitShadow(THREE, light, box, { softness: 0.03, mapSize: 1024, near: radius * 1.05 }); light.shadow.normalBias = 0.01; } return { globe, light };
}
// Still scene: draws a flat matte wall or floor once with all its light and shadows, then shows that picture. The wall costs one texture read, and the light can be left out of it
// mesh: a PlaneGeometry facing the room. Call it again after a change of light: the lit material comes back for the new picture, and the former one is freed. px: pixels per meter
export function bakePlane({ THREE, renderer, scene }, mesh, { px = 160 } = {}) {
  const { lit: own, before } = mesh.userData; if (own && before && mesh.material.isMeshBasicMaterial) { mesh.material.map.renderTarget.dispose(); mesh.material.dispose(); mesh.geometry.dispose(); mesh.material = own; Object.assign(mesh, before); }
  mesh.updateWorldMatrix(true, false); mesh.geometry.computeBoundingBox(); const b = mesh.geometry.boundingBox, w = b.max.x - b.min.x, h = b.max.y - b.min.y, gl = renderer.isWebGLRenderer, eye = new THREE.OrthographicCamera(-w / 2, w / 2, h / 2, -h / 2, 0, 0.02);
  eye.matrixAutoUpdate = false; eye.matrix.copy(mesh.matrixWorld).multiply(new THREE.Matrix4().makeTranslation(0, 0, 0.01)); eye.matrixWorldNeedsUpdate = true; eye.updateMatrixWorld(true); eye.layers.enableAll(); // one centimeter from the wall: everything else is behind it, and still casts its shadow
  const target = new THREE[gl ? 'WebGLRenderTarget' : 'RenderTarget'](Math.round(w * px), Math.round(h * px), { type: THREE.HalfFloatType }), was = renderer.getRenderTarget(), t = target.texture; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8;
  renderer.setRenderTarget(target); renderer.render(scene, eye); renderer.setRenderTarget(was); mesh.userData.before = { geometry: mesh.geometry, receiveShadow: mesh.receiveShadow }; const g = mesh.geometry = mesh.geometry.clone(), P = g.attributes.position, U = new Float32Array(P.count * 2); for (let i = 0; i < P.count; i++) { U[i * 2] = (P.getX(i) - b.min.x) / w; const v = (P.getY(i) - b.min.y) / h; U[i * 2 + 1] = gl ? v : 1 - v; } g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); // 0 to 1 over the plane. WebGPURenderer writes a render target from the top
  const lit = mesh.material; mesh.material = new THREE.MeshBasicMaterial({ map: t }); mesh.userData.lit = lit; mesh.receiveShadow = false; return target;
}
