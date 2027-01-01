// Walking in the place: eye at 1.65 m, 1.4 m/s, refuses slopes, water, trunks and walls, and slides along them. Same height function as the ground that is drawn.
import { T } from './air.js';
import { clamp, lerp } from './noise.js';
export const EYE = 1.65,
  STRIDE = 1.4;
export class Walker {
  constructor(land, { circles = [], solids = [], slope = 38, depth = 0.3, radius = 0.28, floor = null, inside = null } = {}) {
    this.land = land;
    this.max = Math.tan((slope * Math.PI) / 180);
    this.depth = depth;
    this.r = radius;
    this.floor = floor;
    this.inside = inside;
    this.solids = solids;
    this.p = new T.Vector3();
    this.yaw = 0;
    this.pitch = 0;
    this.y = null;
    this.way = 0;
    this.v = new T.Vector3();
    this.cells = new Map();
    for (const c of circles) {
      const k = `${Math.floor(c.x / 4)},${Math.floor(c.z / 4)}`;
      (this.cells.get(k) ?? this.cells.set(k, []).get(k)).push(c);
    }
  }
  ground(x, z) {
    return Math.max(this.land.heightAt(x, z), this.floor?.(x, z) ?? -1e9);
  } // floor: a jetty, a bridge, a step
  free(x, z) {
    const h = this.ground(x, z);
    if (
      h < (this.land.levelAt?.(x, z) ?? 0) - this.depth ||
      (this.inside && !this.inside(x, z)) ||
      this.solids.some((s) => {
        const l = this.v.set(x, 0, z).applyMatrix4(s.inv);
        return Math.abs(l.x - s.x) < s.hx + this.r * 0.5 && Math.abs(l.z - s.z) < s.hz + this.r * 0.5;
      })
    )
      return false;
    const e = 0.35,
      h0 = this.ground(this.p.x, this.p.z),
      dx = x - this.p.x,
      dz = z - this.p.z,
      d = Math.hypot(dx, dz);
    if (d < 1e-5 || h <= h0) return true; // going down is always allowed
    return (this.ground(this.p.x + (dx / d) * e, this.p.z + (dz / d) * e) - h0) / e <= this.max && h - h0 <= Math.max(0.2 * (d > 0.02), d * this.max * 1.3);
  } // the slope is read one foot ahead: tested on the step itself, a slow walker climbs any cliff two centimeters at a time
  push(q) {
    // out of every trunk and stone, then out of every wall
    const i = Math.floor(q.x / 4),
      j = Math.floor(q.z / 4);
    for (let a = -1; a < 2; a++)
      for (let b = -1; b < 2; b++)
        for (const c of this.cells.get(`${i + a},${j + b}`) ?? []) {
          const dx = q.x - c.x,
            dz = q.z - c.z,
            d = Math.hypot(dx, dz),
            m = c.r + this.r;
          if (d < m && d > 1e-5) {
            q.x = c.x + (dx / d) * m;
            q.z = c.z + (dz / d) * m;
          }
        }
    for (const s of this.solids) {
      const l = this.v.copy(q).applyMatrix4(s.inv),
        x = l.x - s.x,
        z = l.z - s.z,
        ox = s.hx + this.r - Math.abs(x),
        oz = s.hz + this.r - Math.abs(z);
      if (ox > 0 && oz > 0) {
        ox < oz ? (l.x += Math.sign(x) * ox) : (l.z += Math.sign(z) * oz);
        l.applyMatrix4(s.inv.clone().invert());
        q.x = l.x;
        q.z = l.z;
      }
    }
    return q;
  }
  move(dt, forward, right, run = false) {
    const n = Math.max(1, Math.ceil(dt / 0.02)),
      l = Math.hypot(forward, right) || 1,
      sp = (STRIDE * (run ? 2.2 : 1) * Math.min(1, l)) / l,
      c = Math.cos(this.yaw),
      s = Math.sin(this.yaw),
      q = new T.Vector3();
    for (let i = 0; i < n; i++) {
      const h = dt / n,
        dx = (-s * forward + c * right) * sp * h,
        dz = (-c * forward - s * right) * sp * h,
        x0 = this.p.x,
        z0 = this.p.z;
      for (const [a, b] of [
        [dx, dz],
        [dx, 0],
        [0, dz],
      ]) {
        q.set(x0 + a, 0, z0 + b);
        this.push(q);
        if (this.free(q.x, q.z)) {
          this.p.x = q.x;
          this.p.z = q.z;
          break;
        }
      }
      this.way += Math.hypot(this.p.x - x0, this.p.z - z0);
      const g = this.ground(this.p.x, this.p.z);
      this.y = this.y === null ? g : lerp(this.y, g, 1 - Math.exp(-h * 12));
    }
    this.p.y = this.y;
    return this;
  } // steps are smoothed, the eye never jumps
  pose(cam) {
    cam.position.set(this.p.x, this.p.y + EYE + 0.012 * Math.sin((this.way / 0.72) * Math.PI), this.p.z);
    cam.rotation.set(this.pitch, this.yaw, 0, 'YXZ');
    cam.updateMatrixWorld();
  }
}
// a walk along a line, as a pure function of time: the same second gives the same picture. look: [{ s, at: [x, y, z] }], what the walker looks at after s meters
export function stroll(land, points, { from = 0, speed = STRIDE, look = [], ahead = 7 } = {}) {
  const L = [0],
    SOFT = 0.8; // corners are rounded over this many meters each side, so the last point is reached that much later
  for (let i = 1; i < points.length; i++) L.push(L[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
  const total = L.at(-1),
    at = (s) => {
      s = clamp(s, 0, total);
      let i = L.findIndex((l) => l >= s);
      i = Math.max(1, i);
      const t = (s - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]);
      return [lerp(points[i - 1][0], points[i][0], t), lerp(points[i - 1][1], points[i][1], t)];
    },
    soft = (s, w) => {
      let x = 0,
        z = 0;
      for (let k = -4; k <= 4; k++) {
        const [a, b] = at(s + (k * w) / 4);
        x += a;
        z += b;
      }
      return [x / 9, z / 9];
    },
    A = new T.Vector3(),
    B = new T.Vector3(),
    left = Math.max(0, total + SOFT - from) / speed, // seconds at full speed. The first 1.5 s gain speed and cost 0.75 s
    [ex, ez] = at(total),
    [bx, bz] = at(total - 1),
    el = Math.hypot(ex - bx, ez - bz) || 1;
  return {
    total,
    duration: left < 0.75 ? Math.sqrt(3 * left) : left + 0.75, // the walker then stands on the last point
    pose(cam, t) {
      const ease = Math.min(1, t / 1.5),
        s = from + speed * (t < 1.5 ? (t * t) / 3 : t - 0.75),
        [x, z] = soft(s, SOFT),
        [ax, az] = soft(s + ahead, 3),
        near = Math.max(0, 1 - Math.hypot(ax - x, az - z)) / el; // at the end of the line the point ahead comes under the feet: keep it one meter in front
      let y = 0;
      for (let k = -3; k <= 3; k++) {
        const [a, b] = soft(s + k * 0.12, SOFT);
        y += land.heightAt(a, b) / 7;
      }
      A.set(ax + (ex - bx) * near, y + EYE * 0.92 + (land.heightAt(ax, az) - y) * 0.6, az + (ez - bz) * near);
      let w = 0;
      for (let i = 0; i < look.length; i++) {
        const q = look[i],
          n = look[i + 1]?.s ?? 1e9,
          k = clamp((s - q.s) / 4) * clamp((n - s) / 4);
        if (q.at && k > 0) {
          const e = k * k * (3 - 2 * k);
          A.lerp(B.set(...q.at), e);
        }
      }
      cam.position.set(x, y + EYE + 0.012 * ease * Math.sin((s / 0.72) * Math.PI), z);
      cam.lookAt(A);
      cam.updateMatrixWorld();
    },
  };
}
