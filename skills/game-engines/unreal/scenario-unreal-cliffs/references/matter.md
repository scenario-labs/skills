# The matter

What the wall is colored with. **A color has a cause and a place.** A gray photograph with a tint
over it stays plaster, whatever the shape under it.

## Three scales, each at its true size

| Scale                | Carries                                  | Where it lives                                                |
| -------------------- | ---------------------------------------- | ------------------------------------------------------------- |
| Meters               | Masses, beds, breaks                     | The mesh                                                      |
| 10 cm to 2 m         | Streaks, stains, old and fresh stone     | A photograph of a blank wall, laid on the planes of the world |
| Millimeters to 10 cm | Grain, crystals, hairline cracks, shells | A skin and a fracture picture, projected                      |

A picture never repeats what the mesh has. A photograph with beds, worn on a mesh with beds, draws
beds on beds; with sheets that lean, its level beds cross them.

## The photographs

1. **A blank wall of that rock**, 10 to 12 m wide, in flat light, with water and age on it, and no
   bed and no deep shadow. Its color serves, and for limestone its height too.
2. **A fracture** of 2 to 3 m: cracks, pits, the ochre held in them.
3. **A skin** of 1.3 to 2 m, even, with no shape and no stain. It says what the stone is in the
   hand.

**A rock in beds wears the photograph of a rock in beds, whatever its color.** A granite's wall,
tinted to rust for an ore in beds, read as an animal's hide at 3 m: its mottle is the crystals'. A
red sandstone's wall in its place held at 3, 15 and 60 m (offline pictures, never the engine).

Prepare them with `scripts/living_rock_pictures.py <rock.json> <folder>`. It draws the lichens
itself, from `life`: one picture for all rocks, where an orange one starts, where a pale crust
starts. No photograph of them is asked. A new rock is a file and no line of code. Four words of it
speak of its pictures:

| Word          | Says                                                                                                                                                                                                          |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `photographs` | The folder of its wall, its fracture, its skin, and of the broken stone and earth of its slopes                                                                                                               |
| `take_out`    | What is not the stone's color: shadows its beds drew (`shadow_px`), veins that would come back every tile, uneven light (`even_px`), wide forms in the breaks (`fracture_px`), where a stain begins (`ochre`) |
| `bring_out`   | What is made louder: `grain_px`, finer leaves the relief; `to_px`, the widest mark raised; `colour`, `relief`, how many times; `lips`, how dark under a lip                                                   |
| `life`        | Shells in the breaks; how many lichens, how large, how ragged                                                                                                                                                 |

What is not said takes nothing out. Runs, rust and crusts always stay, and lichens are spread
evenly, so that the share asked is the share covered. **Measure a photograph before you trust it**:
the spread of the log of its light. In marks of 8 to 64 px the canyon wall had 2.1 to 3.5%, the
limestone 6.1 to 6.6: a smear at 15 m. `bring_out` (6, 100, 2.6, 3.5, 0.55) mended it. For a red
rock raise `ochre` (0.5, 0.9 held): every face of it is far from gray. For a rock whose bands the
material draws itself, take them out of the photograph with `even_px` (500). A photograph alone has
no relief: ask a model for its **normal map** and put it beside as `normal.png`. If that model is
billed: unattended, run it only inside a budget or count the task states; otherwise go on without
the map and report its price. The height is then summed from it (0.03 with the color: no streak of
water taken for a rib), the way its green looks is asked of the light, and `wall_height.png` with
its depth is written for the cutter. With no normal map the height is read from the color, good for
a grain alone. A photograph that does not tile is faded into itself. The smoothness it lacks is made
too; `prepare_surface.py` run alone makes nothing and asks for all four, color, normal, height and
smoothness.

- **Give every picture its true size.** Measure it by something known in it.
- **A height read from a photograph is dough at a meter and more.** Remove its wide swellings: 0.7
  of them for limestone. It is sharp only at its rims.
- **A form known again every 2.3 m came from the fracture picture**: no hollow wider than 13 cm was
  kept in it.

**A rock with no bed** is the shortest file: granite and basalt took five photographs and forty
minutes, no line of code.

- `bed_tone` 0, `strata_dip` level, no `layers`: what runs level on them is water, never a bed.
- The normal map of each photograph, given by a model that reads it, is what makes crystals and
  chips at 3 m.
- Say `washed_colour` and `old_colour` darker than the photograph: under a sun of 115,000 lux the
  first try came out pale at 60 m.

## What the mesh tells the material

One color a point, four masks. The meaning is the same for every rock:

| Channel | Says                                                          | Comes from                                 |
| ------- | ------------------------------------------------------------- | ------------------------------------------ |
| R       | A fresh break: 1 is yesterday                                 | Which cutter made the face, and its age    |
| G       | Iron                                                          | Under roofs, in joints, in some breaks     |
| B       | Soil held by a ledge                                          | What looks up and sees the sky             |
| A       | Water: runs below lips, old gray faces, joints, the damp foot | Depth under the last lip, exposure, height |

