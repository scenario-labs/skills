# Rubble: every stone a piece, laid by rule

For any wall of stone one comes within 10 m of: a house, a tower, a bridge, a paving. **The stock,
the lime and the laying here serve every other page.** A building too great for rubble:
[squared.md](squared.md), whose piece count is twenty times lower. "The trunk" is the skill
scenario-unreal-buildings.

**Status.** In the engine, Unreal Engine 5.9: a proof piece of 86 m2 of face, a works of six
buildings (1,527 m2, 157,000 stones and lime), a village of twelve (528,000 stones), a ring of
vaulted galleries on two stories, the streets and the square of a town (8), all walked. The render
was accepted beside scanned rock at 2 m. Every arch, jamb, sill, buttress, corner, chimney and stair
of them is laid this way.

## 1. Why no surface does it

A flat or displaced shell was tried first, with proven heights and a computed history. It never held
in one frame with scanned rock, and each reason is structural:

| What the eye reads                             | What a displaced shell gives                                                                    |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| The outline of a wall is its stones            | An arris either opens (slits at corners, jambs, heads) or is held at zero: a straight flat band |
| A stone goes back into the wall, dark and deep | Relief of 2 to 9 cm along one normal: no undercut, no stone behind a stone                      |
| A broken end is toothed by whole stones        | A cut through a picture: the pattern runs on over the break                                     |
| No two meters are the same                     | The tile's largest flake comes back every meter                                                 |
| The foot stands on the stone                   | Collision is not displaced: eye and foot differ by the amplitude                                |

A mesh generated from a picture of a wall is no better: one tone, a guessed back, melted arrises. Do
not spend a night on textures for a fault of this layer. **Awaited**: a skin baked from the real
stones for the plain part of humble walls, dealt block by block by a hash the mesh shares with the
shader, true stones at every corner, jamb, foot and break. Its only run showed it wound inside out.
Until it is judged, real stones.

## 2. The stock: stones cut once

- **Cut from the place's own rock.** A stone is the inside of a set of split planes: six sides a
  little out of square, a few corners knocked off. Each plane carries the height of a real patch of
  the region's scanned rock, its own slope taken off, scaled to a hand-split face. So wall and cliff
  break the same way.
- **Then its own grain**: riven or crystalline, its size, way and strength unlike any other stone's,
  rough here, worn smooth there, never finer than the mesh can say.
- **Arrises worn and chipped** by a radius that wanders, never a bevel of one width. Dressed ones:
  [squared.md](squared.md), 2. A stock cut so was refused as clay: how a stone is broken first is
  [one-stone.md](one-stone.md).
- **78 stones in 13 families were enough** for a village: big, flat, field, skew, quoin, voussoir,
  weathering, long, block, small, level, pin, core. The longest is 76 cm. **The stock bounds the
  openings**: with no longer stone there is no lintel, and an opening takes an arch or a timber,
  whichever the sheet's `openings` allows.
- **Keep with each stone** its true box, its outline from front and back, a distance field at 1 cm,
  points of its surface. Laying packs the outlines; checking measures the fields.
- Four poses a stone, a small stretch (a few hundredths), and no stone twice in the same pose within
  sight of itself.

## 3. The lime: sheets and clods

- **A lime body fused for each building does not scale**: 11 GB on disk for one works. A stock of 15
  square sheets (64, 32, 16, 8 cm) and 5 clods costs 89 MB, once.
- A sheet is what is seen between stones: crumbled, cracked, gritty, gone in places to a dark
  hollow. It passes its square a little and is ragged, so two sheets meet along no line. Its
  material reads the world, so color runs from one into the next.
- **A sheet has a face and no back.** The lime of one leaf hides nothing for who looks from the
  other side: close every wall from each side. A face with earth behind has no other leaf: one more
  layer.
- Over a vault, sheets are a sieve: [spans.md](spans.md), 4.

## 4. The laying: as a mason works

A wall is two leaves and a core on a footing of large stones.

1. **What is dressed first**: corners, ends, jambs, sills, rings, buttresses, the bond where one
   wall comes against another. Each dressed stone leaves its footprint; the face is packed round it.
2. **The face in courses.** The next stone goes in the lowest place, so courses rise unevenly,
   wander and lose themselves, and a leveling course brings the wall level now and then. Of the
   stones that fit, take the one that crosses the joint under it, that is large when low, that lies
   flat, that is not the one seen a step away.
