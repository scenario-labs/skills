// shots.js: lens in millimeters, timed moves, handheld motion, followers, a shoulder rig with collision, checks on a cut list.
// Everything takes time in seconds. A shot is a pure function of time: the same t gives the same frame. Runs in the browser and in Node.
import { Box3, MathUtils, Raycaster, Vector3 } from 'three';
const { clamp, damp, lerp, degToRad, radToDeg } = MathUtils;

// ---- lens ----
// three.js counts millimeters on a 35 mm wide film by default; photographers count on 36. In portrait the 36 mm are the height.
// The result is a vertical angle for this aspect ratio: call again after every change of camera.aspect.
export function setLens( camera, mm ) { camera.filmGauge = 36; camera.setFocalLength( mm ); return camera.fov; }
export const wideAngle = ( camera ) => radToDeg( 2 * Math.atan( Math.tan( degToRad( camera.fov ) / 2 ) * camera.aspect ) );
// Blur of a real lens, in pixels of radius, for a point at distance z: fills the disc of dof() with a value a photographer would get.
export function discPixels( camera, { f = 2, focus, z, width } ) { const mm = camera.getFocalLength(), F = focus * 1000, Z = z * 1000; return Math.abs( mm * mm / f * ( Z - F ) / ( Z * ( F - mm ) ) ) / 36 * width / 2; }

// ---- timing ----
// A dolly: the speed ramps up during the first part of the move, stays constant, ramps down. 0..1 in, 0..1 out.
export function travel( u, rampIn = 0.25, rampOut = 0.4 ) {
	u = clamp( u, 0, 1 ); const area = 1 - rampIn / 2 - rampOut / 2, S = ( x ) => x * x * x - x * x * x * x / 2;
	let s = rampIn > 0 ? rampIn * S( Math.min( 1, u / rampIn ) ) : 0;
	s += Math.max( 0, Math.min( u, 1 - rampOut ) - rampIn );
	if ( rampOut > 0 && u > 1 - rampOut ) s += rampOut * ( 0.5 - S( ( 1 - u ) / rampOut ) );
	return s / area;
}
// The head of the tripod after a pan: passes the mark by a few percent, then rests. Use it on the aim, never on the position.
export function settle( u, over = 0.03 ) { const x = travel( Math.min( 1, u / 0.75 ), 0.3, 0.45 ), k = clamp( ( u - 0.55 ) / 0.45, 0, 1 ); return x + over * Math.sin( Math.PI * k ) * ( 1 - k ) * 1.8; }

// ---- a shot ----
// from, to: { position, target, mm, focus }. hold: seconds without motion at both ends. arc: turn around the target instead of cutting the corner.
export function createShot( { from, to = from, seconds = 4, hold = [ 0.4, 0.5 ], ramp = [ 0.25, 0.4 ], arc = false, handheld = null } ) {
	const v = ( a ) => new Vector3( ...a ), A = { ...from, position: v( from.position ), target: v( from.target ) }, B = { ...from, ...to, position: v( to.position || from.position ), target: v( to.target || from.target ) };
	const aim = new Vector3(), a = new Vector3(), b = new Vector3();
	return { seconds, from: A, to: B,
		apply( camera, t ) {
			const k = travel( ( t - hold[ 0 ] ) / Math.max( 1e-3, seconds - hold[ 0 ] - hold[ 1 ] ), ...ramp );
			aim.lerpVectors( A.target, B.target, k );                          // the aim point moves, the rotation follows
			if ( arc ) { a.subVectors( A.position, A.target ); b.subVectors( B.position, B.target ); const p = Math.atan2( a.x, a.z ), q = Math.atan2( b.x, b.z ), w = p + Math.atan2( Math.sin( q - p ), Math.cos( q - p ) ) * k, r = lerp( Math.hypot( a.x, a.z ), Math.hypot( b.x, b.z ), k ); camera.position.set( Math.sin( w ) * r, lerp( a.y, b.y, k ), Math.cos( w ) * r ).add( aim ); }
			else camera.position.lerpVectors( A.position, B.position, k );
			camera.up.set( 0, 1, 0 ); camera.lookAt( aim ); setLens( camera, lerp( A.mm, B.mm, k ) );
			if ( handheld ) handheld( camera, t );
			camera.updateMatrixWorld(); return { k, focus: lerp( A.focus ?? camera.position.distanceTo( aim ), B.focus ?? camera.position.distanceTo( aim ), k ) };
		} };
}

