---
name: scenario-minimax-speech
description: "Use when generating speech with MiniMax Speech models on Scenario via MCP: narration, voiceover or character lines read by a preset voice, pauses in seconds written in the script, laughs and sighs inside a line, an emotion setting per take, speed, pitch and volume control, a language or dialect boost, number reading in English, mono or stereo output at a chosen sample rate. Keywords: MiniMax Speech 2.8 HD, Speech 2.8 Turbo, text-to-speech, TTS, pause tags, emotion, languageBoost."
license: MIT
---

# Scenario MiniMax Speech

## Overview

MiniMax Speech reads a script in one of a closed list of preset voices. Two tiers share one schema:
HD and Turbo. Text is the only input, so the family does not clone a voice, re-voice a recording, or
dub a video. Its controls are settings, not prose: an `emotion` value per take, numeric speed, pitch
and volume, and two markups inside the script, one for timed pauses and one for reactions. Treat
`model_schema_get` as the contract.

| Job                                        | Trigger                                           |
| ------------------------------------------ | ------------------------------------------------- |
| Narration or a line in a preset voice      | `text`, `voiceId`                                 |
| A pause of a set length                    | `<#x#>` between two parts of `text`, x in seconds |
| A laugh, sigh, or breath inside a line     | an interjection in parentheses in `text`          |
| Set the mood of a take                     | `emotion`                                         |
| Pace, register, loudness                   | `speed`, `pitch`, `volume`                        |
| Native read in another language or dialect | `languageBoost`                                   |
| Numbers read correctly in English          | `englishNormalization`                            |
| Drafts and bulk lines                      | the Turbo tier, same fields                       |

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic audio work: the
`scenario-audio` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

Both tiers, at authoring time, read off the live schemas:

| Field                  | Values                                                                        | Default      |
| ---------------------- | ----------------------------------------------------------------------------- | ------------ |
| `text`                 | up to 10,000 characters; carries the cost                                     | required     |
| `voiceId`              | 17 presets, named by character (age, gender, tone)                            | `Wise_Woman` |
| `emotion`              | auto, happy, sad, angry, fearful, disgusted, surprised, calm, fluent, neutral | auto         |
| `speed`                | 0.5 to 2                                                                      | 1            |
| `pitch`                | -12 to 12                                                                     | 0            |
| `volume`               | 0 to 10                                                                       | 1            |
| `languageBoost`        | Automatic, None, or one of 41 languages and dialects                          | Automatic    |
| `englishNormalization` | boolean; slightly slower                                                      | false        |
| `sampleRate`           | 8000, 16000, 22050, 24000, 32000, 44100                                       | 32000        |
| `bitrate`              | 32000, 64000, 128000, 256000                                                  | 128000       |
| `channel`              | mono, stereo                                                                  | stereo       |

The two tiers differ by tier only: same fields, same voices. Turbo is the draft and volume tier, HD
the finishing tier; `dry_run` both on the real script to see the gap.

Neither tier has a seed, a file format field, an instruction field, SSML, or a pronunciation
dictionary. A take cannot be repeated, so keep every file you approve.

## Direction: two markups and one setting

**Pauses.** Write `<#x#>` between two parts of the script, with x in seconds from 0.01 to 99.99:
`Step one. <#1.5#> Step two.` It sets a length, which punctuation never does. Put it between spoken
segments, not at the very start or end.

The silence you get is longer than x, because the voice's own quiet edges add to it. At authoring
time, every gap measured between sentences ran 0.35 to 0.55 s over its tag, on both tiers. When the
timing matters, measure the draft (`ffmpeg` `silencedetect` at -50 dB) and lower each tag by its
excess. The next take shifts by about 0.1 s, so correct the last of it locally: add or remove
samples inside the silence, and save a WAV to avoid a second lossy encode.

**Reactions.** An interjection in parentheses is performed where it stands: `(laughs)`, `(sighs)`.
The schema gives examples, not a closed list: the HD tier adds `(applause)`, the Turbo tier
`(breath)`. HD took `(breath)` in two runs without reading it aloud. Use them sparingly and check
the take: an unsupported one may be read aloud. At authoring time, against a control take without
the markup, `(laughs)` and `(sighs)` came back as short bursts of about 0.4 s in place. They were
heard as a short laugh and a short sigh, and the words were not spoken. A laugh, a sigh and
breathing as a run of sounds is better made one clip per sound (outside this family: `recommend`
with `txt2audio`) and joined locally.

**Emotion.** `emotion` is one value for the whole run. `auto` picks a tone from the text. For a
script whose mood turns, split it at the turn and run each part with its own value, same `voiceId`,
`pitch` and `volume`, then join the parts. The effect is mild: at authoring time, `sad` against
`happy` on one line slowed it from 0.80 s to 1.14 s and left median pitch unchanged. Pair it with
`speed` when the contrast must be clear.

There is no field for a direction in plain words, and a stage direction written into `text` is
spoken. The presets are named for a character, so cast the voice before tuning settings.

Pronunciation has one lever: spelling. Respell a misread name the way it sounds, write an acronym as
spaced letters, and turn on `englishNormalization` when an English script holds numbers, dates, or
prices.

## Language

