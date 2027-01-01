# The library and its requests (the storekeeper)

The storekeeper hands every pass what it asks for. A pass never generates a texture or a model by
itself. It asks for it. The library answers with what it holds, or has it made once, checks it,
registers it, and answers every later request with the same piece.

This is what lets the method run in any project. It carries a request format and gates, never
assets. A new project starts with an empty library. The first building fills it. The tenth generates
nothing.

**Status:** built for pieces, from the request to the registered entry. The four answers, the gates
as code and the registering with its recipe ran on ten pieces of furniture. Four of the ten were
refused once on their size and made again from a corrected request. For surfaces the same circuit
ran on nine tiling surfaces asked by the wall constructions and the works: daub, cob, a log, a
weatherboard, a squared stone, sailcloth, a pole, wrought iron, beaten earth. It ran whole: the
request, the prompt written from it, the gates as code, the registering with its recipe. None was
refused.

## A request

A catalog entry writes its requests once. A wall construction asks for its surfaces. A kind of room
asks for its pieces. A building never writes one.

| Field      | Says                                                          | Example                         |
| ---------- | ------------------------------------------------------------- | ------------------------------- |
| `kind`     | `surface`, `piece` or `small_work`                            | `surface`                       |
| `what`     | the real thing: its matter, its age, its wear, in plain words | rubble granite wall, lime joint |
| `size_m`   | real size: the tile of a surface, the range a piece must fit  | a tile of 1.5 to 3.0 m          |
| `needs`    | of a surface: its maps and its pixels a centimeter            | 10 px a cm, height map          |
| `tags`     | region, style, people. None means common to all               | region `hills`                  |
| `variants` | how many siblings the catalog wants of it                     | 3                               |
| `asked_by` | the catalog entry that asks                                   | wall `rubble_stone`             |

A surface request also names its slot in the shell (`slot`) and the words its matter must carry
(`matter`): stone, rubble. An entry of the library says the same words, so the match never reads a
name.

The requests of the sample's house are the `requests` of
[`resolved.json`](../assets/sample/resolved.json): eight surfaces, thirteen pieces and two small
works. The dry house asks nine surfaces: the base and the coat of stone slate where the first asks
slate. As they are written there:

- **A surface** gives `size_m` as the least and the most its tile may measure. It adds `worn`: the
  surface the region's look gives that slot today. A surface for one unit says `shows`.
- **A piece** gives `what` as its kind (`table`) and its plain words in `says`. Its `size_m` is
  three ranges: width, depth, height. It carries no `needs`: the front's rule, where it stands and
  what each sibling is made as are read in the catalog's entry of that kind, under `piece_kinds`
  ([`catalog_programs.json`](../assets/sample/catalog_programs.json)). The sample writes out three
  kinds: `table`, `bed`, `settle`. The project writes the entry of each other kind it asks for
  before that piece is made. Until then its request stays open.
- **A small work** (firedogs, a lantern) is asked by a work of the constructions, with its three
  ranges and no words.

## How a request is answered

In this order. The first answer that passes the gates is the answer.

1. **The library.** Match on kind, matter, tags and size, not on a name. A hit is reused as it is.
2. **A file the user gives.** It is measured, passed through the gates and registered like any
   other.
3. **Generation**, through the sibling skills: scenario-textures for a tiling surface, scenario-3d
   for a piece, scenario-patina-retexture for its wear. The prompt is written from the request in
   the language of photography: the real thing, its matter, its age, its wear, its real size.
4. **Nothing available.** The request stays open in the report. Never a silent stand-in that looks
   finished.
   - A surface: the part is built all the same, at its own size, since the shell is computed from
     the plan. It is gray. A slot that wears another matter's surface is reported open too: the
     report names the stand-in.
   - A piece: nothing is laid. No box stands for it at the size asked. The furnishing says the
     library holds none of that kind, and a room that must hold one fails its check
     ([`furniture.md`](furniture.md), "What a room must hold").

Flat things are not requested. A door leaf, a rug, a shutter or a pane is built by script: a
generated flat thing comes back thick and warped.

## Two halves, and any generator between them

Fulfilling a request is two operations of the project's library tool, so that a project plugs in the
generator it has. They are named here by what they do.

- **`next`** gives the next open request ready to be made: the prompt written from the request, and
  each step of the generator with its settings. It reads the catalog and writes nothing.
