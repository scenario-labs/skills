# From terrain tiles to a dressed country, and how it is judged

What two zones laid one after the other taught, nine tiles of a kilometer. The ground itself:
[drawn-ground](drawn-ground.md).

## Count before the laying

- **Bare ground is counted offline, in seconds.** Three areas per tile: steep relief with no piece
  on it, smooth rock, soil where nothing grows. A fourth is easily forgotten: ground lying under the
  flat top of a rock piece, with no turf asked for that top. The count says what the layers _ask_,
  not what the engine laid: it finds the spots, the eye judges them.
- **A cliff over 25 m is never an earth bank.** A rule that keeps rock off banks (hedge banks,
  lanes) and knows no height takes the great faces too: 25 to 94 m of smooth green relief.
- **Walls that take minutes are worked out before the laying**, without the editor, or they hold it
  all that time. How a wall is planned, laid and counted: scenario-unreal-cliffs.
- Rules made in tiles: the ground must be still while they are laid. Finish the generator, then lay;
  never both.

## A smooth plate: relief or piece?

Three plates called "stretched relief" on pictures were the top or the foot of a rock piece laid on
a step far smaller than itself. Ask the engine which mesh is under the feet before correcting
anything. A block of 16 m on a step of 2 m is a slab; small ledges are laid there.

## The light is part of the ground

- **One floor of exposure for a cliff country fails twice.** High, the foot of a gorge is black;
  low, the sunlit rock burns white. Lower the floor until the shade is read, then soften the bright
  side by local exposure. The two numbers go together, and are judged on four views taken in one
  run: shade, sun, the way through, the open ground before it. Read three figures: share of the
  picture burned (under 0.5 %), median of the low half (55 to 120 of 255), share near black.
- Two countries walked in one breath take the same light numbers.
- A haze that hides a bare cliff goes when the cliff is closed, not before: it was hiding a fault.

## Did the correction reach the picture?

A second picture that shows the same fault is first a question about the pipe: which material does
this map read, was _that_ one made again? Two corrections of one ground never arrived, because the
step made the grounds of other maps; the second was tuned against a result the first had not
produced.

## A room that is right on the map and wrong in the eye

- **The view a room is named for is taken from where the player will stand still**, a fire or a
  bench, not from the best point 70 m on. Ground rising 3 m in front of the fire closes a whole
  country.
- What gives a room its meaning (a crop round scarecrows, apple trees in an orchard, shields in a
  line) is asked for by its layers. Without it the room is a lawn with a name. List it as a line of
  the room and check that something grows or stands there.
- An object to be noticed keeps the bushes at arm's length: a bare spot of its own.

## Looking at a whole country in one run

- One view a room and one a way between rooms, eyes at a player's height, all in one run: 89
  pictures for two zones. List what is strong as well as what is weak: the strong rooms say which
  rule to carry to the next country.
- **Name the cause in the data before touching a number.** Three faults out of four were one line of
  a layer, shared by thirty rooms.
- A sheet of small pictures finds a fault and never settles it: grass banks that looked like carpet
  were good grass at full size.
- Mend on one tile of each country, take the same eyes again, side by side; then lay the others
  once, with whatever else is due there.

## Edges between two countries

Heights joined to 0.00 cm are half of the work: the ground's picture and the plants still change on
the line, over its whole length. The map says who is next to whom and what may explain a sharp
border (a stream, a wall, a lip of rock). The passage itself, its width and its islands:
scenario-unreal-vegetation, page `communities`, which also answers a lawn and what thins along a
way. Stones laid like dice: its page `matter`.

**An edge has two truths: what is stored, and what stands in the engine.** Two stored grounds may
agree to 0.0 m while the level still holds one of them as it was laid days before. The new tile is
laid, no check speaks, and the void shows along its edge (seen in the engine, once). Before a
laying, ask both of every neighbor. One laid from an older ground is laid with the new tile, in one
go.

- **Each laying remembers the ground it laid**: the heights of its four edges, and a sum of the
  height map. The stored file is no witness: it is written again.
- The next laying asks before it starts, and answers each edge in three words: closed, open by so
  many meters on so many, or **not known, which counts as open**. It refuses to leave one, and names
  the tiles to add.
- _Gave_, on the case seen: open by 102.62 m at most over 904 m, where the stored grounds agreed to
  0.0. Of 15 edges between laid tiles, 7 were closed, 3 open and 5 not known. The first laying that
  writes its own edges is still to come.

## What is measured after each zone

Memory of the card at the fullest spot and at the widest view, with **what else was on the card**
written beside it: a figure capped by the budget is not a demand. Then the middle picture's time, 95
of 100, pictures over 33 ms, seconds of laying a tile, each edge. A zone added is judged by what it
costs to a player who stands in the other one.
