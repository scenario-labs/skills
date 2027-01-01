# Stand a giant broadleaf tree in Unreal

Read this once a [refined stock](generated-stock.md) must become a tree of 25 to 30 m in the engine.
Everything below was seen in UE 5.9 on one oak of 27.5 m (trunk about 3.5 m, root skirt 15 m wide),
from 2 m to 800 m, by day only. Several giants at once were not tested. Its wind is judged beside
its neighbors, in a film: [below](#its-crown-rolls-in-waves-its-leaves-run-the-foliage-smears).

## Make a broadleaf from any good bole

A generated bole can be excellent while its limbs belong to another species. Keep the bole and the
roots. Cut the stock where the crown starts and grow the limbs from numbers.

1. Write each bough as bearing, height, radius, reach and rise. Walk it in short steps with an elbow
   every 1 to 3 m. Low boughs leave near level, droop, then turn up. Upper boughs rise at 45 to 65
   degrees and carry the dome. A leader that continues to the top with short side limbs reads as a
   conifer. Let it dissolve into boughs at about half the height.
2. Tear one bough off as a stub with a splintered, hollow end. Leave one dead.
3. Place clouds of leaf points round the outer half of the boughs. Grow branches toward them by
   space colonization, so branches never cross and sky stays between the clouds. Set thickness by
   the pipe law and cap it by the bearing branch.
4. Put everything thicker than two voxels in the same voxel union as the bole. Smooth the crease
   where a limb leaves its bearer. Leave thinner wood as plain tubes that start inside the parent.

## Take relief, color and normals from one bark

Use the same tiling bark for color, normal map and geometric relief, with its height map as the
relief. A furrow is then dark where it is deep. A tile of 1.2 m gave ridges of about 10 cm, right
for an ancient oak. 4.6 cm of relief on the trunk and 3 cm on the roots held at 2 m.

## Prefer triangles to displacement near the viewer

|                               | Triangles                             | Displaced skin                                                                |
| ----------------------------- | ------------------------------------- | ----------------------------------------------------------------------------- |
| Triangles, one tree           | 4.4 M (2 cm between points under 3 m) | 1.5 M                                                                         |
| Engine's estimate, compressed | 99 MB                                 | 51 MB                                                                         |
| 20 m                          | holds                                 | holds                                                                         |
| 2 m                           | holds                                 | **fails**: the texture smears down every displaced side, lichen becomes coral |
| GPU, full turn at 20 m, 1080p | +0.1 ms                               | +0.2 ms                                                                       |

A height map pushed along the normal has no texels for the walls it creates. Displacement remains an
option for a giant that nobody can approach.

## Keep the leaves at a distance

Build about seven leafy branch ends once (a small `crown.py` shoot with copies of the leaf part of
the neighboring trees), then instance them. 1,885 instances with 22,000 sprays needed 4 MB of
meshes.

A static mesh of small leaves with Nanite shape preservation `None` is full at 60 m and **bare at
200 m**, while its branches remain. Trees exported by PVE beside it stay full because their export
says `Voxelize`. Set `Voxelize` on the leafy meshes and give **every** material on them the
`used_with_voxels` flag. Without the flag they render gray in a game build. Check at 200, 400 and
800 m next to an ordinary tree.

## Close the cuts between pieces

Nanite simplifies each piece alone. Borders that match exactly in the source draw apart by about a
pixel from 200 m, and bright sky shows as dotted lines along the cuts. Put one closed, coarse skin
(140,000 triangles) 5 cm under the bark, wearing the same material, with no shadow and no distance
field. Limit its depth to 30 % of the local thickness so it never leaves a thin root.

## Collision, ground and streaming

- Give the bark no collision. The player meets one hidden smooth body, and that body is proved
  twice: [it is whole](#one-climbs-the-roots-and-passes-through-the-trunk), then
  [it lets go](#no-way-in-without-a-way-out).
- Plant the pivot below the lowest ground sampled under the footprint, by the height of the highest
  exposed root tip above the pivot plus a small margin. On this oak about 12 cm was enough.
- On a partitioned map load the landscape before tracing the ground, and exclude the giant from
  spatial streaming, or a landmark disappears at the range of a pebble.
- UVs that run over many tiles need full precision. A half float at 34 tiles is 3 % of a tile off.

## One climbs the roots and passes through the trunk

**Seen**: the roots bear, then the bole and the limbs are air. Or a limb one lands on lets one fall.

**Cause.** The body is made by blowing the skin up (20 cm), taking its voxel union and drawing it in
again. A skin cut under the ground is an **open bag**. A voxel union calls inside what cannot be
reached from outside, and through that opening it reached the whole bole: 60,000 triangles in 1,805
crumbs, inside out (-6.5 m3), for a wood of 255 m3. The roots held, because crumbs of them were
left. A check for traps alone passed it: what is not there holds nobody.

**Rule. The body is solid wherever the wood that is seen would stop a man, over the whole height.**

1. **Shut every opening** of the skin before the union (a fan round the middle of each loop of open
   edges; 226 of them here).
2. Add as closed tubes the boughs laid apart from the skin, down to **5 cm of radius**: ten
   centimeters of wood bear a man. Thinner wood bends or breaks, leaves stop nobody.
3. Refuse at the making a body with less than 0.9 of its wood's volume.
4. 90,000 triangles held a tree of 27 m: 0.06 % of its points out by over 6 cm, the furthest 12. It
   is one hidden static mesh whose own triangles are its collision.

**What refuses it, offline, in seconds**: points of the seen wood every 4 cm (bole, roots, limbs,
boughs of that radius and more). Each is inside the body or within 6 cm of it; two in a thousand
excepted, none past 12 cm. Then the volumes, story of 4 m by story: under 0.9 of the wood's, one
passes through; over 1.5 in all, one is stopped by the air. The body that let a player through had
76 % of its points out, up to 2.6 m, and 0.2 m3 for 61 between 4 and 8 m.

**What only the running game says**: that the engine took the body. Send a ball of 5 cm as a pawn
from the air into the heart of the wood, at 200 spots of every height: all must be stopped. Then
climb it. On the oak above, in the running game: 200 of 200 were stopped (E).

## No way in without a way out

**Wherever a body can come, it can leave on foot. What it could not leave is closed in the body it
meets; what is seen does not move.** It holds for every tree with roots, and for all that has gaps
the size of a leg.

Closing gaps narrower than a person does not give it. The traps of a root skirt are wider than that:

| Trap                                            | Why it holds                                                                                                                        |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| The V between two roots, or a root and the bole | The capsule touches two steep sides and nothing under its feet. The engine keeps it falling, and what falls neither walks nor jumps |
| The bay between tall roots, 1.5 to 2 m deep     | A leap leads in, no step leads out                                                                                                  |
| The pocket under an arched root                 | One falls in from above, and the way out is lower than a body                                                                       |

1. **Ask it offline.** Every 6 cm, and on every story, find where the character's own capsule has
   room and whether it has footing there (its slope, its step, read from the game's files). It comes
   by walking, stepping, jumping, the highest leap of its skills, falling and sliding. It leaves on
   foot only. What is reached and not left is a trap: its spot, depth, width and kind.
2. **Fill from the lip down.** From the lowest lip a slope of 38 degrees goes down into the hollow
   until it meets the floor, along the **shortest** way to that lip: asked place by place for the
   least that would do, the slope wound on itself down to the floor and filled nothing. The solid
   put in is the largest that lifts no body anywhere else: the slope with a sphere of the capsule's
   radius rolled under it. A root one can walk on stays a ramp.
3. **Mend for a weaker walker** (4 degrees and 10 cm of step less) and ask with the real one. Turned
   another way under the same grid, the same body otherwise showed new traps.
4. **Ask up to the top of the tree**, not to the height of a leap. Once the limbs are solid he
   climbs from one to the next, and forks hold as roots do. Stepping off a limb is a way out. A
   filling in a fork hangs no lower than 0.6 m under his feet: let down to the next place he could
   stand, it was a pillar of air of 14 m.
5. Ask on **every ground it stands on**, turned and scaled as it stands, and on a flat one. A foot
   of earth more or less opens other pockets.
6. Refuse to build a body that has not been asked.
7. What three rounds of slopes leave open is filled nearly level with its lip (20 degrees).

A trap of one or two places of the grid and under 5 cm deep is the grid's own grain, not a hold.

On the oak above, once whole and asked to its top on six grounds, a leap of 2.6 m counted: up to
seven traps a ground, almost all in the forks. 24,000 triangles of filling closed them all, 3 m3 in
all, at most 1.1 m from the wood. The body has 114,000 triangles. In the running game a body put in
the one hollow that is left walks out of it (E). How the fillings feel to who climbs the forks was
not judged.

## Its crown rolls in waves, its leaves run, the foliage smears

**Seen**: in a wood that hardly stirs the giant's leaves go much faster and further than all the
others, a wave runs through the crown, and from a little further the whole foliage rolls and is
blurred.

**Causes**, three at once, for a tree with no skeleton, moved by its own matter (an offset of the
vertices):

| Seen                     | Cause                                                                                                                                                                                                                                                                                                                      | Rule                                                                                                                                                           |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Too far, too fast        | How far its parts go was taken from the bare push worked out for the trees beside it. A crown shelters itself: in the picture those trees went a **twentieth** of that                                                                                                                                                     | Take how _often_ a part swings from the calculation, **how far it goes from a film**                                                                           |
| A wave through the crown | One sine took the place and the time together: `sin(k.x + w.t)` is a wave that travels                                                                                                                                                                                                                                     | What depends on the place **multiplies** what depends on the time: `sin(k.x) * sin(w.t)`, three of them, of different beats. Each bough swings where it stands |
| The blur                 | Not the velocities: the previous frame's offset takes the previous time, and Nanite writes it for a matter with an offset (read in the 5.9 source). Leaves of two pixels crossed each other by one or two pixels a frame, so the temporal upscaler dropped its history everywhere and one frame at low resolution was left | It goes with the movement. No setting of the upscaler is touched                                                                                               |

**Seen again in the running game**, 120 pictures with the eye still (E): the crown changes 1.18
times as much a frame as its neighbors (28 before), 1.2 to 1.4 over longer steps, and its fine
detail is 0.93 of theirs: no smear.

The numbers and the way to film it: `wind.md` of scenario-unreal-vegetation, "One wood, one wind".
