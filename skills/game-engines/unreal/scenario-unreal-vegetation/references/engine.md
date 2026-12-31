# In Unreal Engine 5.9

How the ground and its plants are built and laid. E, O, S, K, C: as in [causes](causes.md); S here
is the engine's own source, 5.9.0 unless said. Check it again on another version.

## The ground: one material for every country

**Landscape, with Nanite tessellation, and one master material that reads the ground's pictures**
([files](files.md)). Not a material a zone: a zone knows no cause. Mesh Terrain was left out:
experimental, and water, layers and samplers stand on Landscape.

| Part         | How                                                                                                                                                                                                                                                                                                                                                                                                                        | Known |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----- |
| Forms        | Two `Texture2DArray`, BC7, one slice a form, 24 slices of 2,048: shape, look. 128 MiB each when whole. Streamed, like any picture: the landscape's own component hands the streamer its plain `Texture2D`s alone (S), but its Nanite mesh is a static mesh's component and hands it every picture; in a run both were whole with a known user (E). To hold them for good cures nothing and keeps 256 MiB from a small card |
| Palettes     | Rows of one small table. A country more is rows                                                                                                                                                                                                                                                                                                                                                                            | O     |
| A pixel      | The soils of four texels, their shares summed, the point pushed by a noise of 0.4 m, so that no texel shows. Heights read for all; color and normal for the two that win                                                                                                                                                                                                                                                   | E     |
| Steep        | Three planes, on the winner alone                                                                                                                                                                                                                                                                                                                                                                                          | O     |
| Displacement | Over the deepest relief of the country (12 cm), middle at 0.5                                                                                                                                                                                                                                                                                                                                                              | E     |
| Specular     | Half, times the hollow; a quarter under a film; lower for a sward                                                                                                                                                                                                                                                                                                                                                          | O     |

- **The Landscape keeps its painted layers though its material reads none of them** (read again from
  the disk, E). Good: PCG needs them.
- Each set of painted layers makes its own permutation of the shader. Count the busiest component.
- **Reading less is what pays**: a surface, a piece or a plane that weighs nothing at a pixel is not
  read. Reads a pixel fell from 20 to 6 (E).
- The meeting of rock and ground: two runtime virtual textures (color, normal, roughness; height), 1
  cm a texel at best, 4 for height; what stands reads them to 25 cm up. Past 2.6 km of side they
  must be adaptive: unproven.
- An instance's parameters are for what stands still; weather goes in a parameter collection
  ([weather](weather.md)).

### The level asked before it is worked out

A trap for anyone who writes such a material in HLSL. `Sample(picture, place(p, out grads), grads)`
reads well and is false: the language does not say which argument is worked out first, and the
engine's compiler (dxc) begins with the **last**. The gradients are read before `place()` fills
them: undefined at the first piece of the lattice, the piece's before at the next. No error, no
warning. An older compiler (fxc) begins with the first, and its picture is right (all read in the
compiled text, O).

- **Fill a name on a line of its own, then read it.** The same for any `out` or `inout` argument:
  `f(x, y) + y` is the same trap.
- **How it looks**: the color is sharp and the form under it is not, over whole pieces of the
  lattice, up to where that layer fades (E). Undefined is no number: it may differ from one build to
  the next. A picture let down by the streamer is soft everywhere, its color too.
- **How it is found**: in the compiled text, a `sampleGrad` whose gradients say `undef`. Then in the
  engine: a variable of the renderer that a material can read forces the level (0, 4, 8), or shows
  the level asked as a color; same eye, one run. Here: no level at all on 94 % of the patch before,
  on none after; level 8 forced gave the very chips, 0 and 4 a clean floor (E).
- **How it is kept out**: a check on the text of every material, before an editor is opened: a name
  filled and read in one expression is refused.
- **A bench that draws the material offline must be built by the engine's own compiler, in its
  language.** Ours was not: it drew a right picture for days while the engine drew a false one.

## Plants laid by PCG

