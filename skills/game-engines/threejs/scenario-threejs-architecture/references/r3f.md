# React Three Fiber

[assets/react/](../assets/react/) holds two ways to use the same project in React. Both draw the
same picture as the plain page: 0 pixels apart in most runs, once 1 or 2 of 921,600. Copy its
contents over the skeleton, then:

```bash
npm install react@19.3.1 react-dom@19.3.1 @react-three/fiber@9.8.2 @react-three/drei@10.7.9
npm install -D @vitejs/plugin-react@6.4.0
npx vite build -c vite.react.config.js                 # dist-react/, add --mode webgpu or --mode single
```

## Take it or not

| Situation                                                                     | Take                                                                                           |
| ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| The site is React, the 3D is one closed scene                                 | `WorldBox.jsx`: a `<div>`, one `useEffect`, the plain project inside. 30 lines, no new library |
| The 3D and the interface share state: configurator, editor, dashboard with 3D | `WorldCanvas.jsx`: React Three Fiber over the same systems                                     |
| Many objects that come and go with data, made by people who write React       | React Three Fiber, objects as components                                                       |
| One scene, a file to send, a film, a game loop                                | Plain three.js                                                                                 |

Cost here: about 540 KB more code, 160 KB after gzip. On `WebGPURenderer`, React Three Fiber also
carries `WebGLRenderer`: 2.0 MB of code in all.

## Versions that go together

| Package                     | Version | Note                                                                                                         |
| --------------------------- | ------- | ------------------------------------------------------------------------------------------------------------ |
| three                       | 0.188.0 |                                                                                                              |
| react, react-dom            | 19.3.1  | Fiber 9.8.2 asks for `>=19 <19.4`                                                                            |
| @react-three/fiber          | 9.8.2   | 10 is in beta: not for a delivery                                                                            |
| @react-three/drei           | 10.7.9  |                                                                                                              |
| @react-three/postprocessing | 3.2.4   | WebGL only. With `postprocessing` 6.39.7 or later: older ones refuse three 0.188 and npm stops with ERESOLVE |
| @types/three                | 0.188.0 | For TypeScript: see [skeleton.md](skeleton.md)                                                               |

`drei` brings a second three.js, 0.170, on the disk through `stats-gl`. It reaches the bundle only
with `StatsGl`. Keep `resolve.dedupe: ['three']`.

## What changes when a plain scene moves in

| `<Canvas>`                                                                                                    | Plain project         | Do                                                                                       |
| ------------------------------------------------------------------------------------------------------------- | --------------------- | ---------------------------------------------------------------------------------------- |
| ACES tone mapping                                                                                             | Neutral here          | Set `gl.toneMapping` in `onCreated`. This is the usual reason for "React made it grayer" |
| Shadows off, or one of its own types                                                                          | `PCFShadowMap`        | `shadows={{ type: PCFShadowMap }}`                                                       |
| Follows the pixel ratio only if `dpr` is a range                                                              | Checked in each frame | `dpr={[1, 2]}`. A fixed number never follows the screen                                  |
| Draws when out of view                                                                                        | Stops                 | `frameloop={seen ? 'demand' : 'never'}` with an `IntersectionObserver`                   |
| Nothing after a lost WebGPU device                                                                            | New stage             | `renderer.onDeviceLost` changes the `key` of `<Canvas>`. Camera kept in a ref            |
| `gl` as a factory or as settings (`{ antialias: true }`): Fiber disposes. `gl` as a renderer you made: you do | `dropRenderer()`      | Use the factory, with `await renderer.init()` for WebGPU                                 |

A `WebGLRenderer` that you made and passed as `gl` cannot be used twice: when the canvas unmounts,
Fiber takes its context away.

## Rules that keep it fast

Cost of script per frame, 300 moving lanterns in a full scene, best of five:

| How they move                           | WebGL  | WebGPU   |
| --------------------------------------- | ------ | -------- |
| One `InstancedMesh`                     | 0.7 ms | 1.0 ms   |
| One system, one `useFrame`              | 1.1    | 2.0      |
| One `useFrame` per object, through refs | 1.1    | 2.2      |
| `setState` in each frame                | 1.3    | 2.4      |
| New material in each render             | 4.2    | **18.2** |
| New geometry in each frame              | 5.3    | 9.7      |

1. **Never create a GPU object during a render or a frame.** This is what hurts, far more than React
   itself. Materials and geometries go in a module, a `useMemo`, or a system.
2. **Motion goes through refs or systems, never through state.** The gain in a delivery is small,
   under half a millisecond here. The reason is what listens to that state: panels, history, saved
   documents. Write to the store when the drag ends.
3. **One conductor for things that depend on each other.** Several `useFrame` run in the order of
   mounting, a child before its parent, when their priority is equal. The second argument changes
   it: a negative one runs earlier, a positive one runs later and stops the automatic drawing, so
   you call `gl.render()` yourself. `WorldCanvas.jsx` has one `useFrame`, and it runs the list of
   systems.
4. **Draw on demand** when the scene can be still. Three lines: change the object, call
   `invalidate()`, stop asking when nothing moves. At rest: 0 frames. 50 calls in one tick: 1 frame.
   No React render.
5. **Handlers only where there is something to press.** `onPointerMove` on a group makes the ray
   test everything under it.
6. **Delta, clamped.** After a pause the first `delta` is large: `Math.min(delta, 0.1)`.

## Suspense, StrictMode, disposal

