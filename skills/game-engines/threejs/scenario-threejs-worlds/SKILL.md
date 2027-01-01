---
name: scenario-threejs-worlds
description: Use when a three.js page needs an outdoor place or a scanned one, such as a landscape, terrain, valley, mountain, cliff, forest, meadow, lake, river, sea, beach, island, village, or a Gaussian splat scene to walk in. Covers heightmaps and erosion, rock faces, grass and wind, trees and leaf cards, water, waves, foam and planar reflection, sky, sun, clouds, fog and haze, time of day, rain, snow, houses, first person walking. Use it when terrain looks like plastic, grass like a carpet, trees like cardboard, when water looks fake, fog is gray, the ground texture repeats, objects float above the ground, or the world looks cheap or empty. Also for PLY, SPZ and generated splat worlds on r188 (GaussianSplat, SplatMesh), with colors too pale, near splats drawn in the wrong order, no shadows, no collision, unknown scale, and for the cost of grass, water, forests and splats on WebGPU and its WebGL 2 fallback.
license: MIT
---

# Three.js Worlds

A cheap world is a collection: a terrain, some trees, a water plane, a sky, each good alone. An
expert world is one place, seen from chosen points, where the same sun, wind and haze touch
everything and nothing floats. At eye height, three things give it away: cliffs, facades and leaf
cards. This skill treats those three as geometry.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## Decide first

| Question                         | Default                                                                                                                          |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Built in code, or a splat scene? | Code when visitors walk around, when light changes, or when things move. Splats for a room to stand in, from a photo or a prompt |
| Renderer?                        | `WebGPURenderer`, fallback checked. An existing `WebGLRenderer` page with splats: Spark                                          |
| From where is it seen?           | Three views written as positions, one at 1.65 m. Not a free flight: that is another budget                                       |
| How far do visitors walk?        | 100 to 200 m. Detail goes there, the rest is a sheet of terrain                                                                  |
| Where is the sun?                | 15 to 25 degrees high, clear of the ridge. 30 to 60 degrees off the axis of the main view for glow, 60 to 110 for relief         |
| Weakest device?                  | Phone: under 300,000 triangles, a smaller place. Laptop: `?lite=1`. Decide before building                                       |

## Start from a page that runs

`assets/world/` holds seventeen modules. Copy it with one of three complete places, serve it with
the HTML of [references/composition.md](references/composition.md), then replace the plan.

| Page                          | What it is                                                                                                                                                           |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`cove.js`](assets/cove.js)   | Pine cove at midday, sea, sand, headland. The smallest: start here                                                                                                   |
| [`lake.js`](assets/lake.js)   | Mountain lake in autumn: cliff, larches, wooden house, jetty, path. `?plan=b` lit from behind, `a` from the side. `?mood=dawn`, `rain`, `snow` or `night`, `?lite=1` |
| [`brook.js`](assets/brook.js) | Stream in a beech valley in June: pools, rapids, stones, footbridge. `?mood=night`                                                                                   |

| Module                                                                                                                                                       | Gives                                                                                         |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| [`air.js`](assets/world/air.js)                                                                                                                              | Sun, wind and haze shared by all, sky, clouds, height fog, ambient light                      |
| [`land.js`](assets/world/land.js), [`rock.js`](assets/world/rock.js), [`stones.js`](assets/world/stones.js)                                                  | Ground with erosion and four materials, cliffs that break along joints, seated stones, litter |
| [`survey.js`](assets/world/survey.js)                                                                                                                        | Measured heights, 16-bit PNG or raw floats                                                    |
| [`grass.js`](assets/world/grass.js), [`trees.js`](assets/world/trees.js), [`leaf.js`](assets/world/leaf.js)                                                  | Meadow, shrubs, conifers and beeches in four levels, leaf cards baked in the page             |
| [`water.js`](assets/world/water.js), [`river.js`](assets/world/river.js), [`weather.js`](assets/world/weather.js)                                            | Lake or sea, river with its bed, rain, snow, five moods                                       |
| [`chalet.js`](assets/world/chalet.js), [`place.js`](assets/world/place.js), [`tiles.js`](assets/world/tiles.js)                                              | House, the lake's plan, painted stand-ins for textures                                        |
| [`walk.js`](assets/world/walk.js), [`splat.js`](assets/world/splat.js), [`splat_check.js`](assets/world/splat_check.js), [`noise.js`](assets/world/noise.js) | Walker, splat scene, its gates, noise and lines                                               |

## Workflow

Do not pass a step while its gate fails.

1. **Plan in numbers.** One function gives the distance to the shore. Path, pads and planting read
   it. Choose the entrance, one landmark 40 to 80 m away, and the line that leads to it. _Gate:
   three views on paper, each with something near, a middle and a far plane._
2. **Air.** Sun, sky, wind, haze and exposure, on a gray ground. _Gate: with the sky covered, the
   ground still tells where the sun is._
