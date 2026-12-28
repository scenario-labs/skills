# The layers

What the map hands to the engine: one folder a region, a manifest and one file a layer. A layer is a
specification first; the table at the end says which of them a tool writes today `[stage 1]` and
which the model does not carry yet. Engine readers are adapters. Verify their actual projection,
shader limits, collision and rendering in each receiving project.

The sample: [`../assets/sample/layers/terrace_coast/`](../assets/sample/layers/terrace_coast/)
(thirteen layers at 4 m a cell, 413 by 363 cells, 91 KB). Its manifest and six vector layers ship.
The seven rasters (PNG) the manifest names do not: write them with your own export, whose sums then
differ.

## Mixed ground on one terrain tile

Carry the region id, biome id and a stable paint name together. Project each land at the same world
vertices as the heights. At each vertex one owner has 255 and all others have zero. Take each land's
rings after its ownership is settled ([C4](rules-water.md)), never from the written outlines: an
overlap stays with the region opened first, or the frozen one. Lands then compete only by slivers,
where their rings were simplified. An outline with islands or holes uses ring parity. Resolve those
slivers by distance to the nearest boundary, deepest inside first. Use a stable tie order. Test each
land boundary from both tiles at the same coordinates. Report submerged differences separately.
Retain an existing common ocean. Never infer ownership from a percentage rounded for a report.

Offshore, a winning coast can lie entirely outside the square. Take candidate rings from one common
map model. Compare them at identical world vertices, translated back into each solver's native frame
before the distance calculation to preserve ties on coincident edges. Combining independently
clipped loops can cancel an island by parity. Keep the influence of height controls separate from
the reach of paint. Check every shared sea vertex and count changed dry vertices across each square.
To skip a block safely, require the best signed distance at its center to lead the next by more than
twice the block radius. Each distance can change by at most that radius. Subdivide closer races down
to one vertex. Use that same classifier in the writer and generator. For a coast beyond the tile,
stop the writer's search at the first winning vertex and emit a paint-only record. Skip a branch
when every unconfirmed coast trails the leader by more than twice the radius. Preserve the order of
the original height sources even when the first paint record carries no height. Compare height and
water bytes, include the full interpolation footprint in the dry check and price the extra weights
and habitat branches before importing. A fixed search margin can miss a nearer island.

On a Landscape import these binary masks independently of ordinary soil weights. Select the surface
graph by owner, keeping its wetness, overlays, steep projections and relief units. For continuous
shading sum the contributions of each owner after normalizing interpolated weights and converting
displacement to a common scale. Normalize the resulting normal. For discrete seeds choose the
largest sampled weight with the first stable name winning a tie. Skip an unsupported point. A
separate half-weight test per owner can give two winners or none.

For each region compare its positive weight to every other weight on the **same seed**. Require
strictly greater than all earlier masks in sorted order and greater than or equal to all later
masks. Use the same rule after reprojecting a rock hit or expanding a row, before pruning and
spawning. Keep the region identity even when two regions share a biome. Each graph takes its own
species, surface kit and original random seed. Bind optional grove and frost masks only to the
region that supplied them. All competing weights enter the placement keys. Retire a withdrawn
region's volumes and derived records, leaving other owners' seeds intact. Merge competing litter
discs with the maximum of their individual falloff curves. Test equal two- and three-way shares, all
zero and a shared kit.

Prune unused owners and rock or ground surfaces per component with Landscape Layer Switch. Budget
the busiest component including weightmaps and engine resources. Test one owner, a split, a
three-way corner, a layer edit and a layer withdrawal. A budget estimate on the source masks does
not prove a specific platform's shader compilation.

## Agreements, for every layer

