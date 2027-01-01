// CPU noise, random numbers and curves. The land, the plants and the checks all read these, so everything agrees.
const P = new Uint8Array(512);
{
  let s = 7;
  const r = () => (s = (s * 16807) % 2147483647) / 2147483647,
    a = [...Array(256).keys()];
  for (let i = 255; i > 0; i--) {
    const j = Math.floor(r() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  for (let i = 0; i < 512; i++) P[i] = a[i & 255];
}
export const rng = (s) => () => {
  s = (s + 0x6d2b79f5) | 0;
  let t = Math.imul(s ^ (s >>> 15), 1 | s);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const step = (a, b, x) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
}; // smooth step, a may be larger than b
const G = [1, 1, -1, 1, 1, -1, -1, -1, 1.414, 0, -1.414, 0, 0, 1.414, 0, -1.414];
const grad = (h, a, b) => G[(h & 7) * 2] * a + G[(h & 7) * 2 + 1] * b;
export function noise(x, y) {
  // gradient noise, about -0.7 to 0.7
  const xi = Math.floor(x),
    yi = Math.floor(y),
    fx = x - xi,
    fy = y - yi,
    X = xi & 255,
    Y = yi & 255;
  const u = fx * fx * fx * (fx * (fx * 6 - 15) + 10),
    v = fy * fy * fy * (fy * (fy * 6 - 15) + 10),
    A = P[X] + Y,
    B = P[X + 1] + Y;
  const n0 = grad(P[A], fx, fy),
    n1 = grad(P[B], fx - 1, fy),
    n2 = grad(P[A + 1], fx, fy - 1),
    n3 = grad(P[B + 1], fx - 1, fy - 1);
  return n0 + (n1 - n0) * u + (n2 - n0) * v + (n0 - n1 - n2 + n3) * u * v;
}
// every octave is turned by 37 degrees, or the axes of the grid show up as straight valleys
export function fbm(x, y, octaves = 5) {
  let a = 0.5,
    s = 0;
  for (let i = 0; i < octaves; i++) {
    s += a * noise(x, y);
    [x, y] = [x * 1.6 - y * 1.2 + 17.3, x * 1.2 + y * 1.6];
    a *= 0.5;
  }
  return s;
}
export function ridged(x, y, octaves = 5) {
  // sharp crests, 0 to about 1. Each octave is weighted by the one above, so valleys stay smooth
  let a = 0.5,
    s = 0,
    w = 1;
  x += 0.5 * noise(y * 0.9 + 4, x * 0.9);
  y += 0.5 * noise(x * 0.9, y * 0.9 + 7);
  for (let i = 0; i < octaves; i++) {
    let n = 1 - Math.abs(noise(x, y)) * 1.6;
    n = Math.max(0, n) ** 2 * w;
    w = Math.min(1, n * 1.6);
    s += a * n;
    [x, y] = [x * 1.6 - y * 1.2 + 9.1, x * 1.2 + y * 1.6];
    a *= 0.5;
  }
  return s;
}
const wrapped = (x, y, p) => {
  // gradient noise that repeats every p cells, for a tiling texture
  const xi = Math.floor(x),
    yi = Math.floor(y),
    fx = x - xi,
    fy = y - yi,
    u = fx * fx * (3 - 2 * fx),
    v = fy * fy * (3 - 2 * fy);
  const g = (i, j, a, b) => {
    i = ((i % p) + p) % p;
    j = ((j % p) + p) % p;
    let h = Math.imul(i + 1, 374761393) ^ Math.imul(j + 7, 668265263) ^ Math.imul(p, 1274126177);
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    h ^= h >>> 16;
    const t = ((h >>> 0) / 4294967296) * 6.2832;
    return Math.cos(t) * a + Math.sin(t) * b;
  };
  const a = g(xi, yi, fx, fy),
    b = g(xi + 1, yi, fx - 1, fy),
    c = g(xi, yi + 1, fx, fy - 1),
    d = g(xi + 1, yi + 1, fx - 1, fy - 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
export function noisePixels(n = 256) {
  // four tiling fields: r coarse, g medium, b fine, a five octaves
  const d = new Uint8Array(n * n * 4),
    f = (x, y, p, o) => {
      let a = 0.7,
        s = 0;
      for (let i = 0; i < o; i++) {
        s += a * wrapped((x * p) / n, (y * p) / n, p);
        p *= 2;
        a *= 0.5;
      }
      return clamp(s * 0.9 + 0.5) * 255;
    };
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const k = (y * n + x) * 4;
      d[k] = f(x, y, 4, 4);
      d[k + 1] = f(x + 90, y + 31, 8, 3);
      d[k + 2] = f(x, y, 16, 3);
      d[k + 3] = f(x + 17, y + 5, 6, 5);
    }
  return d;
}
// a curve through points, n steps between two of them
export const smooth = (P, n) => {
  const at = (i) => P[clamp(i, 0, P.length - 1)],
    o = [];
  for (let i = 0; i < P.length - 1; i++)
    for (let k = 0; k < n; k++) {
      const t = k / n,
        [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
      o.push(b.map((_, j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t)));
    }
  o.push(P.at(-1));
  return o;
};
// from a point to a line: [distance, share of its length 0..1, side (1 = right hand when walking along it), length]
export const toLine = (L, x, z) => {
  let best = 1e9,
    s = 0,
    at = 0,
    side = 1;
  for (let i = 0; i < L.length - 1; i++) {
    const [ax, az] = L[i],
      dx = L[i + 1][0] - ax,
      dz = L[i + 1][1] - az,
      l = Math.hypot(dx, dz),
      t = clamp(((x - ax) * dx + (z - az) * dz) / (l * l)),
      px = x - ax - dx * t,
      pz = z - az - dz * t,
      d = Math.hypot(px, pz);
    if (d < best) {
      best = d;
      at = s + l * t;
      side = Math.sign(px * -dz + pz * dx) || 1;
    }
    s += l;
  }
  return [best, at / s, side, s];
};
