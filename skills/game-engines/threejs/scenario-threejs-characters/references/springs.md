# Springs: scarf, cape, hair, tail, antenna

A chain of bones that lags behind the body, keeps its length and stays out of capsules. It costs
little and adds more life than any extra clip.

```js
import { Springs, bodyColliders, ribbon } from './scripts/spring.js';
import { attach } from './scripts/hands.js';
const scarf = ribbon({ length: 0.6, width: 0.12, segments: 7, material: wool }); // or the bones of the file
attach(scarf.mesh, hero.bone.spine2, { position: tiedAt });                     // meters in the bone's frame: behind the neck, outside the collar
const springs = new Springs(
  [{ bones: scarf.bones, tail: scarf.tail, stiffness: 1.6, taper: 0.5, drag: 0.15, gravity: 9.8, radius: 0.03 }],
  bodyColliders(hero),                       // capsules read from the skin at rest
  { wind: (p, t, out) => out.set(-3, 1, -11).multiplyScalar(0.6 + 0.4 * Math.sin(t * 1.7)) },
);
springs.update(dt);                          // last, after feet and hands. springs.reset() after a cut
```

`stiffness`, `gravity` and `wind` are accelerations in m/s². At a stiffness of 10, a horizontal link
holds itself up against gravity.

| Thing                   | Stiffness | Taper | Drag | Tested on                             |
| ----------------------- | --------- | ----- | ---- | ------------------------------------- |
| Wool scarf in wind      | 1.6       | 0.5   | 0.15 | 7 links of 7 to 9 cm                  |
| Heavy tail of an animal | 46        | 0.55  | 0.2  | 7 links of 30 cm, gravity 5, floor on |

Two chains side by side need `apart` (7 cm here) or they pass through each other. A tail or a long
coat needs `floor: (x, z) => height`.

## What makes it hold

- **Fixed step of 1/60 s**, with the leftover time kept for later. On a faster screen the chain is
  drawn between the last two steps. Without it, a tail shook at 120 Hz: its movement changed by 95
  mm from one frame to the next, against 8 now. The free ends still differ by 3.7 cm on average
  between 30 and 60 frames per second: close, never identical. A film renders at one rate.
- **Test the middle of each link too.** With joints only, cloth cuts across a round back between two
  free joints. With a slightly larger radius, it took the frames with cloth in the body from 17 to 7
  out of 612. Without any capsule: 29.
- **Capsules measured on the skin.** `bodyColliders` takes the 90th percentile of the radius,
  because a sleeve is wider than a bone. A chest is wider than it is deep, so the torso is two
  columns.
- **Radius of the chain** = about a quarter of the width of the cloth, 3 cm for a scarf of 12. A
  thin radius lets the edges in.
- **Reset** after every teleport, cut, respawn or seek. Otherwise the scarf crosses the scene in one
  frame.
- Gusts: a slow wave, a second one that is not a multiple of it, and a small fast flutter that
  travels along the cloth.
- Wind and run speed act together. A scarf at rest that is already horizontal has nowhere to go when
  she runs.

Cloth that folds, sheets and flags wider than 40 cm are not a chain: use a grid solver, such as the
cloth kernel in `references/compute.md` of `scenario-threejs-webgpu`.
