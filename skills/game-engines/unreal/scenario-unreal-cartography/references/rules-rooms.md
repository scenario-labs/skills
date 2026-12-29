# Rooms, sight, ways and density (N1 to N9)

How a large world is composed so that it is neither a field with hills on it nor empty between its
places. Relief says how the land is made ([`rules.md`](rules.md)); this page says how it is lived
in.

**Where it comes from, and how far to trust it.** Measured on the ground of a shipped open world of
about 77 km2 of land known for its exploration, read as kinds of ground at 4 m: principles and
ratios, never its shapes. The meaning of three kinds (rock nobody crosses, water, ways) was deduced
from the picture, and sight was measured flat, stopped by rock alone, so real sight is shorter.
`[drawn, not walked]`: one world of about 80 km2 of land has been drawn whole with these rules and
read by the check below; none has been walked. Treat each number as a starting point, then walk.

| Measured there                                    | Value                                                                                       |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Land nobody crosses (rock, steep)                 | 32%                                                                                         |
| Rock masses                                       | 24 a km2, of which 3.6 over 1 ha; the few over 10 ha hold 57% of the rock                   |
| Open ground to the nearest rock                   | half within 40 m, nine tenths within 152 m                                                  |
| Open ground to the nearest way                    | half within 56 m, nine tenths within 208 m                                                  |
| Rooms, when a neck under 40 m is taken for a door | 5.5 a km2; 30% of the ground lies in rooms under 25 ha, the rest runs on into larger spaces |
| Sight from open ground, to rock                   | median 148 m in any direction, yet the longest view from the same point is 892 m            |
| Cells of 128 m with a way                         | 63%                                                                                         |
| Kinds of ground in a cell of 128 m                | 4                                                                                           |
| Built things kept as far copies                   | in most cells of 128 m inland (the cell is deduced)                                         |

**N1. The unit of a map is the room.** A room is open ground of 150 to 500 m held by rock, height,
water or wood, with one to three doors. Rooms make a domain (3 to 6, one mood, one people or one
use), domains make a region. Draw the rooms before the ways and the places. _Reason:_ a player
remembers rooms and doors, not coordinates; a door hides the next thing, and that is exploration.

**N2. Closed on most sides, open on one.** From a standing point most directions stop within 150 m,
and one runs far, onto something worth going to. Not every room is shut: a third of the ground in
small rooms is enough, between larger spaces that are cut, never bare. _Reason:_ all closed is a
maze, all open is a plain; the pair of the two gives both intimacy and grandeur.

**N3. Few great masses, many small ones.** The masses over 10 ha part domains and are gone round;
the crags under 1 ha, in number, cut the view and make a fight's cover. Each follows the region's
one reason (R2). Between regions the mass is a range or an arm of the sea, crossed at a few doors,
each a moment of its own. _Reason:_ large masses alone leave wide floors between them.

**N3b. The frame is measured before the rooms are drawn.** Ranges fill whatever the regions leave,
and nobody asks how much that is. In the first whole drawing they took 39% of the land, one mass 2.2
km deep in the very middle, round the landmark every region looked at. Bound them first: land that
is range alone, a fifth at most; no point of it over 600 m from walked ground. Past the bound, the
answer is a region in the hollow, an arm of the sea, or a smaller world, never a longer list of
rooms elsewhere. **A central landmark is walked round**: its foot is inhabited on each side, with
one mood a side, and only its summit stays shut. _Reason:_ the place seen from everywhere is the one
place a player will try to reach.

**N3c. A door between regions says which way it opens.** Open, or shut until opened from its harder
side. The check walks a shut door one way only, and gives two times for each great journey: the
first one, then the one with every door open. _Reason:_ counted as open, a single shut door made a
journey of 49 minutes read as 24.

**N4. No cell without a purpose.** Cut the land in cells of 128 m. Each one a player can enter holds
at least one of: a great place, a named place, a trace of someone (a wall, a camp, a cart), a
resource, a view, a way through that is a moment. The check lists the cells with none; the answer is
a purpose, or ground nobody crosses, never a prop dropped in the middle. _Reason:_ what empties a
large world is not the distance between great places but the nothing between them.

**N5. A web of ways, of three ranks.** Road, lane, path. Nine tenths of the ground within about 200
m of one. Ways turn round the masses and bend at them. One comes back by another way than one went;
a dead end ends on something that pays. A great place has its own small web inside.

**N6. A place is entered, not met.** A place that matters lies in a ring of rock, wood or water,
with one to three mouths, on a ground of its own. Before the main mouth: level ground, safe, where a
group gathers with the goal in sight. _Reason:_ the mouth says one leaves the country for the place;
the ring keeps its fights in and its surprise whole.

**N7. The ground changes every few steps.** Three or four kinds of ground in a cell of 128 m, each
with its cause: damp in the low, scree under the face, worn earth on the way, small drains down each
slope to the water. _Reason:_ one kind of ground over 100 m reads as a carpet.

**N8. Journeys have a reason.** Common matter everywhere; the matter wanted most in a few rooms one
learns by heart, apart, some of them dangerous. A round through several of them lasts about as long
as the first takes to grow again. _Reason:_ the traveler plans, equips himself and knows his road:
the land becomes his.

**N9. The far distance is air.** Past the distance where things are drawn, the region's own haze
takes the land, and one giant landmark a region stands out of it as a silhouette. The near and
middle distance lose nothing. _Reason:_ it saves the drawing of what nobody can read, and makes the
world larger, not smaller.

## The check

Offline, on the map's data at 4 m, in seconds:

- the share nobody crosses, and the distances to rock and to a way (median, nine tenths);
- 24 rays from some thousands of open points: the median, and the longest of each point;
- the rooms: distance transform, necks under 40 m shut, connected parts;
- the cells of N4 with none, and the dead ends that end on nothing;
- the share and the greatest depth of the ranges (N3b); the great journeys, first and opened (N3c);
- each site's height against the ground under it: a coast or a range moved later pulls the ground
  from under a place.

Say each beside the table above. **A number far from it is a question, not a fault**; an empty cell
and a dead end that pays nothing are faults. It completes the open-ground measure of R10, which
holds the relief in height.
