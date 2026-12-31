# Grass, shrubs, trees

Contents: [grass](#grass), [light through leaves](#light-through-leaves), [trees](#trees),
[crowns](#trees-with-a-crown), [far trees](#far-trees),
[instances](#instances-send-only-what-changed), [litter](#what-lies-between-the-tussocks),
[shrubs](#shrubs-and-drifts).

Everything within 15 m of the eye is geometry. A picture of a plant on a card fails there: no
thickness, no light through it, and its edge gives it away.

## Grass

`makeGrass(land, { density: 420 })`. Tiles of 4 m around the camera are listed on the CPU, and the
vertex stage builds each blade from a hash. There is no compute and no buffer per blade, so the
fallback runs the same code.

| Setting    | Value                                          | Relative to                                                 |
| ---------- | ---------------------------------------------- | ----------------------------------------------------------- |
| Blades     | 420 per m² at the feet                         | Autumn meadow. 300 for dune grass, 140 in the light version |
| Share kept | (6 / distance)^1.42                            | Smooth, so no ring shows                                    |
| Segments   | 7, 5, 3, 2, 1                                  | Up to 7, 15, 32, 68, 140 m, then ground color               |
| Width      | 3.4 mm, never under one pixel                  | Thinner crawls when the camera moves                        |
| Tussock    | 46 cm apart, 0.62 of the blades gather in them | The unit of a meadow is the tussock                         |

What separates a meadow from a lawn:

1. **Tussocks** share height, lean and color. More randomness per blade only looks random.
2. **Patches** of 10 to 47 m change the color. The ground under them uses the same function, so the
   end of the grass at 140 m does not show.
3. **Holes.** Path, bare earth, stones. `mask` cuts them.
4. **Seed stalks** above the blades, five per square meter, catch the light first.
5. **Dark roots, light tips.** The occlusion of grass is a gradient along the blade.

A jittered grid of tussocks shows rows from above and under snow. The grid here is turned, bent by a
slow noise and staggered.

Glare: standard materials go pale at grazing angles, and a field against the sun turns to milk.
`MeshPhysicalNodeMaterial` with a low `specularIntensityNode`, rising to 1 when wet, keeps its
color: 0.35 for grass, fading to 0 from 8 to 60 m, 0.12 for shrubs, 0.18 for trees.

## Light through leaves

`throughLight()` in `leaf.js` is one term for grass, needles and shrubs: the sun passes through the
leaf, colored by it, stronger when you look toward the sun, and cut by the same shadow. Without it,
a backlit plant is a black shape. Yellow leaves also get a bounce of their own color, or blue sky
light turns them olive.

## Trees

`Forest` draws the same tree at four levels of detail, all with their trunk:

| Distance | What is drawn                                                                                                 |
| -------- | ------------------------------------------------------------------------------------------------------------- |
| To 14 m  | Full trunk, one bent card per branch. A branch within 4.5 m of the lens turns into real needles on real twigs |
| To 48 m  | Lighter trunk, same cards                                                                                     |
| To 120 m | Trunk of 5 sides, the same cards with 2 segments instead of 5, 1.4 times wider                                |
| Beyond   | One lit picture of the tree, facing the camera, with its own sun ray. Baked in the page from the real needles |

```js
import { Forest, plant } from './world/trees.js';
const spots = plant(land, { count: 5200, box: [-420, 60, -460, 200], pick: () => 3, chance: (x, z) => (shore(x, z) < 22 ? 0 : land.mask(3, x, z)), hand: [[-19, -14, 0.9, 3]] });
const forest = await new Forest(renderer, land, { spots, bark }).build();   // forest.group, forest.update(camera)
```

`pick` chooses among `shapes`. By default 0, 1 and 2 are larches and 3 a pine. `size` is a range or
a function of position. `chance` is a probability, so a forest thins toward its edge instead of
stopping.

### Cards that hold up at two meters

Leaf cards look cheap for five separate reasons, and each has its cure:

| Visible defect                      | Cause                                           | Cure                                                                      |
| ----------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------- |
| Flat board seen from the side       | One plane                                       | Fold the card along its axis: side 0.30, sag 0.22                         |
| Painted light that does not turn    | The picture holds shadows                       | Bake color and normals of real needles without light, then light the card |
| Crown thins or swells with distance | Averaging alpha in small mips                   | Rescale each mip so the share of texels above the cut stays the same      |
| Black fringe                        | See-through texels are black                    | Fill them with the average color of the plant                             |
| Leaves are giant                    | One card holds a whole branch of the wrong size | The source is a branch 2.5 m long. Needles stay 17 to 26 mm               |

`bakeTiles()` and `atlas()` do the second, third and fourth in the page, from any object. No image
file is needed.

Two levels cross-fade with an even dither over 6% of the distance. At 12% every tree in the middle
distance is half dissolved.

### Trees with a crown

A pine recolored green never becomes a beech: the structure differs. `BEECH` and `COPPER` in
`trees.js` grow from limbs, and go through the same four levels.

```js
import { BEECH } from './world/trees.js';
const APPLE = { ...BEECH, name: 'apple', height: [5, 6.5], crown: 0.24, spread: 0.5, fork: 0.3, limbs: [8, 5], branches: 300 };
const shapes = [[BEECH, 1], [BEECH, 2], [BEECH, 3], [APPLE, 4]];   // new Forest(renderer, land, { spots, shapes, bark })
```

| Part     | What makes it read                                                                                                                                 |
| -------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Limbs    | Ten leave the trunk from a fifth of its height and aim at points of an egg-shaped crown. Each forks five times. Every branch starts on one of them |
| Branch   | A crooked axis, side twigs of very unequal length, one in eight missing. With a regular outline, each branch looks like one giant leaf             |
| Leaf     | Four triangles folded along the rib, about 10 cm, in flat sprays turned to the light                                                               |
| Daylight | By distance from the heart of the crown, not from the trunk                                                                                        |
| Bark     | Smooth and gray: `bark` tints the texture, `relief` 0.35 flattens it                                                                               |

A beech has 480 branches, a spruce 112: about 11,500 triangles in cards against 2,700. Space beeches
farther apart, `gap: 4.2` in `plant()`. Palms have fronds and no limbs: start from a generated or
modeled one, and take its levels through `scenario-threejs-assets`.

**Another season** is four values on `place`, and one on the grass:

| Value                      | June, in `brook.js`                                                                          |
| -------------------------- | -------------------------------------------------------------------------------------------- |
| `tone(p)`                  | Color of blades, turf and far slopes: a green from (0.05, 0.10, 0.014) to (0.13, 0.14, 0.04) |
| `floor`                    | Tint of the litter under trees: 0.30, 0.40, 0.62, brown                                      |
| `canopy`                   | Three greens of woods seen from kilometers away                                              |
| `makeGrass(land, { dry })` | Share of straw and rust: 1 in autumn, 0.1 in June                                            |

### Far trees

A far bank fills a third of the picture and is made of pictures of trees. Baked from leaf cards,
ours were smooth cones that looked like clay. What cured it:

| Defect                             | Cure                                                                                                                                             |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Closed cone                        | Bake from the real needles, with gaps between branches down to the trunk                                                                         |
| One value from top to foot         | Value by branch, dark heart, light tips                                                                                                          |
| A comb-like row of identical trees | Five more shapes for the far bank only: two open larches, two spruces, a dead one. Some lean. Heights from 0.22 to 1.4, a third of them saplings |
| One orange                         | Hue per tree from yellow to rust, dark evergreens in drifts                                                                                      |
| Same tree upside down              | The mirror draws the same leaf cards, so its trees improve when the cards do                                                                     |

`new Forest(renderer, land, { spots, shapes, bark })` takes the list, see `lake.js`. Shapes:
`LARCH`, `PINE`, `OPEN`, `SPRUCE`, `SNAG`, `BEECH`, `COPPER`.

**Silent fault.** In r188 a `NodeMaterial` ignores `maskNode` when it has a `fragmentNode`. A bake
written that way fills the whole card, and nothing warns. Put the test inside the fragment, or draw
the needles as meshes.

- Far trees that skip shadow maps burn orange on a slope in shade. One ray to the sun per tree, on
  the CPU, fixes it: `land.sunAt()`.
- Beyond 300 m, more crowns per tree add nothing. More trees do: the lake went from 7,000 to 12,000
  when trees were added to the far bank and the knoll behind it.
- Every level keeps its trunk. In an earlier scene, 471 of 488 distant crowns floated: the level had
  dropped the trunk, and nobody saw it in seven rounds of captures.

## Instances: send only what changed

Refilling pools with `needsUpdate` each frame wrote 1,795 KB a frame here. Two helpers in `leaf.js`
brought it to 83 KB, with no pixel changed:

- `watch()` returns a function that says whether the camera moved since the last list. If not,
  nothing is rebuilt.
- `send(attribute, count)` sets the update range to the instances in use, then flags it.

WebGPU binds eight vertex buffers. A geometry with nine separate attributes gives an invalid
pipeline and one console warning, while its shadow still draws. Pack values into the fourth
component.

## What lies between the tussocks

A ground between grasses that is only a texture reads as felt.
`makeLitter(land, { box: 17, pebbles: 1700, leaves: 3600 })` lays small stones and curled leaves as
meshes, in a square of 17 m that follows the lens. Places come from a hash, so nothing is written
per frame: two draws. Leaves are denser under trees, pebbles at the water and under it. Hide it from
the mirror.

Under it, the ground material keeps patches of bare earth, needles and grit with their own edges,
and dark turf roots.

## Shrubs and drifts

`makeShrubs(land, { spots })` draws bushes with real leaves within 13 m. `drifts()` returns spots in
drifts along a slow noise. The three or four plants near the lens are placed by hand, off the axis,
and cross the lower edge of the frame. That is what gives a view its foreground.
