---
name: scenario-threejs-assets
description: Use when a three.js or React Three Fiber page needs 3D models, textures or skies, or loads them badly. Covers what to generate, code or take from a library; a prop, statue, vehicle or creature generated from a picture for the web; a client's FBX, OBJ, USDZ or .blend to turn into a GLB; checking, repairing and shrinking a GLB or glTF; gltf-transform, simplify, decimate, remesh, bake, UV seams, Draco, meshopt, KTX2, Basis, WebP, texture size, color space; GLTFLoader, KTX2Loader, preload, progress bar, low version first, LOD swap, retry, offline, dispose; asset licenses. Also for symptoms such as "the GLB is 80 MB", "the model is too heavy", a freeze when a model appears, a model that is black, white, glowing, huge, tiny, sunk in the floor or facing the wrong way, a texture torn into shards after simplify, a wheel or door that flies off when turned, getObjectByName that returns undefined, a progress bar stuck at 0, pink squares on a texture, memory that grows at each visit.
license: MIT
---

# Three.js Assets

A beginner loads the file they received. An expert treats it as a source: looks at it from six
sides, repairs it, derives one lightweight and one full version, and prepares each before anyone
sees it. The file is half of the work. The other half is the first frame that shows it.

**Load `scenario-threejs-expert` first** (toolkit, method, traps). If a sibling skill named here is
missing from your available skills, load it with `skill_get` (Scenario MCP) or ask the user to
install it (https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas
and flag the gap. The `scenario-threejs-*` skills are installed locally: `skill_get` cannot fetch
them.

## Decide first

| Question                                    | Default                                                             |
| ------------------------------------------- | ------------------------------------------------------------------- |
| How close does the camera come?             | Assume the closest the controls allow. It sets triangles and texels |
| Real height, front, pivot?                  | Decide from what the thing is, and write it down. No file knows     |
| Which parts does code move?                 | None. Else name them, and model wheels, rotors and poles in code    |
| Does it open?                               | No. If yes, never remove hidden triangles                           |
| One model, or several arriving during play? | One: WebP. Several: KTX2                                            |
| Who approves paid generation?               | The user, once, for a stated number of runs                         |
| Where does it ship?                         | Unknown host: assume no compression of `.glb`, and test it          |

### Generate, code, or library?

| Use       | For                                                                                         | Because                                                  |
| --------- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| Generated | Creatures, statues, carved or worn props, vehicles with character, one-off heroes           | Organic form and painted wear cost days in code          |
| Code      | Buildings, roads, terrain, water, glass, cables, wheels, rails, repeated or resizable parts | Exact, light, and it opens, repeats and bends            |
| Library   | Common ground, wood and stone textures, HDR skies, a tree among trees                       | Free, clean and already tileable. Record the license     |
| Both      | A generated body on coded moving parts                                                      | Parts turn around the right point, and no mesh is cut up |

Two things decide a doubtful case. If a visitor would notice a wrong proportion, generate or model
from a reference. If the same thing appears a hundred times, code it or reduce one model hard.

## Workflow

Each step writes a new file. Keep `1_fixed.glb`: every version comes from it. `$S` is the `scripts`
folder of this skill. All commands, with the install:
[references/pipeline.md](references/pipeline.md).

**1. Get a reference picture.** One object, whole, plain background, flat light, nothing under or
behind it, moving parts left out. Then a second view from the opposite corner, made from the first
image, so that the back is not invented. A photo from the user works too, once cleaned:
`upload_asset`. _Gate:_ both pictures show the same object. Limbs and straps are apart.

The file comes from a client? Go to step 3. If it is not a GLB, convert it with `glb_from.py` first:
pipeline.md, "From a client's file".

**2. Generate.** Read `scenario-3d`, then through Scenario MCP:

1.  `recommend` for the capability, quality first. `search` the public models, newest first. The
    catalog changes, so choose from both lists, not from memory.
2.  `model_schema_get`: exact fields. Ask for full geometry, physical maps, light removed from the
    color, no remesh.
3.  `model_run` with `dry_run`, tell the user the price, then run. `jobs_wait` until nothing is
    pending.
4.  For a hero, run two models on the same picture and choose by eye.

Stop on `no_match` and say so. When nobody can approve a paid run, prepare the prompt and the dry
run, put a coded stand-in of the same size in the scene, and flag it. _Gate:_ `glb_look.mjs` sheet
opened, back and underside included. Reject wrong anatomy here: no later step repairs it.

**3. Check and repair.**

```bash
node "$S/glb_check.mjs" raw.glb --use single --height 1.45        # 0 PASS, 1 FIX, 2 REJECT
node "$S/glb_fix.mjs" raw.glb 1_fixed.glb --safe --height 1.45 --pivot below --name horse
```

Then the repairs that need an eye: `--single-sided` (closed shapes only: a leaf or a cloth loses its
back), `--hidden`, `--crumbs`, `--yaw`, `--part-pivot`, `--lights`. Every code with its symptom:
[references/defects.md](references/defects.md). _Gate:_ no REJECT left. What remains under FIX is
triangles, textures or bytes.

**4. Reduce, by the seam rule.** Read `UV seams` on the repaired source.

| Seams                  | Do                                                                             |
| ---------------------- | ------------------------------------------------------------------------------ |
| Under 5%               | `glb_reduce.mjs --tris N`. It keeps the UVs and takes the normals into account |
| 5 to 20%               | Try it, look closely, else bake                                                |
| Over 20%, or it stalls | `glb_bake.py` in headless Blender: new mesh, new UVs, old look baked in        |

A voxel shell before the bake only when open edges are under 1%. _Gate:_ source and result side by
side at the closest view a visitor gets, not at the hero view.

**5. Keep names and pivots.** `optimize`, `join` and `flatten` lose names. `meshopt` and `quantize`
keep them and silently move pivots. Run `--hinges` after all other edits, then `meshopt`. _Gate:_
`glb_check.mjs AFTER.glb --against BEFORE.glb` exits 0. Each moving part turned by 40 degrees with
`glb_look.mjs --turn`.

**6. Textures by role, then the codec.**

| Role                            | Side | With KTX2                            | Without       |
| ------------------------------- | ---- | ------------------------------------ | ------------- |
| Color (sRGB)                    | 2048 | UASTC, or ETC1S 255 on busy surfaces | WebP 88       |
| Normal                          | 1024 | UASTC                                | Lossless WebP |
| Occlusion, roughness, metalness | 1024 | ETC1S 255                            | WebP 88       |
| One value everywhere            |      | A number                             | A number      |

Memory and quality of each:
[references/textures-and-budgets.md](references/textures-and-budgets.md). _Gate:_ pale, black and
lettered areas looked at 1:1.

**7. Make the lightweight ("light") tier.** `glb_low.mjs 1_fixed.glb light.glb`: 15,000 triangles, a
512 px color map, one material, about 250 kB. Smaller on screen: 8,000 and 256. _Gate:_ alone on the
page, it already passes for the model.

**8. Load.** Copy `asset_loader.js` and `crossfade.js`, and follow
[references/loading.md](references/loading.md):

1.  Light tier, `compileAsync`, first picture.
2.  Full model at low priority, then `prepare()`: shaders, textures one per frame, one hidden draw.
3.  A dither crossfade of half a second, then `release()` of the light tier.

React Three Fiber: the same three steps, as one component, in the same file. _Gate:_ no frame above
50 ms at the swap. Cut the network, answer 404 and 503, block the decoder: the light tier stays and
a retry is offered.

**9. Record where everything comes from.** `assets_manifest.mjs public --out public/assets.json`
lists each file with its bytes and hash. Fill in the source, author and license of outside files,
and the model, prompt, date and terms of generated ones. _Gate:_ exit 0. It refuses an empty origin,
a CC BY file without its credit line, and a file that has changed since its license was noted.

## Numbers

**M**: measured here on an M5 Max. **S**: published source, dated. **W**: working value.

| What                                    | Value                                                               |         |
| --------------------------------------- | ------------------------------------------------------------------- | ------- |
| One product                             | 3 MB, 150,000 triangles on phones, 250,000 on desktop, maps of 2048 | S, 2020 |
| One of many                             | 1 MB, 40,000 triangles, maps of 1024                                | S, 2020 |
| Generated hero, camera at 1.5 m         | 60,000 triangles, no visible loss from 1.4 million                  | M       |
| Generated static robot, baked           | 8,000 triangles, from 53,076                                        | M       |
| Light tier                              | 250 kB filling the screen, 60 to 190 kB when small                  | M       |
| Map of 2048 in memory                   | 21 MiB as PNG, JPEG or WebP. 5.3 as UASTC                           | M       |
| Upload of a 2048 color map              | About 30 ms as an image, under 1 ms as KTX2                         | M       |
| Pixels per triangle at the closest view | 4 to 50                                                             | W       |

One horse, from the generated file to the page: 74 MB became 0.25 MB, then 6.9. 1,436,864 triangles
became 15,000, then 60,000. Its textures went from 192 MB to 7. First picture on a fast link: 1.7 s
before, 0.4 s after (medians of five). Budgets of the whole page: `scenario-threejs-performance`.

## What goes wrong

Silent failures first.

| Symptom                                     | Cause                                                                    | Fix                                                   |
| ------------------------------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------- |
| White model, no error thrown                | The KTX2 decoder did not load. `GLTFLoader` goes on without textures     | `asset_loader.js` checks every texture and asks again |
| Wheel or door flies off when turned         | Pivot moved by `meshopt`, or never right in the file                     | `--part-pivot`, then `--hinges`                       |
| Face or body gone after compression         | A quantized file with morph targets was quantized again                  | `gltf-transform dequantize` first                     |
| `getObjectByName` returns `undefined`       | Joined by `optimize`, or the name was cleaned: spaces become `_`         | Explicit steps. Search the cleaned name               |
| Model kept in memory after `scene.remove()` | Nothing was disposed. `dispose()` also leaves decoded pictures in memory | `release()`, then load and free five times            |
| 107 MB of textures for nothing              | `scene.environment = panorama` keeps its source                          | Convert by hand, dispose: loading.md                  |
| Same picture uploaded eight times           | Eight `TextureLoader` calls, or eight clones on `WebGPURenderer`         | Load once, then share it: loading.md                  |
| Retry never works for a missing file        | The host answers 200 with its own page                                   | Look at the content type                              |
| Freeze when the model appears               | sRGB upload, shaders, geometry in one frame. Or a light in the file      | KTX2 for color, `prepare()`, `--lights`               |
| Another colorway never shows                | `GLTFLoader` applies the first variant only                              | `variantsOf()` in loading.md                          |
| Label upside down on a replaced texture     | `flipY` of a `TextureLoader` map on a GLB                                | `flipY = false`                                       |
| Blank frame while a model is made ready     | A warm-up draw made after the page's picture                             | Draw it just before: `prepare()` does                 |
| Visible jump at the swap                    | Two sources, two scales or two sets of materials                         | Both tiers from `1_fixed.glb`, crossfade              |
| Texture in shards                           | Collapsed across UV seams                                                | Bake                                                  |
| Stepped shading on smooth parts             | Collapse that ignores normals                                            | `glb_reduce.mjs`, `--normals 0.2`                     |
| Green or pink squares                       | ETC1S on a pale surface                                                  | UASTC                                                 |
| Black model                                 | Metal 1, no map, no environment                                          | `--metal`, `scene.environment`                        |
| Whole model glows                           | Color map copied into emissive                                           | `--glow`                                              |
| Sunk to the waist, giant, facing sideways   | Pivot, unit, axis                                                        | `--pivot below`, `--height`, `--yaw`                  |

A decibel figure ranks two versions of one model. It never says that one is good: here a tier with
the better figure looked clearly worse.

## Generated assets

A generated file is a draft, however good it looks. Say what was checked: size, sides seen,
triangles, maps, pivots, closest view. Do not promise more than that.

What it needs before it ships, in order: real height, pivot and front. Doubled and hidden triangles,
flat and copied maps, double sides. Then reduction, parts and names, textures by role, codec, a
second check, and the light tier.

What no script repairs: wrong anatomy, lettering, a back that was invented, light painted into the
color, grain in the relief. Generate again, with a better picture.

| Need                                                 | Skill                  |
| ---------------------------------------------------- | ---------------------- |
| Model choice, multi-view, rigging                    | `scenario-3d`          |
| Tileable materials, retexturing a mesh               | `scenario-textures`    |
| Panorama for sky, ground and light                   | `scenario-skyboxes`    |
| A family of props or characters that belong together | `scenario-consistency` |

## Hand over

- Materials and light on the model: `scenario-threejs-look`. Shapes made in code:
  `scenario-threejs-modeling`.
- Skeletons, clips, reducing meshes that must bend: `scenario-threejs-characters`.
- Draw calls, instancing, whole-page budgets, loading screen warm-up, other hidden memory:
  `scenario-threejs-performance`.
- Sources and licenses of this skill: [references/sources.md](references/sources.md).
- Scripts, on the command line: [glb_look.mjs](scripts/glb_look.mjs),
  [glb_check.mjs](scripts/glb_check.mjs), [glb_fix.mjs](scripts/glb_fix.mjs),
  [glb_reduce.mjs](scripts/glb_reduce.mjs), [glb_bake.py](scripts/glb_bake.py),
  [glb_from.py](scripts/glb_from.py), [glb_low.mjs](scripts/glb_low.mjs),
  [assets_manifest.mjs](scripts/assets_manifest.mjs). In the page:
  [asset_loader.js](scripts/asset_loader.js), [crossfade.js](scripts/crossfade.js),
  [asset_sw.js](scripts/asset_sw.js) (offline copy). Used by the others:
  [glb_lib.mjs](scripts/glb_lib.mjs), [glb_page.js](scripts/glb_page.js).
