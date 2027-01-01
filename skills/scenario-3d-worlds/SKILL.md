---
name: scenario-3d-worlds
description: "Use when generating explorable 3D worlds, environments or Gaussian splat scenes on Scenario via MCP: text-to-world, image-to-world, a 360 panorama or skybox to splat, photos or a video walkthrough of a place to splat, or one object photo to splat. Keywords: Sperid Labs Mundus Pro, Dev, Dev Fast, World Labs Marble 1.1 and 1.1 Plus, Hunyuan World, HY World, TripoSplat, skybox-to-splat, multiview-to-splat, gaussian splatting, 3DGS, sog, spz, world generation, VR."
license: MIT
---

# Scenario 3D Worlds

## Overview

These models build explorable environments as 3D Gaussian splats, not polygon meshes: volumetric
scenes to look and move through in real time, with no UVs or topology to edit. The families: Sperid
Labs Mundus in three tiers, World Labs Marble in two, Hunyuan's HY World pipeline, and TripoSplat
for single objects. Discover them with `search` and treat `model_schema_get` as the contract; HY
World members carried a geo restriction tag at authoring time, so hits differ by team and region.

Connection and the core loop: see the `scenario` skill; polygon meshes, rigging, and the 3D viewer:
the `scenario-3d` skill; skybox-only work with no splat stage: the `scenario-skyboxes` skill. If a
sibling skill named here is missing from your available skills, load it with `skill_get` (Scenario
MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install); unattended,
proceed from tool schemas and flag the gap.

## Quick reference

Pick the member by what you already have (input names and caps from the live schemas, at authoring
time):

| You have                       | Member                  | Inputs                                     |
| ------------------------------ | ----------------------- | ------------------------------------------ |
| A text idea                    | Mundus Dev              | `prompt`                                   |
| 1 to 4 images of one place     | Mundus Dev              | `referenceImages`, optional `prompt`       |
| 5 to 10 images, seen in place  | Mundus Pro              | `referenceImages`, optional `prompt`       |
| A 360 panorama, viewer moves   | Mundus Dev              | `panorama` and a `prompt` saying its scene |
| A 360 panorama, seen in place  | Mundus Pro              | `panorama` alone, no `prompt`              |
| A world plus a 4K or 8K skybox | Mundus Pro              | `prompt` or `referenceImages`, `width`     |
| An idea to try fast            | Mundus Dev Fast         | same three starts as Dev                   |
| A walkthrough video            | Marble or HY Multi-view | `video`                                    |
| Many overlapping photos        | HY Multi-view to Splat  | `images`, 2 to 64                          |
| A fixed splat count, or `.spz` | Marble                  | `images` or `prompt`, `splatResolution`    |
| One photo of an object         | TripoSplat              | `image`; background removal is automatic   |

A user who names a family gets that family. TripoSplat wants one clean object and every other member
wants a scene: aiming either at the other's subject is the main failure mode.

## Mundus: pick the tier by how far the viewer moves

- **Mundus Dev** steps through the scene and fills in what the starting point cannot see. Use it
  whenever the viewer moves. `maxCameraMoves` (1 to 8, default 8) sets how much it completes: fewer
  is faster and less complete.
- **Dev does not complete everything.** The back of an object standing free in the room can stay
  missing: a stone basin did in two runs out of two at 8 moves, and asking for a complete basin in
  the prompt did not help. Look behind the main object before delivery. If it is broken, keep the
  viewer in front of it or cover it with a mesh (`scenario-3d`), and say so.
- **Mundus Dev Fast** builds only what the starting point sees. Use it to test an idea, or for a
  view that turns in place.
- **Mundus Pro** is the quality tier for the view from the start. It takes the most images and
  returns the largest panorama. Its schema has no control for completing hidden areas: when the
  viewer walks, choose Dev. `width` 8192 is the 4096 panorama upscaled.

Rules the three share, and where they differ:

- The first reference image is the view straight ahead. Send images of ONE place.
- `referenceImages` and `panorama` are mutually exclusive.
- With `panorama`, Dev requires a `prompt` that says what it shows, Dev Fast accepts one, and Pro
  must get none.
- A panorama is equirectangular, twice as wide as high. Dev and Dev Fast take 2048 to 8192 px wide.
- Text and image runs also return the 360 panorama they built from. A panorama run may return the
  splat alone. Tell the assets apart with `asset_get`, never by position or count.
- `seed` on Dev and Dev Fast repeats a world only with `enablePromptExpansion: false`: left unset, a
  text-only prompt is rewritten on every run. With `panorama`, neither field is used. Pro has
  neither.
- `outputFormat` on Dev and Dev Fast: `sog` (default, compressed for the web) or `ply`. Pro has no
  such field and returns SOG with the PLY as the original file.
