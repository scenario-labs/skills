# Joinery: doors, windows and their light, stairs, stalls, cloth, signs

What a hand touches and an eye reads at 1.5 m. It works over the carpenter's stock of
[timber.md](timber.md): the same hewn wood, the same eight numbers of wear, the same ropes.

**Status.** Doors, gates, half doors, stairs, rails, ladders, stalls, mangers, racks, benches and
litter are made and checked offline. Doors, windows and shutters were seen in the engine on two
whole houses, their panes too evenly dusty and opaque. Cloth and signs are written, never looked at.
Stairs were walked in the engine since, in a town. **Awaited**: stalls, cloth and signs there. Panes
that let light in (3, way 1): once, offline, by one tester. **Never built**: the stair to an attic
(4).

## 1. Rules, each with its reason

1. **Build it true, then let it fail.** A leaf is made shut and square, then dropped on its hinge,
   hung from one, laid down; its pintles stay in the jamb. Every state (sound, tired, broken,
   fallen, burned) is the same wood, and a broken door still tells how it was made.
2. **A door is as wide as it is walked**: the widest body that passes, measured on the boxes with
   leaf and bar counted, against the profile's `way`. One project held 2.4 m for a double door and
   1.1 for a single or a wicket. Less, and the plan says why (barred, boarded, half shut), or it is
   a fault. A leaf hung on hinges is made to 1.22 m; wider, it is two.
3. **A drawing is one of three a size**, board widths come from a list: the second building finds
   its boards in the library. What differs from door to door is wear, in the instance.
4. **Boards lap** by 1 cm behind, so an old door shows its joints and not the sky; a strip covers
   the joint of two leaves.
5. **Iron weeps**: each nail stains the board under it. The tears are written in the board's
   vertices.
6. **A missing tread is seen, never fallen through.** Two risers of 19.5 cm make 39 cm: a man
   strides, a game character stumbles. Its collision box stays.
7. **Wear lies where use was**: treads hollow in the middle and more at the foot, rims and caps
   gnawed in bites, rails and grips dark from hands.
8. **Cloth finds its own folds**: points held by threads fall until they rest. Tears are cut before
   the fall, so each strip hangs by itself. Then give it a thickness and closed edges: no two-sided
   matter needed.
9. **The wind's weight is a vertex channel**, 0 where the cloth is held, 1 at the free end, counted
   along the cloth.
10. **A sign is a field of distances**: a drawing of a few lines carved with one rounded edge on
    both faces. One function a trade; it must read at 20 m.
11. **A ladder is furniture** unless the game can climb. A way up is a flight.
12. Fit doors and windows in one frame, as if every wall looked the same way, then carry them to
    their wall.

## 2. What a plan says, and how the plain ones are made

| Thing               | Fields                                                                                                                                                                                                            |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Door                | place of the leaf's outer face, width, spring and head; make (ledged, gate, half), leaves, degrees open for each, in or out, wicket, bar (up, leaning, lying), boards nailed over, a state a leaf, why it is shut |
| Window              | place and sill, width, face of the wall, panes lost, shutters solid or louvered and how far each is swung                                                                                                         |
| Flight, rail        | start, way, rise, width; treads missing; rail sides and infill; bays gone                                                                                                                                         |
| Stall, manger, rack | the wall, the way out of it, length, hay 0 to 1                                                                                                                                                                   |
| Sail, net, cover    | kind, torn 0 to 1, what lies under it                                                                                                                                                                             |

Each also says how much rain its place gets, 0 to 1.

(usual) **Ledged door**: three to five boards of 2.5 to 3.5 cm, two or three ledges of 12 by 3
across the back, a slanting brace that rises from the hinge side, two strap hinges a half to three
quarters of the width, a ring or a wooden latch, a gap of 5 to 10 mm all round, a sill one steps
over. **Frame**: two posts and a head of 10 to 15 cm, rebated 1.5, standing 1 to 2 cm proud of the
daub or casing the logs' ends. **Shutter**: the same leaf, thinner. **Window**: a frame of 5 to 7
cm, a mullion past 0.7 m of width, panes of 10 to 20 cm in lead or wooden bars; set in the outer
third of the wall, so that a reveal is seen inside.

