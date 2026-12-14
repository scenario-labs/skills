# MiniMax members that work on an existing clip

Caps at authoring time; read the live values off `model_schema_get`. Each member but Lip Sync takes
the existing clip as `video` (any video asset id, generated or uploaded).

- **Extend (+Turbo)**: adds 1 to 15 s after a source of 1.625 to 60 s, up to 50 MB, aspect 0.4 to
  2.5. `output` is `extended` (source plus new) or `continuation`. `referenceAudio` replaces the
  source soundtrack as audio guide. An `aspectRatio` other than `auto` crops. `480P` to `2K`.
- **Insert**: a new 5 to 13 s scene, then the source resumes. `startTime` and `resumeTime` are
  source seconds, both required; `duration` is the new scene only. Up to 9 `referenceImages` and 3
  `referenceVideos` guide that scene alone, billed by reference tokens. `colorMatch` is on by
  default. Lowercase `480p` or `768p`.
- **Recast**: swaps up to 4 people. Source 5 to 30 s, no shot over 15 s, billed per source second.
  Photos map to the main people left to right by default; an optional `prompt` says who becomes
  whom. Motion, camera, cuts, and audio are kept. `768P` or `1080P`.
- **Reframe**: generates the edges of a new aspect ratio, seven ratios including `9:21`. Source up
  to 15 s; timeline and audio kept; an optional `prompt` describes the surroundings. Lowercase
  `480p` to `1080p`.
- **3D to Video**: turns a gray blockout into a finished shot. The source (up to 15 s) sets layout,
  camera, motion, cuts, and length; no source pixel is kept. The `prompt` says what the proxies are.
  Pass look `referenceImages`, else some are generated and billed. No `seed`.
- **Lip Sync**: animates a still to 5 to 15 s of audio. No prompt, no source video; shape follows
  `image`, length follows `audio`. `enableTranscription` lets a transcript guide the mouth. `480P`
  to `2K`.
