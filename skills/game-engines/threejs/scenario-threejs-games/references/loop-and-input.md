# Loop and input

Tested in Chrome with real key, touch and pointer events, and a simulated gamepad. The modules below
run as written.

## Files

| File       | Holds                                                                          | Never imports |
| ---------- | ------------------------------------------------------------------------------ | ------------- |
| `level.js` | Every size and position in meters, spawn points, patrol points, `height(x, z)` | three.js, DOM |
| `sim.js`   | Rules, physics world, state, `reset(seed)`, `tick(input)`, `state()`           | three.js, DOM |
| `bots.js`  | Players that write inputs                                                      | three.js, DOM |
| `view.js`  | Scene, camera, particles, reads the simulation                                 | no limit      |
| `main.js`  | Start button, HUD, pause, puts the parts together                              |               |

The simulation speaks to the view through a list of events:
`{ type: 'hit', x, y, z, power: 'heavy' }`. The view drains it each frame and turns it into sound,
particles and shake. The simulation never calls the view.

```js
// sim.js: the outline
export function createGame(R, { rules = RULES } = {}) {
  let world, hero, g, drawn;
  function reset(seed) {
    world?.free();
    world = new R.World({ x: 0, y: -25, z: 0 }); // a new world: the same seed then gives the same bits
    world.timestep = 1 / 60;
    // colliders from level.js, hero, opponents, seeded random generator
    g = { seed, tick: 0, status: 'playing', reason: '', stop: 0, kept: {}, events: [], swing: -1, q: { swing: -1 } };
    drawn = [[hero.s.p, hero.s.q], [g, g.q]]; // [now, one tick ago] of ALL that the view blends: opponents, platforms and props too
  }
  function tick(input) {
    for (const [now, before] of drawn) for (const k in before) before[k] = now[k]; // first, so that a frozen or finished game stands still
    if (g.status !== 'playing') return;
    g.tick++;
    if (g.stop > 0) return holdStill(input); // hit stop. holdStill and release: see feel.md
    input = release(input);
    // 1 moving platforms  2 hero  3 opponents  4 hits  5 pickups and endings
    world.step();
  }
  return { reset, tick, state, get g() { return g; } };
}
```

## The loop

`Timer` puts no upper limit on the delta: a freeze of 0.4 s returns 0.4 s. The loop limits it.
`timer.connect(document)` makes the first delta after a hidden tab 0.

```js
// loop.js: constant ticks, drawing between two ticks, pause, hidden tab.
import { Timer } from 'three';

export function createLoop({ renderer, tick, draw, dt = 1 / 60, maxSteps = 5 }) {
  const timer = new Timer();
  timer.connect(document); // back from a hidden tab: the next delta is 0
  let acc = 0;
  const loop = {
    paused: false, // keeps drawing, stops ticking
    manual: false, // a test owns time
    timeScale: 1, // slow motion: scales what enters the accumulator, never dt
    start() {
      timer.update();
      renderer.setAnimationLoop(loop.frame);
    }, // call it after loading
    stop() {
      renderer.setAnimationLoop(null);
    },
    reset() {
      acc = 0;
    },
    frame(time) {
      timer.update(time);
      const delta = Math.min(Math.max(timer.getDelta(), 0), maxSteps * dt); // Timer has no upper limit
      if (!loop.paused && !loop.manual) {
        acc = Math.min(acc + delta * loop.timeScale, maxSteps * dt);
        while (acc >= dt) {
          tick(dt);
          acc -= dt;
        } // tick() reads the input itself
      }
      draw(loop.manual ? 1 : acc / dt, delta);
    },
  };
  return loop;
}
```

- **Slow motion** scales what enters the accumulator. Changing `dt` changes the physics.
- **Drawing** blends the previous and the current state: `mesh.position.lerpVectors(q, p, alpha)`.
  Angles blend the short way around.
- **Mouse look** is applied per frame; positions are blended. Waiting for a tick to turn the head is
  felt at once.
- **Teleport and respawn** must write both states, or the hero is drawn flying to the new place.
- **Pause** keeps drawing and stops ticking. Clear held keys when it starts.

| Measured                                                                 | Result                                              |
| ------------------------------------------------------------------------ | --------------------------------------------------- |
| Input read per tick, 30 to 144 Hz, random frame times, a freeze of 0.4 s | Same final hash                                     |
| Same loop, input read once per frame                                     | Up to 0.18 m apart, 4 m with the freeze             |
| One step of 1/60 s per drawn frame, 2 s of running                       | 5 m at 30 Hz, 24 m at 144 Hz                        |
| Main thread blocked for 1.2 s in the finished game                       | 8 ticks afterward, not 72                           |
| 5 m/s on a 144 Hz screen, movement per frame                             | 0 or 8.3 cm without blending, 3.3 to 3.6 cm with it |

