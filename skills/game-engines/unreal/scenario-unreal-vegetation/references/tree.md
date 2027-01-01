# The tree, grown in the engine

**Unreal's own Procedural Vegetation Editor (PVE) makes every natural tree**, of any size and age,
and most small plants. It gives one skeleton, one mesh with Nanite, and bones that the wind moves. A
tree that could not exist (of stone, colossal, giving light) belongs to
scenario-unreal-fantasy-trees. The last stretch of a trunk: [the foot of a tree](tree-foot.md).

E, O, S, K, C: as in [causes](causes.md). What is said here was read in the engine's 5.9.0 source or
met while growing some hundred plants.

## The method

1. **Say what the plant gives and where it stands** ([communities](communities.md)) before growing
   it.
2. **Read two of Epic's presets before touching a number.** The preset sets habit and size; no
   number of yours gets out of it (E). One broadleaf preset gave a stunted tree of 8 m whatever was
   asked; another gave 15 to 20 m by the same numbers. One spruce preset gave a dark spire, the
   other a candelabra 22 m wide. A conifer with one straight trunk (spruce, larch, fir) takes no
   preset: it is built by grafts, [conifers](conifers.md).
3. **Draw its leaf, its spray, its bough** as separate meshes, offline, at their true size.
4. **Grow it on a bench**, beside a figure of 1.8 m. Look from afar, in profile, at 2 m.
5. **Read what grew**: height of the first limb, lowest leaf, width, bones, triangles.
6. **Look at it in number, on a plot**, before calling it good. An individual that is right on the
   bench can make a uniform field.
7. Keep the recipe as data: preset, seed, numbers. Two seeds are two individuals.

**Growth is chaotic: a number moved gives another tree, never the same one taller** (E). Judge each
trial by what grew and by the far view, never by what the number should have done.

## The levers, in their order of effect

| Wanted                       | Lever                                                                                           | Note                                                                                              |
| ---------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| Size                         | The preset, then the layer's own scale                                                          | On some presets the asked height does nothing. A species scaled far from 1 has a layer of its own |
| One trunk                    | Turn off `Bifurcation.bEnableBifurcation`                                                       | The simulator's fork gives two poles under one crown                                              |
| True limbs on one trunk      | Growth priority of the side branches (`ApicalPriorityChildGradient`) raised, 1 to 0.6           | At the preset's 0 to 0.26 a lone trunk carries stubs                                              |
| A broad old oak, no poplar   | The leader stops at half height; low limbs longer than high; a flat top                         |                                                                                                   |
| A broad crown, no broom      | `BranchPhototropism.Apical` 0.05, for 0.2; limbs at 85 degrees, `BranchPhyllotaxy.AxilAngle` 50 | 13 m wide became 17 to 19                                                                         |
| A crown that holds           | The simulator's gravity near 2 to 3.5, not 9.8                                                  | At 9.8 every branch lies along the trunk: a willow                                                |
| A trunk bare up to the crown | The curve of limbs along the trunk, zero up to a share                                          | A forest tree has shed its low limbs; a shore pine has not                                        |
| A small tree                 | Fewer growth cycles, not less height                                                            |                                                                                                   |
| Fewer bones, less weight     | Cycles first, then larger sprays with more leaves                                               | 10,736 bones became 4,132 for one silhouette                                                      |
| Mass of leaves               | Spacing on the spray and size of the spray                                                      | Not the leaf's scale: a hollow crown                                                              |

| Limbs that rise, level, then droop | The gravity **node** after the grower, its angle correction
at 0.9 | S, O. Each point turns down by gravity / 10, less where the wood is thick, less where it
already stands or hangs; the turns add up along the limb. At a correction of 0 the trunk bends too |
| Twigs that hang, whatever way their bough goes | The distributor's **aim** vector, world down,
strength 0.88; then a free roll | S, O. A part is drawn along +X with its upper side on +Z: the aim
turns +X, the face turns +Z. The ramp of a vector is linear by default: hold it at 1 | | Snow or
lichen on a twig's upper side | The distributor's **face** vector, world up | As above |

- **Hanging twigs are parts, not one more generation.** A generation of twigs costs bones on each of
  them; a hanging shoot of 0.5 to 1 m with its own side twigs costs 900 to 1,200 triangles and no
  bone (O).
- **A limb is not the trunk's bark made small.** Give the material node one bark a generation: white
  on the trunk and the first limbs, dark and smooth past them.
- **Foliage scale is weight.** Enlarged in the simulator, leaves break the branches.
- **A trunk's radius is read at 2 m**: 45 cm for a pine of a wood. At a meter each, it was a stand
  of giants (E).
- **A first limb as thick as the trunk reads as a fork.** Keep it near a third.
- **A wood's tree and a field's tree are two plants**: clean bole of 6 to 8 m and narrow crown, or
  broad and low.

## Small plants by the same editor

- **It is the piece that makes the habit** of a fern, a grass, a wheat or a vine. Short stems of a
  few centimeters, pieces upright, the shape in the piece. Long stems lay a tuft down.
- **A grass has no tuft to be read**: its blades come from some forty small groups over a disc as
  wide as its cell.
