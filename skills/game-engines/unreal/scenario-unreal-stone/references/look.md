# The look of a wall: weather and mass, neither a grid nor cement

For the matter of squared stone ([squared.md](squared.md)), and for any plain face an eye meets from
1.5 to 80 m. Section 1 holds for rubble too. Tones, stains and growth come from the sheet's
`matters`, `colours` and `ageing`; how far, from the profile's `worn`.

**Status.** Seen in Unreal Engine 5.9: no grid of joints from 40 to 80 m, no bark at 5 m, and a
stone that no longer reads as concrete, on one church, nine stands, both looks in one run. The same
matter on other buildings was not looked at. The shared matter of rubble was accepted on a village.

## 1. One matter for all stones, one for all lime

- Tone, damp from the foot, run-off under ledges, moss and lichen are **computed** from the world
  and from what the laying knows: ground height, ledge over, cover. No stone has a texture of its
  own.
- **Read the stains on the wall's plane**, never along the normal of a rough stone: there the noise
  is swept by meters, runs like mud, crusts like fingerprints.
- Choose the grain's source with care: a rock picture made of scale-shaped crystals or straight
  cracks gives every stone that figure.
- **On paving, a joint in a picture that crosses the physical edge of a slab** cuts through a second
  layout: use a matter without pictured joints on single units, or derive relief and boundaries from
  one layout. Check diagonals in grazing light and in motion.
- Write the matter once for the engine and once for the offline renderer, change both together.
- **Snow, rain and ash come through one shared function** (page `weather` of
  scenario-unreal-vegetation). Stone gives it its numbers and writes no white of its own.
  `none_past_deg`, the slope past which no snow lies (all chosen, none seen but on one rubble wall
  and one boulder on a bench): rubble and torn core 55, dressed stone and paving 45, a polished cap
  or a tomb 35, glass and lead 30. A plumb face has none but in open joints and on what stands out
  by 2 cm or more. A chimney that smokes is bare round its mouth.
- **The head of a wall takes one cap of snow, whatever its stones do.** Seen in the engine: every
  roof white and a dry wall's head bare beside them, though its face held white lines on each ledge.
  The matter heard the snow; it judged stone by stone: a coping on edge, round-headed, a hand apart,
  keeps an eighth. Snow bridges from stone to stone. So ask first whether the point is **near the
  top there and the head is broad**, both read in the picture from above (a cross of 24 cm finds the
  head still under it on two sides at least); then it takes what falls as a roof does, down the
  upper hand of each stone's flanks too, thinning at the brink. A ledge of the face, a boulder, a
  lone stone keep the old rule. Offline, on the real stones of that wall: 53% of the head white
  before, 86 after, the face 0 and 3.5. A matter has no thickness: over a gap wider than a hand the
  cap needs a piece of its own (not built). Not yet seen in the engine.

## 2. From afar the eye must read weather and mass

Judge at **20, 40 and 80 m as severely as at 1.5 m**. Accepted close views can hide a wall that is a
grid from the road.

| What was seen                                           | Cause                                                                                   | Rule                                                                                                                                                                            |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A grid of black lines                                   | Joints open to the core, 8 cm deep                                                      | **Mortar**: a strip behind each joint, 0.9 cm back, nearly the stone's tone; smeared over the arris on a third of the wall, washed out on 14%, gone on 4%. Two triangles a face |
| Upright stripes at an even step                         | One noise drawn out 46 by 640 cm; a detail picture that repeats every 118 cm            | A streak starts under a ledge or a joint, with its own width, length and strength; most of the wall has none                                                                    |
| A chequer of blocks                                     | Each block a third darker or paler than the next, as strong at 70 m as near             | A block's own tone melts into the wall between 15 and 70 m. Sooner (from 6 m) the wall is one tone at 20 m: cement                                                              |
| Camouflage                                              | Dark patches of one size laid over the wall                                             | What carries the eye is the **building's shape**: a dark breath under each ledge, green away from the sun, a damp foot, pale where rain washes and sun dries                    |
| Fibers, as in wood                                      | A picture stretched into a stain                                                        | A fall is an even noise, read where the point is; read where another noise moved it, it waves like smoke                                                                        |
| Cloudy blots in the shade                               | Round soft noise, on a wall that the shade makes one tone                               | Patches with broken edges, set by what the building does (3)                                                                                                                    |
| White tops                                              | Pale lichen on what lies open to the sky                                                | What faces the sky is dusty and dull, never the whitest thing                                                                                                                   |
| Bark on a face at 5 m                                   | A riven slate picture as the block's skin                                               | The skin of a squared block is a massive, tooled one (dressed granite). Riven skins belong to rubble                                                                            |
| Print: bands of pattern at an even step, seen from 80 m | A carved or patterned course laid along the whole wall                                  | Great plain courses, and **few panels, each unlike the others and each with its reason** (under a load, at a shoulder of the arch), ends broken, one never finished             |
| A cloth woven over a wall at 80 m                       | A small blotch picture (29 cm a tile) with one blob a tile in the channel that was read | Look at each channel alone before it is read small; move the place it is read from, so that no step is even                                                                     |

