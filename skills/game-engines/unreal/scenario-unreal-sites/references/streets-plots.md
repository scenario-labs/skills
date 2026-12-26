# Streets and plots: a village or a town, from its ground to its list of briefs

**Status.** Part A comes from one town composed in gray over a plan of streets and plots that was
given, held offline and walked whole in Unreal Engine 5.9 (1,138 points of 1,138), then laid in real
pieces and walked again (1,223 of 1,223); its rules were not tried on a second town. Part B ran as
code on streets of drawn houses and one town of some thirty buildings. Drawing a network of streets
from nothing has **not** been done by this method: section A1 is the reading to try first.

## A. Draw it

### A1. Streets

1. **What the town is for, and what feeds it**: the road, the ford, the port, the spring, the wall.
   The first street is the road that was there before the town (usual); the market is where it
   widens (usual).
2. **Fixed points first**: gates on the real approaches, the water, the landmark, the high place. A
   road reaches the opening of the wall as built, not the middle of a circle on a map.
3. **The style sheet's `settlement` block** says how this people groups houses: in rows with shared
   walls, detached in yards, courtyards that touch and look inward, one compound a family; how wide
   a street is and why (a cart, shade, a tram, a fire engine); what stands at the middle. **Never
   carry one people's street into another's town**: an inward courtyard has no front row of windows.
   Without the sheet, and without the skill that builds it, write the block before any plan, each
   line with its source or `usual`: how houses touch; width of a lane and of the main way, and why;
   what covers the lane, how high, on whose walls; height of the walls over that width; what a
   street wall shows below 2.5 m; where light enters a house; what stands at the middle; what is
   never seen there; and **which walls and roofs nobody can make yet** (earth walls and earth roofs
   are such, see the trades of page `style-sheet`). Say in the report that it was written without
   the sheet.
4. **The levels of the ground bend the streets**: along the contour, or straight up with steps. On
   flat ground every level is built (a terrace, a wall's walk, rooms over the street), or the town
   is flat to the eye too.
5. Widths from the profile ([room](room.md)): the main streets, the lanes, what stays for the
   curious. In the example 4.2 m and more on the main ones, 2.4 behind the crafts.

### A2. What the eye meets

- **Close each view**: a front that comes out, a room over the street, a tree, a tower. From the
  main gate one looked through its passage, an arch, a fire and a bridge room, one behind another.
- **Never a grid to the eye, even on a plan that is one** (where the style sheet does not ask for a
  grid): fronts turned by 2 to 8 degrees, porches out by turns, a building that stands on the line
  of a lane so that one goes round it by a small square.
- **A long wall** (90 m) wants unlike buttresses and an accident: a barred postern, a house that
  leans on it.
- **Outside the wall** too: a foot, low walls that lead into each gate, a trough, a few houses.
  Nothing where they would hide the landmark.
- **The first sight from each road**, traced with rays: which heads show, from how far, and where
  the whole comes at once.
- **The empty half**: plots not built yet are orchards, gardens, a hay barn, and each goes the day
  its plot is given a building.
- One loop off the streets, high up, that nothing asks one to take.

### A3. Many houses from few

The sound body is shared, the rest is the place's: 29 homes from six frames (narrow gable, broad
eave, three stories, corner, wall house, house over a passage), stories and roofs dealt again;
losses, sag, tone, shutters, plants by place. One actor a house. By ratio the town stayed near 0.4
ms of ray tracing scene (an estimate).

### A4. A town that grows by levels

- The plots and street lines are fixed on the first day; each level says what it builds, on which
  plot, and what it takes down.
- The first level is not a poor town but a town little of which is taken back or built: the shell of
  a wall that still stands is what a later level builds again.
- A site under works is a state, not a hole: stakes, footings, scaffold, stacks (page `plan-stages`
  of scenario-unreal-buildings).

## B. Hand it over as a list of briefs

A brief is the few lines from which scenario-unreal-buildings draws one building (its page `brief`).

- A batch takes a list of briefs, or a list of plots with a kind each, and resolves them all first.
  Every fault is reported before one mesh is built.
