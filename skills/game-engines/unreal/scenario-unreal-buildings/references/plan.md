# The plan (the architect)

The architect decides what the building is for, how one moves through it, and how it will grow. The
plan is checked before anything is built: a plan that passes is a building one enters.

**Status:** a plan is drawn from the program, the plot and the seed for ten kinds: house, farm, town
hall, hunting cabin, workshop, inn, stall, shrine, town gate and ring wall. Bays, a main door of two
leaves, proof views by rule and the contact sheet are built. Four bodies are drawn (main range,
lower range, rear wing, lean-to), with party walls and stages, as first drafts. The two states of a
stage are built in gray only. Every building drawn is entered: a building that is only seen, with no
interior, furniture, lights or walk, has no word of the brief `[not yet built]`. A kind that needs a
word marked `[not yet built]` is refused by name.

## What the architect checks

- Every room is reached from the entrance, by doors a body and the camera pass.
- The stair fits its rise, lands on free floor, and keeps headroom under the deck above.
- Each use has its place on the way of whoever comes for it: a counter is seen from the door.
- The facade has a rhythm of bays, and the rhythm is broken somewhere on purpose.
- The building has room to grow, and its last stage fits its lot.

## The frame

- Meters. `x` runs along the front, to the right of whoever faces it from outside. `y` runs into the
  building. `z` is up, 0 at the ground floor.
- The origin is the front left outer corner.
- A direction is in degrees from `+x` toward `+y`: 90 looks to the back, 270 to the front.

## Fields

A plan is its `id`, the `sides` of its plot and a list of `bodies`. Every other field of the table
is a body's. The sample's plan is the `plan` of [`resolved.json`](../assets/sample/resolved.json):
two bodies on a plot of 14 m by 12 m, the main range of 8.8 m by 5.8 m and a wing of 4.5 m by 5.0 m
behind it.

| Field         | Says                                                                                                                                                                                                           |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `footprint_m` | width and depth, walls included                                                                                                                                                                                |
| `sides`       | each side of the plot as the brief types it: `street`, `open` or `shared`                                                                                                                                      |
| `step_m`      | how high the ground floor stands above the ground outside                                                                                                                                                      |
| `eaves_m`     | the height of the eaves walls                                                                                                                                                                                  |
| `walls`       | how thick the outer walls and the partitions are (`outer_m`, `inner_m`), the partitions (`inner`); `open`: the sides that stand on posts. An outer wall is named by its side: `front`, `back`, `left`, `right` |
| `decks`       | floors: height, box, joist direction, holes (a stairwell) and their guarded sides                                                                                                                              |
| `rooms`       | id, use, deck, box, height, or `open_to_roof`; `reached: false` for a loft seen only                                                                                                                           |
| `openings`    | doors and windows: wall, middle along the wall (`at_m`), width, height, the height of its foot above the ground floor (`z_m`); a door's leaf                                                                   |
| `bays`        | the bays of the front: where each starts and ends, what it holds on each story                                                                                                                                 |
| `stairs`      | from deck, to deck, foot, direction, width, risers, going, rail                                                                                                                                                |
| `hearths`     | wall, place, breast, mouth, deck, hearth stone, fire, the firedogs in its mouth (`logs`), chimney stack                                                                                                        |
| `frame`       | main beams with their posts, trusses and where they stand, purlins per slope                                                                                                                                   |
| `bodies`      | a plan is a list of bodies; each holds every field of this table, and where it stands                                                                                                                          |
| `roof`        | the form (`kind`), the way the ridge runs (`ridge`), and what each end is (`ends`): gable, hip or half hip                                                                                                     |
| `fixtures`    | what the plan itself fixes: a counter, a board, with where one stands to serve and use; a named empty place (`place`, `size_m`)                                                                                |
| `vaults`      | a ceiling of stone: kind, the way it runs, its box, its bays, where it springs                                                                                                                                 |
| `buttresses`  | where each stands along a wall, its width, depth and height, the push it answers                                                                                                                               |
| `rampart`     | a body with no room: a run of town wall, its walk, parapet, merlons and batter                                                                                                                                 |
| `faces`       | the wall that looks on the street when it is not the front: a nave faces by its end                                                                                                                            |
| `sign_posts`  | a post set in the ground beside the body, its arm, the place that hangs under it                                                                                                                               |
| `lights`      | hung lights by room and place, wall lanterns by wall and place                                                                                                                                                 |
| `furnish`     | for each room, the kind it is furnished as, and a seed                                                                                                                                                         |

- An opening may stand under an arch (`arch`: its shape). Its height is then its whole height, to
  the crown. A partition may say its own thickness. See [`masonry.md`](masonry.md).
- `at_m` of an opening is its middle, not its edge: the path outside and the player start align on
  it.
