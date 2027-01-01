# Squared stone: one block, then a great building

Section 2 is one worked block, wherever it goes, in a cottage's door as in a tower. The rest is for
what is too great for rubble: a church, a tower, a rampart, a mausoleum, a harbor front. It builds
on [rubble.md](rubble.md) (stock, lime, laying) and [spans.md](spans.md) (what each member is, where
it pushes). "The trunk" is the skill scenario-unreal-buildings; "(page)" is said by a page of
[sources.md](sources.md), "(usual)" is the trade's order of magnitude with no page.

**Status**, Unreal Engine 5.9, one machine.

| Proved                     | On what                                                                                                                                                                                                                                                                                                     |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| In the engine, for good    | A whole church on its true ground: 18 wings, 373,447 pieces, vaults closed, glass, plants, statues; road, floors, heights and the ravine at its foot walked, 2,360 points with no stop and no fall. A ruined stable yard of nine buildings, 198,828 pieces, walked with three stops, all in one stair tower |
| In the engine, trial level | A nave of ten bays: flush walls, no grid of joints from 40 to 80 m, unlike buttresses, no sun through its vaults                                                                                                                                                                                            |
| Offline alone              | A terraced burial ground of eleven buildings, 96,547 pieces, with its round church and an eight-sided tomb; the wheel that carries itself ([wheels.md](wheels.md))                                                                                                                                          |

## 1. Rubble or squared: count before you draw

|                                                             | Rubble    | Squared stone                                                                                         |
| ----------------------------------------------------------- | --------- | ----------------------------------------------------------------------------------------------------- |
| Pieces a m2 of face                                         | about 100 | 12 as first built; 1.8 for a bay in panels; 4.5 over a whole church, vaults, floors and heaps counted |
| Ray tracing scene, for 1,000 m2, wherever the player stands | 0.1 ms    | 0.012 ms at 12 a m2                                                                                   |
| Map file, for 1,000 m2                                      | 18 MB     | 2 MB at 12 a m2                                                                                       |

The two costs are in proportion from a measured street of 694,000 stones. So great faces are
squared; rubble is kept for humble buildings, feet, torn cores and what is seen at 2 m.

## 2. One worked block, never a box

Quoin, jamb stone, sill, lintel, threshold, step, coping, kneeler, voussoir, the blocks of a
buttress. Drawn as a box with razor arrises and one size, it reads as a model at any distance.

**What is seen, in the order the eye finds it:**

1. **No two alike.** Lengths differ, heights differ a little; up a corner or a jamb long and short
   alternate, no two tails the same.
2. **The dressing lies in the wall**: its face is the wall's, or a few millimeters proud. It is told
   by its matter and its joint, never by a relief of teeth with a shadow under each. Where the
   rubble was meant for a render the dressings stand proud by that coat, a finger at most (usual).
   Rustication, where "the visible face of each individual block is cut back around the edges"
   (page), is a style's choice for polite fronts, never the default.
3. **A joint round every stone**, set back a little: a finger wide in common work, a line in the
   finest. Never an open slit, never nothing.
4. **No razor arris.** Every edge is eased, wavers by millimeters, carries a nick here and there,
   more at the foot and at outer corners.
5. **Each face its own plane.** Dressed by hand to a straightedge, two neighbors take the light a
   little differently.
6. **A large member shows its courses.** No stone is larger than men quarry, cart and lift.

**How it is worked.** Split from its bed, squared with the hammer; a **draft** (a narrow true
margin) cut along the edges and sighted across to take the face out of twist (usual); the panel
between worked down toward it as far as the work is paid for. Each stage that stops is a finish, and
the sheet's `matters` says which:

