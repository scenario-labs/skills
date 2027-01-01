# Five shapes in plain three.js

Load this when a project cannot include the kit, or when a plan must show the code of its shapes.
Nothing here imports the kit. Together, the blocks form one file, `shapes.js`. Units: meters. The
kit does the same and adds UVs and wear: [parts.md](parts.md).

## Contents

1. The check
2. Plate
3. Spur gear and its partner
4. Turned ring
5. Tube with closed ends
6. Thin sheet, rim and ribs
7. Use them together
8. Traps

## 1. The check

Run it on every new shape. `open` and `bad` must be 0, `volume` must be positive, and `size` must
match the drawing.

```js
import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';

export function audit( g ) {
  const P = g.attributes.position, N = g.attributes.normal, n = g.index ? g.index.count : P.count, ix = ( i ) => ( g.index ? g.index.getX( i ) : i );
  const id = ( i ) => [ P.getX( i ), P.getY( i ), P.getZ( i ) ].map( ( v ) => Math.round( v * 1e5 ) ).join(), edges = new Map(); // points within 0.01 mm of each other count as one
  const [ a, b, c, f, m ] = Array.from( { length: 5 }, () => new THREE.Vector3() ); let bad = 0, open = 0, volume = 0;
  for ( let i = 0; i < n; i += 3 ) {
    const t = [ ix( i ), ix( i + 1 ), ix( i + 2 ) ], k = t.map( id ); if ( new Set( k ).size < 3 ) continue;
    [ a, b, c ].forEach( ( v, j ) => v.fromBufferAttribute( P, t[ j ] ) ); volume += a.dot( f.crossVectors( b, c ) ) / 6;
    f.crossVectors( b.sub( a ), c.sub( a ) ).normalize(); for ( const q of t ) if ( ! ( f.dot( m.fromBufferAttribute( N, q ) ) > 0.2 ) ) bad ++; // NaN counts too
    k.forEach( ( u, j ) => { const v = k[ ( j + 1 ) % 3 ], s = u < v ? 1 : - 1, e = s > 0 ? `${ u }|${ v }` : `${ v }|${ u }`; edges.set( e, ( edges.get( e ) || 0 ) + s ); } );
  }
  for ( const v of edges.values() ) open += Math.abs( v ); g.computeBoundingBox();
  return { open, bad, volume, size: g.boundingBox.getSize( new THREE.Vector3() ).toArray().map( ( v ) => + ( v * 1000 ).toFixed( 3 ) ) }; // mm
}
```

## 2. Plate

`ExtrudeGeometry` grows by `bevelSize` all around and by `bevelThickness` at both ends. Subtract
both, or a 40 mm gear comes out at 41. The last loop gives the bevel strip the normal of the face
along one edge and the normal of the wall along the other. Light rolls over the strip, and the flat
faces stay flat.

```js
export function plate( shape, depth, bevel, curveSegments = 24 ) { // from z = 0 to depth, never larger than the shape
  const g = toCreasedNormals( new THREE.ExtrudeGeometry( shape, { depth: depth - 2 * bevel, bevelThickness: bevel, bevelSize: bevel, bevelOffset: - bevel, bevelSegments: 1, curveSegments } ).translate( 0, 0, bevel ), 0.5 );
  const P = g.attributes.position, N = g.attributes.normal, v = new THREE.Vector3();
  for ( let i = 0; i < P.count; i ++ ) {
    v.fromBufferAttribute( N, i ); if ( Math.abs( v.z ) < 0.1 || Math.abs( v.z ) > 0.95 ) continue; // only the bevel strip
    if ( Math.abs( P.getZ( i ) - depth / 2 ) > depth / 2 - bevel / 2 ) v.set( 0, 0, Math.sign( v.z ) ); else v.setZ( 0 ).normalize();
    N.setXYZ( i, v.x, v.y, v.z );
  }
  return g;
}
```

## 3. Spur gear and its partner

`m` is the module: pitch diameter / teeth. Two gears mesh only if they have the same module. The
distance between their axes is `m * ( z1 + z2 ) / 2`. Tooth 0 points along +X.