- `useLoader` and `useGLTF` suspend. Put `<Suspense>` inside `<Canvas>`, around what loads, with a
  light fallback. Outside, the whole canvas waits.
- Their result is a cache for the whole page, and Fiber never disposes a `<primitive>`.
  `dispose={null}` changes nothing on it. Two mistakes remain, the same on both renderers:
  - **White on the second route:** your cleanup called `source.data.close()` on its pictures. Plain
    `dispose()` is safe, `close()` is not. Leave a cached file alone, or forget it in the same
    cleanup with `useLoader.clear(GLTFLoader, url)`.
  - **Gone from the first of two views:** one object has one parent, so the second mount takes it.
    Use `scene.clone()` for each view, and `SkeletonUtils.clone()` for a skinned model.
- One `KTX2Loader` per page: make it in its own file and pass the instance to `useLoader`. The class
  makes a second decoder.
- StrictMode runs component bodies and effects twice in development, and calls the renderer factory
  once. A second canvas has another cause.
- Create in an effect, release in its cleanup. Then StrictMode tests your `dispose()` at each mount,
  for free. `System` in `WorldCanvas.jsx` does this.
- What `useMemo` creates, nobody releases: `useEffect(() => () => texture.dispose(), [texture])`.
- Loading failed: keep the error in state and throw it during render. An error thrown in a promise
  never reaches an error boundary.

## drei: what to take

| Good                                                                                                                                         | With care                                                               |
| -------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| `OrbitControls`, `CameraControls`, `Bounds`, `PerformanceMonitor`, `Instances` up to a few hundred, `Html` for a few labels, `useAnimations` | `View` and `MeshTransmissionMaterial` on WebGPU: GLSL inside `[verify]` |

These load from public servers unless told otherwise. They fail offline, behind a content policy,
and one day for everybody:

| Part                                            | Loads                           | Give it instead                                              |
| ----------------------------------------------- | ------------------------------- | ------------------------------------------------------------ |
| `useGLTF`                                       | Draco decoder                   | `useLoader(GLTFLoader, url, (l) => l.setDRACOLoader(draco))` |
| `useKTX2`                                       | KTX2 decoder                    | One `KTX2Loader` of three.js                                 |
| `Environment preset="..."`                      | The HDR                         | `files` with your own                                        |
| `Text`                                          | A default font, fallback glyphs | `font` with your own file                                    |
| `Cloud`, `useMatcapTexture`, `useNormalTexture` | Pictures                        | Your own                                                     |

Search the build for `gstatic`, `jsdelivr` and `githack` before a delivery, then run
`tj.mjs offline`.

## Hot reload

Components keep the camera and the canvas. Four rules:

1. A file with components exports only components. Constants, loaders and stores live in other
   files.
2. An edit in `onCreated` or `gl` does nothing until the page is loaded again.
3. A store in an edited file starts again. Keep it: `import.meta.hot?.data.store ?? create(...)`.
4. The systems of the skeleton are plain files: an edit of `waves.js` rebuilds the scene and keeps
   camera, sliders and clock. Eleven saves and one typing error gave one renderer, no page load.

## Next.js and other sites rendered on a server

The server runs the module of a component before any browser exists, even with `'use client'`. A
scene has nothing to do there. Two mistakes, both seen in a build with Next.js 16.5:

| Error in the build                | Cause                                                       |
| --------------------------------- | ----------------------------------------------------------- |
| `document is not defined`         | A renderer, a texture or a canvas made at the top of a file |
| `createContext is not a function` | `<Canvas>` imported by a server component                   |

**A closed scene.** Build the component (`vite build --mode embed`), copy `dist-embed/` to
`public/wave-box/`, and let the browser load it. The site's bundler never sees three.js.

```jsx
'use client';
import { useEffect, useRef, useState } from 'react';

export function WaveBox({ changes }) {
  const host = useRef(null), [failed, setFailed] = useState(null);
  useEffect(() => {
    const stop = new AbortController(), element = host.current;
    let box;
    const address = '/wave-box/index.js'; // in a variable: the bundler must leave it alone
    import(/* webpackIgnore: true */ /* turbopackIgnore: true */ address)
      .then(({ show }) => (stop.signal.aborted ? null : show(element, changes, { signal: stop.signal })))
      .then((made) => { box = made; }, (error) => { if (!stop.signal.aborted) setFailed(error); });
    return () => { stop.abort(); box?.dispose(); };
  }, []);
  if (failed) throw failed; // to the nearest error boundary
  return <div ref={host} style={{ position: 'relative', height: 600 }} />;
}
```

**React Three Fiber.** Keep `<Canvas>` and everything that imports three.js in one file, and load
that file later. `ssr: false` is allowed only in a client component, so this small file is needed:

```jsx
'use client';
import dynamic from 'next/dynamic';

export const SceneLater = dynamic(() => import('./Scene.jsx'), { ssr: false, loading: () => <img src="/poster.jpg" alt="" /> });
```

- Script that arrives with the page, before compression: 453 KB this way, 1,406 KB when `Scene.jsx`
  is imported directly. A direct import works, and every visitor to that route waits for it.
- Give `loading` a still of the first view, at the size of the canvas: the page has a picture before
  the script.
- `import.meta.glob` and the `#renderer` alias belong to Vite. Do not paste the source of the
  skeleton in a Next.js project: ship its build.
- _Gate:_ three visits through the site's links, then one you leave at once. Renderers made equal
  renderers disposed, and no canvas stays.