| Finish           | What it is                                                                                                                                                                                                                       | For                        |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| Rock faced       | "Left rough, just as it comes from the quarry", only "the joints, or edges, are pitched off to a line" (page). 2 to 8 cm proud of its edges (usual)                                                                              | Plinths, the humblest work |
| Hammer dressed   | Squared with the hammer and left: no draft, a face of blows (usual)                                                                                                                                                              | Humble work, rubble        |
| Pointed, punched | "1/4-inch or 1/2-inch projections", rough or fine "according as the point is used over every inch or every half inch" (page)                                                                                                     | Common dressings           |
| Drafted margin   | "Tooled on the margins, and picked, punched, or broached ... in the central portion", "especially for quoins and angle stones"; cut "with a chisel on the soft stones, and with an ax on granite" (page). 2 to 4 cm wide (usual) | Common and good work       |
| Tooled, droved   | Parallel chisel lines over the whole face, from "a chisel from 3 to 4 1/2 inches wide" (page)                                                                                                                                    | Good work                  |
| Rubbed           | Sandstone and limestone rubbed "until they are perfectly smooth" (page)                                                                                                                                                          | The finest only            |

**How true it is when new** (usual, every figure):

| Grade  | Who                            | Face out of flat | Arris as cut                | Sizes                                         | Joint       |
| ------ | ------------------------------ | ---------------- | --------------------------- | --------------------------------------------- | ----------- |
| rough  | the builder himself, a waller  | 6 to 15 mm       | pitched: wanders 5 to 10 mm | heights and lengths differ by a quarter       | 12 to 25 mm |
| common | a village mason                | 3 to 6 mm        | chiseled: true to 2 to 4 mm | lengths differ by a fifth, heights by a tenth | 8 to 15 mm  |
| fine   | a banker mason, for a monument | 1 to 2 mm        | true to 1 mm, then eased    | heights to the course, lengths differ         | 3 to 6 mm   |

- Even the finest arris is **eased** 2 to 3 mm: a sharp edge chips the day it is carted (usual).
- Only fine ashlar has "very thin joints between blocks" (page), "a few millimeters at most" (page).
- A new stone is never larger than its drawn size on a bearing face: what is uneven is cut away and
  mortar takes up the rest.

**How it sits.**

- **Quoins** give "strength for a wall made with inferior stone or rubble" (page), whose angles "are
  liable to failure unless strengthened with dressed stone" (page). They are "equal in size to the
  largest stone used in the wall"; "courses of large and small corner stones are used, alternating"
  (pages): a long face on one wall and an end on the other, turned at each course (usual).
- **Jamb stones** read long and short too: "the alternate ones should extend through the width of
  the wall, to insure a good bond" (page).
- Bonded in as the wall rises, the rubble brought up to its tail.
- **Sizes** (usual): a quoin is one to three courses of the walling high, 0.25 to 0.40 m; a stone no
  longer than three times its height in soft stone, five in hard; a stone lintel bridges about 1.5
  m; common work keeps under about 0.15 m3, what two men and a simple hoist set.
- **A member taller than a course is built in courses**, joints broken (usual): a buttress, bonded
  into its wall, its two outer corners long and short with one or two stones between; a pier; a tall
  jamb. Each offset is a **weathering course** cut to the slope. One stone alone makes a lintel,
  sill, threshold, step, coping, kneeler, voussoir, impost, corbel, boss. A mullion is lengths of 1
  to 1.5 m, jointed.

**What time does.** Arrises go first: "stone decay at the arrises of open, eroded joints is a very
common defect" (page). Frost works where stone is both wet and freezing, not in sheltered plain
walls; the worst are "copings and cornices", sills, steps, and the foot, where road salt enters
(pages). Hubs, loads and shoulders strike outer corners and jambs under 2 m, where guard stones were
set (page). A threshold and a step wear round at the nosing (usual). Ice forces pointing out (page);
old lime stands 5 to 20 mm back (usual). Faces lose their tool marks by millimeters: the matter's
work, not the geometry's.

| A generation or more old (usual)             | Arris rounded by | Spalls along it                       |
| -------------------------------------------- | ---------------- | ------------------------------------- |
| High, sheltered or inside                    | 3 to 8 mm        | few, a thumb long                     |
| Exposed: a sill, a coping, a weathering      | 8 to 20 mm       | some, 2 to 5 cm                       |
| Under 2 m at an outer corner, a door, a step | 15 to 40 mm      | one every half meter or so, 3 to 8 cm |

