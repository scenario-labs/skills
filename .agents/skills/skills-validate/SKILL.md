---
name: skills-validate
description: Use when explicitly asked to run a live or plan-only application test for a published Scenario skill.
license: MIT
metadata:
  internal: true
argument-hint: <skill-name> [--pr <number>] [--plan-only] [--task "..."] [--no-post] [--keep]
disable-model-invocation: true
---

Validate the skill named in the invocation arguments by having a fresh agent do real work with it,
then report where that agent got stuck. A defect here is a defect in the skill text, never in the
agent.

Flags: `--pr <number>` targets a PR instead of detecting one, `--plan-only` runs the zero-cost
planning protocol from docs/application-test.md instead of live generation, `--task "..."` supplies
the use case instead of writing one, `--no-post` stops before publishing anything, `--keep` keeps
the run directory.

Keep generations minimal and within the authorized budget. Read docs/application-test.md before
step 1.

## Identify the source before reading the skill

Use `gh pr view --json number,url,state,headRefName,headRefOid,isCrossRepository` on the current
branch. With `--pr`, supply that number to `gh pr view`. The GitHub MCP equivalent must establish
the same facts. Treat an automatically detected closed or merged PR as no PR. Distinguish a missing
PR from a lookup failure. Stop on unknown fork status.

- For a fork, follow the quarantine in step 1 of `.agents/skills/skills-pr-handle/SKILL.md`. Read
  from `refs/pr/$PR`, record `git rev-parse "refs/pr/$PR"` as the tested SHA, use only PR CI, and
  install with `git archive "refs/pr/$PR"`. Never run the working-tree setup below for a fork.
- Otherwise test the working tree. Record `git rev-parse HEAD`. Mark uncommitted inputs as local.
  Never attribute them to a commit.
- For a PR, match the tested SHA to `headRefOid`. Keep work ahead of the PR local. Stop if the
  same-repository branch is wrong or a fork ref differs from the requested head.
- State the target. For a PR without `--no-post`, check artifact access early using
  [Validation evidence](../../../docs/validation-evidence.md). Keep a local report if publishing is
  blocked.

## 1. Review the objective

Read the skill's `SKILL.md` and every file it links; `node scripts/lib/skills.mjs --dir <name>`
prints its folder, nested under `skills/dcc/` or `skills/game-engines/` for an expert tool. If no
skill has that name, list the close ones and stop.

State, in your own words: the objective (one sentence), the triggering conditions the `description`
claims, and the three to six non-obvious facts the skill exists to teach, the ones an agent would
otherwise guess wrong (upload flow, `jobs_wait` re-calls, `runs_as` wiring, dry runs, launch
semantics). Those facts are the traps the run has to spring.

## 2. Write a concrete use case

One realistic task, in the words a user would actually use, that forces at least three of those
traps and cannot be satisfied by generic MCP intuition (for an expert tool, generic knowledge of the
application; its budget counts application runs, not generations). Give it explicit success criteria
(which artifacts must exist, and what has to be true of them) and a hard budget (how many
generations, which of them may be `dry_run`). Print the task and the criteria before spending
anything. With `--task`, use the supplied task and still write the criteria.

## 3. Run the mechanical checks first

Run `pnpm spec`, plus `pnpm test` when the skill ships a script. Share full results across skills on
the same unchanged tree, including checks already run by `$skills-pr-handle`. Record the source and
result even on failure. Staged checks cannot stand in for the full suite. For forks use only the
PR's CI results for the tested commit.

## 4. Spin up the fresh agent

Build a run directory outside the repository. For trusted working trees use:

```bash
SKILL="<name>"
DIR=$(node scripts/lib/skills.mjs --dir "$SKILL")
RUN=$(mktemp -d "${TMPDIR:-/tmp}/skill-validate-$SKILL-XXXXXX")
# outside $RUN, where the tester may write its own result.json; mktemp makes it private (0600)
RESULT=$(mktemp "${TMPDIR:-/tmp}/skill-validate-$SKILL-result-XXXXXX")
mkdir -p "$RUN/.claude/skills" "$RUN/assets"
cp -R skills/scenario "$RUN/.claude/skills/"
case "$DIR" in
  skills/*/*/*) cp -R "${DIR%/*}"/scenario-* "$RUN/.claude/skills/" ;; # expert tool: its whole family
  *) cp -R "$DIR" "$RUN/.claude/skills/" ;;
esac
awk 'f; /^---$/ { if (++c == 2) f = 1 }' .claude/agents/skill-tester.md >"$RUN/contract.md"
```

Install `scenario` alongside each other skill. An expert tool brings its family because specialists
import the lead's `scripts/`. Write the task, budget, criteria and run path to `$RUN/task.md`.