- One door is marked as the entrance. A door's leaf says one leaf with its hinge side, or two leaves
  that meet at the middle. A door left open by rule says its angle.
- Joists, wall plates, purlins, ridge, rafters and battens are derived from the frame by the look's
  sections and spacings. The plan never lists them.
- A plan never names a matter, a timber section or a piece of furniture. Pitch and edges are
  resolved from the covering's entry, never written in a plan: see [`roofing.md`](roofing.md).
- A drawn plan carries two things the resolver took elsewhere. The thickness of its walls comes from
  the wall's construction. The firedogs of a hearth (`logs`) are a small work of the library, named
  by its id: the one name of a piece a plan holds.

The fields as the sample writes them, a box being two opposite corners:

- a deck: `id`, `z_m`, `box_m`, `on_ground` for the ground floor, `joists` (the way they run),
  `holes` (each with its `box_m` and the edges that take a `rail`);
- a room: `id`, `use` (the kind it is furnished as), `deck`, `box_m`, `height_m` or `open_to_roof`,
  `kind` (the room of the program it is), `main` for the program's main room, `stair` for the room
  above that the flight comes up in;
- an opening: `id`, `kind` (`door` or `window`), `wall`, `at_m`, `width_m`, `height_m`, `z_m`; on a
  door `leaf` (`hinge`, `open_deg`) and `entrance`;
- a stair: `id`, `from_deck`, `to_deck`, `foot_m`, `toward` (`+x`, `-x`, `+y` or `-y`), `width_m`,
  `risers`, `going_m`, `rail`;
- a hearth: `id`, `wall`, `at_m`, `breast_m` (width, depth), `mouth_m` (width, height), `deck`,
  `hearth_stone_m`, `fire`, `logs`, `chimney` (`size_m`, `above_ridge_m`, `smoke`);
- the frame: `beams` (`id`, `deck`, `along`, `at_m`, `from_m`, `to_m`, `posts_at_m`), `trusses`
  (`kind`, `at_m`), `purlins_per_slope`; a roof with no truss says `rafters` instead (`kind`,
  `collar_at`), as the sample's wing does;
- a light: `id`, `kind`, `wall`, `at_m`, `z_m`, then `room` or `outside`;
- a bay: `from_m`, `to_m`, and what it holds on each story (`ground`, `upper`);
- `furnish`: for each room id, `as` and `seed`.

## Checks without the engine

The plan check names each fault and what is missing (a beam, a post, a landing):

- a room no door reaches;
- a stair whose risers and goings miss its rise, or outside the comfortable range (rise 0.15 to 0.20
  m, going 0.24 to 0.32 m);
- a door under the least width and height for the body and the camera arm;
- a room lower than the headroom, or narrower than the camera needs behind the character;
- a floor span no beam holds, a beam that rests on nothing;
- an opening that leaves no pier beside it or no wall above it;
- a hearth whose mouth leaves no jamb;
- a window cut by a floor, a bay of the front left blind, an opening astride two bays;
- a stair that takes more than its share of the room it stands in;
- a door wider than a hinged leaf is made (1.22 m) hung as one leaf, or a narrower one hung as two.

The numbers (body, door, headroom, stair, spans) live in one rules file, held equal to the game's
character by a test. The sample's is [`rules.json`](../assets/sample/rules.json): `player`
(`radius_m`, `height_m`, `step_m`), `door` (least width and height, the width from which a door has
two leaves, the free floor kept inside an entrance), `headroom_m`, `room`, `stair`, `span`, `wall`,
`deck`, `hearth` and `roof`. `player.height_m` is the whole body: twice the capsule's half height.
The file has no key for the camera arm: the draft's test holds `door.way_in_m` to be no shorter than
the arm. On the character they are the capsule's `capsule_radius` and `capsule_half_height`, the
movement component's `max_step_height` and the spring arm's `target_arm_length`
([`sources.md`](sources.md)). The draft's test reads them in the game's own code, on the character
class's default object. From Editor Python that object is `unreal.get_default_object` of the class,
and its `capsule_component` and `character_movement` hold the first three. The spring arm is a
component the class adds: read it on that component `[not yet built]`.

The draft's body is 0.34 m in radius and 1.8 m tall and steps up 0.4 m, behind a camera arm of 3.2
m. A project's own character replaces these figures: they are a start, never a guess to keep. The
step of the rules is never more than the character's own.

## The entrance reads as the entrance

A rule of the style, checked on every front. The figures are the style's, in its catalog entry.

- No window of the entrance's story is taller than the door, or headed above it.
- No window of the front is larger than the door. Where the door's head stops a window, the window
  keeps its proportion and gets narrower.
