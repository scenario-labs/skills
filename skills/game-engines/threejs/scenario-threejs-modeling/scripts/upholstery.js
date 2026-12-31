// upholstery.js: sewn forms in code. Seat blocks, back cushions, loose pillows, a thrown blanket, a pile rug. Copy it into the project.
// Needs only `three`, runs once at build time, works on every renderer. Units are meters, y is up, UVs are in meters.
// A part is { geometry, sdf }. sdf( [ x, y, z ] ) is the distance to its surface, negative inside. The same function keeps parts out of one another and shades their contacts.
import * as THREE from 'three';
const { abs, exp, max, min, hypot, sign, sin, cos, sqrt, round, floor, PI } = Math, clamp = ( x, a = 0, b = 1 ) => min( b, max( a, x ) );
const random = ( seed ) => () => { seed = ( seed + 0x6d2b79f5 ) | 0; let t = Math.imul( seed ^ ( seed >>> 15 ), 1 | seed ); t = ( t + Math.imul( t ^ ( t >>> 7 ), 61 | t ) ) ^ t; return ( ( t ^ ( t >>> 14 ) ) >>> 0 ) / 4294967296; };
const hash = ( x, y, z ) => { let h = Math.imul( x, 374761393 ) ^ Math.imul( y, 668265263 ) ^ Math.imul( z, 1274126177 ); h = Math.imul( h ^ ( h >>> 13 ), 1103515245 ); return ( ( h ^ ( h >>> 16 ) ) >>> 0 ) / 4294967295; };
const noise = ( x, y, z = 0 ) => { const X = floor( x ), Y = floor( y ), Z = floor( z ), s = ( t ) => t * t * ( 3 - 2 * t ), u = s( x - X ), v = s( y - Y ), w = s( z - Z ), m = ( a, b, t ) => a + ( b - a ) * t, q = ( k ) => m( m( hash( X, Y, Z + k ), hash( X + 1, Y, Z + k ), u ), m( hash( X, Y + 1, Z + k ), hash( X + 1, Y + 1, Z + k ), u ), v ); return 2 * m( q( 0 ), q( 1 ), w ) - 1; }; // -1 to 1

// Normals that ignore UV seams: vertices at one place share one normal. Call it after any change of the positions
export function smooth( g ) {
  const P = g.attributes.position.array, I = g.index.array, n = P.length / 3, N = new Float32Array( P.length ); let id = g.userData.twin;
  if ( ! id ) { const seen = new Map(); id = g.userData.twin = new Int32Array( n ); for ( let i = 0; i < n; i ++ ) { const k = `${ round( P[ 3 * i ] * 1e5 ) },${ round( P[ 3 * i + 1 ] * 1e5 ) },${ round( P[ 3 * i + 2 ] * 1e5 ) }`; if ( ! seen.has( k ) ) seen.set( k, i ); id[ i ] = seen.get( k ); } }
  for ( let t = 0; t < I.length; t += 3 ) { const [ a, b, c ] = [ I[ t ] * 3, I[ t + 1 ] * 3, I[ t + 2 ] * 3 ], x = P[ b ] - P[ a ], y = P[ b + 1 ] - P[ a + 1 ], z = P[ b + 2 ] - P[ a + 2 ], X = P[ c ] - P[ a ], Y = P[ c + 1 ] - P[ a + 1 ], Z = P[ c + 2 ] - P[ a + 2 ], nx = y * Z - z * Y, ny = z * X - x * Z, nz = x * Y - y * X; for ( let k = 0; k < 3; k ++ ) { const j = id[ I[ t + k ] ] * 3; N[ j ] += nx; N[ j + 1 ] += ny; N[ j + 2 ] += nz; } }
  for ( let i = 0; i < n; i ++ ) { const j = id[ i ] * 3, l = i * 3 === j ? hypot( N[ j ], N[ j + 1 ], N[ j + 2 ] ) || 1 : 1; for ( let k = 0; k < 3; k ++ ) N[ 3 * i + k ] = N[ j + k ] / l; }
  g.setAttribute( 'normal', new THREE.BufferAttribute( N, 3 ) ); return g;
}
const pack = ( P, U, I ) => { const g = new THREE.BufferGeometry(); g.setAttribute( 'position', new THREE.Float32BufferAttribute( P, 3 ) ); g.setAttribute( 'uv', new THREE.Float32BufferAttribute( U, 2 ) ); g.setIndex( I ); return smooth( g ); };

