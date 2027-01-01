# Loading: light tier, full model, errors, offline, release

Three files to copy into the project: `scripts/asset_loader.js`, `scripts/crossfade.js`,
`scripts/asset_sw.js`. The first two run with `WebGLRenderer` and `WebGPURenderer`, fallback
included.

## The page

```js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { createAssets, prepare, release } from './asset_loader.js';
import { dither } from './crossfade.js';

// tj.mjs holds the page's time until it is ready: a fade on the usual clock would never end there.
const clock = () => window.__TJ?.now?.() ?? performance.now();

export async function show( { renderer, scene, camera, light: LIGHT, full: FULL, manifest, bar, say, retry, eachFrame } ) {

	// One loader of each kind for the page: each one starts its own workers. Their own manager lets asset_loader.js cancel a decoder that stalls.
	const decoders = new THREE.LoadingManager(), draco = new DRACOLoader( decoders );
	const ktx2 = new KTX2Loader( decoders ).setWorkerLimit( 2 ).detectSupport( renderer );
	const loader = new GLTFLoader().setMeshoptDecoder( MeshoptDecoder ).setDRACOLoader( draco ).setKTX2Loader( ktx2 );
	const assets = createAssets( { loader, files: manifest.files, onProgress: ( p ) => { bar.value = p.ratio; } } );

	// 1. The light tier alone, its shaders linked, then the first picture. Both files are named first: the bar never goes back.
	assets.expect( [ LIGHT, FULL ] );
	const light = ( await assets.load( LIGHT ) ).scene, leaves = dither( light, 'out' );
	scene.add( light );
	await renderer.compileAsync( scene, camera );
	let turn = null;
	renderer.setAnimationLoop( ( now ) => { turn?.(); eachFrame( now ); renderer.render( scene, camera ); } );
	requestAnimationFrame( () => performance.mark( 'first-picture' ) );

	// 2. The full model, made ready while nothing of it is visible.
	async function detail() {

		retry.hidden = true; ktx2.init().catch( () => {} ); // the decoder comes with the file, not after it
		try {

			const full = ( await assets.load( FULL, { priority: 'low' } ) ).scene, comes = dither( full, 'in' );
			await prepare( renderer, full, camera, scene );
			comes.clean(); await prepare( renderer, full, camera, scene ); comes.veil(); // the final shaders too

			// 3. For half a second both are drawn, each on the pixels the other leaves free.
			await new Promise( ( done ) => {

				const start = clock(); scene.add( full );
				turn = () => {

					const k = Math.min( 1, ( clock() - start ) / 500 ); leaves.value = comes.value = k;
					if ( k === 1 ) { turn = null; comes.clean( true ); release( light ); done(); }

				};

			} );
			performance.mark( 'complete' );

		} catch ( e ) { console.warn( e.message ); say( 'The light version stays: the detail did not arrive.' ); retry.hidden = false; }

	}
	retry.onclick = detail; await detail();
	return { assets, ktx2, draco };

}
```

The Draco decoder is asked for only by a file that uses it. Without `setDRACOLoader()`, such a file
fails with "No DRACOLoader instance provided".

With `WebGPURenderer`: `await renderer.init()` first, import `three/webgpu`, and pass `{ TSL }` as
third argument of `dither` with `import * as TSL from 'three/tsl'`.

Conditions for a swap nobody sees:

- Both files come from the same repaired source: same size, place, pivot and colors.
- Same material settings on both. A tint or patch made in code goes on both.
- Shadows on for both. The light tier casts shadows until it leaves.
- Any pose or animation runs on both during the half second.

On the test page, a direct swap changed 11.2% of the pixels in one frame. The crossfade changed at
most 0.37% per frame.

### React Three Fiber

`useGLTF` and `Suspense` load, then mount the whole model in one frame: the freeze stays. Keep the
two tiers outside React's tree, in one group:

