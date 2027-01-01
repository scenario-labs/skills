# The kit of forms and parts

Load this when writing geometry. Copy the folder `assets/` into the project and import it as
`./kit/`. No build step. For a project that cannot carry the kit, five shapes in plain three.js:
[shapes-in-code.md](shapes-in-code.md). Needs `three`, and `three-mesh-bvh` 0.9.18 for `bake.js` and
`visit.js`.

## Contents

1. Conventions
2. Forms
3. Parts
4. Arrays along things
5. A panel in twenty lines
6. A shape of your own
7. Bevels and normals
8. Ends, joints and round edges
9. Traps

## 1. Conventions

- Meters. Small parts stand on y = 0 with their axis along +Y. Plates lie in XY with their thickness
  along +Z.
- Every form returns a `BufferGeometry` with `position`, `normal`, `uv` in meters and `edge`: 1 on a
  bevel, 0 on a flat face.
- `at( x, y, z, rx, ry, rz )` is a matrix, angles in degrees. `placed( g, m )` copies a geometry
  through it. `join( a, [ b, matrix ] )` merges.
- `check( g )` counts open edges, faces against their normals, needles and NaN. Run it on every new
  form. 0 open and 0 bad.
- `frames` carries a direction along a curve without twist. Frenet frames flip at each inflection.

## 2. Forms

| Call                                                  | Use                                                                                 | Watch                                                                                                                                                                           |
| ----------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plate( outline, { holes, depth, bevel, band } )`     | Anything cut from sheet or bar                                                      | Bevel smaller than any corner radius and notch                                                                                                                                  |
| `turned( profile, { bevel, seg, closed, step } )`     | Anything made on a lathe. Profile = `[ radius, y ]`, third value rounds that corner | `closed: true` for a ring. `step: 0.01` on a shaft or a column that gets baked occlusion: without it the only rows are at the ends, and one shadow smears over the whole length |
| `block( w, h, d, bevel )`                             | Bars, beams, feet                                                                   | Four sides beveled plus both faces                                                                                                                                              |
| `sweep( curve, { section, size, closed, caps } )`     | Tubes, rails, cables, horns: `size` may be a function                               | Section smaller than the tightest bend                                                                                                                                          |
| `piped( points, r )`                                  | Path of a pipe: straight runs and arcs                                              | Give it to `sweep`                                                                                                                                                              |
| `wrap( plate, R )`                                    | A flat plate rolled round a cylinder, holes included                                | Cut long shells in real sheets, joined at riveted seams                                                                                                                         |
| `onto( plate, curve, { radius, from, turn, flare } )` | The same plate bent onto a limb that curves and tapers: armor, straps, borders      | `radius( t )` is what it sits on, such as the collar under it                                                                                                                   |
| `grained( g, axis )`                                  | UVs laid so that wood grain follows the length of the part                          | See below                                                                                                                                                                       |
| `mirrored( g, axis )`                                 | Left from right, faces turned                                                       | Never a negative scale                                                                                                                                                          |
| `weightedNormals( g )`                                | Normals of a joined or imported hard shape                                          | Lower `cut` when small faces must stay flat                                                                                                                                     |

**Wood grain.** Most pictures of wood have the grain along v. `plate` and `block` lay the map flat
on x and y, and `sweep` runs u along its curve, so half of the parts get their grain across. Call
`grained( g )` on each board before it is placed: the grain follows the longest side. For a swept
part: `grained( g, 'curve' )`. Third value: another place on the picture for each board. _Check:_
one still with all the boards, grain along each of them. With `surface.js`, which needs no UVs, pass
`grain: 'x' | 'y' | 'z'` instead.

Outlines: `rect`, `disc`, `ngon`, `arc`, then `fillet( points, r )`. A point `[ x, y, r ]` has its
own radius.

## 3. Parts

| Family                           | Calls                                                                                                                                                                          |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Fasteners, `d` = thread diameter | `boltHead`, `bolt`, `nut`, `washer`, `rod`, `rivet`, `screw`, `hex`                                                                                                            |
| Gears                            | `gear`, `gearDistance`, `meshAngle`, `rack`, `rackShift`                                                                                                                       |
| Hands                            | `handwheel`, `knob`                                                                                                                                                            |
| Lines                            | `hose`, `hanging`, `link` with `chainOn`, `spring`, `saddle`, `looseEnds`. Between moving parts or on a drum: `Cable` of `cable.js`, section 6 of [mechanics.md](mechanics.md) |
| Skins                            | `louver`, `panel`, `gauge`                                                                                                                                                     |
| Text                             | `letters` (stroke capitals, no font file), `canvasLetters` (any loaded font, or a mark), then `raised`, `flat`, `engraved`                                                     |
| Soft                             | `pad` (cushion and its cord), `drape` with `collide` (cloth that falls and rests)                                                                                              |
| On a round shell                 | `shellHole`, `branch`, `branchSeam`, `weld`                                                                                                                                    |

The comment above each function gives its axis and its options.

## 4. Arrays along things

They return points or matrices, never meshes. Give the list to
`Assembly.part( name, geometry, { at: list } )`, and it becomes one instanced draw.

| Call                                            | Puts copies                                                                              |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `ring( n, r )`                                  | On a circle: `[ x, y, angle ]`                                                           |
| `around( radius, y, n )`                        | Around a turned body, axis along the slope                                               |
| `along( curve, n, { up } )`                     | Along a path                                                                             |
| `onLimb( curve, { radius, size, rows, pack } )` | Suckers, scales or studs on a limb that bends and tapers                                 |
| `links( curve, { radius, length, gap } )`       | Segments of a limb: armor, vertebrae, bellows. Returns the place, size and joint of each |
| `seat( point, normal, turn )`                   | One part on any surface                                                                  |

`onLimb` steps by the size of the part, so scales shrink with the limb and keep the same overlap. A
fixed step leaves holes at one end and a pile at the other.

**An armored limb.** Each plate bends with the limb. A straight tube per segment looks like a row of
thimbles, and a cable drawn straight from joint to joint leaves the arm.

```js
import * as THREE from 'three';
import { plate, rect, fillet, onto, sweep, framesOn, disc } from './kit/forms.js';
import { links } from './kit/parts.js';

