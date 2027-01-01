# The sea, its shore, a river's mouth

E, O, S, K, C: as in the [entry page](../SKILL.md).

**Seen in the engine**: one dry sea near and far; one mouth; and two strands where waves turn,
break, run up and drain: a bench at 1 m, at a man's height and from 24 m, and a true place from its
beach. Filmed from fixed eyes: fronts, foam and the sheet go as they should; spray and the rock only
partly judged ([motion](motion.md)).

## One sea at every distance

- **One level** in the data (the zero of heights) and one material's colors, near and far.
- The Water plugin draws it by a grid of tiles near, and a far mesh past it. **Where they join is
  the fault to look for**: from 1.9 and 4.4 m of height one sea was seen, dry; a darker band stays
  under the horizon; from 10 m nobody looked (E).
- **The fine zone's half is a power of two of the plugin's tiles**, and holds every eye that can
  stand at sea. The plugin rounds its tree of tiles up to a power of two (tiles of 24 m: 192, 384,
  768 m) and starts the far mesh there, but cuts the tiles at the zone's own edge: with a zone of
  189 m nothing is drawn from 189 to 192, and with no ground under it that is a black band across
  the sea (E for the band, K from the engine's source). Half the zone = tile x 2^k, over half the
  place + 250 m. With 384 m for a place of 252 the band is gone, seen from 300 m out (E); toward the
  open sea the far mesh begins as a paler, smoother tone, with no line. What the larger zone costs
  was not read apart; the sea's pass there: [price](price.md).
- **No ray leaves under the horizon.** From low, the back of a wave sends its mirror ray down, where
  the lower half of the sky is dark: black slits across the sea. What is seen there in truth is the
  next wave, which sends sky. Hold the reflected ray at the horizon (E).
- **Far waves lean toward the eye**: one sees their fronts, not their backs. The far normal is
  leaned by 0.12 (C; not judged).
- **Under rain the near sea's edge is still the skyline, and bent.** `PENDING`: the skyline under
  rain, in [open](open.md).
- Far waves lose their form before their shine: pass from relief to roughness with distance, or the
  far sea crawls (K).

**The sun far out is a path, never a lamp.** A wave too far to be drawn leaves the normal; if it
goes nowhere the far sea is a mirror and gives back one small second sun. Its slope belongs in the
roughness: mean square slope = 0.003 + 0.0051 x the wind in m/s (S, Cox and Munk 1954); the squares
add; roughness = the fourth root: 0.39 at 3.7 m/s. **By what a pixel covers, never by a distance.**

**A slope is drawn or it is roughness, never both.** A pixel that covers less than 4 cm holds one
wave: it sees a glint or none, at the water's own roughness (0.02 to 0.05). One that covers more
than 1.3 m holds hundreds and sees their mean: all their slope is roughness. Between, by the
logarithm of what it covers, the same number that picks the smaller sister of the ripples' picture
(K in kind, C the two sizes). Photographs of glitter from a few meters say so: points of light apart
on dark water, no haze (S). Brought in from 8 to 70 m of distance, a sea looked down on from 24 m
had its waves twice: **crumpled foil** (E). In the engine, from above under a sun of 50 degrees: the
crumpled foil is gone, points of light stand apart on clear green water, for 0.03 ms (E). The far
sea from a height was not judged against a photograph.

## Swell

A wave has a period; the rest follows (K).

| Period, s | Length in deep water, m (1.56 T2) | It says                        |
| --------- | --------------------------------- | ------------------------------ |
| 3         | 14                                | Wind of today, a sheltered bay |
| 5         | 39                                | A coast in a breeze            |
| 8         | 100                               | Swell from far                 |

- Several waves of different lengths within some 30 degrees of the wind, never one: one alone is
  corrugated iron.
- Height in shelter by the open water's length ([still water](still-water.md)); steeper than 1 in 7
  it breaks (K).
- **It feels the bed at half its length of depth**: it slows, shortens, rises, and **turns to face
  the shore**. Waves that reach a bay at a slant from end to end are false.
- **Behind a mole it calms by degrees.** Rays alone cut its shade on a line. A wave's height spreads
  into the shade over about its own length (K, classical optics): let the energy spread by a quarter
  of the wavelength there, on the water alone, through no wall (O).
- **Behind a mole or a cape it is calm.** A single depth at which waves die cannot tell a basin from
  the open sea: raised until the basin was calm, it calmed the sea 300 m out (E).

## How a shore breaks

A wave breaks where the water is as deep as 1.3 times its height (height = 0.78 x depth, K). So **a
wave of 1 m breaks in 1.3 m of water, and the bed says where**: on a strand at 2 degrees, some 37 m
out; at 7 degrees, 10 m.

Its form, by beach slope over the root of (height / length) (K):

| Under 0.5                                                   | 0.5 to 3.3                          | Over                                |
| ----------------------------------------------------------- | ----------------------------------- | ----------------------------------- |
| Spills: white slides down its front, many lines, flat beach | Plunges: a lip that curls, one line | Surges up a steep one, hardly white |

What films show from a man's height, and what a false one gets wrong:

| True                                                                                                                             | False                                                 |
| -------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- |
| White begins at one place of a crest and runs along it both ways, 40 m in 1.5 s; beside it the crest is still a clear green wall | A crest white from end to end at once                 |
| The glass of a front is lit through just under its lip, where it is thin, and most when the sun stands behind it                 | One flat emerald band from lip to foot, on every wave |
| White is a boil: heaps, heads, a grain, no hollow between them, for light goes through it                                        | Cushions with dark creases, crumpled paper            |
| Behind the roller a carpet of net that ends in lobes                                                                             | A carpet cut in a wedge along the crest's end         |
| Between two crests the wind's ripples                                                                                            | Oil                                                   |
| Three lines at once on a flat beach, none whole; one on a steep one                                                              | A ruled line every so many meters                     |

Once broken it stays so until it has lost its height over depth / 0.15 of way (S, Dally 1985), and
goes in at about the root of (9.81 x depth): 2 m/s in 0.4 m. Its foam is whole for half a second, a
net for 4 s, shreds at 6 (from films; [foam](foam.md)).

## Solved once, then a formula of the clock

Nothing is simulated in play and nothing is remembered from one image to the next.

1. **Offline, seconds a beach.** A crest goes at the speed its depth allows, so the time it takes to
   each point is the quickest way through that slowness (a fast march). That alone turns it to the
   shore, round a cape and behind a mole. The energy follows the rays, for some nine ways round the
   swell's own. Proved against Snell to 0.01 degree and against the energy it must keep to 0.1 %
   (O).
2. **Two pictures for a beach**, a point every 0.5 m: when a crest is there, its place along the
   crest, the bed, its way; and the height, how near it is to breaking, the slope of the strand, how
   near a struck face is, a mask. Four more are shared by every beach: chance, foam, its lumps,
   ripples.
3. **A wave is a number.** Wave k is at a point at (k + its own lateness) x period + that point's
   time. So each point knows which crests are before and behind it. A picture of 64 rows gives each
   wave its height along its crest, its lateness and how far each of its tongues runs: no metronome.
4. **One live number, the height**, which a weather turns. Another period is another pair of
   pictures.

**Worn by the sea's own mesh, never by a second one.** The plugin's grid covers the land too, and
its material raises each point by a height it is given: the copy takes ours near the shore, by a
mask that dies some 100 to 135 m out. One surface, one color, no line (E). A strip that dives under
the sea is two surfaces, two overdraws, and a line wherever their swells differ.

| Trap                                                                                                  | Cause                                                                                                                                                | Mend                                                                                                                                                         |
| ----------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Water smooth and pale at one moment, rippled at the next; the same second taken twice is two seas** | The plugin's own waves were taken out of the height and left in the normal: a swell that is no more there leans the water to the sky by whole plates | In our band its normal goes too, and the ripples are ours. The same second then differs by the clouds alone (E: 15 to 19 levels in 255 before, 3 to 5 after) |
| A comb on every edge, by steps of 11 cm                                                               | A picture of half floats answers in half floats between two points too                                                                               | What says a place or a time is a whole float (E)                                                                                                             |
| The plugin's waves stand on a low beach past the pictures                                             | The mask had died over the land                                                                                                                      | Over land it stays, and the mesh lies a meter under the sea (E)                                                                                              |
| A net of foam as large as a table seen near                                                           | Great cells alone, 0.6 m                                                                                                                             | Lace in lace: cells of 0.5, 0.2 and 0.1 m, the walls of the small ones across the great, opening sooner (E at a strand; the net of a river has not taken it) |
| The front of the white is ruled along an arc                                                          | Its toe followed the crest                                                                                                                           | A toe in lobes of half a meter that ride with the crest and change as it goes: 0.75 of its length (E at a strand; the net of a river has not taken it)       |
| **A straight line across the foam before a struck rock**                                              | Two waves' nets met where the white was already whole: the new net was asked from a third of its strength                                            | Change nets where the first white of a wave begins, never later (E at a strand; the net of a river has not taken it)                                         |
| A tile of white that jumps on a struck rock                                                           | White whole at the instant the crest arrives                                                                                                         | It whitens over a third of a second (E at a strand; the net of a river has not taken it)                                                                     |
| One foam tile known again from above                                                                  | Rafts were drawn in it                                                                                                                               | The tile is even; a slow field of 16 m makes it more here and less there (E)                                                                                 |
| White that thins with distance, or fills                                                              | A threshold on a blurred picture                                                                                                                     | A cover is a share: the ramp that cuts it widens with the blur (O)                                                                                           |
| Rings of green light at the foot of a rock                                                            | A film that shines on stone that is under water, seen through ripples                                                                                | The film is told only once the water has gone (E)                                                                                                            |
| The skyline of white is cut like a box                                                                | A crest whole at once                                                                                                                                | It is born a thread under the lip and widens (E)                                                                                                             |
| A whole band of the strand turns from one foam to another in an instant                               | Of two tongues the farther one was drawn                                                                                                             | The newest lies over the older, and its front runs over the sheet that drains (O)                                                                            |

**A price is measured with nothing beside it**, the least of several turns with the median: what
runs on the machine only adds.

| At 2560 x 1440, from a man's height on the strand, ms (E) | Water     |
| --------------------------------------------------------- | --------- |
| The plugin's sea                                          | 0.63      |
| This one                                                  | 1.29      |
| This one with every word taken out but its first reads    | 1.17      |
| White, bubbles, thread                                    | 0.02      |
| Loops the card runs in the place of loops written out     | 0.03 more |
| A mesh half as fine                                       | 0.11 less |

So most of what a breaking sea costs is to be there: its reads, its raised points, the sand it now
covers. **Skip by zones first** (past the band one read and out; the deep half two crests; the white
only where it can break; the tongues only on the strand): a branch that stands after the reads it
should spare spares nothing (O, by count).

## Swash

What is left of the wave runs up, stops, and drains back, slower, into the next one.

- **How high**: 1.1 x (0.35 b x root(H L) + 0.5 x root(H L (0.563 b2 + 0.004))), b the beach's slope
  in meters a meter, H the wave's height in deep water, L its length there; one wave in fifty goes
  higher (S [44], the numbers from memory). A swell of 1 m and 8 s climbs 0.6 m at 1 in 20, 1.1 m at
  1 in 8. It is a _height_: wide on a flat strand, a hand's breadth across on a steep one.
- **How it goes**: thrown up, stopped by its weight and the bed (1.15 of the slope's pull), drained
  by less of it (0.75, C). So a parabola up, a slower one down.
- **Its front, from a meter**: a lens a centimeter thick over some three, ragged by the sand's own
  relief at three sizes (a meter, a hand, a finger); along it a bright thread of foam a finger wide,
  broken; behind it lace. It is a curve ruled with a compass as long as the relief it reads has one
  size only (E).
- **It stops, the thread stays a moment on the sand as a broken line of bubbles, and is gone in some
  seconds.** The edge that drains has no lens and no thread: it melts in the wet sand (E).
- **It drains and pulls its foam out in threads**, toward the sea.

### What the ground does with it

Sand and sea cannot disagree if the ground reads the same pictures by the same formula. It asks four
numbers of it: for how many seconds the water has been gone, how high over this point the highest
tongue of the last minutes came, the line of foam left, the wrack.

| Seconds since it left    | The sand                                                                                                         |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| 0 to 2 or 3              | A film: a mirror seen low, almost nothing from above. It goes first at the top of the slope, and grain by grain  |
| After                    | Dark and mat (0.54 of its dry tone, S). **Never a shine that stays: that is plastic; never a puddle on a slope** |
| Above the highest tongue | Dry, by a limit ragged at a hand's scale                                                                         |

- **The lines the days have left**: two or three, each at its own height, that wander and are
  broken: weed crumbs, a bit of shell. Never one white line alone.
- On shingle the film goes at once, between the stones; on rock it stays in the hollows (K).

## On rock

- A wall in deep water sends the wave back: it heaves, up and down, and seldom breaks. On a ledge at
  the water's level it bursts.
- **A rock in the surf**: the water climbs the face that looks at the swell with the crest, by about
  1.5 of the wave's height (C), falls back white from the face outward within half a second or so,
  and drains in threads down each face. Behind it there is a slack. The stone is dark up to that
  height, for minutes. Threads are read on each face's own plan and drawn out downward: on one level
  plan they were contour lines round a dome (E).
- Spray wets a meter in shelter and tens of meters on an open cliff (S [42]). Farther out on the
  coast, higher.
- **The years leave bands by height**, on rock and on built stone alike. On one coast, tops over
  still water (E, the heights C):

| Up to, m | Band                                            |
| -------- | ----------------------------------------------- |
| 0.4      | Weed                                            |
| 0.8      | Barnacles                                       |
| 1.6      | Black lichen of the splash                      |
| 6.2      | Salt; gold lichen here and there over the black |

**Their edges are ragged by meters**, unlike a lake's: a noise of 1.3, 1 and 0.3 m throws them up
and down. A ruled line is a bath's. They are the region's data, never a wall's. What each looks like
on stone: scenario-unreal-stone, page `sea-works`.

## A real place

1. Its bed from its own heights, and what stands in the water that the heights do not know: stones,
   a mole.
2. **The bed goes on past the map's edge** where the sea is open, some 90 m, sinking: cut at the
   last height, the band was 20 m wide and its waves were born at the shore (O).
3. A swell that comes from the sea, within 75 degrees of the strand's own way. One a little aslant
   (15 degrees) lets the white run along the crests.
4. Solve, wear, tell the ground and the rocks. The map keeps the colors its sea had.

A coast of kilometers is longer than one pair of pictures: tiles of 64 m in an atlas, and a small
picture that says where each is. Not made.

## The mouth

**A river comes to the sea as a thinning sheet, not a step.** Seen as one water in one dry picture
(E).

1. Its level comes down to the sea's over 60 m or so, at 5 cm a meter at most (E); more, and it is a
   fall. Over a cliff it is a fall, and said so.
2. It widens and thins over a fan (from 9 m to 22, to 16 cm of depth, in the one made), with one low
   channel between bars.
3. **It becomes the sea**: from 0.9 m over the sea's level to 0.35, the river's surface takes the
   sea's absorption and scattering, and loses its foam, its milk and its dark bed (E).
4. Where the levels meet, the river's ribbon **dives a hand under and ends**: two surfaces at one
   level draw a ruled line (E).
5. The swell then says which is on top, so **one picture proves nothing**: take six moments. Not
   done.
6. The river's own flat tiles must not go on into the swell: end the river at the first stretches at
   the sea's level, 2 m of overlap (E). A river that runs level for 100 m past the beach cuts a flat
   rectangle in the waves.

Two colors that mingle, brown against green, are what a silt river gives: not made. Scour at a pier,
a bar across: the map's and the ground's.

## Tide

None was made. If the place has one, it is one number, the level, and every wet band follows it.
With none, the bands are painted as if there were.
