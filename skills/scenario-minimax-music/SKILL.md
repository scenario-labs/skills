---
name: scenario-minimax-music
description: "Use when making music with MiniMax models on Scenario via MCP: a full song sung from a lyric sheet with [Verse] and [Chorus] tags, auto-written lyrics from a brief, an instrumental from a style prompt, the same lyrics re-sung in another genre or language, or a cover that restyles an uploaded MP3 or WAV. Keywords: MiniMax Music 3.0, Music Cover, Hailuo, text-to-music, audio-to-audio, song, lyrics, vocals, cover, restyle, genre swap, song length."
license: MIT
---

# Scenario MiniMax Music

## Overview

MiniMax's music family on Scenario has two members in use. The song member (Music 3.0 at authoring
time) performs a track from a style prompt plus a lyric sheet, writes the lyrics itself from a
brief, or plays an instrumental. Music Cover re-records an uploaded song in a new style. Both
re-perform: nothing here extends a track, reworks one section, or returns stems. No member has a
duration, seed, or output-count field, so each run returns one take of a length you steer but do not
set. Treat `model_schema_get` as the contract.

Connection and the core loop: see the `scenario` skill; model-agnostic audio work: the
`scenario-audio` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

The inputs pick the job (names from the live schema):

| Job                    | Member    | Inputs                                                 | What comes back                         |
| ---------------------- | --------- | ------------------------------------------------------ | --------------------------------------- |
| Song from your lyrics  | Music 3.0 | `prompt` + `lyrics`                                    | your words sung, sections in tag order  |
| Auto-written lyrics    | Music 3.0 | `prompt` + brief in `lyrics` + `lyricsOptimizer: true` | the model writes the sheet and sings it |
| Instrumental           | Music 3.0 | `prompt` + `isInstrumental: true`                      | no vocals; the prompt is the brief      |
| Same lyrics, new style | Music 3.0 | identical `lyrics`, new `prompt`                       | same words, new tune and performance    |
| Cover                  | Cover     | `audioUrl` + `prompt`                                  | the uploaded song in the new style      |

For a song in another language, write `lyrics` in it and name it in `prompt`. For a vocal-free bed
in a song's style, reuse its `prompt` with `isInstrumental: true`: a new take, not the same
arrangement.

`prompt` is required on both members (10 to 2,000 characters at authoring time) and carries style
only. The words go in `lyrics` (up to 3,500 characters), required unless `isInstrumental` is on.
`sampleRate` and `bitrate` default to their highest values: lower them only when file size matters.
Jobs run minutes, so launch with `wait=false`. The same inputs return a different song each run, and
nothing locks a take you liked.

## The style prompt

Write `prompt` as three short prose blocks.

1. Global: genre, tempo, key, mood, production feel. Tempo and key are words ("92 BPM, D minor"); no
   field holds them.
2. Vocal: gender, pitch, timbre, delivery, language. Practitioners report a precise voice line is
   followed most closely. English and Mandarin sang most consistently at authoring time.
