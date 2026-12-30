---
name: scenario-unreal-sites
description: "Use when a place of several buildings must be composed for Unreal Engine before anything is built: a village, a town with its streets, plots and wall, a camp, a ruin, a harbor, a mine, a temple precinct, an underground complex, or the ranked list of places a region needs. Covers why a place stands there, its history, levels, ways, views, one discovery, room for the body, the camera and a fight (a configuration, off for a film or a visit), and the walk in gray volumes, offline then in the engine. Also when a site reads as boxes on a lawn, streets are dead straight, a landmark looks small, every ruin tells the same story, the camera hits every wall, a fight has no room, a player is trapped or leaves by the way he came, a wall can be jumped, or a plan must be judged before money goes into stone. Terrain and rivers: scenario-unreal-cartography. Cliffs: scenario-unreal-cliffs. The buildings: scenario-unreal-buildings. Breaks, heaps: scenario-unreal-ruins. Soil and plants: scenario-unreal-vegetation."
license: MIT
---

# Unreal sites (a place, before its buildings)

A place is judged as reason, composition, scale and way **while a change still costs seconds**: on
data, then on gray volumes, then walked by the real character. Only then does a mason or a carpenter
begin.

**Status.** Eight sites were composed this way for one game and every one was changed by its gray
pictures or its walk. Five were walked whole in Unreal Engine 5.9, one sunk in the ground for a
sixth of its way only; a church and a stable yard were then laid in stone and walked again, and so
was the town of [streets-plots](references/streets-plots.md). Since then a mill, a camp, a tower and
a gate went from the offline walk to their laying, walked whole. No site was composed for a film,
for a first person or for a modern city: the forms allow it, nothing proves it. **This skill is the
method, not its code**: the checks are written in the project, in plain Python.

**REQUIRED BACKGROUND:** scenario-unreal-expert (channels, review loop), for the survey and the walk
in the engine only. If a sibling skill named here is missing from your available skills, load it
with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

## Three inputs, never mixed

| Input                              | Says                                                                                                             | If it is missing                                                                                                           |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| **The ground**                     | Heights, rock, trees, water, ways, what must be kept                                                             | Survey it ([`grey-walk`](references/grey-walk.md), 1); from scenario-unreal-cartography when it made the map               |
| **The profile** (`profile.json`)   | Who walks here and what he needs: body, step, jump, camera or none, fight or none, what is entered, budget, wear | Written first: [room](references/room.md), 1. The full form is the page `profile` of scenario-unreal-buildings             |
| **The style sheet** (`style.json`) | The place, age, standing, climate; how its people group houses, streets, plots; what is never seen there         | Built from the request by the page `style-sheet` of scenario-unreal-buildings; its block `settlement` is what a site reads |

**No number in these pages is a rule of the method.** A page gives the reason and one project's
figure as an example; the profile gives the number. A field left empty silences its check: a visit
with no fight never hears of fight circles, a view from above never hears of a camera arm.

## The order

1. **Why it stands there**, what the ground offers it, who built it, what ended it, who came back:
   [purpose](references/purpose.md). For a region, first the ranked list of what it must hold.
2. **Survey** the ground with a body, rock and trees included, in the engine when the map exists,
   before the first layout: a height file holds no rock and no tree.
3. **Compose**: silhouette, levels, journey, one discovery, loops, views:
   [compose](references/compose.md). For a village or a town, streets and plots first:
   [streets-plots](references/streets-plots.md).
4. **Give it room**: ways, turns, fights, the camera: [room](references/room.md).
5. **Say what happened and what is done there today**: [traces](references/traces.md).
6. **Hold it offline**, 0 fault, then **walk it once in gray** in the engine:
   [`grey-walk`](references/grey-walk.md).
7. **Judge**: the table of [compose](references/compose.md), 5, and the known
   [faults](references/faults.md). Mend the weakest view first.
8. **Hand over** ([`grey-walk`](references/grey-walk.md), 6): to scenario-unreal-buildings one brief
   or plan a building, with its job, age, cause of ruin and years empty (scenario-unreal-ruins takes
   them from there). To who draws the map goes what is asked of the relief, a form of rock with the
   cause it would need. To scenario-unreal-vegetation go ways and who uses them, yards and the years
   lived in or empty: it wears the ground and plants it, and reads doors, eaves and paving from the
   buildings as made. One frame for all: [`grey-walk`](references/grey-walk.md), 1.

## Rules that hold everywhere

- **A reason for each thing.** What has no reason is removed, not explained afterwards.
- **A work is made for its ground**: its size, level, way and stone come from the place. A building
  is never borrowed whole from another site ([purpose](references/purpose.md), 6).
- **The building moves, never what the project says is kept** (an encounter, a resource, a protected
  neighbor).
- **The measures are written once**, in one script or file; everything else is drawn from it.
- **Coherence**: every building of the place reads the same frozen style sheet, the same profile,
  the same stock of pieces. What varies is drawn by seed inside the sheet's ranges.
- **Unlike neighbors**: two high places in one view differ in outline; no two sites of a region
  share work, way of building and way of failing.
- **Say of every result**: in the engine, offline, or estimate. A diagram proves no scale, a still
  proves no walk.
- What the person asked for by name is a requirement; what you invent is marked **proposal**.

The matter of a building is its trade's: scenario-unreal-stone, scenario-unreal-timber. Living rock,
a cliff, an arch, a heap at a natural wall's foot, is scenario-unreal-cliffs'; the heap of a fallen
building is scenario-unreal-ruins'. A river, a fall, a pool, the sea are scenario-unreal-water's.
Worn earth, grass, hedges, trees are scenario-unreal-vegetation's.

## Pages

**One building alone** needs room, plot-edges and purpose 3 and 6; the rest is for several.

| Subject                                                                                                       | Page                                         |
| ------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| A region's list, ranking, what the ground offers, history, who and why; **a bridge, a landing, a well alone** | [purpose](references/purpose.md)             |
| Silhouette, levels, journey, **one line of sight**, towers from below, the judging table                      | [compose](references/compose.md)             |
| Body, ways, camera, fights as a configuration; **what lies under a tent or a lean-to**                        | [room](references/room.md)                   |
| Streets, plots, rings, a town as a list of briefs, growth by level                                            | [streets-plots](references/streets-plots.md) |
| The foot of the walls, doorstep, yard, garden, fence; the setting of one ruin                                 | [plot-edges](references/plot-edges.md)       |
| Load, fall and water told on the ground                                                                       | [traces](references/traces.md)               |
| The plan as data, offline checks, the walk in the engine, the hand-over                                       | [`grey-walk`](references/grey-walk.md)       |
| What has gone wrong, by kind                                                                                  | [faults](references/faults.md)               |

[`assets/sample/site.json`](assets/sample/site.json) shows the shape of a site's plan. It is a form
filled in by hand, not a site that was laid.