- The scene is static, with no collision mesh: an engine needs its own floor and walls to walk on.
- Name neutral daylight in a text prompt unless a color cast is wanted: amber or green light tinted
  whole scenes in authoring-time runs.

## Marble: draft on 1.1, upgrade on 1.1 Plus

Marble 1.1 and 1.1 Plus (higher fidelity, grows larger worlds when the scene allows) take identical
inputs, and the same inputs with the same `seed` reproduce the same world on both. Draft on 1.1,
then rerun the identical parameters on Plus, after a `dry_run` on both for the price gap. The older
1.0 Draft is marked deprecated in favor of 1.1. `images` takes one entry or 2 to 8 photos of one
scene and excludes `video`; a single 360 image needs `isPano: true`. `splatResolution` picks the
stored density (`100k`, `500k`, `full`); `disableRecaption: true` stops Marble rewriting your
prompt. Marble splats also export to triangle or collider mesh, the reason to choose it when the
scene needs collision.

## The HY World pipeline runs long

Image to Skybox is an image model, not a 3D one: it expands one photo of a place into a 2:1
equirectangular panorama (`backend` trades `full` fidelity against `qwen` speed and cost). Its
output asset id goes to Skybox to Splat as `panorama`. There, the three trajectory toggles
(`applyNavTraj`, `applyUpRoute`, `applyReconIteration`, default true) drive cost and time;
`maxSteps` sharpens marginally and materially moves neither. The splat stage ran close to an hour at
median at authoring time: keep re-calling `jobs_wait` with `pending_job_ids`; a timeout is not a
failure and never justifies a second `model_run`. Multi-view to Splat is the opposite, fast and
cheap: best when the camera moved through a static scene with parallax.

## Worked example: a room to move through, drafted cheaply

1. `search` with `target="models"`, `query="mundus"`, `public=true`. The tiers appear side by side,
   e.g. `model_sperid-labs-mundus-dev-fast` and `model_sperid-labs-mundus-dev` (live hits at
   authoring time: re-discover each session).
2. `model_schema_get` on both ids: fields, caps and defaults before anything else.
3. Draft: `model_run` on Dev Fast with `dry_run=true`, then for real, and
   `parameters={"prompt": "Interior of a round mountain observatory in the morning, clear neutral daylight through the open dome slit. A white and brass telescope on a stone pier in the center, curved oak shelves, a chalkboard, an iron spiral stair, slate floor.", "enablePromptExpansion": false, "seed": 1234}`.
   For a concept image, `upload_asset` it first (see the `scenario` skill) and pass its id in
   `referenceImages`, an array even for one image.
4. `asset_display` the panorama and the splat. Fix the prompt and repeat on Dev Fast until the
   layout is right. With no draft left in the budget, run Dev from the original prompt or images
   instead of completing a bad panorama.
5. Complete that same place: `model_run` on Dev with `dry_run=true`, then `wait=false`, and
   `parameters={"panorama": "asset_x", "prompt": "a round mountain observatory with a white and brass telescope, oak shelves, a chalkboard and an iron spiral stair"}`,
   where `asset_x` is the approved draft's panorama. Rerunning the text prompt on Dev instead builds
   a different place.
6. `jobs_wait` with the job id, re-called with `pending_job_ids` on timeout.
7. `asset_display` the splat and move through it, then `asset_download`.

Where `asset_display` returns only a link, set `outputFormat: "ply"` in step 5 before running it,
then render that file locally from several places, one of them behind the main object. With no way
to render it, report the splat as not checked.

Unattended, run steps 3 and 5 only inside the budget or count the task states; otherwise report the
`dry_run` prices and stop.

## Common mistakes

- Choosing Mundus Pro for a world the viewer walks through because its name sounds best: Dev is the
  tier that fills in hidden areas.
- Sending a panorama to Mundus Dev without a prompt, or to Pro with one.
- Judging a splat by its panorama or from the starting point: both can look clean while the far side
  of an object has gaps.
- Passing `images` and `video` together: mutually exclusive on Marble and Multi-view to Splat.
- A single equirectangular input without `isPano: true`: Marble reads it as a flat photo.
- Changing or omitting `seed` between the draft and the upgrade tier: a different world comes back.
- Feeding TripoSplat a scene, or a world model a lone object.
- Treating a `jobs_wait` timeout on Skybox to Splat as a failure: the job is still running.
- Adjusting `maxSteps` to buy quality or cut cost: the trajectory toggles move cost, `maxSteps`
  barely moves sharpness.
- Expecting UVs or editable topology from a splat: for polygon assets, use the mesh generators in
  `scenario-3d`.
