# Eyes, hands and things held

Order in a frame: clips, feet, look-at, hands, then springs. The look-at moves the chest and the
chest moves the arms, so hands come after it.

**Prepare at load, use in play.** `new Hands`, `new LookAt`, `new Feet`, `new Clash`, `pinch`,
`grip`, `reaction`, `bodyColliders`, `slim` and `rootMotion` read the rig in its rest pose: they put
the character back at its starting position. Called in the middle of a game, they show it there for
one frame.

## Look-at

```js
import { LookAt } from './scripts/hands.js';
const look = new LookAt(hero);          // { share: { spine2: 0.15, neck: 0.35, head: 0.5 }, yaw: 70, up: 40, down: 45, speed: 5 }
look.update(dt, target);                // a world point, or null to give the head back to the clip
```

It adds only the difference from where the clip already looks. Error once settled: 0.1 to 1.3
degrees inside the range, 90% of the way in 0.5 s, 67 to 128 degrees per second. The limits are
measured from the chest. A target at 60 degrees with a chest turned away stops at 13 degrees from
it: turn the body, never raise the limit. When both hands hold something, set
`share: { neck: 0.42, head: 0.58 }`, so the chest does not carry them away.

## A handle in a fist

```js
import { grip, attach } from './scripts/hands.js';
attach(sword, hero.bone.rHand, grip(hero, 'r')); // sword modeled with +Y along the blade, +Z to the edge, origin in the handle
```

- `attach` cancels the scale of the bone. Many rigs carry 0.01, and a sword added by hand is 1 cm
  long or 100 m away.
- A fist holds a handle **askew by 18 degrees**, 2.8 cm out of the palm. At 0 degrees and 0 cm it
  looks glued through the hand.
- **Check the side.** The palm normal is a cross product, and its sign is easy to get wrong: the
  fingers then bend backward and the sword sits on the back of the hand. On four rigs, the tip of
  the thumb lies 2.8 to 5.6 cm on the palm side. `rig.palm(s)` points that way. It cannot be seen
  from 5 m: look at a hand at full size.

Second hand on the same handle: solve it last, toward a point on the object, after the first hand
has moved it. Error 0.0 cm, against 39 for two independent hands on an animated weapon.

## A thin thing between thumb and fingers

```js
import { Hands } from './scripts/hands.js';
const hands = new Hands(hero), p = hands.pinch('r'); // once: { point, normal, along, pose, thumb, gap }
hands.hold('r', p, weight);                          // each frame, weight 0 to 1
```

`pinch` lays the sheet flat on the pads of the fingers and lowers the thumb until its pad touches
the other face. The thickness of the pads is read from the mesh: 8 to 16 mm on a gloved hand. With a
fixed 8.5 mm, fingertips came through the paper. Put the point about 5.5 cm inside the edge of the
sheet, and use small curls, 6 to 10 degrees: a bent finger cannot lie on paper.

## Reach

```js
const q = hands.aim('l', fingersToward, palmToward);  // world rotation of the hand
const miss = hands.reach('l', wristPoint, q, { weight, swing: 0.15 });
```

- `swing` turns the elbow around the line from shoulder to wrist. It is the control that keeps a
  forearm out of the ribs.
- The forearm takes half of the twist. Past 90 degrees in the wrist alone, the skin collapses like a
  candy wrapper.
- Move the hand **around** the body when it comes and goes. A straight blend from the hip to a
  letter passed through the jacket.
- Fade the weight in over 0.13 s before the contact, out over 0.16 s after it. On the way out, lift
  first.
- _Gate: 0.0 cm on the contact frames, wrist twist under 60 degrees, a close view from two sides._

## Nothing through anything

```js
import { clashReport, openArms, Clash } from './scripts/clash.js';
console.log(clashReport(hero, clip));                 // { frames, bad, maxCm, hits: { 'lHand in torso': { frames, cm, at } } }
const clean = openArms(hero, clip, { held: { r: sheetPoints } }).clip; // held: points of the object, in the hand's frame, meters
```

Clips come from slim actors in tight suits. On a character in a winter jacket, 364 of 615 frames had
a hand or forearm in the cloth, up to 5 cm deep. Opening the arms by 11 and 16 degrees at most,
smoothed over time, left one frame at 0.5 cm.

- Run it after every change, on every frame. The second hand may have to go back on the object after
  the arms open.
- Cloth, a wall or a prop against the body: `const clash = new Clash(hero)` once, at load. Then
  `clash.pose().inside(points)` on each frame to test: it reads the pose on screen.
- It compares with the nearest vertex normal. Near the lining of a hem it reports cloth that is
  outside: look at each frame it lists before correcting.
