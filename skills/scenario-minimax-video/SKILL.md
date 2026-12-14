---
name: scenario-minimax-video
description: "Use when generating or editing video with MiniMax H3 (Hailuo) models on Scenario via MCP: text-to-video, image-to-video, first and last frame, reference images, videos, or audio, native sound and dialogue, drafting on the fast tier, extending a clip, inserting a scene, recasting people from photos, reframing, rendering a 3D blockout, lip sync from a still, LoRAs. Keywords: MiniMax, Hailuo 3.0, H3, H3 Fast, H3 Max, Turbo, Extend, Insert, Recast, Reframe, 3D to Video, T2V, I2V, V2V, 2K."
license: MIT
---

# Scenario MiniMax Video

## Overview

H3 (Hailuo 3.0) and H3 Fast fold text, keyframe, and reference conditioning into one schema and
return sound with the picture. The H3 Max line splits those jobs into single-mode members, several
with a faster Turbo twin, and adds members that work on a clip you already have. Discover members
with `search` and treat `model_schema_get` as the contract: they agree on almost nothing, not even
the spelling of a resolution.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

| Job                                          | Member                              | Inputs that trigger it                                 |
| -------------------------------------------- | ----------------------------------- | ------------------------------------------------------ |
| Text to video                                | H3, H3 Fast, Max T2V (+Turbo)       | `prompt` alone                                         |
| Animate a still, or move between two stills  | H3, H3 Fast, Max I2V (+Turbo)       | `firstFrameImage`, optional `lastFrameImage`           |
| Compose subjects, places, motion, and voice  | H3, H3 Fast, Max Reference to Video | `referenceImages`, `referenceVideos`, `referenceAudio` |
| Continue a clip                              | Max Extend (+Turbo)                 | `video` + a next-action `prompt`                       |
| Add a scene inside a clip                    | Max Insert                          | `video`, `startTime`, `resumeTime`                     |
| Replace the people in a clip                 | Max Recast                          | `video` + one photo per person                         |
| Change the aspect ratio with generated edges | Max Reframe                         | `video` + `aspectRatio`                                |
| Render a 3D blockout or previs clip          | Max 3D to Video                     | `video`, optional look `referenceImages`               |
| Make a still speak or sing                   | Max Lip Sync                        | `image` + `audio`, no prompt                           |
| Apply trained LoRAs                          | H3 LoRA, H3 Ref LoRA                | `loras`, `lorasScale`                                  |

The generators differ on every limit (values at authoring time, read them off `model_schema_get`):

| Member                         | Modes                    | Seconds | Size                   | `seed` | Prompt rewrite                   |
| ------------------------------ | ------------------------ | ------- | ---------------------- | ------ | -------------------------------- |
| H3                             | text, frames, references | 5 to 15 | `768P`, `2K` (default) | no     | none                             |
| H3 Fast                        | text, frames, references | 4 to 15 | `480P`, `768P`         | no     | none                             |
| Max T2V, Max I2V, their Turbos | one each                 | 5 to 15 | `480P`, `768P`         | yes    | `promptExpansionMode`            |
| Max Reference to Video         | references only          | 5 to 15 | `480P`, `768P`         | yes    | `balanced` or `quality`, not off |
| H3 LoRA (frames), Ref LoRA     | frames or references     | 5 to 14 | pixels                 | check  | check                            |

`promptExpansionMode` takes `disabled`, `balanced`, or `quality`; set `disabled` when engineered
wording must survive verbatim. H3 is the one general member reaching `2K`, and it is slow: a `2K`
run commonly takes several minutes.

Input rules shared by the members that take them:

- Frames and references never mix: neither frame combines with any reference array.
- `lastFrameImage` is valid only alongside `firstFrameImage`.
- `referenceAudio` requires at least one image or video reference.
- Reference parameters are arrays even for one asset; a bare value is ignored.
- A first frame sets the shape of the video: `aspectRatio` is then ignored, and Max I2V has no such
  field. Text mode honors `aspectRatio` (21:9 through 9:16, default `adaptive` on H3).
- The reference members took 9 images, 3 videos, and 3 audio files at authoring time. Videos and
  audio ran 2 to 15 seconds each and 2 to 15 seconds in total.
- Reference videos bill per second of footage, reference images past a free count that differs per
  member.
- H3 and H3 Fast return sound with the picture and no parameter turns it off. On the other
  generators, listen to the first output before planning on sound.

The older Video 01, 01 Director, Video 02, Hailuo 2.3, and Hailuo 2.3 Fast are replaced by H3.
Deprecated members can disappear from the catalog: re-discover before naming one for new work.

## Draft low, finish once

