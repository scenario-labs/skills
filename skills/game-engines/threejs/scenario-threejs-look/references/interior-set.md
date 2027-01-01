# Furniture set: cloth, rug, polished top, window light, lamp

A sofa, a rug, a low stone table and a lamp against a wall, lit through a window.
[`scripts/interior.js`](../scripts/interior.js) holds the materials and the lights. The forms
(cushions, pillows, blanket, rug) come from `upholstery.js` in `scenario-threejs-modeling`. All of
it runs on `WebGLRenderer`, on `WebGPURenderer` and on its WebGL 2 fallback, and nothing is loaded.

| Function                                                                     | Gives                                                                                                      |
| ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `weave(THREE, kind)`                                                         | One square of `boucle`, `wool`, `linen` or `velvet`, as relief without color                               |
| `cloth(THREE, weave, hex, options)`                                          | A material in that dye. `material.userData.dye('#8c4a2f')` changes it at once                              |
| `fuzz(THREE, mesh, weave)`                                                   | Loops on the outline, for a view at 40 cm                                                                  |
| `pileWool(THREE, hex)`                                                       | The yarn of the rug                                                                                        |
| `stone(THREE, options)`, `mirrorTop(ctx, geometry, material)`                | Veined stone; a top that mirrors what stands on it                                                         |
| `windowLight(ctx, options)`, `gobo()`                                        | Sun through panes and leaves, with its shadow                                                              |
| `globeLamp(ctx, options)`                                                    | An opal glass globe with its light                                                                         |
| `bakePlane(ctx, mesh)`                                                       | Wall or floor drawn once, for a still scene                                                                |
| `bakeStill()`, `stillLit()` of [`still_light.js`](../scripts/still_light.js) | Sun, shade and colored bounce computed once, see [a room where nothing moves](#a-room-where-nothing-moves) |
| `pottedTree(THREE)` of [`potted_tree.js`](../scripts/potted_tree.js)         | An olive tree in its pot, 1.85 m                                                                           |

## Cloth: why it turns to plastic or bleaches

| Cause                              | What it does                                                         | Rule                                                         |
| ---------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------ |
| Pale sheen on a dark dye           | Adds the same white to every face. Tops go gray first                | `veil` 0.05 for an approved color, 0.1 to match a photograph |
| Sheen in the color of the dye only | A flat colored film, like painted plastic                            | Part pale, part dye: `own` 0.6                               |
| No hollows in the color map        | The relief disappears in shade, where only the environment lights it | Hollows in `map` and in `aoMap`                              |
| Weak normal map, roughness 0.8     | A smooth body with a soft highlight                                  | Roughness 1, normal scale near 1                             |
| One texture scale                  | Good at 40 cm, a flat color at 4 m                                   | Curls of 5 mm, and groups of curls of 1 to 3 cm              |

Measured on a sofa in `#1f4e5a`, five cameras, lightest large faces:

| Setting             | Reads                          | Colorless light on top                    |
| ------------------- | ------------------------------ | ----------------------------------------- |
| Pale sheen 0.34     | `#768380`                      | 0.18: gray                                |
| Default of `boucle` | `#406a6f`, in the patch of sun | 0.035, and 0.045 at most over ten cameras |

**Check every large face, tops included, from every camera.** One spot on the front says nothing
about the seat:

```bash
node scripts/look.mjs meter page.html --at 0.3,0.62,0.45 --radius 0.09 --brand "boucle=#1f4e5a" --views all
```

`faces.lightest.pale` is the colorless light laid over the dye. Above 0.06 the cloth looks bleached,
and `findings` names the color and the worst camera. `--views` reads the cameras of
`window.__TJ_APP.cameras`. A face in the sun may be lighter than the hex, as long as `pale` stays
low. The name is a mesh or a material. The gate reads the opening view, or the one of `--view`. The
others are listed in `notJudged` with brightness apart from color: a face in shade is darker and
keeps its color, and only "the color itself is off" is a fault.

**Approved color or photograph.** The defaults keep a hex: median within 4 of `#1f4e5a`, 3.2 of
`#c8b99f` and 2.4 of `#8c4a2f` (CIEDE2000, main camera, Neutral at 1.22). In a photograph, a pile
reads about half as saturated as its swatch. To match one, pass `PHOTO`:
`cloth(THREE, w, hex, PHOTO)`. Ask which of the two is approved.

**Velvet** is the exception: its sheen is its color, so `velvet` has a dark base and a strong sheen
of the dye.

**Close and far.** The maps carry both distances without shells. `fuzz()` adds 3 draws per mesh: use
it under one meter only. At 4 m it raises contrast and makes the cloth look dirty.

## Rug

`pile()` gives closed curls, in one instanced draw. Sizes, costs and the phone version are in
`upholstery.md` of the modeling skill. For the light:

- `pileWool()` is single-sided, rough, with 0.1 of pale sheen. **A pale rug is darker in a
  photograph than it seems.** One that everyone calls cream read `#bfac99` where the sun falls. Here
  `#e6d8c6` gives `#d3c0a7` there, too light and too yellow, and `#d0c2b6` gives `#c3b09c`. Read the
  sunny part of the photograph, run `meter --brand "rug=#bfac99"`, and compare it with
  `faces.lightest.median`.
- Curls receive shadows and cast none. The backing casts shadows.
- Put the rug on layer 1, with `camera.layers.enable(1)`. The mirror of the table then skips it: 2.3
  million triangles less.
- The shimmer test counts moving grain as flicker at its default step. Use `flicker --drift 0.0002`:
  0.05% of the pixels here, and the limit is 1%.

## Polished top

An environment map cannot show the vase on the table, so the vase floats. `mirrorTop()` draws the
scene mirrored, at half size, and blurs it more the higher the mirrored object is.

| Renderer                        | Method                                            | Cost on this set                      |
| ------------------------------- | ------------------------------------------------- | ------------------------------------- |
| `WebGLRenderer`                 | `Reflector`, its picture mixed into the lit stone | 31 more draws, 0.23 million triangles |
| `WebGPURenderer`, both backends | `reflector()` of TSL                              | The same                              |
| Phone                           | No mirror: a baked contact shade and a darker top | 0                                     |

- The stone keeps its base color and its shadows. Only its environment reflection is replaced, or it
  counts twice.
- Reflection is 5% from above and rises at a grazing angle. A top that mirrors like glass from above
  is wrong.
- It is for one flat top. Screen space reflections cost a full-screen pass and lose what is out of
  the frame.
- Call `top.resize?.()` when the canvas changes size.

## Window light

A plain spot gives a disc, and a plain directional light gives noon. `windowLight()` projects the
picture of a window from 7 m away.

- **Soft edges come from distance.** The sun blurs an edge by 0.0093 times the distance to the wall.
  Bars at 4 m give 4 cm, leaves at 8 m give 7 cm.
- **The map works inside the shadow camera only.** Past its far plane, the full light comes back.
  The function passes the room to `fitShadow()` as `reach`.
- **What stands in the patch must cast.** Its shadow edge is 12 mm here, softer than a hard sun and
  sharp enough to hold the object on the floor.
- **Aim.** The patch crosses the sofa and climbs the wall behind it at a low angle. Half of the wall
  stays in shade.
- **Still scene.** `bakePlane()` draws the wall and the floor once. The baked wall differed from the
  live one by 0.001 in linear light.

## Lamp

A flat emissive color looks like a paper disc. Glass is brightest and palest where the bulb is
behind it, and more colored at the rim. `globeLamp()` does this with one term on the viewing angle.

- **The globe casts a shadow, as a closed ball.** An open lathe, or a globe with
  `castShadow = false`, leaves only the shadow of the stem on the wall. Check that the shadow is a
  full ellipse.
- **Its light starts outside the glass**: shadow `near` is 1.05 times the radius. With `near` at its
  default of 0.5 m, close objects cast nothing.
- By day the lamp is an accent, under 2% of the light on the sofa. It must be seen on the wall, not
  on the cloth.

## The set, in order

1. **Scale.** Real sizes in meters: sofa 2.4 m wide, table top at 0.37 m, rug 3.1 x 2.15 m.
2. **Lens.** 27 degrees vertical, 5.3 m away, eye at 1.3 m. A wider lens turns the sofa into a toy.
3. **Backdrop.** A wall 0.8 m behind the sofa, in a warm gray that is darker than the rug. A side
   wall outside the frame receives light too.
4. **Environment.** Six cards. The window card stands on the side of the sun, a strip on the other
   side draws the edge of the brass.
5. **Sun.** `windowLight()`, then the meter.
6. **Cloth**, checked on every large face.
7. **Mirror, rug, lamp**, in this order.
8. **Limits of the camera.** A visitor who turns around the sofa leaves through a wall. Once the
   opening view, `maxDistance` and the height limits are set: `orbitRoom(controls, set.walls)`, in
   `scripts/framing.js` of `scenario-threejs-post-cameras`. Then `tj.mjs capture page.html --ends`,
   and open the picture of each end.

Meter, gray ball of 9 cm above the seat, at `[0.3, 0.62, 0.45]`: 0.156, key to fill 1.6, environment
62%, sun 38%. In the patch on the wall, the sun leads. A higher ratio is possible, and costs detail
in the shade of a dark cloth.

```js
import { studioEnvironment } from './studio.js';
import { weave, cloth, pileWool, stone, mirrorTop, windowLight, globeLamp } from './interior.js';

// forms: what seating() of upholstery.md returns. Returns { dye, resize, walls }: dye( hex ) changes the sofa, walls are for orbitRoom()
export async function furnitureSet(ctx, forms, { dye = '#1f4e5a', phone = false } = {}) {
  const { THREE, renderer, scene, camera } = ctx, size = phone ? 512 : 1024, P = (o) => new THREE.MeshPhysicalMaterial(o), set = new THREE.Group(); scene.add(set); camera.layers.enable(1);
  Object.assign(renderer, { toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.22 }); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const add = (geometry, material, name, cast = true, parent = set) => { const o = new THREE.Mesh(geometry, material); o.name = name; o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o; };
  const wool = weave(THREE, 'wool', { size }), boucle = cloth(THREE, weave(THREE, 'boucle', { size }), dye), throwWool = cloth(THREE, wool, '#c9bca6'), wood = P({ color: '#3a261a', roughness: 0.5 }), marble = P({ map: stone(THREE, { base: '#1c1512', cloud: '#38291f', size }), roughness: 0.1, specularIntensity: phone ? 0.3 : 1 }); boucle.name = 'boucle';
  forms.fixed.forEach((p, i) => add(p.geometry, boucle, `sofa ${i}`)); forms.feet.forEach((p) => add(p.geometry, wood, 'foot'));
  add(forms.square.geometry, cloth(THREE, weave(THREE, 'velvet', { size }), '#a4592c'), 'velvet pillow'); add(forms.long.geometry, cloth(THREE, wool, '#d9cfbd'), 'wool pillow');
  add(forms.blanket, throwWool, 'blanket'); add(forms.fringe, throwWool, 'fringe');
  // table: a slab on two drums, its upper face is the mirror
  for (const p of forms.legs) add(p.geometry, marble, 'table leg');
  const oval = new THREE.Shape(Array.from({ length: 96 }, (_, i) => { const a = (i / 96) * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a), r = ((Math.abs(c) / 0.62) ** 2.5 + (Math.abs(s) / 0.37) ** 2.5) ** -0.4; return new THREE.Vector2(c * r, s * r); }));
  const slab = add(new THREE.ExtrudeGeometry(oval, { depth: 0.026, bevelThickness: 0.008, bevelSize: 0.008, bevelOffset: -0.008, bevelSegments: 4 }).rotateX(-Math.PI / 2), marble, 'table'); slab.position.set(0.02, 0.338, 1.28);
  const face = phone ? null : await mirrorTop(ctx, new THREE.ShapeGeometry(oval, 1).scale(0.985, 0.975, 1), marble.clone()); if (face) { face.rotation.x = -Math.PI / 2; face.position.set(0.02, 0.3725, 1.28); face.receiveShadow = true; set.add(face); }
  const vase = [[0, 0], [0.05, 0.004], [0.08, 0.05], [0.088, 0.09], [0.075, 0.135], [0.034, 0.17], [0.028, 0.185], [0.034, 0.2], [0.025, 0.188], [0.022, 0.17]].map((p) => new THREE.Vector2(...p));
  add(new THREE.LatheGeometry(new THREE.SplineCurve(vase).getPoints(80), 80), P({ color: '#c9b99f', roughness: 0.65 }), 'vase').position.set(-0.18, 0.3725, 1.22);
  // rug: on layer 1, so the mirror skips it
  const rug = new THREE.InstancedMesh(forms.rug.tuft, pileWool(THREE, '#d0c2b6', { light: phone }), forms.rug.count); rug.name = 'rug'; rug.instanceMatrix.array.set(forms.rug.matrices); rug.instanceColor = new THREE.InstancedBufferAttribute(forms.rug.colors, 3);
  const backing = new THREE.Mesh(forms.rug.ground, P({ color: '#a89c8b', roughness: 1 })); backing.castShadow = true; for (const o of [rug, backing]) { o.receiveShadow = true; o.position.set(...forms.rugAt); o.layers.set(1); scene.add(o); }
  // room
  const room = new THREE.Group(); scene.add(room); const plaster = P({ color: '#d2c8bb', roughness: 0.95 });
  const plane = (w, h, material, at, turn) => { const o = add(new THREE.PlaneGeometry(w, h), material, 'room', false, room); o.position.set(...at); o.rotation.set(...turn); };
  plane(8, 7, P({ color: '#a89f95', roughness: 0.55 }), [0, 0, 2.15], [-Math.PI / 2, 0, 0]); plane(8, 3.4, plaster, [0, 1.7, -1.35], [0, 0, 0]); for (const s of [-1, 1]) plane(7, 3.4, plaster, [s * 4, 1.7, 2.15], [0, -s * Math.PI / 2, 0]);
  add(new THREE.BoxGeometry(8, 0.09, 0.016).translate(0, 0.045, -1.342), P({ color: '#c9bcab', roughness: 0.7 }), 'skirting', false, room);
  scene.environment = studioEnvironment(THREE, renderer, [
    { name: 'window', w: 3.4, h: 4, at: [-4.6, 1.6, 2.2], v: 5.4, soft: 0.85, tint: 0xfffaf2 }, { name: 'front', w: 6, h: 2.6, at: [1.2, 2.2, 5.4], v: 0.9, soft: 0.9, tint: 0xfff9f1 },
    { name: 'strip', w: 0.9, h: 4.4, at: [4.7, 1.4, 1.4], v: 3.4, soft: 0.6, tint: 0xfff4e6 }, { name: 'ceiling', w: 8, h: 6, at: [0, 3.9, 0], v: 1.1, soft: 0.85, tint: 0xfff9f1 },
    { name: 'wall', w: 11, h: 5, at: [0, 0.8, -5.6], v: 0.5, soft: 0.4, tint: 0xf0e8dc }, { name: 'floor', w: 11, h: 11, at: [0, -3.7, 0], v: 0.32, soft: 0.5, tint: 0xefe4d5 },
  ], { size: phone ? 256 : 512, room: 0.1 }); scene.environmentIntensity = 1.08;
  // lamp, then the sun: both fit their shadow on the whole set
  const brass = P({ color: '#caa268', metalness: 1, roughness: 0.24 }); add(new THREE.CylinderGeometry(0.145, 0.145, 0.032, 72).translate(1.5, 0.016, -0.5), marble, 'lamp base'); add(new THREE.CylinderGeometry(0.0095, 0.0095, 1.34, 24).translate(1.5, 0.7, -0.5), brass, 'lamp stem');
  const box = new THREE.Box3().setFromObject(set).expandByObject(backing), lamp = await globeLamp(ctx, { at: [1.5, 1.49, -0.5], candela: 1.1, box: phone ? null : box });
  const sun = windowLight(ctx, { from: [-5.2, 3.5, 4.5], to: [-0.1, 0.55, -0.1], box, room: new THREE.Box3(new THREE.Vector3(-4, 0, -1.4), new THREE.Vector3(4, 3.4, 5.6)), intensity: 165, mapSize: phone ? 1536 : 3072 });
  Object.assign(sun.shadow, { normalBias: 0.004, bias: -0.0002 }); for (const l of phone ? [sun] : [sun, lamp.light]) { l.shadow.autoUpdate = false; l.shadow.needsUpdate = true; } // nothing moves: one shadow map, once
  camera.fov = 27; camera.position.set(-0.5, 1.3, 5.35); camera.lookAt(0.08, 0.52, 0.1); camera.updateProjectionMatrix();
  return { dye: boucle.userData.dye, resize: () => face?.resize?.(), walls: room.children };
}
```

On `WebGPURenderer`, add contact shade in the ambient light:
`finish(renderer, scene, camera, { radius: 0.05, strength: 1.2 })`. On `WebGLRenderer`, `shade()`
already darkens the cushions, and `contactShade()` in [materials.md](materials.md) does the floor.

| The block above                                     | Draws | Triangles    |
| --------------------------------------------------- | ----- | ------------ |
| `WebGLRenderer`, or `WebGPURenderer` without finish | 54    | 2.6 million  |
| `WebGPURenderer` with `finish()`                    | 90    | 5.1 million  |
| `phone: true` on `WebGLRenderer`, no mirror         | 31    | 0.64 million |

Shadow maps are drawn once and are not counted.

## A room where nothing moves

Live, the studio shines through the furniture and no light comes back from the floor. `bakeStill()`
computes both once, per vertex and per instance, and the shader reads one value. The bounce of the
cloth is stored without its color, so a new dye also changes the rug and the wall beside it. With a
bounce baked in color, a blue sofa keeps the orange glow of the first one.

```js
// a DirectionalLight, not the spot of windowLight(): the window wall with real openings cuts the patch of sun
const sun = new THREE.DirectionalLight('#ffedd2', 5); sun.position.set(-4.6, 3.1, 2.6); sun.target.position.set(0.1, 0.35, 0.1); scene.add(sun, sun.target);
// once, in Node or in a build page: meshes in place
const { bytes, coarse } = await bakeStill(THREE, MeshBVH, { meshes, walls: [floor, backWall, windowWall], blockers: meshes.filter((m) => m !== rug), cards, room: 0.1, environmentIntensity: 1.08, sun, sunSize: 0.012, dyed: sofaParts });
// in the page: the same meshes in the same order
if (!applyStill(THREE, meshes, bytes)) throw new Error('the scene changed: bake again');
for (const m of materials) stillLit(THREE, m, { dye: boucle, sun: m !== plaster && m !== concrete }); // those two keep the shadow map, for a crisp edge
for (const o of meshes) { o.receiveShadow = [floor, backWall].includes(o); }
sun.castShadow = true; fitShadow(THREE, sun, box, { softness: 0.02, mapSize: 3072 }); sun.shadow.autoUpdate = false; sun.shadow.needsUpdate = true;
```

- **Vertices hold the light.** One every 5 cm on walls and floors, rings along a table leg. `coarse`
  lists the meshes that have too few.
- **No other occlusion.** Leave out `shade()`, `contactShade()` and AO, or the hollows darken twice.
- Here: 188,000 points, 57,000 of them rug curls, 130 seconds in Node on one core, 0.9 MB before
  compression. The page draws one shadow map, on its first frame.
- It is for `WebGLRenderer`. On `WebGPURenderer`, use the light map of [recipes.md](recipes.md).

## Indoor tree

At 5 m a tree is a cloud of fine muted leaves with light through it. `pottedTree()` gives 6,800
leaves of 4.6 cm in four grayed olive tones, on wood that thins from 1 cm to 1 mm: 117,000
triangles, 4 draws, 0.1 second. Put it beside the window, so that its shadow reaches the wall.
Change `colors` and `leaf` for another species, `crown` and `height` for the room.

## What gives it away

| Seen                                                       | Fix                                                                               |
| ---------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Tops of the sofa grayer than its front                     | `veil` down, then check `faces`                                                   |
| Vase or books float on the table                           | `mirrorTop()`, and `receiveShadow` on the face                                    |
| Rug white where the sun falls                              | Darker wool before a weaker sun                                                   |
| Behind a wall, or a blank picture, at one end of the orbit | `orbitRoom()`, then `capture --ends`                                              |
| Light everywhere, no patch on the wall                     | Environment under 65% of the light on the seat                                    |
| Furniture without shadow on the first take                 | `renderer.shadowMap.enabled`, `castShadow` on each part, `box` that holds the set |
| Two soft shadows in different directions                   | One sun. The lamp stays under 2% on the furniture                                 |
