# Keeping a detailed object light

Load this when parts number in the hundreds, before choosing how to draw them. General frame
budgets: `scenario-threejs-performance`.

## Contents

1. Choose per state
2. Measured on one machine
3. Traps with proof
4. Export
5. Where triangles go

## 1. Choose per state

| State                                                 | Draw                                           | Why                                           |
| ----------------------------------------------------- | ---------------------------------------------- | --------------------------------------------- |
| Closed, moving as a machine                           | One merged mesh per joint and material         | 546 parts of the bell became 23 meshes        |
| Exploded, picked, labeled                             | One mesh per part, `InstancedMesh` for repeats | Each moves alone                              |
| The same with hundreds of parts, `WebGLRenderer`      | `A.build( material, { batch: true } )`         | One `BatchedMesh` per material, shut and open |
| Never comes apart                                     | One mesh per material                          | Nothing to gain from parts                    |
| Thousands of different static pieces, `WebGLRenderer` | `BatchedMesh`                                  | Few calls                                     |

`Assembly.build()` makes both sets. The second is built at its first use. That first use freezes the
page: on a hatch of 33 parts, 700 ms on the WebGL 2 fallback, 77 on WebGPU, 22 on `WebGLRenderer`.
`await A.prepare( renderer, scene, camera )` behind the loading screen brings it to 0 to 3 ms.
Measure it with `model.mjs open`: [touch-and-steps.md](touch-and-steps.md).

### Hundreds of parts to click, in one batch

```js
import { acceleratedRaycast, computeBatchedBoundsTree } from 'three-mesh-bvh';
scene.add( A.build( material, { batch: true } ) ); A.update( 0 );
THREE.Mesh.prototype.raycast = THREE.BatchedMesh.prototype.raycast = acceleratedRaycast; // both: a batch tests its parts through a hidden Mesh, and with one missing every pick returns nothing
THREE.BatchedMesh.prototype.computeBoundsTree = computeBatchedBoundsTree;
A.root.traverse( ( o ) => { if ( o.isBatchedMesh ) o.computeBoundsTree(); } );
let lit = null; export function touch( raycaster ) { raycaster.firstHitOnly = true; const hit = A.pick( raycaster ); if ( lit ) A.tint( lit ); lit = hit && hit.part.name; if ( lit ) A.tint( lit, new THREE.Color( 1.9, 1.5, 1 ) ); return hit; } // above 1: brighter than its paint
```

An armored limb of 152 parts: 3 calls per frame with the shadow pass and the floor, shut or open,
the same picks as with separate meshes, 0.03 ms each. Without `Assembly`, the same rules:

- Share geometries: one `addGeometry()` per shape, one `addInstance()` per copy. All need the same
  attributes and an index.
- `setColorAt( id, white )` for every instance before the first frame. The first color changes the
  shader, and the first click would freeze the page.
- `sortObjects`, `perObjectFrustumCulled` and `frustumCulled` to false: otherwise the list of draws
  is written again each frame.
- After `setMatrixAt()`, null `boundingSphere` and `boundingBox`. `hit.batchId` names the part: keep
  a list `batchId` to part.
- One material for the whole batch. So color, metalness and roughness go in vertex attributes, as
  `surface.js` does.

## 2. Measured on one machine

A valve of 162 parts, 987,600 triangles drawn per frame with the shadow pass. Calls per frame:

| Method                                                           | WebGPU  | WebGL |
| ---------------------------------------------------------------- | ------- | ----- |
| Separate meshes                                                  | 326     | 326   |
| Instanced per shape                                              | 90      | 90    |
| `BatchedMesh`, one geometry per part                             | **326** | 3     |
| `BatchedMesh`, shared geometries in a row, `sortObjects = false` | 90      | 3     |

So on `WebGPURenderer` a batch saves no call unless equal shapes follow each other. It still saves
work on the main thread.

## 3. Traps with proof

| Trap                                    | Proof                                                                                             | Way out                                                                               |
| --------------------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Mirrored copies inside out              | Right as `Mesh`, wrong in `InstancedMesh`, `BatchedMesh` and after `applyMatrix4`, both renderers | `mirrored( geometry )`. `Assembly.part()` refuses a negative scale                    |
| Exporter drops parts                    | `GLTFExporter` returned 1 of the 16 parts of a `BatchedMesh`, no warning                          | Export separate meshes: `exportRoot()`                                                |
| Wrong copy picked after a move          | 25 of 196 picks wrong with `InstancedMesh`, 1 with `BatchedMesh`                                  | Set `boundingSphere` and `boundingBox` to null after `setMatrixAt`                    |
| Merge returns null                      | One geometry without an index, or with one attribute more                                         | Same attributes everywhere. `Assembly` adds missing indices                           |
| Decal on an instance lands nowhere      | `DecalGeometry` reads no instance and no batch matrix                                             | Give it a plain `Mesh` at that place                                                  |
| Copies vanish near the edge of the view | Bounds computed before they moved                                                                 | Null the bounds, or `frustumCulled = false`                                           |
| Slow picking on dense parts             | Every triangle is tested                                                                          | One tree per geometry with three-mesh-bvh (`computeBoundsTree`, `acceleratedRaycast`) |

## 4. Export

`A.exportRoot()` gives named nodes, one per joint, with the pivot at the joint. A round trip of the
worked hatch returned 33 of 33 parts and the same size to 0.1 mm. Custom attributes leave as
`_EDGE`, `_GP`, `_BASE`, `_SURF`. `GLTFLoader` gives them back in lower case. Delete them for a
program that does not need them. The surface is code, so it does not travel. Bake it to textures
first, with `scenario-threejs-assets`.

## 5. Where triangles go

- Count per part and sort. On the bell, 10 of 218 named parts hold 48% of 710,335 triangles: a shell
  plate with two openings, an engraved plate, two hoses, weld beads, studs.
- Threads as rings, not a helix. Nobody sees the difference under 40 pixels.
- `disc()` takes its segments from the size, for 0.4 mm of error. A 6 mm rivet does not need 48
  sides.
- Large sheets with holes cost more than several plates. The shell as one cylinder with two
  openings: 178,588 triangles. As three real sheets joined at riveted seams: 76,264, and it looks
  better.
- Several copies of a machine in view: one for the hero, one merged with no bevels for the distance.
