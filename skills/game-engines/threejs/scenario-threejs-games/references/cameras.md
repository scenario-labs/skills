# Cameras for play

A camera for play answers two questions at every moment: what will hurt me, and where do I go? Film
moves, focus and cutscenes belong to `scenario-threejs-post-cameras`.

```js
// cameras.js: four cameras for play. Each update( dt, target ) runs per frame, on the interpolated target, before the shake.
import { MathUtils, Vector3 } from 'three';
const { damp, clamp } = MathUtils,
  turn = (a, b, k, dt) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * (1 - Math.exp(-k * dt));

// free( from, direction, distance ) returns how far a ball of 0.25 m can travel. See boomCast below for Rapier.
// It can be replaced on the returned object: a new level is a new physics world.
export function createThirdPerson(
  camera,
  { distance = 6, pivot = 1.5, fov = 55, tallFov = 68, minPitch = -0.15, maxPitch = 1.15, free = (a, b, d) => d } = {},
) {
  const at = new Vector3(),
    dir = new Vector3(),
    o = { yaw: 0, pitch: 0.32, distance, now: distance, follow: 1.1, idle: 9, free };
  let first = true;
  o.look = (x, y) => {
    if (x || y) o.idle = 0;
    o.yaw -= x;
    o.pitch = clamp(o.pitch + y, minPitch, maxPitch);
  };
  o.snap = () => {
    first = true;
  }; // after a respawn
  o.update = (dt, target, heading = null, moving = 0) => {
    o.idle += dt;
    if (heading !== null && o.idle > 1.2 && moving > 0.3) {
      const off = Math.sin(heading - o.yaw - Math.PI),
        back = Math.cos(heading - o.yaw - Math.PI);
      if (back > -0.7) o.yaw += off * o.follow * moving * dt;
    } // drifts behind, never when running at the camera
    const y = target.y + pivot;
    if (first) {
      at.set(target.x, y, target.z);
    } else at.set(target.x, damp(at.y, y, 9, dt), target.z); // slower vertically: jumps do not move the horizon
    dir.set(Math.sin(o.yaw) * Math.cos(o.pitch), Math.sin(o.pitch), Math.cos(o.yaw) * Math.cos(o.pitch));
    const open = o.free(at, dir, o.distance);
    o.now = first || open < o.now ? open : damp(o.now, open, 5, dt);
    first = false; // in at once, out slowly
    camera.position.copy(at).addScaledVector(dir, o.now);
    camera.lookAt(at);
    const f = camera.aspect < 1 ? tallFov : fov;
    if (camera.fov !== f) {
      camera.fov = f;
      camera.updateProjectionMatrix();
    }
  };
  return o;
}
// Rapier ball cast for the third-person boom. walls( collider ) picks what stops the camera: no railings, no characters.
export const boomCast = (R, world, walls, radius = 0.25) => {
  const ball = new R.Ball(radius),
    q = { x: 0, y: 0, z: 0, w: 1 };
  return (from, dir, dist) => {
    const h = world.castShape(
      from,
      q,
      dir,
      ball,
      0,
      dist,
      true,
      R.QueryFilterFlags.EXCLUDE_SENSORS,
      undefined,
      undefined,
      undefined,
      walls,
    );
    return h ? h.time_of_impact : dist;
  };
};

export function createFirstPerson(camera, { eye = 1.62, half = 0.8, bob = 0.035, stride = 1.5, fov = 75 } = {}) {
  const o = { yaw: 0, pitch: 0, walked: 0, dip: 0 };
  camera.rotation.order = 'YXZ';
  camera.fov = fov;
  camera.updateProjectionMatrix();
  o.look = (x, y) => {
    o.yaw -= x;
    o.pitch = clamp(o.pitch - y, -1.5, 1.5);
  };
  o.land = (speed) => {
    o.dip = Math.min(0.18, speed * 0.018);
  };
  o.update = (dt, target, speed = 0, grounded = true) => {
    // rotation has no smoothing at all
    if (grounded) o.walked += speed * dt;
    o.dip = damp(o.dip, 0, 9, dt);
    const p = (o.walked / stride) * Math.PI,
      k = grounded ? clamp(speed / 5, 0, 1) : 0;
    camera.position.set(
      target.x + Math.cos(p) * bob * 0.5 * k * Math.cos(o.yaw),
      target.y - half + eye - Math.abs(Math.sin(p)) * bob * k - o.dip,
      target.z - Math.cos(p) * bob * 0.5 * k * Math.sin(o.yaw),
    );
    camera.rotation.set(o.pitch, o.yaw, 0);
  };
  return o;
}

export function createTopDown(camera, { height = 16, tilt = 0.95, zone = 1.2, ahead = 2.5, fov = 40 } = {}) {
  const at = new Vector3(),
    lead = new Vector3();
  let first = true;
  camera.fov = fov;
  camera.updateProjectionMatrix();
  return {
    update(dt, target, vx = 0, vz = 0) {
      lead.x = damp(lead.x, clamp(vx / 5, -1, 1) * ahead, 2, dt);
      lead.z = damp(lead.z, clamp(vz / 5, -1, 1) * ahead, 2, dt);
      const x = target.x + lead.x,
        z = target.z + lead.z,
        dx = x - at.x,
        dz = z - at.z,
        l = Math.hypot(dx, dz);
      if (first) {
        at.set(x, target.y, z);
        first = false;
      } else if (l > zone) {
        const k = ((l - zone) / l) * (1 - Math.exp(-8 * dt));
        at.x += dx * k;
        at.z += dz * k;
      } // still inside the zone
      at.y = damp(at.y, target.y, 4, dt);
      camera.position.set(at.x, at.y + Math.sin(tilt) * height, at.z + Math.cos(tilt) * height);
      camera.lookAt(at);
    },
  };
}

// The distance is rigid and only the heading is damped: a damped position lags by speed / k, 5 m at 30 m/s with k = 6.
export function createRacing(camera, { distance = 6.2, height = 2.3, fov = 62, fastFov = 78, top = 45, k = 5 } = {}) {
  const o = { yaw: null, y: 0 },
    ahead = new Vector3();
  o.update = (dt, car, heading, speed) => {
    if (o.yaw === null) {
      o.yaw = heading;
      o.y = car.y;
    }
    o.yaw = turn(o.yaw, heading, k, dt);
    o.y = damp(o.y, car.y, 7, dt);
    const r = clamp(Math.abs(speed) / top, 0, 1),
      back = distance - 0.8 * r;
    camera.position.set(car.x - Math.sin(o.yaw) * back, o.y + height - 0.3 * r, car.z - Math.cos(o.yaw) * back);
    camera.lookAt(ahead.set(car.x + Math.sin(heading) * (4 + 6 * r), o.y + 0.9, car.z + Math.cos(heading) * (4 + 6 * r)));
    camera.fov = damp(camera.fov, fov + (fastFov - fov) * r * r, 4, dt);
    camera.updateProjectionMatrix();
  };
  return o;
}
```