- The entrance stands off the corners of its front: at least 0.75 m of wall between a jamb and the
  inside of the corner.
- A main door (town hall, shrine) is a sign of its kind: two leaves, at least 1.25 m wide, twice as
  high as wide, and never wider than the wall's head bridges.

A plan given by hand that breaks the rule is not redrawn. Its brief lists the rule as left standing,
with the reason, and every report repeats it.

## The plan drawn

The resolver draws the plan when the brief gives none. Every number is a catalog figure, a number of
the rules file, or a draw of the seed between two figures. Each step narrows the next.

1. **Layout.** One of the kind's layouts that are built: the room that is entered and an end beyond
   it. Each layout carries its source and an id of its kind: a cabin's `one_room`, a house's
   `one_unit` (the hall alone) and `two_unit` (hall and inner room), a farm's `cross_passage` (hall
   and service end), a town hall's `hall_and_end_room`, an inn's `room_and_store`. A house's
   `three_unit` waits for a stack on the ridge and is refused by name, in a note. The end holds the
   rooms derived from what the place is for, in depth where the body lets it ("Rooms in depth").
2. **Footprint.** The usual area of the ground rooms with their walls, in the shape the signs ask,
   within the plot, no deeper than the widest roof frame spans.
3. **Heights.** A story clears the entrance, its head and the floor above it.
4. **Roof frame.** What the clear depth takes: common rafters, purlins, trusses.
5. **Bays.** The front is divided into bays of the style's width, each a little wider or narrower by
   the seed. A partition, a truss and a beam stand on a bay line and nowhere else. A bay holds one
   opening a story, at its middle.
6. **Entrance.** The middle bay under a centered sign, the bay beside the service end for a cross
   passage, else a bay of the hall drawn by the seed. Never a bay that leaves it on a corner.
7. **Rooms.** The hall takes the larger group of bays, at the gable that carries the hearth.
8. **Stair.** One straight flight along the hall's back wall, rising toward the hearth's gable, with
   its well and a trimmer post that stands clear of the foot.
9. **Hearth.** On the hall's gable, astride the ridge, with the breast through every floor.
10. **Openings.** Windows by bay, sized by the style and held by the entrance rule. No window behind
    a flight. A share of the back's bays stays blind. The gable with no stack takes a window a
    story.
11. **Frame, lights, fixtures, furnishing.** Beams on bay lines, a first set of lights by kind of
    room (one is added only as [`lighting.md`](lighting.md) judges), the fixtures the program names,
    and the kind each room is furnished as.

The plan is drawn with its hall on the left and mirrored when the seed says so. An attempt that
breaks a rule is dropped and the seed draws another shape, up to a set number of attempts. Then the
brief is refused by the rule `a plan is drawn within its rules`, with the reasons.

- **The same seed gives the same plan.** Another seed gives a sibling. A tool prints what differs
  between two siblings in numbers: layout, footprint, eaves, bays, entrance, windows, rooms, frame.
- **A drawn plan is held like a plan given.** It passes the plan check, the signs, the entrance
  rule, the furnishing, the shell, the walk from the door and the roof check.
- **A plan given is a constraint.** The brief names it and says which room of the program each of
  its rooms is. The resolver holds it to the same rules and draws nothing.
- **A kind out of scope is refused by name.** The fault says which word it waits for: a cathedral
  waits for an arcade and a tower, other entries for a gallery, a turret, a transept or a stack on
  the ridge.

A quick check draws a few seeds of each kind in under a minute. The full sweep draws fifty seeds a
kind over several plots, walks each one, and looks for twins. It is a separate command, and its
result is written down.

## Rooms in depth

A real building is not a row of rooms that each run from the front wall to the back wall. It has
rooms behind rooms, rooms that face each other across a corridor, and rooms entered only through
another. The plan drawing lays them in three steps that every layout shares.

1. **Pack.** The rooms of a region are laid as columns along the front. A column holds one room, or
   several in depth when the depth holds their least sides. A column ends on a bay line. A room that
   keeps animals or vehicles takes a column alone, last.
2. **Walls.** The partitions are read from the rooms laid: a partition is a plan wall like any
   other, with an id. Where two meet, the one that runs past is whole and the other butts on it.
3. **Doors.** Each room takes one door, on the first of the rooms its kind is entered from that it
   touches: the room it is tied to, a room one moves through, the room that is entered, outside.

| Layout           | What it is                                               | Chosen when                         |
| ---------------- | -------------------------------------------------------- | ----------------------------------- |
| single pile      | one room deep, the end beyond the hall in depth          | the row of rooms fits the plot      |
| cross passage    | a single pile entered at the low end of the hall         | a medieval house, an old farm       |
| double pile      | a front row and a back row on a middle wall              | the row is longer than the plot     |
| central passage  | a passage through the middle, the stair in it            | a centered door, four rooms at most |
| central corridor | a corridor along the middle, rooms on both sides         | five rooms need a door on a way     |
| side corridor    | a corridor or gallery along one wall, rooms on the other | a shallow body, three such rooms    |

