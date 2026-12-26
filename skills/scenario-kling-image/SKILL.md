---
name: scenario-kling-image
description: "Use when generating or editing images with Kling models on Scenario via MCP: text-to-image up to 8K, an ordered series of related images from one prompt, instruction edits and composites from tagged reference images, elements that keep a character or object consistent, start frames and element views for Kling video, or a full webpage or product detail page as one tall image. Keywords: Kling V4 Text to Image, Image to Image, Long Image, Kuaishou, @Image1, @Element1, img2img, storyboard."
license: MIT
---

# Scenario Kling Image

## Overview

Kling image members on Scenario split by input. One generates from text alone. One requires
reference images and does everything that starts from a picture: edit by instruction, compose from
tagged references, and hold a character or object through elements. One designs a webpage or a
product detail page and returns it as a single tall image. The first two can also return an ordered
series of related images in one run. Discover members with `search` and treat `model_schema_get` as
the contract.

Kling video members, including what to do with a start frame or an element once it exists: the
`scenario-kling` skill. Connection and the core loop: the `scenario` skill in this repo;
model-agnostic image work: `scenario-image`; a same-input test against another family:
`scenario-model-comparison`. If a sibling skill named here is missing from your available skills,
load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Jobs by the input that triggers them (member names and caps at authoring time):

| Job                              | Input that triggers it                         | Member                        |
| -------------------------------- | ---------------------------------------------- | ----------------------------- |
| Generate from text               | `prompt` alone                                 | Text to Image                 |
| Edit by instruction              | `referenceImages`, cited as `@Image1`          | Image to Image                |
| Compose from several references  | `referenceImages`, each cited by its tag       | Image to Image                |
| Hold a character or object       | `elements`, cited as `@Element1`               | Image to Image                |
| Ordered series of related images | `resultType: "series"` plus `seriesAmount`     | Text to Image, Image to Image |
| Design a website page            | `skill: "webpage"`, optional style and subject | Long Image                    |
| Design a product detail page     | `skill: "ecommerce"` plus 1 to 3 `images`      | Long Image                    |

Member contracts:

| Member         | Image inputs                       | Sizing                                 | Per run                     |
| -------------- | ---------------------------------- | -------------------------------------- | --------------------------- |
| Text to Image  | none                               | `resolution` 2K, 4K, 8K; `aspectRatio` | 1 to 9, or a series of 2-10 |
| Image to Image | 1 to 10 required; up to 7 elements | same; `auto` follows the inputs        | same                        |
| Long Image     | per `skill`, see below             | `resolution` 1K or 2K sets the width   | one page                    |

- No member takes a mask, a seed, or a negative prompt.
- Image to Image cannot run from text alone: `referenceImages` needs at least one entry, even when
  an element carries the subject. Images and elements together cannot exceed 10.
- Input images need 300 px per side, a ratio between 0.4 and 2.5, and 30 MB or less.
- `numOutputs` applies to `resultType: "single"` and returns independent takes. `seriesAmount`
  applies to `"series"` and is a string. `"auto"` is billed as the maximum count: set the number.
- Every image is billed, and reference images and elements are cost inputs. The schema states that
  4K and 8K cost more per image than 2K. `dry_run` the exact payload.

## Tag every reference

One field, `referenceImages`, holds the picture to edit and the pictures to draw from. The prompt
decides which is which, by tag: `@Image1` is the first entry of the array, `@Image2` the second.

- State the role of each tag: "Replace the jacket of the woman in @Image1 with the jacket from
  @Image2. Keep her face, pose, and the street behind her."
- An element is a `frontalImage` plus 1 to 3 `referenceImages` of other angles, both required. Cite
  it as `@Element1`, in the order of the `elements` array.
- With one photo of the subject, pass it in `referenceImages` and tag it. An element needs at least
  two views.
- The element shape is the same on the current video members. Build the views once here, then reuse
  them there (`scenario-kling`).
- For a start frame, set `aspectRatio` to the ratio of the clip: image-led video modes take their
  ratio from the frame.

The prompt guidance below comes from practitioner reports on previous members of this family. It was
not run on Scenario at authoring time: check the first output before a batch.

- Build a text prompt in four blocks, in order: subject, action, setting (place, scenery, light),
  style (mood and look).
- For a recurring character, first generate a neutral still: standing, facing forward, plain
  background. Then reference it and write only the new scene.
- Keep the prompt consistent with the references. A prompt that names a subject or place absent from
  every image works against them.
- To restyle, add a style picture to `referenceImages` and name it: "in the style of @Image2".

## Series or separate takes

- Use `numOutputs` to choose among takes of one image.
- Use a series when the images belong together and their order matters: storyboard beats, the views
  of one object, a set that keeps one design. Describe each image in turn (untested wording at
  authoring time).
- A series on Image to Image keeps the tagged references and elements across the set.
- Draft at 2K. Move to 4K or 8K only for the keeper.

## Long Image is a page designer

Long Image returns a laid-out, multi-section page as one tall picture. It is not HTML, and it is not
a general image generator: send posters, stills, and single compositions to the other two members.

- `webpage` (default): describe the page section by section. Optional `styleImage` (cited as
  `@StyleImage`, sets the visual and layout style) and `subjectImage` (`@SubjectImage`, the subject
  the page is built around). `images` and `length` do not apply.
- `ecommerce`: 1 to 3 product `images`, cited as `@Image1` to `@Image3`, are required. `length` is
  `short`, `medium`, or `long`, by number of sections. `styleImage` and `subjectImage` do not apply.
