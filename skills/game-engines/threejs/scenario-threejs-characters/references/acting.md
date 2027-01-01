# Acting, judged on strips

A turntable proves a model. A strip proves a motion. Make one for each action, at full size, before
calling it done.

```js
import { strip, follow } from './scripts/strip.js';
const sheet = await strip({
  renderer, scene,
  times: Array.from({ length: 12 }, (_, i) => 0.4 + i * 0.05),
  seek: (t) => seekScene(t),                        // called in order: step springs and live feet inside it
  views: [follow(hero), follow(hero, { angle: 0 })], // side and front
});
document.body.append(sheet);
```

Use 8 to 12 frames. Space them by 0.04 to 0.06 s for a strike, 0.1 for a walk or a stop, 0.3 for a
gesture. Then capture the page with `tj.mjs`.

## Read it like a supervisor

Go down the list, name each defect with its time, correct the worst three, look again once.

1. **Silhouette.** Is the action readable in black? A hand in front of the chest is lost: turn the
   body or the camera.
2. **Balance.** The hips stand over the foot that is down, or the body is falling on purpose.
3. **Contacts.** Which frame does each foot land on, and does it stay? Which frame does the hand
   arrive on?
4. **Chain.** Hips lead, chest follows, then arm, then tip. If they all peak on one frame, it moves
   like a door on a hinge.
5. **Arcs.** Follow one wrist and the nose across the strip. A corner in the path is an error in a
   key or a pop in an IK.
6. **Hands.** At full size, always. Palm on the object, thumb on the other side, wrist turned less
   than 60 degrees.
7. **Clothes and props.** Nothing through anything. `clashReport()` on every frame, then your eyes
   on the frames it lists.
8. **Eyes before head, head before chest.** A look that starts with the shoulders looks like a
   mannequin.
9. **The end.** Something still moves after the action: scarf, breath, a heel that settles. A frozen
   last frame kills it.

## What a strike is made of

Measured on a sword cut that reads well, seconds from its start:

| Time      | What                                                                                     | Peak                   |
| --------- | ---------------------------------------------------------------------------------------- | ---------------------- |
| 0 to 0.45 | Anticipation: weight goes back, the blade is **held** high before it moves               |                        |
| 0.52      | Hips turn                                                                                | 336 degrees per second |
| 0.53      | Chest                                                                                    | 611                    |
| 0.57      | Tip                                                                                      | 35 m/s                 |
| 0.65      | Contact: event, sound, pause of 0.07 s. In a game, the tick of the simulation decides it |                        |
| 0.72 on   | Follow-through past the target, then a slower recovery                                   |                        |

A trail needs 4 steps between two frames, a hit test 8: at 35 m/s the tip travels 58 cm in one
frame.

## A scene with intent

One sentence first: who, what they want, what is in the way, what changes. "A mail courier reaches
the top, reads the envelope, sees how low the sun is, and runs." Each verb is a beat with its own
pose and its own shot.

**One continuous take, made for that scene.** Three.js plays a performance, it does not act. So the
movement comes from a capture of someone who does these beats, from an animator, or from a motion
model that gets the whole scene in one request (`scenario-3d`, several takes, keep the best). Weight
lives in the transitions.

- Never glue takes inside a shot. Two takes may meet where the camera cuts, or in the fades of a
  game between loops.
- Never slow, stretch or reverse a gesture to make it say something else. A woman who waits and
  lifts her hand, slowed to 0.42, does not read a letter. Built that way from three good captures of
  one actress, a scene passed every check on feet, knees and contacts, and the first person who saw
  it called it clumsy.
- A library take is for what it shows: walk, run, wait, turn, sit.
- No take for the scene? Change the scene. Show the walk in one take and tell the rest with close
  shots, or ask for the capture. Say which one you did.
- Code may add what no take carries: gaze, blink, breath, fingers closed on the real object, cloth,
  feet planted. Each one small.
- Hold what must be read. Two seconds on a letter, half a second on a look.
- Cut on the action, on the same foot. Reset springs and live feet at each cut.
- Give the character one thing to touch besides the ground: a post, a rail, a letter. One true
  contact sells the place.
- A second living thing that reacts (a bird that leaves when she runs) says more than an expression
  a closed face cannot make.
