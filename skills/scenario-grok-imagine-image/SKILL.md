---
name: scenario-grok-imagine-image
description: "Use when generating or editing images with Grok Imagine models on Scenario via MCP: text-to-image, image-to-image instruction edits (add, remove, replace, relight, restyle, repose, swap text), combining up to five reference images, posters, packaging, or ads with exact in-image text, character sheets, ratios up to 20:9 and 9:20, quality and resolution tiers, or batches of takes. Keywords: Grok Imagine Image 2.0, Image Quality, xAI, Aurora, Grok, txt2img, img2img, typography, 2K."
license: MIT
---

# Scenario Grok Imagine Images

## Overview

Grok Imagine, xAI's image family on Scenario, generates and edits with the same member. An empty
`referenceImages` makes the run text-to-image; a filled one turns `prompt` into an edit instruction.
Discover members with `search` (`query="grok imagine image"`), skip hits tagged `Deprecated`, and
treat `model_schema_get` as the contract. The Grok Imagine video members belong to the
`scenario-grok-imagine-video` skill.

Connection and the core loop: see the `scenario` skill; model-agnostic image work: the
`scenario-image` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

The job follows from the inputs:

| Job                                                             | Inputs that trigger it                                   |
| --------------------------------------------------------------- | -------------------------------------------------------- |
| Generate: still, poster with copy, sheet, tile, video frame     | `prompt`, `aspectRatio`                                  |
| Edit: add, remove, replace, relight, restyle, repose, swap text | one image in `referenceImages` + an instruction          |
| Reuse a character or a style in a new image                     | one reference + a prompt saying what to take from it     |
| Combine several images                                          | two or more `referenceImages`, a role stated for each    |
| Takes to pick from                                              | `numOutputs` (independent variations, not a matched set) |

Members at authoring time (caps are per member, read the live schema):

| Member                   | `referenceImages` | `quality`                         | `aspectRatio` default |
| ------------------------ | ----------------- | --------------------------------- | --------------------- |
| 2.0 (current)            | up to 5           | `low`, `medium` (default), `auto` | `auto`                |
| Image Quality (previous) | up to 3           | no field                          | `1:1`                 |

Start on the current member; the previous one answers by id and is never the default. Both share the
rest: `prompt` up to 10000 characters, `numOutputs` 1 to 10, `resolution` at `1k` or `2k` (default
`2k`), and 15 ratios from `5:2` to `9:20` plus `auto`, phone-screen shapes included. No seed, mask,
negative prompt, pixel size, or transparent background field exists in the family. Size is ratio
times resolution tier, and `aspectRatio` decides what is in frame, not only the crop.
`quality: "auto"` is billed as medium, and no tier above medium exists.

Replaced members, for old ids only:

| Old member             | Use instead        |
| ---------------------- | ------------------ |
| Grok Imagine Image     | the current member |
| Grok Imagine Image Pro | the current member |

## Write the copy and the frame, not a vibe

Write a short natural-language brief in this order: subject, action or place, light, style or
medium, mood. Keep it to 30 to 80 words and plain sentences, not JSON or tag lists.

