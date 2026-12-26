---
name: scenario-ideogram
description: "Use when generating or editing images with Ideogram models on Scenario via MCP: posters, logos, menus, packaging, or signage with exact in-image text, editing in place at the source's own size, inpainting, combining references, transparent PNG, background removal that keeps hair and glass edges, editable text layers for localization, SVG logos, seamless tiles, or one character from a reference. Keywords: Ideogram 4.6, 4.5, V3, Precise Edit, Vector, Tiling, Character, Layerize, JSON prompt."
license: MIT
---

# Scenario Ideogram Image

## Overview

Ideogram's image family on Scenario is one unified member plus single-purpose members. The unified
member generates with readable in-image copy, edits by instruction or mask, combines up to five
images, and writes an alpha channel. Around it sit Precise Edit, Layerize, Layerize Text, Character,
Generate Transparent, Remove Background, Vector, and Tiling.

Names, casing, allowed values, and mask polarity change between members: treat each
`model_schema_get` as the contract.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic image work
(sizing, reference cardinality, masks): the `scenario-image` skill; a same-input test against
another family: `scenario-model-comparison`. If a sibling skill named here is missing from your
available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

| Job                                          | Member               | Trigger                                                                        |
| -------------------------------------------- | -------------------- | ------------------------------------------------------------------------------ |
| Text to image with exact copy                | Unified              | `prompt` alone, explicit `aspectRatio` and `resolution`                        |
| Edit by instruction, restyle                 | Unified              | source first in `referenceImages`; `aspectRatio: "source"` keeps its shape     |
| Masked edit                                  | Unified              | source plus `mask`, `aspectRatio` left on `auto`                               |
| Combine characters, product, location, style | Unified              | several `referenceImages`, each given a role by position                       |
| Transparent output, cutout of a source       | Unified              | `background: "transparent"`                                                    |
| Edit in place at the input's pixel size      | Precise Edit         | `image` plus `prompt`; optional `mask`, `referenceImages`, `contextWindow`     |
| Insert a product, repose from a skeleton     | Precise Edit         | the guide image in `referenceImages`                                           |
| Same character, new scene                    | Character            | `characterReferenceImage` plus `prompt`                                        |
| Character placed in an existing picture      | Character            | add `image` and `mask` together                                                |
| Transparent sticker or icon from text        | Generate Transparent | `prompt`, optional `negativePrompt`                                            |
| Cutout of an existing image                  | Remove Background    | `image` only                                                                   |
| Flat image to background plus layers         | Layerize             | `image`; optional `prompt` naming the parts; `editableText: true` for SVG text |
| Flat graphic to text layers                  | Layerize Text        | `image`; optional `prompt` and one font per tier                               |
| SVG logo, icon, illustration                 | Vector               | `prompt` alone                                                                 |
| Raster to SVG, redrawn or restyled           | Vector               | the raster first in `referenceImages`, plus a prompt                           |
| Seamless tile from text or from an image     | Tiling               | `prompt`; or `image` plus `strength`; `mask` redoes a region                   |

Limits per member (read live, the numbers are authoring-time):

| Member               | Size control                                            | Images in                       | Outputs | Tier dial                                | Prompt rewrite   | Mask           |
| -------------------- | ------------------------------------------------------- | ------------------------------- | ------- | ---------------------------------------- | ---------------- | -------------- |
| Unified              | `aspectRatio` (auto, source, 3:1 to 1:3) + `resolution` | 5, or 4 with a mask             | 1 to 8  | `quality`, four levels                   | `magicPrompt`    | white edits    |
| Precise Edit         | the input's own size, up to 67 MP                       | 1 plus 4 guides (3 with a mask) | 1 to 8  | `quality`, four levels                   | none             | white edits    |
| Character            | `aspectRatio` (15) or `resolution` (12 sizes)           | exactly 1 reference             | 1       | `renderingSpeed` Default, Turbo, Quality | none             | black repaints |
| Generate Transparent | `aspectRatio` (15)                                      | none                            | 1 to 8  | `renderingSpeed` FLASH to QUALITY        | `expandPrompt`   | none           |
| Vector               | `aspectRatio` (auto, 4:1 to 1:4)                        | 5                               | 1 to 8  | `quality`, three levels                  | none             | none           |
| Tiling               | `imageSize` (six presets)                               | 1 source                        | 1 to 4  | `renderingSpeed` TURBO to QUALITY        | `expansionModel` | white redoes   |

- Layerize, Layerize Text, and Remove Background take one image, with no tier dial. File caps: 50 MB
  on Layerize, 10 MB on Remove Background.
- Only Generate Transparent takes a `negativePrompt`.
- `renderingSpeed` is uppercase on Generate Transparent and Tiling, Title case on Character.
- `referenceImages` is always an array: a bare value is ignored.
- A generated asset's id feeds any file input directly, no re-upload.

Replaced members:

| Old member                                                        | Successor            |
| ----------------------------------------------------------------- | -------------------- |
| 4.5, V4, V4 Image to Image, Ideogram 3 (Balanced, Quality, Turbo) | the unified member   |
| 4.5 Precise Edit                                                  | current Precise Edit |

