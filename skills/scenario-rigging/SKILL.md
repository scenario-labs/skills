---
name: scenario-rigging
description: "Use when a 3D character or object must be rigged, skinned, animated, or retargeted through the Scenario MCP: auto-rig a humanoid, quadruped, creature, or mechanical object, engine skeleton or finger bones, custom skeleton, stock clips, text to motion, video to motion, in-place or looping clips, export for Unreal, Unity, Blender, Maya, or Roblox, or choosing between a rigging member and a 3D builder. Keywords: rig, skeleton, skin weights, mocap, retarget, 3d23d."
license: MIT
---

# Scenario Rigging and Character Motion

## Overview

Rigging is a separate step on a finished mesh. Four kinds of member do it, across providers:

- **Rigging members** take a 3D file and return a skeleton with skin weights, sometimes with a stock
  clip.
- **Motion members** write a clip from text or capture one from a video, and most also rig an
  uploaded character in the same run.
- **Image-to-3D members with a rig option** return a rigged mesh from one image.
- **3D builder members** take a 3D file plus a written instruction and add a rig, controls, and
  keyframed clips. Two of them are dedicated object riggers.

Hunyuan 3D members do not rig; they supply rig-ready meshes (`scenario-hunyuan-3d`).

Discover members with `recommend` (`capability` `3d23d` to rig a mesh, `txt23d` for text to motion,
`video23d` for video to motion, `img23d` for a rigged mesh from an image) and the user's own words.
Run `model_schema_get` on the pick and `dry_run` the exact payload. Unattended, bill only inside the
task's budget or count.

Connection and the core loop: see the `scenario` skill in this repo. If a sibling skill named here
is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap.

Family contracts: `scenario-3d-builder`, `scenario-tripo`, `scenario-meshy`, `scenario-rodin`,
`scenario-cartwheel`, `scenario-uthana`, `scenario-viggle-3d`, `scenario-sperid`,
`scenario-video-to-motion`. A video of a character moving, with no skeleton: `scenario-video`.

## Quick reference: job to member

Names and caps are from live schemas at authoring time. Re-read them.

| Job                                | Members                                    | Field that decides                                  |
| ---------------------------------- | ------------------------------------------ | --------------------------------------------------- |
| Humanoid rig on an engine skeleton | Meshy Rigging, Meshy Animation             | `skeletonTemplate`: 9 values, Mixamo to Unity       |
| Finger bones                       | Meshy (biped only)                         | `includeFingers`                                    |
| Humanoid rig, no options           | Tripo 1.0, Uthana, Cartwheel Rigging       | the mesh, no skeleton choice                        |
| Quadruped                          | Meshy, Tripo 2.5, Rodin                    | `rigType`, `rigType`, `boneTemplate`                |
| Hexapod, octopod, bird, serpent    | Tripo 2.5                                  | `rigType`: six body types                           |
| Skeleton described in text         | Rodin Rigging                              | `boneTemplate: custom`, `skeletonDescription`       |
| Hybrid body (centaur, harpy)       | Rodin Rigging                              | `custom`, both halves in `skeletonDescription`      |
| Placed joint markers               | none                                       | no member has a marker or coordinate field          |
| Moving parts of an object          | Opus Rigging, Astra Rigging                | `prompt` lists parts and motions                    |
| Face shape keys, named clips       | 3D builder members                         | written in `prompt`, no field                       |
| Rigged mesh from one image         | Sperid Idol Max, Cartwheel Rigging         | `rig: true`; `characterFile` image                  |
| Stock clip in the rig run          | Meshy Animation, Tripo, Rodin, Sperid      | `actionId`, `animation`, `animations`, `animations` |
| Several stock clips in one file    | Rodin Rigging                              | `animations`, up to 10, baked as separate clips     |
| Own FBX clips baked into the rig   | Rodin Rigging                              | `animationFiles`, up to 10                          |
| Text to motion                     | Uthana, Cartwheel, Viggle, Meshy, Kimodo   | `prompt` (Kimodo: `prompts`)                        |
| Video to motion                    | Uthana, Cartwheel, Viggle, Meshy           | `video`                                             |
| In-place or traveling clip         | Cartwheel (both motion members)            | `moveInPlace` true or false, `loop`                 |
| Placed keyframes or foot targets   | Kimodo                                     | `constraints` JSON file                             |
| Export format chosen in the run    | Cartwheel, Rodin, Viggle, Kimodo, builders | `outputFormat`, `geometryFileFormat`, BVH           |

