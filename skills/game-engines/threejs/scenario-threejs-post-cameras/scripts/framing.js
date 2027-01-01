// framing.js: put a subject exactly inside a window of the frame, in any aspect ratio. Works with WebGLRenderer, WebGPURenderer and in Node.
// A window is { l, r, b, t } in -1..1: the part of the frame the subject may use. A panel over the lower quarter: b = -0.5.
// Set camera.aspect first, and call again on every resize.
import { MathUtils, Matrix3, Matrix4, Raycaster, Vector3, WebGPUCoordinateSystem } from 'three';

export const SAFE = { l: - 0.86, r: 0.86, b: - 0.86, t: 0.86 };
const { degToRad, radToDeg } = MathUtils;
const least = ( a ) => a.reduce( ( m, v ) => ( v < m ? v : m ), Infinity ), most = ( a ) => a.reduce( ( m, v ) => ( v > m ? v : m ), - Infinity );   // Math.min( ...a ) overflows on 200,000 points

export function corners( box ) {
	const out = [];
	for ( const x of [ box.min.x, box.max.x ] ) for ( const y of [ box.min.y, box.max.y ] ) for ( const z of [ box.min.z, box.max.z ] ) out.push( new Vector3( x, y, z ) );
	return out;
}

// The outermost vertices of a geometry in 128 directions, found once per geometry: the tip of a spear, the top of a head.
const DIRECTIONS = Array.from( { length: 128 }, ( _, i ) => { const y = 1 - ( 2 * i + 1 ) / 128, r = Math.sqrt( 1 - y * y ), a = i * 2.399963; return [ r * Math.cos( a ), y, r * Math.sin( a ) ]; } ), known = new WeakMap();
function tips( position, from = 0, to = position.count ) {
	let old = known.get( position ); if ( ! old || old.version !== position.version ) known.set( position, old = { version: position.version, lists: {} } ); if ( old.lists[ from ] ) return old.lists[ from ];
	const best = DIRECTIONS.map( () => [ - Infinity, from ] ); for ( let i = from; i < to; i ++ ) { const x = position.getX( i ), y = position.getY( i ), z = position.getZ( i ); for ( let k = 0; k < 128; k ++ ) { const d = DIRECTIONS[ k ], v = x * d[ 0 ] + y * d[ 1 ] + z * d[ 2 ]; if ( v > best[ k ][ 0 ] ) { best[ k ][ 0 ] = v; best[ k ][ 1 ] = i; } } }
	return old.lists[ from ] = [ ...new Set( best.map( ( b ) => b[ 1 ] ) ) ];
}

// World positions of a subject: the outermost vertices of each mesh, and about max others. hull( object, Infinity ) gives every vertex. Each copy of an InstancedMesh or a BatchedMesh counts as a mesh.
// Better than box corners: the box of a turned object is wider than the object.
export function hull( object, max = 300 ) {
	const out = [], meshes = [], copy = ( o, i, from, to ) => { const m = new Matrix4(); o.getMatrixAt( i, m ); if ( Math.abs( m.determinant() ) > 1e-18 ) meshes.push( [ o, m.premultiply( o.matrixWorld ), from, to ] ); };   // a copy scaled to 0 is hidden
	object.updateWorldMatrix( true, true ); object.traverseVisible( ( o ) => { if ( ! o.isMesh ) return; const n = o.geometry.attributes.position.count;
		if ( o.isInstancedMesh ) for ( let i = 0; i < o.count; i ++ ) copy( o, i, 0, n );
		else if ( o.isBatchedMesh ) for ( let i = 0, k = 0; k < o.instanceCount && i < o.maxInstanceCount; i ++ ) { let g; try { g = o.getGeometryIdAt( i ); } catch { continue; } k ++; if ( ! o.getVisibleAt( i ) ) continue; const { vertexStart: s, vertexCount: c } = o.getGeometryRangeAt( g ); copy( o, i, s, s + c ); }   // a deleted copy throws
		else meshes.push( [ o, o.matrixWorld, 0, n ] ); } );
	for ( const [ o, matrix, from, to ] of meshes ) {
		const p = o.geometry.attributes.position, step = Math.max( 1, Math.floor( ( to - from ) * meshes.length / max ) ), pick = new Set( step > 1 ? tips( p, from, to ) : [] ); for ( let i = from; i < to; i += step ) pick.add( i );
		for ( const i of pick ) out.push( o.getVertexPosition( i, new Vector3() ).applyMatrix4( matrix ) );   // getVertexPosition follows skinning and morphs
	}
	return out;
}