| Agreement         | Value                                                                                                                                                                                                                          | Why                                                                                                     |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------- |
| The frame         | the world's: meters, a point is `[east, north]`, a height is meters above the sea, the sea is 0                                                                                                                                | one ruler for every region and the engine; a region's layers are in the world's frame, never in its own |
| What `[0, 0]` is  | said in words by the brief (`frame.origin`), repeated by the manifest                                                                                                                                                          | the engine's side places the origin once, for the world                                                 |
| A raster          | covers `frame.box` (`[west, south, east, north]`) at `frame.cell_m`; row 0 is the north, column 0 the west; a cell's value is read at its center: east = west + (column + 0.5) x cell, north = north edge - (row + 0.5) x cell | the half cell is where two tools drift apart by a pixel                                                 |
| A raster's size   | `rows` and `cols` of the manifest; any size. The manifest's box is the region's frame, kept at its north-west corner and grown east and south to a whole number of cells                                                       | the engine's terrain wants its own sizes: resampling is the reader's work `[stage 2]`                   |
| A raster's format | PNG, one channel, 8 or 16 bits, never compressed with loss                                                                                                                                                                     | a class is a number, never a color                                                                      |
| A vector          | JSON; a line is a list of points; a box is `[west, south, east, north]`                                                                                                                                                        | read by a script without a geometry library                                                             |
| An id             | lower case, words joined by `_`, unique in its region; the world-wide name of a thing is `<region>/<id>`                                                                                                                       | G3: the game places by id                                                                               |
| Off the region    | a raster says 0 outside the region's own land (but the height, which goes on under the sea and over a neighbor's ground, and `water.png`, which marks the sea 1 wherever it lies in the frame)                                 | a ground has one owner (C4)                                                                             |
| The cell          | 4 m for a trial (the tool's default), 1 m for the hand-over                                                                                                                                                                    | the model is anchored in the world's meters (M2): the same ground at any cell                           |
| The sums          | the manifest carries the sha256 of every layer, and of the region's data it was made from (a JSON file is summed with its line ends as LF)                                                                                     | a reader knows what it read and whether the map moved since                                             |

## The manifest

`manifest.json`: `format` (1), `world`, `region`, `map`, `state`, `biome`, `levels` (the region's
level range), `frame` (unit, axes, origin, sea level, box, cell, rows, cols), `layers` (one entry a
file: `height`, `levels`, `blocks`, `faces`, `water`, `water_classes`, `ground`, `cover`,
`vegetation`, `ways`, `places`, `resources`, `borders`; for each: `file`, `kind` raster or vector,
`what`, and for a raster its `bits`, its `classes` or its `offset_m` and `step_m`, its sum),
`not_carried` (each layer the model does not hold, with what it needs), `files` (the sums of the
region's data).

### Reusing inputs between edits

Keep the model arrays and the exported layers separately for each map within a trial. Key both on
the ordered data (including computed repairs), the model and library versions, world rules, and
every neighbor's shoreline and seed. Include the exact sampling box and cell for arrays, and the
brief and export cell for layers. A local change of lake shape can reuse neighboring arrays. A
shoreline change can move ownership across an edge. Verify the manifest and each listed file,
discard missing or damaged entries, retire optional layers when their data go away.

Compose the regions again in ownership order. Fit the valleys and joins across the result on every
write. A headwater edit can change the permissible fill far downstream, outside the edited shape's
box. Keep provenance current even on squares whose terrain remains identical. Prove equivalence
against cold outputs on the original shape, on a local edit, and again after undoing the edit.
Compare every exported layer and every place file byte for byte.

## Each layer

### Height

- **What:** the heightfield of the region's box, derived from its levels: the low ground, the
  plateaus with their faces and their ramps, the summits, the rivers' beds, the sea's bed.
- **Form:** raster, 16 bits. `height.png`; meters above the sea = value x `step_m` + `offset_m`
  (0.02 m and -200 m: from 200 m under the sea to 1,110 m over it).
- **With it:** `levels.json` (vector), the structure the field comes from: `low` (each point of the
  low ground: `[east, north, height, reach]`); `blocks` (each plateau: `id`, `index`, `kind` level,
  tilted, sunk or stack, `top_m`, `low_m` and `dips_to_deg` when tilted, `carried_on_from` when it
  carries a neighbor's ground, its `outline` as written, `area_ha`, `ramps` as points,
  `gentle_side_m`, `ways_up`); `massifs` (center, half sizes, rise, summit); `spots` (the spot
  heights a picture writes). `blocks.png` (raster, 8 bits): 0 the low ground, else the `index` of
  the block a ground belongs to. `faces.png` (raster, 8 bits): 255 where a rock face stands.
- **Agreements:** the field is the truth of a height; `levels.json` is why it has that height. A
  face is a place for real pieces of rock, never a stretched slope of the terrain.
- **Meant reader:** the engine's terrain (a heightmap import, or the project's own terrain generator
  fed block by block: an outline, a top, a breach a ramp); the rule that lays cliff pieces along
  `faces.png`.
- **A face of any height is dressed whole:** the rule that lays pieces along `faces.png` holds for
  the shortest riser the heights write (a step of a tall wall is often half a tier of the rock) as
  for the tallest, from its foot to its brow and along its whole length. A rule tuned on a tall face
  fails on a short one for one reason: its seeds are counted on the slope, so a tall face holds
  several staggered rows of them and a short riser ONE row, and whatever one row leaves is bare. So
  the rule has, beside its tiers, a course for that one row: (1) no two seeds of it stand further
  apart than its narrowest piece is wide, counted with the spacing the engine truly gives (a seed's
  room turned with the slope is wider than the number asked: measure it with a layer that lays its
  seeds as they are); (2) a piece of it is as tall as the riser or taller, and is seated with its
  top at the brow, what is too much of it in the ground at the riser's foot, never over the brow;
  (3) a piece is narrow enough to follow the face's wandering line: a straight front several times
  longer than the line's wander leaves the wall at both ends; (4) what a piece reads of the ground
  to be seated is its own outline as it is laid (a piece drawn in or out along the face is read at
  that width); (5) the tiers of the tall faces keep their seeds and their places: the course is one
  rule more, never a change of theirs. Measured on a sample, before and after: the steep cells of
  the faces from which a look along the ground's normal meets no piece, then the short riser seen
  from its ledge at a walker's height. A face that runs into the end of a sample's ground is bare
  there for the sample's own reason (a piece that reads the ground past its end is not laid): a rule
  is judged a piece's width from the edge, or on a sample whose faces end before it.
- **Repeated crowns on layered rock.** Where a narrow course follows the same brow as a massive
  tier, a distinctive upper fracture can appear twice. Register only centered pieces whose two long
  sides are usable. The seat already samples eight underside points and its center. Measure the
  highest support at the center, sides and back minus the lowest outline ground. At or above the
  local height of one complete lower stratum, keep the full choice on the primary tier and use a
  plain fracture for infill. Short shelves keep both choices. When the left rear shoulder is higher
  than the right, turn the centered rock half a turn about its own up after seating. Keep equal
  heights facing forward. This follows the ledge without shifting the seat. Compare nearby repeated
  motifs, unchanged seats and normal-ray coverage before checking the placed rock at the brow.
  Reject one-sided meshes.
- **Open:** the terrain's own sizes and its vertical step differ from this file's: the reader
  resamples, and proves the result against `levels.json` (a block's top is its `top_m`).

### Ground

- **What:** which country of the region a ground belongs to (a country is one ground of the biome,
  with its shares), and what lies over it.
- **Form:** two rasters, 8 bits. `ground.png`: 0 none, else the `index` of `countries` in the
  manifest (each with `id`, its shares `heath`, `rock`, `forest`, `pools`; `blend_m`, the width two
  countries blend over). `cover.png`: 0 the country's own ground, 1 strand, 2 rock face, 3 snow, 4
  fissure, 5 a town's ring.
- **As seen** (a grid, discs, a flat far lawn): [`ground-water-seen.md`](ground-water-seen.md).
- **Agreements:** the raster gives the country that weighs most; the blend is the reader's, over
  `blend_m`. No ground is bare: a class names what the biome lays there, never a color.
- **Meant reader:** the terrain's material layers, and the rules that scatter ground cover.
- **Open:** the countries' shares are the first project's three numbers; a biome with other layers
  needs its own (missing: vegetation density, below).

### Water

- **What:** the sea, each river with the level of its bed along its course, each lake with its
  level, the pools of a wet ground.
- **Form:** `water.json` (vector): `sea_level_m`; `rivers` (each: `id`, `width_m`, `ends`: sea,
  lake, river, falls_to_sea or goes_on_in:region; `line` as written from the source down; `course`:
  `[east, north, bed's level]`, uneven steps of 16 m at most, so measure along it and never count
  points; `falls`: `[east, north, drop]`); `lakes` (`id`, `level_m`, `level_from` data or model,
  `lobes`, `isles`, `ice`); `pools` (`[east, north, radius]`). `water.png` (raster, 8 bits): 0 land,
  1 sea, 2 lake, 3 pools and channels, 4 ice.
- **Agreements:** a river's course never climbs (W1); a lake has one level (W5); the bed is in the
  height layer already, the course says the water's line.
- **Meant reader:** the engine's water bodies (a river as a spline with a width, a lake at a level,
  one sea), and the terrain, which must not carve the bed twice.
- **Open:** a river's depth and flow, a fall's width: not in the data.

#### A still lake marked as ice

Carry the lake's phase by id all the way to placement. An altitude inferred from an earlier snow
line goes stale when a region changes height. A high lake can be open and a spring can flow out of a
frozen lake. Never propagate the phase into the stream.

Use the fitted level and the very same bank outline, including its buried margin. For an outline
sampled once per ray about the center, triangulate the rays in order with a narrow inner ring for
drifting snow. Validate the winding. A convex hull bridges inlets. Keep the surface opaque and its
collision on the same triangles at full precision. Use texture normals for cracks and a separate,
much wider field for patchy snow. Anchor both to world coordinates. No second open-water lake under
the surface.

Where tiles share a lake, require equal phase, level and world outline. Give the sheet to the tile
containing the center, with half-open bounds and a stable tie break on the tile id for a clipped
region. On a thaw remove the owned sheet and restore the lake. Test a boundary-centered lake in both
orders, a thaw, a mismatched copy and a concave shore. Check every submerged basin sample for
coverage before judging the river outlet, snow edge and foot contact in the engine.

### Vegetation

- **What:** where a wood stands, and how dense its trees are.
- **Form:** raster, 8 bits. `vegetation.png`: 0 where no wood stands, else the wood's density as a
  share of the biome's own density of trees (255: the biome's). A map that names its woods (rule
  P12) also writes `woods.json`: the densities, the lone trees of the open ground a hectare, the
  clearings, and each wood (id, density, the value the raster holds in it, reason, area, outline). A
  map that names none has 255 wherever a wood stands.