```js
export function gearShape( m, z, { bore = 0, play = 0.05, pressure = 20 } = {} ) {
  const A = pressure * Math.PI / 180, r = m * z / 2, base = r * Math.cos( A ), tip = r + m, root = r - 1.25 * m, inv = ( a ) => Math.tan( a ) - a;
  const low = Math.max( base, root + 0.12 * m ), half = ( Math.PI / 2 - play ) / z + inv( A ), pts = [], put = ( q, a ) => pts.push( new THREE.Vector2( Math.cos( a ) * q, Math.sin( a ) * q ) );
  const flank = Array.from( { length: 6 }, ( _, k ) => { const q = low + ( tip - low ) * k / 5; return [ q, half - inv( Math.acos( Math.min( 1, base / q ) ) ) ]; } ); // involute: radius, half angle of the tooth at that radius
  const foot = flank[ 0 ][ 1 ] + ( Math.PI / z - flank[ 0 ][ 1 ] ) * 0.15;
  for ( let i = 0; i < z; i ++ ) {
    const c = i / z * 2 * Math.PI; put( root, c - foot ); for ( const [ q, a ] of flank ) put( q, c - a );
    for ( const [ q, a ] of flank.toReversed() ) put( q, c + a ); put( root, c + foot );
  }
  const s = new THREE.Shape( pts ); if ( bore ) s.holes.push( new THREE.Path().absarc( 0, 0, bore, 0, 2 * Math.PI, true ) ); return s;
}
export const gear = ( m, z, width, o ) => plate( gearShape( m, z, o ), width, 0.08 * m ); // axis +Z
// Angle of the partner when gear 1 stands at a1. direction: angle of the line from axis 1 to axis 2. All in radians
export const partner = ( z1, a1, z2, direction ) => direction + Math.PI + ( ( direction - a1 ) * z1 - Math.PI ) / z2;
```

Set `wheel2.rotation.z = partner( z1, wheel1.rotation.z, z2, direction )` on every frame. The ratio,
the opposite rotation and the phase all come from this one line. For windows in the gear's web, add
more circles to `shape.holes`.

## 4. Turned ring

`LatheGeometry` averages the normals at a corner of the profile, so a flat end shades like a ball.
Here each corner becomes two points, each with the normal of its own face. `bevel: 0` gives a sharp
corner. A larger value gives a bevel with exact shading.

```js
export function ring( profile, { bevel = 0, seg = 96, crease = 0.5 } = {} ) { // profile: closed list of [ radius, y ], counterclockwise with the radius to the right. A radius of 0 gives a solid shaft
  const n = profile.length, V = profile.map( ( p ) => new THREE.Vector2( ...p ) ), pts = [], nor = [], at = ( i ) => V[ ( i + n ) % n ];
  const face = ( i ) => { const d = at( i + 1 ).clone().sub( at( i ) ).normalize(); return new THREE.Vector2( d.y, - d.x ); }; // points outward
  for ( let i = 0; i < n; i ++ ) {
    const p = at( i ), a = face( i - 1 ), b = face( i ), soft = a.dot( b ) > Math.cos( crease ), cut = soft || p.x === 0 ? 0 : bevel; // a slight turn is a curve: one normal, no bevel
    if ( soft ) a.add( b ).normalize(), b.copy( a );
    pts.push( at( i - 1 ).clone().sub( p ).setLength( cut ).add( p ), at( i + 1 ).clone().sub( p ).setLength( cut ).add( p ) ); nor.push( a, b );
  }
  pts.push( pts[ 0 ].clone() ); nor.push( nor[ 0 ] );
  const g = new THREE.LatheGeometry( pts, seg ), N = g.attributes.normal, k = pts.length;
  for ( let i = 0; i < N.count; i ++ ) { const a = Math.floor( i / k ) / seg * 2 * Math.PI, q = nor[ i % k ]; N.setXYZ( i, q.x * Math.sin( a ), q.y, q.x * Math.cos( a ) ); }
  return g; // axis +Y
}
```

## 5. Tube with closed ends

`TubeGeometry` leaves both ends open and takes a single radius. `path` is any `THREE.Curve`.
`radius` may be a function of t.

