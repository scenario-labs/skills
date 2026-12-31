# Sewn forms: sofas, cushions, a thrown blanket, a pile rug

[`scripts/upholstery.js`](../scripts/upholstery.js) builds them in code, with `three` only. It runs
once, before the first frame, and its geometry works on every renderer. Units and UVs are in meters.
Cloth, wool, light and lens are in `interior-set.md` of `scenario-threejs-look`.

A sofa made of rounded boxes looks like plastic whatever its material. Cloth is pulled by its seams,
swells between them, and gives way under what rests on it.

## The functions

A part is `{ geometry, sdf }`. The `sdf` gives the distance to the surface, so parts can press on
one another and shade one another.

| Function                      | Makes                                                  | What makes it look real                                                                 |
| ----------------------------- | ------------------------------------------------------ | --------------------------------------------------------------------------------------- |
| `cushion()`                   | Seat, back, arm, plinth, mattress                      | `crown` swells a face 1 to 4 cm, `dents` where somebody sat, `seams` with small gathers |
| `pillow()`                    | Loose pillow, two covers sewn at the rim               | `pinch` draws the sides in and leaves the corners out; `chop` is the dent of a hand     |
| `settle()`                    | Presses a part flat against what it rests on           | Contact without a gap and without crossing                                              |
| `throwOver()`                 | A blanket that falls over parts, with fringe           | `gather` 0.6 to 0.7 makes the folds: a cloth laid at full width has none                |
| `bend()`                      | A curved sofa from a straight one                      | The whole piece shares one center                                                       |
| `shade()`                     | Contact shade in vertex colors                         | Dark lines between cushions, on every renderer, without a pass                          |
| `pile()`                      | A rug of tight curls, one instanced draw               | Thick rounded edge, flattened paths, legs that sink in                                  |
| `tube()`, `put()`, `smooth()` | Threads and piping; placement; normals across UV seams |                                                                                         |

## Order of work

1. **Sizes first.** Seat 0.40 to 0.48 m high and 0.80 m deep, arm 0.55 to 0.62 m high, back 0.80 to
   0.90 m. Coffee table 0.35 to 0.40 m. Pillows 0.40 to 0.55 m.
2. **Fixed parts**, straight, with `put()`. Neighbors that touch get `stops`: a plane where the
   cushion goes flat. Two swollen faces side by side always cross without it.
3. **Backs, then pillows.** Lean each one, place it 1 to 3 cm too deep, then `settle()` it on what
   is already there. The last one rests on the others.
4. **Blanket.** `throwOver()` drops it from above the arm. Give it every part it may touch, pillows
   included.
5. **`shade()`** every part against the others, still straight, threads of the fringe too. `cloth()`
   reads vertex colors: a mesh without them is black on `WebGLRenderer`.
6. **`bend()` last**, all parts with the same radius. A bend never makes two parts cross.
7. **Rug.** Give `pile()` everything that stands on it as `solids`, in the rug's own coordinates.

