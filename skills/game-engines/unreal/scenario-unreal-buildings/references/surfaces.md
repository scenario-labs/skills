# The surfaces (the stone dresser)

The stone dresser gives every face its matter and its age. A building wears the tiling surfaces of
its region on its own UV in meters, and its wear is a rule written at every vertex.

## What the stone dresser checks

- Sharp at 2 m: no blur, no stretched texel, no facet.
- No tile is seen: no repeated stone, no seam, no grid.
- Wear sits where water, hands, feet and smoke put it, never evenly.
- A grain runs along its piece. A stone has its joint.

## Rules

- **Never an atlas for a building.** At 10 px per cm a wall of 16 m by 6 m would need 16,000 px.
  Tiling surfaces at 10 px per cm or more keep any size of wall sharp.
- **Own maps are for what is small and made by hand**: furniture. A building generated in one block
  has no inside, no thickness and no opening.
- **Each matter of the look is two surfaces**, a base and a coat: rubble and lime render, flagstones
  and the polish of feet. The coat lies over the base where the wear of a point says so, ragged by
  the base's own relief.
- **One master material, one instance a matter.** It reads the wear the shell wrote. Master material
  practice: scenario-unreal-materials.
- **Wear is a rule with its number in the look**, never a painted map:
  - render holds under the eaves and falls from the foot of the walls, in patches;
  - damp climbs the foot of the walls, more outside than inside;
  - soot blackens round the mouth of a hearth, and climbs twice as far as it spreads;
  - feet polish the floor between doors, the stair and what is used; grime stays along the walls;
  - moss takes a roof at its eave, to the north and in shade; the ridge weathers dark;
  - each beam, each quoin, each board has its own tone.

## Adding a surface

1. A flat photograph of 2 m of the matter, then its maps (base color, normal, roughness, height). A
   request names the roughness map; the generator returns it as a smoothness picture, kept as it
   comes. Generation and seamless tiling: scenario-textures, scenario-patina-retexture.
2. Declare it with its real size (`tile_m`), its relief and its roughness range.
3. A wood's grain runs from the top of the image to the bottom: the shell lays a timber's V along
   its length.
4. Prompt in film and photography language: a real thing, its matter, age, wear and real size.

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
  boards, floor, covering, iron: [`walls.md`](walls.md)), its base and its coat, what the coat does
  (tint, roughness) and how far one piece differs in tone from its neighbor. A brick region: the
  walling is brick with a lime coat. A timber region: it is boards with moss. As written: `base`,
  `coat`, `tone_vary`, `sharp` and `ragged` (how hard and how ragged the coat's edge is), then where
  they apply `tint`, `coat_tint`, `coat_rough`, `metal`, `rough`, and on a covering `macro`,
  `north_grow`, `fresh_tint`.
- `wear`: the numbers of each rule.
- Sections and spacings of timber, cut stone, window, door, stair, hearth: the blocks `timber`,
  `dressing`, `window`, `door`, `stair`, `rail`, `hearth`.
- `roof`: the numbers of appearance of each covering, and how a roof sags
  ([`roofing.md`](roofing.md)).
- Kinds of light and of fire: `lights` and `fires` ([`lighting.md`](lighting.md)).

The base and the coat of a matter name surfaces of the region's own library. The sample ships the
names and no picture.

## To come `[not yet built]`

- **Cut stone in relief**: see [`structure.md`](structure.md).
- **Displacement** on large faces. Today surfaces carry a normal map only.
- **Glass**: a window is closed by an open lead lattice. By day at 2 m the void shows.
- **Stained glass**: colored glass in lead, and the colored light it throws: see
  [`lighting.md`](lighting.md).
- **Unique detail**: decals, carved stones.

## Traps

- **A texture has power-of-two sides.** Another size is never streamed and gets no mipmaps
  ([`sources.md`](sources.md)).
- **A wood photographed across its grain** gives beams with the grain across.
- **The fineness of wear is the fineness of the mesh.** Patches have the grain of the base's relief,
  but their outline follows the vertices. Cut large faces in cells (0.3 m here).
- **One key for the whole look** makes a light's number rebuild every wall. Key each part by what it
  reads.

## Proof view

Each matter at 2 m in raking light: a wall bay outside, the same bay inside, the floor between two
doors, a corner with its quoins.
