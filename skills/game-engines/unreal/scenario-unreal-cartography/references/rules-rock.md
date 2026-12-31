# The rules of the rock under the map: R25 to R27

What the map says of its rock, so that a wall has a reason before anybody makes it. How a wall is
cut, colored, laid and judged is not here: scenario-unreal-cliffs. What _project_ means:
[`rules.md`](rules.md).

**Status.** One project keeps these words for two sea fronts, and drew their ground from them. Its
ways back up were found by a tool for 27 zones, on paper: 206 of them. Ten were drawn and generated
in the tiles of one coast and walked there by the tool, offline; none yet in a game. The sample
carries none of this.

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
- **A hard cap parts two rooms and closes the view only when its brow is whole all round.** One
  ledge, one cleft is a stair: the whole top becomes walked ground, which must then be filled (9 ha
  for one ledge). Take the face from foot to brow in one, then ask of the top one thing: is it
  reached, or not.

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
- **A bench is asked for its own way on, never for the highest wall over it.** Who falls off it is
  asked for the _lowest_ walked ground he may have come onto it from. The highest fall is kept as a
  second number, and says one thing alone: who counts as having fallen. _Born from:_ one cliff at
  the end of a long flat, which had the whole flat asked for ground at 127 m where one walks onto it
  at 60. That zone went from 195 to 140 s at the worst.
  - _Trap:_ to take simply the lowest neighbor hides two real faults: a pit under the head of a
    slope one walks onto from below, and a shelf over a step of 7 m. Cut the bench where nobody
    climbs, and keep three small grounds as a test: the false alarm and these two.
- **Falling water takes a swimmer down, never up.** Forbid it, and people are told stuck in the
  fall. On a coarse grid (4 m) let him go straight down only: aslant, he slips between two rocks out
  of a place that holds him. _Gave:_ four spots with no way out at all became 84 s at the longest.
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

- **Drawn at 35 degrees at most, under 38 over 4 m once generated**, where the walker holds 46: the
  ground's grain must not close it.
- **Seen from where one lands**: a low in the rim, a pale beach, a green slope.
- **No even step, no two alike in sight of one another.**
- **No cause near: no passage.** The place is said, and its map is mended: a bed named, a valley led
  to the rim.
- **A long way back is first asked at the edge one falls from**, not where one lands: that ground
  may take no walkable line at all. _Born from:_ 437 late feet that came from two short edges of one
  ridge; a line of standing rock along each took them away. With one foot raised as well (next),
  that zone went from 236 s at worst to 107, nine tenths from 153 to 34, on paper.
- **The foot of a face and the stair beside it are one height.** _Born from:_ scree that lay 40 m
  under the stair it touched, so that one walked down and round to reach it. Led up to it, 158 s
  became 107, on paper.
