# The machine: few runs, short runs, one at a time

One workstation (16 GB of video memory, 64 GB of memory) shared by several agents. Most of a night
can go to waiting, and a queue of long tasks leaves no slot to correct a mistake.

## Order

1. **Make everything outside the engine first**, prove it by measure, then ask the engine what only
   it can say.
2. **One engine run at a time**: one editor or one game. Two share the card: the picture comes out
   soft, or the run falls.
3. **Few runs waiting** (five at most for everybody, one lot a job). A run whose input depends on
   the one before is not submitted until that one is read. One ticket a job. Each waiting job writes
   its command, views and routes, and hands over: it does not wait. A wait that must be is one call,
   never a look every few minutes.
4. **A picture run is short**: 14 views at most, 8 s of settling, views of one place together, the
   hours of one view together, one view too many at the head and thrown away. Runs of 20 to 60 views
   at a floor of 20 to 60 s a view held the game up to 28 minutes with seven jobs behind. More views
   only once the first are good.
5. **No offline render on the card while an editor or a game runs**; one at a time in the gaps, 1280
   wide at most, or on the processor. Two renders beside a run put the card 1.9 GB over its memory:
   8 to 13 s a frame in the game, and no picture from either in 11 and 19 minutes. On the processor
   a small one took 15 s a view.
6. **Nothing is made under the editor's lock.** The making of buildings runs before the turn, in
   parallel, from a copy of its inputs; the step then finds it made. If something is due when the
   turn comes, the ticket stands aside and the next one goes.
7. **No time limit on an editor, a game or a capture, and none is killed.** A cut wrapper leaves its
   game alive and every later step waits for it.
8. **Count a scene before it is opened.** One scene of plants took 40 GB and left 5: the game beside
   it made no frame for two minutes, its measure was lost. The script counts first and stops itself:
   past 12 GB while an editor or a game runs, past 30 at any time. Plants and stones are linked
   instances of one mesh, never copies nor one merged body: the same site fell to 1.5 GB.
9. **Look at the free commit before a heavy open, not at the free memory alone**: what the system
   can still promise is what a process dies of. Two heavy scenes never together: one at a time,
   whichever engine or renderer holds it. **An editor grows after it opens**: 18 GB at first, 57
   while it laid one region. Three jobs started beside it while it was small, and 3.8 GB of commit
   were left. So count what each open program will **still take** (the most it was seen to hold,
   less what it holds now) and 8 GB kept free, never what is free at that minute.
10. **A step that generates plants square by square flushes its generator's cache after each
    square.** The points of every node stay in memory and the editor hardly collects by itself; with
    the flush a laying of five squares held 48 to 55 GB from end to end and no longer climbed. Under
    10 GB free it saves, stops, and says to run it again.
11. **Every wait has a second way out**: the word it waits for, **or** the end of what should write
    it, **or** a limit on the wait, never on the engine. A script that waited for one word of a log
    stood still for two hours: the run had ended without it. A wait never looks for a process by
    words its own command line holds: it finds itself and never ends. A watcher that writes only on
    a fault says nothing when it did not run: let it write that it ran. Three such loops of finished
    jobs were found after 8 to 15 hours, one about to make a building again. A lock is watched the
    same way: a look at the machine's processes that fails in silence held a queue for 24 minutes
    with the lock free.
12. **A script refuses a word it does not know.** One that ignored its arguments was run to see its
    usage and rewrote its plan. Read a wrapper before running it.
13. A chain of commands behind a ticket queues the next when the ticket is dropped: stop the chain
    first.

14. **A change of a parent material asks for the shaders of the whole world.** Every material under
    it is compiled again, 46 to 54 minutes at the first game of one project. So gather such changes,
    open one place's own level after them, and **never open the assembled world uncooked**: one
    capture of it took 105 GB and left 0.7 on the machine. Let the capture tool refuse that level
    unless it is asked by name.
15. **Numbers a tuning will touch are parameters**, so that a new value compiles nothing.
16. **A show flag or a console value set for one picture stays for the next ones.** Each state says
    every flag it depends on, back to its default as well; a whole turn of pictures was void for one
    light left off.

## Making

- **Remake what its inputs changed, nothing else**: a key by content of the plan resolved, the style
  sheet and the profile, the ground, the trades it names and the code that acts. A proof (made from
  nothing aside, compared to the byte) lets a tool be rewritten faster with no building made again.
