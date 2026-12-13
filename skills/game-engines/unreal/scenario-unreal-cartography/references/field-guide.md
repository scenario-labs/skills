# Field guide for an authored world

## Design principles

- **The map is data, never a picture.** A picture is drawn from the files. A picture is never read
  back to deduce the map, and an image model decides nothing: asked to add an area, it reinvents the
  whole map.
- **A world starts as a brief, and nobody chooses a detail.** Regions, biomes, sizes, broad shapes,
  neighbors, level ranges and constraints go in ([`references/brief.md`](brief.md)). A choice no
  rule makes is a missing rule: add it to the rules, never settle it in a session.
- **Relief is the land's structure, never a bump laid where there was room.** One geological reason
  for the whole region, then levels in meters, each plateau's height with its own stated cause, then
  outlines. No key lays a hill, a ridge or a bank beside a river.
- **Bold.** A region has high tables with sheer faces, as high over their ground as the place asks.
  A model that averages heights, softens edges and pulls everything toward the sea is timid: find
  what shrinks a height and remove it.
- **Every height is written once, in meters above the sea, in the data.** The picture writes it on
  every level and gives a level its tone; the check holds heights together; the engine reads the
  same numbers.
- **Water lies in the low and never climbs.** Where a river runs follows from the relief and the
  biome; how many rivers a region has is never a parameter.
- **Everything is anchored in the world's meters and seeded by region.** A region draws the same
  whatever the frame, the scale and its neighbors, so a shore is the same on three pictures and the
  cost of one region does not grow with the world.
- **A rule is measured, and the number is a floor.** A check counts each rule and fails when one
  breaks. A refused relief of mounds measured better than the accepted one: the picture, then the
  region walked at the player's height, are the judge.
- **A region has a state, and a region in use is frozen.** Its files and its ground do not move when
  a neighbor is added or remade; a check proves it at every run.
- **Everything the game places is placed by an id of the map's data, never by a coordinate written
  elsewhere.** It is the rule that lets a layout be remade without remaking the game.
- **A reason for every landform and every place.** Each region has a sheet that says why each thing
  lies where it does. A thing with no reason is removed, not explained afterwards.

## Establish first

| Input                                                                                                            | Changes                                              | Default when silent                                |
| ---------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------- |
| The frame: what `[0, 0]` is, the engine's grid                                                                   | every point, the hand-over                           | ask; meters, east and north, the sea at 0          |
| Regions: how many, in what order they open                                                                       | who owns a ground, who is entered from whom          | ask; one region                                    |
| For each: biome, size, level range, broad shape                                                                  | relief, water, grounds, the check's size             | ask; never invent a biome the project cannot make  |
| What borders each side                                                                                           | coast, arm of the sea, land border, a closing face   | ask; a side nobody names is open sea               |
| The project's numbers (a town's plot, how far two towns stand apart, what a region must hold, a resource corner) | the places and their checks                          | read from the project's rules, never guess         |
| The player: eye height, pace, what he can climb                                                                  | the open-ground measure, the slope a way is drawn at | read from the game's character                     |
| States: what is in use or in production                                                                          | what may move                                        | every region a draft                               |
| Languages of the pictures                                                                                        | the names' data                                      | use the project's languages, defaulting to English |

Unattended, never wait: take the task's words, then the default, and show the brief back with what
was assumed.

## The files

- **The brief** of a world: its frame, what closes it, its regions with their states
  ([`references/brief.md`](brief.md)).
- **What the regions share**: their order, what closes the world, the arms of the sea, the ways
  through between two regions, the numbers of the checks.
- **A region's data**, four files: its frame and what it must hold; its ground (outline, relief,
  water, countries); what stands on it (town, ways, woods, places, resource corners); its names in
  each language.
- **A region's sheet**: the one reason of its relief, its levels with their causes and how each is
  climbed, what a player sees from each, why each place lies there.
- **The layers**: what the engine reads, one folder a region ([`references/layers.md`](layers.md)).

