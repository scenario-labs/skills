# Why the picture looks flat or fake

Start from what is seen, confirm it with one reading, change one thing. `meter` and `shadows` are
the two commands of `scripts/look.mjs`.

## Read the picture first

Open the capture at full size and answer aloud. The first "no" is the place to work.

1. Can you point at the main light?
2. Does every flat glossy face carry a gradient?
3. Is there a dark area on purpose, with something still readable in it?
4. Do edges catch a thin line of light?
5. Is the shadow sharp at the foot and softer farther away?
6. Do two neighboring materials answer the light differently?
7. Does the subject separate from the backdrop when you squint?

## From symptom to fix

| What is seen                            | Reading that confirms it                                                                                         | Do this                                                                                            |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| Flat, no volume                         | `keyToFill` under 1.6; `environment` or `HemisphereLight` above 60%                                              | Remove ambient lights, then `--ratio 2.5 --apply`                                                  |
| Flat, and the ratio is fine             | Key within 20 degrees of the camera axis                                                                         | Move the key 35 to 50 degrees to the side and up                                                   |
| Gray veil, washed out                   | `subject.dark` at 0 and `metal.low` above 0.05. The default watch page read 0 and 0.25, the lit one 6% and 0.008 | Lower the fill, then check fog and the room value of the studio                                    |
| Blown out                               | `stopsFromCorrect` above 0.25, or `subject.clipped` over 1%                                                      | Lower the light named in `ball.lights`. Exposure stays                                             |
| Burnt on one part only                  | Ball correct, that part's `metal.high` over 2                                                                    | Base color too light under a brushed lobe, or a mirror direction                                   |
| Too dark                                | `stopsFromCorrect` under -0.25                                                                                   | `--apply`. If it is a night, keep it, and add lamps that the viewer can see                        |
| Metal looks like gray plastic           | `metal.stops` under 5 on polished metal, under 3 on satin                                                        | Darker room, larger cards, one aimed at each flat face                                             |
| Dark metal navy or marbled              | Crop of a plate at the size of the main view: saturation above 12%, or clouds. `metal.parts[].clouds` above 0.08 | Near-gray base of one color, variation in roughness, a few percent: [materials.md](materials.md)   |
| Upright metal black on a pale page      | Same plate under 15% brightness                                                                                  | A card in the page color just under the horizon                                                    |
| Metal black                             | `metal.high` under 0.1                                                                                           | No environment. A directional light gives metal a single spot                                      |
| Plastic everywhere                      | One roughness for all parts, in the material list                                                                | Roughness per part, then a map with variation of 0.05 to 0.15                                      |
| Color off, everything warm              | `ball.cast`                                                                                                      | Neutral key and cards for a product. A cast is a choice for a mood                                 |
| Brand color dull or shifted             | `brand.deltaE2000`                                                                                               | Neutral curve, then `nextBaseColor`, last                                                          |
| Dyed cloth gray on its top faces        | `brand[].faces.lightest.pale` above 0.06                                                                         | Less pale sheen: [interior-set.md](interior-set.md)                                                |
| White flare over a glass                | Key in the mirror direction of the glass                                                                         | Move the key 20 degrees, light that face with an aimed card                                        |
| One part ignores `envMapIntensity`      | `material.envMap` is empty                                                                                       | Give that part the environment texture                                                             |
| A thin object has no shadow             | `normalBias` above its thickness                                                                                 | Bias 0 with `FrontSide`                                                                            |
| Looks like a toy                        | `fov` above 35 on an object                                                                                      | 15 to 20 degrees, camera farther back                                                              |
| Floats                                  | View of the foot in the output of `shadows`                                                                      | AO, or the weak overhead light; remove any gap under the object. On a page color, `contactShade()` |
| Sticker shadow, same blur everywhere    | Same view                                                                                                        | Key softness near 1% of a product, 0.5% of a building; wide only for the overhead light            |
| Edges look cut with a knife             | Close view                                                                                                       | Bevel every hard edge, 0.3 to 1 mm on a hand-sized object                                          |
| Face with a dark lip or dark sockets    | Key about 60 degrees up                                                                                          | 30 degrees up, 35 to the side                                                                      |
| Room black away from the window         | `keyToFill` over 8 with no bounce                                                                                | Light map or probe grid                                                                            |
| Room bright, no contact under furniture | Probe grid only                                                                                                  | AO radius 0.12, strength 1.4                                                                       |
| Bands in a dark backdrop                | Full-size capture                                                                                                | Grain at 0.02 on WebGPU, `material.dithering = true` on `WebGLRenderer`                            |
| Good still, bad when moving             | `flicker` in the lead toolkit                                                                                    | Roughness 0.15 and more on small shiny parts, TRAA                                                 |

## Readings that mislead

- **The gray ball stands in for one point.** In a room, meter where the eye should go, with
  `--at X,Y,Z --radius R`. In sun and in shade it gives two different truths. `inShadow` in the
  output says that something stops the key before the ball: move the point in front of the subject.
- **Judge the hex from one view: the opening view.** The median of the same cloth moves by several
  points from one camera to the next. Name that view in the approval, and pass it with `--view`.
  Bleaching is judged from every camera: `--views all`, and `faces.lightest.pale`.
- **Contrast alone ranks nothing.** A blown-out default page has a wide histogram. Read exposure,
  ratio and metal range together.
- **`litSideToShadeSide` is not the ratio.** It compares two sides of the ball, 6.7 on the watch at
  a ratio of 2.5.
- **An outdoor key can look weak**, because the ball is read from the camera. The golden street
  reads 1.6, and 12 from lit side to shaded side.
- **A toon or ink picture** has no correct exposure. Use the meter only to compare two versions.
- **All gates green** means nothing is broken. The tool fails only on a brand color, console errors
  and stripes; its `findings` are the other gates, and `--strict` makes them fail. It does not mean
  the picture is good. Put the capture beside the reference.