- As many buildings at once as there is room: one idle core, 10 GB of memory left. A process takes
  0.3 to 4 GB, the editor 16.
- Never two makings of one building at once: they share a folder and one fails. A lock a building,
  freed when its holder ends. A file the parts share is written once by the parent, before they
  start.
- **Each making carries its own memory ceiling**, held by the operating system: a thread that
  watches gets no turn during one long call. Past it the making says where it stood and ends. One
  that had already written its result grew to 70 GB in twenty minutes. A check has a ceiling too:
  one that loaded whole rooms to look round their arches took 39 GB; written to read ring by ring it
  takes 1.6.
- **A file older than the mend of its writer is still wrong.** The cure is in the code and the fault
  in the game: list what the old writer made, and make it again.
- **A level is read from the plan, never copied into a script**: the copy goes stale, and a cave
  stood 3.9 m too high.
- **Two keys a building**: its inputs (ground, resolved plan, sheet and profile hashes, the trades
  it names, the code that acts), then the content of what was laid. Comments count for nothing; a
  trade counts only for the buildings that name it. A ground that differed by 1 cm made a tower
  again inside the editor, 16 minutes.
- Never edit a tool while a run of it reads it. Windows refuses to write a file another program has
  mapped: write beside, then replace, or try again a second later.
- What made it fast: a small compiled kernel for the distance fields, cells only where a stone is,
  bits for lines of sight. Nineteen buildings fell from 4.9 hours of stages to under 10 minutes.
  What is left long: rigid bodies, one core, 25 to 170 s a heap.

## What a mesh must be

- **Drawn shells**: build each part as a dynamic mesh with Geometry Script and copy it to a Nanite
  static mesh, one material slot a matter. The proof building's 15 parts took 40 s. Laid, it is 14
  parts, 47 pieces of furniture and 11 lights, in 4 s.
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
- **Faces**: every closed body wound to look out, measured before the import ([checks](checks.md),
  3). The first picture of a bay, from both sides, is the engine's own proof.
- **Sharp edges share no point.** A body whose points are all shared averages its normals and rounds
  each arris over centimeters: split the points where two planes meet.
- **A pivot moves at import, and the axes may turn.** One importer set the pivot at the middle of
  the foot. Read the foot and the facing on the imported mesh, on all three axes; never place a
  piece at the spot it was modeled round.
- **The yaw follows how the points came in.** A place is laid with X = 100 x north and Y = 100 x
  east (page `grey-walk` of scenario-unreal-sites, 1): east 10, north 20 is X 2000, Y 1000. Every
  skill of this family lays so. A site laid with X = 100 x east and Y = -100 x north, where the same
  spot is X 1000, Y -2000, is as true but stands a quarter from it. Never mix the two in one world:
  turn that site to these axes (new X = -Y, new Y = X, yaw + 90) before a building is laid in it. A
  mesh whose own `(x, y)` were swapped to `(y, x)` takes the yaw `-turn_deg`. One drawn with z up
  and written to glTF or OBJ by a usual exporter comes in with its y negated instead: it takes
  `90 - turn_deg`. The two stand alike to the centimeter (worked out on an L of two arms). Read
  which one yours is on that L, once for each importer; the wrong one stands a quarter from its
  rock.
- **Say how much Nanite may simplify.** An import had halved the triangles of carved rock before
  anybody looked; the count after the import is read beside the count sent.
- **One mesh a part.** Each wall, each deck, the stair, the hearth, the frame and each roof slope is
  its own mesh. A new kind of part is declared where the shell opens it. Lumen captures a mesh from
  a few cards, 12 by default, so a room inside one mesh has no card facing its inside. To check a
  part, open the Surface Cache view: the level viewport's View Modes menu, Lumen, Surface Cache.
  Pink means no coverage and no bounced light ([`sources.md`](sources.md)). The page gives no
  console command for that view, only `r.Lumen.Visualize.CardPlacement 1` for the cards. From a
  script, `r.Lumen.Visualize 5` is the value its own help in 5.8 names Surface Cache Coverage
  `[not yet built]`.

## The speed of a laying

Read where the time goes in the engine's log before touching anything. 628 meshes had taken 2,733 s:
1,187 to build each mesh **twice**, 603 waiting after each build, 317 reading files, 299 sweeping
memory, 282 reading the folder again, 32 to save. What brought 51 meshes from 246 s to 63, nothing
different in them:

| Rule                                                                                                            | Reason                                                                                                          |
| --------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Tell each mesh its Nanite and build settings **before** its first build                                         | An importer that builds with its own settings, corrected after, builds twice                                    |
| Bring meshes in **by lots** (48 files or 128 MB): one import, one build together, one sweep of memory, one save | Every wait is paid once a lot. A lot is stamped once saved, so a laying that is cut goes on from the next       |
| Know a mesh by its name, which holds the hash of its file                                                       | No folder is read again; two buildings share a stone; a stock made again changes nothing under another building |
| Write the poses and numbers of the instances as **one array**                                                   | 0.02 s for 20,000 stones, 0.34 one by one                                                                       |
| The key is the data, the place, the ground and a **method number** raised by hand when what is laid changes     | A key on the text of the code laid everything again for a line said otherwise                                   |
| Save a building when it is laid, and stamp it; while the stamp holds, do not open it                            | Three buildings kept in 0.4 s, no actor loaded                                                                  |

- **What makes or plans keys on its code; what lays keys on its method number.** Both faults were
  paid for: a plan's key that forgot its scripts left an old wall standing, a laying's key that held
  them laid everything again.
- **Make before the lock**: a laying of 4,331 s had been the making of 23 buildings inside the
  editor. No mesh was built in them.
- **A laying needs no renderer, a material does.** Under `-nullrhi`, meshes, instances, collision
  and the saved level came out whole (5.9.0, macOS), but `recompile_material` refuses. Save the
  material without compiling it, then compile it in the first run that has a renderer, before any
  picture. For a commandlet, the engine's error names `-AllowCommandletRendering`.
- **Read the saved level back in a run of its own**: pieces, places, triangles, winding. There, a
  line trace may miss a floor that stands: 24 points of a route were missed, then found when asked
  again (cause not proved). Ask twice, then let the walk in the game decide.
- Let a run name the buildings it lays. What is left to gain: the files of a lot are read one after
  the other.
- Compare the two ways on one wing, mesh by mesh (triangles, bounds, material, settings, size on
  disk) and component by component, before the old way goes.

## One road for all that is laid

- **Stones, wood, plants, glass with its light, statues go through one door**: one thing kept by its
  stamp and its key, or laid in the place of what stood. A road a trade makes as many rules of what
  is kept, swept and taken off. A building without glass or plants lays as if they did not exist.
- **What is on the disk costs almost nothing to lay again**: a church of 373,447 pieces with its 43
  windows took 560 and 731 s new, 111 s on its true ground with no new mesh, and under a second when
  asked again unchanged. So bring meshes in on a trial, then lay for good.
- **Before a common trade is opened, lay what stands made and checked.** One line in a shared trade
  makes every building due, and nothing can be laid until all are made again: a burial ground ready
  to lay waited for that.
- **Every solid timber and every landing has a box a body meets.** Boards laid without collision
  over a hole of 4 to 7 m were deadly falls; a mesh that comes in without collision stops nobody
  whatever its setting says. Paving over a meter up with no box under its middle gets its own
  mesh's: 16 were missing in one church, and 424 of 932 points of its heights were walked before,
  932 after.
- **A laying whose report names nothing has laid nothing, even when it says OK.** Read the names,
  and count them against those asked: one building that a list did not name was left out in silence,
  and a run started with no step played another step. A material made again may be told nowhere:
  look at the hour of its file.
- **Take off by tag and by class, never by a tag alone, and never a Landscape.** Tags share letters:
  a painted layer of the ground had in its tag the name of a building's plants, and a whole laying
  took two grounds away.
- **Test the taking off as well as the laying**: a building said not laid must leave the map with
  its plants, glass and boxes. Until it has been run, say that it has not.
- Keep the eyes of a picture with the picture, in a file: views kept nowhere could not be taken
  again.
- A copied building keeps the order of its files' dates, or its pictures show what is never laid.

## What is told to the others: `built.json`

Ground, snow, water and air read what **stands**, never the plan. So one file a place is written
after the last piece is made, broken and aged, and again when one moves. Meters on the map, up from
its zero; `axes`: `[east, north, up]`. A tool can write all of it from the pieces alone: fill each
with points a hand apart and ask the columns over the ground (O: doors to 0.15 m, eaves to 0.1 m).

