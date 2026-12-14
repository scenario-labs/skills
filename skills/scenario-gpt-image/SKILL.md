---
name: scenario-gpt-image
description: "Use when generating or editing images with OpenAI's GPT Image models on Scenario via MCP: text-to-image, instruction edits from reference images, alpha-mask inpainting, markup edits, combining or restyling references, character and product sheets, exact in-image text, transparent cutouts, animated GIF or SVG, pixel sizing to 4K, quality tiers, input fidelity, or Flare versus Sunburst. Keywords: GPT Image 2.6, 2.5, 2, 1.5, OpenAI, DALL-E, gpt-image, ChatGPT image, txt2img, img2img."
license: MIT
---

# Scenario GPT Image

## Overview

GPT Image is OpenAI's image family on Scenario. Every member generates and edits through one
`prompt`: `referenceImages` carry the image to edit or the images to build from, and the inputs you
add decide the job. Two lines are in use, Flare and Sunburst, each in a current generation (2.6 at
authoring time) and a previous one (2.5), plus GPT Image 1.5, unlisted and reachable by id. Discover
members with `search` and treat `model_schema_get` as the contract: the two lines share one schema
per generation.

Connection and the core loop: see the `scenario` skill in this repo. Model-agnostic image work: the
`scenario-image` skill. Blocked prompts: the `scenario-moderation` skill. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap.

## Quick reference

Shared at authoring time: `prompt` (required, cap 32000 characters), `referenceImages` (an array
even for one), `numOutputs` (1 to 10 takes of one prompt, never a set of distinct images),
`quality`, `background` (`auto`, `opaque`, `transparent`). No member takes a seed.

| Contract        | Current Flare and Sunburst             | Previous Flare and Sunburst | GPT Image 1.5                      |
| --------------- | -------------------------------------- | --------------------------- | ---------------------------------- |
| References      | up to 10                               | up to 16                    | up to 10                           |
| Sizing          | `width`, `height`, 16 to 3840 px       | same                        | `aspectRatio`: auto, 1:1, 3:2, 2:3 |
| `mask`          | yes                                    | yes                         | no                                 |
| `markup`        | yes                                    | no                          | no                                 |
| `outputFormat`  | png, webp, jpeg, gif, svg              | no field                    | no field                           |
| `quality`       | auto, low, medium, high, xhigh, max    | same                        | low, medium, high (default high)   |
| Planning        | `complexity`: unset, low, medium, high | no field                    | no field                           |
| Source fidelity | prompt wording                         | prompt wording              | `inputFidelity`: high or low       |

The input combination picks the job:

| Job                         | Inputs that trigger it                                                    |
| --------------------------- | ------------------------------------------------------------------------- |
| Generate                    | `prompt` alone                                                            |
| Edit by instruction         | one reference, prompt "change only X" plus a keep list                    |
| Local edit (inpaint)        | reference plus `mask` (PNG alpha, sized to the first reference)           |
| Point-and-say edit          | reference plus `markup` (current generation; never with `mask`)           |
| Combine                     | several references, each given a role by index in the prompt              |
| Restyle, or new subject     | source plus style image with both roles named, or a style image alone     |
| New angle, relight, recolor | reference plus the camera, light, or hex color to apply                   |
| Extend or reframe           | reference plus new `width` and `height`, "extend the background"          |
| Cutout                      | reference plus `background: "transparent"`, subject named in the prompt   |
| Sheets and grids            | prompt (plus reference) stating count, rows, columns, and view order      |
| Looping GIF                 | `outputFormat: "gif"`, optional `frameCount` (2 to 16), `frameDurationMs` |
| SVG                         | `outputFormat: "svg"`, prompt only, one image per run, `svgModel`         |

Flare against Sunburst cannot be read off the schema. OpenAI describes Flare as the small, fast
model and Sunburst as the base model with higher image quality. Draft composition on Flare and
finish on Sunburst when texture, dense copy, or geometry matters. When the output matters, run both
on the same input: in one run Sunburst swapped a letter for an icon where Flare spelled the copy
correctly.

Start on the current generation. The previous one is for 11 to 16 references. GPT Image 1.5 is for
`inputFidelity: "low"`, which reworks a reference instead of reproducing it (only the first five
references keep the higher fidelity), and for 3:2 or 2:3 output without pixel math.

| Replaced member                 | Use instead   |
| ------------------------------- | ------------- |
| GPT Image 2                     | current Flare |
| GPT-Image 1 (Low, Medium, High) | current Flare |

## Settings ladder

`quality` moves the price more than size does, and the same tier word does not price the same across
members. Explore at `low` on a small canvas, use `medium` for everyday finals, and `high` for sheets
and small text. Use `xhigh` or `max` only when `high` left a named requirement unmet; practitioners
report oversharpened skin and eyes at the top tiers (untested on Scenario at authoring time: check
the first output). `referenceImages`, `numOutputs`, `quality`, sizing, `outputFormat`, and
`svgModel` carry `cost_impact`, so `dry_run=true` again after touching any; never quote a price from
memory. `complexity` plans the image before drawing and does not change the cost: raise it for dense
text or busy scenes.

