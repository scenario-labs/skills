# What falls: rain, snow, ash

**A weather is a state laid on an air, never a second air.** The place keeps its height, its salt,
its landmarks; the weather says what it adds, what falls, how hard, how long. Two airs in its place
would explain the wind and the clouds twice.

All of it was made on one project; **no script of this skill reads a weather**: the file and the
drawing below are to be built again.

## How it is said

```json
{
  "id": "steady_rain",
  "falls": "rain",
  "mm_h": 8,
  "hours": 3,
  "wind": { "m_s": 5, "from_deg": 250 },
  "adds": { "damp": 0.4 },
  "clouds": { "cover": 0.5 },
  "clouds_km": [1.1, 2.5],
  "direct": 0.05,
  "sky": 0.25,
  "stops": 0.8,
  "comes_s": 90,
  "goes_s": 120
}
```

- **`mm_h` is the one dial.** Rain and snow in millimeters of water, ash in millimeters lying. From
  it come the size of what is seen, the veil and the light. Rain 0.5 a drizzle, 8 steady, 50 a
  downpour; snow 0.1 to 5, 1.5 usual (ten times as much lies); ash 0.05 to 4, 0.6 usual (C).
- **`hours`** says what will lie. Without it, who makes the ground cannot tell a damp stone from a
  flood.
- **The wind has one bearing**, where it comes _from_, 0 north and 90 east. It is the place's
  (`plot.json`, copied as `wind_from_deg`): a weather strengthens it (rain x 1.3, 3.5 m/s at least;
  C) and never turns it, or smoke, waves and drifts tell another story than the rain.
- **A storm is not a kind**: it is rain at 30 mm an hour or more, with 10 m/s or more and gusts.
  Lightning and thunder: not made.
- Words left out: no weather. None starts by itself; which place has which, and how often, is the
  world's owner's to say.

## What it does to the light and the air

Two shares of the clear day replace one sun: what still comes straight, and what comes down from the
whole gray sky.

| Falls                    | Sun kept straight, `direct` | Day given back from all sides, `sky`             | Mark       |
| ------------------------ | --------------------------- | ------------------------------------------------ | ---------- |
| Rain 0.5, 2, 10, 50 mm/h | 0.30, 0.12, 0.03, 0.01      | 0.50, 0.40, 0.22, 0.12                           | K, rounded |
| Snow 0.1, 1, 5           | 0.40, 0.08, 0.02            | 0.60, 0.45, 0.30: the white ground gives it back | K          |
| Ash 0.05, 0.6, 4         | 0.70, 0.15, 0.03            | 0.90, 0.50, 0.20                                 | C          |

- **Under a closed deck no shadow has an edge.** The deck: cover 0.5, floor 1.1 km, 2.5 km thick;
  for ash cover 0.1, floor 2.4 km (C).
- **The returned light is three quarters gray.** Under a deck a low sun has no orange left. A share
  too high of the straight sun in ash (0.45) made gold air (E); 0.15 was taken, not looked at since.
- **The deck is lit through the air over its head alone.** Multiply the air's blue
  (`RayleighScatteringScale`) by exp(-top of the deck in km / 8): 0.64 for 3.6 km. Without it a sun
  at 13 degrees left gold under a closed deck: white ball, red over blue, 1.21, then 1.12, for 0.99
  at most (E). Noon was right before, 0.82 under rain and 0.91 under snow, and stays so, 0.85 and
  0.92 (E).
- **A color given to the near air does not mend that light**: 1% under rain, 5% under snow (E).
- **Open the eye**: 0.8 stop for rain, 1.2 for snow, 0.3 for ash. Left to itself, a rainy noon read
  as dusk, its sky at 110 of 255; 157 once opened (E).

**The veil**, per kilometer, before the size of the world:

|      | Law                            | One sees to, at              | Factor for a small world | Then           |
| ---- | ------------------------------ | ---------------------------- | ------------------------ | -------------- |
| Rain | 0.337 x R^0.63 [Atlas 1953, K] | 3.1 km at 8 mm/h, 1 km at 50 | 2.5                      | 1.25 km, 400 m |
| Snow | 4 x R^0.8 (K)                  | 700 m at 1.5, 270 m at 5     | 1.5                      | 470 m, 180 m   |
| Ash  | 3 x R (C)                      | 2.2 km at 0.6                | 2                        | 1.1 km         |

One sees to 3.912 / veil. **Not the full scale of [distance](distance.md)**: at 7.5 a downpour
closed the view at 120 m. The veil goes in the near air, and halves every 160 m upward for rain, 250
for snow, 400 for ash, so that the deck is still read over it (C).

## How it comes and goes

- **The sky first, then the far, then the near.** The deck closes, the hills go one behind the
  other, the first drops fall last. It leaves in the other order.
- 90 s to come and 120 to go for rain, 120 and 150 for snow, 180 and 240 for ash; showers breathe by
  a third over some 70 to 120 s (C). Run, and never watched from end to end.
- **Two clocks.** What falls is seen in real seconds, however fast the day turns. What lies, dries
  and melts goes by the day's clock.
- **Every number glides** by the share of [passage](passage.md), laid last over the air of the
  place. With no weather each number is what it was: compare one picture before and after.
- The server says which, how hard, since when, and a seed. Who comes late then works out the same
  wet and the same snow.

## How it is drawn

**Seen against dark, lost against sky.** A streak hides size / (speed x shutter): 2% for a drop of 3
mm at 1/60 s. So rain shows before a wood, a wall, dark water, and is nothing on a bright sky. Rain
drawn white on the sky is refused.

