---
name: scenario-threejs-modeling
description: Use when an object, machine, prop, vehicle, building or room has to be modeled in three.js code, often from a reference picture, a photo, a drawing or a floor plan. Covers bevels, lathe and sweep forms, bolts, rivets, gears, hoses, cables between moving parts, vents, gauges, raised or engraved text, scales on a limb, cushions and cloth, moving parts with hinges and limits, exploded views, parts that answer a tap, walls with doors and windows, stairs, a house to walk through, wear, edge highlights and baked occlusion without image files, merging, instancing, export. Also for symptoms such as "it looks like a toy", "looks like plastic", "too simple", "not enough detail", "proportions are off", "does not match the picture", parts that float or overlap, z-fighting, black or inside-out mirrored parts, cracks in walls, a door that passes through its frame, gears that do not mesh, parts lost in a glTF export, or a request for procedural geometry, a cutaway or an assembly animation.
license: MIT
---

# Three.js modeling in code

Expert work here means an object that could be built. Every part has a size taken from the
reference, something that holds it, and an edge that catches light. The proof is measured:
proportions against the picture, contacts between parts, collisions over the whole motion.

Load `scenario-threejs-expert` first: toolkit, method and general traps. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot
fetch them.

This skill ships a kit, `assets/*.js`, and checks, `scripts/model.mjs`. Copy the kit into the
project instead of writing bolts again. All facts are for r188.

## 1. Decide first

| Subject                                             | Use                 | Why                                                    |
| --------------------------------------------------- | ------------------- | ------------------------------------------------------ |
| Turned, cut, bent, repeated, dimensioned, moving    | Code                | Exact, lightweight, comes apart, changes with a number |
| Building, room, furniture with straight members     | Code, from the plan | Every room can be checked in mm                        |
| Face, animal, folded cloth, carving, food, old tree | A generated mesh    | No axis, no repetition, no straight edge               |
| Machine with one organic piece, a lion on a door    | Both                | Generate the lion, build the door                      |

Then answer these. The default stands when nobody can be asked.

| Question                        | Default                                                                              |
| ------------------------------- | ------------------------------------------------------------------------------------ |
| Which view must be perfect?     | The reference view, then one close-up where hands would go                           |
| Does it move, open, come apart? | Yes for a machine. Joints cost little at the start and a rebuild later               |
| One known size?                 | From a standard item: door leaf 2.04 m, hand grip 20 mm, stair riser 0.17 m          |
| How many parts?                 | Count them in the picture. A hero machine has 150 to 600                             |
| Which renderer?                 | The one the page has. The kit runs on WebGLRenderer, WebGPURenderer and its fallback |

## 2. Work in this order

Do not start a step before its gate has passed. Detail on wrong proportions is thrown away.

1. **Read the reference.** One line per part: count, level (large, medium, small), what holds it,
   size as a ratio, material, seen or guessed. _Gate:_ the list explains every edge visible in the
   picture, and each part has a support. See
   [references/reading-a-picture.md](references/reading-a-picture.md).
2. **Solve the camera.** Name 12 to 30 points in both picture and model, then `model.mjs fit`. It
   returns the camera and the unknown sizes together. _Gate:_ main points within 1% of the picture
   width. For a photo, run `model.mjs lens` first, then aim for 0.1%.
3. **Block out** the large forms at those sizes. _Gate:_ `model.mjs overlay`. Outlines run through
   the stripes without a step.
4. **Medium forms:** flanges, brackets, frames, pipes, seams. This level is the one most often
   missing. _Gate:_ overlay again. In gray, without color, the object is recognized by anyone.
5. **Mechanics.** Joints, limits and interlocks, before the small parts. _Gate:_ `model.mjs motion`
   reports no collision, and `motion --open` none while the model opens: lift a part first, then
   move it out. See [references/mechanics.md](references/mechanics.md).
6. **Small forms:** fasteners, text, hoses, gauges, welds. _Gate:_ `model.mjs check` has no error.
   `model.mjs density` names no blank area you cannot defend.
