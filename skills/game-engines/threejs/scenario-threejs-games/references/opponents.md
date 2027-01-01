# Opponents

One good opponent with a readable attack is worth more than ten that run at the hero. It needs a
floor to walk on, a way to the hero, senses, states, and a warning before each blow.

```js
// opponents.js: walk grid baked from the colliders, flow field, steering, perception, states. No three.js, no DOM.

// One floor per cell: a ray finds the height, a cylinder checks that the body fits. ignore( collider ) leaves out platforms and characters: a hero standing on its spawn point closes the cells around it.
export function bakeGrid(
  R,
  world,
  { minX, minZ, maxX, maxZ, cell = 0.5, top = 40, radius = 0.4, height = 1.6, climb = 0.4, floor = -Infinity, ignore = () => false },
) {
  const w = Math.ceil((maxX - minX) / cell),
    d = Math.ceil((maxZ - minZ) / cell),
    y = new Float32Array(w * d).fill(NaN);
  const ray = new R.Ray({ x: 0, y: top, z: 0 }, { x: 0, y: -1, z: 0 }),
    half = (height - climb) / 2,
    body = new R.Cylinder(half, radius),
    noTurn = { x: 0, y: 0, z: 0, w: 1 };
  const flags = R.QueryFilterFlags.EXCLUDE_SENSORS,
    keep = (c) => !ignore(c);
  for (let j = 0; j < d; j++)
    for (let i = 0; i < w; i++) {
      ray.origin.x = minX + (i + 0.5) * cell;
      ray.origin.z = minZ + (j + 0.5) * cell;
      const hit = world.castRay(ray, 1000, true, flags, undefined, undefined, undefined, keep);
      if (!hit) continue;
      const h = top - hit.timeOfImpact;
      if (h < floor) continue;
      if (
        !world.intersectionWithShape(
          { x: ray.origin.x, y: h + climb + half + 0.05, z: ray.origin.z },
          noTurn,
          body,
          flags,
          undefined,
          undefined,
          undefined,
          keep,
        )
      )
        y[j * w + i] = h;
    }
  const grid = {
    w,
    d,
    cell,
    minX,
    minZ,
    climb,
    y,
    index(x, z) {
      const i = Math.floor((x - minX) / cell),
        j = Math.floor((z - minZ) / cell);
      return i < 0 || j < 0 || i >= w || j >= d ? -1 : j * w + i;
    },
    x: (n) => minX + ((n % w) + 0.5) * cell,
    z: (n) => minZ + (Math.floor(n / w) + 0.5) * cell,
    open(n) {
      return n >= 0 && y[n] === y[n];
    },
    step(a, b) {
      return Math.abs(y[a] - y[b]) <= climb;
    }, // false when one is NaN
    // A diagonal from a to b: the body slides along one axis, then the other, so both cells beside it must be open from each end.
    corner(a, b) {
      const s = Math.floor(a / w) * w + (b % w),
        t = Math.floor(b / w) * w + (a % w);
      return grid.step(a, s) && grid.step(s, b) && grid.step(a, t) && grid.step(t, b);
    },
    nearest(x, z, reach = 6) {
      // closest open cell, for a target inside a wall
      let best = -1,
        bd = Infinity;
      const n0 = grid.index(x, z);
      if (grid.open(n0)) return n0;
      const ci = Math.floor((x - minX) / cell),
        cj = Math.floor((z - minZ) / cell);
      for (let j = Math.max(0, cj - reach); j <= Math.min(d - 1, cj + reach); j++)
        for (let i = Math.max(0, ci - reach); i <= Math.min(w - 1, ci + reach); i++) {
          const n = j * w + i,
            q = (i - ci) ** 2 + (j - cj) ** 2;
          if (q < bd && grid.open(n)) {
            bd = q;
            best = n;
          }
        }
      return best;
    },
    clear(ax, az, bx, bz) {
      // can one walk straight from a to b?
      const len = Math.hypot(bx - ax, bz - az),
        k = Math.max(1, Math.ceil(len / (cell * 0.5)));
      let p = grid.index(ax, az);
      if (!grid.open(p)) return false;
      for (let i = 1; i <= k; i++) {
        const n = grid.index(ax + ((bx - ax) * i) / k, az + ((bz - az) * i) / k);
        if (n === p) continue;
        if (n < 0 || !grid.step(p, n) || !grid.corner(p, n)) return false;
        p = n;
      }
      return true;
    },
  };
  // Tops of walls and closed corners are open cells too: keep only what can be reached from known good points.
  // Throws when less than `least` of the cells is left: a seed sits on top of something, and every opponent would stand still without a message.
  grid.prune = (seeds, least = 0.05) => {
    const f = createField(grid),
      kept = new Uint8Array(w * d);
    for (const [x, z] of seeds) {
      f.build(x, z);
      for (let n = 0; n < w * d; n++) if (f.cost[n] >= 0) kept[n] = 1;
    }
    let gone = 0,
      left = 0;
    for (let n = 0; n < w * d; n++)
      if (kept[n]) left++;
      else if (y[n] === y[n]) {
        y[n] = NaN;
        gone++;
      }
    if (left < least * (left + gone))
      throw new Error(`prune: ${left} of ${left + gone} cells reached. Is a character or a prop on a seed?`);
    return gone;
  };
  return grid;
}

// Distance from every cell to the target. One field serves every opponent that wants the same thing.
export function createField(grid) {
  const { w, d } = grid,
    cost = new Int32Array(w * d),
    buckets = Array.from({ length: 15 }, () => []);
  const near = [
    [1, 0, 10],
    [-1, 0, 10],
    [0, 1, 10],
    [0, -1, 10],
    [1, 1, 14],
    [1, -1, 14],
    [-1, 1, 14],
    [-1, -1, 14],
  ];
  const field = {
    cost,
    target: -1,
    build(x, z) {
      const t = grid.nearest(x, z);
      field.target = t;
      cost.fill(-1);
      if (t < 0) return field;
      let left = 1;
      for (const b of buckets) b.length = 0;
      buckets[0].push(t);
      cost[t] = 0;
      for (let c = 0; left > 0; c++) {
        const b = buckets[c % 15]; // costs are 10 and 14: fifteen buckets are a sorted queue
        while (b.length) {
          const n = b.pop();
          left--;
          if (cost[n] !== c) continue;
          const i = n % w,
            j = (n - i) / w;
          for (const [dx, dz, q] of near) {
            const a = i + dx,
              e = j + dz;
            if (a < 0 || e < 0 || a >= w || e >= d) continue;
            const m = e * w + a;
            if (!grid.step(n, m)) continue;
            if (q === 14 && !grid.corner(n, m)) continue; // no corner cutting
            if (cost[m] < 0 || cost[m] > c + q) {
              cost[m] = c + q;
              buckets[(c + q) % 15].push(m);
              left++;
            }
          }
        }
      }
      return field;
    },
    // Direction to walk: follow the field up to `look` cells ahead, as far as a straight walk stays clear. False when there is no way.
    direction(x, z, out, look = 10) {
      let n = grid.nearest(x, z, 2);
      if (n < 0 || cost[n] < 0) return false;
      let gx = grid.x(n),
        gz = grid.z(n);
      for (let k = 0; k < look && cost[n] > 0; k++) {
        const i = n % w,
          j = (n - i) / w;
        let best = -1,
          bc = cost[n];
        for (const [dx, dz, q] of near) {
          const a = i + dx,
            e = j + dz;
          if (a < 0 || e < 0 || a >= w || e >= d) continue;
          const m = e * w + a;
          if (cost[m] < 0 || cost[m] >= bc || !grid.step(n, m)) continue;
          if (q === 14 && !grid.corner(n, m)) continue; // the rule of build(), or a closed corner stops the walker
          bc = cost[m];
          best = m;
        }
        if (best < 0) break;
        n = best;
        if (k > 0 && !grid.clear(x, z, grid.x(n), grid.z(n))) break;
        gx = grid.x(n);
        gz = grid.z(n);
      }
      const l = Math.hypot(gx - x, gz - z);
      if (l < 1e-4) {
        out.x = out.z = 0;
        return true;
      }
      out.x = (gx - x) / l;
      out.z = (gz - z) / l;
      return true;
    },
  };
  return field;
}

export const turnTo = (a, b, most) => {
  const d = Math.atan2(Math.sin(b - a), Math.cos(b - a));
  return a + Math.max(-most, Math.min(most, d));
};

// me: { x, z, heading, speed }. want: unit direction or zero. Slowing while turned away is what stops the orbit around the target.
export function steer(me, want, { speed, accel = 14, turn = 5, brake = true }, dt) {
  let goal = 0;
  if (want.x || want.z) {
    const h = Math.atan2(want.x, want.z),
      off = Math.cos(h - me.heading);
    me.heading = turnTo(me.heading, h, turn * dt);
    goal = brake ? speed * Math.max(0, off) : speed;
  }
  me.speed += Math.max(-accel * 1.5 * dt, Math.min(accel * dt, goal - me.speed));
  return { x: Math.sin(me.heading) * me.speed * dt, z: Math.cos(me.heading) * me.speed * dt };
}

// Move by m on the grid. A closed or too high cell is refused on each axis separately, so the body slides along it. From a closed cell, where a blow can push it, every open cell is allowed.
export function moveOnGrid(grid, me, m) {
  const free = (x, z) => {
    const at = grid.index(me.x, me.z),
      n = grid.index(x, z);
    return n === at || (grid.open(n) && (!grid.open(at) || grid.step(at, n)));
  };
  if (free(me.x + m.x, me.z)) me.x += m.x;
  if (free(me.x, me.z + m.z)) me.z += m.z;
  const n = grid.index(me.x, me.z);
  if (grid.open(n)) me.y = me.y === undefined ? grid.y[n] : me.y + (grid.y[n] - me.y) * 0.25; // a quarter of the way per tick smooths the cells of a slope
}

// Push apart, written into me.sx and me.sz. A hash of cells keeps the cost linear.
export function separate(agents, space) {
  const map = new Map(),
    key = (i, j) => (i * 73856093) ^ (j * 19349663);
  for (const a of agents) {
    a.sx = a.sz = 0;
    const k = key(Math.floor(a.x / space), Math.floor(a.z / space));
    let l = map.get(k);
    if (!l) map.set(k, (l = []));
    l.push(a);
  }
  for (const a of agents) {
    const i = Math.floor(a.x / space),
      j = Math.floor(a.z / space);
    for (let u = -1; u <= 1; u++)
      for (let v = -1; v <= 1; v++)
        for (const b of map.get(key(i + u, j + v)) ?? []) {
          if (b === a) continue;
          const dx = a.x - b.x,
            dz = a.z - b.z,
            l = Math.hypot(dx, dz);
          if (l >= space || l < 1e-5) continue;
          const f = (1 - l / space) / l;
          a.sx += dx * f;
          a.sz += dz * f;
        }
  }
}

export const SENSES = { sight: 13, cone: (130 * Math.PI) / 180, hearing: 4.5, notice: 0.35, forget: 3 };
// me.aware goes from 0 to 1 over `notice` seconds, faster when close. sees( from, to ) is the caller's line of sight ray.
export function perceive(me, target, sees, dt, S = SENSES) {
  const dx = target.x - me.x,
    dz = target.z - me.z,
    dist = Math.hypot(dx, dz),
    off = Math.abs(Math.atan2(Math.sin(Math.atan2(dx, dz) - me.heading), Math.cos(Math.atan2(dx, dz) - me.heading)));
  const heard = dist < S.hearing * (target.noise ?? 1),
    seen = dist < S.sight && off < S.cone / 2 && sees();
  if (heard || seen) {
    me.aware = Math.min(1, (me.aware ?? 0) + (dt / S.notice) * (dist < S.sight / 2 ? 1.6 : 1));
    me.last = { x: target.x, z: target.z };
    me.unseen = 0;
  } else {
    me.unseen = (me.unseen ?? 9) + dt;
    if (me.unseen > S.forget) me.aware = 0;
  }
  return me.aware >= 1;
}

// states: { name: { enter( me ), tick( me, t ) -> next name or undefined } }. t is seconds in the state.
export function machine(me, states, first, dt) {
  me.state = first;
  me.t = 0;
  states[first].enter?.(me);
  const go = (n) => {
    me.state = n;
    me.t = 0;
    states[n].enter?.(me);
  };
  return {
    go,
    tick() {
      me.t += dt;
      const n = states[me.state].tick(me, me.t);
      if (n && n !== me.state) go(n);
    },
  };
}
```

