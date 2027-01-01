# The rock's file, word by word

One JSON file a rock: `scripts/rocks/<rock>.json`. It holds every number of the rock, and no mass
repeats one. This page tells the words of `white_limestone.json` (beds) and `slate.json` (sheets),
most of which serve any rock. The words of one thick bed are in [massive-bed](massive-bed.md), those
of granite and of basalt in columns in [blocks](blocks.md). Columns: **L** is the limestone's value,
**S** the slate's (on this page S is never "a source"); "none" means the word is not in that file.
Lengths in meters, angles in degrees, "100 m2" of face.

## How it is put together

| Word                  | Says                                                                                                                                                       | L           | S                                | When it is off                                                                                      |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- | -------------------------------- | --------------------------------------------------------------------------------------------------- |
| `relief`              | Which weather reads the skin                                                                                                                               | `limestone` | `sheets`                         | A third, `grains`, wears a sandstone. No other name exists: the run stops                           |
| `masses.built`        | Which maker of masses                                                                                                                                      | none (beds) | `sheets`                         | `bed`: one thick bed; `blocks`: between planes, or in columns. Beds forced on sheets: a barred wall |
| `planes_deg`          | Three planes: [how steep, which side it dips to]                                                                                                           | none        | [68, -30], [93, -120], [22, 150] | See below                                                                                           |
| `ladder`              | The beds: rows from the head down                                                                                                                          | 16 rows     | none                             | See below                                                                                           |
| `partings`            | Thin beds inside the thick ones, shown by a mass that says `parted`                                                                                        | 7 rows      | none                             | Always shown: even courses                                                                          |
| `dip_deg`             | Slope of the beds along the wall                                                                                                                           | 0           | none                             | Read by an older maker; the beds way is proved level only                                           |
| `joints_lean_deg`     | How far joints lean off square                                                                                                                             | 2           | 0                                | 0 in beds: bricks                                                                                   |
| `arris_m`, `arris_by` | How round an edge is worn, least and most, in any rock. `arris_top_m` says how far down from the head; `"open"`, by how far the edge stands out in the air | none        | none                             | Over 0.3 to 0.4 at the head, dough. With neither word, every edge that sees the sky is worn         |
| `masses.splits`       | Open cracks that run high, for any maker ([blocks](blocks.md)); seen on sandstone, granite and basalt only                                                 | none        | none                             | Many: a zip                                                                                         |
| `blunt`               | How much a paper-thin lip is drawn in                                                                                                                      | 0.05        | 0                                | High: dough; it eats true edges                                                                     |

**`planes_deg`.** The governing plane first, then the joint that ends it, then the one that cuts
across. The second number is counted for a person who faces the wall: 0 dips to the right, -90
toward him. The plane keeps its way in the world and **the wall turns**. The file says the three
planes for a wall that looks south (180); for a plane that falls to the bearing _B_ the number is
`90 - B`. Check: 120 gives -30. A mass says the bearing its own wall looks to, `looks_deg`, and the
engine turns all three. Never write a second file for a second bearing.

**`ladder`.** A row is [from, to, out, slab, fallen]: meters under the head; how far the bed stands
out (below 0, a weak one gone back); length of its slabs between two joints (99: one body); share of
slabs that fell. Examples from L:

- `[4.7, 9.6, 0.0, 99, 0]`: a blank face of 4.9 m. `[4.2, 4.7, -0.45, 99, 0]`: the weak seam over
  it.
- `[1.7, 4.2, 0.3, 6.0, 0.15]`: a ledge, in slabs of 6 m, one in seven gone.

Off: equal thicknesses give even bands; every row out or back gives shelves; no row at 99 leaves no
calm. Start the first row above the head (-4) and end the last past the foot (60), or a taller piece
loses its beds.

## `masses`: how deep and how wide it stands between its joints

For a rock in beds (L):

