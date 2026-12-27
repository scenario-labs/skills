---
name: scenario-vidu
description: "Use when generating or editing video with Vidu models on Scenario via MCP: text-to-video, image-to-video, start and end frame interpolation, reference-to-video from indexed character, prop, and location images, a voice from reference audio, dialogue, sound or background music, multi-shot prompts, editing or adding elements through a reference video, or choosing a tier. Keywords: Vidu Q4, Q3 Pro, Q3 Turbo, Q2, Q1, 2.0, Shengshu, T2V, I2V, R2V, Reference2V, 4K, video to video."
license: MIT
---

# Scenario Vidu Video

## Overview

Vidu, Shengshu Technology's video family on Scenario, ships one member per mode and per line instead
of one model that infers the mode. The member name carries the mode (T2V, I2V, Reference2V) and the
line. The lines do not cover the same modes. At authoring time the newest line (Q4, tagged preview)
held an I2V and a Reference2V member only, text-to-video and end frames lived on Q3, and the only
video input sat on Q2 Pro Reference2V. So choose the member by the job, `search` the family to
confirm it is live, and treat `model_schema_get` as the contract.

The family generates and also edits: a clip passed as a reference video with an edit prompt is its
video-to-video route.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

Choose the member by the job (input names from the live schemas):

| Job                        | Member line               | Trigger inputs                                       |
| -------------------------- | ------------------------- | ---------------------------------------------------- |
| Clip from text             | T2V                       | `prompt`, `aspectRatio`                              |
| Animate a still            | I2V                       | `images` with one id                                 |
| Bridge two frames          | I2V with an end frame     | `generationType: "start_end_to_video"`, two `images` |
| Compose from references    | Reference2V               | `images`, each one named in `prompt`                 |
| Give a character a voice   | Reference2V with audio    | `referenceAudio` beside `images`                     |
| Edit, replace, add in clip | Reference2V with `videos` | `videos` and an edit `prompt`                        |
| Dialogue and sound         | members that state it     | `audio: true`, lines written in `prompt`             |
| Continue a clip            | I2V                       | last frame of the clip as the single start image     |

Members in use at authoring time. Re-read every number off `model_schema_get`:

| Member             | Seconds | Resolution    | `aspectRatio`       | `audio`                            |
| ------------------ | ------- | ------------- | ------------------- | ---------------------------------- |
| Q4 I2V             | 3 to 16 | 540p to 4K    | none, follows image | on by default: dialogue, effects   |
| Q4 Reference2V     | 3 to 16 | 540p to 4K    | 5 ratios            | on by default: dialogue, effects   |
| Q3 Pro, Turbo T2V  | 1 to 16 | 540p to 1080p | 5 ratios            | off by default: synchronized audio |
| Q3 Pro, Turbo I2V  | 1 to 16 | 540p to 1080p | none, follows image | off by default: synchronized audio |
| Q2 Pro Reference2V | 1 to 10 | 540p to 1080p | 3 ratios            | off by default: background music   |

- Every media input is an array, even for one asset. A bare value is ignored.
- `generationType` exists on the I2V members that take an end frame, and it must match the image
  count: one image with `"image_to_video"`, two with `"start_end_to_video"`. Array order decides:
  the first id opens the clip, the second closes it.
- The newest I2V member takes one start image only and has no `generationType`.
- No I2V member exposes `aspectRatio`. Geometry follows the source still.
- Reference2V carries identity (characters, props, places), not the opening state. To open on an
  exact frame, use an I2V member.
- Every member takes `seed`. None takes a negative prompt, a mask, a camera or motion parameter, or
  a count of outputs: one clip per run, camera, motion energy and exclusions in the prompt.
- The newest I2V member has `enhancePrompt`, on by default, which rewrites the prompt. Set it to
  `false` when the wording must hold, a scripted line for example.
- Defaults differ per member: `resolution` defaulted to 720p on most members and to 1080p on the
  member with `videos`. Set `duration` and `resolution` on every run.
- Turbo members cut latency at their Pro sibling's duration and resolution caps. Prompt caps ran
  from 2,000 to 20,000 characters, and a Turbo member can sit below its Pro sibling.

## References: give each one a job

- **Indexed references.** The newest Reference2V member took up to 15 images at authoring time. The
  prompt cites them by index in array order: `@1` is `images[0]`. Say what each index is: "@1 is the
  pilot, @2 is the red biplane, @3 is the airfield at dawn. @1 climbs into @2."
- **Described references.** The older Reference2V member took up to 7 images and states no index
  syntax. Name each image by position and role: "the man from image 1, wearing the jacket from image
  2, in the bar from image 3."
