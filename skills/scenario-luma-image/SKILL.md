---
name: scenario-luma-image
description: "Use when generating or editing images with Luma Uni-1 models on Scenario via MCP: text-to-image, prompt-based editing (change, add, remove, relight, restyle), style or character reference images with named roles, a manga or anime look, web search grounding for real subjects, exact title text, splitting a flat image into transparent layers, or choosing between Uni-1 Max and Uni-1. Keywords: Luma Labs, Uni-1, Layerize, Photon, txt2img, img2img, image edit, layers, imageRef, webSearch."
license: MIT
---

# Scenario Luma Image

## Overview

Uni-1, Luma Labs' image family on Scenario, folds generation and editing into one contract. The two
generating members are both `txt2img` and `img2img`, and passing a `source` image is what flips a
run into edit mode, so where each image lands (source versus reference) decides more than prompt
wording. A third member, Layerize, generates nothing: it splits a finished image into transparent
layers. The generators reason about lighting and composition before rendering, so a run takes a
minute or two, not seconds (median latency near 90 seconds at authoring time). Discover members with
`search` and treat `model_schema_get` as the contract: the two tiers share every field name and
differ on caps and price. Luma's video models are the `scenario-luma-video` skill's domain.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic image work
(sizing families, masks, batch fields): the `scenario-image` skill. If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

The job follows from the member and the inputs (names from the live schema):

| Job                         | Member           | Inputs that trigger it                                      |
| --------------------------- | ---------------- | ----------------------------------------------------------- |
| Create from text            | Uni-1, Uni-1 Max | `prompt` alone; `aspectRatio` honored, default 3:2          |
| Create from references      | Uni-1, Uni-1 Max | `prompt` + `imageRef`, no `source`                          |
| Edit an existing image      | Uni-1, Uni-1 Max | `source` + a `prompt` that states the change (+ `imageRef`) |
| Manga or anime look         | Uni-1, Uni-1 Max | `style: "manga"`, on a create or an edit                    |
| Ground on real-world images | Uni-1, Uni-1 Max | `webSearch: true`                                           |
| Split into layers           | Uni-1 Layerize   | `image` (+ a short `prompt`, `resolution`)                  |

Rules the schema sets, at authoring time:

- `imageRef` is an array, even for one image. The standard member took 8 references and the Max
  member 9. When editing, the source occupies one slot. Each reference adds cost, so re-estimate
  with `dry_run` after changing the count.
- An edit keeps the source's aspect ratio unless `aspectRatio` is set explicitly.
- `aspectRatio` has nine values from 1:3 to 3:1. `outputFormat` is png (default) or jpeg. `prompt`
  runs to 6000 characters.
- `style: "manga"` generates only at 2:3, 9:16, 1:2, or 1:3. Any other ratio fails, and the default
  3:2 is one of them, so set a portrait ratio with it. A manga edit keeps the source ratio. For a
  landscape manga image, create it with `style` left on auto, then edit that result as `source` with
  `style: "manga"`.
- `webSearch` (default false) has the model fetch reference images from the web first. Enable it
  when the prompt names a real place, product, or style the model may not know.
- No seed, mask, pixel-size, or batch-count field exists. Sizing is the ratio alone, each run
  returns one image, and identical re-runs cannot be pinned, so change one thing per iteration.
- Layerize takes one `image` up to 30 MB, an optional `prompt` of at most 500 characters, and
  `resolution` `1k` (default) or `2k`.

The Max member shares the standard member's schema apart from the reference cap, so a payload within
the smaller cap (8 references at authoring time) moves between them unchanged. Settle the prompt and
references on the standard member, then `dry_run` the same payload on both before a batch: at
authoring time one image priced 21 CU on Max against 9 on standard, despite near-identical public
arena ratings. Pay for Max only where the difference shows.

## References work by role