- **Plan only**. Give a fresh agent the installed text, contract and task directly. Ask for a
  numbered plan with exact tool names and argument shapes. Disable tools, including shell and MCP.
  Supply placeholders for scope. Skip connection checks, machine selection and live setup below.
  Keep fork isolation in force. For a fork use only a separate process with tools disabled.
- **Live**. Collect missing decisions together before spending. Confirm the machine and application
  version for an expert tool. Only for Scenario calls, use the user's chosen team and project
  (`teams_list` and `projects_list` enumerate choices). Include those choices in the private task.
  Never let the tester pick. Without required scope or budget, report the blocker.

For live runs pick the strongest isolation available. For Scenario calls with the Claude Code CLI,
check `(cd "$RUN" && claude mcp list)`. Without the CLI use the subagent route below.

- **Separate process** (preferred, and a genuinely empty context) when that lists a connected
  Scenario server:

  ```bash
  GUARDS='{}'
  SETTINGS="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json"
  if [ -f "$SETTINGS" ]; then
    GUARDS=$(jq -c '{permissions: {deny: (.permissions.deny // []), ask: (.permissions.ask // [])}, sandbox: (.sandbox // {})}' "$SETTINGS") && [ -n "$GUARDS" ] || exit 1
  fi
  cd "$RUN" && claude -p --setting-sources project --settings "$GUARDS" \
    --append-system-prompt "$(cat "$RUN/contract.md")" \
    --allowedTools "mcp__<server> Read Write Edit Bash" \
    --output-format json "$(cat "$RUN/task.md")" < /dev/null | tee "$RESULT"
  ```

  Use the server name `claude mcp list` printed, normalized the way tool prefixes are: dots and
  spaces become underscores, so `claude.ai Scenario` is `mcp__claude_ai_Scenario`. The child never
  sees this repository. For a quarantined fork enforce step 1 of `skills-pr-handle` instead. Its
  scripts run only in the container.
  - Never add `user` to `--setting-sources`: a personal copy in `~/.claude/skills/` wins over the
    copy under test in `$RUN/.claude/skills/`. It also carries the user's plugins and hooks in.
    `--settings "$GUARDS"` brings back only the user's deny rules, ask rules and sandbox. An ask
    rule refuses the call, since nobody can answer.
  - claude.ai connectors load without it. A server added with `claude mcp add --scope user` does
    not: pass its definition with `--mcp-config <file>`, and keep that file outside `$RUN`.
  - After the run, check the child's session transcript. It must show the skill under test loaded (a
    `Base directory for this skill` line) or its `SKILL.md` read, and every such path must be inside
    `$RUN`. No such line, or a path outside, makes the run void.
  - `Edit` lets the tester fix its own run files; without it, it ships defects it already found.
  - `< /dev/null` keeps a stdin warning out of the JSON.

- **Local-only expert run** (the task makes no Scenario call): no server is needed. Drop
  `mcp__<server>` from `--allowedTools`, and name no team or project in the task.

- **Subagent** when the CLI is unavailable or the list has no connected Scenario server. Spawn a
  fresh agent with the contract, the task, and the run directory path (Claude Code can use its
  `skill-tester` agent). Isolation is weaker: it can still see repository context, which is why the
  contract tells it to ignore it. Never for a quarantined fork: `skill-tester` has a shell.

Record which isolation mode ran. For a new skill, include the one-time baseline from
docs/application-test.md. Use a separate fresh agent and the same task without the skill. Compare
plans without duplicating paid work.

## 5. Grade the run

Fetch https://mcp.scenario.com/docs/tools fresh rather than recalling it, then judge. With
`--plan-only`, judge the numbered plan by the same rubric: objective met asks whether the planned
calls would reach the criteria, and the evidence table stays empty.

An expert tool is graded against its lead skill's execution channels and the application's own
documentation instead of the tool reference: real names are the application's API, command, and UI
names for the version the skill targets, the correct flow is the lead's loop (channel choice, stage
gates, review renders or captures, audits), and the model-id and MCP bullets below do not apply.

- **Objective met.** The artifacts exist and satisfy the criteria from step 2. Open them; do not
  take the tester's word for it. For a mesh, create `$BUNDLE` (step 6) first, then build the 3D
  preview and look at it.
- **Real names only.** Every tool and parameter the tester used exists. One invented name is a fail.
- **Correct flow.** The loop the skill under test teaches. For a generation task that is discovery
  (none for a model the skill names), `model_schema_get`, `model_run`, then `jobs_wait` re-called
  with `pending_job_ids` for any job still running (fast models return complete inline, and
  `job_get` polling is never correct), then `asset_display` or `asset_download`. Skills built on
  other loops (workflows, training, reporting) are graded against their own.
