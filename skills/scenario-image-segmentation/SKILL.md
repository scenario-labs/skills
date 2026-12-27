---
name: scenario-image-segmentation
description: "Use when an image must be cut apart on Scenario via MCP: a mask of a named, boxed or clicked object, an alpha cutout or transparent PNG, background removal, one PNG per object, splitting a flat picture or poster into transparent layers, or turning alpha into a black and white mask. Keywords: segment, SAM 3.1, mask, matte, cutout, RMBG, remove background, layerize, layers, inpainting mask, Nano Banana Segment."
license: MIT
---

# Scenario Image Segmentation

## Overview

Segmenting turns one image into pieces: a mask, a cutout with alpha, or a stack of layers. No single
member does it all. Pick from what the user can point at (nothing, a name, a box, a click, a rough
mask) and what they need back.

Find members with `recommend` (`capability="img2img"` plus the user's own words), or with `search`
when the member is known by name ("sam", "layerize"). Read `model_schema_get` as the contract. Names
and caps below are from live schemas at authoring time.

Connection and the core loop: see the `scenario` skill. Grading, upscaling or expanding a finished
cutout: `scenario-image-editing`. If a sibling skill named here is missing from your available
skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

| Need                                  | Member                           |
| ------------------------------------- | -------------------------------- |
| Mask of a chosen object               | SAM 3.1 Image                    |
| Cutout of a chosen object, own pixels | SAM 3.1 Image, `applyMask: true` |
| One clean PNG per named object        | Nano Banana 3 Segment            |
| Cutout of the main subject            | a background remover             |
| Mask of the main subject              | Pixelcut `alpha`, 851 Labs `map` |
| Transparent layers                    | a layerize member                |
| Alpha or brightness to a mask         | Scenario Image to Mask           |
| Color map of every object             | Nano Banana 3 Dense Perception   |
| Boxes from a name, as JSON            | Florence-2 Grounding             |

## Choose by what the user gives

- **A name** ("the red car"): SAM 3.1 Image `imagePromptingText`, a noun phrase of at most 120
  characters, never a sentence. Nano Banana 3 Segment takes `objects`, up to 16 names, and returns
  one transparent PNG per name, in order.
- **A box**: `imagePromptingBoxes`, up to 10 rows of `xMin`, `yMin`, `xMax`, `yMax`, `label`. Set
  all four bounds, in source pixels. Label 1 means "find things like this box", so it can return
  lookalikes: a box on one armchair returned three masks, that armchair second, beside another chair
  and the sofa. Pick the mask that overlaps the box, never the first. Label 0 is a negative example.
- **A click**: `imageTrackingPoints`, up to 10 rows of `x`, `y`, `label`. Points take the exact
  region under them and never search for lookalikes. Label 0 excludes a spot. Omit text and boxes
  when you send points.
- **A rough mask**: `imageTrackingMask` plus corrective points.
- **A circle or arrow on a copy**: Nano Banana 3 Segment `markedImage`, for crowded scenes. The
  original still goes in `referenceImages`.
- **Nothing**: a background remover picks the subject itself and takes no prompt.

## SAM or Segment

SAM 3.1 Image selects pixels. With `applyMask` false it returns binary masks, with true the source
with the mask as alpha. At authoring time one run with a text and a box returned two masks, box
first, each a 1-bit PNG at the source size.

Nano Banana 3 Segment is a generator. It redraws the object on a canvas set by `resolution` (1K to
8K, priced). `placement` `original` keeps each object where it sat, `centered` crops with even
margins. Use it for a clean asset, SAM when the pixels must match the source.

## Background removers

They differ by a few settings:

- **Bria RMBG 3.0**: `preserveAlpha` keeps or recomputes transparency already in the file.
- **851 Labs**: `threshold` (0 for soft edges such as hair), `reverse`, `backgroundType` (`map`
  returns the mask).
- **Photoroom**: `backgroundColor`, `shadowMode`, `hdBackgroundRemoval` for 2K and larger,
  `keepExistingTransparency`.
- **Pixelcut**: `outputFormat` `rgba` or `alpha` (the mask alone).
- **Ideogram, Birefnet, FeyNobg**: nothing that changes the cut.

## Layers

Each member returns transparent PNGs, some with an opaque base or background beside them. The number
you can ask for differs, and so does the price:

| Member                            | Count                                    | Steering                              |
| --------------------------------- | ---------------------------------------- | ------------------------------------- |
| Seedream 5.5 Layerize             | `maxImages` 3 to 100, base included      | `prompt`, `textRecognition`           |
| Luma Uni-1 Layerize               | none, one price per resolution           | `prompt`, 500 characters              |
| Qwen Image Layered                | `numLayers` 2 to 8                       | `description` is a caption only       |
| Nano Banana 3 Layer Decomposition | `numLayers` 3 to 6, or `layers`          | `layers` described from back to front |
| Image to Layers                   | `maxLayers` 1 to 10, plus the background | `separationInstruction`, required     |
| Ideogram 4.6 Layerize             | none, flat price                         | `prompt`, `editableText` for SVG text |
| Ideogram V3 Layerize Text         | none                                     | only text becomes layers              |

- Seedream bills the full `maxImages`, even when fewer come back.
- `textRecognition` works best with no prompt and a high `maxImages`.
- For a stack that realigns on the source, use Ideogram 4.6 Layerize with `resolution: "source"`,
  which keeps the exact size. The other schemas do not promise position: check before promising it.
- At authoring time Seedream 5.5 Layerize failed on a flat poster that Nano Banana 3 Segment split,
  one element per run. Try one image before a batch.

## Maps and conversions

- Dense Perception defaults to depth. Set `perceptionTask` to `instance_segmentation`. `target`
  names one kind of object; empty means every object.
- Image to Mask detects nothing. It converts `file` into a mask. `sourceChannel` is `auto`, `alpha`
  or `luminance`, `threshold` (0 to 255) gives pure black and white, `invert` flips the result.
- SAM masks are white on the object. Inpainting members disagree on polarity: read the target
  field's description, then `invert` when needed.
- Boxes, points, `objects` and `referenceImages` are arrays, even for one value.

## Worked example: a mask of one object, ready for inpainting

1. `search` with `target="models"`, `query="sam image"`, `public=true`, e.g.
   `model_meta-sam-3-1-image` (a live hit at authoring time: re-discover each session). No hit: stop
   and report.
2. `model_schema_get` with that id: the text cap, the box and point rows, `applyMask`.
3. `upload_asset` the picture (see the `scenario` skill).
4. `model_run` with `dry_run=true` and
   `parameters={"image": "asset_x", "imagePromptingText": "red armchair", "applyMask": false, "seed": 7}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
5. Run it with `wait=false`, then `jobs_wait` on the job id, re-called with `pending_job_ids` on
   timeout, never a second `model_run`.
6. `asset_display` every mask returned. Two armchairs give two masks: keep the right one, or rerun
   with one point on the armchair instead of the text, under the same budget rule.
7. `asset_download` the mask with `format="png"` and check its size against the source.
8. Read what the inpainting member's mask field expects. Some, GPT Image among them, read
   transparency and ignore black and white: this mask does not fit them without a conversion outside
   this skill. Otherwise compare the polarity, and flip it if needed with Image to Mask
   (`{"file": "asset_mask", "sourceChannel": "luminance", "invert": true}`), found with `search` and
   run through the same steps.

## Check the result

- `asset_display` hides transparency. Download the file and read its alpha channel: a real cutout
  has pixels at 0.
- Compare mask and source sizes before passing both to another member.

## What you can control and keep consistent

- **Selection**: a name, a box, a click or a rough mask decides the object.
- **Edge**: 851 Labs `threshold` holds one softness across a product set.
- **Backdrop**: Photoroom `backgroundColor` and `shadowMode` give a set the same ground.
- **Repeat**: `seed` on SAM and Qwen Image Layered.

## Common mistakes

- Prompting a background remover: none reads text. Name the object to SAM or Segment instead.
- Asking Image to Mask to find an object: it only converts what is already there.
- Sending a sentence to SAM: use a noun phrase.
- Using Segment when the pixels must match the source: it redraws them.
- Exporting a cutout as JPG: the alpha is lost.
