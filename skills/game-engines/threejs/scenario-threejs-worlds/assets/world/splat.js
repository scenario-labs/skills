// A generated or scanned place made of splats, turned into a place one can walk in: scale, crop, budget, floor and walls, real shadows, limits.
import { T, S } from './air.js';
import { clamp } from './noise.js';
import { GaussianSplat } from 'three/addons/objects/GaussianSplat.js';
import { createGaussianSplatGeometry, SH_BAND_WORDS } from 'three/addons/utils/GaussianSplatUtils.js';
const { Fn, vec3, vec4, mix } = S;

const ODD = [
  [1, 1, 0],
  [1, 0, 0, 1, 0],
  [1, 0, 1, 1, 0, 1, 0],
]; // in the order of the file, bands 1 to 3
// geo: what the loader returns. up: -1 when the file is y down (most are). eye: height of the camera that saw the place, it gives the scale.
// The core sort has 4,096 steps for the whole bounding sphere: one stray splat 80 km away puts every near one in the same step. Crop first, always.
// bands: how many bands of view-dependent color to keep when the file has them, 0 to 3. A generated place has none. A photographed one holds its reflections there: 13 words per splat for three bands
export function prepare(geo, { up = -1, eye = 1.65, radius = 2500, budget = 1.2e6, faint = 0.05, scale = null, thin = 'random', bands = 3 } = {}) {
  const P = geo.attributes.position.array,
    C = geo.attributes.covariance.array,
    K = geo.attributes.color.array,
    n = P.length / 3,
    solid = (i) => K[i * 4 + 3] > 150,
    size = (i) => Math.sqrt(Math.max(C[i * 6], C[i * 6 + 3], C[i * 6 + 5]));
  const under = [];
  for (let i = 0; i < n; i++) {
    const r = Math.hypot(P[i * 3], P[i * 3 + 2]);
    if (solid(i) && P[i * 3 + 1] * up < 0 && r < 2 && size(i) < 0.4) under.push(-P[i * 3 + 1] * up);
  }
  under.sort((a, b) => a - b);
  const drop = under[under.length >> 1],
    k = scale ?? eye / drop; // the median solid splat under the camera is the floor
  const score = new Float32Array(n);
  let far = 0,
    pale = 0;
  for (let i = 0; i < n; i++) {
    const r = Math.hypot(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]) * k,
      a = K[i * 4 + 3] / 255;
    if (r > radius) {
      far++;
      continue;
    }
    if (a < faint) {
      pale++;
      continue;
    }
    const e = [C[i * 6], C[i * 6 + 3], C[i * 6 + 5]].map((v) => Math.sqrt(v) * k).sort((x, y) => y - x);
    score[i] = (a * e[0] * e[1]) / Math.max(1.5, r) ** 2;
  } // what a splat covers on screen, seen from the start
  const alive = score.filter((s) => s > 0).sort(),
    keep = Math.min(1, budget / alive.length),
    ids = [];
  let grow = 1;
  if (thin === 'importance') {
    const cut = keep < 1 ? alive[alive.length - Math.floor(budget)] : 0;
    for (let i = 0; i < n; i++) if (score[i] > 0 && score[i] >= cut) ids.push(i);
  } else {
    let seed = 7;
    const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    grow = 1 / keep;
    for (let i = 0; i < n; i++) if (score[i] > 0 && r() < keep) ids.push(i);
  } // drop at random and enlarge the rest so that the surfaces stay closed
  const p = new Float32Array(ids.length * 3),
    c = new Float32Array(ids.length * 6),
    q = new Uint8Array(ids.length * 4),
    s = up;
  ids.forEach((i, j) => {
    p.set([P[i * 3] * k, P[i * 3 + 1] * k * s, P[i * 3 + 2] * k * s], j * 3);
    const o = i * 6,
      k2 = k * k * grow;
    c.set([C[o] * k2, C[o + 1] * k2 * s, C[o + 2] * k2 * s, C[o + 3] * k2, C[o + 4] * k2, C[o + 5] * k2], j * 6);
    const edge = clamp((radius - Math.hypot(p[j * 3], p[j * 3 + 1], p[j * 3 + 2])) / (radius * 0.2));
    q.set([K[i * 4], K[i * 4 + 1], K[i * 4 + 2], K[i * 4 + 3] * edge], j * 4);
  }); // the rim fades into the panorama
  const sh = {};
  for (let b = 1; b <= bands && geo.attributes['sphericalHarmonics' + b]; b++) {
    const from = geo.attributes['sphericalHarmonics' + b],
      w = from.itemSize,
      out = (sh['sh' + b] = new Uint32Array(ids.length * w));
    ids.forEach((i, j) => {
      for (let a = 0; a < w; a++) out[j * w + a] = from.array[i * w + a];
    });
    if (up > 0) continue;
    const bytes = new Uint8Array(out.buffer); // half a turn around x changes the sign of the terms that are odd in y and z together
    for (let j = 0; j < bytes.length; j += w * 4)
      ODD[b - 1].forEach((odd, a) => {
        if (odd) for (let n = 0; n < 3; n++) bytes[j + a * 3 + n] = Math.min(255, 256 - bytes[j + a * 3 + n]);
      });
  }
  const geometry = createGaussianSplatGeometry(p, c, q, sh);
  Object.assign(geometry.userData, geo.userData); // antialiased: said by the file, read by GaussianSplat
  return { geometry, scale: k, stats: { read: n, far, pale, overBudget: alive.length - ids.length, kept: ids.length } };
}

