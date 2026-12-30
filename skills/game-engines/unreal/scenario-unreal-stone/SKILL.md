---
name: scenario-unreal-stone
description: "Use when anything of stone must be built for Unreal Engine as real pieces, in any style: a rubble house, wall, bridge or paving, a church, tower or rampart of squared stone, arches, ribbed or barrel vaults, buttresses, tracery, a rose, stained glass and the light it throws, statues, tombs, a catacomb or hall cut in rock, a mole, quay or sea bridge, a wall of cob. Also when a wall is a grid from afar, stone looks like concrete, clay or a picture on a box, corners or arches read as fake, sun leaks through a vault as bright dashes, a wheel window has no spokes, glass floats or can be walked through, colored light is gray or thrown like a poster, a statue is wax, rock is modeling clay, or stones cost too much memory or frame. For the plan, the style sheet, the checks and the laying use scenario-unreal-buildings; frames, boards and roofs scenario-unreal-timber; how old walls break, fall and grow over scenario-unreal-ruins; a whole site scenario-unreal-sites."
license: MIT
---

# Unreal stone (the mason's trades)

Every stone a player comes near is a mesh with a back, cut once into a stock, laid by a mason's rule
from a plan in data, checked outside the engine, and instanced under Nanite. No picture of masonry,
no displaced face. The eye reads **shape at the edges, mass in the field**: spend there.

**REQUIRED BACKGROUND:** scenario-unreal-buildings, "the trunk" in these pages (profile, style
sheet, plan, checks, laying). If a sibling skill named here is missing from your available skills,
load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap. A skill not published yet is a gap to say, not to hide.

**To drive the engine** (import, headless jobs, pictures): scenario-unreal-expert, its execution
channels and its toolkit. `skill_get` does not serve the Unreal skills today: they install from the
address above.

**Save only your own level.** `new_level` returns `False` when the level already exists, and the
editor keeps the map that was open, often `/Engine/Maps/Entry`. `save_current_level` then writes
your stones over that map, in the engine every project shares.

- Open the level with `open_own` before the first actor, and save it with `save_own`. Never ignore
  what they raise.
- **An existing level is not yours by its path.** Pass `rebuild=True` only when your own run made it
  or the task names it to be changed. Else take a new name.
- **Opening a level drops unsaved work.** `open_own` stops on any unsaved map: the user decides
  whether to save it. Unattended, stop and report.
- Never call `save_all_dirty_levels` or `save_dirty_packages`: they also write maps and assets that
  are not yours. Save each asset you made by itself.
- A level you rebuild still holds the last run's actors: remove yours, by their tag, before laying.

```python
import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def check_open(level):
    world = UES.get_editor_world()
    name = world.get_path_name().split(".")[0] if world else "no level"
    if not name.startswith("/Game/") or name != level:
        raise RuntimeError(f"{name} is open, not {level}: nothing saved")

def open_own(level, rebuild=False):  # "/Game/Gate/L_Gate"
    unsaved = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    if unsaved:
        raise RuntimeError(f"unsaved maps: {[p.get_name() for p in unsaved]}")
    if not level.startswith("/Game/"):
        raise RuntimeError(f"{level} is not in the project")
    umap = f"{unreal.Paths.project_content_dir()}{level[len('/Game/'):]}.umap"
    there = unreal.Paths.file_exists(umap)  # does_asset_exist is not documented for levels
    if there and not rebuild:
        raise RuntimeError(f"{level} exists: take a new name, or prove it is yours")
    done = LES.load_level(level) if there else LES.new_level(level)
    if not done:
        raise RuntimeError(f"{level} did not open: stop, lay nothing")
    check_open(level)

def save_own(level):
    check_open(level)
    if not LES.save_current_level():
        raise RuntimeError(f"{level} was not saved")
```

**This skill is the method, not its code**: the tools are written in the project, in plain Python,
from the pages. Figures of cost are one machine's: orders of magnitude.

## What it reads

A page gives the reason of a figure and what one project used. **The number comes from the two files
of the trunk**; what is Gothic, or of one place, is an example.

| File           | Fields                                         | They decide                                                                                                      |
| -------------- | ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `style.json`   | `structure`                                    | Mass wall or frame, thickness, what a wall carries                                                               |
|                | `openings`                                     | Head (one stone, a timber, a round, segmental or pointed arch and how sharp), widest span, reveal, glass or none |
|                | `matters`                                      | Rubble or squared, unit sizes, **joint** (width, matter, finish), finish of the face                             |
|                | `ornament`, `colours`                          | Strings, tracery, statues, by standing; tones                                                                    |
|                | `ageing`, `ground`, `never`, `vary`            | Stains, the foot, what is refused, what a seed may draw                                                          |
| `profile.json` | `body`, `way`, `camera`, `fight`               | Treads, doors, room under a vault. Empty: not judged                                                             |
|                | `entered`, `eyes_m`, `engine`, `frame`, `worn` | Where stones are single and where merged, the budget, how far it is worn                                         |

With no sheet, build one first (trunk page `style-sheet`). A matter the sheet calls and this skill
has not (lime render as a finished wall, adobe, rammed earth, brick domes, concrete) is **said**,
never replaced in silence.

## The order of the work

1. **Which wall**: rubble or squared ([squared](references/squared.md), 1). Count pieces, own meshes
   and disk before drawing.
2. **The stock**: stones cut from the place's own rock, lime apart.
3. **One bay whole**, with its corner, opening, foot and head, from 1.5 to 80 m, beside natural
   rock.
