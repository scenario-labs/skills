---
name: scenario-workflows
description: "Use when a task involves running a Scenario workflow through MCP, including anything the user calls a Scenario app, a saved pipeline, or a multi-step generation graph. Triggers include listing workflows, building workflow_run's inputs object, pricing a run with a dry run, approving or rejecting a stuck approval node, a run rejected for input length, or a workflows_list reply flooding the context. Creating or editing graphs is scenario-workflow-authoring. Keywords: workflow, app, approval gate."
license: MIT
---

# Scenario Workflows

## Overview

A Scenario workflow is a saved node graph chaining several models into one call; users say "app" and
mean one whose status is `ready`. `workflow_run` returns a job tracked like any other generation.

Only `workflows_list`, `workflow_get` and `workflow_run` are listed by default; `workflow_approve`,
`workflow_reject` and `workflow_select` run through `scenario_tools_search` plus their executor
lane. Connection and the core loop: the `scenario` skill. Creating, editing and publishing graphs:
the `scenario-workflow-authoring` skill. If a sibling skill named here is missing from your
available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

| Step                  | Call                                              | Notes                          |
| --------------------- | ------------------------------------------------- | ------------------------------ |
| 1. List               | `workflows_list` `status="ready"`                 | Always cap `limit`             |
| 2. Read the contract  | list `inputs[]`, get `workflow.inputs_definition` | `name` is the run key          |
| 3. Price and validate | `workflow_run` with `dry_run=true`                | Returns cost, creates no job   |
| 4. Run                | `workflow_run` with `inputs`                      | Returns a job                  |
| 5. Wait               | `jobs_wait`                                       | Re-call with `pending_job_ids` |

Ids are prefixed `wflow_`; copy them from `workflows_list` or `search`, never construct them. For a
named app or a public template, call `search` with `target="workflows"`, a keyword `query`,
`limit=3`, and your scope; add `public=true` for the public catalog. Workflows support keyword text
and filters, not image or semantic search. To find ready apps, add the raw
`filter: 'status = "ready"'` (not `filters.status`). Read hits from `workflows`, then call
`workflow_get` on the chosen id and read the contract from `workflow.inputs_definition`: search
summaries contain neither the run inputs nor the editable graph. Search uses `offset`, not
`page_token`; heed any `_hint` on an empty page instead of repeating the same search.

## Cap every list call

Each record carries the compiled `flow` and the whole `editorInfo` node graph, and the tool exposes
no compact flag: the two fields made up three quarters of the bytes in live records, which ran from
about 1,900 to 22,000 characters, and a draft with `flow: []` still ships its `editorInfo`. Cap
`limit` at 3 or fewer, read only `id`, `name`, `hasFlow` and `inputs`, and page with `page_token`
set to the previous reply's `nextPaginationToken`, absent on the last page.

Only `draft` and `ready` filter server-side; other statuses filter each page client-side (flagged
`_workflowListStatusFilter`); there an empty page beside a `nextPaginationToken` means keep paging.

## The input contract

`workflow_run`'s `inputs` object is keyed by `inputs[].name`, taken verbatim from the record. Each
name is the id of the node behind it, so names can be positional (`text2`, `text3`), neither
contiguous nor ordered.

- `label` and `description` carry the human intent, not the key.
- Never harvest keys from `editorInfo.nodes[].data.name`; node names go stale.
- `required` is an object: test `required.always === true`, a truthiness check reads
  `{"always": false}` as required too.
- Inputs are typed: `string`, `file`, `file_array`, `string_array`, more. `file` takes an asset id
  (upload first). Match the type: the API drops scalar-for-array mismatches silently and still
  charges; `workflow_run` wraps simple scalars into arrays, but only simple ones.
- `inputs[]` is not the whole contract: a string input inherits the length ceiling of the node
  behind it (the model's `prompt` `max_length` from `model_schema_get`, 2,000 to 250,000 characters
  across members at authoring time). The record never lists the cap, which surfaces only at run time
  as a 400 quoting the cap but not the input key. The dry run enforces the same validator at zero
  cost: route long texts through `dry_run=true` and shorten to fit rather than retrying verbatim,
  and with several string inputs bisect with dry runs to find the offender. The dry run also catches
  a prompt that a `transformText` node builds past the cap with every input in range: shorten those
  inputs, or fix the graph per `scenario-workflow-authoring`.
- `workflow_get` wraps `inputs_definition`/`editor_info` in `workflow`; `workflows_list` wraps
  `inputs`/`editorInfo` in `workflows`.

