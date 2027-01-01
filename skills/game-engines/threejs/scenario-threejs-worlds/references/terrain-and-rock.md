# Ground, slopes, cliffs, stones

Contents: [height](#one-height-function), [erosion](#shape-then-erosion-then-repair),
[survey](#a-real-place-from-a-survey), [mountains](#mountains-that-hold-behind-a-lake),
[materials](#material-by-slope-height-and-distance-to-things), [cliffs](#cliffs), [stones](#stones).

## One height function

`land.heightAt(x, z)` returns the height on the triangle that is drawn. The mesh, the plants, the
water, the walker and the checks all call it. A smooth interpolation of the same grid is off by
centimeters, and stones float.

In shaders, `land.height(xz)` reads the same array as a float texture. A height that exists only in
a vertex shader cannot be queried: nothing can be placed on it.

Two meshes, no more:

| Part        | Size          | Cell                  | Why                                                                                               |
| ----------- | ------------- | --------------------- | ------------------------------------------------------------------------------------------------- |
| Fine square | 448 m         | 0.5 m                 | The walk. Chunks of 32 m, cells of 1, 2 and 4 m beyond 40, 95 and 170 m, a skirt hides the cracks |
| Sheet       | 4.3 km around | Read from an 8 m grid | 1,440 spokes, 250 rows. Rows are spaced by how tall they look: 100 for a cliff, 5 for flat ground |

They meet in a ring where the fine height turns into the wide one, and the sheet is cut there. Under
2 km of authored ground this is enough. An endless ground needs nested grids around the camera, see
[sources.md](sources.md).

Keep an ordinary depth buffer when a mirror is in view: r188 `reflector` draws hidden things through
hills with `reversedDepthBuffer: true`. With near 0.1 and far 24,000 the only risk is far ground
against far water, so the sheet stays 16 m under the sea where there is no land.

## Shape, then erosion, then repair

1. Draw the big shape by hand: slopes, valley, a saddle in the skyline. Ranges are crest lines with
   heights, below.
2. `erode()`: drops that carry soil. 30,000 for a hill, 120,000 for an alpine range. They cut
   gullies and leave fans at the foot, which noise never gives.
3. `talus()`: no cell steeper than the limit. This removes the needles that erosion leaves in a
   height field.
4. Raw steep rock comes back: `keep: 0.8`. Drops carve soil well, but melt a cliff like wax.
5. The walk stays as drawn, because the fine square is never eroded. `min` only refuses drops that
   start lower: one from above still digs there. Mask any ground you shaped yourself inside
   `coarse`.

A height field with 0.5 m cells holds slopes up to about 60 degrees. Steeper needs a mesh of its
own, below.

## A real place, from a survey

An image element or a canvas gives 8 bits, whatever the file holds. Over a range of 900 m that is a
step every 3.5 m, and the meadow turns into rice terraces. `survey.js` reads the bytes: a 16-bit
PNG, or a raw file of floats or 16-bit integers.

```js
import { readHeights, survey } from './world/survey.js';
const file = await readHeights('valley.png');                          // { width, height, data, bits }. Raw: readHeights(url, { width, height, type: 'float32' })
const MIN = 0, MAX = 900, NODATA = null;                                // yours: meters at 0 and at 65535, and the value that means "not measured"
const dem = survey(file, { cell: 5, scale: (MAX - MIN) / 65535, base: MIN, level: 100, nodata: NODATA }); // meters between samples, meters per unit, height of the value 0, height of the water
console.log(file.bits, dem.low, dem.high, dem.size);                   // compare with the map before building anything
const place = { center: [0, -60], coarse: dem, fine: (x, z) => dem(x, z) + 0.12 * fbm(x / 3, z / 3, 3), masks, erosion: { drops: 0 } };
```

Walker, plants, water and checks then read the survey through `land`, like any other place.

- Ask for five facts with the file: meters between samples, heights of the lowest and highest value,
  height of the water, which side is north, the value for "not measured" (`nodata`).
- A raw file in meters takes `scale: 1` and `base: 0`, the defaults.
- The first row is north, -z. The middle of the file is at `center`.
- No erosion: the place was eroded already. Add roughness only under the size of a sample, 10 to 20
  cm.
- Between samples the height is cubic. Linear interpolation shows each sample as a crease in low
  sun.
- Outside the fine square, the wide grid reads a point every 8 m and adds 0.25 to 2.2 m of
  roughness. Narrow crests lose a few meters there.
- A GeoTIFF is converted first:
  `gdal_translate -ot UInt16 -scale MIN MAX 0 65535 -of PNG dem.tif valley.png` `[verify]`.

Tested on a valley of 6 km, 660 m deep, a sample every 5 m. Mean error 7 cm with 16 bits and with
floats, 88 cm with 8 bits, where 72% of a line of 200 m was dead flat.

## Mountains that hold behind a lake

`CRESTS` in `place.js` is a list of crest lines, `[x, z, height]`, each with a width and a `wall`
from 0, rounded and wooded, to 1, a cliff over scree.

| Visible defect                     | Cause                                                            | Cure                                                                                                         |
| ---------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Needle summits                     | Ridged noise on the crest                                        | Rounded ridges with notches between them: shoulders of 390, 150 and 47 m. Waves twice as long on a far range |
| White vertical streaks at the foot | Each spoke of the sheet places its rows alone, so neighbors jump | Row radii averaged over neighboring spokes                                                                   |
| Melted faces                       | One slope from top to foot                                       | A profile: blunt summit, snow slope, two cliffs with a ledge between, scree                                  |
| Smooth rock                        | Soft noise on the walls                                          | Blocks of 74, 27 and 11 m, each with its own value and tilt, faded before they reach a pixel, gone by 2.3 km |
| Powdered-sugar look                | Snow by height alone                                             | Snow above 290 to 430 m, only where the normal points up (0.45 to 0.6). Steep rock stays dark                |
| A gap under the range              | Nothing in front of its foot                                     | A nearer wooded knoll and haze                                                                               |

Still weak in the lake: large planes seen from the side look carved.

## Material by slope, height and distance to things

Four layers in two array textures: turf, needles or litter, gravel or sand, rock. Weights come from
the masks and the normal, then the height stored in alpha decides which layer wins at each point.
The border between grass and path is made of stones and blades, never of a gradient.

| Rule                            | Value                                                                                                             |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Rock takes over from soil       | Between 37 and 47 degrees, the border moved by noise. Grass stops a little before                                 |
| Rock is projected on three axes | Always. One sample at a 3.4 m tile size, one at 23 m that takes over with distance                                |
| Tiles on the soil               | 1.7 to 2.1 m. Three different sizes, so two layers never repeat together                                          |
| Repeat broken at three scales   | Two shifted copies chosen by a 31 m noise, a copy 5 times larger with distance, color drift at 163 m              |
| Wet band at the water           | 2 to 20 cm above the line: color x 0.4, roughness 0.25. No gloss under the water, or stones there shine pale blue |

`land.mesh(tex, { patches })` sets the patches of needles and grit between tussocks: 1 for a
mountain meadow, 0 where the third layer is pale sand, as in the cove.

Generated roughness maps come back glossy. Measured on six materials: granite 0.22, gravel 0.18,
turf 0.29, bark 0.42, wood 0.71. Wet-looking dry stone is the first thing the eye catches.
`layerArrays(list, folder)` stretches each map into the range given for that layer: turf 0.8 to
0.98, granite 0.68 to 0.95.

Light over the hills is computed every 8 m by `sunAt()`, read smoothly, and multiplied into each
material through `receivedShadowNode`. The shadow cascades then cover the first 130 m only.

## Cliffs

Noise used to displace a wall makes it look like a sponge. Real rock breaks along joints: long
upright columns, each broken at its own heights, with smaller joints inside. `fracture(u, v)` does
that. The wall faces the right-hand side of `line` as you walk along it. `u` runs along the wall,
`v` goes up, in meters. It returns how far the block stands out, and how deep the joint is.

```js
import { crag, rockMaterial } from './world/rock.js';
import { smooth, step, toLine } from './world/noise.js';
const line = smooth([[4, -16], [10, -26], [20, -33], [34, -37]], 8), top = (t) => 9 * step(0, 0.22, t) * step(1, 0.72, t);
// in fine(x, z): the wall is open at the back, so the ground rises behind the same line
const behind = (x, z) => { const [d, t, side] = toLine(line, x, z); return side < 0 ? top(t) * step(0, 2.4, d) * step(60, 14, d) : 1.5 * step(7, 0.4, d) * step(0, 0.1, t) * step(1, 0.9, t); };
```

```js
const wall = new T.Mesh(crag({ line, top, ground: (x, z) => land.heightAt(x, z) }), rockMaterial(tex, { seep: 1, land, sharp: 0.65 }));
wall.castShadow = wall.receiveShadow = true;
```

What made it read as rock, in order of effect:

1. **Every block sits at its own depth and is tilted its own way.** Equal blocks look like masonry.
2. **Sharp edges.** A joint needs four mesh cells across it, or it becomes sawteeth: `crag()` drops
   joint levels the cell cannot hold. Then 65% of the face normal is mixed into the vertex normal.
3. **Ledges and buttresses at 4 to 8 m**, with turf on every ledge (`up` over 0.8).
4. **Dark streaks where water runs.** Without them a cliff has no age. They follow the vertical, 3
   to 9 m wide.
5. **The foot.** Buried 1.2 m, measured in front of the wall, and dressed with fallen blocks. A wall
   that meets grass in a clean line is a stage set.

The same function shapes distant walls at 30 m a block, inside the wide sheet. Joints keep fixed
directions in the world: turned with the slope, they turn into stripes.

A cliff without foliage and people has no sense of scale. Put a tree, a path or a door within its
frame.

## Stones

`boulder(seed, detail)` is a ball cut by fifteen planes in three families, one corner broken off,
then chipped. Same rock as the cliff, or it reads as an object from elsewhere:
`rockMaterial(tex, { bump: 1.25, spots: 1.25, warm: [1.2, 1.08, 0.92], land })` adds grain, crusts
of lichen, and soil and moss at the foot. `makeStones(land, material, options)` seats them:

- in families: one large, a few medium, many small around it. An even scatter reads as litter;
- on the lowest point under the stone, leaning half as much as the slope, one third in the ground;
- with 5,120, 1,280 or 320 triangles by size on screen.

`keep(x, z, size)` refuses a place: on the path, in the house, on a slope over 35 degrees. Clear the
grass under each stone with `land.clear([[x, z, radius], ...])`, with a 20 cm margin: blades that
pierce a stone are visible at eye height.