- **A gorge one leaves too slowly may be the water's own trench.** Read the river's section before a
  way is asked for ([W16](rules-water.md#steps-where-the-bank-asks)). _Gave_, on one generated tile:
  133 s to 60 by the brook's steps alone, and the gully already asked for there was then walked as
  it stood.
- **A dry bed that reaches the sea is sawn down to it.** The water that cut the bed cut its mouth
  too, and a swimmer sees where to go. _Gave_, with the form drawn round three such mouths: longest
  swim 98 s to 86, nine tenths back up 82 s to 56.
- **A long shore of cliffs is given a low landing as well as such a bed.** _Gave_, with a whole new
  form: longest swim 248 s to 70, nine tenths back up 78 s to 38.
- **An author who asks for one asks for it across the face** (a gully, a cove) where the cause
  allows. One along the face (a bench, a ledge) follows its bed, and may slide away from the place
  that needs it when the ground is drawn again.
- **It is placed again at each drawing.** A view or a group of enemies set beside one is looked at
  again after every change of the ground.
- **Before a wall is set on a border, read what the neighbor's ground does behind it.** If it
  already falls to that border, the wall leaves a closed trench between the two. Open the border,
  and lead the floor to the foot of the neighbor's slope. _Born from:_ a wall set before the foot of
  a neighbor's slope, and a trench nobody climbed out of. With that border open, in a form drawn
  again whole: back up in 108 s at worst, on paper.
- The author may ask for one, move one or refuse one, each with its reason. The rule fills the rest.
- **One asked for that cannot be drawn is written as refused, with why, and breaks its own region in
  words.** It never stops the others from being made, and a file that does not say what was refused
  is no pass. An ask goes to the nearest rim walked within reach (140 m there): say both the place
  asked for and the place refused.
- **A hole against the edge of a place is mended in the relief, never by a way added there**: the
  way would cut the place. One asked for so was refused, and one mass put back in the form cured it.

**How it is drawn at a meter.** The map gives the line; the drawing makes it true to the ground it
finds.

1. **Told before the beds, cut again after.** A broad passage is one of the valleys the rock is
   drawn round. Then every floor is cut once more in the finished drawing, before hollows are looked
   for and faces are read. _Reason:_ told only before, the beds roughen it; cut last of all, the
   rock does not know it. Faces are read from the slope, so the rock stops at its sides by itself.
2. **Both ends are led on**: the foot to the water or to walked ground, the head to the table.
   _Reason:_ the foot of a coarse map may stand on a bench over the sea, which no swimmer climbs.
3. **A path along a face goes to the face as drawn**, which the coarse map had meters away. Else it
   is a trench on one hand and a rampart on the other. Its head and the plateau are one walked
   ground, asked on the generated ground: on the coarse map one ended on a bench 6 m under the
   plateau and counted as joined. Where there is a choice, a way that rises straight to the edge (a
   gully, a fallen face) joins by its own form.
4. **Its sides are the country's rock**: scree at the foot, then beds and joints. Parallel steps of
   one height read as a cake.
5. **Its floor is a way for every later step**: one mask, one corridor. Else the dressing lays rock
   and thicket on it. Over three floors, the way's mask went from 0 to 1, the rock's from 0.09 to
   0.37 down to 0.
6. **It is wider than the walker asks**: with a sample a meter, 2.2 m on each side of its line, 2.7
   m between two walls (_project_). Sampling takes half a meter of each edge, and a slope is read a
   meter to each side.
7. **It leaves another way level**, at that way's height, for as far as that way is trodden flat (5
   m there). Then it climbs, and runs on farther to make up the height.
8. **It is checked on the generated ground, never on the drawing alone**: walked end to end, its
   slope over 4 m, its foot on water or walked ground. Two narrow paths were walked as drawn and
   shut once generated; after 6 and 7 they hold, at 24 and 34 degrees. The ten of that coast: 24 to
   35 degrees, all walked.
9. **At the edge of the tiles**, a foot whose way out leaves the last tile is counted apart and
   said, then judged with the tiles beside. A narrow strip of tiles alone excuses too many. What is
   taken from a neighbor goes in before the passages are cut, and the window's edge counts as a way
   out: else an open valley is filled as a hollow (18,503 m2 there). Whether it is open is then
   asked of all the zones together ([`drawn-ground.md`](drawn-ground.md)).
10. **Two that overlap give one ground, whatever order the file has.** Each is known by what it does
    to the _bare_ ground; the deepest cut and the highest fill are kept, and no passage's side
    covers another's floor. Take them in an order the world gives (from the west, then from the
    south).
    - Its _line_, though, reads the ground with those before it in. Read on the bare ground, two
      paths on one face shut each other.
    - Two that cannot both stand: the first in that order is made, the other is refused in words and
      breaks its region. The place decides there, not the cause: an author who wants the other moves
      one.
11. **The points the ground was cut by are stored, every one, to the centimeter.** One point in
    three, to the decimeter, drew another ground at a cliff's edge, up to 98.91 m apart; 0.0000
    since.
12. **No passage moves the ground a building stands on**, nor 8 m round it (_project_). One that
    cannot be made beside it is refused in words.
13. **A zone whose ground stands keeps the passages it was drawn with.** They are laid first, as
    stored, before those of 10, and never moved for a neighbor's new one. Three asked by one zone
    had changed four of its neighbor's and moved its drawn ground by up to 53 m; not a cell since.
    - They stand all together or not at all. They are thought again when the zone itself asks for
      one more, or when the ground has left one: its foot over 15 m from the ground, or its head
      over 7 (_project_).
    - A passage does not outlive its ground: the tool sees to that. That it does not outlive its
      _reason_ (a quay or a way taken off the map, the ground unmoved) is the author's to see to: no
      check finds it.
14. **A sheer face is one surface measured from the line of its rim.** Told by steps taken cell by
    cell, on posts a meter apart, it comes out as thin upright fins. Softer flutes stay on a sheer
    drop at that step (seen on an offline elevation alone).

_What it gave:_ on four generated tiles the slowest way back went from 236 s and more to between 60
and 105 s, inside the 120. Nine tenths of the feet: 39 to 77 s, one tile of four still over the 60.
The swim, from 163 s and more to between 40 and 130 s: two tiles still over the 90, for want of a
passage on the map.

_Where it stands on paper:_ spots past 120 s went from 23 to 10% on the paper map. Coasts nearly
hold. Mountains do not: their beds, dip and joints were not written, so the tool found no cause for
124 walls. Two zones of 27 pass whole.

## What goes to the wall's maker, and what comes back

- **Goes**: the ground as generated, the rock's name, the lie of its beds and joints, the waters,
  the forms asked with their cause, the passages.
- **Comes back**: the forms refused, with what they lack; and the ground that must go down under a
  body of rock cut for its place. That lowering is data the drawing takes each time, never a cut by
  hand.
- After the laying, the ways back up are walked again: a piece set across a gully closes it.
