# Intake and retargeting

A rig is proven sound on the raw file, then a clip is moved onto it, then the result is measured. In
that order: a bad rig makes every later number wrong.

## Check the file, not the loaded scene

```bash
node scripts/rigcheck.mjs hero.glb            # exit code 1 when an error is found
node scripts/rigcheck.mjs --selftest hero.glb # plants 9 faults in memory and lists the ones it finds
```

`GLTFLoader` repairs weights without a message. A vertex at 60% of its weight is rescaled, a vertex
with none goes entirely to the first joint listed. The page looks right in rest and tears in motion.
`rigcheck` reads the accessors before that.

| It reports                                       | Why it matters                                                                                                                                                                                       |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Weights that do not add up to 1, empty, negative | Repaired in silence, so the artist never hears about it                                                                                                                                              |
| Weights on a joint that does not exist           | The vertex flies to the origin or follows a random bone                                                                                                                                              |
| Skin far from its bone                           | A hand painted on a foot: invisible in rest, a spike in the first stride                                                                                                                             |
| Bind matrix turned or mirrored                   | The limb twists 180 degrees at the first frame                                                                                                                                                       |
| Left and right exchanged                         | Every retarget crosses the arms                                                                                                                                                                      |
| Constant tracks                                  | Two supplied walk and run clips had 104 of 156 tracks that never move: `slim()` keeps one key of each. If they are removed, a bone gets less than full weight in a blend and drifts to the rest pose |
| File size, texture sizes                         | A 39 MB character is a download problem before it is an animation problem                                                                                                                            |

It found 9 of 9 planted faults on three different characters, with no error on the untouched files.
One official example robot fails: 174 of 256 hand vertices have weights that miss 1 by up to 0.755.
It has always been drawn slightly wrong. Compressed files must be decompressed first
(`npx @gltf-transform/cli copy in.glb out.glb`).

Then pose it on the page, by turning the bones of a `Rig`: arms up, deep squat, twist of 60 degrees.
An edge that grows by more than 10 cm is a weight fault. No script does this one.

## One name for each bone

```js
import { Rig } from './scripts/rig.js';
const hero = new Rig(heroGltf.scene);       // before any clip has played
const actor = new Rig(actorGltf.scene);     // the skeleton that carries the clip
if (hero.missing.length) console.warn('not found', hero.missing); // new Rig(root, { bones: { lHand: 'hand_L_01' } })
```

`Rig` maps the usual naming conventions to `hips`, `spine0..2`, `lThigh`, `rHand`, `lIndex1`. It
turns the model to face +Z and keeps the rest pose. Never call `skeleton.pose()` on a rig whose
armature is scaled by 0.01: it writes world matrices into scaled parents and the character collapses
to a point. Use `hero.toBind()`.

## A take in BVH or FBX

`BVHLoader` returns `{ skeleton, clip }`: loose bones, no root, no unit, and hips at height 0 in the
rest pose. A retarget divides by that height. `bvhActor()` stands the skeleton on the ground, in
meters. Some files hold the height of the hips twice, in the offset of the root and in its channel,
and `BVHLoader` adds both: a person who walks one meter in the air. `bvhActor()` removes one, and
returns `twice: true` when it did. It is a guess from the heights: for a take on a platform, where
nobody floats, pass `{ twice: false }`.

```js
import { BVHLoader } from 'three/addons/loaders/BVHLoader.js';
import { bvhActor } from './scripts/retarget.js';
const take = bvhActor(await new BVHLoader().loadAsync('take.bvh')); // { root, clip, unit, twice }. { pose: 'first' } when the rest pose is not one a body can take
const dancer = new Rig(take.root);                                  // then retarget(dancer, hero, take.clip)
```

`FBXLoader` writes the unit of the file in `userData` and applies nothing: a person is 170 units
high.

```js
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
const fbx = await new FBXLoader().loadAsync('walk.fbx');
fbx.scale.multiplyScalar(0.01 * (fbx.userData.unitScaleFactor ?? 1)); // centimeters to meters
const walker = new Rig(fbx);                                          // then retarget(walker, hero, fbx.animations[0])
```

Check `walker.height()` and `walker.missing` first. A pirouette in BVH without fingers came out at
0.5 degrees of mean error, palms at 2.2. A walk in FBX: 0.3 and 0.2.

## Retarget

```js
import { retarget, retargetError } from './scripts/retarget.js';
const clip = actorGltf.animations[0];
const moved = retarget(actor, hero, clip, { fps: 60 }).clip;
console.log(retargetError(actor, hero, clip, moved)); // { meanDeg, maxDeg, palmMeanDeg, palmMaxDeg, perLimb }
```

The order inside is the whole trick: both rigs take the same stance, limb by limb; the palms are
turned to match, half of it in the forearm; then the offsets are computed; the hip travel is scaled
by the ratio of hip heights.

