---
name: scenario-unreal-buildings
description: "Use when a building for Unreal Engine must be made from data instead of placed by hand, in any style: a house to enter and furnish, a church, tower, bridge, mill, harbor, crypt or ruin. Builds the style sheet from one sentence (Gothic, Tunisian, Japanese) and the project's profile (body, camera, fights or none), draws the plan and rooms, says what bears, checks, keys and lays the pieces, lights the rooms. Also when a room renders black or is lit from nowhere, pieces float, a building is inside out, a player falls at the head of a stair or is trapped, a camera hits every wall, neighbors look copied or do not match, or layings and renders take hours. For stone, vaults, glass, statues use scenario-unreal-stone; for wood, roofs, doors, windows, hearths, ships scenario-unreal-timber; for age, breaks, ruin and growth scenario-unreal-ruins; for streets, plots and a whole site scenario-unreal-sites; for terrain scenario-unreal-cartography; for natural rock scenario-unreal-cliffs."
license: MIT
---

# Unreal buildings (the common trunk)

A plan in data says words, a trade lays them as real pieces, checks prove them outside the engine,
the engine shows them. This skill holds what is true of **every** building; the trades are skills
beside it. The same inputs and seed give the same building.

**REQUIRED BACKGROUND:** scenario-unreal-expert (channels, review loop, engine traps), from the day
the engine is opened; nothing before asks for it. If a sibling skill named here is missing from your
available skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

**Status.** Each page opens with what is proved in the engine, what only offline, what is awaited.
Laid buildings of real pieces ran in Unreal Engine 5.9, up to a town, a camp of logs and halls under
the ground; houses drawn from a brief in 5.8.4. The two halves have not run as one, and a medieval
European style and those of three invented peoples were laid there, no other real one; two others,
from one sentence each, stood offline. One small house from one sentence, composed by hand, was
made, laid, changed, taken off, lit and walked in 5.9 on macOS. **This skill is the method and one
sample, not its code**: the tools are written in the project from the pages, in plain Python.

## Two files before any plan

| File           | Says                                                                                                                                                  | Page                                     |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| `profile.json` | **Constraints as a configuration**: body, camera or none, fight or none, what is entered, engine, budget, wear. A field left empty silences its check | [profile](references/profile.md)         |
| `style.json`   | **The style as data, built by you from the request**, each figure with its source, shown on one gray house and one finished bay, then frozen          | [style-sheet](references/style-sheet.md) |

A page gives the reason and an example; the number comes from these two files. Every building of a
place reads the same two: that is what makes neighbors agree.

## The order

1. Profile, then style sheet. Which trades it calls exist? One that does not is **said**, never
   replaced in silence.
2. The site in gray: scenario-unreal-sites. One building alone: its plot and its approach.
3. Brief to plan; rooms, openings, stairs. In gray beside its neighbors.
4. The trades the plan names; one small piece whole, seen from 1.5 to 80 m, before any number of
   them.
5. Make, check, mend: 0 fault before the engine is asked for anything.
6. Furnish, light, lay, walk, measure. Age and growth last: scenario-unreal-ruins.

Each step with its files, defaults and mistakes: [method](references/method.md).

## Rules that hold in every trade

- **Bearing.** Whatever stands is carried down to the ground, by measure; what a lost member carried
  falls with it.
- **For its place.** Its size, level, way and stone come from where it stands. No building is taken
  whole from another place, and no piece has a level, a damp or a moss painted in its picture.
- **As made.** Glass, plants, lamps **and the walk** read the pieces that were made, never the plan
  that asked for them.
- **Light.** Day through the openings first; no light from nowhere; behind a lost stone there is
  ground, a room or the sky, never a pocket.
- **Neighbors.** The sound body is shared, the wear is chosen by the place: no two alike side by
  side.
- **Distance.** Judge at 20, 40 and 80 m as hard as near: weather and mass, never a drawing of
  joints.
- **Sharp.** What men dressed is laid piece by piece, with its joints and chipped edges, no point
  shared across an edge.
- **A cure is a word any plan may say**, proved on two buildings, never a patch of one place.
- **Say of every result** in the engine, offline or estimate. Look at a picture and name its worst
  fault before showing it.
- Run only the checks and captures the work in hand asks for.

## The trunk's pages

**First building**: profile, style-sheet, method, checks. Composed by hand, it skips brief,
brief-rules, plan-rooms and plan-stages. The rest when its turn comes.

| Subject                                              | Pages                                                                                                                                                                                                                                                                           |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Start                                                | [profile](references/profile.md), [style-sheet](references/style-sheet.md), [method](references/method.md)                                                                                                                                                                      |
| Brief                                                | [brief](references/brief.md) (fields, catalogs, signs), [brief-rules](references/brief-rules.md) (standing, order, program, rules across catalogs)                                                                                                                              |
| Plan                                                 | [plan](references/plan.md) (fields, checks), [plan-rooms](references/plan-rooms.md) (rooms drawn, proof views, contact sheet), [plan-bodies](references/plan-bodies.md) (several bodies, party walls, heights), [plan-stages](references/plan-stages.md) (growth, works, kinds) |
| What holds, what refuses                             | [checks](references/checks.md)                                                                                                                                                                                                                                                  |
| Passing through                                      | [ways-stairs](references/ways-stairs.md)                                                                                                                                                                                                                                        |
| Finish                                               | [surfaces](references/surfaces.md) (the line of still water too), [lighting](references/lighting.md) (rooms under the ground too), [furniture](references/furniture.md), [library](references/library.md) (requests, reuse)                                                     |
| Making, keys, laying, frame, what offline cannot say | [unreal-runs](references/unreal-runs.md): read it before the engine is asked for anything                                                                                                                                                                                       |
| Facts                                                | [sources](references/sources.md) (engine, styles), [sources-kinds](references/sources-kinds.md)                                                                                                                                                                                 |

[`assets/sample/`](assets/sample/): `profile.json` and `style.json` (the two forms), then one house
of the drawn kind as its files (brief, resolved file, look, rules, furniture, catalogs), and the
same house in a dry region by data alone.

## The sibling skills

Each reads the same two files. Between skills a page is named, never linked.

| For                                                                                                                                                                | Skill                       |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------- |
| The map: terrain, where water runs, ways between places                                                                                                            | scenario-unreal-cartography |
| **Natural rock**: a cliff, a gorge, an arch, a crag, the heap at its foot                                                                                          | scenario-unreal-cliffs      |
| **Water, ice, any liquid**: how it looks, what it wets and how high, what it does at a pier                                                                        | scenario-unreal-water       |
| **A place of several buildings**: why it stands there, streets, plots, room, the walk in gray; the edge of one plot: its page `plot-edges`                         | scenario-unreal-sites       |
| **Soil and plants round it**: worn yards, paths, the foot of walls, turf, snow on the ground, trees                                                                | scenario-unreal-vegetation  |
| **Anything of stone** (a gatehouse: its page `town-wall`): rubble, squared stone, cob, arch, vault, tracery, stained glass, statue, rooms cut in rock, sea works   | scenario-unreal-stone       |
| **Anything of wood, and every roof**: a timber house from one sentence, frame, logs, boards, slate, shingle, thatch, doors, windows, stairs, hearth, machine, ship | scenario-unreal-timber      |
| **Years, on any of them**: how worn, what an inhabited building shows, breaks, falls, heaps, lost roofs, growth                                                    | scenario-unreal-ruins       |
