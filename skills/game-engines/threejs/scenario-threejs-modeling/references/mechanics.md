# Mechanics: held, turning, stopped, taken apart

Load this when something in the model moves, opens, or comes apart. Code: `assets/assembly.js`. In
the examples, `./kit/` is the copied `assets/` folder.

## Contents

1. What holds what
2. Joints, limits, interlocks
3. A worked hatch, complete
4. Exploded view
5. Collision check
6. Cables, hoses, ropes
7. Traps

## 1. What holds what

Write one line per part before modeling it: _part, held by, through what, removed how_. A part with
nothing in the second column is floating, even when the picture hides it.

| Joint in the real object | What the model needs                                                                                 |
| ------------------------ | ---------------------------------------------------------------------------------------------------- |
| Plate on plate           | Rivets or bolts at a pitch of 3 to 8 diameters, center 1.5 to 2 diameters from the edge              |
| Bolt                     | Head, washer, hole in both plates, nut or tapped boss behind                                         |
| Shaft                    | Two bearings, or one long one, and a collar that stops it from sliding out                           |
| Pipe                     | A flange, a union or a gland at each end, a saddle every 0.5 to 1 m                                  |
| Hose                     | A ferrule at each end, slack in the curve, a saddle where it changes direction                       |
| Door                     | Two hinges with a pin, knuckles of both sides on that pin, a stop, a latch and what the latch enters |
| Hanging weight           | Eye, link, eye. Each touches the next                                                                |

Seat a part by sinking it 0.3 mm (`SINK`) into its support. Two faces in one plane flicker. A part
with a gap floats. `model.mjs check` finds both.

## 2. Joints, limits, interlocks

- Model every part where it sits when the machine is closed. The joint matrix is then a delta:
  identity at rest. Nothing has to be re-centered.
- A joint is `origin` (any point on the axis), `axis`, `limits`, and `parent`.
- A driven part has `from: ( q ) => value` in place of a value of its own. One number then moves the
  whole train: `ratio = -z1 / z2` for gears, `radius * angle` (radians) for a rack.
- Limits come from the parts: where the bar meets its bearing, where the rack runs out of teeth,
  where the handle meets the wall. Then `motion` proves them.
- `limits` may be a function of the other joints. That is an interlock: the door has the range
  `[ 0, 0 ]` until the bolts are back.
- A plug door needs a tapered seat. With straight sides the far edge runs into the frame as soon as
  it turns: 7 mm on a 0.72 m hatch 0.11 m deep.
- `rack()` must cover the contact point along the whole travel: teeth needed = travel / ( pi x
  module ) + 3.

## 3. A worked hatch, complete

Wheel, pinion, two racks, two bolts, strikes, hinge, interlock, exploded view.

