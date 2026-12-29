# Stages and kinds of a building (the architect)

A part of [`plan.md`](plan.md), cut out of it so that each is read whole.

## Stages

A building grows by stages, the way real ones grew. The study comes first: what a mason and a
carpenter do when a building grows, and what a site looks like while they do it. A fact has its page
([`sources-kinds.md`](sources-kinds.md), "Growth and building sites") or says (usual).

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
- it is a main door of two leaves, each a house door wide or more, 1.25 times as high as wide;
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

## Words to come `[not yet built]`

- **More bodies.** The cross wing, the porch, the tower, the apse, a second range behind the first
  under two parallel roofs.
- **Parts.** An arcade on piers (a market hall, a cloister), a niche or an alcove, a gallery or
  lean-to on posts, a groin vault in a drawn kind, a spiral stair in a tower, an outside stair.
