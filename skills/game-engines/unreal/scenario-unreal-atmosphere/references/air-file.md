# An air's file

    {
      "moment": "At dawn the hills are islands: one walks down into the white and comes up out of it",
      "line": {
        "height_m": 70, "damp": 0.6, "salt": 0, "dust": 0, "ash": 0,
        "aloft_km": 0.5, "land_albedo": 0.2,
        "wind": [[0, 2.5], [6, 1.5], [13, 6.5], [20, 3.5]],
        "mist": {"per_m": 0.025, "half_m": 5, "over_m": 1.5},
        "clouds_km": [2.4, 4], "clouds": {"cover": -0.12},
        "stands_out": [["the mountain", 6]]
      }
    }

A curve is a list of [hour, value], read straight between two keys and round midnight. A bare number
never moves.

`moment` is one sentence: what one stops for. An air that has none is not finished.

## The line

| Word            | Says                                                                          | Range               | Nothing said                               |
| --------------- | ----------------------------------------------------------------------------- | ------------------- | ------------------------------------------ |
| `height_m`      | Where the eye stands over the sea, in the map                                 | 0 to 5,000          | Needed                                     |
| `damp`          | How damp the air is, 0.5 ordinary                                             | 0 to 1              | Needed                                     |
| `salt`          | Open sea to windward 1, surf 2                                                | 0 to 3              | Needed                                     |
| `dust`, `ash`   | 1 is a full load; dust of 1 more than doubles the noon haze                   | 0 to 1              | Needed                                     |
| `wind`          | m/s by hour: it lifts salt                                                    | A number or a curve | Needed                                     |
| `wind_from_deg` | The bearing it comes from: 0 north, 90 east                                   | 0 to 360            | Not known: the place's `plot.json` says it |
| `air_c`         | How warm the air is, Celsius, a mean over the days before                     | -60 to 55           | Not known: the same                        |
| `land_albedo`   | How light the land is: 0.1 burned, 0.2 grass and rock, 0.8 snow               | 0.02 to 0.95        | Needed                                     |
| `stands_out`    | [what, km] of each thing that must be seen                                    |                     | Needed; `[]` for none                      |
| `aloft_km`      | How high the matter is mixed                                                  | 0.1 to 4            | Refused, unless `own_sky` is true          |
| `haze`          | The background's haze                                                         | 0.1 to 2            | 1                                          |
| `high_km`       | The height the land is meant to stand at                                      | 0 to 4              | 0                                          |
| `near`          | `per_m`, `half_m`: air one sees beams in, anywhere                            |                     | None                                       |
| `crowns`        | The same, under closed crowns alone                                           |                     | None                                       |
| `mist`          | `per_m`, `half_m`, `over_m`; `all_day`; `everywhere`                          |                     | None                                       |
| `colour`        | Red, green, blue a grain of near air sends back. Leave it out: water is white | 0 to 1              | White                                      |
| `sun_through`   | What a veil the atmosphere does not hold leaves of the sun                    | 0.1 to 1            | 1                                          |
| `clouds_km`     | Floor and thickness                                                           |                     | 3.2 and 3.5: small fair clouds             |
| `clouds`        | `cover`: the cloud material's own dial                                        | -0.2 to 0.6         | The material's; `set` says to put it back  |
| `closes_view`   | The near may be lost: it is the place's character                             | true                | false                                      |

`mist`: `per_m` is what one meter stops at the mist's top, `over_m` where that top is over the floor
of the hollow, `half_m` how many meters halve it upward. [Mist and relief](mist-and-relief.md) says
how to choose them.

`wind_from_deg` and `air_c` are carried, not used: no curve and no check of `air.py` comes from them
but their bounds. Snow, ice, waves and smoke read them. Where a place has a `plot.json` its
`wind.from_deg` and `cold.air_c` are the truth, copied here; two that differ are a fault. In an
engine whose X is north, what flies goes to the yaw `wind_from_deg` + 180.

`near` and `crowns` share one `half_m`: an air says one or the other.

## Held by eye

    "held": {"fog_scattering": {"keys": 0.3, "why": "looked at from four bearings, ..."}}

A curve kept by eye wins over the rule, and `check` wants its reason. Few, and never one that a word
of the line could give. Any curve that `bake` prints may be held.

## The world's file

`world.json` alone holds the sun, the moon, `aerial_distance_scale`, the exposure and its bounds,
the default clouds and `fog_scattering`. Change them there, for all. The clock of `rules.json` has
the sun rise at 6 and set at 20: for other hours move its keys too.

- `exposure_min_ev` keeps the free eye from opening on a dark place by day: about 8 at noon, 6.6 at
  a low sun.
- The land's lightness is told to the eye: 0.35 stop for each doubling of `land_albedo` from 0.2. So
  snow stays white and burned land black.
- The atmosphere's own ground is told the same number, but for 0.2: there it keeps the engine's
  `GroundAlbedo`, 0.402, under which every recipe at 0.2 was looked at. The step is real, so an
  ordinary land says 0.2 and never 0.21.
