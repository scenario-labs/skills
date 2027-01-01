// The ground: a fine square around the walk, then one sheet out to the last ridge. One height function, read by the mesh, the plants, the water and the walker.
import { tilePixels } from './tiles.js';
import { T, S, U, nz } from './air.js';
import { noise, fbm, rng, step, clamp, lerp } from './noise.js';
import { rockSurface, weathered, fracture } from './rock.js';
const {
  Fn,
  If,
  float,
  int,
  vec2,
  vec3,
  vec4,
  ivec2,
  texture,
  textureLoad,
  positionWorld,
  positionLocal,
  attribute,
  modelWorldMatrix,
  cameraPosition,
  cameraViewMatrix,
  normalWorld,
  smoothstep,
  mix,
  dFdx,
  dFdy,
  varying,
} = S;

// rain drops that carry soil: gullies on the slopes, fans at their foot. min: no drop starts under that height, and one that has laid soil stops below 0.6 of it. A drop from above can still dig there: mask ground that must stay as drawn
export function erode(H, N, { drops = 110000, min = 40, steps = 64, cell = 8, seed = 11 } = {}) {
  const r = rng(seed),
    brush = [];
  let sum = 0;
  for (let j = -2; j <= 2; j++)
    for (let i = -2; i <= 2; i++) {
      const w = Math.max(0, 2.6 - Math.hypot(i, j));
      if (w) {
        brush.push([i, j, w]);
        sum += w;
      }
    }
  for (const b of brush) b[2] /= sum;
  for (let n = 0; n < drops; n++) {
    let x = 4 + r() * (N - 9),
      y = 4 + r() * (N - 9),
      dx = 0,
      dy = 0,
      v = 1,
      water = 1,
      soil = 0;
    if (H[(y | 0) * N + (x | 0)] < min) continue;
    for (let k = 0; k < steps; k++) {
      const xi = x | 0,
        yi = y | 0,
        i = yi * N + xi,
        fx = x - xi,
        fy = y - yi,
        a = H[i],
        b = H[i + 1],
        c = H[i + N],
        d = H[i + N + 1],
        gx = ((b - a) * (1 - fy) + (d - c) * fy) / cell,
        gy = ((c - a) * (1 - fx) + (d - b) * fx) / cell,
        h = lerp(lerp(a, b, fx), lerp(c, d, fx), fy);
      dx = dx * 0.1 - gx * 0.9;
      dy = dy * 0.1 - gy * 0.9;
      const l = Math.hypot(dx, dy);
      if (l < 1e-6) break;
      dx /= l;
      dy /= l;
      x += dx;
      y += dy;
      if (x < 3 || y < 3 || x > N - 5 || y > N - 5) break;
      const j = (y | 0) * N + (x | 0),
        ux = x - (x | 0),
        uy = y - (y | 0),
        h2 = lerp(lerp(H[j], H[j + 1], ux), lerp(H[j + N], H[j + N + 1], ux), uy),
        dh = h2 - h,
        cap = Math.max(-dh * v * water * 0.9, 0.02);
      if (soil > cap || dh > 0) {
        const m = dh > 0 ? Math.min(dh, soil) : (soil - cap) * 0.3;
        soil -= m;
        H[i] += m * (1 - fx) * (1 - fy);
        H[i + 1] += m * fx * (1 - fy);
        H[i + N] += m * (1 - fx) * fy;
        H[i + N + 1] += m * fx * fy;
        if (h2 < min * 0.6) break;
      } else {
        const m = Math.min((cap - soil) * 0.25, -dh * 0.8);
        for (const [p, q, w] of brush) H[i + q * N + p] -= m * w;
        soil += m;
      }
      v = Math.sqrt(Math.max(0.05, v * v - (dh / cell) * 0.8));
      v = Math.min(v, 4);
      water *= 0.985;
    }
  }
}

// loose rock falls until no cell is steeper than the limit: removes the needles a height field cannot draw
export function talus(H, N, limit, rounds = 14) {
  const Q = [1, -1, N, -N];
  for (let t = 0; t < rounds; t++)
    for (let j = 1; j < N - 1; j++)
      for (let i = 1; i < N - 1; i++) {
        const k = j * N + i,
          h = H[k];
        let b = 0,
          m = limit;
        for (const q of Q)
          if (h - H[k + q] > m) {
            m = h - H[k + q];
            b = q;
          }
        if (b) {
          const e = (m - limit) * 0.5;
          H[k] -= e;
          H[k + b] += e;
        }
      }
}