```js
import { rect, disc, fillet, plate, turned, block, at } from './kit/forms.js';
import { boltHead, gear, rack, rackShift, handwheel } from './kit/parts.js';
import { Assembly } from './kit/assembly.js';

export function hatch() {
  const A = new Assembly(), F = 0.03, m = 0.004, z = 20, r = ( m * z ) / 2, RAD = Math.PI / 180; // F: front face
  const face = ( x, y, h = F, spin = 0 ) => at( x, y, h - 0.0003, 90 ).multiply( at( 0, 0, 0, 0, spin ) ); // a part standing on +Y, seated on the front
  const hinge = [ - 0.33, 0, F + 0.016 ], side = ( x, y, h ) => at( x, y, h, 0, 90 ); // side: a plate that faces along X

  A.joint( 'door', { origin: hinge, axis: [ 0, 1, 0 ], limits: ( q ) => ( q.wheel > 84.9 ? [ - 110, 0 ] : [ 0, 0 ] ) } ); // locked until the bolts are back
  A.joint( 'wheel', { parent: 'door', axis: [ 0, 0, 1 ], limits: ( q ) => ( q.door < - 0.1 ? [ 85, 90 ] : [ 0, 90 ] ) } ); // and no bolt comes out while it is open
  A.joint( 'right', { parent: 'door', type: 'slide', axis: [ 1, 0, 0 ], from: ( q ) => - q.wheel * RAD * r } );
  A.joint( 'left', { parent: 'door', type: 'slide', axis: [ 1, 0, 0 ], from: ( q ) => q.wheel * RAD * r } );

  // frame and door: one outline, 3 mm apart
  A.part( 'frame/plate', plate( fillet( rect( 0.86, 0.66 ), 0.03 ), { holes: [ fillet( rect( 0.606, 0.486 ), 0.023 ) ], depth: F, bevel: 0.002 } ), { kind: 'machine' } );
  A.part( 'door/plate', plate( fillet( rect( 0.6, 0.48 ), 0.02 ), { depth: F, bevel: 0.002 } ), { kind: 'paint', joint: 'door' } );

  // hinge: two pins held by the frame, one knuckle of the door between two of the frame
  for ( const [ i, y ] of [ 0.15, - 0.15 ].entries() ) {
    const tube = ( h ) => turned( [ [ 0.005, 0 ], [ 0.012, 0 ], [ 0.012, h ], [ 0.005, h ] ], { closed: true, bevel: 0.0008 } );
    A.part( `hinge/pin ${ i + 1 }`, turned( [ [ 0, 0 ], [ 0.005, 0 ], [ 0.005, 0.128 ], [ 0.009, 0.128 ], [ 0.009, 0.133 ], [ 0, 0.133 ] ], { bevel: 0.0008 } ), { at: at( hinge[ 0 ], y - 0.066, hinge[ 2 ] ) } );
    A.part( `hinge/frame knuckles ${ i + 1 }`, tube( 0.04 ), { kind: 'iron', at: [ at( hinge[ 0 ], y - 0.062, hinge[ 2 ] ), at( hinge[ 0 ], y + 0.022, hinge[ 2 ] ) ] } );
    A.part( `hinge/frame lugs ${ i + 1 }`, block( 0.03, 0.038, 0.012 ), { kind: 'iron', at: [ at( hinge[ 0 ] - 0.012, y - 0.042, F + 0.0057 ), at( hinge[ 0 ] - 0.012, y + 0.042, F + 0.0057 ) ] } );
    A.part( `hinge/door knuckle ${ i + 1 }`, tube( 0.042 ), { kind: 'iron', joint: 'door', at: at( hinge[ 0 ], y - 0.021, hinge[ 2 ] ) } );
    A.part( `hinge/door strap ${ i + 1 }`, block( 0.134, 0.036, 0.008, 0.0015 ), { kind: 'iron', joint: 'door', at: at( hinge[ 0 ] + 0.071, y, F + 0.0037 ) } );
    A.part( `hinge/strap bolts ${ i + 1 }`, boltHead( 0.008 ), { joint: 'door', at: [ 0.065, 0.115 ].map( ( x, k ) => face( hinge[ 0 ] + x, y, F + 0.0077, k * 40 ) ) } );
  }

  // the train: shaft, pinion and wheel turn together, each rack carries its bolt
  const zg = F + 0.014, body = 0.016, bar = r + 1.25 * m + body / 2, half = rack( m, 14, 0.014, { body } );
  A.part( 'train/shaft', turned( [ [ 0, 0 ], [ 0.016, 0 ], [ 0.016, 0.005 ], [ 0.009, 0.005 ], [ 0.009, 0.085 ], [ 0, 0.085 ] ], { bevel: 0.001 } ), { joint: 'wheel', at: face( 0, 0 ) } );
  A.part( 'train/pinion', gear( { m, z, width: 0.014, bore: 0.0088 } ), { kind: 'brass', joint: 'wheel', at: at( 0, 0, zg ) } );
  A.part( 'train/handwheel', handwheel( { R: 0.11, r: 0.008, bore: 0.0088, dish: 0.012 } ), { kind: 'brass', joint: 'wheel', wear: 0.6, at: face( 0, 0, F + 0.075 ) } );
  for ( const [ name, flip ] of [ [ 'left', 0 ], [ 'right', 180 ] ] ) { // the right rack is the left one turned half a turn, so its pinion angle is too
    const pitch = Math.PI * m, s = rackShift( m, z, - flip * RAD ), x0 = ( ( s % pitch ) + pitch ) % pitch, turn = at( 0, 0, 0, 0, 0, flip );
    A.part( `bolt ${ name }/rack`, half, { joint: name, at: turn.clone().multiply( at( x0 - 6 * pitch, - r, zg ) ) } );
    A.part( `bolt ${ name }/bar`, block( 0.3, 0.014, 0.0136, 0.0015 ), { joint: name, wear: 0.7, at: turn.clone().multiply( at( - 0.21, - bar, zg ) ) } );
    for ( const [ k, x ] of [ - 0.16, - 0.275 ].entries() ) A.part( `guide ${ name } ${ k + 1 }`, plate( rect( 0.028, 0.04, 0, 0 ), { holes: [ rect( 0.0146, 0.0146 ) ], depth: 0.012, bevel: 0.0008 } ), { kind: 'brass', joint: 'door', at: turn.clone().multiply( side( x, - bar, F + 0.0137 ) ) } );
    A.part( `strike ${ name }`, plate( rect( 0.028, 0.05 ), { holes: [ rect( 0.016, 0.016 ) ], depth: 0.02, bevel: 0.001 } ), { kind: 'iron', at: turn.clone().multiply( side( - 0.345, - bar, F + 0.0137 ) ) } );
  }

  // first rule = first thing taken off. Rules add up
  A.explode( 0, 'train/handwheel', [ 0, 0, 0.3 ] ).explode( 1, 'train/pinion', [ 0, 0, 0.16 ] ).explode( 1, 'strike left', [ - 0.1, 0, 0 ] ).explode( 1, 'strike right', [ 0.1, 0, 0 ] );
  A.explode( 2, /^(guide|bolt)/, [ 0, 0, 0.1 ] ).explode( 3, 'guide left', [ - 0.24, 0, 0 ] ).explode( 3, 'guide right', [ 0.24, 0, 0 ] ).explode( 4, 'hinge/pin', [ 0, 0.14, 0 ] );
  A.explode( 5, /^(door|train|hinge\/(door|strap)|guide|bolt)/, [ 0, 0, 0.25 ] );
  return A;
}
export const motion = ( A, t ) => { // turn the wheel first, then swing the door
  A.setPose( { door: 0 } ); A.setPose( { wheel: Math.min( 1, t / 0.4 ) * 90 } ); A.setPose( { door: - 110 * Math.max( 0, ( t - 0.45 ) / 0.55 ) } );
};
```

