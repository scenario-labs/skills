---
name: scenario-threejs-characters
description: Use when a person, animal or creature must move in three.js. Covers Mixamo, BVH or motion capture clips, retargeting, AnimationMixer, SkinnedMesh, crossfades, walk and run blending, an attack while running, root motion, IK, feet on slopes and stairs, look-at, a weapon or a letter held in one or two hands, scarves, capes, hair and tails that swing, lip sync and blinking with morph targets, wings, quadrupeds, insects, hundreds of skinned characters, and acting in a short scene. Also for a realistic human in close-up, with real skin, eyes and hair. Symptoms include wax skin, dead eyes, feet that slide or sink, a flash of T-pose, arms twisted after a retarget, a mesh that explodes, shrinks or vanishes, hands through the clothes, a sword on the back of the hand, a head or hips that drift away, stiff stops, floaty landings, robotic motion, low fps with many avatars, or a generated character that arrives broken.
license: MIT
---

# Three.js Characters

An expert character is three things kept apart: a rig proven sound on the raw file, a pose that
comes from a clip and is corrected by small layers in a fixed order, and a contact with the ground
measured in centimeters. Most bad characters fail on the first or the third, and one still picture
hides both. This skill brings the checks, the layers as code, and what to look for in the strip that
shows the motion.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## Decide first

| Question                      | Default                                                                                                                                                                                                                                                |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Film, or game?                | In both cases: feet planted once in each clip. Film: arms and hands baked too. Game: `Feet`, `Hands` and `LookAt` live on top                                                                                                                          |
| Where do the clips come from? | Walk, run, idle: a library or motion capture. An acted scene: one continuous take made for it. Never takes glued inside a shot, never a gesture slowed to mean something else                                                                          |
| Which skeleton leads?         | The hero's. Retarget offline, ship clips on the final rig                                                                                                                                                                                              |
| Who moves the capsule?        | The controller (`scenario-threejs-games`). The clip only for a climb, a vault, a finisher                                                                                                                                                              |
| Must the person look real?    | `WebGPURenderer`, a file with separate eyes, lids and face shapes, and [realistic-people](references/realistic-people.md) first. A closed shell stays at 3 m and more. To start from a page that works: [realistic-walk](references/realistic-walk.md) |
| Does the face speak?          | The ARKit shapes, or the 15 visemes for speech alone                                                                                                                                                                                                   |
| How many at once?             | Up to about 10 that act. For more, or past 15 m, baked bones                                                                                                                                                                                           |

## Scripts

Browser modules, for `WebGLRenderer` and `WebGPURenderer` alike, except where noted. Copy the folder
into the project.

| File                                                                                     | Gives                                                                                                                                               |
| ---------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`rigcheck.mjs`](scripts/rigcheck.mjs), [`npz_to_glb.mjs`](scripts/npz_to_glb.mjs)       | Node. Faults in a rigged GLB; motion model arrays to GLB                                                                                            |
| [`rig.js`](scripts/rig.js), [`retarget.js`](scripts/retarget.js)                         | One name for each bone; a BVH as a character; stance, palms, offsets, error in degrees                                                              |
| [`feet.js`](scripts/feet.js)                                                             | Contacts, slide report, planted clips, live feet that step, feet on a raft or an elevator                                                           |
| [`layers.js`](scripts/layers.js)                                                         | States, masks, events, hit pause, root motion, lean, landing                                                                                        |
| [`hands.js`](scripts/hands.js), [`clash.js`](scripts/clash.js)                           | Look-at, reach, grip, pinch, attach, relaxed fingers; what goes through what, arms opened                                                           |
| [`spring.js`](scripts/spring.js), [`face.js`](scripts/face.js)                           | Scarf, tail, hair with capsules; visemes, blink, gaze                                                                                               |
| [`creature.js`](scripts/creature.js), [`crowd.js`](scripts/crowd.js)                     | Any number of legs, wings; clones, shared poses, baked bones (`BoneCrowd` needs `WebGPURenderer`)                                                   |
| [`people_stage.js`](scripts/people_stage.js), [`dress.js`](scripts/dress.js)             | Realistic person: light under the skin, contact shade, lens, film curve, a sun that follows; the right material on each part. `WebGPURenderer` only |
| [`skin.js`](scripts/skin.js), [`eyes.js`](scripts/eyes.js), [`hair.js`](scripts/hair.js) | Skin with pores and glowing ears, eyes with depth, hair cards                                                                                       |
| [`mhr_person.mjs`](scripts/mhr_person.mjs)                                               | Node. A free adult with eyes, lids, hair and 51 face shapes                                                                                         |
| [`strip.js`](scripts/strip.js)                                                           | Contact sheet from a camera that follows                                                                                                            |

## Workflow

Do not pass a step while its gate fails. A later layer never repairs an earlier one.

1. **Check the raw file.** `node scripts/rigcheck.mjs hero.glb`. `GLTFLoader` rescales bad weights
   silently, so the loaded scene cannot tell you. _Gate: no error, and no edge that grows by 10 cm
   with arms up and in a deep squat._
