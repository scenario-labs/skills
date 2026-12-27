---
name: scenario-kling
description: "Use when generating or editing video with Kling models on Scenario via MCP: text-to-video, image-to-video with start and end frames, 45 s takes, up to 9 reference images, 480p drafts finalized to 1080p, multi-shot, reference-to-video, prompt-based video editing, motion control, lipsync, talking avatars, native audio, 4K tiers, or replacing a deprecated Kling member. Keywords: Kling V4.5 Preview, Draft Complete, V4, Flash, V3, O1, 2.6, 2.5, Omni, Kuaishou, T2V, I2V, R2V, V2V."
license: MIT
---

# Scenario Kling Video

## Overview

Kling, Kuaishou's video family on Scenario, ships as specialists. At authoring time V4.5 Preview
(T2V, I2V, and reference images, plus a Draft Complete finisher) is the newest, and V4 (T2V, I2V,
R2V, Video Edit, Flash) is current beside V3 Omni, the V3 4K lines, V3 motion control, O1 Reference
Video, Lipsync, and AI Avatar; the other V3, O1, and 2.x members are deprecated. Treat
`model_schema_get` as the contract: the same parameter changes shape, default, and legality between
members. Kling Video to Audio is audio output (`scenario-audio`); Kling image members belong to
`scenario-image`.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Skip deprecated members

- A deprecated member carries the tag `Deprecated` plus `deprecated:<successor id>`, naming the
  member to run instead. `search` hits list their `tags`.
- `search` ranks by score, and at authoring time deprecated V3 members outrank every V4 one. Never
  take the first hit unread.
- Exclude them with the raw `filter` string, `filter='NOT tags = "Deprecated"'`; structured
  `filters` only include.
- A request or saved payload names a deprecated id: propose the successor with the payload rebuilt
  from its schema, and run it only once the user agrees, in the request or in reply. Unattended
  without that approval, stop and report the proposal.
- The successor covers the lane, not every field: a V3 I2V payload with `elements` belongs on V4
  R2V, since V4 I2V takes none. R2V takes no `endImage`, so the proposal names any field it drops.

## Quick reference

Pick by job; discover ids with `search` (`target="models"`, `query="kling"`, `public=true`, the
filter above):

| Job                                       | Members                                                   |
| ----------------------------------------- | --------------------------------------------------------- |
| One take to 45 s, start (and end) frame   | V4.5 Preview                                              |
| 480p draft, finalized at 1080p later      | V4.5 Preview, then V4.5 Preview Draft Complete            |
| Text or a still to video, up to 30 s      | V4 T2V, V4 I2V (optional `endImage`)                      |
| Fast 720p drafts, 3 to 20 s, any input    | V4 Flash                                                  |
| Consistent characters, products, or style | V4.5 Preview (`referenceImages`), V4 R2V (`images`)       |
| Elements or reference videos as input     | V4 R2V (`elements`, `referenceVideos`)                    |
| Edit or restyle footage by prompt         | V4 Video Edit, Omni (`videoReferenceType: "base"`)        |
| New scene guided by a source clip         | V4 R2V, O1 Reference Video, Omni (`"feature"`)            |
| Native 4K (V4 stops at 1080p: upscale)    | V3 T2V 4K / I2V 4K, Omni (`mode: "4k"`)                   |
| Motion from a video onto a character      | Motion Control (V3 Pro / Std)                             |
| Talking head                              | AI Avatar (image plus audio), Lipsync (video plus speech) |

V4 contract (live schemas, caps at authoring time):

- T2V, I2V, and R2V take `prompt` or `multiPrompt`; a set `multiPrompt` replaces the prompt. It is
  an array of `{prompt, duration}` shots (512 characters each), and the clip lasts their sum.
- `duration` is a number, 3 to 30 (1 to 30 per shot; Flash 3 to 20). Video Edit alone takes a
  string, `""` by default to match the source.
- `resolution` is `720p` or `1080p` (default); Flash has none and outputs 720p. I2V follows the
  start image's aspect ratio and takes no `aspectRatio`.
- R2V caps: `images` 10 (a `startImage` counts toward them but takes no tag: `@Image1` stays the
  first `images` entry), `elements` 7, `referenceVideos` 5 of 3 to 30 s. `aspectRatio: "auto"`
  follows the references.
- Price at authoring time, 720p: R2V about 31 CU per second (126 CU for 4 s, 3 s minimum), Flash 76
  CU for 4 s. Flag a small budget before uploading inputs; `dry_run` still prices the exact payload.
- Video Edit requires `prompt` and `video` (3 to 30 s, 700 to 4553 px per side). `images` and
  `elements` keep the R2V caps.
