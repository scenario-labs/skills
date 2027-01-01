# Reading a picture, then proving the proportions

Load this before the first line of geometry when the subject comes from a picture, a photo or a
drawing.

## Contents

1. The reading sheet
2. What is hidden
3. Camera and sizes from named points
4. The overlay gate
5. When the picture lies

## 1. The reading sheet

Write it as a file beside the model, before any code. Every later gate refers to it.

| Column            | Example                                                                                   |
| ----------------- | ----------------------------------------------------------------------------------------- |
| Part and count    | `hatch/ring bolts` x 20                                                                   |
| Level             | large (moves the silhouette), medium (reads at arm's length), small (reads in a close-up) |
| Held by           | hatch ring, through 20 holes                                                              |
| Size as a ratio   | bolt circle = 0.93 of the ring's outer radius                                             |
| Shape operation   | plate, turned, sweep, array of a part, wrap                                               |
| Material and wear | iron, bright on the corners, rust under the head                                          |
| Seen or guessed   | seen from the front, back guessed                                                         |

- Take one size as known, and everything else as a ratio of it. A standard item gives the scale: a
  handwheel is gripped by a hand (rim tube 18 to 25 mm), a door leaf is 2.0 to 2.1 m high, a stair
  riser 0.17 m, a hex head 1.6 thread diameters.
- Count repeated parts in the picture, never estimate them. Twenty bolts read as wrong when the
  picture has twenty-four.
- For each cue, decide where it goes. It changes the outline or casts a shadow: geometry. It is a
  line inside a face: groove or relief in the material. It is only a tone: color.
- Give each level about a third of the parts by area. A model with large and small forms but no
  medium ones looks like a toy with bolts.

## 2. What is hidden

For every hidden side, choose one of three and write it down:

1. **Known by function.** A shaft that comes out must be held inside. A hinge has a pin.
2. **Known by symmetry or by trade.** Rivet pitch continues. A riveted shell is made of plates that
   meet at seams.
3. **Invented.** Keep it quieter than what the picture shows, and list it for the person who asked.

A second picture of the back, generated from the first, is a cheap aid: use `scenario-image` with
the first picture as reference. Check it against the function before believing it.

## 3. Camera and sizes from named points

Name 12 to 30 points that exist in both the picture and the model. Give each a pixel and a formula.
The unknown sizes are solved together with the camera.

```json
{
  "image": [ 2560, 2560 ],
  "known": { "R": 0.65, "zH": 0.745 },
  "params": { "Rb": [ 0.672, 0.004 ], "Yu": [ 1.7, 0.3 ], "Yl": [ 0.85, 0.3 ], "Yr": [ 0.42, 0.3 ], "Rr": [ 0.84, 0.1 ], "aH": [ -17, 10 ], "yH": [ 1.28, 0.3 ], "rH": [ 0.36, 0.1 ], "Yt": [ 2.14, 0.3 ] },
  "points": {
    "upper band front": { "px": [ 1277, 851 ], "at": "cyl( Rb, 0, Yu )" },
    "upper band right": { "px": [ 1777, 886 ], "at": "side( Rb, 1, Yu )" },
    "lower band front": { "px": [ 1277, 1554 ], "at": "cyl( Rb, 0, Yl )" },
    "lower band right": { "px": [ 1790, 1535 ], "at": "side( Rb, 1, Yl )" },
    "lower band left": { "px": [ 772, 1546 ], "at": "side( Rb, -1, Yl )" },
    "rim front": { "px": [ 1274, 1902 ], "at": "cyl( Rr, 0, Yr )" },
    "rim right": { "px": [ 1906, 1853 ], "at": "side( Rr, 1, Yr )" },
    "rim left": { "px": [ 637, 1862 ], "at": "side( Rr, -1, Yr )" },
    "hatch ring top": { "px": [ 1088, 899 ], "at": "cyl( zH, aH, yH + rH )" },
    "hatch ring bottom": { "px": [ 1090, 1488 ], "at": "cyl( zH, aH, yH - rH )" },
    "hatch ring left": { "px": [ 805, 1203 ], "at": "[ zH * sin( aH ) - rH * cos( aH ), yH, zH * cos( aH ) + rH * sin( aH ) ]" },
    "hatch ring right": { "px": [ 1378, 1187 ], "at": "[ zH * sin( aH ) + rH * cos( aH ), yH, zH * cos( aH ) - rH * sin( aH ) ]" },
    "dome top": { "px": [ 1265, 572 ], "at": [ "0", "Yt", "0" ] }
  }
}
```

```bash
node "$M/scripts/model.mjs" fit job.json --out camera.json
```

- `params` holds a first guess and how far it may be wrong. `known` holds the one size that sets the
  scale, and what a single picture cannot give.
- `cyl( radius, degrees from +Z toward +X, y )` is a point on a round body.
  `side( radius, 1 or -1, y )` is where its outline is seen. Points on an outline are the easiest to
  mark and the hardest to write by hand.
- Read the error per point, in pixels. One bad point among good ones is a wrong mark or a wrong idea
  about the shape. All points bad means the model of the shape is wrong.
- **A photo:** `model.mjs lens photo.jpg` reads the focal length, and `"lens": 26` in the job sets
  the angle. It then solves the tilt too, and the bend of the lens from 10 points. Without a focal
  length, say so: `"fov": [ 20, 60 ]` is the vertical angle, and the solver starts in the middle.
- A generated picture has no lens. The solver keeps the camera level, and tells you in `notes` when
  a tilt halves the misses. Add `"roll": true` then.
- `notes` names the likely cause of a miss: tilt, bend, wrong points, an angle at the limit of its
  range. Read it before you move a point.
- `"witness": true` on a point keeps it out of the solve. Its miss proves the camera.
- _Gate for a photo:_ worst miss under 0.1% of the width at full size, 2 px on a small one. A
  generated picture: section 5.
- A cropped picture: add `"crop": { "full": [ w, h ], "offset": [ x, y ] }`.
- On the page, `applyFit( camera, solved )` of [`survey.js`](../assets/survey.js) sets position,
  tilt, angle and crop. Never match a crop with a wider field of view. A bent photo is compared
  after `model.mjs flatten`.
- A real place, with plans and several photos: [plan-and-photos.md](plan-and-photos.md).
- The found camera becomes the first view of the page. Every later capture is taken from it.

### A curved arm, hose or branch: from a traced line to a curve in space

A pixel gives a direction and no distance. A plane gives the distance: most arms, hoses and branches
lie close to one vertical plane.

1. Zoom on the limb and mark 8 to 15 points along its center line, in pixels of the full picture.
   Mark the two outlines at four or five of them: half their distance is the radius there.
2. Take one point that you know, such as the collar it leaves from. Guess the heading of the plane
   from what the limb covers and from its foreshortening.
3. Throw the line on that plane. If the limb lies on the ground, pass `rest`: the heading is
   corrected until the lowest point touches.

```js
import * as THREE from 'three';
import { traced } from './kit/survey.js';

export function limbFrom( camera, px, image, { at, heading, rest = null } ) { // camera after applyFit(). at: [ x, y, z ] of the collar. heading: degrees from +Z toward +X, seen from above. rest: radius of the limb, when it lies on y = 0
  const line = traced( camera, px, image, { at, heading, rest } );
  const P = line.points.map( ( p ) => new THREE.Vector3( ...p ) ), soft = P.map( ( p, i ) => i && i < P.length - 1 ? p.clone().multiplyScalar( 4 ).add( P[ i - 1 ] ).add( P[ i + 1 ] ).divideScalar( 6 ) : p ); // a hand that marks points trembles
  return { curve: new THREE.CatmullRomCurve3( soft, false, 'centripetal' ), heading: line.heading, perPixel: line.perPixel };
}
```

4. Read `perPixel`, the error in meters for one pixel. Above 1% of the object, the plane is seen
   from its edge: read the limb in another view.
5. _Gate:_ the overlay in section 4, on the limb alone, before any armor goes on it. From there:
   `links()` and `onto()`, section 4 of [parts.md](parts.md).

## 4. The overlay gate

```bash
node "$M/scripts/model.mjs" overlay reference.png capture.png --out overlay.png --job job.json --camera camera.json --box 0.2,0.03,0.8,0.97
```

`--camera` takes the `file` that `fit` printed. It is `camera-2.json` when `camera.json` was there
already: no command overwrites a file.

It writes four pictures: reference, capture, both in stripes, both as outlines. With the job file it
also marks every named point.

| Gate         | Passes when                                                                               |
| ------------ | ----------------------------------------------------------------------------------------- |
| Blockout     | Every main point within 1% of the picture width                                           |
| Medium forms | Edges run through the stripes without a step                                              |
| Small forms  | `detail.ratio` above about 0.7, and no orange tile on the subject that you cannot explain |

`detail.ratio` compares fine contrast in capture and reference. It rises with real detail and with
noise alike, so it never replaces the look. On the bell it stood at 0.75 for the kept version.

Do not steer by the average color difference. On a chair rebuilt four times, from 13 parts to 56, it
went 16.5, 15.7, 15.6, 15.4, while the eye saw four different objects.

## 5. When the picture lies

- **A generated picture is not one perspective.** Its secondary parts often follow another camera.
  Fit on the main body. Give the others a `weight` of 0.03 to 0.3, build them from function, and
  accept the difference. On the bell, 25 of 31 points came under 1%. The six others were all on the
  wooden skids, by up to 5.7%.
- Repeated parts may change count or size from one side to the other. Take the most common one.
- Text in it is often broken. Decide the text yourself.
- Light painted into a photo is not the color of the material. Read colors where the light is even.