| Word                                        | Says                                                                                                                                                                                                                                                                                                                                                                                                                               | L                                                            | When it is off                                                                                                |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------- |
| `tiers_m`, `breaks`                         | Beds a column may break at; how often                                                                                                                                                                                                                                                                                                                                                                                              | [4.5, 15.2, 31], 0.55                                        | 1: a wall of boxes; 0: organ pipes                                                                            |
| `joints_m`                                  | Levels a hollow or a flake may stop at                                                                                                                                                                                                                                                                                                                                                                                             | 14 levels                                                    | Not the ladder's levels: scars that ignore the beds                                                           |
| `hollows_100m2`, `hollow_m`, `hollows_kept` | How many fallen slabs, how wide, share kept                                                                                                                                                                                                                                                                                                                                                                                        | 0.6, 4.6, 0.5                                                | Many: a pierced wall                                                                                          |
| `slots`, `slot_m`, `scar_deep`              | Share that are low slots; their height; depth of the rest                                                                                                                                                                                                                                                                                                                                                                          | 0.5, [0.5, 1.1], [0.12, 0.45]                                | As high as deep: a dark window at 60 m                                                                        |
| `corners`, `slant`                          | How a hollow's corners and sides stand                                                                                                                                                                                                                                                                                                                                                                                             | [0.9, 0.7], [0.45, 0.95]                                     | 0: frames and niches                                                                                          |
| `flakes_100m2`                              | Slabs parted and not fallen                                                                                                                                                                                                                                                                                                                                                                                                        | 0.45                                                         | Many: plates hung on a wall                                                                                   |
| `yaw_deg`, `tier_out_m`, `shift_m`          | How far faces turn, stand out, slip aside                                                                                                                                                                                                                                                                                                                                                                                          | 6, 0.55, 1.3                                                 | 0: one flat front                                                                                             |
| `split`, `arris`, `fold`, `shoulder`        | Lost arrises, faces that fold, heads that lost their front                                                                                                                                                                                                                                                                                                                                                                         | 0.6; 22 to 66 deg; 6 to 16 deg; 0.4                          | 0: crates                                                                                                     |
| `faces`                                     | The slabs a face lost, run of beds by run of beds: `run_m`, `share`, `in_m` (most are thin), `turn_deg`, `whole` (share over the whole width), `wide_m` (no narrower mass), `aslant` (how far a slab's two ends lean, both one way)                                                                                                                                                                                                | 0.55 of the runs; 0.07 to 0.42 m; 0.35 to 1.7 a meter up (C) | None: cut card. Ends upright, or leaning apart: boards let into a wall                                        |
| `rails`                                     | How a long straight line is broken, and where: only a line past `asks_m`, near its middle. A wedge leaves: a bed is one side of it, its foot two times of three, the others are breaks at 38 to 72 degrees (22 to 68 for a flake), so the rock over it hangs out a little (K). Heights by a law, many small and few large: `high_m`, `flake_m` (one or two flakes `beside` it). `in_m`: how deep at most. `young`: share left pale | 6; 0.9 to 2.6; 0.2 to 0.9; 2; 1.5; 0.35 (C)                  | None: a rail from head to foot. Every line, bed after bed, with level tops and upright backs: battlements (O) |
| `sliver_m`                                  | Thinner than this through all masses, it fell                                                                                                                                                                                                                                                                                                                                                                                      | 0.3                                                          | 0: needles and boards                                                                                         |
| `deep_m`, `back_m`, `lap_m`, `side_m`       | Depth behind the face, of a cleft, laps, the ends                                                                                                                                                                                                                                                                                                                                                                                  | 10, 3.4, 0.4, 1.0                                            | No lap: slits of sky between blocks                                                                           |
| `crown_m`, `crown_gone_m`                   | Width of the heads, what each lost                                                                                                                                                                                                                                                                                                                                                                                                 | [2.6, 7], 0 to 4.3                                           | One value: a ruled skyline                                                                                    |

For a rock in sheets (S):

| Word                                   | Says                                                                                                                                                     | S                     | When it is off                              |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- | ------------------------------------------- |
| `sheet_m`                              | How thick a pack that ends as one is                                                                                                                     | [0.3, 2.4]            | One value: planks                           |
| `end_m`                                | How far one ends before or behind the next                                                                                                               | [0.12, 1.1]           | Small: a flat wall with lines on it         |
| `part_m`, `part_out_m`                 | Length between two breaks across; how far back the upper part stands                                                                                     | [10, 30], [0.15, 1.5] | Short: courses                              |
| `splay`, `torn`                        | How often an end is broken aslant; how far from square                                                                                                   | 0.6, 0.8              | 0: sawn ends                                |
| `tilt_deg`                             | How far two cleavage planes are from parallel                                                                                                            | 0.8                   | High: no longer one cleavage                |
| `stands_deg`, `slid_deg`               | Where the sheets lean into the rock: how far back the face stands from upright. Where they lean to the void: how much flatter than them it lies, at most | 3, 5                  | One look forced on every bearing: 0 or high |
| `stand_m`                              | How far a length of a pack may leave that face before it breaks                                                                                          | [0.5, 2.5]            | Over `core_m`: what closes the back is seen |
| `slab_m`, `stray_m`                    | Along the wall, between two joints that part a slab; across it, how thick before the ends start again from the face                                      | [4, 12], 3.4          | Long: one bare ramp                         |
| `loose`, `loose_deg`                   | Share of thin slabs that slid and lean; how far, in their plane and out of it                                                                            | 0.2, [9, 3]           | Many: a pile of boards                      |
| `head_m_gone`, `core_m`, `core_gone_m` | What heads lost; what closes the back                                                                                                                    | [0, 2.4], 2.6, 6.5    | No core: sky between blades                 |

## `breaks`: how it breaks, body by body

`rounds` is a list, the largest first. Each round is one size of body:

| Word        | Says                                                                                  | L, first and last round           | S, first and last round           |
| ----------- | ------------------------------------------------------------------------------------- | --------------------------------- | --------------------------------- |
| `size_m`    | From and to                                                                           | [1, 2.8] ... [0.09, 0.35]         | [1.2, 3.2] ... [0.12, 0.35]       |
| `per_100m2` | How many                                                                              | 4.5 ... 110                       | 9 ... 45                          |
| `old`       | Share that is old, so worn                                                            | 0.6 ... 0.15                      | 0.6 ... 0.15                      |
| `apart`     | How far apart, in their own size                                                      | 0.75 ... 0.55                     | 0.7 ... 0.55                      |
| `even`      | How much an even face may take: 0, from an edge only; 1, on the face                  | 0 ... 0                           | 1 ... 0                           |
| `kinds`     | `block`, `chip` (runs out at both ends), `leaf` (a scale), `plate` (along the sheets) | block; then 0.37 block, 0.63 chip | plate; then 0.85 plate, 0.15 chip |

Four rounds in each rock. Without the last, the wall dies at 3 m. With `even` above 0 for blocks,
square holes stand in the middle of faces; on a rock with great plain faces a scale struck in
mid-face is a patch let into the wall: there `even` 0.15 at most.

| Word                                                | Says                                                                     | L                               | S                             | When it is off                             |
| --------------------------------------------------- | ------------------------------------------------------------------------ | ------------------------------- | ----------------------------- | ------------------------------------------ |
| `busy`, `calm`                                      | Where it breaks (noise from, to, meters); what calm places keep          | [0.52, 0.66, 5.5], 0.12         | [0.5, 0.66, 5], 0.15          | `calm` 1: one density all over             |
| `joints_deg`                                        | Which way the two upright joints look                                    | [-79, 6]                        | by `planes_deg`               | Not the neighbor's: two rocks side by side |
| `scatter_deg`                                       | How far a break strays from its plane                                    | 10                              | 3.5                           | 0: masonry; high: crumpled paper           |
| `deep`, `long`, `tilt_deg`                          | A scar's form in its own size                                            | [0.12, 0.3], [0.8, 1.7], 9      | [0.1, 0.25], [1, 2.4], 5      | Deep and short: post holes                 |
| `square`, `corner`, `oblique`, `torn`               | Square corners kept, corners cut, slanting breaks, ends that run out     | 0.25, 0.17 oblique, 0.33 torn   | 0, 0.05, 0.9                  | `square` high: a mason's wall              |
| `rim`, `free_m`                                     | A body leaves by a free side: how many of 16 ways open, how free         | 3, 0.22                         | 3, 0.12                       | `rim` 0: holes with four sides             |
| `set_back_m`                                        | How much deeper the second block takes a shared scar                     | 0.08                            | 0.08                          | 0: two faces in one plane flicker          |
| `round_m`                                           | Radius of an old edge                                                    | 0.05                            | 0.02                          | High everywhere: soap                      |
| `leaf_m`, `warp`, `grain_m`, `stairs_m`, `crease_m` | The small relief of a fracture                                           | 0.01 to 0.04; 0.045; 0.004      | 0.01 to 0.03; 0.02; 0.002     | 0: cut by a wire; `warp` high: blisters    |
| `beds`                                              | How the ladder is cut: `out_m`, `wave_m`, `shift_m`, `gone`              | 0.3; 0.42, 0.2, 0.07; 0.45; 0.5 | none                          | No wave, no `gone`: ruled lines            |
| `seam`                                              | Hairlines between two beds of one body                                   | share 0.7                       | none                          | All shown: courses                         |
| `leaves`                                            | The end of a pack as a book's edge                                       | none                            | 0.08 to 0.6 thick, share 0.52 | One thickness: corduroy                    |
| `plate`                                             | What comes off along the sheets                                          | none                            | 0.02 to 0.18 thick            | Thick: blocks                              |
| `leaf_steps`                                        | The leaves seen in a break                                               | none                            | [0.16, 0.03], [0.06, 0.012]   | None: a break like limestone's             |
| `joints`                                            | Joints that gape: how many, length, depth, width                         | 4; 0.6 to 3.5 m                 | 7; 0.8 to 5 m                 | Many, with seams: a wall of blocks         |
| `hidden_m`, `behind_m`                              | How deep a block stays whole in its neighbor; how much rock a scar needs | 1.8, 5                          | 1.2, 9                        | Small: a cut opens on nothing              |
| `short_m`, `short_within_m`                         | Breaks no longer than this only near where one stands                    | 0.35, [11, 15]                  | the same                      | Large: hours; small: dies at 3 m           |
| `angle`, `fine_m`, `least_m3`                       | Where normals split; a cutter's edge; the least block                    | 30, [0.018, 0.05], 0.25         | 28, the same, 0.12            | `angle` high: soft light on true edges     |

`relief` inside `breaks` says what is left to the old way of moving points. In L: beds, hairlines,
cracks, pits, chips and facets at 0; runnels 0.4. Raise them and clay comes back.

## `fallen`: how it lies once fallen

| Word                | Says                                             | L                        | S                                       |
| ------------------- | ------------------------------------------------ | ------------------------ | --------------------------------------- |
| `rest_deg`          | Slope its heaps rest at                          | 35                       | 35                                      |
| `thick`, `wide`     | Thickness and breadth, in its length             | [0.3, 0.75], [0.5, 0.95] | [0.05, 0.14], [0.3, 0.85]               |
| `packs`             | The same for what lies buried                    | none                     | [0.1, 0.22]; at 0.5 the heap was blocks |
| `sides`, `skew_deg` | How many broken sides; corners off square        | [4, 5], 14               | [4, 7], 32                              |
| `edge_deg`          | How aslant a side breaks, each of its two slants | -6 to 10; 0 to 32        | -8 to 22; 30 to 74                      |
| `breaks`            | Its own rounds, at a stone's size, all round it  | 90, 110, 900 on 100 m2   | 110, 450 on 100 m2                      |

Broken at the cliff's density, a loose stone is a sawn box: one had 27 breaks in all.

## `weather`, `broad`, `dials`

- **`weather`** is what water and time do to the skin. L: `hair_m` (levels of the hairlines),
  `facets`, `runnels`, `pits`, `swell` (a slow swelling of calm faces), `grain`. S: `bow_m` (how a
  side swells), `sheet_m` (the leaf it is stepped by), `leaves`, `veins` (7, 15 to 60 mm wide, 12 mm
  proud).
- **`weather.facets`** are planes that meet, by size: {size, deep, least}. `least` is the share of
  the skin they take where the rock is calm: near 0.2, each scar is a rough patch glued on a wax
  face; 0.4 to 0.6 held on a sandstone.
- **`weather.tones`** says how strong each cause is in the points: `cream`, `ochre`, `dark_runs`,
  `grey`, `roof_ochre`, `roof_damp` in L; `ochre`, `dark`, `roof_ochre`, `roof_damp` in S. See
  [matter](matter.md).
- **`broad`** is the photograph of the wall. L: `tile_m` 12, `deep_m` 0.15, `lumps` 0.7 (share of
  its wide swellings removed), `stretch_most` 1.4. S: `tile_m` 1.3 and `deep_m` 0, for its shape is
  all in the mesh.
- **`dials`**: `erosion`, `softness`, `sharpness`, `age`, `water_streaks`, `stains`, `fallen_rock`,
  each `{"is": 1}`. All seven are in both files.
- **`scar_age`** (1 unsaid): a break struck inside a scar is no older and no younger than the scar.
  Limestone and slate say 0: there each break keeps an age of its own, as they were judged.
- **`sky_m2`**: gaps between leaves that let the sky through, by the rock's nature. 2 for the slate,
  unsaid elsewhere. Never raise it so that a piece passes.
- **`keeps_rock`**: how the skins of masses are shut. True in the two sandstones: the volume is
  kept, at the price of a few more triangles inside. Unsaid, the engine turns it on by itself when a
  face came out with a hole.
- **`stepped`**, a kind of a round, in any rock: plates as thick as a hand, broken off one inside
  the other. It is what makes a sandstone's face at 3 m.
- **`edge`** says how fine the skin is cut: 0.07 within reach of a hand, 0.125 far, 1.2 where nobody
  looks. It may stand in the rock's file or in the family's.

- `broad.of` is the folder of the wall's height picture; `broad.plain` is its calm spot, in shares
  of it, that an underside wears. With `plain` said, no other picture is opened. How to make yours:
  [engine](engine.md). It is for forms over 15 cm deep: where the rock is broken its points stand 4
  to 6 cm apart (the middle one, on three finished stories), and far more on a calm or a hidden
  face, which is thinned to big triangles; a relief of 2 to 6 cm came out as soft dents, never as an
  edge.

## What it tells the weather: `none_past_deg`

Snow is laid on every matter by one shared function (page `weather` of scenario-unreal-vegetation);
a rock paints no white of its own. It says one number: the slope past which none stays. It is a
matter of roughness, not of color.

| Rock                        | `none_past_deg` | Why                                                   |
| --------------------------- | --------------- | ----------------------------------------------------- |
| Granite; any heap of stones | 55              | Crystals and gaps hold it                             |
| Limestone, sandstone        | 50              | Pitted, bedded: a ledge a hand wide holds some        |
| Basalt                      | 45              | Fine and plain; its heads hold, its sides do not      |
| Slate                       | 45              | It slides on the sheets, and stays between their ends |

**All chosen**; one boulder on a bench is all that was seen. Each rock file shipped has the word:
hand it to that function. A plumb face has none but in open joints and on what stands out by 2 cm or
more. So **snow draws the ledges**: a wall white all over, or bare all over, has no number.

**A slate wall that looks any way.** Seven more bearings were cut from the one file, 45 degrees
apart: five side by side read as one country in gray. Where the sheets lean to the void the wall is
a slope they slid on, 22 to 25 degrees back. Where they lean into it, the wall stands and each
length hangs a little over the next. Do not ask both for one look.

## Is a story broken in all sizes? Measured, and mostly not

The rule asked: faces of at least three octaves of size, and a third of the crest left quiet. Seven
stories of pale limestone were read as depth on a grid of 10 cm, faces parted where the depth steps
(O, a rough measure: two faces that touch at one depth count as one). An octave counts when it holds
a tenth of the surface (C).

- **Three octaves: two stories of seven.** The other five have one or two: a single octave, of 4 to
  8 m or more, holds 47 to 92% of the surface. There are faces under 2 m, 25 to 170 a story, but
  they cover little.
- **The mend of the long joints cost middle sizes.** Three stories were read before and after it:
  faces under 2 m fell from 118 to 75, 178 to 88 and 275 to 125; one of the three went from three
  octaves to two.
- **A quiet third of the crest: six of seven**, 36 to 99% in one run; the seventh has 30%. One at
  99% is a ruled top, no better.

So the rule of three octaves is wanted, not held. What brings back faces of 1 to 4 m without the
long joints is not found.
