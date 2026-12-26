---
name: scenario-elevenlabs
description: "Use when generating or transforming audio with ElevenLabs models on Scenario via MCP: text-to-speech directed by inline tags, music from a prompt or a section plan, extending a song or replacing one of its sections, sound effects and loops, dubbing audio or video, re-voicing a recording with a preset or cloned voice, or isolating speech from noise. Keywords: ElevenLabs, Eleven v4, v3, Music v2.5, Music Extend, Sound Effects v3, Dubbing v2, Voice Changer, Speech to Speech, TTS, SFX."
license: MIT
---

# Scenario ElevenLabs Audio

## Overview

ElevenLabs covers five audio lanes on Scenario: speech, music, sound effects, dubbing, and voice
transforms. Ten members ship at authoring time, one job each, half of them editing existing audio.
The deciding move is picking the right member; then treat `model_schema_get` as the contract, since
the members agree on almost nothing. Find them with `search`.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic audio work: the
`scenario-audio` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

| Job                                         | Member                          | Deciding inputs                                  |
| ------------------------------------------- | ------------------------------- | ------------------------------------------------ |
| Finished speech, character lines            | speech member, standard tier    | `text` with inline tags, a voice                 |
| Speech drafts, bulk lines                   | speech member, Turbo tier       | same fields                                      |
| Track from one prompt                       | Music                           | `prompt`, `durationSeconds`, `forceInstrumental` |
| Song from a plan, exact lyrics              | Music Advanced                  | required `sections` array                        |
| Extend a song, new intro, replace a section | Music Extend                    | `audio` plus `sections`                          |
| Sound effect, ambience loop                 | Sound Effects                   | `text`, `durationSeconds`, `loop`                |
| Re-voice a recording                        | Speech to Speech, Voice Changer | `audio` plus a voice                             |
| Clean a noisy voice                         | Voice Isolator                  | `audio`                                          |
| Localize audio or video                     | Dubbing                         | `file`, `targetLang`, `keyterms`                 |

The speaking and re-voicing members share one voice contract: `voiceId` takes a cloned ElevenLabs
voice (a model of type `elevenlabs-voice`) and always wins; `publicVoice` picks a preset (21 at
authoring time) and is ignored beside it; neither set means the Adam preset. No member clones a
voice inside the call: that model must exist first.

- **Output format**: WAV exists on the speech members alone, raw PCM on Sound Effects; elsewhere
  `outputFormat` is MP3 or Opus, absent on Dubbing and Voice Isolator.
- **Repeatability**: `seed` exists except on Sound Effects, Dubbing, and Voice Isolator. Same seed
  and settings reproduce the same audio, so change `seed` for another take.
- **Batches**: no member takes `numOutputs`. A batch of takes is parallel runs with distinct `seed`
  values, each priced alone. Two `[Verse]` blocks in one run return one file with no split point.
- **Cost** rides the content (`text`, `durationSeconds`, `sections`, `file` or `audio`): `dry_run`
  long jobs and member comparisons.
- **Caps** are per member: read them off `model_schema_get`. At authoring time speech took 10,000
  characters, Music a 4,100 character prompt and 3 to 600 seconds, Voice Changer under 5 minutes of
  source.

## Speech: direction lives in the text

Both speech tiers share one schema: `text`, a voice, `stability`, `similarityBoost`, `outputFormat`,
`seed`. Neither has a speed, style, language, or pronunciation field, so everything else is written
into `text`.

- **Tags.** A bracketed direction right before the words it affects is performed, not read:
  `[whispers]`, `[sighs]`, or a free-form note such as `[low, forced calm]`. It holds until the next
  tag. Tag where the meaning turns, not every line: stacked tags are the ones read aloud.
- **Punctuation.** An ellipsis is a pause, a blank line a breath, a word in CAPITALS the stress.
- **Pronunciation.** Spelling drives the read: numbers and prices in words, an acronym's letters
  spaced ("A I"), a misread name respelled the way it sounds.
