# Faults

One line each: what is seen, its cause, its mend. Measure before changing: [judging](judging.md)
says how.

## Color

| Seen                                                                      | Cause                                                                                                     | Mend                                                                                                                               |
| ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Mist brown at noon, orange at dawn                                        | The engine lights it by the bare sun alone                                                                | Take the sun away by what the mist stops, give it back as daylight: [mist light](mist-light.md)                                    |
| Orange soup all round a low sun                                           | The whole forward glow kept, or `fog_scattering` too high                                                 | Half of the glow; read it at 0, 45, 90 and 180 degrees                                                                             |
| A dawn mist with no sun in it, even all round                             | The forward glow lost                                                                                     | The 0.28 of [mist light](mist-light.md), under a low sun                                                                           |
| Lilac or violet mist                                                      | Green under what daylight has; or a tint                                                                  | Hold green at the daylight's line; take `colour` out                                                                               |
| Everything past 20 m wears one color                                      | A tint on the fog                                                                                         | White grains: `colour` out, the fog's own two colors black                                                                         |
| Evening twice as red as it should be                                      | A warm sun set by hand under an air that reddens it                                                       | One temperature at all hours                                                                                                       |
| A second small sun on the horizon, right under the true one               | The sun's shine on far water too smooth: gone when the sun's light is put out, there with the fog out (E) | The water's: far off, the waves no longer drawn go into its roughness (scenario-unreal-water)                                      |
| **A purple dusk**: sky, mist and every white thing, sun under the horizon | The engine's ozone, 4.6 times too weak in red                                                             | `OtherAbsorption` and its scale in the SkyAtmosphere component: [reference light](reference-light.md)                              |
| Magenta ground at dusk                                                    | The sun lights the ground after it has set                                                                | Ground and sky lose the sun apart: [passage](passage.md)                                                                           |
| Foam, snow or chalk cream or gray; shade blue on pale rock                | The matter, or the light: the white ball beside it tells, within 10%                                      | [Reference light](reference-light.md), its last part. Ball cool in shade on grass is right; blue on sand: no light from the ground |
| **Shade lilac or violet under trees**                                     | The crowns are not in the rays' scene: the whole blue sky falls through a roof that is drawn              | Keep them in ray tracing: [shade](shade.md)                                                                                        |
| Shade under a lone tree with no green                                     | Nothing, under a thin crown: none is due                                                                  | Leave it: [shade](shade.md)                                                                                                        |
| Open shade very blue, the ball beside it as blue                          | Nothing: a clear sky is that blue                                                                         | Leave it. [Shade](shade.md) gives the numbers                                                                                      |
| Every white cream at noon                                                 | The sun at its own 5,800 K in a picture white at 6,500 K                                                  | The picture's white, paid in the sun: [reference light](reference-light.md)                                                        |
| Ash air mauve once noon is white                                          | It takes too little blue                                                                                  | `sent_back` of ash, the same page                                                                                                  |
| Ash air still blue far off                                                | Ash said as density only                                                                                  | Ash absorbs, blue most: `ash`, not more haze                                                                                       |
| Snow gray, the ball gray too                                              | The eye does not know that the land is light                                                              | `land_albedo` 0.8                                                                                                                  |
| A bright country washed out                                               | Haze or an open eye taken for light                                                                       | Less in the air, never more exposure: [airs](airs.md)                                                                              |
| Summit cloud a white blob in ash                                          | The field does not know what lies between it and the eye                                                  | Not mended: [open](open.md)                                                                                                        |

## Depth

