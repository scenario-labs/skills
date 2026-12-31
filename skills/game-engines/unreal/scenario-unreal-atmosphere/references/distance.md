# The air by distance

What makes a hill look far is not that it is small but that air stands before it. The figures of
contrast here are **computed** by `air.py table`; the looks were seen in the game.

## 1. The size of the world

A game's valley is 2 km wide where a real one is 15. With a planet's air, 97% of a rock's contrast
is left at 1.5 km: everything stands at arm's length, and the country is a model on a table. So one
kilometer is read as several: `aerial_distance_scale`, the first number to set, and the same for the
whole world.

- `python air.py scale <width of a common valley, m>` gives it. It aims at 72% of contrast kept
  across that valley at noon. From 68 to 77% held by eye.
- The project it was tuned on has 7.5 at noon and up to 9 in the evening, for valleys near 1.5 km.
  At 9, facing a low sun, a landmark was close to lost: the evening is where to be careful.
- A world at true size wants 1.

## 2. What stands in the air

Haze is grains so small that they float: smoke, pollen, salt, dust. Each takes light out of the look
and puts sky in its place.

    scattering = background x growth(humidity) x haze
               + salt x exp(0.16 x wind in m/s)
               + dust + ash

- **Damp makes haze.** Grains drink: growth = ((1 - humidity) / 0.5) ^ -0.5. At 91% of humidity, the
  dawn's, a haze stops more than twice what it does at 50%, the noon's. That is why a morning is
  hazy and why no file says an hour.
- **Wind makes salt.** Surf throws it up; at 10 m/s there is five times what there is in a calm. A
  sea haze is stronger in the windy afternoon.
- **Dust and ash take the blue** instead of sending it back. So far planes go brown, and the sun is
  red. This is their whole color: no tint is laid on the fog, whose own two colors stay black.

Contrast left = exp(-stopped per km x scale x km). A black thing on the sky is lost at 2%; a
silhouette with a form wants 5%.

## 3. How high the land stands

Air thins by exp(-height / 8 km), and the blue of the distances with it. `high_km` says at which
height the land is _meant_ to be, whatever its height in the map. `haze` (0.1 to 2) says how clean
the background is: air come from cold or mountains holds a fifth of a farmed country's.

**Both are needed to tell a dry steppe from a farmland.** Two airs that differ by damp alone are one
picture. Seen: with `haze` 0.35 and 2 km the steppe still read as the fields' air; at 0.2 and 3 km
it parted. Red over blue of the far planes: 0.59 against 0.78 at noon, 1.03 against 1.64 at dawn.

## 4. The sky overhead

Said along the ground alone, the scale leaves every sky with the thin air of the poles, and eight
airs share one blue. `aloft_km` says how high the matter is mixed; it is multiplied by the world's
scale too.

| `aloft_km` | Air                              | The sky                        |
| ---------- | -------------------------------- | ------------------------------ |
| 0.3 to 0.4 | Cold, still, snow                | Deep blue, black-edged shadows |
| 0.5 to 0.6 | Hills, woods                     | Ordinary                       |
| 1.2        | Mixed country air, salt, marsh   | Pale, shade lighter            |
| 3          | Fine ash, that climbs far higher | Dull, the sun a disk           |

- It does not move near things: only the column over one's head.
- It is taken from the noon. The dawn's damp lies low, and adds nothing overhead.
- A deep veil lights from round the sun as well as from it: shadow edges soften
  (`ShadowSourceAngleFactor`, from 1.2 in hills to 6 in ash).
- Fine smoke throws light less forward than haze (0.6 against 0.8), so its sun has a hard edge and
  little glare.

Depths overhead outdoors, to compare with `table`'s "overhead": the poles 0.03 to 0.05, clean
country 0.1, a windy coast 0.15 to 0.3, desert dust 0.4, smoke 1.

## 5. What an air may not do

`air.py check` refuses it when, at the worst hour of the whole day (it looks at every tenth of an
hour; `table` prints four):

- a thing named in `stands_out` keeps less than 5% of its contrast at its distance;
- a rock at 300 m keeps less than 85%, unless the air says `closes_view`;
- `sun_through` stands beside dust or ash: the atmosphere already dims the sun by them.

## 6. Air first, then what is not drawn

What the air already hides may be drawn coarser or not at all; `table` says where. Never the other
way: a haze thickened to cover a hole is seen as one.
