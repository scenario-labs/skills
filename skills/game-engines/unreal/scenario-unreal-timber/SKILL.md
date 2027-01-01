---
name: scenario-unreal-timber
description: "Use when anything of wood, or any roof, must be built for Unreal Engine as real pieces, in any style: a timber house from one sentence, a log or half-timbered house, stave or board walls, a barn, camp or palisade; floors, trusses, joints; a roof of slate, stone, shingle, thatch, tile, boards or turf with its eaves, ridge, valleys, gutters, snow; doors, windows, stairs; hearth, stove, smoke; a wooden ship, winding drum, trestle or log crib. Also when wood looks like wax or plastic, beams float, end in the air or poke through, a roof reads as a slab or a ruled drawing, dots of sun show under slates, a line of light runs under the eave, patches or stripes show from afar, broken boards look like cut paper, a room is dark behind its panes, or one more house costs as much as the first. For the plan, style sheet, checks and laying use scenario-unreal-buildings; walls, arches and stacks of stone scenario-unreal-stone; streets and plots scenario-unreal-sites; decay and ruins scenario-unreal-ruins."
license: MIT
---

# Unreal timber (the carpenter, the joiner, the roofer)

A building of wood is a graph of members, each let into what carries it. The same data lays it,
checks it, wears it and brings it down. The eye believes a timber building by its **joints, its axe
marks, its eaves and the way rain has grayed it**: spend there.