4. **Edges first** (corners, jambs, rings, strings), then the field, the lime, the core.
5. **What spans**: where does the push land, and what stands there?
6. **Check, mend, close, hold** until 0 fault (trunk page `checks`). Then glass, plants and lamps,
   from the stones **as made**.
7. **Look**: 20, 40 and 80 m as hard as 1.5 m, sun and shade.
8. **Lay** (trunk page `unreal-runs`) in a level opened and saved as above, walk, measure a frame.

## Pages

| To make                                                                                                                                           | Read                                                                                           |
| ------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **First building**: the wall's page (rubble, or squared 1 to 5), then core, spans if anything spans, look                                         | The rest when its turn comes; squared 6 to 8 are for a great building                          |
| Rubble: house, wall, bridge, chimney; the stock, the lime, the laying of every wall; **a paving that was walked on; a cairn, the marks of a way** | [rubble](references/rubble.md)                                                                 |
| **One stone, its faces, its edges, its bed, its matter; stone that looks like clay; joints drawn tighter; how many different stones**             | [one-stone](references/one-stone.md)                                                           |
| One worked block; a great building: panels, wings, campaigns, budget, what the eye finds                                                          | [squared](references/squared.md)                                                               |
| The core behind the faces, a broken end, a robbed face; two stones in one wall                                                                    | [core](references/core.md)                                                                     |
| The matter of a wall: stains, no grid, no concrete, stone with no photograph                                                                      | [look](references/look.md)                                                                     |
| Arch, vault, buttress, traceried window, flying arch; **a bridge's pier in a river**                                                              | [spans](references/spans.md)                                                                   |
| Colored glass, its solid, its breakage, its light; glass held by its stone                                                                        | [glass](references/glass.md)                                                                   |
| A rose or wheel, broken or whole                                                                                                                  | [wheels](references/wheels.md)                                                                 |
| Statues, tombs, headstones                                                                                                                        | [statues](references/statues.md)                                                               |
| Rooms and galleries in rock; **a front cut in a hill; a stair in living rock**                                                                    | [cut-rock](references/cut-rock.md)                                                             |
| Stone that ran under great heat                                                                                                                   | [melted](references/melted.md)                                                                 |
| Mole, quay, light, sea bridge                                                                                                                     | [sea-works](references/sea-works.md)                                                           |
| **A gatehouse**, its passage, its guard stones; a town wall, a ring of runs                                                                       | [town-wall](references/town-wall.md)                                                           |
| A wall as an entry of a catalog: plinth, mass, courses, cob, a wall of two                                                                        | [walls](references/walls.md)                                                                   |
| Footing, floor line, threshold, steps, door frame                                                                                                 | [walls-foot](references/walls-foot.md)                                                         |
| The pages behind the figures                                                                                                                      | [sources](references/sources.md) (blocks, spans), [sources-walls](references/sources-walls.md) |

The ground at a wall's foot and beside a paving, its wear, puddles, moss and grass:
scenario-unreal-vegetation, page `built-ground`; give it the paving's outline and top, and
scenario-unreal-water each pier, through `built.json` (trunk page `unreal-runs`).

## What is proved

| In the engine (Unreal Engine 5.9; the drawn shells 5.8.4)                                                                                    | Offline only                                                                                                                                                                                      |
| -------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Rubble: a works, a village, vaulted galleries, walked                                                                                        | A wall skin baked from real stones: seen once, inside out. Not to be used                                                                                                                         |
| Squared stone: a church of 373,447 pieces, a stable yard; the matter that no longer reads as concrete, on the church alone                   | A terraced burial ground                                                                                                                                                                          |
| Vaults that let no sun through, seen from inside                                                                                             | The cut of the lime behind the faces; the back of a barrel                                                                                                                                        |
| Windows, their solid, their breakage, their light                                                                                            | The wheel that carries itself; glass cut to the stones as made                                                                                                                                    |
| Three statues, from below                                                                                                                    | Near views; tombs cut stone by stone                                                                                                                                                              |
| Rock rooms as a carved field: **refused by eye**; made again by planes with dressed stone laid piece by piece: sixteen rooms, lit and walked |                                                                                                                                                                                                   |
| A front cut in a hill, in the region's own rock; a town's paving; a bonded bridge; a tower of two stones; a gate half melted                 |                                                                                                                                                                                                   |
| Drawn shells of ashlar and cob, in gray; works in the sea (mole, light, quay, bridge), walked whole                                          | A stair cut in living rock; a cairn; a guard stone cut at its true size                                                                                                                           |
|                                                                                                                                              | **One ruined gatehouse of another people, from one sentence, by a tester with these skills alone**: arches, abutments and bond held; the matter at 1.5 m, the torn core and one bare face did not |

In the engine stand a medieval European style and works of one invented people in black stone: no
other real style was laid there.

## Rules of the trade

- **What men dressed is laid stone by stone and keeps its planes**, a tomb as much as a wall; bare
  rock is one mass that breaks in planes; no point is shared across an edge.
- **A stone goes back into the wall, dark and deep**; behind a lost one there is core, earth or a
  room, never a pocket.
- **No two alike in sight**: poses, tones, wear by place, over a sound body that is shared.
- **Joints are broken from course to course**, in a vault and a floor as in a wall: a line that runs
  on is a grid.
- **A joint is lime a little behind the face**, nearly the stone's tone: never a black line, never
  nothing.
- **Nothing that spans is without its abutment**, however well it renders.
- **Glass asks the stones that were made**, and every window is solid.
- Judge a mesh by its winding, a vault by its lime alone, a wall from the road.
