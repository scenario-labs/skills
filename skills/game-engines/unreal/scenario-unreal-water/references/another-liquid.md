# Another liquid: one file

E, O, S, K, C: as in the [entry page](../SKILL.md).

**What a liquid is, is a file. How it behaves is the same law for all.** Lava is not an effect: it
is a liquid a million times as thick as water, hot, with no air in it. Put those numbers in and the
engine stops splashing by itself.

Seen in the engine: clear water, silt (its thrown light), salt; lava and tar on falls of 10 m.
Offline: peat, mud. Milky and glowing waters: written, never laid.

## The file

[glacier_milk.json](../assets/sample/glacier_milk.json) is one filled in, never laid.

| Group    | Field                                                                                                 | Unit                    | It decides                                                            |
| -------- | ----------------------------------------------------------------------------------------------------- | ----------------------- | --------------------------------------------------------------------- |
| `look`   | `travel_cm`                                                                                           | cm for red, green, blue | How far light goes before 37% of it (1/e) is left: the color by depth |
|          | `scatter_cm`                                                                                          | the same                | How far before it is thrown aside: small is milky, great is clear     |
|          | `roughness`, `specular`                                                                               |                         | Mirror; specular = share reflected face on / 0.08: 0.255 for water    |
|          | `white`, `thin`                                                                                       | color                   | Its foam, thick and thin                                              |
|          | `ripple_m`, `ripple_slope`, `ripple_m_s`                                                              | m, slope, m/s           | Its small waves                                                       |
| `body`   | `density_kg_m3`                                                                                       |                         | Weight: how it strikes, what floats                                   |
|          | `viscosity_pa_s`                                                                                      | Pa s                    | Splash or creep: the great dial                                       |
|          | `tension_n_m`                                                                                         | N/m                     | Size of drops                                                         |
|          | `yield_pa`                                                                                            | Pa                      | The push under which it does not move                                 |
| `foam`   | `share`, `life_s`, `drift_share`                                                                      |                         | Air it takes; how long the white lasts                                |
| `heat`   | `at_c`, `glow`, `crust_s`                                                                             |                         | Light by heat, a skin that darkens                                    |
| `glow`   | below                                                                                                 |                         | A cold light                                                          |
| `leaves` | `kind`, `darkens`, `line_m`                                                                           |                         | What it leaves on what it wets: film, salt line, silt, stain, crust   |
| `person` | `drag`, `floats`, `burns_s`                                                                           |                         | What it does to a body                                                |
| `from`   | one line a field (`body.yield_pa`), or one for a whole group (`foam`) when one source gives all of it |                         | **Its source, or the word "chosen"**                                  |

A number with no `from`, its own or its group's, is refused. Read the file for it by hand before
anything is made: no checker ships yet ([open](open.md)).

## Its travel, worked out before it is laid

What is left of the bed's light at a depth is exp(-2 x depth / travel), color by color (K). The sea
of one project, before and after its mend (E: emerald stones, then stones of their own hue to half a
meter, a plain green past one):

| Travel, cm: red, green, blue | Bed left at 50 cm, % | At 200 cm, % |
| ---------------------------- | -------------------- | ------------ |
| 30, 150, 186: false          | 4, 51, 58            | 0, 7, 11     |
| 110, 150, 130: held          | 40, 51, 46           | 3, 7, 5      |

- Do this sum for sand, wet wood and stone at 10, 50, 200 and 600 cm. A bed that has lost its red
  and kept half its green glows: no fault of depth, foam or exposure.
- **Move the scattering of each color in the same share as its travel**: the open water then keeps
  its color to the third figure, and the bed is gone at 6 m as before.
- One sea, one set of numbers. A world put together from regions takes them from one of them: say
  which.

## Viscosity and density, the two one can hold

| Turn                              | Law                                                                                                                                                                                                                                       | One sees                                         |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| **Viscosity**, 0.001 to 1000 Pa s | Small relief goes first, then the spray, then the white (air taken / (1 + mu / 0.05)), then it holds as one smooth sheet. Thrown while q x density / mu is over 30; under, a film that clings, thick by (3 mu q / (density x 9.81))^(1/3) | Water, oil, honey, lava                          |
| **Density**                       | Drops smaller as its power -0.6; spray farther as its cube root; last speed as its root                                                                                                                                                   | A heavy one strikes harder and finer             |
| **Tension**                       | Drops as its power 0.6                                                                                                                                                                                                                    | Low: a dense fine veil. High: great drops, holes |
| **Air**, `share`                  | 0: clear to the foot. 1: the sea                                                                                                                                                                                                          |                                                  |
| **Silt**, g/L                     | 2 a stain, 20 ochre foam, 100 brown to the foam, 600 a mud that no longer breaks. c g/L adds c x (1 - 1000 / 2650) to the density and takes viscosity x exp(22 c / 2650) (S, from memory)                                                 |                                                  |

