// What every thin plant part shares: light that comes through it, alpha that survives distance, and cards baked from real geometry.
import { T, S, U } from './air.js';
import { clamp } from './noise.js';
const { Fn, float, vec2, vec3, positionWorld, cameraPosition, screenCoordinate, mix } = S;

// A leaf lit from behind glows in its own color. The normal is turned to the lit side and the color becomes the transmitted one, so shadow maps still apply to it
export const throughLight = (N, col, through, forward = 1) => {
  const s = N.dot(U.sunDir).toVar(),
    back = S.step(s, 0),
    V = positionWorld.sub(cameraPosition).normalize(),
    glow = V.dot(U.sunDir)
      .max(0)
      .pow(4)
      .mul(1.5 * forward)
      .add(1);
  return { normal: N.sub(U.sunDir.mul(s.mul(2).mul(back))).normalize(), color: mix(col, col.mul(through).mul(glow), back) };
};
// send only the instances in use, and only when the camera has moved: a pool of 1,500 trees is 2 MB, the part in use is often 50 KB
export const send = (a, n) => {
  a.clearUpdateRanges();
  if (n) {
    a.addUpdateRange(0, n * a.itemSize);
    a.needsUpdate = true;
  }
};
export const watch = () => {
  const last = new T.Matrix4().makeScale(0, 0, 0),
    now = new T.Matrix4();
  return (cam) => {
    now.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    if (now.equals(last)) return false;
    last.copy(now);
    return true;
  };
};
export const ign = () => S.fract(S.fract(screenCoordinate.xy.dot(vec2(0.06711056, 0.00583715))).mul(52.9829189)); // even noise for a cross fade between two levels of detail

