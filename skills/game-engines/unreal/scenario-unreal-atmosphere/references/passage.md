# From one air to the next

Outdoors an air has no border: one walks from a dry hill to a damp wood, and notices once there. The
way to get it is to blend **numbers** and never pictures or volumes. The method runs in the game and
its parts were seen; the walk itself was never filmed.

## By shares

Each region is whole inside itself. Near a border, over a band of 240 m (half on each side: about
forty seconds on foot), each has a share. The share is smooth at both ends, the two are equal on the
border, and all shares add up to 1; where three regions meet, all three have one. Every number shown
is the sum of each air's own at that hour, by its share.

|                                                                  | How it passes                                                                                                                   |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Haze, near air, mist, height of clouds, exposure, cover, `air_c` | By share                                                                                                                        |
| The floor of the mist, the crowns, the ground                    | From the ground file, read straight between samples, the neighbor's ground included                                             |
| Wind                                                             | Speeds as numbers; bearings the short way round, or 350 and 10 degrees meet at south                                            |
| A material (cloud, sky dome)                                     | It cannot be blended: the region seen most gives it. Keep one for all where possible                                            |
| **The sun, the moon, the size of the world**                     | **Never**: they are the world's. A sun that turns sweeps each shadow as one walks                                               |
| The speed of a wind that multiplies time                         | Never: all it moves leaps. Carry a distance instead, or give the speed to a solver of forces, which takes any ([wind](wind.md)) |

## Between two hours

The same glide does it: curves by hour, read each frame.

- Move the sun by steps of about 0.01 degree. Coarser steps were seen in a wood and a street under a
  low sun; finer ones only throw away cached shadows.
- **Twilight in two parts.** The sky keeps the sun's light until it is 7 degrees under the horizon:
  that is the glow. The ground and the fog lose it between 1 degree over and 1 under. One curve for
  both gives magenta ground under a blue sky.
- One of sun and moon casts shadows at a time.

## Each machine its own

In a game of several players the hour belongs to the server; the air is what each player's own
machine shows, from where its camera stands. A weather that all must see alike is the server's.

## Where jumps come from

| Jump                                   | Cause                                                                  |
| -------------------------------------- | ---------------------------------------------------------------------- |
| At a square's edge                     | Ground files made without the neighbor's ground                        |
| At a region's edge                     | A number set on change of region instead of by share                   |
| When the camera turns about the player | The body's spot was read, not the camera's                             |
| Every few seconds, small               | The step before the sky is set again is too coarse                     |
| On entering a volume                   | A post-process or fog volume stands in the map with a value of its own |
