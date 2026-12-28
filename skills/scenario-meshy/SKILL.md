---
name: scenario-meshy
description: "Use when creating, editing, or refining 3D assets with Meshy models on Scenario via MCP: image-to-3D from one image or up to four views, text-to-3D, native low-poly at a set face count, editing a mesh's shape by prompt, retexturing from reference images, remesh, UV unwrap, auto-rigging a biped or quadruped, library animation clips, or motion clips from text or video. Keywords: Meshy 7.5, 7.1, T3 and T2.5 Smart Topology, N1 Retexture, Model Edit, PBR, quad, A-pose, T-pose, GLB."
license: MIT
---

# Scenario Meshy 3D

## Overview

Meshy on Scenario is a toolchain, and generation is one job among many. The family generates, edits,
repaints, remeshes, unwraps, rigs, and animates meshes, and makes standalone motion clips. Each
stage is its own `model_run`, and the GLB-in members take the 3D asset id of the previous stage in
their `model` parameter.

Members rotate and disagree on defaults. Discover them with `search` (`target="models"`,
`query="meshy"`, `public=true`) and treat `model_schema_get` as the contract. A hit tagged
`Deprecated` also carries `deprecated:<successor id>`: run the successor. A previous generation
stays listed: default to the current one, and keep the previous one only for a pipeline validated on
it or an input it alone has.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic 3D work (viewer,
capture, engine import): the `scenario-3d` skill. If a sibling skill named here is missing from your
available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

| Job                                 | Member             | Trigger                                                |
| ----------------------------------- | ------------------ | ------------------------------------------------------ |
| Mesh from one image or 1 to 4 views | image generators   | `image` array even for one image, front view first     |
| Mesh from text                      | text generators    | `prompt`                                               |
| Untextured draft                    | image generators   | `shouldTexture: false`                                 |
| Low-poly mesh at a face count       | Smart Topology     | `targetPolycount` with `prompt` or one `image`         |
| High-poly plus baked low-poly pair  | current generators | `addLowPoly: true`                                     |
| Change the shape of a mesh          | Model Edit         | `model` plus a one-sentence `prompt`                   |
| Repaint or first paint of a mesh    | N1 Retexture       | `model` plus `referenceImages` of the object           |
| Face budget, scale, pivot           | Remesh             | `model`, `targetPolycount`, `resizeHeight`, `originAt` |
| UV layout                           | UV Unwrap          | `model` alone                                          |
| Skeleton and skin weights           | Rigging            | `model`, `rigType`                                     |
| One library clip on the mesh        | Animation          | `model`, `rigType`, `actionId`                         |
| Motion clip with no mesh            | Text to Motion     | `prompt`, `duration`                                   |
| Motion clip from footage            | Video to Motion    | `video` of one person                                  |

Members and their limits (authoring time; read the live schema):

| Member                      | Limits to read first                                                                                                                                                             |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 7.5 Image to 3D             | raw mesh by default; `textureImages`; `addLowPoly`; geometry `standard`, `2k`, `4k`                                                                                              |
| 7.5 Text-to-3D              | `prompt` 600 chars; no `shouldTexture`, so no untextured run (same on 7.1)                                                                                                       |
| 7.1 Image to 3D, Text-to-3D | previous generation; `4k` geometry takes one image; no `addLowPoly`                                                                                                              |
| 7.1 Multi Image to 3D       | previous generation: 7.5 Image to 3D takes the same 1 to 4 views; always remeshes; geometry stops at `2k`; `savePreRemeshedModel` keeps the raw GLB; adds `autoSize`, `originAt` |
| T2.5 Smart Topology         | 100 to 30,000 faces, triangles; `prompt` or one `image`, never both                                                                                                              |
| T3 Smart Topology           | adds `topology`, quad by default, quads capped at 15,000; tagged `preview`                                                                                                       |
| Model Edit                  | GLB up to 400 MB and 4,000,000 faces, no Draco; output is always untextured                                                                                                      |
| N1 Retexture                | no prompt; 1 to 4 `referenceImages`; mesh up to 7,999,999 triangles                                                                                                              |
| Remesh                      | 100 to 300,000 polygons, triangle or quad; `targetPolycount` always applies                                                                                                      |
| UV Unwrap                   | rejects meshes above 44,000 faces: Remesh down first                                                                                                                             |
| Rigging, Animation          | `biped` or `quadruped`; engine skeletons and fingers on bipeds only                                                                                                              |
| Text to Motion              | `prompt` 400 chars, 2 to 10 s in 0.5 s steps; one action per prompt                                                                                                              |
| Video to Motion             | MP4, MOV, or AVI, 2 to 60 s, 24 to 120 fps, sides 300 to 4,096 px, whole body in frame                                                                                           |

Replaced member: T2 Smart Topology, now T3 Smart Topology. On both current Smart Topology members,
`autoPolycount` lets Meshy choose the count from an `image`; with a `prompt` it is ignored.

No member takes a seed. A re-run is a new mesh, so approve a mesh before spending on it, and never
re-run a generator to "add" a texture to a mesh you liked.

