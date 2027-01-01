---
name: scenario-threejs-games
description: Use when building or fixing a playable game in three.js, such as third person, first person, top down, platformer, racing, arena, survival or a playable ad. Covers the game loop, physics with Rapier or three-mesh-bvh, a character controller, stairs, slopes, moving and one-way platforms, a follow camera that enters walls, keyboard, touch joystick and gamepad, game feel (hit stop, screen shake, knockback, coyote time, jump buffer), enemies that chase, pathfinding, sound that never starts, saves, and a bot that plays the level. Symptoms include a game that runs faster on a 144 Hz screen, jitter, a jump that is sometimes ignored, a hero that slides off a platform or sticks on flat ground, enemies that orbit the player, hits without weight, a few fps with many props, a level that cannot be finished, or "make it fun" and "test my game".
license: MIT
---

# Three.js Games

An expert game is two programs. A simulation takes a state and an input, moves in constant ticks,
and knows nothing about pictures. A view draws between two ticks. That split makes the game
identical on every screen, and lets a bot play it hundreds of times before a person does. "It feels
wrong" then becomes a number to change.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## 1. Decide first

| Question                                                                 | Default                                                                              |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------ |
| One sentence: what does the player do, what stops them, how does it end? | One verb beyond walking, one opponent, a win and two ways to lose                    |
| Which view?                                                              | Third person. First person for exploration, top down for crowds, racing for vehicles |
| Which devices?                                                           | Keyboard, touch and gamepad from the first hour. Portrait phone included             |
| How long is a game?                                                      | 1 to 3 minutes, restart in under a second, no menu before play                       |
| What is seeded?                                                          | Everything random in the simulation. Nothing else                                    |
| How is it delivered?                                                     | A static folder. One HTML file for a playable ad                                     |
| Several players over a network?                                          | Not covered here. See section 7 before the first line of code                        |

Then pick how bodies meet the world:

| What moves                                                   | Use                                                                                                             |
| ------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------- |
| A hero on stairs, slopes and moving platforms, props to push | Rapier with the kinematic capsule: [references/movement.md](references/movement.md)                             |
| A hero on one static mesh, nothing to push                   | The three-mesh-bvh capsule in the same file. Stairs: a hidden ramp as collider. No moving platforms             |
| Stacks, joints, ragdolls                                     | Rapier dynamic bodies                                                                                           |
| A car on a closed road, rivals                               | No engine: speed along, speed across, distance to the center line: [references/racing.md](references/racing.md) |

## 2. Workflow

Each step ends with its gate. Keep every gate running until the end.

1. **Split the program.** `level.js` holds every position in meters. `sim.js` exports `reset(seed)`,
   `tick(input)` and `state()`, and imports no DOM and no three.js. `view.js` only reads. Code:
   [references/loop-and-input.md](references/loop-and-input.md). _Gate: the simulation runs in
   Node._
2. **Loop and input.** Ticks of 1/60 s, at most five per frame, input read inside the tick,
   positions drawn between the last two ticks. Every press is kept until a tick has read it. _Gate:
   the recorded inputs of a game, played back, give the same state hash. A 5 ms tap makes a jump._
3. **Movement in the real level.** Tune with the camera on and no art. Stairs, slopes, platforms and
   narrow doors sit at real sizes from the start. A level made in Blender: name its colliders and
   markers, then `node scripts/level_json.mjs level.glb`. _Gate: 100 random runs on a flat floor
   without a stalled tick. Every step height and platform is crossed._
4. **Bots.** Write one that wins and one per way to lose, before any enemy looks good. Run
   [`scripts/playtest.mjs`](scripts/playtest.mjs). _Gate: each ending is reached, with its reason._
5. **Opponent.** Walk grid baked from the same colliders, flow field, steering, senses, states:
   [references/opponents.md](references/opponents.md). _Gate: a careful bot wins at least 90% of
   seeds. A reckless one loses hearts._
6. **Camera.** One of the four in [references/cameras.md](references/cameras.md). _Gate: captures in
   the narrowest corridor, under the lowest ceiling and in the biggest fight. The hero and the
   threat are both visible._
7. **Set, light, characters.** Load `scenario-threejs-look` and `scenario-threejs-worlds`. Collision
   keeps its simple shapes. _Gate: at a squint the hero, the danger and the goal are found within
   one second._
