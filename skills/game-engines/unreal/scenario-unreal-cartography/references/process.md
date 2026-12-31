# The process, in its order

Eleven steps after the brief. Each says what it reads, what it writes, its check and the traps met
there. Find [M, R and H](rules.md) ([R13 to R24](rules-forms.md), [R25 to R27](rules-rock.md)),
[W and C](rules-water.md) and [P, S, I and G](rules-places.md) by their rule numbers. See the checks
in [`checks.md`](checks.md). The file names are the sample's
([`../assets/sample/world/`](../assets/sample/world/): `<world>` is its folder `sample/`, a region
its folder `terrace_coast/` or `back_country/`): a project keeps them or says its own in its side of
the skill.

A step is not finished by its check passing. It is finished when its picture, drawn at a coarse
scale, is judged against the words of the brief. Unattended, an agent judges the coarse pictures to
go on. The gate of step 9 stays open: report the pictures as awaiting a person's look.

## A small plot, under some 500 m

One place to dress, no world round it. Take the brief in a few lines, then steps 3 to 6 (relief,
water, ways, places), 8 (checks), 10 (the sheet of reasons) and 11 (the hand-over). Leave 1, 2, 7, 9
and 12: no neighbors, names, languages, printed pictures or freezing; one shaded picture from above
is enough. Never run as one road: put together from what a trial plot needed. And:

- 1 m a cell or finer, in a grid of a size the engine's landscape takes.
- Relief 600 m past the plot and as far as one sees, so that its brook has a source and its sky a
  line.
- Water enters by one edge and leaves by another, with its flow; springs and patches are written too
  ([`layers.md`](layers.md), "Water" and "Patches").
- No closed hollow (R14), a way back up each wall one can fall from, over the height R27 counts from
  (R27 says which ask for nothing).
- Step 8 without the lines that ask for a region. Of [`checks.md`](checks.md) leave out parts 2 and
  4 and, in part 3, Size, Four regions, Town, Way in, Off the story, Resource corners and The
  junction (C). One whose thing the brief asks for stays: a town that was asked is checked. The rest
  holds. Name in the report what was left out.

**A plot cut from a larger map adds what the map could not draw.** A map drawn for a region has an
error of a few meters; at its scale a river is a ruler, a face a ramp, a brow one line. Seen at a
man's height each is false. So the cut adds, **inside the map's own error and never past it**, by
rules in one file, with a seed.

- **The river** is found again at the bottom of its trough, then wanders: width 4 times the root of
  the flow in m3/s, a bend every 10 to 14 widths (K); less where it is steep, in rock or in a
  crushed zone, and say so: such a river is truly straighter. Dig the new bed and fill the old line,
  or the ground keeps two.
- **A face** breaks along the joints of its rock, read from the rock's own file: great masses 12 to
  34 m wide well out or well in (C), then small blocks, far weaker. Even blocks read as paving.
  Steep earth is no rock: begin at a slope of about 1 (C).
- **A gully** opens at one great joint in three (C), **a heap** lies at its foot, at rest, larger
  under the gully.
- **A brow and a terrace** follow the masses under them: never one line, never one height.
- **The ways keep what they had**: rock fades out 7 m to 2 m from a way (O), or the way's own
  leveling digs a trap beside it.
- **A threshold is said by the work, never guessed from the way** (measured offline). A way worn on
  open ground takes the mean of the ground round it. Where it arrives at a quay or a bridge, that
  mean reads the pit under the deck, which nobody sees: the arrival was dug 19 cm down where a
  margin of 6 had been allowed by eye. Order: ways first, then each work gives its edge, its heading
  and its level, and the land is cut and raised to 2 cm under it, 1.5 m out, and goes back to its
  own over as much. No margin anywhere for what the way will take. A house levels its own foot, a
  paving is cut to its slabs: the same rule.
- **Hollows** are mended last, by a body that goes in as the player and must come out a little
  weaker: filled when small, else a ramp (O).

