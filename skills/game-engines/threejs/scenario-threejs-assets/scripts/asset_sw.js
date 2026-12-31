// asset_sw.js: service worker. Second visit without a network, and no second download of a model. Serve it from the root of the site.
//   if ( 'serviceWorker' in navigator ) navigator.serviceWorker.register( '/asset_sw.js' );
// Models and textures: from the cache first, so their names must change with their content (horse.3f2a91.glb).
// Page and scripts: from the network first, from the cache when there is none.
// Files on another domain are left alone until that domain is in FROM. It must answer with Access-Control-Allow-Origin.
const CACHE = 'assets-1', FIXED = /\.(glb|gltf|bin|ktx2|webp|avif|jpg|png|hdr|exr|wasm|woff2)$/, FROM = [ location.origin ];

self.addEventListener( 'install', () => self.skipWaiting() );
self.addEventListener( 'activate', ( e ) => e.waitUntil( ( async () => { for ( const k of await caches.keys() ) if ( k !== CACHE ) await caches.delete( k ); await self.clients.claim(); } )() ) );
self.addEventListener( 'fetch', ( e ) => {

	const url = new URL( e.request.url ); if ( e.request.method !== 'GET' || ! FROM.includes( url.origin ) || e.request.headers.has( 'range' ) ) return;
	e.respondWith( ( async () => {

		const cache = await caches.open( CACHE ), old = await cache.match( e.request ); if ( old && FIXED.test( url.pathname ) ) return old;
		// A host that answers a missing model with its own page and status 200: kept under the model's name, that page would be served for good.
		try { const r = await fetch( e.request ), page = FIXED.test( url.pathname ) && ( r.headers.get( 'content-type' ) || '' ).startsWith( 'text/html' ); if ( r.status === 200 && ! page ) e.waitUntil( cache.put( e.request, r.clone() ).catch( () => {} ) ); return r; } catch ( x ) { if ( old ) return old; throw x; }

	} )() );

} );
