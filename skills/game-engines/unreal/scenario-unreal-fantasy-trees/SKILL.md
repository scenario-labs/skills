---
name: scenario-unreal-fantasy-trees
description: "Use when a fantasy tree in Unreal Engine needs sculpted roots, a trunk or a silhouette beyond native Procedural Vegetation Editor (PVE) growth, or when diagnosing branch grafts, bark seams or Nanite breakup in a hybrid tree. Excludes forest distribution and routine foliage placement."
license: MIT
---

# Sculpted trees with procedural crowns

Start with native PVE growth. Use this extension only when the design needs forms that native growth
cannot achieve. PVE still assembles and exports the plant. Sculpted parts preserve distinctive
contours, but each graft needs a fit check and a rigid crown limits independent wind motion.

Keep the trunk's sculptural detail and let individual shoots control the silhouette. Deliver a stock
mesh, a reproducible socket list, a crown mesh and one assembled test plant. Record the engine
version and save the graph. Use the project's own import and export route. The bundled script
generates ordinary OBJ geometry offline. It needs no Unreal installation or asset service.

## Establish a shared frame

1. Decide the tree's scale, silhouette, root exposure, pedestrian clearance and wind response. A
   gnarled bole can end in several irregular, tapering primary limbs. Reserve thin forks for the
   generator. Preserve intentional broken stubs. Start from an existing mesh when available.
   External generation needs its own authorization. A generated mesh gives the mass, never the near
   surface: [refine it](references/generated-stock.md) before fitting sockets. A tree of 25 m or
   more has its own [engine rules](references/giant-in-engine.md).
2. Fit the stock once in centimeters, +Z up. Set the origin where the trunk center meets the
   planting plane, allowing enough root below grade to anchor it. Apply transforms before measuring.
   Save this fitted shape, its source, orientation and transform. An OBJ carries no reliable units
   or up-axis metadata. Import both parts with the same axis conventions, pivot and scale. Do not
   recenter their bounds separately.
3. Place each socket just inside the wood. Follow the outgoing tangent and match the collar to the
   local thickness. Check the first ring in two views. A center can lie inside the mesh even when
   its collar protrudes. Leave openings between branches so the tree reads against sky or fog.

## Grow the crown

From this skill folder, copy [the example](assets/branch-pair.json) to `sockets.json` and substitute
measurements for the new stock. Run [crown.py](scripts/crown.py) with Python 3.9 or newer. Use a
fresh output name each time.

```sh
python scripts/crown.py assets/branch-pair.json example.obj
python scripts/check_collars.py sockets.json fitted-triangles.obj
python scripts/crown.py sockets.json crown.obj --stock fitted-triangles.obj --bark-uv
```

The first command produces two shoots with 4,040 triangles in total. The last two commands require
your own closed, triangulated stock mesh and the fitted sockets.

- The top-level `seed` selects the family. Each socket has a distinct `seed`. Both are unsigned
  32-bit integers. Keep them stable when adding shoots or comparing materials.
- `base_cm` is the XYZ center in the fitted frame. `axis` is an outward direction with nonzero
  length. `radius_cm` is the nominal starting radius. Allow space for a flared collar, up to 1.24
  times that radius.
- `length_cm` measures the main curved segment before its continuation. The script expects at least
  seven radii. `orders` controls recursive forks from 1 to 5. Start low, inspect projected thickness
  and the printed triangle count, then increase only where the silhouette needs it.
- `--stock` checks both directions of an X ray through each **adjusted** center in a closed
  triangular OBJ. Open bark, intersecting shells and tangencies can make parity ambiguous. A ray
  along a flat face can miss contact.
- The output has one group per seed. Import groups as a single mesh. Optional `--vertex-colour` adds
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
   Check the lit and shaded sides for visible transitions. Keep tint on a material instance so
   adjustments need no new geometry.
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
only the standard library. Keep them together. The checker regenerates the first cap of each shoot
and tests its actual triangles against the fitted stock. A hollow can enter a cap even when its
center and rim vertices are all in wood.

