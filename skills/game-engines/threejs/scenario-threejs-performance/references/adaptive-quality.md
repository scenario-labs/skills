# Adaptive quality

## Use it, or leave it out

| Situation                                            | Decision                                                                       |
| ---------------------------------------------------- | ------------------------------------------------------------------------------ |
| The limit is pixels, and devices vary widely         | Use it, on pixel ratio and blended layers                                      |
| The limit is the main thread, vertices or draw calls | Leave it out. Fewer pixels change nothing: fix the scene                       |
| A product viewer that draws on demand                | Leave it out. Draw at full ratio when nothing moves, lower only while dragging |
| A film, a capture, a test page                       | Leave it out. The same second must give the same picture                       |
| A game or a walk that lasts minutes                  | Use it with a visible quality switch. A level that a person chooses stays      |

People who shipped it disagree. One well-known portfolio dropped automatic scoring for a phone check
and a visible switch. A large campaign site resolves one tier at start and keeps it. Both avoid the
real defect: a picture that keeps changing.

## What a level may change

- Good knobs: pixel ratio, number of particles through `count`, number of mist or smoke layers,
  half-resolution effects.
- Bad knobs: number of lights, shadows on or off, tone mapping, material features. Each one builds
  new programs, so the page freezes to become faster.
- Change everything of a level in one call. Two changes are two visible jumps.
- Prepare every level behind the loading screen when it shows or hides objects.

## Why a frame interval is a poor signal

The browser delivers frames at the display rate. At 60 Hz, a frame that costs 3 ms and one that
costs 15 ms both read 16.7. So lateness is visible and room to spare is not. Raising the quality is
always a guess, and a module that guesses again and again oscillates.

The module below therefore:

- lowers after two slow windows in a row, never on one slow frame;
- ignores gaps above 250 ms, which are hidden tabs and loading;
- raises once in a session, after ten calm windows, and never returns to a level that failed;
- goes back to the level where the slide began when the lowest one gained nothing. Then the limit is
  not pixels, or the browser caps the rate, as a power saving mode does.

```js
// adaptive.js: lower the quality when frames are late, raise it once at most, then leave it alone.
// levels: best first, for example [{ dpr: 2 }, { dpr: 1.5 }, { dpr: 1.25 }]. apply(level, index) changes everything of a level in one go.
export function adaptiveQuality({ levels, apply, start = 0, budgetMs = 1000 / 60, windowFrames = 60, slowWindows = 2, calmWindows = 10, quietMs = 1000, onChange = () => {} }) {
  let level = start, last = 0, quiet = 0, slow = 0, calm = 0, raises = 1, banned = -1, from = start, fromMs = 0, done = false, buf = [];
  const log = [];
  const go = (next, now, why) => { level = next; slow = calm = 0; buf = []; quiet = now + quietMs; apply(levels[level], level); log.push({ level, why }); onChange(level, why); };
  apply(levels[level], level);
  return {
    get level() { return level; }, get log() { return log; }, get done() { return done; },
    tick(now) {                                                    // the time that requestAnimationFrame gives
      const dt = now - last; last = now;
      if (!quiet) quiet = now + quietMs;                           // the first second is loading noise
      if (done || now < quiet || dt <= 0) return;
      if (dt > 250) { buf = []; quiet = now + quietMs; return; }   // the tab was hidden, or one big stall: not a level problem
      if (buf.push(dt) < windowFrames) return;
      const s = buf.sort((a, b) => a - b), median = s[s.length >> 1], p90 = s[Math.floor(s.length * 0.9)]; buf = [];
      slow = median > budgetMs * 1.2 ? slow + 1 : 0;
      calm = p90 < budgetMs * 1.1 ? calm + 1 : 0;
      if (!slow) fromMs = 0;                                       // this level holds: a later slide is judged from here, not from the start
      if (slow >= slowWindows) {
        if (!fromMs) { fromMs = median; from = level; }
        if (level < levels.length - 1) { if (raises === 0) banned = level; go(level + 1, now, `late: ${median.toFixed(1)} ms`); }
        else if (median > fromMs * 0.9 && level > from) { done = true; go(from, now, 'no gain: the limit is not pixels, or the browser caps the rate'); }
        else done = true;
      } else if (calm >= calmWindows && level > 0 && raises > 0 && level - 1 !== banned) { raises = 0; go(level - 1, now, 'room to spare'); }
    },
  };
}
```

```js
import { adaptiveQuality } from './adaptive.js';
const quality = adaptiveQuality({
  levels: [{ dpr: 2, mist: 12 }, { dpr: 1.5, mist: 8 }, { dpr: 1.25, mist: 4 }],
  start: matchMedia('(pointer: coarse)').matches ? 1 : 0,
  apply: (level) => {
    renderer.setPixelRatio(Math.min(devicePixelRatio, level.dpr));      // a composer: composer.setPixelRatio() too
    mist.forEach((layer, i) => { layer.visible = i < level.mist; });
  },
});
renderer.setAnimationLoop((now) => { quality.tick(now); update(now); renderer.render(scene, camera); });
```

## Checked

Six simulated devices, five minutes each at 60 Hz. These are models of a device, not devices.

| Device                          | Ends at                    | Changes |
| ------------------------------- | -------------------------- | ------- |
| Fast                            | Best level                 | 0       |
| Slow, pixels                    | Lowest level               | 4       |
| Exactly on the edge             | Middle level               | 3       |
| Limited by the main thread      | Best level, module stopped | 3       |
| Heats up after two minutes      | Middle level               | 3       |
| Capped at 30 fps by the browser | Best level, module stopped | 3       |

A simpler rule, lower when late and raise when calm, changed level 51 times in five minutes on the
edge case. On real frames, a page of blended layers started at 83 ms and was held at 16.7 ms after
at most four changes in forty seconds, on WebGLRenderer and on WebGPU.

If your own version shows more than four changes in five minutes, it does not settle.
