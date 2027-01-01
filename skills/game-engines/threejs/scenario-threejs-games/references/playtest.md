# The automatic playtest

A bot does not say whether a game is fun. It says whether the game can be finished, lost, restarted
and replayed, on every seed, after every change.

## The contract

The simulation alone, for Node:

```js
// playtest-sim.mjs
import R from '@dimforge/rapier3d-compat';
export async function createPlaytest() {
  await R.init();
  const game = createGame(R), bots = createBots(game); game.reset(1);
  return {
    bots, // { finish: { expect: 'won', play }, stand: { expect: 'lost', reason: 'crushed', play }, wander: { expect: null, play } }
    reset: (seed, options) => game.reset(seed, options), // { calm: true }: no danger and no clock
    run: (bot, limit) => run(game, typeof bot === 'string' ? bots[bot].play : bot, limit),
    state: () => { const s = game.state(); return { ...s, stuck: s.stats.stuck > 0, outside: s.pos.y < -1.2 || Math.abs(s.pos.x) > 45 }; },
  };
}
export function run(game, bot, limit) {
  const log = [];
  for (let n = 0; n < limit && game.g.status === 'playing'; n++) {
    const input = typeof bot === 'function' ? bot(game.g) : bot[n];
    if (!input) break;
    log.push({ ...input }); game.tick(input); game.g.events.length = 0; // a copy: a bot may write in the same object every tick
  }
  return log;
}
```

The page puts the same object on `window.__GAME` behind `?test=1`, with `start(seed)`, `draw()`,
`renderer`, `loop` and `controls: { forward: 'KeyW', jump: 'Space' }`.

`state()` returns `status`, `reason`, `tick`, `pos` and `hash`. The hash covers the numbers that
decide the game:

```js
function hash(values) { // positions, speeds, health, score, tick
  let h = 0x811c9dc5;
  for (const b of new Uint8Array(new Float64Array(values).buffer)) h = Math.imul(h ^ b, 0x01000193);
  return (h >>> 0).toString(16);
}
```

## What the runner checks

| Check       | How                                                 | Fails when                                                                                                |
| ----------- | --------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| contract    | Reads the object                                    | A function, a field or a losing bot is missing. On a page, also `start`, `draw`, `renderer` or `controls` |
| ending      | Each bot on 5 seeds                                 | A different ending, or a different reason                                                                 |
| no end      | Same                                                | The game still runs after 4 minutes of play                                                               |
| replay      | Records a win, plays another game, plays the record | The hashes differ                                                                                         |
| unreachable | Main bot on every seed                              | It wins fewer than 90%                                                                                    |
| stuck       | Walking input without movement for 90 ticks         | Any seed                                                                                                  |
| fall        | 40 s random walks without danger                    | The hero leaves the world                                                                                 |
| softlock    | After each walk, the main bot takes over            | It cannot win from there                                                                                  |
| restart     | 20 restarts, memory and colliders compared          | Any count grew                                                                                            |
| controls    | Real key or real thumb                              | The hero does not move, or a 5 ms tap makes no jump                                                       |
| stall       | The page blocked for 1.2 s                          | More than 30 ticks follow                                                                                 |
| console     | Throughout                                          | Any error                                                                                                 |

A game breaks in known ways. Seven of them were put into the test game on purpose, and each one was
caught:

| Broken on purpose                  | Caught by                                                   |
| ---------------------------------- | ----------------------------------------------------------- |
| The pickup sits inside the tower   | ending, unreachable: position of the hero is in the message |
| Planks too high to jump            | ending, unreachable                                         |
| A raft that never comes back       | ending, unreachable                                         |
| Enemy that hits after 0.05 s       | unreachable: 4 of 6 seeds won                               |
| `Math.random` in the enemy's speed | replay, while every game was still won                      |
| Nobody can lose                    | no end                                                      |
| No rescue from the water           | fall: 5 of 8 walks, while every game was still won          |

The last three are the reason for these checks: a bot that wins sees none of them.

## Writing the bots

- **They write inputs, nothing else.** A bot that moves the hero proves nothing.
- **They use the walk grid** of the opponents, baked with the hero's size.
- **`finish`** follows the goals in order, steps out of a windup, attacks during the recovery.
- **One bot per way to lose:** `stand` walks to the enemy and waits, `hide` waits for the clock,
  `swim` walks into the water.
- **`reckless`** ignores the danger. The hearts it loses measure the difficulty of the level.
- **`combos`** presses two things at once: move and jump, two directions, pause with a key held,
  restart during an attack, resize during play.
- **`wander`** walks and jumps at random, from its own seed.
- **An unstick move:** after 45 ticks without progress, jump and go sideways for 40 ticks. Without
  it, 14 of 30 walks were reported as softlocks, and none was real.
- **Decide by position** near moving platforms. The ground collider flips at the seam.

## What it cannot prove

Look at captures of the start, the first danger, the fight, the exit, the win and each loss, on
desktop and portrait phone. `tj.mjs capture` and `tj.mjs sheet` do it. Then ask a fresh agent, or a
person, to play with only the URL and one sentence. List what they did not understand. That list is
worth more than another hundred seeds.

When a seed fails, keep its number. Play it in the page with `?seed=`, and draw the path of the bot
from above.

Tests of clips, timers and end cards need the page's clock under control. `page.clock.install()`,
then `pauseAt()`, then `runFor(2000)` gave four identical runs out of four. With `install()` alone,
the end could move by one tick.
