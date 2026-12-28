---
name: scenario-model-training
description: "Use when generated assets must keep a consistent style, character, or product look and references stop scaling, or when a user asks to train a custom model through the Scenario MCP, fine-tune an image or video LoRA (MiniMax H3), clone a voice, curate a training dataset, choose a base model, set epochs and sample prompts, estimate training cost, diagnose a trained model that lost its identity or has one epoch, or generate with a trained model. Keywords: custom model, video clips, epoch previews."
license: MIT
---

# Scenario Model Training

## Overview

Train a custom model when one look must hold across many assets: an icon set, a recurring character,
a product line. Prompts, references, and control maps are cheaper first steps: see
`scenario-consistency`. Before quoting a training run, run the reference test `scenario-consistency`
teaches for the subject at hand: the approved art as style references (with the prompt saying they
set the style only) for a look, the hero as a subject reference for a character or product. At
authoring time a style test matched the look of a custom LoRA on the same brief at a comparable
per-image price, for the cost of one generation. Train when that test drifts across the set, not
before; the worked example below starts after it.

The judgment calls live in two references:
[references/base-model-selection.md](references/base-model-selection.md) (the user interview that
feeds `recommend_training`) and [references/dataset-curation.md](references/dataset-curation.md)
(dataset size, image rules, captions, and review per training type).

Connection and the core generation loop: see the `scenario` skill. If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap.

Training tools are not in the default toolset: get schemas with `scenario_tools_search`, run reads
(`recommend_training`, `model_get`) via `scenario_tool_execute_read` and writes (`model_create`,
`train`, `model_update`) via `scenario_tool_execute_write`, or reconnect with `?toolsets=full`.

## Quick reference

| Step                     | Tool                                                                |
| ------------------------ | ------------------------------------------------------------------- |
| Pick a base architecture | `recommend_training` (LLM-powered, cost-bearing)                    |
| Create the model shell   | `model_create` (`data.type` from the recommendation)                |
| Upload the dataset       | `upload_asset` + `upload_asset_complete`                            |
| Attach training images   | `train` action `upload_images`, any number of asset ids             |
| Quote your settings      | `train` action `configure`, `config` holding at least one field     |
| Quote the defaults       | `train` action `configure` with only the preview fields in `config` |
| Preview every epoch      | `config.sample_prompts`, at least one on any multi-epoch run        |
| Launch (charges)         | `train` action `start` with the quoted `config`                     |
| Wait                     | `jobs_wait` with the returned job id                                |
| Generate                 | `model_schema_get` on YOUR model id, then `model_run` per step 7    |
| Manage                   | `models_list`, `model_get`, `model_update`                          |

## Worked example: a style LoRA for game props

1. `recommend_training` with `prompt: "hand-painted prop icons for a mobile RPG"`,
   `modality: "image"`, `dataset_shape: "single_images"`, plus `subject`, `style`, and `priority`
   from the interview. Returns a recommended variant, alternatives, and `dataset_requirements`
   (shape and size bounds). Cost-bearing: call it once with clear intent.
2. `model_create` with `data: {"name": "rpg-prop-icons", "type": "<type from step 1>"}`. Note the
   returned model id.
3. Curate the set first (dataset reference), matching `dataset_requirements` from step 1, then
   upload each file with `upload_asset` plus `upload_asset_complete` (see the `scenario` skill) and
   collect the asset ids.
4. `train` with `action: "upload_images"`, `model_id`, `images: [<asset ids>]`, any number of ids
   (see Dataset limits); it changes data, so pass `team_id` and `project_id` (scope: the `scenario`
   skill). For `image_pairs` datasets, then map pairs with `train` action `set_pairs`, all in one
   call: it replaces every pair.
5. `train` with `action: "configure"`,
   `config: {"epochs": 12, "sample_prompts": ["a rusty lantern icon, centered, plain field", "a blue mana potion icon, three-quarter view, plain field"]}`
   returns the quote and starts nothing. `epochs` is the main cost lever (scales linearly); size the
   other levers by dataset size (dataset reference). `sample_prompts` is not optional on a
   multi-epoch run: the trainer publishes a per-epoch checkpoint only for a run that has them, so a
   run without them finishes with its final weights alone, one epoch to choose from whatever
   `epochs` said, and a model that ends up overfit has nothing earlier to fall back to (a 12-epoch
   run that came back with a single selectable epoch was this). Caps are per family, 8 on the Flux
   LoRA family and 4 on Flux.2, Qwen and ZImage LoRAs at authoring time, so read them off the
   `train` schema. Write prompts that test the concept off-dataset, following the caption rules of
   the training type (a style set names new subjects and never the style; a character set leads with
   the trigger word and a new pose or setting): they are the previews you pick the epoch from, and
   generic prompts return generic scenes at every epoch, which is how one run spent its whole quote
   on twenty previews of four unrelated landscapes. Edit families and the video Reference type take
   `sample_source_images`, one asset id per prompt in the same order; every other family rejects the
   field. Show the user the quote and get a go-ahead, then launch with `action: "start"` and the
   same `config` (unattended, launch only when the task already authorized training or a budget
   covering it; otherwise stop and report the quote). `configure` always quotes and never launches;
   it rejects a missing or empty `config`. For default settings, quote and launch a `config` holding
   only the preview fields above; a bare `start` runs defaults without previews. Never quote with
   `start`: on an executor call, a `dry_run` outside `parameters` is dropped and the run launches,
   billed at job creation. Treat `start` as spending the whole quote: do not count on `stop`
   returning any of it.
