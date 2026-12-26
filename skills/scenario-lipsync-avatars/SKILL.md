---
name: scenario-lipsync-avatars
description: "Use when making a person, character or animal speak or sing from speech on Scenario via MCP: a talking avatar from one portrait and a voice track or typed script, new speech on existing footage, a translated talking video, or a talking cutout. Keywords: OmniHuman, Creatify Aurora, Kling AI Avatar, Kling Lipsync, PixVerse Lipsync, MiniMax Lip Sync, Pruna P-Video Avatar, HeyGen Avatar, Talking Photo, Video Translate, lipsync, dubbing."
license: MIT
---

# Scenario Lip Sync and Avatars

## Overview

Every member here is driven by speech, whatever the provider. They split by the visual input and the
job.

- Avatar members take one still and speech and return a video of that person or character performing
  it. The speech sets the length.
- Lip sync members take an existing clip and new speech and redraw the mouth. The rest of the clip
  stays.
- Video Translate members take a talking clip and return it in another language, voice kept, lips
  re-synced.

None of them returns audio alone or clones a voice in the call. A text field is either a script read
by a built-in voice or a direction for the performance, never a scene prompt.

Provider depth, for the member in use: [references/pruna.md](references/pruna.md),
[references/heygen.md](references/heygen.md),
[references/other-providers.md](references/other-providers.md) (OmniHuman, Aurora, Kling, Creatify,
PixVerse, MiniMax).

Connection and the core loop: see the `scenario` skill in this repo; the dubbing chain and face
preflight: `scenario-video`; making the speech: `scenario-audio` (HeyGen voices:
`scenario-heygen-voice`). If a sibling skill named here is missing from your available skills, load
it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

`scenario-kling`, `scenario-minimax-video`, and `scenario-pruna-video` carry the rest of their
families. `scenario-heygen-video` carries HeyGen's prompt-driven shot, presenter from a brief, and
face-into-scene still.

## Quick reference

What the user has and wants decides the member group:

| Has                         | Wants                             | Members                                                                                                        |
| --------------------------- | --------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| One still, finished speech  | talking or singing video          | OmniHuman, Aurora, Kling AI Avatar, MiniMax Lip Sync, Pruna Avatar, HeyGen Avatar, Avatar Turbo, Talking Photo |
| One still, a written script | talking video, built-in voice     | Pruna Avatar, HeyGen Avatar, Avatar Turbo, Talking Photo                                                       |
| A clip, finished speech     | the mouth redrawn, clip kept      | Creatify Lipsync, Kling Lipsync, PixVerse Lipsync, Pruna Lipsync, HeyGen Lipsync Precision or Speed            |
| A clip, a written line      | the mouth redrawn, built-in voice | Kling Lipsync, PixVerse Lipsync                                                                                |
| A talking clip              | the same clip in another language | HeyGen Video Translate Precision or Speed                                                                      |
| One photo of a person       | a talking cutout, no background   | HeyGen Talking Photo                                                                                           |

Avatar members (a still plus speech):

| Member               | Speech input                         | Direction                                            | Limits at authoring time                             |
| -------------------- | ------------------------------------ | ---------------------------------------------------- | ---------------------------------------------------- |
| OmniHuman            | `audioUrl`, speech or song           | `prompt`: scene, movement, camera                    | audio 4 to 300 s, WAV or MP3                         |
| Aurora               | `audio`, speech or song              | `prompt`, two guidance dials                         | `resolution` 480p or 720p                            |
| Kling AI Avatar      | `audio`                              | `text`: one line on action or emotion                | none stated                                          |
| MiniMax Lip Sync     | `audio`                              | none; `enableTranscription`                          | audio 5 to 15 s; `resolution` 480P to 2K             |
| Pruna Avatar         | `audio` or `voiceScript` and `voice` | `prompt`, `voicePrompt` (delivery, never spoken)     | up to 3 min; 480p or 768p                            |
| HeyGen Avatar, Turbo | `audio` or `prompt` and `voice`      | `motionPrompt`, `motionExpressiveness`, gesture clip | audio up to 300 s; 1080p or 2k                       |
| HeyGen Talking Photo | same as Avatar                       | `motionPrompt`, `expressiveness`, `aspectRatio`      | audio up to 300 s; 720p or 1080p; background removed |

Clip members (a video plus speech):

| Member                            | Speech input                         | Limits at authoring time                                        |
| --------------------------------- | ------------------------------------ | --------------------------------------------------------------- |
| Creatify Lipsync                  | `audio`; `loop` (default true)       | none stated                                                     |
| Kling Lipsync                     | `audioFile`, or `text` and `voiceId` | clip 2 to 10 s, 720 to 1,920 px, under 100 MB; audio under 5 MB |
| PixVerse Lipsync                  | `audio`, or `text` and `voice`       | none stated                                                     |
| Pruna Lipsync                     | `audio`                              | result is the shorter input, capped at 60 s; up to 1080p        |
| HeyGen Lipsync Precision, Speed   | `audio`, `syncMode`                  | inputs up to 10 min; video 100 MB, audio 50 MB                  |
| HeyGen Translate Precision, Speed | none: `outputLanguage`               | video 360 to 4,096 px, 100 MB; one language per run             |

