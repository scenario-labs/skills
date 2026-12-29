# Growing a map

A world is never finished at once: a region is added, another is remade, and what players and other
work already stand on must not move. Three rules carry it ([G1 to G3](rules-places.md#growing)),
each with its reason and its proof here.

## A region has a state

Written in the brief, one a region:

| State           | What it means                                                                        | What may move                                                                      |
| --------------- | ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------- |
| `draft`         | broad shapes and a mood; nothing is built from it                                    | every meter                                                                        |
| `proposal`      | a region remade on paper, shown beside the one that stands                           | every meter; the one that stands does not                                          |
| `in_use`        | other work rests on it: a neighbor laid against it, places designed, a story written | nothing of its ground; its names may gain a language                               |
| `in_production` | built in the game                                                                    | nothing; and what is built is read back from the game ([`rules.md`](rules.md), M6) |

A command lists the regions with their states and what each is held to. A state changes by an edit
of the brief, on the word of whoever directs the project, never by an agent's own choice.

## G1. A region in use or in production is frozen

_Reason:_ a neighbor's border, a town's plot, a quest's place and a player's memory of the land all
rest on its ground. A method that lets a region drift when another is added makes every region a
draft for ever.

**Freezing** writes one file beside the region's data (`frozen.json`,
[the sample's](../assets/sample/world/terrace_coast/frozen.json)):

- `files`: the sum of each file the region is held to, its line ends read as one kind (a checkout
  may write them the other way: a region is no less frozen for it) (its frame, its ground, what
  stands on it; its names are left out: a name is no part of a ground, and a language may be added);
- `ground`: its land and its heights as the model gives them, at 4 m a cell, heights to the
  decimeter: one sum of each, and their sums by tiles of 128 m, which say **where** a ground moved;
- `world`: the world it was frozen in.

Freezing is refused for a draft or a proposal, and for a region frozen already. Unfreezing is
removing the file, on the word of whoever directs the project; nothing else undoes it.

**The check, at every run:** every region in use or in production is frozen, and no other is; each
frozen file is the same to the byte; each frozen ground is the same cell for cell. Two proofs,
because they catch different things: the files catch an edit of the region; the ground catches
everything else that reaches it (a neighbor, what the regions share, the model's own code).

```
terrace_coast: frozen (in_use): 3 files the same to the byte; its land and its heights the same (64340 cells of land at 4 m)
terrace_coast is frozen and its ground has moved: 64340 cells of land then, 64297 now; 2 tiles of 128 m differ, near [1284, 916], [1284, 788]
```

(The second line is the form of the fault, with numbers of an example.)

## G2. A new or remade region takes its borders from its frozen neighbors

_Reason:_ the alternative is to move the old region to fit the new one, which G1 forbids.

How, in the order of the work:

1. **Where it may stand.** On an edge of mist (a ground that waits, said so by the world's
   closures), through a gate of a mountain, or as an island. Never on a coast that exists: a shore a
   player has seen stays a shore (C6).
2. **Its outline is drawn over the frozen neighbor's edge.** Where two outlines overlap, the ground
   has one owner: the frozen region, whatever the order (C4). The new region takes what is left, and
   the line where its ground starts is the land border. It is never straight, because the frozen
   region's edge is not.
3. **Its relief starts from the neighbor's heights.** The new region carries the neighbor's ground
   on to the border: a block that says where it comes from (`from`), at the height the neighbor has
   there. The junction's check holds the two grounds within 4 m along nine tenths of the border
   (C5); the layer of the borders gives the heights point by point ([`layers.md`](layers.md)).
4. **The way through** is written once, in what the regions share: a short line from the frozen
   region's ground to the new one's. The frozen region's own ways are not edited to reach it: the
   way through starts where one of them already ends, or the new region's way does the walking.
5. **The bank of mist keeps its entry** in `closure.fog`, at the same point and spread: only its
   `toward` changes, as in the sample. The new region is drawn over it, and what it does not take
   still waits. With the entry removed, the frozen region's edge can turn into a shore, which moves
   its ground.
6. **The brief says the border on both sides.** The frozen region's entry in the brief gains the new
   border (the brief is not a frozen file: it is what is asked of the world). Its data does not
   change.
7. **The check** proves all of it: the frozen region the same, the junction, the way in.

**Remaking a region** that is in use is done beside it, never in place: a second world that says
only what is its own (the regions remade, as `proposal`) and takes every other region from the
reference world (`as_in`). Both are checked and drawn; a person compares the two pictures. On the
first project two regions were remade this way and judged beside the built ones. _Not run anywhere:_
the day a proposal is accepted (its files take the region's place, the old ones are removed, the
game's side is laid again from them).

## The proof, on the sample

Run from nothing, stage by stage, twice. The sample of [`../assets/sample/`](../assets/sample/)
ships the last stage; `brief_one_region.json` is the brief of the first:

| Step                                                                                              | Result                                                                                                                                     |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| A world of one region (`brief_one_region.json`), a coast in terraces of about 1 km2               | brief 0 fault; check 0 fault; 1.0% of its ground in a large flat zone; 4 blocks at 3 heights                                               |
| Its pictures in two languages, its layers at 4 m                                                  | thirteen layers, 91 KB                                                                                                                     |
| Its state set to `in_use`, then frozen                                                            | 3 files, 64,340 cells of land                                                                                                              |
| A second region added to the brief and laid against its east edge, on the bank of mist (`world/`) | brief 0 fault; check 0 fault                                                                                                               |
| The frozen check                                                                                  | 3 files the same to the byte; its land and its heights the same                                                                            |
| The junction                                                                                      | a land border of 378 m; the two grounds 0.0 m apart in the middle, 20.0 m at the most (at the shore, where each comes down in its own way) |
| The first region's own land, on its picture's ground at a meter a pixel                           | the same 1,025,269 pixels                                                                                                                  |
| The first region's picture                                                                        | 751 pixels differ on its own land, all along the new border (the painter blends two grounds there): a picture is not frozen, a ground is   |
| The first region's layers, exported again                                                         | the same to the byte, but `borders.json`, `ways.json` and the manifest: a border and a way through appeared                                |

The same proof on the first project's tools: after the tool was rewritten to take any number of
regions from a brief, every picture of its five regions and of its two remade ones was the same file
to the byte as before.

## What is not proven

- **A frozen ground is recomputed, not kept.** The check compares what the model gives today with
  the sums taken the day of the freeze. An edit of the model's code that moves a frozen region's
  ground is caught, and then has to be made not to reach it. A frozen region whose ground is kept as
  its own layers, read back by the model instead of computed, would make that impossible instead of
  caught: not built.
- **A frozen region's edge depends on what lies beside it.** Its low ground comes down to the sea in
  its own way (R11); a ground that waits under mist is land, not sea. The sample's second region
  stands exactly where the bank of mist stood, so the first region's edge did not change. A new land
  that reaches past the mist onto a frozen region's shore would lower or raise that shore: the
  frozen check would refuse it, and the method has no answer but C6 (never on an existing coast).
- **A region in production** is held on its files alone on the first project: its ground is the
  built game's, and the game's own proofs hold it.
- **Two regions drawn in one folder** (built together) are frozen together.
- **More than two regions** added one after the other onto frozen neighbors: the sample stops at
  two; the first project laid five as drafts, none frozen but the built one.

## G3. Everything the game places is placed by an id of the map's data

Never by a coordinate written elsewhere.

_Reason:_ it is what lets a layout be remade without remaking the game. A quest, a spawn, a
building, a resource node that names `<region>/<id>` follows its place when the place moves; one
that carries its own coordinates stays where the place was. And it is what lets a check say "this
thing stands where the map says": two lists of coordinates can only be compared by guesswork.

What it asks of the map:

- **an id on everything**: a town, a place a region must hold, every point of interest, every way,
  every way through, every resource corner, every zone, every block of the relief;
- **an id never changes meaning**: a place renamed keeps its id; a place removed takes its id with
  it, and the id is not given to another thing;
- **the id is given when the thing is written**, not at the hand-over (a sign without an id is
  listed by the export as missing: none may be left when a region goes into use).

What it asks of the game `[stage 2, not built]`: its data names ids; one reader turns an id into a
point, a box or a line from the layers; a check lists every id the game names that the map does not
hold, and every coordinate written in the game's data beside an id.

_Where the first project stands:_ its built region predates the rule: its things are placed by the
game's own files, and the map reads them back (M6). The rule is held for what is laid from now on.
