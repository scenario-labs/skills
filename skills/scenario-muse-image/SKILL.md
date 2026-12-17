---
name: scenario-muse-image
description: "Use when generating or editing images with Meta Muse models on Scenario via MCP: text-to-image with exact in-image text, posters, menus, infographics and banners from 1:4 to 4:1, instruction edits of a photo or illustration, add or remove an object, relight, restyle, pose change, composing from 1 to 10 reference images, a new subject in a reference style, character sheets, icon grids. Keywords: Meta Muse Image 2, Muse Image Edit, txt2img, img2img, text rendering."
license: MIT
---

# Scenario Muse Image

## Overview

Muse Image, Meta's image family on Scenario, pairs a text member with an edit member in each
generation (Muse Image and Muse Image 2 at authoring time), with the smallest control surface an
image family can have. The text member takes a prompt, a ratio and a count. The edit member takes
the same three plus 1 to 10 images, and both edits a picture by instruction and composes a new one
from references. Everything else is done in the prompt: there is no mask, no seed, no negative
prompt, no resolution setting and no transparent background.

Discover members with `search` (`target="models"`, `query="muse image"`, `public=true`) and treat
`model_schema_get` as the contract. Connection and the core loop: see the `scenario` skill in this
repo; model-agnostic image work: the `scenario-image` skill. If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap.

## Quick reference

Jobs and the input that triggers each (names and caps from the live schema, at authoring time):

| Job                                      | Member | Trigger                                                |
| ---------------------------------------- | ------ | ------------------------------------------------------ |
| Image from text, with any text to render | text   | `prompt`                                               |
| Edit by instruction: add, remove, change | edit   | `referenceImages` with the picture, `prompt`           |
| Relight or restyle a picture             | edit   | the picture plus the instruction                       |
| New subject in a reference's style       | edit   | the style image plus a `prompt` for the subject        |
| Same character in a new pose or scene    | edit   | the character image plus the instruction               |
| Sheet or grid from one reference         | edit   | the reference, the layout spelled out, a fitting ratio |
| Compose from several images              | edit   | up to 10 `referenceImages`, roles stated in words      |
| Several options of one prompt            | both   | `numOutputs` 1 to 4                                    |

Member differences:

| Contract          | Text member                | Edit member                             |
| ----------------- | -------------------------- | --------------------------------------- |
| Capability        | `txt2img`                  | `img2img`                               |
| `referenceImages` | none                       | required, 1 to 10, always an array      |
| `prompt`          | required, 4,096 characters | required, 4,096 characters              |
| `aspectRatio`     | 9 values, default 1:1      | the same 9 values, default 1:1, no auto |
| `numOutputs`      | 1 to 4                     | 1 to 4                                  |

The table is the first generation. The nine ratios are 21:9, 16:9, 4:3, 3:2, 1:1, 2:3, 3:4, 9:16 and
9:21. Muse Image 2 differs (see "Muse Image 2" below): read the generation's caps off
`model_schema_get`. Output pixel size is not an input: read `width` and `height` from `asset_get` on
a result, and run `recommend` for an upscaler when a larger file is needed. Only `numOutputs`
carries `cost_impact`.

## The edit member does not follow the source shape

`aspectRatio` on the first-generation edit member defaults to 1:1 and has no auto value. Left alone,
a landscape photo comes back on a square canvas. Before every edit:

1. `asset_get` the source and read `width` and `height`.
2. Set `aspectRatio` to the matching value, or to the nearest of the nine.
3. For a source between two ratios, expect a crop or a recomposition at the edges, and check them.

The same setting is a layout tool for sheets. In runs at authoring time, four views of a character
on a square canvas came back squeezed. The same request on 16:9, with the reference centered on a
canvas of that ratio and the layout spelled out, returned four figures in one row. Six expressions
returned a varying number of rows on a square, and held as 3 columns by 2 rows on 3:2 once the grid
was written out. Pick the ratio from the layout, then state the layout.

## Muse Image 2

The second generation keeps the same fields with a wider ratio set and stronger text:

- 13 ratios from 1:4 to 4:1 (adding 4:1, 5:4, 4:5 and 1:4), about 2.4 megapixels. A 1:4 run came
  back at 1024 by 4096.
- An empty `aspectRatio` lets the model pick the size. It is the edit member's default; the text
  member still defaults to 1:1. Set the ratio on an edit anyway, from the source.
- At authoring time it rendered long copy correctly: posters, menus with prices, a 1:4 infographic,
  a 4:1 banner, UI screens, a newspaper front page, and signs in Japanese, Arabic, Hindi and
  accented Portuguese in one image. Rare words in small body text could scramble.
- It held exact counts that the first generation missed: seven placed objects, twelve numbered jars.
- The edit member kept every subject of a 10-reference poster, and did clean recolors, text swaps,
  translations, brand boards and sketch-to-render passes.

Weak at authoring time: mirrors and reflections, "behind" read as "beside", invented extras (badges,
boxes, a repeated subline) in empty space, and a 2D character drifting toward a 3D render in a new
pose. Details, checks and tested prompts: [references/muse-image-2.md](references/muse-image-2.md).

## Prompting

Both prompt fields ask for the same content: subject, style, mood, composition, lighting, and any
text that should appear in the image. Since the prompt is the only control, it has to carry what
other families put in settings.

- Text in the image: quote the exact strings and say where each goes. One run at authoring time
  rendered three exact strings (a logo, a button, a tagline) correctly next to a referenced
  character. Proofread every result all the same.