**A map is changed by its data, then through one door** (rules M8, M9). A fault a check finds is
mended by a command that computes the answer and writes it beside the data; whatever is made from
the data (check, pictures in each language, layers, the worlds' pictures, the sheet) is made again
by one command, which a second one proves in a second. A session that edits a region's ground, a
place file or a picture directly has left the map's sources behind: the next person who asks for the
world's map is shown the day before.

The first project's tool has nine commands, each on files alone, none with the engine open:

| Command  | Does                                                                                                                                                       | Writes                                                                          |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| `brief`  | validates a brief, with no other file open                                                                                                                 | nothing                                                                         |
| `check`  | the brief, the brief against the layout, each region's rules, the frozen regions                                                                           | its report; on demand the open-ground picture                                   |
| `draw`   | a region's picture, or every region's then the world's, in the project languages or a requested subset                                                     | pictures; the grounds it keeps                                                  |
| `states` | lists the regions with their states and what each is held to                                                                                               | nothing                                                                         |
| `freeze` | freezes a region in use or in production                                                                                                                   | `frozen.json` beside its data                                                   |
| `export` | the layers of one region, at a cell                                                                                                                        | one folder a region                                                             |
| `mend`   | computes the outlines of a stepped massif whose shelves exceed the rule, the river heads without a cause, then the safe routes around steep ford banks     | `shelves.json`, `sources.json`, `fords.json` beside the data                    |
| `change` | the one door after a change of a map's data: mend, check, pictures in each language, layers, the worlds' pictures; only what is stale; what each part cost | the pictures; `level.json` beside the data (which data each part was made from) |
| `stale`  | lists what was made from other data than the maps' as they stand; fails when there is any                                                                  | nothing                                                                         |

The tool that writes the engine's terrain from the map has the same shape: `site` computes where a
settlement the generated ground does not hold is to stand (`sited.json` beside the map's data), as
its `mend` computes the way out of a hollow no walker leaves and its `grade` the length a way's bed
is graded over where the generated ground gives a walker a step (`graded.json`).

## Steps

Each step says what it reads, what it writes and its check in [`references/process.md`](process.md).
Step 0 comes first: **Brief**. GATE: the brief has no fault, and every side of every region names
what it ends on.

1. **The world in broad shapes.** Order the regions, say what closes each side of the world, draw
   the barriers between regions and name one or two ways through each. GATE: every pair of regions
   that touch has a barrier and a way through; no window of 300 m sees four regions.
2. **A region laid beside its neighbors.** Its outline in meters, each side ending on a water or a
   ground that exists. GATE: its land is the size asked; no run of its outline is straight; it takes
   no ground an earlier or frozen region holds.
3. **The relief as structure.** One reason, the levels with their causes, the plateaus, the ways up.
   GATE: the open-ground measure, every plateau climbed, heights that differ and each with its cause
   ([`references/rules.md`](rules.md)).
4. **The water.** Springs, rivers, lakes from the relief and the biome's wetness. GATE: no river
   climbs, every lake is level, every river ends somewhere. Carry the bank section and freeboard
   into terrain generation. Run [W14](rules-water.md#screen-before-generation) first. Check the
   final grid against [W12](rules-water.md#ordinary-bank-contact) and
   [W13](rules-water.md#lake-rim-support).
5. **The ways.** Roads and paths between the places, each crossing an edge by a ramp. GATE: the way
   in reaches both grounds, each kind of way holds its slope and both sides of each ford pass
   [W11](rules-water.md#ford-approaches) before the pictures and terrain are made.
6. **The places.** The town's plot, what the region must hold, the points of interest, each with an
   id, a kind and its reason. GATE: every place asked stands on land, out of water; the town's plot
   is level.
7. **Resources and zones.** Rare resources in corners; the zones with no enemy. GATE: the corners
   and the zones with no enemy. The enemies' own zones, with their levels, are not carried by the
   model yet ([`references/layers.md`](layers.md)).
8. **The checks**, all of them, on the region alone ([`references/checks.md`](checks.md)). GATE: no
   fault, and the frozen regions unchanged.
9. **The pictures.** The region at a meter a pixel, the world at two, in each language
   ([`references/pictures.md`](pictures.md)). GATE: a person reads which level is the higher without
   the legend, and judges the picture against the words of the brief.
10. **The sheet.** Written from the data and the check's own list. GATE: every level has its cause
    and its way up, every place its reason.
11. **The hand-over.** Export the layers, freeze the region when it goes into use
    ([`references/layers.md`](layers.md), [`references/growing.md`](growing.md)). GATE: every thing
    the game will place has an id in the layers.

Tune on one region at a coarse scale (two or four meters a pixel), then draw it once.

## Numbers

Measured on one machine, on regions of 1.7 to 4 km2: orders of magnitude.

| Value                                                                 | Measured                                                            |
| --------------------------------------------------------------------- | ------------------------------------------------------------------- |
| A region's check, model read at 4 m a cell                            | about 1 s                                                           |
| The check of five regions, with their causes, zones and frozen sums   | about 10 s                                                          |
| A region's ground drawn at 1 m a pixel                                | 22 to 71 s, then kept under a key                                   |
| A picture over a kept ground (names, signs, legend, another language) | a few seconds                                                       |
| The world's picture at 2 m a pixel, grounds kept                      | 11 to 16 s                                                          |
| A trial picture at 2 m a pixel                                        | about 20 s                                                          |
| A region's layers exported at 4 m                                     | a few seconds; thirteen files and a manifest, 91 KB for 1 km2       |
| Every picture of five regions after an edit of the model              | about 3 min                                                         |
| Share of a region's ground in a large flat zone                       | 5% at most; 1.5 to 4.9% on five regions; 1.0 and 3.3% on the sample |
| A marsh, before and after its relief became structure                 | 67.5% then 3.0%                                                     |
| A high table of reference                                             | 300 m by 195 m, 32 m over its ground, one ramp of 112 m             |

## Quality gates

Measurable:

- the brief and the layout agree, and the brief has no fault;
- every check of [`references/checks.md`](checks.md) passes on each region;
- every frozen region's files are the same to the byte and its ground has not moved;
- every picture is drawn in every language asked, or the texts that lack are listed.

Visual:

- blocks and steps: a crisp edge, a flat top, a tone a level; never a lump, a rim or a worm;
- which of two levels is the higher reads without a number;
- no straight shore, no straight border, no river like a ruler;
- from the picture alone, a person can say where he would climb each plateau.

## Common mistakes

| Mistake                                   | What it looks like                                       | Fix                                                             |
| ----------------------------------------- | -------------------------------------------------------- | --------------------------------------------------------------- |
| Relief added as mounds and ridges         | "parasites under the earth", craters, worms along rivers | write the region's reason and its levels first, then outlines   |
| Heights blended from points               | a gentle slope where a step was meant                    | the low ground alone is blended; a step is a plateau            |
| Every block at one height                 | a region of one terrace, however many blocks             | a cause for each height: beds, throws, terraces                 |
| Fifteen tops of fifteen unrelated heights | noise, no level reads                                    | heights in families, each family one cause                      |
| A plateau with a smooth outline           | a potato                                                 | a polygon with corners; the model adds lobes, teeth, gullies    |
| A river written with five points          | a ruler                                                  | a meander every 80 to 100 m, in the low between plateaus        |
| A river counted, not reasoned             | too many or too few, some on ridges                      | say where water appears; the count follows                      |
| A straight side hidden by noise           | a straight strip on the world's picture                  | measure the outline itself; move a point                        |
| A table laid before the bench under it    | a road at twice its slope                                | lay a plateau after the lower ones it stands on                 |
| A plateau against a town's plot           | the plot lifted and tilted                               | 40 m between a plot and another level's edge                    |
| A plan's layer kept beside the built game | things drawn where none stand                            | what is built is read from the game; the plan's file is removed |
| A second rule for where a thing stands    | one check proves what the other refuses                  | one rule, the game's, called by the map                         |
