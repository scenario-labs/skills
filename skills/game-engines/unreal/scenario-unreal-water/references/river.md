# The river: a surface that knows its bed

E, O, S, K, C: as in the [entry page](../SKILL.md).

Seen in the engine on one brook of 440 m unless marked. How much water, how fast: [flow](flow.md).
White: [foam](foam.md).

## The surface by speed and depth

|             | Seen                                                                         | Made                                                                                                                                           |
| ----------- | ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| **Glassy**  | Slow and deep: the sky, a dark bed, long lines                               | Ripples nearly flat (slope 0.02 or less, C); the swell of the solved surface alone                                                             |
| **Rippled** | A run: small waves that hold still over the bed's stones and slide elsewhere | Ripples of 4 to 70 cm, mean slope 0.045 under banks (C; open water in a breeze of 3 m/s has about twice that along each axis, S)               |
| **Broken**  | A riffle, a jump: facets, glints, white                                      | Ripples steepen with the _stir_, the speed of the eddies: from 0.3 m/s they break the surface, at 0.75 all is white (S for the lower bound, C) |

- **Ripples live 0.7 s, then are born again** (O: the mend of a fault seen in the engine). Carried
  longer through water that shears, they wind up into marbled paper.
- **Waves shorter than 1.7 cm are held by the skin's tension**, longer by weight (K). Their speed
  follows; no hand on it.
- **One long wave in the sum** beside the small ones, or evening water looks dead (seen lacking).
- **The surface is not flat.** Levels solved at 12 cm give the cushion before a stone and the hollow
  behind. They are small: speed squared / 19.6, so 3 cm at 0.8 m/s, 5 at 1 (K). Do not swell them to
  be seen: that is a choice of look and is asked for.

## Water round what stands in it

Solve it, once, offline, and wear the answer. The law in one line: **what the water had as speed it
gets back as height, then as white.**

**The solver**: shallow water in two dimensions (depth and mean speed in each cell; finite volumes),
a grid of 0.125 m, 0.25 past 18 m of width; run to rest, then averaged. In:

- the bed, the flow, the bed's roughness;
- **round stones**, as domes, each at its place and size, those of the bed and those that fell;
- **long things**, such as piers: `long_m`, `heading_deg`, `nose_m` for the cutwater, taken from the
  `outline` and `nose_deg` of each of the `piers` in `built.json`. A pier whose river or level
  (within 30 cm) is not this one's is left out and _said_.

Out, by cell: depth, speed, level, stir (with the waves that run out from a step), air in the water,
old foam. Written as **two pictures of eight bits** a piece of river, and a mesh that carries its
level.

| Rule                                                                           | Why                                                           | Known |
| ------------------------------------------------------------------------------ | ------------------------------------------------------------- | ----- |
| Solve only round a stone (1.5 sizes before, 5 behind) and where the bed breaks | Elsewhere depth^(2/3) across the section is as good, and free | E     |
| Settle on a grid twice as coarse, finish on the fine                           | Four times less waiting                                       | O     |
| Draw each stretch on straight, 5 m before and 4 after, then cut                | Its ends must be square to the current                        | E     |
| Nothing through a stone; lost water 0.5% on the mean, 4% at the worst section  | Measured each time                                            | O     |
| A window whose bed, stones and numbers are the same is read again              | A stone moved costs its own window                            | O     |
| A thick liquid has no wake: it creeps, one linear solve                        | No inertia                                                    | O     |

**Prove it before any place**, on known cases: still water over a stone stays still; it rises by
v2/2g at a stone's front; behind a cylinder at Reynolds 40 the slack is 2.0 to 2.4 widths long; a
jump's depths are Belanger's; what creeps is the same before and behind (S, O).

**What it leaves out**: one speed for the whole depth, so no roll at a stone's foot; waves behind a
stone, added after as linear ones; the boil over a stone just under the surface, a low dome added
one size behind it; folds smaller than three cells.

**Not a collar round each stone.** Wakes meet, and one draw a stone grows with the stones. One
ribbon a river wears them all, at one price.

### Which stones, and where

