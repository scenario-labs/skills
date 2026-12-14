---
name: scenario-mai-image
description: "Use when generating or editing images with Microsoft MAI Image models on Scenario via MCP: text-to-image with legible in-image text, posters, packaging, stickers on a transparent background, or instruction edits from one to five images: text swaps, recolor, add or remove objects, restyle, compose characters into a scene, edit from marks drawn on the image, storyboard grids. Keywords: MAI Image 2.7, 2.7 Flash, 2.7 Edit, Flash Edit, 2.5 Pro, Microsoft, txt2img, img2img, typography."
license: MIT
---

# Scenario MAI Image

## Overview

MAI Image, Microsoft's image family on Scenario, splits into text-to-image members and edit members.
The generators take a prompt and nothing else. The edit members take one to five images plus an
instruction, and that one input covers editing a picture, composing several pictures into one, and
generating a new image from references. The family trait is in-image text: headlines, labels and
taglines written from the prompt. Discover members with `search` and treat `model_schema_get` as the
contract.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic image work: the
`scenario-image` skill; tool models for upscale, cutout and effects: the `scenario-image-editing`
skill. If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

## Quick reference

Members at authoring time (names from the live schema): MAI Image 2.7 and 2.7 Flash generate, 2.7
Edit and 2.7 Flash Edit edit. Flash is the lighter tier and shares its sibling's schema exactly.

| Job                                 | Member       | Inputs that trigger it                                     |
| ----------------------------------- | ------------ | ---------------------------------------------------------- |
| Image from text, with in-image copy | generators   | `prompt`                                                   |
| Sticker, icon or cutout from text   | generators   | `prompt` + `background: "transparent"`                     |
| Edit one image by instruction       | edit members | `referenceImages` with one image + `prompt`                |
| Compose or generate from references | edit members | `referenceImages` with 2 to 5 images, roles named in order |
| Edit from marks drawn on the image  | edit members | the marked image + a prompt that says what the marks mean  |
| Detail pass at a higher resolution  | edit members | one image + `imageSize` preset + `resolution: "2K"`        |

Shared contract:

- `prompt`: required, up to 5,000 characters.
- `imageSize`: seven presets (`square_hd`, `portrait_4_3`, `landscape_4_3`, `portrait_3_2`,
  `landscape_3_2`, `portrait_16_9`, `landscape_16_9`). The generators default to `square_hd`. The
  edit members default to empty, which keeps a size close to the input.
- `resolution`: `1K` (about 1 megapixel) or `2K` (about 4 megapixels, costs more).
- `background`: `opaque` or `transparent`.
- `referenceImages` (edit members only): required, an array even for one image, 1 to 5 images, 30 MB
  each.
- One image per run. No seed, no mask, no negative prompt, no width or height.

A previous Pro pair (MAI Image 2.5 Pro and 2.5 Pro Edit) is unlisted and still answers by id. Its
contract differs: `aspectRatio` with an `auto` value, `numOutputs` 1 to 4, no `resolution`, no
transparent background, and the Pro Edit source goes in `image` as a single file. Pro Edit is the
costlier of that pair. Start new work on the current line and re-read the schema before porting a
payload between the two.

## Prompting: prose, quoted copy

Write sentences, not tag lists: subject, composition, materials, lighting, mood, then the text the
image must carry. Wrap exact copy in quotes and give each text block a role, a style and a place
("the headline 'GAME DAY' in bold condensed type across the top third"). Unquoted or vague copy
comes back paraphrased or mangled. Group small text blocks: many of them compete. Text rendering was
tuned for English at authoring time. Proofread every string in the result before a batch.

Layout requests hold when the canvas matches them. Pick the `imageSize` that fits the layout (a row
of four full-body views wants a wide preset, a 3 by 2 grid of portraits wants `landscape_3_2`) and
spell the layout out: how many cells, how many rows, in which order. Camera wording is read: a
prompt naming a camera body, a 35mm focal length and f/1.4 returned a shallow depth of field in one
run at authoring time.

