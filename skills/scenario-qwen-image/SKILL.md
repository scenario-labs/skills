---
name: scenario-qwen-image
description: "Use when generating or editing images with Alibaba's Qwen image models on Scenario via MCP: text-to-image, image to image, edit by instruction, combine or swap from numbered reference images, remove, add, recolor, relight, restyle, in-image text, character sheets, a new camera angle set by numbers, splitting a flat image into layers, or edits with a trained LoRA and a seed. Keywords: Qwen Image 3.0, 3.0 Pro, Qwen Edit 2511, Multiangle, Qwen Image Layered, Alibaba, txt2img, img2img."
license: MIT
---

# Scenario Qwen Image

## Overview

Qwen is Alibaba's image family on Scenario. Four lines are in use, and each does a different job:

- Qwen Image, in a standard and a Pro tier, generates from a prompt and edits or combines up to
  three reference images.
- Qwen Edit only edits. It takes one or several images, trained LoRAs, a seed, steps, and guidance.
- Qwen Edit Multiangle re-renders one image from a camera position given as numbers. It has no
  prompt.
- Qwen Image Layered splits one flat image into separate layers. It generates and edits nothing.

No member takes a mask. A local edit is steered by the wording of the prompt or by a mark drawn on
the image before upload. Treat `model_schema_get` as the contract: field names differ between the
lines.

Connection and the core loop: see the `scenario` skill in this repo. Model-agnostic image work: the
`scenario-image` skill. Views that must agree in shape: the `scenario-orbit-views` skill. If a
sibling skill named here is missing from your available skills, load it with `skill_get` (Scenario
MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install); unattended,
proceed from tool schemas and flag the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

Members and limits, read from the schemas at authoring time:

| Contract    | Qwen Image, standard and Pro                  | Qwen Edit                                    | Multiangle                          | Layered                  |
| ----------- | --------------------------------------------- | -------------------------------------------- | ----------------------------------- | ------------------------ |
| Text field  | `prompt`, 2500 chars, English or Chinese      | `prompt`, 2048 chars                         | none                                | `description`, a caption |
| Image input | `images`, optional, 1 to 3, 20 MB each        | `referenceImages`, required, no cap set      | `images`, exactly one               | `image`, one file        |
| Sizing      | `size`, 12 presets                            | `width`, `height`, 128 to 2048, step 16      | no field                            | no field                 |
| Outputs     | `numOutputs` 1 to 6                           | 1 to 4                                       | 1 to 4                              | `numLayers` 2 to 8       |
| Seed        | no                                            | yes                                          | yes                                 | yes                      |
| Speed dial  | none                                          | `goFast`, `numInferenceSteps`                | `acceleration`, `numInferenceSteps` | `goFast`, on by default  |
| Own fields  | `negativePrompt`, `promptExtend` and its mode | `modelId`, `loras`, `lorasScale`, `guidance` | angles, `zoom`, `loraScale`         | none                     |

The input combination picks the job:

| Job                                      | Member and inputs                                                |
| ---------------------------------------- | ---------------------------------------------------------------- |
| Generate                                 | Qwen Image, `prompt` alone                                       |
| Edit by instruction                      | Qwen Image `images` or Qwen Edit `referenceImages`, source first |
| Combine, swap, dress, insert             | the same fields with 2 or more images, each named by its order   |
| Edit at a marked spot                    | the source with a red circle or box drawn on it before upload    |
| Restyle, relight, recolor, change text   | one source plus the instruction and a keep sentence              |
| Character sheet, new pose, new view      | the character as image 1, a pose image as image 2 when needed    |
| Camera by numbers                        | Multiangle: `horizontalAngle`, `verticalAngle`, `zoom`           |
| Split into layers                        | Layered: `image`, `description`, `numLayers`                     |
| Edit with a trained LoRA or a fixed seed | Qwen Edit only                                                   |

Qwen Image standard and Pro share one schema. What Pro adds is not stated there: draft on standard,
and run both on the same input when the output matters and the budget or count covers it. Qwen Edit
requires an image.

| Replaced member                | Use instead        |
| ------------------------------ | ------------------ |
| Qwen Image, Qwen Image 2512    | current Qwen Image |
| Qwen Edit Plus, Qwen Edit 2509 | current Qwen Edit  |
| Qwen Edit Multi-Angle          | current Multiangle |

## Settings ladder

Qwen Image has no quality field. The dials are the tier, `size`, and `numOutputs`.

- Draft on standard at a 1K preset with 2 to 4 takes, then finish at the matching 2K preset.
- There is no seed, so a 2K run is a new take, not a larger copy of a draft. Settle the prompt at
  1K, then choose among 2K takes.
