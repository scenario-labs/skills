---
name: scenario-gemini-omni
description: "Use when generating, extending, editing, or upscaling video with Gemini Omni models on Scenario via MCP: text-to-video, image-to-video from first and last frames, reference-to-video keeping a character, product, or place consistent, appending footage to a clip, restyling footage by prompt, native audio with dialogue and ambience, or replacing a retired Gemini Omni member. Keywords: Gemini Omni 1.2 Flash, 1.1 Flash, Omni Flash, Google, T2V, I2V, R2V, V2V, extend, upscale, 4K."
license: MIT
---

# Scenario Gemini Omni Video

## Overview

Gemini Omni, Google's video family on Scenario, splits its modes across catalog members:

- a generator (text, first and last frames, references);
- Reference to Video for subject consistency;
- Edit to restyle footage, and Extend to append footage;
- Upscale to raise a clip one tier.

Every generating member returns audio in the same pass. Treat `model_schema_get` as the contract:
caps and required fields change between lines. Gemini image models are the `scenario-gemini-image`
skill's domain; Gemini TTS belongs to audio.

Connection and the core loop: see the `scenario` skill; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Route to a current member

Gemini Omni retires whole lines. At authoring time 1.2 Flash was current, 1.1 Flash was deprecated,
and the original unversioned Flash members were retired.

- A deprecated member carries `Deprecated` plus `deprecated:<successor id>` in its `search` tags.
  Exclude them with the raw `filter='NOT tags = "Deprecated"'`.
- A retired id fails `model_schema_get` and `model_run` with a 410 whose
  `details.replacementModelId` names a successor. That successor may itself be deprecated: read its
  tags and follow the chain to an untagged member.
- Read one id's tags with catalog `model_get` through `scenario_tool_execute_read`; a retired id
  answers 410 there too.
- `recommend` still ranked 1.1 Flash at authoring time: check every pick's tags.
- A request or saved payload names an old id: propose the current member with the payload rebuilt
  from its schema, and run it only once the user agrees, in the request or in reply. Unattended
  without that approval, stop and report the proposal.
- The proposal names every field the rebuild drops, clamps, or adds. Advance approval covers the
  swap, not a changed value: a shorter `duration` or an Extend prompt the user never wrote still
  needs the user. Unattended, report it and stop.

Payload changes from 1.1 to 1.2, read from the schemas:

- Extend's `prompt` is now required.
- `resolution` now moves price: 8 s quoted a flat 160 CU at any tier on 1.1, but 38 to 334 on 1.2.
- Reference caps rose from 7 (5 on Edit) to 10; generator `duration` now reaches 15.

## Quick reference

| Member             | Mode                | Required                                        | Caps at authoring time                       |
| ------------------ | ------------------- | ----------------------------------------------- | -------------------------------------------- |
| 1.2 Flash          | text or frames      | `prompt` or `image`                             | `referenceImages` up to 10, frames included  |
| Reference to Video | consistent subjects | `referenceImages` (1 to 10) or `referenceVideo` | clip 3 s or less, alone or beside the images |
| Edit               | restyle a clip      | `video` (15 s or less) and `prompt`             | `referenceImages` 1 to 10                    |
| Extend             | continue a clip     | `video` (30 s or less) and `prompt`             | `duration` 3 to 10 appended, default 6       |
| Upscale            | one tier up         | `video` at exactly 360p, 720p, or 1080p         | 15 s or less; 16:9 or 9:16                   |

- **Generators** (1.2 Flash, Reference to Video): `duration` 3 to 15 (default 8), `aspectRatio`
  `16:9` or `9:16`. A `lastFrameImage` needs `image` and caps `duration` at 10.
- **Edit and Extend**: no `aspectRatio`; the shape follows the source. Edit has no `duration`.
  Extend's output is source plus appended seconds (8 s plus 6 returns about 14 s).
- **`resolution`** on every member but Upscale: `360p` draft, `720p` default, `1080p` and `4k`
  upscaled.
- **Upscale**: `720p`, `1080p` (default), or `4k`, one step only: 360p to 720p or 1080p, 720p to
  1080p or 4K, 1080p to 4K. An Extend output past 15 s cannot be upscaled: run Extend at the final
  tier.