The model follows a reference reliably only when the prompt says what to take from it: character
likeness, style, composition, color palette, lighting, texture, or mood. Unlabeled references get
guessed at, and there is no adherence slider; influence rises with prompt specificity ("use the
first reference for the exact colorway and stitching"). Roles stack across references, one each.
Reusing one canonical reference across iterations is what holds a character steady. There is no
separate style slot: a style image is one more reference, named as such in the prompt.

## Create prompts describe, edit prompts preserve

Create prompts read as one scene in natural prose: subject, setting, lighting, mood, style. Always
name the lighting, the single biggest quality lever. For text in the image, put the exact string in
quotes with its font style and position. Rendered text is a family strength, and the Max tier's
advertised edge is accurate non-Latin scripts, not Latin text generally.

Edit prompts are surgical: state the change first, then pin what must not move ("Change X to Y. Keep
Z exactly as it is."). One scene or one change per run. The same edit mode covers relights, outfit
and background changes, removals, added objects, and restyles, each as its own pass on the previous
output.

Stills for video come in pairs. Create the opening still, then pass it as `source` and ask for the
closer or later framing of the same scene: the two share light and grade and can serve as start and
end frames (the `scenario-luma-video` skill).

## Layerize splits, it does not edit

Layerize accepts any image, whatever made it, and returns transparent PNG layers ordered front to
back, with the background last (the catalog says up to 10). You do not choose the count: it follows
the prompt. The prompt only names the elements to keep apart and adds no content, so name every
element, including small ones, and say how the subject is cut. One run at authoring time (a 2:3
poster with a title, a trumpeter and two small text lines, `1k`): the prompt "Split into four
layers: the title text, the main subject, the two small text lines, and the empty background. The
subject is cut out on transparency, no backdrop." returned 4 layers: the title, the subject as a
real cutout (mean alpha about 0.63), the text lines, and a background rebuilt with no text left on
it. The looser prompt "keep the title, the main subject, and the background as separate layers"
returned the subject as a cropped rectangle with its own backdrop (alpha about 99.9 percent opaque)
and left the two small text lines on the background layer. An element the prompt does not name stays
in the background layer. Layers are cropped to their content (the title came back at 625 by 108),
not full canvas. The price is flat whatever the layer count, and `2k` costs more than `1k`. Layers
are pictures: lettering comes back as pixels, not editable text. It is not a background remover for
one subject; for a single cutout, run `recommend` with `capability="img2img"` and the user's words.

## When to pick this family, when to look elsewhere

Pick it for composed scenes with deliberate lighting, posters and layouts with exact wording, edits
by instruction with several role-labeled references, real-world subjects that benefit from web
grounding, and a manga look from a switch. Look elsewhere when the request crosses a hard limit:

- an edit confined to a masked region, or an exact pixel size;
- a pinned seed, or several outputs from one run;
- more references than the member's cap;
- a guaranteed transparent background on a generated image (the schema says PNG supports
  transparency, and states no cutout mode);
- upscaling, or vector output.

Layer splitting and instruction editing each have two lanes: a purpose-built tool with a fixed
output, and general-purpose frontier image models that take the job from a prompt. "Can do it" is a
filter, not a ranking. Decide live: call `recommend` with the `capability` (`txt2img`, `img2img`)
and the user's own words. When two candidates are close and the output matters, run one same-input
test. Unattended, only inside the task's budget or count; otherwise report both prices.

## Worked example: a travel poster with rendered title text

1. `search` with `target="models"`, `query="luma uni"`, `public=true`. Take a current generating
   member, e.g. `model_luma-uni-1` (a live hit at authoring time: re-discover each session). If none
   shows up, stop and report.
2. `model_schema_get` with that id: reference cap, ratio list, and defaults before anything else.
3. `upload_asset` the palette reference (see the `scenario` skill) to get its asset id.
4. `model_run` with that `model_id`, `dry_run=true`, and the exact
   `parameters={"prompt": "A travel poster of Kyoto in autumn, a pagoda above red maples, warm golden hour light, flat-print texture. Use the reference for color palette and print grain. The title text \"KYOTO\" in bold serif across the top.", "imageRef": ["asset_a"], "aspectRatio": "2:3", "webSearch": true}`
   (a real place is named, so ground it). Unattended, go on only inside the budget or count the task
   states; otherwise report the price and stop.
5. Repeat `model_run` without `dry_run` and with `wait=false`, then `jobs_wait` with the returned
   job id, re-called with `pending_job_ids` on timeout. The model reasons before rendering, so a
   timeout is not a failure and never justifies a second `model_run`.
6. `asset_display` to check the title spelling and palette. To fix one thing, run again with the
   result as `source` and a prompt such as "Change the title to \"KYOTO 2027\". Keep the artwork,
   palette, and layout exactly as they are." Price it, apply the same budget rule, and wait as in
   steps 4 and 5.
7. For a designer handoff, `model_schema_get` the Layerize member, then `model_run` with
   `dry_run=true` and
   `parameters={"image": "asset_poster", "prompt": "Split into four layers: the title text, the pagoda, the maple foreground, and the empty background.", "resolution": "1k"}`,
   same budget rule and wait discipline. `asset_download` what ships.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file.

- Edits and creates: read `width` and `height` with `asset_get` and compare with the ratio asked.
- Layerize: count the layers against the elements you named, and look at the background layer for
  text or objects that should have left it.
- Layerize: open each layer locally and read its mode and mean alpha. A cutout sits well under 1
  (0.63 on the subject above). Near 0.999 means an opaque rectangle: name the subject again and add
  "cut out on transparency, no backdrop".

## Replaced members

| Old member           | Use   |
| -------------------- | ----- |
| Photon, Photon Flash | Uni-1 |

The old members took separate image, style, and character reference slots with weights. Uni-1 has
one `imageRef` array and no weights: the prompt assigns the roles.

## What you can control and keep consistent

- **Source image** (`source` on Uni-1 and Uni-1 Max): the image to edit; the source's ratio is kept,
  and each pass on the previous output changes one thing while the rest stays.
- **Reference images with roles** (`imageRef`, up to 8 on Uni-1, 9 on Max): style or content from
  each image, one role named per image; one canonical reference holds a character (see References
  work by role).
- **Web search** (`webSearch`): grounds a real place, product or style in fetched pictures.
- **Paired stills** (a created still passed back as `source`): opening and closing frames that share
  light and grade.
- **Layer names** (`prompt` on Layerize): the elements kept apart; an unnamed element stays in the
  background layer.

## Common mistakes

- A style reference passed as `source`: that flips the run into edit mode and the output hugs the
  reference. References go in `imageRef`; `source` is only the image being changed.
- Unlabeled references: name each one's role in the prompt or the model guesses which to follow.
- An edit prompt with no preservation clause: whatever is not pinned is fair game.
- Expecting a square by default: create mode defaults to 3:2, so set `aspectRatio` explicitly.
- Creating with `style: "manga"` at the default or a landscape ratio: the run fails; set 2:3, 9:16,
  1:2, or 1:3, or apply manga as an edit.
- Hunting for `seed`, `mask`, `width`, or a batch count: none exist at authoring time; read
  `model_schema_get` instead of assuming.
- Carrying the Max member's reference cap or price to the standard one: they share field names, not
  numbers.
- Sending Layerize a `source` or `imageRef`, or expecting it to add or change content: its input is
  `image`, and its prompt only says what to keep apart.
