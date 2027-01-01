# Machines, trestles and cribs of wood

Working gear, and what carries a load over a gap. Members and joints: [timber.md](timber.md),
[joints.md](joints.md).

**Status.** In the engine (5.9), on two sites: a water mill's wheels, gears, saw and trough on
trestles, a ship on log cribs, walked; cart wheels and casks (5). Offline alone: a winding drum with
its head frame and rope, a log bridge of 65 m on two cribs. Section 3 is written from sources
([sources.md](sources.md)) and one trough; figures marked (usual) have no page.

## 1. Any mechanism: the force path first

- **Draw the force path on the side elevation.** Follow each suspended load through its attachments,
  drum, axle, bearings and frame down to the footings. Check the back of the mechanism from the
  reverse approach.
- **Anchor the silhouette to the mechanism.** In a lifting work, draw the axle and its two bearings,
  the sweep of the drum, the hanging load and the way past it in the same frame.
- **Derive wheel axes, gauge, rails, sleepers, stops and receiving points from one centerline.** Fit
  the wheel's tread to the head of the rail. Test the flange, undercarriage and load through the
  route. For wagons using roads match paired ruts to the axle width and turn. For skids follow the
  runners. Check the bridge between two different transport systems. Where a load runs, show the
  worn bed, guides, stop and receiving curb.
- Commission fitted ornaments, cloth and tools apart from the structure. Measure mesh size, pivot,
  facing and attachment points after import, **on all three axes**: for an upright glTF piece,
  Unreal maps (x, y, z) to (x, z, y) before yaw. The projecting boss of a hub, the opening of a
  crescent and the low eave of a canopy can face different directions in their source files. Measure
  each separately and add an orientation and contact test for the fitted pieces.
- Do not assume centuries of service for a wooden machine in the open: say which parts were renewed.

## 2. Winding drums and head frames

The head frame has uprights, cross ties and raking stays on the drum's side, which resist the pull
toward the drum (usual, unsourced). Place each stay foot on a surveyed support. Give every shaft two
bearings, a bore and collars. Inspect the shaft ends from outside.

Turn the rim section through a full revolution. Measure the drum and groove root on the mesh. Add
the loaded rope radius to each. In the plane of the rope, choose the upper unit normal n whose dot
product with the center displacement equals the first pitch radius minus the second. Offset both
centers along n by their pitch radii. The connecting line must be perpendicular to both radii. Ease
the final helical turn into that plane and continue around the groove to the vertical tangent.
Rotate a three-strand lay along the path, carrying the transverse frame through bends. Seat the tail
under a shoe apart from the preceding wrap.

Test fiber vertices against the running surfaces on both flanks. In the trial, peaks compressed by
less than 2.1 mm on a 148 mm line. This is a mesh tolerance for that section. Compute tangent entry
and exit for each smaller eye around its own pin too. Joining a throat straight to the diameter cuts
through the pin before the bend. Inspect opposite oblique views, one high enough to see into the
groove. Isolate the fixed work and sweep the full envelope of the suspended assembly.

## 3. Trestles: a deck on frames

"A number of short spans supported by closely spaced frames"; each frame is a **bent** (page). For a
bridge, a flume, a loading stage, a rail over a hollow.

1. Long section of the ground under the centerline first. A bent every 3 to 6 m (usual), at the foot
   of no slope that slides, clear of the water's thread.
2. **A bent**: a sill on stones or piles, two upright posts under the load and two raking outside at
   1 in 6 to 1 in 8, a cap across their heads, two crossed boards or poles on each face. Over 6 or 7
   m high it is two stories, a sill between, no post longer than a tree (usual).
3. **Along the line**: stringers from cap to cap under each rail or wheel, butted over a cap, never
   both sides at one bent; crossed braces between bents in every other bay, or the row folds like
   cards.
4. Deck of boards square to the way, a curb, a rail where the profile walks.
5. Each bent is one drawing cut to its height by the ground: the posts lengthen, the rake holds, so
   feet stand wider as it goes higher.

Checks: every foot in the ground or on a stone; the way walked with its true width between curbs; no
brace in the headroom of a path under it. Aged: the caps rot first and the deck dips there; one bent
gone and the stringers hanging is a sight, and a hole in the way to be said.

## 4. Log cribs: a pier, an abutment, a quay

Pairs of logs laid by turns lengthwise and crosswise in a square, "similar to a log cabin's
construction", empty or "filled with a material such as rocks" (page). It takes more trees than a
trestle and needs no crane.

- Logs of 0.2 to 0.35 m, notched by a quarter of their thickness where they cross, ends 0.2 to 0.4
  past; side 2 to 4 m, a pier no higher than two or three times its side, battered a little (usual).
  Notches and rise as the logs of a wall ([walls.md](walls.md), "Logs"), but with **open gaps** half
  a log high: the stones are seen, and larger than the gap.
- A floor of logs two courses up holds the filling. In a river the upstream end is a point, faced
  with boards; stones heaped round the foot.
- In a mine a crib of short squared timber props a roof and is wedged tight to it.

- Under a house on a slope a crib goes down to the rock wherever it is; close it under the floor, or
  the drop shows through the boards. A hole of half a meter left between a crib and its bank is a
  trap: fill it with stones.

### A bridge on two cribs (made and walked offline)

65 m of floor, 3.4 wide, 40 m over the water, in single trees:

1. **Find what bears first**: a step of rock on each side. The cribs stand there, 14 and 22 m high,
   loaded with stones, cut to the rock. By the usual rule above their sides are 5 and 7.5 m at the
   least.
2. **Stacked arms**: on each crib four tiers of logs, each standing out past the one below, 11.3 m
   at the last. On the short side the bank's rock holds the longest.
3. **Each arm is held by its root**: the tiers above, the floor and a roofed hut lie on it. An arm
   that carries nothing at its tail is a lever.
4. **Single beams between the two ends**: 14.4 m in trees of 37 cm. If it is longer, add a tier,
   never a thinner beam.
5. **A slope is taken by the whole floor**: 7 m of difference are 5 m level, then one even fall of
   0.118 a meter. No stair in the middle of a bridge.

A bearing check calls every arm "past its support": the maker names the arms apart and prints how
many and how far, never widens the limit.

**Tell the others**, in `built.json` (page `unreal-runs` of scenario-unreal-buildings): `floor_m`,
the deck's top; `under_m`, the lowest beam; `foot_m`, each end's; and for each crib or bent that
stands in water a line of `piers`, its outline at the water's level. `under_m` stands over the
flood, or the beams are the first thing it takes.

Checks: each log on two others; filling that touches, none through a gap; a cantilever whose tail
carries weight. Aged: bark gone, silver above the water, black and slimed at its line, the top
course lost and stones spilt to one side.

## 5. Cart wheels and casks

Two things every eye knows, and the first it refuses: a rim made of straight planks, a barrel turned
like a bottle.

- **A wheel**: a rim of six or seven pieces **sawn on the curve**, two spokes in each, joints open
  by 2 mm; spokes shaved and dished, a turned hub with two bands, an iron tire with its nails, mud
  where it rolls and none on one that hangs in a room. Two meshes, wood and iron, where 24 pieces
  stood.
- **A cask**: staves with their belly, their ends standing past the head, heads let in, a bung and
  what ran from it, hoops of iron or split wood; one stave broken in on one of them. Let 2 mm open
  between staves and put a strip behind each joint, or dots of day show through. Two meshes.
- Its foot is wet when it stands on earth. No two of one tone side by side.
- A check that asks a wheel's lowest spoke must ask it as it turned, or whole carts are said to
  hang.
