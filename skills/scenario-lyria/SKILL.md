---
name: scenario-lyria
description: "Use when generating music with Google Lyria models on Scenario via MCP: full songs with vocals from a style brief and lyrics, instrumental beds and themes, section layouts with [Verse] and [Chorus] tags or timestamp ranges, wordless vocals, songs in a chosen language, or music written from reference images. Keywords: Lyria 3.5, Google Lyria, text-to-music, image-to-music, song generation, lyrics, vocals, instrumental, BPM, key, structure tags, background music, soundtrack."
license: MIT
---

# Scenario Lyria

## Overview

Lyria is Google's music family on Scenario. One member is in use, and it has two inputs: a `prompt`
and an optional `images` array. Everything else a music tool usually exposes as a field (lyrics,
length, tempo, key, vocals or none, section order) is written into the prompt. There is no audio
input, so the family generates and regenerates: it does not cover, extend, or repair an existing
track.

Connection and the core loop: see the `scenario` skill. Model-agnostic audio work, cutting, and
mixing: the `scenario-audio` skill. If a sibling skill named here is missing from your available
skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Jobs by input (names from the live schema, caps at authoring time):

| Job                     | Inputs                                | What to write                                         |
| ----------------------- | ------------------------------------- | ----------------------------------------------------- |
| Song with your lyrics   | `prompt`                              | style brief, then section tags with the lyric lines   |
| Song, lyrics left to it | `prompt`                              | style brief and the subject, no lyric lines           |
| Instrumental            | `prompt`                              | style brief plus "instrumental, no vocals"            |
| Wordless vocals         | `prompt`                              | syllables (ooh, ah, la) as the only lyrics            |
| Music from images       | `images` (1 to 10), `prompt` optional | what the pictures are for: mood, subject, lyric theme |
| Same lyrics, new genre  | `prompt`                              | lyric block unchanged, style brief rewritten          |

- `prompt` takes up to 5,000 characters and is not required when images are given.
- `images` is an array of asset ids, even for one image. The schema gives the images no role, so the
  prompt has to.
- No `duration`, `seed`, `lyrics`, negative prompt, or output format field exists. Read
  `model_schema_get` each session: a field added later replaces the wording workaround.
- The capability is `txt2audio`. Jobs run long enough to launch with `wait=false`.

## Writing the prompt

Write the prompt as a production brief in blocks, in this order:

1. Track type and style: genre stack, era, mood, tempo in BPM, key.
2. Instrumentation: the named instruments and textures, and how the energy moves (sparse opening,
   build, strip back, final chorus).
3. Vocals: voice type, range, delivery, harmonies, language. Or "instrumental, no vocals".
4. Structure and words: section tags in square brackets, each followed by its lyric lines.

The schema names two layout syntaxes: section tags such as [Verse], [Chorus], [Bridge], and
timestamp ranges such as [0:00 - 0:10]. Use tags to order a song. Use ranges when a section has to
sit at a point in time, and treat the times as a request (see the limits below).

Observed on Scenario at authoring time, judged on file metadata and automatic transcription, not by
listening:

- A duet brief (female lead, a half-spoken male second verse, harmonies, backing "oh oh") with each
  section tagged by who sings returned a 157 s song. A diarized transcription showed three speakers,
  the second verse on a different voice from the first and the chorus sung, so the casting held in
  one run. Gender and delivery were not confirmed by ear, and the model added lyrics beyond those
  given. Check voices with a transcription that labels speakers.
- Descriptors for a 1970s soft-rock band (walking bass, Rhodes, brushed drums, strings, 95 BPM, no
  artist names) returned a 179 s track whose description named piano and slow chords: the band sound
  was not confirmed, so judge a style match by ear.
- Lyric lines under section tags are sung, and an arrangement cue in parentheses under a tag
  ("(fiddle enters, drums drop out)") is not sung. Whether the arrangement followed the cue was not
  verified.
- Syllables as the only lyrics return a track with vocal sounds and no words.

Practitioners report, on the provider's own app (untested on Scenario at authoring time: check the
first output):

- Describe a target sound through its ingredients (bass line, vocal range, vocal manner, production
  era). Artist names are refused or ignored.
- Lyrics the model writes itself lean on stock phrases. When the words matter, write them or have a
  language model write them, and pass the full sheet.
- For a regional or fusion style, name the language and the traditional instruments.
- With images, the generated lyrics pick up visible details (objects, colors, setting). Say which
  details matter.

## What the prompt cannot guarantee

Length, tempo, and repeatability have no field, and the prompt does not replace one.

- **Length.** A prompt asking for 30 seconds exactly, with lyrics sized to fit, returned a track of
  about 62 seconds in one run at authoring time. Other runs came back between about one and three
  minutes. Ask for a length to steer, then cut to length afterward with the audio cut utility
  (`model_scenario-audio-cut`, the one platform tool for that operation, which is why the id is
  fixed) and end the prompt on a clean final chord so the cut has somewhere to land.
