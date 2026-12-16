---
name: scenario-pixverse
description: "Use when generating or editing video with PixVerse models on Scenario via MCP: text-to-video, image-to-video, stories up to 60 seconds in one run, multi-shot clips with cuts in the prompt, native sound and dialogue, image, video and audio references, extending a clip, swapping a person, object or background in footage, anime, clay or comic style presets, or choosing between members. Keywords: PixVerse V7, V6, V6 Max, T2V, I2V, R2V, Extend, Swap, multi-clip, video to video."
license: MIT
---

# Scenario PixVerse Video

## Overview

PixVerse on Scenario is a video family that generates, continues, and edits. It makes clips from
text or from a first frame, with optional generated sound and model-placed cuts. It adds seconds to
an existing clip. It replaces the person or the background of filmed footage from one image.

**V7 is a separate line.** One member takes text, a first frame, or image, video, and audio
references, and runs 3 to 60 seconds. Read [references/pixverse-v7.md](references/pixverse-v7.md)
before running it. Unless V7 is named, everything below is about the V6 members, seeds and checks
included.

V6 ships one member per job, and the members differ in ways that change the picture. Two of them
list a `style` field whose schema default is `anime`. Read `model_schema_get` for the member you
run: it is the contract, and the numbers below are authoring-time readings.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Pick the member by the job. Find members with `search` (`target="models"`, `query="pixverse"`,
`public=true`); names are authoring-time hits.

| Job                                    | Member                | Inputs that trigger it                             |
| -------------------------------------- | --------------------- | -------------------------------------------------- |
| Text to video, no preset look          | Max                   | `prompt`, `image` left empty                       |
| First frame to video, no preset look   | Max                   | `prompt` plus `image`                              |
| Text to video in a preset style        | T2V                   | `prompt`, `style`                                  |
| First frame to video in a preset style | I2V                   | `prompt`, `image`, `style`                         |
| Several shots in one clip              | Max, T2V, I2V         | `generateMultiClipSwitch: true`, shots in `prompt` |
| Music, effects, dialogue with the clip | Max, T2V, I2V, Extend | `generateAudioSwitch: true`, sound in `prompt`     |
| Continue a clip                        | Extend                | `video`, `prompt`, `duration` = seconds added      |
| Replace the person in footage          | Swap                  | `video`, `image`, `mode: "person"`                 |
| Replace the background of footage      | Swap                  | `video`, `image`, `mode: "background"`             |
| A story of 16 to 60 s in one run       | V7                    | `prompt` with timed shots, `duration`              |
| Characters or places from references   | V7                    | `referenceImages`, tagged in `prompt`              |
| Swap an object, or follow a clip       | V7                    | `referenceVideos` plus `referenceImages`           |

Member limits, read from the schemas at authoring time:

| Member | Duration (s)    | Aspect ratio              | `style`                    | Prompt rewrite | Notes                                             |
| ------ | --------------- | ------------------------- | -------------------------- | -------------- | ------------------------------------------------- |
| Max    | 5, 8, 10, 15    | 3 values; follows `image` | none                       | none           | Prompt cap drops to 2,048 characters with `image` |
| T2V    | 1 to 15         | 8 values, up to 21:9      | 5 presets, default `anime` | `thinkingType` | No image input                                    |
| I2V    | 1 to 15         | follows `image`           | 5 presets, default `anime` | `thinkingType` | `image` required                                  |
| Extend | 1 to 15 added   | follows `video`           | empty keeps the source     | none           | No multi-clip switch                              |
| Swap   | follows `video` | follows `video`           | none                       | no prompt      | Output up to 720p, input within 1920 by 1920      |

All four V6 generating members take `resolution` (360p to 1080p), `negativePrompt`, and `seed`.
`resolution`, `duration`, and `generateAudioSwitch` carry a cost impact in the schema: `dry_run` the
exact payload before a batch.

No V6 member takes reference images, an end frame, a text edit instruction, a per-shot field, or a
driving video. See "When to look elsewhere".

## Member choice: the style preset decides

- **Photoreal or any look the prompt sets itself:** run Max. It has no `style` field, so nothing
  overrides the prompt or the first frame.