| T-pose take on an A-pose hero | Mean error, limbs | Palms, mean and worst |
| ----------------------------- | ----------------- | --------------------- |
| No stance                     | 25.9 degrees      | 22.7, 79.6            |
| Limbs aligned                 | 1.4               | 14.5, 29.2            |
| Limbs and palms               | 1.4               | 2.1, 3.1              |

The limb number looks finished on the second row. The hands are still 14 degrees off, and that is
what the eye reads on anything held.

### Shoulders

Limb angles say nothing about the collar bones. A capture starts from a T-pose and lowers them about
30 degrees when the arms come down. On a body that rests with its arms half down, that drop is
already in the model, and it is applied a second time: shoulder joints 21 cm apart instead of 29, 5
cm too low, a long neck. `retargetError` reads 1.6 degrees on that clip.

`retarget()` puts the usual place of the collar bones back near the rest pose, keeps their movement
around it, and leaves the arms where they point. For a clip that comes from somewhere else:

```js
import { shoulderReport, settleShoulders } from './scripts/retarget.js';
console.log(shoulderReport(hero, clip)); // { frames, apart, lower, ok }: 1 and 0 are the rest pose. ok: false under 0.93 or a tenth of the shoulder width too low
const { clip: settled } = settleShoulders(hero, clip); // before openArms(), which would open the arms around the collapsed shoulders
```

| Six captures on five bodies      | Shoulders apart, rest is 1                                    | Too low   |
| -------------------------------- | ------------------------------------------------------------- | --------- |
| Captures, as they are            | 0.75 to 0.93 on a walk, a stop, a lift, a box carried, a skip | 3 to 7 cm |
| Same, settled                    | 0.94 to 0.99                                                  | 1 to 3 cm |
| Crawl, arms never along the body | not read, left as it is                                       |           |

`ok: null` means that the arms never hang: look at it. A scarf or a collar hides this fault, so look
at each new clip from the front, next to the rest pose.

- `SkeletonUtils.retargetClip` with a map only: 110 degrees of mean error on one official pair,
  upside down. With computed offsets: 2.6 to 3.0. Code that already uses it takes
  `localOffsets: offsetsFor(source, target)`.
- _Gate: mean under 4 degrees, palms under 5, and a strip of source and target side by side._
- The feet are not preserved by a retarget. Limb angles are right and the soles slide 1.5 to 7 cm:
  go to [feet-ground.md](feet-ground.md).
- Fingers rarely survive. A BVH often has none, and `palmMeanDeg` is then null: judge the hands by
  eye. At each frame, after the mixer: `hands.curl('l', RELAXED)`, both from `hands.js`. Flat hands
  look like a shop dummy.
- A file can carry its own map of bones in `root.userData.bones`: `Rig` reads it. The people of
  `mhr_person.mjs` do.

## Clips ready for the web

```js
import { slim, gait, rootMotion } from './scripts/layers.js';
import { plantLoop } from './scripts/feet.js';
const walk = slim(hero, moved, { inPlace: 'loop' }); // one key for still tracks; drops scales, positions other than the hips, and the straight line of travel
const lost = walk.tracks.filter((t) => !THREE.PropertyBinding.findNode(hero.root, THREE.PropertyBinding.parseTrackName(t.name).nodeName)); // must be empty: a track without its bone is one warning in the console, no error, and an arm left in T-pose
const planted = plantLoop(hero, walk, { stride: gait(hero, walk).stride }).clip; // walk and run loops of a game too: a retarget always slides
const rm = rootMotion(hero, moved);                  // rm.clip stays in place, rm.delta(t0, t1) is the travel, loops included
```

`inPlace: 'loop'` keeps the sway of the hips: 6 cm from side to side and 5.5 along the path on a
walk. `true` pins them over their rest position: only for a dash, a dodge or a vault, where the
capsule receives all of that movement.

Retarget offline and ship clips on the final skeleton. Working out one loop of travel by hand is
where root motion breaks: `delta()` returned the exact original hips over 3.45 m, and the step over
the loop was as long as the one before it (3.39 against 3.46 cm).

**Save the result once, read it in the game.** The bare skeleton and its clips in one GLB: three
clips weigh 150 KB (88 with gzip), against 501 KB (179) as JSON from `clip.toJSON()`. Read back, no
joint moved by 0.001 mm.

```js
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { cloneCharacter } from './scripts/crowd.js';
const bare = cloneCharacter(hero.root), skins = [];
bare.traverse((o) => o.isMesh && skins.push(o));
for (const o of skins) o.removeFromParent(); // names and bones only, the game already has the skin
const clipsGlb = await new GLTFExporter().parseAsync(bare, { binary: true, animations: [planted] }); // ArrayBuffer to write to disk
// in the game: new Layers(hero, { walk: (await loader.loadAsync('clips.glb')).animations[0], ... })
```

Motion models often return NPZ arrays. `node scripts/npz_to_glb.mjs take.npz take.glb` writes a
skeleton, a clip, and the contact flags of the model in `asset.extras`.
