---
name: scenario-pruna-image
description: "Use when generating or editing images with Pruna's P-Image models on Scenario via MCP: fast text-to-image drafts at a free pixel size, instruction edits and composites from up to 10 images, restyle, relight, outfit or text swaps, exact in-image text on posters or packaging, transparent cut-outs, garment try-on, or upscaling a still to 8 MP. Keywords: Pruna, P-Image, P-Image 2, P-Image Edit, P-Image Ideogram, P-Image Try-On, P-Image Upscale, txt2img, img2img, thinking, turbo."
license: MIT
---

# Scenario Pruna Image

## Overview

P-Image, Pruna's image family on Scenario, is five members with one job each: a text-to-image
generator, an instruction editor that also composes from several images, a text-rendering generator
with a reasoning dial, a garment try-on, and an upscaler. No member infers a mode from its inputs,
so pick the member by the job. These five return one image per run, and none exposes a mask, a
negative prompt, an output count, or an output format. P-Image 2 is covered below. The provider says
larger models may suit highly complex or reasoning-heavy tasks.

Treat `model_schema_get` as the contract. Rules below marked "to test" come from the provider's
guidance or from practitioner reports on related open-weight models, untested on Scenario at
authoring time: check the first output.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic image work: the
`scenario-image` skill; crops, composites, and other tool-model edits: the `scenario-image-editing`
skill; animating a still: the `scenario-pruna-video` skill; a portrait that speaks: the
`scenario-lipsync-avatars` skill. If a sibling skill named here is missing from your available
skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

The job decides the member (input names from the live schema):

| Job                                                      | Member           | Inputs that trigger it                                                               |
| -------------------------------------------------------- | ---------------- | ------------------------------------------------------------------------------------ |
| Text to image at a free pixel size                       | P-Image          | `prompt`, `width`, `height`                                                          |
| Text to image with exact words, posters, layouts         | P-Image Ideogram | `prompt` holding the words, `thinking`, `imageSize` or custom pixels                 |
| Change, add, remove, relight, restyle, swap text, outfit | P-Image Edit     | `referenceImages` with the source first, plus `prompt`                               |
| Compose one picture from several images                  | P-Image Edit     | `referenceImages`, each called "image 1", "image 2" in `prompt`                      |
| Dress a person in garments, optional repose              | P-Image Try-On   | `personImage`, `referenceImages` (garments), optional `referencePose` and `prompt`   |
| Enlarge a still                                          | P-Image Upscale  | `image`, `upscaleMode` with `target` or `factor`, `enhanceDetails`, `enhanceRealism` |

Limits and dials at authoring time:

| Member           | Size                                                              | Draft-to-final dial                  | Seed | Prompt rewrite                    |
| ---------------- | ----------------------------------------------------------------- | ------------------------------------ | ---- | --------------------------------- |
| P-Image          | `width` and `height`, 256 to 1440 px, multiples of 16             | pixel size                           | yes  | none                              |
| P-Image Ideogram | ratio plus `imageSize` 1K or 2K, or custom up to 2560 px and 6 MP | `thinking`, five levels; `imageSize` | yes  | `promptUpsampling`, on by default |
| P-Image Edit     | `aspectRatio` only; default `match_input_image` follows image 1   | `turbo`, on by default               | yes  | none                              |
| P-Image Try-On   | person image size kept (`preserveInputSize`, on by default)       | `turbo`, off by default              | yes  | none                              |
| P-Image Upscale  | `target` 1 to 8 MP, or `factor` 1 to 8 per side capped at 8 MP    | `target` or `factor`                 | no   | no prompt field                   |

Member ids do not share one prefix, so confirm each with `search` instead of rebuilding it.

Facts an agent guesses wrong:

- P-Image has no `aspectRatio` field, although its field text mentions one. Set `width` and `height`
  on every run; the default is 1216 by 832.
- On P-Image Ideogram, `imageSize` is ignored once `aspectRatio` is `custom`, and `width` and
  `height` become required.
- P-Image Edit needs at least one image: there is no text-only run.
- Every `prompt` caps at 2,048 characters.
- Image arrays stay arrays for one asset: a bare value is ignored.
- Variants are separate runs with different seeds.

## Draft low, finish once

- **P-Image Ideogram.** `thinking` and `imageSize` both move the price, and the default `thinking`
  is `high`, so state the level on purpose. Provider guidance: `very low` and `low` for drafts
  (`low` shows artifacts and fails hard text), `medium` for everyday work, `high` at 2K or
  `very high` for difficult, dense, or small text, `very high` for hero assets only. The provider
  calls the levels "not a strict worse-to-better ladder", and `high` can add detail nobody asked for
  to a vague prompt. Raise one step only when a named requirement failed.
