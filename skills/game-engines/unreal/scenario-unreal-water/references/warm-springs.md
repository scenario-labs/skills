# Warm springs: the mouth, the crust, the colors, the steam

E, O, S, K, C: as in the [entry page](../SKILL.md).

**Status: seen in the engine on the drawn ground of a place, in a trial of its own (E); not yet
beside that place's plants and rock.** Holds: the pool's eye, blue; the pale shelf, the lip, the
brook's ochre between its white rims; the steam against a low sun; the snow's edge with its wet
band. Heat and forms: offline (O). Laws of heat: [ice](ice.md).

**A cause first.** Hot water comes up a fault or a joint: `springs` in the map: `at` with its level,
`l_s`, `at_c`, `up_by`. Then the rock says which crust, the flow how far, the cold how much steam.

## The rock decides the crust

|                      | **Sinter** (silica)                                                                       | **Travertine** (lime)                                            |
| -------------------- | ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Rock below           | Granite, rhyolite                                                                         | Limestone                                                        |
| Hottest at the mouth | To boiling                                                                                | 73 C at most                                                     |
| Grows                | 12 to 25 mm a _century_                                                                   | 1 to 5 mm a _day_ at its best                                    |
| Form                 | A flat pale apron, hardly any height; a pool with a thin scalloped lip, beads, small ribs | Terraces: basins hung under one another, rims hand to waist high |
| Color                | Bleached white, gray when dry                                                             | White alive, gray and crumbling when dry                         |

(S [ice 14 to 18].) Terraces in granite are false. Only sinter was made here; lime is the same tool
with other numbers, not made.

- **A rim builds itself**: water that crosses it runs thin, cools and leaves most there. So rims are
  **level** along the water and wander in plan; basins are wide on gentle ground, small and steep on
  a slope.
- **A runnel builds its own banks, fills its way and leaves it.** The ways laid on one another are
  the apron.

**The one made** (O, from photographs): pool radius 1.25 m x (liters a second)^0.34, so 2.5 m at 8
L/s; a pale shelf a hand deep, then the vent, dark blue, _off_ the middle, with a sharp edge; a lip
16 cm wide, 3.5 over the water, scallops of 7 to 21 cm; runnels 9 x root of the flow wide (0.8 m at
8 L/s) with rims of 2 cm; dry crust cracked in plates of some 20 cm; one to three ways out.

The water is `clear`: **deep over a pale crust it is blue, over a yellow mat green, in a hand of
water it is the mat alone.** No tint.

## The colors are a thermometer

What lives there, by heat, in neutral or alkaline water (S [ice 12, 13]):

| Heat, C  | Seen                                 |
| -------- | ------------------------------------ |
| Over 73  | Nothing: bare white and gray crust   |
| 72       | A **sharp** first line, yellow green |
| 70 to 60 | Yellow                               |
| 57       | Orange                               |
| 43       | Brown, rust, dark green              |
| Under 35 | The greens of plain life             |

How far that is, air at -15 C, wind 2 m/s, water leaving at 70 C (K):

| Film, m2/s      | To 60 C | 50  | 40  | 25  |
| --------------- | ------- | --- | --- | --- |
| Trickle, 0.0005 | 3 m     | 8   | 16  | 37  |
| Runnel, 0.002   | 13      | 34  | 65  | 148 |
| Brook, 0.005    | 33      | 84  | 163 | 370 |

**No life over the vent**: the colors fade where the water is 12 to 45 cm deep, and lie on the
shallow flats alone (from photographs, E on the bench).

**The edge of a channel is shallow, slow and cooler**: so the colors run as nested Vs that point
downstream, hot in the middle, brown at the edge. A rainbow in rings is painted.

In code: one strip of colors in the spring's file, read by the heat of each cell. Never a mask drawn
by hand.

## Steam

Seen where warm wet air mixed with cold holds more than the cold can carry. Times it must be thinned
before it is gone (K):

| Water | Air +15 | 0    | -10 | -20   | -30   |
| ----- | ------- | ---- | --- | ----- | ----- |
| 3 C   | none    | none | 2   | 9     | 27    |
| 20 C  | none    | 7    | 18  | 42    | 99    |
| 40 C  | 9       | 41   | 76  | 153   | 337   |
| 60 C  | 40      | 137  | 229 | 439   | 935   |
| 80 C  | 116     | 358  | 575 | 1,075 | 2,270 |

