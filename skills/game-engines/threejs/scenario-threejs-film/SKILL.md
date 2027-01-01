---
name: scenario-threejs-film
description: Use when a video file has to come out of three.js, such as a short film, launch video, product shot, teaser, title sequence, looping clip, trailer of a game or previs for a video model. Covers rendering a WebGL or WebGPU scene to MP4 frame by frame, ffmpeg, WebCodecs, an export or download button, 16:9 and 9:16 versions, seek(t), motion blur, depth of field, cuts on the beat, music and sound effects, titles and safe areas. Also for symptoms such as "record the canvas", a screen recording that stutters, an export that is black, frozen, too slow or crashes after a few hundred frames, flicker or jumps between frames, colors paler than on the page, particles or physics that change at each render, animation out of sync with the sound, wheels or gears that shimmer, a video with a title hidden by the buttons of the app, or a film that is "just a turntable".
license: MIT
---

# Three.js films, frame by frame

Expert work here is a film that tells one thing, and a page that can draw any second of it on
demand. The picture is judged on the finished file, not in the browser. The same frame comes out
identical, whatever was drawn before it.

Load `scenario-threejs-expert` first: toolkit, method and general traps. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot
fetch them.

**Motion design.** If the agent has a skill for motion design or code films, load it for the brief,
the beat map and 2D type. Otherwise [references/directing.md](references/directing.md) and
[scripts/film_sound.mjs](scripts/film_sound.mjs) cover what is needed. A 3D canvas changes three
common habits of that work:

1. Headless Chrome draws WebGL on the real graphics card. Do not add software rendering flags.
2. Read the canvas, do not screenshot the page: it is more than 30 times faster at 1080p.
3. Label the transfer curve of the file as sRGB. Matrix and range alone leave middle grays 12 levels
   too light in Chrome.

All facts are for r188. "Fallback" means `WebGPURenderer` on WebGL 2.

## 1. Decide first

