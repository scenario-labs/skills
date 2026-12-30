---
name: scenario-unreal-water
description: "Use when any liquid of an outdoor place must be made or mended in Unreal Engine 5.9: a river, brook, rapids, low steps, a waterfall, pool, lake, spring, the sea and its shore, ice, a frozen fall, a hot spring, or lava, tar, mud, a milky or glowing water by changing one file. Also when water looks false: like plastic, jelly, paint or a flat sheet; a fall like a veil, straws or plaster; foam like spilt milk or marbled paper; a stone or a bridge pier that the current ignores; a stream with no depth or a blurred bed; one straight line where river meets sea; a sea that stops; a lake that heaves; mist on a tiny step; ice like blue glass or white plastic, icicles in a comb, steam like smoke; or when water costs too much. Covers discharge, bed, surface, falls, foam, still water, waves, ice, heat, other liquids, engine, price, checks. A river's place on the map is scenario-unreal-cartography; a fall's rock scenario-unreal-cliffs; puddles, mud, wet sand scenario-unreal-vegetation; rain scenario-unreal-atmosphere."
license: MIT
---

# Unreal water, and any other liquid

**The ground and the flow say where water is, how fast it goes and where it breaks. Water is never a
surface laid on top.** So a river, a step, a fall and a pool are not four effects. They are one
liquid on four grounds, and it passes from one to the next with no line that is seen. That passage
is the first thing judged.

| Part                                      | Says                                                                    | Changes with          |
| ----------------------------------------- | ----------------------------------------------------------------------- | --------------------- |
| **The ground**, from the map and the rock | Where water can be: bed, lip, stones, piers, level                      | The place             |
| **The flow**, one number a river          | How wide, deep and fast; so how it looks                                | The river, the season |
| **The laws**, one table                   | What a depth and a speed give: smooth, rippled, broken, falling, frozen | Nothing: one for all  |
| **The liquid**, one file                  | What it is: color, density, viscosity, tension, air, heat, light        | The liquid            |

A new liquid is a file. A new river is a line and a number. If a job wants a tool of its own, a foam
painted by hand or a sheet moved until it looks right, stop: a cause is missing from one of the
four.

If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

## Status

On one project, in Unreal Engine 5.9. Each rule carries how it is known: **E** seen in the engine,
**O** made and seen offline only, **S** from a source, **K** a known law or arithmetic from one,
**C** chosen by eye or by judgment.

| Seen in the engine                                                                                                                                                                                                                                       | Offline only                                                                                 | Does not hold yet                                                                                                                                                                   |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Falls of 1.5 to 95 m, whole, near and far; stones that part them; low steps on real stones; a brook that goes round what stands in it; dry sea of one piece; lava and tar falling. **On a bench alone**: a frozen fall in a low sun, a clear pool, steam | The heat of a stream, where it closes; ice on a real river; a spring's forms on a real slope | The skin over the white at a low step's foot; a pier's cushion; the skyline under rain; a frozen fall at noon; the blue of a hot pool; waves that break and run up a beach; a sound |

The whole list, and what is being worked on now: [open](references/open.md). **No script is carried
yet.** Each page gives inputs, answers and numbers, enough to write the tool; the scripts to come
are named there.

## Stance

- **Realism first.** Beside a photograph of the same flow on the same rock, never beside a memory of
  water.
- **Water knows what stands in it.** It rises before a stone, parts, slackens behind. This is solved
  once, offline, and worn as pictures: in play, one stone or a thousand cost the same.
- **A fall has a body.** A depth of drops that hides what is behind it by its thickness, never a
  sheet with holes.
- **A stream has a depth.** The bed is seen through it and fades by color, red first.
- **White has a cause**: water that loses its speed. It is born there, carried, and dies.
- **Few numbers, held by laws.** One flow for the whole river. What is set by hand is said to be.
- **What is not yours is sent back.** You move no course, no level, no rock. When the water cannot
  be what the map says, say by how much; the map is mended.
- **Cold is heat that leaves.** Ice is where the sum says so, not where winter is wished.

## Establish first

