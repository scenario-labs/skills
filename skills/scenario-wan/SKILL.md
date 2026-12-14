---
name: scenario-wan
description: "Use when generating or editing video with Alibaba's Wan, HappyWan, or Happy Horse models on Scenario via MCP: text-to-video, first and last frame, reference-to-video from images, clips, and audio, multi-shot dialogue, editing, restyling, or extending a clip, swapping a person or outfit, motion transfer (Animate), video from a document or web page, native audio, or a deprecated Wan id. Keywords: HappyWan, Wan 3.0, Prime, 2.7, 2.6, 2.5, 2.2 Animate, 2.1, Happy Horse, T2V, I2V, R2V, V2V."
license: MIT
---

# Scenario Wan Video

## Overview

Wan is Alibaba's video family on Scenario. It generates, and it also edits, restyles, extends, and
recasts footage: the inputs and, on HappyWan, one `taskType` field decide the job. At authoring time
the family holds three lines:

- **HappyWan and HappyWan Prime**: one schema for text, frames, references, edit, and extend.
- **Wan 3.0 and 3.0 Prime**: text, frames, references, plus a document or web page as the brief.
- **Specialists**: Wan Video Edit, the Wan Animate pair (Move, Replace), and the Happy Horse trio
  (generator, R2V, Video Edit).

Treat `model_schema_get` as the contract: field names, casing, and caps change from line to line.
The Wan image members belong to the `scenario-image` skill.

Connection and the core loop: see the `scenario` skill; model-agnostic video work: the
`scenario-video` skill; joining clips: the `scenario-video-assembly` skill. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap.

## Quick reference

Jobs and their triggers (at authoring time):

| Job                                   | Member                 | Trigger                                                 |
| ------------------------------------- | ---------------------- | ------------------------------------------------------- |
| Text to video                         | HappyWan, 3.0, Horse   | `prompt` alone                                          |
| Animate a still                       | HappyWan, 3.0, Horse   | `image`                                                 |
| Bracket a shot between two stills     | HappyWan, 3.0          | `image` + `endImage`                                    |
| Land on a closing still               | HappyWan               | `endImage` alone                                        |
| New clip from subjects, motion, voice | HappyWan, 3.0          | `referenceImages`, `referenceVideos`, `referenceAudios` |
| New clip from a named cast            | Horse R2V              | `referenceImages` (1 to 9, required)                    |
| Edit or restyle a clip                | HappyWan               | `taskType: "edit"` + `referenceVideos`                  |
| Edit or restyle a clip                | Video Edit, Horse Edit | `video` + `prompt`                                      |
| Extend a clip                         | HappyWan               | `taskType: "extend"` + `referenceVideos`                |
| Video from a document or web page     | 3.0                    | `document` or `link`                                    |
| A still character performs a clip     | Animate (Move)         | `imageUrl` + `videoUrl`, no prompt                      |
| Swap the performer, keep the shot     | Animate (Replace)      | `videoUrl` + `imageUrl`, no prompt                      |

Limits per member (read them again off `model_schema_get`; Prime tiers share their base schema):

| Member       | Clip      | Resolution        | References (image, video, audio)  | Prompt tags               |
| ------------ | --------- | ----------------- | --------------------------------- | ------------------------- |
| HappyWan     | 2 to 45 s | `480P` to `1080P` | 50, 10, 10 (45 s combined a type) | Image 1, Video 1, Audio 1 |
| Wan 3.0      | 2 to 30 s | `480P` to `1080P` | 10, 5, 5 (15 s combined a type)   | Image 1, Video 1, Audio 1 |
| Horse        | 3 to 15 s | `720P`, `1080P`   | none                              | none                      |
| Horse R2V    | 3 to 15 s | `720P`, `1080P`   | 9 images                          | character1 to character9  |
| Horse Edit   | to 15 s   | `720P`, `1080P`   | 5 images                          | @Image1 to @Image5        |
| Video Edit   | 2 to 10 s | `720p`, `1080p`   | 1 image (`referenceImage`)        | none                      |
| Animate pair | source    | `480p`, `720p`    | 1 image, 1 video                  | no prompt field           |

Rules the tables cannot hold:

- Frames and references are exclusive on HappyWan and Wan 3.0. `image` or `endImage` cannot ride
  with any `reference*` array, and edit and extend live on the reference arrays. A still that must
  speak a supplied voice goes in `referenceImages`, which guides the look without pinning frame one.
- Every `reference*` field is an array, even for one asset. A bare id is ignored.
- Tags number separately per type, in list order. Give each one a role in the prompt: an unclaimed
  reference is easily left unused.
- On HappyWan, Video 1 is the first `referenceVideos` entry. `taskType: "edit"` changes it and
  follows its length and shape (`duration` is ignored). `taskType: "extend"` continues it, and
  `duration` is the length of the new part. `auto` lets the model decide, so set the task type.
- Reference and source video seconds are billed on top of the output on HappyWan: trim the clip to
  the seconds that matter before `dry_run`.
- `duration` (Wan 3.0 default 5) takes `-1` to let the model choose the length and the price: set
  the seconds.