- `size` accepts presets only. 1K: `1024*1024`, `1344*768`, `1152*864`, `1216*832`, and their
  portrait twins. 2K: `2048*2048`, `2688*1536`, `2368*1728`, and twins. The 3:2 pair has no 2K twin.
- On Pro, `size` carries `cost_impact`: up to about 1.5 MP bills as 1K, larger as 2K. On standard it
  does not. `images` and `numOutputs` carry it on both tiers. `dry_run=true` after touching any of
  them.
- Raise the size first when hands, faces, held objects, or small text fail.

`promptExtend` is on by default and rewrites the prompt. Leave it on for a short prompt. Turn it off
when your wording must be used as written: quoted copy, a keep list, numbered image roles. Mode
`agent` works for text to image only. A rewrite can add a defect: rerun, or use your own prompt.

On Qwen Edit, `referenceImages`, `numOutputs`, `numInferenceSteps`, and `goFast` carry
`cost_impact`. Explore with `goFast: true` (8 steps), finish with `goFast: false` at the default
steps and guidance. Fix `seed` and change one thing when comparing. After a miss, change the seed
first, then the wording. There is no negative prompt: write exclusions as "no ..." phrases.

## Prompting and references

Practitioners report the patterns below (untested on Scenario at authoring time: check the first
output). Those marked (earlier version) were shown on an earlier version of Qwen Image.

Edits:

- Name every image by its order and say what it supplies: "Replace the coffee server in image 1 with
  the bag from image 2." The order of the array is the order the model sees.
- Image 1 is the edit target and sets the framing. The others are sources. On Qwen Image, set `size`
  to the preset closest to image 1: a square output cropped a portrait subject (earlier version).
- End with a lock sentence that lists what stays: "Keep her face, hair, and pose the same. Keep
  everything else unchanged." Describing only the change leaves the rest free to move.
- Make one change per run. Chain large changes by passing the output back as image 1.
- Give one role per reference and name every swap: "In image 1, the top must come from image 3. The
  shorts and shoes must come from image 2." A vague "dress her in these" returned the reference's
  boots.
- Removal or insert: name the object and its place, and say how the area is rebuilt: "Remove the
  wristwatch from the left wrist in image 1. Rebuild the skin and sleeve naturally."
- Text: state the words and their carrier, "HAPPY BIRTHDAY is written on the banner". Short words
  hold. Long copy, logos, and non-English words garble.
- State the scale between references. It is not inferred.

Marks stand in for a mask (earlier version). Draw a red circle or box on the source, then write:
"Change the seat inside the red circle to bright blue leather. Remove the red circle. Keep
everything else unchanged." Size the mark to the full change and keep it off important features: the
model invents what the line covers. A mark guides the edit and protects nothing.

Extending the canvas works the same way (earlier version): pad the image with black bands before
upload, ask to fill them, and add "Keep the original part of image 1 unchanged."

Consistency (earlier version): build a sheet from a full-body image on a landscape size, "Create a
character reference sheet of the woman in image 1, three full body views side by side, front, side,
and back, plain background". For a new pose, pass the sheet, not one portrait, and state that the
views show one character. A pose image as image 2 returns a similar pose, not an identical one.

Generation: write long, explicit sentences, each element stated once, in this order: subject,
composition, environment, lighting, details, output. Put exclusions in `negativePrompt`, capped at
500 characters.

Multiangle: 0 is the front, 90 the right side, 180 the back, 270 the left. `verticalAngle` runs from
-30 (low angle) to 90 (top down), `zoom` from 0 (wide) to 10 (close). At authoring time, a 45 degree
view at zoom 3 of a room still came back usable. Hidden sides are invented. Its guidance field is
`guidanceScale`, not `guidance`.

Layered: `description` is a caption of the input, or `auto`. It steers the split and is not an edit
instruction. Which element lands on which layer cannot be set, and each extra layer adds cost. Check
each layer's transparency before compositing.

## When to pick this family, when to look elsewhere

Pick it for instruction edits and multi-image combines with numbered roles, for edits that need a
trained LoRA or a seed, for a camera move given in degrees, and for a layer split. Past three
references, use Qwen Edit.

Two jobs have both lanes inside the family. A camera change goes to Multiangle (numbers, same image,
no other change) or to an instruction edit (a new view plus other changes). A layer split goes to
Layered; isolating one element goes to an instruction edit on a plain background.

Hard limits that send the job elsewhere, through `recommend` unless a skill above covers it:

- a region that must stay pixel-identical, or a mask-driven inpaint;
- a size outside the presets on Qwen Image, or above 2048 pixels a side on Qwen Edit;
- upscaling, background removal with real alpha, or vector output;
- views that must agree in shape for 3D work;
- dense or long copy, real logos, and non-English lettering.

