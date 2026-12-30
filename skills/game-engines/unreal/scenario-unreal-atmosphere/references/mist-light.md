# The light in a mist

The page to read when a mist is brown. Seen in the game but for what is marked. `air.py set`
computes all of it.

## Why an engine's mist is brown

A cloud is white because light meets many drops in it, and comes out from everywhere. **The engine
follows the sun to one drop only, and never dims it by the mist it crosses.** So its mist has the
color of the bare sun near the ground. Red over blue, in linear light: near 3 at dawn (computed),
which is orange; 1.56 at noon under a sun of 5,800 K, which is brown.

The mend is to do by hand what the engine leaves out. The sun loses what the mist stops, and the
mist gives it back from all sides, in the color of the whole daylight, sun and sky together.

## The formulas

For an eye at height `eye`, a mist with its floor at `level`:

    over   = eye - level - over_m
    stops  = pool x per_m x 2 ^ (-over / half_m)          per meter, at the eye
    column = stops x half_m / ln 2                         what stands over the eye
    slope  = max(sin(sun's height), 0.1)                   a pool is not endless
    direct = exp(-column / slope)                          the sun that comes whole

`direct` dims the sun on the ground, on the leaves and in the mist. What it loses is given back as
the fog's own color:

    returned = daylight x (1 - seen) / (2 pi)              cd/m2, by color

**Seen from above**, `seen` is taken half a halving under the top at most, or a mist looked down on
would be black.

### The gold toward the sun

A drop throws most of the light straight on: g is 0.85, and g squared, 72%, never leaves the sun's
way. So only 28% of what the mist stops takes light out of the glow round the sun:

    whole = direct, taken no higher than half a halving under the top
    seen  = whole + 0.5 x low x (whole ^ 0.28 - whole)
    low   = 1 under a sun of 10 degrees, 0 over 35, smooth between

- Without it a dawn mist is even all round: it has lost its sun.
- **By half**, because the engine has one lobe where a drop has two. Whole, the ground round the
  dawn sun was orange soup (red over blue 1.66).
- **Under a low sun alone.** A level look goes into the lobe only when the sun is low; at every
  hour, the white mist of noon would turn.

Before and after, at dawn, red over blue at 0, 45, 90 and 180 degrees from the sun. Read under a sun
of 5,800 K: the step from one line to the next holds, the values are lower under a
[true white](reference-light.md):

| Air           | Before                 | After                  |
| ------------- | ---------------------- | ---------------------- |
| `under_cloud` | 1.24, 0.94, 0.91, 0.93 | 1.52, 1.10, 0.96, 0.94 |
| `hollows`     | 1.47, 1.14, 0.96, 1.04 | 1.52, 1.20, 1.01, 1.02 |

### The daylight

    down(color) = lux x sin(height) x (T + 0.5 x (exp(-swallowed / sin(height)) - T))

T is the sun's transmittance to the ground, asked of the engine. Half of what was scattered on the
way comes down too; what ozone and dust swallowed does not. So far the sun is white. **Then multiply
by what the sun is told**: its temperature's color and its own light color
([reference light](reference-light.md)). There is one sun in the world: with that left out, the mist
is lit by a second one, cream, beside a white one (E).

**Daylight is never violet.** Real daylights from 5,000 to 7,500 K keep green at blue x (red / blue)
^ 0.616. Hold green at that at least. Ozone taken along a dawn's whole slant took too much green,
and the mist was lilac: green over the two went from 0.97 to 1.00 once held.

### A drop has no white of its own

Albedo 1, 1, 1, and the light of the one sun. No correction for the sun's temperature: that was a
mend for a sun told too warm, and it warmed the mist once the sun was right. Only a dust or a smoke
has a color (`colour`).

Red over blue, then green over the two, away from the sun, linear (E):

| Mist                                        | Two suns           | One sun            | A true day, sun and sky together (O) |
| ------------------------------------------- | ------------------ | ------------------ | ------------------------------------ |
| `hollows`, sun at 7.5 degrees               | 1.38 to 1.49; 0.96 | 1.10 to 1.20; 0.91 | 0.90; 0.92                           |
| `marsh_fog`, its `colour` divided out, noon | 1.19; 1.03         | 0.94; 0.98         | 0.93; 0.96                           |
| The same, sun at 13 degrees                 | 1.42; 1.00         | 1.18; 0.97         | 0.99; 0.96                           |

## Where the returned light is put

**As the height fog's own inscattering color, never as a glow of the volumetric fog.** An emissive
fog shines in each room and cave. The fog's own color is seen by the sky's capture, and Lumen brings
it to the ground knowing what stands in the way. Seen: no mist in a closed room, and beams by the
slabs that were open.

Then **capture the sky at the eye**, by steps of 4 m. At the world's origin the capture stood under
the floor of each mist, and saw nothing but fog.

## The eye

A free eye makes a white view gray. Open it by `mist_stops` x (1 - exp(-60 x stops)): 1.9 stops
where the mist closes the view at 60 m.

## The same law for laid fields

A bank or a summit cloud has its own material, so the sky must tell it, at each hour: `White` (1, 1,
1), `Returned` (daylight / 2 pi) and `SunPath` (low ? 0.28 : 1, glided, over the slope). In the
material:

    through  = exp(-0.5 x density x meters of cloud above x SunPath)      0.5: half of it is holes
    albedo   = White x through
    emissive = Returned x density x (1 - 0.6 x through) x (1.1 at its floor to 2.0 at its top)

Emissive is allowed here because no roof stands in a summit's cloud. Before, it took the bare sun
and was warm at noon. On an open eye at noon it went from 112, 112, 109 to 144, 142, 138 of 255.
