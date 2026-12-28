# Roofs: what age does, and what is left when one goes

The covers, whole: pages `roofing`, `roofing-build` and `roofing-coverings` ("A unit cut by hand")
of scenario-unreal-timber. The pages quoted here: its sheets `sources-shingle` ("A unit cut by hand,
and what age does"), `sources-slate` and `sources-roofing`.

**Status.** Section 1 was built on drawn slate, stone slate and shingle (Unreal Engine 5.8.4, gray;
the growth mask never judged with its surface on). Holes in slate over real timbers stood on trial
levels in 5.9. Section 2 is from sources, never built. Section 3 comes from one surveyed hall.

## 1. A cover laid in units

It holds for every covering laid in units. A roof takes an age: `new`, `weathered` or `old`. The
state of the building sets it ([worn](worn.md), 1). With no state, the seed draws it, as often as
each age is met on a building of its standing: on a common one, new 0.15, weathered 0.6, old 0.25. A
building someone lives in is kept, so most roofs are weathered. A brief may impose it (`roof_age`).
Age is data in the covering's entry (`age`), read by the common layer of courses.

### What is seen, and where

- **Slipped units.** The fixing fails, not the unit: iron nails rust ("nail sickness"), pegs shrink
  and break, laths rot. One unit slides down out of its course and hangs askew. When a lath fails,
  several units of one course drop together. "Any slates that are out of alignment are probably
  loose."
- **Chipped corners, cracks, lost pieces.** Weathered units are "more prone to breakage, loss of
  corners, and cracking". A fallen branch or a foot breaks them. They fail first where water
  gathers, along the eaves and in the valleys. Wind takes them on the lee side of ridges and hips.
- **Stone slate** splits along its beds, most at the head, and its peg hole wears through.
- **Shingles** cup, curl and split along the grain as they dry on one face. Their butts wear thin.
  Sound wood erodes slowly, a few millimeters a century, into a washboard of grain.
- **Missing units.** The course below shows in the gap, paler where it was covered. How much is left
  there is the covering's own: shingles in three layers leave two; slates at double lap leave one,
  with a joint of that course in the gap, and two only in the head lap. A closed deck keeps the roof
  shut. On open battens daylight and rain come in by that joint.
- **Replaced units** (none fresh once nobody mends) read as another tint: a new slate is matched to
  the weathered color and chosen a little lighter rather than darker. A new shingle is brown among
  gray ones.
- **How much.** A roof is laid again when 5 to 10 in a hundred of its units have slipped or gone
  (stone slate: about 5), or 20 in a hundred by another rule. A roof still in use carries less.
- **Growth.** Moss wants shade and damp. It takes the north slopes, the roofs under trees and the
  lower pitches. It starts in the joints and on the thick butt ends, where spores and water collect.
  Rough, porous matter takes it first: sandstone, wood. Dense stone resists.
- **Where water lingers**, growth follows it: the foot of a slope, a valley, the slope under a
  stack, the foot of an abutment (usual, from where water concentrates).
- **Lichen** is a crust with clear edges: white, gray, orange or yellow. It lives on stone on every
  slope, and differs between the shaded and the sunny side. It does no harm. It belongs to the
  unit's own surface.
- **Algae** are a film or streaks without edges, green or black.
- **Under metal the roof is clean.** Zinc, copper and lead wash down and kill growth in a band below
  a flashing `[not yet built]`.
- **Soot** runs down the slope below a chimney, in line with it `[not yet built]`.
- **Sag.** The weight bends the frame early in its life. The ridge of a stone roof undulates, and
  that is a feature of it. Sag is the building's own field of age ([age.md](age.md), 3): the roof
  takes it with the walls.

### The shares, by age

Shares of the units of a slope (usual, under the pages' limits above).

| Age         | Slipped | Chipped | Broken | Missing | Replaced | Tone spread | Growth |
| ----------- | ------- | ------- | ------ | ------- | -------- | ----------- | ------ |
| `new`       | none    | 1 %     | none   | none    | none     | half        | none   |
| `weathered` | 1 %     | 6 %     | 1 %    | 0.3 %   | 3 %      | most        | some   |
| `old`       | 2.5 %   | 12 %    | 2.5 %  | 0.8 %   | 8 %      | all         | much   |

A covering sets its own row: wood takes more growth than slate, and a shingle curls where a slate
chips.

### How it is built

- **Each defect is a draw of the unit**, by the building's seed. The same roof comes out the same.
- **Slipped**: the unit moves down its slope by a few centimeters and turns a little.
- **Chipped**: a tail corner is cut off. **Broken**: the unit loses a part along the line its matter
  breaks on. A slate breaks across a corner. A shingle splits along its grain.
- **Missing**: the unit is not laid. Never in the eave courses, at an open edge or under the ridge:
  those keep the roof's outline. The deck built here is closed, so the check `sky` holds. On open
  battens the gap is an opening: the data says so, and `sky` leaves it out.
- **Replaced**: the unit is laid true to its entry's newest tint. It is data of the unit, which the
  material reads. So is the tone of every unit.
- **Growth is a mask from the roof's own geometry**: how near the eave, a valley, a stack above or
  an abutment a point lies, broken into patches, densest along the tails. The side of the world adds
  to it or takes from it in the material, which knows north. Nobody paints it.
- **A film** (algae, damp) covers more than moss does, by the same mask.
- **Growth is read where each point of a unit lies**, never once a unit: a patch that stops at the
  edges of units reads as green rectangles. The unit keeps one value of its own for the checks.
- **Unevenness grows with age**: the departures of "A unit cut by hand" are scaled by the age.
- **Age opens one unit a spot.** A missing, slipped or broken unit shows the layer under it. Of the
  units that lie over one spot, one at most is opened: two would show the deck.
- **A saddle behind a stack is dry**: it sheds to both sides. The slope under the stack is not.
- **A replaced unit sits at the top of the tone's scale**, and every other unit under it. The
  material reads that top as the matter's fresh tint. One number a vertex carries both.
- **The gray picture overstates growth.** It draws the mask, not the moss: judge how much grows with
  the surface on, in the engine.

## 2. Covers that are not laid in units

| Cover                         | Lived in                                                                                                                              | Left alone                                                                                                                      |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **Thatch**                    | The coat thins to level lines, its fixings; a gully runs down under a stack or in a valley; the ridge is newer than the slope (pages) | Moss and grass on the shaded slope, hollows between rafters, then a hole at the ridge whose lips hang; it rots in place (usual) |
| **Turf on bark**              | Grass, dry on the sunny slope                                                                                                         | Saplings; the turf creeps to the eave when its log rots; weight breaks the ridge (usual)                                        |
| **Boards**                    | Gray, cupped, one renewed                                                                                                             | Split along the grain, slid off their nails; long slits of day                                                                  |
| **Flat, of earth on poles**   | Resurfaced over and over; parapets rounded                                                                                            | Water stands where a spout is blocked, one room falls in, stubs of poles stay in their sockets (usual)                          |
| **Metal**                     | Patched, creased                                                                                                                      | Carried off. A ruin with its lead still on needs a reason                                                                       |
| **Vaults with no cover left** | -                                                                                                                                     | Earth on their backs, plants there, white runs of lime on the underside (usual)                                                 |

**Snow** goes on last, on what is left: none under a hole's lip, one drift inside below it, thin to
nothing at its edge. How it is made: page `roof-water` of scenario-unreal-timber, 4.

## 3. When the roof goes

- **Name the pitch that failed and mark the scar along the ridge.** Work out the lower edge of each
  board from the two real rafters of its bay **before** the slates are set, and hold each slate to
  the shortest board under it: one sample at the middle of a slate leaves a wide corner in the air.
- When the rafter across the ridge tears, break a purlin a little past its bearing. Ties and the
  floor in use are independent of this loss.
- **A hole is ragged at every layer, and each layer stops elsewhere**: cover furthest back, then
  battens, then rafters. One line through all of them is a saw cut.
- **The other slope is not whole.** Opposite every blow-out the first study had an eave straight as
  a ruler: let smaller losses break it, and account for their pieces apart.
- **Prove the shelter with a pair**: a point under the lost boards must come out in the rain, the
  point across the ridge must stay dry, and both end bays must survive. One mask of age for a whole
  hall keeps the wood under open sky brown.
- What is under the hole grays, its floor rots, its walls take growth on their inner side: a year or
  two of rain shows inside as it does outside (usual).

### Slates on the way through a door

A strip as wide as the load that passes, bearers included, stays free. For a fallen slate of length
L and breadth B, turned by A from the facade, its middle stands off the middle of the passage by at
least half the free width plus (L |cos A| + B |sin A|) / 2. Put it by the nearer jamb and check its
four corners, thickness and tilt added, against the two outer tracks of the walker's body: at a door
of 3 m a sweep passed over a slate that broke the walking plane near one jamb. The width itself is
the profile's.
