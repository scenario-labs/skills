# The files: what is taken, what is given

E, O, S, K, C: as in the [entry page](../SKILL.md).

Fields fixed with the other skills: scenario-unreal-environment, page `contracts`. When the two
pages differ, that one is right; where it is not installed, this one holds.

**Axes: `[north, east, up]` in all that water writes**, meters, said at the head of each file. The
map writes `[east, north, up]`: turn it once, on reading. In the engine X = 100 x north, Y = 100 x
east, no sign changed. Left and right are taken looking down the water; a line of water runs from
upstream to down.

**A field left out is not zero.** Say in the report what was taken instead.

## Taken

| File                   | From                                   | Read                                                                                                                                                                                               |
| ---------------------- | -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Heights                | cartography                            | The ground under and beside each water                                                                                                                                                             |
| `water.json`           | cartography                            | Line, width, **the bed's** level, drops, lakes; `flow_m3_s`; `springs`: `id`, `at` with its level, `l_s`, `at_c`, `up_by`. The map gives them, by hand or by its tool, and nobody else writes them |
| Rock of the map        | cartography                            | The bed's rock, joints, sinter or lime                                                                                                                                                             |
| `seats.json` > `falls` | cliffs                                 | `lip` (its two ends, level), `behind`, `pool` (outline, level, depth). **It wins over the map's**                                                                                                  |
| `<name>.plan.json`     | cliffs                                 | Fallen pieces in a landing                                                                                                                                                                         |
| `built.json` > `piers` | buildings, from the pieces **as made** | What stands in the current: `outline` where the water cuts it, `foot_m`, `nose_deg`. Length, width and cutwater are taken from the outline                                                         |
| `plot.json`            | environment                            | `wind` (`from_deg`, `m_s`), `cold` (`air_c`, `days`, `snow_mm_day`, `snow_cm`), season, hour                                                                                                       |
| What falls             | atmosphere                             | Rain on the water                                                                                                                                                                                  |

## Given

### `reaches.json`: the water as it runs

```json
{
  "axes": "[north, east, up]",
  "reaches": [
    {
      "id": "brook_low",
      "cause": "from the pool",
      "liquid": "clear",
      "flow_m3_s": 1.05,
      "line_is": ["north", "east", "level", "width", "depth", "speed"],
      "line": [
        [140, 96, 18.1, 3.4, 0.36, 0.86],
        [70, 96, 17.35, 3.4, 0.36, 0.86]
      ]
    }
  ],
  "falls": [
    {
      "id": "ledge_fall",
      "kind": "plunge",
      "cause": "the hard bed ends",
      "lip": [
        [149.0, 95.5, 31.4],
        [149.0, 98.7, 31.4]
      ],
      "drop_m": 13.3,
      "flow_m3_s": 1.05,
      "spray_m": 5.0
    }
  ],
  "still": [{ "id": "fall_pool", "level_m": 18.1, "depth_m": 1.4 }],
  "springs": []
}
```

`depth` is the mean of the section. `level` is the **water's**, never the bed's: a deck, a flood, a
reed are measured from it.

### `wet.json`: what it wets, each side apart

| Field                    | Unit                                                | Says                                                                                                                                                                                      |
| ------------------------ | --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `of`, `side`, `line`     |                                                     | Which water, left or right, where                                                                                                                                                         |
| `level_m`, `level_end_m` | m                                                   | The water's level at the line's first point, and at its last. It goes down evenly from point to point: where the slope changes, begin another line. No `level_end_m`: one level all along |
| `regime`                 | `still`, `river`, `sea`                             | How its line looks: level to a centimeter, torn, ragged by meters                                                                                                                         |
| `bank`                   | `kind`: cut, bar, mud, shelf, turf; `matter`; `why` | Its form and its reason. **No `why`, no bank**                                                                                                                                            |
| `wet_up_m`               | m over the level                                    | Always wet                                                                                                                                                                                |
| `damp_up_m`, `damp_m`    | m up, m out                                         | How far it climbs in that soil: 0 in clean stones, 0.05 gravel, 0.25 sand, 0.4 peat, 0.6 earth, 1.0 silt, 1.2 mud (S for sand and silt, C)                                                |
| `spray_m`                | m                                                   | From a fall                                                                                                                                                                               |
| `flood_up_m`             | m over the level                                    | Where stones stop and plants last begin                                                                                                                                                   |

Also `faults`: where the water cannot be what the map says, in the four words of a request (seen,
at, cause, asks).

### Cold and warmth, a grid

| Field                | Unit                           | Says                                                              |
| -------------------- | ------------------------------ | ----------------------------------------------------------------- |
| `state`              | open, shelf, sheet, lid, glaze | What is there                                                     |
| `thick_m`, `level_m` | m                              | Ice, and at what height: a lid stays when the water has gone down |
| `heat_c`             | C                              | The water's                                                       |
| `steam`              | 0 to 1                         | What leaves it                                                    |
| **`warm_w_m2`**      | W/m2                           | What the ground gives, round a spring                             |
| **`bare`**           | 0 to 1                         | The share of the falling snow that this heat melts                |

The last two are fixed words, read by vegetation. The others are this page's proposal: nobody reads
them yet.

### What the engine wears

Per piece of river: a mesh with its level and depth, two pictures (motion and height; white, stir
and wet). Per fall: three sheets, tongue, pool's skin, box of the cloud, wet numbers. Per step:
stones and one skin. Each with the key of its inputs, so that what did not change is not made again
([engine](engine.md)).

## One cold brook, filled in

[cold_brook.json](../assets/sample/cold_brook.json): a brook of 120 L/s at 0 C, a spring of 6 L/s at
65 C that joins it, after 40 days at -12 C. **Filled in by hand, never laid.** Read it as the next
skill would:

1. Above the join the water is at 0 C and runs at 0.38 m/s: shelves reach 0.02 x 480 x (0.6 - 0.38)
   / 0.5 = 4.2 m, more than the bed is wide. It is closed.
2. The spring makes the whole 3.1 C once mixed. At 350 W/m2 and 0.063 m2/s it stays over a tenth of
   a degree for some 2.5 km: open to the plot's end.
3. But it mixes slowly: for the first hundreds of meters its own bank alone is warm. So `state`
   differs from left to right.
4. The flow below is 0.126, not 0.12, and the file says so.
5. By the mouth the ground gives 60 W/m2 where 16 melt the day's snow: `bare` 1.

## Checks, before anything is laid

- Axes said; one known spot read from two files is one spot.
- Flow = width x depth x speed, within a fifth, at each point.
- No level climbs downstream. Lip less pool is the drop. The lip here and in `seats.json` is one
  line, to 0.2 m.
- Each side of each water has its line and its `why`. Both ends of a line stand at the level of the
  water beside them.
- Where one reach follows another with no fall and no pool between, one point ends the first and
  begins the second: same place, same level.
- Each pier was read, or is named as left out.
- Ice only where `cold` is; none where `heat_c` is over 0.1.
- Each point of the plot has at most one water.
