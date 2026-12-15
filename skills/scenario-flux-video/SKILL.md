---
name: scenario-flux-video
description: "Use when generating, extending, editing, or upscaling video with FLUX models on Scenario via MCP: text-to-video with sound, image-to-video, first and last frame, keyframes pinned to exact frames, characters or products held from image, video, and audio references, continuing a clip, instruction edits of a clip, video upscaling, or choosing between FLUX 3.1, Fast, FLUX.3, and Max. Keywords: FLUX 3.1 Video, FLUX.3 Video, Black Forest Labs, BFL, T2V, I2V, R2V, V2V, extend."
license: MIT
---

# Scenario FLUX Video

## Overview

FLUX video members on Scenario are single-purpose: each one takes one input shape and does one job.
Together they generate a shot from text, animate a still, travel between two frames, pass through
pinned keyframes, continue a clip, edit a clip by instruction, and upscale. Picking the member is
picking the job. Discover members with `search` and treat `model_schema_get` as the contract.

**Two lines coexist.** FLUX 3.1 (text, image, and reference members, each with a Fast twin) is
covered in [references/flux-3-1.md](references/flux-3-1.md): read it before running one. Its
Reference to Video holds characters, products, and voices from references. Always set `duration` on
3.1: `auto` is billed as 20 seconds.

Everything below is the FLUX.3 line, the one with end frames, keyframes, Extend, a seed, and a sound
switch. There, every image input is a frame of the clip, and no member takes a reference image, an
audio file, a mask, or a negative prompt.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work:
`scenario-video`; cutting clips together: `scenario-video-assembly`; FLUX image members, including
the stills that become start frames and keyframes: `scenario-flux-image`. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap.

## Quick reference

Jobs by the input that triggers them (member names and caps at authoring time):

| Job                                | Input that triggers it                        | Member                             |
| ---------------------------------- | --------------------------------------------- | ---------------------------------- |
| Shot from text                     | `prompt` alone                                | Text to Video, Max Text to Video   |
| Animate a still                    | `image` as the opening frame                  | Image to Video, Max Image to Video |
| Open on one image, land on another | `image` plus `endImage`                       | First Last Frame to Video          |
| Same, on the Max tier              | `image` plus `lastFrameImage`                 | Max Image to Video                 |
| Pass through pinned images         | `keyframes`, each an `image` and `frameIndex` | Keyframes to Video, Max Keyframes  |
| Continue a clip                    | `video` plus a prompt for what happens next   | Extend Video                       |
| Change a clip by instruction       | `video` plus one instruction                  | Edit Video                         |
| Upscale a clip                     | `video` plus `upscaleFactor`                  | FLUX Video Upscale                 |

Member contracts:

| Members                       | Duration                         | Extras                                |
| ----------------------------- | -------------------------------- | ------------------------------------- |
| Text to Video, Image to Video | string, `"auto"` or `"5"`-`"20"` | none                                  |
| First Last Frame, Keyframes   | number, 5 to 20, default 5       | none                                  |
| Max (text, image, keyframes)  | number, 5 to 20, default 5       | `reasoningLevel`, `seed`              |
| Extend Video                  | string, length of the new part   | source under 15 s and 50 MB           |
| Edit Video                    | follows the source               | MP4 under 15 s and 50 MB, prompt only |
| FLUX Video Upscale            | follows the source               | source up to 20 s and 50 MB           |

- The generation members and Extend share `aspectRatio` (default `auto`), `resolution` (`720p` or
  `1080p`, default `1080p`), and `generateAudio` (default true).
- `duration` is a string on three members and a number on the others. Copying a payload across
  members breaks on this field first.
- Extend and Edit have no Max tier. Only the Max members take a `seed`.
- Edit Video takes `video` and `prompt` and nothing else. Size, ratio, and length follow the source,
  and the prompt is capped lower than on the other members.
- A 20 second clip is too long for Extend and Edit, and fits the upscaler.

## Frames pin the shot, the prompt moves it

- **Start frame**: the clip opens on the image. The prompt describes motion, camera, and sound, not
  the picture again.
- **Two frames**: the standard tier has a dedicated member with `endImage`, required. The Max image
  member takes `lastFrameImage`, optional. The first frame is required on both, so an end frame
  alone is not possible.
- **Keyframes**: 1 to 10 entries on a 24 fps timeline, each with a unique `frameIndex` between 0 and
  24 times `duration`. An image at 4 seconds is index 96. Set `duration` first: it bounds the
  indexes. Pass an array even for one entry.
