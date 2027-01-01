# The plan (the architect)

Rooms drawn, proof views, contact sheet: [`plan-rooms.md`](plan-rooms.md). Several bodies, party
walls, heights: [`plan-bodies.md`](plan-bodies.md).

Stages, kinds of building and the words to come: [`plan-stages.md`](plan-stages.md).

The architect decides what the building is for, how one moves through it, and how it will grow. The
plan is checked before anything is built: a plan that passes is a building one enters.

**Status:** a plan is drawn from the program, the plot and the seed for ten kinds: house, farm, town
hall, hunting cabin, workshop, inn, stall, shrine, town gate and ring wall. Bays, a main door of two
leaves, proof views by rule and the contact sheet are built. Four bodies are drawn (main range,
lower range, rear wing, lean-to), with party walls and stages, as first drafts. The two states of a
stage are built in gray only. Every building drawn is entered: a building that is only seen, with no
interior, furniture, lights or walk, has no word of the brief `[not yet built]`. A kind that needs a
word marked `[not yet built]` is refused by name.

## What the architect checks

- Every room is reached from the entrance, by doors a body and the camera pass.
- The stair fits its rise, lands on free floor, and keeps headroom under the deck above.
- Each use has its place on the way of whoever comes for it: a counter is seen from the door.
- Whoever is served at a counter stands out of the way in ("A fixture stands clear",
  [`plan-rooms.md`](plan-rooms.md)).
- The facade has a rhythm of bays, and the rhythm is broken somewhere on purpose.
- The building has room to grow, and its last stage fits its lot.

## The frame

- Meters. `x` runs along the front, to the right of whoever faces it from outside. `y` runs into the
  building. `z` is up, 0 at the ground floor.
- The origin is the front left outer corner.
- A direction is in degrees from `+x` toward `+y`: 90 looks to the back, 270 to the front.
- On the map the site says `at`, the middle of the footprint, and `turn_deg`: move the origin by
  half the front and half the depth, turn, then lay (page `grey-walk` of scenario-unreal-sites, 1).

## Fields

A plan is its `id`, the `sides` of its plot and a list of `bodies`. Every other field of the table
is a body's. The sample's plan is the `plan` of [`resolved.json`](../assets/sample/resolved.json):
two bodies on a plot of 14 m by 12 m, the main range of 8.8 m by 5.8 m and a wing of 4.5 m by 5.0 m
behind it.

| Field         | Says                                                                                                                                                                                                           |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `footprint_m` | width and depth, walls included                                                                                                                                                                                |
| `sides`       | each side of the plot as the brief types it: `street`, `open` or `shared`                                                                                                                                      |
| `step_m`      | how high the ground floor stands above the ground outside                                                                                                                                                      |
| `eaves_m`     | the height of the eaves walls                                                                                                                                                                                  |
| `walls`       | how thick the outer walls and the partitions are (`outer_m`, `inner_m`), the partitions (`inner`); `open`: the sides that stand on posts. An outer wall is named by its side: `front`, `back`, `left`, `right` |
| `decks`       | floors: height, box, joist direction, holes (a stairwell) and their guarded sides                                                                                                                              |
| `rooms`       | id, use, deck, box, height, or `open_to_roof`; `reached: false` for a loft seen only                                                                                                                           |
| `openings`    | doors and windows: wall, middle along the wall (`at_m`), width, height, the height of its foot above the ground floor (`z_m`); a door's leaf                                                                   |
| `bays`        | the bays of the front: where each starts and ends, what it holds on each story                                                                                                                                 |
| `stairs`      | from deck, to deck, foot, direction, width, risers, going, rail                                                                                                                                                |
| `hearths`     | wall, place, breast, mouth, deck, hearth stone, fire, the firedogs in its mouth (`logs`), chimney stack                                                                                                        |
| `frame`       | main beams with their posts, trusses and where they stand, purlins per slope                                                                                                                                   |
| `bodies`      | a plan is a list of bodies; each holds every field of this table, and where it stands                                                                                                                          |
| `roof`        | the form (`kind`), the way the ridge runs (`ridge`), and what each end is (`ends`): gable, hip or half hip                                                                                                     |
| `fixtures`    | what the plan itself fixes: a counter, a board, with where one stands to serve and use; a named empty place (`place`, `size_m`)                                                                                |
| `vaults`      | a ceiling of stone: kind, the way it runs, its box, its bays, where it springs                                                                                                                                 |
| `buttresses`  | where each stands along a wall, its width, depth and height, the push it answers                                                                                                                               |
| `rampart`     | a body with no room: a run of town wall, its walk, parapet, merlons and batter                                                                                                                                 |
| `faces`       | the wall that looks on the street when it is not the front: a nave faces by its end                                                                                                                            |
| `sign_posts`  | a post set in the ground beside the body, its arm, the place that hangs under it                                                                                                                               |
| `lights`      | hung lights by room and place, wall lanterns by wall and place                                                                                                                                                 |
| `furnish`     | for each room, the kind it is furnished as, and a seed                                                                                                                                                         |

