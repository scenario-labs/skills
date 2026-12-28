# The checks

Four families, run in this order by one command, on files alone (no engine, no picture): the brief,
the brief against the layout, each region's rules, the frozen regions. A check prints what it
measured even when it passes, so that a sheet copies numbers and never types them; it exits with a
fault when one breaks, and each fault is one sentence that names the thing and the number.

Numbers marked _project_ come from the world's own rules (the `rules` of
[`../assets/sample/world/sample/index.json`](../assets/sample/world/sample/index.json)): a project
sets them, the skill does not. A check is a floor, never the judge ([`rules.md`](rules.md), M4).

Cost on the first project: the model is read at 4 m a cell; one region about a second, five regions
of 1.7 to 4 km2 with their causes, zones and frozen sums about ten seconds.

## 1. The brief

Its form, with no other file open: [`brief.md`](brief.md), "Validation".

## 2. The brief against the layout

Fails by name when: the world's folder and the brief's world differ; the brief's regions are not the
maps the world lists, in their order; a region's level range, what it must hold, its size or its
town's plot differ between the two; a way through a border names does not exist between those two
regions; a region in use or in production is not frozen, or a frozen one is a draft or a proposal.

## 3. A region's rules

| Check                                 | Fails when                                                                                                                                                                                                                                                                                                                                    | Number                                                                                                                                                                                                                              | Rule                                           |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| Size                                  | the region's own land is outside what is asked                                                                                                                                                                                                                                                                                                | the brief's `size_km2`                                                                                                                                                                                                              |                                                |
| Straight shore                        | a run of the outline, as written, stays within 15 m of a straight line                                                                                                                                                                                                                                                                        | 300 m at most                                                                                                                                                                                                                       | C1                                             |
| Four regions                          | one window sees four regions                                                                                                                                                                                                                                                                                                                  | 300 m                                                                                                                                                                                                                               | C4                                             |
| Town                                  | more or fewer than one; its plot under the size asked, off the land, crossed by water; its ring out of its plot; too near the last region's town                                                                                                                                                                                              | 300 m, 1200 m _project_                                                                                                                                                                                                             | P1                                             |
| Way in                                | the brief names a `way_in` and the layout has no way from that region, or one that does not reach both grounds. `null` asks nothing                                                                                                                                                                                                           | within 40 m                                                                                                                                                                                                                         | P2                                             |
| Places                                | a place the region must hold is missing, off the land or in water; a place or a sign stands on another block than its `stands_on`, or off that block's height there                                                                                                                                                                           | prints the block and the height under each; within 3 m, none for `low` _project_                                                                                                                                                    | P3                                             |
| Off the story                         | a place for a prepared group stands near the story's line                                                                                                                                                                                                                                                                                     | 150 m at least _project_                                                                                                                                                                                                            | P4                                             |
| Resource corners                      | a spot off the land or near the town's plot; two spots too near or too far                                                                                                                                                                                                                                                                    | 400 m; 50 to 100 m _project_                                                                                                                                                                                                        | P5                                             |
| A river ends                          | its last point is neither the sea, a lake nor another river                                                                                                                                                                                                                                                                                   | within 40 m                                                                                                                                                                                                                         | W2                                             |
| A river and a field                   | a river runs through a field                                                                                                                                                                                                                                                                                                                  |                                                                                                                                                                                                                                     | W7                                             |
| Every plateau is climbed              | a plateau has no ramp, no way across its edge, no breach, no gentle side, and is not said a rock no one climbs                                                                                                                                                                                                                                |                                                                                                                                                                                                                                     | R7                                             |
| Open ground                           | too much of the region's ground lies in a large flat zone                                                                                                                                                                                                                                                                                     | 5% of its points at most                                                                                                                                                                                                            | R10                                            |
| Tall faces (on the generated terrain) | a face no row of rock pieces covers: what the ground climbs within 4 m on the plan                                                                                                                                                                                                                                                            | a tier and a half of the region's rock, on 10 m of a block's wall or more; the coast's cliff, a river's gorge and a massif are said apart                                                                                           | R13                                            |
| Coastal face cover, before placement  | Within the shore band, separate by owner at the seed, verify disjoint and exhaustive masks, report peak rise and count steep dry samples eligible for a cliff rule. Trace outward from the terrain normal against seated pieces, using each drawn width both for the seat and for the piece. Count the first hits of short risers separately. | Compare the calibrated rock box and its full extent with the same seats. Where the two disagree, confirm by tracing placed rock before tuning. Exclude tile margins that lack neighbor seats. A good rise alone cannot prove cover. | R13                                            |
| Pockets (on the generated terrain)    | ground a walker reaches from the ways and cannot leave: a drop is one-way, a climb holds to the game's own walker                                                                                                                                                                                                                             | each pocket over a least area with a lip higher than a step; the ground no walker reaches is said apart, no fault                                                                                                                   | R14                                            |
| A river never climbs                  | its bed rises along its course                                                                                                                                                                                                                                                                                                                | 1.5 m at most                                                                                                                                                                                                                       | W1                                             |
| A lake is level                       | its water stands at several heights                                                                                                                                                                                                                                                                                                           | within 1 m                                                                                                                                                                                                                          | W5                                             |
| Both banks of a ford                  | either flank is too high and still pulling away over the outer half                                                                                                                                                                                                                                                                           | section slope and half a map cell of horizontal allowance                                                                                                                                                                           | [W11](rules-water.md#ford-approaches)          |
| Ordinary bank on the final grid       | the ground before the cut still stands too high above the trace in its outer meter after one connected extension                                                                                                                                                                                                                              | 0.25 m                                                                                                                                                                                                                              | [W12](rules-water.md#ordinary-bank-contact)    |
| Lake rim on the final grid            | a shore sample lacks support after the valleys are cut                                                                                                                                                                                                                                                                                        | water plus the required freeboard                                                                                                                                                                                                   | [W13](rules-water.md#lake-rim-support)         |
| Before terrain generation             | missing pins or invalid step bounds, minimum fall greater than the available head between known pools                                                                                                                                                                                                                                         | pin tolerance. Report map profiles and lake floor risks separately as warnings                                                                                                                                                      | [W14](rules-water.md#screen-before-generation) |
| A face is a drop                      | a rock face is drawn where the ground does not drop                                                                                                                                                                                                                                                                                           | 5 m at least                                                                                                                                                                                                                        | H3                                             |
| A way's slope                         | over 40 m of its course a road or a path is steeper than its kind is drawn at                                                                                                                                                                                                                                                                 | 0.45 and 0.70 _project_                                                                                                                                                                                                             | H4                                             |
| A level plot                          | the ground of a town's ring stands at several heights                                                                                                                                                                                                                                                                                         | within 3 m                                                                                                                                                                                                                          | P1                                             |
| Sea cliffs of an island               | a fall into the sea with no beach a swimmer reaches, or none that swims                                                                                                                                                                                                                                                                       | said apart from the pockets, with the length of shore to the nearest way out; what happens then (he swims, is brought back, is stopped) is the project's to say                                                                     | R14                                            |
| The junction                          | two regions that touch by land do not meet at one height, 30 m and more from the sea                                                                                                                                                                                                                                                          | within 4 m for nine tenths of the border                                                                                                                                                                                            | C5                                             |
| Under the sea                         | the region's land goes under 0                                                                                                                                                                                                                                                                                                                |                                                                                                                                                                                                                                     | H3                                             |
| A cause for each height               | the relief has no `reason`; a plateau has no `cause`; among the blocks that stand free (not a rock no one climbs, not sunk, not a neighbor's ground carried on) the commonest height holds more than half, with four blocks or more                                                                                                           | a share of 0.5                                                                                                                                                                                                                      | R4                                             |
| A cause for each water                | the water has no `reason`; a river has no `cause`                                                                                                                                                                                                                                                                                             | never a count                                                                                                                                                                                                                       | W3                                             |
| A zone with no enemy                  | the brief asks one and the layout has none round that place; the place has less room in it than asked; a sign of enemies lies in it                                                                                                                                                                                                           | the brief's `radius_m`                                                                                                                                                                                                              | P6                                             |

What a run prints for a region, on the sample:

```
terrace_coast: 1.03 km2 of land; the straightest run of its outline is 206 m ([[180, 620], [100, 430]])
terrace_coast: 1.0% of its ground in a large flat zone (half the directions open over 200 m), 133 m of open level ground seen on average, the widest level 448 m across (967 points)
terrace_coast, its levels: the low ground 7 to 8 m; sea_terrace 24 m (38.3 ha; 3 ramps); west_slab 44 down to 26 m (0.7 ha; its slope from the west); town_bench 44 m (29.3 ha; 1 ramp); watch_table 78 m (6.0 ha; 2 ramps)
terrace_coast, its ways: the steepest 40 m of a road 0.29, of a path 0.41
terrace_coast, the plot of steps_town: 44 m (from 44.0 to 44.1)
back_country, its border with terrace_coast: 378 m of it; the two grounds stand 0.0 m apart in the middle, 20.0 m at the most
terrace_coast, its heights: 4 blocks at 3 heights (24, 44, 78 m), the commonest (44 m) 2 of them; 4 of 4 levels say their cause
terrace_coast: the zone with no enemy arrival_safe, 260 m across, keeps 105 m round arrival; no sign of enemies in it
```

The line of the levels is what a sheet's table is copied from. It says each block as it stands: the
ground it holds once a higher block or the ground it goes under has taken its share (the slab's 0.7
ha of an outline of 6), and for a tilted block the height where it comes out of the ground it stands
on (26 m for a plane written down to 18).

### Open ground

The measure behind "no large flat zone" (R10), in the terms a player would use.

- **Where:** one standing point every 32 m of the region's land (never in water, never inside a
  town's ring).
- **How:** from the eye (1.7 m over the ground), along 16 directions, by steps of 8 m, up to 600 m.
  A direction stays open while a figure of 1.8 m standing on the ground there is seen over
  everything before it, the ground there is within 8 m of the standing point's height, and the land
  goes on. A slope, a step, a drop, a face, the sea, a lake wider than 24 m and a town's wall cut
  it; a river and a marsh's pools are ground.
- **A point lies in a large flat zone** when half its directions are open over 200 m.
- **The check:** 5% of the points at most. It also prints the mean stretch seen and how wide the
  widest level is (twice the longest stretch half the directions of one point pass).
- **Its picture**, on demand: the relief in gray, a red dot on each point of a large flat zone, an
  orange one on a point that comes near it (0.7 of the stretch). It is what a relief is added
  against: where the red lies, the level is too wide.

What it showed on the first project:

- a marsh of mounds and low banks measured 67.5%; as a raised reef cut into blocks, 3.0%;
- a relief of mounds measured 1.1% and was refused by eye for the relief that measures 3.0%: the
  number is a floor;
- a top of 400 m passes, and is wanted; an unbroken plain fails;
- a slope under 0.04 reads as level ground: a tilted block that gentle widens the flat zone it comes
  down to (one bench took its region from 1.5% to 8.1%);
- a valley floor that goes down with its river opens the view along the valley: one region went from
  4.9% to 5.8% when its floors stopped being one level, and came back to 4.9% by a remnant of the
  bed standing where the valley is widest. Rolling ground and river beds move the measure by a few
  tenths: leave a margin.

### What the checks found, at their first run

Each was fixed in the data or in the model, at its cause, never by a number:

- paths drawn straight up a summit, at 0.93 over 40 m of their course: they wind now, at 0.58;
- a border 49 m apart in the middle: the later region carries the earlier one's ground on (C5);
- a torrent that dug under the lake it fed: a river's bed never goes under the water it ends in;
- a table laid before its bench: a road left at twice its slope (R12);
- a river that climbed 1.8 m under a town: the leveling of the town's plot reached past its own
  block and lifted the channel under its face (R12);
- a side of an outline that the warp made look alive at a meter a pixel and that stayed a straight
  strip on the world's picture: the check measures the outline as written (C1);
- a marsh whose blocks nearly all stood at 20 m: the check of the causes was born from it (R4).

**A rise in sight (R17).** For every region: the share of the land that stands 12 m and more over
its country (the land's height smoothed over 250 m), how far a walker stands from the nearest such
rise (the middle, nine tenths of the ground, the furthest), the nearest neighbor of each massif and
hill and their spread. A fault on a region that says it is held: nine tenths of the ground further
than 500 m, a spread under 0.25 from five massifs on, a massif with no cause. It found a tableland
at 1,244 m for nine tenths of its ground, and two other regions of the same world over 1,200 m,
listed and not held.

**The woods (P12).** For every region: the wooded share of the land, dense and sparse, and the trees
as a share of the land at the biome's full density; for a map that names its woods, each wood's
area. Faults: a wood with no reason or an unknown density, a country's share, a blob or a river's
reach beside named woods, more trees than the region's own number, a dense wood deeper than 110 m
from an opening. On its first run it found one: a dense wood 110 m deep in a trough, answered by a
glade.

**Low terraces and woody cover (R17, P12).** In a wet lowland or a stack of thin lava sheets, keep
the mountain comparison above and also measure relief in local beds. Name one representative terrace
for geological reasons before the test. Its rise is its top minus the median elevation of the low
controls, strictly positive. A witness is dry rock on a mapped bed reaching at least that far above
the same smoothed country. Omit pools, open water and walled interiors from the walking sample. Hold
the 90th percentile to the region's existing reach. A missing ledge or a wet one alone fails the
check. Report the reference, rise, distance and mountain comparison separately. Adding tall hills to
a shallow reef just to pass the mountain comparison would change its geology.

For grouped habitats, each existing site gets an id, role and ecological reason. Keep its center and
radius. Give the background a reason and restrict it to named countries, as thicket or burned stems.
Only a designated live refuge can form canopy. Apply the existing clearance, wetness, steepness,
snow and fault vetoes first. Reject salt beaches, cliff faces, towns and named sterile beds even
inside a patch. Where disks overlap the smallest squared distance divided by squared radius wins,
then lexical id. Only ratios strictly below one count. Check that every living refuge retains viable
land, and measure the dense reach on living canopy alone. Record each class area by cell count. Keep
the source frame with a cropped projection. A disk outside its source frame is an error. A valid
disk wholly outside the requested window contributes zero there. Evaluate intersecting disks,
including ones centered outside the window, at the same world coordinates and with the same
exclusions and tie order. With identical inputs, adjacent windows on the same sampling lattice must
reconstruct the whole role grid and its per-site counts. Check viability against the whole region
only. The [layer contract](layers.md) preserves these roles independently of tree counts.

**Check a continuous climb (R18).** Record the control count, spacing and reach in meters. Compare
the blended surface with the intended profile at the controls and between them. Report both the 90th
percentile and maximum absolute error over land. A perfect fit at the controls can still hide a
large error below a cliff. Sample the interior along the ascent and record the heights of the beds
that ride it.

Check the final heights against the coastal band in each sector. State any protected landing
separately. Compare the old and new shorelines and the height at the same world coordinates on every
fixed approach and shared edge. Record the largest difference and its location. Check the steepest
walked stretches, the high points and the headroom for the closing range. Repeat on the terrain grid
before accepting a playable route.

## 4. The frozen regions

For each region in use or in production ([`growing.md`](growing.md)): the files it is held to are
the same to the byte (the sum of each), and its ground is the same cell for cell (its land, and its
heights to the decimeter, at 4 m a cell). When a ground moved, the fault says where: the sums are
kept by tiles of 128 m.

```
terrace_coast: frozen (in_use): 3 files the same to the byte; its land and its heights the same (64340 cells of land at 4 m)
sample: brief and layout agree; 0 faults of the drafts' rules; 0 faults of the causes and the zones; 0 faults of the frozen regions
```

**A square kept as it stands renews the receipt of its joins.** Where a ground is made square by
square, each keeps a receipt of the edge it shares, with a fingerprint of the whole neighbor. The
neighbor is made again, its edge has not moved, and the receipt is stale all the same: whatever
hangs on the neighbor's face (fallen rock, a clearance) is then told out of reach. Measure the edge
again and renew the receipt; refuse only an edge that moved. On one join 27.75 m2 of sound rock were
told at fault, 10.5 after.

## 5. What the tool mends

A fault whose answer can be measured carries, in its own line, the command that computes it (rule
M8). The answer is written beside the map's data, in a file the tool owns; the check then reads the
mended map and says which answers are the tool's.

| Fault                                                          | Its line ends with                                          | The mend, by one rule                                                                                                                                                         | Written in     |
| -------------------------------------------------------------- | ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| A river's head in open ground (W8)                             | the nearest wall, and the command                           | the nearest wall's foot or lake's shore upstream of the course, which the bed reaches without climbing                                                                        | `sources.json` |
| A ford under a steep flank (W11)                               | direction, rise, run and grades                             | nearest safe crossing, then a short dry route around a source lake, otherwise refuse                                                                                          | `fords.json`   |
| A settlement on rock, on the tide line or astride a lip (P9)   | the m2 of rock, the heights, and the command                | the nearest ground that holds it: no rock, dry, no lip, inside its tile, clear of the other built things                                                                      | `sited.json`   |
| A hollow no walker leaves (R14)                                | its area and its depth under its lip                        | a fill, or a gully a walker climbs                                                                                                                                            | `mends.json`   |
| A way over its step or its grade on the generated ground (P10) | its steepest 4 m and 40 m, where, the step it meets         | the length its bed is graded over, found by grading the measured walk as the generator does, within a most and a stated cut; a taller step is a wall and stays a fault, named | `graded.json`  |
| A massif's shelf wider than the rule (R15)                     | the shelf's widths, face and regenerated control comparison | fit every shelf once from the top, then repeat per failing shelf before fitting the one below                                                                                 | `shelves.json` |
| A way stepping over a yard's rim (P11)                         | the way, where, its degrees                                 | the settlement sited again as for P9, its radius and the margin clear of every way's trodden line but the ways that end in its yard                                           | `sited.json`   |

```
high_ground, its sources: 7 rivers, 0 with no cause; vale a wall's foot (7.0 m of face within 24 m), its head the tool's; hills a lake; ...
the head the tool computed for the river vale (sources.json) was made for a line the map no longer writes: <the command>
```

What it found on the first project: eleven heads of twenty-two in open ground, all eleven given a
wall's foot 16 to 173 m upstream in four seconds for five regions; nine of them had first been
typed, 23 to 234 m from where the rule puts them, and two named springs to get round a refusal. A
head is then proven on the generated ground: a river's stair is designed from its whole course, and
a head the generator refuses is written as refused and the next nearest taken (one river of the
twenty-two: three heads refused, the fourth generated). Five settlements of fourteen were sited 2 to
16 m away, two of which had been typed. The door for the five regions: 317 s, 224 of them the five
grounds drawn once. A lip is read at any cell (the most the ground rises within 4 m: a step the
walker does not take), where the rock's count reads a low wall at the real cell alone.

A way is read twice (P10). The map's check reads its grade on the model; the ground's check walks
every way of every square at the square's own cell, a meter a pace, and says its step, where, and
the height of what it met:

```
FAULT  way landing_way  path  its steepest 4 m at 1.25 (51.2 degrees) at [1898, 716] in <square>, a step of 3.8 m over 2 m of walk; its steepest 40 m at 0.21 (the rule: 0.84 and 0.70)
```

A massif in steps is measured on its outlines (R15), with no model open:

```
<region>, the massif <id> in 4 steps at 30, 48, 66, 84 m, its summit at 105 m, 587 m across at its foot: the shelves, each against the face behind it (5 faces at the most in the middle, 6 at the widest): <step> 89 m in the middle and 96 m at its widest under a face of 18 m (4.9 and 5.3 faces); ...
```

Three lines of the ground's check say what a cell can read and no more. A river's `with no bank` and
its water at a tile's edge are faults at the real cell and readings at a trial's (W9):
`with no bank 24 m (a reading of this trial's 2 m: a bank is read at the real cell alone)`. A level
whose point stands in the sea or on the shore's fringe is said and compared to nothing (C10):
`low ground at [...]: in the sea, 55 m from the map's shore, a control of the blend with no ground to read`.
The fallen rock is counted on the generator's answers alone, a second a tile (R16): one line a tile
at fault, and the region's sum:

```
fallen rock: <tile> holds 73 620 m2 of the zone scree out of the reach of any face (...)
fallen rock: 77774 m2 of the zone scree, 14 m2 of it out of the reach of any face (0.0%)
```

## 6. What is level

One command lists every part (the check, each picture, each world's picture, the layers, the sheet)
made from other data than the map's as they stand, and fails when there is one (rule M9). It reads
the sums the door wrote beside the data and no model: under a second for five regions.

```
STALE  high_ground: picture_fr, picture_en, world_main_fr, world_main_en, layers, sheet, made from other data than the map's as they stand: <the door's command>
4 maps of 5 level with their data
```

## Grouped diagnostics on the generated grid

Treat a tile as a node with incoming edges from each neighbor it reads. Run all ready nodes within
the memory budget. A full success publishes its record last, after all edges pass. A height image
left by a failed join cannot release a child. Verify skipped prerequisites against their own inputs,
code and incoming edges. Check external snapshots against the laid source.

On failure, finish independent branches. Probe each blocked tile once up to the **first read of an
edge**, including its own basin and valley calculations where those precede the join. Keep local
results under their own input and code keys, separate from final answers. Report their faults and
the blocked dependency chain. A cycle is a fault too. Do not invent neighbors for testing a pinned
river level, a seam or a mask that depends on the joined relief. Return failure if any requested
tile lacks a full answer. On retry, reuse only results whose keys still hold.

Acceptance example: A fails, B needs A, C needs B and has a bad basin. D fails its join after
writing a height, E needs D, F is independent. The report names A, C and D, shows blocked joins for
B, C and E and counts only F complete. A second run with valid inputs must agree with a cold run
irrespective of submission order.

## Checking a feature across tiles

For a local trial against the existing surround, snapshot the registered neighbors. For a change
spanning several regions, explicitly select the newly generated parents from one private batch in
dependency order. Verify the source rules, recipes, code and incoming edges back through the
required ancestors. Refuse missing, linked or stale answers. Falling back to an older surround
invalidates the comparison. Verify all shared heights and masks and compare the same world samples
at each stage.

- **A cap over a sloping shelf.** Preserve the eroded contour and its road and water protections on
  every tile, even where no slope fan exists. Compare the mapped and generated heights point by
  point before and after the cap. A raw polygon can cover the very strip of tilted ground the check
  is measuring.
- **Pocket repairs.** A cut fitted to a previous surface can raise a different valley. Record the
  source walk, shaping method and relevant biome profiles in its provenance, including the
  neighboring band the walker reads. Discard a stale repair and measure the untreated surface before
  computing a replacement. Check access and height fidelity together after the new cut or fill.
- **Route slope.** A curve guide beyond a closed tile needs a matching road identifier and position
  on its owning tile. Sample the owner's heights there. Clamping the guide to the local edge can
  report a fictitious grade. Check the [joined route](rules-places.md#trail-grades-and-clearance)
  and the traversable width around it. Keep genuine boundary incursions visible.
- **Scree.** A face across the seam can support fallen rock. Reuse the joined strip only after
  checking owner, current input records, grid, origins, matching heights and paint. Evaluate the
  shared row on the tile that supplied the paint and interior gradients with support on both sides.
  Apply the same fall rule, count each cell once and report any remaining unsupported area.

## Checks that do not exist

Said as missing ([open questions](rules-places.md#rules-that-are-missing)): what must be seen from
where (no line is cast); walkability of the map's own model (the generated terrain is measured, R14;
the map's slopes are held to no limit); how often a place is met along a way; anything on enemies
beyond the zone with no enemy; the wetness a biome's water is held to; that a cause is true (the
check reads that a cause is written and that the heights differ: whether a bed can stand there is
the sheet's, and a person's). And every check of the engine's side ([`layers.md`](layers.md), "What
the engine's side must prove").
