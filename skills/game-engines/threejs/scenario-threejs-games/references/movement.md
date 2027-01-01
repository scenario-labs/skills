# Movement and collision

Rapier 0.21 (`@dimforge/rapier3d-compat`), kinematic capsule. The same module runs in Node and in
the page.

## The character

```js
// character.js: kinematic capsule on Rapier 0.21. Coyote time, jump buffer, moving and one-way platforms.
export const MOVE = {
  speed: 5.2,
  ground: 12,
  air: 4, // m/s, then response rates per second for 1 - exp( -k dt )
  gravity: 25,
  jump: 8,
  cut: 0.5,
  hang: 0.6, // cut: speed kept when the button is let go. hang: gravity share near the top
  coyote: 0.1,
  buffer: 0.1, // seconds
  radius: 0.3,
  half: 0.5,
};

export function createCharacter(R, world, { x, y, z, tune = MOVE }) {
  const collider = world.createCollider(R.ColliderDesc.capsule(tune.half, tune.radius).setTranslation(x, y, z)); // no rigid body: a collider on a body moves only at the next world.step()
  const cc = world.createCharacterController(0.02);
  cc.enableAutostep(0.35, 0.2, false);
  cc.enableSnapToGround(0.3);
  cc.setMaxSlopeClimbAngle((50 * Math.PI) / 180);
  cc.setMinSlopeSlideAngle((55 * Math.PI) / 180);
  cc.setApplyImpulsesToDynamicBodies(true);
  cc.setCharacterMass(70);
  const ball = new R.Ball(tune.radius * 0.9),
    noTurn = { x: 0, y: 0, z: 0, w: 1 },
    downward = { x: 0, y: -1, z: 0 };
  const STEP = 0.35,
    probe = new R.Ray({ x: 0, y: 0, z: 0 }, downward);
  const foot = tune.half + tune.radius,
    solid = R.QueryFilterFlags.EXCLUDE_SENSORS,
    want = { x: 0, y: 0, z: 0 };

  // p is now, q is one tick ago: the view draws between them. base: speed taken from a platform, kept in the air.
  const s = {
    p: { x, y, z },
    q: { x, y, z },
    vx: 0,
    vy: 0,
    vz: 0,
    push: { x: 0, z: 0 },
    base: { x: 0, z: 0 },
    air: 0,
    buffer: 9,
    jumping: false,
    ground: null,
    drop: 0,
    landed: 0,
  };

  // platforms: Map( collider handle -> { oneWay, top, delta: { x, y, z } } ). delta is how far the platform moves in THIS tick.
  function tick(input, dt, platforms, speed = tune.speed) {
    Object.assign(s.q, s.p);
    const grounded = s.air === 0,
      k = 1 - Math.exp(-(grounded ? tune.ground : tune.air) * dt),
      deck = grounded && s.ground !== null ? platforms?.get(s.ground)?.delta : null;
    s.vx += (input.x * speed - s.vx) * k;
    s.vz += (input.z * speed - s.vz) * k;
    s.buffer = input.jumpPressed ? 0 : s.buffer + dt;
    s.drop = Math.max(0, s.drop - dt);
    let jumped = false;
    if (s.buffer <= tune.buffer && s.air <= tune.coyote) {
      s.vy = tune.jump + Math.max(0, (deck?.y ?? 0) / dt);
      s.air = 1;
      s.buffer = 9;
      s.jumping = jumped = true; // air = 1 forbids a second jump
      if (deck) {
        s.base.x = deck.x / dt;
        s.base.z = deck.z / dt;
      }
    } else if (grounded)
      s.vy = 0; // zero, not a downward pull
    else {
      if (s.jumping && !input.jump && s.vy > 0) {
        s.vy *= tune.cut;
        s.jumping = false;
      }
      s.vy = Math.max(-28, s.vy - tune.gravity * (input.jump && Math.abs(s.vy) < 1.5 ? tune.hang : 1) * dt);
    }
    want.x = (s.vx + s.push.x + s.base.x) * dt;
    want.y = s.vy * dt;
    want.z = (s.vz + s.push.z + s.base.z) * dt;
    const fade = Math.exp(-7 * dt);
    s.push.x *= fade;
    s.push.z *= fade; // knockback travels speed / 7 meters

    const feet = s.p.y - foot;
    const blocks = (c) => {
      // one-way: solid only from above
      const f = platforms?.get(c.handle);
      return !f?.oneWay || (s.vy <= 0 && s.drop === 0 && feet >= f.top - 0.05);
    };
    cc.computeColliderMovement(collider, want, solid, undefined, blocks);
    const m = { ...cc.computedMovement() };
    let landed = cc.computedGrounded() && s.vy <= 0;
    const ask = Math.hypot(want.x, want.z);
    if (grounded && !jumped && ask > 0.01 && Math.hypot(m.x, m.z) < ask * 0.3 && stepUp(ask, feet, blocks, m)) landed = true;
    if (s.vy > 0 && m.y < want.y * 0.5) s.vy = 0; // head hit
    s.p.x += m.x;
    s.p.y += m.y;
    s.p.z += m.z;
    if (deck && landed && (deck.x || deck.y || deck.z)) {
      // second sweep: the platform's own displacement, platform ignored
      collider.setTranslation(s.p);
      cc.computeColliderMovement(collider, deck, solid, undefined, (c) => c.handle !== s.ground);
      const d = cc.computedMovement();
      s.p.x += d.x;
      s.p.y += d.y;
      s.p.z += d.z;
    }
    s.landed = landed && s.air > 0 ? Math.max(0.1, -s.vy) : 0; // landing speed this tick, for sound and squash
    s.air = landed ? 0 : s.air + dt;
    if (landed) {
      s.jumping = false;
      s.base.x = s.base.z = 0;
    }
    collider.setTranslation(s.p);
    s.ground = null;
    if (landed) {
      const h = world.castShape(s.p, noTurn, downward, ball, 0, foot, true, solid, undefined, collider, undefined, blocks);
      if (h) s.ground = h.collider.handle;
    }
    return jumped;
  }
  // Blocked at foot height: look at the floor just ahead. When it is a step and not a slope, move from above. Moving decks need this.
  function stepUp(ask, feet, blocks, m) {
    const reach = tune.radius + 0.08;
    probe.origin.x = s.p.x + (want.x / ask) * reach;
    probe.origin.y = feet + STEP + 0.05;
    probe.origin.z = s.p.z + (want.z / ask) * reach;
    const hit = world.castRayAndGetNormal(probe, STEP + 0.15, true, solid, undefined, collider, undefined, blocks);
    if (!hit || hit.normal.y < 0.64 || hit.timeOfImpact < 0.01) return false; // a wall, a cliff or a hole
    const back = { ...s.p };
    collider.setTranslation({ x: back.x, y: back.y + STEP, z: back.z });
    cc.computeColliderMovement(collider, { x: want.x, y: 0, z: want.z }, solid, undefined, blocks);
    const u = { ...cc.computedMovement() };
    if (Math.hypot(u.x, u.z) < ask * 0.7) {
      collider.setTranslation(back);
      return false;
    }
    collider.setTranslation({ x: back.x + u.x, y: back.y + STEP, z: back.z + u.z });
    cc.computeColliderMovement(collider, { x: 0, y: -STEP, z: 0 }, solid, undefined, blocks);
    m.x = u.x;
    m.y = STEP + cc.computedMovement().y;
    m.z = u.z;
    return true;
  }
  function place(x, y, z) {
    // teleport: both states, or the hero is drawn flying there
    Object.assign(s.p, { x, y, z });
    Object.assign(s.q, s.p);
    s.vx = s.vy = s.vz = s.push.x = s.push.z = s.base.x = s.base.z = 0;
    s.air = 0;
    s.buffer = 9;
    s.ground = null;
    collider.setTranslation(s.p);
  }
  return { s, collider, tick, place, foot };
}
```

