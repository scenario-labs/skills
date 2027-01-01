# What things cost

Measured on 2026-12-31, three r188, Chrome, Apple M5 Max, 1920 by 1080. A frame time is the best of
five runs. The cost of an element is the frame with it, less the frame without it, taken in turns
inside one page. Under 0.3 ms, a difference is not resolved. The graphics chip was a fast one and no
phone was measured: compare lines with each other, then measure your page on the weakest device.

## The lake, from the path

338 draws in all passes, 7.8 million triangles, 103 buffer writes a frame, 113 on the fallback.

| Element                                         | WebGPU, ms     | WebGL 2 fallback, ms |
| ----------------------------------------------- | -------------- | -------------------- |
| Whole frame                                     | 5.0            | 5.6                  |
| Water: mirror, refraction, ripples              | 1.1            | 1.7 *                |
| Grass, 420 blades per m²                        | 1.3 *          | 1.6                  |
| Trees, 7,000 placed. The lake now has 12,000    | 0.5 *          | 0.3 *                |
| Far trees alone, needles and grit on the ground | Not resolved   | Not resolved         |
| Mountains, one sheet to 4.3 km                  | 0.3 *          | Not resolved         |
| Depth test of the refraction                    | Not measured   | Not resolved         |
| Stones, cliff, falling rain, bloom and grade    | Not resolved * | Not measured         |

\* Measured before the far trees, the mountains and the ground were reworked. The whole frame was
then 4.4 and 5.4.

From the shore the frame takes 3.7 ms, 5.1 on the fallback. In front of the house, 5.4 on the
fallback. The two layouts, `plan=a` and `plan=b`, cost the same. Rain and snow change the look, not
the cost.

## The light version

`lake.js?lite=1` sets everything below. Same views, 268 draws, 3.0 million triangles: 3.2 ms instead
of 5.6 on the fallback. At 1440 by 900 on a screen of density 2, with a processor slowed twice, on
WebGPU, 2.9 instead of 7.1. The column on the right was measured before the last rework.

| Setting              | Full                            | Light                                         | Alone it saves                        |
| -------------------- | ------------------------------- | --------------------------------------------- | ------------------------------------- |
| Mirror               | Half size, everything but grass | Quarter size, sky, ground, ranges, far trees  | Without any mirror: 0.7 ms, 118 draws |
| Refraction           | Copy of the screen              | Flat bed color                                | Not resolved                          |
| Grass, blades per m² | 420                             | 140                                           | Not resolved, 1.4 million triangles   |
| Trees                | 12,000, picture from 120 m      | 4,000, picture from 60 m, lens needles at 2 m | Not measured                          |
| Mountain sheet       | 1,440 by 250                    | 720 by 160                                    | Not measured                          |
| Final pass           | Bloom, grade, 4 samples         | None, `antialias: true` instead               | Not resolved                          |
| Shadow maps          | 2,048                           | 1,024                                         | Not measured                          |
| Pixel ratio          | Up to 2                         | 1.25                                          | Read it on the target                 |

No single setting does it: triangles and draws fall together. Spend as long looking at the light
version as at the full one. It is the one most people see.

**For a phone this is still too much.** A typical budget is 300,000 triangles and 200 draws. Start
from the cove, stop the grass at 12 m, use far pictures from 15 m, one shadow map near the visitor,
no house. That version was not built here. [verify]

## The cove

135 draws, 2.1 million triangles, 1.6 ms on both backends. Grass 0.6. Trees and sea are not
resolved.

The brook, by count: 159 to 206 draws, 5.6 to 5.8 million triangles, on both backends. From the
bank, grass accounts for 2.7 million of them and the trees 1.6.

## Elements alone, in an earlier coast scene

| Blades drawn | WebGPU, ms | Fallback, ms |
| ------------ | ---------- | ------------ |
| 250,000      | 1.4        | 3.0          |
| 1,000,000    | 3.2        | 7.4          |

| Water, added in this order                    | WebGPU, ms    |
| --------------------------------------------- | ------------- |
| Flat sheet reading the sky, then 8 waves      | Not resolved  |
| Refraction, absorption and foam               | 0.3           |
| Planar mirror at 0.25, 0.5 or full resolution | 1.4, 1.3, 1.4 |

Levels of detail of the ground were not resolved at eye height, and saved 0.6 ms from above. They
matter for weak machines and high views.

## Splats

One generated place that fills the frame, with a bench and three boulders.

| Splats                 | Shadows of real objects | WebGPU, ms | Fallback, ms |
| ---------------------- | ----------------------- | ---------- | ------------ |
| 1.5 million            | None                    | 1.3        | Not measured |
| 1.5 million            | Read near the objects   | 2.4        | 3.3          |
| 1.5 million, MSAA      | Read near the objects   | 6.7        | Not measured |
| 3 million              | Read near the objects   | 2.5        | Not measured |
| 2 million, closer view | None                    | 1.1        | Not measured |
| 2 million, closer view | Read near the objects   | 2.2        | Not measured |
| 2 million, closer view | Read in every fragment  | 6.6        | Not measured |

- The splat count hardly affects frame time: 3 million and 1.5 million take the same time. Covered
  pixels are the cost, so lower the pixel ratio before the budget.
- The count matters for memory, for loading, and for the sort on the fallback, in JavaScript: 21 ms
  for 3 million, 7 for 1 million, 3.6 for 500,000, each time the view has turned by 1.8 degrees.
- 200 MB of PLY from a local disk: about 2 s to read, 1 s to prepare. The floor takes 1.5 s from 3
  million splats, 0.4 from 1 million.
- Budgets in the documentation of Spark: 1 to 5 million on computers, 1 to 3 on phones, 1 on a
  headset. Its level of detail starts, in 2.5.0, at 2.5 million on a desktop, 1.5 on iOS, 1 on
  Android, 0.75 on Vision Pro, 0.5 on Quest.

## Building time

The lake shows its first frame after 4 s on one thread, 5 to 8 on a busy machine, the ground and its
erosion taking more than half. On a slow machine, do it in steps behind a progress bar, or save the
height arrays to files.

## Distances

Eye at 1.65 m, field of view 50 to 60 degrees, one place, not a flight.

|           | To 15 m                          | To 50 m                               | To 150 m                              | To 2 km            | Beyond                |
| --------- | -------------------------------- | ------------------------------------- | ------------------------------------- | ------------------ | --------------------- |
| Ground    | Four materials, stones as meshes | Same, larger copy of the tile         | Color drift                           | Sheet, broad color | Ridges in haze        |
| Grass     | 7 then 5 segments, all blades    | 3 then 2 segments, 5 to 25% of blades | 1 segment, then ground color          | Color              | None                  |
| Trees     | Cards, real needles at 4.5 m     | Lighter trunk, same cards             | Cards of 2 segments, then one picture | One picture        | Painted in the ground |
| Water     | Refraction, rings, lace of foam  | Ripples                               | Swell, long ripples                   | Roughness          | Sky color             |
| Buildings | Everything has thickness         | Same mesh                             | Merged by material                    | Box and roof       | Silhouette            |