## Inputs that decide the mesh

The image is the prompt, so prepare it first:

- One subject, whole in frame, on a plain white or gray background, with a clean silhouette.
- A character from the front, head to foot; a hard-surface object at three quarters.
- Up to four views of the same object when hidden sides matter: from one image the back is invented.
  The array is never a batch of different objects.

Use the text route for props, and write the object noun first, then style and surface detail. For a
character, generate and approve a 2D concept, then convert.

`poseMode` takes lowercase `"a-pose"` or `"t-pose"` and redraws the arms out even when the reference
stands otherwise. Set it on any biped headed for rigging. Leave it empty for props, creatures, and
four-legged animals: at authoring time it rebuilt accessories such as a kite and a braid.

`textureImage` overrides `texturePrompt` (the text is ignored, not blended), and `textureImages` (1
to 4 views of the object, texture only; 7.5 Image to 3D and 7.1 Multi Image) cannot be combined with
either. For a clay view plus a color view, send the clay view in `image` and the color view in
`textureImages`: in one run the color image's green came back on the clay shape. All need
`shouldTexture` on. Write `texturePrompt` material by material, each with its wear and its place on
the model: "aged brown leather with worn patches on the cloak, bronze buckles with verdigris at the
edges". Check the first textured result against the reference before a batch. Set `enablePbr`
explicitly: at authoring time it was off by default on Smart Topology and 7.1 Multi Image, on
elsewhere. Meshy 7.5 and 7.1 never produce an emission map. At `textureResolution` `8k` the PBR maps
come back at 4K, and `8k` pairs only with triangle topology when remeshing.

## Draft to final

- **Geometry tier.** `standard` for a check, `2k` or `4k` for a hero asset: both add an Ultra pass
  at extra cost. The tier adds room for geometric detail, not fidelity to the reference. It will not
  turn a printed fabric pattern into relief.
- **Raw or remeshed.** With `shouldRemesh` off (the default, advised for highest quality) the
  generators return a dense raw mesh: 340,000 to 960,000 triangles at `4k` at authoring time.
  `targetPolycount` and `topology` do nothing until `shouldRemesh` is on. Remesh in-run when the
  budget is known, or keep the raw mesh and run Remesh later (`resizeHeight` in whole meters, 0
  keeps scale).
- **Native low-poly.** For a light game mesh, go straight to Smart Topology with a face count
  instead of a dense run plus a remesh. The count can overshoot (2,300 gave 2,426 at authoring
  time): leave headroom under a hard cap.
- **Baked pair.** `addLowPoly` returns a second asset with UVs and a baked normal map and no color.
  `lowPolyDetail` (`low`, `high`) sets its budget, never an exact count. Remesh alone keeps the
  texture and bakes no normal map.
- **Quads.** Quads survive only in the OBJ file; a GLB stores each quad as two triangles.
  `asset_get` every returned id and pick the OBJ before promising quads.
- **Review.** Judge geometry with texture off: a good texture hides mesh problems.

## Edit, repaint, rig, animate

**Edit then repaint.** Model Edit takes one sentence with one shape change: add, remove, enlarge, or
reshape a part. It takes up to 5 `referenceImages` of the shape, and no mask or region input. Its
output is always untextured, so edit before texturing or plan a repaint. N1 Retexture is the
repaint: it takes images of the object itself, not a prompt, and paints base color on the surface.
It returned no PBR maps at authoring time: keep the generator's texture stage when material maps
matter. `enableOriginalUv` (on by default) keeps the existing UVs; turn it off for a mesh without
UVs.

**Rig or animate, not both.** Chaining them wastes a job: Animation rigs internally, then applies
the clip named by `actionId`, a number from Meshy's animation library
(docs.meshy.ai/en/api/animation-library). The action's rig type must match `rigType`; quadruped
actions are ids 1055 and up, and any of them fits any four-legged animal.

- Run Rigging alone for a rigged GLB to drive with your own clips. One biped run with fingers
  returned 66 bones, plus walk and run clips as separate files.
- All joints are placed by the model: there is no marker or joint-coordinate field.
- A quadruped rig comes with walk and run clips, so an animal that only walks or runs may need no
  Animation job. At authoring time each clip was its own GLB (`Walking`, `Running`), beside a
  clip-free rigged GLB and armature-only files. `asset_get` every id: `properties.hasAnimations` and
  `animationFrameCount` find the clips but never name them. The name is only in the downloaded glTF
  `animations`; report a clip you cannot confirm as unverified.
- `skeletonTemplate` (Mixamo, UE5 Mannequin, Unity Humanoid, and others) and `includeFingers` are
  biped-only: keep `meshyrig` on a quadruped. The schema says files are in meters, and a quadruped
  kept its input units at authoring time: read the GLB's scale before engine import.
- `heightMeters` scales the rig. Unset, a biped assumes 1.7 and a quadruped keeps its own size.
- One clip per run, and every run rigs again with slightly different bones. Clips from separate runs
  do not share a bind pose: retarget them onto one rig in your engine or DCC tool.
