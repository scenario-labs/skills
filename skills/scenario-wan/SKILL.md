---
name: scenario-wan
description: "Use when generating or editing video with Wan models on Scenario via MCP: text-to-video, image-to-video with first and last frames, reference-to-video from images, clips, and audio, video from a document or web page, instruction-based video editing, character motion transfer or person replacement (Animate), native audio, or replacing a deprecated Wan member. Keywords: Wan 3.0, 3.0 Prime, 2.7, 2.6, 2.5, 2.2, 2.1, Alibaba, T2V, I2V, R2V, V2V."
license: MIT
---

# Scenario Wan Video

## Overview

Wan is Alibaba's video family on Scenario. At authoring time Wan 3.0 and 3.0 Prime generate from
text, frames, or references in one member each, beside two specialists: 2.7 Video Edit and the 2.2
Animate pair. Every 2.7, 2.6, 2.5, 2.2, and 2.1 T2V or I2V member is deprecated. Treat
`model_schema_get` as the contract: field names, casing, and types change between generations. Wan
2.7 Image is an image model, covered by the `scenario-image` skill.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Skip deprecated members

- A deprecated member carries the tag `Deprecated` plus `deprecated:<successor id>`. `search` hits
  list their `tags`, and `model_get` (via `scenario_tool_execute_read`) shows them for a known id.
- Copy the successor's id from that tag or from a `search` hit. Never build it from the display name
  or an older id: at authoring time `model_wan-3-0` returned 404, while the tag named
  `model_alibaba-wan-3-0`.
- `search` ranks by keyword score, and deprecated members outrank Wan 3.0 at authoring time.
  `recommend` still listed 2.7 I2V among its picks. Never take a hit without reading its tags.
- Exclude them with the raw `filter` string, `filter='NOT tags = "Deprecated"'`; structured
  `filters` only include.
- A request or saved payload names a deprecated id: propose the successor with the payload rebuilt
  from its schema, and run it only once the user agrees, in the request or in reply. Unattended
  without that approval, stop and report the proposal.
- The successor covers the lane, not every field. The proposal names what it drops:
  - 2.7 I2V's `video` (extend a clip) has no 3.0 input. Continue from the clip's `lastFrame` id
    (`asset_get`) as the start frame of a new run, then concatenate, per `scenario-video`.
  - 2.7's `audio` file becomes a `referenceAudios` entry, which refuses `image` and `endImage`.
  - `negativePrompt`, `seed`, `enablePromptExpansion`, `size`, and `multiShots` do not exist on 3.0.

## Quick reference

Members by job (at authoring time; discover ids with the filtered `search` above):

| Job                                    | Member                | Required inputs                   |
| -------------------------------------- | --------------------- | --------------------------------- |
| Text to video                          | 3.0, 3.0 Prime        | `prompt`                          |
| Animate a still, optional last frame   | 3.0, 3.0 Prime        | `prompt` + `image` (+ `endImage`) |
| Subjects, style, or motion from assets | 3.0, 3.0 Prime        | `prompt` + `reference*` arrays    |
| Video from a document or web page      | 3.0, 3.0 Prime        | `prompt` + `document` or `link`   |
| Restyle footage                        | 2.7 Video Edit        | `video` + edit `prompt`           |
| Character performs a video's motion    | 2.2 Animate (Move)    | `imageUrl` + `videoUrl`           |
| Swap the person in footage             | 2.2 Animate (Replace) | `videoUrl` + `imageUrl`           |

No Wan member reframes or outpaints at authoring time: route those to `scenario-video-editing`.

Wan 3.0 contract (3.0 and Prime shared one schema at authoring time):

- Frames and references are exclusive modes. Frames: `image`, plus `endImage` only beside it.
  References: `referenceImages` (up to 10), `referenceVideos` and `referenceAudios` (up to 5 each,
  15 s combined per type).
- Reference fields are arrays even for one asset; a bare id is ignored.
- `resolution` is `480P`, `720P` (default), or `1080P`, uppercase, unlike 2.7's `1080p`.
- `duration` is a number, 2 to 30 (default 5), or `-1` to let the model choose.
- `aspectRatio` defaults to `adaptive`, following the input media, else 16:9. Fixed values run 16:9,
  4:3, 1:1, 3:4, 9:16.