- An opening may stand under an arch (`arch`: its shape). Its height is then its whole height, to
  the crown. A partition may say its own thickness. See page `spans` of scenario-unreal-stone.
- `at_m` of an opening is its middle, not its edge: the path outside and the player start align on
  it.
- One door is marked as the entrance. A door's leaf says one leaf with its hinge side, or two leaves
  that meet at the middle. A door left open by rule says its angle.
- Joists, wall plates, purlins, ridge, rafters and battens are derived from the frame by the look's
  sections and spacings. The plan never lists them.
- A plan never names a matter, a timber section or a piece of furniture. Pitch and edges are
  resolved from the covering's entry, never written in a plan: see page `roofing` of
  scenario-unreal-timber.
- A drawn plan carries two things the resolver took elsewhere. The thickness of its walls comes from
  the wall's construction. The firedogs of a hearth (`logs`) are a small work of the library, named
  by its id: the one name of a piece a plan holds.

The fields as the sample writes them, a box being two opposite corners:

- a deck: `id`, `z_m`, `box_m`, `on_ground` for the ground floor, `joists` (the way they run),
  `holes` (each with its `box_m` and the edges that take a `rail`);
- a room: `id`, `use` (the kind it is furnished as), `deck`, `box_m`, `height_m` or `open_to_roof`,
  `kind` (the room of the program it is), `main` for the program's main room, `stair` for the room
  above that the flight comes up in;
- an opening: `id`, `kind` (`door` or `window`), `wall`, `at_m`, `width_m`, `height_m`, `z_m`; on a
  door `leaf` (`hinge`, `open_deg`) and `entrance`;
- a stair: `id`, `from_deck`, `to_deck`, `foot_m`, `toward` (`+x`, `-x`, `+y` or `-y`), `width_m`,
  `risers`, `going_m`, `rail`;
- a hearth: `id`, `wall`, `at_m`, `breast_m` (width, depth), `mouth_m` (width, height), `deck`,
  `hearth_stone_m`, `fire`, `logs`, `chimney` (`size_m`, `above_ridge_m`, `smoke`);
- the frame: `beams` (`id`, `deck`, `along`, `at_m`, `from_m`, `to_m`, `posts_at_m`), `trusses`
  (`kind`, `at_m`), `purlins_per_slope`; a roof with no truss says `rafters` instead (`kind`,
  `collar_at`), as the sample's wing does;
- a light: `id`, `kind`, `wall`, `at_m`, `z_m`, then `room` or `outside`;
- a bay: `from_m`, `to_m`, and what it holds on each story (`ground`, `upper`);
- `furnish`: for each room id, `as` and `seed`.

## Checks without the engine

The plan check names each fault and what is missing (a beam, a post, a landing):

- a room no door reaches;
- a stair whose risers and goings miss its rise, or outside the comfortable range (rise 0.15 to 0.20
  m, going 0.24 to 0.32 m);
