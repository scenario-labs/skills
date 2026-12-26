---
name: scenario-heygen-video
description: "Use when generating with HeyGen's prompt-driven models on Scenario via MCP: a shot with sound from text, a first frame, or references, b-roll and cutaways, a short take with quoted dialogue, a whole presenter video written from one brief, or a person's face put into a scene still. Keywords: HeyGen Video 1, Video Agent, Image 1, text to video, first frame, reference to video, b-roll, presenter, identity image."
license: MIT
---

# Scenario HeyGen Video

## Overview

Three HeyGen members work from a prompt or a brief rather than from a speech file:

- Video 1 is the shot generator. It makes a clip with sound from a prompt, from a first frame, or
  from references, and speaks any line written in double quotes. Its usual role next to the
  presenter members is the footage around the talking head: b-roll, product cutaways, an attention
  shot.
- Video Agent writes the script and assembles a presenter video from one text brief.
- Image 1 puts a person's face into a scene still. It returns an image, the one non-video output
  here, and is the usual way to build the presenter still that an avatar member then animates.

Discover them with `search` (`query="heygen"`, `public=true`) and treat `model_schema_get` as the
contract. The first sections are about Video 1; Video Agent and Image 1 follow.

Video 1 is the wrong instrument for a long scripted read, a finished speech file, or lip sync on
existing footage, and none of the three animates a photo or translates a clip: those belong to the
`scenario-lipsync-avatars` skill (HeyGen Avatar, Talking Photo, Lipsync, and Video Translate are in
its HeyGen reference). A voice track to use as a reference comes from the `scenario-heygen-voice`
skill.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Mode follows from the inputs (names from the live schema):

| Mode         | Inputs                                                 | Behavior                                       |
| ------------ | ------------------------------------------------------ | ---------------------------------------------- |
| Text         | `prompt`                                               | `aspectRatio` honored                          |
| First frame  | `firstFrameImage` + `prompt`                           | takes the image's shape, `aspectRatio` ignored |
| First + last | `firstFrameImage` + `lastFrameImage`                   | a last frame alone is not valid                |
| References   | `referenceImages`, `referenceVideos`, `referenceAudio` | a new shot that keeps what the references show |

Rules that hold across modes, at authoring time:

- A first frame excludes every reference. Choose one: open on this exact image, or keep these
  subjects in a new composition.
- `referenceAudio` needs at least one reference image or video, so it never goes with a first frame.
- Reference parameters are arrays, even for one asset. A bare value is ignored.
- The prompt addresses references by upload order: `<Picture 1>`, `<Video 1>`, `<Audio 1>`.
- Caps: 9 reference images, 3 videos, 3 audio. The model reads 15 seconds of reference footage in
  all, from the start of each video. Reference videos cost more per second.
- `duration` is a string: `"5"` to `"30"`, or `"auto"`. Over 15 seconds needs `promptEnhancement` on
  `turbo` or `quality`; `ultraquality` and `disabled` stop at 15.
- `resolution` runs from 480p to 2k. 1080p and 2k render in 16:9 or 9:16 only, and cost more.
- `aspectRatio` empty means 16:9 or follows the references; `adaptive` follows the first reference
  and needs one.
- `seed` repeats a result with the same inputs. Every clip comes with sound: there is no mute
  switch.

`dry_run` priced a 20 second run with enhancement disabled and a square 1080p run without refusing
either, so it does not check these combinations. Check them against the schema text yourself.

Set `duration` on every run. `"auto"` sets the length from the quoted dialogue and is charged at the
longest length it can reach: a dry run of a 5 second prompt on `"auto"` was priced as the full cap
at authoring time.

## Prompting

Describe the scene, its action, and its sound in one prompt. Give each reference a role in words:
"`<Picture 1>` is the bottle and its label. `<Picture 2>` is the kitchen. `<Video 1>` gives the
camera move only." A reference the prompt does not claim is easily ignored. Lines to be spoken go in
double quotes, with who says them. The voice is the model's own unless a `referenceAudio` supplies
one ("she speaks in the voice of `<Audio 1>`"). There is no voice list and no script field, and the
model performs no speech file as is.

`promptEnhancement` decides how much the prompt is rewritten before generation. Use `disabled` when
the wording must be followed word for word, for example exact dialogue or a prompt already written
shot by shot. Keep the default for a short idea.

Practitioners report these patterns on the provider's own app (untested on Scenario at authoring
time: check the first output):

- A b-roll prompt written as a director's shot in short fragments: subject, camera, light, mood
  ("Coins dropping into a jar. Macro, slow motion, soft window light.").
- Cutaways from one phone photo of the product, as first frame or as a reference image.
- An attention shot with the presenter: where, what happens, the camera move, the mood, a few
  seconds, no speech.
- A frame of the previous clip as a reference image for the next, to hold a location.

Passing an existing clip as `referenceVideos` with an instruction to change or continue it is
allowed by the inputs, but the schema states no edit or extend mode and only 15 seconds are read.
Treat it as an experiment on a cheap setting, not as a supported job.

## Video Agent: a presenter video from one brief

Video Agent takes one `prompt` and returns a finished presenter video: it writes the script and
assembles the scenes. Give it a full brief: subject, audience, tone, number of key points, scenes to
show, call to action. Set `duration` (approximate, 5 to 120 seconds) and `orientation` (`portrait`
or `landscape`) as fields, not in the prompt, and pick `avatar` from the list in the schema. The
names describe outfit, setting, and camera angle ("Front", "Side"), so choose the angle the brief
needs. The presenter is a stock look: no own face, no own voice, no photo or audio input, no control
of the exact wording. For an exact script or the user's own face, use `scenario-lipsync-avatars`.
`duration` moves the price, so `dry_run` the chosen length.