7. **Edges, wear, occlusion.** Only then color. _Gate:_ a close-up at full size beside the same crop
   of the reference. See [references/surface.md](references/surface.md).
8. **Look at every side:** front, back, both flanks, top, low, inside, exploded, each close-up. Look
   into every joint, follow every tube to its end, count the sides of round edges: section 8 of
   [parts.md](references/parts.md). The open view stays in the frame: `A.outOfFrame( camera )`. Name
   the visible defects. Correct in one or two rounds, keep the best version, and say what stays
   weak.

There is no score to reach. The numbers catch what the eye skips, and the eye judges the rest.

## 3. The kit

| File                                                           | Holds                                                                                                                                                                              |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`forms.js`](assets/forms.js)                                  | `plate`, `turned`, `block`, `sweep`, `wrap`, `onto` (a plate bent on a limb), `grained` (wood along the part), `mirrored`, `check`. Exact normals, UVs in meters, an `edge` weight |
| [`parts.js`](assets/parts.js)                                  | Fasteners, gears and racks, wheels, hoses, chains, vents, gauges, text without a font, cushions, cloth, arrays along things, armor `links` along a limb                            |
| [`assembly.js`](assets/assembly.js)                            | Named parts, joints, limits, interlocks, exploded view, picking, export. `batch: true` for hundreds of parts to click                                                              |
| [`cable.js`](assets/cable.js)                                  | A rope or hose of constant length between moving parts, or on a drum                                                                                                               |
| [`building.js`](assets/building.js)                            | Walls with openings, gables, frames, doors, straight and turned stairs, a check of each room                                                                                       |
| [`visit.js`](assets/visit.js)                                  | A visitor on foot: walls, stairs, doors, mouse, keys, touch, and a walk tested by code                                                                                             |
| [`survey.js`](assets/survey.js)                                | Plan pixels to meters, dimensions that disagree, sun and north, measurements on screen, a line traced in a picture turned into a 3D curve                                          |
| [`upholstery.js`](scripts/upholstery.js)                       | Sofa, cushions on a hard frame, piping, loose pillows, thrown blanket, pile rug: [references/upholstery.md](references/upholstery.md)                                              |
| [`surface.js`](assets/surface.js), [`bake.js`](assets/bake.js) | One worn material for all parts, seeds, occlusion                                                                                                                                  |

```js
import * as THREE from 'three';
import { rect, fillet, plate, at } from './kit/forms.js';
import { boltHead } from './kit/parts.js';
import { Assembly } from './kit/assembly.js';

const A = new Assembly(), T = 0.012;
A.joint( 'lid', { origin: [ - 0.15, 0, T ], axis: [ 0, 1, 0 ], limits: [ - 110, 0 ] } );
A.part( 'lid/plate', plate( fillet( rect( 0.3, 0.2 ), 0.015 ), { depth: T, bevel: 0.0015 } ), { kind: 'paint', joint: 'lid' } );
A.part( 'lid/bolts', boltHead( 0.008 ), { joint: 'lid', at: [ [ - 1, - 1 ], [ 1, - 1 ], [ 1, 1 ], [ - 1, 1 ] ]
  .map( ( [ x, y ], i ) => at( x * 0.13, y * 0.08, T - 0.0003, 90 ).multiply( at( 0, 0, 0, 0, i * 37 ) ) ) } );
A.explode( 0, 'lid/bolts', [ 0, 0, 0.15 ] );
scene.add( A.build( new THREE.MeshStandardMaterial( { metalness: 0.6, roughness: 0.4 } ) ) );
A.setPose( { lid: - 60 } ); A.update( 0 ); // update( 0..1 ) opens the exploded view
```

