---
name: scenario-luma-video
description: "Use when generating or editing video with Luma Ray models on Scenario via MCP: text-to-video, image-to-video from a start frame, start and end frame, seamless loops, HDR for grading, editing or restyling footage with motion kept (relight, swap a character, outfit or background, remove an object, guide frames, keyframes, pose and depth controls), or reframing to a new aspect ratio by outpainting. Keywords: Luma, Dream Machine, Ray 3.2, Ray 3, Edit, Modify, Reframe, T2V, I2V, V2V."
license: MIT
---

# Scenario Luma Video

## Overview

Luma's video line on Scenario is three members, one per kind of work. Ray 3.2 generates a shot from
text or from frame anchors. Ray 3.2 Edit changes footage you already have while keeping its motion
and timing. Ray 3.2 Reframe outpaints a clip to a new aspect ratio. Route by member before tuning
anything. No member takes a sound setting or an audio input: plan voice, music, and effects as a
later step. Luma's image models belong to the `scenario-luma-image` skill. Discover the live set
with `search` and treat `model_schema_get` as the contract.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

The job follows from the member and the inputs (names from the live schemas):

| Job                                    | Member          | Inputs that trigger it                                  |
| -------------------------------------- | --------------- | ------------------------------------------------------- |
| Shot from text                         | Ray 3.2         | `prompt` alone                                          |
| Animate a still                        | Ray 3.2         | `startFrame` + `prompt`                                 |
| Move between two stills                | Ray 3.2         | `startFrame` + `endFrame` + `prompt`                    |
| Seamless loop, or HDR output           | Ray 3.2         | `loop: true`, `hdr: true`                               |
| Continue a clip                        | Ray 3.2         | the clip's last frame as `startFrame`, joined afterward |
| Change, add, remove, relight, restyle  | Ray 3.2 Edit    | `video` + `prompt`, `editStrength` or `autoControls`    |
| Carry one edited frame across the clip | Ray 3.2 Edit    | `video` + `prompt` + `startFrame` (the guide frame)     |
| Change that lands at chosen moments    | Ray 3.2 Edit    | `video` + `prompt` + `keyframes`                        |
| New aspect ratio with generated edges  | Ray 3.2 Reframe | `video` + `aspectRatio` + `prompt`                      |

Limits per member (values at authoring time, read them off `model_schema_get`):

| Member          | Length                                | `resolution`      | Other                                                                         |
| --------------- | ------------------------------------- | ----------------- | ----------------------------------------------------------------------------- |
| Ray 3.2         | `"5s"` or `"10s"`                     | 540p, 720p, 1080p | six `aspectRatio` values, 9:16 through 21:9; no video or reference input      |
| Ray 3.2 Edit    | follows the source, no maximum stated | 540p, 720p, 1080p | nine strengths, five structure controls, 64 keyframes, `hdr` at 720p or 1080p |
| Ray 3.2 Reframe | follows the source, no maximum stated | 540p, 720p, 1080p | the same six ratios; `prompt` and `aspectRatio` required; no `hdr`            |

On Ray 3.2 the options veto one another:

- `duration` is a unit string, `"5s"` or `"10s"`, never a number.
- `"10s"` is a text-only length: it refuses `loop`, `hdr`, `startFrame`, and `endFrame`.
- `endFrame` is valid only alongside `startFrame`.
- `hdr` requires 720p or 1080p.

`duration`, `resolution`, and `hdr` each move the price on Ray 3.2, and 1080p also waits longer.
Edit and Reframe bill longer sources more. `dry_run` the exact option set before a batch. No member
takes a seed, a negative prompt, or more than one output per run.

### Replaced members

Modify Video is replaced by Ray 3.2 Edit, Video Reframe by Ray 3.2 Reframe. Parameter names differ
(Modify took `firstFrame` and `mode`, not `startFrame` and `editStrength`): read the successor's
schema, never carry a payload over.

## Generate: prompt the shot, and move it

Write the prompt as one shot in natural language: shot size and angle first, then the subject
mid-action, then place, time of day, light, and atmosphere, then one named camera move. Roughly 50
to 300 words suit this family. Add one physical consequence of the action (droplets scattering, dust
rising); concrete lighting language lands directly.

- **Two motion instructions.** State what the subject does and what the camera does as separate
  sentences. Text-only runs do not always deliver a named camera move, so check it on the first
  take.
- **Order the action from its starting state.** "It starts folded, then spreads" plays in that
  order. The part of the subject the prompt names is the part the framing favors.
- **Size the action to the length.** One action per 5 seconds. A 10 second run can finish the action
  and then repeat it, so use `"10s"` for sustained motion.
- **Start frame.** Settle the still first, then prompt only the motion. When the prompt brings in
  someone new, give their path and action, or the model chooses both. A 2D or anime still keeps its
  style.