- **A listed preset look:** run T2V or I2V and set `style` to `anime`, `3d_animation`, `clay`,
  `comic`, or `cyberpunk`. The schema default is `anime` and the list holds no empty value. At
  authoring time, T2V at 360p, 2 s: a prompt describing a real golden retriever on a beach returned
  photoreal footage with `style` left out (twice, with and without the words "photoreal live-action
  footage") and with `style` set to `anime`; a `3d_animation` run with a realistic prompt also came
  back photoreal. The preset did not restyle a prompt about a real subject. For a drawn look, say it
  in the prompt as well ("anime cel-shaded, hand-drawn") and check the first take; for a photoreal
  look that must not depend on wording, run Max.
- **Exact wording:** T2V and I2V default `thinkingType` to `auto`, a prompt rewrite. Set
  `"disabled"` when the prompt is a shot script or holds written dialogue.
- **Draft to final:** draft at the lowest `resolution` with the shortest `duration` that holds the
  action and sound off. Treat the draft as a prompt check, then rerun the kept prompt at the final
  settings. Keep the `seed` of a take you like for variations at the same settings.

## Prompt structure

Write literal, visible facts in layers: subject and action, camera, light, sound. Mood words alone
("cinematic", "dramatic") give the model nothing to render.

- **Camera:** name the move, its speed, its angle, and its target: "a slow dolly-in from a slight
  low angle". Exclusions work the same way: "move straight toward it without rotating around it".
- **Light:** state direction, color, and how it falls on the key surface.
- **One shot, one move.** Short shots stay clean. Long single shots drift.
- **On-screen text, prices, logos:** leave empty space and add them in assembly.

**Multi-shot.** The switch has no per-shot field. The shots come from the prompt and the member
places the cuts.

- Write shot by shot, one sentence per camera angle, never one long static scene. A static
  description gives the model no cut to make.
- Mark each change with a cut phrase: "cut to", "then we see", "next shot". Numbered shots with time
  ranges inside the clip length are a second accepted form.
- Give every shot a change: an action, a camera move, a new angle.
- Define each character once with fixed, checkable markers (one outfit and color, one distinctive
  feature) and repeat the same words in every shot. No V6 member has a reference input to hold
  identity.

**Sound.** With `generateAudioSwitch` on, write the sound in the same prompt as the picture.

- Per shot: ambience, effects in screen order, music, spoken lines.
- Dialogue: one line and a short reply in quotes, with the delivery stated ("teasing, with a big
  smile"). Write the lines when wording matters. With only speakers and topic, the model writes them
  itself.
- State what must be absent: "no music, no dialogue".

**First frame.** The clip opens on the image and takes its aspect ratio: prepare the still at the
target ratio first.

- Prompt only what moves: one subject action, one secondary motion, the camera. For a portrait, add
  small life signs: "breathing, eye focus, subtle facial micro movements".
- Product photo as first frame: add a preserve clause naming the identifying parts ("keep the real
  shape, colors, and compartments, invent no features").
- Transformation: describe the end state of the subject.

**Extend.** Use a two-part prompt: what happens next, then a keep list.

> Continue the scene as the boy walks slowly forward across the hill. Keep the same character,
> clothing, environment, and anime style.

- `duration` is the seconds added. Add a few seconds when a good take ends mid-action. Chain runs to
  pass the single-run cap.
- Leave `style` empty to keep the source look.

**Swap.** No prompt exists: the image is the whole instruction.

- Set `mode` on every run. The schema states no default.
- `person` puts the subject of the image in place of the subject of the clip. `background` replaces
  the scene behind the subject, which relocates filmed footage.
- `originalSoundSwitch` defaults to true and keeps the source sound. Set false for a silent result.

## When to look elsewhere

No member takes an end frame: nothing controls where a clip lands. V7 covers the other needs below,
within the limits in its reference file. Hard limits of the V6 members, at authoring time:

- No reference images for character, product, or style: identity holds through a first frame and
  repeated wording only.
- No instruction edit ("make it night", "remove the sign"). Swap changes a person or a background
  from an image, nothing else.
- No motion transfer from a driving video.
- One run tops out at 15 seconds and 1080p.

When V7 does not fit the request either, call `recommend` with the capability (`txt2video`,
`img2video`, `video2video`), the user's own words, and the required input names in `features`.

Two lanes exist for footage edits, and neither is the default:

- **Purpose-built:** Swap, a fixed operation with two inputs and no prompt. It suits volume and
  pipeline steps.
- **General-purpose:** a video member that accepts a source clip plus a text instruction. It suits
  changes Swap cannot express.

Let `recommend` order them at request time. When both fit and the output matters, run one same-input
test on each and compare.

## Worked example: a two-shot scene with dialogue

1. Member: Max, because the look is photoreal. `search` with `target="models"`, `query="pixverse"`,
   `public=true`, e.g. `model_pixverse-v6-max` (a live hit at authoring time: re-discover each
   session). No PixVerse hit: stop and report.
2. `model_schema_get` with that id confirms durations, the two switches, and the prompt cap.
3. `model_run` with `dry_run=true` and the draft payload:

   ```json
   {
     "prompt": "Shot 1: wide shot of a small harbor at dawn, low orange sun from the left raking across wet planks. A fisherman in a yellow raincoat with a gray beard coils a rope on the dock, slow dolly-in from a low angle. Sound: gulls, water lapping against wood, rope creaking, no music. Cut to shot 2: close-up of the same fisherman in the yellow raincoat with the gray beard, he looks up at the camera and says in a dry, amused voice: \"You're late. The fish aren't.\" Static camera. Sound: his voice, a distant boat engine starting.",
     "negativePrompt": "on-screen text, subtitles, watermark",
     "aspectRatio": "16:9",
     "duration": 8,
     "resolution": "360p",
     "generateMultiClipSwitch": true,
     "generateAudioSwitch": true
   }
   ```

   Unattended, a billed run starts only inside a budget or count the task states. Otherwise report
   the estimate and stop.

4. `model_run` with the same payload and `wait=false`, then `jobs_wait` with the job id. On a
   timeout, call `jobs_wait` again with `pending_job_ids`, never a second `model_run`.
5. `asset_display` the output. Check the cut, the raincoat and beard in both shots, the line against
   the lips, and the light direction.
6. Fix one thing at a time: change only the weak instruction and rerun. When the draft holds, set
   `resolution` to the final value, `dry_run` again, and run inside the same budget.
7. A take that ends mid-action goes to Extend with the output as `video`, a next-action prompt with
   a keep list, and `duration` set to the seconds missing.

## Replaced members

| Old member   | Run instead |
| ------------ | ----------- |
| Pixverse 5   | I2V         |
| Pixverse 4.5 | Max         |

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe`: duration, size (640x360 at 360p at authoring time), audio stream present only when
  `generateAudioSwitch` is on.
- Look: extract frames at 4 per second into one contact sheet and judge drawn against photographic.
- One continuous shot: `ffmpeg -i clip.mp4 -vf "select='gt(scene,0.1)',metadata=print" -f null -`
  lists cuts; none expected with `generateMultiClipSwitch` off. Only when the brief asks for a
  single shot.

## What you can control and keep consistent

- **First frame** (`image` on Max, I2V, and V7): the clip opens on it; with repeated wording, the
  only identity hold.
- **Multi-shot** (`generateMultiClipSwitch` on Max, T2V, I2V, shots written in `prompt`): cuts
  placed from the prompt, one fixed character description repeated per shot.
- **Style preset** (`style` on T2V, I2V, Extend): a listed look, also stated in the prompt since a
  real subject can override it; empty on Extend keeps the source look.
- **Extension** (`video`, `duration` on Extend): 1 to 15 s continued from the clip's ending.
- **Swap image and mode** (`image`, `mode` on Swap): which person or background goes into the
  footage.
- **References** (`referenceImages`, `referenceVideos`, `referenceAudios` on V7, tagged in
  `prompt`): characters, places, a clip to change or follow, a voice or a sound.
- **Seed and exact wording** (`seed`; `thinkingType: "disabled"` on T2V, I2V): variations of a kept
  take; a shot script run verbatim.

## Related skills

- `scenario-viggle-video`: when motion from a driving clip must move a character.
- `scenario-lipsync-avatars`: when an existing clip needs new speech, with PixVerse Lipsync.
- `scenario-kling`: when a clip needs an end frame.
- `scenario-gemini-omni`: when footage needs an instruction edit such as "make it night".
- `scenario-vidu`: when characters, props or locations must be held from indexed reference images.
- `scenario-video`: for what all video families share.

## Common mistakes

- Counting on `style` to set the look: with a real subject in the prompt, the default and an
  explicit `anime` both came back photoreal. Put the look in the prompt and check the first take.
- Passing `lastFrameImage` or `effect`: no member has them. Only V7 takes references.
- Turning the multi-clip switch on with a one-scene prompt: the model invents the cuts. Write the
  shots and the cut phrases.
- Leaving `thinkingType` on `auto` with a written shot script or exact lines: the rewrite may change
  them. Set `"disabled"`.
- Setting `aspectRatio` with a first frame on Max: it is ignored. Resize the still.
- A first-frame prompt over 2,048 characters on Max: the 5,000 cap applies to text mode only.
- Reading Extend's `duration` as the total length: it is the seconds added.
- Expecting the same prompt to repeat a good take: save its `seed` (V7 has none).
- Accepting the first take: character details, camera moves, and product finishes drift. Inspect
  each result against the brief, and check hands and moving parts.
- A hinge or mechanism that bends wrong: rerun that shot with the action described step by step.
- Fast action and fast camera moves show artifacts: simplify the move or run another take.
- Swap without `mode`, or with a source clip larger than 1920 pixels on a side: set the mode and
  resize the clip first.
