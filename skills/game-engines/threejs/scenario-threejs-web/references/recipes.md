# Recipes: the page that scrolls

Every block below ran in Chrome with three r188. Copy
[../scripts/scroll_stage.js](../scripts/scroll_stage.js) into the project; it has no dependency.

Contents: [the slot](#the-slot) · [1. The page](#1-the-page) · [2. The styles](#2-the-styles) ·
[3. Load late](#3-load-late) · [4. The stage](#4-the-stage) ·
[5. Prepare before the first frame](#5-prepare-before-the-first-frame) · [6. Stills](#6-stills) ·
[7. Labels on the object](#7-labels-on-the-object) ·
[8. Motion that is not the scroll](#8-motion-that-is-not-the-scroll) ·
[9. A film driven by the scroll](#9-a-film-driven-by-the-scroll) ·
[10. Lenis or ScrollTrigger](#10-a-page-that-already-has-lenis-or-scrolltrigger)

## The slot

A slot is an empty HTML box placed by CSS where the subject must stand. The camera draws the subject
into a square sized to the slot's short side, and shifts the picture there with `setViewOffset`. The
camera itself never moves because of the screen.

Three things follow. The picture in the slot is the same at every screen size, only larger or
smaller. So one transparent still per section fits every screen, as poster and as fallback. And a
label can stand at a fixed percentage of the square, in plain HTML.

A key holds `az`, `el` (degrees), `dist` (scene units), `at` (point looked at), `fov` (degrees
across the slot's square), and any number of your own. A close-up is a narrow `fov`, or a shorter
`dist` when you want more perspective.

## 1. The page

The page is complete before any script runs. Each section has text, a slot, and a real picture with
a description.

```html
<!-- index.html -->
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Linnet, a music box you write yourself</title>
<meta name="description" content="Linnet is a hand-cranked music box in walnut and brass.">
<link rel="icon" href="data:,"><link rel="stylesheet" href="./style.css">
<script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}</script>
</head>
<body>
<canvas id="stage" aria-hidden="true"></canvas>
<main>
  <section data-key>
    <div class="copy"><h1>Sixteen notes, pinned in brass.</h1><p>Scroll down and you turn the handle. Scroll up and the tune runs backwards.</p></div>
    <div class="slot" data-slot><img class="still" src="./stills/0-1400.webp" width="1400" height="1400" fetchpriority="high" alt="An open walnut box with a brass cylinder and a small carved bird."></div>
  </section>
  <section data-key class="flip">
    <div class="slot" data-slot><img class="still" src="./stills/1-1400.webp" width="1400" height="1400" loading="lazy" alt="The crank: a steel pinion drives the large brass wheel."></div>
    <div class="copy"><h2>Your hand is the motor.</h2><p>Three turns of the crank make one turn of the cylinder.</p></div>
  </section>
  <section data-key class="long">
    <div class="hold" data-pin>
      <div class="copy"><h2>It comes apart with one screwdriver.</h2><p>Seven screws hold the movement together.</p></div>
      <div class="slot" data-slot><img class="still" src="./stills/2-1400.webp" width="1400" height="1400" loading="lazy" alt="The box taken apart: lid, cylinder, comb and case.">
        <ul class="labels"><li style="--x:69;--y:20">Lid</li><li style="--x:69;--y:90">Case</li></ul></div>
    </div>
  </section>
</main>
<script type="module" src="./boot.js"></script>
</body>
</html>
```

`data-pin` marks a sticky holder. A section of `190lvh` holds for 0.9 screen: its height minus the
screen. The stage then treats the pinned length as one long rest, and gives you `local`, from 0 to
1, for a movement inside it.

## 2. The styles

```css
/* style.css */
:root { --page: #cdd7da; --sheet: #dee5e5; --ink: #1f262a; --side: clamp(20px, 5vw, 88px); --gap: 42lvh; color-scheme: light; }
* { box-sizing: border-box; }
html { background: var(--page); color: var(--ink); font: 400 clamp(1.06rem, .45vw + .84rem, 1.32rem)/1.5 system-ui, sans-serif; }
body, h1, h2, p, ul { margin: 0; padding: 0; } ul { list-style: none; }
h1, h2 { font-weight: 400; line-height: 1.04; letter-spacing: -.018em; text-wrap: balance; }
h1 { font-size: clamp(2.65rem, min(5.9vw, 12.5vh), 7rem); } h2 { font-size: clamp(2.2rem, min(4vw, 9vh), 4.6rem); }
.copy p { max-width: 33em; margin-top: 1.3em; }

/* fixed, under the text. lvh: the address bar of a phone never resizes it */
#stage { position: fixed; left: 0; top: 0; width: 100%; height: 100lvh; z-index: 0; pointer-events: none; opacity: 0; }
main { position: relative; z-index: 1; overflow-x: clip; } /* on body, the same line passes to the viewport and clips nothing */
.live #stage { opacity: 1; } .live .still { opacity: 0; } /* never visibility or display: the description stays for screen readers */
.live.soft #stage, .live.soft .still { transition: opacity .25s; }

[data-key] { position: relative; min-height: 100lvh; margin-bottom: var(--gap); padding-inline: var(--side); }
[data-key]:last-child { margin-bottom: 0; }
[data-key]:not(.long), .hold { display: grid; grid-template-columns: minmax(0, 41fr) minmax(0, 59fr); align-items: center; column-gap: 4vw; }
.flip { grid-template-columns: minmax(0, 57fr) minmax(0, 43fr) !important; }
.long { min-height: 190lvh; } .hold { position: sticky; top: 0; height: 100lvh; }

/* the still is a square, 1.6 times the short side of the slot: exactly what the camera draws there */
.slot { position: relative; height: 84lvh; container-type: size; }
.still { position: absolute; left: 50%; top: 50%; width: 160cqmin; height: 160cqmin; max-width: none; translate: -50% -50%; pointer-events: none; }
.copy { position: relative; z-index: 1; } /* the still is wider than its slot: text above it, and no click taken, even when it is transparent */

.labels { position: absolute; left: 50%; top: 50%; width: 100cqmin; height: 100cqmin; translate: -50% -50%; font-size: .9rem; }
.labels li { position: absolute; left: calc(var(--x) * 1%); top: calc(var(--y) * 1%); translate: 0 -50%; padding-left: 3.2em; white-space: nowrap; }
.labels li::before { content: ''; position: absolute; left: 0; top: 50%; width: 2.6em; height: 1px; background: currentColor; }
.live .labels { opacity: 0; transition: opacity .25s; } .live .labels.on { opacity: 1; }

/* phone: picture first, then the text on an opaque sheet that slides over it */
@media (max-width: 760px), (max-aspect-ratio: 4/5) {
  :root { --gap: 14lvh; }
  [data-key]:not(.long), .hold { display: flex; flex-direction: column; align-items: stretch; } [data-key] { padding-inline: 0; }
  .hold { height: auto; min-height: 100lvh; } /* long text on a small screen makes the holder taller, and stays reachable */
  .slot { order: 0; flex: 1 0 50lvh; height: auto; } .copy { order: 1; background: var(--sheet); padding: 2.1rem var(--side) 2.6rem; }
  .labels li { padding-left: 1.5em; } .labels li::before { width: 1.1em; }
}
@media (prefers-reduced-motion: reduce) { .live.soft #stage, .live.soft .still, .live .labels { transition: none; } }
```

The gap between sections is the time the object has to cross the place of the text. A section with a
tall text needs more: 66lvh instead of 42lvh on the test page, 84lvh on a phone held sideways.
`walk --fine` finds the lines that the object still touches.

`align-items: stretch` in the column is not decoration. With `center`, a slot that only holds
absolute children is 0 pixels wide and the picture disappears. The stage warns when a slot is under
40 pixels.

## 3. Load late

```js
// boot.js
const net = navigator.connection, slow = net?.saveData || /2g/.test(net?.effectiveType || '');
const gl = document.createElement('canvas').getContext('webgl2'); gl?.getExtension('WEBGL_lose_context')?.loseContext(); // give the test context back
const go = () => import('./page.js').catch((e) => console.warn('No live picture, the stills stay.', e));
if (gl && !slow) document.readyState === 'complete' ? go() : addEventListener('load', go, { once: true });
```

Nothing else is needed for a browser without WebGL, a slow network or a failed download: the class
`live` is never set, so the stills stay.

## 4. The stage

```js
// page.js
import * as THREE from 'three';
import { createScrollStage } from './scroll_stage.js';
import { createSubject } from './subject.js'; // yours: builds scene, light and object, and returns { scene, pose({ lid, apart, turn }) }

const canvas = document.querySelector('#stage'), html = document.documentElement, labels = document.querySelector('.labels');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true }); // transparent: the page color stays in CSS
renderer.toneMapping = THREE.NeutralToneMapping; renderer.shadowMap.enabled = true;
const camera = new THREE.PerspectiveCamera(20, 1, .02, 10);

const KEYS = [ // one per section, in page order
  { az: -30, el: 22, dist: .95, at: [-.009, .043, -.012], fov: 13, lid: 1, apart: 0 },
  { az: -70, el: 21, dist: .62, at: [-.056, .031, -.004], fov: 13, lid: 1, apart: 0 },
  { az: -27, el: 15, dist: 1.3, at: [.004, .056, 0], fov: 12.6, lid: 1, apart: 1 },
];
const { scene, pose } = await createSubject(renderer);
await renderer.compileAsync(scene, camera); // skips hidden parts, shadow materials and effects: with those, warmUp() of scenario-threejs-performance

function draw(v) { // v.s: the mixed key. v.x: 1.4 is 40 % of the way from section 1 to section 2. v.local: way through a pinned section
  pose({ lid: v.s.lid, apart: v.s.apart, turn: v.x * .5 });
  labels.classList.toggle('on', v.i === 2 && v.t === 0); // shown or not. A value tied to the scroll can be left half visible
  renderer.render(scene, camera);
}
const stage = createScrollStage({ renderer, camera, canvas, sections: '[data-key]', keys: KEYS, draw }); // created last: its first frame would compile everything at once
stage.redraw();
html.classList.toggle('soft', !stage.state.resting && stage.state.y !== 0); html.classList.add('live'); // at the top a plain swap. Elsewhere the page may be moving: a short fade
canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); html.classList.remove('live', 'soft'); }); // the stills come back
canvas.addEventListener('webglcontextrestored', () => { stage.redraw(); html.classList.add('live'); });
window.STAGE = stage; window.__TJ_APP = { ready: true, renderer, scene, camera }; // for web.mjs
```

After a lost context, an environment made with `PMREMGenerator` is empty. Make it again in your
subject, on `webglcontextrestored`, before the page redraws.

| Option   | Default                       | Change it when                                                      |
| -------- | ----------------------------- | ------------------------------------------------------------------- |
| `hold`   | 0.22 of the way, on each side | The object already moves while the text is being read: raise it     |
| `follow` | 12 per second                 | A heavy object may lag more: 6 to 8. It lands exactly in every case |
| `maxDpr` | 2                             | Phones that miss their frame budget: 1.5                            |

The stage draws only when something changes. It follows the scroll with a delay that is nearly the
same at 60 and 120 Hz (5% apart in a fast scroll), lands exactly on it, and cuts when the gap is
over 1.5 screens. With reduced motion it cuts from section to section. When a phone turns, the
reader stays in the same section.

## 5. Prepare before the first frame

On a slowed phone, building everything in one go froze the page for 473 ms in the best of five runs.
The same work cut into pieces froze it for 71 ms, and the picture arrived no later.

```js
export const breathe = () => globalThis.scheduler?.yield?.() ?? new Promise((r) => setTimeout(r)); // lets a tap through

const maps = new Set(); // every texture, one at a time
scene.traverse((o) => { for (const m of [o.material].flat()) for (const v of Object.values(m || {})) if (v?.isTexture) maps.add(v); });
for (const t of maps) { await breathe(); renderer.initTexture(t); }
await breathe(); await renderer.compileAsync(scene, camera); await breathe(); // then the programs, then the stage
```

Call `breathe()` between the parts of the model too, and around `PMREMGenerator`: making the
environment froze one real page for 0.9 s. Any part that takes over 50 ms on a laptop is cut again.

## 6. Stills

```bash
node scripts/web.mjs stills index.html --root . --out stills --sizes 1400,700
```

It opens the page, asks the stage for each section alone on a transparent square, and writes
`0-1400.webp`, `1-1400.webp` and so on. Run it again after every change of light, material or key,
and before `first`, which compares the poster with the live frame. Add both sizes to `srcset`, with
`sizes` set to the width of the slot, or a phone takes the large one.

`renderer.domElement.toBlob` right after the draw needs no `preserveDrawingBuffer`. Drawing on a
transparent canvas keeps the shadow as a soft gray that takes the page color.

## 7. Labels on the object

A label stands at `--x`, `--y` percent of the slot's square. Read the position once, in the console:

```js
const v = new THREE.Vector3(.08, .02, 0).project(camera), r = document.querySelectorAll('[data-slot]')[2].getBoundingClientRect(), q = Math.min(r.width, r.height);
console.log(((v.x + 1) / 2 * innerWidth - r.left - r.width / 2) / q * 100 + 50, ((1 - v.y) / 2 * canvas.clientHeight - r.top - r.height / 2) / q * 100 + 50);
```

Put a section with labels in a pinned holder. Anywhere else the text scrolls with the page and the
fixed canvas does not, so labels slide against the object. For an object that turns freely, use the
points of [viewer.md](viewer.md#3-the-viewer): they also disappear when the object turns them away.

## 8. Motion that is not the scroll

`stage.run(f)` calls `f(dt)` once per frame until it returns `false`. The scroll keeps its own part
of the state, and the extra motion ends on a value that changes nothing.

```js
let extra = 0; // one full turn, on top of the scroll
stage.run((dt) => { extra += dt * .1; if (extra < 1) return true; extra = 0; return false; }); // draw() uses v.x * .5 + extra
```

A full turn is the same pose as no turn, so the scroll finds its picture again: 0 pixels changed
after a complete tune in the test page.

## 9. A film driven by the scroll

When the light, the crowd or the material cannot run live, render or generate a film and move it by
scroll. `currentTime` replaces the pose, and the rest of the page stays the same. The distance
between key frames decides if it feels attached to the finger.

| 4 s, 1280 x 720, 30 frames per second   | Weight   | Seek, median | Seek, 95th percentile |
| --------------------------------------- | -------- | ------------ | --------------------- |
| One key frame in 250 (the usual export) | 872 KB   | 40.4 ms      | 71.1 ms               |
| One in 10                               | 1,224 KB | 7.8 ms       | 10.7 ms               |
| Every frame                             | 3,184 KB | 4.8 ms       | 5.1 ms                |

```bash
ffmpeg -i film.mp4 -an -c:v libx264 -crf 23 -preset slow -g 10 -pix_fmt yuv420p -movflags +faststart film-scroll.mp4
```

Seek only when the last seek has finished, or requests pile up:

```js
let want = 0; const step = () => { if (!video.seeking && Math.abs(video.currentTime - want) > 1 / 60) video.currentTime = want; };
const follow = () => { want = progress() * video.duration; step(); }; // progress(): 0 to 1, from the position of the section
video.addEventListener('seeked', step); addEventListener('scroll', follow, { passive: true });
video.addEventListener('loadedmetadata', follow); if (video.readyState) follow(); // a page opened in the middle, or scrolled before the film had a duration
```

## 10. A page that already has Lenis or ScrollTrigger

Both work on top of the native scroll, so the stage stays. Three things change:

- **One smoothing.** Lenis eases the scroll position, and the stage would ease it again. Give the
  stage a very high `follow`. During a wheel scroll the picture then trailed by 24 px, one frame,
  against 80 with the default.
- **One loop** drives Lenis and GSAP. The stage draws by itself when the page has moved.
- **A pin changes the height of the page**, and the stage measures again by itself. A sticky holder
  with `data-pin` needs nothing. For a ScrollTrigger pin, put `data-key` on a wrapper that the pin
  does not move, and `data-pin` on the pinned element.

```js
import Lenis from 'lenis'; import gsap from 'gsap'; import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger); const lenis = new Lenis(); lenis.on('scroll', ScrollTrigger.update);
gsap.ticker.add((t) => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0); // one loop for both
const stage = createScrollStage({ renderer, camera, canvas, sections: '[data-key]', keys: KEYS, draw, follow: 1000 }); // the position is already eased
```

Keep the pose in `draw`. A timeline that also moves the object gives it two owners.