| Question                                             | Default                                                                                                                        |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| What changes between the first picture and the last? | Write it in one sentence. No sentence, no film                                                                                 |
| How is it captured?                                  | Frame by frame. In the browser for a download button, in real time only for a take that a person plays                         |
| Length and shots                                     | 30 s, five to eight shots. An ad: 15 s                                                                                         |
| Frame rate                                           | 30. 60 for fast product moves, 24 for a cinema look                                                                            |
| Formats                                              | 1920 x 1080 and 1080 x 1920, each framed on its own. Never crop one into the other                                             |
| Renderer                                             | The one the scene has. Both work                                                                                               |
| Sound                                                | One track, four to six effects, one bed for the place                                                                          |
| Does it loop?                                        | Every motion closes by itself, and the last frame is not the first: [references/page.md](references/page.md#a-clip-that-loops) |
| Does it go over another film?                        | `--alpha`, ProRes 4444: [references/export.md](references/export.md#a-film-with-a-transparent-background)                      |
| Is a video model going to finish the picture?        | No. If yes, this is previs: [references/previs.md](references/previs.md)                                                       |

## 2. Work in this order

1. **Write the story in five lines, then the shot list.** One idea per shot, with size, lens, move,
   light and sound: [references/directing.md](references/directing.md). _Gate:_ a reader of the list
   can say what the turning point is.
2. **Get the music, measure it, place the turning point on its peak.** `film_sound.mjs track`.
   _Gate:_ the beat map gives a time to every cut and every hit.
3. **Build the page around `seek( t )`** with [scripts/film_core.js](scripts/film_core.js):
   [references/page.md](references/page.md). _Gate:_ `film.mjs same` passes with the first moving
   object, not at the end.
4. **One still per shot, in both formats.** `film.mjs stills`. Correct light, place and scale here,
   where a try costs seconds. _Gate:_ you opened one full-size picture per shot, and the first one
   makes a viewer stay.
5. **Draft at 960 x 540** with 3 moments per frame and the sound. _Gate:_ the story reads without
   sound, and nothing drags.
6. **Add the titles.** `film.mjs text`. _Gate:_ no problem in either size.
7. **Render both formats**, join, check. _Gate:_ `film.mjs check` returns no problem, and every line
   of `look` was opened.
8. **Watch it as a director.** Sheets, strips around each hit, crops at full size:
   [references/checks.md](references/checks.md). List visible defects, correct the worst in one or
   two rounds, keep the best version.

All commands belong to [scripts/film.mjs](scripts/film.mjs):

```bash
F=scenario-threejs-film/scripts/film.mjs          # needs ffmpeg, and TJ_PLAYWRIGHT set to the folder that has Playwright
node $F render film/index.html --out out/w --size 1920x1080 --samples film     # repeat until "done": true
node $F join out/w --to out/film.mp4 --sound out/mix.wav && node $F check out/film.mp4 --film out/w/film.json --fx out/fx.wav
```

## 3. The page is a pure function of time

- **Keep three clocks apart.** Film time picks the shot. Story time can slow down. Pose time can
  hold. Most faults come from one clock used in place of another.
- **The shot comes from the frame, never from a moment of the shutter.** Otherwise one picture shows
  both sides of a cut.
- **Seed every random number.** `rng()` for lists, `hash( object, frame )` for a value per frame.
- **Bake physics once at a constant tick**, then read it at any time with `bake().at( t )`.
- **Clips:** `poseClip( action, t )`, then `mixer.update( 0 )`.
- **Effects with a memory** (trails, feedback): `replay()` empties the history and plays the shot
  from its first frame. Leave temporal antialiasing out: its frames never came out the same twice.
- **Footage in the scene** is decoded before the film, or sought to the middle of each frame.
- **Fonts, textures, shaders:** loaded, compiled and drawn once per shot before frame 0.

## 4. The open shutter

`createShutter()` draws each frame several times within half of its duration, and averages in linear
light. One loop gives motion blur, smooth edges, and depth of field with `openLens()`. On WebGPU and
on the fallback, use `createShutterGPU()`.

| Speed of the fastest edge                         | Moments per frame |
| ------------------------------------------------- | ----------------- |
| Up to 14 px per frame                             | 8                 |
| 30 px                                             | 12                |
| 60 px                                             | 17                |
| 120 px                                            | 24                |
| 240 px                                            | 33                |
| Lens blur, any speed                              | 24                |
| A lamp brighter than white that crosses the frame | Twice as many     |

`moments( speedOnScreen( ... ) )` gives the number. Set it per shot: a calm shot at 24 moments
wastes the time that a fast one needs.

Tone mapping, grain and titles come once, after the average.

## 5. Numbers

| Value                                                                                                                               | Relative to                                                 |
| ----------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| 5 to 8 shots, 4 to 6 s each; 1.2 to 2.5 s in an ad                                                                                  | 30 s of story                                               |
| 0.4 s of rest before a cut                                                                                                          | A camera move that ends in the shot                         |
| 0.4 s without any change                                                                                                            | A frozen picture, seen as a fault                           |
| 0.5 s plus 1 s per 17 letters                                                                                                       | A title on screen                                           |
| Margins kept free of text: wide format 5%, and 7% at the bottom; vertical format 14% at the top, 35% at the bottom, 6% at the sides | Taken from ad rules. Check those of the platform            |
| Contact and sound within one frame                                                                                                  | 33 ms at 30 per second                                      |
| -14 LUFS, true peak under -1 dBTP                                                                                                   | Web and social                                              |
| `-crf 14` master, 17 for upload, 20 to embed                                                                                        | 278, 145 and 29 MB for 36 s with grain                      |
| 11 ms per 1080p picture handed to the encoder, 393 ms by screenshot                                                                 | Same run, one moment                                        |
| About 2 minutes per format                                                                                                          | The 36 s test film, 8 to 24 moments, on a fast desktop card |

Routes, encoder line, download button: [references/export.md](references/export.md).

## 6. Direct it

- **Frame 0 is the hook and the thumbnail.** The hero is lit, large and already moving.
- **Take things away before the turn.** Less light, less music, a slower camera. Then the turn, on
  the beat.
- **Every light has a visible source.** Choose what stays black. A dark hero stands against haze or
  a rim of light.
- **Dust, bubbles and sparks come from something that moves.** Wheels and feet mark the ground.
- **One curve drives a whole machine**: rope, drum, gears and load. Separate curves drift apart, and
  the eye sees it.
- **Nothing passes through anything**, in any frame. Measure the distance over the whole shot
  ([references/checks.md](references/checks.md)), then look at contacts at full size.
- **Cut on what changes**, near a beat. Keep exact sync for the two or three hits that matter.
- **The title belongs to the shot.** It has its own dark space, and something in the picture brings
  it in.
- **End with a hold** of 1.5 to 4 s where one small thing still moves.

Lens, height, framing, travel curves and handheld motion: `scenario-threejs-post-cameras`, with
`checkCuts()` on the shot list.

## 7. What goes wrong

Silent failures first.

| Seen                                             | Cause                                                                   | Fix                                                                  |
| ------------------------------------------------ | ----------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Whole frames wrong or repeated, `WebGPURenderer` | `pass()` draws once per animation frame                                 | `createShutterGPU`, or `frameAutoUpdate = false` and `updateFrame()` |
| Frames change with the order of capture          | A clock, `Math.random()`, `Date`, TSL `time`, an effect with a memory   | `film.mjs same` names the frames                                     |
| A character jumps to its first pose              | `mixer.setTime()` after a clip that played once                         | `poseClip()`                                                         |
| The video on a screen shows its first frame only | The server does not support byte ranges, or the texture was not updated | A Blob URL, `needsUpdate`, middle of the frame                       |
| Grays paler than on the page                     | Transfer label missing or `bt709`                                       | sRGB label in `setparams`                                            |
| Labels ignored                                   | `-color_trc` on the output with raw input, ffmpeg 8                     | The filter, not the option                                           |
| Black file                                       | The canvas was read in a later task                                     | Read in the task that drew it                                        |
| `Failed to fetch` near frame 250                 | Chrome keeps the Blobs of a worker that is still running                | End the workers every 40 frames                                      |
| Two figures, half transparent                    | Pose picked per moment on a held pose                                   | Pose from the frame                                                  |
| Three copies of an edge in the blur              | Too few moments                                                         | Section 4                                                            |
| Glass, bubbles or glow vanish in fog             | They write no depth                                                     | Draw them after the fog, with the same depth                         |
| Gears shimmer or turn backward                   | Teeth move near half a pitch per frame                                  | Slower, or larger teeth                                              |
| White fringe on a title                          | Premultiplied color divided or multiplied by alpha again                | `out = picture * ( 1 - a ) + title`                                  |
| A hit is not heard                               | A loud tail covers it, or the file starts with silence                  | Shorten the tail. `mix` aligns on the attack                         |

## 8. Generated assets

Code wins for cameras, timing, light, machines, sets, type and grain. Generated media wins here:

| Need                                  | Skill                                 | Fix before the film                                                               |
| ------------------------------------- | ------------------------------------- | --------------------------------------------------------------------------------- |
| Music, effects, voice                 | `scenario-audio`                      | Measure tempo and peak. Cut to the turn. Ask for a quiet bar before it            |
| A face, an animal, a detailed vehicle | `scenario-3d`                         | Meters, direction, feet at 0, clean materials, enough detail for the closest shot |
| A sky, a far landscape                | `scenario-skyboxes`, `scenario-image` | Horizon and light of the shot. No blur or grain baked in                          |
| A style still before building         | `scenario-image`                      | It guides light and color. It is not in the film                                  |
| Real matter over a gray render        | `scenario-video`, `scenario-seedance` | The guide of [references/previs.md](references/previs.md)                         |
| Clips to join, captions               | `scenario-video-assembly`             | Same size and rate for every clip                                                 |

With Scenario MCP: `recommend` with quality priority, then `search` for the newest,
`model_schema_get`, `model_run` with `dry_run`, the real run, and `jobs_wait` until nothing is
pending. Stop on `no_match`. With nobody there to approve a paid run, finish the picture, deliver it
silent with the beat map and the list of sounds to make, and say so.

Ask for one event per effect, dry, without music. Ask for the music by sections with their lengths
and tempo, then measure what came back.

## 9. Handoffs

- Camera, lens, framing, bloom, occlusion: `scenario-threejs-post-cameras`. Its velocity blur is for
  live pages. A film uses the shutter of this skill.
- Light, materials, tone mapping: `scenario-threejs-look`.
- Machines, props, buildings: `scenario-threejs-modeling`. People and animals:
  `scenario-threejs-characters`.
- Smoke, sparks, trails: `scenario-threejs-vfx`. Ground, water, weather: `scenario-threejs-worlds`.
- A film that plays inside a page, reduced motion, text for screen readers: `scenario-threejs-web`.

References: [page.md](references/page.md), [export.md](references/export.md),
[directing.md](references/directing.md), [previs.md](references/previs.md),
[checks.md](references/checks.md), [sources.md](references/sources.md).