export function armored( A, curve, radius, up ) { // radius( t ), t from 0 to 1. up: where the back of the limb looks at its start, such as [ 0, 1, 0 ]
  const L = curve.getLength(), F = framesOn( curve, 240, { up } ), list = links( curve, { radius, length: 1.1, gap: 0.26, up } );
  const line = ( deg, k ) => new THREE.CatmullRomCurve3( F.filter( ( _, i ) => i % 6 === 0 ).map( ( f, i, all ) => { const a = deg * Math.PI / 180, r = radius( i / ( all.length - 1 ) ) * k; return f.p.clone().addScaledVector( f.n, Math.cos( a ) * r ).addScaledVector( f.b, Math.sin( a ) * r ); } ) ); // stays at one angle around the limb
  A.part( 'core', sweep( curve, { section: disc( 1, 0, 0, 20 ), size: ( t ) => radius( t ) * 0.52, steps: 120, up } ) );
  for ( const [ i, deg ] of [ 130, 180, 230 ].entries() ) A.part( `cable ${ i + 1 }`, sweep( line( deg, 0.68 ), { section: disc( 1, 0, 0, 10 ), size: ( t ) => radius( t ) * 0.135, steps: 120 } ) );
  for ( const [ i, k ] of list.entries() ) for ( const [ name, w, turn ] of [ [ 'back', 2.7, 0 ], [ 'left', 0.95, 110 ], [ 'right', 0.95, - 110 ] ] ) {
    const g = plate( fillet( rect( k.r * w, k.size ), k.r * 0.16 ), { depth: k.r * 0.15, bevel: k.r * 0.03 } );
    A.part( `link ${ i + 1 }/${ name }`, onto( g, curve, { radius: ( t ) => radius( t ) * 0.845, from: k.from, up, turn, flare: k.r * 0.1 } ) );
    A.explode( 1, `link ${ i + 1 }/${ name }`, turn ? k.axis.map( ( v ) => v * Math.sign( turn ) * 0.16 ) : k.out.clone().multiplyScalar( 0.16 ).toArray() ); // side plates leave along the axis of the bend
  }
  return list; // k.joint carries a collar or a pivot, k.origin and k.axis go to A.joint()
}
```

The same `up` goes to every call, or the plates turn away from the cables. `links` shortens a link
where the limb turns more than `hollow`, 0.6 radian. The curve itself, from a picture: section 3 of
[reading-a-picture.md](reading-a-picture.md).

## 5. A panel in twenty lines

```js
import { rect, fillet, plate, at } from './kit/forms.js';
import { louver, gauge, screw, rivet, letters, raised, along, knob } from './kit/parts.js';
import { Path } from './kit/forms.js';
import { Assembly } from './kit/assembly.js';