- **No invented model ids.** Each came from a `recommend` step (a capability), a `search` step (a
  member known by name, or private), or the skill under test, which may name a model it targets.
  Confirm each id the skill names against the catalog (`model_schema_get` or `search`): a plan
  executes nothing, so a misspelled id would otherwise pass.
- **MCP for the agent's own steps.** The calls the tester made itself went through MCP tools.
  Reaching for the Scenario REST API, the official SDK, or a CLI in place of an MCP tool is a fail
  even when it produced the artifact, and inventing an API call to cover something MCP does not
  expose is a worse one: that gap belongs in the defects list. Running a script the skill ships is
  not a fail, whatever the script uses internally, and neither is saving a URL `asset_download`
  returned.
- **Traps handled** the way the skill teaches.
- **No guessing.** Anything asserted that appears in neither the SKILL.md nor the tool reference is
  a guess, even when it happens to be right. The tester's `guesses` and `friction` entries are the
  shortest route to the missing sentence.

Verdict: pass, pass with notes, or fail. Tie every defect to the exact line of SKILL.md to add or
change. After a fix, re-run with a new fresh agent: an agent that already failed is contaminated by
its own mistake.

## 6. Prepare the evidence

After the tester exits, create `BUNDLE=$(mktemp -d "${TMPDIR:-/tmp}/skill-evidence-XXXXXX")` outside
the run. Write `$BUNDLE/report.md` from the template below (`draft.md` for a 3D report). Copy only
reviewed evidence beside it. Follow [Validation evidence](../../../docs/validation-evidence.md) for
media, benchmarks, redaction and upload commands. Only the grader publishes. Never give GitHub
credentials to the tester.

- Keep only public content (AGENTS.md). Omit signed URLs, private paths, team and project details.
- Use filenames and public identifiers. For local-only work, say so and omit the three id columns.
- For `--plan-only`, label calls as planned, include the graded plan and leave the evidence table
  empty. Never present a planned result as an observation.
- **3D gate.** When the verdict rests on a mesh, including one from an earlier run, the report shows
  it: orbitable mesh, matched views, turntable, counts and import check. Without them the verdict is
  not publishable. Build them with `node scripts/preview-3d.mjs <model.glb> "$BUNDLE/<name>"` from
  the repository, then `report.md` with `node scripts/preview-3d.mjs --report "$BUNDLE"`
  ([3D: show the object](../../../docs/validation-evidence.md#3d-show-the-object)).
- For a rerun, state the earlier verdict, change and fresh result. Distinguish a fix from a retest.

## 7. Publish and verify

- **`--no-post`** overrides every destination. Print the report (for 3D, its `draft.md`) and local
  path. Upload nothing.
- **Selected issue**. Follow `scenario-report` for deduplication and redaction. Publish an issue
  artifact only after approval of the exact text and files. Return its verified URL.
- **PR**. Publish the report and its evidence together as `validation-<skill>-<live|plan>`. Return
  the verified artifact URL, tested SHA and verdict for the PR's Validation section.
- **No destination**. Ask whether to keep it here, save a file, use a named PR or report a defect on
  an issue. Apply the corresponding checks before publishing. Unattended, keep it local.
- **Blocked or partial**. Report the reason, any partial URL and the saved report path. Retry only
  the publication from saved files. Never spend credits again to fix an upload.

Keep `$BUNDLE` and `$RUN/assets/` even on failure. Unless `--keep` was passed, remove `$RESULT` and
the rest of the run directory after saving the report.

```markdown
## Skill validation: `<name>` (<verdict>)

Objective: <one sentence>
Use case: <the task, one or two sentences>
Run: <live|plan>, <separate process|subagent>, model <model>, <tested SHA or local>, <UTC timestamp>
Baseline or prior run: <what changed, when applicable>

### Mechanical checks

| Check     | Result |
| --------- | ------ |
| pnpm spec |        |
| pnpm test |        |

### End to end

| #   | Tool | Outcome |
| --- | ---- | ------- |

Objective met: yes/no. <one sentence on what the agent produced>

### Evidence

| Claim | Asset id | Job id | Model id | File |
| ----- | -------- | ------ | -------- | ---- |

<Caption and Markdown reference for each selected file, or benchmark table>
<3D: a "3D-PREVIEW <name>" line for each mesh, or "No mesh involved" (plans too)>

### Defects

1. `<skill folder>/SKILL.md:<line>` <what the agent got wrong> -> <the sentence to add or change>

### Re-run

`/skills:validate <name>` after the fix, with a fresh agent.

---

_Generated by <agent name and verified model>_
```