## Settings ladder

- `quality` defaults to medium on both the unified member and Precise Edit (the previous unified
  member defaulted to its top tier). Draft low, finish on medium or high.
- The previous generation's lowest `quality` needed an input image. The current schema does not say
  so, and text alone passes `dry_run` (not run-tested).
- At authoring time the lowest tier held four references but garbled small text: judge copy on the
  final tier.
- Tier names do not line up across families. Compare families at a matched `dry_run` price, never a
  matched tier name.
- On the unified member `resolution` applies with an explicit ratio. `1K` exists only for 1:1, 4:5,
  3:4, 2:3, 5:8, 9:16, 1:2 and their landscape counterparts. `4K` doubles the `2K` size, costs more,
  and is not available at the lowest quality.
- A pair outside that list can pass `dry_run`, then fail at run time. An unlisted ratio is a 400
  listing the allowed values.
- `2K` sizes measured on the previous generation: 2048 square (1:1), 2560 by 1440 (16:9), 3072 by
  1024 (3:1). `1K` at 16:9 returned 1280 by 720.
- `quality`, `resolution`, `numOutputs`, `referenceImages`, and `mask` move the price. A source over
  2048 by 2048 pixels of area kept at its size bills at the top resolution tier. `dry_run` the exact
  payload.
- Precise Edit's top `quality` picks from several candidates and costs more.
- Fix `seed` when comparing settings.

## Prompting

