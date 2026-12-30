# Judging

The eye accepts; numbers catch a drift and name a cause. Only the running game counts: the editor's
view has another exposure, and its bounced light may not have settled.

## The eyes

Fixed, written down, the same before and after. At a person's height, 1.7 m.

| Stand                                                             | Look                                | It answers                                                      |
| ----------------------------------------------------------------- | ----------------------------------- | --------------------------------------------------------------- |
| **Hills**: a brow over a hollow, ground seen at 60, 300 and 900 m | The land, at three hours            | Do planes part? Is the near clean?                              |
| **Round**: one spot in the mist, at dawn                          | 0, 45, 90, 180 degrees from the sun | Is it gold, then gray, never brown nor even?                    |
| **Climb**: that spot, every 8 m up to 32                          | Square to the sun                   | A soft top? Each step smaller than the last                     |
| **Wood**: deep, level                                             | 40 degrees either side of the sun   | One beam, dark beside it                                        |
| **Far**: a height with land to 2,500 m and past it                | Side to the sun, noon and dawn      | Last peaks; a band on the horizon; the ring where the grid ends |
| **Under a roof** beside the mist                                  | Inward, then out by the door        | Fog in the room?                                                |

- **Toward the sun and from the side, always the two.** A player turns; an air has one lobe.
- Eight pictures a run are enough. Change the air while the game runs: from one picture to the next
  only the air moves.
- Take the pictures by the held exposure, then one free: [reference light](reference-light.md).

## The questions

Show it with no title. _What country is this, what hour, is it cold?_ If the answer is "foggy", the
air said nothing. Then beside **a photograph of a true place** of that kind, sun at the same height
and from the same side. Search by cause, not by mood: "radiation fog valley sunrise", "marine haze
headlands", "crepuscular rays beech forest", "temperature inversion sea of clouds", "wildfire smoke
low sun", "steppe clear air mountains".

Look at five things in both:

1. The darkest dark at 30 m: is it as dark?
2. How many planes, and what each loses first: its darks, then its color, then its edge.
3. The color of the sky just over the horizon against the zenith.
4. The mist toward the sun, then away from it.
5. Edges of shadows: hard in dry air, soft under a veil.

## By number

`python read_light.py shot.png`, in the band just over the horizon; `--box` for another place. In
linear light:

| Red over blue, in a mist | Reads as                                         |
| ------------------------ | ------------------------------------------------ |
| 0.9 to 1.05              | White to pale gray: noon, or away from a low sun |
| 1.1 to 1.2               | Warm, 45 degrees off a low sun                   |
| 1.5                      | Gold, toward a low sun: the most                 |
| 1.65 and over            | Soup                                             |

| Green over the two | Reads as |
| ------------------ | -------- |
| 0.99 to 1.05       | Daylight |
| 0.97 and under     | Violet   |

They are read after the tone curve: compare pictures of one exposure and one tone curve. Far planes
in dry air were 0.6 to 0.8 at noon.

## Traps of the bench

- **An air tried live must bring all it says**, the cloud's words too, or it is judged under
  another's sky.
- **Clouds have drifted** between two pictures. A difference under 10 of 255 in the sky is nothing.
- Take a picture and a profile of the frame on two different views: both on one, the profile did not
  come out.
- A picture is opened when a decision hangs on it.

## What to hand over

What to look at, from where, at which hour; what changed; the price; and what does not hold, said
before it is found.
