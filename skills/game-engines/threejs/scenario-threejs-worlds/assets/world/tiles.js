// Tiling surfaces from a folder: <id>_diff, _nor (green up), _rough, _disp .jpg. With no folder, or when a file is missing, a painted stand-in is used: compose the place before its textures exist.
import { T } from './air.js';
import { rng, clamp, lerp } from './noise.js';
const LOOK = {
    // darkest and lightest color as the file stores them, then how many times the grain repeats across and along
    turf: [[0.3, 0.26, 0.15], [0.84, 0.72, 0.5], 3, 3],
    needles: [[0.24, 0.15, 0.06], [0.93, 0.66, 0.37], 5, 5],
    gravel: [[0.3, 0.28, 0.25], [0.87, 0.83, 0.77], 4, 4],
    sand: [[0.62, 0.53, 0.41], [0.86, 0.77, 0.63], 6, 6],
    granite: [[0.4, 0.42, 0.45], [0.82, 0.87, 0.93], 1, 1],
    bark: [[0.24, 0.2, 0.18], [0.9, 0.81, 0.75], 5, 1],
    wood: [[0.12, 0.1, 0.09], [0.52, 0.44, 0.4], 12, 1],
  },
  told = new Set(),
  store = new Map();
// value noise on a wrapped lattice: the right edge continues on the left one. sx, sy stretch it into grain
function field(n, sx, sy, seed) {
  const F = new Float32Array(n * n);
  let amp = 0.5;
  for (let o = 0; o < 6; o++) {
    const gx = Math.max(2, Math.round(6 * sx * 2 ** o)),
      gy = Math.max(2, Math.round(6 * sy * 2 ** o)),
      r = rng(seed + o * 71),
      G = Float32Array.from({ length: gx * gy }, r);
    if (gx > n || gy > n) break;
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const u = (x / n) * gx,
          v = (y / n) * gy,
          i = u | 0,
          j = v | 0,
          a = u - i,
          b = v - j,
          s = a * a * (3 - 2 * a),
          t = b * b * (3 - 2 * b),
          g = (p, q) => G[(q % gy) * gx + (p % gx)];
        F[y * n + x] += amp * lerp(lerp(g(i, j), g(i + 1, j), s), lerp(g(i, j + 1), g(i + 1, j + 1), s), t);
      }
    amp *= 0.55;
  }
  let lo = 9,
    hi = -9;
  for (const f of F) {
    lo = Math.min(lo, f);
    hi = Math.max(hi, f);
  }
  return F.map((f) => (f - lo) / (hi - lo));
}
function paint(id, kind, n) {
  const [dark, light, sx, sy] = LOOK[id] ?? LOOK.granite,
    key = id + n,
    F = store.get(key) ?? store.set(key, field(n, sx, sy, id.length * 97 + id.charCodeAt(0))).get(key),
    D = new Uint8ClampedArray(n * n * 4);
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const k = y * n + x,
        f = F[k],
        o = k * 4,
        c =
          kind === 'diff'
            ? dark.map((d, i) => lerp(d, light[i], f) * 255)
            : kind === 'nor'
              ? [
                  128 - (F[y * n + ((x + 1) % n)] - F[y * n + ((x + n - 1) % n)]) * 900,
                  128 + (F[((y + 1) % n) * n + x] - F[((y + n - 1) % n) * n + x]) * 900,
                  235,
                ]
              : [f * 255, f * 255, f * 255];
      D.set([clamp(c[0], 0, 255), clamp(c[1], 0, 255), clamp(c[2], 0, 255), 255], o);
    }
  return D;
}
export async function tilePixels(base, id, kind, n = 1024) {
  if (!base) return paint(id, kind, n);
  try {
    const a = await fetch(`${base}${id}_${kind}.jpg`);
    if (!a.ok) throw 0;
    const b = await createImageBitmap(await a.blob(), { colorSpaceConversion: 'none' }),
      x = new OffscreenCanvas(n, n).getContext('2d', { willReadFrequently: true });
    x.drawImage(b, 0, 0, n, n);
    return x.getImageData(0, 0, n, n).data;
  } catch {
    if (!told.has(id)) {
      told.add(id);
      console.info(`No ${base}${id}_*.jpg: painted stand-in used`);
    }
    return paint(id, kind, n);
  }
}
export async function tileTexture(base, id, kind, srgb = false) {
  const n = 1024,
    D = await tilePixels(base, id, kind, n),
    row = n * 4,
    F = new Uint8Array(D.length);
  for (let y = 0; y < n; y++) F.set(D.subarray((n - 1 - y) * row, (n - y) * row), y * row);
  const t = new T.DataTexture(F, n, n);
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.magFilter = T.LinearFilter;
  t.minFilter = T.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 8;
  if (srgb) t.colorSpace = T.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
} // rows upside down, as an image texture is uploaded
