---
name: scenario-hunyuan-3d
description: "Use when turning images into 3D meshes or finishing a mesh with Tencent Hunyuan 3D models on Scenario via MCP: image-to-3D from one image or eight named views, a sketch plus a prompt to 3D, geometry-only or PBR output, face count, de-lit or 8K textures, retopology to low poly or quads, UV unwrapping, splitting a mesh into parts, retexturing a mesh from text or a style image. Keywords: Hunyuan 3D, Hy3D 3.6, 3.1 Pro, Multiview, Sketch, Hy Polygen, Hy3D Part, Tencent Texture Edit, GLB."
license: MIT
---

# Scenario Hunyuan 3D

## Overview

Hunyuan 3D on Scenario is a set of image-to-3D generators plus four mesh tools. Every generator
needs an image: none takes text alone, and only one reads a prompt. No member rigs or animates. Each
stage is its own `model_run`, and a tool takes the 3D asset id an earlier stage returned.

| Job                           | Member                   | Input that triggers it                  |
| ----------------------------- | ------------------------ | --------------------------------------- |
| One image to a textured mesh  | single-image generator   | `image`                                 |
| Several views to one mesh     | Multiview generator      | `frontImage` plus any named view slot   |
| Line drawing to a mesh        | Sketch                   | `image` and `prompt`, both required     |
| Mesh without texture          | generators, Sketch aside | `generateType: "Geometry"`              |
| PBR materials                 | every generator          | `enablePbr: true`                       |
| Flat albedo or lit texture    | current generation       | `bakeLighting` (off returns the albedo) |
| Lighter mesh, triangles/quads | Polygen                  | `file3d`, `faceLevel`, `polygonType`    |
| New UV layout                 | UV Unwrapping            | `file3d`                                |
| One mesh to separate parts    | Part                     | `mesh`                                  |
| New texture, geometry kept    | Texture Edit             | `file3d` plus `prompt` or `image`       |

Members rotate: read them off `recommend` and `model_schema_get`, never from memory. Connection and
the core loop: see the `scenario` skill; viewer, capture and engine import: the `scenario-3d` skill.
If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

## Quick reference

Names from the live schema, caps at authoring time:

| Member                        | Core input                      | Watch for                                                |
| ----------------------------- | ------------------------------- | -------------------------------------------------------- |
| Hy3D 3.6                      | `image`                         | `faceCount` 40,000 to 2,000,000, `faceStrictMode`        |
| Hy3D 3.6 (Multiview)          | `frontImage` + 7 optional slots | same, plus `aoStrength`                                  |
| Hy3D 3.1 Pro, and (Multiview) | same inputs                     | previous generation: no texture settings, no strict mode |
| Hy3D 3.0 Pro (Sketch)         | `image` + `prompt` (1,024)      | no `generateType`; the only generator with `polygonType` |
| Hy Polygen 1.5                | `file3d` (GLB or OBJ, 200 MB)   | three `faceLevel` values, no numeric target              |
| Tencent UV Unwrapping         | `file3d`                        | 30,000 faces at most, no setting                         |
| Hy3D Part                     | `mesh` (GLB)                    | automatic split; `postprocessingThreshold`, `seed`       |
| Tencent Texture Edit          | `file3d` (FBX)                  | 100,000 faces at most; `prompt` or `image`, never both   |

- The view slots are `frontImage`, `leftImage`, `rightImage`, `backImage`, `topImage`,
  `bottomImage`, `leftFrontImage`, `rightFrontImage`. Only the front is required.
- No generator has a `seed`. A second run is a new mesh, so a kept shape cannot be regenerated with
  other settings.
- `generateType` and `enablePbr` carry `cost_impact`. Price the exact payload with `dry_run`.
- A job returns several assets (a GLB, an OBJ, and texture maps as images at authoring time). Pick
  the GLB by `mimeType`, and read `properties.faceCount`, `hasUVs` and `materialCount` with
  `asset_get` before the next stage.

## The image is the only steering

With no prompt and no seed, the picture decides the mesh. Prepare it before any 3D run.

- One subject, whole, on a plain or removed background. Leftover background, smoke, flames,
  watermarks and held props can come back as solid geometry: edit them out first (`recommend` with
  `capability="img2img"`).
- Characters headed for a rig: T-pose or A-pose, fingers apart, short hair on the body image.
  Generate long hair, beards, weapons and garments as their own meshes, each from its own image.
- Thin open shapes (foliage, flags, wires) may close into a solid or vanish. Keep them out of the
  hero mesh or build them separately.
- Start with one image. Add views when the back or a side carries something the front cannot show:
  two or three views are usually enough, and more views are not more quality.
