# The reference light

One light, held still, under which every rock, leaf and water of the project is judged. Without it a
matter is mended for the hour it was photographed at.

## Two balls

Matte, 0.6 m across, one gray (albedo 0.18), one white (0.8). Stand one pair on grass and one on
sand or bare rock, where the scene's own ground throws its light back on them. They are not
decoration: they say what the light does before a texture confuses it.

## Three hours of one sun

|                       | Morning                                            | Noon                               | Low sun                                   |
| --------------------- | -------------------------------------------------- | ---------------------------------- | ----------------------------------------- |
| Sun's height, degrees | 25                                                 | 48                                 | 13                                        |
| What it shows         | Form and color together: the first picture to take | Color, undersides, what has a roof | Relief, long shadows; it lies about color |

The sun keeps **the same strength and the same temperature at all three**: 115,000 lux, and the one
temperature that the picture's white asks for (below). The air alone dims and reddens it, as it does
outdoors. A light made orange by hand at evening is reddened twice.

## The picture's white, said once

A photographer sets the camera for daylight, 5,200 to 5,600 K, and a white wall at noon comes out
white. The engine's picture is white at 6,500 K. **A sun left at its own 5,800 K in that picture
makes every white thing cream** (E): snow, foam, chalk and lime are then "mended" one by one for a
fault that is not theirs.

1. **Choose the white once for the whole world**, between 5,200 and 5,600 K, and write it beside the
   sun. No region, hour or matter says another.
2. **Pay it in the sun, not in a filter.** Tell the engine's sun a higher temperature. Sky and
   bounce come from it, so they follow; lamps and fires do not move (E). A white balance on the
   picture would turn them blue as well.
3. The number to type, for the engine's default air with
   [the true ozone](#a-purple-blue-hour-the-ozone) and a noon sun at 48 degrees (O; the third line
   was seen):

| The camera's white | The sun is told |
| ------------------ | --------------- |
| 5,200 K            | 8,350 K         |
| 5,400 K            | 7,810 K         |
| 5,600 K            | 7,380 K         |

With the engine's own ozone, some 300 K more. A noon at 35 degrees asks some 80 K more, at 60 some
40 less. **This is not the sun's own temperature**: it also pays a fault of the engine. Its sum of
the air over the ground goes in 15 steps, each read at its lower end where the air is thickest (S),
so the blue air counts 1.19 times and the sun on the ground is too red, by 1.12 at noon (O).

4. Hang the balls and read them. In the sun at noon, red over blue between 0.95 and 1.05: held. Off
   that, move the sun's temperature and nothing else.
5. **Look at every air again.** Thin dry air goes a breath blue, and that is right. **An air of ash
   goes mauve**: what it takes was chosen under a cream light. It must take more of the blue (E):
   `sent_back` in `rules.json` went from 0.90, 0.85, 0.76 to 0.915, 0.79, 0.65, and the sky is gray
   brown at noon (99 94 90 on the screen), amber at a low sun. With 0.83 of green the whole country
   was olive.
6. Judge again each white matter accepted before.

**An evening is gold because the sun is low, not because of a filter** (K). It stays gold under a
true white.

### A purple blue hour: the ozone

With the sun 5 degrees under the horizon the sky and every white thing go purple (E). The engine
reads its ozone at 680, 550 and 440 nm (S). The picture's red lies at 590 to 620 nm, where ozone
takes most, so the engine takes 4.6 times too little of it (O). What is left of a low sun is then
red and blue, with no green between.

**In the SkyAtmosphere component**, under Absorption:

|                                     | The engine's   | Type            |
| ----------------------------------- | -------------- | --------------- |
| `OtherAbsorptionScale`, per km      | 0.00188        | **0.00301**     |
| `OtherAbsorption`, red, green, blue | 0.35, 1, 0.045 | **1, 0.598, 0** |
| Its tent: 25 km up, 15 km wide      |                | Leave it        |

They come from an ordinary column, 0.344 cm, through the whole band of each color (O,
[sources](sources.md)). Then tell the sun some 300 K less: 7,380 for a white of 5,600 K. White ball,
red over blue; green over the two, linear, same eye and exposure (E):

|                                 | The engine's ozone | The true one   | True daylight (O) |
| ------------------------------- | ------------------ | -------------- | ----------------- |
| Noon                            | 0.99; 0.99         | **0.99; 0.97** | 1.00; 0.97        |
| Sun at 13 degrees               | 1.61; 1.03         | 1.44; 1.07     | 1.30; 1.00        |
| Sun 5 degrees under the horizon | 0.91; 0.54         | **0.37; 0.82** |                   |
| The high sky then, thin air     | 0.63; 0.59         | **0.27; 0.88** |                   |
| Moon at 36 degrees              | 1.11; 1.00         | 1.04; 0.99     |                   |

