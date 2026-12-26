---
name: scenario-sonilo
description: "Use when adding sound to a video or generating standalone audio with Sonilo models on Scenario via MCP: text-to-sound-effects, text-to-music, video-to-sound-effects or video-to-music from a clip, scoring silent AI video, foley, ambience, muxed video-to-video variants returning the clip with the new track, replacing a soundtrack, keeping speech under new music, scoring one segment, per-segment sound prompts. Keywords: Sonilo V1.1, SFX, soundtrack, score, keepSpeechVocal, segments."
license: MIT
---

# Scenario Sonilo Audio

## Overview

Sonilo, an audio family on Scenario, splits along two axes: what the sound is (sound effects or
instrumental music) and what comes back (a standalone track, or the source video with the generated
track muxed in, picture untouched). Half the members work on footage that already exists: they add
effects to a clip, replace its soundtrack, or lay music under its dialogue. Picking the member whose
return matches the delivery matters more than any prompt. Treat `model_schema_get` as the contract.

| Job                                            | Member                | Trigger                                  |
| ---------------------------------------------- | --------------------- | ---------------------------------------- |
| Sound effect, ambience bed, UI sound from text | Text to SFX           | `prompt`, `duration`                     |
| Instrumental track from text                   | Text to Music         | `prompt`, `duration`                     |
| Foley or effects track timed to a clip         | Video to SFX          | `video`, optional `prompt` or `segments` |
| Clip returned with effects added               | Video to Video SFX    | same inputs                              |
| Score a clip, bare track for a mix             | Video to Music        | `video`, optional `prompt`               |
| Replace a clip's soundtrack with music         | Video to Video Music  | `video`, `keepSpeechVocal` off           |
| Music under the clip's kept dialogue           | Video to Video Music  | `video`, `keepSpeechVocal: true`         |
| Score one part of a clip                       | both music-from-video | `startOffset`, `duration`                |

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic audio work and
the cut, split, and compose utilities: the `scenario-audio` skill. If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

Member names state the mode; input names come from the live schemas:

| Member               | Key inputs                                                          | Returns                                     |
| -------------------- | ------------------------------------------------------------------- | ------------------------------------------- |
| Text to SFX          | `prompt`, `duration`, `audioFormat`                                 | one sound effect clip                       |
| Text to Music        | `prompt`, `duration`, `numSamples`                                  | instrumental track                          |
| Video to SFX         | `video`, optional `prompt` or `segments`, `audioFormat`             | audio track matching the video length       |
| Video to Music       | `video`, optional `prompt`, `numSamples`, `startOffset`, `duration` | music track                                 |
| Video to Video SFX   | as Video to SFX                                                     | the video with SFX mixed in, plus the track |
| Video to Video Music | as Video to Music, plus `keepSpeechVocal`                           | the video with music mixed in               |

At authoring time: text SFX ran 1 to 180 seconds (default 8), text music 1 to 600 (default 90), and
video inputs took up to 360 seconds. `segments` took up to 50 ranges, `numSamples` 1 to 3, and
`startOffset` moved in steps of 10 with `startOffset` plus `duration` capped at the video length.
`audioFormat` (aac default, mp3, wav, flac; wav or flac for editing pipelines) exists on the SFX
members only, and on the muxed one it formats the separate track: the video's own audio stays AAC.
The music members have no format field. Every duration knob, each extra sample, and the length of
the input video carry cost, so `dry_run` before a batch.

No member takes a seed, a negative prompt, a loop flag, an audio file, lyrics, or a voice. So a take
cannot be repeated: archive the ones you like. On the music members `numSamples` buys up to three
takes in one run; on the SFX members another take is another run.

## The video is the clock

On video-conditioned members the footage decides when sound happens and the prompt only steers what
it sounds like. The schemas describe reading the picture (pacing, mood, visual rhythm); nothing says
the clip's own sound steers the result.

Three ways to steer the SFX members, cheapest first:

1. **Video alone.** An empty `prompt` is valid and often enough: the model captions the clip and
   splits it into scenes itself.
2. **One `prompt`.** A single description that steers every scene.
3. **`segments`.** Per-range prompts when one description cannot fit the whole clip. The ranges are
   contiguous by contract: the first `start` is 0, each `end` equals the next `start`, and the last
   `end` stays within the video. Pass an array even for one segment: a bare value is ignored.

Choose `prompt` or `segments`, not both: the schema does not say how they combine.

Each segment gets its own sound. One 8 s silent clip at authoring time asked for dry hand claps on 0
to 4 s and a steady low wind on 4 to 8 s. It returned separated claps in the first range and an
unbroken bed in the second. Write segment prompts that differ in kind. Timing inside a segment is
approximate: "one clap every second" came back as about one every 0.5 s.

The music members take one window instead of segments: `startOffset` and `duration` score a single
part of the clip. On the muxed member the schema does not say what the returned video carries
outside that window. When a windowed score must sit inside a longer video, take the bare track from
Video to Music and place it yourself.

## What survives a pass

Video to Video Music replaces the whole original track by default. `keepSpeechVocal: true` isolates
human voice (dialogue, narration, singing, crowds) and blends them over the new music with automatic
ducking; everything else (engines, footsteps, ambience, earlier foley, earlier music) is replaced
either way. So never score a clip after muxing foley into it.

