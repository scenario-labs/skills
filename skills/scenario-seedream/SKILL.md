---
name: scenario-seedream
description: "Use when generating or editing images with Seedream models on Scenario via MCP: text-to-image, image to image, edit by instruction, combining or restyling from reference images, character and product sheets, posters or packaging with exact in-image text, transparent PNG output, sets of related images in one run, splitting an image into layers, or replacing a retired version. Keywords: Seedream 5.5, 5.0 Pro, Lite, Flash, 4.5, Layerize, ByteDance, txt2img, img2img, multi-reference."
license: MIT
---

# Scenario Seedream Images

## Overview

Seedream is ByteDance's image family on Scenario. At authoring time three generators create and edit
through one `prompt` plus `referenceImages`: 5.5 (the flagship, tagged `sc:featured`), 5.0 Pro (the
previous generation, still listed), and 5.0 Lite. Two Layerize members do the reverse job and split
one image into transparent layers. No member has a mask, seed, strength, or negative prompt.
Discover members with `search` and read `model_schema_get` before every run.

Connection and the core loop: see the `scenario` skill; model-agnostic image work: the
`scenario-image` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

At authoring time (fields and caps are per member, read the live schema):

| Member       | Input                       | Sizing                                 | Only here                                              |
| ------------ | --------------------------- | -------------------------------------- | ------------------------------------------------------ |
| 5.5          | `referenceImages`, up to 10 | `width`, `height`, 672 to 4368, by 16  | `background`: auto, opaque, transparent                |
| Pro          | `referenceImages`, up to 10 | `width`, `height`, 672 to 3136, by 16  | `optimizePromptMode`; `background` keeps an alpha      |
| Lite         | `referenceImages`, up to 14 | `width`, `height`, 1024 to 6240, by 16 | sequence sets; prompt cap 2048 characters              |
| 5.5 Layerize | one `image`, required       | `size`: auto, 1K, 1.5K, 2K             | `maxImages` 3 to 100, billed in full; text recognition |
| Pro Layerize | one `image`, required       | `size`: auto, 1K, 1.5K, 2K             | `optimizePromptMode`; up to 16 cutouts                 |

The input combination picks the job:

| Job                           | Inputs that trigger it                                                 | Members        |
| ----------------------------- | ---------------------------------------------------------------------- | -------------- |
| Generate                      | `prompt` alone                                                         | 5.5, Pro, Lite |
| Edit by instruction           | one reference, prompt naming the change and what stays                 | 5.5, Pro, Lite |
| Combine                       | several references, each given a role by position in the prompt        | 5.5, Pro, Lite |
| Restyle, or new subject       | source or style image, the style also described in words               | 5.5, Pro, Lite |
| New view, relight, sheet      | reference plus the camera, light, or layout to apply                   | 5.5, Pro, Lite |
| Exact in-image text           | quoted copy in the prompt, with or without a reference                 | 5.5, Pro       |
| Transparent PNG               | `background: "transparent"`                                            | 5.5            |
| Edit a cutout, alpha kept     | exactly one reference that carries alpha, `background: "transparent"`  | Pro            |
| Set of related images         | `sequentialImageGeneration: "auto"`, `maxImages`, a prompt for the set | Lite           |
| Split into layers             | `image`, optional prompt naming the parts                              | Layerize       |
| Read printed text from layers | `textRecognition: true`, no prompt, high `maxImages`                   | 5.5 Layerize   |

- **Start on 5.5**: the default, prompt cap 3500 characters; at authoring time `recommend` modeled a
  2K square cheaper and faster than on Pro (about 30 s against 86 s).
- **Pro**: on request, or to keep one cutout's alpha through an edit. `optimizePromptMode`
  `standard` (default) reasons about the prompt first and is slower; `fast` costs the same and is
  usually enough when a reference sets the composition.
- **Lite**: past 10 references, or a set in one run. Input plus generated images cap at 15, and the
  set may come back short of `maxImages`. Lite's catalog card sends exact in-image text to 5.5:
  proofread every image of a set.
- **`referenceImages` is an array** even for one asset. Empty is text-to-image.
- **Size**: the generator schemas say `width` and `height` apply only under a Custom resolution, yet
  none exposes that field. Send the pixels and read the delivered size from `asset_get`. 5.5 caps
  the total near 8.3 million pixels: 2880x2880 or 3840x2160 fit, 4368 on both sides does not.
- **Price**: `referenceImages` and sizing carry `cost_impact` on 5.5 and Pro, only the sequence
  fields do on Lite, and `size` and `maxImages` do on 5.5 Layerize. Run `dry_run=true` on the exact
  payload after touching any; it prices a whole sequence as submitted.

## Route to a current member

Read each `search` hit's `tags` before routing:

- `Deprecated` marks a retired member: never run it, even when `recommend` still lists it or the
  user names it.