Decide live: call `recommend` with `capability` (`txt2img` or `img2img`) and the user's own words.
It orders the purpose-built tools and the general-purpose models on measured data. A member too new
to be measured is not a weak one. When two candidates are close and the output matters, run one
same-input test at the cheapest settings. Unattended, only inside the task's budget or count;
otherwise report both prices.

## Worked example: swap a product from a second image

1. `recommend` with `capability="img2img"` and the user's request; follow its `next_step`, and stop
   on `no_match`. To run this family, `search` with `target="models"`, `query="qwen image"`,
   `public=true`, and read the names. Take the tier the user chose, else the standard one, e.g.
   `model_alibaba-qwen-image-3-0` (a live hit at authoring time: re-discover each session), and note
   the Pro hit beside it. Steps 2 to 7 run on that tier.
2. `model_schema_get` on the chosen id: the `images` cap, the `size` presets, the defaults.
3. `upload_asset` the scene (4:3) and the product photo (see the `scenario` skill).
4. `model_run` on the chosen id with `dry_run=true` and
   `parameters={"prompt": "Replace the kettle on the counter in image 1 with the teapot from image 2. Keep the teapot's shape, color, and pattern exactly as in image 2, at the size of the kettle. Match the light and shadows of image 1. Keep the counter, the window, the other objects, and the camera unchanged.", "images": ["asset_scene", "asset_product"], "negativePrompt": "extra objects, text, logo", "size": "1152*864", "promptExtend": false, "numOutputs": 2}`.
   Read `creativeUnitsCost`. Unattended, run only inside a budget or count the task states;
   otherwise report the price and stop.
5. Run it with `wait=false`, then `jobs_wait` on the job id, re-called with `pending_job_ids` on
   timeout. Never send a second `model_run` for the same take.
6. `asset_display` the takes next to both sources. Check the product's pattern, its scale, and the
   objects that had to stay.
7. If a neighbor moved, name it in the lock sentence and rerun. If the product drifted, say what to
   take from image 2 and nothing else.
8. Final: `model_schema_get` on the Pro member, then the same parameters and the original assets on
   it with `size: "2368*1728"` and `numOutputs: 1`, `dry_run=true` first, under the same unattended
   rule. Run it and `jobs_wait` as in step 5.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- Read width and height with `asset_get` against the `size` asked and against the source.
- Edit: put the result next to the source. The new object sits where the old one was (a teapot for a
  kettle, a little larger) and the rest is unchanged; for a drawn-mark edit the mark is gone too.
- Read printed text back at full size, only when text was asked.

## What you can control and keep consistent

- **Reference images by order** (Qwen Image `images` 1 to 3, Qwen Edit `referenceImages`): image 1
  is the target and sets the framing, the others are named sources, closed by a lock sentence; see
  "Prompting and references".
- **Trained LoRAs and a fixed seed** (Qwen Edit `loras`, `lorasScale`, `seed`): up to 6 trained
  styles or characters at a set strength, and repeatable comparisons when one thing changes.
- **Camera by numbers** (Multiangle `horizontalAngle`, `verticalAngle`, `zoom`): the same image from
  a stated angle, repeatable across a set.
- **Exclusions and literal wording** (Qwen Image `negativePrompt`, `promptExtend` off): keep things
  out and the prompt used as written.
- **Layer split** (Layered `numLayers`, `description`): 2 to 8 layers, split steered by a caption.

## Related skills

- `scenario-image-editing`: when an image must be upscaled without redrawing.
- `scenario-image`: for what image families share.

## Common mistakes

- Sending `referenceImages` to Qwen Image or `images` to Qwen Edit, or one image as a bare value:
  read the schema and pass an array. Layered is the exception, with a single `image`.
- Carrying `seed`, `loras`, `goFast`, or `width` to Qwen Image, or `negativePrompt` and `size` to
  Qwen Edit: the fields do not exist there.
- Leaving `size` at its square default on an edit: set the preset closest to image 1.
- Expecting the 2K rerun to match a 1K draft: without a seed it is a new take.
- Leaving `promptExtend` on for exact wording, or setting mode `agent` with reference images.
- Describing only the change: the whole image is regenerated, so subjects shift and colors move. Add
  the lock sentence. For pixel-exact areas, paste the edited region back over the original.
- Stacking references: faces blend, a person appears twice. Use fewer and chain the edits.
- Passing a reference with extras in it: mannequin hands or the style image's background carry over.
  Say "only the dress, ignore the mannequin", or "the drawing style only".
- Finishing on `goFast`: texture drops and takes converge. Use full steps for the final.
- Writing an edit instruction in Layered's `description`, or trusting a Multiangle back view of a
  subject shown from the front.
