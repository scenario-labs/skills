# A car to drive

An arcade car on a closed road needs no physics engine. It keeps two speeds, along the car and
across it, and one distance to the center line of the road. It cannot roll over, get stuck on a seam
or leave the road, and a tick with its bot costs a few microseconds.

```js
// car.js: an arcade car on a track without branches. No physics engine: speed along the car, speed across it, and a distance to the center line.
export const CAR = {
  top: 45, // m/s
  engine: 16, // m/s², fading to 0 at top speed
  brake: 28,
  coast: 2.5,
  reverse: 9, // m/s
  steer: 2.2, // radians per second, reached at `at` m/s
  at: 9,
  calm: 0.72, // share of the steering lost at top speed
  grip: 8, // sideways speed lost per second
  slide: 1.6, // same, on the hand brake
  keep: 0.12, // share of it that comes back as forward speed
  half: 0.9, // half width of the car, meters
  bounce: 0.25, // speed into the wall that comes back
  scrape: 0.9, // speed lost per second along the wall
};
const damp = (k, dt) => 1 - Math.exp(-k * dt);

// points: [[x, z], ...], closed, in driving order. half: from the center line to the wall
export function createTrack(points, half, step = 2) {
  const at = (i) => points[(i + points.length) % points.length],
    line = [];
  points.forEach((_, i) => {
    const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)],
      n = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / step));
    for (let k = 0; k < n; k++) {
      const t = k / n,
        f = (j) =>
          0.5 *
          (2 * b[j] +
            (c[j] - a[j]) * t +
            (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t +
            (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t);
      line.push({ x: f(0), z: f(1) });
    }
  });
  let length = 0;
  line.forEach((p, i) => {
    const q = line[(i + 1) % line.length],
      l = Math.hypot(q.x - p.x, q.z - p.z);
    Object.assign(p, { s: length, l, dx: (q.x - p.x) / l, dz: (q.z - p.z) / l });
    length += l;
  });
  // Nearest point on the center line. from: index from the last tick, so that a neighboring straight or a bridge is never taken. off: meters to the right of the line
  function near(x, z, from = null) {
    const n = line.length;
    let best = null;
    for (let k = from === null ? 0 : -6, e = from === null ? n : 7; k < e; k++) {
      const i = ((from ?? 0) + k + n) % n,
        p = line[i],
        t = Math.max(0, Math.min(p.l, (x - p.x) * p.dx + (z - p.z) * p.dz)),
        ex = x - p.x - p.dx * t,
        ez = z - p.z - p.dz * t,
        d = Math.hypot(ex, ez);
      if (!best || d < best.d)
        best = { i, d, s: p.s + t, off: ez * p.dx - ex * p.dz > 0 ? d : -d, nx: ex / (d || 1), nz: ez / (d || 1), dx: p.dx, dz: p.dz };
    }
    return best;
  }
  return { line, length, half, near };
}

// input: { gas, brake, steer, drift }: 0 to 1, 0 to 1, -1 to 1 (right is positive), true for the hand brake
export function createCar(track, { x, z, heading, tune = CAR }) {
  const s = {
    p: { x, z, heading },
    q: { x, z, heading },
    vx: 0,
    vz: 0,
    speed: 0,
    side: 0,
    yaw: 0,
    wall: 0,
    i: track.near(x, z).i,
    off: 0, // meters to the right of the center line
    back: false,
    lap: 0,
    far: 0, // meters driven along the line, less when driving backward
  };
  let last = track.near(x, z).s;
  function tick(input, dt) {
    const { p } = s,
      T = tune;
    Object.assign(s.q, p);
    let fx = Math.sin(p.heading),
      fz = Math.cos(p.heading),
      v = s.vx * fx + s.vz * fz;
    // the heading first, then the speeds are read again along the new heading: what is left across is the slide
    const pace = Math.abs(v),
      want =
        -input.steer *
        T.steer *
        Math.min(1, pace / T.at) *
        (1 - T.calm * Math.min(1, pace / T.top)) *
        (v < 0 ? -1 : 1) *
        (input.drift ? 1.35 : 1);
    s.yaw += (want - s.yaw) * damp(12, dt);
    p.heading += s.yaw * dt;
    fx = Math.sin(p.heading);
    fz = Math.cos(p.heading);
    v = s.vx * fx + s.vz * fz;
    let side = s.vx * fz - s.vz * fx;
    const all = Math.hypot(v, side);
    if (input.brake > 0)
      v = v > 0.3 ? Math.max(0, v - T.brake * input.brake * dt) : Math.max(-T.reverse, v - T.engine * 0.5 * input.brake * dt);
    else if (input.gas > 0) v += T.engine * input.gas * (1 - Math.max(0, v) / T.top) * dt;
    else v -= Math.sign(v) * Math.min(Math.abs(v), T.coast * dt);
    const lost = side * damp(input.drift ? T.slide : T.grip, dt);
    side -= lost;
    v = Math.sign(v) * Math.min(Math.abs(v) + Math.abs(lost) * T.keep, Math.max(Math.abs(v), all)); // a bend never adds speed
    s.vx = fx * v + fz * side;
    s.vz = fz * v - fx * side;
    p.x += s.vx * dt;
    p.z += s.vz * dt;
    // wall: back on the road, the speed into it bounced back, the speed along it reduced
    let n = track.near(p.x, p.z, s.i);
    const deep = n.d - (track.half - T.half);
    s.wall = 0;
    if (deep > 0) {
      p.x -= n.nx * deep;
      p.z -= n.nz * deep;
      const into = s.vx * n.nx + s.vz * n.nz;
      if (into > 0) {
        s.wall = into; // for sound, sparks and damage
        s.vx -= n.nx * into * (1 + T.bounce);
        s.vz -= n.nz * into * (1 + T.bounce);
      }
      const keep = 1 - damp(T.scrape, dt);
      s.vx *= keep;
      s.vz *= keep;
      const along = Math.atan2(n.dx, n.dz),
        turn = Math.atan2(Math.sin(along - p.heading), Math.cos(along - p.heading));
      if (Math.abs(turn) < 1.57) p.heading += turn * damp(4, dt); // the wall turns the nose along the road
      n = track.near(p.x, p.z, n.i);
    }
    s.i = n.i;
    s.off = n.off;
    s.speed = v;
    s.side = side;
    // progress counts backward too, so driving over the line and back never makes a lap
    let d = n.s - last;
    if (d > track.length / 2) d -= track.length;
    if (d < -track.length / 2) d += track.length;
    last = n.s;
    s.far += d;
    s.lap = Math.floor(s.far / track.length);
  }
  return { s, tick, tune };
}

// Two cars that touch: pushed apart, and the speed along the line between them exchanged. radius: half of a car's length, about 1.6 m
export function bump(a, b, radius = 1.6, keep = 0.8) {
  const dx = b.p.x - a.p.x,
    dz = b.p.z - a.p.z,
    d = Math.hypot(dx, dz);
  if (d >= radius * 2 || d < 1e-6) return 0;
  const nx = dx / d,
    nz = dz / d,
    push = radius - d / 2,
    v = (a.vx - b.vx) * nx + (a.vz - b.vz) * nz;
  a.p.x -= nx * push;
  a.p.z -= nz * push;
  b.p.x += nx * push;
  b.p.z += nz * push;
  if (v <= 0) return 0;
  const j = (v * (1 + keep)) / 2;
  a.vx -= nx * j;
  a.vz -= nz * j;
  b.vx += nx * j;
  b.vz += nz * j;
  return v;
}

// A rival, or the test bot: aims ahead on the line, brakes for the bend it can see. skill: 0.7 slow, 1 clean
export function drive(car, track, { skill = 1, lane = 0 } = {}) {
  const { s, tune: T } = car,
    n = track.line.length,
    v = Math.max(5, s.speed),
    ahead = (m) => track.line[(s.i + Math.max(1, Math.round(m / (track.length / n)))) % n],
    a = ahead(5 + v * 0.45),
    want = Math.atan2(a.x - a.dz * lane - s.p.x, a.z + a.dx * lane - s.p.z),
    off = Math.atan2(Math.sin(want - s.p.heading), Math.cos(want - s.p.heading));
  // nose in a wall: back out, steer the other way, until the nose has turned far enough or the tail meets the other wall. With only one threshold the car trembles in place
  const near = Math.abs(s.off) > track.half - T.half - 1.5,
    out = (Math.cos(s.p.heading) * track.line[s.i].dx - Math.sin(s.p.heading) * track.line[s.i].dz) * s.off;
  s.back = Math.abs(off) > (s.back ? 0.7 : 1.4) && s.speed < 6 && (near ? out > 0 : s.back);
  if (s.back) return { gas: 0, brake: 1, steer: Math.max(-1, Math.min(1, off * 2.6)), drift: false };
  let limit = T.top;
  for (let m = 0; m < 10 + (v * v) / T.brake; m += 4) {
    const p = ahead(m),
      q = ahead(m + 8),
      bend = Math.abs(Math.atan2(p.dx * q.dz - p.dz * q.dx, p.dx * q.dx + p.dz * q.dz)) / 8, // radians per meter
      there = (skill * 0.75 * T.steer) / (bend + (T.steer * T.calm) / T.top); // the speed at which full steering still follows this bend
    limit = Math.min(limit, Math.sqrt(there * there + 1.2 * T.brake * m)); // and the speed it may have here to be that slow there
  }
  return { gas: v < limit ? 1 : 0, brake: v > limit * 1.08 ? 1 : 0, steer: Math.max(-1, Math.min(1, -off * 2.6)), drift: false };
}
```

