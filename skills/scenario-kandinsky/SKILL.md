---
name: scenario-kandinsky
description: "Use when generating video with Kandinsky models on Scenario via MCP: text-to-video or image-to-video from a first frame, with a soundtrack (speech, sound effects, ambience) made in the same run, a spoken line or a talking character from a portrait, a silent clip, negative prompt, guidance scale, prompt expansion, seed, aspect ratio. Keywords: Kandinsky 6.0 Pro, Kandinsky Lab, txt2video, img2video, native audio, dialogue, first frame, 16:9, 9:16."
license: MIT
---

# Scenario Kandinsky Video

## Overview

Kandinsky, Kandinsky Lab's video family on Scenario, makes a clip and its soundtrack in one run. Two
members share one control surface: a text member that starts from a prompt, and an image member that
starts from a first frame. The prompt carries the picture and the sound together. There is no
duration setting, no resolution setting and no audio, video or end-frame input, so the family
generates and animates and does not edit, extend or re-voice existing footage.

The brand also has two prompt-free upscalers (one for images, one for video). They are tool models
with a different contract and are out of this skill: reach them through `recommend`.

Discover members with `search` (`target="models"`, `query="kandinsky"`, `public=true`) and treat
`model_schema_get` as the contract. Connection and the core loop: see the `scenario` skill in this
repo; model-agnostic video work: the `scenario-video` skill. If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap.

## Quick reference

Jobs and the input that triggers each (names and caps from the live schema, at authoring time):

| Job                                  | Member | Trigger                                       |
| ------------------------------------ | ------ | --------------------------------------------- |
| Clip with sound from text            | text   | `prompt` describing the video and its sound   |
| Animate a still, with sound          | image  | `image` (first frame, required) plus `prompt` |
| Silent clip                          | both   | `generateAudio: false`                        |
| Spoken line or sound cue (see below) | both   | tags inside `prompt`                          |
| Talking character from a portrait    | image  | a portrait as `image`, the line in `prompt`   |

Member differences:

| Contract      | Text member                         | Image member                        |
| ------------- | ----------------------------------- | ----------------------------------- |
| Capability    | `txt2video`                         | `img2video`                         |
| Required      | `prompt`                            | `prompt` and `image`                |
| `aspectRatio` | 16:9 (default), 4:3, 1:1, 3:4, 9:16 | `auto` (default) plus the same five |

Shared inputs: `negativePrompt`, `generateAudio` (default true), `enablePromptExpansion` (default
false), `guidanceScale` (1 to 10 in steps of 0.1, default 5), `seed`. Each run returns one clip:
there is no output count. Clip length and pixel size are fixed by the model and not stated in the
schema: read `duration`, `width` and `height` from `asset_get` on the first result before planning
an edit around them.

## One prompt for picture and sound

The schema describes the text member's prompt as "the video and its sound" and the image member's as
"how to animate the image and the sound of the scene". Write both halves:

1. The picture: subject, action, setting, camera, light.
2. The sound: who speaks and what they say, the effects that land on an action, the ambience
   underneath.

A prompt that describes the picture alone leaves the soundtrack to the model. On the image member,
describe the motion and the sound and leave out what the first frame already shows.

The catalog description of both members states a tag syntax: spoken lines written inside `<S>...<E>`
and sound cues inside `<AUDCAP>` tags. The schema itself does not state it, and no clip confirmed it
on Scenario at authoring time. Treat the tags as the documented route, read the member's current
description for the exact form, and listen to the first result before batching.

There is no script field, no voice choice and no audio input: the voice is invented by the model,
and a supplied recording cannot drive the mouth. A talking character from a portrait is the same
call as any first-frame run, with the line in the prompt.

When a job ends in `failure`:

- Read `hint` with `job_get`, not the error text. At authoring time, runs on both members failed
  with an internal error and a `hint` naming a temporary service issue, whatever the payload.
- A service-side `hint` means the payload is not the cause: retry once later. Unattended, retry only
  inside the task's budget or count; otherwise report the failure and stop. If it fails again, tell
  the user the member is down and name the failing job ids.
- A failed job can still show a `cuCost`: check `usage` before assuming a refund.

## Settings

- `enablePromptExpansion` is off by default, so the prompt runs as written. Turn it on for a short
  brief: it rewrites the prompt into a detailed video and audio description. Leave it off when the
  prompt carries tags or exact lines, since a rewrite can change them.
- `guidanceScale`: higher values stick to the wording, lower values allow more variation. Move it in
  small steps from the default with a fixed `seed`, so one change is visible at a time.
- `negativePrompt`: left empty, the model uses its built-in negative prompt. Fill it only to remove
  a defect seen in a result.
- `generateAudio`: on by default and stated as included at no extra cost. Turn it off when the clip
  will be scored in the edit.