- **The same pool smokes about ten times as far at -20 as at +15.** An ice-cold brook itself smokes
  a little under -15.
- **It lies first, then rises**: wisps a hand to a meter high that slide over the water and are
  pulled off by the wind; higher only over the mouth. Over some 5 m/s it is laid flat and thinned
  (C).
- **It has no color**: over an orange mat it is orange, against the sun it glows, away from it it is
  gray. Gray puffs in a column are smoke.
- **You say how much leaves**, from the water's heat and the air's cold: 49 g/m3 over water at 72 C
  in air at -15. Once it has left the place it is scenario-unreal-atmosphere's.
- **Made as one marched box over the spring** (E): it first finds where there is any (14 reads),
  then spends its 12 steps there. Drops send light on ahead _and_ throw it about: a tenth of the
  sun's light must be thrown (0.11), or noon makes it brown smoke.
- It freezes on what stands near: frost within some three meters, on the side it drifts to. How it
  lies: scenario-unreal-vegetation.

## Around it

- **The snow stops on a clean line**: a rounded cushion that stands a finger off the ground, hollow
  under for a hand (E). No fade.
- **Along it the ground is soaked black, a hand to two wide, and the wet ends on a line too** (seen
  on photographs, E): in its hollows water stands and mirrors. Then warm mud, then moss from a
  stride out. Without that band the snow is a cloth laid on a carpet.
- **One mantle for bank, shelf and stone**: the line is drawn once, from the ground's warmth, the
  open water, the ice's lip and the slope; then one skin is laid on it. Scraps under a third of a
  square meter are dropped: they read as paper (E).
- It lies on warmth, so: It lies where the ground gives less than 3.9 W/m2 for each millimeter of
  water that falls a day (K): 16 W/m2 at 4 mm a day. Write it: `warm_w_m2`, and `bare` 1 over that.
- **How far**: bare ring = k x T / (pi x that loss), k = 1.5 W/m K for wet ground (C). At 70 C, 4.2
  m under 2 mm a day, 1.8 under 5; at 20 C, 1.2 and 0.5.
- From the water outward: living film, bare wet crust, moss (richest at 25 to 35 C, gone past 60),
  grass green in winter, the snow's edge. The plants are vegetation's.
- **No tree on hot ground.** Dead ones white to the knee, live ones beyond the snow's edge.
- **Where it meets a cold stream**: a tongue of ochre and dark green along one bank, no ice on that
  side, a low smoke, the last shelf of ice bitten in scallops. **If this one picture holds, the rest
  does.**

- **The crust does not fade into mud, it breaks**: plates of a hand that lie apart, then crumbs,
  then none (C, E).

## Laid by a place's files

No position is typed but the springs' and the seeps'. In this order, for each answers the next:

1. The springs, each with its brook **led to the stream it joins**: least climb, then the shortest.
   One that would have to be cut more than a meter deep has no way there: it drinks away, and the
   check says so (C). Two that meet run on as one. **The place then says it in its file**
   (`drinks_away`: joins nothing, how far it soaks, what it does to its ground), and that word wins
   over any lower water a tool finds: no channel, no crust past its own rim, ground wet to the foot
   and never frozen, green all winter, for as much ground as its heat keeps (0.3 L/s at 36 C carries
   some 40 kW: under 300 m2 where bare ground gives 150 W/m2, K).
2. The brook in a frame of its own, meters along and across: in one grid with its pool it asked 12
   GB (O).
3. Its skin goes down with the bank the stream has cut, or it hangs over the water as a tongue of
   stone (E).
4. The stream with the heat that truly reaches it; its ice ([ice](ice.md)); the warmth of the banks;
   the line; the mantle; frost and steam down the wind.
5. The place's ground is drawn a few centimeters lower _inside_ each fine piece, never at its
   border: there a black line ran round it (E).

**The vent is blue** when the depth takes the red and the water's own fine silica gives a little
light back, over a clean floor (E). Pale floor and clear water alone were nearly black.

## It lacks

The steam over the bay where the brook goes in ([ice](ice.md), "A stream": the bay holds, E).
Terraces that read as steps (they are soft folds), beads that stand out at eye height, the nested Vs
of color across a brook, too even at a man's height (E). A crust of lime.