In the page: `scene.add( A.build( material ) )`, then `motion( A, t ); A.update( 0 )` per frame.
Expose `window.__TJ_APP = { assembly: A, motion: ( t ) => { motion( A, t ); A.update( 0 ); }, ... }`
so the checks can read parts, joints and motion.

This example went through the checks twice. The first version looked right in every picture and had
three defects. Both bars stopped 14 mm short of their racks. The hinge knuckles did not reach their
straps. `check` reports such parts as `apart`: they move with a joint, and nothing carries them.

## 4. Exploded view

An exploded view is a table of rules, read like a disassembly manual.

- Stage 0 leaves first. A part may leave only when nothing in front of it is still there.
- **Lift first, then out.** A part that sits in a cradle, behind a bar or between two plates gets a
  list of moves, done one after the other:
  `A.explode( 2, 'drive/shaft', [ [ 0, 0.07, 0 ], [ 0, 0, 0.26 ] ] )`. One diagonal move cuts the
  corner through its support. Two stages can too: each starts before the former ends, by
  `A.overlap`, 0.35.
- What encloses a part leaves with it or before it: a guide with its bar, the strike before the
  bolt.
- On a limb that bends, plates in the hollow leave sideways, along the axis of the bend. Toward the
  center they meet.
- Move along the axis the part was fitted on: a bolt along its shank, a gear along its shaft, a dome
  along the axis of the shell.
