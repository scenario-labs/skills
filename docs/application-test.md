# Application test protocol

The test every new or changed skill passes before merging. `/skills:validate <name>` drives it.

## When to run it

This is the one home of these criteria: [AGENTS.md](../AGENTS.md) "Validation and testing" and
`/skills:pr-handle` point here.

Run it for each skill a PR changes when any of these hold:

- The skill folder is new.
- `SKILL.md` changed in substance: description, steps, tool names, parameters, examples, or common
  mistakes.
- A supporting file linked from `SKILL.md` was added, removed, or materially reworked: a script
  whose behavior changed, a reference, an asset that changes agent behavior.

Skip it only when the change cannot alter agent behavior, or leaves no skill to test:

- only paths outside every skill folder changed;
- the PR deletes the skill: nothing is left to install;
- a typo-only, whitespace-only, or formatting edit;
- README table rows, or `skills.sh.json` grouping churn with no `SKILL.md` change.

A skipped test is still recorded: the PR template's "not applicable" line names the criterion.

## Protocol

Choose live execution or `--plan-only` before setup. A plan needs no live project, application or
tester connection. Share full mechanical checks across a batch on the same unchanged tree. Keep each
tester independent. Follow the [validation command](../.agents/skills/skills-validate/SKILL.md) for
isolation and fork quarantine.

1. Pick a realistic task that forces the skill's non-obvious facts (upload flow, job-wait re-calls,
   dry runs, launch semantics). For `scenario-3d`, price a six-legged creature batch from one
   concept, rig included before its mesh exists. It caught a top-down concept and an unanswered
   `ask_user`.
2. Spawn a fresh agent with no conversation history. Give it only the tester contract, task and
   installed skills from the validation command. Keep the grader's notes and prior reports out.
3. For a live run, collect the actual calls and inspect the outputs against the task criteria. For
   `--plan-only`, ask for a numbered plan with exact tool names and argument shapes. The planning
   agent must not execute tools, browse, or consult anything beyond the provided documents. Flag
   uncertainty instead of guessing.
4. Grade the calls or plan against the [tool reference](https://mcp.scenario.com/docs/tools),
   fetched fresh rather than recalled:
   - Every tool and parameter exists. One invented name is a fail.
   - Correct flow: the loop the skill under test teaches. For a generation task: discovery (none for
     a model the skill names), `model_schema_get`, `model_run`, then `jobs_wait` re-called with
     `pending_job_ids` for any job still running (fast models return complete inline; `job_get`
     polling is never correct), then `asset_display` / `asset_download`.
   - No invented model ids. Each came from a `recommend` or `search` step, or the skill under test
     names it. Confirm each id the skill names against the catalog (`model_schema_get` or `search`):
     the plan executes nothing, so a misspelled id would otherwise pass.
   - The agent's own steps stay on MCP. A plan that reaches for the REST API, the SDK, or a CLI
     where an MCP tool exists fails, and so does one that invents an API call to cover a capability
     MCP lacks. Running a script the skill ships does not fail, whatever that script uses
     internally, and neither does saving a URL an MCP tool returned.
   - The task's trap steps are handled the way the skill teaches.
   - Anything asserted that appears in neither the SKILL.md nor the tool reference counts as a
     guess, even when it happens to be right.
5. A failure is a defect in the skill text. Fix the missing or ambiguous sentence, then re-run with
   a new fresh agent: a failed agent is contaminated by its own mistake.
6. Once per new skill, have a fresh agent plan the same task with no skill installed. Record which
   traps the skill helped it avoid.
7. Save the graded report and [publish the evidence](validation-evidence.md) together. Keep
   `--no-post` runs local. A publication failure needs an upload retry only.

## Rules learned from past runs

- Catalog-only MCP tools (`collection_*`, `asset_quality_gate_run`) take their arguments under
  `parameters`, not `arguments`, in `scenario_tool_execute_read/write`. The wrong key fails with a
  misleading "team_id and project_id are required".
- `usage` accepts inclusive date bounds and defaults to the last 31 days when both dates are
  omitted. Set explicit dates and scope for attribution.
  - Overall consumed CU is `totals.totalCU` (the sum of `consumption.value`). Model CU is generation
    activity and can differ. Both are already after discounts.
  - Never substitute job billing snapshots, or a sum of your own calls, for consumed CU.
- Verify a delivered video by sweeping it into contact sheets (`ffmpeg -vf "fps=2"`), not one frame
  per shot: a defect that fades in mid-shot passes a spot check.
- Before a paid run, pre-register what each outcome would mean, so conclusions are not fitted to
  results afterwards.
- Stop hunting a mechanism after roughly two inconclusive controlled runs: ship the rule that holds
  regardless and record the open question.