## Image 1: a face into a scene still

Image 1 takes `identityImages` (one to five photos of the same person, always an array) and an
`image`, a scene showing exactly one person. The scene's pose, clothing, light, and setting stay;
the person's face, hair, and expression come from the photos. It takes no prompt and no mask.
`aspectRatio` empty keeps the scene's shape. Ask for a few `numOutputs` (1 to 5, moves the price)
and keep the one that holds identity: the `seed` of the first image is the base and each next image
uses the next seed. For a still from a text description instead, run `recommend` with capability
`txt2img`. Use the person's photos with their permission, and check the result at full size before
it becomes an avatar's first frame.

## When to pick this, when to look elsewhere

Two lanes reach "a person says a line in a video":

- A generated shot (this member): the line is written in the prompt and performed by the model, 30
  seconds at most, with camera, action, and place free.
- The purpose-built presenter members (`scenario-lipsync-avatars`): a script or a speech file is
  performed as given, for minutes, on a fixed frame.

Hard limits to weigh against the request, for Video 1: 30 seconds, two aspect ratios at the top
resolutions, one first and one last frame with no keyframes in between, no negative prompt, no
per-shot fields. For other video generators, call `recommend` with the job in `prompt` and
capability `txt2video`, `img2video`, or `video2video`, and `features` naming a required input (for
example `["referenceImages"]`). When two candidates are close and the output matters, run both on
the same inputs at the lowest resolution.

## Worked example: a product cutaway from two photos

1. `upload_asset` the product photo and the location photo (see the `scenario` skill) to get
   `asset_product` and `asset_place`.
2. `recommend` with `capability="img2video"`, `features=["referenceImages"]`, and the job as
   `prompt`. Suppose the HeyGen video member comes back, e.g. `model_heygen-video-1` (a live hit at
   authoring time: re-discover each session). On `no_match`, stop and report.
3. `model_schema_get` with that id: confirm the reference arrays, `duration` values, and the
   `resolution` and `promptEnhancement` rules.
4. `model_run` with `dry_run=true` and the exact
   `parameters={"prompt": "<Picture 1> is the bottle, label facing camera. <Picture 2> is the kitchen counter it stands on. Slow push in on the bottle as a hand sets a glass beside it. Morning window light. Sound: glass on stone, quiet room.", "referenceImages": ["asset_product", "asset_place"], "duration": "5", "resolution": "480p", "aspectRatio": "16:9", "seed": 7}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the result and check the label against the photo. Once the shot is right, rerun
   at the delivery `resolution` after a new `dry_run`, inside the same budget, and check it again:
   the `seed` repeats a result only with identical inputs.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` duration, size and streams: one 5 s request returned 832x480, 5.17 s, with a 5.26 s
  audio track at authoring time. Seconds asked are a request; read them on the file.
- One contact sheet (`ffmpeg` tile, 1600 px wide): subject, scene, mouth moving, and for a cutaway a
  framing that is not a copy of either photo.
- A spoken line: extract the audio (`ffmpeg -i clip.mp4 -vn -ac 1 -ar 16000 a.wav`) and run a local
  speech-to-text check once against the quoted line, only when a line is quoted. Lip sync and voice
  quality need a person.

## What you can control and keep consistent

- **First and last frame** (`firstFrameImage`, `lastFrameImage`, Video 1): fix the opening and
  closing picture of a shot; excludes references.
- **References by role** (`referenceImages`, `referenceVideos`, `referenceAudio`, called
  `<Picture 1>` and so on, Video 1): keep a product, a place, a camera move or a voice from shot to
  shot.
- **Exact wording** (lines in double quotes, `promptEnhancement: "disabled"`, Video 1): the spoken
  line and shot description are followed as written.
- **Identity photos** (`identityImages`, 1 to 5, plus a scene `image`, Image 1): the same face in
  every presenter still, the scene's pose and light kept.
- **Stock presenter** (`avatar`, `orientation`, `duration`, Video Agent): one named presenter,
  outfit and angle across a series of videos.

## Related skills

- `scenario-heygen-voice`: when the voice track must be read, cloned or re-voiced before the
  presenter runs.
- `scenario-lipsync-avatars`: when a speech file already exists and a still face must perform it.
- `scenario-seedance`: when one shot needs many identity references, a video guide or an instruction
  edit.
- `scenario-video-assembly`: when b-roll, presenter clips, captions and music must be cut into one
  video.
- `scenario-video`: for what all video families share.

## Common mistakes

- Sending `firstFrameImage` with reference arrays: they exclude each other.
- Sending `lastFrameImage` alone, or `referenceAudio` with no reference image or video.
- Passing one reference as a bare value: the arrays ignore it.
- Leaving `duration` on `"auto"` for a silent shot: it is charged at the longest length.
- Asking for more than 15 seconds with `promptEnhancement` on `ultraquality` or `disabled`.
- Asking for 1080p or 2k in 1:1, 4:3, 3:4, or 21:9.
- Setting `aspectRatio` with a first frame: the clip takes the image's shape. Crop the image first.
- Sending `duration` as a number: the field takes a string.
- Expecting a voice picker or a performed speech file: use `referenceAudio` for the voice, or the
  `scenario-lipsync-avatars` skill for an exact read.
- Trusting a passing `dry_run` as proof the combination is valid.
- Writing the exact words into a Video Agent brief and expecting them read as written: it writes its
  own lines for a stock presenter.
- Putting length or orientation in the Video Agent prompt instead of `duration` and `orientation`.
- Passing one identity photo to Image 1 as a bare value: `identityImages` is an array.
- Giving Image 1 a scene with several people, or expecting a prompt to change the scene: the scene
  comes from the image.