- **One job per reference**: one image for the place, one per character with its outfit, one per
  prop. Several views of one character may share the array; say they show the same character.
- **Reference audio.** `referenceAudio` took up to 3 MP3 clips of 3 to 12 seconds, 50 MB each. The
  schema does not say what they govern; the catalog describes them as voice references. Claim the
  role in the prompt: "@1 speaks with the voice of the first audio clip." Untested on Scenario at
  authoring time: listen to the output.
- Reference audio is not a lip-sync track. The words come from the prompt and the length from
  `duration`.
- Reference prompts stay short: who, from which reference, doing what, where.

## Editing through a reference video

One member took `videos` at authoring time. Its `prompt` field states: "With a reference video, you
can also describe edits or replacements."

- **Source limits**: one clip of up to 8 seconds, or two of up to 5 seconds each. At least 128 by
  128 pixels, aspect between 1:4 and 4:1, 100 MB at most. Trim a longer source first with
  `model_scenario-video-cut`, the platform's one cut tool.
- **Prompt**: name the clip, the change, and what stays. "From video 1, remove the laptop from the
  table. The man reads a newspaper instead. Same bar, same framing, same light."
- **Output shape is yours to set.** `duration` and `aspectRatio` are not inherited from the source.
  Set both to the source's values. When the schema offers no matching ratio, ask which one to use
  (unattended: the task's, else stop and report).
- **Expect a regeneration guided by the clip.** No field promises the source frames or timing back.
  Compare the result with the source before delivering it.
- **Clip plus images in one call** ("add the woman from image 1 beside the man in video 1"): the
  schema words it as `images` or `videos`, yet one run at authoring time accepted both arrays. It
  kept the man, the walk and the camera, added the pictured woman, and returned 960x528 from a
  1280x720 source.
- This member's catalog capability is `img2video`. A `recommend` call on `video2video` may not list
  it: reach it by `search`.

## Prompts, sound and dialogue

- **Two shapes.** T2V and I2V prompts run as one present-tense paragraph of 120 to 180 words. Cover
  scene and light, one or two motions, one camera move in plain verbs (pan, dolly, track, push in),
  emotion as physical cues ("her shoulders slump"). Reference2V wants the opposite: one or two short
  sentences, about 20 to 40 words. Q3 Turbo T2V caps the prompt at 2,000 characters.
- **With a start frame**, describe motion, camera and mood only. Add nothing the still does not
  show.
- **`audio` means three different things.** Dialogue and sound effects on the newest line,
  "synchronized audio" on the line before it, background music only on the member with `videos`.
  Read the field description before promising speech.
- **Spoken lines** go after a speech verb, in quotes, with the speaker named and the delivery in a
  few words: `The woman says calmly, "Every journey starts somewhere."` Size the line to the
  seconds. At authoring time one 4 s run on a "synchronized audio" member spoke that line once, with
  the mouth moving and no second voice ("only she speaks" was in the prompt).
- **Say who speaks, or that nobody does.** With `audio` on, a clip can come back with a line nobody
  scripted (reported on the provider's own app, untested on Scenario).
- **Several shots in one run**: one line for the scene, then numbered shots. Each shot gets a size
  or a camera move, the action, and the speaker with the line. Give a listener a silent reaction
  shot. Practitioners report this on the provider's own app (untested on Scenario at authoring
  time): verify it at low resolution first.
- **Music.** A closing sentence can ask for a mood. A score written inside each clip restarts at
  every cut, so score an assembled sequence once, with a music model.

## Draft to final

- Iterate on the Turbo member at the lowest resolution and the shortest duration that shows the
  action, with a fixed `seed`, one change per run.
- Run the keeper on the Pro member or at delivery resolution. This is a new take, not an upscale, so
  check it again. To upscale the same take, call `recommend` with capability `video2video`.
- `duration` and `resolution` both move the price: `dry_run` the exact payload after any change.

## When to pick this family, when to look elsewhere

Hard limits at authoring time:

- 16 seconds per run, 10 on the member with `videos`.
- A video source of 8 seconds at most, and 1080p out on that member.
- No text-to-video and no end frame on the newest line.
- No mask, no negative prompt, no camera or motion parameter.
- No audio track that drives the lips or sets the clip length.

Two lanes exist for most jobs, and `recommend` orders them live:

- **Lips driven by a supplied recording, or a presenter reading a script**: purpose-built members
  exist. Call `recommend` with capability `audio2video`.
- **An edit that must keep the source frames and timing**: call `recommend` with capability
  `video2video` and the user's words.
- **Generation**: call `recommend` with `txt2video` or `img2video`, the user's words and their
  priority. A new member may have no measured figures yet: read a missing figure as unknown.

When two candidates are close, run the same input on both at the lowest settings. Unattended, only
inside the task's budget or count; otherwise report both prices. When the user already works with
this family and has approved its look, stay on it.

## Replaced members

A replaced member carries the tag `Deprecated` plus `deprecated:<successor id>`. Propose the
successor before running one; unattended, stop and report the proposal.

| Replaced                               | Successor      |
| -------------------------------------- | -------------- |
| Q2 T2V, Q1 T2V                         | Q3 Pro T2V     |
| Q2 Pro, Pro Fast, Q1, Classic, 2.0 I2V | Q3 Pro I2V     |
| Q2 Turbo I2V                           | Q3 Turbo I2V   |
| Q2, Q1 and 2.0 Reference2V             | Q4 Reference2V |

Q2 Pro Reference2V is current, not replaced: it is the member that takes `videos`.

Rebuild the payload from the successor's schema. What the replaced lines did differently:

- `movementAmplitude` (auto, small, medium, large) exists on Q1 and 2.0 only, and the general or
  anime `style` selector on Q1 only. On a successor, motion energy and style go in the prompt.
- Q2 I2V ran 1 to 10 seconds, 8 at most with an end frame, and its `audio` (music only) did nothing
  at 9 or 10 seconds.
- 2.0 I2V took exactly 4 or 8 seconds, and 8 only at 720p. Q1 I2V exposed no duration or resolution,
  and 2.0 Reference2V no duration.

## Check the result

- `ffprobe`: duration, size (960x528 at 540p 16:9), audio stream when `audio` is true.
- Mouth: one contact sheet of four frames; ambience needs a listener.
- Only when a line is quoted: extract the audio (`ffmpeg -i clip.mp4 -vn -ac 1 -ar 16000 a.wav`) and
  transcribe it; the text must be the quoted line and no other speech.

## Worked example: bridging two keyframes

1. `search` with `target="models"`, `query="vidu"`, `public=true`. Take the newest member that
   accepts an end frame, e.g. `model_vidu-i2v-q3-pro` (a live hit at authoring time: re-discover
   each session).
2. `model_schema_get` with that id: confirm `generationType`, duration bounds, resolutions,
   defaults.
3. `upload_asset` the start and end stills (see the `scenario` skill) for two asset ids. Both stills
   share one aspect ratio, since the clip follows them.
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"generationType": "start_end_to_video", "images": ["asset_start", "asset_end"], "prompt": "The knight slowly lowers his sword as dusk settles over the courtyard. The camera dollies in on his face.", "duration": 8, "resolution": "1080p", "audio": false}`.
   The prompt describes only what happens between the two frames. Re-estimate after any change.
   Unattended, continue only inside the budget or job count the task states; otherwise report the
   quote and stop.
5. Re-run `model_run` with `wait=false`, then `jobs_wait`, re-called with `pending_job_ids` on
   timeout, never a second `model_run`. On `no_match`, stop and report.
6. `asset_display` the output and check both anchor frames landed.

## What you can control and keep consistent

- **Start and end image** (`images` with `generationType` on Q3 Pro and Turbo I2V; start only on Q4
  I2V): the clip opens on one still and closes on the other.
- **Indexed references** (`images`: up to 15 cited `@1`, `@2` on Q4 Reference2V, up to 7 by position
  on Q2 Pro): characters, props and places held across clips.
- **Voice clips** (`referenceAudio`, up to 3 on Q4 Reference2V): a voice per character, claimed in
  the prompt.
- **Reference video** (`videos` on Q2 Pro Reference2V): edit, replace or add things in a clip.
- **Length, shape, sound, seed** (`duration`, `aspectRatio`, `audio`, `seed`): one fixed seed while
  iterating.

## Common mistakes

- Two images with `generationType: "image_to_video"`, or one with start and end: the type must match
  the image count, and order sets start versus end.
- Expecting a Reference2V clip to open on a reference image: references fix identity, not frame one.
- Writing `@1` on the older Reference2V member, or "image 1" on the newest: each has its own way to
  bind a reference.
- A full paragraph on Reference2V, or a bare sentence on T2V: the two modes want opposite prompt
  shapes.
- Leaving `enhancePrompt` on with a scripted line: the prompt is rewritten before the run.
- Passing `videos` to another member, or a source over the length limit: read the schema, trim
  first.
- Leaving `duration` and `aspectRatio` at their defaults on a video edit: the output takes the
  defaults, not the source's shape.
- Carrying caps across members: 4K, 16 seconds, 15 references and 20,000 characters are each true of
  one member and false of the next.
