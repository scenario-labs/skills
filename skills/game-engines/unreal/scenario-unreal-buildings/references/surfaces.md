# The surfaces (the stone dresser)

Choose the chart by construction. A long wall and a carved figure set into it can share stone color
while each keeps a different mapping method.

## What the stone dresser checks

- Sharp at 2 m: no blur, no stretched texel, no facet.
- No tile is seen: no repeated stone, no seam, no grid.
- Wear sits where water, hands, feet and smoke put it, never evenly.
- A grain runs along its piece. A stone has its joint.

## Rules

- **Coats, floors, timber.** A single atlas covering a 16 m wall at 10 px/cm would need 16,000 px
  across. Use tiling PBR fields at measured scale, UVs in meters along the face. A stone wall is not
  a surface: page `rubble` of scenario-unreal-stone.
- **Fitted art.** Keep the registered atlas of a carving, figure or fitted detail. Preserve its
  islands, padding, scale and oriented grain. Check the join against the adjacent field. A broad
  planar projection will crush the return.
- **Catalog wear.** The sample uses a master with one instance per matter, a base and a coat such as
  rubble and lime. Vertex wear controls the transition, broken up by relief. Surveyed work can use
  dedicated materials and fitted masks. Place wear by cause in either pipeline.
  - render holds under the eaves and falls from the foot of the walls, in patches;
  - damp climbs the foot of the walls, more outside than inside;
  - soot blackens round the mouth of a hearth, and climbs twice as far as it spreads;
  - feet polish the floor between doors, the stair and what is used; grime stays along the walls;
  - moss takes a roof at its eave, to the north and in shade; the ridge weathers dark;
  - each beam, each quoin, each board has its own tone.

## Adding a surface

1. Start with a measured, de-lit reference. Record the source convention of each map, its channel,
   packing and conversion. Use sRGB for color and linear data for masks. A filename alone cannot
   determine polarity.
2. Convert true smoothness once with `roughness = 1 - smoothness`. Use actual roughness directly. In
   the **Feldspar** example packed R is roughness, G height and B ambient occlusion. Its normal
   green already targets Unreal. Flip green exactly once across preparation and import for an
   opposite source convention, zero times for an already compatible map. Inspect an asymmetric ridge
   under grazing light against its height gradient. Reversed relief exposes a sign error.
3. Crop all channels together. An 80 px overlap on 2048 px leaves a physical period of
   `tile_m × 1968 / 2048` even after resampling. Record this adjusted span and avoid a second seam
   pass. Keep relief and roughness ranges with the recipe.
4. For wood with vertical grain, lay V along its length. Prompt in film and photography language
   with the material, age, wear and real dimensions.
5. **With no reference at all**, a matter is built from noises at measured widths, one a cause:
   broad tone, the grain or bed of the matter, its cracks, then weather by place. Put the contrast
   in the finest lines, never in the broad soft bands, or it reads as brushed on. Two recipes, tried
   offline alone: wood, page `timber` of scenario-unreal-timber, 7; stone, page `look` of
   scenario-unreal-stone, 5.

## The look of another region

Copy the look. A plan kept as it stands does not change. A brief resolved again for the new region
may draw other walls and another pitch ([`brief.md`](brief.md)).

The sample holds two: [`look.json`](../assets/sample/look.json) for a rainy hill region and
[`look_dry.json`](../assets/sample/look_dry.json) for a dry one. The second is the first with three
things changed: its `region` block, the stone of its surfaces (limestone where the first has
granite), and three numbers of `wear` (less damp at the foot of a wall, more render left on it).

- `id`, and `cell_m`: the size of the cells large faces are cut in, so that wear has vertices to
  follow.
- `region`: the region's entry, read by the resolver ([`brief.md`](brief.md)).
- `matters`: for each slot of the shell, named by its matter (rubble stone, daub, cut stone, timber,
  boards, floor, covering, iron: page `walls` of scenario-unreal-stone), its base and its coat, what
  the coat does (tint, roughness) and how far one piece differs in tone from its neighbor. A brick
  region: the walling is brick with a lime coat. A timber region: it is boards with moss. As
  written: `base`, `coat`, `tone_vary`, `sharp` and `ragged` (how hard and how ragged the coat's
  edge is), then where they apply `tint`, `coat_tint`, `coat_rough`, `metal`, `rough`, and on a
  covering `macro`, `north_grow`, `fresh_tint`.
- `wear`: the numbers of each rule.
- Sections and spacings of timber, cut stone, window, door, stair, hearth: the blocks `timber`,
  `dressing`, `window`, `door`, `stair`, `rail`, `hearth`.
- `roof`: the numbers of appearance of each covering, and how a roof sags (page `roofing` of
  scenario-unreal-timber).
- Kinds of light and of fire: `lights` and `fires` ([`lighting.md`](lighting.md)).

The base and the coat of a matter name surfaces of the region's own library. The sample ships the
names and no picture.

