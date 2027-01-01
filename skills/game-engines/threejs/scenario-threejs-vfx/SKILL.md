---
name: scenario-threejs-vfx
description: Use when a three.js game, film or page needs visual effects, or when they look cheap, muddy, flat or slow. Covers particles, flipbooks, sprite sheets, explosions, fireballs, projectiles, sword trails, slashes, hit sparks, hit flash, spells, magic circles, healing, portals, fire, smoke, dust, embers, water splash, ripples, lightning, shockwaves, screen distortion, decals, scorch and burn marks, dissolve, on WebGLRenderer, WebGPURenderer and TSL. Also for symptoms such as particles that vanish or turn black, smoke with hard edges against the floor, a halo around characters in front of smoke, a trail that twists or pinches, flames like petals, sparks always in front, black dots along edges, a black screen after adding an effects pass, fps that drops when several explosions overlap, a decal that slides on a walking character, a target the player can no longer see, or a request to make combat feel stronger.
license: MIT
---

# Three.js Visual Effects

An effect is a message with a schedule. An expert decides what it tells the player, writes its
phases in milliseconds, draws one readable shape, and only then adds light and color. The set
reacts, the target stays visible, and ten at once cost little more than one. A beginner starts from
a particle system and turns the brightness up.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## Decide first

| Question                           | Default                                                                                                                                                                      |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| What must the player understand?   | One sentence. "This will hurt you there", "you hit", "this door is open"                                                                                                     |
| What must it never hide?           | The outline of the target and the next threat                                                                                                                                |
| Darkest and brightest set?         | Test both. By day, added light barely shows, and the dark parts carry the shape                                                                                              |
| How many at once, on which device? | 10 on a desktop, 3 on a phone                                                                                                                                                |
| Which renderer?                    | `WebGPURenderer` with its fallback. An existing `WebGLRenderer` project: [references/webgl.md](references/webgl.md)                                                          |
| Which camera?                      | `PerspectiveCamera` only: under an `OrthographicCamera` smoke disappears without an error. For an isometric view, keep it far away, with a field of view of 10 to 15 degrees |
| Realistic or drawn?                | Realistic: baked sheets. Drawn: shapes by formula, 3 hard values, fewer sparks                                                                                               |
| Game or film?                      | Same code. In a film, everything is triggered at load and only the time changes                                                                                              |

## Start

1. Copy [scripts/fx](scripts/fx) into the project: 17 small modules, no dependency besides three.
   Base: [core](scripts/fx/core.js), [noise](scripts/fx/noise.js),
   [pipeline](scripts/fx/pipeline.js); Particles: [sheets](scripts/fx/sheets.js),
   [streaks](scripts/fx/streaks.js), [debris](scripts/fx/debris.js); Motion:
   [comet](scripts/fx/comet.js), [trails](scripts/fx/trails.js),
   [lightning](scripts/fx/lightning.js); Water, floor: [splash](scripts/fx/splash.js),
   [ground](scripts/fx/ground.js); Screen, body, shapes: [shocks](scripts/fx/shocks.js),
   [surface](scripts/fx/surface.js), [shapes](scripts/fx/shapes.js), [hold](scripts/fx/hold.js);
   WebGLRenderer: [fx_gl](scripts/fx/fx_gl.js); Checks: [probe](scripts/fx/probe.js).
2. Bake the sheets once, about a minute each:
   `node scripts/bake_fx.mjs explosion --out fx-sheets/explosion.png`, then `flame`, `smoke` and
   `dust`.
3. Take the functions you need from [references/recipes.md](references/recipes.md).

```js
const kit = await createFxKit({ renderer, scene, camera, sun, sky, sunDir, night: false, sheets: 'fx-sheets/' }); // once, at load
const hitAt = fireball(kit, { from: hand, to: chest, now });
explosion(kit, { at: chest, away: towardAttacker, now: hitAt });   // may be called ahead of time
drawFx(kit, now);                                                  // each frame, instead of renderer.render()
```

The recipes cover projectile, explosion, brazier, blade trail, hit, cast, healing, portal, warning
zone, beam, shield, lightning, splash, dust, scorch, burns, rim flash and dissolve. Pass
`atOnce: 10` for ten explosions together, or the pools drop the oldest chips and marks.

## Workflow

Do not pass a step while its gate fails.

1. **Brief and phases.** Fill the five lines and the phase table of
   [references/design.md](references/design.md). Zero is the impact. _Gate: each layer has one phase
   and one job. A layer without a job is removed._
2. **Shape, in gray.** Build the main shape alone, no glow, no color. Freeze it at the peak. _Gate:
   a black silhouette of the frame says which effect it is._