function axes( camera ) {
	camera.updateMatrixWorld(); const r = new Vector3(), u = new Vector3(), f = new Vector3();
	camera.matrixWorld.extractBasis( r, u, f ); return { r, u, f: f.negate() };
}

// Keeps the lens and the direction of view, moves the camera. Use it for a product or a character.
export function frameMove( camera, points, win = SAFE ) {
	const { r, u, f } = axes( camera ), ty = Math.tan( degToRad( camera.fov ) / 2 ), tx = ty * camera.aspect, o = points[ 0 ];
	const q = points.map( ( p ) => { const d = p.clone().sub( o ); return [ d.dot( r ), d.dot( u ), d.dot( f ) ]; } );
	const solve = ( k, lo, hi, t ) => {
		const a = most( q.map( ( p ) => p[ k ] - p[ 2 ] * t * hi ) ), b = least( q.map( ( p ) => p[ k ] - p[ 2 ] * t * lo ) );
		return { d: ( a - b ) / ( t * ( hi - lo ) ),                       // the distance at which the points fill the window on this axis
			at( d ) {                                                        // the sideways position that centers them, when the other axis decided the distance
				let x = a - d * t * hi, y = b - d * t * lo;
				for ( let i = 0; i < 30; i ++ ) { const m = ( x + y ) / 2, s = q.map( ( p ) => ( p[ k ] - m ) / ( ( p[ 2 ] + d ) * t ) ); if ( ( least( s ) + most( s ) ) / 2 > ( lo + hi ) / 2 ) x = m; else y = m; }
				return ( x + y ) / 2;
			} };
	};
	const X = solve( 0, win.l, win.r, tx ), Y = solve( 1, win.b, win.t, ty ), close = camera.near * 1.01 - least( q.map( ( p ) => p[ 2 ] ) ), d = Math.max( X.d, Y.d, close );   // close: nearer, the near plane would cut a small subject. Lower camera.near for a jewel
	camera.position.copy( o ).addScaledVector( r, X.at( d ) ).addScaledVector( u, Y.at( d ) ).addScaledVector( f, - d ); camera.updateMatrixWorld();
	return { distance: d, limitedBy: d === close ? 'near' : X.d > Y.d ? 'width' : 'height' };
}

// Keeps the camera where it is, changes the lens and the aim. Use it when the perspective must not change.
export function frameZoom( camera, points, win = SAFE, maxFov = 75 ) {
	const mid = points.reduce( ( a, p ) => a.add( p ), new Vector3() ).divideScalar( points.length ), cx = ( win.l + win.r ) / 2, cy = ( win.b + win.t ) / 2; let ax = 0, ay = 0;
	for ( let i = 0; i < 40; i ++ ) {
		camera.lookAt( mid ); camera.rotateY( ax ); camera.rotateX( ay );
		const { r, u, f } = axes( camera ), s = points.map( ( p ) => { const d = p.clone().sub( camera.position ), z = d.dot( f ); return [ d.dot( r ) / z, d.dot( u ) / z ]; } );
		const x0 = least( s.map( ( v ) => v[ 0 ] ) ), x1 = most( s.map( ( v ) => v[ 0 ] ) ), y0 = least( s.map( ( v ) => v[ 1 ] ) ), y1 = most( s.map( ( v ) => v[ 1 ] ) );
		const ty = Math.max( ( y1 - y0 ) / ( win.t - win.b ), ( x1 - x0 ) / ( win.r - win.l ) / camera.aspect );
		camera.fov = Math.min( maxFov, radToDeg( 2 * Math.atan( ty ) ) ); camera.updateProjectionMatrix();
		ax -= ( ( x0 + x1 ) / 2 - cx * ty * camera.aspect ) * 0.8; ay += ( ( y0 + y1 ) / 2 - cy * ty ) * 0.8;
	}
	camera.updateMatrixWorld(); return { fov: camera.fov, clamped: camera.fov >= maxFov };
}

// A view without one subject: below the frame it was made for, the width is held, above it the height. Past maxFov, move back for the rest.
export function fovFor( fov, baseAspect, aspect, maxFov = 60 ) {
	if ( aspect >= baseAspect ) return fov;
	return Math.min( maxFov, radToDeg( 2 * Math.atan( Math.tan( degToRad( fov ) / 2 ) * baseAspect / aspect ) ) );
}

