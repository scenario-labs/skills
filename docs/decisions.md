# Decisions

The history and evidence behind rules in [AGENTS.md](../AGENTS.md). AGENTS.md states each rule; this
file records why, so a settled question is reopened only with new evidence.

## Word budget

The body caps (1000-word target, 2500-word hard cap) come from this repo, not from outside:

- Nothing outside this repo caps a body by word count. The spec says the body has "no format
  restrictions", and `skills-ref` validates a 200,000-word body clean.
- The widely repeated "5000 words" is a debugging remedy for a skill already behaving badly, not a
  budget.
- Anthropic states exactly one size rule, "keep SKILL.md body under 500 lines", and its own "Token
  budgets" section only restates it.
- A line count measures nothing stable here: prettier rewraps prose at 100 columns, and the largest
  body runs about 260 lines. The word cap binds well before 500 lines would, so no line cap is
  enforced.
- The one mechanism that bites is Claude Code's post-compaction re-attach. It keeps the first 5000
  tokens of each invoked skill from a 25,000-token pool shared across them. The pool fills from the
  most recently invoked, so older skills are dropped entirely once it overflows.
- At this repo's density, about 7 characters per word or roughly 1.75 tokens per word, 2500 words is
  near 4400 tokens. That sits inside the per-skill ceiling with margin for identifier-dense prose;
  past it, a body trades content for truncation.
- The cap is the guardrail and the target is the craft. The cap binds a handful of skills; what
  protects the shared pool is the mean, which the fan-out notice watches.

## Model ids and discovery

- Of the 64 tool-tagged Scenario-branded models, 61 report Scenario as provider. The three that
  report BFL are the FLUX upscale variants, upscaling being the one lane among them with
  competitors. Hence the provider check before calling an id a platform utility:
  `modelProvider: "Scenario"` on a `tool`-tagged model.
- `search` with `query="image edit"` returned 318 hits with nothing to choose between them. A skill
  that shipped that query had its member picked by reading marketing blurbs. Hence `recommend` for
  capabilities.
- `recommend` quoted 48.2 CU for a run that billed 55. Hence `dry_run` for the exact price.
- The rule first read "never name a generative model". Family skills already named their members,
  and a skill's author may want one model. In December 2026 it became "prefer `recommend`", with
  naming allowed for a model the skill targets or its author asks for.

## Unversioned skill names

A versioned name goes stale the day the next generation ships. It then forces either a breaking
rename or a pile of near-duplicate skills competing for the same trigger. It is the model-id rule
one level up.

## skills.sh groupings

