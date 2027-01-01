# Composing a place, then lighting it

The order that worked: draw the plan in numbers, choose the views, set light, wind and haze once,
then build. A place built first and framed later has no good view.

## The plan is code

Everything starts from one function: the distance to the shore line, in meters, negative in the
water. Paths, trees, grass, sand and wet stones all read it.

```js
const shore = (x, z) => 9 + 15 * Math.sin(z / 41 + 0.4) + 74 * Math.exp(-(((z + 150) / 40) ** 2)) - x + 3 * noise(x / 19, z / 19);
```

The first terms draw the beach, the exponential pushes a headland into the sea, the noise breaks the
line at 19 m. Change a term, and the ground, the plants and the foam follow.

Anything placed by a search along that line, such as a jetty, must throw when it finds no water. In
a meadow it gives no error, and in a wide view nobody sees it.

`Land` takes a `place`:

| Field                           | What it returns                                                                                                            |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `center: [x, z]`                | Middle of the fine square, on the walk                                                                                     |
| `fine(x, z)`                    | Height in meters inside 224 m of the center, water at 0                                                                    |
| `coarse(x, z)`                  | Height out to 4.1 km, before erosion                                                                                       |
| `masks(x, z, height, up)`       | `[grass, shore, path, forest]`, each 0 to 1. `up` is the vertical part of the normal                                       |
| `erosion: { drops, min, keep }` | For `coarse` only: number of drops, the height under which none starts, the share of steep raw rock kept (0.8 in the lake) |

`assets/world/place.js` is a full example with a path, a cliff, a jetty and a building pad.
`assets/cove.js` is the smallest complete place.

## Five decisions before any mesh

1. **Where the visitor enters, and what pulls the eye.** One landmark, 40 to 80 m away, set a third
   of the way in from an edge. In the lake it is a wooden house on a point.
2. **The line that leads there.** A path, a shore or a row of posts that starts at a lower corner
   and bends once. A straight path makes a corridor.
3. **Three distances.** Something within 2 m of the lens, a middle with the subject, a far range.
   Remove one and the picture is flat, whatever the materials.
4. **Scale.** Two objects of known size at different depths: a door 1.9 m, a bench 0.45 m, planks 14
   cm, fence posts 1 m.
5. **The sun, chosen for the view.** Next section.

Then write three views as positions and targets, one of them at 1.65 m with plants near the lens.
Plants placed by hand for a view are a decision: `lake.js` puts 9 trees, 11 shrubs, a mass of 22
more and every stone family by hand, and scatters the rest. The `chance` functions must reject a
tree in front of a lens or between it and the landmark.

A horizon at the middle of the picture gives two weak halves. `world_check.mjs` reports its height
for each view. Aim at 0.35 to 0.45 or 0.55 to 0.65 from the bottom.

## The sun of a view, and its three masses

A place can be right in every detail and look flat. The lake was: with the sun at 74 degrees from
the view and a haze of 0.15, its darkest 2% sat at 57 of 255.

**Where the sun goes.** Angle between the axis of the view and the sun, on the map:

| Angle                               | What it gives                                                                           | For                                            |
| ----------------------------------- | --------------------------------------------------------------------------------------- | ---------------------------------------------- |
| 30 to 60 degrees, in front          | Leaves and grass glow, trunks and stones turn dark toward the eye, shadows come forward | The main view, water, autumn, morning, evening |
| 60 to 110 degrees                   | Relief of rock and walls                                                                | Cliffs, buildings, mountains                   |
| Over 140 degrees, behind the viewer | Flat                                                                                    | Nothing here                                   |

- Height 15 to 25 degrees. First read how high the ridge stands on that side: 12.5 degrees for the
  lake, so a sun at 18 clears it. Lower, and the whole valley is in shade.
- One sun cannot serve every view. Choose it for the main one, turn the others around it, or give a
  view its own hour.
- A sun just outside the frame whitens the sky near it. Lower `mie` (0.0022 instead of 0.004), thin
  the haze to 0.06, and cap what enters the bloom. Otherwise a veil lifts every black.