These are the layouts of the catalog of rooms, for the end of a building. A kind's own layouts ("The
plan drawn", step 1) say which room is entered and what end lies beyond it. The catalog of rooms
gives the order of trial as data, each line a test on the program and the plot. The first layout
whose test holds and whose rooms can all be reached is taken. A layout that waits for a word of the
plan is refused by name and the next is tried.

- **A through room is one by rule, never by default.** A room is a way to another only if its kind
  says so: a corridor, a lobby, a landing, the hall, the room a stair comes up in. A kind that says
  `may` (a kitchen, a buttery) is a way only before corridors, and only while it keeps its usual
  floor area beside the way.
- **A tied room opens on its parent alone.** An en suite, a closet, an inner chamber or a garderobe
  is laid beside the room it is tied to and has one door, on that room.
- **A room for animals or vehicles opens on a circulation or outside**, never on a room that is
  lived or stored in.
- **No door between a toilet and a room where food is prepared or eaten.**
- **Before corridors, rooms open one into the next.** In the old eras a room that touches no way
  opens on its neighbor, never through a room that is slept or washed in.
- **An open plan** replaces the door between the kitchen and the living room with a wide opening.
  Bedrooms and bathrooms stay closed rooms on a corridor.
- **A corridor is at least its real width**, 0.9 m in a dwelling. A game whose camera needs more
  says so in its rules file, and every room is then at least that wide.