```jsx
import { useEffect, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { prepare, release } from './asset_loader.js';
import { dither } from './crossfade.js';

const clock = () => window.__TJ?.now?.() ?? performance.now();

// assets: one createAssets() for the application, made once outside the components.
export function TwoTiers( { assets, light, full, onError, onReady, ...place } ) {

	const group = useRef(), turn = useRef( null ), { gl, camera, scene, invalidate } = useThree();
	useFrame( () => { if ( turn.current ) { turn.current(); invalidate(); } } ); // invalidate: for a canvas that draws on demand
	useEffect( () => {

		let gone = false; const mine = new Set(), take = async ( url, options ) => { const o = ( await assets.load( url, options ) ).scene; if ( gone ) release( o ); else mine.add( o ); return o; };
		( async () => {

			const low = await take( light ); if ( gone ) return;
			const leaves = dither( low, 'out' ); group.current.add( low ); invalidate();
			const high = await take( full, { priority: 'low' } ); if ( gone ) return;
			const comes = dither( high, 'in' );
			// Prepared at the scene's root, then moved into the group: light and shaders are the same.
			await prepare( gl, high, camera, scene ); comes.clean(); await prepare( gl, high, camera, scene ); comes.veil();
			if ( gone ) return release( high );
			const start = clock(); group.current.add( high );
			turn.current = () => {

				const k = Math.min( 1, ( clock() - start ) / 500 ); leaves.value = comes.value = k;
				if ( k === 1 ) { turn.current = null; comes.clean( true ); release( low ); mine.delete( low ); onReady?.(); }

			};
			invalidate();

		} )().catch( ( e ) => { if ( ! gone ) onError?.( e ); } );
		return () => { gone = true; turn.current = null; mine.forEach( ( o ) => release( o ) ); };

	}, [ assets, light, full, gl, camera, scene ] );
	return <group ref={ group } { ...place } />;

}
```

**Pages that draw on demand.** Nothing moves unless a frame is asked for: when the light tier
arrives, at each step of the fade, and once after it. The component does it with `invalidate()`,
which costs nothing in a canvas that always draws. In a plain page, call your own draw function at
the same three places.

React's strict mode mounts twice in development: the cleanup frees the first pair. Checked with six
mounts, then five unmounts in the middle of a load: memory came back each time.

## What `prepare()` does, and why three steps

| Step                               | Call                                                                                           | Without it                                                                                                                                                                                                          |
| ---------------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Shaders                            | `compileAsync( object, camera, scene )`                                                        | The link blocks the first frame. Pass `scene`, or lights and environment are missing from the key. It skips hidden parts, shadow materials and effects: `warmUp()` of `scenario-threejs-performance` draws them too |
| Textures                           | `initTexture()`, one per frame                                                                 | A 2048 color map blocks about 30 ms on an M5 Max. As KTX2: under 1 ms                                                                                                                                               |
| Geometry, first use of each shader | One hidden draw in one pixel, just before the page's own picture, one shader variant per frame | The upload and the driver's last work land in the first visible frame                                                                                                                                               |

The object must be out of the scene, with its final materials, place and size. For a composer, pass
its render target: a program built for the canvas is built again for a target.

**The order inside the frame matters.** `render()` clears the whole canvas, even with a viewport of
one pixel. A hidden draw made after the page's picture is what the visitor sees: a blank frame for
each shader variant. On `WebGPURenderer` with tone mapping or sRGB output, only that pixel shows;
without them, the whole canvas goes. So `prepare()` waits for the page's next `renderer.render()`
and draws just before it. On a page that draws on demand it waits 100 ms, then draws the page's
picture itself. Checked by reading every pixel of every frame. `WebGLRenderer` and the fallback:
none changed. WebGPU: on rare frames a few pixels move by a few levels, as they do on the same page
at rest.

Between those draws the object is out of the scene. Its lines, points and lights never show early. A
light in the file still makes every lit material compile again at the swap: take it out with
`glb_fix.mjs --lights`.

