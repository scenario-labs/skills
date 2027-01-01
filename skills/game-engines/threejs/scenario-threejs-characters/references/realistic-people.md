# Realistic people

For a person who must pass for real: whole body, face, skin, eyes, hair, clothes. `WebGPURenderer`
only, with its WebGL 2 fallback: same face on both. Map `three`, `three/webgpu` and `three/tsl` to
the WebGPU build, or two copies of three.js load.

To film someone who walks, start from the complete page: [realistic-walk](realistic-walk.md).

Contents: [the file](#1-the-file), [set up](#2-set-up),
[judge the face](#3-judge-the-face-beside-a-photo), [light](#4-light-the-scene),
[settings](#settings), [first-take defects](#first-take-defects), [movement](#5-movement),
[what stays weak](#what-stays-weak).

## 1. The file

The renderer cannot save a closed shell. The file needs separate eyeballs with a cornea, lids,
lashes, brows, hair, teeth, and face shapes.

| Route                                                                                        | Good for                                                   | Limits                                                                       |
| -------------------------------------------------------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------- |
| [`mhr_person.mjs`](../scripts/mhr_person.mjs): Human Lab on the MHR body of Meta, Apache 2.0 | A free adult with 51 ARKit shapes, lids, eyes, strand hair | Clothes too smooth, young and generic face                                   |
| Image to 3D, then a rig                                                                      | The best cloth and knit                                    | No eyes, no mouth, no shapes: seen from 3 m and more                         |
| The two together: generated clothes, MHR head                                                | A close-up in a real outfit                                | The longest: [below](#clothes-from-a-generator-head-from-mhr)                |
| MetaHuman                                                                                    | Reference quality                                          | Needs an Epic account. Read the license before visitors can download the GLB |

_Gate: `dress()` returns `missing: []`. With the eyes turned 20 degrees to the side and a blink at
1, both lids stay in front of the eyeball._

`mhr_person.mjs` draws its pictures with three 0.187.0, and only with it: in 0.188 the relief of the
clothes came out black without a message, and a pale sweater looked nearly black in the sun. Clothes
darker than their color picture, on one person only? Look at the normal map first.

### Clothes from a generator, head from MHR

1. One picture of the whole person, face visible, neck covered by a collar or a scarf. Show it
   before you build on it.
2. Mesh and rig of that picture: [generated](generated.md). _Gate: `rigcheck` without an error._
3. An MHR person of the same age and build, fitted to the face: same distance between the irises,
   then brow, nose, mouth, jaw. _Gate: front and three-quarters beside the picture. Under 4% of the
   distance between the irises is the target. Here 12 landmarks of 16 reached it on the bare head, 9
   with hat and scarf: it is a target, and a stranger must still see one person in both pictures._
4. Paint the color of the picture on that head, without its light:
   [paint-skin-panorama](../../scenario-threejs-look/references/paint-skin-panorama.md).
5. Cut the generated head under the collar, hang the new one on the head bone, hide the hair that a
   hat covers. _Gate: head turned 60 degrees and bent, no gap at the collar._

## 2. Set up

```js
import { PeopleStage, studio, CASTING } from './scripts/people_stage.js';
import { dress } from './scripts/dress.js';

const stage = await new PeopleStage({ webgl: false, exposure: 0.5, lens: false }).init();
stage.scene.environment = studio(stage.renderer, CASTING, 0.42);
const key = new THREE.SpotLight(0xfff0df, 5, 0, 0.3, 0.9, 2); // casts a shadow, high and to the side
const person = dress(gltf.scene, [key], { eyes: { color: 0x46290f, inner: 0x8a5a2b } });
console.log(person.found, person.missing); // names differ from file to file: correct them through { names }
stage.scene.add(gltf.scene, key, key.target);
stage.build(); // once the scene is full
stage.resize(innerWidth, innerHeight);
// each frame: pose, then
stage.look = eyePosition; // the face stays sharp
person.face({ browInnerUp: 0.05, mouthSmileLeft: 0.04, mouthSmileRight: 0.04 });
person.update(stage.camera); // after the pose, before the render
stage.render();
```

`PeopleStage` owns tone mapping and output. Transparent materials of your own (glass, smoke, a leaf)
go through `veil()` of `skin.js`, or skin glows through them.

## 3. Judge the face beside a photo

A wrong face looks right when it is alone, in a flattering light. So compare.

1. Take the picture that the person was made from, or a portrait of an invented adult in the same
   light.
2. Same size of head, long lens (7 degrees at 2.2 m), eyes at the same height, `CASTING` light, gray
   wall.
3. **Exposure first.** Bring the forehead to the same gray as the photo. An overexposed face loses
   its lines and freckles and turns to wax: most "bad skin" is this.
4. Then shape: eye opening, brow height, nose width, mouth width, jaw, each against the distance
   between the irises. Past 5%, correct the mesh and not the light.
5. Then front, three-quarters, profile, a blink, the jaw open.

_Gate: photo and render side by side on one sheet, and a person who did not build it says what
differs. Only then does the scene get its own light._

## 4. Light the scene

- One sun or key with a shadow map tight on the person: a box of 1.2 m for a close-up, 5 m for the
  body. One wide box for both gives steps on the cheek. When the person moves,
  `followSun(sun, toSun, hips, half)` at each frame: it moves by whole texels, so the edges do not
  crawl.
- Camera 55 to 65 degrees from the sun, on the lit side.
- In a low sun, look for what stands between the sun and the face. The shadow of a signpost over the
  eyes looked like a fault of the skin.
- The environment is the picture of the place: it fills the shadows, and the eyes reflect it.
- In a low orange sun, lower the exposure and raise `contrast` a little (1.06) before you touch the
  skin. Camera under the chin and grazing light are the last tests.
- `contact.reach`: 0.016 for a face, 0.02 for a bust, 0.04 for the body.
- `lens`: `keep` 0.45 m, or the far cheek goes soft. Use this one and not `DepthOfFieldNode` (r188):
  that one blurs from zero distance and leaves a halo in the color of the coat.

## Settings

Seen on one face, in soft light, in hard light and from behind. Start with the first two: they
decide.

| Setting                      | Start                                    | What it does                                                                                                            |
| ---------------------------- | ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `spread`                     | 1, the real distance                     | The strongest of all. 0: dry leather, every line cut out, worst in hard light. 2: smooth, younger, softer. Never ship 0 |
| `exposure`                   | Forehead as gray as in the photo         | 0.9 instead of 0.52 already bleaches the spots and lines                                                                |
| `glow`                       | 0.5                                      | Light from behind. 2: red nose                                                                                          |
| Iris, share of the eyeball   | 0.41                                     | 0.52: doll                                                                                                              |
| `white` of the eye           | 0.78                                     | 1.1: stares in a close-up. Never pure white                                                                             |
| Pupil                        | 0.27 by day                              | Larger in the dark                                                                                                      |
| `sheen` of cloth             | 0.3. Wool in front of a soft light: 0.05 | 1: velvet                                                                                                               |
| `floor` of roughness, `pore` | 0.42, 0.16                               | Little: 0.3 to 0.65 and 0.6 hardly show past 50 cm. Do not spend time there                                             |

## First-take defects

| Seen                                                | Cause                                                                         | Fix                                                                                          |
| --------------------------------------------------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Wax, no lines                                       | Overexposed                                                                   | Exposure, beside the photo                                                                   |
| Mannequin                                           | One closed shell                                                              | Another file, or stay at 3 m                                                                 |
| Dead eyes                                           | No reflection, or the iris painted on the surface                             | A panel or a sky in front of the person; a mesh with a cornea (`eyeFrame().bulge` over 0.02) |
| Surprised look                                      | White above the iris, brows too high                                          | Lid and brow against the photo                                                               |
| Ears and nose glow through a hat                    | `glow` ignores shadows on purpose                                             | Lower it, or leave that light out of the list                                                |
| Skin visible through lashes                         | Transparent layer without `veil()`                                            | `veil(material)`                                                                             |
| Brows or lashes in shards when a shape moves        | Morph targets packed as shorts share one cache entry (r188, `WebGPURenderer`) | Keep morph targets as plain floats when you compress                                         |
| Head longer than the neck allows, sloping shoulders | Collar bones lowered twice                                                    | `shoulderReport()`: [arrival-retarget](arrival-retarget.md)                                  |
| Jagged outline in a film                            | One sample less than the eye wants                                            | Ratio 2, scaled down                                                                         |
| A mirrored sign in the background                   | A back face shows its text reversed                                           | Turn its u                                                                                   |

## 5. Movement

Three.js plays a movement, it does not invent one. A recording of a real person gives upright trunk,
loose elbows and weight on one hip at once; no layer added on top of a stiff clip did. Compare your
numbers with the recording, never with an impression from two frames a second. Choice of the take:
[acting](acting.md).

On top of it, by code: breath, gaze, a blink every 2 to 5 s, relaxed fingers, soft cloth. `Face`
keeps the eyeball behind the lid while it shuts. If you turn the eyes yourself, do the same: halfway
back to the front, 1 mm deeper, and `eyeLookUp` at 0, or the iris comes 2 to 4 mm through the lid.
_Gate: the first frame of a film is not a blink, and one blink seen frame by frame._

## What stays weak

Say it when you hand over: shut lids seen very close, gloves and hands from a generator, clothes
that do not fold at the elbow, a face that talks without a tongue shape. Frame around them.
