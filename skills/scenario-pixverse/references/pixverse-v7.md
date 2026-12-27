# PixVerse V7

V7 is one member for text, first-frame, and reference video. Its fields and limits differ from the
V6 members, so read this before running it. Fields are authoring-time readings of
`model_schema_get`. Behavior comes from 38 clips of 10 to 60 seconds made at authoring time, mostly
one per prompt and each checked against its prompt. Read it as tendencies.

## Fields

- `prompt`: required, up to 20,000 characters.
- `duration`: 3 to 60 seconds, default 5.
- `resolution`: `480p`, `720p` (default), `1080p`, `2k`.
- `aspectRatio`: `16:9` (default), `4:3`, `3:2`, `21:9`, `1:1`, `9:16`, `3:4`, `2:3`, or `auto`.
  `auto` follows the references and needs at least one.
- `image`: the first frame. It sets the aspect ratio and cannot be combined with any reference.
- `referenceImages`: up to 30, 20 MB each. The tests used at most 11.
- `referenceVideos`: up to 5, 50 MB each, at most 1920 px per side, 3 to 30 seconds combined.
- `referenceAudios`: up to 5, 15 MB each, 3 to 30 seconds combined. They need a reference image or
  video beside them.
- `generateAudioSwitch`: off by default. Off means the file has no sound track at all.
- Not available: an end frame, a seed, a negative prompt, a style preset, a multi-clip switch. Write
  cuts and exclusions in the prompt.

The three reference fields are arrays, even for one file.

## Pick it, or not

- **Pick it** for a story of up to a minute in one run, with several places, cuts at written times,
  and spoken lines.
- **Pick it** to swap one person or object in an existing clip.
- **Pick it** for a look that must hold for the whole clip: pixel art, flat 2D, woven and papercut
  textures, and stylized 3D held. Rough charcoal came back as a smooth drawing.
- **Check realistic people closely.** In two clips a face drifted or one person turned into a doll.
- **Look elsewhere** when a clip must land on a given end frame, or a take must be repeatable by
  seed.
- **Look elsewhere** for exact counts, left and right details, or numbers that change on screen.

## Prompt

Order: one sentence of story, the characters, timed shots, look, sound.

- **One action per shot.** In a minute, 9 shots with one action each held together. 15 busy shots
  lost a character, changed a room, and blanked a printed card. A 14-shot minute with one action per
  shot also kept its order. Plan 9 to 14, and split a shot that says "and then".
- **Cuts:** write each shot with its time range. Up to 20 seconds, cuts landed within a tenth of a
  second. In 60 second clips they drifted, mostly by under 2 seconds and once by 5.
- **One take:** say "one continuous shot, no cuts". It held in all 12 text clips of 10 to 20
  seconds, and a 40 second clip got one cut.
- **Clothes and colors:** describe what every person wears and the color of every body part, also
  beside a reference picture. A person whose clothes were left out came back without any, and an
  unnamed color came back near black.
- **Objects:** describe a mechanism part by part. A clock whose parts were not named had no face.
- **Color words:** do not name a color after an object. A cushion in a fruit color became the fruit.
- **Breath and yawns** are drawn as a visible white puff. Say the breath is invisible.
- **Camera:** "very slightly forward" became a clear push in. Ask for less than you want.
- **Printed text:** a short label in quotes stayed right and sharp while the object moved. A static
  game interface stayed fixed. Add counters in editing.
- **Small figures** merge or change in wide shots. Keep the people who matter large in frame.

### Dialogue

- Set `generateAudioSwitch` to true. Put each line in quotes and name the speaker.
- Lines came back word for word in English, French, and Italian. Whispered lines could not be
  checked by transcription.
- Give a line its own shot. In a shot that also held a gesture, a prop, and a camera move, the line
  was spoken 12 seconds late, over another shot.
- Say whom each speaker faces. "On the left" and "on the right" alone turned both toward the camera.

### Continuity

- **Nothing may be found in a spot already shown empty.** A sleeping animal revealed that way grew
  out of the ground, although the prompt said nobody appears inside a shot.
