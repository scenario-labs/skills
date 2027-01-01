# A place made of Gaussian splats

A splat scene is a photograph with depth. It holds light, but no surface: nothing in it can be
relit, and nothing stops a body. This page turns one into a place where a person stands, walks, and
meets real objects that share its light. `assets/world/splat.js` holds the code,
`assets/world/splat_check.js` the gates.

Three blocks, each complete: [one place](#the-page),
[two captures in one scene](#two-captures-in-one-scene), [the gates](#gates). Copy `assets/world/`
beside your page, map `three`, `three/webgpu`, `three/tsl` and `three/addons/` in the import map,
and change the file names and the numbers marked `yours`.

**Four switches, for any page with splats and real shadows.** The first two are off by default. A
page made for lit meshes often sets the last two the other way. The blocks set all four:

| Switch                                                                               | Without it                                                                                                       |
| ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| `renderer.shadowMap.enabled = true` before the first frame                           | No shadow node is built, and the scan cannot be drawn. The console names the switch when you use `splatObject()` |
| `light.castShadow = true` on the lamp, `castShadow` and `receiveShadow` on each mesh | No shadow, no message                                                                                            |
| `renderer.toneMapping = T.NoToneMapping`                                             | The finished picture gets a second tone curve and turns gray                                                     |
| `new T.WebGPURenderer({ antialias: false })`                                         | Large splats cost several times more                                                                             |

## Which renderer

| Need                                                                                                        | Choice                          |
| ----------------------------------------------------------------------------------------------------------- | ------------------------------- |
| Real objects with shadows on the scan, `WebGPURenderer`, one scan or a few joined into one                  | Core `GaussianSplat`, this page |
| `WebGLRenderer`, or streaming tens of millions of splats, or overlapping scans that move against each other | Spark, an add-on library        |

Core loads PLY, SPLAT, KSPLAT, SPZ and glTF with splats (`three/addons/loaders/`), all into the
geometry used here. SPZ is about ten times smaller than PLY: 200 to 250 MB instead of 2.3 GB for 10
million. Ship SPZ.

## The page

Save it as `place.js`: the gates import it.

```js
import * as T from 'three/webgpu';
import { GaussianSplatPLYLoader } from 'three/addons/loaders/GaussianSplatPLYLoader.js';
import { prepare, splatObject, scanShade, settle, solid, SplatFloor } from './world/splat.js';
import { Walker } from './world/walk.js';

const renderer = new T.WebGPURenderer({ antialias: false });   // MSAA multiplies the cost of large splats
renderer.shadowMap.enabled = true;                             // off by default
renderer.toneMapping = T.NoToneMapping;                        // the scan is already a finished picture
renderer.setSize(innerWidth, innerHeight); document.body.append(renderer.domElement);
await renderer.init();
const scene = new T.Scene(), camera = new T.PerspectiveCamera(62, innerWidth / innerHeight, 0.05, 400);
addEventListener('resize', () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); });
scene.background = new T.Color(0xe9dccb);                      // the color of its sky near the horizon

const { geometry } = prepare(await new GaussianSplatPLYLoader().loadAsync('world.ply'), { up: -1, eye: 1.65, budget: 1.5e6 });   // yours
const elevation = 12 * Math.PI / 180, azimuth = 305 * Math.PI / 180;   // yours, read from the panorama. 0 looks to -z, 90 to +x, as in Sky
const sun = new T.DirectionalLight(0xffb26a, 0);
sun.position.set(Math.sin(azimuth) * Math.cos(elevation), Math.sin(elevation), -Math.cos(azimuth) * Math.cos(elevation)).multiplyScalar(20);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = 0.02;
Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 5, bottom: -5, near: 1, far: 40 });
scene.add(sun);

const floor = new SplatFloor(geometry).shrink(0.25);           // floor, walls and light, read from the splats
sun.intensity = floor.sunIntensity(elevation);
floor.limit(2.5);                                              // as far as the picture still holds up

const box = new T.Mesh(new T.BoxGeometry(0.5, 0.5, 0.5), new T.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.8 }));
box.position.set(-0.6, 0, 2.5); settle(box, floor);           // no scanned ground is flat: the box is laid along it, then lowered until it touches
box.castShadow = box.receiveShadow = true;
scene.add(box, new T.HemisphereLight(0xbfc8e0, 0x8a7358, 1.6));
scene.add(scanShade(geometry, sun, { floor }));                // the walls of the scan shade the box
const splat = splatObject(geometry, { sun, lit: floor.lit(), casters: [box] });   // the box shades the scan
scene.add(splat);

const walker = new Walker(floor, { slope: 40, radius: 0.25, depth: Infinity, inside: (x, z) => floor.isOpen(x, z), solids: [solid(box)] }), key = {};
addEventListener('keydown', (e) => (key[e.code] = 1)); addEventListener('keyup', (e) => (key[e.code] = 0));
let then = performance.now();
renderer.setAnimationLoop((t) => {
  walker.yaw += ((key.KeyA ?? 0) - (key.KeyD ?? 0)) * 0.02;
  walker.move(Math.min(0.1, (t - then) / 1000), (key.KeyW ?? 0) - (key.KeyS ?? 0), 0).pose(camera); then = t;
  renderer.render(scene, camera);
});
export { renderer, scene, camera, geometry, sun, floor, splat, walker, box };
```

## After loading

1. **Up.** Most generated files have y pointing down: `up: -1`.
2. **Scale.** The unit is arbitrary. `prepare()` takes the median solid splat under the camera as
   the floor and sets it 1.65 m below the eye. The test file needed a factor of 0.607. Check a door
   or a chair afterwards.
3. **Color.** Core treats splat colors as if they were linear light. `splatObject()` decodes them
   with `sRGBTransferEOTF`. Without that, the picture is pale. The official example changes the
   working space of the page instead, which crushes every lit mesh.
4. **Colors that change with the view.** A photographed scan stores its reflections in three more
   bands. `prepare()` keeps them, rotated to match `up`. It also keeps the `antialiased` flag of the
   file. They cost 52 bytes per splat. `bands: 0` drops them: fine for a generated world, which has
   none, and for a phone.
5. **Stray splats.** One file had some 82 km away. Crop with `radius`.
6. **The panorama** that comes with a generated world must not be the background. Walk two meters,
   and nearby things appear twice: once in splats, once on the sky. Keep the far splats, and put a
   plain color behind. The panorama still serves as `scene.environment`.

## Two silent faults of r188

**From inside a scan, near splats are drawn first, on WebGPU only.** The picture looks shattered.
The GPU sort counts splats per depth step, and its running sum gives the last step the wrong start.
That step holds the nearest splats and all those behind the camera: 414,730 of 1,000,000 in the
test. A quarter of the drawing order consisted of repeats. From outside, that step is empty and
nothing looks wrong, which is why the fault goes unnoticed.

`sortFromInside(object)`, called by `splatObject()`, leaves the last step empty and spaces the
others by the logarithm of depth. Against the fallback, which sorts in JavaScript, similarity rose
from 13.0 and 14.7 dB to 34.1 and 31.0.

**The depth steps are linear over the whole scan.** With one stray splat kilometers away, everything
near shares a few steps, on both backends. The logarithm fixes that too.

Core sorts again when the view turns by 1.8 degrees, not when the camera moves. That works for what
was ahead. What stood behind the visitor was never sorted: walk straight backward, and it enters the
picture shattered. Tested on both backends: no visible fault at 4 m, a broken wall at 8 m, with 45%
of the splats in view out of order. `sortFromInside()` now sorts again after 5 m without a turn, and
then none is out of order. In your own code, `object._lastSortDirection.set(0, 0, 0)` forces a sort
on the next frame. It is a private field of r188. On the fallback, a sort takes 21 ms in JavaScript
for 3 million splats and 7 ms for 1 million: a visible hitch while turning. Lower the budget there.

## Fewer splats

`budget` drops splats at random and enlarges the rest so that surfaces stay closed. Similarity to
the full 2.97 million, in decibels, from three places:

| Kept      | At random, enlarged | By size on screen |
| --------- | ------------------- | ----------------- |
| 1,500,000 | 25.7, 24.8, 24.3    | 23.1, 21.0, 22.3  |
| 750,000   | 21.7, 21.1, 20.9    | 16.0, 16.8, 17.5  |

Keeping the "important" ones opens holes: walls become see-through as soon as the visitor moves. At
750,000, fine lines are gone but shapes hold up.

## Real objects in a baked light

What cannot be done: move the sun, light the scan with a lamp, or cast its shadows elsewhere. What
can:

- **Shadows of real objects on the scan.** Every fragment of a splat carries the depth of the
  splat's center. That gives a world position, which is all a shadow map asks for.
  `splatObject(geometry, { sun, casters })` darkens the color with it.
- **Only where they can fall.** Splats overlap dozens of times on each pixel, so a shadow read in
  every fragment took 5.5 ms of a 6.6 ms frame. With `casters`, it is read only for splats that line
  up with a real object: 1 ms for the same picture. Call `object.update()` when a caster moves.
- **One shadow map for both.** Splats and lit meshes each make a shadow node for the same lamp, and
  each node draws its own map. `splatObject()` puts a single node in `light.shadow.shadowNode`, and
  both read it: 8 draws a frame instead of 12 in the test. `needsUpdate` then serves both.
- **Not twice.** Ground already in shade must not go darker. `floor.lit()` is a map of where the
  baked light shows sun, and the shadow acts only there.
- **Props in the shade of the scan.** The lamp does not know that a scanned wall stands in its way.
  `scanShade()` makes that wall cast a shadow: see below. For the sky light in a dark corner, dim
  the material by `floor.lightAt(x, z)`.
- **Standing on the ground.** Scanned ground is never flat. `settle(object, floor)` lays the object
  along the ground under its four corners, then lowers it until every foot touches. At 40 places in
  the courtyard, 95 to 100% of boxes and planks then pass the contact gate. When they were set at
  the height of the floor under their center, only 0 to 3% did: the first box tried had a corner 15
  cm in the air. `tilt: false` keeps a lamp or a table upright: choose level ground for those.
- **Contact shade.** In shade there is no sun shadow, so things seem to float. Add a light of
  intensity 0 straight above: it still draws its shadow map. Use 192 texels and `radius` 4, and pass
  it as `contact`. Draw the map once, then freeze it with `autoUpdate = false`.
- **Strength of the lamp.** Compare the bright floor with the shaded floor of the scan.
  `floor.sunIntensity(elevation)` computes the lamp's intensity from that ratio. Here the ratio was
  2.2, which gave an intensity of 22. Set by eye, the lamp was four times too weak.
- **Direction.** Find the sun in the panorama, with column and row from 0 to 1. Azimuth is (column -
  0.5) x 360 when the scan starts facing the middle of its panorama. Elevation is 90 - row x 180. In
  the test: column 0.35, so azimuth 306, and elevation 12 degrees.
- **Reflections.** `scene.environment` from the panorama, with
  `scene.environmentRotation.y = Math.PI / 2` when the scan starts facing its middle. Check with a
  glossy ball: it shows the wall that stands behind you.
- A mesh can pass behind splats, because a splat tests depth. The scan does not write depth, so
  effects that read it, such as ambient occlusion, ignore the scan.

## The scan shades real objects

`scanShade(geometry, sun, { floor })` puts small octahedra on one solid splat in 12 and gives them a
shadow map of their own. They sit on layer 2, which no camera of the page sees. The map is drawn
once, then frozen. Add what it returns to the scene, before the first frame. After the lamp moves,
call `redraw()` on it.

- **Why a second map.** On the map of the lamp itself (`sun.shadow.camera.layers.enable(2)`), the
  solids also darken the splats, which already hold that shade: walls turned darker over 5% of the
  picture. With a separate map: none.
- **Cost.** One instanced draw, in the first frame only. Then none: 8 draws a frame in the
  courtyard, with or without it. Each lit mesh reads one more map.
- **How exact.** A 3 m wall and a post were compared with the same shapes as real boxes. The two
  shadows overlap by 92%, and 0.1% of the light comes through. The edge is wider by the size of a
  solid, 9 cm here. `every: 4` gives 95% with three times the solids.
- **The ground is left out**, up to 15 cm. It would put the foot of everything in shade. A scanned
  curb or step under 15 cm therefore casts nothing.
- **Low sun.** Walls up to 60 m behind the lamp count: the option is `reach`. A negative `near` on
  the shadow camera looks like the simple way, but it casts nothing on WebGPU.
- **It checks the sun too.** The shade on a white test plane, 20 cm above the ground, must fall
  where the shade in the picture falls. In the courtyard, 74% of the ground agreed at the azimuth
  read from the panorama, 61 and 69% at 20 degrees to either side, and 51 to 62% farther off. So the
  test finds the azimuth. It says less about the elevation: 12 and 25 degrees gave the same result.

## Two captures in one scene

A place, and an object captured on another day: different axes, a different unit, different light.
Core sorts each `GaussianSplat` on its own, so two of them are drawn one after the other, and an
object behind a wall shows through it. Join them into one geometry.

```js
import * as T from 'three/webgpu';
import { GaussianSplatPLYLoader } from 'three/addons/loaders/GaussianSplatPLYLoader.js';
import { prepare, SplatFloor, standUp, patch, match, join, solids, splatObject } from './world/splat.js';
import { colorMatch } from './world/splat_check.js';

const renderer = new T.WebGPURenderer({ antialias: false });
renderer.shadowMap.enabled = true;                             // off by default
renderer.toneMapping = T.NoToneMapping;
renderer.setSize(innerWidth, innerHeight); document.body.append(renderer.domElement);
await renderer.init();
const scene = new T.Scene(), camera = new T.PerspectiveCamera(50, innerWidth / innerHeight, 0.05, 400);
addEventListener('resize', () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); });
scene.background = new T.Color(0xcfd8e2);

const load = (file) => new GaussianSplatPLYLoader().loadAsync(file);
const place = prepare(await load('place.ply'), { up: -1, eye: 1.65, budget: 1.5e6 }).geometry;   // yours
const object = await load('object.ply');                       // yours, unchanged from the file
const floor = new SplatFloor(place);

// upright, and to scale: the distance a tape measured between two points, divided by the distance in the file
const { matrix: upright } = standUp(object, { scale: 1.6 / 1.168 });                              // yours
// the same gray card on both days. Place: in meters after prepare(). Object: in the units of its file
const card = { place: [1.6, -1.638, 2.6], object: [3.068, -7.12, 3.235] };                         // yours
const gain = match(patch(object, card.object, 0.08), patch(place, card.place, 0.1));

const x = 0, z = 1.9, y = floor.heightAt(x, z);                // where it stands, and how it is turned
const matrix = new T.Matrix4().makeTranslation(x, y, z).multiply(new T.Matrix4().makeRotationY(0.5)).multiply(upright);
camera.position.set(1.4, 1.2, 6.6); camera.lookAt(0.4, -1.3, 2); camera.updateMatrixWorld();

{ // gate on color: the object held 1 m up and aside, so that the two grounds do not mix
  const aside = new T.Matrix4().makeTranslation(-2.2, 1, -0.6).multiply(matrix);
  const test = splatObject(join([{ geometry: place }, { geometry: object, matrix: aside, gain }]));
  scene.add(test);
  console.log(colorMatch(renderer, scene, camera, card.place, new T.Vector3(...card.object).applyMatrix4(aside).toArray()));
  scene.remove(test); test.dispose();
}

// one geometry, without the ground and the surroundings of the object
const both = join([{ geometry: place }, { geometry: object, matrix, gain, keep: (px, py, pz) => py > y + 0.02 && Math.hypot(px - x, pz - z) < 2 }]);

const elevation = 35 * Math.PI / 180, azimuth = 350 * Math.PI / 180;                              // yours: the sun of the place
const sun = new T.DirectionalLight(0xffffff, 3);
sun.position.set(Math.sin(azimuth) * Math.cos(elevation), Math.sin(elevation), -Math.cos(azimuth) * Math.cos(elevation)).multiplyScalar(20);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 40 });
const body = solids(both, { part: 1 });                        // small solids cast the shadow of the object
sun.shadow.camera.layers.enable(2);                            // only this lamp sees them
const lit = floor.lit();
const splat = splatObject(both, { sun, casters: [body], lit: (xz, p) => lit(xz).mul(p.y.lessThan(y + 0.05)) });   // on the ground, not on the object
scene.add(sun, body, splat);
renderer.setAnimationLoop(() => renderer.render(scene, camera));
export { renderer, scene, camera, both, floor, splat };
```

| Step                          | What does it                                                                                                               | How far off in the test                                                                                                                                |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Upright                       | `standUp()`: the largest flat side is the floor it stood on. `share` under 0.15: check by eye, because a door may have won | 0.02 degrees, 0.3 mm                                                                                                                                   |
| Scale                         | Two points and a tape. A click gives a point: `raycaster.intersectObject(splat)`, nearest hit                              | 2 mm                                                                                                                                                   |
| Light                         | `patch()`, `match()`, then `gain` in `join()`                                                                              | From 41, 34 and 17 levels apart to 0                                                                                                                   |
| Bands of view-dependent color | `join()` turns all three for any rotation, and multiplies them by `gain ** (1 / 2.4)`, the same gain in display values     | Turned: 55 dB or more, compared with core when the object itself is turned. Left as they were: 23 to 35. Exposure: 0.3 levels on average, 1.7 at worst |

On its own, `prepare()` only turns the bands by half a turn, for a file with y down, and ignores
exposure. `join()` does the rest, in 0.2 s for 680,000 splats.

**How close must the colors be?** At most 3 levels of 255 in each channel on the same neutral patch.
Read them from the picture, with both cards in view, each lit by the sun of its own day. On a gray,
3 levels in one channel make a color difference (CIEDE2000) of 1.5 to 2.9. At 6 levels it is 3 to
5.5, and the viewer sees two photographs. Use a matte gray card. A white one may be clipped, and
then no gain is right. Without a card, use a surface that appears in both captures, such as the same
concrete. `geometry.userData.clipped` is the share of color values that the gain pushed past white.
Over 1%, darken the place instead.

- A gain corrects the exposure and the white balance, not the direction of the light. Turn the
  object so that its bright side faces the lamp of the place. Low contrast between its sides hides
  the mismatch better than any color work.
- The object brings its own shadow, painted on the ground you cut away. `solids()` gives it a new
  one. Its color comes from the place: `shade: match(patch(place, sunny), patch(place, shaded))` in
  `splatObject()`, two points on the same paving.
- `antialiased` is one flag for the whole object: `join()` takes the flag of the larger part. Train
  both the same way.
- The visitor walks around it with `solids: [solid(both, { part: 1 })]` in the `Walker`, on a
  `floor.shrink(0.25)`.

## Floor, walls and a limit

`SplatFloor` reads the ground from the splats, in the browser, in 0.4 s for 1 million splats and 1.5
s for 3 million. It uses 10 cm cells over 28 m, filled outward from the feet of the visitor. A cell
is floor when its height continues the last one within 16 cm, and a wall when five splats stand
between knee and head. It found 421 m² of floor in the test courtyard. No collision file and no
external tool.

For a larger or finer place, export a collision mesh with the scan or build one offline. Do not cast
rays against splats each frame.

**How far a visitor can walk.** A generated world has one splat for each pixel of one picture, seen
from one point. Move k times closer to a wall than the starting point was, and the wall is enlarged
k times. Beyond 2.5, it looks like paint. `limit(2.5)` closes those cells: about 30 m² remain of
the 421. Holes are not the limit: under 0.12% of pixels out to 12 m.

So a generated scan is a room to stand in and turn around in, with a few steps. To walk farther,
generate several from points 5 m apart, or build the walk in meshes and use the scan as the far
view. A real capture filmed while walking has no such limit along its path.

## Cost

The cost of splats is overdraw: how many lie behind each pixel, and how large they are on screen.
The count matters for memory and for the sort. See [numbers.md](numbers.md).

**Memory.** The loaded geometry is only part of it: `GaussianSplat` makes its own copies, and the
sort adds an order. Bytes per splat, counted in the r188 source:

| Bands of view-dependent color | Geometry alone | JavaScript, all copies | GPU |
| ----------------------------- | -------------- | ---------------------- | --- |
| None (a generated place)      | 40             | 104                    | 60  |
| Two                           | 68             | 148                    | 104 |
| Three (a photographed scan)   | 92             | 172                    | 128 |

So 1.5 million splats with three bands take about 260 MB in JavaScript and 190 MB on the GPU, and
4.5 million take 770 and 580 MB. The parsed file comes on top until it is released: pass it straight
to `prepare()`, as the first block does. Kept in a variable at the top of the module, it was still
there after the walk in the gates: 1,360 MB of JavaScript heap in Chrome instead of 325, for 1.5
million splats. On a tablet, keep fewer bands (`prepare( geo, { bands: 1 } )`) before you thin out
the splats that a visitor looks at closely.

## Gates

Save the first block as `place.js`, then load this one instead of it. Each gate returns `ok` and its
numbers.

```js
import { renderer, camera, floor, splat, walker, box } from './place.js';
import { contact, escape, memory, order } from './world/splat_check.js';

const frame = () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
await frame();
const report = { contact: contact(box, floor), escape: escape(walker, floor, { walks: 1000 }) };
walker.yaw = 0;
for (let i = 0; i < 60; i++) { walker.move(0.1, -1, 0); await frame(); }   // 8 m straight back, or to the edge
report.order = await order(splat, renderer, camera);
report.memory = memory(renderer, splat, { limit: 500 });                   // yours, in megabytes
report.ok = Object.values(report).every((r) => r.ok);
console.log(JSON.stringify(report));
```

| Gate         | Passes when                                                                                                                                                                                                                                                                                         | Planted fault it finds                                                                 |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `contact`    | The lowest point in each quarter of the object's own footprint is at most 1.5 cm above the scanned floor and at most 3 cm below it. For a joined object: `contact({ geometry: both, part: 1, cut: 0.02 }, floor)`                                                                                   | A box 4 cm up, 6 cm down, or tilted by 6 degrees                                       |
| `escape`     | In 1,000 random walks of 30 s, 72 straight runs at each object and 288 in all directions, at 10 and 60 frames per second, the body never enters an object and keeps 15 cm of scanned ground around it. It must also have seen half of the open floor: a walker that is stuck passes everything else | No solids, no `inside`, a walker that cannot move                                      |
| `order`      | No splat is lost, and under 1% of those in view are drawn after a nearer one                                                                                                                                                                                                                        | Core from inside on WebGPU: 25% late, 29% lost. Core after 8 m straight back: 45% late |
| `memory`     | Arrays of the scan in JavaScript, plus everything the renderer has created on the GPU, stay under `limit`                                                                                                                                                                                           | A limit too low for the scan                                                           |
| `colorMatch` | In the second block: at most 3 levels per channel                                                                                                                                                                                                                                                   | No gain: 41 levels                                                                     |

- Call `order()` after a frame drawn from the same camera.
- **The limit for memory comes from your weakest device.** Raise `budget` until the page reloads by
  itself after a minute of walking, note the sum of `js` and `gpu`, and take half. 1.5 million
  splats with three bands take 450, so 500 leaves 50 for shadow maps and textures. The table above
  gives the rest.
- `escape` takes about 2 s for 33 km of walking. The thresholds are parameters. The 15 cm at the
  edge come from `floor.shrink(0.25)`.
