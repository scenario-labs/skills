---
name: scenario-unreal-vegetation
description: "Use when the ground and plants of an outdoor place must be made or mended in Unreal Engine, in any biome: soil, mud, sand, litter, moss, grass, meadows, woods and their edge, hedges, crops, trees, worn yards, snow or ash on them. Also when the ground looks like a lawn, a carpet, tiles or a blurred photo; when white chips lie under an oak or brown discs round trunks; when leaves look like plastic; when an ugly plant was mended and its place is empty; when small stones float; when trees stand in rows or stop on a line; when roots look stuck on; when far trees go bare; when a street or house sits on a raised tray; when players cannot tell what to pick; when a wood costs too much. Covers why each soil lies where it lies, few pictures dressed for all biomes, plant communities, Procedural Vegetation Editor trees, weather on the ground, built ground, price, checks. For relief use scenario-unreal-cartography; for rock scenario-unreal-cliffs."
license: MIT
---

# Unreal ground and plants

**The right soil in the right place, and what grows from it.** A ground is not a texture chosen
because it is fine. It has a cause: the rock under it, the slope, water, wind, sun, feet, the plants
over it, time. Say the causes, and the soil, its neighbor and the border between them follow. So do
the plants.

| Part                                         | Says                                                              | Changes with                     |
| -------------------------------------------- | ----------------------------------------------------------------- | -------------------------------- |
| **The place**, from the map                  | Causes: slope, water, rock, history, who passes                   | The place                        |
| **The rules**, one table                     | Which soil a cause gives, which soils touch, over how many meters | Nothing: one for all             |
| **The matter**, few forms, a palette a rock  | What a soil looks like, dry, damp, under snow                     | The rock, by a file              |
| **The community**, one file a kind of growth | Who grows with whom, how dense, in which form of the land         | The patch's own soil and history |

A new country is a palette, a few rows and its communities. If a job wants a new tool, a
hand-painted patch or a texture of its own, stop: a cause is missing from one of the four.

If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

## Status

On one project, in Unreal Engine 5.9. Every rule in the pages carries how it is known: **E** seen in
the engine, **O** seen offline only, **S** from a source, **K** general knowledge with no source
opened, **C** chosen.

| Seen in the engine                                                                                                                                                                  | Seen offline only                                                                                                                          | Does not hold yet                                                                              |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------- |
| Scree, pebbles, moss, by one material; no tile seen; the far meadow's color; a dense oak wood; hedges, wheat, meadow; turf over old yards; an old oak's foot; snow and ash on roofs | Slopes, bars, holes in the litter, soil under old trees, weed in lines; imperfections; rain and snow on the ground; passages; doors, eaves | A wood that closes within its price; roots bare on a bank; a beech's foot; ruts; rain on walls |

The whole list, to look at first on your own plot: [open](references/open.md).

**No script is carried.** Where a page describes a tool, it gives inputs, answers and numbers, for
you to write it: arrays and a table are enough, with no editor.

## Stance

- **Behavior before beauty.** A plain soil in its right place beats a superb one with no reason.
- **Each place can say why.** One cause, one sentence. A noise frays a limit; it never makes one.
- **What comes down is found below; what is taken leaves a mark.**
- **Never clean, never repeated.** Imperfections, each with its cause.
- **No bare ground without a reason.** Stony earth is a cover; a hole in the plants is not.
- **Find, dress, compose, and only then make.** The same patch known twice from one spot is a fault
  of the rule, not a lack of textures.
- **Plants are communities**, never species sprinkled. An empty layer with its reason is an answer;
  ground emptied by a mend is a fault.
- **No root without a cause. No carpet of leaves without a wood.**
- **Nothing built is raised.** A trodden ground is lower than what it serves.
- **What is not yours is sent back.** You move no hill, no bank, no way. When the place cannot bear
  what is asked, say what it lacks.
- **Judge in the running game, at a person's height, beside a photograph of the same cause.**

## Establish first

| Input                                                                    | Changes                      | When silent                                                                                              |
| ------------------------------------------------------------------------ | ---------------------------- | -------------------------------------------------------------------------------------------------------- |
| The height map, water, ways, walls                                       | Every cause                  | Without heights nothing can be true: ask; unattended, make a small plot with a slope, a brook and a flat |
| The rock                                                                 | Soils, palette, lime or sour | The nearest cliff's; else a plain sandstone, and say so                                                  |
| Climate and season                                                       | Communities, litter          | Temperate, crowns in full leaf                                                                           |
| The history of each patch: cut, grazed, sown, burned, left, and how long | As much as the rock          | Left, sixty years                                                                                        |
| Who made the relief, the liquid, the buildings                           | What is handed to you        | Read the ground; see [files](references/files.md)                                                        |
| Is anything gathered by players?                                         | Which bushes, how high       | No                                                                                                       |
| Must small animals or enemies be seen in the grass?                      | Its height                   | Under 30 cm by the ways                                                                                  |
| The card, the resolution, the time allowed                               | Bones, shadows, ranges       | 12 GB, 2,560 x 1,440; measure                                                                            |
| What is already accepted                                                 | What not to touch            | Leave it                                                                                                 |

