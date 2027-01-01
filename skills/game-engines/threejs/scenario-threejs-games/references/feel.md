# Feel and sound

Feel is added when the hero already moves well and the bots finish the level. It cannot repair slow
controls.

## The tick of contact

An attack has three phases: windup (the warning), active (it can touch), recovery (the opening). In
the test game, in ticks: 5, 6 and 13 for the hero. The hit test runs in the simulation with a
distance and an angle, never with the blade's mesh. Hold the blade and the target in a pose where
they visibly touch during the stop.

| Order | What                                     | Where                                                                |
| ----- | ---------------------------------------- | -------------------------------------------------------------------- |
| 1     | Contact pose                             | Simulation decides the tick, the view aims the hand at the hit point |
| 2     | Stop                                     | Simulation                                                           |
| 3     | Push, stagger, health                    | Simulation, starts when the stop ends                                |
| 4     | Sound                                    | View, on the first frame that shows the contact                      |
| 5     | Flash of the target, sparks at the point | View, on real time so that they keep moving during the stop          |
| 6     | Squash of the target                     | View                                                                 |
| 7     | Shake                                    | View, last and smallest                                              |

```js
// feel.js: hit weights, shake, squash. Durations of the simulation are in ticks, so a replay stays exact.
export const HITS = {
  // stop: ticks frozen. trauma: shake. push: m/s, travels push / 7 meters.
  tap: { stop: 0, trauma: 0.1, push: 2 },
  light: { stop: 3, trauma: 0.25, push: 5 },
  heavy: { stop: 6, trauma: 0.45, push: 10 },
  hurt: { stop: 6, trauma: 0.6, push: 8 },
  final: { stop: 9, trauma: 0.7, push: 12 },
};
// In the simulation: `if ( state.stop > 0 ) { state.stop --; holdPresses( input ); copyNowToPrevious(); return; }`
export const addStop = (state, ticks) => {
  state.stop = Math.max(state.stop, ticks);
}; // the longest wins, never the sum

// Time in an attack clip, in seconds, for the ticks spent in the attack. at: [tick, second] pairs in order, one of them the contact. ticks: blended between two ticks, like a position
export function clipTime(ticks, at) {
  let i = 1;
  while (i < at.length - 1 && ticks > at[i][0]) i++;
  const [a, s] = at[i - 1],
    [b, e] = at[i];
  return s + (e - s) * Math.min(1, Math.max(0, (ticks - a) / (b - a)));
}

export function createShake({ angle = 0.08, roll = 0.05, fade = 1.5, speed = 15 } = {}) {
  let trauma = 0,
    time = 0;
  const wave = (s) => (Math.sin(time * speed + s) + Math.sin(time * speed * 1.71 + s * 2.3) * 0.6) / 1.6;
  return {
    amount: 1, // player setting, 0 with reduced motion
    add(t) {
      trauma = Math.min(1, trauma + t);
    },
    get trauma() {
      return trauma;
    },
    apply(camera, dt) {
      // after the camera is placed, on rotation only
      time += dt;
      trauma = Math.max(0, trauma - fade * dt);
      const k = trauma * trauma * this.amount;
      if (k === 0) return;
      camera.rotateX(angle * k * wave(1));
      camera.rotateY(angle * k * wave(5));
      camera.rotateZ(roll * k * wave(9));
    },
  };
}

// A spring for scale: kick it at landing or on a hit, read `value` each frame. Volume is kept: y = 1 + v, x = z = 1 / sqrt( 1 + v ).
export function createSpring({ stiffness = 260, damping = 16 } = {}) {
  const s = {
    value: 0,
    speed: 0,
    kick(v) {
      s.speed += v;
    },
    update(dt) {
      for (let i = 0; i < 2; i++) {
        const h = dt / 2;
        s.speed += (-stiffness * s.value - damping * s.speed) * h;
        s.value += s.speed * h;
      }
      return s.value;
    },
    squash(object) {
      const y = Math.max(0.5, 1 + s.value),
        x = 1 / Math.sqrt(y);
      object.scale.set(x, y, x);
    },
  };
  return s;
}
```