Field names differ per member (`imageUrl`, `image`, `videoUrl`, `video`, `audioFile`, `audio`), so
build every payload from `model_schema_get`. A seed exists on the Pruna members and MiniMax only. No
member has an output count or a speaker selector.

| Replaced member | Use instead          |
| --------------- | -------------------- |
| Omni Human 1.5  | OmniHuman 2          |
| P-Video Avatar  | P-Video 2 Pro Avatar |

## A still or a clip decides the group

An avatar member animates the whole portrait and invents its motion. Use it when no footage exists,
or when the footage's motion is disposable. A lip sync member keeps an approved shot and changes
only the mouth. An avatar member never rescues a failed lip sync: its result is a different
performance of a different shot.

Prepare the visual either way.

- For lip sync, `asset_get` the clip and `asset_display` its `firstFrame`. The lips should read at
  display size, unobstructed, one speaker. Crop onto the speaker first when they do not (see
  `scenario-video`).
- For an avatar, the still is the first frame, so its framing is the shot's framing. One person,
  facing camera, face large, nothing over the mouth.
- Trim silence at the head of the audio. The track is performed as given.

## Direct the performance, never the words

The words come from the audio or the script field. A prompt on an avatar member directs what happens
around them, so never write the spoken line in it, and on the members with a script field keep the
script out of the direction field.

- Where a direction field exists, name the gesture, the expression, and one camera move, in the
  order they should happen. Several people in the still: designate the speaker by position.
- On the HeyGen members the script wording is the main motion control: gestures follow the words,
  and a first take goes at the least expressive setting.
- A non-speech moment has to be directed. At authoring time, Kling AI Avatar acted a whistle in the
  track once its `text` named it.
- Prompt patterns and dials per member: the provider references above.

## A typed line or an audio file

Pruna Avatar, the HeyGen avatars, Kling Lipsync, and PixVerse Lipsync can read a typed line with a
built-in voice. Pass an audio file or the text, never both. The spoken line exists only inside the
returned video.

Built-in voices are fixed lists: Pruna 30 voices in 10 languages, HeyGen 24 names, Kling English or
Chinese (some reference third-party characters, so pick a neutral one for client work), PixVerse 14
names and `Auto`. For any other language, a specific or cloned voice, or a line reused across shots,
make the audio first (`recommend` with `capability="txt2audio"`) and pass the file to any member
that takes audio.

## Translation and dubbing

- HeyGen Video Translate returns the clip in one target language per run, voice kept, lips
  re-synced, with a regional entry where the audience has one. It takes no rewritten line and no
  glossary. Have a native listener confirm the accent.
- On any other lip sync member, dub first: translate and voice the script as audio
  (`scenario-audio`), then sync the clip to the dub. Check names and numbers in the dub before the
  sync.
- To fix one line, cut that part of the clip, sync it to the corrected line, and put it back
  (`scenario-video-assembly`).

## Length, resolution, and cost

- On avatar members the speech sets the duration and moves the cost. On lip sync members the video
  does. Trim both to the shipped range before pricing (`model_scenario-audio-cut`,
  `model_scenario-video-cut`, fixed first-party ids).
- A bound rejects, it does not trim, except MiniMax Lip Sync, which trims audio past 15 seconds.
  Check the clip and the audio against the member's bounds with `asset_get` before the run.
- Draft low, finish high: Aurora, Pruna Avatar, the HeyGen avatars, and MiniMax have a `resolution`
  field that moves the price. `dry_run` the exact payload at both sizes.
- For a track longer than a member accepts, split the audio at pauses, run one clip per segment from
  the same still, and join per `scenario-video-assembly`. Expect a visible cut at each join, since
  every run invents its own motion.

## When to pick these, when to look elsewhere

Hard limits: one driving track and one speaker per run, no dialogue between two characters, no voice
cloning in the call, no camera work beyond what a direction field can carry. Video Translate is the
exception to the speaker limit: it translates a clip with several speakers when `speakerNum` is set.

Two lanes answer "make this character say this". These purpose-built members follow a supplied track
exactly, with few settings, which suits volume and pipeline steps. A general-purpose video generator
that takes an audio reference or a quoted line renders the speech inside a fully directed shot, with
cast, camera, and scene from the prompt.

Order them live with `recommend`: `capability="img2video"` for a still, `capability="video2video"`
for a clip, the request in the user's own words, `features` naming a required input such as
`["audio"]`. Ask with the capability of the input you really hold, and read the whole list:
purpose-built members can sit below the first three. When the lanes are close and the output
matters, run both on the same input and compare with sound on. An entry flagged
`requires_plan_upgrade: true` is not run until the user has upgraded. A gesture clip of a realistic
person on the HeyGen avatars needs HeyGen Enterprise access.

