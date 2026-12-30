# The rules of the rock under the map: R25 to R27

What the map says of its rock, so that a wall has a reason before anybody makes it. How a wall is
cut, colored, laid and judged is not here: scenario-unreal-cliffs. What _project_ means:
[`rules.md`](rules.md).

**Status.** One project keeps these words for two sea fronts, and drew their ground from them. Its
ways back up were found by a tool for 27 zones, on paper: 206 of them, none yet walked in a game.
The sample carries none of this.

## The line of the work

One owner a step. Each hands its answer to the next, and a missing cause goes back to the first.

| Step                                                            | Owner                              |
| --------------------------------------------------------------- | ---------------------------------- |
| The causes: rock, lie of its beds, water, narrows, ways back up | this skill                         |
| Which forms those causes allow, how large, where they end       | scenario-unreal-cliffs, its reader |
| The rock's file, the mass, the cutting, the laying              | scenario-unreal-cliffs             |
| What the rock gives a place                                     | scenario-unreal-sites              |

## R25. The map carries its rock

**Every wall of the map stands in a named rock, and the map says how that rock lies.** _Reason:_ a
wall whose rock is chosen after its outline has beds that fit neither its ledges nor its neighbor.

| The map says              | As                                                        | Because                                                                           |
| ------------------------- | --------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Which rock where          | a name a country                                          | two walls of one country break alike; a change of rock is a border, with its line |
| How the beds lie          | dip, the bearing it falls to, the height of the weak ones | ledges, springs and benches run on them, across the whole country                 |
| How the joints run        | the headings of the sets                                  | a shore, a gully and a cave follow them                                           |
| Where the sea bites       | the shore, its open sides, its calm ones                  | a notch needs open water                                                          |
| Where a river bites       | its line, width and level                                 | the outer bank of a bend is undercut                                              |
| Where the rain leaves     | the lows of each rim, what drains to them                 | a gully or a valley starts there                                                  |
| Where high ground narrows | the outline of the table                                  | an arch or a stack needs a blade                                                  |

- **What the beds are is said once, in the rock's own file**: their order, their thickness, which
  are weak, the angle between two sets of joints. The map gives their place and their lean, never a
  second list of thicknesses. _Born from:_ a map and a wall that each had its ladder of beds. Four
  weak beds in five stood more than 1.5 m apart.
- **A ledge of the ground runs on a weak bed**, at the bed's height and with its dip. Between two
  ledges the wall is one face (R13).
- **The bed goes on across a valley**: both banks show it at one height, less the dip.
- **Uneven, as R24 asks**: weak beds are never at even steps.

As one project writes it, for a front in level beds (meters of the world; the dip is a rise over a
run):

```json
{
  "bedding": {
    "levels": [7, 19, 31, 46, 61],
    "dip": 0.016,
    "turn": 70,
    "at": [1000, 3500],
    "ledge_m": 5.5
  },
  "joints": { "butt": [74, 8], "joint": [17, 1.9], "turn": 24 },
  "calm": [[968, 2944, 34]]
}
```

**`turn` is two things here.** In `bedding` it is the bearing the beds _rise_ toward (0 north, 90
east), so they fall to the opposite one; `dip` is that rise a meter, `levels` the tops of the weak
beds where `at`, `[east, north]`, is: say it. In `joints` it is a set's way in degrees from east
toward north, no bearing. The reader of scenario-unreal-cliffs takes them so.

`joints` gives each set the size of its blocks and how far they step; `calm` is a disc where the
rock breaks little. The words are that project's: yours may differ, what they say may not.

## R26. A form of rock is on the map only with its cause

**No cove, stack, arch, cave, fallen wall or gully is drawn because the place wants one.** The entry
carries a `cause`, and the cause can be seen on the map itself. _Reason:_ a form with no cause is
known at once as put down. _Born from:_ a coast where brows were dealt by chance, one each 45 m, and
refused whole.

What the map draws, and what it must show first:

- **A cove**: a soft bed or crossed joints on an open shore, with a head left on each side.
- **A stack**: in line with a head, of its beds, no higher than it.
- **An arch**: a narrow between two waters, or a neck between two bends. The map marks the line and
  the cause; its ground stays whole until the arch is made.