```js
// sim.js: the stop, called by the tick() of loop-and-input.md. That tick has already copied now to previous for all of `drawn`:
// hero, opponents, platforms, props. If `drawn` lists only the hero, a moving enemy trembles between two positions during the stop.
const PRESSES = ['jumpPressed', 'swingPressed'];
function holdStill(input) {
  g.stop--;
  for (const k of PRESSES) g.kept[k] ||= input[k]; // presses wait for the end
}
function release(input) {
  const kept = g.kept;
  g.kept = {};
  return { ...input, ...Object.fromEntries(PRESSES.map((k) => [k, input[k] || !!kept[k]])) };
}
// on a hit
function strike(target, x, y, z, a) {
  addStop(g, HITS.heavy.stop);
  target.push.x = Math.sin(a) * HITS.heavy.push; target.push.z = Math.cos(a) * HITS.heavy.push;
  g.events.push({ type: 'hit', x, y, z, a, power: 'heavy' });
}
```

```js
// view.js
if (e.type === 'hit') {
  sound.play('heavy', { at: e }); sound.duck();
  shake.add(HITS[e.power].trauma);
  target.spring.kick(-7); // then each frame: spring.update(dt); spring.squash(target.mesh)
}
```

**The clip follows the ticks.** Take a clip whose blade meets the target at 0.65 s, and a simulation
that strikes at tick 5. Left on the frame time, the blade is 34 ticks late, and it goes on moving
during the stop. Compute its time from the ticks spent in the attack, blended like a position:

```js
// view.js. SWING: ticks of the simulation, seconds of the clip: start, contact, end of the active part, end
const SWING = [[0, 0.3], [5, 0.65], [11, 0.8], [24, 1.15]];
let act = null;
function driveSwing(alpha) { // before layers.update(dt, speed)
  if (!act) return;
  if (g.swing < 0) { act.t = act.to; act = null; return; } // over: it fades out
  const from = g.q.swing >= 0 && g.q.swing <= g.swing ? g.q.swing : 0;
  act.t = clipTime(from + (g.swing - from) * alpha, SWING);
}
// on the event 'swing': act = layers.play('slash', { rate: 0, to: 1.15 }); // Layers of scenario-threejs-characters
// bare mixer: action.reset().play(); action.paused = true; then action.time = the value of act.t, before mixer.update(dt)
```

The windup of the clip is played faster than it was made, 0.35 s in 5 ticks. If the windup then
looks clipped, start it later in the clip instead of playing it faster. Count `g.swing` from 0 at
the press to -1 at the end, in the simulation.

## Hit stop, measured

Frames that show the contact, by length of the stop:

| Stop    | 30 Hz | 60 Hz | 144 Hz   | Share of a fight at 2.5 hits per second |
| ------- | ----- | ----- | -------- | --------------------------------------- |
| 0       | 1     | 1     | 2 to 3   | 0%                                      |
| 3 ticks | 2     | 4     | 9 to 10  | 11%                                     |
| 6 ticks | 4     | 7     | 16 to 17 | 20%                                     |
| 9 ticks | 5     | 10    | 24       | 27%                                     |

- Count in ticks, so a replay stays exact.
- Without a stop, contact is on one frame at 60 Hz. That is why a hit without a stop looks like a
  miss.
- Working limit: keep less than a quarter of the fight frozen. Give the longest stop to the last hit
  only.
- Four targets in one swing with 6 ticks each: 20% when the longest wins, 50% when they add up.
- When the previous state is not copied, the blade goes back by up to 11.7 cm at 144 Hz. At 60 Hz it
  does not show, so it is easy to ship.

Presses made during the stop that still act afterward:

| Stop          | Input skipped | Buffer keeps running | Held to the end |
| ------------- | ------------- | -------------------- | --------------- |
| 3 and 6 ticks | 0%            | 100%                 | 100%            |
| 9 ticks       | 0%            | 67%                  | 100%            |
| 12 ticks      | 0%            | 50%                  | 100%            |

