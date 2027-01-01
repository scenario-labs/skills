# Worn metal, curved glass and contact on a page color

Three materials that fail on the first take, with the cause and the code. Tested on r188 with a
bench machine 60 cm wide: plates of blued steel, brass bands, hundreds of rivets, copper parts and a
glass dome of 25 cm, on the page color `#cbc6c1`. The same code gave the same picture on
`WebGLRenderer`, on `WebGPURenderer` and on its WebGL 2 fallback. The blocks form one module when
joined in order.

Contents: [light for a page](#light-for-a-page), [worn metal](#worn-metal),
[curved glass](#curved-glass), [contact](#contact-on-a-page-color), [checks](#checks).

## Light for a page

An object on a pale page mirrors that page. In a dark studio, every upright metal face looks just
under the horizon, finds nothing, and turns black. So the page is a card too, large, 0.8 m below the
capture point.

Upright **round** metal has the opposite fault. It mirrors the same thin band from every side, so
with the page alone it is one flat gray. Add `roundCards()`, with the height of the camera in
degrees: a drum then goes from near black to near white across its width. Arms and pipes that lie
down keep the look of the first studio.

```js
import { studioEnvironment, fitShadow } from 'studio';

const COOL = 0xf1f5ff, WARM = 0xfff4e8;
export const PAGE_CARDS = [
  { name: 'overhead bank', w: 5.4, h: 2.8, at: [-0.4, 3.9, -0.3], v: 5.2, soft: 0.85, tint: COOL },
  { name: 'left bank', w: 2.4, h: 4.2, at: [-4.6, 1.9, 2], v: 6.4, soft: 0.85, tint: COOL },
  { name: 'right strip', w: 0.9, h: 4.8, at: [4.6, 1.9, 0.9], v: 9, soft: 0.65, tint: 0xfff6ea },
  { name: 'front fill', w: 6.5, h: 2.4, at: [1, 2.2, 5.8], v: 1.6, soft: 0.9 },
  { name: 'back edge', w: 6, h: 0.8, at: [0, 2.5, -5], v: 7, soft: 0.5 },
  { name: 'page', w: 11.8, h: 11.8, at: [0, -0.8, 0], v: 0.5, soft: 0.2, tint: WARM }, // what upright plates mirror
];

// Upright round metal mirrors one thin band of the studio, as far under the horizon as the camera stands above it: there is only page there, one flat tone.
// So dark flags and a few bright lines stand in that band, nearer than the page. elevation: degrees of the camera over the horizon, seen from the subject
export function roundCards(elevation = 12) {
  const D = Math.PI / 180, r = 1.5, y = -r * Math.tan(elevation * D), card = (name, az, wide, h, up, more) => ({ name, w: wide * D * r, h, at: [r * Math.sin(az * D), y + up, r * Math.cos(az * D)], look: [0, y + up, 0], ...more });
  return [...[[-88, 16], [-58, 24], [-34, 9], [-9, 17], [19, 11], [50, 26], [84, 18], [118, 20], [152, 14], [184, 22], [214, 12], [246, 20]].map(([az, wide]) => card('flag', az, wide, 0.65, 0, { v: 0.085, tint: 0xe6ebf0 })),
    ...[[-23, 5, 7], [32, 4, 8], [-128, 5, 6], [168, 4, 6]].map(([az, wide, v]) => card('line', az, wide, 1.6, 0.45, { v, soft: 0.5, tint: az < 0 ? COOL : 0xfff6ea }))];
}

// Sets the curve, the studio and the key. The renderer needs { alpha: true } and shadowMap.enabled. The page color is CSS, or the page option of finish()
// cards: [...PAGE_CARDS, ...roundCards(12)] when the subject has upright round metal: a boiler, a pan, a pipe, a column
export function pageStudio({ THREE, renderer, scene, subject }, hex, cards = PAGE_CARDS) {
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.22;
  scene.background = null; renderer.setClearColor(0x000000, 0); document.body.style.background = hex;
  scene.environment = studioEnvironment(THREE, renderer, cards, { size: 512, room: 0.12 }); scene.environmentIntensity = 0.8;
  const box = new THREE.Box3().setFromObject(subject), center = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3()).length();
  const key = new THREE.DirectionalLight(0xfff6ec, 2); key.name = 'key'; key.target.position.copy(center);
  key.position.set(-0.41, 0.74, 0.47).multiplyScalar(size * 2).add(center); scene.add(key, key.target); key.updateMatrixWorld(); key.target.updateMatrixWorld();
  fitShadow(THREE, key, box, { softness: size * 0.008 }); return key;
}
```

## Worn metal

**Dark blued steel is almost gray.** In a photograph of worn, blued plates the average saturation
was 2 to 8%, the shadows slightly warm, and only the highlight cool, at 12%. It looks blue because
brass stands beside it.

**The Neutral curve adds the blue by itself.** It takes up to 0.04 from every channel, and more in
proportion when the color is dark. The gray-blue `#565b63` has a saturation of 13%. At exposure 1.22
it leaves the curve at 19%, at 31% under half the light, and at 52% under a quarter. Noise that
changes the hue or the brightness then becomes blue marble: a cloud of 12% in the color shows as 16%
in light and 25% under a quarter of it.

- **Base:** red at 0.85 of blue, in linear light. Cool cards tint the highlight, the warm page
  cancels the blue in the shade.
- **Broad patches:** none in the base color. The part has one color, and its variation at the scale
  of the part lives in roughness, 10% from end to end. In the color, 12% already reads as slate at
  the size of the main view.
- **Judge at two sizes.** Crop the plate as the main view shows it, then close. A cloud that looks
  rich in the close view is a stain in the picture people see.
- **Wear:** grain of 0.7 and 2 mm, mostly in roughness, specks under 1 mm, a few scratches up to 14
  mm, grouped where a hand or a tool rubs. Wear shows the bare metal, so it is gray. It is never a
  lighter blue.
- **Highlight:** roughness 0.36, so it stays wide and satin.

```js
// film: color of the surface. bare: what shows where it is worn. tile: meters covered by one repeat. unit: meters covered by one UV unit (1 when UVs are in meters)
export function wornMetal(THREE, { film, bare, rough = 0.34, grain = 0.25, patches = 0.1, marks = 1, tile = 0.12, unit = 1, size = 512, seed = 1 }) {
  const n = size, px = tile / n, wrap = (v) => ((v % n) + n) % n | 0;
  const random = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  // value noise that repeats with the tile. cell in meters
  const noise = (cell) => {
    const f = Math.max(2, Math.round(tile / cell)), L = Float32Array.from({ length: f * f }, random), s = (t) => t * t * (3 - 2 * t), at = (a, b) => L[(b % f) * f + (a % f)];
    return (x, y) => { const X = (x / n) * f, Y = (y / n) * f, i = X | 0, j = Y | 0, u = s(X - i), v = s(Y - j); return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v; };
  };
  const fine = noise(0.0007), mid = noise(0.0022), broad = noise(0.024), rubbed = noise(0.016), mark = new Float32Array(n * n);
  for (let k = 0; k < 2200 * marks * (tile / 0.12) ** 2; k++) { // one speck in five is a scratch
    let x = random() * n, y = random() * n; if (random() > (rubbed(x, y) - 0.35) * 2.4) continue;
    const length = (random() < 0.2 ? 0.001 + random() ** 3 * 0.013 : 0.0004) / px, bend = (random() - 0.5) * 0.02, v = 0.25 + 0.75 * random() ** 2; let a = random() * 6.283;
    for (let t = 0; t < length; t++) { x += Math.cos(a); y += Math.sin(a); a += bend; const i = wrap(y) * n + wrap(x); mark[i] = Math.max(mark[i], v * Math.min(1, 4 * (1 - t / length))); }
  }
  const F = new THREE.Color(film).toArray(), B = new THREE.Color(bare).toArray(), top = F.map((v, c) => Math.max(v, B[c])), color = new Uint8Array(n * n * 4).fill(255), data = new Uint8Array(n * n * 4).fill(255);
  for (let y = 0, i = 0; y < n; y++) for (let x = 0; x < n; x++, i++) {
    const g = fine(x, y) * 0.65 + mid(x, y) * 0.35 - 0.5, k = 1 + 0.4 * grain * g, m = mark[i]; // color: fine grain only. The broad patches are in the roughness, below
    for (let c = 0; c < 3; c++) color[i * 4 + c] = 255 * Math.min(1, (F[c] * k * (1 - m) + B[c] * m) / top[c]);
    data[i * 4 + 1] = 255 * Math.min(1, Math.max(0.06, rough * (1 + grain * 0.8 * g + patches * (broad(y, x) - 0.5)) + 0.06 * m)); // roughness is the green channel
  }
  const texture = (d) => { const t = new THREE.DataTexture(d, n, n); t.userData.linear = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.setScalar(unit / tile); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; };
  return new THREE.MeshPhysicalMaterial({ color: new THREE.Color().fromArray(top), map: texture(color), roughnessMap: texture(data), roughness: 1, metalness: 1 }); // the map holds linear values, so its color space stays NoColorSpace. userData.linear says so to tj audit
}

export const WORN = {
  bluedSteel: { film: '#73767c', bare: '#b4b3b1', rough: 0.36, grain: 0.25 },
  agedBrass: { film: '#e5c99e', bare: '#9a7d50', rough: 0.17, grain: 0.12, marks: 0.4, seed: 2 },
  copper: { film: '#cf9a80', bare: '#87563f', rough: 0.28, grain: 0.1, marks: 0.3, seed: 3 },
};
```

`const steel = wornMetal(THREE, WORN.bluedSteel)`. Shift the UVs of each part by a random amount, or
the same scratch returns on every plate. The values hold with `pageStudio()` and Neutral 1.22: with
another studio, compare crops again and move `film` in brightness only.

A color read from a photo is the color after the curve. Before you use it as a base, add back what
Neutral takes: with `m` the smallest linear channel, add 0.04 to each channel when `m` is above
0.04, else `sqrt(m / 6.25) - m`. Then divide by the exposure. At 1.22 the steel `#515258` becomes
`#595a5e`, the brass `#9f8664` becomes `#998368`. Then divide by the light that reaches the part.

Occlusion stored per vertex can blacken a plate too. A panel whose only vertices hide under its
frame receives the value of the frame. Subdivide it to 12 mm before the bake.

## Curved glass

`reflectionGlass()` of `studio.js` fits flat glass over a dark or medium picture. A dome on a pale
page breaks it in three ways:

- **Grazing angles.** Toward its silhouette, glass mirrors almost everything. A studio shows cards
  there, a real page shows itself.
- **Encoded colors.** `WebGLRenderer` blends after the tone curve and sRGB. A reflection of 0.1 over
  a page of 0.6 should brighten it by 6 points of 100, and brightens it by about 30.
- **Alpha.** Additive blending writes the alpha of the glass. On a transparent canvas it is 1, so
  the page behind disappears and the dome turns black.

This glass removes what it reflects from what stands behind it, keeps the lamps in the face of the
dome, and hands its edge to the page. One thin darker line stays on the silhouette.

```js
const glassBase = (THREE) => ({ color: 0x000000, roughness: 0.03, ior: 1.5, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });

// WebGLRenderer. page: the hex behind the dome. lamp: brightest card it may show, in card values. rim: how much the wall darkens near the edge. line: depth of the silhouette line
export function domeGlass(THREE, page, { lamp = 6, rim = 0.16, line = 0.35 } = {}) {
  const material = new THREE.MeshPhysicalMaterial(glassBase(THREE));
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uPage = { value: new THREE.Color(page) }; shader.uniforms.uGlass = { value: new THREE.Vector3(lamp, rim, line) };
    const swap = (from, to) => { if (!shader.fragmentShader.includes(from)) throw new Error(`domeGlass: ${from} is missing in r${THREE.REVISION}`); shader.fragmentShader = shader.fragmentShader.replace(from, () => to); };
    swap('#include <common>', '#include <common>\nuniform vec3 uPage; uniform vec3 uGlass;'); swap('#include <tonemapping_fragment>', ''); swap('#include <colorspace_fragment>', '');
    swap('#include <opaque_fragment>', /* glsl */`
      float nv = abs(dot(normal, normalize(vViewPosition))), F = .04 + .96 * pow(1. - nv, 5.), edge = smoothstep(.05, .16, F);
      float a = min(1., F + uGlass.y * pow(1. - nv, 6.));
      vec3 c = clamp(outgoingLight, F * edge * .96 * uPage, F * mix(vec3(uGlass.x), 1.15 * uPage, edge)) * (1. - uGlass.z * smoothstep(.4, .85, F));
      #ifdef TONE_MAPPING
        c = toneMapping(c);
      #endif
      // the canvas blends encoded colors: solve the blend for two backgrounds, the page and a very different one
      #define SHOWN(x) linearToOutputTexel(vec4(x, 1.)).rgb
      vec3 other = vec3(uPage.g > .2 ? .02 : .8), pageShown = SHOWN(uPage), onPage = SHOWN(c + (1. - a) * uPage), onOther = SHOWN(c + (1. - a) * other);
      float keep = clamp(dot(onPage - onOther, vec3(1.)) / dot(pageShown - SHOWN(other), vec3(1.)), 0., 1.);
      gl_FragColor = vec4(onPage - keep * pageShown, 1. - keep);`);
  };
  return material;
}

// WebGPURenderer: it blends in linear light, so the same glass needs no solving
export async function domeGlassNodes(THREE, page, { lamp = 6, rim = 0.16, line = 0.35 } = {}) {
  const { Fn, output, normalView, positionViewDirection, vec3, vec4, mix, smoothstep, color } = await import('three/tsl');
  const material = new THREE.MeshPhysicalNodeMaterial(glassBase(THREE));
  material.outputNode = Fn(() => {
    const graze = normalView.dot(positionViewDirection).abs().oneMinus().toVar(), F = graze.pow(5).mul(0.96).add(0.04).toVar(), edge = smoothstep(0.05, 0.16, F).toVar();
    const c = output.rgb.clamp(color(page).mul(F).mul(edge).mul(0.96), mix(vec3(lamp), color(page).mul(1.15), edge).mul(F)).mul(smoothstep(0.4, 0.85, F).mul(line).oneMinus());
    return vec4(c, F.add(graze.pow(6).mul(rim)).min(1));
  })();
  return material;
}
```

To add something to this shader (a window in a lens, dirt), wrap `onBeforeCompile` and give the
material its own `customProgramCacheKey = () => 'dome-window'`. The default key is the text of the
function: a wrapper with the same text gets the first program, with no message.

Model the dome as one sheet, 160 segments around, with `renderOrder` above the mechanism. Set
`castShadow = false` on it, or it casts a shadow like a solid. For a dark page the same functions
work: pass its color.

**Check for a veil.** Read five points of the dome where nothing stands behind it, away from the
lamp reflections, and one point of the page. The glass is never lighter than the page. Here it read
189 to 192 for a page at 198, on both renderers. A lighter dome, or a second edge inside the first,
is a milky veil: lower `lamp`, then look for a second sheet of glass.

## Contact on a page color

`ShadowMaterial` draws the shadow of the key and nothing else. The light of the room casts no shade,
so the object looks as if it rests on nothing. This function draws the shadow of 256 directions into
one texture, once, and lays it on the floor. It costs one textured plane per frame afterward. It
works the same for a body on legs or arms: soft, darkest under each contact, light between them. The
shade is black at low opacity, so it keeps the hue of the page. Do not tint it brown and do not
strengthen it: both read as a stain.

```js
// Bake once, with the subject in place. ground: height of the floor. strength: 0.55 when the canvas lies on a CSS color, 0.85 with finish(..., { page })
// low: lowest ray in degrees. It sets how far the shade reaches: height / tan(low), then it ends by itself
export function contactShade({ THREE, renderer, scene }, subject, { ground = 0, strength = 0.55, low = 25, rays = 256, size = 1024 } = {}) {
  subject.updateWorldMatrix(true, true);
  const box = new THREE.Box3().setFromObject(subject), c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3()), R = s.length() / 2, e = R * 5e-4;
  const sin = Math.sin(low * Math.PI / 180), reach = (box.max.y - ground) / Math.tan(low * Math.PI / 180), w = s.x + 2 * reach, d = s.z + 2 * reach, gl = renderer.isWebGLRenderer;
  const target = new THREE[gl ? 'WebGLRenderTarget' : 'RenderTarget'](size, size, { type: THREE.HalfFloatType }), sheet = new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2);
  const bake = new THREE.Scene(), light = new THREE.DirectionalLight(), v = gl ? -d / 2 : d / 2; // the two renderers store a target upside down from each other
  const floor = new THREE.Mesh(sheet, new THREE.ShadowMaterial({ color: 0xffffff, opacity: 1 / rays, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
  const eye = new THREE.OrthographicCamera(-w / 2, w / 2, v, -v, 0.5 * R, R - e / 2); // from under the floor, and it stops before the subject
  floor.position.set(c.x, ground - e, c.z); floor.receiveShadow = true; eye.position.set(c.x, ground - R, c.z); eye.up.set(0, 0, 1); eye.lookAt(c.x, ground, c.z);
  light.target.position.copy(c); light.castShadow = true; light.shadow.mapSize.setScalar(512); light.shadow.radius = 3;
  Object.assign(light.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 0.01 * R, far: 2 * R + 2 * R / sin }); light.shadow.camera.updateProjectionMatrix();
  bake.add(floor, light, light.target); bake.children.push(subject); bake.overrideMaterial = floor.material; // the subject is borrowed: it keeps its parent and its place
  const was = { target: renderer.getRenderTarget(), color: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(), auto: renderer.autoClearColor, on: renderer.shadowMap.enabled, each: renderer.shadowMap.autoUpdate };
  renderer.shadowMap.enabled = true; renderer.shadowMap.autoUpdate = true; // a page that freezes its shadows still needs one map per ray here
  renderer.setClearColor(0x000000, 0); renderer.setRenderTarget(target);
  for (let i = 0; i < rays; i++) {
    const y = Math.sqrt(sin * sin + (1 - sin * sin) * (i + 0.5) / rays), q = Math.sqrt(1 - y * y), a = i * 2.399963;
    light.position.set(Math.cos(a) * q, y, Math.sin(a) * q).multiplyScalar(2 * R).add(c);
    renderer.render(bake, eye.clone()); renderer.autoClearColor = false; // a new camera per ray: WebGPURenderer draws a shadow map once per camera and frame
  }
  renderer.setRenderTarget(was.target); renderer.setClearColor(was.color, was.alpha); renderer.autoClearColor = was.auto; renderer.shadowMap.enabled = was.on; renderer.shadowMap.autoUpdate = was.each; light.dispose(); floor.material.dispose();
  const shade = new THREE.Mesh(sheet, new THREE.MeshBasicMaterial({ color: 0x000000, alphaMap: target.texture, opacity: strength, transparent: true, depthWrite: false, toneMapped: false }));
  shade.position.set(c.x, ground, c.z); shade.renderOrder = -2; shade.name = 'contact shade'; scene.add(shade); return shade;
}

// The three together. On WebGPURenderer, end with draw = finish(renderer, scene, camera, { radius, page: hex })
export function onPaper(ctx, hex, { ground = 0, linear = false, cards } = {}) {
  const { THREE, scene, subject } = ctx, key = pageStudio(ctx, hex, cards), shade = contactShade(ctx, subject, { ground, strength: linear ? 0.85 : 0.55 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: linear ? 0.36 : 0.2 }));
  floor.scale.setScalar(new THREE.Box3().setFromObject(subject).getSize(new THREE.Vector3()).length() * 6); floor.position.y = ground; floor.receiveShadow = true; floor.renderOrder = -1; floor.name = 'key shadow'; scene.add(floor);
  return { key, shade, floor };
}
```

Pass `linear: true` with `finish(..., { page })`, and leave it out when the canvas lies on a CSS
color. An object that moves needs its own shade: bake each still position, or fade the shade with
the height.

**A gray shape with a straight edge on the floor** has one of two causes:

- **Something casts that is not the subject.** A backdrop, a wall or a hidden helper between the key
  and the floor. A backdrop with `colorWrite = false` still drew a gray bar across the page. Set
  `castShadow = false` on everything outside the subject.
- **The shadow lands past the far plane.** With a low key, the shadow of the top falls far beyond
  the subject, and the far plane cuts it along a line. `fitShadow()` reaches that landing point. A
  hand-written `far` must too.

## Checks

Compare crops of the same areas, reference beside capture, as hue, saturation, brightness and
spread. These are the areas of the photograph and of the test page:

| Area                                                  | Reference H, S, V            | Test page H, S, V            | Fails when                                          |
| ----------------------------------------------------- | ---------------------------- | ---------------------------- | --------------------------------------------------- |
| Blued plate, highlight to shade, no brass in the area | 238, 8%, 35%                 | 227, 7%, 39%                 | S above 12%, or a patch larger than 2 cm is visible |
| Brass band                                            | 35, 37%, 64%                 | 35, 39%, 55%                 | S above 50%                                         |
| Glass, last tenth before the edge                     | 30, 7%, 80% on a page of 79% | 30, 5%, 77% on a page of 80% | More than 6 points away from the page               |
| Page                                                  | one hex                      | the same hex                 | Any difference                                      |

Then look at the foot at 200%: the floor is darkest where the object touches, and the shade fades
with no visible end. Raise the contrast eight times on the floor alone: rays that show there are too
few directions.