- **A fallen wall**: a head in the open sea, or the outer bank of a bend. The map draws the slope of
  the heap.
- **A dry valley, a gully**: the rain of the ground above it.

A height map holds no overhang. So a notch, a brow or an alcove is never drawn: the reader of
scenario-unreal-cliffs finds them in what the map shows, and that skill holds the bounds of each
form.

**When a place wishes for a form**, a shelter, a way through, an end seen from afar, there are three
answers, in this order. Take the nearest ground that gives it. Move the river or the headland, so
that the cause is true, and draw again. Or do without.

_Check:_ on the generated ground the reader lists the places with a cause. A form of the map it
refuses is a fault of the map. It says what is lacking.

## R27. Who falls climbs back

**A wall of more than 8 m (_project_) one can fall from has a way back up, and the map gives it.**
_Reason:_ a pocket (R14) counts the sea as a way out, and nobody had asked how far one swims. On
that project a fall in the sea cost four minutes at the middle of one coast, nine at the worst.

- **The bounds** (_project_, set by its author from a wish, not measured on a true game): the ground
  one fell from is regained in 120 s at most, and in 60 s from nine tenths of the feet. From the
  water, a shore that leads up is 90 s of swimming away at most.
- **What is counted.** A walker is let fall from every walked ground over a wall of more than 8 m.
  Where he comes to rest is a _foot_; from a bench he may fall again. From each foot, count the time
  to walked ground about as high as what he left. There: 7 m/s on foot, 3 m/s swimming, 46 degrees
  at most.
- **What is not timed**: a fall of 8 m or less. R14 alone holds it: there is a way out, however
  long. A project whose lower walls send a player far round lowers the 8 m.
- **What asks for nothing**: a stack, an isle, a summit no way reaches. Nobody falls from it.
- **What it cannot see**: woods, houses, enemies, a wound.

**When it is made.** After the relief and the waters, before any ground is drawn. Each wall is read;
where the way back is too long, a passage is given where the strongest cause lies. It is kept as
data: kind, cause, line from the foot up, width. The drawing then makes the rock round it. A passage
cut afterwards in a finished ground is lost at the next drawing.

| Passage                              | Its cause, read on the map                                             |
| ------------------------------------ | ---------------------------------------------------------------------- |
| Valley cut short by the sea, torrent | a stream or a dry valley reaches the rim, or the rain of four hectares |
| Gully; couloir on a mountain         | the rain of half a hectare to four                                     |
| Cove with its beach                  | the sea has eaten in between two heads                                 |
| Heap of a fallen wall                | a head in the open sea, the outer bank of a bend                       |
| Bench                                | the dip brings a weak bed down to the water                            |
| Ledge; shoulder where ice has been   | the wall leans back here and stands sheer on both hands                |
| Col                                  | the lowest sill of a crest                                             |
| Path cut by people                   | a place that needs what lies below: a quay, a quarry, a spring         |

- **Drawn under 38 degrees**, where the walker holds 46: the ground's grain must not close it.
- **Seen from where one lands**: a low in the rim, a pale beach, a green slope.
- **No even step, no two alike in sight of one another.**
- **No cause near: no passage.** The place is said, and its map is mended: a bed named, a valley led
  to the rim.
- The author may ask for one, move one or refuse one, each with its reason. The rule fills the rest.

_Where it stands:_ spots past 120 s went from 23 to 10% on the paper map. Coasts nearly hold.
Mountains do not: their beds, dip and joints were not written, so the tool found no cause for 124
walls. Two zones of 27 pass whole.

## What goes to the wall's maker, and what comes back

- **Goes**: the ground as generated, the rock's name, the lie of its beds and joints, the waters,
  the forms asked with their cause, the passages.
- **Comes back**: the forms refused, with what they lack; and the ground that must go down under a
  body of rock cut for its place. That lowering is data the drawing takes each time, never a cut by
  hand.
- After the laying, the ways back up are walked again: a piece set across a gully closes it.
