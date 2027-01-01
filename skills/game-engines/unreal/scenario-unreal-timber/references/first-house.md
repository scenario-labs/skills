# From one sentence to a finished timber house

The whole road for one house, with any mesh tool (Blender, a script in plain Python that writes
glTF, a modeling program). It says what to decide, in what order, with which arithmetic, and what
refuses the result. The reasons and the finer rules are in the pages it names.

**Status.** The trades it strings together were laid in the engine one by one
([houses.md](houses.md), [timber.md](timber.md)) or offline alone. **This road was walked once, by a
tester who had these pages alone: from one sentence to a log house under turf and snow, offline.**
The arithmetic was right at first use and the house stood on its first run; the matter of the wood,
small snow and the roof's edges were weak, and what failed is mended below. Section 9 has never been
walked from here. A figure marked (usual) is the trade's order of magnitude from memory; the style
sheet's figure replaces it.

## 1. Read the sentence: four decisions before any line

Write `profile.json` and `style.json` first (pages `profile` and `style-sheet` of
scenario-unreal-buildings). Without that skill, write down: who walks in and the size of the body,
the camera or none, whether one enters; then place, age, standing, climate, each `said`, `inferred`
or `default`; then three to seven signs, and what is never seen there. For a wooden house four
fields decide all the rest:

**The wood the place has decides the wall.** Look it up for the place and age; the table is a start,
not a style.

