# Twelve airs

Each is a file of [scripts/airs](../scripts/airs/): copy it, then change its line. **Kept**: share
of a dark rock's contrast left at 300 m and 2.5 km by the far air alone, computed at a sun of 8
degrees and at noon. **Look**: what it is for. **Proof**: what was seen in the game.

| Air           | Its own words                                                           | Kept at dawn; at noon                | Look                                                                         | Proof                                     |
| ------------- | ----------------------------------------------------------------------- | ------------------------------------ | ---------------------------------------------------------------------------- | ----------------------------------------- |
| `upland`      | None: ordinary country air                                              | 93 / 52; 95 / 65                     | The whole way ahead read at once, a warm haze at dawn                        | Accepted by eye                           |
| `sea_haze`    | `salt` 1, wind to 8 m/s                                                 | 92 / 49; 94 / 60                     | A headland, one behind it, then one that is a paler sea                      | Accepted by eye                           |
| `chalk_coast` | `salt` 1, wind to 6.5                                                   | 93 / 52; 95 / 65                     | White tables, each a little bluer                                            | Accepted by eye                           |
| `salt_haze`   | `salt` 2, `damp` 0.9, `aloft_km` 1.2, low sheet                         | 90 / 41; 93 / 55                     | Sea and sky one white, a sail hung in it                                     | Never worn by a region                    |
| `hollows`     | `mist` 0.025, halves in 5 m                                             | 92 / 50; 95 / 65                     | At dawn the hills are islands                                                | Seen from four bearings, and climbing out |
| `crowns`      | `crowns` 0.003, `mist` 0.006                                            | 91 / 46; 95 / 64                     | One beam down to the litter, the next thirty steps on                        | Beams seen                                |
| `cold_steppe` | `haze` 0.2, `high_km` 3, `aloft_km` 0.4, thin clouds at 7 km            | 97 / 78; 97 / 81                     | Sharp to the last peak, deep sky, blue shade at dawn                         | Seen beside `upland`, told apart          |
| `marsh_fog`   | `mist` 0.022 `all_day` `everywhere`, halves in 4 m, `sun_through` 0.652 | 0 / 0; 0 / 0, its mist counted       | A tower standing on nothing                                                  | Holds at the eye, not from above          |
| `ash`         | `ash` 1, `aloft_km` 3, `land_albedo` 0.1                                | 87 / 30; 89 / 36                     | A low red sun with a hard edge, brown planes                                 | Seen; a cloud laid in it fails            |
| `gorge`       | `near` 0.0008, `dust` 0.2                                               | 63 / 2; 74 / 8, its near air counted | One blade of sun from rim to river                                           | Never worn by a region                    |
| `snow`        | `land_albedo` 0.8, `damp` 0.1, `aloft_km` 0.3                           | 94 / 62; 96 / 68                     | A face lit from below, blue shadows                                          | Seen at noon alone                        |
| `under_cloud` | `mist` 0.012 `all_day`, halves in 14 m, top at 25 m                     | 91 / 48; 95 / 64                     | White; gold toward a low sun; then the head comes out over a sea with no end | Seen; near the limit of too gold          |

## What makes each one true

- **Country air**: middling damp, haze mixed about a kilometer high. It is the reference: judge the
  others beside it.
- **Coasts**: salt goes with wind, and the horizon is what goes first. Where sea and sky keep a
  line, there is no salt.
- **`hollows`**: see it 30 m over the floor, looking 10 degrees down. By noon it is `upland`: that
  is right.
- **`cold_steppe`**: far things are sharp _and_ blue, since what is left is the air itself. If it is
  only sharp, `high_km` is too great.
- **`marsh_fog`**: one sees to the next landmark and no further. Three things in its file are one
  project's taste, not nature's: `colour` 0.90, 0.86, 1.0, a violet cast; `sun_through` and what is
  `held`, a fog darker than a real one. **For a true marsh delete the three**: the law then gives a
  white mist. That version was computed, not seen.
- **`ash`**: black stays black, so the eye is held down by a floor on the exposure. It shows no blue
  anywhere, shade included.
- **`snow`**: the light from below is the snow's own, through `land_albedo` and Lumen. A blue tint
  is never the way.
- **`gorge`**: the near air is seen only because the walls behind are in shade.
- **`under_cloud`**: the wonder is the top. Give the path a place where the head comes out.

## A bright country

High light that does not wash out: a refuge after dark woods, a high meadow, a valley over the mist.
A line to start from; **not seen**.

    "damp": 0.2, "salt": 0, "dust": 0, "ash": 0, "haze": 0.3, "high_km": 1.5, "aloft_km": 0.4, no mist, no near air

1. **Less in the air, first.** Several times less than in the woods and fields one comes from: the
   eye reads the step between two airs, never a number alone.
2. **The sun is not raised.** One sun serves the world: clean air alone lets more of it through.
3. **No color pushed on the picture.** The color is in leaves, flowers and water.
4. **Not a white-out.** Bright is a white beside a black. The white ball stays under 240 of 255 with
   the exposure held, near rock keeps black in its cracks, the shade of a tree has an edge. A pale
   ground says its `land_albedo`, so that the eye closes.
5. **It is read by what comes before.** Going from a mist or a closed wood into it over the band of
   [passage](passage.md), one climbs out, or passes through rock. If every country is misty, none
   refreshes; if every one is bright, none is.
6. What gives its own light there holds at noon with every glow out: [dark places](dark-places.md),
   `glow`.

## What is common

`upland`, `sea_haze` and `chalk_coast` were accepted before the sky overhead had its law, and carry
`own_sky`. The rule alone gives them back within 0, 1.7 and 4.7 points of contrast to 5 km. That is
a fit, not a prediction: the damp was calibrated on the first, the salt on the two others.

## A new one

1. Write its `moment` and its `stands_out` first.
2. Change two words at least from the nearest air, one of them `haze`, `high_km`, `aloft_km`, `dust`
   or `mist`.
3. `check`, `table`; then see it **beside** its neighbor, one ground, one hour. If the two pictures
   need a label, go further.
