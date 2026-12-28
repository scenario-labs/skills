---
name: scenario
description: Use when connecting an AI agent to Scenario (scenario.com) through MCP, or when a task involves generating images, video, 3D, audio, sprites, textures, or game assets. Also when picking a Scenario model, running a LoRA, refining a generation prompt, uploading reference images, waiting on generation jobs, checking credits or quota, hitting Scenario auth, scope, Forbidden, or retired-model errors, or setting up mcp.scenario.com in Claude Code, Cursor, VSCode, or another agent.
license: MIT
---

# Scenario

## Overview

Images, video, 3D, and audio across 500+ models, plus custom training.

## Setup

- Endpoint: `https://mcp.scenario.com/mcp`; prefer OAuth.
- Client config, headless API keys, and per-client re-authentication:
  [references/setup.md](references/setup.md).
- Never ask an agent to collect, encode, or echo a secret.
- A previously authenticated connection now failing: re-authenticate before debugging.
  `diagnostics_run` names the layer.

Two tool kinds:

- **Direct**: the loop below, plus `asset_get`, `job_get`, `jobs_list`, and `models_list`.
  `?toolsets=full` exposes everything.
- **Catalog**: the rest (collections, tagging, analysis, training, members, keys).
  - `scenario_tools_search` takes only `query` (tool name or keywords) and `limit`; returns schema
    and lane.
  - `scenario_tool_execute_read` / `write` / `delete` take a required `name` and `parameters`, which
    holds every input, scope ids and `dry_run` included:
    `{"name": "collection_add_assets", "parameters": {"team_id": "…", "project_id": "…", "collection_id": "…", "asset_ids": ["…"]}}`.
    `plan_generation` takes only `description`.
  - Direct tools take scope, and `model_run` its `dry_run`, at top level. Never route them through
    an executor.
  - The executor drops a misplaced key silently: `arguments` surfaces as a false scope error, and a
    top-level `dry_run` runs the job, billed.
  - The lane is the result's own `permission`, not the verb: `asset_analyze` is write-class, since
    it starts a billed job.

## Scope first