// Splat colors are display values with the light already in them. Decode them, then let real shadows of real objects darken them.
// All fragments of a splat share the depth of its center: the clip position gives a world position, and a world position is all a shadow map asks for.
// lit: (xz, p) => 0..1, where the baked picture is in the sun. A place already in shade must not be darkened a second time. p is the point itself: keep the shade of a scanned object off the object with p.y.
// casters: the real objects. Splats overlap dozens of times on every pixel, so a shadow read in each fragment is dear: it is read only where one of them can throw shade. Call object.update() after a caster moved.
export function splatObject(geometry, { sun = null, shade = [0.36, 0.39, 0.46], contact = null, lit = null, casters = null } = {}) {
  const o = new GaussianSplat(geometry),
    m = o.material,
    base = m.colorNode,
    ready = m.vertexNode,
    at = S.varying(
      Fn(({ renderer }) => {
        const clip = (renderer.backend.isWebGLBackend && o._sphericalHarmonicsVertexNode) || ready, // with view-dependent color, the fallback has a vertex stage of its own
          v = S.cameraProjectionMatrixInverse.mul(clip).toVar();
        return S.cameraWorldMatrix.mul(vec4(v.xyz.div(v.w), 1)).xyz;
      })(),
      'splatAt',
    ),
    areas = casters ? [sun, contact].filter(Boolean).map((l) => shadeArea(l, casters)) : [],
    near = areas.length ? S.varying(areas.map((a) => a.at(at)).reduce((a, b) => a.max(b)), 'splatNear') : S.float(1);
  if (sun || contact) m.receivedShadowPositionNode = at;
  // One shadow node per lamp, read by the lit meshes and by the splats. S.shadow( lamp ) alone makes a second one: the map is drawn twice, and needsUpdate serves only the first
  const fall = lampShade;
  [sun, contact].forEach((l) => l && fall(l)); // now, not when the material is built: a mesh built first would have made its own
  m.colorNode = Fn(({ renderer }) => {
    if ((sun || contact) && !renderer.shadowMap.enabled) throw new Error('splatObject: set renderer.shadowMap.enabled = true before the first frame'); // without it the shadow node returns nothing, and the error names something else
    const b = base.toVar(),
      c = S.sRGBTransferEOTF(b.rgb).toVar();
    if (sun || contact)
      S.If(near.greaterThan(0.001), () => {
        if (sun)
          c.mulAssign(
            mix(
              vec3(1),
              vec3(...shade),
              fall(sun)
                .oneMinus()
                .mul(lit ? lit(at.xz, at) : 1),
            ),
          );
        if (contact) c.mulAssign(mix(vec3(0.45, 0.43, 0.42), vec3(1), fall(contact)));
      });
    return vec4(c, b.a);
  })();
  o.update = () => areas.forEach((a) => a.update());
  sortFromInside(o);
  return o;
}
const lampShade = (lamp) => (lamp.userData.realShade ??= lamp.shadow.shadowNode ??= S.shadow(lamp)); // the shade of real objects alone, also after scanShade() has added that of the scan for the meshes
// where shade can fall, seen from the lamp: the boxes of the casters on a small map
function shadeArea(light, casters, { n = 64, pad = 0.2 } = {}) {
  const c = light.shadow.camera,
    D = new Uint8Array(n * n),
    t = new T.DataTexture(D, n, n, T.RedFormat),
    view = S.uniform(new T.Matrix4()),
    box = new T.Box3(),
    v = new T.Vector3(),
    w = c.right - c.left,
    h = c.top - c.bottom;
  const update = () => {
    light.updateMatrixWorld();
    light.target.updateMatrixWorld();
    c.position.setFromMatrixPosition(light.matrixWorld);
    c.lookAt(v.setFromMatrixPosition(light.target.matrixWorld));
    c.updateMatrixWorld();
    view.value.copy(c.matrixWorld).invert();
    D.fill(0);
    for (const o of casters) {
      box.setFromObject(o);
      const r = [1e9, 1e9, -1e9, -1e9];
      for (let i = 0; i < 8; i++) {
        v.set(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).applyMatrix4(view.value);
        r[0] = Math.min(r[0], v.x);
        r[1] = Math.min(r[1], v.y);
        r[2] = Math.max(r[2], v.x);
        r[3] = Math.max(r[3], v.y);
      }
      const q = [(r[0] - pad - c.left) / w, (r[1] - pad - c.bottom) / h, (r[2] + pad - c.left) / w, (r[3] + pad - c.bottom) / h].map((k) => Math.floor(clamp(k) * (n - 1)));
      for (let y = q[1]; y <= q[3]; y++) D.fill(255, y * n + q[0], y * n + q[2] + 1);
    }
    t.needsUpdate = true;
  };
  update();
  return {
    update,
    at: (p) => {
      const q = view.mul(vec4(p, 1)).xy.sub(S.vec2(c.left, c.bottom)).div(S.vec2(w, h));
      return S.textureLoad(t, S.ivec2(q.clamp(0, 1).mul(n - 1))).r;
    },
  };
}

