---
name: scenario-unreal-atmosphere
description: "Use when the light, air or weather of an outdoor place must be made or mended in Unreal Engine: sun, hour, sky, clouds, haze, mist in hollows, marsh fog, light shafts, dusty air, snow light, a cave's dark, things that glow, the passage from one region's air to the next; weather over it: rain, storm, falling snow, falling ash. Also when a picture is brown, orange, milky, gray, flat or violet; when snow, foam or chalk reads cream; when mist looks like dirty smoke or draws a ruled line; when far hills stand at arm's length; when every region has the same sky; when fog glows in a room or a cave; when no sunbeam shows; when the sky jumps at a border; when volumetric fog or clouds cost too much. Covers one reference light to judge by, an air as a file of numbers from one sentence, mist laid by the relief, the light in a mist, the engine's settings, the price. For rooms, lamps and indoor exposure use scenario-unreal-buildings; for the relief scenario-unreal-cartography; for rock scenario-unreal-cliffs."
license: MIT
---

# Unreal atmosphere (the light and the air of a country)

**One sun, many airs.** A world has one sun, one sky and one size. What changes from a coast to a
marsh is what stands between the sun and the eye: water, salt, dust, ash, and how high it is mixed.
So a region never says a light: it says its air, in one file.

| Part                                            | Says                                                                     | Changes with         |
| ----------------------------------------------- | ------------------------------------------------------------------------ | -------------------- |
| **The world**, [world.json](scripts/world.json) | The sun and its path, the size distances are read at, the eye's exposure | Nothing: one for all |
| **The laws**, [rules.json](scripts/rules.json)  | What damp, salt, dust and ash do to light; when mist stands              | Nothing: one for all |
| **The air**, one file a region                  | One line: how damp, how salt, how high, mist or not, what must stand out | The place            |
| **The ground**, read from the height map        | Where cold air lies, where crowns close                                  | The relief           |

A second sun, a tint on the fog or an hour by hand in a region's file: stop, a cause is missing from
one of these four.

If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

## Status

