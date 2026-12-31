# The mass

A mass says a shape, a size, a place and a seed, and the name of its rock. **It holds no number of
the rock**: it may say how much of it broke in this place. Masses live in families,
`scripts/masses/<family>.json`: one or more a rock, `loose_stones` for any rock, `arch_example` for
a body read in its ground.

At the head of a family: `rock`, `out` (where the pieces are written), `most_triangles`, `foot_m`
(how deep the foot is buried; 3 m in both rocks), then `pieces`.

## A calm story

A story is one height of wall, laid beside others. On one project: 21 to 30 m wide, 26 to 37 m high,
750,000 triangles at most, eight for the limestone and three for the slate. **A wall of one family
needs eight or more characters.** Give each a line of words before any number (`is`), such as "a
sheer calm face, parted from head to foot by one great joint".

Characters that served: a prow; a calm face with one joint; a wide cleft with a slab wedged in it; a
pillar half parted; three columns with a narrow one between; thin beds gone back like stairs; a face
scaled by old falls; one thick bed standing out. At least one in four is calm.

**What is remembered is an event, and an event is laid once.** An arch, an alcove, a broken prism at
the foot, a pillar free of its wall, a great heap: cut in a running piece, it was known again thirty
meters on, in the first picture its owner saw. Test a running piece in one line: describe it to
somebody who has not seen it. If the description would find it again among eight, take that form out
of it.

- **Running pieces** differ by what nobody describes: how wide their faces are, how deep each
  stands, where their joints run and where they stop. No `shells_at`, `stubs_at: []`, no `hollows`.
- **Events** are masses of the same rock, same height, named for what they are (`sandstone_alcove`).
  The planner never draws one: it stands where the place has its cause, and never twice within 400 m
  ([laying](laying.md)).
- **What fell from an event is the event's own heap**, cut in its frame and laid with it where the
  ground is level. On a slope it is sown block by block instead ([laying](laying.md), "Heaps").

**In a rock of level beds** the words of a piece are:

| Word                       | Says                                                                                                                 |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `wide_m`, `high_m`, `seed` | Size and draw                                                                                                        |
| `cols`                     | Columns from the left: [width, out (below 0: in front), meters of head gone, `"through"`, {`yaw`, `aside`, `flare`}] |
| `back`                     | [[meters under the head, how far in]]: the face goes back or comes out with its height                               |
| `stones`                   | A mass by itself: a slab wedged in a cleft, a thick bed standing out                                                 |
| `scars`                    | A hollow of this piece: [where, width, meters under the head, height, depth, how fresh]                              |
| `tiers_m`, `parted`        | Beds its columns may break at; thick beds come apart in thin ones                                                    |
| `blank`, `swell`           | How much of it no bed crosses; how a calm face swells                                                                |
| `turn_deg`, `turn_m`       | A corner: how far the wall turns, over what radius                                                                   |
| `masses`, `breaks`         | How much broke here: hollows, flakes, `split`, `busy`, `calm`                                                        |

- A column narrower than 3 m, or 3 m or more back, is a **cleft**. It narrows inward (`flare` of its
  neighbors) and upward (`aside`). Its back is several masses at several depths, with stones wedged
  in it. One flat mass at the back is a cellar.
- The two end columns stop where the width says, upright from head to foot. Left to chance, one
  story lost 2.4 m on its right and the wall behind showed.
- Columns that break nowhere say `through`. Mix both kinds in one piece.

The calm story of the limestone, whole:

```json
{
  "name": "white_storey_b",
  "is": "A sheer calm face, parted from head to foot by one great joint",
  "wide_m": 24.0,
  "high_m": 34.0,
  "seed": 1202,
  "blank": 0.45,
  "swell": 0.24,
  "cols": [
    [13.6, -0.3, 0, "through"],
    [0.7, 3.2, 0],
    [9.7, 0.35, 0, "through"]
  ],
  "masses": { "hollows_100m2": 0.2, "flakes_100m2": 0.0, "split": 0.2 },
  "breaks": { "busy": [0.6, 0.76, 7.0], "calm": 0.09 }
}
```