Each layer of a community is one PCG graph: sample the surface, filter by zones and masks, draw
species, size, turn and lean **from each point's own seed**, spawn.

- **The surface sampler puts one point in every cell, always.** Asking for a lower density makes
  larger cells, not gaps (S). For clumps use its older free mode, which draws a third of smaller
  cells; keep the grid for carpets.
- **Near plants are generated round the player** (60 m for turf, 90 for tall grass, 110 to 130 for
  ivy and ferns, 260 for bramble); trees, crops, hedges and what is gathered are laid when the map
  is built. A last thin layer of larger, fewer ferns to 320 m keeps a far hillside from being bare.
- Runtime generation reads the relief through a cache built in the editor: fill it and save it in
  the map, or nothing grows in play.
- Zones of a layer are **summed before one filter**. Filtered apart, a point between two zones
  passes twice and two plants stand in one spot (E).
- **What grows on rock is laid after ways are cleared**, or plants stay in the air where a rock was
  removed: 82 of them, once (E).
- A point taken on a rock does not know the ground beneath: read the zones again below it.
- **On a rock, a mat is no wider than the flat it stands on.** One point and its slope say nothing
  of the place: a sward 1.8 m wide stood on the middle of a block, a plate with its edges in the
  air. Read the rock under its four edges at its own width, and at half of it; lay it along what is
  found. Past 4 cm of air (6 for a wide sward): the plant at half its size, or nothing. Where the
  rock falls away on every side past it, it is a rounded top, which holds no soil: nothing. Once
  laid, count the edges in the air and refuse over 5 %.
- **On a slope of earth, a mat lies along its ground.** Turf mats 1.2 m wide, stood level as an
  upright plant is, hung 29 to 33 cm at their downhill rim on slopes of 31 to 34 degrees: ruled
  strips with a black gap under each (E). A plant much wider than it is high takes the ground's own
  up, and leans at random by no more than its rim bears (2 cm there). Mats over 3 cm in the air: 85
  to 100 in 100 before, 2 to 21 after (O; the most beside a brook); on a slope of 34 degrees no gap
  is left (E).
- **A rule proved offline is read once in the graph it makes.** That mend was right in its check and
  did nothing in the engine: the step ran from a copy of its inputs that held no plant's size, so no
  layer was known as a mat. Open one graph after the first run, and let a step that finds no size
  stop.
- **A volume reads the Landscape under its middle, and that one alone.** One volume a map square.
- A world made of referenced maps must have no PCG world actor of its own: it takes the place of
  theirs and nothing grows (E).
- Low on memory, a sampler gives up in silence and lays nothing: read the log, count what was laid
  by place.
- Wait for the generation to say it is complete; a fixed delay misses slow cells.
- **Read inherited layers resolved.** A country declined from another still lays its heather under
  your oaks (E).

### One owner a seed

Where two or more regions share a tile, each has a mask of its own, 255 where it owns the ground and
0 elsewhere; the map settles who owns what. Import these masks apart from the soils' weights.

- **Shading is a sum.** Bring the shares back to one after interpolation and all displacements to
  one scale, add what each owner gives, then make the normal of length one again.
- **A seed is one owner's.** Each region compares its weight with every other's at the **same**
  point: over zero, strictly more than the masks before it in sorted order, at least equal to those
  after it. Exactly one wins, equal or not. A point that no mask holds is skipped.
- Ask again by the same rule after a point was moved to a rock or a row was spread, before thinning
  and spawning.
- Keep the region's name even when two share a biome. Each graph takes its own species, kit and
  seed, and only the wood or cold masks its own region gave.
- All the competing weights are part of the laying's key. When a region is withdrawn its volumes go,
  and the others' seeds do not move.
- Drop the owners, rock and soils a component does not hold (Landscape Layer Switch), and count the
  busiest one with its weight maps.
- Try: one owner, a split, a corner of three, equal shares of two and of three, all zero, a kit in
  common, a layer changed, a layer withdrawn. A count on the masks proves no shader compiles.

### Trees from the map's woods