- `deprecated:<model id>` names the successor: switch to it and read its schema, since fields
  differ. A job the successor does not document follows its lane in the tables above.
- A bare `Deprecated` names none: pick the current member by lane.

| Replaced member             | Use instead                                     |
| --------------------------- | ----------------------------------------------- |
| 5.0 Flash                   | 5.5                                             |
| 5.0 Flash Layerize          | 5.5 Layerize                                    |
| 4.0                         | 5.5                                             |
| 4.5                         | 5.5, or Lite for sequence sets                  |
| Dreamina 3.1                | Pro                                             |
| 4.5 or 5.0 Flash alpha edit | Pro, only when the cutout is the sole reference |

Tell the user which member runs. Unattended, run it only inside the task's budget or count and
report the swap; otherwise report the price and stop.

## Prompting and references

Subject first with its distinguishing details, then style, composition, lighting. Name a
photographic medium (camera, lens, film) instead of "cinematic": short prompts drift to a plain or
cartoon-like look. State the key light's direction, and write positions out (place in frame, facing
direction, foreground and background).

References carry no role field: the prompt assigns one per position, then lists what stays:

- "Image 1 is the product, image 2 is the model, image 3 is the scene. Keep the bottle's shape,
  logo, and colors, and her face and hairstyle, exactly as in the references." What the prompt does
  not claim is not kept.
- Style comes from a picture, not a name: pass an image in the target style and describe that style
  in words too, adding "for style only, none of its content". Named show styles come out generic.
- Build a character sheet first (face close-up, full-body front and back, plain gray ground) and
  attach it to every later still. A white ground gave a bright studio look that carried forward.
- For a sheet or grid, state the count, rows, columns, and view order, and match the canvas: at
  authoring time four views held on 16:9 and six expressions on 3:2, where a square canvas squeezed
  the figures or changed the row count.

Edits take no mask. Make one change per round and write each prompt self-contained: the change, then
what stays ("change only the background from cream to sage green; keep the text on the product, the
bottle's shape, and everything on the table"). Practitioners report identity and logos holding
across five to ten single-change rounds, with artifacts late (untested on Scenario at authoring
time: check each output). On-image text is lost first, so repeat the copy word for word in every
round. On Pro at authoring time:

- relighting and adding an object held the source;
- removal succeeded but re-framed the scene;
- a restyle needed a strict target (a three-color illustration); a subtle one barely changed it.

## Write the exact copy into the prompt

5.5 and Pro render legible in-image text; Pro's catalog card also names non-Latin scripts.

- Say what the asset is, then the layout, then the exact copy in quotes, line by line, with
  position, relative size, weight, and color. Never paraphrase the strings.
- Keep to a few elements at one or two sizes: letters are drawn, not typeset, so paragraphs and many
  small labels warp, repeat words, or turn to shapes. Copy past that budget (tour dates, credits) is
  composited in post.
- Proofread with `asset_display`. Spell a garbled word letter by letter after the quoted string on
  the rerun, and move copy that still fails to post.
- To swap copy on a reference, quote the new string, pin its position, and require the original
  typeface, size, and color with everything else unchanged.

## Transparent output

- **5.5**: `background: "transparent"` returns a PNG with real alpha; a text-only run returned an
  alpha channel at authoring time. The default `auto` lets the prompt decide, so set the field on
  every run that must come back transparent, or opaque. One run at authoring time cut a labeled
  bottle out of an uploaded photo, label kept. No output-format field exists.
- **Pro**: `background: "transparent"` only keeps an existing cutout transparent through an edit; it
  does not cut a subject out. Not run-tested at authoring time. It needs exactly one reference that
  already carries alpha, is ignored otherwise, and defaults to `opaque`, so a restyle that omits it
  flattens the cutout. With more references, run 5.5 with `background: "transparent"` instead.

Check alpha on the downloaded file (`asset_display` hides it). With Pillow (`uv run --with pillow`
when it is missing), `Image.open(path).getchannel("A").getextrema()` should start at 0; a file with
no `A` channel was flattened. That proves only a transparent surround: a translucent part (glass, a
soft shadow) can come back opaque and still pass, so on an edit compare that region's alpha with the
source's. When the alpha is missing, generate on a plain field and run background removal (the
`scenario-image-editing` skill), or split the image with Layerize.

## Layerize: one image in, a stack out

Layerize returns an opaque base plus transparent PNG cutouts and rebuilds what each cutout hid. It
edits nothing, and there is no layered file export.