On one stretch of a clear brook, **one number changed at a time** (O): 0.1 Pa s, foam on 13% of it
where there was 41; tension 0.02, 68%; no air, none; 1 Pa s with a yield of 8 Pa, a twelfth of the
flow, at 0.09 m/s for 0.86.

**It changes the flow a bed carries**: a thick liquid fills it, creeps and has no wake. Work out its
flow again, never keep the river's.

## The family

| File      | Travel, cm                | Body                          | It looks                            | The trap                                                           |
| --------- | ------------------------- | ----------------------------- | ----------------------------------- | ------------------------------------------------------------------ |
| **Clear** | 270, 1000, 760            | 1000 kg/m3, 0.0013 Pa s       | [River](river.md)                   | Brown added to it turns pools yellow                               |
| **Peat**  | 130, 50, 10               | The same; foam lasts a minute | Tea; black where deep               |                                                                    |
| **Silt**  | 155, 90, 25; thrown at 29 | The same                      | Ochre, no bed past a hand           | Without thrown light it is only dark                               |
| **Salt**  | 110, 150, 130 (by eye)    | 1026; foam 3.9 s              | The sea                             | Its red is not nature's                                            |
| **Mud**   | 0.6, 0.4, 0.2             | 1600, 3 Pa s, yield 20        | Leaps, closed by its own dirt       |                                                                    |
| **Tar**   | 0.05, 0.03, 0.02          | 1050, 200 Pa s                | A black mirror, slow; nothing white | Noon makes it gray: judge by its reflections                       |
| **Lava**  | 0.1                       | 2650, 1000 Pa s, yield 10     | Dark plates, bright seams           | Below                                                              |
| **Milky** | Far, thrown near          | As water                      | Pale, blue green, no bed            | A white scattered alike is paint: let blue be thrown a little more |

## Lava

- **Viscosity 1000, not 100**: at 100 a meter of it runs at 8.6 m/s on 1 in 10; true ones do 1 to 2
  (S [37]).
- **Its color is the age of its skin**: 801 - 61 x ln(seconds) C, capped by its heat: orange for a
  second, dark red at ten, black in half a minute (S [37]). So it is bright only where it tears: at
  a lip, a narrow, a seam. An even orange river is a cartoon.
- Light by heat, Planck's: some 3,100 cd/m2 at 1150 C (K).
- **It never splashes.** Over a cliff it is one skin that clings, 0.15 m thick at 0.19 m/s in the
  one made; tongues that join, swell and heap at the foot.
- **A lake of it**: plates born at the source, older toward the shore and piled there, that go under
  at the outlet; it drifts at 0.15 m/s by its own heat (C).
- It lights what is round it, and steams where it meets water. The bed it leaves is black rock: tell
  who makes the ground.
- Does not hold: grayer than wanted at noon; a hard notch where two tongues join.

## A water that glows

Only with a cause in the place's `law` (scenario-unreal-environment, page `fantastic`). The fields
are those of `glow` in scenario-unreal-atmosphere, page `dark-places`. **`glow` and `heat.glow`: one
or the other.**

```json
"glow": {"colour": [0.0, 0.45, 1.0], "cd_m2": 3, "where": "depth", "beat": [0, 0, 1],
  "wakes": {"by": "flow", "times": 12, "rise_s": 0.05, "fade_s": 0.8, "reach_m": 0.3}, "lamp": null}
```

- `where`: `depth` grows with the water crossed; `foam` where it shears, as plankton does in a wave
  (blue, near 475 nm, a tenth of a second a cell; S, an extract).
- **Never the whole surface: the dark between makes the light.** 0.5 to 3 cd/m2 for a pool (C); by
  day nothing is seen of it.
- **The engine lights a water's body by the sun and sky alone** (S, its source): a lamp sunk in it
  makes no halo. The liquid's matter draws the halo; the bed glows if the pool must light the room.
- Not made, not priced.

## A new one, in an hour

1. Name the nearest above. Copy it; change only what is not the same, each with its `from`.
2. Its flow through the bed again; its behavior again. Read the words: does it still leap?
3. On a bench: a fall of 4 m, a pool of 2 m, a stone, beside clear water, one light.
4. What it does to its bank: stain, crust, dead ground. A liquid that leaves no mark was put there.
5. The count of things touched outside the file. It should be none; what is not is a fault of the
   method, to be written.
