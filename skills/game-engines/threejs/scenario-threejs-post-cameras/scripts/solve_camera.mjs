#!/usr/bin/env node
// solve_camera.mjs: the camera of one picture, from points or edges whose real size is known. No dependency; also runs in the browser as a module.
//   node solve_camera.mjs points.json            prints the camera as JSON. Exit code 2 when the answer should not be trusted.
// points.json: { "width": 1920, "height": 1080,
//   "points": [ { "world": [0,0,4], "px": [929,799] }, ... ],        6 or more, meters, y up, spread in depth and height; pixels from the top left
//   "linesX": [ [[929,799],[1286,723]], ... ], "linesZ": [ ... ],    optional: edges parallel to world X and to world Z, 2 or more each
//   "center": "solve" }                                              for a cropped picture: 8 points or more
const dot = ( a, b ) => a[ 0 ] * b[ 0 ] + a[ 1 ] * b[ 1 ] + a[ 2 ] * b[ 2 ], sub = ( a, b ) => a.map( ( v, i ) => v - b[ i ] ), len = ( a ) => Math.hypot( ...a ), unit = ( a ) => a.map( ( v ) => v / len( a ) );
const cross = ( a, b ) => [ a[ 1 ] * b[ 2 ] - a[ 2 ] * b[ 1 ], a[ 2 ] * b[ 0 ] - a[ 0 ] * b[ 2 ], a[ 0 ] * b[ 1 ] - a[ 1 ] * b[ 0 ] ], mul = ( A, B ) => A.map( ( r ) => [ 0, 1, 2 ].map( ( j ) => r[ 0 ] * B[ 0 ][ j ] + r[ 1 ] * B[ 1 ][ j ] + r[ 2 ] * B[ 2 ][ j ] ) );
const degrees = ( f, h ) => 2 * Math.atan( h / 2 / f ) * 180 / Math.PI;
// c = { pos, R, f, pp }: R is world to camera, f in pixels, pp the optical center in pixels
export const project = ( c, p ) => { const d = sub( p, c.pos ), v = c.R.map( ( r ) => dot( r, d ) ); return [ c.pp[ 0 ] + c.f * v[ 0 ] / - v[ 2 ], c.pp[ 1 ] - c.f * v[ 1 ] / - v[ 2 ], - v[ 2 ] ]; };