export function controlPanel() {
  const A = new Assembly(), T = 0.003, on = ( x, y, z = T, spin = 0 ) => at( x, y, z - 0.0003, 90 ).multiply( at( 0, 0, 0, 0, spin ) ); // seated on the front, axis toward the viewer
  A.part( 'panel', plate( fillet( rect( 0.6, 0.4 ), 0.012 ), { depth: T, bevel: 0.0008 } ), { kind: 'machine' } );
  A.part( 'rivets', rivet( 0.006 ), { at: along( new Path( ( t ) => [ - 0.28 + 0.56 * t, 0.185, T ] ), 15, { up: [ 0, 0, 1 ] } ), kind: 'steel' } );
  A.part( 'vent', louver( 0.2, 0.13, { blades: 6 } ), { at: at( - 0.17, - 0.1, T - 0.0003 ), kind: 'steel' } );
  A.part( 'vent screws', screw( 0.005 ), { kind: 'brass', at: [ [ - 1, - 1 ], [ 1, - 1 ], [ 1, 1 ], [ - 1, 1 ] ].map( ( [ a, b ], i ) => on( - 0.17 + a * 0.091, - 0.1 + b * 0.056, T + 0.0117, i * 47 ) ) } ); // slots never line up
  const G = gauge( 0.06, { label: ( i ) => i * 2, unit: 'BAR' } ), m = at( 0.17, 0.05, T - 0.0003 );
  A.joint( 'needle', { origin: [ 0.17, 0.05, 0 ], axis: [ 0, 0, 1 ], limits: [ - 270, 0 ] } );
  A.part( 'gauge body', G.body, { at: m, kind: 'brass' } ).part( 'gauge dial', G.dial, { at: m, kind: 'dial' } );
  A.part( 'gauge marks', G.marks, { at: m, kind: 'black', noShadow: true } ).part( 'gauge needle', G.needle, { at: m, kind: 'black', joint: 'needle' } );
  for ( const [ i, x ] of [ 0.11, 0.17, 0.23 ].entries() ) A.part( `knob ${ i + 1 }`, knob( 0.018, 0.02 ), { at: on( x, - 0.09, T, i * 25 ), kind: 'black' } );
  A.part( 'name', raised( letters( 'BILGE PUMP', { height: 0.022 } ), 0.0025, 0.0004 ), { at: at( - 0.17, 0.09, T - 0.0003 ), kind: 'brass', wear: 0.6 } );
  A.setPose( { needle: - 95 } ); return A;
}
```

## 6. A shape of your own

Use `Build` when no form fits: `v( x, y, z, nx, ny, nz, u, v, edge )` returns an index, then `tri`
and `quad`, counter-clockwise from outside. Give each side of a hard corner its own vertices. Give
the bevel strip the normal of face A on one side and of face B on the other. Then the light rolls
over one strip, and nothing else has to be computed.

## 7. Bevels and normals

- Size the bevel for the main camera: 5 to 9 pixels reads as machined. Under 1 pixel it does not
  exist, at 16 it looks like soap. In space that is 0.75 to 1.5% of the part.
- One strip is enough while it is under about 25 pixels. Three strips doubled the triangles of a
  bearing for a difference nobody sees from the main camera.
- `band` adds a row of vertices beside the bevel. The `edge` value then ends there. Without it a
  large face counts as one edge, and its paint wears off everywhere.
- `LatheGeometry` averages the normals of a profile corner, so a flat end shades like a ball.
  `turned` splits the corner.
- `toCreasedNormals` gives three vertices per triangle and wobbles on faces cut into slivers. On the
  bearing: 25,968 vertices, against 7,140 from the builder.

## 8. Ends, joints and round edges

Three faults that a person sees first and no contact check reports.

**A limb leaves the body through a finished joint.** A wide sleeve with thin rods inside reads as
empty. Size the opening on what comes out: at most 1.3 times its width. If not, close it with a
collar, a gland, a boot or a stack of rings. _Check:_ one close-up per kind of joint, looking into
the opening. You must see parts, not a dark hole.

**No tube or stem ends in the air.** Each end goes into a fitting, a wall or a cap. _Check:_ the
test below, then pictures from the back and from above. The main view hides these ends.

```js
import { looseEnds } from './kit/parts.js';

