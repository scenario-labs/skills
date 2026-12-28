---
name: scenario-ace-step
description: "Use when creating or editing music with ACE-Step models on Scenario via MCP: text-to-music songs with sung vocals from a lyric sheet, instrumental tracks, covering or restyling an existing song, borrowing a reference track's style, repainting one section in place, changing sung lyrics, adding an instrument layer, completing a vocal or solo into a full arrangement, or extracting stems. Keywords: ACE-Step 1.5, audio to audio, cover strength, repaint, Vocal2BGM, stem separation, karaoke, BPM."
license: MIT
---

# Scenario ACE-Step Music

## Overview

ACE-Step, a music production family on Scenario, splits every job into its own member. One member
generates from text. The other five edit an existing recording: Cover, Repaint, and the edit trio
(Add Layer, Complete Track, Stem Extract). Six members were public at authoring time. Discover them
with `search`, pick the member by mode name, and treat `model_schema_get` as the contract.

Connection and the core loop: see the `scenario` skill in this repo; model-agnostic audio work: the
`scenario-audio` skill. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

Unattended, every billed call counts (drafts, comparisons, retries, `prompt_spark`): stay inside the
task's budget or count, else report the price and stop.

## Quick reference

| Job                              | Member         | Trigger inputs                                 | Behavior                                                              |
| -------------------------------- | -------------- | ---------------------------------------------- | --------------------------------------------------------------------- |
| Song or instrumental from text   | Text to Music  | `prompt` or `lyrics` (either suffices)         | `duration` 10 to 600 s (empty lets the model pick), `bpm`, `keyscale` |
| Restyle or re-sing a song        | Cover          | `srcAudio` (+ `referenceAudio`)                | `audioCoverStrength` sets how much of the original survives           |
| Rewrite one section or its words | Repaint        | `srcAudio` + window                            | regenerates `repaintingStart` to `repaintingEnd`, length preserved    |
| Add one instrument               | Add Layer      | `srcAudio` + `trackName` + `prompt`            | one stem matched to key, tempo, and groove, optionally windowed       |
| Band around a vocal or solo      | Complete Track | `srcAudio` + `completeTrackClasses` + `prompt` | arranges stems around a partial recording (Vocal2BGM)                 |
| Isolate one stem                 | Stem Extract   | `srcAudio` + `trackName`                       | one stem out of a mix                                                 |

Numbers are at authoring time: read caps off `model_schema_get`.

- Stem fields take one of twelve fixed values (vocals, backing_vocals, drums, bass, guitar,
  keyboard, percussion, strings, synth, fx, brass, woodwinds), never free text.
  `completeTrackClasses` is an array, even for one stem.
- `srcAudio` is a single audio asset: `upload_asset` first, or reuse a generated asset id. Only
  Cover takes a second audio, `referenceAudio`.
- `numOutputs` (1 to 4) multiplies cost. `thinking` (default true, absent on Stem Extract) runs a
  planning pass. `vocalLanguage`, where present, defaults to auto-detect.
- `guidanceScale` exists on the edit trio alone, `audioCoverStrength` on Cover alone.
  `repaintingStart` and `repaintingEnd` set the window on Repaint and Add Layer, and
  `repaintingEnd: -1` runs to the end of the track.
- The edit trio has no `lyrics` field: it can add a sung stem, not set its words.
- Unlisted Turbo ids from older instructions still answered by id at authoring time, at half the
  price, with the fields of the public member of the same mode (Repaint Turbo adds `audioFormat`).
  Start new work from the public members.

## Takes, not seeds

No member exposes a `seed`, so two runs of one payload are two takes, and the singer can change
between them. Batch with `numOutputs` and pick, never re-run hoping for a match. Plan for rejects:
practitioners report few keepers per batch, and fewer on a full-length song than on a short clip.
Settle the caption and the sheet on a short `duration`, then run the full length. `duration` and
`numOutputs` both move the price, so `dry_run=true` before a long track or a batch.

## Writing the song

- Keep `prompt` to a one-line style caption. A comma list works in this order: genre, mood,
  instruments and playing techniques, production era, vocal type.
