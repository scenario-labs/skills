# Building a roof, and its checks

The order, the checks and the usual mistakes of the roof of [`roofing.md`](roofing.md). Two roads to
one roof: a **drawn shell**, a closed body with units on it ("How it is built"), and **real pieces**
laid as instances. Near a player, take the second. Signs, laps and edges are the same for both.

## Laid as real pieces

Seen in the engine on trial levels: slates and thatch, sound and with holes. On a camp since:
shingles. Ridges of tile, lead and boards: made, never looked at.

1. **A sound slope is a whole number of patches** of 1.4 m2 (24 slates in one shared mesh; 48
   shingles in theirs, its area by their own exposure), drawn in by a few hundredths. Eave, verge
   and head are forms of their own: no unit is cut one by one, a patch is one instance.
2. **The patch has a closed bed**: its laths and a bed of lime under them (a slater torches his roof
   from within), lapping the next patch's by 1.5 to 3 cm. No ray of 36,677 passed under slates, none
   through a slope of thatch. Patches of slates alone, on open laths, let 109 of 36,733 through:
   dots of light along the purlins, seen in the engine. Laps under 4 cm do it.
3. **Bend the points a roof is laid on, not its patches.** Sag, lean and settling go into the
   function that gives a slope its points. Patches bent one by one afterwards, each by its own
   slope, opened by 10 cm. Patches follow the sag, or their sides draw lines down the slope at 60 m.
   Turn each unit to the slope as it is there, not to the pitch the plan had: a roof brought down to
   a lower ridge kept the steeper normals.
4. **Where the loss touches a patch, the same recipe is laid unit by unit**: slipped, turned,
   broken. So every edge and hole is real. Its sound part keeps the closed bed.
5. **Lost first**: the eave, the ridge, round a hole, the torn end. Battens outlive slates by a
   little, rafters battens.
6. **A slope dies by areas**: sound, tired, ill. The turned and slid units of an ill area are in the
   patch's own mesh, so it costs nothing more. A lost slate lets light in, a bad lap must not: one
   turned or slid beside a lost one let 17,850 rays a million through, a lost one alone 1,400. Never
   two of them side by side; a slide stops at the lap.
7. **Life is in the instance**: a hue a slate, a few patches laid anew and paler, moss by areas at
   the foot of the shaded side. Courses wander by up to 3 cm and no two rafters lie alike; a ruled
   slope reads as new.
8. **From afar a roof is weather**: a tone that varies over 4 m, over each slate's own hue; without
   it a slope in the shade is one dark blue plane at 60 m.
9. **The ridge is a covering of its own** (V stones, half-round tiles, rolled lead, boards), broken
   and slipped by lengths. A ridge beam under it must stay below the laths.
10. Lead or a fillet round what stands through it, valleys, gutters, snow:
    [roof-water.md](roof-water.md).

## How it is built

- **Pitch and edges are resolved, never written by hand.** The covering's catalog entry holds its
  pitch range, its ridges, its hips, its verges and its junctions. The resolver picks among them by
  region and people (page `brief` of scenario-unreal-buildings): the first whose matter lies at
  hand. The look keeps the numbers of appearance, each inside the entry's range. The plan keeps the
  roof's form: gable, hipped end, lean-to, dormers, ridge direction. The plan's checks run for the
  pair of plan and resolved file, since the height under the roof depends on the pitch.
- **The body is common to every covering.** The frame, then one closed solid a plane of the roof
  ("The ends of a roof", [`roofing-ends.md`](roofing-ends.md)). A covering adds its layers on that
  body and nothing under it.
- **The entry carries the study.** `signs`: each sign of the covering, with the layer that shows it.
  `layers`: each layer in the order it is laid, with its figures and their pages. `unit`: for a
  covering laid in courses, the size of a unit, its thickness, how many layers lie at any point, the
  head lap, the side lap, how it is hung.
- **The sample of scenario-unreal-buildings holds one covering, whole.** `coverings`, `slate` in its
  `catalog_constructions.json`: beside the study, its `family`, `weight_kg_m2`, `pitch_deg` and
  `pitch_usual_deg`, the `ridges`, `hips`, `verges`, `ends` and `junctions` it allows, how often
  each end is met (`end_shares`), its `eave`, its `age` and its `slots`. Every edge any covering
  names is under `edges`, each saying what it `needs` and whether it is `built`. The numbers of
  appearance are in the look (`look.json`, `roof`, `coverings`).
- **One layer lays every covering of units.** It reads `unit` and lays closed pieces by course. The
  gauge comes from the length and the lap. The lengths shrink by sets where the entry says so
  (slate, stone slate); shingles keep one length and one exposure. Widths are random, each joint is
  moved off the joints below, an open edge takes a wide unit and the eave its short course. Each
  unit is cut to the arris of a hip and runs into the masonry of a stack. Slate, stone slate and
  wood shingle are three entries of it. A new covering costs its entry, its numbers of appearance
  and the edge works its study names that no covering had yet: the cap of lapped shingles was one.