Where it matters: `WebGLRenderer`. The swap of a 60,000 triangle model with three KTX2 maps gave a
worst frame of 67 ms plain, 17 ms prepared. Those are medians of five alternating runs. With WebP
maps the prepared swap still showed a frame of 33 ms or more in six runs of ten. `WebGPURenderer`
took the same model without a slow frame in both cases, so there it is insurance, not a cure.

Two traps when you time a load. Chrome's processor slowdown skips workers, so Draco and Basis look
four times cheaper than on a phone. And macOS keeps compiled shaders: a second run is not a first
visit.

This streams a model into a running scene. For a whole page behind a loading screen, use `warmUp()`
in `scenario-threejs-performance`.

## Errors that stay silent

| What happens                                                  | What three.js does                                                        | What `asset_loader.js` does                                                                                                               |
| ------------------------------------------------------------- | ------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| The KTX2 decoder cannot be fetched, or one image is broken    | `GLTFLoader` returns the model, white, with one console line              | Checks every texture, and fails the load                                                                                                  |
| The same, then a second try                                   | `KTX2Loader` and `DRACOLoader` keep the failed promise: every retry fails | Clears it, asks again                                                                                                                     |
| A decoder stalls, no error                                    | Waits forever, with the model already there                               | Cancels it 30 s after the model came, asks again. Give the decoders their own `LoadingManager`, as above                                  |
| The host answers a missing file with its own page, status 200 | JSON error far from the cause                                             | Sees `text/html`, stops, says so                                                                                                          |
| The connection stalls, no error                               | Waits forever                                                             | Stops after 15 s without a byte, asks again                                                                                               |
| Server busy, 5xx, 408, 429, short file                        | One failure is final                                                      | Four more tries, 0.4 s then double, or the server's `Retry-After` when it is longer. Over 30 s: stops, says so, and the button takes over |
| Offline during the download                                   | Fails                                                                     | Waits for `online`, starts again                                                                                                          |
| 404                                                           | Fails                                                                     | Fails at once: the light tier stays, with a retry button                                                                                  |
| Compressed answer                                             | `onProgress` has no usable total                                          | Counts against the sizes of the manifest                                                                                                  |
| A file the manifest does not list                             |                                                                           | Warns once: the bar jumps to full, and a truncated file is not detected. A base path in front is fine                                     |

Each row was provoked in a test. The page ended complete, or with its light tier and the button.

## Offline and second visit

`asset_sw.js` at the root of the site serves models and textures from its cache first, page and
scripts from the network first. File names must change with their content: `horse.3f2a91.glb`. On
the test page the second visit asked for no model, and a third one with no network at all was
complete. When the number in `CACHE` changes, old files go. A web page that arrives under the name
of a model is never kept.

**Fill in `PUBLIC` first.** The worker keeps only what that list names: `index.html`, `assets.json`,
and the folders `assets/`, `models/` and `textures/` at the start. List what every visitor receives
identically. A cache belongs to the browser, not to the person: a page or a model that depends on an
account would reach the next one who signs in. An answer marked `private` or `no-store` is never
kept. Then load twice, cut the network and reload: what is missing is not in the list.

Without a service worker, hashed names and one year of
`Cache-Control: public, max-age=31536000, immutable` give the second visit, not the offline one.

## Host

| Point                   | Do                                                                                                                                                                                                 |
| ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Types                   | `model/gltf-binary`, `image/ktx2`, `application/wasm`                                                                                                                                              |
| Brotli or gzip          | On `.glb` without inner images, `.gltf`, `.wasm`, `.js`. It gains almost nothing on a GLB full of textures                                                                                         |
| CDN                     | Many do not know `.glb`, `.ktx2`, `.hdr`: neither cached nor compressed until a rule says so                                                                                                       |
| Decoders                | From your own site. Since r185 the loaders find them next to three.js, and Vite emits them                                                                                                         |
| Files on another domain | It must answer with `Access-Control-Allow-Origin`. Without it the page says "Failed to fetch", and the loader tries five times. For the offline copy, add its address to `PUBLIC` in `asset_sw.js` |
| Check                   | `curl -sI -H "Accept-Encoding: br" URL`: type, `content-encoding`, `cache-control`                                                                                                                 |