Why it is written this way:

- **No rigid body.** A collider attached to a body stays where it was until `world.step()`: after
  `setTranslation(5)` it still collides at 0. A collider alone moves at once.
- **Vertical speed 0 on the ground.** With gravity added each tick, 150 of 200 runs on a flat floor
  had stalled ticks. With 0, none. Snap to ground handles the way down.
- **Second sweep for the platform.** Adding the platform's displacement to the desired movement
  drifts by up to 39 cm and falls off at 6 m/s. A separate sweep, with the platform ignored, stays
  within 0.1 cm.
- **`stepUp`.** From a bobbing raft, autostep alone was blocked by edges of 2 to 10 cm. The probe
  looks at the floor ahead and moves the capsule from above.
- **Do not decide by the ground collider at a seam.** Between a dock and a raft it changes every few
  ticks. Use positions.

## Platforms

A platform is a kinematic body plus an entry in the map. Compute its position from time, so a replay
finds it at the same spot.

```js
const platforms = new Map();
const body = world.createRigidBody(R.RigidBodyDesc.kinematicPositionBased().setTranslation(x, y, z));
const raft = world.createCollider(R.ColliderDesc.cuboid(1.5, 0.12, 1.5), body);
platforms.set(raft.handle, { delta: { x: 0, y: 0, z: 0 } });
platforms.set(plank.handle, { oneWay: true, top: plankTopY }); // a fixed collider, solid only from above

function tick(input) {
  const next = raftAt(g.time + DT), now = body.translation(), d = platforms.get(raft.handle).delta;
  d.x = next.x - now.x; d.y = next.y - now.y; d.z = next.z - now.z; // how far it moves in THIS tick
  hero.tick(input, DT, platforms); // before the step
  body.setNextKinematicTranslation(next);
  world.step(); // the raft arrives where the hero already is
}
```