Unattended: take the request's words, then the last column, and say what was assumed.

## The order of the work

| #   | Stage             | Do                                                                            | Held when                                        | Read                                                           |
| --- | ----------------- | ----------------------------------------------------------------------------- | ------------------------------------------------ | -------------------------------------------------------------- |
| 1   | **Causes**        | Read the map; ten spots, ten sentences                                        | Each spot says why                               | [causes](references/causes.md)                                 |
| 2   | **Water's edges** | Two unlike banks, a still margin, a shore                                     | A person knows where the flood and the tide stop | [water's edges](references/water-edges.md)                     |
| 3   | **Built ground**  | Ways, yards, doors, years                                                     | Nothing raised; each door reached                | [built ground](references/built-ground.md)                     |
| 4   | **Check**         | Measure the causes again on the pictures                                      | No fault left                                    | [judging](references/judging.md)                               |
| 5   | **Matter**        | Palette from photographs, forms from the library, imperfections               | It holds at 1.7, 6 and 15 m, offline             | [matter](references/matter.md)                                 |
| 6   | **Communities**   | One a patch; six layers each, or a reason                                     | No layer unsaid; the missing are listed          | [communities](references/communities.md)                       |
| 7   | **Trees**         | Preset, bench, numbers read, then the foot                                    | "A tree", then "an old tree"; never "roots"      | [tree](references/tree.md), [foot](references/tree-foot.md)    |
| 8   | **One plot**      | All at once in the engine, 250 m, with a wall, a brook, a wood's edge, a yard | Faults named with their cause                    | [engine](references/engine.md), [faults](references/faults.md) |
| 9   | **Weather**       | Rain, snow, ash through one shared function                                   | A sloping beach has no puddle                    | [weather](references/weather.md)                               |
| 10  | **Price**         | Still, moving, wet; bones, shadows, memory                                    | Written beside the pictures                      | [price](references/price.md)                                   |

**The first hour**: soils as flat colors over the relief. If that map reads true, any matter will
serve it. If it does not, none will.

## From a place to its ground

"A brook in a grazed limestone valley, a wood on one side", worked through:

1. **Rock**: lime. So no heather, thin soil on brows, pale chips where it is thin, and leaves that
   rot by summer.
2. **Slope**: flat floor, sides at 25 degrees. The floor is deep closed turf. The sides stay green
   where nothing broke them, and open in scars under the sheep's tracks, with their earth below.
3. **Brook**, 3 m wide: gravel inside each bend up to the flood's line, bare earth outside, turf to
   the lip where it runs straight and slow.
4. **Beasts**: turf bitten to the water, worn spots where they drink, rush they do not eat, rank
   tufts, then taller grass over 7 to 17 m.
5. **Wood**, long left: closed crowns, so a floor. Crowns in leaf on rich soil: scraps of leaves,
   black crumb, fern, ivy. Its edge: broad oaks, thorn, bramble, tall grass, one birch outside.
6. **The lone ash** in the meadow: grass to its trunk.
7. **The way** along the brook: 5 cm lower, bare in its middle, mud at the ford. No bush above the
   eyes beside it.
8. **After rain**: puddles on the way and at the ford, none on the gravel, none on the slope.

Ask of each step what stands _between_ two of them. That is where the picture is won.

## Read a picture

