# Ways, stairs and slopes a body really walks

How one passes through a building: levels on a slope, stairs, landings, the walk that proves them.
The width a way needs is the [profile](profile.md)'s; which ways a place has is
scenario-unreal-sites'.

**Status.** Stairs, lanes and the stride were measured in the engine on isolated flights and halls
at 30, 60 and 120 Hz; whole routes were walked in Unreal Engine 5.9 in a village, a mine's
galleries, a church and a stable yard. The figures are those of a body of 34 cm radius at 10 m/s:
work them out again for another.

## The rules in short

- **Widths are not floors.** Ask each stair for the width of floor at its two doors, in centimeters,
  on the boxes the engine will lay. Two stairs of one tower ended 73 and 112 cm short of the floor
  they serve; a third, whose well had turned one corner too many, had 0 of 104 cm before its high
  door.
- **A door's free width is read between its collision boxes, never on its drawing.** One showed 104
  cm to the eye and left 63 between its boxes, for a body 68 wide: the wall's collision was cut in
  planks of one width, each kept whole when its middle lay outside the opening. Split the planks at
  every jamb, sill, spring and crown.
- A missing tread leaves a step the body can climb, or a barrier that says so.
- A top landing begins beyond the outermost projection under it; the bottom keeps a full stride plus
  the body's radius free.
- Two floors at one point of the plan are tested each in its own band of height.
- A tread's collision stops at the back of the arch under it: boxes drawn down to the ground shut 53
  arches.
- **Refit the collision with every change** of a support, a pane or an opening; keep true passages
  open. A walk made before the change proves nothing.
- Every landing and every solid board has a box. Paving over a void with none is a fall.

## Move a bend off the head of a flight

An oblique return narrows an otherwise clear landing. At the inside corner the perpendicular offset
to a diagonal route can fall outside the deck while the center passes. Lay the two transition turns
on separate level flags before the top nosing and beyond the toe. Keep the stair straight along the
span. Check the full swept lanes through both turns and the trunk envelope against the outside
moldings. A railing that clears the deck center can still clip the tree above the bank. In a tested
4.4 m crossing an offset of 1.88 m on the high landing kept three tracks open, the outer two 1.12 m
from the center. Test the approach in the loaded world as well as the isolated stair.

Also test a stride beyond the toe. In a short return a wall half a meter beyond the first riser
cleared all three track endpoints. At 30 Hz a descending runner advanced 25 percent less on the last
tick in every lane. Reserve one full stride plus the capsule radius past the end, put a level flag
there and repeat at 30, 60 and 120 Hz. At 10 m/s the 30 Hz stride is 0.334 m. Test the volume 0.34 m
beyond the toe for a 0.34 m radius body.

## Building across a slope

Take long and cross sections through the measured ground at walls, piers, doorways and landings.
Record terrain, bearing, finished floor and clear soffit separately at every change. Step the
foundations along the rock. Use the downhill depth for inhabited undercrofts, cisterns or a second
street. Tie retaining walls into returns, show drainage and leave some slope exposed. Support each
level independently where a collapse interrupts the frame. Never bridge a valley with a solid plinth
simply to obtain a flat footprint.

Connect both street doors to real floors. Draw public and service circulation separately, with a
place to transfer a load before steps. For stacked routes, query the intended floor within a height
band at each step. A top-down first hit would put the lower room on the roof. Test both ways,
including headroom, turns, camera, contact at the uphill door, downhill footing exposure and
collision under the upper span. Compare visibility of the destination before the turn, at the reveal
and looking back. Build a single full-height junction first and cost it before repeating it along a
district.

Test both decks at **the same horizontal stations** on stacked routes. At a crossing probe the
carried street and the passage beneath it in separate narrow vertical intervals. Run the full
headroom box over the lower path. A projection of the two decks hides a blocked vault. A centerline
sweep can pass with a pier shoulder in an outside lane. Probe each lane at the turn and sample the
actual stair noses against the walk plane.

Treat a living tree as three different clearances. Keep a working space at the roots, a cylinder
around the trunk and a view beneath the crown. Inspect the approach to every raised door at eye
height after loading the actual tree. A movement sweep can miss nonblocking foliage that obscures
the entire opening. In a tested three-story arcade a tree outside the ground-floor aisle reached
into the middle landing. Bring the door around the side, recess the edge of the deck and carry that
edge on short beams seated over the crowns of transverse arches. A new parallel arch can leave both
its springers hanging in the aisle. Leave only seated springers beside the tree. Repeat the views
both along the changed approach and through the door.