- There is no aspect ratio. `resolution` sets the width, and the page length sets the height.
- Readable copy on the page is not stated by the schema. Read the first output at full size before
  relying on it.

## When to pick this family, when to look elsewhere

Text to Image and Image to Image are the general-purpose lane: one prompt and optional tagged
references for most generation and editing. Long Image is purpose-built: a fixed kind of output.

Run `recommend` with `txt2img` or `img2img` and the user's own words before committing. A member too
new to be measured is missing from its answer, not judged weak. When two picks are close and the
output matters, run one same-input test (`scenario-model-comparison`).

Hard limits that send the request elsewhere (run `recommend` with the capability named):

- An edit confined to a mask, or an extension to an exact canvas: `img2img`.
- Every untouched pixel returned identical: composite the edit back over the source.
- A transparent background: `img2img` for a cutout.
- A reproducible result from a seed, or a negative prompt: `txt2img`.
- Upscaling an existing image without redrawing it: `img2img`.
- A page as code, or a page longer than the longest `length`.

## Worked example: a four-beat series with one character

A storyboard needs four ordered stills of one heroine in a market street. Three views of her exist
(front, side, back), plus one picture of the street.

1. `recommend` with `capability="img2img"` and the user's request as `prompt`. Continue here when a
   Kling member is among the picks or the user asked for Kling. Stop and report on `no_match`.
2. `model_schema_get` on the reference member, e.g. `model_kling-v4-i2i` (a live hit at authoring
   time: re-discover each session with `search`). Confirm the `elements` shape, the `seriesAmount`
   values, and the bounds of `referenceImages`.
3. `upload_asset` the four pictures (see the `scenario` skill) for their asset ids.
4. `model_run` with `dry_run=true` and
   `parameters={"prompt": "@Element1 in the market street of @Image1, late afternoon, warm light, film still. Image 1: wide shot, she enters the street. Image 2: medium shot, she stops at a fruit stall. Image 3: close-up, she looks over her shoulder. Image 4: wide shot from behind, she walks away.", "referenceImages": ["asset_street"], "elements": [{"frontalImage": "asset_front", "referenceImages": ["asset_side", "asset_back"]}], "resultType": "series", "seriesAmount": "4", "resolution": "2K", "aspectRatio": "16:9"}`.
   Unattended, run only inside a budget or count the task states. Otherwise report the price and
   stop.
5. Run the same call with `wait=false` (unattended, only inside the stated budget), then `jobs_wait`
   on the job id. On timeout, call it again with `pending_job_ids`, never a second `model_run`.
6. `asset_display` the four images in order. Check her face and outfit against the element, the
   street against `@Image1`, and the order of the beats.
7. If one beat is wrong, rerun that beat alone with `resultType: "single"` and the same references,
   `dry_run` first under the same budget rule. There is no seed, so a rerun of the series is four
   new images.
8. `asset_download` the approved stills, or pass each one on as a start frame (`scenario-kling`).

## Replaced members

| Old member in a request       | Use instead       |
| ----------------------------- | ----------------- |
| Kling V3 or O3 Text to Image  | V4 Text to Image  |
| Kling V3 or O3 Image to Image | V4 Image to Image |

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- Count the returned assets against the beats described and `asset_get` the size and ratio.
- Look at the set once for the same character across images: face, hair, clothes colors.
- With an element or a location reference, check that the character stands in that location and that
  the style matches. At authoring time, a flat vector character in a photographic street came back
  unblended.

## What you can control and keep consistent

- **Tagged references** (`referenceImages`, cited `@Image1` and on, Image to Image): each picture's
  role stated in the prompt, for edits and compositions; see "Tag every reference".
- **Elements** (`elements`, a frontal image plus 1 to 3 views, cited `@Element1`, Image to Image):
  one character or object held across images and Kling video.
- **Series** (`resultType: "series"`, `seriesAmount` 2 to 10, Text to Image and Image to Image): an
  ordered set in one run that keeps references and elements; see "Series or separate takes".
- **Frame shape** (`aspectRatio`, `resolution`): one ratio across a set, or the ratio of the clip a
  start frame feeds.
- **Page design** (Long Image `styleImage` and `subjectImage` for `webpage`, `length` for
  `ecommerce`): the page follows one look and one subject, with a set number of sections.

## Related skills

- `scenario-kling`: when a generated image becomes a start frame or element for Kling video.
- `scenario-seedream`: when character sheets or a set of related images from another family are
  wanted.
- `scenario-wan-image`: when the still is a first frame for Wan video, or a consistent set comes
  from one prompt.
- `scenario-storyboards`: when the series is a storyboard whose beats and shots must be planned
  first.
- `scenario-image`: for what image families share.

## Common mistakes

- **Sending an element with no `referenceImages` at the top level**: the field is required. Add the
  location or one view of the subject.
- **An element with only a frontal image**: it needs 1 to 3 other views. Tag a single photo as
  `@Image1` instead.
- **Untagged references**: an image the prompt never cites has no stated role. Cite every one.
- **`seriesAmount` as a number, or left on `"auto"`**: it is a string, and `"auto"` is billed as the
  maximum count.
- **Expecting a set from `numOutputs`**: those are independent takes. Use `resultType: "series"`.
- **Asking Long Image for a poster or a still**: every output is a multi-section page.
- **Mixing the two page modes**: `images` belongs to `ecommerce`, `styleImage` and `subjectImage` to
  `webpage`.
- **Passing one image as a bare string**: array fields ignore a bare value.
- **Going straight to 8K**: approve at 2K first.