- No seed, negative prompt, or audio field exists anywhere in the family.

## Cost

`dry_run` quotes on 2026-11-29 (re-quote before spending):

- **Generator, 8 s**: 38 CU at 360p, 112 at 720p, 168 at 1080p, 334 at 4K. Price scales with seconds
  times tier; 15 s at 720p quoted 210. A first frame and 1 or 2 references did not move it.
- **Edit, 12 s source at 720p**: 188 CU, or 78 at 360p.
- **Extend, same source**: 230 CU for 3 appended seconds, 328 for 10. Each quote matched the
  source's Edit price plus the generator's rate per appended second, so a longer source costs more.
- **Upscale, 12 s at 720p**: 84 CU to 1080p, 334 to 4K.

Draft at `360p`. Upscale keeps the approved take, while a regeneration at a higher tier rolls a new
one. Upscale goes one step per run, so a 360p draft reaches 4K in two runs.

## Prompting

No member has an audio switch: the prompt is the only lever. On the generators:

- Open with one continuous shot and the camera setup, then the subject and set.
- Write the action as timed beats (`[0-4s] ...`) for anything past one movement.
- End with an `Audio:` line naming what should be heard, spoken words in quotes. Leave it out and
  the model chooses.

Reference to Video takes the subject's look from `referenceImages`; re-describing it fights the
images. Call the subject "the character" or "the product" and spend the words on action, setting,
camera, and sound. Several angles of one subject tighten the hold, and distinct subjects share one
scene. With no prompt the subjects still appear. For an exact opening composition, pass that still
as `image` on 1.2 Flash, which also takes references beside it.

Edit is the inverse: motion, camera path, and timing are locked from the source; only the look
moves. Lead with the change ("make it winter", "swap the red car for a vintage blue Beetle"), then
list what stays the same. Never ask for new choreography, cuts, or camera moves.

Extend continues from the source's last frames. Its prompt says what happens next, not what the clip
already shows.

## Worked example: a mascot short with a consistent character

1. `search` with `target="models"`, `query="gemini omni"`, `public=true`,
   `filter='NOT tags = "Deprecated"'`. Pick by mode, here `model_google-omni-1-2-flash-r2v` (a live
   hit at authoring time: re-discover each session).
2. `model_schema_get` with that id: required fields, caps, and defaults.
3. `upload_asset` two or three angles of the mascot (see the `scenario` skill) to get asset ids.
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"prompt": "One continuous low tracking shot across a rain-slick plaza, overcast soft light. [0-4s] The character skips forward and catches a falling leaf. [4-8s] It holds the leaf up in triumph. Audio: light rain, footsteps on wet stone, one bright chirp.", "referenceImages": ["asset_a", "asset_b"], "duration": 8, "aspectRatio": "16:9", "resolution": "360p"}`.
   Unattended, continue only inside the task's budget; otherwise report the price and stop.
5. Rerun `model_run` without `dry_run` and with `wait=false`, then `jobs_wait` with the returned job
   id, re-called with `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the draft and review it with sound: the audio is part of the deliverable.
7. For the keeper, `model_schema_get` on the Upscale hit, then `model_run` with
   `parameters={"video": "<draft asset id>", "resolution": "1080p"}`, `dry_run` first under the same
   budget rule. Run it as in step 5, `jobs_wait` until no `pending_job_ids` remain, then
   `asset_display` the 1080p result.

## Common mistakes

- Running an id a note, `recommend`, or the user named without reading its tags: follow its
  `deprecated:` successor to a current member.
- Drafting at `4k`: the tier moved price nearly ninefold at authoring time.
- Describing the reference subject's appearance in the prompt: identity comes from the images.
- Asking Edit for new motion, cuts, or re-timing: they are locked to the source.
- Passing `duration` or `aspectRatio` to Edit, or `aspectRatio` to Extend: not in their schemas.
- Packing a multi-scene story into one run: one run holds one continuous shot; carry a beat further
  with Extend, or sequence shots with the `scenario-video-assembly` skill.