- **`register`** takes a mesh file for a request. It measures the mesh, passes it through the gates,
  files it, and writes the entry and its recipe. It knows nothing of where the mesh came from.

Between the two stands whatever makes a mesh from a prompt. A project with a generator at hand names
its command once, and a third operation, `fulfill`, runs both halves for every open request. A
project with none drops a file in the library's inbox under the request's id. The same gates judge
both.

The prompt is assembled, never written by hand for one piece. The catalog entry says what the thing
is, its wear, and what must not be in the picture. The project says once whose hands built the
family (its wood, its iron, its age) and how the camera stands. One reference picture of a piece
already made is passed to every later picture: it holds the family's matter together.

## Gates before a piece is registered

- **A surface** tiles with no seam at 2 m, holds its pixel density at its real size, and has every
  map the request names.
- **A piece** measures inside the size range, has a front that can be found, sits flat, and stays
  within the triangle and texture budget. It is sharp at 2 m.
- **A family is proven on one before it is made in number.** One chair passes at 2 m before the
  other variants are asked for.
- A piece that fails is made again from a corrected request. It is never patched by hand.
- **A picture holds the matter, never the place.** Grain, veins, the wear of the hand go in it. A
  height, a side or a season does not: a water line, damp at the foot, moss, lichen on what faces
  the sky, a run under a sill, snow, a cast shade. Those are read from where the piece stands, by
  its matter ([`surfaces.md`](surfaces.md)). Painted in, they follow the piece: a bridge carried its
  water line to each river it was laid over, ruled from end to end and at the wrong height.

**No building is in the library.** It holds stones, timbers, surfaces, furniture. A house, a bridge
or a quay is a plan, made again for each place from that place's stock: scenario-unreal-sites, page
`purpose`, 6. An old model of a whole building in one mesh is refused near the eye, however well it
looks alone.

The gates of a piece are code that reads the mesh file alone. No engine is needed.

The gates of a surface are code that reads its pictures alone:

- **maps**: every map the request names is there, square, its side a power of two, and all are one
  size.
- **size**: the frame the surface shows, its real length, lies in the range the request gives.
- **sharp**: the pixels of a map over the centimeters of that frame reach the pixels a centimeter
  the request asks.
- **seam**: the step across each edge, the picture wrapped, is no greater than 1.5 times the step
  between two neighbors inside it, on the base color and on the height. A picture that does not tile
  shows a step several times its own grain.

A surface for a unit (a log, a board, a squared stone) is asked as the face of ONE unit, its grain
along one axis of the picture, with no joint and no course: the geometry gives the joints. Its frame
is the unit's length, not a wall's.

| Gate        | Measures                                               | Refuses                           |
| ----------- | ------------------------------------------------------ | --------------------------------- |
| `front`     | the outline seen from above, then the rule of its kind | a front the rule cannot tell      |
| `size`      | width, depth and height, scaled to the height asked    | no height brings three sides in   |
| `flat`      | what touches the floor, and the middle of the mass     | a hanging foot, a piece that tips |
| `triangles` | the count                                              | more than the budget              |
| `maps`      | base color, normal, packed map: square, a power of two | a missing or odd map              |
| `sharp`     | pixels a centimeter, at real size and game map size    | a median under the floor          |

- **The front has three rules**, and the catalog says which one a kind takes. `low`: the side where
  the piece stands lower, as a seat before its back or a cupboard before its shelves. `any`: a long
  side, the one nearest the face the photograph showed. `out`: away from its foot, for a piece held
  by a wall that reaches into the room. A kind whose entry names none takes `any`: in the sample the
  table and the bed.
- **A bed says its head.** Under `any`, of its two long sides, the front is the one that puts the
  higher end where the furnishing rule turns it to a wall.
- **The size is chosen by the height.** The mesh is scaled so that its height is the one asked, then
  moved inside the range if a side is out. If no height brings the three sides in, it is refused.
- **Sharpness is a number.** The gate measures the pixels a centimeter of every triangle from its
  size in the map and its real size. It reports the median and the range of nine tenths of the
  surface. Here the floor is 5 at a game map of 4096. The ten pieces measured 7.8 to 33.6.
- **The shape is gated before the maps are paid for.** Front, size, flat and triangles need no map.
  A bare geometry that fails costs half of a finished piece.
