# Listing and install commands

How skills.sh, the installer picker, and the install commands work. [AGENTS.md](../AGENTS.md)
"Adding a skill" holds the checklist; this file holds the mechanics.

- `pnpm groupings` proves `skills.sh.json` valid, not that skills.sh has applied it.
  - Per the [customize docs](https://www.skills.sh/docs/customize), the directory reads the file
    only after its telemetry has seen the repository: in practice, after a fresh
    `npx skills add scenario-labs/skills` run with telemetry enabled.
  - Repo pages are cached, so the skill content on
    [the repo page](https://www.skills.sh/scenario-labs/skills) trails `main` by hours.
  - Ungrouped listings appear under "Other skills". `notGrouped` controls their position, not their
    visibility.
- `pnpm manifest` (`scripts/generate-plugin-manifest.mjs`) generates
  `.claude-plugin/marketplace.json` from `skills.sh.json`, the single source of truth. Never edit
  the manifest by hand. `pnpm manifest:check` fails validation and CI when the two drift; the
  pre-commit hook regenerates the manifest.
  - The manifest gives the `npx skills add` picker its group headers. The skills CLI groups the
    picker by the manifest's plugin entries and never reads `skills.sh.json`, which only drives the
    skills.sh repo page.
  - Plugin names carry a two-digit position prefix (`01-getting-started`, shown as "01 Getting
    Started"), because the picker sorts group names alphabetically. The prefix makes it follow the
    `skills.sh.json` order, so inserting or merging a grouping renumbers the plugin ids on
    regeneration. Before that, add the current names to `FORMER_NAMES` in the generator: they become
    the manifest's `renames`, which moves Claude Code users to the new ids. claude.ai accepts the
    list. When a grouping is retitled or merged, point its former names at the new slug.
    `pnpm manifest:check` fails on a former name that matches no grouping.
  - The manifest also makes the repo a plugin marketplace for Claude Code and claude.ai, one plugin
    per grouping. See [Plugin marketplace](#plugin-marketplace).
- Install commands:
  - `npx skills add scenario-labs/skills` opens a picker with nothing preselected, so a reader who
    runs the bare command and hits enter installs nothing. The README says so on the command.
  - The README does not offer `--skill "*"`: it takes every skill, the expert tools included, and an
    agent loads every installed skill's description at startup.
  - The README Install section leads with a default command that writes out every core skill, then
    points to `INSTALL.md`.
  - `INSTALL.md` holds one command per role and one per goal. A role command is a base of `scenario`
    plus the troubleshooting skills, the role's lead skills, and the siblings they name in
    backticks, one level deep (transitively would pull in nearly everything). A goal command is
    `scenario`, the goal's lead skills, and their siblings.
  - Roles are the complete taxonomy; goals are shortcuts for readers who think in outcomes. Both
    stay in `INSTALL.md`, not the README, so every curated command sits in one checked file.
  - `pnpm readme` checks that every install command passes all its names after one `--skill` (the
    CLI collects names up to the next flag) and names only real skills. It checks that the default
    lists exactly the core skills, and that each family README's command lists exactly its family.
  - Until the skills CLI can install a group from the command line
    ([#192](https://github.com/scenario-labs/skills/issues/192)), `pnpm readme` also fails when a
    core skill sits in no `INSTALL.md` role command, or when a role's or goal's "N skills." count
    disagrees with its command.
  - A skills.sh pack URL (`npx skills add https://skills.sh/p/<id>`) is the only install that
    preselects a set. Packs are created manually on skills.sh behind a Vercel sign-in (no CLI or
    API); pack links belong in README.md's Install section.

## Plugin marketplace

claude.ai has no `npx skills add`. Its users add this repository as a marketplace, with the steps in
the README's Install section. What it needs, checked on claude.ai on 2026-12-27:

- **Names**: lowercase letters, digits, and hyphens only. claude.ai refused all 25 plugins ("25
  plugins failed validation") while names held a dot (`01.-getting-started`). Claude Code accepted
  them, so `claude plugin validate` passing proves nothing about claude.ai.
- **Self-contained groups**: each core plugin lists `scenario` besides its own skills, since they
  link its shared references and name it for setup. The `npx skills add` picker then shows
  `scenario` in every core group.
- **Connector**: each core plugin declares the Scenario MCP server. Claude Code and claude.ai reuse
  a connection to the same URL instead of adding a second one. A URL with a query, such as
  `?toolsets=full`, counts as another server.
- **Descriptions**: no `<` or `>`. claude.ai strips them and shows a sync warning. `pnpm style`
  fails on one.
- **Expert tools**: listed, without the connector. They drive software the claude.ai sandbox cannot
  reach.

Releases attach no plugin ZIPs: an uploaded ZIP changes only when someone uploads a new one, while a
marketplace can sync.
