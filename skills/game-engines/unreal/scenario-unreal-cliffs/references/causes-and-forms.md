# Causes and forms

A form is asked of a place, not of a catalog. Read the ground, know the rock, find the cause, then
draw the form. **A form with no cause is refused, and the answer says what the place would need.**
What shows the need: on one coast laid by chance there were 21 brows on a kilometer, one each 45 m,
and none had a reason. After the reading, 3.8 km had 18 places in all: 4 notches, 4 brows, 1 cave, 1
gully, 1 scar, 6 stacks, 1 arch.

## The reader

Three commands, system Python, no editor. Meters; x to the north, y to the east.

| Command                                                                 | What it does                                                                                                                                                         |
| ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `wall_ground.py read <height> <table.json> <wall.json>`                 | Finds the walls of a height map, as lines                                                                                                                            |
| `causes.py read <height> <table.json> <wall.json> <rock>`               | Lists the places with a cause, and for each form that stands nowhere what the best place lacks. Writes `<name>.causes.json` and `<name>.causes.png`, seen from above |
| `causes.py why <height> <table.json> <wall.json> <rock> <x>,<y> <form>` | One spot: yes and why, or no and what it would need                                                                                                                  |

`<rock>` is a name of `scripts/cutter/rocks.json`: what it bears, what it never stands as. The needs
and the sizes of each form are data, `scripts/causes.json`. What it finds is what the wall's file
says under `forms`: a name and a place, each once ([laying](laying.md)). The event is cut first, the
running wall is planned round it. With no map of your own yet,
`wall_ground.py make <wall.json> <height.npy> <table.json>` writes the ground of a stack or of a
gorge before anything stands on it. Give a gorge a wide floor: at 18 m its brows closed over it, at
46 it stayed open. Its river runs by the outer bank of each bend. The table it writes says where the
made ground ends: no wall is read past it. Add `weak` to that table yourself, or no brow and no
alcove can be found.

**Say in the table what a height map cannot show.** A word left out is a cause never found:

| Word                                                                 | What it opens                                                                                             |
| -------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `sea_m`                                                              | Waves: notch, brow, cave, stack, arch. Unsaid, there is no sea                                            |
| `river`: `line`, `level_m`, `wide_m`, and `flow_m3_s` if it is known | The outer bank of a bend, and falls. A point each few meters: a line of three corners has no bend to read |
| `weak`: `top_m`, `hard_m`                                            | A thin weak or tight bed inside a hard one, and the thickness of the one bed over it: brow, alcove        |
| All the beds at once, from a map's own words                         | `wall_ground.py beds` writes them ([laying](laying.md))                                                   |
| `joints_deg`                                                         | The ways the upright joints run: gully, cave, arch                                                        |
| `sun_deg`                                                            | Shade for an alcove; 180 when unsaid                                                                      |

Give the map 600 m around the walls when the sea or the rain counts: past its edge the ground goes
on as it ends.

Tried on three made grounds, half a second to a second each. In a hard limestone:

- **A gorge with a bend**, its plateau tilted to a low of the rim: 5 places on 2.5 km. An undercut
  of 116 m on the outer bank and the brow over it; under the low, a gully and an alcove; one small
  gully elsewhere. Nothing on the inner bank.
- **A straight dry wall** of 440 m under a level rim: none. All eight forms refused, each with what
  it lacks.

In red beds, a gorge of 3.4 km of walls with a weak foot and a tight shale named: 3 places. A notch
of 36 m on the outer bank, the brow over it, and one alcove in the shade.

**What it does not know**: wind, frost, salt, water that dissolves, lava, and a river's loop round a
neck. It says so when asked. **What to correct by hand:**

- A river's undercut always gets the least depth, 1.5 m, and its number stands at one end of the
  stretch: the strength read there is the sea's.
- One low of the rim can give a gully and an alcove at one spot. Draw one, or the alcove beside the
  gully's bed.
- A slope between two hard beds of the table is a soft bed, never a heap. Without the table it would
  be read as one.

## What is read before anything is allowed

