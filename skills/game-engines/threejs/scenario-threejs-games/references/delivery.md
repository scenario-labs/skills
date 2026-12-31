# Structure, saves, sound start, one file

## Start, pause, restart

```js
await R.init(); // Rapier's wasm
await sound.load(['jump', 'swing', 'hit', 'land']); // the first ten seconds, decoded before any click
const game = createGame(R); game.reset(seed);
view.draw(1, 0); await renderer.compileAsync(scene, camera); // shaders before the button, not at the first enemy. With a composer or glass, this is not enough: warmUp() of scenario-threejs-performance
button.disabled = false;
button.addEventListener('click', () => {
  sound.unlock().then(() => sound.load(['music'])).then(() => sound.play('music', { loop: true, vary: 0 })); // requested earlier, it is silently refused
  start(seed);
});

function start(n) {
  game.reset(n); input.clear(); input.enabled = true; loop.reset(); loop.paused = false; view.reset();
}
function pause(on) { loop.paused = on; input.clear(); input.enabled = !on; menu.hidden = !on; }
document.addEventListener('visibilitychange', () => { if (document.hidden) pause(true); });
```

- `unlock()` runs inside the click, first. After an `await`, some browsers no longer count it as a
  gesture.
- Before the click no `AudioContext` exists, and `play()` refuses instead of queuing.
- An incoming call interrupts the context on phones. `sound.js` resumes it on every touch for the
  whole session `[verify]`.
- Restart reuses scene objects. Only the physics world is new. Twenty restarts left geometries,
  textures and colliders at the same count.
- Promises, timers and tweens of the old game compare a generation number before they act.

Where restart bugs hide: an event list that was not emptied, a camera that still follows the old
position, a hit stop that was running.

In the test game, building the first world with its terrain, colliders and two walk grids took 70
ms. A restart took 22 ms. The grids are kept, because the level does not change.

## Saves

```js
const KEY = 'mygame.save', VERSION = 2;
export const save = (data) => { try { localStorage.setItem(KEY, JSON.stringify({ v: VERSION, ...data })); } catch { /* private window, full, or a blocked frame */ } };
export function load() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY));
    if (!s) return null;
    if (s.v === 1) { s.best = s.bestTime; s.v = 2; } // one line per old version
    return s.v === VERSION ? s : null;
  } catch { return null; }
}
```

Save at checkpoints and on `visibilitychange`, never each tick. `beforeunload` does not fire on
phones. For a longer game, save the seed and the input log beside the state: it is small, and a bug
report becomes a replay.

A page in another site's frame may get no storage. The game must run without it.

## One HTML file

`scenario-threejs-architecture` covers single-file delivery in general. The Vite plugin below is
enough for a game whose assets are imported by the code.

```js
// one-file.js: Vite plugin. The build becomes one index.html with script and styles inside.
export const oneFile = () => ({
  name: 'one-file',
  enforce: 'post',
  config: () => ({ build: { assetsInlineLimit: Infinity, cssCodeSplit: false, modulePreload: false } }),
  generateBundle(_, bundle) {
    const files = Object.values(bundle);
    const page = files.find((f) => f.fileName.endsWith('.html'));
    const scripts = files.filter((f) => f.type === 'chunk');
    const styles = files.filter((f) => f.fileName.endsWith('.css'));
    if (scripts.length !== 1) throw new Error(`${scripts.length} script files: a dynamic import splits the bundle`);
    // Replacements are functions: in a string, "$&" found inside three.js would be interpreted.
    const code = scripts[0].code.replaceAll('</script', '<\\/script');
    page.source = page.source
      .replace(/<script type="module"[^>]*src=[^>]*><\/script>/g, '')
      .replace(/<link rel="stylesheet"[^>]*>/g, '')
      .replace('</head>', () => `<style>${styles.map((f) => f.source).join('')}</style></head>`)
      .replace('</body>', () => `<script type="module">${code}</script></body>`);
    for (const f of [...scripts, ...styles]) delete bundle[f.fileName];
    const left = Object.keys(bundle).filter((n) => n !== page.fileName);
    if (left.length) throw new Error(`not in the page: ${left.join(', ')}`);
  },
});
```

```js
// vite.config.js
import { defineConfig } from 'vite';
import { oneFile } from './one-file.js';
export default defineConfig({ base: './', plugins: [oneFile()] });
```

- `@dimforge/rapier3d-compat` carries its wasm inside the script. The other Rapier packages need a
  file next to them.
- Import assets (`import url from './hero.glb'`) so that Vite writes them into the script. A path in
  a string is left out, and fails only when the file is opened alone.
- Decoders for Draco and KTX2 are separate files. For one file, use meshopt and WebP.
- Test it as it ships: `tj.mjs offline dist/index.html` opens it from the disk with the network cut.

The test game (three.js, Rapier, all code-made geometry, textures and sounds) is 5.0 MB in one file,
1.8 MB compressed. Opened from the disk, it made no request, and the bot's game ended with the same
hash as in development.

## Playable ad

`scenario-playable-ads` owns this delivery: the network's container, the store button, size limits,
muted start, the end card and the checks per network. Bring to it:

- the single file, without any request;
- a first screen where one gesture already plays, no title card;
- one verb, 30 seconds, a win reachable on the first try;
- the same `playtest.mjs` run, with a limit of 1,800 ticks.

Most networks limit the file to a few megabytes. Rapier is a large part of the 1.8 MB above: for one
hero on a flat field, use distances instead of an engine.

## Order of loading

1. Page, button, first picture as an image.
2. Script and physics.
3. Hero, first area, the sounds of the first ten seconds.
4. Compile, one hidden draw, button enabled.
5. Music and far areas, while the player reads the first hint.

Props that float are found by code: `world_check.mjs --only support`, in `scenario-threejs-worlds`.

Before release, run `tj.mjs measure --profiles desktop,phone`. A phone profile slows the processor
only, so a real phone still has to run the biggest fight for five minutes.