8. **Feel and sound.** Contact frame first, then stop, push, flash, sound, shake last:
   [references/feel.md](references/feel.md). _Gate: a contact sheet of the ticks around a hit shows
   weapon and target touching, then a clear change._
9. **Prove it.** Real page, desktop and phone profiles, then the shipped build:
   [references/playtest.md](references/playtest.md). _Gate: `playtest.mjs` passes. A fresh agent,
   given only the URL and the goal, finishes the game or says what stopped it._

```bash
node scripts/playtest.mjs game/playtest-sim.mjs --seeds 40           # simulation alone, in Node
node scripts/playtest.mjs game/index.html --profile phone --out out  # real page: touch, restarts, stall, capture
```

The script imports the toolkit of `scenario-threejs-expert`. Set `TJ_LIB` to its `tj_lib.mjs` when
the two skills are not side by side.

## 3. Numbers

**Measured** values come from tests on three.js r188 and Rapier 0.21. **Working** values were tuned
with bots and captures in a finished game: start there, then tune by hand.

| What                         | Value                                                                                        | Kind     |
| ---------------------------- | -------------------------------------------------------------------------------------------- | -------- |
| Capsule                      | radius 0.3 m, half height 0.5 m, offset 0.02 m. The feet float 2 cm: lower the model by that | Measured |
| Autostep, snap to ground     | 0.35 m high and 0.2 m deep, 0.3 m                                                            | Measured |
| Climb limit                  | 50 degrees: 45 is climbed, 55 is refused                                                     | Measured |
| Vertical speed on the ground | 0. A constant downward pull makes the hero stall on flat ground                              | Measured |
| Jump                         | gravity 25 m/s², launch 8 m/s: 1.37 m held, 0.43 m tapped                                    | Measured |
| Jump buffer                  | 0.10 s: with a timing error of 60 ms, landing presses that work go from 55% to 97%           | Measured |
| Coyote time                  | 0.10 s: presses at the edge go from 86% to 99%. The hero is then 0.52 m past the edge        | Measured |
| Hit stop                     | light 3 ticks, heavy 6, last hit 9                                                           | Working  |
| Share of the fight frozen    | 11%, 20%, 27% for 3, 6, 9 ticks at 2.5 hits per second                                       | Measured |
| Shake by trauma              | 0.25 moves the picture 3 px, 0.45 moves it 11 px, 1 moves it 56 px, at 720p                  | Measured |
| Knockback                    | 5 to 12 m/s with decay 7 per second: it travels speed / 7 meters                             | Working  |
| Enemy windup                 | 0.45 s with a visible sector, aim locked for the last 40%                                    | Working  |
| Boom camera                  | 6 m, ball of 0.25 m, in at once, out at 5 per second                                         | Working  |

Costs are per tick and were measured on a laptop. Measure yours.

| What                                                              | Cost                    |
| ----------------------------------------------------------------- | ----------------------- |
| Hero on a fixed mesh of 5,000 or 500,000 triangles                | 0.02 ms, 0.26 ms        |
| 60 moving props: boxes, 40-point hulls, meshes of 2,304 triangles | 0.05 ms, 0.28 ms, 15 ms |
| 200 or 1,000 opponents steering on one flow field                 | 0.27 ms, 1.9 ms         |

A detailed static level can be its own collider. A moving mesh collider is the most expensive
mistake here.

## 4. What goes wrong

Silent failures first: nothing in the console.

| Seen                                           | Cause                                                       | Fix                                                                          |
| ---------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Faster on a 144 Hz screen                      | One step per frame                                          | The loop of step 2                                                           |
| Same seed, different game                      | `Math.random`, a clock, or a world kept from the last game  | One seeded generator, new physics world at each reset                        |
| Jump ignored now and then                      | The tap fell between two ticks, or came just before landing | Latch the press, 0.10 s buffer                                               |
| Presses lost during hit stop                   | The freeze skips the input                                  | Hold them until the stop ends                                                |
| Weapon jumps backward in a freeze, above 60 Hz | The view still blends from the old state                    | Copy the current state to the previous one at each frozen tick               |
| Hero slides off a moving deck                  | The controller ignores the platform's own movement          | Second sweep with the platform's displacement                                |
| Jump from a moving deck falls short            | Platform speed dropped at takeoff                           | Keep it in the air: 3.2 m of difference at 3 m/s                             |
| Blocked by a 5 cm edge from a bobbing deck     | Autostep fails on a moving support                          | The `stepUp` probe in the character code                                     |
| Hero one tick late on collisions               | A collider on a body moves only at `world.step()`           | A collider without a body for the hero                                       |
| Enemy circles the player forever               | Turning radius larger than its reach                        | Slow down while turned away                                                  |
| Enemies stuck behind a wall                    | Straight seek: 71% of pairs reached, 100% with the field    | Flow field                                                                   |
| Freeze at the first shot                       | `light.visible` changed: every lit material is recompiled   | Keep the light, animate `intensity`, and `shadow.autoUpdate = intensity > 0` |
| All sounds play at the first click             | They were queued on a sleeping context                      | Refuse to play unless `state` is `running`                                   |
| Stick dies after one move on a phone           | The browser took the gesture                                | `touch-action: none` on `html, body` with a height                           |