- Keyframes are frames the shot passes through in order. They are not subject references: a
  character sheet or a product cutout pinned as a keyframe appears on screen as is.
- **A continuous move needs keyframes that are views of one place.** One run at authoring time used
  one 16:9 still of a room and two push-in crops of it (68 and 42 percent, each scaled back to full
  size). They were pinned at indexes 0, 60 and 120 with `duration` 5, `resolution` 720p and the
  prompt "One continuous take, no cuts. The camera pushes slowly forward toward the vase on the
  table." The clip came back as one smooth push-in that passes the three views at 0, 2.5 and 5 s,
  with no cut (1280x704, 5.04 s, sound off).
- Three unrelated stills (a woman, a cafe, a bottle) pinned the same way gave a slideshow in order
  at authoring time: hard cuts in two runs, a crossfade in another, and one run added an extra
  generated shot. The camera does not travel through a scene built from unrelated stills.
- Build the stills as steps of one move (a push-in, a pan, a time-of-day change in one room). For
  stills that are not views of one place, `recommend` with `img2video`. Check adjacent-frame
  differences before calling a clip one shot.
- A portrait image pinned in a 16:9 clip was center-cropped, not stretched, at authoring time.
- Make every frame at the ratio of the clip and set `aspectRatio` to it. The first-last-frame member
  once returned a frame size that differed from its input images. Check the dimensions of the first
  output before a batch.

## Sound, dialogue, and prompt shape

`generateAudio` is on by default and returns sound in sync with the picture. The schema states it
does not change the price. There is no script field and no audio input: speech, effects, and
ambience are all written in the prompt.

The guidance below comes from practitioner reports in the family's first weeks. It was not run on
Scenario at authoring time: check the first output before a batch.

- A one-line intent prompt can return a multi-shot clip with invented dialogue. Write every line,
  with its speaker, when the words matter or captions must match.
- A workable order: footage format or medium first, then the action beats in sequence, then the
  sound cue.
- Ask for a non-cinematic look by name (home video, handheld, animation).
- Ask for "one continuous take, no cuts" when you need a single shot, and watch the result: cuts
  were reported inside shots requested as one take.
- Audio was the weak part in early reports: crackle and rushed dialogue. Listen before you approve.
  For a clean track, set `generateAudio` to false and build sound separately (`recommend` with
  `video2audio` or `txt2audio`).
- Fast camera moves such as a whip pan were reported as not followed. Keep one move per shot.

## Draft to final

1. Draft on a standard member at `resolution: "720p"` with `duration` at its minimum. `resolution`
   and `duration` are the cost inputs.
2. Rerun to get another take: the standard members have no seed.
3. Move the approved prompt and frames to the matching Max member. Fix `seed` while you adjust the
   prompt, so one change is visible at a time.
4. `reasoningLevel` defaults to `high`, which reasons about and expands the prompt and runs slower.
   Try `low` when the prompt is already complete and must be followed as written (untested at
   authoring time).
5. Upscale last. `upscaleFactor` runs from 1.5 to 3 and the price follows the long edge of the
   result. `creativity` 0 stays faithful, 1 adds detail, and the optional prompt guides that detail
   only.

`dry_run` the exact payload at every rung.

## Continue or change an existing clip

- **Extend** continues from the final frames of the source. The prompt describes what happens next,
  not the whole scene. Always set `duration`: `auto` is billed at the maximum length.
- Extend returns the new part alone: a 5 s source with `duration` "5" came back as a 5 s clip that
  opens on the source's last frame without a jump, so extensions chain and the pieces are joined
  afterwards (`scenario-video-assembly`). The result carried an audio track (not listened).
- **Edit** re-renders the clip with its motion, timing, and framing. It suits a relight, a change of
  weather or setting, a restyle, and a new material. A swap can only be described in words: no image
  of the new object or character can be supplied.
- Whether Edit and the upscaler keep the source audio is not stated in the schema. Check the first
  result and keep the original track for a remux (`scenario-video-assembly`).

## When to pick this family, when to look elsewhere

The text, image, and keyframe members are the general-purpose lane. Extend, Edit, and the upscaler
are purpose-built: one fixed input, one job, suited to a pipeline step.

Run `recommend` with the capability (`txt2video`, `img2video`, `video2video`) and the user's own
words before committing. A member too new to be measured is missing from the ranking, not ranked
low. When two picks are close and the output matters, run one same-input test
(`scenario-model-comparison`).

