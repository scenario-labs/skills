# The rules

These rules grew out of map reviews and playtests. Each entry describes the reason for the rule and,
where useful, the failure that prompted it. Numbers marked _project_ are examples. Set them in the
target project's brief.

Which check holds a rule: [`checks.md`](checks.md). The keys named in `code` are those of the
sample's data ([`../assets/sample/`](../assets/sample/)).

Read the section that covers the decision. This sheet holds [method](#method), [relief](#relief) and
[heights](#heights) (M, R, H). See [water](rules-water.md#water) and
[coast and borders](rules-water.md#coast-and-borders) for W and C. Use
[places](rules-places.md#places), [views](rules-places.md#what-a-player-sees),
[pictures](rules-places.md#pictures) and [growth](rules-places.md#growing) for P, S, I and G.
[Open questions](rules-places.md#rules-that-are-missing) remain with the project owner.

## Method

**M1. The map is data, never a picture.** A picture is drawn from files and never read back; an
image model decides nothing. _Reason:_ asked to add an area to a painted map, a model reinvents the
whole map, and a picture says nothing to whoever builds the terrain.

**M2. Everything is anchored in the world's meters and seeded by region.** Every noise is read at
world positions. A region draws the same whatever the frame, the scale and its neighbors. _Reason:_
a shore must be the same on the region's own picture, on a neighbor's and on the world's; and the
cost of one region must not grow with the number of regions.

**M3. A draft is broad shapes and a mood.** Every meter of it is retouched at the region's own pass,
and nothing is built from a draft. What it fixes is what a neighbor needs: which water or which
ground a region ends on, on each side. _Born from:_ regions built one at a time ended on temporary
borders because neighboring regions had yet to be designed.

**M4. A rule is measured; the number is a floor, never the judge.** _Born from:_ a relief of mounds
measured 1.1% of flat ground against 3.0% for the relief that replaced it: lower, and wrong. The
picture, then the region walked at the player's height, judge.

**M5. A reason for every landform and every place**, written in the region's sheet. A thing with no
reason is removed. _Born from:_ the placement of new relief looked arbitrary.

**M6. One rule for where a built thing stands: the game's.** Once a region is built, the map reads
what stands from the game and calls the game's own check; a margin used to draw points not built yet
is never kept as a second rule, and a plan's layer is removed the day its last thing is built. _Born
from:_ a plan kept beside the game drew groups where none stood, and two rules contradicted each
other on seven of them.

**M7. A rebuild costs what the change is worth.** A region's ground is kept under a key of what it
is made from; names, signs, the legend and a language are laid over it. Tune one region at a coarse
scale; draw the world once.

**M8. A fault has a mend the tool computes; nobody corrects a region by hand.** When a check finds a
fault whose answer can be measured (a river's head with no cause, a settlement on ground that does
not hold it, a hollow no walker leaves), a command of the tool computes the answer by one rule, the
same for every region, and writes it beside the map's data, in a file the tool owns and every reader
lays. The map's own files stay what their author composed; the computed part is made again by the
same command whenever the relief changes, and a computed answer made for data that have since moved
is laid nowhere and said by the check. A fault with no answer the tool can compute stays said: it is
never dressed. _Born from:_ nine river heads moved by typed coordinates and two settlements by typed
offsets, each right on the day and each stale at the next change of the relief. Record each
placement decision as a reproducible rule. Run on the same maps, the tool gave eleven heads and
three sites in seconds, none typed ([`checks.md`](checks.md), "What the tool mends").

**M9. A change of a map goes through one door.** One command follows any change of a map's data: the
mends, the check in every world that holds the map, its picture in each language, its layers, the
picture of each world that holds it. It makes only what is stale, each part in a process of its own,
says what each cost, and writes beside the data from which data each part was made. A second command
says in a second what was left behind, and fails: it is what a commit runs. A check that does not
hold stops the map there: nothing is drawn from a map with a fault. The sheet is a session's work:
the door holds it stale until it has been read against the check's lines. A change of one region
costs that region and the worlds' pictures. _Born from:_ three jobs that changed maps' data, each
with its own trial, and left the pictures, the sheets and the layers of the day before. A reliable
update must refresh every affected view from the same data.

## Relief

**R1. Relief is the land's structure: levels, not bumps.** The model has no key for a hill, a cone,
a ridge or a bank beside a river. _Born from:_ a first relief made of primitives that each push the
ground up from under it. the bumps read as buried objects instead of plateaus.

**R2. One reason for the whole region**, said in a few sentences before any outline: a raised reef
cut into blocks by its channels; a tableland in steps with the tables its scarps left; lava sheets
broken by faults; a coast cut in terraces under one hard bed. It gives the levels and why each
stands where it does. A marsh too has a reason: look for a plausible natural explanation for each
change of level.

**R3. A plateau is an outline and a height.** Its top is nearly flat and walked on (it rolls by 2
m). Its edge is a rock face of one width whatever its height (8 m of run). Its outline is written as
a polygon with straight sides and corners, because rock breaks along its cracks; the model adds
lobes, teeth, and gullies square to the edge. The higher of two wins: a table stands on a bench. A
sunk one lowers the ground: a basin, a pit.

**R4. The levels of a region have different heights, and each plateau's height has its stated
cause.** The cause is a field of the plateau's data (`cause`): which bed, which fault's throw, which
terrace of which river or sea level, which flow. The same cause explains the neighbors: two blocks
of one bed share its height; a fault's throw is the same all along the fault; a tilted block follows
the bed's dip. _Born from:_ a marsh whose blocks nearly all stood at 20 m and a tableland whose
valley floors all stood at 72 m. Let geology explain why neighboring regions have different
elevations. The check refuses a region whose blocks nearly all share one height, and lists a level
with no cause.

**R5. Heights come in families, never as noise.** Fifteen tops at fifteen unrelated heights gave no
level to the eye. What groups heights is their cause: the remnants of one bed read as one level, and
the steps between beds, throws and terraces give the variety. R4 and R5 hold together: different
heights, each family one cause.

**R6. Bold: high zones.** Each region has several tables that stand as high over their ground as its
reason allows. The reference of the kind in the first project: 300 m by 195 m, 32 m over its ground,
walled all round by a face that rises in 6 m of run (as built; the model's default is 8), its
outline ragged by 7 m at a wavelength of 55 m, one breach, a ramp 112 m long at 10 to 18 degrees.
_Born from:_ the early terrain flattened even dramatic features. What made a model timid, found and
removed: heights blended from points (two levels 30 m apart gave a slope of a few degrees: the blend
now carries the low ground alone); a table that spent half its radius on its slope and multiplied
its top by a noise (a dome); heights of 10 to 30 m where 20 to 125 m were meant; a roll that was the
main relief of a plain; a shore ramp that pulled every height near a coast down to the sea; a low
and a high ground painted one color.

**R7. Every plateau is climbed, and the way up is seen.** A ramp where a way crosses its edge (cut
along the way's own line), the breaches of its data, its gullies, or a side where it meets the
ground. A rock no way climbs says so in its data. Never a closed ring, never an invisible wall.

**R8. Sheer sides and gentle sides.** A plateau is not reached by a passage alone: a tilted block
(`low_m`, `dips_to`) is a slab, sheer where it stands over the ground and with no face along the
whole side where its plane goes under the ground it stands on. Give it a low height under that
ground, or it touches it at one corner. A sheer ring all round is the exception: a town's table, a
wall that closes a region, a camp to take, a sea stack. _Born from:_ consider several plausible ways
to reach a plateau. Two limits, measured: a slope under 0.04 reads as level ground in the
open-ground measure, and a gentle side widens the flat zone of the ground it comes down to (one
bench, tilted, took its region from 1.5% to 8.1%: it stayed a bench).

**R9. Summits are massifs, where the region has a reason for them**: a summit with its foot, its
spurs and its gullies, in steps when its rock is bedded. Never a cone on a plain.

**R10. No large flat zone.** A player must have planes before him and zones that cut the view. From
every standing point, at eye height, along 16 directions: the stretch of land seen before the view
is cut by the ground, by a change of level of more than 8 m, or by the land's end. A point lies in a
large flat zone when half its directions are open over 200 m; 5% of a region's points at most may
([`checks.md`](checks.md), "Open ground"). A top of a few hundred meters is wanted and passes; an
unbroken plain fails. Where the ground is too open it is cut by a channel or a table stands on it,
for the reason the region gives; never a mound. _Born from:_ players needed distinct terraces and
breaks in elevation to orient themselves.

**R11. The low ground comes down to the sea in its own way; what stands over it ends in a cliff.** A
shore width in the data (15 m: a cliff; 70 m: mud and sandbanks) lowers the low ground alone. An
island of sand keeps its cap; an island of rock is a plateau.

**R12. A plateau is laid after the lower ones it stands on**, and 40 m from a town's plot. A ramp is
as long as the drop it finds when its block is laid: a table laid before its bench gets a ramp cut
for the whole drop, and the road is left at twice its slope. A plateau that overlaps a plot's corner
lifts the plot. And the levelling of a town's plot acts on the level the town stands on, alone:
reaching past its block's edge, it lifted the channel under the face, and the river there climbed
1.8 m.

**R13. A wall taller than its rock dresses is tiers, and the tiers are a rock's, never a stair's.**
This is a rule of the ground the engine is given, written by the tool that turns the map into
terrain data; the map's outline and height do not move. _Reason:_ rock pieces are seeded on the
plan, and a face is a band a few meters wide on the plan whatever its height: one row of pieces,
bare stretched relief above it. So a region says the height one row of its rock covers (a _tier_;
_project_: 12 to 19 m), and a wall over a tier and a quarter is cut into risers with ledges, the
lowest riser on the map's line (what lies at the wall's foot does not move) and each one over it a
ledge further in. _Born from:_ the first render, risers of one height set back by ledges of one
width, read as a regular staircase; vary the setbacks. What breaks it, each a number a project sets:

- _Unequal risers_, drawn from the block's name: short ones (0.5 to 0.65 of a tier) and tall ones
  (0.9 to 1.3), a short one alone or in a pair, each wandering by a tenth along the wall. No riser
  passes a tier and a half: what one row of pieces covers.
- _Ledges that pinch to nothing_ over a share of their length (a quarter), so that two risers stand
  as one face and part again; only where that face stays under a tier and a half, and never two
  ledges at one spot. Elsewhere a ledge keeps a width (3 m at the least, 9 m at the mean, wandering
  by half).
- _Each riser's line its own_: re-entrants and buttresses on a scale of 10 to 40 m drawn for that
  riser alone, never the outline moved in. A corner of the outline that stands out is rounded and
  cut back by each tier's own draw: a corner is where a stair shows most.
- _Scree that bridges a ledge to the next_ on a small share of a riser's length (an eighth): a cone
  at scree's own rest (32 degrees) cut back into the block, which the ground wears, not the rock.
- _Slopes_: a share of a block's walled length (a third at the most) comes down by a slope under the
  angle from which ground is rock, where nothing the map places stands in its way (R8).
- _A way up_ follows the ledges, or cuts each riser as a notch no wider than a road asks, each riser
  crossed where the way's floor reaches it; never a trench through the whole staircase.
- A block too small for its ledges takes fewer, taller risers, then narrower ledges; what is left
  taller than the rock dresses is named by the check ([`checks.md`](checks.md), "Tall faces"), and
  is the map's to solve (a wider block, a lower one, a slope). Every noise is read at world
  positions and seeded from the block's name (M2): a wall astride two terrain tiles is one wall.

**R14. No ground a walker can enter and not leave.** A rule of the generated terrain, like R13:
measured on the ground the engine is given, at its real cell, and mended by the tool that writes it.
_Born from:_ identify and repair pockets a player can enter but cannot leave.

- _The walker is the game's_, never the map's: the angle of the steepest floor it stands on, the
  height of its jump, the width of its body, whether it swims, each read from the game's own data or
  code and written in the tool's rules with where it was read (_project_). The tool reads the game's
  data again at each run and says a number that moved.
- _The moves._ A sample is ground to stand on when its slope, read on a meter, is under that angle.
  A walker goes both ways between two neighboring samples to stand on (at a cell where two such
  neighbors can differ by more than the jump clears, this no longer holds: the tool refuses the
  cell). It jumps from one sample to stand on to another close by that stands no higher than a share
  of the jump's height (the body must clear the lip). **A drop is one-way**: it goes down to any
  neighbor, by a fall or a slide on what it cannot stand on, and never up to or from such a sample.
  Water it swims is crossed at the water's level and left where the bed comes up to stand on, never
  by a jump; water it does not swim is ground: its bed.
- _Where it comes from, and must come back to_: every way of the map, every start, every town's
  plot, and the outer edge of what is measured (the next region's walker). The measure takes a band
  of the neighboring terrain with the region's: a pocket astride a border is seen whole.
- **A pocket** is ground a walker reaches from those and from which no chain of moves brings it back
  to one. Each is a fault that says its tile, its spot (its lowest sample), its area, its depth and
  its lowest lip: the lowest sample to stand on, beside it, from which a way is reached. Under a
  least area (a few samples across: the slope read on a meter is then the mesh's noise, and the body
  has no room to be in it) or with a lip no higher than a step, it is counted apart and is no fault.
- _Ground no walker reaches at all_ (a table with no way up, a stack) is said apart and is never a
  fault: the map may mean it (R7 says which blocks are climbed).
- **Two mends, by rule, written as data and laid by the terrain generator**; none is drawn by hand
  and none is a word of one region. _A fill_, where the pocket is small and shallow (two numbers):
  its hollow is raised to its lowest lip, a hand over it, inside its own outline; a silted hollow.
  _A way out_, everywhere else: a gully along a line from the pocket's floor to ground that comes
  back to a way, its floor rising at a grade well under the walkable angle (the mesh's noise must
  not break it), cut where the ground stands over it (a gully's own sides) and filled where it
  stands under (a cone of scree at its rest); among the lines that hold, the one that moves the
  least ground, and it bows as a gully does: never a straight stair. _Its width_: about a meter is
  the least a body asks; on a mesh the samples beside a gully's sides are too steep to stand on
  (their slope is read on a meter), so a floor keeps three samples to stand on only when it is four
  cells wide. _A pocket whose floor is a lake's bed_ gets a landing: the same line, from the bed of
  that lake alone, which comes out of the water before it leaves the lake's outline (no dry notch
  under the water's level beside it).
- _What a mend never touches_: a river's bed (a river never climbs, W1), a lake outside a landing
  (W5), a town's plot (P1); and what a mend does at a point depends on that point and on the ground
  there alone, so two tiles that hold one mend stand as near each other on their edge as before
  (C5). A pocket no line answers is named with its reason and left: it is the map's to solve.
- _The mends are found on the ground with no mend_, then laid, then the ground is measured again; a
  mend may leave a small pocket of its own, which the next round answers. The file of mends says the
  map and the rules it was made for, and nothing of it is laid once they moved.

**R15. A massif in steps reads as a mountain, never as stacked plains.** A massif names its steps,
from the foot up. A shelf (the ground of a step between its own edge and the foot of the next face)
is measured against the face that stands behind it, along the next step's outline as written: five
faces wide at the most in the middle (the median), six at its widest (the 90th centile); the last
table is three tenths of the massif's width at the most (_project_). At five faces the flank climbs
one in five from shelf to shelf; wider, a walker on a shelf stands on a plain with a wall far off. A
summit's height is the last step's plus the massif's own dome: a summit brought down by the dome
moves no face, and each face stays one tier of the rock (R13). The outlines are the author's, and a
shelf over the rule is the tool's to draw (M8): from the top down, the last table untouched, a point
of a step's outline further than three faces from the edge of the step above keeps half of what is
over, 5.2 faces at the most, on the line to the nearest point of that edge (_project_). If any shelf
fails, fit every shelf once from the top down. Repeat on each shelf while it fails, up to eight
passes, before advancing to the next lower one. Skipping a compliant crown on that first pass can
move a lower wall and its spring by a whole shelf. Use the common integral coordinate divisor of all
control vertices as a snap grid if at most one tenth of the protected width, otherwise 1 m. Sample
the smooth closed upper edge at intervals no longer than the lesser of the snap grid and 2 m. Round
moved coordinates to the grid, ties to even. Keep inputs separate from fitted rings and recompute to
check them. Only restore old sketches behind a proven result when the fit gives back every vertex.
Recheck springs (W8), resource spacing (P5), ramps (P10) and the next real terrain.

Where a bed meets a slope, keep true signed distance to its foot and a separate weight. A face fades
from zero at 1.5 m of rise to one at 4.5 m by smoothstep (_project_), reduced by the fractions
graded as fans or scree cones. Ignore absent faces before choosing the closest foot. Weight the
face, apron, crest and exclusion by that presence. Moving the foot inland to hide an absent wall
creates a ring on broad flat tops and changes the ground a bench can use.

**R16. Fallen rock lies under a face and nowhere else.** Fallen rock is a zone of the ground as it
is finally made, never of a wall's line: it lies on the low side of a face tall enough (steeper than
a walker climbs, dropping more than a heap of rubble stands), no further out than the face is tall,
thinning to nothing at that reach. A rule that gives every wall one apron, or reads a foot where no
wall stands, strews rubble on flat ground. The ground's check counts the rubble out of any face's
reach, tile by tile, and it is a fault (25 m2 a tile, _project_). A biome's layer says which pieces
and how dense, never where. The zone is counted on the regions' ground, never judged on a sample
plot's view: a plot of tall walls held by eye while the regions, with walls of a few meters and wide
blocks, had most of it out of reach. _Born from:_ rockfalls appeared far from any cliff (76% of the
zone was out of the reach of any face).

**R17. A rise in sight: hills are spread with a cause each.** A tableland in steps can hold every
rule above (levels with their causes, no large flat zone) and still read as one band after another:
a step lifts the whole country with it and gives a walker nothing to walk towards. A rise is ground
that stands over its country: 12 m and more over the land's height smoothed over 250 m (_project_),
which a hill, a massif or a tall table is and a step never is. The check measures on every region
how far a walker stands from the nearest rise (the middle, nine tenths of the ground, the furthest)
and holds the region whose data say so: nine tenths of its ground within 500 m of one (_project_). A
hill is the model's massif at a small size (a foot, spurs, gullies), never a mound, and it says its
cause: what it hides, what goes round it, what is discovered from its top. Hills are composed in
groups, single ones and open stretches between: the spread of their nearest-neighbor distances
(standard deviation over mean) is 0.25 at the least from five on (_project_); a grid reads 0. A hill
keeps its foot clear of a block's edge, a way, a river and a resource spot, or says why it sits on
one, and it is no lower than the least mountain the terrain generator makes (a hill of 14 m stopped
a whole region's trial: the map's check did not know the generator's 20 m). The hills are their
author's: the tool measures and refuses, it lays none, for a hill laid by a mend has no reason.
_Born from:_ a long stretch of terrain lacked distinctive landmarks. A walker stood 524 m from a
rise in the middle and 1,244 m for nine tenths of the ground; with seven hills of 20 to 28 m, 169
and 448 m.

**R18. Build the foothills as one continuous climb.** A traveler should feel the approach to the
range between the terraces as well as on them. Give the range a foot outline, a profile of elevation
against signed distance from that outline, and a low surface at the borders. Use positive distances
in front of the foot and negative distances behind it. Interpolate between the profile knots. Keep
the low shore through its protected band. Beyond the band, limit the rise from that shore by a grade
that can grow steeper near the foot. A rise of 90 m at a limiting grade of 0.30 needs at least 300 m
beyond the band. If it does not fit, set the foot back or revise the profile. Hold the coastline and
the approaches to other regions. Apply the climb across the interior, including both flanks.

Sample this surface on a regular metric grid. Solve for the level controls using the same blend and
reach as the terrain consumer. A control can influence the whole region. Write the solved controls
to the terrain projection and measure the residual between controls ([checks](checks.md), R18). A
fixed row of hand-tuned altitudes cannot reproduce the slope after the foot moves.

Let hard beds take their elevations from the slope beneath them plus a local offset. A slab can
follow the height of the shelf it leads to at one end and dip towards its approach at the other.
Keep a town on a level tread with room for its approaches. Check the combined heights against the
shore limit (R19), walking grades (P10) and the height budget for the summit and closed edge. Keep
any wall behind the summit distinct from the playable ascent. A closed range is land when measuring
distance to sea. Put the tree and snow lines in elevation data so they cross country boundaries
consistently.

**R19. A coastal shelf dips towards a low shore.** Where the brief limits high sea cliffs, give the
allowed height above sea level, the width of the protected band and the smallest drop that reads as
a face, all in meters. Work from the true sea mask, after assembling neighboring lands and the
mountain closing the world. Neither a land border nor the foot of that mountain is a coastline.
Measure the highest dry mainland point in each sector. Count the islands and the enclosing range
separately. A high inland bed extending to the coast calls for a seaward dip. Cutting off all
heights at the same value gives a flat ledge.

On a common metric lattice compute distance to sea. One tested transfer samples a 2 m mask every
fourth cell. Keep a weight of one in the band and for one lattice diagonal beyond it so bilinear
interpolation cannot open holes in the band. Fade to zero over a third of the band width with
`1 - u*u*(3 - 2*u)`, where u runs from zero to one. Store the origin, row direction, spacing,
dimensions and weights once, and share this lattice across tiles. For each raised block, evaluate
its tilted top and local relief first. Given ceiling C, face drop D and local top h, let
`x = max(0, h - (C - D))`. The fitted top is `h - weight * x*x/(D+x)`. This leaves the lower beds
and inland high ground intact. Within the band the taller beds approach C from below, preserving
their order and the variation on each bed. Read this same surface for ramps, spot heights and
terrain.

The ceiling applies to all regions in the brief, including those with no raised shelf. Check the
final surface even when there was no bed to fit. A dry town footprint that touches the band needs
the same treatment across its full extent. An inland median used to level the ring would otherwise
lift its coastal side again. For each such rectangle take the lesser of the true sea distance and
the band width plus distance to the rectangle. Use that distance in the weight above. Keep the plot
bounds, gates and nominal bed fixed. Do not extend this treatment to a plot entirely inland or on
another region's ground.

Anchor the lattice at the first cell center of the world frame. A crop starts on the first whole
stride of that lattice inside its extent. Reject a fractional cell offset. Two frames with different
origins must give identical weights **at identical world points** on their shared bed. Test two
offset frames on a winding inlet and a town straddling the band. Recheck gate approaches, level
ground and nearby cave backing after grading the ring.

Check the coast and shared borders for movement, compare heights outside the falloff, and verify the
band again at finer resolutions. A valley, a mountain or low ground that still exceeds the limit
needs its own cause addressed. A tableland rule cannot certify it.

**R20. Open one high fault arm and keep the surface traversable.** An open rift is a subsided strip
of rock between two scarps. A thin dark stroke alone cannot tell the terrain generator how to cut
it. Work from an existing fracture and a request that names the geological cause, minimum length and
depth, absolute floor, wall and ramp grades, half floor width, reach, blending apron, road clearance
and both captions. Use meters, rise over run and a common world origin. See the
[slab](../assets/sample/open_fault.json).

1. Survey the intact bed at 2 m. Sample each smoothed fracture at most 2 m apart. Keep contiguous
   reaches above floor plus depth, further than reach plus two cells from water, other faults,
   region edges, town plots, signs and gathering spots. Add the specified road clearance to the
   separation from ways. Pick the longest qualifying reach in source order. The higher end plus 2 m
   less the floor, divided by the grade and rounded up, gives each ramp's run. Reserve at least the
   central third for the deep floor. Refuse an unsupported request.
2. Share a centreline in world meters. Thin to every fifth survey point and both ends. Evaluate
   nearest segment distance d and cumulative station s on the entire line, including across tile
   boundaries. For length L, run A and half width B use
   `width = B * (1 + 0.21 sin(s/16) + 0.08 sin(s/4.7))` on each side. The floor rises by
   `0.36 (1 - cos(s/12)) + grade * max(0, A - min(s, L-s))`. Add wall slope times the excess of d
   over width. Only cut down to this ceiling. Fade the older shallow incision out and the new cut in
   by the cubic smoothstep of the remaining reach divided by apron width, clamped to [0,1]. Expose
   the steep sides to the cliff kit. Leave the floor clear.
3. Give each end a mouth six meters inside the ramp toe, facing into the cut from its left bank
   along the strike. Inset from the wall by half the coarse cell diagonal plus 0.25 m, stopping at
   the axis. The future direction is metadata. No drop, underground play or exception to the
   trapped-ground check follows.
4. Trace the axis and check both mouths at 4 and 2 m. Test the tightest edges at 1 m. Require dry
   floor, median rim to throat at least the requested depth, and both ramps within the walking
   grade. Compare independent tile projections, including masks at identical world coordinates.
   Verify final walkability after terrain synthesis. Reject a crossing road or inundated floor on
   the sample. Repeat the fit from the same raw data and require identical results. On a synthetic
   inlet, read the same tilted bed from two neighboring tiles along their common edge.

**R21. Cut exposed shoulders of a bed towards lower ground.** A coarse block is the extent of a
layer. Repeating its straight sides or giving every table the same polygon silhouette hides the
difference between backed cliffs and spurs over a drainage basin. Use this rule where the brief asks
for weathered benches. It operates on the original meter-space ring before fine cracks, ramps,
spring siting or rasterization.

- Keep depressions, a mountain's nested steps and any bed sharing a segment of the region's land
  boundary intact. A cut at a shared rim can change a whole adjacent slope. Reserve the mapped
  approaches, ramp axes, town plots, wet ground and springs. Add the lateral extent of lobes, teeth,
  gullies and talus around cultivated or wet surfaces. Reserve the first drainage reach before
  searching for its source.
- Resolve each ring anticlockwise from its westernmost then southernmost vertex. Trim exposed convex
  corners along their bisectors. On long walls split the rock at separated projections of low-ground
  controls. For each reach choose the lower control that maximizes drop times outward distance
  divided by squared distance plus squared influence radius. The nearer side of a dipping bed can
  wear further. A backed wall gets only basal weathering. Use the along-wall component to lean the
  recess towards the outlet, and its normal component to splay the shoulders. Keep the projecting
  spur where a field depends on the cap and room remains on its outer side. Never repeat a centered
  notch at fixed intervals.
- Bound retreat by a physical cap and a fraction of the narrowest projected bed width. Reject
  intersections, preserve usable area and reduce displacement if necessary. Retain the source ring,
  settings and derived ring together. Recompute from the source on every mend. Compare that
  derivation on check. Drawing, layers and terrain translation consume this same ring. A shift in
  the input drainage must invalidate it.
- Test ring rotation, reversed winding, a changed lower outlet, a shared escarpment, a protected
  core and an invalid crossing. Compare straight reaches against the authored ring, then measure
  water, arable plots, roads and both sides of each join on the actual map grid. Report any
  remaining designed straight faces. Final terrain grades and collisions still need checking at
  playable resolution.

**R22. Carry a bent spine through an elongated massif.** A periodic set of spurs around a summit
still reads as a cone when every rib points towards the same center. A ridge can instead run along a
resistant bed, extend farther at one end and swing across the grain towards the local dip. Use this
model on selected mountains and inside closing ranges. Keep low knobs and stepped tables on their
own profiles. This is a geometric model of the structure, not an erosion simulation.

- Use the same axis, half widths, signed dip and local meter origin in every tile. One recipe
  selects a shorter half width of at least 150 m and elongation of at least 1.3. Dip is cos(turn in
  radians) on a standalone rise. On a closing range running west to east, read its foot one half
  length on each side and take tanh((north at east - north at west) / half breadth). These are
  reproducible defaults, not altitude or slope requirements.
- Divide each coordinate by its half width. Let s run along the longer axis and t across it. Set r =
  sqrt(s² + t²) and E(x) = u*u*(3-2*u) for u clamped to [0,1]. Let w = E((r-.12)/.18)
  E((.64-r)/.33). The summit and outer apron stay fixed. For a closing range north of playable land
  reserve its interface. Find the northernmost land row in the whole swept strip (width 2*.64 times
  the east half width), expanding the search and the land clearance by two cell diagonals. Multiply
  w by E((north - protected north)/(.40 times the north half width)).
- Read the undisturbed mountain at s - w*s*(.21+.12*s) and t +
  w*(.16*t+.12*dip*t*t+dip*(.22*s+.32*s*s)), converted back to meters. Use the same inverse
  displacement for a continuous enclosing wall. Carry these parameters in the level export.
  Recompute from the original axes on each change.
- Reject a reversed cell (non-positive Jacobian). Compare upper contour aspect, unchanged summit,
  foot and approaches, and the same samples in adjacent tiles. Check again on the final ground for
  hollows and unreachable paths.

**R23. Keep the closing wall on the mapped datum.** A chain of independent peaks added to local
ground leaves valleys where a world boundary should stand. When the world specifies a continuous
wall, export its line with absolute heights, seed, foothill displacements, inlets and any bent
spines. Evaluate the same surface in world meters at terrain vertices. Use the higher of the
existing ground and the mapped range. A proposed wall height limits how far a face can extend. It
does not raise the mapped summit.

- Carry the evaluator identity with its inputs. Keep the full lateral support of the base filter,
  displacement and distance field across tile boundaries. Account for the north direction and
  half-cell offset of the map.
- Keep the map and its evaluator fixed. At a discontinuity, center the generated face on the mapped
  outline. For a square placement window use signed chessboard distance at one rock tier per face
  run. This allows the full rise along an axis and the same rise across a window diagonal. Keep the
  conservative diagonal grade for Euclidean distances. Bound the outward apron by half the design
  height divided by that grade. Preserve the sea and cap the lift using the padded distance inland
  after reserving one face run for the shore.
- An underlying scarp can compound the slope. For each low vertex adjoining the lifted face, find
  the highest vertex within one full placement window in each direction. Support the low side up to
  that height less the allowed rise. Stop at the mapped height, apron or shore limit. Repeat until
  stable. Check all affected windows again on the final ground, including joins.
- Compare controls, translated levels, mountain surface and final heights at identical points. A
  median of paired differences need not equal the difference of two medians. Report absolute errors
  on both sides of the outline, including the shore, on a meter grid or finer. A mapped jump
  exceeding the allowed rise forces an absolute error of at least half the excess at one end. Report
  this conflict. Check water, route grades, isolated ground and shared vertices. Recheck the next
  region when it consumes a changed boundary.

## Heights

**H1. Every height is written once, in meters above the sea, in the region's data.** The sea is 0.
Nothing is typed on a picture: spot heights are read from the model.

**H2. A picture says the heights twice: by a number and by a tone.** A small spot height on every
level (each block's top, two on a tilted one, each stretch of low ground, each lake, each summit,
each town's plot); and one painter's rule for every region: the higher, the lighter; a rock face is
a dark band with its cast shadow; a shade lies at the foot of every drop, on its low side; a gentle
side has no face, so its tone fades. _Born from:_ the reader could not tell which plateau was
higher.

**H3. The heights hold together.** A river never climbs; a lake is level; where a face is drawn the
ground drops; a town's plot is level; two regions that touch meet at one height; no land lies under
the sea. Each has its number in [`checks.md`](checks.md). The first run of these checks on five
regions found paths drawn straight up a summit, a border 49 m apart in the middle, and a torrent
that dug under the lake it fed.

**H4. Any slope may exist where it has a reason.** The numbers a way is held to are what a way of
each kind is drawn at (a road gentler than a path: 0.45 and 0.70 over 40 m of its course,
_project_), never a prohibition of steep ground. A player may leave the way and climb. _Born from:_
a playtest where players could follow the road or take a steeper shortcut along the mountain.