// Standing inside a place breaks the core sort on WebGPU (r188). Its last bin holds the nearest splats and all those behind the camera, and the exclusive PrefixSum gives that bin a wrong start:
// its write at index count is out of range and lands on the last element. Seen from outside the bin is empty and nothing shows. So: the last bin stays empty, and what is behind the camera goes to the one before it (drawn last, right when one walks backward: core sorts again when the view turns by 1.8 degrees, not when it only moves, and that is correct).
// The other bins follow the logarithm of depth: near splats keep their precision even when a stray one lies kilometers away. The fallback sorts in JavaScript and gets the same bins.
// Core sorts when the view turns, never when it moves: what stood behind the visitor comes into the picture unsorted. every: meters without a turn before the next sort
export function sortFromInside(o, near = 0.15, every = 5) {
  const s = o._sort,
    n = s.binCount,
    at = S.storage(o._buffers.centerAttribute, 'vec4', o._buffers.count).toReadOnly();
  s.setBinNode(() => {
    const d = o._sortMatrix
        .mul(vec4(at.element(S.instanceIndex).xyz, 1))
        .z.negate()
        .toVar(),
      far = o._sortDepthRange.y.max(near * 2),
      k = d.max(near).div(near).log().div(far.div(near).log()).clamp(0, 1);
    return S.uint(n - 2).sub(S.uint(k.mul(n - 2)));
  });
  o._sortCPU = () => {
    const e = o._sortMatrix.value.elements,
      P = o._positionAttribute.array,
      k = (n - 2) / Math.log(Math.max(near * 2, o._sortDepthRange.value.y) / near);
    s.computeCPU((i) => {
      const j = i * 3,
        d = -(e[2] * P[j] + e[6] * P[j + 1] + e[10] * P[j + 2] + e[14]);
      return n - 2 - Math.min(n - 2, d <= near ? 0 : Math.floor(Math.log(d / near) * k));
    });
  };
  const sorted = new T.Vector3(1e9, 0, 0),
    here = new T.Vector3(),
    core = o.updateSort.bind(o);
  o.updateSort = (renderer, camera) => {
    if (here.setFromMatrixPosition(camera.matrixWorld).distanceTo(sorted) > every) o._lastSortDirection.set(0, 0, 0);
    const did = core(renderer, camera);
    if (did) sorted.copy(here);
    return did;
  };
  return o;
}

// The scan as something that casts: small solids on one splat in `every`, on a layer that no camera of the page sees.
// part: one part of a joined geometry. swell: how far a solid reaches past its splat, so that a wall lets no light through. floor: leaves out what lies on the ground, which would shade the feet of everything.
export function solids(geometry, { every = 12, layer = 2, floor = null, above = 0.15, swell = 1.3, size = [0.015, 0.25], part = null, seen = null } = {}) {
  const P = geometry.attributes.position.array,
    C = geometry.attributes.covariance.array,
    K = geometry.attributes.color.array,
    { start, count } = part === null ? { start: 0, count: P.length / 3 } : geometry.userData.parts[part],
    list = [];
  let seed = 11;
  for (let i = start; i < start + count; i++) {
    seed = (seed * 16807) % 2147483647;
    if (seed > 2147483647 / every || K[i * 4 + 3] < 150) continue;
    const x = P[i * 3],
      y = P[i * 3 + 1],
      z = P[i * 3 + 2],
      e = [C[i * 6], C[i * 6 + 3], C[i * 6 + 5]].sort((a, b) => b - a),
      r = Math.sqrt(every * Math.sqrt(e[0] * e[1])) * swell;
    if (e[0] > 0.16 || (floor && y < floor.heightAt(x, z) + above) || (seen && !seen(x, y, z))) continue;
    list.push(x, y, z, clamp(r, ...size));
  }
  const o = new T.InstancedMesh(new T.OctahedronGeometry(1), new T.MeshBasicMaterial(), list.length / 4),
    M = o.instanceMatrix.array;
  for (let i = 0, j = 0; i < list.length; i += 4, j += 16) {
    M[j] = M[j + 5] = M[j + 10] = list[i + 3];
    M.set([list[i], list[i + 1], list[i + 2], 1], j + 12);
  }
  o.castShadow = true;
  o.frustumCulled = false;
  o.layers.set(layer);
  o.name = 'solids of the scan';
  return o;
}
// Real meshes stand in the shade of the scan. The solids get a shadow map of their own, drawn once: on the map of the lamp they would also darken the splats, which hold that shade already.
// Call it before the first frame, and add the returned object to the scene. reach: how many meters behind the lamp a wall still counts, for a low sun. After a move of the lamp: object.redraw()
export function scanShade(geometry, light, { reach = 60, map = 2048, layer = 2, ...rest } = {}) {
  const main = light.shadow.camera,
    far = new T.DirectionalLight(), // the same direction from farther back: with a negative near plane instead, nothing is cast
    s = far.shadow,
    c = s.camera,
    v = new T.Vector3(),
    q = new T.Vector3(),
    aim = () => {
      light.updateWorldMatrix(true, false);
      light.target.updateWorldMatrix(true, false);
      far.position.setFromMatrixPosition(light.matrixWorld);
      far.target.position.setFromMatrixPosition(light.target.matrixWorld);
      far.position.addScaledVector(v.subVectors(far.position, far.target.position).normalize(), reach);
      far.updateMatrixWorld();
      far.target.updateMatrixWorld();
    };
  Object.assign(c, { left: main.left, right: main.right, top: main.top, bottom: main.bottom, near: 0.5, far: reach + main.far });
  c.layers.set(layer);
  c.updateProjectionMatrix();
  s.mapSize.set(map, map);
  s.radius = 2;
  s.normalBias = 0.03;
  s.bias = -0.0003;
  s.autoUpdate = false;
  s.needsUpdate = true;
  aim();
  c.position.copy(far.position);
  c.lookAt(far.target.position);
  c.updateMatrixWorld();
  const inv = c.matrixWorld.clone().invert(),
    o = solids(geometry, {
      layer,
      seen: (x, y, z) => {
        q.set(x, y, z).applyMatrix4(inv);
        return q.x > c.left - 0.3 && q.x < c.right + 0.3 && q.y > c.bottom - 0.3 && q.y < c.top + 0.3 && -q.z > c.near && -q.z < c.far;
      },
      ...rest,
    });
  light.shadow.shadowNode = lampShade(light).mul(S.shadow(far, s));
  o.shadow = s;
  o.redraw = () => {
    aim();
    s.needsUpdate = true;
  };
  return o;
}

