---
name: scenario-threejs-post-cameras
description: Use when a three.js scene needs post-processing or a camera that works like a photographer's. Covers bloom, depth of field, bokeh, ambient occlusion, motion blur, film grain, vignette, LUT color grading, EffectComposer and RenderPipeline order, TRAA, TAAU, MSAA, FXAA and SMAA; lens, camera height, framing for 9:16, 16:9 and 21:9, dolly, push in, rack focus, handheld, cuts, shot lists, a film that hands the camera to the visitor, a subject beside a panel, a camera behind a walking character; a mirror or wet floor with post effects; matching the camera of a photo. Also for symptoms such as "bloom makes everything foggy", washed out or gray blacks, a halo around the subject, everything out of focus, jagged or crawling edges, ghosting behind moving objects, rain that disappears, bands in a dark sky, a subject cut off on a phone, a camera that jumps or shakes, 3D that does not line up with a photo, or post effects too slow on mobile.
license: MIT
---

# Three.js post-processing and cameras

Expert work here is a frame where nobody notices the effects. The subject reads first, the light
leads to it, and the lens behaves like glass. Every effect has a reason, a cost and a proof that it
does something.

Load `scenario-threejs-expert` first: toolkit, method and general traps. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot
fetch them.

All facts are for r188. "Fallback" means `WebGPURenderer` on WebGL 2.

## 1. Decide first

| Question                   | Default                                                                  |
| -------------------------- | ------------------------------------------------------------------------ |
| Which renderer?            | The one the page has. A new page with temporal effects: `WebGPURenderer` |
| One subject, or a place?   | One subject. Name it, and name what the shot says about it               |
| Which formats?             | 16:9 and 9:16. Each gets its own window for the subject                  |
| Still, film, or live page? | Live page. Lens blur and shutter blur are for shots, not for play        |
| Slowest device?            | A phone: 4 samples, bloom, LUT, grain. No pre-pass                       |

| Renderer                        | Chain                                                                     | You give up                                            |
| ------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------ |
| `WebGPURenderer`, both backends | [references/chain-webgpu.md](references/chain-webgpu.md), complete module | Nothing                                                |
| `WebGLRenderer`                 | [references/chain-webgl.md](references/chain-webgl.md), complete module   | No velocity: no temporal antialiasing, no shutter blur |

Do not port a page only for its effects. If you do port, `scenario-threejs-webgpu` has the order and
the proof.

## 2. Work in this order

1. **Make the picture without effects.** Light, exposure, materials, subject. _Gate:_ on a 100 pixel
   thumbnail the subject is seen first. If not, go to `scenario-threejs-look`.
2. **Place the camera.** Height, then distance, then lens:
   [references/camera.md](references/camera.md). _Gate:_ you can say why this height and this lens.
3. **Frame every format** with `frameMove` of [`scripts/framing.js`](scripts/framing.js). _Gate:_
   `measure()` on `hull( hero, Infinity )`, every vertex, says `inside: true` in each, and each
   capture was opened. If a visitor turns around it, or a panel covers a part: `orbitFrame()`, and
   `proveOrbit()` gives a spill of 0 or less. In a room: `orbitRoom()`, then
   `tj.mjs capture --ends`, and no end is behind a wall.
4. **Write the shot list as data.** Intention, lens, move, seconds, focus:
   [references/sequence.md](references/sequence.md) has five shots, the player, and the handover to
   the visitor and back. _Gate:_ `checkSequence()` and `checkFrames()` of
   [`scripts/sequence.js`](scripts/sequence.js) return empty lists, or you can defend each line.
5. **Add the chain in one piece**, with the settings of section 4. _Gate:_ no console message on the
   target renderer and on the fallback.
6. **Turn each effect off once** with [`prove_chain.mjs`](scripts/prove_chain.mjs). _Gate:_ exit
   code 0. What shows nothing is removed. With cuts, wires or a visitor:
   [`prove_cuts.mjs`](scripts/prove_cuts.mjs) too.
