// asset_sw.js: service worker. Second visit without a network, and no second download of a model. Serve it from the root of the site.
//   if ( 'serviceWorker' in navigator ) navigator.serviceWorker.register( '/asset_sw.js' );
// Models and textures: from the cache first, so their names must change with their content (horse.3f2a91.glb).
// Page and scripts: from the network first, from the cache when there is none.
// PUBLIC, to fill in: what every visitor receives identically, relative to this worker's folder. A name that ends with / covers what is under it.
// Nothing else is kept or served from here, so what depends on an account never reaches the next person. './' is the whole site: only when it has no accounts.
// Another domain goes in with its address, 'https://cdn.example.com/models/'. It must answer with Access-Control-Allow-Origin.
const PUBLIC = [ 'index.html', 'assets.json', 'assets/', 'models/', 'textures/' ], FIXED = /\.(glb|gltf|bin|ktx2|webp|avif|jpg|png|hdr|exr|wasm|woff2)$/;
// All workers of a domain share one list of caches: this one touches the names that start with MINE. A new number throws the old files away.
const HOME = self.registration.scope, MINE = `assets ${ HOME } `, CACHE = MINE + '1', OPEN = PUBLIC.map( ( p ) => new URL( p, HOME ).href );
const isPublic = ( { origin, pathname } ) => { const at = origin + pathname === HOME ? HOME + 'index.html' : origin + pathname; return OPEN.some( ( p ) => at === p || ( p.endsWith( '/' ) && at.startsWith( p ) ) ); };
const isPersonal = ( r ) => /\b(private|no-store)\b/i.test( r.headers.get( 'cache-control' ) || '' ); // the Cache API does not read this header

self.addEventListener( 'install', () => self.skipWaiting() );
self.addEventListener( 'activate', ( e ) => e.waitUntil( ( async () => { for ( const k of await caches.keys() ) if ( k.startsWith( MINE ) && k !== CACHE ) await caches.delete( k ); await self.clients.claim(); } )() ) );
self.addEventListener( 'fetch', ( e ) => {

	const url = new URL( e.request.url ); if ( e.request.method !== 'GET' || ! isPublic( url ) || e.request.headers.has( 'range' ) || e.request.headers.has( 'authorization' ) ) return;
	e.respondWith( ( async () => {

		const cache = await caches.open( CACHE ), old = await cache.match( e.request ); if ( old && FIXED.test( url.pathname ) ) return old;
		// A host that answers a missing model with its own page and status 200: kept under the model's name, that page would be served for good.
		try { const r = await fetch( e.request ), page = FIXED.test( url.pathname ) && ( r.headers.get( 'content-type' ) || '' ).startsWith( 'text/html' ); if ( r.status === 200 && ! page && ! isPersonal( r ) ) e.waitUntil( cache.put( e.request, r.clone() ).catch( () => {} ) ); return r; } catch ( x ) { if ( old ) return old; throw x; }

	} )() );

} );
