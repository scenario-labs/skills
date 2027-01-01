# Shafts and clouds

## A beam is near air with dark beside it

Outdoors one sees a sunbeam because damp, pollen or dust hangs where it passes, and because what is
behind and beside is dark. Take away either and there is no beam. So a wood that shows beams is not
a foggy wood.

**Under closed crowns, 0.003 per meter draws beams**, thinning by half every 25 m upward. Seen:

| Per meter      | Result                                                   |
| -------------- | -------------------------------------------------------- |
| 0.0014 or less | No beam                                                  |
| **0.003**      | Beams; a trunk at 60 m keeps four fifths of its contrast |
| 0.004          | Beams, and the end of the wood is lost: the gray veil    |

`crowns` puts that air under closed crowns alone, by the mask of the wood, so a glade and the field
beside stay clear.

- **Where to look**: deep in the wood, ground level for 25 m around, the sun about 40 degrees off
  the look, tilted up some 14 degrees. Twelve of sixteen looks chosen so held clear beams. At the
  edge of a glade, none: the sky behind drowns it.
- **The gap**: about 2 m. One beam, and the next thirty steps on, is a wood; beams everywhere are a
  stage.
- **The grid must reach less far.** The volumetric fog has 128 slices in depth. Over 240 m they draw
  a beam 2 m wide at 40 m; over 640 m they do not. So the reach is 240 m under crowns, and 640 m
  where a mist or a laid bank must show.
- **One lobe for two looks.** `fog_scattering` near 0.55. Higher makes a glare facing the sun and
  nothing from the side. Choose it on the two pictures together.
- In a gorge: 0.0008 per meter, halving every 60 m, for one blade from rim to river. Computed; no
  picture of it is on record.

**Not taken**: the light shafts drawn over the screen (a filter: they shine through what they should
not), heterogeneous volumes (their price).

## A wood's mist is another thing

Morning mist in a wood lies on the floor (`mist` 0.006, halving every 6 m). It comes and goes; the
near air stays. Both together at dawn: 55% of contrast at 60 m, computed.

## Clouds

A cloud says how damp the air is and how it moves. Its floor is the height where rising air has
cooled enough: low when the ground's air is damp, high when it is dry.

| Sky                         | `clouds_km`: floor, thickness | `cover`  | Of what air                                           |
| --------------------------- | ----------------------------- | -------- | ----------------------------------------------------- |
| Small fair clouds           | 3.2, 3.5                      | Not said | Any fine day                                          |
| Heaps that climb over hills | 2.4, 4                        | -0.12    | Damp country by day; at 0 this one was closed at noon |
| Low gray cover that opens   | 2.6, 3.5                      | 0.12     | A marsh                                               |
| Low sheet, half dissolved   | 1.4, 1.4                      | Not said | The sea's own                                         |
| A few high streaks          | 7, 1                          | Not said | Dry and cold: dry air makes no heap                   |
| Over ash                    | 4.2, 2.5                      | Not said | Heat lifts it                                         |
| Closed, no shadows          |                               | 0.6      | Rain weather: the dial's end, no air here wears it    |

- Heights are the engine's kilometers; the distance scale does not touch them. The heights and
  covers were chosen by eye on the engine's simple cloud material; `cover` is that material's
  `Cloud_GlobalCoverage`, and another material has another dial.
- **Clouds must shadow the ground**: it is what makes a wide view live. Turn on the sun's cloud
  shadows; what to cut there: [price](price.md).
- **Clouds drift.** Two pictures of one air a moment apart differ by 2 to 10 of 255 in the sky.
  Compare ground and means, never pixels.
- One cloud material shows at a time: at a border, materials change with the region seen most,
  numbers glide.
