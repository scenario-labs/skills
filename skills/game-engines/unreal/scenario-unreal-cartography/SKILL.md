---
name: scenario-unreal-cartography
description: "Use when creating or revising maps and natural environments for Unreal Engine, from a single region to an open world. Also when ground is stretched or holed atop a cliff. Covers terrain, its rock and beds, water, routes, ways back up a cliff, biome boundaries, settlements, multilingual maps and layer exports. A city: setting alone. Streets, plots and the composition of a place: scenario-unreal-sites. Buildings: scenario-unreal-buildings. Making a cliff: scenario-unreal-cliffs. The look of soil, snow and plants: scenario-unreal-vegetation."
license: MIT
---

# Unreal cartography (a world map from a brief)

Start at the scale of a landscape or region. For a city, place it on the terrain, trace the shore,
rivers, roads, gates and landmarks that shape it, and give the scale.

The world is data: a brief says what is asked, a layout says where in meters, layers say it to the
engine, and a picture is only ever drawn from them. Another region is more files; a region remade
leaves its frozen neighbors as they are, to the byte. If a sibling skill named here is missing from
your available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

**What this skill is.** A method, rules with their reasons, data shapes, checks and one sample: an
agent composes a map, a person judges the picture. It ships no program and makes no map from a seed.

**Status.** Run on one project, in plain Python (numpy, scipy, Pillow), with no engine open: five
regions of 1.7 to 4 km2, two remade on paper, and the sample grown from one region to two.

- `[stage 1]` has run: brief, layout model, checks, pictures, freeze, export of the layers.
- `[stage 2, not built]`: the engine reading the layers. That project laid its regions with a
  terrain tool of its own, from the same data.
- `[stage 3, not built]`: the web map and the in-game map.
- A letter after a rule: E seen in the engine, O offline only, S from a source, K known law, M
  measured on true lines, C chosen.

**The sample.** [`assets/sample/`](assets/sample/) is one small world as files: its brief with one
region, then `world/`, grown to two ([the frozen coast](assets/sample/world/terrace_coast.md),
[the editable neighbor](assets/sample/world/back_country.md)), and the first region's vector layers.

The project writes the model, the checks and the painter from the sheets: which commands, what they
cost, how to prove them: [`references/standalone.md`](references/standalone.md).

## Stance (the expert delta)

- **The map is data, never a picture.** A picture is drawn from the files. A picture is never read
  back to deduce the map. An image model decides nothing: asked for an area, it reinvents the whole.
- **A world starts as a brief, and nobody chooses a detail.** Regions, biomes, sizes, broad shapes,
  neighbors, level ranges and constraints go in ([`references/brief.md`](references/brief.md)). A
  choice no rule makes is a missing rule: add it to the rules, never settle it on the spot.
- **Relief is the land's structure, never a bump laid where there was room.** One geological reason
  for the whole region, then levels in meters, each plateau's height with its own stated cause, then
  outlines. No key lays a hill, a ridge or a bank beside a river.
- **The map carries the rock and its causes, never the making of a wall.** Which rock, how its beds
  and joints lie, where sea and rivers bite. A cove, a stack or an arch is on the map only with its
  cause, and a wall one can fall from has a way back up
  ([`rules-rock.md`](references/rules-rock.md)).
- **Bold.** A region has high tables with sheer faces, as high as the place asks. A model that
  averages heights and softens edges is timid: find what shrinks a height.
- **Every height is written once, in meters above the sea, in the data.** Picture, check and engine
  read the same numbers.
- **Water lies in the low and never climbs.** Where a river runs follows from the relief and the
  biome; how many rivers a region has is never a parameter.
- **Everything is anchored in the world's meters and seeded by region.** A region draws the same
  whatever the frame, the scale and its neighbors.
- **A rule is measured, and the number is a floor.** A refused relief of mounds measured better than
  the accepted one: the picture, then the region walked at the player's height, are the judge.
- **A region in use is frozen.** Its files and its ground do not move when a neighbor is added or
  remade; a check proves it at every run.
- **Everything the game places is placed by an id of the map's data, never by a coordinate written
  elsewhere.** So a layout is remade without remaking the game.
- **A reason for every landform and every place**, in the region's sheet. A thing with no reason is
  removed, not explained afterwards.

## Establish first