- **A joint with no clear place steps back.** Under three layers the joints below can leave no spot
  clear of all of them by the side lap. The layer then chooses the previous joint again. It never
  stretches one unit over the gap: a unit wider than the widest of its course is a fault.
- **The unit that ends a course ends on the roof's edge**: no open joint on that side, its corner
  square. A unit a few millimeters short of the edge shows the board under it.
- **A unit of the eave's short courses is a whole unit cut short**: it is as wide as a whole one.
- **Each unit lies as it does on a roof**: its head on the deck, its tail on the units below. The
  step of a course is the real thickness of a unit, so the courses are geometry.
- **Each unit takes its own place in the surface.** The surface of a covering of units is the matter
  of one unit, with no joint and no course in the picture. A picture of laid units on unit geometry
  says the courses twice, at two sizes.
- **Growth is a second surface of the roof**, laid over the unit's own where the wear of the
  vertices says so. One surface of moss serves every covering.
- **Surface, thickness and edge say one thing.** The rule has a broken case: a surface that shows
  courses under a covering laid in courses is refused, and so is a unit thicker or thinner than its
  entry's range. The edge of the roof is the edge of its units: no separate number.
- **Edges and junctions are named works**, each built once and chosen by the covering: `eave`,
  `verge` (`coped` or `overhung`), `end` (`gable`, `hip`, `half_hip`), `ridge` (`ridge_stones`,
  `ridge_tiles`, `lead_roll`, `lapped`, `wrap_over`, `shingle_cap`), `hip` (`mortar_roll`,
  `hip_tiles`, `lead_roll`, `shingle_cap`), `fillet`, `flashing`, `kneeler`, `apex`.
- **What the builder says it builds is checked against the catalog.** An entry marked built with no
  builder, a builder with no entry, or an entry marked built with no signs or no layers fails the
  check.
- **A raised gable is the wall itself**, rising above the covering. Its coping stones are 0.15 to
  0.25 m thick (usual), project on each side with a drip, start from a kneeler and end at an apex
  stone. The look writes a coping as three numbers (`coping_m`): the drip past each face, the height
  of its sides, and how far its back rises above them. The sample's 0.06, 0.14 and 0.05 make a stone
  0.19 m thick at its back.
- **Small works are geometry.** Ridge pieces, mortar rolls, fillets and barge boards are real closed
  pieces. They carry the silhouette of the roof on the sky.
- **Covering and frame take the same deflection**, one function applied last to every point.
- **A cut stone is a closed prism** with its surface at real size on every face. A box stretches its
  surface on its ends.

## Checks without the engine

- the pitch within its covering's range, and the ridge among those it allows: both are the
  resolver's, refused with the brief;
- the verge and each end are the resolver's too: each rule of "The ends of a roof",
  [`roofing-ends.md`](roofing-ends.md) has its broken case;
- **`sky`: no ray from a room reaches the sky.** Rays are cast from points at eye height in every
  room and loft, over the upper hemisphere and at every line where two parts of the roof meet. Those
  lines are the ridge, the hips, the wall heads, the gables and the foot of a stack. The declared
  openings are plugged. A triangle stops a ray from a room only from its front, as the engine draws
  it. The covering's units and the works laid over the meetings are left out: the body alone must
  close the roof. Its broken cases: a plane of the roof taken away, and two planes cut square at the
  ridge with one a centimeter short. It does not cover a slit that lies on no line of meeting and is
  thinner than the rays' spread, nor what is seen from outside;
- every part of the roof is a closed solid whose faces look out: a face turned inside out shows only
  in the engine, as sky through the piece;
- each sign of the covering is found on the geometry. The step of a course is a unit thick and the
  margins shrink toward the ridge. No joint stands within the side lap of a joint below, and an open
  edge ends in a wide unit;
- units cut by hand: under an entry that carries a cut, units laid true are refused, and so are
  tails that stray further than the head lap and a unit wider than the widest of its course;
- age: a roof lacks the units its age took and no more, the deck is closed under each, and of the
  units over one spot one at most is open. Growth lies only where water lingers: a slope mossed all
  over is refused. Growth is read on a grid finer than its narrowest zone;
- who takes which roof: each rule has its broken case, one seed draws a house that every built
  covering roofs, and a street of detached buildings comes out mixed;
- surface, thickness and edge say one thing;
- water runs off every edge: no spot of the covering without a lower one beside it, and every open
  edge past the wall under it by its covering's own least (slate 0.05 m, stone slate 0.075), by 0.1
  m where the covering names none (usual);
- the covering is whole over the building;
- no wall pokes through the covering;
- every meeting of covering and masonry has its junction;
- over several bodies, each body is checked in its own frame under the covering of all of them. The
  main slope under a wing is covered by the wing, and what age took from the wing's roof is excused
  in the main body's frame too;