| What grows within reach       | Wall                                                                                                         | Why                                                                                                                                                                              |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tall straight conifers        | Logs laid level ([walls.md](walls.md), "Logs")                                                               | Much wood, few tools, warm                                                                                                                                                       |
| Broad trees, crooked or short | Frame with daub, brick or rubble ([walls.md](walls.md), "Timber frame")                                      | Little wood, spent where it carries                                                                                                                                              |
| Almost none: open plains      | Light frame, wattle and daub, plastered and whitewashed; or logs floated or carted in, for those who can pay | In the tree-poor southern steppes logs served "only for their frames, with wattle-and-daub infill covered by plaster and whitewash" ([Izba](https://en.wikipedia.org/wiki/Izba)) |
| A sawmill near                | Boards on a frame ([walls.md](walls.md), "Boards")                                                           | Sawn wood is cheap, a whole log is not                                                                                                                                           |

**If the sentence asks for a timber house where wood is scarce, say where it comes from** (a river,
a wood in the valley, the road) and let it show: short logs scarfed over a crossing wall, small
sections, old timbers used again, wood kept for frame, door and roof. Do not change the asked matter
in silence.

**Weather decides the roof.** Snow, wind, rain and what covers: section 4 of
[roof-water.md](roof-water.md) for the load and what lies; [roofing.md](roofing.md) for each
covering's pitch. Dry and windy: low, heavy or well pinned, short eaves. Wet: steep, wide eaves.
Deep snow: steep and smooth so that it slides, or low and strong so that it stays; never a valley
over a door.

**The cold decides the plan.** Small rooms round one fire, low doors, few and small openings, none
or few on the side of the winter wind; an unheated entry between the outer door and the warm room;
the stove or hearth inside the house, not against an outer wall: in cold climates chimneys tended to
stand "entirely inside the house to maximize heat retention" (National Park Service,
[sources.md](sources.md)). See [hearth.md](hearth.md). **Where a camera or a body asks for more room
than the cold does, the profile wins**: one large room, and the cold is then said by other things:
thick chinking, few windows, the stove near the middle, benches and bed off the floor, the unheated
entry.

**Standing decides the finish**: section 7.

## 2. The plan, on one sheet

Meters. `x` along the front, `y` into the house, `z` up, 0 at the lowest ground beside the wall. Say
the axes of the walls, not their faces.

| Field                            | One warm room and an entry (usual)                                          | A house of two warm rooms |
| -------------------------------- | --------------------------------------------------------------------------- | ------------------------- |
| Axes, length by depth            | 7 to 9 by 5 to 6                                                            | 10 to 13 by 5.5 to 7      |
| Plinth above the highest ground  | 0.3 to 0.6; wood no lower than 0.2 above the ground (a guide asks 8 inches) | the same                  |
| Floor to underside of what hangs | 2.2 to 2.6                                                                  | 2.3 to 2.8                |
| Door, clear                      | 0.8 to 1.0 by 1.8 to 2.0                                                    | the same                  |
| Window, clear                    | 0.5 to 0.8 by 0.6 to 0.9, sill 0.8 to 1.0                                   | the same                  |

- **If somebody enters, the profile wins over all of these**: least room, door, headroom, the free
  floor behind the door. Under a third-person camera a room is judged by its **share of cut views**
  (page `profile` of scenario-unreal-buildings, "What is worked out from it"). Without that page:
  - From each place the body can stand, swing the arm with its ball at 24 yaws and 3 pitches: the
    view 35 degrees down, 10 down and 15 up if the game gives none, a ball of 0.12 m. That ball is
    this measure's: the profile's `probe_m` rules.
  - A view is cut under about 0.7 of the arm, shut under about 0.4.
  - **Under a flat ceiling lower than pivot + ball + 0.7 arm x sin 35 the arm that rises is always
    cut**, a third of the views. For an arm of 3.2 m that is 2.9 m with a pivot at 1.5, 2.35 with
    one at 0.96. A larger room does not cure it: a shorter arm does.
  - A small house fails it: the sample's warm room is cut at 48%, its entry at 80%, where that
    project asks 30. Make it one room and larger, or write the exception, its share and its cure in
    the plan, as the sample does.
- Draw the rooms as boxes, then openings, hearth, stairs ([joinery.md](joinery.md), 4), then the
  roof's ridge along the long side. Every room is reached; nothing cuts a post, a truss, a purlin or
  the ridge.
- Put it on its ground: the four corners' heights, the plinth stepped along the slope, the door
  where people come from.

## 3. The arithmetic of the setting out

Everything hangs on the roof's underside. Take pitch `a`, depth between wall axes `W`, and let `d`
run inward from the axis of an eaves wall.

**Logs.** Radius `r`, flat or hollowed bed of width `b`.

- Rise of a course `c = 2 sqrt(r2 - (b/2)2)`: r 0.14, b 0.10 gives 0.26.
- Long walls: axis of course n at `plinth + r + n c`. Cross walls: half a course higher, so they
  start on a half log or on higher stones.
- **The first cross log is notched over the long sill like any other**: it would stand some 15 cm
  deep in it.
- **A sill lies on the joint between two courses**: clear sill = `first axis + (k + 1/2) c + frame`,
  on the axes of its own wall. A clear height of `m c - 2 frames` puts the head on a joint too. With
  the settling gap, the head may bite the log over it by half its height at the most. A sill placed
  anywhere cuts a log whole for a few centimeters and leaves a black slot under the window.
- Courses: enough for the last long-wall log to stand over floor + clear height. That log is the
  plate; its axis is `zp`.
- Underside of the roof boards: `z(d) = zp + r / cos a + d tan a`. Ridge at `d = W/2`. A round
  purlin of radius `q` has its axis at `z(d) - q / cos a`. It lies in a round bed in the gable: half
  its depth in the log under it, which runs on past it to the slope; the log over it stops on its
  ridge side, cut to its curve (worked out, not built).

**Frame.** Top of the plate's outer edge at height `zp`.

- Rafters of depth `e` rest there: underside `z(d) = zp + d tan a` with `d` from the outer face, top
  `z(d) + e / cos a`. The seat cut takes a third of the rafter at the most.
- What lies on them adds `t / cos a` for each thickness `t`. The eave's end is at `d = -eave`.
- A truss, a purlin, a ridge, a strut takes its height from the same line, never from a typed
  number.

**Under a slope** one stands where `d >= (body - knee) / tan a`, with `knee` the height of the wall
over that floor. At 50 degrees and a knee of 0.6 m a body of 1.9 m stands from 1.1 m inward.

Print a table of heights (floor, plate, ridge, eave, top of the covering, top of the stack) and read
it once against the sentence before making anything.
[`assets/sample/log_house.json`](../assets/sample/log_house.json) is one house set out so, with
every number derived; it is a form, not a style to copy.

## 4. The seven shapes

A timber house is seven shapes laid some hundreds of times. Make each a function of its measures and
a seed; three to eight variants of each; lay them by reference (instances, linked copies).

1. **Hewn timber**: a section w by h extruded along its own axis.
   - Stations along the length every 15 to 36 cm, uneven, no two faces at the same places; between
     two stations the face is a flat, hollow by 0.5 to 4 mm. Put three lines of points at each ridge
     so that it stays sharp.
   - Corners cut by a flat of 3 to 12 mm, nicked here and there; on one corner in three a length of
     wane (the round of the tree, up to a fifth of the side).
   - A bow of up to 1 in 200, a taper of up to 1 in 100, the section off true by 2%.
   - **Each end is cut by a plane**: slide every point of the end along the axis until it lies in
     the plane of the face it meets, `t = ((P - v) . n) / (axis . n)`. Then let it in by 2 to 6 cm.
2. **Log**: the same with 24 to 32 sides, a taper of 1 cm a meter (butt and top turned by turns),
   low knots, one to three drying cracks that run along it, 5 to 15 mm wide and a third of the
   radius deep, turning slowly round. Underside flattened or hollowed by `b`.
   - **The notch**: where a log crosses another of radius `R`, with `u` the distance from the
     crossing axis, no point of its underside is lower than `z_other + sqrt(R2 - u2)`, for |u| < R.
     Lift the points; do not cut with a boolean. Rows of points every 1 cm there.
   - Ends run 20 to 35 cm past the corner (usual), sawn or axed, their rings and cracks on a surface
     of their own; no two ends side by side alike (a split, a worn rim, one darker and wet).
3. **Board**: 18 to 35 mm thick, edges not quite straight, a cup of 1 to 3 mm, ends off square by up
   to 5 mm; one split in ten from an end. Nail heads at each bearing.
4. **Panel** (daub, brick, rubble): one closed body a cell, 2 cm behind the timbers' face, its edges
   run into them, its surface wavy by 5 to 10 mm over 0.5 m.
5. **Unit of cover** (slate, shingle, tile, sod) and its **patch** of 24 to 48 units on a closed bed
   ([roofing-build.md](roofing-build.md), "Laid as real pieces"). For straw, a patch of coat.
6. **Stone** of plinth, hearth and stack: scenario-unreal-stone, page `rubble`. Without it, each
   stone a rounded irregular block with split faces, 15 to 45 cm, touching its neighbors, lime or
   clay set back 1 to 2 cm. Never one box with a picture on it.
7. **Small iron and fiber**: pegs (25 mm, eight-sided, 5 to 10 mm proud), strap hinges, pintles,
   nails, rope, moss in a joint.

Points that two planes share are split, or every edge is rounded in the shading. Faces look outward:
check the enclosed volume, not the eye.

## 5. The pieces, in the order they are laid

**First the whole house in gray**, each sign of the sheet named on it, seen from 10 m and walked.
**Then one corner whole**, in its matter: sill, notch, joint, a window, the eave, the verge, a piece
of roof, **with the plate and the purlin that carry it**: an eave made alone lets the sky show over
the top log. Its faults are the house's: mend them there. Then the rest, step by step, each looked
at from 1.5 m and 10 m.

1. **Ground, plinth, hearth base.** Stones go 0.5 m into the ground, or 0.2 m under the lowest point
   beside the wall.
2. **Sills**, joined at the corners; floor joists let into them at 0.45 to 0.9 m, **and one on each
   side of an inner cross wall**: that wall's first log lies too high to carry the boards, which
   otherwise end on nothing; boards ([shell.md](shell.md), "Floors").
3. **Walls**: logs course by course, or posts, rails, braces, studs, then panels. Openings are left,
   framed in the wall's own way.
4. **Plate, ties, trusses or log gables, purlins, ridge, rafters** ([shell.md](shell.md), "What
   carries the roof"; ends by [joints.md](joints.md)).
5. **Gable** closed; **wall closed between rafters' feet and joists**, or a line of day runs under
   the eave.
6. **Roof**: bed first, then cover, eave, verge, ridge, then the hole for the stack and what turns
   water round it ([roof-water.md](roof-water.md), 3). Read "What every roof holds" in
   [roofing.md](roofing.md), then your covering alone:

   | Cover                        | Read                                                                                                                               |
   | ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
   | Turf and bark, boards        | [roofing-boards-turf.md](roofing-boards-turf.md), its section                                                                      |
   | Shingle, straw               | [roofing-shingle-thatch.md](roofing-shingle-thatch.md), its section; "Laid as real pieces" in [roofing-build.md](roofing-build.md) |
   | Slate, stone slate           | [roofing-coverings.md](roofing-coverings.md), its section; "Laid as real pieces"                                                   |
   | A hip, a wing, a shared wall | besides, its section in [roofing-ends.md](roofing-ends.md)                                                                         |
   | Snow on it                   | [roof-water.md](roof-water.md), 4                                                                                                  |

7. **Hearth or stove, flue, stack** ([hearth.md](hearth.md)).
8. **Doors, windows, stairs** ([joinery.md](joinery.md)).
9. **What people did**: chinking, whitewash, a bench along the sunny wall, firewood under the eave,
   a trodden step, boards laid at the door, a repair. **And their own work**: the things of the
   sheet that say whose house it is (page `style-sheet`, 3). The house itself does not say it.
10. **Years**: section 6. **Snow** last, on what is laid.
11. **Inside**: stove or hearth, bench along the walls, table, shelf, bed place, a store of food and
    tools (page `furniture` of scenario-unreal-buildings).

## 6. Years and weather, on the finished house

- True first. Check it as built; then pass every point of every member, panel and opening through
  **one smooth field**: a lean of 0.3 to 1 degree, one corner sunk 2 to 6 cm, the ridge sagging 1 in
  100 to 1 in 50 between bearings. What was joined stays joined. Stone does not lean, but **the
  plinth's top follows the sink** while its foot stays: else wood sinks into it or hangs over it.
- **Color follows water and light, not chance**: silver gray where rain and sun reach, brown under
  the eave, dark at the lowest 30 cm and at end grain, black round the fire, polished where hands
  go. For each end of a member cast nine rays up, **from 1 cm outside its weather face**: a wall
  log's axis lies under its neighbors and sees no sky. The share that meets the sky is its rain.
- Vary a tone by piece (some 10%), then by areas of 3 to 4 m on a roof. Neighboring pieces never the
  same variant at the same turn.
- Damage has a cause and few places: lime gone at the foot, a slipped unit near the eave, one board
  renewed and paler.

**Colors to start from** (usual, sRGB; measure the place's own in daylight and replace them):

| Matter              | Value       | Matter                    | Value                 |
| ------------------- | ----------- | ------------------------- | --------------------- |
| Conifer, fresh cut  | 200 165 115 | Limewash, old             | 210 203 188           |
| Conifer, weathered  | 140 134 125 | Bare daub                 | 150 125 95            |
| Oak or larch inside | 98 72 50    | Smoked wood over the fire | 38 32 28              |
| Tarred              | 48 38 30    | Straw fresh, old          | 188 158 95; 108 98 78 |

A wood surface needs color, roughness (0.65 to 0.9; polished 0.4), normal and height with the grain
along the piece, at 10 pixels a centimeter or more near the eye; end grain is another surface. Made
or found: scenario-textures, or a scan whose license allows it. **With neither**:
[timber.md](timber.md), 7.

## 7. Humble, common, rich

|          | Humble                                         | Common                                     | Rich                                      |
| -------- | ---------------------------------------------- | ------------------------------------------ | ----------------------------------------- |
| Timber   | Round or half hewn, small, crooked, used again | Hewn on faces that show                    | Hewn or sawn true, large, close set       |
| Roof     | Turf, straw, boards                            | Straw, shingle, slate                      | Shingle or slate, ridge pieces, lead      |
| Fire     | Open or a clay stove, smoke by a hole          | Stove or hearth, one stack                 | Two hearths, a tall stack                 |
| Light    | Shutter, skin or oiled cloth                   | Small panes                                | Many panes, painted shutters              |
| Ornament | None                                           | Barge boards, door posts, one carved piece | Where the sheet says, by those who see it |

Ornament stands on a member that does work (barge board, post, lintel, bracket, window casing), and
its pattern has a source in the sheet.

## 8. What refuses the house

Run the first five as arithmetic on the member list, on the mesh as made. All must say 0. Full list
with limits: page `checks` of scenario-unreal-buildings.

| Test              | How                                                                                                                                                                                                                                                                       |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Borne**         | From the ground up: a member is carried when it is let into, or lies on, something already carried, on both sides of its middle                                                                                                                                           |
| **Joined**        | The middle of every end lies inside another part, by 1 cm or more; two twins cut to one shared plane (rafters at the ridge) need only pass it by a hair; free ends have a reason named in [joints.md](joints.md). A board's end is measured to its own joist: within 3 cm |
| **Going through** | No member deeper into another than its joint. Notches, purlins in their beds and joists in the sill are judged by the depth of that joint, not left out                                                                                                                   |
| **Closed**        | From points at eye height in each room, 2,000 rays over the upper half: none meets the sky but through openings, smoke hole and stack. Snow is left out. Its broken case is a hole through **every** coat: two boards off one coat of two let nothing by                  |
| **Feet**          | The lowest point of the plinth lies in the ground all round, every 20 cm                                                                                                                                                                                                  |
| **Water**         | From any point of the covering, straight down the slope: over an eave, into a valley or a gutter that ends clear of the wall. Eaves past the wall on every side                                                                                                           |
| **Walk**          | Where one enters: the profile's body from the ground outside, over the steps, past each leaf as it hangs, to every room and back                                                                                                                                          |
| **Signs**         | Every sign of the sheet is found on the gray house; nothing of `never` is                                                                                                                                                                                                 |

**Then look, and name the worst fault before showing it**: whole front at 10 m by a low sun; the
corner at 1.5 m; the eave from below; the door at 2 m; the roof at 40 m; inside, from the door, by
day with no added light. Reject what reads as: sticks with no joints, wax, one tone, one picture
repeated, a ruled roof, a toy of thick parts, a floating or a sunken house.

## 9. Into the engine

Without scenario-unreal-buildings: scenario-unreal-expert says how to run a script in the engine and
take a picture there, scenario-unreal-pipeline-automation how to import meshes.

- One mesh a form, closed, meters turned to the engine's centimeters, its base point where it is
  laid. Interchange: glTF or FBX; the frame's handedness and the order of triangles are the first
  trap (page `unreal-runs` of scenario-unreal-buildings, "What a mesh must be").
- Nanite on, but for a see-through pane: Nanite takes opaque and masked materials alone, so that
  pane is an ordinary static mesh. No lightmap UV. Instances by form; the eight numbers of wear a
  piece as per-instance custom data ([timber.md](timber.md), 3).
- **Every surface walked on or met has a body**: floors and stairs as boxes from the same rows as
  the boards; walls as one box a wall with the openings cut; door leaves apart.
- Walls, floors and roof slopes are separate meshes: a room inside one mesh is not lit by Lumen.
- Look at one bay first, from both sides. Then the house, two hours of day, inside and out. Then
  walk it.
- Order of size, offline (section "What it costs" of [houses.md](houses.md)): 800 to 1,200 pieces,
  350 to 450 forms, 1.5 to 2.1 million own triangles for the first house; far less for the next.

## 10. Hand over

The two forms, the plan, the member list, the meshes with a list of poses, the five tests' numbers,
its lines of `built.json` from the pieces as made (footprint, floor and foot, doors, eaves, what is
dry, `smoke_at` if the fire burns: page `unreal-runs` of scenario-unreal-buildings), the pictures
with their worst fault, what was assumed, which trade was missing, and for each claim: in the
engine, offline, or estimate.
