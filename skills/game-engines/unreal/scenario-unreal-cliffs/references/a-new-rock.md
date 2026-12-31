# The file of a rock nobody made here

**This page is a way to work.** Two readers who had this skill alone followed it: one made a granite
wall in 23 minutes, one the walls of a red canyon in an hour and a half. What they stumbled on is
mended here. What is untried is marked so.

## The steps

1. **The sheet**, from [reading-a-rock](reading-a-rock.md), with photographs of one true place. Ten
   lines, and the list of _never_.
2. **The nearer file.** Copy `white_limestone.json` for beds, `slate.json` for sheets,
   `massive_sandstone.json` for one thick bed, `bedded_sandstone.json` for thick level beds that
   wear by the grain, `granite.json` for three sets of joints, `columnar_basalt.json` for columns,
   under the new rock's name, into a folder of your own with its masses (`--data`,
   [engine](engine.md)). In the masses, `rock` says the new name. Never start from an empty file:
   the code asks for its words by name and stops on a missing one. Copy `loose_stones.json` beside
   your masses too. **Planes and wear are free of each other.** A sandstone in level beds is the
   limestone's file with the sandstone's `relief`, `arris_m`, few breaks: no line of code. It is
   `bedded_sandstone.json`, and the shortest way to most red walls. **The limestone's `faces` and
   `rails` come with its beds.** `bedded_sandstone.json` has both: nothing to add to a copy of it.
   An earlier version had neither, and was cut both ways. The cutter held the edges it reads under 8
   m either way (which ones: Ruled, in [engine](engine.md)): the longest was 7.7 to 8.0 m in six
   drafts without, 7.2 to 7.9 with. But the edges past 6 m went from 58 to 43, and on the one story
   pictured before and after, in gray at 60 m, the sides of the masses read less as boards. Of one
   story cut to the end, the fine cut drew two edges again, 9.3 and 8.6 m, and mended them itself.
   The draft says its straight edges only for a rock that has `rails`.
3. **The planes first**: the ladder and `joints_deg`, or `planes_deg`. Leave the rest. Draft one
   story, look at 60 m in gray. If the rock is not told apart from the one you copied, nothing
   further will help.
4. **How it stands between its joints**: `masses` ([one bed](massive-bed.md), [blocks](blocks.md)).
   Draft again, at 60 and 15 m.
5. **How it breaks**: `rounds`, `scatter_deg`, `square`, `round_m`. One fine cut, at 3 and 15 m.
6. **How it falls**: `fallen`, and one heap.
7. **Its matter**: `photographs`, `take_out`, `life`, `surface`, `look` and `slope`, all in one file
   copied from `scripts/unreal/rocks/`, seen in the game ([matter](matter.md)).
8. **The rest of the family**: running pieces that nobody could describe, and events apart
   ([mass](mass.md)).
9. **The list of _never_**, read aloud before each picture is accepted.

Change one group of words at a time and keep the picture of before beside the picture of after. A
second seed says whether the good result was luck.

## Which words carry which answer

| Answer of the sheet               | Words                                                                       |
| --------------------------------- | --------------------------------------------------------------------------- |
| Beds, how unequal, which are weak | `ladder`, `partings`, `weather.hair_m`, `masses.tiers_m`, `masses.joints_m` |
| Cleavage or dipping planes        | `planes_deg`, `masses.built`, `breaks.leaves`, `breaks.plate`               |
| Distance between joints           | The `cols` of each mass (width), `masses.crown_m`, `breaks.joints`          |
| Edges fresh and old               | `breaks.round_m`, the dial `softness`, each round's `old`                   |
| How it breaks                     | `breaks.rounds`: sizes and `kinds`; `square`, `oblique`, `torn`             |
| Rain dissolves it, or not         | `weather.runnels`, `weather.pits`; 0 where it wears grain by grain          |
| Blocks at the foot                | `fallen`, and the `sizes_m` of the heap                                     |
| Colors with their place           | `weather.tones`, then the material                                          |

## What the code asks

If a word is missing the run stops, sometimes with an unclear message. A rock in sheets, in one bed
or in blocks may leave `ladder` empty; `joints_deg` is still asked by name where `planes_deg`
replaces it. For level beds:

- At the top: `relief`, `joints_lean_deg`, `blunt`, `ladder`, `partings` if a mass is `parted`,
  `masses`, `breaks`, `weather`, `broad`, `dials`, `fallen` if there is a heap.
- In `weather`: `size_m`, `hairline`, `hair_m` (**at least one level**), `facets`, `broken`,
  `cracks`, `runnels`, `pits`, `chips`, `hollows`, `grain`, `tones`. Set a depth to 0 to remove one;
  do not remove the word.
- In `breaks`: every word of the limestone's file. The code names those that are missing.
- `broad.of` names a folder that holds the height of a real wall. With none, the middle relief is a
  plain noise, and the log says so.

## A massive sandstone

Its file is made ([one thick bed](massive-bed.md)); start there for any rock with few joints. What
the first tries taught, and what holds for the next rock:

- **The masses first.** With the limestone's maker and an almost empty ladder it stayed a limestone.
  It took a maker of its own: unequal prisms at unequal depths.
- **Few breaks.** A third of the limestone's, and none of its hairlines.
- **What is under 5 cm is the picture's.** Layers and honeycomb cut finer than the mesh were waves
  and dashes.

Its matter is in `scripts/unreal/rocks/` ([matter](matter.md)).

## A canyon in red beds

Its walls were made and seen; a gorge of 3.4 km of walls was laid with them on a trial plot, no twin
beside its twin.

A canyon is a stack, so it is not one mass:

1. **Write the stack once**: the beds from rim to river, each with its height, hard or soft, and its
   rock. It holds for both sides of the river, at one level, with one dip.
2. **Each hard bed is a wall of its own.** Its head is the bed's top. A story is hung by its head
   and its ladder starts there, so a hard bed of 25 to 38 m is one story, and one of 60 m is two.
3. **Two stories in one bed** are cut as one (one `bed_seed`, one width, `bed_m` the whole height)
   and named together in the family, so that they are laid as one rock ([mass](mass.md)). The maker
   of level beds does not know how: its ladder starts again at each head, so a bed of its own is one
   story, or leave a named seam out of that file.
4. **Each hard bed with its own ladder and joints has its own rock file.** Two beds of one sandstone
   share their numbers by copy; name them so that nobody mends one alone.
5. **Soft beds are slopes of the ground**, at 25 to 40 degrees. The planner draws them for a plot,
   with their ribs, gullies and cones, and `slope` gives them their matter. The engine makes walls;
   its lean is a few degrees and it cannot make a shale slope.
6. **A hard bed lower than about 22 m** was no great wall for the laying tool of one project. Use
   blocks of the family there, or lower that bound for this place and count again.
7. **The foot of each bed** carries blocks of the bed above, in that bed's color.
8. **The plan is the river's**: outer banks sheer and undercut, inner banks in steps, side canyons
   on the joints. That comes from the map.
9. **Say what is weak.** `causes.py` finds the notch, the brow and the alcove only where the table
   names the weak foot and the tight bed (`weak`).

## A small wall of a rock never made, as a test

One story, one heap, one loose stone; three eyes; nothing more. Show the pictures with no title to
somebody who knows rocks and ask which it is and what happened there. If the answer is the rock you
copied from, go back to step 3.
