# The rules of landforms: R13 to R24

The second half of the relief rules: each kind of form, with its reason and the correction it was
born from. The method, the relief as a whole (R1 to R12), the heights, and what _project_ means:
[`rules.md`](rules.md). The rock itself, its forms and the ways back up a wall (R25 to R27):
[`rules-rock.md`](rules-rock.md).

## Walls, pockets, massifs, fallen rock

**R13. A wall steps back where its rock is weak, never as a stair.** This is a rule of the ground
the engine is given, written by the tool that turns the map into terrain data; the map's outline and
height do not move. A ledge runs on a weak bed the map names ([R25](rules-rock.md)); between two
ledges the wall is one face. How the rock is laid on a tall face then decides:

- _Walls read whole, story over story_, as scenario-unreal-cliffs lays them: nothing is added. The
  ground gives one face from ledge to ledge, however high.
- _Pieces sown a row at a time_: a row covers one height of face (a _tier_; _project_: 12 to 19 m),
  and what stands over it is bare stretched relief. There, a wall over a tier and a quarter is cut
  into risers with ledges. The lowest riser keeps the map's line, and each one over it stands a
  ledge further in. The rest of this rule is for that laying alone.

_Born from:_ the first render, risers of one height set back by ledges of one width, read as a
staircase or a ziggurat. What breaks the regularity, each a number a project sets:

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
_Born from:_ a player held in a hole ringed by cliffs. A walkable slope a small meter wide is enough
to climb back in some cases; in others the hole is filled.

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
  least ground, and it bows as a gully does: never a straight stair. _Its width_: a small meter is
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

**The foot of a range is never told lower than the floor of the hung valley it closes.** _Reason:_ a
moat stays between the two, and who falls in does not climb out (R14).

**A high plain that ends over a lower country has a crest of its own.** Tell it with the plain on
one side, and stand it on the older rock where that is higher. _Reason:_ else walkers fall off the
plain's back and do not return. _Gave_, with other mends: feet over 120 s from 14.7% to 3.3 (R27).

**A mass meant to stop feet is sheer on every side.** Low, its rounded end and the blocks at its
foot make a stair, and its whole head is walked: under some 17 m of height there (_project_).

**A shelf over the sea is closed by a crest sheer on both sides, with a spur run down into the
water.** _Reason:_ a wall along the edge alone lets walkers go round its end. _Gave_, on paper: 195
feet with no way back, then none.

**Where two valleys meet, one digs the join.** The side valley's floor starts outside the main one's
half width. _Born from:_ two that both dug there, and went 7 to 10 m too deep.

**A relief laid over an older one names every room and way inside its outline**, as its own or as
kept. _Reason:_ what it does not name brings the old ground back round it. _Born from:_ one room a
neighbor added later: closed pockets of 518, 317 and 274 m2, gone once it was named. Pockets under
that relief went from 10 to 1. Ask it again each time a neighbor adds a room.

**A room lower than its country has the country leveled to its floor first.** _Reason:_ else the
road that serves it runs in a ditch. **A room cut on top of a rock does not raise the country round
it.** _Reason:_ the cone it makes sends its own way down and up again, and leaves a pocket at the
low.

**A room's frame is never sunk to lower the ground round it**: the ways take their height from the
frame, and each one near it is dug as a trench. **Rock told inside a room stands on the room's
floor**, never on the range that was there: the old height kept under it made needles of 160 m, and
a floor lowered round it leaves it in a pit. Fill the gaps between blocks and walls that a walker
drops into and does not leave.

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
and how dense, never where. A heap that answers a scar, stone for stone, is the wall's:
scenario-unreal-cliffs. The zone is counted on the regions' ground, never judged on a sample plot's
view. A plot of tall walls held by eye; the regions, with walls of a few meters and wide blocks, had
most of it out of reach. _Born from:_ whole zones of fallen rock with no cliff around (76% of the
zone was out of the reach of any face).

**R17. A rise in sight: hills are spread with a cause each.** A tableland in steps can hold every
rule above (levels with their causes, no large flat zone) and still read as one band after another.
A step lifts the whole country with it and gives a walker nothing to walk towards. A rise is ground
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
_Born from:_ a region felt as linear and monotonous but for the few small hills at one end of it. A
walker stood 524 m from a rise in the middle and 1,244 m for nine tenths of the ground; with seven
hills of 20 to 28 m, 169 and 448 m.