```js
// sim.js
const track = createTrack(road, 7);                   // road: [[x, z], ...] every 20 to 60 m. Walls 7 m from the line
const start = track.line[0];
const hero = createCar(track, { x: start.x, z: start.z, heading: Math.atan2(start.dx, start.dz) });
const rivals = [-2, 2].map((lane, i) => Object.assign(createCar(track, { x: track.line[8 + i * 6].x, z: track.line[8 + i * 6].z, heading: 0 }), { lane, skill: 0.9 + i * 0.06 }));
function tick(i) {                                    // i = input.read(0): up is gas, down is brake
  hero.tick({ gas: Math.max(0, -i.z), brake: Math.max(0, i.z), steer: i.x, drift: i.drift }, DT);
  for (const r of rivals) { r.tick(drive(r, track, r), DT); bump(hero.s, r.s); }
  bump(rivals[0].s, rivals[1].s);
}
```

```js
// view.js, each frame
const { p, q, yaw, speed } = hero.s;
car.position.set(q.x + (p.x - q.x) * alpha, 0, q.z + (p.z - q.z) * alpha); // on hills: height(x, z), and pitch the nose from two heights
car.rotation.y = q.heading + (p.heading - q.heading) * alpha;              // the heading is never wrapped, so it blends directly
body.rotation.z = yaw * speed * 0.003;                                     // the body leans out of the bend, the wheels stay down
cam.update(dt, car.position, car.rotation.y, speed);                       // createRacing in cameras.md
```