Set `width` and `height` on every run: a ratio asked in the prompt is not a size. The schema checks
only the 16-pixel step, and `dry_run` prices any request, so hold to OpenAI's grid yourself:

- each side a multiple of 16, long edge at most 3840;
- aspect between 1:3 and 3:1;
- total pixels between 655,360 and 8,294,400, above 2560 by 1440 experimental.

Off-grid requests succeed at another size with no error: at authoring time 1000 square came back 992
square, and 3840 square came back 2880 square on Sunburst while Flare refused it. Common picks: 1024
square (fastest), 1536 by 1024, 1024 by 1536, 3840 by 2160 for 4K, 2560 by 1088 for a true 21:9.

An edit source wider than 3:1 comes back padded with white bands, not cropped. Read `width` and
`height` from `asset_get` after every run. When the file must keep its exact canvas, crop the bands
off or route the edit to a member that keeps the source size (see the `scenario-ideogram` skill).
Match the canvas to the layout: a row of four views squeezed on a square and held on 16:9.

## Prompting and references

Write natural sentences, not tag lists, in this order: purpose or format, subject and action,
camera, light and color, texture, exact text, constraints. Naming the use (ad, UI mock, key art)
sets the polish level. Replace quality adjectives with camera facts (lens, angle, light direction).
For people, describe framing, gaze, and what the hands do. State lighting, colors, and fonts, or
layouts fall back to a generic look.

Never add characters, brands, slogans, or placement the request did not imply. Past roughly seven
distinct requirements some quietly drop: build a clean base, then one targeted change per edit.
Exact counts, positions, and layout boxes held on the current Sunburst at `low`; say that the boxes
themselves are not drawn. Prompts naming public figures are declined: describe an archetype. Complex
prompts can run about two minutes, so wait through `jobs_wait`.

References carry no role field, so the prompt assigns one per index and says what not to take:
"image 1 is the room to keep, image 2 is the style only, none of its content". Unassigned references
blur together. A reference given for style or mood makes the run a generation, not an edit.

- Build a sheet first (front, side, back, face close-up, flat gray ground, flat light) and attach it
  to every later still. Lighting and clutter in a reference carry into the output.
- Start each still from the original references, not an earlier output. Chained edits drift and
  build a grain pattern; keep a chain to about three passes.
- A 3D render or blockout passed as reference needs "layout and camera only" wording, or the result
  is a recolored render. Guide shapes are read literally: box guides returned square rocks.
- Sheets fix identity and style, not dimensions: views in one image are not consistent enough to
  measure from.

Edits repaint the whole frame. Name the one change, then enumerate what stays (floor, walls,
lighting, camera, face, pose, label), and repeat that list on every iteration. Prompt-only edits
landed every change and still moved pixels across the scene. When a region must stay
pixel-identical, use a `mask`, then composite the original back outside it:

- The mask is read through its alpha channel only: transparent pixels are edited, opaque pixels
  kept. RGB white or black without alpha is ignored, so convert a white-on-black mask's white region
  to transparent and export without flattening.
- Draw it tight to the pixels that change: a mask over a whole object redrew the object. The mask is
  guidance, not a hard edge.

With `markup`, refer to the mark in the prompt ("the chair in the red circle"). To place an asset in
an area, draw the area on a copy of the photo and pass it as `markup` (same aspect ratio), with the
photo and the asset as `referenceImages`, and ask to place the asset there and remove the marks. One
Sunburst run landed a poster about 3 percent off, box removed and room kept.

Text: quote the exact copy and spell tricky words letter by letter. Brief each element's zone, its
size against the others, weight and case, and what stays empty. Say the copy appears once, and add
"no other text, plain letters, no icon in place of a letter". Proofread at full size. Small type
slips first: set fine print, legal lines, real logos, and diagram arrows in a compositing step.

Cutouts: `background: "transparent"` returns real alpha. Ask for a crisp silhouette, fine edges and
label text preserved, no halo. For many props, ask for one sheet with wide gaps on a transparent
ground and cut it apart in code. Keep PNG or WebP and the alpha channel through every hop, previews
and downloads included. On the previous generation alpha peaked at 254, never 255, so a check for
fully opaque pixels misreads the subject. Its edge colors showed a halo once alpha was dropped
(JPEG, black compositing), clean on white or a checkerboard: inspect hair, glass, and shadows.

Animated GIF, SVG, and scannable QR codes: read [references/gif-svg-qr.md](references/gif-svg-qr.md)
before the first run. GIF output is scaled to about 1 megapixel, whatever size you ask.

