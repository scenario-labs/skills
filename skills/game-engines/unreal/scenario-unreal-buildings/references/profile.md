# The profile: constraints as a configuration

One small file, written before any plan, that says who walks here and what he needs. Every check of
these skills reads its numbers **there and nowhere else**. A page gives the reason of a constraint
and one project's figure as an example; it never sets a number for everybody.

**Status.** The fields `body`, `camera`, `fight`, `way` ran as one file read by a plan, its checks
and a camera check, offline, on one underground complex and one ship (Unreal Engine 5.9 project).
The fields `entered`, `engine`, `frame`, `worn`, `eyes_m` gather what the pages asked one by one: as
one file they drove a house and a gatehouse, offline, by testers who had no project to read: body
and arm were written from memory or from the sample, and said so. The form of an exception, below,
is written from the second one's need and has not run as a tool.

## Rules of the form

- **Null or absent means "not judged"**, never zero, and the report lists what was not judged. A
  film with no walker leaves `body` null; a visit leaves `fight` null; a view from above has no arm.
- **Read, never guessed.** Body and camera are read on the project's own character; a field may name
  the file that holds it (`"read"`) instead of copying it. A test holds the copy equal where a copy
  is needed.
- **One profile a project**, frozen with the first site that is accepted. A change of it makes every
  check run again, and nothing be built again by itself.