3. **Ground.** Shape by hand, erosion, then talus. Materials by slope and mask. _Gate:
   `world_check.mjs --only ground,horizon` passes; the last ridge melts into the sky._
4. **Rock.** Cliffs as separate meshes, foot dressed with fallen blocks. _Gate: at 5 m, blocks have
   edges and depths of their own._
5. **Water.** Depth from the ground. A mirror only for calm water with something to reflect. _Gate:
   no straight line on the shore, waves die before the sand._
6. **Buildings.** Parts with thickness, feet in the ground. _Gate: at 10 m, glass is recessed in the
   wall and the roof casts its shadow._
7. **Plants.** Trees by probability fields, then shrubs, then grass, then the few plants near the
   lens, by hand. _Gate: at 1.65 m, count blades within 2 m; no card reads as a board._
8. **Light and values.** Sun, haze and contrast again, for each main view, beside a reference photo:
   [references/composition.md](references/composition.md). _Gate:
   `world_check.mjs --only tone --reference photo.jpg` has no warning you cannot explain; at 60 px
   wide, three masses separate._
9. **Checks.** Run [`scripts/world_check.mjs`](scripts/world_check.mjs) `page.html --root .` on both
   backends. _Gate: exit code 0._
10. **Look.** Three views at full size, then a walk of one minute. Go through
    [references/checks.md](references/checks.md). Correct what a stranger would point out, once or
    twice, keep the best. _Gate: every view holds up on its own._
11. **Cost.** `tj.mjs measure` on the worst view, then on the fallback. _Gate: the budget you set,
    with the reduced version written down._

## The three that give it away

|           | What makes it cheap                                      | What holds up at 5 m                                                                                                                                               |
| --------- | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Cliff     | Noise pushed along a wall, one texture stretched down it | Columns broken along joints, each block at its own depth and tilt, dark water streaks, turf on ledges, a foot dressed with fallen blocks                           |
| Facade    | A picture of windows on a box                            | Beams, boards and stones with cut edges, glass set 7 cm back from the wall face with a dark room behind it, eaves of 1 m, wood that ages according to its exposure |
| Leaf card | A flat board with painted shade                          | A folded card baked from real needles without light, real needles within 4.5 m, mips that keep the coverage, sun through the leaf                                  |

All three cost triangles, not draw calls: one mesh per material holds a house or a cliff.

The other half is light and layout. Leaves glow, and shade under trees, stones and eaves stays near
black. The shore or path runs on a diagonal from a lower corner to a landmark a third from the edge.
Near, middle and far overlap. Real places are uneven: stones in families, trees in drifts, bare
patches in the meadow.

## Numbers

| Value                                                                  | Relative to                                       |
| ---------------------------------------------------------------------- | ------------------------------------------------- |
| Sky 1, sun 5.6 to 6.4 clear, 3.4 at dawn, under 0.5 overcast           | Light on flat ground, on a surface facing the sun |
| Haze 0.06 per km into the sun, 0.12 to 0.22 clear, 0.85 rain, 1.1 snow | Visibility in km = 3.9 / density                  |
| Gust fronts of 190 and 61 m, 3 to 5 m/s                                | Grass, trees and water read the same call         |
| Ground cells 0.5 m, sheet to 4.3 km                                    | The walk; the ranges                              |
| Rock from 37 to 47 degrees of slope, own mesh beyond 60                | A height field stretches                          |
| Joints need 4 mesh cells                                               | Otherwise jagged edges                            |
| Grass 420 blades per m², tussocks 46 cm apart, share (6 / d)^1.42      | Meadow. Blades never under one pixel              |
| Real needles within 4.5 m, cards to 120 m, one picture beyond          | Trees                                             |
| Waves fade under 4 cells, gone at 2                                    | Mesh cells, and pixels for normals                |
| Roughness 0.7 to 0.95                                                  | Dry ground, rock, bark                            |
| Splats 1.5 M                                                           | One generated place on a desktop. Phone 0.5 M     |

| Page, 1920 by 1080, fast desktop | WebGPU        | Fallback      | Lightweight version                                          |
| -------------------------------- | ------------- | ------------- | ------------------------------------------------------------ |
| Lake, whole frame                | 5.0 ms        | 5.6 ms        | `?lite=1`: 3.2 ms on the fallback, 38% of the triangles      |
| Its water, grass, trees          | 1.1, 1.3, 0.5 | 1.7, 1.6, 0.3 | Mirror of far things only, a third of the grass, 4,000 trees |
| Cove, whole frame                | 1.6 ms        | 1.6 ms        | Shorter grass ring                                           |
| 1.5 million splats               | 2.4 ms        | 3.3 ms        | No MSAA, lower pixel ratio, shadows read only near casters   |

Measure on your weakest device. No place was tested on a phone, and all exceed its triangle budget.
Every line: [references/numbers.md](references/numbers.md).

## What goes wrong

Silent faults first.

