# Laying

Pieces are laid from data, by a rule that reads each wall whole. Nobody sets one by hand.
`scripts/wall_line.py <wall.json> <folder>` plans a wall from its line (a foot and a head at each
point, the way it looks, a family of pieces), or both banks of a river from one stack of beds.
`scripts/unreal/lay_wall.py` stands the plan. The figures come from a larger planner of one project,
with the same rules; those of the gorge, from a trial plot. The slopes between walls, their stones
and the ways back up: [slopes](slopes.md). What a plant or the water reads of the rock laid, and the
hollows that trap a walker: [seats](seats.md).

**The pieces are at their true size, in meters.** Some kits keep every GLB about a meter wide and
its size in a word beside it. Given such files the planner drew 2,466 stories for one wall of 101 by
31 m, each compared with all the others, 400 times: nothing in 17 minutes, 7 GB. At their size, the
14 walls of that place (876 m, 39 stories) took 17 s, 0.02 s a meter: 1 s of stories, 7 of blocks, 8
of stones and traps. It now counts before it draws, refuses past 300 stories a wall and says why,
prints a line a wall, and keeps each wall that is done until the plan is written.

## From a ground to its walls

`scripts/wall_ground.py read <height.npy|png> <table.json> <wall.json>` finds the steep faces of a
height map, splits them in beds by a table of heights, and writes the lines `wall_line.py` lays. The
table says the meters a cell, the dip, and the head and foot of each hard bed. Why a form would
stand there: `scripts/causes.py`, on the same files ([causes](causes-and-forms.md)). **A map tells
its beds in its own words**: the levels of the weak ones, a dip as a rise, joints from the east.
`scripts/wall_ground.py beds <map.json> <table.json> <rim> <foot>` puts them in the table: five
levels became six hard beds and five weak ones, at the map's height to 2 mm at 450 m from its
origin. The table's heights say where a wall starts and stops, no more; the ladder in its face is
the rock's file, hung from each head. On a made ground of 2 m cells, the foot was found within 0.7
to 0.9 m on average and 1.5 m at worst. A coarser map was not tried.

- **A thick bed is read at every level, not at its middle** (O). A bed 150 m thick followed along
  one contour gave 15 walls; the same ground read every few meters of height gave 197, of 7 km. What
  the reader did not follow is steep ground nobody clads: a smooth hill between two good walls. The
  reader says how much steep ground belongs to no wall (`levels_m` in the table; 0 keeps the one
  contour).

## Every slope is one of three things

Before a piece is planned, the ground itself is asked. **A slope is a wall, or ground at rest, or it
yields. There is no fourth thing.** A planner cannot save a relief that is neither: on one plot of
504 m, 26,000 m2 lay between 38 and 55 degrees, 190 walls were read in it, and after six rounds of
cladding whole smooth domes still stood behind the low walls (O).

| The slope                                                         | What it is                | What it gets                                                                                                 |
| ----------------------------------------------------------------- | ------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Over 50 degrees, 10 m high, 20 m long, with 6 m of room before it | A wall                    | Pieces, from head to foot                                                                                    |
| Under 36 degrees                                                  | Ground: snow, scree, turf | No piece                                                                                                     |
| Between; or lower, shorter, or too near a way                     | A mistake of the relief   | **The ground yields**: eased to its heap, half cut and half filled; or cut upright where a wall has its room |
| A rounded dome of granite (sheets that peel, a back the ice left) | True, and rare            | It wears sheets laid as pieces, steps of 0.3 to 1.5 m; never the relief alone                                |

How the ground is made to yield, in this order (K for the slope of rest, C for the other numbers, O
for what they gave):

1. **The wall is drawn again.** Its line smoothed over 4 m, for the pieces bring their own relief
   and a boss of the ground comes out between two of them; set back by 8% of its rise, for their
   thickness stands before it; its face upright, its head and its foot level.
2. **What is no wall goes to its heap**: the mean of the lowest and of the highest ground that the
   slope of rest allows. The walls that stay are shut to it, corners included: through a gap of two
   cells the ground of the head runs down to the foot, and the whole wall melts.
3. **Always from the ground as it was drawn.** Eased again from what was eased, a wall is eaten from
   its ends, some 10 m a turn.
