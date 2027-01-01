// sequence.js: a film written as data, its player, the handover to the visitor and back. Works with WebGLRenderer and WebGPURenderer.
// A shot: { name, why, position, target, mm, focus, stop, to: { position, target, mm, focus }, seconds, hold, ramp, arc, handheld, subject: { at, height }, line, frame: { points, win: ( aspect ) => window } }
import { PerspectiveCamera, Quaternion, Vector3 } from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { createShot, createFree, checkCuts, setLens } from './shots.js';
import { frameMove, measure } from './framing.js';

// The same shots for another format. A shot with `frame` is solved at its last position, and its start moves by the same amount, so the move keeps its length. Call it again after a resize.
export function fitShots( shots, aspect ) {
	return shots.map( ( s ) => {
		if ( ! s.frame ) return s; const V = ( a ) => new Vector3( ...a ), end = { ...s, ...s.to }, c = new PerspectiveCamera( 40, aspect, 0.1, 500 ); c.position.set( ...end.position ); c.lookAt( ...end.target ); setLens( c, end.mm );
		const dir = c.getWorldDirection( new Vector3() ), { distance } = frameMove( c, s.frame.points, s.frame.win( aspect ) ), by = c.position.clone().sub( V( end.position ) ), back = - by.dot( dir ), slide = by.clone().addScaledVector( dir, back );   // back: along the view. slide: sideways, and the aim goes with it
		const move = ( p, d ) => V( p ).add( d ).toArray(), far = ( f ) => f && f + back;
		return { ...s, position: move( s.position, by ), target: move( s.target, slide ), focus: far( s.focus ), to: s.to && { ...s.to, position: move( end.position, by ), target: move( end.target, slide ), focus: far( end.focus ) }, solved: distance };
	} );
}

// Sentences to read, for every cut in the list and for the loop back to the first shot. Empty: the cuts hold. Shots with a frame are solved first, as the player gets them.
export function checkSequence( shots, aspect = 16 / 9, loop = true ) {
	const list = fitShots( shots, aspect ).map( ( s ) => ( { name: s.name, seconds: s.seconds, hold: s.hold || [ 0.4, 0.5 ], start: { position: s.position, target: s.target, mm: s.mm }, end: s.to && { position: s.position, target: s.target, mm: s.mm, ...s.to }, subject: s.subject, line: s.line } ) );
	return [ ...new Set( checkCuts( loop ? [ ...list, list[ 0 ] ] : list, aspect ) ) ];
}

// Every shot with a frame, in every format: the subject stays in the picture during the whole move and inside its window at the end. Sentences to read, empty when it holds.
export function checkFrames( shots, aspects = [ 9 / 16, 16 / 9, 21 / 9 ], step = 0.1 ) {
	const out = []; for ( const aspect of aspects ) for ( const s of fitShots( shots, aspect ) ) { if ( ! s.frame ) continue; const play = createSequence( [ s ] ), c = new PerspectiveCamera( 40, aspect, 0.1, 500 ), all = { l: - 1, r: 1, b: - 1, t: 1 };
		for ( let t = 0; t < s.seconds; t += step ) { play.play( c, t ); if ( ! measure( c, s.frame.points, all ).inside ) { out.push( `${ s.name }, ${ aspect.toFixed( 2 ) }: the subject is cut at ${ t.toFixed( 1 ) } s` ); break; } }
		play.play( c, s.seconds - 1e-3 ); if ( ! s.handheld && ! measure( c, s.frame.points, s.frame.win( aspect ) ).inside ) out.push( `${ s.name }, ${ aspect.toFixed( 2 ) }: outside its window at the end` ); }
	return out;
}

export function createSequence( shots ) {
	const list = shots.map( ( s ) => createShot( { from: { position: s.position, target: s.target, mm: s.mm, focus: s.focus }, to: s.to, seconds: s.seconds, hold: s.hold, ramp: s.ramp, arc: s.arc, handheld: s.handheld } ) ), starts = []; let total = 0; for ( const s of shots ) { starts.push( total ); total += s.seconds; }
	let last = - 1, before = 0; const at = ( t ) => { t = ( t % total + total ) % total; let i = starts.length - 1; while ( starts[ i ] > t + 1e-9 ) i --; return { index: i, local: t - starts[ i ] }; };
	return { shots, starts, total, at,
		// cut is true on the first frame of a shot, and after a jump in time: pass it on to chain.cut()
		play( camera, t ) { const { index, local } = at( t ), cut = index !== last || Math.abs( t - before ) > 0.5; last = index; before = t; return { index, shot: shots[ index ], cut, focus: list[ index ].apply( camera, local ).focus }; },
	};
}