**In a rock of sheets** the word is `fins`, from the left: [thickness across the sheets, how far in
its end stands (below 0: out), meters of head gone]. Where a fin stands before the next, its side is
a great smooth slab. Where several end together, a book's edge. "From the left" holds while the
governing plane dips to the right; when it dips to the left, they count from the right.

- The calm one: six fins of 2.4 to 8.5 m, `end_m` small, `part_m` long.
- **`looks_deg`** says the bearing the wall looks to: 0 north, 90 east, 180 unsaid. The engine turns
  the rock's planes by it, and the look follows.
- **A piece may be turned a little when it is laid**, by what its sheets bear, and never mirrored: 4
  to 21 degrees for the slate ([laying](laying.md)).
- The torn one: nine fins of 1.2 to 3.6 m, heads 0 to 14 m gone, `splay` high.

**In one thick bed** ([its words](massive-bed.md)):

| Word                                  | Says                                                                                                                                                                                     |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cols`                                | Prisms from the left: [width, out (below 0: in front), meters of head gone, {`yaw`, `left`, `right`: [degrees a flank turns, share of the width it takes]}]. Unsaid, the rock deals them |
| `shells_at`                           | The scars of this piece: [middle, crown in meters under the head, width, how many arches, its own words]. An event's word. Three arches on a prism 3 m wider than they are read at 60 m  |
| `stubs_at`                            | Broken prisms: [middle, width, how far out, height as a share of the bed, turned by]. An event's word; `[]` for a running piece: unsaid, the rock deals some                             |
| `prisms`, `stubs`, `splits`, `shells` | The rock's own words, more or less of them here                                                                                                                                          |

**A bed taller than a story** is cut in stories that share everything: one `bed_seed`, one width,
`bed_m` the whole height. The upper one says `on_bed` (no foot, no thin beds under it). The lower
one says `ladder_from_m`, how far under the bed's head it begins. Two stories of 30 m were made so
in twelve pairs, and from 60 m the join was not found, in gray or in the engine. A third and a
fourth are the same words, never tried. Its family names them together, from the head down:
`{"name": "a", "parts": ["a_high", "a_low"], "down_m": 30}`. The planner then moves them as one
rock: one turn, one set back, never one without the other. Named one by one, it set the upper half
back from the lower and drew the join it was cut to hide.

**In blocks between joints** (granite, basalt in columns): `cols`, `lost`, `stands`, told in
[blocks](blocks.md).

## A block, a corner

- **Blocks** of 9 to 13 m by 11 to 14 m fill what the stories leave: three for the limestone,
  260,000 triangles each. The same rock in small, never another country's stone.
- **A corner** is a story that turns (85 degrees over 10 m). Say what happened to its edge: whole to
  half the height, fallen above.

## A heap

A heap is `"heap": true` and `fallen`:

| Word              | Says                                                                                    | Limestone, slate          |
| ----------------- | --------------------------------------------------------------------------------------- | ------------------------- |
| `fans`            | [[where along the wall, how far its foot goes]]: where it was fed from                  | Five fans, 2.6 to 7 m     |
| `sizes_m`         | [from, to, how many at most (0: until nothing lacks), where: 0 foot, 1 head, -1 buried] | 0.25 to 3.2 m, seven rows |
| `cover_m`         | Depth kept for what is seen                                                             | 0.4, 0.35                 |
| `sink_m`, `fresh` | How deep it lies in the ground; share of the last fall                                  | 0.2, 0.08; 0.3            |

Stones are let fall by dozens where the heap still lies under its slope, on what rests already,
until nothing lacks. **Do not deal them by number**: a foot 7 m deep at 35 degrees asks for 189 m3,
and two heaps dealt by number held 48 and 28, and lay at 13 degrees. Changing the friction alone, or
letting stones fall nearer the wall, did not bring the slope; feeding did. Measured on the finished
meshes, over ten strips: 31.2 degrees for the limestone (34.5 over the best five), 30.8 for the
slate (33.1); 5.3 m high at most.

**Thick blocks roll away.** With near-cubes (4 or 5 sides, corners 14 degrees off square) a heap
came out as dice, 622 stones gone. Sides 4 to 6, 24 degrees off square and a last row of 0.28 to
0.65 m held it; it still lay at 25 degrees where flat blocks lie at 31.

A heap has a back: it leans on a wall. Laid free on flat ground it is a pile somebody made.

**A heap fed from its hollow** says `from`, the mass that has the hollow, cut first. In blocks
between joints it is made of the very cells the wall lost ([blocks](blocks.md)). Its volume is what
is missing there, swollen by the rock's `swell`, less `took`, the share that water or wind carried
off (0 to 1); its width is the hollow's. One alcove missed 1,246 m3. Its heap takes 0.72 off: all of
it left there would hide the alcove.

## A hollow

`hollows` is a list, in any rock: {`form`, `at_m` its middle, `wide_m`, `high_m`, `deep_m`}, and if
wished `floor_m`, `slab_m`, `wet`, `seep_m`.

| `form`    | Its cause                             | Its shape                                                                          |
| --------- | ------------------------------------- | ---------------------------------------------------------------------------------- |
| `notch`   | Water or sand at the foot             | Deepest a third of the way up                                                      |
| `brow`    | A soft bed gone under a hard one      | Deepest under the bed that holds                                                   |
| `alcove`  | Water that comes out over a tight bed | A vault that dies out at both ends                                                 |
| `shelter` | A weak bed at the floor of level beds | Wide and low: each bed over it opens less wide and less deep than the one under it |

It is as deep as its roof bears, and the engine **refuses** more: 25 m wide and 7.5 m deep passed in
the sandstone, 12 m was refused, for its roof bore 8.5. The roof breaks in slabs, bed by bed, or in
shells where the rock peels. Seen in the engine: the alcove, with its heap. In a rock of sheets none
was tried. The reader of causes asks within this bound, so a hollow it sized is not refused
([causes](causes-and-forms.md)).

## A fall, a shelter: from the cause to the masses

`scripts/cutter/event_masses.py <rock> <place.json> <family.json>` takes a fall or a hollow as
`causes.py` tells it and writes the family `hew.py` cuts, with `stands`: the spot, the turn, the
lip, the hollow and the pool for who lays, wets and plants. Nobody writes those masses by hand: two
falls given to it came out as two different rocks of one kind. What the place gives: `lip`,
`wide_m`, `pool`, `blocks`, and two words of its own: **`bank_m`**, the level of the ground beside
the lip, and for a hollow **`head_m`**, the level of the wall's head, **`wide_m`**, how wide it
opens, and for an alcove or a brow **`floor_m`**, the level one walks on. What is missing is asked
by its name; the depth, and the floor of a notch, are read in the list. The beds are the rock's
file.

| Part    | The rule                                                                                                                                                                                                                                                                                                                                                                                   |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Lip     | Over the water the first beds are gone, down to the sole of a soft one. The river leaves on the bed under it: one body, 0.9 m wider than the clear water on each side                                                                                                                                                                                                                      |
| Brow    | The thickest bed of the upper two fifths. What is under it has gone back by 0.9 of what it bears: the whole veil hangs free, dark behind it                                                                                                                                                                                                                                                |
| Hollow  | The lowest soft bed with 2.3 to 5.5 m of room under a bed of 3 m or more. A slot from side to side, and over its middle the roof has fallen up to its next joint. No such bed: no walk, and it says so                                                                                                                                                                                     |
| Sides   | Two unequal steps of rock a side, each turned a little to the water, never nearer than `clear_m`                                                                                                                                                                                                                                                                                           |
| Banks   | The bed the river runs between is broken along the water, slab by slab (`stones`), 1.6 to 4.4 m each, some lower. As one slab a side it ended on a ruled edge 15 m long                                                                                                                                                                                                                    |
| Basin   | A level floor behind the water, a worn shelf on each side, a lower one in the water, the place's own blocks at the sill. Never a ring                                                                                                                                                                                                                                                      |
| Shelter | 2 to 4 times as wide as high. The weak bed at its floor is eaten all along; each bed over it falls as far as the bed above bears. So the roof is a stair of soles that climbs to the middle, the ends are the roof come down, the back is thin beds eaten to unequal depths. A second part is its floor: the head of the bed under it, and the slabs of the roof under the steps they left |

What went wrong first:

- **A hollow cut to the sole of one thick bed is a doorway**: a level head, two jambs, a flat back.
  Scars round it did not cure it: 6 m wide and 8.7 high, it was still a door. The width comes first,
  then the height, a third of it; the slabs part at the joints of the masses (`joints_m`) as well as
  at the beds.
- **A block the solver cannot read refuses every cutter, in silence**: half a shelter stayed whole
  rock. Scars had left two corners 5 mm apart. They are made one now before a hollow is cut
  (`readable`); `left out` in the draft's log is the sign.
- **The rock must go on 5 m behind the deepest of its hollow.** With 3 m the ground came up in the
  back of the hollow, seen from inside, and a pit opened behind the lip.
- **The beds a river runs over and between are `"square"`** (a word of `roof`): heads level, sides
  straight back. Drawn as the others, the heads climbed 2 m over the depth of the piece. And the
  masses gone back begin under the brow (`cols`, how much of the head is gone). With their heads at
  the wall's they stood 2 m high in the river: seen from below all was well. Ask the top of the rock
  along the river, meter by meter.
- **A floor one walks on has its head at or under height 0**, where nothing breaks. At 0.1 m it came
  out as rubble.
- **The skins of blocks beside a hollow must be kept whole.** The engine drops what stands inside a
  neighbor and shuts the rim with a fan. The masses beside a slot were empty behind their faces, and
  the slot opened into them: black holes, 15 m2 seen from one spot. A piece with `hollows` now keeps
  the rock round them, and the test `torn` looks from three spots inside, 6,000 ways: rock, the
  mouth or the floor, else it is refused.
- `torn` knows the piece alone. **Look from inside in its place all the same**, turned to the back,
  with the sky turned up: the ground can come up at the ends of the slot, where no look from before
  the wall reaches.
- `cut_m` is measured under the face over the roof: in a wall already gone back a slot asked at 4.8
  m gave 3.7. Ask near what the bed bears.

Limits: level beds alone, one story of 40 m at most ([open](open.md)).

## Loose stones and outcrops

`loose_stones` makes eight stones of **any** rock from its file alone, 0.22 to 3 m: `block_m` its
length, `old` how round, `fresh` how lately it broke. Each stands on its own and may be sown any way
up. `weights` gives lighter ones beside, of 3,000 and 300 triangles.

A stone is a solid under a few planes with its corners gone: `size`, `turn`, `tilt`, `sides`,
`breaks`, `old` (0 to 1, how round rain made it), or `split` in two halves. An outcrop is `bed` with
`x`, `y` and `blocks`: two or three level beds cut by their joints. **A tor of a rock in beds, or a
butte's cap, is stones by `size`, never by `bed`**: 7 `sides`, one break at most. Made of `bed`
stones, a first cap and a first tor of red beds came out as a pile of boulders. Stones by `size` are
less bad, not a cure: the tor kept still reads as drums, one on another. **Beds stacked by hand go
into one another.** A tor passed every test of the cutter with a slab in the air, and the photograph
alone showed it. The one kept has each stone 0.35 to 0.4 m into the one under it, by its own `at`
and `size`. Look at a stack from the side, at a man's height.

They are broken by the rock's own `fallen.breaks`, all round. Made on one project: stones of 1.2 m
and more at 19,000 to 52,000 triangles, outcrops of 5.5 and 8.2 m at 50,000 and 60,000.

## Worn stones

The family `worn_stones` is one shape for any rock (`"one_for_all"`: no rock in the name, no color):
`cobble_flat`, a disc of 0.3 m, and `cobble_heap`, seven cobbles of 0.16 to 0.47 m at rest. A stone
is `"worn"`: a block whose edges went first while its axes stayed, as rivers round them.

- `wide`, `thick`: shares of the length. A disc is over 2/3 wide and under 2/3 thick; surf makes
  flatter stones than a river.
- `round`, `crown`: how far the edges went, how much fuller one face is. `rim`: beds, on the rim
  alone; over the faces they read as a contour map.
- **No breaks on a worn stone**: chips came out as zigzag slivers.
- `heaped`: each stone is let fall alone, in `tries` whole falls, and the fall is kept only where
  each stone touches two others or the ground. A cut stops when none holds. The foot goes `sink_m`
  under the ground.

`column` (basalt, `column_piece`) is a length of a prism: `sides`, `even`, `cup` for the hollow
joint at one end, `torn_deg` for the break at the other. Bands across it deeper than 2 mm read as
corrugated iron. **A test in square meters forgets small stones**: the least skin worth keeping is a
share of the stone's own, or a cobble comes out empty.

## A form in its wall: one structure

**The standing wall rules.** A form that is cut for its place takes, from the wall on each side of
it:

- its beds at the height they stand there, running in one even slope from one side to the other; a
  bed only one side has dies out on the way;
- its joints, the size of its faces, its share of open joints, its depth of relief.

Print these side by side before you look at a picture. On one arch the faces were 3.5 m wide for the
wall's 6, and open joints 0.83 for 0.25 per 100 m2: it read as another rock.

- The seam falls in a cleft or a corner in shadow, and steps from joint to joint. It never falls at
  the form's shoulder.
- The body goes some tens of meters into each wall; the stories there make room
  ([laying](laying.md)).
- Never build it from equal blocks with every joint drawn: that is a built wall.
- The roof of what is open is the sole of a bed: flat, meters wide, up to the next bed where a slab
  let go. Small boxes under a roof are masonry.
- It has its own heap under it, less what the water took, on one side, with the way through left
  free.

## An arch

1. **The cause and the line** come from the map; the two anchors, heads, depths, beds and joints are
   read in the ground. Only the opening's size is a wish.
2. **The outline**:
   `scripts/cutter/arch_plan.py --rock <rock> --span 24 --rise 18 --over 9 --deep 14` draws what
   that rock leaves, or says why it would fall and what would stand instead. It has a kind for each
   rock ([sheets](rock-sheets.md)).
3. **The body**: `scripts/cutter/arch_body.py` reads the anchors, refuses, sets the beds of the two
   walls end to end, and takes the opening out along its joint.
4. **The parts**: `scripts/cutter/arch_cut.py <rock> <family>` turns the body into closed blocks and
   says the parts, in seconds. A block goes whole to one part, so parts end on joints and beds.
5. **The cut**: `scripts/cutter/hew.py <rock> <family>.<part>`, one part at a time, as a story.

Steps 3 to 5 read your ground, the stories laid beside the arch and the way its rock lies there. No
example of those is shipped: `scripts/masses/arch_example.json` names each file and what it holds.
`scripts/cutter/body_views.py` shows the whole in gray.

What the eye learned from true ones: the underside is not one plane through the wall; blocks hang
and are missing at unequal heights; a leg is narrow above the water's reach and wide and pitted
below it; one long oblique joint crosses a shoulder.

**The whole arch was seen in a game**: one rock, with its two walls, near and far, in sun and in
shade. It was 11 parts and 8 million triangles. What a frame of it costs was not measured.