`languageBoost` improves handling of one language or dialect; `Automatic` detects it from the text.
Set it explicitly for a non-English script, and keep one language per run. At authoring time a short
English read kept every word, and a page read in three languages came back with several word errors
(one run each): transcribe every non-English take before using it (`recommend` with capability
`audio2txt`, a paid run under the same budget rule).

## Output settings

Mono is enough for a voice track and gives a smaller file. Raise `sampleRate` and `bitrate` for a
final narration; the lowest `sampleRate` is phone quality. Check both with `ffprobe`: at authoring
time an HD run that asked for 44100 and 256000 returned 32 kHz at 256 kb/s. A second run is not a
fix, and upsampling adds no quality: report it. `volume` sets loudness, not intensity: use `emotion`
for that.

## When to pick this family, when to look elsewhere

Pick it for a steady narration or a character line from a preset voice, when timing matters (pauses
set in seconds) and settings are preferred to prompt craft. When the voice matters, compare it with
other speech members on the user's own script.

Look elsewhere, by hard limit:

- A cloned or custom voice, or a voice designed from a description: `recommend` with `txt2audio` and
  that need in the prompt.
- Delivery directed in plain words, or several speakers in one run: `recommend` with `txt2audio`.
- Re-voicing or cleaning a recording: `recommend` with `audio2audio`.
- Dubbing a video or syncing lips: `recommend` with `video2video` or `audio2video`.

Speech has two lanes: a purpose-built speech member like these, and general-purpose video models
that generate picture and voice together. When the line ends up on a generated talking shot, check
both with `recommend`, which compares the live members each session.

## Worked example: a timed how-to narration

Draft on Turbo, finish on HD.

1. `search` with `target="models"`, `query="minimax speech"`, `public=true`, and take the newest
   non-deprecated tier pair, e.g. `model_minimax-speech-2-8-turbo` (a live hit at authoring time:
   re-discover each session). No hit: stop and report.
2. `model_schema_get` with that id: read the `voiceId` values and the caps.
3. `model_run` with that `model_id`, `dry_run=true`, and
   `parameters={"text": "Fold the paper in half. <#1.2#> Press the crease with your thumb. <#2#> Now open it again. (breath) You should see a clean line.", "voiceId": "Calm_Woman", "emotion": "calm", "speed": 0.95, "languageBoost": "English", "channel": "mono"}`:
   the script length sets the price. Unattended, run only inside the budget or count the task
   states; otherwise report the price and stop.
4. Repeat `model_run` without `dry_run` and with `wait=false`, then `jobs_wait` with the returned
   job id, re-called with `pending_job_ids` on timeout, never a second `model_run`.
5. `asset_display` the take with `format=json`: its transcript shows whether any markup was spoken.
   Download it, measure each pause, and lower the tags by the excess (see Pauses).
6. When the script and settings hold, `model_schema_get` on the HD member, then `dry_run` the same
   parameters on it, with the corrected tags and with `sampleRate` and `bitrate` raised, then run it
   within the same budget. The take will differ slightly: there is no seed.

## Replaced members

| Old member       | Use instead |
| ---------------- | ----------- |
| Speech 2.6 HD    | HD tier     |
| Speech 2.6 Turbo | Turbo tier  |

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` the duration, sample rate and bitrate against the values sent.
- Words: `asset_display` with `format=json` carries an automatic transcript of a speech asset, at no
  cost: no pause tag or interjection word in it. Pay for a transcription (`recommend` with
  `audio2txt`) only when it is missing or doubtful.
- Markup in place: `silencedetect` and a per-0.1 s level show a silent gap (pause tag) or a
  non-silent burst (interjection) where the markup stands. A `(breath)` can be faint: about 28 dB
  under the voice in one HD take. Do not count on a transcription for gaps: with word timestamps on,
  it can return one time per line.

## What you can control and keep consistent

- **Preset voice** (`voiceId`, 17 presets, both tiers): one cast voice held across every line of a
  series; cast it before tuning settings.
- **Timed pauses** (`<#x#>` in `text`): gaps set in seconds and corrected once, to time narration
  against picture; see "Direction: two markups and one setting".
- **Emotion per take** (`emotion`): the tone of a whole run; split a script at a mood turn and keep
  `voiceId` and the numbers the same.
- **Pace, register, loudness** (`speed`, `pitch`, `volume`): the same values on every part keep
  joined takes matching.
- **Language and numbers** (`languageBoost`, `englishNormalization`): one language per run, numbers
  and dates read correctly.

## Related skills

- `scenario-seed-audio`: when the voice is designed from a description or cloned, or several
  speakers share one script.
- `scenario-qwen-tts`: when delivery is directed in plain words, or by tags such as a whisper.

## Common mistakes

- Writing a pause as "(pause)" or an ellipsis and expecting a set length: use `<#x#>`.
- Taking the tag's value for the silence heard: measure the draft and correct the tag.
- A pause tag at the start or end of `text`, or outside the 0.01 to 99.99 range.
- A direction written as a sentence in `text`: it is spoken. Use `emotion`, the voice, or wording.
- One `emotion` for a script whose mood turns: split into runs.
- Leaving `languageBoost` on Automatic for a short non-English line, then not checking the words.
- Expecting the same take twice: there is no seed.
- Asking for a cloned voice or a re-voiced recording: no member takes audio.
