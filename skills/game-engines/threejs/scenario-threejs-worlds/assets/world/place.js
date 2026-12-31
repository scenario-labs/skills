// The place itself, decided on paper before any mesh: where the eye goes, what is near, middle and far. Meters, lake surface at 0, first view looks along -z.
import { noise, fbm, ridged, step, clamp, lerp, smooth, toLine } from './noise.js';
export const CENTER = [18, -66];
export const CHALET = { x: -41, z: -45, turn: 0.5, y: 2.35 }; // on a small point of the left bank, 60 m from the first view
export const CRAG = {
  line: smooth(
    [
      [-84, -58],
      [-78, -72],
      [-66, -83],
      [-50, -90],
      [-33, -93],
    ],
    8,
  ), // the ground and the rock read the same curve
  top: (t) => 9.5 * step(0, 0.22, t) * step(1, 0.72, t) + 1.6 * noise(t * 5, 2),
};
export const PATH = [
  [74, 96],
  [52, 78],
  [33, 62],
  [19, 44],
  [8, 27],
  [3, 17],
  [-6, 9.5],
  [-16, 1],
  [-24.5, -10],
  [-29, -22],
  [-34, -32],
  [-46, -36.5],
  [-55, -45],
  [-57, -57],
  [-53, -69],
  [-43, -78],
  [-30, -84],
  [-14, -90],
];
// distance to the shore, positive on land. An oval bent by noise, with a point under the chalet and a cove before it
export function shore(x, z) {
  const e = Math.hypot((x - 62) / 112, (z + 80) / 84),
    s = (e - 1) * 92 + 9 * noise(x * 0.017 + 3, z * 0.017) + 3.2 * noise(x * 0.062, z * 0.062 + 5) + 0.8 * noise(x * 0.23, z * 0.23);
  return s + 19 * Math.exp(-(((x + 40) / 15) ** 2 + ((z + 42) / 12) ** 2)) + 7 * Math.exp(-(((x - 24) / 8) ** 2 + ((z - 1) / 6) ** 2));
}
const curve = [];
{
  const P = PATH,
    cr = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
  for (let i = 0; i < P.length - 1; i++)
    for (let t = 0; t < 1; t += 0.1) {
      const a = P[Math.max(0, i - 1)],
        b = P[i],
        c = P[i + 1],
        d = P[Math.min(P.length - 1, i + 2)];
      curve.push([cr(a[0], b[0], c[0], d[0], t), cr(a[1], b[1], c[1], d[1], t)]);
    }
  curve.push(P.at(-1));
}
export { curve as pathPoints };
const X = PATH.map((p) => p[0]),
  Z = PATH.map((p) => p[1]),
  BOX = [Math.min(...X) - 8, Math.max(...X) + 8, Math.min(...Z) - 8, Math.max(...Z) + 8]; // far from the path nobody needs the distance: the test saves 160 segments per point
export const pathDist = (x, z) => {
  if (x < BOX[0] || x > BOX[1] || z < BOX[2] || z > BOX[3]) return 99;
  return toLine(curve, x, z)[0];
};

