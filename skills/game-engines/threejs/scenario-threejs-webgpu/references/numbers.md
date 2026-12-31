# Numbers behind the renderer decision

Measured with three.js 0.188.0 in Chrome on one Apple desktop, WebGPU with real GPU, fallback on
ANGLE Metal. The machine was shared: read differences under 30% as equal. Phones, Windows, Firefox
and Safari were not measured.

## Same scene, three ways to run it

ms per frame unless noted. "Fallback" is `WebGPURenderer` on its WebGL 2 backend.

| Scene                                        | WebGLRenderer            | WebGPURenderer, WebGPU | Fallback   |
| -------------------------------------------- | ------------------------ | ---------------------- | ---------- |
| 4,000 separate meshes, processor time        | 3.5                      | 8.5                    | 9.7        |
| The same in a `BundleGroup`                  | not available            | 0.7                    | 9.5        |
| The same as `InstancedMesh`                  | 0.1 to 0.2               | 0.1 to 0.2             | 0.1 to 0.2 |
| The same as `BatchedMesh`                    | 0.8 to 0.9               | 0.8 to 0.9             | 0.8 to 0.9 |
| First frame of the 4,000 meshes              | 25                       | 158                    | 111        |
| 30,000 particles, own motion                 | 1.5 to 2.1 in JavaScript | 0.6                    | 1.4        |
| 300,000 particles, own motion                | 11 to 11.5 in JavaScript | 1.0                    | 3.1        |
| 1,000,000 particles, own motion              | 32 to 35 in JavaScript   | 2.1                    | 4.7        |
| three.js and addons on the wire, not bundled | 2.1 to 2.2 MB            | 3.9 MB                 | 3.9 MB     |

Read it this way: `WebGPURenderer` is slower for many separate objects, equal once they are
instanced, and far ahead when the processor was moving the data.

## Materials

| 1,000 objects with their own color                   | First frame |
| ---------------------------------------------------- | ----------- |
| 1,000 node materials, each with its own graph        | 1,040 ms    |
| One material, `uniform( ... ).onObjectUpdate( ... )` | 56 ms       |
| `NodeMaterialInstance` of one material               | 55 ms       |

## Two full pages

| Page, 1920 x 1080                                        | WebGPU                  | Fallback        |
| -------------------------------------------------------- | ----------------------- | --------------- |
| Lit coast at dusk with a flock: sustained, two runs      | 2.1, 5.4                | 3.8, 2.7        |
| Birds                                                    | 200,000, neighbors read | 45,000, seats   |
| GPU time                                                 | 2.5 to 3.5              | not measured    |
| Draw calls, triangles                                    | 82, 4.4 million         | 82, 1.9 million |
| Curtain of 5,439 points, 21 kernels per frame: sustained | 0.7, 0.8                | 11.5, 2.2       |

## Backends against each other

| Picture                                     | Pixels that differ                           |
| ------------------------------------------- | -------------------------------------------- |
| 300,000 particles after 120 steps           | 0.08%                                        |
| Whole ported page, both against the old one | 0.8% and 0.3% above 8 levels, no filled area |

## Indirect draws, not measured here

Toji, who works on WebGPU in Chrome, reports that Chrome on Direct3D 12 checks each indirect buffer
with a hidden compute pass. With 412 draws it took about 3 ms with one buffer each, and about 10
microseconds with all arguments in one buffer. Metal does not show it. In r188 use one attribute and
`geometry.setIndirect( attribute, byteOffset )`.