## The input layer

One record per tick: `{ x, z, jump, jumpPressed, swing, swingPressed }`. `x` and `z` are in world
directions, because `read(yaw)` turns the stick by the camera. A recorded game then does not depend
on where the camera looked.

```js
const input = createInput({
  move: { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] },
  actions: {
    jump: { keys: ['Space'], pad: 0, el: document.getElementById('jump') },
    swing: { keys: ['KeyJ'], pad: 2, el: document.getElementById('swing'), mouse: 0 },
  },
  lookArea: renderer.domElement,
});
// tick:  const i = input.read(camera.yaw); log.push(i); game.tick(i);
// draw:  const turn = input.look(dt); cam.look(turn.x, turn.y);
```

```js
// input.js: keyboard, mouse, touch and gamepad behind one record, read once per tick.
export function createInput({ move, actions, stick = null, lookArea = null, sensitivity = 0.0024, radius = 50, dead = 0.15 }) {
  const down = new Set(),
    latch = new Set(),
    touchHeld = new Map(),
    padWas = {};
  const st = { id: null, ox: 0, oy: 0, x: 0, y: 0 },
    look = { id: null, x: 0, y: 0, px: 0, py: 0 };
  const input = { device: 'keyboard', enabled: true, onDevice: null, stick: st };
  const use = (d) => {
    if (d !== input.device) {
      input.device = d;
      input.onDevice?.(d);
    }
  };
  const byKey = {};
  for (const [name, a] of Object.entries(actions)) for (const k of a.keys ?? []) byKey[k] = name;
  const press = (name) => {
    if (input.enabled) latch.add(name);
  }; // kept until a tick has read it

  const typing = (o) => o?.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(o?.tagName);
  addEventListener('keydown', (e) => {
    if (!input.enabled || typing(e.target)) return; // a name for the score needs W, A, S, D, and a menu button needs Space
    if (!(e.code in move) && !(e.code in byKey)) return;
    e.preventDefault();
    use('keyboard');
    if (byKey[e.code] && !e.repeat) press(byKey[e.code]);
    down.add(e.code);
  });
  addEventListener('keyup', (e) => down.delete(e.code));
  const clear = () => {
    down.clear();
    latch.clear();
    touchHeld.clear();
    st.id = look.id = null;
    st.x = st.y = 0;
  };
  addEventListener('blur', clear);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) clear();
  });

  for (const [name, a] of Object.entries(actions))
    if (a.el)
      a.el.addEventListener('pointerdown', (e) => {
        e.preventDefault();
        e.stopPropagation();
        touchHeld.set(e.pointerId, name);
        press(name);
        if (e.pointerType === 'touch') use('touch');
      });
  addEventListener('pointerdown', (e) => {
    if (!input.enabled) return;
    if (e.pointerType === 'touch') {
      use('touch'); // controls appear at the first real touch
      if (e.clientX < innerWidth / 2 && st.id === null) {
        Object.assign(st, { id: e.pointerId, ox: e.clientX, oy: e.clientY, x: 0, y: 0 });
        return;
      }
    } else for (const [name, a] of Object.entries(actions)) if (a.mouse === e.button && e.target === lookArea) press(name);
    if (look.id === null && e.target === lookArea) Object.assign(look, { id: e.pointerId, px: e.clientX, py: e.clientY });
  });
  addEventListener('pointermove', (e) => {
    if (e.pointerId === st.id) {
      const x = (e.clientX - st.ox) / radius,
        y = (e.clientY - st.oy) / radius,
        l = Math.max(1, Math.hypot(x, y));
      st.x = x / l;
      st.y = y / l;
    } else if (document.pointerLockElement) {
      look.x += e.movementX;
      look.y += e.movementY;
    } else if (e.pointerId === look.id) {
      look.x += e.clientX - look.px;
      look.y += e.clientY - look.py;
      look.px = e.clientX;
      look.py = e.clientY;
    }
  });
  for (const n of ['pointerup', 'pointercancel'])
    addEventListener(n, (e) => {
      touchHeld.delete(e.pointerId);
      if (e.pointerId === st.id) {
        st.id = null;
        st.x = st.y = 0;
      }
      if (e.pointerId === look.id) look.id = null;
    });

  const round = (x, y) => {
    // radial dead zone, rescaled
    const l = Math.hypot(x, y);
    if (l <= dead) return [0, 0];
    const k = Math.min(1, (l - dead) / (1 - dead)) / l;
    return [x * k, y * k];
  };
  const pad = () => [...navigator.getGamepads()].find((p) => p?.connected && p.mapping === 'standard');

  // Once per tick. `yaw` turns the stick into world directions, so a recorded run does not depend on the camera.
  input.read = (yaw = 0) => {
    let x = st.x,
      y = st.y;
    const p = pad(),
      out = { x: 0, z: 0 };
    for (const c of down)
      if (move[c]) {
        x += move[c][0];
        y += move[c][1];
      }
    if (p) {
      const [gx, gy] = round(p.axes[0], p.axes[1]);
      if (gx || gy) use('gamepad');
      x += gx;
      y += gy;
    }
    const l = Math.max(1, Math.hypot(x, y)),
      s = Math.sin(yaw),
      c = Math.cos(yaw);
    x /= l;
    y /= l;
    if (input.enabled) {
      out.x = x * c + y * s;
      out.z = y * c - x * s;
    }
    for (const [name, a] of Object.entries(actions)) {
      let held = [...touchHeld.values()].includes(name);
      for (const k of a.keys ?? []) held ||= down.has(k);
      const b = !!p?.buttons[a.pad]?.pressed;
      if (b && !padWas[name]) {
        press(name);
        use('gamepad');
      }
      padWas[name] = b;
      out[name] = input.enabled && (held || b);
      out[name + 'Pressed'] = latch.has(name);
    }
    latch.clear();
    return out;
  };
  // Once per frame: radians to turn since the last call. Looking must not wait for a tick.
  input.look = (dt) => {
    let x = look.x * sensitivity,
      y = look.y * sensitivity;
    look.x = look.y = 0;
    const p = pad();
    if (p) {
      const [gx, gy] = round(p.axes[2], p.axes[3]);
      x += gx * 2.8 * dt;
      y += gy * 1.8 * dt;
    }
    return { x, y };
  };
  input.clear = clear;
  return input;
}
```

