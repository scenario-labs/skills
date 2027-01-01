# Conifers: spruce, larch, any tree in whorls

E, O, S, K, C: as in [causes](causes.md). Engine facts were read in the source of 5.9.0, then seen
on the bench.

A growth simulation makes a conifer badly: a bare broken leader, soft shape, one size whatever is
asked. A conifer is regular by nature: one trunk, a whorl of limbs a year. **Build it by the
Procedural Vegetation Editor's own grafts, by rule**: every number then changes one thing.

## What makes each one known (S: photographs below)

| From  | Spruce                                                                                                                                                                | Larch                                                                                                         |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| 100 m | Dark narrow cone, saw-edged tiers, one pointed leader. Width over height: 0.35 near the tree line, 0.4 to 0.6 alone, 0.2 in a wood                                    | Airy: 40 to 50 percent sky, trunk seen to the top. Young: a light cone. Old: broad, uneven, heavy limbs       |
| 30 m  | Top boughs rise 45 to 55 degrees, middle ones lie level, low ones droop 20 and lift their tips. In a wood the bole is bare for 50 to 70 percent, with gray dead snags | Limbs level or a little down, ends swept up. Thin twigs hang from them                                        |
| 5 m   | Shoots are thick brushes, in flat plates above and hanging combs below. Bark gray to red-brown, in small scales                                                       | Needles in tufts of 2 to 3 cm on knobs every 2 cm. Cones stay. Winter: a tan haze of twigs, never a dead tree |

## The build

1. **Trunk**: a grower with one generation, senescence, gravity and light off. Height = cycles x
   segment length, plus 0.3 to 0.8 m for the shoot of the leader, when the apical priority is held
   level at 1 (E). The target length is no height.
2. **Limb**: one of 1 m, grown with three seeds, its end bent toward its own up. That is the larch's
   upsweep: strong there, slight on a spruce.
3. **Whorls**: graft the limbs along the trunk in groups of 4 to 6 (spruce) or 1 to 4 (larch), by
   two curves: length and angle along the crown. Then single smaller limbs between whorls. Without
   them the tree is a bottle brush (E).
4. **Chance**: limb length from 0.6 to 1.12 (spruce), 0.5 to 1.15 (larch). At 0.78 the tree reads as
   a machine's (E).
5. **The crown of a wood tree starts short**: 0.4 of the longest limb at its foot, full at a fifth
   of the crown. A crown that starts at full width reads as a lollipop (E).
6. **Sag**: gravity on the whole tree, 0.35 dry, 0.9 to 1 under snow.
7. **Sprays**, in four passes: plates in the plane of the limb, combs under it, shoots at the
   leader, dead boughs on the bare bole.

## A spray has an up

Draw the shoot along +Z and its sky on +Y. The face vector of the distributor turns +Y to the sky.
It reads only the second vector unless dual vectors are on, through a ramp that is linear by
default: set that ramp level at 1, or parts turn by halves (E). A twig with needles all round and no
up can carry no snow, no plate and no comb (O).

## Traps

| Seen                                    | Cause                                                                                                                                                                              |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The trunk is a post, limbs are sausages | The least radius of the mesh is in meters and comes before the scale of each generation: 0.0025, not 0.15 (E)                                                                      |
| Almost no sprays                        | With spacing by branch, the count is for a limb as long as the TRUNK, shared out by length. Ask trunk length over spacing, and at least twice the trunk over the shortest limb (E) |
| Limbs stand along the trunk             | The angle is counted from the square to the parent: 0 is level, 90 is along it, below 0 droops (E)                                                                                 |
| A tree of the wind bows like a hoop     | Sideways gravity: 0.1 at most on a pole of 9 m. The wind is told by the outline (E)                                                                                                |
| Snow like white leaves                  | One body a shoot. Lay clumps of two or three times their thickness, less on a steep shoot, none on one that hangs (O, E)                                                           |
| A golden larch like a ball on a stick   | Needles laid all round a thick spray. Tufts on hanging twigs, and half the crown is sky (E)                                                                                        |