Our groups were confirmed visible on skills.sh on September 22, 2026. The earlier failure is
recorded at [vercel-labs/skills#2136](https://github.com/vercel-labs/skills/issues/2136).

## No install-everything command

The README once offered `--skill "*"`. It takes every skill, the expert tools included, and an agent
loads every installed skill's description at startup: a reader who never opens a DCC tool carried 57
expert descriptions at the time. The default command names the core skills instead.

## No install commands in skills

The sibling-install sentence once carried `npx skills add scenario-labs/skills --skill <name>`. That
resolves the latest `skills` package and the repository's moving `main`. A marketplace scan flagged
skills carrying it as possibly loading code from an untrusted or mutable source (October 2026), and
the scan names no line, so that sentence is a suspect, not a proven cause.

- A pin cannot live in the skill: a skill cannot name the commit it ships in.
- `skill_get` serves the core skills from the connected Scenario MCP, with no local install. It
  returns markdown only and does not serve the expert tools, so the sentence also links the README's
  Install section. A link is not an instruction to run, and that section carries the pinned form.
- The pinned form `npx skills@<version> add scenario-labs/skills#<commit>` works: skills 1.7.4
  clones that commit and records it in `skills-lock.json` (checked in a container, October 2026). It
  lives in the README, where a person runs it.

## Plugin skills live in the plugin repository

`scenario-blender` was a core skill here until December 2026. It taught the Scenario for Blender
extension's local MCP server and nothing else, and now lives in
[the extension's repository](https://github.com/scenario-labs/blender-plugin).

- Every fact in such a skill comes from the plugin: its tool names, its limits, the behavior of each
  release. In the plugin's repository, one pull request changes a tool and the text that teaches it.
  Here, the skill followed the plugin from another repository and another release.
- It never fit this repository's surface. No step went through the Scenario MCP server, and it
  needed an application on the user's machine, so the Scenario agent could not run it.
- One home per plugin: a reader who installs the plugin finds its skill beside it.
- A skill that uses the plugin as one channel among others stays here. `scenario-blender-blockout`
  also runs headless, `scenario-blender-expert` routes all bpy work, and `scenario-3d` works through
  the Scenario MCP server.
- `scenario-photoshop` follows the same rule: it lives in the
  [Scenario for Photoshop plugin's repository](https://github.com/scenario-labs/photoshop-plugin),
  and the Photoshop expert skills here use the plugin as one channel.
- `scenario-after-effects` does too, in the
  [Scenario for After Effects plugin's repository](https://github.com/scenario-labs/after-effects-plugin).
  The After Effects expert skills here drive the application by script, not through the plugin.
- `scenario-godot` does too, in the
  [Scenario for Godot plugin's repository](https://github.com/scenario-labs/godot-plugin). That
  plugin has no local MCP server: its skill teaches the hand-off from hosted Scenario MCP to the
  plugin's dock. The Godot expert skills here run Godot itself.
- Those skills still name `scenario-blender`, and the sibling-install sentence beside the name sends
  an agent to `skill_get`, which does not serve it. Hence the note, as for an expert tool.
- `pnpm style` wants the repository link as well as the `skill_get` phrase: a core skill can already
  carry the phrase for an expert tool, which would pass a file that never says where the plugin's
  skill installs from.
- The check reads every markdown file a skill ships, not `SKILL.md` alone. The extension's MCP
  server is also named `scenario-blender`, and no pattern tells the server from the skill.
- It also fails if a listed skill gets a folder here again.

## Release tags

Releases through 0.37.3 tagged bare `vX.Y.Z`. That is because a `release-type: node` package gets
its component free from the `package.json` name, while `release-type: simple` has none to derive.
Setting `component` plus `include-component-in-tag` by hand produced the `skills-` prefix.

## AGENTS.md size

- Codex reads 32 KiB of `AGENTS.md` by default (`project_doc_max_bytes`) and silently drops the
  rest. `.codex/config.toml` raised it to 64 KiB, but Codex ignores that file in untrusted projects.
- In October 2026 `AGENTS.md` reached 43 KB, so an untrusted Codex session would stop reading inside
  the release notes, before the Codex attribution rules.
- Claude Code also warns about a memory file past 40,000 characters, at the default context size.
- The fix moved situational sections into `docs/` (31.6 KB left), dropped the override, and made
  `pnpm style` fail past 32 KiB.

## Video verification

A one-frame-per-shot spot check read clean at 10.5s on a clip whose artifact appears at 11.0s. Hence
contact sheets that sweep the whole clip.

## Validation artifacts

Of the 354 PRs opened September 1 through December 18, 2026 (UTC) and merged by December 19, 191 had
comments starting with `## Skill validation:`. Those 365 comments show where the old reporting
process added work:

- Reports on 54 PRs linked GitHub user attachments. Another 26 hosted evidence separately.
  [PR 505](https://github.com/scenario-labs/skills/pull/505#issuecomment-7640693368) needed both a
  GIF preview and a video link. A Markdown artifact can carry the video directly.
- On 75 PRs, two or more reports named the same skill.
  [PR 497](https://github.com/scenario-labs/skills/pull/497) had four planning reports as fixes
  landed. Version each skill's report under a stable name.
- Fourteen PR bodies linked an earlier report but omitted the latest report URL.
  [PR 505](https://github.com/scenario-labs/skills/pull/505) still pointed to the plan after the
  live test. Keep both modes visible and check their tested revisions.
- [PR 459](https://github.com/scenario-labs/skills/pull/459) had 14 reports for 14 skills. Each
  needs an independent tester. Full mechanical results can serve all tests on one unchanged tree.

Median time from opening to merge was 16.5 hours for the 101 PRs with one report and 49.9 hours for
the 90 with several. The latter also had more review threads (median three versus one). These
intervals include review and waiting time. They cannot measure the cost of a validation run.

## Lessons from 50 merged PRs

A review of the 50 PRs merged December 26 to 28, 2026 (#540 to #638) added or widened the rules
below. The last point is evidence for the application test.

- **Wait for the bot review.** 44 of 49 review threads led to a change. PRs #627 to #630, about
  13,800 added lines, each merged five seconds after leaving draft, so the bot reported them closed
  and reviewed nothing. Its warning on #630, a voice cloned with no consent rule, stayed on `main`.
  #637 waited three hours and got five valid findings.
- **Search all of `skills/`.** The false claim that `asset_download` defaults to PNG sat in about
  ten files. It took #575, #599 and #615 to remove.
- **A budget covers only the step it names.** Unattended testers with a training budget alone spent
  50 CU (#595) and 10.75 CU (#607) on generations nobody had budgeted.
- **Draft to 2300 words.** The rule covered expert tools only. 57 of 255 bodies were past 2400, and
  #609 had to reword #544, whose fix passed the cap once merged with `main`.
- **Merge the base only when needed.** #573 merged `main` 15 times.
- **A script fix brings its test.** #540, #541 and #542 fixed Blender scripts without one. #594 and
  #614 added them later.
- **Live tests find more than plans.** 53 of the 55 skills tested live in #627 to #630 and #637 had
  their text changed after the test. 17 of the 26 plan-only tests in #627 needed no fix.
