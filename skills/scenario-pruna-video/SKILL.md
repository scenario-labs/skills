---
name: scenario-pruna-video
description: "Use when generating or editing video with Pruna's P-Video models on Scenario via MCP: text-to-video and image-to-video with native sound and dialogue, first and last frame, loops, reference-to-video from images, clips, and audio, instruction edits of an existing clip, restyle, motion transfer from a driver video, replacing people in footage, upscaling, or frame interpolation. Keywords: Pruna, P-Video 2, P-Video 2 Pro, Reference, Edit, Animate, Replace, Upscale, T2V, I2V, V2V, draft, swap."
license: MIT
---

# Scenario Pruna Video

## Overview

P-Video, Pruna's video family on Scenario, covers generation and work on footage that already
exists. Seven members were in use at authoring time: three generators (P-Video 2, P-Video 2 Pro,
P-Video 2 Pro Reference) and four that take a clip in (P-Video Edit, P-Video Animate, P-Video 2 Pro
Replace, P-Video Upscale). Each member has one job and its own field names, so the job picks the
member and `model_schema_get` is the contract.

Rules marked "to test" come from the provider's guidance or practitioner reports, untested on
Scenario at authoring time: check the first output.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill; trimming a clip before an edit: the `scenario-video-editing` skill; stills
to animate: the `scenario-pruna-image` skill; a portrait that speaks or new speech on a clip: the
`scenario-lipsync-avatars` skill. If a sibling skill named here is missing from your available
skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

The job decides the member (input names from the live schema):

| Job                                          | Member                   | Inputs that trigger it                                                                  |
| -------------------------------------------- | ------------------------ | --------------------------------------------------------------------------------------- |
| Text to video with sound                     | P-Video 2, P-Video 2 Pro | `prompt`                                                                                |
| Animate a still                              | P-Video 2, P-Video 2 Pro | `image` plus `prompt`; the ratio comes from the image                                   |
| First and last frame, loop                   | P-Video 2, P-Video 2 Pro | `image` plus `lastFrameImage`; the same asset in both for a loop                        |
| Clip paced to an audio track                 | P-Video 2                | `audio`, up to 20 s; the clip lasts as long as the track                                |
| New clip from references                     | P-Video 2 Pro Reference  | `referenceImages`, `referenceVideos`, `referenceAudio`, named Image 1, Video 1, Audio 1 |
| Picture generated on a kept soundtrack       | P-Video 2 Pro Reference  | one `referenceAudio`, `keepAudio: true`, and at least one image or video                |
| Edit a clip by instruction, restyle, relight | P-Video Edit             | `video` plus `prompt`, optional `images` for identity or style                          |
| Move a character image with a driver clip    | P-Video Animate          | `video` (driver) plus `image`, optional `instructionPrompt`                             |
| Replace one or two people in a clip          | P-Video 2 Pro Replace    | `video` plus `images` (1 or 2), optional `instructionPrompt`                            |
| Upscale, interpolate frames                  | P-Video Upscale          | `video`, `resolution`, `targetFps`, `turbo`                                             |

Generators at authoring time:

| Contract       | P-Video 2                           | P-Video 2 Pro                     | P-Video 2 Pro Reference                              |
| -------------- | ----------------------------------- | --------------------------------- | ---------------------------------------------------- |
| `duration`     | 1 to 20 s                           | 5 to 15 s                         | 5 to 15 s                                            |
| `resolution`   | 720p, 1080p                         | 480p, 768p                        | 480p, 768p                                           |
| Cheap lever    | `draft: true`                       | `mode: "cost"`, 480p              | `mode: "cost"`, 480p                                 |
| Top setting    | 1080p                               | `mode: "quality"`                 | `mode: "speed"` (no quality mode)                    |
| Prompt rewrite | `promptUpsampling` true or false    | `promptUpsampler` off, turbo, max | same; a first or last frame forces turbo             |
| Sound          | generated; `saveAudio: false` mutes | always generated, no switch       | generated, or the kept track                         |
| Only here      | `audio` input, `fps` 24 or 48       | `mode: "quality"`                 | 9 images, 3 videos, 3 audio; `aspectRatio: adaptive` |

Clip-in members at authoring time:

| Member                | Source                              | Output                                             | Switches                                 |
| --------------------- | ----------------------------------- | -------------------------------------------------- | ---------------------------------------- |
| P-Video Edit          | mp4, up to 15 s, 100 MB             | no size or length field; follows the source        | `draft`, `promptUpsampling`, `saveAudio` |
| P-Video Animate       | MP4, up to 2 min, 100 MB            | 720p or 1080p, as long as the driver               | `targetFps`, `saveAudio`                 |
| P-Video 2 Pro Replace | MP4, MOV, WebM, 1 to 120 s, 10 MB   | 480p to 4k; above 768p is upscaled in the same run | `saveAudio`, `ignoreAudio`               |
| P-Video Upscale       | up to 512 MB, within a frame budget | 720p to 4k, up to 60 fps, audio copied             | `turbo`                                  |