- Put the words in `lyrics`, shaped with section tags: `[Verse]`, `[Chorus]`, direction inside the
  tag like `[Bridge - whispered]` or `[Verse 2 - cello enters]`, backing vocals in (parentheses),
  UPPERCASE for belted lines. Keep capitals to single lines: an all-caps sheet is reported to trip
  the vocal.
- Vocal-free music is `instrumental: true`, not "no vocals" in the caption.
- Tempo and key have dedicated fields (`bpm`, `keyscale`, e.g. "C Major"), not caption text. Both
  steer, neither guarantees: check by ear when the tempo must match a cut.
- On a short piece, name the ending in the caption ("hard ending, no fade"), or it may cut off.
- For another language, write the sheet in it, match the caption, and set `vocalLanguage`.
- `prompt_spark` can draft `lyrics` for Text to Music from a one-line idea, and the `prompt` of Add
  Layer and Complete Track. Read the draft before spending on it.

## Editing without regenerating

- Cover keeps the structure recognizable; `audioCoverStrength`: near 1 stays faithful to the
  arrangement, 0.5 to 0.6 transforms the genre while the hook survives, around 0.2 borrows only the
  mood. `referenceAudio` optionally donates genre and feel; rewritten words go in `lyrics`, and so
  does the original sheet when the words must stay. A full-strength cover can drift off key: try
  three strengths at one output each before a batch. A vocalist swap through Cover can lose the
  vocal: one run at strength 0.7 returned piano with no singing at authoring time, so check for sung
  words before using it.
- For a lyric correction where the source voice matters (a flubbed line, a name that must change),
  try Cover: `srcAudio` the whole take, `lyrics` the corrected sheet, `audioCoverStrength` at the
  default 1, `numOutputs` up to 4. High strength favors the source, but guarantees neither the
  corrected words nor the singer, delivery, or timing. Waveform differences alone prove neither a
  voice change nor an audible splice. Audition the candidates against the master and locate the
  replacement boundaries in both recordings. If listening is unavailable or no candidate matches,
  deliver the candidates for review and leave the master unchanged. Otherwise keep only the
  corrected span: cut it out with `model_scenario-audio-cut` (a fixed first-party id, Scenario's
  single deterministic audio trimmer, so discovery would only re-derive it), `asset_download` it and
  the master, and splice locally. No MCP tool joins two audio files, so the join is work on the
  downloaded files, not a gap to bridge with another run; when the track rides a video, the
  compositor in `scenario-video-assembly` lays the span over the clip as an audio layer instead.
- To change sung lyrics in a Repaint window when a new take of that section is acceptable: start
  `prompt` with "Repaint the selected section with new sung lyrics:", pass the full lyric sheet in
  `lyrics` with the new section in place, and set `thinking: false`. Expect the section's voice to
  be a new take.
- Always set both Repaint bounds: the defaults (0 and -1) regenerate the whole track. Keep the full
  sheet in `lyrics`: emptied, the vocals are reported to drop from the whole song. If the section
  comes back muted or garbled, shrink the window and the change, then take a new batch.
- Repaint suits sung words, a new intro, or a new ending. A new instrument part is Add Layer, with
  the part described, not only named: "syncopated sub bass following the kick", not "bass".
- Stem Extract returns one generated stem per run, and two takes can differ. Vocals and drums are
  reported cleaner than bass and keys. For a full split in one run, call `recommend` with
  `audio2audio`: at authoring time a separation member outside this family returned vocals, drums,
  bass, and other as separate files.
- Complete Track works best on a source with clear melody and rhythm. If it or Add Layer returns
  silence or unrelated audio, retry with `thinking: false`.

## When to pick this family, when to look elsewhere

Check the request against the hard limits first:

- no member lengthens a track, and no `seed` reproduces a take;
- music only: no speech, no sound effects, and nothing listens to a picture;
- the output file type is not selectable on the public members.

Inside those limits two lanes compete: this family's purpose-built members (one per editing job, a
fixed pipeline step) and a general-purpose music model that writes a whole song in one run. Neither
wins by default. Call `recommend` with the user's own words and the capability: `txt2audio` for a
new song, `audio2audio` for an edit, a cover, or stems. When two picks are close and the output
matters, run the same input on both and compare by ear. Unattended, only inside the task's budget or
count; otherwise report both prices. A model the team already approved breaks a tie.

