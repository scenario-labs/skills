// surface.js: what an effect does to the character itself. Rim flash, burns that follow the skin, dissolve. One patch, once, at load time.
import * as T from 'three/webgpu';
import {
  Fn, Loop, uniform, uniformArray, varying, texture, float, int, vec2, vec4, mix, select, smoothstep, max, abs, dot, pow, positionGeometry,
  positionWorld, normalViewGeometry, positionViewDirection, materialColor, materialRoughness, materialMetalness, materialEmissive,
} from 'three/tsl';
import { fireColor } from './core.js';

export function fxSurface(root, { noise, burns = 6, edge = [1, 0.42, 0.08], from = 'top' } = {}) {
  const flash = uniform(0),
    tint = uniform(new T.Vector3(1.6, 1.3, 1)),
    gone = uniform(0),
    span = uniform(new T.Vector2(0, 2)),
    heat = uniform(1),
    used = uniform(0, 'int'),
    uEdge = uniform(new T.Vector3(...edge)),
    meshes = [],
    spaces = new Map(), // one list of burns per bind space
    home = new Map(); // mesh to its list
  // The parts of one skinned body share their bind space, so a mark runs across their seams. Two crates with the same geometry do not: each keeps its own marks
  const spaceOf = (o) => {
    const s = o.isSkinnedMesh && o.skeleton,
      key = (s ? s.bones[0].uuid : '') + (s ? s.boneInverses[0] : o.matrixWorld).elements.map((v) => Math.round(v * 1e4));
    if (!spaces.has(key)) {
      const hits = Array.from({ length: burns }, () => new T.Vector4(1e6, 1e6, 1e6, 1)); // far away: no mark
      spaces.set(key, { hits, H: uniformArray(hits, 'vec4') });
    }
    return spaces.get(key);
  };
  const patch = (source, H) => {
    const m = source.isNodeMaterial ? source.clone() : new T.MeshStandardNodeMaterial().copy(source);
    // burns: distance measured on the bind pose (positionGeometry), so the mark follows the skin through every pose
    const bind = varying(positionGeometry),
      burn = Fn(() => {
        const a = float(0).toVar(),
          g = float(0).toVar();
        Loop({ start: int(0), end: used, type: 'int' }, ({ i }) => {
          const h = H.element(i),
            n = texture(noise, bind.xy.mul(2.3).add(bind.zx.mul(1.7))),
            d = bind.sub(h.xyz).length().div(h.w).add(n.r.sub(0.5).mul(0.6)).add(n.b.sub(0.5).mul(0.35));
          a.assign(max(a, smoothstep(1, 0.45, d)));
          g.assign(
            max(
              g,
              smoothstep(0.16, 0, abs(d.sub(0.62)))
                .mul(0.8)
                .add(smoothstep(0.1, 0, abs(n.b.sub(0.5))).mul(smoothstep(0.6, 0.3, d))),
            ),
          );
        });
        return vec2(a, g);
      })().toVar();
    // dissolve: height plus noise against one threshold. The same value drives the hole, the hot edge and the shadow
    const high = positionWorld.y.sub(span.x).div(span.y.sub(span.x)).clamp(),
      n = texture(noise, positionWorld.xy.mul(0.55).add(positionWorld.zy.mul(0.35))),
      front = (from === 'top' ? high : high.oneMinus()).mul(0.62).add(n.r.mul(0.26)).add(n.b.mul(0.12)),
      left = select(gone.greaterThan(0), float(1.02).sub(gone.mul(1.08)).sub(front), 1).toVar(); // gone = 0 must be whole, whatever the height of the pose
    const rim = pow(
        float(1)
          .sub(abs(dot(normalViewGeometry, positionViewDirection)))
          .max(0),
        3.6,
      ),
      lit = smoothstep(0.1, 0, left).mul(smoothstep(0, 0.02, gone));
    m.colorNode = vec4(
      materialColor.rgb.mul(burn.x.mul(-0.92).add(1)).mul(
        smoothstep(0.0, 0.22, left)
          .mul(smoothstep(0, 0.05, gone))
          .add(gone.lessThan(0.001).select(1, 0))
          .clamp(),
      ),
      1,
    );
    m.roughnessNode = mix(materialRoughness, 0.95, burn.x);
    m.metalnessNode = materialMetalness.mul(burn.x.oneMinus());
    m.emissiveNode = materialEmissive
      .add(tint.mul(rim.mul(2.4)).mul(flash))
      .add(fireColor(burn.y.mul(heat).mul(0.75)))
      .add(uEdge.mul(lit.pow(2).mul(4.5).add(lit.mul(1.1))));
    m.maskNode = left.greaterThan(0); // the shadow pass reads it too. A Discard() in colorNode or fragmentNode would leave the whole shadow on the floor
    return m;
  };
  root.updateWorldMatrix(true, true);
  root.traverse((o) => {
    if (!o.isMesh) return;
    const space = spaceOf(o);
    meshes.push(o);
    home.set(o, space);
    o.material = Array.isArray(o.material) ? o.material.map((m) => patch(m, space.H)) : patch(o.material, space.H);
  });
  const v = new T.Vector3();
  let turn = 0; // the oldest burn gives its place to the new one
  return {
    flash,
    gone,
    heat,
    span,
    tint,
    meshes,
    // p in world space. The mark is stored in bind space: undo the pose with the skin of the nearest vertex
    burn(p, radius) {
      let best = 1e9,
        id = 0,
        mesh = meshes[0];
      for (const o of meshes)
        for (let i = 0; i < o.geometry.attributes.position.count; i += 3) {
          o.getVertexPosition(i, v).applyMatrix4(o.matrixWorld);
          const d = v.distanceToSquared(p);
          if (d < best) {
            best = d;
            id = i;
            mesh = o;
          }
        }
      v.fromBufferAttribute(mesh.geometry.attributes.position, id);
      const k = turn++ % burns,
        s = mesh.geometry.boundingBox || (mesh.geometry.computeBoundingBox(), mesh.geometry.boundingBox),
        tall = s.max.y - s.min.y;
      for (const { hits } of spaces.values()) hits[k].set(1e6, 1e6, 1e6, 1);
      home.get(mesh).hits[k].set(v.x, v.y, v.z, (radius * tall) / (span.value.y - span.value.x));
      used.value = Math.min(burns, used.value + 1);
      return Math.sqrt(best);
    },
    clear() {
      used.value = turn = 0;
      flash.value = 0;
      gone.value = 0;
    },
  };
}
