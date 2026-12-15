---
name: scenario-magi
description: "Use when generating video with Sand AI's MAGI models on Scenario via MCP: 4 to 30 second clips from a timed shot script, cuts that land on cue, spoken lines in several languages, exact on-screen text, a first frame with an optional last frame, up to 10 reference images plus video and audio references, a blockout or playblast turned into finished shots, game ads from an asset kit, or a job blocked by the content checker. Keywords: MAGI-2, Sand AI, T2V, I2V, R2V, multi-shot, dialogue."
license: MIT
---

# Scenario MAGI

## Overview

MAGI turns one long, timed script into one video of up to 30 seconds, with cuts, dialogue, and
on-screen text where the script puts them. That precision is the reason to pick it. Generated sound
is the reason to plan a second step: it is simple, dull, and close to mono.

Claims here come from about 60 MAGI-2 clips made at authoring time, across all three members, each
checked against its prompt. [references/evidence.md](references/evidence.md) holds what was measured
and one full prompt that ran.

Connection and the core generation loop: see the `scenario` skill in this repo. Assembly: the
`scenario-video-assembly` skill. Voices and music: `scenario-audio`. Films past 30 seconds, or a
song that must play as supplied: `scenario-happywan-films`. If a sibling skill named here is missing
from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Find the members with `search` (`target="models"`, `query="magi"`, `public=true`) and read each with
`model_schema_get`. At authoring time there were three:

| Job                                      | Member             | Inputs beside `prompt`                                 |
| ---------------------------------------- | ------------------ | ------------------------------------------------------ |
| Scene from text                          | Text to Video      | none                                                   |
| Animate a still, or go from A to B       | Image to Video     | `image`, optional `lastFrameImage`                     |
| Keep characters, products, places, shots | Reference to Video | `referenceImages`, `referenceVideos`, `referenceAudio` |

Shared fields, with caps as read at authoring time:

- `prompt`: required, 15,000 characters.
- `duration`: a number from 4 to 30. It moves the price. The default is 5, so always set it.
- `aspectRatio`: `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`. The default is `16:9`.
- `generateAudio`: on by default, at no extra cost. Off returns a file with no audio track.
- `enablePromptExpansion`: leave it `false` for a timed script, since a rewrite can move the beats.
- `seed`: optional.
- There is no resolution, negative-prompt, or edit field. Every ratio comes out at about 1080p and
  25 fps. A draft is a shorter clip, not a smaller one.

Reference to Video takes up to 10 images, 5 videos, and 5 audio clips. Videos and audio run 2 to 30
seconds each, 30 seconds in total per type. Pass arrays, even for one asset: a bare value is
ignored.

## Write a timed script

1. Open with one sentence: length, ratio, style or format, and the camera plan. "Generate a
   15-second, 3:4 photoreal fragrance commercial, macro, one continuous shot."
2. Describe each subject once, with a stable name and exact counts.
3. Put each time range on its own line (`0.0-4.0 seconds`), then the action. Cover zero to the end
   with no gap, and match the total to `duration`.
4. Name every cut: "Hard cut to a low side view." For one take, write "one continuous shot, no
   cuts".
5. Give each spoken line a speaker, a delivery, and the exact words in quotes. Write it in the
   language it is spoken in. One speaker per shot, about two words per second.
6. Put on-screen text in quotes, with its position. Add "Timecodes are instructions only and must
   not appear in the image."
7. Close with light, palette, sound, and constraints. Write "No music" when you want none.

What that buys, as measured: every requested text-to-video cut landed within about half a second, 7
of 8 text jobs were spelled exactly, small counts held, and spoken English, French, and Japanese
lines came back word for word. Lines usually start within half a second of the script, but a few
started up to 6 seconds late.

Describe what you want, not what you fear. "Aurora-free sky" produced an aurora.

## Frames and references

**Image to Video**

- The `aspectRatio` setting wins over the picture. A still of another shape is reframed and its
  edges are redrawn, so crop the still to one of the six ratios first.
- Start the first time range on the still's own framing. A first beat that reframes makes the video
  jump away from the picture.
- `lastFrameImage` lands exactly, end-card text included.
- Keep the camera on one side of a moving vehicle. Swinging around it reads as the vehicle turning.

**Reference to Video**

- List the references at the top, per type, in upload order: `@Image1`, `@Video1`, `@Audio1`. Say in
  words what each one is, what to keep, and what to ignore. Reuse the tags in the beats.
- A blockout in `referenceVideos` drives staging and cuts: eight cuts landed within 0.3 seconds of
  the source. Name every stand-in shape and what it becomes. Extras that a fast camera passed still
  came out as faceless figures, so keep extras out of the fast shots.
