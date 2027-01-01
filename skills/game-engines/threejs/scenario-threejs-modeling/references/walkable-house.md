# A house you can walk through

Load this when a visitor must walk inside rooms built from a plan and photos. The linked pages
explain how. Test house: two levels, eight furnished rooms, seven doors, one stair.

## 1. Plan into data

- Follow [plan-and-photos.md](plan-and-photos.md): scan to meters, figures that disagree, what to
  ask the client.
- One file holds outline, rooms, openings, heights and stair, as in [buildings.md](buildings.md).
  Beside each number, its source: `site`, `plan`, `photo` or `assumed`. World is
  `( x, height, - y )`.
- Keep three printed dimensions out of the data, as witnesses: the longest, one across several
  rooms, one inside.
- _Gate:_ conflicts are settled or listed as open, and the model gives the witnesses back within 5
  mm. A mirrored house would pass this gate too: check whether the stair is left or right of the
  front door.

## 2. Heights from the photos

- `model.mjs lens`, then `fit`: plan points as known x and z, heights as `params`. Take 10 points or
  more, some on the floor.
- _Gate:_ worst miss under 0.1% of the width, a window left out of the solve under 0.15%. A height
  that no photo shows is `assumed`.

## 3. Shell and stair

- `walls()`, then `slab()` with its hole. Gable, sloped ceiling, stair with a turn: section 6 of
  [buildings.md](buildings.md).
- Two risers and one going make 0.60 to 0.65 m: `stair( { rise, going: 0.28 } )`. `run` ends at the
  edge of the upper floor.
- Open the floor above until 2.0 m remain over every tread: cast a ray up from each.
- _Gate:_ `check( geometry )` gives `open: 0` for each wall, and a `volume` within 0.1% of (length
  on the axis x height - openings) x thickness. `checkRooms` stays under 5 mm.

## 4. Walk before furnishing

```js
import { createVisit, visitControls } from './kit/visit.js';
const visit = createVisit( house, { camera, doors } ); // [ { leaf, open: - 92, name, outside: true } ]. leaf: modeled closed, 5 to 8 mm above the floor, origin on the hinge
visitControls( visit, renderer.domElement, { camera } );
visit.place( [ 5.7, 0, - 7.4 ], 0 );
// per frame: visit.frame( seconds ). By code, also in Node:
const missed = visit.walk( route ).filter( ( p ) => ! p.reached ); // [ x, height, z ] on both sides of each door and at both ends of the stair. stoppedBy names the mesh
const flight = visit.tryToLeave( { starts, inside: ( x, y, z ) => inOutline( x, - z ), aims: corners, tries: 200 } ); // flight.ok
```

- [`visit.js`](../assets/visit.js) collides with the real meshes. Install `three-mesh-bvh@0.9.18`:
  the light map bake is black with 0.10.1, the visitor runs on both.
- `open` is signed degrees, toward the free side. `visit.report.doors` gives the `limit` reached,
  what the leaf meets, and a `problem` with its fix.
- It climbs treads up to 0.24 m. The walker of `scenario-threejs-games` needs a hidden ramp, that of
  `scenario-threejs-worlds` knows one floor. Use Rapier (1.6 MB compressed, against 22 kB) only when
  things must fall.
- A door marked `outside` stays shut in `tryToLeave`. `walk` tests its passage.
- _Gate:_ every door both ways, the stair up and down. `flight.ok`, over 1 km walked. No door has a
  `problem`, `visit.report.ignored` is empty. The same path at 30, 60 and 144 Hz within 1 cm. After
  furnishing: `visit.rebuild()`, then again.

## 5. Light, before any material

The recipe is Interior in `recipes.md` of `scenario-threejs-look`. For a whole house, add this:

- **Sun.** Direction from location and time of day: `sunOf()` in
  [plan-and-photos.md](plan-and-photos.md).
- **Sky.** For the bake and the probes, a sky picture in `scene.background`
  (`EquirectangularReflectionMapping`), its strength in `backgroundIntensity`. A plain color is
  ignored.
- **Nothing in the way.** The bake takes every visible surface as opaque. Hide the glass: one pane
  left visible made the map black. A glowing panel outside a window stops the sun, whose bounce then
  disappears.
- **Black map with lamps.** Sky and glowing lamps bind nine buffers. Create the renderer with
  `requiredLimits: { maxStorageBuffersPerShaderStage: 10 }`.