- **Timestamp ranges.** One run with ranges written for 20 s returned a 59 s file with sound from
  0.5 s to 56 s, so the ranges were not followed. Treat them as a mood hint, not a timeline.
- **Tempo.** One run at authoring time asked for 128 BPM and measured about 89 BPM. Measure the
  result before cutting picture to it.
- **Repeatability.** Without a seed, every run is a new song, melody included. Keep the asset id of
  a take you like: it cannot be regenerated or patched.

## When to pick this family, when to look elsewhere

Check the request against the hard limits first:

- no audio input: no cover, extension, section replacement, reference track, or stems;
- no duration, tempo, or seed field: nothing lands on an exact length or repeats a take.

Inside those limits two lanes compete: a prompt-driven song model like this one, which takes
pictures and writes its own lyrics, and members built around explicit controls (a duration field, a
lyric sheet field, a section plan, a seed). Neither wins by default. Call `recommend` with the
capability and the user's own words: `txt2audio` for a new track, `audio2audio` for covers,
extensions, and section edits. When two picks are close and the track matters, run the same brief on
both and compare by ear. A model the team already approved stays.

## Worked example: a sung theme from two concept images

1. `recommend` with capability `txt2audio` and the user's words ("a folk theme song for our game,
   written from these two concept images"). When this family is the pick, confirm the member with
   `search` (`target="models"`, `query="lyria"`, `public=true`) and take the hit that carries no
   deprecated tag, e.g. `model_lyria-3-5` (a live hit at authoring time: re-discover each session).
2. `model_schema_get` with that id: confirm the two fields and their caps.
3. `upload_asset` the two images (see the `scenario` skill) to get asset ids.
4. `model_run` with that `model_id`, `dry_run=true`, and the exact
   `parameters={"prompt": "Warm indie folk theme song, 96 BPM, G major, about 90 seconds. Fingerpicked acoustic guitar, upright bass, brushed drums, fiddle. Soft female lead vocal, close harmonies in the chorus. Take the setting and two visible details from the reference images for the lyrics. End on a held final chord.\n\n[Intro]\n(solo guitar)\n\n[Verse]\nLantern on the harbor wall\nBoats come home before the squall\n\n[Chorus]\nCarry me, carry me, tide and stone\n\n[Outro]\n(fiddle alone, final chord)", "images": ["asset_a", "asset_b"]}`.
   Unattended, run only inside the budget the task states; otherwise report the price and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`. On `no_match`, stop and report.
6. `asset_display` the output and listen. Check the length and the tempo before the track goes under
   a cut, and trim with the audio cut utility when it runs long.

## Replaced members

| Old member          | Use instead        |
| ------------------- | ------------------ |
| Google Lyria 2      | the current member |
| Google Lyria 3 Clip | the current member |
| Google Lyria 3 Pro  | the current member |

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` the duration: a length in seconds is a request (at authoring time, 45 s asked gave 61.6
  s back) and timestamp ranges in the prompt were not followed.
- Lyrics: one local speech-to-text pass, only when the brief depends on sung words. For an
  instrumental, turn off conditioning on previous text and raise the no-speech threshold to about
  0.5: defaults invent stock phrases on music, and an empty transcript means no voice.
- With an image reference and sung words, the transcribed lyrics should name what the image shows.
- Onset autocorrelation gives a rough tempo (about 83 BPM back against 80 asked, at authoring time),
  only when the brief depends on it. Style, singer delivery and mix need a person.

## What you can control and keep consistent

- **Section tags with lyric lines** (`prompt`, [Verse], [Chorus], [Bridge]): order the song and fix
  its words; tagging who sings each section held a duet's casting in one run.
- **Timestamp ranges** (`prompt`, [0:00 - 0:10]): ask where a section sits; one run did not follow
  them, so measure and cut (see What the prompt cannot guarantee).
- **Tempo, key, voice, instruments** (`prompt` style brief): steer the sound; tempo drifted, so
  measure it.
- **Reference images** (`images`, 1 to 10): score music and lyrics to pictures, each image's role
  stated in the prompt.
- **Same lyrics, new genre** (`prompt`): keep the lyric block unchanged and rewrite only the style
  brief.
- **Kept take** (asset id): no seed exists, so keep the asset of a take you like.

## Related skills

- `scenario-elevenlabs`: when a song must be extended or one section replaced.
- `scenario-ace-step`: when a song is covered or restyled, or borrows a reference track's style.
- `scenario-audio-studio`: when music or effects must hit the cuts of a video or follow an image.
- `scenario-audio`: for choosing among audio families, trimming and mixing.

## Common mistakes

- Looking for a duration, seed, lyrics, or instrumental field: none exists, the prompt carries it.
- Trusting a length or a BPM written in the prompt: both missed at authoring time. Measure, then
  cut.
- Passing one image as a bare id, a local path, or a URL: `images` is an array of asset ids.
- Sending images with no word on their role: the schema assigns none.
- Rerunning to "fix the chorus": every run is a new song. Keep the take, or move the job to an
  `audio2audio` member through `recommend`.
- Naming an artist to get a sound: describe the ingredients instead.
