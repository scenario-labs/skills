---
name: scenario-unreal-cliffs
description: "Use when a rock wall must be made for Unreal Engine, in any rock and any form: a sea cliff, a gorge or canyon wall, a crag, a brow, a hollow, a natural arch, the rock of a waterfall, a natural cave, its rooms and shaft, the heap at a wall's foot, loose stones. Also when rock looks like modeling clay, concrete, crumpled paper, brickwork or paving; when its beds are even bands; when the same piece is known again along a wall; when an arch looks put down or a hollow has no reason; when a cliff reads well far off and dies at 3 m; when a piece takes too long, too much memory or too many triangles. Covers the geology, the cause of each form, the rock's data, the cutting, the colors, the laying, the ledges a plant can take, the judging. For the map and its relief use scenario-unreal-cartography; for dressed stone scenario-unreal-stone; ruins scenario-unreal-ruins; the composition of a place scenario-unreal-sites."
license: MIT
---

# Unreal cliffs (a rock wall from its geology)

A wall is made of **closed blocks of one rock, broken along the planes that rock has**. Three things
say it, and they never mix:

| Part                           | Says                                                       | Changes with                        |
| ------------------------------ | ---------------------------------------------------------- | ----------------------------------- |
| **The rock**, one file a rock  | Its planes, how it breaks, how it falls, how it weathers   | The rock alone                      |
| **The mass**, one line a piece | The blocks in their place: a calm wall, a heap, an arch    | The place and its cause             |
| **The engine**, one for all    | Breaks any mass by any rock, tests it, thins it, writes it | Nothing: it has no number of a rock |

If a job asks for a tool of its own, or writes a number of the rock twice, stop: the fault is in one
of the three parts.