- **Then it is looked at.** A render of the piece alone, gray and textured, from 2 m before its
  front at eye height, needs no engine. A front found wrong shows at once: the picture shows a back.

## Registering

The library is a folder and a manifest in the project, outside this skill. An entry holds:

- its id, kind, matter, tags and measured size;
- its files;
- its recipe: the request, the prompt, the sibling skill and its settings, the ids of its runs;
- what it measured at each gate;
- who asked for it and when.

The recipe makes the piece reproducible. An entry is never overwritten: a remake is a new version,
and the old one is retired when nothing reads it.

A refusal is kept too: the request as it was sent, what the gate measured, and why it failed. Beside
the refusals the recipes keep one line for each thing learned. The next request is written with
those lines open.

## Common first

- A request with no tag is common: every building of every region reuses it. This is the default for
  furniture, props, small works and lights.
- A region's tag is for what makes the region: its stone, its timber, its covering. A few surfaces.
- A tagged piece is asked for only when a catalog entry names the difference. A table is a table in
  every region until a people's manner says otherwise.
- Variants belong to the kind, not to a building. The seed of a room picks among them.
- The kind says how many it wants, once, and describes each in its own words. A sibling is another
  build of the same thing, not the same picture again: a bench on board ends, a bench on four legs.
- A common piece is filed at a path that names no region. A region's kit takes it by name.
- Give siblings first to the kinds a street repeats most. Count what the rooms of many drawn plans
  lay: here the coffer, the bench, the stool, the bed, the chair and the table.

## A batch asks once

The requests of a whole batch are collected and merged before anything is generated. A hundred
houses ask for one table. The report gives the hits, what was generated, what stays open and what it
cost.

- A town's batch merges across every plot, the ring and the gates included. Its report gives two
  counts: how many times the plots asked, and how many requests are left once merged. A sample town
  of some thirty buildings asked several hundred times for some thirty things.
- A plot read back from its key still asks: its requests are kept with it, so the merged list is
  whole on every run.
- A plot that is refused asks for nothing. Nothing is generated for a building that will not stand.

## Establish first, in a new project

| Input                         | Default when silent                                           |
| ----------------------------- | ------------------------------------------------------------- |
| Where the library lives       | a `library/` folder beside the catalogs                       |
| Whether generation is at hand | check for the sibling skills; else gray                       |
| Budgets                       | 10 px a cm on surfaces, 5 on a piece; ask for triangle budget |
| Who may approve a new piece   | the gates alone, unless the user asks to see it               |

## Traps

- **An old way left under a common word.** A mason's method had built good bridges for weeks; the
  word `bridge` of a place's file still laid a model of the first days, and the next place that
  asked for a bridge got it. The day a way is replaced, its word is turned to the new one, or
  refused with the name of the new one. One need, one word, one way.
- **Generating for one building.** The library becomes a pile of one-offs and no two rooms match.
- **Matching by name.** `oak_table` and `table_oak` are both made. Match on kind, matter and size.
- **Registering without measuring.** The furnishing rule then lays a table through a wall.
- **A stand-in left in.** A gray part is reported until its request is answered.
- **A regional copy of a common piece.** Ask what differs. If nothing does, it is the common one.
- **A size in meters does not hold a photograph's proportions.** A settle asked 1.5 m wide and 0.5 m
  deep came back as deep as a bed. Say the proportions in words (tall and shallow, almost as tall as
  it is wide) and give each part its own measure.
- **A word of proportion must shut out its neighbor.** "As high as it is long" gave a footstool.
  "Clearly higher than it is long, a seat to sit on and no footstool" gave the stool.
- **The parts must add up to the box.** A crane asked with an arm of 70 cm and a pot of 40 cm in a
  box 75 cm deep came back 99 cm deep, as asked. Check a request against its own box before sending.
- **What spreads at the floor is the size.** A bench with a seat of 30 cm on splayed legs stood 52
  cm deep. The rule lays the outline on the floor: say where the feet stand.
- **Look at the picture before a shape is made of it.** It costs an eighth of the piece. A bench
  whose leg ends stood proud of the seat was asked again before any geometry was paid for.
- **A request's count written twice.** The resolver and the catalog must read the number of siblings
  from one place, or the library reports a kind answered that still wants a sibling.