- `document` or `link` (a public https page) switches `enableThinking` on.
- `dry_run` at authoring time, 5 s on 3.0: 30 CU at 480P, 60 at 720P, 120 at 1080P. 10 s at 720P,
  and `-1`, quoted 120. Prime quoted 100 for 5 s at 720P, though `recommend` modeled it cheaper than
  3.0: price the exact payload.
- Default to 3.0, the member every `deprecated:` tag names at authoring time. Run Prime only when
  the user asks for the higher tier.

Specialist contracts:

- Video Edit takes a 2 to 10 second `video`, one optional `referenceImage` for a target look, and
  `resolution` `720p` or `1080p` (default). Its optional `duration` truncates; `aspectRatio: "auto"`
  keeps the source shape.
- Animate takes `resolution` `720p` (default, twice the price) or `480p`. `numInferenceSteps`
  (default 12, up to 40) adds cost.

## Prompt the member's job

- Text only: a full scene in natural language: subject action, one camera move, lighting, style.
- First-frame mode: motion only. The still fixes look and composition, so re-describing it wastes
  the prompt.
- Reference mode: name each input by type and order, "Image 1", "Video 1", "Audio 1", numbered
  separately per type in list order. Give each its job: "Image 1 is the courier; Video 1 sets the
  camera move."
- Video Edit: instructions, one clear change per sentence with a precise target, plus preservation
  language ("keep subject identity and camera path").
- In-frame readable text is unreliable on every member. No current member takes a negative prompt.

## Where the audio comes from

- Wan 3.0 adds a soundtrack while `audio` (a boolean) stays true, the default, at the same price
  either way. It follows the prompt, so describe the ambience and any dialogue.
- A track in `referenceAudios` becomes the soundtrack itself. At authoring time, a 4-second track on
  a 4-second clip came back aligned at full level, under a faint added noise layer, not as a remake.
  The prompt still says what it is ("Audio 1 is her voice", "cuts land on the beats of Audio 1").
- `referenceAudios` cannot ride with `image`: pass the still in `referenceImages` instead, which
  guides the look but does not pin the first frame.
- Video Edit's `audioSetting`: `origin` keeps the source track, `auto` (default) may regenerate it.
- Animate keeps the source track while `mergeAudio` stays true (the default).

## Worked example: bracket a shot between two stills

1. `search` with `target="models"`, `query="wan"`, `public=true`, and
   `filter='NOT tags = "Deprecated"'`. Copy the id of Wan 3.0, `model_alibaba-wan-3-0` at authoring
   time (re-discover each session).
2. `model_schema_get` with that id: mode exclusivity, caps, defaults.
3. `upload_asset` the opening and closing stills (see the `scenario` skill) for asset ids.
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"prompt": "She turns from the window and walks toward the door, coat swaying; slow push-in. Room tone and distant traffic.", "image": "asset_open", "endImage": "asset_close", "duration": 5, "resolution": "1080P"}`
   for the cost estimate; re-estimate after changing duration or resolution.
5. Proceed only within the task's stated budget; otherwise report the estimate and stop. Re-run with
   `wait=false`, then `jobs_wait` with the returned job id, re-called with `pending_job_ids` on
   timeout, never a second `model_run`.
6. `asset_display` the output and review motion and audio together.

## Common mistakes

- Reconstructing an id from a model's name: copy it from the `deprecated:` tag or a `search` hit.
- Combining `image` or `endImage` with any `reference*` field on 3.0: the schema forbids it.
- Porting a 2.x payload to 3.0: `audio` is a boolean there, not a file, and `resolution` is
  uppercase. Rebuild from its schema.
- Passing a single reference as a bare id instead of a one-item array: it is silently dropped.
- Expecting 3.0 to edit or extend a clip: `referenceVideos` guide a new clip. Edit with Video Edit;
  extend from the last frame.
- Re-describing the still or requesting content changes in a first-frame prompt: frames animate;
  Video Edit changes content.