// Two captures, one object. Core sorts each GaussianSplat alone, so two that overlap are drawn one after the other: join them in one geometry.
// parts: [{ geometry, matrix, gain, keep }]. matrix: turn, uniform scale, position. gain: light of each channel, linear, from match(). keep: (x, y, z) in the scene => false to leave a splat out, such as the ground under a scanned object.
export function join(parts) {
  const jobs = parts.map((p) => {
      const M = p.matrix ?? new T.Matrix4(),
        at = new T.Vector3(),
        turn = new T.Quaternion(),
        k = new T.Vector3();
      M.decompose(at, turn, k);
      if (Math.max(k.x, k.y, k.z) / Math.min(k.x, k.y, k.z) > 1.001 || M.determinant() < 0) throw new Error('join: one scale for the three axes, and no mirror');
      const P = p.geometry.attributes.position.array,
        n = P.length / 3,
        ids = [],
        e = M.elements,
        q = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        const x = P[i * 3],
          y = P[i * 3 + 1],
          z = P[i * 3 + 2];
        for (let a = 0; a < 3; a++) q[i * 3 + a] = e[a] * x + e[4 + a] * y + e[8 + a] * z + e[12 + a];
        if (!p.keep || p.keep(q[i * 3], q[i * 3 + 1], q[i * 3 + 2])) ids.push(i);
      }
      return { g: p.geometry, ids, q, k: k.x, R: new T.Matrix4().makeRotationFromQuaternion(turn).elements, still: Math.abs(turn.w) > 1 - 1e-9, gain: p.gain ?? [1, 1, 1] };
    }),
    total = jobs.reduce((a, j) => a + j.ids.length, 0),
    band = (g) => [3, 2, 1].find((b) => g.attributes['sphericalHarmonics' + b]) ?? 0,
    top = Math.max(...jobs.map((j) => band(j.g))),
    pos = new Float32Array(total * 3),
    cov = new Float32Array(total * 6),
    col = new Uint8ClampedArray(total * 4),
    sh = {};
  for (let b = 1; b <= top; b++) sh['sh' + b] = new Uint32Array(total * SH_BAND_WORDS[b]).fill(0x80808080); // a part without bands gets zeros
  let to = 0,
    clipped = 0;
  const ranges = [];
  for (const { g, ids, q, k, R, still, gain } of jobs) {
    const C = g.attributes.covariance.array,
      K = g.attributes.color.array,
      r = (i, j) => R[j * 4 + i],
      f = gain.map((v) => v ** (1 / 2.4)), // sRGB: display + 0.055 is a power of light, so more light is a factor on it, for the base color and for the bands alike
      lut = gain.map((v) => Float32Array.from({ length: 256 }, (_, i) => toDisplay(toLight(i / 255) * v) * 255));
    ids.forEach((i, n) => {
      const j = to + n,
        o = i * 6,
        s = [C[o], C[o + 1], C[o + 2], C[o + 1], C[o + 3], C[o + 4], C[o + 2], C[o + 4], C[o + 5]],
        t = (a, b) => {
          let v = 0;
          for (let x = 0; x < 3; x++) for (let y = 0; y < 3; y++) v += r(a, x) * s[x * 3 + y] * r(b, y);
          return v * k * k;
        };
      pos.set([q[i * 3], q[i * 3 + 1], q[i * 3 + 2]], j * 3);
      cov.set([t(0, 0), t(0, 1), t(0, 2), t(1, 1), t(1, 2), t(2, 2)], j * 6);
      for (let a = 0; a < 3; a++) {
        const v = lut[a][K[i * 4 + a]];
        if (v > 255.5) clipped++;
        col[j * 4 + a] = v;
      }
      col[j * 4 + 3] = K[i * 4 + 3];
    });
    for (let b = 1; b <= band(g); b++) {
      const w = SH_BAND_WORDS[b] * 4,
        m = 2 * b + 1,
        M = still ? null : turnBand(b, R),
        from = new Uint8Array(g.attributes['sphericalHarmonics' + b].array.buffer, g.attributes['sphericalHarmonics' + b].array.byteOffset),
        out = new Uint8ClampedArray(sh['sh' + b].buffer);
      ids.forEach((i, n) => {
        const a = i * w,
          z = (to + n) * w;
        for (let c = 0; c < 3; c++)
          for (let y = 0; y < m; y++) {
            let v = 0;
            if (M) for (let x = 0; x < m; x++) v += M[y * m + x] * (from[a + x * 3 + c] - 128);
            else v = from[a + y * 3 + c] - 128;
            out[z + y * 3 + c] = 128 + v * f[c];
          }
      });
    }
    ranges.push({ start: to, count: ids.length });
    to += ids.length;
  }
  const geometry = createGaussianSplatGeometry(pos, cov, new Uint8Array(col.buffer), sh);
  Object.assign(geometry.userData, jobs.reduce((a, j) => (j.ids.length > a.ids.length ? j : a)).g.userData, { parts: ranges, clipped: clipped / (total * 3) }); // antialiased is one flag for the object: that of the larger part
  return geometry;
}
const toLight = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4),
  toDisplay = (v) => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055),
  // the functions core multiplies the coefficients with, in its order and with its signs
  BAND = [
    (x, y, z) => [-0.4886025 * y, 0.4886025 * z, -0.4886025 * x],
    (x, y, z) => [1.0925484 * x * y, -1.0925484 * y * z, 0.3153915 * (2 * z * z - x * x - y * y), -1.0925484 * x * z, 0.5462742 * (x * x - y * y)],
    (x, y, z) => {
      const a = x * x,
        b = y * y,
        c = z * z;
      return [-0.5900436 * y * (3 * a - b), 2.8906114 * x * y * z, -0.4570458 * y * (4 * c - a - b), 0.3731763 * z * (2 * c - 3 * a - 3 * b), -0.4570458 * x * (4 * c - a - b), 1.4453057 * z * (a - b), -0.5900436 * x * (a - 3 * b)];
    },
  ];