// ---- the visitor's seat: a camera that the controls drive. Nobody sees through it directly ----
export function createOrbit( seat, dom, { center, distance = [ 2, 12 ], polar = [ 0.9, 1.5 ], azimuth = [ - Infinity, Infinity ] } ) {
	const c = new OrbitControls( seat, dom ); c.enabled = false; c.enablePan = false; c.enableDamping = true; [ c.minDistance, c.maxDistance ] = distance; [ c.minPolarAngle, c.maxPolarAngle ] = polar; [ c.minAzimuthAngle, c.maxAzimuthAngle ] = azimuth;
	return { controls: c, set enabled( v ) { c.enabled = v; },
		place( from ) { seat.position.copy( from.position ); c.target.set( ...center ); c.enableDamping = false; c.update(); c.enableDamping = true; },   // the controls clamp it into their limits at once
		update( dt ) { c.dampingFactor = 1 - Math.pow( 0.95, 60 * dt ); c.update(); return seat.position.distanceTo( c.target ); },
		dispose() { c.dispose(); } };
}
export function createWalk( seat, dom, { solids = [], eye = 1.6, speed = 1.4 } = {} ) {
	const free = createFree( solids, 0.3 ), keys = new Set(), go = new Vector3(), v = new Vector3(), UP = new Vector3( 0, 1, 0 ), off = new AbortController(), { signal } = off; let yaw = 0, pitch = 0, on = false, drag = null;
	dom.addEventListener( 'pointerdown', ( e ) => { drag = [ e.clientX, e.clientY ]; dom.setPointerCapture?.( e.pointerId ); }, { signal } ); dom.addEventListener( 'pointerup', () => { drag = null; }, { signal } ); dom.addEventListener( 'pointercancel', () => { drag = null; }, { signal } );
	dom.addEventListener( 'pointermove', ( e ) => { if ( ! drag || ! on ) return; yaw += ( e.clientX - drag[ 0 ] ) * 0.003; pitch = Math.max( - 1.2, Math.min( 1.2, pitch + ( e.clientY - drag[ 1 ] ) * 0.003 ) ); drag = [ e.clientX, e.clientY ]; }, { signal } );
	addEventListener( 'keydown', ( e ) => keys.add( e.code ), { signal } ); addEventListener( 'keyup', ( e ) => keys.delete( e.code ), { signal } ); addEventListener( 'blur', () => keys.clear(), { signal } ); const k = ( ...c ) => c.some( ( x ) => keys.has( x ) ) ? 1 : 0;
	return { set enabled( x ) { on = x; if ( ! x ) v.set( 0, 0, 0 ); },
		place( from ) { from.getWorldDirection( go ); yaw = Math.atan2( - go.x, - go.z ); pitch = Math.asin( go.y ); seat.position.set( from.position.x, eye, from.position.z ); this.update( 0 ); },
		update( dt ) {
			seat.rotation.set( pitch, yaw, 0, 'YXZ' ); if ( on && dt > 0 ) { go.set( k( 'KeyD', 'ArrowRight' ) - k( 'KeyA', 'ArrowLeft' ), 0, k( 'KeyS', 'ArrowDown' ) - k( 'KeyW', 'ArrowUp' ) ); if ( go.lengthSq() ) go.normalize().applyAxisAngle( UP, yaw ).multiplyScalar( speed ); v.lerp( go, 1 - Math.exp( - 8 * dt ) );
				for ( const a of [ 'x', 'z' ] ) { const d = Math.abs( v[ a ] * dt ); if ( d > 1e-6 ) { go.set( 0, 0, 0 )[ a ] = Math.sign( v[ a ] ); if ( free( seat.position, go, d + 0.01 ) > d ) seat.position[ a ] += v[ a ] * dt; else v[ a ] = 0; } } }   // one axis at a time: the visitor slides along a wall
			seat.updateMatrixWorld(); return 3;
		},
		dispose() { off.abort(); keys.clear(); } };
}

