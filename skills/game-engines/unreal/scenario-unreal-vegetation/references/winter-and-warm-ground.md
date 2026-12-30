# Winter, and ground that is warm of itself

Read it for a place under snow, a hot spring, a field of steam, a green hollow in a white country.
Snow as a body and as a state of matter: [weather](weather.md). Trees in winter:
[conifers](conifers.md).

Marks: **E** seen in the engine, **O** drawn offline only, **S** from a [source](sources.md), **K**
known law, **C** chosen here.

## A season is a cause

A place says its season **once**, beside its rock. There are four, not three: `leaf`, `middle`,
`fallen`, `midwinter`. Midwinter is not autumn: the leaf fell months ago, and rain and snow have
pressed it (K). A place in snow that says `fallen` gets a thick loose carpet of new leaves, and a
judge that asks for it.

|                         | Leaf                   | Middle       | Fallen                              | Midwinter                                                                                                |
| ----------------------- | ---------------------- | ------------ | ----------------------------------- | -------------------------------------------------------------------------------------------------------- |
| **Stands**              | All                    | Turning      | Bare crowns, tall grass, seed heads | Gray stems, seed heads, bramble red and brown, evergreens; the low grass is down                         |
| **Lies**                | Last year's rest, thin | First leaves | Thick, loose, in heaps              | The same leaves flat, dark, stuck: under half the thickness (C: 0.45); humps bare where the wind reaches |
| **Shade's green tufts** | Yes                    | Yes          | Few                                 | Nearly none (C: one in eight)                                                                            |
| **Judge asks**          | Litter thin            | Both         | Holes, heaps, a thick carpet        | No thick carpet; no bare snow-free ground without a cause; no snow where the ground melts it             |

A community says in which seasons it is seen; one that says nothing is seen in all but midwinter.
Give each its winter twin, or say why a layer rests (`rests`: "under the snow"). When you choose a
community, read **the country's own list first**, then the library: a choice by soil and damp alone
gives a wood in snow its summer twin.

## What snow does to a plant

Ask the depth `h` of the place's file, never a guess. Then each plant by its height and its habit:

| Plant                                           | Under `h` of snow                                                                                                                     |      |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ---- |
| Lower than `h`, soft or low                     | Buried: **not laid at all**. It is cost, and its tips through the snow look like a bad join                                           | K    |
| Up to twice `h`, soft (grass, fern, brown herb) | Bent to the snow, tips out, one in three to one in nine still seen                                                                    | C    |
| Stiff (seed heads, bramble, heath, young trees) | Stands, a cap on each fork                                                                                                            | K    |
| A tree                                          | A hollow round the bole, to a third of the depth within 0.6 to 1 m of the bark, wider under low boughs; a drift of 2 to 4 m behind it | O, C |
| Under closed evergreens                         | Half the snow, or less: the crowns hold it, and drop it in heaps                                                                      | K    |

- **Rime is not snow.** Snow lies on top; rime grows on every tip that faces the damp air, all
  round. Near steam, plants are white by their tips and dark inside. A plant painted white all over
  is plaster (O).
- **A brown fern is a skeleton.** The blades shrink, the midribs show, the fronds lie flat like
  spokes. Whole brown fronds read as fallen oak leaves (O).
- Under 15 cm of snow and more, the soil stays near freezing and not below (S). What comes out of
  the snow is pale, flat, wet, never dead gray.

## Ground that gives heat

One number drives all: `q`, the watts a square meter the ground gives. At a hand's depth, 15 cm, the
soil is about **q / 8** degrees over its surface (K: 1.2 W/m K, a moist soil). The snow left on it
is about `0.15 x (surface - air) / (q - what melts the day's fall)` meters, and never more than the
place's own depth (K). What melts the fall is 3.9 W/m² for each millimeter of water a day: 12 at 3
mm, 39 at 10. **Where `q` is no more than that, the sum has no answer**: the heat cannot keep up,
and the snow has the place's own depth. The belts below are for 3 mm a day; under a heavier fall the
melting edge begins at its own number. Measured fields that shed their snow give 19 to 230 W/m² (S).