| Seen                                        | Cause                                                         | Mend                                                    |
| ------------------------------------------- | ------------------------------------------------------------- | ------------------------------------------------------- |
| The valley is a model on a table            | A planet's air over a small world                             | `air.py scale`                                          |
| All planes at one distance                  | The same, or the sun behind the look                          | The scale; then a sun from the side                     |
| Milky from 50 m on                          | Near air or fog where there should be none                    | `near` out; the first layer's density to nothing        |
| Gray veil through a wood                    | Near air over 0.003 per meter                                 | Down to it; `crowns` in place of `near`                 |
| Two regions, one picture                    | They differ by damp alone                                     | `haze`, `high_km`, `aloft_km`                           |
| Every sky the same blue                     | Nothing said overhead                                         | `aloft_km` in each air                                  |
| The landmark is lost toward the evening sun | Scale or salt too strong at that hour                         | `check`; hold the evening's curve down                  |
| A flat brown sheet seen from the heights    | A cloud laid at the height of the eye                         | Lift its floor over every lookout                       |
| A dark band on the horizon                  | Seen in the past, cause never found; not seen with these airs | Compare an air with mist and one without, from the side |

## Shape of a mist

| Seen                                          | Cause                                                                                              | Mend                                                   |
| --------------------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| A ruled line across the picture               | The mist's top at the eye, thinning too fast                                                       | `half_m` 5 or more; `over_m` lower                     |
| A line at the ankle, long smears              | A sheet thinner than a slice of the grid                                                           | Chest height, or nothing                               |
| No mist at all, no error                      | No ground file for that square; or a dry air; or a flat land                                       | Make the file; log its absence; `damp`; `everywhere`   |
| Mist on a hilltop                             | The floor read at the lowest point, or set by hand                                                 | `hollows.py`                                           |
| Mist all day in a dale                        | `all_day` left in                                                                                  | Out: humidity takes it away                            |
| Mist steps at a border                        | The neighbor's ground not read as far as the softening goes; or a file made before that ground was | `--margin 420`; make both again                        |
| Brushed metal, odd spheres of white           | **Old fog actors in the map**, laid by code that is gone                                           | List and count every fog actor before judging a matter |
| A mist white from inside and black from above | Its share of sun taken at the floor                                                                | Half a halving under the top at most                   |

## Light

| Seen                                                                                               | Cause                                                                                             | Mend                                                                                                    |
| -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| No beam                                                                                            | Too little near air; a bright ground behind; the grid reaching too far; the eye at a glade's edge | 0.003; deep wood; 240 m; 40 degrees off the sun                                                         |
| Beams smeared wide                                                                                 | Slices too long                                                                                   | Reach of the grid down                                                                                  |
| Beam facing the sun, nothing from the side                                                         | `fog_scattering` too high                                                                         | Choose it on both pictures                                                                              |
| **Fog glows in a room or a cave**                                                                  | An emissive volumetric fog                                                                        | The fog's own inscattering color, seen by the sky's capture                                             |
| Mist lit as from below the ground                                                                  | The sky captured under the mist's floor                                                           | Capture at the eye, by steps of 4 m                                                                     |
| White mist turned gray                                                                             | The free eye                                                                                      | `mist_stops`                                                                                            |
| Laid bank darker or warmer than the mist beside it                                                 | Its material takes the bare sun                                                                   | `White`, `Returned`, `SunPath` told by the sky                                                          |
| Laid banks vanish when the air is clear                                                            | The engine drops the fog pass when density falls to nothing                                       | Keep a trace: 2e-8                                                                                      |
| Shadows swim as one walks                                                                          | A sun's bearing blended by region                                                                 | One path for the world                                                                                  |
| **A pane of blur one walks through at a cave's mouth or a door**; mist and water missing behind it | Not the light: an unseen sheet that writes its depth, the sea's first                             | [Dark places](dark-places.md), "The eye"; scenario-unreal-water, page `engine`, "The sheet nobody sees" |
| The picture flares, or goes black, on the way in or out                                            | The exposure changes faster than the light does                                                   | Bounds along the way: [dark places](dark-places.md)                                                     |
| Sky pumps                                                                                          | Exposure free, bounds too wide                                                                    | A floor on the exposure by hour                                                                         |

Rain, snow and ash that look false: [weather](weather.md), last part. A cave black, gray or lit from
nowhere: [dark places](dark-places.md).

## When a mend changes nothing

- The map was not laid again, or the material not compiled again.
- The picture does not show the thing judged. Twice a summit's cloud was "judged" from eyes where
  none stood.
- Another value wins: a post-process volume, a curve that is `held`, a console variable.