```js
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { cushion, pillow, put, settle, throwOver, bend, shade, pile } from './upholstery.js';

// Curved two-seater, two pillows, a blanket over the right arm, a rug. radius: from the sofa to the center of its curve
export function seating({ radius = 3.1, phone = false } = {}) {
  const fixed = [put(cushion({ w: 1.556, h: 0.15, d: 0.81, r: 0.025 }), [0, 0.13, 0.035]), put(cushion({ w: 1.556, h: 0.58, d: 0.16, r: 0.05 }), [0, 0.345, -0.46])];
  for (const s of [-1, 1]) {
    const beside = [['x', -s * 0.3895, -s], ['x', s * 0.3885, s]]; // the other seat, and the arm
    const seat = put(cushion({ w: 0.8, h: 0.25, d: 0.8, r: 0.055, crown: { 'y+': 0.032, 'z+': 0.014 }, dents: [{ at: [0.03 * s, -0.02], r: 0.2, depth: 0.012 }], seams: [['y', 0.07], ['y', -0.07]], stops: beside, seed: 4 + s }), [s * 0.39, 0.335, 0.085]);
    const back = settle(put(cushion({ w: 0.8, h: 0.43, d: 0.23, r: 0.075, crown: { 'z+': 0.04, 'y+': 0.018 }, seams: [['z', 0.04], ['z', -0.04]], stops: beside, seed: 8 + s }), [s * 0.39, 0.655, -0.3], [-13, 0, 0]), [fixed[1], seat], { gap: 0.003 });
    const arm = put(cushion({ w: 0.27, h: 0.53, d: 1.02, r: 0.085, crown: { 'y+': 0.012, 'z+': 0.012 }, seams: [['z', 0.425]], stops: [['x', -s * 0.1335, -s]], seed: 12 + s }), [s * 0.915, 0.32, -0.02]);
    fixed.push(seat, back, arm);
  }
  const square = settle(put(pillow({ w: 0.5, h: 0.5, t: 0.18, chop: 0.02, seed: 3 }), [-0.45, 0.725, -0.06], [-22, 14, 3]), fixed);
  const long = settle(put(pillow({ w: 0.6, h: 0.31, t: 0.16, pinch: 0.035, seed: 9 }), [0.36, 0.605, 0], [-24, -5, 2]), fixed);
  const blanket = throwOver([...fixed, long], { w: 1, l: 0.95, at: [1.03, 0.8, 0.04], turn: 5, gather: 0.6, pleats: 5, floorAt: 0.03, seed: 5 }), all = [...fixed, square, long];
  for (const p of all) shade(p.geometry, all.filter((o) => o !== p), { floorAt: 0 });
  shade(blanket.geometry, fixed, { reach: 0.1, strength: 0.6, floorAt: 0 }); for (const t of blanket.threads) shade(t, fixed, { reach: 0.05, strength: 0.4 });
  const post = (x, z, r, h) => ({ geometry: new THREE.CylinderGeometry(r, r, h, 48).translate(x, h / 2, z), sdf: ([a, b, c]) => Math.max(Math.hypot(a - x, c - z) - r, b - h) });
  const feet = [[-0.86, 0.38], [0.86, 0.38], [-0.86, -0.42], [0.86, -0.42], [0, 0.36]].map(([x, z]) => post(x, z, 0.026, 0.062));
  for (const p of [...all, blanket, ...feet]) bend(p, radius);
  const fringe = mergeGeometries(blanket.threads.map((g) => { g = g.clone(); g.userData = {}; return g; })); // one draw for all the threads
  const at = [0, 0, 1.02], onRug = (p) => ({ sdf: ([x, y, z]) => p.sdf([x + at[0], y + at[1], z + at[2]]) });
  const legs = [post(-0.25, 1.31, 0.115, 0.33), post(0.27, 1.23, 0.145, 0.33)]; // the two drums of a coffee table
  const rug = pile({ w: 3.1, d: 2.15, ...(phone ? { pitch: 0.017, sides: 3, rings: 4 } : {}), solids: [...fixed, ...feet, ...legs].map(onRug), walks: [[-1.5, 0.35, 0.9, 0.95, 0.2]], seed: 4 });
  return { fixed, square, long, blanket: blanket.geometry, fringe, feet, legs, rug, rugAt: at };
}
```

## Rug: size of the curl

The eye reads the size of the curl before anything else.

| Yarn                                                                 | Reads as                                          |
| -------------------------------------------------------------------- | ------------------------------------------------- |
| Open tufts with tips                                                 | Shredded leaves, with bare holes and a spiky edge |
| Curls longer than 2 cm                                               | Rice or pasta                                     |
| Closed curls every 11.5 mm, 21 mm high, yarn 9 mm thick at the crest | Wool                                              |

- **Closed curl.** The yarn goes over and back into the backing: no end is seen, so nothing is
  pointed.
- **Hollows between groups at 0.86 of the crest, not at 0.6.** Wool lets light through. Dark holes
  read as a crust.
- **Edge.** Curls lean out and get lower over the last 3 cm. The backing stays 2 cm inside.
- **Single-sided material.** With `DoubleSide`, the inside of the yarn shows as small dark cuts.
- **Shadows:** the backing casts, the curls only receive. Their own shadow is in the vertex colors.

| Rug of 3.1 x 2.15 m                       | Curls  | Triangles each | Total        | Draws |
| ----------------------------------------- | ------ | -------------- | ------------ | ----- |
| Hero                                      | 57,200 | 40             | 2.29 million | 1     |
| Phone: `pitch: 0.017, sides: 3, rings: 4` | 26,640 | 18             | 0.48 million | 1     |

An AO or depth pass draws it a second time. For a rug seen from 6 m or more, use the phone values
everywhere.

## Checks

- **Crossings.** Test each edge of one part against the triangles of the others, with
  `three-mesh-bvh`. The count is 0. A blanket solved with coarser `cells` falls differently: 0.024
  went into a pillow where 0.016 did not.
- **Outline.** Look at the piece as a black shape. If the sides are straight lines, raise `crown`
  and `pinch`.
- **Contact.** One close view under each pillow, each leg and the end of the blanket.
- **From behind and from above** too: the back of a sofa is seen as soon as the camera turns.

Build time grows with `steps` of the blanket and the number of pillows. Build in a worker, or save
the result as GLB, when the page must open at once.
