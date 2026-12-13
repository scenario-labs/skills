# The model: from a region's data to its fields

What a project writes to turn a region's files into heights, land, water and grounds. One model for
every region, a function of the world's meters alone: it is read on any frame at any cell (4 m for a
check, 1 m for a picture and for the hand-over) and gives the same ground. Plain arrays (numpy,
scipy), no engine.

The order below is the order of the work: each step reads the ground the steps before it left. The
numbers are the defaults that ran on the first project; each is a key of the data, so a region
changes one without touching the code. Keys in `code` are those of the sample
([`../assets/sample/world/terrace_coast/shape.json`](../assets/sample/world/terrace_coast/shape.json)).

## 0. Noise

Every noise is read at world positions (east, north in meters), never at pixels: a lattice of values
hashed from a seed and the node's whole coordinates, interpolated by a cubic, summed over a few
octaves (each half the wavelength and half the weight of the one before), 0 to 1. A region has one
`seed`; each use of a noise adds its own fixed number to it, so that lobes, teeth, cracks and woods
do not move together. It is the whole of M2: a shore is the same on three pictures, and a region
does not move when a neighbor appears.

`smooth(t)` below is `t * t * (3 - 2 * t)` with `t` held between 0 and 1.

**A model written from this sheet gives a ground of the same character, not the same cells**: the
lattice and the numbers each use adds are the writer's. The sample's frozen sums are the first
tool's.

## 1. The land

1. The `outline` is a closed polygon, as written.
2. It is read through a warp: each cell looks the outline up at its own position moved by two
   noises, long swells and short teeth (`warp_m`: an amplitude and a wavelength for each). Spots of
   `calm` damp the warp where a bridge or a causeway lands.
3. `coves` (ellipses) are bitten out, `capes` pushed in, `islets` and `islands` added, all in the
   warped coordinates so that they follow the shore. An isle has a cap on its height.
4. **Who owns a ground:** from the region's land, take away the land of every region opened before
   it (C4). What is left is its own. The land of the others is "far" ground, drawn but not its own;
   a bank of mist is far ground too, and counts as land, not as sea.
5. Two distances are kept: on its own land, the meters to the sea (a border with a neighbor is no
   shore); in the sea, the meters to the nearest land.

## 2. The low ground

Each point of `relief.levels` (`[east, north, height, reach]`) pulls the ground to its height with
the weight `1 / (1 + d2 / reach2)^2`, `d` the distance to it. The low ground is the weighted mean,
plus a roll of a few meters (`roll_m`, 3). It is the only place where heights are blended: a step is
never made by two points (R6).

## 3. The plateaus, in the order of the list

The lower first: a table is laid after the bench it stands on (R12). For each:

1. **Its edge.** The polygon as written; the signed distance to it; then lobes (`lobes_m`, 36, at a
   wavelength of 260 m) and teeth (`teeth_m`, 12, at 64 m) move the line; then gullies eat in from
   the edge, square to it, where a noise of cracks is high (`gully_m`, 60 deep at most), and none
   where a way passes. The distance is measured again to the line that results: the face has one
   width all along it.
2. **Its top.** `top_m`, plus half the low ground's roll. A tilted block (`low_m`, `dips_to`): a
   plane from `top_m` at its high edge down to `low_m` at the edge it dips to, measured from edge to
   edge of the block as it stands.
3. **Its ramps.** One where its data name a point (`ramps`), square to the edge; one where each way
   crosses the edge, following the way's own line. A ramp's length is the drop it finds there
   divided by `ramp_slope` (0.3), `ramp_most_m` (130) at most; its half width 18 m. It reaches 1.6
   times its length from the crossing (P8).
4. **Its rise.** With `sd` the meters inside the edge and `soft` the run there (the face's `run_m`,
   8, or the ramp's length): `rise = smooth(sd / soft + 0.5)` on a face, `+ 0.25` on a ramp (a ramp
   is cut into the block more than it is heaped before it). The ground becomes the higher of what it
   was and its blend toward the top by that rise; outside the edge a short talus (`talus_m`, 14).
   **The higher of two wins.** A `sunk` block takes the lower instead.
5. **Its face** is drawn where the rise is between its ends, the run is the face's and the ground
   drops by more than 5 m. Where the block meets the ground it stands on within 5 m, or a tilted
   block goes under it, there is no face: that side is gentle, and its length is measured (a block
   is climbed by its ramps, and by a gentle side of 40 m or more).
6. **Which block a ground belongs to** is kept for every cell: it is what the check lists, what the
   layers export, and what a town's levelling is held to.

## 4. Summits

A `mount` is an ellipse with a ridge line of unequal spurs (sines of the bearing, plus noise) and
gullies between them: `height_m` over what it stands on, to a power that makes its foot wide. Only
where the region's reason has one (R9).

## 5. Rivers, in the order of the data

For each `line`, from its source down, with a point every 4 m:

1. **Its bed never climbs:** the running minimum of the ground along the line. Through a plateau
   that makes a gorge.
2. **It ends at the sea's level** when it ends in the sea (not when its data say it goes on next
   door, or falls over the cliff).
3. **Each fall is cut back:** walking up the line, the bed is no higher than the bed after it plus
   `fall_slope` (0.5) times the step. A fall of more than 8 m is listed.
