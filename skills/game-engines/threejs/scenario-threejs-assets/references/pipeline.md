# From the request to the delivery, command by command

`$S` is the `scripts` folder of this skill, `$G` is `gltf-transform` (`@gltf-transform/cli` 4.5 or
later). Every script writes a new file and refuses to replace one.

## Install

```bash
npm i -D @gltf-transform/cli @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer draco3dgltf sharp playwright three gltf-validator
export GLB_MODULES="$PWD"      # the folder that holds node_modules, when it is not above the scripts
```

- `glb_look.mjs` and `glb_fix.mjs --hidden` open Chrome through Playwright. The others need Node
  only.
- KTX2 needs the `ktx` program: KTX-Software 4.3 or later, from the Khronos release page. Without
  it, take the WebP route and accept four times the memory.
- The bake needs Blender 5.x: `blender -b -P "$S/glb_bake.py" -- in.glb out.glb`.

## 0. Ask for the right thing

A repair costs more than a line in the request.

| Ask for                                                             | Because                                                                |
| ------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| One object, whole, wide margin, plain light gray background         | A cropped or busy picture becomes geometry                             |
| Nothing under it, nothing holding it: no stand, floor, slab, shadow | They come back as triangles glued to the feet                          |
| Very soft even light, no hard highlight, no cast shadow             | Shadows are baked into the color map and fight the scene's light       |
| Limbs, straps and handles well apart                                | Close parts fuse                                                       |
| A second view from the opposite corner, made from the first image   | The back is invented otherwise                                         |
| Doors, drawers, lids closed                                         | They cannot be cut out later. Ask for separate parts if they must open |
| Wheels, rotors, poles, glass: leave out, model in code              | Cleaner, lighter, and they turn around the right point                 |

The generation itself is in SKILL.md, step 2. Ask the model for its most detailed geometry, no
remesh, physical maps, light removed from the color when the schema has such a field. Reduction is
yours: you know the budget.

### From a library

Take common materials, skies and background plants from a CC0 library, Poly Haven or ambientCG for
example: no credit is due, and the texture already tiles. Any other source: read the license on the
page of the asset itself, before the download, and write it in the manifest the same day. CC BY
needs a visible credit line. A license with NC rules out a commercial site.

### From a client's file

Ask first for a GLB export from the tool it was made in. Without one, convert it here:

```bash
blender -b --factory-startup -P "$S/glb_from.py" -- client.fbx raw.glb     # .fbx .obj .blend .usd .usda .usdc .usdz .stl .ply
```

It prints the size, the parts, the clips and each picture it did not find (exit 1). What each format
loses:

| Format                 | Look at                                                                                                                  |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| FBX                    | Pictures are often left out: ask for the texture folder, put it beside the file. Extra clips can appear, see `dead-clip` |
| OBJ                    | No hierarchy, no clips, often no pictures. Metal and roughness are guesses: set them again                               |
| STL, PLY               | Shape alone, no UVs, no real unit in the file                                                                            |
| `.blend`               | Modifiers are applied, except when shape keys are present. What is hidden from render stays out                          |
| STEP, IGES, native CAD | Surfaces, not triangles: Blender does not read them. Ask for a GLB, OBJ or STL from the CAD tool, with its tolerance     |

A height a hundred or a thousand times too large is a unit mistake, not a design: `--height` in step
2 corrects it. A model on its back is an axis mistake: export again with Y up, or turn it in Blender
and apply the rotation. `glb_fix.mjs` rotates around Y only.

## 1. Look, then check

```bash
node "$S/glb_look.mjs" raw.glb --out 1_raw.png            # six sides, above and below included. Open it
node "$S/glb_look.mjs" raw.glb --out 1_flat.png --flat    # color alone: shadows that stay are painted in
node "$S/glb_check.mjs" raw.glb --use single --height 1.45
```

Write down three things no file knows: the real height, which side is the front, whether a thing
opens. When two models were generated, choose here, from the pictures. No check sees that one is
prettier.

## 2. Repair

```bash
node "$S/glb_fix.mjs" raw.glb 1_fixed.glb --safe --height 1.45 --pivot below --name horse
```

`--safe` groups the seven repairs that need no visual check. Then, one at a time, with a look after
each:

- `--single-sided` when `double-sided` stands under FIX in the check of `1_fixed.glb`: the mesh is
  closed. It acts on every material, so leaves, cloth and paper lose their back. Look from behind
  and from below.
- `--hidden` when the thing never opens and is seen from outside. A generated mech lost 56,686 of
  181,196 triangles, and no pixel changed in six views.