**First person with a mouse** needs the pointer lock. `input.look` reads it when it is there, and a
drag when it is not.

```js
const canvas = renderer.domElement;
async function lock() {
  if (document.pointerLockElement || input.device === 'touch' || !canvas.requestPointerLock) return;
  try { await canvas.requestPointerLock(); } catch { /* refused: just after Escape, or in a frame that forbids it. A drag still turns the camera */ }
}
button.addEventListener('click', lock);                                            // inside the gesture that starts or resumes
canvas.addEventListener('pointerdown', () => { if (!loop.paused) lock(); });       // the next click asks again after a refusal
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement) pause(true); }); // Escape gives the mouse back, so the game pauses
```

Escape never reaches `keydown` while the pointer is locked: the lost lock is the only signal. An
iframe needs `allow="pointer-lock"`, and `sandbox="allow-pointer-lock"` when it is sandboxed.

The page needs this, or a phone takes the drag as a scroll and sends `pointercancel` after one move.
`touch-action` on a `body` without height does nothing.

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
  html, body { height: 100%; margin: 0; overflow: hidden; touch-action: none; overscroll-behavior: none; user-select: none; -webkit-user-select: none; }
  .pad { position: fixed; bottom: max(24px, env(safe-area-inset-bottom)); }
  .pad button { width: 88px; height: 88px; border-radius: 50%; touch-action: none; }
</style>
```

| Checked in Chrome                                                   | Result                                         |
| ------------------------------------------------------------------- | ---------------------------------------------- |
| Space tapped for 2 ms between two ticks                             | Seen once by the next tick, not twice          |
| W and D together                                                    | Length 1, no faster diagonal                   |
| Window loses focus with W held                                      | The hero stops                                 |
| Letters typed in a text field, or with `input.enabled` off          | Left to the page                               |
| Gamepad stick at 0.10                                               | Ignored, and it does not take over the prompts |
| Gamepad stick at 0.60                                               | 0.53 after the dead zone of 0.15               |
| Thumb on the stick, second finger on jump, third turning the camera | All three at once                              |

`event.code` names the position of a key, so the WASD block works on every keyboard layout. Print
the key's own name with `navigator.keyboard.getLayoutMap()` where it exists `[verify]`.

Show touch controls at the first real touch. With a coarse pointer, they may show at the start, but
laptops with a touch screen also exist. Prompts follow the last device used, through
`input.onDevice`.
