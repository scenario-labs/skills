# Worked example: a night market that was slow for several reasons at once

A lane of 60 stalls at night: 17,464 separate parts, 459 paper lanterns, 60 lamps, 152 people
walking, mist, a pagoda lit by two spotlights. `WebGLRenderer`, 1920 x 1080, on a desktop with a
fast GPU. It looked good and ran below 10 frames per second, with a freeze of more than three
seconds at the first turn.

## What each step brought

All steps were opened one after the other in the same run, each in a fresh browser. The run was
repeated, disturbed readings were left out, and the best try is shown. **Limit** is what the four
tests named at that step, before the next fix.

| Step                         | Frame, ms | Main thread, ms | Draws  | Triangles, millions | Textures, MiB | First visit, worst frame, ms | Limit named             |
| ---------------------------- | --------- | --------------- | ------ | ------------------- | ------------- | ---------------------------- | ----------------------- |
| As found                     | 115       | 100             | 37,017 | 24.3                | 1,021         | 3,297                        | Main thread, `render()` |
| 1. Share textures, one atlas | 112       | 95              | 37,017 | 24.3                | 231           | 3,861                        | Main thread, `render()` |
| 2. Collapse into instances   | 84        | 8.0             | 1,166  | 27.8                | 231           | 4,860                        | Shading                 |
| 3. Lamps by zone             | 7.8       | 8.2             | 2,039  | 29.4                | 231           | 1,937                        | Main thread, `render()` |
| 4. Unlit glow and mist       | 6.5       | 6.0             | 1,823  | 29.5                | 231           | 1,925                        | Main thread, `render()` |
| 5. Clean loop                | 5.8       | 5.0             | 1,823  | 29.5                | 231           | 1,842                        | Main thread, `render()` |
| 6. Frozen and fewer shadows  | 4.2       | 4.1             | 982    | 13.4                | 231           | 1,878                        | Main thread, `render()` |
| 7. Levels of detail          | 3.8       | 4.4             | 982    | 4.6                 | 231           | 1,876                        | Main thread, `render()` |
| 8. Warm-up                   | 4.4       | 4.6             | 982    | 4.6                 | 231           | 10                           | Main thread, `render()` |

- **Frame** and **main thread** are measured separately, so they can cross by a few tenths.
- **First visit** is the worst frame of the first full turn of the camera, with shaders that no
  cache has seen: `scripts/first-visit.mjs`. Best of two runs or more.
- Triangles include the shadow passes. They rise at steps 2 and 3, because larger groups are culled
  less finely. That cost nothing, since vertices were not the limit.

## How each fix was chosen

**1. Share.** The counters showed 1,254 textures for a scene with about twenty different pictures:
one canvas per sign, per lantern, per awning. Shared textures and one atlas for the signs: 1,021 to
231 MiB. The frame time did not move, as expected: memory was not the limit of the frame. The freeze
of the first turn did not move either. It was blamed on the uploads at first, and it was the
shaders.

**2. Collapse.** The main thread was the limit, inside `render()`. `collapse()` from
[many-objects.md](many-objects.md) turned 17,464 meshes into 400, and the crowd became instances.
Processor time per frame: 95 to 8.0 ms. The frame time moved much less. That is the sign that
another stage was waiting behind it.

**3. Zones of light.** Here the plan said "27 million triangles, add levels of detail", and the
toolkit said `gpu: vertices`. In a first pass that order was followed. Freezing the shadows, levels
of detail and unlit lanterns together left the frame at 55 ms. Then the fourth test was added: the
same triangles with an unlit material took 5.6 ms instead of 84. The limit was sixty lamps computed
in every pixel, on triangles too small to shade efficiently. Drawing the lane in ten zones and the
pagoda in one more, each with the lamps that reach it, gave 7.8 ms with every triangle still there.

**4. Unlit.** Lanterns, windows in the haze and mist planes light themselves. They need no lamp.

**5. Loop.** The page searched the scene by name for each moving part and cast a ray against every
triangle, on every frame. References are now looked up once and kept, the ray is gone from the loop,
and the crowd sends only the matrices in use: 353 KB per frame, where it sent 739.

**6. Freeze.** Two spotlights redrew a pagoda that never moves. Their shadow maps are drawn once.
Small goods under an awning cast no shadow that anyone sees. Triangles: 29.5 to 13.4 million.

**7. Levels of detail.** Six times fewer triangles than at step 5, and no gain that can be told
apart from the noise on this machine. It is there for weaker GPUs.

**8. Warm-up.** The last fix, and the only one that removes the freeze: 1,876 to 10 ms. Grouping had
made it worse on the way, since an instanced material is one more program. The price is the wait:
the page opens after 9.0 s on a first visit, where it took 3.9. Frame times of steps 6 to 8 are
equal within the noise.

This freeze was nearly missed. A second test of the same page read 70 ms where a first visitor gets
1,876, in a fresh browser too, because the system keeps compiled shaders.

## The picture

Four cameras, before and after, with `tj.mjs compare`: the largest color difference in any zone is
2.6 (CIE dE), 0.8 or less in three views out of four. Between 0.6 and 1.1% of the pixels differ by
more than 24 levels out of 255, nearly all on edges one pixel wide.

These averages did not find the defects. Eyes on full-size crops did, and for one of them `--loss`:

| Seen in the crop                                 | Cause                                                                       | Correction                                                                                   |
| ------------------------------------------------ | --------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Awnings and a pagoda without lamp light          | Objects "alone of their kind" had no zone                                   | `collapse()` writes the zone on what it leaves, `lightZones()` names lit objects without one |
| The pagoda bright all over                       | Frozen shadow maps drawn during the warm-up, while most objects were hidden | `warmUp()` asks for them again at the end                                                    |
| Windows in the distance too bright               | Made unlit, they lost the fog and the darkness                              | Unlit only for what glows by itself                                                          |
| Facets on the nearest pots                       | Small goods one level lower in every zone, the nearest too                  | Full detail where people stand                                                               |
| 7% of the picture different after a lost context | Environment and frozen shadows are drawn once                               | Both are drawn again on `webglcontextrestored`: 0.002%                                       |
| Softer shop signs                                | An atlas with too few pixels per sign                                       | 768 x 192 for each                                                                           |

## What is left

**The first visit.** 9.0 s behind the loading bar is long. The scene builds 69 programs. Fewer kinds
of materials would shorten it, and so would `WebGPURenderer`, where the same page was ready in 1.9
s.

**Weak processors.** On the profile with a slowed processor, the limit is the main thread again:
about 980 draws, where a phone budget says 200. The next steps would be fewer zones, one merged mesh
per zone for what never moves, and a simpler crowd far away. It was not tested on a phone.

## What to take from it

1. The order came from the measurements. The two fixes that people try first, pixel ratio and levels
   of detail, were worth nothing and almost nothing here.
2. A fix that does not move the frame can still be right, when it was made for memory or for a
   freeze. Say which number it was for.
3. Test the freeze with new shaders. The second test of a page always looks better than the first
   visit.
4. When a stage improves by a factor of ten and the frame does not, another stage was hidden behind
   it. Test again.