3. **Value.** Put the dark next to the light: soot, dark core, smoke behind. Keep white for the
   impact. _Gate: the impact is the strongest frame of the strip._
4. **Place.** Grow the volume on the attacker's side, behind and around the target. _Gate:
   [`fx_read.mjs`](scripts/fx_read.mjs) passes on both sets (next section)._
5. **The set reacts.** Lamp, mark, dust, chips, ripples. _Gate: hide the effect itself. The set
   alone still shows that something happened._
6. **Color,** with the final tone curve on. _Gate: the hue is still the one you chose, by day and at
   night._
7. **Body.** Rim flash, burn, hit stop, shake. The last two belong to `scenario-threejs-games`.
   _Gate: the pose stays readable during the flash._
8. **Cost.** Ten at once, then the cures below, in order. _Gate: one and ten add the same draw
   calls, not counting floor marks, and one depth copy per pass._
9. **Look.** A strip of 8 to 12 frames on both backends, then the impact at full size. Name what a
   player would point out, correct one or two rounds, keep the best. _Gate: the list of
   [references/check.md](references/check.md)._

## Is the target still visible?

```bash
node scripts/fx_read.mjs fight.html --event impact --at 0,.05,.1,.2,.4 --out shots/read
```

It compares the outline of the target with and without the effect. Pass: the share kept is never
under 50% for more than 50 ms, and at least 70% from 100 ms after the impact. The page needs a small
probe, described in [references/check.md](references/check.md).

The same explosion kept 87% at night and 79% by day when it grew beside the target, and 39% when it
grew over it. Both looked good in a single frame.

## Numbers

For a hero of 1.75 m. The full layer table, with size, life, count and blend, is in
[references/design.md](references/design.md).

| Value                                           | Relative to                                                                  |
| ----------------------------------------------- | ---------------------------------------------------------------------------- |
| Peak in the first quarter                       | visible life of the effect                                                   |
| Hit stop 2 to 4 frames, 8 to 12 for a heavy hit | 60 fps. Shake and interface go on                                            |
| Explosion: 3 to 4 blasts, 35 to 60 ms apart     | all born inside the first one                                                |
| Growth: half of it in the first sixth           | life of a puff, on a logarithmic curve                                       |
| Lamp 28 cd at night, 112 by day                 | blast of 1 m radius, 0.5 m off the target. 4.5 and 16 for a cut              |
| Lightning: 60 ms leader, then 1, 0.55, 0.3      | brightness of the strokes, a new path each time. One bolt per second at most |
| Splash height: speed squared over 19.6          | 3.7 m/s gives 0.7 m                                                          |
| Shockwave 0.012 to 0.022                        | share of the screen height. Halve it for ten at once                         |
| Soft fade 0.3 to 0.5 m, 0.06 m in a bowl        | distance to the surface behind                                               |
| Sparks at least 1.3 pixels wide                 | thinner ones shimmer: lower the opacity instead                              |
| Blade trail 0.16 s                              | inside the strike window only                                                |

## Blending, once and for all

One blend state for everything: `ONE, ONE_MINUS_SRC_ALPHA`, with a color already multiplied by its
opacity. Alpha 0 adds light, 1 hides, 0.35 is fire that holds on a white wall. Smoke and sparks of
one scene then sort by `renderOrder`. `fxMaterial()` sets it. The half-size pass is another scene,
drawn over the main one: there, smoke always covers the sparks. `embers: true` in the kit draws the
sparks in that pass too.

## What it costs, and the order of the cures

Overdraw is the price: how many transparent layers cover each pixel. Particle count hardly matters.
One layer of soft smoke costs about 0.017 ms per million pixels on a fast desktop GPU, so 15 layers
over a 4K screen take about 2 ms. A phone is many times slower.

Cost of a full-screen smoke after each cure, alone, against the plain version:

| Order | Cure                                                                | WebGPU | Fallback |
| ----- | ------------------------------------------------------------------- | ------ | -------- |
| 1     | A third of the puffs, larger and denser                             | 48%    | 45%      |
| 2     | Own pass without multisampling                                      | 54%    | 60%      |
| 3     | The same at half size. The depth-aware join adds no measurable cost | 32%    | 17%      |
| 4     | Pixel ratio 1.5 on phones                                           |        |          |

`createFxPipeline` does 2 and 3. Hashed alpha gives the worst picture. A quarter of the size saves
little more and looks soft. Ten explosions at once made 6.4 layers on average. At 1080p on the
fallback they added 0.27 ms at half size and 0.68 ms at full size.

Then the pools: one per kind of matter, created at load, lamps included. Draw everything once behind
the loading screen, or the first explosion freezes the game: `scenario-threejs-performance`.

## What goes wrong

The first seven give no error, or none that names the cause.