- It merges the requests of all the briefs and asks the library once. The report gives the hits and
  what stays open.
- A contact sheet shows the gray preview of each building side by side, over its floor plans.
  Consistency across a street is judged there, before the engine opens (page `plan-rooms` of
  scenario-unreal-buildings), and by its check on neighbors (page `style-sheet`).
- The sheet's file gives the cost of each building and of the batch.
- **A building stands where its plot says.** A place lists plots: the middle of each street line,
  the bearing its front looks to, its size and its typed sides. One rule stands the building: its
  front wall on the street line, in the middle of the plot's width.
- Nobody writes a building's spot from the footprint it happened to have. A drawing rule that
  changes a footprint moves the back and the sides, never the front off its line.
- The batch refuses a building its plot does not hold, and two plots that overlap.

### From a town plan to its briefs

A town plan gives blocks: where each stands, its size, which side fronts a street. A second layer
gives each block a ladder: what stands on it at each level, and which neighbors may come to share a
wall. The batch reads both and writes no brief by hand.

| A brief's word | Derived from                                                             |
| -------------- | ------------------------------------------------------------------------ |
| kind, stage    | the ladder's entry at the plot's level: the highest one at or below it   |
| state          | the site state, at the first entry's stage, for a plot not opened yet    |
| plot           | the block: its frontage and depth, its front on the side the layer names |
| sides          | as the layer types them; the front is always the street                  |
| shared side    | open then shared by stage, naming the neighbor, when the merge holds     |
| seed           | the plot's name, so a plot is the same sibling at every level            |
| constraints    | none: the stage of the catalog says what the level is                    |

- **A merge holds on one row.** The two fronts stand on one line and look one way, and each plot
  lies on the side the other names. Else the merge is refused with its numbers and each keeps its
  wall.
- **A refusal is reported, never patched.** The plot keeps what the level below left standing. With
  nothing below it stands as a site, and with no kind it stays bare. The report gives the rule, the
  reason and what stands.
- **A plot the kind does not fit is tried on the plan's own size first.** The town's file may then
  name what to try next: another plot size, or a constraint. The report lists both, so the sample
  stands and the disagreement stays visible.
- **One key a plot.** The key holds the brief, the briefs of the neighbors it shares a wall with,
  the catalogs and the tools that make a plan or a shell. A plot whose key did not change is read
  back. Tools that only check or draw stay out of the key.
- **A ring keeps the plan's line.** A line rarely divides into whole runs. The batch lays the usual
  run and draws one closing run a stretch, as long as what the stretch leaves, and reports how many
  it drew. A closing run too short to carry a merlon (under 2.4 m here) is a fault. The ring's own
  rule, for a line written by hand, refuses any remainder (page `town-wall` of
  scenario-unreal-stone). A place may say how high its wall stands; the height it says is then the
  least the wall is held to.
- **What a project lays at a building stands clear of it.** A station, a board, a sign and each spot
  a body stands at are laid at spots the plan names. The check measures each against the shell's own
  triangles and the solid furniture, with no engine: a piece by its mesh's box, a body by its
  capsule.
- **The same input gives the same town**: its briefs, its plots, its ring and its keys.

### The town's own checks, each with a broken case

| Check                        | Refuses                                                    |
| ---------------------------- | ---------------------------------------------------------- |
| no two buildings overlap     | a house stood on a workshop                                |
| a shared wall exists once    | a wall both neighbors build, or neither; a gap at the line |
| the ring is closed           | a line longer than its runs; an entrance walled across     |
| every door opens on a street | a front turned away from its street                        |
| a laid thing stands clear    | a board in its workshop's posts; a person stood in a wall  |
| each level holds the last    | a building that moves between two levels                   |

The batch also measures what it cannot decide, and lists each difference with its numbers:

- the ground a ladder says against the ground drawn;
- a building that leaves its block;
- the walk between work places on the built town against the plan's;
- a level that shows the same building as the level before;
- a ladder written for other stages than the catalog's.

These go to whoever owns the plan.
