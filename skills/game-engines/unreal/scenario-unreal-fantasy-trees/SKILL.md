---
name: scenario-unreal-fantasy-trees
description: "Use when something that grows and could not exist must be made for Unreal Engine and still be believed: a fantasy tree with sculpted roots or trunk, gel bulbs lit from within, a film that glows on wet rock, threads of light under a roof, a giant or impossible plant. Also when a glowing plant reads as neon or plastic; when the ground at its foot stays black; when branch grafts, bark seams or Nanite break up a hybrid tree; when one walks through a great tree's trunk or is stuck in its roots; when its leaves run, a wave goes through its crown, its foliage smears. Holds soft bodies, light inside flesh, ages, the lamp in the body, PVE crowns on sculpted stock. Every natural plant, of any size or age, and its ground: scenario-unreal-vegetation. The dark, the mist and the eye: scenario-unreal-atmosphere. Water or lava that glows: scenario-unreal-water."
license: MIT
---

# What grows and could not exist

**One cause, true growth, one thing changed.** Say in one line what feeds the thing. Take the growth
of a true being, change one organ, leave all the rest ordinary: that is what makes it believed. A
natural plant is scenario-unreal-vegetation's; a great natural tree takes its body and its wind from
[Giants](references/giant-in-engine.md).

| To make                                                      | Read                                             |
| ------------------------------------------------------------ | ------------------------------------------------ |
| Bulbs, films, threads: their true models, forms, clump, ages | [Soft bodies](references/soft-bodies.md)         |
| Their flesh, the light inside, the lamp, the eye, the bench  | [Living light](references/living-light.md)       |
| A tree with a sculpted stock and a grown crown               | This page, below                                 |
| A stock from a generated mesh                                | [Generated stock](references/generated-stock.md) |
| A tree of 25 m or more in the engine                         | [Giants](references/giant-in-engine.md)          |
| The plant put together by script                             | [PVE assembly](references/pve-assembly.md)       |

**Status.** In Unreal Engine 5.9 stood one small tree of two parts, made by a tester from these
pages, and one oak of 27.5 m, by day, from 2 to 800 m. Bulbs, films and threads were seen on one
bench, a closed room, never in a whole place. In a player's hands the oak failed twice: he walked
through its trunk, and its crown rolled in waves. Both are mended: in the running game it stopped
200 balls of 200 and its crown moved with its neighbors. Not seen: a climb by hand since, a felling,
several giants together. Each page says the rest.

## Sculpted trees with procedural crowns

