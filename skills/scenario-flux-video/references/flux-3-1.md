# FLUX 3.1 Video

The 3.1 members are a separate line from FLUX.3: other fields, other limits. Read this before
running one. Claims come from about 100 clips made at authoring time, on the standard and Fast
members, each checked against its prompt.

## Members and fields

Three jobs, each with a standard and a Fast member that share one schema:

| Job                               | Member             | Inputs beside `prompt`                                          |
| --------------------------------- | ------------------ | --------------------------------------------------------------- |
| Shot from text                    | Text to Video      | none                                                            |
| Animate a still                   | Image to Video     | `image`, the opening frame                                      |
| Keep characters, products, places | Reference to Video | `referenceImages`, `referenceVideos`, `referenceAudio` (arrays) |

- `duration`: a string, `"5"` to `"20"`, or `"auto"`. **Always set it.** `auto` is the default and
  is billed as 20 seconds, whatever length comes back: a 9 second result was billed as 20.
- `resolution`: `720p`, `1080p` (default), `1440p`, `2160p`. Everything above 720p is rendered at
  720p and upscaled, so a 720p draft tests the prompt for less. With no seed, the final is a new
  take, not the draft enlarged. Sides are multiples of 32: 2160p at `9:16` is 2176x3840.
- `aspectRatio`: `auto` (default), `21:9`, `2:1`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, `9:21`.
- `prompt`: 10,000 characters.
- Not available on any 3.1 member: `seed`, `generateAudio`, an end frame, keyframes, a negative
  prompt.
- Reference to Video needs 1 to 8 references in total, across the three types. The schema marks none
  as required and `dry_run` still quotes a price, but a job with no reference fails.
- Only the first 20 seconds of a reference video or audio clip are used.

## Pick it, or not

- **Pick it** for speed on a simple shot: one subject, one slow action, one slow camera move.
  Close-ups, products, and quiet scenes came out sharp, and most clips were ready in 1 to 2 minutes.
- **Look elsewhere** for live-action scenes with people acting, complex action, crowds, surreal
  transformations, or an ambitious look described only in words. Those came back awkward or
  deformed. For a styled look, design a still first and animate it.
- **Look elsewhere** when the generated sound has to ship. It is always on, mono, and dull, with
  uneven loudness.
- **Standard or Fast**: Fast costs only slightly less and was not reliably faster, with slower runs
  at 1440p and 2160p. It adds details nobody asked for, and it redraws the opening frame more often.
  Use standard when a product, face or place must match its still, even for a cheap draft.

## Prompt

Short prompts work as well as long ones, and sometimes better. A long prompt made a character walk
backwards with an unplanned cut. This one line, with the same three references, gave one clean shot:

```text
The girl from image 1 walks forward along the pink path in image 3, carrying the radio from image 2.
```

- Order: style and shot, subject, one action, one slow camera move, then what must stay stable.
- For one take, write "Single continuous shot, no cuts." Do not add a timed beat that asks for a
  close-up: it came back as a hard cut. Write the close-up as the end of the camera move.
- Timed beats (`0-4 s: ...`) give cuts, but loosely: they landed up to 2.5 seconds off. Use two or
  three shots at most, and give the last one 4 seconds or more.
- Repeat each key prop in every shot. Props and poses did not always carry over a cut.
- Short on-screen text in quotes comes out right. Long or engraved text slips.
- Put spoken lines in quotes and name the speaker. Text to Video lines were mostly word for word. On
  Image to Video some came out wrong or twice: write "said exactly once", and transcribe the result
  (`recommend` with `audio2txt`, a billed call).

## Image to Video

- Crop the still to one of the ratios and set that ratio. On a mismatch, standard crops the picture
  and Fast draws a new scene.
- Compare the first frame with the still: a few clips opened on a reframed version.

## Reference to Video

- Name references by type and order, with no @ sign: `image 1`, `video 1`, `audio 1`. Give each one
  a job.
- **Audio as it is**: "Play audio 1 unchanged" replayed the song or speech. Match `duration` to the
  clip: a longer output repeated the last words. Lip sync to it is usable.
- **A voice with new words**: "Same voice as audio 1, new words, do not play the clip."
- **Edit a clip**: not its strength. In the one person swap tried, the new character, the set, and
  the source sound held, but she skipped a pose from the source and turned away at the end. The
  prompt had described the action again, and both members followed the text over the video. Writing
  only the change ("Replace the woman in video 1 with the woman in image 1. Keep everything else in
  video 1 exactly the same.") is the likely fix, not yet tested. Set `duration` and `aspectRatio` to
  the source's own, and compare the result with the source. Alternatives: Edit Video in the FLUX.3
  line, or `recommend` with `video2video`.
- **Storyboards**: a sheet guides the order of shots, not each frame. Do not send a storyboard and a
  blockout together, because they can contradict each other.
- With a speech clip as reference, standard stayed silent between the lines. Add room tone
  afterwards.

## Sound

Asking for silence in the prompt does not work: nearly every clip still had sound. Treat the track
as disposable. Strip it and lay your own (`scenario-video-assembly`).

## Running it

- Send one job at a time. A burst of parallel jobs returned 429, and the wait was long. On a 429,
  wait for the time it states, and never loop on retries.
- `asset_get` each result before reporting success.

## Worked example: a product held from references

References hold the shape, not the brightness. In a backlit room a teal teapot came back far darker
than its still in three runs, on both tiers, whatever the prompt said about color and light. When
the color must match, make one still of the product in the place first (`recommend` with `img2img`,
same budget), check its color against the photo on the same patch of the product, and animate that
still with Image to Video (`image`, one slow move, the ratio of the still). That run kept the teal,
but still darkened in the middle of the move: report the difference, or correct it in the edit. A
camera that turns also invents the parts of the room the photo does not show.

With references, when a close color is enough:

1. `search` with `target="models"`, `query="flux 3.1"`, `public=true`. Image members rank first:
   pick Reference to Video, e.g. `model_bfl-flux-3-1-r2v` (a live hit at authoring time: re-discover
   each session). If it is missing, report that and stop.
2. `model_schema_get` with that id.
3. `upload_asset` the product still and the room still (see the `scenario` skill).
4. `model_run` with `dry_run=true` and the payload below.
   `parameters={"prompt": "The teapot from image 1 stands on the table in the room from image 2. Single continuous shot, no cuts. The camera moves slowly in a half circle around it. Keep the teapot's shape and color exactly.", "referenceImages": ["asset_teapot", "asset_room"], "aspectRatio": "4:3", "resolution": "720p", "duration": "8"}`.
5. Unattended, run only inside a budget or count the task states. Otherwise report the price and
   stop.
6. The same call with `wait=false`, then `jobs_wait`, called again with `pending_job_ids` until none
   remain.
7. Check the teapot against its still (shape, then color), the shot for cuts, and the last second
   for drift. Rerun at the delivery resolution only after the 720p take is approved. There is no
   seed, so the rerun is a new take: check it again.
