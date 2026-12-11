---
name: scenario-grok-imagine-video
description: "Use when generating or editing video with Grok Imagine models on Scenario via MCP: text-to-video, image-to-video from a start frame, end frame or timed keyframes, reference-to-video with @image tags, dialogue with preset voices, prompt-based edit, restyle, replace or swap in an existing clip, extending a clip, or choosing first-frame versus reference conditioning. Keywords: Grok Imagine Video 1.5, Lite, R2V, Grok Edit Video, Grok Extend Video, xAI, T2V, I2V, V2V, lip sync."
license: MIT
---

# Scenario Grok Imagine Video

## Overview

Grok Imagine, xAI's video family on Scenario, splits its jobs across single-purpose members:
generation from text or frames, reference-to-video, prompt editing of an existing clip, and clip
extension each live in their own model, so picking the member is picking the job. Every clip comes
with sound and no switch turns it off. Discover the members with `search` and treat
`model_schema_get` as the contract: members agree on prompt style and disagree on every cap. The
Grok Imagine image models belong to the `scenario-grok-imagine-image` skill.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work: the
`scenario-video` skill; joining clips: the `scenario-video-assembly` skill. If a sibling skill named
here is missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user
to install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool
schemas and flag the gap.

## Quick reference

Pick the member by job (input names from the live schema):

| Job                                | Member            | Trigger                                                   |
| ---------------------------------- | ----------------- | --------------------------------------------------------- |
| Text-to-video                      | Video, Video Lite | `prompt` alone; `aspectRatio` auto lands on 16:9          |
| Animate a still                    | Video, Video Lite | `image` + `prompt`; auto follows the image ratio          |
| Land on a given frame              | Video             | `lastFrame`, alone or with `image`                        |
| One shot through several stills    | Video             | `keyframes`: image + `timestamp` each                     |
| Dialogue in a chosen voice         | Video, R2V        | `voices` + `<AUDIO_0>` in the prompt                      |
| Carry people, products, clothing   | R2V               | `referenceImages` + `prompt` tagging `@image1`            |
| Restyle, swap, add, remove, re-set | Edit Video        | `video` + a prompt naming the change                      |
| Continue a clip                    | Extend Video      | `video` + a next-action prompt; `duration` is new seconds |

Caps are per member, so read them off `model_schema_get`. At authoring time:

| Member       | Inputs beyond `prompt`                                | `resolution`                      | `duration`               |
| ------------ | ----------------------------------------------------- | --------------------------------- | ------------------------ |
| Video        | `image`, `lastFrame`, `keyframes` (4), `voices` (3)   | 480p, 720p (default), 1080p       | 1 to 15 s                |
| Video Lite   | `image`                                               | same; its 1080p is a 720p upscale | 1 to 15 s                |
| R2V          | `referenceImages` (1 to 14, required), `voices` (3)   | 480p (default), 720p              | 1 to 15 s                |
| Edit Video   | `video` (required)                                    | none: source cut to 8.7 s at 720p | none                     |
| Extend Video | `video` (required, up to 15 s of it is read, at 720p) | none                              | 2 to 10 s new, 6 default |

- The three generation members take 1 to 4 `numOutputs` and ten `aspectRatio` values including auto.
  On R2V, auto is 16:9.
- On the standard Video member, `lastFrame`, `keyframes`, or `voices` each make the run 720p, billed
  as such, whatever `resolution` says. Its 1080p exists only for plain text or start-frame runs. At
  authoring time a run with `voices` at 480p returned 848x480, so read the delivered size off
  `asset_get`.
- `keyframes`, `voices`, and `referenceImages` are arrays even for one value: a bare value is
  ignored.
- No seed, negative prompt, mask, camera parameter, audio switch, audio input, or video reference
  exists on the generation members. Edit Video and Extend Video take one clip and one prompt, no
  image.

### Which conditioning

- `image` locks frame one. The clip opens on that exact composition and animates out of it.
- `lastFrame` pins the ending. Alone, the model invents the opening; with `image`, the clip travels
  from one to the other, so the prompt describes only the in-between.
- `keyframes` pin up to four stills inside the clip, each as
  `{"image": "asset_x", "timestamp": 4.0}`. Timestamps sit strictly inside the clip (0.1 to 14.9 s),
  at least a third of a second apart. Pin the two ends with `image` and `lastFrame`.
- `referenceImages` carry people, objects, and clothing through the shot without deciding how it
  opens. R2V has no text-only run and no first frame. One clean subject per reference keeps control;
  a busy reference dilutes it.

If the opening must match a composition exactly, render that still and pass it as `image`. When only
a face, product, or outfit must hold, use R2V.

### Replaced members

