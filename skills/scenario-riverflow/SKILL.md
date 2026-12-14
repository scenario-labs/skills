---
name: scenario-riverflow
description: "Use when generating or editing images with Sourceful Riverflow models on Scenario via MCP: brand and packaging images with text set from your own font files, edits or composites from up to ten reference images, transparent or solid-color backgrounds, thinking levels that trade time for quality, a scoring prompt or rubric that steers which candidate is returned, or output up to 4K. Keywords: Riverflow 2.5 Pro, 2.5 Fast, 2.0, Sourceful, custom fonts, label, txt2img, img2img."
license: MIT
---

# Scenario Riverflow

## Overview

Riverflow, Sourceful's image family on Scenario, generates from a prompt and edits or builds from
reference images through the same member: the references decide which. Three inputs set it apart:
text rendered in font files you supply, a thinking level that sets the effort spent on a result, and
a scoring prompt and rubric that tell it how to pick among its own candidates. Discover members with
`search` and treat `model_schema_get` as the contract.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic image work: the
`scenario-image` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Two members were current at authoring time (names from the live schema). They share every input and
differ on three caps:

| Contract          | Riverflow 2.5 Fast | Riverflow 2.5 Pro        |
| ----------------- | ------------------ | ------------------------ |
| `referenceImages` | up to 4            | up to 10                 |
| `resolution`      | `1K`, `2K`         | `1K`, `2K`, `4K`         |
| `thinkingLevel`   | low, medium, high  | low, medium, high, xhigh |

Jobs and the inputs that trigger them, on both members:

| Job                                  | Inputs                                                        |
| ------------------------------------ | ------------------------------------------------------------- |
| Image from text                      | `prompt`                                                      |
| Edit an image by instruction         | `referenceImages` with one image + `prompt`                   |
| Build or combine from several images | `referenceImages` with several images + `prompt`              |
| Exact text from your font files      | quoted string in `prompt` + `fontUrls` + `fontTexts`          |
| Transparent or solid background      | `background: "transparent"`, or `"solid"` + `backgroundColor` |
| Steer which candidate is returned    | `scoringPrompt`, `scoringRubric`                              |

Shared contract:

- `prompt`: required, 2 to 2,048 characters.
- `referenceImages`: optional, an array even for one image. The schema calls them "images to edit or
  build from" and gives them no roles.
- `aspectRatio`: `auto` (default), 21:9, 16:9, 3:2, 4:3, 5:4, 1:1, 4:5, 3:4, 2:3, 9:16.
- `resolution`: default `1K`; higher values cost more.
- `enhancePrompt`: off by default. When on, the member expands the instruction before generating.
- One image per run. No seed, no mask, no negative prompt.

## Exact text with your own fonts

`fontUrls` takes up to two links to font files (TTF, OTF, WOFF or WOFF2). They are URLs, not asset
ids, so the files must be reachable by link. `fontTexts` holds the string to render in each font, in
the same order: the first entry uses the first font. Each string is capped at 300 characters, and
each font adds to the cost.

- How the text binds, at authoring time (Fast, `1K`, 4:5, one script font link): when the prompt
  only said "the brand name sits centered in large cream lettering", the bag came back with the font
  file's name and the `fontTexts` string was absent. When the prompt carried the exact string in
  double quotes and said it was set in the supplied font ("The front of the bag shows the text
  \"North Field\" centered in large cream lettering, set in the supplied font."), with the same
  string in `fontTexts`, "North Field" came back once, spelled right, centered, on two runs. Rule:
  put the exact copy in quotes in `prompt`, give its place and size there, and repeat it in
  `fontTexts`.
- Limit: on both of those runs the letterforms were a heavy serif, not the script font. The font
  file did not visibly set the typeface. Treat the typeface as unconfirmed: compare the output with
  a sample of your font once, and when the exact typeface matters, render the lettering in a
  compositing step (see the `scenario-text-overlay` skill) and use this member for the surrounding
  scene.
- Keep `enhancePrompt` off when the wording of the instruction matters.
- Proofread the rendered strings before a batch.

## Thinking and scoring

`thinkingLevel` is the quality dial: higher levels take longer. Draft at `low` on the Fast member,
keep `medium` for everyday work, and raise it only when the level below left a named defect. `xhigh`
exists on the Pro member only.

The member produces candidates internally and returns one. Two optional inputs steer that choice:

- `scoringPrompt`: plain instructions on how to judge ("prefer the candidate where the label text is
  fully legible and the bottle is centered").
- `scoringRubric`: a JSON list of 1 to 8 dimensions, each with a key, a label, a description and a
  weight, passed as a string. For example:
  `[{"key": "legibility", "label": "Label legibility", "description": "Every word on the label reads cleanly", "weight": 0.6}, {"key": "framing", "label": "Framing", "description": "Product centered with even margins", "weight": 0.4}]`.

The weights above are an illustration: the schema does not state their scale. Use scoring to state
the acceptance criteria you would apply yourself when reviewing the output, then still review the
image: nothing in the schema says the scores come back.

## Background

`background` takes `original` (default), `transparent`, or `solid` with a hex `backgroundColor`
(default `#ffffff`). `transparent` removes the background of the result. Used on one supplied image
with a prompt that asks to keep the subject unchanged, it returned an RGBA PNG with a real alpha
channel and the same bottle (at authoring time, Fast at `1K`: the output was 1024 px square from a
2048 px source, so the pixel size follows `resolution`, not the source). The schema still does not
promise the subject is untouched: check one run before a batch.

## References and the previous generation

Assign roles in the prompt by order ("image 1 is the bottle to keep, image 2 is the pattern for the
label"). The schema states no roles.

Riverflow 2.0 Fast and 2.0 Pro are the previous generation. Where `search` or `model_schema_get`
still returns one, it carries an input the current members dropped (at authoring time):
`superResolutionRefs`, up to four reference images for a detail fix, such as the true label or logo
artwork. Their dialect differs: `transparency` is a boolean, depth is `maxIterations` (1 to 3) in
place of `thinkingLevel`, and there is no scoring and no solid background. Reach for them only when
that detail-fix input is the point. On the current members the route for a label repair is the base
image plus the artwork in `referenceImages`, an instruction to rebuild the detail, and a high
`resolution`. That route was not tested.

## When to pick this family, when to look elsewhere

Pick it when the copy must be set in a brand's own font, when the acceptance criteria can be written
down as a rubric, or when one member must take many references and return up to 4K. It is a
general-purpose family; purpose-built tools form the second lane. Hard limits that decide:

- a mask or a region-exact edit;
- a seed, or several outputs in one run;
- more than two custom fonts, or strings longer than 300 characters;
- more than ten references;
- a cutout that must leave the subject pixel-identical, or an upscale of an existing file.

Run `recommend` with capability `txt2img` or `img2img` and the user's own words, and read both lanes
from its answer. When two picks are close and the output matters, run one same-input test.

## Worked example: a label in the brand font, draft then final

1. `search` with `target="models"`, `query="riverflow"`, `public=true`. Keep the two current hits,
   Fast and Pro, e.g. `model_sourceful-riverflow-2-5-fast` (a live hit at authoring time:
   re-discover each session, and skip any hit described as legacy). Stop and report on `no_match`.
2. `model_schema_get` on both: confirm the caps in the table above.
3. `upload_asset` the product photo (see the `scenario` skill). Host the font file at a link.
4. Draft on the Fast member: `model_run` with `dry_run=true` and
   `parameters={"prompt": "Image 1 is the amber glass bottle to keep unchanged. Add a cream paper label on its front. The label shows the text \"NORTH FIELD\" centered in its upper half in large type, set in the supplied font.", "referenceImages": ["asset_bottle"], "fontUrls": ["https://example.com/fonts/Brand-Bold.woff2"], "fontTexts": ["NORTH FIELD"], "resolution": "1K", "thinkingLevel": "low"}`.
   Read the cost. Unattended, run only inside a budget or count the task states; otherwise report
   the price and stop. Then run it with `wait=false`.
5. `jobs_wait` on the returned job id, re-called with `pending_job_ids` on timeout, never a second
   `model_run`. `asset_display` the result and proofread the label. Compare its letterforms with a
   sample of the font: when they differ and the typeface matters, set the lettering with
   `scenario-text-overlay` instead.
6. Final on the Pro member: the same parameters with `"resolution": "4K"`, `"thinkingLevel": "high"`
   and
   `"scoringPrompt": "Prefer the candidate where NORTH FIELD is fully legible and the bottle shape is unchanged."`.
   `dry_run=true` first, under the same unattended rule, then run it and `jobs_wait` as in step 5.
   With no seed the final is a new image: the draft validated the wording and the layout (the
   typeface only if step 5 matched it), not the pixels.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `asset_get` for the size: 4:5 at `1K` returned 896 by 1120 on Fast, so the pixels follow
  `resolution` and the ratio, not the source.
- Transparent background: open the PNG with PIL and confirm an alpha channel with transparent
  pixels.
- Read the rendered string by eye against the quoted copy, letter by letter; compare the typeface
  with a rendering of your font file only when the brief depends on that font.

## Replaced members

| Old name            | Use instead       |
| ------------------- | ----------------- |
| Riverflow 2.0 REFSR | Riverflow 2.5 Pro |

## What you can control and keep consistent

- **Reference images by order** (`referenceImages`, up to 4 on Fast, 10 on Pro): the product to keep
  and the parts to combine, each role named in the prompt.
- **Font links and text** (`fontUrls`, `fontTexts`, up to 2 fonts): the exact copy on every image of
  a series; the typeface itself is unconfirmed (see "Exact text with your own fonts").
- **Background** (`background`, `backgroundColor`): transparent, one solid color, or the original,
  held across a product set.
- **Scoring** (`scoringPrompt`, `scoringRubric`): your acceptance criteria steer which candidate is
  returned.
- **Thinking level** (`thinkingLevel`, `xhigh` on Pro only): the effort spent per result.

## Related skills

- `scenario-bria`: when an existing file needs a cutout or an upscale that keeps its alpha.
- `scenario-ideogram`: when an edit must stay in a masked region.
- `scenario-image-editing`: to upscale an existing file.
- `scenario-image`: for image rules shared across families.

## Common mistakes

- Passing an asset id in `fontUrls`: it takes links to font files.
- Giving `fontTexts` in a different order than `fontUrls`: the pairing is by position.
- Sending `4K` or `xhigh` to the Fast member: neither value is in its schema.
- Carrying `superResolutionRefs`, `transparency` or `maxIterations` to the current members: those
  inputs belong to the previous generation.
- Passing `scoringRubric` as an object: it is a string holding a JSON list of 1 to 8 dimensions.
- Rerunning to get the same picture: no seed exists. Keep the approved asset.