**What glows, what stays black.** Glows: grass, needles, thin leaves, the edge of water. Stays near
black: under trees, between stones, under eaves, the side of a trunk toward the eye. Check that the
second list exists in the picture. Contrast added in the final pass does not replace it.

**Three masses of value.** Squint, or shrink the capture to 60 px. Dark warm foreground, dark cool
water or trees in the middle, light far range. Two neighbors with the same value merge.

**The layout that carries it.**

- A shore or path on a diagonal, from a lower corner to the landmark.
- Overlaps: a stone in front of the water, the point in front of the far bank, trees in front of the
  mountain. Planes set side by side read as a stage.
- One large stone on a third, its feet in the water. One color mass in a lower corner, not five dots
  of it.
- The landmark can be small. It must stay whole and stand against another value.
- Colors spread inside one family: yellow to rust, with dark evergreens between. A forest of one
  orange reads as paint.

Measured on captures, out of 255:

| Shore view                                                    | Darkest 2% | Middle | Lightest 2% | Spread |
| ------------------------------------------------------------- | ---------- | ------ | ----------- | ------ |
| Reference picture                                             | 28         | 100    | 225         | 0.193  |
| Before: sun at 74 degrees, haze 0.15, contrast 1.16           | 57         | 135    | 203         | 0.147  |
| After: sun at 44 degrees, haze 0.06, contrast 1.38, new shore | 34         | 102    | 249         | 0.220  |

`node scripts/world_check.mjs page.html --only tone --reference photo.jpg` gives these numbers for
each view, and warns. It knows nothing of layout or color: look too.

`lake.js?plan=a` keeps the first composition and `?plan=b`, the default, the second. Open both once:
the materials are the same.

## One light, one wind, one haze

`assets/world/air.js` holds the numbers that every material reads, in one uniform set `U`: sun
direction, color and strength, sky light, wind direction and speed, haze per kilometer, mist, wet,
snow, cloud, time.

**Units.** The light of the whole sky on flat ground is 1. The sun is a multiple of it: 5.6 to 6.4
in clear weather, 3.4 at dawn, 0.35 to 0.5 in the packaged rain and snow, 0 under full cloud.
`Sky.set()` sums the sky it just drew, so the ratio holds at every hour, and one exposure value sets
the picture.

**Sky.** The sky model of three.js is drawn once into a table of 512 by 128 texels, then everything
reads the table: dome, haze, water, reflections. Rows follow the square root of the elevation, so
half of them lie under 15 degrees. Clouds are one flat layer, lit by two samples toward the sun.

**Haze.** Its color is the sky behind the point, so the last ridge melts into the sky by
construction. Density falls with height, and blue is lost first. Rays that look down take the mean
of the sky, half desaturated. Mirrored into the sky instead, they put a blue veil on everything seen
from above.

Visibility in kilometers is about 3.9 divided by the density per kilometer: 0.14 gives a clear 28
km, 0.85 a wet 4.6 km.

**Shade.** Sky light alone makes shade too blue and turns yellow leaves olive. A camera balanced for
daylight, in a green place, does not see that. Here 38% of the color of the sky light goes back to
gray, and foliage gets one bounce of its own color.

**Wind.** `wind(p)` returns meters per second at a point: two noises of 190 m and 61 m that travel
downwind. Grass, needles, shrubs, ripples and mist read the same call, so a gust crosses the meadow,
then the water.

```js
import { U, Sky } from './world/air.js';
const sky = new Sky(renderer);
await sky.set({ elevation: 18, azimuth: -65, sun: 6.4 });   // azimuth 0 looks to -z, 90 to +x
sky.dome(scene);                                             // also sets scene.environment
scene.fogNode = sky.fogNode();
sky.aim(sun);                                                // your SunLight: direction, color, strength
U.hazeKm.value = 0.06; U.windSpeed.value = 3.4; U.cloud.value = 0.4;
```

### Three costs that three.js does not announce

Counted in r188, with the same picture before and after. The full list is in the performance skill,
`references/hidden-costs.md`.