2. **Retarget.** `retarget()` aligns limbs, then palms, then computes offsets. _Gate:
   `retargetError` under 4 degrees on average, palms under 5, `shoulderReport().ok` true, and the
   clip seen from the front beside the rest pose. `ok: null` means that the arms never hang (a
   crawl): then the eye alone decides._
   [references/arrival-retarget.md](references/arrival-retarget.md)
3. **Ground.** A correct retarget still slides. Loops: `plantLoop()`, in games too, then `Feet`
   live. Takes: `plantFeet()`, and build steps, wall and bench around the footfalls it returns.
   _Gate: `footReport` slide under 1 cm on average, sink under 0.5._
   [references/feet-ground.md](references/feet-ground.md)
4. **Clothes.** `clashReport()` on every frame, `openArms()` once. _Gate: nothing deeper than 0.5
   cm; every listed frame looked at._
5. **States.** `Layers`: fades start from the weight on screen, walk and run share a phase driven by
   distance, an attack keeps the legs running. _Gate: spam the inputs for 30 seconds. No pop, no
   T-pose._ [references/states-layers.md](references/states-layers.md)
6. **Eyes and hands.** Look, then reach, then the second hand on the object that the first one
   moved. _Gate: 0.0 cm on contact frames, wrist twist under 60 degrees, hands seen at full size
   from two sides._ [references/hands-props.md](references/hands-props.md)
7. **Springs and face.** _Gate: cloth in the body on fewer than 2% of frames; mute the sound and
   still see the P and the B._ [references/springs.md](references/springs.md),
   [references/faces.md](references/faces.md)
8. **Look of a real person.** Photo and render side by side, same light, exposure first. _Gate:
   someone who did not build it compares the two._
   [references/realistic-people.md](references/realistic-people.md), complete page in
   [references/realistic-walk.md](references/realistic-walk.md)
9. **Acting.** A strip of 8 to 12 frames for each action, side and front. Name the defects with
   their time, correct once or twice. _Gate: contacts, balance, chain, arcs, hands, end._
   [references/acting.md](references/acting.md)
10. **Creatures and crowds.** Creatures: [references/creatures.md](references/creatures.md). Crowds:
    [references/crowds.md](references/crowds.md). _Gate: skeleton updates per frame: one for each
    clone, one for each pose of a `Pool`, none for a `BoneCrowd`._

## One frame, in order

```js
function frame(dt) {
  for (const e of layers.update(dt, speed)) onEvent(e); // clips only: undoes last frame's corrections first
  weight.update(dt, velocity);                          // lean, landing
  feet.update(dt, { contacts: layers.contacts, standing: speed < 0.7 });
  look.update(dt, target);                              // turns the chest a little, so it comes before hands
  hands.reach('l', railPoint, railRotation, { weight: grab });
  hero.root.updateWorldMatrix(true, true);
  springs.update(dt);                                   // last: cloth follows everything above
}
```

After a cut, a teleport or a respawn: `feet.reset()` and `springs.reset()`. With a bare mixer, write
`hero.undo(); mixer.update(dt); hero.keep();`. The mixer writes a bone only when its value changed,
so on a held clip any correction accumulates: a landing sent the hips 3.8 m under the floor.

## Numbers

| Value                                                                                         | Relative to                                                                                   |
| --------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Retarget with a map only: 26 degrees of error. Limbs aligned: 1.4. Palms still 14.5, then 2.1 | T-pose take on an A-pose hero                                                                 |
| Stop from a walk: 82 cm of slide with a fade, 68 with an ankle lock, 6 with `Feet`            | Both feet, mean of 8 phases                                                                   |
| Turn of 180 degrees in place: 224, 223, 3 cm                                                  | Same order. Beyond 120 degrees legs cross: use a turn clip                                    |
| Steps of 15 by 32 cm: soles 28.5 cm in the stone without IK, 0.0 with                         | Walk at 80% of its speed                                                                      |
| Edge of a step 34 to 41 cm before the ball of the foot that lands on it                       | Adult walk, steps built around the take                                                       |
| Landing: hips drop 8, 16, 23 cm                                                               | Fall speed of 2, 4, 7 m/s. Lowest at 0.12 s, up in about 0.9                                  |
| Strike: hips at 0.52 s, chest 0.53, tip 0.57, contact 0.65                                    | The order matters more than the values. At 35 m/s, test the hit in 8 steps between two frames |
| Handle askew in the fist by 18 degrees, 2.8 cm out of the palm                                | Hand frame                                                                                    |
| Head: 90% of a turn in 0.5 s, up to 128 degrees per second                                    | 70 degrees from the chest at most                                                             |
| Mouth 50 ms before the sound                                                                  | 4-second line                                                                                 |
| Wingbeat: 5.2 / span^0.75 per second, 56% of it down                                          | Span in meters                                                                                |
| 300 characters: 12 to 17 ms of script as clones, 2 to 3 as 8 shared poses, 0.1 as baked bones | Laptop, shared machine, 4,800 triangles each                                                  |

## What goes wrong