- Several plants that differ (lying, tuft, tuft in seed, burned blade). One shape in two sizes reads
  as one.
- A fern at 1.5 m wants its three divisions in real geometry, a twist in each leaflet, a pale rib, a
  turn of season leaflet by leaflet, seven fronds a stand.
- **The stem a preset grows has a length of its own**, a hand or more. On a lower plant it stands
  over the leaves: [the brown needle](winter-and-warm-ground.md).
- A plant made of a single piece shrinks: size and angle run along the stem by default. Set both
  constant.
- Moss, wall ivy and cushions have no stem that grows: make them as plain Nanite pieces, or as
  **one** part on a stem made too small to see, where they must bend and be laid as the other plants
  are ([how](winter-and-warm-ground.md)).

## What stands on a tree

- **Ivy on a trunk is a piece of its own, made on that trunk's bark** and set exactly as the tree is
  set. Refused (E): 280 stems that stood out like spines; then a mantle of 54 thin runners whose
  leaves hung 4 to 9 cm off the bark, a sleeve of green fur cut level like a sock. What an old one
  is (photographs, S): one to five stems as thick as a wrist at the foot, pressed on the bark,
  crossing and forking, bare low down with a dark fringe of short roots; leaves in one layer, each
  hung point down and turned out, its tip over the next one's head; bark seen between; a torn top,
  much higher on the shaded side. So:
  - read the trunk's middle and its radius in 24 directions every 12 cm on the grown plant;
  - grow the stems on that sheet, girth by what each carries, sunk by half in the bark;
  - throw the leaves on the bark, none nearer another than 0.6 of a leaf, only near a stem, on
    stalks under 2 cm (O).
- **Moss and lichen**: the damp and shaded side, thick at the foot, thin above; not a north side by
  rule. Where the crown drips, more. Salt wind, none (K).
- **Snow gathers at the ends of boughs.** Spread evenly it is blossom, whatever it is (E).
- **Dead trees** are the same growth without its needles, gray, with few twigs: a tenth of the
  weight. One in five of the dead wood stands ([litter](litter.md)).
- **Autumn** is a share of leaves turned, in a few trees more than in their neighbors.

## Its shade

- **A tree is in the ray scene or its shade is a lie.** Trees kept out of the rays
  (`visible in ray tracing` off, for a price nobody had read) left the floor of a conifer wood 12 to
  16 % of the open light, and lilac: the sky's blue came down through crowns that were drawn and not
  traced. In the rays the same spots had 6 to 9 % (E). A closed conifer wood truly has 1 to 5 (K).
- **See it in one word**: Lumen's scene (`ShowFlag.VisualizeLumen 1`, `r.Lumen.Visualize 3`), from
  under the crown. No crown there: it is out of the rays. A black crown: it is in, it stops the
  light and sends none.
- **A leaf passes light of another color than it sends back**: about 5 to 10 % of the red, 15 to 25
  % of the green, near nothing of the blue (K). A share of its own color passes too little green.
  Law taken: `thin = max(3 c - 0.04, 0)`, `through = passes * thin / (0.38 + 0.633 thin)`, `passes`
  0.38 for a thin leaf (C). Bark and twigs in the same mesh keep the plain share.
- **It does not mend the shade under a lone broadleaf, and neither does a finer shell.** Deep under
  a great oak a white ball has about 2.3 % of the open light, 1.9 of them from the sky alone, its
  green 0.97 of the mean of red and blue (E). **No green shade is due under so thin a crown**: the
  same oak path traced gives none either (page `shade` of scenario-unreal-atmosphere). Tried on that
  oak, in one run (E): the shell the rays meet at an error of 44 cm (the engine's own), 12, 5 and
  2.5 cm; the hit lit by its own matter in place of the cache; the cache read however far the hit
  lies from what the card saw. The best gave 1.1 to 1.3 times the light and no green. No tint, no
  lifted light in its place.
- **Take one column twice.** Four columns wearing the same shell by mistake differed by 10 to 20 %
  (E): a gain smaller than that is the run's own.

## The far look

- Leaves without Nanite voxels are bare at 200 m (E). Turn on the voxel shape preservation in the
  mesh's Nanite settings and the material's flag for voxels; an instance without the flag is drawn
  gray.
- A plant mirrored by a negative scale is black near and right far: multiply the material's normal
  by the two-sided sign (E).
- Crowns all alike from above are one species at one scale: mix, lean, let one in seven stand over
  the roof.
- Judge at 60 and 300 m and from a height. What is drawn far is the same tree: nothing thinner
  stands in for it.

## Traps of the editor

- Never replace a plant under a map that shows it: the editor falls. Open an empty map.
- Finish all compilations before an export; a mesh is read empty until then.
- Vertex colors are lost at export: carry what a leaf must say in its texture coordinates.
- Change what all plants share and they all grow again: 43 to 46 minutes for some sixty. Keep a
  family's option in that family.
- Widening at the foot does nothing until a section is plugged: [the foot](tree-foot.md).
- `BranchDensity` counts places along a branch, not a density a meter.
- A plant moved by script keeps its previous place and is drawn in movement for ever, a trail over
  its leaves. Give the same place to both.
- A layer that names a plant not grown yet breaks the laying for everyone: plant first, layer after.