Limits that decide usability:

| Member                  | Input                                           | Notable limits                                          |
| ----------------------- | ----------------------------------------------- | ------------------------------------------------------- |
| Meshy Rigging/Animation | GLB only                                        | `heightMeters`; fps 24, 25, 30, 60 on Animation         |
| Tripo 1.0 and 2.5       | GLB, OBJ, FBX, STL                              | one clip per run; 11 biped clips, one clip per creature |
| Rodin Rigging           | GLB, OBJ, FBX, STL, USD, 100 MB                 | reference `image` unless `material` is `None`           |
| Uthana Rigging          | one mesh, 30 MB                                 | `autoRigFrontFacing`; no skeleton or format field       |
| Cartwheel Rigging       | `characterModel` mesh, or `characterFile` image | mesh wins when both are sent; no setting                |
| Opus, Astra Rigging     | any 3D file, 200 MB                             | `buildEffort` standard or high; GLB plus .blend back    |
| Sperid Idol Max         | one image                                       | four loops: walk, run, jump, idle; needs `rig`          |
| Uthana motion           | text 4 to 10 s; video 2 to 60 s                 | `animationOnly`; fps 24, 30, 60; three text tiers       |
| Cartwheel motion        | text 3 to 8 s; video 30 s, 30 MB                | `numPeople` to 4, `facialCapture`, 7 export formats     |
| Viggle motion           | text 3 to 60 s; video 100 MB                    | `rig` mixamo or MetaHuman; `targetFps` to 120           |
| Meshy motion            | text 2 to 10 s; video 2 to 60 s                 | standalone clip, no mesh input                          |
| Kimodo                  | up to 10 chained prompts                        | `seed`, `numOutputs` to 4, BVH                          |

## Choose by the request

- **Standard engine skeleton.** Only Meshy exposes a template list. Elsewhere the bone names are the
  member's own: check them before promising an engine mapping.
- **Fingers.** `includeFingers` on Meshy is the one switch. A builder wrote a 52-bone body and
  finger skeleton at authoring time, joints placed by the model. Cartwheel `handPose` fixes one hand
  shape for a clip and adds no finger rig.
- **Face.** Face shape keys under the 52 standard names can be asked of builder members in the
  prompt (untested at authoring time: check the output). Cartwheel `faceExpression` fixes one
  expression, and `facialCapture` reads a face from video.
- **Joint positions or markers from the user.** No route: no schema has a marker or coordinate
  field, and a builder places joints itself. Way around: auto-rig with the closest skeleton, then
  move the joints in a DCC. Rodin `skeletonDescription` states structure in words only. Tell the
  user before the run.
- **Quadruped.** Meshy, Tripo 2.5, and Rodin have a field; a builder rigged a horse from a prompt
  alone.
- **Non-standard creature.** Pick Tripo 2.5 when the body is one of its six types. Pick Rodin
  `custom` for anything else, described as limb counts and parts. Pick a builder when only a prompt
  can say what moves.
- **Hybrid in two halves (centaur, harpy, mermaid).** Rodin `custom` with both halves written in
  `skeletonDescription`: one run on a centaur mesh returned one skin of 67 joints under a single
  Hips root, both halves rigged, no seam cut needed. Waist deformation was not tested. A builder
  told to rig both halves rigged the animal half only. No member takes a body plan per region.
- **Mechanical or rigid parts.** Opus Rigging and Astra Rigging rig the parts the prompt lists, as
  controls with one clip per control, and ignore text that is not about rigging. Humanoid and
  creature riggers can bend a rigid robot like rubber, so do not send rigid bodies to them.