The bed's own rock, those the flow cannot carry ([flow](flow.md)). Behaviors ask for (C, E): a
riffle 4.5% of its bed under stones, 0.2 to 0.75 m, most just under the surface; a rapid 15%, 0.35
to 1.8 m, most standing out. Sunk by a third, lying across the current give or take 28 degrees.
**Never in rows across**: two abreast leave 2.2 sizes between them; none in the wake of another for
2.5 sizes, but for a small one nested close. Keep 5 m from a ford's middle, 2.5 from a bridge's
axis.

### A pier

A body as long as the bridge is wide. On one of 0.94 m: 0.89 m/s fell to 0.66 before the nose, with
2.6 cm of rise; 0.91 to 0.23 behind; 0.99 beside (O). **In the picture no cushion and no wake were
read**: folds of 20 to 30 cm do not pass a grid of 12 cm, which gives back half the rise.

So what lacks is added at its place: v2/2g (K) less what was solved, over a third of the body's
width, falling to nothing at the shoulders, with one low fold before it, 0.18 of the head (C). The
speed is read _before_ the nose, not round the body. It is the steep outer side that is seen, not
the height (O). **In the shade of its bridge no arc is read yet** (E): there is no bright sky there
for a slope to give back.

What photographs show, to aim at: in flood, long folds curved round the nose, one behind the other,
white only past the shoulder where water leaves the stone; at low water a clear film on the apron
and one ragged white line where it meets the deep (S).

## Depth one can see

**Color is what each length of water takes away.** Say, in centimeters, how far red, green and blue
travel before a third is left ([another liquid](another-liquid.md)). Light goes down and comes back:
at least twice the depth.

| Water | Red, green, blue, cm | Bed left at 50 cm of depth | It looks                                                     |
| ----- | -------------------- | -------------------------- | ------------------------------------------------------------ |
| Clear | 340, 1000, 890       | 0.75, 0.90, 0.89           | No color under a hand, blue green from a meter               |
| Peat  | 130, 50, 10          | 0.46, 0.14, 0              | Amber on pale stone, black in the pool                       |
| Silt  | 155, 90, 25          | 0.52, 0.33, 0.02           | Ochre; no bed past a hand, its fine matter throws light back |

- **In clear water the red goes first, alone.** With the brown of a wooded country in it (dissolved
  matter at 0.8 a meter against 0.12) the blue went first, and every pool over a pale bed was acid
  yellow green (E). That water is peat's: choose, never mix.
- **Compute them at the middle of what a screen shows**: 610, 550, 465 nm. At 650 the red goes a
  third faster than any screen can say, and a pool turns green (K, S).
- **The way is bent.** Light goes down at a slant (1.15 x depth) and comes up along the look _under
  water_: depth / cos, by Snell. An engine that goes straight on finds three times that at a grazing
  look: a green lens in the middle of a pool (K; E, both). A sheet that stands at a slope needs its
  depth **square to its own skin**: read along the look, the flat head of a step was a greener water
  than the ribbon it goes on from, with a straight edge between them (E for the fault, the mend
  never laid). Multiply absorption and scattering by true way / engine's way.
- **Half the light of a shaded bed comes back from under the surface, in truth; do not buy it.**
  Past 48.6 degrees from upright the underside of water is a perfect mirror (K), and paths of light
  through a tank give a shaded stone 1.7, 2.0, 1.7 times (red, green, blue) what it has without.
  Made from what the picture holds, it gave a shaded bed 3 % of red and 9 % of green for most of
  0.23 ms (E, 1920 x 1080, the eye turning): taken out. The shade is navy BEFORE any water is laid:
  its red is 0.50 of its blue with the water away, and the light of the sky alone gives the same. An
  open question, of light and not of water: [open](open.md).
- **A wet stone is darkened once.** The band of wet over the water must stop at the water: the water
  darkens its bed already (E for the fault).
- **Keep the three near one another over a pale bed.** Red at 30 cm beside green at 150 turned ochre
  stones emerald (E).