| Input                                                 | Changes                                | When silent                                                                                            |
| ----------------------------------------------------- | -------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| Heights, the river's line, its falls                  | Everything                             | Without heights nothing can be true: ask; unattended, make a small sloping plot with a step and a pool |
| `flow_m3_s`                                           | Width, depth, speed, body of each fall | From the width drawn: flow = (width / 4) squared ([flow](references/flow.md))                          |
| The rock, and each fall's lip, hollow and pool as cut | Where water leaves, what it strikes    | A lip with notches, on the map's own drop                                                              |
| Which liquid                                          | The file                               | `clear`                                                                                                |
| Season, cold, wind                                    | Flow, ice, waves, steam                | Late summer; no ice; wind 3 m/s from the west                                                          |
| What stands in the water: stones, piers, posts        | Wakes                                  | Read the pieces as built; with no stones, those the flow could not carry                               |
| Does a person wade, swim, fall in?                    | Depth, ice that bears                  | Wades; no pool deeper than the project's body allows                                                   |
| The card, resolution, milliseconds allowed            | Shares                                 | 12 GB, 2560 x 1440, 1.4 ms for all that is water                                                       |
| What is accepted                                      | What is not touched                    | Leave it                                                                                               |

Unattended: take the request's words, then the last column, and say what was assumed.

## The order of the work

| #   | Stage                                                                                             | Held when                                                     | Read                                                                         |
| --- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 1   | **Read the ground**: line, levels, falls, stones. One flow a river, springs and tributaries added | Flow = width x depth x speed at every point, within a fifth   | [flow](references/flow.md)                                                   |
| 2   | **Say how each stretch behaves**, and why; refuse what cannot be                                  | Each stretch has a word and a cause; no fault of the map left | [flow](references/flow.md), [files](references/files.md)                     |
| 3   | **Solve what stands in it**, offline                                                              | The known cases pass; no water goes through a stone           | [river](references/river.md)                                                 |
| 4   | **Falls and steps**, on the rock as cut                                                           | One lip and one drop, read by all                             | [falls](references/falls.md), [low steps](references/low-steps.md)           |
| 5   | **Still water, sea, mouth**                                                                       | Each surface has one owner at every point                     | [still water](references/still-water.md), [sea](references/sea-and-shore.md) |
| 6   | **Foam**, born by the flow                                                                        | It goes with the water, and stops                             | [foam](references/foam.md)                                                   |
| 7   | **Cold and heat**, if the place says any                                                          | Open and closed agree with the sum                            | [ice](references/ice.md), [warm springs](references/warm-springs.md)         |
| 8   | **Write the wet lines** for those who come after                                                  | Level, bank, wet, spray, flood, side by side                  | [files](references/files.md)                                                 |
| 9   | **Lay**, after the buildings: a pier must be there to be read                                     | Laying twice gives one water; nothing failed in silence       | [engine](references/engine.md)                                               |
| 10  | **Judge, then price**                                                                             | The eyes pass, at one held exposure                           | [judging](references/judging.md), [price](references/price.md)               |

**All stretches rough and together before any one fine.** A perfect fall over a painted brook is the
usual failure.

**The first hour**: draw depth and speed as flat colors along the river, with the stones on them. If
one can say from that map where it is loud, where it is deep and where one would cross, the rest
will serve it.

## One liquid, many grounds

| Behavior     | When                                        | What one sees                                        |
| ------------ | ------------------------------------------- | ---------------------------------------------------- |
| Still        | No slope                                    | The sky, the bed at the edge, a ripple from the wind |
| Glide        | Froude number under 0.18                    | Smooth, dark by depth, slow lines                    |
| Run          | 0.18 to 0.41                                | Ripples, a bed that shivers                          |
| Riffle       | Over 0.41, or stones a quarter of the depth | Broken light, short white                            |
| Rapid        | Slope over 3%, on blocks                    | Tongues between stones, white under each             |
| Step         | The bed drops 0.3 to 5 m                    | Panels, white at the foot, a dark pool               |
| Fall         | It drops more                               | A body that breaks, spray, a wet wall                |
| Spring       | Water out of a joint                        | A thread, wet rock                                   |
| Mouth, shore | It meets the sea                            | It widens, thins, becomes the sea                    |
| Frozen       | Heat 0, slow enough, long enough            | Sheet, shelf, dam, curtain                           |

## Read a picture