Order in each frame: read the blended hero position, `cam.look()`, `cam.update()`, then
`shake.apply(camera, dt)`. The camera follows the drawn hero. Following the raw simulation makes the
world tremble at high refresh rates.

```js
const cam = createThirdPerson(camera, { free: boomCast(R, world, (c) => c.see !== false) });
// a new physics world at each restart needs a new cast
cam.free = boomCast(R, game.world, (c) => c.see !== false);
cam.snap(); // after a respawn: no flight across the level
```

Keep the near plane at 0.1 m, under the 0.25 m of the ball, or corners cut walls open. When
`cam.now` falls under 1 m, fade the hero with `alphaHash` and keep the shadow, or the back of the
hero fills the screen.

Mark what must not stop the camera (`collider.see = false`): the hero, enemies, railings, small
props, pickups.

## Third person

| Value                 | Start                                          | Tune                                                            |
| --------------------- | ---------------------------------------------- | --------------------------------------------------------------- |
| Distance              | 6 m                                            | 4.5 m in rooms. Pull back to 7 m and raise the pitch in a fight |
| Pivot                 | 1.5 m above the capsule's center               | Higher shows more ground ahead                                  |
| Field of view         | 55 degrees, 68 in portrait                     | Portrait sees too little to the sides otherwise                 |
| In and out            | At once, then 5 per second                     | Slow in shows the inside of walls                               |
| Height follow         | 9 per second                                   | Lower keeps the horizon still in jumps                          |
| Drift behind the hero | 1.1 per second, after 1.2 s without look input | 0 for players who always steer the camera                       |

In the test game, over 19,135 ticks, something hid the hero for 0.3% of them without the boom, and
never with it. The camera came closer than 2 m for 0.7%. Run the test again for interiors: capture
every tenth tick of a bot's walk and look at the closest frames.

Give the level what the camera needs: walls of 3.5 m, doorways of 3 m, no low beam on the main path.
In a fight the enemy is often behind the hero's back: raise the pitch so that both are in the
picture.

## First person

Rotation has no smoothing. Position is blended. The bob follows distance walked, so it stops with
the hero. Offer it as a setting, and turn it off with reduced motion. Hands and weapon need their
own near plane, or a scale that keeps them inside the capsule.

## Top down

The dead zone (1.2 m) keeps the picture still for small corrections. The look-ahead (2.5 m) shows
where the hero runs. For a mouse game, move the look-ahead toward the pointer instead. Hide or cut
roofs above the hero.

## Racing

Distance is rigid; only the heading is damped. A damped position lags by speed divided by rate:

| Rate | Lag at 30 m/s |
| ---- | ------------- |
| 4    | 7.3 m         |
| 6    | 4.8 m         |
| 10   | 2.8 m         |

The field of view opens from 62 to 78 degrees with speed, and the camera comes 0.8 m closer. That
reads as speed.

## Checks

- Narrowest corridor, lowest ceiling, a corner with the back to the wall, the biggest fight, the
  exit.
- Phone portrait: thumbs cover the two lower corners. Nothing that matters is drawn there.
- Respawn and restart: the first frame is already in place.