- On the screen that high sky goes from 150 128 178 to 106 140 189, and a lantern sits in it as
  orange on blue (E).
- A low sun comes nearer the true red and gains a little too much green. By eye it is cream (E).
- **A dawn mist turns cooler**: a marsh went from lilac to lavender blue, 147 142 163 to 137 142 166
  (E). A `colour` chosen against the old light is judged again.

### The green a temperature lacks

The engine's temperatures lie on the black body; daylight has 1.056 times its green (O). **With the
true ozone nothing is to be added**: it gives the sun as much green back, so the light color of the
sun and the moon stays 1, 1, 1 (`temperature_colour` in `world.json`), and a white ball reads 0.97
at noon for a true 0.97 (E). With the engine's own ozone the same ball reads 0.94, every gray leans
to lilac, and the light color has to be 0.955, 1, 0.955 (E): the noon is mended and the dusk is not.
Never both.

## The sun's path

**Height of the noon sun**: 90 minus the latitude, plus the season (from +23 in June to -23 in
December, in the north). 48 is a middle latitude in a mild season. **Path**: height = noon x sin(pi
x share of the day gone); bearing in a straight line from sunrise to sunset. It is a game's path,
not an almanac's. Keep one path for the whole world: two regions whose sun rose 22 degrees apart
turned every shadow at their border. **The hour** is the clock of `world.json`: rise at 6, set at
20, so noon is at **13**. The bearing at an hour = rise + share of the day gone x (360 - 2 x rise).
It is 106 at the rise, 148 at 10, 180 at 13, 254 at the set. With the engine's X to the north, the
sun's light has the yaw of that bearing + 180 and a pitch of minus the height.

## The cold season's sun

Worked out from the sky's geometry, not seen in the engine. The noon sun, the hours of day, the
bearing it rises at, and how long the shadow of a thing 1 m high is at noon:

| Latitude | Late December                 | Late February or October | Spring and autumn |
| -------- | ----------------------------- | ------------------------ | ----------------- |
| 35       | 32 degrees, 9.6 h, 119, 1.6 m | 43, 1.1 m                | 55, 0.7 m         |
| 45       | 22 degrees, 8.6 h, 124, 2.5 m | 33, 1.5 m                | 45, 1 m           |
| 55       | 12 degrees, 6.9 h, 134, 4.9 m | 23, 2.3 m                | 35, 1.4 m         |
| 60       | 7 degrees, 5.5 h, 143, 8.7 m  | 18, 3 m                  | 30, 1.7 m         |

- **Winter is said by the length of shadows**, before any white. At 13 degrees they are 4.3 times
  the height, at 48 less than one. A wall to the south puts its whole yard in shade all day.
- **Its color is the air's.** Same sun, same temperature; low, it crosses more air and yellows. Cold
  air is dry and holds little: pale gold, not orange. A blue tint is refused: blue is in the shade
  of snow, from the sky.
- **Snow is not this skill's**: its depth is `cold.snow_cm` of the place, how it lies is page
  `weather` of scenario-unreal-vegetation. What is said here is `land_albedo` 0.8, which lights
  faces from below and closes the eye, and the wind's bearing, which says where drifts lie.

How to have it at a latitude of 45:

- _A world that has its sun keeps it_: choose a low hour. The shipped sun stands at 22 degrees at
  8.1 and 17.9 h.
- _A plot that stands alone_: in its own copy of `world.json`, `noon_deg` 22. That is the least: the
  day stays too long, no other number moves.
- _The whole_: `sunrise_hour` 8.7, `sunset_hour` 17.3, `sunrise_bearing_deg` 124 as well. Then every
  key of dawn and dusk moves by as much, in the curves of `world.json` and in the clock of
  `rules.json`, or the eye opens in the wrong hour.

## Which hour to choose

| Wanted                          | Hour                                                                 |
| ------------------------------- | -------------------------------------------------------------------- |
| Mist in the hollows, a gold rim | The sun at 5 to 10 degrees, just after it rises                      |
| Beams in a wood                 | High enough to come through the crowns: they were seen at 48 degrees |
| Planes behind planes            | The sun from the side                                                |
| A blade of light in a gorge     | Noon, in the axis                                                    |
| Drama with nothing in the air   | None: a low sun in clear dry air is only a low sun                   |

## Hold the exposure

A free eye makes every ground the same gray, so two pictures cannot be compared. For comparisons:

1. `Apply Physical Camera Exposure` must be on (the exposure's settings; it is by default): off,
   Manual holds EV 0 whatever the lens, and the figures below are false.
2. `r.EyeAdaptation.MethodOverride 3` holds the camera's own exposure. With the default lens (f/4,
   1/60, ISO 100) that is EV 9.9: about three stops too bright for pale rock in the sun.
