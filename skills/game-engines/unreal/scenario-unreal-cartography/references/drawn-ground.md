# From a drawn relief to the ground of the engine

Read this when a zone's relief is drawn by a function of its own (a form with a cause) and must
become terrain tiles without being translated into plateaus, shores and valleys first. Proven
offline on one zone of 1.4 km2 in four tiles, and by two laid tiles for the costs.

## One drawing, one ground

- The function that draws the picture gives the height at 1 m, with a margin past each tile (48 m).
  The generator takes that height as one more source and still does what it does well: ways worn and
  graded, yards, streams and banks, shore, fine relief under 2 m, masks. Nothing is drawn twice.
- Read the drawing on its own samples. A cubic read without its prefilter rounds a cleft by up to a
  meter and shuts it to a walker.
- Draw the zone in one window over all its tiles, then cut. The edges of two tiles are then equal to
  the millimeter, with nothing to weld.
- Ground kept from an older map shows its cutter if only the heights are blended. Blend the
  shorelines first (60 m), then the heights (28 m), along an edge that wanders.

## Erosion told by coarse cells

Rain over a whole world is computed by cells of 8 m or more. On the lip of a cliff one cell is a
square pit.

- Fade the erosion out within 10 to 28 m of any face steeper than 45 degrees, measured at the fine
  step.
- Bound what is taken by the softness of the rock **after** the sides have slid, not only after the
  water has cut. Otherwise the slide takes the cliff for a slope and digs behind it: 26 m deep in
  the case that taught this.
- Bring the change back to the fine grid with a smooth spline. A linear one leaves facets.
- **Hard rock that stands in softer hills is taken off before the water wears the ground, and stood
  in again after.** Worn with them, its walls are rounded into slopes one walks up.
  - What is told apart so is not held as well: the ground held for 44 m round each rock kept its
    folds, and in a country of crags that is all of it. _Gave, on the drawing alone_, on six tiles
    of one limestone country: creases from between 5,178 and 15,574 m a km2 to between 1,770 and
    5,578, for a limit of 6,500. True planes were still over their limit on three of the six, and
    none of it has been read on a generated ground.
- **A hollow made on purpose (a quarry, a swallow hole) gets its floor after the wearing**, as a
  flat under its walls. Before, it silts: about 3.7 m in two pits, and the ways to it ran in a
  trench between two raised lawns.
- Look for it on the shaded relief at full size, along the top of every cliff. The walk's check does
  not see it: such a pit can be walked out of.

## What digs for one work stops where it meets the land

A bank told as a plane has no end: it comes out again on the next plateau and bites pits from its
turf. Keep the patch that touches the work
([no steep face is seen](ground-engine.md#2-no-steep-face-of-the-ground-is-seen-and-no-edge-of-a-hole-in-it)).

## A built stair is told to the ground

Tell the map each built stair as earth just under its steps. The walk's check reads the ground:
without it, every court the stair serves counts as out of reach (one castle, two stairs).

## Hills are worn, never told by a distance

- Ground raised by the distance to the nearest road, room or stream is folded paper: a crease
  wherever two are as near, a star at each fork, a disc round each room. No smoothing mends it.
- Read the wide form only (where it is high, where it is low), hold the beds, floors and waters, and
  begin low. Then lift and cut together: stream power by drained area, soil creep, a hollow filled
  by what is washed in. Cells of 8 m, then 4, then 2; bend the ground between two passes, or its
  valleys follow the grid.
- Creep too strong for the water gives dunes, too weak gives knives: tune the two on one shaded tile
  under two lights before anything else.
- **A form never changes on a coordinate**, one form on one side of a number and another past it: it
  left a step of 10 to 100 m, dead straight. Its end is told by the place's own edge and comes in
  over a width that wanders (60 m there).
- **A form writes on its own ground alone**, never over its whole window: one that did cut a
  neighbor's crag off along a ruled line.
- **A ring told in the world's meters, drawn on a part of the grid, is placed from that part's own
  corner.** Placed from the whole's, a ledge stood 200 m north of its line, and shut a view; the
  noise beside it read right. Draw one form on the whole and on a part, and compare the two at the
  same spots.
- **Ridged noise is a knife edge in every direction, and a head told by the distance to its edge is
  a roof.** Round both: over 4 m for the noise, 7 and 14 m for the heads there. _Gave_ on one tile,
  by the noise and the straight ends alone: 19,551 m of creases a km2, then 9,901, for a limit of
  6,500. With the heads round as well the tile passes, at 4,757 read on its open turf alone: another
  measure, never set beside the first two.
- **Where small humps die beside rooms and ways, a longer swell takes over**, or bare planes are
  left. It is said place by place, and dies on the room's own floor alone, never on its whole disc.
  _Gave_, at seven places 50 to 75 m round, 28 m from crest to crest, two octaves: true planes 15.2%
  to 2.1 on one tile, 7.9 to 3.3 on another, for a limit of 6. The 13 ways back up stayed as they
  were.
- **A smooth ease round a held place makes true planes**, and so does a table's even sheet. Give
  each long slope of turf a roll of its own, spurs and hollows (5 m there), none on a way, on rock
  or on what is held. _Gave_ on one generated tile: true planes 19.6% of the slopes, then 3.0.
- Then ease the feet into the floors. Steepen the beds of rock by height, so that a scarp follows
  its hillside, and by lengths. Last come the ways' heights read from that ground and the hillside
  led to them, the neighbor's edge met in height and slope.
- Measure it: length of creases sharper over 4 m than over 24, share of slopes with no curve over 20
  m, flats whose edge fits a circle. Refuse a new tile over the limit; keep rock faces and mountains
  out of the measure.

## A shelf is not a lawn

Between two cliffs the ground reads flat from above and empty from the ground. Tilted beds give it a
grain: a low broken face (2 to 7 m), then a back that comes down gently to the next. They bend,
split, slide and die, so there is always a way round, and they fade within 26 m of a way or a room.
A walker then has something before him and something behind it.

## Judge from the ground, before any tile

A shaded map flatters a flat land: hedges, colors and names make it look rich. Draw what the
player's eye (its height is read from the game's character; 1.7 m there) sees from the places that
matter, with hedges and woods as plain heights, and look at it before the ground is made. Two faults
show there and nowhere else: every room is a flat disc from which nothing is seen, and a way that
should reveal a country arrives in the middle of a table.

- **The door between two regions opens on an edge.** Behind the pass, a short ledge, then a drop of
  30 to 50 m over 100 to 130 m, steep at the lip and hollow at the foot. The way goes down it
  aslant. The country, its landmarks and the sea are then seen in one look. Keep woods off the first
  100 m before that view and let them hang elsewhere on the edge.
- **Farmland has a relief of its own**: dry valleys that join, 15 to 30 m under the backs between
  them, and a few wooded steep hills that hide one country from the next. Under every hedge across a
  slope there is a bank of 1 to 2 m, because each field has held its own earth.
- **Judge every zone the same way, in one sitting**: six views each from the places that matter, one
  line of verdict (strong; wide by nature; empty), and only the empty ones are drawn again. Of
  twenty-two zones two asked for work, and the shaded map had named neither. A flat land that is
  meant to be flat needs things that rise from it (dunes, wooded knolls, groves on stilts), not
  hills.
- What is told on a lattice (value noise cut in levels) has square corners. Use it for a slow field,
  never for a step.

## Tiles

- One terrain tile has its own editor map. The world is made of references to these maps. Take a
  cell of the world partition that divides both the tile and the engine's terrain component (1,008
  m, 126 m), so that no cell stands astride two tiles.
