# Room for the body, the camera and the fight: a configuration

The same courtyard is right for a visit and wrong for a fight in third person. So the site asks the
project's **profile**, and each check is on or off by it.

**Status.** The measure of section 3 was run offline on one underground complex and one ship; the
plan was made larger and measured again. Its way of measuring was then compared with the engine's
own spring arm (Unreal Engine 5.9), at the same points: five open lanes and two empty rooms agree
within 2 points of the share cut. No whole site has been compared.

## 1. What a site reads in the profile

The whole form is the page `profile` of scenario-unreal-buildings. Without that skill, write these
fields; **null means "not judged", never zero**.

| Field                                                                                           | Meaning                                                                                                                                           | One project's figure                      |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| `body.radius_m`, `tall_m`, `step_m`, `jump_m`, `slope_deg`                                      | Read on the project's character, never guessed. `slope_deg`: the steepest ground it walks; null until somebody has read it, never a value to copy | 0.34, 1.8, 0.45, 1.1, 46                  |
| `body.fall_m`, `speed_m_s`                                                                      | The highest fall it survives, for the traps; its pace on foot, for the time between two things. Null until read                                   | none given                                |
| `camera.kind`                                                                                   | `third`, `first`, `above`, `none`                                                                                                                 | `third`                                   |
| `camera.arm_length_m`, `probe_m`, `cut_m`, `shut_m`                                             | The arm; the radius of its probe's ball; under what length a view counts as cut, as shut                                                          | 3.2, 0.14, 2.2, 1.2                       |
| `way.wide_m`, `high_m`, `stair_wide_m`, `door_wide_m`, `door_high_m`, `door_deep_m`, `most_cut` | A main way and its share of cut views                                                                                                             | 5.0, 4.5, 5.0, 3.6, 4.0, 2.0, 30%         |
| `way.narrow_wide_m`                                                                             | A way for the curious                                                                                                                             | 2.2                                       |
| `fight`                                                                                         | null, or the free circle of each kind of group, the height over it, its share of cut views                                                        | Radius 8 m a group, 11 an elite; 4 m; 10% |
| `entered`                                                                                       | Which bodies are entered                                                                                                                          | those the plan names                      |

**Why each**: a door wide enough for the body closes the view when an arm of 3.2 m follows it; a
ceiling under the arm's rise throws the camera on the player's back; a circle free over the knee
lets a group surround and a player roll away. In first person a doorway of 1 m is enough. From
above, roofs must open or fade, and the free height means nothing.

## 2. From the profile to the plan

- **A room that is entered** is judged by its share of cut views (3), at most `way.most_cut`. To
  draw it: a square room is cut at 30% when its side is about 3.6 times `cut_m`, 8 m for 2.2. At 4.6
  m, where the arm just fits, it is cut at 53% (computed on empty boxes), and only under a ceiling
  higher than the pivot + `cut_m` x sin(the steepest pitch at which the arm rises, the view looking
  down) + the probe, 2.9 m for a pivot of 1.5 and 35 degrees: under a lower one no width passes. A
  small room is an exception the plan names, with its share, its reason and its source: one field,
  one place, one limit, still measured (page `profile` of scenario-unreal-buildings). A small
  historic building is never drawn larger in silence to pass.
- **A lane that is narrow in the place it is taken from is the same exception**: give the true width
  first, its share of cut views at that width and at one or two larger, and separately the share
  **behind a walker who follows it**, which is what is seen most (a straight open lane between two
  bare walls, body anywhere across it, arm 3.2, `cut_m` 2.2, probe 0.12, 24 yaws, pitches -35, -10
  and 15: 61% cut all round at 2.4 m, 46% at 3.0, 38% at 3.6, 31% at 4.2, 27% at 5; next to nothing
  behind a walker in the middle; computed; the engine's own arm gave these five shares within 1
  point). The ball of 0.12 is that measure's; yours is the profile's `probe_m`. Then the person
  chooses. Never widen it in silence, never carry over the 5 m of the example.
