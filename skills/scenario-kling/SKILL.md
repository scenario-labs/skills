---
name: scenario-kling
description: "Use when generating or editing video with Kling models on Scenario via MCP: text-to-video, image-to-video with start and end frames, multi-shot scenes, reference-to-video with elements, images, and clips, editing footage by prompt (replace, restyle, relight, remove), motion control, extending a clip, re-rendering a draft, lipsync, avatars, native audio and dialogue, 4K, or a deprecated Kling member. Keywords: Kling V4, 4.0, Flash, V3, Omni, O1, 2.6, 2.5, Kuaishou, T2V, I2V, R2V, V2V."
license: MIT
---

# Scenario Kling Video

## Overview

Kling, Kuaishou's video family on Scenario, ships as specialists. At authoring time the current line
is V4 (T2V, I2V, R2V, Video Edit, Flash), beside older members still in use: V3 Omni, the V3 4K
lines, V3 Motion Control, O1 Reference Video, Lipsync, and AI Avatar. Treat `model_schema_get` as
the contract: fields change shape, default, and legality between members. Kling Video to Audio
belongs to `scenario-audio`, Kling image members to `scenario-image`.

Connection and the core loop: see the `scenario` skill; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Pick by job; discover ids with `search` (`target="models"`, `query="kling"`, `public=true`,
`filter='NOT tags = "Deprecated"'`):

| Job                                       | Trigger input                       | Members                                                |
| ----------------------------------------- | ----------------------------------- | ------------------------------------------------------ |
| Text to video                             | `prompt` or `multiPrompt`           | T2V, Flash, T2V 4K, Omni                               |
| Animate a still, optional last frame      | `startImage`, `endImage`            | I2V, I2V 4K, Omni; R2V and Flash (start only)          |
| Multi-shot clip with cuts                 | `multiPrompt`                       | T2V, I2V, R2V, 4K lines, Omni                          |
| New shot from characters, props, places   | tagged images, elements             | R2V, Flash, Omni                                       |
| Edit, replace, restyle, relight, remove   | `video` plus an instruction         | Video Edit, Flash, Omni (`videoReferenceType: "base"`) |
| New clip following a clip's motion/camera | reference video plus prompt         | R2V, Flash, Omni (`"feature"`), O1 Reference Video     |
| A filmed performance onto a character     | `image` plus `video`                | Motion Control (Pro, Std)                              |
| Talking head                              | image plus audio; video plus speech | AI Avatar; Lipsync                                     |

Limits per member (live schemas, caps at authoring time: reread them):

| Member             | Seconds           | Output                         | References                                        | Tags                            |
| ------------------ | ----------------- | ------------------------------ | ------------------------------------------------- | ------------------------------- |
| T2V                | 3 to 30           | 720p, 1080p; 21:9 allowed      | none                                              | none                            |
| I2V                | 3 to 30           | 720p, 1080p; start image ratio | start and end frame only                          | none                            |
| R2V                | 3 to 30           | 720p, 1080p; `auto` ratio      | 10 images, 7 elements, 5 videos of 3 to 30 s      | `@Image1` `@Element1` `@Video1` |
| Video Edit         | source, 3 to 30   | 720p, 1080p; source ratio      | 10 images, 7 elements                             | same, `@Video1` is the source   |
| Flash              | 3 to 20           | 720p, no setting               | 10 images, 5 videos and 20 s in total             | `@image_1` `@video_1`           |
| T2V 4K, I2V 4K     | 3 to 15           | 4K                             | I2V 4K: start, end, 3 elements                    | `@Element1`                     |
| Omni               | 3 to 15           | `standard`, `pro`, `4k`        | 7 images (4 beside a video), 1 video of 3 to 10 s | `<<<image_1>>>` `<<<video_1>>>` |
| O1 Reference Video | 3 to 10           | `auto` ratio                   | 1 video of 3 to 10 s; 4 images plus elements      | `@Image1` `@Element1`           |
| Motion Control     | the driving video | follows the inputs             | 4 elements                                        | `@Element1`                     |

Current line contract:

- T2V, I2V, and R2V take `prompt` or `multiPrompt`; a set `multiPrompt` replaces the prompt. It is
  an array of `{prompt, duration}` shots (512 characters, 1 to 30 s each), and the clip lasts their
  sum.
- `duration` is a number. Video Edit alone takes a string, `""` by default to match the source.
- `resolution` defaults to `1080p`: set `720p` while iterating. I2V takes no `aspectRatio`: make the
  still in the target ratio.
- R2V: a `startImage` counts toward the 10 images but takes no tag, so `@Image1` stays the first
  `images` entry. No `endImage`.
- A current-line element is a `frontalImage` plus 1 to 3 `referenceImages`, both required. With one
  photo of the subject, pass it in `images` and tag it instead.
- Video Edit requires `prompt` and `video` (700 to 4553 px per side). At authoring time R2V also
  refused a 640 px wide reference video. Resize first with `model_scenario-resize-video`, the
  platform's one exact-dimension resize tool, so its id is fixed.