- **Lowland option (P12)**. Read `habitat.png` as categorical bytes using nearest-neighbor sampling.
  Zero means no woody group, 1 brush, 2 dead trunks and 3 living canopy. Open cells can still carry
  reeds and low plants. `habitats.json` carries the class key, named bed, sterile beds, background
  countries and reason, patches with their role, reason, [east, north, radius] in meters, and
  effective area by id in square meters. `vegetation.png` is 255 only for class 3. Ground cover and
  individual specimens belong to the biome. Never infer live canopy from the presence of a thicket
  or a snag. At placement, sample each owner's original raster at the common world vertices, with
  zero outside its frame. Split roles into binary planes **before** interpolation. Interpolating
  codes can turn a boundary between brush and living wood into dead wood. Build the union of
  occupied classes separately for debris shared by several roles. Choose one land owner first. Read
  only that owner's planes, including on a tile whose center lies in another region. Require a
  role's interpolated weight to exceed half. An exact split grants neither exclusive role. Keep
  local slope, access, resource and spacing rules. Drop only the proxy masks the role explicitly
  replaces. A dead stand is a habitat with its own accepted pieces, never an instruction to place a
  live tree or a substitute model. Changing roles invalidates paint and scatter. Heights stay valid.
- **Agreements:** the trees' density and nothing else; which trees grow in a wood and what dresses
  the ground between the woods is the biome's rule, read with `ground.png`.
