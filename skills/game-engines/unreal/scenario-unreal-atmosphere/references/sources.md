# Sources

Three kinds of number stand in `rules.json` and the airs. None is a law of nature for your world.

| Kind                                                                   | Which                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **From physics or a paper, quoted from memory, not read again**        | Growth of haze with damp (Hanel, 1976; exponents of 0.3 to 0.8 for mixed country air, 0.5 taken). Salt with wind, exp(0.16 U) (Lovett, 1978). What dust sends back, 0.92 in blue to 0.97 in infrared (Dubovik and others, 2002). Contrast lost at 2%, view = 3.912 / extinction (Koschmieder). A drop's forward share, 0.85, and the square of it (the delta-Eddington rule). Air thinning over 8 km. Optical depths overhead. Fresh snow at 0.8 to 0.9 |
| **Calibrated**, so that the rule gives back three airs accepted by eye | Humidity by hour (91% at dawn, 50% at noon, a fine summer's day); the background haze, 0.0091 per km; the salt's amount                                                                                                                                                                                                                                                                                                                                 |
| **Chosen**, then looked at                                             | The size of the world, dust and ash loads, the bounds of mist by humidity, the reading of hollows, half of the forward glow, 10 and 35 degrees, 1.9 stops, 0.35 stop a doubling, every line of the twelve airs                                                                                                                                                                                                                                          |

From the engine's own source and defaults: Rayleigh 0.0331 per km and its three shares, Mie
absorption 0.000444, the ozone's height and the depth of its layer, the units of the height fog, the
color of a temperature. Check them again on another version.

The daylight's line (0.616) was fitted on the standard daylights from 5,000 to 7,500 K.

## The light of reference

The true sun, sky and balls of [reference light](reference-light.md) are computed from:

- Bird and Riordan, _Simple Solar Spectral Model for Direct and Diffuse Irradiance on Horizontal and
  Tilted Planes at the Earth's Surface for Cloudless Atmospheres_, SERI/TR-215-2436 (1984): the sun
  over the air, ozone, the clear sky.
- Wyman, Sloan and Shirley, _Simple Analytic Approximations to the CIE XYZ Color Matching
  Functions_, Journal of Computer Graphics Techniques 2 (2013): the eye's three curves.
- The CIE's daylight for the camera's white, Bradford's matrix to pass from one white to another
  (from memory).
- The engine's source: `FLinearColor::MakeFromColorTemperature`,
  `FAtmosphereSetup::GetTransmittanceAtGroundLevel` (its 15 steps).

Photographs, all on Wikimedia Commons, red over blue read on a white thing:

| What                                                                                    | By                                                                             |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Lime walls in the sun, 0.91 to 1.08                                                     | Zde, Mykonos, 2024; rene boulay, Folegandros, 2014; gildemax, Frigiliana, 2006 |
| White streets in open shade, 0.80 to 0.98                                               | gildemax; zubitarra, Frigiliana, 2015                                          |
| Sea foam, 0.96 to 1.06                                                                  | Rhododendrites, Beavertail, 2006; Dietmar Rabich, Madeira, 2025                |
| A white hull at 18.4 h in July, camera set for daylight, 1.18 to 1.44                   | NorbertNagel, Ios, 2012                                                        |
| Chalk, 1.14 to 1.21                                                                     | Andy Li, Seven Sisters, 2022                                                   |
| Shadow of a cabin on open snow, camera set to fine weather, shade over sun 0.47 to 0.57 | MHM55, Fiesch, 2024, two pictures                                              |

The shade, abstracts alone read: _The Color of Light in Forests and Its Implications_, Ecological
Monographs 63, 1993 (closed wood yellow green, woodland shade blue gray); _Blue shadows: physical,
physiological, and psychological causes_, Applied Optics 33, 1994 (shadows are blue by the sky, and
most people see them gray). Camera curves: the presets of darktable's base curve.

## To read, by subject

Search these; no page of them was opened for this skill.

- Epic's documentation of Sky Atmosphere, Exponential Height Fog, Volumetric Fog, Volumetric Clouds,
  Local Fog Volumes and Auto Exposure, for your version.
- Hillaire, _A Scalable and Production Ready Sky and Atmosphere Rendering Technique_ (2020): what
  the sky component computes.
- Any introduction to weather on radiation fog, cold air drainage, temperature inversion, orographic
  cloud and sea spray: the causes that this skill turns into words.
- Minnaert, _Light and Color in the Outdoors_: what to look at, with one's own eyes.

**Closed skies**: Lee and others, Colors of the daytime overcast sky, Applied Optics 44, 2005. The
abstract alone was read: a deck is usually bluer than the daylight that lights its top. The kelvins
beside it are computed from the standard daylights.
