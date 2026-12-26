---
name: scenario-veed
description: "Use when lip-syncing, dubbing or animating a talking portrait with VEED models on Scenario via MCP: making a still image speak a supplied speech file, re-syncing the mouth of an existing talking video to a new voice track, translating a video into another language with synced lips, regional accents, keeping brand names intact in a dub, or choosing between Fabric, Lipsync, Dubbing and Dubbing Pro. Keywords: VEED Fabric 1.0, Lipsync v2, lip sync, talking avatar, video translation, video to video."
license: MIT
---

# Scenario VEED

## Overview

VEED's family on Scenario does three jobs on speech and faces. One member makes a still image speak
a supplied audio file. One member reshapes the mouth of an existing talking video to match a new
audio track. Two members translate the speech of a video, re-voice it and re-sync the lips in one
run.

No member takes a text prompt, a script, a voice choice or a camera instruction. Every input is a
file, plus a language code on the dubbing members. Speech is never written or voiced here: a typed
line is voiced first by another member, then passed in as audio.

Discover members with `search` and treat `model_schema_get` as the contract. Connection and the core
loop: see the `scenario` skill in this repo; model-agnostic video work: the `scenario-video` skill;
making the speech file: the `scenario-audio` skill. If a sibling skill named here is missing from
your available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

Jobs and the input that triggers each (names and caps from the live schema, at authoring time):

| Job                                      | Member              | Required inputs            |
| ---------------------------------------- | ------------------- | -------------------------- |
| Still image speaks a speech file         | Veed Fabric Lipsync | `image` + `audioUrl`       |
| Existing talking video, new speech track | Veed Lipsync        | `video` + `audio`          |
| Translate, re-voice and lip-sync a video | VEED Dubbing        | `video` + `targetLanguage` |
| Same, with regional accents              | VEED Dubbing Pro    | `video` + `targetLanguage` |

Settings and limits per member:

| Member              | Optional settings                                    | Stated limits                              | Price follows            |
| ------------------- | ---------------------------------------------------- | ------------------------------------------ | ------------------------ |
| Veed Fabric Lipsync | `resolution`: 480p, 720p (default)                   | none stated                                | audio length, resolution |
| Veed Lipsync        | none                                                 | none stated                                | the video                |
| VEED Dubbing        | `sourceLanguage`, `keyterms`                         | video up to 600 s and 512 MB               | the video                |
| VEED Dubbing Pro    | `sourceLanguage`, `keyterms`, `voiceCloningStrength` | video 8 s to 600 s, 512 MB, a visible face | the video                |

The audio field is named `audioUrl` on the still-image member and `audio` on the video member. Both
take an uploaded asset. No member has a seed, an output count, an aspect ratio or a duration field:
the clip length comes from the files.

## Lip sync: a still or a clip

- **Still image.** Pass the person or character as `image` and the finished speech as `audioUrl`.
  The video matches the audio length, and the price scales with it. `resolution` is the only
  setting: 720p is sharper and costs more than 480p. Draft at 480p, then rerun the approved pair at
  720p.
- **Existing clip.** Pass a video of a person talking as `video` and the new voice or speech track
  as `audio`. The mouth is reshaped to match the audio. There is nothing to tune, so the result is
  decided by the two files.
- **The schema says speech.** Both audio fields are described as speech or voice. A song as driving
  audio is not stated: treat it as a test, not a route.
