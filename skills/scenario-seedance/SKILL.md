---
name: scenario-seedance
description: "Use when generating or editing video with Seedance models on Scenario via MCP: text-to-video, image-to-video, first and last frame, reference-to-video, editing a clip (recast, restyle, re-angle, add or remove an element), extending, motion or camera transfer, voice or song driven shots, shot sound without music, drafts, or a moderation block. Keywords: Seedance 2.5, 2.0, Flash, Mini, ByteDance, T2V, I2V, V2V, native audio, OutputVideoSensitiveContentDetected."
license: MIT
---

# Scenario Seedance Video

## Overview

Seedance, ByteDance's video family on Scenario, infers its mode from the inputs and the prompt. It
generates, and it also edits, recasts, restyles, re-angles and extends existing footage. The
conditioning you pass decides more than prompt wording. Discover members with `search` and treat
`model_schema_get` as the contract: members agree on the shape and disagree on every number.

Connection and the core loop: see the `scenario` skill; model-agnostic video work: the
`scenario-video` skill; choreography, storyboard sheets and chained first and last frames across
cuts: the `scenario-seedance-storyboard` skill; choosing among takes: the `scenario-seedance-drafts`
skill. If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

## Quick reference

The job follows from the inputs (names from the live schema):

| Job                       | Inputs                                    | Behavior                                                                               |
| ------------------------- | ----------------------------------------- | -------------------------------------------------------------------------------------- |
| Text to video             | `prompt`                                  | `aspectRatio` honored (21:9 through 9:16)                                              |
| First frame               | `image` (+ `prompt`)                      | opens on that frame; `aspectRatio` ignored, size follows `resolution`, ratio only near |
| First + last              | `image` + `lastFrameImage`                | `lastFrameImage` only valid with `image`; the same still at both ends loops            |
| Reference                 | `referenceImages`                         | carries identity and world, not the opening state                                      |
| Motion or camera transfer | `referenceVideos` + `referenceImages`     | the clip guides movement, camera or layout; the images carry the look                  |
| Voice, song or beat       | `referenceAudio` (+ references)           | the character speaks, sings or moves to the track                                      |
| Edit                      | `referenceVideos` + edit prompt           | requires `duration: -1`; length and shape follow the source                            |
| Extend                    | `referenceVideos` + extend prompt         | `duration` is the footage appended; the output holds only that tail                    |
| Finalize a draft          | `draftVideo` on the draft-complete member | the same take at 1080p or 4k, no prompt                                                |

Members at authoring time (re-read each cap off `model_schema_get`):

| Member         | Resolution | Seconds | Images, videos, audio | Only here or missing                                  |
| -------------- | ---------- | ------- | --------------------- | ----------------------------------------------------- |
| 2.5            | 480p to 4k | 4 to 30 | 30, 10, 10            | `draft`; 4k is 10-bit HEVC                            |
| 2.5 Flash      | 480p, 720p | 4 to 30 | 10, 5, 5              | lower-cost tier, no `draft`                           |
| 2.0 Mini       | 480p, 720p | 4 to 15 | 9, 3, 3               | lowest tier; no `lastFrameImage`; shorter prompt cap  |
| Draft Complete | 1080p, 4k  | source  | none                  | accepts only a draft of this family, up to 7 days old |

The 2.0 and 2.0 Fast members are replaced by 2.5 and 2.5 Flash. Mini's edit and extend support is
unstated: read its schema.

`image` and the reference arrays are mutually exclusive. `referenceVideos` and `referenceAudio`
combine with `referenceImages`. Reference audio can also go alone, except on the 2.0 line, where it
requires one image or video reference. Reference parameters are arrays even for one asset. Prompt
tags bind by array order: `@image1` is `referenceImages[0]`, likewise `@video1` and `@audio1`.
Reference clips run 2 to 30 s each, 30 combined; at authoring time 640x360 was refused as too small,
1280x720 passed. No seed, mask, negative prompt, time-window or camera parameter exists: all of it
lives in the prompt.

`duration` defaults to Auto, which prices a generation as the full cap: set the seconds on every
run. With `referenceVideos`, Auto follows the longest clip; an extend on Auto priced as the source
length. Price moves further across members than the caps do: `dry_run` the same job on two members
before a batch.

**The ladder.** `draft: true` on the member that has it renders a 480p preview (`resolution`
ignored), and `model_bytedance-seedance-2-5-draft-complete` (at authoring time) turns that take into
the same video at 1080p or 4k within 7 days. Complete only the take you keep. On members without
`draft`, test at 480p and a short `duration`, then rerun higher: that rerun is a new take, not the
approved one.

## Prompt structure