## Shake, measured at 1280 x 720 with a 55 degree lens

| Trauma | Picture moves by | Visible for |
| ------ | ---------------- | ----------- |
| 0.25   | 3 px             | 1 frame     |
| 0.45   | 11 px            | 150 ms      |
| 0.60   | 20 px            | 270 ms      |
| 1.00   | 56 px            | 550 ms      |

The force is trauma squared, so small hits stay small and several hits in a row build up. Below 0.3
it is hardly seen: leave it out, or use it for footsteps of something heavy. In racing and first
person, start from half of these values.

Shake the rotation. With 8 cm of position shake, an object at 3 m moves 18 px, at 6 m 9 px, at 30 m
2 px.

## Forgiveness, measured

A player aims for the right moment with an error of 60 ms (standard deviation).

| Window | Press at a ledge works | Press at landing works | Hero past the edge | Hero below the edge |
| ------ | ---------------------- | ---------------------- | ------------------ | ------------------- |
| 0      | 86%                    | 55%                    | 0                  | 0                   |
| 0.05 s | 98%                    | 87%                    | 0.26 m             | 3 cm                |
| 0.10 s | 99%                    | 97%                    | 0.52 m             | 13 cm               |
| 0.15 s | 100%                   | 99%                    | 0.78 m             | 28 cm               |

The round capsule already forgives part of a ledge. The buffer matters more than the coyote time,
and it costs nothing visually.

Other forgiveness, as working values: aim assist of 75 degrees within 4 m when a swing starts, 1.2 s
without damage after a hit, pickup radius of 0.95 m for an object of 0.4 m.

## Sound