- **P-Image.** Draft small to settle the prompt, then render the final size. A size change is
  reported to give a different image on the same seed (related model, to test), so choose the size
  before hunting seeds. Past 1440 px per side, finish through P-Image Upscale.
- **P-Image Edit.** Keep `turbo: true` for a simple single change. Set `turbo: false` for
  composites, text edits, and restyles: the schema recommends it for complicated tasks. At authoring
  time, a first composite run with `turbo: false` kept image 1's ratio and scene and added a contact
  shadow, but "about one quarter of the frame height" gave a bottle at 44 percent, and "keep the
  label from image 2" made it draw a label the source bottle did not have. The rerun that passed
  (about 28 percent of the height, no label) stated the size as a scene fact and the label as an
  exclusion, as in the worked example below. Name only what image 2 really has.
- **P-Image Try-On.** Each garment image adds cost. The schema advises against `turbo` with four or
  more garments, and recommends up to 6 garments although 11 are accepted.
- **P-Image Upscale.** Use it as a finisher on an approved image. Outputs of 5 MP or more cost more.
  `enhanceRealism` "can deviate more from the original", so leave it off when a face, a label, or a
  product must stay identical. The provider warns that both enhance switches amplify the flaws of a
  weak source. Feed the original file, never a pre-enlarged copy (to test).
- Run `dry_run=true` after any change to a dial above.
- For a repeatable image on P-Image Ideogram, set `seed` and turn `promptUpsampling` off once the
  prompt is final: whether the rewrite is stable across runs is to test.

## Prompting by member

**P-Image.** Provider formula: subject, behavior, style, environment, in 20 to 50 concrete words.
Describe what should be seen instead of negating what should not. Route dense readable text to
P-Image Ideogram.

**P-Image Ideogram.** Put every word that must appear in double quotes, say where each block goes,
and keep the copy short with fewer and larger text elements. Leave `promptUpsampling` on for a
natural-language prompt and still quote the exact strings: a rewriter given no quoted text is
reported to invent names and dates (related model, to test). For dense or small text, move to 2K and
a higher `thinking` level. When one word stays misspelled across seeds, swap it for a simpler word
before rerolling (to test).

**P-Image Edit.** Provider formula: the modification, its target, then what is preserved.

- Write "Change [one thing]. Keep [identity, pose, lighting, background] identical." and repeat the
  keep line on every round.
- Make one change per run. Chain edits by passing each output back as image 1.
- Name the source element in plain nouns and avoid pronouns.
- For text, quote both strings: `Replace "OPEN" with "CLOSED", same letter style, size and place`.
  Regenerate a dense multi-panel layout instead of editing it.
- For several images, image 1 is the one edited and sets the ratio. Give every other image a role by
  number: "the person from image 1 wears the jacket from image 2".
- The provider documents 1 to 5 input images and the schema accepts 10. Images past the fifth are to
  test, so send the smallest set.

Practitioners report these on a related open-weight model, each untested on Scenario at authoring
time: check the first output.

- A bare "remove X" gets filled with new content. Describe the surface that remains: "a clean, plain
  dark green wooden panel with no letters".
- An element named in the prompt but absent from the source gets drawn, or its color leaks.
- For a full restyle, name the style first and end with "same pose, same layout, same framing". A
  list of objects to keep held those objects in the old style.
- An edit redraws the whole image, so pose and small details can drift. Compare with the source.
- There is no mask. A local edit is a chain: crop the region, edit the crop, composite it back (see
  `scenario-image-editing`).
- An `aspectRatio` other than the source's is accepted, and the schema does not say whether the
  frame is extended, redrawn, or cropped. Test it before using it as an outpaint.

**P-Image Try-On.** Leave `prompt` empty for flat-lay or packshot garments. Set it only for garments
worn by a model or for multi-item photos, naming the color, the garment, and the image number. Send
one garment per category. The provider rates tops, outerwear, dresses, and bottoms as reliable,
underwear, headwear, neckwear, bags, and jewelry as moderate, footwear as variable, and eyewear,
gloves, handheld items, and stacked bracelets as unsupported. The person image caps the quality. At
authoring time, with `turbo: false` and the input size preserved, closures, base layers, and
metallic fabric were the usual failures: route those to a general-purpose editing model.

## When to pick this family, when to look elsewhere

Hard limits decide first:

- Outside P-Image 2: one image per run, no mask, no negative prompt, no transparent background.
- 1440 px per side on P-Image, 6 MP on P-Image Ideogram, 8 MP through P-Image Upscale.
- No size control on P-Image Edit beyond the ratio. Read the delivered size with `asset_get`.
- No reference image on the two generators, so a look held across images goes through P-Image Edit.

