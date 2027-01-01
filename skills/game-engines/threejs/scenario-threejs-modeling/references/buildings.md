# Buildings from a plan and photos

Load this for rooms, houses, halls and streets. Code: `assets/building.js`. In the example, `./kit/`
is the copied `assets/` folder. One unit is one meter.

When somebody will walk inside, follow [walkable-house.md](walkable-house.md): it gives the order
from plan to page and calls this one for the shell.

## Contents

1. From paper to numbers
2. The shell, complete example
3. What the kit gives
4. Sizes that make a room believable
5. Photos
6. Gable, sloped ceiling, quarter turn
7. Proof
8. Traps

## 1. From paper to numbers

1. Take the scale from the longest printed dimension, then test it on two others in each direction.
   The same gap on every figure in one direction means a stretched scan. A gap on one figure alone
   means an error. Both cases, and a photographed plan: [plan-and-photos.md](plan-and-photos.md).
2. Without a printed dimension, use an object of known size: door leaf 2.0 to 2.1 m high, stair
   riser 0.17 m, brick course 75 mm, kitchen worktop 0.9 m.
3. Write the outline on the **inner** faces of the walls, counter-clockwise on the page, y up.
   Pixels go down the page: turn them with `bottom - y`, or the house comes out mirrored with every
   length right. Rooms are measured inside. Walls grow outward from there.
4. Openings belong to a wall: center along the wall, width, sill, height. Move the wall and its
   windows follow.
5. Note the source of each number: plan, photo or assumed. Show the assumed ones to the person who
   asked.

## 2. The shell, complete example

```js
import * as THREE from 'three';
import { at, placed } from './kit/forms.js';
import { scaleOf, walls, slab, onWall, windowUnit, doorLeaf, doorFrame, skirting, stair, checkRooms } from './kit/building.js';

export function pumpHouse( material ) {
  const k = scaleOf( 8.4, [ 120, 90 ], [ 960, 90 ] ), P = ( ...p ) => p.map( ( [ x, y ] ) => [ ( x - 120 ) * k, ( 690 - y ) * k ] ); // the scan: 8.4 m is 840 pixels, and its lowest line is pixel 690
  const outline = P( [ 120, 690 ], [ 960, 690 ], [ 960, 90 ], [ 120, 90 ] ), H = 3.2, root = new THREE.Group(), doors = []; // from the bottom left of the page, counter-clockwise
  const openings = {
    south: [ { x: 1.4, w: 1.0, y: 0, h: 2.1 }, { x: 3.6, w: 1.4, y: 0.9, h: 1.6, arch: 0.25 }, { x: 6.6, w: 1.4, y: 0.9, h: 1.6, arch: 0.25 } ],
    east: [ { x: 3, w: 2, y: 0.9, h: 1.6 } ], office: [ { x: 4.6, w: 0.9, y: 0, h: 2.04 } ],
  };
  const W = walls( { outline, height: H, t: 0.3, names: [ 'south', 'east', 'north', 'west' ], partitions: [ { name: 'office', from: [ 5.4, 0 ], to: [ 5.4, 6 ], t: 0.1 } ], openings } );
  const add = ( name, geometry, matrix ) => { const m = new THREE.Mesh( geometry, material ); m.name = name; m.applyMatrix4( matrix || at() ); root.add( m ); return m; };
  for ( const w of W ) add( `wall ${ w.name }`, w.geometry, w.matrix );
  const by = Object.fromEntries( W.map( ( w ) => [ w.name, w ] ) ), grown = [ [ - 0.3, - 0.3 ], [ 8.7, - 0.3 ], [ 8.7, 6.3 ], [ - 0.3, 6.3 ] ];
  add( 'floor', slab( grown, 0.2, { top: 0.0008 } ) ); add( 'ceiling', slab( grown, 0.2, { top: H + 0.1992, holes: [ [ [ 5.72, 2.9 ], [ 6.68, 2.9 ], [ 6.68, 5.9 ], [ 5.72, 5.9 ] ] ] } ) ); // open above the stair
  for ( const n of [ 'south', 'east' ] ) for ( const [ i, o ] of openings[ n ].entries() ) { // everything that fills an opening hangs on its wall
    if ( o.y > 0 ) { const u = windowUnit( o.w + 0.004, o.h + 0.004, { cols: 3, rows: 3, arch: o.arch || 0 } ), m = onWall( by[ n ], o.x, o.y - 0.002, - 0.18 ); add( `window ${ n } ${ i }`, u.frame, m ); add( `glass ${ n } ${ i }`, u.glass, m ); }
    else { add( `lining ${ n } ${ i }`, doorFrame( o.w, o.h, 0.3 ), onWall( by[ n ], o.x, 0, - 0.15 ) ); doors.push( { name: `door ${ n }`, open: - 92, outside: true, leaf: add( `leaf ${ n } ${ i }`, doorLeaf( o.w - 0.07, o.h - 0.045 ), onWall( by[ n ], o.x, 0.007, - 0.13 ).multiply( at( - o.w / 2 + 0.035 ) ) ) } ); } // closed, 6 mm above the floor: createVisit() opens it
  }
  for ( const w of W ) if ( w.name !== 'office' ) add( `skirting ${ w.name }`, skirting( w ), onWall( w, 0, 0 ) );
  const s = stair( { rise: H + 0.2, width: 0.9 } ); add( 'stair steps', s.steps, at( 6.2, 0, - 1.6 ) ); add( 'stair rail', s.rail, at( 6.2, 0, - 1.6 ) );
  root.updateMatrixWorld( true );
  const report = checkRooms( [ // clear sizes read on the plan, not taken from the code above
    { name: 'pump room', poly: [ [ 0, 0 ], [ 5.35, 0 ], [ 5.35, 6 ], [ 0, 6 ] ], height: 3.2 },
    { name: 'office', poly: [ [ 5.45, 0 ], [ 8.4, 0 ], [ 8.4, 6 ], [ 5.45, 6 ] ], height: 3.2 },
  ], root.children.filter( ( m ) => /^(wall|floor|ceiling)/.test( m.name ) ) );
  return { root, report, doors, stair: s };
}
```