- A rule on a prefix moves a whole sub-assembly. A second rule on a longer prefix takes it apart.
  Rules add up.
- Rings of bolts move outward together: `( center ) => [ x, y, z ]` gives each copy its own
  direction.
- `turns` spins a threaded part as it leaves. Two or three turns are enough to tell the story.
- The exploded object is about twice the size of the closed one. Move the camera back in the same
  animation, or half of the object leaves the frame. Check at t = 1, on the narrowest screen:
  `A.outOfFrame( camera )` lists what leaves the picture, and the list must be empty. Treat the text
  panel as a border: pass a wider margin, 0.25 for a quarter of the width.
- A part that turns keeps its own axis when it leaves: a gear moved off its shaft still spins in
  place. Move a whole joint, and its axis moves with it.
- Fit the sun's shadow camera to the open object, not the closed one: use `fitShadow()` from
  `scenario-threejs-look` with the box at t = 1.
- Fade the baked occlusion as the object opens:
  `material.userData.shade.value = 1 - Math.min( 1, 3 * t )`. Otherwise, each part keeps the shadow
  of a neighbor that has left.
- Labels: cast a ray from the camera to the part and anchor the line on the point it hits, not on
  the center. Use two columns sorted by height, and real part names.
- A part whose back was hidden becomes visible from all sides. It must be a closed shell. `check`
  counts the open edges.
- If parts respond to touch, `A.untouched( camera )` lists those that no ray reaches at the current
  opening. On the bell, open and seen from one side, 40 of 218 names stay out of reach: dials behind
  glass, a pinion inside its housing, whatever faces away. Give each one a view that shows it, or
  let the part in front answer for it. The call takes one second with `three-mesh-bvh`, and minutes
  without it. Then tap ten projected points in the real page and compare the label with
  `A.pick( raycaster ).part.name`.
- Buttons, taps, names in several languages, and an opening that does not freeze:
  [touch-and-steps.md](touch-and-steps.md). `model.mjs touch` makes that comparison for every part
  and every step.
- At 0 the merged meshes are drawn. Above 0 the separate parts are drawn. The change must be
  invisible: compare one still at 0 with one at 0.001.

## 5. Collision check

```bash
node "$M/scripts/model.mjs" motion index.html --root . --steps 60          # the machine at work
node "$M/scripts/model.mjs" motion index.html --root . --steps 60 --open   # the exploded view while it opens
```

It reads the matrices of every step, then tests each pair that moves against another. A pair counts
when it goes deeper than 1.25 times its depth at rest, plus the tolerance (0.02% of the object's
diagonal). It prints the parts, the depth in mm, and the time when it happens.

- **Run `--open` after each change of the `explode()` rules.** Stills of the open and the shut model
  never show what crosses in between. Each line gives the moment and the stage of the rule to
  correct. Order of repair: a list of moves, an earlier stage for what stands in the way, then
  another direction. `model.mjs open` is another test: it only times the first opening.
- Without an `Assembly`, `--open` calls `__TJ_APP.explode( t )` and reads the meshes,
  `InstancedMesh` and `BatchedMesh` copies at each step. Name the copies of a batch, or the report
  says `batch 212`: `batch.userData.names = [ 'arm 1/plate 3', ... ]`, one per instance.
- Run the motion that the page plays, then the motion a visitor could cause: every joint to both
  ends, in the worst order.
- Plant a fault on purpose once: let the door open with the bolts out. If the check stays silent,
  the joints are not declared.
- On the 546-part bell: 61 poses, 26,416 pairs, 0 collisions. Three planted faults (interlock
  removed, wheel 60% past its stop, shackle without limit) were all found, with depths of 13.6, 16.1
  and 23.2 mm.
- It first found a real one: six bars that pulled back 2.5 mm into the central bearing. Twelve
  carefully inspected pictures had not shown it.