**REQUIRED BACKGROUND:** scenario-unreal-buildings, "the trunk" (profile, style sheet, plan, checks,
laying). If a sibling skill named here is missing from your available skills, load it with
`skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap. A skill not published yet is a gap to say, not to hide.
[first-house](references/first-house.md) says what to write in the trunk's place when it is missing.

**This skill is the method, not its code**: write the tools in the project, in plain Python or in
any mesh program, from the pages.

## One house, from one sentence

Read [first-house](references/first-house.md) whole and follow it: four decisions, the plan, the
arithmetic, seven shapes, gray then one corner then eleven steps, the years, what refuses it, the
engine. It sends to one page a trade, when that trade's turn comes.
[`assets/sample/log_house.json`](assets/sample/log_house.json) is the form of a house set out in
numbers.

## What it reads

A page gives the reason of a figure and what one project used. **The number comes from the two files
of the trunk**; what is of one place or time is an example.

| File           | Fields                                         | They decide                                               |
| -------------- | ---------------------------------------------- | --------------------------------------------------------- |
| `style.json`   | `read.climate`, `structure`                    | The wood there is, what carries, sections, spans          |
|                | `roofs`                                        | Forms, covers and their shares, pitch, eave, ridge, verge |
|                | `openings`, `matters`, `colours`, `ornament`   | Doors, shutters, glass or none, finish, paint             |
|                | `ageing`, `never`, `vary`                      | Weather, what is refused, what a seed may draw            |
| `profile.json` | `body`, `way`, `camera`, `fight`               | Doors, stairs, headroom, room. Empty: not judged          |
|                | `entered`, `eyes_m`, `engine`, `frame`, `worn` | Inside or shell, where detail goes, budget, years         |

With no sheet, build one first. A trade the sheet calls and nobody has written (bracket sets, paper
screens, crucks, lime render over earth) is **said**, never replaced in silence.

## The order of the work

1. **Wall and cover** by the wood and the weather of the place.
2. **The roof's planes first**: they give every height and length. Then walls, floors, frame, in
   gray.
3. **One corner whole**: sill, post or notch, eave, verge, a bit of roof, in its matter, from 1.5 to
   40 m.
4. The house, true; its checks at 0.
5. Fire, doors, windows, stairs. Then what people did there.
6. The years, by one smooth field; rain found by rays; snow last.
7. Look, lay (trunk page `unreal-runs`), walk, measure a frame. Then the second house, by data.

## Pages

| To make                                                                                                                    | Read                                                                                                                                                                               |
| -------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **A house from a sentence, whole**                                                                                         | [first-house](references/first-house.md)                                                                                                                                           |
| One word a house, a village, what it costs                                                                                 | [houses](references/houses.md)                                                                                                                                                     |
| Members, wear, breaks, falls, a torn end                                                                                   | [timber](references/timber.md)                                                                                                                                                     |
| How a member ends, the check `joined`                                                                                      | [joints](references/joints.md)                                                                                                                                                     |
| Floors, posts, trusses, sizes, jetty, scaffold                                                                             | [shell](references/shell.md)                                                                                                                                                       |
| Frame and daub, logs, staves, boards; tents a people lives in                                                              | [walls](references/walls.md)                                                                                                                                                       |
| **Fences, gates, a palisade along a line, cloth on poles, a wreck new or old**: feet, what holds, what the ground is asked | [lines-and-wrecks](references/lines-and-wrecks.md)                                                                                                                                 |
| Doors, windows and their light, stairs, attic stair, stalls, cloth, signs                                                  | [joinery](references/joinery.md)                                                                                                                                                   |
| **Cloth on a line, sacks, straw, firewood; a bar that stands raised**: their matter, their form, what holds                | [house-things](references/house-things.md)                                                                                                                                         |
| Hearth, stove, smoke, stack                                                                                                | [hearth](references/hearth.md)                                                                                                                                                     |
| A roof: words, what every one holds, which cover                                                                           | [roofing](references/roofing.md), then [roofing-build](references/roofing-build.md) (real pieces, shells, checks, mistakes)                                                        |
| Gable, hip, valley as forms, roofs that meet                                                                               | [roofing-ends](references/roofing-ends.md)                                                                                                                                         |
| Slate, stone slate, tile, a unit cut by hand                                                                               | [roofing-coverings](references/roofing-coverings.md)                                                                                                                               |
| Shingle and thatch; boards, bark and turf                                                                                  | [roofing-shingle-thatch](references/roofing-shingle-thatch.md); [roofing-boards-turf](references/roofing-boards-turf.md)                                                           |
| Valleys as pieces, gutters, what stands through, snow                                                                      | [roof-water](references/roof-water.md)                                                                                                                                             |
| **Gate, palisade, tower, great hall, turf lodge; a store on posts**                                                        | [log-works](references/log-works.md)                                                                                                                                               |
| **Houses on piles, walls and halls of reed**                                                                               | [piles-reed](references/piles-reed.md)                                                                                                                                             |
| Drums, wheels, casks, trestles, log cribs, a log bridge                                                                    | [machines](references/machines.md)                                                                                                                                                 |
| A ship, sound or wrecked                                                                                                   | [hulls](references/hulls.md)                                                                                                                                                       |
| The pages behind the figures                                                                                               | [sources](references/sources.md), [sources-roofing](references/sources-roofing.md), [sources-slate](references/sources-slate.md), [sources-shingle](references/sources-shingle.md) |

Old wood, lost roofs, moss, walls out of true: scenario-unreal-ruins, its pages `age`, `roofs`,
`growth`. Trees, grass, and what an eave's drops, feet or slid snow do to the ground:
scenario-unreal-vegetation, pages `built-ground` and `weather`; give it the line and height of each
eave.

## What is proved

| In the engine                                                                                                                                                                                                    | Offline only                                                                                                                                                                                                                                                                                                                                   | Written from sources, never built                                     |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Trial levels, 5.9: a hall with a fallen truss, a log shelter and palisade, two houses of frame, daub and brick under slates and thatch, their doors and shutters; cloth on a line, straw, firewood, a raised bar | Forty houses, stalls; plank covers; a ship of 36 m; ridges of tile, boards; a log bridge on cribs; two houses on piles; a store on posts; fences, a gate, a palisade along a line, cloth on poles, a wreck                                                                                                                                     | Gutters, attic stair, tents a people lives in, a stave wall's grooves |
| **Whole sites, 5.9, walked**: a town of framed houses whose roofs meet; a sawmill with its wheels; a camp of logs under shakes and turf; a hall of reed on piles; snow with a thin edge                          |                                                                                                                                                                                                                                                                                                                                                |                                                                       |
| Gray shells, 5.8.4: slate, stone slate, shingle, ends, wings, party walls, framed, log and boarded walls                                                                                                         | **One log house from one sentence, by a tester with these skills alone**: turf on bark, snow, mass stove, light through panes, wood with no photograph. Its shell held; bark, small snow and the logs' grain did not pass near the eye. A second tester's one corner cured the grain; bark still half. Signs: written as code, never looked at |                                                                       |

In the engine stand a medieval European style and works of two invented peoples, one in logs and
turf, one in reed on piles: no other real style was laid there.

## Rules of the trade

- **Nobody types a timber's length or angle**: the roof's planes and the part it joins give them.
- **Hewn, not waved**: flats that meet in ridges, ends sawn on a plane, end grain a surface of its
  own.
- **Grain runs along the piece**, and no picture repeats on a beam.
- **Gray where rain comes, brown where it does not**: found by rays, told by eight numbers a piece,
  never in the mesh.
- **A sound roof lets no light in**: a closed bed under every patch.
- **A covering keeps its own family's ridge, eave and verge**: no detail borrowed for charm.
- **Never cure a "goes through" by a wider limit**: cut the timber.
- **A roof stops, whole, where it meets another**, and stays out of a neighbor's room.
- **A brace is one piece and crosses no opening.**
- **Count forms, not houses.**
