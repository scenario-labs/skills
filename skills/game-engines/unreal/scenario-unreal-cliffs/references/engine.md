# The engine

One door: a rock, a mass. It knows no rock by name and no form. All of it is in `scripts/cutter/`;
the rocks are in `scripts/rocks/`, the masses in `scripts/masses/`. It needs Python with numpy and
scipy, and Blender 4.5 or later (proved with one version, on Windows), which it starts itself. An
arch also needs matplotlib. No engine, no network, no service.

`<skill>` is the folder of this skill, its path whole. Run from the folder where the pieces must go:
what is written goes to the current one.

| To do                           | Command                                                                                                                      | Time, measured                |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ----------------------------- |
| The first run: judge a shape    | `python <skill>/scripts/cutter/hew.py white_limestone white_storey.e --draft --blender <its program>`                        | 15 to 45 s                    |
| Cut one piece                   | the same without `--draft`                                                                                                   | 100 to 250 s a story          |
| Cut some, or a family           | the same script: `hew.py slate slate_wall.storey_a,storey_b`; `hew.py slate slate_wall`                                      | One after another             |
| Loose stones of any rock        | `hew.py massive_sandstone loose_stones`                                                                                      | 3 to 15 s each                |
| Worn stones, one shape for all  | `hew.py massive_sandstone worn_stones`                                                                                       | about a minute for the heap   |
| A fall, a shelter               | beside it: `event_masses.py white_limestone <place>.json <family>.json`, then `hew.py white_limestone <family>.json`         | At once; then as a story      |
| See a piece in gray             | `<blender> -b --factory-startup -P <skill>/scripts/cutter/piece_views.py -- cut/white_storey/white_storey_e.glb --to eyes/e` | Seconds to a minute a picture |
| See a draft, or a row of pieces | the same with `<mass>.draft.npz`, or with several files                                                                      | The same                      |
| See two stories of one bed      | the same with `<low>.glb+<high>.glb --storey 30` (meters the upper one stands over the lower)                                | The same                      |
| The outline of an arch          | `python <skill>/scripts/cutter/arch_plan.py --rock slate --span 12 --rise 9 --over 6 --deep 8`                               | Seconds                       |

| Word                            | Does                                                                                                                                            |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `--out <folder>`                | Where it is written. Unsaid: the family's own `out`, from the current folder                                                                    |
| `--cuts N`                      | Blocks cut at once, one processor and up to 3 GB each. 6 unsaid; 3 on a small machine                                                           |
| `--keep`                        | Keeps the stages after a pass                                                                                                                   |
| `--blender`, or `STONE_BLENDER` | Blender, when it is not on the path. `scripts/cutter/places.py` lists every such answer; a file `places_here.py` beside it holds yours for good |
| `--data <folder>`               | Your own folder of `rocks/` and `masses/`: copy the two there, and leave the skill as it is                                                     |
| `--work <folder>`               | Where the stages stand while it cuts: `hew_work` in the current folder unsaid                                                                   |

`piece_views.py` stands a man of 1.8 m at the foot and looks from 3, 15, 60 and 200 m. Its words:
`--eyes 3,60`, `--at 0.6` (where along the wall one stands), `--sun right`, `--stone 0.35` (a darker
gray, to see small breaks), `--crystals 0.012` (a bump for what the picture will bring),
`--foot <heap>`; `STONE_GPU=1` for the graphics card. `hew.py` exits 0 when every mass passed and 7
when one did not.

**The picture of a wall.** The limestone's middle relief is read from a height picture of a blank
face, `scripts/rocks/limestone_wall/height.png`: 12 m of wall, 1024 points, one channel. It is an
example. Yours: `scripts/living_rock_pictures.py` writes `wall_height.png` from your wall's
photograph and its normal map, with its depth. Name it `height.png`, square, a side that is a power
of two; `broad.of` in the rock's file says its folder, from the folder that holds `rocks/`. With no
`of` the engine takes a plain noise in its place and says so in its log. The slate and the sandstone
read none: their shape is all in the cut.

## Its stages