// render small scenes to a tile each and return the pixels, first row at the bottom on both backends
export async function bakeTiles(renderer, tiles, w, h, samples = 4) {
  // tiles: [{ object, camera }]
  const rt = new T.RenderTarget(w, h, { type: T.UnsignedByteType, samples }),
    old = renderer.getRenderTarget(),
    tone = renderer.toneMapping,
    col = new T.Color(),
    a0 = renderer.getClearAlpha();
  renderer.getClearColor(col);
  renderer.toneMapping = T.NoToneMapping;
  renderer.setClearColor(0x000000, 0);
  const out = [];
  for (const t of tiles) {
    const s = new T.Scene();
    s.add(t.object);
    renderer.setRenderTarget(rt);
    renderer.clear();
    renderer.render(s, t.camera);
    renderer.setRenderTarget(old);
    const px = await renderer.readRenderTargetPixelsAsync(rt, 0, 0, w, h),
      d = new Uint8Array(w * h * 4),
      flip = !renderer.backend.isWebGLBackend;
    for (let y = 0; y < h; y++) d.set(px.subarray(y * w * 4, (y + 1) * w * 4), (flip ? h - 1 - y : y) * w * 4);
    out.push(d);
    s.remove(t.object);
  }
  renderer.toneMapping = tone;
  renderer.setClearColor(col, a0);
  rt.dispose();
  return out;
}
export function atlas(tiles, w, h, cols, { coverage = null, fill = null } = {}) {
  // paste tiles, grow the edge colors outward, then build mips by hand
  const rows = Math.ceil(tiles.length / cols),
    W = w * cols,
    H = h * rows,
    D = new Uint8Array(W * H * 4);
  tiles.forEach((t, i) => {
    const x0 = (i % cols) * w,
      y0 = Math.floor(i / cols) * h,
      s = [0, 0, 0, 0];
    for (let k = 0; k < t.length; k += 4)
      if (t[k + 3] > 128) {
        s[0] += t[k];
        s[1] += t[k + 1];
        s[2] += t[k + 2];
        s[3]++;
      }
    const mean = fill ?? [0, 1, 2].map((c) => s[c] / Math.max(1, s[3]));
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const k = (y * w + x) * 4,
          q = ((y0 + y) * W + x0 + x) * 4,
          a = t[k + 3] / 255;
        for (let c = 0; c < 3; c++)
          D[q + c] = a > 0.02 ? clamp(t[k + c] / Math.max(a, 0.02), 0, 255) * Math.min(1, a * 1.5) + mean[c] * (1 - Math.min(1, a * 1.5)) : mean[c];
        D[q + 3] = t[k + 3];
      }
  }); // see-through texels keep the color of the plant, or mips bleed black
  const tex = new T.DataTexture(D, W, H);
  tex.mipmaps = coverage === null ? [] : coverageMips(D, W, H, w, h, coverage);
  tex.generateMipmaps = coverage === null;
  tex.magFilter = T.LinearFilter;
  tex.minFilter = T.LinearMipmapLinearFilter;
  tex.anisotropy = 4;
  tex.needsUpdate = true;
  return tex;
}
// Averaging alpha makes foliage thin out with distance. Each level, in each tile, is rescaled until the share of texels above the cut is the one of level 0 (Castano)
function coverageMips(D, W, H, tw, th, cut) {
  const out = [{ data: D, width: W, height: H }];
  let p = D,
    w = W,
    h = H,
    level = 0;
  const share = (a, w, x0, y0, tw, th, s) => {
      let c = 0;
      for (let y = y0; y < y0 + th; y++) for (let x = x0; x < x0 + tw; x++) if (a[(y * w + x) * 4 + 3] * s > cut * 255) c++;
      return c / (tw * th);
    },
    goal = [];
  for (let y = 0; y < H; y += th) for (let x = 0; x < W; x += tw) goal.push(share(D, W, x, y, tw, th, 1));
  while (w > 1 || h > 1) {
    const w2 = Math.max(1, w >> 1),
      h2 = Math.max(1, h >> 1),
      q = new Uint8Array(w2 * h2 * 4),
      sx = w > 1 ? 1 : 0,
      sy = h > 1 ? 1 : 0;
    level++;
    for (let y = 0; y < h2; y++)
      for (let x = 0; x < w2; x++)
        for (let c = 0; c < 4; c++) {
          const a = (y * (1 + sy) * w + x * (1 + sx)) * 4 + c;
          q[(y * w2 + x) * 4 + c] = (p[a] + p[a + sx * 4] + p[a + sy * w * 4] + p[a + sy * w * 4 + sx * 4]) / 4;
        }
    const r = q.slice(),
      a = tw >> level,
      b = th >> level;
    if (a >= 2 && b >= 2) {
      let i = 0;
      for (let y = 0; y < h2; y += b)
        for (let x = 0; x < w2; x += a) {
          let lo = 0.3,
            hi = 8;
          for (let k = 0; k < 12; k++) {
            const t = (lo + hi) / 2;
            if (share(q, w2, x, y, a, b, t) < goal[i]) lo = t;
            else hi = t;
          }
          i++;
          for (let yy = y; yy < y + b; yy++)
            for (let xx = x; xx < x + a; xx++) {
              const k = (yy * w2 + xx) * 4 + 3;
              r[k] = Math.min(255, q[k] * hi);
            }
        }
    }
    out.push({ data: r, width: w2, height: h2 });
    p = q;
    w = w2;
    h = h2;
  }
  return out;
}
// growing list of triangles with any attributes: a.vert({position:[..], ...}) returns its index
export class Builder {
  constructor(spec) {
    this.spec = spec;
    this.d = Object.fromEntries(Object.keys(spec).map((k) => [k, []]));
    this.i = [];
    this.n = 0;
  }
  vert(o) {
    for (const k in this.spec) {
      const v = o[k];
      if (typeof v === 'number') this.d[k].push(v);
      else if (v.isVector3) this.d[k].push(v.x, v.y, v.z);
      else this.d[k].push(...v);
    }
    return this.n++;
  }
  tri(...a) {
    this.i.push(...a);
  }
  quad(a, b, c, d) {
    this.i.push(a, b, c, a, c, d);
  }
  geometry(G = T.BufferGeometry) {
    const g = new G();
    for (const k in this.spec) g.setAttribute(k, new T.Float32BufferAttribute(this.d[k], this.spec[k]));
    g.setIndex(this.i);
    return g;
  }
}
export const tube = (B, pts, rad, sides, extra = () => ({})) => {
  let nrm = Math.abs(pts[1].clone().sub(pts[0]).normalize().x) > 0.8 ? new T.Vector3(0, 1, 0) : new T.Vector3(1, 0, 0),
    len = 0,
    prev = null;
  pts.forEach((p, i) => {
    const t = (pts[i + 1] ?? p)
      .clone()
      .sub(pts[i - 1] ?? p)
      .normalize();
    nrm.sub(t.clone().multiplyScalar(nrm.dot(t))).normalize();
    const b = t.clone().cross(nrm),
      row = [];
    if (i) len += p.distanceTo(pts[i - 1]);
    for (let k = 0; k <= sides; k++) {
      const a = (k / sides) * 6.28319,
        d = nrm.clone().multiplyScalar(Math.cos(a)).addScaledVector(b, Math.sin(a)),
        f = i / (pts.length - 1),
        R = rad(f, a);
      row.push(B.vert({ position: p.clone().addScaledVector(d, R), normal: d, uv: [k / sides, len], ...extra(f, d) }));
    }
    if (prev) for (let k = 0; k < sides; k++) B.quad(prev[k], prev[k + 1], row[k + 1], row[k]);
    prev = row;
  });
};
