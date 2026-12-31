# The site as data, held offline, then walked in gray

A great place is judged as composition, scale and way while a change still costs seconds. Twelve
sites went this road; each was changed by it.

**Status.** Proved in the game: five sites, walked by a character over solid gray volumes on the
real ground, nothing saved to a map. Four more were walked in gray offline alone, then made, laid
and walked in the game: two short stops on their own stones and logs. What the offline walk had not
seen was the region's loose boulders on the ways between yards, four stops until a rule cleared
them. A sunken site (rooms under the ground) was walked in gray for a sixth of its way only; rooms
under the ground were walked whole once laid.

## 1. The plan is data, its measures written once

**Survey first.** A box round the site; the body let down over all of it, natural rock and trees
included; levels, rock (how many, how high), trees, water, ways, what is kept, in numbers. Notes had
one site's middle and heights wrong. Harvested or kept things are read from the project's own data.

**One frame, one way to the engine.** Meters; a point is `[east, north, up]`; `turn_deg` is
counterclockwise from above; `axes`, at the head of the file, says so. Unreal is left-handed: the
first two are **swapped, and no sign changes**. The landscape and the rock are laid by the same
line.

    X = 100 x north    Y = 100 x east    Z = 100 x (datum_m + up)    yaw = -turn_deg

- A site whose points are its own says `origin`, the map's `[east, north]` of its zero, added first.
  In a whole plot it is `[0, 0]`, and `datum_m` 0.
- **`at` is the middle of `size_m`**: the front's length, then the depth. At turn 0 the front looks
  south, so it looks to the bearing `180 - turn_deg` (0 north, 90 east). A gray box takes its depth
  on X and its length on Y.
- **A bridge or a quay** has no front: it is a line of `works`, with `ends` (two points, the height
  of its floor in each), `width_m`, `of`, `carries`. Its length runs from the first end to the
  second, which gives its middle and its turn.
- That yaw is for a mesh whose own points were swapped too. One the importer turned otherwise asks
  another: page `unreal-runs` of scenario-unreal-buildings, "What a mesh must be".
- X as east with y negated is a true picture as well, turned a quarter from the rock's and the
  landscape's. Never both in one world.
- **Prove it before the first volume**: an L of two boxes, its corner at east 10, north 20, one arm
  of 4 m along the front, one of 2 m into the depth, turned 30. In the engine the long arm ends at
  (2200, 1346), the short one at (2173, 900). Then one known thing of the map, a rock or a bend,
  seen from above.

One script holds the measures and what fell, and writes the plan the tools read: buildings, ways,
walks, views, lights, fights, what is asked of the ground, what stays shut and why. Change a number
there, run it, and everything follows. Parts under 40 KB. A plan names no map until it may be laid.
For each building it says its job, its age, what ruined it, how many years it is empty. Its shape:
[`site.json`](../assets/sample/site.json).

## 2. Offline: every fault at once, in seconds

The volumes are upright boxes and stairs. The walker is the profile's ([room](room.md)): its radius,
height, step, jump, steepest slope, and its camera arm if it has one.

| Check                              | Holds when                                                                                                                                                                               |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Ways                               | Walked end to end and back, a cell at a time, with the least width and height said, against the profile's for that kind of way                                                           |
| Camera, where the profile has one  | The share of views cut, by way and by fight ([room](room.md), 3). A plan that passed its least width of 2.2 m, with galleries of 3.4 to 4.8, cut a third of the views of an arm of 3.2 m |
| Traps                              | Flood the floors from the way in, on foot and by any fall: every pocket reached can be left. This found 53 m2 in a ship's hold and a ledge in a cave                                     |
| Bodies                             | Each volume on the ground or on one that is; none wholly under it                                                                                                                        |
| Fights, where the profile has them | A circle free of everything over the knee, of the profile's radius                                                                                                                       |
| A closed ring                      | From outside, gates shut, no floor is reached by a step, a jump or a leap from a roof, a rail or a sill                                                                                  |
| Rooms that touch                   | Two rooms are open to one another only where the plan says so: rooms grown larger met by a niche's back and a vault's haunch                                                             |
| Rock over a room under the ground  | The least thickness, against the lowest stones above too                                                                                                                                 |
| Angles, corners, thicknesses       | What the mason's rule can lay                                                                                                                                                            |
| Clear sight                        | Between fights, and from the road to the landmark, on bare ground: trees are not in it                                                                                                   |