- **Hygiene.** Everything else in `text` is spoken: speaker labels, headers, a lead-in ("she
  whispered:"). Strip them.

One voice per run: dialogue is one run per speaker per line, assembled afterwards. Generate long
narration paragraph by paragraph. Draft on Turbo (half the price of the standard tier at authoring
time), render finals on the standard tier, and keep one tier per character. Lower `stability` for a
livelier read, raise it for unattended batches. Sound-effect tags inside speech (`[door slams]`) are
hit and miss: generate the effect on Sound Effects and layer it.

## Music: a prompt, a plan, or an existing song

**Music** takes one `prompt` and one `durationSeconds` for the whole track.

- Write the prompt as a production spec: genre and era, mood, instruments, BPM, key, singer, lyric
  subject, and the track's use.
- Describe a sound, never an artist or song name.
- Set `durationSeconds` on every run: it defaulted to 30 at authoring time, whatever the prompt
  says.
- Set `forceInstrumental: true` for a bed: asking in prose is unreliable.

**Music Advanced** requires `sections`, an ordered plan (up to 30 at authoring time).

- Each section has `text`, its own `durationSeconds` (3 to 120 at authoring time), `positiveStyles`
  (required), `negativeStyles` (up to 50 styles in each list), and `contextAdherence`.
- `contextAdherence` high binds a segment to its neighbors; low frees it for a contrast.
- Section grammar: square brackets label ([Verse], [Chorus]), curly braces direct ({soft piano
  intro}), and plain text is sung as lyrics. Tempo, key, and vocal style go into `positiveStyles`.
- No instrumental flag exists: leave lyrics out of `text`, put "vocals" in `negativeStyles`, and
  check by ear.
- Size the lyrics to the seconds: too few lines get stretched.
- Section durations place a hit, not a time mark in a prompt: one section per timed beat. One
  four-section cue (strings 8 s, build 6 s, hit 3 s, silence 3 s) returned 20.04 s at authoring
  time, the hit on the 14 s boundary. The build was uneven: listen before relying on it.

**Music Extend** takes an existing song as `audio` (up to 600 seconds at authoring time) plus the
same `sections` array. Each entry is either a kept slice (`sourceStartSeconds` and
`sourceEndSeconds`, whole seconds, at least 3 apart) or a generated segment (`text`, styles, and a
`durationSeconds` with no default). The order of the entries is the edit:

| Edit                        | `sections` order                    |
| --------------------------- | ----------------------------------- |
| Extend, or add an ending    | kept slice, then generated segments |
| New intro                   | generated segment, then kept slice  |
| Replace or insert a section | slice, generated segment, slice     |

- Whatever no slice covers is dropped: one 20 s song with slices 0 to 8 and 14 to 20 plus a 6 s
  segment came back at 20.04 s, the old middle words gone, the new lines in.
- Kept slices are re-rendered, so never promise them unchanged: in two runs the opening matched the
  source only loosely.
- Kept time is billed like generated time.
- Slice boundaries fall on whole seconds, not on the beat: check each join by ear.
- When a section must stay sample for sample, splice outside the model. Cut the source with
  `model_scenario-audio-cut`, generate the new middle on Music Advanced, and join the parts locally
  with ffmpeg `concat`.

## Sound effects: one sound per run

Sound Effects is text in, one clip out: up to 450 characters, 0.5 to 30 seconds, default 5, at
authoring time. Describe what happens: source, material, action, place, distance, and how the sound
starts and stops ("a glass of water falls onto a tile floor and shatters with a wet splash").
Exclusions go in the text ("no music, no voices"), since there is no negative field.

Generate one sound per run and layer the results. Several sources in one prompt blur into one bed,
and counts are unreliable: "exactly three knocks" returned nine at authoring time.

**Exact count, sequence, or several non-verbal sounds:**

1. One Sound Effects run per distinct sound, `durationSeconds` 1 to 1.5, one event and the silence
   after it in the text ("One single dry knock on a wooden door. Silence after it. No music, no
   voices.").
2. Trim and level each clip locally:
   `ffmpeg -i in.mp3 -af "silenceremove=start_periods=1:start_threshold=-50dB:stop_periods=1:stop_threshold=-50dB:stop_duration=0.15,loudnorm=I=-20:TP=-2:LRA=7" -ar 44100 -ac 1 t.wav`
3. Join in order with the `concat` filter, an `anullsrc` gap clip between sounds (or `adelay` per
   input plus `amix=normalize=0`).
4. Count on the waveform: `silencedetect=noise=-40dB:d=0.3` prints one pair per gap, so N sounds
   show N-1 gaps.

This held for repeated knocks and for mixed sounds (knocks, a shatter, a meow) in order. A laugh, a
sigh, and breathing in one prompt dropped the laugh. Speech `text` made only of tags is rejected as
empty and still billed; tags plus a written-out vocalization ("[laughs] Ha ha ha!") may have the tag
spoken, so listen.

Set `durationSeconds` to the event, about a second for a hit and the scene length for a bed: it
drives cost. Raise `promptInfluence` from its low default when part of the description keeps being
ignored. Confirm a `loop: true` seam by playing the file twice end to end. Levels vary between runs:
normalize before the mix.

## Recordings: re-voice, clean, dub

Speech to Speech and Voice Changer keep the words, timing, and emotion of a recording and swap the
voice, so lip movement still fits. Voice Changer adds delivery dials (`stability`,
`similarityBoost`, `styleExaggeration`, `useSpeakerBoost`). Three jobs follow:

- lock one voice across clips whose generated voices drift;
- direct by acting: perform the line, then convert it to the character;
- play several characters from one performer, with presets that differ clearly in register.

Clean source in: run Voice Isolator first, or set `removeBackgroundNoise`. The whole file is
converted, music included. Changing only the singer of a song is a limit of this family: one run on
a vocal stem lost 11 of 28 sung words. Voice Isolator returns one file, the voice: noise and music
are removed, not returned as stems.

Dubbing takes an audio or video `file` (`upload_asset` a local one first) and a `targetLang`, one
language per run; video in, dubbed video out. Always set `targetLang` (31 codes at authoring time):
the schema default is `en`. It replaces the track and never re-animates lips.

- `sourceLang` defaults to `"auto"`.
- `keyterms`, always an array, preserves names, brands, and jargon verbatim:
  `{"file": "asset_x", "targetLang": "es", "keyterms": ["Aetherfall", "Kestrel Squad"]}`.
- No voice choice, speaker count, or time range exists.
- Cost rides the file: cut it first (`model_scenario-video-cut`, `model_scenario-audio-cut`).

The two voice converters and Voice Isolator take `audio` only, whatever the catalog blurb says.

## When to pick this family, when to look elsewhere

Check the request against the hard limits first:

- one voice per speech run, no timestamps or transcript out;
- no lip sync, and nothing listens to a picture: sound matched to footage is a `video2audio` job;
- no style reference track on the music members, no stems out.

Inside those limits, general-purpose models compete, such as a video model with native audio. Call
`recommend` with the capability and the user's own words:

- `txt2audio` for speech, music, and effects;
- `audio2audio` for re-voicing, cleaning, and extending, and for a reference track or stems;
- `video2video` for dubbing a video;
- `video2audio` and `audio2txt` for the two jobs this family lacks.

When two picks are close, run the same input on both and compare by ear. Unattended, only inside the
task's budget or count; otherwise report both prices. A voice or model the team already approved
stays.

## Worked example: re-voice a generated clip

The extract, cut, and compose ids below are fixed: each is Scenario's single deterministic tool for
its operation, so discovery would only re-derive it.

1. `model_schema_get`, then `model_run`, `model_scenario-audio-extract` with
   `parameters={"video": "asset_clip"}` and `wait=false`, then `jobs_wait` until no
   `pending_job_ids` remain.
2. `search` with `target="models"`, `query="elevenlabs voice changer"`, `public=true`. Prefer the
   newest non-deprecated hit, e.g. `model_elevenlabs-voice-changer` (a live hit at authoring time:
   re-discover each session). Stop and report if nothing matches.
3. `model_schema_get` with that id: fields, caps, and defaults before anything else.
4. `model_run` with that `model_id`, `dry_run=true`, and the exact
   `parameters={"audio": "asset_track", "publicVoice": "Matilda", "removeBackgroundNoise": true, "seed": 7}`.
   The file drives the price: re-estimate per input. Unattended, continue only inside the budget or
   count the task states; otherwise report the price and stop.
5. Repeat `model_run` without `dry_run` and with `wait=false`, then `jobs_wait` with the returned
   job id, re-called with `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the result and listen: same words, same pacing, new voice. `asset_download` with
   no `format` saves it.
7. `model_schema_get`, then `model_run`, `model_scenario-compose-video` with
   `parameters={"layers": [{"source": "asset_clip", "mute": true}, {"source": "asset_new_voice"}]}`,
   then `jobs_wait` as in step 5. The same compositor lays a Music bed under a video; layer contract
   in the `scenario-video-assembly` skill.

## Check the result

Use what the job returns, then one local look at the file; run a heavier check only when the brief
depends on it.

- `ffprobe` the duration: Music and Sound Effects return the length asked for (20 s asked, 20.04 s
  back at authoring time).
- Speech or sung words: transcribe one short take (`recommend` with `audio2txt`) to confirm the
  words and that no tag, label, or section name was spoken.
- Sections and counts: `silencedetect` or a 0.1 s RMS level shows where the sound sits.
- Music Extend: correlate each kept slice with the source when continuity matters.

## Replaced members

| Old member                         | Use instead              |
| ---------------------------------- | ------------------------ |
| Eleven v3, Multilingual v2         | speech, standard tier    |
| Turbo v2.5                         | speech, Turbo tier       |
| Music v2, Music Advanced v2        | the same member, current |
| Sound Effects 2, the first Dubbing | the same member, current |

## What you can control and keep consistent

- **Voice** (`voiceId` or `publicVoice`, contract above): one voice held per character across lines,
  and the target voice when re-voicing.
- **Delivery** (tags in `text` on speech; `stability`, `similarityBoost`, `styleExaggeration` on
  Voice Changer): emotion where a line turns, closeness and expression of a converted voice.
- **Timed sections** (`sections[]` on Music Advanced and Extend): `durationSeconds` places a hit,
  drop, or silence; `contextAdherence` smooths or contrasts neighbors; source slices keep chosen
  seconds.
- **Length, vocals, loop** (`durationSeconds`, `forceInstrumental` on Music; `loop`,
  `promptInfluence` on Sound Effects): fit a cut, drop vocals, repeat a bed, trade variety for
  fidelity.
- **Key terms and language** (`keyterms`, `targetLang` on Dubbing): names stay as written, one
  language per run.

## Common mistakes

- Setting `publicVoice` next to `voiceId`: a set `voiceId` always wins.
- Looking for a speed or language field on speech: delivery is written into `text`.
- Leaving speaker names or headers in `text`, or two speakers in one run: one voice reads it all.
- Writing "instrumental" in a Music prompt instead of `forceInstrumental`; Music Advanced has no
  flag.
- A whole scene, a count, or a sequence in one Sound Effects prompt: use the one-sound-per-run
  steps.
- Expecting lip sync from Dubbing: the picture does not change.
- Repeating a run for a new take without changing `seed`: the same audio comes back.
- Carrying one member's caps to another: characters, seconds, sections, and source length each
  differ by lane.