- `--crumbs` for debris only. On the same mech the "crumbs" were its bolts and rivets.
- `--part-pivot "Left front wheel:0.5,0.5,0.5"` for each part that code rotates, then
  `glb_look.mjs --turn "Left front wheel:x:40"`. Generated files often leave every part's origin at
  the center of the scene, and the wheel flies off.

Keep `1_fixed.glb`. Everything below starts from it, never from an already reduced or compressed
file.

## 3. Reduce

Read `UV seams` and `open edges` in the report of the **repaired source**. Reduction raises the
share of seams, so a second reading misleads: 4% became 17% on the horse at 60,000 triangles.

| Seams                           | Do                                                                        | Seen here                                                      |
| ------------------------------- | ------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Under 5%                        | `glb_reduce.mjs`: edge collapse that keeps the UVs and weighs the normals | Horse, 1,436,864 to 60,000: the relief holds in the close view |
| 5 to 20%                        | Try the same, look at the texture up close, else bake                     |                                                                |
| Over 20%, or it stalls (exit 1) | `glb_bake.py`: new light mesh, new UVs, old look baked in                 | Robot, 40% seams, 53,076 to 8,000, in 4 s                      |

```bash
node "$S/glb_reduce.mjs" 1_fixed.glb 2_reduced.glb --tris 60000
node "$S/glb_look.mjs" 1_fixed.glb 2_reduced.glb --out 2_close.png --fill 0.3 --at 0.5,0.9,0.8     # the closest view a visitor gets
```

**Weigh the normals.** A collapse that looks at positions alone puts steps in the shading of smooth
parts. `--normals 0.2`, the default, gave 33.7 dB against 31.4 without at 100,000 triangles, and the
steps on the saddle disappeared. More weight (0.5, then 1) was worse again.

**A bake is not always better.** On the horse, with its few seams, it lost to the collapse: 25.4 dB
against 29.0 at 40,000. It also left black gaps between the locks of the mane. It joins everything:
bake each moving part alone. It ignores opacity and emission. Not for a skinned character.

**A voxel shell first** (`--voxel 0.003`) only when open edges are under 1%: open sheets become
double walls and fall apart. On a closed mech it gave a clean 15,000 triangles in 45 s, good at a
distance. Up close the antenna broke into dashes and the panel lines blurred.

**Do not turn the number into a rule.** Decibels rank two versions of one model. A baked tier at
22.7 dB looked worse than a collapsed one at 22.2.

## 4. Names and pivots

Code finds parts by name and turns them around their origin. Both are lost without a message.

| Command                                | Names                                                                      | Pivots                                      |
| -------------------------------------- | -------------------------------------------------------------------------- | ------------------------------------------- |
| `$G optimize` with its defaults        | Joined, flattened: 206 nodes became 8                                      | Lost                                        |
| `$G join`, `instance`                  | Lost for the parts they merge                                              | Lost                                        |
| `$G flatten`                           | A parent without a mesh is lost                                            | Its pivot goes too: a door leaves its hinge |
| `$G palette`                           | Kept. Material names are lost                                              | Kept                                        |
| `$G prune`                             | Empty end nodes go: hand and head anchors. `--keep-leaves true` keeps them | Kept                                        |
| `$G meshopt`, `quantize`               | Kept                                                                       | **Moved**: 116 of 117 nodes, up to 2.6 m    |
| `$G draco`                             | Kept                                                                       | Kept                                        |
| `glb_fix.mjs --hinges`, then `meshopt` | Kept                                                                       | Kept                                        |

`GLTFLoader` also cleans names: spaces become underscores, dots go. Search with the cleaned name.

```bash
node "$S/glb_fix.mjs" 2_reduced.glb 3_parts.glb --hinges                     # last step before the codec
node "$S/glb_check.mjs" 5_delivery.glb --against 3_parts.glb                 # exit 1 when a name or a pivot moved
```

A static model in one piece needs none of this: `optimize` with
`--texture-compress webp --texture-size 2048` is fine, once.

## 5. Textures, then the codec

Sizes and formats: [textures-and-budgets.md](textures-and-budgets.md). Resize first, because a KTX2
texture cannot be resized.

```bash
node "$S/glb_fix.mjs" 3_parts.glb 4_role.glb --resize color:2048,normal:1024,orm:1024

# KTX2 route
$G uastc   4_role.glb a.glb --slots "baseColorTexture" --level 2 --rdo --rdo-lambda 2 --zstd 18
$G uastc   a.glb      b.glb --slots "normalTexture" --level 2 --rdo --rdo-lambda 0.5 --zstd 18
$G etc1s   b.glb      c.glb --slots "{occlusionTexture,metallicRoughnessTexture}" --quality 255 --compression 4
$G meshopt c.glb      5_delivery.glb

# WebP route
$G webp    4_role.glb d.glb --slots "normalTexture" --lossless true
$G webp    d.glb      e.glb --slots "{baseColorTexture,occlusionTexture,metallicRoughnessTexture}" --quality 88
$G meshopt e.glb      5_delivery_webp.glb
```