- **Retarget.** Uthana and Cartwheel motion members auto-rig the uploaded mesh and apply the clip in
  the run. Rodin `animationFiles` bakes FBX clips that match its rig, and Rodin `animations` bakes
  up to 10 stock ids as separate clips in one file (the texture is regenerated from the reference
  image; `scenario-rodin` links a list of each id's motion). Meshy, Viggle, and Kimodo clips arrive
  standalone: retarget them in the DCC. Viggle `mixamo` gives the generic 50-joint skeleton for
  that.
- **In place or traveling.** Cartwheel has `moveInPlace` and `loop` as fields; no other member has
  one. The same walk prompt on a knight mesh moved the Hips 0.000 m horizontally with `moveInPlace`
  true and 4.1 m forward when false. With `loop` true the clip ran 4 s for 3 asked; with `loop`
  false, exactly 3.0 s. Frame 0 of a loop clip is a rest pose. A builder had the switch only as
  words in the prompt. A stock clip with root motion slides the feet in an engine that moves the
  character itself.
- **Keyframed clips on an existing skeleton, non-humanoid included.** The 3D builder members write
  them on a file that already holds a rig (seen in one run: a horse kept all 35 joints), which the
  motion members cannot do.
- **Several named clips in one file.** Builders only, by name in the prompt (eight directional walks
  on one rig worked at authoring time). Rodin (up to 10) and Sperid (up to four) bake stock clips
  into one file. Other members return one clip per run, and Meshy re-rigs each run with slightly
  different bones, so its clips do not share a bind pose.
- **Reproducible takes.** Only Kimodo and Sperid have `seed`.
- **Export.** Rodin gives GLB, FBX, or USDZ, Viggle GLB or FBX, Cartwheel seven targets including
  Unreal, Maya, and Roblox, Kimodo BVH, builders seven formats plus a Blender file. Tripo, Meshy,
  and Uthana have no format field: `asset_get` the result and convert with `asset_download` `format`
  or in a DCC.

## Rigging member or 3D builder

Both lanes often do the job. A schema filters candidates; `recommend` orders them live.

- **Rigging and motion members** have fixed inputs and outputs, templates, clip libraries, formats,
  and fingers, for a pipeline step or a batch. Their gaps: no template on most, no joint input, one
  clip per run outside Rodin and Sperid stock clips.
- **3D builder members** need no field, because the instruction is the interface. They suit rigid or
  mechanical subjects, face shape keys, named clips of a stated length, several clips in one file,
  edits that must keep an existing rig, and files up to 200 MB. Their gaps: clips are written by the
  model, and runs took 5 to 15 minutes at authoring time.
- **Skinning quality is the risk on both.** Builders left a fused crawler unskinned and needed
  shoulder and jaw weights fixed. Dedicated riggers bent plate armor, and one found six of eight
  spider legs. Test deformation first.

When two candidates are close, run the same mesh through both and compare in a DCC.

## Prepare the input

- **Pose.** Rig from a T-pose or A-pose, arms off the torso, hands empty, fingers apart. Set the
  pose where the mesh is made: `poseMode` on Meshy image-to-3D, `TAPose` on Rodin, the reference
  image elsewhere.
- **Body only.** Long skirts, capes, wings, tails, and held props confuse humanoid riggers. Rig the
  body and attach rigid props to one bone afterward.
- **Topology and size.** Quad output is the usual choice; it returns FBX or OBJ, and GLB
  triangulates. Feed the next step a file its schema lists. Uthana takes 30 MB: remesh a dense mesh
  first (`scenario-3d`).
- **Footage.** One person, whole body in frame, feet visible, fixed camera, trimmed to the action. A
  generated clip works as the source. Capture members have no prompt and no trim.

## Check the result

- `asset_get` every asset a job returned; with `animation` set on Tripo only the clip file returns
  unless `includeRiggedModel` is true, and Meshy quadruped rigs returned each clip as its own GLB.
- One `pygltflib` read per GLB (`uv run --with pygltflib`): skin joints (52 on Cartwheel and Rodin
  human, 66 on Meshy mixamo with fingers, 41 on Tripo biped), animation count, clip length as the
  largest keyframe time against the length asked (Cartwheel is exact only with `loop` false), Hips
  translation range, and `len(images)`.
- Open the file in a DCC only when the brief depends on deformation or clip quality (bones inside
  limbs, unskinned mesh, rolled hands, foot sliding).

## Worked example: a game humanoid on the Unity Humanoid skeleton, with fingers and a walk

1. `recommend` with `capability="3d23d"` and the user's words. Follow `next_step`: stop and report
   on `no_match`; on `ask_user`, ask, or unattended take the task's answer or stop. Expect a Meshy
   member and a builder among the results.
2. `model_schema_get` on Meshy Animation, which rigs and applies one clip in one run. `actionId` is
   required and comes from the animation library linked in the schema. Run Meshy Rigging alone for a
   rig with no clip.
3. `upload_asset` the character GLB, T-pose, standing, hands apart.
4. `model_run` with `dry_run=true` and
   `parameters={"model": "asset_char", "rigType": "biped", "skeletonTemplate": "unity_humanoid", "includeFingers": true, "heightMeters": 1.8, "actionId": <biped walk id>, "postProcessOperation": "change_fps", "postProcessFps": 30}`.
   Unattended, bill only inside the task's budget or count; otherwise report the price and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_get` each returned asset. In the DCC, check bone names against the engine's humanoid
   mapping, finger weights, and foot contact.
7. If the deformation fails, fix the input (cleaner pose, separated fingers, no cape), then rerun
   once.

## What you can control and keep consistent

- **Skeleton** (Meshy `skeletonTemplate` and `includeFingers`, Tripo 2.5 `rigType`, Rodin
  `boneTemplate` or `skeletonDescription`): engine bone names, a body type or a described skeleton,
  the same across a cast; see "Choose by the request".
- **Moving parts** (Opus and Astra Rigging `prompt`): only the listed parts are rigged, the rest
  stays still.
- **Clips in the rig run** (Meshy `actionId`, Tripo `animation`, Rodin `animations` or
  `animationFiles`, Sperid `animations`): stock or own clips applied to the same rig.
- **Frame rate and facing** (Meshy `postProcessFps`; Uthana `autoRigFrontFacing`): clips at the
  project's fps, and the facing the auto-rig assumes.

## Related skills

- `scenario-3d-builder`: when a builder member is picked and its effort levels and edit conventions
  are needed.
- `scenario-cartwheel`: when a humanoid needs text to motion or capture, with face or several
  performers.
- `scenario-uthana`: when motion from a text prompt or one video must land on an uploaded mesh.
- `scenario-segmentation`: when a mesh must be split into parts first.
- `scenario-3d`: for the viewer, captures and engine import after rigging.

## Common mistakes

- Running the first result of `recommend` without checking that it takes the job's actual input. At
  authoring time a humanoid motion member came first for a truck, for varied takes and for eight
  directions of a clip, and none fit; read its schema, then try a 3D builder.
- Sending a biped to a `rigType` quadruped member, or a dog to the biped rigger. Each takes one body
  family.
- Expecting a skeleton template, marker placement, or a clip library from a builder. None exists.
- Expecting a builder to keep what the prompt did not name. Add "keep every existing part, bone, and
  clip".
- Passing `animations` as a bare string on Rodin or Sperid (an array), combining it with
  `animationFiles`, or setting `skeletonDescription` with a named template.
- Running Meshy Rigging, then Meshy Animation on the same mesh. Animation rigs by itself.
- Asking Viggle Character 3D for a mesh: it returns a skinned Gaussian splat.
- Shipping automatic weights on armor or rigid plates. Keep the skeleton and bind the plates to
  single bones.
- Promising an in-place clip from any member but Cartwheel, or a rig from placed markers from any
  member.
