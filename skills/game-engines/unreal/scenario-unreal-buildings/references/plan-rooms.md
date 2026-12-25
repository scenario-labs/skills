# The plan drawn: rooms, proof views, contact sheet

How the resolver draws the rooms of a plan ([`plan.md`](plan.md)) and how the drawing is judged.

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

### A fixture stands clear

A counter is drawn where its room is entered and seen, and a rule of the brief holds it there.

- **Out of the way in.** The floor inside the entrance stays free for the camera arm's length, as
  wide as the door (`way_in_m` of the rules file). Neither the counter nor its two spots stand in
  it: a player served 1.6 m inside the door blocked it, the camera in the doorway.
- **Out of the fire, the flight and the leaf.** The keeper's spot and the customer's keep a body's
  radius from the breast, the hearth stone and the stair. They slide along the counter out of the
  sweep of a door's leaf.
- **Away from the hearth that burns in its room.** The counter then stands at the partition's end,
  its keeper's back to the service rooms. A hearth of another floor only keeps the keeper off its
  breast.
- **A place before the front** (`on: before` in the program) stands on the ground outside, along the
  front and facing the street, off the walls, the posts and the eave. A notice board stands there.
  The plan marks it `outside`: no room holds it and no way is kept to it.

A plan given by hand that breaks the rule lists it as left standing, like any rule of the brief.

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
is refused. The valley of a wing is built (page `roofing` of scenario-unreal-timber).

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

The walk, offline then in the game: [`ways-stairs.md`](ways-stairs.md), "The walk".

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