## Walk grid and flow field

`bakeGrid` drops one ray per cell on the real colliders, then checks that the body fits. The grid
cannot disagree with the level. `createField` stores the walking distance from every cell to the
target. All opponents that want the same thing share it.

```js
world.step(); // colliders exist for queries after one step
const moving = (c) => platforms.has(c.handle) || c.handle === hero.collider.handle; // and the bodies of the opponents
const grid = bakeGrid(R, world, { minX, maxX, minZ, maxZ, radius: 0.95, height: 1.5, climb: 0.45, floor: 0.35, ignore: moving });
grid.prune([[spawnX, spawnZ]]); // tops of walls are open cells too: keep what can be reached
const field = createField(grid), want = { x: 0, z: 0 };
let aim = null, age = 0;
function goTo(me, to, speed = 5.7) { // once per tick. to: a point, or hero.s.p
  if (to !== aim || ++age > 12) { field.build(to.x, to.z); aim = to; age = 0; } // about every 12 ticks is enough
  if (!field.direction(me.x, me.z, want)) want.x = want.z = 0;
  moveOnGrid(grid, me, steer(me, want, { speed, turn: 3.6 }, dt)); // sets me.x, me.z and me.y
}
```

- **Leave the hero out of the bake.** The ray of its cell stops on its head, 1.6 m above the
  neighbors, and `prune` then keeps 1 cell out of 6,400. `prune` throws when it leaves less than 5%
  of the cells.