| Stage     | Does                                                                                          | Why there                          |
| --------- | --------------------------------------------------------------------------------------------- | ---------------------------------- |
| 1 Draft   | Makes the blocks coarse, decides every scar that crosses two blocks, runs the tests and mends | A fault found here costs seconds   |
| 2 Fine    | Each block alone, in its own process: weather, beds, breaks, large to small                   | Side by side, the largest first    |
| 3 Weight  | What each block may weigh, by what is seen of it and by its length of edge                    | Triangles go where edges are       |
| 4 Thin    | Each block simplified, colored, given its picture and its normals                             | The steps keep theirs              |
| 5 Written | The tests again on the finished mesh, mending where needed; then the files                    | What is written is what was tested |

Written beside each other: `<mass>.glb`; `<mass>.json` (size, triangles, tests, seconds and memory
of each stage); `<mass>.fallen.json` (what fell, body by body, with its volume and place). The
`.glb` holds points, normals split at the breaks, one color a point (four masks), and one pair of
coordinates: the window of the wall's height picture each face was cut from. The material shipped
here reads none. No picture is inside.

Each stage has a key made of the rock, the mass and the code. Asked again, what still holds is not
made again. A failed run keeps its stages, so the mend starts from there.

## How a break is made

1. **Where**: convex edges and corners first, in busy places parted by calm ones; few on even faces.
2. **What**: a closed body under two to seven planes along the rock's own directions. It is deep at
   one end, where it stops on a joint, and runs out at the other.
3. **Whether**: a body leaves by a free side. With rock all round its mouth it is not struck, or its
   end is broken so that it climbs out to the face.
4. **Taken**: the block less the bodies, by Blender's boolean. No point is moved to make an edge.
5. **Finished**: the new face gets the small relief of a fracture; old edges are worn round, fresh
   ones stay as cut.

**Blocks are never joined into one skin.** They stay closed and lap into each other, and what stands
inside a neighbor is thinned to 1.5 triangles a square meter. The union took the peak of the memory
and a fifth of the time, and what it cleaned the tests do.

## Its tests

| Test           | A fault is                                                                                                                                                                                                                                                                                                                                                                                    |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hangs          | Rock with void under it, held by less than half its own section                                                                                                                                                                                                                                                                                                                               |
| Shafts         | A void open on the skin, less than 0.6 m across both ways and deeper than 1 m                                                                                                                                                                                                                                                                                                                 |
| Plates         | What stands as thin as a board, or is held by nothing                                                                                                                                                                                                                                                                                                                                         |
| One plane      | Two blocks within 3 cm and 7 degrees over a palm, both seen: they flicker                                                                                                                                                                                                                                                                                                                     |
| Ruled          | On a finished wall over 16 m high, an edge straight for more than 8 m (chosen: three or four beds). `ruled.py <piece>.glb` asks it alone. **It reads the edges seen from straight before the wall, within 16 degrees of upright, where the face steps by 18 cm or more.** Look yourself at the rest: the last 1.4 m at each end, a level edge, one hidden from the front, a corner that turns |
| Leaning        | For loose stones and heaps: a stone without three points under it and its weight between them                                                                                                                                                                                                                                                                                                 |
| Inside out     | Faces turned the wrong way, over 0.57% of what is seen                                                                                                                                                                                                                                                                                                                                        |
| The face       | Looked at from the front, between head and foot: sky through it, or a foot that opens under a hanging face                                                                                                                                                                                                                                                                                    |
| Asked, not cut | A hollow said by the mass and found less than two thirds of its width or depth: the mass and the rock disagree                                                                                                                                                                                                                                                                                |

The last two were added after pieces that `passed` showed the sky through a head and an alcove that
was never there. A refusal at the draft says which test and where; a family goes on with its next
piece, and the exit says 7.

`passed` means all of them. It says nothing of beauty.

## What it cost

Measured on one project, on one desktop machine, six processes; another job ran beside some of
these.