## Foothills, shelves, faults, long massifs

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
2. Share a centerline in world meters. Thin to every fifth survey point and both ends, then measure
   the thinned line: under the minimum length, keep more points or refuse. Evaluate nearest segment
   distance d and cumulative station s on the entire line, including across tile boundaries. For
   length L, run A and half width B use `width = B * (1 + 0.21 sin(s/16) + 0.08 sin(s/4.7))` on each
   side. The floor rises by `0.36 (1 - cos(s/12)) + grade * max(0, A - min(s, L-s))`. Add wall slope
   times the excess of d over width. Only cut down to this ceiling. Fade the older shallow incision
   out and the new cut in by the cubic smoothstep of the remaining reach divided by apron width,
   clamped to [0,1]. Expose the steep sides to the cliff kit. Leave the floor clear.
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
- Resolve each ring counterclockwise from its westernmost then southernmost vertex. Trim exposed
  convex corners along their bisectors. On long walls split the rock at separated projections of
  low-ground controls. For each reach choose the lower control that maximizes drop times outward
  distance divided by squared distance plus squared influence radius. The nearer side of a dipping
  bed can wear further. A backed wall gets only basal weathering. Use the along-wall component to
  lean the recess towards the outlet, and its normal component to splay the shoulders. Keep the
  projecting spur where a field depends on the cap and room remains on its outer side. Never repeat
  a centered notch at fixed intervals.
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
  hypot(s,t) and E(x) = u*u*(3-2*u) for u clamped to [0,1]. Let w = E((r-.12)/.18) E((.64-r)/.33).
  The summit and outer apron stay fixed. For a closing range north of playable land reserve its
  interface. Find the northernmost land row in the whole swept strip (width 2*.64 times the east
  half width), expanding the search and the land clearance by two cell diagonals. Multiply w by
  E((north - protected north)/(.40 times the north half width)).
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

## Families of lines

**R24. A line of nature has a history: no comb.** Beds, cracks, creeks, dunes, ravines and terraces
come in families, and the first way to draw a family is a sine, a fixed step or parallel strokes.
_Reason:_ the eye finds a fixed step at once, on a map and from a summit, and calls the whole world
machine-made. _Born from:_ a first whole drawing in which six zones of twenty-five read as striped.

- Gaps follow a long-tailed law: most are narrow, a few ten times as wide. Never a mean with a small
  jitter.
- A band bends, splits, slides along a fault, wears thin and dies. Give each band a _life_ along its
  length and let the relief follow it.
- Lines that carry water gather: many small beds into fewer, wider ones, down to one or two mouths.
  Lines that open (cracks) start far apart, stray from their heading, taper, and stop where they
  meet another.
- Blocks are of every size, some joined, some split. A field of equal blocks is a comb in two
  directions.
- Two grounds mingle over 80 to 200 m with outliers of each in the other, unless a cliff, a gorge or
  water parts them. A room is never a disc, nor a road's turn an angle.
- Last, rain over the whole ground: the same erosion crosses every zone and ties them together.
- **Chance is seeded from the things of the zone, never read from the window drawn.** An index, a
  mask or a minimum taken on the window makes a zone drawn alone differ from the same zone in the
  whole.
- What people made keeps a geometry, and the geometry is damaged.
- **A range is not a hedge of teeth.** Two causes, both seen from the lowlands: a crest of one
  height, and one ravine to every hollow of the foot. Cure the cause, not the noise. Along the
  crest, summits and saddles far apart, with a line that wanders. At the foot, choose the outlets
  first, few (one to 300 or 400 m), and let every drop find its way to one of them: small ravines
  then join on the way down, and wide spurs stand between. More erosion on the old outlets only cut
  deeper teeth.
- A massif in the middle of the world takes its own seed, so that mending one range never moves it.

_The check_ compares the relief with itself at every shift and says the strongest answer. Ground of
pure chance gives about 0.53 in the middle and stays under 0.68 in 98 cases of 100: under that bound
the number says nothing and the eye decides. Judge the bare relief, without colors, trees or names.
An even wood hides ravines as surely as fog.