1. Inspect the listed socket seeds in section. `outside_or_ambiguous` flags a center check failure.
   `cap_contact` flags any cap touching or crossing the bark. The command exits with code 1 if
   either list has entries.
2. Fit only the buried ring. Optional `collar_scale` is a positive factor about `base_cm` (default
   1). Then `collar_offset_cm` translates the ring in stock XYZ (default `[0, 0, 0]`). Start with a
   small shift into thicker wood. Preserve the flare where possible. Neither setting moves the next
   ring or changes later forks.
3. Rerun until both lists are empty. Inspect the exit for pinching, folded sides or a visible gap.
   Large offsets can carry the cap past the next ring. This check covers the first cap of each
   socket only, assumes a closed stock and does not weld the meshes.

## Assemble in PVE

For a rigid tree, grow a very short upright carrier and route it through Mesh Builder and Bone
Reduction. Chain two Foliage Distributors along its output into Export. Connect a separate
single-entry Foliage Palette to each distributor's foliage input. Put the stock in one and the crown
in the other. The palettes carry whole meshes. A native graft node expects plant structures.

Use matching parametric placement, one instance each near the base of the first generation, unit
scale, constant ramps and no independent random rotations. Verify the two exported transforms and
their attachment to the same low bone. A duplicate part or an offset pivot can mimic bad geometry.
Check that the carrier stays hidden and the root remains planted. Export one skeletal plant with a
Nanite assembly when supported. A rigid two-part attachment gives no independent twig wind. For a
flexible tree, test deformation and shared weights at the forks before relying on wind.

## Seat the roots and light the tree

- Inspect the lower mesh in its final assembly transform. Find **local** outward tips in three
  dimensions. Short roots often end above longer ones on the same bearing. Sample ground height
  under the entire rotated footprint. For a conservative fit, place the pivot below the lowest
  sample by the highest exposed tip's height relative to the pivot plus a small margin. Reject a
  slope if this hides the flare. Inspect from ground level on several sides.
- Keep the mineral mask fixed. Inside it, move a lighter core through a darker pigment using
  overlapping waves of different speeds and a slower bend. Drive color and emission together. Use a
  continuous coordinate across UV seams. Compare frames at fixed exposure. Different stretches
  should brighten and dim at the same time while the wood stays still.
- Check daylight and dusk. If nearby ground stays dark, try a short-range shadowless light near the
  bright side. A small shared pulse can use game time in both the material and the light. Update
  only the active light near the viewer. Fade with distance and remove it on felling. Check for
  leaks, overlapping ranges and abrupt transitions. Measure cost before increasing density.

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

- Before judging soft bark, move the persistent level viewport to the exact capture pose, invalidate
  it and let streaming settle there. A temporary capture camera can leave the streaming view far
  from the tree. Use `ListTextures -CSV` to compare current and maximum sizes of the color, normal
  and mask textures at the time of the shot. Repeat for the reference plant. Inspect the playing
  camera before changing material cost or streaming policy. Leave the normal streaming budget in
  place.
- At player height, inspect the stock alone and in the assembly from about 2 m. Check UV seams,
  orientation, material slots, normal maps, channel packing and bark detail. For mineral inlays
  compare front and back before allowing random yaw. Hold the same side for each variant and inspect
  the mask, emissive surface and light on nearby objects separately.
- At the intended discovery distance, keep camera, focal length, daylight, exposure, seed and
  streaming state fixed. Watch twig continuity against sky, crown outline, ground contact and
  transitions as the viewer moves. Capture the settings with each comparison.
- If bark speckles or branches break up only in the assembled plant, compare **parent export** shape
  preservation `Voxelize` and `None` with Nanite enabled in both cases. In UE 5.8.4 the assembly can
  override child Nanite shape preservation. Rebuild the parent and verify the applied setting before
  judging the images. A stock-only edit may have no effect. Check both solid bark coverage and twig
  continuity. Thin tips can still fragment in either mode.
- Before distribution verify collision, wind, the whole plant under tilt or removal when applicable,
  and actual frame cost. Report any unchecked behavior. Keep the prototype isolated until the visual
  issues are resolved.