// ---- film, visitor, film ----
// The picture never jumps at the handover: the gap between the two cameras starts at its full size, with the speed of the film, and shrinks to zero. pace: the fastest slide in m/s.
// Back to the film: a slide when the way is short and free, a cut otherwise. Both start at the beginning of a shot.
export function createDirector( { camera, chain = null, sequence, seat, visitor, dom, solids = [], mm = 35, idle = 12, pace = 1.5, near = 4, dof = null } ) {
	const free = createFree( solids, 0.15 ), P = new Vector3(), V = new Vector3(), R = new Vector3(), W = new Vector3(), q = new Quaternion(), p0 = new Vector3(), q0 = new Quaternion(), moved = new Vector3(), old = { p: new Vector3(), q: new Quaternion(), ok: false };
	let mode = 'film', t = 0, since = 1e9, rate = 3, quiet = 0, zoom = 0, focus = 5, F0 = 0, aperture = dof?.stop, S0 = 0;
	const turnOf = ( a, out ) => { if ( a.w < 0 ) a.set( - a.x, - a.y, - a.z, - a.w ); const s = Math.hypot( a.x, a.y, a.z ); return out.set( a.x, a.y, a.z ).multiplyScalar( s > 1e-9 ? 2 * Math.atan2( s, a.w ) / s : 2 ); }, spin = ( r ) => { const a = r.length(); return a > 1e-9 ? q.setFromAxisAngle( r.clone().divideScalar( a ), a ) : q.identity(); };
	const open = ( to, fromLens ) => { P.copy( p0 ).sub( to.position ); turnOf( to.quaternion.clone().invert().multiply( q0 ), R ); zoom = fromLens - to.getFocalLength(); rate = Math.max( 0.8, Math.min( 4, pace * Math.E / Math.max( P.length(), 1e-3 ) ) ); since = 0; };   // the gap between what was seen and where the picture goes
	const clear = ( a, b, limit ) => { const d = a.distanceTo( b ); return d < 1e-3 || ( d < limit && free( a, b.clone().sub( a ).divideScalar( d ), d ) > d - 0.01 ); };   // a slide never passes through a wall
	const fade = ( dt ) => { since += dt; const e = Math.exp( - rate * since ), k = ( 1 + rate * since ) * e; camera.position.add( P.clone().multiplyScalar( k ).addScaledVector( V, since * e ) ); camera.quaternion.multiply( spin( R.clone().multiplyScalar( k ).addScaledVector( W, since * e ) ) ); return k; };
	const off = new AbortController(), { signal } = off, wake = ( e ) => { quiet = 0; if ( mode === 'film' ) api.take(); }; for ( const n of [ 'pointerdown', 'wheel' ] ) dom.addEventListener( n, wake, { capture: true, passive: true, signal } ); dom.addEventListener( 'pointermove', ( e ) => { if ( e.buttons ) quiet = 0; }, { passive: true, signal } ); addEventListener( 'keydown', wake, { signal } );
	const api = { get mode() { return mode; }, get time() { return t; }, seek( x ) { t = x; since = 1e9; }, set sequence( s ) { sequence = s; },   // after a resize: the same shots, solved for the new shape
		take() { if ( mode === 'visitor' ) return; mode = 'visitor'; quiet = 0; seat.aspect = camera.aspect; setLens( seat, mm ); visitor.place( camera ); visitor.enabled = true; seat.updateMatrixWorld(); p0.copy( camera.position ); q0.copy( camera.quaternion ); F0 = focus; S0 = aperture; if ( clear( p0, seat.position, Infinity ) ) open( seat, camera.getFocalLength() ); else { since = 1e9; api.cutNow = true; } },   // V and W, the speed of the last film frames, are already known
		giveBack() { if ( mode === 'film' ) return; mode = 'film'; visitor.enabled = false; p0.copy( camera.position ); q0.copy( camera.quaternion ); const mmNow = camera.getFocalLength(), i = sequence.at( t ).index; V.set( 0, 0, 0 ); W.set( 0, 0, 0 ); F0 = focus; S0 = aperture;
			sequence.play( camera, t = sequence.starts[ i ] ); if ( clear( p0, camera.position, near ) && q0.angleTo( camera.quaternion ) < 1.2 ) return open( camera, mmNow );   // close to where the visitor took over: slide back, the shot starts again
			sequence.play( camera, t = sequence.starts[ ( i + 1 ) % sequence.shots.length ] ); since = 1e9; api.cutNow = true; },   // too far, or something in between: cut to the next shot
		update( dt ) {
			let cut = false, k = 0, goal, stop;
			if ( mode === 'film' ) { const f = sequence.play( camera, t ); t += dt; cut = f.cut; if ( cut ) since = 1e9; goal = f.focus; stop = f.shot.stop; if ( since < 8 / rate ) { const z = camera.getFocalLength(); k = fade( dt ); setLens( camera, z + zoom * k ); } else since = 1e9; }
			else { moved.copy( seat.position ); goal = visitor.update( dt ); quiet = moved.distanceTo( seat.position ) > 0.02 * dt ? 0 : quiet + dt; stop = 11; camera.position.copy( seat.position ); camera.quaternion.copy( seat.quaternion ); setLens( seat, mm ); k = since < 8 / rate ? fade( dt ) : 0; setLens( camera, mm + zoom * k ); }
			cut ||= !! api.cutNow; api.cutNow = false; camera.updateMatrixWorld(); focus = goal + ( F0 - goal ) * k; if ( dof && stop ) dof.stop = aperture = stop + ( ( S0 || stop ) - stop ) * k;
			if ( mode === 'film' && dt > 0 ) { if ( old.ok && ! cut ) { V.copy( camera.position ).sub( old.p ).divideScalar( dt ); turnOf( old.q.clone().invert().multiply( camera.quaternion ), W ).divideScalar( dt ); } else { V.set( 0, 0, 0 ); W.set( 0, 0, 0 ); } old.p.copy( camera.position ); old.q.copy( camera.quaternion ); old.ok = true; if ( since < 1e8 ) { V.set( 0, 0, 0 ); W.set( 0, 0, 0 ); } }
			if ( chain ) { if ( cut ) chain.cut(); if ( chain.uniforms?.focus ) chain.uniforms.focus.value = focus; }
			if ( mode === 'visitor' && idle && quiet > idle ) api.giveBack();
			return { mode, cut, focus };
		},
		dispose() { off.abort(); } };   // its own listeners. The visitor has its own dispose()
	return api;
}