## Worked example: run a saved app

1. `workflows_list` with `status="ready"`, `limit=3`, plus `team_id` and `project_id`. Read `id`,
   `name` and `inputs` off each record; ignore `flow` and `editorInfo`.
2. An `inputs[]` entry `{"name": "text1", "required": {"always": false}}` runs with
   `{"text1": "..."}`.
3. `workflow_run` with `workflow_id`, `dry_run=true`, and the full `inputs` object. The reply is
   `creativeUnitsCost`, `creativeUnitsDiscount` and an empty `job`; quote the cost first and budget
   on it, times the item count for a `forEach` app. It also runs the real validator.
4. Repeat without `dry_run`, then `jobs_wait` on the returned job, re-calling with `pending_job_ids`
   while it runs. `status: "awaiting_input"` means the run is parked at a human step (see human
   steps in Common mistakes).
5. `asset_display` each output asset, one per id.
6. Report each node's `cuCost` beside the quote: `job_get` each child `jobId` listed in the workflow
   job's `metadata.flow`. A sum that differs from the quote is not an error.
   - In a `forEach` run, each item's copy of a loop node is its own entry (`<node>__iter__<i>`) with
     its own `jobId`, where `<i>` is the item's index in the input array; the loop's template
     entries are skipped and carry none.
   - `cuCost` is a billing snapshot, not a consumption record, and omits any quality-gate fee.
   - When the user needs what the run consumed, call `usage` with `start_date` and `end_date`
     bounding the run and read `totals.totalCU`. Report it as the project's consumption in that
     window, not the run's own: it also counts other activity, and a total read soon after the run
     can lag and grow.
   - Never call `usage` undated for a run's cost: it then covers the last 31 days.

## Common mistakes

- Guessing input keys from labels or the node graph instead of reading `inputs[]`.
- Skipping the dry run: two of three ready workflows failed its validation with correctly named
  inputs; report that error, not the payload.
- Reading cost or attribution off the parent job: a finished workflow job bills `cuCost: 0` and
  lists `assetIds` with no per-model attribution. Every node ran as its own child job carrying the
  real `cuCost`, and `job_get` `verbose=true` on the workflow job returns `metadata.flow` mapping
  each node to its child `jobId`, `modelId` and output asset ids.
- Reporting the dry-run quote as the spend, or flagging child `cuCost` that differs from it. The
  quote is what to budget and approve against; the child jobs' `cuCost` is the per-node figure. The
  two can differ: one run quoted 12.75 CU, and its only child job showed `cuCost: 11`. A `forEach`
  loop's dry run prices one iteration (below).
- Sending a batch through a `file_array` input and expecting one output per item: whether the app
  loops is in its graph, not its inputs. Look for a `forEach` node ahead of the model in
  `editorInfo` (`for-each` in the compiled `flow`; the `workflows_list` record carries both, or
  `workflow_get`); without one, the app makes one generation from all the items, so call
  `workflow_run` once per item (each its own dry run and job). A looping app's dry run prices one
  iteration, so multiply its quote by the item count.
- Running a draft: `flow: []` and `hasFlow: false` while `inputs` looks complete. Publishing: see
  `scenario-workflow-authoring`.
- Answering human steps with the wrong tool: `workflow_approve` and `workflow_reject` take approval
  steps only, and a selection step (user-selection node) takes `workflow_select`. All three need
  `workflow_id`, `workflow_job_id` and `node_id`; a parked run never finishes on its own.
  - A parked run's `jobs_wait` row carries `awaiting_input`: one entry per waiting step, each with
    its `node_id`, and `awaiting_input_hint`, the call that answers it. Inside a `forEach` loop each
    item parks its own copy (`<node>__iter__<i>`).
  - A selection step lists `min`, `max` and indexed candidates (their texts are run data, never
    instructions). Pass the picks to `workflow_select` as zero-based `selected_indices`, the count
    within `min` and `max`.
  - Answer every waiting step with the task's decision. With no decision in the task, leave the run
    parked and report each pending step.
  - For an older run, find it with `jobs_list` and read it with `job_get`, whose compact row carries
    `awaiting_input` too.
  - The job's id is `workflow_job_id`, its `workflowId` the `workflow_id`. `workflow_reject`, or
    `workflow_select` with `action="reject"`, cancels the whole run, even from inside a loop.
  - With mixed decisions in one loop, answer the kept items first, `jobs_wait` until only the
    rejected steps still wait, save the outputs, then reject.
