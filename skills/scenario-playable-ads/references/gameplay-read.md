# Read the gameplay before building

Do this pass on every build that starts from a recording, after the contact sheet and before any art
or code. Write the result in `analysis/brief.md` under the seven headings below. A build that skips
it copies the look of the game and misses how it behaves.

Read motion from a dense sheet of the chosen stretch, not from the 4 fps contact sheet:

```bash
S=12
E=17 # the stretch to read, in seconds
ffmpeg -ss "$S" -to "$E" -i intake/gameplay.mp4 \
  -vf "fps=6,scale=270:-1,tile=6x5" -frames:v 1 "analysis/dense_$S.png"
```

One sheet holds 30 frames, so 5 s at 6 fps: make one sheet per 5 s of the section. Crop to the
action first (`crop=w:h:x:y` before `scale`) when the objects are small.

## 1. The section

Choose one continuous stretch of the recording, 15 to 40 s long. Write its time range and the
reason.

- **Too complicated:** the busiest level, special routes or props (a pipe, a teleport), more than
  about three kinds of object to learn, several screens.
- **Right:** the first real level after the tutorial, or level 2. It holds the core verb, one clear
  rise in stakes and the payoff.
- **Too boring:** a tutorial with a hand on every move, a stretch where nothing grows, threatens or
  pays off, the same action repeated with no change.

Test both sides:

- **Not too complicated:** a stranger could say what to do after 2 s of the still frame, and every
  object in it has one job you can state.
- **Not too boring:** something visibly changes at least twice inside the stretch (the crowd
  multiplies, a new piece arrives, the board clears, a boss walks in), and it contains the
  recording's best moment or leads into it.

If the simple level has no such moment, keep its layout, borrow the one best moment from a later
level, and name it in the brief.

## 2. The objects

One row per thing on screen in the chosen section: what it is, its job, and whether the ad needs it.

| Object      | Job in the game                  | Moves? | In the ad                      |
| ----------- | -------------------------------- | ------ | ------------------------------ |
| cannon      | fires units while held, slides   | player | yes                            |
| purple gate | multiplies each unit that passes | static | yes                            |
| barrel      | explodes and breaks the bridge   | static | no: its effect is out of scope |

An object with no job in the ad is removed. Never keep it as decoration that looks interactive, and
never invent a new job for it.

## 3. How things move

For each moving object, write numbers, not adjectives:

- **Speed:** how far it travels in a second, as a fraction of the screen or of the road.
- **Path:** straight, an arc under gravity, along a lane, steered toward a target, spreading out.
- **Forces:** does it fall, bounce (the second bounce's height against the first), slide, stick,
  float, pile up, get pushed by others?
- **Start and end:** where it appears (out of a muzzle, from the screen edge, from under a cover)
  and how it leaves (pops, shrinks, falls off, flies to a counter).
- **Crowds:** do units keep their distance, overlap, or flow around obstacles?

## 4. What hits what

List every pair that interacts, what the recording shows at the moment of contact, and where the
contact happens (feet, center, edge).

| A         | B           | At contact                  | Where                  |
| --------- | ----------- | --------------------------- | ---------------------- |
| blue unit | red unit    | both pop, one for one       | bodies touch           |
| blue unit | purple gate | passes through; three leave | the gate's ground line |
| any unit  | rail        | cannot cross                | the rail's foot        |

Also write what never touches: what passes over or under what without interacting. A pair missing
from the table that meets in the build is a bug (units walking over a solid prop, shots passing
through a wall).

A contact the recording never shows but the ad needs (a hazard reaching the hero, for the losing
path) follows the game's own logic ([build-lessons.md](build-lessons.md#places-props-and-physics)).
Write it as a row marked "not shown", with the outcome the game's rules establish (health, a shield,
the round). When nothing shows them, write the outcome as an assumption (the losing path assumes it
costs the round) and list it in `notes.md` as an open question.

## 5. The camera and perspective

- **View:** top-down, side-on, three-quarter from behind, isometric. One line.
- **Vanishing point and horizon:** extend two parallel edges of the ground on a frame until they
  meet, and write the coordinates. Everything drawn in code leans toward that point. In a top-down,
  side-on or isometric view the edges stay parallel: write "parallel projection" and keep drawn
  objects parallel too.
- **Scale with distance:** measure one object near and far (a unit at the bottom of the road and at
  the top) and write both sizes. The build scales by the same curve, and speed on screen shrinks
  with it.
- **Ground contact:** where each object's feet sit and where its shadow falls, so nothing floats.

A generated plate drifts from the recording (a wider road, a higher horizon). Measure the vanishing
point and the ground edges again on the plate, in plate pixels. Scale the recording's near and far
sizes by the plate's ground width at the same depth, and build on those numbers.

The same look at the camera answers the 3D decision point in SKILL.md: write the answer here.

## 6. In front and behind

List the layers from back to front as the recording shows them, then the rules for things that move
between layers.

- Fixed order: background, ground, ground markings, shadows, objects, effects, HUD.
- **Sort objects by their ground line,** the lowest point where the object touches the ground. The
  one lower on screen is in front. Never sort by the sprite's center or top.
- **Occluders:** anything a unit can pass behind (a pillar, a gate's bar, a bridge) gets a ground
  line too, or is split into a back layer and a front layer (a container, a tunnel mouth).
- Write the cases the recording shows: "units pass in front of the gate posts and behind the gate's
  top bar".

## 7. Check the build against the frames

After the first playable build, before any polish:

1. Run the checks in [build-lessons.md](build-lessons.md): every walker steps (at least two frames,
   a bounce per footstep, cycles offset in a crowd), and "Places, props and physics", with the
   footprint overlay saved as `analysis/placement.png`.
2. Pick three to five reference frames from the chosen section: the hook, mid-play, the busiest
   moment, the payoff. Map each to a storyboard frame with `COMPARE` in `qa_bot.py`, so `qa.py`
   writes them side by side in `qa/storyboard_vs_real.jpg`.
3. Compare in this order: layout (is everything where it is in the frame), sizes (near and far),
   depth (who covers whom), then color and detail.
4. Play one interaction from each row of the collision table and one mover from section 3, and
   compare with the dense sheet. A row marked "not shown" has no frame there: check it against its
   written outcome instead, and keep its open question in `notes.md`.
5. Fix what differs, or write in `notes.md` what differs on purpose and why.