## Environments

The panorama a visitor sees and the light it gives are two needs. For light alone, 512 or 1,024
pixels wide is enough: reflections on rough things are blurred anyway.

With `WebGLRenderer`, `scene.environment = file` converts the file and keeps the source on the
graphics card for nothing. Convert by hand:

```js
export function lightFrom( renderer, scene, panorama ) {

	const pmrem = new THREE.PMREMGenerator( renderer );
	scene.environment = pmrem.fromEquirectangular( panorama ).texture; pmrem.dispose();
	panorama.dispose(); panorama.source.data.close?.();

}
```

Run it again after a lost context. On the test page, a 4096 x 2048 WebP panorama as light: 302 MB of
textures in the page the usual way, 195 converted by hand. An HDR file of the same size, measured
for the performance skill: 176 MB against 64. The visible background has the same problem and its
own cure: block B in `hidden-costs.md` of `scenario-threejs-performance`.

`GroundedSkybox` puts the panorama's ground under the object. Its radius is the real distance of the
nearest upright thing in the picture. Too large, and tents and trees smear over the floor. Too
small, and the floor curves up close by, and the camera can leave the sphere.

A shadow map of 4,096 takes 128 MB with `WebGLRenderer`, half of it in a color buffer. 2,048 with a
tighter shadow camera looked the same here and gave back 96.

## One picture, many objects

The same file loaded by eight `TextureLoader` calls is uploaded eight times, even with
`THREE.Cache.enabled`. Load it once, then `texture.clone()` when repeat or offset must differ. On
`WebGLRenderer`, clones with the same wrap, filters and color space share the upload.

`WebGPURenderer` uploads each clone again. There, keep one texture and move the repeat into the
node: `material.colorNode = texture( map, uv().mul( repeat ).add( offset ) )`.

The same for models: `scene.clone()` for a static one, `SkeletonUtils.clone()` for a skinned one.
Copies share geometry and textures, so free them with the last copy.

## Several looks in one file

A product file often carries its colorways (`KHR_materials_variants`). `GLTFLoader` shows the first
and says nothing. The rest is in `userData`:

```js
export function variantsOf( gltf ) {

	const KEY = 'KHR_materials_variants', names = ( gltf.userData.gltfExtensions?.[ KEY ]?.variants || [] ).map( ( v ) => v.name ), parts = [];
	gltf.scene.traverse( ( o ) => { const e = o.userData.gltfExtensions?.[ KEY ]; if ( e ) parts.push( { o, first: o.material, list: e.mappings } ); } );
	return { names, async wear( name ) {

		const i = names.indexOf( name ); if ( i < 0 ) throw new Error( `no look "${ name }" among ${ names.join( ', ' ) }` );
		const next = await Promise.all( parts.map( ( { list } ) => { const m = list.find( ( x ) => x.variants.includes( i ) ); return m && gltf.parser.getDependency( 'material', m.material ); } ) );
		parts.forEach( ( { o, first }, k ) => { o.material = next[ k ] || first; if ( next[ k ] ) gltf.parser.assignFinalMaterial( o ); } ); // all parts in one frame

	} };

}
```

- Call it on the loaded file, before `dither()` changes materials, and call `wear()` after the
  crossfade.
- The first use of a look uploads its maps. Call `renderer.initTexture()` on each one first.
- `glb_fix.mjs`, `glb_reduce.mjs` and `meshopt` keep the looks. `glb_low.mjs` keeps the first alone:
  make one light tier for each look a visitor can land on.
- `release()` frees what the parts wear at that moment. Free the other looks too.

## Release

`scene.remove( model )` frees nothing. `release( object, { keep } )` removes it, disposes geometry,
skeleton, materials and textures, and closes each decoded picture, which `dispose()` leaves in
memory. `keep` is a `Set` of textures or geometries another object still uses.

Proof: load, show and free the model five times. Read `renderer.info.memory` after each. The horse
page stayed at 17 textures and 28 geometries.
