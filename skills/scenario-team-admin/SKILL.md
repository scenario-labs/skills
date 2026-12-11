---
name: scenario-team-admin
description: "Use when administering a Scenario team from an agent through MCP: restricting which models a team or project can run (model access control, allowlist, blocklist), inviting or removing team and project members, changing roles, capping a member's Creative Unit spend, creating or deleting projects, auditing API keys and their roles or scopes, or attributing consumption per user or model. Keywords: governance, model control, consumption cap, spend limit, API key hygiene, team admin, enterprise."
license: MIT
---

# Scenario Team Administration

## Overview

Every tool here is catalog-only: `scenario_tools_search` returns the schema and lane, and
`scenario_tool_execute_read` / `write` / `delete` runs it with `{name, parameters}`, scope ids
inside `parameters` (see the `scenario` skill). None takes `dry_run`: list, then confirm.

Two facts decide most failures:

- the identity: team-level model access, caps, and project creation need a human team admin over
  OAuth and refuse API keys; roles and invitations also accept a team-scoped key with
  `team.members.manage`;
- the list mode (`model_access_get` returns it): the same model-access edit means opposite things in
  blocklist and allowlist mode.

One team and one project reachable is the scope. Otherwise use the task's pair, else stop and list,
per the `scenario` skill. If a sibling skill named here is missing from your available skills, load
it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Quick reference

| Task                 | Tool                                                                | Lane                       | Notes                                                                                |
| -------------------- | ------------------------------------------------------------------- | -------------------------- | ------------------------------------------------------------------------------------ |
| Read model access    | `model_access_get`                                                  | read                       | Mode and active lists; `include_models` lists per-model `access` (OAuth team admins) |
| Change model access  | `model_access_update`                                               | write                      | `level` `team` or `project`; exactly one of `add_models`, `remove_models`            |
| Team roster          | `team_members_list`                                                 | read                       | Members and pending invitations                                                      |
| Invite               | `team_members_add`                                                  | write                      | 1 to 32 `emails`, `role`; optional `max_consumption`, `project_ids` (on acceptance)  |
| Roles and spend caps | `team_members_update`                                               | write                      | `member_ids` 1 to 32; `role` and/or `max_consumption`                                |
| Remove from the team | `team_members_remove`                                               | delete                     | Also withdraws invitations; access ends immediately                                  |
| Project roster       | `project_members_list`, `_add`, `_update`, `_remove`                | read, write, delete        | Roles `admin` (Owner), `editor` (Contributor), `reader` (Viewer)                     |
| API keys             | `api_keys_list`, `api_key_get`, `api_key_update`, `api_key_delete`  | read, write, delete        | Project scope; `api_key_create` returns the portal link and nothing else             |
| Projects             | `project_get`, `project_create`, `project_update`, `project_delete` | read, write, write, delete | Create needs a team admin over OAuth and counts against the plan's project limit     |
| Who spent what       | `usage`                                                             | read (default tools)       | Per-user and per-model consumption in the default response                           |

## Model access: read the mode before editing

`model_access_get` returns `models_management` and only the active list, never the inactive one.

- **Blocklist** (default): every catalog model runs except those on the team or project blocklist
  (the union blocks).
- **Allowlist**: a model runs only when on both the team and the project allowlist. An empty or
  unset project allowlist denies every model.

"What can I still enable" and "why can't project X run model Y" take `include_models: true` with
that `project_id`, for team admins over OAuth only. Each catalog model then carries `access`:

- `team`: `enabled` or `disabled`.
- `project`: `enabled`, `disabled`, or `locked_by_team` (the team list excludes it: add it at team
  level first).
- `override`: the team allows it, the project does not: add it at project level.