// ---- handheld ----
// Three layers: weight shift, breathing, hand tremor. amount 1 = a trained operator standing still on a 35 mm lens; walking 1.6; never above 2.
// The angle is divided by the magnification, so a long lens does not turn the same hand into an earthquake.
export function createHandheld( { amount = 1, seed = 1, walk = 0, stepsPerSecond = 1.8 } = {} ) {
	const wave = ( t, f, s ) => ( Math.sin( ( t * f + s * 0.37 ) * 6.283 ) + 0.55 * Math.sin( ( t * f * 1.73 + s * 1.91 ) * 6.283 ) + 0.3 * Math.sin( ( t * f * 2.61 + s * 3.7 ) * 6.283 ) ) / 1.85;
	return ( camera, t ) => {
		const g = amount * Math.min( 1, 35 / camera.getFocalLength() * 1.3 ), d = degToRad( g ), s = seed * 7.13, w = walk * Math.sin( t * stepsPerSecond * 6.283 ), v = walk * Math.abs( Math.sin( t * stepsPerSecond * 3.1416 ) );
		camera.translateX( 0.006 * amount * wave( t, 0.23, s ) + 0.008 * walk * Math.sin( t * stepsPerSecond * 3.1416 ) ); camera.translateY( 0.004 * amount * wave( t, 0.31, s + 2 ) - 0.014 * v );
		camera.rotateX( d * ( 0.22 * wave( t, 0.41, s + 3 ) + 0.035 * wave( t, 3.1, s + 4 ) + 0.06 * w ) );
		camera.rotateY( d * ( 0.26 * wave( t, 0.29, s + 5 ) + 0.03 * wave( t, 2.7, s + 6 ) ) );
		camera.rotateZ( d * 0.12 * wave( t, 0.19, s + 7 ) );
	};
}

// ---- followers: the shared math. A game camera imports these ----
// Exact for a target that moves in a straight line during the frame, so 30 and 120 Hz give the same path. rate 6 covers 95% in half a second.
export function createFollow( rate = 6 ) {
	const at = new Vector3(), last = new Vector3(); let first = true;
	return { at, snap() { first = true; },
		update( target, dt ) {
			if ( first ) { at.copy( target ); last.copy( target ); first = false; return at; }
			if ( ! ( dt > 0 ) ) return at;                                   // a paused page: nothing moves, and no division by zero
			const k = Math.exp( - rate * dt ); for ( const c of [ 'x', 'y', 'z' ] ) { const v = ( target[ c ] - last[ c ] ) / dt / rate; at[ c ] = target[ c ] - v + ( at[ c ] - last[ c ] + v ) * k; }
			last.copy( target ); return at;
		} };
}
// How far a small ball travels before it touches something: five rays. solids: simple boxes, not the detailed meshes.
export function createFree( solids, radius = 0.22 ) {
	const ray = new Raycaster(), side = new Vector3(), up = new Vector3(), from = new Vector3(), Y = new Vector3( 0, 1, 0 );
	return ( origin, dir, distance ) => {
		side.crossVectors( dir, Y ); if ( side.lengthSq() < 1e-6 ) side.set( 1, 0, 0 ); side.normalize(); up.crossVectors( side, dir ); let d = distance;
		for ( const [ x, y ] of [ [ 0, 0 ], [ 1, 1 ], [ - 1, 1 ], [ 1, - 1 ], [ - 1, - 1 ] ] ) {
			ray.set( from.copy( origin ).addScaledVector( side, x * radius * 0.7 ).addScaledVector( up, y * radius * 0.7 ), dir ); ray.far = distance + radius;
			const h = ray.intersectObjects( solids, false )[ 0 ]; if ( h ) d = Math.min( d, h.distance - radius );
		}
		return Math.max( 0, d );
	};
}

// ---- a camera over the shoulder, for a shot ----
// The subject walks, the operator follows: position and heading are damped. A wall pulls the lens in at once and lets it out slowly.
// A post (narrower than 0.5 m) never pulls: the operator steps around it and it wipes through the frame. Pulling in for a post throws the subject out of the picture.
// heading: rotation.y of a character that looks along - z at 0. A game camera with input belongs to scenario-threejs-games; it can import createFollow and createFree.
export function createShoulder( camera, solids, { mm = 35, side = 0.62, height = 1.5, arm = 0.12, distance = 2.3, pitch = - 0.06, follow = 7, turn = 3.5, out = 2.2, handheld = null } = {} ) {
	const walls = [], posts = []; for ( const o of solids ) { const k = new Box3().setFromObject( o ), w = k.max.x - k.min.x, l = k.max.z - k.min.z; if ( Math.max( w, l ) < 0.5 ) posts.push( { x: ( k.min.x + k.max.x ) / 2, z: ( k.min.z + k.max.z ) / 2, clear: Math.hypot( w, l ) / 2 + 0.3, way: 0 } ); else walls.push( o ); }
	const at = createFollow( follow ), free = createFree( walls ), r = new Vector3(), b = new Vector3(), lens = new Vector3(), look = new Vector3(), head = new Vector3(); let d = distance, s = side, step = 0, yaw = 0, first = true;
	return { get pulled() { return 1 - d / distance; }, snap() { at.snap(); first = true; for ( const p of posts ) p.way = 0; },
		// feet: Vector3 on the ground, dt and t in seconds. Returns the focus distance: the head.
		update( feet, heading, dt, t = 0 ) {
			yaw = first ? heading : yaw + Math.atan2( Math.sin( heading - yaw ), Math.cos( heading - yaw ) ) * ( 1 - Math.exp( - turn * dt ) );
			const p = at.update( feet, dt ); r.set( Math.cos( yaw ), 0, - Math.sin( yaw ) ); b.set( Math.sin( yaw ) * Math.cos( pitch ), - Math.sin( pitch ), Math.cos( yaw ) * Math.cos( pitch ) );
			lens.set( p.x, p.y + height, p.z ); const roomSide = free( lens, r, side ); s = first || roomSide < s ? roomSide : damp( s, roomSide, out, dt );
			lens.addScaledVector( r, s ); lens.y += arm; const room = free( lens, b, distance ); d = first || room < d ? room : damp( d, room, out, dt );
			camera.position.copy( lens ).addScaledVector( b, d );
			let want = 0; for ( const q of posts ) { const x = camera.position.x - q.x, z = camera.position.z - q.z, across = x * r.x + z * r.z, along = Math.abs( x * r.z - z * r.x ); if ( along > 1.6 ) { q.way = 0; continue; } q.way ||= Math.sign( across ) || 1; const need = q.clear - across * q.way; if ( need > 0 ) want += q.way * need * MathUtils.smoothstep( 1.6 - along, 0, 1.1 ); }
			step = first ? want : damp( step, want, 9, dt ); camera.position.addScaledVector( r, step ); first = false;
			camera.up.set( 0, 1, 0 ); camera.lookAt( look.copy( lens ).addScaledVector( r, step * 0.4 ).addScaledVector( b, - 6 ) ); setLens( camera, mm ); if ( handheld ) handheld( camera, t ); camera.updateMatrixWorld();
			return camera.position.distanceTo( head.set( p.x, p.y + height + 0.15, p.z ) );
		} };
}

