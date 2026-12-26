# P13. The dry foot of a face

A mouth is rare and requested explicitly. A walker leaving a trail should reach the foot of the rock
without crossing a cliff or wading through a stream. The approach is a measured line of sight across
open ground, with no new road or interior implied.

## Ask for a site

Give the host block of resistant rock, the possible ways in order-independent form, the reason for
an opening in this rock, its size (small, medium, large), a translated caption, the shortest,
preferred and longest detour in meters, a minimum rise and a maximum probe distance into the rock.
Use one stable id per request and process in id order.

```json
{
  "id": "notch",
  "block": "cap",
  "ways": ["trail"],
  "reason": "Recess in the weaker bed beneath a resistant cap.",
  "size": "small",
  "label": { "en": "Cave", "fr": "Grotte" },
  "detour_m": [20, 64, 88],
  "rise_m": 10,
  "back_m": 20
}
```

## Solve on the surface

1. Use the same height field, smoothed ways, blocks and water masks as the map. At a 4 m cell, then
   again at 2 m for the approach, remove sea, off-map, nonpositive ground, pools, fresh water and
   stream corridors (width plus 4 m, at least two cells). Keep one additional cell off water and
   borders. Also exclude towns, mapped faces and open fissures.
2. Scan dry cells outside the host block within two cells of the face or the host. Test the eight
   principal directions into rock. The first stride stays open at path grade or less. Two strides
   into the rock the rise from the threshold must be at least one stride, using diagonal length
   where applicable. Every sample from the second through the last must remain on the face or host,
   ending on the host with the required rise within the probe distance. A narrow scarp can fall
   between cell centers, so a host rising sharply is evidence even if the painted stripe has no
   samples.
3. Keep the minimum detour clear of other marked sites, previously placed mouths and the named ways.
   Sample the ways at most one cell apart, retaining approaches in the distance range and within 60
   degrees of the outward direction. For distance d, preferred distance p and outward angle a,
   minimize `abs(d-p) + p*(1-cos(a))`. Tie-break by higher rise, then position, bearing, way id and
   way point.
4. In order, test the straight approach on both 4 and 2 m grids, each with its own water and border
   masks. Every cell crossed must be clear. Step no more than half a cell, reject corner cuts, and
   check neighboring cell height differences divided by distance against the path grade. Choose the
   first passing candidate. Refuse when no safe site exists. Recompute to check each recorded result
   after input changes.
5. Export the id, kind `cave`, block, position in meters east and north, size, reason, caption,
   bearing clockwise from north, two-way direction, rise, way id, approach point, distance and worst
   grade. Show an arch at the site, reserving room for a caption away from names. Never infer a
   one-way passage from the grade. Check final access again after the engine has dressed the ground.

## Portable proof

Take a rectangle 160 by 120 m starting at the origin. A flat shelf at 5 m rises to the cap at 20 m
from easting 96 m onward. A straight trail runs at easting 26 m from northing 34 to 86 m. With the
example request and a grade cap of 0.7, the opening faces west (270 degrees), 64 m from the trail,
with a 15 m rise. The same inputs must give the same coordinates. An intervening wet stripe one fine
cell wide at easting 65 m must block the request even when invisible in the coarse model. A flat
shelf with no rise must fail as well.