## Worked example: fix a chorus in a generated song

1. `search` with `target="models"`, `query="ace-step"`, `public=true`. Pick the Text to Music,
   Repaint and Cover members by mode name (re-discover each session). Stop and report if nothing
   matches.
2. `model_schema_get` on each id before running it.
3. `model_run` the Text to Music member with `dry_run=true` and
   `parameters={"prompt": "indie folk, warm, fingerpicked guitar, soft female vocals", "lyrics": "[Verse]\n...\n[Chorus]\n...", "duration": 90, "vocalLanguage": "en"}`;
   re-estimate after changing `duration` or `numOutputs`. Unattended, run only inside the budget or
   count the task states; otherwise report the price and stop.
4. Rerun without `dry_run`, with `wait=false`, then `jobs_wait` with the job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
5. `asset_display` to listen; note the chorus window, say 24 to 52 seconds.
6. Decide what the fix must preserve. A new take of the chorus, voice included, is the Repaint
   member: `model_run` with
   `parameters={"srcAudio": "<asset id>", "repaintingStart": 24, "repaintingEnd": 52, "thinking": false, "prompt": "Repaint the selected section with new sung lyrics:", "lyrics": "<full sheet with the new chorus in place>"}`,
   allowing the voice to change. When source voice continuity matters, try the Cover member instead:
   `parameters={"srcAudio": "<asset id>", "lyrics": "<full sheet with the new chorus in place>", "audioCoverStrength": 1, "numOutputs": 3}`,
   then audition before cutting and splicing as the Editing section says. `dry_run=true` the edit
   payload first, same budget rule, then run it with `wait=false` and `jobs_wait` as in step 4.
7. Listen again, then `asset_download` the keeper (omit `format` for audio).

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` the duration and streams: `duration` is a request, so read the delivered length (30 s
  asked, 30.000 s back from Text to Music; Repaint returned the source length).
- Lyrics: one transcription of one take (`recommend` with `audio2txt`), only when the brief depends
  on the words: every line in order and no tag, section name, or in-tag direction sung.
- Repaint: a waveform correlation of the kept part against the source should sit near 1; only the
  window changes.
- Tempo from onset autocorrelation against the `bpm` asked, only when the brief depends on it. Voice
  quality, mix and a named instrument need a person.

## What you can control and keep consistent

- **Length, tempo, key** (`duration` 10 to 600 s, `bpm`, `keyscale` on Text to Music): a cue fitted
  to a cut and matched to its siblings.
- **Lyric sheet with section tags** (`lyrics`): the sung words and the structure; on Cover and
  Repaint, new words over the same music.
- **Repaint window** (`repaintingStart`, `repaintingEnd`): one section regenerated, the rest and the
  length kept.
- **Cover strength and reference** (`audioCoverStrength`, `referenceAudio` on Cover): the source
  arrangement held close or only its mood, plus a second track's feel.
- **Stem** (`trackName`, `completeTrackClasses`, twelve fixed values): the one part Add Layer adds,
  Complete Track builds or Stem Extract pulls out.
- **Takes** (`numOutputs`): no seed, so batch and pick (see Takes, not seeds).

## Common mistakes

- Expecting one model to infer the mode: every mode is a separate member; pick it by name from
  `search`.
- The lyric sheet in `prompt`: it caps at 512 characters and carries style; words go in `lyrics`.
- Free-text stems ("kick drum") in `trackName` or `completeTrackClasses`: only the twelve fixed
  values are valid.
- Repainting new sung lyrics without the full setup: the sentinel prompt, the full sheet with the
  new section in place, and `thinking: false` go together.
- Repainting to fix one sung line and expecting the same singer back: no seed pins a take and the
  window is regenerated, so the voice may change. Cover at full `audioCoverStrength` with corrected
  `lyrics` supplies candidates to audition, not a guaranteed performance match.
- Hunting for a `seed` here: batch with `numOutputs`. Some composers in other families have a `seed`
  and no batch field; `scenario-audio` carries that rule.
- Expecting Repaint to change track length: the window regenerates in place. A longer version of the
  same track is the extend lane the `scenario-audio` skill teaches, run by another family's member;
  a different length from scratch is a new Text to Music run.