If a sibling skill named here is missing from your available skills, load it with `skill_get`
(Scenario MCP) or ask the user to install it (https://github.com/scenario-labs/skills#install);
unattended, proceed from tool schemas and flag the gap.

**Status**, in Unreal Engine 5.9, on one project:

| Rock                                           | Seen                                                              |
| ---------------------------------------------- | ----------------------------------------------------------------- |
| White limestone in level beds                  | In a game, near and far, and laid on a coast                      |
| Slate in leaning sheets                        | In the engine, on a trial plot; seven bearings in gray            |
| Red sandstone, one bed of 60 m on a bedded one | In the engine, on a trial plot                                    |
| Granite; basalt in columns                     | In the engine, one short wall each; a dark granite, offline alone |
| Any other                                      | Never made: a sheet of geology alone                              |

One natural cave was made in the limestone and walked in a running game.

No figure is a law: each says where it was measured. What does not hold: [open](references/open.md).

| Script                                                                                                                                                 | Played by                                       | Makes                                                                                                                                                |
| ------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `hew.py`, in [cutter/](scripts/cutter/)                                                                                                                | system Python, which starts Blender             | **The pieces**: any rock of [rocks/](scripts/rocks/), any mass of [masses/](scripts/masses/)                                                         |
| `piece_views.py`, in `cutter/`                                                                                                                         | Blender                                         | A piece in gray, near and far                                                                                                                        |
| `arch_plan.py`, `arch_body.py`, `arch_cut.py`, in `cutter/`                                                                                            | system Python                                   | An arch: outline, body in your ground, parts                                                                                                         |
| [plain_project.py](scripts/plain_project.py)                                                                                                           | system Python                                   | An empty project to try a rock in                                                                                                                    |
| [prepare_surface.py](scripts/prepare_surface.py), [living_rock_pictures.py](scripts/living_rock_pictures.py), [make_blotch.py](scripts/make_blotch.py) | system Python                                   | The pictures of a rock, from its photographs                                                                                                         |
| [wall_ground.py](scripts/wall_ground.py)                                                                                                               | system Python                                   | `read`: the walls of a height map. `make`: the ground of a stack or a gorge, to try things on                                                        |
| [causes.py](scripts/causes.py), [causes.json](scripts/causes.json)                                                                                     | system Python                                   | `read`: the places with a cause, a fall's rock, what the others lack. `why`: one spot, one form                                                      |
| [bearings.py](scripts/bearings.py)                                                                                                                     | system Python                                   | Which way a piece may look, read by `wall_line`                                                                                                      |
| [wall_line.py](scripts/wall_line.py), [scree.py](scripts/scree.py)                                                                                     | system Python                                   | Which piece stands where, the stones of the slopes, and the counts                                                                                   |
| [wall_seen.py](scripts/wall_seen.py)                                                                                                                   | system Python                                   | The hill still seen bare from the ways, by rays; over 2% of a wall is refused. `--look` a picture, `--section` ground and rock in section every 10 m |
| [seats.py](scripts/seats.py), [traps.py](scripts/traps.py)                                                                                             | system Python                                   | Of the rock laid: ledges and joints for roots; hollows that trap a walker                                                                            |
| `living_rock.py`, `import_rock.py`, in [unreal/](scripts/unreal/)                                                                                      | the editor                                      | The material, an instance a rock; the pieces, with Nanite and collision                                                                              |
| `rock_plot.py`, `lay_wall.py`, in `unreal/`                                                                                                            | the editor, then the game for `eyes` and `cost` | A level to judge in, the wall stood in it, its pictures, what a frame costs                                                                          |

In an empty project, in order: `hew`, `plain_project`, `living_rock_pictures`, `living_rock`,
`import_rock`, `wall_line`, `rock_plot make`, `lay_wall`, `rock_plot eyes`. The editor's scripts run
headless by `-ExecutePythonScript="<script> <words>" -RenderOffscreen`, paths whole.
`rock_plot eyes` plays the level as a game: its docstring gives the line.

## Stance

- **A rock is described by its physics, and its look is deduced.** Nothing is chosen because it is
  pretty.
- **What is remembered is laid once.** A running wall repeats only what nobody could describe;
  arches, alcoves, pillars and great heaps are events.
- **Calm wall is the rule; a form is the exception.** A hollow, a brow or an arch needs a cause read
  in the ground. With none it is refused; say what the place would need.
- **Edges come from taking bodies away.** An edge is where two true surfaces meet; a skin that is
  pushed is modeling clay.
- **Detail is born of imperfection.** Breaks crowd here and leave there bare; beds are unequal.
- **What fell answers what is missing**: same shape, same rock, same volume swollen by a fifth to
  two fifths, unless water took it.
- **A form and its wall are one structure**: the same beds at the same heights, the same joints. An
  arch is what is left of a wall.
- **Every shape is made here.** An image or a bought model teaches the eye; it is never cut.
- **The game's own light judges**, near and far, in sun and in shade.
- **A wall one can fall from has a way back up**, and the map gives it, with a cause.
- **Every slope is a wall, ground at rest, or it yields**: nothing between.
- **A fault is mended in the method**, never on one model.

## Establish first

| Input                                                     | Changes                                           | When silent                                                    |
| --------------------------------------------------------- | ------------------------------------------------- | -------------------------------------------------------------- |
| The rock: a name, a photograph, or a place on a map       | Everything                                        | Ask the seven questions of a photograph of one true place      |
| The place: ground, water, rim, height, which way it looks | Which forms are allowed, and the size of the wall | Read it from the ground's data; with no ground, calm wall only |
| The form that is wished for, if any                       | A request, not an order                           | None                                                           |
| Eye height, nearest and farthest stand                    | How fine the skin is and where                    | 1.7 m; 3 m and 200 m                                           |
| What the walker can climb                                 | Ways back up, traps                               | Read from the project's profile                                |
| Budget: triangles a piece, memory, frame                  | The mass's weight                                 | 750,000 triangles a piece of 30 by 36 m, as on one project     |
| The machine: cores, free memory                           | How many blocks are cut at once                   | Six, 30 GB free                                                |

Unattended: take the request's words, then the last column, and say what was assumed.

## The order of the work

| #   | Stage        | Do                                                                      | Held when                                        | Read                                                                         |
| --- | ------------ | ----------------------------------------------------------------------- | ------------------------------------------------ | ---------------------------------------------------------------------------- |
| 1   | **Ground**   | Read height, water, rain, bends, rim, and the way each wall looks       | Each wall has a reason to be there               | [causes](references/causes-and-forms.md)                                     |
| 2   | **Rock**     | Answer the seven questions, write its sheet, then its file              | Someone who knows rocks names it from the sheet  | [reading](references/reading-a-rock.md), [sheets](references/rock-sheets.md) |
| 3   | **Cause**    | List the places with a cause; refuse the rest, with what they lack      | Each form has its cause, its size and its end    | [causes](references/causes-and-forms.md)                                     |
| 4   | **Mass**     | A family of calm stories, a heap, then only the forms with a cause      | The draft passes and holds in gray, in its place | [mass](references/mass.md)                                                   |
| 5   | **Engine**   | `scripts/cutter/hew.py <rock> <mass> --draft`, then without `--draft`   | All tests passed; time, memory and weight noted  | [engine](references/engine.md)                                               |
| 6   | **Matter**   | Photographs, then color by cause, near and far                          | It holds in the game's sun and in its shade      | [matter](references/matter.md)                                               |
| 7   | **Laying**   | From data: no twin in sight, foot on the ground, heaps against the wall | Bare ground, twins and hanging feet are counted  | [laying](references/laying.md), [slopes](references/slopes.md)               |
| 8   | **Judgment** | 3, 15, 60 and 200 m, sun and shade, beside a photograph                 | The eye finds nothing to refuse                  | [judging](references/judging.md)                                             |

**The first hour with a new rock**: its sheet; its file, copied from the nearest rock's
([a new rock](references/a-new-rock.md)); one story at the draft; its three eyes in gray beside a
photograph. Then one fine cut, one heap, one plot in the game; then the rest of the family.

## Which of the four ways is nearest

Planes and wear are free of each other: a sandstone in level beds is the limestone's planes with the
sandstone's wear.

| The rock comes apart                               | Start from                                                                              | Because                                                                      |
| -------------------------------------------------- | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| In level or nearly level beds, with upright joints | The limestone's file, `built` as beds                                                   | Columns between joints, a ladder of beds cut in every face                   |
| In thin sheets of one steep direction              | The slate's file, `built` as sheets                                                     | Packs side by side, ends like a book's edge                                  |
| In one thick bed, with few joints                  | The sandstone's file, `built` as one bed ([its words](references/massive-bed.md))       | Unequal prisms, faces that peel in arches, alcoves                           |
| In three sets of joints and no bed (granite)       | The granite's file, `built` as blocks cut by planes ([its words](references/blocks.md)) | Joints that end on joints; the front blocks fell, those that were free to go |
| In columns with five to seven sides (basalt)       | The basalt's file, `built` as blocks cut in columns (the same page)                     | Prisms square to what cooled, in drums; stumps, bundles gone                 |
| In nothing: clay, sand, peat                       | Not this skill's engine                                                                 | It has no plane to break on; it is the ground's shape                        |

A rock forced into the wrong way gives a limestone painted red.

## What the user may set

A dial is 1 as the rock was tuned, 0 for none of it, 2 for twice. It never makes a slate break in
cubes.

| Wish                        | Where it is set                                  | What it moves                                                            |
| --------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------ |
| **Erosion**                 | Dial `erosion`                                   | Runnels, pits, cracks and the wall's middle relief; how many joints gape |
| **Breaks by hardness**      | Dials `sharpness` and `softness`                 | How many bodies left the edges; how round old edges are                  |
| **Age**                     | Dial `age`, and the material's own `age`         | How many breaks are old; fresh color against washed and gray             |
| **Wet**                     | Dial `water_streaks`; the material's water words | Runs under lips, gray faces, damp foot                                   |
| **Iron**                    | Dial `stains`; the material's `iron`             | Ochre under roofs, in joints, in some breaks                             |
| **Fallen rock in the face** | Dial `fallen_rock`                               | How many hollows the slabs left                                          |
| **Fallen rock at the foot** | The laying's heap words                          | How many heaps, how large, how far apart                                 |
| **Life**                    | The material's lichen and algae words            | Share of the wall each takes, only where it can live                     |
| **Size of the form**        | The mass                                         | Refused past what the bed bears                                          |

## Quality gates

Counted, before anybody looks:

- `scripts/cutter/hew.py` says `passed`: nothing hangs, no shaft, no plate, no two blocks in one
  plane.
- Every overhang is under the bound of its bed ([reading a rock](references/reading-a-rock.md)).
- Beds stand at one level from piece to piece; one direction of cleavage serves a whole country.
- A heap lies near its rock's slope, large stones low, small ones high.
- No twins side by side; no foot in the air; no trap left.

By eye, in the game, near and far:

- **Which rock is it, and what happened here?** A person who knows rocks answers right, alone.
- At 3 m true edges with rock behind them, a grain, and somewhere a calm face.
- At 60 m no even band, no grid, no straight edge past 8 m, no form met twice.
- At 200 m great faces, deep shadows, and a color that belongs to its country.

## Common mistakes

All, with cause and mend: [faults](references/faults.md). Those that cost most:

- **Joints and beds both many, or even**: brickwork, bands. Unequal beds, calm faces, breaks that
  climb out.
- **Pieces chosen one by one**: twins. Choose for the whole wall at once.
- **A form with ends of its own**: an arch put down on a beach. Two anchors in one mass, the wall's
  own beds.

## Handoffs

- **From scenario-unreal-cartography**: which rock stands where, its beds, dip and joints, where sea
  and rivers bite, and the ways back up. A missing cause is asked of the map, never invented.
- **To scenario-unreal-cartography**: the ground that must go down under a form cut for its place,
  and the forms that were refused, with what they lacked.
- **To scenario-unreal-stone**: every stone that men dressed, and rooms or fronts cut in rock. **To
  scenario-unreal-ruins**: old walls of men.
- **To scenario-unreal-sites**: what the rock offers a place: shelter, view, obstacle, a way
  through.
- **To scenario-unreal-water**: each fall's lip, hollow and pool. **To scenario-unreal-vegetation**:
  [the seats](references/seats.md); every plant on them is its own. **To
  scenario-unreal-atmosphere**: a cave's openings.
- **From scenario-unreal-sites, scenario-unreal-buildings**: footprints, read before a heap is laid.

## References

| To do                                                                                     | Read                                                                                                                                                      |
| ----------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Read a rock from a photograph or a name; bounds on overhangs and heaps                    | [reading-a-rock](references/reading-a-rock.md)                                                                                                            |
| The sheet of limestone, slate, sandstone, red beds, chalk, granite, basalt and the others | [rock-sheets](references/rock-sheets.md)                                                                                                                  |
| Decide which form a place allows, and refuse the others                                   | [causes-and-forms](references/causes-and-forms.md)                                                                                                        |
| Make a natural cave: way, room, shaft, floor                                              | [caves](references/caves.md)                                                                                                                              |
| Know every word of a rock's file, the slope that holds snow                               | [rock-file](references/rock-file.md); for one thick bed, [massive-bed](references/massive-bed.md); for granite and basalt, [blocks](references/blocks.md) |
| Write the file of a rock nobody made here                                                 | [a-new-rock](references/a-new-rock.md)                                                                                                                    |
| Write a story, a heap, a hollow, loose stones, an arch                                    | [mass](references/mass.md)                                                                                                                                |
| Run the cutter, read its tests, its time and its memory                                   | [engine](references/engine.md)                                                                                                                            |
| Photographs, colors by cause, the material                                                | [matter](references/matter.md)                                                                                                                            |
| Lay the pieces and count                                                                  | [laying](references/laying.md)                                                                                                                            |
| Slopes, ledges, cones, loose stones, ways back up                                         | [slopes](references/slopes.md)                                                                                                                            |
| Hand ledges, falls and feet on; find and choke traps                                      | [seats](references/seats.md)                                                                                                                              |
| Look, and say what is refused                                                             | [judging](references/judging.md)                                                                                                                          |
| Find a fault by what is seen                                                              | [faults](references/faults.md)                                                                                                                            |
| Know what does not hold yet                                                               | [open](references/open.md)                                                                                                                                |
| The pages behind the geology                                                              | [sources](references/sources.md)                                                                                                                          |