Start with native growth (PVE, the engine's Procedural Vegetation Editor). Sculpt only the forms it
cannot reach. PVE still assembles and exports the plant. Each graft needs a fit check and a rigid
crown limits independent wind motion.

Deliver a stock mesh, a reproducible socket list, a crown mesh and one assembled test plant. Record
the engine version and save the graph. The bundled script writes plain OBJ offline.

**REQUIRED BACKGROUND:** scenario-unreal-expert (channels, review loop). Its `ue_run.py` runs the
engine steps. If a sibling skill named here is missing from your available skills, load it with
`skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap. scenario-unreal-expert installs locally, so `skill_get` cannot fetch it.

## Establish a shared frame

1. Decide the tree's scale, silhouette, root exposure, pedestrian clearance and wind response.
   Reserve thin forks for the generator. Start from an existing mesh when available. Ask before
   generating a stock with an external service. Unattended, generate only when the task allows it
   and gives a budget. Otherwise report the missing stock and stop. A generated mesh gives the mass,
   never the near surface: [refine it](references/generated-stock.md) before fitting sockets. A tree
   of 25 m or more has its own [engine rules](references/giant-in-engine.md).
2. Fit the stock once in centimeters, +Z up. Set the origin where the trunk center meets the
   planting plane, allowing enough root below grade to anchor it. Apply transforms before measuring.
   When the height counts from the root tips, measure the tips: a bole can hang lower than they do.
   Save this fitted shape, its source, orientation and transform. An OBJ carries no reliable units
   or up-axis metadata. Import both parts with the same axis conventions, pivot and scale. Do not
   recenter their bounds separately.
3. Place each socket just inside the wood. Follow the outgoing tangent and match the collar to the
   local thickness. Check the first ring in two views. A center can lie inside the mesh even when
   its collar protrudes. Leave openings between branches so the tree reads against sky or fog.

## Grow the crown

Work in the project's own folder, never in this skill folder. Copy
[the example](assets/branch-pair.json) there as `sockets.json` and substitute measurements for the
new stock. Run [crown.py](scripts/crown.py) with Python 3.9 or newer. Use a fresh output name each
time: the script refuses to overwrite a file.

```sh
SKILL=<path of this skill folder>
python3 "$SKILL/scripts/crown.py" "$SKILL/assets/branch-pair.json" example.obj
python3 "$SKILL/scripts/check_collars.py" sockets.json fitted-triangles.obj
python3 "$SKILL/scripts/crown.py" sockets.json crown.obj --stock fitted-triangles.obj --bark-uv
```

On Windows run this in Git Bash, or write the full path in place of `$SKILL`. Use `python` when
`python3` is not found.

The first command produces two shoots with 4,040 triangles in total. The last two commands require
your own closed, triangulated stock mesh and the fitted sockets.

- The top-level `seed` selects the family. Each socket has a distinct `seed`. Both are unsigned
  32-bit integers. Keep them stable when adding shoots or comparing materials.
- `base_cm` is the XYZ center in the fitted frame. `axis` is an outward direction with nonzero
  length. `radius_cm` is the nominal starting radius. Allow space for a flared collar, up to 1.24
  times that radius.
- `length_cm` measures the main curved segment before its continuation. The script expects at least
  seven radii. `orders` controls recursive forks from 1 to 5. Start low, read the printed triangle
  count, then increase only where the silhouette needs it.
- `--stock` checks both directions of an X ray through each **adjusted** center in a triangular OBJ.
  Both scripts refuse a stock with open edges or duplicate faces, since a cap can leave through a
  hole unseen. A center where two shells overlap reads as outside.
- The output has one group per seed. Import groups as a single mesh. Optional `--vertex-color` adds
  nonstandard RGB shading for compatible importers.

## Match bark across the graft

1. Pick a tiling bark surface with grain along V. Reuse its color, tangent normal and roughness
   maps. U wraps once around each ring. V repeats every meter by default. For square bark tiles use
   `--bark-uv` at unit material scale. Each shoot repeats along its length once per initial flared
   circumference, with a 12 cm minimum to limit repetition on twigs. A stable offset at each fork
   breaks up repetition. Collar adjustments leave these UVs intact.
2. Keep the two UV values at the seam (U = 0 and 1) on coincident positions with equal normals. The
   caps have separate planar UVs and hard normals. Preserve these face corners on import and
   generate tangents for the chosen UV channel. Check for reversed grain along the final strip and
   pinching near the ends.
3. Sample the stock near socket exits, weighting triangles by surface area. Exclude glowing inlays.
   Compare linear RGB means with those of the bark tile including any color multiplier from
   occlusion. Start with a per-channel tint of stock mean divided by tile mean for nonzero channels.
   Keep tint on a material instance so adjustments need no new geometry.
4. Test winding in the destination frame, after axis conversion. For every nondegenerate face
   including the caps, compare the geometric normal to the mean of its corner normals. UE 5.8.4
   Geometry Script uses `cross(C-A, B-A)` for vertices A, B and C. An OBJ importer may already
   reverse the order. Correct a systematic inversion once at the affected boundary. Keep each
   corner's position, UV and normal together. Check UV tangent lengths and the handedness of
   mirrored islands.
5. Rotate the tree under fixed lighting and exposure. Compare bark across each join in direct light,
   shade and grazing highlights. Check roughness channels and normal map orientation. For
   tangent-space maps decode XY to signed values, reconstruct positive Z and compare normal tilt
   distributions. Match the mean and upper range with roughness contrast and normal strength on the
   graft material. Renormalize adjusted normals. Recheck both sides at the same angles.

## Bury each graft

Run [check_collars.py](scripts/check_collars.py) before export. Both scripts use Python 3.9+ with
only the standard library. Keep them together. The checker tests the first cap of each shoot,
triangle by triangle, against the fitted stock. A hollow can enter a cap even when its center and
rim vertices are all in wood.

1. Inspect the listed socket seeds in section. `outside_or_ambiguous` flags a center check failure.
   `cap_contact` flags any cap touching or crossing the bark. The command exits with code 1 if
   either list has entries, and with code 2 when it cannot check, for example an open stock.
2. Fit only the buried ring. Optional `collar_scale` is a positive factor about `base_cm` (default
   1). Then `collar_offset_cm` translates the ring in stock XYZ (default `[0, 0, 0]`). Start with a
   small shift into thicker wood. Preserve the flare where possible. Neither setting moves the next
   ring or changes later forks.
3. Rerun until both lists are empty. Inspect the exit for pinching, folded sides or a visible gap.
   Large offsets can carry the cap past the next ring. This check covers the first cap of each
   socket only and does not weld the meshes.

## Assemble in PVE

For a rigid tree, grow a very short upright carrier and route it through Mesh Builder and Bone
Reduction. Chain two Foliage Distributors along its output into Export. Connect a separate
single-entry Foliage Palette to each distributor's foliage input. Put the stock in one and the crown
in the other. The palettes carry whole meshes. A native graft node expects plant structures.
[The Python route](references/pve-assembly.md) holds the graph as working code for UE 5.9, with the
project settings it needs.

Give the stock file smooth normals or none before the import. With flat normals `Voxelize` tears
holes in solid wood.

Set both distributors the same way, because their defaults scatter leaves:

- parametric mode, spacing basis `Branch`, density 1, relative start 0 and end 0.05
- one bud per node, unit scale, no random rotation
- axil angle **90**, with the axil and scale ramps constant at 1

Two mistakes give no error. The default `Plant` basis with start 0 places nothing: the export
succeeds and holds the bare carrier. An axil angle of 0 lays the tree on its side. So count the
parts of the export and read their transforms: the stock once and the crown once, at one transform,
with +Z up, on the same low bone. A duplicate part or an offset pivot can mimic bad geometry.

Check that the carrier stays hidden and the root remains planted. Export one skeletal plant with a
Nanite assembly when supported. A rigid two-part attachment gives no independent twig wind. For a
flexible tree, test deformation and shared weights at the forks before relying on wind.

## Seat the roots and light the tree

- Inspect the lower mesh in its final assembly transform. Find **local** outward tips in three
  dimensions. Short roots often end above longer ones on the same bearing. Sample ground height
  under the entire rotated footprint. For a conservative fit, place the pivot below the lowest
  sample by the highest exposed tip's height relative to the pivot plus a small margin. Reject a
  slope if this hides the flare. Look from the ground on several sides.
- **Tell the ground it stands there**: a line of `standing.json` (page `files` of
  scenario-unreal-vegetation): `id`, `of`, `at` as `[east, north]` in meters, `crown_m` across,
  `years`, and `roots_m`, how far its roots show. Litter, shade and grass read it. In a world laid
  with X to the north, its place is X = 100 x north, Y = 100 x east.
- Keep the mineral mask fixed. Inside it, move a lighter core through a darker pigment using
  overlapping waves of different speeds and a slower bend. Drive color and emission together. Use a
  continuous coordinate across UV seams. Compare frames at fixed exposure. Different stretches
  should brighten and dim at the same time while the wood stays still.
- Check daylight and dusk. If nearby ground stays dark, give the glow its lamp by the rules of
  [living light](references/living-light.md). Fade it with distance and remove it on felling.

## Keep the roots planted during felling

1. Bake two closed stock halves once from the fitted source. Choose a cut above the buried flare and
   below the first graft. Preserve bark UVs and normals. Cap both contours with matching footprints,
   opposite normals, planar UVs and non-emissive end grain. Check the section height and area on
   both halves. Fit a simple stump collider around the trunk.
2. At the final blow hide the intact tree. Keep the lower half at the stock's exact planted
   transform, including pivot offset, rotation and scale. Rotate the upper stock and crown together
   about the cut rim on the falling side. Let the cut end clear the rim and settle on the ground.
   Keep only the stump collision during the fall.
3. Check multiple orientations in motion. Watch the root tips at release, the exposed caps, the
   landing and the transition back to the intact tree. Remove temporary parts when the motion ends
   or is interrupted. In multiplayer a late arrival should see the stump without replaying the fall.

## Diagnose the specimen

| Seen on a great tree                                                                | Go to                                                                                                                                      |
| ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| One climbs its roots, then walks through the trunk, or falls through a limb         | [Its body is whole](references/giant-in-engine.md#one-climbs-the-roots-and-passes-through-the-trunk)                                       |
| One is held between its roots or in a fork                                          | [No way in without a way out](references/giant-in-engine.md#no-way-in-without-a-way-out)                                                   |
| Its leaves run, a wave goes through the crown, the foliage is blurred when it moves | [Its wind beside its neighbors](references/giant-in-engine.md#its-crown-rolls-in-waves-its-leaves-run-the-foliage-smears)                  |
| Its crown is bare from afar, or lines of sky run along its cuts                     | [Leaves](references/giant-in-engine.md#keep-the-leaves-at-a-distance), [cuts](references/giant-in-engine.md#close-the-cuts-between-pieces) |

- Before judging soft bark, move the persistent level viewport to the capture pose, invalidate it
  and let streaming settle there. A temporary capture camera can leave the streaming view far from
  the tree. Use `ListTextures -CSV` to compare current and maximum sizes of the color, normal and
  mask textures at the shot. Inspect the playing camera before changing material cost or streaming
  policy. Leave the normal streaming budget in place.
- At player height, inspect the stock alone and in the assembly from 2 m. Check UV seams,
  orientation, material slots, normal maps, channel packing and bark detail. For mineral inlays
  compare front and back before allowing random yaw. Hold the same side for each variant and inspect
  the mask, emissive surface and light on nearby objects separately.
- At the discovery distance, keep camera, focal length, daylight, exposure, seed and streaming state
  fixed. Watch twig continuity against sky, crown outline, ground contact and transitions as the
  viewer moves.
- If bark speckles or branches break up only in the assembled plant, compare **parent export** shape
  preservation `Voxelize` and `None` with Nanite enabled. In UE 5.8.4 the assembly can override
  child Nanite shape preservation. Rebuild the parent and verify the applied setting before judging.
  A stock-only edit may have no effect. Check bark coverage and twig continuity at the nearest and
  farthest distance that matters. Thin tips can fragment in either mode. On one bare crown in UE
  5.9, `None` drew cleaner lines at 60 m and lost more twigs than `Voxelize` at 190 m.
- Last, check collision, the plant tilted or removed, and its frame cost. Report what was not
  checked.