## When to pick this family, when to look elsewhere

Pick it for instruction edits, multi-reference composition, sheets, layout-exact scenes, short exact
text, and concept images for image-to-3D. Most image jobs also have a purpose-built lane. Look there
for upscaling or denoising, background removal on busy or semi-transparent subjects, tracing or
layer splitting, seamless tiles and PBR maps, and seeded reproducible output.

Decide live: call `recommend` with `capability` (`txt2img` or `img2img`) and the user's own words.
It orders both lanes on measured data and names the purpose-built pick; a member too new to be
measured is not a weak one. When two candidates are close, run one same-input test at the lowest
tier.

## Worked example: change a product photo's setting, label intact

1. `recommend` with `capability="img2img"` and the user's request; on `no_match`, stop and report.
   To run this family, `search` with `target="models"`, `query="gpt image"`, `public=true`, and read
   names, not order: a new member sits low while its usage is young. Pick the current Flare and
   Sunburst, e.g. `model_openai-gpt-image-2-6-flare` and `model_openai-gpt-image-2-6-sunburst` (live
   hits at authoring time: re-discover each session).
2. `model_schema_get` on the Flare id: reference cap, `quality` values, sizing bounds, defaults.
3. `upload_asset` the product photo (see the `scenario` skill) to get `asset_x`.
4. `model_run` on Flare with `dry_run=true` and
   `parameters={"prompt": "Product photograph for a web banner. Change only the setting of image 1: the bottle now stands on a wet slate ledge at dusk, soft light from the left. Keep the bottle, its shape, cap, label text, label colors, and camera angle exactly as in image 1. No other objects, no added text.", "referenceImages": ["asset_x"], "width": 1536, "height": 1024, "quality": "low", "numOutputs": 3}`.
   Read `creativeUnitsCost`. Unattended, run only inside a budget or count the task states;
   otherwise report the price and stop.
5. Run it with `wait=false`, then `jobs_wait` on the job id, re-called with `pending_job_ids` on
   timeout. Never send a second `model_run` for the same take.
6. `asset_display` the drafts and compare the label with the source at full size.
7. Final: `model_schema_get` on the Sunburst id, then the same prompt and the original `asset_x`
   (not a draft) on it, `quality: "high"`, `numOutputs: 1`, `dry_run=true` first, same budget rule.
   Run it and `jobs_wait` as in step 5. If the label still drifts, rerun with a `mask` whose
   transparent area is the background only, then composite the original bottle back.
   `asset_download` saves the file.

## What you can control and keep consistent

- **Reference images by index** (`referenceImages`, up to 10 on the current generation, 16 on the
  previous): give each a role in the prompt; one sheet attached to every still holds a character or
  product.
- **Mask or markup** (`mask`; `markup` on the current generation only): say where the edit goes
  while the rest is kept.
- **Counts and positions** (`prompt`, held on the current Sunburst): exact counts and placements.
- **Exact size** (`width`, `height`): one canvas for every image of a set (GIF excepted).
- **Transparent background** (`background`): cutouts with real alpha, the same on every prop.

## Related skills

- `scenario-ideogram`: when a poster, logo or package is built around exact in-image text, or an
  edit must keep the source canvas.
- `scenario-recraft`: when an existing image must be traced into SVG.
- `scenario-luma-image`: when a finished image must be split into transparent layers.
- `scenario-image-editing`: when upscaling, denoising or color work comes next.
- `scenario-textures`: when the need is seamless tiles or PBR maps.

## Common mistakes

- Editing the last output again and again: drift and grain build up. Restart from the original with
  one prompt that describes the final state.
- "Keep everything else": unnamed neighbors (contact shadow, wall, label line) change. Enumerate the
  keep list.
- Carrying parameters across members: `markup`, `outputFormat`, and `complexity` exist on the
  current generation only, `aspectRatio` and `inputFidelity` on 1.5 only, and the reference cap
  differs. A `quality` value a member lacks is a 400 even on a dry run. Read each schema.
- Sending `mask` or `markup` without `referenceImages`, or one reference as a bare value: pass an
  array.
- A white-on-black mask without alpha: it is ignored. Make the edit region transparent.
- Naming a brand, a real logo, or a reference that shows one: the run is refused. Describe the
  style, use a plain "logo area", and overlay the real mark afterwards.
- Leaving a clock, a map, or a dense diagram unverified: clocks default to 10:10, and labels can
  look right while being wrong.
- Raising `quality` to fix a prompt problem: fix the wording at `low` first.
- Trusting the requested size: off the grid, past 3:1, or as a GIF above about 1 MP, the job
  succeeds at another size. Check `asset_get`.
- Leaving `inputFidelity` at its high default on 1.5 when you wanted a reinterpretation: set it to
  low and `dry_run` again.
- Shipping a cutout unchecked: confirm the file has an alpha channel with transparent pixels.
