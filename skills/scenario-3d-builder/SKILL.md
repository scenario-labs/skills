---
name: scenario-3d-builder
description: "Use when building, editing or rigging a 3D model with Scenario's 3D builder models via MCP: a model with named parts, bones and animation clips from text or 1 to 8 images, editing an uploaded GLB or FBX by instruction (recolor, reshape, split into parts, retopologize, decimate, add a clip), rigging an object's moving parts, or picking a build effort. Keywords: GPT-6.2 Astra 3D, Claude Fable 5.2 3D, Opus 5.5 3D, Kimi K3.1 Pro 3D, Astra Rigging, Opus Rigging, sceneFile, buildEffort."
license: MIT
---

# Scenario 3D Builder

## Overview

The Scenario 3D builder writes and runs a 3D build from an instruction. It constructs a model part
by part, so the prompt can order names, dimensions, pivots, bones and animation clips, and an edit
can change one thing and keep the rest. Two kinds of members:

- **Builder engines** (Astra, Opus, Fable and Kimi at authoring time): one shared schema. They build
  from text, build from images, or edit an uploaded 3D file.
- **Rigging members** (Astra Rigging, Opus Rigging): take one 3D file and rig the moving parts of an
  object.

The engines share every field, so nothing in the schema separates them. Pick one with `recommend`
and settle a close call with one same-input run. Numbers below are authoring-time values: read the
live ones from `model_schema_get`.

Connection and the core loop: see the `scenario` skill in this repo. If a sibling skill named here
is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap.

## Quick reference

Jobs by input:

| Job                                  | Member         | Inputs                                                    |
| ------------------------------------ | -------------- | --------------------------------------------------------- |
| Build from text                      | builder engine | `prompt` alone                                            |
| Build from images                    | builder engine | `images` (1 to 8), `prompt` names the object              |
| Edit an existing model               | builder engine | `sceneFile` plus `prompt` describing the change           |
| Guided edit (material, logo, markup) | builder engine | `sceneFile`, `prompt`, `images` as guides                 |
| Retopologize, decimate, bake         | builder engine | `sceneFile`, target count in `prompt`, `topology`         |
| Rig, skin, add or chain clips        | builder engine | asked in `prompt`, on a build or an edit: no field        |
| Rig the moving parts of an object    | rigging member | `model` (required), optional `prompt` listing the motions |

Fields and limits (authoring time):

| Field          | Builder engines                                                | Rigging members              |
| -------------- | -------------------------------------------------------------- | ---------------------------- |
| File in        | `sceneFile`, one 3D file, 200 MB                               | `model`, 200 MB              |
| `images`       | array of up to 8, 30 MB each                                   | none                         |
| `prompt`       | 2,000 characters                                               | 1,000 characters             |
| `buildEffort`  | `standard`, `high` (default), `maximum`                        | `standard`, `high` (default) |
| `faceBudget`   | 1,000 to 2,000,000 triangles, default 250,000, new builds only | none                         |
| `topology`     | `auto`, `triangles`, `quads`                                   | none                         |
| `outputFormat` | `auto`, `glb`, `fbx`, `obj`, `usdz`, `stl`, `ply`, `blend`     | GLB out                      |

- `sceneFile` is the switch: present, the run is an edit.
- `outputFormat: "auto"` returns a GLB on a build and the uploaded file's own format on an edit.
- A Blender file comes with every delivered model. One builder run returned that Blender file as its
  asset: `asset_download` with `format: "glb"` gives the GLB.
- `topology: "quads"` returns an FBX unless the input is already FBX, OBJ, PLY or USDZ.
- No seed field: two runs of one payload differ.
- `faceBudget` is a ceiling: builds often land well under it.

## Start at standard effort

`buildEffort` is the cost lever of this family, and its default is `high`. Each step up costs much
more than the one below, and `maximum` is the costliest by a wide margin. Engines are priced
differently at the same level. `recommend` can return `high` or `maximum` in `suggested_inputs`: a
quality-first suggestion, not a requirement.

1. Set `buildEffort: "standard"` explicitly on the first run.
2. `dry_run` the exact payload. Change only `buildEffort` and `dry_run` again to see the gap before
   stepping up.
3. Inspect the result against the brief. Step up only for what failed.

What `standard` delivered at authoring time, one run each:

- named parts and lights from text;
- a relief and a chest at exact stated dimensions;
- PBR maps from one image;
- retopology to a quad target, decimation to an exact triangle count with or without a baked normal
  map;
- humanoid and quadruped skeletons, a mechanical rig with clips, clips added to a rigged file.

Builds with many parts, bones and several clips in one run are where `high` or `maximum` may pay. On
edits, the schema says to match the effort to the change, not the model: a recolor is a `standard`
job on any file.

