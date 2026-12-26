---
name: scenario-magi-2
description: "Use when generating video with MAGI-2 on Scenario via MCP: a long clip of 4 to 30 seconds with sound from a timed script, a start image and optional end frame, or tagged reference images, clips and audio, with hard cuts and spoken lines in one pass. Keywords: MAGI-2, Sand AI, text to video, image to video, reference to video, multi-shot, timed prompt, long video, native audio."
license: MIT
---

# Scenario MAGI-2

## Overview

MAGI-2 (Sand AI) makes one video of 4 to 30 seconds in a single run, with generated sound. A timed
script can carry cuts, spoken lines and on-screen text, so a short ad or a scene with several shots
comes back as one file.

Use it for:

- ads, product films, game trailers and install ads that need several shots in one take;
- character and story scenes with a spoken line;
- long clips: the length goes to 30 seconds, well past most members;
- turning a blockout or a reference clip into a finished shot (Reference to Video).

It is the wrong instrument when sound is the product: the generated sound is simple and close to
mono, so for music or a carefully mixed track turn it off and add audio afterwards
(`scenario-audio`). It has no resolution setting, no draft tier and no mask, so a clip that must be
4K or edited in place belongs to another family.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic video work:
`scenario-video`. To compare it with other families on references, first and last frames or clip
edits, call `recommend`. If a sibling skill named here is missing from your available skills, load
it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

Three members, one contract for length, ratio and sound. Read `model_schema_get` for the live one.

| Member             | Inputs                                                                        | Use when                                                   |
| ------------------ | ----------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Text to Video      | `prompt`                                                                      | a scene or a timed script from words only                  |
| Image to Video     | `prompt`, `image`, optional `lastFrameImage`                                  | the clip must open on a picture, and may land on another   |
| Reference to Video | `prompt`, `referenceImages` (10), `referenceVideos` (5), `referenceAudio` (5) | characters, products or places must carry across the shots |

Shared settings at authoring time:

- `duration`: whole seconds, 4 to 30, default 5. It is the main cost lever.
- `aspectRatio`: 21:9, 16:9 (default), 4:3, 1:1, 3:4 or 9:16. On Image to Video it wins over the
  image: a picture of another shape is reframed, so pick the closest ratio.
- `generateAudio`: default true, at the same price as off. With it off the file has no audio track.
- `enablePromptExpansion`: default false. It rewrites the prompt with more detail; leave it off for
  a script you wrote shot by shot.
- `seed`: reproducibility.
- The prompt takes up to 15,000 characters.

Output at authoring time: MP4, 1920 by 1080 at 25 fps for a 16:9 request, a little longer than the
request (4.24 s for 4 s).

Reference to Video limits at authoring time:

- Images: up to 10, 30 MB each.
- Video clips: up to 5, MP4 or MOV, each 2 to 30 s and 30 s combined.
- Audio clips: up to 5, WAV or MP3, each 2 to 30 s and 30 s combined.

Every reference field takes an array, even for one file. Reference audio guides voice, timing and
mood but is not played back: a song or narration is remade.

## Worked example: a two-shot clip with a spoken line

1. `search` with `target="models"`, `query="magi-2"`; take the live id (at authoring time
   `model_sand-ai-magi-2-t2v`). No hit: stop and report.
2. `model_schema_get` with that id.
3. Write the script: one opening sentence with length, ratio, style and camera, then one line per
   timed section, the cut named, the spoken line in quotes. "4 seconds, 16:9, clean 3D animated
   style, handheld camera. 0.0-2.0 seconds: a red fox in a snowy pine forest trots toward the
   camera, breath steaming. Hard cut at 2.0 seconds. 2.0-4.0 seconds: close-up of the fox, who says
   "Winter is early this year.""
4. `model_run` with `dry_run=true` and
   `{"prompt": "<the script>", "duration": 4, "aspectRatio": "16:9"}`. Unattended, run only inside a
   budget or count the task states; otherwise report the price and stop.
5. Repeat with `wait=false`, then `jobs_wait` on the job id; re-call it on timeout, never a second
   run.
6. `asset_display` the result. Check the cut lands where written and the mouth moves on the line.

## Prompting

- Open with length, ratio, style and camera plan in one sentence, then write the action in timed
  sections ("0.0-4.0 seconds: ..."). Say where each cut falls. End the last section at `duration`.
- Put spoken lines and on-screen text in quotes. One speaker per line, written word for word.
- Image to Video: the picture fixes the look, so start each section from the image as it is and
  describe only the motion, the camera and the lines. A last frame fixes how the clip ends.
- Reference to Video: tag each reference in upload order (`@Image1`, `@Video1`, `@Audio1`) and say
  what each one is at the top of the prompt, then reuse the tags in the timed beats. A reference
  video guides motion and timing; name what to copy from it. Pass only what must look the same
  across shots: every reference is optional.
- `prompt_spark` with the member's `model_id` rewrites a one-line idea into a timed script.

## Settings ladder

There is no draft member and no resolution setting. Keep the first runs short: run the idea at 4
seconds, check the look, the cut and the voice, then raise `duration` for the take to keep. The
seconds are the cost, so `dry_run` the exact payload before a long clip or a batch, and never quote
an amount.

## Common mistakes

- Expecting a resolution, quality or draft setting: none exists. The 16:9 output was 1920 by 1080 at
  authoring time.
- Leaving generated sound on for a project whose audio is made elsewhere. Turn it off: the file then
  has no audio track.
- Passing a single reference as a bare id. Every `reference*` field is an array.
- Counting on reference audio being heard in the result. It guides the voice and timing only.
- Picking a ratio that differs from the start image on Image to Video and being surprised by the
  reframed edges.
- A script that does not end at `duration`: the last section is cut or stretched.
- A single run judged as the model's limit. Results vary by seed and wording: one take is one data
  point.