// crests: height along the line, width of the foot. wall 1 = cliff over scree, 0 = rounded forest hill
const CRESTS = [
  {
    wall: 1,
    w: 680,
    pts: [
      [1500, -300, 540],
      [1130, -930, 700],
      [760, -1230, 770],
      [470, -1330, 690],
      [230, -1370, 590],
      [20, -1420, 480],
      [-150, -1560, 370],
      [-330, -1760, 240],
      [-480, -2000, 130],
    ],
  },
  {
    wall: 0.8,
    big: 2.3,
    w: 900,
    pts: [
      [-3300, -1700, 760],
      [-2600, -2500, 930],
      [-1900, -3000, 800],
      [-1350, -3280, 1010],
      [-800, -3500, 880],
      [-200, -3700, 760],
      [500, -3900, 900],
    ],
  },
  {
    wall: 0,
    w: 250,
    pts: [
      [-560, -760, 60],
      [-400, -690, 112],
      [-230, -640, 84],
      [-60, -680, 128],
      [110, -720, 92],
      [300, -760, 60],
    ],
  },
  {
    wall: 0,
    w: 520,
    pts: [
      [-1500, -900, 260],
      [-900, -520, 190],
      [-600, -260, 120],
      [-520, 60, 105],
      [-540, 420, 170],
      [-300, 760, 260],
      [260, 830, 240],
      [760, 560, 260],
      [980, 120, 330],
    ],
  },
  {
    wall: 0.7,
    big: 2,
    w: 820,
    pts: [
      [-2600, 200, 700],
      [-2100, 1700, 860],
      [-600, 2500, 780],
      [900, 2500, 900],
      [2300, 1500, 820],
      [2600, 200, 760],
    ],
  },
];
// a rock face from summit to foot, share of the width and of the height: blunt summit, snow slope, two tiers of cliff with a ledge between, scree
const FACE = [
  [0, 1],
  [0.03, 0.985],
  [0.14, 0.85],
  [0.22, 0.67],
  [0.265, 0.645],
  [0.36, 0.42],
  [0.7, 0.17],
  [1.15, 0],
];
const face = (q) => {
  if (q >= 1.15) return 0;
  let i = 0;
  while (FACE[i + 1][0] < q) i++;
  return lerp(FACE[i][1], FACE[i + 1][1], (q - FACE[i][0]) / (FACE[i + 1][0] - FACE[i][0]));
};
// round backs with sharp notches between them, 0 to about 1.3. Summits and buttresses are made of this; ridged noise, the other way round, gives needles
const dome = (x, y) => Math.abs(noise(x, y)) * 2.2;
function ready(c) {
  const big = (c.big ??= 1), // a far range is drawn with longer waves: the same waves far away make a comb
    L = (c.line = smooth(c.pts, 3)),
    X = c.pts.map((p) => p[0]),
    Z = c.pts.map((p) => p[1]),
    m = c.w * 1.6;
  c.box = [Math.min(...X) - m, Math.max(...X) + m, Math.min(...Z) - m, Math.max(...Z) + m];
  const at = [0];
  for (let i = 1; i < L.length; i++) at.push(at[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]));
  c.tops = Float32Array.from({ length: 257 }, (_, i) => {
    const s = (i / 256) * at.at(-1);
    let k = 0;
    while (k < L.length - 2 && at[k + 1] < s) k++;
    const h = lerp(L[k][2], L[k + 1][2], (s - at[k]) / (at[k + 1] - at[k])),
      cut = (0.2 / big ** 0.4) * dome(s / (390 * big) + 1.3, c.w) + 0.09 * dome(s / (150 * big) + 7, c.w + 3) + 0.035 * dome(s / 47 + 3, c.w + 9) - 0.27;
    return h * (1 + cut * c.wall); // the skyline: shoulders of three sizes
  });
}
export function coarse(x, z) {
  let h = 0;
  const wx = x + 60 * noise(x / 420, z / 420),
    wz = z + 60 * noise(x / 420 + 9, z / 420);
  for (const c of CRESTS) {
    if (!c.line) ready(c);
    if (x < c.box[0] || x > c.box[1] || z < c.box[2] || z > c.box[3]) continue;
    const [d0, t, , len] = toLine(c.line, wx, wz);
    if (d0 > c.w * 1.5) continue;
    const s = t * len,
      i = Math.min(255, (t * 256) | 0),
      top = lerp(c.tops[i], c.tops[i + 1], t * 256 - i);
    if (!c.wall) {
      h = Math.max(h, top * (0.5 + 0.5 * Math.cos(Math.PI * Math.min(1, d0 / c.w))) * (1 + 0.3 * noise(x / 130, z / 130)));
      continue;
    }
    // spurs, buttresses and pillars push the whole face out, gullies cut it back
    const rock = step(c.w * 0.56, c.w * 0.36, d0), // the small ones end with the cliff: scree is smooth
      push =
        (150 * c.big ** 0.5 * (dome(s / (470 * c.big) + 2, d0 / 2600) - 0.45) +
          (74 * (dome(s / 165 + 5 + 0.3 * noise(s / 90, d0 / 160), d0 / 900) - 0.45) + 26 * (dome(s / 54 + 8, d0 / 260) - 0.45)) * rock) *
        step(6, 120, d0) *
        step(c.w * 1.1, c.w * 0.45, d0),
      q = Math.max(0, d0 - push * c.wall) / (c.w * (0.92 + 0.35 * noise(s / 520, 4)));
    h = Math.max(h, top * face(q));
  }
  const s = Math.hypot((x - 62) / 112, (z + 80) / 84),
    rise = 26 * step(1.35, 4.2, s) + 5 * noise(x / 90, z / 90) * step(1.2, 2, s) + 3; // the hollow that holds the lake
  return Math.max(rise, h + 6) + 6 * Math.max(0, noise(x / 60 + 2, z / 60)) * step(1.4, 2.2, s);
}
export function fine(x, z) {
  const s = shore(x, z);
  if (s < 0) {
    const d = -s;
    return -(0.05 * d + 6.5 * (1 - Math.exp(-d / 26)) * step(0, 14, d)) + 0.12 * noise(x * 0.5, z * 0.5) * step(0, 3, d) + 0.04;
  }
  let h =
    0.1 * Math.min(s, 3) +
    1.75 * (1 - Math.exp(-Math.max(0, s - 1.5) / 7)) +
    0.035 * s +
    0.34 * noise(x * 0.11, z * 0.11) * step(2, 9, s) +
    0.12 * fbm(x * 0.5, z * 0.5, 3) * step(1, 5, s) +
    0.02;
  h += 11 * step(-52, -170, x - 0.25 * (z + 40)) + 9 * step(12, 95, z) + 1.1 * noise(x * 0.035, z * 0.035 + 8) * step(8, 30, s);
  const [d, t, side] = toLine(CRAG.line, x, z),
    top = CRAG.top(t) * step(0, 0.03, t) * step(1, 0.97, t);
  h +=
    top * (side < 0 ? step(26, 1, d) * 0.0 + step(0.0, 2.4, d) * step(60, 14, d) : 0) +
    (side > 0 ? 1.5 * step(7, 0.4, d) * step(0, 0.1, t) * step(1, 0.9, t) : 0); // the ground runs up behind the crag, a little scree lies in front
  const c = Math.hypot(x - CHALET.x, z - CHALET.z);
  h = lerp(CHALET.y, h, step(7.2, 13, c));
  const p = pathDist(x, z);
  if (p < 2.6) h -= 0.1 * step(1.1, 0.3, p) * step(0.5, 2, s) + 0.02 * noise(x * 3, z * 3) * step(1, 0.5, p);
  return h;
}
// signed distance to the walls of the chalet, for everything that must stay outside
export const houseDist = (x, z) => {
  const a = x - CHALET.x,
    b = z - CHALET.z,
    c = Math.cos(CHALET.turn),
    s = Math.sin(CHALET.turn),
    u = Math.abs(a * c - b * s) - 3.9,
    v = Math.abs(a * s + b * c) - 4.9;
  return Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(0, Math.max(u, v));
};
export function masks(x, z, h, up) {
  // grass, shore, path, forest
  const near = Math.hypot(x - CENTER[0], z - CENTER[1]) < 230,
    s = near ? shore(x, z) : 60,
    p = near ? pathDist(x, z) + 0.35 * noise(x * 0.9, z * 0.9) : 99,
    e = 0.7 * noise(x * 0.35, z * 0.35),
    clear = near ? step(9, 16, Math.hypot(x - CHALET.x, z - CHALET.z)) * step(-4, -26, z - 0.35 * x - 6) : 1;
  const sedge = near ? step(-0.12, 0.12, noise(x * 0.14 + 7, z * 0.14)) : 0, // on two thirds of the bank the grass goes down to the water and stands in it
    shoreM = Math.max(step(2.3, 0.7, s + e) * (1 - 0.8 * sedge), step(0.3, 0.12, h) * (1 - 0.5 * sedge)),
    pathM = s > 0.5 ? step(0.95, 0.35, p) : 0,
    flat = step(0.66, 0.82, up),
    forest =
      step(-0.16, 0.1, fbm(x * 0.011 + 20, z * 0.011, 4) + 0.08) *
      step(4, 13, s) *
      step(0.62, 0.78, up) *
      step(235, 150, h + 60 * noise(x / 90, z / 90)) *
      clear +
    0.6 * step(-900, -800, z) * step(-520, -570, z) * step(700, 420, Math.abs(x + 130)) * step(0.7, 0.85, up); // the knoll is wooded
  const bare = step(-0.5, -0.3, fbm(x * 0.07, z * 0.07, 3)),
    high = step(250, 150, h + 70 * noise(x / 120, z / 120)),
    scree = near ? 1 : step(0.9, 0.955, up + 0.05 * noise(x / 50, z / 50));
  return [
    flat * bare * (1 - 0.55 * forest) * high * scree * step(0.35, 0.95, p) * step(lerp(0.15, -1.2, sedge), lerp(1.3, -0.35, sedge), s + e) * (near ? step(0.05, 0.8, houseDist(x, z) + e * 0.4) : 1),
    shoreM,
    pathM,
    forest,
  ];
}
export const place = { center: CENTER, coarse, fine, masks, erosion: { drops: 120000, min: 45, keep: 0.8 } };