| Field                     | Is                                                                                                                                                                                                                                    | From                                           |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| `id`, `footprint`, `feet` | The outline of what touches the ground, turned as it stands; of what spans, its outline from above, and `feet` for what touches. Slabs one walks on are not in it; a wall round a court is cut open, so that the court is no building | The lowest pieces, not the walls' middle lines |
| `floor_m`, `foot_m`       | Top of the floor or of a deck; the lowest and the highest underside of what is in the ground                                                                                                                                          | Floor and footing pieces                       |
| `under_m`                 | The lowest underside of what spans: a deck, a gallery                                                                                                                                                                                 | Beams, or an arch's crown                      |
| `doors`                   | `at` (the middle of the sill, its top), `looks_deg` (a bearing, outward), `width_m`                                                                                                                                                   | The door's own frame                           |
| `eaves`                   | `line` (the edge, not the wall; its third number is its height), `out_m` past the wall, `drips`                                                                                                                                       | scenario-unreal-timber                         |
| `covers`                  | `true`: dry under all of it, out to the eaves; `false`; or the outlines that are dry                                                                                                                                                  | Rays up, from what is left of the roof         |
| `piers`                   | `outline` where the water cuts it, `foot_m`, `nose_deg` (the bearing its point looks to)                                                                                                                                              | scenario-unreal-stone, scenario-unreal-timber  |
| `paving`                  | `outline`, `top_m`, one line a tread of 6 cm where it climbs; `held` and `why` for a step, a curb, a quay's edge                                                                                                                      | scenario-unreal-stone                          |
| `heaps`                   | `outline` of the last stones, `top_m`, `of`, `from`                                                                                                                                                                                   | scenario-unreal-ruins                          |
| `smoke_at`                | Where the smoke of a fire that burns today leaves the building: the top of its stack or, with no stack, the hole in the roof. Never the hearth inside. Left out, no fire burns                                                        | scenario-unreal-timber                         |

- **From the plan's frame** (x along the front, y inward): the front looks to the bearing
  `180 - turn_deg`, and a direction `d` of the plan to `90 - d - turn_deg`.
- From a piece as laid: north = X / 100, east = Y / 100 (X 2000, Y 1000 is east 10, north 20). Read
  the pieces, or the poses given to them.
- Hold it: the foot is under the ground at **every** corner, the floor over it at each door; a door
  of the plan that fell or was walled up is not in the file.

## Cost of a frame

- **On a quiet machine alone, never beside a render or another job**: the figure is false (making
  times doubled beside an editor and two trials). Say in the run's name that it measures cost.
- Shown, hidden, shown, hidden, on a warm game, after the shaders have compiled; medians and the
  99th hundredth. Each state is measured between two unchanged ones: their gap is the noise, and
  nothing under it is a result. Judge a lever on the same stills before and after.
- **The profiler's own window is off**: left open, it was drawn in every frame, 2.1 ms.
- A camera that moves, as well as one that stands: a moving one draws shadow pages again.
- Read a lap by its stretches, not by its median alone: another program on the card makes every pass
  grow at once, those whose work never changes too.
- **The ray tracing scene is paid for every instance present**, wherever one stands: compact it
  (`r.RayTracing.Scene.CompactInstances=1` with a margin: -0.6 ms on a street of 694,000 stones),
  and take far components out of it past the reach of an eye.
- **Lamps with a shadow are dear**: fifteen in one hall took 7.9 ms of a frame of 16.9.
- What hides the land behind costs less than nothing: read by pass (ray tracing scene, shadows,
  base) before saying a price.
- A cold run that compiles tens of thousands of shaders once hung the card 18 s after entry; cause
  unknown. Warm the cache before a run that matters.

## What an offline picture cannot say

| It shows nothing wrong, and the engine does                                                                  | Look for it by                                                                                                         |
| ------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| A mesh wound inward, or a skin with one side                                                                 | Net area of a closed mesh is nil; faces against normals **in the file**                                                |
| Light through a vault                                                                                        | The lime drawn alone along the sun (page `spans` of scenario-unreal-stone, 4), then the engine, from inside, two hours |
| A mirrored plan or a sun in the wrong frame                                                                  | One asymmetric view                                                                                                    |
| Trees, rocks, plants, the place's own shade                                                                  | The gray walk                                                                                                          |
| A color written in a vertex, bent by the engine's mesh builder (read it back with a power of 2.2, alpha not) | Wear too strong or too weak everywhere at once                                                                         |
| Collision                                                                                                    | A strict walk, feet and points read                                                                                    |

Say of every result: **in the game**, **offline**, or **estimate**. An offline proof passes for a
game proof within two hand-overs unless it is written.