4. **The wall's own cells are stretched between the new foot and the new head.** Kept at their old
   heights they leave a ditch at the foot and a blade at the head.
5. **A heap is no cone**: swells of 0.45 m over 24 m and 0.18 over 8, then the slope is held to 36
   degrees again.
6. **A way asks for room only from what stands over it.** A brow it runs along has all the air
   before it, and keeps its wall.
7. Where a hollow would keep a walker, the wall gives way to a chute.

Measured on the ground of that plot (O): 5,600 m2 left between 38 and 55 degrees, nearly all of it
the rims of walls and the banks of ways; 90 walls of 4.8 km for 190 of 7.0; every way and door still
reached, no trap. Of the twelve walls that had been refused, five became heaps, one was halved, six
were cut again with their room.

## A wall that bends

- **A piece follows the line where it stands**: it looks the way the line looks over its own width,
  never the wall's mean way.
- **Outward**, past 50 degrees, a corner piece turns the edge. With no corner in the family, the
  stories of both sides cross their ends.
- **Inward**, the two sides run on into each other and leave a joint that gapes. No miter: rock does
  not meet at a drawn angle.
- **One stack for both banks.** The beds are cut once, with their dip, and the river goes through
  them. The same bed is then at the same height on both sides, less the dip.

## A rock that keeps its way in the world

Sheets and tilted beds run one way through a whole country. A piece of such a rock is cut for the
bearing its wall looks to, and stands on no other. In the family, its name becomes
`{"name", "looks_deg", "turns_deg", "sheets_deg"}`:

| Word         | What                                                                                                    |
| ------------ | ------------------------------------------------------------------------------------------------------- |
| `looks_deg`  | The bearing it was cut for: 0 north, 90 east, 180 south                                                 |
| `turns_deg`  | How far it may be turned: one number, or [toward the way the sheets fall, away from it]. 12 when unsaid |
| `sheets_deg` | The bearing the sheets fall toward; needed for two numbers                                              |

- The planner takes, at each place, only the pieces whose bearing answers the wall **over the
  piece's own width**. None is mirrored. Heaps and blocks obey too.
- What no piece answers stays bare and is said: "no piece looks to 118: cut one". Read `unanswered`
  in the plan, cut that bearing, plan again.
- A piece without the word stands anywhere. Words said on the family hold for all its pieces.
- What a piece bears comes from its planes: how far it turns before the lean of the sheets' edges is
  8 degrees off. Worked out, never judged by eye. A slate whose sheets fall to 120 bore 21 degrees
  at 0, 45, 180 and 225; at 90 and 270, 7 toward the sheets and 12 away; at 135 and 315, 4.

Tried on a headland of 308 m that turns from 225 to 45, with seven pieces for five bearings: each
stretch took the piece cut for it, 11 m stayed bare ("cut one for 115"), and five neighbors wore one
mesh. **One piece a bearing is not a family**: cut two or three for each way a long wall looks, and
a block to fill between ragged heads.

## A high wall

A bed of 60 m or more takes two or three stories. Cut as one bed, they are named together and laid
as one rock (`parts`, in [mass](mass.md)). Cut each on its own, their joins must not draw a line:

- the lower heads are staggered by 4 m, no two level side by side;
- **what stands on a story stands back from its head**, by 0.5 to 6 m, uneven (`set_back_m`). It
  holds between two walls too, where the ledge between them died;
- here and there a brow's story has lost its face and stands 2 to 5 m further back (`bite_share`,
  `bite_m`). It breaks the ruled edge;
- a story whose foot hangs steps back until it stands, or gets another under it.

Read `bears` in the plan. On the trial, 24 of 36 stories stood over half a meter in front of the one
that bore them, 14 m at worst. Now none does: they stand 0.8 to 6.8 m back. A tooth that leans out
alone is a scar's roof, and is right, or a foot in the air: a story turned at a bend over another,
which goes back. Each story of the plan carries `ladder_from_m`, how far under the head of its bed
its own head stands. The cutter's word of the same name asks it, in a rock of one thick bed
([mass](mass.md)); level beds do not run on yet.

## What a wall is