- `sky` casts its fans along each valley of a wing, and from the rooms of every body. Its broken
  cases: a wing's deck 0.15 m short of the slope it runs on, a lower roof's deck 0.15 m short of the
  wall it abuts;
- water leaves every valley: the foot of a valley is the open corner of two eaves;
- a row is checked as a row: a shared wall is built once, the two plans agree on its place, its
  thickness and how each roof ends on it;
- the kneeler closes the eave;
- the stack clears the ridge, on a gable and through a hipped end, and has its saddle there;
- covering and frame do not cross, over an overhung gable and under a hip as elsewhere.

## Order of work

1. The brief resolves the covering. Read its study above and its sources before any number. A
   covering with no study is studied first.
2. The gray picture first: the signs of the study must read with no surface.
3. **One corner**: five meters of eave, the verge, the kneeler if it has one, the start of the
   ridge. Look at it from the ground at 5 m, then from below. It is the roof's wall bay: until the
   corner is right, nothing else is tuned.
4. The ridge on the sky, at 30 m.
5. The stack and its junction.
6. From inside, looking up: the rafters, the deck, no light.
7. The surface, then the whole roof, by day and in raking light.

## Common mistakes

| Mistake                                  | What it looks like                           | Fix                                         |
| ---------------------------------------- | -------------------------------------------- | ------------------------------------------- |
| A covering laid before it is studied     | hours spent, a roof nobody believes          | the four steps, in their order              |
| Ridge in a foreign matter                | earth and plants on thatch                   | the ridge of the covering's own family      |
| A detail invented for charm              | a roof no roofer has seen                    | the covering's study, then its sources      |
| A covering as sheets that meet           | daylight from inside along an arris          | closed solids that run into one another     |
| A photograph of courses on a sheet       | twenty courses on a flat thick edge          | units as geometry, a surface of one unit    |
| A surface applied before the gray reads  | a picture hides a wrong roof                 | the signs in gray first                     |
| A ridge piece laid on the whole roof     | the last piece folded at a hip's top         | each edge piece lies on its own two planes  |
| A check run on a few sample buildings    | one building in eight fails unseen           | sweep hundreds of drawn buildings           |
| Slates all one size                      | a modern roof on an old house                | random widths, courses shrinking upward     |
| Joints in line from course to course     | a ladder up the slope                        | each joint over the middle of a unit        |
| A narrow slip at a verge                 | a ragged edge the wind lifts                 | a unit and a half ends the course           |
| Coping as a thin wide bar                | stone rods along the gables                  | the wall rises; stones 0.15 to 0.25 m thick |
| Kneeler shorter than the covering        | a hole at the corner, the cut end seen       | the kneeler projects as far as the eave     |
| Covering butting dry against stone       | a clean gap line                             | a fillet or a flashing at every meeting     |
| One verge and one end for every roof     | a street reads as one roof repeated          | verge and ends chosen by rule, a building   |
| A coped gable with no reason             | every cottage dressed as a manor             | coped for dressed stone, standing or wind   |
| A wall through an overhung verge         | a stone triangle above the roof              | the wall stops inside the deck              |
| Plate or rafter feet on a gable's face   | a board under the half hip                   | feet and plate inside the wall's face       |
| Nothing behind a stack in a hip          | water runs against the stack                 | a saddle behind the stack                   |
| Wear nobody named                        | moss and streaks as paint                    | only the signs of the study                 |
| Units all perfect rectangles             | a drawing of a roof                          | the entry's cut, by each unit's own draw    |
| A unit stretched over a gap of joints    | one slab three units wide                    | step back, choose the last joint again      |
| Two units open over one spot             | the deck seen through an old roof            | age opens one unit of those over a spot     |
| Growth even over a slope                 | a green roof                                 | a mask from the roof's geometry, in patches |
| A fan of triangles from any corner       | one face of a curled unit turned over        | fan from the corner that turns the least    |
| No view of the roof in the proof         | passes every check, refused on sight         | the views below                             |
| A wing in line with the main gable       | two gables side by side, a notch at the eave | set the wing in from the gable              |
| One roof sagging where a wing lies on it | the ridge opens over the wing                | no deflection where two roofs are tied      |
| A barge board over a lower neighbor      | timber in the neighbor's slates              | a flush verge on a shared wall              |

## Proof views

From the player's height:

- the eave from below;
- the corner where eave and verge meet (with its kneeler under a coped gable);
- a gable with the ridge on the sky;
- the stack and where the covering meets it;
- the roof from inside looking up.

For a hipped end: the end from the ground at a corner, and its frame from inside. For a street: one
sheet of the roof ends alone, each seen from the ground at a corner. For a building of several
bodies: the bodies from behind, each valley from the ground in its corner, an abutment from the
street, a lean-to's head from behind, and a wing's roof from inside, toward the slope it runs on.
For a row: the street from each end. For a covering: its eave and its ridge at 2 m. For age: one
house at its three ages, side by side.