H3 Fast shares H3's schema, so a payload moves between them with only `resolution` changed. Draft on
H3 Fast at `480P` and the shortest duration H3 also accepts (5 s at authoring time), fix the wording
and the references, then run the kept payload on H3. On the Max line the Turbo twins play the same
role: draft at `480P` on Turbo, then spend the Max member once. `dry_run` the draft and the final
payloads before a batch.

A draft is a composition and motion check, not a preview of the final pixels: a different member or
resolution is a new generation, even with the same `seed`. When the same defect returns on several
takes, it is a prompt or reference problem: stop rerolling.

## Prompt and references

Write natural prose in this order: camera, subject, action, scene, lighting and mood, style, sound.
Describe each person by appearance: a name alone identifies nobody.

- **Several beats or shots in one run.** Use time ranges ("0 to 2 seconds: ...") or labeled shots
  with "hard cut" between them. The beats must fit `duration`: a 10 second plan run at 5 comes back
  sped up. Plan about one action per 5 seconds.
- **Sound.** Close the prompt with a line that starts "Audio:". Write spoken lines in quotes, in
  spoken order, next to the speaker's appearance ("the man in the yellow shirt says ..."), at two or
  three words per second. Voices described only in text come out alike: pass a voice sample in
  `referenceAudio` when they must differ.
- **A still that speaks a quoted line.** One H3 run from `firstFrameImage` alone (5 s, `768P`)
  voiced the line itself at authoring time, and the person held. The camera pushed in from full
  length to a face close-up, so the still's framing was lost. For a supplied voice or a kept
  framing, start with `scenario-lipsync-avatars`.
- **First frame.** Describe the movement, not the picture. With a last frame, say how the first
  becomes the second, prepare both at the same aspect ratio, and keep out of the end frame any
  character who should have left: they come out doubled.
- **References.** Cite each file by type and upload order ("Image 1", "Video 1", "Audio 1"). Give
  each a job and say what must hold: "Image 1 is the only identity reference: keep her face, hair,
  and outfit throughout. Image 2 is the location." Use one subject per image on a plain background,
  and add a back view when the subject turns.
- **A reference video** guides motion or camera: say which, and pass one clip per run. Match
  `duration` to the clip, since seconds past its end are invented. Keys can land late on long shots,
  so check timing against the source. Split a source over the cap at an existing cut.
- **Reference audio.** Match `duration` to the audio, say whose voice or which song it is, and write
  its transcript in the prompt.

## Camera in brackets, motion in moderation

No camera parameter exists. Name one move per shot in cinematography terms, or use the family's
bracket commands inline: `[Push in]`, `[Pull out]`, `[Pan left]`, `[Tilt up]`, `[Truck right]`,
`[Pedestal up]`, `[Zoom out]`, `[Shake]`, `[Tracking shot]`, `[Static shot]`. Up to three moves
combine in one bracket (`[Pan left, Pedestal up]`); separate brackets sequence them.

- Keep 2 or 3 motion cues per shot in total: past that the background wobbles and textures flicker.
- Image-to-video drifts unprompted, so lock statics ("static camera, locked shot, tripod mounted").

## Working on a clip you already have

Extend, Insert, Recast, Reframe, and 3D to Video take the existing clip as `video` (any video asset
id, generated or uploaded). Lip Sync takes a still, never a clip. Some bill what they add, others
every second of the source, so price each with `dry_run` on the real source. Per-member caps, output
modes, and resolution spellings: [references/clip-members.md](references/clip-members.md).

Write an Extend prompt about what happens next, never a description of the source: the model already
sees it, and `enablePromptExpansion` (on by default) rewrites the prompt from the source. Recast
keeps the performance and the setting, so it is the wrong tool for a new place or style. For Lip
Sync, start from a still with the face large and the mouth closed, and compare a few takes; it held
on non-human characters and sung segments at authoring time.

The reference route is a loose edit at best: a clip in `referenceVideos` with "replace this, keep
the rest" returns a new render guided by it. On H3 Fast at `480P`, one authoring-time run kept the
street, framing, and walk, changed only the person, and landed the wave half a second late.

## When to pick this family, when to look elsewhere

Pick it when one family should cover the shot and its follow-ups: sound and dialogue in the same
pass, three kinds of reference in one call, then extension, insertion, recasting, or reframing. Look
elsewhere when the request crosses a hard limit:

- more than 15 seconds in one generation, or a native size above `2K`;
- an instruction edit that must keep the source frame for frame (relight, remove or swap an object,
  restyle, change the background);
- new audio laid on existing footage: Lip Sync takes a still, never a video;
- a blockout render that must follow the source camera exactly: 3D to Video followed it loosely at
  authoring time.

Most of these jobs have two lanes: a purpose-built member (Recast, Reframe, Lip Sync, 3D to Video)
with a fixed output, and a general-purpose model taking the job from a prompt and references. Decide
live: call `recommend` with the `capability` (`txt2video`, `img2video`, `video2video`) and the
user's own words. When two candidates are close, run one same-input test at the lowest resolution
and shortest duration.