| Mass                                                     | Time                        | Triangles           | File        | Memory, all cutters       |
| -------------------------------------------------------- | --------------------------- | ------------------- | ----------- | ------------------------- |
| Limestone story, 26 by 34 m                              | 122 s; 202 s at three cuts  | 764,242             | 31.8 MB     | 11.8 GB; 8 at three       |
| Slate story, 30 by 36 m                                  | 140 s                       | 752,290             | 35.8 MB     | 9.3 GB                    |
| Slate stories that look seven other ways, three cuts     | 145 to 252 s                | 729,000 to 759,000  | 33 to 36 MB | not noted                 |
| Sandstone story, 30 by 36 m                              | 108 s; 99 s at three cuts   | 725,260             | about 30 MB | not noted                 |
| Sandstone, two stories of one bed, 30 m each, three cuts | 68 to 117 s each            | 736,000 each        | 27 to 29 MB | under 12 GB               |
| Sandstone wall with an alcove 25 m wide                  | 164 s                       | 740,000             | not noted   | 4 GB in the first version |
| Its heap                                                 | 149 s                       | 274,086             | not noted   | not noted                 |
| Granite stories, 30 by 34 m, three cuts                  | 114 and 133 s               | 752,000 and 739,000 | not noted   | not noted                 |
| Basalt stories, three cuts                               | 128 and 141 s               | 745,000 and 638,000 | not noted   | not noted                 |
| Slate heap, 377 plates                                   | 123 s, 108 of them the fall | 206,512             | not noted   | not noted                 |
| Crown of an arch                                         | 200 s                       | 627,054             | about 30 MB | 12.4 GB                   |
| Seam of an arch with its wall                            | 470 s                       | 2,226,344           | not noted   | 16.6 GB                   |

**What you should get.** Cut from this folder alone, at three cuts: `white_storey.e` 763,794
triangles in 213 s, `slate_wall.storey_a` 759,656 in 207 s, all passed. The same files and the same
Blender gave the same bytes each time. The limestone of the table wore a picture twice as fine.
Another picture is another draw of the small breaks, with the same look.

The same story took 404 s before blocks were cut side by side with no union. The gain had a price:
edges turning within 1.5 cm went from 52% to 47%, inside what accepted stories show (43 to 49%). Ask
for 30 GB free before a story. Never run two at once, nor one beside an editor that is laying a
region.

## When it is too heavy or too slow

- **Too many triangles**: lower `most_triangles` of the mass, or make the piece smaller. Do not
  remove the last round of breaks.
- **Too slow**: judge at the draft; cut one piece; check `short_within_m`, so that the small breaks
  are struck only near where one stands.
- **Too much memory**: `--cuts 3`; it is slower and holds about half.
- **A great body**: cut it in parts that end on joints and beds.

## Traps

- **A boolean's result is measured, never trusted.** Blender's exact solver left cuts out in
  silence: one block kept 847 m3 it should have lost, and others hung as boards. The engine holds
  each volume against its planes and asks again with the cuts moved by a hair.
- **A sampled volume has its own noise.** A block once "missed" 29 m3 and had no cut at all. Say the
  error beside the volume.
- **A failed run leaves the older file in place.** Read `passed` and the time in the `.json`, never
  the date of the `.glb`.
- **One scar across two lapping blocks** gives both the same face. The second takes it a set-back
  deeper. The first draft of one crown had 98 such pairs, the finished one none.
- **A body that crosses several blocks is taken from every one of them**, or the block that laps
  stays as a board.
- **A side plane that leans into the rock** makes a slit and a blade: its normal goes away from the
  open side.
- **A step sharper than the mesh** is a row of teeth. A step in the relief needs a width the mesh
  can carry.
- **A leaf left between two drawn back** stands alone like a post. The rock's `leaves.stands` says
  how many times its thickness it may.
- **Every side cut at the piece's own width** is one plane shared by all blocks: ends are set back
  by different amounts.
- **A scale warped by more than its depth** blisters.
- **A shell that touches itself along a line** is refused by the boolean: points are doubled there.
- **The thinner's group weight under 1,000** let one zone eat the others: 1.45 M triangles for 0.92
  M asked.
- **After a run that was stopped by force**, empty the work folder of that mass. One story cut over
  the leftovers of a killed run came out with 106 triangles fewer, and passed.
- **Inside out is drawn by lot**, 4,000 rays a block. Near the gate it says little: another seed, or
  ten thousand triangles more, passes.
- **Height 0 is the ground**, in every mass. Nothing breaks below it, and the foot is busier just
  above.
- **Mending changes the seed's luck.** After a change of the engine, cut one accepted piece again
  and compare its bytes, or its three eyes, before the rest.
- **A hole is painted, then given to the body.** Writing the visibility layer of a Landscape opens
  what is seen; its collision keeps the old sheet, and a walker is stopped by a ground nobody sees.
  The collision is made again in the same step (a change of the physical material and back makes
  every component again), and a walk in the game, not a picture, says it is open.