| Belt                 | q, W/m²   | Under the hand | What grows and what lies                                                                                                                           |
| -------------------- | --------- | -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Hot**              | over 320  | over 40°       | Bare crust, pale; heat-killed soil; algae in bands only where water runs. Few flowering plants past 40° (S)                                        |
| **Warm to the hand** | 80 to 320 | 10 to 40°      | Mosses first: no roots, so they stand hotter ground (S). Rosettes flat on them, a small flower in midwinter. Lower and sparser toward the heat (S) |
| **Cool**             | 40 to 80  | 5 to 10°       | Green grass all winter, rushes; ferns at the rim, where the steam keeps the air damp (S)                                                           |
| **Melting edge**     | 12 to 40  | 1 to 5°        | Snow thins and breaks; brown grass just come out, flat; rime on every tip                                                                          |
| **Snow**             | under 12  | none           | The place's own depth                                                                                                                              |

- **A belt's width is not chosen.** Heat falls by a constant factor each so many meters, `L`. A belt
  is `L x ln(q1 / q2)` wide: with L = 2 m, warm 2.8, cool 1.4, edge 2.4 m. A steep field has a hard
  edge and hardly any green; a gentle one has a meadow.
- **Fray it.** The heat comes by cracks: let the limits wander by a fifth of the heat (C). Rings
  drawn with a compass are the first thing seen from above.
- **No live tree over 8.4 W/m²** (S: conifers grow as elsewhere below it). Where the heat has moved,
  dead trunks stand in the warm ground, white to the height of the crust. They are the best sign
  that the field is alive.
- **A water's bank** is warm by the water, not by the soil: cress with its feet in it, moss on what
  it wets, one belt.
- Where the picture of the heat is clipped (white at 200 W/m²), "hot" cannot be read past it. Then
  take the top of the picture as hot, and say so in the numbers.

## The files it reads

Beside the relief, from who makes the liquid and the thaw, on the masks' own grid: `mask_warm.png`
(white: 200 W/m², 16 bits), `mask_bare.png` (white: no snow lies), `mask_snow_cm.png` (white: 200
cm, 16 bits). Without the last, the depth is the place's `cold.snow_cm`, less what is bare. The
ground gives back four masks to the plants, so that soil and plant read one limit: `warm_hot`,
`warm_hand`, `warm_cool`, `melt_edge`. Never let a plant's layer make its own.

## Small plants from numbers

Five kinds are enough for all belts (E, one trial ground): a moss (cushion and mat), a fern in a
crown, a cress, a rosette with one flower, a rush. Each in green, rimed and browned: **one maker,
three words** (`rime`, `dead`, `fallen`), never three models.

- **Moss** is shoots, not a bump: 300 to 900 stars of leaves on a low dome, tips paler than the
  heart. The dome alone is a green stone.
- **Fern**: the half width of a leaflet is at most half the space to the next. Wider, the frond
  closes to one leaf and the plant becomes a bird's-nest fern (O).
- **Rosette**: leaves press the ground, the oldest outside, browned. The flower is one in four
  plants.
- **Rush**: a tuft leans out from one point; heads small, brown, to one side. Straw for winter is a
  color of its own, not a share of dead blades.
- 2,000 to 27,000 triangles, no picture; lay a mat 7 to 13 to the square meter in clumps. On disk
  0.6 to 8.8 MB each; 2,200 of them over 25 m by 25 m cost about half a millisecond from a man's
  height (E).
- **A brown needle on each plant is the grower's own stem** (E, mended). The preset makes it of
  whole internodes: 25 cm, 7 mm wide, 1,997 triangles, whatever length or cycles are asked. A
  shorter internode forks and carries its piece two or three times, askew. Put a scale node between
  the grower and the mesh, 0.02, and give the width back five times: 5 mm of stem, 78 triangles, one
  piece, the same bones. Then **read it**: the step measures the bare stem and the leaves in the
  mesh and refuses a plant whose stem passes three quarters of its leaves.
- **Never many parts on a stem made that small.** The editor fell while Nanite built the far form of
  plants of forty and sixty fans, at a two hundredth of the stem's width and again at a tenth of it:
  the width was not the cause. Plants of one to six parts pass (E, five turfs and all the one-part
  plants). **So a cushion is one part** (O): a dome of a few lobes, not a half ball; 200 to 500
  rosettes set on it by even spacing, closer at the rim; under them a dark heart that dives a sixth
  past the rim, or a brown wall shows there; flower stalks from the dome, their heads balls of small
  five-petaled flowers. 14,000 to 27,000 triangles, and no stem to hide. A mat of trailing shoots is
  made the same way: shoots lie out from one root, leaves in crossed pairs, flowers above.