- Each view is its own file in its own slot, same subject, same pose. Cut a character sheet into
  separate images, never pass the sheet as one image. Missing views can be drawn from the front
  image with an image editing member first.
- Sketch reads a line drawing plus a required `prompt`. Put in the prompt what lines cannot show:
  the object, its materials and colors. Prompt wording for this member was untested at authoring
  time, so judge the first result before a batch.

## Face budget and texture settings

- `faceCount` starts at 40,000 on every generator. There is no low-poly mode: a game budget needs a
  second run in Polygen.
- The count is a target. A run asked for 500,000 faces returned about 430,000 at authoring time.
  `faceStrictMode` (current generation) asks for the exact count and is not guaranteed on every
  input. One run at the 40,000 floor with it on returned 39,285 faces.
- More faces is not always more detail: thin elements kept at the default budget can vanish at the
  ceiling (seen on the previous generation). Props and buildings between 50,000 and 400,000 faces
  with PBR, reduced downstream, are a reasonable start (check the first output).
- `generateType: "Geometry"` skips the texture. Use it to judge shape, to print, or when the mesh
  goes to Polygen next. The texture settings below then do nothing.
- `enablePbr` is off by default. With it on, check metallic under the destination's lighting: it can
  come back too high (seen on the previous generation).
- Current generation only: `textureResolution` (`2k`, `4k`, `8k`), `textureFormat`,
  `seamlessTexture` (fewer seams, less fine detail) and `bakeLighting`. Leave `bakeLighting` off for
  an engine, which lights the asset itself. Turn it on to keep the picture's own light.
- `aoStrength` (Multiview, current generation) bakes ambient occlusion into the texture and needs
  one view besides the front. Leave it unset for a de-lit base color.

## Mesh tools and the size chain

The tools have face ceilings below the generators' floor, so order matters: generate, reduce in
Polygen, unwrap, then texture.

- Polygen takes a GLB or OBJ from anywhere. `faceLevel` reads `high` for the least reduction and
  `low` for the most. `polygonType: "quadrilateral"` returns a triangle and quad mix, not pure
  quads.
- One Polygen run at `medium` returned about 17,000 faces from a mesh of 1.4 million, with no UVs
  and no material. A second run at `low` on a 389,890-face untextured dragon returned 21,349 faces
  (GLB, plus the same mesh as OBJ), no UVs, no material, and the same size with the X and Z axes
  swapped. It took about 21 minutes. Plan for a bare mesh: generate `Geometry` before it, texture
  after it.
- Polygen has no detail bake. The reduced mesh looks smoother than its source until normals are
  baked in a 3D application.
- UV Unwrapping refuses a mesh above 30,000 faces. Check `properties.faceCount` first.
- Part splits automatically: no prompt, no click, no choice of where the cuts go. Lower
  `postprocessingThreshold` for fewer, larger pieces, and fix a `seed` to repeat a split.
- Texture Edit repaints the whole texture from a `prompt` or one style `image`. It takes FBX only,
  and no family member was seen returning FBX: convert the mesh first. It has no mask and no part
  selection.

## When to pick this family, when to look elsewhere

Each job has two lanes. The purpose-built lane is the members above: fixed inputs, fixed output,
suited to volume and to a step in a Scenario workflow. The general-purpose lane is the 3D builder
members that take a mesh or images plus a written instruction. Call `recommend` with
`capability="img23d"` for generation, or `"3d23d"` for a mesh tool, with the job in `prompt`: its
order and prices move. When two candidates are close and the asset matters, run both on the same
image.

Hard limits that send a job elsewhere:

- text with no image (`txt23d`, or make the image first), a video input, more than eight views;
- under 40,000 faces in one run, an exact face count after reduction, or pure quads;
- a rig, an animation, a pose change;
- texturing a GLB from its own reference image, a masked or per-part texture edit, baked normals;
- parts cut where you choose, exact dimensions, a watertight guarantee for print.

## Worked example: prop concept to an unwrapped game mesh

1. `recommend` with `capability="img23d"` and the need (one concept image of a hard-surface prop,
   geometry first, game budget). Suppose it returns the current single-image generator. Stop and
   report on `no_match`; on `ask_user`, follow the `next_step`.
2. `model_schema_get` with that id. `upload_asset` the cleaned concept image.
3. `model_run` with `dry_run: true` and
   `parameters={"image": "asset_concept", "generateType": "Geometry", "faceCount": 100000}` for the
   estimate. Unattended, run only inside the task's budget, else report the price and stop. Run it
   with `wait=false`, then `jobs_wait` with the job id. On timeout, re-call with `pending_job_ids`,
   never a second `model_run`.
