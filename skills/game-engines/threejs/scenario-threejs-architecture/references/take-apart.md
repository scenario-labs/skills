# Take apart a one-file demo without changing its picture

This page splits a file into modules. For a model that opens in parts on the screen, see
`mechanics.md` in `scenario-threejs-modeling`.

Order matters: each cut makes the next one provable. Do one cut, run one proof, keep the folder, go
on. Never two cuts in one proof.

`$W` is the folder of this skill, `$E` the folder of `scenario-threejs-expert`.

## 0. Name the views

Write `cameras.json` before any edit: the hero view, one close view per part that matters, one from
behind. Behind is where a lost system hides. Add the clicked states: each button is a second
picture.

## 1. Make the demo equal to itself

Run the demo against itself first. If this fails, no later proof means anything:

```bash
node "$W/scripts/same_picture.mjs" check demo/index.html demo/index.html --cameras cameras.json --at 0,3.7 --out out/self
```

The example of this skill, a mechanical theater of about 600 draw calls, differed from itself on up
to 12.7% of the pixels. Two causes, always the same two:

| Cause                          | Repair                                                                                                                 |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| `Math.random()` at build time  | One seeded generator per section, `rng(seed)` in `core/math.js`. One per section: adding a star must not move the dust |
| `angle += 0.022` in each frame | Seconds: `angle += speed * dt`. Holding the clock from outside does not stop a count of frames                         |

Then give the page a hook: `window.__TJ_APP = { ready, seek(t) }`. `seek` sets every value from `t`,
with no memory of the past. After this cut the demo equals itself: at most 1 level of 255, 0 pixels
beyond 2.

Freeze this version. It is the reference for all other steps:

```bash
node "$W/scripts/same_picture.mjs" freeze repeatable/index.html --cameras cameras.json --at 0,3.7 --out ref/start
```

## 2. The cuts

| Cut                              | Moves                                                                                              | Proof, against the frozen reference     |
| -------------------------------- | -------------------------------------------------------------------------------------------------- | --------------------------------------- |
| 1. Files and versions            | Import map and links become npm packages at the same version. Files from the web go in the project | 0 pixels                                |
| 2. Values                        | Every number a person may turn goes in `params.js`. Buttons write values, never meshes             | 0 pixels, and the same after each click |
| 3. Stage                         | Renderer, camera, controls, loop, size leave the scene code                                        | 0 pixels                                |
| 4. One system                    | The one with the fewest ties: something static with its own material                               | 0 pixels                                |
| 5. All systems                   | One per file. The loop is now a list of `update` calls                                             | 0 pixels                                |
| 6. Life cycle                    | `mount()`, `dispose()`, files by manifest, `core/` in place                                        | A few pixels, see below                 |
| 7. Files                         | Draco, KTX2, small HDR                                                                             | A budget, see below                     |
| 8. Version of three.js, renderer | Only now, and each alone                                                                           | `scenario-threejs-webgpu`               |

An old three.js version is upgraded after cut 6, never during. If the demo cannot run at its own
version anymore, upgrade first and freeze the upgraded picture.

What the example gave, 8 pictures per proof, 1280 x 720:

| After cut                       | Pixels beyond the tolerance                | Largest difference         |
| ------------------------------- | ------------------------------------------ | -------------------------- |
| 1 to 5                          | 0 of 921,600                               | 1 level                    |
| 6                               | 3                                          | 57 levels                  |
| 7, tolerance 8 levels           | 1.53% in the worst view, 0.33% in the best | On edges and in dark grain |
| Single file, against the site   | 0                                          | 1 level                    |
| React version, against the site | 0                                          | 2 levels                   |

## 3. Why a proof fails when the cut was right

| Seen                                              | Cause                                                                                                                         | Answer                                                                                                      |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| 2 or 3 pixels, large levels, after cut 6          | Files now load before the scene is built, so objects are created in another order and touching surfaces draw in another order | Accept with `--max 0.00001`, and write why                                                                  |
| Only the lettering changed                        | The npm font package holds another version of the font than the web font server                                               | Keep the exact file that the demo used                                                                      |
| A button moved by 1 pixel                         | HTML went from `fixed` to `absolute`                                                                                          | `--hide "#ui"`, and look at the button once                                                                 |
| The clicked state is wrong, the first state right | `seek` forgets a value                                                                                                        | Set all of them                                                                                             |
| The whole picture is a little darker              | The environment is missing, or it became an UltraHDR `.jpg`                                                                   | See the files below                                                                                         |
| Edges only, everywhere                            | Another renderer, or another antialiasing                                                                                     | Expected between WebGL and WebGPU. Use `--tol 8`, open the difference map, and check that no area is filled |

Read the difference map (`diff_*.png`, times 8) before any number. A thin line is an edge. A filled
area is a mistake.

## 4. Cut 7: files, without a visible change

Raw files of the example: 46 MB. Packed: 7 MB. Decide with your eyes on the close view, then set the
tolerance.

```bash
# color, in sRGB. --assign-tf, not the older --assign-oetf
magick wood.jpg -flip -resize 1024x1024! wood.png
ktx create --format R8G8B8_SRGB --assign-tf srgb --assign-primaries bt709 --encode basis-lz --clevel 3 --qlevel 200 --generate-mipmap wood.png wood.ktx2
# roughness, metal, occlusion: data
ktx create --format R8G8B8_UNORM --assign-tf linear --assign-primaries none --encode basis-lz --clevel 3 --qlevel 160 --generate-mipmap arm.png arm.ktx2
# normals: the heavier codec
ktx create --format R8G8B8_UNORM --assign-tf linear --assign-primaries none --encode uastc --uastc-quality 2 --uastc-rdo --uastc-rdo-l 1.0 --zstd 18 --generate-mipmap normal.png normal.ktx2
```

- **Flip before encoding.** `TextureLoader` flips a picture on upload; a compressed one cannot be
  flipped. Without `-flip` the grain runs upside down.
- **Both sides must be multiples of 4.** WebGL takes 512 x 493 without a word. WebGPU refuses it and
  the page is nearly empty. `core/assets.js` stops on such a file on both renderers.
- **The file knows its color space.** Do not set it again in code.
- **Environment: a small `.hdr`.** 512 x 256 is 438 KB against 1.7 MB for 1K, with the same light.
  The UltraHDR loader of r188 decodes with an approximation: surroundings about 5% darker, dark
  areas 6 to 11 levels lower.
- Models: `scenario-threejs-assets` has the full intake. In `gltf-transform resize`, choose the
  pictures with `--pattern "*nor*"`; there is no `--slots`.
- Glass stored as JPEG has lost its transparency and comes out black. Rebuild that material in code.