- **Name what must be in frame.** A short prompt leaves pose, setting, and look to the model. Give
  the subject an age and a worn state, the camera a position ("medium shot from slightly below eye
  level"), and the light a source and a side.
- **Quote the copy.** Wrap every literal string in quotes and give each a role ("the title reads
  ...", "a line beneath reads ..."). Keep strings short and close with "no other text", or the model
  invents labels. Real figures go in as quoted copy too, since invented ones look plausible.
- **Count and place.** State the count, the order, and "nothing else". Three exact strings on key
  art, and five cups in size order with the third upside down, each held in one run at authoring
  time.
- **Spell out layouts.** For a sheet or a grid, give the number of items, rows and columns, and the
  order, and pick a canvas that fits them: four views in a row on `16:9`, six portraits in three
  columns and two rows on `3:2`. On a square canvas the figures came back squeezed and the row count
  varied.
- **State positives.** Quality adjectives ("8K", "masterpiece") are ignored and negatives mostly
  too: write "clean empty background", not "no clutter". Keep one aesthetic per prompt.

The default look runs crisp and slightly high-contrast. Ask for restraint in the prompt ("subtle
film grain, restrained contrast") or correct it afterward.

## Edits are instructions, no mask exists

Every edit is prompt-driven and redraws the whole image.

- **One change, one keep clause.** Name the object and the change in one sentence, then what stays:
  "Turn the dress blue. Keep the pose, background, and lighting unchanged." Chain one edit per run.
  Add, remove, and relight edits each held the rest of the picture in single runs at authoring time.
- **Compare with the source.** An edit can also move small details around the target. Check the
  result against the original before building on it, and restart from the original when a chain
  drifts.
- **Make a restyle unmistakable.** A subtle target look came back barely changed; a strict one
  ("flat three-color illustration, yellow, black, and white") landed. State "composition locked".
- **Give each reference a job, by order.** "Use the face from the first image. Place the can from
  the second image on the desk." Say what to take from a style reference and describe the new
  subject in words. The field is described as images to edit and has no role syntax, so check that
  every reference landed. References are read loosely: expect a close likeness, not a copy.
- **Fix the shape before the edit.** With references, `aspectRatio` is ignored. A one-image edit
  kept the source's proportions. A two-reference combine (a 9:16 person and a 3:4 can) came back
  16:9 at 1280 by 720 at authoring time, so the shape is not the first reference's: check it. For a
  wide sheet from a square character image, first center the image on a canvas of the target ratio,
  padded with a flat color close to its background (see the `scenario-image-editing` skill), then
  pass the padded image.

## Draft low, finish once

On the current member, draft at `quality: "low"` and `resolution: "1k"` with `numOutputs` 2 to 4,
then pick a take. Finish once at `medium` and `2k`, from the original source and the locked prompt,
never from a draft output. Text-heavy images need `2k`: small type blurs at `1k`. A `2k` run can
take over a minute. `referenceImages`, `numOutputs`, `quality`, and `resolution` are flagged
`cost_impact` on the current member, so `dry_run=true` the exact payload before a batch and after
changing any of them.

## When to pick this family, when to look elsewhere

Hard limits: five references, `2k` ceiling, ten takes per run, no mask, no seed, no exact pixel
size, no alpha output, and an edit that keeps the source's shape. Exact physical states (a glass
filled to the brim, impossible geometry) fail in generation and in edits.

Most jobs outside those limits have two lanes: a purpose-built tool with a fixed output (background
removal, upscale, expand or reframe, masked inpainting, layer split) and a general model steered by
prompt. Neither wins by default. Call `recommend` with the capability (`txt2img` or `img2img`), the
user's own words as `prompt`, a `priority`, and any required input name in `features` (for example
`mask`); it ranks the eligible models live. A member missing from the ranking may be too new to be
measured: read that as unknown. When two picks are close and the output matters, run the same input
once through each.

## Worked example: a branded label onto a product photo

1. `search` with `target="models"`, `query="grok imagine image"`, `public=true`. Take the newest hit
   not tagged `Deprecated`, e.g. `model_xai-grok-imagine-image-2-0` (a live hit at authoring time:
   re-discover each session).
2. `model_schema_get` with that id: read the reference cap, the `quality` and `resolution` values,
   and the ratio list. On `no_match`, stop and report.
3. `upload_asset` the product photo (see the `scenario` skill) to get its asset id.
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"prompt": "Add a minimalist front label to the bottle where the title reads \"LUMEN\" in a clean white serif and a smaller line beneath reads \"Sparkling Citrus Soda\". Keep the bottle shape, glass tint, background, shadows, and lighting unchanged, no other text.", "referenceImages": ["asset_abc"], "quality": "low", "resolution": "1k", "numOutputs": 3}`.
   No `aspectRatio`: the output follows the photo. Unattended, go on only inside the budget or count
   the task states; otherwise report the price and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the takes. If the label is off, fix the sentence that governs it and rerun the
   draft on the original photo.
7. Run the final once with the locked prompt, the original `asset_abc`, `"quality": "medium"`,
   `"resolution": "2k"`, `"numOutputs": 1`: `dry_run=true` first, the same budget rule, then the run
   and `jobs_wait`.
8. `asset_display` the final, proofread the label at full size against the source photo, then
   `asset_download` the keeper.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file.

- Read `width` and `height` with `asset_get`: with several references the first one does not set the
  size.
- Text edit: crop the edited text and read it back (same word, same lettering); the rest of the
  frame should look unchanged.
- With a person and a product as references, put the result next to both: same face and hair, label
  readable, neither reference returned unchanged.

## What you can control and keep consistent

- **Reference images by order** (`referenceImages`, up to 5 on 2.0): each image gets a job in the
  prompt (face, product, style), so a character or product carries into a new image; expect a close
  likeness, not a copy.
- **Keep clause** (in `prompt`): one change per edit and a list of what stays, for chained edits on
  one source; see "Edits are instructions, no mask exists".
- **Quoted copy, counts and layout** (in `prompt`): exact strings, item counts, rows and order, for
  posters and sheets; see "Write the copy and the frame, not a vibe".
- **Frame shape** (`aspectRatio`, text-to-image only): one ratio across a set; with references, pad
  the source to the target ratio first.

## Related skills

- `scenario-segmentation`: when a cutout or transparent background is needed, since this family
  returns no alpha.
- `scenario-gpt-image`: when an edit needs a mask or an exact pixel size.
- `scenario-ideogram`: when exact in-image text is the main job and a mask edit or transparent PNG
  may follow.
- `scenario-grok-imagine-video`: when the finished image becomes a start frame for video.
- `scenario-image`: for what image families share.

## Common mistakes

- Setting `aspectRatio` on an edit: it is ignored and a one-image edit keeps the source's
  proportions. Pad or reframe the source first.
- Describing copy loosely ("a catchy tagline"): text comes back garbled or invented. Quote exact
  strings and end with "no other text".
- Stacking several changes in one edit, or chaining on a drifted result: one change per run, from
  the last approved image.
- A bare string where the schema says array: one reference still goes as `["asset_x"]`, and a bare
  value is ignored, so the run silently becomes text-to-image.
- Carrying `quality` or five references to the previous member: it has no `quality` field and caps
  references at three. Check the live schema before reusing parameters.
- Fine print at `1k`: small type blurs. Render text-heavy finals at `2k` and proofread.
- Negative prompts: largely ignored; state the positive instead.
- Resubmitting while a job is pending: wait with `jobs_wait`. Rerun only a job that ended in a
  server-side failure, once, with the same payload.