7. **Look at full size.** Outline of the subject, a lamp, the darkest corner, a slow move, a fast
   one. _Gate:_ no halo, no crawl, no band.
8. **Reduce for the device**, in the order of [references/costs.md](references/costs.md). _Gate:_
   `frame.sustainedMs` fits the budget on the real phone.

## 3. The order of the chain

Pre-pass, occlusion, picture, temporal antialiasing, lens, rain and sparks, shutter, bloom, tone
mapping with sRGB, FXAA or SMAA, LUT, vignette, grain, dithering.

Five rules explain it:

- **Occlusion comes before the lighting**, because it belongs in the ambient light.
- **Light stays linear, in half float, until tone mapping.** Lens, shutter and bloom happen in the
  camera, so they need real light values.
- **Temporal antialiasing comes first after the picture**, so later effects read stable edges.
- **Fast transparent things come after it.** Inside it, half of the rain was erased.
- **Film comes last.** LUT, vignette and grain expect display values. Dithering is the last step
  before 8 bits.

### A mirror or a wet floor

`createMirror( floor, { wet: puddles() } )` of [`scripts/mirror.js`](scripts/mirror.js), then
`createChain( ..., { mirrors: [ mirror ] } )`. It blurs by distance, writes the motion of the image
and not of the floor, and gives only its lamps to the bloom. Planar for one flat floor that people
look at, `ssr()` for many or curved surfaces. It draws the scene once more, 46 calls on 254:
[references/mirror.md](references/mirror.md).

### Antialiasing

| Situation                                               | Use                                                                 |
| ------------------------------------------------------- | ------------------------------------------------------------------- |
| Occlusion accumulated over frames, slow or still camera | `traa`, and every moving object writes velocity                     |
| Thin wires                                              | `neverThinner()` with `traa`. On a phone with `msaa`, 4 samples     |
| Things that cross the frame in under a second           | `smaa`, or shutter blur after `traa`                                |
| Bright lamps against the dark                           | `smaa` or `fxaa`. `msaa` and `traa` leave stair steps around a lamp |
| 4K at the limit of the graphics card                    | `taau` at 0.67, one scale on every pass                             |

Measured errors, silent failures and the fix for shaders that move vertices:
[references/antialiasing.md](references/antialiasing.md).

## 4. Numbers

| Value                                                        | Relative to                                                                                                 |
| ------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| Bloom 0.02 to 0.05, no threshold                             | Lamps with emissive 5 to 20 in half float. 0.10 grays the blacks, 0.30 is fog                               |
| Lens blur: f-number and millimeters, 14 px at most           | 1080 lines. 35 mm f/2 at 3 m gives 5 px, 85 mm f/1.4 gives 47                                               |
| Occlusion radius 0.45 m, half size, 25 to 50% on the picture | A street or a room, with `createChain()`. `finish()` of the look skill is another formula: 0.12 m in a room |
| Shutter 180 degrees at 24 per second, 16 samples             | Film. The smear is capped at 5% of the frame                                                                |
| Vignette 0.12, grain 0.03, zero mean                         | Display values, after tone mapping                                                                          |
| Push in at 0.15 to 0.4 m/s, 0.4 s of rest at both ends       | A shot of 4 to 5 s                                                                                          |
| Pan: the frame width in 7 s or more                          | 24 per second                                                                                               |
| Cut: 30 degrees, or 1.6 times the size                       | The same subject in two shots                                                                               |
| Handheld: 0.3% of the frame on average, 2% at worst          | Amount 1 and amount 2                                                                                       |
| Whole chain 2.4 ms, picture alone 0.9, phone set 1.3         | 1080p, fast desktop card, 368 draws. 7.6, 2.3 and 2.9 at 4K                                                 |

Settings per effect, signs of excess, a look in code and `.cube` files:
[references/effects.md](references/effects.md).