To drop through a plank, set `hero.s.drop = 0.2`.

| Measured                                                      | Result                                                           |
| ------------------------------------------------------------- | ---------------------------------------------------------------- |
| Slides at 2 and 6 m/s, lifts at 1.5 and 4 m/s, a bobbing raft | Drift 0.1 cm at most, never in the air                           |
| Same slides without the second sweep                          | Falls off after 1.5 to 2.7 s                                     |
| Standing jump on a deck at 3 m/s                              | Lands 5 cm from the center. Without the kept speed: 3.2 m behind |
| Steps of 0.02 to 0.34 m, from the floor and from the raft     | 24 of 24 pass at each height                                     |
| Slopes                                                        | 30 and 45 degrees climbed, 55 and more refused                   |
| Feet above the floor                                          | 2 cm, the controller's offset: draw the model 2 cm lower         |

## What each collider costs

Sixty bodies tumbling on a floor, one `world.step()`, best of five.

| Shape                        | Per step | Against a box |
| ---------------------------- | -------- | ------------- |
| Ball                         | 0.023 ms | half          |
| Box                          | 0.049 ms | 1             |
| Cylinder                     | 0.14 ms  | 3             |
| Capsule                      | 0.16 ms  | 3             |
| Hull, 40 points              | 0.28 ms  | 6             |
| Hull, 400 points             | 0.58 ms  | 12            |
| Moving mesh, 2,304 triangles | 15 ms    | 300           |

One hero walking, one `character.tick()`:

| Level                             | Per tick                          |
| --------------------------------- | --------------------------------- |
| One box                           | 0.009 ms                          |
| One fixed mesh of 5,000 triangles | 0.022 ms                          |
| 45,000 triangles                  | 0.056 ms                          |
| 500,000 triangles                 | 0.26 ms, plus 198 ms to create it |

- Fixed scenery: the mesh itself, with `R.TriMeshFlags.FIX_INTERNAL_EDGES`, or small props catch on
  the inner edges.
- A prop that moves: box, cylinder, or a hull of 40 to 100 points taken from a simplified copy.
- A ring, an arch, a cup that moves: several hulls on one body, cut at build time.
  `ColliderDesc.convexDecomposition` does it at run time and blocks the page while it works.
- Creatures: a capsule or a cylinder. Hit zones are distance and angle tests in the simulation.
- Terrain: `heightfield` stores heights column by column. Drop a ray at five uneven places and
  compare with the mesh.
- Pickups: a distance test. Sensors against a kinematic hero need `ActiveCollisionTypes`.
- Fast bodies pass through kinematic doors and lifts: 35 of 50 at 30 m/s. `setCcdEnabled(true)` on
  the bullet brings it to 0.
- A car to drive on a closed road: no physics engine, [racing.md](racing.md). Off road, with ramps
  and wheels that leave the ground: `world.createVehicleController(chassis)` `[verify]`.

Draw the colliders once with `RapierHelper` from `three/addons/helpers/RapierHelper.js`, and compare
outlines with the picture.