// Block with round edges: seat, back, arm, plinth, mattress. w along x, h along y, d along z, centered on the origin.
// r: edge radius, 0.03 firm to 0.09 plump. crown: { 'y+': 0.03 } swells that face. dents: [ { at: [ x, z ], r, depth } ] where somebody sat.
// seams: [ [ 'y', 0.07 ] ] a stitched line where the plane y = 0.07 cuts the block. Put it at h / 2 - r, where the edge starts to turn.
// pucker: depth of the folds that a seam gathers. stops: [ [ 'x', 0.38, 1 ] ] a neighbor's plane: the block goes flat against it and never crosses it. The last value is the side of the neighbor.
export function cushion( { w, h, d, r = 0.05, crown = {}, dents = [], seams = [], stops = [], pucker = 0.003, wave = 0.003, sink = 0.0035, step = 0.022, seed = 1 } ) {
  const H = [ w / 2, h / 2, d / 2 ], R = min( r, ...H.map( ( v ) => v * 0.98 ) ), I = H.map( ( v ) => v - R ), ax = ( c ) => 'xyz'.indexOf( c ), S = seams.map( ( [ c, at ] ) => [ ax( c ), at ] ), W = 0.0042, C = Object.entries( crown ).map( ( [ k, v ] ) => [ ax( k[ 0 ] ), k[ 1 ] === '-' ? - 1 : 1, v ] ), stop = stops.map( ( [ c, at, s ] ) => [ ax( c ), at, s ] );
  if ( dents.length && ! crown[ 'y+' ] ) C.push( [ 1, 1, 0 ] );
  const swell = ( p, a, s, v ) => { const U = p[ ( a + 1 ) % 3 ] / H[ ( a + 1 ) % 3 ], V = p[ ( a + 2 ) % 3 ] / H[ ( a + 2 ) % 3 ]; let b = v * max( 0, 1 - abs( U ) ** 2.6 ) * max( 0, 1 - abs( V ) ** 2.6 ); if ( a === 1 && s > 0 ) for ( const q of dents ) b -= q.depth * exp( - ( ( p[ 0 ] - q.at[ 0 ] ) ** 2 + ( p[ 2 ] - q.at[ 1 ] ) ** 2 ) / q.r ** 2 ); return b; };
  const lines = [ 0, 1, 2 ].map( ( a ) => { const m = max( 1, round( ( 2 * I[ a ] ) / step ) ), near = S.filter( ( s ) => s[ 0 ] === a ), k = max( 3, Math.ceil( R / step * 1.2 ) ); let L = Array.from( { length: m + 1 }, ( _, i ) => - I[ a ] + ( 2 * I[ a ] * i ) / m ); for ( let i = 1; i <= k; i ++ ) { const t = I[ a ] + R * Math.tan( ( PI / 4 ) * i / k ); L.push( t, - t ); } L = L.filter( ( x ) => abs( x ) >= H[ a ] - 1e-9 || ! near.some( ( s ) => abs( x - s[ 1 ] ) < W * 3.4 ) ); for ( const s of near ) for ( const o of [ - 2.6, - 1.7, - 1, - 0.5, 0, 0.5, 1, 1.7, 2.6 ] ) if ( abs( s[ 1 ] + o * W ) < H[ a ] - 1e-4 ) L.push( s[ 1 ] + o * W ); return L.sort( ( x, y ) => x - y ); } );
  const arc = ( x, a ) => abs( x ) <= I[ a ] ? x : sign( x ) * ( I[ a ] + R * Math.atan( ( abs( x ) - I[ a ] ) / R ) ), L = I.map( ( v ) => v + R * PI / 4 ), P = [], U = [], X = [];
  for ( const a of [ 0, 1, 2 ] ) for ( const s of [ 1, - 1 ] ) {
    const u = ( a + 1 ) % 3, v = ( a + 2 ) % 3, A = lines[ u ], B = lines[ v ], base = P.length / 3;
    for ( const cv of B ) for ( const cu of A ) {
      const c = []; c[ a ] = s * H[ a ]; c[ u ] = cu; c[ v ] = cv; const q = c.map( ( x, k ) => clamp( x, - I[ k ], I[ k ] ) ), e = c.map( ( x, k ) => x - q[ k ] ), l = hypot( ...e ), n = e.map( ( x ) => x / l ), p = q.map( ( x, k ) => x + n[ k ] * R );
      let off = wave * noise( p[ 0 ] * 6 + seed * 3.1, p[ 1 ] * 6, p[ 2 ] * 6 + seed );
      for ( const [ k, at ] of S ) { const D = abs( p[ k ] - at ), g = 1 - abs( n[ k ] ), f = 34, o = p.slice(); o[ k ] *= 5 / f; off += g * ( - sink * exp( - ( ( D / W ) ** 2 ) ) + pucker * noise( o[ 0 ] * f + seed * 9.7, o[ 1 ] * f, o[ 2 ] * f + seed ) * exp( - D / 0.045 ) * ( 1 - exp( - D / 0.006 ) ) ); }
      for ( const [ k, t, m ] of C ) if ( t * p[ k ] > 0 ) p[ k ] *= 1 + swell( p, k, t, m ) / H[ k ];
      for ( let k = 0; k < 3; k ++ ) p[ k ] += n[ k ] * off;
      for ( const [ k, at, t ] of stop ) p[ k ] = at - t * 0.005 * Math.log1p( exp( min( 50, ( t * ( at - p[ k ] ) ) / 0.005 ) ) ) - ( t * ( at - p[ k ] ) > 0.25 ? t * ( t * ( at - p[ k ] ) - 0.25 ) : 0 );
      P.push( ...p ); const x = arc( c[ 0 ], 0 ), y = arc( c[ 1 ], 1 ), z = arc( c[ 2 ], 2 ), j = seed * 0.37; // the weave runs on from the front to the top and to the sides
      U.push( ...( a === 0 ? [ s * ( L[ 0 ] + L[ 2 ] - z ) + j, y ] : a === 1 ? [ x + j, s * ( L[ 1 ] + L[ 2 ] - z ) ] : [ ( s > 0 ? x : 2 * L[ 0 ] + 2 * L[ 2 ] - x ) + j, y ] ) );
    }
    const m = A.length; for ( let j = 0; j < B.length - 1; j ++ ) for ( let i = 0; i < m - 1; i ++ ) { const b = base + j * m + i, c = b + 1, e = c + m, f = b + m; if ( s > 0 ) X.push( b, c, e, b, e, f ); else X.push( b, e, c, b, f, e ); }
  }
  const most = max( 0, ...C.map( ( c ) => c[ 2 ] ) ), sdf = ( p ) => { const q = [ p[ 0 ], p[ 1 ], p[ 2 ] ], far = hypot( max( 0, abs( q[ 0 ] ) - H[ 0 ] ), max( 0, abs( q[ 1 ] ) - H[ 1 ] ), max( 0, abs( q[ 2 ] ) - H[ 2 ] ) ) - most; if ( far > 0.03 ) return far; for ( const [ k, t, m ] of C ) if ( t * q[ k ] > 0 ) q[ k ] /= max( 0.3, 1 + swell( q, k, t, m ) / H[ k ] ); const x = abs( q[ 0 ] ) - I[ 0 ], y = abs( q[ 1 ] ) - I[ 1 ], z = abs( q[ 2 ] ) - I[ 2 ]; let D = hypot( max( x, 0 ), max( y, 0 ), max( z, 0 ) ) + min( max( x, y, z ), 0 ) - R; for ( const [ k, at, t ] of stop ) D = max( D, t * ( p[ k ] - at ) ); return D; };
  return { geometry: pack( P, U, X ), sdf };
}