- Test deformation with an idle and a run clip: collapsing shoulders, stretched textures, feet
  through the floor.
- `postProcessOperation` takes `change_fps` (`postProcessFps` 24, 25, 30, or 60) or
  `extract_armature`.

**Motion clips stand alone.** Text to Motion and Video to Motion return a clip on their own
skeleton. No Meshy member takes it as input: retarget it outside the family.

## When to pick this family, when to look elsewhere

Pick it for a fixed input: an approved image, a face count, a named engine skeleton, a stock clip.

Look elsewhere, by capability, when the request hits a hard limit:

- a custom pose, a mask or region edit, or a retexture driven by text only;
- a mechanical rig, a creature that is neither biped nor quadruped, a written motion on your own
  mesh, or new clips on a rigged file. Scenario's Opus Rigging and Astra Rigging do these, on
  characters and creatures as well as props and machines. In authoring-time runs Astra rigged a
  character from a prompt, and both added clips to a rigged file;
- one scene image split into separate objects, or moving parts as separate meshes;
- readable logos and lettering on the surface.

Refinement has two lanes: this family's purpose-built utilities, and the prompt-driven 3D builders.
Call `recommend` with the capability (`img23d`, `txt23d`, `3d23d`, `video23d`) and the user's own
words, and let it order both lanes. When two picks are close and the output matters, run one
same-input test and compare the files. Unattended, only inside the task's budget or count; otherwise
report both prices.

## Worked example: concept image to animated character

1. `search` with `target="models"`, `query="meshy"`, `public=true`: pick Meshy 7.5 Image to 3D (step
   3 sends `textureImages`, which 7.1 Image to 3D lacks) and the Meshy Animation member. `search`
   does not flag plan access, and Rigging and Animation sat above the entry plans at authoring time:
   `recommend` with `capability="3d23d"` and the user's words; stop on `no_match`. If the Animation
   entry carries `requires_plan_upgrade`, surface the upgrade or stop at the static mesh: step 5
   would otherwise fail with a 403 (`ModelAccessRestrictedError`) after step 3 was billed.
2. `model_schema_get` on the image generator, then `upload_asset` the full-body concept (see the
   `scenario` skill).
3. `model_run` with `dry_run=true` and
   `parameters={"image": ["asset_concept"], "poseMode": "t-pose", "textureImages": ["asset_concept"], "enablePbr": true, "shouldRemesh": true, "targetPolycount": 30000}`
   for the estimate. Unattended, run only inside the budget or count the task states; otherwise
   report the price and stop. Re-run with `wait=false`, then `jobs_wait` with the job id, re-called
   with `pending_job_ids` on timeout, never a second `model_run`.
4. `asset_display` the GLB. Check silhouette, hands, and the back before spending further.
5. `model_schema_get` on the animation member, then `model_run` with `dry_run=true` and
   `parameters={"model": "<GLB asset id from step 4>", "rigType": "biped", "heightMeters": 1.8, "actionId": <biped id from the library>}`,
   under the same budget rule; then run it with `wait=false`.
6. `jobs_wait` until no `pending_job_ids`, `asset_display`, check the feet against the floor, then
   `asset_download`.

## Check the result

Use what the job returns, then one local look at the file; run a heavier check only when the brief
depends on it.

- Read the format; parse the GLB's JSON chunk with `struct` and `json`, or `trimesh`.
- Triangles, vertices, and bounding box against the input, and `len(gltf.images)` (an edit has
  none).
- Remesh: triangles against `targetPolycount`, a request not a guarantee.
- Rig and animation: joints in `gltf.skins`, clip names and lengths in `gltf.animations`.

## What you can control and keep consistent

- **Face budget** (`targetPolycount`, `topology`, `addLowPoly`; `resizeHeight`, `originAt` on
  Remesh): the same face count, topology, height and pivot across a set.
- **Texture from pictures** (`textureImage` or `textureImages`; `referenceImages`,
  `enableOriginalUv` on N1 Retexture): the look set or repainted from images, geometry and UVs kept.

- **Skeleton, clip, fps** (`skeletonTemplate`, `includeFingers`, `actionId`, `postProcessFps`):
  engine bone names, a library clip, the project's fps.

## Common mistakes

- `texturePrompt` next to `textureImage` expecting a blend: the image wins, the text is ignored.
- A prompt sent to N1 Retexture: it has none. Make an image of the wanted look first.
- Model Edit as a mesh repair or on a low-poly asset: at authoring time the output came back far
  denser than the input, at a different scale and axis orientation. Check the face count and the
  transform, and remesh before the asset goes back into a scene.
- Text, logos, and numbers on the reference: they come back as illegible marks. Add lettering later.
- Expecting crisp hands and faces from a full-body run: generate them from close-ups and assemble in
  a DCC tool.
- A dog or horse on the default `rigType`: it gets a biped skeleton. Set `quadruped`, and on
  Animation pick a quadruped action.
- Pricing a GLB-in step with a placeholder asset id: file ids resolve before plan access is checked,
  so the dry run returns 404 and proves neither price nor access.