export class Land {
  // place: { center:[x,z], coarse(x,z), fine(x,z), masks(x,z,h,up) -> [grass, shore, path, forest], level(x,z) of a river if there is one }
  constructor(place, sun, { size = 448, cell = 0.5, wide = 8200, wideN = 1025 } = {}) {
    Object.assign(this, {
      place,
      size,
      cell,
      N: Math.round(size / cell) + 1,
      half: size / 2,
      cx: place.center[0],
      cz: place.center[1],
      wide,
      wideN,
      wideCell: wide / (wideN - 1),
    });
    const t0 = performance.now();
    const M = (this.M = new Float32Array(wideN * wideN)),
      w = this.wideCell;
    for (let j = 0; j < wideN; j++) for (let i = 0; i < wideN; i++) M[j * wideN + i] = place.coarse(this.cx - wide / 2 + i * w, this.cz - wide / 2 + j * w);
    const raw = place.erosion.keep ? M.slice() : null;
    erode(M, wideN, { cell: w, ...place.erosion });
    if (raw)
      for (let j = 1; j < wideN - 1; j++)
        for (let i = 1; i < wideN - 1; i++) {
          const k = j * wideN + i,
            g = Math.hypot(raw[k + 1] - raw[k - 1], raw[k + wideN] - raw[k - wideN]) / (2 * w);
          M[k] = lerp(M[k], raw[k], place.erosion.keep * step(0.75, 1.3, g));
        } // drops carve soil and scree. On a cliff they only melt the edges, so steep rock keeps the shape it was drawn with
    talus(M, wideN, w * 2.6);
    const { N, half } = this,
      H = (this.H = new Float32Array(N * N));
    this.R = half - 14; // the square serves inside this radius, the sheet outside
    for (let j = 0; j < N; j++)
      for (let i = 0; i < N; i++) {
        const x = this.cx - half + i * cell,
          z = this.cz - half + j * cell,
          r = Math.hypot(x - this.cx, z - this.cz),
          k = step(half * 0.72, half * 0.92, r);
        H[j * N + i] = k >= 1 ? this.outer(x, z) : lerp(place.fine(x, z), this.outer(x, z), k);
      }
    this.maps(sun);
    this.ms = performance.now() - t0;
  }
  outer(x, z) {
    // wide grid, cubic between cells, plus the roughness it is too coarse to hold
    const n = this.wideN,
      X = clamp((x - this.cx + this.wide / 2) / this.wideCell, 1, n - 3.001),
      Z = clamp((z - this.cz + this.wide / 2) / this.wideCell, 1, n - 3.001),
      i = X | 0,
      j = Z | 0,
      f = X - i,
      g = Z - j,
      M = this.M;
    const c = (a, b, d, e, t) => b + 0.5 * t * (d - a + t * (2 * a - 5 * b + 4 * d - e + t * (3 * (b - d) + e - a))),
      row = (q) => c(M[q * n + i - 1], M[q * n + i], M[q * n + i + 1], M[q * n + i + 2], f),
      h = c(row(j - 1), row(j), row(j + 1), row(j + 2), g);
    return h + clamp(h / 30, 0.25, 2.2) * fbm(x / 23, z / 23, 4);
  }
  heightAt(x, z) {
    // on the triangle that is drawn, not a smooth guess: cells are split from (i+1, j) to (i, j+1)
    const X = (x - this.cx + this.half) / this.cell,
      Z = (z - this.cz + this.half) / this.cell,
      n = this.N;
    if (X < 0 || Z < 0 || X > n - 1.01 || Z > n - 1.01 || Math.hypot(x - this.cx, z - this.cz) > this.R) return this.outer(x, z);
    const i = X | 0,
      j = Z | 0,
      f = X - i,
      g = Z - j,
      H = this.H,
      k = j * n + i,
      a = H[k],
      b = H[k + 1],
      c = H[k + n],
      d = H[k + n + 1];
    return f + g <= 1 ? a + (b - a) * f + (c - a) * g : d + (c - d) * (1 - f) + (b - d) * (1 - g);
  }
  normalAt(x, z, e = 0.6) {
    return new T.Vector3(this.heightAt(x - e, z) - this.heightAt(x + e, z), 2 * e, this.heightAt(x, z - e) - this.heightAt(x, z + e)).normalize();
  }
  mask(c, x, z) {
    const n = this.N,
      i = clamp(Math.round((x - this.cx + this.half) / this.cell), 0, n - 1),
      j = clamp(Math.round((z - this.cz + this.half) / this.cell), 0, n - 1);
    return this.B[(j * n + i) * 4 + c] / 255;
  }
  sunAt(x, y, z, dir) {
    let v = 1;
    const l = Math.hypot(dir.x, dir.z),
      ux = dir.x / l,
      uz = dir.z / l,
      tan = dir.y / l;
    for (let t = 14, s = 14; t < 3600; t += s, s *= 1.07) {
      const X = x + ux * t,
        Z = z + uz * t;
      v = Math.min(v, 0.5 + (y + 1 + tan * t - this.wideAt(X, Z)) / (0.02 * t + 3));
      if (v <= 0) return 0;
    }
    return v;
  } // the sun is a disc: the edge of a hill shadow widens with distance
  wideAt(x, z) {
    const n = this.wideN,
      i = clamp(Math.round((x - this.cx + this.wide / 2) / this.wideCell), 0, n - 1),
      j = clamp(Math.round((z - this.cz + this.wide / 2) / this.wideCell), 0, n - 1);
    return this.M[j * n + i];
  }
  levelAt(x, z) {
    return Math.max(0, this.place.level?.(x, z) ?? 0);
  }
  maps(sun) {
    if (this.tA) return this.setSun(sun);
    // A: normal x and z, hollow shade, sun over the hills. B: grass, shore, path, forest
    const { N, H, cell, half, cx, cz } = this,
      A = (this.A = new Uint8Array(N * N * 4)),
      B = (this.B = new Uint8Array(N * N * 4)),
      blur = (r) => {
        const Q = new Float32Array(N * N),
          O = new Float32Array(N * N),
          at = (i) => clamp(i, 0, N - 1);
        for (let j = 0; j < N; j++) {
          let s = 0;
          for (let i = -r; i <= r; i++) s += H[j * N + at(i)];
          for (let i = 0; i < N; i++) {
            Q[j * N + i] = s / (2 * r + 1);
            s += H[j * N + at(i + r + 1)] - H[j * N + at(i - r)];
          }
        }
        for (let i = 0; i < N; i++) {
          let s = 0;
          for (let j = -r; j <= r; j++) s += Q[at(j) * N + i];
          for (let j = 0; j < N; j++) {
            O[j * N + i] = s / (2 * r + 1);
            s += Q[at(j + r + 1) * N + i] - Q[at(j - r) * N + i];
          }
        }
        return O;
      };
    const b2 = blur(4),
      b9 = blur(20);
    for (let j = 0; j < N; j++)
      for (let i = 0; i < N; i++) {
        const k = j * N + i,
          h = H[k],
          nx = (H[k - (i > 0)] - H[k + (i < N - 1)]) / (2 * cell),
          nzz = (H[k - (j > 0) * N] - H[k + (j < N - 1) * N]) / (2 * cell),
          up = 1 / Math.hypot(nx, 1, nzz);
        A[k * 4] = nx * up * 127 + 128;
        A[k * 4 + 1] = nzz * up * 127 + 128;
        A[k * 4 + 2] = 255 * (1 - Math.min(0.6, Math.max(0, b2[k] - h) * 0.9 + Math.max(0, b9[k] - h) * 0.16));
        const m = this.place.masks(cx - half + i * cell, cz - half + j * cell, h, up);
        for (let c = 0; c < 4; c++) B[k * 4 + c] = clamp(m[c]) * 255;
      }
    this.setSun(sun);
    const n = N,
      tx = (d) => {
        const t = new T.DataTexture(d, n, n);
        t.magFilter = T.LinearFilter;
        t.minFilter = T.LinearMipmapLinearFilter;
        t.generateMipmaps = true;
        t.anisotropy = 4;
        t.needsUpdate = true;
        return t;
      };
    this.tH = new T.DataTexture(H, n, n, T.RedFormat, T.FloatType);
    this.tH.needsUpdate = true;
    this.tA = tx(A);
    this.tB = tx(B);
    const o = vec2(cx - half, cz - half),
      toUV = (p) => p.sub(o).div(cell).add(0.5).div(n);
    this.mapA = (p) => texture(this.tA, toUV(p));
    this.mapB = (p) => texture(this.tB, toUV(p));
    this.normal = (a) => {
      const v = a.xy.mul(2).sub(1.00392).toVar();
      return vec3(v.x, v.dot(v).oneMinus().max(0).sqrt(), v.y);
    };
    this.height = Fn(([p]) => {
      const g = p
          .sub(o)
          .div(cell)
          .clamp(0, n - 1.001)
          .toVar(),
        i = g.floor().toVar(),
        f = g.sub(i).toVar(),
        c = ivec2(i).toVar(),
        at = (x, y) => textureLoad(this.tH, c.add(ivec2(x, y))).r,
        a = at(0, 0),
        b = at(1, 0),
        e = at(0, 1),
        d = at(1, 1);
      return f.x
        .add(f.y)
        .lessThanEqual(1)
        .select(a.add(b.sub(a).mul(f.x)).add(e.sub(a).mul(f.y)), d.add(e.sub(d).mul(f.x.oneMinus())).add(b.sub(d).mul(f.y.oneMinus())));
    });
    this.near = (p) => S.step(p.sub(vec2(cx, cz)).length(), this.R);
    // meters above the nearest water: over 0, or over a river when place.level(x, z) says how high it runs
    this.above = (P) => P.y;
    if (this.place.level) {
      const k = this.size + 1,
        L = new Uint16Array(k * k);
      for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) L[j * k + i] = T.DataUtils.toHalfFloat(this.levelAt(cx - half + i, cz - half + j) || -50);
      this.tL = new T.DataTexture(L, k, k, T.RedFormat, T.HalfFloatType);
      this.tL.magFilter = this.tL.minFilter = T.LinearFilter;
      this.tL.needsUpdate = true;
      this.above = (P) => P.y.sub(texture(this.tL, P.xz.sub(o).add(0.5).div(k)).level(0).r.max(0));
    }
    this.sunVis = (p) => mix(float(1), this.mapA(p).a, this.near(p));
  }
  // The sun moved: which ground and which ridges do the hills hide from it. One ray every 16 cells, 8 m. Normals, hollows, masks and cleared spots stay.
  // ms: work that long in a frame, then go on in the next one, for an hour that moves while someone looks. The picture changes once, at the end
  async setSun(sun, { ms = Infinity } = {}) {
    const dir = (this.sunDir = sun.clone()),
      turn = (this.turn = (this.turn ?? 0) + 1),
      { N, A, cell, half, cx, cz } = this,
      low = Math.ceil(N / 16) + 1,
      V = new Float32Array(low * low),
      parts = this.sheetParts?.children ?? [],
      lit = parts.map((o) => new Float32Array(o.userData.from.length / 3));
    let t = performance.now();
    const late = (i) => i % 256 === 255 && performance.now() - t > ms,
      rest = async () => {
        await new Promise(requestAnimationFrame);
        t = performance.now();
        return turn === this.turn; // a later call takes over
      };
    for (let i = 0; i < V.length; i++) {
      const x = cx - half + (i % low) * 16 * cell,
        z = cz - half + ((i / low) | 0) * 16 * cell;
      V[i] = this.sunAt(x, this.heightAt(x, z), z, dir);
      if (late(i) && !(await rest())) return;
    }
    for (const [q, o] of parts.entries()) {
      const F = o.userData.from;
      for (let i = 0; i < lit[q].length; i++) {
        lit[q][i] = this.sunAt(F[i * 3], F[i * 3 + 1], F[i * 3 + 2], dir);
        if (late(i) && !(await rest())) return;
      }
    }
    for (let j = 0; j < N; j++)
      for (let i = 0; i < N; i++) {
        const a = i / 16,
          b = j / 16,
          q = (b | 0) * low + (a | 0);
        A[(j * N + i) * 4 + 3] = 255 * clamp(lerp(lerp(V[q], V[q + 1], a % 1), lerp(V[q + low], V[q + low + 1], a % 1), b % 1));
      }
    if (this.tA) this.tA.needsUpdate = true;
    parts.forEach((o, q) => {
      const d = o.geometry.attributes.data;
      lit[q].forEach((v, i) => d.setY(i, v));
      d.needsUpdate = true;
    });
    this.suns = (this.suns ?? 0) + 1; // the far trees ask again for their ray
  }
  // keep the grass out of a stone, a trunk, a shrub: spots are [x, z, radius]. Blades start at 0.28 and turf ends at 0.02, so 0.22 leaves bare turf under it
  clear(spots, c = 0) {
    const n = this.N;
    for (const [x, z, r] of spots) {
      const a = (x - this.cx + this.half) / this.cell,
        b = (z - this.cz + this.half) / this.cell,
        q = r / this.cell + 0.5;
      for (let j = Math.max(0, Math.floor(b - q)); j <= Math.min(n - 1, b + q); j++)
        for (let i = Math.max(0, Math.floor(a - q)); i <= Math.min(n - 1, a + q); i++) {
          const k = (j * n + i) * 4 + c,
            d = (Math.hypot(i - a, j - b) * this.cell) / r;
          this.B[k] = Math.min(this.B[k], 255 * lerp(0.22, 1, step(0.75, 1.25, d)));
        }
    }
    this.tB.needsUpdate = true;
  }
  sunLit() {
    return Fn(([s]) => s.mul(this.sunVis(positionWorld.xz)));
  } // hill shadow from the map, times the shadow maps that only reach 150 m

  // chunks of 32 m with four grids; a skirt hides the cracks between levels
  mesh(tex, { reach = [40, 95, 170], patches = 1 } = {}) {
    const C = 32,
      st = this.cell,
      grid = (k) => {
        const n = C / st / k,
          P = [],
          I = [],
          id = (i, j) => (j + 1) * (n + 3) + i + 1;
        for (let j = -1; j <= n + 1; j++)
          for (let i = -1; i <= n + 1; i++) P.push(clamp(i, 0, n) * st * k, i < 0 || j < 0 || i > n || j > n ? -1 : 0, clamp(j, 0, n) * st * k);
        for (let j = -1; j <= n; j++)
          for (let i = -1; i <= n; i++) {
            const a = id(i, j),
              b = id(i + 1, j),
              c = id(i, j + 1),
              d = id(i + 1, j + 1);
            I.push(a, c, b, b, c, d);
          }
        const g = new T.BufferGeometry();
        g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
        g.setIndex(I);
        return g;
      };
    const G = [1, 2, 4, 8].map(grid),
      g = new T.Group(),
      m = landMaterial(this, tex, false, patches),
      n = this.size / C;
    g.name = 'ground';
    for (let j = 0; j < n; j++)
      for (let i = 0; i < n; i++) {
        const x = this.cx - this.half + i * C,
          z = this.cz - this.half + j * C;
        if (Math.hypot(Math.max(0, Math.abs(x + C / 2 - this.cx) - C / 2), Math.max(0, Math.abs(z + C / 2 - this.cz) - C / 2)) > this.R) continue;
        let lo = 1e9,
          hi = -1e9;
        for (let b = 0; b <= C; b += 2)
          for (let a = 0; a <= C; a += 2) {
            const h = this.H[Math.round((j * C + b) / st) * this.N + Math.round((i * C + a) / st)];
            lo = Math.min(lo, h);
            hi = Math.max(hi, h);
          }
        const o = new T.Mesh(G[0], m);
        o.position.set(x, 0, z);
        o.boundingSphere = new T.Sphere(new T.Vector3(C / 2, (lo + hi) / 2, C / 2), Math.hypot(C * 0.71, (hi - lo) / 2 + 2));
        o.userData.c = new T.Vector3(x + C / 2, (lo + hi) / 2, z + C / 2);
        o.receiveShadow = true;
        o.matrixAutoUpdate = false;
        o.updateMatrix();
        g.add(o);
      }
    const lens = new T.Vector3();
    g.update = (cam) => {
      cam.getWorldPosition(lens);
      for (const o of g.children) {
        const d = Math.max(0, o.userData.c.distanceTo(lens) - 23),
          l = reach.findIndex((r) => d < r);
        o.geometry = G[l < 0 ? 3 : l];
      }
    };
    return g;
  }

  // Everything past the square. The walker stays near the middle, so rows are spaced by how tall they look from there: a cliff of 500 m gets 100 rows, a flat gets 5
  sheet(tex, { spokes = 1440, rows = 250, far = 4300, sectors = 12, eye = 3, sun = U.sunDir.value } = {}) {
    const { cx, cz } = this,
      r0 = this.R - 5,
      K = [],
      P = new Float32Array((spokes + 1) * (rows + 1) * 3),
      D = new Float32Array((spokes + 1) * (rows + 1) * 4),
      E = new Float32Array((spokes + 1) * (rows + 1) * 3),
      F = new Float32Array((spokes + 1) * (rows + 1) * 3); // where the ray to the sun starts, kept for setSun()
    for (let r = r0; r < far; r *= 1.0042) K.push(r);
    K.push(far);
    const h = new Float32Array(K.length),
      acc = new Float32Array(K.length),
      W = [];
    for (let s = 0; s <= spokes; s++) {
      const a = (s / spokes) * Math.PI * 2,
        sx = Math.sin(a),
        sz = -Math.cos(a);
      let top = -1;
      acc[0] = 0;
      for (let i = 0; i < K.length; i++) h[i] = this.outer(cx + sx * K[i], cz + sz * K[i]);
      for (let i = 1; i < K.length; i++) {
        const e = Math.atan2(h[i] - eye, K[i]),
          hid = e < top - 0.012 ? 0.12 : 1;
        top = Math.max(top, e);
        acc[i] = acc[i - 1] + (Math.abs(Math.atan2(h[i] - eye, K[i]) - Math.atan2(h[i - 1] - eye, K[i - 1])) + 0.0011) * hid;
      } // rows behind a crest are not worth much
      const row = new Float32Array(rows + 1);
      let i = 0;
      for (let j = 0; j <= rows; j++) {
        const q = (acc[K.length - 1] * j) / rows;
        while (i < K.length - 2 && acc[i + 1] < q) i++;
        row[j] = lerp(K[i], K[i + 1], clamp((q - acc[i]) / Math.max(1e-6, acc[i + 1] - acc[i])));
      }
      W.push(row);
    }
    // Rows must change slowly from one spoke to the next. Where a near mountain ends in front of a far one, unlike rows tear the edge into white streaks: average over 12 degrees, twice
    let S2 = W;
    const half = Math.round(spokes / 60);
    for (let pass = 0; pass < 2; pass++) {
      const from = S2,
        sum = new Float64Array(rows + 1);
      for (let q = -half; q <= half; q++) for (let j = 0; j <= rows; j++) sum[j] += from[(q + spokes) % spokes][j];
      S2 = [];
      for (let s = 0; s < spokes; s++) {
        S2.push(Float32Array.from(sum, (v) => v / (2 * half + 1)));
        const a = from[(s - half + spokes) % spokes],
          b = from[(s + half + 1) % spokes];
        for (let j = 0; j <= rows; j++) sum[j] += b[j] - a[j];
      }
    }
    const n = new T.Vector3();
    for (let s = 0; s <= spokes; s++) {
      const a = (s / spokes) * Math.PI * 2,
        sx = Math.sin(a),
        sz = -Math.cos(a);
      for (let j = 0; j <= rows; j++) {
        const r = S2[s % spokes][j],
          x = cx + sx * r,
          z = cz + sz * r,
          y = this.outer(x, z),
          e = Math.max(6, r * 0.006),
          k = s * (rows + 1) + j;
        n.set(this.outer(x - e, z) - this.outer(x + e, z), 2 * e, this.outer(x, z - e) - this.outer(x, z + e)).normalize();
        const steep = step(0.74, 0.52, n.y),
          hx = Math.hypot(n.x, n.z) || 1,
          face = step(0.3, 0.7, Math.abs(n.x) / hx),
          cut = { size: 52, tall: 2.2, depth: 0.2, levels: 3, seed: 5, lean: 0.12 },
          f1 = steep && face < 1 ? fracture(x, y, cut) : 0,
          f2 = steep && face > 0 ? fracture(z, y, cut) : 0,
          f = { out: lerp(f1.out ?? 0, f2.out ?? 0, face), crack: lerp(f1.crack ?? 0, f2.crack ?? 0, face) }, // joints keep fixed directions; a wall that turns goes from one set to the other
          ledge = y / 88 + 0.9 * noise(x / 420, z / 420) + 0.22 * noise(x / 80, z / 80),
          shelf = (0.5 - step(0, 0.2, ledge - Math.floor(ledge))) * 13 * step(-0.25, 0.3, noise(x / 230 + 5, z / 230 + y / 400)), // ledges come and go
          o = steep * (f.out + shelf);
        P[k * 3] = x + (n.x / hx) * o;
        P[k * 3 + 1] = y;
        P[k * 3 + 2] = z + (n.z / hx) * o;
        E[k * 3] = n.x;
        E[k * 3 + 1] = n.y;
        E[k * 3 + 2] = n.z;
        const m = this.place.masks(x, z, y, n.y);
        D[k * 4] = f.crack * steep;
        F.set([x + n.x * 12, y, z + n.z * 12], k * 3);
        D[k * 4 + 1] = this.sunAt(x + n.x * 12, y, z + n.z * 12, sun);
        D[k * 4 + 2] = m[0];
        D[k * 4 + 3] = m[3];
      }
    }
    const g = new T.Group(),
      m = landMaterial(this, tex, true),
      per = spokes / sectors;
    g.name = 'mountains';
    const w = rows + 1;
    for (let q = 0; q < sectors; q++) {
      const o = new T.BufferGeometry(),
        I = [],
        a0 = q * per * w,
        cnt = (per + 1) * w;
      for (let s = 0; s < per; s++)
        for (let j = 0; j < rows; j++) {
          const a = s * w + j,
            b = a + 1,
            c = a + w,
            d = c + 1;
          I.push(a, c, b, b, c, d);
        }
      o.setAttribute('position', new T.BufferAttribute(P.slice(a0 * 3, (a0 + cnt) * 3), 3));
      o.setAttribute('data', new T.BufferAttribute(D.slice(a0 * 4, (a0 + cnt) * 4), 4));
      o.setAttribute('broad', new T.BufferAttribute(E.slice(a0 * 3, (a0 + cnt) * 3), 3));
      o.setIndex(I);
      o.computeVertexNormals();
      const me = new T.Mesh(o, m);
      me.name = 'mountain' + q;
      me.userData.from = F.slice(a0 * 3, (a0 + cnt) * 3);
      g.add(me);
    }
    this.sheetParts = g;
    return g;
  }
}

