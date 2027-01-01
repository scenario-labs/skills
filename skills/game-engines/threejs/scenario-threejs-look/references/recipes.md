# Recipes

Seven looks with the numbers that worked, on detailed subjects, on r188. The code blocks of this
file form one module when joined in order. Every function takes
`{ THREE, renderer, scene, camera, subject }`. The product and character looks run on both
renderers. The others need `WebGPURenderer` and also ran on its WebGL 2 fallback, except the light
map.

Contents: [shared helpers](#shared-helpers), [product](#product), [character](#character),
[outdoor](#outdoor-golden-hour-overcast-night), [toon](#toon), [ink](#ink-and-hatching),
[interior](#interior).

| Look        | Key to fill                                          | Gray ball                 | Tone curve, exposure | Lens (vertical)  |
| ----------- | ---------------------------------------------------- | ------------------------- | -------------------- | ---------------- |
| Product     | 2.5                                                  | 0.18                      | Neutral 1.22         | 15 to 20 degrees |
| Character   | 2.5                                                  | 0.18 at the head          | AgX 0.81             | 24 degrees       |
| Golden hour | 1.6 from the camera side, 12 from lit to shaded side | 0.22                      | AgX 1.0              | 26 degrees       |
| Overcast    | 1.1                                                  | 0.16                      | AgX 1.0              | 26 degrees       |
| Night       | 1.4, five lamps                                      | 0.06                      | AgX 1.15             | 26 degrees       |
| Interior    | 1.9 to 4.3                                           | 0.11 to 0.14 at the bench | AgX 0.81             | 50 degrees       |

Start with these values, then run the meter: another subject, scale or camera moves them. Bloom and
vignette values in the comments are for `finish()`. The chain of `scenario-threejs-post-cameras` has
other formulas: bloom 0.02 to 0.05, vignette 0.12.

## Shared helpers

`studio.js` and `finish_webgpu.js` are in [scripts](../scripts). Copy them into the project. In an
import map, point `studio` and `finish` at the copies.

```js
import { studioEnvironment, aimCard, fitShadow, sweep } from 'studio';

// azimuth 0 looks to +z, 90 to +x. In scenario-threejs-worlds, 0 looks to -z: there, use 180 minus this one
const direction = (THREE, elevation, azimuth) => new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - elevation), THREE.MathUtils.degToRad(azimuth));

// A key light aimed at the subject, with a shadow fitted on it. softness in meters.
function keyLight({ THREE, scene, subject }, { color, intensity, elevation, azimuth, softness, mapSize = 2048, normalBias = 0 }) {
  const box = new THREE.Box3().setFromObject(subject), center = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3()).length();
  const light = new THREE.DirectionalLight(color, intensity); light.name = 'key';
  light.target.position.copy(center); light.position.copy(center).addScaledVector(direction(THREE, elevation, azimuth), size * 3);
  scene.add(light, light.target); light.updateMatrixWorld(); light.target.updateMatrixWorld();
  fitShadow(THREE, light, box, { softness, mapSize }); light.shadow.normalBias = normalBias; // above 0 only when a mesh is double sided
  return light;
}

// Sky light from a gradient: zenith and horizon above, one color below. Colors are linear radiance.
function dome({ THREE, renderer }, { zenith, horizon, ground }) {
  const g = new THREE.SphereGeometry(100, 48, 32), p = g.attributes.position, c = [];
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 100; c.push(...(y > 0 ? horizon.map((v, k) => v + (zenith[k] - v) * y) : ground)); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
  const s = new THREE.Scene(); s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  return new THREE.PMREMGenerator(renderer).fromScene(s, 0, 1, 200).texture;
}
```

## Product

Tested on a 40 mm chronograph: brushed and polished steel, engraved ceramic, crystal, padded
leather. Sizes below are for an object of 8 cm. Card positions do not change with scale, because an
environment stores directions.

```js
export function product(ctx, { facePoint, faceNormal, ground = 0, overhead = false }) {
  const { THREE, renderer, scene, camera, subject } = ctx;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.22;
  scene.environment = studioEnvironment(THREE, renderer, [
    aimCard(THREE, camera, facePoint, faceNormal, { name: 'face card', w: 1.5, h: 2.6, v: 1.1, shift: 0.5, up: 0.1 }), // one per flat hero face
    { name: 'overhead bank', w: 5, h: 2.6, at: [-0.4, 3.9, -0.6], v: 3, soft: 0.8 },
    { name: 'left bank', w: 2.6, h: 4.5, at: [-4.5, 1.4, 1.2], v: 7, soft: 0.85 },
    { name: 'right strip', w: 0.8, h: 5, at: [4.6, 1.6, -0.6], v: 13, soft: 0.6 },
    { name: 'low front', w: 5, h: 2.2, at: [-0.9, -1.7, 4.8], v: 6, soft: 0.9 }, // lights what faces down and forward
    { name: 'front fill', w: 6, h: 1.6, at: [2.2, 0.7, 5.6], v: 0.45, soft: 0.9 },
    { name: 'back edge', w: 5, h: 0.5, at: [0, 2.8, -5], v: 9, soft: 0.5 },
    { name: 'floor bounce', w: 9, h: 9, at: [0, -3.4, 0], v: 0.16, soft: 0.8 },
  ], { size: 512 });
  scene.environmentIntensity = 0.65;

  // Key at 45 to 50 degrees from the face, out of its mirror direction. Lower: the rim shades the face. In the mirror direction: a white flare on the glass
  const box = new THREE.Box3().setFromObject(subject); box.min.y = ground; box.expandByVector(new THREE.Vector3(0.03, 0, 0.03));
  const key = new THREE.SpotLight(0xfff7ee, 12.4, 0, 0.2, 1, 2); key.name = 'key';
  key.position.set(-1.0, 0.85, 0.7); box.getCenter(key.target.position); scene.add(key, key.target);
  key.updateMatrixWorld(); key.target.updateMatrixWorld(); fitShadow(THREE, key, box, { softness: 0.0009, cone: true }); // cone: the key is narrowed to the watch, so the paper around it stays dark

  // Without an AO pass (WebGLRenderer): 5 % of the light from straight above, with a wide shadow, grounds the object
  if (overhead) {
    const top = new THREE.DirectionalLight(0xffffff, 0.55); top.name = 'overhead shadow'; box.getCenter(top.target.position);
    top.position.copy(top.target.position).add(new THREE.Vector3(-0.08, 1, 0.12)); scene.add(top, top.target); top.updateMatrixWorld(); top.target.updateMatrixWorld();
    fitShadow(THREE, top, box, { softness: 0.008, mapSize: 512 }); scene.environmentIntensity *= 0.85;
  }
  return key;
}

// Backdrop: dark paper without a horizon, and one lamp on it. Dithering stops bands in the gradient
export function backdrop({ THREE, scene }, { color = [0.036, 0.062, 0.066], light = 5 } = {}) {
  const paper = sweep(THREE, { floor: 1, depth: 0.34, radius: 0.3, height: 1.4, width: 4, color, roughness: 0.8 }); paper.material.dithering = true;
  const glow = new THREE.SpotLight(0xbfe6ea, light, 0, 0.42, 1, 2); glow.name = 'backdrop glow'; glow.position.set(0.55, 0.75, 0.1); glow.target.position.set(0.12, 0.12, -0.6);
  scene.add(paper, glow, glow.target); return paper;
}

// Exact page color instead of a backdrop. The renderer needs { alpha: true }. The color is CSS, the floor only draws the shadow of the key: add contactShade() of materials.md, or the object floats. A white product reads 239 at most with Neutral: on a page in #fff it looks gray, so take #efefef or darker
export function onPageColor({ THREE, renderer, scene }, hex) {
  scene.background = null; renderer.setClearColor(0x000000, 0); document.body.style.background = hex;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.38 })); floor.receiveShadow = true; scene.add(floor); return floor;
}
```

Material values of that watch, all `MeshPhysicalMaterial`, linear base colors:

| Part                  | Values                                                                                                                                        |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Brushed steel, turned | 0.56, 0.57, 0.58; roughness 0.34 with a streak map; `anisotropy` 0.75, `anisotropyRotation` `Math.PI / 2` on a lathe                          |
| Polished steel        | 0.60, 0.61, 0.62; roughness 0.09                                                                                                              |
| Sunburst dial         | base 0.20 only, roughness 0.32, `anisotropy` 0.9, UVs running around the center. At 0.86 the brushed lobe spread the key and clipped the dial |
| Engraved ceramic      | markings in the color map, and a normal map made from the same drawing; roughness 0.22                                                        |
| Crystal, flat         | `reflectionGlass()` with `specularIntensity` 0.14: a watch crystal has an anti-reflection coating                                             |
| Leather               | roughness 0.56, cell normal map at 0.55; base color from the brand step                                                                       |

WebGPU finish:
`finish(renderer, scene, camera, { radius: 0.011, strength: 1.8, polish: true, focus })`. Add
`exact: [logoMaterial]` for a flat logo in the scene: it read the exact hex with either AO, on
WebGPU and on the fallback.

A first version had the key at (-0.5, 0.8, 1.0), in the mirror direction of the crystal: a white
flare. A grazing key, 22 degrees above the dial, let the bezel shade a third of it. The chosen
position is 48 degrees from the axis of the dial.

## Character

Tested on a generated full-body model with painted skin and eyes, framed on head and shoulders. The
key lights the whole body, its shadow covers 0.9 m around the head. For a full figure, pass the box
of the subject with its floor to `fitShadow()`, softness 0.02.

```js
// head: world position between the eyes. unit: about half the head height plus the hair, 0.45 m for a 1.8 m person
export function character({ THREE, renderer, scene, subject }, { head, unit = 0.45, side = -1 }) {
  renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 0.81;
  const lamp = (name, at, intensity, color) => {
    const l = new THREE.DirectionalLight(color, intensity); l.name = name; l.target.position.copy(head);
    l.position.copy(head).add(new THREE.Vector3(...at).multiplyScalar(unit * 3)); scene.add(l, l.target); l.updateMatrixWorld(); l.target.updateMatrixWorld(); return l;
  };
  const key = lamp('key', [side * 1.5, 1.5, 2], 4.1, 0xfff0e0); // 37 degrees to the side, 31 degrees up
  fitShadow(THREE, key, new THREE.Box3(head.clone().subScalar(0.5), head.clone().addScalar(0.4)), { softness: 0.008 }); key.shadow.normalBias = 0.003;
  lamp('rim', [-side * 1.6, 1.2, -2], 9, 0xcfe2ff);
  scene.environment = studioEnvironment(THREE, renderer, [
    { name: 'fill', w: 4, h: 5, at: [-side * 4.2, 0.8, 2.4], v: 1.5, soft: 0.9 },
    { name: 'eye light', w: 1.6, h: 1.1, at: [side * 1.5, 1.7, 4.6], v: 9, soft: 0.5 },
    { name: 'top', w: 5, h: 2, at: [0, 4, -1], v: 1.2, soft: 0.9 },
  ], { room: 0.03 });
  scene.environmentIntensity = 1.5; return key;
}
```

- A key 60 degrees up, as in many portrait presets, put a nose shadow on the lip and dark sockets on
  this face. 30 degrees up did not.
- 2.5 to 1 kept both eyes readable. 4 to 1 is a mood. 8 to 1 lost half the mouth.
- **Painted light.** Capture the head once with `new MeshBasicMaterial({ map: material.map })`. On
  this model it showed a highlight in each eye, on the nose and on the lip: all paint. Then put
  `side` on the side of the painted highlight and leave out the eye light, or the eye shows two
  lamps.

## Outdoor: golden hour, overcast, night

Tested on a street block of 14 m with about 60 materials.

```js
import { color, fog, mix, rangeFogFactor, exponentialHeightFogFactor, screenUV } from 'three/tsl';
import { SkyMesh } from 'three/addons/objects/SkyMesh.js';

function sky({ THREE, renderer }, elevation, azimuth) {
  const s = new THREE.Scene(), k = new SkyMesh(); k.scale.setScalar(9000); k.rayleigh.value = 2; k.mieCoefficient.value = 0.0225; k.mieDirectionalG.value = 0.8;
  k.sunPosition.value.copy(direction(THREE, elevation, azimuth)); k.showSunDisc.value = false; // the key light is the sun: a disc would count it twice
  s.add(k); return new THREE.PMREMGenerator(renderer).fromScene(s, 0, 1, 20000).texture;
}

export function goldenHour(ctx) { // finish: bloom 0.08, vignette 0.3, grain 0.02
  const { THREE, renderer, scene } = ctx; renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1;
  scene.environment = sky(ctx, 11, -40); scene.environmentIntensity = 0.5;
  const haze = color(0xe0a878); scene.backgroundNode = mix(haze, color(0x7f9cc0), screenUV.y.oneMinus().sub(0.45).mul(1.6).clamp()); scene.fogNode = fog(haze, rangeFogFactor(35, 190));
  return keyLight(ctx, { color: 0xffb070, intensity: 8.5, elevation: 11, azimuth: -40, softness: 0.06, normalBias: 0.02 });
}

export function overcast(ctx) { // finish: AO radius 0.45, strength 2. Without AO this look floats
  const { THREE, renderer, scene } = ctx; renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1;
  scene.environment = dome(ctx, { zenith: [1.53, 1.6, 1.7], horizon: [0.7, 0.73, 0.77], ground: [0.2, 0.21, 0.23] }); scene.environmentIntensity = 1.05;
  const haze = color(0xb9c1c8); scene.backgroundNode = haze; scene.fogNode = fog(haze, rangeFogFactor(30, 140));
  return keyLight(ctx, { color: 0xf2f6ff, intensity: 0.7, elevation: 62, azimuth: -30, softness: 0.35, normalBias: 0.02 });
}

// lamps: [x, y, z, color, candela], each at least 1.2 m from a wall. Closer, the wall clips to white. cast: how many of them cast a shadow, the first ones
export function night(ctx, lamps, { cast = 1 } = {}) { // finish: bloom 0.35, vignette 0.25, grain 0.025
  const { THREE, renderer, scene, subject } = ctx; renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.15;
  const blue = [0.05, 0.085, 0.17]; scene.environment = dome(ctx, { zenith: blue, horizon: blue, ground: [0.02, 0.03, 0.06] });
  const haze = color(0x0c1424); scene.backgroundNode = haze; scene.fogNode = fog(haze, exponentialHeightFogFactor(0.02, 3));
  const box = new THREE.Box3().setFromObject(subject);
  for (const [i, [x, y, z, c, candela]] of lamps.entries()) {
    const light = new THREE.PointLight(c, candela, 14, 2), bulb = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(14) })); // 14: lowered for the lens. Its true value, candela / (3.14 x radius²), is near 1,000 and would only feed the bloom
    light.position.set(x, y, z); bulb.position.copy(light.position); scene.add(light, bulb); // every light in a night scene has a visible source
    if (i < cast) { light.updateMatrixWorld(); fitShadow(THREE, light, box, { softness: 0.06, mapSize: 1024, near: 0.12 }); light.shadow.normalBias = 0.03; }
  }
  subject.traverse((o) => { if (o.isMesh) for (const m of [o.material].flat()) if (m.emissiveMap) m.emissiveIntensity = 3; });
  return keyLight(ctx, { color: 0x9dbbff, intensity: 1.1, elevation: 42, azimuth: 75, softness: 0.1, normalBias: 0.02 });
}
```

Lamps used: two street lamps at 34 cd, one shop light at 26, one sign at 24, one cold tube at 28.

## Toon

```js
import { float, toonOutlinePass } from 'three/tsl';

export function toon(ctx, { ramp = [70, 150, 255], outline = 0.0022 } = {}) {
  const { THREE, renderer, scene, camera, subject } = ctx, steps = new THREE.DataTexture(new Uint8Array(ramp), ramp.length, 1, THREE.RedFormat); steps.needsUpdate = true; // nearest filtering is the default of DataTexture
  const made = new Map(), flat = (m) => {
    if (!made.has(m)) made.set(m, new THREE.MeshToonNodeMaterial({ color: m.color, map: m.map, gradientMap: steps, transparent: m.transparent, opacity: m.opacity, side: m.side, alphaTest: m.alphaTest, vertexColors: m.vertexColors }));
    return made.get(m);
  };
  subject.traverse((o) => { if (o.isMesh) o.material = Array.isArray(o.material) ? o.material.map(flat) : flat(o.material); });
  scene.background = new THREE.Color(0xf3e3c8); scene.add(new THREE.AmbientLight(0xc9d4ff, 1.1)); renderer.toneMapping = THREE.NoToneMapping;
  keyLight(ctx, { color: 0xfff1d8, intensity: 2.6, elevation: 42, azimuth: -48, softness: 0.03, normalBias: 0.02 });
  const pipeline = new THREE.RenderPipeline(renderer); pipeline.outputNode = toonOutlinePass(scene, camera, color(0x2a1e2e), float(outline), float(1)); return () => pipeline.render();
}
```

## Ink and hatching

[ink_webgpu.js](../scripts/ink_webgpu.js) draws it. Light for it:
`HemisphereLight(0xffffff, 0xb8b0a0, 1.1)` and one key at 3.4, elevation 36, azimuth -12, softness
0.02.

| Setting            | Value            | Why                                                                                                            |
| ------------------ | ---------------- | -------------------------------------------------------------------------------------------------------------- |
| `levels`           | 0.62, 0.36, 0.20 | Light on the surface where each hatch direction starts. Too much hatching: raise the key before touching these |
| `spacing`, `width` | 8 px, 1.15 px    | Denser than 6 px turns gray at a distance                                                                      |
| `wobble`           | 0.45 px          | Lines look drawn. Above 1 px, small parts break up                                                             |
| `fade`             | 60 to 120 m      | Hatching disappears with distance, color bleaches to paper                                                     |

Three choices make it hold on real models. The outline compares `1/z`, not `z`: with `z`, a floor
seen at a low angle turned solid black near the horizon. Samples fall on whole pixels. Hatching
follows light divided by base color, so dark paint stays unhatched.

## Interior

Tested on a furnished room of 6 x 4.5 x 2.9 m: 40 books, bench, stool, plants, three dense generated
props. Sun through a window, a sky panel, a desk lamp.

1. **Shell.** Walls 0.25 m thick that overlap at every corner, or one mitered solid from `walls()`
   in `scenario-threejs-modeling`. Never boxes that only touch.
   `material.shadowSide = THREE.FrontSide` on walls and ceiling: with the default, the inner face
   casts, and sun leaks along each inner corner. The lit face is then in the shadow map, so the sun
   needs `shadow.normalBias = 0.004` (map of 4,096 px on this room), or the walls get stripes. Leave
   the floor on the default, or it gets stripes.
2. **Light sources.** The sky is an emissive panel outside the window (7), the bulb an emissive ball
   (160), the sun a `DirectionalLight` (14, `0xffdcae`). The bake takes every visible surface as
   opaque, so a panel in the path of the sun removes the bounce of the sun. Then use a sky picture
   instead: `scene.background` with `EquirectangularReflectionMapping`, strength in
   `backgroundIntensity`. A plain color there gives no light to the bake. Glass counts as a wall
   too: `bakeLightMap()` hides it, and it stays out of `room`.
3. **Diffuse light.** Light map on the WebGPU backend, probe grid anywhere. Never both on one
   surface, and never a light map with a full environment: each adds its own diffuse light. Loose
   and moving props take the grid or the capture.
4. **Reflections.** One capture of the lit room, projected on the room's box.
5. **Finish.** AO radius 0.12, strength 1.4.

```js
import { getParallaxCorrectNormal, lights, normalView, pmremTexture, positionViewDirection, reflectVector, roughness, texture, vec3 } from 'three/tsl';

// Average linear color of a map: the ray tracer reads material.color and ignores maps, so a wood floor with a white base color bounces like snow
function meanColor(THREE, material) {
  const mean = material.color.clone(), map = material.map, given = material.userData.meanColor; if (given) return mean.multiply(given); if (!map) return mean;
  if (map.isCompressedTexture) throw new Error(`${material.name || 'a material'}: its map is compressed, the page cannot read it. Set material.userData.meanColor, a linear Color`);
  let d = map.image.data, top = d instanceof Uint8Array || d instanceof Uint8ClampedArray ? 255 : 1; // a DataTexture holds its own numbers; half floats are not read here
  if (!d) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(map.image, 0, 0, 64, 64); d = x.getImageData(0, 0, 64, 64).data; top = 255; }
  const space = map.colorSpace === THREE.SRGBColorSpace ? THREE.SRGBColorSpace : THREE.LinearSRGBColorSpace, sum = new THREE.Color(0, 0, 0), one = new THREE.Color(), step = 4 * Math.max(1, Math.floor(d.length / 4 / 4096)); let n = 0;
  for (let i = 0; i < d.length; i += step, n++) sum.add(one.setRGB(d[i] / top, d[i + 1] / top, d[i + 2] / top, space)); return mean.multiply(sum.multiplyScalar(1 / n));
}

// WebGPU backend only. Needs three-mesh-bvh 0.9.18, the version the official example pins: 0.10.1 failed with "arg.setup is not a function" and an unlit room.
// A sky picture and glowing lamps together bind 9 storage buffers, and the default limit is 8: the light loses its bounces, with an error in the console. Create the renderer with requiredLimits: { maxStorageBuffersPerShaderStage: 10 }, where the device has it.
// room: static meshes with their own materials, without the glass. direct: the lights that stay live. Instanced and skinned meshes are ignored by the bake.
export async function bakeLightMap({ THREE, renderer, scene }, room, direct, { size = 1024, samples = 256 } = {}) {
  const [{ LightMapper }, { RayTracedRadiosity, rayTracedRadiosityIrradiance }, { unwrapUVs }, { SeamStitchGenerator }, { GutterFillGenerator }] = await Promise.all(['lighting/LightMapper', 'lighting/RayTracedRadiosity', 'utils/unwrapUVs', 'utils/SeamStitchGenerator', 'utils/GutterFillGenerator'].map((f) => import(`three/addons/${f}.js`)));
  const meshes = []; room.traverse((o) => o.isMesh && meshes.push(o)); const materials = [...new Set(meshes.flatMap((m) => m.material))], keep = materials.map((m) => m.color.clone());
  const atlas = unwrapUVs(room, { resolution: size, padding: 3 }), glass = new Set();
  try {
    materials.forEach((m) => m.color.copy(meanColor(THREE, m)));
    scene.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) if (m.visible && (m.transparent || m.transmission > 0)) glass.add(m); }); glass.forEach((m) => { m.visible = false; }); // the ray tracer has no glass, only walls
    const radiosity = new RayTracedRadiosity({ rays: 8, cacheSize: 256 }); radiosity.update(renderer, scene); glass.forEach((m) => { m.visible = true; });
    const mapper = new LightMapper(renderer, atlas.resolution, rayTracedRadiosityIrradiance(radiosity)); mapper.addObjects(meshes);
    for (let i = 0; i < samples; i += 4) { mapper.update(4); await new Promise((done) => setTimeout(done)); } // 64 samples left blotches on plaster, 256 did not
    const stitch = new SeamStitchGenerator(renderer), target = (o) => new THREE.RenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false, ...o }); stitch.setGeometry(room);
    const map = new GutterFillGenerator(renderer).generate(stitch.generate(mapper.texture, target()).texture, target({ generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter })).texture;
    materials.forEach((m) => { m.lightMapNode = texture(map); m.lightsNode = lights(direct); m.needsUpdate = true; }); return map;
  } finally { glass.forEach((m) => { m.visible = true; }); materials.forEach((m, i) => m.color.copy(keep[i])); } // also when a map cannot be read: the room keeps its colors, and its glass
}

// Any backend. size: the room, plus 2 cm. A surface outside the grid's box gets no light at all and turns black.
export async function probeGrid({ THREE, renderer, scene }, center, size, counts = [9, 5, 7]) {
  const { LightProbeGrid } = await import('three/addons/lighting/LightProbeGrid.js'), grid = new LightProbeGrid(size.x + 0.02, size.y + 0.02, size.z + 0.02, ...counts);
  grid.position.copy(center); scene.add(grid); grid.updateMatrixWorld(); grid.bake(renderer, scene, { cubemapSize: 16, bounces: 3, near: 0.05, far: 20 }); return grid; // a Light: it reaches every lit material, unless material.lightsNode leaves it out
}

// Reflections of the room, from one capture at `eye`. Baked surfaces get the mirror part only: an envNode would add its diffuse light on top of the bake.
export function roomReflections({ THREE, renderer, scene }, room, { center, size, eye }) {
  const target = new THREE.CubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), camera = new THREE.CubeCamera(0.05, 30, target);
  const tone = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; camera.position.copy(eye); scene.add(camera); camera.update(renderer, scene); renderer.toneMapping = tone; target.texture.mapping = THREE.CubeReflectionMapping;
  const ray = getParallaxCorrectNormal(reflectVector, vec3(size.x, size.y, size.z), vec3(center.x, center.y, center.z)), seen = new Set();
  room.traverse((o) => { if (o.isMesh) for (const m of [o.material].flat()) seen.add(m); }); seen.forEach((m) => {
    if (m.metalness > 0.5) m.envNode = pmremTexture(target.texture, ray);
    else { m.envNode = vec3(0); if (m.roughness < 0.6) m.emissiveNode = pmremTexture(target.texture, ray, roughness).rgb.mul(normalView.dot(positionViewDirection).clamp().oneMinus().pow(5).mul(roughness.oneMinus().max(0.04).sub(0.04)).add(0.04)); }
    m.needsUpdate = true; });
  scene.environment = target.texture; return target; // loose props take diffuse and mirror light from the capture
}
```

Order: `bakeLightMap` or `probeGrid`, then hide the props, `roomReflections`, show the props. With
the grid, give each side its own list: `lightsNode = lights([...direct, grid])` on the materials of
the room, `lightsNode = lights(direct)` on those of the props. A grid is a light of the scene, so a
prop without a list adds it to the diffuse light of the capture.

The light map is one atlas of 1,024 px, baked at load. The grid version is lighter in the corners
and loses contact shadows: AO matters more there.