// Loose pillow, two covers sewn at the rim. w along x, h along y, thickness t along z. pinch: how far the sides are drawn in, which leaves the corners out as ears.
// chop: depth of the dent a hand leaves in the top edge. piping: radius of a cord in the seam, 0 for a plain seam
export function pillow( { w, h, t, pinch = 0.05, chop = 0, piping = 0, folds = 0.005, n = 50, seed = 1 } ) {
  const T = Array.from( { length: n + 1 }, ( _, i ) => { const s = ( 2 * i ) / n - 1; return 0.3 * s + 0.7 * sin( ( PI / 2 ) * s ); } ), P = [], U = [], X = [], rim = [];
  const thick = ( u, v ) => { const A = max( 0, 1 - abs( u ) ** 3 ), B = max( 0, 1 - abs( v ) ** 3 ), both = A * B, least = ( A * B ) / ( A + B + 1e-6 ) * 1.55; let k = ( t / 2 ) * sqrt( min( 1, both * 0.55 + least * 0.45 ) ); if ( chop ) k *= 1 - 0.45 * exp( - ( ( u / 0.3 ) ** 2 ) ) * clamp( ( v + 0.1 ) / 1.1 ) ** 1.5; return k; };
  const place = ( u, v ) => { let x = ( w / 2 ) * u * ( 1 - pinch * ( 1 - v * v ) * abs( u ) ** 3 ), y = ( h / 2 ) * v * ( 1 - pinch * ( 1 - u * u ) * abs( v ) ** 3 ); if ( chop ) y -= chop * exp( - ( ( u / 0.34 ) ** 2 ) ) * clamp( ( v + 0.2 ) / 1.2 ) ** 2; return [ x, y ]; };
  for ( const s of [ 1, - 1 ] ) { const base = P.length / 3;
    for ( const v of T ) for ( const u of T ) {
      let [ x, y ] = place( u, v ); const E = min( ( 1 - abs( u ) ) * w, ( 1 - abs( v ) ) * h ) / 2, edge = abs( u ) === 1 || abs( v ) === 1, along = ( 1 - abs( u ) ) * w < ( 1 - abs( v ) ) * h ? y : x, cx = ( 1 - abs( u ) ) * w / 2, cy = ( 1 - abs( v ) ) * h / 2, D = hypot( cx, cy );
      let f = 0.6 * folds * noise( along * 24 + seed * 5, E * 7, s * 3 ) * exp( - E / 0.06 ); // gathered by the seam
      f += 1.5 * folds * noise( Math.atan2( cy, cx ) * 4.6 + seed + 7 * sign( u ) + 13 * sign( v ) + 0.8 * noise( D * 14, seed ), D * 9, s ) * exp( - D / 0.09 ) * clamp( D / 0.02 ); // rays that leave the ears
      f += 0.8 * folds * noise( x * 6 + seed, y * 6, s * 9 ); let z = thick( u, v ) + f * clamp( E / 0.025 ); z = max( z, edge ? 0 : 0.002 );
      if ( edge && ! piping ) { x *= 1 - 0.006 / w; y *= 1 - 0.006 / h; } // the seam sinks
      P.push( x, y, s * z ); U.push( x + seed * 0.37, y + s * 0.31 );
    }
    const m = n + 1; for ( let j = 0; j < n; j ++ ) for ( let i = 0; i < n; i ++ ) { const a = base + j * m + i, b = a + 1, c = b + m, e = a + m; if ( s > 0 ) X.push( a, b, c, a, c, e ); else X.push( a, c, b, a, e, c ); }
  }
  for ( const u of T.slice( 0, n ) ) rim.push( [ ...place( u, - 1 ), 0 ] ); for ( const v of T.slice( 0, n ) ) rim.push( [ ...place( 1, v ), 0 ] ); for ( const u of T.slice( 1 ).reverse() ) rim.push( [ ...place( u, 1 ), 0 ] ); for ( const v of T.slice( 1 ).reverse() ) rim.push( [ ...place( - 1, v ), 0 ] );
  const sdf = ( [ x, y, z ] ) => { const u = x / ( w / 2 ), v = y / ( h / 2 ), out = hypot( max( 0, abs( x ) - w / 2 ), max( 0, abs( y ) - h / 2 ) ), far = max( out, abs( z ) - t / 2 ); if ( far > 0.03 ) return far; const k = abs( z ) - thick( clamp( u, - 1, 1 ), clamp( v, - 1, 1 ) ); return out > 0 ? hypot( out, max( 0, k ) ) : k * 0.75; };
  return { geometry: pack( P, U, X ), sdf, cord: piping ? tube( rim, piping, { closed: true } ) : null };
}