// Where parallel edges meet in the picture: least squares over any number of segments, long ones count more.
export function vanishing( segments ) {
	let a = 0, b = 0, c = 0, d = 0, e = 0;
	for ( const [ p, q ] of segments ) { const w = Math.hypot( q[ 1 ] - p[ 1 ], p[ 0 ] - q[ 0 ] ), n = [ ( q[ 1 ] - p[ 1 ] ) / w, ( p[ 0 ] - q[ 0 ] ) / w ], k = n[ 0 ] * p[ 0 ] + n[ 1 ] * p[ 1 ]; a += w * n[ 0 ] * n[ 0 ]; b += w * n[ 0 ] * n[ 1 ]; c += w * n[ 1 ] * n[ 1 ]; d += w * n[ 0 ] * k; e += w * n[ 1 ] * k; }
	const D = a * c - b * b; return Math.abs( D ) < 1e-9 ? null : [ ( c * d - b * e ) / D, ( a * e - b * d ) / D ];
}
// Two vanishing points give the lens and the rotation, two known points give the place. The signs of the axes are found by trying the four cases.
export function fromVanishing( { linesX, linesZ, points, width: w, height: h, pp = [ w / 2, h / 2 ] } ) {
	const vX = vanishing( linesX ), vZ = vanishing( linesZ ); if ( ! vX || ! vZ ) return null;
	const a = [ vX[ 0 ] - pp[ 0 ], pp[ 1 ] - vX[ 1 ] ], b = [ vZ[ 0 ] - pp[ 0 ], pp[ 1 ] - vZ[ 1 ] ], f2 = - ( a[ 0 ] * b[ 0 ] + a[ 1 ] * b[ 1 ] ); if ( f2 <= 0 ) return null; const f = Math.sqrt( f2 ); let best = null;
	const [ A, B ] = points.length > 2 ? [ points[ 0 ], points.reduce( ( m, p ) => len( sub( p.world, points[ 0 ].world ) ) > len( sub( m.world, points[ 0 ].world ) ) ? p : m ) ] : points;
	for ( const sx of [ 1, - 1 ] ) for ( const sz of [ 1, - 1 ] ) {
		const X = unit( [ a[ 0 ], a[ 1 ], - f ] ).map( ( v ) => v * sx ), Z = unit( [ b[ 0 ], b[ 1 ], - f ] ).map( ( v ) => v * sz ), Y = unit( cross( Z, X ) ), R = [ 0, 1, 2 ].map( ( i ) => [ X[ i ], Y[ i ], Z[ i ] ] );
		const ray = ( p ) => { const c = [ ( p[ 0 ] - pp[ 0 ] ) / f, ( pp[ 1 ] - p[ 1 ] ) / f, - 1 ]; return [ 0, 1, 2 ].map( ( i ) => R[ 0 ][ i ] * c[ 0 ] + R[ 1 ][ i ] * c[ 1 ] + R[ 2 ][ i ] * c[ 2 ] ); };
		const rA = ray( A.px ), rB = ray( B.px ), D = sub( A.world, B.world ), aa = dot( rA, rA ), bb = dot( rB, rB ), ab = dot( rA, rB ), den = aa * bb - ab * ab, s = ( dot( D, rA ) * bb - dot( D, rB ) * ab ) / den, t = ( dot( D, rA ) * ab - dot( D, rB ) * aa ) / den;
		if ( s <= 0 || t <= 0 || Y[ 1 ] <= 0 ) continue;                   // behind the camera, or upside down
		const c = { f, R, pp, pos: A.world.map( ( v, i ) => ( v - s * rA[ i ] + B.world[ i ] - t * rB[ i ] ) / 2 ) }, r = rms( c, points ); if ( ! best || r < best.rms ) best = { ...c, rms: r };
	}
	return best;
}
const residuals = ( c, points ) => points.map( ( { world, px } ) => { const q = project( c, world ); return q[ 2 ] < 1e-6 ? null : [ q[ 0 ] - px[ 0 ], q[ 1 ] - px[ 1 ] ]; } );
const rms = ( c, points ) => { const r = residuals( c, points ); return r.includes( null ) ? Infinity : Math.sqrt( r.reduce( ( s, v ) => s + v[ 0 ] ** 2 + v[ 1 ] ** 2, 0 ) / points.length ); };
const turn = ( r ) => { const t = len( r ); if ( t < 1e-12 ) return [ [ 1, 0, 0 ], [ 0, 1, 0 ], [ 0, 0, 1 ] ]; const [ x, y, z ] = r.map( ( v ) => v / t ), c = Math.cos( t ), s = Math.sin( t ), k = 1 - c; return [ [ c + x * x * k, x * y * k - z * s, x * z * k + y * s ], [ y * x * k + z * s, c + y * y * k, y * z * k - x * s ], [ z * x * k - y * s, z * y * k + x * s, c + z * z * k ] ]; };
function solve( A, b ) { const n = b.length, M = A.map( ( r, i ) => [ ...r, b[ i ] ] ); for ( let i = 0; i < n; i ++ ) { let p = i; for ( let k = i + 1; k < n; k ++ ) if ( Math.abs( M[ k ][ i ] ) > Math.abs( M[ p ][ i ] ) ) p = k; [ M[ i ], M[ p ] ] = [ M[ p ], M[ i ] ]; if ( Math.abs( M[ i ][ i ] ) < 1e-14 ) return null; for ( let k = i + 1; k < n; k ++ ) { const q = M[ k ][ i ] / M[ i ][ i ]; for ( let j = i; j <= n; j ++ ) M[ k ][ j ] -= q * M[ i ][ j ]; } } const x = Array( n ).fill( 0 ); for ( let i = n - 1; i >= 0; i -- ) x[ i ] = ( M[ i ][ n ] - M[ i ].reduce( ( s, v, j ) => j > i && j < n ? s + v * x[ j ] : s, 0 ) ) / M[ i ][ i ]; return x; }

