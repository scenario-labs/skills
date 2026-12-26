---
name: scenario-runway
description: "Use when generating or editing video with Runway models on Scenario via MCP: text-to-video or first-frame image-to-video (sequenced actions, camera choreography), extending a clip from its last frame, editing real footage (remove, swap or replace a person or product, restyle, relight, change weather or background) with keyframe-pinned images, an edited start frame from tagged references, ProRes or HDR delivery. Keywords: Runway ML, Gen4.5, Gen-4.5, Gen-4, Aleph 2, Ruby, T2V, I2V, V2V."
license: MIT
---

# Scenario Runway Video

## Overview

Runway's family on Scenario covers a shot from still to delivery, one member per step. Gen4.5
generates a clip from text or a first frame. Aleph 2 rewrites existing footage, changing what the
prompt names while the source motion, audio and structure carry over. The Gen 4 image member builds
the start frame for a generation or the edited frame that steers an edit. Ruby converts a finished
SDR clip to HDR. Discover them with `search`; `model_schema_get` is the contract.

Connection and the core loop: the `scenario` skill; model-agnostic video work: the `scenario-video`
skill. If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

The job follows from the member and its inputs (names and caps read off the live schema at authoring
time):

| Job                                     | Member      | Inputs                                            | Behavior                                                        |
| --------------------------------------- | ----------- | ------------------------------------------------- | --------------------------------------------------------------- |
| Generate from text                      | Gen4.5      | `prompt`                                          | `aspectRatio` honored, two shapes only; `duration` 2 to 10 s    |
| Animate a still                         | Gen4.5      | `image` + `prompt`                                | opens on that frame; shape follows it, `aspectRatio` ignored    |
| Extend a clip                           | Gen4.5      | the clip's last frame as `image` + `prompt`       | a new clip to join after the first; no video input exists       |
| Edit footage by instruction             | Aleph 2     | `video` + `prompt`                                | rewrites visuals; source motion and structure persist           |
| Edit footage toward a target look       | Aleph 2     | `video` + `prompt` + `keyframes` or `promptImage` | up to 5 images, each pinned to a moment                         |
| Edit or combine stills, place a subject | Gen 4 image | `referenceImages` (1 to 3) + `prompt`             | one image at a fixed output size; tags `@image_1` to `@image_3` |
| SDR to HDR                              | Ruby        | `video`, no prompt                                | content and size unchanged; HDR10, HLG, HDR ProRes, EXR frames  |

What separates the members (Gen4.5, Aleph 2, and Gen 4 image each cap `prompt` at 1,000 characters):

- **Gen4.5.** Silent output. No last frame, no reference images, no video input. Has `seed`.
  `outputFormat` delivers MP4, ProRes, PNG sequence, 10-bit SDR, or HDR; HDR and 10-bit cost more.
  `proresProfile` sets the ProRes codec; HDR ProRes takes only 422, 422 HQ, and 4444.
- **Aleph 2.** Source up to 30 seconds and 16 MB, separate limits: a high-bitrate clip hits the size
  cap first. No strength dial, no duration, ratio, or resolution setting. At authoring time a 5 s
  640x360 source came back as a 5 s 1920x1080 clip: do not count on the output size matching the
  source. Has `seed`. Same `outputFormat` list minus HDR.
- **Gen 4 image.** No text-only run, no mask, no seed. `aspectRatio` is one of 16 pixel sizes, and
  the larger ones cost more.
- **Ruby.** Source up to 40 seconds, under 4096 px per side, SDR only. It is the HDR step after an
  Aleph edit; Gen4.5 needs none.
- Gen4 Turbo is replaced by Gen4.5.

An Aleph edit costs more than a generation, about three times for 10 seconds at authoring time, and
its price follows the source video: `dry_run` the exact payload. It runs for minutes: `jobs_wait`
can time out mid-job, so re-call it with `pending_job_ids`. ProRes and frame-sequence outputs play
as an SDR preview; the `.mov` or `.zip` is the download. Set `outputFormat` when the user names a
post format: the default is MP4.

## Gen4.5 prompts follow the mode

Write present-tense prose. Text mode needs both the visuals and the motion described: subject and
action, then location, light and look, then the camera move and shot type. A first frame fixes
subject, composition, and palette: spend the whole prompt on motion, camera, and atmosphere. Defects
in the still (a malformed hand) carry into the clip, so fix the still first.

