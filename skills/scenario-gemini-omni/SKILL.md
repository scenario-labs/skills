---
name: scenario-gemini-omni
description: "Use when generating, editing, extending, or upscaling video with Gemini Omni models on Scenario via MCP: text-to-video, image-to-video from first and last frames, reference-to-video with consistent characters or products, video-to-video edits (restyle, relight, swap, replace, add, remove), multi-shot clips, dialogue and native sound, 360p drafts, or a retired Omni id. Keywords: Gemini Omni 1.2 Flash, 1.1 Flash, Google, T2V, I2V, R2V, V2V, extend, upscale, 4K."
license: MIT
---

# Scenario Gemini Omni Video

## Overview

Gemini Omni, Google's video family on Scenario, splits its jobs across catalog members:

- a generator (text, first and last frames, reference images);
- Reference to Video, for subjects held from images or a short clip;
- Edit, which changes the look of existing footage;
- Extend, which appends footage to a clip;
- Upscale, which raises a clip's resolution.

A request to restyle, relight, swap, add, or remove something in an existing clip belongs to Edit,
not to a new generation. The generating members return sound in the same pass. Treat
`model_schema_get` as the contract: caps and required fields change between lines. Gemini image
models are the `scenario-gemini-image` skill's domain; Gemini TTS belongs to audio.

