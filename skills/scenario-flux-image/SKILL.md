---
name: scenario-flux-image
description: "Use when generating or editing images with FLUX models on Scenario via MCP: text-to-image, instruction edits that keep the rest of the picture, combining up to 10 reference images, placing objects with bounding boxes, mask inpainting and outpainting, start-image redraws, control images, FLUX LoRAs, restyle, relight, text replacement, or choosing between members. Keywords: FLUX 3.1 Image, FLUX.3, FLUX.2 Dev, Klein, Kontext, FLUX.1 Fill, Schnell, Black Forest Labs, img2img, layout."
license: MIT
---

# Scenario FLUX Image

## Overview

FLUX image members on Scenario split by input. Together they generate from text, edit by
instruction, combine references, place objects by coordinates, fill a masked region, redraw a start
image, follow a control image, and run trained LoRAs. The field you fill decides the job, and each
field exists on some members only. Discover members with `search` and treat `model_schema_get` as
the contract.

Not covered here: FLUX video members (see `scenario-flux-video`), LoRA training, and upscaling.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic image work: the
`scenario-image` skill; a same-input test against another family: `scenario-model-comparison`. If a
sibling skill named here is missing from your available skills, load it with `skill_get` (Scenario
MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install); unattended,
proceed from tool schemas and flag the gap.

## Quick reference

Jobs by the input that triggers them (member names and caps at authoring time):

| Job                             | Input that triggers it                     | Members                                          |
| ------------------------------- | ------------------------------------------ | ------------------------------------------------ |
| Generate from text              | `prompt` alone                             | all but the Edit members, Kontext, and Pro Fill  |
| Generate with a set layout      | `boundingBoxes`                            | 3.1 Image, 3.1 Image Fast                        |
| Edit by instruction             | `referenceImages` plus the change          | every member with `referenceImages`              |
| Combine or restage references   | several `referenceImages`, named by number | every member with `referenceImages`              |
| Add an object at a set position | `referenceImages` plus `boundingBoxes`     | 3.1 Image Edit, 3.1 Image Fast Edit              |
| Fill a masked region            | `image` plus `mask`                        | FLUX.1 Pro Fill                                  |
| Redraw a start image            | `image` plus `strength`                    | FLUX.1 Dev, Schnell, Krea Dev (`promptStrength`) |
| Follow pose, depth, or edges    | `controlImage` plus `controlModality`      | FLUX.1 Dev                                       |
| Apply a trained LoRA            | `loras` or `modelId`                       | FLUX.1 Dev, Schnell, FLUX.2 Dev, Klein, Kontext  |
| Research the subject on the web | `webSearch`                                | FLUX.3 Image                                     |

Member contracts:

| Members                        | References         | Sizing                                  | Per run                        |
| ------------------------------ | ------------------ | --------------------------------------- | ------------------------------ |
| 3.1 Image, 3.1 Image Fast      | none               | `aspectRatio`, `resolution` 1k, 2k, 4k  | 1 output, no seed              |
| 3.1 Image Edit, Fast Edit      | 1 to 10, required  | same; `auto` follows image 1            | 1 output, no seed              |
| FLUX.3 Image (previous)        | 0 to 10            | adds 768sq, 1.5k, and 9:21              | 1 output, no seed              |
| FLUX.2 Dev                     | 0 to 5             | `width`, `height`, 128 to 2048, step 16 | up to 4, seed, steps, guidance |
| FLUX.2 Klein 4B, 9B, and Bases | 0 to 5             | same                                    | same                           |
| FLUX.1 Pro Fill                | `image` and `mask` | follows the input                       | 1 output, seed                 |
| Kontext (previous)             | 1 to 10, required  | `aspectRatio`; `auto` keeps the input   | up to 4, no seed, `quality`    |
| FLUX.1 Dev, Schnell (previous) | one start `image`  | `width`, `height`                       | up to 4, seed, steps           |
| FLUX.1 Krea Dev (previous)     | one start `image`  | `aspectRatio`, `megapixels` 1 or 0.25   | up to 4, seed, steps           |

- No member takes a negative prompt or returns a transparent background.
- `referenceImages` is one field for the image to edit and for the images to draw from. The prompt
  decides which is which.
- On the 3.1 Edit members each reference needs 256 px per side, and images above 4 megapixels are
  scaled down.
- LoRA types do not cross lines. Each host lists its accepted `model_types` in the schema. FLUX.1
  LoRAs and compositions on FLUX.1 Dev and Schnell, FLUX.2 Dev LoRAs on FLUX.2 Dev, Klein LoRAs per
  size (4B or 9B, shared between a distilled member and its Base), one Kontext LoRA on Kontext.
- Schnell ignores `guidance`. Krea Dev ignores `aspectRatio` once an `image` is set.