- **Whitish smears on moss are its shine** (E): with the specular put out they go, with the
  antialiasing put out they stay. A mat's leaves share the normals of the mound under them, so whole
  patches catch the sky at once. Moss: roughness 0.88, specular 0.12, light through the leaf 0.14;
  cress 0.48, 0.28, 0.24; fern 0.60, 0.22, 0.30. The smears are gone.
- **A green is a number beside a white.** On photographs with snow or white paper in them (S), white
  being 1:

|         | Middle of the leaves            | Red / green  | Blue / green |
| ------- | ------------------------------- | ------------ | ------------ |
| Moss    | 0.12 to 0.24, its lit tips 0.27 | 0.62 to 0.86 | 0.03 to 0.40 |
| Cress   | 0.12 to 0.26                    | 0.42 to 0.70 | 0.04 to 0.32 |
| Rosette | 0.12 to 0.36                    | 0.38 to 0.70 | 0.05 to 0.32 |
| Fern    | 0.07 to 0.26                    | 0.41 to 0.74 | 0.15 to 0.47 |

In the engine put a white ball beside the plant and read the lit tips: our first moss gave 0.31 with
its shine, the second 0.17, too dark. Its leaf was then raised by 1.45 (worked out, not seen again).

### Where they stand

Rules read from the place's own relief, water, heat and stones (E for the look of each, C for the
numbers):

- **Moss fills hollows and climbs a stone by its foot.** Three bodies: a mat, a dish for the hollow,
  a mat whose far edge goes up 13 cm. On open ground the mat is small and seldom. The body of a mat
  that climbs must dive at its edge, or a flat green sheet shows beyond the leaves (E; mended in the
  piece, not seen again).
- **Rosettes come in patches**: large and close at the middle, small and apart at the edge. Even
  ones look sown.
- **Cress stands in the film of water**: from 1 cm above it to 3.5 cm deep. None on dry earth.
- **Ferns by two and three, in the lee** of a stone; never one by one over a slope.
- **Reeds stand in beds**, in slow water over earth or silt, from the edge to a step and a half in:
  high and whole at the bed's middle, low and broken at its rim, fallen the way the snow slid.
- **Rimed plants on the cold side** of the melting edge, browned ones on its warm side: two layers,
  one belt.
- **A thicket is a clump of three ages.** The oldest close at its middle, the next round them,
  suckers at the rim and a step beyond; feet nearer than half a plant's width, so that they grow
  into one another; 3 to 6 m across, wider than high. One bush alone is a small tree.
- **A birch comes again from its own foot**: one stem, or two or three of unlike age a hand or two
  apart, each leaning out. Trees apart, not one trunk that divides.

**How a habit joins a place.** A mask of half a meter cannot say "at this stone's foot". So a habit
is worked out once for a place, with no engine, into rows (north, east, up, turn, size), from the
place's own files: heat, relief, the springs' crusts and runnels, the river's banks, its loose
stones, its wood. The laying takes the rows as they are; where none were worked out, the community's
own density holds. Then **count by belt of heat** and stop on a fault: a woody plant over 8.4 W/m²,
a belt with nothing in it, more than one plant in fifty on hot ground. A picture from above, one
color a kind, shows the rest in one look (O).

- Take the height from the spring's own form where there is one: its crust stands up to a third of a
  meter over the relief, and plants laid by the relief are under it (O).
- No root holds through more than 10 cm of crust (C).

## What stands bare in winter

| Plant                      | How                                                                                                                                                                                                                                         | What it costs                                                                                                                                                                                               |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| White-barked tree, bare    | The summer tree's own habit in a recipe of its own: limbs that rise and droop, a foot 2.2 times as wide as the trunk, hanging shoots along the whole of each outer bough. The crown is one brown haze, never tufts at the ends of bare rods | 0.26 to 1.2 million triangles, half of what tufts at the ends cost; 128 to 1,009 bones; 9 to 45 s to grow (E for the numbers; its look O)                                                                   |
| Thorn, bare                | A thicket, not a tree: many stems from one patch of soil, near upright, short side twigs square to them that end in spines, one curled brown leaf here and there, snow in the forks                                                         | Three ages: 1.3 million, 0.63 million and 96,000 triangles; 661, 171 and 49 bones; 5 to 27 s (E for the numbers; its look O). Some sixty plants make a thicket 5 m across: price it before you lay many (O) |
| Reeds broken by snow       | Straw in one piece: a third stand with their heads, the rest snapped at a third or a half, tops hanging (E)                                                                                                                                 | 1,300 to 2,900 triangles, 0.3 MB                                                                                                                                                                            |
| Trunk killed by hot ground | A form of [dead wood](dead-wood.md), on its bared roots, white in tongues from the foot up                                                                                                                                                  | Said there                                                                                                                                                                                                  |

