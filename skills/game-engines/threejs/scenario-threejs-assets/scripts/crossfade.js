// crossfade.js: one model takes the place of another with no jump. Both are drawn for half a second, each on the pixels the other leaves free.
// WebGLRenderer, or WebGPURenderer when TSL (import * as TSL from 'three/tsl') is given. Copy it into the project.
//
//   const out = dither( light, 'out' );                       // right after loading it, before its first picture
//   const come = dither( full, 'in' );                        // full now wears veiled copies of its materials
//   await prepare( renderer, full, camera, scene );
//   come.clean(); await prepare( renderer, full, camera, scene ); come.veil();   // the final shaders too: no wait at the end
//   scene.add( full );
//   out.value = come.value = k;                               // each frame, k from 0 to 1 over about 0.5 s
//   come.clean( true ); release( light );                     // at 1: the final materials, no test per pixel any more

const drawn = ( o ) => o.isMesh || o.isLine || o.isPoints;

export function dither( object, way, { TSL } = {} ) {

	const amount = TSL ? TSL.uniform( 0 ) : { value: 0 }, enters = way === 'in', kept = new Map(), list = ( o ) => ( Array.isArray( o.material ) ? o.material : [ o.material ] );
	const patch = ( m ) => {

		if ( TSL ) { const n = TSL.interleavedGradientNoise( TSL.screenCoordinate.xy ); m.maskNode = enters ? n.lessThan( amount ) : n.greaterThanEqual( amount ); return m; }
		const before = m.onBeforeCompile, key = m.customProgramCacheKey.call( m );
		m.onBeforeCompile = ( s, r ) => { before.call( m, s, r ); s.uniforms.ditherAmount = amount; if ( ! s.fragmentShader.includes( 'void main() {' ) ) throw new Error( 'crossfade.js: main() not found in the shader' ); s.fragmentShader = s.fragmentShader.replace( 'void main() {', `uniform float ditherAmount;\nvoid main() {\n\tif ( ( fract( 52.9829189 * fract( dot( floor( gl_FragCoord.xy ), vec2( 0.06711056, 0.00583715 ) ) ) ) < ditherAmount ) != ${ enters } ) discard;` ); };
		m.customProgramCacheKey = () => `dither-${ way }-${ key }`; return m;

	};
	const copy = ( m ) => { const c = m.clone(); c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey; return patch( c ); }; // clone() forgets both
	object.traverse( ( o ) => { if ( drawn( o ) ) for ( const m of list( o ) ) if ( ! kept.has( m ) ) kept.set( m, enters ? copy( m ) : patch( m ) ); } );
	const wear = ( map ) => object.traverse( ( o ) => { if ( drawn( o ) ) o.material = Array.isArray( o.material ) ? o.material.map( ( m ) => map.get( m ) || m ) : map.get( o.material ) || o.material; } ), back = new Map( [ ...kept ].map( ( [ a, b ] ) => [ b, a ] ) );
	if ( enters ) wear( kept );
	return { get value() { return amount.value; }, set value( k ) { amount.value = Math.min( 1, Math.max( 0, k ) ); }, veil() { wear( kept ); }, clean( last = false ) { wear( back ); if ( last && enters ) for ( const m of kept.values() ) m.dispose(); } };

}