There is no seed, so a rerun is a new image. Keep the asset you approved and edit it forward.

## Editing and composing from references

The schema gives the images no roles, so the prompt assigns them by order: "image 1 is the layout
sketch, image 2 is the face to keep". For an edit, say what stays, then the one change, with the
exact element and its new state ("change only the sofa to mustard yellow"). Chain passes for several
changes: edits held identity across passes at authoring time.

Techniques tested on the standard edit member at authoring time, one run each:

- **Marks on the image.** Draw a circle, an arrow or a labeled doodle on the picture, then ask to
  add the object there and remove the marks. The object landed at the mark and the rest stayed
  unchanged.
- **Attribute change through a description.** Send the image with a JSON description of the scene in
  which one value changed. Only that attribute changed.
- **Layout from a sketch.** A rough sketch plus a face photo produced a 16:9 thumbnail that followed
  the sketch, kept the likeness and rendered the quoted title.
- **Staging from a labeled sketch.** A sketch with a name on each side plus one image per character
  placed each character on its side and removed the labels.
- **Look from stills.** Three stills with a prompt asking for their look and palette only returned a
  new subject in that look. No style is saved: send the stills on each run.
- **Lighting from a diagram.** A top-view lighting diagram plus a face photo lit the portrait as
  drawn, without showing the diagram.
- **Storyboard grid.** One character image plus a four-panel text breakdown returned a numbered 2 by
  2 board with the same character in each panel.
- **Technical map.** A color texture plus an instruction for a roughness map returned a grayscale
  map with the same layout. Only roughness was tried.

Flash Edit shares the schema; confirm each technique on it with one run before a batch.

## Sizing, resolution and transparency

On the edit members `resolution: "2K"` applies only when `imageSize` is set. With `imageSize` empty
the output stays near 1 megapixel whatever `resolution` says. For a larger edit, set the preset
closest to the source shape and `2K`. A detail pass works the same way: the approved image as the
only reference, a prompt asking for more detail with subject, position and lighting unchanged, a
preset and `2K`.

`background: "transparent"` is a setting on all four current members. On a generator it returns a
PNG with alpha. Cutting out a supplied image through an edit member is listed among its uses and was
untested at authoring time: check the alpha channel on one run first.

`referenceImages`, `imageSize` and `resolution` carry `cost_impact` on the edit members, so
`dry_run` again after changing any of them.

## When to pick this family, when to look elsewhere

Pick it for images that carry copy, for instruction edits and for compositions from a few
references. It is a general-purpose family. Most jobs have a second lane, a purpose-built tool
model, often lighter and with a fixed output. Hard limits that decide:

- more than five references, or a file above 30 MB;
- a mask, a seed for repeatable output, or several candidates in one run;
- output above 2K, or a ratio outside the seven presets (no ultrawide);
- placement to the pixel: an asset placed in a marked box came back beside the box and larger.

For background removal, upscaling past 2K, vector output or a masked inpaint, run `recommend` with
capability `img2img` and the user's own words, and read which lane it returns. For a plain
generation, `recommend` with `txt2img` orders this family against the others on live figures. When
two picks are close and the output matters, run one same-input test on each.

## Worked example: stage two characters from a sketch, then a 2K pass

1. `search` with `target="models"`, `query="mai image"`, `public=true`. Keep the standard edit hit,
   e.g. `model_microsoft-mai-image-2-7-edit` (a live hit at authoring time: re-discover each
   session).
2. `model_schema_get` on it: confirm `referenceImages` bounds, `imageSize` values and defaults.
3. `upload_asset` the sketch and the two character images (see the `scenario` skill).
4. `model_run` with that `model_id`, `dry_run=true` and
   `parameters={"referenceImages": ["asset_sketch", "asset_man", "asset_woman"], "prompt": "Image 1 is a layout sketch, image 2 is the old man, image 3 is the woman. A warm bakery interior at morning. Place the man on the left and the woman on the right as the sketch shows, keep both designs unchanged, and remove the sketch lines and labels.", "imageSize": "landscape_16_9", "resolution": "1K"}`.
   Read the cost. Unattended, run only inside the task's budget; otherwise report the price and
   stop. Then run it with `wait=false`.
