---
name: scenario-rodin
description: "Use when generating or processing 3D assets with Rodin Hyper3D models on Scenario via MCP: image-to-3D from up to five views, text-to-3D, fast drafts versus full tiers, quad or triangle presets, PBR and 4K textures, T-pose characters, splitting a mesh into parts with Bang!, auto-rigging with stock or custom clips, or low-poly retopology with PolyGen. Keywords: Rodin Gen-2.5, Hyper3D, Deemos, multiview, rig, skeleton, retopo, part segmentation, texture delight."
license: MIT
---

# Scenario Rodin 3D

## Overview

Rodin Hyper3D, Deemos Technology's 3D family on Scenario, picks its job by member. Two generators
build a mesh from images or from text, each with a Fast draft variant. Three mesh tools work on a
finished mesh: Bang! splits it into parts, Rigging adds a skeleton and clips, PolyGen rebuilds it as
low poly. Treat `model_schema_get` as the contract: members agree on ideas and disagree on parameter
names.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic 3D work: the
`scenario-3d` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

Pick the member by job:

| Job                                 | Member                   | Inputs that trigger it                |
| ----------------------------------- | ------------------------ | ------------------------------------- |
| Image or multiview to 3D (`img23d`) | image generator, or Fast | `images` (1 to 5), optional `prompt`  |
| Text to 3D (`txt23d`)               | text generator, or Fast  | `prompt`                              |
| Geometry only, no texture           | any generator            | `material: "None"`                    |
| New low-poly asset                  | PolyGen                  | `images` or `prompt`, `faceCount`     |
| Retopology, textures kept (`3d23d`) | PolyGen                  | `model`, `faceCount`, `meshMode`      |
| Split into parts and retexture      | Bang!                    | `model` + `image`                     |
| Split only                          | Bang!                    | `model`, `material: "None"`           |
| Rig and skin                        | Rigging                  | `model` + `image`, `boneTemplate`     |
| Rig with baked clips                | Rigging                  | plus `animations` or `animationFiles` |

Member limits at authoring time (read the live values off `model_schema_get`):

| Member          | Tiers                      | Mesh                                          | Not available                 |
| --------------- | -------------------------- | --------------------------------------------- | ----------------------------- |
| Image generator | Extreme-Low to Max         | 4K to 50K Quad, 2K to 5M Triangle             | prompt-only run               |
| Text generator  | same                       | same presets, quad default                    | image input                   |
| Fast (both)     | Extreme-Low (default), Low | `Auto` (20K Triangle) or 1K to 20K presets    | symmetry control              |
| PolyGen         | none                       | `faceCount` 200 to 10,000, Quad, Raw, or NGon | rig, pose                     |
| Bang!           | none                       | `meshMode` Raw or Quad, `qualityOverride`     | choosing parts by click       |
| Rigging         | none                       | mesh kept                                     | motion from text, retargeting |