The unversioned Grok Imagine Video is replaced by the current standard Video: same inputs, capped at
720p.

## Prompt the shot

Write like a director, in present tense: scene, camera, style, motion, audio. Keep one continuous
shot, one dominant camera move, and physical actions instead of named emotions. 80 to 150 words
touching at least three of those layers beat a one-line scene.

- **With a start frame, write the motion only.** Camera move, subject action, mood. Restating what
  the image shows invites changes nobody asked for.
- **Name the camera in shot vocabulary**: dolly, truck, pedestal, orbit, crane, rack focus,
  handheld, POV. To get a zoom and not a dolly, say "static camera, only the lens zooms".
- **Ask for the take you want.** Open with "one continuous shot, no cuts": the family otherwise
  tends to cut, fade, or dissolve. State the final frame and tell the camera to hold it, or pin it
  with `lastFrame`.
- **Several actions go as timed beats**, one action per range ("0 to 5 seconds ... 5 to 10 ..."),
  the last ending inside `duration`.
- **Start from an image for physics and action.** Text alone drifts on object physics and fights;
  build the still first, pick the keeper, then animate it. Match `aspectRatio` to the still.
- **Tag every reference and give it a job.** Tags bind by array order: `@image1` is
  `referenceImages[0]` (`<IMAGE_1>` also works). An open prompt lets the model drop or blend
  references, so say what each one is and does: "@image1 is the courier, @image2 the scooter she
  rides, @image3 the alley". For one character, pass several views (front, profile, full body) and
  list the traits to hold: "keep her exact face, hairstyle, and leather jacket in every frame".
- **Across clips, repeat the fixed blocks.** Paste the same character description, time of day, and
  light wording into every prompt of a sequence.

Editing prompts run shorter than generation prompts and name only what changes. For a prompt that
needs help, `prompt_spark` rewrites a draft for the member in hand.

## Sound and dialogue

The prompt is the whole mixing desk. Sound effects and ambience arrive with no instruction, and so
can music or stray lines.

- End every prompt with an audio line that names the sounds wanted: "Audio: rain on glass, distant
  traffic, her line clear. No music."
- Write the spoken line in quotes after a speech verb, with the delivery in two or three words: She
  says calmly: "We're live."
- Size the line to the clip. About four short sentences fill 15 seconds; more text makes the
  character rush.
- Keep one speaker per shot and little body movement. Two characters in frame blur who speaks, so
  cut between single-speaker clips.
- For a chosen voice, pass up to three presets in `voices` and bind each in the prompt. Voice tags
  count from zero: `<AUDIO_0>` is `voices[0]`, while image tags count from one. "The courier says in
  <AUDIO_0>: 'Two minutes.'" At authoring time a 3 s, 480p run with one preset (`eve`) spoke the
  quoted line once, lips moving, rain under it and no music.
- A prompted voice changes from run to run. Name the same preset on every clip of a sequence; when a
  voice must be identical or studio grade, re-voice the finished cut (see the `scenario-audio`
  skill).
- Video Lite's catalog description warns its audio can be very quiet: judge dialogue on the standard
  member.

## Edit, extend, and chain

- **Edit Video** changes footage it is given: restyle, swap or recolor an object, change outfit,
  setting, weather, or time of day, add or remove an element. Write one change, then a keep clause:
  "Change only the jacket to bright red. Keep the man, the street, the walk, and the camera." Chain
  single edits instead of stacking them. It takes no reference image, so a replacement is described
  in words. The source is cut to 8.7 seconds at 720p: trim to the segment first with
  `model_scenario-video-cut`, the platform's one cut tool.
- **Extend Video** adds footage after the end of the clip. The prompt is the next action only, not a
  new scene: open with a bridge ("the shot continues"), keep the light and cast, restate the audio.
  Fill the requested seconds: after a camera move, add a second beat. `duration` counts new footage,
  and the file holds source plus new part (a 5 s source with `duration` 2 returned 7 s at 1280x720
  at authoring time), so it needs no joining.
- **Bridge with the last frame** when the next clip needs a new prompt, a new angle, or more than
  Extend allows: save the last sharp frame of the clip and pass it as `image` on a generation
  member.
- **Never build on a drifted segment.** A face or wardrobe error carries down the chain, so
  regenerate the faulty clip before extending or bridging from it.
- To extend from an earlier moment, cut the clip there first: Extend always starts at the end.
- Neither tool states what happens to the source sound. Listen to the output.

## When to pick this family, when to look elsewhere

Inside the family, draft on Video Lite or at 480p and short `duration`, approve, then run the keeper
on the standard member. Approve stills before any video, and each chained part before the next.
`dry_run` prices each payload.

Look elsewhere past a hard limit:

- a clip longer than 15 seconds in one pass, or native output above 1080p;
- a video, audio, or voice sample as reference (motion transfer, voice cloning, lip sync to a given
  track);
- a silent output, or sound from a switch instead of the prompt;
- an edit driven by a reference image, a mask, or a time range, or a source longer than 8.7 seconds;
- a seed for repeatable takes.

Each job has two lanes: a purpose-built member (an editor, extender, lip sync, or upscaler) and a
general-purpose video model. Neither wins by default. Call `recommend` with the capability
(`txt2video` for text, `img2video` for start-frame and reference jobs, `video2video` for edit and
extend), the user's own words, and required input names in `features`. Test close pairs on one
input. A model the user has already approved stays the default.

## Check the result

Use what the job returns, then one local look at the file:

- `ffprobe`: duration, size (848x480 for 480p with `voices`), audio stream.
- Spoken line: extract the audio (`ffmpeg -i clip.mp4 -vn -ac 1 -ar 16000 a.wav`) and transcribe it
  locally; the text must match the quoted line. Only when a line is quoted.
- Sound: listen to one take only when the brief depends on it.

## Worked example: two-line dialogue from references

1. `search` with `target="models"`, `query="grok imagine video"`, `public=true`. Match the member by
   name: references want e.g. `model_xai-grok-imagine-video-1-5-reference-to-video` (a live hit at
   authoring time: re-discover each session).
2. `model_schema_get` with that id: fields, caps, defaults, and the allowed `voices` values.
3. `upload_asset` the character sheet, the product still, and the location still (see the `scenario`
   skill) to get asset ids, in the order the tags will use.
4. `model_run` with that `model_id`, `dry_run=true`, and the exact
   `parameters={"prompt": "One continuous shot, no cuts. @image1 is the courier: keep her exact face, braid, and yellow rain jacket. She stands in the alley from @image3 holding the thermos from @image2. Slow dolly-in to a medium close-up. She lifts the thermos, looks at the camera, and says in <AUDIO_0>, warm and quick: 'Still hot. Told you.' The camera holds on her smile to the last frame. Audio: light rain, a scooter passing, her line clear. No music.", "referenceImages": ["asset_courier", "asset_thermos", "asset_alley"], "voices": ["eve"], "duration": 6, "resolution": "480p", "aspectRatio": "9:16"}`
   for the cost estimate; re-estimate after any change to duration, resolution, or `numOutputs`.
   Unattended, run only inside the task's budget or count; otherwise report the price and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`. On `no_match`, stop and report.
6. `asset_display` the output and watch it with sound: identity, the line, and the voice are judged
   by eye and ear. Once approved, re-run at 720p. The takes differ, since no seed exists.

## What you can control and keep consistent

- **Start, end, and timed keyframes** (`image`, `lastFrame`, up to 4 `keyframes`, on Video): fix the
  opening, the landing frame, and stills at chosen seconds.
- **Reference images** (`referenceImages`, 1 to 14 on R2V, tagged `@image1`): hold people, products
  and clothing across shots without fixing frame one.
- **Preset voices** (`voices`, up to 3 on Video and R2V, bound by `<AUDIO_0>`): keep the same
  speakers on every clip of a sequence.
- **Timed beats and quoted lines** (`prompt`): when each action lands and the exact spoken words.
- **New footage length** (`duration` on Extend Video, 2 to 10 s): how much continuation is added.

## Related skills

- `scenario-lipsync-avatars`: when a supplied voice track must drive the mouth.
- `scenario-viggle-video`: when motion from an existing clip must move a character.
- `scenario-ltx-editing`: when an edit must target a time range of a clip.
- `scenario-pruna-video`: when a clip must run past 15 seconds in one pass.
- `scenario-video-assembly`: to join approved parts into one video with sound.

## Common mistakes

- Leaving audio to the default: generic music or stray lines appear. Direct the sound in every
  prompt.
- Prompting an exact opening frame on R2V: references guide identity, not frame one. Pass the still
  as `image` on a generation member.
- Asking 1080p with `lastFrame`, `keyframes`, or `voices`: the run is made and billed at 720p. R2V
  stops at 720p and defaults to 480p.
- Writing `<AUDIO_1>` for the first voice or `@image0` for the first image: voices count from zero,
  images from one.
- Passing one reference or voice as a bare string: it is ignored. Use an array.
- Feeding Edit Video a long clip: only the first 8.7 seconds are processed. Trim first.
- Reading Extend's `duration` as total length: it counts new footage only, and the file is longer
  than it (source plus new).
- Chaining from a clip whose character drifted: the error compounds. Regenerate it first.
- Stacking camera moves or contradictory directions ("zoom in as the camera pulls back"): one
  dominant move per shot.
