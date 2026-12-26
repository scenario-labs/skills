---
name: scenario-sparc3d
description: "Use when turning images into dense 3D meshes with Hitem3D (Hi3D) or Sparc3D models on Scenario via MCP: single-image or front, back, left, right image-to-3D, geometry-only or PBR-textured output, face targets and resolution tiers, heads and busts with the Portrait member, cutting a mesh into printable parts with ball or dovetail joints, or reducing a textured model to a few flat colors for multi-filament printing. Keywords: Hi3D, Hitem3D 3.0, Sparc3D 2.1, Multicolor, Split, 3D print."
license: MIT
---

# Scenario Sparc3D and Hitem3D Image-to-3D

## Overview

The family goes by three names: Hitem3D, its short form Hi3D, and Sparc3D for the 2.1 members. A
request for "Hi3D" means this family. It does three jobs on Scenario:

- three generators turn one to four images of a subject into a dense mesh, geometry only or
  textured;
- Split cuts a finished mesh into printable parts with joints;
- Multicolor reduces a textured model to a few flat color regions for multi-filament printing.

No member takes a text prompt: the images are the entire art direction. The output is a high-detail
source mesh for print, render, close-ups, or a bake, not a real-time asset as delivered. Discover
members with `search` and treat `model_schema_get` as the contract: the generators share field names
and disagree on tier spellings, defaults, and face ceilings.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic 3D work (viewer,
remesh, rigging, engine import): the `scenario-3d` skill. If a sibling skill named here is missing
from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Jobs and the input that triggers each (names and caps from the live schema, at authoring time):

| Job                             | Member                               | Trigger and limits                                                                     |
| ------------------------------- | ------------------------------------ | -------------------------------------------------------------------------------------- |
| Densest mesh from 1 to 4 views  | Hitem3D generator (current general)  | `images`; `resolution` `2048quality` (default) or `2048master`; `face` up to 5,000,000 |
| Dense mesh, with a fast tier    | Sparc3D generator (previous general) | `images`; `resolution` `1536fast` (default) or `1536pro`; `face` up to 2,000,000       |
| Head or bust                    | Sparc3D Portrait                     | `images`; `resolution` `1536profast` or `1536pro` (default); `face` up to 2,000,000    |
| Geometry only                   | the three generators                 | `requestType: 1`                                                                       |
| Textured, with PBR maps         | the three generators                 | `requestType: 3` (default) and `pbr: true` (default)                                   |
| Cut a mesh into printable parts | Hitem3D Split                        | `mesh` (.glb, .stl, .obj, 200 MB); `modelName` `character` or `general`                |
| Flat color regions for print    | Hitem3D Multicolor                   | `mesh` (textured GLB, 200 MB); `numberColor` 1 to 8, default 4, 0 keeps the maximum    |

Shared generator inputs: `images` (array of 1 to 4), `requestType`, `resolution`, `face` (100,000
minimum, default 2,000,000), `pbr`. `requestType`, `resolution` and `pbr` carry `cost_impact`.

Replaced members: a hit tagged `Deprecated` carries `deprecated:<successor id>`; run the successor.

| Old member                       | Successor                 |
| -------------------------------- | ------------------------- |
| Earlier Sparc3D generations      | current Sparc3D generator |
| Earlier Sparc3D Portrait members | current Sparc3D Portrait  |

## The images are the only steering

- Slot one of `images` is the front view. Extra views go in the order back, left, right, all of one
  subject in one pose. There is no top or bottom slot, and four views is the ceiling.
- One image leaves the back, underside and sides to invention: expect plausible guesses such as
  added markings or merged limbs. When those sides matter, supply them: extra views remove guessing
  on the sides supplied only.
- Shoot or generate each view straight on: an angled front gives a skewed front.
- Send one subject, whole, sharp, isolated on a plain background, as the schema's `background_note`
  says: remove a busy background first (`recommend` the removal).
- When only one image exists, generate the missing views with an image model first (`recommend` with
  `capability="img2img"`), review them, then send the set. One turnaround sheet is not a set of
  views: slice it.
- Fix defects in the image, not in the settings. A malformed hand or hair passing through a cape is
  rebuilt as geometry.
- A character headed for rigging needs an A-pose or T-pose in the image: no member reposes.
- Use Portrait for a head or bust only. It is a face specialist, not a higher tier. Faces and eyes
  are the reported weak point of the general members on people.
- Large or busy subjects lose accuracy. Practitioners report better characters from separate runs
  for head, body, and garments, assembled downstream (untested on Scenario at authoring time).

## Settings: draft cheap, then spend

Four settings decide cost and weight. `dry_run` the exact payload after touching any of them.