// Round thread along points: piping, fringe, twigs. radius: a number or a function of 0..1
export function tube( points, radius, { sides = 7, closed = false } = {} ) {
  const Q = points.map( ( p ) => new THREE.Vector3( ...p ) ), n = Q.length, P = [], U = [], X = [], t = new THREE.Vector3(), a = new THREE.Vector3( 0, 0, 1 ), b = new THREE.Vector3(), rows = closed ? n + 1 : n; let len = 0;
  for ( let i = 0; i < rows; i ++ ) { const k = i % n; t.subVectors( Q[ closed ? ( k + 1 ) % n : min( n - 1, k + 1 ) ], Q[ closed ? ( k + n - 1 ) % n : max( 0, k - 1 ) ] ).normalize(); if ( abs( a.dot( t ) ) > 0.98 ) a.set( t.y, t.z, t.x ); a.addScaledVector( t, - a.dot( t ) ).normalize(); b.crossVectors( t, a ); if ( i ) len += Q[ k ].distanceTo( Q[ ( i - 1 ) % n ] ); const r = typeof radius === 'function' ? radius( i / ( rows - 1 ) ) : radius; for ( let j = 0; j <= sides; j ++ ) { const f = ( j / sides ) * 2 * PI, c = cos( f ) * r, s = sin( f ) * r; P.push( Q[ k ].x + a.x * c + b.x * s, Q[ k ].y + a.y * c + b.y * s, Q[ k ].z + a.z * c + b.z * s ); U.push( ( j / sides ) * 2 * PI * r, len ); } }
  for ( let i = 0; i < rows - 1; i ++ ) for ( let j = 0; j < sides; j ++ ) { const A = i * ( sides + 1 ) + j, B = A + 1, C = B + sides + 1, D = A + sides + 1; X.push( A, B, C, A, C, D ); } return pack( P, U, X );
}

// Moves a part, geometry and distance together. Angles in degrees
export function put( part, [ x = 0, y = 0, z = 0 ], [ rx = 0, ry = 0, rz = 0 ] = [] ) {
  const k = PI / 180, M = new THREE.Matrix4().compose( new THREE.Vector3( x, y, z ), new THREE.Quaternion().setFromEuler( new THREE.Euler( rx * k, ry * k, rz * k ) ), new THREE.Vector3( 1, 1, 1 ) ), B = M.clone().invert(), v = new THREE.Vector3(), sdf = part.sdf;
  for ( const g of [ part.geometry, part.cord ] ) if ( g ) g.applyMatrix4( M ); return { ...part, sdf: ( p ) => sdf( v.set( p[ 0 ], p[ 1 ], p[ 2 ] ).applyMatrix4( B ).toArray() ) };
}
const slope = ( f, p, d, e = 0.0015 ) => { const g = [ f( [ p[ 0 ] + e, p[ 1 ], p[ 2 ] ] ) - d, f( [ p[ 0 ], p[ 1 ] + e, p[ 2 ] ] ) - d, f( [ p[ 0 ], p[ 1 ], p[ 2 ] + e ] ) - d ], l = hypot( ...g ) || 1; return g.map( ( x ) => x / l ); };

// Lets a soft part rest on others: what would cross them is pressed flat, and the cover around follows. gap: room for the relief of the cloth. Place the part 1 to 3 cm too deep, then call this
export function settle( part, others, { gap = 0.004, rounds = 5, follow = 10 } = {} ) {
  const g = part.geometry, P = g.attributes.position.array, n = P.length / 3, X = g.index.array, O = P.slice(), id = g.userData.twin, sum = new Float32Array( P.length ), count = new Float32Array( n ), held = new Uint8Array( n ); let deepest = 0;
  const push = () => { for ( let i = 0; i < n; i ++ ) { const j = i * 3, p = [ P[ j ], P[ j + 1 ], P[ j + 2 ] ]; for ( const o of others ) { const d = o.sdf( p ); if ( d >= gap ) continue; deepest = min( deepest, d ); const s = slope( o.sdf, p, d ); for ( let k = 0; k < 3; k ++ ) p[ k ] += s[ k ] * ( gap - d ); held[ i ] = 1; } P[ j ] = p[ 0 ]; P[ j + 1 ] = p[ 1 ]; P[ j + 2 ] = p[ 2 ]; } };
  for ( let r = 0; r < rounds; r ++ ) { held.fill( 0 ); push(); if ( r === rounds - 1 ) break; const last = r === rounds - 2; // before the last push the pressed area is smoothed too, or the rim comes out ragged
    for ( let f = 0; f < follow; f ++ ) { sum.fill( 0 ); count.fill( 0 ); for ( let t = 0; t < X.length; t += 3 ) for ( let e = 0; e < 3; e ++ ) { const a = X[ t + e ], b = X[ t + ( e + 1 ) % 3 ], A = id[ a ]; for ( let k = 0; k < 3; k ++ ) sum[ A * 3 + k ] += P[ b * 3 + k ] - O[ b * 3 + k ]; count[ A ] ++; } for ( let i = 0; i < n; i ++ ) if ( ! held[ i ] || last ) { const A = id[ i ]; for ( let k = 0; k < 3; k ++ ) P[ i * 3 + k ] = O[ i * 3 + k ] + 0.35 * ( P[ i * 3 + k ] - O[ i * 3 + k ] ) + 0.65 * sum[ A * 3 + k ] / count[ A ]; } } }
  for ( let i = 0; i < n; i ++ ) if ( id[ i ] !== i ) for ( let k = 0; k < 3; k ++ ) P[ i * 3 + k ] = P[ id[ i ] * 3 + k ];
  smooth( g ); part.pressed = - deepest; return part;
}