- **End frame.** Two stills define the move: a product front view to a top view, a calm wide to a
  closer storm, the last frame of one shot to the still of the next. Describe the move between them.
  Add an end frame when the action is fast or the face is small or cut off in the start frame: it
  holds the character.
- **No reference slot.** Identity travels only in the start and end frames. Across shots, approve
  one still per shot and repeat the same character description in every prompt.
- **Loop.** Hold motion intensity constant (steady rain, drifting steam) so the cycle closes.
- **Longer than the cap.** Take the last frame of the clip as the next `startFrame`, prompt the next
  action, and join the clips (the `scenario-video-assembly` skill).
- **Changing one word drifts the rest.** Restate what must stay whenever you change a detail between
  takes.

Explore at 540p or 720p and render only kept shots at 1080p. A different resolution is a new
generation, so review the final again. Set `hdr: true` when the clip will be color graded: it keeps
shadow and highlight detail, and it looks flat until graded.

## Edit: strength, structure, guide frames

Ray 3.2 Edit keeps the source's motion and timing and changes how it looks. The prompt describes the
change. Three choices shape the result.

**How far to go.** `editStrength` is a nine-step ladder, `adhere_1` through `reimagine_3`, default
`adhere_1`. Adhere stays close, flex restyles but keeps recognizable elements, reimagine transforms.
Higher steps make the new look hold better and the motion match less.

- Adhere: light, texture, color, time of day, weather. Use it when the original voice will be laid
  back over the picture, so mouths still match.
- Flex: the subject changes and the movement must stay (outfit, character, environment). For a
  character swap, start at `adhere_3` or `flex_1`.
- Reimagine: a full transformation into another medium or world.
- `autoControls: true` lets the model pick the settings. Never send it with `editStrength`.

**What to lock.** Five toggles each read one structure from the source: `faceControlEnabled` (same
people), `poseControlEnabled` (body movement, with `poseControlStrength` `precise` or `coarse`),
`depthControlEnabled` (layout), `normalsControlEnabled` (object shape and surface),
`trajectoryControlEnabled` (motion paths). Turn on what must survive. For a character re-skin, lock
pose and leave the face unlocked. Three sliders from 0 to 1 loosen a lock: `depthControlBlur`,
`normalsControlAugmentation`, `trajectoryControlSparsity`.

**What to show.** A prompt alone handles relights, weather, a wardrobe color, or removing named
objects; it is uneven for anything the model must invent. Show the target instead:

- `startFrame` is one guide frame. Export the first frame of the clip, edit it with an image model
  into the target look with the composition unchanged, and pass it. The edit is bounded by that
  frame, so regenerate the still until it is right.
- `keyframes` is an array of up to 64 `{keyframeImage, keyframeIndex}` items, where `keyframeIndex`
  is a frame position in the source, not a time in seconds (`asset_get` reports the clip's
  `frameRate` and `nbFrames`). Use it for a change that happens during the shot: leave the opening
  as filmed and place the edited frame where the transformation should be complete, pose matched to
  the real frame at that index.
- `startFrame` and `keyframes` are mutually exclusive.