## 5. The camera

- **Distance makes the perspective. The lens only crops.** Choose where to stand, then the
  millimeters: `setLens( camera, 50 )`, on a 36 mm film.
- **Height is a statement.** 0.3 to 0.6 m gives the ground half of the picture. 1.4 to 1.6 m is
  neutral.
- **`fov` is vertical.** Frame the subject and not the angle, or a phone shows a sliver.
- **Do not reuse one window for all formats.** Tall: room above. Wide: let the frame cut the legs,
  or the person looks like a stick.
- **One move per shot**, made by a function of time. The aim point moves, the rotation follows.
- **Focus is part of the move.** `apply()` returns the focus distance. Give it to the chain.
- **Behind a walking person:** `createShoulder`. A wall pulls the lens in. A column must not: the
  operator steps around it.

A camera under the player's control belongs to `scenario-threejs-games`. It can import
`createFollow` and `createFree` from [`shots.js`](scripts/shots.js).

### Match a photo

```bash
# $W is the folder of this skill
node "$W/scripts/solve_camera.mjs" points.json
```

Give 8 to 12 points whose real position you know, spread in depth and height, each read in a crop
enlarged ten times. Expect the lens within 0.2 degrees and the position within 1% of the distance. A
cropped photo gives a 13% error unless the center is solved too. The script warns and exits with 2:
[references/camera-from-picture.md](references/camera-from-picture.md).

## 6. Prove it

```bash
node "$W/scripts/prove_chain.mjs" page.html --at 2.4,9 --out captures/proof
node "$W/scripts/prove_chain.mjs" page.html --at 2.4,9 --backend webgl --out captures/proof-fallback
node "$W/scripts/prove_cuts.mjs" page.html --out captures/cuts
```

The first renders one frame with everything on, then with each effect off: difference maps, one
sheet, and numbers for exposure, blacks, bands and flicker. The second compares the first frame
after each cut with a cold start, and measures the shimmer of a thin line. Each runs a broken
version too. The page exposes two small objects, code in [references/proof.md](references/proof.md).
They need the toolkit of `scenario-threejs-expert` beside this skill, or `TJ_LIB` set to its
`tj_lib.mjs`.

Open the sheet. Numbers find haze, bands and flicker. They do not see a bad composition.

## 7. What goes wrong

Silent failures first.