- Order beats explicitly ("kneels, then rises, camera cranes up") and give multi-beat prompts 8 to
  10 seconds of `duration`. A beat can carry its second ("after the third second the camera pushes
  in").
- Name camera moves plainly (locked camera, pan, dolly, tracking, orbit, crane), one or two per
  clip.
- To bring in something the first frame does not show, write an action and then a revealing move
  ("she walks toward camera, then the camera pans left to reveal a bear").
- Slow, complex human motion is where limbs morph; fast, simple camera shots hold up.

`aspectRatio` takes pixel pairs (`"1280:720"`, `"960:960"`). Text mode accepted only the 16:9 and
9:16 pairs at authoring time; get other shapes (1:1, 4:3, 3:4, 21:9) from a first frame with that
geometry.

To extend, read the finished clip with `asset_get` and take the asset id in `lastFrame.assetId`.
Pass it as `image` with a prompt on what happens next, then join the two clips (see
`scenario-video`).

## Aleph changes what you name, and reads a pinned image as the whole frame

An Aleph prompt states the edit: remove, swap, restyle, relight, change the weather or the
background. Everything unnamed persists, including the source camera motion and audio. Added
elements can have their own action: say they start outside the frame, then how each arrives ("the
hand starts outside the frame, then reaches in and takes the cup"). Do not count on Aleph to
re-choreograph the footage or add camera moves; when the motion must change, generate with Gen4.5.

Pin up to 5 images to steer the edit. `keyframes` places each image (`uri`) on the source by
`seconds` or by `at` (a 0 to 1 fraction), never both. `promptImage` places it on the output by
`positionType` plus `timestampSeconds` or `positionPercentage`. The two arrays are alternatives,
never combined, and each is an array even for one image.

A pinned image is not a subject cutout: Aleph takes the whole image as the look of the frame at that
moment. In two person-replacement runs at authoring time, a character shot on a gray studio
backdrop, pinned at the start, turned the footage's street into that studio, and one run also lost
the walk. So pin a frame that already shows the finished result:

1. Take the frame of the source where the change reads most clearly: the widest moment, or the frame
   where an added or removed object should be seen. `asset_get` returns the two ends as
   `firstFrame.assetId` and `lastFrame.assetId`. For any other frame, run
   `model_scenario-video-to-image-seq`, the platform's one frame extractor.
2. Edit that frame with the Gen 4 image member until it is right: the frame as `@image_1`, the new
   character, product, or backdrop as `@image_2`, a prompt saying what `@image_2` brings and that
   everything else in `@image_1` stays. Set `aspectRatio` to the size matching the footage. Several
   edits can stack in the one frame.
3. Pin the edited frame at the moment it was taken from, and keep the prompt on what changes and how
   added elements move.

At authoring time this route kept the footage's street, camera, walk, and wave for the whole clip,
and the new person took the face and hair of the pinned frame.

- **Pin two frames of the finished person.** With one pinned frame the clothing did not carry,
  though the prompt named it. Two edited stills of the same person in the same outfit (one cut from
  the source at `at: 0`, a second view at `at: 0.6`) held the outfit for the whole clip.
- Name the outfit in the prompt as well: "the young man in the long yellow raincoat shown in the
  pinned frames ... wears it for the whole clip". Check the outfit anyway.
- Calling a pinned frame "the reference frame" in a second keyframe swapped the face but kept the
  old jacket.

When the edited clip looks wrong, rework the still, not the video prompt: a still costs less than a
video run. On a clip with several cuts, the shot the frame came from comes out closest to it, so
split the source into shots and edit each with its own frame.

## Tagged references on the image member

One reference is an edit, two or three a combination; the prompt assigns the roles. Name the tag,
name its subjects, then state the new shot: "The man and the cat in @image_1 stand outside the
workshop at dusk, medium shot." For a new character in the same world, say a completely new
character is wanted and that the people in the reference must not appear. To branch, feed an output
back as a reference and ask for the new angle, repeating the props that must stay.

## When to pick this family, when to look elsewhere

Hard limits settle most cases. Look elsewhere, with `recommend` and the capability in brackets, when
the job needs:

- sound, dialogue, or lip sync in the generated clip (`txt2video`, `img2video`, or `audio2video`);
- a clip longer than 10 seconds in one run, a last-frame anchor, or character and location
  references passed straight to the video model (`img2video`);
- an edit that changes duration or ratio, or a source over the Aleph caps that cannot be trimmed
  (`video2video`);
- a still from text alone, a masked edit, or more than three references (`txt2img`, `img2img`);
- higher resolution: upscaling is a separate step (`video2video`).

For an edit of existing footage there are two lanes. Aleph is the purpose-built editor: motion and
structure kept by design, no strength to tune. General-purpose video models that take a video
reference do the same jobs from a prompt and may need no edited frame. Assume neither: call
`recommend` with `capability="video2video"` and the user's own words as `prompt`, and follow its
`next_step`. When two picks are close, run both on the same short clip. Unattended, only inside the
task's budget or count; otherwise report both prices. A model the user already works with and has
approved is a reason to stay on it.

## Check the result

- `ffprobe`: duration equals the source, size (1920x1080 whatever the source at authoring time),
  audio stream.
- A five-frame contact sheet: the background is the footage's, the person and outfit those of the
  pinned frames, at start, middle and end.
- A backdrop that turns gray or an unchanged jacket means the pinned frame was not an edited frame
  of the footage, or only one frame was pinned.

## Worked example: replace a person in real footage

1. `search` with `target="models"`, `query="runway"`, `public=true`, e.g. `model_runway-aleph-2` and
   `model_runway-gen4-image-editing` (live hits at authoring time: re-discover each session). No
   hit: stop and report.
2. `model_schema_get` for both ids before anything else.
3. Trim or compress a source over the caps (see `scenario-video`); `upload_asset` the clip and the
   character image (see the `scenario` skill). `asset_get` the clip and note `firstFrame.assetId`.
   Extract a second frame at about 60% of the clip.
4. Build the edited frame: `model_run` on the image member with `dry_run=true` and the exact
   `parameters={"referenceImages": ["asset_first_frame", "asset_character"], "prompt": "Replace the man in @image_1 with the young man in the yellow raincoat from @image_2, same pose and position. Keep the street, light, and framing of @image_1 unchanged. Take nothing of the background of @image_2.", "aspectRatio": "1280:720"}`.
   Unattended, run each paid step only inside the budget or count the task states; otherwise report
   the estimate and stop. Run it with `wait=false` and `jobs_wait` until no `pending_job_ids`
   remain, then `asset_display` the result. Redo it until person and street are both right, then
   edit the second frame the same way, with the first edited frame as `@image_2` so the outfit
   matches.
5. `model_run` on Aleph with `dry_run=true` and the exact
   `parameters={"prompt": "Replace the man with the young man in the long yellow raincoat shown in the pinned frames. He wears it for the whole clip. Keep the walk, the wave, the street, and the camera unchanged.", "video": "asset_clip", "keyframes": [{"uri": "asset_edited_start", "at": 0}, {"uri": "asset_edited_later", "at": 0.6}]}`;
   re-estimate after any trim, same budget rule.
6. Repeat with `wait=false`, then `jobs_wait` the returned job id, re-calling with
   `pending_job_ids`; a timeout is not a failure and never justifies a second `model_run`.
7. `asset_display` the output; check the person and the outfit, the action, and the background in
   every shot.

## What you can control and keep consistent

- **Start image** (`image` on Gen4.5): sets the opening frame; a clip's last frame passed back
  extends a shot.
- **Keyframes** (`keyframes` or `promptImage` on Aleph 2): pin up to 5 edited frames to a second or
  a fraction of the clip; two frames of the finished person held the outfit.
- **Tagged references** (`referenceImages` on the Gen 4 image member, `@image_1` to `@image_3`): say
  what each image keeps or brings to an edited frame or a start frame.
- **Output format** (`outputFormat` on Gen4.5 and Aleph 2; Ruby for HDR10, HLG, HDR ProRes, EXR
  frames): one delivery format for every shot of an edit.

## Common mistakes

- Pinning a character or product shot on a plain backdrop: the backdrop replaces the scene. Pin an
  edited frame of the footage.
- Sending both `keyframes` and `promptImage`, or `seconds` with `at`: exclusive alternatives.
- Passing one pinned image or one reference as a bare value: arrays only, a bare value is ignored.
- Restating the first frame in an image-mode prompt: prompt motion and camera instead.
- Passing `aspectRatio` as `"16:9"` or alongside `image`: pixel pairs only, and a first frame
  overrides it.
- Asking Aleph to re-choreograph the source or add camera moves: its motion persists by design.
- Expecting sound or lip sync from Gen4.5: add audio in a later step (see `scenario-video`).
- Asking Aleph for HDR, or sending Ruby an HDR source: edit in SDR, then convert.
- Expecting Ruby to recover detail: it changes dynamic range only.
