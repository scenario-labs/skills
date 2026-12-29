# The furniture (the householder)

The householder makes a room look lived in. A piece is made once and kept in a library. A room never
names a piece: it says what kind of room it is, and a rule fills it from a seed.

**Status:** built and laid in the game on a street of six drawn buildings. Every kind of room lists
what it must hold, and a check furnishes drawn plans of every kind and fails when one is missing.
Six kinds of piece have two siblings. Pieces that are used (a seat taken) are `[not yet built]`.

## What the householder checks

- One walks from every door to every other door, to the stair and to what is used, without turning
  sideways.
- Nothing stands in a door's swing, on a landing or in front of the hearth.
- Nothing is square to the walls everywhere: a seat is pulled out, a table is askew.
- Two rooms of the same kind are not twins.
- Things lie on tables: a room in use is never tidy.

## A piece

1. A studio photograph of the real thing, its geometry, then its maps. Generation: scenario-3d,
   scenario-patina-retexture. Import: scenario-unreal-pipeline-automation.
2. Measure the mesh. Choose its size so its **height** is right.
3. Measure its front on its outline seen from above, and write it (`front_deg`). The generator sets
   a piece down as it likes. Never fix the front in the mesh. The front is the face a piece is used
   from: where one sits, writes, opens it or takes from it. Where the kind's shape tells it (the low
   side of a seat, a settle, a dresser, a sloped desk), a check measures it on the mesh.
4. Write it in the library: kind, size (width, depth, height), front, the height of its top if it
   carries things, whether it is solid, whether it carries a flame.

Steps 2 to 4 are the library's `register`, and its gates refuse a piece that would not stand: see
[`library.md`](library.md). The size written is the outline on the floor, since that is what the
rule lays.

The sample's library is [`furniture.json`](../assets/sample/furniture.json), in three blocks:

- `pieces`: each under its id, with its `kind`, `size_m` (width, depth, height), `front_deg`,
  `top_m` when it carries things, `solid`, `head_to_wall` for a bed, `light` on a piece the rule
  lays lit (a candlestick's `candle`, a kind of light of the look). A lantern and a chandelier carry
  none: a kind of light of the look names each as its `piece` ([`lighting.md`](lighting.md));
- `clear`: what the rule keeps free, in meters: a way's width, a pass, the floor before a door and
  before a hearth, the gap to a wall and between pieces, how far a seat is pulled out, how far a
  piece stands askew, the square round a post (`post_m`, half its side: 0.36 keeps 0.72 m clear,
  wider than a pad of 0.42 m);
- `rooms`: for three kinds of room, what it must hold (`must`) and its ordered `sets`.

How each piece was made stays in the project's library ([`library.md`](library.md), "Registering"):
the sample leaves it out.

## A kind of room

A kind of room is an ordered list of sets, and a list of what it must hold.

| Set      | Lays                                                                   |
| -------- | ---------------------------------------------------------------------- |
| `table`  | a table in free floor, its seats by side, things on it, a rug under it |
| `wall`   | pieces with their back to a free length of wall                        |
| `desk`   | a desk and its seat, near daylight                                     |
| `corner` | a few pieces gathered in a corner                                      |
| `rug`    | a rug in front of the hearth, or in open floor                         |
| `hearth` | what hangs at the fire: a crane and its pot                            |

- The rule keeps clear:
  - the ways from door to door, to the stair and to fixtures (a table alone may stand across one:
    see below);
  - each door's clearance, the stair and its landings, the stairwells;
  - the front of the hearth, a square round each post, and whatever the plan fixes.
- A wall piece never stands in front of a door. A tall piece never stands in front of a window.
- The used face turns to whoever uses it. A piece against a wall looks into the room, and a seat
  looks at the table or the desk it serves. The check turns each such piece round and must refuse
  it.
- A set that finds no room lays nothing and says so.
- The same seed gives the same room. Another seed gives another room.

### A set names kinds, the seed picks the sibling

- A set says `table`, `bench`, `bed`. It never names a piece of the library.
- Where the library holds several siblings of a kind, the room's seed picks one for each place.
- The pick has its own stream of chance. Adding a sibling changes which piece stands at a place,
  never where the places are.
- A sibling that finds no place leaves it to the next: a low bed goes where a box bed cannot.
- A table set may name a second, smaller one (`or`). It is tried where the long table found nothing.

### What a room must hold

Each kind of room lists `must`: a hall a table and a seat, a chamber a bed, an archive its shelves.
An entry may be one kind or a choice between kinds. A check draws many plans of every kind of
building, furnishes them, and fails when a room lacks one. A missing piece is then fixed in the rule
or asked of the library. The plan is never edited.

### A table may stand across a way a body still walks round

The straight ways from each door to the stair, the hearth and the other doors fan across a hall. In
a room with four such places they cover the whole floor, and no table fits beside them. So:

1. The table is first tried in the open floor, off every straight way.
2. Then across a way, on one condition: a body still walks between all the places feet go to. The
   check is a walk on a grid of the floor, round every piece, with a clear pass for a body.
3. Then against a wall, a seat on the room's side.
4. Then against a wall with a seat at each end, where the room's side is kept free.

Chance tries first, so that tables do not line up. When no draw finds a place, the rule looks over
the whole floor step by step, the table along the room, then across it. Every solid piece laid after
is held to the same walk.

### Pieces with a place of their own

- **A bed stands with its head to a wall** where no wall takes its long side. The library says which
  end is the head.
- **What hangs at the fire** stands on the hearth stone against a jamb, its arm along the breast.
  The pot hangs before the mouth. The hearth stone is kept from every other piece.

## Rules

- **A flat thing is not generated.** A door leaf, a rug, a shutter come out of a geometry model
  thick and warped. Build them by script: a leaf from boards and ledges, a rug as a slab wearing the
  maps of a photograph taken from above.
- **Furniture stops a body and lets the camera through.** Lay it with a named collision profile of
  the project that blocks pawns and ignores the camera channel. The shell stops both.
  - The profile is the project's own, under a name of its choice: object type `WorldStatic`,
    collision enabled for queries and physics, every response left at block, the `Camera` trace
    channel set to ignore.
  - It is declared in Project Settings, Engine, Collision, Preset ([`sources.md`](sources.md)). The
    laying reads the project's configuration first and stops when the profile is missing.
  - In the configuration it is one line of the project's `DefaultEngine.ini`, under the section
    `[/Script/Engine.CollisionProfile]`, as the draft's project holds it (the name is the
    project's):

    ```text
    +Profiles=(Name="Furniture",CollisionEnabled=QueryAndPhysics,bCanModify=False,ObjectTypeName="WorldStatic",CustomResponses=((Channel="Camera",Response=ECR_Ignore)))
    ```

    The laying looks for that name in that section. This is the draft's own file, not a page of
    Epic's.

  - A piece that is not solid (a rug) is laid with the engine's `NoCollision` preset, and a part of
    the shell with `BlockAll`.
- **Every piece is laid by PCG**, one point an instance, written from data.

## Traps

- **A chair behind the player pulled the camera onto the player's back** when furniture blocked
  everything.
- **Collision responses written on the PCG entry under a "Custom" profile were lost** when the map
  was reloaded: every piece had no collision at all. A named profile holds. The editor must be
  restarted to know a new profile.
- **A rug does not pass under a post**: keep a square clear round each post, wider than its pad.
- **The first import of a library is long**: a piece of 2 million triangles with 4096 maps took 40 s
  here, once.
- **One variant of each piece** shows as soon as two rooms are seen together.
- **Four halls of six had no table, and nothing said so.** A set that finds no room is only a note.
  The list of what a room must hold turns the note into a failed check.
- **A bed too big for the rooms.** A box bed 2.3 m long fits no wall with a door or a window in its
  middle. Two chambers stayed empty until a low bed was asked for, laid head to the wall.
- **A table one size too long.** The small table came back 1.28 m long for 1.1 asked, inside its
  range, and five small halls of a hundred lost it. The rule was widened, not the piece shrunk.
- **A place found by chance alone is sometimes not found.** A hundred and sixty draws missed a free
  spot 30 cm wide. Search the floor when chance fails.

- **A front written by eye was the back.** Every desk stood with its writing side to the wall, and a
  seat at a table's end looked away from the table. No check asked where a piece looks.

## To come `[not yet built]`

- Pieces that are used: a seat taken, a chest opened.
- Kinds of room for a tavern, a dormitory and a store were checked without the engine and never laid
  in the game.

## Proof view

One room from its door, at the player's height. The eye of a view is never inside a piece: list what
the rule laid before placing an eye.
