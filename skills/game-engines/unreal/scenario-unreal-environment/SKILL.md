---
name: scenario-unreal-environment
description: "Use when a whole outdoor place must be made in Unreal Engine 5.9, before any other skill: a plot, a valley, a coast, a region, with several of rock, water, ice, ground, plants, buildings, ruins, snow, light and air in one view; a new biome; a fantastic country that must be believed. Also when each part is good alone and the picture is false: rock set on a lawn, a bridge on air, a wall on a tray, snow on everything alike, a lamp-lit look at noon, a far view that stops, water that ignores its bank; when two skills answer the same question or none does; when what one part wrote is mirrored, turned a quarter or a hundred times too large in the next; when they must share a frame. Says which skill owns what, in which order, what data passes from one to the next, where joins fail, how the whole is judged, what it may cost. Holds no recipe: relief is scenario-unreal-cartography, rock scenario-unreal-cliffs, plants scenario-unreal-vegetation, light scenario-unreal-atmosphere, a place's plan scenario-unreal-sites."
license: MIT
---

# Unreal environment (a whole outdoor place, and who makes what)

A place is believed at its **joins**: where water meets rock, a wall meets earth, near meets far.
Each skill below makes its own part well. This one says who is asked, in what order, what is handed
over, and what to look at when the parts stand together. It makes nothing, so it repeats nothing: a
recipe is always in the skill it names.

If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap. **Open one skill at a time, when its stage
comes**, and its pages one by one.

**Status.** The skills under it ran in Unreal Engine 5.9 on one project, each to the point its own
page says. The order, the owners and the joins below come from one trial plot of 252 m that held
nearly all of them. That plot is not finished: rock, houses, ruin and brook stood together, and no
whole plot has yet been made from these pages alone. Marks on a number, in all these pages: **E**
read in the engine, **O** offline only, **S** from a source, **K** general knowledge, **C** chosen.

## Who owns the answer

| The question                                                                                                                                             | The skill                                                                                |
| -------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| How high is the ground, and why? Where do water, woods, ways and places lie? Where is the snow line? How does one get back up?                           | scenario-unreal-cartography                                                              |
| What rock is this, how did it break, what fell from it? What stands behind a fall? What form can this wall bear? A natural cave's walls?                 | scenario-unreal-cliffs                                                                   |
| How does water, or any liquid, look, move, wet, spray and freeze? What is a bank made of, and why? Hot springs, their crust, the steam that leaves them? | scenario-unreal-water                                                                    |
| What lies on the ground and grows there: soil, mud, litter, moss, grass, trees and their roots, snow and ash that lie, worn paths and yards?             | scenario-unreal-vegetation                                                               |
| A plant or a tree that could not exist?                                                                                                                  | scenario-unreal-fantasy-trees                                                            |
| Why is there a place here, who made it, what ended it, where do people walk, what is found?                                                              | scenario-unreal-sites                                                                    |
| What is a building's plan, style and rooms? What bears? Lamps, furniture, laying the pieces?                                                             | scenario-unreal-buildings                                                                |
| Anything men built or cut of stone: walls, towers, bridges, paving, quays?                                                                               | scenario-unreal-stone                                                                    |
| Anything of wood, and every roof: huts, tents, palisades, log bridges, doors, hearths, snow on a roof?                                                   | scenario-unreal-timber                                                                   |
| What did years do to a building? How did it break, where do its stones lie, where does ivy take?                                                         | scenario-unreal-ruins                                                                    |
| Sun, hour, sky, clouds, mist, far air? What falls from the sky, with what wind?                                                                          | scenario-unreal-atmosphere                                                               |
| World Partition, landscape import, PCG graphs, HLOD, streaming?                                                                                          | scenario-unreal-world-building                                                           |
| How do I run the editor, import, take a picture? How do I prove a cost?                                                                                  | scenario-unreal-expert; scenario-unreal-pipeline-automation; scenario-unreal-performance |

**A question with two owners is a fault of this table; one with none is said in the report**, never
answered in silence by whoever needs it. Known to have none today: animals, people, enemies; the
sound of a place as a whole.

Many things cross several skills: a fall, a bridge, a camp, snow, a warm spring, a cave. Who speaks
first and who follows, one line a thing: [things](references/things.md). **Read it for each noun of
the request.**

