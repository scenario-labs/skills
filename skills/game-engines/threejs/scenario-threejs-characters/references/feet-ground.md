# Feet and ground

A foot that is down does not move. Everything here is measured in centimeters on the sole, never on
the ankle.

## Measure first

```js
import { footReport, plantFeet, findContacts, contactsFrom } from './scripts/feet.js';
const contacts = actorGltf.asset.extras?.contacts ? contactsFrom(actorGltf.asset.extras) : findContacts(hero, moved);
console.log(footReport(hero, moved, { contacts })); // slide, sink, float in cm for each contact
```

_Gate: slide under 1 cm on average and 3 at worst, sink under 0.5, float under 1._ Trust the contact
flags of the motion model when they exist: `findContacts` found 28 contacts where the model had
written 26.

## Baked once: every retargeted clip that touches the ground, games included

The lock holds the toe bone, at the ball of the foot, where the weight is, and not the ankle: the
heel must be free to rise. The knee bends around an axis kept in the space of the thigh
(`kneeAxis()`, then `twoBone()`). A pole taken from the body flips the knee when the leg turns: 64
degrees in one frame, and a foot 39 cm off its target.

**Loops of a game**, that stay in place:

```js
import { plantLoop } from './scripts/feet.js';
import { gait } from './scripts/layers.js';
const ready = plantLoop(hero, walk, { stride: gait(hero, walk).stride }).clip; // rolled out, planted, cut back: it still closes
```

| Loop on another body | Slide, mean and worst, before | After      | Sink     | Knee, degrees per frame |
| -------------------- | ----------------------------- | ---------- | -------- | ----------------------- |
| Walk, first library  | 1.3, 1.5 cm                   | 0.12, 0.16 | 1.0 to 0 | 9.6 to 9.1              |
| Walk, second library | 4.0, 5.6 cm                   | 0.11, 0.21 | 1.6 to 0 | 6.7 to 7.5              |
| Run, first library   | 0.7, 0.8 cm                   | 0.06, 0.07 | 2.1 to 0 | 13.8 to 16.5            |
| Run, second library  | 1.1, 1.7 cm                   | 0.01, 0.03 | 1.0 to 0 | 13.1 to 13.1            |

Loops cut with `slim(..., { inPlace: 'loop' })`. With the hips pinned (`true`), the first walk
slides 3.4 cm before correction, and its knee turns 14.6 degrees per frame after it.

12 to 33 ms for each clip, offline or once at load. Do it before `Layers`. `Feet` stays on top for
stops, turns and slopes: it then corrects millimeters.

**Takes that travel**: films, cutscenes, one take.

```js
const flat = plantFeet(hero, moved, { contacts });                                  // level ground
const stairs = plantFeet(hero, moved, { contacts, ground: (x, z) => stepHeight(z) }); // any height function
```

| 20 second take   | Slide, mean and worst | Sink   | Cost                                                               |
| ---------------- | --------------------- | ------ | ------------------------------------------------------------------ |
| Retargeted       | 1.45, 3.15 cm         | 3.4 cm |                                                                    |
| Planted          | 0.0, 0.0              | 0.0    | Hips 3.4 cm lower at most, knee 15 degrees per frame instead of 13 |
| Planted on steps | 0.0, 0.0              | 0.0    | Hips 9.9 cm lower at most                                          |

**No contact found, or too few?** The floor of a capture drifts: soles 7 to 11 cm over the ground on
one library, and no contact at all with a fixed height. `findContacts` therefore reads each foot
against its own lowest point within 0.67 s. `{ drift: Infinity }` turns that off, for a take
recorded on stairs or a climb. `{ speed: 0.4, height: 0.05 }` are the other two limits, in m/s and
meters.

**A walk that bounces.** `plantFeet` lowers the hips when a leg is too short, and spreads that over
about one step (`settle: 0.35`). Lowered inside a step, the hips traveled 7.3 cm up and down, for
4.9 in the capture. Spread: 5.7. People see that as clumsy before they see a foot that slides.

**Flat walk, flat ground.** A walk recorded on a floor and sent up steps lifts its knees like in a
parade, whatever the numbers say. Use a take recorded on stairs, or flatten the path.

**Build the set around the footfalls.** `plantFeet` returns `plants`: where and when each foot is
down. Put the edge of each step 34 to 41 cm before the ball of the foot that lands on it, the post
under the hand, the bench under the hips. A performance bent to fit a set loses its weight. A set
built around it costs nothing.

## Live: games

```js
import { Feet } from './scripts/feet.js';
const feet = new Feet(hero, { ground: (x, z) => terrainHeight(x, z) });
// each frame, after the clips: contacts come from the walk itself, standing is true once there is no speed left to walk with
feet.update(dt, { contacts: layers.contacts, standing: speed < 0.7 });
// after a teleport, a cut or a respawn: feet.reset()
```

Ankle lock alone fixes half of it, because the foot is locked where the fade left it. When the
character stands, `Feet` lets each foot keep its place, then **step**, one at a time, when the body
has moved 6 cm or turned 17 degrees away from it.

| Cm dragged on the ground, mean of 8 phases | Fade only | Ankle lock | `Feet`           |
| ------------------------------------------ | --------- | ---------- | ---------------- |
| Walk, then stop                            | 82        | 68         | **6**            |
| Run, then stop                             | 106       | 89         | **23**, worst 57 |
| Turn in place by 180 degrees               | 224       | 223        | **3**            |
| Stand, then run                            | 74        | 34         | 34               |

- Tested with a brake of 11 m/s² and an acceleration of 9. A change of speed in one frame is a cut,
  whatever the feet do.
- A run stops in two steps. When it must look perfect, use a stop clip picked by the foot that is
  down.
- Beyond 120 degrees the legs cross in the middle of the turn. Use a turn clip there.
- Start on the foot that is behind: `layers.startOn('l')`.

On uneven ground, over 4 seconds of walking:

|                              | Soles under the ground, worst | Feet that are down, off the ground |
| ---------------------------- | ----------------------------- | ---------------------------------- |
| 15 degree slope, no IK       | 12.8 cm                       | 1.5 cm                             |
| 15 degree slope, `Feet`      | 0.0                           | 0.3 cm                             |
| Steps of 15 by 32 cm, no IK  | 28.5 cm                       | 1.8 cm                             |
| Steps of 15 by 32 cm, `Feet` | 0.0                           | 0.3 cm                             |

The root height must be smooth over about 0.8 m of path. A root that snaps from step to step bounces
the head, whatever the feet do. On steps, slow the walk to 80%. Shorten the step to two treads (0.64
m on treads of 32 cm, not 0.89) and land in the middle of a tread: correcting the feet alone lifts
the knees to the chest.

**A deck that moves** (raft, lift, train). `Feet` keeps positions in the world, so a deck slides
away under them: 82 cm in two seconds at 2 m/s, with a step on 87% of frames. Give it what the deck
moved since the last frame, and the feet do not move on it:

```js
feet.carry(deckMove); // Vector3, world, as drawn: before feet.update()
```

- The character may be the child of a deck or of a capsule at any height. Create its `Rig` before
  you parent it, or while the parent has no rotation.
- `dt` of 0 is a pause: `Feet`, `Weight` and `Layers` hold the pose. Keep calling them, or the
  corrections vanish for that frame.

## Speed and stride

`gait(rig, clip)` reads the ground speed, the stride and the contacts of a clip that stays in place.
Walks measured 1.6 to 1.8 m/s, runs 3.7 to 4.5. Playing a walk at another speed drags the feet 14 to
73 cm for each meter. Advance the phase by distance, never by time.