// Blanket thrown over parts. w: width, gathered to w * gather, which is what makes the folds. l: length, across what it lies on. at: middle, above the parts. fringe: length of the threads at both ends
export function throwOver( others, { w = 1.1, l = 1.5, at = [ 0, 1, 0 ], turn = 0, gather = 0.7, pleats = 4, cells = 0.016, thick = 0.0045, gap = 0.006, fringe = 0.06, steps = 260, floorAt = 0, seed = 1 } = {} ) {
  const rnd = random( seed ), nu = round( w / cells ), nv = round( l / cells ), m = nu + 1, n = m * ( nv + 1 ), P = new Float64Array( n * 3 ), Q = new Float64Array( n * 3 ), su = w / nu, sv = l / nv, c = cos( turn * PI / 180 ), s = sin( turn * PI / 180 ), phase = rnd() * 9;
  // the gathered width: a wave whose length is the true width
  const wave = Array.from( { length: m }, ( _, i ) => sin( 2 * PI * pleats * ( i / nu + 0.09 * noise( i / nu * 3 + phase, seed ) ) ) ), Z = [ 0 ]; let amp = 0; for ( let it = 0; it < 30; it ++ ) { Z.length = 1; for ( let i = 1; i < m; i ++ ) Z.push( Z[ i - 1 ] + sqrt( max( 1e-9, su * su - ( amp * ( wave[ i ] - wave[ i - 1 ] ) ) ** 2 ) ) ); if ( Z[ nu ] < w * gather ) break; amp += 0.004; }
  for ( let j = 0; j <= nv; j ++ ) for ( let i = 0; i < m; i ++ ) { const k = ( j * m + i ) * 3, x = ( j / nv - 0.5 ) * l, z = Z[ i ] - Z[ nu ] / 2 + 0.03 * noise( j / nv * 2.5 + seed, 4 ); P[ k ] = at[ 0 ] + x * c + z * s; P[ k + 1 ] = at[ 1 ] + amp * wave[ i ] * ( 0.8 + 0.3 * noise( j / nv * 4, i / nu * 3, seed ) ); P[ k + 2 ] = at[ 2 ] - x * s + z * c; } Q.set( P );
  const E = [], add = ( a, b, L, k ) => E.push( a * 3, b * 3, L, k ), id = ( i, j ) => j * m + i; for ( let j = 0; j <= nv; j ++ ) for ( let i = 0; i < m; i ++ ) { if ( i < nu ) add( id( i, j ), id( i + 1, j ), su, 1 ); if ( j < nv ) add( id( i, j ), id( i, j + 1 ), sv, 1 ); if ( i < nu && j < nv ) { const D = hypot( su, sv ); add( id( i, j ), id( i + 1, j + 1 ), D, 0.35 ); add( id( i + 1, j ), id( i, j + 1 ), D, 0.35 ); } if ( i < nu - 2 ) add( id( i, j ), id( i + 3, j ), su * 3, 0.1 ); if ( j < nv - 2 ) add( id( i, j ), id( i, j + 3 ), sv * 3, 0.12 ); }
  const hold = [], every = max( 2, round( nu / pleats / 2 ) ); for ( let j = 0; j <= nv; j ++ ) if ( abs( j / nv - 0.5 ) < 0.16 ) for ( let i = 0; i + every <= nu; i += 2 ) hold.push( id( i, j ) * 3, id( i + every, j ) * 3, hypot( Z[ i + every ] - Z[ i ], amp * ( wave[ i + every ] - wave[ i ] ) ) * 1.02 ); // the hand that gathered it: on the ridge the folds cannot spread
  const solid = ( p ) => { let d = p[ 1 ] - floorAt, f = null; for ( const o of others ) { const k = o.sdf( p ); if ( k < d ) { d = k; f = o.sdf; } } return [ d, f ]; }, G = 9.81 / 3600;
  const press = ( gap ) => { for ( let i = 0; i < n; i ++ ) { const k = i * 3, p = [ P[ k ], P[ k + 1 ], P[ k + 2 ] ], [ d, f ] = solid( p ); if ( d >= gap ) continue; const q = f ? slope( f, p, d ) : [ 0, 1, 0 ]; const c = gap - d, t = [ 0, 1, 2 ].map( ( a ) => P[ k + a ] - Q[ k + a ] ), h = t[ 0 ] * q[ 0 ] + t[ 1 ] * q[ 1 ] + t[ 2 ] * q[ 2 ], g = hypot( ...t.map( ( v, a ) => v - h * q[ a ] ) ), grip = min( 1, 1.6 * ( c + 0.0004 ) / ( g + 1e-9 ) ); for ( let a = 0; a < 3; a ++ ) { P[ k + a ] += q[ a ] * c - ( t[ a ] - h * q[ a ] ) * grip; Q[ k + a ] += ( P[ k + a ] - Q[ k + a ] ) * 0.9; } } }; // it grips: without that a throw slides off the arm
  for ( let it = 0; it < steps; it ++ ) { const damp = it > steps * 0.75 ? 0.9 : 0.982;
    for ( let k = 0; k < n * 3; k ++ ) { const v = ( P[ k ] - Q[ k ] ) * damp; Q[ k ] = P[ k ]; P[ k ] += clamp( v, - 0.03, 0.03 ) - ( k % 3 === 1 ? G : 0 ); }
    for ( let r = 0; r < 7; r ++ ) for ( let e = 0; e < E.length; e += 4 ) { const a = E[ e ], b = E[ e + 1 ], x = P[ b ] - P[ a ], y = P[ b + 1 ] - P[ a + 1 ], z = P[ b + 2 ] - P[ a + 2 ], L = sqrt( x * x + y * y + z * z ) || 1e-9, f = ( ( L - E[ e + 2 ] ) / L ) * 0.5 * E[ e + 3 ]; P[ a ] += x * f; P[ a + 1 ] += y * f; P[ a + 2 ] += z * f; P[ b ] -= x * f; P[ b + 1 ] -= y * f; P[ b + 2 ] -= z * f; }
    for ( let e = 0; e < hold.length; e += 3 ) { const a = hold[ e ], b = hold[ e + 1 ], x = P[ b ] - P[ a ], z = P[ b + 2 ] - P[ a + 2 ], L = hypot( x, P[ b + 1 ] - P[ a + 1 ], z ), f = 0.5 * max( 0, ( L - hold[ e + 2 ] ) / L ); P[ a ] += x * f; P[ a + 2 ] += z * f; P[ b ] -= x * f; P[ b + 2 ] -= z * f; }
    press( gap );
  }
  for ( let r = 0; r < 2; r ++ ) { const o = P.slice(); for ( let j = 1; j < nv; j ++ ) for ( let i = 1; i < nu; i ++ ) for ( let a = 0; a < 3; a ++ ) { const k = id( i, j ) * 3 + a; P[ k ] = 0.55 * o[ k ] + 0.1125 * ( o[ k - 3 ] + o[ k + 3 ] + o[ k - m * 3 ] + o[ k + m * 3 ] ); } } press( gap * 1.5 ); // the sides of the triangles cut the corner, the vertices alone do not tell
  // both faces and a hem, from the sheet that was simulated
  const F = [], X = [], U = []; for ( let j = 0; j <= nv; j ++ ) for ( let i = 0; i < m; i ++ ) U.push( i * su, j * sv ); for ( let j = 0; j < nv; j ++ ) for ( let i = 0; i < nu; i ++ ) { const a = id( i, j ), b = a + 1, e = b + m, f = a + m; X.push( a, f, e, a, e, b ); }
  const up = pack( Array.from( P ), U, X ), N = up.attributes.normal.array, flip = N.reduce( ( t, v, k ) => t + ( k % 3 === 1 ? v : 0 ), 0 ) < 0 ? - 1 : 1, V = [], u2 = [], x2 = []; for ( const t of [ thick, 0 ] ) for ( let i = 0; i < n; i ++ ) { for ( let a = 0; a < 3; a ++ ) V.push( P[ i * 3 + a ] + flip * N[ i * 3 + a ] * t ); u2.push( U[ i * 2 ], U[ i * 2 + 1 ] ); }
  for ( let t = 0; t < X.length; t += 3 ) { const [ a, b, e ] = [ X[ t ], X[ t + 1 ], X[ t + 2 ] ]; if ( flip > 0 ) x2.push( a, b, e, n + a, n + e, n + b ); else x2.push( a, e, b, n + a, n + b, n + e ); }
  const side = ( a, b ) => flip > 0 ? x2.push( a, b, n + b, a, n + b, n + a ) : x2.push( a, n + b, b, a, n + a, n + b ); for ( let i = 0; i < nu; i ++ ) { side( id( i, 0 ), id( i + 1, 0 ) ); side( id( i + 1, nv ), id( i, nv ) ); } for ( let j = 0; j < nv; j ++ ) { side( id( 0, j + 1 ), id( 0, j ) ); side( id( nu, j ), id( nu, j + 1 ) ); }
  const threads = []; if ( fringe ) for ( const j of [ 0, nv ] ) for ( let x = 0.004; x < w; x += 0.0125 ) { const i = min( nu, round( x / su ) ), k = id( i, j ) * 3, q = id( i, j ? nv - 2 : 2 ) * 3, p = [ P[ k ] + flip * N[ k ] * thick / 2, P[ k + 1 ] + flip * N[ k + 1 ] * thick / 2, P[ k + 2 ] + flip * N[ k + 2 ] * thick / 2 ], v = [ P[ k ] - P[ q ], P[ k + 1 ] - P[ q + 1 ], P[ k + 2 ] - P[ q + 2 ] ], z = hypot( ...v ), dir = v.map( ( a ) => a / z ), line = [ p.slice() ], L = fringe * ( 0.8 + 0.35 * rnd() ), sway = [ ( rnd() - 0.5 ) * 0.5, 0, ( rnd() - 0.5 ) * 0.5 ];
    for ( let y = 0; y < 5; y ++ ) { dir[ 1 ] -= 0.5; for ( let a = 0; a < 3; a ++ ) dir[ a ] += sway[ a ] * 0.3; const e = hypot( ...dir ); for ( let a = 0; a < 3; a ++ ) p[ a ] += dir[ a ] / e * L / 5; const [ d, f ] = solid( p ); if ( d < 0.004 ) { const g = f ? slope( f, p, d ) : [ 0, 1, 0 ]; for ( let a = 0; a < 3; a ++ ) p[ a ] += g[ a ] * ( 0.004 - d ); } line.push( p.slice() ); }
    threads.push( tube( line, ( t ) => 0.0021 * ( 0.8 + 0.5 * exp( - ( ( ( t - 0.12 ) / 0.08 ) ** 2 ) ) ) * ( t > 0.95 ? 0.4 : 1 ), { sides: 5 } ) ); }
  return { geometry: pack( V, u2, x2 ), threads, sdf: null };
}

