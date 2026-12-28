# Timber: members, wear, breaks and falls

A building of wood is a **graph of members**: each knows what it is let into, so one set of data
lays it, checks it and brings it down. How an end is made: [joints.md](joints.md). Floors, posts,
roof frames: [shell.md](shell.md). Whole houses and what they cost: [houses.md](houses.md).

**Status.** In the engine (5.9), on trial levels: a hall with a fallen truss under slates, a log
shelter with its palisade, two whole houses: grain, sawn ends, silver outside and brown inside,
iron, holes in the cover, frames, brick, slates and thatch hold from 1.5 to 40 m. Offline, mended
since and not seen there again: stains and moss read from three sides. Whole sites since, walked: a
town, a mill, a camp ([houses.md](houses.md), [log-works.md](log-works.md)). Never looked at:
charred wood near the eye (one burned lodge stands in the camp), ridges of tile, lead and boards,
blunt breaks of a stake. `[not yet built]`: curved principals; what other pages mark so.

## 1. The order, and the words of a plan

Roof planes first, then trusses under them, plates, purlins, ridge, rafters, battens, cover; lofts
and floors; then what falls; then wear. The roof's two planes give every slope and length: nobody
types the length of a timber.

| Word of a plan                | What it must say                                                                                                                                              |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| roof                          | the ridge line, half width, eave and ridge heights, cover, where the cover and the rafters are lost and how much, sag, which side is mossy, the kind of ridge |
| trusses, bents, beams, joists | where they stand, what they span, on what they sit                                                                                                            |
| boards                        | the plane, the joists under them, holes, share lost. Upright, they are a wall                                                                                 |
| crib, palisade, hull          | corner and size, courses, openings / line and height / length, beam, strakes, ribs                                                                            |
| ropes                         | two points and a slack, frayed at a free end; a lashing goes round a joint that has no iron                                                                   |
| falls                         | which member lost its foot, which timber broke and where, how it was pushed                                                                                   |
| rack, burned                  | which way and how far the frame leans / where the fire was and its reach                                                                                      |

A height read under a roof slab is `eave + d tan(slope) - thickness / cos(slope)`: pushed in square
to the slope, a plane moves sideways too.

## 2. What bears a timber

The common law is page `checks` of scenario-unreal-buildings. What is proper to wood:

- Let into or nailed on what is borne, or lying on it on both sides of its middle. A post alone does
  not stand. One nail at the foot is no bearing: a rafter is held at two places a third of its
  length apart, or it falls (three pairs stood in the air while the check said 0).
- **A timber runs on past its last bearing by a third of what it spans, or 1.1 m if that is more**;
  past that it is broken there. A scarf and its nails are no support: a wall plate went on alone 3 m
  past its broken wall.
- **A beam that bends is drawn from its bearings**: with 11 cm of sag a ridge stood 5 cm too low on
  its king post. Purlins, cover and overhang share one curve; a lath ends at a truss, where the
  slope breaks.
- Check with the sawn box, not the uncut one, or every tenon is a fault.
- Iron and pegs belong to the member they are driven in, so they fall with it. Straps, pegs and
  cleats tell the eye that this is a frame and not sticks.
- A board ends on a joist; a torn one a little past the last joist that holds it. **The boxes a
  player walks on come from the same rows as the boards.** Print two shares: boxes with no board,
  boards with no box.

## 3. Wear, without a mesh for it

- **What the place does is never in the mesh.** Eight numbers an instance: rain at each end, rot at
  each end, dust, tone, moss, burned. The vertex says how far along the piece it is, the matter
  mixes. One rafter is silver at the eave and brown at the ridge, and a piece laid forty times is
  never twice the same.
- **Rain is found, not said**: nine rays from each end of a member, cast from 1 cm outside its
  weather face, against the cover that still stands. Gray wood under the hole, brown under the sound
  roof: this contrast sells the whole building.
- **No picture may repeat along a beam**: a tile of 1 m shows its knot sixteen times on 16 m. Read
  it twice at two offsets, chosen by a broad noise.
- **An axe leaves flats**: strokes of 15 to 36 cm, 0.5 to 4 mm hollow, that meet in ridges, no two
  faces struck at the same places; a narrow worn flat on the arris, nicked here and there. Waves on
  the edges and normals smoothed over 5 cm look like wax. Three lines of points at each ridge keep
  it sharp at no more cost.
- Read a skin from three sides, a roof's weather from above alone: a noise read on a slanted sum of
  axes is right on one slope and drawn out in streaks on the other (seen in the engine: moss and
  stains aslant over whole walls). No moss in a room, on a flue least of all; moss too green offline
  is worse in the engine. Lichen in broad pale blotches is camouflage; iron is brown, hardly red.
- End grain is its own surface. Grain runs along the length; a slab's picture must be turned to it,
  or shingles are grained across.

## 4. Breaks and falls

- **Say the cause, find the rest.** The plan says which truss lost its foot and which timber broke.
  A truss whose joints hold falls as one rigid body of boxes; what broke is its own body; then ask
  again what has lost its bearing, and let that come down too.