| Usual code                                             | What happens                                        | Cure, already in the modules                                                                |
| ------------------------------------------------------ | --------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| A procedural sky drawn first                           | It is shaded under every hill that hides it         | `sky.renderOrder = 1`: opaque things first                                                  |
| `reflector()` on water drawn early, or with a pre-pass | Shadow maps draw twice, or the whole mirror does    | `water.renderOrder` above the rest, `bounces: false`, and hide by `visible`, never by layer |
| A sun at intensity 0 behind clouds                     | Its cascades are still drawn: 394 draws against 262 | `sky.aim(sun)`: it stops them under 0.02                                                    |

A light version that drops the final `RenderPipeline` also drops its 4 samples, and every tree gets
a black edge. Create the renderer with `antialias: true` in that case.

Another: `uniform()` belongs to each object. Six shared values in every material meant 355 buffer
writes a frame in the lake, and 103 after `u.setGroup(renderGroup)`.

## Time of day and weather

`MOODS` in `weather.js` holds one row per hour: afternoon, dawn, rain, snow, night. A row sets sky,
sun, haze, mist, wet, snow, wind, clouds and exposure together. Changing the sun alone is the usual
mistake: dawn also means low wind, mist on the water, dew and a longer exposure.

To move the sun while the page runs, three calls, in this order:

```js
await sky.set({ elevation: 34, azimuth: 40, sun: 6.4 });   // the table and the reflections, into the same targets
await land.setSun(sky.dir, { ms: 4 });                     // which ground, ridges and far trees the hills hide from it
sky.aim(sun);                                              // the lamp
```

Forget the second, and slopes keep the shade of the old hour. `ms` spreads the rays over frames, 4
ms in each, and the picture changes at the end. Leave it out behind a black screen. For an hour that
flows, turn the lamp each frame and make the first two calls each time the sun has moved by a degree
or two.

### Night

A lower exposure alone gives a gray day. What reads as night is light far brighter than the sky,
from things one can see. `lake.js?mood=night` and `brook.js?mood=night` show it.

| Element      | Value                                                                                            |
| ------------ | ------------------------------------------------------------------------------------------------ |
| Moon         | It takes the place of the sun: 4.4 times the sky, same path, same shadows, 27 to 34 degrees high |
| Exposure     | 0.1 with the contrast of the lake's last pass, 0.18 without a pass                               |
| Stars        | `U.stars.value = 1`. They fade under 19 degrees, behind clouds and around the moon               |
| Windows      | `glow: 14` on one floor, 5% of it on the other. A house lit in every window looks like a lantern |
| Lamps        | 130 to 170 in the units of this kit, each with a small bright ball where the light starts        |
| Air and wind | Mist 0.02 to 0.03, wind 1.1 m/s, a little dew                                                    |
| Color        | Saturation 0.82 in the last pass: the eye loses color in the dark                                |

- **No `castShadow` on a lamp here.** The materials multiply the shadow of every casting light by
  the hill shade of the sun, through `receivedShadowNode`. A lamp that casts goes dark on the side
  the moon does not reach.
- A room lit from inside shows each open joint of the wall as a bright line. `buildHouse()` closes
  the one above the stones.
- Water needs nothing more: the mirror of the lake draws the windows, and the river finds the
  lantern in the picture.
- A person or an object lit by lamps: the night recipe of `scenario-threejs-look`. Its azimuth
  starts at +z, that of `Sky` at -z.

## The page

Copy `assets/world/` and one of the three pages into the project. They need this HTML. A
`WebGPURenderer` falls back to WebGL 2 by itself; `?backend=webgl` forces it.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width" />
<title>Cove</title>
<style>html, body { margin: 0; height: 100%; overflow: hidden; background: #9fb4c4 } canvas { display: block }</style>
<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.188.0/build/three.webgpu.js",
  "three/webgpu": "https://cdn.jsdelivr.net/npm/three@0.188.0/build/three.webgpu.js",
  "three/tsl": "https://cdn.jsdelivr.net/npm/three@0.188.0/build/three.tsl.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.188.0/examples/jsm/"
} }
</script>
<script type="module" src="cove.js"></script>
</html>
```

`?tex=textures/` reads generated materials from a folder. Without it, `tiles.js` paints stand-ins
with the same average colors, so the place is complete before any asset exists.