3. The engine has no word for the EV itself, so move the lens: `r.EyeAdaptation.LensAttenuation` =
   0.78 x 2^(9.9 - EV). For EV 13: 0.0914.
4. The hour's exposure bias still adds itself. Set it to 0, or keep it the same in both pictures.

For a dark country choose another EV, once.

**Then look once with the eye left free**: that is what a player sees. On the pale coast it went to
about 14.5 and grayed the rock to 202. A color is judged held; a region is accepted free.

## What the balls read

**In light, not on the screen.** The tone curve and local exposure hide a cast: 1.47 in light reads
1.12 to 1.17 on a bright ball (E). Put both out, `ShowFlag.ToneCurve 0` and
`ShowFlag.LocalExposure 0`, hold the exposure so that nothing is cut, then read the patch with
`read_light.py --box`.

Red over blue of the **white ball**, linear. True: computed from the spectrum, a camera of 5,600 K,
ordinary haze (O, [sources](sources.md)). Engine: read on grass; on sand (E), under the engine's own
ozone; the true one leaves noon as it is and takes a tenth of the red at 13 degrees.

| Sun's height | In the sun: true | Sun at 5,800 K | Paid in the sun | In shade, at 5,800 K | In shade, paid |
| ------------ | ---------------- | -------------- | --------------- | -------------------- | -------------- |
| 48, noon     | **1.0**          | 1.47; 1.54     | **0.98; 1.01**  | 0.86; 1.57           | 0.56; 1.04     |
| 30           | 1.12             | 1.81; 1.85     | 1.20; 1.22      | 1.05; 1.88           | 0.69; 1.23     |
| 13           | 1.7              | 3.26; 3.35     | 2.13; 2.17      | 1.67; -              | 1.07; -        |

- **White shade is cool on grass, neutral on sand** (E). The ground lights it as much as the sky.
  **Cream in the shade at noon: the light is at fault**, not the matter.
- **A low sun stays redder than the true one**, by the engine's sum of the air and its ozone. Kept
  by taste (C).
- **Under a closed sky** such a camera reads 0.7 to 0.9: a deck is bluer than the daylight on its
  top (S). Read under rain 0.82, under snowfall 0.91 (E): weather, not a fault.
- **Skin** seen under that light, an old tanned man (E): it holds in shade, under rain, in a low
  sun, at the blue hour and by a lantern of 2,300 K, neither gray nor lilac. A pale skin was not
  seen.
- Photographs agree (S, most by a camera left to choose its white: they say the look, not a law):
  lime walls in the sun 0.91 to 1.08, white streets in open shade 0.80 to 0.98, sea foam 0.96 to
  1.06, chalk, itself warm, 1.14 to 1.21.

On the screen, EV 13, tone curve and local exposure in, sRGB (E). Take yours; these say what is
normal:

|                                      | Noon, 48 degrees         | 30 degrees               | Low sun, 13 degrees      |
| ------------------------------------ | ------------------------ | ------------------------ | ------------------------ |
| White ball in the sun, grass; sand   | 222 221 223; 220 218 219 | 229 227 225; 226 223 220 | 234 225 212; 232 221 206 |
| White ball in the shade, grass; sand | 103 128 140; 150 144 148 | 113 131 138; 157 147 143 | 125 125 118; -           |
| Gray ball in the sun, sand           | 147 143 145              | 164 157 151              | 177 154 125              |

Never read lux off such a picture: local exposure flattens what is far from the middle.

## Is it the matter or the light? Ask the white ball

Foam, snow or chalk reads cream, or gray. **Before a number of the matter is touched, put the matte
white ball of albedo 0.8 beside it**, in the same sun, at the same distance, exposure held, and read
both patches in linear light.

| The ball                                      | The matter                           | At fault                                                                  |
| --------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------- |
| White                                         | Cream or gray                        | The matter: its color, dirt, or light let too deep                        |
| Cream, and the matter the same **within 10%** | Cream                                | **The light**, or the camera's white. Leave the matter                    |
| Gray                                          | Gray                                 | The exposure: the eye closed on a white view, or not opened under a cloud |
| Cream                                         | Cream by more than 10% over the ball | Both: the light first, then ask again                                     |

- **Two numbers**: red over blue, within 10% of the ball's; and brightness, within 10% of what the
  two albedos say. Fresh snow is 0.8 to 0.9 and thick foam near the ball. Chalk is some 0.6 to 0.7
  (from memory), so it stands under it by a fifth and that is right.
- Compare sun with sun and shade with shade. A ball over sand is lit by the sand.
- Read once in the engine, under a sun left at 5,800 K: a fall 10 m high beside the ball, at noon,
  red over blue 1.21 and 1.24, read after the tone curve. **The foam was right and the light was
  cream.** Whitened by hand, it would be blue today.
