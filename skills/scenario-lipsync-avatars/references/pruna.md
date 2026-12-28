# Pruna members: P-Video 2 Pro Avatar and P-Video 2 Pro Lipsync

Read after the main skill when the job runs on a Pruna member. Treat `model_schema_get` as the
contract. Rules marked "to test" had no Scenario test on these two members at authoring time. Find
both with `search` (`target="models"`, `query="p-video"`, `public=true`).

## Contract at a glance

| Contract      | P-Video 2 Pro Avatar                                               | P-Video 2 Pro Lipsync                            |
| ------------- | ------------------------------------------------------------------ | ------------------------------------------------ |
| Required      | `image`, plus `voiceScript` or `audio`                             | `video` and `audio`                              |
| Speech source | script read by `voice` in `voiceLanguage`, or an uploaded file     | uploaded file only                               |
| Direction     | `voicePrompt` for delivery, `prompt` for the picture               | none: no prompt field                            |
| Length        | follows the speech, up to 3 min; no `duration` field               | shorter of video and audio, capped at 60 s       |
| Size          | 480p or 768p; the portrait sets the ratio                          | source size and ratio, up to 1080p               |
| Input caps    | portrait 20 MB; script 3,000 characters; audio 1 s to 3 min, 64 MB | video 10 min and 200 MB; audio 10 min and 200 MB |
| Seed          | `seed`                                                             | `seed`                                           |

On Avatar, an uploaded `audio` wins over `voiceScript`, and `voice` and `voiceLanguage` are then
ignored. `voice` takes the full label from the schema, gender tag included. At authoring time the
schema listed 30 voices and 10 languages. `voiceScript`, `audio`, `voiceLanguage`, and `resolution`
all move the price, so `dry_run` the exact payload.

## Avatar: three layers

1. **Portrait.** Use an approved still with the mouth visible. It is the first frame.
2. **Speech.** For a typed line, set `voiceScript`, `voice`, and `voiceLanguage`. Keep `voicePrompt`
   to delivery only (tone, pacing, accent, emotion): it is never spoken, and script lines or product
   names do not belong in it. For an exact take, upload the recording as `audio`.
3. **Picture.** Use `prompt` for camera and gesture. The provider advises small actions (an eye
   lift, a nod, a blink, a small lean) and warns that words like "open, mid, close" read as cuts.

Size the script to the seconds wanted before running: there is no other length control. The provider
notes that long clips are stitched in chunks and a seam can show. The output stops at 768p: for more
pixels, upscale the result (`recommend` with `capability="video2video"`).

Observations at authoring time on the member this one replaced, each to test on the current member:

- The delivery prompt alone turned one script into whispered, furious, and sarcastic takes.
- The language setting carried one voice across several languages from a translated script.
- One language failed with server errors, and an uploaded dubbed track did the job instead.
- An uploaded dub, a sung track, and a voice-model render all worked as `audio`.
- Stylized faces and a cat portrait animated well. A bird turned out of frame and changed mid-clip,
  and a rigid bust swung its head and deformed its base.
- A take ran longer than planned, so later scripts were tightened.

## Lipsync: new speech on existing footage

- Provide one speaker with the face visible. The provider says the member repaints the lower face
  from the nose down, that long head turns, cuts, and a small face in a wide shot can fail, and that
  teeth can look larger and whiter.
- No field picks a speaker among several faces.
- Inputs may be longer, but the result stops at 60 seconds: split longer material and sync each
  part.
- To translate a talking video, dub the audio first, then sync the clip to the dub.
- To fix one line, cut that part of the clip, sync it to the corrected line, and put it back.

## Worked example: a portrait speaks a typed line

1. `search` with `target="models"`, `query="p-video avatar"`, `public=true`. Take the current member
   (re-discover each session). No hit: stop and report.
2. `model_schema_get`: the `voice` and `voiceLanguage` allowed values and the caps.
3. `upload_asset` the portrait.
4. `model_run` with `dry_run=true` and
   `parameters={"image": "asset_portrait", "voiceScript": "Hi, I'm Mira. Your order ships tomorrow morning.", "voice": "Kore (Female)", "voiceLanguage": "English (US)", "voicePrompt": "Warm and unhurried, with a small smile in the voice.", "prompt": "She looks into the lens, nods once, and blinks naturally. Static camera.", "resolution": "480p", "seed": 1}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
5. Run with `wait=false`, then `jobs_wait` with the job id in `job_ids`. On timeout, call it again
   with the returned `pending_job_ids`, never a second `model_run`.
6. `asset_display` with sound: the words, the lips, the framing, then the length with `asset_get`.
7. For the final, run the approved payload at `resolution: "768p"` after a new `dry_run`, inside the
   same budget. Whether the same seed returns the same take at the new size is to test.

## Replaced member

| Old name       | Use instead          |
| -------------- | -------------------- |
| P-Video Avatar | P-Video 2 Pro Avatar |

## Common mistakes

- Sending Avatar a portrait with no script and no audio: one of the two is required.
- Setting `voice` or `voiceLanguage` beside an uploaded `audio`: both are ignored.
- Writing script lines into `voicePrompt`: it directs delivery and is never spoken.
- Looking for a `duration` field: the speech sets the length, and the length sets the price.
- Asking Lipsync to write, translate, or voice a line: bring the finished audio.
- Sending Lipsync a clip over 60 seconds and expecting the full length back.
- A wide shot, a turned head, or several faces on Lipsync.
- Rigid or non-human subjects on Avatar without a test take first.
