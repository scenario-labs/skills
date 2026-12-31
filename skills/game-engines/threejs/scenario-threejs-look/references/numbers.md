# Numbers

Measured on three.js r188 in Chrome, unless a source is named. Lengths in meters.

## Metals and base colors

`material.color` for `metalness: 1`, from the Filament documentation, as sRGB hex:

| Silver    | Aluminum  | Titanium  | Iron      | Gold      | Brass     | Copper    |
| --------- | --------- | --------- | --------- | --------- | --------- | --------- |
| `#f7f4e8` | `#e8eaea` | `#c1baaf` | `#c4c6c6` | `#ffd891` | `#f9e596` | `#f7bc9e` |

- Dielectrics stay between sRGB 50 and 240, metals between 170 and 255. Metalness is 0 or 1, never
  between, except on the edge of a mask.
- Those metals are clean and polished. Product steel in a studio sits lower: 0.56 to 0.61 linear on
  the watch.
- Metal has no diffuse light. Its look is the environment, and its only knobs are cards and
  roughness.

## Tone curves

Exposure at which a matte gray of 0.18, lit at 1, reaches sRGB 118, and where a matte white of 0.8
then lands:

| Curve    | Exposure | White 0.8 reads |
| -------- | -------- | --------------- |
| Neutral  | 1.22     | 239             |
| Reinhard | 1.22     | 186             |
| ACES     | 0.88     | 213             |
| AgX      | 0.81     | 185             |
| Cineon   | 0.81     | 199             |

## Cards

- Coverage 15 to 40% of the directions, all cards counted. Bright cards alone cover about 14% in
  both sets used here. `coverage()` in `studio.js` computes it.
- Range on polished gold: 7.5 to 8.1 stops with large cards, 4.8 with `RoomEnvironment`, 3.0 with
  small ones.
- Range in a photographic picture of a living room: satin brass drum 3.3 stops, polished marble 5.1,
  dark boucle 2.7, leather 2.4.
- One aimed card of 2.8 x 3.6 at 4.5 m, its edge on the mirror direction: a flat face went from a
  range of 18 to 33 to a range of 24 to 226, in sRGB levels.
- An aimed card is right for one camera. On an orbit, aim at the hero angle and give the other sides
  a wide bank.
- `size: 512` in `studioEnvironment()` for mirror finishes, 256 for the rest.

## Shadows

PCF, `mapSize` 2,048 on a frustum of 12 m, so 5.9 mm per texel:

| `shadow.radius`   | 1     | 2     | 4     | 8            |
| ----------------- | ----- | ----- | ----- | ------------ |
| Width of the edge | 18 mm | 26 mm | 38 mm | 90 to 105 mm |

- Up to radius 4, the edge is texel x (1.7 + 1.35 x radius). `fitShadow()` and `shadows` use this
  law.
- Softness follows texel size. Halving `mapSize` about doubles it, without the dots of a large
  radius.
- Speckle of a clean watch: 0.55%, its fine relief. All materials double sided: 1.8%. The gate
  stands at 1%.
- `normalBias` 0.070 removed the shadow of a slab 4 cm thick.
- VSM: `bias` -0.0005 on closed meshes.
- Radius counts texels, so a value copied from another scene means nothing.

## Ambient occlusion

- `ssao()` denoises itself and keeps the 4 samples of MSAA. `ao()` (GTAO) needs TRAA, so every pass
  that feeds it takes `{ samples: 0 }`.
- AO weakens on white, because bounced light is counted. Raise the strength. Never set
  `aoMapIntensity` above 1: crevices turn brighter than faces.

## Cost

M5 Max, 1920 x 1080, `frame.sustainedMs`, best of five tries, all variants of the watch page
measured in the same session. Use the differences, not the totals, and measure again on the target
device.

| Page                                                    | Milliseconds |
| ------------------------------------------------------- | ------------ |
| Watch, `WebGPURenderer`, key and backdrop lamp, no post | 0.33         |
| Same, crystal with `transmission`                       | 0.49         |
| Same, crystal with `transmission`, double sided         | 0.82         |
| Same as the first row, with GTAO and TRAA               | 1.22         |
| Watch, `WebGLRenderer`, with the overhead light         | 0.43         |
| Room, probe grid, SSAO, WebGPU                          | 1.02         |

Use `reflectionGlass()` for clean flat glass: no extra pass. A dome, or glass on a page color, needs
`domeGlass()` of [materials.md](materials.md). Keep `transmission` for thick glass that bends what
is behind it.

## Interiors

- Light map: 1,024 px for a room of 6 m, 256 samples. The bake reads one color per material and
  ignores instanced, batched and skinned meshes.
- A bake with textured materials left white: average picture level 100 instead of 88, and 0.7 stops
  less range. Set the mean color.
- Probe grid: about one probe per 0.6 to 0.75 m here, 16 px captures, 3 bounces. One per meter is
  the starting point in Ben Houston's talk.
- To spread a new bake over frames, bake ranges, one pass per bounce:
  `grid.bake(renderer, scene, { start, count, pass: 0 })` until the grid is complete, then `pass: 1`
  from `start: 0`, and so on. A range takes no `bounces`: passing it throws. Without the later
  passes, the light has no bounce.