- **Reference audio guides, it is never played back.** Songs and narration are remade. For an exact
  song or voice, turn `generateAudio` off and lay the real track under the clip
  (`scenario-video-assembly`).
- State a product's geometry in words, even with a sheet attached. Look at the picture first and
  describe that product. For one kettle the line was "the handle arches front to back, in line with
  the spout": without it, the handle came back turned 90 degrees.
- From a multi-view sheet, say "one object, several views: never show the sheet itself".
- When a logo must be exact, overlay the real file in assembly and leave clean space for it in the
  last time range.
- Feed it stills with natural texture. Glossy, over-sharpened generated stills came back as fake,
  exaggerated material.

## What to keep away from it

- **Sound-led work**: use its sound as a guide track, or turn it off and build the mix separately.
- **2D animation with several cuts**: motion and anatomy slipped in all three tests. Keep 2D to one
  shot, animated from a still.
- **Live counters and HUD numbers**: they wobble. A counter tied to one visible action per change
  ("each tap adds one shell") did hold.
- **Seamless continuation of a clip**: from the last seconds plus the last frame it keeps the cast
  and set, but the join shows a small jump. Plan a cut there, or `recommend` with `video2video` for
  a member that extends.
- **Fast full-body action**: let the camera carry the speed.

To compare families before committing, run `recommend` with the capability (`txt2video`,
`img2video`) and the user's own words. A member too new to be measured can be missing from that
ranking, which is not a low rank.

## When a job fails

- **Fails in under 20 seconds, "flagged by a content checker"**: harmless prompts get caught, and
  the error names no cause. A product ad blocked five times with a long prompt passed with the same
  images and a shorter one. Retry once with a shorter, plainer prompt before changing references.
- **"Took too long" or "temporarily unavailable"**: one unchanged retry worked both times.
- Renders took 2 to 12 minutes, and up to 23 with a reference video. Progress stays at 0 until the
  end, so it says nothing about health. Keep calling `jobs_wait` with `pending_job_ids`, and never
  submit the job again while it runs.
- Unattended, count a retry as a run against the budget or count the task states, even when the
  failed job was reimbursed. With no room left, report the error and stop.

## Worked example: a 15 second two-person scene from references

1. `search` as above and pick the Reference to Video member, e.g.
   `model_sand-ai-magi-2-reference-to-video` (a live hit at authoring time: re-discover each
   session). If there is no match, report it and stop.
2. `model_schema_get` with that id: confirm the fields and caps.
3. `upload_asset` the location and the two character stills (see the `scenario` skill).
4. `model_run` with `dry_run=true` and these parameters, with the script below as `prompt`:

```json
{
  "prompt": "<the script>",
  "referenceImages": ["asset_barge", "asset_mender", "asset_visitor"],
  "aspectRatio": "16:9",
  "duration": 15,
  "enablePromptExpansion": false
}
```

```text
Generate a 15-second, 16:9 live-action scene, 35mm, quiet and strange, three shots with hard cuts.
@Image1: the location, a barge used as an umbrella workshop at blue hour. Keep the barge and light.
@Image2: the mender. Keep her face, cape, and thimbles. Ignore the studio background.
@Image3: the visitor. Keep his face, jacket, and the broken umbrella. Ignore the studio background.

0.0-5.0 seconds
A low camera glides over still water toward the barge in @Image1.
5.0-10.0 seconds
Hard cut to a medium shot of @Image3 at the deck's edge, slow push-in. He holds up the umbrella and says, embarrassed: "It came back like this."
10.0-15.0 seconds
Hard cut to @Image2. She turns the umbrella in her hands and says, dry and calm: "Leave it with me." The camera drifts slowly back.

Sound: lapping water, creaking rope, the two lines, each said once. No music.
Two people only. Timecodes are instructions only and must not appear in the image. No subtitles.
```

5. Report the price. Unattended, run only inside a budget the task states; otherwise stop here.
6. The same call with `wait=false`, then `jobs_wait` until no `pending_job_ids` remain.
7. `asset_download`, then check: cut times, each face against its still, each line, and stray text.
   An agent cannot judge the sound from frames, so say it is unchecked.

## Common mistakes

- Leaving `duration` at 5 with a 20 second script: the beats are squeezed to fit.
- Promising that a supplied song or voice will be heard in the result.
- Passing `image` to Reference to Video, or `referenceImages` to Image to Video: each member has its
  own fields.
- Asking for 4K, or for a cheap low-resolution draft: neither exists here.
- Repeating one color word through the prompt. It can tint the whole scene. Name the accent once,
  and say which surfaces stay as they are.
- Giving a creature reference a story beat with no shot of its own: it was kept, but pushed to the
  background.
