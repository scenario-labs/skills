---
name: scenario-unreal-buildings
description: 'Use when a building for an Unreal Engine 5 game must be made from data instead of placed by hand: a house, inn, farm, town hall, workshop, gatehouse or shrine a player walks into, written as a plan (rooms, walls, openings, stairs, hearth, frame, roof), built as Nanite meshes with Geometry Script, lit by Lumen, furnished by rule with generated furniture, and carried to another region by changing its look; or when a roof looks wrong (a ridge like a log, thin copings), a room inside one mesh renders black, a stair cannot be climbed, furniture blocks a door, a wall blurs or tiles at 2 m, a building must grow by stages, or a town of buildings costs too much to rebuild.'
license: MIT
---

# Unreal buildings (a building from a plan)

Expert level here means a building that is three data files and no hand work. A plan says where, a
look says of what, a furniture library says what stands in a room. Another building is another plan,
another region is another look, and the code changes for neither. Each trade judges its own work by
its own conventions, from where the player stands. If a sibling skill named here is missing from
your available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

**REQUIRED BACKGROUND:** scenario-unreal-expert (channels, review loop, 5.8 traps).

**Status:** run in Unreal Engine 5.8.4 on Windows 11, not on macOS. First on one proof building, a
two-story hall of 16 m by 10 m: brief, plan, shell, roof, surfaces, furniture, lights and walk. Its
first two roofs were refused on review: the correction is the order of
[`references/roofing.md`](references/roofing.md), a study, closed solids, checks, the surface last.
Then on a street of six buildings drawn from their briefs, a row of ten with several bodies or
shared walls, and a workshop at its four stages. Every item marked `[not yet built]` is designed and
has not run.

**This skill is the method and one sample, not its code.** The sheets give the data shapes, the
rules, the checks and their broken cases. [`assets/sample/`](assets/sample/) is one house as its
files, made by the draft's own tools: brief, resolved file with its plan, look, rules, furniture
library, catalog entries, then the same house in a dry region by data alone. The resolver, the shell
and the checks are written in the project from them, in plain Python.

## Stance (the expert delta)

- **A building starts as a brief, and nobody chooses a detail.** Kind, style, region, people, plot
  and constraints go in. Catalogs of programs, constructions and styles resolve the rest by rule,
  and each choice is written with its reason. A choice no rule makes is a missing rule: add it to
  the catalog, never settle it in a session. [`references/brief.md`](references/brief.md).
- **The plan says where, never of what.** No material, beam section, roof pitch or furniture in a
  plan, but a hearth's firedogs. A change of matter is a change of the look. A plan that needs a new
  kind of thing gets a new word, with its builder and its check.
- **A plan that passes is a building one enters.** The checks refuse a room no door reaches, a stair
  that misses its rise, a door narrower than the body and the camera need, a floor no beam holds.
  Then a body of the player's size walks the shell's own triangles from the doorstep to every door,
  stair end and fixture.
- **What is seen is what stops.** Collision is the shell's triangles (complex as simple). Never add
  an unseen box.
- **One mesh a part, never one mesh a building.** Lumen lights a mesh from cards captured outside
  it, so a room inside one closed mesh is black. Each wall, floor, stair, hearth, frame and roof
  slope is its own Nanite mesh.
- **A building wears tiling surfaces on UV in meters, and wear by rule.** Never an atlas
  ([`references/surfaces.md`](references/surfaces.md)). The shell writes wear at every vertex
  (render left under the eaves, damp at the foot, soot round a hearth, the polish of feet). A new
  wear is a rule with its number, never a painted map.
- **Every element is a piece laid along its grain.** A post, beam, rafter or board is a bar whose V
  runs along its length, with its own tone. A slate or tile is a real unit laid in courses.
- **Furniture is never placed: a room is furnished as a kind.** A rule fills it from a seed and
  keeps the ways, the doors, the stair and the hearth clear.
- **Each trade builds by its real rules.** Read the trade's sheet and
  [`references/sources.md`](references/sources.md) before a detail is built. A detail made up for
  charm is refused at first sight.
- **Each trade checks its own work, and has its own view.** A part no proof view looks at is not
  proven: the first roof passed every check and was refused at first sight.
- **Tune one bay, then one room, then the building.** Surfaces and wear are the same everywhere, so
  one wall bay at 2 m judges them all. A roof's bay is one corner of eave seen from the ground.
- **A rebuild costs what the change is worth.** Each part is built under a key of its own inputs.
  Tune on a sample plot, never on a town.

## Establish first