Points stand farther apart than that on a calm face ([the rock's file](rock-file.md)), and a thread
of water is 2 to 5 cm wide. So the points say **where** water runs, and the photograph says what it
looks like. The photograph of the wall is read **in the world, on the plane a face looks to**, so it
runs on from a piece to the next. Its size is `wall_m` (12 m); it fades here and there into itself,
mirrored and a third larger, elsewhere. To change it, change these words: moving the mesh's
coordinates changes nothing. Under a roof it is faint: no rain ran there. The skin shows, with
ochre. **The mesh's coordinates are the cutter's**: the window of the height picture each face was
cut from, one in two mirrored. A material of your own may read them; a face is not drawn out past
1.4 times where that can be avoided (5 to 7% of a wall was), and an underside has no window.

## The material, cause by cause

One master for every rock: `scripts/unreal/living_rock.py <rock.json> --pictures <folder>` makes it,
and an instance a rock. The words below, in linear color, are in `scripts/unreal/rocks/`, as one
project had them; copy the nearer rock's file. With no sea, `sea_level_m` stays far below.

| Word                     | Says                                                    | Limestone         | Slate                |
| ------------------------ | ------------------------------------------------------- | ----------------- | -------------------- |
| `age`, `age_spread`      | How old a face is; how far one is from the next         | 0.5, 1.15         | 0.5, 1.0             |
| `fresh_colour`           | Broken lately                                           | cream, by default | 0.07, 0.089, 0.112   |
| `washed_colour`          | Washed by rain                                          | ivory, by default | 0.026, 0.0395, 0.058 |
| `old_colour`             | An old face                                             | gray, by default  | 0.041, 0.056, 0.058  |
| `bed_tone`, `bed_m`      | How far a bed's tone is from the next; over what length | 1.0               | 0.45, 26 m           |
| `iron`, `honey`          | What joints bleed                                       | 1.0, 0.6          | 1.5, 0.6             |
| `film`, `algae`          | What water leaves: dark film, green                     | 0.8, 0.35         | 0.65, 0.35           |
| `chroma`                 | How loud the photograph of the wall speaks              | 0.7               | 0.8                  |
| `fracture`, `fracture_m` | The small breaks                                        | 1.0, 2.3 m        | 0.9, 2.9 m           |
| Lichens: orange, pale    | Share of the wall where each can live                   | 0.09, 0.2         | 0.06, 0.035          |

**Nought by default**, asked only by the rock that has it:

| Word                                           | Says                                                                                   | Slate                                     |
| ---------------------------------------------- | -------------------------------------------------------------------------------------- | ----------------------------------------- |
| `sheet_told`, `sheet_way`                      | Bands of color follow the sheets, not the height; the way the sheets look in the world | 1; (-0.464, 0.803, 0.375) north, east, up |
| `ends_tint`                                    | The torn ends: dull and lighter                                                        | 1.25, 1.28, 1.28                          |
| `vein`, `vein_m`, `vein_wide_m`, `vein_colour` | Quartz across the sheets                                                               | 1; every 5 m; 8.5 cm; pale gray           |

| Word, for a red canyon                                                                | Says                                                                                                                                                                                                            | `red_sandstone.json`                 |
| ------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------ |
| `layers`; `layer_m`, `layer_sets_m`, `layer_dip_deg`, `layer_way_deg`, `layer_deep_m` | The thin leaning layers of a sandstone the wind laid, in color and in relief: a middling layer, a middling set, the lean (0.6 to 1.4 of it), the bearing it leans to and its contrary, how far a rib stands out | 0.9; 2.4 cm; 1.9 m; 20; 65; 1.2 cm   |
| `layer_edge_m`, `layer_far`                                                           | How wide the edge of a layer is; how loud bundles of some 25 layers are                                                                                                                                         | 4 mm; 0.8                            |
| `chips`                                                                               | The wall photograph's marks are chips, not water. Nearer than 8 m they are dough: the fracture picture draws them at the same places, and hides part of the layers. Stains and varnish become specks            | 1                                    |
| `varnish`; `varnish_m`, `varnish_long_m`, `varnish_colour`                            | A dark skin in curtains, 0.3 to 2.6 of `varnish_m` wide, dense here and none there; never on a fresh break nor under a roof                                                                                     | 0.92; 1.2 m; 38 m; 0.05, 0.02, 0.011 |
| `scar`, `scar_from`                                                                   | How much of a break told by the mesh's red is seen as `fresh_colour`; from which red                                                                                                                            | 0.85; 0.27                           |
| `fracture_gather`                                                                     | The small breaks in patches, calm stone between                                                                                                                                                                 | 0.9                                  |
| `film_colour`                                                                         | What water leaves. Its default is a blue gray, for a pale rock                                                                                                                                                  | 0.07, 0.03, 0.018                    |
| `bands`; `band_m`, `band_drift_m`, `band_pale`, `band_dark`                           | Bands of color that follow the beds softly                                                                                                                                                                      | 0.25; 2.4 m; 0.5 m                   |
| `salt`; `salt_to_m`, `salt_colour`                                                    | Pale salt near the foot                                                                                                                                                                                         | 0.3; 2.5 m                           |

What was seen, on a wall of red sandstone 60 m high:

- **Layers off**: blank stone at 3 m, whatever the mesh. `bands` cannot stand for them: at 0.16 m
  they are ruled lines at 60 m and nothing at 3. From further the eye is given fewer and wider ones,
  each with the same crisp edge: thin ones blurred are a smear. No ruled line was seen at 60 m.
- **`layer_way_deg` square to the wall's look, within some 30 degrees**: looked at end on, leaning
  layers are level.
- **Varnish multiplied by a noise is camouflage**, patches as wide as they are tall. A number a
  curtain says whether it hangs, where, how wide and how long. Of one width and one start they were
  a bar code.
- **A varnish near black is navy in the shade**: it gives back the sky more than its own color. Keep
  its blue under a quarter of its red; the material makes it shine less.
- **Scar off**: the arches are no paler than the wall. The cutter gives their backs a red of 0.35 to
  0.65, not 1, and an `age_spread` of 1.15 is as wide as that: it hid them. 0.75 held.
- **The grain was fur**: the wall's own normal map at full strength. At 0.3 its chips went too. Take
  the grain alone out (`grain_px`), and leave 1.
- **`top_amount` 0 is nought**, on the soil the mesh tells too.

Salt reads the height over the wall's foot, told by the laying. `dark_sandstone.json` is the same
rock darker, in beds, its varnish shorter.

`sheet_way` is the first plane of the rock's file: for a dip _d_ falling to the bearing _b_,
`(sin d cos b, sin d sin b, cos d)`. **Change both together.**

- **Age**: a scar is fresh, its neighbors gray. A fresh patch painted on stone that is not broken is
  plaster.
- **Rust**: `iron` 1.3 with `honey` 0.6 was orange paint on a red ore; 0.65 with 0.25 was rust
  (offline pictures). The photograph was changed in the same step: try yours one word at a time.
- **Bed**: a slow change of tone from a bed to the next, small. In slate, 11 m at full strength
  striped the wall at 60 m; 26 m at half strength held.
- **Iron**: under roofs and in joints, never over a whole wall, unless the rock is red.
- **Water**: comes down from lips in groups, some a meter long, some ten, here and not there. Wet
  stone is darker and shines more.
- **Shade**: more gray, more film, more moss; dry stone and ochre under a lip.
- **Life**: orange lichen in the sun near salt, pale crusts on old faces; moss where a ledge holds
  soil.

## The slopes between walls

A soft bed is ground, and wears a material of its own: `scripts/unreal/slope_ground.py`, by the word
`slope` of the rock's file. Two broken stones and an earth, each at its true size, their own mean
taken out and the rock's color put in. Coarse stone goes to cones, gullies and patches; fine stone
where it is steep; earth where it is gentle; bare rock where a rib stands out. `bands` tints the
soft bed by height, each band of another thickness. What a point is, the planner says in the colors
of the ground's points: red a soft bed, green rubble, blue a gully, alpha nought under water.

## In the engine

`scripts/unreal/import_rock.py <folder> --material <instance>` does what follows; `--check` measures
the collision. A piece made again is imported over the one that stands, and the walls that wear it
keep it; a mesh it did not make is refused without `--overwrite`.

- Import with the file's own normals: recompute none, or the split at the breaks is lost. Turn
  Nanite on. Keep the vertex colors and the coordinates.
- Collision from the mesh's own triangles. On one plot, 868 rays fell 4 cm from the mesh for the
  middle one.
- The masks are data, not color: no curve is applied to them.
- Full weight for the fallback mesh where shadows, rays or collision read it.

## Judge it in the game's light, or not at all

- **A studio picture in gray light says nothing of color.** Judge in the level, at the hours of
  play, in sun and in shade.
- **The exposure hides the albedo.** A wall that fills the picture comes out near 140 of 255,
  whatever its true lightness. Judge it beside the ground, the grass and the sky.
- **A red rock has a target**: lit stone on three photographs, in linear light, green over red 0.46,
  blue over red 0.30, luminance 0.30 to 0.33. The picture is paler than the words: 0.42 and 0.33 in
  `washed_colour` gave 0.47 and 0.28 at 3 m.
- **Saturation in the sun**: 0.15 to 0.17 for the limestone; 0.20 to 0.25 looked painted.
- **A bluish tint for white rock turned every shade navy.** The sky already makes shade blue.
- **Look at the whole of the pixels**: `--command r.ScreenPercentage=100`. Unsaid, Unreal draws 1440
  lines from 900, and a fifth of the finest contrast is gone.
- **Say sharpness as a number**: the contrast in marks of 2 to 8 pixels on a lit face, beside a
  photograph. Red sandstone, before and after: 9.5 to 16% on a scar at 3 m, 3.6 to 15% at 15 m, 11
  to 18% at 60 m; two photographs of canyon walls, 21 to 25%.
- **Change one word, take the same eye twice.** Two runs of one picture differ by up to 1 of 255 a
  pixel.

## What it cost

The words of the red rock added 0.14 ms (7.12 to 7.26) on a wall that fills 2560 by 1440 at 3 m; its
sharpness 0.2 ms more at 3 and 60 m, 0.35 at 15 m, by no one word of it.
