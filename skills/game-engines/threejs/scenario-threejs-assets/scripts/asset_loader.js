// asset_loader.js: download with true progress and retries, prepare a model before it is shown, free it. Copy it into the project.
// Works with WebGLRenderer and WebGPURenderer: nothing is imported here.
//
//   const assets = createAssets( { loader, files: manifest.files, onProgress: ( p ) => bar.value = p.ratio } );
//   const full = await assets.load( 'models/horse.glb', { priority: 'low' } );
//   await prepare( renderer, full.scene, camera, scene );
//   scene.add( full.scene ); release( light );

const wait = ( ms ) => new Promise( ( ok ) => setTimeout( ok, ms ) );
const nextFrame = () => new Promise( ( ok ) => requestAnimationFrame( ok ) );
const online = () => navigator.onLine !== false ? wait( 0 ) : new Promise( ( ok ) => addEventListener( 'online', ok, { once: true } ) );

// Seconds the server asks to wait before another request: a number or a date. 0 when it says nothing.
const askedWait = ( r ) => { const v = r.headers.get( 'retry-after' ); return v ? Math.max( 0, /^\d+$/.test( v.trim() ) ? + v : ( Date.parse( v ) - Date.now() ) / 1000 ) || 0 : 0; };

// loader: a GLTFLoader with its decoders set. Give the decoders a LoadingManager of their own: one that never arrives is then cancelled and asked again.
// longestWait: seconds. A server that asks for more ends the load with its message, and the page offers the retry. files: { path: { bytes } } from the manifest, because a compressed answer hides its real length.
// '/shop/models/horse.glb' finds the entry 'models/horse.glb'. A file that is not listed gives a false bar and no check of its length: one warning.
export function createAssets( { loader, files = {}, onProgress = () => {}, retries = 4, stallSeconds = 15, longestWait = 30 } ) {

	const seen = new Map();
	const report = () => {

		let loaded = 0, total = 0; for ( const f of seen.values() ) { loaded += f.loaded; total += Math.max( f.bytes, f.loaded ); }
		onProgress( { loaded, total, ratio: total ? loaded / total : 0 } );

	};
	const listed = ( url ) => {

		const plain = url.split( /[?#]/ )[ 0 ], keys = Object.keys( files ), key = keys.filter( ( k ) => plain === k || plain.endsWith( '/' + k ) ).sort( ( a, b ) => b.length - a.length )[ 0 ];
		if ( ! key && keys.length ) console.warn( `${ url } is not in the manifest: the bar cannot know its size` );
		return files[ key ]?.bytes || 0;

	};
	const track = ( url ) => { if ( ! seen.has( url ) ) seen.set( url, { loaded: 0, bytes: listed( url ) } ); return seen.get( url ); };

	async function download( url, priority ) {

		const f = track( url ), stop = new AbortController(); let timer, got = 0; // got: this request alone. Two loads of one file share f
		const beat = () => { clearTimeout( timer ); timer = setTimeout( () => stop.abort( new Error( `no data for ${ stallSeconds } s: ${ url }` ) ), stallSeconds * 1000 ); };
		f.loaded = 0; beat();
		try {

			const r = await fetch( url, { priority, signal: stop.signal } ), type = r.headers.get( 'content-type' ) || '';
			// A missing file on a single page host often answers 200 with the HTML of the app: asking again never helps.
			const after = askedWait( r ), late = after > longestWait ? `: the server asks to wait ${ Math.ceil( after ) } s` : '';
			if ( ! r.ok || type.startsWith( 'text/html' ) ) throw Object.assign( new Error( `${ r.ok ? 'got a web page instead of' : r.status + ' for' } ${ url }${ late }` ), { after, final: r.ok || !! late || ( r.status < 500 && r.status !== 408 && r.status !== 429 ) } );
			const reader = r.body.getReader(), parts = [];
			for ( ;; ) { const { done, value } = await reader.read(); if ( done ) break; parts.push( value ); got += value.length; f.loaded = Math.max( f.loaded, got ); beat(); report(); }
			if ( f.bytes && got !== f.bytes ) throw new Error( `${ url }: ${ got } bytes instead of ${ f.bytes }` );
			f.bytes = got; return await new Blob( parts ).arrayBuffer();

		} finally { clearTimeout( timer ); }

	}

	async function get( url, { priority = 'auto' } = {} ) {

		for ( let k = 0; ; k ++ ) try { return await download( url, priority ); } catch ( e ) {

			if ( e.final || k >= retries ) throw e;
			console.warn( `${ e.message }. Try ${ k + 2 } of ${ retries + 1 }` );
			if ( navigator.onLine === false ) { await online(); k = - 1; } else await wait( Math.max( 400 * 2 ** k, ( e.after || 0 ) * 1000 ) );

		}

	}

	// Decoders that were asked for and are not there: still on their way, or failed. three.js remembers a failed one, and waits for a stalled one for good.
	const missing = () => [ [ loader.ktx2Loader, 'transcoderPending' ], [ loader.dracoLoader, 'decoderPending' ] ].filter( ( [ l, key ] ) => l?.[ key ] && ! l.workerSourceURL );

	// Model and textures out of the bytes. A decoder has twice stallSeconds after the file itself: it is far smaller.
	const parse = ( data, base ) => new Promise( ( ok, no ) => {

		const timer = setTimeout( () => {

			const late = missing(); if ( ! late.length ) return;
			for ( const [ l ] of late ) if ( l.manager !== loader.manager ) l.manager.abort();
			no( new Error( `no decoder after ${ 2 * stallSeconds } s` ) );

		}, 2000 * stallSeconds );
		( async () => { const gltf = await loader.parseAsync( data, base ); return { gltf, pictures: await Promise.all( ( gltf.parser.json.textures || [] ).map( ( _, i ) => gltf.parser.getDependency( 'texture', i ) ) ) }; } )().then( ok, no ).finally( () => clearTimeout( timer ) );

	} );

	return {
		get,
		// Name the files of a group first, so that the bar knows the whole length before the first byte.
		expect( urls ) { urls.forEach( track ); report(); },
		// GLTFLoader answers with a model without its pictures when one of them fails (decoder not reachable, broken image): that counts as a failure here.
		async load( url, options ) {

			const data = await get( url, options );
			for ( let k = 0; ; k ++ ) {

				let why; try {

					const { gltf, pictures } = await parse( data, url.slice( 0, url.lastIndexOf( '/' ) + 1 ) ); if ( pictures.every( Boolean ) ) return gltf;
					release( gltf.scene ); why = `${ pictures.filter( ( t ) => ! t ).length } texture(s) could not be decoded`;

				} catch ( e ) { if ( ! missing().length ) throw e; why = e.message; } // a broken file stays broken, a decoder can still come
				for ( const [ l, key ] of missing() ) l[ key ] = null;
				if ( k >= retries ) throw new Error( `${ url }: ${ why }` );
				console.warn( `${ url }: ${ why }. Try ${ k + 2 } of ${ retries + 1 }` ); if ( navigator.onLine === false ) await online(); else await wait( 400 * 2 ** k );

			}

		},
	};

}

const materialsOf = ( o ) => ( Array.isArray( o.material ) ? o.material : [ o.material ] );
const texturesOf = ( m ) => Object.values( m ).filter( ( v ) => v?.isTexture );
const variant = ( o ) => [ o.isSkinnedMesh, o.isInstancedMesh, ...Object.keys( o.geometry.attributes ), ...materialsOf( o ).flatMap( ( m ) => [ m.type, m.side, m.transparent, m.alphaTest > 0, m.customProgramCacheKey(), ...Object.keys( m ).filter( ( k ) => m[ k ]?.isTexture ) ] ) ].join();
const isDrawn = ( o ) => o.isMesh || o.isLine || o.isPoints;
const WARM = 31; // a layer that nothing else in the page may use
let busy = Promise.resolve();

// Runs draw() just before the page's next picture, in the same frame. The page then draws over the whole canvas, so nobody sees what draw() left there.
// A page that draws on demand may give no picture: after 100 ms its picture is drawn from here.
const underPicture = ( renderer, scene, camera, draw ) => new Promise( ( ok, no ) => {

	const render = renderer.render, own = Object.hasOwn( renderer, 'render' ); let fired = false;
	const fire = () => { fired = true; clearTimeout( timer ); if ( renderer.render === before ) { if ( own ) renderer.render = render; else delete renderer.render; } try { draw(); ok(); } catch ( e ) { no( e ); } };
	const before = function ( ...a ) { if ( ! fired ) fire(); return render.apply( renderer, a ); };
	const timer = setTimeout( () => { fire(); renderer.render( scene, camera ); }, 100 ); renderer.render = before;

} );

// Does everything the first picture of an object needs, spread over frames, while nothing of it is visible. One object at a time.
// The object must not be in the scene yet, and must already have its final material settings, place and size.
// target: the render target the page draws the scene into (a composer's), null for the canvas. A shader made for one is made again for the other.
export function prepare( renderer, object, camera, scene, { maxVertices = 30000, target = null } = {} ) {

	return ( busy = busy.catch( () => {} ).then( async () => {

		// 1. Shaders, linked by the driver in parallel.
		const pixel = target?.clone(), draw = ( f ) => { const old = renderer.getRenderTarget(); renderer.setRenderTarget( pixel || null ); try { return f(); } finally { renderer.setRenderTarget( old ); } };
		pixel?.setSize( 1, 1 ); await draw( () => renderer.compileAsync( object, camera, scene ) );

		// 2. Textures, one per frame. A color image of 2048 is the longest step of all; KTX2 is almost free.
		const parts = [], textures = new Set(); let lamps = 0; object.traverse( ( o ) => { if ( o.isLight ) lamps ++; if ( isDrawn( o ) ) { parts.push( o ); materialsOf( o ).forEach( ( m ) => texturesOf( m ).forEach( ( t ) => textures.add( t ) ) ); } } );
		if ( lamps ) console.warn( `asset_loader.js: the model brings ${ lamps } light(s). Every lit material of the page will ask for a new shader when it arrives: glb_fix.mjs --lights takes them out` );
		for ( const t of textures ) { renderer.initTexture( t ); await nextFrame(); }

		// 3. Geometry and the first use of each shader: small groups drawn into one pixel, one new shader variant per frame.
		// The object is in the scene only for that draw: the page's own pictures never see it, its lights included.
		const saved = parts.map( ( o ) => [ o.layers.mask, o.frustumCulled ] ), eye = camera.clone(), queue = parts.map( ( o ) => [ variant( o ), o ] ).sort( ( a, b ) => ( a[ 0 ] < b[ 0 ] ? - 1 : 1 ) );
		eye.layers.set( WARM ); parts.forEach( ( o ) => { o.layers.mask = 0; o.frustumCulled = false; } );
		const hidden = () => {

			// Without its lights the scene would ask for another shader. Shadow maps are left alone, and a needsUpdate set by the page waits for the page.
			scene.add( object ); const lights = [], view = {}; scene.traverse( ( o ) => { if ( o.isLight ) lights.push( [ o, o.layers.mask ] ); } );
			const maps = [ renderer.shadowMap, ...lights.map( ( [ l ] ) => l.shadow ) ].filter( Boolean ).map( ( m ) => [ m, m.autoUpdate, m.needsUpdate ] );
			for ( const [ l ] of lights ) l.layers.enableAll(); for ( const [ m ] of maps ) m.autoUpdate = m.needsUpdate = false;
			view.copy = ( v ) => { view.at = [ v.x, v.y, v.z, v.w ]; };
			if ( ! pixel ) { renderer.getViewport( view ); renderer.setViewport( 0, 0, 1, 1 ); }
			try { draw( () => renderer.render( scene, eye ) ); } finally {

				if ( ! pixel ) renderer.setViewport( ...view.at );
				for ( const [ l, mask ] of lights ) l.layers.mask = mask; for ( const [ m, auto, needs ] of maps ) { m.autoUpdate = auto; m.needsUpdate = needs; }
				scene.remove( object );

			}

		};
		try {

			while ( queue.length ) {

				const [ kind, first ] = queue.shift(), group = [ first ]; let n = first.geometry.attributes.position.count;
				while ( queue.length && n < maxVertices && queue[ 0 ][ 0 ] === kind ) { const o = queue.shift()[ 1 ]; n += o.geometry.attributes.position.count; group.push( o ); }
				group.forEach( ( o ) => o.layers.set( WARM ) );
				if ( pixel ) { hidden(); await nextFrame(); } else await underPicture( renderer, scene, camera, hidden );
				group.forEach( ( o ) => { o.layers.mask = 0; } );

			}

		} finally { pixel?.dispose(); parts.forEach( ( o, i ) => { [ o.layers.mask, o.frustumCulled ] = saved[ i ]; } ); }

	} ) );

}

// Takes an object out and frees its memory. keep: textures or geometries another object still uses.
export function release( object, { keep = new Set() } = {} ) {

	object.removeFromParent();
	object.traverse( ( o ) => {

		if ( ! isDrawn( o ) ) return;
		if ( ! keep.has( o.geometry ) ) o.geometry.dispose();
		if ( o.isSkinnedMesh ) o.skeleton.dispose(); if ( o.isInstancedMesh ) o.dispose();
		for ( const m of materialsOf( o ) ) {

			for ( const t of texturesOf( m ) ) if ( ! keep.has( t ) ) { t.dispose(); t.source.data?.close?.(); } // dispose() alone leaves the decoded picture in memory
			m.dispose();

		}

	} );

}