- One field per target. Opponents on patrol to different points need one each; opponents in chase
  share one.

- `radius` is the body's radius, `climb` its step height. Bake one grid per body size.
- `floor` cuts out water. `ignore` leaves out what moves.
- One height per cell: a bridge over a path needs two grids, or a navigation mesh.
- Bake once per level and keep it. Rebuild only the field.

| 0.5 m cells       | Bake   | One field |
| ----------------- | ------ | --------- |
| 80 x 80 (40 m)    | 8 ms   | 0.3 ms    |
| 160 x 160         | 28 ms  | 1.7 ms    |
| 320 x 320 (160 m) | 109 ms | 7 ms      |

At 320 x 320, build the field in a worker, or use a navigation mesh. `navcat` needs no wasm.
`recast-navigation` updates faster during play.

| Agents on one field, per tick | Cost    |
| ----------------------------- | ------- |
| 50                            | 0.05 ms |
| 200                           | 0.27 ms |
| 500                           | 0.82 ms |
| 1,000                         | 1.9 ms  |

A line of sight ray costs under 1 microsecond. Below a hundred agents, do not spread the senses over
several frames to save time.

## Steering, measured

| Test                                                 | Result                                       |
| ---------------------------------------------------- | -------------------------------------------- |
| Straight seek in a yard with walls, 300 random pairs | 71% arrive                                   |
| Flow field, same pairs                               | 100% arrive                                  |
| Always at full speed, 6 m/s, turning at 2 rad/s      | 85% arrive, the rest orbit                   |
| Slowed while turned away                             | 100% arrive, and sooner: 1.2 s against 1.8 s |
| 12 agents on one target, no separation               | 83% of pairs overlap                         |
| With `separate`                                      | 0%                                           |