4. `asset_get` each returned id, keep the GLB, `asset_display` it. Check silhouette, thin parts and
   the back. If the form is wrong, change the image or add a view: there is no seed to reroll.
5. Reduce: find the Polygen member (`search` with `target="models"`, `query="polygen"`,
   `public=true`), `model_schema_get`, `dry_run`, then `model_run` with
   `parameters={"file3d": "<GLB asset id>", "faceLevel": "medium", "polygonType": "triangle"}`,
   `wait=false` then `jobs_wait`, same budget rule.
6. `asset_get` the reduced GLB. If `properties.faceCount` is above 30,000, rerun at `low`. If the
   shape broke, rerun at `high` and reduce elsewhere.
7. Unwrap: `model_run` on the UV Unwrapping member with `parameters={"file3d": "<reduced GLB id>"}`,
   same loop and budget rule. Confirm `hasUVs` on the result.
8. Texture: `recommend` with `capability="3d23d"` and "texture this mesh from its reference image".
   Unattended, stop after step 7 and report unless the task's budget covers the texture run.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- Count the assets of the job and pick the GLB by `mimeType` (the second asset was the OBJ); read
  `hasUVs` and `materialCount` on the GLB asset.
- One load of the GLB with `trimesh` and `pygltflib` (`uv run --with trimesh --with pygltflib`):
  triangles against `faceCount` (a request: 39,285 back at the 40,000 floor; about 430,000 for
  500,000 asked) and `len(gltf.images)` (a geometry-only run returned no UVs and no material).
- After Polygen or UV unwrapping, in the same load, compare triangles and bounding box with the
  input (389,890 in, 21,349 out; extents the same within 2 percent, X and Z swapped).

## Replaced members

| Old name                 | Run instead              |
| ------------------------ | ------------------------ |
| Hy3D 2.1                 | Hy3D 3.1 Pro             |
| Hy3D Pro 3.0             | Hy3D 3.1 Pro             |
| Hy3D 3.0 Pro (Multiview) | Hy3D 3.1 Pro (Multiview) |

A hit tagged `Deprecated` carries `deprecated:<successor id>`. Run the successor, and prefer the
current generation when `recommend` returns it.

## What you can control and keep consistent

- **The image and its views** (`image`; Multiview `frontImage` plus up to 7 named view slots): the
  pictures decide the shape, extra views the hidden sides instead of a guess; see "The image is the
  only steering".
- **Sketch plus prompt** (Sketch, `image` and `prompt`): the drawing fixes the shape, the prompt the
  materials and colors.
- **Face budget** (`faceCount`, `faceStrictMode` on the current generation; Polygen `faceLevel` and
  `polygonType`): one triangle target across a set of props; see "Face budget and texture settings".
- **Texture look** (`generateType`, `textureResolution`, `bakeLighting`, `seamlessTexture`,
  `aoStrength`): mesh only, texture size, flat or lit color, the same across assets.
- **Part split and retexture** (Part `postprocessingThreshold` and `seed`; Texture Edit `prompt` or
  `image`): fewer or more parts, a repeatable split, a new look on kept geometry.

## Related skills

- `scenario-rigging`: when the mesh must be rigged or animated, which no Hunyuan member does.
- `scenario-tripo`: when the start is text, or a face budget or quad topology is required.
- `scenario-sparc3d`: when a second image-to-3D lane is wanted for dense geometry; run both on the
  same image.
- `scenario-3d-builder`: when exact dimensions, named parts or a per-part edit of an uploaded mesh
  is needed.
- `scenario-3d`: for the viewer, captures and engine import.

## Common mistakes

- A prompt on a generator other than Sketch: there is no such field, the image is the brief.
- Sketch without `prompt`, or with a text prompt alone: both inputs are required.
- A `Geometry` run, then a `Normal` run to "add the texture": the second run builds another mesh.
- Texture settings or `enablePbr` on a mesh that goes to Polygen next: one run returned a bare mesh.
- `faceLevel: "high"` to get the lightest mesh: `high` keeps the most faces.
- UV Unwrapping straight on a generated mesh: the generators start at 40,000 faces, the tool stops
  at 30,000.
- A GLB or OBJ sent to Texture Edit: it takes FBX, and 100,000 faces at most.
- `prompt` and `image` together on Texture Edit: the schema allows one.
- `aoStrength` with the front view alone: it needs a second view.
- A whole character in one run when hands or the face matter: fingers fuse and faces drift from the
  reference. Generate the head and one hand alone, then assemble and mirror in a 3D application.
- Lettering and logos expected on the mesh: they rarely survive. Add them to the texture afterwards.
- All eight views filled by habit: views that disagree are followed only roughly.
