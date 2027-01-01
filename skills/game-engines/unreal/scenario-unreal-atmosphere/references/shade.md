# The shade

**Open shade beside a clear noon is blue, and seven to ten times darker than the open. That is true:
leave it.** It is false in two cases: lilac under trees, no light from a pale ground. A white ball
says which.

## The law

Shade is lit by what is left of the sky and by what the sunlit things send back. So its color is the
color of what stands around it.

A white card in shade. Sun at 48 degrees, clear air, the camera white at 5,600 K, true sky and
ordinary matters (O). The two numbers are thin and ordinary haze. _Share_: of a card lying in the
open. _Green_: over the mean of red and blue.

| Where the card is                                                                            | Share, %   | Red over blue | Green   |
| -------------------------------------------------------------------------------------------- | ---------- | ------------- | ------- |
| Lit by the whole sky alone                                                                   | 12; 16     | 0.30; 0.38    | 0.92    |
| Flat, open shade, over grass                                                                 | 9.5; 12.5  | 0.32; 0.39    |         |
| Flat, over pale sand                                                                         | 11; 14     | 0.39; 0.46    |         |
| Flat, over snow                                                                              | 13; 17     | 0.43; 0.48    |         |
| Upright, over grass                                                                          | 9; 12      | 0.42; 0.48    | 1.15    |
| Upright, over pale sand                                                                      | 20; 22     | 0.94          |         |
| Upright, over pale limestone                                                                 | 25; 27     | 0.81          |         |
| Upright, over snow                                                                           | 41; 43     | 0.74          |         |
| Flat, at the foot of a white wall, on sand                                                   | 13; 16     | 0.53; 0.57    |         |
| Flat, under a lone broad tree with a thin crown, no fleck of sun (path traced, six readings) | 6.7 to 9.8 |               | 0.98    |
| Flat, under a closed broadleaf wood                                                          | 4          | 0.78          | about 3 |

- **An upright face is lit by the ground as much as by the sky; a flat one hardly.** Read the top
  and the side of the ball apart.
- **Leaves pass about as much green as they send back** (K). Under a closed wood the shade is dimmer
  and greener; under a thin crown it is dimmer alone. Never lilac.
- Two photographs of a small shadow on open snow, camera set by hand to fine weather (S): red over
  blue of the shade is 0.47 to 0.57 of the sun's. The law gives 0.46 to 0.50, the engine 0.45.
- **People see such a shadow as gray** (S): the eye corrects it, the camera does not. A picture said
  too blue may be right. Ask the ball first.

## One white ball, two places

1. Albedo 0.8, matte, 0.3 m across. One in the sun, one in the shade, on the same ground.
2. Read in light: `ShowFlag.ToneCurve 0`, `ShowFlag.LocalExposure 0`, `ShowFlag.Bloom 0`,
   `ShowFlag.Vignette 0`, exposure held. The vignette took a fifth of a ball at the edge of the
   picture (E).
3. **Open the exposure for the shade**, two to four EV more. A reading at the top of the scale is
   cut and says white: throw it away.
4. **Put the sun out** (`ShowFlag.DirectionalLights 0`), same eye, same exposure: what is left is
   the sky's. The difference is what the sunlit things send back.
5. **Look at the scene the rays see**: `ShowFlag.VisualizeLumen 1` with `r.Lumen.Visualize 3`, or
   the path tracer. What is not there shades nothing and colors nothing, however well it is drawn.
6. Compare with the table, then:

| The ball says                                             | At fault                                                                                           |
| --------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| Under trees, the sky alone gives as much as in a clearing | **The crowns are not in the rays' scene**                                                          |
| Under a lone tree, about half the share                   | Perhaps nothing: neighbors and shrubs hide the sky too. No green is due under a thin crown (below) |
| Upright over pale ground, under 15 % and blue             | The bounce: the ground is not in the rays' scene, or is black there                                |
| The whole sky alone, under 10 % in the open               | The sky light's capture                                                                            |
| All as in the table                                       | Nothing. The light is right; look at the matter, or at the habit of the eye                        |

## Causes found

- **A wood whose floor was lilac** (E). Its living trees had been put out of ray tracing
  (`visible_in_ray_tracing` off on their components). In the rays' scene stood only the ground and
  dead stems. By the sky alone the balls read 3.4 to 8.5 % of the open at a red over blue of 0.39 to
  0.67, and over 9 % in the clearest place, where a closed crown leaves 1 to 5 % (K). A tint on the
  floor would hide it. The mend is one property: crowns stay in ray tracing. Seen after in a conifer
  wood: 6 to 9 % where it was 12 to 16; its price was within what two runs differ by (E;
  scenario-unreal-vegetation, pages `tree`, "Its shade", and `engine`).
- **Under an old oak, the balls' tops get 3.9 to 5.5 % of the open light in the engine, green 0.94**
  (E). The same crown, path traced alone on open ground with 24 bounces, gives 6.7 to 9.8 %, green
  0.98 (O, six readings).
  - Nearly all of that is the sky's: 6.3 to 8.6 % traced, 3.4 to 3.7 in the engine. **Not proven
    missing**: the engine's oak has neighbors, shrubs and ferns that hide the sky, and the traced
    one had none.
  - The sun's part, through leaves and off the ground, is no smaller in the engine: 0.5 to 1.7 %,
    against 0.4 traced (1.3 beside a fleck).
  - **No green shade is due under so thin a crown** (1.8 m2 of sprays over each m2 of ground). Half
    or nearly double what a leaf lets through moves the total by 0.1 %, so the leaf's color is left
    alone.
  - Light met at the hit (`r.Lumen.HardwareRayTracing.LightingMode 1`) gives a quarter more light
    and no green (E). A finer shell, down to an error of 2.5 cm, changes nothing beyond the spread
    of the run (E).
- **Navy under clear water** (E): a sunk boulder's shadow reads 0.62, and 0.35 by the sky alone. The
  surface throws the light of the sunlit bed back down (K), and no part of the engine's water does
  it. It is the water's to mend.

## Cleared, so do not touch them

One plain ground of each color, a board that shades it, a ball behind it (E), beside a count by rays
(O). Light sent back to the ball's side, thousands of lux; red over blue:

| Ground    | The engine | By rays    |
| --------- | ---------- | ---------- |
| Green     | 0.85; 1.33 | 0.56; 1.69 |
| Gray 0.18 | 1.15; 1.10 | 1.18; 1.15 |
| White 0.8 | 4.02; 1.19 | 4.47; 1.14 |

- **The sky light**: 14 % of the open at 0.33, 12 % at 0.28 with no cloud. True.
- **The short range occlusion**: out, it gives 7 % more on a top, 12 to 16 % on a side, and no
  color.
- **The second bounces in the surface cache**: out, nothing moves.
- **The tone curve**: alone it crushes the darks (three stops down, 19 on the screen where four
  cameras give 29). Local exposure at 0.8 pays it back and more.
- **Bloom**: it takes a little red from a dark ball, 0.44 to 0.39.

## Refused

A warm tint, lifted blacks, a fill lamp, a stronger sky light. Each makes one false place better and
every true one false.
