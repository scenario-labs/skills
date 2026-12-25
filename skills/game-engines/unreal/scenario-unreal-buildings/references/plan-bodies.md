# Bodies, party walls, heights

A plan ([`plan.md`](plan.md)) of more than one body: how bodies meet, share a wall, and set their
heights.

## Bodies

A building is a list of bodies. Each body is one rectangle with its own stories, its own eaves and
its own roof. A building of one body is the same data with one entry. The study below is what a
mason and a carpenter say of them; their roofs are the roofer's (page `roofing-ends` of
scenario-unreal-timber, "Roofs of several bodies").

| Body        | Id           | Is                                                                         |
| ----------- | ------------ | -------------------------------------------------------------------------- |
| main range  | `main`       | the body on the street, with the entrance and the highest ridge            |
| lower range | `range`      | a lower body in line with the main one, against its gable                  |
| rear wing   | `wing`       | a body at right angles behind the main range, its ridge square to it       |
| lean-to     | `lean_to`    | a shallow body under one slope against a wall (an outshut)                 |
| cross wing  | `cross_wing` | a wing across the end of a hall, its gable to the street `[not yet built]` |

A program lists the bodies its kind may take under ids of its own, each with what it is drawn `as`:
`range`, or `rear`, which the rules below draw as a lean-to or a wing. The plan carries the body's
id from the table (`wing` in the sample, for the house's `rear`).

- **Shapes.** A main range and one rear wing at its end make an L. Two rear wings round a yard make
  a U. Hall houses grew that way: a wing of two stories "is attached to one end of the hall", and
  two wings "can give the appearance of an H-shape ... or a U-shape".
- **A byre against a farmhouse** is a lower range: the cattle's end stands down the slope from the
  dwelling, under a lower roof or the same one (usual), with its own door to the yard.
- **The wall between two bodies is built once.** It belongs to the higher body, which is built
  whole: its wall rises to its own roof. The other body butts against it and has no wall there. The
  stones of the two are not bonded when the second came later: a straight joint shows (usual).
- **The face of that wall** which looks into the other body wears as an inside face up to that roof,
  and as an outside face above it. A timber of the lower body that reaches it is pocketed in it.
  Each body is a mesh set of its own, named by its body.
- **Doors pass between bodies** through that wall, on each story where both have a floor at the same
  height. A room for animals opens outside only.
- **No window looks into another body.** A window of the main range that the new body would cover is
  not drawn.

**As data.** Every body carries `body` (its name). A body other than the first adds `at_m` and
`turn` (where its own frame stands in the frame of the first body, in quarter turns), and `joins`:
the sides where the wall is another body's, each with the `body` and the `wall` it butts on. The
sample's wing stands at `[5.83, 5.29]`, a quarter turn, and joins the `back` wall of `main` by its
`left` end. Everything else is read from where the slabs stand: the shared length, which roof meets
which and how, the doors that open into the body. A wing joins by an end of its roof, a lean-to by
its back. A drawn body is set in from the gable by a wall's thickness and the eave's overhang. A
wing with no spot for a door through the wall on each floor is one room open to its roof, entered
from the yard.

**How bodies are chosen**, in this order. Each rule is written in the resolved file.

| Rule                          | Says                                                                                                                              |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| a kind has its bodies         | the program lists the bodies its kind may take, and their rooms                                                                   |
| a farm keeps its cattle apart | the byre is a lower range against the gable with no stack                                                                         |
| rooms the end cannot hold     | rooms left out of the main range go to a body behind it                                                                           |
| a lean-to under a high eave   | behind two stories: a lean-to, as deep as one rafter spans                                                                        |
| a wing beside a low eave      | behind one story: a rear wing under a valley, never wider than the main span                                                      |
| a shape may be asked          | the brief may impose `L` or `U`; else the seed draws it among those the kind allows. L and U are wings, as high as the main range |
| a body clears the doors       | a body never covers an outside door of the main range                                                                             |
| a body fits the plot          | the bodies together stay inside the plot less its free ground                                                                     |

## Party walls

Two buildings stand against each other and share one wall: two houses of a row, a workshop and its
neighbor. Sometimes they are of different constructions.

- **One wall for two.** The builder lays it along the boundary "so that one half of the wall's
  thickness lies on each side". It is built once. It is as thick as the thicker of the two would
  build its own (usual).
- **Its outline is that of the higher building.** The lower one is wholly inside it. The wall
  belongs to both; the plan of the higher one builds it, and the plan of the lower one names it.
- **No opening in it** (usual): it is the fire break between two households. Windows and doors move
  to the front and the back, so a house in a row is lit from two sides only.
- **Flues in it.** Flues are built within the thickness of masonry walls, often on the gable ends,
  so the stacks of a row stand on its party walls (usual). A hearth stands on a wall its own plan
  builds, or on a shared wall whose roofs run in line.
- **Floors bear on it** from both sides: joists and beams are pocketed in it, never through it
  (usual).
- **A row fills its plots.** A building with a shared side reaches the boundary on that side. A row
  keeps one depth, so that every outline lies inside its neighbor's.
- **A wall may become a party wall.** A side may say what it is at each stage of the building: open
  first, then shared with a named neighbor. The wall is shared only when both neighbors have reached
  the stage that says so. Until then each keeps its own wall and its free ground.

**As data.** The brief names the neighbor on each shared side. Each building is first drawn alone.
The outlines are then compared: the higher builds the wall (`owns`), and each plan writes how its
roof ends on it. A row takes the thickest wall any of its buildings would build alone. A place
stands each building against its shared side, the wall astride the line. A merge by stages draws the
building anew at the stage that shares the wall: it reaches the line then, and its rooms may move.
Growing it by a body instead, so that nothing moves, is `[not yet built]`.

Checks, each with its broken case: a shared wall is built once; the two plans agree on its line, its
thickness and who builds it; no opening lies in it; the lower outline lies inside the higher one.

## Heights

A street where every eave stands at one height reads as a drawing. The study first (page
`sources-walls` of scenario-unreal-stone, "The foot of a wall, heights and age"); built from it,
with its check.

**What the heights are.** The height of a story "is based on the ceiling height of the rooms plus
the thickness of the floors" (page). It is "around 3.0 m" and "varies widely". The stories "within a
building need not be all the same height". Four figures set a building's outline:

| Figure                | What it is                                                      | Range (usual)           |
| --------------------- | --------------------------------------------------------------- | ----------------------- |
| floor over the ground | page `walls-foot` of scenario-unreal-stone                      | 0.03 to 0.75 m, by kind |
| story                 | floor to floor, or floor to wall plate under a roof             | below, by kind          |
| upper wall            | the wall over the top floor, up to the plate                    | 0.3 m to a whole story  |
| pitch                 | the covering's range (page `roofing` of scenario-unreal-timber) | a few degrees each way  |

| Kind and standing         | Story (usual) | Why                                            |
| ------------------------- | ------------- | ---------------------------------------------- |
| cabin, cottage (humble)   | 2.3 to 2.7 m  | low rooms keep the heat of one hearth          |
| house, farm (common)      | 2.4 to 3.1 m  | the door and its head set the least            |
| workshop, shelter         | 2.6 to 3.4 m  | the work and its smoke want height             |
| inn                       | 2.7 to 3.3 m  | a common room for many                         |
| town hall, hall (notable) | 3.0 to 3.8 m  | height is standing; the upper room is the best |
| shrine, nave (monumental) | by its vault  | page `spans` of scenario-unreal-stone          |

**Why neighbors differ** (usual). Each was built at its own date, by its own builder, to its own
purse; timber came in the lengths the trees gave; plots differ in depth, so one pitch gives two
ridges; a standing shows by its height. Only what was built at once agrees: a terrace raised as one
job shares its pitch and often its eaves.

**As rules.**

- Each of the four figures is drawn by the seed inside the range of the kind and the standing, and
  written in the resolved file with its rule. The catalog holds the ranges.
- **A story is drawn with its shape.** A height the plot cannot hold (a tall story whose flight is
  longer than the hall) is drawn again with the next shape, never clamped to one value.
- **The pitch** is drawn inside the covering's range, never under the climate's least, a few degrees
  around the covering's usual pitch (4 degrees each way, usual).
- **A shared wall agrees.** It is built once, by the higher neighbor. Two roofs over one wall share
  a pitch: a building with a shared side takes its covering's usual pitch, as a terrace does, and
  the least floor over the ground of its kind: a row stands on one floor line.
- **What follows a height follows it.** A post that must stand over the roof is as high as the ridge
  the seed drew asks; an upper wall is never lower than a door under its head.
- **The figures are the building's, not the stage's.** A stage never changes a story, the pitch or
  the floor over the ground; a story added is drawn with the last stage (the check `grown`).
- **What does not vary**: a door a body passes, the headroom, a stair's rise. A draw that would
  break one is clamped by it, and says so.

**The check `varied`.** Twelve buildings of one kind are drawn on one plot from twelve seeds. The
story and the floor over the ground must each cover a set share of their range (half, usual). The
eaves stand at six heights at least and the roofs at three pitches. Broken case: every draw forced
to the middle of its range, which gives one height and is refused.