- **`requestType`.** `1` returns geometry only; `3` adds texture. Use `1` for print, for a shape
  check, or when the mesh will be textured elsewhere. One geometry-only run on a phone-stand concept
  came back as one watertight shell, normalized in size at authoring time: set the real dimension in
  the slicer, since no member checks function or print constraints.
- **`resolution`.** The fast tier keeps overall structure and loses fine detail. The pro, quality
  and master tiers are for armor, feathers, complex curves and the final asset. The master tier is
  described by the schema as significantly more expensive and slower. In one comparison at authoring
  time it matched the quality tier at overview distance and was sharper in close-ups.
- **`face`.** This sets delivered mesh weight, not generation detail. Set it by destination: high
  for resin or fine-detail printing, lower for other printers and anything that will be remeshed.
  The schema pairs 2,000,000 with the quality tier and up to 5,000,000 with the master tier. The
  field is a target above the tier's floor, not below it. At authoring time the Sparc3D generator at
  `1536fast` returned about 190,000 to 200,000 triangles for `face` 100,000 or 150,000, and honored
  500,000. The Hitem3D generator at `2048quality` returned 93,206 for 100,000. No member here takes
  a mesh to reduce, so for fewer triangles run the reduction as a second step outside this family
  (`recommend` with `capability="3d23d"`, "reduce to N triangles"). Count faces on the file.
- **`pbr`.** It acts only when `requestType` asks for texture.

The ladder that follows from this:

1. Draft on the Sparc3D generator with `resolution: "1536fast"`, `requestType: 1` and a low `face`.
   The draft tells you whether the reference reads: silhouette, pose, invented back.
2. Fix the reference images, not the settings, and draft again if needed.
3. Run the keeper textured on the member and tier the destination needs. This is a new
   reconstruction, so review it again.

Results vary between runs of the same input: rerun to drop a back-side artifact before raising a
tier. Runtimes are long: medians near 17 to 21 minutes at authoring time, some past 30. Launch with
`wait=false`. A `jobs_wait` timeout is normal: re-call with `pending_job_ids`, never a second
`model_run`, never `job_get` polling.

## Print tools: Split and Multicolor

Both take a finished mesh in `mesh` and no prompt, image or cut position.

- **Split, character mode.** `modelName: "character"` uses `part`, one of six templates `a` to `f`,
  and `joint`: `none`, `ball` (default) or `dovetail`. The schema does not say which parts each
  letter gives. Practitioners report two to six parts, the largest torso, arms, legs, and head. At
  authoring time template `f` with `dovetail` returned only two pieces (head and the rest) on two
  T-pose meshes: never promise six. For many pieces, general mode with `level` `high` returned 17
  separate body pieces on the same figure, with the source's face count and no joint geometry. Count
  the nodes in the GLB before promising a split.
- **Split, general mode.** `modelName: "general"` uses `level`: `low`, `medium` (default) or `high`.
  Use it for props, vehicles, buildings and mechanical models. `part` and `joint` are ignored here,
  and `level` is ignored in character mode. Joints exist in character mode only.
- **Joint by intent.** Practitioners report `ball` for limbs that re-pose and `dovetail` for a
  static piece with a stronger hold. Ball joints were reported to print tight: print one pair first.
- **When to split.** The model exceeds the build plate, or supports need cutting down. Split does
  not retexture: one textured run kept the texture and UVs on the pieces. Check the output before
  assuming a bare mesh.
- **Multicolor.** Send a textured GLB and set `numberColor` to what the printer handles. Fewer
  colors print faster with less filament; practitioners report three to five as the working range
  and uneven spots at high counts. The member picks the palette: there is no color list input. `0`
  keeps the maximum, for editing colors downstream. One run with `numberColor` 4 returned exactly
  four flat vertex colors, one per region. Expect to repaint some regions in the slicer. Its source
  is a `requestType: 3` run: confirm the returned asset is a GLB before passing it on.

## When to pick this family, when to look elsewhere

Generation has two lanes: purpose-built image-to-3D members such as this family, and general-purpose
3D builder members that take images plus a written instruction. Call `recommend` with
`capability="img23d"` and the user's own words: its picks and prices move. When two candidates are
close and the asset matters, run both on the same image.

Hard limits that send a job elsewhere:

- a text prompt as the only input (`txt23d`, or generate the image first);
- a mesh under 100,000 faces, quads, clean topology, UVs to a spec, a rig or an animation;
- retexturing or editing an existing mesh, or a regional change;
- more than four views, a top or bottom view, or a whole scene of several objects;
- exact dimensions or a functional fit;
- readable logos, lettering, fine cracks and very thin parts.

For real-time use, plan a second step: `recommend` with `capability="3d23d"` and the job in `prompt`
(decimate to a triangle count, retopologize, bake detail to a normal map).

