# Foam: where it is born, how it lives

E, O, S, K, C: as in the [entry page](../SKILL.md).

**White is water that has just lost its speed.** Air goes in there; bubbles go with the current;
they rise and are gone. Nothing else is white. So white has a place, a trail and an end, and each
can be asked for.

**Fresh water and salt water are not white in the same way.** Salt keeps bubbles small and apart,
and they make a skin on the sea that opens in round holes and rides for seconds: its lace
([sea](sea-and-shore.md)). Fresh water has nothing to hold such a skin. **Its white is a cloud of
bubbles under the surface**: blinding at the foot, milky turquoise a meter on, gone in one to three,
with the water's own mirror and chop on top. A brook that wears lace is a brook in a sea's coat,
whatever the drawing is worth.

## Born

| Where                         | Law                                                                                                  | Known |
| ----------------------------- | ---------------------------------------------------------------------------------------------------- | ----- |
| A jump: fast water meets slow | What it loses in height there                                                                        | K, E  |
| Behind a stone                | Froude number of the water that goes round (its reach's x 1.4): none under 0.45, whole at 1          | C, E  |
| A shear line                  | Speed of the eddies from 0.3 m/s, whole at 0.75: tension and weight hold smaller ones under the skin | S, C  |
| A strike on rock              | Speed _into_ the rock ([falls](falls.md), [low steps](low-steps.md))                                 | C, E  |
| A wave that breaks            | [Sea](sea-and-shore.md)                                                                              | K     |

None at a stone in slow water. None along a bank because it is a bank.

## The cloud under the surface

What photographs of low steps and small falls in clear pools show, from 2 and 6 m (S): a lumpy cream
white under broken water; ragged fingers that thin out; between them and past them the pool's own
green, lighter and milky; dark water right beside; the sky still broken on the skin over the white.
No hole, no net, no rim.

| What                          | Number                                                                                                                         | Known |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ----- |
| Bubbles of 1 to 3 mm rise     | 0.22 to 0.3 m/s                                                                                                                | S     |
| Air in the plunge             | 15 % of its volume in the mean, 18 to 27 % on its axis                                                                         | S     |
| It opens by                   | 12.5 degrees a side                                                                                                            | S     |
| It goes down                  | To the bed of a pool of 0.75 m under a sheet of 3 cm at 2.6 m/s; deeper water is clear under it                                | S, K  |
| It lives                      | 0.3 s + half its depth / 0.25 m/s: 1 to 2 s. From the whole depth of a deep pool it was 5 s, and the white went down the brook | K, O  |
| Turned back by one centimeter | 0.17 for each 10 % of air: 3/4 (1 - g) x 1.5 x air / radius, g 0.85, radius 1 mm                                               | K     |

**Its color is worked out, never chosen.** A layer that turns back `S` a centimeter and takes `K`
(twice the water's own absorption), `d` deep: `a = 1 + K/S`, `b = sqrt(a2 - 1)`,
`e = exp(-2 b S d)`, it sends back `(1 - e) / (a (1 - e) + b (1 + e))`, channel by channel (Kubelka
and Munk). Against paths of light followed one by one through the same bubbles: within 0.02 at 10,
3, 1 and 0.3 % of air (O).

| In 80 cm of clear water      | Red, green, blue | Seen                       |
| ---------------------------- | ---------------- | -------------------------- |
| 0.2 turned back a centimeter | 0.79, 0.87, 0.86 | White                      |
| 0.02                         | 0.48, 0.64, 0.63 | Milky turquoise            |
| 0.002                        | 0.1 to 0.2       | The pool, a little lighter |

So one number, the air, gives white, turquoise and nothing, and the passage has no edge.

**Where to put it in a single layer of water.** Not in its scattering: that term saturates near 0.36
of a white card, a gray milk (K, read in the shading). Give the matter a base color and an opacity
from the law above, and leave the skin's normal and its mirror whole over it.

**How it is drawn**

- The air comes from the flow, one number a cell: born where water is stopped, carried by the
  current, dead by its own life. Never a second birth painted at a stone because it is a stone.
- Lumps: the air is multiplied by exp(k x noise), more where little is left; so it tears at its
  edges and stays whole at its heart.
- It is read a third of its depth down, along the bent look: it slides under the skin as the eye
  moves.
- Three moments of **one clock of 1.6 s**, each read where this water was ([motion](motion.md)): a
  cloud turns over; it does not ride.
- On the skin, single bubbles, few, only where the cloud gives them.

**Old foam** is another thing, and rare: threads a few centimeters wide, a brownish cream, where the
skin draws together: along the seam of quick and slack water, in the eddy behind a stone. Ask the
flow: a trace fed by the white, carried 25 s, drawn together by the current; it is a line where it
stands at twice its surroundings' mean. Peat has much, clear water almost none.

**The pool past the cloud is alive.** Waves run out from the foot: their stir is 0.9 x root(drop) at
the foot, x root(2.5 / (r + 2.5)) x exp(-r / 15), `r` in meters. Left out, the solved flow is at
rest 4 m from a step and the pool there is a flat green plate, whose clean arc is seen as an edge (E
for the fault).

**Measure that it goes** with the water, on the arithmetic of the shader played from above: read the
second picture where the water has taken the first, and in its own place; correlate both. What stays
white in one place is taken off before. True white under a fall, filmed: alike 0.90, 0.86, 0.84,
0.79 after 0.067, 0.13, 0.2, 0.4 s. The cloud: 0.97, 0.90, 0.69 after 0.067, 0.13, 0.27 (O). In the
engine it was not proved: from 6 m, 0.86 where the water took it and 0.83 in place, too near one
another to say that it goes, for what stands still was not taken off.

**Seen in the engine once** (E, a step of 1.2 m, from 6 and 2 m): the net, the holes and the clean
arc are gone, the white is a mass that tears into fingers and ends. What is false still: it is
**matt, like smoke or a long exposure**: the skin's mirror and chop do not show over it; its milky
turquoise edge is thin; and old foam is laid in cream blots over a third of the pool, and in teeth
along the cloud's edge, where it should be a line. [open](open.md).

## Dies

**In the water**: 0.3 s + half the depth the plunge reaches / 0.25 m/s (K, C). The plunge of a low
step reaches the bed, or 0.75 m where the pool is deeper. In 20 cm, 0.7 s; in a pool of 1 m, 1.8 s,
for it goes no deeper than 0.75. Multiply by the current: that is the length of the white.

**On the water**, a patch falls to a third in 2.5 s in fresh water, 3.9 in salt (S [26]): thick
heaps in a tank, not the white of a brook. With peat, a minute and more: it gathers in rafts the
color of cream (C). A water with no air in it (`share` 0) has none, ever.

At a fall's foot the foam slows as it goes out: speed = u0 r0 / (r + r0) (K, r0 chosen as 0.16 of
the spray's reach).

## Where two tools meet

**A joint is seen in the white first.** Where a step and the ribbon under it meet, the white stopped
on an upright line: another speed, another share, another clock. The lower one must _begin_ with the
upper one's last row, across the current: speed, depth, air, stir, clock, and become its own in two
meters. And the texture must count the height the river has fallen on both, or the drawing breaks at
the lip. The line below the step is gone (E).

## Traps

- **Lace on a brook** (refused by eye): a net with round holes, carried 3.2 s, drifting over a pool.
  Its motion was right and measured; it was the wrong water. _Ask what the thing is before how it
  goes._
- **Two white lines ruled from a stone's shoulders**: a birth painted at the stone. Weaker and
  wider, they were still paint. Gone: a stone is white by what the flow says there, or not at all.
- **A broken line of bubbles round what stands in slow water**: nothing makes it. Gone.
- **The white mended by its texture** three times: size of holes, thickness, tone. The texture was
  not the cause.

## The white

**Do not mend a yellow foam in the foam.** Put a white ball (0.8) beside it, in the same sun, at one
held exposure, and read both in linear light: scenario-unreal-atmosphere, page `reference-light`,
which has the test and the numbers.

Read once (E): the foam was as white as the ball, within 3%, and **the ball was cream**. The light
or the camera's white was wrong, and no number of the water was moved. Only if the ball is white and
the foam is not is the foam at fault. The light was mended since, and the foam is white with no
number of it moved (E).

- Foam sends back 0.8 to 0.9 of the light at its thickest (C): short of paint, with its own shade.
  Snow beside it is whiter.
- Silt, peat and mud tint it: the color is in the liquid's file (`white`, `thin`).
- In shade it is the sky's: gray blue.

## Asked of any white

_What did the water hit? Which way does it go from there? Where does it stop?_ If a stranger cannot
answer the three from one picture, it is paint.