- a door under the least width and height for the body and the camera arm;
- a room lower than the headroom, or narrower than the camera needs behind the character;
- a floor span no beam holds, a beam that rests on nothing;
- an opening that leaves no pier beside it or no wall above it;
- a hearth whose mouth leaves no jamb;
- a window cut by a floor, a bay of the front left blind, an opening astride two bays;
- a stair that takes more than its share of the room it stands in;
- a door wider than a hinged leaf is made (1.22 m) hung as one leaf, or a narrower one hung as two.

The body, the camera and the least ways are the [profile](profile.md)'s. The figures of comfort and
trade (stair, spans) live in one rules file, which copies the body from the profile, held equal to
the game's character by a test. The sample's is [`rules.json`](../assets/sample/rules.json):
`player` (`radius_m`, `height_m`, `step_m`), `door` (least width and height, the width from which a
door has two leaves, the free floor kept inside an entrance), `headroom_m`, `room`, `stair`, `span`,
`wall`, `deck`, `hearth` and `roof`. `player.height_m` is the whole body: twice the capsule's half
height. The file has no key for the camera arm: the draft's test holds `door.way_in_m` to be no
shorter than the arm. On the character they are the capsule's `capsule_radius` and
`capsule_half_height`, the movement component's `max_step_height` and the spring arm's
`target_arm_length` ([`sources.md`](sources.md)). The draft's test reads them in the game's own
code, on the character class's default object. From Editor Python that object is
`unreal.get_default_object` of the class, and its `capsule_component` and `character_movement` hold
the first three. The spring arm is a component the class adds: read it on that component
`[not yet built]`.

The draft's body is 0.34 m in radius and 1.8 m tall and steps up 0.45 m, behind a camera arm of 3.2
m. A project's own character replaces these figures: they are a start, never a guess to keep. The
step of the rules is never more than the character's own.

## The entrance reads as the entrance

A rule of the style, checked on every front. The figures are the style's, in its catalog entry.

- No window of the entrance's story is taller than the door, or headed above it.
- No window of the front is larger than the door. Where the door's head stops a window, the window
  keeps its proportion and gets narrower.
- The entrance stands off the corners of its front: at least 0.75 m of wall between a jamb and the
  inside of the corner.
- A main door (town hall, shrine) is a sign of its kind: two leaves, each as wide as a house's whole
  door or wider. It takes the first head of its wall that bridges that width, and its height follows
  by the kind's ratio. A single door's width hung as two leaves reads as a cupboard.

A plan given by hand that breaks the rule is not redrawn. Its brief lists the rule as left standing,
with the reason, and every report repeats it.

## Traps

- A fixture keeps the place of its own piece clear: a board once stood in front of a window. The
  furnishing check treats fixtures like furniture.
- A keeper's spot drawn at the hearth's gable lay in the hearth itself. The game set her down before
  the door, 3 m from her counter, and every check passed: no check held a spot off a hearth.
- A piece laid from a building's corner by an offset of the look's own stood inside eleven
  workshops. A thing is laid at a spot the plan names, and the town's check holds it clear
  ([`brief.md`](brief.md)).
- A room 4.7 m wide pulls a 3.2 m camera arm onto the player's back. Size rooms for the camera, not
  only for the body. The draft's rules file still holds a room to 2.6 m at least
  (`room.min_side_m`): the width a camera needs is a figure each project sets there. The draft
  proposes them beside it (`room.camera`): the least side of the room that is entered (the arm, a
  body at each end, a margin), of any other room, and a story's height. The side only starts the
  drawing: what passes a room is its share of cut views ([`profile.md`](profile.md)). `applies` says
  whether every brief takes them or only one that asks (`roomy` in its constraints).
- Twenty windows written one by one give a facade as regular as a drawing. Write by bays, then break
  the rhythm.
- A window drawn by the bay alone outgrows the door: the front then reads as windows with a hole
  beside them. Size windows from the door.
- A walk tried only on the points of a grid misses a door or a stair narrow by a few centimeters of
  alignment. Let the body slide a tenth of a meter each way before calling a way closed.
- A brace of the post beside a stairwell hangs at head height over the foot of the flight. Stand the
  post a brace's reach short of the foot.
- A figure of the look tuned on one deep roof breaks a shallow one. Scale it with the slope's
  length.