- Edits: name the change, then list what stays. "Keep everything else identical" is too loose. In
  one run a pose change with that wording duplicated the character's scarf. List the accessories and
  props by name, with their count.
- Local edits held at authoring time with a plain instruction:
  - adding one animal with its reflection and a matching shadow;
  - removing two objects with the background rebuilt;
  - relighting a daylight portrait to night with two colored lights, identity and pose kept.
- Restyle: a subtle target gave a subtle result. A strict target (a flat three-color illustration,
  composition locked) gave a clear one. Name the medium, the color count and what must not move.
- Style reference: pass the style image and describe the new subject. Also describe the style in
  words (medium, palette, outline weight, proportions), since the image has no stated role.
- Grids and sets in one image: give the exact count, the columns and rows, and the order. Nine named
  icons in a 3 by 3 grid from a style sheet came back as nine.
- Several references: there is no role field. Say what each image is for, in the order uploaded.
- On the first generation, exact counts and positions from text alone are weak. A five-object scene
  with a size order, one object upside down and fixed placements did not come back with every clause
  right. Split such a brief: generate the base, then correct one clause per edit.

There is no seed, so nothing reproduces exactly. Ask for up to four options with `numOutputs` and
continue from the one kept, passing it to the edit member as the next source.

## Worked example: remove two objects from a courtyard photo

1. `search` with `target="models"`, `query="muse image"`, `public=true`. Keep the edit member, e.g.
   `model_meta-muse-image-edit` (a live hit at authoring time: re-discover each session). No hit:
   stop and report.
2. `model_schema_get` on the edit member. Confirm `referenceImages` is required and read the
   `aspectRatio` values.
3. `upload_asset` the photo (see the `scenario` skill), then `asset_get` it: 1,536 by 1,024, so 3:2.
4. `model_run` with `dry_run=true` and
   `parameters={"referenceImages": ["<photo asset id>"], "prompt": "Remove the bicycle leaning on the left wall and remove the two laundry lines across the courtyard. Rebuild the wall, the paving and the sky behind them. Keep the fountain, the three potted plants, the green door, the framing, the light and the colors unchanged.", "aspectRatio": "3:2", "numOutputs": 2}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
5. Run it with `wait=false`, then `jobs_wait` on the job id, re-called with `pending_job_ids` on
   timeout, never a second `model_run`.
6. `asset_display` both options next to the source. Count the plants, check the door and the edges
   of the frame.
7. For a second change, pass the kept result as the new `referenceImages` entry with one new
   instruction and the same `aspectRatio`, `dry_run` first under the same budget rule. One change
   per pass keeps drift readable.

## When to pick this family, when to look elsewhere

For generation, instruction editing and composing from references, general-purpose image members of
several families overlap, this one included. Order them with a live call: `recommend` with
`capability="txt2img"` or `"img2img"` and the user's own words. A recently added member may have no
measurement yet: a missing figure is not a low one. When two candidates look close and the output
matters, run one same-input test.

Hard limits decide before quality does. Look elsewhere when the request needs:

- a mask, or a region that must stay pixel-identical;
- a chosen resolution, an exact pixel size, or a ratio the generation does not list;
- a seed, for a reproducible result or controlled variants;
- a transparent background, layers or a vector file;
- more than 10 reference images, or references with a weight or a role field;
- a purpose-built step such as background removal or upscaling, where a tool member returns a fixed
  output for a batch.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- Read width and height with `asset_get` against the source: at authoring time a 3:2 photo on the
  default ratio came back square, recomposed (sides trimmed), not padded.
- Edit: put the result next to the source for the added object, and for furniture, light and colors
  kept.
- Read any printed text back, only when text was asked: both strings spelled exactly and no other
  lettering.

## What you can control and keep consistent

- **Input images** (`referenceImages`, 1 to 10, edit member): the picture to edit, the character to
  restage or the style to follow; state each role in upload order.
- **Keep list by name** (in the prompt): props and accessories listed with their count survive an
  edit; the prompt is the only other control.
- **Aspect ratio** (`aspectRatio`, nine values on the first generation, 13 on Muse Image 2): match
  the source on every edit, and pick it from the layout for sheets and grids (see "The edit member
  does not follow the source shape").
- **Chained edits** (the kept result as the next `referenceImages` entry): one change per pass holds
  everything else, with no seed to fall back on.
- **Several takes per run** (`numOutputs`, 1 to 4): choose the keeper to continue from.

## Related skills

- `scenario-krea`: when style reference images need a strength each.
- `scenario-qwen-image`: when a seed or a trained LoRA is needed.
- `scenario-gemini-image`: when an edit needs a mask, a transparent PNG or an exact pixel size.
- `scenario-image-editing`: for upscaling and resizing.
- `scenario-muse-video`: to animate a still or use it as a video reference.
- `scenario-image`: for what all image families share.

## Common mistakes

- Leaving `aspectRatio` at its default on an edit. The result is square whatever the source.
- Looking for an auto ratio on the edit member. There is none: read the source and set it.
- Calling the text member with an image, or the edit member without one. Each does one half.
- Passing one reference as a bare value. It is ignored: always send an array.
- Writing "keep everything else" on an edit. List the props and accessories that must survive.
- Asking for a sheet on a square canvas. Choose the ratio from the layout and write the grid out.
- Packing counts, order and placements into one text prompt. Build the base, then fix one clause per
  edit.
- Expecting the same image twice. There is no seed: keep the asset you approved.
- Re-running because `jobs_wait` timed out. Re-call it with `pending_job_ids`.