// Bends a whole piece round a center in front of it: a straight sofa becomes a curved one. radius: from z = 0 to that center. Build, settle and shade straight, bend last: a bend never makes two parts cross
export function bend( part, radius ) {
  const f = ( x, z ) => { const a = x / radius, q = radius - z; return [ q * sin( a ), radius - q * cos( a ) ]; }, sdf = part.sdf;
  for ( const g of [ part.geometry, part.cord, ...( part.threads || [] ) ] ) if ( g ) { const P = g.attributes.position.array; for ( let i = 0; i < P.length; i += 3 ) { const [ x, z ] = f( P[ i ], P[ i + 2 ] ); P[ i ] = x; P[ i + 2 ] = z; } smooth( g ); }
  return { ...part, sdf: sdf && ( ( p ) => { const q = hypot( p[ 0 ], radius - p[ 2 ] ); return sdf( [ Math.atan2( p[ 0 ], radius - p[ 2 ] ) * radius, p[ 1 ], radius - q ] ); } ) };
}

// Contact shade, one value per vertex in `color`: looks along the normal and asks how close the neighbors are. No rays and no pass. reach: how far a neighbor darkens
export function shade( geometry, others, { reach = 0.16, strength = 0.85, floorAt = null } = {} ) {
  const P = geometry.attributes.position.array, N = geometry.attributes.normal.array, C = new Float32Array( P.length ), H = [ 0.06, 0.18, 0.4, 0.7, 1 ].map( ( v ) => v * reach );
  for ( let j = 0; j < P.length; j += 3 ) { let dark = 0; for ( const h of H ) { const p = [ P[ j ] + N[ j ] * h, P[ j + 1 ] + N[ j + 1 ] * h, P[ j + 2 ] + N[ j + 2 ] * h ]; let d = floorAt === null ? h : p[ 1 ] - floorAt; for ( const o of others ) d = min( d, o.sdf( p ) ); dark += clamp( ( h - d ) / h ) / H.length; } C.fill( ( 1 - strength * dark ) ** 1.3, j, j + 3 ); }
  geometry.setAttribute( 'color', new THREE.BufferAttribute( C, 3 ) ); return geometry;
}