Codec: meshopt for anything skinned, animated, with morph targets, or behind brotli. Draco for one
dense static mesh on a host that does not compress `.glb`. Never use Draco on a file already
quantized: a face with morph targets vanished. Run `$G dequantize` first.

## 6. Light tier

```bash
node "$S/glb_low.mjs" 1_fixed.glb light.glb                                  # 15,000 triangles, 512 px color, one material
```

| Tier made for the horse           | Size       | Up close                         |
| --------------------------------- | ---------- | -------------------------------- |
| Baked, 8,000 triangles, 384 px    | 188 kB     | Faceted, blurred: the swap shows |
| The same with a normal map of 512 | 360 kB     | Same facets                      |
| Collapsed, 8,000, 512 px          | 191 kB     | Polygonal mane                   |
| **Collapsed, 15,000, 512 px**     | **247 kB** | Reads as the finished model      |
| Collapsed, 20,000, 512 px         | 285 kB     | No visible gain                  |

Triangles count more than texture here, and a normal map does not hide an outline. For a subject
that stays small on screen: `--tris 8000 --tex 256`.

With few seams, the tier keeps the UVs of the full model. Its geometry then serves the distant
copies with the full maps, and no third file is needed.

**Swap by distance, on `WebGPURenderer`.** `LOD` of r188 has a crossfade of its own. The third
argument of `addLevel` is the band before the distance, as a share of it:

```js
import { lodDither } from 'three/tsl';

export function byDistance( near, far, meters, band = 0.2 ) {

	const lod = new THREE.LOD(); lod.transition = true; lod.addLevel( near ); lod.addLevel( far, meters, band );
	lod.traverse( ( o ) => { if ( o.isMesh ) for ( const m of [ o.material ].flat() ) m.maskNode = lodDither(); } );
	return lod;

}
```

`WebGLRenderer` does not read the mask: with `transition` on, it draws both levels in the band.
Leave it off there, and give each level a `hysteresis` of 0.1 so that it does not flicker at the
limit.

## 7. Prove the delivery

```bash
node "$S/glb_check.mjs" 5_delivery.glb light.glb --height 1.45               # nothing left to fix, or say why
node "$S/glb_look.mjs" 1_fixed.glb 5_delivery.glb --out 7_last.png           # against the source, not the previous step
node -e "require('gltf-validator').validateBytes(new Uint8Array(require('fs').readFileSync('5_delivery.glb'))).then((r) => console.log(r.issues.numErrors, 'errors'))"
mv 5_delivery.glb "public/models/horse.$(shasum -a 256 5_delivery.glb | cut -c1-8).glb"
node "$S/assets_manifest.mjs" public --out public/assets.json                # exit 0: every origin is filled
```

Hashed names let the browser keep a file for a year. The manifest gives the loader its sizes and the
project its licenses.

## Worked example: a carved carousel horse

Two views generated, two 3D models made from them, one chosen by eye. The page: a turning carousel
with 21 horses, generated panorama, everything else in code.

|                                                                      | As generated     | As delivered                                           |
| -------------------------------------------------------------------- | ---------------- | ------------------------------------------------------ |
| Download, horse                                                      | 74.2 MB          | 0.25 MB first, then 6.9 MB with KTX2, or 3.9 with WebP |
| Triangles                                                            | 1,436,864        | 15,000, then 60,000                                    |
| Maps                                                                 | 4096, 4096, 2048 | 2048 color, 1024 normal, 1024 ORM                      |
| Texture memory, horse                                                | 192 MB           | 7 MB with KTX2, 32 with WebP                           |
| Texture memory, whole page                                           | 281 MB           | 135 MB with KTX2, 160 with WebP                        |
| Before the first picture                                             | 75 MB            | 0.85 MB                                                |
| First picture, fast link, median of five, alternating                | 1.7 s            | 0.4 s, full model at 0.8 s                             |
| First picture, 12 Mbit/s, processor slowed by a factor of 4, one run | 55 s             | 1.8 s, full model at 7 s                               |

Side by side at the closest view, head and mane, no loss was visible.

What stays: the generated relief has a fine dotted grain on the muzzle and the mane. Reduction
cannot remove what is painted in the maps. Only another generation can.