The map gives a byte of density a point, and where each wood is and why. The plants make it so:

1. **Inside a wood**, keep the community's seed, spacing, ages and species, and refuse a candidate
   with probability (255 - byte) / 255. Apply it once: at 255 all stay, at 128 about half. A darker
   patch may choose a species in a wood, never make a wood. Grass and ground cover are left alone.
2. **Outside**, one named layer sows the lone trees: of D candidates on 100 m2, keep
   `lone_per_ha / (100 D)`; refuse a share over 1. None on water, snow, bare faces, built ground,
   clearings, nor at or over the tree line. Landmarks and what is gathered are counted apart.
3. **Count after clearing and sinking**: one visible plant a tree, no collision proxy, a replaced
   crown once, by the region that owns the graph and not by the tile it stands on. A layer that also
   sows lone trees mixes two things: its total does not say how many stand outside. Compare counts
   on the same footprint and the same trees alone, and name the mask and layer in use. What was not
   observed stays unknown.

**Collision**: a hidden cylinder stops a body at a trunk, one blocker for a stand of hedge, nothing
for grass. Whoever counts trees leaves those out.

## A leaf, a stem, a creeper as meshes

- **A leaf's outline** is traced from a photographed plate: its stalk in a notch, its blade cupped
  along the rib and rolled unlike its neighbors. Look at its edge in the small levels of the
  texture: a white background turns a far mass pale. Judge both faces under one sky, with the light
  that goes through.
- **A leaf seen from under 3 m wears a picture**: veins, a finest net, a tone that changes across
  the blade, a rim dried by stretches, a matt and paler back. A flat polygon of one color is read as
  plastic, whatever its green. The picture may be drawn by script, from numbers: distance to the
  veins, cells thrown at random, slow noise. Written as a multiplier of the color each vertex
  carries, one picture serves the green leaf and the red one (O).
- **A true outline, in some 25 triangles**, on the leaf's own curve: folded along its rib, lobes
  fallen, edge waved, on a stalk that is drawn. Two or three outlines a species. Too fine a tooth
  stays in the picture.
- **A leaf's true length is a limit**: longest leaf of the piece x the plant's piece scale x the
  layer's largest scale. Three modest factors made an ivy leaf of 18 cm where the plant bears 8. The
  laying refuses the layer and names both lengths. **A refusal is answered by a smaller size or by
  another plant on that ground, never by fewer plants alone**:
  [no hole](communities.md#a-plant-mended-thinned-or-refused-leaves-no-hole).
- **Its green is held against the grass beside it**: green over red at most 1.3 times the grass's,
  brightness at most 1.3 times. Hold the light that comes **through** it too: at most 1.7 times. A
  law that takes a fixed share from each channel turns a dark leaf's light to pure green: at (0.022,
  0.049, 0.015) nothing but green passed, and the plant screamed (O).
- **A woody stem is one tapered tube** through its forks; crossed strips show square ends at each.
  More points at eye level, bark along the bend.
- **A creeper's faults, the worst first** (E): stems cut square, bare and brown, standing off the
  wall; far levels that break into threads of dots.
- A sapling is not a great tree made small: its leaves would be too small.
- When a creeper is replaced, count its stems and its leaves: thin runners stay behind. Keep the
  calls that move the random stream, and compare on the same supports.

Where a creeper may stand on a building: scenario-unreal-ruins.

### A leaf in Lumen's rays

- Lumen lights a card by the sun on the side the card looks at (S): a leaf seen from under stays
  black. Under `#if LUMEN_CARD_CAPTURE`, in a Custom node, a side turned from
  `View.AtmosphereLightDirection[0]` gives what passes through as its base color, its normal turned
  over, no gloss, no subsurface. The eye's picture does not change. More of a crown's outer leaves
  are lit from below; its heart stays black (E).
- Subsurface color is already added to a card's diffuse (S): to add it again does nothing.
- An instanced skinned tree stands in the rays at rest, by its Nanite fallback mesh, one for all its
  instances: `r.RayTracing.Geometry.InstancedSkeletalMeshes`, 0 leaves it out (S).
