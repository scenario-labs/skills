# Lake, sea, river, rain, snow

Contents: [lake or sea](#one-surface-for-a-lake-or-a-sea), [mirror](#the-mirror), [river](#a-river),
[rain and snow](#rain-and-snow).

## One surface for a lake or a sea

```js
import { makeWater, hideFromMirror } from './world/water.js';
const lake = makeWater(land, sky, { needles: tex });
hideFromMirror(lake, [grass, shrubs]);
const sea = makeWater(land, sky, { sea: true, mirror: false, clear: [0.34, 0.075, 0.055], body: [[0.02, 0.085, 0.08], [0.004, 0.026, 0.042]] });
```

Depth comes from the ground, through `land.height()`. Color, waves, foam and the shore line then
agree with the bed, and no depth texture is needed.

| Element        | How                                                                               | Numbers                                                                                     |
| -------------- | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Color          | Light lost along the path, per channel, then a body color lit by sun and sky      | `clear`: 0.62, 0.23, 0.26 per meter for a mountain lake, 0.34, 0.075, 0.055 for a clear sea |
| Edge           | Fades over the last 3 to 6 cm of depth                                            | No polygon line on the shore                                                                |
| Reflection     | 2% looking down, 100% at grazing angles                                           | The angle decides, never a constant                                                         |
| Ripples        | Five noises of 1.3, 2.1, 4.7, 11.3 and 29 m                                       | No simple ratio between sizes, or the pattern returns                                       |
| Wind on a lake | Ripples only in patches of 100 to 170 m, glass between them                       | This one thing makes it a lake                                                              |
| Swell          | Eight wave trains from 61 to 1.9 m                                                | Each fades under 4 mesh cells, gone at 2, and dies over a shallow bed                       |
| Foam           | Bands of equal depth that ride to the beach, a lace at the edge, crests that fold | Under 1.5 m of depth                                                                        |

Water near the camera is dark and clear, not blue. Blue comes from the sky it reflects.

At the shore, one sees stones through it, then it turns into an opaque dark green. The lake uses
`body: [[0.013, 0.021, 0.0095], [0.0022, 0.0062, 0.0034]]` and `clear: [0.55, 0.26, 0.42]`. A body
color ten times lighter gives the pale blue mirror of a brochure. Let pebbles go down into it, and
grass or reeds on part of the bank only.

Refraction moves the picture of the bed by up to 3% of the screen, and with it anything that stands
in front of the water: posts and reeds bleed into it. `depthTest: true`, the default, compares
depths and keeps the undistorted picture there. Tested on both backends at the jetty of the lake: it
changes few pixels under small ripples, more with rain and wind. `false` saves one copy of the
depth.

## The mirror

The planar mirror draws the scene again. Its resolution makes no measurable difference. What it
draws does.

- `reflector({ resolutionScale: 0.5, bounces: false })`. Without `bounces: false`, a pre-pass draws
  the mirrored scene a second time.
- Water draws after everything that receives shadows: `water.renderOrder = 5`. Drawn first, it makes
  every shadow map draw twice.
- Hide grass, shrubs and falling rain from it by `visible`, inside its own render:
  `hideFromMirror()` does that.
- Blur the mirror toward one side of the surface only. A blur on both sides reads past the bank and
  draws a white line along it.

**Hiding by layer is a silent failure.** The two cameras then have different masks, and r188 redraws
the shadow maps for each: 6 depth passes instead of 3, 394 draws instead of 336. With `SunLight`
cascades, the main picture even receives the shadows computed for the mirror.

**The cheap mirror.** Hide everything but the sky, the ground, the ranges and the far trees, at a
quarter of the resolution. The lake keeps its upside-down forest for a fraction of the triangles,
and only the house and the near trees are missing from it. This is what `lake.js?lite=1` does. A
lake that reads only the sky table turns into a white sheet under dark hills: tried, and rejected.

When to go without: a windy sea, where a mirror under waves only smears, and water seen from above.
`mirror: false` reads the sky table instead, and costs nothing measurable.

**Things that float on it** (needles, petals, foam lace) are cut out of a texture. Fade them before
one is smaller than a pixel, or the far part of the raft turns into a grid of specks.

A reflection stretches up and down with ripples, almost never sideways. Five samples along the
vertical give the long streaks of a real lake.

## A river

A river is a line on the plan. The same line carves the bed, sets the level and carries the water.
`brook.js` is the page to read.

```js
import { course, makeRiver } from './world/river.js';
const river = course([[-20, -90, 4], [-8, -62, 4.6], [-15, -36, 5], [-4, -10, 5.4], [-9, 16, 6], [2, 44, 7]], { ground: dell, depth: 0.9, bank: 3.6 });  // from the source down: x, z, width
const place = {
  center: [0, -40], coarse, erosion: { drops: 0 },
  fine: (x, z) => river.carve(x, z, dell(x, z)),   // last, after every other shape
  level: river.level,                              // wet stones, pebbles and the walker read it
  masks: (x, z, h, up) => [Math.min(1, Math.max(0, river.where(x, z)?.e ?? 1)), river.gravel(x, z, h), 0, 0],
};
```

```js
const brook = makeRiver(land, sky, river, { stones: stones.items, banks: 0.9, into: 0 });   // after Land and the stones
```

| Element    | How                                                                                                            | Numbers                                                                  |
| ---------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Level      | Read from the ground across the bed, never rises downstream                                                    | Calm at 2% slope, white over 5%                                          |
| Bed        | Deep outside a bend, gravel bar inside, shallow where it runs fast                                             | 0.9 m in a pool, 0.4 m in a rapid                                        |
| Ripples    | Drawn in meters across and along the line, so they turn with it                                                | 1.1, 2.9 and 7.3 m                                                       |
| Current    | Two copies of the pattern, half a turn apart. Each rides for 1.4 s, then starts again at zero strength         | 15 x the square root of the slope, 3.4 m/s at most, slow along the banks |
| Foam       | On steep water, before and behind each stone that stands in it                                                 | The wake is 4.5 times as long as the stone is wide                       |
| Reflection | The ray walks through the picture already drawn, 14 steps. Without a hit: sky, or a dark bank under 25 degrees | `banks`: 0 in a plain, 0.9 in a wood                                     |

- A normal map scrolled along one axis flows sideways in every bend. That is the usual river, and
  the first thing a viewer sees.
- The start of the pattern may differ from place to place, but slowly, over 60 to 90 m. Over 9 m,
  the foam folded into marble.
- `makeRiver()` comes after `makeStones()`: a stone the water does not know about has no wake.
- The fine square turns into the wide ground between 161 and 206 m from its center, and the bed
  closes there. Let the river exit behind a bend or trees.
- A bend needs a radius over 1.5 widths. `into` is the level of the lake where it ends.
- A vertical fall is another object: `scenario-threejs-vfx`.

## Rain and snow

`makeFall(land, { kind: 'rain' })`. 9,000 drops or 12,000 flakes live in a box around the lens, 22
and 18 m wide, and the box follows the walker. The vertex stage does all of it. Nothing falls
through the ground, and `roof` keeps a shelter dry.

What falls is the smaller half. Weather is what it does to surfaces, and `weathered()` is the last
call of every material:

|          | Rain                                                     | Snow                                                     |
| -------- | -------------------------------------------------------- | -------------------------------------------------------- |
| Surfaces | Darker by up to half, roughness down to 0.25             | White where the normal points up, broken by noise at 3 m |
| Air      | Haze from 0.15 to 0.85 per km                            | 1.1 per km                                               |
| Light    | 7% of the sun, sky brighter overhead than at the horizon | 10% of the sun, same sky                                 |
| Water    | Rings within 24 m                                        | Quiet                                                    |
| Wind     | 5.5 m/s                                                  | 1.6 m/s                                                  |

Real rain is faint in a photograph. Raise its visibility and it becomes a screen effect. Let wet
ground, rings and thick haze convey it.
