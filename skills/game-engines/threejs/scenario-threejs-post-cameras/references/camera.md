# The camera, as a photographer uses it

Scripts: `framing.js` puts a subject inside a window of the frame. `shots.js` has the lens, timed
moves, handheld motion, followers, the shoulder rig and the check of a cut list. Copy both next to
your code.

## Contents

- Lens, distance, height
- One subject, every format
- Every angle, with a zone kept free
- Moves
- Cuts
- Handheld
- Following a person
- Shared math for a play camera

## Lens, distance, height

Decide the distance first, because distance sets the perspective. Then choose the lens that fills
the frame. Millimeters assume film 36 mm wide: `setLens( camera, 50 )`. three.js assumes 35 mm by
default.

| Lens  | Width of view, 16:9 | Use                                               | Full figure | Waist up | Head |
| ----- | ------------------- | ------------------------------------------------- | ----------- | -------- | ---- |
| 24 mm | 74 degrees          | The place. Lines rush to the corners              | 2.7 m       | 1.3      |      |
| 35 mm | 54                  | A person in a place, walking with them            | 3.9         | 1.8      | 1.2  |
| 50 mm | 40                  | One person, one gesture                           | 5.6         | 2.6      | 1.6  |
| 85 mm | 24                  | A face. Or two things far apart, brought together | 9.4         | 4.4      | 2.8  |

Never closer than 1.2 m to a face, whatever the lens: noses grow.

| Height of the lens | Says                                                                         |
| ------------------ | ---------------------------------------------------------------------------- |
| 0.3 to 0.6 m       | The ground is half of the picture. Best for wet floors, small things, weight |
| 0.9 to 1.2 m       | Hip or chest. A standing person gains stature                                |
| 1.4 to 1.6 m       | Eye to eye. Neutral                                                          |
| Above 2.2 m        | We watch, we do not take part                                                |

Keep the camera level unless the tilt is the point. One vertical line that leans by 2 degrees reads
as an error.

**Light first.** The subject is the brightest or the most contrasted thing where the eye should
rest. Shrink the picture to a 100-pixel thumbnail: if the subject is not the first thing seen, move
the light or the camera. No effect repairs that.

## One subject, every format

`camera.fov` is vertical. A wide screen adds space at the sides for free. A phone cuts both sides
away. Holding the width instead turns a 26 degree lens into 72 degrees, and the subject shrinks from
18% to 6% of the frame.

So frame the subject, not the angle:

```js framing
import { hull, frameMove, frameZoom, measure } from './framing.js';
import { setLens } from './shots.js';

export function frameHero( camera, hero, width, height, mm = 50 ) {
	const aspect = width / height, points = hull( hero, Infinity );          // every vertex. A bounding box is wider than a rotated object
	const win = aspect < 1 ? { l: - 0.8, r: 0.62, b: - 0.98, t: 0.42 }        // phone: room above for the place or a title
		: aspect > 2 ? { l: - 0.42, r: 0.12, b: - 1.5, t: 0.74 }              // cinema: cut at the thigh, or the person looks like a stick
		: { l: - 0.45, r: 0.2, b: - 1.1, t: 0.6 };
	camera.aspect = aspect; setLens( camera, mm );
	const { distance, limitedBy } = frameMove( camera, points, win );          // keeps lens and direction, moves the camera
	camera.updateProjectionMatrix(); return { distance, limitedBy, ...measure( camera, points, win ) };
}
```

- A window is a part of the frame, in coordinates from -1 to 1. A panel over the lower quarter means
  `b: - 0.5`.
- `frameMove` keeps the lens and the angle. Use it for people and products. `frameZoom` keeps the
  camera position, for a picture that must match a photo.
- The solver is exact for the points it receives: 400 random cases in four formats landed on the
  edges to 15 decimals. Run it on every resize.
- `hull( object )` keeps about 300 points of each mesh and the outermost ones in 128 directions. The
  error stays under 1% of the frame: enough for a subject followed in each frame.
  `hull( object, Infinity )` keeps every vertex. Use it for a framing done once, and always for the
  check with `measure()`.