## The collision of a stone stair

On a long stone stair, leave the chipped nosings visible. Supply a separate complex collision mesh
on the same static mesh asset. Exclude every tread triangle from it and insert a closed shallow
sloping slab, including both sides and a soffit. Preserve the true rails, decks, abutments and
vaults. A solid wedge down to ground seals the cross street. Measure the profile under a resting
capsule. With a 34 cm radius on a 26 degree slope the rounded base plus floor clearance raises the
sole about 6 cm above the plane. Advancing the plane by 0.2 going centered the sole near the visible
tread midpoint in the tested garden. Recalculate for other scales. Extend the toe to measured soil
only at a ground entry. Check all landing overlaps.

Evaluate the riser count exactly as the generator does. In one hall, dividing 5.25 by .175 produced
30.000000000000004. The generator took the ceiling. A deck set out for thirty goings projected a
whole tread over the walk mesh. All three capsule tracks passed yet the moving sole missed the tread
by up to 15.6 cm. Use the actual count and returned head coordinate for the deck and the motion
test. Confirm the underside and leading edge of the boards in section. Then walk it uphill and
downhill on all three lanes.

## The walk

The route is written once in the plan's frame and turned to where the building stands. It is played
twice.

- **With no engine first.** A body of the rules' size walks the shell's own triangles and the
  furniture the rule laid. Each point taken is printed with the floor the body stands on.
- **Then in the game itself, not in the editor.** The game's own character is driven by movement
  input from point to point. Its capsule meets the shell's triangles as a player's does, on the
  engine's `Pawn` collision preset ([`sources.md`](sources.md)).
- **The driver is the game's own code.** A small part of the game reads the route from a file named
  on its command line, one point a line. On every tick it calls the pawn's `AddMovementInput` toward
  the next point, as a held key does, and the character's own movement does the rest. No script sets
  the body's place along the way.
- **The run is a game process**: the editor's binary started on the project and its map with
  `-game`, or a packaged build ([`sources.md`](sources.md)). A play-in-editor session reaches the
  same pawn too: an editor script starts it and calls `add_movement_input` on every tick. One house
  was walked so in 5.9.0 on macOS, under `-nullrhi`.
- **No ray is cast along the way.** One line trace down, on the `WorldStatic` channel, sets the body
  on the floor at the start.
- **A point is taken within 65 cm in plan and on its own floor.** The run writes the height of the
  feet at each point, the capsule's place less its half height, and holds it to the plan's floor
  under the body: 60 cm told one floor from another on one walk. The first walks took a point within
  1.8 m at any height, and a wrong floor could pass.
- **A point is written well over 65 cm beyond the place to pass**, along the way walked: the body
  turns before it reaches a point. A stair is taken from a point in line with it, toward one far
  past its head.
- **A jump is a stop.** A body with no headway stops there, and the run says where. A driver that
  jumps or steps aside to see the rest of the route counts each one as a stop.

## Measure the movement

Trace the actual mesh on the stair center and two side lanes from ground to landing, across the
gallery and down, then in reverse. Compare every floor hit with the riser schedule and use the
game's step, radius and height. Test the clearance box above each tread against all overlapping
parts. Check rail ends, headroom and the turn separately. Keep the designated encounter and
interaction spaces clear. Inspect actual collision, camera and AI in the engine before declaring a
route playable.

Use a character of the game on the saved mesh, by script. Compare steady horizontal travel with a
smooth grade at the same rise. Two 65-step flights passed terrain checks and still stalled
repeatedly at 30 Hz. Corrected collision held full pace at 30, 60 and 120 Hz on all three lanes in
both directions. Record acceleration, movement mode, progress and CPU time per movement tick.
Require no lost input, airborne frames or dips over 5% on clear lanes. For continuous turns compare
each tick with the acceleration available from rest. Keep the narrowest post boundary as its own
test. Check the sole against tread heights including the projecting upper landing within a half
shoe. This geometric estimate cannot establish animated foot contact. Verify the pictured motion and
rendered frame times independently.

Take the return across the deck before descending and record the full turn. In one film the arm
cleared every center ray. For several frames after a turn the camera still looked across the stair
lip and lost the feet. Inspect alternate strides before and after the lip. Measure speed on a fixed
interval of the built flight, leaving acceleration on the landing to its own test.