```js
// sound.js: loads before the click, starts on it, limits voices, pans from the camera, ducks the music. bank: { name: { url | make( ctx ), gain, voices, range, bus } }
export function createSound(bank, { camera = null, muted = false } = {}) {
  let ctx = null;
  const buf = new Map(),
    live = new Map(),
    bus = {},
    last = {};
  const S = {
    ready: false,
    camera,
    get context() {
      return ctx;
    },
    played: 0,
    refused: 0,
  };
  // Fetch and decode before the click: an offline context needs no gesture. load() for all of the bank, load(['swing', 'hit']) for some. Each sound is made once
  const made = new Map();
  let maker = null;
  S.load = (names = Object.keys(bank)) =>
    Promise.all(
      names.map((n) => {
        if (!made.has(n))
          made.set(
            n,
            (async () => {
              const b = bank[n];
              maker ??= new OfflineAudioContext(1, 1, 48000);
              try {
                buf.set(n, b.url ? await maker.decodeAudioData(await (await fetch(b.url)).arrayBuffer()) : await b.make(maker));
              } catch (e) {
                console.warn('sound', n, e.message);
                made.delete(n); // the next load() tries again
              }
            })(),
          );
        return made.get(n);
      }),
    );
  // Call it inside the click of the start button. Resolves when the context runs: what load() has made can play. The rest of the bank follows by itself, then ready is true
  S.unlock = async () => {
    if (!ctx) {
      ctx = new AudioContext({ latencyHint: 'interactive' });
      const out = ctx.createDynamicsCompressor();
      bus.master = ctx.createGain();
      bus.master.gain.value = muted ? 0 : 0.9;
      bus.master.connect(out).connect(ctx.destination);
      for (const n of ['effects', 'music', 'ambience']) {
        bus[n] = ctx.createGain();
        bus[n].connect(bus.master);
      }
      for (const e of ['touchend', 'click', 'keydown'])
        addEventListener(e, () => {
          if (ctx.state !== 'running' && !document.hidden) ctx.resume();
        }); // whole session: a phone call interrupts it
      document.addEventListener('visibilitychange', () => {
        if (document.hidden) ctx.suspend();
        else ctx.resume();
      });
    }
    const rest = S.load().then(() => (S.ready = true));
    await ctx.resume();
    return { rest };
  };
  // after: seconds from now. at: world position. rate and gain vary a little so repeats do not sound like a machine.
  S.play = (name, { at = null, after = 0, gain = 1, rate = 1, loop = false, vary = 0.05 } = {}) => {
    const b = bank[name],
      data = buf.get(name);
    if (!b || !data || ctx?.state !== 'running') {
      S.refused++;
      return null;
    } // never queue on a sleeping context
    const now = ctx.currentTime;
    if (!loop && now - (last[name] ?? -1) < 0.03) return null;
    last[name] = now; // the same sound twice in two ticks only adds level
    const list = live.get(name) ?? [];
    live.set(name, list);
    if (list.length >= (b.voices ?? 4)) list.shift().stop();
    const src = ctx.createBufferSource(),
      g = ctx.createGain(),
      pan = ctx.createStereoPanner();
    src.buffer = data;
    src.loop = loop;
    src.playbackRate.value = rate * (1 + (Math.random() * 2 - 1) * vary);
    let level = gain * (b.gain ?? 1) * (1 - Math.random() * 0.2);
    if (at && S.camera) {
      const m = S.camera.matrixWorldInverse.elements,
        x = m[0] * at.x + m[4] * at.y + m[8] * at.z + m[12],
        y = m[1] * at.x + m[5] * at.y + m[9] * at.z + m[13],
        z = m[2] * at.x + m[6] * at.y + m[10] * at.z + m[14],
        d = Math.hypot(x, y, z),
        r = b.range ?? 9;
      level *= r / (r + Math.max(0, d - 4));
      pan.pan.value = Math.max(-0.8, Math.min(0.8, x / (d + 2)));
    }
    g.gain.value = level;
    src
      .connect(g)
      .connect(pan)
      .connect(bus[b.bus ?? 'effects']);
    src.start(now + after);
    S.played++;
    if (!loop) {
      list.push(src);
      src.onended = () => {
        const i = list.indexOf(src);
        if (i >= 0) list.splice(i, 1);
      };
    }
    return { source: src, gain: g.gain };
  };
  S.duck = (to = 0.35, hold = 0.25) => {
    if (!ctx) return;
    const t = ctx.currentTime;
    for (const n of ['music', 'ambience']) {
      const g = bus[n].gain;
      g.cancelScheduledValues(t);
      g.setTargetAtTime(to, t, 0.02);
      g.setTargetAtTime(1, t + hold, 0.25);
    }
  };
  S.mute = (on) => {
    muted = on;
    if (ctx) bus.master.gain.setTargetAtTime(on ? 0 : 0.9, ctx.currentTime, 0.02);
  };
  return S;
}
```

Give every sound a `make(ctx)` that returns a buffer, or a `url`. The game then has sound from the
first day, and each code-made sound can be replaced by a produced one without touching the game.

- **Loaded before the click.** `await sound.load(['swing', 'hit', 'jump'])` decodes without a
  gesture. `unlock()` in the click only starts the context, then loads the rest. A sound that is not
  loaded is refused, music too.
- **Same frame.** Play the impact when the view drains the event. `context.outputLatency` read 24 ms
  on the test laptop, more on Bluetooth: never add a delay of your own.
- **Whoosh** at the start of the swing, impact at the contact. The ear links them.
- **Trim** each file so that the attack is in its first 5 ms.
- **Voices:** 3 to 6 per sound, the oldest stops. The same sound twice within 30 ms only adds level.
- **Variation:** speed plus or minus 5%, level down by up to 20%.
- **Room:** lower music and ambience to 35% for a quarter of a second on big hits.
- **Silence** is part of it: a windup needs its own sound, so that players hear an attack from
  behind.

## Tuning order

1. Sound off, all effects off: is the contact pose clear on a still?
2. Stop only, 0 then 6 then 12 ticks. Choose between the two that feel closest.
3. Push, then sparks and flash.
4. Sound on, picture hidden: can one tell a light hit, a heavy hit, a blocked hit and damage
   received?
5. Shake last. Remove a third of what seemed right.