No kit in the project, or a plan that must show its shapes:
[references/shapes-in-code.md](references/shapes-in-code.md) has gear, plate, ring, tube and wing in
plain three.js. The full list with a tested panel: [references/parts.md](references/parts.md). A
complete hatch with wheel, racks, bolts and interlock is in mechanics.md. Buildings:
[references/buildings.md](references/buildings.md). A real place from plans, sections and photos:
first [references/plan-and-photos.md](references/plan-and-photos.md). A house to walk through:
[references/walkable-house.md](references/walkable-house.md), step by step.

Four habits carry most of the quality:

- **Record what you know while you build.** The builder knows where each edge is. Finding it later
  from the mesh costs more and strips the paint off thin spokes.
- **Model each part in its closed place.** A joint is then a change from rest, and nothing has to be
  centered again.
- **Sink every seated part by 0.3 mm.** Two faces in one plane flicker, and a gap makes the part
  float.
- **Give every variation a reason.** Wear goes where hands and weather go. Seeds come from names, so
  a part keeps its look when others are added.

## 4. Prove it

`$M` is the folder of this skill. The toolkit of `scenario-threejs-expert` must be beside it, or
`TJ_HOME` set to its `scripts` folder.

```bash
node "$M/scripts/model.mjs" fit points.json --out camera.json
node "$M/scripts/model.mjs" overlay reference.png capture.png --out overlay.png --job points.json --camera camera.json   # the "file" that fit printed
node "$M/scripts/model.mjs" check index.html --root . --ground 0
node "$M/scripts/model.mjs" motion index.html --root . --steps 60
node "$M/scripts/model.mjs" motion index.html --root . --steps 60 --open   # the exploded view while it opens
node "$M/scripts/model.mjs" density index.html --root . --view ref
node "$M/scripts/model.mjs" touch index.html --root .
node "$M/scripts/model.mjs" open index.html --root .
```

- `check` finds floating parts, gaps, parts carried by nothing, faces inside out, cracks, faces in
  one plane, copies, thin shells, parts under the ground, and parts that jam. `--cushion NAME` adds
  hard parts that cut a cushion.
- `touch` taps every part of the real page and compares the names, at each step, both ways. `open`
  only times the first opening. Page and gates:
  [references/touch-and-steps.md](references/touch-and-steps.md).
- It was tested with planted defects: 242 of 244 found, not counting overlaps. On three clean models
  it raised no false error. **Overlap is its weak side: 9 of 18.** Use sections and the exploded
  view for that.
- It earns its place. On a diving bell already inspected in twelve pictures, it found needles
  floating 3.6 mm above their dials, a pin 1.7 mm short of its hole, and bars that ran into a
  bearing.
- Expose `window.__TJ_APP = { assembly, motion, cameras, ... }`, so that the tools know the joints.
  Without it the scene is read as it is.

Limits, levels and how to answer a false alarm: [references/checks.md](references/checks.md). The
command is [model.mjs](scripts/model.mjs), with [collect.js](scripts/collect.js),
[inspect_core.mjs](scripts/inspect_core.mjs), [visitor.mjs](scripts/visitor.mjs) and
[fit.mjs](scripts/fit.mjs).

## 5. Numbers

| Value                            | Relative to                                                                                       |
| -------------------------------- | ------------------------------------------------------------------------------------------------- |
| Bevel 5 to 9 px, or 0.75 to 1.5% | On screen at the main view; of the part's largest size. Under 1 px is lost, 16 px looks like soap |
| 1 bevel strip                    | Enough up to about 25 px, when its normals are exact                                              |
| 0.3 mm                           | How far a seated part sinks into its support                                                      |
| 1.6 d and 0.6 d                  | Width across flats and height of a bolt head, d = thread diameter                                 |
| 10 to 18%                        | Reach of baked occlusion, of the object's size. 24 to 32 rays                                     |
| 0.05 to 0.35, 0.6 to 1           | Wear of large plates, wear of what hands touch                                                    |
| 2 x                              | Exploded size, of the closed size. Move the camera with it                                        |
| 546 parts, 23 meshes             | The bell closed. A valve of 162 separate meshes with shadows: 326 calls                           |
| 0.19 and 0.59                    | Share of edges on screen: the bell from 15 primitives, the finished bell                          |
| 0                                | Open edges, faces against their normal, parts on nothing                                          |

