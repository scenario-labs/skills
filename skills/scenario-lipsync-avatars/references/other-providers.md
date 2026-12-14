# Members of single-member providers: OmniHuman, Aurora, Kling, Creatify, PixVerse, MiniMax

Read after the main skill when the job runs on one of these members. Field names differ per member,
so build every payload from `model_schema_get`. Caps below are authoring-time values.

## Fields and caps

| Member           | Fields                                                                          | Caps and notes                                                                                                          |
| ---------------- | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| OmniHuman        | `imageUrl`, `audioUrl`, `prompt`                                                | audio WAV or MP3, 4 to 300 s, 15 MB; image sides 300 to 6,000 px, width over height 0.4 to 2.5; prompt in six languages |
| Aurora           | `image`, `audio`, `prompt`, `guidanceScale`, `audioGuidanceScale`, `resolution` | prompt up to 2,048 characters; dials 0 to 5; 480p or 720p                                                               |
| Kling AI Avatar  | `image`, `audio`, `text`                                                        | `text` is one line on action or emotion; no length limit stated                                                         |
| MiniMax Lip Sync | `image`, `audio`, `resolution`, `enableTranscription`, `seed`                   | audio 5 to 15 s, longer trimmed; image ratio 0.4 to 2.5, 30 MB; 480P to 2K; no prompt                                   |
| Creatify Lipsync | `video`, `audio`, `loop`                                                        | no limit stated; cost follows the video length                                                                          |
| Kling Lipsync    | `videoUrl`, `audioFile` or `text`, `voiceId`, `voiceSpeed`                      | clip 2 to 10 s, 720 to 1,920 px per side, under 100 MB; audio under 5 MB; `voiceSpeed` 0.8 to 2                         |
| PixVerse Lipsync | `video`, `audio` or `text`, `voice`                                             | no limit stated; longer videos cost more                                                                                |

The singing question: the audio field says speech or song on OmniHuman, Aurora, and Creatify
Lipsync. The Kling members and PixVerse say speech or do not say. MiniMax says "audio to lip-sync
to".

## OmniHuman: scene, movement, camera

The `prompt` covers scene, movements, and camera, and never the words. Practitioners report these
patterns on the previous generation (untested on Scenario at authoring time: check the first
output). Write events in the order they should happen.

- Gesture, then speech: "He takes the cigarette from his mouth, then starts speaking to the camera."
- Camera, speech, exit: "The camera zooms in, she speaks to the camera, and after finishing she
  turns and runs."
- One camera move, named with its direction and what it ends on.
- Several people in the still: designate the speaker by position and by what they hold.
- A background event while the speaker continues: state the speaker's action, then "Meanwhile" and
  the event.
- Props or weather absent from the still: name them, with a delivery tone for the speech.

## Aurora: two dials

`prompt` covers expressions, gestures, and scene details. `audioGuidanceScale` (default 2) raises
fidelity to the audio, `guidanceScale` (default 1) fidelity to the prompt. Raise the audio dial when
the lips drift, the prompt dial when the direction is ignored, one at a time. `resolution` is its
quality dial: draft at 480p, finish at 720p, `dry_run` both.

## Kling AI Avatar: one line of direction

`text` holds one short line ("speaking enthusiastically", "smiling warmly"). A non-speech moment has
to be directed: at authoring time, a whistle in the track was acted once `text` named it.

## Typed lines: Kling Lipsync and PixVerse Lipsync

Both read a typed line with a built-in voice. Pass an audio file or the text, never both: PixVerse
ignores `text` and `voice` once audio is uploaded, and Kling's voice fields apply only without
audio. Kling's `voiceId` values are English or Chinese (prefixes `en_`, `zh_`), and some reference
third-party characters, so pick a neutral one for client work. PixVerse offers 14 named voices and
`Auto`. Neither has a language choice: for another language or a specific voice, make the audio
first.

## Creatify Lipsync: the loop switch

`loop` (default true) loops the audio, not the video. Set it false when the track is shorter than
the clip and must play once.

## MiniMax Lip Sync: a still and 5 to 15 seconds

It takes no prompt and no source video: the shape follows `image`, the length follows `audio`. Cut
the track to 15 seconds before the run, since a longer one is trimmed. `enableTranscription`
transcribes the audio to guide the mouth. The `seed` repeats a result with the same inputs. The rest
of the MiniMax video line is in `scenario-minimax-video`.

## Replaced member

| Old name       | Use instead |
| -------------- | ----------- |
| Omni Human 1.5 | OmniHuman 2 |