Connection and the core loop: see the `scenario` skill; model-agnostic video work: the
`scenario-video` skill; cutting clips together: the `scenario-video-assembly` skill. If a sibling
skill named here is missing from your available skills, load it with `skill_get` (Scenario MCP) or
ask the user to install it (https://github.com/scenario-labs/skills#install); unattended, proceed
from tool schemas and flag the gap.

## Quick reference

Limits at authoring time; re-read them with `model_schema_get`.

| Job                                 | Member                          | Trigger                                             | Limits                                                             |
| ----------------------------------- | ------------------------------- | --------------------------------------------------- | ------------------------------------------------------------------ |
| New clip from text                  | generator                       | `prompt` alone                                      | 3 to 15 s                                                          |
| Animate a still                     | generator                       | `image`, `prompt` optional                          | 3 to 15 s                                                          |
| Move between two frames             | generator                       | `image` plus `lastFrameImage`                       | 10 s at most                                                       |
| Subjects from images in a new scene | generator or Reference to Video | `referenceImages` (1 to 10)                         | on the generator, the frames count toward the 10                   |
| New clip that follows a short clip  | Reference to Video              | `referenceVideo`, alone or beside the images        | clip 3 s or less                                                   |
| Change the look of an existing clip | Edit                            | `video` and `prompt`, optional `referenceImages`    | source 15 s or less; no `duration`, no `aspectRatio`               |
| Continue a clip                     | Extend                          | `video`, `prompt`, `duration` (3 to 10 new seconds) | source 30 s or less; no `aspectRatio`                              |
| Raise the resolution                | Upscale                         | `video` and `resolution`, no prompt                 | source 15 s or less, 16:9 or 9:16, at exactly 360p, 720p, or 1080p |

- **Generators**: `duration` defaults to 8, `aspectRatio` is `16:9` or `9:16`. Reference to Video
  runs with no prompt, and has no first or last frame.
- **Edit and Extend**: the shape follows the source. Edit returns the source length. Extend returns
  the source plus the appended seconds (default 6; 8 s plus 6 gives about 14 s).
- **`resolution`** on every member but Upscale: `360p` draft, `720p` default, `1080p` and `4k`
  upscaled, not native.
- **Upscale** takes `720p`, `1080p` (default), or `4k`, one step per run: 360p to 720p or 1080p,
  720p to 1080p or 4K, 1080p to 4K. A 360p draft reaches 4K in two runs. A clip past 15 s is
  upscaled in pieces cut at shot cuts.
- **File arrays**: `referenceImages` is an array even for one image; a bare value is ignored.
- No seed, negative prompt, audio input, or mute switch exists anywhere in the family. Edit has no
  mask and no time range: the whole clip is edited.

### Settings ladder

1. Draft at `360p` with the shortest `duration` that shows the idea, and fix the prompt there.
2. Finish the approved take with Upscale. A rerun at a higher `resolution` rolls a new take.
3. `dry_run` the exact payload before each paid run. The schema flags `duration`, `resolution`,
   `referenceImages`, and the source `video` as cost inputs. Price scales with seconds times tier,
   and an Extend job is priced on its source too, so a longer source costs more.

### Replaced members

At authoring time 1.2 Flash was current, 1.1 Flash deprecated, and the unversioned Flash members
retired. A previous-line member maps to the same-named member of the current line.

- A deprecated member carries `Deprecated` plus `deprecated:<successor id>` in its `search` tags.
  Exclude them with the raw `filter='NOT tags = "Deprecated"'`.
- A retired id fails `model_schema_get` and `model_run` with a 410 whose
  `details.replacementModelId` names a successor. That successor may itself be deprecated: follow
  the chain to an untagged member.
- Read one id's tags with catalog `model_get` through `scenario_tool_execute_read`. `recommend` can
  still return a deprecated member, so check every pick's tags.
- A saved payload names an old id: propose the current member with the payload rebuilt from its
  schema, naming every field dropped, clamped, or added (Extend's `prompt` became required). Run it
  only once the user agrees. Advance approval covers the swap, not a changed value such as a shorter
  `duration`. Unattended without that approval, stop and report the proposal.

## Prompting the generators

The prompt is the only lever for shot structure and sound.

- Stack one sentence: framing and camera move, subject and action, place and time, light, mood.
- **State the shot structure.** The model may cut between angles when the prompt is silent. For one
  take, write "single continuous shot". For several shots, list them with "hard cut" between them.
- Write the action as timed beats (`[0-4s] ...`) for anything past one movement. A timed one-shot
  prompt carried three reference images (person, place, product) through one take.
- End with an `Audio:` line naming what should be heard. Leave it out and the model chooses.
- **Dialogue**: describe the speaker, then "says" plus the exact words in quotes. Size the line to
  the clip: about two words per second; longer lines come out rushed or cut. One action, then one
  line. A 4 s, 360p run with one such line, plus "She says every word exactly once", returned the
  line spoken once, word for word, at authoring time. The 360p draft carries black bars inside the
  640x360 frame (5 to 6 percent top and bottom). Writing "no black bars, no letterbox" in the prompt
  did not remove them. Crop the draft with the `cropdetect` values, or judge the 720p tier, which
  was not measured.
- **On-screen text**: quote the exact string and say where it sits. Large text on a sign held at
  authoring time; small type garbles.

Example:
`One continuous low tracking shot across a rain-slick plaza, overcast soft light. [0-4s] A courier skips forward and catches a falling leaf. [4-8s] She holds it up in triumph. Audio: light rain, footsteps on wet stone.`

### References and frames

- `referenceImages` carry the look of each subject. Re-describing a subject fights the images: call
  it "the character" or "the product" and spend the words on action, setting, camera, and sound.
- Name each reference by order or by a short phrase ("image one", "the cat in this picture") when
  several are attached.
- Cover the angles the clip will show: several angles of one subject tighten the hold, and with
  front-only references the camera tends to stay near that angle. Distinct subjects share one scene,
  and they still appear with no prompt.
- For an exact opening composition, pass the still as `image` on the generator, which also takes
  references beside it.
- To chain clips, start each one from the last frame of the previous one as `image`, and repeat
  wardrobe, light, and setting in every prompt.
- The schema does not state what `referenceVideo` carries (movement, subject, or look). Test it on a
  draft before a pipeline depends on it.

## Prompting Edit and Extend

Edit keeps the motion, camera path, timing, and length of the source. Only the look moves.

- Write two parts: what stays (subject, setting, camera, lighting, timing), then the single change.
  `Keep the kitchen, the counters, and the camera exactly the same, then change the wall color to deep blue.`
- Make the keep-list complete. With only "keep the car", the street and the time of day can be
  replaced. Close a short edit with "Keep everything else the same." At authoring time a complete
  keep-list with one change (jacket to red, 360p, 5 s source) returned 5 s at the source shape, only
  the jacket changed, source audio still present.
- Time a change on an action in the footage, not on a timestamp: "at the moment of the clap".
- **Swap from a picture**: add `referenceImages` and say which picture replaces what, plus the keep
  clause. A style picture restyles the same way ("restyle this video to match the painting").
- **Relight, season, weather**: a few words do it ("make it night time").
- **Remove or replace a class**: name the shared trait ("remove all of the people in red").
- **Chain edits**: one change per run, each run taking the previous output as `video`. An artifact
  persists down the chain: keep every version and branch from an earlier clean one.

Extend continues from the source's last frames. Its prompt says what happens next, not what the clip
already shows. Review the join: some takes glitch or replay footage. Run Extend at the final tier
when the result will pass 15 s, since Upscale will not take it whole.

## When to pick this family, when to look elsewhere

Pick it when the job fits one of the rows above and these limits hold:

- two aspect ratios only, `16:9` and `9:16`;
- 15 s per generated clip, 15 s per edited source, 30 s per extended source;
- sound comes from the prompt only: no audio file drives lips or music, and no switch mutes it;
- an edit covers the whole clip, with no mask, time range, or re-timing;
- no seed, so a take cannot be reproduced.

A request past those limits belongs to another model. Run `recommend` with the capability
(`txt2video`, `img2video`, `video2video`, or `audio2video`) and the user's own words. Two lanes
usually answer:

- **Purpose-built**: a member made for one job (an upscaler, audio-driven lip sync, motion
  transfer).
- **General-purpose frontier**: a current flagship video model that covers the job among others.

Neither wins by default: let `recommend` order them, `dry_run` each, and test close pairs on one
input at draft settings.

## Check the result

Use what the job returns, then one local look at the file; run a heavier check only when the brief
depends on it.

- `ffprobe`: duration (4.0 s for `duration` 4), size, one audio stream.
- Bars: `ffmpeg -i clip.mp4 -vf cropdetect=24:2:0 -frames:v 30 -f null -` prints the real picture
  size.
- Spoken line: `ffmpeg -i clip.mp4 -vn -ac 1 -ar 16000 a.wav`, then one local speech-to-text pass;
  the text must equal the quoted line, once. Only when a line is quoted.
- Sound: listen to one take only when the brief depends on it (voice, room tone, mouth on the line).

## Worked example: swap a product in an existing clip

The user has a 10 s 16:9 clip of a hand placing a bottle, and a photo of the new bottle.

1. `search` with `target="models"`, `query="gemini omni"`, `public=true`,
   `filter='NOT tags = "Deprecated"'`. Pick by job, here `model_google-omni-1-2-flash-edit` (a live
   hit at authoring time: re-discover each session).
2. `model_schema_get` with that id: required fields, caps, and defaults.
3. `upload_asset` the clip and the photo (see the `scenario` skill) to get asset ids.
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"video": "<clip asset id>", "referenceImages": ["<photo asset id>"], "prompt": "Keep the hand, the table, the background, the lighting, the camera, and the timing exactly the same. Replace the bottle with the bottle in the reference image, present from the very first frame. Keep everything else the same.", "resolution": "360p"}`.
   Unattended, continue only inside the task's budget; otherwise report the price and stop.
5. Rerun `model_run` without `dry_run` and with `wait=false`, then `jobs_wait` with the returned job
   id, re-called with `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the draft. Compare it with the source for anything changed that was not named,
   and check the shape and the sound.
7. For the keeper, `model_schema_get` on the Upscale hit, then `model_run` with
   `parameters={"video": "<draft asset id>", "resolution": "1080p"}`, `dry_run` first under the same
   budget rule. Run it as in step 5, `jobs_wait` until no `pending_job_ids` remain, then
   `asset_display` the result.

## What you can control and keep consistent

- **First and last frame** (`image`, `lastFrameImage` on the generator): fix how a clip opens and
  ends; the last frame as the next `image` chains shots.
- **Reference images** (`referenceImages`, up to 10): hold a character, product or place across
  clips, or bring one into existing footage on Edit.
- **Shot list, timed beats, quoted dialogue** (`prompt`): cuts or one take, when each action lands,
  the exact line.
- **Source clip** (`video` on Edit and Extend): motion, camera and timing stay; Extend adds 3 to 10
  s after it.
- **Duration and tier** (`duration` 3 to 15 s, `resolution`, then Upscale): length per clip; a 360p
  draft finished at delivery size, same take.

## Related skills

- `scenario-lipsync-avatars`: when an audio file must drive the lips.
- `scenario-ltx`: when a take must be repeatable from a seed.
- `scenario-ltx-editing`: when a change must target a time range of an existing clip.
- `scenario-video-assembly`: to join approved clips, sound and titles into a finished video.
- `scenario-video`: for video rules shared across families.

## Common mistakes

- Overlooking this family for shots built from stills. At authoring time, three stills as
  `referenceImages` with a timed "single continuous shot" prompt gave one take with no cut. Two
  stills with three shots and hard cuts written in the prompt gave two cuts, both subjects matching
  their stills.
- Generating a new clip when the user asked to change an existing one: that is Edit.
- Running an id a note, `recommend`, or the user named without reading its tags: follow its
  `deprecated:` successor to a current member.
- Drafting at `4k`: the costliest tier. Draft at `360p`, then Upscale the keeper.
- A cut inside a planned single take: write "single continuous shot", or list the shots.
- An edit that changed a watch, a screen, or the background: complete the keep-list and rerun.
- An edit that returns the source unchanged or an unrelated clip: rerun once before rewriting.
- Asking Edit for new motion, cuts, a camera move, or re-timing: they are locked to the source.
- Passing `duration` or `aspectRatio` to Edit, or `aspectRatio` to Extend: not in their schemas.
- Sending Upscale a clip at a non-standard size or ratio: resize it to an exact size first.
- A dialogue line too long for the clip, or an exact count of actions: shorten the line, plan two to
  four takes, and trim in an editor.
- Expecting to edit or mute the source's sound: no field does it. Replace the track with the
  `scenario-video-assembly` skill.