Hard limits that send the request elsewhere (run `recommend` with the capability named):

- A character, product, or outfit held from reference images: 3.1 Reference to Video, or `img2video`
  with the reference need in the prompt.
- A given voice track or lip sync to an audio file: 3.1 Reference to Video, or `audio2video`.
- An edit confined to a mask or a time range, or guided by a reference image: `video2video`.
- A source longer than 15 seconds to edit or extend: cut it first with `model_scenario-video-cut` (a
  fixed platform utility), then rejoin the parts.
- A single generation longer than 20 seconds, or extending a clip backward.

## Worked example: relight a composited clip

A 6 second MP4 shows a car keyed from a studio shoot and placed over a sunset road plate. The light
on the car does not match the plate.

1. `recommend` with `capability="video2video"` and the user's request as `prompt`. Continue here
   when a FLUX member is ranked or the user asked for FLUX. Stop and report on `no_match`.
2. `model_schema_get` on the edit member, e.g. `model_bfl-flux-3-edit-video` (a live hit at
   authoring time: re-discover each session with `search`, `query="flux"`, `public=true`). Confirm
   that `video` and `prompt` are the only fields, and read the source limits.
3. `upload_asset` the clip (see the `scenario` skill) for its asset id.
4. `model_run` with `dry_run=true` and
   `parameters={"prompt": "Relight the car to match the sunset road: warm low sun on the roof and windshield, a darker body, and a contact shadow under the car on the asphalt.", "video": "asset_x"}`.
   The price follows the length of the source. Unattended, run only inside a budget or count the
   task states. Otherwise report the price and stop.
5. Run the same call with `wait=false`, then `jobs_wait` on the job id. On timeout, call it again
   with `pending_job_ids`, never a second `model_run`.
6. `asset_display` the result beside the source. Check the light, then the motion and framing, then
   whether the audio survived.
7. If one fault remains, such as a green edge on the glass or a body still studio-bright, add one
   sentence that names it and rerun from the original clip: one short instruction plus one sentence
   per named fault.
8. `asset_download` the final, or upscale it first.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` the file: size (the standard tier returned 1280x704 for 720p at authoring time),
  duration (5.04 s for `duration` 5), audio stream present or absent as asked.
- Keyframes: extract frames at index / 24 seconds (0, 2.5 s and the last frame for 0, 60, 120) into
  one contact sheet and look once.
- Cuts: `ffmpeg -i clip.mp4 -vf "select='gt(scene,0.05)',metadata=print" -f null -` lists hard cuts,
  only when the brief asks for one continuous shot.

## What you can control and keep consistent

- **First and last frame** (`image` plus `endImage` on First Last Frame, `lastFrameImage` on Max
  Image to Video): fix where a shot opens and lands.
- **Keyframes pinned to frame numbers** (`keyframes`, each `image` and `frameIndex` on a 24 fps
  timeline): decide when each image appears.
- **Continuation from a clip** (`video` plus `duration` on Extend Video): the new part starts on the
  source's last frames, so pieces chain.
- **One instruction on an existing clip** (`prompt` on Edit Video): change the look while motion,
  timing and framing are kept; on the upscaler, `creativity` keeps it faithful or adds detail.

## Related skills

- `scenario-lipsync-avatars`: when a given voice track must drive the mouth, or a portrait must
  speak.
- `scenario-seedance`: when a character, product or place must hold from reference images, or a
  person or environment is replaced in a clip.
- `scenario-vidu`: when references are indexed images of a character, a prop and a location.
- `scenario-video-assembly`: when finished shots are cut together with sound and captions.
- `scenario-video`: for video questions that are not specific to FLUX.

## Common mistakes

- **Pinning a character sheet as a keyframe or start frame**: the image is shown as a frame, white
  background included. Build the actual frame first (`scenario-flux-image`).
- **Using `endImage` on the Max member or `lastFrameImage` on the standard one**: the end-frame
  field has a different name per tier.
- **Keyframe indexes past the end**: an index above 24 times `duration` is out of range. Raise
  `duration` or move the keyframe.
- **Describing the whole scene to Edit**: it takes one instruction. Write the change, and name what
  must stay only when it drifted.
- **Stacking edits on an edited clip**: each pass re-renders every frame. Go back to the original
  with one fuller instruction.
- **Expecting the prompt to change content in the upscaler**: it guides added detail only, and only
  with `creativity` at 1.
- **Trusting invented dialogue**: unwritten lines differ from run to run. Write them.