- Trees, thorn and reed are grown, never modeled: only the spray is a piece. A bare tree is the same
  species as its summer self.
- **White bark is black at its foot.** Cracked plates up to 0.5 to 0.8 m, parting upward into lone
  dark diamonds, then white with fine level lines (S). A clean white cylinder is a pole.
- **Snow plasters the weather side** of a trunk and lies in its forks, by the place's own wind.
- **The white foot is a height, not a mask**: read from the plant's own origin, so a trunk sunk or
  scaled keeps it. Two or three such trunks say more of the heat than all the green (E).
- Seen from 10 m, all the small plants of this ground together cost 0.2 ms, and 0.8 before the stems
  were made small (E, 1,920 x 1,080, card not noted).
- **Snow has a thickness**: where it is raised, a moss or a rosette under it is gone, and only what
  is taller shows (E). It proves the table above: do not lay them.
- They are lower than anything that can be picked, and look like nothing that can.

- **Snow on a thin twig is a thread, not a cushion** (E for the fault, O for the mend). Lumps 2 cm
  wide and 8 long, set on the "up" of a spray that is then hung at any angle, read as white leaves:
  a thicket in snow became a bush in leaf. Follow the shoot, 2 to 4 mm to each side, on four spurs
  of ten, with no up.

## What says it is wrong

| Seen                                                | Cause                                                                                                                                                                                                                                                                                                                                                                                               |
| --------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Red and gold leaves on snow                         | The season says `fallen`                                                                                                                                                                                                                                                                                                                                                                            |
| Green lawn out of the snow, with no warmth under it | A summer community; no `season`                                                                                                                                                                                                                                                                                                                                                                     |
| Rings round the spring                              | Limits not frayed, or a distance used in place of the heat                                                                                                                                                                                                                                                                                                                                          |
| Snow to the water's edge of a hot pool              | `mask_bare` not read                                                                                                                                                                                                                                                                                                                                                                                |
| Green, then snow, with a clean line                 | No melting edge; or a depth that comes already cut from the thaw's picture, which no rule frays. Every edge of snow goes by one rule: tongues down the hollows and the sides with no sun, islands in the lee of tufts and stones, thin over some 2 m before it ends. Petals: a noise of one width. Holds on open ground (E); along a stream's bank and at a wall's foot it still ends on a line (E) |
| Live trees beside the vents                         | Trunks laid by slope and soil, not by `q`                                                                                                                                                                                                                                                                                                                                                           |
| No ground at all, and nobody says so                | The country names no rock: the check must say it in a line                                                                                                                                                                                                                                                                                                                                          |

## A place with ice

The ice is laid by its own maker (scenario-unreal-water). The ground must be told of it, or a warm
bank stays white and a frozen one stays wet.

| The ground is told                                | By whom                                 | It does                                                  |
| ------------------------------------------------- | --------------------------------------- | -------------------------------------------------------- |
| Air, days of cold, snow that falls a day          | The place's file, once                  | The season, the depth in the open                        |
| Heat through the ground, W/m²                     | The spring's maker, then the thaw       | Bare, damp, green; the belts of plants                   |
| Where the snow ends, and the last 1.6 m before it | The ice's maker, a picture on the place | The wet hem, the lace                                    |
| How thick the crust of ice is, to 0.3 m           | The same picture                        | No plant, no loose leaf, no puddle under it              |
| Where the deep snow is a body of its own          | The mantle's maker                      | Its own film gives way there: never two snows            |
| That the water is frozen                          | The ice's record: present or not        | Water that runs open bares its bank; frozen, it does not |

**The order**: springs, stream, ice, warmth, snow's line, mantle; then the ground; then the plants,
which read the ground's answer (O).

**Lay the ground again** when one of these files is newer than its own answer: the relief, a
spring's heat, the course of the stream, the days of cold, the ice's record. Not when only the look
of the ice changed. The thaw is played twice: before the ice, which needs the heat, and after it,
since ice changes what is open (O). A ground laid before the ice keeps the bare banks of a running
stream under a frozen one.