6. The launch response includes a job: `jobs_wait` with its id in `job_ids`. No job id means nothing
   launched: report it instead of retrying. Training outlasts the server wait budget, so re-call
   with the returned `pending_job_ids` until completed; never poll `job_get`.
7. Pick the epoch from the previews before generating: they sit on the model page in the web app,
   and the strongest is rarely the last. The pick is the user's; unattended, use the model as
   trained and say that the epoch choice was left open. Unattended, generate only inside a count or
   budget the task states: a training budget does not cover it. Otherwise report the `dry_run` quote
   and stop. Then `model_schema_get` on your new model id and `model_run`; custom models carry their
   own parameter contract. A LoRA runs on the base that the schema's `runs_as` and
   `run_with.required_arguments` name (see `scenario`; an H3 video LoRA has no `run_with`: see
   [references/video-lora.md](references/video-lora.md#generate)) and on no other variant of its
   family, with one documented exception, the Z-Image LoRAs that carry across the Z-Image variants
   (base reference). A `size mismatch` or `weight dimension` error at generation means another
   variant was sent as the base, not that the training failed: do not retrain, re-read `run_with`
   and run the pair it names.
8. Manage: `models_list` with `filters: {"privacy": "private", "status": "trained"}` lists ready
   models. `model_get` with `include_description: true` fetches the full docs; `model_update` edits
   name, descriptions, privacy.

## Dataset limits that stop a run

Nearly every `train` failure is dataset handling, not hyper-parameters.

- **Partial uploads.** `upload_images` takes any number of asset ids. When it reports ids as not
  confirmed, call it again with only those ids: ids already in the dataset are skipped.
- **Two separate plan ceilings.** Dataset size is capped per team: past it, `upload_images` returns
  429 naming `add-training-image` with the ceiling in `actionLimit`. Retrying cannot bypass it: trim
  to the strongest images or surface the upgrade. Concurrent trainings are capped separately as
  `parallel-training`, and some plans set it to zero.
- **Images before configuration.** `configure` or `start` on an empty dataset fails validation on
  the training-image count. Pair datasets need whole pairs, with a family minimum above one.
- **One launch at a time.** Once a run is live, launching again returns 400
  `Model is already training`: wait with `jobs_wait` or `train` `action: "stop"`. Repeated launches
  also hit a cooldown whose 429 names `remainingSeconds`: launch nothing until it has passed.

## Common mistakes

- Training for a one-off. One on-style image is a prompt plus reference job; the public catalog
  holds many trained LoRAs, `search` first.
- Reading the same wrong face on every output as ordinary drift. A model that reproduces one
  consistent stranger learned the captions, not the pictures: the images carried too little identity
  signal, usually because they were all derived from one source image and only look varied, so the
  dataset reads as near-duplicates of one composition. Fix the dataset (genuinely different shots,
  captions naming only the variables, a trigger word), not the epochs (dataset reference).
- Using `recommend_training` to pick a generation model: it only picks training bases; use
  `recommend` or `search`.
- Passing local paths or URLs to `train`: upload with `upload_asset` first and pass asset ids;
  anything else surfaces as a body-shape error naming `assetId`.
- Re-sending the trained id after `model_run` returns 400
  `Custom models only are supported for this endpoint`. A LoRA or composition never runs by its own
  id, and no parameter or id lookup fixes it. Call `model_schema_get` on the trained id and run the
  base its `run_with` names (step 7). If the schema has no `run_with` (H3 video LoRAs at authoring
  time), see [references/video-lora.md](references/video-lora.md#generate).
- Launching several epochs with no `sample_prompts`: the run completes, but with one epoch and no
  previews, so the quote bought no comparison.
- Treating a quote as a launch. `configure` returns `training_started: false` and no job; launch
  through `start` only after approval and require a job id before waiting.
- Filtering `models_list` with `status: "ready"`: free-form values are silently ignored, returning
  everything including deleted models. Use `"trained"`.
- `model_update` `data.tags` replaces the whole tag set; use `model_add_tags` / `model_remove_tags`
  for diffs.
- Expecting an older base from `recommend_training`: the default excludes legacy families; set
  `legacy_ok: true` only when a project must stay on one.

## Video LoRAs

A video LoRA starts from the same `recommend_training` call with `modality: "video"` and
`dataset_shape` `"video_clips"`, `"single_images"` (images only) or `"clips_with_references"`. It
trains on images, clips, or clips paired with their references. The dataset rules, captions,
pricing, and config fields differ from image training, and a license notice applies: follow
[references/video-lora.md](references/video-lora.md) before training or running one.

## Voice cloning

Voice cloning starts from the same `recommend_training` call with `modality: "voice"` and
`dataset_shape: "short_audio"` or `"long_audio"`; the returned `type` feeds `model_create` the same
way.

A real person's voice needs that person's consent, before the upload. Unattended, when the task does
not state it, stop and report.