- A tile's record holds the **edge** of its neighbor (its heights within reach, shared rivers,
  bounds, highest point), never the neighbor's file. A neighbor that nothing touched then answers in
  a quarter of a second without the editor, where it took more than a minute.
- **Tell the zone wide once, then draw each tile alone.** What reaches far (rain, valleys, a way's
  profile, a lake's level, means over a field) is read from the zone at 4 m; the meter is drawn in
  the tile's window, 256 m past its edge. Two windows then agree to the bit, and a room that moves
  draws one tile. A mean of the rooms' levels must not carry one room's meter across the country:
  round it, and lay the room's own floor afterwards.
- **What is closed is asked of all the tiles together.** A hollow mended tile by tile parted their
  edges by 8 m.
- **And of all the zones together.** A drawing takes what lies past its own tiles for a way out. A
  ravine cut in one zone and barred on the border by the first ground of the next was open for both
  and closed to the player. Half a hectare lay behind six meters of bar, and was walked past for a
  day. Read every tile that stands as one ground, the _generated_ one: a drawing has no grain and no
  bed yet, so its faces hold pockets nobody stands in, and hide a true one. Start from the outer
  edge of the whole, and keep each way out as data that every later drawing takes again.
- **A false alarm has the same cause.** On two zones out of three, a cove looked closed because a
  rim nobody can reach touched the edge of what was read. Widen what is read before mending.
- **A water is given by the tile that stands.** Beside it, a river's falls are read on the new
  tile's drawn ground, from its first meter, never on the wide plan's bed: the coast may have come
  nearer since.
- **The strip shared with a tile that stands already is that tile's**, given way to over some 40 m;
  never drawn twice. A zone drawn anew, all its tiles at once, borrows no edge from its own old
  ones: six then met at 0.000 m, where the old edges stood up to 52 m apart. A tile of another zone
  still lends its edge.
- **A lake is dug by one tool only.** The drawing leaves it level ground and a rim, the generator
  digs.
- **A river is not one slope.** Tell each fall where the drawing has it, clear of an edge between
  two tiles; or the whole reach is cut down to its lowest bank. A gorge never goes under the river
  it meets. Keep a river's line farther from a joined edge than the band where the two grounds are
  eased, but where it crosses.
- **A path on the track of a road is dropped there**: its cells, at another level, make battlements
  of the bank.
- **The floor a way cuts is not the track that is painted.** Told as half-widths of 9, 6.5 and 4.5
  m, roads cut trenches of 9 to 18 m through every field while the track painted in them was 2 to 3
  m: seen from above it reads as a canal. Give the cut the width of what uses it (a cart: 5 m; a
  road: 8 m), a bank that stands here and has slipped there, and a depth that changes over some 100
  m. A lane under trees wants no more than 10 m between its two lips, or the crowns never meet.
- **A room where ways are the subject keeps their depth.** Leveling every room flattens the one
  named after its lanes.
- **A sample plot joins nothing.** A rule proven on a plot is run once on two joined tiles, offline,
  before it is called done: the code of the edges had never read its new masks, and stopped every
  tile.
- What is laid over a whole tile can be laid again in a window around the change if the window has a
  margin of one and a half sampler cells and only its middle is kept. By the engine's own cells the
  pieces were not the same.
- A world made of references must keep no procedural world actor of its own. The editor makes one by
  itself, its terrain cache is empty, and in play it stands in for the tiles' own: no plant is laid
  and no message says why.

## Who lives there is not the ground

Keep people, enemies and quests in a file apart. Changing them must make no tile due. Check the
design by a table: each room, its purpose, what is there, its quest, its experience, the level
reached. Refuse two fights closer than 45 m and an enemy on ground the design calls safe.