## Pick the member, then climb from draft to final

Start new work on the 3.1 members: the Image pair for text, the Edit pair when a picture goes in.
Leave them only for an input they lack:

- **A mask**: FLUX.1 Pro Fill, the only member with one.
- **A seed, steps, several outputs per run, or pixel sizing**: FLUX.2 Dev or Klein.
- **A trained LoRA**: the host whose `model_types` list its type.
- **A control image**: FLUX.1 Dev.
- **Web research before generating**: FLUX.3 Image.

The ladder, cheapest first:

1. Explore on the Fast member at `resolution: "1k"`. On the 3.x members one run is one image, and a
   rerun is the only way to get another take.
2. Move the approved prompt to the standard member, at 2k when faces or hands are small in frame.
3. Go to 4k only for the keeper: `resolution` is a cost input and 4k runs take longer.
4. On the LoRA hosts, draft on a distilled Klein member (4 steps by default), then run the approved
   prompt on its Base (28 steps by default) with the same LoRA.

`dry_run` the exact payload at every rung: tier, steps, and output count move the price.

## Prompt the edit and name every reference

The prompt guidance in this section and the next comes from practitioner reports on this family. It
was not yet run on Scenario at authoring time: check the first output before a batch.

- Write the change, then what must stay, in one sentence: "Change the steel facade to concrete while
  maintaining the same building and photo style." Anything unlisted is open to change.
- Open with an action verb (change, replace, remove, add) and describe the change, not the finished
  picture.
- Give each image one job by its number: "the man from image 1, on the beach from image 2, wearing
  the jacket from image 3." Numbers follow the order of the array.
- Restrict a reference when it could leak: "use image 2 only as a clothing reference."
- Replace text with both strings in quotes, then "while maintaining the same font style."
- Restyle by the medium's visible traits ("pencil sketch with graphite lines, cross hatching,
  visible paper texture"), not its label alone. Then lock composition, pose, and facial features.
- For a background swap, lock position, scale, pose, camera angle, and framing in words.
- For text in a generated image, quote every word and state where each line sits.
- Short prompts underperform on the 3.x members. Expand them with `enablePromptExpansion` on the 3.1
  members, `promptUpsampling` on Pro Fill, or `prompt_spark` elsewhere.

A chain of edits holds up on the FLUX.3 edit members: make one change per run and pass each output
back as the input. If an element starts to move, name it in the keep clause.

## Boxes place, the mask confines

`boundingBoxes` takes up to 32 boxes. Each has a `description` (500 characters), four edges as 0 to
1 fractions from the top-left, and an optional `label`. The prompt calls a box by `<label>`.

- On the Image pair a box places one object of the picture. On the Edit pair a box adds one new
  object to the picture.
- A box is guidance, not a mask. Nothing in the schema protects the pixels outside it, so keep the
  preservation clause.
- Leave `enablePromptExpansion` off (its default) when boxes or numbered images carry the layout.
  Practitioners report the rewritten prompt dropping box and reference names.

Pro Fill is the only member that refills one region:

- `image` and `mask` must have the same dimensions. White is refilled, black is kept.
- The prompt describes only what fills the white area. Paint the mask a little larger than the
  object.
- To outpaint, pad the image to the new canvas and mask the padding white. This route is inferred
  from the catalog text and was untested at authoring time.

## When to pick this family, when to look elsewhere

FLUX holds both lanes. The 3.x members are general-purpose: one prompt and optional references for
most generation and editing. Pro Fill, the LoRA hosts, and the control image on FLUX.1 Dev are
purpose-built: a fixed input for a fixed job, suited to volume and pipeline steps.

Run `recommend` with `txt2img` or `img2img` and the user's own words before committing. A member too
new to be measured is missing from its answer, not judged weak. When two picks are close and the
output matters, run one same-input test (`scenario-model-comparison`).

Hard limits that send the request elsewhere (run `recommend` with the capability named):

- A transparent background or alpha output: `img2img` for a cutout, `txt2img` for native alpha.
- An edit that must return every untouched pixel identical: composite the edit back over the source.
- A file larger than 4k on the 3.x members or 2048 px per side on the others: upscale afterwards
  (`img2img`).
- Seamless tiles, exact object counts, and four-view turnarounds failed or slipped on a previous
  member at authoring time. Test on a current member before a batch relies on them.

## Worked example: add an object at a set position

A room photo needs a floor lamp at the left wall, with everything else kept.

1. `recommend` with `capability="img2img"` and the user's request as `prompt`. Continue here when a
   FLUX member is among the picks or the user asked for FLUX. Stop and report on `no_match`.
