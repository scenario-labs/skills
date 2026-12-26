---
name: scenario-ltx-editing
description: "Use when changing an existing video with LTX models on Scenario via MCP: retake a time range, replace a spoken line or sound, extend a clip forward or backward, carry edited frames through a shot, render a 3D layout, playblast or CG render to a finished or photoreal shot, reframe without cropping, upscale to 4K or 8K, clean plate, alpha matte, day to night, colorize, deblur, restore, add water, SDR to HDR, blend a composite. Keywords: LTX Retake, Extend, Shot Edit, Render to Real, V2V."
license: MIT
---

# Scenario LTX Video Editing

## Overview

The LTX editing members on Scenario are fixed-job tools: each takes one existing clip and does one
thing to it. Pick the member by the job, then read its contract with `model_schema_get`: source
caps, output caps and the prompt each one expects differ member by member. Find them with `search`
(`target="models"`, `query="ltx"`, `public=true`).

Making a new clip (text, first frame, audio-driven, reference sheet) belongs to the `scenario-ltx`
skill. Deterministic operations (cut, split, concat, frame export, grade, chroma key) belong to the
`scenario-video-editing` skill, and joining clips with sound to `scenario-video-assembly`.
Connection and the core loop: see the `scenario` skill. If a sibling skill named here is missing
from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Jobs that regenerate or add footage (field names from the live schema):

| Job                         | Member           | Inputs that trigger it                                                       |
| --------------------------- | ---------------- | ---------------------------------------------------------------------------- |
| Redo a time range           | Retake (Pro)     | `video` + `prompt` + `startTime` + `duration` + `retakeMode`                 |
| Redo a time range, seeded   | Retake (22b)     | `video` + `prompt` + `startTime` + `endTime`; `replaceVideo`, `replaceAudio` |
| Add footage before or after | Extend Video     | `video` + `duration` (seconds added) + `extendMode`; `prompt` optional       |
| Carry an edited frame       | Shot Edit        | `video` + `keyframeImages` + `prompt`; `keyframeTimes`, `editStrength`       |
| CG or game render to real   | Render to Real   | `video`; optional `image` (look), `prompt`, `intensity`                      |
| Layout or playblast to shot | Layout to Render | `referenceVideos` + `prompt`; `firstFrameImage` (look and first frame)       |
| Blend a rough paste-up      | Compositing      | `video`; `prompt` optional                                                   |

Jobs with a fixed transform. All take a one-item `referenceVideos` array except the last two, which
take `video`:

| Job                     | Member                             | Prompt                         | Source cap  | Output fits   |
| ----------------------- | ---------------------------------- | ------------------------------ | ----------- | ------------- |
| Remove the people       | Clean Plate                        | the empty scene                | 5.33 s      | 1920x1920     |
| Matte for compositing   | Alpha Gen                          | none                           | 6.33 s      | 1920x1088     |
| Day to night            | Day to Night                       | the night look                 | 4.33 s      | 768x768       |
| Add water               | Water Simulation (Distilled, Full) | `ADD WATER` template           | 4.04-8 s    | 1920x1920     |
| Color a clean B&W clip  | Colorization                       | `COLORIZE` template            | 5.33 s      | 1920x1920     |
| Refocus                 | Deblur                             | `DEBLUR` template              | 5.33 s      | 1920x1920     |
| Compression repair      | Decompression                      | `ENHANCE QUALITY` template     | 5.33 s      | 1920x1920     |
| Damaged archive film    | Restore                            | the template, filled in        | 2.04-4.33 s | 960x960       |
| Add fine texture        | Refine Details                     | optional, generic detail terms | 10.33 s     | 1024x1024     |
| HDR frames for grading  | SDR to HDR                         | none                           | 21 s        | source size   |
| Upscale to a named size | Video Upscale                      | none                           | about 100 s | 1080p, 4k, 8k |
| New aspect ratio        | Video Reframe                      | none                           | 60 s        | 720p, 1080p   |

Rules the tables do not show (authoring-time figures, re-read each session):

- `referenceVideos`, `firstFrameImage`, `keyframeImages` and `keyframeTimes` are arrays even for one
  value.
- The templates are in each prompt field's description. Copy the template whole and fill the
  bracketed parts; the capitalized trigger stays.
- On the `referenceVideos` tools the output length is rounded down to a multiple of 8 frames plus
  one, and an output larger than the cap comes back smaller. A longer source has to be cut first
  (`scenario-video-editing`), and each join checked after reassembly.
- These schemas say nothing about sound. Keep the source track and lay it back over the result
  (`scenario-video-assembly`) when it matters. Retake and Render to Real state their own audio
  behavior.
- "Full" members add `negativePrompt` to their "Distilled" twin. Every `referenceVideos` tool takes
  `seed`.