// four layers in two arrays: albedo + height, normal + roughness. Generated roughness maps often come back glossy: give each layer the range it should have
export async function layerArrays(list, base) {
  const n = 1024,
    A = new Uint8Array(n * n * 4 * list.length),
    B = new Uint8Array(n * n * 4 * list.length);
  for (let l = 0; l < list.length; l++) {
    const { id, rough: [r0, r1] = [0.7, 0.95] } = list[l],
      [d, m, r, h] = await Promise.all(['diff', 'nor', 'rough', 'disp'].map((k) => tilePixels(base, id, k, n))),
      o = l * n * n * 4;
    const range = (a) => {
        const s = [];
        for (let k = 0; k < a.length; k += 1024) s.push(a[k]);
        s.sort((p, q) => p - q);
        return [s[(s.length * 0.03) | 0], s[(s.length * 0.97) | 0]];
      },
      [rl, rh] = range(r),
      [hl, hh] = range(h),
      part = (v, a, b) => (b > a ? clamp((v - a) / (b - a)) : 0.5); // a map of one value has no range: the middle
    for (let k = 0; k < n * n * 4; k += 4) {
      A[o + k] = d[k];
      A[o + k + 1] = d[k + 1];
      A[o + k + 2] = d[k + 2];
      A[o + k + 3] = part(h[k], hl, hh) * 255;
      B[o + k] = m[k];
      B[o + k + 1] = m[k + 1];
      B[o + k + 2] = lerp(r0, r1, part(r[k], rl, rh)) * 255;
      B[o + k + 3] = 255;
    }
  }
  const mk = (d, srgb) => {
    const t = new T.DataArrayTexture(d, n, n, list.length);
    t.format = T.RGBAFormat;
    t.type = T.UnsignedByteType;
    t.wrapS = t.wrapT = T.RepeatWrapping;
    t.magFilter = T.LinearFilter;
    t.minFilter = T.LinearMipmapLinearFilter;
    t.generateMipmaps = true;
    t.anisotropy = 8;
    if (srgb) t.colorSpace = T.SRGBColorSpace;
    t.needsUpdate = true;
    return t;
  };
  return { albedo: mk(A, true), normal: mk(B, false), rock: list.findIndex((q) => q.rock), floor: list.findIndex((q) => q.floor) };
}
export const meadow = (p) => {
  const a = nz(p.div(47), 0).r,
    b = nz(p.div(9.5), 0).a;
  return mix(mix(vec3(0.15, 0.128, 0.036), vec3(0.235, 0.17, 0.062), b), vec3(0.33, 0.225, 0.092), smoothstep(0.42, 0.7, a.mul(0.7).add(b.mul(0.35))));
}; // linear albedo of autumn grass: blades, turf and far slopes all start from it. Another season: place.tone, a function like this one
export const caustic = (p) => {
  const q = p.div(3.4),
    t = U.time,
    a = nz(q.add(t.mul(vec2(0.014, 0.009)))).g,
    b = nz(q.mul(1.27).sub(t.mul(vec2(0.011, 0.016)))).g,
    w = a.sub(b).abs().mul(9).oneMinus().saturate();
  return w.mul(w).mul(w);
}; // a web of light where two drifting height fields cross