3. **Pinnings** in the holes left between true outlines, then the lime behind, then the core.

**Corners and junctions carry the credibility:**

- Quoins are long and short, turned at each course, so the corner bonds into both walls.
- A pier between two dressed edges is 115 cm wide at least, and a wall meets another 60 cm or more
  from its corner. Nearer, their long stones go through each other by 4 to 6 cm.
- Some thicknesses cannot be dressed by a given stock (two stones too short, two corners too long:
  101 to 126 cm here). Find that range for yours and make the plan's check refuse it.
- Bond stones of a buttress go into its wall. A buttress on a turn hides a joint of walls at a
  shallow angle.
- Keep walls 15 degrees or more away from 45 degrees to the axes the stains are projected on.

**Feet and stairs.** A foot follows the ground in steps, 32 cm under it here, set from the lowest
ground **in front of** the wall, not on the wall's own line: beside a sunken lane the side falls
away and the foot shows. What a foot is: [walls-foot.md](walls-foot.md). A stair is two leaves with
earth between and blocks for treads, each going 8 cm under the next riser; a missing tread leaves a
step the profile's body can climb.

**What a trade stands on is a dressed part of the wall, never the head the plan draws**: the real
head is lower and narrower. A chimney set on the drawn head hung in the air; it takes a pier of its
gable. **Each trade is a word of the plan and a file of its own** (chimney, held earth, paving, well
curb, hearth): a new one must not make again the buildings that do not name it.

## 5. The checks, and what is proper to stones

All of the trunk's page `checks`, with these:

- Going through: 1 cm in the first 4 cm of the face; voussoirs up to 3 cm read as joints at 1 m.
- Daylight: from every cell of the wall's middle plane, 925 slants, from each side. A **clod** goes
  where a line passes. Clods touch nothing and are taken out as hanging (up to 1,477 lines of 240
  million came back): tie each to the nearest carried thing, and run closing and holding until both
  agree.
- Hanging: prop with clods, or take the stone out.

## 6. In the engine

- **One actor a wing, never one a stone**: stones, lime and growth are instances. A building costs
  its poses: about 2 MB for 86 m2, against 380 MB for both stocks, once.
- Collision is simple boxes following the plan, one a tread on stairs, boxes for a heap.
- **Frame**, 1080p, shown against hidden: the works 0.4 to 0.5 ms at the median. A dense street of
  694,000 stones 1.2 ms, then 0.3 once the ray tracing scene was compacted and the stones had no
  distance field; 1.5 from the air.
- **Making**: fifty buildings together, as many at once as the machine holds, 12 minutes; a row of
  three houses (125,000 stones) 4 to 6. Keys, lots and order: trunk page `unreal-runs`.
- What is built keeps rock, trees and bushes out by its outlines: lay them as data before the
  plants.

## 7. Judge it

At the player's height, 2 m, 10 m and from the road, in sun and in shade, at two hours, with natural
rock in the same frame. The matter: [look.md](look.md). A clean lawn up to a wall undoes it: ruts,
trodden lines, damp and stone chips at the foot, in the ground's own material (page `built-ground`
of scenario-unreal-vegetation). What a severe eye still found on accepted work: run-off too faint
past 2 m, a few small stones round as pebbles, deep black holes in the faces, dressed stones
slightly soft at 1.5 m, grass on the heads too dark. Walk every way in stone as it was walked in
gray: a route that passed the plan at a 60 cm step stopped a character on a stair's flank.

## 8. A paving that was walked on

Streets, a square, a quay, a cellar, a bridge's deck. **Refused first**: too marked, too regular,
too clean; on a quay, rows that ran from one end to the other over a void of 40 cm. In the engine
since, on a town, a harbor's square and a bridge.

- **Flat heads.** A stone feet have used for centuries is level, its edges round by millimeters; the
  relief is between stones (a lift of some 3 mm, joints of 1 to 2.6 cm), never a dome a stone.
- **Unlike sizes, no long line.** Cut the floor in stones of several breadths, and let no joint run
  straight past 1.8 m. Strips of a street have two or three stones across and wander by some 6 cm.
- **Sorted by who uses it.** Carts: two tracks of large worn stones, a rut of 1 to 2 cm, small
  stones to the walls, a gutter each side. Feet: small stones, one gutter in the middle.
