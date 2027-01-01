# Surface, wear and variation

Load this when the forms are right and the object still looks like plastic. Code:
`assets/surface.js` and `assets/bake.js`, copied as `./kit/`. Light and tone:
`scenario-threejs-look`.

## Contents

1. What the geometry tells the material
2. Setup
3. Wear that has a reason
4. Seeds
5. Occlusion, once
6. Traps

## 1. What the geometry tells the material

One material draws the whole machine, without an image file. It reads four things written in the
vertices:

| Attribute | Holds                                                              | Written by                                |
| --------- | ------------------------------------------------------------------ | ----------------------------------------- |
| `edge`    | 1 on a bevel, 0 past the support band                              | The forms                                 |
| `gp`      | Position in the assembled object, meters. The pattern sticks to it | `dress()`, then `A.build()` for each copy |
| `base`    | Color, and occlusion in w                                          | `dress()`, `occlusion()`                  |
| `surf`    | Metalness, roughness, kind, wear                                   | `dress()`                                 |

**For a machine, use this material rather than `wornMetal()` of `scenario-threejs-look`** when the
parts are painted or mixed, come apart or are drawn in one batch: it needs no UVs, one material
covers every part, and wear follows the edges. Take `wornMetal()` for a few polished or blued steel
parts matched to a photo: it is an image, needs UVs in meters, and one material per metal.

With position and normal that makes six vertex buffers. WebGPU allows eight by default, so pack
before adding.

## 2. Setup

```js
import { dress, surfaceNodes, surfaceGLSL } from './kit/surface.js';
import { named, occlusion } from './kit/bake.js';

export async function finish( A, scene, webgl ) {
  for ( const p of A.parts ) p.geometry = dress( p.geometry.clone(), p.kind, { wear: p.wear, grain: p.grain, seed: named( p.name ) } ); // a clone: two parts may share one geometry
  occlusion( A.parts.map( ( p ) => ( { geometry: p.geometry, matrix: p.at[ 0 ], receive: p.kind !== 'dial' } ) ), { rays: 24, dist: 0.12 } );
  const material = webgl ? surfaceGLSL() : await surfaceNodes(); // same formulas: GLSL for WebGLRenderer, nodes for WebGPURenderer
  scene.add( A.build( material ) ); return material;
}
```

Kinds: `paint`, `enamel`, `machine`, `steel`, `iron`, `brass`, `copper`, `wood` (with
`grain: 'x' | 'y' | 'z'`), `rubber`, `cloth`, `rope`, `dial`, `black`. Or an object
`{ color, metal, rough, what }`.

## 3. Wear that has a reason

`wear` runs from -1 (protected) to 1 (handled every day). Decide it per part, from use:

| Where                                      | Wear                                |
| ------------------------------------------ | ----------------------------------- |
| Grip of a wheel, latch, step, door edge    | 0.6 to 1                            |
| Corners that hit things: skids, feet, lids | 0.4 to 0.7                          |
| Large painted plates                       | 0.05 to 0.35. More makes camouflage |
| Behind, under, inside a groove             | -0.5 to 0, and grime instead        |

- Painted iron wears through in layers: paint, primer, metal. A chip shows a rim of primer. Cracks
  in the paint open first near edges.
- Bare metal does the opposite: it is bright where hands touch, dark in hollows.
- Water runs down from bolts and lips. Rust and dirt streak along gravity, not in all directions.
- Vary at four scales: the tone of a whole plate, patches of 5 to 10 cm, grain under 5 mm, the edge.
  One scale alone looks like noise.
- Wear follows the radius too: multiply by `min( 1, 0.005 / R )`, or a wide casting radius strips
  itself bare.
- The end of a beam shows rings, not grain. The material tests the face normal against the grain.
- Color of metal: name plates at metalness 0.55 and roughness 0.5 stay readable. A polished one
  mirrors a dark room and swallows its letters.

## 4. Seeds

- `rng( seed )` gives a repeatable series. `named( 'hatch/bolt 7' )` gives a number that belongs to
  a name: it stays the same when parts are added before it. Never `Math.random()`.
- What may vary: rotation of a bolt around its axis, tone of a plate (6%), a link's lie, a book's
  lean. What may not: pitch, alignment, diameter. Machines are regular, and their accidents are
  small.
- Write the rule before the random number: "slots never line up", "one tile in forty is a repair",
  "no two neighbors alike".

## 5. Occlusion, once

- `occlusion()` lets every part see every other and writes one value per vertex. Reach: 10 to 18% of
  the object. 24 to 32 rays are enough.
- It is per vertex, so a large face needs rows inside: 7 cm on a floor, 30 cm on a wall. Without
  them, the dark of its corners spreads over the whole face. A shaft or column too:
  `turned( profile, { step: 0.01 } )`.
- Keep it off dials, text and glass with `receive: false`.
- Run it at build time and ship the bytes: `packOcclusion()` gives one byte per vertex,
  `applyOcclusion()` refuses a file whose length does not match. The bell with its workshop: 559 KB
  in place of 10 million rays at each load.
- Fade it when parts fly apart: `material.userData.shade.value`.

## 6. Traps

| Seen                                 | Cause                                            | Fix                                                                                 |
| ------------------------------------ | ------------------------------------------------ | ----------------------------------------------------------------------------------- |
| Whole face worn                      | No support band, 12-triangle box                 | `band` in `plate`, `turned`, `block`                                                |
| No relief at all from a node         | `bumpMap()` with a height computed from position | `reliefNode( S, height )`                                                           |
| Pattern swims when the part moves    | Pattern keyed on world position                  | Key it on `gp`, the assembled place                                                 |
| All rivets carry the same stain      | Pattern keyed on the shared geometry             | `A.build()` keys each copy on its place. Without it, `dress()` after `applyMatrix4` |
| Shimmer in the distance              | Scratches and joints smaller than a pixel        | Fade them by pixel size                                                             |
| Primer looks pink                    | AgX takes color out of bright reds               | A deeper red than the reference                                                     |
| Shadow left on a part that has moved | Baked occlusion                                  | Lower `shade` with the opening                                                      |