## Write the prompt as a build sheet

For parts or motion, write a specification: no field carries names, bones or clips.

- **Object and size**: what it is, overall dimensions in meters or millimeters.
- **Parts**: every part by its exact name, as a separate object.
- **Pivots**: where each moving part's origin sits ("origin of Rotor on the shaft axis").
- **Rig**: bone names for a skinned character. For a machine, ask for rigid named parts with
  keyframed transforms and no skinning: nothing can be weighted wrong.
- **Clips**: each clip by exact name, its length in seconds or frames, loop or play once, and the
  amount of travel ("Lid opens 90 degrees").
- **Materials**: flat colors, PBR maps, or an emissive part, named per part.

Keep it under the prompt cap: cut adjectives before names. With `images`, the prompt still lists
parts, rig and clips. With several views of one subject, say they show one object and ask for a
single merged model.

## Edit by sending the file back

Pass the delivered model or its Blender file as `sceneFile`, with a prompt that states two things:
the change, and what must not change.

- **Keep list**: "Keep every existing part name, pivot, UV and clip." At authoring time this held
  through an added clip, a repaint, a part swap and a split into named parts on their axes.
- **One kind of change per edit**: clips, repaint and geometry each get their own run and check.
- **Counts go in the prompt**: `faceBudget` is not used on edits. Write "about 5,000 quad faces" or
  "20,000 triangles" and set `topology`. Targets at authoring time came back exact or within a few
  faces.
- **Protect textures when reducing**: ask to keep the original UVs and bake only a normal map. A
  plain reduction can smear a face texture.
- **Repair**: send the broken mesh as `sceneFile` and ask for a closed watertight solid with the
  shape kept. One run on a truck GLB with holes and 125 stray one-face fragments returned one
  watertight component, proportions kept. The run returns no report, so weld vertices and check
  `is_watertight` on the file (trimesh).
- **Merge a prop into a character**: `sceneFile` for the character, the prop image in `images`, the
  placement in `prompt` ("hold the sword in the right hand"). One run returned the knight unchanged
  and the sword as three separate parts at the right hand, so the prop can be repositioned.
- **Same volume, new shape**: a redesign prompt alone came back 1.9 times wider than the source in
  one run. Say "keep the bounding box" and check the extents on the file (trimesh `extents`). A new
  look on unchanged geometry is a texturing job, not a build: `recommend` with `3d23d`.
- **A set of assets**: one `sceneFile` per run, and no model takes several files in one call.
  - Put the assets in one scene file and ask for each by part name (one run textured a single scene
    file this way, with no remesh control).
  - Or loop one run per asset and write the target count in each prompt.
- **Detail on a blockout**: a coarse box plus a reference image came back detailed inside the same
  bounds. With four views, bounds drifted by a few percent: state the size again in the prompt.

## Rig and animate

Builder engines write rigs and clips from the prompt: no skeleton template, joint-marker input or
clip library.

- No member took placed joints at authoring time: rig, then move the joints in a DCC.
- No seam cut: a hybrid body (a human torso on a horse body) rigged in one run covered only the
  animal half.
- An in-place switch exists only as words in the prompt. For a humanoid skeleton, stock clips or an
  in-place switch, `recommend` with `capability="3d23d"` for a dedicated rigging model.
- A humanoid and a four-legged mesh sent with a rig request each came back with a skeleton at
  `standard`. Skinning was not inspected: check deformation on jaws, shoulders and hands before
  animating.
- One fused organic creature came back with an armature and an unskinned mesh. Verify skinning; for
  a mesh that resists, use a dedicated rigging model as above.
- Face shape keys under the 52 ARKit names can be asked in the prompt (untested at authoring time:
  check the output).
- The rigging members are for objects: lids, wheels, doors, machines.
  - List the parts and their motion in `prompt`. Only listed parts are rigged, and text that is not
    about rigging is ignored.
  - An empty prompt rigs every moving part the member finds.
  - The GLB returns controls and one clip per control. `standard` suits a few simple parts, `high`
    linked motions.
- Keyframed clips on an existing skeleton: the builder engines write them on a file that already
  holds a rig, non-humanoid models included (a horse kept all 35 joints in one run). Send the file
  as `sceneFile`, name each clip, and add "keep every existing bone and clip".
- Custom clips on any subject, seen in two runs at `standard`, naming parts and motion:
  - "wheels spin, bed tips, 3 s loop" gave a 6-bone truck rig with a closed loop;
  - four named walk manners on a rigged knight gave four rigged copies;
  - "eight clips turned in 45 degree steps" on a walk gave eight clips, limbs unchanged.

## When to pick this family, when to look elsewhere