- **Prompt**: empty runs a full automatic split; a list of parts ("headline, product, shadow,
  background") cuts better than "all layers".
- **5.5 Layerize**: `maxImages` (base included) caps the split and is billed in full even when fewer
  layers come back. A split often costs several times its source image: at 1K, `maxImages` 4 priced
  18 CU and 10 priced 42 at authoring time. `dry_run` it first.
- **Size**: set `size` explicitly; auto inherits the source's tier, and the tier moves the price.
- **Placement**: layers come back cropped or rescaled. `job_get` with `verbose: true` holds each
  layer's `bounding_box` and `z_index` under `metadata.output.layers`; `asset_get` holds none.

Region splits, text recognition, Pro Layerize, and placement detail:
[references/layerize.md](references/layerize.md).

## When to pick this family, when to look elsewhere

Pick it for multi-reference composition, chained edits, sheets, short exact copy, and native
transparent assets. Look elsewhere for:

- a region that must stay pixel-identical (no mask field), or strength-controlled image to image;
- a reproducible result from a seed, or many takes in one run;
- exact counts and positions (a five-cup layout failed on Pro at authoring time);
- likeness-critical try-on (an accessory test on Pro drifted), small distant faces, hands;
- upscaling, seamless textures, or video;
- named characters and public figures from text alone: supply them as images.

Decide live: call `recommend` with `capability` (`txt2img` or `img2img`) and the user's own words.
When two candidates are close, run one same-input test at the smallest canvas. Unattended, only
inside the task's budget or count; otherwise report both prices.

## Worked example: a product banner, then its layers

1. `recommend` with `capability="img2img"` and the user's request; on `no_match`, stop and report.
   To run this family, `search` with `target="models"`, `query="seedream"`, `public=true`, skip hits
   tagged `Deprecated`, and take the `sc:featured` generator, e.g. `model_bytedance-seedream-5-5` (a
   live hit at authoring time: re-discover each session).
2. `model_schema_get` with that id: reference cap, sizing bounds, `background` values.
3. `upload_asset` the product photo (see the `scenario` skill) to get its asset id.
4. `model_run` with `dry_run=true` and
   `parameters={"prompt": "Sale banner for a web shop. Image 1 is the product: keep the can's shape, label text, logo, and colors exactly. The can stands left of center on wet slate, soft key light from the upper left, teal background. Headline \"COLD BREW WEEK\" in bold white capitals across the top right. Line \"TWO FOR ONE\" smaller, below the headline. No other text.", "referenceImages": ["asset_can"], "width": 2048, "height": 1152, "background": "opaque"}`.
   Both sizing fields move the price. Unattended, continue only inside the task's budget; otherwise
   report the price and stop.
5. Rerun without `dry_run` and with `wait=false`, then `jobs_wait` with the returned job id,
   re-called with `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display`: proofread both strings, compare the label with the source, and check the
   delivered size.
7. `search` for the 5.5 Layerize hit, `model_schema_get` on it, then `model_run` with that id,
   `dry_run=true`, and
   `parameters={"image": "asset_banner", "prompt": "Separate this banner into transparent layers: the headline, the second line, the can, and the background.", "size": "1K", "maxImages": 5}`.
   Rerun without `dry_run` under the same budget rule.
8. `jobs_wait` as above, `job_get` with `verbose: true` for the bounding boxes, then `asset_display`
   each layer (count against `maxImages`) and `asset_download` the keepers.

## What you can control and keep consistent

- **Reference images by position** (`referenceImages`: up to 10 on 5.5 and Pro, 14 on Lite): give
  each image a job by position and list what stays (see Prompting and references).
- **Transparent background** (`background`): a PNG with alpha on 5.5; on Pro, only an existing
  cutout keeps it (see Transparent output).
- **Sequence mode** (`sequentialImageGeneration`, `maxImages` on Lite): a set of related images from
  one prompt.
- **Layer split** (part list in `prompt`; `maxImages` and `textRecognition` on 5.5 Layerize): which
  elements separate, how fine the split is, and printed text read back.

## Common mistakes

- Running a member tagged `Deprecated` because `recommend`, an old note, or the user named it:
  follow its `deprecated:` successor, or the lanes above.
- Using Layerize to isolate one element in place. At authoring time a poster split returned a base
  plus four layers cropped to different sizes, and the base still held some elements. For one
  element at its own place and size, ask an image editing model (`recommend` with `img2img`) for it
  on a transparent background.
- Reusing one member's parameter block on another: 5.5's 4368 px side is past Pro's 3136 cap, Lite
  starts at 1024, a 3000-character prompt is past Lite's cap, and Layerize takes tier enums.
- Passing `referenceImages` to Layerize or `image` to the generators.
- "Keep everything else" with nothing listed: the model invents (a logo on a plain hoodie, fake
  label text, a mustache after "retain any facial hair"). List what stays, and drop conditional
  clauses about things the reference does not show.
- Checking only the count in a multi-reference run: one of ten characters was replaced, and small
  details (a handle, a pin) drop. Compare each reference with the output.
- Rerunning a spatial miss unchanged: it returns the same image. State position or direction for
  every subject, then rerun.
- Continuing a chain after the text broke: go back to the first bad round and rerun it with the
  headline verbatim.