## 3. What fills a window, and the light it lets in

**First what the place had** (the sheet's `openings`): nothing but a shutter; skin, oiled cloth or
paper, thin horn: "flattened animal horn" and paper served before glass, which became common in
ordinary English houses only in the early 17th century (page). Old glass was small pieces: crown
glass was cut from the edge of a blown disc, thicker and duller toward its middle, set in lead
(page). A clear single sheet is a modern window.

**An opaque pane is dark inside.** Two houses had panes as opaque bodies with a glow: no light came
in by them, and each room was lit by its doors and its broken panes. Three ways, the first two never
in the engine; the first worked once offline, bars drawn on the floor, the room 5.3 stops under the
day outside:

1. **The pane is a mesh of its own that casts no shadow and stands out of the light's scene** (its
   shadow off, out of the ray tracing scene and of the distance fields), thin and see-through,
   Nanite off; lead and bars are another mesh, solid, that do cast. Sun and sky then come in by the
   true opening, bars drawn on the floor. Give the glass a rough, slightly green, slightly uneven
   face that mirrors the sky: each pane leans its own way by up to a degree, and each window draws
   its own: two side by side mirrored one mottled picture.
2. **Skin, paper, oiled cloth**: the same, the sheet itself bright by the light behind it (two-sided
   foliage or a small glow that follows the sky, never above it), and a weak wide light inside the
   opening whose source is that sheet. No sun patch on the floor: it scatters.
3. Colored or leaded windows with a beam of their own: page `glass` of scenario-unreal-stone, laid
   in the engine for a church. Too dear for a cottage.

Prove it with one room: door shut, noon, the pane there and taken away. Inside, the floor under the
window keeps between a half and nine tenths of its light. The window must be solid to a body: one
box over the opening. At dusk seen from outside: a pane glows only if a named lamp or fire stands in
that room, brighter low and near it, dark in the corners. Do not paint a light on a window of an
empty house.

## 4. Stairs

A plain flight is laid with 19 to 20 cm risers here; hold it to the project's own body. Landings,
headroom, collision and the walk: page `ways-stairs` of scenario-unreal-buildings.

**To an attic** `[not yet built]`:

- **Say who goes there.** Never: a hatch of 0.7 m and a ladder drawn up, and the attic counts as not
  entered. Sometimes: a steep flight of 45 to 60 degrees with treads 12 to 18 cm deep (usual) if the
  profile's body climbs it. A room one lives in: a true flight.
- **Its well** is as long as the headroom asks: treads = (headroom + floor thickness) / riser,
  rounded up, times the going. 2.0 + 0.22 m at 19 by 24 cm: 12 treads, 2.9 m of floor lost. This is
  why a small house has a ladder.
- **It rises along the ridge**, not across: its head must arrive where one stands under the slope
  ([first-house.md](first-house.md), 3). Against an outer wall it arrives in the eave. Across the
  house only under a collar set high enough.
- It takes its place beside the stack or over the lower flight. Between two joists or trimmed: a cut
  joist lands on a trimmer; **a tie beam, a truss or a purlin is never cut**: move the well to the
  bay between two trusses. A tie at the attic's floor level is stepped over; one at knee height
  closes the attic as a way.
- At a turn, **winders**: three treads for a right angle, the middle one a kite (page); each at
  least 24 cm deep on the walked line, 0.3 m from the inner post, and one box a tread.
- The attic then needs day of its own: a window in the gable, or a dormer whose cheeks cut the cover
  and the rafters. A blind dormer is not one.
- Rail round the well on three sides, a door or a hatch at the foot where it is cold.