| Input                                                                                                            | Changes                                              | Default when silent                                |
| ---------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------- |
| The frame: what `[0, 0]` is, the engine's grid                                                                   | every point, the hand-over                           | ask; meters, east and north, the sea at 0          |
| The rock: which, where, how it lies                                                                              | walls, ledges, springs, coves                        | read from a true place like it; say it was assumed |
| Regions: how many, in what order they open                                                                       | who owns a ground, who is entered from whom          | ask; one region                                    |
| For each: biome, size, level range, broad shape                                                                  | relief, water, grounds, the check's size             | ask; never invent a biome the project cannot make  |
| What borders each side                                                                                           | coast, arm of the sea, land border, a closing face   | ask; a side nobody names is open sea               |
| The project's numbers (a town's plot, how far two towns stand apart, what a region must hold, a resource corner) | the places and their checks                          | read from the project's rules, never guess         |
| The player: eye height, pace, what he can climb                                                                  | the open-ground measure, the slope a way is drawn at | read from the game's character                     |
| States: what is in use or in production                                                                          | what may move                                        | every region a draft                               |
| Languages of the pictures                                                                                        | the names' data                                      | the project's first language                       |

Unattended, never wait: take the task's words, then the default, and show the brief back with what
was assumed.

## The files

- **The brief** of a world: its frame, what closes it, its regions with their states.
- **What the regions share**: order, arms of the sea, ways through, the numbers of the checks.
- **A region's data**, four files: frame and what it must hold; ground (outline, rock, relief,
  water, countries); what stands on it (town, ways, woods, places, resource corners); names.
- **A region's sheet**: the reason of its relief, its levels with their causes, what a player sees
  from each, why each place lies there.
- **The layers**: what the engine reads, one folder a region.

**A map is changed by its data, then through one door** (rules M8, M9). A command computes the
answer to a fault and writes it beside the data. One command then makes again whatever comes from
the data, and another proves that nothing is stale. Never edit a region's ground or a picture
directly.

## Steps

What each step reads, writes and checks: [`references/process.md`](references/process.md). Step 0 is
the **brief**. GATE: it has no fault, and every side of every region names what it ends on.

1. **The world in broad shapes.** Order the regions, say what closes each side of the world, draw
   the barriers and name one or two ways through each. GATE: every pair of regions that touch has a
   barrier and a way through; no window of 300 m sees four regions. Then compose each region in
   **rooms** ([`references/rules-rooms.md`](references/rules-rooms.md), `[drawn, not walked]`).
   GATE: no cell of 128 m a player enters is without a purpose; no dead end that pays nothing.
2. **A region laid beside its neighbors.** Its outline in meters, each side ending on a water or a
   ground that exists. GATE: its land is the size asked; no run of its outline is straight; it takes
   no ground an earlier or frozen region holds.
3. **The relief as structure.** One reason, the rock and the lie of its beds, the levels with their
   causes, the plateaus, the ways up. GATE: the open-ground measure, every plateau climbed, heights
   that differ, each with its cause ([`references/rules.md`](references/rules.md)); every wall in a
   named rock.
