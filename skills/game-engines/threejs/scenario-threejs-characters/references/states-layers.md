# States, layers and weight

The mixer samples clips. It has no masks, no layers and no memory of what is on screen. `Layers`
adds all three.

```js
import { Layers, Weight, reaction } from './scripts/layers.js';
const layers = new Layers(hero, { idle, walk, run, slash }, { events: { slash: [[0.66, 'hit']] } });
const weight = new Weight(hero);

function step(dt, speed, velocity) {
  for (const e of layers.update(dt, speed)) if (e === 'hit') { onHit(); layers.pause(0.07); } // film or scene without a simulation: the clip decides the hit
  weight.update(dt, velocity); // lean into speed changes, settle late
}
// layers.play('slash')      whole body at rest, torso only while the feet walk
// weight.land(fallSpeed)    at touchdown
// layers.react(flinch)      const flinch = reaction(hero, { spine1: [-14, 0, 0], neck: [-10, 0, 0] })
```

**In a game, the simulation decides the hit**, in ticks, and the clip follows it: see the reference
on feel in `scenario-threejs-games`. Events of the clip then drive only sound, trails and dust.

**The same action requested twice**: call `layers.play('slash')` again. The second one gets its own
action and starts from the pose on screen, 6.5 cm at most in a frame instead of 22.
`layers.actions('slash')` lists them. Do not clone the clip under a second name.

## What decides each choice

| Case                                    | Do                                                                           | Measured                                                                                    |
| --------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Fade interrupted by another             | Start from the weight on screen, fade by hand                                | Hand jumps 4.6 cm, against 19.5 with `fadeIn` and `fadeOut`                                 |
| Walk and run                            | One phase, driven by distance, left foot on left foot                        | 5.5 cm of drag, against 83 in opposite phase                                                |
| Attack while running                    | Clip split by bones: legs keep running, chest put back where the attack aims | Tip 1 cm off, against 4 without the chest, 22 with the whole body, 35 with an additive clip |
| Flinch, breath, nod                     | Additive, `reaction()`, 5 to 15 degrees                                      | 13.8 degrees at 0.07 s over a run, feet moved 0.00 cm                                       |
| Jump, dash, dodge                       | Controller moves the capsule, clip stays in place                            |                                                                                             |
| Clip too long or too short for the beat | Change its rate by 10 to 15% at most, then cut it or make another            |                                                                                             |
| Climb, vault, finisher                  | `rootMotion()`: the clip moves the capsule, the controller waits             | Hips on the original path to 0.00 cm                                                        |
| Turn clip                               | `rootMotion(..., { turn: true })`: the clip turns the capsule too            | 177 degrees in 1.5 s, joints on the original to 0.00 cm                                     |

```js
import { rootMotion } from './scripts/layers.js';
const turned = rootMotion(hero, slash, { turn: true }); // at load. Play turned.clip
function travel(body, t0, t1) {                         // body: what the capsule moves, facing +Z. Between two frames of the clip
  const d = turned.delta(t0, t1);
  body.position.add(d.applyQuaternion(body.quaternion));
  body.rotateY(d.yaw);
}
```

- **`speed` is the distance really covered, after collision, divided by `dt`.** Never the stick:
  against a wall it is 0 and the legs stop.
- **Enter the falling state after 0.1 s without ground**, or the legs flicker on every stair
  `[verify]`.
- **An interrupted act goes silent.** Once `play()` replaces it, it fades out and returns no more
  events: a slash cut by a dodge does not hit.
- **Events are crossed, not compared.** Fire when the time passes the mark between two frames.
  `time === 0.66` is never true, and `time > 0.66` fires on every frame.
- **Weights add up to 1 on each bone.** Under 1, the mixer fills the rest with the bind pose: that
  is the flash toward a T-pose.
- **Take off from the foot that is down.** 8 cm of drag, against 81 on the wrong one.

## The trap of the held clip

The mixer writes a bone only when its value changed. A pass that adds to a bone after the mixer
works for hours, then a clip is clamped, paused, or has a flat track. The value is no longer
rewritten and the pass adds to its own result. A landing on a held idle sent the hips 3.8 m under
the floor.

```js
rig.undo();          // restore what the clips wrote
mixer.update(dt);
rig.keep();          // remember it, before any correction
```

`Layers.update()` does this. With a bare `AnimationMixer`, write the three lines.

## Weight in numbers

| Moment                     | Value                                                                                                           | Source           |
| -------------------------- | --------------------------------------------------------------------------------------------------------------- | ---------------- |
| Landing                    | Hips keep falling at touchdown speed and stop in 0.12 s: 8 cm at 2 m/s, 16 at 4, 23 at 7. Back up in 0.8 to 1 s | `Weight.land()`  |
| Knee in a landing at 4 m/s | 83 degrees                                                                                                      | Same             |
| Lean                       | 0.35 of the acceleration over gravity, 17 degrees at most, spread over the spine                                | `Weight`         |
| Hit pause of 0.07 s        | Tip travels 2 cm a frame instead of 15 to 25, then takes off again. Attacker, victim and trail stop together    | `layers.pause()` |