Three words, each its own height (one project's numbers, for stories of 26 to 37 m):

| Word            | From                                        | What it gets                                                         |
| --------------- | ------------------------------------------- | -------------------------------------------------------------------- |
| **Face**        | 8 m (`least_m`), 55 degrees                 | A line, read and planned. Blocks, when it is lower than a great wall |
| **Struck face** | 15 m, water at its foot                     | A notch may be asked of it: a lower bank falls before it is hollowed |
| **Great wall**  | 22 m in one go, 60 to 68 degrees or steeper | A story for each 33 m, one more past 8 m of rest; alcove, cave, scar |

Under 8 m it is ground, with outcrops.

## How a piece stands

- **By its head.** Beds are told in meters under the head, so a piece in level beds hangs from the
  brow and by nothing else: scale 1, no step up or down from its neighbor, hardly a lean (1.5
  degrees at most). Then beds run on along the wall.
- **The foot is buried**, 0.5 m at least, and never sunk to hide a fault. High on a wall a piece is
  drawn thinner until its foot rests on something.
- **Its face stands proud of the ground.** What a piece covers is the ground behind its face. When
  ground up to half a meter before the face was counted as covered, a tenth of the walls stayed bare
  to the eye.
- **No ground stands up before a face.** Calm faces have nothing at their foot to hide it: the
  height map's own wall came out before them as brown spikes of 15 m. On a ground it makes, the
  planner lets it rise no steeper than 44 degrees near a wall (`no_bank`); a map that is read is not
  touched and needs the same, done by who draws it. Three bounds keep it from doing harm: it is
  measured from the rock's face, which stands up to 9 m before the line; a cell is told by its
  neighbors within 6 m, never by the gorge past the brink of its bench; the ground stays a meter
  over the rock's underside. Without them it dug a trench of 20 m and 32 stories hung over it: read
  `hanging` in the counts of each wall before anything is laid.
- **No pit behind a brow.** Where the rock is less deep than its neighbors, the ground lowered
  behind it was open to the sky: what rock and ground close all round is filled (`no_pit`, on a made
  ground; on a map that is read, `traps` names it). Where the ground passes under the back of the
  rock it goes down in one cell, and that cell must be under the rock from every spot one can stand
  on, the plateau first: the land is laid back to the head, then stones. Rule, causes and check:
  section 2 of scenario-unreal-cartography, page `ground-engine`. The walls planned again, that
  check is played again.
- **Joints do not stand over joints** from a story to the next: a side within 2 m of a side below
  costs a piece its place.
- **A piece in sheets is turned by no more than it bears.** A wall that looks elsewhere takes
  another cut of the rock (above).
- **A piece of another dip** may be turned in the plane of its own face by the few degrees that
  bring its beds to the country's.
- **No rock on a way**, nor a meter beside it, nor in the water of a fall: `ways` and `falls` of the
  wall's file ([slopes](slopes.md)).
- **A planner that reads a whole ground reads its water**: streams and pools with 1.5 m beside them
  take no piece, no block and no heap, and a face under water is no wall. That face wears the rock
  cut for the fall, or the planner says "a fall with no rock of its own", with its place.
- **No piece stops in mid-air.** Its own foot may rest while the wall under it stays bare, because
  what should stand there was refused: from below it is a torn curtain. Ask what is under each high
  piece once all stand; more than 3 m of bare wall over half its width, and it goes, and is said.
  **What is taken away is replaced**: the wall is filled again from the ground up, by blocks that
  pass the same test. Three taken away left a hole of 19 m2; five in their place closed it, and bare
  wall went from 85 to 55 m2.
- **A piece's end is no face.** It is cut straight from head to foot, for the next piece to stand
  against. Where the neighbor stands 8 m farther in, one sees a sawn block 25 m high. Measure what
  is seen of each end on the true stones; from 40 m2 up, stand the family's corner over it, its edge
  on the piece's own, one arm along the bare side. On one plot the largest went from 104 m2 to 36.
  Blocks stood against the side did worse: each is a sawn block itself, and twelve hung.
- **The ground stays up behind what is seen of a rock cut for its place**, 1.5 m behind its face,
  and goes down under its hollows alone. Lowered under the whole rock it leaves a shaft at each end
  and walls nobody sees, which a planner dresses.
- **On a map that is read, no foot shows** (O, 15 walls of 649 m, 9 to 29 m high). The heads hang
  right and the feet do not: slabs of 28 m on walls of 39 stood 14 m over the slope, and no count of
  bare wall said so, for blocks filled the hole behind. Once all stories stand, each is asked again
  where it is, its face and its head kept, until the lowest rock of its foot is `foot_in_m` (0.4)
  under the ground, or on another story:
  1. another mesh of the family, or the same mirrored; then up to `foot_scale` larger; then up to
     `foot_down_m` lower. A rock with no level bed bears both (1.15 and 2 m there); in level beds
     leave 1 and 0, or the ladder steps;
  2. what still hangs gets blocks wedged under it, each written with its reason (`wedge`);
  3. over `slack_m`, a story is set under it, by its **head**, never by its face. Only a head near
     the foot bears: a neighbor as high as the story was taken for its bearer, and a short mesh was
     chosen that hung by 20 m beside it. The feet are asked a last time, from the lowest story up,
     once the faces are chosen (O). Read `feet_out` in the counts: none may be left. `foot_cost` is
     what a meter in the air weighs against a twin (0.4 unsaid; 3 where tall pieces are few).
- **A low piece is asked by its lip, never by its deepest point.** The lowest point of each meter
  may be in the ground two meters behind a face that hangs. Read the lower edge of the piece's
  front, on its own mesh, every 25 cm. It hangs where it is over ground a person stands on with a
  void half a meter deep behind it: counted without that void, every lip a neighbor closes was a
  fault. Then let the piece down, 1.2 m at most and baring no more than 1 m2, or set a foot stone of
  the wall's own blocks behind the lip. _Gave_, on three squares: 89, 81 and 111 pieces with a lip
  in the air, then 12, 7 and 7 (O; the foot stones are not seen yet).
- **Asked again once the wall is clad** (O). Cladding lays stories too, and seven of them hung on a
  plan whose feet had all been mended. `on_its_foot`: a story that hangs or shows its foot after the
  cladding goes, blocks clothe what it leaves, and all is asked again until none hangs: five went at
  the first turn, none at the second.
- **What bears comes out under what it bears**, 4 m at most (`front_most_m`), and never into a way:
  the upper one cannot go back, the hill is there. The worst step out went from 9.7 m to 0.5. Past 4
  m the wall leaves a chimney behind it; what stones cannot choke there is shut by the family's
  blocks, their heads at its rim.
- **An end is hidden, or it is cut in tiers.** `ends_m2` is what is seen of each story's two ends,
  past the ground and its neighbors. Over `end_most_m2` (40) the neighbor comes up to it. A piece
  whose end holds a straight line past 8 m is named in the family's `covered`: it stands between two
  others or not at all. For the next cut, give the mass `ends.apart_m` under 8.
- **A pivot moves at import: a plan that is right, handed over wrong, is a bare hill.**
  `wall_line.py` says where the middle of a piece's FOOT stands. One kit set the pivot of every
  piece with a face in the middle of its box, on all three axes. The plan's heights were given to it
  as they were: 188 pieces sank by half their height, 9 m for a brow and 21 for the tallest story,
  and a smooth cone stood over them with a few blocks out of it (E). The same plan with the pieces
  sunk so, drawn offline from the same eye, is that picture (O). Nothing told it: the ground was
  right to 0.1 m and the axes too, and the plan's own count said 0.05 % bare.
  - Write the marks the engine reads with one tool, which reads in the kit where each pivot is:
    height + half of the box x scale, turned with the piece's roll.
  - Check THAT file, never the plan, before a laying; then one piece in the engine: the top of its
    bounds against the plan's, to 0.1 m.

## An event is laid once

A form that is remembered (great arches, an alcove, a free pillar, a prow with its broken prism) is
no story of the family. Say it apart, and say where:

```json
"family": {"folder": "cut", "storey": [...], "event": [{"name": "alcove", "parts": ["sandstone_alcove_high", "sandstone_alcove_low"],
           "down_m": 30, "foot": ["sandstone_alcove_heap"]}]},
"forms": [{"name": "alcove", "at": [-36.8, 64.8]}]
```

- The place comes from the ground: `scripts/causes.py read` gives each form it finds, with its
  reason. A place with no cause gets no event.
- The planner stands it on the nearest wall that has it, within 25 m, then fills the running wall
  round it. Its face is never lost, and nothing else falls at its foot.
- `foot` is what fell from it, in its own frame: it moves with it.
- The same event twice within `once_m` (400 m) stops the plan. Cut another, or do without. So two
  notches on neighboring noses, which causes allow 110 m apart, are two cuts.

## No twins

Once a wall stands, choose again which piece goes at each place, for the whole wall at once:

- never the piece of a neighbor, beside, over or under;
- then the nearest pair as far apart as can be, height counted; past 120 m a repeat costs nothing;
- a mirrored twin counts for 0.6 of a twin. A rock with one cleavage takes no mirror.

Measured with eight stories, a corner and three blocks, on two squares of coast: 684 and 756 pieces,
no twin as a neighbor, the nearest at 67 and 81 m, mirrored at 50 and 65 m. A brow is known again by
its form at any distance: do not sow it. `wall_line.py` chooses again too, once all walls stand: two
walls that met at a corner wore one mesh at 11 m. A twin nearer than `twin_least_m` (40) costs 7,
two meters of a foot in the air, and a mirrored one as much: at hand the eye knows a face in a
mirror. With four stories and a brow for 45 places, two mirrored pairs stood at 7 and 21 m; with
seven and a brow for 42 places, none of one hand is nearer than 53 m, and the two nearest mirrored
are at 38 and 40 m (O). Eight stories are asked of a family ([mass](mass.md)).

**What was laid by the cladding has twins at hand too**: it is dealt one by one. `unalike` gives
such a piece another size (`other_size`: 1.15, 0.86 or 1.3) and turns it by up to 9 degrees; a count
of twins then leaves out two pieces whose sizes differ by an eighth (C).

## Bare ground

Count it as an eye sees it, never as the plan claims it: from 25, 60 and 200 m before the wall and
35 degrees to each side, from a person's height, against the meshes themselves.
`scripts/wall_line.py` counts it so for each plan. Fill with the family's blocks at a scale of 0.3
to 1.6, then ask the eyes again. There, bare rock face went from 1.32 to 0.45% on one square and
from 1.36 to 0.60% on another, with holes over 1 m2 from 98 to 21 and from 104 to 19. **A piece made
for a low bank never fills a great wall.** High up it reads as courses of bricks, and one course
stood out over nothing (E). Fill with the wall's own blocks; the bank's pieces are out of its list
(that mend is not seen yet). Read the pieces' outlines again after each new cut: outlines older than
the meshes were one cause of the holes.

**Ask the true ground, not the drawn line.** The count above asks each wall's own line: it said
0.05% on a plan whose hills stood bare. What stands out before the line, goes on over its head, or
lies between two walls of one tor is in no line. [wall_seen.py](../scripts/wall_seen.py) sends rays
from eyes on the ways, 40 and 150 m off, on to the height map, lays the rock's points before it, and
calls bare every steep cell (over 55 degrees, where neither soil nor snow lies) that is still seen.
Over 2% of a wall, or of the faces no wall reads, is refused (O: that plan, 20%; the same as it was
laid with a wrong pivot, 42%). Run it on the marks handed to the engine, never on the plan alone: a
fault of pivot, scale or axis shows there and nowhere else.

**The finished plan is asked the check's own question** (O). What is left out, moved or smoothed
after the cladding opens a wall again by a few square meters, another one at each run. The planner
looks once more with the check's eyes and clads those walls over 1%, and those alone, by smaller
pieces each turn. Asked of all the walls at once, it stuck 2,800 small blocks on walls that had
passed. (The limit to those walls is written and not yet played.)

**An eye stands where a person can** (O). Set at 150 m straight before a wall, 25 eyes of 250 stood
on ground over 42 degrees, some on the face of another cliff: they judged the slope at their own
nose, and one wall was refused for 3 m2 that lay 99 m away from it. The eye now takes the nearest
distance where the ground can be stood on.

The planner then clads what those eyes see (`clothe_rounds`): a story where the bare place is as
large as one, else a block, its face before the most forward of the ground, its head over the
highest. It asks the bearing too: where no piece was cut for the way the hill falls, the place stays
bare and the planner says which bearing to cut. Six rounds took two thirds of it away, the last
three almost nothing (O, 190 walls: 3.1% of the whole still bare, 12 walls refused). More than half
of what stays is within 4 m of a way, on the bank the way is cut in. Letting the pieces stand as
near as the bank does changed 1% of it: that is not the cause, and the cause is not known. Seven
stories still hang, though those that hung were to be taken away before the cladding: ask it again
after.

**What it takes** (O): 3.3 GB and 90 s for 33,600 pieces and 473 eyes. The first writing placed
every skin in the world at once and took 63. It says what it will need before it starts and refuses
past `--gb`.

## Heaps

- **Read what men built before a heap is laid.** Give the wall's file `"built"`: the path of
  `built.json`, what stands with its doors and paving. The planner turns its axes and refuses a file
  that does not say them (maps and sites write east first). No heap, block or stone stands in a
  footprint grown by 1 m, on a paving, or in the 3 m before a door; under a bridge its feet alone
  are kept (chosen). A wall is not moved for a house: the plan says which stands in one
  (`built.walls_in`), and the rock or the house is asked again. Tried on one wall of 80 m with a hut
  at its foot: 3 heaps of 8 taken out, 120 stones in the hut before and none after. A house that
  came after the rock asks for its heap again, not for a hole in it.
- Lay a heap **with its back to the wall**. It has a slope; turned at random, it faces the cliff.
  **Ask the engine's import which way a mesh looks at yaw 0, by kind of piece**: a wall's piece may
  be turned a quarter there and a heap not. Laid by the wall's own yaw, a heap came out of its wall
  like a buttress, its straight end in the air (E); the planner's reading of the rock must turn it
  too.
- **A heap is seated on the lowest ground of its whole print, never on its middle's.** The print is
  its mesh, turned and scaled, every 0.25 m. It leans with the ground before the wall, 8 degrees at
  most, then goes down until every corner is 0.1 m under. If the ground still varies by more than a
  fifth of its height: another piece, a smaller one, or loose stones alone. Its back is pushed in to
  the true stones, 2.5 m at most.
- **Its front is broken**: loose stones along the rim, 2.4 to a meter, many of 0.2 m and few of 1.5,
  thinning out over 6 m downhill (C). The check asks every corner of the rim of the plan as written,
  not of the planner: one heap had 121 corners of 278 in the air, 0.66 m at worst, while "feet in
  the air" read the walls alone and said 0; then 0 of 278 (O).
- Large and common under scars, clefts and gullies; none where waves reach the foot.
- **A great heap is an event**: one mesh, known again. Two heaps each 30 m under a plain wall were
  seen at once. Under a running wall leave `heap` empty and let the stones do it, each turned its
  own way: `stone` in the family, `scree_m` up to 2.4 or 3 m.
- **A heap cut as one mesh lies on level ground alone.** It has a flat underside: under an alcove,
  on a slope of 39 degrees, it stood in the air, its front edge 7 m over the ground. Where its
  underside is more than a meter over the ground, the planner does not lay it: its blocks are sown
  on the slope, each on the ground it lies on (`falls`, `fallen`; `fall_per_m2`).
- Small ones may repeat, turned and mirrored. Scales used: 0.6 to 1.3 for the limestone, 0.45 to 0.9
  for the slate, one each 22 to 35 m at the closest.
- **It thins out, it does not stop.** Its last stones, lying in the turf, are the ground's, and
  every loose stone is seated by one rule: page `matter`, "How a loose stone is seated, whoever
  makes it", of scenario-unreal-vegetation.
- In the color of the rock it fell from. A canyon's bench carries the bed above.

## What nobody sees is not laid

- **Pieces.** Once all stand, `hidden` in `wall_seen.py` looks round from each square of 14 m of
  ground one can stand on (`hidden_every_m`; 0 lays all), and from every eye the check itself uses.
  A piece nobody meets is behind, inside, past the ridge or under the ground: it is not laid
  (`never_seen` in the plan). 158 blocks of 2,835 on one plot, no story (O).
- **Stones that fill a hollow.** Only the top course is seen and walked on. The fill lays one course
  on the final floor, a stone where none covers yet. Laid turn after turn, one over the other, they
  were most of the 32,000 stones of a plan; in one course, and with those under snow left out, the
  same plan has 11,600 (O).
- **Stones under snow.** A stone that does not stand 0.25 m out of the snow that lies there is not
  laid (C): the snow's depth is a file of the place, read before the stones are written.

## A form cut for its place

The order is always the same, and all of it is data:

1. **Taken**: once every part has passed, its place, its parts and the lowest and highest rock of
   each square meter are written as one record. A set with a part missing is refused.
2. **The ground gives way**: under the mass the height map goes down, after everything else that
   draws it. Edges with the next squares stay equal.
3. **The pieces make room**: no story, block or heap stands in the mass. Those at its seams are held
   to the letter, because the form was cut against them.
4. **The parts travel together**, at one origin, one turn, no scale.
5. **The readers know it**: its faces are no new wall to dress, and ground behind it is not bare.
6. **Proved**: ground left inside the rock, pieces with their middle in it, and hollows a walker
   enters and cannot leave are counted.

A tool of one project does this; it is not shipped. On a copy of one square, 6,533 m2 of ground went
down, by 82.7 m at most; edges with the neighbors stayed equal; 4 of 4 seam pieces were held; no
hollow was left without a way out. It was not laid for real.

PENDING: the past of a wall told across its pieces. Numbers of age, water and shelter written on
each instance cost no new laying and showed no seam; the look was not accepted. A scar is a shape,
and must be cut.

## Cost

- **Instances past 200 pieces.** `lay_wall.py` then stands one component a mesh, collision kept, at
  the same places; `--stand` forces either. On the gorge of 1,496 pieces the card's time was the
  same both ways, within 0.5 ms. What instances save is actors, to load and to keep.
- **Loose stones**: 295,544 instances of three meshes of 262,000 triangles each, 18 components. They
  took 0.2 to 0.8 ms of the card at 2560 x 1440 by view, 38 MB of level, and no new mesh.
- That gorge, 120 m high round a bend of 90 degrees: planned in 100 s, laid in 19 s, its ground
  imported in 35 s. With 20 pieces of eight calm walls, four of the bedded one, two events and some
  800,000 loose stones, a frame took 7.9 to 8.8 ms of one large card at 2560 x 1440, for 4.8 under
  the empty sky (`rock_plot.py cost`).
- A piece is loaded once, however often it stands. A family of about a dozen pieces at 30 to 36 MB
  each serves a whole coast.
- Cut for one place only the forms with a cause. One long arch with its two seams was estimated near
  8 million triangles.
- Planning two squares took 91 s once the fill asked the eyes; the slate's, with four rounds of
  filling, 1,023 s: it kept two.
- Lay again only what changed: key the plan on the ground, the rule, the pieces **and the scripts**.
  A key that forgot the scripts and the meshes left an old wall standing.
  - **Keep each great wall under its own sum of all it reads**: its ground, what the eyes find open,
    the rule, the shapes, the code that places, its larger neighbors' pieces. Sum contents, never
    dates. _Gave_, on one processor, over 202 walls: nothing moved, 1 s; one hill raised by 4 m, 110
    s, 7 walls made and 195 read back, where it took 1,471 to 1,668 s before. Every wall made is
    still 1,446 s: two walls that wait for each other set the floor.
  - **Prove the sum.** On a ground made false everywhere the sum does not look, the wall comes out
    the same. With the reach cut short on purpose the test must fail (it did, at 8 m).
  - A plan made again gives back to **every** tile what it had, choking stones too, and not to the
    asked one alone.
  - **Chances and keys are counted from one spot fixed in the world**, never from the corner of the
    squares read. Counted from that corner, one square planned alone was another wall than in its
    country's plan, and none could be read back; since, 28 walls of 39 were.
  - **Two plans of a wall are compared on the same draws and the same ground, or not at all**: one
    square had 1,415 or 1,627 m2 of bare rock by the draws alone.
- Lay once, with everything that waits for it.