The turning radius is speed divided by turning rate. When it is larger than the reach of the attack,
the enemy orbits. `steer` scales the speed by the cosine of the angle to the target.

Give each attacker a place around the hero, and let two of them attack at a time. The others circle
and threaten.

## Senses and states

`perceive` fills `aware` from 0 to 1 over 0.35 s, and empties it 3 s after the hero was last seen.
The delay is what lets a player slip past.

| Value   | Start                                                | Effect of a change                   |
| ------- | ---------------------------------------------------- | ------------------------------------ |
| Sight   | 13 m, cone of 130 degrees                            | A narrow cone rewards going around   |
| Hearing | 4.5 m, times 0.4 when slow, 1.6 after a hard landing | Makes walking a choice               |
| Notice  | 0.35 s                                               | Shorter leaves no time to hide again |
| Forget  | 3 s                                                  | Longer makes a chase that never ends |

States of the opponent in the test game:

| State                                                            | Leaves when                                                              |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------ |
| patrol                                                           | `aware` reaches 1: alert                                                 |
| alert, 0.45 s, faces the hero, one sound                         | chase                                                                    |
| chase                                                            | Close and facing: windup. Hero lost: search. No path for 2.5 s: gives up |
| windup, 0.45 s, sector drawn on the ground, aim locked after 60% | strike                                                                   |
| strike, 0.2 s, lunge at 9 m/s, one hit at most                   | recover                                                                  |
| recover, 0.75 s                                                  | chase. This is the player's opening                                      |
| search, 4 s, walks to the last place seen, looks around          | Hero noticed again: chase. Time up: patrol                               |
| stagger, 1.1 s, after a hit during windup or recover             | chase, with 0.6 s of armor                                               |
| shell, 8 s, when beaten                                          | patrol. It never dies, so the path stays dangerous                       |