// The matrix that turns the coefficients of one band, for any rotation: the product of the old and the new functions, summed over 32 directions that are exact up to band 3
function turnBand(b, R) {
  const m = 2 * b + 1,
    M = new Float64Array(m * m);
  for (const [z, w] of [
    [0.3399810435848563, 0.6521451548625461],
    [-0.3399810435848563, 0.6521451548625461],
    [0.8611363115940526, 0.3478548451374538],
    [-0.8611363115940526, 0.3478548451374538],
  ])
    for (let i = 0; i < 8; i++) {
      const s = Math.sqrt(1 - z * z),
        x = s * Math.cos((i * Math.PI) / 4),
        y = s * Math.sin((i * Math.PI) / 4),
        now = BAND[b - 1](x, y, z),
        was = BAND[b - 1](R[0] * x + R[1] * y + R[2] * z, R[4] * x + R[5] * y + R[6] * z, R[8] * x + R[9] * y + R[10] * z);
      for (let p = 0; p < m; p++) for (let q = 0; q < m; q++) M[p * m + q] += (w * Math.PI * now[p] * was[q]) / 4;
    }
  return M;
}
// A capture of an object comes at any angle. Its largest flat side is the floor it stood on: this gives the matrix that lays that floor on y = 0, the object upright over 0, 0.
// scale: real length over measured length, from two points you know. share: part of the splats on that floor. Under 0.15, look at the result: a flat door may have won
export function standUp(geometry, { scale = 1, tries = 600, tight = 0.006 } = {}) {
  const P = geometry.attributes.position.array,
    K = geometry.attributes.color.array,
    Q = [];
  let seed = 3;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647,
    N = P.length / 3,
    v = (i) => new T.Vector3(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]);
  for (let t = 0; t < 40000 && Q.length < 6000; t++) {
    const i = Math.floor(rnd() * N);
    if (K[i * 4 + 3] > 150) Q.push(v(i));
  }
  const mid = (k) => Q.map((p) => p[k]).sort((a, b) => a - b),
    span = Math.max(...['x', 'y', 'z'].map((k) => ((l) => l[Math.floor(l.length * 0.95)] - l[Math.floor(l.length * 0.05)])(mid(k)))),
    plane = new T.Plane(),
    best = { n: 0, plane: null };
  for (let t = 0; t < tries; t++) {
    plane.setFromCoplanarPoints(...[0, 0, 0].map(() => Q[Math.floor(rnd() * Q.length)]));
    if (!(plane.normal.lengthSq() > 0.5)) continue;
    let n = 0;
    for (const p of Q) if (Math.abs(plane.distanceToPoint(p)) < tight * span) n++;
    if (n > best.n) Object.assign(best, { n, plane: plane.clone() });
  }
  const on = (p) => Math.abs(best.plane.distanceToPoint(p)) < tight * span * 1.5,
    side = Q.reduce((a, p) => a + (on(p) ? 0 : Math.sign(best.plane.distanceToPoint(p))), 0);
  if (side < 0) best.plane.negate();
  const M = new T.Matrix4().makeRotationFromQuaternion(new T.Quaternion().setFromUnitVectors(best.plane.normal, new T.Vector3(0, 1, 0)));
  for (let t = 0; t < 2; t++) {
    // then the straight fit through all the splats of that floor
    const F = Q.filter(on).map((p) => p.clone().applyMatrix4(M)),
      a = F.reduce((s, p) => s.add(p), new T.Vector3()).divideScalar(F.length);
    let xx = 0,
      xz = 0,
      zz = 0,
      xy = 0,
      zy = 0;
    for (const p of F) {
      p.sub(a);
      xx += p.x * p.x;
      xz += p.x * p.z;
      zz += p.z * p.z;
      xy += p.x * p.y;
      zy += p.z * p.y;
    }
    const d = xx * zz - xz * xz,
      up = new T.Vector3(-(xy * zz - zy * xz) / d, 1, -(zy * xx - xy * xz) / d).normalize();
    M.premultiply(new T.Matrix4().makeRotationFromQuaternion(new T.Quaternion().setFromUnitVectors(up, new T.Vector3(0, 1, 0))));
  }
  const all = Q.map((p) => ({ p: p.clone().applyMatrix4(M), floor: on(p) })),
    mids = (k, l) => l.map((o) => o.p[k]).sort((a, b) => a - b)[l.length >> 1],
    y = mids('y', all.filter((o) => o.floor)),
    body = all.filter((o) => !o.floor && o.p.y > y);
  M.premultiply(new T.Matrix4().makeTranslation(-mids('x', body), -y, -mids('z', body))).premultiply(new T.Matrix4().makeScale(scale, scale, scale));
  return { matrix: M, share: best.n / Q.length };
}
// The color of a neutral patch as a scan holds it: the middle of its solid splats, in linear light and in display values. at: center in the space of the geometry, r: radius there
export function patch(geometry, at, r = 0.08) {
  const P = geometry.attributes.position.array,
    K = geometry.attributes.color.array,
    L = [[], [], []];
  for (let i = 0; i < P.length / 3; i++) if (K[i * 4 + 3] > 150 && Math.hypot(P[i * 3] - at[0], P[i * 3 + 1] - at[1], P[i * 3 + 2] - at[2]) < r) L.forEach((l, a) => l.push(K[i * 4 + a]));
  if (L[0].length < 20) throw new Error(`patch: ${L[0].length} solid splats within ${r} of ${at}, 20 needed`);
  const display = L.map((l) => l.sort((a, b) => a - b)[l.length >> 1]);
  return { display, linear: display.map((v) => toLight(v / 255)), count: L[0].length };
}
export const match = (from, to) => from.linear.map((v, a) => to.linear[a] / v); // gain that brings the first patch to the second
// what a Walker walks around: the box of a mesh, or of one part of a joined geometry without its strays. pad: meters
export function solid(object, { part = null, pad = 0 } = {}) {
  const box = new T.Box3(),
    inv = new T.Matrix4(),
    p = new T.Vector3();
  if (object.isObject3D) {
    object.updateWorldMatrix(true, true);
    const q = new T.Quaternion();
    object.matrixWorld.decompose(p, q, new T.Vector3());
    inv.makeRotationFromQuaternion(q).setPosition(p).invert();
    object.traverse((m) => {
      if (!m.isMesh) return;
      m.geometry.boundingBox ?? m.geometry.computeBoundingBox();
      box.union(m.geometry.boundingBox.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(inv, m.matrixWorld)));
    });
  } else {
    const P = object.attributes.position.array,
      K = object.attributes.color.array,
      { start, count } = part === null ? { start: 0, count: P.length / 3 } : object.userData.parts[part],
      ids = [],
      cut = (f) => {
        const l = Float32Array.from(ids, f).sort();
        return [l[Math.floor(l.length * 0.005)], l[Math.floor(l.length * 0.995)]];
      };
    for (let i = start, step = Math.max(1, Math.floor(count / 20000)); i < start + count; i += step) if (K[i * 4 + 3] > 150) ids.push(i * 3);
    let least = Infinity;
    for (let d = 0; d < 90; d += 3) {
      // the object may stand at any angle: the box with the smallest foot
      const s = Math.sin((d * Math.PI) / 180),
        c = Math.cos((d * Math.PI) / 180),
        x = cut((i) => c * P[i] - s * P[i + 2]),
        z = cut((i) => s * P[i] + c * P[i + 2]),
        foot = (x[1] - x[0]) * (z[1] - z[0]);
      if (foot > least * 0.999) continue;
      least = foot;
      inv.makeRotationY((-d * Math.PI) / 180);
      box.min.set(x[0], 0, z[0]);
      box.max.set(x[1], 0, z[1]);
    }
  }
  return { inv, x: (box.min.x + box.max.x) / 2, z: (box.min.z + box.max.z) / 2, hx: (box.max.x - box.min.x) / 2 + pad, hz: (box.max.z - box.min.z) / 2 + pad };
}