- Resolve scope, then pass `team_id` and `project_id` on every call.
- A team is the organization holding projects. "My organization" or "my studio" names it.
- `teams_list` returns the account's teams and projects. `projects_list` needs a `team_id`.
- User's team absent: never retry, switch teams, or relay upgrades.
  [Missing team](references/setup.md#missing-team).
- Confirm the pair with the user: a guess writes into someone else's project. Unattended, take the
  task's pair, else stop and list.
- The server fills scope only for read-only tools with one candidate, so an omission fails once a
  second team or project appears. The error names the wrong half.

## Quick reference

| Step              | Tool                                     | Notes                                                                        |
| ----------------- | ---------------------------------------- | ---------------------------------------------------------------------------- |
| Resolve scope     | `teams_list`, then `projects_list`       | Once per session                                                             |
| Find a model      | `search` or `recommend`                  | Free; `recommend` for a capability, `search` for a name                      |
| Get the schema    | `model_schema_get`                       | Always before `model_run`; check `runs_as` and caps                          |
| Generate          | `model_run`                              | Schema-conformant `parameters`; `dry_run` for cost                           |
| Wait              | `jobs_wait`                              | Whenever `model_run` returns a `job_id` without assets; never loop `job_get` |
| View / save       | `asset_display` / `asset_download`       | Never paste raw asset URLs                                                   |
| Inspect an asset  | `asset_get`                              | Free; dimensions, duration, `firstFrame` / `lastFrame` ids                   |
| Upload inputs     | `upload_asset` + `upload_asset_complete` | Local files become asset_ids                                                 |
| Refine a prompt   | `prompt_spark`                           | Billed rewrite; needs `model_id`                                             |
| CU left           | `consumption_limit_get`                  | Catalog read: `effective_remaining`, `period.end`; plan CU can end first     |
| CU spent          | `usage`                                  | `project_id` required; `scope: "team"`: accessible projects; not a balance   |
| Saved preferences | `memory_recall`                          | OAuth only; before generating in a project, again after switching            |

- **Multi-step request** ("product video with voiceover", "concept to 3D"): catalog
  `plan_generation` (read lane). Plain words in `description`, ordered steps out, each naming a
  tool. It runs nothing. A single step goes to `recommend`.
- **Stated preference** ("always 9:16"): catalog `memory_set` (delete lane), `scope`
  `project_user_memory` (`user_memory` across projects). It replaces the whole layer: `memory_get`
  and merge first.

## Worked example

Generating a stylized game prop image:

1. Discover the model:
   - `recommend` for a capability, the user's own words as `prompt` (never `query`). Unscoped, it
     ranks models the team cannot run.
   - `search` requires `target` (`models`, `assets`, `workflows`); for a known name:
     `target="models"`, `query="<model name>"`, `public=true`, `exclude_legacy: true`.
     Keyword-ranked, no capability key in `filters`: a capability-worded query can rank the wrong
     output type first.
   - A named member not found: search again without `exclude_legacy`. A hit tagged
     `deprecated:<successor id>` is not run by default: offer the successor (unattended: the task,
     within its budget; else report and stop). A retired id's 410: see Errors and recovery.
   - Private models: omit `public` on `search`; pass `include_private_models: true` on `recommend`.
   - Re-discover ids each time (availability differs per team); never build one from a name. A 404
     `Model <id> not found` means `search` or `recommend`, never another guess.
2. `model_schema_get` on the pick: fields, types, required flags, defaults, caps.
   - A cap overrun (the prompt's `max_length`) is a 400, never a trim.
   - File fields take asset ids, even when named `...Url`.
   - `cost_impact: true` flags price-moving fields.
3. If the schema carries `runs_as` (`"lora"` or `"composition"`), never send that model's id to
   `model_run`. Its `run_with.required_arguments` holds the real call: `model_id` there is the base
   model, and its `parameters` (the `loras` or `modelId` wiring) merge with your inputs from the
   same schema. `required_arguments` alone discards your prompt.
4. Optional: `prompt_spark` rewrites a thin prompt (skip deliberate ones). Pass the discovered id (a
   LoRA's own, not its base) and the draft `prompt`.
5. `model_run` with `model_id` and schema-conformant `parameters`.
   - Unless the user says cost does not matter, price first with `dry_run: true`, top level. No job
     is created; `creativeUnitsCost` prices this exact payload: budget by it.
   - A `recommend` quote is a p50 of past runs.
   - Run: inline assets (`status: success`) need no wait; otherwise pass `job_id` to `jobs_wait`.
   - Unfinished status: `in_progress` after a timed-out wait; with `wait=false`, `queued`,
     `in-progress`, or `warming-up`.
   - A 429: stop launching; see Errors and recovery.
6. `jobs_wait` with `job_ids=[...]` (up to 32).
   - Each completed row carries `assetIds` and `cuCost`: no `job_get` follow-up. `cuCost` omits any
     project quality-gate fee: sum charged jobs' quotes, else project-wide `usage`.
   - On timeout (`in_progress`), re-call with `pending_job_ids` as `job_ids`; never re-run or
     cancel. No timeout argument exists.
   - Failed jobs are reimbursed, except xAI generations stopped by moderation.
7. `asset_display` shows the asset inline; `format`:
   - `display` (default): inline image, links, viewer data; keeps the host widget.
   - `viewer`: lighter, for hosts rendering the widget.
   - `json`, `markdown`: metadata and links.
8. `asset_download` returns a file URL, one call per asset; save it with `curl -L`.
   - Without `format`: the stored file, animation included. `format` converts images (`png`, `webp`,
     `jpg`; all flatten a GIF) and meshes (`glb`, `fbx`, `obj`). Omit it for video and audio, or it
     fails with 400 `Invalid target format`.
   - `curl` failing with `host_not_allowed` or `CONNECT tunnel failed, response 403` while MCP calls
     work points at the host's egress policy. A CDN 403 alone does not: fetch a fresh URL first.
   - [Sandbox network access](https://mcp.scenario.com/docs/troubleshooting#sandbox-network-access)
     names the setting, on some hosts an organization allowlist the user may not control.
   - Meanwhile hand the user `asset_display`'s `app_url`, which downloads even mesh formats
     `asset_download` lacks.
   - The signed URL expires: a last resort, never the deliverable.

Local inputs go up with `upload_asset`:

- Always `file_name`, `content_type`, and `kind` (`image`, `audio`, `video`, `3d`), plus exactly one
  of `file_size` or `data`.
- Prefer `file_size` (exact bytes on disk) over `data`; the reply carries presigned part URLs and
  `instructions`.
- PUT each part's raw bytes to its URL with no added headers: a checksum header makes the store
  answer 403. Check every PUT returned 200, then `upload_asset_complete` with the `upload_id`.
- Inline base64 `data` only under 100KB (enforced) and when no shell can PUT parts. It returns the
  asset, or an `upload_id` (`timeout`, `in_progress`) to resume with `upload_asset_complete`.
- Both take scope, never a parts list or etags.
- A decode error in `upload_asset` (`libpng read error`, `Corrupt JPEG data`,
  `unable to read pixels`) means the inline base64 `data` broke, not the file.
  - Retyping breaks a long string; re-sending repeats the error.
  - With a shell, switch to `file_size`, even when the user asked for inline, and say why.
- Re-completing an `upload_id` never clears a completion error. Find the cause, then restart with a
  fresh `upload_asset`:
  - `Unable to complete upload` (400): the store got no usable part. A PUT was skipped, failed, sent
    added headers, or hit egress policy (see `asset_download`). A blocked PUT means no shell: inline
    `data` under 100KB, else the app.
  - `Upload upl_… failed:` with `Corrupt JPEG data`, `premature end of data segment`,
    `bad Huffman code`, or `libpng read error`: confirm the file opens under its content type; check
    for a truncated or re-encoded body, a missing part, or a wrong `file_size`.
- A HEIC photo uploads as is (`content_type: "image/heic"`): do not convert it.
  `Unhandled image format` lists what `kind: "image"` accepts; convert any other type locally.
- Without a shell, the user uploads at app.scenario.com (unattended: report and stop); continue from
  the asset id.

Filing is part of delivering:

- `collection_create` takes a name and the scope pair only: it silently ignores `asset_ids`. Add
  them with `collection_add_assets`.
- Any number of ids, batched by 49, duplicates skipped. Results separate `already_present_asset_ids`
  from `added_asset_ids`.
- After a failure, resend the whole list.
- Confirm from that reply: `search` `filters={"collection_ids": [...]}` lags on a fresh write.
- `asset_add_tags` is additive, one `asset_id` per call. A tag already present returns 400
  `Duplicated tag`: read `tags` via `assets_get_bulk`, then send only missing ones.

Reusable templates and reference content follow the
[shared asset lifecycle](references/shared-assets.md): uploading and filing never publish. Publish
only through a supported operation; verify public access before recording public ids.

## Errors and recovery

- **`context_missing`**: nothing resolved. `teams_list`, `projects_list` if necessary.
- **`context_ambiguous`**: scope omitted; `search`, `model_run`, and uploads never fill it. A reply
  naming one pair ("Resolved for you"): confirm, retry with both ids, no lookup. Several: the user
  picks.
- **403 Forbidden**: usually wrong scope, not missing; re-check the id pair. Not a member:
  [missing team](references/setup.md#missing-team). A private asset input reads only from its own
  project: ask which (unattended: the task's, else stop), then catalog `asset_copy` (write lane)
  with it as `project_id`, plus `asset_id` and `target_project_id`. Use the returned id. It copies
  only within one team.
- **403 naming a plan**: never retry; relay its upgrade step; switch models or tools only if the
  user (unattended: the task) agrees. `recommend` flags these `requires_plan_upgrade` (never run
  one) unless its response says gating is `_degraded`.
- **402 `payment_method_required`**: a Free team without a card: every CU-spending call is refused
  alike. Never retry or switch model, tool, or team. Relay
  [the card step](references/setup.md#payment-method-required): add one at
  https://app.scenario.com/settings/organization-plans; nothing is charged. Await the user's go
  (unattended: report and stop).
- **410 `has been retired`**: never retry. `details.replacementModelId`, when present, names the
  successor: rebuild the payload from its `model_schema_get` and `dry_run` it. Switch only once the
  user approves the swap and every changed value (unattended: the task, within its budget); else
  report and stop. Without one, `recommend` the capability.
- **429 with `details.actionName` = `parallel-custom-jobs`**: the per-team concurrency ceiling. Keep
  at most `actionLimit` jobs in flight: launch with `wait=false`, retire them with `jobs_wait`, then
  launch more. An immediate retry repeats the error. Refused with none of the batch in flight:
  report the rest and stop.
- **429 `custom-generation`, or naming a quota, plan limit, balance, or seat limit**:
  - `actionLimit` is the period's CU allowance (Free: 50 a day), `actionValue` what is consumed. A
    run priced above the gap is refused: a low `actionValue` means this payload costs too much, not
    that credits ran out.
  - Stop the batch, `dry_run` the payload, offer a cheaper member or fewer outputs, or report the
    reset or upgrade (unattended: report and stop).
  - A per-user cap goes to the team admin; a seat-cap error can also block uploads. Never change
    billing or membership yourself.
- **429 `Too Many Requests. Please, wait N seconds` (`remainingSeconds`)**: Relax mode, which only
  this refusal reveals: the plan's CU are spent, so every job waits.
  - The wait scales with cost: a heavy job (high effort, long video) can stay locked while a cheaper
    one runs. Any member's job restarts the team's wait; waits lengthen as the team generates. A
    refused attempt is free. No tool documenting the wait: call it unknown.
  - Stop the batch; never re-submit a payload inside its `remainingSeconds`. Offer a CU top-up (it
    ends Relax mode at once) or an upgrade; else a cheaper payload (`dry_run` it first), fewer
    outputs, or a later run (unattended: report and stop, never relaunch).
  - Rules and plan caps:
    [Relax Mode](https://help.scenario.com/articles/2332232342-relax-mode-keep-generating-after-your-compute-units-run-out).
- **Other 429, including an unfamiliar `actionName`**: never infer behavior from the name; run
  `diagnostics_run` in the same scope, then report it.
- **Transport error on `model_run` (no HTTP status)**: the request may have landed: run `jobs_list`
  before any re-run, or a lost response bills twice. A `dry_run` retries safely.
- **400 `Cannot cancel this type of job`**: `job_cancel` rejects most generation jobs: plan batches
  with no abort path.
- **404 on `asset_get`**: a guessed or mistyped id: re-read `assetIds` off the `jobs_wait` or
  `job_get` row, never retry.
- **400 `At least one of query, filter, image, or images must be provided`**: `search` never lists
  bare. A newest-first asset listing is `target="assets"`, `filter="createdAt EXISTS"`,
  `sort_by=["createdAt:desc"]`.
- **`recommend` client-side timeout**: it can run over a minute. Wait or re-call; never fall back to
  `search` for a capability.
- **`recommend`: `Provide a prompt describing the task…`**: re-send the need as `prompt` (other keys
  are silently dropped), plus `capability` when known.

## Common mistakes

- Pricing a later step with a placeholder id (`asset_placeholder`): file ids resolve before pricing,
  so the `dry_run` returns 404. Quote it from `recommend`, then `dry_run` once the real asset
  exists.
- A bare value where the schema says `array: true`: silently dropped, so the run ignores your
  reference or LoRA. `asset_get` on the output echoes what the run consumed
  (`metadata.referenceImages`, `parentId`).
- Ignoring `recommend`'s `next_step.type`:
  - `no_match`: stop, even with ranked partial options. Explain `unmet_requirements` and
    `suggested_action`; never silently relax requirements. No schema check or dry run overrides it.
  - `ask_user`: present the options; the user's pick wins (unattended: the task, else `proceed`).
  - `proceed`: prefer `specialty.model_id`, else the first `ranked` entry not marked deprecated in
    its `caveats`, `tradeoff`, or `explanation`. Confirm the pick's `caveats` that change the result
    or need a missing input (unattended: the task, else a named default, else the next eligible
    entry the task satisfies, else report and stop). Seed `parameters` with its `suggested_inputs`,
    dropping keys the schema lacks; never rename them to near matches.
- Debugging blind: the `diagnose` MCP prompt returns trace ids, as does `diagnostics_run` with the
  failing call's scope pair and any `mcpt_` ids as `observed_trace_ids`.
- Guessing a file field's name: 400 `Input image is required` (or `referenceImages`, `startImage`,
  `frontImage`, `video`: each model names its own) means the payload lacks the schema's `required`
  field. Copy it verbatim. A URL there reads as missing.
- Feeding an image field a video, audio, or 3D asset: 400 `Unhandled image format` lists the
  accepted types. `asset_get` reports its `mimeType`; pass a clip's `firstFrame` id instead.
- `filters.kind` on `search` with `target="models"`: a 400 `"kind" is not a filterable field`.
  Narrow models by `filters.type` (architecture) or `tags`, or `recommend` a capability.
- Filtering `models_list` by `type` without `privacy: "public"`: a 400 says so. A private listing
  narrows by `status` or `modality`, or goes through `search` (private by default).