4. **It never digs under what it joins:** the bed of a river laid before it, or the level of the
   lake it ends in.
5. **Its valley:** within `valley_half_m` of the line (the river's `width_m` when not given) the
   ground is the floor (the bed less `valley_m`, 2); beyond, walls at `wall_slope` (2.2), which come
   down to 0.3 near a way: the banks are gentle at a ford, there alone.

Then fissures (a cut of a depth and a half width along a line, none under a way); lakes (lobes with
a wobble, isles taken out; the ground inside becomes one level, `level_m` when the data give it,
else the middle height of its ground); pools.

## 6. A town's ground

The whole plot is levelled to the middle height of the ring's ground, with a soft edge of tens of
meters, **on the level the town stands on, alone**: never past its block's edge (R12).

## 7. The shore

Last, because it acts on everything. `shore_m` (15: a cliff) or a low shore where the data name one
(70: mud and sandbanks). The low ground is multiplied by a ramp of the distance to the sea over that
width; **what stands over the low ground is not**: it meets the sea by a cliff of a few meters of
run (R11). A strand lies in the coves the data name. No land under 0.4 m.

## 8. Grounds

- **Countries:** each has seeds; a cell belongs to the nearest seed, and the borders are blurred
  over `blend_m` (70): a soft Voronoi.
- **Snow** above a height a country gives; **pools** as a share of a wet country, under a height,
  off the ways, the plot and the signs.
- **Woods:** blobs of the data and a reach along named rivers, blurred, with a ragged edge; a share
  a country; off the ways, the plot, the clearings, the steep (0.6), the snow, the water.

## The keys, with their shapes

Those the sheets name without showing; several are in no region of the sample.

| Key                            | Shape                                                                                                                                             | Says                                                                 |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| `land.coves[]`, `land.capes[]` | `[east, north, half east, half north]`                                                                                                            | an ellipse bitten out, or pushed in                                  |
| `land.strand_coves[]`          | ranks in `coves`                                                                                                                                  | the coves that hold a strand                                         |
| `land.islets[]`                | `[east, north, radius, cap]`                                                                                                                      | a rock off the shore, no higher than `cap` meters                    |
| `land.islands[]`               | `[east, north, half east, half north, cap]`                                                                                                       | an island                                                            |
| `land.calm[]`                  | `[east, north, radius]`                                                                                                                           | the warp is damped there                                             |
| `plateaus[].dips_to`           | degrees, a compass bearing (0 north, 90 east)                                                                                                     | the side a tilted block goes down to: 270, to the west               |
| `plateaus[].sunk`              | true                                                                                                                                              | the block lowers the ground to `top_m`: a basin, a pit               |
| `plateaus[].stack`             | true                                                                                                                                              | a rock no way climbs: the check asks it no way up                    |
| `plateaus[].from`              | a region's id                                                                                                                                     | this block carries that neighbor's ground on to the border           |
| `relief.mounts[]`              | `center`, `half_east`, `half_north`, `height_m`                                                                                                   | a summit                                                             |
| `relief.fissures[]`            | `line`, `half_m`, `depth_m`                                                                                                                       | a cut in the ground                                                  |
| `relief.low_shores[]`          | `[east, north, reach, width]`                                                                                                                     | a low shore of that width round that point                           |
| `relief.palette_span_m`        | `[low, high]`                                                                                                                                     | the heights between which the painter's tone goes from dark to light |
| `water.rivers.<id>`            | `width_m`, `line`, `cause`; `goes_on_in` (a region), `falls_to_sea` (true)                                                                        | how it ends when not in the sea, a lake or a river                   |
| `water.lakes[]`                | `lobes` (`[east, north, half east, half north]` each), `isles` (`[east, north, radius]`), `level_m`, `ice`                                        | a lake                                                               |
| `water.pools[]`                | `[east, north, radius]`                                                                                                                           | a pool                                                               |
| `countries.list.<id>`          | `seeds` (points), `heath`, `rock`, `forest`, `pools` (shares), `snow_from_m`, `palette` (five colors: low ground, high ground, heath, rock, wood) | a country                                                            |

## What the model gives

For a frame and a cell: the height; its own land, the others', the sea; the distances to the shore;
which block each cell belongs to, the faces, each block's ramps, gentle side and ways up; each
river's falls; lakes, pools, ice; the strand; the town's ring; each country's weight; snow; woods.
The checks ([`checks.md`](checks.md)), the painter ([`pictures.md`](pictures.md)) and the export
([`layers.md`](layers.md)) read these and nothing else.

## Traps met writing it

- A step made by blending two points is a slope of a few degrees: blend the low ground alone.
- A top multiplied by a noise is a dome; a block that spends half its radius on its slope is a hill.
- A shore ramp applied to everything pulls every height near a coast down to the sea.
- A gully drawn from a noise's contour makes a moat inside the block: it runs in from the edge.
- A ramp as a straight band square to the edge ends in a cliff where the way turns: it follows the
  way.
- A tilted block measured on its written outline, not on the block as it stands, misses its low edge
  by the width of its lobes.
- A river's banks softened too far from a ford cut a swath through a table (30 to 60 m).
- A levelling that ignores which block it is on lifts the channel under a face.
- A frame-dependent seed or a noise read at pixels: the region changes with the picture.