## 6. Cables, hoses, ropes

A cable between two moving parts has a fixed length and sags. `assets/cable.js` updates it on every
frame in the same buffers: no new geometry, about 0.2 ms, length kept within 0.3%. It imports
nothing from the kit.

```js
import * as THREE from 'three';
import { Cable } from './kit/cable.js';

export function hoseBetween( A, from, to, { length, r, material, tip = [ 0, 0, 0 ], out = [ 0, 1, 0 ] } ) { // from, to: names of the two fittings. tip, out: where the hose leaves a fitting and in which direction, in the local space of the fitting's geometry
  const cable = new Cable( { length, r } ), mesh = new THREE.Mesh( cable.geometry, material ), ends = [ from, to ].map( ( n ) => ( { part: A.parts.find( ( p ) => p.name === n ), at: new THREE.Vector3(), out: new THREE.Vector3() } ) ), m = new THREE.Matrix4();
  const update = () => { // after setPose() and update()
    for ( const e of ends ) { A.matrixOf( e.part, 0, m ); e.at.set( ...tip ).applyMatrix4( m ); e.out.set( ...out ).transformDirection( m ); }
    cable.between( ends[ 0 ].at, ends[ 1 ].at, { outA: ends[ 0 ].out, outB: ends[ 1 ].out } ); mesh.visible = cable.over === 0; // parts taken apart: the hose is hidden
  };
  update(); return { mesh, cable, update };
}
```

- A rope or a chain can leave its hook at any angle: omit `outA` and `outB`. It then deviates from a
  true catenary by at most 3% of its length.
- If `cable.over` is above 0 in any pose, the parts pull the cable beyond its length. Lengthen it,
  or correct the limit of the joint. Shortest length that works: the largest distance over the
  motion, plus 5 to 10%.
- `cable.bend` is the tightest bend radius of the cable. Keep a hose above 4 x `r`, or it kinks. Put
  the fixed fitting close to the axis of the joint, where the distance changes least, and point both
  fittings down. On an arm that turns 90 degrees, the bend went from 2.5 to 5.5 x `r`.
- Sink `tip` 1 mm into the fitting, and give the fitting a ferrule wider than the hose.
- Rope on a drum: `hook.position.copy( rope.wind( angle, { center, axis, radius } ) )`. `angle` is
  the rotation of the drum in radians. The length on the drum and the length in the air add up to
  the same total, so the hook rises by the right amount. One layer: drum width = turns x `pitch`.
  `steps` = 24 x length / ( 2 x pi x radius ).
- `check` and `motion` read the parts of the `Assembly`, not the cable. Run the whole motion once
  and read the largest `over` and the smallest `bend`, then look at three poses.

## 7. Traps

| Seen                                                               | Cause                                                               | Fix                                                                     |
| ------------------------------------------------------------------ | ------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Teeth cut through each other                                       | Second gear not turned to the phase of the first                    | `meshAngle( z1, a1, z2, direction )`, radians                           |
| Gear and rack drift apart                                          | Rack driven in degrees                                              | Radians times the pitch radius                                          |
| Part flies off when the joint turns                                | Origin given in the space of the part                               | `origin` is a point of the closed machine                               |
| Driven joint throws "outside"                                      | Its range is smaller than what drives it                            | Correct the limits of the driver, not the ratio                         |
| Door opens through its own bolts                                   | Limits are fixed numbers                                            | `limits` as a function: interlock                                       |
| A cable stretches like rubber, or vanishes at the edge of the view | One tube scaled between two points; bounds kept from the first pose | `Cable`: constant length, bounds updated                                |
| Clicking picks the wrong copy after a move                         | Stale bounds: 25 of 196 picks were wrong with `InstancedMesh`       | Reset `boundingSphere` and `boundingBox`; `Assembly.update()` does this |
| Pivot lost in another program                                      | Everything was exported in world space                              | `exportRoot()`: one node per joint, at its pivot                        |