Each job then has two lanes. The purpose-built lane is a member with fixed inputs for the job
(try-on, upscale, text rendering), suited to volume and to one step of a pipeline. The
general-purpose lane is a frontier image model that generates and edits from many references in one
call. Call `recommend` with capability `txt2img` for generation or `img2img` for edits, try-on, and
upscaling, passing the user's own words, and let it order the candidates. A model too new to be
measured is not a weak one. When two candidates are close and the output matters, run the same input
on both and compare.

## P-Image 2

It generates and edits. Confirm its id with `search` and its fields with `model_schema_get`. Tested
at authoring time:

- **Pick it for** exact new text, product and packaging shots, one simple edit per run, transparent
  cut-outs, and fast drafts.
- **Split** a multi-change edit into one change per run, and keep references few.
- **Route** existing-text edits, relighting, style references, busy or 2D scenes, and poster
  callouts to the general-purpose lane above.

Details and example prompts: [references/p-image-2.md](references/p-image-2.md).

## Worked example: a product placed into a scene

1. `search` with `target="models"`, `query="p-image"`, `public=true`. Take the edit member, e.g.
   `model_p-image-editing` (a live hit at authoring time: re-discover each session). Stop and report
   on `no_match`.
2. `model_schema_get` with that id: field names, the `turbo` default, and the ratio list.
3. `upload_asset` the scene photo and the product photo (see the `scenario` skill) for two asset
   ids.
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"referenceImages": ["asset_scene", "asset_product"], "prompt": "Place the perfume bottle from image 2 on the marble counter in image 1, left of the sink. The bottle is small in the frame: its height is about one quarter of the image height, with a wide area of empty counter around it. Keep the bottle's shape and cap from image 2 exactly, with no label and no text added. Light it from the window on the right like the rest of image 1, with a small contact shadow under the bottle. Keep everything else in image 1 identical.", "turbo": false, "aspectRatio": "match_input_image", "seed": 1}`.
   Unattended, run it only inside a count or budget the task states; otherwise report the estimate
   and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the result beside image 1. Check the scale, any invented label or text, and
   anything that moved in the scene. Fix one thing per follow-up run, with the output as the new
   image 1.
7. For a larger file, find P-Image Upscale the same way, `model_schema_get` it, and run it on the
   approved image with `{"image": "asset_result", "upscaleMode": "target", "target": 4}` and both
   enhance switches off, `dry_run=true` first, under the same unattended rule.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `asset_get` the output: Edit with `match_input_image` keeps image 1's ratio; compare the size.
- Look for text or labels on the object that image 2 does not have.
- Measure the placed object against the frame (bounding box height over image height) instead of
  trusting the prompt's fraction, only when the brief gives a size.

## What you can control and keep consistent

- **Numbered images** (`referenceImages`, up to 10, Edit): image 1 is edited and sets the ratio, the
  others play a stated role; chaining outputs as image 1 holds a scene across changes.
- **Person, garments and pose** (`personImage`, up to 11 garments in `referenceImages`,
  `referencePose`, Try-On): one person dressed in each outfit, or reposed.
- **Pixel size** (`width`, `height`, 256 to 1440 px, P-Image): one exact size for every image of a
  set.
- **Text care and repeatability** (`thinking`, `seed` with `promptUpsampling` off, Ideogram): trade
  speed for layout and spelling, then fix the final prompt.
- **Upscale fidelity** (`upscaleMode`, `enhanceRealism` off, Upscale): a megapixel target or factor
  that keeps faces and labels identical.

## Related skills

- `scenario-flux-image`: when objects must be placed by bounding box or a control image must fix the
  layout.
- `scenario-z-image`: when a layout or a pose must be locked by an edge, depth or pose map.
- `scenario-gemini-image`: when an edit needs a mask.
- `scenario-product-shots`: when a product image is the deliverable.

## Common mistakes

- Sending `aspectRatio` to P-Image: the field does not exist there. Set `width` and `height`.
- Setting `imageSize: "2K"` together with `aspectRatio: "custom"`: the size is ignored.
- Leaving `thinking` on its `high` default for drafts, or jumping to `very high` before a lower
  level failed on something specific.
- Running P-Image Edit with no image, or with a bare asset id where the schema wants an array.
- Asking for several changes in one edit run.
- Leaving `turbo` on for a composite or a text edit.
- Turning `enhanceRealism` on for a face or a product that must stay identical.
- Upscaling a rejected image to rescue it: the upscaler does not fix a weak source.
- Writing a prompt for flat-lay garments on P-Image Try-On, or sending eyewear, gloves, or handheld
  items.