- **The wall**: height from foot to head, the way it looks, how far it stands forward or back of the
  wall about it.
- **The sea**: open water before it, looked for by rays. A wave needs distance; 600 m was the least
  used.
- **The river**: its edge, its level over the foot, the outer side of its bends.
- **The rain**: how much ground drains to each spot of the rim, and where the rim is low.
- **The beds**: which are weak, at what height, and which hard bed each carries.
- **The joints**: their directions against the way into the wall.
- **The heap that already stands** in the ground: its height, slope and length.
- **The narrows** of high ground: where a blade is thinner than what lies on both sides of it.

## The forms

The bounds are those of one project: orders of size, each with its reason. **None was measured on a
true coast.** Set yours, keep the reasons.

### Notch: a level cut at the foot, a roof over it

- **Cause**: waves over open water, on a nose; or a river thrown against its outer bank. Sand
  carried by wind is a true cause too, but the reader knows no wind.
- **Allowed**: strand of 4 m at most; 70 degrees of open water; a wall of 15 m or more over it; a
  stretch of 12 m or more. River: 6 m away at most, bend tighter than eight widths.
- **Size**: 2 to 4 m high, 1.5 to 5 m deep, dying out where the wall turns from the water. 110 m
  between two: a nose has one, the bays beside it have none. Two within 400 m are two cuts
  ([laying](laying.md)).
- **Refused**: a sheltered or a filled foot; sand, peat.

### Brow: a hard bed left out over a soft one that has gone

- **Cause**: the notch has brought down what was under a named weak bed, and the hard bed still
  holds.
- **Allowed**: that weak bed within 12 m of the water; a hard bed that bears at least 1.5 m of lean;
  a stretch of 8 m or more.
- **Size**: at most three quarters of the lean at which the bed would break, the share the cutter
  allows, 5 m at most. It **follows that bed**, and ends where the bed goes under or a joint stops
  it. Past the bound it has fallen: draw a scar and a heap.
- **Refused**: chalk, clay, sand, peat, tuff. A hollow whose only reason is "frost" is not decided:
  no map says where.

### Alcove: a shallow cave under an arching roof, a spring in its back

- **Cause**: rain gathered over a tight bed comes out of the wall on it, in the shade.
- **Allowed**: a tight bed; four hectares of ground draining to it; a side turned from the sun; a
  wall that already goes back; 22 m of height.
- **Size**: 0.3 of the wall high (5 to 25 m), 0.15 of it deep (3 to 15 m), and never more than its
  hard bed allows: 0.7 of the bed high, as deep as the rock left over it bears. That is the cutter's
  own bound, so what is asked is cut (a bed of 20 m: 4.4 m deep, where 10.2 was asked before); the
  reader says no width: 1.4 to 1.8 of its height served once. 400 m between two: one great spring,
  not ten small ones.
- **Refused**: slate, granite, basalt, chalk, soft ground.

### Cave: a room opened along a joint

- **Cause**: the sea driven into a joint where the wall already goes back. Water that dissolves
  limestone, a roof that fell and lava are true causes the reader cannot see: [caves](caves.md) has
  them, and the forms, ways and rooms of each.
- **Allowed**: a joint within 15 degrees of the way in; 30 m of rock behind; an inlet begun, 5 m or
  more; 22 m of wall over it.
- **Size**: its height is that of the first weak bed (3 to 15 m), its depth 1.8 times it (5 to 30
  m).
- **Refused**: clay, sand, peat, granite, tuff. Through a blade it is an arch, and has an arch's
  needs.

### Gully: a joint opened from the rim by the rain

- **Cause**: this ground's rain leaves by this low of the rim, down a joint.
- **Allowed**: 4,000 m2 of drained ground or more; a rim 1.5 m lower than beside; a joint within 30
  degrees of the way in.
- **Size**: 1.5 times the low of the rim (2 to 12 m). 60 m between two.

### Scar and heap: the hole a fall left, what fell under it

