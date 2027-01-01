// Boulders seated on the ground, in families: one big, a few middle, many small around it. Stones never lie evenly.
import { T, S, U } from './air.js';
import { rng, noise } from './noise.js';
import { send, watch } from './leaf.js';
import { boulder } from './rock.js';
const { attribute, Fn, float, uint, vec2, vec3, mix, smoothstep, hash, instanceIndex, cameraPosition, cameraViewMatrix, varying } = S;
export function makeStones(land, material, { clusters = [], scatter = 0, area = null, keep = () => true, seed = 1234, shapes = 6, sink = 0.34 } = {}) {
  const r = rng(seed),
    G = Array.from({ length: shapes }, (_, i) => [4, 3, 2].map((d) => boulder(i + 1, d, { flat: 0.62 + (0.22 * ((i * 7) % 5)) / 4 }))),
    L = G.map(() => []),
    up = new T.Vector3(0, 1, 0),
    o = new T.Object3D(),
    g = new T.Group();
  g.name = 'stones';
  g.items = [];
  const put = (x, z, s) => {
    if (!keep(x, z, s)) return;
    const e = s * 0.55,
      y = Math.min(
        ...[
          [0, 0],
          [e, 0],
          [-e, 0],
          [0, e],
          [0, -e],
        ].map(([a, b]) => land.heightAt(x + a, z + b)),
      ),
      n = land
        .normalAt(x, z, Math.max(0.6, s * 0.6))
        .lerp(up, 0.55)
        .normalize(),
      v = (r() * shapes) | 0; // seated on the lowest point under it, leaning half as much as the slope
    o.position.set(x, y + s * (0.7 - 2 * 0.7 * sink), z);
    o.quaternion.setFromUnitVectors(up, n).multiply(new T.Quaternion().setFromAxisAngle(up, r() * 6.283));
    o.scale.set(s * (0.85 + r() * 0.3), s * (0.8 + r() * 0.35), s * (0.85 + r() * 0.4));
    o.updateMatrix();
    L[v].push({ m: o.matrix.clone(), p: o.position.clone(), s });
    const e2 = o.matrix.elements,
      A = G[v][2].attributes.position;
    let low = 1e9;
    for (let i = 0; i < A.count; i++) low = Math.min(low, e2[1] * A.getX(i) + e2[5] * A.getY(i) + e2[9] * A.getZ(i) + e2[13]);
    g.items.push({ x, z, s, y: low, r: s * 0.55 });
  }; // y: the lowest point, so a check can say whether it floats
  for (const [x, z, n, spread, big] of clusters)
    for (let i = 0; i < n; i++) {
      const a = r() * 6.283,
        d = i ? big * 0.7 + Math.sqrt(r()) * spread : 0;
      put(x + Math.cos(a) * d, z + Math.sin(a) * d, i ? big * (0.1 + 0.55 * r() ** 2.4) : big);
    }
  if (area) for (let i = 0; i < scatter; i++) put(area[0] + r() * (area[1] - area[0]), area[2] + r() * (area[3] - area[2]), 0.07 + 0.42 * r() ** 4);
  L.forEach((list, v) =>
    G[v].forEach((geo, l) => {
      const m = new T.InstancedMesh(geo, material, Math.max(1, list.length));
      m.count = 0;
      m.frustumCulled = false;
      m.castShadow = l < 2;
      m.receiveShadow = true;
      m.name = `stone${v}_${l}`;
      g.add(m);
    }),
  );
  const fr = new T.Frustum(),
    pm = new T.Matrix4(),
    sp = new T.Sphere(),
    lens = new T.Vector3();
  const moved = watch();
  g.update = (cam) => {
    if (!moved(cam)) return;
    pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    fr.setFromProjectionMatrix(pm, cam.coordinateSystem, cam.reversedDepth);
    cam.getWorldPosition(lens);
    L.forEach((list, v) => {
      const n = [0, 0, 0];
      for (const q of list) {
        const d = q.p.distanceTo(lens);
        sp.center.copy(q.p);
        sp.radius = q.s * 1.5 + (d < 60 ? 4 : 0);
        if (d > 420 * q.s + 30 || !fr.intersectsSphere(sp)) continue;
        const k = q.s / d,
          l = k > 0.055 ? 0 : k > 0.014 ? 1 : 2;
        g.children[v * 3 + l].setMatrixAt(n[l]++, q.m);
      }
      for (let l = 0; l < 3; l++) {
        const c = g.children[v * 3 + l];
        c.count = n[l];
        c.visible = n[l] > 0;
        send(c.instanceMatrix, n[l]);
      }
    });
  };
  return g; // detail follows the size on screen: 5,120, 1,280 or 320 triangles
}