## 3. When stone looks like concrete

**Look at the matter before the light.** Put a plain gray in its place, same eye, same hour: if the
picture hardly changes, the matter says nothing.

**Then look for false data on the stones, before the matter or the trade is changed.** The matter
obeys what each stone was told (ground, ledge over it, cover). A tower's dark fields between pale
quoins were no fault of either: 1,375 stones had been told that they lay 6 cm under a ledge, the
broken head of a lower wall in the same plane. Told only to its own stones: 112. Draw the wall in
the colors of what its stones were told.

- **Measure the fine contrast**: the spread of brightness over 3 pixels, in stops, on an even view,
  against a neighbor that reads true. The great stone had 0.07 to 0.09 in the shade and 0.06 in full
  sun, a plain gray in its place 0.05 to 0.07, the rubble next to it 0.37. After the cure: 0.10 to
  0.14 on the front, 0.13 on a tower at 80 m. Rubble and boulders stay two to four times richer: a
  flat face has no stones to do it.
- **Upright noises make poured cement.** Tone, stains and crust read noises 1.3 and 4 m wide by 33
  and 51 m tall: tall soft bands, the mark of a shuttered pour. Tone goes by patches with no upright
  noise in them.
- **A broad soft wash under sharp joints is concrete too.** Near a ledge, a breath as wide as the
  wall and an arm long; past it, water keeps to threads at uneven steps. The rain bleaches what the
  weather beats, never the wall in its shade.
- **Old granite wears a dark skin** (black lichen, the crust the rain never washes). It keeps under
  ledges, in the shade, at the foot, along the threads of water, on one stone more than on the next,
  over about half of a wall in the shade. A soft bed, and **edges broken from a meter down to a
  hand's breadth**: this is what tells a wall from cement at 15 and at 60 m.
- Then lichen by places, pores that hold the dark, the whole a fifth darker.
- It costs nothing seen: 16.2 ms of GPU before and after on the front, 13.8 and 13.6 inside.
- Judge both looks in one run, same eyes, by swapping the material: no laying is needed.

## 4. Give the grid a number

On an even view, the share of contrast between 12 and 100 cm that lies on upright and level lines,
over what an even matter has. The bad wall read 4.5 and 10.9, the mended one 1.6 and 4.9, a rock
face 0.8 and 0.8.

## 5. Stone with no photograph

**Tried once, offline, by one tester**, on limestone: nearly a photograph at 15 m, too even at 1.5
m. The left columns were run; the right one is what the failure asks, by reasoning. Read noises in
the world, but the tooling and the bed in the block's own place.

| What          | Run                                                                            | What it still asks                                                                                                            |
| ------------- | ------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| Broad tone    | 1.1 m wide, soft                                                               | Enough. A tone a block besides, 10% either way, and one block in fifteen of another bed; more is a chequer, seen in the shade |
| Grain         | 12 mm, eight octaves, contrast 0.66 to 1.14                                    | **The same everywhere is what the eye finds.** Its strength and size drawn a block; smooth in patches a hand to two wide      |
| Crumb         | 2 mm                                                                           | Under the grain, in broken faces twice as strong                                                                              |
| Pores, shells | Two sizes, cells of 16 and 6 mm, in places alone                               | Along the bed, in some blocks many, in most none                                                                              |
| Tooling       | Faint lines 7 mm apart                                                         | It was not read. Furrows in the mesh ([squared.md](squared.md), 2), dirt in their hollows                                     |
| Dark skin     | Noises of 90 and 7 cm, only near a head or under a ledge                       | Edges broken down to a hand (3)                                                                                               |
| Lichen        | Three colors, each with a sharp edge, in colonies of a hand gathered by places | Few on what was broken lately                                                                                                 |
| Relief        | 7 mm on blocks, 14 on rubble                                                   | Color follows it: dark in the pit, pale on the worn arris                                                                     |

- **Lime failed twice**: pebble-dash, then clay. It is not a stone's matter in gray: nearly the
  stone's tone, matt, sand of 1 to 3 mm, a few pebbles half let in, fine cracks, and where it broke,
  angular ([core.md](core.md), 3). It wants a trial of its own at 1.5 m before it closes a wall.
- For an engine: bake the grain, crumb and pores to a tile or two; keep tone, skin and lichen
  computed (1). Not tried.
- Judge with the fine contrast of section 3, beside a photograph at the same scale.

## 6. Not cured

Sunlit tops of heaps still burn white in a dark nave after their tone was cut by a third, so it is
not the tone: the exposure of a dark room is the next thing to try. Quoins and jambs round arches
still alternate pale and dark like a chequer.
