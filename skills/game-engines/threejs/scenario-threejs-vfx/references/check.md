# Check an effect

Contents: [readability](#readability), [the probe](#the-probe),
[overdraw and copies](#overdraw-and-copies), [strips](#strips),
[what to look for](#what-to-look-for).

## Readability

The question is whether the player still sees the target. `fx_read.mjs` answers with the share of
the outline that stays visible.

```bash
node scripts/fx_read.mjs fight.html --event impact --at 0,.05,.1,.2,.4 --out shots/read --overdraw
```

At each time it draws the same frame three times: with the effect, without it, and a mask of the
target. Along the outline it compares a patch 3 to 7 pixels inside with one 3 to 7 pixels outside,
in Lab. A point counts as visible when the difference is 12 or more (`--min`).

| Column     | Meaning                                                                    | Want                                                          |
| ---------- | -------------------------------------------------------------------------- | ------------------------------------------------------------- |
| `kept`     | Points visible without the effect that stay visible with it                | Never under 50% for more than 50 ms, 70% or more from +100 ms |
| `covers`   | Share of the target the effect changes. At night the lamp alone gives 100% | Information only                                              |
| `burnt`    | Share of the target that is pure white                                     | Under 5%                                                      |
| `screen`   | Share of the screen the effect changes. At night the lamp counts here too  | Information only                                              |
| `contrast` | Average change of color where the effect is, in Lab                        | 15 or more, by day too                                        |
| `white`    | Share of the effect that is pure white                                     | Under 3%, and only at the impact                              |

Only `kept` decides the exit code: 0 pass, 1 fail, 2 error. A time at which the target is off
screen, or does not separate from the set even without the effect, is an error. Run it on the
brightest and on the darkest set.

Values from the test fight, lowest over the 5 times:

| Case                                           | `kept`   | Verdict |
| ---------------------------------------------- | -------- | ------- |
| Explosion at night, WebGPU and fallback        | 87%, 89% | pass    |
| Explosion by day                               | 79%      | pass    |
| Lightning at night                             | 80%      | pass    |
| Heavy cut by day                               | 83%      | pass    |
| Same explosion, volumes placed over the target | 39%      | fail    |

When it fails, change one thing at a time: move the volume to the attacker's side, dim the lamp,
delay the smoke, shorten the fire, then make it smaller.

## The probe

The page gives the script what it needs. Test build only.

```js
import { createProbe } from './fx/probe.js'; // scripts/fx, copied beside this file
const probe = createProbe({ renderer, scene, camera, target: enemy, effects: [...effectMeshes, pipe.heavy],
  quiet: () => { lights.pool.forEach(({ l }) => (l.intensity = 0)); skin.flash.value = 0; shocks.count.value = 0; } });

async function seek(t) { placeEverything(t); drawFxState(t); probe.before(); pipe.render(); probe.after(); }
window.__TJ_APP = { ready: true, seek, events: { impact: 2.12 }, fx: probe, renderer, scene, camera };
```

- `effects` lists every mesh, group or extra scene of the effects. `quiet` zeroes what is not a
  mesh: lamps, rim flash, waves, and the flash of a bolt.
- Forget one and the picture "without" still contains it. The first thing to check in `--out` is
  that this picture is clean.
- Set `window.__TJ_APP = { ready: false }` in the first script of the page. The noise and the first
  textures draw before the set exists, and a tool may measure an empty scene.
- Draw inside `requestAnimationFrame` or `setAnimationLoop`, before any `await`. A draw after an
  `await` is outside the frame, and `tj.mjs measure` does not see it.

## Overdraw and copies

`--overdraw` draws each layer as 1/64 of red and reads the sum. The test fight stays between 0.3 and
2 layers on average, with 40 on the worst pixel for one frame of sparks. Ten explosions at once make
6.4 on average.

| Reading                                | Comfortable | Act     |
| -------------------------------------- | ----------- | ------- |
| Mean layers per pixel over the screen  | under 3     | over 6  |
| Worst pixel, during more than 3 frames | under 25    | over 40 |

`tj.mjs measure page.html` gives `screenCopies` and `depthCopies` per frame. Want one depth copy and
one picture copy per pass that shows effects. A mirror is a pass too, and doubles both.

## Strips

One frame tells nothing about an effect. Capture 8 to 12 frames from the event, look at the strip,
then open the impact frame at full size.

```bash
node tj.mjs capture fight.html --event impact --at -0.3,-0.06,0,0.017,0.05,0.1,0.2,0.35,0.6,1,1.6 --out shots/
node tj.mjs seek fight.html --at 1.9,3.2,5.7 --out shots/   # same time, two orders: 0 pixels must change
```

`tj.mjs` is in `scenario-threejs-expert`.

## What to look for

| Look for                          | Bad looks like                                       |
| --------------------------------- | ---------------------------------------------------- |
| Each phase named from one frame   | Charge and flight are the same glow                  |
| The impact is the strongest frame | The projectile was already white                     |
| One outline when squinting        | A cloud of equal specks                              |
| The set is lit and marked         | Bright fire, unlit wall                              |
| Contact with the floor            | A straight line where a puff meets it                |
| Embers in and out of the smoke    | All sparks in front, or all behind: `embers: true`   |
| Joints between layers             | A bright diamond between head and trail              |
| Repeats                           | The same tongue twice, petals of a flower            |
| The end                           | Even gray haze, or an effect that stops in one frame |
| Bright set                        | Effect gone, dust like cotton                        |
| Silhouette of the target          | A flat white figure                                  |
| Edges, on the fallback            | Black dots along trails and rims                     |

List what a player or a client would point out, correct in one or two rounds, keep the best.
