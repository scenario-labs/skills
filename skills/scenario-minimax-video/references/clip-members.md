# MiniMax members that work on an existing clip

Caps at authoring time; read the live values off `model_schema_get`. Each member but Lip Sync takes
the existing clip as `video` (any video asset id, generated or uploaded).

- **Extend (+Turbo)**: adds 1 to 15 s after a source of 1.625 to 60 s, up to 50 MB, aspect 0.4 to
  2.5. `output` is `extended` (source plus new) or `continuation`. `referenceAudio` replaces the
  source soundtrack as audio guide. An `aspectRatio` other than `auto` crops. `480P` to `2K`,
  default `768P`. Only the new seconds are billed.
  - `continuation` opens on a copy of the source's last 1.625 s (39 frames at 24 fps in two
    authoring-time runs), then new footage that ran a little past the request: 2 s gave 2.1 s, 3 s
    gave 3.5 s, each billed as requested.
  - For pieces assembled later, cut it from `startTime` 1.7 (the `scenario-video-editing` skill).
    The cut tool steps by 0.1 s, and 1.6 keeps a source frame.
- **Insert**: a new 5 to 13 s scene, then the source resumes. `startTime` and `resumeTime` are
  source seconds from 1.625 to 60, both required; `duration` is the new scene only, and the only
  part billed besides references. Up to 9 `referenceImages` and 3 `referenceVideos` guide that scene
  alone, billed by reference tokens. `colorMatch` is on by default. Lowercase `480p` or `768p`.
- **Recast**: swaps up to 4 people. Source 5 to 30 s, no shot over 15 s, billed per source second.
  Photos map to the main people left to right by default; an optional `prompt` says who becomes
  whom. Motion, camera, cuts, and audio are kept. `768P` or `1080P` (default).
- **Reframe**: generates the edges of a new aspect ratio, seven ratios including `9:21`. Source up
  to 15 s; timeline and audio kept; an optional `prompt` describes the surroundings. Lowercase
  `480p`, `768p` (default), or `1080p`, which is upscaled from `768p`.
- **3D to Video**: turns a gray blockout into a finished shot. The source (up to 15 s and 32 shots)
  sets layout, camera, motion, cuts, and length; no source pixel is kept. It is billed per source
  second, 5 s at least. The optional `prompt` says what the proxies are. Pass up to 8 look
  `referenceImages`, else `maxGeneratedReferenceImages` (1 to 8, default 2) are generated and
  billed. `480P` to `1080P`. No `seed`.
- **Lip Sync**: animates a still (aspect 0.4 to 2.5) to 5 to 15 s of audio; longer audio is trimmed
  to 15 s. No prompt, no source video; shape follows `image`, length follows `audio`.
  `enableTranscription` lets a transcript guide the mouth. `480P` to `2K`.