| It looks like                                                      | First cause to look at                                                                                                     |
| ------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| A sheet laid on the ground                                         | Level, bank and bed do not agree                                                                                           |
| Water passes through the stone                                     | The flow was not solved round it, or the stone came later                                                                  |
| A veil, a curtain of nylon                                         | No depth in the fall; a picture that slides on a still mesh                                                                |
| Plaster, flakes                                                    | A cover cut by a threshold; drops grown with distance                                                                      |
| Spilt milk, marbled paper                                          | Foam with one threshold; ripples carried too long                                                                          |
| A white net with round holes on a brook                            | The sea's foam on fresh water, whose white is under its surface                                                            |
| A blurred bed under a hand of water                                | Refraction that ignores the depth                                                                                          |
| Yellow or acid pools                                               | The wrong color dies first                                                                                                 |
| A pane of blur across a cave's mouth or a door, far from any water | The sea's sheet, which climbs with the land unseen: [engine](references/engine.md#the-sheet-nobody-sees-and-that-is-drawn) |
| Feet that walk on the water                                        | The sheet has a body: scenario-unreal-environment, page `order`                                                            |
| A ruled line on the sea                                            | Two surfaces, or a tile's edge                                                                                             |

All of them, each with its mend: [faults](references/faults.md).

## What the eye refuses

- Water that climbs, that starts beside its lip, or ends on nothing.
- White with no cause upstream of it. Foam past the water that is stirred.
- A stone or a pier with no sign of it in the current.
- A fall with an edge like a card's, or a straight weir across its lip.
- Two banks alike, all along.
- One texture known again.
- Ice where it is warm or fast; a frozen fall with no water left in it.
- Glow over a whole surface.

## Handoffs

- **From scenario-unreal-cartography**: heights, the river's line and levels, `flow_m3_s`,
  `springs`, lakes, where it falls and why. A river's place is its own.
- **From scenario-unreal-cliffs**: lip, face, hollow, pool, fallen stones. The rock of a fall is its
  own; it reads your wet numbers.
- **From scenario-unreal-buildings and scenario-unreal-stone**: `piers` in `built.json`. Bridges and
  quays are theirs, and how a wet wall looks, with scenario-unreal-ruins.
- **From scenario-unreal-atmosphere**: the sky that is mirrored, the wind, the cold, rain that
  falls. Steam is yours until it leaves the water, then its own.
- **To scenario-unreal-vegetation**: the wet lines, `warm_w_m2`, `bare`. Wet sand, puddles, mud,
  reeds, frost on grass, snow on the ice are what the ground makes of water: its own.
- **To scenario-unreal-environment**: axes `[north, east, up]` in all you write; the order of a
  whole place.

## References

| To do                                                         | Read                                                                                                 |
| ------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Turn a flow into width, depth, speed, bed and banks           | [flow](references/flow.md)                                                                           |
| Make a running surface; stones, piers, color, bed             | [river](references/river.md)                                                                         |
| Make a fall over 5 m, and its foot                            | [falls](references/falls.md)                                                                         |
| Make steps of 0.3 to 5 m                                      | [low-steps](references/low-steps.md)                                                                 |
| Make a pool, a lake, a marsh                                  | [still-water](references/still-water.md)                                                             |
| Make the sea, waves, a mouth                                  | [sea-and-shore](references/sea-and-shore.md)                                                         |
| Make white water that lives and dies                          | [foam](references/foam.md)                                                                           |
| Freeze a brook, a pool, a fall                                | [ice](references/ice.md)                                                                             |
| Make a hot spring, its crust, colors and steam                | [warm-springs](references/warm-springs.md)                                                           |
| Change the liquid: lava, tar, mud, milk, light; one filled in | [another-liquid](references/another-liquid.md), [glacier_milk.json](assets/sample/glacier_milk.json) |
| Know each file's fields; a cold brook filled in               | [files](references/files.md), [cold_brook.json](assets/sample/cold_brook.json)                       |
| Lay it in the engine; what fails in silence                   | [engine](references/engine.md)                                                                       |
| Know the cost and what to cut                                 | [price](references/price.md)                                                                         |
| Find a fault by what is seen                                  | [faults](references/faults.md)                                                                       |
| Prove and judge                                               | [judging](references/judging.md)                                                                     |
| Film it; know if it goes, beats or tears                      | [motion](references/motion.md)                                                                       |
| Know what does not hold                                       | [open](references/open.md)                                                                           |
| Trace a number                                                | [sources](references/sources.md)                                                                     |
