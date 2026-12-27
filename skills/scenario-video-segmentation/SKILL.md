---
name: scenario-video-segmentation
description: "Use when a clip must be cut apart on Scenario via MCP: a mask video of a named object, tracking several objects, removing a video background, a subject on transparency for compositing, keying a green or blue screen, an alpha matte, or splitting footage into layers. Keywords: segment video, SAM 3.1 Video, rotoscope, roto, matte, mask video, chroma key, green screen, WebM alpha, ProRes 4444, transparent video."
license: MIT
---

# Scenario Video Segmentation

## Overview

These members turn one clip into a mask video, a subject on transparency, or separate layers. Pick
from what the user can name and from what the edit needs back. Two facts decide most runs: only text
selects an object in a video, and MP4 cannot carry transparency.

Find members with `recommend` (`capability="video2video"` plus the user's own words), or with
`search` when the member is known by name. Read `model_schema_get` as the contract. Names and caps
below are from live schemas at authoring time.

Connection and the core loop: see the `scenario` skill. Trimming, grading and re-encoding:
`scenario-video-editing`. If a sibling skill named here is missing from your available skills, load
it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

| Need                         | Member                                                        |
| ---------------------------- | ------------------------------------------------------------- |
| Mask video of a named object | SAM 3.1 Video                                                 |
| Main subject on transparency | Pixelcut Video Background Removal, Video Foreground Extractor |
| Main subject and its mask    | Video Foreground Extractor, `outputMask: true`                |
| Solid color keyed out        | Video Chroma Key                                              |
| Alpha matte, nothing to name | LTX-2.5 Alpha Gen                                             |
| Several layers from one clip | Video to Layers                                               |
| Brightness to a mask         | Scenario Video to Mask                                        |

## A named object: SAM 3.1 Video

- `videoPromptingText` is required and is the only selector. No point, box or mask field exists. Use
  a noun phrase of at most 120 characters.
- It tracks every match, up to `videoMaxNumObjects` (1 to 16, default 16), and returns one mask
  video per object.
- `videoDetectionThreshold` (default 0.5): lower finds more and is less precise.
- `applyMask: true` paints the rest black. It does not make it transparent.

To follow one person among several, name what sets them apart ("woman in red jacket") and lower
`videoMaxNumObjects`. A selection by click is a gap to report.

## The main subject, with alpha

- **Pixelcut**: `background` transparent, a preset color, or `custom` with three channel values.
- **Foreground Extractor**: `model` (Light by default, Heavy for accuracy, Matting for soft edges,
  Portrait for people), `operatingResolution`, `videoOutputType`.
- At authoring time Pixelcut held a subject from its first frame. Foreground Extractor found it a
  second late in Matting mode.
- Ask for WebM VP9 first. ProRes 4444 also carries alpha, but stalled on Foreground Extractor at
  authoring time where WebM completed.

## A solid backdrop: Video Chroma Key

- One clip up to 60 s and 500 MB.
- Leave `keyColor` empty to detect green or blue from the borders of the first frames, or pass the
  hex code.
- `tolerance` sets how far from the key a pixel can be. `softness` sets the edge band.
  `spillSuppression` removes the color cast. `edgeShrink` erodes when positive.
- WebM and MOV keep alpha. MP4 needs `backgroundColor`.
- Over 60 s, split the clip first, key every part with the same settings, then check that the join
  keeps alpha. Deliver the parts when it does not.

## Mattes, layers, conversions

- **LTX-2.5 Alpha Gen**: `referenceVideos`, an array of one clip, up to 6.33 s and 100 MB. No
  prompt. The output can be up to 0.3 s shorter than the source: check the length before
  compositing.
- **Video to Layers**: `separationInstruction` says how to divide the clip, not what it shows.
  `maxLayers` 1 to 10 moves the price.
- **Video to Mask**: detects nothing. It converts the brightness of an opaque `file` into a mask:
  use `sourceChannel` `luminance`. The schema lists `alpha`, but the backend rejects it, and `auto`
  did not read alpha in tests. `threshold` runs 0 to 255 (unset keeps the grays), `invert` flips the
  result.

## Worked example: a mask video of one jacket

1. `search` with `target="models"`, `query="sam video"`, `public=true`, e.g.
   `model_meta-sam-3-1-video` (a live hit at authoring time: re-discover each session). No hit: stop
   and report.
2. `model_schema_get` with that id: `videoPromptingText` is required, and no point or box field
   exists.
3. `upload_asset` the clip once (see the `scenario` skill).
4. `model_run` with `dry_run=true` and
   `parameters={"video": "asset_clip", "videoPromptingText": "red jacket", "videoMaxNumObjects": 1, "applyMask": false, "seed": 7}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
5. Repeat with `wait=false`, then `jobs_wait` on the job id, re-called with `pending_job_ids` on
   timeout, never a second `model_run`.
6. `asset_download` the mask video. At authoring time SAM returned the object white on black, with
   hard edges and no motion blur: plan a feather. Check three frames: which side is white, the edge
   on fast motion, a second jacket picked up. Raise `videoDetectionThreshold` when extras appear,
   under the same budget rule.
7. When the compositing step wants the opposite polarity, run Video to Mask
   (`{"file": "asset_mask", "sourceChannel": "luminance", "invert": true}`), found with `search` and
   run through the same steps.

## Check the result

- `asset_display` hides transparency. Download the file and read its pixel format or alpha tag with
  `ffprobe`.
- Compare frame count, length and frame size with the source before laying the mask over it.
- Watch the first second and the fastest move: that is where a track starts late or slips.

## What you can control and keep consistent

- **Tracked objects**: `videoPromptingText` and `videoMaxNumObjects` on SAM.
- **Key**: the same `keyColor`, `tolerance` and `spillSuppression` across every shot of one set.
- **Output**: one alpha format for the whole edit.

## Common mistakes

- Asking for transparency in MP4: the format has none.
- Reading `applyMask` on SAM as a cutout: it paints black.
- Sending SAM a sentence, a point or a box.
- Asking Video to Mask to find an object: it converts what is already there.
- Sending Alpha Gen a bare clip id: the field is an array.
