// noise.js: the one texture every effect reads. For both renderers: the only class it uses is DataTexture
import * as T from 'three';

// Tileable noise, 256 px: R broad fractal, G cells, B fine fractal, A cell edges. Made once, sampled everywhere.
export function fxNoise(seed = 7, S = 256) {
  let s = seed;
  const rnd = () => ((s = (Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9) | 0) >>> 0) / 4294967296;
  const value = (n) => {
    const g = Float32Array.from({ length: n * n }, rnd),
      f = (t) => t * t * (3 - 2 * t);
    return (x, y) => {
      const X = x * n,
        Y = y * n,
        i = X | 0,
        j = Y | 0,
        a = f(X - i),
        b = f(Y - j),
        q = (u, v) => g[(v % n) * n + (u % n)];
      return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b;
    };
  };
  const layers = (n) => [1, 2, 4, 8, 16].map((k) => [value(n * k), 0.5 ** Math.log2(k)]),
    broad = layers(4),
    fine = layers(12),
    K = 9,
    pts = Array.from({ length: K * K }, () => [rnd(), rnd()]);
  const fbm = (l, x, y) => {
      let a = 0,
        w = 0;
      for (const [f, k] of l) {
        a += f(x, y) * k;
        w += k;
      }
      return a / w;
    },
    data = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++)
    for (let x = 0; x < S; x++) {
      const u = x / S,
        v = y / S,
        cx = Math.floor(u * K),
        cy = Math.floor(v * K);
      let a = 9,
        b = 9;
      for (let j = -1; j < 2; j++)
        for (let i = -1; i < 2; i++) {
          const p = pts[((cy + j + K) % K) * K + ((cx + i + K) % K)],
            d = Math.hypot(cx + i + p[0] - u * K, cy + j + p[1] - v * K);
          if (d < a) {
            b = a;
            a = d;
          } else if (d < b) b = d;
        }
      const q = (k) => Math.max(0, Math.min(255, k * 255)),
        o = (y * S + x) * 4;
      data[o] = q((fbm(broad, u, v) - 0.5) * 1.7 + 0.5);
      data[o + 1] = q(1 - a);
      data[o + 2] = q((fbm(fine, u, v) - 0.5) * 1.7 + 0.5);
      data[o + 3] = q(b - a);
    }
  const t = new T.DataTexture(data, S, S);
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.minFilter = T.LinearMipmapLinearFilter;
  t.magFilter = T.LinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}
