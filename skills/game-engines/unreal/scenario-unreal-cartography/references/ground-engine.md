# The ground in the engine: how it is judged, built, taken off and measured

What the map's side must know of the terrain made from it. The layers it reads:
[layers.md](layers.md). The look of ground and water: [ground-water-seen.md](ground-water-seen.md).

**Status.** Met in Unreal Engine 5.9 on five regions of one project, on one machine of 64 GB of
memory and 16 of video memory. The numbers are that project's.

## 1. An opening is judged on the generated ground

A cave's mouth, a cut court or a light well is a hole in the terrain. The map's model is coarse: at
one cliff it stood **16 to 20 m** from the ground a body walks, so its check refused two sound ways
out and would have passed a bad one elsewhere.

- Walk each way out **on the generated ground**, when every square the opening touches is this map's
  as it stands (its sources' sums, then the generator's key). Else on the model, and **the line says
  which, why, and how far the two stand apart**.
- Of 15 openings: 2 false faults before, 0 after. A true fault is still caught (a front cut 20 m
  short, a hole moved by 6 m: 3 faults).
- A hole hides the sheet and leaves it there: its grass still hangs before the door and it stops the
  light. Cut the sheet under the court as well. Light through it: page `lighting` of
  scenario-unreal-buildings.

## 2. Taking off what an earlier laying left

Landscapes, buildings and their dead parts are found by tags, and **tags share letters**. A
Landscape's painted layer had in its tag the name of a building's plants: a whole laying took two
grounds away.

- **Never remove by a tag alone**: ask the class too, and pass over every Landscape in any sweep
  that is not the ground's own.
- Print what will go, by class and name, and refuse a sweep that takes more than the laying put
  there.

## 3. The ground's Nanite meshes, by batches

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

## 4. What the land costs, and how that is known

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