## A level from a file

A level made in Blender or generated is drawn as it is, and collides through simple shapes that its
author adds and **names**. The drawn mesh as collider brings leaves, ropes and a hundred thousand
triangles.

| Name of the object                                              | Becomes                                                        |
| --------------------------------------------------------------- | -------------------------------------------------------------- |
| `COL_box_*`, `COL_ball_*`, `COL_cylinder_*`                     | The shape that fits the object, turned and scaled as it is     |
| `COL_hull_*`                                                    | Convex hull of its points: a rock, a roof                      |
| `COL_mesh_*`                                                    | The triangles: ground, stairs, caves                           |
| `oneway`, `nocam` in the name                                   | Solid only from above. Ignored by the camera                   |
| `MARK_spawn`, `MARK_goal`, `MARK_patrol_01`, any other `MARK_*` | A place and a heading. An empty, its front along -Y in Blender |

```bash
node scripts/level_json.mjs level.glb           # level.json for the simulation. Exit code 1: no spawn, unknown shape, sheared box, compressed file
node scripts/level_json.mjs level.glb --force   # after the next export: replaces the level.json already there
```

```js
// level.js: colliders and marks of the JSON written by level_json.mjs. No three.js: it runs in Node and in the page.
export function addLevel(R, world, level, platforms = new Map()) {
  const C = R.ColliderDesc,
    make = {
      box: (s) => C.cuboid(...s.half),
      ball: (s) => C.ball(s.r),
      cylinder: (s) => C.cylinder(s.h / 2, s.r),
      hull: (s) => C.convexHull(new Float32Array(s.points)),
      mesh: (s) => C.trimesh(new Float32Array(s.points), new Uint32Array(s.index), R.TriMeshFlags.FIX_INTERNAL_EDGES),
    };
  for (const s of level.solids) {
    const shape = make[s.shape],
      d = shape(s);
    if (!d) throw new Error(`${s.name}: no volume, no hull`);
    if (s.p) d.setTranslation(...s.p).setRotation({ x: s.q[0], y: s.q[1], z: s.q[2], w: s.q[3] }); // points of a hull or a mesh are in world space already
    const c = world.createCollider(d);
    c.tag = s.name;
    c.see = !s.nocam; // read by the camera boom
    if (s.oneWay) platforms.set(c.handle, { oneWay: true, top: s.top });
  }
  return platforms;
}
```

```js
const platforms = addLevel(R, world, level);         // level: the parsed JSON, the same file in Node and in the page
const spawn = level.marks.spawn[0], patrol = level.marks.patrol; // [{ name, x, y, z, heading }], sorted by name
// view.js: gltf.scene.traverse((o) => { if (o.name.startsWith('COL_')) o.visible = false; });
```

On a test level with turned, scaled, mirrored and parented objects, 6,000 rays met the colliders
where they meet the file: 0.0 cm apart on boxes, hull and ground. A faceted ball differed by 5 cm, a
column by 1.3. Run it on the file before compression.

## Without an engine

A capsule on any static mesh with three-mesh-bvh. Give it one geometry in world space. It has no
moving platforms and pushes nothing. **For every staircase, put a hidden ramp in that geometry in
place of the treads.**