- **Cause**: a notch, a brow or a joint let go, or frost; a date can be said.
- **Allowed**: a heap of 7 m or more at 24 to 42 degrees, 16 m long or more, against a wall of 22 m
  or more.
- **Size**: between two joints, its head stopped by a bed; its volume is the heap's, less the
  swelling. 90 m between two.
- **Refused**: a scar with no heap, unless water took it; a heap with no scar.

### Stack: what is left of a headland

- **Cause**: it stood in line with a point of land, of the same beds.
- **Allowed**: 170 m from that land at most; within 50 degrees of the headland's line; no higher
  than it; open water. Off a bay nothing says the land went that far.

### Arch: what is left of a wall something went through

Four causes, and no others. **The reader knows the first alone**: a loop of a river, a cave's roof
and a parted alcove are yours to show on the map and to say by hand.

| Cause                         | What the ground must show first                                                                  |
| ----------------------------- | ------------------------------------------------------------------------------------------------ |
| The sea pierces a headland    | A table that ends in a narrow blade, sea on both sides, a joint across it; stacks in line beyond |
| A river cuts through a neck   | A loop of a gorge that nearly meets itself, both banks of one bed and one height                 |
| The roof of a cave falls in   | Two hollows on one line, the strip between them still there                                      |
| An alcove parts from its wall | Thick sandstone, an alcove under a free edge, water from behind                                  |

- **Two anchors in one mass**, read, never invented. Each side is a wall that stands. At sea the far
  one may be a mass of the same table: as high, 1.4 times as wide as the narrow at least, never a
  leg.
- **Bounds for the sea**: a narrow of 6 to 26 m; 22 m of height; two heads within 5 m but for the
  dip; a joint within 40 degrees of crossing it.
- **The opening follows the joint** that crosses the blade, so it is seldom square to it, and it is
  wider on the side the waves come from.
- **It tells its future**: the stack beyond was the last arch; the notch behind is the next.
- **Rare**: one or two in a region, each named on the map, 600 m apart at the least. A tool never
  sows them.
- **Refused**: one anchor only; heads that differ by more than the dip; an end that is a cut wall;
  nothing that could have opened it; chalk, tuff, soft ground.

### Fall: a river that leaves its bed for a lower one

The river's line says where it runs; the ground under it, where it falls: steeper than 50 degrees, 2
m or more (chosen). Drops parted by a tread of two widths or less are one fall, in steps. Its
**kind** is its first cause that holds:

| `kind`             | Cause                                            | What the ground shows                                                  |
| ------------------ | ------------------------------------------------ | ---------------------------------------------------------------------- |
| `springs`          | Rain over a tight bed comes to light in the face | The river starts 5 m or more under the ground behind it                |
| `two arms`         | A mass that holds parts the river                | Two lines that share their upper part, 60 m apart at most at the brink |
| `stair`            | Hard beds and soft ones in turn                  | Two drops or more: a pool on each tread                                |
| `hanging valley`   | The larger river, or its ice, cut faster         | A river 1.8 times as wide within 60 m of its foot                      |
| `veil over a brow` | The spray eats the weak bed under the lip        | A named weak bed within 12 m of the foot, under a hard bed that bears  |
| `veil`             | The lip alone is harder                          | None of these: the water keeps to the face                             |

One line of `causes.json` holds, beside what every form has:

```json
{
  "form": "fall",
  "kind": "veil over a brow",
  "lip": [
    [200, 63.5, 59],
    [200, 56.5, 59]
  ],
  "drop_m": 40,
  "wide_m": 7,
  "flow_m3_s": 4,
  "flow": "said",
  "behind": {
    "form": "brow",
    "deep_m": 4.3,
    "high_m": 9,
    "floor_m": 19,
    "roof_m": 28,
    "walk": true
  },
  "pool": {
    "outline": [
      [185.3, 60],
      [186.3, 55.8]
    ],
    "level_m": 19.3,
    "deep_m": 3.2,
    "deepest": [194.9, 60]
  },
  "clear": [
    {
      "outline": [
        [204, 65],
        [193.4, 65],
        [193.4, 55],
        [204, 55]
      ],
      "from_m": 19.3,
      "to_m": 60
    }
  ],
  "blocks": { "stay_from_m": 0.5, "stones": [{ "at": [182, 62, 17.2], "size_m": 4.2 }] }
}
```