// What lies on the ground at the walker's feet: pebbles and fallen leaves. Two draws, no work on the processor: each piece lives in a square that wraps around the lens, so its place in the world never moves
export function makeLitter(land, { box = 17, pebbles = 1700, leaves = 3600, colors = [[0.5, 0.3, 0.05], [0.36, 0.13, 0.03], [0.24, 0.13, 0.06]] } = {}) {
  const g = new T.Group();
  g.name = 'litter';
  const make = (geo, count, leaf) => {
    const q = new T.InstancedBufferGeometry(),
      m = new T.MeshStandardNodeMaterial({ metalness: 0, side: leaf ? T.DoubleSide : T.FrontSide }),
      k = leaf ? 'lf' : 'pb',
      vN = varying(vec3(0), k + 'N'),
      vC = varying(vec3(0), k + 'C'),
      vP = varying(vec3(0), k + 'P');
    q.setAttribute('position', geo.attributes.position);
    q.setAttribute('normal', geo.attributes.normal);
    q.setIndex(geo.index);
    q.instanceCount = count;
    m.positionNode = Fn(() => {
      const i = instanceIndex.add(uint(leaf ? 50000 : 0)),
        h = [0, 7919, 15485863, 32452843, 49979687].map((o) => hash(i.add(uint(o))).toVar()),
        c = cameraPosition.xz.sub(box / 2),
        p = vec2(h[0], h[1]).mul(box).sub(c).div(box).fract().mul(box).add(c).toVar(),
        M = land.mapB(p).level(0).toVar(), // grass, shore, path, forest
        y = land.height(p).toVar(),
        d = p.distance(cameraPosition.xz),
        near = smoothstep(box * 0.5, box * 0.36, d),
        up = land.above(vec3(p.x, y, p.y)).toVar(), // over the water
        bank = M.y.max(smoothstep(0.1, 0, up)).toVar();
      const many = leaf ? mix(mix(float(0.62), float(1), M.w), float(0.3), M.z.max(bank)).mul(S.step(0.012, up)) : mix(mix(float(0.34), float(1), bank), float(0.12), M.z).mul(S.step(-1.7, up)),
        size = (leaf ? h[3].mul(0.014).add(0.013) : h[3].mul(h[3]).mul(h[3]).mul(0.03).add(0.008).mul(mix(float(1), float(2.3), bank))).mul(near).mul(S.step(h[2], many)).toVar();
      const a = h[4].mul(6.283),
        co = S.cos(a),
        si = S.sin(a),
        tip = leaf ? h[2].mul(37).fract().sub(0.5).mul(1.5) : h[2].mul(37).fract().sub(0.5).mul(0.7),
        ct = S.cos(tip),
        st = S.sin(tip),
        turn = (v) => {
          const x = v.x.mul(ct).sub(v.y.mul(st)),
            u = v.x.mul(st).add(v.y.mul(ct));
          return vec3(x.mul(co).add(v.z.mul(si)), u, v.z.mul(co).sub(x.mul(si)));
        };
      const flat = leaf ? vec3(1, 1, 1) : vec3(1, h[0].mul(29).fract().mul(0.3).add(0.42), h[1].mul(31).fract().mul(0.35).add(0.7)),
        P = turn(attribute('position').mul(flat)).mul(size).add(vec3(p.x, y.add(leaf ? size.mul(0.35) : size.mul(0.16)), p.y));
      vN.assign(turn(attribute('normal').div(flat)));
      vP.assign(P);
      const t = h[2].mul(53).fract();
      if (leaf) {
        const [a0, b0, c0] = colors.map((v) => vec3(...v));
        vC.assign(mix(mix(a0, b0, smoothstep(0.3, 0.7, t)), c0, S.step(0.72, h[4])).mul(h[3].mul(0.5).add(0.7)));
      } else {
        const wet = smoothstep(0.12, 0.03, up);
        vC.assign(
          mix(vec3(0.2, 0.195, 0.19), vec3(0.33, 0.28, 0.225), t)
            .mul(h[4].mul(0.7).add(0.55))
            .mul(mix(float(1), float(0.5), wet))
            .mul(mix(vec3(1), vec3(0.8, 0.86, 0.6), smoothstep(-0.05, -0.8, up))),
        );
      }
      return P;
    })();
    m.colorNode = vC;
    m.normalNode = cameraViewMatrix.transformDirection(leaf ? vN.normalize().mul(S.faceDirection) : vN.normalize());
    m.roughnessNode = leaf ? float(0.75) : mix(float(0.85), float(0.35), smoothstep(0.12, 0.03, land.above(vP)).mul(smoothstep(-0.03, 0.01, land.above(vP))));
    m.receivedShadowNode = Fn(([s]) => s.mul(land.sunVis(vP.xz)));
    const o = new T.Mesh(q, m);
    o.frustumCulled = false;
    o.receiveShadow = true;
    o.name = leaf ? 'fallen leaves' : 'pebbles';
    g.add(o);
  };
  const ico = new T.IcosahedronGeometry(1, 1);
  ico.deleteAttribute('uv');
  const p = ico.attributes.position,
    at = new Map(),
    P = [],
    I = [];
  for (let i = 0; i < p.count; i++) {
    const key = [p.getX(i), p.getY(i), p.getZ(i)].map((v) => v.toFixed(3)).join();
    if (!at.has(key)) {
      at.set(key, P.length / 3);
      const k = 1 + 0.16 * noise(p.getX(i) * 1.9 + 4, p.getZ(i) * 1.9 + p.getY(i));
      P.push(p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k);
    }
    I.push(at.get(key));
  }
  const stone = new T.BufferGeometry();
  stone.setAttribute('position', new T.Float32BufferAttribute(P, 3));
  stone.setIndex(I);
  stone.computeVertexNormals();
  make(stone, pebbles, false);
  const lf = new T.BufferGeometry(); // a leaf folded along its spine, tip and stem curled up
  lf.setAttribute('position', new T.Float32BufferAttribute([-1.1, 0.35, 0, -0.35, 0.14, 0.5, 0.45, 0.16, 0.42, 1.15, 0.3, 0, 0.45, 0.2, -0.4, -0.35, 0.1, -0.52, 0, 0, 0], 3));
  lf.setIndex([0, 1, 6, 1, 2, 6, 2, 3, 6, 3, 4, 6, 4, 5, 6, 5, 0, 6]);
  lf.computeVertexNormals();
  make(lf, leaves, true);
  return g;
}