- Place the subject from the first shot of that location and name what hides it, in every shot until
  the reveal. Or let it walk in. This fix has not been re-tested.
- Say what is not there yet. A prop planned for later showed up at the start.
- A reference picture sets sizes too. A jump came out over the narrow gap the picture showed.

## First frame

- A brief that needs both an exact opening picture and references cannot have both. Keep the
  references, imitate the picture in the first shot, and lay the exact still over it in editing. Say
  so in the report. An exact last picture works the same way.
- The output takes the nearest clean ratio: a still at 1.49 gave 1.50. Prepare the still at a listed
  ratio.
- Timed cuts and dialogue also work from one still.
- Solid contact is weak: a tall carried stack passed through a stone beam.

## References

Tag each file in upload order as `@image1`, `@video1`, or `@audio1`, with a space after the tag.
Give every file one job, and say what to take from it.

- **Swap a person or an object:** "Replace the car in @video1 with the car in @image1 . Keep
  everything else." Camera, cuts, timing, and the source sound stayed in both tests. The old voice
  stays with the old sound.
- **Follow a guide:** a pencil storyboard kept its panel order and a gray 3D blockout kept its
  camera and layout. Neither the pencil lines nor the gray shapes showed.
- **Borrow only a camera move:** say "take only the camera move from @video1 ".
- **Continue a clip:** characters and light carried over, with a small jump in framing at the join.
  Hide it with a cut.
- **Change a whole world:** leave the source clip out. Its objects and its drawing style leaked into
  the new one.
- **Voices:** "@audio1 is the voice of the keeper. Use only the sound of the voice with the new
  line, never the original words." The new lines came back right. Whether the voice itself matches
  was not confirmed, so check it by ear.
- **Sound as timing:** actions landed on the hits of a reference sound.

## Sound

- Loudness ran from -33 to -10 LUFS between clips. Level it after the run.
- The file is stereo, but the two channels are almost identical.

## Runs and failures

- Price the exact payload with `dry_run`: duration and resolution set the price.
- Waiting time: about 2.5 minutes for 10 seconds, 5 to 10 for 20 seconds, 10 to 14 for a minute.
  When `jobs_wait` times out, call it again with `pending_job_ids`.
- Failed jobs were refunded. Each attempt still counts against a run limit the task states.
  - `moderation unavailable` is an outage. The same payload ran after a 3 minute wait. Retry it
    twice at most.
  - `flagged as sensitive` on a harmless prompt: look for a word with a second meaning, change it,
    and retry once. One refusal went away after "kid", meant as a young goat, became "baby goat".
    One case, so not a proven cause. Then stop and report: a reference file may be the cause.
- Any rerun is billed when it succeeds: count it against the task's limit. Unattended, with no
  budget or count stated, report the price and stop.

## Example payload

The format of the runs above, with a different scene. This exact prompt has not been run. Find the
id with `search` (`model_pixverse-v7` at authoring time), and upload the files first.

```json
{
  "prompt": "A courier brings a parcel to a lighthouse keeper. @image1 is the courier, @image2 is the keeper. @audio1 is the voice of the keeper: use only the sound of the voice with the new line, never the original words.\n0-5 s: wide, the courier walks up the path to the open door with the parcel under one arm. The camera follows slowly.\n5-9 s: at the door, the keeper faces the courier and says: \"You're early.\" Slow push in.\n9-12 s: the keeper's hands take the parcel.\nLook: live action, overcast daylight.\nSound: wind, footsteps on gravel. No music, no other speech, no captions.",
  "referenceImages": ["<courier asset id>", "<keeper asset id>"],
  "referenceAudios": ["<keeper voice asset id>"],
  "duration": 12,
  "resolution": "720p",
  "aspectRatio": "16:9",
  "generateAudioSwitch": true
}
```

## Check the result

- List the cuts and compare them with the written times.
- Transcribe every spoken line, and check which shot it lands in. Find a transcription member with
  `recommend` (`audio2txt`); it is a billed call under the same budget.
- Look at 4 frames per second for things that appear, double, or change.