```js
export function tube( path, radius, { steps = 64, sides = 12, closed = false } = {} ) {
  const R = typeof radius === 'function' ? radius : () => radius, g = new THREE.TubeGeometry( path, steps, 1, sides, closed ), P = g.attributes.position, N = g.attributes.normal, c = new THREE.Vector3(), row = sides + 1;
  for ( let k = 0; k < P.count; k ++ ) { const t = closed ? Math.floor( k / row ) % steps / steps : Math.floor( k / row ) / steps; path.getPointAt( t, c ); const r = R( t ); P.setXYZ( k, c.x + N.getX( k ) * r, c.y + N.getY( k ) * r, c.z + N.getZ( k ) * r ); }
  if ( closed ) return g;
  const caps = [ 0, 1 ].map( ( end ) => { // the caps have their own points, so the ends shade flat
    const d = path.getTangentAt( end ).multiplyScalar( end ? 1 : - 1 ), first = end * steps * row, pos = path.getPointAt( end ).toArray(), nor = d.toArray(), index = [];
    for ( let j = 0; j <= sides; j ++ ) { pos.push( P.getX( first + j ), P.getY( first + j ), P.getZ( first + j ) ); nor.push( d.x, d.y, d.z ); if ( j ) index.push( 0, ...( end ? [ j + 1, j ] : [ j, j + 1 ] ) ); }
    const q = new THREE.BufferGeometry(); q.setAttribute( 'position', new THREE.Float32BufferAttribute( pos, 3 ) ); q.setAttribute( 'normal', new THREE.Float32BufferAttribute( nor, 3 ) );
    q.setAttribute( 'uv', new THREE.Float32BufferAttribute( new Array( ( sides + 2 ) * 2 ).fill( 0 ), 2 ) ); q.setIndex( index ); return q;
  } );
  return mergeGeometries( [ g, ...caps ] );
}
```

## 6. Thin sheet, rim and ribs

A wing, a fan blade, a leaf, a sail, a curved cover. The sheet is a closed shell with a front, a
back and an edge, so it can leave the object and be seen from both sides. `lift( x, y )` is the
height of its middle surface.

```js
export function sheet( outline, lift, thick, rings = 10 ) { // outline: Vector2 list, counterclockwise, every point visible from the middle
  const n = outline.length, mid = outline.reduce( ( s, p ) => s.add( p ), new THREE.Vector2() ).divideScalar( n ), pos = [], nor = [], index = [], q = new THREE.Vector2(), e = 1e-4;
  const up = ( x, y ) => new THREE.Vector3( lift( x - e, y ) - lift( x + e, y ), lift( x, y - e ) - lift( x, y + e ), 2 * e ).normalize();
  const put = ( p, side, out ) => { const u = up( p.x, p.y ); pos.push( p.x + u.x * side * thick / 2, p.y + u.y * side * thick / 2, lift( p.x, p.y ) + u.z * side * thick / 2 ); nor.push( ...( out || u.multiplyScalar( side ) ).toArray() ); };
  for ( const side of [ 1, - 1 ] ) {
    const s = pos.length / 3, tri = ( a, b, c ) => index.push( s + a, s + ( side > 0 ? b : c ), s + ( side > 0 ? c : b ) ); put( mid, side );
    for ( let i = 1; i <= rings; i ++ ) for ( let j = 0; j < n; j ++ ) {
      put( q.lerpVectors( mid, outline[ j ], i / rings ), side ); const k = ( j + 1 ) % n, a = 1 + ( i - 1 ) * n, b = a - n;
      if ( i === 1 ) tri( 0, a + j, a + k ); else { tri( b + j, a + j, a + k ); tri( b + j, a + k, b + k ); }
    }
  }
  const s = pos.length / 3; for ( let j = 0; j < n; j ++ ) { // the edge
    const p = outline[ j ], d = outline[ ( j + 1 ) % n ].clone().sub( outline[ ( j + n - 1 ) % n ] ).normalize(), out = new THREE.Vector3( d.y, - d.x, 0 ), k = s + ( j + 1 ) % n * 2, i = s + j * 2;
    put( p, 1, out ); put( p, - 1, out ); index.push( i, i + 1, k + 1, i, k + 1, k );
  }
  const g = new THREE.BufferGeometry(); g.setAttribute( 'position', new THREE.Float32BufferAttribute( pos, 3 ) ); g.setAttribute( 'normal', new THREE.Float32BufferAttribute( nor, 3 ) ); g.setIndex( index ); return g;
}
export const onSheet = ( points, lift, closed = false ) => new THREE.CatmullRomCurve3( points.map( ( p ) => new THREE.Vector3( p.x, p.y, lift( p.x, p.y ) ) ), closed );
```