## Worked example: one figure image to a four-color print

1. `search` with `target="models"`, `query="hitem3d"`, then `query="sparc3d"`, `public=true`. Keep
   the hits not tagged `Deprecated`, e.g. `model_hitem-sparc-3d-2-1` (a live hit at authoring time:
   re-discover each session). Stop and report on `no_match`. `model_schema_get` on each member you
   will run.
2. `upload_asset` the figure image: full body, front view, plain background. If the back matters,
   make a back view with an image model first and review it. Without one, drop `asset_back` from
   `images` in steps 3 and 5.
3. Draft. `model_run` on the Sparc3D generator with `dry_run: true` and
   `parameters={"images": ["asset_front", "asset_back"], "requestType": 1, "resolution": "1536fast", "face": 100000}`
   (expect about 200,000 triangles). Unattended, run each paid step only inside the budget or count
   the task states; otherwise report the price and stop. Run it with `wait=false`, then `jobs_wait`
   with the job id until no `pending_job_ids`.
4. `asset_display` the draft. Check silhouette, depth and the invented back. Fix the images and
   repeat step 3 if the shape is wrong.
5. Final. `model_run` on the Hitem3D generator with `dry_run: true`, then with `wait=false`, with
   `parameters={"images": ["asset_front", "asset_back"], "requestType": 3, "resolution": "2048quality", "face": 1000000, "pbr": true}`.
   `jobs_wait` again; expect several rounds.
6. `asset_display` the result and confirm its container. No schema field selects the format (the
   catalog advertises GLB, OBJ, STL, and FBX).
7. `model_schema_get` on the Multicolor member, `dry_run`, then `model_run` with
   `parameters={"mesh": "<textured GLB asset id>", "numberColor": 4}`, `wait=false`, and
   `jobs_wait`.
8. If the figure exceeds the build plate, run Split on the mesh with
   `parameters={"mesh": "<asset id>", "modelName": "character", "part": "f", "joint": "dovetail"}`
   (`dry_run` and `jobs_wait` as above) and inspect every piece.
9. `asset_download`.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- One load of the GLB with `trimesh` or a glTF parser: triangles against the `face` asked, and
  `len(gltf.images)` (0 with `requestType` 1).
- Split: the number of mesh nodes, their names, and the sum of faces against the source.
- Multicolor: the count of distinct vertex colors against `numberColor`.
- `is_watertight` on a geometry-only mesh, only when the brief depends on it (print, physics).

## What you can control and keep consistent

- **Views in order** (`images`: front, back, left, right, in that order): each side follows your
  design (see "The images are the only steering").
- **Geometry or texture** (`requestType`, `pbr`): a clay mesh for print or a shape check, or PBR
  maps on the final.
- **Mesh weight** (`face`, `resolution`): one triangle target per destination, above each tier's
  floor (see "Settings").
- **Part template and joint** (`modelName`, `part`, `joint`, `level`, Split): how the mesh is cut,
  with ball, dovetail or no joints.
- **Color count** (`numberColor`, Multicolor): 1 to 8 flat regions, or 0 for the maximum.

## Related skills

- `scenario-rigging`: when the mesh needs a rig or an animation.
- `scenario-tripo`: when the mesh must be built to a face budget, retopologized, UV unwrapped or
  retextured.
- `scenario-rodin`: when a quad or triangle preset is needed.
- `scenario-meshy`: when the only input is a text prompt.
- `scenario-3d`: for what all 3D families share.

## Common mistakes

- Passing a `prompt`: no member takes text. Direction lives in the images.
- A bare string for `images`: one view still goes as `["asset_x"]`, and a bare value is ignored.
- A side view in slot one: it is read as the front.
- Carrying tier names across members: each generator spells its `resolution` values differently, and
  the defaults differ (fast on the Sparc3D generator, pro on Portrait).
- Asking for the face ceiling by default: it is heavier and slower, and practitioners report holes.
- Treating a failed look as final: one result came back black at authoring time and a rerun of the
  same input was correct.
- Assuming vertex normals and a normal map: outputs seen at authoring time lacked vertex normals
  (compute them on import), and not every textured output carried a normal map.
- Trusting unseen sides: invented parts on a mechanical concept and a collapsed boat hull were seen
  at authoring time. Compare the mesh with the reference, material off.
- Expecting a mesh to be repaired: the generators build a new shape from images and cannot take a
  mesh in.
- Promising a size: meshes carry no scale. Rescale in the slicer against a known dimension.
- A `part` or `joint` value in general mode, or `level` in character mode: both are ignored.
- An untextured or non-GLB mesh sent to Multicolor: it needs a textured GLB.