1. Reference map: one line per tag, what it governs and what it leaves alone ("@image1 defines the
   bottle and label, nothing of the set"), for video and audio tags as much as images. Reuse the tag
   at every mention; an untagged "the bearded man" can add a new person.
2. The look, once: stock, lens, light, palette.
3. Shots: timecoded beats ("0-2s ... 2-4s ...") or numbered shots split by "hard cut", one camera
   move and one action each, the last ending inside `duration`. For one take, write "one continuous
   shot, no cuts".
4. Sound block: named sounds and quoted lines.
5. One short exclusion line ("no text, no captions").

With references loaded, write action, camera and sound only. With `image`, describe only what
changes. Name camera moves ("slow dolly-in", "orbit around the lighthouse"), never "cinematic".
Positions go in frame terms ("always on the left side of the frame"). Front-load: instructions at
the end of a long prompt get dropped.

## The conditioning rule

In reference mode, frame one anchors to the base state of the reference world, and a described
opening state will not appear. If the shot must open in a specific state, render a still of it and
pass it as `image`; use `referenceImages` when only identity, world and palette matter. When the
shot needs both, the schema allows the frame inside `referenceImages`, declared in the prompt
("@image1 is the first frame"). Decide this per shot before generating.

## References

- **Images.** One job per reference. A character is one sheet: one face, full body, plain gray
  background, even light. Locations go in without the character. Products need front, back and the
  signature detail, or the hidden side is invented. Two similar photos of one person average into a
  third face. Watermarks, hard shadows and anatomy errors in a reference are copied.
- **Video.** State the clip's role first: "@video1 is the camera and blocking reference only".
  - A blockout playblast guides the motion, finished stills the look. It passes on every limb that
    moves in it, so a stepped walk comes back stiff or sliding. Use legless capsule stand-ins and
    say they only mark position, height and pace.
  - The `scenario-blender-blockout` skill builds them in Blender. It installs locally, so
    `skill_get` cannot fetch it: unattended without it, run the playblast as given, still scope
    `@video1` in the prompt, and report the gait risk.
  - Blockout colors leak into the result; a grayscale clip stopped it.
  - To copy a filmed camera move, tag the clip (1280x720 or larger) and also name the move ("copy
    its camera movement, a smooth clockwise orbit"). At authoring time a tag alone left the shot
    almost static.
  - The output may open on a frame of the reference and run a few frames long: trim and conform.
- **Audio.** A track the prompt does not claim is easily ignored, a generated voice line most of
  all. Bind it: "@audio1 is her own voice; she speaks it to camera, lips in sync" for speech, "each
  action lands on the beats of @audio1" for music.
  - Record the actual line, one file per speaker, padded to at least 2 seconds.
  - Trim it to the clip length first: one 6.7 s voice file in a 4 s clip came back as its first
    sentence only.
  - Type lyrics in the prompt as well. A commercial song can be refused.
  - The track is re-performed, not replayed: realign on the master track and mute the clip.
  - The reference frames the shot: a full-length sheet kept the shot full length despite "medium
    close-up"; a head-and-shoulders crop gave it.

## Editing a clip

Put the clip in `referenceVideos`, set `duration: -1`, and write the change, then what stays: "Edit
@video1: change only the jacket to bright red. Keep the man, the street, the walk, the camera and
the timing." The word "edit" changes the clip. With a set `duration` and a new shot described, the
clip is only a motion reference. The output can run a little short (4.71 s for a 5.00 s source at
authoring time).

- Replace a person, outfit or product: add its sheet as `@image1`; name the old element by a visible
  attribute.
- New environment: map old to new and freeze the performance in the first sentence.
- Restyle: describe the look only.
- Re-angle: declare the take finished, list what to preserve, then a numbered camera plan. Cuts land
  near the requested times, not on them.
- One change per pass; the output becomes the next source.
- Set `generateAudio: false` unless new sound is wanted: edits with it on murmured invented phrases.

**A digital twin from a talking video.** Pass the talking clip as `referenceVideos` and its own
audio as `referenceAudio`, `generateAudio: true`. Declare both as the same person, then write the
new shot and the quoted line, "lips in sync". Check voice likeness by ear.

**Extend** is inferred from wording: "extend @video1", what holds (character, wardrobe, light), the
action that continues, no cut; geometry follows the source. A 10 second source with `duration` 15
returned 15 seconds of new footage at authoring time, so concatenate source and tail and read the
length off `asset_get`. To repair one moment, animate the frame before the fault as `image`.

## Sound from the shot, music from elsewhere

`generateAudio` (default true) scores the shot as well as sounding it. Each shot invents its own key
and tempo, so the score restarts at every cut.

- Keep it on for what the picture makes, and name those sounds ("diegetic sound only: heels on tile,
  room tone").
- Never name what to leave out: "no music" is what the audio filter reads. A track blocked with
  `OutputAudioSensitiveContentDetected` usually traces to such an exclusion. Re-run on the same
  model with the sound named positively before any provider switch (see the `scenario-moderation`
  skill).
- Spoken lines go in quotes, sized to the clip's seconds, speaker and language named, the speaker
  framed close.
- Score the sequence once with a music model (see the `scenario-audio` skill) over the assembled cut
  (`scenario-video-assembly`, or `scenario-seedance-music-video` when the song comes first).
- When music leaks in, re-run with `generateAudio: false` and add sound from a sound-effects or
  video-to-audio model.

## When the finished video is blocked

A `failed` row naming `OutputVideoSensitiveContentDetected` (often with `PolicyViolation`, sometimes
worded as copyright) is the provider screening the render. The filter belongs to the family: a
sibling member refuses the same payload. Follow the `scenario-moderation` skill: switch provider
first, prompt unchanged apart from moving the `@image` tags to the alternative's reference field.

- At authoring time a character read as existing intellectual property stayed blocked whatever the
  wording; a lesser-known one from the same studio passed.
- Weapon and harm vocabulary ("axe", "blade") tripped it even in a cartoon: that is where the
  moderation skill's one rewrite belongs.
- A dialogue prompt naming no brand was once blocked as copyright: reword before blaming dialogue.
- If the block persists, the user can write to support@scenario.com with the failed job id.

Unattended, launch the switch only within the spend the task authorized; otherwise stop and report
the block with the failed job id.

## When to pick this family, when to look elsewhere

Pick it when one shot needs several of: many identity references, a video guide, native sound, an
instruction edit. Look elsewhere for:

- more seconds than the member's cap;
- exact readable text (composite it, see `scenario-text-overlay`);
- relighting by instruction (one run barely changed the light);
- sprite walk cycles, or new audio lip-synced onto an existing clip;
- upscaling a clip that is not a draft.

Call `recommend` with the capability and the user's words: `txt2video`, `img2video` for first-frame
and reference jobs, `video2video` for edit and extend. With both image and video references, omit
`capability` and let `recommend` infer it from the user's request. When two picks are close, run one
short same-input test on each.

## Check the result

Check `ffprobe` (duration, size, audio) and a four-frame contact sheet (shot size, mouth against the
reference). Transcribe against `referenceAudio` only when the brief depends on the words.

## Worked example: change one thing in a clip

1. `search` with `target="models"`, `query="seedance"`, `public=true`. Take the newest
   non-deprecated member, e.g. `model_bytedance-seedance-2-5` (a live hit at authoring time:
   re-discover each session).
2. `model_schema_get` with that id: fields, caps and defaults.
3. `upload_asset` the source clip and the new jacket sheet (see the `scenario` skill).
4. `model_run` with `dry_run=true` and
   `parameters={"prompt": "Edit @video1: replace only the gray jacket with the jacket of @image1. Keep the man, the street, the walk, the wave, the camera and the timing exactly as in @video1.", "referenceVideos": ["asset_clip"], "referenceImages": ["asset_jacket"], "duration": -1, "resolution": "480p", "generateAudio": false, "draft": true}`.
   Re-estimate after any change. Unattended, continue only inside the budget or job count the task
   states; otherwise report the quote and stop.
5. `model_run` again with `wait=false`, then `jobs_wait`, re-called with `pending_job_ids` on
   timeout, never a second `model_run`. On `no_match`, stop and report.
6. `asset_display` the draft; compare motion, background and length with the source.
7. Finalize the kept draft: `model_schema_get` the draft-complete member, then `model_run` with
   `{"draftVideo": "asset_draft", "resolution": "1080p"}`, `dry_run` first, under the same budget
   rule, and wait as in step 5.

## What you can control and keep consistent

- **First and last frame** (`image`, `lastFrameImage`, not on 2.0 Mini): fix opening and ending (see
  "The conditioning rule").
- **Tagged references** (`referenceImages`, `referenceVideos`, `referenceAudio`): hold a character,
  product or world, copy a camera move, drive a voice.
- **Timecoded beats** (in the prompt): place each action and cut (see "Prompt structure").
- **Edit or extend** (`referenceVideos`; edit: `duration: -1`): one change, motion and timing kept.

## Related skills

- `scenario-lipsync-avatars`: when new speech must be lip-synced onto an existing clip.
- `scenario-kling`: when the same video job should be compared on a family that takes elements,
  images and clips as references.
- `scenario-luma-video`: when a clip must be relit or restyled with its motion kept.

## Common mistakes

- Trusting reference mode for a product ad: at authoring time a bottle cap changed between shots.
  Compare each shot with the still and count cuts against the shot list.
- Prompting an opening state in reference mode: it will not appear; pass it as `image`.
- A bare string where the schema says array: one reference still goes as `["asset_x"]`.
- Leaving `duration` on Auto for a generation, or setting seconds on an edit: the first prices the
  cap, and edit mode requires Auto (-1).
- Writing "no music" into an audio-enabled prompt, or letting shots score themselves before a cut.
- Rendering captions, prices, logos or UI: reserve clean space and composite text in post.