**Make a character in a still say a line: this skill is the first place for the job.** At authoring
time, three avatar members each kept the still's person and framing in one run. The input was a
full-length still, a 4.5 s track (a 1.9 s line padded with silence), and a calm direction. The line
came back complete, lips moving during it and resting after:

- Pruna Avatar (`image`, `audio`, `prompt`, `resolution` 480p).
- OmniHuman 2 (`imageUrl`, `audioUrl`, `prompt`): audio under 4 s is refused, so pad a short line.
- HeyGen Avatar 6 (`image`, `audio`, `motionPrompt`, `motionExpressiveness` less, 1080p): one
  hands-out gesture appeared.

Lip sync accuracy and voice quality were not judged by ear. A general-purpose member that voices a
quoted line from the first frame also passed once (see `scenario-minimax-video`), but it pushed in
to a close-up and did not keep the still's framing.

## Worked example: a singing avatar with a directed gesture

A character still and a 22 second sung chorus exist. The user wants her to raise a hand on the last
line.

1. `recommend` with `capability="img2video"` and the user's words ("make this portrait sing this
   audio, with a hand raise at the end"). Follow its `next_step`. Suppose it proceeds with an avatar
   member that takes a prompt, e.g. `model_bytedance-omni-human-2` (a live hit at authoring time:
   re-discover each session). On `no_match`, stop and report.
2. `model_schema_get` with that id: field names, audio and image bounds, prompt languages.
3. `asset_get` the audio and the still. Confirm the format, 22 seconds inside the audio range, and
   the image's sides and ratio inside theirs.
4. `model_run` with `dry_run=true` and the exact
   `parameters={"imageUrl": "asset_still", "audioUrl": "asset_chorus", "prompt": "She sings to the camera and sways gently with the rhythm. On the final line she raises her right hand, palm open. Slow push-in, ending on a close-up of her face."}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait` with the returned job id, re-called with
   `pending_job_ids` on timeout, never a second `model_run`.
6. `asset_display` the output and watch it with sound: mouth on the words, the gesture on the last
   line, the face still the character's.

## Check the result

Keep checks light: use what the job already returns, then one local look at the file. Run a heavier
check only when the brief depends on that property.

- `ffprobe` the input before the run: a dry run does not check minimums (Kling Lipsync needs 2 to 10
  s and 720 to 1,920 px).
- `ffprobe` the result: size, video length and audio length should match the speech.
- One contact sheet: the mouth opens and closes across frames, the same person, framing and
  background as the source. Lip sync accuracy and voice quality need a person.
- Extract the audio and run a local speech-to-text check once against the line, only when the brief
  depends on the words.

## What you can control and keep consistent

- **The still** (`image` or `imageUrl`, avatar members): decides who performs and the framing; reuse
  it for every segment of a long track.
- **The speech** (an audio field, or a script with a built-in voice on Pruna, HeyGen, Kling Lipsync,
  PixVerse): fixes words and length; one audio file keeps a voice across shots.
- **Direction** (`prompt`, `motionPrompt`, Kling `text`, Pruna `voicePrompt`; a gesture `video` on
  HeyGen Avatar 6): gesture, emotion and camera around fixed words; see "Direct the performance,
  never the words".
- **Length gap** (`syncMode`, HeyGen Lipsync): loop, pad or cut when clip and speech differ.
- **Target language** (`outputLanguage`, `translateAudioOnly`, HeyGen Translate): one language or
  regional variant per run; voice only leaves faces untouched.

## Related skills

- `scenario-sync-labs`: when Sync Labs is named, or the emotion, expression or head motion of a
  performance must change.
- `scenario-veed`: when VEED is named, or a video must be translated with synced lips.
- `scenario-elevenlabs`: when the speech track must be made, cloned or dubbed before the run.
- `scenario-heygen-voice`: when the speech file must be read, cloned or re-voiced in a HeyGen voice
  first.
- `scenario-video`: for what all video families share.

## Common mistakes

- Writing the spoken line in an avatar direction field: the words come from the audio or script.
- Passing both an audio file and a typed line: audio wins and the voice fields are ignored.
- Copying field names between members.
- Sending a clip outside a member's range, for example 2 to 10 seconds on Kling Lipsync: the run is
  refused. Trim or resize first.
- Expecting a built-in voice in another language than the list offers: make the audio first.
- Reading Creatify's `loop` as a video loop: it repeats the audio.
- Using an avatar member to fix a clip: it takes no video and returns a new shot.
- Using Video Translate to change what is said: it only translates. New words need new audio and a
  lip sync member.
- Expecting two speakers from one avatar or lip sync run: one track, one performance. Cut the
  dialogue per speaker. Video Translate is the exception, with `speakerNum` set.
- Judging by the completed status: a still or drifting mouth is the failure mode. Watch with sound.
