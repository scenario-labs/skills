# The automatic checks

Load this before running `scripts/model.mjs`, or when a finding looks wrong.

## Contents

1. Run
2. What the page must offer
3. What each check says
4. How far to trust them
5. Detail per screen area
6. False alarms and how to answer them

## 1. Run

```bash
# $M: folder of this skill. The toolkit of scenario-threejs-expert must be beside it, or set TJ_HOME to its scripts folder
node "$M/scripts/model.mjs" check index.html --root . --ground 0
node "$M/scripts/model.mjs" motion index.html --root . --steps 60
node "$M/scripts/model.mjs" motion index.html --root . --steps 60 --open             # parts that cross while the exploded view opens
node "$M/scripts/model.mjs" density index.html --root . --view ref
node "$M/scripts/model.mjs" touch index.html --root .                               # a tap on each part, each step both ways, languages
node "$M/scripts/model.mjs" open index.html --root .                                # the freeze of the first opening
node "$M/scripts/model.mjs" lens photo.jpg                                          # focal length, angle, date, location of a photo
node "$M/scripts/model.mjs" flatten photo.jpg --camera camera.json --out flat.jpg   # takes the bend of the lens out
```

`three` and `three-mesh-bvh` are looked for in the current folder, or with `--modules DIR`. The
geometry is read from the page, on any of the three renderers. The tests run in Node. Output is
JSON. Exit code 2 means an error was found.

## 2. What the page must offer

- Nothing for `check` and `density`: meshes, `InstancedMesh` and `BatchedMesh` are read from the
  scene. Name the meshes, or the findings are hard to read.
- Better: `window.__TJ_APP.assembly`, an `Assembly`. Then joints are known. Parts that jam are told
  apart from parts that are fixed together, and `apart` can be tested.
- An `Assembly` is read in its present pose and place, where the page put it. `check` reads it shut,
  even when the page shows it apart. `density` reads what the camera sees.
- For `motion`: `window.__TJ_APP.motion( t )`, t from 0 to 1, starting at rest. Or `seek( seconds )`
  with `--seconds`.
- For `motion --open`: an `Assembly` with its `explode()` rules, or `window.__TJ_APP.explode( t )`.
  Parts stay visible during the opening. Names inside a batch: `batch.userData.names`.
- For `density --view NAME`: `window.__TJ_APP.cameras.NAME()`.
- For `touch`: `window.__TJ_APP.visitor`. For `open`: `window.__TJ_APP.explode( t )`, t from 0 to 1.
  Both: [touch-and-steps.md](touch-and-steps.md).
- A model merged into one mesh: add `--split`. Each connected shell becomes one part.

## 3. What each check says

Limits follow the size of the object, with a floor and a cap. The report prints the ones it used.

| Check              | Level   | Means                                                                                         |
| ------------------ | ------- | --------------------------------------------------------------------------------------------- |
| `floating`         | error   | Nothing within reach. It hangs in the air, alone or with its group                            |
| `gap`              | error   | It stops short of its support, and nothing else holds it. Touch limit: 0.2 to 1 mm            |
| `apart`            | error   | It moves with a joint but touches no other part of that joint                                 |
| `inside out`       | error   | Negative volume, normals against faces, or a mirrored copy in a batch                         |
| `crack`            | error   | A few open edges in a closed mesh                                                             |
| `flicker`          | error   | Two visible faces in one plane, closer than 0.01 to 0.1 mm                                    |
| `twice`            | error   | The same surface in the same place                                                            |
| `jammed`           | error   | Two parts on different joints share space, and not around the axis                            |
| `below the ground` | error   | Under `--ground`. Use `none` for an object that hangs                                         |
| `thin`             | warning | More than 60% of it is thinner than 0.05 to 0.5 mm, or a one-sided sheet seen from both sides |
| `overlap`          | note    | Two parts fixed together share space. Often right: a weld, a shank. Read it with `--all`      |
| `hidden`           | note    | A part wholly inside another                                                                  |
| `cut`              | error   | With `--cushion NAME`: a hard part more than 2 mm inside a cushion                            |
| `collision`        | error   | From `motion`: parts, depth, time. With `--open`, the stage too                               |

`--anchor NAME` declares what hangs from outside the model. `--allow A,B` accepts a pair.
`--soft NAME` marks cloth, hoses and chains: their overlaps are not reported. `--cushion NAME` marks
seats and pillows: they may touch anything and nothing may cut them.

## 4. How far to trust them

Defects were planted in three clean models, 18 runs, 901 parts in all: a bell, a valve, a workshop.

| Planted                                                                                                     | Found                                                            |
| ----------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Floating, inside out, mirrored copy, wrong normals, crack, below ground, twice, thin, one-sided: 18 of each | 162 of 162                                                       |
| Small gap, 1 to 13 times the touch limit                                                                    | 64 of 64                                                         |
| Flicker                                                                                                     | 16 of 18. The two missed were on a face that another part covers |
| Overlap                                                                                                     | 9 of 18. Missed: very small parts, parts pushed into thin walls  |
| Fault in the motion                                                                                         | 3 of 3                                                           |

False alarms: on the clean models, no error that was not a real defect. The valve, built before
these checks, had five, all confirmed by eye: a crack, a gap of 0.76 mm, three pairs of faces in one
plane. In the planted runs 14 more lines named parts nobody had touched. All 14 had a neighbor that
the test had moved, so the line was a consequence.

So: trust an error. Do not trust silence about overlaps. Look at sections and at the exploded view
for those.

Three faults that these checks pass, and a person sees at once: an empty sleeve around a thin rod, a
tube that ends in the air, a round edge with visible sides. Section 8 of [parts.md](parts.md) has a
test for each. A part outside the last exploded view: `A.outOfFrame( camera )`.

## 5. Detail per screen area

`density` casts a grid of rays from the camera and counts where the eye finds an edge: another part,
or a change of direction above 16 degrees. It names the part behind each blank area.

| Seen from the main camera    | `edgeShare` | `medianTile` | `blankShare`          |
| ---------------------------- | ----------- | ------------ | --------------------- |
| The bell from 15 primitives  | 0.19        | 0.17         | 0.15                  |
| The finished bell, same view | 0.59        | 0.58         | 0                     |
| The finished bell, left side | 0.46        | 0.43         | 0.04                  |
| The finished bell, back      | 0.32        | 0.21         | 0.20, `shell/plate 3` |

- Compare only the same view at the same frame size. The number depends on how large the subject is.
- It sees geometry, not texture. A blank area with rich paint may be right.
- It is a pointer, not a score. Rest areas are part of a good design. A blank area in the middle of
  the main view is not.

## 6. False alarms and how to answer them

| Finding                                     | It is fine when                                                | Then                                                       |
| ------------------------------------------- | -------------------------------------------------------------- | ---------------------------------------------------------- |
| `floating` on a chain, a lamp, a sign       | It hangs from outside the model                                | `--anchor NAME`                                            |
| `gap` on a door leaf                        | It is modeled closed, 2 to 5 mm from its frame, without hinges | `--anchor leaf`                                            |
| `overlap` on welds, shanks, roots of scales | The real part is one piece, or pressed in                      | Leave it, it is a note                                     |
| `thin` on paper, foil, a dial               | The real thing is that thin                                    | Leave it, it is a warning. Give it a double-sided material |
| `jammed` on an elastic seal                 | It is squeezed in the real object                              | `--allow seal,lid`                                         |
| `crack` on printed marks                    | They are one face by design                                    | Name them and use `--skip`, or give them a back            |