- **Each format needs its own window.** One window for all gives a small person in the middle of a
  wide black frame. In the wide format, let the frame cut the legs.
- For a view without a single subject: `fovFor( fov, 16 / 9, aspect, 60 )`, then move back for the
  rest.
- A fixed set is not built for every format. In 9:16, look at the new top third: here a clock came
  into view, and a bare ceiling could have too.

**A panel beside the subject.** Do not turn the camera, because the perspective changes. Shift the
picture: `camera.setViewOffset( w, h, w / 6, 0, w, h )` puts the middle at a third of the width. It
works with `traa()` and `taau()` on r188: they change the projection matrix, then restore it, and
never touch your offset. Checked on both backends, subject within 0.2 pixel. Set it again after each
resize, with the new size.

## Every angle, with a zone kept free

A visitor orbits the subject, and a panel covers part of the screen. Three rules. Keep one distance
for all angles, or the picture pumps during the orbit. The subject turns around the middle of the
free zone. The visitor may move away, not closer.

`orbitFrame()` finds that distance with one formula per point and angle, for every azimuth and
height that the controls allow. `proveOrbit()` sends a camera to random angles and projects every
vertex.

```js orbit
import { hull, orbitFrame, applyOrbitFrame, proveOrbit } from './framing.js';

// canvas and panel: DOM elements. The largest side that the panel leaves free is the free zone
export function orbitBesidePanel( camera, controls, hero, canvas, panel, { mm = 50, polar = [ 1.05, 1.5 ], azimuth } = {} ) {
	const points = hull( hero, Infinity ), fit = () => {
		const c = canvas.getBoundingClientRect(), p = panel.getBoundingClientRect(), w = c.width, h = c.height, left = p.left - c.left, right = c.right - p.right, top = p.top - c.top, bottom = c.bottom - p.bottom;
		const free = [ { x: 0, y: 0, w: left, h }, { x: w - right, y: 0, w: right, h }, { x: 0, y: 0, w, h: top }, { x: 0, y: h - bottom, w, h: bottom } ].reduce( ( a, b ) => ( b.w * b.h > a.w * a.h ? b : a ) );
		const f = orbitFrame( points, { width: w, height: h, free, mm, polar, near: camera.near, ...( azimuth && { azimuth } ) } ); applyOrbitFrame( camera, controls, f );
		return { ...f, ...proveOrbit( camera, points, f ) };                      // spill: pixels outside the free zone. It must be 0 or less
	};
	addEventListener( 'resize', fit ); return fit;
}
// const fit = orbitBesidePanel( camera, controls, car, renderer.domElement, document.querySelector( '#panel' ) ); console.log( fit() );
```

**In a room**, the walls decide. `orbitRoom()` turns outward from the opening view, for every height
that the controls allow, and stops both ends 30 cm before a wall. If the opening view itself is too
close to one, it lowers `maxDistance` and says so.

```js room
import { orbitRoom } from './framing.js';
// after the opening view. walls: the meshes of the walls, the ceiling and the floor, one-sided or not
export function stayInRoom( controls, walls, { far = 5.5, polar = [ 1.0, 1.5 ] } = {} ) {
	Object.assign( controls, { maxDistance: far, minPolarAngle: polar[ 0 ], maxPolarAngle: polar[ 1 ] } ); return orbitRoom( controls, walls );   // { distance, azimuth, stoppedBy }
}
```

A shorter `far` gives a wider turn. In a set with one side wall at 5.3 m, a distance of 7.6 m and 60
degrees each way put both ends behind a wall. At 5.6 m the same room allows 118 degrees in all. Then
take the pictures at the limits with the lead skill: `tj.mjs capture page.html --ends`.

The same check for a list of formats, without a browser:

```js formats
import { PerspectiveCamera } from 'three';
import { orbitFrame, proveOrbit } from './framing.js';
export const zone = ( w, h ) => ( w > h ? { x: w * 0.34, y: 0, w: w * 0.66, h } : { x: 0, y: 0, w, h: h * 0.6 } );   // panel on the left, or at the bottom on a phone
export const checkFormats = ( points, sizes = [ [ 1920, 1080 ], [ 2560, 1080 ], [ 1024, 768 ], [ 390, 844 ], [ 844, 390 ] ] ) => sizes.map( ( [ width, height ] ) => {
	const f = orbitFrame( points, { width, height, free: zone( width, height ), mm: 50, polar: [ 1.05, 1.5 ] } ), cam = new PerspectiveCamera( f.fov, width / height, 0.1, 500 );
	return { size: `${ width } x ${ height }`, distance: f.distance, limitedBy: f.worst.by, spill: proveOrbit( cam, points, f, 2000 ).spill, tooClose: proveOrbit( cam, points, { ...f, distance: f.distance * 0.8 }, 2000 ).spill };
} );                                                                          // spill at or under 0, tooClose above 0: the check can fail
```

An object of 4.7 x 1.9 m with a thin mast, every azimuth, 2,000 random angles:

| Canvas      | Distance, 50 mm | Decided by | Spill  | 20% closer |
| ----------- | --------------- | ---------- | ------ | ---------- |
| 1920 x 1080 | 14.4 m          | height     | -65 px | 72 px out  |
| 2560 x 1080 | 18.7 m          | height     | -67    | 68         |
| 1024 x 768  | 12.4 m          | width      | -41    | 38         |
| 390 x 844   | 17.5 m          | width      | -24    | 21         |
| 844 x 390   | 17.2 m          | height     | -24    | 25         |

- A negative spill is the margin that is left. The last column is the control: it shows that the
  check can fail.
- A lens in millimeters covers the width of the film. So a wider screen sees less height, and the
  camera stands farther back.
- Limit the azimuths if one side is never seen. The distance falls at once.
- With the film of [sequence.md](sequence.md):
  `createOrbit( seat, dom, { center: f.center.toArray(), distance: [ f.distance, f.distance * 1.5 ], polar: f.polar } )`,
  and `camera.setViewOffset()` stays on the camera that draws.

## Moves

A move needs a reason: reveal, approach, follow, or leave. One move per shot.

| Move              | Speed                                    | Feels like                                        |
| ----------------- | ---------------------------------------- | ------------------------------------------------- |
| Push in           | 0.15 to 0.4 m/s                          | Attention. 0.15 m/s on one person was enough here |
| Pull or crane out | 0.3 to 0.6                               | An ending                                         |
| Side track        | 0.4 to 1                                 | Depth, when something near crosses the frame      |
| Pan               | the frame width in 7 s or more           | Faster pans strobe at 24 frames per second        |
| Walk with         | the walker's speed, 1.2 to 1.5           | Company                                           |
| Focus change      | 1 to 1.7 s, with a rest before and after | A thought                                         |

The lens stays 10 cm or more from every wall. Before you keep a move, step through it every 0.1 s
and call `createFree( walls, 0.1 )( camera.position, dir, 0.3 )` in six directions: 0 means that the
lens touches something.

```js shot
import { createShot, createHandheld } from './shots.js';
export const approach = createShot( {
	from: { position: [ 3.7, 1.42, 0.62 ], target: [ - 0.35, 1.32, 1.02 ], mm: 50, focus: 3.7 },
	to: { position: [ 3.15, 1.42, 0.68 ], focus: 3.2 },                       // omitted fields stay as in from
	seconds: 4.5, hold: [ 0.4, 0.5 ], ramp: [ 0.25, 0.4 ], handheld: createHandheld( { amount: 0.35 } ),
} );
// every frame: const { focus } = approach.apply( camera, t );
```

- `travel()` ramps the speed up over the first quarter, holds it, and eases off over the last 40%.
  The top speed is 1.5 times the mean. A sine curve never holds a speed, and it looks mechanical.
- `hold`: 0.4 s of rest at both ends, or the cut jerks.
- `settle()` overshoots the mark by 3% and comes back. Use it for the aim after a pan. On the
  position it looks like a mistake.
- Animate the aim point, never the rotation.
- `arc: true` turns around the target. A straight line between two sides would pass through it.
- A shot is a function of time. The same `t` gives the same frame, so an export matches the page.