Outline. `goTo` is above, `hero` is the point `hero.s.p`. Yours to write, one or two lines each:

- `walkRound(me)` goes to the next patrol point, `face(me, p)` is `turnTo` toward a point;
- `facing(me)`, `close(me)` and `touches(me)` are angle and distance tests, `lunge(me)` is
  `moveOnGrid` straight ahead;
- `hurt(me)` takes a heart, `say(type, me)` adds an event for the view.

```js
const brain = machine(me, {
  patrol: { tick: (me) => { walkRound(me); if (me.aware >= 1) return 'alert'; } },
  alert: { enter: () => say('alert', me), tick: (me, t) => { face(me, hero); if (t > 0.45) return 'chase'; } },
  chase: { tick: (me) => { if (me.aware < 1) return 'search'; if (close(me) && facing(me)) return 'windup'; goTo(me, hero); } },
  search: { tick: (me, t) => { if (me.aware >= 1) return 'chase'; if (t > 4 || !me.last) return 'patrol'; goTo(me, me.last, 4); } }, // me.last is written by perceive
  windup: { enter: () => say('windup', me), tick: (me, t) => { if (t < 0.27) face(me, hero); if (t >= 0.45) return 'strike'; } },
  strike: { enter: (me) => { me.hit = false; }, tick: (me, t) => { lunge(me); if (!me.hit && touches(me)) { me.hit = true; hurt(me); } if (t >= 0.2) return 'recover'; } },
  recover: { tick: (me, t) => { if (t > 0.75) return 'chase'; } },
}, 'patrol', 1 / 60);
// each tick, for each opponent: perceive(me, hero, sees, dt); brain.tick();
```

Every name that a state returns must exist in the list: the machine throws on the first one that
does not.

Two rules that keep it fair:

- **It gives up.** An enemy that waits under a ledge forever makes the level unwinnable even though
  nothing is a bug.
- **It matches the picture.** The sector on the ground is the exact shape of the hit test, drawn
  from the same numbers.

## Difficulty by numbers

A careful bot steps aside at each windup. A reckless bot runs the route and never looks at the
enemy. Between them stands the player. Twenty seeds for each line, one value changed at a time:

| Rules                                              | Reckless bot: hearts lost, wins |
| -------------------------------------------------- | ------------------------------- |
| Enemy on patrol only, windup 0.50 s, chase 5.0 m/s | 0.50, 20 of 20                  |
| Same, and it guards the last stairs                | 1.20, 19 of 20                  |
| Guard, windup 0.40 s                               | 1.65, 17 of 20                  |
| Guard, chase 5.8 m/s                               | 1.40, 17 of 20                  |
| Guard, recovery 0.50 s                             | 1.30, 18 of 20                  |
| Guard, windup 0.40 s and chase 5.8 m/s             | 1.90, 14 of 20                  |

The careful bot won every game in this table without losing a heart. So the danger can rise without
becoming unfair. First make sure that the encounter happens. Then shorten the windup. Speed comes
last.