export const loose = ( lines, solids ) => lines.flatMap( ( { name, curve, r } ) => looseEnds( curve, r, solids )
  .map( ( end ) => `${ name }, ${ end ? 'end' : 'start' }` ) ); // solids: every closed mesh except the tube itself. Must return []
```

**A round edge seen up close needs sides counted in pixels.** `disc` and `turned` allow 0.4 mm of
error, whatever the view. For 0.3 px of error, sides = 4 x the square root of the radius in pixels:

| Radius on screen | 25 px | 100 px | 400 px | 900 px |
| ---------------- | ----- | ------ | ------ | ------ |
| `seg`            | 20    | 40     | 80     | 120    |

Pixels = radius / distance / tan( fov / 2 ) x picture height / 2, at the closest view the page
allows. Pass it as `disc( r, 0, 0, seg )` or `turned( profile, { seg } )`. _Check:_ the closest view
at full size, edge against a plain background.

## 9. Traps

| Seen                                                 | Cause                                                                                                    | Fix                                                                               |
| ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Round hole lit from inside                           | Outline reversed, normals of its arcs not                                                                | `cw()` and `ccw()` turn both                                                      |
| Bevel folds into a star                              | Bevel wider than a notch, a flute or a corner radius                                                     | Smaller bevel. Flutes: at most 1.25 x radius / count                              |
| Hairline cracks in a flat face with holes or letters | `ShapeUtils` drops points in line with their neighbors                                                   | `faces( outline, holes )`                                                         |
| Seam open in a closed ring or cord                   | One-sided tangent at both ends of a closed curve                                                         | `sweep( ..., { closed: true } )` averages them                                    |
| Curved plate with ten times the triangles            | Subdivided in both directions                                                                            | Cut only across the bend, as `wrap` does: 18,388 became 8,652                     |
| Mirrored part black, only when instanced             | Negative scale: right on a `Mesh`, inside out in `InstancedMesh`, `BatchedMesh` and after `applyMatrix4` | `mirrored()`                                                                      |
| Cloth falls through a thin shelf                     | A point past the middle of the collider leaves by the wrong side                                         | Make the collider deep, down to the floor                                         |
| Pinned cloth hangs like rubber                       | Springs too weak for the weight                                                                          | `drape` limits the distance to each pin. Read `userData.stretch`, under about 1.2 |
| An extruded gear or plate is too large               | `ExtrudeGeometry` adds `bevelSize` all round and twice `bevelThickness` to `depth`                       | `bevelOffset: - bevelSize`, and `depth - 2 * bevelThickness`                      |
| No text without network                              | `TTFLoader` in r188 imports its parser from a public CDN                                                 | `letters`, `canvasLetters`, or a font file in JSON                                |
| Cushion with a ridge on each diagonal                | Crown made from shrinking outlines                                                                       | Crown from x and y, as `pad` does                                                 |