A whole film as a table, its player and its checks: [sequence.md](sequence.md).

## Cuts

1. **The line.** The action has a direction: a walk, a gaze. The camera stays on one side of it, or
   left and right swap.
2. **30 degrees, or 1.6 times the size.** Less, and the cut reads as a jump.
3. **Cut on a rest or on a gesture**, not in the middle of a ramp.
4. **Same exposure.** Compare the mean of the last frame and the first.

```js cuts
import { checkCuts } from './shots.js';
const walk = [ [ - 15, 1.9 ], [ 5, 1.9 ] ];                                 // the action runs along this line, x and z
export const report = checkCuts( [
	{ name: 'wide', seconds: 4.5, hold: [ 0.4, 0.5 ], start: { position: [ 3.4, 0.55, 2.55 ], target: [ - 14, 1.7, 1.25 ], mm: 32 }, subject: { at: [ - 12.6, 1, 1.9 ], height: 1.85 }, line: walk },
	{ name: 'close', seconds: 4.5, hold: [ 1.4, 1.4 ], start: { position: [ 5.2, 2.08, 1.2 ], target: [ - 1.6, 2.24, 2.27 ], mm: 85 }, subject: { at: [ - 9.6, 1, 2.25 ], height: 1.85 }, line: walk },
] );                                                                         // sentences to read. An empty list: the cuts hold
```

It found a real fault in the test film. Shot five looked at the man from the wrong side, and nobody
had noticed it on the sheet.

## Handheld

`createHandheld( { amount, walk, seed } )` adds weight shift, breathing and tremor. The shake angle
shrinks as the focal length grows, so 85 mm is as calm as 35 mm.

| Setting               | Mean motion, share of the frame | Worst           |
| --------------------- | ------------------------------- | --------------- |
| amount 0.35           | under 0.2%                      | 0.3%            |
| amount 1, standing    | 0.3%                            | 0.8%            |
| amount 1, `walk: 0.8` | 0.4%                            | 1.2%            |
| amount 2, `walk: 1`   | 0.8%                            | 2.1%: the limit |

Above that, people feel ill before they notice why. For viewers who ask for less motion
(`prefers-reduced-motion`), set the amount to 0 and replace moves with cuts.

## Following a person

`createShoulder( camera, solids, options )` walks behind a character and returns the focus distance.

`solids` are `Mesh` boxes. Pass `handheld: null` for a steady camera.

```js shoulder
import { createShoulder, createHandheld } from './shots.js';
export const rig = ( camera, solids ) => createShoulder( camera, solids, { mm: 35, side: 0.62, height: 1.5, distance: 2.3, handheld: createHandheld( { walk: 0.8 } ) } );
// solids: simple invisible boxes for walls, columns, furniture. Every frame: const focus = follower.update( man.position, man.rotation.y, dt, t );
// after a cut: follower.snap()
```

Tested on a 24 m walk between columns and along a wall, first in numbers, then by eye. The eye
changed the design:

| Version                              | In numbers                                   | On screen                                                                           |
| ------------------------------------ | -------------------------------------------- | ----------------------------------------------------------------------------------- |
| Pull in for everything               | Lens never in a wall                         | At each column the camera flew into the man's back. He left the frame               |
| Pull in for walls, step around posts | Nearest wall 0.24 m, pulled in by 9% at most | The column wipes through the frame, as in a film. The head is hidden 5% of the time |

At 30 and 120 updates per second the two paths differ by 4.5 cm at most.

## Shared math for a play camera

A camera under the player's control belongs to `scenario-threejs-games`. It can import two functions
from `shots.js`:

- `createFollow( rate )`: exact for a target that moves during the frame. Largest error at 30
  updates per second on a sprint: 0.03 m. `MathUtils.damp` 0.30 m, `lerp( 0.1 )` 1.6 m.
- `createFree( solids, radius )`: how far a ball of 0.22 m can go, with five rays. Shorten at once,
  lengthen slowly.

`OrbitControls` damping ignores your `dt`: it glides twice as long at 60 per second as at 120. Set
`controls.dampingFactor = 1 - Math.pow( 0.95, 60 * dt )` before each update.
