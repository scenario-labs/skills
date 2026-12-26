# The foot of a wall and the threshold

For every wall, of stone, earth or timber. "The trunk" is the skill scenario-unreal-buildings.

**Status.** Built on drawn shells in gray and in the engine (Unreal Engine 5.8.4), with the three
checks at its end. Under real stones a foot goes 32 cm down, by the measure of
[rubble.md](rubble.md), 4.

What is seen where a building meets its ground. A fact has its page
([`sources-walls.md`](sources-walls.md), "The foot of a wall, heights and age") or says (usual).

**The footing.**

- A wall starts under the ground. Old walls "sat straight into the ground", or stand "on one or two
  wider courses in a series of steps" (page). Under rubble, "large rough boulders" lie "in shallow
  trenches", wider than the wall (page). A later strip lies "about 500mm below ground" (page). In
  cold ground the trench goes "below the frost line" (page).
- The widening is under the ground. From the street nothing is seen of a footing: the wall's own
  face goes into the ground, its lowest stones the largest (usual).
- So the wall is built down past the ground by a set depth: 0.5 m for a drawn shell (the page's
  figure for a later strip), 32 cm under real stones as laid here ([rubble.md](rubble.md), 4). On
  ground that falls or is uneven the depth is taken from the lowest ground along the wall (usual). A
  gap under a wall, or a wall that stops at the ground, is a fault.

**No slab.**

- A building has no slab under it. A ground floor of flags lies "on well-rammed earth" between the
  walls (page): its edge dies against their inner faces and is never seen from outside.
- Where a side has no wall (a body on posts), the floor's edge would show. There the floor is the
  yard's own ground, flush with the ground outside (a finger above it at most), and it ends on a
  **curb**: a row of stones set in the ground on the line of the posts (usual). The curb is the
  footing of the wall that may close the side later.
- A floor never stands out past the walls or the posts that carry the roof over it.

**The floor against the ground.** The floor inside stands over the ground outside so that water does
not run in. How far says what the building is (usual):

| Building                                          | Floor over the ground | At the door                              |
| ------------------------------------------------- | --------------------- | ---------------------------------------- |
| a working building: a cart or a barrow rolls in   | 0.03 to 0.08 m        | the threshold alone                      |
| a common dwelling                                 | 0.10 to 0.35 m        | the threshold, one step under it at most |
| a building of standing: its height is its dignity | 0.30 to 0.75 m        | two to four steps                        |

A plinth under earth or timber keeps its own least above the ground whatever the floor does.

**The threshold.** "A threshold is the sill of a door"; it covers "the gap between the floor and the
door frame" (page). In masonry it is one long stone.

- The trade has two sills (page): a **slip sill** "is just the width of the opening, and is not
  built into the wall"; a **lug sill** has "flat ends, built into the wall", "not ... more than 4
  inches" into each jamb. "Slip sills are cheaper than lug sills, but they do not look as well."
- A door's threshold is a lug sill: it runs under both jambs, and the jamb stones or the door posts
  stand on it (usual: in old work the jamb sits on the threshold). It is longer than the opening by
  0.10 to 0.25 m at each end (usual), and the two ends need not be equal. The page's 4 inches are
  the most for a window's lug sill, not the least for a threshold that carries its jambs.
- It is as thick as one riser, 0.15 to 0.20 m, and bedded in the wall for its whole depth (usual).
  Its top stands at the floor or a finger above it, with a wash to the street (page: "all sills
  should be cut with a wash"). It stands 0.03 to 0.08 m proud of the wall's face (usual).
- A stone worn hollow where feet go is `[not yet built]`.
- In a timber wall the threshold is the sill beam, or a timber let in between the door posts, which
  stand on the plinth or on the sill (usual). In earth it is a stone or a timber on the plinth
  (usual).

**The door frame closes its opening.** The frame stands on the threshold and against both reveals
and the head. A slit between a post and the wall, or under the frame, through which the room is
seen, is a fault whatever the wall is made of.

- **A wall is two faces with nothing between.** The frame stands back from the outer face, so
  something must be built from that face back to the frame: the **reveal**. Jamb stones make it
  where the wall has them. Where it has none (earth, plain masonry) the reveal is a face of the
  wall's own matter. Without it the room shows beside the frame.
- **A joint between two jamb stones is a slit at its own height.** Stones laid with a joint leave a
  gap as high as the joint, seen only by an eye level with it. The bed of the joints is a face of
  the wall's matter a finger behind the stones' faces, through the reveal.

**Steps.** Where the floor stands more than one riser over the ground, steps lead to the threshold,
which is the top one (usual).

- Each step is one block of stone, 0.15 to 0.20 m high, 0.28 to 0.35 m deep; the lowest is bedded in
  the ground like a wall.
- A step is at least as long as the threshold. Each lower step may run a hand past the one above at
  both ends.
- No step where the floor is within one riser of the ground: the threshold alone is the step. A slab
  laid before a door with nothing to climb is a fault.
- A floor a little more than one riser up is never climbed at once: the threshold is then cut
  thinner, by what leaves the least step under it (0.03 m, usual), a flag laid before the door. A
  thickness drawn with no look at the floor's height leaves one door in twenty with a first climb a
  finger over the riser.

**As data.** A wall entry says its `foot`: its `kind`, and `what` it is. The depth under the ground
is the rules file's (`wall.below_ground_m`). The programs catalog says a kind's floor over the
ground as a range. The look says the threshold's figures (past each jamb, proud, thick) and a step's
(rise, going, how far each runs past the one above). The plan carries nothing: the shell builds
foot, curb, threshold and steps from the opening and the floor's height.

**Checks, each with its broken case.**

- **footed**: every wall and every post's pad goes under the ground by the set depth. No part of a
  floor is seen from outside: its edge lies inside a wall or on a curb whose top is within a finger
  of the ground. Nothing flat lies before a door but a step that is climbed. Broken cases: a wall
  stopped at the ground; a floor run past its walls.
- **threshold**: every outer door has a threshold longer than its opening at both ends by the rule's
  least; each jamb stands on it; the way up from the ground to the floor is steps no higher than a
  riser. Broken cases: a slip sill; a floor two risers up with no step.
- **closed**: no line of sight from the street passes between the wall and the frame of an opening.
  Rays are cast from where a person stands, aimed a few millimeters inside each jamb, under the head
  and over the sill, and must be stopped inside the wall's thickness by a face that looks at them.
  Each jamb is also cast level, a finger apart, for the joints. It runs on the building as it
  leaves, after the field of its age (scenario-unreal-ruins). Broken case: a plain jamb built with
  no reveal.

The ground before a door is part of what is walked: the walk of a building starts on the ground
before its door and climbs the steps and the threshold. Only the approach of each outer door is
ground to that walk (2 m deep, as much each side, usual), and it stops at the building's outline. A
walk that floods the ground round the building costs three times the walk of the building.
