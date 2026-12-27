---
name: scenario-gemini-image
description: "Use when generating or editing images with Google's Gemini image models (Nano Banana) on Scenario via MCP: text-to-image, instruction edits, masked inpainting, multi-image fusion, identity or style from references, transparent PNG, stills from video, Search grounding, upscale to 8K, object cutouts, layer split, SVG, depth or normal maps, or choosing a member. Keywords: Nano Banana 3, Nano Banana 2.1, Nano Banana Pro, Gemini 3.0 Pro, Gemini 3.1 Lite, txt2img, img2img, inpaint."
license: MIT
---

# Scenario Gemini Image

## Overview

Gemini, Google's image family on Scenario (the Nano Banana line), is five generators and five
single-purpose tools. Every generator both creates and edits through one required `prompt`: an edit
is an instruction against the images in `referenceImages`, and the newest generator adds a `mask`.
Discover members with `search` (`target="models"`, `query="nano banana"`, then `query="gemini"`: one
query may miss some), skip hits tagged `Deprecated` (their `deprecated:` tag names the successor),
and treat `model_schema_get` as the contract.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic image work: the
`scenario-image` skill. Gemini video belongs to the `scenario-gemini-omni` skill; Gemini speech
models are the audio domain. If a sibling skill named here is missing from your available skills,
load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

The job follows from the inputs (names from the live schema):

| Job                                               | Inputs that trigger it                             | Where                                |
| ------------------------------------------------- | -------------------------------------------------- | ------------------------------------ |
| Generate                                          | `prompt`                                           | every generator                      |
| Edit, restyle, relight, add, remove, replace text | image to edit in `referenceImages` + instruction   | every generator                      |
| Combine images; carry identity, product, or style | 2 to 14 `referenceImages`, roles assigned by order | every generator                      |
| Masked edit                                       | one reference + `mask` (white edits, black keeps)  | Nano Banana 3                        |
| Transparent PNG; exact pixel size                 | `background: "transparent"`; `width` + `height`    | Nano Banana 3                        |
| New still from a clip (thumbnail, poster frame)   | `video` + `videoFps`, no `referenceImages`         | Nano Banana 3, 2.1, Gemini 3.1 Flash |

Generators at authoring time (per-member facts move, so read the schema):

| Member           | `resolution`              | `aspectRatio`         | `thinkingLevel`            | Web grounding                       |
| ---------------- | ------------------------- | --------------------- | -------------------------- | ----------------------------------- |
| Nano Banana 3    | `1K` to `8K`, default 1K  | `8:1` through `1:8`   | MINIMAL, MEDIUM, HIGH      | `useGoogleSearch`, `useImageSearch` |
| Nano Banana 2.1  | `1K` to `4K`, default 1K  | `8:1` through `1:8`   | MINIMAL, MEDIUM, HIGH      | `useGoogleSearch`                   |
| Gemini 3.1 Flash | `512` to `4K`, default 1K | `21:9` through `9:16` | MINIMAL, LOW, MEDIUM, HIGH | `useGoogleSearch`                   |
| Gemini 3.0 Pro   | `1K` to `4K`, default 2K  | `21:9` through `9:16` | no field                   | `useGoogleSearch`                   |
| Gemini 3.1 Lite  | no field                  | `21:9` through `9:16` | MINIMAL, HIGH              | none                                |

Nano Banana 3 is the newest line and the only member with `mask`, `background`, `width` and
`height`, `systemInstruction` (a standing style rule), and `outputFormat`. `width` and `height` go
together, between 512x512 and 2048x2048 in area, and override `resolution` and `aspectRatio`. Nano
Banana 2.1 is the previous generation: the same contract without those fields, never the default.
Gemini 3.1 Flash (Nano Banana 2) is older still and the only one with a `512` tier. A request for
"Nano Banana Pro" means Gemini 3.0 Pro.

Shared fields: `referenceImages` (up to 14, an array even for one: a bare value is ignored),
`numOutputs` (1 to 4 separate takes, not a matched set), `aspectRatio` (default `auto`; pin it when
a placement demands one), and a prompt cap near 250000 characters. `video` (one clip, about 15 MB,
sampled at `videoFps`, default 1 fps at authoring time) and `referenceImages` are mutually
exclusive. No seed, negative-prompt, or reference-strength field exists: reruns give variations, and
the prompt decides what each reference governs.

The five tools take their source in `referenceImages`. Upscale has no `prompt`; on Segment, Layer
Decomposition, and Dense Perception it only adds side instructions:

| Tool                | Inputs                                                                | Returns                                                               |
| ------------------- | --------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Upscale             | 1 to 14 images, `resolution` 2K, 4K, 8K                               | each image enlarged, same order; 8K wants inputs near 1500 px or more |
| Segment             | one image, `objects` (up to 16 names) or a `markedImage`, `placement` | one transparent PNG per object, `original` or `centered`              |
| Layer Decomposition | one image, `numLayers` 3 to 6 or `layers` descriptions, back to front | aligned layers, background first                                      |
| SVG Layering        | `prompt`, optional references                                         | a vector graphic; works far better from a finished flat picture       |
| Dense Perception    | one image, `perceptionTask`, `target` for instance masks              | metric depth, surface normals, or instance masks, one per run         |

