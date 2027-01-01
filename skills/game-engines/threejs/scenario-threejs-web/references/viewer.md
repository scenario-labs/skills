# Viewer, configurator, several views, change of page

Every block below ran in Chrome with three r188, except the two phone links of section 8. The two
modules also ran on `WebGPURenderer` with WebGPU and with its WebGL2 fallback. Copy
[../scripts/slot_views.js](../scripts/slot_views.js) and
[../scripts/scroll_stage.js](../scripts/scroll_stage.js) side by side into the project.

Contents: [1. Which canvas](#1-which-canvas) ·
[2. A shelf and a product page](#2-a-shelf-and-a-product-page-in-one-canvas) ·
[3. The viewer](#3-the-viewer) · [4. The configurator is a form](#4-the-configurator-is-a-form) ·
[5. Colors that stay true](#5-colors-that-stay-true) ·
[6. OrbitControls in a page](#6-orbitcontrols-in-a-page) ·
[7. Between two documents](#7-between-two-documents) ·
[8. In the visitor's room](#8-in-the-visitors-room)

## 1. Which canvas

| The page has                                 | Canvas                                                                                                                                    |
| -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| One subject that travels behind the text     | Fixed, `100lvh`, under `main`: `createScrollStage`                                                                                        |
| Pictures that must stay glued to their boxes | Absolute, 1.4 to 1.5 screens high, moved by whole pixels with the scroll: `createSlotViews`                                               |
| One viewer in one box                        | A canvas in the box, or the second row when the object must leave the box                                                                 |
| Twelve products on a page                    | Never twelve canvases. With 24 contexts, Chrome kept the last 16 and dropped the first 8. One canvas, or stills until the pointer arrives |

A fixed canvas is drawn a frame after the browser has moved the text. On a backdrop nobody sees it.
On a picture next to its caption everybody does.

## 2. A shelf and a product page in one canvas

The page: pictures in slots, real links, and a hidden product section.

```html
<!-- index.html -->
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Linnet, three woods</title>
<meta name="description" content="Linnet in walnut, in pear and in black ash."><link rel="icon" href="data:,"><link rel="stylesheet" href="./style.css">
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}</script>
</head>
<body>
<div class="wrap">
  <canvas id="views" aria-hidden="true"></canvas>
  <main>
    <section id="list">
      <h1>Three woods, one tune.</h1>
      <ul class="shelf">
        <li><a href="?box=walnut" data-box="walnut"><div class="slot" data-slot><img class="still" src="./stills/walnut.webp" width="700" height="700" alt="Linnet in walnut, lid closed."></div><h2>Walnut</h2></a></li>
        <li><a href="?box=pear" data-box="pear"><div class="slot" data-slot><img class="still" src="./stills/pear.webp" width="700" height="700" alt="Linnet in pear, a warm pink wood."></div><h2>Pear</h2></a></li>
        <li><a href="?box=ash" data-box="ash"><div class="slot" data-slot><img class="still" src="./stills/ash.webp" width="700" height="700" alt="Linnet in ash stained black."></div><h2>Black ash</h2></a></li>
      </ul>
    </section>
    <section id="one" hidden>
      <div class="slot" id="pad" data-slot></div>
      <div>
        <p><a href="?" data-box="">All three woods</a></p>
        <h2 id="name" tabindex="-1"></h2>
        <label>Turn it around <input type="range" id="turn" min="-180" max="180" value="-24"></label>
        <fieldset><legend>Lid</legend><label><input type="radio" name="lid" value="0" checked> Closed</label> <label><input type="radio" name="lid" value="1"> Open</label></fieldset>
        <p id="say" aria-live="polite"></p>
      </div>
    </section>
  </main>
</div>
<script type="module" src="./shelf.js"></script>
</body>
</html>
```

```css
/* style.css */
html { background: #cdd7da; color: #1f262a; font: 400 1.15rem/1.5 system-ui, sans-serif; color-scheme: light; }
body, h1, h2, ul { margin: 0; padding: 0; list-style: none; } h1, h2 { font-weight: 400; } a { color: inherit; }
.wrap { position: relative; overflow: clip; } main { position: relative; z-index: 1; }
#views { position: absolute; left: 0; top: 0; width: 100%; height: 140lvh; z-index: 0; pointer-events: none; opacity: 0; }
.live #views { opacity: 1; } .live .still { opacity: 0; }
.slot { position: relative; container-type: size; } .still { position: absolute; left: 50%; top: 50%; width: 160cqmin; height: 160cqmin; max-width: none; translate: -50% -50%; pointer-events: none; }
#list { padding: 14vh 5vw; min-height: 130vh; } .shelf { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 3vw; margin-top: 6vh; } .shelf .slot { aspect-ratio: 1; } .shelf a { text-decoration: none; }
#one:not([hidden]) { display: grid; grid-template-columns: 3fr 2fr; align-items: center; min-height: 100lvh; padding: 0 5vw; } #one .slot { height: 80lvh; }
fieldset { border: 0; padding: 0; margin: 1em 0; } input[type=range] { display: block; width: 20em; max-width: 100%; height: 44px; } label { min-height: 44px; }
@media (max-width: 760px) { .shelf { grid-template-columns: 1fr; gap: 4rem; } #one:not([hidden]) { display: block; padding: 0 0 2rem; } #one .slot { height: 52lvh; } #one > div:last-child { padding: 0 5vw; } }
```

The script: one scene, one object, and a key per picture. `prepare` sets what makes this view
different, just before it is drawn.

```js
// shelf.js
import * as THREE from 'three';
import { createSlotViews, turntable } from './slot_views.js';
import { aim, ease } from './scroll_stage.js';
import { createSubject } from './subject.js'; // yours: { scene, pose({ lid }), setWood(id) }

const $ = (q) => document.querySelector(q), REST = { az: -24, el: 47, dist: .95, at: [-.008, .024, 0], fov: 11.6, lid: 0 };
const renderer = new THREE.WebGLRenderer({ canvas: $('#views'), antialias: true, alpha: true }), camera = new THREE.PerspectiveCamera(20, 1, .02, 10);
renderer.toneMapping = THREE.NeutralToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.autoUpdate = false; // or every view draws the shadows again
const { scene, pose, setWood } = await createSubject(renderer); await renderer.compileAsync(scene, camera);

const NAMES = { walnut: 'Walnut', pear: 'Pear', ash: 'Black ash' }, views = Object.keys(NAMES).map((id) => ({ id, slot: null, key: { ...REST } }));
const query = () => { const id = new URLSearchParams(location.search).get('box'); return Object.hasOwn(NAMES, id) ? id : null; }; // an address is input: check it
let open = query(), lid = 0, lidTo = 0, posed = null;
function prepare(view, key) { setWood(view.id); if (posed !== key.lid) { posed = key.lid; pose({ lid: ease(key.lid) }); renderer.shadowMap.needsUpdate = true; } }

function show(id) { // the page itself: what a page change does without any picture
  open = id; $('#list').hidden = !!id; $('#one').hidden = !id; $('#pad .still')?.remove(); if (id) $('#pad').prepend($(`a[data-box=${id}] img`).cloneNode()); $('#name').textContent = NAMES[id] || ''; document.title = id ? `Linnet in ${NAMES[id].toLowerCase()}` : 'Linnet, three woods';
  for (const v of views) { v.slot = id ? (v.id === id ? $('#pad') : null) : $(`a[data-box=${v.id}] [data-slot]`); v.key = { ...REST }; }
}
show(open);
const stage = createSlotViews({ renderer, camera, views, prepare, render: () => renderer.render(scene, camera) }), current = () => views.find((v) => v.id === open);

const table = turntable({ pad: $('#pad'), range: $('#turn'), el: REST.el, onTurn(az, el) { const v = current(); if (v) { v.key = { ...v.key, az, el }; stage.invalidate(); } } });
document.querySelectorAll('[name=lid]').forEach((r) => r.addEventListener('change', () => { lidTo = +r.value; $('#say').textContent = lidTo ? 'The lid is open.' : 'The lid is closed.'; stage.invalidate(); }));
stage.busy = (dt) => { // true while something moves by itself
  if (lid === lidTo) return false; const step = matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : dt / .9;
  lid = lidTo > lid ? Math.min(lidTo, lid + step) : Math.max(lidTo, lid - step); const v = current(); if (v) v.key = { ...v.key, lid, at: [-.008, .024 + .022 * ease(lid), 0], fov: 11.6 + 3.4 * ease(lid) }; return true;
};

history.scrollRestoration = 'manual';
function go(id, push) {
  if (id === open) return; const was = open; if (push) { history.replaceState({ y: scrollY }, ''); history.pushState({ y: 0 }, '', id ? `?box=${id}` : location.pathname); }
  const y = push ? 0 : history.state?.y ?? 0; lid = lidTo = 0; $('[name=lid][value="0"]').checked = true;
  stage.travel(() => { show(id); scrollTo({ top: y, behavior: 'instant' }); }); // the pictures travel from where they were to where they are now
  table.set(REST.az, REST.el); $(id ? '#name' : `a[data-box=${was}]`).focus({ preventScroll: true }); // on the way back, the link of the product just left: the screen reader follows
}
document.addEventListener('click', (e) => { const a = e.target.closest('a[data-box]'); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); go(a.dataset.box || null, true); });
addEventListener('popstate', () => go(query(), false));
const live = (on) => document.documentElement.classList.toggle('live', on), canvas = renderer.domElement; live(true);
canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); live(false); }); // the stills come back
canvas.addEventListener('webglcontextrestored', () => { posed = null; stage.invalidate(); live(true); }); // posed: draw the shadow map again. subject.js makes its environment again
window.SHELF = { stage, table }; window.__TJ_APP = { ready: true, renderer, scene, camera };
```

What each part answers for:

- **One owner per picture.** During a travel, `travel` owns the position. After it, the slot does. A
  second tween on the same picture gives a jump at the end.
- **Depth is cleared between views.** Views are drawn 1.6 times larger than their slot so that
  shadows are not cut, so they overlap. Without the clear, the first box cut a corner of the second.
- **A pose costs a shadow map.** Change it only when it differs from the last one drawn.
- **The way back.** Address, title, focus and scroll position belong to the page. In the test, going
  back gave the same picture at the same place, with 0 pixels changed.
- **Reduced motion.** `travel` becomes a cut by itself.
- **A lost context.** A page that draws on demand stays empty until somebody asks for a frame. The
  stills cover the wait, then the shadow map and the environment are made again.

## 3. The viewer

`turntable` in `slot_views.js` ties a drag on the picture to a real range input. The input gives the
keyboard, the screen reader and the voice command. The drag moves the same number.

| Rule                                                      | Why                                                                                                                             |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `touch-action: pan-y` on the pad                          | A vertical swipe scrolls the page (147 of 150 px), a horizontal one turns the object (99° for 160 px) and leaves the page still |
| No zoom on the wheel                                      | The wheel belongs to the page. Offer a close-up as a button                                                                     |
| Elevation between 8° and 62°                              | Under the table there is nothing to see, and from the top a product looks like a floor plan                                     |
| Azimuth limited, or a full turn when the back is finished | A limit is better than an unfinished back                                                                                       |
| A resting view that the reset button restores             | Everyone gets lost once                                                                                                         |
| `aria-hidden` on the canvas, name and state in the form   | The picture repeats what the form says                                                                                          |

For fixed views as buttons (front, side, inside), store a key for each and use `mixKeys` with `ease`
over 0.6 to 0.9 s.

**Points on the object.** A label that follows a point must disappear when the point turns away, or
it floats over the front. Give each one the direction it faces. The button stays in the page for the
keyboard, and its focus turns the object toward the visitor.

```html
<div class="points"><button data-at="0 .03 .05" data-out="0 0 1">Front lock</button></div> <!-- inside the slot. Meters, in the space of the scene -->
```

```css
.points { position: absolute; left: 50%; top: 50%; width: 100cqmin; height: 100cqmin; translate: -50% -50%; pointer-events: none; }
.points button { position: absolute; translate: -50% -50%; min-width: 44px; min-height: 44px; pointer-events: auto; }
.points .away { opacity: 0; pointer-events: none; }
```

```js
// points.js
import * as THREE from 'three';
export function createPoints({ box, camera, turnTo }) {
  const p = new THREE.Vector3(), eye = new THREE.Vector3(), read = (s) => new THREE.Vector3(...s.split(' ').map(Number));
  const list = [...box.querySelectorAll('[data-at]')].map((el) => ({ el, at: read(el.dataset.at), out: read(el.dataset.out).normalize() }));
  for (const { el, out } of list) el.addEventListener('focus', () => { if (el.matches('.away')) turnTo(Math.atan2(out.x, out.z) * 180 / Math.PI); });
  return (key, hidden = () => false) => { // after aim(): in prepare(), for the view being shown
    camera.updateMatrixWorld(); const k = 50 / Math.tan(key.fov * Math.PI / 360);
    for (const { el, at, out } of list) {
      p.copy(at).applyMatrix4(camera.matrixWorldInverse); el.style.left = `${50 - p.x / p.z * k}%`; el.style.top = `${50 + p.y / p.z * k}%`; // percent of the slot's square: no layout is read
      el.classList.toggle('away', out.dot(eye.copy(camera.position).sub(at).normalize()) < .15 || hidden(at));
    }
  };
}
```

In `shelf.js`:
`const place = createPoints({ box: $('.points'), camera, turnTo: (az) => table.set(az, REST.el) })`,
then `if (view.id === open) place(key)` at the end of `prepare`. Hide the whole box while
`stage.moving()`. When another part can cover the point, such as a lid, pass `hidden`: a ray against
a few simple boxes, not against the model.

```js
const ray = new THREE.Raycaster(), hidden = (at) => { const d = at.clone().sub(camera.position); ray.far = d.length() - .002; ray.set(camera.position, d.normalize()); return ray.intersectObjects(covers).length > 0; }; // covers: boxes with visible = false
```

## 4. The configurator is a form

- Radio buttons in a `fieldset` with a `legend`, a visible word for each choice, and an `aria-live`
  line. A color dot alone has no name.
- Every state has an address. `history.replaceState` on each change, `pushState` only for a change
  of page. Read the address with a list of allowed values.
- Answer in the page first, in the same event. The picture follows on the next frame.
- Change a uniform or a map, not the kind of material: a new program freezes the first click. If a
  choice needs one, compile it beforehand, with that choice on and `compileAsync`. Hidden parts,
  shadow materials and effects need `warmUp()` of `scenario-threejs-performance`.
- Price, stock and what can be combined come from the server. The page never invents them.
- When the visitor changes the product inside a scroll page, the change is part of the state
  everywhere: the hero shows their choice too.
- One picture per choice is enough for a list or a phone with no WebGL. On a page with
  `createScrollStage`, make them with `web.mjs stills page.html?wood=pear`. The shelf has no
  sections, so it takes its own:

```js
// at the end of shelf.js: SHELF.still('pear') gives a transparent square, 1.6 times the slot like .still in style.css
SHELF.still = (id, size = 700) => {
  const view = views.find((v) => v.id === id), q = size / 1.6; renderer.setScissorTest(false); renderer.setPixelRatio(1); renderer.setSize(size, size, false);
  aim(camera, view.key, { cx: size / 2, cy: size / 2, w: q, h: q }, size, size); prepare(view, view.key); renderer.clear(); renderer.render(scene, camera);
  const done = new Promise((ok) => canvas.toBlob(ok, 'image/webp', .86)); stage.measure(); return done; // toBlob reads the pixels before the next draw
};
```

Then in the console of the page, on the list, one download for each view:

```js
for (const id of ['walnut', 'pear', 'ash']) Object.assign(document.createElement('a'), { href: URL.createObjectURL(await SHELF.still(id)), download: `${id}.webp` }).click();
```

## 5. Colors that stay true

A visitor buys the color on the screen. `scenario-threejs-look` has the method to hit a brand color.
On a page, four more things break it:

1. The page color and the canvas disagree. Keep the canvas transparent and the color in CSS, which
   is exact everywhere. A color in `scene.background` is exact on `WebGLRenderer` alone. With an
   output pass, or on `WebGPURenderer`, it goes through tone mapping.
2. The still and the live picture disagree. Take the still from the canvas, never from another
   renderer.
3. A photograph as swatch next to a render. Make swatches from the same light, or as flat CSS colors
   taken from the lit render.
4. Tone mapping chosen for mood. `NeutralToneMapping` keeps base colors under the highlights; film
   curves shift them.

## 6. OrbitControls in a page

If you keep it, its defaults take page scrolling away from the visitor.

```js
const controls = new OrbitControls(camera, canvas);
canvas.style.touchAction = 'pan-y'; // after the constructor, which writes 'none'
controls.enableZoom = false; controls.enablePan = false; // the wheel stays with the page
controls.minPolarAngle = .5; controls.maxPolarAngle = 1.45; controls.addEventListener('change', invalidate); // draw on demand
```

A 300 px swipe on the picture moved the page by 0 px with the defaults and by 292 px with the line
above. Give the picture a range input or buttons as well. OrbitControls hears no key until
`listenToKeyEvents(element)`. Then plain arrows pan, and an arrow with Shift, Ctrl or Cmd turns.
With `enablePan = false` plain arrows do nothing, and they still stop the page from scrolling. So
leave the keyboard to the range input.

## 7. Between two documents

For a site with plain pages, let the browser carry a still from one page to the next. Both pages
declare it, and the same name is on both pictures.

```css
@view-transition { navigation: auto; }
.still { view-transition-name: box; } /* one element per name and per page */
::view-transition-group(box) { animation-duration: .6s; }
@media (prefers-reduced-motion: reduce) { @view-transition { navigation: none; } }
```

It ran in Chrome with two static pages, and was off with reduced motion. A browser without it
changes pages as usual. The live canvas of the second page starts under its still, as on any first
paint.

## 8. In the visitor's room

Ask whether it is wanted before building, because it determines the asset. With nobody to ask and
nothing in the request, leave it out and say so in the report. The system viewer of the phone opens
a file. The page, its light and its shaders stay behind.

|      | iPhone, Quick Look                                             | Android, Scene Viewer                                                       |
| ---- | -------------------------------------------------------------- | --------------------------------------------------------------------------- |
| File | `.usdz`, served as `model/vnd.usdz+zip`                        | `.glb` on https: 10 MB, 100,000 triangles, textures of 2048 at most         |
| Link | `rel="ar"` with one `img` inside                               | An `intent:` address with a page to fall back on                            |
| Lost | `onBeforeCompile`, node materials, `ShadowMaterial`, instances | The same, and morph targets, vertex colors, compressed geometry or textures |

So the product is in meters, stands on `y = 0`, faces +Z, and is made of `MeshStandardMaterial` with
maps. Make both files once, from the object of the page, and serve them as files. Weld and reduce it
first: a box of 102,000 triangles without shared vertices gave 12 MB of `.glb` and 28 MB of `.usdz`.

```js
// room.js
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { USDZExporter } from 'three/addons/exporters/USDZExporter.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
export async function roomFiles(product, maxTextureSize = 1024) { // the product alone: no table, no lights
  const copy = product.clone(), many = [], m = new THREE.Matrix4(); copy.updateMatrixWorld(true); copy.traverse((o) => { if (o.isInstancedMesh) many.push(o); });
  for (const o of many) { // plain geometry: the USDZ export drops instances, and the GLB one needs an extension
    const parts = Array.from({ length: o.count }, (_, i) => { o.getMatrixAt(i, m); return o.geometry.clone().applyMatrix4(m); }), one = new THREE.Mesh(mergeGeometries(parts), o.material);
    one.applyMatrix4(o.matrix); o.parent.add(one); o.removeFromParent();
  }
  const usdz = await new USDZExporter().parseAsync(copy, { quickLookCompatible: true, maxTextureSize });
  const glb = await new GLTFExporter().parseAsync(copy, { binary: true, maxTextureSize });
  return { usdz: new Blob([usdz], { type: 'model/vnd.usdz+zip' }), glb: new Blob([glb], { type: 'model/gltf-binary' }) };
}
```

```html
<!-- [verify] both links on a real phone, from the public https address -->
<a rel="ar" href="./linnet.usdz"><img src="./stills/walnut.webp" width="700" height="700" alt="See Linnet on your table"></a>
<a href="intent://arvr.google.com/scene-viewer/1.0?file=https%3A%2F%2Fexample.com%2Flinnet.glb&mode=ar_preferred#Intent;scheme=https;package=com.google.android.googlequicksearchbox;action=android.intent.action.VIEW;S.browser_fallback_url=https%3A%2F%2Fexample.com%2F;end;">See Linnet on your table</a>
```

Show each link only on its own kind of phone: `document.createElement('a').relList.supports('ar')`
for the first, `/Android/.test(navigator.userAgent)` for the second. Load each file again beside the
page before it ships, and compare. In the test, the first `.usdz` had lost every inlay of the lid,
with no message: they were instances. A WebXR session inside the page is another project, with its
own list of phones to test.