5. `jobs_wait` on the returned job id, re-called with `pending_job_ids` on timeout, never a second
   `model_run`. On `no_match`, stop and report. `asset_display` the result and check positions,
   designs and leftover marks.
6. Detail pass: `model_run` with
   `parameters={"referenceImages": ["asset_approved"], "prompt": "Same image with more fine detail. Keep the characters, their positions and the lighting unchanged.", "imageSize": "landscape_16_9", "resolution": "2K"}`,
   `dry_run=true` first, same budget rule, then run it with `wait=false`, `jobs_wait` and
   `asset_display`.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- Open the PNG with PIL: size (1024x1024 and 2048x2048 came back), mode `RGBA`, the corner alpha (0)
  and the mean alpha.
- Edit: put the result next to the source for shape, parts and position.
- Read the lettering back, only when text was asked: each quoted string spelled exactly and no other
  text (HELLO and a script line both did).
- Flatten the PNG once over a gray or magenta backdrop for a halo, only when the brief depends on
  clean edges. Glass stays see-through by design and a faint shadow can remain.

## Replaced members

| Old name           | Use instead        |
| ------------------ | ------------------ |
| MAI Image 2.5      | MAI Image 2.7      |
| MAI Image 2.5 Edit | MAI Image 2.7 Edit |

## What you can control and keep consistent

- **Reference images by order** (`referenceImages`, 1 to 5, edit members): the prompt names each
  image's role ("image 1 is the sketch, image 2 the face"), so a character, face or look carries
  into a new image; see "Editing and composing from references".
- **Marks or a sketch** (drawn on a reference, explained in `prompt`, standard Edit member): a
  circle, doodle, layout or lighting diagram decides where and how.
- **Quoted copy and layout** (in `prompt`): exact strings, their place, and cell counts for sheets
  and grids.
- **Size preset and resolution** (`imageSize`, `resolution`): one shape and pixel tier across a set;
  `2K` on edits only with a preset; see "Sizing, resolution and transparency".
- **Transparent background** (`background`): cutouts with alpha for a sticker or icon series.

## Related skills

- `scenario-gemini-image`: when an edit needs a mask or an exact pixel size, or the output must go
  past 2K.
- `scenario-muse-image`: when a ratio wider than the seven presets, such as 21:9, is needed.
- `scenario-phota`: when several candidates per run are wanted for a photo of a person.
- `scenario-image-editing`: when the result needs upscaling past 2K or expanding to another ratio.
- `scenario-image`: for what image families share.

## Common mistakes

- Sending `resolution: "2K"` on an edit with `imageSize` empty: the output stays near 1 megapixel.
- Passing one reference as a bare value: `referenceImages` is an array, and a bare value is ignored.
- Porting a payload to the previous Pro pair: it uses `aspectRatio` and `numOutputs`, and Pro Edit
  takes `image`, a single file.
- Leaving references without roles: name each by its order in the prompt.
- Expecting an exact box: placement from a marked area is approximate. Composite afterwards when the
  position must be exact.
- Trusting unasked detail: one thumbnail came back with an invented product label. Proofread, and
  describe unbranded items as blank.
- Asking for a pose change with "keep everything else": on the replaced generation a character
  gained a second mechanical arm. List the accessories that must stay, then retest.
- Asking for night from a daylight photo in one line: on the replaced generation the window stayed
  bright. Name every light source that must change.
- Leaving in-image copy unquoted: quote it, then proofread it.
- Rerunning to get the same picture: no seed exists.
- Stacking several changes in one edit instruction: one change per pass, then chain.
- Sending `aspectRatio`, width or height to the current line: sizing is the `imageSize` presets.
- Shipping a 1K output to print: set `2K` or upscale (the `scenario-image-editing` skill).