// The lowest point in each quarter of the footprint, and its height over the scanned floor. object: a mesh, a group, or { geometry, part, cut } for a part of a joined scan
export function footing(object, floor) {
  const pts = [],
    v = new T.Vector3();
  if (object.isObject3D) {
    object.updateWorldMatrix(true, true);
    object.traverse((m) => {
      const p = m.isMesh && m.geometry.attributes.position;
      for (let i = 0; p && i < p.count; i++) pts.push(v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).toArray());
    });
  } else {
    const P = object.geometry.attributes.position.array,
      K = object.geometry.attributes.color.array,
      { start, count } = object.geometry.userData.parts[object.part];
    for (let i = start; i < start + count; i++) if (K[i * 4 + 3] > 150) pts.push([P[i * 3], P[i * 3 + 1], P[i * 3 + 2]]);
  }
  const s = object.isObject3D ? solid(object) : solid(object.geometry, { part: object.part }), // quarters of its own box: a turned plank has no corner in some quarter of the world axes
    e = s.inv.elements,
    in4 = (p) => (e[0] * p[0] + e[4] * p[1] + e[8] * p[2] + e[12] > s.x) + 2 * (e[2] * p[0] + e[6] * p[1] + e[10] * p[2] + e[14] > s.z),
    feet = [0, 1, 2, 3].map((q) => {
      const l = pts.filter((p) => in4(p) === q).sort((a, b) => a[1] - b[1]),
        p = l[object.isObject3D ? 0 : 5]; // a scan has strays
      return p ? { x: p[0], z: p[2], gap: p[1] - (object.cut ?? 0) - floor.heightAt(p[0], p[2]) } : null;
    });
  return feet;
}
// Puts an object down on the scanned floor, which is never flat: lays it along the ground under its four corners, then lowers it until every foot touches. tilt: false for what must stay upright, such as a lamp
export function settle(object, floor, { tilt = true, gap = 0.005 } = {}) {
  if (tilt) {
    const s = solid(object),
      out = s.inv.clone().invert(),
      [a, b, c, d] = [
        [-1, -1],
        [1, -1],
        [-1, 1],
        [1, 1],
      ].map(([i, j]) => {
        const p = new T.Vector3(s.x + i * s.hx * 0.9, 0, s.z + j * s.hz * 0.9).applyMatrix4(out);
        return p.setY(floor.heightAt(p.x, p.z));
      }),
      up = new T.Vector3().crossVectors(d.clone().sub(a), b.clone().sub(c)).normalize();
    if (up.y < 0) up.negate();
    object.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), up)); // from upright: call it once per place
  }
  object.position.y -= Math.max(...footing(object, floor).map((p) => p?.gap ?? -Infinity)) - gap;
  object.updateMatrixWorld();
  return object;
}