// ---- a cut list, checked ----
// shots: [ { name, seconds, hold: [ in, out ], start: { position, target, mm }, end, subject: { at: [x,y,z], height } , line: [ [x,z], [x,z] ] } ], aspect of the frame.
// line: the direction the action runs in (walk, gaze). Returns sentences; an empty list means the cuts hold.
export function checkCuts( shots, aspect = 16 / 9 ) {
	const out = [], tall = ( mm ) => 2 * Math.atan( 18 / mm / Math.max( 1, aspect ) ), flat = ( a, b ) => Math.atan2( a[ 0 ] - b[ 0 ], a[ 2 ] - b[ 2 ] ), gap = ( a, b ) => Math.abs( Math.atan2( Math.sin( a - b ), Math.cos( a - b ) ) ), size = ( c, s ) => s.height / ( 2 * Math.tan( tall( c.mm ) / 2 ) * Math.hypot( ...c.position.map( ( v, i ) => v - s.at[ i ] ) ) );
	const side = ( c, [ p, q ] ) => { const x = q[ 0 ] - p[ 0 ], z = q[ 1 ] - p[ 1 ]; return ( x * ( c.position[ 2 ] - p[ 1 ] ) - z * ( c.position[ 0 ] - p[ 0 ] ) ) / Math.hypot( x, z ); };
	shots.forEach( ( s, i ) => {
		const a = s.start, b = s.end || a, time = s.seconds - s.hold[ 0 ] - s.hold[ 1 ], wide = 2 * Math.atan( Math.tan( tall( Math.max( a.mm, b.mm ) ) / 2 ) * aspect ), pan = gap( flat( a.target, a.position ), flat( b.target, b.position ) );
		if ( pan > 0.02 && wide / ( pan / time ) < 7 ) out.push( `${ s.name }: the pan crosses the frame in ${ ( wide / ( pan / time ) ).toFixed( 1 ) } s, under 7 it strobes` ); if ( Math.min( ...s.hold ) < 0.3 && s.end ) out.push( `${ s.name }: no rest at the ends of the move, the cut will jerk` );
		const n = shots[ i + 1 ]; if ( ! n ) return; const c = b, d = n.start;
		if ( s.line && n.line ) { const p = side( c, s.line ), q = side( d, n.line ), same = ( n.line[ 1 ][ 0 ] - n.line[ 0 ][ 0 ] ) * ( s.line[ 1 ][ 0 ] - s.line[ 0 ][ 0 ] ) + ( n.line[ 1 ][ 1 ] - n.line[ 0 ][ 1 ] ) * ( s.line[ 1 ][ 1 ] - s.line[ 0 ][ 1 ] ); if ( same > 0 && p * q < 0 && Math.min( Math.abs( p ), Math.abs( q ) ) > 0.4 ) out.push( `${ s.name } to ${ n.name }: the camera jumps over the line, left and right swap` ); }
		if ( s.subject && n.subject ) { const turn = gap( flat( c.position, s.subject.at ), flat( d.position, n.subject.at ) ) * 57.3, k = size( d, n.subject ) / size( c, s.subject ); if ( turn < 30 && k < 1.6 && k > 1 / 1.6 ) out.push( `${ s.name } to ${ n.name }: ${ turn.toFixed( 0 ) } degrees and x${ k.toFixed( 2 ) } in size, it reads as a jump: turn 30 or change the size by 1.6` ); }
	} );
	return out;
}