// layers 0 turf, 1 needle floor, 2 gravel, 3 rock
function landMaterial(land, tex, far, patches = 1) {
  const m = new T.MeshStandardNodeMaterial({ metalness: 0 }),
    co = modelWorldMatrix.mul(vec4(0, 0, 0, 1)).xz;
  if (!far) m.positionNode = vec3(positionLocal.x, land.height(positionLocal.xz.add(co)).add(positionLocal.y.mul(3)), positionLocal.z);
  const out = Fn(() => {
    const P = positionWorld.toVar(),
      p = P.xz,
      dist = P.distance(cameraPosition).toVar(),
      data = far ? attribute('data').toVar() : null;
    if (!far) land.near(p).lessThan(0.5).discard();
    const a = far ? null : land.mapA(p).toVar(),
      b = (far ? vec4(data.z, 0, 0, data.w) : land.mapB(p)).toVar(),
      N = (far ? normalWorld : land.normal(a)).toVar(),
      broad = far ? attribute('broad').normalize() : N;
    const n1 = nz(p.div(31)).a.toVar(),
      n2 = nz(p.div(7.3)).r.toVar(),
      macro = nz(p.div(163)).r.toVar(),
      dx = dFdx(P).toVar(),
      dy = dFdy(P).toVar(),
      away = smoothstep(8, 55, dist).toVar(),
      close = smoothstep(80, 30, dist).toVar();
    const rock = smoothstep(far ? 0.76 : 0.8, far ? 0.6 : 0.68, broad.y.add(n1.sub(0.5).mul(0.14))).toVar(),
      soil = rock.oneMinus(),
      path = b.z,
      shore = b.y,
      wood = b.w,
      green = far ? b.x : smoothstep(0.02, 0.2, b.x),
      turf = green.mul(path.oneMinus()).mul(shore.oneMinus());
    // between two tussocks: fallen needles, bare earth and small stones, in patches of a hand to a step. One even mat reads as felt
    const f1 = far ? null : nz(p.div(2.3)).a.mul(0.55).add(nz(p.div(0.71)).b.mul(0.45)).toVar(),
      f2 = far ? null : nz(p.div(1.37).add(3)).b.mul(0.6).add(nz(p.div(0.37)).a.mul(0.4)).toVar(),
      floor = far ? float(0) : smoothstep(0.47, 0.56, f1).mul(turf).mul(patches).toVar(),
      grit = far ? float(0) : smoothstep(0.53, 0.6, f2).mul(turf).mul(patches).toVar();
    const w = vec4(
      turf.mul(wood.oneMinus()).mul(floor.max(grit).mul(0.92).oneMinus()),
      wood.mul(path.oneMinus()).mul(shore.oneMinus()).max(floor),
      grit.max(shore).max(path).max(green.max(wood).max(shore).max(path).oneMinus()),
      0,
    )
      .mul(soil)
      .toVar();
    w.w = rock;
    // two shifted copies of every tile, chosen by slow noise, and a five times larger copy that takes over with distance
    const k = n1.mul(7).toVar(),
      kf = smoothstep(0.2, 0.8, k.fract()).toVar(),
      oA = S.sin(vec2(3, 7).mul(k.floor())).toVar(),
      oB = S.sin(vec2(3, 7).mul(k.floor().add(1))).toVar(),
      C = [],
      Q = [];
    [
      [0, 2.1],
      [1, 1.9],
      [2, 1.7],
    ].forEach(([l, z], i) => {
      const c = vec4(0.2, 0.2, 0.2, 0.5).toVar(),
        t = vec3(0.5, 0.5, 0.9).toVar();
      If(w.element(i).greaterThan(0.01), () => {
        const q = p.div(z).toVar(),
          gx = dx.xz.div(z).toVar(),
          gy = dy.xz.div(z).toVar(),
          s = (x, o, f) => texture(x, q.mul(f).add(o)).grad(gx.mul(f), gy.mul(f)).depth(int(l)),
          n = mix(s(tex.albedo, oA, 1), s(tex.albedo, oB, 1), kf),
          g = s(tex.albedo, oB, 0.183);
        c.assign(mix(n, g, away.mul(0.75).add(0.12)));
        If(close.greaterThan(0.01), () => t.assign(mix(s(tex.normal, oA, 1), s(tex.normal, oB, 1), kf).xyz));
      });
      C.push(c);
      Q.push(t);
    });
    const R = S.mat3(vec3(0.2), N, vec3(0.9, 0, 0)).toVar();
    If(rock.greaterThan(0.01), () => {
      R.assign(rockSurface(tex, P, N, far ? data.x : float(0), float(far ? 1 : 0.4), float(far ? 5 : 1.2), far ? 24 : 3.4));
    });
    const hgt = vec4(C[0].a, C[1].a, C[2].a, 0.5).mul(0.6).add(w.mul(1.2)).mul(S.step(0.01, w)),
      top = hgt.x.max(hgt.y).max(hgt.z.max(hgt.w)).sub(0.18),
      W = hgt.sub(top).max(0).toVar();
    W.divAssign(W.x.add(W.y).add(W.z).add(W.w)); // the higher grain wins: stones stand out of the needles
    // A wall at 1 km: rock breaks in blocks, small ones inside tall ones. Each block has its own value and its own tilt, with a dark joint around it. Smooth noise here looks like marble
    const cliff = vec3(1).toVar(),
      bump = vec3(0).toVar();
    if (far)
      If(rock.greaterThan(0.01), () => {
        const side = S.step(broad.x.abs(), broad.z.abs()).toVar(),
          u = mix(P.z, P.x, side).toVar(),
          warp = nz(vec2(u, P.y).div(620)).toVar(),
          val = float(0).toVar(),
          joint = float(0).toVar(),
          tilt = vec2(0).toVar();
        [
          [74, 3.4, 1, 0.1],
          [27, 2.6, 0.9, -0.2],
          [11, 2, 0.7, 0.1],
        ].forEach(([w, tall, a, lean], L) => {
          const x = u
              .add(P.y.mul(lean))
              .add(warp.r.sub(0.5).mul(w * 2.6))
              .div(w)
              .toVar(),
            c = x.floor().toVar(),
            h = S.hash(c.mul(7.31).add(L * 91)).toVar(),
            y = P.y
              .add(u.mul(0.16))
              .add(warp.g.sub(0.5).mul(w * 2.2))
              .div(h.mul(0.9).add(0.6).mul(w * tall))
              .add(h.mul(9))
              .toVar(),
            id = c.mul(17.7).add(y.floor().mul(5.13)).add(L * 13),
            e = vec2(x.fract(), y.fract()).toVar(),
            edge = S.min(e, e.oneMinus()).toVar(),
            soft = smoothstep(0.12, 0.45, dFdx(P).length().min(dFdy(P).length()).add(dFdx(P).length().max(dFdy(P).length()).mul(0.12)).div(w))
              .oneMinus()
              .mul(smoothstep(2300, 1500, dist)); // a block under a few pixels goes away, and a range at 3 km is drawn by its snow alone
          val.addAssign(S.hash(id).sub(0.5).mul(a).mul(soft));
          tilt.addAssign(
            vec2(S.hash(id.add(3.7)).sub(0.5), S.hash(id.add(8.1)).sub(0.42))
              .mul(a)
              .mul(soft),
          );
          joint.assign(joint.max(smoothstep(0.11, 0.02, edge.x).max(smoothstep(0.05, 0.01, edge.y).mul(0.55)).mul(a).mul(soft)));
        });
        cliff.assign(
          mix(vec3(0.2, 0.192, 0.19), vec3(0.62, 0.575, 0.52), val.mul(0.62).add(0.46).add(warp.a.sub(0.5).mul(0.9)).saturate()).mul(joint.mul(-0.78).add(1)),
        );
        bump.assign(
          mix(vec3(0, 0, 1), vec3(1, 0, 0), side)
            .mul(tilt.x.mul(1.45))
            .add(vec3(0, tilt.y.mul(0.95), 0)),
        );
      });
    const tone = (land.place.tone ?? meadow)(p),
      lum = C[0].rgb.dot(vec3(0.33)).div(0.22),
      scree = far ? vec3(0.6, 0.56, 0.51) : vec3(0.8, 0.74, 0.66),
      dirt = mix(vec3(1), vec3(0.62, 0.5, 0.38), path.mul(n2.mul(0.7).add(0.3)));
    // the ground under trees, and trees seen from kilometers away: autumn larches unless the place says otherwise
    const { floor: litter = [0.47, 0.5, 0.6], canopy = [[0.24, 0.145, 0.04], [0.16, 0.11, 0.035], [0.045, 0.055, 0.026]] } = land.place;
    const forestC = far
      ? mix(
          mix(vec3(...canopy[0]), vec3(...canopy[1]), n2),
          vec3(...canopy[2]),
          smoothstep(0.35, 0.75, n1.mul(0.5).add(macro.mul(0.5))).mul(0.7),
        )
      : C[1].rgb.mul(vec3(...litter));
    const col = tone
      .mul(mix(far ? lum : lum.pow(1.7), 0.95, away.mul(0.7)))
      .mul(far ? 0.9 : 0.74)
      .mul(W.x)
      .add(forestC.mul(W.y))
      .add(C[2].rgb.mul(scree).mul(dirt).mul(W.z))
      .add(R[0].mul(cliff).mul(W.w))
      .toVar();
    col.mulAssign(macro.mul(0.36).add(0.82));
    const t2 = Q[0]
        .mul(W.x)
        .add(Q[1].mul(W.y))
        .add(Q[2].mul(W.z))
        .add(vec3(0.5, 0.5, 0.9).mul(W.w)),
      d = t2.xy.mul(2).sub(1).mul(close).mul(1.15),
      nor = mix(vec3(N.x.add(d.x), N.y, N.z.sub(d.y)).normalize(), far ? R[1].add(bump).normalize() : R[1], W.w)
        .normalize()
        .toVar(),
      rough = mix(t2.z, R[2].x, W.w).toVar();
    let ao = far ? data.x.mul(0.6).oneMinus() : a.z;
    const snowLine = far
      ? smoothstep(290, 430, P.y.add(n1.sub(0.5).mul(190)).add(n2.sub(0.5).mul(90)).add(broad.z.mul(-70))).mul(
          smoothstep(0.45, 0.6, N.y.mul(0.65).add(broad.y.mul(0.35)).add(n2.sub(0.5).mul(0.2))),
        ) // snow lies on ledges and in gullies. Steep rock stays dark, and that contrast is what draws a mountain
      : float(0);
    if (!far) {
      // wet stones at the edge, then the lake bed under its water
      const y = land.place.level ? land.above(P).toVar() : P.y,
        wet = smoothstep(0.17, 0.05, y.add(n2.sub(0.5).mul(0.12)));
      col.mulAssign(mix(1, 0.4, wet));
      rough.assign(mix(rough, float(0.25), wet.mul(0.8).mul(smoothstep(-0.03, 0.01, y))));
      If(y.lessThan(0), () => {
        const q = y.negate();
        col.mulAssign(mix(vec3(1), vec3(0.62, 0.7, 0.5), smoothstep(0.1, 1.2, q)));
        col.addAssign(
          vec3(0.5, 0.55, 0.4)
            .mul(caustic(p))
            .mul(q.mul(-0.7).exp())
            .mul(smoothstep(0.02, 0.25, q))
            .mul(a.a)
            .mul(0.35),
        );
      });
    }
    const e = weathered(col, rough, N.y, P);
    const c2 = mix(e.col, vec3(0.74, 0.78, 0.85), snowLine),
      r2 = mix(e.rough, float(0.8), snowLine);
    return S.mat3(c2, nor, vec3(r2, ao, far ? data.y : float(1)));
  });
  const R = out().toVar();
  m.colorNode = R[0];
  m.normalNode = cameraViewMatrix.transformDirection(R[1]);
  m.roughnessNode = R[2].x.clamp(0.1, 1);
  m.aoNode = R[2].y;
  m.receivedShadowNode = far ? Fn(([s]) => R[2].z) : land.sunLit();
  return m;
}
export { landMaterial };