- A V4 element is a `frontalImage` plus 1 to 3 `referenceImages`, both required. With one photo of
  the subject, pass it in `images` and tag it `@Image1` instead.
- Tags bind by order. R2V and Video Edit write `@Image1`, `@Video1` (the edited clip), `@Element1`.
  Flash writes `@image_1` and `@video_1`, counting the start image and the edited video first.
- Flash requires `prompt`. Images total 10 with `startImage`; videos total 5 and 20 s with the
  edited `video`, whose length and aspect the output keeps.

Current V3 and O1 traps:

- The V3 4K lines take `prompt` or `multiPrompt`, never both, with `shotType` (`customize` or
  `intelligent`) beside `multiPrompt`. Omni keeps `prompt` required; its `multiPrompt` is a JSON
  string of up to 6 shots whose durations sum to `duration`.
- `duration` is a string enum on the V3 4K lines (to 15) and O1 Reference Video (to 10): `"5"`, not
  `5`. Omni takes a number, 3 to 15.
- V3 I2V 4K takes up to 3 `elements`: a `frontalImage` plus up to 4 `referenceImages`, each
  optional, or a `video` defining the element.
- Budgets shrink beside a video: O1 Reference Video takes 4 total (elements plus images), and Omni's
  `referenceImages` drops from 7 to 4 next to `referenceVideo`. Omni prompts use `<<<image_1>>>`.
- A reference clip runs 3 to 10 seconds on Omni and O1 Reference Video, 2 to 10 on Lipsync (trim
  first, per `scenario-video`). Omni's `referenceVideo` defaults to `"feature"`, lending style and
  camera to a new clip; `"base"` edits the clip and ignores `duration`; `4k` mode refuses it.
- `cfgScale` (V3 4K, 0 to 1, default 0.5): raise toward 0.8 for storyboard fidelity, drop toward 0.3
  to let the model invent.

Prompt in director order: scene, subject, action, one camera move, then audio and style. Natural
sentences beat tag lists, and complex scenes hold together near 5 seconds, not 30.

## V4.5 Preview: draft at 480p, complete the keeper

V4.5 Preview (`model_kling-v4-5` at authoring time) takes text, a start frame, or reference images
in one member. Pick it for a single take past 30 s, long detailed prompts, or drafts to complete
later. Pick V4 for `multiPrompt` shots, `elements`, reference videos, or editing. Live schema, caps
at authoring time:

- `prompt` (10,000 characters) is required only without `startImage`. `endImage` needs a
  `startImage`; an end frame alone is refused.
- Every input image needs 300 px or more per side and an aspect from 2:5 to 5:2.
- `startImage` sets the aspect ratio. Without one, `aspectRatio` does (`16:9` default, `9:16`,
  `1:1`, `4:3`, `3:4`, `21:9`).
- `duration` is a number, 3 to 45, default 10. The prompt never changes it.
- `resolution` is `480p` or `1080p` (default). There is no draft flag: `"480p"` is the draft.
- No `multiPrompt`, `elements`, reference videos, audio switch, seed, `negativePrompt`, or precision
  setting.

Reference images, the main way to keep a character, product, or style consistent:

- `referenceImages` takes up to 9 images of characters, objects, scenes, or styles.
- Say in the prompt what each one is for: "@Image1 is the courier, @Image2 her scooter, @Image3 the
  watercolor style."
- They need a `prompt` and cannot be combined with `startImage` or `endImage`.
- The clip can come back up to about 2 seconds shorter than `duration`: allow for it when length
  matters.

Composite start image, only when the opening shot must also be fixed:

1. Build one image with `model_scenario-compose-image` (the platform's one compositor, so the id is
   fixed): a row of references on top, the opening shot below it, larger.
2. Pass it as `startImage`, with no `endImage`.
3. Prompt: name the top row left to right, then "Push in on the bottom image and start the animation
   from there.", then story, one camera move, style, and sound.

Prompting V4.5:

- Describe the action through to its end. With a start image, begin from its pose and do not restate
  the clothing, style, and light it shows.
- Write who does what ("her thumb presses the button and the lid pops open"), with stable names for
  several people. A new subject enters from a named side.
- One flowing paragraph for a continuous take. Cut only to change angle, time, or place: then label
  `Shot 1 (0-5 s)`, `Shot 2 (5-12 s)`, covering the duration with no gap or overlap.
- Quote dialogue in its own language and name who speaks to whom. Budget 2.5 to 3.5 English words (4
  to 5 Chinese characters) per second, plus pauses. Keep the speaker's face in shot for lipsync.