| Input                         | Changes                                      | Default when silent                         |
| ----------------------------- | -------------------------------------------- | ------------------------------------------- |
| Player body, step, camera arm | least door, headroom, stair, least room side | read from the game's character, never guess |
| Kind of building, its program | bodies, rooms, circulation, fixtures         | ask; a house of two bays                    |
| Style                         | opening shapes, proportions, roof forms      | ask; never mixed inside one building        |
| Region and people             | matters at hand, climate, manner             | ask the region; the people of its place     |
| Plot and constraints          | bodies, stories, imposed walls or floors     | ask for the plot; no constraint             |
| Stages                        | what stands at each stage, the works state   | the last stage built                        |
| Entered or seen only          | interior, furniture, lights, walk            | entered; seen only: `[not yet built]`       |
| Frame budget, building count  | meshes per building, shadowed lights         | scenario-unreal-performance defaults        |

An ask is for what no rule answers ([`references/brief.md`](references/brief.md)). Unattended, never
wait: take the task's words, then the default, and show the brief back with what was assumed. With
neither, stop and report.

## The three files

- **Plan**: footprint, floor heights, walls, decks, rooms, openings, stairs, hearths, frame, roof
  form, fixtures, lights, and what each room is furnished as. Frame: meters, x along the front, y
  into the building, z up from the ground floor. Fields and checks:
  [`references/plan.md`](references/plan.md).
- **Look**: for one region, the matters (two tiling surfaces each: a base and a coat), the wear
  numbers, timber sections, the roof covering's numbers of appearance, cut stone, window, door,
  stair, hearth, kinds of light.
- **Furniture library**: each piece (kind, size, measured front, what it carries) and the rule of
  each kind of room.
- A fourth file holds the numbers every plan is held to: body, door, headroom, stair, spans.

## Steps

Each trade has a sheet, from its eye to its proof view. Step 0 comes first: **Brief**
([`references/brief.md`](references/brief.md)). Resolve the brief against the catalogs. GATE: no
cross-catalog rule is broken, and the resolved file names a rule for every choice.

1. **Plan** ([`references/plan.md`](references/plan.md)). The resolver draws it from the program,
   the plot and the seed. A plan is a list of bodies; a shared side carries a party wall; a kind
   grows by stages. GATE: the plan check reports no fault, and the contact sheet shows no twin and
   no door on a corner.
2. **Shell** ([`references/structure.md`](references/structure.md),
   [`references/walls.md`](references/walls.md), [`references/masonry.md`](references/masonry.md)).
   Compute walls, openings, decks, stairs, hearth and frame from the plan and the look. GATE: the
   walk reaches every door, stair end and fixture on the shell's own triangles.
3. **Preview.** Render the shell gray in Blender from the proof views (scenario-blender-expert). A
   silhouette is judged before the engine opens, and a street on one contact sheet.
4. **Roof** ([`references/roofing.md`](references/roofing.md),
   [`references/roofing-coverings.md`](references/roofing-coverings.md)). Read the covering's own
   rules first: its ridge, eave, verge and junctions are its own. The verge and each end (gable,
   hip, half hip) are chosen by rule, never picked. GATE: one corner (eave, verge, kneeler) is right
   from the ground before the rest is built.
5. **Meshes.** Hand the triangles to Geometry Script as they are: one dynamic mesh a part, copied to
   a Nanite static mesh, one material slot a matter. GATE: one wall bay with its window at 2 m,
   inside and outside, lit by day.
6. **Surfaces** ([`references/surfaces.md`](references/surfaces.md)). One master material, one
   instance a matter, reading the wear the shell wrote. Master material rules:
   scenario-unreal-materials. GATE: sharp at 2 m, no stretch, no visible tile.
7. **Furniture** ([`references/furniture.md`](references/furniture.md)). Ask the library for each
   piece ([`references/library.md`](references/library.md)): it reuses what it holds and has the
   rest made once (scenario-3d, scenario-patina-retexture), measured and registered. Then furnish by
   kind. GATE: no way closed, nothing in a door or on the stair; same seed, same room.
8. **Lay.** The building is a landmark of its place, on leveled ground. Every mesh is laid by PCG
   from data, one point an instance (scenario-unreal-world-building).
9. **Light** ([`references/lighting.md`](references/lighting.md)). Daylight is Lumen through the
   openings. Judge each room at noon, dusk and night before adding a light. Rig and exposure:
   scenario-unreal-lighting-rendering.
10. **Surroundings** ([`references/surroundings.md`](references/surroundings.md)) `[not yet built]`.
    The foot of the walls, yard, garden, enclosure.
11. **Proof.** One capture run for every view, written in the plan's frame so they hold wherever the
    building stands. One walk in the game ([`references/plan.md`](references/plan.md)), read by the
    feet's height at each point. Frame rate at the door, in the largest room and upstairs.

## Numbers

Measured on one machine: orders of magnitude.