- Flash requires `prompt` and has no `multiPrompt`, elements, or end frame. It counts the start
  image and the edited `video` first in its tag numbers, and keeps the edited video's length and
  aspect.

Older members:

- The 4K lines take `prompt` or `multiPrompt`, never both, with `shotType` (`customize`, or
  `intelligent` to let the model plan shots). Omni keeps `prompt` required; its `multiPrompt` is a
  JSON string of up to 6 shots whose durations sum to `duration`.
- `duration` is a string enum on the 4K lines and O1 Reference Video: `"5"`, not `5`. Omni takes a
  number.
- An I2V 4K element is a `frontalImage` plus up to 4 `referenceImages`, each optional, or a `video`.
- Omni's `referenceVideo` defaults to `"feature"`, lending style and camera to a new clip; `"base"`
  edits the clip and ignores `duration`; `4k` mode refuses it.
- `cfgScale` (0 to 1, default 0.5) and `negativePrompt` exist on the 4K lines only: `cfgScale`
  toward 0.8 for storyboard fidelity, toward 0.3 to let the model invent. Keep negative prompts to a
  short artifact list: a long one stiffens motion.
- Reference clips run 2 to 10 s on Lipsync: trim first (the `scenario-video` skill).

## Prompts: one job per reference, one beat per shot

- Write in director order: shot size and camera, subject, action, setting, then style, light, and a
  closing audio line. Natural sentences beat tag lists. One camera move and one action per shot;
  compound moves ("dolly in while orbiting") split across `multiPrompt` shots.
- Complex scenes hold together near 5 seconds, not 30.
- With a start frame, prompt only motion and camera. With both frames, prompt only what happens
  between them, from pairs a real camera could link; the same still at both ends loops.
- `multiPrompt`: one action beat per shot, each naming its shot size and restating what it needs,
  since only shot one sees the start frame. Size a shot to its action: a line too long for its
  seconds gets clipped, and spare seconds get filled with invention.
- Fix the upload order before writing, since tags bind by order. Give each reference one job and say
  it ("@Video1 gives the camera path and blocking only; @Image1 is the woman; @Image3 is the cafe"),
  and repeat the tag in every shot that uses it.
- An element holds the face more than the outfit: restate the clothing in each shot.
- On Flash, or in one `prompt`, write shots as numbered blocks or time ranges ("0 to 4 s ...") that
  end inside `duration`.

## Edit, or regenerate from the clip