```js
// meshwalker.js: a capsule that walks on any mesh with three-mesh-bvh 0.9.18 or 0.10, no physics engine. bvh: new MeshBVH( worldSpaceGeometry )
import { Box3, Line3, Vector3 } from 'three';
const box = new Box3(),
  seg = new Line3(),
  onTri = new Vector3(),
  onSeg = new Vector3(),
  before = new Vector3(),
  up = new Vector3(0, 1, 0);

export function createMeshWalker(bvh, { radius = 0.3, height = 1.6, maxSlope = 50, snap = 0.25 } = {}) {
  const s = { feet: new Vector3(), velocity: new Vector3(), grounded: false, normal: new Vector3(0, 1, 0) },
    flat = Math.cos((maxSlope * Math.PI) / 180);
  function pushOut() {
    // move the capsule out of every triangle it touches
    seg.start.copy(s.feet).y += radius;
    seg.end.copy(s.feet).y += height - radius;
    before.copy(seg.start);
    let floor = 0;
    box.makeEmpty().expandByPoint(seg.start).expandByPoint(seg.end).expandByScalar(radius);
    bvh.shapecast({
      intersectsBounds: (b) => b.intersectsBox(box),
      intersectsTriangle: (t) => {
        const d = t.closestPointToSegment(seg, onTri, onSeg);
        if (d >= radius || d === 0) return false;
        onSeg.sub(onTri).divideScalar(d);
        if (onSeg.y > floor) {
          floor = onSeg.y;
          s.normal.copy(onSeg);
        }
        if (onSeg.y > flat) onSeg.set(0, 1, 0).multiplyScalar((radius - d) / s.normal.y);
        else onSeg.multiplyScalar(radius - d); // on a floor push straight up: no sliding at rest
        seg.start.add(onSeg);
        seg.end.add(onSeg);
        return false;
      },
    });
    s.feet.add(seg.start.sub(before));
    return floor > flat;
  }
  // Steps shorter than half the radius: a fast fall cannot jump over a triangle.
  s.tick = (dt) => {
    const was = s.grounded,
      n = Math.max(1, Math.ceil((s.velocity.length() * dt) / (radius * 0.5)));
    let hit = false;
    for (let i = 0; i < n; i++) {
      s.feet.addScaledVector(s.velocity, dt / n);
      if (pushOut()) hit = true;
    }
    if (!hit && was && s.velocity.y <= 0) {
      let down = 0;
      while (!hit && down < snap - 1e-6) {
        s.feet.y -= 0.05;
        down += 0.05;
        hit = pushOut();
      } // small steps: one long step goes through a thin floor or ramp
      if (!hit) s.feet.y += down;
    } // stay grounded on the way down
    s.grounded = hit && s.velocity.y <= 0;
    if (s.grounded) s.velocity.y = 0;
    return s;
  };
  return s;
}
```

```js
const hero = createMeshWalker(new MeshBVH(levelGeometry)); // three-mesh-bvh
// each tick
hero.velocity.x = input.x * 5.2; hero.velocity.z = input.z * 5.2;
hero.velocity.y = hero.grounded ? (input.jumpPressed ? 8 : 0) : hero.velocity.y - 25 * dt;
if (hero.velocity.y > 0) hero.grounded = false;
hero.tick(dt);
```

| Measured                                          | Result                                                                     |
| ------------------------------------------------- | -------------------------------------------------------------------------- |
| 20 walks of 30 s on hilly ground                  | 0 of 34,180 ticks below the ground                                         |
| Fall at 60 m/s                                    | Stops on the ground                                                        |
| Standing 10 s on a slope                          | 0.0 cm of drift                                                            |
| Jump with the lines above                         | 1.35 m high, back on the same spot                                         |
| One step at 5.2 m/s                               | 0.20 m climbed, 0.25 m blocked                                             |
| A staircase of 0.10 to 0.20 m at 1.4 m/s          | Blocked at the first riser                                                 |
| The same staircase with a hidden ramp as collider | Up and down at 1.4, 2.5 and 5.2 m/s, 60 and 144 Hz, 0% of ticks in the air |
| Slopes                                            | 45 degrees climbed, 55 refused                                             |
| One capsule query, 45,000 and 500,000 triangles   | 0.006 ms, 0.024 ms                                                         |
| Building the tree, same meshes                    | 6 ms, 72 ms                                                                |

The same tree makes picking cheap. One ray against 500,000 triangles took 15 ms with the plain
`Raycaster` and 0.001 ms with the tree. Set `mesh.raycast = acceleratedRaycast`,
`geometry.boundsTree = new MeshBVH(geometry)`, and `raycaster.firstHitOnly = true`.

## Tuning

Change one number, run the bots, then play.

| If it feels            | Change                                                                      |
| ---------------------- | --------------------------------------------------------------------------- |
| Heavy, slow to respond | `ground` from 12 toward 18                                                  |
| Slippery               | `ground` up. For ice, down to 3                                             |
| Floaty                 | `gravity` and `jump` up together: height is `jump² / (2 × gravity)`         |
| Jump timing too strict | `buffer` first, then `coyote`. The buffer rescued more presses in the tests |
| Falls too fast to aim  | `hang` from 0.6 toward 0.4                                                  |

A longer coyote time shows: at 0.2 s the hero is 1 m past the edge and 0.5 m lower when the jump
starts.