| Value                         | Measured                              |
| ----------------------------- | ------------------------------------- |
| Shell computed, no engine     | 60,000 triangles in 0.5 s             |
| Checks, no engine             | 2 s                                   |
| Shell to engine meshes        | 15 parts in 40 s                      |
| Building laid                 | 14 parts, 47 pieces, 11 lights in 4 s |
| Furniture piece imported once | 2 million triangles, 4096 maps, 40 s  |
| Capture run                   | sixteen views in 163 s                |
| Frame rate, player camera     | 95 to 104 fps at 1920 x 1080          |
| Surface density               | 10 px per cm or more                  |
| Least door for a body, camera | 1.0 m by 2.0 m for a 3.2 m camera arm |
| Street of six drawn buildings | 378,000 triangles, 88 fps walking it  |

## Quality gates

Measurable:

- the plan check and the furnishing check are clean;
- the walk reaches every target, with the feet at the upper floor's height upstairs;
- no part is inside out;
- every proof view is taken and the frame rate is recorded.

Visual:

- a wall bay at 2 m, and a corner of eave from the ground;
- the ridge on the sky at 30 m;
- each room at noon, dusk and night, and the building at night from outside;
- nothing ruler-straight on an old building, and no bare foot of wall (`[not yet built]`).

## Common mistakes

| Mistake                               | What it looks like                            | Fix                                        |
| ------------------------------------- | --------------------------------------------- | ------------------------------------------ |
| Triangle order flipped for the engine | building black, stone faces glow, see-through | hand triangles over as they are            |
| Rebuilt shell, floor not laid again   | player walks on bare ground, 20 cm low        | lay the ground floor after every rebuild   |
| Roof built from imagination           | a flat slab, a log on the ridge, thin rods    | the roofing sheet, one corner first        |
| A flat thing generated                | a door leaf thick and warped                  | build leaves, rugs, shutters by script     |
| Generated piece's front assumed       | chairs face the wall                          | measure the front, write it in the library |
| Furniture blocks the camera           | camera jumps onto the player's back           | a collision profile that stops bodies only |
| Walk judged by points reached         | "all points reached", stair never climbed     | read the feet's height at each point       |
| Light piece casts its own shadow      | room black under a chandelier                 | the piece that holds a flame casts none    |
| A drawn plan fixed by hand            | the next seed draws the defect again          | fix the drawing rule, judge on the sheet   |

## Handoffs

- **Receives from scenario-unreal-materials:** the master material contract (two layered surfaces,
  vertex-driven blend). **Receives from scenario-textures and scenario-patina-retexture:** tiling
  surfaces with their maps. **Receives from scenario-3d:** furniture meshes.
- **Delivers to scenario-unreal-world-building:** the building as a landmark piece, its footprint to
  level and clear, its parts for HLOD.
- **Delivers to scenario-unreal-lighting-rendering:** the lights with their units, the rooms to
  judge by hour.
- **Delivers to scenario-unreal-performance:** meshes, triangles, shadowed lights and frame rate per
  building, for the count a town needs.

## References

- [`references/brief.md`](references/brief.md): the client and the builder's office. The brief, the
  catalogs, standing and imports, the order of resolution, batches.
- [`references/plan.md`](references/plan.md): the architect. Plan fields, checks, the entrance, the
  plan drawn, proof views, the contact sheet, stages, kinds of building.
- [`references/structure.md`](references/structure.md): the mason and the carpenter. Walls,
  openings, decks, stairs, hearth, frame, the engine handover.
- [`references/walls.md`](references/walls.md): each wall by its trade. The foot and the threshold,
  nine walls, their layers as data, their checks.
- [`references/masonry.md`](references/masonry.md): the mason who spans. Cut stone, arches, vaults,
  buttresses, tracery, a gate, a town wall.
- [`references/roofing.md`](references/roofing.md): the roofer. Words, what every roof holds, the
  ends of a roof, coverings, edges, junctions, order of work.
- [`references/roofing-coverings.md`](references/roofing-coverings.md): one study a covering, a unit
  cut by hand, what age does, who takes which roof.
- [`references/surfaces.md`](references/surfaces.md): the stone dresser. Tiling surfaces, wear by
  rule, another region's look.
- [`references/library.md`](references/library.md): the storekeeper. Requests for surfaces and
  pieces, reuse, generation once, gates, registering, any project.
- [`references/furniture.md`](references/furniture.md): the householder. Pieces, kinds of room, the
  furnishing rule.
- [`references/lighting.md`](references/lighting.md): the lighting designer. Daylight, lights,
  fires, hours.
- [`references/surroundings.md`](references/surroundings.md): the gardener and the paver. Foot of
  the walls, yard, garden, enclosure.
- [`references/sources.md`](references/sources.md): where the engine facts and the trade facts come
  from, and what carries no citation yet.
- [`references/sources-roofing.md`](references/sources-roofing.md): the pages the roofer's facts
  come from.