Facts an agent guesses wrong:

- Field names change per member: `promptUpsampling` against `promptUpsampler`, `images` against
  `referenceImages`, `prompt` against `instructionPrompt`, `fps` against `targetFps`.
- With `audio` on P-Video 2, `duration` is ignored.
- P-Video 2 Pro Reference rejects a prompt alone, and a prompt with audio alone.
- The P-Video Upscale budget is 2,400 processed frames at 720p, 1,200 at 1080p, 600 at 2K, and 300
  at 4K, counted at no more than 30 frames per second. It never shrinks a larger source.
- File arrays stay arrays for one asset. Every prompt caps at 2,048 characters.
- No member has a negative prompt, a camera parameter, a mask, or a time-range field.

## Generating: frames, references, sound

Settle the still first (see `scenario-pruna-image`), then animate it.

- **Prompt.** Provider formula for P-Video 2 Pro: subject, action, scene, camera, lighting, style,
  audio. Write dialogue, music, and sound effects into the prompt: sound is generated with the
  picture. Put a spoken line in quotes and keep to one or two speaking faces.
- **From a still.** Describe motion only, with one camera move or a stable camera. At authoring
  time, P-Video 2 Pro held a still as `image` over 10 s in `mode: "quality"` at 768p with a lateral
  tracking camera. Walks toward the camera cropped heads and shoes, so leave headroom or keep the
  move lateral.
- **Loop.** One asset as both frames worked at authoring time.
- **Longer scenes.** No member extends a clip. Use the last frame of one clip as `image` of the
  next.
- **Audio in.** P-Video 2 is the one generator with an `audio` input. The provider advises writing
  the line in the prompt over importing a speech file for lip sync. A talking shot from a still plus
  a speech file is to test: route talking portraits to `scenario-lipsync-avatars`.

On P-Video 2 Pro Reference, give each asset one role and name it by order: "Image 1 is the woman's
identity. Image 2 is the jacket material. Video 1 sets the camera rhythm. Audio 1 sets the timing."
Send the smallest set that covers the shot and remove competing references. References condition the
result and do not guarantee an exact copy. Its `image` and `lastFrameImage` are soft keyframes that
count among the 9 images, so use P-Video 2 or P-Video 2 Pro when the first or last frame must be
exact. Reference videos guide motion and are billed per second. With `keepAudio`, describe motion
that follows the track and no other soundtrack. A shorter track plays first and the model generates
the rest; a longer one is cut at `duration`.

## Draft low, finish once

- Draft with `draft: true` on P-Video 2 and P-Video Edit, and with `mode: "cost"` on the Pro
  generators. Finish P-Video 2 Pro in `mode: "quality"` when fidelity matters.
- A draft settles the prompt and the action, and the final is a new take. Practitioners report that
  a seed reproduces only with `promptUpsampler: "off"` and does not carry across modes or
  resolutions (to test). Do not promise that a 480p draft previews the 768p composition.
- Set the rewrite on purpose: off when copy or dialogue is locked, the default for everyday prompts,
  `max` for short prompts. Compare the three on one seed before a batch.
- Deliver above 768p with a second run through P-Video Upscale. Its `turbo` trades a little quality
  for a lower price, and a target above 30 fps costs more unless `turbo` is on.
- Run `dry_run=true` after any change to duration, resolution, mode, draft, or reference count. Read
  the delivered length with `asset_get`.

## Editing footage that exists

**P-Video Edit.** Make one principal change per run: "Change only [one thing]. Preserve [geometry,
motion, camera, lighting, unmentioned subjects]." Name the source element, quote exact strings for
text edits, and map each reference image by order. The provider lists three weak jobs: a brand-new
scene, a new object with its own motion (in a hand most of all), and a change of camera angle or
move. The whole clip is edited, so cut the range first (see `scenario-video-editing`). Two leads
from image edits on a related model, to test: a removal needs a description of what remains, and an
element named but absent from the source gets drawn.

**P-Video Animate.** Match framing, pose, facing, and visible limbs between the still and the
driver: a head-and-shoulders still under a full-body dance does not gain limbs. Leave
`instructionPrompt` empty, or use it for one concrete end beat, and do not redescribe the still.
Fast action, heavy occlusion, and extreme camera motion lower consistency. Cost follows the driver's
length, so split long drivers.

**P-Video 2 Pro Replace.** One picture replaces the main person. Two pictures map to two people from
left to right unless `instructionPrompt` says who replaces whom. The whole person changes, the voice
stays the source's, and with `ignoreAudio: false` the new face follows the source speech. The 10 MB
source cap is the practical limit: trim or compress first. It is the one-call route to replace a
person from character images. Its output was 768p at authoring time, so check it against the
delivery size. For new speech on the result, see `scenario-lipsync-avatars`.