**Read the slopes on the real ground** for the traps: a height grid smooths a bank (section 3).

**Test the walker before you trust it.** Plant a pen with no way out and a wall to fall from: the
check must find the pen, and the body must fall. One walker crept up banks too steep to climb and
never fell off a wall: its "nothing traps" proved little.

**Ask the ground in data, before anything is laid.** The plan holds a list, `ground_asked`: each bed
with its level, its edge and what holds its side, each bank, each yard kept clear, each way that
moves, each view to open, all with a reason. One line an ask: `what`, `at` or `outline`, `level_m`
(from the plan's datum), `held_by`, `why`. A deck asks both its banks, 5 cm under its top. The map's
owner answers it, the ground is generated, and then:

1. **Cut the generated ground again** and hold the plan on it. It is not what was asked: a bank came
   out flat for 7 m each side of its crest.
2. Trades are drawn on that cut, never on the request.
3. **The laying refuses to start without it**: on the wild ground a great house was buried by one
   end under 7 m of rock.
4. **The views the plan keeps are asked again each time the ground is drawn again**, by a line of
   sight from where one stands. _Born from:_ a castle whose ways and feet all passed with a hill of
   10 m before its ramp: from the road, rock alone. The hill was the place's own room, laid flat at
   the level of its courts. Since, the ground's check asks each view and refuses a ground that shuts
   one (offline).

**When the ground is to be moved, every tool reads the ground as it will be**: heaps, floors, feet
and walks. Walk the stones too once they are made: their boxes in place of the gray ones found an
arch's floor 1 to 3 m over the slope and a corner with no way out.

If the game has no swimming, who falls in walks on the bed: the bed is ground in the check.

Pictures: a plan sheet, two sections, then the views in a plain renderer. They say silhouette and
scale; no light, no plant, no rock. Put a red person of the body's height in each.

## 3. One walk in the engine

Start it only once every offline check passes: a run started on a failed offline walk was lost.
Stand the volumes solid in an uncooked run with nothing saved, take the enemies off, 14 views at
most. Then comes the walk with the strict rule: a point taken within 65 cm in plan and on its own
floor, no jump, stop on a snag, feet and camera written at each point. 60 cm in height told one
floor from another on one walk; rubble may need more. **Near is not through**: a point behind a thin
wall is taken from this side, and only the next one, out of reach, makes the snag. So a route never
ends just behind its last door or wall: end it well over 65 cm past it. **Where the tool set the
player down further on is a stop**, even when every point was taken: read the stops beside the
count. **Fix the time step** (`-UseFixedTimeStep -FPS=25`): at 1.8 s a frame a walk stopped at its
third point. Compare the points reached with those asked, and the feet's height with the plan's
floor **under the character**, not at the point asked: one stair read 59 cm off by the point, 13 by
the floor.

**How it runs**, one way that worked in 5.9 on a Mac, with the Python plugin on:

1. Start the full editor on the map:
   `UnrealEditor <project> <map> -ExecCmds="py <script>" -nullrhi -UseFixedTimeStep -FPS=25 -unattended -saveddirsuffix=Walk1`.
   The script only registers a tick callback (`unreal.register_slate_post_tick_callback`). The
   callback waits until the map is the editor's world, then does steps 2 to 5, a little each tick.
   `-nullrhi` draws nothing, which is enough for the walk.
2. Spawn the volumes in the editor's world: `EditorActorSubsystem.spawn_actor_from_class` with
   `StaticMeshActor`, the mesh `/Engine/BasicShapes/Cube`, scaled, each by the frame of part 1.
   Unsaved, they are copied into play. In a `-game` run Python has no spawn call, only the console's
   `summon`.
3. `LevelEditorSubsystem.editor_request_begin_play()`. Wait for
   `UnrealEditorSubsystem.get_game_world()` and its pawn.
4. Each tick, `pawn.add_movement_input(direction, 1.0)` toward the next point, and
   `set_control_rotation` on its controller, so that the camera follows the way.
5. `editor_request_end_play()`, then quit. No call that saves, anywhere in the script. Compare the
   checksums of the project's content and of `Saved/SaveGames` before and after.

**Play can write a save by itself**, when the game autosaves. With `-saveddirsuffix=Walk1` the run
writes its saves to `Saved_Walk1`, and the user's `Saved/SaveGames` stays as it was. Take a new
suffix for each walk, or it loads the save of the last one. The editor may still add a settings file
under `Saved/UnrealBuildTool`: name what was added in the report, never commit it. The flag does not
hold what the game writes elsewhere: a server, a cloud save, a path of its own. Before the walk,
look for such writes in the project's code and plugins. If you find one, or cannot tell, ask. With
nobody to ask, leave out the engine walk in that case only, and report it as not run.

**The views** come from a second run, with `-RenderOffscreen` in place of `-nullrhi`. Spawn the
volumes, stay out of play, then for each view:

- Place the eye with `UnrealEditorSubsystem.set_level_viewport_camera_info(eye, rotation)` and let
  some 60 ticks pass.
- Take it with `AutomationLibrary.take_high_res_screenshot(width, height, path)`. Wait until its
  task is done and the file exists, 600 ticks at most. Past that, report the view as missing and go
  on.
- Open each file. A `SceneCapture2D` spawned from Python in the same run gave black pictures: do not
  use one.

After the last view, quit without saving and compare the checksums as in step 5.

**Start on the road, never inside the place.** A port walked 1,479 points of 1,479 from its own
square, and nobody could come to it: the road met a river with no bridge, four stops. **The bridge
on the road is made before the place it leads to.** With it, and one rock taken off the last bend,
the walk held from the road and back to it: 2,159 of 2,159. The feet stood within 41 cm of the
plan's floors, but 58 in the tower's stair and 71 on rubble.

What only the engine showed, site after site:

- **Rocks and trees**: boulders before two doors in a cliff, trees that hide the church from the
  crest road, a tree before the lens. The height field knows none of them. Survey what stands before
  the plan is fitted.
- **Slopes**: offline, on a grid of heights, a walker climbed the side of a ravine; in the engine
  the character could not. With the slopes read in the engine, 417 m2 of the ravine's bed had no way
  out. Steps were added.
- **The shade at the hour**: a great front that looks north has the sun behind it; its relief must
  come from depth, not from light. A stable feared dark was lit at every pier.
- **Plants through floors**: grass, heather and leaves come up in gray rooms; the laying must take
  them off.
- The line of a route that cuts through a wall between two ways (move the route), an opening a meter
  and a half off its flight (move the plan).
- An eye that stands against a pier is lifted elsewhere: move it in the plan.
- **What gray does not show, even there**: the collision of real stones (arches shut by a tread's
  box), holes in floors of flags, ivy that closes a door. Walk again in stone.

**In stone, walk the heights and not the floor alone**: lofts, wall walks, tower stairs, the way
down again. Checks of width and of hanging stones never ask whether a floor is there. Walk the route
first offline on the very boxes the engine will lay (stones, solid timbers, ground, rocks): it names
each hole in seconds. A stair can end a meter short of its floor where the gray one had a landing:
ask each for the width of floor at its two doors (page `ways-stairs` of scenario-unreal-buildings).

## 4. Rooms under the ground

- Take them out of the rock as one closed body and check on that body. **Wind its faces into the
  rooms** and give the walls a back: rock drawn inside out shows the day through everything, and
  walls of one side let the sun in by bounced light.
- One light a room at least, and a calculation of what the walker sees meter by meter under the
  game's one exposure. A picture with its own exposure proves nothing.
- Stand it for a trial high over its place, no map cut. Judge it once with the sun and sky off, by
  its own lights.
- A riser meshed on a coarse grid becomes a slope or a wall for the feet.

## 5. Judge the composition

The table of [compose](compose.md), 5, on the pictures and on the walk; then the
[faults](faults.md).

## 6. Hand it to the trades

The same measures, said in the words of the trades (scenario-unreal-buildings and its trades'
skills), nothing measured anew: square meters by trade, pieces by the trades' own ratios, the trades
that are missing, what is asked of the ground (never done by the building's job), the order of
laying: each step a place by itself, the piece seen from everywhere first, an unproved trade on its
smallest example (a small dome before the great one).
