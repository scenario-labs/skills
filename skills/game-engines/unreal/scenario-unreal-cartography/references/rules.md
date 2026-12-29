# The rules

Every rule the method's first project found, each stated once with its reason and, after _Born
from_, the fault that gave it: what a person saw on a picture or met on the ground, or what a check
measured. No rule here was invented beyond them. Where a rule is missing it is listed under open
questions. Numbers marked _project_ are that project's: a brief or your project's own rules give
yours, the skill does not.

Which check holds a rule: [`checks.md`](checks.md). The keys named in `code` are those of the
sample's data ([`../assets/sample/`](../assets/sample/)).

Read the section that covers the decision. This sheet holds [method](#method), [relief](#relief) as
a whole and [heights](#heights) (M, R1 to R12, H). [Landforms](rules-forms.md) one by one (tall
walls, pockets, massifs, shelves, faults) are R13 to R24. [The rock](rules-rock.md), its forms and
the ways back up are R25 to R27. See [water](rules-water.md#water) and
[coast and borders](rules-water.md#coast-and-borders) for W and C. Use
[places](rules-places.md#places), [views](rules-places.md#what-a-player-sees),
[pictures](rules-places.md#pictures) and [growth](rules-places.md#growing) for P, S, I and G.
[Open questions](rules-places.md#rules-that-are-missing) are for whoever directs your project.

## Method

**M1. The map is data, never a picture.** A picture is drawn from files and never read back; an
image model decides nothing. _Reason:_ asked to add an area to a painted map, a model reinvents the
whole map, and a picture says nothing to whoever builds the terrain.

**M2. Everything is anchored in the world's meters and seeded by region.** Every noise is read at
world positions. A region draws the same whatever the frame, the scale and its neighbors. _Reason:_
a shore must be the same on the region's own picture, on a neighbor's and on the world's; and the
cost of one region must not grow with the number of regions.

**M3. A draft is broad shapes and a mood.** Every meter of it is retouched at the region's own pass,
and nothing is built from a draft. What it fixes is what a neighbor needs: which water or which
ground a region ends on, on each side. _Born from:_ regions built one at a time ended on temporary
borders, because the next ones did not exist yet.

**M4. A rule is measured; the number is a floor, never the judge.** _Born from:_ a relief of mounds
measured 1.1% of flat ground against 3.0% for the relief that replaced it: lower, and wrong. The
picture, then the region walked at the player's height, judge.

**M5. A reason for every landform and every place**, written in the region's sheet. A thing with no
reason is removed. _Born from:_ reliefs that a viewer saw as added, in places that looked random.

**M6. One rule for where a built thing stands: the game's.** Once a region is built, the map reads
what stands from the game and calls the game's own check; a margin used to draw points not built yet
is never kept as a second rule, and a plan's layer is removed the day its last thing is built. _Born
from:_ a plan kept beside the game drew groups where none stood, and two rules contradicted each
other on seven of them.

**M7. A rebuild costs what the change is worth.** A region's ground is kept under a key of what it
is made from; names, signs, the legend and a language are laid over it. Tune one region at a coarse
scale; draw the world once.

**M8. A fault has a mend the tool computes; nobody corrects a region by hand.** When a check finds a
fault whose answer can be measured (a river's head with no cause, a settlement on ground that does
not hold it, a hollow no walker leaves), a command of the tool computes the answer by one rule, the
same for every region, and writes it beside the map's data, in a file the tool owns and every reader
lays. The map's own files stay what their author composed; the computed part is made again by the
same command whenever the relief changes, and a computed answer made for data that have since moved
is laid nowhere and said by the check. A fault with no answer the tool can compute stays said: it is
never dressed. _Born from:_ nine river heads moved by typed coordinates and two settlements by typed
offsets, each right on the day and each stale at the next change of the relief. A shape is decided
by data and by the method, or the next change loses it. Run on the same maps, the tool gave eleven
heads and three sites in seconds, none typed ([`checks.md`](checks.md), "What the tool mends").

**M9. A change of a map goes through one door.** One command follows any change of a map's data: the
mends, the check in every world that holds the map, its picture in each language, its layers, the
picture of each world that holds it. It makes only what is stale, each part in a process of its own,
says what each cost, and writes beside the data from which data each part was made. A second command
says in a second what was left behind, and fails: it is what a commit runs. A check that does not
hold stops the map there: nothing is drawn from a map with a fault. The sheet is a writer's work:
the door holds it stale until it has been read against the check's lines. A change of one region
costs that region and the worlds' pictures. _Born from:_ three pieces of work that changed maps'
data, each with its own trial, and left the pictures, the sheets and the layers of the day before:
whoever asked for the world's map next was shown an old one.

## Relief

**R1. Relief is the land's structure: levels, not bumps.** The model has no key for a hill, a cone,
a ridge or a bank beside a river. _Born from:_ a first relief made of primitives that each push the
ground up from under it. They read as lumps under the earth, where plateaus of different heights
were wanted.

**R2. One reason for the whole region**, said in a few sentences before any outline: a raised reef
cut into blocks by its channels; a tableland in steps with the tables its scarps left; lava sheets
broken by faults; a coast cut in terraces under one hard bed. It gives the levels and why each
stands where it does. A marsh too has a reason, or its relief does not look natural.

**R3. A plateau is an outline and a height.** Its top is nearly flat and walked on (it rolls by 2
m). Its edge is a rock face of one width whatever its height (8 m of run). Its outline is written as
a polygon with straight sides and corners, because rock breaks along its cracks; the model adds
lobes, teeth, and gullies square to the edge. The higher of two wins: a table stands on a bench. A
sunk one lowers the ground: a basin, a pit.

**R4. The levels of a region have different heights, and each plateau's height has its stated
cause.** The cause is a field of the plateau's data (`cause`): which bed, which fault's throw, which
terrace of which river or sea level, which flow. The same cause explains the neighbors: two blocks
of one bed share its height; a fault's throw is the same all along the fault; a tilted block follows
the bed's dip. _Born from:_ a marsh whose blocks nearly all stood at 20 m and a tableland whose
valley floors all stood at 72 m. A geological cause for each height both cures the likeness and
helps the making. The check refuses a region whose blocks nearly all share one height, and lists a
level with no cause.

**R5. Heights come in families, never as noise.** Fifteen tops at fifteen unrelated heights gave no
level to the eye. What groups heights is their cause: the remnants of one bed read as one level, and
the steps between beds, throws and terraces give the variety. R4 and R5 hold together: different
heights, each family one cause.

**R6. Bold: high zones.** Each region has several tables that stand as high over their ground as its
reason allows. The reference of the kind, as measured: 300 m by 195 m, 32 m over its ground, walled
all round by a face that rises in 6 m of run (as built; the model's default is 8), its outline
ragged by 7 m at a wavelength of 55 m, one breach, a ramp 112 m long at 10 to 18 degrees. _Born
from:_ maps judged timid as a whole, with no high zone that gives relief. What made a model timid,
found and removed: heights blended from points (two levels 30 m apart gave a slope of a few degrees:
the blend now carries the low ground alone); a table that spent half its radius on its slope and
multiplied its top by a noise (a dome); heights of 10 to 30 m where 20 to 125 m were meant; a roll
that was the main relief of a plain; a shore ramp that pulled every height near a coast down to the
sea; a low and a high ground painted one color.

**R7. Every plateau is climbed, and the way up is seen.** A ramp where a way crosses its edge (cut
along the way's own line), the breaches of its data, its gullies, or a side where it meets the
ground. A rock no way climbs says so in its data. Never a closed ring, never an invisible wall.

**R8. Sheer sides and gentle sides.** A plateau is not reached by a passage alone: a tilted block
(`low_m`, `dips_to`) is a slab, sheer where it stands over the ground and with no face along the
whole side where its plane goes under the ground it stands on. Give it a low height under that
ground, or it touches it at one corner. A sheer ring all round is the exception: a town's table, a
wall that closes a region, a camp to take, a sea stack. _Born from:_ plateaus that could all be
entered by one passage alone. Two limits, measured: a slope under 0.04 reads as level ground in the
open-ground measure, and a gentle side widens the flat zone of the ground it comes down to (one
bench, tilted, took its region from 1.5% to 8.1%: it stayed a bench).

**R9. Summits are massifs, where the region has a reason for them**: a summit with its foot, its
spurs and its gullies, in steps when its rock is bedded. Never a cone on a plain.

**R10. No large flat zone.** A player must have planes before him and zones that cut the view. From
every standing point, at eye height, along 16 directions: the stretch of land seen before the view
is cut by the ground, by a change of level of more than 8 m, or by the land's end. A point lies in a
large flat zone when half its directions are open over 200 m; 5% of a region's points at most may
([`checks.md`](checks.md), "Open ground"). A top of a few hundred meters is wanted and passes; an
unbroken plain fails. Where the ground is too open it is cut by a channel or a table stands on it,
for the reason the region gives; never a mound. _Born from:_ regions walked as one large flat, with
nothing to cut the view.

**R11. The low ground comes down to the sea in its own way; what stands over it ends in a cliff.** A
shore width in the data (15 m: a cliff; 70 m: mud and sandbanks) lowers the low ground alone. An
island of sand keeps its cap; an island of rock is a plateau.

**R12. A plateau is laid after the lower ones it stands on**, and 40 m from a town's plot. A ramp is
as long as the drop it finds when its block is laid: a table laid before its bench gets a ramp cut
for the whole drop, and the road is left at twice its slope. A plateau that overlaps a plot's corner
lifts the plot. And the leveling of a town's plot acts on the level the town stands on, alone:
reaching past its block's edge, it lifted the channel under the face, and the river there climbed
1.8 m.

**R13 to R24**, the landforms one by one: [`rules-forms.md`](rules-forms.md).

## Heights

**H1. Every height is written once, in meters above the sea, in the region's data.** The sea is 0.
Nothing is typed on a picture: spot heights are read from the model.

**H2. A picture says the heights twice: by a number and by a tone.** A small spot height on every
level (each block's top, two on a tilted one, each stretch of low ground, each lake, each summit,
each town's plot); and one painter's rule for every region: the higher, the lighter; a rock face is
a dark band with its cast shadow; a shade lies at the foot of every drop, on its low side; a gentle
side has no face, so its tone fades. _Born from:_ viewers who could not tell a higher plateau from a
lower one; the small numbers serve whoever builds it as well.

**H3. The heights hold together.** A river never climbs; a lake is level; where a face is drawn the
ground drops; a town's plot is level; two regions that touch meet at one height; no land lies under
the sea. Each has its number in [`checks.md`](checks.md). The first run of these checks on five
regions found paths drawn straight up a summit, a border 49 m apart in the middle, and a torrent
that dug under the lake it fed.

**H4. Any slope may exist where it has a reason.** The numbers a way is held to are what a way of
each kind is drawn at (a road gentler than a path: 0.45 and 0.70 over 40 m of its course,
_project_), never a prohibition of steep ground. A player may leave the way and climb. _Born from:_
a tester who found the path good, then left it and climbed the mountain's side to go faster: any
slope may exist as long as it makes sense where it is.