- `seed`: set it on any run that may be repeated with one setting changed.
- `aspectRatio` on the image member: `auto` picks the ratio closest to the image and center-crops
  it. A subject near the edge of the picture can be cut. Crop the still to one of the five ratios
  yourself when framing matters, or pick the ratio explicitly.

No input carries `cost_impact` in the schema at authoring time. Price the exact payload with
`dry_run` all the same.

## Worked example: a product still animated with its sound

1. `search` with `target="models"`, `query="kandinsky"`, `public=true`. Keep the image member, e.g.
   `model_kandinsky-6-pro-i2v` (a live hit at authoring time: re-discover each session). The search
   also returns the two upscalers; they are not generators. No hit: stop and report.
2. `model_schema_get` on the image member. Confirm `image` is required and read the `aspectRatio`
   values.
3. `upload_asset` the still (see the `scenario` skill) for its asset id. It is a 16:9 picture of a
   coffee cup on a counter.
4. `model_run` with `dry_run=true` and
   `parameters={"prompt": "Steam rises from the cup, a hand enters from the right and lifts it out of frame, slow push in. Sound: quiet cafe murmur, a spoon rings once against porcelain, the cup scrapes softly on the wooden counter as it lifts.", "image": "<asset id>", "aspectRatio": "16:9", "seed": 5}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
5. Run it with `wait=false`, then `jobs_wait` on the job id, re-called with `pending_job_ids` on
   timeout, never a second `model_run`.
6. `asset_display` the clip, then `asset_get` for `duration`, `width` and `height`. Listen to the
   whole track: check that the spoon and the scrape land on the motion.
7. To change one thing, keep the `seed` and edit one clause, or move `guidanceScale` by one step.
   For a silent version, repeat with `generateAudio: false`. Each rerun is a paid job: `dry_run` it
   under the same budget rule.

## When to pick this family, when to look elsewhere

The family covers one lane: a short clip with generated sound, from text or from one first frame. It
has two hard limits to check against the request before any quality question.

- Fixed shape: no duration, no resolution, one of five ratios, one clip per run.
- One conditioning image: no end frame, no subject or style references, no video in, no audio in.

Look elsewhere, by capability, when the request needs any of these:

- a chosen length or resolution, or several clips per run;
- a character or product held across shots from reference images, or a start and end frame pair;
- a supplied voice or recording that the mouth must follow (speech-driven avatar and lip sync
  members take audio in);
- editing, extending or restyling an existing clip (`video2video`).

Call `recommend` with `capability="txt2video"` or `"img2video"` and the user's own words. A recently
added member may have no measurement yet: a missing figure is not a low one. When two candidates
look close and the output matters, run the same prompt and the same first frame on both and compare.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `job_get`: `status` must be `success` with an asset id; on `failure` read `hint`, not the error
  text.
- `ffprobe`: duration, size, audio stream present when `generateAudio` is true.
- Spoken line: extract the audio and transcribe it locally; no tag text (`<S>`, `AUDCAP`) may be
  read aloud or drawn on screen. Only when the prompt has speech or tags.

## What you can control and keep consistent

- **First frame** (`image`, image member): the clip opens on your still, so a product or character
  keeps its look; crop it to the target ratio first.
- **Seed with one change at a time** (`seed`, `guidanceScale`): repeat a clip with one clause or one
  setting moved, to compare versions of the same shot (see Settings).
- **Picture and sound in one prompt** (`prompt`, documented `<S>...<E>` and `<AUDCAP>` tags): decide
  the spoken line, the effects and the ambience; unconfirmed on Scenario, listen first.
- **Prompt as written** (`enablePromptExpansion` off): exact lines and tags are not rewritten.
- **Sound on or off** (`generateAudio`): a silent version of the same clip for scoring in the edit.

## Related skills

- `scenario-lipsync-avatars`: when a supplied voice or recording must drive the mouth.
- `scenario-ltx`: when the clip needs first and last frames, several shots in one prompt, or a voice
  track driving the video.
- `scenario-seedance`: when a character or product must hold from references, or a clip must be
  edited or extended.
- `scenario-flux-video`: when a start and end frame pair, or keyframes pinned to exact frames, are
  needed.
- `scenario-video`: for what all video families share.

## Common mistakes

- Planning for a duration or a resolution. Neither is an input: read them off the first result.
- Sending a prompt with no sound description and expecting a directed soundtrack.
- Leaving `aspectRatio` on `auto` with an off-ratio picture, then finding the subject cropped.
- Turning on `enablePromptExpansion` over a prompt with exact lines or tags.
- Looking for a voice or audio input. There is none; run `recommend` for a member that takes audio.
- Moving `guidanceScale`, the prompt and the seed in one run. Change one, keep the `seed`.
- Re-running because `jobs_wait` timed out. Re-call it with `pending_job_ids`.
