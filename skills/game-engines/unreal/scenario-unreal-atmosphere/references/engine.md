# The engine's part

Unreal Engine 5.9. `python air.py set <air> <hour> pool= level= eye= ground= crowns=` prints every
value named here for one hour and one spot, for a sun over the horizon.

## Components of one sky

One actor, all movable: directional light _Sun_ (atmosphere light 0), directional light _Moon_ (1, a
lower forward priority), `SkyAtmosphere`, `SkyLight` with real-time capture and its lower half not
black, `ExponentialHeightFog` with volumetric fog, `VolumetricCloud`, an unbound post-process for
the exposure. A map holds **one**: a second fog or sky left by a template fights it.

## With no C++

One hour, one spot: type what `set` prints into the components. Far air, sky, clouds, near air and
beams hold everywhere. A mist holds in one hollow, at one eye height: enough for a picture, a menu,
a small level. Most values have a setter that Blueprint or editor Python can call; this was not
tried here.

## What must be C++, and why

A sky actor that ticks, in the game and in the editor's viewport.

| It does                                                                            | Because no component does                                          |
| ---------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| Reads curves by hour, sums the airs by share                                       | A component holds one number                                       |
| Reads the ground file where **the camera** stands, sets the mist's floor and share | The height fog has one height for the world                        |
| Dims the sun by the mist over the eye and gives it back                            | The engine follows light to one drop: [mist light](mist-light.md)  |
| Asks the atmosphere for the sun's transmittance                                    | `GetAtmosphereTransmitanceOnGroundAtPlanetTop` is C++ (spelled so) |
| Moves the sky's capture with the eye                                               | It captures where it stands                                        |
| Tells each laid field its light                                                    | A volume material knows the grid's sun alone                       |
| Moves sun and moon, their twilight                                                 | [Passage](passage.md)                                              |

Each step: hour and place; the mix; sun and moon; the mist at the eye; the atmosphere; **then** the
daylight, read through the atmosphere just set; then the fog, the fields, the clouds, the exposure.
Do nothing when none of these has moved: the hour, the shares, what the ground file says there,
**the height of the eye** (by 0.25 m). An eye that climbs at a fixed hour leaves the mist.
[air.py](../scripts/air.py) is the reference: `mist_at`, `daylight`, `settings` are the functions to
write again. Test yours against what `set` prints, with `through=` given your engine's
transmittance. Its own slab of air is an approximation, worst under 10 degrees.

## Where the numbers go: what is not obvious

- **Color of the fog**: `r.SupportSkyAtmosphereAffectsHeightFog=1` in the project's settings, and
  the fog's two own colors black. It then has the sky's. The one thing ever written there is the
  mist's returned light.
- **Sun in the mist.** Three places take it, each by its own number: ground and leaves by the
  light's `DiffuseScale` and `SpecularScale` (`direct`); the grid by `VolumetricScatteringIntensity`
  (`seen`); the plain fog past the grid by the atmosphere's `HeightFogContribution` (`seen`). That
  last one scales the sky's color too, so give it back by its inverse in
  `SkyAtmosphereAmbientContributionColorScale`. Keep the sun's `Intensity` whole: the sky is lit by
  it.
- **Colors printed by `set` are linear.** `GroundAlbedo` and `VolumetricFogAlbedo` are 8-bit sRGB
  colors: convert (`ToFColor(true)`), or a white mist comes out dim and tinted.
- **Units of the height fog**: a density of 1 stops 0.048 per meter. A falloff of 1 halves it in 10
  m, so falloff = 10 / `half_m`.
- **Grid and plain fog do not agree** by themselves: extinction scale 0.961.
- **No near air at all**: cut the plain layer (`FogCutoffDistance` 1 cm), extinction scale 0, and
  keep a density of 2e-8, or the engine drops the pass and laid fields vanish.
- **Grid**: `VolumetricFogDistance` 24,000 or 64,000 cm, start distances at 0. Laid fields begin to
  fade at 60% of that reach.
- **Ash and dust**: `MieAbsorption` is a color with its strongest channel at 1, `MieAbsorptionScale`
  its strength. Without dust: 0.000444, the engine's.
- **`SetAerialPespectiveViewDistanceScale`** is spelled so in the engine.
- **Set by steps** what makes the engine build a light again: the scales of diffuse and specular by
  thirty-seconds, the light's angle by 0.01 degree.
- **A field's box**: no shadow, no distance field lighting, no dynamic indirect light, hidden from
  ray tracing, reflection captures and the sky's capture. No collision; not made on a server.
- **Cloud and sky materials**: a dynamic instance, or its dials do nothing.

## Console variables

| Variable                                                            | Use                                                                                                       |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `r.SupportSkyAtmosphereAffectsHeightFog` 1                          | Read at start: the fog wears the sky                                                                      |
| `r.EyeAdaptation.MethodOverride`, `r.EyeAdaptation.LensAttenuation` | Hold an exposure to compare                                                                               |
| `r.EyeAdaptation.CachedLightingPreExposure` 8                       | Lumen and the sky's capture keep their precision from moonlight to full sun; the default clips over EV 12 |
| `r.LocalFogVolume.RenderIntoVolumetricFog`                          | 0: a far white, exact. 1: lit in the grid, and only there                                                 |
| `ProfileGPU`                                                        | The price                                                                                                 |

Give yourself two of your own: one that shows an air by name in place of each region's, one that
tries a sun's temperature. They are how twelve airs are compared on one ground.