`report` gives the largest error of each wall in mm, and the clear height at the point farthest from
the walls. Print it. A room is `ok` under 5 mm. Pass walls, floors and ceilings only. Rays through
an opening are left out. A side without a wall goes in `open: [ index ]`, and a sloped ceiling needs
`at: [ x, y ]`.

## 3. What the kit gives

| Call                                                                 | Gives                                                                                                                   |
| -------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `walls( { outline, height, t, names, partitions, openings, tops } )` | One closed solid per wall, mitred corners, faces cut on one grid, UVs in meters. Refuses a clockwise outline with names |
| `onWall( wall, x, y, z )`                                            | A frame on a wall: x along it, y up, z into the room. `z = -t` is the outer face                                        |
| `slab( poly, t, { holes, top, slope } )`                             | Floor, ceiling, landing, with a hole for the stair. `slope`: a ceiling under a roof                                     |
| `trim( profile, points )`                                            | A profile along a polyline, mitred: skirting, cornice, casing, handrail                                                 |
| `windowUnit`, `doorFrame`, `doorLeaf`, `stair`, `stairTurn`          | Millwork that closes, with real thicknesses                                                                             |
| `checkRooms( rooms, meshes )`                                        | Rays toward every wall, at seven places and three heights, against the plan. The largest error counts                   |

`stair` chooses the number of steps, so that two risers and one going give 0.60 to 0.65 m. It
returns `run`, the distance from the foot to the edge of the upper floor, and `ok`.

## 4. Sizes that make a room believable

| Item                                     | Meters                                  |
| ---------------------------------------- | --------------------------------------- |
| Outer wall, partition, floor thickness   | 0.25 to 0.4, 0.07 to 0.12, 0.2 to 0.3   |
| Door leaf, casing width, skirting height | 0.73 to 0.93 x 2.04, 0.07, 0.07 to 0.12 |
| Window sill in a room, over a worktop    | 0.85 to 0.95, 1.05 to 1.1               |
| Seat, table, worktop, bar top            | 0.45, 0.75, 0.90, 1.10                  |
| Free width to walk, to pull a chair      | 0.8, 0.6 behind the table edge          |
| Base unit depth, wall unit depth         | 0.6, 0.35                               |
| Eye of a standing visitor                | 1.6                                     |