// Floor, walls and light of the place, read from the splats once. cell in meters. Walk with { heightAt } and inside().
export class SplatFloor {
  constructor(geometry, { half = 14, cell = 0.1, start = [0, 0], step = 0.16, knee = 0.35, head = 1.7, crowd = 5 } = {}) {
    const t0 = performance.now(),
      n = (this.n = Math.round((half * 2) / cell));
    this.half = half;
    this.cell = cell;
    const P = geometry.attributes.position.array,
      C = geometry.attributes.covariance.array,
      K = geometry.attributes.color.array,
      N = P.length / 3,
      count = new Uint32Array(n * n + 1),
      where = new Int32Array(N).fill(-1);
    for (let i = 0; i < N; i++) {
      const a = Math.floor((P[i * 3] + half) / cell),
        b = Math.floor((P[i * 3 + 2] + half) / cell);
      if (a < 0 || b < 0 || a >= n || b >= n || K[i * 4 + 3] < 128 || Math.max(C[i * 6], C[i * 6 + 3], C[i * 6 + 5]) > 0.04) continue;
      where[i] = b * n + a;
      count[where[i] + 1]++;
    }
    for (let i = 0; i < n * n; i++) count[i + 1] += count[i];
    const fill = count.slice(),
      list = new Uint32Array(count[n * n]);
    for (let i = 0; i < N; i++) if (where[i] >= 0) list[fill[where[i]]++] = i;
    const H = (this.H = new Float32Array(n * n).fill(NaN)),
      L = (this.L = new Float32Array(n * n)),
      open = (this.open = new Uint8Array(n * n)),
      lin = (v) => (v / 255) ** 2.2,
      near = (c, y) => {
        const Y = [];
        let l = 0,
          wall = 0;
        const ci = c % n,
          cj = (c / n) | 0;
        for (let b = -1; b < 2; b++)
          for (let a = -1; a < 2; a++) {
            const i = ci + a,
              j = cj + b;
            if (i < 0 || j < 0 || i >= n || j >= n) continue;
            for (let k = count[j * n + i]; k < count[j * n + i + 1]; k++) {
              const q = list[k],
                h = P[q * 3 + 1] - y;
              if (Math.abs(h) < 0.22) {
                Y.push(h);
                l += lin(K[q * 4]) * 0.21 + lin(K[q * 4 + 1]) * 0.72 + lin(K[q * 4 + 2]) * 0.07;
              } else if (h > knee && h < head && !a && !b) wall++;
            }
          }
        if (Y.length < 6) return null;
        Y.sort((a, b) => a - b);
        return { h: y + Y[Math.floor(Y.length * 0.6)], l: l / Y.length, wall };
      };
    const id = (x, z) => Math.floor((z + half) / cell) * n + Math.floor((x + half) / cell),
      s = id(...start),
      queue = [s];
    const first = near(s, -(geometry.userData.eye ?? 1.65)) ?? { h: -(geometry.userData.eye ?? 1.65), l: 0.2, wall: 0 };
    H[s] = first.h;
    L[s] = first.l;
    open[s] = 1; // flood from the feet of the visitor: a cell is floor if its height continues the last one and nothing stands between knee and head
    for (let q = 0; q < queue.length; q++) {
      const c = queue[q],
        ci = c % n;
      for (const d of [-1, 1, -n, n]) {
        const e = c + d;
        if (e < 0 || e >= n * n || Math.abs((e % n) - ci) > 1 || H[e] === H[e]) continue;
        const v = near(e, H[c]);
        if (!v || Math.abs(v.h - H[c]) > step) continue;
        H[e] = v.h;
        L[e] = v.l;
        if (v.wall >= crowd) continue;
        open[e] = 1;
        queue.push(e);
      }
    }
    const soft = new Float32Array(H);
    for (let j = 2; j < n - 2; j++)
      for (let i = 2; i < n - 2; i++) {
        let a = 0,
          m = 0;
        for (let y = -2; y <= 2; y++)
          for (let x = -2; x <= 2; x++) {
            const h = H[(j + y) * n + i + x];
            if (h === h) {
              a += h;
              m++;
            }
          }
        if (m && H[j * n + i] === H[j * n + i]) soft[j * n + i] = a / m;
      }
    this.H = soft; // paving is not a staircase
    const seen = [...queue].map((c) => L[c]).sort((a, b) => a - b);
    this.lightMax = seen[Math.floor(seen.length * 0.8)] || 1;
    this.area = queue.length * cell * cell;
    this.found = this.open; // what the scan holds, before shrink() and limit() close a part of it
    this.ms = performance.now() - t0;
  }
  id(x, z) {
    const a = Math.floor((x + this.half) / this.cell),
      b = Math.floor((z + this.half) / this.cell);
    return a < 0 || b < 0 || a >= this.n || b >= this.n ? -1 : b * this.n + a;
  }
  heightAt(x, z) {
    const u = (x + this.half) / this.cell - 0.5,
      v = (z + this.half) / this.cell - 0.5,
      i = Math.floor(u),
      j = Math.floor(v),
      f = u - i,
      g = v - j;
    let a = 0,
      w = 0;
    for (const [p, q, k] of [
      [0, 0, (1 - f) * (1 - g)],
      [1, 0, f * (1 - g)],
      [0, 1, (1 - f) * g],
      [1, 1, f * g],
    ]) {
      const h = this.H[(j + q) * this.n + i + p];
      if (h === h) {
        a += h * k;
        w += k;
      }
    }
    return w > 1e-4 ? a / w : -1e3;
  }
  // How strong the sun was against the sky when the place was made: bright floor over shaded floor. Gives the lamp and the darkness of a shadow, so meshes and splats agree.
  sunRatio() {
    const v = [];
    for (let i = 0; i < this.n * this.n; i++) if (this.open[i]) v.push(this.L[i]);
    v.sort((a, b) => a - b);
    return clamp(v[Math.floor(v.length * 0.85)] / v[Math.floor(v.length * 0.15)], 1, 8);
  }
  sunIntensity(elevation, sky = 0.5) {
    return ((this.sunRatio() - 1) * Math.PI * sky) / Math.max(0.12, Math.sin(elevation));
  }
  // A generated place has one splat per pixel of the picture it came from, seen from the start. Come k times closer to something than the start was and it is k times enlarged: past 2.5 it reads as paint.
  // Closes the cells where the ground at the feet or the nearest wall is enlarged more than that. A scan walked through by its camera does not need this.
  limit(k = 2.5, eye = 1.65) {
    const n = this.n,
      c = this.cell,
      wall = [];
    for (let j = 1; j < n - 1; j++)
      for (let i = 1; i < n - 1; i++) {
        const q = j * n + i;
        if (this.H[q] === this.H[q] && !this.open[q]) wall.push((i + 0.5) * c - this.half, (j + 0.5) * c - this.half);
      }
    const O = this.open.slice();
    for (let q = 0; q < n * n; q++) {
      if (!O[q]) continue;
      const x = ((q % n) + 0.5) * c - this.half,
        z = (((q / n) | 0) + 0.5) * c - this.half;
      if (Math.hypot(x, z, eye) / eye > k) {
        O[q] = 0;
        continue;
      }
      for (let w = 0; w < wall.length; w += 2) {
        const d = Math.hypot(wall[w] - x, wall[w + 1] - z);
        if (d < 4 && Math.hypot(wall[w], wall[w + 1]) > k * Math.max(d, 0.2)) {
          O[q] = 0;
          break;
        }
      }
    }
    this.open = O;
    this.area = O.reduce((a, b) => a + b, 0) * c * c;
    return this;
  }
  lit(from = 0.42, to = 0.62, blur = 0.5) {
    if (this._lit) return this._lit;
    const n = this.n,
      D = new Uint8Array(n * n),
      r = Math.round(blur / this.cell);
    for (let j = 0; j < n; j++)
      for (let i = 0; i < n; i++) {
        let a = 0,
          m = 0;
        for (let y = -r; y <= r; y++)
          for (let x = -r; x <= r; x++) {
            const p = i + x,
              q = j + y;
            if (p < 0 || q < 0 || p >= n || q >= n || !this.L[q * n + p]) continue;
            a += this.L[q * n + p];
            m++;
          }
        const v = clamp(((m ? a / m : 0) / this.lightMax - from) / (to - from));
        D[j * n + i] = v * v * (3 - 2 * v) * 255;
      }
    const t = new T.DataTexture(D, n, n, T.RedFormat);
    t.magFilter = t.minFilter = T.LinearFilter;
    t.needsUpdate = true;
    return (this._lit = (p) => S.texture(t, p.add(this.half).div(this.half * 2)).level(0).r);
  } // where the baked light says sun: real shadows and the lamp act only there
  land() {
    const n = this.n,
      D = new Float32Array(n * n);
    for (let i = 0; i < n * n; i++) D[i] = this.H[i] === this.H[i] ? this.H[i] : -1e3;
    const t = new T.DataTexture(D, n, n, T.RedFormat, T.FloatType);
    t.needsUpdate = true;
    const lit = this.lit();
    return {
      heightAt: (x, z) => this.heightAt(x, z),
      normalAt: () => new T.Vector3(0, 1, 0),
      sunLit: () => Fn(([s]) => s.mul(lit(S.positionWorld.xz))),
      height: (p) =>
        S.textureLoad(
          t,
          S.ivec2(
            p
              .add(this.half)
              .div(this.cell)
              .clamp(0, n - 1),
          ),
        ).r,
    };
  } // what plants, stones and rain ask of a ground
  isOpen(x, z) {
    const c = this.id(x, z);
    return c >= 0 && this.open[c] === 1;
  }
  lightAt(x, z) {
    const c = this.id(x, z);
    return c < 0 || !this.L[c] ? 1 : clamp(this.L[c] / this.lightMax, 0.15, 1.2);
  } // how bright the floor is here against its bright parts: dim a mesh by it and it stands in the baked shade
  shrink(m) {
    const r = Math.round(m / this.cell),
      O = this.open.slice(),
      n = this.n;
    for (let j = 0; j < n; j++)
      for (let i = 0; i < n; i++) {
        if (!this.open[j * n + i]) continue;
        for (let b = -r; b <= r && O[j * n + i]; b++)
          for (let a = -r; a <= r; a++)
            if (a * a + b * b <= r * r && !this.open[clamp(j + b, 0, n - 1) * n + clamp(i + a, 0, n - 1)]) {
              O[j * n + i] = 0;
              break;
            }
      }
    this.open = O;
    return this;
  } // keep the body away from walls
}