| Symptom                                                | Cause                                                                                 | Fix                                                                                                                 |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Fine at rest, tears in motion                          | Weights repaired by the loader                                                        | `rigcheck` on the raw file                                                                                          |
| Character collapses to a point                         | `skeleton.pose()` on a rig with a scaled armature                                     | `hero.toBind()`                                                                                                     |
| Bottle shape: sloping shoulders, long neck             | Collar bones lowered twice: a T-pose take on a body whose arms rest half down         | `retarget()` with `shoulders: true`, its default; `settleShoulders()` on a clip made elsewhere, before `openArms()` |
| Limbs correct, palms wrong                             | Stance aligned without the roll of the hands                                          | `retarget()` with `palms: true`, its default                                                                        |
| Fingers bend backward, sword behind the hand           | Sign of the palm normal                                                               | The tip of the thumb must lie on the palm side: `rig.palm()`                                                        |
| Hips or head drift on a pause                          | A correction added to a bone the mixer no longer writes                               | `undo()`, `keep()`                                                                                                  |
| Hand jumps when a fade is interrupted                  | `fadeIn` and `fadeOut` restart from fixed weights                                     | `Layers.play()`: 4.6 cm instead of 19.5                                                                             |
| Flash toward the T-pose                                | Weights on a bone add up to less than 1                                               | One owner of all weights                                                                                            |
| Hand jumps when the same attack is triggered twice     | One action holds one time and one weight                                              | `Layers.play()` gives the second one its own action: 6.5 cm at most in a frame instead of 22                        |
| Knee snaps sideways when the leg turns                 | Pole taken from the body                                                              | Lock the toe bone, not the ankle. Keep the knee axis in the space of the thigh: `kneeAxis()`, `twoBone()`           |
| Character jumps to its starting position for a frame   | Something that samples or restores the rig was called during play                     | Do it at load: [hands-props](references/hands-props.md)                                                             |
| Attack misses while running                            | The hips under the chest changed                                                      | Torso clip with the chest put back in the character's space                                                         |
| Prop is microscopic or huge                            | The bone carries a scale of 0.01                                                      | `attach()`                                                                                                          |
| Second hand floats off the object                      | Both hands solved separately                                                          | Second hand last, on a point of the object                                                                          |
| Soles or skin measured in the wrong place after a move | `updateWorldMatrix()` does not refresh `bindMatrixInverse`                            | `updateMatrixWorld(true)` before `getVertexPosition()`                                                              |
| Mesh vanishes at the edge of the view                  | Bounding sphere of the rest pose                                                      | Compute it on the clip, or `frustumCulled = false` on the hero                                                      |
| Every thumbnail shows the same pose                    | `WebGPURenderer` updates skeletons once per tick of its own loop                      | `strip()`, or `renderer.updateFrame()` before each render                                                           |
| Stall when a wave of enemies appears                   | New clones skin every vertex in JavaScript                                            | `prepare()` and `cloneCharacter()`                                                                                  |
| Right numbers, clumsy walk                             | Hips that bounce, knees that snap, flat hands, fixed eyes, a flat walk sent up stairs | [realistic-walk](references/realistic-walk.md)                                                                      |
| Iris through the shut lid                              | Eyes turned during a blink                                                            | `Face` of this version; by hand: [realistic-people](references/realistic-people.md#5-movement)                      |
| Skin like wax, dead eyes                               | Overexposed; eyes painted on a closed shell                                           | [realistic-people](references/realistic-people.md)                                                                  |
| The motion is right and nobody cares                   | No intention, one speed, no hold                                                      | One sentence, beats, holds: [acting](references/acting.md)                                                          |

## Generated characters

Body, clothes and hands are generated: code draws them badly. Scarf, bag and anything that swings
stay separate, so springs can move them. Load `scenario-3d` for mesh, rig and motion,
`scenario-image` for the picture it starts from.

For each step: `recommend` with quality priority plus a search of the newest models,
`model_schema_get`, `dry_run`, `model_run`, then `jobs_wait` until nothing is pending. On
`no_match`, stop and say so. When nobody can approve a paid run, build on a free rig, keep the code
independent of the character, and list it as missing.

Ask for one picture in A-pose with fingers apart, a mesh, a rig with finger bones, then the whole
scene as one take. Expect repairs. On one adult in a winter jacket: 38 MB to 4.1, motion in a format
no loader reads, palms 80 degrees off at worst, feet sinking 3.4 cm, arms in the jacket on 364 of
615 frames, fingers that never move, and a face in one closed shell. The body weights were clean.
The list with each fix: [references/generated.md](references/generated.md).

## Hand over

- Capsule, input, camera, hit tests, enemies that think: `scenario-threejs-games`.
- Compression, loading, textures: `scenario-threejs-assets`. Run `rigcheck` before compression.
- Shots, cuts and export of a film: `scenario-threejs-film`. Light on skin and cloth:
  `scenario-threejs-look`.
- Draw calls, shadows, phones and the hidden cost of clones: `scenario-threejs-performance`.
- Trails, dust and large cloth: `scenario-threejs-vfx`. The place itself: `scenario-threejs-worlds`.

Sources: [references/sources.md](references/sources.md).