2. `model_schema_get` on the Fast Edit member, e.g. `model_bfl-flux-3-1-image-fast-editing` (a live
   hit at authoring time: re-discover each session with `search`). Confirm `boundingBoxes`, the
   `referenceImages` bounds, and the `resolution` values.
3. `upload_asset` the room photo (see the `scenario` skill) for its asset id.
4. `model_run` with `dry_run=true` and
   `parameters={"prompt": "Add <lamp> to image 1, lit, casting a warm pool of light on the floor. Keep the room, the furniture, the camera angle, the framing and the daylight exactly as in image 1.", "referenceImages": ["asset_x"], "boundingBoxes": [{"label": "lamp", "description": "a tall brass floor lamp with a cream linen shade", "xMin": 0.05, "yMin": 0.2, "xMax": 0.25, "yMax": 0.95}], "resolution": "1k"}`.
   Unattended, run only inside a budget or count the task states. Otherwise report the price and
   stop.
5. Run the same call with `wait=false` (unattended, only inside the stated budget), then `jobs_wait`
   on the job id. On timeout, call it again with `pending_job_ids`, never a second `model_run`.
6. `asset_display` the result beside the source. Check the lamp sits in the box, then check the
   sofa, the windows, and the framing.
7. If the room moved, rerun once: these members have no seed, so a rerun is a new take. If it moves
   again, name the drifting element in the keep clause.
8. `model_schema_get` on the standard Edit member, then send it the approved payload at
   `resolution: "2k"`, with `dry_run` first and the same budget rule. Run it and `jobs_wait` as in
   step 5, then `asset_download` the final.

## Replaced members

| Old member in a request                           | Use instead  |
| ------------------------------------------------- | ------------ |
| FLUX 1.1 Pro, FLUX 1.1 Pro Ultra                  | FLUX.3 Image |
| FLUX 2 Pro, FLUX 2 Max, FLUX 2 Flex, FLUX 2 Turbo | FLUX.3 Image |

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- Read width and height with `asset_get`: the output follows the input ratio and the size tier
  (1248x832 and 1360x768 came back at `1k` at authoring time), so a size is a request.
- Numbered references: one look that each appears in the result and a held object is in the hand
  named.
- Box edit: one look inside the box for the object asked and outside it for the layout kept; tone
  outside can drift (one room came back slightly warmer at authoring time).

## What you can control and keep consistent

- **Numbered references** (`referenceImages`: up to 10 on the 3.1 Edit pair, FLUX.3 and Kontext, 5
  on FLUX.2 Dev and Klein): one job per image carries a character, product or place into each scene.
- **Bounding boxes** (`boundingBoxes`, 3.1 members): up to 32 objects at set positions repeat a
  layout; guidance, not a mask.
- **Mask** (`image`, `mask`, Pro Fill only): only the white area is repainted.
- **Control image** (`controlImage`, `controlModality`, `controlStrength`, FLUX.1 Dev): copies
  edges, depth or pose.
- **Trained LoRAs** (`loras`, `lorasScale` or `modelId`, on the hosts listed above): hold a trained
  look or character across a series.
- **Redraw strength** (`strength`, `promptStrength` on Krea Dev): how far a redraw moves from its
  start image.

## Related skills

- `scenario-segmentation`: when the result needs a transparent background or a cutout of one object.
- `scenario-gpt-image`: when the picture needs exact in-image text or a mask-guided edit from
  another family.
- `scenario-gemini-image`: when masked inpainting or multi-image fusion should be tried in a second
  family.
- `scenario-image-editing`: for upscaling past a member's size limit.
- `scenario-image`: for what all image families share.

## Common mistakes

- **Sending an edit without its image**: on the members where `referenceImages` is optional, the run
  silently becomes text to image. Check the array before judging the result.
- **Passing one reference as a bare string**: the field is an array even for one image, and a bare
  value is ignored.
- **Treating a box as a mask**: pixels outside can change. Use Pro Fill to confine the change to one
  region.
- **Carrying fields across members**: `seed`, `numOutputs`, `width`, and `height` do not exist on
  the 3.x members. `resolution`, `boundingBoxes`, and `webSearch` do not exist on the others.
- **Running a LoRA on the wrong host**: the type must appear in that member's `model_types`.
- **Dropping the keep list**: an unlisted accessory disappeared in a new pose on a previous member.
  List accessories, face, hair, and background by name.
- **Asking for a grid on the wrong canvas**: spell out rows, columns, and order, and pick an
  `aspectRatio` that fits the grid.
- **Expecting a new camera angle or a turnaround from one image**: side and back views drift.
  Reword, rerun, or supply a posed reference.
- **Rewriting before rerunning**: multi-reference results swing from run to run. Rerun first.
- **Going straight to 4k**: an edit at the top tier was reported to alter untouched areas. Approve
  one tier lower first.