## 5. Feel is a sequence

On the tick of contact, in this order:

1. Hold both bodies in the contact pose. A pose that never touches makes every other effect look
   false. The time of the attack clip comes from the ticks, not from the frame.
2. Start the stop. Several targets in one swing: the longest stop wins. Added up, a 6-tick stop on
   four enemies freezes half of the fight.
3. Queue push, flash, particles and sound from one event with a position.
4. Shake the rotation, never the position. A shift of 8 cm moves a near hero 18 px and the horizon 2
   px, so only the hero seems to tremble.

Judge it with the sound off, then with the picture hidden. Respect reduced motion: shake amount 0,
stops kept.

Difficulty is tuned in the same way, one number at a time, with a bot over 20 seeds: figures in
[opponents](references/opponents.md).

## 6. Generated assets

Generate what people look at and what has a voice: hero, creatures, hand props, their sounds, music,
the backdrop. Write in code terrain, walls, platforms, particles, interface, footsteps and clicks.

1. Finish steps 1 to 4 with simple shapes that already have real proportions. Moving a wall costs
   nothing now.
2. Make one picture of the whole game from the play camera with `scenario-image`. It sets palette
   and silhouettes. Hold them across assets with `scenario-consistency`.
3. Load the sibling skill of each asset: `scenario-3d` for meshes, rigs and clips, `scenario-audio`
   for music and sounds, `scenario-textures`, `scenario-skyboxes`, `scenario-game-assets` for icons.
4. For each type: `recommend` with quality priority and a search of the newest models,
   `model_schema_get`, `dry_run` for the price, `model_run`, then `jobs_wait` until nothing is
   pending. On `no_match`, stop and report it.
5. One test asset per type goes into the game before the batch. With nobody there to approve a paid
   run, produce only what the request covers and list the rest.

A generated mesh is a draft. Before it ships: meters, feet at y = 0, front along the direction the
code uses, triangles and textures cut to its size on screen, moving parts separate, a simple
collider made separately. Write the contact time of each attack clip in the level file. For sounds:
trim the silence at the start, or the hit is heard late. Details: `scenario-threejs-assets`,
`scenario-threejs-characters`.

## 7. Structure, saves, delivery

Code: [references/delivery.md](references/delivery.md). In short:

- The start button appears when shaders are compiled and the first sounds decoded.
- A hidden tab pauses, clears held keys and suspends sound.
- Save settings and best results, with a version number, inside `try`. A private window refuses
  storage.
- For an ad network, bring the single file to `scenario-playable-ads`.

**Over a network**, the split of step 1 is the right base: run `sim.js` on a server in Node, and
send it inputs with their tick. Yours to add: prediction of the player's own hero, its correction,
blending of the others between two received states. The server's state decides: `Math.sin`,
`Math.exp` and `Math.atan2` may differ in the last bits between browsers, so hashes may too.

## 8. Handoffs

| Need                                             | Skill                           |
| ------------------------------------------------ | ------------------------------- |
| Component state, React Three Fiber, disposal     | `scenario-threejs-architecture` |
| Rigged hero, blending, root motion, foot contact | `scenario-threejs-characters`   |
| Film moves, cutscenes, bloom, depth of field     | `scenario-threejs-post-cameras` |
| Particles, trails, decals, fire                  | `scenario-threejs-vfx`          |
| Terrain, water, grass, weather                   | `scenario-threejs-worlds`       |
| Slow, hot, stalls in play                        | `scenario-threejs-performance`  |

Sources: [references/sources.md](references/sources.md).

Files used by the commands above: [scripts/level_json.mjs](scripts/level_json.mjs).