## When to pick this family, when to look elsewhere

Hard limits decide first:

- 768p native and 15 s on the Pro generators; 1080p and 20 s on P-Video 2.
- 15 s sources on P-Video Edit; 10 MB and two people on P-Video 2 Pro Replace.
- No extend member, no time-range edit, no mask, no negative prompt.
- The provider rules P-Video 2 out for crash zooms, whip pans, multi-scene storytelling, and
  effects-led clips, and says speaker separation degrades past two speakers.

Each job then has two lanes. The purpose-built lane is a member with fixed inputs for the job
(motion transfer, people replacement, upscaling, instruction edit), suited to volume and to one step
of a pipeline. The general-purpose lane is a frontier video model that generates, edits, extends,
and replaces from one prompt with references. Call `recommend` with capability `txt2video`,
`img2video`, or `video2video` and the user's own words, and let it order the candidates. When two
are close and the output matters, run the same input on both.

## Worked example: change the background of an existing clip

1. `search` with `target="models"`, `query="p-video"`, `public=true`. Take the edit member, e.g.
   `model_pruna-p-video-edit` (a live hit at authoring time: re-discover each session).
2. `model_schema_get` with that id: the source caps, `draft`, and `promptUpsampling`.
3. `upload_asset` the clip as mp4, 15 s or less (see the `scenario` skill).
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"video": "asset_clip", "prompt": "Change only the background: replace the office behind the presenter with a sunlit greenhouse full of ferns. Preserve the presenter, her clothing, her motion and lip movement, the camera framing, and the desk in front of her.", "draft": true, "promptUpsampling": false, "seed": 1}`.
   Unattended, run it only inside a count or budget the task states; otherwise report the estimate
   and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the draft with sound, beside the source. Check what moved, then read the length
   and size with `asset_get`.
7. Run the approved prompt again with `draft: false`, `dry_run=true` first, inside the same budget.
   If delivery needs more pixels, finish with P-Video Upscale.

## Replaced members

| Old name        | Use instead           |
| --------------- | --------------------- |
| P-Video         | P-Video 2             |
| P-Video Replace | P-Video 2 Pro Replace |

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` duration, size and streams (5.04 s at 848x480 with an audio stream in one run at
  authoring time). Read them on the file.
- One contact sheet against the source, last frames included: for a background change, the same
  subject and actions at the same moments, with the new background in every frame. One run at
  authoring time cut an action short within 5 s.
- A frame difference to the source shows which seconds changed, only when the brief limits the edit
  to a time range.

## What you can control and keep consistent

- **First and last frame** (`image`, `lastFrameImage` on P-Video 2 and 2 Pro): fix both ends of a
  shot exactly; one asset at both ends loops.
- **Audio track** (`audio` on P-Video 2): the clip lasts as long as the track, paced to a voiceover
  or song.
- **Named references** (`referenceImages`, `referenceVideos`, `referenceAudio` on 2 Pro Reference):
  keep a character or product, borrow motion, follow a track; `keepAudio` makes one file the
  soundtrack.
- **Who becomes whom** (`images` plus `instructionPrompt` on 2 Pro Replace): map one or two person
  photos to people in the clip.
- **Driver and character** (`video`, `image` on Animate): the driver's motion, timing and camera
  move onto one character.

## Related skills

- `scenario-seedance`: when a clip must be extended or edited with references.
- `scenario-viggle-video`: when more than two people are replaced, or a performance moves onto a
  character image.
- `scenario-pixverse`: when several shots with cuts are written in one prompt.
- `scenario-video-assembly`: when shots are cut together with music and captions.

## Common mistakes

- Treating the family as generation only: four members work on an existing clip.
- Carrying a field name across members: `promptUpsampler: "off"` on one, `promptUpsampling: false`
  on the next.
- Setting `aspectRatio` beside `image` and expecting it to apply.
- Sending P-Video 2 Pro Reference a prompt with no image, video, or keyframe.
- Expecting exact first and last frames from the soft keyframes of P-Video 2 Pro Reference.
- Passing a reference clip to P-Video 2 Pro Reference to edit it: use P-Video Edit to keep footage.
- Promising that a draft, a cheaper mode, or a lower resolution previews the final frame for frame.
- Asking the Pro generators for 1080p: run P-Video Upscale as a second step.
- Several changes in one P-Video Edit run, or a new camera angle asked of an edit.
- A driver clip whose framing does not match the character still on P-Video Animate.
- A source over 10 MB on P-Video 2 Pro Replace, or a third person picture.
- Leaving P-Video Animate on its 1080p default for a test pass.