Furniture is made like a machine: `block`, `plate`, `turned`, `pad` for cushions, `drape` for
covers. Legs carry a top, a top carries things. Leave the gaps that cabinetmakers leave: 2 to 3 mm
around doors and drawers.

## 5. Photos

- A photo gives heights and materials, the plan gives positions. The job, with the plan as known
  places and the heights as `params`, is in [plan-and-photos.md](plan-and-photos.md).
- `model.mjs lens photo.jpg` reads the focal length. Never guess the angle of a phone photo: it runs
  from 28 to 106 degrees, depending on the lens and how the phone was held.
- Match one photo with a still from the same camera, side by side, before furnishing.

## 6. Gable, sloped ceiling, quarter turn

```js
import { walls, slab, stairTurn } from './kit/building.js';

const outline = [ [ 0, 0 ], [ 6, 0 ], [ 6, 5 ], [ 0, 5 ] ], gable = [ [ 0, 1.2 ], [ 3, 3.6 ], [ 6, 1.2 ] ]; // [ along the wall, height ]: eaves, ridge, eaves
export const attic = walls( { outline, height: 1.2, t: 0.3, names: [ 'south', 'east', 'north', 'west' ],
  tops: { south: gable, north: gable }, openings: { south: [ { x: 3, w: 0.9, y: 0.9, h: 1.3 } ] } } );
export const ceilings = [ slab( [ [ 0, 0 ], [ 3, 0 ], [ 3, 5 ], [ 0, 5 ] ], 0.2, { top: 1.4, slope: [ 0.8, 0 ] } ), // rises 0.8 m per meter along x. top: at the origin of the plan
  slab( [ [ 3, 0 ], [ 6, 0 ], [ 6, 5 ], [ 3, 5 ] ], 0.2, { top: 6.2, slope: [ - 0.8, 0 ] } ) ];
export const turn = stairTurn( { rise: 2.8, width: 0.9, going: 0.25, turn: 1, winders: 0 } ); // turn: 1 to the left as you climb, -1 to the right. winders: 0 a landing, 3 winders
```

- A lean-to is a top of two points. Each further point in the list changes the slope. A window may
  rise into the gable, under the slope.
- `stairTurn` returns `steps`, `rail`, `depth`, `exit` (the edge of the upper floor), `lower` and
  `ok`. Its foot is at z = 0 and it climbs toward -z. The two outer sides of the turn stand against
  walls.
- Read the landing on the section: `lower` is the number of risers before it. Three winders save two
  goings, and their going is 0.236 m in the middle of a flight of 0.9 m.
- The visitor climbs winders on their outer half. Against the newel he stops, since two risers meet
  under one foot. Put a route point on the middle of each winder.
- Headroom: cast a ray up from each tread, turn included. Under a roof, count the floor where 1.8 m
  remain, and show that line.

## 7. Proof

1. `checkRooms`: every room of the plan, each under 5 mm.
2. `model.mjs check` on the page: no crack, no gap, no face in one plane. A leaf closed with its
   play touches nothing: model its hinges, or add `--anchor leaf`.
3. A top view without the ceiling, laid over the plan.
4. A walk at eye height through every door. The camera must never pass through a jamb.

## 8. Traps

| Seen                                               | Cause                                                        | Fix                                                                           |
| -------------------------------------------------- | ------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| Thin bright lines along walls                      | T-junctions: strips cut at other heights than their neighbor | Cut both faces on one grid, as `wall()` does. Count open edges, 0             |
| 28 open edges at each door                         | The door was a hole that reaches the floor                   | A door is a notch in the outline                                              |
| Cracks between two windows on one sill line        | `ShapeUtils` drops points that lie in a straight line        | `faces()` in `assets/forms.js` keeps them                                     |
| Texture stretched or at another scale on cut walls | Boolean result: 85% of the area had a wrong scale            | Walls from strips. Keep booleans for odd shapes                               |
| Room too small by one wall                         | Outline taken on the wall axis                               | Inner faces                                                                   |
| House mirrored, every room at 0 mm                 | Pixels used as plan y                                        | `bottom - y`, then the outline counter-clockwise. World = `( x, height, -y )` |
| Skirting runs across a door                        | Trim made from the outline alone                             | `skirting( wall )` stops at each casing                                       |
| Light leaks at the corners                         | Walls that only touch                                        | Mitres, and slabs that reach the outer faces                                  |