- **Joints are full.** Earth and silt nearly to the heads: 8 mm under them where wheels sweep, 4
  where nobody goes, over them along the walls. Then moss, weeds, straw and dung by place. An empty
  joint is a black line, and a black line is a grid.
- **What later hands did**: a mended patch of other stones, a sunk place, a length laid the other
  way, a line of slabs over a drain. Few, each with its place in the data.
- Each load from the quarry has its tone: patches, not a chequer.
- **A new floor draws from its own numbers and still draws those of the old one**, or every stone
  laid after it moves.
- A shared lichen that knows height alone turns a deck gold: keep it off what is trodden.
- **Hand it over** in `built.json` as `paving`: `outline`, the outer stones' own edge, and `top_m`,
  the height of its heads above the map's zero. The ground is cut to it, never it to the ground.
  Read both from the stones as made: a height said twice is two heights.
- **Bedded, never set down.** A slab lies in a trench as deep as itself and its bed; it is as thick
  as it would be under a cart (a hand and more), whatever is seen of it. Its head stands **0 to 3
  cm** over the earth beside it; 5 to 8 only where that earth was worn away, and the site says so.
  Past 6 cm unsaid, refuse it: the eye sees steps laid on a lawn. Measure from the **face**, never
  from the top of the stone's box: a few high points stand 2 cm over a worn face, and an earth cut
  to them drowns half the slab.
- **Its years**: most sink by a centimeter, one in seven by 2 to 3.5, and each leans a degree or so:
  one edge shows a finger of stone, the other goes under the turf by 2 to 10 cm. Where a slab is
  gone, the hole is a hollow of 4 cm, not a step.
- **A cart's stone way** is a slab after another under each wheel, end to end, polished, hollowed by
  a finger at the most (a groove of 5 cm fills with earth and one slab reads as two strips); the
  horse's path between them is earth, 2 to 3 cm lower. More slabs are gone the farther from the
  house. No rut in the earth beside a slab that bears the wheel.

One town's streets went from 143 MB and 16.6 M triangles to 88.7 and 11.0: flat stones cost less
than domes. Weak: moss of one tone over the whole.

## 9. A cairn, and the marks of a way in snow

Built by one man with what lies about. E seen in the engine, O offline only, S from a page or a
photograph, K known law, C chosen. All O; its signs from photographs of cairns on northern fells
(S).

**Signs**: a **mass**, nearly as wide at its foot as it is high, its faces leaning in at 70 to 75
degrees; blocks as frost left them, broad beds and broken corners, the great ones below; joints
crossed; small stones in every gap; no lime; it stands on bare rock. Two false ones were made first:
a heap of round stones reads as spilled balls, and flat stones one on another, **one stone wide,
read as a pile of plates that the first wind takes**, though every bearing in it passed.

**Laid course by course, by what bears**, over a map of the heap's height:

1. **Each course is of one thickness**, 25 cm at the foot and 13 at the head: blocks of all sizes in
   one ring leave steps nothing can lie on.
2. **The ring first**, stone against stone, long side inward and head out, six to nine at the foot.
   Of the stones that fit, the one whose end falls 15 degrees or more from every joint under it.
   Chosen without that, they stood in columns and the day came through between two.
3. **Then the heart and the gaps of the ring, the lowest first**, with whatever leaves the least
   void, small ones last, until nothing goes in: half of its stones are there. None may stick out of
   the face.
4. Over the shoulder two side by side, the next two across them; one broad flat stone over all.
5. A stone sits on the course under it, never on its neighbor's back; tilts of 8 degrees at most.

**Refused**: fewer than three stones abreast below seven tenths of the height; a stone that touches
on fewer than three sides of six round its middle, or with nearly half a turn that nothing bears;
the weight over any height falling more than 13 cm beside the stones under it. Then it is built
again from another number, as he would have. 2 m: a foot of 1.8 m, 90 stones drawn from 31 shapes,
held at the eleventh building; two minutes on the processor.

**Its years**: lichen on what looks into the weather, little behind; snow in its lee, a drift behind
it and a scour before it; four or five stones at its foot, half sunk, most of them downwind.

**A way in snow** is marked by small ones, 60 to 80 cm, **three to five stones one on another** (so
small, a stack may be), or a pole wedged in five: **each seen from the one before** in the weather
the way is used in, on brows the wind keeps bare, never in a hollow; higher than the snow that lies
there; the great one only where the way turns or meets another. Who owns it: the ways' file says
where, the site says why, stone makes it.
