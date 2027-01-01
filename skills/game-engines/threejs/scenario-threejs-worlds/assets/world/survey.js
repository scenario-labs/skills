// Measured heights: a 16-bit PNG or a raw file of 16-bit integers or floats becomes a function of x and z, for coarse() and fine().
// An image element or a canvas gives 8 bits, whatever the file holds: 256 steps, three meters each over a range of 800 m. So the file is read here byte by byte.
import { clamp } from './noise.js';

// PNG: size and bits are in the file. Raw: give { width, height, type: 'float32' | 'uint16' | 'int16', little: true }
export async function readHeights(url, { width = 0, height = 0, type = 'float32', little = true } = {}) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  const buf = await res.arrayBuffer(),
    v = new DataView(buf);
  if (v.byteLength > 8 && v.getUint32(0) === 0x89504e47) return png(buf, v);
  const size = type === 'float32' ? 4 : 2;
  if (!width || width * height * size !== buf.byteLength) throw new Error(`${url}: ${buf.byteLength} bytes, not ${width} x ${height} x ${size}`);
  const data = new Float32Array(width * height),
    get = { float32: 'getFloat32', uint16: 'getUint16', int16: 'getInt16' }[type];
  for (let i = 0; i < data.length; i++) data[i] = v[get](i * size, little);
  return { width, height, data, bits: size * 8 };
}
async function png(buf, v) {
  const parts = [];
  let w, h, bits, color, laced;
  for (let p = 8; p < buf.byteLength;) {
    const n = v.getUint32(p),
      name = String.fromCharCode(...new Uint8Array(buf, p + 4, 4));
    if (name === 'IHDR') {
      [w, h] = [v.getUint32(p + 8), v.getUint32(p + 12)];
      [bits, color, laced] = [v.getUint8(p + 16), v.getUint8(p + 17), v.getUint8(p + 20)];
    } else if (name === 'IDAT') parts.push(new Uint8Array(buf, p + 8, n));
    p += n + 12;
  }
  const channels = { 0: 1, 2: 3, 4: 2, 6: 4 }[color];
  if (!channels || laced || bits < 8) throw new Error('PNG with a palette, interlaced or under 8 bits: save it again as plain 16-bit gray');
  const a = new Uint8Array(await new Response(new Blob(parts).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()),
    bpp = (channels * bits) / 8,
    row = w * bpp,
    data = new Float32Array(w * h);
  if (a.length < h * (row + 1)) throw new Error(`PNG cut short: ${a.length} bytes of heights, ${h * (row + 1)} expected`);
  // each row was stored as differences with its neighbors: add them back
  for (let j = 0; j < h; j++) {
    const s = j * (row + 1) + 1,
      f = a[s - 1],
      up = s - row - 1;
    for (let i = 0; i < row; i++) {
      const l = i >= bpp ? a[s + i - bpp] : 0,
        u = j ? a[up + i] : 0,
        c = j && i >= bpp ? a[up + i - bpp] : 0;
      let add = 0;
      if (f === 1) add = l;
      else if (f === 2) add = u;
      else if (f === 3) add = (l + u) >> 1;
      else if (f === 4) {
        const q = l + u - c,
          [x, y, z] = [Math.abs(q - l), Math.abs(q - u), Math.abs(q - c)];
        add = x <= y && x <= z ? l : y <= z ? u : c;
      }
      a[s + i] += add;
    }
    for (let i = 0; i < w; i++) data[j * w + i] = bits === 16 ? a[s + i * bpp] * 256 + a[s + i * bpp + 1] : a[s + i * bpp];
  }
  if (bits === 8) console.warn('heights of 8 bits: expect terraces. Ask for the 16-bit file');
  return { width: w, height: h, data, bits };
}
// cell: meters between two samples. scale: meters per unit of the file. base: height of the value 0. level: height of the water, which becomes 0.
// center: where the middle of the survey stands. The first row is north, -z. Outside, the edge goes on. nodata: a value that means "not measured"
export function survey({ width, height, data }, { cell, scale = 1, base = 0, level = 0, center = [0, 0], nodata = null } = {}) {
  let low = Infinity,
    high = -Infinity;
  for (const h of data)
    if (h !== nodata && h === h) {
      low = Math.min(low, h);
      high = Math.max(high, h);
    }
  if (!Number.isFinite(low)) throw new Error('survey: no measured height in the file. Check nodata');
  const at = (i, j) => {
      const h = data[clamp(j, 0, height - 1) * width + clamp(i, 0, width - 1)];
      return h === nodata || h !== h ? low : h;
    },
    // cubic between samples: with straight lines, every sample shows as a crease in low sun
    c = (a, b, d, e, t) => b + 0.5 * t * (d - a + t * (2 * a - 5 * b + 4 * d - e + t * (3 * (b - d) + e - a))),
    f = (x, z) => {
      const X = clamp((x - center[0]) / cell + (width - 1) / 2, 0, width - 1),
        Z = clamp((z - center[1]) / cell + (height - 1) / 2, 0, height - 1),
        i = Math.floor(X),
        j = Math.floor(Z),
        row = (q) => c(at(i - 1, q), at(i, q), at(i + 1, q), at(i + 2, q), X - i);
      return c(row(j - 1), row(j), row(j + 1), row(j + 2), Z - j) * scale + base - level;
    };
  return Object.assign(f, { low: low * scale + base - level, high: high * scale + base - level, size: [(width - 1) * cell, (height - 1) * cell] });
}