This family is the general-purpose, instruction-driven lane for 3D. The other lane is purpose-built:
reconstruction, texturing, remeshing, rigging and motion models with fixed inputs and one output.
`recommend` with `txt23d`, `img23d` or `3d23d` and the user's words orders both lanes live.

Reasons to stay here:

- Named parts, pivots, exact dimensions, or parts, rig and clips in one file.
- An edit that must keep everything else: names, UVs, rig, clips.
- A hard-surface or mechanical subject.
- A job with no dedicated tool: a relief from line art, a model built to fill a box.

Reasons to look elsewhere:

- A faithful surface from a photo: organic shapes, likeness, photographed texture. Some image builds
  here missed texture and proportions at authoring time.
- A standard skeleton template, library clips, or motion from a video.
- A proof of watertightness: a repair edit returns no check report.
- Turnaround: builds run for minutes to tens of minutes, more with effort and part count.

When both lanes fit and the output matters, run the same input once on each and compare.

## Check the result

- Read what the asset returns (format, size, face count where given) before downloading.
- One local read of the GLB (`asset_download` with `format: "glb"`, then `trimesh` and `pygltflib`):
  extents against the source and stated size, faces against the count in the prompt.
- In the same read, part names, skin joints and clip names in the glTF JSON against the build sheet.
- Watertightness after welding vertices, only when the brief depends on it (print, physics).

## Worked example: build a machine, then add a clip

1. `recommend` with `capability="txt23d"` and the brief. Take a builder engine from the result, e.g.
   `model_scenario-gpt6-2-astra-3d` (a live hit at authoring time: re-discover each session). Stop
   and report on `no_match`.
2. `model_schema_get` with that id: fields, caps and defaults.
3. `model_run` with `dry_run=true` and
   `parameters={"prompt": "A desk fan, 0.40 m tall. Separate named parts: Base, Stem, Motor_Housing, Guard, Blades. Origin of Blades on the motor shaft axis, origin of Motor_Housing on top of Stem. No armature: rigid parts with keyframed transforms. Two looping clips named exactly Spin (Blades turn 360 degrees in 1 s) and Oscillate (Motor_Housing turns 45 degrees left then right in 4 s). Flat plastic materials.", "buildEffort": "standard", "faceBudget": 10000}`.
   Report the estimate. Unattended, run only inside the task's budget, else stop here.
4. The same call with `wait=false`, then `jobs_wait` with the job id. On timeout, call `jobs_wait`
   again with `pending_job_ids`, never a second `model_run`.
5. `asset_display` the GLB. `asset_get` shows `properties.hasAnimations`; clip and part names are in
   the downloaded file's glTF JSON. If a name or pivot is wrong, fix it with an edit before raising
   the effort.
6. Edit: `model_run` with
   `parameters={"sceneFile": "<GLB asset id from step 4>", "prompt": "Add one clip named exactly PowerDown: Blades slow from full speed to a stop over 3 s, plays once. Keep every existing part name, origin, material and clip unchanged.", "buildEffort": "standard"}`,
   `dry_run` first (same budget rule), then `wait=false` and `jobs_wait`.
7. Confirm three clips and five parts in the returned file, then `asset_download`.

## What you can control and keep consistent

- **Build sheet** (`prompt`): part names, sizes, pivots, bones and clips, one scheme across a set.
- **Reference images** (`images`, up to 8): fix shape and look, or merge several views of one
  object.
- **File to edit** (`sceneFile`, keep list in `prompt`): change one thing, hold names, UVs, rig and
  clips.
- **Triangle budget and topology** (`faceBudget` on builds, a count in `prompt` on edits,
  `topology`): one target count and tris or quads across assets.
- **Rig instruction** (rigging members, `model` plus `prompt`): only listed parts move, the rest
  stays still.

## Related skills

- `scenario-rigging`: when a finished mesh only needs a skeleton, skin weights or a stock clip.
- `scenario-hunyuan-3d`: when the mesh must follow a photo or named views closely, with texturing
  and retopology as separate steps.
- `scenario-cartwheel`: when a humanoid needs motion captured from a video or written as a short
  action prompt.
- `scenario-3d`: for the viewer, captures and engine import of the finished file.

## Common mistakes

- Leaving `buildEffort` out: the run is billed at `high`.
- Raising effort to fix a vague prompt: name the parts, sizes and clips first.
- A low `faceBudget` at `standard` on a detailed image: most detail is lost, and a thin prop came
  back with wrong proportions. Raise the budget before the effort.
- `images` as a bare string: pass an array, even for one image.
- Asking a rigging member to reshape or retexture: non-rigging text is ignored.
- Trusting a rig unchecked: look for an unskinned mesh and repeated parts bound to the wrong bones.
- Pricing with an asset the project cannot read: the dry run returned 403 at authoring time and
  proved neither price nor access.