**Text that must render.** Quote the exact words, say where each line sits and what it looks like,
in reading order from the top ('the headline reads "GRAND OPENING" in bold condensed capitals across
the top'). Keep to titles and short lines: each extra word risks a typo. Describe letter weight and
shape, not a font name. Turn the rewrite off, since it can paraphrase the copy or add lines:
`magicPrompt: "off"`, `expandPrompt: false`, or `expansionModel: "None"`. `magicPrompt` applies to
text-to-image only: an edit is turned into structured instructions regardless.

**Plain prompts.** Open with the kind of image, subject, and tone; then details, setting, light,
framing, finish. Negation backfires: describe the scene without the thing. Name a medium, not a
vague style word.

**Structured prompts.** The unified member takes a provider-documented JSON prompt, for one layout
across many images.

- Three top-level fields, in this order: `high_level_description`, `style_description`,
  `compositional_deconstruction` (a `background` string and an `elements` list).
- Each element is `"obj"` or `"text"` with a `desc`, the exact `text`, and an optional `bbox` as
  `[y_min, x_min, y_max, x_max]` on a 0 to 1000 grid.
- The Scenario schema does not mention it: send it minified, unfenced, as `prompt`, with
  `magicPrompt: "off"`, most important elements first. Validate one draft before a batch.

**References.** Give each image one job by position ("image 1 is the room, image 2 the character"),
then what must match. At authoring time one still held two characters, a prop, and a location. The
first image is the source: for a new picture, set an explicit ratio and describe the scene. For an
edit, state the change, then list what stays ("Keep the sofa's shape and the rest of the room
exactly the same").

**Characters.** Character wants one centered, front-facing image on a plain background and a prompt
changing one thing at a time. `styleType` picks Fiction or Realistic.

## Edits, masks, and files that must not move

- Use Precise Edit, or `aspectRatio: "source"` on the unified member, when the edited file must drop
  back into a layout, sprite sheet, or template unchanged. Both return the source's exact pixel
  size, even one outside the ratio list.
- `auto` re-renders: at authoring time a 4.24:1 turnaround sheet came back as a full 3:1 scene.
- A headline swap needs no `mask` on Precise Edit: at authoring time maskless left the rest
  untouched.
- `contextWindow` on Precise Edit: `auto` confines the work to a window around the mask or the place
  the prompt names. Empty (default) does so only past 4096 by 4096 pixels of area (2048 by 2048 at
  the lowest quality), which keeps full resolution. `none` edits the whole image and scales it down
  past that area.
- A mask repaints a region; it does not position a second asset (one hard-masked poster placement on
  Precise Edit missed its area).
- Masks do not transfer. White marks the region to change on the unified member, Precise Edit, and
  Tiling. Black repaints on Character.
- In a one-sample test of the previous generation, Ideogram disturbed two to four times fewer pixels
  outside the edit than GPT Image 2.5 and read closer to a painterly medium. GPT Image 2.5 led on
  photoreal product shots and character briefs (the `scenario-gpt-image` skill).
- Color and material changes are a weak spot: on the previous generation, burnished gold armor came
  back olive brass, and Precise Edit recolored a sword the prompt said to keep. Check both.

## Transparency, vectors, tiles, layers

- Transparency has three routes:
  - `background: "transparent"` on the unified member;
  - Generate Transparent, native alpha, for an element designed as isolated (icon, sticker, UI);
  - Remove Background on an image that exists, when typography or overall quality leads. It
    reconstructs edge pixels with partial transparency, so hair, fur, and glass survive.
- Check every transparent file over a strong color: practitioners report half-transparent areas on
  glowing, many-colored designs.
- Vector redraws from the prompt. It is not a trace, so compare the SVG with the source.
- Tiling returns a color image only. At authoring time grass and dirt tiles came back with lettering
  written into them twice: inspect each tile, and try `expansionModel: "None"`.
- Layerize returns a rebuilt background plus transparent layers. The prompt (up to 2048 characters)
  names what to separate, but the layer count cannot be set. `resolution: "source"` keeps the exact
  input size, so layers overlay the original, and every option costs the same. With
  `editableText: true` the text leaves the background and comes back as SVG layers with the font
  embedded.
- Layerize Text returns a text-free base plus text blocks with role, position, and content. Only
  text becomes layers, and decorative lettering may go undetected. A tier's font comes from a font
  name or a font file URL, never both.

## When to pick this family, when to look elsewhere

Pick it for wording in the image, a one-place change to an approved file, painterly restyles
(watercolor, gouache, pencil), or a cutout, SVG, tile, or text layers.

Hard limits: no style preset, style-only reference, palette field, or unified strength dial; no
exact pixel size, no ratio wider than 3:1 on raster or 4:1 on vector, no upscaler, no PBR maps, no
list of prompts in one run. Body copy and dense small labels come out wrong. Non-Latin scripts and
accented letters can fail. Small faces distort.

Decide live: call `recommend` with `capability` (`txt2img` or `img2img`) and the user's own words.

## Worked example: a poster, then its localized headline

1. `recommend` with `capability="txt2img"` and the user's request; on `no_match`, stop and report.
   To run this family, `search` with `target="models"`, `query="ideogram"`, `public=true`, and match
   by name, e.g. `model_ideogram-v4-6` and `model_ideogram-v4-6-precise-edit` (live hits at
   authoring time: re-discover each session).
2. `model_schema_get` on the unified id: ratios, `quality` values, defaults.
3. `model_run` with `dry_run=true` and
   `parameters={"prompt": "Retro travel poster, warm dusk palette, a temple roof under cherry branches. The headline reads \"KYOTO IN BLOOM\" in bold serif capitals across the top. The caption \"April 2027\" sits bottom right in small italic serif.", "aspectRatio": "2:3", "resolution": "2K", "quality": "medium", "magicPrompt": "off", "numOutputs": 2}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
4. Run it with `wait=false`, then `jobs_wait` on the job id, re-called with `pending_job_ids` on
   timeout. Never send a second `model_run` for the same take.
5. `asset_display` the drafts and read every string at full size against the quoted text. Then rerun
   the chosen prompt at `quality: "high"` with `numOutputs: 1`, priced, budgeted and awaited as in
   steps 3 and 4: the poster asset id comes from `jobs_wait`.
6. Localize on the Precise Edit id: `model_schema_get`, then `dry_run`, then `model_run` with
   `parameters={"image": "<poster asset id>", "prompt": "Change the headline to \"KYOTO EN FLEURS\" in the same lettering, size, and color. Keep the illustration, the caption, and the layout exactly the same."}`,
   under the same budget rule.
7. `jobs_wait` as in step 4, `asset_display` (the rest unchanged?), and confirm with `asset_get`
   that the size matches the source.
8. If a word stays wrong after two takes, add a `mask` (white over the headline), or
   `model_schema_get` Layerize and run it on the poster with `editableText: true` and
   `resolution: "source"`, then edit its SVG layer, same budget rule.

## What you can control and keep consistent

- **Reference images by position** (`referenceImages`, up to 5): one job each, the first is the
  source; holds characters, a product or a look across a set.
- **Mask** (`mask`; white edits, black on Character): confines a change to one region of an approved
  file.
- **Character reference** (`characterReferenceImage`, plus `image` and `mask` to place it in a
  picture): one identity across scenes.
- **Exact copy and layout** (quoted text with the rewrite off, or the JSON prompt's `bbox`): wording
  and placement held across a series.
- **Layer split** (`prompt`, `editableText`, `resolution` on Layerize): which elements separate, and
  text as SVG.
- **Tiling mode** (`tilingMode` on Tiling): repeats both ways, or only horizontally or vertically.

## Common mistakes

- Carrying one member's block to the next: `magicPrompt`, `background`, and `resolution` belong to
  the unified member; Precise Edit takes `image`, not `referenceImages`, for the source.
- Asking for a transparent background in words: the image comes back opaque. Set the field, or use a
  transparent member.
- Using a keep mask to outpaint around a kept center: on the previous generation the kept area was
  redrawn and moved. Run `recommend` for an expand tool.
- A title without quotes: at authoring time one returned "THE THE". Quote it once, add "written
  exactly once", and fix any duplicate with a text-only edit.
- Inpainting on Character with `image` but no `mask`: they go together, `characterReferenceImage`
  stays required, and sizing fields are ignored.
- Counting on a local font file for Layerize Text: `upload_asset` has no font kind. Use the font
  name and flag the gap.