Granite takes about half of what sandstone or limestone takes (usual); the profile's `worn` says how
far. **The limit of the credible**: an arris that lost more than a fifth of its face is a ruin, or a
stone the mason replaced. No rule wears a stone that far.

**How its mesh is made.** Two roads:

|         | From a field of distances                                                                                                     | From a box moved by rule                                                                                    |
| ------- | ----------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Proved  | In the engine, on a church, thinned to some 40,000 triangles a m2 of face                                                     | Offline, one tester, one gatehouse: good at 15 m, too even at 1.5                                           |
| Points  | Cells of 2.5 to 3 mm, meshed once                                                                                             | A closed box gridded at 18 mm, the rows crowded toward the arrises                                          |
| Faces   | Six planes, each out of square by under a degree, each with the relief of a real split rock, 2 to 3 mm, that only goes inward | Each face tilted by 2 mm, a low wave of 1 to 2, small pits                                                  |
| Arris   | The planes joined by a radius of 6 to 15 mm that wanders by half every 5 cm                                                   | Points within `r` of an arris pulled onto that radius; `r` wanders from 6 to 17 mm, 19 to 31 on worn blocks |
| Chips   | Where two planes meet, up to 1 cm, in places; 1 to 4 shells 7 to 17 cm long, 2 to 5 deep                                      | 3 to 18 balls of 12 to 70 mm centered just outside the arris; points inside are pushed to their skin        |
| Tooling | Furrows 1 to 2 mm deep, 15 to 29 mm apart, inside a plain margin of 2 to 3 cm, worn off in patches                            | None in the mesh: the flaw at 1.5 m                                                                         |

- **Three rows of points at least cross a rounded arris**, or it is a bevel; they may be shared.
  **Where an edge is sharp** (a broken lip, a coarse mesh), no point is shared across it: each side
  has its own, or the shading melts it.
- The box grid is right for a stock seen from 5 m. For the near eye take the first road, or grid at
  5 mm and cut the furrows (reasoned).
- **A small stock**: 6 to 14 lengths, four to seven variants each, front and back unlike, so that
  one block gives four faces. A length is stretched by a sixth at most: chips and furrows stretch
  with it. What dies on an arch is cut for its place.
- **Broken blocks**: half a dozen, all past a torn plane brought back to it, the plane aslant and
  rough at 10 cm and at 2.

## 3. One road, from a plan

| Stage       | What it does                                                                                                              | Why it exists                                                     |
| ----------- | ------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| lay         | Corners, jambs, orders, strings, plinths as single stones; plain face as panels; a solid core behind ([core.md](core.md)) | The eye reads shape at the edges and mass in the field            |
| share       | Equal parts take one mesh                                                                                                 | Forty unlike bays is forty times the disk                         |
| check, mend | What goes through what; two blocks in one face cut to their joint; a footing under every foot on nothing                  | A fault in the air is invisible in a front view                   |
| close       | No line of sight through a body                                                                                           | Daylight in a joint is the first thing seen indoors               |
| heap        | What fell, under rigid bodies, on the floor or the earth that is really there                                             |                                                                   |
| skin        | Rubble over bare core where a facing fell                                                                                 | A smooth core reads as a hole in the model: [core.md](core.md), 3 |
| hold, feet  | Nothing hangs, every foot in the ground                                                                                   |                                                                   |
| gather      | What never changes merged into parts; the outlines for the glazier, the boxes for the player, what grows                  | Pieces cost by their number                                       |

- **Cut a great building into wings**, each made, checked and laid alone. A wing says the neighbors
  it leans on: what they carry does not hang, what they hide is not dressed. A vault that springs
  from the next wing's wall is laid with it, or its feet hang.
- **Try each trade as a sample first**: 60 lines of plan, a few minutes, on a slope if the site has
  one. A sample of a vault or a balustrade alone is refused, for nothing carries it: say the walls
  under it.
- **Heights of courses belong to a campaign**, not to a wall: a list of (from which height, how
  high) for all that stands together, so corners agree, and one tone a campaign.
