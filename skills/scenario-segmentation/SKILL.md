---
name: scenario-segmentation
description: "Use when an asset must be cut apart on Scenario via MCP: a mask, alpha cutout or matte of a named, clicked or boxed object in an image or video, background removal, chroma key, splitting a flat image or clip into transparent layers, splitting a 3D mesh into parts, or separating a song into stems. Keywords: segment, SAM, mask, matte, cutout, RMBG, layerize, layers, parts, stems, green screen, video to mask."
license: MIT
---

# Scenario Segmentation

## Overview

Segmenting turns one asset into pieces: a mask, a cutout with alpha, a matte video, a stack of
layers, separate meshes, or audio stems. Scenario has no single segmentation model. Pick from what
the user can point at (nothing, a name, a box, a click, a rough mask) and what they need back.

Discover members with `recommend` (the capability plus the user's own words), or with `search`
(`target="models"`, `public=true`) when the member is known by name ("sam", "layerize"). Read each
`model_schema_get` as the contract. Member names and caps below are from live schemas at authoring
time.

Connection and the core loop: see the `scenario` skill in this repo; family detail: the sibling
skills named below. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference: choose by what comes back

| Need                                            | Image                                              | Video                                                         | 3D                                                        |
| ----------------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------- | --------------------------------------------------------- |
| Mask picture of a chosen object                 | SAM 3.1 Image                                      | SAM 3.1 Video (text only)                                     | none                                                      |
| Alpha cutout of a chosen object                 | SAM 3.1 Image `applyMask`; Nano Banana 3 Segment   | none                                                          | none                                                      |
| Alpha cutout of the main subject, nothing given | the background removers                            | Video Foreground Extractor, Pixelcut Video Background Removal | none                                                      |
| Mask or matte of the main subject               | Pixelcut `alpha`, 851 Labs `map`                   | LTX-2.5 Alpha Gen, Foreground Extractor `outputMask`          | none                                                      |
| Key a solid color                               | none                                               | Video Chroma Key                                              | none                                                      |
| Separate layers                                 | the layerize members, Image to Layers              | Video to Layers                                               | none                                                      |
| Separate parts or stems                         | none                                               | none                                                          | Hy3D Part, Tripo Segmentation, Hitem3D Split, Rodin Bang! |
| Alpha or brightness turned into a mask          | Scenario Image to Mask                             | Scenario Video to Mask                                        | none                                                      |
| Segmentation as a guide map for another model   | Scenario Detection, Nano Banana 3 Dense Perception | none                                                          | none                                                      |

## Image: choose by what the user gives

**A name** ("the red car"): SAM 3.1 Image takes `imagePromptingText`, a noun phrase of at most 120
characters, not a sentence. Nano Banana 3 Segment takes `objects`, up to 10 names, and returns one
transparent PNG per name in the order given.

**A box**: SAM 3.1 Image `imagePromptingBoxes`, up to 10 rows of `xMin`, `yMin`, `xMax`, `yMax`,
`label`. Label 1 means "find things like this box", so a positive box can return lookalikes. Label 0
is a negative exemplar. Set all four bounds. Bounds are pixels of the source image (at authoring
time the mask's white area matched the box within a few pixels). To get boxes from a name first,
Florence-2 Grounding returns labeled boxes as JSON in the image's pixels (phrase grounding for a
caption, open-vocabulary detection for one object name).

**A click**: SAM 3.1 Image `imageTrackingPoints`, up to 10 rows of `x`, `y`, `label`. Points segment
the exact region under them and do not search for lookalikes. Label 0 excludes a spot. Omit text and
boxes when you send points.

**A rough mask to improve**: `imageTrackingMask` plus corrective points.

**A circle or arrow drawn on a copy**: Nano Banana 3 Segment `markedImage`, for crowded scenes. Pass
the original in `referenceImages` (an array of one).

**Nothing**: the background removers pick the subject themselves and take no prompt. They differ by
one setting each:

| Member                       | What it adds                                                                                     |
| ---------------------------- | ------------------------------------------------------------------------------------------------ |
| Bria RMBG 3.0                | `preserveAlpha`, keeps or recomputes transparency already in the file                            |
| Ideogram Remove Background   | none                                                                                             |
| Birefnet Background Removal  | none                                                                                             |
| FeyNobg                      | `seed` only                                                                                      |
| 851 Labs Background Remover  | `threshold` (0 soft edges), `reverse`, `backgroundType` (rgba, map, fills)                       |
| Photoroom Background Removal | `backgroundColor`, `shadowMode`, `hdBackgroundRemoval` for 2K and up, `keepExistingTransparency` |
| Pixelcut Background Removal  | `outputFormat` rgba or alpha (the mask alone)                                                    |

**What SAM returns.** With `applyMask` false you get binary masks, with true the source with the
mask as PNG alpha. At authoring time one run with text plus one box returned two masks, one per
prompt, box first; each was a 1-bit PNG at the source size.

**Nano Banana 3 Segment is a generator, not a pixel cut.** The schema sets the output canvas with
`resolution` (1K to 8K, costed) and offers `placement`: `original` keeps each object where it sat on
a canvas the size of the image, `centered` crops with even margins. Use it for a clean asset PNG,
SAM when pixels must match.

**Maps, not masks.** Nano Banana 3 Dense Perception returns one colored map per run.
`perceptionTask` defaults to `metric_depth`, so set `instance_segmentation` explicitly, with
`target` for one kind of object, or empty for every object, each flat-colored on black. Scenario
Detection (also the `asset_detect` tool) offers `segmentation` among ten modalities, as a
conditioning map for another model; check a first result.

**Alpha or brightness to a mask.** Scenario Image to Mask detects nothing. It converts alpha (or
luminance) into a grayscale mask, with `threshold` 0 to 255 for black and white and `invert`. Its
description suggests white means keep.

**Layers.** Each member splits a finished image into transparent PNGs, filling only what a cutout
hid. Seedream 5.5 Layerize adds an opaque base, a rebuilt background.

| Member                            | Count control                                           | Notes from the schema                                                            |
| --------------------------------- | ------------------------------------------------------- | -------------------------------------------------------------------------------- |
| Seedream 5.5 Layerize             | `maxImages` 3 to 100, base included, billed in full     | `prompt`, `size`, `textRecognition` (best with no prompt and a high cap)         |
| Luma Uni-1 Layerize               | none; up to 10, front to back, background last          | `prompt` (500 characters) says what to keep apart, flat price per resolution     |
| Qwen Image Layered                | `numLayers` 2 to 8                                      | `description` is a caption or `auto`, not an edit instruction                    |
| Nano Banana 3 Layer Decomposition | `numLayers` 3 to 6, or `layers` described back to front | aligned layers, hidden areas filled                                              |
| Image to Layers                   | `maxLayers` 1 to 10                                     | `separationInstruction` names what to separate; `inpaintModel` fills the holes   |
| Ideogram V3 Layerize Text         | none                                                    | only text becomes editable layers, with fonts per tier; returns a text-free base |

No schema states whether layers keep their positions: a Seedream layerizer returned cutouts without
them. At authoring time Nano Banana 3 split a flat poster into per-element PNGs, one run per
element, where Seedream 5.5 Layerize failed. Related: `scenario-seedream`, `scenario-luma-image`,
`scenario-qwen-image`, `scenario-gemini-image`, `scenario-ideogram`, `scenario-bria`.

## Video

- **A named object as a mask video**: SAM 3.1 Video. `videoPromptingText` is required and is the
  only selector: no points, no boxes. It tracks every match through the clip, up to
  `videoMaxNumObjects` (1 to 16, default 16), and returns one mask video per object.
  `videoDetectionThreshold` (0 to 1, default 0.5): lower finds more and is less precise. With
  `applyMask` true the masked-out region is painted black, not made transparent.
- **Main subject cut out, nothing given**: Pixelcut Video Background Removal (`background`
  transparent, preset colors or custom RGB; `outputFormat` webm_vp9, mov_proresks, mkv_vp9, gif) and
  Video Foreground Extractor (`model`, `operatingResolution`, `outputMask` for a mask file too,
  `videoOutputType` VP9 WebM or ProRes 4444 for alpha; MP4 has no alpha). At authoring time Pixelcut
  held a subject from its first frame, Foreground Extractor found it a second late in Matting mode,
  and ProRes 4444 stalled where WebM VP9 completed: ask for WebM VP9 first.
- **Solid color keyed out**: Video Chroma Key, up to 60 s and 500 MB. `keyColor` hex, or empty to
  detect green or blue from the first frames' borders. `tolerance`, `softness`, `spillSuppression`,
  `edgeShrink` (positive erodes), `edgeFeather`. MP4 needs `backgroundColor`; WebM and MOV keep
  alpha.
- **A matte with no prompt**: LTX-2.5 Alpha Gen, one clip up to 6.33 s and 100 MB. Check the matte
  polarity on the first result (subject white expected).
- **Layers from a clip**: Video to Layers, `separationInstruction` and `maxLayers` 1 to 10, one
  video per layer.
- **Alpha or brightness to a mask video**: Scenario Video to Mask, the image twin's fields applied
  to every frame. It detects nothing. Related: `scenario-video-editing`, `scenario-pixverse`.

## 3D

Image to meshes: SAM3D Objects picks objects in one photo by `prompt` (noun phrase, 120 characters),
`pointPrompts` or `boxPrompts` (4 rows at most, `objectId` groups rows into one object, one mesh per
`objectId`), or `mask` (an array, one per object, which overrides the rest). A SAM 3.1 Image mask
works in SAM3D `mask` once photo and mask are resized to about 1 megapixel and the mask converted to
8-bit RGB, white object on black: the full-size pair failed (billed) with "input images have
incompatible dimensions". Recipe, Human Body and Align: `scenario-sam-3d`.

Mesh to parts. All take a mesh, none lets you click where the cuts go:

| Member             | Input                       | Controls                                                                                                                    |
| ------------------ | --------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Hy3D Part          | GLB                         | `postprocess` and `postprocessingThreshold` (lower merges into fewer, larger parts), `seed`                                 |
| Tripo Segmentation | up to 150 MB                | `segmentationGranularity` simple, balanced, detailed; `splitByConnectivity`; a guide `image` that overrides granularity     |
| Hitem3D Split      | GLB, STL, OBJ up to 200 MB  | `modelName` character (`part` templates a to f, `joint` none, ball, dovetail) or general (`level`); geometry only           |
| Rodin Bang!        | mesh plus a reference image | `strength` 1 to 12, `instruction` (needs the image), `material`, `meshMode`, face budget; regenerates each part's materials |

At authoring time Tripo Segmentation freed vehicle wheels (one warped) and Rodin Bang! gave an
armored mesh 18 broad regions with new materials. Moving parts such as wheels: Tripo. Printable
pieces with joints: Hitem3D (character templates gave two pieces, general `high` gave 17:
`scenario-sparc3d`). A split plus a retexture from one image: Rodin. How parts come back is not
stated by any of them: open the first result and count the nodes. One mesh per run: loop per asset.
Related: `scenario-hunyuan-3d`, `scenario-tripo`, `scenario-sparc3d`, `scenario-rodin`.

## Audio stems

Audio Stem Separation takes a song up to 10 minutes and 100 MB and returns `stems` vocals, drums,
bass, other (any combination, one file each, `outputFormat` mp3, wav or flac). At authoring time a
vocal stem kept its full lyric but lost most words when re-voiced through a speech converter.
ACE-Step 1.5 Edit Stem Extract takes `trackName` from twelve types (guitar, strings, brass and more)
and generates one stem per run. ElevenLabs Voice Isolator returns one file, the voice, with
everything else removed. Related: `scenario-audio`, `scenario-ace-step`, `scenario-elevenlabs`.

## Conventions the schemas leave open

- **Coordinates**: SAM 3.1 Image and Florence-2 use source pixels, SAM3D does not state its unit.
  Read width and height from the asset and send pixels.
- **Mask polarity**: SAM 3.1 Image masks and SAM3D `mask` use white for the object, black elsewhere.
  Inpainting members state their own (white usually marks the region to change) and it flips between
  families. Look at the mask before reuse; `invert` through Image to Mask.
- **Alpha is invisible in `asset_display`**, which composites transparency away. Download the file
  and check the alpha channel (Pillow `getchannel("A").getextrema()` starts at 0), and for WebM
  check the alpha tag with `ffprobe`.
- **Arrays**: `referenceImages`, `objects`, `mask`, boxes and points are arrays, even for one value.

## When to pick this, when to look elsewhere

Two lanes cut an asset. The purpose-built lane (SAM, the removers, the layerizers, the splitters)
returns a fixed output such as a real mask or part split, suits volume, and is the only lane when
the mask is the deliverable. The general lane is an image generator asked to isolate an element with
a transparent background. At authoring time several general image members returned an isolated
element on transparency when the subject was named in the prompt. Hard limits: a mask video from a
click, a mesh split at cuts you choose.

Call `recommend` with the capability (`img2img`, `video2video`, `3d23d`, `audio2audio`) and the
user's own words. Check that the first result takes the job's actual input and returns what is
needed (at authoring time a layerizer came first for a poster split and failed it). `dry_run` the
exact payload. When two picks are close, run both on the same input. Unattended, bill only inside
the task's budget or count; otherwise report the price and stop.

## Check the result

- Mask files: PIL `mode` and size against the source, and the white share of the pixels.
- SAM3D: mesh count and `trimesh` extents, one mesh per mask.

## Worked example: a named object as a mask video

1. `search` with `target="models"`, `query="sam video"`, `public=true`, e.g.
   `model_meta-sam-3-1-video` (a live hit at authoring time: re-discover each session). On
   `no_match`, stop and report.
2. `model_schema_get`: `videoPromptingText` is required, no point or box field exists.
3. `upload_asset` the clip once.
4. `model_run` with `dry_run=true`,
   `parameters={"video": "asset_clip", "videoPromptingText": "red jacket", "videoMaxNumObjects": 1, "applyMask": false, "seed": 7}`.
   Unattended, bill only inside the task's budget or count; otherwise report the price and stop.
5. Repeat `model_run` with `wait=false`, then `jobs_wait`; on timeout call it again with
   `pending_job_ids`, never a second `model_run`.
6. `asset_download` the mask video. Check three frames: object polarity, edges on fast motion, a
   second jacket picked up. Raise `videoDetectionThreshold` if extras appear.
7. Fix polarity with Scenario Video to Mask `invert`, then composite.

## Replaced members

Seedream 5.0 Flash Layerize: use Seedream 5.5 Layerize.

## What you can control and keep consistent

- **Selection** (SAM 3.1 Image `imagePromptingText`, `imagePromptingBoxes`, `imageTrackingPoints`,
  `imageTrackingMask`): a name, box, click or rough mask decides the object; see "Image: choose by
  what the user gives".
- **Named objects** (Nano Banana 3 Segment `objects`, `markedImage`, `placement`): one PNG per name,
  in order, kept in place or centered.
- **Cutout output** (851 Labs `backgroundType`, `threshold`, `reverse`; Photoroom `backgroundColor`,
  `shadowMode`; Bria `preserveAlpha`): the same edge, fill and shadow across a product set.
- **Video tracking** (SAM 3.1 Video `videoPromptingText`, `videoMaxNumObjects` up to 16; Foreground
  Extractor `model`, `outputMask`; Pixelcut `background`): which objects are tracked, matte or color
  fill.
- **Part split** (Tripo Segmentation `segmentationGranularity` or a guide `image`; Hy3D Part
  `postprocessingThreshold`): few large parts or many small ones.

## Related skills

- `scenario-gemini-image`: when the general lane is wanted: one isolate edit per element, or its
  Segment and Layer Decomposition tools.
- `scenario-ltx-editing`: when a video needs an alpha matte or a clean plate.
- `scenario-hunyuan-3d`: when a mesh split into parts is followed by retopology or UV unwrapping.
- `scenario-image-editing`: when a cutout then needs upscaling, grading or expanding.
- `scenario-image`: for what image families share.

## Common mistakes

- Leaving Dense Perception on its default depth task.
- Expecting a prompt on a background remover: none takes one. Choose the subject with SAM or Segment
  first.
- Asking Image to Mask or Video to Mask to find an object: they convert existing alpha or
  brightness.