## 7. Use them together

```js
export function wing( { length = 0.06, width = 0.018 } = {} ) { // root at x = 0, tip on +X
  const outline = Array.from( { length: 72 }, ( _, i ) => { const a = i / 72 * 2 * Math.PI, x = 0.5 - 0.5 * Math.cos( a ); return new THREE.Vector2( x * length, - Math.sin( a ) * width / 2 * ( 0.55 + 0.6 * x ) ); } );
  const lift = ( x, y ) => 0.12 * x - 1.2 * x * x - 14 * y * y, at = ( i ) => outline[ i % 72 ]; // a slight bow both ways
  const rim = tube( onSheet( outline, lift, true ), 0.0004, { steps: 144, sides: 8, closed: true } );
  const ribs = [ 14, 24, 32, 40, 48, 58 ].map( ( i ) => { // each end stops on the center line of the rim, so it is hidden inside the rim
    const a = at( 0 ), b = at( i ), bow = new THREE.Vector2( ( a.x + b.x ) / 2, b.y * 0.3 ); return tube( onSheet( [ a, bow, b ], lift ), ( t ) => 0.0003 - 0.00015 * t, { steps: 24, sides: 6 } );
  } );
  return { skin: sheet( outline, lift, 0.00012 ), frame: mergeGeometries( [ rim, ...ribs ] ) }; // two parts: two materials
}
export function pair( m = 0.001, z1 = 32, z2 = 12, direction = 0.6 ) { // two gears on their shafts. turn( a ) drives both
  const d = m * ( z1 + z2 ) / 2, steel = new THREE.MeshStandardMaterial( { metalness: 1, roughness: 0.35 } ), group = new THREE.Group();
  const wheel = ( z ) => { const g = new THREE.Group(); g.add( new THREE.Mesh( gear( m, z, 0.004, { bore: 0.00195 } ), steel ), new THREE.Mesh( ring( [ [ 0, - 0.004 ], [ 0.002, - 0.004 ], [ 0.002, 0.008 ], [ 0, 0.008 ] ], { bevel: 0.0002, seg: 32 } ).rotateX( Math.PI / 2 ), steel ) ); group.add( g ); return g; };
  const one = wheel( z1 ), two = wheel( z2 ); two.position.set( Math.cos( direction ) * d, Math.sin( direction ) * d, 0 );
  const turn = ( a ) => { one.rotation.z = a; two.rotation.z = partner( z1, a, z2, direction ); }; turn( 0 ); return { group, turn };
}
```

The radius of the bore is 0.05 mm smaller than that of the shaft: a seated part sinks slightly into
its support, and no gap shows.

## 8. Traps

| Seen                                                | Cause                                                              | Fix                                                 |
| --------------------------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------- |
| The bevel of a gear crosses itself                  | It is wider than half the tip of a tooth                           | `0.08 * m`, never above `0.2 * m`                   |
| Hairlines in a flat face                            | A point in line with its two neighbors: the triangulation drops it | Leave it out of the shape                           |
| A round hole shows corners                          | `curveSegments` is too low                                         | Sides = 4 x the square root of the radius in pixels |
| Small shapes lose their bevel after `mergeVertices` | Its default tolerance is 0.1 mm when the unit is the meter         | `mergeVertices( g, 1e-6 )`                          |
| Teeth drift apart after a while                     | Each gear adds its own small angle per frame                       | One angle, the other from `partner()`               |
| Two transparent layers on one wing                  | `side: DoubleSide` on a closed shell                               | Keep `FrontSide`, and set `depthWrite: false`       |