On one project, in Unreal Engine 5.9. In the pages a letter says how a thing is known: **E** seen in
the engine, **O** worked out offline only, **S** from a source (the engine's own code included),
**K** known law or memory, **C** chosen by eye.

| Seen in the running game                                                                                                                                                        | Computed only                                                                                                               | Does not hold yet                                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| The air by distance; dawn mist in hollows, gold toward the sun, gray away; beams in a wood; no mist in a closed room; a white noon, a gold evening; a cave read by its openings | The share of contrast kept at each distance; the glide from one air to the next, never filmed; two airs no region wears yet | A marsh seen from above; a cloud laid in an ash sky; a cheaper cloud; a column of sun in a cave; the last 3 to 5% of green |

**Weather**: rain and snow were seen falling; ash was refused once, mended by number, not seen
since. No script of weather or of dark places ships.

The scripts give the project's own numbers for all twelve airs. They print what to set; the actor
that sets it each frame is C++ you write: [engine](references/engine.md) says what and why. All that
is missing: [open](references/open.md).

| Script                                 | Makes                                                                                                                                           |
| -------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| [air.py](scripts/air.py)               | `check`, `table`, `bake` an air; `set`: each engine number at one hour and one spot, light of the mist included; `scale`: the size of the world |
| [hollows.py](scripts/hollows.py)       | From a height map: the floor cold air lies on, how much of a hollow each spot is, how closed the crowns are                                     |
| [read_light.py](scripts/read_light.py) | From a picture: red over blue, and green over both                                                                                              |
| [airs/](scripts/airs/)                 | The twelve airs, one file each                                                                                                                  |

`air.py` needs Python alone; the two others numpy and Pillow, `hollows.py` scipy too. Each prints
its usage.

## Stance

- **Nature first.** Every number has a cause outdoors: damp, wind, height, cold air running down. A
  number with no cause is a filter.
- **Never a tint on the fog.** Color is what a matter takes from the light. Ash and dust take the
  blue; water takes nothing.
- **Light hides nothing.** An air that covers a poor rock, or a glow with no source, is refused.
- **Near things stay clean.** What stands within 300 m is never washed out, unless a closed view is
  the place's own character.
- **What must be seen far off is named first**, with its distance, and the air is checked against
  it.
- **Judge in the running game, at a person's height**, beside a photograph, under one light held
  still.
- **A fault is mended in the law or in the air's line**, never in one picture.

## Establish first

| Input                                        | Changes                                        | When silent                                 |
| -------------------------------------------- | ---------------------------------------------- | ------------------------------------------- |
| The sentence: "a cold marsh at dawn"         | Which air is nearest                           | Ask for one; unattended, `upland`           |
| How wide the valleys are, in meters          | The size of the world, the first number to set | Read the height map                         |
| What must stand out, and how far             | Whether the air may be thick                   | The tallest thing in sight, at its distance |
| The sea near, the wind, the height, the damp | The line                                       | The nearest recipe's                        |
| Fixed hour or moving clock                   | Whether curves move                            | Moving; the files serve both                |
| A height map, and a mask of the wood         | Mist and beams                                 | No mist, no near air                        |
| Can C++ be written?                          | What moves with the eye                        | One hour, one hollow, set by hand           |
| What of the scene is already accepted        | What a new sun or a new exposure would undo    | Leave the sun and the exposure              |

Unattended: take the request's words, then the last column, and say what was assumed.

## The order of the work

| #   | Stage                    | Do                                                                                   | Held when                                                 | Read                                                                       |
| --- | ------------------------ | ------------------------------------------------------------------------------------ | --------------------------------------------------------- | -------------------------------------------------------------------------- |
| 1   | **Reference**            | The picture's white, said once; two balls, one exposure held, three hours of one sun | The white ball at noon: red over blue 0.95 to 1.05        | [reference light](references/reference-light.md)                           |
| 2   | **Size**                 | `air.py scale <valley width>` into `world.json`                                      | The far side of the valley is a plane behind, not a model | [distance](references/distance.md)                                         |
| 3   | **Air**                  | Copy the nearest recipe, change its line, `check`, `table`                           | No fault; what must stand out does                        | [recipes](references/airs.md), [the file](references/air-file.md)          |
| 4   | **Ground**               | `hollows.py` on each square, if there is mist or a wood                              | Hollows are where a person would say so                   | [mist and relief](references/mist-and-relief.md)                           |
| 5   | **Mist's light**         | `air.py set` with the spot's words; then the sky actor                               | White at noon, gold toward a low sun, gray away           | [mist light](references/mist-light.md)                                     |
| 6   | **Beams, clouds**        | Near air under crowns; floor, thickness and cover of clouds                          | One beam, dark between                                    | [clouds and shafts](references/clouds-and-shafts.md)                       |
| 7   | **Passage**              | Every number by the share of each region                                             | No step, and no shadow turns                              | [passage](references/passage.md)                                           |
| 8   | **Weather; dark places** | What falls, laid on the air; the eye by boxes under rock                             | Dry under a roof; the way read by its openings alone      | [weather](references/weather.md), [dark places](references/dark-places.md) |
| 9   | **Judgment**             | Fixed eyes, three hours, four bearings from the sun; free eye last                   | The region is known by its air alone                      | [judging](references/judging.md)                                           |
| 10  | **Price**                | Read the frame on the card; cut what is not seen                                     | Written beside the pictures                               | [price](references/price.md)                                               |

**The light comes before what it lights.** Rock, water and leaves are accepted under it: a sun
changed late has them all judged again.

## From a sentence to an air

"A cold marsh at dawn", worked through:

1. **What is in the air?** Still water, no slope, no wind: `damp` 1, light `wind`, `salt` only if
   the sea is near.
2. **Where does it lie?** Everywhere, since a marsh is itself the hollow: `mist` with `everywhere`.
   Cold holds it past morning: `all_day`; leave it out and it burns off with the day.
3. **How thick at the eye?** Say a distance: contrast falls to 4% at 3.2 / `per_m` meters at the
   mist's top. 0.022 gives about 150 m.
4. **How high?** `half_m`: it halves every so many meters. At 4 a tower's head stands clear.
5. **What stands out?** The tower: `[["the tower", 1]]`. `closes_view`: true, since the near is
   meant to be lost.
6. **Cold?** Never a blue tint. Cold is a pale low sun, no dust, little reddening, and what frost
   does to the ground.
7. `python scripts/air.py check my_marsh.json`, then `table`, then
   `set my_marsh.json 6.7 pool=1 level=2 eye=3.7 ground=2`.

## Which air is nearest

| The place                                                    | Start from                                                                   |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------- |
| Fields, hills, mixed country                                 | `upland`                                                                     |
| A coast in wind; the same with surf and a low sheet of cloud | `sea_haze`, `chalk_coast`; `salt_haze`                                       |
| Dales with cold nights                                       | `hollows`                                                                    |
| A closed wood                                                | `crowns`                                                                     |
| A dry, high, cold plain                                      | `cold_steppe`                                                                |
| Water with no slope                                          | `marsh_fog`                                                                  |
| Burned land, a volcano, a great fire                         | `ash`                                                                        |
| A canyon, a deep street of rock                              | `gorge`                                                                      |
| Snow on the ground                                           | `snow`                                                                       |
| A pass or a crest in the cloud                               | `under_cloud`                                                                |
| Rain, snow or ash that falls                                 | The place's own air, and a [weather](references/weather.md) over it          |
| A desert                                                     | None was made. `cold_steppe` with `dust` 0.5 to 1, and say it was never seen |

## Read a picture

Measure a mist or a horizon with `read_light.py`, at one held exposure.

| The picture is                    | Number                                           | First cause to look at                                                                                                    |
| --------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| **Brown** or orange at noon       | Red over blue over 1.2 in a mist                 | The engine's mist keeps the bare sun's color                                                                              |
| **Violet**                        | Green over the two under 0.98                    | At dusk, the engine's ozone; in a mist, too much of it taken, or a tint: [reference light](references/reference-light.md) |
| **Milky**                         | A rock at 300 m keeps under 85%                  | Fog's own color, or near air too thick                                                                                    |
| **Flat**                          | Two hills a kilometer apart read alike           | The air of a planet over a small world                                                                                    |
| **Gray** where it should be white | The mist's mean stays near mid gray              | The free eye closes on a white view                                                                                       |
| **Cream** on snow, foam, chalk    | A white ball beside it reads the same within 10% | The sun's temperature, not the matter: [reference light](references/reference-light.md)                                   |

Each with its mend, and the others: [faults](references/faults.md).

## Quality gates

Counted, before anybody looks:

- `air.py check` holds for each air: each landmark keeps 5% of its contrast at the worst hour; at
  300 m a rock keeps 85%, or the air says it closes the view.
- Each square of the map has its ground file. Without it there is no mist, and nothing says so.
- In a mist, away from the sun, red over blue is between 0.9 and 1.05, and green over the two at
  least 0.98.
- No fog inside a closed room, with the thickest air outside.

By eye, in the game:

- **Which country is this, and what hour?** Answered from a picture with no landmark in it.
- Three planes at least stand one behind another, each paler, none cut out.
- Walking into a mist, its edge is never a line.

## Handoffs

- **From scenario-unreal-cartography**: the height map, the sea's level, which valleys hold cold
  air, what must be seen from where.
- **From who makes the plants**: the mask of closed crowns, and gaps. A beam needs a gap 2 m wide;
  this skill makes the beam seen, not the gap.
- **To scenario-unreal-cliffs, scenario-unreal-stone** and to who makes plants: the reference light
  all matters are judged under.
- **To scenario-unreal-buildings**: the daylight outside a window at each hour. Lamps, windows and a
  room's exposure are its own.
- **To scenario-unreal-vegetation**, and through its one function to stone, roofs and rock: what
  falls, how much, how long, the wind's bearing. What lies is theirs.
- **To scenario-unreal-water**: the sky it mirrors, the wind and `air_c`. A waterfall's spray and
  fog are its own.
- **From scenario-unreal-cliffs**: a cave's openings and shaft. **To every matter that shines**: the
  contract `glow`.
- **To scenario-unreal-sites**: the hour and the bearing at which a place is best met, and what the
  air hides at each distance.
- Units, Lumen and shadow settings in general: `scenario-unreal-lighting-rendering`.

## References

| To do                                                                                                      | Read                                                 |
| ---------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Make noon white; hold one light to judge every matter by; matter or light at fault; the hour, a winter sun | [reference-light](references/reference-light.md)     |
| Judge a shade: too blue, too dark, lilac under trees                                                       | [shade](references/shade.md)                         |
| Keep far planes apart; make a sky pale or deep                                                             | [distance](references/distance.md)                   |
| Know every word of an air's file                                                                           | [air-file](references/air-file.md)                   |
| Lay a mist by the relief; banks and summit clouds                                                          | [mist-and-relief](references/mist-and-relief.md)     |
| Make a mist white, gold or gray, never brown                                                               | [mist-light](references/mist-light.md)               |
| Get beams in a wood; choose clouds                                                                         | [clouds-and-shafts](references/clouds-and-shafts.md) |
| Take one of the twelve airs; a bright country                                                              | [airs](references/airs.md)                           |
| Pass from one air to the next                                                                              | [passage](references/passage.md)                     |
| Give the wind its speed and its gusts, one for all it moves                                                | [wind](references/wind.md)                           |
| Make rain, snow or ash fall, and know what it changes                                                      | [weather](references/weather.md)                     |
| Light a cave or a deep wood; set the eye by boxes; `glow`                                                  | [dark-places](references/dark-places.md)             |
| Find a fault by what is seen                                                                               | [faults](references/faults.md)                       |
| Look, measure, and say what is refused                                                                     | [judging](references/judging.md)                     |
| Set the components, write the C++                                                                          | [engine](references/engine.md)                       |
| Know what it costs and what to cut                                                                         | [price](references/price.md)                         |
| Know where a number comes from                                                                             | [sources](references/sources.md)                     |
| Know what does not hold, what was not seen                                                                 | [open](references/open.md)                           |