- **Meant reader:** the rules that scatter trees.
- **Not carried:** a density by kind (trees, bushes, reeds, grass).

#### Mapped fog and cloud banks

Give each effect a horizontal mask and a vertical reference. Derive both from the registered terrain
and water before scattering. A trace from above can hit a tree. Project in world meters, carry
neighboring samples through the filter radius and crop empty margins while keeping an interpolation
border. Reuse unchanged volumes.

- For one cove, select shore paint connected to the mapped arrival area. An anchor can be on a path.
  Test that another beach on the same tile stays clear.
- For a wetland, use the same winning owner and tie order as the plants. Exclude open sea. Follow
  the visible surface of ground, river or lake. Feather inside the boundary. Give the low blanket
  and the air above it separate profiles. For target direct transmission T over D meters, start with
  extinction `-ln(T) / D` per meter. Account for the integrated taper of a thin layer.
- For broken mountain clouds, spread support laterally from mapped high terrain. Measure the deck
  limits from sea level. Move a continuous world-space pattern through the band so that gaps and
  banks remain visible from above.

Keep permanent fields independent of hour and camera height. Check both sides of each boundary,
shared rows, dry land, channels and steep banks. In UE 5.8
[volumetric fog](https://dev.epicgames.com/documentation/unreal-engine/volumetric-fog-in-unreal-engine?application_version=5.8)
uses a camera-aligned grid. Measure thin layers and distant contrast at play settings, with lighting
and motion, and record GPU cost. A mask measures coverage.

#### Scattered stones and slab support

One occupied cell per stone can leave rows in a clearing. Choose a smaller tile-dividing pitch with
jitter bounded by the largest stone's clearance. Thin candidates against mapped openings and
calibrate the draw rate by the eligible area left. Compare counts, minimum separation and the ratio
of standard deviation to mean nearest-neighbor distance on identical ground. Recheck harvest
clearance and dependent plants after the solids move.

For a broad flat base, turn it in the slope plane and probe the perimeter after scaling and
rotation. Lower by the largest gap plus the scaled embed depth. If the crown would disappear, use a
compact companion with the same seed. Verify against independent underside and crown vertices on
broken slopes, including tile edges, and check the replacement pieces separately.

#### From a named wood to tree candidates (P12)

Use the exported raster for the share at a point. The outline records the reason for a stand but
drawing it again would lose the edge, water and clearings. Check each stand's reason and its byte
against the density table. A map with no named stands keeps its existing biome rules.

1. Sample in world meters. For a box with west W and north N and cells of width d, read column
   floor((east-W)/d) and row floor((N-north)/d). Outside the frame allow no trees. Sample both ends
   of a terrain tile, including the edge shared with its neighbor. Transpose once for a landscape
   with X north and Y east. Check every shared row and column for equality.
2. Keep the biome's seed, spacing, habitat, species and age rules. For an eligible candidate inside
   a stand, reject with probability (255 - density byte) / 255. Apply the stand share once. At 255
   the full local cohort survives, at 128 about half. A dark patch may select a species inside a
   stand but cannot create a stand. Leave grass and other ground cover alone.
3. Outside stands, allow a single designated layer to seed isolated trees. With D candidates per 100
   square meters, keep a fraction lone_per_ha / (100 D) on eligible open land. Reject invalid
   fractions. Exclude water, snow, bare faces, settlement ground, clearings and ground at or above
   the tree line. Count explicit landmarks and resource spots separately.
4. Key the tree masks separately from relief. A changed mask should update the affected landscape
   paint and scatter cells only. Compare the integrated raster share to the share resampled on the
   tiles, accounting for land outside the tiles. On identical terrain before and after masking, sum
   candidate rate times eligible area times local share. This predicts a change in candidates.
   Measure actual instance counts separately after engine placement. A cap on equivalent area does
   not imply the same reduction in trees.
5. After clearance and burial, count one visible plant per tree, including retained layers. Exclude
   duplicate collision proxies. Count a replacement crown once. Separate the region owning each
   scatter branch from its host square, even where two regions share a biome. Report the active mask
   and layer. A layer that also seeds isolated trees combines two habitats. Its total alone cannot
   tell how many trees grew outside the stands. Compare counts only for matching footprints and
   cohorts. A missing observation stays unknown.

#### Cold pockets under a snow line (P12)

The permanent snow cover and the pale residue of a cold spell are different fields. The second must
never create or remove a plant by crossing a threshold used to select its habitat. Compute it once
on the registered height layer of the region, before cutting the tiles.

1. Use metric heights, dry land, vegetation share, a cold-season sun bearing and the wind's
   **source** bearing clockwise from north. At near, geometric mean and far distances (example 8,
   19.6 and 48 m), sample heights bilinearly in each direction without wrapping. Take the largest
   positive rise divided by run. Map it through smoothstep between grades 0.025 and 0.22. Name these
   two scores shade and lee. For windward exposure use the same ramp on the negative directional
   derivative toward the wind source.
2. Subtract the actual height from a Gaussian mean (sigma near) and divide by near. Use a smoothstep
   between one quarter of the low grade and half of the high grade on this residual for hollows and
   its negative for shoulders. Blur the vegetation fraction at half that sigma. An example recipe
   takes the greater of 0.82 times hollow and `0.48 shade + 0.36 lee + 0.30 canopy`. Multiply by
   `(1 - 0.90 shoulder)` and `(1 - 0.87 windward (1 - lee))`. The coefficients are art controls for
   a static cover, not a weather simulation.
3. Fade to zero from 22 to 36 degrees, exclude water and non-soil cover, clamp and round to bytes.
   Project this **positive** weight at both copies of each tile edge by bilinear sampling in world
   meters. Fade again against the actual surface normal from the cosine of the gentle angle to that
   of the steep one. Keep the larger of this weight and the existing snow, breaking the edge with
   the snow's material grain. Never sum both deposits.
4. After the ordinary plant draw, one threshold can choose the same individual with loaded boughs.
   Use mutually exclusive branches, preserve seed, transform, species, collision and harvest
   identity. Check a flat, a basin and its inverse, opposite aspects, reversed wind, water and a
   steep face. Require matching edge bytes, unchanged heights and candidate counts.

#### Snow depth and foot contact

Use the snow deposit above as the source of a visual layer. Leave the firm floor, collision,
navigation and ice unchanged. Exclude paths, beds, bare rock and beaches. Modulate depth by the
existing slow grain and blend in centimeters with the same coverage and normalized owner weights as
the surface. Extend the centered displacement range on both sides and rescale every input so bare
ground keeps its previous height.

For temporary pressure, accept each animated foot only on a walkable ground hit. Reject other
supports and airborne contacts. Project an oriented soft ellipse under each sole. Take the strongest
overlapping pressure, release it after lift and apply it only to the added thickness. Carry its
gradient into the normal. A
[material parameter collection](https://dev.epicgames.com/documentation/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8)
can share active and releasing contacts across tile materials for one local view. This supplies
neither persistent tracks nor replicated footfalls.

UE 5.8
[Nanite tessellation](https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content?application_version=5.8)
is experimental. Check
[Landscape mesh freshness](https://dev.epicgames.com/documentation/unreal-engine/using-nanite-with-landscapes-in-unreal-engine?application_version=5.8),
displacement scale and shader budget before judging depth. Compare bare and loaded heights, joint
contact, shadows and cracks at ownership and proxy seams. Measure support query cost and GPU
displacement separately.

### Ways

- **What:** the roads and the paths, and the ways through to the neighbors.
- **Form:** `ways.json` (vector): `ways` (each `id`, `kind` road or path, `line`); `passages` (each
  `id`, `name`, `kind` bridge, ford, causeway or pass, `between`: the two regions, the earlier
  first, `line`).
- **Agreements:** a way's line is its middle; its width is its kind's, the project's number. A way
  crosses a block's edge by a ramp that the height layer already holds.
- **Summit junctions (P10).** Before splitting the map into squares, count both ends of each way
  inside each summit's plan radius. Count a loop twice. A single ascent on one bed may use the
  mountain's spiral only when its other end belongs to no summit and its arrival belongs to this
  summit alone. A descent, a fork, a loop and a link between peaks need the map's own lines. Keep
  each arm once in its original direction. Sort junction arms by id in their existing slots,
  preserving unrelated ways. Identify each way by region and id, even across a shared edge. Use the
  same sampled curve as the tread in summit-relative meters on a common lattice. Take the minimum
  distance to any arm. Suppress rock bands inside the normal path clearance and bring them back over
  its fade distance. This shared protection makes no second tread. Each mapped arm keeps its own
  width, surface, grade and name. A cut spiral and this network are mutually exclusive. Check
  reversed input order, a shared stretch and two squares across the same pass. Both paths must meet
  on the summit, and a neighbor's identically named way must remain independent. Clearance alone
  never certifies walkability. Measure each arm again on the final ground.
- **Meant reader:** the terrain's splines or the rule that lays a road's ground, and the game's
  navigation as a hint.
- **Open:** a way's width and surface by kind are not in the data.

### Places and points of interest

- **What:** everything with a name that the game puts something on.
- **Form:** `places.json` (vector): `region` (id, level range, biome); `towns`; `places` (what the
  region must hold: `id`, `kind`, `at`, `ground_m`); `signs` (the points of interest: `id`, `kind`,
  `at`); `fields` (four corners each); `zones`; `thread` (the story's line from place to place).
- **Agreements:** **everything the game places is placed by an id of this file, never by a
  coordinate written elsewhere** (G3). `ground_m` is read from the height layer, never typed.
- **Meant reader:** the game's data (a quest, a spawn, a building names `<region>/<id>`), the
  in-game map.
- **Not carried:** a place's own level. An id on every sign, where one lacks: the export writes
  `null` for it and then lists `sign_ids` as not carried (the sample's signs all have one). None may
  be left when a region goes into use.

### A town's plot

- **What:** the level ground a town stands on.
- **Form:** in `places.json`, `towns`: `id`, `plot` and `ring` as boxes, `gates` as points,
  `ground_m` (the middle height of the ring's ground).
- **Agreements:** the plot is level within the check's number; `cover.png` says 5 on the ring.
- **Meant reader:** the buildings' side (a plot, its level, the side of each gate) and the terrain
  (a level ground under the ring).

### Zones

- **What:** the zones the enemies' rules read.
- **Form:** in `places.json`, `zones.no_enemy`: each `id`, `around` (a place's id), `at`,
  `radius_m`.
- **Agreements:** a zone is a circle today. The place it rings stands in it with the room the brief
  asks, and no sign of enemies lies in it (P6).
- **Meant reader:** the rule that lays enemies: none inside.
- **Not carried:** the enemies' zones themselves (polygons with an id, a level range, a density, the
  families met). The model holds two places of enemies a region and nothing else.

### Resource spots

- **What:** the corners of the rare resources.
- **Form:** `resources.json` (vector): `corners`, each `id`, `resource`, `spots` as points.
- **Agreements:** a spot is a point where the game lays a deposit; the basic resources are spread by
  the biome's rules and are no part of the map (P5). A draft names a tier's resource, not a matter.
- **Meant reader:** the rule that lays harvest nodes.
- **Open:** a spot carries no id of its own: it is named by its corner's id and its rank in `spots`
  (an assumption, to settle before a region goes into use: removing a spot renames the ones after
  it).

### Borders

- **What:** what the region ends on, side by side, and who owns each border.
- **Form:** `borders.json` (vector): `borders`, each `to` (sea, a closure, a region), `kind` (coast,
  arm, land, rock_face, mountain, mist). A land border adds `owner` (the region that holds the
  ground: the one opened first, or the frozen one), `length_m`, and `points`:
  `[east, north, the height of this region's ground]`, samples of the border's cells (8 to 11 m
  apart in the sample), row by row from the north. Another side adds its `side` and its `passage`.
- **Agreements:** one border, one owner (C4). The two regions' files give the same line; the heights
  are each one's own and agree within the check's number (C5).
- **Meant reader:** the assembly of the regions' terrains, which proves the junction: no gap, no
  step.

### Walkability (not carried)

- **What it would be:** slope classes of the heightfield (walked, climbed with effort, never
  climbed) and what a player cannot jump over.
- **Form it would take:** raster, 8 bits, derived from `height.png`.
- **What it needs:** the game's own limits as data (the walkable floor angle, the step, the jump).
  Until then the map holds a road and a path to a slope along their course (H4) and says nothing
  else: any slope may exist.

### Sight lines (not carried)

- **What it would be:** what must be seen, or hidden, from where.
- **Form it would take:** vector: pairs `from`, `to` (ids of places or levels) with seen or hidden.
- **What it needs:** a check that casts each pair over the heightfield. Today the model measures
  open ground (R10) and holds no line; a brief can already say `seen_from`.

## What is written today

| Layer                 | Files                                                                  | Written `[stage 1]`                               | Checked                              |
| --------------------- | ---------------------------------------------------------------------- | ------------------------------------------------- | ------------------------------------ |
| Height                | `height.png`, `levels.json`, `blocks.png`, `faces.png`                 | yes                                               | the heights' checks                  |
| Ground                | `ground.png`, `cover.png`                                              | yes                                               | none of its own                      |
| Water                 | `water.json`, `water.png` (the manifest's `water` and `water_classes`) | yes                                               | rivers, lakes                        |
| Vegetation            | `vegetation.png`, `woods.json` (a map that names its woods)            | the trees' density; a mask where no wood is named | the woods                            |
| Ways                  | `ways.json`                                                            | yes                                               | the slopes, the way in               |
| Places, a town's plot | `places.json`                                                          | yes                                               | places, plot                         |
| Zones with no enemy   | `places.json`, `zones`                                                 | yes                                               | the zone's check                     |
| Resource spots        | `resources.json`                                                       | yes                                               | the corners                          |
| Borders               | `borders.json`                                                         | yes                                               | the junction                         |
| Walkability           |                                                                        | no: the game's limits                             |                                      |
| Enemies' zones        |                                                                        | no: polygons, levels, density                     |                                      |
| Sight lines           |                                                                        | no: pairs and a cast                              |                                      |
| Vegetation density    |                                                                        | no: the biome's layers                            |                                      |
| A place's level       |                                                                        | no: its quests and enemies                        |                                      |
| An id on every sign   | `places.json`                                                          | where the data give one                           | listed as not carried when one lacks |

A region read back from a built game has no export: its layers are the terrain generator's own
answers. The proof of the export on the sample: the first region's layers written alone, then beside
the second region, are the same to the byte but `borders.json` (a land border appeared), `ways.json`
(a way through appeared) and the manifest (their sums, the state).

## What the engine's side must prove `[stage 2, not built]`

Written here so that the day it is built it is held to something:

1. A block's top in the engine is its `top_m` (within the terrain's own step), at a few points a
   block.
2. A river's water lies in its bed all along `course`; a lake stands at `level_m`.
3. Everything placed carries an id of `places.json`, `resources.json` or `ways.json`; a search for a
   coordinate written in the game's own data finds none.
4. Two regions' terrains meet along `borders.json` with no gap and no step, measured at every point
   of the line.
5. A region laid again from changed layers moves nothing of a frozen neighbor.