| Symptom                                                          | Cause                                             | Fix                                                                       |
| ---------------------------------------------------------------- | ------------------------------------------------- | ------------------------------------------------------------------------- |
| No sun, one warning                                              | `SunLight` has no node yet                        | `SunLight.registerNode( SunLightNode )`, both from `three/addons/lights/` |
| Inside a splat scene, near things look shattered, on WebGPU only | The r188 sort gets its last step wrong            | `sortFromInside(object)` in `splat.js`                                    |
| Splats are pale                                                  | Their colors enter as linear light                | `sRGBTransferEOTF` in `colorNode`, `NoToneMapping`                        |
| Shadows wrong near water, or drawn twice                         | Grass hidden from the mirror by layer             | Hide by `visible` during the mirror's render                              |
| Hidden hills show in the mirror                                  | `reflector` with `reversedDepthBuffer: true`      | Ordinary depth                                                            |
| An instanced object is missing, its shadow is there              | More than 8 vertex buffers                        | Pack values into fourth components                                        |
| Frame time does not drop under clouds                            | A sun at intensity 0 still draws its shadow maps  | `overcast: 1`, then `sky.aim(sun)`                                        |
| Tree edges turn black in the lightweight version                 | The final pass held the 4 samples                 | `antialias: true` when there is no pass                                   |
| Far trees are baked as full boards                               | `maskNode` is ignored beside a `fragmentNode`     | Test inside the fragment, or bake real needles                            |
| Far trees look like clay cones                                   | Pictures of cards, one shape, one value           | [references/plants.md](references/plants.md), far trees                   |
| A white line along the far bank                                  | The mirror blur reads past the bank               | Blur to one side only                                                     |
| Distant crowns float                                             | A level of detail dropped the trunk               | Every level keeps it                                                      |
| Blue haze when seen from above                                   | Haze reads the mirrored sky                       | Mean of the sky for rays that look down                                   |
| Ground looks wet                                                 | Generated roughness is too low                    | Stretch it to the range of the material                                   |
| Trees thin out or swell with distance                            | Mips average alpha                                | Keep the share of opaque texels in each mip                               |
| Yellow leaves turn olive in shade                                | Only blue sky light reaches them                  | One bounce of their own color                                             |
| A walker climbs cliffs slowly                                    | Slope tested on the step                          | Read it 35 cm ahead                                                       |
| The near hut appears twice                                       | The panorama of the splat scene is the background | Plain color, far splats kept                                              |

## Splat scenes

[references/splats.md](references/splats.md) has the page, two captures joined in one scene, and the
gates. In short: crop, scale from the floor, decode colors, cure the sort, read floor and walls from
the splats in about a second, solve the lamp from the light in the picture, let real objects cast
real shadows and stand in those of the scan, then close off the area where the picture no longer
holds up.

The light cannot change, and a world generated from one point holds up for a few steps only: about
30 m² in the test. Say so before building on it.

## Generated assets

A place in code is complete with the painted stand-ins. Generate what code draws badly, through
Scenario MCP, by loading the matching skill:

| Need                                   | Skill                | Check on arrival                                                                               |
| -------------------------------------- | -------------------- | ---------------------------------------------------------------------------------------------- |
| Turf, litter, gravel, rock, bark, wood | `scenario-textures`  | Roughness, visible seams or single objects in the middle, average color, tiling seen from 30 m |
| A splat place                          | `scenario-3d-worlds` | Up axis, scale, stray splats, sun direction, how far the visitor can move                      |
| Sky or location panorama               | `scenario-skyboxes`  | Horizon at half height, seam, one sun only. It is clipped to 1: add the sun as a lamp          |
| Hero prop, statue, wreck               | `scenario-3d`        | Scale, flat foot, painted light, triangles. Then two lower levels                              |

For each: `recommend` with quality priority plus a search of the newest models, `model_schema_get`,
`dry_run`, `model_run`, then `jobs_wait` until nothing is pending. A splat world took about twenty
minutes: start it first. On `no_match`, stop and say so. When nobody can approve a paid run, build
with code and list the asset as missing.

Match the asset to the light of the place, or the place to the asset, before placing it. A splat
scene sets the time of day for everything else.

## Hand over

- Walking with jumps, bodies, touch: `scenario-threejs-games`. Light and exposure of a subject:
  `scenario-threejs-look`.
- Costs, budgets, warm-up: `scenario-threejs-performance`, with its list of hidden costs. Smoke,
  splashes, waterfalls: `scenario-threejs-vfx`. Node materials: `scenario-threejs-webgpu`.
- Files, compression, levels for imported models: `scenario-threejs-assets`.

References: [composition](references/composition.md),
[terrain and rock](references/terrain-and-rock.md), [plants](references/plants.md),
[buildings](references/buildings.md), [water and weather](references/water-and-weather.md),
[splats](references/splats.md), [checks](references/checks.md), [numbers](references/numbers.md),
[sources](references/sources.md).