- **An arch, a string, a floor is a bed.** Two levels closer than 15 cm are one: what was asked at
  the dropped one goes to the kept one, or a cornice disappears in silence.

## 4. The plain face: panels

A panel is a stretch of squared wall (480 or 240 cm, six courses or three) laid by the same rule as
the wall, worn as one thing, merged. 27 unlike panels, sound, eroded, scabbed, cracked, with blocks
lost, were enough.

- **Toothed ends** at every course, so two that touch run on; turned half round, one is another.
- **Courses of unlike heights** (63, 36.5, 50.5 cm here). Equal courses draw a ladder from afar. A
  style whose courses are even keeps them, and leans on the block's own plane and tone.
- A panel wants 240 by 150 cm clear of openings, strings and torn heads. Buttresses take them (44 to
  53% of their sides); a wall that is openings from end to end takes none.
- **Wound inward, a panel shows the core 18 cm behind as blocks "standing proud"**, in the engine
  only: trunk page `checks`, 3.
- **A joint is what lies 1.9 cm under its own block's face.** Measured against the panel's plane,
  every sunken block (48% of one panel) was painted as mortar: smooth, with no joint.

## 5. What holds, beyond the trunk's checks

- A buttress on a turn is laid stage by stage from the wall out, or half of it hides in its
  neighbor.
- A coping on a gable climbs the slope; laid level at its highest point it hangs. **What climbs with
  a stair follows its slope too**: the string, its soffit, the coping, the heads of the brackets are
  swept along it. Square blocks on a raking line are a saw. Blind arcades stand on a string.
- A bare core laid along a break stops at the arch, or it hangs in the void like a rope.
- **A trade never inherits the level of the last floor laid**: the laying gives the earth back
  before each trade.
- **Walls share their beds before they take turns at a corner.** Long and short hold only where both
  have the same bed under and over the course; elsewhere one wall runs through and the other stops
  against it. Of 700 m of corners 317 stood in teeth, about 21 after.
- **Whose turn it is**, at a corner and at a jamb: one face runs through on odd courses, the other
  on even, and **a reveal takes the turn its front leaves**. Written with the same turn on both,
  front and reveal leave open teeth of bare lime. Go round the opening once and say each face's
  turn; refuse bare lime within a block's length of a corner.
- **Each shaft of a pier draws its own drums.** Drawn from one count for a height, 58% of the joints
  of a cluster lay within 12 cm of a neighbor's; 28% after, which is chance.
- A plinth is one thick wall. Said as four thin walls it leaks at each corner, and the closing fills
  it with lumps one sees.
- **The paving of a wall walk takes the wall's own angle**, or the wall is squared to the plan. In
  one body on the plan's axes it stands out past a wall that runs askew, and the rail set on its
  edge is then in the wrong place: one degree over 50 m is 87 cm of floor that no picture shows. The
  walk on the made boxes finds it.
- **A paving over a void carries itself in every check**: only a picture from below shows it. The
  same for the smooth bed of a broken floor.
- A room of four sides is four walls with bonded corners; a ring said by its sides is for six or
  more, or its corners are left to the core.
- Two walls in one plane make one of them vanish: stand one a hand back.
- A core solid over 90 cm hangs beside what carries it, when the check looks for neighbors near a
  stone's middle.
- **What goes down a cliff is a building of its own, with its own ground level.** Said as one wall
  with a deep foot, the damp and the dirt of the foot climb to the court above.
- A box laid in a course that fans out goes through its neighbors: set it half way between its two
  beds.

## 6. Crowns, steps, floors

- Crowns make the outline: here open balustrades with a breach whose lips are torn, pinnacles whole
  or broken with no two at one height, a spire broken at a third. Corbels at the edge of a walk need
  a half arch every 2.5 m, or they hang.
- **A merlon, or any course set on a finished panel, goes some 7 cm into what carries it.** Set bed
  to bed, the holding check finds nothing under it and takes the whole crown for hanging.
- An outside stair is guarded by solid lengths of stone, stepped with the treads. Thin raking bars
  need a key at both ends: without one each is a loose rod, and the holding check takes them all
  away.