// What the frame shows of some points: their extent in -1..1, the share of the frame height, and whether all of them are inside a window.
export function measure( camera, points, win = SAFE ) {
	const p = points.map( ( v ) => v.clone().project( camera ) ), X = p.map( ( v ) => v.x ), Y = p.map( ( v ) => v.y ), low = camera.coordinateSystem === WebGPUCoordinateSystem || camera.reversedDepth ? 0 : - 1;   // depth runs from 0 to 1 on WebGPU and when it is reversed, from -1 to 1 on WebGL
	const e = { l: least( X ), r: most( X ), b: least( Y ), t: most( Y ) }, k = 1e-3;
	return { ...e, height: ( e.t - e.b ) / 2, inside: e.l >= win.l - k && e.r <= win.r + k && e.b >= win.b - k && e.t <= win.t + k && p.every( ( v ) => v.z > low && v.z < 1 ) };
}

// ---- one distance for every angle the visitor can reach, with a zone of the screen kept free ----
// mm: the lens as setLens() counts it, or fov in degrees. free: the rectangle of the canvas that the subject may use, in CSS pixels: { x, y, w, h }. margin: share of that rectangle left empty on each side. near: camera.near, so that a small subject is not cut.
// The picture is shifted with setViewOffset, never the camera turned: the subject turns around the middle of the free zone, and the perspective stays right.
export function orbitFrame( points, { width, height, free = { x: 0, y: 0, w: width, h: height }, mm = null, fov = mm ? radToDeg( 2 * Math.atan( 18 / Math.max( 1, width / height ) / mm ) ) : 30, margin = 0.06, center = null, polar = [ 0.9, 1.5 ], azimuth = [ - Math.PI, Math.PI ], step = 0.05, near = 0 } ) {
	const ty = Math.tan( degToRad( fov ) / 2 ), tx = ty * width / height, hx = free.w / width * ( 1 - 2 * margin ) * tx, hy = free.h / height * ( 1 - 2 * margin ) * ty, mid = points.reduce( ( b, p ) => [ b[ 0 ].min( p ), b[ 1 ].max( p ) ], [ points[ 0 ].clone(), points[ 0 ].clone() ] ), C = center ? new Vector3( ...center ) : mid[ 0 ].add( mid[ 1 ] ).multiplyScalar( 0.5 );
	let distance = 0, worst = null; const n = Math.max( 1, Math.ceil( ( azimuth[ 1 ] - azimuth[ 0 ] ) / step ) ), m = Math.max( 1, Math.ceil( ( polar[ 1 ] - polar[ 0 ] ) / step ) ), q = points.map( ( p ) => p.clone().sub( C ) );
	for ( let j = 0; j <= m; j ++ ) for ( let i = 0; i <= n; i ++ ) { const a = azimuth[ 0 ] + ( azimuth[ 1 ] - azimuth[ 0 ] ) * i / n, p = polar[ 0 ] + ( polar[ 1 ] - polar[ 0 ] ) * j / m, sa = Math.sin( a ), ca = Math.cos( a ), sp = Math.sin( p ), cp = Math.cos( p );
		for ( const v of q ) { const toward = v.x * sp * sa + v.y * cp + v.z * sp * ca, x = Math.abs( v.x * ca - v.z * sa ), y = Math.abs( - v.x * cp * sa + v.y * sp - v.z * cp * ca ), d = toward + Math.max( x / hx, y / hy, near * 1.01 ); if ( d > distance ) { distance = d; worst = { azimuth: a, polar: p, by: near * 1.01 > Math.max( x / hx, y / hy ) ? 'near' : x / hx > y / hy ? 'width' : 'height' }; } } }   // a point fits when it is at most hx or hy times its depth off the axis: the distance follows in one line
	return { center: C, distance: distance * ( 1 + step * step / 8 ), fov, width, height, free, polar, azimuth, worst, offset: [ width / 2 - ( free.x + free.w / 2 ), height / 2 - ( free.y + free.h / 2 ) ] };
}
// Puts it on the camera and on the OrbitControls. The visitor may move away, not closer, and may not pan. Run both functions again on every resize.
export function applyOrbitFrame( camera, controls, f, farther = 1.5 ) {
	camera.fov = f.fov; camera.aspect = f.width / f.height; camera.setViewOffset( f.width, f.height, f.offset[ 0 ], f.offset[ 1 ], f.width, f.height ); if ( ! controls ) return;
	controls.target.copy( f.center ); controls.enablePan = false; controls.minDistance = f.distance; controls.maxDistance = f.distance * farther; [ controls.minPolarAngle, controls.maxPolarAngle ] = f.polar; [ controls.minAzimuthAngle, controls.maxAzimuthAngle ] = f.azimuth;
	camera.position.sub( f.center ).setLength( f.distance ).add( f.center ); controls.update();
}
// The proof: the camera really goes to random angles, corners included, and every point is projected. spill: how far the worst point leaves the free zone, in pixels. 0 or less: inside.
export function proveOrbit( camera, points, f, tries = 400 ) {
	let spill = - Infinity, at = null; const c = camera.clone(), v = new Vector3(), R = ( [ a, b ], u ) => a + ( Math.min( b, a + 2 * Math.PI ) - a ) * u; applyOrbitFrame( c, null, f );
	for ( let i = 0; i < tries; i ++ ) { const a = R( f.azimuth, i < 4 ? i & 1 : Math.random() ), p = R( f.polar, i < 4 ? i >> 1 : Math.random() ); c.position.setFromSphericalCoords( f.distance, p, a ).add( f.center ); c.lookAt( f.center ); c.updateMatrixWorld();
		for ( const q of points ) { v.copy( q ).project( c ); const x = ( v.x + 1 ) / 2 * f.width, y = ( 1 - v.y ) / 2 * f.height, out = Math.max( f.free.x - x, x - f.free.x - f.free.w, f.free.y - y, y - f.free.y - f.free.h ); if ( out > spill ) { spill = out; at = { azimuth: + a.toFixed( 2 ), polar: + p.toFixed( 2 ) }; } } }
	return { spill: + spill.toFixed( 1 ), at };
}

