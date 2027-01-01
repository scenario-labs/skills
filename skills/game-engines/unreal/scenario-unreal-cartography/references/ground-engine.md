# The ground in the engine: how it is judged, built, taken off and measured

What the map's side must know of the terrain made from it. The layers it reads:
[layers.md](layers.md). The look of water: scenario-unreal-water; of the ground:
scenario-unreal-vegetation.

**Status.** Met in Unreal Engine 5.9 on five regions of one project, on one machine of 64 GB of
memory and 16 of video memory. The numbers are that project's.

## 1. An opening is judged on the generated ground

A cave's mouth, a cut court or a light well is a hole in the terrain. The map's model is coarse: at
one cliff it stood **16 to 20 m** from the ground a body walks, so its check refused two sound ways
out.

- Walk each way out **on the generated ground**, when every square the opening touches is this map's
  as it stands (its sources' sums, then the generator's key). Else on the model, and **the line says
  which, why, and how far the two stand apart**.
- Of 15 openings: 2 false faults before, 0 after. A true fault is still caught (a front cut 20 m
  short, a hole moved by 6 m: 3 faults).
- A hole hides the sheet and leaves it there: its grass still hangs before the door and it stops the
  light. Cut the sheet under the court as well. Light through it: page `lighting` of
  scenario-unreal-buildings.

## 2. No steep face of the ground is seen, and no edge of a hole in it

**What one sees.** At the top of a cliff the ground is stretched into a curtain, its picture drawn
out in long streaks; beside it a hole with no ground, and under it nothing. The terrain is one
sheet: it holds a slope, never a wall.

**Four causes, each found on one ground:**

| Cause                                                                                                                                                                                                                                           | Mend, where it is drawn                                                                                                                                                                 |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **A digging with no end.** The bank of a landing was a plane climbing 0.3 m a meter, taken as the lower of plane and land over the whole plot. It came out again 130 m away on the plateau and took five pits out of the turf, up to 3.8 m deep | What digs for a work digs **what touches that work, and stops where its slope first meets the land**. Label the cells the plane is under, keep the patch the work stands in             |
| **The land stands higher than the rock's head**: 40.4 m over a head at 39.1 m, so it drops the difference in one cell, in front of the rock                                                                                                     | Once the walls are planned, the land is laid back to their heads (32 degrees, over 5 m at the most), measured from the land as it was, or the lowering eats the plateau turn after turn |
| **A wall too low for its lowest piece**, at its dying end; a slope steeper than what fell holds at                                                                                                                                              | Under the height of the lowest piece it is a slope of 37 degrees at the most, and no wall                                                                                               |
| **A hole that cuts such a face**: its rim hangs over the rock that was to hide it                                                                                                                                                               | The land first; then the hole is read again on the new ground                                                                                                                           |

**The rule.** Over 45 degrees across one or two cells, a face of the sheet either goes down no more,
or has real rock before the whole of it and past its ends, or is laid as a slope the ground bears.
The edge of an opening lies wholly under a piece. **What is left after the land is laid back takes a
stone or a block of the same rock, sunk by its foot**, no larger than your loose stones can be
scaled, never on a way nor in a mouth.

**What refuses it**: a check on the generated ground **and** the walls as planned, holes cut, by
rays from every spot a body can stand on within some 30 m (above, beside, below), to points of every
steep face and of every rim. It says each fault with its m2, its place and where it is seen from;
from 1 m2 of face or 0.75 m of rim it refuses the laying. On that ground: 28 faults, 542 m2 seen,
before; 0, and 28 m2 in crumbs, after. Turf within 0.2 m of the head under it counts as lying on the
rock: that lip, a hand high along the brows, is 48 m2 more, and is what the eye must accept.

**What let it pass for weeks, and is no proof:**

- a check of the pits a walker cannot leave: he walks out of these;
- a count of bare _wall_: it asks the cells the map calls rock, and these were turf;
- eyes at the foot alone: such a face is seen from the top;
- a whole sheet: the faces a hole bares are not in it;
- a sentence in the opening's data saying what hides its rim. **A claim is measured on the ground as
  laid, or it is not written.**

**Three traps.** Whatever moves the land or plans the walls again calls the check again: other
pieces on a ground laid back to the old ones bare it anew. Stones laid afterwards give new places to
stand: mend from 0.6 of what is refused. A sample of land left one cell wide between samples in the
rock is a spike, and shows its sides.

**Seen again in the running game** (E), from where the fault had been seen: no curtain, no hole, and
the banks roll down to the rock. Left: some of those banks are bare pale soil, for the land was laid
back after its cover was told. Hand the new slopes to who makes the ground
(scenario-unreal-vegetation).

**Only an eye judges** whether the stones on the brow read as fallen there and not as a row of
plugs.

## 3. Taking off what an earlier laying left

Landscapes, buildings and their dead parts are found by tags, and **tags share letters**. A
Landscape's painted layer had in its tag the name of a building's plants: a whole laying took two
grounds away.

- **Never remove by a tag alone**: ask the class too, and pass over every Landscape in any sweep
  that is not the ground's own.
- Print what will go, by class and name, and refuse a sweep that takes more than the laying put
  there.

## 4. The ground's Nanite meshes, by batches

The build of a region's ground pieces exports every piece before it builds the first and keeps each
one's source description: 392 pieces waited together, 104 GB, and the editor fell. No setting of 5.9
limits it.

- **Give it batches of half of what the machine has left**; after each, let the descriptions go and
  collect garbage: the same 392 pieces in 9 batches, 17.6 to 41.6 GB, 34 s with a warm cache, the
  same meshes by triangles and bounds.
- Load for a ground step the grounds alone: neither buildings nor dressing.
- A material that masks a hole is taken off, unloaded and removed before it is made again. Made
  twice while worn, one alone cost 26 GB.
- Write each stage's memory beside its seconds, with the peak.

## 5. What the land costs, and how that is known

**On a quiet machine alone.** One eye, standing still: 20 s to settle, then windows of 8 s, each
state **between two unchanged ones**. A gain under twice the noise (0.02 to 0.15 ms here) is no
gain. Before and after are taken from the same eye, and the picture is compared as well: what two
unchanged stills differ by is the limit.

Three cures that show nothing, together 0.5 to 2.1 ms of the card's 11.5 to 14 at six stands:

| Cure                                                                                                            | Gain, ms                      |
| --------------------------------------------------------------------------------------------------------------- | ----------------------------- |
| The clouds' shadow map near the eye: 37.5 km on 128 texels in place of 150 on 512, the same texel on the ground | 0.8 to 0.95 by day            |
| The ground's relief flattens under 2 pixels, in place of being cut fine to the horizon and in each shadow page  | Up to 1.1 in a meadow         |
| Lamps of the open air out by day                                                                                | 1.3 to 1.5 in a town's square |

- The clock is often held in a capture: the sun's steps, which void its whole shadow map, are then
  in no figure. Measure once with the clock running.
- The profiler's own window was drawn in each frame after it: 2.1 ms.
- **What would show is a person's to decide**: a sun by larger steps, stiller trees, coarser relief.