- **A layout is tried in several orders** of the rooms no rule orders before it is left. A room the
  region cannot hold is not laid, the last of the order first, and the resolved file says so in the
  rule of that choice. A layout with no end (`one_unit`, the sample's) lays the hall and the room
  above it: the other rooms derived stay in `program.rooms`, and no note names them.

**What depth asks of the shell.** A partition along the front that stands under the floor's beams is
listed in the plan as bearing. The shell builds it as a wall like any other. A body deeper than one
frame spans needs two parallel roofs with a valley between them: `[not yet built]`, so such a depth
is refused. The valley of a wing is built ([`roofing.md`](roofing.md)).

**In a style that is built**, the room that is entered still runs from the front wall to the back
wall, at the gable that carries the hearth, as a hall did. The depth is in the end beyond it and in
the floor above that end. **In a style that is not built**, the floors alone are laid, with no
height, frame or roof: enough to judge a program and its layout on a sheet of plans.

Checks, each with its broken plan:

- every room is reached from the entrance;
- no room lies on the only way to another unless it is a way through;
- a tied room has one door, on its parent;
- no room out of its era;
- a corridor has its width;
- no more rooms of a kind than the program counts.

## Bodies

A building is a list of bodies. Each body is one rectangle with its own stories, its own eaves and
its own roof. A building of one body is the same data with one entry. The study below is what a
mason and a carpenter say of them; their roofs are the roofer's ([`roofing.md`](roofing.md), "Roofs
of several bodies").

| Body        | Id           | Is                                                                         |
| ----------- | ------------ | -------------------------------------------------------------------------- |
| main range  | `main`       | the body on the street, with the entrance and the highest ridge            |
| lower range | `range`      | a lower body in line with the main one, against its gable                  |
| rear wing   | `wing`       | a body at right angles behind the main range, its ridge square to it       |
| lean-to     | `lean_to`    | a shallow body under one slope against a wall (an outshut)                 |
| cross wing  | `cross_wing` | a wing across the end of a hall, its gable to the street `[not yet built]` |

A program lists the bodies its kind may take under ids of its own, each with what it is drawn `as`:
`range`, or `rear`, which the rules below draw as a lean-to or a wing. The plan carries the body's
id from the table (`wing` in the sample, for the house's `rear`).

- **Shapes.** A main range and one rear wing at its end make an L. Two rear wings round a yard make
  a U. Hall houses grew that way: a wing of two stories "is attached to one end of the hall", and
  two wings "can give the appearance of an H-shape ... or a U-shape".
- **A byre against a farmhouse** is a lower range: the cattle's end stands down the slope from the
  dwelling, under a lower roof or the same one (usual), with its own door to the yard.
- **The wall between two bodies is built once.** It belongs to the higher body, which is built
  whole: its wall rises to its own roof. The other body butts against it and has no wall there. The
  stones of the two are not bonded when the second came later: a straight joint shows (usual).
- **Doors pass between bodies** through that wall, on each story where both have a floor at the same
  height. A room for animals opens outside only.
- **No window looks into another body.** A window of the main range that the new body would cover is
  not drawn.

**As data.** Every body carries `body` (its name). A body other than the first adds `at_m` and
`turn` (where its own frame stands in the frame of the first body, in quarter turns), and `joins`:
the sides where the wall is another body's, each with the `body` and the `wall` it butts on. The
sample's wing stands at `[5.83, 5.29]`, a quarter turn, and joins the `back` wall of `main` by its
`left` end. Everything else is read from where the slabs stand: the shared length, which roof meets
which and how, the doors that open into the body. A wing joins by an end of its roof, a lean-to by
its back. A drawn body is set in from the gable by a wall's thickness and the eave's overhang. A
wing with no spot for a door through the wall on each floor is one room open to its roof, entered
from the yard.

**How bodies are chosen**, in this order. Each rule is written in the resolved file.

| Rule                          | Says                                                                                                                              |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| a kind has its bodies         | the program lists the bodies its kind may take, and their rooms                                                                   |
| a farm keeps its cattle apart | the byre is a lower range against the gable with no stack                                                                         |
| rooms the end cannot hold     | rooms left out of the main range go to a body behind it                                                                           |
| a lean-to under a high eave   | behind two stories: a lean-to, as deep as one rafter spans                                                                        |
| a wing beside a low eave      | behind one story: a rear wing under a valley, never wider than the main span                                                      |
| a shape may be asked          | the brief may impose `L` or `U`; else the seed draws it among those the kind allows. L and U are wings, as high as the main range |
| a body clears the doors       | a body never covers an outside door of the main range                                                                             |
| a body fits the plot          | the bodies together stay inside the plot less its free ground                                                                     |

## Party walls

Two buildings stand against each other and share one wall: two houses of a row, a workshop and its
neighbor. Sometimes they are of different constructions.

- **One wall for two.** The builder lays it along the boundary "so that one half of the wall's
  thickness lies on each side". It is built once. It is as thick as the thicker of the two would
  build its own (usual).
- **Its outline is that of the higher building.** The lower one is wholly inside it. The wall
  belongs to both; the plan of the higher one builds it, and the plan of the lower one names it.
- **No opening in it** (usual): it is the fire break between two households. Windows and doors move
  to the front and the back, so a house in a row is lit from two sides only.
- **Flues in it.** Flues are built within the thickness of masonry walls, often on the gable ends,
  so the stacks of a row stand on its party walls (usual). A hearth stands on a wall its own plan
  builds, or on a shared wall whose roofs run in line.
- **Floors bear on it** from both sides: joists and beams are pocketed in it, never through it
  (usual).
- **A row fills its plots.** A building with a shared side reaches the boundary on that side. A row
  keeps one depth, so that every outline lies inside its neighbor's.
- **A wall may become a party wall.** A side may say what it is at each stage of the building: open
  first, then shared with a named neighbor. The wall is shared only when both neighbors have reached
  the stage that says so. Until then each keeps its own wall and its free ground.

**As data.** The brief names the neighbor on each shared side. Each building is first drawn alone.
The outlines are then compared: the higher builds the wall (`owns`), and each plan writes how its
roof ends on it. A row takes the thickest wall any of its buildings would build alone. A place
stands each building against its shared side, the wall astride the line. A merge by stages draws the
building anew at the stage that shares the wall: it reaches the line then, and its rooms may move.
Growing it by a body instead, so that nothing moves, is `[not yet built]`.

Checks, each with its broken case: a shared wall is built once; the two plans agree on its line, its
thickness and who builds it; no opening lies in it; the lower outline lies inside the higher one.

## Heights

A street where every eave stands at one height reads as a drawing. The study first
([`sources.md`](sources.md), "The foot of a wall, heights and age"); built from it, with its check.

**What the heights are.** The height of a story "is based on the ceiling height of the rooms plus
the thickness of the floors" (page). It is "around 3.0 m" and "varies widely". The stories "within a
building need not be all the same height". Four figures set a building's outline:

| Figure                | What it is                                          | Range (usual)           |
| --------------------- | --------------------------------------------------- | ----------------------- |
| floor over the ground | [`walls.md`](walls.md), "The foot of a wall"        | 0.03 to 0.75 m, by kind |
| story                 | floor to floor, or floor to wall plate under a roof | below, by kind          |
| upper wall            | the wall over the top floor, up to the plate        | 0.3 m to a whole story  |
| pitch                 | the covering's range ([`roofing.md`](roofing.md))   | a few degrees each way  |

| Kind and standing         | Story (usual) | Why                                            |
| ------------------------- | ------------- | ---------------------------------------------- |
| cabin, cottage (humble)   | 2.3 to 2.7 m  | low rooms keep the heat of one hearth          |
| house, farm (common)      | 2.4 to 3.1 m  | the door and its head set the least            |
| workshop, shelter         | 2.6 to 3.4 m  | the work and its smoke want height             |
| inn                       | 2.7 to 3.3 m  | a common room for many                         |
| town hall, hall (notable) | 3.0 to 3.8 m  | height is standing; the upper room is the best |
| shrine, nave (monumental) | by its vault  | [`masonry.md`](masonry.md)                     |

**Why neighbors differ** (usual). Each was built at its own date, by its own builder, to its own
purse; timber came in the lengths the trees gave; plots differ in depth, so one pitch gives two
ridges; a standing shows by its height. Only what was built at once agrees: a terrace raised as one
job shares its pitch and often its eaves.

**As rules.**

- Each of the four figures is drawn by the seed inside the range of the kind and the standing, and
  written in the resolved file with its rule. The catalog holds the ranges.
- **A story is drawn with its shape.** A height the plot cannot hold (a tall story whose flight is
  longer than the hall) is drawn again with the next shape, never clamped to one value.
- **The pitch** is drawn inside the covering's range, never under the climate's least, a few degrees
  around the covering's usual pitch (4 degrees each way, usual).
- **A shared wall agrees.** It is built once, by the higher neighbor. Two roofs over one wall share
  a pitch: a building with a shared side takes its covering's usual pitch, as a terrace does, and
  the least floor over the ground of its kind: a row stands on one floor line.
- **What follows a height follows it.** A post that must stand over the roof is as high as the ridge
  the seed drew asks; an upper wall is never lower than a door under its head.
- **The figures are the building's, not the stage's.** A stage never changes a story, the pitch or
  the floor over the ground; a story added is drawn with the last stage (the check `grown`).
- **What does not vary**: a door a body passes, the headroom, a stair's rise. A draw that would
  break one is clamped by it, and says so.

**The check `varied`.** Twelve buildings of one kind are drawn on one plot from twelve seeds. The
story and the floor over the ground must each cover a set share of their range (half, usual). The
eaves stand at six heights at least and the roofs at three pitches. Broken case: every draw forced
to the middle of its range, which gives one height and is refused.

## Proof views

Nobody frames a view by hand: the hundredth building is looked at as the first was. The views are
laid by rule from the plan, all from the player's height:

- the front from 8 m, square to it, before the entrance;
- a corner of the eave from below, from the street side;
- the gable that carries the stack, the ridge on the sky;
- each room that is walked, from just inside its door or from the head of the stair;
- the stair from its foot, in profile.

The frame rate is read from the player's camera at three places: at the door, in the largest room
and upstairs. The proof building held 95 to 104 frames per second at 1920 x 1080, and one capture
run took its sixteen views in 163 s. A street of six drawn buildings held 88 frames per second
walked, for 378,000 triangles.

An eye never stands in furniture. An eye inside a room stands where the furnishing rule keeps the
floor free. The rule refuses the building where a piece stands there all the same.

Each view carries its hour ([`lighting.md`](lighting.md), "Proof view"). A front is taken at the
hour that lights it: the morning when it looks east, the afternoon when it looks west, near noon
otherwise. A front that looks north is in its own shade at any hour.

### The walk in the game

The route is written once in the plan's frame and turned to where the building stands. It is played
twice.

- **With no engine first.** A body of the rules' size walks the shell's own triangles and the
  furniture the rule laid. Each point taken is printed with the floor the body stands on.
- **Then in the game itself, not in the editor.** The game's own character is driven by movement
  input from point to point. Its capsule meets the shell's triangles as a player's does, on the
  engine's `Pawn` collision preset ([`sources.md`](sources.md)).
- **The driver is the game's own code.** A small part of the game reads the route from a file named
  on its command line, one point a line. On every tick it calls the pawn's `AddMovementInput` toward
  the next point, as a held key does, and the character's own movement does the rest. The jump is
  the character's `Jump`. No editor script moves the body.
- **The run is a game process**: the editor's binary started on the project and its map with
  `-game`, or a packaged build ([`sources.md`](sources.md)). The draft never drove the walk in a
  play-in-editor session: that way to the same pawn is `[not yet built]` here.
- **No ray is cast along the way.** One line trace down, on the `WorldStatic` channel, sets the body
  on the floor at the start.
- **A point is taken within 1.8 m, at any height.** So the run writes the height of the feet at each
  point: the capsule's place less its half height. Only that height says which floor was walked.
- **A point is written 1.8 m beyond the place to pass**, along the way walked: the body turns before
  it reaches a point. A stair is taken from a point in line with it, toward one far past its head.
- **A body with no headway for a second jumps and steps aside.** Held for 40 s, the walk ends and
  says where.

## The contact sheet

A list of buildings judged side by side before the engine opens. It is one image.

- Each building is seen from the same eye: three quarters from the street, at the player's height,
  at the same distance from the near corner of its front. The gray preview is the geometry the
  engine gets.
- Under it are its floor plans, drawn from the plan itself at one scale for the whole sheet: walls,
  openings, door leaves, the stair and its well, the hearth, the bays, every furniture footprint.
- A line of numbers heads each building: plot, footprint, stories, bays, layout, door, windows,
  eaves, ridge, triangles.
- A file beside the image gives the cost of each building (resolution, shell, furniture, picture,
  plans) and of the batch.

Look for twins, a blind front, a door on a corner, a window cut by a floor, a stair that eats a
room, a roof out of scale. Each is a defect of a drawing rule. Fix the rule, never one building.

Measured: 1.4 s a house, 2.3 s a farm or a town hall, ten houses in 14 s.

## Words to come `[not yet built]`

- **More bodies.** The cross wing, the porch, the tower, the apse, a second range behind the first
  under two parallel roofs.

## Stages

A building grows by stages, the way real ones grew. The study comes first: what a mason and a
carpenter do when a building grows, and what a site looks like while they do it. A fact has its page
([`sources.md`](sources.md), "Growth and building sites") or says (usual).

### How a real building grows

"A successful building was likely to be extended to follow the fashion or to add needed additional
accommodation." Four ways, each seen from the street:

- **A shelter closed.** An open shelter stands on "regularly-spaced pillars or columns" under its
  roof. Walls are later built under the plates, and the posts come out as the wall takes the load
  (usual). Seen after: the same roof, with walls and a door where there were posts.
- **A range lengthened.** A new bay is built against a gable, in line. The old gable stays as a
  cross wall and a door is cut through it. The new masonry is not bonded to the old: a straight
  joint shows (usual). Seen after: a longer front, often a lower roof beside the first.
- **A body added.** Wings were "added later", at right angles behind the range, or a lean-to under
  its eave. A window the new body covers is blocked or cut down into a door (usual). Seen after: a
  valley, an abutment or a lean-to roof.
- **A story raised.** The roof is taken down. The walls are raised on their own heads, if they are
  thick enough to carry a story. A floor is "inserted" on beams pocketed in the old walls, and the
  roof is framed again higher (usual). Seen after: a second row of windows, a roof over the
  neighbors.

- **Walls are sized for the last stage.** A wall that will carry a story is built that thick from
  the first day (usual): raising never moves a wall face.
- **A shelter on posts is braced.** A post set in the ground needs none: "The posts are buried in
  the ground so no bracing is necessary", but such work is "expected to last a decade or two". A
  post that stands on a pad stone is braced to the beam it carries, both ways at a corner (usual).
- **What a stage takes down, it says.** The posts of a shelter when its walls are built. The roof
  when a story is raised. Nothing else moves: not a wall, not a door, not a stair, not a fixture.

### A building site and the works

Two states, each read from the street.

**The site** is a building not begun or just begun (usual):

- the footings in their trench, large rough stones wider than the wall;
- the first courses, racked back in steps toward the ends that are not built yet;
- a gap where each door will be;
- the matter stacked beside it.

**The works** are a standing building being raised to its next stage. Its scaffold is a putlog
scaffold, the mason's own:

- "A single row of standards with a single ledger" stands a board's reach off the wall. The
  standards stand on the ground, on a sole board. "Early scaffolding was made of wood and secured
  with rope knots": poles lashed where they cross, each running a little past its lashing.
- Putlogs run from the ledger into the wall, in "small holes made in the walls of structures to
  receive the ends of poles". The holes stay in the wall: outside they "are typically filled in as
  the scaffold is removed".
- Boards lie on the putlogs. A lift is about a man's height: 2 m between ledgers, the first up to
  2.7 m, so that a door stays free under it. A bay of poles is 2 to 3 m (usual for timber; "the
  maximum bay length is 2.1 m" is the page's figure for tube).
- A ladder is lashed to a ledger and stands a rung or two above the boards (usual). A diagonal pole
  braces the row (usual).
- **Tarpaulins** are lashed over the roof that is open and hung from the top ledger down the
  scaffold's face (usual). They hide what is being built until they come down.
- **Stacks**, beside the scaffold and never across a door: stone in a heap, timber on bearers with
  stickers between its layers, slates on edge (usual). A **mortar bed**: lime and sand turned on a
  floor of boards with a raised edge (usual). A **saw pit** is "a pit over which timber is
  positioned to be sawed with a long two-handled saw". One such measures "2 m by 1.6 m across and
  0.4 m in depth". On a small site two trestles carry the log (usual).

### As data

- **A program lists its stages.** Each stage says what it is, what the eye gains, how many stories
  the main range has, whether its walls are closed or `open` (on posts), which bodies stand from it,
  and what it takes down. A brief names its stage; with none, the last one built.
- **The last stage is drawn first.** Stories, wall thickness and the stair are resolved for it.
  Earlier stages are parts of it: the plan carries `from_stage` on a body, an opening, a fixture, a
  place; a story to come is cut off at the upper floor.
- **A body is drawn against the building as it stands** at the stage that adds it, so a lower range
  is lower than a main range that has one story yet.
- **A stage adds and never moves.** The check `grown` compares each stage with the next: every wall,
  opening, floor, stair, fixture and place of stage n stands at stage n+1 at the same spot, unless
  the stage names it as taken down. Its broken case moves one wall.
- **A stage always changes what is seen.** It need not enlarge the building.
- **Each stage is a whole building**: entered, roofed, lit, furnished, passing every check alone.
- **Two states by rule, for any stage.** `site`: the stage is not built yet; its outline stands as
  footings and first courses, with the stacks. `works`: the stage before stands whole, under the
  scaffold and the tarpaulins of the stage to come, which is not built. The state is a word of the
  brief. The server holds the stage and the state; the game sets how long the works last.
- **A named empty place.** A plan may fix a `place`: a spot with a size, a working side and where
  one stands to use it, which the shell leaves empty. A workshop's station, a stall keeper's spot,
  the mount of an emblem. The game stands its own piece there.

Checks, each with its broken case:

- stage n is contained in stage n+1;
- a scaffold stands on the ground and clear of every door;
- a works state builds nothing of the next stage, and its tarpaulins cover where that stage will
  stand;
- the posts of an open side are braced.

## Kinds of building

A reading to correct per project. Each kind is a program, and the words it asks of the plan.

**A program holds the signs of its kind as checked rules.** A sign is what makes the kind read as
itself from the street, written with its numbers and its source in the catalog of programs
([`brief.md`](brief.md)). The resolver draws a plan within the signs. The sign check refuses a plan
that breaks one, and names it.

Example, a town hall:

- the entrance is in the front, its middle within 0.3 m of the front's middle;
- it is a main door of two leaves, at least 1.25 m wide and twice as high as wide;
- the footprint is 0.8 to 1.25 times as wide as deep: nearer a square than a rectangle;
- every opening of the front has its twin across the entrance's axis;
- it has two or three stories, the civic room above the hall.

A long hall with a door off its middle, declared a town hall, is refused by four named signs. The
same plan declared a farm passes: a long body, a door off the middle, a stack. A sign whose word the
plan lacks yet, a turret or a gallery, is reported as not checked. It never passes in silence.

The table below is the reading. The catalog is what is checked.

| Building      | Bodies                                      | What signs it                                 |
| ------------- | ------------------------------------------- | --------------------------------------------- |
| House         | one body of two or three bays, a lean-to    | a shop front below, the stack                 |
| Inn           | a body on the street, a return wing, a yard | the carriage arch, a gallery, the sign        |
| Stall         | one open body on four posts                 | the counter, the emblem on its tall post      |
| Farm          | dwelling and byre under one roof, a barn    | the barn door, an outside stair, the well     |
| Town hall     | one near-square body, later a turret        | a centered main door of two leaves            |
| Shrine        | a vaulted nave by bays; a choir, a tower    | the pointed door, buttresses, tall windows    |
| Ring wall     | runs between gates along a line             | too high to climb, merlons, a leaning foot    |
| Workshop      | a shelter, closed, then a store, a story    | the wide door, the station of its trade       |
| Hunting cabin | one room under one roof                     | one story, one stack on a gable, a house door |
| Town gate     | a vaulted passage under a chamber           | the arch, its two leaves, a window above      |

## Traps

- A fixture keeps the place of its own piece clear: a board once stood in front of a window. The
  furnishing check treats fixtures like furniture.
- A room 4.7 m wide pulls a 3.2 m camera arm onto the player's back. Size rooms for the camera, not
  only for the body. The draft's rules file still holds a room to 2.6 m at least
  (`room.min_side_m`): the width a camera needs is a figure each project sets there.
- Twenty windows written one by one give a facade as regular as a drawing. Write by bays, then break
  the rhythm.
- A window drawn by the bay alone outgrows the door: the front then reads as windows with a hole
  beside them. Size windows from the door.
- A walk tried only on the points of a grid misses a door or a stair narrow by a few centimeters of
  alignment. Let the body slide a tenth of a meter each way before calling a way closed.
- A brace of the post beside a stairwell hangs at head height over the foot of the flight. Stand the
  post a brace's reach short of the foot.
- A figure of the look tuned on one deep roof breaks a shallow one. Scale it with the slope's
  length.