## The order

From what bears to what is borne. A thing is begun when what it rests on is held.

| #   | Stage                                                                                 | Skill                                     | Held when                                                       |
| --- | ------------------------------------------------------------------------------------- | ----------------------------------------- | --------------------------------------------------------------- |
| 0   | **Brief**: one sentence of mood, the nouns, `plot.json`; what the project already has | this one                                  | Each noun has an owner and a cause                              |
| 1   | **A light to judge by**: one sun, one exposure, before any matter                     | atmosphere                                | Two balls read the same twice                                   |
| 2   | **Map and relief**, with water's course and the rock's name                           | cartography                               | Each height, water and way has its reason                       |
| 3   | **The places in gray**: where, why, ways, levels                                      | sites                                     | Walked in gray; what it asks of the ground went back to 2, once |
| 4   | **Rock**                                                                              | cliffs                                    | Its walls stand; seats and falls are written                    |
| 5   | **Water's forms**, offline: banks, falls, what is wet, what is frozen                 | water                                     | Its wet lines are written; no fault of the map left             |
| 6   | **Grounds**: soils, then wear                                                         | vegetation                                | Ten spots say why, as flat colors                               |
| 7   | **Plants**                                                                            | vegetation                                | Each patch has its community                                    |
| 8   | **Built places**, each work made for its spot; then its years                         | buildings, stone, timber, ruins           | Checks at 0; it wears the plot's own rock                       |
| 9   | **All laid**, liquids last                                                            | each its own part                         | Every part is there, even rough                                 |
| 10  | **Air and weather** of this place                                                     | atmosphere, with vegetation for what lies | The reference light still gives true matters                    |
| 11  | **Judged whole**, mended, priced                                                      | this one                                  | The ten questions pass                                          |

**All parts rough and together, before any part fine.** A join is seen only when both sides stand,
and a wall polished alone is polished against the wrong neighbor. What each stage reads and writes,
what runs beside what, a small plot's short path, and how work goes back:
[order](references/order.md).

**Laying is not making.** Plants are made at 7 and laid after the buildings of 8, because what is
under a roof is read from the pieces that stand.

## What passes between them

A skill reads what the one before it _wrote_, never a picture of it nor a guess. The files, their
fields, units, writer and readers, with one plot of 200 m filled in:
[contracts](references/contracts.md).

Four rules hold for all of them:

- **One writer a fact.** The others read. Who finds it false says so to the writer.
- **A missing field is not zero.** Its reader says what it took instead, in the report.
- **Axes are said in the file.** Two orders are in use here, `[east, north]` and `[north, east]`.
  Unsaid, a building lands mirrored, or a quarter from its rock. One way leads to the engine, for
  every skill: X is north, Y is east, no sign changes. An L of two boxes proves it at stage 0.
- **What is written last is what stood.** Growth, snow and lamps read the pieces as made, never the
  plan.

## Where realism is lost

The twelve joins, each with its cause and its owner: [seams](references/seams.md). Look at them
first in every picture. The five that cost most:

- **A thing set on the ground**: rock, wall, tree or stone with a clean line round its foot.
- **One weather on everything**: snow, wet or moss laid by one number, with no shelter and no slope.
- **A stone from nowhere**: a wall in another rock than the country's, a boulder with nothing above
  it.
- **Water that touches nothing**: no wet band, one bank like the other, a pier without a wake.
- **Two lights**: a matter tuned alone, too pale or too clean beside its neighbors.

## The judgment

In the running game, at a person's height, at four distances (2 m, 15 m, 100 m, the whole), one held
exposure, beside photographs of the **same cause**. The grid of ten questions, what is refused, and
when a fault may be called mended: [judgment](references/judgment.md).

**"Mended" is said of what was seen again**, from the same place, in the same light. A changed file
is not a mended picture.

**A fault goes to one owner, as a cause.** Never move, tint, hide or bury what another skill made.

## Another country, or one that could not exist

- Another country is **files alone**: which ones change, which must not:
  [another-country](references/another-country.md).
- A fantastic one is **one law invented, all the rest obeyed**:
  [fantastic](references/fantastic.md).

## The price

