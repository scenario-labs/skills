# Textures by role, memory, budgets

Every figure carries its origin. **Measured**: for this skill, on one Apple M5 Max. **Source**:
published, with its date. **Working**: a starting point, to replace with your own reading.

## By role

| Role                                   | Color space | Largest side | KTX2                                                              | Without KTX2                                                      |
| -------------------------------------- | ----------- | ------------ | ----------------------------------------------------------------- | ----------------------------------------------------------------- |
| Color                                  | sRGB        | 2048         | UASTC on pale, lettered or clean surfaces. ETC1S 255 on busy ones | WebP 88                                                           |
| Normal                                 | Linear      | 1024         | UASTC, lambda 0.5. Never ETC1S                                    | Lossless WebP. WebP 95 turned 5% of the normals by over 5 degrees |
| Occlusion, roughness, metalness in one | Linear      | 1024         | ETC1S 255                                                         | WebP 88                                                           |
| Emissive                               | sRGB        | 512 to 1024  | As color                                                          | WebP 88                                                           |
| One value everywhere                   |             | 0            | A number in the material                                          | The same                                                          |

- `GLTFLoader` sets the color space. A texture loaded by hand needs
  `colorSpace = THREE.SRGBColorSpace` for color and emissive, and nothing for the others.
- **A map replaced by hand on a GLB needs `flipY = false`**, set before its first use. `GLTFLoader`
  works that way, `TextureLoader` does not: the label comes out upside down. Do not turn the picture
  or the UVs, or the KTX2 version will be wrong.
- Sides are multiples of 4, or block compression refuses the file.
- A generated normal map is mostly grain. At 1024 the horse looked the same as at 4096. Lossless at
  2048 it weighed 6.5 MB alone.
- ETC1S shows as green and pink squares on off-white and black. Look at 1:1 on those areas, not at
  the whole picture.
- A 4096 map is for one product filling the screen, never by default.

## One 2048 map (measured, on a robot's maps)

| Format         | Color, download | Error, color | Normal, download     | On the GPU, with mips |
| -------------- | --------------- | ------------ | -------------------- | --------------------- |
| PNG            | 8.2 MB          | none         | 1.9 MB               | 21.3 MiB              |
| WebP lossless  | 4.6 MB          | none         | 1.6 MB               | 21.3                  |
| WebP 80        | 0.54 MB         | 36 dB        | 0.21 MB, too damaged | 21.3                  |
| AVIF 60        | 0.45 MB         | 37 dB        | 0.27 MB              | 21.3                  |
| KTX2 ETC1S 255 | 0.93 MB         | 32 dB        | 0.29 MB, too damaged | 2.7 or 5.3            |
| KTX2 UASTC     | 4.0 MB          | 41 dB        | 1.5 MB               | 5.3                   |

Memory is width x height x bytes per pixel x 1.33, whatever the download: a JPEG of 200 kB at 4096
still takes 85 MiB. The device picks the KTX2 target: 4 or 8 bits per pixel.

**The freeze is specific to sRGB images.** Upload of a 2048 color map: about 30 ms as PNG, JPEG,
WebP or AVIF, under 1 ms as KTX2. The same picture sent as linear data: about 4 ms. So convert color
maps to KTX2 first. Measured with `WebGLRenderer` on a Mac only.

## KTX2 or WebP?

| Page                                             | Take                             | Because                                             |
| ------------------------------------------------ | -------------------------------- | --------------------------------------------------- |
| One object, seen after a loader                  | WebP color, lossless WebP normal | Half the download: 3.9 MB against 6.9 for the horse |
| Several models, arriving while the visitor moves | KTX2                             | A quarter of the memory, no upload freeze           |
| More than six maps of 2048 on a phone            | KTX2                             | 128 MB of texture is already the budget there       |
| No `ktx` program in the build                    | WebP, smaller sides              | Say the memory cost                                 |

Decoders, brotli, first use only: Basis 218 kB, Draco 59, meshopt 7.

## Budgets of one asset

The page as a whole (draws, all textures, frame) belongs to `scenario-threejs-performance`.

| Asset                            | Triangles      | Largest map     | File          | Origin                                                 |
| -------------------------------- | -------------- | --------------- | ------------- | ------------------------------------------------------ |
| One product, phone               | 150,000        | 2048            | 3 MB          | Source: Khronos 3D Commerce, 2020                      |
| One product, desktop             | 250,000        | 2048            | 3 MB          | Same                                                   |
| One of many in a room            | 40,000         | 1024            | 1 MB          | Same                                                   |
| Banner                           | 30,000         | 512             | 500 kB        | Same: its table. Its text says twice that              |
| Generated prop                   | 6,000          | 1024            |               | Source: a vendor of cleanup tools, 2026, no test given |
| Generated hero prop              | 12,000         | 2048            |               | Same                                                   |
| Generated robot, static, baked   | 8,000          | 1024            | 1.8 MB        | Measured: nearly the same picture as 53,076            |
| Generated horse, camera at 1.5 m | 60,000         | 2048            | 3.9 to 6.9 MB | Measured: no visible loss from 1,436,864               |
| Light tier, fills the screen     | 15,000         | 512, color only | 250 kB        | Measured                                               |
| Light tier, small on screen      | 3,500 to 8,000 | 256             | 60 to 190 kB  | Measured on six models                                 |
| Draws for one asset              |                |                 |               | Working: 20 alone, 5 among many                        |

No published triangle budget for a web scene comes with a test. Take the closest view:
`glb_check.mjs` prints pixels per triangle for a model 1,000 pixels across. Under four, triangles
are wasted. Above fifty, facets show.

**Texels.** One texel per screen pixel at the closest view is enough. The report prints that too.
Under 0.5 is blurry up close, over 4 is wasted.

## Order of the savings

1. Drop maps that hold one value, and the emissive copy of the color map.
2. Halve the normal and ORM maps. The eye reads color first.
3. Triangles, to the budget of the closest view.
4. KTX2 when memory or freezes are the limit, WebP when download size is.
5. The mesh codec last. It changes little when textures are most of the file.