## 6. What goes wrong

Silent failures first.

| Seen                                                             | Cause                                                   | Fix                                                             |
| ---------------------------------------------------------------- | ------------------------------------------------------- | --------------------------------------------------------------- |
| Mirrored part dark or see-through, only when instanced or merged | Negative scale: right on a `Mesh`, inside out elsewhere | `mirrored( geometry )`                                          |
| Parts missing in the glTF, no message                            | The exporter writes one part of a `BatchedMesh`         | `A.exportRoot()`, separate meshes                               |
| A batch and still one call per part                              | `WebGPURenderer` draws each geometry apart              | Identical shapes in a row, `sortObjects = false`, or instances  |
| The wrong copy is picked                                         | Bounds older than the move                              | Null `boundingSphere` and `boundingBox`                         |
| Hairline cracks around windows or letters                        | `ShapeUtils` drops collinear points                     | `faces()` in the kit                                            |
| Parts cross while the model opens                                | One diagonal move, or two stages that overlap           | A list of moves in `explode()`, then `motion --open`            |
| A rail shows through the seat                                    | Cushion built without its frame                         | `hard()`, `settle()`: [upholstery.md](references/upholstery.md) |
| Exploded parts keep a shadow                                     | Baked occlusion of a neighbor that left                 | Lower `userData.shade` as the view opens                        |
| Looks like a toy                                                 | Large and small forms, no medium ones                   | Flanges, frames, brackets, seams                                |
| Looks like plastic                                               | No edge light, one roughness                            | Bevels in pixels, wear, occlusion                               |
| Paint worn off whole faces                                       | No support band beside the bevel                        | `band`, and lower `wear`                                        |
| Matches from the front only                                      | Judged by one overlay                                   | Views from every side                                           |
| Skids or feet never match the picture                            | A generated picture mixes perspectives                  | Fit the main body, low weight for the rest                      |
| Average color difference does not improve                        | It barely moves while the object changes                | Named points, overlay, eye                                      |

Many parts, calls and export: [references/keeping-it-light.md](references/keeping-it-light.md).

## 7. Generated assets

Stop coding a piece when a third version still looks wrong and it has no axis, no repetition and no
straight edge. Generated media also helps before the model exists.

| Need                                           | Skill                                 | Fix before it ships                                                      |
| ---------------------------------------------- | ------------------------------------- | ------------------------------------------------------------------------ |
| A reference picture, a view of the hidden side | `scenario-image`                      | Decide the text yourself, count repeated parts, check that it could work |
| Carving, animal, statue, fabric bundle         | `scenario-3d`                         | Real size, pivot on its seat, closed shells, painted light removed       |
| Stone, leather, printed marks                  | `scenario-textures`, `scenario-image` | Color space, tiling at 3 x 3                                             |

With Scenario MCP: `recommend` with quality priority, then `search` for the newest,
`model_schema_get`, `model_run` with `dry_run`, the real run, and `jobs_wait` until nothing is
pending. Stop on `no_match`. With nobody there to approve a paid run, build the piece as a plain
closed form in the right size, name it, and list what to generate.

A generated mesh arrives as one skin. It cannot be exploded, and its edges are soft. Seat it like
any part, give it the kit's surface or lower its painted light, then run `check` again. Repair and
loading: `scenario-threejs-assets`.

## 8. Handoffs

- Light, tone mapping, material values: `scenario-threejs-look`.
- Loading, repair and compression of files: `scenario-threejs-assets`.
- Thousands of objects, frame budget: `scenario-threejs-performance`.
- Nodes and kernels: `scenario-threejs-webgpu`. Terrain and cities: `scenario-threejs-worlds`.
- Camera moves around the object: `scenario-threejs-post-cameras`. Animals and people:
  `scenario-threejs-characters`.
- Credits: [references/sources.md](references/sources.md).