## One tree, many states

Gold, bare and snowed are the same seed and values with other sprays: the tree a traveler knows
stays the same one (C). Eight sprays made twelve trees.

## The price

**A still's price is false**: a capture that turns the shadow cache off draws every shadow page
again at each frame. Read the frame with a camera that turns and the cache on (E).

One wood of about 900 trees on 100 x 100 m, its floor laid, one bench (E), GPU in ms:

|                                                  | Whole | Shadow depths      | Nanite visibility |
| ------------------------------------------------ | ----- | ------------------ | ----------------- |
| In play, 2560x1440, camera turning, inside       | 14.7  | 5.4                | 3.9               |
| The same, at the edge                            | 11.5  | 2.4, peaks of 10.2 | 4.0               |
| Still, 1920x1080, every page drawn again, inside | 17.1  | 9.8                |                   |
| The same, no plant at all                        | 10.7  | 4.5                |                   |

- Wind stopped, or no shadow under what is lower than a knee: no gain past the noise of 0.3 ms (E).
- The sun's shadow at half its texels a side (`r.Shadow.Virtual.ResolutionLodBiasDirectional` from
  -1.5 to -0.5), stills: depths 9.8 to 3.4 inside, 8.5 to 2.9 at the edge (E). The gain in play is
  smaller, and not measured. It is a cut of the picture's detail: show the two stills to whoever
  decides.
- A wood spruce has 40 to 52 million triangles of needles and about 500 bones, an old larch 54
  and 290.

## The bark, drawn from numbers

Judged offline at 1, 3 and 10 m on a lit trunk, then in the engine at 3 m (E): old spruce, young
spruce, dead spruce, larch each read as themselves.

1. **Draw the relief first, take the color from it.** Low is the red or dark under-bark, high is the
   old gray face, a slope is the torn edge. A color drawn alone reads as print (O).
2. **Spruce, old**: round scales of 1 to 4 cm laid over one another, each lifted at its lower edge,
   gray-brown over redder. No long furrow: a furrowed spruce is a pine (S). **Young**: thin
   brown-gray scales of 0.5 to 1.5 cm. Copper, as some photographs show it, reads as an orange pole
   in a wood at noon (E): leave the warmth to a low sun.
3. **Larch, old**: long plates 5 to 6 cm wide between deep red furrows that join at a point (S).
   Furrows 1.5 to 2 times too wide was the first fault: the plates hold most of the surface (O).
   **Young**: thin, gray-brown, over a red-brown ground (S).
4. **Nothing that can be known again in a tile**: no resin run, no large patch of lichen. They want
   a layer of their own (O).
5. **A young tree wears a young bark**: another picture, never the old one made small (S).
6. **A spruce dead on its feet**: gray wood cracked along the grain, a third of its bark still in
   plates, brown where it let go last (S, E). Pale driftwood on it reads as a birch (E).

## Dead stems

What is dead, standing, thrown or lying, has its own page: [dead wood](dead-wood.md). One thing is
the conifer's own: its plate of roots is flat, a hand or two thick, and lifts whole (S).

## A tree on a rock

One skin for bole and roots, drawn for ONE stone (E at 3 m). Walk each root as a line on the stone's
height: outward, down its falls, drawn to its joints. Join the lines and a sleeve round the bole in
one distance field, and make one mesh of it. Let the sleeve end ragged and dive under the bark of
the grown tree, which has no flare. Stone, roots and tree are a set with one place each.

## A tree of the brow

A graft can have a side: `Alternate` with an added angle of -180 degrees puts every limb at the
start angle. Three such passes, at 0 and 44 degrees on each side, make the comb of the lee; whole
whorls below a fifth of the height make the skirt the snow protects; dead stubs stand to the wind
(E). Lay it turned to the wind.

## A wood, and not an orchard

One height, one age and one bare height make an orchard, whatever the tree (E). The causes, each a
layer:

| Cause                               | What it lays                                                                                                                                                                                                                       |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Those who came first took the light | Tall ones in groups where the soil is deep, a few a third higher; a second age among them                                                                                                                                          |
| Thin soil between the groups        | The same age at half the height, close: the roof dips there over tens of meters, never from tree to tree                                                                                                                           |
| The others stay under them          | Thin poles, a tuft at the head, dead twigs all the way down: about one stem in five                                                                                                                                                |
| One fell                            | A glade: its log with the plate, older logs, many young of one age, low shrubs and grass                                                                                                                                           |
| Light on one side                   | The edge: only trees with boughs to the ground, 2.5 m apart over 6 m, 8 on 100 m2, as many young before them, a line that goes out and in. Keep the tall ones behind it. At 15 m it is a wall (E); at 3.6 m apart boles showed (E) |
| Wind and cold at the top            | The last ones: small, apart, a wide skirt, a flag                                                                                                                                                                                  |
| The shade                           | Needles thick at the bole, thin in gaps, bare humus under the densest; moss where it is damp; no light falls between two boles of a closed wood, so no grass there (S, C)                                                          |
| Snow                                | Thin and torn under crowns, whole in a glade (E). Every plant wants its snowed state, young and dead ones too (E)                                                                                                                  |

A wood of 350 stems a hectare inside shows sky between all of them; at about 600 it closes (E).

**Larch is the tree of light**: bare soil, an old slide, a burned side. It stands apart and grass
comes to its trunk: no needle floor under it (S). Where a game makes it a resource, it stands in the
map's spots alone (C).

**Light of the stills**: under these spruces at noon 10.8 to 12 EV, in the open 12 to 14, snow 13 to
14.8 (E). Take each eye at three stops and keep the one whose middle gray is right: a wood shot at
the sky's exposure is judged black for nothing.

## What does not hold yet

- **The floor**: among needles the ground shows flat chips of many colors, mint and purple with
  them, in patches of a meter or more, in the engine alone (E). Not the soil beneath, nor the
  thickness, holes or twigs: it stays when the needles are the soil itself. The same matter drawn
  offline has none (O). Cause not found.
- The roof from 100 m dips at its edges and by groups, but its middle is still a comb of like points
  (E).
- Sedge at a stream: laid, not made out in a still.
- The gold of the larch's needles in the grass is hardly seen (E). The sward itself holds.
- Thicker bark at the foot: the picture runs once round the trunk, so its plates widen with the
  flare.
- Lichen on the weather side, beards on dead boughs, resin: nothing.

## Photographs looked at

On Wikimedia Commons, `https://commons.wikimedia.org/wiki/File:` and the name. Spruce:
`Abete rosso 1.jpg`, `Picea abies Beskid Zywiecki.JPG` (Crusier; the name has its Polish accents),
`Alleinstehende Fichte Fichte - panoramio.jpg`, `Hochrindl 01.jpg`, `Fichtenwald.jpg`,
`Taevaskoda - Spruce.jpg`. Larch: `Larix decidua Winter.jpg`, `Larix decidua Marki 7.JPG`,
`Larch in Guarda.jpg`, `Larch cluster in autumn.jpg` (Oyvind Holmstad),
`Larix decidua-Nadelansatz.jpg`.

Barks: `Rinde-fichte-alt.jpg`, `Rinde-fichte-jung.jpg` (Gerhard Elsner),
`Norway Spruce bark detail.jpg` (MONGO), `Bark of Picea abies.JPG` (Gmihail),
`Picea abies bark 2.jpg` (Syrio), `Bark of Larix decidua.jpg` (no author given),
`WMB 20230721 Bad Leonfelden 9869.jpg` (Z thomas). Woods: `Old growth spruce forest.jpg` (FB73),
`Fichtenwurzel.jpg` (Rosa-Maria Rinkl), `Forest edge, Clioch Forest` (Chris Eilbeck).