|      | Size                                                                                | Speed                                                                            | Wind of 5 m/s leans it from upright | Mark |
| ---- | ----------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | ----------------------------------- | ---- |
| Rain | 0.8 to 6 mm; how many of each: 8,000 exp(-4.1 R^-0.21 D) [Marshall and Palmer 1948] | 9.65 - 10.3 exp(-0.6 D): 4 m/s at 1 mm, 6.5 at 2, 9 at 5 [Atlas and others 1973] | 38 degrees at 2 mm                  | K    |
| Snow | 2 to 12 mm, clots over                                                              | 0.8 to 1.5 m/s                                                                   | Nearly level, and it turns          | K    |
| Ash  | Flat flakes, 1 to 8 mm, gray                                                        | 0.3 to 2 m/s                                                                     | The same, slower                    | K    |

1. **A fixed number of drops, never an opacity by hand.** A box of 15 m round the eye holds 12 drops
   a cubic meter, and they are the 12 _largest_ of the real count: over 3.3 mm at 50 mm/h, so seen;
   over 1.5 at 2 mm/h, so hardly. One dial goes from drizzle to downpour.
2. **No simulation**: a mesh of some 50,000 quads whose place is a function of seed and time, moved
   in the vertex shader. One draw a layer, nothing kept from frame to frame (E).
3. **Drawn after motion blur**, or the upscaler averages away what lives one frame. That pass has no
   depth test: the material compares depth itself.
4. **Its light** is that of the spot: the translucent light volume (shade, lamps, fire) and a share
   of the sky. With the sky alone a drop is as bright under a wood as outside.
5. **Three distances**: drops near; far cards to 50 m; past that, the veil alone. Far sheets of rain
   that one sees going by were not obtained.
6. **It ends on something**: on stone a crown of 1 to 3 cm that lives a tenth of a second, on water
   a ring to 10 cm in 0.7 s (K). Splashes drawn high were white spikes (E).
7. **A real fall of snow is hundreds of flakes in view.** At 191 it was a few white dots, refused by
   eye (E); 978 since, not looked at.

## Where it does not fall

**Read what is overhead from above.** An orthographic depth picture round the eye, 72 m a side, 7 cm
a texel, drawn again after 6 m of walk or 20 s:

- **One of what is solid, one of everything.** One alone cannot tell a roof from a crown.
- Under a roof: nothing, and nothing falls past the eave but its drip.
- Under a closed crown: less and later. Some 0.3 falls through at once (C), large drops go on for 10
  minutes after the rain.
- **Rays on collision do not serve**: crowns and eaves have none. Distance fields lose leaves and
  thin roofs.
- If the water is drawn by Single Layer Water, that picture misses it: a third one, of the water
  alone, for the rings.
- **The old pictures stand until the new ones are whole.** They are drawn one a frame, aside, then
  take the place of the old together, with the point they were seen from. Said to be missing while
  they were drawn, they put out the flakes and the snow on every wall for two frames, each time the
  eye had walked 6 m (E). A still picture never shows it: film a walk of 15 m under snow and look at
  it frame by frame.

**Known lie**: it is seen from straight above. Rain that slants does not enter under an eave, and a
wall gives no dry side. Not mended.

Read back in one place: a porch had its roof 11 m over the eye, a brook lay 0.65 m over its bed, 7
to 9% of 20 m round a tree was leaves (E). That a closed room stays dry was not proved by a picture.

## What it leaves is said elsewhere

This skill says how much fell, since when, and what is open to the sky. It has **no depth of snow,
no puddle, no wet stone of its own**: `wet`, `snow`, `ash` are read by each matter.

| What                                                                                        | Page                                                   |
| ------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| The ground: wet, puddles, snow that lies, ash, melting; the one function every matter calls | `weather` of scenario-unreal-vegetation                |
| Leaves that shine, hang, carry snow                                                         | The same skill                                         |
| Walls and ruins: dry bands, runs, snow on a broken head                                     | `look` of scenario-unreal-stone; scenario-unreal-ruins |
| Roofs: gutters, what slides, icicles                                                        | `roof-water` of scenario-unreal-timber                 |
| Rings, a brook in spate, ice                                                                | scenario-unreal-water                                  |
| The slope past which a natural rock holds no snow                                           | `rock-file` of scenario-unreal-cliffs                  |

## Price

At 2560 x 1440 on one card: 0.17 ms for a downpour, snow or ash. The whole frame was 0.2 to 0.5 ms
_shorter_ in rain, since a closed deck costs less than small clouds; in ash the same to 0.4 longer.
266 MB of video memory, not split (E).

## Refused

| The eye sees                                         | Cause                                                      | Mend                           |
| ---------------------------------------------------- | ---------------------------------------------------------- | ------------------------------ |
| A shower in front of the lens and a clear day behind | No veil, sun still whole                                   | `direct`, `sky`, the veil      |
| Blue sky with rain                                   | The deck did not close first                               | The order above                |
| Dusk at noon                                         | The eye was not opened                                     | `stops`                        |
| Orange or gold under a deck                          | Too much straight sun                                      | `direct` down                  |
| Rain in the porch, a dry wood                        | No picture from above, or one alone                        | Two pictures                   |
| Walls bare of snow for a frame or two, as one walks  | The pictures from above emptied while they are drawn again | Draw aside, change all at once |
| Rain leaning one way, smoke the other                | Two winds                                                  | The place's bearing            |
| White lines on the sky                               | Opacity by hand                                            | Rule 1                         |

What was changed and not seen again: [open](open.md).
