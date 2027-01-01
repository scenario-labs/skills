# Car paint, skin, panoramas and area lights

Four things that a default material or a default light gets wrong. The code runs on `WebGLRenderer`,
on `WebGPURenderer` and on its WebGL 2 fallback, r188. The blocks form one module when joined in
order.

Contents: [car paint](#car-paint), [skin](#skin), [a panorama with a sun](#a-panorama-with-a-sun),
[area lights](#area-lights).

## Car paint

Long, clean light lines sell a car body. They live in the clear coat, and the color lives under it.
`metalness: 1` with a color and nothing on top gives anodized metal. A clear coat over a glossy base
gives two sharp reflections, one on top of the other, and looks like plastic.

- **Clear coat:** 1, roughness 0.02 to 0.04. It carries the lines.
- **Base coat:** roughness 0.45 to 0.55, so the color spreads softly under them.
- **Flakes:** a random tilt per flake in a normal map, tile in meters. They act on the base only:
  the coat stays a mirror. Mipmaps erase them at a distance, as in life.

```js
import { studioEnvironment } from 'studio';

// metallic: false for a solid paint. flake: size in meters. sparkle: tilt of the flakes. unit: meters covered by one UV unit
export function carPaint(THREE, hex, { metallic = true, flake = 0.0005, sparkle = 0.35, coat = 0.03, unit = 1, size = 512, seed = 1 } = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color: hex, metalness: metallic ? 0.85 : 0, roughness: metallic ? 0.48 : 0.6, clearcoat: 1, clearcoatRoughness: coat }); m.name = 'car paint'; if (!metallic) return m;
  const random = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const n = size / 2, d = new Uint8Array(size * size * 4).fill(255), tilt = Array.from({ length: n * n }, () => { const a = random() * 6.283, r = sparkle * random(); return [Math.cos(a) * r, Math.sin(a) * r]; });
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const [u, v] = tilt[(y >> 1) * n + (x >> 1)], i = (y * size + x) * 4, z = Math.sqrt(1 - u * u - v * v); d[i] = 127.5 + 127.5 * u; d[i + 1] = 127.5 + 127.5 * v; d[i + 2] = 127.5 + 127.5 * z; }
  const t = new THREE.DataTexture(d, size, size); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.setScalar(unit / (flake * n)); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true;
  m.normalMap = t; return m;
}

// Cards for a car that points along X, camera on +Z. Longer than the car: a card that ends on the body cuts its line. Between two cards it is dark, and that dark band draws the shoulder
export const CAR_CARDS = [
  { name: 'roof bank', w: 11, h: 1.7, at: [0, 3.8, 0.9], v: 6, soft: 0.5 },
  { name: 'shoulder strip', w: 11.5, h: 0.5, at: [0, 1.9, 5.2], v: 7, soft: 0.4 },
  { name: 'low fill', w: 11, h: 1.1, at: [0, -0.5, 5.8], v: 0.7, soft: 0.8 },
  { name: 'nose', w: 0.5, h: 4.5, at: [-5.6, 1.5, 1.6], v: 2.5, soft: 0.8 }, { name: 'tail', w: 0.7, h: 4.5, at: [5.6, 1.5, -1], v: 5, soft: 0.6 },
  { name: 'back edge', w: 11, h: 0.5, at: [0, 2.6, -5.4], v: 8, soft: 0.4 },
  { name: 'floor', w: 11.5, h: 11.5, at: [0, -3.4, 0], v: 0.12, soft: 0.6 },
];
export const carStudio = (THREE, renderer, scene) => { scene.environment = studioEnvironment(THREE, renderer, CAR_CARDS, { size: 512, room: 0.006 }); scene.environmentIntensity = 0.8; };
```

## Skin

Three causes make a face look like plastic or clay: one roughness everywhere, a reflection as strong
as plastic, and a shadow edge that goes from skin to gray. In skin, red light travels farther, so
the edge of the light turns red before it turns dark.

This recipe is for a character at medium distance, on any renderer. For a person who must look real
in close-up, load `scenario-threejs-characters` and read its `realistic-people.md`.

- **Reflection:** `ior` 1.4, which reflects 2.8% instead of 4%.
- **Roughness by zone:** 0.55 on the cheeks, 0.08 less on forehead, nose and chin, 0.2 less on lips.
  Zones are balls on the head, in the bind pose. Find a center with a raycast, then
  `mesh.worldToLocal(hit.point)`.
- **Red edge:** only where a direct light reaches the surface, so it never fights the shadow map.
- **Ears and nostrils:** light from behind shows red through thin parts. The rim light must not cast
  a shadow, or the ear shades its own back.
- **Eyes:** roughness 0.05 or a clear coat, and one card in front, high and to the side. Without
  that small highlight, the eye looks dead.

```js
// zones: [{ at: [x, y, z], r, rough: -0.12, thin: 1 }], in the space of the geometry. rough: added to the roughness. thin: how much light passes from behind
export function skinZones(THREE, geometry, zones) {
  const p = geometry.attributes.position, out = new Float32Array(p.count * 2), v = new THREE.Vector3(), c = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); for (const { at, r, rough = 0, thin = 0 } of zones) { const k = 1 - THREE.MathUtils.smoothstep(v.distanceTo(c.set(...at)), r * 0.45, r); out[i * 2] += rough * k; out[i * 2 + 1] = Math.max(out[i * 2 + 1], thin * k); } }
  geometry.setAttribute('skinZone', new THREE.BufferAttribute(out, 2));
}

// from: the material of the model. edge: strength of the red edge, 0 to 1. Call skinZones() on every geometry that uses the material, with [] when it has no zone
export async function skinMaterial(THREE, renderer, from, { roughness = 0.55, edge = 0.6, through = [0.55, 0.1, 0.035] } = {}) {
  const gl = renderer.isWebGLRenderer, m = new THREE[gl ? 'MeshPhysicalMaterial' : 'MeshPhysicalNodeMaterial']({ name: from.name || 'skin', roughness, ior: 1.4 }), power = [1 - 0.38 * edge, 1 + 0.02 * edge, 1 + 0.1 * edge];
  for (const k of ['color', 'map', 'normalMap', 'normalScale', 'aoMap', 'aoMapIntensity', 'side', 'vertexColors', 'alphaTest', 'transparent']) if (from[k] !== undefined && from[k] !== null) m[k] = from[k]; // a painted roughness map: add 'roughnessMap' and set roughness 1
  if (gl) {
    m.onBeforeCompile = (s) => {
      const swap = (stage, a, b) => { if (!s[stage].includes(a)) throw new Error(`skinMaterial: ${a} is missing in r${THREE.REVISION}`); s[stage] = s[stage].replace(a, () => b); };
      s.uniforms.uEdge = { value: new THREE.Vector3(...power) }; s.uniforms.uThrough = { value: new THREE.Vector3(...through) };
      swap('vertexShader', '#include <common>', '#include <common>\nattribute vec2 skinZone; varying vec2 vSkin;'); swap('vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\nvSkin = skinZone;');
      swap('fragmentShader', '#include <common>', '#include <common>\nvarying vec2 vSkin; uniform vec3 uEdge; uniform vec3 uThrough;'); swap('fragmentShader', '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor + vSkin.x, .05, 1.);');
      swap('fragmentShader', '#include <lights_physical_pars_fragment>', /* glsl */`#include <lights_physical_pars_fragment>
        void RE_Direct_Skin(const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
          RE_Direct_Physical(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
          float nl = dot(geometryNormal, directLight.direction), lit = saturate(nl);
          reflectedLight.directDiffuse += directLight.color * (pow(vec3(lit), uEdge) - lit + saturate(.3 - nl) * vSkin.y * uThrough) * BRDF_Lambert(material.diffuseContribution);
        }
        #undef RE_Direct
        #define RE_Direct RE_Direct_Skin`);
    };
    return m;
  }
  const { attribute, materialRoughness, normalView, diffuseContribution, vec3 } = await import('three/tsl'), zone = attribute('skinZone', 'vec2').toVarying();
  m.roughnessNode = materialRoughness.add(zone.x).clamp(0.05, 1);
  class Skin extends THREE.PhysicalLightingModel {
    direct(input, builder) {
      super.direct(input, builder); const nl = normalView.dot(input.lightDirection), lit = nl.clamp();
      input.reflectedLight.directDiffuse.addAssign(input.lightColor.mul(vec3(lit).pow(vec3(...power)).sub(lit).add(nl.negate().add(0.3).clamp().mul(zone.y).mul(vec3(...through)))).mul(diffuseContribution).mul(1 / Math.PI));
    }
  }
  m.setupLightingModel = () => new Skin(); return m;
}
```

## A panorama with a sun

An outdoor `.hdr` contains its sun. As an environment, that sun lights the subject and casts no
shadow. Add a key light, and the sun counts twice, often from another side. This function takes the
sun out of the file and gives the same amount of light to a `DirectionalLight`, from the same
direction. On a quarry panorama with a low sun, a gray ball kept its brightness within 4 levels of
255 at six points, and gained a shadow.

```js
// turn: degrees around Y, for the picture, the reflections and the sun together. level: one factor for the whole sky. cap: what stays in the file, in multiples of the mean of the sky
export async function sunlitPanorama({ THREE, scene }, url, { turn = 0, level = 1, cap = 12, background = true } = {}) {
  const L = /\.exr/i.test(url) ? (await import('three/addons/loaders/EXRLoader.js')).EXRLoader : (await import('three/addons/loaders/HDRLoader.js')).HDRLoader;
  const map = await new L().setDataType(THREE.FloatType).loadAsync(url), { data, width: w, height: h } = map.image, step = data.length / (w * h), lum = (i) => 0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2];
  const rows = Array.from({ length: h }, (_, y) => { const v = (y + 0.5) / h, lat = (map.flipY ? 0.5 - v : v - 0.5) * Math.PI; return { y: Math.sin(lat), q: Math.cos(lat), solid: (2 * Math.PI / w) * (Math.PI / h) * Math.cos(lat) }; });
  let mean = 0; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) mean += lum((y * w + x) * step) * rows[y].solid; mean /= 4 * Math.PI;
  const top = mean * cap, sum = [0, 0, 0], at = new THREE.Vector3();
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * step, l = lum(i); if (l <= top) continue; const k = 1 - top / l, r = rows[y], a = ((x + 0.5) / w - 0.5) * 2 * Math.PI, e = l * k * r.solid;
    for (let c = 0; c < 3; c++) { sum[c] += data[i + c] * k * r.solid; data[i + c] *= 1 - k; } at.x += Math.cos(a) * r.q * e; at.y += r.y * e; at.z += Math.sin(a) * r.q * e;
  }
  map.mapping = THREE.EquirectangularReflectionMapping; map.needsUpdate = true; scene.environment = map; scene.environmentIntensity = level; scene.environmentRotation.set(0, THREE.MathUtils.degToRad(turn), 0);
  if (background) { scene.background = map; scene.backgroundIntensity = level; scene.backgroundRotation.copy(scene.environmentRotation); }
  const strength = Math.max(...sum); if (!strength) return { sun: null, map }; // an overcast sky or a room without a lamp above the cap
  const sun = new THREE.DirectionalLight(new THREE.Color(...sum.map((v) => v / strength)), strength * level); sun.name = 'key'; sun.position.copy(at.normalize().applyEuler(scene.environmentRotation)); scene.add(sun, sun.target); return { sun, map };
}
```

`sun` is `null` for an overcast sky: leave the next step out and run the meter. Otherwise move the
sun along its own direction, `sun.position.multiplyScalar(3 * size)`, call `fitShadow()`, and run
the meter. Correct with `level`, which keeps the ratio of the place. A file in 8 bits, or one whose
sun is clipped, gives a weak key or none: read `sun.intensity`.

## Area lights

| You need                                                         | Take                                                                                                                |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| A shape in the reflections of a product                          | A card in `studioEnvironment()`. It costs nothing per frame                                                         |
| Soft light that falls off near a window, a lit panel or a screen | `RectAreaLight`. Real distance, real shape in the reflections, **no shadow**                                        |
| A shadow                                                         | A spot or directional light with a wide edge, `fitShadow()`. Beside an area light, the spot takes most of the light |

```js
// at, look: arrays. nits: radiance of the panel, the same scale as a card. panel: draw the panel itself. Without the tables, the light is black on WebGLRenderer and throws on WebGPURenderer
export async function areaLight({ THREE, renderer, scene }, { at, look, w, h, nits = 6, color = 0xffffff, panel = true }) {
  if (renderer.isWebGLRenderer) (await import('three/addons/lights/RectAreaLightUniformsLib.js')).RectAreaLightUniformsLib.init();
  else THREE.RectAreaLightNode.setLTC((await import('three/addons/lights/RectAreaLightTexturesLib.js')).RectAreaLightTexturesLib.init());
  const light = new THREE.RectAreaLight(color, nits, w, h); light.position.set(...at); light.lookAt(...look); scene.add(light);
  if (panel) { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h).rotateY(Math.PI), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(nits) })); light.add(p); } // the light shines along its own -Z
  return light;
}
```

It lights `MeshStandardMaterial` and `MeshPhysicalMaterial` only, and it passes through walls: keep
it inside the room.