// Pile rug of tight curls: each one a short thick yarn that leaves the backing, turns over and goes back in, so no end is seen and nothing is pointed. One instanced draw. Returns { tuft, count, matrices, colors, ground }.
// pitch: distance between curls, 0.0115 for a hero, 0.017 with sides: 3 and rings: 4 for a phone. lock: size of the groups that lean together. solids: what stands on it (parts, or { sdf }). walks: [ [ x0, z0, x1, z1, half width ] ] where people pass
export function pile( { w = 2.4, d = 1.7, corner = 0.05, height = 0.021, pitch = 0.0115, lock = 0.05, sides = 4, rings = 6, solids = [], walks = [], reach = 0.3, seed = 1 } = {} ) {
  const rnd = random( seed ), P = [], C = [], X = [], U = [], thick = pitch * 0.4, path = ( u ) => { const a = PI * u, s = sin( a ); return [ ( u - 0.5 ) * 1.55 * pitch + 0.12 * pitch * sin( 2 * a ), height * ( s > 0 ? s ** 0.5 : 0 ), 0.62 * pitch * ( s * s - 0.45 ) ]; }; // the yarn: over, and bent sideways, so from above it is a hook
  for ( let k = 0; k < rings; k ++ ) { const u = k / ( rings - 1 ), c = path( u ), a = path( max( 0, u - 0.04 ) ), b = path( min( 1, u + 0.04 ) ), t = new THREE.Vector3( b[ 0 ] - a[ 0 ], b[ 1 ] - a[ 1 ], b[ 2 ] - a[ 2 ] ).normalize(), e1 = new THREE.Vector3( - t.z, 0, t.x ), e2 = new THREE.Vector3(); if ( e1.lengthSq() < 1e-6 ) e1.set( 0, 0, 1 ); e1.normalize(); e2.crossVectors( t, e1 ); const r = thick * ( 0.62 + 0.42 * sin( PI * u ) ), tone = 0.3 + 0.72 * clamp( c[ 1 ] / height ) ** 1.6;
    for ( let s = 0; s <= sides; s ++ ) { const f = ( s / sides ) * 2 * PI + 0.5, x = cos( f ) * r, y = sin( f ) * r; P.push( c[ 0 ] + e1.x * x + e2.x * y, max( 0, c[ 1 ] + e1.y * x + e2.y * y ), c[ 2 ] + e1.z * x + e2.z * y ); C.push( tone, tone, tone ); U.push( s / sides, u * 1.6 ); if ( k && s ) { const n = sides + 1, A = ( k - 1 ) * n + s - 1; X.push( A, A + 1, A + n, A + n, A + 1, A + n + 1 ); } } }
  const tuft = pack( P, U, X ); tuft.setAttribute( 'color', new THREE.Float32BufferAttribute( C, 3 ) ); { const N = tuft.attributes.normal.array; for ( let i = 0; i < N.length; i += 3 ) { const x = N[ i ] * 0.75, y = N[ i + 1 ] * 0.75 + 0.25, z = N[ i + 2 ] * 0.75, l = hypot( x, y, z ); N[ i ] = x / l; N[ i + 1 ] = y / l; N[ i + 2 ] = z / l; } } // softer than the tube: light passes through wool
  const M = [], K = [], m = new THREE.Matrix4(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), v = new THREE.Vector3(), ax = new THREE.Vector3(), one = new THREE.Vector3(), Y = new THREE.Vector3( 0, 1, 0 ), near = ( p ) => { let k = 9, f = null; for ( const s of solids ) { const e = s.sdf( p ); if ( e < k ) { k = e; f = s.sdf; } } return [ k, f ]; }, rows = floor( d / ( pitch * 0.866 ) ), cols = floor( w / pitch ), hash = ( a, b, c ) => { const e = sin( a * 127.1 + b * 311.7 + c * 74.7 + seed ) * 43758.5453; return e - floor( e ); }, clump = ( x, z ) => { const i = floor( x / lock ), j = floor( z / lock ); let k = [ 9, 0, 0 ]; for ( let b = - 1; b < 2; b ++ ) for ( let a = - 1; a < 2; a ++ ) { const X = ( i + a + 0.5 + 0.8 * ( hash( i + a, j + b, 1 ) - 0.5 ) ) * lock - x, Z = ( j + b + 0.5 + 0.8 * ( hash( i + a, j + b, 2 ) - 0.5 ) ) * lock - z, e = hypot( X, Z ); if ( e < k[ 0 ] ) k = [ e, X / lock, Z / lock, hash( i + a, j + b, 3 ) ]; } return k; };
  for ( let j = 0; j <= rows; j ++ ) for ( let i = 0; i <= cols; i ++ ) {
    const x = - w / 2 + ( i + ( j % 2 ) * 0.5 + ( rnd() - 0.5 ) * 0.7 ) * pitch, z = - d / 2 + ( j * 0.866 + ( rnd() - 0.5 ) * 0.7 ) * pitch, ox = max( 0, abs( x ) - w / 2 + corner ), oz = max( 0, abs( z ) - d / 2 + corner ), rim = corner - ( ox && oz ? hypot( ox, oz ) : max( ox, oz, abs( x ) - w / 2 + corner, abs( z ) - d / 2 + corner ) ); if ( rim < 0 ) continue;
    // lean: the nap lies in broad fields, falls outward at the rim, away from what stands on it, and flat where people walk
    const field = noise( x * 2.6 + seed, z * 2.6 ) * 3 + 1, foot = max( 0, ...walks.map( ( [ a, b, c, e, r ] ) => { const t = clamp( ( ( x - a ) * ( c - a ) + ( z - b ) * ( e - b ) ) / ( ( c - a ) ** 2 + ( e - b ) ** 2 || 1 ) ); return exp( - ( ( hypot( x - a - t * ( c - a ), z - b - t * ( e - b ) ) / r ) ** 4 ) ); } ) ) * clamp( 0.75 + 0.6 * noise( x * 5, z * 5, seed ) ), lean = 0.12 + 0.7 * foot, [ far, tx, tz, own ] = clump( x, z ), edge = clamp( far / lock / 0.62 ) * clamp( rim / 0.05 ); let lx = cos( field ) * lean + tx * 0.35 + ( rnd() - 0.5 ) * 0.5, lz = sin( field ) * lean + tz * 0.35 + ( rnd() - 0.5 ) * 0.5, tall = ( 0.8 + 0.3 * rnd() ) * ( 0.9 + 0.2 * own ) * ( 1.02 - 0.16 * edge * edge ) * ( 1 - 0.22 * foot ) * ( 0.62 + 0.38 * clamp( rim / 0.022 ) ** 0.5 );
    if ( rim < 0.03 ) { const f = ( 1 - rim / 0.03 ) * 0.95; lx += f * ( ox && oz ? sign( x ) * ox / corner : ox > oz ? sign( x ) : 0 ); lz += f * ( ox && oz ? sign( z ) * oz / corner : oz > ox ? sign( z ) : 0 ); }
    const low = [ x, height * 0.35, z ], [ e, f ] = near( low ); if ( e < - pitch * 0.5 ) continue; if ( e < 0.03 ) { const s = slope( f, low, e ), c = 1 - clamp( e / 0.03 ); lx += s[ 0 ] * c * 0.8; lz += s[ 2 ] * c * 0.8; tall *= 1 - 0.62 * c; const top = near( [ x + s[ 0 ] * 0.004, height * tall, z + s[ 2 ] * 0.004 ] )[ 0 ]; if ( top < 0 ) tall *= 0.4; }
    let dark = 0; for ( const h of [ 0.05, 0.14, 0.3, 0.55, 1 ] ) { const y = h * reach; dark += clamp( ( y - near( [ x, height + y, z ] )[ 0 ] ) / y ) / 5; }
    const l = hypot( lx, lz ) || 1e-6; q.setFromAxisAngle( ax.set( lz / l, 0, - lx / l ), min( 1.15, l ) ); q2.setFromAxisAngle( Y, rnd() * 2 * PI ); const k = 0.9 + 0.25 * rnd(); m.compose( v.set( x, 0.002, z ), q.multiply( q2 ), one.set( k, tall, k ) ); M.push( ...m.elements );
    const tone = ( 0.93 + 0.13 * rnd() + 0.05 * noise( x * 9, z * 9, 5 ) ) * ( 1.02 - 0.16 * edge ** 3 ) * ( 1 - 0.8 * dark ) * ( 1 - 0.07 * foot ), warm = 0.02 * ( rnd() - 0.5 ); K.push( tone * ( 1 + warm ), tone, tone * ( 1 - warm * 1.6 ) );
  }
  const outline = new THREE.Shape(), a = w / 2 - 0.02, b = d / 2 - 0.02, c = corner; outline.moveTo( - a + c, - b ); outline.lineTo( a - c, - b ); outline.absarc( a - c, - b + c, c, - PI / 2, 0 ); outline.lineTo( a, b - c ); outline.absarc( a - c, b - c, c, 0, PI / 2 ); outline.lineTo( - a + c, b ); outline.absarc( - a + c, b - c, c, PI / 2, PI ); outline.lineTo( - a, - b + c ); outline.absarc( - a + c, - b + c, c, PI, 1.5 * PI );
  return { tuft, count: M.length / 16, matrices: new Float32Array( M ), colors: new Float32Array( K ), ground: new THREE.ExtrudeGeometry( outline, { depth: 0.006, bevelEnabled: false, curveSegments: 8 } ).rotateX( - PI / 2 ) };
}