## Check the result

Use what the job returns, then one local look at the file:

- `ffprobe` duration, size, frame rate, and streams. Seconds asked are a request: two 5 s drafts
  returned 4.46 s and 5.17 s at 864x480, 24 fps, with an AAC track at authoring time.
- One contact sheet: a reference scene opens on the location, not a reference picture, with the
  person walking in. For an edit, a 2 fps sheet next to the source shows what changed.
- A quoted spoken line: one local speech-to-text pass, only when a line is quoted. Voice quality
  needs a human listener.

## Worked example: a speaking character in a location, drafted then finished

1. `search` with `target="models"`, `query="minimax h3"`, `public=true`, or `recommend` with
   `capability="img2video"`. Take the fast general member, e.g. `model_minimax-h3-fast` (a live hit
   at authoring time: re-discover each session).
2. `model_schema_get` with that id: modes, caps, and allowed values first.
3. `upload_asset` a character still on a plain background and an empty location still (see the
   `scenario` skill) to get asset ids.
4. `model_run` with that `model_id`, `dry_run=true`, and the exact
   `parameters={"prompt": "Image 1 is the only identity reference for the courier: keep her face, red hair, and green coat throughout. Image 2 is the cafe: use its layout and light. Medium shot, static camera. She walks in from the left, sets a parcel on the counter, and says, \"Delivery for table four.\" Audio: a door bell, low cafe chatter, her line clear and close.", "referenceImages": ["asset_a", "asset_b"], "duration": 5, "resolution": "480P", "aspectRatio": "16:9"}`
   for the cost estimate. Unattended, run only inside the budget or count the task states; otherwise
   report the price and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`. On `no_match`, stop and report.
6. `asset_display` the draft with sound on: identity, the spoken line, the camera. Fix the prompt or
   references and redraft.
7. `dry_run` the kept payload on H3 at `"resolution": "2K"` under the same budget rule, then run it
   and review it again: it is a new generation.

## What you can control and keep consistent

- **First and last frame** (`firstFrameImage`, `lastFrameImage` on H3, H3 Fast, Max I2V): fix how a
  shot opens and ends.
- **References** (`referenceImages` up to 9, `referenceVideos` and `referenceAudio` up to 3): hold a
  character, product, or place; carry motion; guide voice and sound.
- **Trained LoRAs** (`loras`, `lorasScale` on the two LoRA members): up to 6 trained characters,
  products, or styles.
- **Edits on a source** (`startTime`, `resumeTime` on Insert; `output`, `duration` on Extend; one
  photo per person on Recast): where a scene goes, what is added, who replaces whom.
- **Exact wording** (`promptExpansionMode: "disabled"` on Max T2V, I2V, and their Turbos): prompts
  run verbatim.

## Related skills

- `scenario-lipsync-avatars`: when a voice must drive a face, or speech goes on footage.
- `scenario-gemini-omni`: when an instruction edit must keep the source clip (relight, swap,
  remove).
- `scenario-runway`: when a person or product in footage is replaced from pinned images.
- `scenario-ltx-editing`: when a playblast or blockout must become a finished shot.

## Common mistakes

- Combining `firstFrameImage` with a reference array: keyframes and references never mix.
- Passing `referenceAudio` alone, or `lastFrameImage` without `firstFrameImage`.
- Expecting `aspectRatio` to win over a first frame: the shape follows the image.
- Leaving `resolution` unset on H3: the default is `2K`, the costliest size.
- Carrying one member's values to another: H3 spells `768P` and `2K`, Insert and Reframe spell
  lowercase `480p` and `768p`, Recast offers only `768P` and `1080P`, and the LoRA members take
  pixels.
- Planning a shot under the minimum duration: run the minimum and cut.
- Sending Recast a shot over 15 seconds or a clip under 5: cut it first (the
  `scenario-video-editing` skill). It bills every source second, so trim to the part that needs the
  new people. Check scale: one authoring-time run returned the new actor larger.
- Expecting an Extend output to be new footage only. `extended` returns source plus continuation.
  `continuation` opens on a copy of the source's last 1.625 s (39 frames at 24 fps in two
  authoring-time runs), then new footage that ran a little past the request (2 s gave 2.1 s, 3 s
  gave 3.5 s, each billed as requested). For pieces assembled later (the `scenario-video-assembly`
  skill), cut it from `startTime` 1.7: the cut tool steps by 0.1 s and 1.6 keeps a source frame.
- Stacking camera moves: past 2 or 3 cues the background wobbles and textures flicker.
- Framing a face small in a wide shot: faces soften, so use medium shots and close-ups.
- Writing fast, complex action (fights, spins, crowds): keep moves simple and plan several takes.
- Trusting small text, labels, or UI in the shot: check every clip, or composite in post.
