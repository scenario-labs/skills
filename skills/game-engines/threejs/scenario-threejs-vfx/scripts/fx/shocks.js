// shocks.js: any number of shockwaves in ONE screen pass. Offsets are summed, the picture is read once.
import * as T from 'three/webgpu';
import {
  Fn, Loop, uniform, uniformArray, float, int, vec2, vec3, vec4, screenUV, getViewPosition, dot, length, normalize, smoothstep, max, exp, If,
} from 'three/tsl';
import { fxTime } from './core.js';

export function createShocks(camera, { max: count = 12 } = {}) {
  const rows = Array.from({ length: count * 2 }, () => new T.Vector4(0, 0, 0, -1e6)),
    data = uniformArray(rows, 'vec4'),
    used = uniform(0, 'int'),
    inv = uniform(new T.Matrix4()),
    aspect = uniform(1),
    list = [],
    v = new T.Vector3();
  // at: world position. radius: meters reached at the end. strength: share of the screen height, .02 is strong
  const fire = ({ at, radius = 3, life = 0.45, width = 0.35, strength = 0.02, now = fxTime.value, delay = 0 }) => {
    list.push({ at: at.clone(), radius, life, width, strength, t: now + delay });
    if (list.length > 64) list.shift();
  };
  // once per frame: only the living waves are sent. The finished ones stay in the list, so that an earlier moment can be drawn again
  function update(now = fxTime.value) {
    let n = 0;
    camera.updateWorldMatrix(true, false); // the renderer does it later: without this line the wave follows the camera one frame late
    inv.value.copy(camera.projectionMatrixInverse);
    aspect.value = camera.aspect;
    for (const w of list) {
      const u = (now - w.t) / w.life;
      if (u < 0 || u > 1 || n >= count) continue;
      v.copy(w.at).applyMatrix4(camera.matrixWorldInverse);
      const k = 1 - (1 - u) ** 3;
      rows[n * 2].set(v.x, v.y, v.z, w.radius * k);
      rows[n * 2 + 1].set(w.width * (0.35 + 0.65 * k), w.strength * (1 - u) ** 1.5, 0, 0);
      n++;
    }
    used.value = n;
    return n;
  }
  // depth: texture node of the main pass. Gives the offset in xy and the light of the fronts in z
  const offset = (depth) =>
    Fn(() => {
      const sum = vec3(0).toVar();
      If(used.greaterThan(0), () => {
        const p = getViewPosition(screenUV, depth.sample(screenUV).r, inv).toVar(),
          far = length(p),
          ray = p.div(far).toVar();
        Loop({ start: int(0), end: used, type: 'int' }, ({ i }) => {
          const a = data.element(i.mul(2)),
            b = data.element(i.mul(2).add(1)),
            along = dot(a.xyz, ray),
            out = ray.mul(along).sub(a.xyz),
            d = length(out).toVar(); // closest approach of the view ray to the center: a sphere seen from any side, at any distance
          const q = d.sub(a.w).div(b.x),
            front = exp(q.mul(q).mul(-4)).mul(smoothstep(0, 0.3, d)),
            clear = smoothstep(along.sub(a.w).sub(0.3), along.sub(a.w).add(0.3), far) // what stands in front of the sphere is not bent
              .mul(smoothstep(a.w.add(0.01).negate(), 0, along)); // nor is anything by a sphere that stands behind the camera
          const k = front.mul(q.negate().mul(1.6).add(0.4)).mul(b.y).mul(clear);
          sum.addAssign(
            vec3(
              normalize(out.xy.add(1e-5))
                .mul(vec2(float(1).div(aspect), -1))
                .mul(k),
              front.mul(b.y).mul(clear),
            ),
          );
        });
      });
      return sum;
    })();
  return {
    fire,
    update,
    offset,
    clear: () => {
      list.length = 0;
    },
    count: used,
    get living() {
      return used.value;
    },
  };
}