- Video Upscale defaults to `4k`, and its length cap shrinks as the target grows. Set `resolution`
  on every run. Route only to members a public `search` returns.
- Alpha Gen returns a black and white matte (subject white), not a transparent video, and picks the
  subject by itself. SDR to HDR returns a zip of 16-bit OpenEXR frames plus an SDR preview.
- Video Reframe keeps the original whole and generates around it. `anchor` places it; away from
  `center` the original cannot be enlarged more than 2x. Nothing directs what fills the new area.

## Retake and extend

**Retake** regenerates one section and returns everything outside it unchanged. The change is
located in time only: no mask, nothing held inside the section.

- Select only the span where the defect occurs and reissue roughly the prompt that made the clip.
- The section rejoins the original at both ends. Write events that enter and leave ("a whale swims
  past behind her"). **Write the whole section, not only the event.**
- At authoring time, on a 2 s section of a 5 s Pro clip, a prompt naming only the event ("a cyclist
  rides past behind the man, bell rings") returned the original action with no cyclist. Restating
  the whole scene (the man keeps walking, the cyclist crosses and leaves, a bell rings once, street
  ambience continues) showed the cyclist with no jump at either join. The requested bell was not
  heard.
- Pro member: `retakeMode` picks `replace_audio`, `replace_video` or `replace_audio_and_video`
  (default). The prompt carries new sound or dialogue, a line in quotation marks. Sections run from
  2 s to about 21 s. The bill follows the whole clip's length, the source is capped at 32 MB at
  authoring time, and the output is 1920x1080 or 1080x1920: another shape is center-cropped.
- 22b member: the section is `startTime` to `endTime`, with `seed`, `negativePrompt` and a
  `distilled` switch for a faster pass. Cost follows the range. `enhancePrompt` defaults to true;
  turn it off when the prompt holds a quoted line.
- A new line of dialogue is typed, never supplied: no member here syncs lips to an audio file on
  existing footage. For that, run `recommend` with `video2video` and the user's words.

**Extend Video** adds 2 to 20 whole seconds before (`extendMode: "start"`) or after (`"end"`) a clip
of at least 3 s. `duration` is the footage added, not the total.

- Describe the next actions only. Without a prompt the clip just continues.
- A clip that is not 16:9 or 9:16 is center-cropped to one of them. Conform the source first.
- Practitioners report that a camera angle change asked by prompt alone during an extension does not
  appear (untested on Scenario at authoring time). Cut to a new shot generated apart, with the
  `scenario-ltx` skill.
- Read the delivered length off `asset_get` before chaining a second extension.

## Carry an edited frame through a shot

Shot Edit applies a change you have already painted into one or more stills. The instruction alone
does nothing.

1. Export the frame with `model_scenario-video-to-image-seq`, the platform's one frame-export tool
   (see `scenario-video-editing` for frame order).
2. Edit that frame with an image editing model (`recommend` with `img2img`). Keep the clip's aspect
   ratio and everything outside the edit as in the source.
3. Run Shot Edit with `video`, `keyframeImages` and one short `prompt` that starts with a verb: add,
   remove, replace or relight. One frame is taken as the first frame; for several, give
   `keyframeTimes` in seconds in the same order.
4. Tune `editStrength` (0.5 to 1.5, default 1) when the change is too faint or spills.

The source must be constant 20 to 30 fps, at most 241 frames and 1920x1080 at authoring time. A
whole-figure swap is the limit case of "keep everything outside the edit": test it short first.

## Renders and layouts to finished shots

- **Layout to Render** takes a gray blockout, layout or playblast and renders the whole picture,
  keeping motion and camera. Build only enough geometry for camera, composition and perspective.
  `firstFrameImage` is the look and also the first frame, so make it match the layout's opening
  frame: a style frame painted over that frame works. Write one or two sentences describing the
  finished shot, without the words "clay", "3D" or "Unreal".
- **Render to Real** takes a finished CG, 3D or game render and pushes it one way, toward photoreal.
  `intensity` sets how far (`light`, `strong`, `strong-v2`). `image` sets the look of the opening
  frame; keep it close to the render's first frame. Practitioners open the prompt with the `3DREAL`
  trigger and "make it photorealistic", then one sentence with subject, action and the debris or
  particles expected. The result follows the quality of the source animation.
- Render to Real sizes: `720p` holds about 6 s and `480p` about 15 s. Length is `numFrames` over
  `framesPerSecond`. `enableDetailRefine` doubles width and height in a second pass and costs much
  more: draft with it off.

Neither is a free restyle to any look, and neither transfers motion from a pose or depth map.

## When to pick this family, when to look elsewhere

Read the request against the hard limits first:

- An edit from a text instruction alone has no member here. Shot Edit needs an edited frame; Retake
  changes a span of time, not a region.
- The `referenceVideos` tools take 4 to 10 s and several return small frames. A delivery-size or
  long clip needs chunks, or another instrument.
- Relight means day to night only; removal means people only; added elements mean water only.

Then weigh the two lanes. These purpose-built tools have a fixed output and a narrow contract, which
suits a pipeline step or volume: a matte, a clean plate, EXR frames, an exact aspect ratio. A
general-purpose frontier video model edits from a source clip plus an instruction in one call and
decides more by itself. Call `recommend` with `video2video` and the user's own words. Ask with the
capability of the input you really hold (an edit that starts from one frame can be asked as
`img2video`), and read the whole list: purpose-built members can sit well below the top. Test close
pairs on the same clip. A model the user has already approved is a reason to stay on it.

## Check the result

Use what the job returns, then one local look at the file; run a heavier check only when the brief
depends on it.

- `ffprobe`: length equals the source (5.0 s in, 5.03 s out at authoring time), size 1920x1080 or
  1080x1920, audio stream.
- Look: frames every 0.5 s into one contact sheet to see the added event.
- Section only: a frame difference to the source (resized to the output size) stays at the baseline
  outside `startTime` to `startTime + duration` and rises inside. Only when the brief limits the
  edit to a window.
- Added sound (bell, speech): listen to one take, only when the brief depends on it; speech can be
  transcribed locally.

## Worked example: retake a faulty two seconds

A 10 s clip is good except from 4 s to 6 s, where a hand deforms.

1. `search` with `target="models"`, `query="ltx"`, `public=true`. Two retake members are in the
   hits, Pro and 22b (see "Retake and extend").
2. `model_schema_get` with the chosen id. This run uses the Pro member.
3. Check the source with `asset_get`: at least 3 s, under the size cap, 16:9 or 9:16.
4. `model_run` with that `model_id`, `dry_run=true`, and the exact
   `parameters={"video": "asset_clip", "prompt": "She lifts the cup with her right hand, takes a slow sip and sets it back on the saucer. Soft cafe ambience, the cup clinks on the saucer.", "retakeMode": "replace_audio_and_video", "startTime": 4, "duration": 2, "aspectRatio": "auto"}`.
   Re-estimate after any change to the source or the section. Unattended, run the billed step only
   inside a budget or count the task states; otherwise report the `dry_run` price and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`. On `no_match`, stop and report.
6. `asset_display` the result. Watch both joins, at 4 s and 6 s, with sound.

## What you can control and keep consistent

- **Time window** (Retake `startTime` with `duration` or `endTime`, `retakeMode`): redo one span,
  picture, sound or both, the rest returned as is; see "Retake and extend".
- **Added footage** (Extend `extendMode`, `duration`): 2 to 20 s before or after the clip.
- **Edited frames** (Shot Edit `keyframeImages`, `keyframeTimes`, `editStrength`): a change painted
  on stills carried through the clip at chosen seconds; see "Carry an edited frame through a shot".
- **Look and opening frame** (Render to Real `image`, `intensity`; Layout to Render
  `referenceVideos`, `firstFrameImage`): motion and camera kept, look set by one frame.
- **Framing** (Video Reframe `anchor`, `aspectRatio`): where the original sits in the new shape.

## Related skills

- `scenario-segmentation`: when a mask video, matte or chroma key is the deliverable.
- `scenario-runway`: when the edit is a text instruction on the clip: swap an outfit, change the
  weather, remove an object.
- `scenario-luma-video`: when footage is restyled or relit with motion kept, or HDR is needed for
  grading.
- `scenario-video-assembly`: when the edited shots are joined with sound.
- `scenario-video`: for what video families share.

## Common mistakes

- Sending Shot Edit an instruction with no edited frame, or an edited frame at another aspect ratio.
- Using Retake for a change that must persist to the end of the clip: the section rejoins the
  original. Set the section to run to the end, or regenerate the shot.
- Reading Extend's `duration` as the total length.
- A bare asset id where the schema says array: the reference is ignored.
- Paraphrasing a template prompt and dropping its trigger word.
- Feeding a 1080p clip to Day to Night, Restore or Refine Details and expecting 1080p back.
- Expecting a cut-out from Alpha Gen: it returns the matte, and the key is pulled in a compositor.
- Asking Clean Plate to remove an object: it removes people, and its prompt describes the empty
  scene, not what to take out.
- Using Layout to Render's look image as a free style reference: it lands on the first frame.
- Leaving Video Upscale on its default target for a long clip: the length cap follows the target.
- Trusting a generative upscale or detail pass on faces and text: lighting, faces, and source text
  can be reinterpreted. Use it for softness and check both.
- Using Deblur for motion blur or camera shake: its template names defocus only.
