# Refine a generated stock

Read this when the stock comes from an image-to-3D model. Such a mesh gives a convincing mass and
silhouette. It is not a finished surface: the bark reads as stripes or clay at arm's length, the
roots end in midair and hidden shells waste triangles. Everything below ran offline on two stocks of
45 m from two different makers, with limbs checked no closer than 6 m. What the engine then asks
(leaves far away, cuts between pieces, collision) is in [the engine rules](giant-in-engine.md).

## Judge the raw mesh for what it can give

Accept or refuse a raw stock on two points only: the silhouette from 200 m and 60 m, and whether the
mesh can be worked. Expect to rebuild the near surface in every case. Measure before starting:

- open edges and closed rims, faces turned against their neighbors, edges shared by three faces
- the share of the surface that is buried and never seen
- how many shells carry the roots, since one continuous skin is easier to work than hundreds
- the share of bark faces with no UV area, and how many meters each texture tile covers

The last line is a trap. One stock had no UV area on 17 % of the root faces that carried bark. The
other stretched its tile from 1 to 8 m. Both looked right at 60 m and failed at 2 m. Take the mass
from the maker and never its surface.

## Make one planted skin

1. Close the open rims, then take a voxel union. A step of 7 cm suited a 45 m tree and 3 cm its
   limbs. Buried shells disappear. Drop any part attached to nothing.
2. The union flattens the flutes of the trunk, and the far view depends on them. Measure how far
   each point lies below its smoothed surroundings, deepen that and darken it in the material.
3. Sink the stock until the flare meets the ground. Find root tips as local low points. Continue
   each as a forking, half-buried root that dives. Do this before judging any near view.

## Grow the grain and the bark

1. Grow the grain from flow. Solve a Poisson problem on the skin with an even source everywhere and
   a sink at the foot. The gradient follows trunk, limbs and roots, and bends around holes as grain
   bends around a knot.
2. Lay the bark in two overlapping sets of patches about 1 m wide. Unroll each patch along the grain
   at true size. Hide each set where its own patches meet. This removes the seams and the repeat of
   the tile. On trunk and roots a square meter covered 0.77 to 1.09 on the chart (5th to 95th
   percentile) with 0.16 % folded. Thin twigs stretch more. A small notch can show where seams of
   both sets cross.
3. Build the relief in scales: flutes, then ridges, strands and fibers. A noise drawn out along the
   grain, whose sign changes make the furrows, reads as fibrous bark. Rounded cells alone look like
   dripping wax.
4. Reduce the relief in narrow folds and on limbs. Bare wood let in by 6 cm crumpled thin limbs.
5. Refine by splitting long edges from both sides at once, so that density falls away from the reach
   of the viewer without a T-junction. Average the displacement once over the neighbors, or the
   furrows get saw teeth. About 2 cm between points under 3 m held at a viewing distance of 2 m.

## Keep the materials of a tree distinct

A single bark over the whole tree is what makes it look molded. Give each matter its own mask, color
and relief or wear: living bark, bare dead wood set below the bark, end grain at breaks, the damp
hollow, a wet line on the roots, wood worn at hand height, moss, lichen, foliage. Decide which ones
must read from 60 m (bare wood, dead limbs, moss, crown) and which only from near (end grain,
lichen, the wet line). One vertex color rarely holds all the masks. Plan spare UV channels.

## Cut, graft and count

- Cut the tree into pieces along whole bark plates, so that the cut runs in a furrow. Share the
  points and normals of the uncut skin on both sides of each cut, then verify that every border
  point has its match.
- Find sockets from the skin. Slice each limb by distance from its base. Each ring gives a center, a
  direction and a thickness. This found 118 sockets where reading the shells of the stock found 83.
  Rerun `check_collars.py`. Shrinking a failing collar to 0.62 cleared the few that failed.
- Press each shoot flat (height times 0.45, drooping rim) and leave gaps between the sprays. The
  crown then forms layers with sky between them instead of a ball.
- Compare two routes before choosing: real triangles everywhere (9.8 million for one tree) or the
  coarse skin of 1.7 million with the same relief as a displacement map. The second takes about a
  sixth of the disk space. It loses the deepest furrows and their shadows.
- A new seed changes bark, drawn roots, patches and crown. It does not change the outline. A grove
  needs several bodies, each turned and given its own crown.

## Prove the coverage

One flattering patch proves nothing. Render at 200, 60, 6 and 2 m, then at about ten places drawn at
random over the reachable surface and any stair or walkway. Report the faults that remain.
