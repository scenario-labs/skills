# Blocks between joints, word by word: granite, columnar basalt

A wall cut into cells by the rock's own joints. The front cells fell, those that were free to go;
the wall is what is left. One maker, two ways to cut: between planes (granite), in columns (basalt).
Files: `scripts/rocks/granite.json`, `scripts/masses/granite_wall.json`,
`scripts/rocks/columnar_basalt.json`, `scripts/masses/basalt_wall.json`. The code:
`scripts/cutter/stone_blocks.py`. **Seen in the engine on a trial plot**, two stories and one stone
of each; the form itself was judged in gray, beside a photograph at 60, 15 and 3 m. What is not told
here is told in [the rock's file](rock-file.md). Column **V** is what worked on walls of 30 by 34 m.

## What makes it rock

1. A joint **ends on a joint**. Each block is parted in its turn: no line runs through all of them
   but the two or three you ask for. A grid is masonry.
2. The joint that follows the ground dips **along** the wall as well as to the void. Level from the
   front, its ledges are courses.
3. A block goes only if a side is free, if nothing rests on it, and if the roof it leaves is one the
   rock bears. So corners, ledges and roofs have a cause, and the heap is made of what went.
4. An edge wears by how far it stands out in the air: a corner most, a lip a hand high half as much,
   a face not at all, a new socket not at all.
5. Nothing stands on nothing. What is held is told **from the ground outward**: by what is under it,
   or wedged by its two flanks between two that stand. Asked the other way ("who has lost his
   hold?"), two drums bear each other in the air.

## Both rocks: `masses`

| Word                                | Says                                                                                                                                       | V: granite; basalt                      | When it is off                                |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------- | --------------------------------------------- |
| `built`, `cells`                    | The maker; how it cuts                                                                                                                     | `blocks`, `planes`; `blocks`, `columns` |                                               |
| `relief_m`                          | The face goes in and out: how much, over how many meters                                                                                   | [0.8, 8]; [0.35, 6]                     | Basalt at 0.6: pieces of column hang all over |
| `lean_deg`, `brow_m`, `brow_from_m` | How far the face lies back; how far the head does, from how far under it                                                                   | 5, 4.5, 10; 3, 1.5, 4                   | No brow: a box from 60 m                      |
| `young`                             | Share of the lost cells that went lately: sharp, pale sockets                                                                              | 0.18; 0.3                               |                                               |
| `splits`                            | Open cracks that run high: `share` for five meters of wall, `gape_m`, `deep_m`, `chip_m`, `chips_m`, `high`. **Any maker takes this word** | 0.55, [0.05, 0.13], [0.5, 1.1]; none    | None: great faces have no scale               |

In the rock's file, not in `masses`: `arris_by` `open` with `arris_m` (least and most, meters):
granite [0.05, 0.4], basalt [0.008, 0.045]. What is asked is the widest: an edge comes out at about
half, 2 to 25 cm for granite. At [0.02, 0.34] most of its edges read as sawn; basalt over 0.07 is a
row of sausages. Any rock may use it. **One rock, two wears**: `wears` in the rock's file names what
changes, a mass takes it by `"wear": "tor"`. Granite's `tor`: `arris_m` [0.2, 0.75], few fresh
breaks. The mountain wall is the file as it stands.

## Granite: cells between planes

| Word         | Says                                                                                                                                                        | V                                                                                                                  | When it is off                                                                            |
| ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| `planes_deg` | Three sets, for a wall that looks south: a block's side, its front, the joint that follows the ground. They turn with `looks_deg`                           | [87, -164], [86, -78], [17, -150]                                                                                  | The third with no dip along the wall: courses                                             |
| `joints`     | For each set `apart_m` at the head, `low_m` at the foot, `runs` (cut early, it runs on), `scatter_deg`                                                      | Sides 2.4 to 7, then 3 to 9; fronts 1.3 to 3.4, then 1.6 to 4.2; ground 0.9 to 3.2, then 5 to 12; runs 1.2, 1, 0.7 | Ground joints under 5 m low down, or running first: brickwork                             |
| `uneven`     | How unlike two cells are                                                                                                                                    | 0.7                                                                                                                | Under 0.3: equal blocks                                                                   |
| `stray`      | Share of cuts that follow no set: wedges, slanting faces                                                                                                    | 0.14                                                                                                               | 0: a pile of boxes                                                                        |
| `through`    | Ground joints that cross the whole wall                                                                                                                     | 2                                                                                                                  | 0: towers. Over 3: courses                                                                |
| `bend_m`     | How much those joints wave, over how many meters                                                                                                            | [0.45, 13]                                                                                                         | 0: ruled lines                                                                            |
| `proud_m`    | How far a block stands behind the next at a joint                                                                                                           | [0.04, 0.17]                                                                                                       | 0: two faces in one plane, they flicker. Over 0.25: every joint is a slot                 |
| `lap_m`      | How far a hidden side goes into the next block                                                                                                              | 0.08                                                                                                               | 0: once weathered, a sieve of small holes; 269 were filled, 400,000 triangles for nothing |
| `flakes`     | Plates gone from a great face, open on a joint, with a broken rim and a floor on another plane of the same set: `per_100m2`, `wide_m`, `thick_m` (the step) | 1.6, [1.4, 6], [0.06, 0.4]                                                                                         | Six for 100 m2, 3 to 13 cm deep: drawn outlines                                           |
| `ends`       | The wall's two ends, cut on its own joints tier by tier: `apart_m` (a tier's height), `out_m` (past the width), `in_m` (its front stands back)              | [7, 13], [0.2, 1.8], 1.6                                                                                           | None: sawn ends. Tiers of 4 m: courses at the end                                         |

## Dark granite of a cold country

Files: `scripts/unreal/rocks/dark_granite.json` for its matter; its form is granite's own file.
**O**: seen offline alone; **K**: known law; **C**: chosen.

| What                                                     | Said by                                                                                                                                                                                                           |      |
| -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---- |
| Great masses, joints few, 2.4 to 9 m apart in three sets | the rock's `joints`, and `great` 1.8 to 2.6 on the column that must be plain                                                                                                                                      | K, O |
| A ledge where a sheet left                               | `lost`: [where, 8 m wide, from, to 6 m over it, 1.8 to 2.6 deep]; two or three in a stepped piece. Snow, then trees, take them                                                                                    | K, O |
| A chimney where two joints cross                         | a column of 2.4 m, 4.6 in, between two great ones                                                                                                                                                                 | K, O |
| Lips frost has taken off                                 | `"wear": "spalled"`: round over 5 to 30 cm, still struck. For a brow                                                                                                                                              | O    |
| Fresh pale scars                                         | `young` 0.18 to 0.3; the color of a break twice an old face's                                                                                                                                                     | O    |
| Dark                                                     | three colors alone, those of the DRY stone: fresh 0.255, washed 0.16, old 0.12; its film of water 0.056. The gray granite's photographs serve as they are: mica and hornblende are dark, feldspar keeps the grain | C, O |
| Black sheets of melt, rust in the seeps                  | `film` 1.0, `iron` 1.1                                                                                                                                                                                            | C, O |
| Heights                                                  | 28 and 39 m of rock, and a brow of 16 for walls of 9 to 40 m. Too few tall ones are felt at once in the plan's `hanging`                                                                                          | O    |

- **A joint of 15 m is granite's nature, and is refused all the same past 8 m** (`ruled`): from 60 m
  the eye takes it for a sawn edge. Nothing in this maker broke it; the draft now loses a wedge
  there and the fine cut weathers it, in any rock.
- **"One plane" that comes back one or two at a time, turn after turn**: the mend of one pair makes
  another. Give the mass `"mends": 14`; four stories of four rested after 5 to 10 turns, at 7 s a
  turn.
- **Its loose stones in five sizes**, 4.6 to 0.3 m, `old` 0.2 to 0.4: the sowing takes for each
  stone one of the two nearest its size once a family spans more than six times.
- `piece_views.py --matter <the rock's file> --photographs <folder> --pictures <folder> --snow 55`
  shows a piece in its colors with no engine: a first look, never the judge.

**Seven stories and a brow.** Three were added so that no face is seen twice at hand: a leaning slab
with sheets coming off (the wear `slab`), a corner of two faces, a low broken one. 684, 690 and 530
thousand triangles; `ends.apart_m` under 8 in each, so that no end is one straight cut (O).

**What the engine showed, on snow, at noon and at a low sun.** At 2 m the grain and the pale lichen
read and the arrises are worn (E). Snow lies on the tops of the blocks and none on their faces (E).
At noon a face in its own shade is nearly black under an exposure made for snow: judge the rock's
darkness on a lit face (E). No rust and no sheet of melt was seen from the eyes tried: look for them
where water comes out, before the rock is called finished (E).

**Dark is not wet.** Dry dark granite gives back 0.12 to 0.20 of the light, wet 0.05 to 0.09 (K).
Told 0.094 for a washed face and 0.058 for an old one, with a film of 0.018 over all of it, the rock
was wet everywhere: in an overcast the tor was a black hole in the snow (O). The three colors are
the dry stone's; **wet is said by its cause alone**, the film and the seeps, where water comes down
or snow melts over the face. Lichens, gray green and ochre, and the rust of the joints lie on the
dry stone.

## Basalt: columns

| Word                      | Says                                                                                                                                                                                                                         | V                                                                  | When it is off                                                                                                                |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| `column.wide_m`, `even`   | How wide; 0 dealt at random, 1 all alike                                                                                                                                                                                     | 1.12, 0.45                                                         | `even` near 1: organ pipes                                                                                                    |
| `drum_m`                  | From one cross-joint to the next                                                                                                                                                                                             | [0.7, 3.2]                                                         |                                                                                                                               |
| `gape_m`, `groove_m`      | The gap between columns (below 0: they go into one another by that much, and the round edges draw the line); how deep and how high a cross-joint opens                                                                       | -0.02, [0.03, 0.045]                                               | A gap of 0.03 is a sieve: 326 small holes to fill for 171. Groove at 0.07: beads on a string                                  |
| `cup_m`, `slip_m`, `wavy` | Its ends hollow or full; drums out of line; how its width changes                                                                                                                                                            | [0.02, 0.09], 0.012, 0.035                                         |                                                                                                                               |
| `lean_deg`, `wander_m`    | How the columns lean, along and into the rock; how they wander                                                                                                                                                               | [-3, 3], 0.12                                                      |                                                                                                                               |
| `rows_m`                  | How far behind the face columns are made; behind them, one plain body                                                                                                                                                        | 2.9                                                                | Under two rows: a black wall in every gap                                                                                     |
| `column.above`            | The part that cooled fast: `from` (share of the height), `wander_m` of its foot, its own `wide_m` (half way up the bend) and `drum_m`, `waves_m`, `bends_deg` [along, out], `over_m`, `tiers_m` [wide, high, deep], `rows_m` | 0.58, 1.3, 0.46, [0.4, 1.6], 19, [52, 24], 7, [1.9, 1.3, 0.7], 2.6 | At 0.78: logs. No tiers: thatch. The bend is held back where columns meet, or they cross. Under 2.6 m of rows: a smooth patch |
| `crust`                   | What cooled last, at the head: blocks every way. `high_m`, `in_m`, and granite's words `joints`, `uneven`, `stray`                                                                                                           | [2, 5.5], -0.3                                                     | None: loose ends against the sky. Scatter over 12: splinters                                                                  |
| `hang`                    | Of the drums with nothing under them, wedged between two and held from over, the share that stays; all others fell                                                                                                           | 0.3                                                                |                                                                                                                               |

## A mass

| Word     | Says                                                                                                                                                                                                                                      |
| -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cols`   | From the left: [width, how far in (below 0: out), meters of head gone, {`great`: how much larger its cells are}]. A joint runs from head to foot between two of them. `great` 2.4 is a buttress with one plain face; 1 is a broken corner |
| `lost`   | [where, width, from, to (heights), how deep]: a tower or a bundle that went down. It stops at a joint by itself                                                                                                                           |
| `stands` | [where, width, height, how far out]: what is left before the foot. For basalt these are the stumps: give each a height of its own                                                                                                         |

## The heap and the stone

**Granite: sow its stones, do not lay its heap.** It came out as sharp shards where nature gives
blunt blocks, and was refused. Leave `heap` empty and name the stones ([slopes](slopes.md)).
Basalt's heap holds.

- A heap says `from`: the wall, and `hollow`: 0 for what lay within three meters of the face, 1 for
  the first of `lost`, and so on. It is made of those very cells, broken again when too long, and of
  their volume, swollen, less `took`. Cut the wall first.
- Give its `fans` when it is wider than the place it fell from. Dealt from that width alone, a heap
  of 800 m3 came out at 57.
- A last row of stones under 0.65 m holds the great ones; without it they roll away.
- `fallen.corners_gone`, `skewed`: how many corners a stone lost, how slanting its new breaks are.
  Granite 3 and 0.25, basalt 1 and 0.12.
- A loose stone comes from the rock's own `fallen`: for basalt `sides` [7, 8], `thick` [0.7, 1.5] is
  a drum of five to seven sides (two of those asked fall in one plane; asked [5, 7], one in six came
  out a box).

## Mesh, and picture

| In the mesh                                                       | In the picture                                      |
| ----------------------------------------------------------------- | --------------------------------------------------- |
| Joints, ledges, roofs, flakes from 6 cm, open cracks, round edges | Granite: crystals of 5 to 30 mm, grain, lichen      |
| Columns, cross-joints, cupped ends, chips                         | Basalt: the faint chisel bands across a face, pores |

How far apart points stand: [the rock's file](rock-file.md). More `weather.grain` or small `facets`
to help the near view is orange peel at 15 m. A plain granite face at 3 m is empty in gray, and it
should be: judge it with `piece_views.py --stone 0.3 --crystals 0.012`, a bump that stands for the
picture.

## The test, and the bundles

- The draft's log says `afloat, taken away` (what the skins themselves show with nothing under,
  asked after the rule) and `plain body seen, m2`. More than a few square meters of plain body:
  `rows_m` is too small, or the body does not lean back with the brow.
- The engine drops a body with less than 4 m2 of skin. A piece of a thin column is one: 160 of 880
  went without a word, and loose blocks were left over the holes. So thin columns are united by
  fives and sixes in one body (`bundled`).

## Time and weight

Three blocks at once: 120 to 124 s a story of granite, 146 to 160 s of basalt beside another cut
(820 columns' lengths in 300 bodies); a tor 17 s; a heap 74 to 185 s. What it writes passes
`most_triangles` where it fills small holes, by a tenth for granite and a sixth for basalt: ask
690,000 and 590,000, they come out at 650,000 to 750,000.

## What does not hold

- The bend of the upper columns fans and leans, but no rosette, no fan turned upside down: the bend
  goes one way from foot to head.
- The crust at the head is loose blocks on columns, where nature has a thick broken band.
- A gap may stay dark between two bent bundles that part at the head (one seen on two walls).
- The united columns can no longer be told one from another in the written piece: of what stands
  over the bend, `afloat` is asked in the draft alone.
- Granite's sheets seen from their end, at the flank of a buttress, are three or four upright ribs
  side by side: a molding at 3 m.
- Granite's heap is of sharp wedges where the photograph has blunt blocks.
- A tor is one trial, of one seed: its lowest blocks lie as steps.
- The ends lap by their joints; nobody has laid two walls side by side to see it.
- One wall is one flow: no pile of flows, no red ash between them.
- A break of 0.9 m, or many of the kind `block`, cuts a basalt column to a neck: its `rounds` stay
  at 0.6 m, chips for the most.
- `hollows` (a notch, an alcove) were not tried with this maker.