// Moves place, rotation, lens (and optical center) until the known points land on their pixels: Levenberg-Marquardt.
export function refine( c, points, { center = false, iterations = 60 } = {} ) {
	const n = center ? 9 : 7, flat = ( k ) => { const r = residuals( k, points ); return r.includes( null ) ? null : r.flat(); }, sq = ( e ) => e ? e.reduce( ( s, v ) => s + v * v, 0 ) : Infinity;
	const step = ( k, d ) => ( { pos: k.pos.map( ( v, i ) => v + d[ i ] ), R: mul( turn( d.slice( 3, 6 ) ), k.R ), f: k.f * Math.exp( d[ 6 ] ), pp: center ? [ k.pp[ 0 ] + d[ 7 ] * k.f, k.pp[ 1 ] + d[ 8 ] * k.f ] : k.pp } );
	let e = flat( c ), E = sq( e ), L = 1e-3; if ( ! e ) return null;
	for ( let it = 0; it < iterations; it ++ ) {
		const J = []; for ( let j = 0; j < n; j ++ ) { const d = Array( n ).fill( 0 ), h = j < 3 ? 1e-5 : 1e-6; d[ j ] = h; const q = flat( step( c, d ) ); if ( ! q ) return null; J.push( q.map( ( v, i ) => ( v - e[ i ] ) / h ) ); }
		const A = J.map( ( a ) => J.map( ( b ) => a.reduce( ( s, v, i ) => s + v * b[ i ], 0 ) ) ), g = J.map( ( a ) => - a.reduce( ( s, v, i ) => s + v * e[ i ], 0 ) ); let moved = false;
		for ( let t = 0; t < 12; t ++ ) { const d = solve( A.map( ( r, i ) => r.map( ( v, j ) => i === j ? v * ( 1 + L ) + 1e-12 : v ) ), g ); if ( d ) { const k = step( c, d ), q = flat( k ), Q = sq( q ); if ( Q < E ) { moved = E - Q > 1e-14; c = k; e = q; E = Q; L = Math.max( 1e-9, L / 5 ); break; } } L *= 4; }
		if ( ! moved ) break;
	}
	return { ...c, rms: Math.sqrt( E / points.length ) };
}
// No edges needed: many starting places, the best residual wins.
export function fromPoints( points, w, h, { pp = [ w / 2, h / 2 ], center = false } = {} ) {
	const m = [ 0, 1, 2 ].map( ( i ) => points.reduce( ( s, p ) => s + p.world[ i ], 0 ) / points.length ), size = Math.max( ...points.map( ( p ) => len( sub( p.world, m ) ) ) ), span = Math.max( ...points.map( ( p ) => Math.hypot( p.px[ 0 ] - points[ 0 ].px[ 0 ], p.px[ 1 ] - points[ 0 ].px[ 1 ] ) ) ); let best = null;
	for ( const fov of [ 20, 35, 55, 75 ] ) for ( let a = 0; a < 8; a ++ ) for ( const el of [ 0.1, 0.5 ] ) {
		const f = h / 2 / Math.tan( fov * Math.PI / 360 ), d = Math.max( size * 1.2, 1.6 * size * f / span ), k = a * Math.PI / 4, back = [ Math.sin( k ) * Math.cos( el ), Math.sin( el ), Math.cos( k ) * Math.cos( el ) ], X = unit( cross( [ 0, 1, 0 ], back ) ), r = refine( { pos: m.map( ( v, i ) => v + back[ i ] * d ), R: [ X, cross( back, X ), back ], f, pp }, points, { iterations: 40 } );
		if ( r && r.R[ 1 ][ 1 ] > 0 && ( ! best || r.rms < best.rms ) ) best = r;
	}
	return best && center ? refine( best, points, { center: true, iterations: 200 } ) : best;
}
// Everything at once, with the reasons not to trust the answer.
export function solveCamera( { width: w, height: h, points = [], linesX, linesZ, center } ) {
	const warnings = [], free = center === 'solve'; let c = null;
	if ( linesX?.length > 1 && linesZ?.length > 1 && points.length > 1 && ! free ) { c = fromVanishing( { linesX, linesZ, points, width: w, height: h } ); if ( ! c ) warnings.push( 'the edges give no lens: nearly frontal view, or edges that are not at right angles' ); else if ( points.length >= 4 ) c = refine( c, points ); }
	if ( points.length >= ( free ? 8 : 6 ) ) { const k = fromPoints( points, w, h, { center: free } ); if ( k && ( ! c || k.rms < c.rms * 0.98 ) ) c = k; }
	if ( ! c ) return { warnings: [ ...warnings, `not solved: give 6 points or more (${ free ? 'cropped: 8' : 'or 2 edges per direction and 2 points' })` ] };
	const each = residuals( c, points ).map( ( r ) => + Math.hypot( ...r ).toFixed( 2 ) ), worst = each.indexOf( Math.max( ...each ) ), limit = Math.max( 2, w / 960 );
	if ( c.rms > limit ) warnings.push( `points miss by ${ c.rms.toFixed( 1 ) } px: cropped picture, lens distortion, or a wrong point (worst is number ${ worst }, ${ each[ worst ] } px)` );
	const free2 = points.length * 2 - ( free ? 9 : 7 ); if ( free2 < 5 ) warnings.push( `only ${ points.length } points: a small residual proves little, check an object that was not used` );
	const [ X, Y, Z ] = [ 0, 1, 2 ].map( ( j ) => c.R.map( ( r ) => r[ j ] ) ), fwd = c.R[ 2 ].map( ( v ) => - v ), dist = len( sub( c.pos, [ 0, 1, 2 ].map( ( i ) => points.reduce( ( s, p ) => s + p.world[ i ], 0 ) / points.length ) ) );
	return { position: c.pos.map( ( v ) => + v.toFixed( 4 ) ), target: c.pos.map( ( v, i ) => + ( v + fwd[ i ] * dist ).toFixed( 4 ) ), up: c.R[ 1 ].map( ( v ) => + v.toFixed( 5 ) ), fov: + degrees( c.f, h ).toFixed( 3 ), millimeters: + ( c.f / Math.max( w, h ) * 36 ).toFixed( 1 ), aspect: w / h, distance: + dist.toFixed( 3 ),
		...( free ? { center: c.pp.map( ( v ) => + v.toFixed( 1 ) ), viewOffset: { fullWidth: w, fullHeight: h, x: + ( w / 2 - c.pp[ 0 ] ).toFixed( 1 ), y: + ( h / 2 - c.pp[ 1 ] ).toFixed( 1 ), width: w, height: h } } : {} ), missPx: + c.rms.toFixed( 2 ), missEach: each, warnings };
}
if ( typeof process !== 'undefined' && process.argv?.[ 1 ] && import.meta.url.endsWith( encodeURI( process.argv[ 1 ].split( /[\\/]/ ).pop() ) ) ) {
	const { readFileSync } = await import( 'node:fs' ), file = process.argv[ 2 ]; if ( ! file ) { console.error( 'usage: node solve_camera.mjs points.json' ); process.exit( 1 ); }
	const out = solveCamera( JSON.parse( readFileSync( file, 'utf8' ) ) ); console.log( JSON.stringify( out, null, 1 ) ); process.exit( out.position && ! out.warnings.some( ( w ) => /miss|not solved/.test( w ) ) ? 0 : 2 );
}