## Sample limitations

- **Stone walls**: no surface makes one. Each stone is geometry: scenario-unreal-stone.
- **Glass**: a window is closed by an open lead lattice. By day at 2 m the void shows.
- **Stained glass**: colored glass in lead, and the colored light it throws: page `glass` of
  scenario-unreal-stone.
- **Unique detail**: decals, carved stones.

## Traps

- **A texture has power-of-two sides.** Another size is never streamed and gets no mipmaps
  ([`sources.md`](sources.md)).
- **A wood photographed across its grain** gives beams with the grain across.
- **The fineness of wear is the fineness of the mesh.** Patches have the grain of the base's relief,
  but their outline follows the vertices. Cut large faces in cells (0.3 m here).
- **One key for the whole look** makes a light's number rebuild every wall. Key each part by what it
  reads.

## Requested visual comparisons

Compare at contact, 2 m and approach distance in shade, sun and grazing light. Include both sides, a
corner, the tread foot and the floor between doors. Reject stretched returns and repeated patches.
Relief lost when normals fade at distance needs geometry if it carries the silhouette. Leave
unobserved conditions open.

## A second matter, laid over a finished wall

A building of one stone from foot to tip can lack contrast from afar. Try the dark (or the bright)
matter as **a layer of pieces of its own over the finished stone**: slabs nailed on a spire, lead, a
cap of metal. The stone is not made again, and one word of the data takes the layer off.

- Seen in the engine on one spire: 382 slabs and 67 lengths of lead, plainly better at 40 and 80 m,
  still read at 300 m. Laid by itself in one short run. Its taking off was written, not tried.
- The slope is **measured on the stones that stand**, never taken from the plan; a string course
  under the spire gave a false one.
- Each slab is held by its head on the stone and lies by its tail on the one under it. Some are lost
  in patches: the pale stone shows and nothing hangs.
- **Darken the ribs too.** Left bare, they took the dark off the whole spire from 80 m on.
- Old copper is brown-black. A fresh green was too bright at 40 m, and a lighter brown was the
  stone's own tone.

## The line of still water

A building that stands in water, or stood in it, carries **one level line on every matter**. In the
engine on a tower and a hall in a lagoon.

- It is **a height the matter reads**: the pixel's absolute height less the water's, the way its
  face looks up, one noise. Written once as a function that stone, wood, reed and bronze all call.
  It is neither in the vertices (one mesh stands at many heights) nor in the instance (which knows a
  piece's two ends, not a line across it).
- From below: silt on what looks up and weed on the sides; a green band just over the water (40 cm
  here); a pale line of old storms (1.2 m); dry over that. The noise thins a band; an edge moves by
  a centimeter at most, for water is level.
- **Nothing tilts it**: a wall that leans keeps a level line.
- A region that says no line has none, and its matters are not compiled again.
- What is under water shows by the water's own numbers: page `ground-water-seen` of
  scenario-unreal-cartography. Milk over drowned stones was a sheet of ground mist 30 cm thick, not
  the water.

## A matter reads the numbers of its own family

Each family of matters gives its own meaning to the numbers an instance carries: eight for a timber
(rain at each end, rot, dust ..), eight others for a stone. Bronze written in the timber's family
and handed a stone's numbers came out white. **Name the family in the data of each piece**, and
refuse a piece whose numbers belong to another. In the same way a mirror by a negative size stood
forms on their heads in the engine: turn a form, or cut its twin.

## Diagnosing a wall that reads too dark from a distance

Put the wall and a neighboring building in the same frame. Find similarly oriented sunlit faces, a
return in shade and an exposed natural outcrop. Keep the standing camera, hour, field of view and
weather fixed. Sample small rectangles away from joints and vegetation. Compare the differences
within each frame. Automatic adaptation can darken the sky and the comparison building when the wall
gets lighter.

Repeat with a neutral surface and then with materials disabled. A bright line surviving both
warrants a section through the two adjoining faces. When a broad tonal mismatch disappears, follow
the base color through every tint, layer, wear factor and cavity operation. Check the packed
channels individually. Apply cavity to ambient occlusion. Multiplying direct diffuse by it as well
can make every joint read as dirt. Keep the regional light and exposure.

At the source, compare both components of the normal to the negative height gradient. Confirm the
green convention after import. Compare the unlit repeat and grazing relief. Measure the omitted
margins in a seam blend and shrink the physical repeat by the same fraction. Estimate screen pixels
per meter from the view. Detail below one pixel disappears in the mips. Give a continuous damp patch
a larger scale than the mineral grain. Let the same exposure of the rough interior change color,
relief and roughness together. Concentrate the largest fragments at real losses. Check still-dressed
stone near the hand, the underside of a damaged piece and the wall at a distance before adopting the
family.

A torn end of wood and its grain: page `timber` of scenario-unreal-timber, 5.