Filter with `privacy` (`public` by default, `private` for the team's own models), `modality`,
`capability`, and `access_status: "disabled"` (unusable in the project, else team-wide). Pass
`nextPaginationToken` as `page_token` until it is absent.

`model_access_update` edits the active list: `add_models` blocks in blocklist mode and allows in
allowlist mode. Read the mode first, every time.

- **Mode switch**: web app team settings only, never MCP. Locking a team to an approved set starts
  with the user flipping to allowlist. Unattended: stop and report the switch and the calls that
  follow it, block the named unwanted models at project level meanwhile, and say other projects stay
  open.
- **Narrowing**: in scope when the task states the target set. `remove_models` runs after the adds
  succeed, so the list never ends empty.
- **`level: "team"`**: team admin over OAuth; API keys refused.
- **`level: "project"`**: targets go in `projects` (1 to 200). Needs a team admin or the admin role
  on every one: one unauthorized project fails the whole call. A single-project key edits only its
  own project. `project_id` is tenant context, never the target.
- **Allowlist rules**: a project admin adds only models already on the team allowlist. Removing a
  base model from the team allowlist cascade-removes the trained models built on it. A team-level
  add validates every id: one unknown id fails the call.
- `updated: false` is a no-op, not an error.
- A blocked model disappears from what members can run. Running it anyway is a restriction error,
  not moderation (see `scenario-moderation`).

In allowlist mode a team-level add or removal hits every project's allowlist (`projects_updated`):
say so before the call. Unattended, make it only when the task allows a team-wide change, else stop
and report the add needed. Narrow a project afterwards only when the user asks; unattended, only
projects the task names.

## Members and spend caps

`team_members_update` takes `member_ids` from `team_members_list` and sets `role` (`admin` or
`member`), `max_consumption`, or both.

- **Cap**: Creative Units over the current billing period. Zero or more caps, `-1` is unlimited,
  `null` clears the override so the team-wide default applies.
- **Who**: roles take a team admin over OAuth or a team-scoped key with `team.members.manage`. Caps
  take a human team admin; a key is refused per member.
- Demoting the last admin fails.
- Bulk member tools report an outcome per member. On `status: "partial"`, call again with
  `remaining`.

`team_members_add` invites 1 to 32 emails at `role` (default `member`) and joins them to
`project_ids` on acceptance. `project_id` grants nothing. Outcomes per email: `invited`, `skipped`,
or `failed`, with a reason. An email already invited fails with `already invited`. A full team fails
each email with a `PlanLimitReachedError`; pending invitations take seats. Report both. Inviting
takes the same identity as role changes; a project-scoped key gets a permission error.

Cap invitees on the invite itself:

- `max_consumption` on `team_members_add` applies to every invitee on acceptance: zero or more caps,
  `-1` is unlimited, omitted leaves the team-wide default.
- An invitee who joined another way first keeps their existing cap.
- A cap sent through an API key never applies to an invitee joining as `admin`.
- An email already invited keeps its old invitation, cap, and projects: report it. A pending
  invitation has no member id, so `team_members_update` cannot change its cap, and the roster does
  not show its projects. Never withdraw it to recap: `team_members_remove` removes a member once the
  invitee accepts. After acceptance, cap it and add the project with `project_members_add`.
- `team_members_list` shows caps (`unlimited`, `max_consumption`) to a team admin over OAuth only.
  Members also carry this period's `consumption`, `remaining`, and `period {start, end}`. A pending
  invitation carries a cap only if its invite set one.

`project_members_add` takes `members` (1 to 32 user ids or emails, already on the team; emails need
`team_id`) and a required `role`.

Removal is the delete lane and immediate. `team_members_remove` ends access everywhere and withdraws
pending invitations; `project_members_remove` leaves team membership and other projects. List,
confirm the exact names, then remove; unattended, only members the task names.

## API keys

- `api_keys_list` and `api_key_get` are project-scoped: `id`, `api_key_id`, name, status, scope,
  role, projects, creation date, plus a `manage_keys_url`. Team-scoped keys appear only in the
  portal.
- `api_key_update` sets `role`: `admin`, `editor`, `reader`, or a `;`-separated scope list
  (`assets.read;models.run`). Name, status, and usage limits are portal-only; a limit needs an
  Enterprise plan and a human admin.
- `api_key_create` returns only the portal link: the secret shows once there and never enters the
  conversation (see the `scenario` skill on secrets).
- `api_key_delete` takes `key_id` (the `id` or `api_key_id`), is irreversible, needs a project
  admin, and refuses the session's own key. List, confirm the exact key, then delete; unattended,
  only a key the task names when exactly one matches.

## Projects

`projects_list` (default toolset) finds what exists; create only when nothing matches.

- **Create**: `project_create` takes `team_id`, `name`, and `privacy_mode`; a description needs a
  follow-up `project_update`. Human team admin over OAuth only. At the plan's project limit it is
  refused: report it, never delete a project to make room. Pass the returned `project.id` as
  `project_id` from then on.
- **Default project**: in a team with no projects, the API first creates one, which stays even when
  the call is refused. Check `projects_list` and offer to rename it with `project_update`;
  unattended, report it and change nothing.
- **Privacy**: `privacy_mode: true` limits non-admin members to their own assets and models; admins
  still see everything. Turning it off shows every member everything: confirm first; unattended,
  only when the task says so.
- **Update**: `project_update` changes only the fields passed: `name`, `description` (up to 2,000
  characters), `privacy_mode`, `avatar_asset_id`. Access, model lists, and credit caps live in the
  tools above or the web app.
- **Delete**: `project_delete` (delete lane, irreversible) takes `project_id` and removes the
  project's models, generation records, API keys, and memory. Confirm the name and id from
  `project_get` first. It is refused while anyone but the caller holds a project role or a key is
  attached: report who remains and ask. Never remove a member or delete a key to unblock it without
  a separate confirmation of each. The creator joins as Admin by default (`auto_join`), which blocks
  a delete by anyone else. Unattended, delete only a project the task names when exactly one
  matches; on a refusal, report and stop.

## Who spent what

`usage` (default toolset) returns CU totals, per-user `consumption` rows, per-model CU and job
counts, and per-asset-kind counts.

- **Dates**: always pass `start_date` and `end_date`. An undated call covers the last 31 days, not
  the billing period. `end_date` is inclusive: end a full period on its final millisecond
  (`2026-11-30T23:59:59.999Z`).
- **Scope**: `project_id` filters to one project. `scope: "team"` covers every project the
  credential reaches (OAuth still passes `project_id` as context); it cannot be combined with
  `project_ids`.
- **Ranking**: rank members by each row's `value`, the after-discount CU that sums to
  `totals.totalCU`. `total` is before discount.
- **Extras**: the per-day series (`include: ["usages.daily"]`, `["modelUsages.daily"]`) carry no
  user dimension. `nsfwUsages` adds moderation totals, `activity` the raw event log.
- Never attribute spend by adding up your own calls.
- Before capping, read each member's `consumption` in `team_members_list`, not
  `consumption_limit_get` (the caller's own). Both are CU over the billing period; a cap below a
  member's spend stops them at once.

## Worked example: lock a project to approved models and cap the contractors

1. `scenario_tools_search` with `query="model access"`, then `query="team members"`: schemas and
   lanes.
2. `scenario_tool_execute_read` with `name: "model_access_get"`,
   `parameters: {"team_id", "project_id"}`. In blocklist mode "only these three models" is not
   expressible: ask the user to switch to allowlist in the web app, then re-read. Unattended, log
   the gap and the calls below, block the models the task names as unwanted at project level, and
   stop.
3. In allowlist mode, compare the three ids with `team.models` and `project.models`. For ids missing
   from the team list: `scenario_tool_execute_write` with `name: "model_access_update"`,
   `parameters: {"team_id", "project_id", "level": "team", "add_models": [<missing ids>]}`. This
   needs a team admin over OAuth and lands the ids in every project: tell the user first.
   Unattended, unless the task allows a team-wide change, stop and report the missing ids. Once the
   team list holds all three: `level: "project"`, `projects: [<project id>]`, add any still missing,
   then remove every other id on `project.models`.
4. `scenario_tool_execute_read` with `name: "team_members_list"`: the contractors' member ids and
   `consumption`. `scenario_tool_execute_write` with `name: "team_members_update"`,
   `parameters: {"team_id", "project_id", "member_ids": [<ids>], "max_consumption": 2000}`. On
   `status: "partial"`, call again with `remaining`. A contractor not yet on the team is invited
   capped in one call: `team_members_add` with `emails`, `max_consumption: 2000`, and
   `project_ids: [<project id>]`.
5. `scenario_tool_execute_read` with `name: "api_keys_list"` for the project. Narrow a render-farm
   key running as `admin` with `api_key_update`, `role: "assets.read;models.run"`. Delete a key
   nobody can account for only after the user confirms it by name.
6. Confirm: `model_access_get` with `project_id` shows the project list `configured` with the three
   ids. `team_members_list` shows each contractor's cap and, later in the period, their
   `consumption` and `remaining`.

## Related skills

- `scenario-admin-analytics`: when spend questions need CU consumption by model, user or project,
  exports or reports.
- `scenario-task-tracking`: when a project attributes Creative Units to tasks and a billed call is
  refused.
- `scenario-delete-restore`: when deleted assets or models must be restored.

## Common mistakes

- Editing model access without reading `models_management`: `add_models` blocks in one mode and
  allows in the other.
- Locking a team to a short list in blocklist mode: that is an allowlist job, switched in the web
  app.
- Treating an unset project allowlist as inheriting the team list: in allowlist mode it denies every
  model.
- Adding a model team-wide in allowlist mode as if it touched one project: every project gains it.
- Team-level model access, caps, or project creation through an API key: refused by design.
- `arguments` instead of `parameters` on the executor: dropped silently, surfaced as a scope error
  (see `scenario`).
- Setting caps through `team_members_update` with a `team.members.manage` key: it changes roles, not
  caps.
- Inviting now and capping after acceptance: pass `max_consumption` on `team_members_add`.
- An undated `usage` call read as the period's spend: it covers the last 31 days. Pass both dates
  and rank by `value`.
- Expecting `api_keys_list` to show team-scoped keys: they exist only in the portal.
- Passing `project_id` to `team_members_add` to grant project access: `project_ids` grants.
- Deleting a key or removing a member without listing and confirming first: the delete lane is
  irreversible, and `api_key_delete` refuses the session's own key.
