// mirror.js: a mirror or a wet floor for the chain of chain-webgpu.md. WebGPURenderer, on WebGPU and on its WebGL 2 fallback, with an ordinary depth buffer.
// const mirror = createMirror( floor ); createChain( renderer, scene, camera, { mirrors: [ mirror ] } )
import * as THREE from 'three/webgpu';
import { reflector, Fn, Loop, float, vec2, vec3, vec4, nodeObject, output, materialColor, mrt, uniform, velocity, positionWorld, normalWorld, normalViewGeometry, cameraPosition, cameraProjectionMatrix, screenSize, getViewPosition, mx_noise_float } from 'three/tsl';

// Pools where the noise is high, damp stone elsewhere. 0 to 1, for the `wet` option.
export const puddles = ( size = 1.6, share = 0.5 ) => mx_noise_float( vec3( positionWorld.xz.div( size ), 3.1 ) ).add( mx_noise_float( vec3( positionWorld.xz.div( size * 0.27 ), 7.7 ) ).mul( 0.3 ) ).mul( 0.5 ).add( 0.5 ).smoothstep( 0.92 - share, 1.08 - share );

// mesh: a flat PlaneGeometry, turned as you like. It mirrors on the side it faces. Keep it opaque: only then is it in the pre-pass.
// wet: 0 dry, 1 a pool, a number or a node. rough: blur of a pool, dry: blur of the damp part, in radians. f0: 0.03 water, 0.05 varnish, 0.9 a real mirror. scale: size of the mirrored picture, as a share of the canvas.
// samples: leave it at 0, even when the chain uses 4. On WebGPU a multisampled mirror gives a black picture, because its depth is read here.
export function createMirror( mesh, { wet = 1, rough = 0.006, dry = 0.09, dryShare = 0.35, darken = 0.45, f0 = 0.03, scale = 0.5, samples = 0, taps = 14, glow = 1 } = {} ) {
	const mirror = reflector( { resolutionScale: scale, bounces: false, generateMipmaps: true, depth: true, samples } ), depth = mirror.getDepthNode(), old = mesh.material; mesh.add( mirror.target ); mesh.renderOrder = 10;   // last of the opaque objects: the shadow maps are ready, and covered pixels cost nothing
	const hidden = [], draw = mirror.reflector.updateBefore; mirror.reflector.updateBefore = function ( frame ) { const seen = hidden.filter( ( o ) => o.visible ); for ( const o of seen ) o.visible = false; const r = draw.call( this, frame ); for ( const o of seen ) o.visible = true; return r; };   // not by layer: a different layer mask draws every shadow map again
	const m = mesh.material = new THREE.MeshPhysicalNodeMaterial( { color: old.color, map: old.map, normalMap: old.normalMap, roughness: old.roughness, metalness: 0 } );
	m.specularIntensity = 0;                                                    // the mirror replaces the highlights and the environment: with both, every lamp counts twice
	const unproject = uniform( new THREE.Matrix4() ).onObjectUpdate( ( { camera }, self ) => self.value.copy( mirror.reflector.getVirtualCamera( camera ).projectionMatrix ).invert() ), world = uniform( new THREE.Matrix4() ), project = uniform( new THREE.Matrix4() ), before = uniform( new THREE.Matrix4() ), next = new THREE.Matrix4();
	const pool = nodeObject( wet ).clamp( 0, 1 ).toVar(), sharp = pool.smoothstep( 0.35, 0.65 ), blur = sharp.mix( float( dry ), float( rough ) ), strength = sharp.mix( float( dryShare ).mul( pool.mul( 0.8 ).add( 0.2 ) ), 1 );
	const at = mirror.uvNode, eye = cameraPosition.sub( positionWorld ), floorAway = eye.length(), cosine = eye.normalize().dot( normalWorld ).clamp( 0.02, 1 ), seen = ( p ) => getViewPosition( p, depth.sample( p ).r, unproject );
	// how far behind the surface the mirrored thing is, as a share of the whole path: 0 where it touches the floor, near 1 far away. That is what widens the blur
	const share = ( p ) => { const d = seen( p ).length(); return d.sub( floorAway ).div( d ).clamp( 0.004, 1 ); };
	const picture = Fn( () => {
		const high = cameraProjectionMatrix.element( 1 ).y.mul( 0.5 ), n = normalViewGeometry.xy.add( vec2( 0, 1e-4 ) ).normalize(), along = vec2( n.x, n.y.negate() ), across = vec2( along.y, along.x.negate() ), flat = vec2( screenSize.y.div( screenSize.x ).negate(), 1 );   // the picture is flipped left to right
		const lod = ( k ) => blur.mul( k ).mul( high ).mul( screenSize.y ).mul( scale ).mul( cosine.sqrt() ).mul( 1.6 / Math.sqrt( taps ) ).add( 1 ).log2(), k0 = share( at ).toVar(), w0 = k0.mul( k0 ).reciprocal().mul( 0.6 ).toVar(), sum = mirror.sample( at ).level( lod( k0 ) ).rgb.min( 40 ).mul( w0 ).toVar(), all = w0.toVar();
		Loop( taps, ( { i } ) => {                                               // a tap counts if the cone of its own distance reaches this pixel. The cone is long and narrow at a low angle: the streaks of a wet street
			const r = float( i ).add( 0.5 ).div( taps ).sqrt().mul( 2 ), a = float( i ).mul( 2.39996 ), p = at.add( along.mul( a.sin() ).add( across.mul( a.cos() ).mul( cosine ) ).mul( r ).mul( blur ).mul( high ).mul( flat ) ).toVar(), k = share( p ).toVar(), u = r.div( k ), w = u.mul( u ).mul( - 0.5 ).exp().div( k.mul( k ) ).toVar();
			sum.addAssign( mirror.sample( p ).level( lod( k ) ).rgb.min( 40 ).mul( w ) ); all.addAssign( w );
		} );
		return sum.div( all );
	} )().toVar();
	const light = picture.mul( cosine.oneMinus().pow( 5 ).mul( 1 - f0 ).add( f0 ) ).mul( strength );
	m.colorNode = materialColor.mul( pool.mul( darken ).oneMinus() );             // wet stone is darker
	m.outputNode = vec4( output.rgb.add( light ), output.a );
	// The surface stands still while the image in it slides. Temporal antialiasing and shutter blur need the motion of the image: that of a point as far behind the surface as the object is in front
	const still = Fn( () => { const v = seen( at ).mul( vec3( - 1, 1, 1 ) ).toVar(), a = project.mul( vec4( v, 1 ) ), b = before.mul( world.mul( vec4( v, 1 ) ) ); return a.xy.div( a.w ).sub( b.xy.div( b.w ) ); } )();
	m.mrtNode = mrt( { velocity: sharp.greaterThan( 0.5 ).select( still, velocity ), emissive: vec4( light.sub( 1 ).max( 0 ).mul( glow ), 1 ) } );   // only lamps in the mirror glow, not the whole mirrored picture
	return { mesh, material: m, node: mirror,
		hidden,                                                                   // hidden.push( houses ): seen directly, absent from the mirror, draw calls saved
		update( camera, cut ) { camera.updateMatrixWorld(); next.multiplyMatrices( camera.projectionMatrix, camera.matrixWorldInverse ); before.value.copy( cut || ! this.known ? next : this.known ); this.known = ( this.known || new THREE.Matrix4() ).copy( next ); world.value.copy( camera.matrixWorld ); project.value.copy( camera.projectionMatrix ); },   // the chain calls it, before the jitter
		dispose() { mirror.dispose(); m.dispose(); mesh.remove( mirror.target ); mesh.material = old; } };
}