- Video Edit (also Flash with `video`, Omni `"base"`) returns the source changed: its length, ratio,
  motion, and camera stay.
  - State one change and name the image or element that supplies the new subject ("replace only the
    player in @Video1 with the character from @Image1").
  - Close with a keep clause ("keep everything else, camera motion and timing included").
  - One change per pass; feed the output back for the next.
- R2V with the clip in `referenceVideos` returns a new clip that follows it. Say what the video
  governs and freeze the rest in words. At authoring time this changed a jacket or a street while
  holding the walk, and turned a gray capsule blockout plus reference images into a finished shot.
- Promote a keeper that way: iterate at `720p` or on Flash, then pass the approved draft to R2V as
  `@Video1`. No current Kling schema carries a seed, so a plain re-run at `1080p` is a new take.
- No member has an extend input, and Omni `"base"` edits in place. Continue from the clip's
  `lastFrame` id (`asset_get`) as the `startImage` of a new I2V run, then concatenate (the
  `scenario-video-assembly` skill).

## Audio differs per generation

- The current line has no audio switch: the T2V, I2V, R2V, and Flash descriptions promise native
  audio. Only T2V's description names multilingual dialogue at authoring time: read the hit's
  description before counting on non-English speech elsewhere.
- Speech: the exact line in quotes after a speech verb, the speaker named by a visible trait, the
  delivery beside it ("says in an anxious tone").
- Two speakers in one shot: give each a visible trait and their own quoted line ("each speaks only
  their own line, lips in sync"). Words can come back slightly off: check each line by transcript.
- Name the sounds you want. "No music" and "no dialogue" are unreliable: when they leak, strip the
  track and add sound afterwards (`scenario-audio`).
- No generation member takes an audio input, and voices change between runs. For a recorded voice:
  - Lipsync: a video plus an audio file, or `text` with a `voiceId`, never both;
  - AI Avatar: an image plus audio.
- `generateAudio` defaults true on the 4K lines, billed per second either way, and false on Omni,
  where a reference video refuses it.
- The 4K lines speak Chinese and English; other languages auto-translate to English. Write English
  speech in lowercase and acronyms in uppercase there.
- O1 Reference Video carries source audio via `keepAudio`.

## Motion control reads two inputs

Motion Control Pro and Std require a character `image` and a driving `video`; the output keeps the
image's look and scene and the video's length. `keepOriginalSound` decides whether the source audio
survives.

- `characterOrientation` defaults differ (Std `video`, Pro `image`): set it on every run. `video`
  follows the driving clip's body direction and its camera move, for dance and full-body action.
  `image` keeps the pose, facing, and drawn style of the image, for face acting.
- Match the image to the driving video's first frame in framing and pose. One performer, one take,
  moderate speed.
- An empty prompt freezes the background: name its motion.
- When a character deforms, add an element with its views. Pro elements take a `frontalImage`; Std
  elements take `referenceImages` only.
- Seated or lying characters fail often: use I2V.

## When to pick this family, when to look elsewhere

Several jobs have two lanes here: a purpose-built member, and a general member reaching it by
prompt.

- Motion transfer: Motion Control copies a whole performance; R2V borrows motion or camera.
- Clip edits: Video Edit keeps the source frames; R2V regenerates.
- Talking head: AI Avatar and Lipsync follow a given audio track; the generation members invent the
  voice.
- 4K: the 4K lines render it natively; the current line stops at `1080p`, then an upscaler
  (`recommend`, capability `video2video`), which keeps the take.

Look outside the family when the request needs what no schema here carries: a seed, a mask, an audio
reference for generation, a keyframe timeline, or several outputs per run. Call `recommend` with the
capability (`txt2video`, `img2video`, `video2video`) and the user's own words. When two picks are
close, run the same input once on each at the lowest tier before a batch.

## Replaced members

A replaced member carries the tag `Deprecated` plus `deprecated:<successor id>`. `search` orders by
keyword score, and replaced members can come first: keep the raw `filter` above (structured
`filters` only include), and never take the first hit unread. When a request or saved payload names
one, propose the successor with the payload rebuilt from its schema and name any field it drops. Run
it once the user agrees; unattended, stop and report the proposal.

| Replaced                                         | Run instead                              |
| ------------------------------------------------ | ---------------------------------------- |
| V3 T2V Standard and Pro, 2.6 and 2.5 T2V         | T2V                                      |
| V3 I2V Standard and Pro, O1 I2V, 2.6 and 2.5 I2V | I2V (payloads with `elements` go to R2V) |
| O1 Reference Images                              | R2V                                      |
| O1 Video Editing                                 | Video Edit                               |
| V2.6 Motion Control                              | Motion Control Pro                       |

## Check the result

- `ffprobe`: size, duration, audio stream; requested seconds are not a promise.
- One contact sheet: the same character across shots; an edit differs only in the one change.
- Several shots: an `ffmpeg` scene score (`select='gt(scene,0.1)'`) lists the hard cuts.

## Worked example: two-shot character clip from a still

1. `search` with `target="models"`, `query="kling reference"`, `public=true`, and
   `filter='NOT tags = "Deprecated"'`. Pick e.g. `model_kling-v4-r2v` (a live hit at authoring time:
   re-discover each session).
2. `model_schema_get` with that id: multiPrompt shape, numeric durations, element and image caps.
3. `upload_asset` the start frame, the frontal photo, and one side view (see the `scenario` skill).
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"startImage": "asset_s", "multiPrompt": [{"prompt": "Wide shot, @Element1 in her green coat crosses the plaza toward camera, slow dolly-in. Audio: footsteps on stone, light wind.", "duration": 5}, {"prompt": "Close-up, @Element1 in her green coat smiles and says in a relieved tone: \"We made it.\" Static camera.", "duration": 4}], "elements": [{"frontalImage": "asset_f", "referenceImages": ["asset_p"]}], "resolution": "720p"}`
   for the cost estimate; re-estimate after any change.
5. Proceed only within the task's stated budget or job count; otherwise report the estimate and
   stop. Repeat `model_run` with `wait=false`, then `jobs_wait`, re-called with `pending_job_ids` on
   timeout, never a second `model_run`. On `no_match`, stop and report.
6. `asset_display` the output and review both shots with sound.

## What you can control and keep consistent

- **Start and end frame** (`startImage`, `endImage` on I2V, I2V 4K, Omni; start only on R2V and
  Flash): fix how a clip opens and lands.
- **Shots with lengths** (`multiPrompt`; not on Flash): one prompt and length per cut.
- **Elements and tagged references** (`elements`, `images`, `referenceVideos`): hold a character,
  product or place across shots and runs.
- **Video to edit** (`video` on Video Edit and Flash, Omni `"base"`): one change while length,
  motion and camera stay.
- **Driving video and orientation** (`video`, `characterOrientation`): a performance onto one image.

## Related skills

- `scenario-kandinsky`: when a seed is needed.
- `scenario-flux-video`: when keyframes must be pinned to exact frames.
- `scenario-video-assembly`: when finished shots are cut together with sound.
- `scenario-video`: for what all video families share.

## Common mistakes

- Porting an older payload to the current line: `generateAudio`, `cfgScale`, `negativePrompt`, and
  `shotType` do not exist there, and durations are numbers outside Video Edit. Rebuild from its
  schema.
- Carrying one member's caps to another: 30 seconds, 4K, `elements`, and tag syntax each change
  between members.
- An orbit from a single still: the hidden side is invented. Add an `endImage` or an element with
  several views.
- Dense on-screen text: only a short title holds.
- Skipping `dry_run`: resolution, 4K, reference videos and avatar audio length move the price, and
  4K and avatar runs are the costliest. Flag a small budget before uploading inputs, and iterate at
  `720p` or on Flash.