Shared generator inputs: `tier`, `qualityMeshOption` (topology and budget in one enum string, "18K
Quad"), `material` (PBR, Shaded, Hybrid, All by default, None), `textureDelight`, `TAPose`,
`textureMode`, `hdTexture`, `previewRender`, `seed` (0 to 65535). Full members add `isSymmetric`
(`symmetric`, `balanced`, `asymmetric`, `unknown`), `geometryInstructMode` (faithful or creative),
and HighPack as `addons: "HighPack"`. Fast members write HighPack as boolean `highPack` and creative
mode as `enableCreativeMode`. HighPack lifts textures from 2K to 4K and leaves geometry alone.
`useOriginalAlpha` exists on the image members only.

## References and prompts

**Images are views of one subject.** `images` is an array even for one still. The first image sets
the materials, so put the front view first, then side and back. A side with no image is invented,
with smoother texture and weaker geometry. Front plus back is the minimum when the back cannot be
guessed; small detailed objects gain from four sides plus a top view. Never pass alternative
concepts.

**Prepare the reference.** Use a single subject on a transparent, white, or neutral gray background
under even light. Highlights and reflections in the still get copied into the texture. With a
transparent still, set `useOriginalAlpha: true`. For a character to rig, use a still with arms and
legs apart and set `TAPose: true`; the schema does not choose between T and A pose.

**Prompt is optional on the image members.** Left empty, the model writes one from the images. Fill
it to name materials the still leaves unclear ("brushed silver metal, matte black surfaces, subtle
orange accents"). On the text members, write the object, then its key attributes, in one short
sentence: "a tall white vase with white orchids". Both cap at 1,024 characters. When the look
matters, generate and approve an image first (`recommend` with capability `txt2img`), then run image
to 3D.

**Rigging and Bang! read text as structure.** `skeletonDescription` (only with
`boneTemplate: "custom"`) describes anatomy as counts: "eight legs, two claws, and a segmented tail
with a stinger". Bang!'s `instruction` says which parts stay together and needs the reference image.
Neither describes a motion or a texture.

## Draft to final

Match the tier to the stage of work, and change one setting at a time on the same input. Nothing in
the schema carries a Fast draft into a full member: the final is a new generation, so check it
again.

1. **Draft on a Fast member.** Use a low tier with `material: "None"` to judge silhouette and
   proportions untextured. Inspect the back, the hands, and recessed areas.
2. **Rerun, do not repair.** A wrong shape is fixed by a new `seed`, a better still, or an added
   view. No member takes a batch count, so candidates are separate runs.
3. **Final on a full member.** Medium is the default tier. Go higher for complex or hard-surface
   assets. Extreme-High and Max bill at double the base rate, and Extreme-High can add detail the
   reference never had on a simple subject. `isMicro` only acts at Extreme-High. Leave it off when
   the detail belongs in the texture: it can turn a surface pattern into geometric noise.
4. **Pick the mesh for its destination.** Quad presets for a mesh that will be rigged, animated, or
   subdivided. The generators return GLB, so a Quad preset arrives as triangles (one 18K Quad run
   held 35,164). When the file itself must keep quads, use PolyGen with `geometryFileFormat: "fbx"`.
   Triangle presets for maximum detail or a mesh processed elsewhere: 1.5M needs the High tier or
   above, 3M and 5M need Extreme-High or Max. `dry_run` prices an invalid pair without an error, so
   check it yourself. The image member defaults to 500K Triangle: set a preset on every run meant
   for a game engine.
5. **Pick the material.** `PBR` returns base color, metallic-roughness, and normal maps. `Shaded`
   bakes lighting into one color texture. `Hybrid` returns PBR maps with lighting baked into the
   base color. `All` returns PBR and Shaded. Set `textureDelight: true` when the reference is a
   photo or carries lighting.

## Mesh tools

**Bang!** takes a 3D asset as `model` and a reference `image`, required unless `material` is None.
It splits the mesh into parts and regenerates each part's materials from that image, so the source
textures are not kept. `strength` (1 to 12, default 5) sets how many parts come back, never an exact
count. `material` defaults to PBR here, and `resolution` "Basic" is 2K, "High" 4K. `qualityOverride`
is the face total across all parts: 500 to 2,000,000, at most 50,000 in Quad. Left empty, it is
150,000 in Raw and 18,000 in Quad. The split is a guess: review it, then rerun with another
`strength` or an `instruction` before accepting. A Bang! job ran several minutes and cost more than
a default generator run at authoring time: `dry_run` it.

**Rigging** takes a mesh and the same reference image. The mesh's own materials are dropped and
regenerated from the image. `material: "None"` skips that, needs no image, and keeps what the input
has: an untextured mesh comes back bare, a textured one kept a texture image at authoring time.
`boneTemplate` offers auto (picked from the image), human, quadruped, bird, dragon, kaiju, and
custom, which requires `skeletonDescription`. `skinningMethod` is `shell` (general purpose) or
`core` (tuned for humanoids). `animations` bakes up to 10 stock clips as separate clips of one file.
Its enum values are a family prefix and an index (`human_`, `canine_`, `bird_`, and more), and the
schema does not describe the motion. Find the idle, walk, or run in
[references/rigging-animations.md](references/rigging-animations.md) and submit the bare id, with a
prefix that matches the skeleton. One human run with five stock ids returned one GLB with a 52-joint
skin and five separate clips. `animationFiles` takes up to 10 FBX clips that already match the rig,
and the two inputs are mutually exclusive. The schema states no stock family for a custom skeleton:
expect a rig without clips there.

For a hybrid body (a centaur: human torso on a horse body), set `boneTemplate` `custom` and write
both halves in `skeletonDescription`. One centaur run returned one 67-joint skin: two arms with
fingers, four legs, a tail, no clip. Check waist deformation before relying on it. The field gives
structure in words only: there is no input for placed markers or joint coordinates.

**PolyGen** rebuilds a mesh under a `faceCount` ceiling (4,000 when left empty with a `model`), or
builds a new low-poly asset from images or a prompt. With a `model`, the source textures are
transferred, and `prompt` and `material` are ignored. GLB stores triangles only: keep
`geometryFileFormat: "fbx"` to preserve Quad or NGon faces. `faceCount` is a ceiling: two Quad runs
returned about half (5,000 gave 2,868 faces, 8,000 gave 4,049), quads mixed with triangles. For a
target count, ask for about double, up to 10,000. One retopology swapped the X and Z axes: check the
transform before import.

## When to pick this family, when to look elsewhere

Hard limits decide first. The generators take at most 5 images and stop at 5M triangles. Fast stops
at 20K faces, PolyGen at 10,000. One run builds one object, not a scene. No member edits a region of
an existing mesh, writes a motion from text, retargets a clip, or unwraps UVs as a job of its own.
For a written motion, a machine, or new clips on a file that is already rigged, Scenario's Opus
Rigging and Astra Rigging members take the file and an instruction. They rig characters and
creatures as well as props and machines. In authoring-time runs Astra Rigging rigged a character
from a prompt, and both added new clips to a rigged file.

Inside those limits two lanes exist for most jobs. The purpose-built lane is a member with fixed
inputs and a predictable output. The general-purpose lane is a frontier 3D model that takes a file
and an instruction. Call `recommend` with the capability (`img23d`, `txt23d`, or `3d23d`) and the
user's own words, then `dry_run` the exact payload to price it. When two candidates are close and
the asset matters, run both on the same input and compare the meshes. Unattended, only inside the
task's budget or count; otherwise report both prices.

## Worked example: a rigged character from turnaround stills

1. `recommend` with `capability="img23d"`, the user's words as `prompt`, and `priority="quality"`.
   If this family is picked or the user asked for it, `search` with `target="models"`,
   `query="rodin"`, `public=true` for the member ids (for example `model_rodin-hyper3d-v2-5-fast`, a
   live hit at authoring time: re-discover each session). Stop and report on `no_match`.
2. `model_schema_get` on the Fast image member, the full image member, and Rigging.
3. `upload_asset` the front, side, and back stills (see the `scenario` skill).
4. Draft: `model_run` on the Fast member with `dry_run=true` and
   `parameters={"images": ["asset_front", "asset_side", "asset_back"], "tier": "Gen-2.5-Low", "qualityMeshOption": "18K Quad", "material": "None", "TAPose": true}`.
   Unattended, run each paid step only inside the budget or count the task states; otherwise report
   the price and stop. Then `model_run` with `wait=false` and `jobs_wait` until no `pending_job_ids`
   remain; `asset_display` and check the pose and the back.
5. Final: `dry_run`, then `model_run` on the full member with
   `parameters={"images": ["asset_front", "asset_side", "asset_back"], "tier": "Gen-2.5-Medium", "qualityMeshOption": "18K Quad", "material": "PBR", "textureDelight": true, "TAPose": true}`
   and `wait=false`. Call `jobs_wait` with the job id, and again with `pending_job_ids` on timeout.
   A timeout never justifies a second `model_run`.
6. Rig: `dry_run`, then `model_run` on Rigging with
   `parameters={"model": "asset_mesh", "image": "asset_front", "boneTemplate": "human", "skinningMethod": "core", "animations": ["human_000090", "human_000089"], "geometryFileFormat": "fbx"}`.
   The two ids are a standing idle and a walk. The front still repaints the rigged mesh, so pass the
   one the mesh was built from.
7. `wait=false`, `jobs_wait` until no `pending_job_ids`, `asset_display` the result, then
   `asset_download` for engine import (details in the `scenario-3d` skill). Play each clip before
   reporting what it shows.

## Check the result

- One load of the GLB with `trimesh` or a glTF parser: for a rig, one skin (52 joints on `human` at
  authoring time), one animation per stock id, weights on every vertex, the input's face count.
- Bare result: `len(gltf.images)` is 0 only when the input mesh had no texture.
- PolyGen: count faces by type on the file against `faceCount` (an FBX needs a DCC such as Blender).

## What you can control and keep consistent

- **Views in order** (`images`): each side follows your design; reuse the same stills from draft to
  final.
- **Rig-ready pose** (`TAPose`, generators): a character comes back in T or A pose.
- **Faithful or creative, symmetry** (`geometryInstructMode`, `isSymmetric`, full members): hold the
  shape close to the input or let it vary.
- **Mesh budget** (`qualityMeshOption`; `faceCount`, `meshMode` on PolyGen): one topology and face
  count for every asset of a set.
- **Part split** (`instruction`, `strength`, Bang!): name pieces that stay together and roughly how
  many parts return.
- **Skeleton and clips** (`boneTemplate`, `skeletonDescription`, `animations` or `animationFiles`,
  Rigging): one skeleton type and up to 10 baked clips per rig.

## Common mistakes

- A bare string in `images`, `animations`, or `animationFiles`: one value still goes as an array.
- Carrying a payload across members: `addons: "HighPack"` versus boolean `highPack`,
  `geometryInstructMode` versus `enableCreativeMode`, disjoint `tier` and mesh enums.
- Asking a Fast member for Medium or High tiers, a 500K mesh, or `isSymmetric`: none exist there.
- Freeform enum strings: values are exact, "Gen-2.5-Medium", "18K Quad", not "medium" or "18k quad".
- Leaving the image member on its 500K Triangle default for a game asset.
- Expecting parts, a skeleton, or clips from a generator: it returns one fused mesh. Use Bang! and
  Rigging after it.
- Logos and painted patterns in the reference coming back as relief in the maps or the mesh. Clean
  the still, or drop the generated maps and retexture.
- Trusting likeness unchecked: a character run can change the face and proportions. Compare with the
  reference from the front, and rerun with more views before accepting.
- Handing Bang! or Rigging an image as `model`, or expecting them to keep the mesh's textures:
  `model` is a 3D asset, and both regenerate textures from `image`.
- Accepting the first Bang! split: armor fused to the body is a known outcome. Use `instruction` and
  another `strength`.
- Setting `skeletonDescription` with a named template: it is allowed with `custom` only.