- `aspectRatio` defaults to `adaptive` on HappyWan and Wan 3.0 and follows the input media, else
  16:9. Fixed values run 16:9, 4:3, 1:1, 3:4, 9:16; HappyWan adds 21:9, Happy Horse adds 4:5, 5:4,
  and 9:21.
- Only Video Edit and the Animate pair take a `seed`. No member takes a negative prompt, a mask, or
  a camera parameter.
- `enableThinking` exists on Wan 3.0 only, and `document` or `link` (a public https page) switches
  it on.
- Resolution casing differs: `1080P` on HappyWan, Wan 3.0, and Happy Horse, `1080p` on Video Edit.
- Video Edit's optional `duration` truncates; `aspectRatio: "auto"` keeps the source shape.
- Animate's `720p` (default) is costlier than `480p`, and raising `numInferenceSteps` (default 12,
  up to 40) adds cost.

## Replaced members

A replaced member carries the tag `Deprecated` plus `deprecated:<successor id>`. `search` hits list
their `tags`; `model_get` (through `scenario_tool_execute_read`) shows them for a known id.

| Old member                      | Successor |
| ------------------------------- | --------- |
| Wan 2.1, 2.2, 2.5, 2.6, 2.7 T2V | Wan 3.0   |
| Wan 2.2, 2.5, 2.6, 2.7 I2V      | Wan 3.0   |

- `search` orders by keyword score, and replaced members came first at authoring time; `recommend`
  also listed one. Exclude them with the raw `filter='NOT tags = "Deprecated"'` (structured
  `filters` only include), and read a hit's tags before taking it.
- Copy the successor's id from the tag or a `search` hit. Never build it from a display name or an
  older id: a reconstructed id returned 404 at authoring time.
- When a request or saved payload names a replaced id, propose the successor with the payload
  rebuilt from its schema. Run it once the user agrees; unattended, stop and report the proposal.
- The proposal names what the successor drops. 2.7's `audio` file becomes a `referenceAudios` entry,
  which refuses `image`. 2.7 I2V's `video` (extend) moves to HappyWan `taskType: "extend"`. Wan 3.0
  has no `negativePrompt`, `seed`, `enablePromptExpansion`, `size`, or `multiShots`.

## Prompt by mode

- **Text.** Lead with the format: "one continuous take" or "three shots with hard cuts". Then one
  line per shot or beat with its time range, one action each, and the last range ending at
  `duration`. Style goes first with concrete markers ("bold cel shading, speed lines"), not a bare
  medium name. Words are executed literally, so a simile naming an object renders that object.
- **Dialogue.** Write each line word for word in quotes, in the language to be spoken, with the
  speaker named and a short voice description per speaker. Give a silence its own time range.
- **First frame.** The still fixes look and composition: re-describing it wastes the prompt, and a
  content change belongs to an edit member. The prompt carries the action and one camera move, and
  asks to keep the character's identity. A first frame only locks characters clearly visible in it.
- **References.** State each role in order: "Image 1 is the courier, take only her face, build, and
  outfit. Video 1 sets the camera move. Audio 1 is her voice." Use one character sheet per recurring
  character (front, back, face close-up, plain background, flat light) and an empty, clean location
  image. Reference only what must look identical across shots.
- **Camera from a clip.** Tag the clip and also name the move and its size: "Video 1 is a camera
  reference only: copy its slow clockwise orbit of about 20 degrees, ignore everything else". A tag
  alone is easily under-read. Set `aspectRatio`, since adaptive follows a portrait image.
- **Edit.** One instruction per change with a precise target, then what stays: "Edit Video 1: change
  only the jacket to bright red. Keep the man, the street, the walk and the timing exactly as in
  Video 1." For a local fix, name the object, its place, and the time window. Output can run a
  little short (4.88 s for a 5.00 s source at authoring time).
- **Digital twin.** On HappyWan (`taskType: "reference"`), pass a talking clip and its own audio as
  Video 1 and Audio 1, name them as one person, then write the new shot and quoted line.
- **Extend.** Describe what happens next, from the last frame onward.
- **Document or link.** Describe the video wanted; the content comes from the page.

For a long prompt, `prompt_spark` with the member's `model_id` rewrites a one-line idea on-model.

## Sound

- HappyWan and Wan 3.0 add a soundtrack while `audio` (a boolean) stays true, the default, at the
  same price either way. It follows the prompt: name the ambience, the effects, and the spoken
  lines, and close the prompt with a sound line.
- A track in `referenceAudios` becomes the soundtrack itself: a 4 second track on a 4 second Wan 3.0
  clip came back aligned at authoring time. Say what the track is: "cuts land on the beats of Audio
  1".
- Happy Horse has no audio field: sound is steered from the prompt alone.
- Video Edit and Horse Edit: `audioSetting: "origin"` keeps the source track, `auto` (default) may
  regenerate it. The Animate pair keeps it while `mergeAudio` stays true.
- HappyWan edit may return a different track: to keep the original voice, lay the source audio back
  over the edit (`scenario-video-assembly`).

## Draft low, finish once