Video to Video SFX has no speech switch, and its schema does not say whether the clip's existing
sound is kept, mixed, or replaced. Treat it as built for silent clips. When the clip already carries
dialogue or music that must survive, or when it needs both effects and music, take standalone tracks
from Video to SFX and Video to Music. Lay both over the clip as audio layers in
`model_scenario-compose-video` (a fixed id: Scenario's one deterministic compositor). Leave the
clip's `mute` off to keep its narration, and set each track with `volume` (0 to 2).

## Prompting the text members

Text to SFX has no timing control, so describe one sound event per run. Order the words source,
material, space, intensity, and prefer physical words over moods (hollow, muffled, punchy). State
the length intent in the wording as well as in `duration`. One-sentence prompts at 1 to 4 seconds
can cover a full game sound kit. Patterns seen at authoring time, as single data points:

- **Several takes of one hit.** Ask for a few separate impacts with a second of silence between them
  in one short clip, then cut them apart with the tools in `scenario-audio`.
- **Very short clicks.** A one-second click or key press can come back with extra hits: trim to the
  first one.
- **Ambience beds.** Ask for 20 to 40 seconds of a steady room or crowd tone. Loop it afterward with
  a crossfade: nothing in the schema makes a seamless loop. Some takes came back near silent or as a
  low drone, so check loudness before keeping one.

Text to Music wants genre, mood, instruments, tempo, and structure in one prompt. The members are
built for instrumental music; end the prompt with "instrumental" when vocals would be a defect. A
track asked to loop did not come back continuous at authoring time: plan a fade or a crossfade.
Draft short, then rerun the kept prompt at the final `duration`; the take will differ, since there
is no seed.

## When to pick this family, when to look elsewhere

Pick it when sound must follow a picture that already exists, and when one run should return the
finished clip. That is the purpose-built lane: fixed job, fixed output, suited to volume and to a
pipeline step after video generation.

Look elsewhere, by hard limit:

- Speech, narration, singing, or lyrics: `recommend` with capability `txt2audio` and the need in the
  prompt.
- A repeatable take (seed), a built-in loop, several SFX variations per run, or a reference track:
  `recommend` with `txt2audio`.
- Editing or extending an existing audio file: `recommend` with `audio2audio`.
- A clip longer than the video cap: cut it first.
- Picture and sound generated together: the general-purpose lane is a video model with native audio.
  Run `recommend` with `txt2video` or `img2video` and state that sound is required.

When both lanes fit and the output matters, run `recommend` for the capability (`video2audio`,
`video2video`, or `txt2audio`) with the user's own words, then one same-input test of the top
candidates. Unattended, run that test only inside the budget or count the task states; otherwise
report the price and stop. `recommend` decides live; nothing here replaces it.

## Worked example: foley for a silent gameplay clip

Video to Video SFX returns the finished clip and the bare track.

1. `search` with `target="models"`, `query="sonilo"`, `public=true`. Members list `txt2audio`,
   `video2audio`, or `video2video` capabilities; e.g.
   `model_sonilo-v1-1-video-to-video-sound-effects` (a live hit at authoring time: re-discover each
   session). Stop and report if nothing matches.
2. `model_schema_get` with that id: fields and caps before anything else.
3. `upload_asset` the clip (see the `scenario` skill) to get its asset id.
4. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"video": "asset_x", "segments": [{"start": 0, "end": 4, "prompt": "footsteps on wet metal, close and sharp"}, {"start": 4, "end": 12, "prompt": "plasma rifle shots, hollow hangar reverb"}], "audioFormat": "wav"}`:
   cost scales with clip length. Unattended, run only inside the budget or count the task states;
   otherwise report the price and stop.
5. Repeat `model_run` without `dry_run` and with `wait=false`, then `jobs_wait` with the returned
   job id, re-called with `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the muxed video, then `asset_download` it and the separate track.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` the duration against the video and the audio stream (SFX tracks come back at the length
  of the video).
- Segments: per-0.1 s level and onset count (`librosa.onset`) inside each range. A percussive
  segment shows separated bursts, a bed shows a steady level and no onsets.
- Ambience beds and very short clicks: check the level (some takes are near silent) and trim extra
  hits.
- The auto description is a poor guide to what is in the file; add one listen to the final clip only
  when the brief depends on sound.

## Replaced members

| Old member     | Use instead          |
| -------------- | -------------------- |
| Video to Video | Video to Video Music |

## What you can control and keep consistent

- **The clip itself** (`video` on the four video members): when each sound happens follows the
  picture; the prompt steers what it sounds like.
- **Timed segments** (`segments` on Video to SFX and Video to Video SFX, up to 50 contiguous
  ranges): each time range gets its own sound (see The video is the clock).
- **Scored window** (`startOffset`, `duration` on Video to Music and Video to Video Music): music
  for one chosen stretch of the clip.
- **Keep speech** (`keepSpeechVocal` on Video to Video Music): the clip's dialogue kept over the new
  music.
- **Length and takes** (`duration` on the text members; `numSamples` up to 3 on the music members):
  a track fitted to a cut, and takes compared side by side, since no seed repeats one.

## Common mistakes

- Muxing when the edit needs a bare track, or the reverse: Video to SFX returns audio only; Video to
  Video SFX returns the finished clip. Pick by delivery.
- Scoring a clip that already carries foley with Video to Video Music: non-voice sound is replaced
  and the foley is gone.
- Leaving `keepSpeechVocal` off (the default) on a talking-head clip: the narration vanishes with
  the rest of the track.
- Gapped or overlapping `segments`, or a single segment passed as an object: the contract wants an
  array of contiguous ranges from 0.
- Setting `startOffset` to a value that is not a multiple of 10, or a window that runs past the end
  of the video.
- Packing a sequence of different events into one Text to SFX prompt: it has no timing control. One
  event per run, or a video member with `segments`.
- Expecting a seamless loop or a repeatable take: there is no loop flag and no seed. Crossfade the
  loop and keep the file.
- Asking any member for speech or sung lyrics: no field carries a script, lyrics, or a voice.
