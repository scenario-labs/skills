# Places, views, pictures and growth

For the meaning of _project_ and the method, relief and height rules, see [M, R and H](rules.md).
For banks, crossings and shared edges, see [Water, coast and borders](rules-water.md).

## Places

### Town access and bridges

**P1. A town stands on a level plot of the size the brief gives**, on its region's land, no river
and no lake through it, well away from the town of the region before (300 m by 300 m and 1200 m,
_project_). It is drawn from its ring, never as a symbol: a ring that does not fit its ground is
seen at once. Between a crossing in the low and a plot on a block, a road needs the run of its
climb: one town was first written on a terrace 27 m over its ford, and the room between the two
allowed a climb of 19 m at a road's slope. The town moved down a terrace; the road did not get
steeper.

**P1a. A road reaches the opening of the built wall.** Bind the mapped town, the common plan, the
entrances in wall order and their roads by id. Do not copy surveyed coordinates. In east and north
meters, rotate the plan by successive quarter turns and translate its reserved plot onto the mapped
one. Keep the unique fit of both the plot and the ring. Refuse ambiguity, a building outside its
plot, a move into another tile or an occupied site. The map gives the wall an opening belongs to.
The plan gives its distance along that wall. Replace the designated end of the road with the
transformed opening before the map is checked, drawn or exported. Require the road to approach from
outside. A gate without a road need not invent one. Carry the block once by the inverse old frame
and the new frame, turning the buildings' fronts by the same angle. Recompute the named occupants
and safe area from the moved block. On a second pass the coordinates must not move again.

For a separate gate model carried onto an existing road, the mapped opening anchors the model.
Measure the clear interval between leaves and posts at walking height. Its midpoint can be offset
from the mesh pivot. Transform that midpoint onto the road end and carry attached walls, threshold
and guard offsets in the same frame. Trace the final curve through the depth of the opening with the
player's capsule radius on both sides. Check dry support, then collision and access in both
directions. Remeasure the opening when the model changes.

**P1b. A bridge replaces one crossing, never all fords on a road.** Bind road, river and small
bridge by id. Refuse zero or multiple intersections of that pair. Check again on the translated bed
curve, since its control points can change. Turn the deck normal to the local tangent in the
direction of travel. Require its clear opening to fit the water. Exclude falls, upstream riffles and
downstream pools including their blends, expanded by half the wing width. Where necessary select the
nearest ordinary bed sample within one approach length along the stream. Refuse when none fits. Keep
the footprint of both ramps out of walls, yards and unrelated buildings and within the tile.

Split the road into two approaches ending at the two ends of the deck. A continuous road would carve
a ford through the masonry. For a cubic path use an extra collinear control beyond each straight
ramp, then measure the actual curve against the ramp width and water line. A pair of aligned
endpoints alone can still send a bend meters off the bank. Both pieces take the grade of the
original road. Verify the final bed, abutments, foundation, rise and ramp grades on the generated
surface. A plan fit alone cannot prove these.

**P1c. A bridge between regions follows the world passage.** Match a built pier plan by the passage
id. Leave proposals alone. The departure tile owns the deck. For a single-tile builder, require two
distinct endpoints on that tile, even when the approach road comes from its neighbor. Subtract the
tile center from both points in east and north meters. Put the named foot at the first point. Set
the bearing clockwise from north with `atan2(delta east, delta north)`. Preserve anchored
references. Rotate deck occupants from their original frame so that changes of bearing never
compound rounding errors.

At each end find exactly one distinct approach ending within one ramp length. From that endpoint out
to the end of the ramp, the sampled curve must progress outward and stay within one road half-width
of the axis. Keep the existing roads where they fit. An inland yard averaged over a cliff edge can
lower the departure into the sea. Use only the bridge seat to shape the ramps. Survey the two lips
along the axis at the true terrain resolution. Center the pier line on their midpoint and fit whole
deck modules. Each deck end must lie within one ramp length of both the mapped end and the approach
station. Reject a short false gap, missing rim or missing plan marks. Check ramp grades and the seam
separately on the final ground.

### Routes and destinations

**P2. A region is entered on the side of the region before it**, and its way in reaches both
grounds. Where its story allows, its way out lies away from its way in: the region is crossed, not
walked back.

