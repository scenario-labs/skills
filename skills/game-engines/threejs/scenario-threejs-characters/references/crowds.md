# Crowds

Two costs hide in the obvious code. Both are counted, not timed, and identical on WebGPU and
WebGL 2.

| 12 copies                                                      | Skeletons updated each frame | Vertices skinned in JavaScript at first sight |
| -------------------------------------------------------------- | ---------------------------- | --------------------------------------------- |
| Ten-mesh character, `SkeletonUtils.clone()`                    | 120                          | 115,152                                       |
| Same, `prepare()` then `cloneCharacter()`                      | 12                           | 0                                             |
| One-mesh character of 38,000 vertices, `SkeletonUtils.clone()` | 12                           | 459,012                                       |
| Same, `prepare()` then `cloneCharacter()`                      | 12                           | 0                                             |

`SkeletonUtils.clone()` makes one skeleton for each mesh. A clone also has no bounding sphere, so
three skins every vertex on the processor the first time it is seen: a stall when a wave of enemies
turns a corner.

```js
import { prepare, cloneCharacter, Pool, bakeBones, BoneCrowd } from './scripts/crowd.js';
prepare(source);                                       // once, after loading
const enemy = cloneCharacter(source);                  // own state, own mixer
const pool = new Pool(source, walk, matrices, { poses: 8 }); // matrices: one Matrix4 each. pool.update(dt)
const crowd = new BoneCrowd(TSL, THREE, bakeBones(source, walk), people); // WebGPURenderer. people: [{ x, y, z, yaw, scale, phase, rate }]
```

| Solution                              | Script per frame, 300 characters of 4,800 triangles with shadows | Each one can                             |
| ------------------------------------- | ---------------------------------------------------------------- | ---------------------------------------- |
| `cloneCharacter`, one mixer each      | 12 to 17 ms                                                      | Do anything: attack, look, hold          |
| `Pool`, 8 live poses                  | 2 to 3 ms                                                        | Share a clip, one of 8 phases            |
| `BoneCrowd`, bones baked in a texture | 0.1 ms                                                           | Have its own phase, speed, size and tint |

The texture of one clip weighs 0.08 MB: 52 bones, 31 frames. A vertex texture of another character
weighed 33.5 MB where its bones took 0.43: keep it for what has no skeleton, cloth or fluids.

## Mix them by distance

1. Up to about 10 characters that act: `cloneCharacter`, with feet and look-at.
2. Beyond that, or past 15 m: `BoneCrowd`, or `Pool` with `WebGLRenderer`, on a mesh of 3,000 to
   5,000 triangles.
3. Promote one when it comes near: a clone takes its place at the same phase.

- Vary phase, speed by 10%, size by 10 to 15% and tint. Two neighbors in step is what the eye finds
  first.
- Feet must match the ground speed for each rate and size: `rate = speed / (gait.speed * scale)`.
- Update far mixers every second or third frame, spread over the crowd, and interpolate the bones in
  between. Without it, one skipped frame shows on a near character.
- Stop everything out of view, but keep its clock running.

**When you render by hand** (thumbnail, test, export), `WebGPURenderer` updates skeletons once for
each tick of its frame counter, and only its own loop ticks it. In a plain loop of `render()` the
bones freeze and the timing reads half. Call `renderer.updateFrame()` before each render, or set
`renderer.frameAutoUpdate = false` and call it once per frame of your own loop.

Draw calls, shadows and phones: `scenario-threejs-performance`, which holds the full table of hidden
costs.