- **The bed is seen sharp.** The engine shifts what is seen through by the slope of the surface
  alone, whatever the depth: ten times too much for 15 cm of water seen from 3 m, so the bed was a
  smear. The shift must follow **depth / distance** (E).
- **Light dances on a shallow bed**: a net gathered by the ripples, strongest at a hand to half a
  meter, gone in shade (made; not judged).
- **Bubbles cloud it.** Light still goes 45 cm in water full of them; at 14 the bed under every
  riffle was beige milk in a low sun (E, the mend O).

**A film of life lies on the bed**, olive brown, in slack water alone (under 0.4 m/s) and in
patches; fast water keeps its stones clean. Spread on the whole bed it yellowed every pool (E); on
the deep bed of a pool it did so still: it fades by a third in 80 cm of depth, where the day does
(C).

**Fines settle where the water cannot carry them**: a pale veil in tongues, under 0.05 m/s whole,
gone at 0.17 (C). A bed with none is a tray of washed gravel.

## A stream with no map: under a roof, in a ditch

A line (its level at each point) and a width are enough: flow = (width / 4)2 when nobody says it
(C). Read the floor under it from the skin that is walked on. **A skin made for feet goes over the
stream**: where it stands over the water, cut the bed there, or the solver finds a dry reach and
loses 40% of the flow; cut, 0.2% (O).

Under rock there is **no sky**: neither in its mirror nor in its body. Two numbers of the material:
what it throws from within, 0; its mirror, 0.6 of the open air's (C). **Do not cut the mirror to
0.15**: the engine takes the grazing reflection down with it (at the horizon it is 50 times the
face-on one, held at 1), so looking in from the mouth, where only gray walls are thrown back, the
stream was a strip of dry gravel; looking out, the bright mouth still showed and hid the fault (E).
Give it twice the ripples of the open air (they break the few glints) and three times the absorption
(a tone of depth in a hand of water) (C). With the open air's material it was a flat blue ribbon
(E): that was the light from within, not the mirror. Wet the stone along both edges, in patches that
overlap.

**A thread of 2 l/s** on a grid of 12 cm is two cells wide and lost 72% of its water. Halve the cell
until eight go across, to 3 cm; call wet what is over 0.15 of the mean depth, not over a centimeter
(O).

## The edge

- **The ribbon goes on under the bank and under each stone**, 0.4 m (C). Its edge is never seen: the
  ground cuts it.
- It laps by some millimeters, more where it is stirred (C). A stone is wet 5 cm over its water,
  plus 1.6 x v2/2g (C); a decal by the water shows it in one draw. Its place is read in the world:
  read relative to a mesh, it fell on nothing (E).
- **On a pier or a wall that stands in it, no ruled line**: dark and green to a little over low
  water; scoured and paler up to the flood, with broken lines of silt; dry stone and lichen above
  (S, never laid). Torn edges and tongues, unlike a lake's.
- **Bank**: cut, bar, mud, rock shelf or turf, each side with its reason, in the
  [wet lines](files.md). Its form is yours, what covers it is scenario-unreal-vegetation's.

## Passages

- **Reach into pool**: the river opens there in truth; no section is forced.
- **Reach into step**: the lip draws the water down before it falls: the surface bends 1 to 3 depths
  ahead, clear and fast. At a free edge each thread keeps 0.7 of its critical depth, (q2/g)^(1/3)
  (K): 0.24 m at 1.3 m/s becomes 0.15 at 2.1. How far up it is seen is a dial. **What the eye reads
  there** (C): past 1 m/s and unbroken, ripples flatten, so something must replace them: ribs 20 and
  80 cm wide and meters long, in patches, carried at the water's speed; past 1.5 m/s a few threads
  of air on them. Evenly spaced and milky they read as corduroy (E). White begins in the last 0.7 m.
  The fall's head comes down to the thinned surface, or a step of 20 cm shows. The bed under it is
  scoured: no moss.
- **River into sea**: [sea and shore](sea-and-shore.md).
- **Two pieces of one river**: same numbers on both sides of the joint, and one surface at any
  point. Prove it: at a hundred points ask how many waters are drawn. The answer is one.
