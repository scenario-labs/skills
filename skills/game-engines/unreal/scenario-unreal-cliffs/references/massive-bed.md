# One thick bed, word by word

A massive sandstone, or any rock with few joints and no beds that show: tall unequal prisms between
a cap of thick beds and a foot, and faces that peel in curves. Its file is
`scripts/rocks/massive_sandstone.json`. Its masses are `scripts/masses/sandstone_wall.json`: eight
running walls of 60 m and four events (arches, pillars, a prow, an alcove), each cut as **a pair of
stories of one bed**, and two heaps. The first family had an arch or a broken prism in each of its
five walls: two of them side by side, and the wall was a stamp. Joints, widths and depths alone make
the running wall ([the mass](mass.md)). **A sandstone in level beds is not this page.** Planes and
wear are free of each other: the limestone's level beds with `relief` `grains` give most red walls,
with no line of code. That rock is `scripts/rocks/bedded_sandstone.json`, its masses
`scripts/masses/bedded_wall.json`. Beds of 2 to 6 m belong there: put in a cap or a base here, they
were a pile of boxes. What is not told here is told in [the rock's file](rock-file.md). Column **V**
is what worked on a wall of 30 by 60 m.

## A bed higher than a story

The two halves share `bed_seed`, `bed_m`, `wide_m`, `cols`, `shells_at`, `stubs_at`. The upper says
`on_bed` (no foot), the lower `ladder_from_m` 30 (its head stands 30 m under the bed's). Lay them
one over the other with no step back: they are one face. `piece_views.py low.glb+high.glb` shows the
two.

## The parts of its file

| Word                                   | Says                                                                                                                     | V                         | When it is off                                        |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------- | ----------------------------------------------------- |
| `relief`                               | The weather that wears it grain by grain                                                                                 | `grains`                  | `limestone`: runnels and chips that this rock has not |
| `masses.built`                         | The maker of its masses                                                                                                  | `bed`                     | Beds: a ladder where there is none                    |
| `bears`                                | What a roof bears: `tension_kpa`, `weight_kn_m3`; the same number as in `scripts/cutter/rocks.json`                      | 400, 23                   | 1500: a hollow of 7 m passes under any roof           |
| `arris_m`, `arris_top_m`, `arris_else` | How much rain rounds old edges; whole down to the first depth under the head, none past the second; the share kept lower | [0.03, 0.3], [2, 7], 0.06 | Rounded from head to foot: soap                       |
| `breaks.joints.per_100m2`              | Hairline cracks                                                                                                          | 0                         | Any: black slots                                      |

## `masses`: the bed between its joints

| Word                               | Says                                                                                                                                                                                                                                    | V                                                                      | When it is off                                                                                                                              |
| ---------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `prisms`                           | The columns, when a mass does not say them (`cols`): `wide_m`; `step_m` in depth from one to the next; `out_m`; `yaw_deg`; share with broken `flanks`; `chimney`, share of joints that open wide                                        | [4.5, 17]; [1.4, 5]; [-3, 3]; [2, 14]; 0.7; 0.15                       | No step: one slab, scored. A flank on both sides of each joint: a row of towers                                                             |
| `apart`                            | The joints dealt at uneven distances: `power` spreads the widths, `least_m` the narrowest prism, `shut` the share of joints that stay a hairline, the narrow prism in the plane of the wide one. Even joints read as a fence from 200 m | power 1.8, least_m 3.2, shut 0.3                                       |                                                                                                                                             |
| `stubs`                            | Shorter prisms at the foot, where the rest fell: `per_10m`, `wide_m`, `out_m`, `high` (share of the bed), `steps` of its head                                                                                                           | 0.8; [3.6, 7.5]; [1.4, 3.4]; [0.12, 0.5]; [3, 5]                       | None: every prism runs from foot to head. A stub is **a quarter as wide as it is tall at least**; the maker widens it: 2 m by 37 is a plank |
| `splits`                           | A tight joint inside a prism, its edges chipped; `stops`, the share of them that die on their way down                                                                                                                                  | share 0.35, `stops` 0.6                                                | None: blank faces, too wide. Every one from head to foot: a row of planks                                                                   |
| `cap`                              | Beds at the head: rows of [from, to (meters under it), out, {its own words}]                                                                                                                                                            | Six rows, 8.4 m, set back by 3.2 to 0.08 m; the lowest thick and flush | Set out, or one line: a cornice. Runs under 1 m: a row of teeth from 60 m                                                                   |
| `base`                             | The same at the foot, meters over it                                                                                                                                                                                                    | Two rows, 0.2 to 0.4 m out, on half the wall                           | Recesses between them: letterboxes with pillars at 3 m                                                                                      |
| `ledges`                           | How those beds break: `run_m`, `jog_m`, `there`, `stretch_m`, `lost`, `gone_m`                                                                                                                                                          | In the file                                                            | Whole and even: a molding                                                                                                                   |
| `swell_m`, `wander_m`, `side_lean` | How faces swell, joints wander, sides lean                                                                                                                                                                                              | [[0.12, 12]], [0.4, 9], 0.08                                           | More: planes bend as clay                                                                                                                   |

## `breaks`: what peels

| Word                               | Says                                                                                                                                                                                                                                                 | V                                                        | When it is off                                                                                                                                                                     |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `shells`: `per_100m2`, `span_m`    | How many great scars, how wide                                                                                                                                                                                                                       | 0.15, [7, 17]                                            | Many small ones: torn paper                                                                                                                                                        |
| `nested`, `nested_over_m`, `apart` | How many arches one in the other; narrower than this, one; how far from the next scar                                                                                                                                                                | 1.6, 10, 1.15                                            | Dealt with no rule: a pile of lips                                                                                                                                                 |
| `thick`, `chord`, `lip`, `jogs`    | How thick a slab came off, a share of its span; how long the straight pieces of its lip are; how the edge leans; how often it jogs                                                                                                                   | [0.09, 0.2], [0.3, 1], [0, 0.12], 0.06                   | `lip` over 0.3: a fold, no edge                                                                                                                                                    |
| `family`                           | The one scar a wall is known by (a mass's `shells_at`): each arch deeper by `step_m`, `inside` the last, `legs_m` down to where it ends                                                                                                              | [0.4, 0.85]; [0.76, 0.86]                                | Two arches from 11 m of width, three from 13.5: narrower, one is dropped and the log says so. `legs_m` reaches the foot or a stub: short, the scar ends on a sill in the open face |
| `rounds`, kind `stepped`           | **What makes the face at 3 m.** Plates that broke off one inside the other: `size_m` wide, `tall` (in widths), `thick_m` each, `many` one in the other, `per_100m2` groups at the foot, `low_m` the foot's height, `high` what is left of them above | [0.9, 4.2]; [0.5, 1]; [0.05, 0.14]; [2, 4]; 8; 4.5; 0.07 | With neither a joint beside it nor the ground under it: an eye in the face. Everywhere: no calm stone                                                                              |

The round works in any rock: it is told from the face as it stands, after its beds and scars.

## Relief the mesh cannot hold

How far apart points stand: [the rock's file](rock-file.md). **Relief under some 15 cm deep keeps no
edge unless a cut makes it**: as a wave of the skin it is dough.

- `weather.cross.share` 0: layers of 2 to 6 cm are the material's ([matter](matter.md)).
- `weather.pits` 0, no honeycomb: holes of a hand came out punched.
- `weather.facets.least`: what a calm face keeps of the planes that meet along creases: 0.1 to 0.15.
  At 0.2 to 0.6 the calm stone is dough, not richer.
- `weather.tones.run_m`: how far the varnish comes down from the bed's head: 30 for a bed of 60 m;
  14 is a fringe.

## A hollow and its heap

`hollows` of a mass: `form` (`alcove`, `notch`, `brow`), `at_m`, `wide_m`, `high_m`, `deep_m`.

- `wide_m` and `high_m` are **the clear opening of the inmost vault**. The steps that lead to it go
  outward: a clear 21 m has a first step of 25 to 32. Give the wall that room.
- `deep_m` is told from the face over the roof. The report gives `cut_m` beside it, and under two
  thirds the piece is refused.
- A heap says `from` its hollow: it has the volume that is missing, times `swell`, less `took`, the
  share that water took. Its slabs are as thick as the steps were.

`fallen`: `rest_deg` 34, `split` 0.2, `swell` 1.35.

## What was judged

In the engine: a pair, the alcove and its heap, from 15 m and farther. Nearer, in gray, against
photographs. Its color is a work of its own: [matter](matter.md).
