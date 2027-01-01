# Creatures: legs, wings, tails

One clock moves the whole body. Legs, back, head and wings read the same phase, each with its own
delay, and springs add what lags. Never animate one joint per clip: the parts are each correct and
the animal looks dead.

```js
import { Walker, Wings, poseFrom, GAITS } from './scripts/creature.js';
const walker = new Walker(
  { root, body: pelvis, spine: [spine1, chest], neck: [neck1, neck2], head, legs }, // legs: [{ key: 'l1', upper, lower, foot, sole }]
  { gait: 'walk4', stride: 1.05, lift: 0.15, ground: (x, z) => height(x, z) },
);
walker.update(dt, { speed, turn });         // air, tuck, crouch, lift and pitch for a leap
```

Keys are numbered from the front: `l1` is the front left leg. Build it in its rest pose, facing +Z,
knees slightly bent the way they bend: the solver reads the direction there.

| Gait      | Feet down                                                    | Use                     |
| --------- | ------------------------------------------------------------ | ----------------------- |
| `walk4`   | 68% of the cycle, hind foot then front foot of the same side | Heavy and calm          |
| `trot4`   | 50%, diagonal pairs                                          | Travel                  |
| `gallop4` | 30%, hind pair then front pair                               | Chase                   |
| `tripod6` | 55%, three feet always make a triangle                       | Insects, walking robots |
| `wave6`   | 80%, one after the other                                     | Slow, crawling          |

All five hold the ground with 0.00 cm of slide, `walk4` and `tripod6` even on hills. `gallop4` gets
the feet right and leaves the back flat, where a real gallop folds and opens the spine: use a clip
for a hero animal, keep it for a herd.

- The body **follows the feet**: height, pitch and roll come from the planted feet through a spring.
  If the feet follow the body, they slide.
- A leg that cannot reach pulls the body down. It missed by 4.4 cm at worst on a walk, 8.5 on a
  landing.
- The back bends from side to side, each bone after the one before. The head stays level: it is the
  last thing an animal lets move.
- Longer legs, slower steps. If it looks like a toy, the cycle is too fast.

**An animal that comes as a file.** Before any code, list the clips it does not have. Halt, start,
standing and turning in place are missing from most packs, and no fade replaces them: a stop by fade
alone drags the feet by 40 to 90 cm. Ask for them, generate them, or give those moments to `Walker`
on the same bones. Say in the plan which ones are missing. Then the same rules as for people: one
phase driven by distance, feet locked once in each clip, corrections undone before the mixer.

A herd drawn from baked bones needs one bounding sphere that holds every frame, and a shadow that
moves with it. `BoneCrowd` does both on `WebGPURenderer`. With `WebGLRenderer`, a vertex shader
changed by hand needs the same change in `customDepthMaterial`, or the shadow stands still.

## Wings

```js
const fold = poseFrom([[shoulder, elbow, [0.3, 0.3, -0.9]], [elbow, wrist, [0.1, -0.12, 0.98]]]); // closed wing, written as directions
const wings = new Wings([{ s: 1, shoulder, elbow, wrist, fingers, fold: { shoulder: fold[0], elbow: fold[1], wrist: wrist.quaternion.clone(), fingers: closedFingers } }], { span: 5.9 });
let altitude = root.position.y;                  // the flight path moves this one
wings.update(dt, { open, flap, cup, effort });   // each frame. cup: pulled forward, to brake
root.position.y = altitude + wings.heave * 0.06; // the body rises while the wings go down. Set, never +=: the animal would drift
```

- Frequency = 5.2 / span^0.75, kept between 0.7 and 9 Hz. A span of 0.9 m gives 5.6 beats a second,
  a span of 6 m gives 1.4.
- The downstroke takes 56% of the beat. Going up, the wrist folds and the wing is half as wide.
  Without that fold it is a paddle.
- Delays along the wing: elbow 0.09 of a beat, wrist 0.16, tip 0.22.
- Feathers turn on their roots. A wing folded as one stiff fan sticks out of the back: give each
  feather a closed rotation.

## A takeoff in one performance

Slow down, gather for 0.45 s (hips 30 cm lower, wings opening), leap with the **first downstroke**
on the push of the legs, tuck the legs within 0.5 s, climb, hold one long glide. To land: wings
cupped and chest up for 0.7 s before the ground, hips give 22 cm on contact, wings close over 0.6 s.
Those values are for a wingspan of 6 m. Judge it on a strip from the side.