- **Why that shell is shards** (S): the fallback's target is Auto, a relative error of 1, a
  hundredth of the root of the bounds' area: 20 to 45 cm for a tree. With voxel shapes each brick of
  4 x 4 x 4 voxels gives one opaque triangle, 0.3 to 0.9 m on its median edge (E). Under a meter of
  plant the same rule gives 1 to 2 cm: leave it.
- **To make it finer**: target Relative Error, error in cm divided by that hundredth. No tree is
  grown again, only its Nanite data: 65 to 90 s a tree (E). A great oak: 2,600 triangles as given,
  38,000 at 12 cm, 211,000 at 5, 550,000 at 2.5; an old spruce 1,100, 8,200, 48,000, 174,000 (E).
  About 220 bytes a triangle (C).
- **Shards do not mean a crown too closed**: read from below, the coarse shell let by as much sky as
  the drawn great oak, 3 to 7 points more for a common oak, 4 to 5 for a birch, up to 11 for a larch
  and 14 for a spruce (E). A finer one is a truer picture in the light's scene, not another light on
  the ground (tree.md, Its shade): not worn, for that reason.
- **Trap: a setting that builds nothing.** In Python, `get_editor_property("nanite_settings")` gives
  the mesh's own memory. Fields written there are already in the mesh, so the setter finds no change
  and does not build; the asset is saved with the new number and the old shell. Take `.copy()`
  first, and refuse a shell whose triangles did not change (E).
- A hit lit by its own matter (`r.Lumen.HardwareRayTracing.LightingMode 2`), in a wood of 800 trees:
  0.3 ms and some 120 MB more, one run (E). Not taken: no gain under the oak beyond the run's own
  spread.
- **Price**: a conifer wood of some 800 trees in the rays against out, camera turning, 2,560 x
  1,440, a 16 GB card: 15.8 ms of the card against 15.6, and 1 to 4 MB, within what two runs differ
  by (E). Not read on a smaller card.
- Trees past 120 m taken out of the rays saved under 0.1 ms and lightened the floor by 2 to 4 points
  (E): refused.
- **The path tracer is no judge here**: it draws the same coarse shell (E), so its shade is that of
  the shell.
- A before and an after are taken in one run: clouds alone moved the sky's share by a point between
  two (E).

## Movement

- PVE's plants move by Dynamic Wind on the card. Give it the wind in **meters a second**: a
  conversion to other units had sent three times the speed, nine times the push (E).
- Sway and flutter are two motions: judge them apart. At 8 m/s flutter wanted a fifth of its default
  amplitude (E, by the difference between frames).
- **One wind for all**, and gusts that travel: what each kind does with it, why plants stand still
  or shake as one, how each gets its own gust: [wind](wind.md).
- **Every moving tree redraws its shadow each frame**: that is the cost of a wood
  ([price](price.md)).
- A plain Nanite piece (wall ivy, moss) does not move. Say so rather than hang six meters of ivy on
  one bone.
- Judge still, then moving, with temporal upscaling on.
- Put instanced skinned components to rest when nothing touches them: their refresh each frame sorts
  them all again (two thirds of a frame's time, once, E).

## Limits of density

- **Nanite does not make foliage free.** Its bones, its shadows and its masked or thin leaves
  remain.
- **Bones share one buffer in the engine.** A map of a square kilometer held 35.3 million, a quarter
  of them thorns under trees. Share bones among the instances of a plant; one bone between two forks
  is enough.
- Geometry for a leaf rather than a masked card.
- Density is cut by cause, in the shade and past the last grass, never evenly.
- A grove at 5 m between broad oaks cost far more than at 8 m, a crown's width, and looked worse.

## Rebuild only what changed

A plant's stamp holds its pieces, a layer's key the plants it lays: one word moved in what all share
grows everything again. A soil's number, a rule or a state costs one picture; a new country a
palette; a new form the two arrays, once.
