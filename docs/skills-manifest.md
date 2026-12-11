# Skills manifest

`skills-manifest.json`, at the repository root, lists every skill. A consumer builds its catalog
from this one file, without walking the tree. [AGENTS.md](../AGENTS.md) "Adding a skill" says when
to edit its sources.

## Reading it

- Read it at a release tag, where it lists what that release ships:
  `https://raw.githubusercontent.com/scenario-labs/skills/skills-vX.Y.Z/skills-manifest.json`. On
  `main` it also lists unreleased skills.
- `schemaVersion` is `1`. It rises only when a field is removed or changes meaning, never for a new
  field, so ignore the fields you do not know.
- `groups` holds the `skills.sh.json` groupings in order, each with its `title` and `description`.
- `skills` holds one entry per skill, in grouping order, then in the order within its grouping:

| Field         | Means                                                                    |
| ------------- | ------------------------------------------------------------------------ |
| `name`        | The `name` of the SKILL.md frontmatter, equal to the folder name         |
| `description` | The `description` of the SKILL.md frontmatter                            |
| `group`       | The `title` of the skill's grouping, one of `groups`                     |
| `path`        | The skill folder, from the repository root, with forward slashes         |
| `expert`      | `true` for an expert tool, under `skills/dcc/` or `skills/game-engines/` |
| `genie`       | `true` when Genie, Scenario's in-app agent, runs the skill               |

- An expert tool drives software on the user's machine and imports its family lead's `scripts/`. So
  `skill_get` never serves one, and its `genie` is always `false`.

## Generating it

- `pnpm skills-manifest` (`scripts/generate-skills-manifest.mjs`) writes the file. Never edit it by
  hand. The pre-commit hook regenerates it, and `pnpm skills-manifest:check` fails validation and CI
  when it is out of date.
- It has three sources:
  - each skill's SKILL.md frontmatter, for `name` and `description`;
  - `skills.sh.json`, for `groups`, `group`, and the order;
  - `genie.json`, for `genie`.
- `genie.json` lists, under `excluded`, the core skills Genie does not run. Every other core skill
  is `genie: true`, a new one included.
  - List a new core skill there, in the PR that adds it, when it needs software on the user's
    machine. Blender is the usual case.
  - Any other exclusion is the Genie team's call: a skill can be out of Genie's reach for a reason
    its text does not show.
  - The generator fails on a name that is not a core skill, or listed twice.