- Name the sound you want ("no music, just rain and footsteps", "dialogue, no subtitles") and tie
  cues to actions. Describe the framing you want instead of listing negatives.
- A key action missing from a draft either never happened (trim earlier action to make time) or fell
  off camera (change the angle). Rewrite only that shot.

Draft, review, complete:

1. Render takes at `"480p"`, `dry_run` first. Record each take's asset id from `jobs_wait`.
2. Review with `asset_display` and pick the keeper. Unattended, complete only a take the task's
   criteria select; otherwise report the draft ids and stop.
3. Run V4.5 Preview Draft Complete (`model_kling-v4-5-draft-complete` at authoring time) with its
   one input, `draftVideo`: the draft's asset id. It returns the same take at 1080p.
4. Read the `draftVideo` description in `model_schema_get` for which drafts still complete. On a
   refusal, re-render the draft rather than retrying.

Drafts are the cheaper lane. `dry_run` prices each exact payload, draft and completion alike. Draft
when you expect to discard takes; re-running the prompt at 1080p gives a different take.

## Audio differs per generation

- V4 has no audio switch. The T2V, I2V, R2V, and Flash descriptions promise native audio.
- V4.5 Preview always generates sound (dialogue, effects, music) and cannot mute it. Describe the
  sound in the prompt; strip the track afterwards for a silent clip.
- Only T2V's description names multilingual dialogue at authoring time. Before counting on
  non-English speech elsewhere, read the hit's description; the fallback is Lipsync with a recorded
  track.
- `generateAudio` defaults true on the V3 4K lines, billed per second either way, and false on Omni,
  where a reference video refuses it.
- V3 voice output is Chinese and English; other languages auto-translate to English.
- Put dialogue in quotes in the prompt; on V3, lowercase English speech and uppercase acronyms.
- O1 Reference Video carries source audio via `keepAudio`.
- For new speech on existing footage use Lipsync: an audio file, or `text` with a `voiceId`, never
  both.

## Motion control reads two inputs

V3 Pro and Std Motion Control require a character `image` and a driving `video`.
`characterOrientation` names which input holds the character; defaults differ (Std `video`, Pro
`image`), so set it explicitly. `keepOriginalSound` decides whether the source audio survives.

## Worked example: two-shot character clip from a still

1. `search` with `target="models"`, `query="kling reference"`, `public=true`, and
   `filter='NOT tags = "Deprecated"'`. Pick `model_kling-v4-r2v` (a live hit at authoring time:
   re-discover each session).
2. `model_schema_get` with that id: multiPrompt shape, numeric durations, element and image caps.
3. `upload_asset` the start frame, the character's frontal photo, and one side view (see the
   `scenario` skill).
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"startImage": "asset_s", "multiPrompt": [{"prompt": "Wide shot, @Element1 crosses the plaza, slow dolly-in", "duration": 5}, {"prompt": "Close-up, @Element1 smiles and says: 'we made it'", "duration": 4}], "elements": [{"frontalImage": "asset_f", "referenceImages": ["asset_p"]}], "resolution": "720p"}`
   for the cost estimate; re-estimate after changing durations or resolution.
5. Proceed only within the task's stated budget; otherwise report the estimate and stop. Repeat
   `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the output and review both shots with sound.

## Common mistakes

- Porting a V3 or 2.x payload to V4: `generateAudio`, `cfgScale`, `negativePrompt`, and `shotType`
  do not exist there, and durations are numbers outside Video Edit. Rebuild from its schema.
- Drafting on V4.5 Preview with `resolution` unset: that is a full-price 1080p take, not a draft.
- Passing a trimmed, re-encoded, or re-uploaded copy as `draftVideo`: only the draft job's own asset
  completes.
- Carrying one member's caps to another: 30 seconds, 4K, `elements`, and tag syntax each change
  between members.
- Compound camera moves ("dolly in while orbiting"): one dominant move per shot; split the rest
  across `multiPrompt` shots.
- Overloaded negative prompts on V3 4K: a short artifact list steers; a long one stiffens motion.
- Prompting Omni `base` to extend a clip: it edits in place. Continue from the clip's `lastFrame` id
  (`asset_get`) as the start frame of a new I2V run, then concatenate, per `scenario-video`.
- Skipping `dry_run` on 4K or avatar runs: at authoring time 4K ran several times Standard and
  avatar cost spanned a 100x range. Iterate at 720p or on Flash; no current Kling schema carries a
  seed, so a 4K re-run of the keeper is a new take, while upscaling it (`scenario-video`) keeps the
  take.