- **Two bodies that start inside one another fly apart**: find each a free start before letting go.
- A frame racks, slides, hangs by a brace and lands in one piece; a stone wall crumbles. Never make
  a timber ruin as a heap of sticks. When the frame leans, floors and cover lean with it.
- **A board breaks along its grain**: it splits on two to five lines and each strand stops by
  itself. Deal six ends, never the same side by side: sawn on the joist, drawn off its nails with a
  corner gone, slant, one long splinter, crushed, rotten. A noise sampled across a flat end gives
  even saw teeth, like cut paper. A stake breaks blunt, not in thorns.
- The fallen lie on a sheet of heights, each on what was there before it. Leave stubs in the
  sockets; place the fallen part, or show where it was recovered.

## 5. The surface of a torn end

Two photographs at measured scales: along the fibers of the side, and across their ends.
Longitudinal grain goes on the steep flanks of a split right through the rupture, growth rings on
the little transverse shoulders alone. Carry independent fields for newly exposed wood and for
moisture from the seat: a pale break can be wet. Look at it beside a dry end in the same frame.

Projecting an opened check onto the former dressed face can give both lips the same texture
coordinates. Unroll the transverse contour at one station, by the distance round each bank less its
component along the axis; keep the sequence for the full run of that piece, and vary the
longitudinal coordinate to follow the actual fracture. Measure signed UV area **after** the target
precision conversion: on one stair a face collapsed even at float32, and at half precision 956
triangles lost their UV area.

### Wood that reads as plaster

A great room's floor of true boards was taken for plaster by the eye. Measured: the picture's
contrast was 0.53 near, at 2,048 px a meter, and 0.28 at the level a floor is seen at from 3 m; then
two readings averaged it and dust lay over all; and each board was rounded over 16 mm. The cure, in
the engine since:

- **Judge a sheet at the level of the picture that will be seen**, not at its best. Choose sawn oak
  with a strong figure, cut from real boards.
- Two readings are **chosen** by a noise, never averaged.
- Boards flat, their edges barely rounded; a breadth, a tone and a hue a tree.
- Then what people did: polish on the ways, grime in pores and joints, spills under a table.
- One matter for all the timber of a place, its numbers in data; the cost is counted in reads of a
  picture (14 a pixel before, 6 under a roof after).

## 6. Judge it

Under the hole at 1.5 m, the joint of post, brace and tie, the roof from below, the eave line at 20
m, the slope at 60 m. The weak points still open: a sawn joint is a clean cut with no gap where a
tenon drew; a beam is whole or in two, never hanging by its strands.

## 7. Wood with no photograph

**Tried twice, offline**, in a path tracer. A first tester ran the left column on a log house: **the
grain was smeared, as if brushed on**. A second ran the right column on one corner: the smear is
cured, the grain follows the log, the ends pass with their cracks. Left at 1.5 m: lines too black
and too even, like an engraving; rings too round; all ends of one age.

Read every noise in the piece's **own** place, `x` along it, before it is bent or leaned, moved by a
random step a piece.

| What           | First run: width across, length over width                                                                                                             | What the smear asked: grain, fibers and checks since run                                                                  |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| Broad tone     | 20 cm, 7 times                                                                                                                                         | Enough                                                                                                                    |
| Bands of grain | 4 cm, 24 times; 13 mm, 47 times                                                                                                                        | **The smear**: soft bands, short, and the strongest darkening of all. Keep them under a tenth of the tone                 |
| Fibers         | 6 mm, 34 times, pale                                                                                                                                   | Contrast in lines of 1 to 3 mm with sharp sides, a hundred times as long as wide and more                                 |
| Checks         | Where a noise 3 cm wide and 150 times as long crosses its middle value: a thin straight line, let through by a broad noise so that they come in places | 10 to 60 cm long, side by side, seldom crossing. One to three real ones in the mesh ([first-house.md](first-house.md), 4) |
| Knots          | Dark ovals, about one in 0.5 by 0.2 m                                                                                                                  | The grain parts round them                                                                                                |
| Weather        | Gray by the rain of each end, more on what looks up; brown under the belly; dark at the foot                                                           | Relief before color: rain hollows the soft wood by 0.3 to 1 mm, and dirt lies in the hollow                               |

- **End grain**: rings from **one** noise read along the radius, 2 to 3 mm apart, the radius itself
  pushed about by a slow noise so that they are not circles; three to six radial checks at most,
  wide at the rim and dying toward the heart; gray outside, darker at the rim. Every end was as
  fresh and as round as its neighbor: draw three or four states (sound, split, rim worn, wet and
  dark).
- A tone a piece, 20% either way. Paint is worn off by the same bands of grain, first where hands
  and rain come.
- For an engine, bake it: two or three tiles of 1 by 4 m, color, roughness, normal and height, read
  twice at two offsets (3). Not tried; several stretched noises a pixel on every log are a cost to
  measure first.
- Look at 1.5 m in shade and in grazing sun, beside a photograph of old wood at the same scale. If
  the eye sees strokes, the bands are too strong; if plastic, the lines are too few; **if an
  engraving, the lines are too dark**: gray-brown, not black, a third of them faint, fading in and
  out along the log (reasoned).
