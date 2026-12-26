# Other providers: OmniHuman, Aurora, Kling, MiniMax, Sync, Descript, VEED, PixVerse, LTX

Read after the main skill when the job runs on one of these members. Field names differ per member,
so build every payload from `model_schema_get`. Caps below are authoring-time values.

## Avatar members: fields and caps

- **OmniHuman 2**: `imageUrl`, `audioUrl`, `prompt`. Audio WAV or MP3, 4 to 300 s, 15 MB. Image
  sides 300 to 6,000 px, width over height 0.4 to 2.5, 30 MB. Prompt in six languages.
- **Creatify Aurora**: `image`, `audio`, `prompt`, `guidanceScale`, `audioGuidanceScale`,
  `resolution`. Prompt up to 2,048 characters, dials 0 to 5, 480p or 720p.
- **Kling AI Avatar 2 (Pro)**: `image`, `audio`, `text`. No length limit stated.
- **Minimax H3 Max Lip Sync**: `image`, `audio`, `resolution`, `enableTranscription`, `seed`. Audio
  5 to 15 s, longer trimmed. Image ratio 0.4 to 2.5, 30 MB. 480P to 2K, default 768P. No prompt.
- **Sync-3 Avatar Image to Video**: `image` and `audio` only.
- **Veed Fabric 2.0**: `image` (20 MB) and `audio` (up to 5 min, 100 MB) only. Output 720p.

## Lip sync members: fields and caps

- **Sync-3 Lipsync**: `video`, `audio`, `syncMode` (cut_off by default, loop, bounce, silence,
  remap). Cost follows the video length.
- **Sync Lipsync React-1**: `video`, `audio` (up to 15 s), `emotion`, `modelMode`, `lipsyncMode`,
  `temperature`.
- **Descript Lipsync 2.5**: `video` with one face visible and `audio`, each up to 10 min and 200 MB.
  `syncMode` silence by default.
- **Veed Lipsync v2**: `video` and `audio` only.
- **Kling Lipsync**: `videoUrl`, `audioFile` or `text`, `voiceId`, `voiceSpeed` (0.8 to 2). Clip and
  audio each 2 to 60 s. Clip 720p or 1080p, sides 512 to 2,160 px, 100 MB. Audio 5 MB.
- **Pixverse Lipsync**: `video`, `audio` or `text`, `voice`. No limit stated.

The singing question: the audio field says speech or song on OmniHuman, Aurora, and Sync-3 Lipsync.
The catalog says MiniMax makes the still talk or sing. The Kling members and PixVerse say speech or
do not say.

## Translation members: fields and caps

- **VEED Dubbing**: `video` (8 s to 10 min, 512 MB), `targetLanguage`, `sourceLanguage`, `keyterms`.
  It clones each speaker's voice and syncs the lips. `keyterms` is an array of names to keep as
  written, up to 1,000 terms of 50 characters.
- **VEED Dubbing Pro**: the same fields, regional targets such as `es-MX` and `fr-CA`, and
  `voiceCloningStrength` 0 to 10 (default 7). Higher keeps more of the original voice and accent,
  lower sounds more natural in the target language.
- **LTX Video Translation**: `video` (4 to 208 s, up to 1920x1080, 200 MB), `targetLanguages`,
  `sourceLanguage`, `mode`. `targetLanguages` is an array of en, fr, es, de, it, ko, pt and returns
  one video per language.
  - `audio_and_faces` (default) regenerates the speakers' faces, `audio_only` leaves the picture.
  - `audio_and_full_video` regenerates the whole frame, for faces that are hard to see, at about 2.7
    times the price.

HeyGen Video Translate is in the HeyGen reference.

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

## MiniMax Lip Sync: a still and 5 to 15 seconds

It takes no prompt and no source video: the shape follows `image`, the length follows `audio`. Cut
the track to 15 seconds before the run, since a longer one is trimmed. `enableTranscription`
transcribes the audio to guide the mouth. The `seed` repeats a result with the same inputs.

## Sync React-1: a new performance on existing footage

- `modelMode`: `lips` is a plain re-sync, `face` (default) adds expressions, `head` adds head
  movement. The default changes more than the mouth.
- `emotion`: neutral (default), happy, angry, sad, disgusted, surprised.
- `temperature` 0 to 1 (default 0.5): higher makes the mouth more expressive.
- `lipsyncMode` settles a length mismatch and defaults to bounce.

## Descript Lipsync 2.5: length modes

- `silence` (default): the result lasts as long as the longer input, with silence or a bouncing
  video in the gap.
- `cut_off`: as long as the shorter input.
- `loop` and `bounce`: as long as the audio, repeating a shorter video.
- `remap`: as long as the audio, with the video slowed or sped up (0.5x to 2x).

Cost follows the result's length. The catalog says it works best on realistic people with a
reasonably large face, and that animals and stylized characters often sync poorly.

## Typed lines: Kling Lipsync and PixVerse Lipsync

Both read a typed line with a built-in voice. Pass an audio file or the text, never both: PixVerse
ignores `text` and `voice` once audio is uploaded, and Kling's voice fields apply only without
audio. Kling's `voiceId` values are English or Chinese (prefixes `en_`, `zh_`), and some reference
third-party characters, so pick a neutral one for client work. PixVerse offers 14 named voices and
`Auto`. Neither has a language choice: for another language or a specific voice, make the audio
first.