| It looks like                                                         | First cause to look at                                                                                                                                                  |
| --------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A mown lawn                                                           | Turf where no plant may stand; a meadow with one number                                                                                                                 |
| White chips under an oak                                              | The wood's soil taken from the rock; a tree the ground does not know                                                                                                    |
| Stains on a beach, dark                                               | Weed laid as patches, not as the tide's lines                                                                                                                           |
| Stains on a beach, shining                                            | Puddles where sand drinks                                                                                                                                               |
| A house on a tray                                                     | Something raised                                                                                                                                                        |
| A park                                                                | No slim trees, no fallen wood, no fern                                                                                                                                  |
| Empty, where an ugly plant stood                                      | It was refused or thinned, and nothing took its ground                                                                                                                  |
| Small stones in the air                                               | One sink for all sizes, set upright on a slope                                                                                                                          |
| One great tree whose leaves run, that one walks through or is held in | Its body and its wind are its own, not checked beside the wood: [foot](references/tree-foot.md#what-a-player-meets-there), [wind](references/wind.md#one-wood-one-wind) |
| A post laid on a floor                                                | A log with one age, clean ends, nothing heaped against it                                                                                                               |
| Roots stuck on                                                        | Roots                                                                                                                                                                   |

Forty more, each with its mend: [faults](references/faults.md).

## Quality gates

Counted, before anybody looks: the table of [judging](references/judging.md). The five that matter
most:

- Turf holds three quarters of level drained ground, and less at each steeper step.
- A brook's two banks differ, and its bar's width changes.
- No soil touches one that nature keeps apart; no limit runs straight for 20 m unless men built it.
- Every meter of turf has a plant layer that may stand on it.
- Every trunk is in the list the ground reads.

By eye, in the game:

- A stranger says why it is bare here, which way the water goes, and what the place was used for.
- One knows where one is by the trees.
- At 2 m, looking down, something small is found that nobody expected.
- The way ahead is read from where one stands.
- No tile, no row, no twin, no line where a layer stops.

## Handoffs

- **From scenario-unreal-cartography**: heights, soft ground and its angle, where woods, fields and
  fens lie and why, soil and history of each patch, snow line. The passage between two countries is
  yours; their heights are its own.
- **From scenario-unreal-cliffs**: ledges, joints and feet that can hold a root; the heap under a
  wall. Lichen and film on rock are its own; the plant is yours.
- **From scenario-unreal-water**: levels, kind of bank, wet height, spray, floods. The bank's form
  is its own; mud, weed, reeds and grass are yours.
- **From scenario-unreal-sites and scenario-unreal-buildings**: ways, yards, years, doors, eaves. A
  door with no way is sent back.
- **To scenario-unreal-stone, scenario-unreal-timber and scenario-unreal-ruins**: the shared
  function of the weather, and the plant's mesh. Where a plant takes on a building is the ruins' to
  prove.
- **To and from scenario-unreal-atmosphere**: it gives light, wind, rain and snow; you give the mask
  of closed crowns. Accept no color before its light is held.
- **To scenario-unreal-fantasy-trees**: every plant that could not exist. The wood round it is
  yours.

## References

| To do                                                                                              | Read                                                           |
| -------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Know which soil lies where, beside which, and why                                                  | [causes](references/causes.md)                                 |
| Make the edge of a brook, a pond, a sea                                                            | [water-edges](references/water-edges.md)                       |
| Make a ground hold near and far, with few pictures                                                 | [matter](references/matter.md)                                 |
| Make the floor of a wood                                                                           | [litter](references/litter.md)                                 |
| Choose who grows with whom, edges, passages, what is gathered                                      | [communities](references/communities.md)                       |
| Trees outside a wood: groups, ages, forms, leaning, a view kept open, the check that refuses a row | [company](references/company.md)                               |
| Hedges, sunk lanes, wheat, vines, orchards                                                         | [hedges-and-crops](references/hedges-and-crops.md)             |
| Grow a tree or a small plant                                                                       | [tree](references/tree.md)                                     |
| Grow a spruce, a larch, any tree in whorls; its winter and its snow                                | [conifers](references/conifers.md)                             |
| Fallen trunks, snags, broken stems, stumps: which, how many, how they lie                          | [dead-wood](references/dead-wood.md)                           |
| Join a trunk to its ground                                                                         | [tree-foot](references/tree-foot.md)                           |
| Rain, snow, ash, wet sand                                                                          | [weather](references/weather.md)                               |
| Winter: what stands, lies, is buried; ground that is warm of itself, its belts and small plants    | [winter-and-warm-ground](references/winter-and-warm-ground.md) |
| Yards, streets, paths, ruins' floors, thresholds                                                   | [built-ground](references/built-ground.md)                     |
| Know the words of each file                                                                        | [files](references/files.md)                                   |
| Make crowns, reeds, grass move as they do; what stands still or shakes as one                      | [wind](references/wind.md)                                     |
| Material, PCG, limits of density                                                                   | [engine](references/engine.md)                                 |
| What it costs and what to cut                                                                      | [price](references/price.md)                                   |
| Checks, eyes, photographs                                                                          | [judging](references/judging.md)                               |
| Find a fault by what is seen                                                                       | [faults](references/faults.md)                                 |
| What does not hold, what was only seen offline                                                     | [open](references/open.md)                                     |
| Where a number comes from                                                                          | [sources](references/sources.md)                               |