| Symptom                                                | Cause                                                                                              | Fix                                                                 |
| ------------------------------------------------------ | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| Embers vanish, smoke turns dark                        | `premultipliedAlpha: true` on a node material multiplies twice                                     | `CustomBlending`, as in `fxMaterial()`                              |
| Black everywhere the effect is not                     | `setClearColor(x)` sets alpha 1, so the small pass is opaque                                       | `setClearColor(0, 0)` for the effects pass alone                    |
| Black or empty picture on WebGPU, fine on the fallback | A mirror or a target without multisampling shares the depth node                                   | Give it the `samples` of the main pass: `reflector({ samples: 4 })` |
| Black dots along edges, fallback and WebGL             | `pow()` of a varying just under 0                                                                  | `.max(0)` before `pow`                                              |
| Frame time grows with each effect type                 | Each `viewportDepthTexture()` and `viewportSharedTexture()` copies the screen                      | One shared node of each, `viewportTexture()` for the picture        |
| Shadow stays after the dissolve                        | `Discard()` in `fragmentNode`, or in `colorNode` of an opaque material: the shadow pass skips them | `maskNode`: it cuts the body and its shadow                         |
| Rectangles of fog around each puff                     | Fog also reaches a `fragmentNode` and ignores alpha                                                | `fog: false` and `fxFog(scene.fog)`, done by the kit                |
| All waves play at load                                 | Their time starts at 0                                                                             | Send only the active ones                                           |
| The recovery shows a bigger arc than the cut           | The trail records all the time                                                                     | Gate it on the strike window                                        |
| Bright diamond behind a projectile                     | Head and trail add their light                                                                     | One shape for both: `comet.js`                                      |
| Trail pinches or twists                                | Its side flips when the path folds                                                                 | Carry the sign from tail to head                                    |
| Flames like petals                                     | Separate sprites with one outline each                                                             | One baked flame sheet, bent by noise                                |
| Fire turns salmon                                      | Sunlight added to burning gas                                                                      | Light the soot only                                                 |
| Body all white on a hit                                | Flash on the whole surface, or a normal map in the rim                                             | Rim from `normalViewGeometry`, power 3.6                            |
| Dust like cotton balls                                 | Few, opaque, bright                                                                                | Wider edge, darker, opacity 0.6                                     |
| Halo around a hero in front of smoke                   | Plain enlargement of the small pass                                                                | Weight by depth                                                     |
| Mark slides on a walking body                          | Decal in world space                                                                               | `skin.burn()`, on the bind pose                                     |
| Puffs swap when the camera turns                       | Instances are drawn in the order of birth                                                          | Fewer, thinner, or sort them                                        |

## Generated assets

Code wins for everything that reacts: trails, waves, bolts, rings, splash, the fire sheets of
[`bake_fx.mjs`](scripts/bake_fx.mjs). Generate through Scenario MCP what code draws badly:

- **Painted or stylized flipbooks**: `scenario-sprite-animation`. Before use: black background to
  alpha from luminance, color divided by alpha, frames centered, same exposure in all of them, last
  frame empty.
- **Scorch, crack, blood, runes, brush noise**: `scenario-textures`. Ask for flat gray without
  shadow. The edge must reach 0 before the border.
- **Sounds**: `scenario-audio`. Charge, release, impact and tail as four files, so that each follows
  its phase. The impact starts within one frame of the flash, and never at the same pitch twice.
- **Chips, shards, weapon that emits**: `scenario-3d`. Ask for a texture without painted glow, or it
  fights with the flash and the burns.
- **Reference strip of the desired effect**: `scenario-image`. Read its shapes and values. Never use
  it as a texture.

For each: `recommend` with quality priority plus a search of the newest models, `model_schema_get`,
`dry_run`, `model_run`, then `jobs_wait` until nothing is pending. On `no_match`, stop and say so.
When nobody can approve a paid run, build with code and list the asset as missing.

## Hand over

- TSL, compute, porting GLSL: `scenario-threejs-webgpu`.
- Light, exposure and tone curve of the set: `scenario-threejs-look`. Do it before the effects.
- Hit stop, damage timing, input: `scenario-threejs-games`. Shake and bloom:
  `scenario-threejs-post-cameras`.
- Clips, sockets, contact frame of a blow: `scenario-threejs-characters`.
- Seas, rivers, weather, volumetric clouds: `scenario-threejs-worlds`. First-use freeze, phones:
  `scenario-threejs-performance`.

References: [design.md](references/design.md) (brief, phases, layer table),
[recipes.md](references/recipes.md) (every effect as a function),
[techniques.md](references/techniques.md) (how each module works), [check.md](references/check.md)
(readability, overdraw, strips), [webgl.md](references/webgl.md),
[sources.md](references/sources.md).