- **`lip`**: two points, level, the rock's own height. A lip that slopes sends all the water to one
  side.
- **`behind`**: a hollow only where a hard bed lies over a named weak one the spray reaches; else
  `"none"`. As deep as a brow. `walk` is true when one can stand between the rock and the water and
  step in from the pool's edge.
- **`pool`**: where the water lands (a free throw from critical depth on the lip), and as deep as it
  digs: 1.90 H^0.225 q^0.54 [Veronese 1937], H the drop, q what passes a meter of lip, in meters and
  seconds. That is the most, found on loose stones: rock is dug more slowly. Its outline is chosen:
  three depths past the landing, sides at 1 in 1.5. Its level is the sill the stream leaves by.
- **`clear`**: **the notch's flanks stay 1.5 m clear of the water** on each side, before the lip and
  over the river's last 4 m (chosen; seen: flanks laid against the sheet walled it up).
  `wall_line.py` holds it.
- **`blocks`**: what fell from the brow and the stream cannot move, wedged from one bank then the
  other. The least size comes from the stream's depth and slope [Shields, at 0.045; depth by
  Manning, 0.05]; the largest is the bed's thickness.
- **A flow nobody said** is read from the width, 4 times its root for a stream in stones, the number
  of scenario-unreal-water, page `flow`, and `flow` says so. Lacey's 4.8 [1930] is for canals in
  silt: it gave a third less water than the river was laid with.
- **Its rock**: `scripts/cutter/event_masses.py` turns this line into masses of the one engine
  ([mass](mass.md)). Add `bank_m`, the level of the ground beside the lip. The river's line must
  reach the rock on ground, never on air. **Its step in the drawing stands at the far end of the
  rock**, not at the lip: the ground is gone under the rock, and a tool that fits a river to its
  ground takes that void for its bed. With the step 4 m too near, a brook ran in a trench 8 m deep
  for 60 m and a way forded it at 49 degrees, for 14 before.

Tried on one made ground of four rivers: a stair of five steps, a veil over a brow, a hanging
valley, springs. Two arms and the plain veil were not met. One was cut for a plot of a game, 30 m
high; it was judged in gray in its place, not yet in the engine. **It does not know** a landslide
that dams, a fault, or ice; the water itself is another skill's.

## When a form is wished for and the ground has no cause

Say what is missing, then offer the choices in this order:

1. The nearest place where the ground does give it.
2. The change to the map that would give the cause: a river moved, a headland narrowed, a soft bed
   named. That is the map's work, in scenario-unreal-cartography.
3. What would stand there instead: a scar, a gully, calm wall.

A wonder that breaks a bound on purpose is allowed once, if the user asks for it by name, and the
place then says what holds it.

## A wall has a history

Write it before anything is laid, in a few lines: what made the wall, what eats it and where, what
fell and when, where that lies now, what lives there.

- One event that can be named for every 60 to 100 m of wall, never evenly spaced; calm wall between
  them.
- The heap answers the scar in place, volume, shape, color and age.
- Neighbors differ by their past. A mirror or a change of scale hides a copy for a moment only.

## Traps

- **Beds told twice disagree.** The table of heights is no second ladder: it says where walls start
  and stop, and it is written from the map. On one project the map's levels and the wall's own
  ladder were more than 1.5 m apart for 80% of the weak beds. One source: the rock's file, hung from
  the head of each story.
- **A bed nobody called weak gives no brow.** The map or the rock's file must name the weak ones;
  there, a row that stands back by 0.4 m and is 0.35 m thick or more.
- **An overhang by accident is an overhang.** After the reading, 17 pieces still leaned out by 1.6
  to 3.3 m, and only 2 had a cause. Count them after the laying, on the meshes.
- **The reader must answer the same whoever asks**: from the ground and the words alone, never from
  pieces already laid.
