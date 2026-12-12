# The structure (the mason and the carpenter)

The mason and the carpenter build what carries: walls, openings, floors, stairs, hearth and frame.
Everything is computed in plain Python from the plan and the look, in well under a second (the proof
building's 60,000 triangles in 0.5 s, its checks in 2 s), then handed to the engine. Nothing is a
flat card or a stretched texture.

## What they check

- Every load has a path to the ground: a joist on a beam, a beam on a post or a wall, a truss on the
  wall plates.
- A wall has its thickness, both faces, its head and its reveals. An opening is a real hole.
- A stone reads as a stone by its joint, its tone and its face, never as a veneer.
- Timber is pieces, each with its grain along its length and its own tone.
- A vault or an arch has the wall or the buttress that holds its thrust.

## What the shell builds

- **Walls**: outer walls and partitions, gables up to the roof. The thickness is the wall entry's,
  by the stories it carries: rubble stone takes 0.41 m for one story, 0.51 m for two or three and
  0.61 m for four, and its partitions 0.3 m.
- **Walls other than rubble stone**: dressed stone, timber frame and daub, cob, logs, boards on a
  frame, and walls of two. Each has its study and its layers in [`walls.md`](walls.md).
- **Openings**: lintel, sill or threshold, jamb stones, an inner timber lintel, reveals, frame,
  mullion and transom past a width and a height, a lead lattice. A door has a leaf of boards on
  ledges with its straps, laid open. A door wider than a hinged leaf is made (1.22 m) has two
  leaves, each hung at its own jamb, meeting at the middle. A lead bar that only touches a corner of
  its pane has no length: it is not laid.
- **Arches, vaults, buttresses, tracery, a gate passage, a town wall**: the mason who spans, in
  [`masonry.md`](masonry.md).
- **Quoins**: real corner stones, long and short in turn, standing proud of the rubble.
- **Decks**: boards on joists on main beams with posts, braces and pads; holes with their trimmers
  and balustrades.
- **Stairs**: treads and risers housed in two strings, a newel at the foot and one on the landing,
  the rail between them, two balusters a tread. They are climbed.
- **Hearth**: breast, mouth, fire box, hearth stone, mantel, flue, and the stack above the roof.
- **Frame**: trusses (tie beam, king post, principals, struts), purlins, ridge piece, common
  rafters. On them the deck: one closed solid a plane of the roof ([`roofing.md`](roofing.md)).

## Walls between bodies and between buildings

- **A wall two bodies share is built once**, by the higher one, whole. The other body has no wall
  there: its side walls start at the face of that wall, and it builds no corner stones on it.
- **A party wall is built once too**, by the building whose outline holds the other's.
- The face of such a wall that looks into the other body, or into the neighbor's rooms, wears as an
  inside face up to that roof, and as an outside face above it.
- A timber of the lower body that reaches the wall is pocketed in it: the wall is a part it ends in,
  in that body's own list of parts.
- Each body is a mesh set of its own, named by its body. One mesh a part still holds.

## How a member ends (the study of the joints)

**A member ends in what it joins.** No timber stops in the air, beside its neighbor or short of it.
The joint itself is hidden: a tenon is inside its mortise, and its "shoulders ... seat when the
joint fully enters" ([`sources.md`](sources.md), Joints). So what a room sees of a joint is one
thing only: the full section of a timber dying into the face of the next one, its cut following that
face. A square end seen free is a fault, and so is a gap.

A member ends one of two ways:

- **Cut to the face** of what it meets (shouldered: the tenon is not modeled). The end is the plane
  of that face, whatever the angle: a strut under a principal, a brace under a beam, a rafter
  against the ridge piece, a jack rafter against its hip.
- **Run into** what holds it (housed): a wall pocket, a housing in a string, a mortise in a post.
  The end is square and stands inside the other part by a set depth.

What bears on what, and what is seen from the room:

| Member                            | Joins, at each end                                                                                                                                                              | Joint                                                                                                                                                                                     | Seen                                                                                                                                                                                  |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tie beam                          | the two eaves walls                                                                                                                                                             | bears on the wall head or the plate (usual)                                                                                                                                               | it enters the wall                                                                                                                                                                    |
| King post                         | tie beam below, ridge piece above                                                                                                                                               | tenoned and strapped below: it hangs the tie (page); the head carries the ridge piece (usual)                                                                                             | foot in the tie, head in the ridge                                                                                                                                                    |
| Principal rafter                  | tie beam at its foot, king post at its head                                                                                                                                     | tenon with a shoulder at each (usual)                                                                                                                                                     | each end cut to that face                                                                                                                                                             |
| Strut                             | king post near its foot, underside of the principal                                                                                                                             | tenon with a shoulder at each (usual)                                                                                                                                                     | each end cut to that face                                                                                                                                                             |
| Purlin                            | lies on the backs of the principals (page); its ends in the gable walls, under the outer rafter of an open verge, or under a hip rafter, against the purlin of the hipped slope | trenched over the principals (page); a pocket in a gable (usual); mitered to its twin on the hip's line (usual)                                                                           | it enters the wall, or the two purlins are cut to each other under the hip; **free under an open verge**: the outer rafter lies on it                                                 |
| Ridge piece                       | as a purlin; under a hipped end, the hip rafters meet over its end                                                                                                              | as a purlin                                                                                                                                                                               | as a purlin; **free under the hip rafters** that lie on it                                                                                                                            |
| Common rafter                     | wall plate near its foot, ridge piece at its head                                                                                                                               | birdsmouth on the plate: a seat cut and a heel cut, no more than a third of the depth (page); plumb cut against its twin over the ridge piece: "there is not always a ridge board" (page) | head cut to its twin; **the foot is free** past the plate, at the eave                                                                                                                |
| Rafter of a wing, over the valley | the slope the wing runs on, the ridge                                                                                                                                           | it lands on a lay board on the main deck (usual)                                                                                                                                          | foot in the main slope, head cut to its twin; no collar where it lands above the collar's height                                                                                      |
| Rafter of a lean-to               | wall plate at its foot, the wall it leans on at its head                                                                                                                        | a pocket in the wall (usual)                                                                                                                                                              | it enters the wall                                                                                                                                                                    |
| Collar                            | the two rafters of a couple                                                                                                                                                     | lapped or tenoned (usual)                                                                                                                                                                 | each end cut to the rafter's back                                                                                                                                                     |
| Hip rafter                        | the corner of the walls, the end of the ridge                                                                                                                                   | on the plates or a dragon beam (page); cut to the ridge                                                                                                                                   | head in the ridge; foot free at the eave                                                                                                                                              |
| Jack rafter                       | plate, hip rafter                                                                                                                                                               | "a shortened rafter ... landing on a hip rafter" (page)                                                                                                                                   | head cut to the hip's side; the middle one cut plumb between the two hips                                                                                                             |
| Wall plate                        | lies on the wall head; its ends in the end walls or under the outer rafter                                                                                                      | bedded on the wall (page, Walls)                                                                                                                                                          | it lies in the wall; **free under an open verge**                                                                                                                                     |
| Trimmer                           | the next trimmer of the well, or a wall                                                                                                                                         | mitered at a corner of the well (usual); an apron covers it (page)                                                                                                                        | the two are cut to each other                                                                                                                                                         |
| Joist                             | a wall, a beam, or the trimmer of a well                                                                                                                                        | lodged on a beam or tenoned into it (page); a pocket in a wall (usual); tenoned into the trimmer of a stairwell or a hearth (page)                                                        | it enters the wall or the trimmer                                                                                                                                                     |
| Beam                              | walls, another beam, posts                                                                                                                                                      | a pocket in each wall (usual); tenoned into the beam it meets; two beams that end at each other over a post are cut to each other (usual)                                                 | it enters the wall or the beam                                                                                                                                                        |
| Post                              | pad stone below, beam above                                                                                                                                                     | stub tenon at each (usual)                                                                                                                                                                | foot in the pad, head in the beam                                                                                                                                                     |
| Brace                             | post, beam                                                                                                                                                                      | "slanting beams ... between horizontal or vertical members" (page), tenoned with a shoulder (usual)                                                                                       | each end cut to that face                                                                                                                                                             |
| Lintel                            | the wall at each side of the opening                                                                                                                                            | bears on the masonry (usual)                                                                                                                                                              | it enters the wall                                                                                                                                                                    |
| Stair string                      | the floor at its foot, the trimmer of the well at its head                                                                                                                      | bears on both (usual)                                                                                                                                                                     | foot in the floor, head cut to the trimmer's face. The trimmer is an apron as deep as the string, and the string's top edge is the line of the nosings, so every tread lies within it |
| Tread, riser                      | the two strings                                                                                                                                                                 | housed in a closed string ("dadoed to receive risers and treads", page)                                                                                                                   | the end is inside the string                                                                                                                                                          |
| Newel                             | the floor: it "extends below the floor" to the joists (page)                                                                                                                    | bolted or tenoned                                                                                                                                                                         | foot in the floor; **the head is free**: its cap stands over the rail                                                                                                                 |
| Hand rail                         | a newel at each end: one at the foot, one on the landing                                                                                                                        | tenoned into the newel; "a half-newel may be used where a railing ends in the wall" (page)                                                                                                | each end in a newel or a wall                                                                                                                                                         |
| Baluster                          | a tread or a bottom rail below, the rail above (page)                                                                                                                           | housed at each end                                                                                                                                                                        | each end inside what it joins                                                                                                                                                         |
| Balustrade post                   | the floor below                                                                                                                                                                 | as a newel                                                                                                                                                                                | foot in the floor; head free, over the rail                                                                                                                                           |

**Free ends are few and each has its reason:**

- a rafter's foot at the eave;
- the head of a newel or of a balustrade post, over the rail;
- the end of a purlin, a ridge piece or a wall plate that carries what lies on it (the outer rafter
  of an open verge, the hip rafters over the end of the ridge);
- the head of a sign post and the end of its arm.

Anything else that ends in the air is a fault.

### One way to end a member

No maker computes a length. A maker gives the line a timber lies on and, at each end, what the
timber joins there. One function computes the end:

- **face(part)**: cut to the face of the part where the line enters it, sunk a hair into it.
- **into(part)**: square, past where the last arris enters the part, by the depth of a pocket, a
  stub tenon or a housing. Never out of the far side.
- **ahead()**: into the part that stands at the end of the line, or the first one ahead of it. For a
  joist or a beam, whose bearing is whatever wall, beam or trimmer stands there.
- **cut(plane)**: to a plane shared with a twin, each run a hair past it into the other. Two rafters
  over the ridge, two purlins under a hip, two trimmers at a corner.
- **free(reason)**: one of the reasons above and no other.

So a member is laid after what it ends in: the order of the makers follows the joints.

### The check `joined`

The check reads every end of every member, as built. Its middle lies inside another part (a member,
a wall, a floor, a stack, the roof's deck) by a set depth, and no corner of it stands out of every
part by more than a small margin. Otherwise it is free by a reason of the study. An end that looks
up is a seat: what it carries need not cover it (a king post's head under a narrower ridge piece).
The check reads what was built, never what a maker said. Broken cases: a strut cut 5 cm short,
struts cut square at the length of their line, an end left free for a reason the study does not
name.

An end that has no part to end in yet is counted apart, by name, with the trade it waits for. It is
never passed as free. Two wait for the roofer today: the head of an overhung verge beside a stack
that stands less proud than the verge, and under the eave of a half hip, which has no fascia.

## What age does (the study of imperfection)

A building drawn true reads as a model: every line straight, every wall plumb. A real one was set
out with a rod and by eye, built of matter that is not regular, and has stood. A fact has its page
([`sources.md`](sources.md), "The foot of a wall, heights and age") or says (usual).

**How each matter departs from true.** A lean is given as a run in a rise (1 in 100 is 1 cm out for
each meter up). A wave is how far a face wanders from flat, and over what length.

| Matter                  | As built                                   | With age                                                          | Credible (usual)                                           |
| ----------------------- | ------------------------------------------ | ----------------------------------------------------------------- | ---------------------------------------------------------- |
| rubble stone            | laid to a line by eye; a face that wanders | the head goes out under the roof's thrust; the outer leaf bellies | lean 1 in 100 to 1 in 40; wave 0.02 to 0.06 m over 3 m     |
| dressed stone           | laid to a line and a plumb rule            | almost nothing                                                    | lean 1 in 400 to 1 in 250; a wave of millimeters           |
| a monument, new or kept | the same, and kept in repair               | nothing the eye finds                                             | none                                                       |
| cob                     | raised by eye in lifts, no form            | it slumps and leans while it dries, then stays                    | lean 1 in 60 to 1 in 40; wave 0.03 to 0.07 m over 2 to 4 m |
| timber frame            | scribed timber by timber                   | the frame racks along its length; a sill sinks where it rots      | posts 1 in 60 to 1 in 30 out of plumb; panels wave 0.03 m  |
| logs                    | each log tapers as its tree did            | the wall settles as the logs dry                                  | wave 0.01 to 0.03 m; lean 1 in 100 to 1 in 50              |
| boards on a frame       | sawn straight                              | the frame under them racks a little                               | lean 1 in 100 to 1 in 50; a wave of a finger               |
| a roof on rafters       | straight when framed                       | the ridge sags between supports; a slope waves                    | sag of a span in 100 to 1 in 50 of that span               |
| a heavy covering        | the same                                   | more of the same                                                  | toward 1 in 50                                             |

- Masonry: "historic unframed masonry structures can accommodate large distortions without cracking"
  (page). A bulge is "face separation, where the outer skin parts company with the core" (page).
  Many are "historic problems that settled down long ago" (page).
- Roofs: "pitched roofs generally want to thrust out at eaves level" (page), so a wall head goes out
  and the ridge comes down with it. In a roof of rafters alone "the rafters have deflected quite
  significantly"; a slope can show "regular undulations" (pages). Old movement needs nothing "if
  they are at equilibrium" (page).
- Settlement: "constructional settlement does not always stop", yet once complete "it will not
  recur" (page). So most of what age does is done in the first generation.
- Timber: a frame copes with the "variable sizes and shapes of hewn (by adze or axe) and sawn
  timbers" by scribing each joint (page). A hewn timber keeps the taper of its tree, about 1 cm a
  meter, a bow of 1 in 100 of its length, and its **wane** (usual). The wane is the round of the log
  left on an arris where the square runs out of the tree. A sawn board has none.
- Setting out: a front sits within a hand or two of its line and a degree or two off it (usual).
  Never where a wall is shared.
- A batter is the "receding slope of a wall" (page): a thick old wall is often thinner at its head.
  It moves one face and not the other, so it is no part of the field below `[not yet built]`.

The catalog takes the upper figures of each range for a wall. A roof sags 0.018 of its span under a
light covering, 0.019 under a medium one and 0.02, 1 in 50, under a heavy one. At the lower ones a
building drawn alone still reads as true at ten paces (measured on gray pictures, the same eye, the
field at one and at five times its rule).

**The limit of the credible.** A wall of masonry or earth whose head has gone out by more than a
third of its thickness has left its middle third and is falling (usual). No rule leans a wall that
far, so a high or a thin wall leans less a meter than its matter's figure. A wall that is tied (a
frame, logs notched at their corners, boards on studs) racks without falling and is held to 1 in 40
alone. A ridge that sags by more than 1 in 40 of its span is a ruin. A rule ten times the table is
refused.

**What never moves.**

- **A walked floor is level**, and so is every tread. People re-lay a floor; a game's character must
  walk it.
- **The room over a walked floor keeps its headroom.** A roof that sags never comes down into the
  height a body needs.
- **A door opens.** Its opening and the swing of its leaf move whole, with the floor the door stands
  on, and stay plumb and square: the carpenter rehangs a door and planes it (usual).
- **The ground.** Nothing moves at the ground floor or under it: movement grows with height.
- **A shared wall.** Against a neighbor a building stands still, and so does the neighbor.
- **What the game stands in the building**: a station, an anchor, a piece of furniture on a ground
  floor.

### One field a building (built)

The plan and the shell stay true: every maker builds plumb, level and straight, and the rules of the
plan, of the joints and of the roof are held on that true building. Then one smooth field moves
every vertex of every part, last, and what stands in the building with it.

- **One field, from the seed, the matter and the age.** It is a sum of slow terms, each a function
  of the place alone. A **lean**: so much a meter of height, a share of it outward under the thrust
  of the roof (the eaves walls most, a gable a third of it), the rest any way, wandering over 8 m
  along the wall. A **wave**: the wall as a whole, its two faces together, wandering over 3 to 4 m.
  A **sag**: the ridge and the eaves come down, slowly along the building, and a head or a sill goes
  out of level.
- **Held on a lattice.** The field is computed at the nodes of cells about half a meter wide (0.45 m
  in the draft's catalog) and is linear between them. They are not the cells of the look (`cell_m`,
  0.3 m), which large faces are cut in for wear ([`surfaces.md`](surfaces.md)). Along a line of the
  plan's axes it is then linear from one cell face to the next. So two faces that share an edge
  still share it once moved, whatever their own vertices, when each long triangle is cut where it
  crosses a cell face. A wall's face and the reveal of its opening are such a pair, a floor and its
  wall another. No slit opens.
- **Long triangles are cut, small solids are not.** A triangle with an edge longer than a set length
  (0.75 m, usual) is cut along the cells, so that a wall face follows the field. A slate, a stone, a
  peg keep their own triangles and move by their corners. A building of masonry gains a fifth to a
  third more triangles, one of timber frame twice its own (every long member is cut), and the field
  takes a third to a half of the time of its shell.
- **No thin flat piece.** A corner within a fifth of a millimeter of a cell face is on it: no piece
  thinner is cut. A piece with three corners almost in a line is fanned from the middle one: a
  triangle whose corner lies along its far edge turns over when the field bends that edge, and shows
  its back.
- **The normals stay the true building's.** The field reads by line (a ridge, an eave, an arris, a
  silhouette), never as facets under the light.
- **Applied to everything**: walls, frames, floors, the roof, the lights, the fires, the named
  places, the furniture of an upper floor (moved whole, never bent). The triangles are the
  collision, so the collision follows.
- **Zero where nothing moves**: at and under the ground floor, and one cell over it; in height,
  every walked floor, what carries it and the room over it up to the headroom; on a shared side,
  fading over 3 m. A door's opening and leaf take what the field is at the door's foot, whole.
- **Amplitudes are data**: by wall construction and by the weight of the covering, in the
  constructions catalog, each with its page or marked usual. The age scales them, drawn by the seed
  (0.7 to 1, usual): a building a generation old carries most of its movement. A kind may refuse the
  field (a monument). A body that stands on posts moves as a frame does and has no face to wave,
  whatever its walls will be.
- **Timbers are hewn, not milled.** The one maker of a timber works from a section up (0.12 m,
  usual). It gives the timber the taper of its tree toward its small end, across the two faces that
  carry nothing: what lies on a timber lies on a true face. It also gives it a wane on some of its
  arris, as wide at each end as its own number draws. One timber, whatever the lengths it is laid
  in. Its ends still end in what they join. A board, a batten, a small rafter are sawn.
- **A front off its line.** A building that shares no wall is set out by eye. It stands a hand off
  the middle of its plot and a hand back from its line, turned by a degree or so about the middle of
  its street line. Each is held to half the free room beside it. Never a building of a row, never a
  monument.

**Checks, on the building as it leaves.**

- The field stays inside the limits above.
- Nothing is stretched or turned by more than a set strain (0.2 a meter, usual).
- Every walked floor is level, every door whole, the foot still, a shared side still.
- Every closed solid is still closed and every face still looks out.
- `sky` is cast through the moved building, its eyes, its seams and the panes of its openings moved
  with it.
- `closed`, the doors and the walk run on the moved triangles.
- `joined` and the roofer's own checks read the true building, which is kept beside the moved one:
  they hold the design, and one smooth map cannot part what touched.
- Broken case: the field ten times its rule, refused by the middle third and by the strain.

A check that tests a place named by the plan goes through the field first: the body pushed through a
door of an upper floor stands where the door went (a few centimeters aside), not where the plan drew
it. A walk that drops a plumb line on a grid meets two things on a stair that leans. One is a line
that falls in the slit between two treads: a floor a finger away on both sides is a slit, on one
side an edge. The other is two risers that equal the body's step to the last digit. Neither stops a
body; the walk allows for both.

**Proof view.** The same building from the same eye three times: true, as it leaves, and with the
field at five times its rule, where what it does is read at a glance.

## A body on posts

An open side has no wall: a row of posts carries the plate. A shelter is open on four sides, a cart
shed on its front ([`plan.md`](plan.md), "Stages").

- A **post** stands on a pad stone, clear of the wet ground (usual). One at each corner, the others
  no further apart than a beam spans.
- The **wall plate** runs from post to post on an eaves side. On a gable side a **head beam** runs
  from corner post to corner post under the plates and ties the two rows.
- A **brace** runs from each post up to the timber it carries, both ways at a corner, so the row
  cannot rack (usual).
- An open body is no deeper than a couple of rafters spans. Its gables are open under an overhung
  verge.
- When the side is closed, the wall is built under the plate and the posts come out.

| Member               | Joins, at each end                                                                   | Seen                                                                   |
| -------------------- | ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- |
| Post of an open side | pad stone below; the wall plate or the head beam above                               | foot in the pad, head in the timber it carries                         |
| Head beam            | a corner post at each end                                                            | each end in a post                                                     |
| Sign post            | the ground, where it is set with no brace (page: posts in the ground); its head free | foot in the ground; **the head is free**, the sign hangs under its arm |
| Sign arm             | the post; its far end free                                                           | one end in the post                                                    |
| Brace of a post      | the post, the head beam                                                              | each end cut to that face                                              |

## Scaffolding

A scaffold is no part of the frame. Its poles are lashed where they cross and run past each lashing,
so the check `joined` does not read it. It has its own check:

- every standard stands on the ground, on its sole board;
- no standard and no stack stands before a door, and the first lift clears every door head;
- every putlog reaches the wall, and every ledger crosses the standards it is lashed to.

## Rules

- **A member ends in what it joins** (the study above; the check `joined`).
- **Every timber is a bar.** A post, beam, joist, rafter, frame member or board is built by one
  function that lays its V along its length and gives it a tone. Never a box with a stretched side.
- **One mesh a part.** Each wall, each deck, the stair, the hearth, the frame and each roof slope is
  its own mesh. A new kind of part is declared where the shell opens it. Lumen captures a mesh from
  a few cards, 12 by default, so a room inside one mesh has no card facing its inside. To check a
  part, open the Surface Cache view: the level viewport's View Modes menu, Lumen, Surface Cache.
  Pink means no coverage and no bounced light ([`sources.md`](sources.md)). The page gives no
  console command for that view, only `r.Lumen.Visualize.CardPlacement 1` for the cards. From a
  script, `r.Lumen.Visualize 5` is the value its own help in 5.8 names Surface Cache Coverage
  `[not yet built]`.
- **What keeps the sky out is closed solids that overlap, never sheets that meet.** The heads of the
  walls rise into the roof's deck, and the deck runs into the masonry of a gable and of a stack. A
  check casts rays from every room ([`roofing.md`](roofing.md), `sky`).
- **The triangles are the collision.** Complex as simple: what is walked in the check is walked in
  the game, step by step.
- **The ground floor is the landmark piece.** The terrain is cleared and leveled under it like any
  landmark. The rest of the shell is laid at the same place.
- **Walls go down below the ground outside** (0.6 m, over the least of 0.5 m in
  [`walls.md`](walls.md)), so no gap shows on ground that is not level.

## Engine handover

- Build each part as a dynamic mesh with Geometry Script and copy it to a Nanite static mesh, one
  material slot a matter. The proof building's 15 parts took 40 s. Laid, it is 14 parts, 47 pieces
  of furniture and 11 lights, in 4 s.
- **Hand the triangles over in the order they have.** The plan's frame is right-handed and the
  engine's is left-handed. Swapping the axes `(x, y)` to `(y, x)` renames the same space, so the
  order `(a, b, c)` must not be reversed too. Reversed, every part is inside out: the building is
  black by day, pale stone faces glow, and the roof is seen through.
- The shell's own fault check compares each triangle to its normal in the plan's frame. It cannot
  see a flip of the whole. The first image of a wall bay does.
- UV channel 0 is the UV in meters: one unit is one meter of the face, V along the length of a
  timber. Every tiling surface is laid on that channel at its own real size (`tile_m`).
- Wear travels on UV channels 2 and 3, two numbers each. Channel 1 holds nothing: it is the channel
  the engine writes a generated lightmap UV to ([`sources.md`](sources.md)).
- **No lightmap UV is generated.** The static mesh is built with Generate Lightmap UVs switched off:
  Lumen lights the building and nothing is baked. Left on, the engine unwrapped the mesh into
  channel 1 at every build. It did so over the wear that was first written there, which is why wear
  moved to channels 2 and 3.
- Set collision complexity to use complex as simple on the shell's meshes.
- Lay each part of the shell with the engine's `BlockAll` collision preset: it stops bodies and the
  camera. Furniture takes another ([`furniture.md`](furniture.md)).

## Words to come `[not yet built]`

- **Arcade**: arches on piers, for a market hall, a gallery, a cloister.
- **Niche and alcove**: a recess in the thickness of a wall, or a small room set back.
- **Gallery and lean-to on posts**: an inn's gallery, a shed against a wall. A body on posts is
  built (above).
- **Groin vault in a drawn kind, flying buttress, pier, porch, tower, spiral stair**.
- **Stairs**: winding, spiral in a tower, outside.
- **Cut stone in relief**: chamfers and tooling in the geometry. Today cut stone is flat with sharp
  arrises, and reads as cladding at 2 m.

## Traps

- **A rebuilt shell needs its ground floor laid again.** The floor mesh is remade under the level:
  without it the player walks on bare ground 20 cm lower, rugs float and the hearth stone shows its
  edge.
- **A wall open to the roof is one face.** Measure the wear of an inside face from the floor under
  the point, not from every level of the building. Otherwise render falls in a band at loft height
  in a room that has no loft.
- **Jamb stones laid tight in one tone read as cladding.** Give each its tone, its face a few
  millimeters off, and an open joint under it.
- **A length computed by its maker ends in the air.** A strut drawn from a point on the king post to
  a point under the principal, cut square, shows a corner beside the timber it should enter; a jack
  rafter stopped "a little short" of its hip shows the gap. Give the line and the part, and let the
  end be computed.
- **A member that is longer than its line needs.** A joist that runs past its trimmer, a rail that
  stops where the ceiling starts: the end must name a part, or a reason.
- **A timber lower than the one it meets is under it, not in it.** A purlin under a hip rafter is
  cut to the purlin of the other slope, on the hip's line; cut "to the hip" it finds nothing.
- **A chimney stands on a gable** in the built draft. Elsewhere it needs its own flashing: see
  [`roofing.md`](roofing.md).

## Proof view

One wall bay with its window, at 2 m, outside by day and inside. Then the stair from its foot, and
the frame from the upper floor.