- **Length mismatch is undocumented.** The clip member has no setting for a video and an audio of
  different lengths. Cut both to the same length first, with `model_scenario-video-cut` and
  `model_scenario-audio-cut` (fixed ids: Scenario's single deterministic timeline tools).
- **Check the delivered file.** Read frame rate and size from `asset_get` after the run. At
  authoring time, the clip member returned 25 fps and a visibly open mouth on a closed consonant.
  When the edit timeline needs another rate, conform it afterwards.

A typed line takes two steps. `recommend` with `capability="txt2audio"` and the user's words finds a
speech member; its audio asset is then the `audioUrl` or `audio` input here.

## Dubbing: one video in, one language out

The dubbing members read the speech already in the video's audio track. They translate it, voice it
per speaker and sync the speakers' lips to the dubbed voices. There is no audio, script or voice
input, and no switch for a voice-only dub without lip sync.

- **One target per run.** `targetLanguage` is required and holds one code. Its schema default is
  `es`: set it explicitly every time. Five markets are five runs.
- **Pick the member by the code you need.** The two lists differ in both directions, so Pro is not a
  superset. At authoring time the standard member alone carried `ast`, `bn`, `ga`, `lb`, `ln`, `mi`,
  `mt`, `ny`, `oc`, `or`, `ps`, `so`, `sr` and `tl`. Pro alone carried regional variants (`en-GB`,
  `es-MX`, `fr-CA`, `pt-BR`, `zh-TW` and others) and a further set of languages. Read
  `allowed_values` on both schemas before routing.
- **`sourceLanguage`** auto-detects by default. Set it when detection picks the wrong language, for
  example on a short clip or one with mixed speech.
- **`keyterms`** keeps names as written: brands, products, people. Pass an array even for one term.
  Each term holds at most 50 characters and 5 words, up to 1,000 terms.
- **`voiceCloningStrength`** (Pro only, 0 to 10, default 7). Higher keeps more of each speaker's
  voice and accent. Lower sounds more natural in the target language.
- **Source rules (Pro, at authoring time).** The video needs at least 8 seconds and a face that is
  visible, frontal and lit. The schema states neither, `dry_run` does not check them, and a failed
  job still showed its full charge.
  - A 6.7 s clip failed with the `hint` "minimum required is 8 seconds".
  - An 8.1 s speech over a black picture failed with the `hint` "Ensure the source video clearly
    shows a face".
  - An 8.13 s clip of a speaker facing camera passed with `es-MX`, `sourceLanguage: "en"` and one
    `keyterms` entry. The 8.16 s result kept the speaker's timbre (`voiceCloningStrength` 7), the
    key term unchanged, lips synced to the dubbed words.
  - To dub a voice-only file, put it on a face clip first.
- **Source caps.** The video holds at most 600 seconds and 512 MB. Split a longer film with
  `model_scenario-video-split` and dub each part.

Whether background music and effects survive the dub is not stated by the schema. Listen to the
first result before a batch.

## When to pick this family, when to look elsewhere

Two lanes cover talking faces. This family is the purpose-built lane: fixed contracts, supplied
speech, no direction. The other lane is the general-purpose video generators that take a prompt and
voice or audio references, and direct gesture, camera and scene.

Hard limits that send the job elsewhere:

- Gesture, camera, framing or scene must be directed in words.
- The speech must be generated from text inside the same call.
- The clip is longer than 600 seconds and cannot be split.
- Several target languages are wanted from a single call.
- Subtitles or a transcript are the deliverable.

For each of these, call `recommend` with the capability (`audio2video`, `img2video` or
`video2video`) and the user's own words, then `dry_run` the candidates on the real files. Ask with
the capability of the input you really hold (an edit that starts from one frame can be asked as
`img2video`), and read the whole list: purpose-built members can sit below the first three. When
this family and a general-purpose member are close and the output matters, run both on the same
input and compare.

## Worked example: a portrait speaks a typed line

1. `recommend` with `capability="txt2audio"` and the line's intent ("a calm product voiceover in
   English") to pick a speech member; on `no_match`, stop and report. Run it through its own schema
   (`model_schema_get`, `dry_run`, then the run inside the task's budget) and keep the audio asset
   id.
2. `search` with `target="models"`, `query="veed fabric"`, `public=true`, e.g.
   `model_veed-fabric-1-0` (a live hit at authoring time: re-discover each session). No hit: stop
   and report.
3. `model_schema_get` with that id. Confirm `image`, `audioUrl` and the `resolution` values.
4. `upload_asset` the portrait (see the `scenario` skill) for its asset id.
5. `model_run` with `dry_run=true` and
   `parameters={"image": "asset_portrait", "audioUrl": "asset_speech", "resolution": "480p"}`. Read
   the price: it follows the audio length. Unattended, run only inside a budget or count the task
   states; otherwise report the price and stop.
6. Run the same payload with `wait=false`, then `jobs_wait` on the job id. On timeout, call
   `jobs_wait` again with `pending_job_ids`, never a second `model_run`.
7. `asset_display` the clip. Check closed consonants (b, m, p), teeth and the frame rate.
8. Rerun at `"resolution": "720p"` once the pair is approved, with `dry_run=true` first, inside the
   same budget.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `job_get`: on `failure`, read `hint` (minimum length, no face), not the error text.
- `ffprobe`: duration within one second of the source, audio stream present.
- Dub: extract the audio, transcribe it with the target language set, and compare with the expected
  translation; every `keyterms` entry must appear as written. Only when the brief depends on the
  translation.

## What you can control and keep consistent

- **The speech file** (Fabric `audioUrl`, Lipsync `audio`): sets what is said, and on Fabric how
  long the clip runs; the same voice file keeps a series consistent.
- **The face** (Fabric `image`, Lipsync `video`): one portrait or one approved clip sets who speaks;
  the mouth is reshaped, the rest of the frame stays.
- **Target language and accent** (`targetLanguage`, regional codes on Dubbing Pro only): one dub per
  run, one code per market; see "Dubbing: one video in, one language out".
- **Names kept as written** (`keyterms`, dubbing members): brands, products and people unchanged in
  every language.
- **Speaker likeness** (`voiceCloningStrength`, Dubbing Pro): more of each speaker's own voice, or a
  more natural target-language sound.

## Related skills

- `scenario-lipsync-avatars`: when the portrait must speak a typed script, or another provider's
  avatar or lip sync member is wanted.
- `scenario-sync-labs`: when new speech or an emotion change goes on footage with the rest of the
  frame kept.
- `scenario-elevenlabs`: when the speech file must be made first, from a script or a recording.
- `scenario-video-assembly`: when the synced clip is joined with others and sound.
- `scenario-video`: for what video families share.

## Common mistakes

- Looking for a prompt, script or voice field: none exists. Voice the text first, then pass the
  audio.
- Writing `audio` on the still-image member or `audioUrl` on the clip member: the names differ.
- Leaving `targetLanguage` unset and receiving a Spanish dub from the default.
- Assuming Pro covers every standard language: check `allowed_values` on both members.
- Passing `keyterms` as a bare string: it is ignored. Pass an array.
- Sending a regional code such as `es-MX` to the standard member: only Pro lists it.
- Sending a video past 600 seconds or 512 MB to a dubbing member: split it first.
- Sending Dubbing Pro a clip under 8 seconds or without a visible face: the job fails with the
  reason in `hint`, not in the error text, and still shows a charge. Check the standard member's
  minimums before relying on them.
- Batching at 720p before one 480p draft has been watched.
- Assuming a fixed frame rate on the returned clip: read it from `asset_get`.
