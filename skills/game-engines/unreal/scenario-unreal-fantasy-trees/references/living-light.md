# Living light: the flesh, its glow, the lamp beside it

Read this once the [soft bodies](soft-bodies.md) stand. What light does in the air and to the eye,
and the contract `glow` (color, cd/m2, where, beat, what wakes it, lamp), belong to the skill
`scenario-unreal-atmosphere`, its page on dark places.

**What stands, after two passes on one bench.** By day and in the dark the bulbs now hold at 1, 3
and 6 m: a clot low in clear flesh, neighbors lit on the side that faces it, moss and ledge read at
the foot (E). Films at 3 m and threads hold. Open: the price of the lamps near by, a pool that
mirrors the clump whole, the grains of a clot told apart.

Marks: **E** seen in the engine, **O** offline only, **S** read in the engine's source or in Epic's
pages, **K** from memory, **C** chosen. UE 5.9.

## What the engine offers for flesh on Nanite

| Way                                                                                                                                                                                                                        | Gives                                                                     | Costs, limits                                                                                                             |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Opaque, subsurface profile (Epic's documentation, 5.8, [Subsurface Profile Shading Model in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/subsurface-profile-shading-model-in-unreal-engine)) | Light that softens in the skin; thin parts lit from behind by true lights | A pass on the screen, not in the body: no light comes from the far side by itself. 255 profiles at most, no metal (S)     |
| Opaque, plain subsurface                                                                                                                                                                                                   | The same light from behind, no softening                                  | One color for what goes through (S)                                                                                       |
| Translucent                                                                                                                                                                                                                | One truly sees through                                                    | Not Nanite, sorted by whole meshes, a poor shine: kept for a film of water, never for a clump (K)                         |
| Substrate slabs                                                                                                                                                                                                            | Layers: a wet skin over flesh                                             | MegaLights' path for light through a Substrate body is still marked to do in 5.9's source (S): test before counting on it |

Price of the three opaque ways when the clump fills a picture of 2560 x 1440 (E, two readings each):
profile 7.2 ms a frame, plain subsurface 6.5, no light through 6.2. By eye, profile and plain could
not be told apart in the dark. Take the plain one until a picture by day asks for more.

So: **opaque, and what is inside is computed along the bent ray.** Nothing is seen through; every
part stands at its own depth, so it slides as one walks by.

## The light inside: a small clot, and a fall

The first bulbs glowed from everywhere and were a lampshade. A true body gives light from a few
cells and dims it on the way.

1. **A clot of seven grains, low in the body**: a quarter of its width, a third of the way down from
   the middle. What is heavy sinks (C).
2. **Seen straight**: each grain is a soft disc where the bent ray passes it, dimmed by
   exp(-(takes + milk) x path).
3. **Thrown aside once.** Milk in the flesh sends some of it to the eye from beside the clot. No
   marching: with `miss` the distance by which the ray misses the clot, `clot` the clot's radius,
   `soft = sqrt(miss^2 + 0.35 x clot^2)`, `tc` how far along it stands, `chord` the length of ray in
   the body (K, the airlight integral):

   `light = milk / 4pi x candela x (atan((chord - tc) / soft) + atan(tc / soft)) / soft x exp(-(takes + 0.4 milk) x (tc + miss))`

   The clot is no point: `soft` gives it its size, so a ray through its middle (`miss` 0) divides by
   0.59 of its radius, and the two arctangents over `soft` never pass pi / soft, 5.3 / clot. The
   0.35 is chosen (C).

   Add 3% of candela / radius^2 for what is thrown again and again. The two numbers 0.4 and 3% are
   fitted on the path of light itself (Cycles, a sphere of 33 cm, index 1.36): 8% off in the mean at
   milk 5 a meter, 15 to 40% at 6.5 (O).

4. **What comes out: the clot is 20 to 26 times the outline in a bulb of 33 cm, 40 to 85 times in
   small ones** (O). The bent ray enters by the outline too, but passes the clot at 0.7 of the
   radius: distance does the work, not a painted rim.
5. **Colors by length**: takes 1.9, 2.4, 4.6 a meter in red, green, blue. Near the clot pale green,
   at the far side olive, in a small bulb cooler than in a large one (O). Give the light a broad
   color (0.40, 1, 0.52), never one pure green.
6. **What stands before the light is dark by how much light is born behind it**, and the arctangents
   above say it at any depth: seeds, bubbles (dark ring, one glint on the side of the clot), veins.
   In a hash of cells, one thing a cell, five depths.
7. **Veins are paths**: grow them offline from the foot to the crown, forking, thinning, ending
   free, into one map of directions from the crown (middle) to the foot (rim). Read it by the
   direction from the body's middle, at two depths. Over the clot they are dark; on the dim flesh
   the same vein is pale, since it throws light aside. One rule gives both (O).
8. **Bend the ray by the soft dents, never by the pores**: by the pores the inside boils (O).

**Eight numbers a point** (Nanite keeps four UVs, 14 bits each: S): the way to the body's middle
(3), meters through, how hidden, height over the foot, the body's width, and one whole number that
packs its hazard, its kind and its light. Turn the first three from local to world, or a turned
clump looks into its neighbor.

**Play the shader's own text offline.** Written plainly (one statement a line, `select` for `?:`),
the same text runs in numpy on what an eye sees of the mesh, under the engine's film curve. Five
looks a minute, no editor. What it cannot show: walls that send light back, shines.

## Make it light what is round it, once

1. **Its own true lamp, at the middle of the body and six tenths of it wide**, not in the clot. What
   lights the ground is the whole skin; a lamp in the clot stood so low that the small neighbors hid
   the ledge from it (E).
2. **Its candela is summed from the matter, never chosen**: play the shader's text over the skin
   from six sides, mean light times what is seen of it. A bulb of 33 cm whose naked grains give 140
   cd/m2: 0.76 cd, of its own color (O).
3. **The body does not shade its own lamp**: a skin with one side is culled from behind, in shadow
   maps and in rays alike. Leave `Two Sided` and `Shadow Two Sided` off (S: `SetupShadowCullMode`,
   `MegaLightsHardwareRayTracing.usf`; E).
4. **Take the same light out of Lumen**: in the material's custom text, `#if LUMEN_CARD_CAPTURE`
   multiplies the glow by a number, 0 where a lamp stands. The eye still sees it, so does a mirror;
   Lumen's picture of the body is dark (S, E). `Ray Tracing Quality Switch` does it too, and blinds
   the reflections by rays.
5. **Prove it by a card half a meter away**, level, where nothing stands between, and its lux worked
   out by hand. Read it with the lamp alone, with Lumen alone, with both. Ours, half a meter from
   the great one: by hand 1.23 lux; lamp alone, Lumen kept dark, 1.00; Lumen alone 1.63; both 1.88.
   So the cut works: once, a fifth under the hand's sum. The two alone add to 2.63, not 1.88: why is
   not known (E).
6. **Lamps for the strongest three, shadows for them only**; the grains of one clot are one lamp.
   Under 1% of the great one, none.
7. `transmission` off on these lamps: the neighbor is lit on the side that faces it, and does not
   light up whole.
8. **Threads** keep a lamp at their tips (cd/m2 x lit area). A beat reaches Lumen's walls some
   seconds late; a true lamp stands at the middle of the beat (0.85 to 1 every 11 s: 8% off at
   most).
9. **Mist**: left out. It showed nothing at these strengths (E).
10. **Water gives the glow back by reflection** (E). Calm (slope 0.001), its sheet up to the foot of
    the ledge, on the line from the eye to the clump mirrored. Seen from 1.7 m high at 6 m, that
    spot lies 1.6 m before the clump.

## The eye in the dark

- **White is about 1.2 x 2^EV cd/m2.** Set the brightest core at three times that: the film curve
  gives 245 of 255, still colored; at six it gives 252 and the color is gone (O). Here the core
  shows 9 to 12 cd/m2: EV 1.1 to 1.5.
- **Beside what the room reads**: the mean light of the picture, from its own pixels, was 0.06 cd/m2
  at 6 m and 0.28 at 1 m, which asks for EV -1.1 and 1.2 (log2 of 8 x mean). We stand at 1.1 and
  1.4. Say both numbers (E).
- **The light at the camera is paler than one thinks**: a glow of (0.45, 1, 0.33) at the core comes
  out near (0.92, 1, 0.88) at that white, and as strong green only where it is a tenth as bright
  (O).
- **One lux of dusk from far, from a wide mouth.** A small strong one cuts the bulbs with a hard
  gray patch (E).

## Price, 2560 x 1440, ProfileGPU, two readings each (E)

|                                                 | Frame      |
| ----------------------------------------------- | ---------- |
| Clump at 1 m, its six lamps, three with shadows | 9.56 ms    |
| The same, no lamp, Lumen carries it             | 6.52       |
| No clump                                        | 6.51       |
| Clump and lamps at 12 m; without                | 5.44; 5.38 |

**The flesh costs nothing that can be read; the lamps cost 3 ms when they fill the picture**
(shadows 1.3, lighting 1.4) and 0.06 at 12 m. First to try: one lamp a clump, at the great one, the
rest left to Lumen; then MegaLights. Neither is measured with this clump.

## The bench, before any cave

A closed room of the place's own rock, 19 m long, with a pool, stones, moss, one clump. In it, gray
cards standing at known distances, and beside them small cards of a **known** light (0.05, 0.2, 0.8,
3.2 cd/m2). Comparing a gray card with the small ones gives its luminance L in cd/m2, whatever the
tone curve does. That is not yet lux: a matt card of reflectance r receives pi x L / r lux on its
face (K). Take r from the card's own base color, 0.5 here, so 6.3 x L; no shine on it, and lay it
the way the lux is asked.

- **Put the sky out, do not only wall it out.** With the sun up over a sealed shell of rock, the
  room stood in amber daylight at the opening an eye has in the dark: 14 stops make a lamp of a leak
  of a ten thousandth (E). Every picture taken so says nothing about the glow.
- **Fix the eye and write it**, the same at 1 m and at 6 m for one clump.
- **A switch for each part**: glow out, matter alone, lamp alone, no mist, no moss, no clump. Check
  in the log that the switch worked: a failed one gives two equal pictures, and one believes that
  nothing changed (E).
- **By day**, in the open, the same clump: a green gel, wet and veined, and no trace of light (E).
- **Leave a lux of day at the far end.** With none at all, wet skin has nothing to shine by and the
  rock is not there (E).
- **Know the size of a stone before you scale it.** Pieces cut 5 to 8 m wide buried the whole clump,
  and a laying was lost (E).
- **Compare two runs of one laying only.**

## Refused

- **Neon**: one flat color, brighter than white everywhere. The glow must leave some of the body
  below white.
- **Lampshade**: as bright at the outline as in the middle.
- **Colored shine**: the reflection takes the color of the glow. It is plastic.
- **Sticker**: the clump glows and the moss at its foot is black.