4. **The water.** Springs, rivers, lakes from the relief and the biome's wetness. GATE: no river
   climbs, every lake is level, every river ends somewhere. Carry the bank section and freeboard
   into terrain generation. Run [W14](references/rules-water.md#screen-before-generation) first.
   Check the final grid against [W12](references/rules-water.md#ordinary-bank-contact) and
   [W13](references/rules-water.md#lake-rim-support). Then the **ways back up**: read each wall,
   give a passage where a cause lies. GATE: [R27](references/rules-rock.md) holds, or each place
   that breaks it is said.
5. **The ways.** Roads and paths between the places, each crossing an edge by a ramp. GATE: the way
   in reaches both grounds, each kind of way holds its slope and both sides of each ford pass
   [W11](references/rules-water.md#ford-approaches) before the pictures and terrain are made.
6. **The places.** The town's plot, what the region must hold, the points of interest, each with an
   id, a kind and its reason. GATE: every place asked stands on land, out of water; the town's plot
   is level.
7. **Resources and zones.** Rare resources in corners; the zones with no enemy. GATE: both pass
   their checks. The enemies' own zones are not carried yet.
8. **The checks**, all of them, on the region alone
   ([`references/checks.md`](references/checks.md)). GATE: no fault, and the frozen regions
   unchanged to the byte.
9. **The pictures.** The region at a meter a pixel, the world at two, in each language
   ([`references/pictures.md`](references/pictures.md)). GATE: a person reads which level is the
   higher without the legend, and judges the picture against the brief. Unattended, write the sheet,
   then stop and report the pictures as awaiting that look: nothing is frozen.
10. **The sheet.** Written from the data and the check's own list. GATE: every level has its cause
    and its way up, every place its reason.
11. **The hand-over.** Export the layers, freeze the region when it goes into use
    ([`references/layers.md`](references/layers.md),
    [`references/growing.md`](references/growing.md)). GATE: every thing the game will place has an
    id in the layers.

Tune on one region at two or four meters a pixel, then draw it once. Costs:
[`references/standalone.md`](references/standalone.md#costs).

## Quality gates

The steps hold what is measured. By eye:

- blocks and steps: a crisp edge, a flat top, a tone a level; never a lump, a rim or a worm;
- no straight shore, no straight border, no river like a ruler;
- from the picture alone, a person says which level is higher and where he would climb it.

## Common mistakes

| Mistake                                     | What it looks like                                 | Fix                                                             |
| ------------------------------------------- | -------------------------------------------------- | --------------------------------------------------------------- |
| Relief added as mounds and ridges           | lumps under the earth, craters, worms along rivers | write the region's reason and its levels first, then outlines   |
| Every block at one height                   | a region of one terrace, however many blocks       | a cause for each height: beds, throws, terraces                 |
| A plateau with a smooth outline             | a potato                                           | a polygon with corners; the model adds lobes, teeth, gullies    |
| Coves and stacks dealt by a noise           | a coast of bites, none with a reason               | a soft bed, a joint, a head; or straight wall                   |
| A river written with five points            | a ruler                                            | a meander every 80 to 100 m, in the low between plateaus        |
| Great places far apart with nothing between | a large world that feels empty                     | a purpose a cell (N4), rooms and doors (N1), ways in loops (N5) |

## Handoffs

- **Receives from the project's design:** the regions, their order, level ranges, what a region must
  hold, the numbers of towns and resources.
- **Delivers to scenario-unreal-world-building** `[stage 2, not built]`: a region's layers as the
  inputs of the terrain and of the PCG rules; ids for everything placed.
- **Delivers to scenario-unreal-cliffs**: the ground, the rock's name, the lie of its beds and
  joints, the waters, the forms asked with their cause, the ways back up. It reads which forms are
  allowed, then makes and lays the wall. It gives back the forms refused, with what they lack.
- **Delivers to scenario-unreal-water**: courses, the bed's levels, lakes, falls and their cause,
  flow, springs. It says how water looks, moves and freezes, writes `reaches.json`, sends back what
  cannot be.
- **Delivers to scenario-unreal-vegetation**: heights, ways, the snow line, where each wood, field
  and soil lies and why, the history of each patch, who is next to whom. It makes the ground and
  plants.
- **Delivers to scenario-unreal-sites and scenario-unreal-buildings** `[stage 2, not built]`: a
  town's plot (its box, its level, the side of each gate) and the plots that carry a building, in
  the layer of the places.

## References

| Decision                                                                                                                            | Read                                                                                                  |
| ----------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| Write a brief, or read its faults                                                                                                   | [`brief.md`](references/brief.md)                                                                     |
| Follow a step: what it reads, writes, checks, its traps; a plot under 500 m                                                         | [`process.md`](references/process.md)                                                                 |
| Method, relief as a whole, heights (M, R1 to R12, H)                                                                                | [`rules.md`](references/rules.md)                                                                     |
| Compose a large world: rooms, sight, loops, no empty cell, mouths, far haze (N1 to N9)                                              | [`rules-rooms.md`](references/rules-rooms.md)                                                         |
| Landforms one by one: tall walls, pockets, massifs, shelves, faults, families of lines without a comb (R13 to R24)                  | [`rules-forms.md`](references/rules-forms.md); an [open fault](assets/sample/open_fault.json) for R20 |
| The rock: beds, joints, forms with a cause, ways back up a wall (R25 to R27)                                                        | [`rules-rock.md`](references/rules-rock.md)                                                           |
| Water (W1 to W16), coast and borders (C1 to C10)                                                                                    | [`rules-water.md`](references/rules-water.md); [test inputs](assets/sample/water.json)                |
| Places (P), views (S), pictures (I), growth (G), open questions                                                                     | [`rules-places.md`](references/rules-places.md); [cave mouths P13](references/caves.md)               |
| Find a rule by its letter                                                                                                           | [index](references/rules-water-places.md)                                                             |
| Turn a region's data into heights, land, water and grounds                                                                          | [`model.md`](references/model.md)                                                                     |
| A layer's specification; who owns a point, woods, fog                                                                               | [`layers.md`](references/layers.md)                                                                   |
| Turn a drawn relief into terrain tiles; erosion, shelves, edges of tiles, costs                                                     | [`drawn-ground.md`](references/drawn-ground.md)                                                       |
| Judge laid terrain tiles: bare ground, plates, exposure                                                                             | [`laid-tiles.md`](references/laid-tiles.md)                                                           |
| **The ground stretched into a curtain at the top of a cliff, a hole with no ground**; in the engine: openings, sweeps, memory, cost | [`ground-engine.md`](references/ground-engine.md)                                                     |
| A check, its number, the open-ground measure, features across tiles                                                                 | [`checks.md`](references/checks.md)                                                                   |
| The painter, heights on a picture, names and languages, the legend                                                                  | [`pictures.md`](references/pictures.md)                                                               |
| States, freezing, adding or remaking a region, placing by id                                                                        | [`growing.md`](references/growing.md)                                                                 |
| Write the tool, prove an edit, join a land border                                                                                   | [`standalone.md`](references/standalone.md)                                                           |