// ---- an orbit that stays in the room ----
// Sets the limits of OrbitControls so that the camera never reaches a wall: turns outward from the view now on screen, at the greatest distance, for every height that the controls allow.
// walls: meshes of the walls, the ceiling, the floor and what stands as high as the lens. margin: meters kept free, measured square to the wall. Call it once the opening view, maxDistance and the polar limits are set, and again when one of them changes.
export function orbitRoom( controls, walls, { margin = 0.3, step = 0.02 } = {} ) {
	const camera = controls.object, C = controls.target, ray = new Raycaster(), dir = new Vector3(), n = new Vector3(), toWorld = new Matrix3(), start = Math.atan2( camera.position.x - C.x, camera.position.z - C.z ), low = Math.max( 0.01, controls.minPolarAngle ), high = Math.min( Math.PI - 0.01, controls.maxPolarAngle ), rows = Math.max( 1, Math.ceil( ( high - low ) / 0.05 ) );
	ray.layers.enableAll(); for ( const w of walls ) w.updateWorldMatrix( true, true );
	const free = ( a ) => { let d = Infinity, by = null; for ( let i = 0; i <= rows; i ++ ) { ray.set( C, dir.setFromSphericalCoords( 1, low + ( high - low ) * i / rows, a ) ); const hit = ray.intersectObjects( walls, true )[ 0 ]; if ( ! hit ) continue; const slope = Math.abs( n.copy( hit.face.normal ).applyNormalMatrix( toWorld.getNormalMatrix( hit.object.matrixWorld ) ).dot( dir ) ), own = hit.distance - margin / Math.max( slope, 0.05 ); if ( own < d ) { d = own; by = hit.object.name || 'a wall'; } } return { d, by }; };
	const first = free( start ), asked = controls.maxDistance, distance = Math.min( asked, first.d ); if ( ! ( distance > controls.minDistance ) || distance === Infinity ) throw new Error( distance === Infinity ? 'orbitRoom: no wall around the target and no maxDistance' : `orbitRoom: ${ first.by } is ${ first.d.toFixed( 2 ) } m away in the opening direction. Move the target or lower minDistance` );
	const end = ( side ) => { let a = 0; while ( a + step < Math.PI ) { const f = free( start + side * ( a + step ) ); if ( f.d < distance ) return { a, by: f.by }; a += step; } return { a: Math.PI, by: null }; }, l = end( - 1 ), r = end( 1 ), all = ! l.by && ! r.by;
	controls.maxDistance = distance; controls.minAzimuthAngle = all ? - Infinity : start - l.a; controls.maxAzimuthAngle = all ? Infinity : start + r.a; controls.enablePan = false; controls.update();
	return { distance, asked, azimuth: [ start - l.a, start + r.a ], stoppedBy: [ l.by, r.by ], opening: first.by };                 // distance under asked: the opening view was against a wall. A shorter maxDistance gives a wider turn
}