- **Steps round a round building** are long blocks on a circle, each joint a radius. Flags cut in a
  ring of many sides stand askew at each corner, with a hole under each step.
- Floors: flags sunk, tilted or gone with earth and grass, the more so under a fallen vault. Look
  for holes **on the stones**, a body's width at a time: 33 stops were found that the gray plan did
  not have.
- How heads break, what fell, a row of unlike ruins: scenario-unreal-ruins.

## 7. The budget

- **Before making, count pieces, own meshes and disk.** The church laid: 324,402 pieces, 628 meshes;
  1,517 MB of stones shared by all buildings, 466 MB of its own, 67 MB of poses. A trial bay had
  weighed 600 MB alone: three or four bays serve a building.
- **The frame of the whole church**, 1080p, shown against hidden, GPU: +0.5 ms from a village away,
  +1.0 at the forecourt, +2.6 in the crossing (ray scene 0.97, Nanite 1.02, shadows 0.45). By
  proportion from the nave 3.7 to 6.2 ms of ray scene had been feared: measure, never scale up a net
  figure.
- **Taking a component out of the ray tracing scene** past 60 m from the eye, back under 50: 1.3 to
  1.5 ms saved, 3.0 to 1.6. It works by component: one mesh spread over a wing of 40 m or more
  seldom leaves; a component a bay should save more (untried). Whether the far end of a long room
  keeps its light was not compared.
- No distance field and no collision on a stone: simple boxes carry the player. Never take pins,
  lime or stones out of the ray scene near the eye: joints glow.
- **Memory**: the editor grew by 8.6 GB laying the whole, 0.3 to 1.1 a wing. The game's share is not
  known: hiding unloads nothing, so compare a run with and a run without.
- **Boxes joined** (one that holds all it replaces) fell by 12% alone: most are the thin turned
  strips of a vault, to be laid as slabs where they are born.

## 8. What an eye finds on a whole church in the engine

Worst first; look for these before a run is asked.

| Seen                                                                                                    | Cause, or where to look first                                                                                                                                                                                                         |
| ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hundreds of white points in the vaults                                                                  | The lime alone ([spans.md](spans.md), 4)                                                                                                                                                                                              |
| Smooth, pale, like concrete, new beside rubble                                                          | The matter adds next to nothing: measure it ([look.md](look.md), 3). Plants too small past 20 m                                                                                                                                       |
| Breaks cut in steps, at every scale; thin boards over the steps of a gable                              | The slope is cut by courses and its coping laid over them (scenario-unreal-ruins)                                                                                                                                                     |
| Glass that floats, wheels with no spokes                                                                | [glass.md](glass.md), 4; [wheels.md](wheels.md)                                                                                                                                                                                       |
| A white veil before the far end                                                                         | Boxes of dust end to end ([glass.md](glass.md), 6)                                                                                                                                                                                    |
| What cannot stand, stands: a stub of vault alone, ribs that end in the air, an arch over its lost shaft | What a lost member carried goes with it                                                                                                                                                                                               |
| Weatherboards: each course catches the light at its top                                                 | Not the walls, whose blocks lean 0.0 cm: the weatherings of buttresses and plinths, each row showing the 10 cm lip of its stone. Lay the rows on one plane, the lip of each let into the one under it (offline alone)                 |
| Beads down a tower's corners, torn paper close to                                                       | A patch of rubble made without the sides that look away. Right on a wall, wrong on a head seen from its side against the sky: **keep every side**                                                                                     |
| A smooth brown slab where no stone stands                                                               | The backing shows where a face has no stones. Seen again offline: a lunette over a gate the plan had given to nobody, 90% bare lime, every other check passed. Ask each sound face for its stones: trunk page `checks`, 2, "Coverage" |
| No forecourt, no stair, a trunk before the lens                                                         | The ground and the approach are part of the building                                                                                                                                                                                  |

What held from the first look: silhouette and scale from everywhere, the depth of the nave, no grid
at 250 m, no seam between wings.
