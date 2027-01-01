# How the modules work, and why

Read a section before changing its module, or to build your own. File names are those of
[scripts/fx](../scripts/fx).

Contents: [one blend state](#one-blend-state),
[soft particles](#soft-particles-and-the-shared-depth-node), [flipbooks](#flipbooks),
[one shape per projectile](#one-shape-per-projectile), [trails](#trails-and-ribbons),
[half-size smoke](#half-size-smoke-and-its-join), [shockwaves](#shockwaves),
[marks](#marks-by-surface), [the target](#flash-and-dissolve), [lights](#lights),
[lightning](#lightning), [splash](#splash), [pools and time](#pools-and-time).

## One blend state

Everything uses `ONE, ONE_MINUS_SRC_ALPHA` with a color already multiplied by its opacity. Alpha is
then free: 0 adds light, 1 hides, 0.35 does both.

```
vec4(color * a, a)         matter: smoke, dust, soot
vec4(color * a, 0)         light: sparks, bolt
vec4(color * a, a * 0.35)  fire that must hold on a bright wall
```

- On a node material, set `CustomBlending` by hand, as `fxMaterial()` does.
  `premultipliedAlpha: true` multiplies the color a second time in r188: embers vanish and smoke
  goes dark, with no message.
- On `ShaderMaterial` with `WebGLRenderer`, `premultipliedAlpha: true` with `NormalBlending` is
  right. See [webgl.md](webgl.md).
- `side: DoubleSide` on a transparent material draws twice. `forceSinglePass: true` stops it.
- A `fragmentNode` skips the lights, not the fog. The scene fog is mixed into the color and ignores
  alpha: an empty corner under half fog reads half the fog color, on both backends. So
  `fxMaterial()` sets `fog: false` and mixes the fog times `a` itself. `fxFog(scene.fog)` gives it
  the values, for the main scene and for the half-size pass. A `scene.fogNode` is not read: mix it
  in your own node.

## Soft particles and the shared depth node

A puff that cuts the floor shows a straight line. Multiply the **whole** vec4 by
`soft(meters, depth)`: 0.3 to 0.5 m for smoke, 0.06 for a flame in its bowl, 0.05 for a spark.

- `sceneDepth` is the only `viewportDepthTexture()` of the project. Each new node, and each
  `softParticles()` without its `viewportDepth` option, copies the whole depth buffer again. 8
  materials made 8 copies; one node made one.
- The same goes for the picture. `viewportSharedTexture()` copies again at each `.sample()`. One
  `viewportTexture()` kept in a variable copies once per pass. In the test fight that was 10 copies
  per frame, then 4.
- `positionView` follows `positionNode`, not `vertexNode`. A billboard written in `vertexNode` gets
  a wrong fade.
- A depth copy belongs to one sample count. See the `samples` row of the table in SKILL.md.

## Flipbooks

`scripts/bake_fx.mjs` computes a small fluid volume and writes a sheet with three data channels:
opacity, light from above, heat. The shader turns heat into color and light into gray. So the same
sheet works by day, by night and in blue. `loadSheet(url)` reads the PNG and the JSON beside it.

```bash
node scripts/bake_fx.mjs explosion --out public/fx-sheets/explosion.png --grid 104 --px 192
node scripts/bake_fx.mjs flame     --out public/fx-sheets/flame.png     # loops, stands on its bottom edge
node scripts/bake_fx.mjs smoke     --out public/fx-sheets/smoke.png
node scripts/bake_fx.mjs dust      --out public/fx-sheets/dust.png
```

It takes about one minute per sheet and needs no package. Its `check` must say `emptyLast: true`,
except for the flame, which loops and says `null`. `touchesBorder` counts the frames in which matter
reaches the border of the frame: 3 to 8 frames out of 64 stayed invisible.

- Blend two frames. Without it, 64 frames over 0.8 s look like a slideshow.
- Break the repeat: mirror one half of the puffs, give each a `seed`, bend the lookup with noise
  (`curl` 0.07), erode the edge with noise (`edge` 0.62, or 1.1 for dust).
- Do not turn a lit puff by more than about 20 degrees: its light turns with it.
- Light the soot only. Lit burning gas goes salmon: the lit part is multiplied by
  `smoothstep(0.45, 0.12, heat)`.
- A looping flame fades in **seconds**. A fade set as a share of an endless life never ends.
- Under 0.3 s or under 80 pixels, a flipbook is wasted: noise in a quad is enough.

## One shape per projectile

A head sprite over a ribbon shows a bright diamond at the joint, because two lights add there.
`comet.js` measures one distance to a tapered capsule along the path, bends it with noise that flows
backward, and turns the distance into heat. The path is a formula, so the tail is the same formula a
few hundredths of a second earlier. It needs no history.

For another look, pass another `ramp(heat)`. For an arrow of light: `radius` 0.05, `tail` 0.08 and a
cool ramp.

## Trails and ribbons

**Blade: two known edges.** Give hilt and tip once per frame. A fast sword turns 30 degrees between
two frames, so the strip goes through a spline with 5 rows between samples. `gate` opens in the
strike window only.

**Ribbon: one known point.** A strip that faces the camera pinches when the path folds, because
`cross(direction, toCamera)` changes sign. `createRibbon` cures it with three rules:

1. Go from the tail to the head. When the new side has a negative dot product with the previous one,
   negate it. The rails cannot swap.
2. Keep the **previous** position when the point has moved by 0.16 m, or turned by 25 degrees. Never
   one point per frame: the ribbon would change with the frame rate.
3. The head is always the live position.

On 50 trails with sharp turns, 121 of 12,613 quads crossed without the first rule, and none with it.

```js
const smokeTrail = createRibbon(scene, { noise, width: 0.16, life: 0.6 });
smokeTrail.push(rocket.position, now); smokeTrail.update(camera, now); // each frame. clear() on a teleport
```

Both are written in JavaScript. Computing the history on the GPU draws only the heads on the
fallback, with no message.

## Half-size smoke and its join

Smoke is expensive because it is multisampled, reads depth and overlaps itself. `createFxPipeline`
draws the sheets in their own scene (`pipe.heavy`), with no multisampling, at half size, against the
depth of the main pass.

- **The join.** A plain upscale leaves a line around every character in front of the smoke. Each
  full pixel takes its 4 small neighbors, weighted by how close their depth is to its own. The
  add-on `depthAwareBlend` reads only the red channel: right for god rays, wrong for colored smoke.
- **There is no depth test in that pass.** A puff behind a wall disappears through `soft()` alone.
  So give it a fade.
- **Clear alpha.** `renderer.setClearColor(x)` sets alpha 1. The small pass then clears to opaque
  and hides the picture: black everywhere without an effect. A color with alpha 0 is not enough
  either: on WebGPU with `alpha: false`, r188 adds it to the whole picture. The pipeline clears its
  small pass, and only that one, with `setClearColor(0, 0)`. Do the same in your own.
- **Order.** `renderOrder` sorts inside one scene. The small pass is drawn over the finished main
  picture, so its smoke covers every spark, trail and bolt, even the nearer ones. `embers: true` in
  the kit moves the sparks into that pass. They are then softer, and never thinner than 2.6 screen
  pixels.
- **Glass, water, mirrors.** They write no depth, so the smoke of the small pass is drawn over a
  window, even one that stands in front of it. A `reflector()` of `scene` shows none of that smoke.
  For such a shot, create the sheets in `scene`, without `depth`, at full price. Give the window a
  `renderOrder` above theirs: a sheet is one mesh, so distance cannot sort its puffs. A mirror bends
  its near plane, which breaks every depth fade: with `fade: 0` the smoke shows in it, with a fade
  it is absent.
- A quarter-size pass is softer than the sheets and saves little more.

## Shockwaves

`shocks.js` handles any number of waves in one pass: add up the offsets, then read the picture once.
A wave is a sphere in the world, so it keeps its place when the camera moves, and what stands in
front of it is not bent.

- Send only the living waves, with their count. A wave that has not started must have no strength.
  If time starts at 0, all waves of the pool play at load.
- `strength` is a share of the height of the screen: 0.012 for a cut, 0.022 for a blast, 0.03 looks
  like a lens. Ten at once: divide by two.
- Sample the pass **before** bloom, and split red and blue by 12% only where a wave passes.

## Marks by surface

| Surface                                | Route                                     | Remember                                                                                                         |
| -------------------------------------- | ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Floor, during play                     | `createGroundMarks`: a thin projected box | 0.3 m thick, or it paints the feet. `renderOrder` cannot protect them: opaque bodies are drawn first in any case |
| Wall, column, crate that does not move | `markWall`: `DecalGeometry`               | Built once on the main thread (milliseconds on a dense mesh). Remove and dispose it at the end                   |
| Character with a skeleton              | `skin.burn(point, radius)`                | Stored on the bind pose, so it follows every pose. `DecalGeometry` stays behind in the air                       |
| Moving solid object                    | `markWall`, then `mesh.attach(mark)`      | The mark is built in world space: attach it before the object moves                                              |

- The normal under a projected mark comes from the nearer neighbor on each axis. `dFdx` and `dFdy`
  leave dotted black pixels at every edge.
- `burn()` returns the distance between the requested point and the skin. Over 0.1 m, the point was
  in the air.
- Hundreds of marks on one character: paint them into a texture through its UV instead.

## Flash and dissolve

- Flash the **rim**: `(1 - dot(normalViewGeometry, view)) ^ 3.6`, with no constant term.
  `normalView` contains the normal map and lights the whole body. A white silhouette is a choice for
  arcade games.
- Dissolve: compare noise plus height with `gone`. Put the test in `maskNode`: the shadow pass reads
  it when `maskShadowNode` is empty. A `Discard()` in `colorNode` or `fragmentNode` leaves the whole
  shadow of a vanished body on the floor.
- `span` is the height of the feet and of the head **in the death pose**. When the body is taller
  than `span`, its head is missing before the dissolve starts. The module clamps it.
- Emit the embers from the burning line as it passes. Embers from the whole body look like rain.

## Lights

- `createFxLights` makes 2 or 3 lamps at load, at intensity 0. Adding a light or toggling `visible`
  compiles every material again. If one casts a shadow, set
  `light.shadow.autoUpdate = light.intensity > 0`: at 0 it still draws its map.
- Ten blasts at once share them: the strongest living ones get the lamps.
- Put the lamp between the effect and the camera side, 0.5 m off the target. On the target it looks
  like a flash photograph.
- `life` is the time of the fall: 17% of the peak is left after a third of it. For a light that
  lasts (portal, beam, healing), give `hold`, the seconds spent at the peak before the fall.
- Peak about `28 * r * r` candela at night, four times more by day, for an effect of radius r.
- A lamp makes the outline harder to see. In the test fight by day, the outline kept at the impact
  was 82% without it, 79% at 112 cd and 69% at 320 cd.

## Lightning

Midpoint displacement in JavaScript: 7 halvings, each moves the middle by 0.16 of what is left.
Seven branches start along the path, with a quarter of the power. The halo is a second strip on the
**smoothed** path: on the jagged one it folds and shows bright triangles.

Each stroke takes a new seed, with a dark gap before it. A tween between two paths looks like a
rope. On water or a wet floor, the light of the bolt matters more than the bolt: feed the returned
value to a cool directional light and to `fxSun`, because no lamp reaches the smoke.

An arc between two objects has its own
`createLightning(scene, { core: 0.014, halo: 0.22, branches: 3 })`. Call
`arc.at(0.07, a, b, Math.floor(now / 0.09))` at each frame. The time stays at the first stroke, so
the path jumps 11 times per second and the brightness does not. Give it no lamp, and do not use the
value it returns.

**Flashes and safety.** The W3C limit is three flashes in any second, unless the flashing area stays
under a quarter of any 10 degrees of view. On a 1024 x 768 screen, 10 degrees are a field of 341 x
256 pixels, so the limit is 21,824 flashing pixels in any such field. A flash is a change of 10% of
full brightness and back. A bolt lights the whole screen and uses all three. So: one bolt per second
for the whole game, or `count` 1. `kit.setFlashes(0.25)` lowers lamps, waves and strokes together.
The kit starts there when the system asks for reduced motion.

## Splash

The crown is a sheet whose rows are moments of launch: the rim leaves first and fastest, the foot
last. Each row follows its own ballistic path. Height is `up * up / 19.6`, so a finger 30% faster is
70% higher: the noise is clamped at 1.3.

- The sheet thins, then tears in holes. It never fades.
- It refracts one copy of the picture, 0.035 of the screen at most. By night it takes its look from
  what stands behind it.
- The water must answer: add `ripples.slope(positionWorld.xz)` to its normal. Without rings the
  crown is pasted on.
- Real water in a glass or a pool that is the subject: hand over to `scenario-threejs-worlds`.

## Pools and time

- One pool per kind of matter, not per emitter. `slots()` packs all attributes in one interleaved
  buffer: WebGPU allows 8 vertex buffers, and separate attributes exceed that quickly. Leave out
  `DynamicDrawUsage`: `WebGPURenderer` then sends the whole buffer at every render.
- `max` counts what is alive **or already scheduled**. When it is too small, the oldest are
  overwritten.
- No layer keeps a state that depends on the previous frame. Position is
  `p0 + v (1 - e^(-kt)) / k - g t t / 2`. Finished waves, rings and lamps stay in a bounded list
  instead of being removed, so an earlier time can be drawn again. `tj.mjs seek` proves it: 0 pixels
  changed on both backends.
- `fxTime`, `fxSun` and `fxSky` are in `renderGroup`: written once per pass instead of once per
  mesh.
- The one exception is a trail: it records. To seek in a film, clear it and push the last 0.2 s
  again.
- In a long session, wrap the game time at a moment with no effect. Low-precision phones show bands
  after a few minutes.
