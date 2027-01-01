# The price

Read on one card, at 2560 x 1440, from a hill at noon, by `ProfileGPU`. The card was not noted: take
the proportions, and read your own.

| Part                                        | ms               | Changes with                                 |
| ------------------------------------------- | ---------------- | -------------------------------------------- |
| The lit grid (`VolumetricFog`)              | 0.22             | Its size in cells; not how thick the mist is |
| Sky and far haze (`SkyAtmosphere`)          | 0.10 to 0.12     | Nothing an air says                          |
| **Clouds in view** (`CloudView`, 388 x 219) | **0.64 to 0.70** | How much sky, how thick, how closed          |
| Low gray clouds                             | 1.05             | The same: more steps end in cloud            |
| Clouds in the sky's capture, 64 x 64        | 0.34             | Only in frames that capture                  |
| Fields laid on the ground                   | Not read         |                                              |

**What an air says costs nothing. What costs is its clouds**, and nearly all of that is the march of
the view rays.

## What to cut without it being seen

| Cut                                                                                                                                                                                                                                 | Gain                     | Proof                                                                                       |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ | ------------------------------------------------------------------------------------------- |
| **Cloud shadow map to the size of the world.** By default 150 km around the eye on 512 texels: 586 m each. A quarter of the reach on a quarter of the texels (`CloudShadowExtent` 37.5, resolution scale 0.25) keeps the same texel | A sixteenth of its rays  | In use, for a world 8 km wide; gain computed                                                |
| Do nothing while hour, shares and ground stand still                                                                                                                                                                                | Shadow pages kept        | In use                                                                                      |
| Reach of the grid at 240 m where only beams are wanted                                                                                                                                                                              | Finer, at the same price | Seen                                                                                        |
| Near air, mist and fields on machines with no screen                                                                                                                                                                                | All of it                | In use                                                                                      |
| Fewer steps in the clouds: `ViewSampleCountScale` (samples = 96 x the scale)                                                                                                                                                        | Should be the largest    | **Not settled**: at half, the clouds had drifted between pictures and the time was not read |

## What not to cut

- The number of slices of the grid: beams and soft tops live there.
- The far haze: it is almost free, and it is the depth of the picture.
- The sky's real-time capture: the mist's light goes by it.
- Heterogeneous volumes for a bank of mist were left out for their price, on reading; they were not
  measured here.

## Reading it

Same eye, same hour, the game alone on the machine, warmed up. A clock that runs draws the sun's
shadows again and again: on one place at night 12.7 ms a frame while it ran, 10.8 while held. So say
which it was.
