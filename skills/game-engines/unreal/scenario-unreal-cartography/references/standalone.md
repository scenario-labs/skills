# A map tool, and its proof on the sample

The skill ships the method and one small world as files. It ships no program: a project writes its
own map tool from [`model.md`](model.md), [`checks.md`](checks.md), [`pictures.md`](pictures.md) and
[`layers.md`](layers.md). This page says which commands that tool needs, then how to prove it on the
sample before it touches a real map.

## The commands a project writes

Each works on files alone, with no engine open. The names are free, the split is what matters.

| Command  | Does                                                                                      | Writes                                                       |
| -------- | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| `brief`  | validates a brief, with no other file open                                                | nothing                                                      |
| `check`  | the brief, the brief against the layout, each region's rules, the frozen regions          | its report; on demand the open-ground picture                |
| `draw`   | a region's picture, or every region's then the world's, in one language, at a scale       | pictures; the grounds it keeps                               |
| `states` | lists the regions with their states and what each is held to                              | nothing                                                      |
| `freeze` | freezes a region in use or in production                                                  | `frozen.json` beside its data                                |
| `export` | the layers of one region, at a cell                                                       | one folder a region                                          |
| `mend`   | computes the answers of the faults that have one (below)                                  | `shelves.json`, `sources.json`, `fords.json` beside the data |
| `change` | the one door after a change of a map's data (below)                                       | the pictures; `level.json` beside the data                   |
| `stale`  | lists what was made from other data than the maps' as they stand; fails when there is any | nothing                                                      |
| `seam`   | the vertex transfer at a land border (below)                                              | one new file                                                 |

- **`mend`**: the outlines of a stepped massif whose shelves exceed the rule, the river heads
  without a cause, then the safe routes around steep ford banks.
- **`change`**: mend, check, pictures in each language, layers, the worlds' pictures. It makes only
  what is stale, says what each part cost, and records from which data each part was made.

A tool that writes the engine's terrain from the map has the same shape:

- `site` computes where a settlement stands when the generated ground does not hold it
  (`sited.json`);
- its `mend` computes the way out of a hollow no walker leaves;
- `grade` computes the length a way's bed is graded over where the ground gives a walker a step
  (`graded.json`).

## Requirements

The tool behind the sample ran on Python 3.13 with NumPy 2.3.3, SciPy 1.16.1 and Pillow 11.3.0. It
needs no editor, no cloud service and no account.

- Pin the versions, the fonts and the platform before comparing pictures byte for byte.
- A frozen sum that fails on a new platform is a reason to look for numerical differences, never to
  write the freeze again in silence.
- Keep the grounds it caches and its temporary exports in a folder of their own, outside the map's
  data. Run one change at a time.

## What the sample proves

- **The check on the map alone** verifies the frozen coast and the two-region layout. A missing
  terrain recipe is reported as skipped: a map alone cannot certify a ford or a crossing on foot.
- **The pictures and layers that ship** come from the renderer of the tool behind the sample. Use a
  fresh export of your own tool, with the same libraries and fonts, as the reference of a
  comparison.
- **A model written anew from the sheets** gives a ground of the same character, never the same
  cells: its noise is its own. It takes its own sums. So in your copy of the sample, before the
  first `check`, remove the first region's `frozen.json` and freeze it again with your model. This
  is for the disposable copy alone: a real region is unfrozen on the word of whoever directs the
  project ([G1](growing.md)), never because its sums fail.
- **`brief_one_region.json`** shows the form of a brief of one region. It is not checked against the
  two-region layout beside it.

## First run

Copy [`world/`](../assets/sample/world/) to an empty folder. The first map is frozen, the second is
editable. Then, in this order:

1. `check`: no fault. The numbers to find are those of the two sheets and of
   [`growing.md`](growing.md), "The proof, on the sample", within your own noise.
2. Read both region sheets against the check, then `change`: the pictures in each language.
3. `stale`: it lists nothing and succeeds.
4. `export` of each region at 4 m a cell. Each folder has a manifest with the frame, the scale, the
   rows from north to south, the input signatures, the file hashes and what is not carried.

## Reproduce an edit

In the copy alone, save the original bytes of `back_country/names.json`. Change `Shelf Town` to
`Shelf Market` in the English label.

1. `stale` says the region is out of date.
2. After `change` on that region, its English picture changes. The pictures in the other language,
   the frozen coast and the layers of both regions stay the same to the byte.
3. Restore the file byte for byte and run `change` again: the original pictures return, and one more
   `change` has nothing to do.

Never edit the freeze to silence a failed check.

## Transfer a continuous land border

The ordinary check compares nearby cell centers on opposite sides, so it includes the natural grade
between them. Measure common vertices separately. For a land border where the earlier region owns
the ground, `seam` writes a new patch for the receiving region. Choose the width of its taper from
the design. The trial on the sample used the 40 m slope window at 4 m a cell.

**What stops it.** The two maps must declare a land connection. A declared rock face or arm of the
sea, an overlap, a frozen receiver, or a moving town or water surface at the edge refuses the
transfer. Verify the freeze before any correction.

**The shared nodes.**

- Sample both fields on the receiver's frame and spacing.
- A shared node ends a full common cell edge. A corner touch alone makes no connection.
- On each side project the centers of the cells that meet at the node, and average the projections.
- Per axis use the smaller of two successive slopes that agree in sign. Use zero at a reversal, or
  when the second slope is absent. This keeps a single cliff step from digging a trench.

**The taper.** At every shared node pin the editable side to the ground's owner. Taper the
displacement on connected receiver vertices inside the strip by averaging its four axial neighbors
to equilibrium. Hold zero at and beyond the strip's limit, at towns and at water. Only edges of
receiver cells carry this correction. The map supplies the heights: the solver interpolates the
**difference**.

**The file.** It is an optional vertex transfer, separate from the raster sampled at cell centers.
Each `boundary` and `interior` row holds east, north, target height and original receiver height in
meters. The reader samples the receiver's own corners on that lattice and applies the rows by (east,
north). A changed source requires a fresh transfer. Missing or inconsistent receiver values fail.
Neither map input is edited, and an existing destination is refused.

The example's 131 common nodes match after transfer. A short scarp remains beside the join, well
away from its crossing. Check slopes and reachable exits again at the final terrain spacing: the map
transfer alone cannot certify them.

## Costs

Measured on one machine, on regions of 1.7 to 4 km2: orders of magnitude, for a tool of this kind.

| Value                                                                 | Measured                                                      |
| --------------------------------------------------------------------- | ------------------------------------------------------------- |
| A region's check, model read at 4 m a cell                            | about 1 s                                                     |
| The check of five regions, with their causes, zones and frozen sums   | about 10 s                                                    |
| A region's ground drawn at 1 m a pixel                                | 22 to 71 s, then kept under a key                             |
| A picture over a kept ground (names, signs, legend, another language) | a few seconds                                                 |
| The world's picture at 2 m a pixel, grounds kept                      | 11 to 16 s                                                    |
| A trial picture at 2 m a pixel                                        | about 20 s                                                    |
| A region's layers exported at 4 m                                     | a few seconds; thirteen files and a manifest, 91 KB for 1 km2 |
| Every picture of five regions after an edit of the model              | about 3 min                                                   |

## What remains with the receiving project

Keep the map data and the renderer separate from the game. These need the project's own adapter:

- supplying a building library and binding roads to its plan;
- testing a ford against a terrain recipe;
- fitting the final grid and importing the layers into the engine.

No playable level, font, credential or engine setting comes with the skill.