`resolution` and `duration` both raise the price, and they compound. Draft at the lowest resolution
and the shortest length that shows the idea, then run the keeper at final settings. Without a seed
the final run is a new take: the draft validates the prompt and the references, not the pixels.
Prime is the costlier tier of each line (described as faster for HappyWan): run it only when the
user asks for it, and `dry_run` the exact payload, since `recommend`'s modeled figures can disagree.
Base HappyWan jobs can run past ten minutes: poll with `jobs_wait`, never resubmit.

## When to pick this family, when to look elsewhere

Call `recommend` with the capability and the user's own words: `txt2video` for text, `img2video` for
frames and references, `video2video` for edit, extend, restyle, and swaps. It orders the candidates
live; a missing cost figure is not a low one.

Most editing jobs have two lanes, inside the family too:

- **Purpose-built**: Video Edit, Horse Edit, the Animate pair: fixed job, short sources, suited to
  volume.
- **General-purpose**: HappyWan, the same jobs as instructions plus references, longer clips.

When the two are close, run the same input through both at draft settings. Look outside the family
for what no member offers at authoring time:

- output above 1080P, a mask, or numbered keyframes beyond a first and last frame;
- a reframe or outpaint (see `scenario-video-editing`);
- frame-accurate lip sync of existing footage to a new track (`recommend` with `audio2video`).

## Check the result

- `ffprobe`: duration, size, audio stream as asked.
- One contact sheet: each `Image n` and `Video n` named in the prompt is visibly used; for a copied
  camera move, compare the subject's angle between first and last frame.

## Worked example: change a garment in an existing clip

1. `recommend` with `capability="video2video"` and the user's request. On `no_match`, stop and
   report. Continue here when it picks HappyWan or the user asked for Wan by name. When it picks
   another member, keep that member and build its payload from its own schema.
2. `search` with `target="models"`, `query="happywan"`, `public=true`, and
   `filter='NOT tags = "Deprecated"'`. Copy the id from the hit, e.g. `model_alibaba-happywan` (a
   live hit at authoring time: re-discover each session). `query="wan"` does not return the HappyWan
   or Happy Horse lines: search each line by its own name.
3. `model_schema_get` with that id: `taskType` values, caps, defaults.
4. `upload_asset` the clip, trimmed to the seconds to change, and the raincoat photo (see the
   `scenario` skill).
5. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"prompt": "Edit Video 1: replace the jacket with the red raincoat from Image 1. Keep the action, the camera motion, her face, and the background the same.", "referenceVideos": ["asset_clip"], "referenceImages": ["asset_coat"], "taskType": "edit", "resolution": "480P"}`.
   `dry_run` does not check mode exclusivity: check the frame and reference fields yourself.
6. Proceed only within the task's stated budget or job count; otherwise report the estimate and
   stop. Re-run with `wait=false`, then `jobs_wait`, re-called with `pending_job_ids` on timeout,
   never a second `model_run`.
7. `asset_display` the draft. Check the garment, the face, and the sound against the source, then
   run once more at the final `resolution`, `dry_run` first under the same budget rule.

## What you can control and keep consistent

- **First and last frame** (`image`, `endImage`, HappyWan and Wan 3.0): fix the opening and closing
  picture.
- **Tagged references** (`referenceImages`, `referenceVideos`, `referenceAudios`): one character,
  camera move or voice across shots.
- **Named cast** (Horse R2V `referenceImages`, character1 to character9): the same cast or product
  in a new scene.
- **Edit and extend** (HappyWan `taskType`; Video Edit, Horse Edit): one change, or a continued
  clip.
- **Performer** (Animate `imageUrl`, `videoUrl`): the image decides who moves, the video how.

## Related skills

- `scenario-flux-video`: when keyframes must be numbered beyond a first and last frame.
- `scenario-viggle-video`: when motion from a dance or action clip moves onto one character image.
- `scenario-video-editing`: when a clip must be reframed or outpainted.
- `scenario-video`: for what video families share.

## Common mistakes

- Sending a clip to a second family for an edit or an extension without checking this one: HappyWan
  does both through `taskType`.
- Expecting Wan 3.0 to edit or extend: its `referenceVideos` guide a new clip. Edit with HappyWan or
  an editor member; continue from the clip's `lastFrame` id (`asset_get`) as `image` of a new run.
- Expecting an extension to contain the source: the catalog describes the output as the new part
  alone, so check its length and concatenate.
- Porting a 2.x payload: `audio` is a boolean now, not a file, and `resolution` is uppercase.
  Rebuild from the schema.
- Writing `@image1` or `character1` on HappyWan or Wan 3.0: each line has its own tag syntax.
- A long text-only multi-shot prompt with a recurring character: the look drifts. Build references
  first.
- Counting on exact in-frame text: results are uneven. Add text in post (see
  `scenario-text-overlay`).
- Animate with two or more people in the driving clip, or an image framed unlike the video: use one
  performer, same aspect ratio, similar framing.
- Trusting Animate (Replace) for a likeness: at authoring time it kept the motion exactly and lost
  the face. Test it against the general-purpose lane on the same input.
