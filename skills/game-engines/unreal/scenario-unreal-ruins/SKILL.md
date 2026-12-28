---
name: scenario-unreal-ruins
description: "Use when a building made for Unreal Engine must show its years, in any style, matter or climate: from lived in and swept, through worn and abandoned, to a ruin nature takes back. Broken walls, gables and vaults, lost facings, fallen roofs, rubble heaps, sagging ridges, leaning walls, slipped slates, melted earth walls, gray wood, moss, ivy, saplings in the cracks. Also when a building looks too new or too clean, every wall is equally ruined, a broken wall steps like a staircase, a gable has battlements, heaps are cones of cubes, stones or ivy hang in the air, every buttress has the same hole, grass grows through a floor in use or closes a door, green is spread like a texture or cannot be seen from 20 m. For the sound building use scenario-unreal-buildings (plan, checks, laying), scenario-unreal-stone and scenario-unreal-timber (the pieces and how each breaks); for why a place was abandoned and its composition scenario-unreal-sites; for terrain scenario-unreal-cartography."
license: MIT
---

# Unreal ruins (age, breaks, falls, growth, on any building)

A ruin is a sound building, plus an event, plus years, plus whoever came back. Build the first, then
say the others **in that order**: each decides the next. Damage strewn over a wall is a texture;
damage with a cause is a story, and it is also what stands up.

**REQUIRED BACKGROUND:** scenario-unreal-buildings, "the trunk" in these pages (profile, style
sheet, plan, checks, laying). If a sibling skill named here is missing from your available skills,
load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap. A skill not published yet is a gap to say, not to hide.

**Without the trunk**, make the sound building first as separate pieces, each with a name, a solid
and a place. Its law of bearing, short: a piece is carried when its lower part touches the ground or
a **carried** piece. A neighbor of its course carries nothing. A facing stone needs a bed under a
third of its length, or its whole tail in the core.

**The engine** (import, level, pictures): scenario-unreal-expert.

**This skill is the method, not its code**: the tools are written in the project, in plain Python,
from the pages.

## What it reads

A page gives the reason of a figure and what one project used. **The number comes from the two files
of the trunk**, then from one short file a place, its wear.

| File             | Fields                                                         | They decide                                                                                                        |
| ---------------- | -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `profile.json`   | `worn` (`state`, `years`, `nature`, `people_now`)              | **How worn**, the dial: [worn](references/worn.md), 1. A building may say its own                                  |
|                  | `body`, `way`, `camera`, `fight`                               | What fallen stone and plants must leave free. Empty: not judged                                                    |
|                  | `eyes_m`, `frame`                                              | Large growth or small, how many pieces                                                                             |
| `style.json`     | `ageing` (`first`, `stains`, `grows`, `repairs`, `kept_clean`) | What fails first in this matter and climate                                                                        |
|                  | `read.climate`, `matters`, `structure`, `roofs`, `never`       | Frost, salt, sun or rain; how it breaks; what is refused                                                           |
| The place's wear | Events, who came back, a state for each bay                    | [`assets/sample/wear.json`](assets/sample/wear.json): four settings, from a swept farm to a wooden hall under snow |

No profile or sheet: ask how worn and which climate, or assume and say it.

## The order of the work

1. **The sound building**, whole, its checks at 0. Nobody ruins what never stood.
2. **The dial**: state, years, people today ([worn](references/worn.md), 1 and 2).
3. **The event**: what failed first, which way it fell, what was carried off
   ([falls](references/falls.md), 1).
4. **What each lost support takes with it** ([falls](references/falls.md), 2); then a state for each
   bay, no two neighbors alike ([worn](references/worn.md), 3).
5. **The line of each break** ([breaks](references/breaks.md)); the roof
   ([roofs](references/roofs.md)).
6. **What fell**, under its hole ([falls](references/falls.md), 3). Ways, stairs and doors stay
   free.
7. **Bearing and daylight** to 0 fault again (trunk page `checks`), on the pieces as made.
8. **Years on what stands**: lines out of true, stains, tones ([age](references/age.md)).
9. **Growth last**, once the pieces are final ([growth](references/growth.md)).
10. **What people do there today**: swept, mended, stored, blocked ([worn](references/worn.md), 2).
11. Look from 20, 40 and 80 m, then at 1.5; lay and walk (trunk page `unreal-runs`).

A building that is lived in takes steps 1, 2, 8, 10 and a little of 9: no more.

## Pages

**First ruin**: worn 1, falls 1 to 3, breaks, growth 1 to 3 and 5. Growth 4, growth 6 to 8 and age 3
are for a second visit.

| To do                                                                                            | Read                             |
| ------------------------------------------------------------------------------------------------ | -------------------------------- |
| Set how worn; an inhabited building; neighbors unlike; settings by climate                       | [worn](references/worn.md)       |
| How stone, lime, earth, wood, iron age; walls and ridges out of true                             | [age](references/age.md)         |
| A roof that ages, or is lost; slate at a door                                                    | [roofs](references/roofs.md)     |
| The line of a broken wall, gable, facing, vault (its core: page `core` of scenario-unreal-stone) | [breaks](references/breaks.md)   |
| What falls with what, heaps, a ruin one walks through                                            | [falls](references/falls.md)     |
| Where plants root, which, how many; what they never cross                                        | [growth](references/growth.md)   |
| The pages behind the figures                                                                     | [sources](references/sources.md) |

How one member of wood breaks and falls: page `timber` of scenario-unreal-timber, 4. How a squared
block wears at its arrises: page `squared` of scenario-unreal-stone, 2; the stains of a wall: its
page `look`; broken glass: its page `glass`. What the ground tells round a ruin: page `traces` of
scenario-unreal-sites.

## What is proved

| In the engine                                                                                                                                                                                                                                                                                                                                                        | Offline only                                                                                                                                                                                                                                                                                     | Written from sources or by reasoning, never built                                                                                                            |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Unreal Engine 5.9: level heads of squared stone, lost facings, core and lips, on a church and a stable yard; growth on that church, 30,668 plants; growth on a village of rubble. **Wood**: a mill abandoned for fifty years (a leaning story, a bay of roof down in one piece), a camp under snow (a hall's fallen end, lodges burned and crushed, trees in clumps) | Gables with no stairs, long heads, heaps with no cones: 68 gables and samples. Growth of a burial ground, 15,693 plants. Lines out of true, roof ages (drawn shells). **One gatehouse of a cold dry plateau, by a tester with these skills alone**: breaks and falls held, its torn core did not | The dial as one table; walls of earth; dry and coastal settings; what an inhabited building shows; growth outside a rainy temperate country and that plateau |

Nothing was laid in the engine in a style other than a medieval European one.

## Rules of the trade

- **Cause, then shape.** A break, a stain or a plant with no cause is taken out.
- **What a lost member carried falls with it**, and lies under its hole or was carried off by
  somebody.
- **A break never steps.** More than two like steps side by side: draw it again.
- **Unlike neighbors**: the sound body is shared, the wear is chosen by the place.
- **Edges thin out**: a sheet of rubble or snow that stops at a height is cut paper.
- **Few and large, with bare walls between.** Evenly spread is a texture, and small is unseen.
- **A plant needs earth, water and light, and keeps off what people use**: never through a sound
  floor, a door or a stair one needs.
- **Behind a lost stone** there is core, earth, a room or the sky, never a pocket.
- **Lived in is not ruined a little**: it is kept, mended and dirty where hands and feet go.