- **A fight** is a disc (its **radius** is given) free of everything over the knee, chips and plants
  strewn later included, sight between fights, and an outer reserve on **every** side, the far side
  too. A loop that brings two groups together, or that ends behind the attacker, is not a retreat. A
  detour that frees the floor may put the pursuit across a road.
- **Plan both sizes of a way**: the main one, and the narrow one for the curious. Width at the
  turns, over the whole body, not at the middle line.
- A narrow or dark passage is allowed where the plan says it is meant (a squeeze before a hall). Say
  it: a check left silent by accident is a fault.
- **Large is cheap in gray.** One set of rooms grown so (great hall 40.8 x 19.6 m to 54 x 35,
  galleries from 3.4-4.8 m to ways of 5 and galleries of 8) saw the views cut fall from 32.2 to 5.2%
  on ways, and from 3.2 to 0.8% in fights.

## 3. Measure the camera, offline

**Write each limit, and where it comes from, before the first measure.** A limit changed after a
result is said in the report, with the old one and the reason.

At each point of the ways and of the fights, swing the arm as the engine's spring arm does: from the
pivot to its end over the shoulder, with the probe's ball, at 24 yaws and 3 pitches (one looking
down on a fight, one of a run, one looking up). A view is **cut** when the arm stops under `cut_m`,
**shut** under `shut_m`: the character fills the picture. Give the share by way and by fight, and
the worst points by name.

- Measure on the closed body of the rooms in gray, then **again on the boxes of what is made**: a
  hall once made in stone was cut at 19.7% of its points and shut at 9.0%, far over the marks its
  gray plan had passed (not the same points, so not a strict comparison). Piers, ribs and heaps
  count.
- What has no box (a timber roof, a curtain) is not seen by the check: such a room is told a little
  better than it is.
- A hold or a cellar may stay over the limit when it is short and said: a ship's hold stood at 18%
  cut, 5% shut.
- Furniture that stops bodies and lets the camera through is a choice of the project's collision:
  see `furniture` in scenario-unreal-buildings.

## 4. Closed and shut

- **What must not be passed is proved by flooding, not by eye**: from outside with the gates shut,
  by step, by jump, by a leap from any floor, rail, roof or sill one can get upon. One town needed
  five changes: rails too high to jump on, parapets beside every floor higher than the walk, no
  ragged head low, no sill under a low head, glazed windows.
- A leaded or a broken window is a wall unless the plan says it is a passage.
- **Every shut door has its reason** in the plan: a lamp and a voice, a seal, a stair that fell.
- **Nothing traps**: flood from the way in, on foot and by any fall. Each cell reached must lead
  back.

## 5. What lies under a shelter

A tent, a lean-to, a cart's hood: **what it covers is written in the shelter's own frame, never in
the yard's**. Written beside it, each with its own turn, a bed went through the cloth, and every
later move of the shelter would have done it again.

- **Read the shelter's free floor on its mesh** at the height of what lies there: the cells no
  cloth, pole or post hangs into. The outline of its foot says nothing: a sloping back takes a third
  of the floor at the height of a bed.
- **A shelter is sized by who sleeps in it.** One sold as 2.2 m wide had 1.7 m between its posts at
  the height of a bed of 1.9 m: nothing could lie in it at any angle. Laid a quarter larger, it
  holds the bed.
- The sleeper lies along the ridge, on the shelter's own straw, the head at the closed side if the
  cloth leaves it room: the height over the pillow is read on the mesh too, since a lean-to is
  lowest there. Too low, the head goes where the cloth is higher; the open side looks at the fire,
  never away from it.
- **Check**: no two pieces of a yard one through the other, read on both meshes in cells of 4 cm.
  The body is filled, the shelter is a skin; straw in straw is allowed. A few seconds a yard,
  offline; it refuses.
