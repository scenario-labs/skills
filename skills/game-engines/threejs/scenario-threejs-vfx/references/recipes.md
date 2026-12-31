# Recipes

Every common effect as one function, with the numbers that worked on a stone temple, by day and by
night. The code blocks of this file form one module when joined in order. The modules they use are
in [scripts/fx](../scripts/fx): copy that folder into the project, and point `fx/` at it in the
import map or the bundler.

Contents: [the kit](#the-kit), [fire](#fire-projectile-explosion-brazier),
[blade](#blade-trail-and-hit), [magic](#magic-cast-healing-portal),
[warning, beam, shield](#warning-zone-beam-shield), [storm](#lightning-and-splash), [dust](#dust),
[the target](#the-target-flash-burns-dissolve), [frame loop](#frame-loop).

| Module                     | Gives                                                                     | Use it for                         |
| -------------------------- | ------------------------------------------------------------------------- | ---------------------------------- |
| `sheets.js`                | Flipbook puffs: fire, smoke, dust. Lit, soft, drag, growth on a log curve | Everything with a volume           |
| `comet.js`                 | A projectile, head and tail in one distance field                         | Fireball, spell, arrow of light    |
| `streaks.js`               | Sparks, embers, drops, never under 1.3 pixel                              | What flies off                     |
| `debris.js`                | Solid chips with shadow, one bounce                                       | What breaks                        |
| `trails.js`                | Blade strip between two edges; ribbon that cannot twist                   | Weapons, missiles, dashes          |
| `lightning.js`             | Core, branches, halo and the stroke schedule                              | Bolt, arc, chain                   |
| `splash.js`                | Crown, drops, rings for the normal of the water                           | Water                              |
| `shocks.js`, `pipeline.js` | Waves in one pass, half-size smoke, its join, glow                        | The whole screen                   |
| `ground.js`                | Floor marks, wall marks, light pool                                       | What stays                         |
| `surface.js`               | Rim flash, burns on a moving skin, dissolve                               | The target                         |
| `shapes.js`                | Portal, healing veil, ring of signs, warning zone                         | Magic, area attacks                |
| `hold.js`                  | Beam and shield, held as long as needed                                   | Laser, channeled spell, protection |

Everything is a function of `fxTime`. So a paused, slowed or replayed game shows the right picture,
and a strip of any moment can be captured again.

## The kit

Created once, at load. Nothing is created during play: a new light or a new material costs a compile
in the middle of the fight.

```js
import * as THREE from 'three/webgpu';
import { fxNoise, fxTime, fxSun, fxSky, fxFog } from 'fx/core.js';
import { createSheet, loadSheet } from 'fx/sheets.js';
import { createStreaks } from 'fx/streaks.js';
import { createComets } from 'fx/comet.js';
import { createDebris } from 'fx/debris.js';
import { createBladeTrail, createRibbon } from 'fx/trails.js';
import { createLightning } from 'fx/lightning.js';
import { createSplash, createRipples } from 'fx/splash.js';
import { createShocks } from 'fx/shocks.js';
import { createFxPipeline } from 'fx/pipeline.js';
import { createGroundMarks, createFxLights, scorch } from 'fx/ground.js';
import { createPortal, createVeil, rune, zone } from 'fx/shapes.js';
import { createBeam, createShield } from 'fx/hold.js';

import { vec3, positionWorld, cameraViewMatrix } from 'three/tsl';

const v3 = (x, y, z) => new THREE.Vector3(x, y, z), spread = (rnd, k) => (rnd() - 0.5) * k;

// sun and sky: THREE.Color, the light received by smoke and dust. night: true lowers the lights of the effects. atOnce: explosions alive together, 10 on a desktop
// embers: true draws the sparks in the half-size pass, so that they can be in front of the smoke. They are softer there
export async function createFxKit({ renderer, scene, camera, sun, sky, sunDir, night = false, sheets = 'fx-sheets/', rnd = Math.random, atOnce = 3, embers = false }) {
  fxSun.value.copy(sun); fxSky.value.copy(sky);
  const noise = fxNoise(), shocks = createShocks(camera), pipe = createFxPipeline(renderer, scene, camera, { shocks, glow: night ? 0.38 : 0.22 });
  const sheet = async (name, options) => createSheet(pipe.heavy, { ...(await loadSheet(sheets + name)), noise, depth: pipe.depth, ...options }); // the scene of the half-size pass
  const [smoke, dust, flame, blast] = await Promise.all([sheet('smoke', { order: 9 }), sheet('dust', { order: 8, fade: 0.3, edge: 1.1 }), sheet('flame', { order: 10, fade: 0.06 }), sheet('explosion', { order: 12 })]);
  const drops = createStreaks(scene, { max: 700, water: true, order: 8 });
  const kit = { renderer, scene, camera, noise, night, rnd, sun: sun.clone(), shocks, pipe, smoke, dust, flame, blast, drops, sparks: createStreaks(embers ? pipe.heavy : scene, { max: 600 + 110 * atOnce, depth: embers ? pipe.depth : undefined }), comets: createComets(scene, { noise }), chips: createDebris(scene, { max: 24 * atOnce }), ripples: createRipples(),
    splashes: [0, 1].map(() => createSplash(scene, { noise, streaks: drops, sunDir })), bolt: createLightning(scene), lights: createFxLights(scene, { count: 3 }), veil: createVeil(scene, { noise }), portal: createPortal(scene, { noise }),
    scorches: createGroundMarks(scene, { max: Math.max(4, atOnce), paint: scorch(noise) }), runes: createGroundMarks(scene, { max: 1, paint: rune() }), healRing: createGroundMarks(scene, { max: 1, paint: rune({ color: [0.1, 0.9, 0.3], signs: 6 }) }),
    zones: createGroundMarks(scene, { max: 4, paint: zone() }), cones: createGroundMarks(scene, { max: 2, paint: zone({ angle: 60 }) }), beam: createBeam(scene, { noise }), shield: createShield(scene, { noise }) };
  // 1: all flashes. 0.25: weak lamps, one stroke per bolt, waves that hardly show. Give it to the options menu of the game
  kit.setFlashes = (k) => { kit.flashes = k; kit.power = (night ? 1 : 3.8) * k; }; // 3.8: an effect light must beat the sun by day
  kit.setFlashes(matchMedia('(prefers-reduced-motion: reduce)').matches ? 0.25 : 1);
  return kit;
}

// n sparks from one point. push: a direction the hit gives them. Speeds follow r squared: most are slow, a few go far
function burst(kit, at, n, { now, speed = 8, life = 0.5, push = [0, 0, 0], color, width = 0.006, floor = 0 }) {
  const { rnd, sparks } = kit;
  for (let i = 0; i < n; i++) {
    const a = rnd() * 6.283, e = spread(rnd, 2.4), s = speed * (0.35 + 1.1 * rnd() ** 2);
    sparks.spawn({ at, vel: [Math.cos(a) * Math.cos(e) * s + push[0], Math.sin(e) * s + push[1], Math.sin(a) * Math.cos(e) * s + push[2]], now: now + rnd() * 0.015, life: life * (0.4 + rnd()), width: width * (1 + 1.5 * rnd()), stretch: 0.03, floor: floor + 0.01, color, drag: 2 });
  }
}
```

- **Pools.** `atOnce` sizes chips, scorches and sparks. The sheets hold 128 puffs each, enough for
  ten explosions. The shock pass draws 12 waves.
- **One of each.** Bolt, portal, veil, cast circle, healing ring, beam and shield exist once: a
  second strike replaces the first. For two at the same time, create a second module and keep its
  state beside the first. Splashes: two.
- **Fog.** `drawFx` reads `scene.fog`. The fog color is multiplied by the opacity and mixed in, in
  both passes.

## Fire: projectile, explosion, brazier

The projectile and its tail are one shape, so there is no joint. A separate head sprite over a
ribbon shows a bright diamond where they overlap.

```js
// Returns the moment of the impact. The caller plays explosion() there
export function fireball(kit, { from, to, now, speed = 14, arc = 5, radius = 0.19 }) {
  const flight = from.distanceTo(to) / speed, vel = to.clone().sub(from).divideScalar(flight); vel.y += 0.5 * arc * flight;
  kit.comets.spawn({ from, vel, flight, now, radius, tail: 0.15, gravity: arc });
  burst(kit, from, 16, { now, speed: 5, life: 0.25, push: [vel.x * 0.2, 0, vel.z * 0.2] });
  kit.lights.fire({ at: from, now, peak: 8 * kit.power, life: 0.3 });
  return now + flight;
}

// away: unit vector from the target to the attacker. The volume grows on that side and leaves the target's outline alone
export function explosion(kit, { at, away = v3(0, 0, 1), now, size = 1, ground = 0, solid = true }) {
  const { rnd } = kit, p = (k, y, side) => at.clone().addScaledVector(away, k * size).add(v3(away.z * side * size, y * size, -away.x * side * size));
  // one main blast, then smaller ones BORN INSIDE it and pushed out: no lone ball at the start, no round outline at the end
  for (const [k, y, side, s0, s1, delay, life] of [[-0.05, 0, 0.1, 0.5, 1.45, 0, 0.82], [0.3, -0.26, 0.25, 0.22, 1.05, 0.035, 0.66], [0.12, 0.34, -0.15, 0.22, 1.1, 0.045, 0.72], [0.45, 0.08, -0.1, 0.2, 0.85, 0.06, 0.6]]) {
    const q = p(k, y, side), d = q.clone().sub(at);
    kit.blast.spawn({ at: q, vel: [d.x * 6, d.y * 6, d.z * 6], now, delay, life, size: [s0 * size, s1 * size], drag: 5, rise: 0.12, seed: rnd(), heat: 1.08, tint: [0.26, 0.235, 0.22], turn: spread(rnd, 0.5) });
  }
  for (let i = 0; i < 5; i++) { const q = p(0.3 + spread(rnd, 0.6), 0.1 + rnd() * 0.5, spread(rnd, 0.6)); kit.smoke.spawn({ at: q, vel: [away.x * 0.6 + spread(rnd, 1.6), 0.5 + rnd() * 0.7, away.z * 0.6 + spread(rnd, 1.6)], now, delay: 0.2 + i * 0.05, life: 0.7 + rnd() * 0.35, size: [0.35 * size, 1.05 * size], drag: 2.5, rise: 0.3, seed: rnd(), heat: 0, tint: [0.3, 0.28, 0.265], opacity: 0.5, turn: spread(rnd, 0.5) }); }
  burst(kit, at, 110, { now, speed: 13, life: 0.55, push: [away.x * 1.5, 0, away.z * 1.5], floor: ground });
  kit.shocks.fire({ at, now, radius: 3.2 * size, life: 0.42, strength: 0.022 * kit.flashes });
  kit.lights.fire({ at: p(0.5, 0.1, 0), now, peak: 28 * kit.power * size * size, life: 0.7 });
  if (solid) for (let i = 0; i < 24; i++) { const a = rnd() * 6.283, s = 2 + 4.5 * rnd(); kit.chips.spawn({ at, vel: [Math.cos(a) * s, 1.5 + 4 * rnd(), Math.sin(a) * s], now, size: 0.014 + 0.036 * rnd() ** 2, floor: ground, life: 2.6 }); }
  if (at.y - ground < 2 * size) { kit.scorches.put({ at: v3(at.x, ground, at.z), radius: 1.05 * size, life: 7, now: now + 0.02 }); dustRing(kit, { at: v3(at.x, ground, at.z), now: now + 0.02, speed: 3.4 }); }
}

// life: seconds, or a very large number for a fire that never stops
export const brazier = (kit, { at, now, size = 0.95, life = 1e5 }) => kit.flame.spawn({ at, now, life, size: [size, size], drag: 0, cover: kit.night ? 0.2 : 0.6, heat: 1.05 });
```

## Blade: trail and hit

Give the two ends of the edge once per frame. `gate` is 1 inside the strike window of the clip only.
The recovery of a sword is as fast as the cut, and an open gate draws a bigger arc after the hit
than before it.

```js
export const createSwing = (kit, color = kit.night ? [0.55, 1.35, 2.6] : [1.1, 2.4, 4.2]) => createBladeTrail(kit.scene, { noise: kit.noise, color, cover: kit.night ? 0.15 : 0.35 });
// each frame: swing.push(hilt, tip, now, inStrikeWindow ? 1 : 0); swing.update(now);

// along: unit vector, the way the blade goes. force 1 is a light hit, 1.5 a heavy one
export function hit(kit, { at, along, now, force = 1 }) {
  const { rnd } = kit, push = [along.x * 2.5 * force, along.y * 2.5 * force, along.z * 2.5 * force];
  // a star of uneven rays, 0.1 s: this is the shape the eye keeps from the hit
  for (let i = 0; i < 11; i++) { const a = ((i + rnd() * 0.8) / 11) * 6.283, s = (5 + 17 * rnd() ** 2) * force, right = v3().setFromMatrixColumn(kit.camera.matrixWorld, 0), up = v3().setFromMatrixColumn(kit.camera.matrixWorld, 1), d = right.multiplyScalar(Math.cos(a) * s).addScaledVector(up, Math.sin(a) * s); kit.sparks.spawn({ at, vel: d.toArray(), now: now - 0.012, life: 0.1 + 0.03 * rnd(), width: 0.014 * force, stretch: 0.026, gravity: 0, drag: 6, color: [7, 5, 3] }); }
  burst(kit, at, Math.round(46 * force), { now, speed: 9 * force, life: 0.32, push, color: [6, 3.4, 1.1] });
  kit.smoke.spawn({ at, vel: push, now: now + 0.02, life: 0.55, size: [0.15, 0.55], drag: 4, heat: 0, tint: [0.33, 0.28, 0.225], opacity: 0.55 });
  kit.lights.fire({ at: at.clone().addScaledVector(v3().setFromMatrixColumn(kit.camera.matrixWorld, 2), 0.5), color: 0xffd0a0, now, peak: 4.5 * kit.power, life: 0.16 });
  if (force > 1.2) kit.shocks.fire({ at, now, radius: 1.5, life: 0.28, strength: 0.012 * kit.flashes, width: 0.2 });
}
```

## Magic: cast, healing, portal

A cast is read before it hurts. Its light and its motes go **toward** the hand, its circle closes,
and both stop dead on the frame of the release.

```js
// hand: function of time that gives the world position of the hand. Read it from the clip, ahead of time
export function cast(kit, { hand, feet, now, charge = 1.25, color = [4.5, 1.7, 0.3], motes = 90 }) {
  const { rnd } = kit; kit.runes.put({ at: feet, radius: 1.25, life: charge + 0.08, now });
  for (let i = 0; i < motes; i++) { const born = now + charge * (i / motes) ** 0.7, life = 0.38 - 0.12 * (i / motes), end = hand(Math.min(now + charge, born + life)), d = v3(spread(rnd, 2), spread(rnd, 2) + 0.3, spread(rnd, 2)).normalize().multiplyScalar(0.7 + rnd() * 0.7);
    if (born + life < now + charge + 0.03) kit.sparks.spawn({ at: end.clone().add(d), vel: d.multiplyScalar(-1 / life).toArray(), now: born, life, width: 0.006 + rnd() * 0.006, stretch: 0.05, gravity: 0, drag: 0, color }); }
}

// Up, slow, rounded, green: the opposite of a hit in every property. Never a flash on the whole body
export function heal(kit, { feet, now, life = 1.4, tall = 1.8 }) {
  const { rnd } = kit; kit.healRing.put({ at: feet, radius: 0.95, life, now }); kit.veil.mesh.position.copy(feet); kit.veil.mesh.scale.y = tall / 2; kit.healing = { now, life };
  for (let i = 0; i < 46; i++) { const a = rnd() * 6.283, r = 0.35 + rnd() * 0.4; kit.sparks.spawn({ at: v3(feet.x + Math.cos(a) * r, feet.y + rnd() * 0.5, feet.z + Math.sin(a) * r), vel: [0, 0.7 + rnd() * 1.1, 0], now: now + rnd() * life * 0.7, life: 0.5 + rnd() * 0.5, width: 0.008 + 0.008 * rnd(), stretch: 0.02, gravity: -0.4, drag: 0.6, color: [0.5, 3.4, 1.1] }); }
  kit.lights.fire({ at: v3(feet.x, feet.y + 0.95, feet.z), color: 0x59ff9a, now, peak: 2.2 * kit.power, hold: life * 0.6, life: life * 0.4 });
}

// facing: unit vector the portal looks at. The sparks leave along the tangent of the rim, the way it turns
export function openPortal(kit, { at, facing, now, life = 3 }) {
  const { mesh, radius } = kit.portal, { rnd } = kit; mesh.position.copy(at); mesh.lookAt(at.clone().add(facing)); mesh.updateMatrixWorld(); kit.gate = { now, life };
  const x = v3().setFromMatrixColumn(mesh.matrixWorld, 0).normalize(), k = mesh.scale.y / mesh.scale.x;
  // 60 sparks per second, 8 s of them at most: the pool is shared
  for (let i = 0; i < 60 * Math.min(life, 8); i++) { const born = rnd() ** 1.6 * (life - 0.4), a = rnd() * 6.283, c = Math.cos(a), s = Math.sin(a), v = 1.2 + 2.2 * rnd(), r = radius * Math.min(1, born / 0.3 + 0.2);
    kit.sparks.spawn({ at: at.clone().addScaledVector(x, c * r).add(v3(0, s * r * k, 0)), vel: [(-s * v + c * 0.6) * x.x + facing.x * rnd(), c * v + s * 0.6, (-s * v + c * 0.6) * x.z + facing.z * rnd()], now: now + born, life: 0.3 + 0.4 * rnd(), width: 0.005 + 0.007 * rnd(), stretch: 0.045, gravity: 2.5, floor: at.y - mesh.scale.y * 0.36, color: [1.1, 2.4, 7] }); }
  kit.lights.fire({ at: at.clone().addScaledVector(facing, 0.7), color: 0x6fa8ff, now, peak: 16 * kit.power, hold: life - 0.25, life: 0.25 });
}
```

## Warning zone, beam, shield

An area attack is announced on the ground. The edge of the zone is the radius of the damage test,
and its fill arrives when the blow does: take both numbers from the game code.

```js
// Returns the moment of the blow. turn: Math.atan2(direction.x, direction.z), for a cone of 60 degrees
export function warn(kit, { at, radius, now, lead = 1.2, turn = 0, cone = false }) { (cone ? kit.cones : kit.zones).put({ at, radius, life: lead, turn, now }); return now + lead; }

// Call it at each frame until it returns 0. since: start of the beam. until: the release, Infinity while the button is held. The contact point may move
export function beam(kit, { from, to, now, since, until = Infinity }) {
  const power = kit.beam.at(now, from, to, since, until), back = from.clone().sub(to).normalize();
  if (power > 0) kit.lights.fire({ key: 'beam', at: to.clone().addScaledVector(back, 0.4), color: 0x6fa8ff, now, peak: 16 * kit.power * power, life: 0.08 }); // one lamp, moved
  if (power > 0.5 && !(now < kit.nextSpark)) {
    kit.nextSpark = now + 0.03; burst(kit, to, 3, { now, speed: 6, life: 0.3, push: back.clone().multiplyScalar(2).toArray(), color: [1.4, 2.8, 7] });
  }
  return power;
}

// Each frame too. A blow calls kit.shield.hit(point, now): the ring starts there
export function shield(kit, { at, now, since, until = Infinity }) { kit.shield.mesh.position.copy(at); return kit.shield.at(now, since, until); }
```

A beam that starts again at each frame, or whose brightness jumps, reads as a fault. Only the noise
inside it moves. Beam, shield and lamp depend on the time alone. The sparks are sent while the beam
is held: after a jump in time, set `kit.nextSpark = 0` and call `beam()` again from its start.

## Lightning and splash

The bolt is called 60 ms before it hurts: a thin leader goes down, then the first stroke, then two
weaker ones on **new** paths. Never move one path into the next.

```js
// Returns the moment of the first stroke. seed: any number, one per strike
export function strike(kit, { from, to, now, seed = 1, water = null }) {
  const at = now + 0.06; kit.striking = { from, to, now, seed };
  burst(kit, to, 60, { now: at, speed: 9, life: 0.35, color: [2.4, 3.6, 7], floor: water ?? 0 });
  kit.lights.fire({ at: v3(to.x, Math.max(1.6, to.y * 0.8), to.z).addScaledVector(v3().setFromMatrixColumn(kit.camera.matrixWorld, 2), 2), color: 0xa8c4ff, now: at, peak: 50 * kit.power, life: 0.5 });
  kit.shocks.fire({ at: v3(to.x, (water ?? 0) + 0.9, to.z), now: at, radius: 4.2, life: 0.5, strength: 0.026 * kit.flashes, width: 0.45 });
  if (water !== null) splash(kit, { at: v3(to.x, water, to.z), now: at + 0.02, radius: 0.74, up: 3.7, out: 1.9, drops: 210 });
  return at;
}

// up in m/s decides everything: height is up squared / 19.6, and the crown falls back after up / 4.9 seconds
let nextSplash = 0;
export function splash(kit, { at, now, radius = 0.5, up = 3, out = 1.3, drops = 90 }) {
  kit.splashes[nextSplash++ % kit.splashes.length].fire({ at, now, radius, up, out, drops, rnd: kit.rnd });
  kit.ripples.drop(at.x, at.z, up / 3, now);
  for (let i = 0; i < 10; i++) kit.ripples.drop(at.x + spread(kit.rnd, radius * 6), at.z + spread(kit.rnd, radius * 5), 0.2, now + 0.6 * (up / 3) + kit.rnd() * 0.5); // the drops come back down
}
```

The water adds the rings to its normal. The slope is in world space, so go from world to view.
`transformNormalToView()` starts from the space of the mesh, and is wrong on a plane laid flat by a
rotation.

```js
export const rippledNormal = (kit) => { const s = kit.ripples.slope(positionWorld.xz); return cameraViewMatrix.transformDirection(vec3(s.x.negate(), 1, s.y.negate()).normalize()); }; // water.normalNode = rippledNormal(kit). s.z is foam
```

## Dust

Many low, wide, half-transparent puffs. A few opaque ones look like cotton, especially in the sun.

```js
export function dustRing(kit, { at, now, speed = 2.5, count = 9, size = 1 }) {
  const { rnd } = kit;
  for (let i = 0; i < count; i++) { const a = (i + rnd() * 0.6) / count * 6.283; kit.dust.spawn({ at: v3(at.x + Math.cos(a) * 0.5 * size, at.y, at.z + Math.sin(a) * 0.5 * size), vel: [Math.cos(a) * speed, 0, Math.sin(a) * speed], now, life: 0.95 + rnd() * 0.3, size: [0.34 * size, 1.25 * size], drag: 3, seed: rnd(), heat: 0, tint: [0.33, 0.28, 0.225], opacity: 0.6 }); }
}
// one foot on the ground during a dash: against the motion, small, gone in 0.75 s
export const step = (kit, { at, now, back = [-1.2, 0, 0] }) => kit.dust.spawn({ at, vel: [back[0], 0, back[2] + spread(kit.rnd, 0.8)], now, life: 0.75, size: [0.16, 0.62], seed: kit.rnd(), heat: 0, tint: [0.33, 0.28, 0.225], opacity: 0.6 });
```

## The target: flash, burns, dissolve

`fxSurface(root, { noise })` from `surface.js` patches the materials once, at load. Then everything
is a uniform:

| Call                                                          | Effect                                                                   |
| ------------------------------------------------------------- | ------------------------------------------------------------------------ |
| `skin.flash.value = 0.9 * Math.exp(-(now - hit) / 0.09)`      | The rim lights up, the body keeps its values                             |
| `skin.burn(point, 0.5)`                                       | A burn at this world point, stored on the bind pose: it follows the skin |
| `skin.heat.value` from 1 to 0 in 1.6 s                        | The burns cool down                                                      |
| `skin.span.value.set(feetY, headY)`, `skin.gone.value` 0 to 1 | Dissolve from the top, hot edge, shadow included                         |

`ashes` starts each ember at the moment the edge of the dissolve reaches its point on the skin.

```js
// Call it once, with the target in the pose it dies in. start and life: those of the ramp given to skin.gone
export function ashes(kit, { skin, start, life = 1.15, count = 330 }) {
  const { rnd } = kit, mesh = skin.meshes[0], n = mesh.geometry.attributes.position.count, p = v3(), { x: low, y: high } = skin.span.value;
  for (let i = 0; i < count; i++) { mesh.getVertexPosition((rnd() * n) | 0, p).applyMatrix4(mesh.matrixWorld); const h = Math.min(1, Math.max(0, (p.y - low) / (high - low))), reached = Math.max(0, 1 - h * 0.62 - 0.19) / 1.08;
    kit.sparks.spawn({ at: p, vel: [spread(rnd, 0.7) - 0.25, 0.5 + rnd() * 1.1, spread(rnd, 0.7)], now: start + 0.05 + reached * life + rnd() * 0.05, life: 0.6 + rnd() * 0.7, width: 0.006 + 0.009 * rnd(), stretch: 0.035, gravity: -0.5, drag: 0.8, color: [5, 1.9, 0.3] }); }
}
```

## Frame loop

```js
// now: game time in seconds. It stops during a hit stop; camera shake and the interface run on real time
export function drawFx(kit, now) {
  fxTime.value = now; fxFog(kit.scene.fog); kit.shocks.update(now); kit.ripples.update(now); kit.lights.update(now);
  for (const marks of [kit.scorches, kit.runes, kit.healRing, kit.zones, kit.cones]) marks.update(now);
  const s = kit.striking, g = kit.gate, h = kit.healing;
  const flash = s ? kit.bolt.at(now - s.now, s.from, s.to, s.seed, kit.flashes < 1 ? 1 : 3) * kit.flashes : 0; // 0 to 1: give it to a cool directional light: 1.7 at its peak by night, 2.2 by day
  fxSun.value.copy(kit.sun); fxSun.value.r += flash * 0.8; fxSun.value.g += flash; fxSun.value.b += flash * 1.5; // the bolt also lights the smoke and the water, which no lamp reaches
  kit.portal.at(g ? now - g.now : -1, g ? g.life : 1); kit.veil.at(h ? (now - h.now) / h.life : 0);
  kit.pipe.render(); return flash;
}
```