- A single building may narrow it (a crypt meant to be tight): the
  [exception](#a-building-that-the-profile-would-refuse) is written in that plan with its reason,
  never in the profile.
- Taste is not here (proportions, colors: [style-sheet](style-sheet.md)), nor is what the trades can
  lay (their pages).

## The fields

| Field            | Meaning                                                                                                                    | What reads it, and why                                                                                                                                                                                                                                     |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`, `what`     | The project in one line: game, visit, film; solo or several                                                                | The person who reads a report                                                                                                                                                                                                                              |
| `body`           | `radius_m`, `tall_m`, `step_m`, `jump_m`, `leap_m`, `fall_m`, `speed_m_s`, `slope_deg`, `swims`                            | Doors, headroom, stairs, traps, closed rings. `leap_m`: the farthest reach by jump and dash. `fall_m`: the highest fall survived (traps, lofts). `speed_m_s`: the pace on foot (stairs, time of a way). If `swims` is false the bed of the water is ground |
| `camera.kind`    | `third`, `first`, `above`, `none`                                                                                          | Whether rooms are sized for an arm, a face, or a missing roof                                                                                                                                                                                              |
| `camera` (third) | `arm_length_m`, `shoulder_offset_m`, `pivot_height_m`, `probe_m`, `yaws`, `pitches_deg`, `cut_m`, `shut_m`, `inside`       | The arm swung at each point ([checks](checks.md), 4). `cut_m`, `shut_m`: under what length a view counts cut, shut. `inside`: null, or a shorter arm the game **really** takes in small rooms, with its own `cut_m` and `shut_m`                           |
| `fight`          | null, or `circles_m` by kind of group (each a **radius**), `hang_m` (what hangs stops higher), `most_cut`                  | The free ground and the share of views that may be cut there                                                                                                                                                                                               |
| `way`            | `wide_m`, `narrow_wide_m`, `high_m`, `stair_wide_m`, `door_wide_m`, `door_high_m`, `door_deep_m`, `most_cut`               | Ways, turns, doors. `door_*` are those of a **main way**, not of every door. `door_deep_m`: a deep arch is a tunnel to a camera                                                                                                                            |
| `entered`        | `all`, `named`, `none`: which bodies have rooms, light, furniture, a walk                                                  | A building only seen costs a shell                                                                                                                                                                                                                         |
| `eyes_m`         | The distances it is judged at, the nearest first                                                                           | Detail is spent where an eye comes; far is judged as hard as near                                                                                                                                                                                          |
| `engine`         | Name, version, geometry, light, what is switched off                                                                       | Which pages apply as they were proved                                                                                                                                                                                                                      |
| `frame`          | Target in ms, resolution, machine, the share buildings may take, shadowed lights a room, disk and memory if they bind      | Piece counts before a making ([unreal-runs](unreal-runs.md))                                                                                                                                                                                               |
| `worn`           | `state` (`new`, `lived_in`, `worn`, `abandoned`, `ruin`), `years`, `nature` (`none`, `edges`, `taking_back`), `people_now` | Aging, growth, ground. It is the world's default; a building says its own years                                                                                                                                                                            |
| `language`       | Units and language of names                                                                                                | Reports                                                                                                                                                                                                                                                    |

## Two examples

A third-person action game: [`assets/sample/profile.json`](../assets/sample/profile.json). Its
figures are one project's.

A film with no walker, seen from the street alone (never tried):

```json
{
  "id": "street_film",
  "what": "a film: one street at dusk, nobody walks but actors on marks",
  "body": null,
  "camera": { "kind": "none" },
  "fight": null,
  "way": null,
  "entered": "none",
  "eyes_m": [4, 12, 40],
  "engine": { "name": "Unreal Engine", "version": "5.9", "geometry": "nanite", "light": "lumen" },
  "frame": { "target_ms": null },
  "worn": { "state": "lived_in", "years": 60, "nature": "edges", "people_now": true }
}
```

## What is worked out from it

- **An entered room, third person: one rule, its share of cut views**, over the floor the body can
  reach. At most `way.most_cut`; where one fights, `fight.most_cut` inside the circle. No side in
  meters passes a room by itself.
  - **To draw it the first time**: a square room is cut at 30% when its side is about **3.6 times
    `cut_m`** (8 m for 2.2). At 6 m it is 39%, at 4.6 m 53%: "the arm and the body at each end" only
    lets the arm stretch in the middle. The arm's own length hardly counts, `cut_m` does (computed
    on empty boxes, offline, with the sample's camera).
  - **That holds only under a ceiling higher than
    `pivot_height_m + cut_m x sin(the steepest pitch at which the arm rises) + probe_m`** (the view
    looks down, the arm goes up; `pitches_deg` is the view's pitch, so -35 there): 2.9 m for a pivot
    of 1.5, a cut of 2.2 and 35 degrees. Lower, every view of that pitch is cut, a third of them
    all, and no width passes: 8 m is then cut at 55%, 10 m at 50% (computed on empty boxes; a room
    of 5.3 by 8.9 m under 2.3 to 2.7 m gave 58%). Posts and a stair in the room add some 3 to 5
    points. Ask the ceiling before the side; under a low one the cure is the arm `inside`, or a room
    seen from the door.
  - **A room that must stay small** is an exception in its plan: its share, the reason, the cure.
    What cures: a larger room; a stove or a table moved out of the middle (a stove cost 5 points);
    the arm `inside`. What does not: taking a roof off the camera's channel, where the walls are
    what cuts (no point won in a room of 5.7 by 5.3 m open to its roof). Never pass a room by
    lowering `cut_m` alone.
  - First person: the trade's own least side.
- **Least door on a main way** = the larger of the body with its margin and what `way.door_*` says.
  **A side door** (a guard's room, a store) takes the body and as much again: about 1.4 m for a body
  0.68 wide, higher than the arm's rise (reasoned). A narrower one that a survey gives is an
  exception.
- **Free floor inside an entrance** = the arm's length, as wide as the door.
- **Headroom under a stair or a beam** = the body, plus the arm's rise where a camera follows.
- The catalog's `rules.json` keeps figures of comfort and of trade (a stair's rise, a joist's span).
  Its `player`, `door` and `room.camera` are to be written from the profile. The sample house is
  older than this form: its `player` agrees with the sample profile, copied by hand.

## A building that the profile would refuse

Most small historic buildings have rooms of 2 to 4.5 m and doors under a meter. The profile refuses
them for a third-person arm, and is right to. **Never falsify the plan to pass** (a room drawn
larger than it is told, a door measured at its splay), never loosen the profile for everybody, never
switch the check off. Constraints are a configuration, so an exception is data too:

```json
"exceptions": [{"where": "side_room", "field": "way.most_cut", "limit": 0.55, "measured": 0.49,
 "why": "the surveyed rooms are 2.2 to 4.5 m", "source": "the survey", "cure": "none without falsifying the survey", "accepted_by": null}]
```

- **One field, one place, one limit.** The check runs as before, against that limit, prints what it
  measured, and still refuses past it. The camera's share, the door's width, the headroom and a
  stair steeper than the sheet's comfort are four exceptions, not one. A shorter arm `inside` keeps
  the two shares of the arm that `cut_m` and `shut_m` were, unless the owner says others.
- It is asked for with a source or a reason of the place, and `accepted_by` stays null until a
  person who owns the profile says yes: a report lists those that wait.
- **What nobody may except**: a body that does not pass, a trap, a fall, a piece that hangs.
- **More than a third of the entered rooms excepted is no exception**: the rule then judges nothing.
  Choose one and say it once, in the sheet: the arm `inside`, if the game really takes it; rooms
  seen from the door and not entered (`entered`: `named`); or the whole building drawn larger by one
  factor, written beside the surveyed figure. The one case apart is a building of two entered rooms:
  its smaller room may be excepted, never the main one.

## When the request says nothing

Unattended, never wait: read the project's character and config; else take the engine's third-person
template as found in the project; else write null, and say in the report which checks were silent.
When the question itself is the camera and only the arm is given, take the sample's pitches,
`cut_m`, `shut_m` and share, and say that they are another project's. `fight` is null unless the
request or the design speaks of fights. Show the profile back in one screen, with what was assumed.
