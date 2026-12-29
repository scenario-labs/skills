# Stand a giant broadleaf tree in Unreal

Read this once a [refined stock](generated-stock.md) must become a tree of 25 to 30 m in the engine.
Everything below was seen in UE 5.9 on one oak of 27.5 m (trunk about 3.5 m, root skirt 15 m wide),
from 2 m to 800 m, by day only. Wind and several giants at once were not tested.

## Make a broadleaf from any good bole

A generated bole can be excellent while its limbs belong to another species. Keep the bole and the
roots. Cut the stock where the crown starts and grow the limbs from numbers.

1. Write each bough as bearing, height, radius, reach and rise. Walk it in short steps with an elbow
   every 1 to 3 m. Low boughs leave near level, droop, then turn up. Upper boughs rise at 45 to 65
   degrees and carry the dome. A leader that continues to the top with short side limbs reads as a
   conifer. Let it dissolve into boughs at about half the height.
2. Tear one bough off as a stub with a splintered, hollow end. Leave one dead.
3. Place clouds of leaf points round the outer half of the boughs. Grow branches toward them by
   space colonization, so branches never cross and sky stays between the clouds. Set thickness by
   the pipe law and cap it by the bearing branch.
4. Put everything thicker than two voxels in the same voxel union as the bole. Smooth the crease
   where a limb leaves its bearer. Leave thinner wood as plain tubes that start inside the parent.

## Take relief, color and normals from one bark

Use the same tiling bark for color, normal map and geometric relief, with its height map as the
relief. A furrow is then dark where it is deep. A tile of 1.2 m gave ridges of about 10 cm, right
for an ancient oak. 4.6 cm of relief on the trunk and 3 cm on the roots held at 2 m.

## Prefer triangles to displacement near the viewer

|                               | Triangles                             | Displaced skin                                                                |
| ----------------------------- | ------------------------------------- | ----------------------------------------------------------------------------- |
| Triangles, one tree           | 4.4 M (2 cm between points under 3 m) | 1.5 M                                                                         |
| Engine's estimate, compressed | 99 MB                                 | 51 MB                                                                         |
| 20 m                          | holds                                 | holds                                                                         |
| 2 m                           | holds                                 | **fails**: the texture smears down every displaced side, lichen becomes coral |
| GPU, full turn at 20 m, 1080p | +0.1 ms                               | +0.2 ms                                                                       |

A height map pushed along the normal has no texels for the walls it creates. Displacement remains an
option for a giant that nobody can approach.

## Keep the leaves at a distance

Build about seven leafy branch ends once (a small `crown.py` shoot with copies of the leaf part of
the neighboring trees), then instance them. 1,885 instances with 22,000 sprays needed 4 MB of
meshes.

A static mesh of small leaves with Nanite shape preservation `None` is full at 60 m and **bare at
200 m**, while its branches remain. Trees exported by PVE beside it stay full because their export
says `Voxelize`. Set `Voxelize` on the leafy meshes and give **every** material on them the
`used_with_voxels` flag. Without the flag they render gray in a game build. Check at 200, 400 and
800 m next to an ordinary tree.

## Close the cuts between pieces

Nanite simplifies each piece alone. Borders that match exactly in the source draw apart by about a
pixel from 200 m, and bright sky shows as dotted lines along the cuts. Put one closed, coarse skin
(140,000 triangles) 5 cm under the bark, wearing the same material, with no shadow and no distance
field. Limit its depth to 30 % of the local thickness so it never leaves a thin root.

## Collision, ground and streaming

- Give the bark no collision. Use one hidden smooth body of 60,000 triangles made by inflating the
  skin 20 cm, taking its voxel union and deflating it, so gaps narrower than a person are closed.
- Plant the pivot below the lowest ground sampled under the footprint, by the height of the highest
  exposed root tip above the pivot plus a small margin. On this oak about 12 cm was enough.
- On a partitioned map load the landscape before tracing the ground, and exclude the giant from
  spatial streaming, or a landmark disappears at the range of a pebble.
- UVs that run over many tiles need full precision. A half float at 34 tiles is 3 % of a tile off.