- **Exposure.** A ball of 18% gray (`0x767676`) in the middle of each room, with `NoToneMapping`,
  before any material. With AgX at 0.8 to 0.9, aim at 0.10 to 0.19, and 0.08 in a dark room. Change
  the sky, not the exposure. Wait two frames, then read.
- **Sun against sky.** Read the ball outside, at a window, with the sun on and off: 4 to 1 at noon,
  9 to 1 for a late sun. This ratio makes daylight believable.
- **Sun live, bounce baked.** The sun stays in `lightsNode`, the light map holds the rest. A room
  environment on top would count its diffuse light twice. `envNode = vec3( 0 )` alone also removes
  every reflection: polished floors, tiles and brass go dead. Call `roomReflections()` of the
  Interior recipe: it gives back the mirror part, from one capture per room.
- **Leaks.** `shadowSide = THREE.FrontSide` on walls and ceilings, with the sun's
  `shadow.normalBias` at 0.004 to 0.007.
- **Small and moving things** take a probe grid, one per room, and one per door that covers both
  sides. Window bars too.
- **Black undersides.** The grid reads half a cell along the normal, so the foot of a pot falls
  outside the box. Add a second grid of one probe, which has no such offset:
  `new LightProbeGrid( w + 1, h + 0.8, d + 1, 1, 1, 1 )`, `priority = - 1`.
- **Bright lines on doors.** Same offset: a molding reads the lit room behind. Bend the normals of
  the leaf toward their own side.
- **Lamps.** Small bulbs leave grain, even at 1,024 samples. By day, leave them off.
- **Doors that move.** `sun.shadow.autoUpdate = false`, and `needsUpdate = true` on each frame where
  `visit.moving`, plus one.
- A map baked in Blender needs `lightMapIntensity = Math.PI` `[verify]`.
- _Gate:_ one capture per room, everything in white. No line in the corners, nothing black.

## 6. Materials and furniture

- Read each color on a photo, in light and in shade: see `scenario-threejs-look`. The bake reads
  `material.color` only: give it the average of the map.
- Straight members in code, sizes in section 4 of [buildings.md](buildings.md). Soft or carved
  pieces generated, then checked for painted light on a `MeshBasicMaterial`.
- Frames, skirting and worktops: bevels of 5 to 9 px as seen by the room's camera, or their edges
  catch no light.
- _Gate:_ 0.8 m free to walk, no piece through a wall, and step 4 passes again. Per room: under 1%
  of clipped pixels outside the windows, the darkest 5% above 10 of 255. Texture sizes within 2% of
  the real ones.

## 7. The photos again

- `applyFit( camera, solved )` sets position, tilt, angle and crop. `__TJ_APP.cameras` alone loses a
  crop. Capture at the size of the flattened photo, and set both side by side.
- _Gate:_ edges of openings within 1% of the width. Say what remains.

## 8. Cost from the worst room

- Merge per room and per kind of light. Colors go in the vertices, grains in one texture array.
- Draw every room once behind the loading screen.
- _Gate:_ `tj.mjs measure` in each room, doors open, desktop and phone profiles. Report the worst.

## 9. The page

- `visitControls` falls back to dragging when the pointer lock is refused, and gives a phone two
  thumb controls. Say in one line how to walk.
- A button hatches the surfaces with an assumed height, and lists open conflicts and the
  measurements to take on site.
- A measuring tool shows source and tolerance: `across()`, in
  [plan-and-photos.md](plan-and-photos.md).

## 10. Proof table of the report

| Proof                       | Gate                | Test house               |
| --------------------------- | ------------------- | ------------------------ |
| Witnesses, worst wall       | 5 mm                | 0 mm                     |
| Open edges, wall volume     | 0, 0.1%             | 0, 0.00%                 |
| Points reached              | all                 | 28 of 28                 |
| Attempts to leave, distance | 0 of 200, over 1 km | 0 of 200, 1.5 km         |
| Clicks from wall to wall    | 5 mm                | 1,481 of 1,484           |
| Path at 30 and 144 Hz       | 10 mm               | 3 mm                     |
| Head height, least          | 2.0 m               | 2.21 m                   |
| Gray ball, each room        | 0.08 to 0.19        | 0.08 to 0.19             |
| Draw calls, worst room      | budget              | 83, 123 while doors move |
