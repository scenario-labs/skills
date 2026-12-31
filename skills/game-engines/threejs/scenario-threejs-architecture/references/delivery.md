# Delivery: site, component, one offline file

One source, one config, several outputs. `vite.config.js` of the skeleton reads the words in
`--mode`: `single`, `embed`, `webgpu`, `panel`, joined by a dash.

## Which one

| The reader                                           | Delivery                                                                  | Command                    |
| ---------------------------------------------------- | ------------------------------------------------------------------------- | -------------------------- |
| Opens a link                                         | Static site: `dist/` on any static host                                   | `vite build`               |
| Has a site already                                   | Component: `dist-embed/`, one module and its files                        | `vite build --mode embed`  |
| Gets it by mail or USB stick, or works behind a wall | One HTML file: `dist-single/index.html`                                   | `vite build --mode single` |
| Uses React                                           | The same component in a `useEffect`: `WorldBox.jsx` in [r3f.md](r3f.md)   | their build                |
| Uses Next.js, or renders its pages on a server       | The component, loaded by the browser only: [r3f.md](r3f.md), last section | `vite build --mode embed`  |

## Static site

- `base: './'` makes every address relative, so the folder works at any depth.
- Never `public/` for decoders. In r188, `DRACOLoader` and `KTX2Loader` name their files with
  `new URL(..., import.meta.url)` and the bundler follows them. Call
  `setDecoderPath(DRACO_GLTF_CONFIG)` and no `setTranscoderPath`.
- Files in `assets/` carry a hash in their name: cache them for a year. `index.html`: no cache.
- Check that the host sends `application/wasm` for `.wasm`, and compresses `.js`, `.wasm`, `.hdr`.
  Draco and KTX2 files are already compressed.

## Component in another site

```js
import { show } from './wave-box/index.js';
const box = await show(document.querySelector('#box'), { wind: 2, light: { key: 20 } }, { signal });
box.params.wind = 3; box.changed();
await box.dispose();
```

- `show()` changes the values you name and keeps the rest of each group. An unknown name rejects.
- A site in TypeScript refuses a module without types (TS7016). Put this `index.d.ts` beside
  `index.js`:

```ts
export interface Box { params: Record<string, any>; changed(): void; dispose(): Promise<void> }
export function show(host: HTMLElement, changes?: Record<string, unknown>, options?: { signal?: AbortSignal }): Promise<Box>;
```

- The host element needs a size and `position: relative`. The stage follows it with a
  `ResizeObserver`, never the window.
- All HTML and style of the component live inside the host element. No `document.body`, no id that
  the site could also use, no style on `canvas` in general.
- `signal` matters: a visitor leaves the route while files are loading. An aborted `show()` rejects
  with `AbortError` and leaves nothing behind. Without it, a scene starts in an element that is
  gone.
- Out of view, it draws nothing: an `IntersectionObserver` in the stage.
- Vite keeps the exports of an entry only with `preserveEntrySignatures: 'strict'`. Without it the
  module is empty and the build says nothing.
- If the site has its own three.js, do not share it. Two copies in two modules live side by side as
  long as no object crosses.

## One offline HTML file

Everything can go inside: Draco models, KTX2 textures, both decoders, the environment, fonts. The
common advice "KTX2 needs external files" is wrong with a bundler.

1. Import every file from the code. `import.meta.glob(..., { query: '?url' })` in `files.js` does
   it. Nothing in `public/`, no link, no address written by hand: the build cannot see those.
2. Build with `--mode single` and read the exit code. A failed build can leave an older file that
   looks right.
3. Open the file as its reader will: from the disk, with the network cut, from a folder with a space
   and an accent in its name.

```bash
node "$E/scripts/tj.mjs" offline dist-single/index.html --absent "lil-gui" --out out/offline
node "$W/scripts/same_picture.mjs" check dist/index.html "file:///full/path/dist-single/index.html" --cameras cameras.json --at 0,3 --out out/single
```

The first says whether anything was refused. The second says whether it is the same picture. A
missing environment causes no refused request: only the second sees it.

Two settings do the work:

- `slimDraco`, a small plugin in the config. `DRACOLoader` names two sets of decoders, and inlining
  carries both: 1.42 MB for nothing. After a change of three.js version, check the size again: the
  plugin looks for a string that may have moved.
- `worker: { format: 'iife' }`. A module worker does not start from the disk.

### Size arithmetic

A file inside HTML is base64: 4 bytes for 3. The rule is exact to a few kilobytes:

`one file = code + 1.333 x (models + textures + environment + fonts + decoders)`

| Part, in KB                 | Theater    | Wave Box  |
| --------------------------- | ---------- | --------- |
| Code, minified, WebGL       | 837        | 812       |
| Models, Draco               | 5,259      | 282       |
| Textures, KTX2              | 1,531      | 203       |
| Environment `.hdr`          | 438        | 112       |
| Font                        | 57         | 0         |
| Draco decoder, KTX2 decoder | 251, 585   | 251, 585  |
| **One file**                | **11,664** | **2,722** |
| The same after gzip         | 7,910      | 1,280     |

- `WebGPURenderer` adds about 280 KB of code. React with React Three Fiber adds about 540 KB.
- The two decoders weigh 1.1 MB once inlined. With one small model and few textures, plain GLB and
  WebP are smaller.
- **KTX2 or WebP?** WebP gives the smaller file, KTX2 the smaller memory. A 77-geometry scene gave
  5.3 MB against 7.7 on disk, but 186 MB against 99 on the graphics card. Mail attachment: WebP.
  Phone: KTX2.
- Many mail systems stop at 20 to 25 MB, counted after one more base64 step. Aim under 12 MB, or
  send a `.zip`.

### What works from `file://`, Chrome

| Works                                         | Fails                                                       |
| --------------------------------------------- | ----------------------------------------------------------- |
| WebGL, WebGPU, WebAssembly                    | `fetch('./neighbor.json')`                                  |
| `fetch` and `import()` of `data:` and `blob:` | `import('./neighbor.js')`, and `<script type="module" src>` |
| Classic workers made from a `blob:`           | Module workers, workers from a file                         |
| `localStorage`, `IndexedDB`                   | `SharedArrayBuffer`                                         |
| `history.replaceState` with a hash            | `history.pushState` with a path                             |
| `<img>` of a neighbor file, to look at        | Reading its pixels: no texture from it                      |

So a file next to the page is not an answer. Everything goes inside. Safari and Firefox were not
tested: ask the reader which browser, and try it there.

### Behind a strict content policy

A company portal or a viewer may impose a policy. This one is the smallest that passed, on both
renderers:

```
default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval'; style-src 'unsafe-inline'; connect-src data: blob:; img-src data: blob:; font-src data:; worker-src blob:
```

| Removed                                       | What happens                                                             |
| --------------------------------------------- | ------------------------------------------------------------------------ |
| `'unsafe-eval'`, or only `'wasm-unsafe-eval'` | The KTX2 decoder cannot start. Page dead                                 |
| `worker-src blob:`                            | No decoder worker. Page dead                                             |
| `font-src data:`                              | The font is refused. The skeleton stops, other pages show a default font |

If `'unsafe-eval'` is refused, ship meshopt models and WebP pictures. A scene packed that way ran
with `script-src 'unsafe-inline' 'wasm-unsafe-eval'` and nothing else, because no KTX2 decoder is
needed. In `core/assets.js`, give `GLTFLoader` a `setMeshoptDecoder(MeshoptDecoder)` and load the
loose textures with `TextureLoader`.
