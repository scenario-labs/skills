# Unreal Engine Expert Skills

Agent skills that let Claude (Claude Code) or Codex drive Unreal Engine 5.9 the way the experts in
the best tutorials, conference talks and official documentation do. Unreal Engine 5.8 stays
supported as the secondary version: a line that applies only there says so. The method is the one of
[Blender Expert Skills](../../dcc/blender/README.md), [Maya Expert Skills](../../dcc/maya/README.md)
and [ZBrush Expert Skills](../../dcc/zbrush/README.md): transcripts of top-rated videos, cited
expert notes, then skills with tools and review rubrics, graded blind against the same model without
them. Start with the lead skill, `scenario-unreal-expert`.

## Skills

| Skill                                 | Use it when                                                                                                                                              |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scenario-unreal-expert`              | an agent drives Unreal Engine 5.9 (or 5.8) on a Mac for any task: editing a project through Epic's Unreal MCP toolsets (list_toolsets...                 |
| `scenario-unreal-animation`           | an Unreal Engine 5.9 task (5.8 too) involves characters in motion: "import FBX from Maya" with a skeleton, "retarget animations", IK Rig, IK...          |
| `scenario-unreal-buildings`           | a building for Unreal Engine must be made from data instead of placed by hand, in any style: a house to enter and furnish, a church, tower, bridge...    |
| `scenario-unreal-cartography`         | creating or revising maps and natural environments for Unreal Engine, from a single region to an open world: terrain, water, routes, biome borders...    |
| `scenario-unreal-cinematics`          | making a trailer, cutscene, cinematic or short film in Unreal Engine 5.9 (5.8 too) with Sequencer: shot lists, master and shot sequences...              |
| `scenario-unreal-cliffs`              | a rock wall must be made, in any rock and form: a sea cliff, a gorge, a crag, an arch, a heap...                                                         |
| `scenario-unreal-fantasy-trees`       | native PVE growth cannot reproduce a sculpted tree or a graft shows gaps, mismatched bark or Nanite artifacts                                            |
| `scenario-unreal-gameplay`            | building or debugging Unreal Engine 5.9 (or 5.8) gameplay: a character with double jump or dash, abilities with cooldowns, enemy AI that patrols...      |
| `scenario-unreal-lighting-rendering`  | lighting or rendering in Unreal Engine 5.9 (or 5.8): physical light units and exposure (EV100, lux, lumens), a sun, sunset or dusk rig, Lumen GI...      |
| `scenario-unreal-materials`           | an Unreal Engine 5.9 (or 5.8) task involves materials or textures: a master material and instances for a kit, Substrate or legacy, Blendable vs...       |
| `scenario-unreal-performance`         | an Unreal Engine 5.9 (or 5.8) project misses its frame rate or stutters: "optimize to 60 fps", "we run at 38 fps", CPU or GPU bound, game or...          |
| `scenario-unreal-pipeline-automation` | importing FBX, USD, OBJ, glTF or GLB from Maya, ZBrush, Blender or an AI generator (Scenario MCP) into Unreal Engine 5.9 or 5.8, in bulk or as...        |
| `scenario-unreal-ruins`               | a building made for Unreal Engine must show its years, in any style, matter or climate: lived in, worn, abandoned, or a ruin nature takes back...        |
| `scenario-unreal-sites`               | a place of several buildings must be composed for Unreal Engine before anything is built: a village, a town with its streets and wall, a camp, a ruin... |
| `scenario-unreal-stone`               | anything of stone must be built for Unreal Engine as real pieces, in any style: a rubble house, wall or bridge, a church or tower, vaults, glass...      |
| `scenario-unreal-timber`              | anything of wood, or any roof, must be built for Unreal Engine as real pieces, in any style: a timber house from one sentence, a barn, camp, roof...     |
| `scenario-unreal-vfx`                 | an Unreal Engine 5.9 (or 5.8) task involves Niagara or Chaos destruction: a Niagara fireball, projectile trail, impact explosion, muzzle flash...        |
| `scenario-unreal-world-building`      | building or fixing an Unreal Engine 5.9 or 5.8 level or open world: World Partition, OFPA, Data Layers, Level Instances, Packed Level Actors...          |

## Status

- Ten skills (the lead `scenario-unreal-expert` and 9 specialists) were written from 115 expert
  videos (77 h) and 82 official documentation pages, each with references and a `ue_<domain>.py`
  module. The lead carries the shared toolkit (`ue_env`, `ue_run`, `ue_remote`, `ue_review`,
  `ue_audit`, `ue_stat`, `ue_mcp`).
- **Unreal Engine 5.9.0 pass (2026-12-28)**, launcher build, macOS on Apple Silicon. The toolset
  catalog was regenerated from the live server (119 toolsets, 2,354 tools), and the skills' code was
  run again in the engine. Each skill's Status line names what ran and what did not.
- **Labels in the skills:** `[5.9]` or "run on 5.9.0" was run there. `[5.9 read]` was read in the
  engine's source, config or content. `[5.8.3]` was observed on 5.8.3 and not yet run on 5.9.
  `[not yet run]` and `[verify]` were run on neither.
- **5.8 pages:** Epic renamed most MCP toolsets and tools in 5.9, so each area keeps two pages.
  `mcp-<area>.md` is for 5.9 and `mcp-<area>-5.8.md` holds the calls that ran on 5.8.3.
- **Not run for these ten skills:** Windows and Linux editors, and consoles.
- **Python Remote Execution** is the 5.8 route; on 5.9 the MCP server's `execute_python` replaces
  it. On macOS and Linux it has to bind `0.0.0.0` (socket tests on both), and any host on the local
  network can then run code in the editor. Its live runs are on 5.8.3 only.
- **Blind-graded written scenarios, first draft of the skills, Unreal 5.8:** 51 % without the
  skills, 95 % with them (69/135 and 128/135). All 9 scenarios improved. One grader per scenario: a
  direction, not a statistic. They were not repeated for 5.9.
- **Tests:** `tests/scenario-unreal-expert/` covers the shared modules and each specialist's module
  without an engine, with fake `unreal` modules and a local HTTP server.
- `scenario-unreal-buildings`, added later, ships a method and one sample house as data, no script.
  Each page says what ran in the engine (5.8.4 and 5.9, Windows; one small house in 5.9 on macOS),
  what ran offline only and what waits. The 5.9.0 pass above does not cover it.
- `scenario-unreal-cartography`, added later, ships a method and one sample world as data, no
  script. Its maps, checks and layers ran offline in one project; the engine reading its layers is
  marked as not built. The 5.9.0 pass above does not cover it.
- `scenario-unreal-fantasy-trees`, added later, ships a method, two offline Python scripts (3.9+,
  standard library) and a two-socket example. The author tried it in Unreal Engine 5.8.4 on Windows.
  A tester with these skills alone assembled one 5.6 m trunk and its crown in 5.9.0 on macOS: a
  saved Procedural Vegetation Editor (PVE) graph, two skeletal exports compared at 60 m and 190 m, a
  12 degree slope and the two felling halves in a still pose. That test did not cover the falling
  motion, wind, collision on the standing plant, frame cost, a packaged build, glow or dusk lights,
  or the generated-stock and giant references. The 5.9.0 pass above does not cover it.
- `scenario-unreal-ruins`, added later, ships a method and four sample settings, no script. In
  Unreal Engine 5.9 breaks stood on a church, a stable yard and a tester's chapel, growth on that
  church and a village, fallen wood on a mill and a camp. The 5.9.0 pass above does not cover it.
- `scenario-unreal-sites`, added later, ships a method and one sample site, no script. Its sites
  were walked in gray volumes in Unreal Engine 5.9 in one project. The 5.9.0 pass above does not
  cover it.
- `scenario-unreal-stone`, added later, ships a method, no script. Testers with these skills alone
  laid two gates in saved Unreal Engine 5.9.0 levels on macOS, one of squared stone and one of
  rubble with dressed corners, each with a vaulted passage that was walked in the engine. Those
  tests ran on earlier drafts of the skill. They did not cover ribbed vaults, tracery, colored
  glass, generated statues, cut rock, sea works or frame time; the other engine proof is the
  author's own. The 5.9.0 pass above does not cover it.
- `scenario-unreal-timber`, added later, ships a method and one sample house as numbers, no script.
  A tester with these skills alone laid a log hut of 5 by 4 m in a saved Unreal Engine 5.9.0 level
  (369 pieces). That test did not cover framed walls, the other roof coverings or frame time; the
  other engine proof is the author's own trial levels and sites. The 5.9.0 pass above does not cover
  it.
- `scenario-unreal-cliffs` ships its scripts and six rocks. Limestone stood in a game, the others on
  trial plots; one natural cave, in limestone, was walked in a running game, and its maker does not
  ship.

## Requirements

- Unreal Engine 5.9 (or 5.8) on macOS, Apple Silicon.
- Xcode with its Metal Toolchain component. Without it a rendering editor exits at launch on a Mac
  (`xcodebuild -downloadComponent MetalToolchain`).
- The offline layers of the modules run with system Python 3.

The lead skill explains the execution channels: Epic's experimental Unreal MCP server, Editor Python
in a running editor, headless `UnrealEditor-Cmd -run=pythonscript` jobs, the Remote Control API,
console commands, commandlets and UAT.

## Install

```bash
npx skills add scenario-labs/skills --skill scenario-unreal-expert scenario-unreal-animation scenario-unreal-buildings scenario-unreal-cartography scenario-unreal-cinematics scenario-unreal-cliffs scenario-unreal-fantasy-trees scenario-unreal-gameplay scenario-unreal-lighting-rendering scenario-unreal-materials scenario-unreal-performance scenario-unreal-pipeline-automation scenario-unreal-ruins scenario-unreal-sites scenario-unreal-stone scenario-unreal-timber scenario-unreal-vfx scenario-unreal-world-building
```

The installer puts the skills side by side, which the specialists need: they import the lead skill's
`scripts/`. In the installer picker (`npx skills add scenario-labs/skills`), the family is the
"Expert tools: Unreal Engine" group. Update with `npx skills update`.

## Provenance

Ported from [edemaistre/unreal-expert-skills](https://github.com/edemaistre/unreal-expert-skills),
version 0.2.1 (2026-10-22), built from the 2026-09-24 skills, with these changes: the `scenario-`
prefix on every skill name and on every reference to a sibling skill, this repository's frontmatter
(`name`, `description`, `license`), no version line in the skill bodies, the sibling-install line in
each `SKILL.md`, links from each `SKILL.md` to its supporting files, American spelling, unused
imports and variables removed from the scripts (ruff, pyflakes rules), machine model and author name
neutralized, and paths into the build project made relative.

Mentions of v0.1, v0.2, v1 or v2 inside the references and code comments are revision history of the
build project: the internal drafts of 2026-09-24, then the update of 2026-10-21. The 5.9 pass was
made in this repository.

Paths such as `tests/arena/...`, `notes/...` and `sources/...` in the skills'
`references/sources.md` and `references/expert-notes.md` point to the build project (tests, notes,
sources) on the author's machine. They are provenance only.