One frame is shared by all. The shares to start from, what has been read so far, and what to look at
first when it is passed: [price](references/price.md).

## Establish first

One screen, written as `plot.json` ([contracts](references/contracts.md)), shown back with what was
assumed.

| Input                                    | Changes                                | When silent                                                                                                            |
| ---------------------------------------- | -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| The sentence: what one feels on arriving | Which view is composed first           | Taken from the request's own words                                                                                     |
| Size, and what lies beyond it            | How far relief is drawn                | 250 m dressed, relief 600 m further                                                                                    |
| The country's rock                       | Walls, soils, masonry, springs         | Rocks that true places like it have; among them, the one cliffs has seen in the engine. Name the place                 |
| Season, hour, how cold, for how long     | Snow, ice, leaves, light               | Late summer, 10 in the morning. If snow or ice is asked: midwinter, -12 C for 40 days, 35 cm of snow, none falling now |
| Wind: from where, how strong             | Snow, waves, smoke, leaning trees      | From the west, 3 m/s                                                                                                   |
| Who walks here, or who looks             | Ways, traps, how near a matter is seen | A person: eye 1.7 m; nearest 1.5 m                                                                                     |
| Machine, resolution, frame               | Shares                                 | 2560 x 1440, 16.7 ms, a card of 12 GB                                                                                  |
| What exists and is accepted              | What is not touched                    | Look in the project first; nothing accepted is remade                                                                  |

All the last column is chosen (C).

## Unattended

Never wait. Take the request's words, then the column above, then the default of the skill in
charge. Write each thing taken in `plot.json` under `assumed`. Then:

- **An owner is missing or cannot do it**: write its file by hand from the contract, with the least
  that keeps its neighbors true, mark it `stand_in`, go on. Never leave the join empty: a bank with
  no water skill still has a level and a wet height.
- **A noun has no cause here** (a spring in a rock that gives none): move it to where the cause is;
  if nowhere, give the map the smallest cause, and say so. Never drop it in silence.
- **People are asked for and none exist**: they left an hour ago. Fire, tracks and tools say it.
- **No engine to hand**: stages 0 to 8 are done as files and gray volumes, and the report says that
  nothing was seen.
- **Three different tries at one fault**, then it is written as open, and the work goes on.
- **No service that is paid for, no asset bought, nothing accepted overwritten**, unless the task
  says so.
- **At the end say**: what stands, what each skill lacked, what was assumed, what was never seen in
  the engine.

## Common mistakes

| Mistake                                                  | What it gives                                                        | Instead                                                                        |
| -------------------------------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Each skill run to its end, then all put together         | Fine parts, false joins                                              | All rough at stage 9, then mend                                                |
| The view drawn first, causes found after                 | A stage set                                                          | A cause, then where it is seen best                                            |
| A work taken from another place to go fast               | Another rock, a deck over nothing                                    | Made for its spot, from the plot's rock                                        |
| A fault hidden by mist, a bush or a boulder              | The next eye finds it                                                | The cause, to its owner                                                        |
| Everything asked put in one view                         | A fair                                                               | One great thing seen early, the others found                                   |
| Water, haze or moss that keeps a body; a part laid twice | A wall nobody sees; feet that walk on a river; surfaces that flicker | [order](references/order.md#what-has-no-body), "Laying" and "What has no body" |
| An ugly thing taken away, and nothing in its place       | An empty brow                                                        | Its owner puts what passes there, in the same change                           |

## Pages

| To do                                                                                   | Read                                                                                 |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Follow the stages; lay, and what has no body; work beside; send work back; a small plot | [order](references/order.md)                                                         |
| Know who speaks first of a fall, a bridge, a camp, snow                                 | [things](references/things.md)                                                       |
| Know a file's fields, units, axes; one plot filled in                                   | [contracts](references/contracts.md), [plot_200m.json](assets/sample/plot_200m.json) |
| Look at the joins                                                                       | [seams](references/seams.md)                                                         |
| Judge, refuse, call mended                                                              | [judgment](references/judgment.md)                                                   |
| Make another country from files                                                         | [another-country](references/another-country.md)                                     |
| Make a place that could not exist                                                       | [fantastic](references/fantastic.md)                                                 |
| Share a frame                                                                           | [price](references/price.md)                                                         |
