# Skills manifest

Two files at the repository root, with different readers:

- `skills-manifest.json` is generated, and it is the one file a consumer reads. It lists every skill
  with what a catalog needs, so no consumer walks the tree with its own rules.
- `scenario-agent.json` is edited by hand, and only the generator reads it. It says which skills the
  Scenario agent does not run, which becomes each entry's `scenarioAgent` field.

The Scenario agent is the agent built into the Scenario app. The file and the field carry its role,
not its product name, so a rename of the product breaks no consumer.

[AGENTS.md](../AGENTS.md) "Adding a skill" says when to edit `scenario-agent.json`.

## Reading it

- Read it at a release tag, where it lists what that release ships:
  `https://raw.githubusercontent.com/scenario-labs/skills/skills-vX.Y.Z/skills-manifest.json`. On
  `main` it also lists unreleased skills.
- `schemaVersion` is `1`. It rises only when a field is removed or changes meaning, never for a new
  field, so ignore the fields you do not know.
- `groups` holds the `skills.sh.json` groupings in order, each with its `title` and `description`.
- `skills` holds one entry per skill, in grouping order, then in the order within its grouping:

| Field           | Means                                                                    |
| --------------- | ------------------------------------------------------------------------ |
| `name`          | The `name` of the SKILL.md frontmatter, equal to the folder name         |
| `description`   | The `description` of the SKILL.md frontmatter                            |
| `group`         | The `title` of the skill's grouping, one of `groups`                     |
| `path`          | The skill folder, from the repository root, with forward slashes         |
| `expert`        | `true` for an expert tool, under `skills/dcc/` or `skills/game-engines/` |
| `scenarioAgent` | `true` when the Scenario agent runs the skill                            |

- `expert` and `scenarioAgent` are separate facts. An expert tool drives software on the user's
  machine and imports its family lead's `scripts/`, so `skill_get` never serves one.
  `scenario-agent.json` excludes their folders today, which is why every expert tool reads
  `scenarioAgent: false`.

## Generating it

- `pnpm skills-manifest` (`scripts/generate-skills-manifest.mjs`) writes the file. Never edit it by
  hand. The pre-commit hook regenerates it, and `pnpm skills-manifest:check` fails validation and CI
  when it is out of date.
- It has three sources:
  - each skill's SKILL.md frontmatter, for `name` and `description`;
  - `skills.sh.json`, for `groups`, `group`, and the order;
  - `scenario-agent.json`, for `scenarioAgent`.
- `scenario-agent.json` is the whole rule for `scenarioAgent`, and the generator adds none of its
  own:
  - `excludedFolders` lists folders whose every skill the Scenario agent does not run: the expert
    tools, under `skills/dcc` and `skills/game-engines`;
  - `excludedSkills` lists the other skills it does not run, by name;
  - the Scenario agent runs every skill neither list covers, a new one included.
- When adding a skill:
  - a new expert-tool family under an excluded folder needs no edit;
  - a core skill that needs software on the user's machine joins `excludedSkills` in the PR that
    adds it. Blender is the usual case.
  - Any other exclusion is the call of the team behind the Scenario agent: a skill can be out of its
    reach for a reason its text does not show.
- The generator fails on a folder holding no skill, a name that is no skill, a skill an excluded
  folder already covers, and a duplicate.