Prompt wording that helps: name what stays ("keep the same character and the camera move"), name
only the items to remove, and say how long an effect lasts ("when the flame appears, keep it until
the end of the clip"). Keep edited shots short: practitioners report characters decohering past
roughly 10 seconds and identities swapping at occlusions (untested on Scenario at authoring time:
check the first output). On fast or handheld footage, a stylized target holds where a photoreal one
breaks. The schema does not say whether source audio is returned, so keep the original track and lay
it back.

Reframe is the narrow tool: it adds picture around the source to reach the new ratio and never
crops, tracks a subject, or lets you place the source in the canvas. Prompt only the new area
(`"continue the marble counter downward and the softly lit wall upward"`), then check that the
subject and any key information still read in the new shape.

## When to pick this family, when to look elsewhere

Pick it for a silent cinematic shot from text or stills, HDR footage meant for grading, a seamless
loop, or an edit of real or generated footage where motion and timing must hold under explicit
structure locks. Look elsewhere when the request crosses a hard limit:

- sound, dialogue, or lip sync in the same pass;
- identity from reference images, a reference video, or several shots in one run;
- more than 10 seconds from text, or more than 5 seconds from a frame, in one generation;
- output above 1080p;
- a native extend of an existing clip, a masked edit, or a reframe that crops and follows a subject;
- exact logos, on-screen text, or counts: composite real logo files afterward.

Editing and reframing each have two lanes: a purpose-built member with fixed behavior (the Edit
structure locks, the Reframe outpaint) and general-purpose frontier video models that take the same
job from a prompt and references. Being able to do the job is a filter, not a choice. Decide live:
call `recommend` with the `capability` (`txt2video`, `img2video`, `video2video`) and the user's own
words. Test close pairs on one input at the lowest resolution and shortest clip.

## Check the result

Use what the job returns, then one local look at the file; run a heavier check only when the brief
depends on it.

- `ffprobe` duration, size and streams: 5.0 s at 960x540 for a 5 s source. Read whether an audio
  stream exists: at authoring time one run had one, another none.
- One contact sheet of 8 frames against the source: for an outfit change, the new outfit from the
  first frame to the last, with the same person, walk, street and camera.
- A camera move: compare the first and last frames with the views asked; the subject keeps its
  shape.
- A frame difference to the source shows which seconds the edit touched, when the brief needs it.

## Worked example: a new outfit on filmed footage, motion kept

1. `search` with `target="models"`, `query="luma ray"`, `public=true`. Take the current edit member,
   e.g. `model_luma-ray-3-2-edit` (a live hit at authoring time: re-discover each session).
2. `model_schema_get` with that id: strengths, controls, and exclusions before anything else.
3. `upload_asset` the 6 second source clip (see the `scenario` skill), then export its first frame
   as an image asset (the `scenario-video-editing` skill).
4. Edit that frame into the target look: the `scenario-luma-image` skill, or `recommend` with
   `capability="img2img"`, prompt "change only the outfit to an orange mountaineering suit, keep the
   person, pose, and composition", run through the same `dry_run` and budget rule as step 5.
   `asset_display` it and redo it until pose and framing match the source frame.
5. `model_run` with the edit `model_id`, `dry_run=true`, and the exact
   `parameters={"prompt": "Keep the same man, his walk, the street, and the camera move. Change only his outfit to the orange mountaineering suit shown in the guide frame, with harness and gloves, for the whole clip.", "video": "asset_v", "startFrame": "asset_g", "editStrength": "flex_1", "poseControlEnabled": true, "resolution": "540p"}`;
   re-estimate after any option change. Unattended, run only inside the task's budget or count;
   otherwise report the price and stop.
6. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`. On `no_match`, stop and report.
7. `asset_display` the draft against the source: motion match, hands, background figures. Motion
   drifted: step down to `adhere_3`. Look did not take: step up to `flex_2`. Then `dry_run` and run
   the kept payload at 1080p, and review again.

## What you can control and keep consistent

- **Start and end frame** (`startFrame`, `endFrame`, Ray 3.2): fix the first and last picture; the
  only route for identity across shots (see "Generate").
- **Loop** (`loop`, Ray 3.2 at `"5s"`): the clip ends where it begins.
- **HDR** (`hdr`, Ray 3.2 and Edit, 720p or 1080p): keeps highlight and shadow detail so shots grade
  to one look.
- **Structure locks** (`faceControlEnabled`, `poseControlEnabled`, `depthControlEnabled`,
  `normalsControlEnabled`, `trajectoryControlEnabled`, Edit): keep the source's people, movement,
  layout, shape or motion paths through an edit.
- **Edit strength** (`editStrength`, Edit): from a light touch to full reimagining.
- **Guide frame or keyframes** (`startFrame` or `keyframes`, Edit): show the target look at chosen
  moments (see "Edit").

## Related skills

- `scenario-seedance`: when identity from references, native sound or a video guide is needed.
- `scenario-minimax-video`: when sound and dialogue must come in the same pass.
- `scenario-ltx-editing`: when a clip must be extended forward or backward, or a time range retaken.
- `scenario-sonilo`: when a silent clip needs sound generated for it.
- `scenario-video`: for what all video families share.

## Common mistakes

- `duration: 5` or `"5"`: Ray 3.2 takes the unit string, `"5s"` or `"10s"`.
- A 10 second loop, HDR grade, or frame anchor: `"10s"` excludes all three; drop to `"5s"`.
- `editStrength` with `autoControls`, or `startFrame` with `keyframes`: each pair is mutually
  exclusive on Edit.
- A style image or character sheet as `startFrame` on Edit: the guide is an edited frame of the clip
  itself, same pose and framing.
- A `keyframeIndex` in seconds: it is a source frame position, and `keyframes` is an array even for
  one item.
- Expecting sound: the family returns picture only. A character may still mouth words.
- Prompting the whole scene on Reframe: the prompt describes only the added canvas.
- Expecting an edit to touch only what was named: removals can alter light elsewhere or add
  background figures, so compare against the source and restate what stays.
- Replacing a speaking character and expecting the lips to hold: use a high adhere step, or redo
  voice and lip sync afterward.
- Fast action from a start frame on the first take: subjects morph and props multiply, so plan
  retries or a simpler move.
- Vibrant, whimsical, or hyper-realistic in a Ray prompt: they degrade quality in this family.