Read [references/nano-banana-3.md](references/nano-banana-3.md) before a vector, cutouts, a layer
split, pixel art, a tileable texture, or a restyle. Segment cuts visible pixels unless the prompt
asks it to recreate the hidden parts. Depth maps come back shaded red (near) to violet (far), not
grayscale: convert before using one as a control image.

Replaced member, for old ids only: Gemini 2.5 Flash image editing, now Nano Banana 3.

## Write instructions, not tags

Describe subject, action, setting, style, light, and camera in plain sentences, in that order. Runs
are stateless: every run carries its own references and its full instruction.

- **Edits.** Name the object and the change in one sentence, then list what must survive: "change
  the couch to green; keep the pillows, the framing, and the lighting exactly as they are". Name
  each accessory to keep: "keep everything else" alone dropped one on an earlier member. Say "camera
  left", never "her left".
- **References.** Assign roles by position ("image 1 is the character's face, image 2 the outfit,
  image 3 the background style"); unassigned references blur together. Lock identity in words: the
  features stay while pose, light, or scene change. With a reference attached, write only what
  changes. References are read literally: attach a prop as its own image, and describe a new
  background or the reference's returns. To correct one frame, pass that frame alone: a character
  sheet added as a second reference came back as the sheet.
- **Text.** Quote in-image copy exactly and say where each block sits ("the title reads 'LUMEN', top
  third"); unquoted wording is treated as a theme. When one word keeps mangling, pass the keeper in
  `referenceImages` and spell the word letter by letter ("spelled L, U, M, E, N"), changing nothing
  else.
- **Layouts.** Sheets and grids need a wide canvas and the layout spelled out (views in order, rows
  and columns).

**A QR code that scans** (seen in one run each, Nano Banana 3, `1K`, `1:1`). From the prompt alone
("white poster, large black QR code encoding https://example.com/hello, quiet border, text 'Scan
me'") the output decoded to exactly that URL. With a real QR PNG made by a QR library in
`referenceImages` and "place it exactly as given, unaltered, centered and large, quiet border kept"
it decoded too. Check by decoding the output, one line:
`python3 -c "import cv2;print(cv2.QRCodeDetector().detectAndDecode(cv2.imread('out.png'))[0])"`;
before calling a miss, retry at other scales (0.25 to 3x) with a white border added. Stability
across takes was not measured.

**A film poster from reference sheets** (one run, Nano Banana 3, `2:3`): four sheets (two
characters, a location, a prop) cited as image 1 to 4, a quoted title and tagline. All four matched
by eye, each text appeared once, and the look came out warmer than the flat sheets.

Held on Nano Banana 3 in single runs on Scenario at authoring time: a storyboard grid from one
image, one numbered panel re-rendered at full size, a pasted style block reused across subjects, a
lighting-only reference, and one element isolated in place with `background: "transparent"`.

## Edits redraw the whole image

An instruction edit regenerates every pixel, so small unasked changes appear and pile up over a
chain. On Scenario, on a member since replaced, a face had moved after nine stacked edits.

- Batch planned changes into one prompt on the original instead of stacking runs.
- When a chain stalls, restart from the last approved image with only the failed edit.
- Run chains at `2K`; raise `resolution` on the final only.
- When the rest must hold, use `mask` on Nano Banana 3: one reference, white over the region, and a
  prompt describing only what goes there. `aspectRatio` is ignored, and a larger source comes back
  with its long side at 2048 px: to keep its size, paste the edited area back onto the original.
- Marks drawn on a copy of the image (a circle, an arrow) can place an edit when the prompt refers
  to them and asks for their removal. No field declares the marks, so check that none remain.

## Draft cheap, finish once

At authoring time one image priced 7 CU on Lite, 8 at `1K` and 12 at `2K` on Nano Banana 3, and 24
at `2K` on Pro. Lite returned in under half the time of Gemini 3.1 Flash. Draft on Lite, or at `1K`
with `thinkingLevel: "MINIMAL"`, with `numOutputs` 2 to 4 to pick a take. Finish once on the member
chosen for the job at `2K`; keep `4K` for print or sheets that will be cropped, and `8K` for images
seen from a distance. Pro prices `1K` and `2K` alike, so a `1K` draft there saves nothing. Keep
`thinkingLevel` at its `HIGH` default for dense layouts and text. Upscale only the keepers.
`dry_run=true` the exact payload on each member before a batch, and again after touching any field
marked `cost_impact`.

## When to pick this family, when to look elsewhere

Hard limits: 14 references, 4 takes per run, no seed, no reference weight, no style-only slot. Exact
counts and positions miss often, and pixel art lands on a finer grid than asked.

Most jobs have two lanes. The purpose-built lane is a tool with a fixed output (Segment for cutouts,
Layer Decomposition for a full stack, Upscale for size). The general lane is a generator steered by
prompt (`background: "transparent"`, one isolate edit per element, a re-render at higher
`resolution`). Neither wins by default. Call `recommend` with the capability (`txt2img`, `img2img`,
`video2img`), the user's own words as `prompt`, a `priority`, and any required input name in
`features` (for example `mask`); it ranks every eligible family live. A member missing from the
ranking may be too new to be measured: read that as unknown. When two lanes are close and the output
matters, run the same input once through each. Unattended, only inside the task's budget or count;
otherwise report both prices. For motion or repeatable seeds, run `recommend` with that need.

## Worked example: product restyle, drafted then finished

1. `search` with `target="models"`, `query="nano banana"`, `public=true`, then `query="gemini"` for
   Lite. Draft on Lite, e.g. `model_google-gemini-3-1-flash-lite-image`, finish on Nano Banana 3,
   e.g. `model_google-gemini-nano-banana-3` (live hits at authoring time: re-discover each session).
   If neither shows up, stop and report.
2. `model_schema_get` on both: Lite has no `resolution`.
3. `upload_asset` the product photo and the mood reference (see the `scenario` skill).
4. `model_run` on Lite with `dry_run=true` and
   `parameters={"prompt": "Image 1 is the product: keep its shape, label text, and colors exactly. Image 2 sets the mood only: take its warm palette and soft shadows, none of its objects. Place the product on a marble counter in natural window light, camera at counter height. No added text, no other products.", "referenceImages": ["asset_a", "asset_b"], "aspectRatio": "4:5", "thinkingLevel": "MINIMAL", "numOutputs": 3}`
   for the estimate. Unattended, run only inside the task's budget; otherwise report the price and
   stop. Repeat with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
5. `asset_display` the three takes. If the label drifted, fix the sentence that governs it and rerun
   the draft; do not stack a correction on the output.
6. `model_run` on the finishing member with the locked prompt and references, `"resolution": "2K"`,
   `"numOutputs": 1`, and no `thinkingLevel`: `dry_run=true` first, then the run and `jobs_wait`.
7. `asset_display` the final, compare label and shape with the source photo, then `asset_download`.

## Check the result

Use what the job returns, then one look at the file; check deeper only where the brief depends on
it.

- Read width and height with `asset_get` against the ratio asked; count assets against `numOutputs`.
- Put the result next to the source: the object keeps its shape, colors and parts, and from a style
  image only the palette and mood carried over, not an object.
- Drawn-mark edit: the new object sits inside the marked spot and every mark is gone (the circle and
  a second red line both went); the rest matches by eye.
- Printed text: crop and read it back at full size, only when the brief depends on the text; a label
  cannot be judged without one in the source.

## What you can control and keep consistent

- **Reference images by role** (`referenceImages`, up to 14, every generator): the prompt gives each
  image a job (face, outfit, product, style), so one character or product holds across shots; see
  "Write instructions, not tags".
- **Standing style rule** (`systemInstruction`, Nano Banana 3): one style held across every image of
  a set.
- **Mask** (`mask`, Nano Banana 3): only the white area changes, the rest of a reference stays put;
  see "Edits redraw the whole image".
- **Exact size** (`width` and `height`, Nano Banana 3; `aspectRatio` elsewhere): every asset of a
  placement at one pixel size or ratio.
- **Tool outputs** (Segment `objects` or `markedImage` and `placement`; Layer Decomposition
  `numLayers` or `layers`; Dense Perception `perceptionTask` and `target`): which objects, how many
  layers, which map.

## Common mistakes

- Splitting a flat image into editable layers by hand when one element is needed. Nano Banana 3 did
  this job in two runs, where a purpose-built layer splitter did not (cropped layers, base still
  holding elements): poster as `referenceImages`, `background: "transparent"`, `resolution: "1K"`
  and a prompt to keep only the sun, same position and size, returned the sun alone, 1248x831 RGBA,
  within 1 percent of the original. One run per element.
- Carrying fields across members: `resolution` fails on Lite, `thinkingLevel` on Pro, `video` on
  both, and the Nano Banana 3 fields everywhere else.
- Passing `video` and `referenceImages` together: they are mutually exclusive. Expect `video` to
  return a new still drawn from the clip, not an exact frame.
- Expecting a matched set from `numOutputs`: the takes are independent; ask for a sheet or a grid in
  one image when panels must agree.
- Keyword-tag prompts: comma lists underperform; write the sentence you would give a designer.
- Cropping a grid cell for downstream use: cells are small and soft; re-render the cell by number
  with the grid attached, then check it, since it is a new generation.
- Asking Layer Decomposition for fewer than 3 layers: the stack starts at 3. Use Segment, which also
  returns a filled background plate when `objects` names "the background".
- Enabling the grounding switches for stylistic work: they raise cost and help only on factual,
  real-world subjects, and their output still needs a fact check.