Build the drawn road and its walls from `track.line`: each point has its position, its direction
`dx, dz` and its distance `s`. What the player sees is then what stops the car.

## Measured with the values of `CAR`

| Test                                      | Result                                                              |
| ----------------------------------------- | ------------------------------------------------------------------- |
| 0 to 100 km/h, top speed, 100 to 0        | 2.7 s, 162 km/h, 14 m                                               |
| Bend at full steering, 10, 20, 30, 40 m/s | Radius 5.5, 14, 27, 51 m                                            |
| Same on the hand brake                    | Radius 5, 5, 8, 19 m. The car slides at 35 to 58 degrees            |
| Slide released, wheel straight            | Under 3 degrees after 0.42 s                                        |
| Wall at 30 m/s, 10, 30 and 60 degrees     | 19, 16 and 8 m/s one second later, nose along the road              |
| Bot on 40 random roads, two laps each     | 40 finish, 33 m/s on average, no wall touched                       |
| Random driving, 200 runs of 30 s          | Never off the road. The bot then frees all 200 cars, 196 within 6 s |
| Back and forth over the start line        | Lap 0: progress counts backward too                                 |

## Tune

| If it feels                   | Change                               |
| ----------------------------- | ------------------------------------ |
| Heavy nose, slow to respond   | `steer` up, then `at` down           |
| Nervous at speed              | `calm` toward 0.8                    |
| On rails                      | `grip` from 8 toward 5               |
| Drift ends too soon, or never | `slide`: 1 is ice, 3 is a short skid |
| Walls punish too much         | `scrape` down, `bounce` down         |

- Width of the road: 14 m for a bend at 30 m/s. A bend tighter than 27 m asks for the brake or a
  slide, and that is the game.
- A bot that wins is the first gate, as in any other game. Give rivals a `skill` of 0.85 to 0.97 and
  a lane, never the speed of the player.
- Two roads that cross on a bridge work: the car searches only near its last position.
- Skid marks, smoke and sparks read `hero.s.side` and `hero.s.wall`.