3. Arrangement: a few instruments, then what the song does in order ("soft verse, bigger chorus,
   pull back for the bridge, build again for the last chorus").

Rules that keep it working:

- Order events as prose, never as timecodes. A prompt with time ranges returned an unrelated steady
  beat at authoring time.
- Name few instruments and one or two genres. Late entries in a long list tend to vanish.
- Describe one lead voice. A two-singer lineup was not confirmed at authoring time.
- Describe a sound by genre, era, and instruments, never by an artist's name. The genre lands more
  reliably than a specific band's color, and it brings its usual accent.

## The lyric sheet sets structure and length

The lyric sheet is an arrangement script. Structure tags go on their own line in square brackets:
[Intro], [Verse], [Pre Chorus], [Chorus], [Hook], [Drop], [Bridge], [Solo], [Build Up], [Inst],
[Interlude], [Break], [Transition], [Outro]; the schema names no others. Newlines separate lines and
a blank line reads as a pause. Keep sections to two to four short lines. Put wordless or backing
parts and short performance cues in parentheses: (ooh), (whispered), (belted). For an instrumental
passage use [Inst] or [Solo] with a parenthetical cue, never filler words. Keep sound effects and
producer notes out: practitioners report they break the song.

The schema bills about 700 characters per billable minute, one to five minutes, at authoring time.
That count is also the only length lever.

- Size the sheet to the target, then read the delivered duration off `asset_get`. At authoring time,
  about 165 characters (a Verse, a Chorus and an Outro of two short lines each) gave 70 seconds with
  an 8 second intro; about 650 characters gave 165 seconds, with a 17 second intro and the outro
  lines spread over the last 50 seconds; other short sheets gave 44 to 53 seconds. For a 45 to 90
  second track, write about 150 to 250 characters, then read the duration and trim. The model may
  repeat a chorus line in the outro.
- Too many words cut the ending. Too few invite ad-libs and invented lines.
- Close with [Outro] so the track resolves.
- Instrumental length is not steerable: like prompts returned under one minute and over three.
- Fit to picture afterwards with `model_scenario-audio-cut` (`audio`, `startTime`, `endTime`), a
  fixed id because it is Scenario's one deterministic trim tool.
- Practitioners report sung pieces of a few seconds, such as a jingle, as incoherent (untested on
  Scenario at authoring time). Cut the line from a full section.

With `lyricsOptimizer: true` the field flips meaning: pass a plain brief ("indie folk breakup song,
walking alone at night") and the model writes the sheet. You never see that sheet before it is sung.
When section order or arrangement matters, write the tagged sheet yourself, or have `prompt_spark`
draft `lyrics` from the brief and read the draft first. With the flag off, the field is sung as
written, a brief included.

## Covers restyle a sung track

Music Cover takes its source through `audioUrl`: `upload_asset` the MP3 or WAV first (see the
`scenario` skill) and pass the asset id. The prompt sets genre, vocal character, instruments, and
production. The words come from the uploaded song: there is no lyrics field, and no strength
setting.

- It kept the words in order and about the source length (161.8 s from 165.2 s) in two runs at
  authoring time.
- It did not keep the tune recognizably in those runs, and a male-voice prompt did not move the
  vocal: never promise the melody or a singer swap, and check each cover against its source.
- It needs a sung melody: an instrumental source was refused once, and practitioners report odd
  results from spoken voiceover.

## When to pick this family, when to look elsewhere

Pick it for a complete sung song in one run, a genre swap on fixed lyrics, or a cover of a sung
track. Look elsewhere when the request carries a hard limit:

- an exact duration, or music that hits timed beats of a video;
- a seamless loop (a looping theme failed at authoring time), or a repeatable take;
- extending a track, replacing one section, following a reference track, or separating stems;
- changing only the singer and keeping the recording: a deep male voice prompt left the vocal
  register unchanged or raised it at authoring time, on Cover and on the song member. Call
  `recommend` with `audio2audio`;
- a track in the sound of a named artist: write descriptors (era, instruments, tempo, vocal timbre),
  expect a style-adjacent track, and judge the match by ear;
- speech or sound effects.

Call `recommend` with `capability="txt2audio"` (`audio2audio` when a source track goes in) and the
user's own words, the hard limit included. Two lanes usually answer: a purpose-built member with
fields for duration, sections, or looping, and a general prompt-and-lyrics song member like this
one. When both fit and the track matters, run one brief on each and listen. Price each with
`dry_run`: the song member scales with lyric length, the cover did not at authoring time.

## Worked example: a short song with vocals

1. `search` with `target="models"`, `query="minimax music"`, `public=true`. Prefer the newest
   non-deprecated hit, e.g. `model_minimax-music-3-0` (a live hit at authoring time: re-discover
   each session); the cover member lists `audio2audio` in its capabilities. Stop and report if
   nothing matches.
2. `model_schema_get` with that id: fields, caps, and defaults before anything else.
3. Write the sheet for the target, then `model_run` with that `model_id`, `dry_run=true`, and the
   exact
   `parameters={"prompt": "Indie folk ballad, 84 BPM, G major, warm. Soft breathy female voice, sung in English. Fingerpicked guitar and upright bass; quiet verse, fuller chorus with brushed drums, gentle outro that ends on a held chord.", "lyrics": "[Verse]\nPaper lanterns on the river\nCarry what we could not say\n\n[Chorus]\nHold the light a little longer\nTill the morning finds the way\n\n[Outro]\n(ooh)\nHold the light"}`.
   At authoring time this 165 character sheet returned a 70.0 s MP3: a soft female voice, the lines
   in tag order, the chorus repeated once more, the outro resolving on a held chord. Re-estimate
   after lyric edits: character count moves the price. Unattended, continue only inside the budget
   or count the task states; otherwise report the price and stop.
4. Repeat `model_run` without `dry_run` and with `wait=false`, then `jobs_wait` with the returned
   job id, re-called with `pending_job_ids` on timeout, never a second `model_run`. Unattended, run
   only the number of takes the task states.
5. `asset_display` the output and listen: words, pitch, ending. `asset_get` gives the duration.
6. Wrong length: edit the sheet and rerun, or trim with `model_scenario-audio-cut`. Wrong style:
   change the prompt only and keep the lyrics identical.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` or `asset_get` for the duration against the target.
- Ending: `silencedetect` at the tail, and the level of the last seconds against the middle.
- Lyrics: one transcription (`recommend` with `audio2txt`), only when the brief depends on the
  words: lines in tag order, no tag names sung, `(ooh)` not spoken.
- Cover: the duration against the source, and the transcription against the source lines when the
  brief depends on them.

## Replaced members

| Old member | Use instead |
| ---------- | ----------- |
| Music 2.0  | Music 3.0   |
| Music 2.5  | Music 3.0   |
| Music 2.6  | Music 3.0   |

## What you can control and keep consistent

- **Lyric sections** (`lyrics`, tags such as [Verse], [Chorus], [Outro]): vocals follow the tagged
  sections in order, and the sheet's length steers the song's length (see The lyric sheet).
- **Style prompt** (`prompt`: tempo, key, voice, instruments in words): reuse it across a series;
  each run is still a new take.
- **Same lyrics, new style** (identical `lyrics`, new `prompt`): the words stay, tune and
  performance change.
- **Instrumental switch** (`isInstrumental`): vocals off reliably, where "no vocals" in the prompt
  is not.
- **Cover source** (`audioUrl` on Music Cover, plus `prompt` for the new style): keeps the words,
  their order and about the source length, not the tune or the singer.

## Common mistakes

- Lyrics in `prompt` or genre words in `lyrics`: the model sings the brief.
- Asking for a duration or timed beats in the prompt: nothing reads them. Size the sheet, trim, or
  take another lane.
- Asking for "no vocals" in the prompt: unreliable; set `isInstrumental: true`.
- Passing finished lyrics with `lyricsOptimizer: true`: they get rewritten; the flag expects a
  brief.
- Rewriting the prompt after one bad take: takes vary on identical inputs. Judge on two or three,
  and change one input at a time.
- Shipping the raw file as a master: practitioners report unmanaged loudness and muffled dense
  mixes.
- Sending a local path or external URL as `audioUrl`: upload first, pass the asset id.
- Covering an instrumental or a spoken recording: the cover needs a sung melody.
- Promising that a cover keeps the tune or swaps the singer's gender: neither happened in two runs.
  Check the result before reporting.