| Seen                                                 | Cause                                                                         | Fix                                                                                                               |
| ---------------------------------------------------- | ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Everything out of focus                              | `cameraNear` and `cameraFar` in a post pass are those of the full-screen quad | Pass near and far of your camera                                                                                  |
| A halo of the subject on the soft background         | `dof()` averages the sharp subject into it                                    | The `lens` pass of the module                                                                                     |
| Motion blur worse than none                          | Velocity used raw. It is in -1 to 1, y up                                     | `velocity.xy * vec2( .5, -.5 )` times the shutter                                                                 |
| Fast wheels or propellers break into slabs           | A velocity is a straight line, a spoke turns                                  | `wheels` of the module: along the circle, caliper sharp                                                           |
| Smear on a flag or a wind shader                     | Velocity does not know `positionNode`                                         | Assign `positionPrevious`                                                                                         |
| Edges crawl with a still camera                      | `taau` reads two sizes. A formula becomes a full-size texture                 | One `setResolutionScale()` for all passes, `convertToTexture( c, null, null, { resolutionScale } )`               |
| A neon sign loses its glow behind glass or smoke     | The emissive attachment has no blend mode                                     | `both.setBlendMode( 'emissive', new THREE.BlendMode( THREE.NormalBlending ) )` on the `mrt()`, as the module does |
| Far surfaces flicker in a long view                  | `near` is too small                                                           | Raise `near` first. Then `reversedDepthBuffer: true`, never with a `reflector()` in view                          |
| Frame time stays when a lamp is off                  | At intensity 0 it still draws its shadow map                                  | `light.shadow.autoUpdate = light.intensity > 0` at each change. Not on a light kept at 0 for its shadow           |
| Rain or sparks half gone                             | Temporal pass                                                                 | Overlay after it                                                                                                  |
| Memory grows at each quality change                  | Hidden texture of an effect, not disposed                                     | Make it in the chain, as the module does                                                                          |
| Exported film frozen, only grain moves               | Several renders in one frame number                                           | `frameAutoUpdate = false`, `updateFrame()`                                                                        |
| One smeared frame at each cut, a pale trace after it | The camera jump is in the velocity, and old history is kept                   | `chain.cut()` clears both                                                                                         |
| A reflection smears in a slow move                   | Velocity of the floor, not of the image                                       | `createMirror()`                                                                                                  |
| The picture jumps when the visitor takes over        | The controls start from their own place                                       | `createDirector()`                                                                                                |
| Pale picture, gray blacks                            | sRGB applied twice                                                            | One conversion. `gammaCorrection = false` in n8ao                                                                 |
| White paper glows like a lamp                        | Bloom after tone mapping, or an 8-bit buffer                                  | Half float, bloom before                                                                                          |
| Grain gets coarse after a minute or two              | The seed is a float and runs out of digits                                    | Count in `uint`, as the module does                                                                               |
| Grain shows a woven pattern                          | Interleaved gradient noise                                                    | White noise, two values summed                                                                                    |
| Bands in the night sky                               | No dithering                                                                  | `dither()` last                                                                                                   |
| Left and right swap at a cut                         | The camera crossed the line of action                                         | `checkCuts()`                                                                                                     |
| Two backends give identical numbers                  | The fallback was never used                                                   | Print `renderer.backend.isWebGPUBackend`                                                                          |

## 8. Generated assets

Effects, camera path, framing and grain are code. Generated media wins in the far background and
close to the lens:

| Need                                         | Skill                                 | Fix before it ships                                               |
| -------------------------------------------- | ------------------------------------- | ----------------------------------------------------------------- |
| A far skyline or landscape behind the blur   | `scenario-image`, `scenario-skyboxes` | Match horizon and lens with the solver. No blur or grain baked in |
| A graded still that sets the look of the LUT | `scenario-image`                      | Read its curve and tints. Middle gray stays gray                  |
| Wet stone, plaster, metal close to the lens  | `scenario-textures`                   | Tiling checked at 3 x 3, sharp at the focus distance              |
| A final film look over a gray previs         | `scenario-video`                      | The code keeps timing, layout and cuts. Check each cut frame      |

With Scenario MCP: `recommend` with quality priority, then `search` for the newest,
`model_schema_get`, `model_run` with `dry_run`, the real run, and `jobs_wait` until nothing is
pending. Stop on `no_match`. With nobody there to approve a paid run, finish the shot with code only
and list what to generate.

## 9. Handoffs

- Light, exposure, tone mapping, materials, mirrors on `WebGLRenderer`: `scenario-threejs-look`.
- Moving a composer page to nodes: `scenario-threejs-webgpu`.
- Play cameras, aim, shake from hits: `scenario-threejs-games`.
- Sparks, smoke, trails for the overlay: `scenario-threejs-vfx`.
- Heat, adaptive quality, phones: `scenario-threejs-performance`.
- Export of a whole film with sound: `scenario-threejs-film`.

References: [chain-webgpu.md](references/chain-webgpu.md),
[chain-webgl.md](references/chain-webgl.md), [effects.md](references/effects.md),
[mirror.md](references/mirror.md), [antialiasing.md](references/antialiasing.md),
[costs.md](references/costs.md), [camera.md](references/camera.md),
[sequence.md](references/sequence.md), [camera-from-picture.md](references/camera-from-picture.md),
[proof.md](references/proof.md), [sources.md](references/sources.md).

Files used by the commands above: [scripts/solve_camera.mjs](scripts/solve_camera.mjs).