**P3. Every place a region must hold stands on its land, out of the water, on the level meant for
it**, with its reason in the sheet: why there. The same holds for every sign, a viewpoint first: one
map cell past a rim is still land, at the foot of the wall. Write `stands_on` in `places.json` with
the point, before the check runs: a block's id, or `low`. The check compares it with the block and
the height under the point on the generated ground, and prints all three for the sheet. The sample
was written before this key: its points are printed, not compared. _Born from:_ a viewpoint meant
for a rim at 92 m that stood on a ledge at 37 m, with no fault reported.

**P4. What is off the story stands off its thread** (a place for a prepared group: 150 m at least
from the straight lines of the story's places, _project_).

**P5. A rare resource is a trip, in a corner of the region**: spots of two to four, the next one 50
to 100 m further, none within 400 m of the town's plot (_project_). The basic resources are spread
by the biome's own rules and are not drawn.

**P5a. A named deposit must survive the final cover.** A projected wall foot may sit under an
overhang. Start from the original survey in the owning tile. Rank draws of the production sampler
deterministically on the accessible side of the mapped feature. Keep the resource and its objective
marker together. Preserve habitat, clearance and spacing.

Query the placed solids, excluding only the deposit being replaced. Require the brief's supporting
resources within reach and sweep a player capsule from the approach and back. A clear center can
still be cut off by a slab. Record the first admissible draw by its stable sampler index and source
digest. Reject stale bindings and repeat the survey when geometry or placement rules change. After
obstruction removal, count the surviving resources at both footprints and check interaction reach
with the new deposit present.

### Exclusion zones

**P6. A zone with no enemy may ring a place** (a brief's constraint): the first place of a game,
where a player learns, is not in direct contact with enemies. It is drawn and named on the picture;
the enemies' zones respect it. The check holds the room it keeps round its place and that no sign of
enemies lies in it. _Born from:_ a starting hamlet that serves as the tutorial.

**P6a. Moving a gate moves its exclusion zone.** After all plots and entrances have their positions,
gather them across tile boundaries in a common meter frame. Resolve each mobile pack's intended
center from its named anchor and original offset. Keep at least the brief's gate clearance. Its
distance outside each protected plot, gate disc and safe disc must also exceed the largest sum of
detection and pursuit of any one member. A pack that would see a player leaving safety spoils the
respite even if no member is inside the wall.

For each conflict use a bounded nearest-first search in the pack's own tile, keeping the entire
radius in that tile and clear of other packs. Use stable tile ids and pack order, then squared
displacement, north and east to break ties. Reject exhaustion before writing. Keep the original
offset for every moved group so a future shift can restore it. Preserve membership and level. Verify
the resulting ground independently for footing, water, crops, paths and actual safe boundaries.
Fixed deck and summit marks require their built geometry. For example, with a 15 m clearance and 2 m
search steps, a group 11 m due west of an entrance on the adjoining tile needs another 4 m west.
Move the gate back and the correction disappears.

### Regional constraints and access

**P7. A region may be held to the elements of another** (a brief's constraint): no new piece is made
for it, and its relief and layout stay free. _Born from:_ a region that had to change its whole look
with no new piece made for it.

**P8. A way enters a block straight and keeps clear of an edge.** A ramp reaches 1.6 times its
length from the crossing: a way that runs along an edge inside that reach stays at half height.

**P9. A built place stands on ground that holds it, and rock keeps off its radius.** Within a
settlement's radius and a margin (5 m, _project_): no ground a biome dresses as rock beyond what one
boulder takes (10 m2), and the lowest ground dry (half a meter over the sea). Where the ground is
leveled for it, the walls' masks and the aprons of fallen rock are kept off its radius and the
margin. The check counts it on the generated ground at the real cell: a coarse cell reads no rock
where a lip of 2 m stands. Its mend is the tool's (M8): the nearest ground that holds it within a
reach of where it was written (60 m): no rock at all, dry, level within a tolerance from end to end
(no lip under it), its radius inside its tile, clear of every other built thing by both radii and
the margin; the site is written beside the map and laid at the next writing of the ground. A
settlement that finds none keeps its fault. A place cut through a wall on purpose (a gate, a tower
on a cape's rock) says so and is said, never a fault. _Born from:_ a hamlet seen standing in the
rocks: 416 m2 of rock in a hamlet's 1256 m2, a wall's masks drawn through its yard; then the fires
of a camp carried from an older ground, one against a face, one astride a lip of 1.9 m, one on the
tide line, the first two moved by offsets typed for them.

### Site ownership and footprints

**One owner for a shared feature.** Several tiles can shape a summit. Find the one that emits its
anchor in world coordinates with the same margin as the generator. Reject absent or duplicate
owners. Express the entire encounter in the approach frame, including the yard, fire, rewards,
groups and facing. Preserve persistent identifiers and any progression tied to the feature. Remove
the old instances. Check access from the approach to each actual offset and back around the
obstacles. An anchor on good ground can still put a group on a cliff.

**Check the habitat before selecting sites.** On the joined, river-cut surface, count survivors
after each filter. When a windward rise is required, verify the wind bearing, sign and units on an
inclined plane. Compare the best rise with the requirement. Try other grid phases to separate a
missed sample from a lack of sites. If the remaining area fits in fewer patches than the number of
sites and each patch has diameter below the required spacing, the request cannot fit. Compare plain
weights with the mapped backshore and cliff. A coastal altitude ramp can exclude inland heath.
Restore missing biome relief from its source, respecting mixed boundaries, water, cuts, roads and
joins. The camp selector must never reshape a slope to make its own shelter.

**Keep ungraded rules late.** Restore current site rules and safety zones after loading early
heights. Key the finished result on placement and piece inputs. Group membership alone can stay in
gameplay data when it changes no footprint. Keep real grading and any masks used by road or rock
calculations in the earlier stage, even where a later operation restores heights. Compare clean and
cached outputs after moving a site inland, transferring it across a border and removing the last
rule. Include old and new fringes, displaced neighbors, paint, blockers and actors. An identical
second run should write nothing.

### Trail grades and clearance

**P10. A way is walked: it holds a grade and a step, and its bed is the tool's to grade.** Two
numbers hold a way of each kind: its grade over a stretch of its course (H4: 40 m), on the map's
model and on the generated ground, and its step, the rise a walker meets within a few paces (over 4
m of walk a road 0.58, the mark of a way nobody wore, a path 0.84, six degrees under what the walker
climbs; _project_), on the generated ground at the real cell. The grade alone lets a ledge of 6 m
pass as 0.15. Every way the ground holds is read, a mountain's own path with the map's, clipped in
plan at square edges. Join matching stubs of the same way, keep each summit arm's end fixed. Sample
every meter of cumulative arc from both ends, including steps across seams, on each square's own
heights. Rounding each segment to paces biases the slope. A point past the edge can carry a false
height. A way over its step is mended by the tool (M8), by what the step is. A lip, a ledge or a
bank is the bed's to grade: the bed takes the ground's mean over a longer walk, cut on the high side
and filled on the low one; the tool finds that length by grading the walk it measured as the
generator will, up to a most (24 m), the bed never further than a stated cut (3 m) from the ground
that stood; the answer is written beside the map and laid at the next writing of the ground, then
the ground is generated and read again. A taller step is a wall, and no bed crosses a wall: it is
the block's ramp to hold (its slope, its length) or the line's to go round; the fault stays and says
so. A massif that stands on steps is climbed by the map's way, carried whole with a ramp at each
face: a mountain cuts its own path on its own flank. If their combined descent is too steep, extend
the shelf to dry ground. Share one tapered profile across squares. Keep the summit. For a mean at a
tile edge continue the local grade by odd reflection over missing samples. Where a small pool would
cut a dry way, expose rock on the high side while retaining the bed, water level and drinking
approach. Verify the joined walk at full resolution.

**Clearance on a tiled trail.** Clip every segment in plan to the owning tile. Keep each return
separate and discard zero runs. Cast at both ends of each visit, with equal intervals along the full
curve no longer than the prescribed spacing. Use the grade check's bilinear ground reader at every
ray, including the final row and column. An exported point outside the tile only supplies direction.
Count half an interval at either end when measuring blocked length. Verify that reversal preserves
every station, adjacent tiles agree at the crossing and zero rays leave their tile. Cache the plan
and reader with the layers whose pieces can be removed. Reuse the samples across passes. Still
measure grade continuously through the seam and verify actual obstructions after placement.

**No loose rock on a way, by rule and not by hand.** Every rule that lays rock avoids one mask: the
way's half width, one meter more, and half the largest block besides, for it is the block's middle
that is drawn. Trees and bushes of the wayside keep their own mask. Rock had been allowed on 37.8%
of the samples of one region's ways, 0.2% after; four boulders had stopped a walk in the engine.
Tell it to the yards and to a place's inner ways too, and to **every** kind that lays rock (loose
blocks, ore, cliff pieces): one that did not read the mask was enough.

_Born from:_ a 16 m wall under a mountain path, then a pool that cut a 14 m step. Both are faults of
the map, and are settled in the map's data.

**P11. A yard keeps clear of a way's bed.** A settlement's yard is leveled after the ways and keeps
its level: a way that crosses its rim takes the rim as a step no grading mends (P10 names it and
takes its grade back). So a way stepping over a yard's rim is one more thing a site does not hold
(P9), read by the ways' own walk: the settlement is sited again by the tool, on the nearest ground
that holds it and lies its radius and the margin away from every way's trodden line, but the ways
that end in its yard: they serve it. A yard and a way never mend each other by hand: the way's line
is its author's, the site is the tool's. _Born from:_ a path that met the rim of a camp's yard, 3.8
m over 2 m of walk (51.2 degrees); with the camp sited on the ground of the real cell, the same path
walked 32.6 degrees.

### Woods

**P12. A wood is a place: it has an outline, a density and a reason.** A share of wood given to a
whole country lays one forest where everything looks alike, and a density turned down everywhere
lays the same forest thinner. A map names its woods: each an outline, a density (a share of the
biome's own density of trees: dense is the biome's, sparse half of it, in clumps, _project_) and its
reason, which is one the ground gives: a river's bank, a valley, a sheltered hollow, the lee of a
hill or of a scarp, a spring line, the surroundings of a place. Altitude is one more reason: dense
in the low sheltered ground and the valleys, sparse as the ground rises, none above a tree line the
map states, under its snow line. A wood stands nowhere else: beside named woods the check refuses a
country's own share, a blob and a river's reach (a wood nobody named), a wood with no reason, more
trees than the region says (the trees of a share of its land at the biome's full density), and a
dense wood deeper than 110 m from a clearing, a way or its own edge (_project_): a wood is crossed,
never endless. The open ground between the woods carries a lone tree (a few a hectare) and is never
bare: what dresses it is the biome's. The model rags a wood's edge and keeps it off the ways, the
steep, the water and the snow; the areas a sheet gives are the check's. The picture draws a sparse
wood as its trees stand, in clumps. The layer carries the density (255: the biome's own) and each
wood with its reason beside it. _Born from:_ one immense forest where everything looked alike, and
which had about three times the trees it needed. Nineteen woods: 49.1% of the land wooded at full
density, then some 19% wooded and the trees of 14%.

### Cave mouths

**P13. A cave mouth belongs at the dry foot of a real face.** Name the block and the possible
approaches. Resolve a side trip on two grids, keep the rock and the approach clear and export only
the surface site. [The rule, example and checks](caves.md).

## What a player sees

**S1. A region never reads as one biome.** It has countries, each a ground of its own with soft
borders between them; snow lies above a height; pools take a share of a wet country.

**S2. The sheet says what a player sees from each level**: the corridor from the low, the other tops
from a top, the whole country from a table, the planes on the way in. A far view is earned from a
top.

**S3. Mist is light: never a wall, never claustrophobic, and never the answer to flat ground.** The
relief cuts the view; the air does not have to. _Born from:_ a permanent light fog used to hide flat
ground, which felt closed in. _A proposal, never judged:_ the mist lies in the low and the tops
stand clear above it.

## Pictures

**I1. One painter.** One field of heights, of grounds and of water for the whole picture, then one
hand: one grain, one light, one family of signs, one lettering. _Born from:_ a map painted square by
square, which looked like the work of ten people.

**I2. Names and signs are data, in every language they are written in.** A picture is drawn in the
language asked; a map whose names lack it is not drawn, and the texts that lack are listed.

**I3. A lettering's place is judged by legibility alone.** A region's name that lies partly in the
sea is no defect, as long as it is readable and easy to understand.

## Growing

**G1. A region in use or in production is frozen**: its files and its ground do not move when a
neighbor is added or remade. **G2. A new or remade region takes its borders from its frozen
neighbors.** **G3. Everything the game places is placed by an id of the map's data.** Their reasons
and their proof: [`growing.md`](growing.md). A map in use changes like a map being drawn: by its
data, then through the one door (M9), its faults mended by the tool (M8).

## Rules that are missing

Not made up; each is a question for whoever directs the project, or a layer to come.

- **How steep is too steep to walk, on the map.** No number: any slope may exist (H4). The generated
  terrain is measured with the game's own walker (R14); walkability classes as a layer wait
  ([`layers.md`](layers.md)).
- **Where enemies stand and how dense**, beyond "no enemy round this place" (P6).
- **How often a place of interest is met** along a way. The first project noted an intent (a place
  in sight every 40 seconds of travel) and never measured it.
- **Where minor structures are wanted** (a ruin, a camp, a shrine by a road). Site checks can test
  the given constraints. The brief still supplies the distribution.
- **Vegetation density** by kind: the model holds a mask of woods and one share a country.
- **What must be seen from where**, as a check: a brief can say it (`seen_from`), nothing casts it.
- **How wet a biome is**, as a number the water's rule would read (W3 reads words).
- **How a valley floor goes down**: evenly, or by treads with a fall between them. The model blends
  it evenly between the heights written; no rule says where a floor steps.
- **How a way's ground is laid in the engine.** A path walked in a build read as steps along its
  ground: the map draws a way's line and its slope, nothing of its surface.
- **Whether a frozen region's names are frozen.** The first project left names out of the freeze (a
  language may be added).
- **A land border onto a frozen region** whose shore meets the new region's shore: see
  [`growing.md`](growing.md), "What is not proven".

## The ground of a built place: lived in or abandoned

- **A place says how long it is empty; one rule makes its ground.** The same plan of ways, yards and
  rooms wears two grounds. Lived in: earth where feet go, in blotches, over a fringe a third as wide
  as the way, wandering at two sizes. Abandoned: turf over all of it within decades. What men trod
  for centuries stays thinner and stonier, never bare; earth is left in patches of a meter or two,
  where a wall drips, and on the one path beasts and travelers keep to, a meter wide, wandering,
  broken by grass. Shrubs and ferns gather in clumps at the feet of the walls.
- **Know the weight at which a ground wins the blend and the weight at which grass stops.** A
  surface asked at 0.6 to 1.0 is a sheet from edge to edge whatever its fringe; a stony ground kept
  under the least weight of the rock layers thins the grass and calls no boulder.
- **What keeps trees off never keeps grass off**: two masks, or grass that reads the ground alone.
- **An outline traced from a building's volumes is not a wall's foot.** Its sides fall short, and
  taken for a foot it is bare to its last edge. Its width says whether it is a room.
- **Clear crowns, not trunks**: a tree whose trunk stands clear of a wall still puts its leaves
  through a buttress.
- **Earth stays inside the foot of stone** (0.3 m), so that no blade comes through and no bare halo
  rings a wall.
- **Turn the noise.** Value noise on the world's axes prints crenels round a town laid on the same
  axes.
- **A step of the ground under two samples wide, on a line turned to the grid, has teeth.** Keep it
  for what a wall hides; give every free end of a terrace a bank of earth, one and a half times as
  long as it is high. **A bank left bare is a smooth gray face**: ask rock and shrubs for it in the
  same request. **An earth bank asked at 45 degrees is a cliff to the generator**: let each bed say
  up to which slope turf holds it (`hold_deg`), and it is grown over: 80% of its face was in the
  cliff's zone, 4% after.
- **A bed says what holds its sides.** Until the wall that holds a cut is built, the side is a slope
  of earth; named as standing too early, it is a smooth band with nothing before it. The wall and
  the word go in the same laying.
- **Measure it**: square meters over the blend's weight, those under stone apart, and the longest
  straight run of the edge, before and after, from the masks alone. Seven sites: 5,799 m2 of earth
  to 445 on the largest church's, 15,698 to 1,020 on a harbor's. Seen in the engine on three: the
  turf is back, earth stays in paths and patches.
