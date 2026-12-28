# HeyGen members: Avatar, Avatar Turbo, Talking Photo, Lipsync pair, Video Translate pair

Read after the main skill when the job runs on a HeyGen member. Discover them with `search`
(`target="models"`, `query="heygen"`, `public=true`) and treat `model_schema_get` as the contract.
The provider's other members (a prompt-driven video, a presenter from a brief, a face placed into a
scene still) are not covered here: read their schemas. A cloned or re-voiced speech track is made
first, with `recommend` and `capability="txt2audio"`.

## Speech contract of the avatar trio

Shared by Avatar, Avatar Turbo, and Talking Photo:

- `prompt` is the script, read by `voice` (up to 5,000 characters on Avatar). It is not a scene
  description.
- `voice` takes library names only (24 at authoring time). No voice id, no cloning in the call.
- `audio` is a finished speech file. When set, it wins: `prompt` and `voice` are ignored, and the
  video takes the file's length. A cloned or re-voiced read therefore enters as `audio`.
- Script length or audio length drives the cost. No `duration` field and no `seed` exist.

| Member               | Framing                         | Motion controls                                      | Notes                                      |
| -------------------- | ------------------------------- | ---------------------------------------------------- | ------------------------------------------ |
| Avatar, Avatar Turbo | keeps the photo's shape         | `motionPrompt`, `motionExpressiveness`, gesture clip | `resolution` up to 2k; same schema on both |
| Talking Photo        | `aspectRatio`, auto keeps shape | `motionPrompt`, `expressiveness` (low to high)       | background removed; 1080p at most          |
| Lipsync pair         | follows the source              | none                                                 | longest inputs; music and speech switches  |
| Translate pair       | follows the source              | none                                                 | one language per run, no script input      |

Avatar and Avatar Turbo need `image` or `video`: a payload with neither is refused. Their optional
`video` is a gesture clip of the same character (2 to 300 seconds, 100 MB) whose movement drives the
motion; the photo still sets the look. A clip of a realistic person needs HeyGen Enterprise access,
while animated or illustrated characters work everywhere. A gesture clip with no photo is accepted
by the payload check but its result is not documented: test before relying on it. Talking Photo
removes the background (the catalog description names a transparent WebM, to test).

## Script, photo, and motion

The script is the main motion control. Write it as speech: short sentences, everyday words, natural
pauses. Practitioners report that gestures follow the wording: a spoken enumeration ("One, a good
script. Two, decent lighting.") brings counting on the fingers, and "on the left" brings a point to
the left. A gesture that looks wrong is fixed by rewriting that sentence, and the tone of a line
sets the face more than a requested expression. Respell a mispronounced name the way it sounds.
These leads were untested on Scenario at authoring time: check the first output.

The photo fixes everything static: outfit, setting, framing, seated or standing. One person, facing
camera, face large in frame, even light, nothing over the face. To change the set or the outfit,
change the image, never the prompt. To put a person's face into a scene still first, run `recommend`
with `capability="img2img"`; for a still from a description, `capability="txt2img"`.

Motion settings, in order of effect:

1. Set `motionExpressiveness` to `less`, and keep Talking Photo `expressiveness` on `low`, for a
   first take. Practitioners report oversized or looping gestures at the higher settings.
2. Add `motionPrompt` (up to 1,200 characters on Avatar) in plain words that name body parts, gaze,
   posture, or camera. It overrides `motionExpressiveness` where they overlap. Phrase a calm take as
   a situation ("calm and natural, like talking to one friend across a desk"). It yields small
   gestures and no timed one-off action: put a one-off gesture in the script wording.
3. Use the gesture clip only when the character must move like specific footage.

Draft on Avatar Turbo with two or three sentences, then run the full script on the engine the take
needs. Both share one schema, so the payload carries over unchanged. Keep `resolution` at its
default until the take is approved: 2k costs more.

## Lipsync pair: new speech on existing footage

`video` of a person plus speech `audio`; the mouth is re-synced. No script, no voice: make the track
first. `syncMode` settles a length mismatch: `loop` (default) loops or cuts the video to the audio,
`silence` pads or cuts the audio to the video, `cut_off` trims the longer one. Cost follows the
output length: with `loop` the output follows the audio, with `silence` it follows the video.
`disableMusicTrack` removes the source's background music; `enableSpeechEnhancement` cleans the
voice. `enableDynamicDuration` lets the length adjust slightly to the new audio.

## Translate pair: one language per run

Translates the speech already in a `video`, one `outputLanguage` per run, with lip sync. Pick the
regional entry ("Spanish (Mexico)", not "Spanish") when the audience has one. At authoring time, one
English take became several regional Spanish versions, one run each, voice kept and lips re-synced.
Have a native listener confirm the accent. Set `translateAudioOnly` for screen recordings and clips
with no face to sync. Set `speakerNum` when more than one person speaks. It accepts no rewritten
line and no glossary, and on-screen text stays in the source language. To change the words, write
the new read and use the Lipsync pair.

## Worked example: a presenter in a cloned voice

The voice field cannot hold a clone, so the read is made first and passed as `audio`.

1. Make the speech: `recommend` with `capability="txt2audio"` and a request naming the voice clone,
   then the script plus a recording to clone. It is a billed run: `dry_run` first, and unattended
   stay inside the task's budget or count, else report the price and stop. Listen: names, pacing,
   pronunciation. Keep its asset id, `asset_speech`.
2. `upload_asset` the presenter still to get `asset_photo`.
3. `recommend` with `capability="img2video"`, `features=["audio"]`, and the job as `prompt`. Take
   the Turbo member for the draft (re-discover its id each session). On `no_match`, stop and report.
4. `model_schema_get`: confirm `image`, `audio`, `motionPrompt`, `motionExpressiveness`.
5. `model_run` with `dry_run=true` and
   `parameters={"image": "asset_photo", "audio": "asset_speech", "motionExpressiveness": "less", "motionPrompt": "Seated, relaxed shoulders, small open-palm gestures, eyes on the camera."}`.
   Unattended, run only inside a budget or count the task states; otherwise report the price and
   stop.
6. Run with `wait=false`, then `jobs_wait` with the job id in `job_ids`. On timeout, call it again
   with the returned `pending_job_ids`, never a second `model_run`.
7. `asset_display`: judge lip sync on the face and gestures in the second half. If approved,
   `model_schema_get` on the standard member and rerun there after a new `dry_run`, inside the same
   budget, adding `resolution` only if the delivery needs it.

## Common mistakes

- Writing a scene description in `prompt`: it is read aloud. Scene and outfit come from the image.
- Sending `prompt` and `voice` next to `audio` and expecting the library voice: `audio` wins.
- Looking for a cloned voice in `voice`: it lists library names only. Pass the clone as `audio`.
- Expecting a chosen shape from Avatar: it keeps the photo's. Crop the still first, or use Talking
  Photo with `aspectRatio`. A wide ratio on a tight headshot can cut the head.
- Expecting Talking Photo to keep the background: it is removed. Composite the result over the
  scene, or use Avatar for a full frame.
- Raising expressiveness to fix a stiff take: rewrite the script wording or add a `motionPrompt`.
- Leaving `syncMode` on `loop` with audio longer than the clip: the picture repeats to cover the
  audio, and cost follows that longer output.
- Using Translate to change what is said: it only translates. New words need a new speech file and
  the Lipsync pair.
- A gesture clip of a real person without Enterprise access, or a photo with several people.