Check: how far each point went from the map (the most, the middle, the share past the error), the
river's farthest from the map's line, the walk with no hollow, and both grounds shaded side by side.
A plot made so in two countries by two files, with no line of code between them, held (O).

## 0. The brief

- **Reads:** the task's words, the project's design and its rules.
- **Writes:** `<world>/brief.json` ([`brief.md`](brief.md)).
- **Check:** the brief's own validation: no fault.
- **Trap:** a detail chosen here in meters. A brief says what, never where.

## 1. The world in broad shapes

- **Reads:** the brief.
- **Writes:** `<world>/index.json`: `maps.list` (the regions' maps in the order they were opened);
  `closure` (what closes the world: the foot of a mountain as a line whose points carry the height
  of the ground it rises from; `fog`, the banks of mist over the ground that waits, each a point, a
  spread and what it leads toward); `arms.list` (the arms of the sea, each a middle line that is
  never straight); `passages.list` (the ways through between two regions, each a short line from the
  earlier region's ground to the later one's); `rules` (the numbers of the checks); `frame` and
  `"model": "overview"` (the world's own picture: its box, its scale). Beside the worlds,
  `atlas.json` names the reference world of the folder.
- **Check:** brief and index list the same regions in the same order; every way through a border
  names exists between those two regions.
- **Traps:** a world's first plan is not at the scale of what is built: keep its shapes, never its
  measures. An arm has no shape of its own beyond its middle line and its colors: its shores are the
  regions' outlines.

## 2. A region laid beside its neighbors

- **Reads:** the index; the outlines of the regions that stand.
- **Writes:** the region's `index.json` (`"model": "draft"`: drawn from its data; `region`: its id,
  its name, its level range; `frame.box`: what its picture shows; `holds`: what it must hold) and
  the `land` of its `shape.json`: an outline as a closed line of points, the warp's two wavelengths,
  coves, capes, islets, islands; calm spots where a bridge or a causeway lands.
- **Check:** the land's area is the size asked; no run of the outline is straight (C1); no window
  sees four regions (C4); it took no ground of an earlier or frozen region.
- **Traps:** an outline drawn inside an earlier region makes the land border, and the earlier region
  keeps the ground. A strand needs its cove's own warp: a beach set at a fixed point lands in the
  water once the outline is warped.

## 3. The relief as structure

- **Reads:** the region's biome and broad shape; its outline; the heights of its neighbors along a
  land border.
- **Writes:** `shape.json`, `relief`: `reason` (the one reason, in a few sentences); `levels` (the
  low ground: a few points, each `[east, north, height, reach]`); `plateaus`, the lower first, each
  with `id`, `top_m`, `cause`, `outline`, and where it applies `low_m` and `dips_to` (a tilted
  block), `sunk` (a basin: it lowers the ground), `stack` (a rock no way climbs, said so), `from` (a
  neighbor's ground carried on), `ramps`; `mounts` (a summit: center, half sizes, height over what
  it stands on); fissures. And `countries`: each country of the region (S1) with its seeds, its
  shares of heath, rock and wood, and its colors for the painter. Every key with its shape and its
  unit: [`model.md`](model.md).
- **Check:** the open-ground measure (R10); every plateau has a way up (R7); the heights differ and
  each has its cause (R4); a face is drawn only where the ground drops; no land under the sea.
- **The rock** (R25): name it in each country, with the dip of its beds, the heights of the weak
  ones and the headings of its joints, before any edge is drawn. A cove, a stack or an arch is
  written with its cause, or not at all (R26). Once the waters are in, find the ways back up each
  wall (R27): [`rules-rock.md`](rules-rock.md).
- **How:** write the reason first; then the list of heights with the cause of each (a bed gives one
  height to all its remnants; a fault adds its throw; a terrace has its river's or its sea's level);
  only then the outlines. Run the check with its open-ground picture: where the red dots lie the
  level is too wide; cut it by a channel or stand a table on it, for the reason the region gives.
- **Traps:** every one of [`rules.md`](rules.md) R3, R5, R6, R8, R12: the potato, the noise of
  heights, the timid model, the tilted block that touches at one corner, the table laid before its
  bench. A gully drawn from a noise's contour makes a moat inside a block: a gully runs in from the
  face, square to it, and ends. A dark ground hides its relief: the tone by height and the faces'
  dark band carry it there, not the shading.

## 4. The water

- **Reads:** the relief; the biome's wetness, in the sheet's words.
- **Writes:** `shape.json`, `water`: `reason` (where water appears in this region and why);
  `rivers`, each with its `cause`, its width and its line from the source down (and `goes_on_in` or
  `falls_to_sea` where it applies); `lakes` as lobes with their isles and, where a river reaches or
  leaves one, `level_m`; pools.
- **Check:** no river climbs (W1); every river ends (W2); every lake is level (W5); no river through
  a field or a town's plot (W7).
- **How:** from the relief, list where water must appear (W3): the foot of each bed that holds rain,
  each valley between two benches, each basin. Then draw the rivers that those sources give, each in
  the low, with a meander every 80 to 100 m. The count is what results. Say it in the sheet: how
  many, and why.
- **Traps:** W4 (valley floors at one height; a floor that goes down opens the view, so run the
  open-ground measure again after the water), W6 (the ruler; the ford's swath). A river that goes on
  next door does not end in the sea. A torrent must not dig under the lake it feeds.

## 5. The ways

- **Reads:** the relief, the water, the places to link, the ways through of the index.
- **Writes:** `places.json`, `ways`: each with an `id`, a kind (road, path) and its line.
- **Check:** the way in reaches both grounds; over 40 m of its course a road and a path hold the
  slope their kind is drawn at (H4); each plateau a way reaches is entered by a ramp. On the
  generated ground every way is walked at the real cell: its step and its grade (P10), and a way
  over its step has its bed graded by the tool, never its line moved by hand.
- **Traps:** P8 (a way along an edge inside a ramp's reach). A ramp follows its own way: a straight
  band square to the edge ends in a cliff where the way turns. A high table over a low ground needs
  a longer ramp than the default. A summit path drawn straight up is twice too steep: it winds.

## 6. The places

- **Reads:** what the region must hold (the brief), the relief, the ways.
- **Writes:** `places.json`: `woods` (blobs, clearings, a reach along named rivers); the town (its
  plot, its ring, its gates); `key_places` (what the region must hold, each by its kind, with its
  point); `signs` (the points of interest: an id, a kind, a point); on each place and sign,
  `stands_on`, the id of the block meant to hold it, or `low`; fields (four corners each); the
  thread of the story as the order of its places; the zones with no enemy (`zones.no_enemy`: an id,
  the place it rings, a radius, a name).
- **Check:** every place asked is there, on land, out of water, and each place and sign stands on
  its `stands_on` (P3); the town's plot is level, of the size asked, away from the last town (P1);
  what is off the story is off its thread (P4); each zone with no enemy the brief asks stands round
  its place (P6).
- **Traps:** a plateau too near a plot lifts it (R12). A town written on a block too high over the
  crossing its road comes from: the road needs the run of its climb (P1). A place written without an
  id cannot be placed by the game: give the id here, not at the hand-over.

## 7. Resources and enemies' zones

- **Reads:** the places, the relief, the project's rules for resources.
- **Writes:** `places.json`, `harvest.corners`: an id, a resource, two to four spots. Not carried by
  the model: the enemies' zones ([`layers.md`](layers.md)).
- **Check:** each spot on land; the step between two spots; the distance to the town's plot (P5).
- **Trap:** a resource named by its matter before the region's own pass. A draft names a tier (the
  tier's ore, wood, fiber); which matter is the region's pass.

## 8. The checks

- **Reads:** everything above, the model at 4 m a cell; the frozen regions' sums.
- **Writes:** nothing but its report, and on demand the open-ground picture.
- **Check:** every line of [`checks.md`](checks.md), or for a small plot those its section above
  keeps; the frozen regions unchanged ([`growing.md`](growing.md)).
- **Trap:** fixing a check by a number. Each fault found on the first project was fixed in the data
  or in the model, at its cause: the paths wind, a piedmont bench carries the pass road down, the
  earlier region's edge is carried on to the border.
- **Trap:** fixing a fault by a coordinate. A fault whose answer can be measured is mended by the
  tool's own command, which writes the answer beside the data (rules M8, W8, P9): a head moved by a
  typed point, a settlement by a typed offset, are right for one relief and silent at the next.

## 9. The pictures

- **Reads:** the data.
- **Writes:** `names.json`, one for the region and one for the world: every label and every line of
  the legend, in each language ([`pictures.md`](pictures.md)); then one picture a region at a meter
  a pixel, the world's at two, one set a language; the region's ground kept under its key
  ([`pictures.md`](pictures.md)).
- **Check:** a map whose names lack the language asked is not drawn. Then the eye: blocks and steps,
  a crisp edge, a flat top, a tone a level; which level is the higher; where each block is climbed.
- **Trap:** the key of a ground reads the script that makes it: an edit of the model draws every
  ground again. Tune one region at two meters a pixel in a trial folder, then draw it once.

## 10. The sheet

- **Reads:** the data, the check's own list of the levels (each block with its height above the sea,
  its area and how it is climbed).
- **Writes:** one sheet a region, a Markdown file beside the world's documents (the sample's:
  [`../assets/sample/world/terrace_coast.md`](../assets/sample/world/terrace_coast.md)): where it
  lies and what each side ends on, with why; its countries; the one reason of its relief; its levels
  in a table (height, cause, what stands at it, how it is climbed); what the levels cut and what a
  player sees from each; its water and why; what it holds and why there; its resources; what is a
  proposal.
- **Check:** every level of the data is in the table with its cause; every place has its reason.
- **Trap:** a sheet written before the check. The list of the levels is copied from the check, never
  typed.

## 11. The hand-over

- **Reads:** the region's data, the model at the cell asked.
- **Writes:** the layers of the region, one folder, with a manifest that sums each file
  ([`layers.md`](layers.md)); and, when the region goes into use, its frozen sums beside its data
  ([`growing.md`](growing.md)).
- **Check:** every layer named by the manifest is there with its sum; everything the game will place
  has an id.
- **Not built:** the engine reading the layers `[stage 2]`. Until then the hand-over is by hand: a
  block becomes a tableland of the terrain's own data, its outline moved to the place's frame, its
  rise the block's top less the ground it stands on, a breach for each ramp.

## 12. A change, afterwards: the one door

A map that has been drawn, handed over or frozen changes the same way it was made, and by no other
(rule M9).

- **Reads:** the map's data as they were just edited (its four files), and beside them what the tool
  computed (the river heads, the settlements' sites) and the record of what was made from which
  data.
- **Runs, in order, each part in a process of its own and timed:** the mends the tool computes (M8);
  the check in every world that holds the map; its picture in each language; its layers; then, once
  for all the maps changed, the picture of each world that holds one. A part made from the data as
  they stand is not made again.
- **Writes:** the pictures; beside the data, the record (which data each part was made from). The
  sheet is a writer's: it is read against the check's lines, corrected, and said level.
- **Check:** the command that lists what is stale says nothing and succeeds. It reads sums, no
  model: a second. It is what a commit of a map's data runs.
- **Trap:** a trial that passes is not a change that is finished. Three times a change was proved on
  a generated ground, in a trial folder, and the data alone were committed: the pictures, the sheets
  and the layers stayed the day before's, and nothing said so.
- **Trap:** the generated ground a mend is measured on must come from the present data and the
  present generator. A ground kept from an earlier build holds faults since fixed at their cause:
  measured there, a hamlet the generator now clears was sited 34 m away for 416 m2 of rock that no
  longer exist.
