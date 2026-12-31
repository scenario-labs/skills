# Defects of a GLB, and their repair

`node "$S/glb_check.mjs" model.glb --use single --height 1.8` finds the defects below. REJECT: ask
for the file again. FIX: repair before shipping. NOTE: look, then decide. Tested by planting 38
defects one by one in good files: all 38 were found.

No check sees a sixth finger, a face that is off or a back that was invented. `glb_look.mjs` shows
six sides for that.

## The file

| Code                                              | Level           | Seen in the page                                                                    | Repair                                                  |
| ------------------------------------------------- | --------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------- |
| `unreadable`, `no-scene`, `empty`, `nan`, `image` | REJECT          | Nothing, or an error far from the cause                                             | New export or download                                  |
| `extension`                                       | REJECT          | Error, or white material (old specular workflow)                                    | Convert the material, export again                      |
| `unused`                                          | FIX over 200 kB | Heavier download, more memory                                                       | `--unused`                                              |
| `lights`                                          | NOTE            | The lighting of the whole page changes when the model arrives, and the page freezes | `--lights`, unless the lamp is the subject              |
| `variants`                                        | NOTE            | One colorway shows, the others are silent                                           | `variantsOf()` in [loading.md](loading.md)              |
| `file-size`, `names`, `dead-clip`                 | FIX, NOTE, FIX  | Slow, code finds no part, clip does nothing                                         | Textures first. Name before optimizing. Remove the clip |
| `lost`, `moved` (with `--against`)                | exit 1          | A door leaves its hinge                                                             | `--hinges` before `meshopt`, or Draco                   |

## Size and place

| Code           | Level       | Seen in the page                                                   | Repair                                  |
| -------------- | ----------- | ------------------------------------------------------------------ | --------------------------------------- |
| `scale`        | FIX         | Giant, or invisible                                                | `--height 1.8`                          |
| `unit-box`     | NOTE        | Every generated thing is 1 or 2 m tall                             | `--height` with the real one            |
| `pivot`        | FIX or NOTE | Sunk to the waist, turns off center                                | `--pivot below`, or `X,Y,Z` in the box  |
| `part-pivot`   | NOTE        | A wheel flies off when turned                                      | `--part-pivot "Name:0.5,0.5,0.5"`       |
| `front`        | NOTE        | Walks sideways                                                     | `--yaw`. The shape is only a hint: look |
| `mirrored`     | NOTE        | Right as a plain mesh. Inside out once instanced, batched or baked | Apply the scale in the modeling tool    |
| `uneven-scale` | NOTE        | Skewed when turned                                                 | Apply the scale in the modeling tool    |

## The mesh

| Code                                   | Level                     | Seen in the page                              | Repair                                       |
| -------------------------------------- | ------------------------- | --------------------------------------------- | -------------------------------------------- |
| `doubled`                              | FIX over 0.1%             | Flicker, twice the cost                       | `--doubles`                                  |
| `layers`                               | FIX                       | Shimmer that moves with the camera            | Remove the inner skin                        |
| `winding`, `inside-out`                | FIX                       | Holes, or dark patches                        | Recalculate normals in the modeling tool     |
| `hidden`                               | FIX over 25%              | Nothing: a third of the triangles go unseen   | `--hidden`, on things that never open        |
| `crumbs`, `floating`                   | NOTE                      | Specks around the object                      | `--crumbs` for debris. Not bolts and rivets  |
| `shells`, `non-manifold`, `degenerate` | NOTE                      | A collapse that stalls, black spots in a bake | Bake, see the seam rule                      |
| `unwelded`                             | FIX                       | Facets, three times the vertices              | `gltf-transform weld`                        |
| `normals`, `uv`                        | NOTE, FIX                 | Flat shading, one color all over              | `--normals`. New UVs need a bake             |
| `uv-seams`                             | NOTE                      | Texture in shards after `simplify`            | Under 5% reduce, over 20% bake               |
| `triangles`, `density`, `draws`        | FIX, FIX under 2 px, NOTE | Slow, shimmering                              | Reduce, join what moves together             |
| `influences`                           | FIX                       | Elbow that tears                              | Four bones per vertex, weights that sum to 1 |
| `mode`                                 | NOTE                      | Lines or points, no light on them             | Decide if they are wanted                    |

## Materials and textures

| Code                     | Level         | Seen in the page                            | Repair                                              |
| ------------------------ | ------------- | ------------------------------------------- | --------------------------------------------------- |
| `metal-default`          | FIX           | Almost black without an environment         | `--metal`                                           |
| `emissive-copy`          | FIX           | The whole thing glows, washed out           | `--glow`                                            |
| `alpha`                  | FIX           | Leaves or hair sorted wrong, slow           | `--alpha`: opaque, or cut-out                       |
| `double-sided`           | FIX if closed | Twice the shading                           | `--single-sided`                                    |
| `transmission`           | FIX           | Scene drawn twice, a freeze when it arrives | `--glass`, except for a hero in view from the start |
| `flat-texture`           | FIX           | 21 MiB to store one number                  | `--flat`                                            |
| `normal-map`             | FIX           | Shading like crumpled foil                  | Remove, or bake a real one                          |
| `same-texture`           | FIX           | Memory twice                                | `gltf-transform dedup`                              |
| `texture-size`, `texels` | FIX, NOTE     | Memory, or blur up close                    | `--resize` by role                                  |
| `not-multiple-4`         | FIX           | KTX2 fails, or stays uncompressed           | `--resize` rounds the sides                         |

## What generated models have most often

Seen in the nine generated files used to write this skill, from several models:

1. Size of 1 or 2 m, origin in the middle, front on any axis.
2. 180,000 to 1,400,000 triangles where 8,000 to 60,000 do.
3. A quarter to a third of the triangles inside, where nobody looks.
4. Hundreds of loose shells on machines and vehicles.
5. Maps of 4096, several of them holding one value.
6. Double-sided materials on closed bodies.
7. Relief in the normal map that is only grain.
8. Named parts that all turn around the center of the scene.

Hand-made files are not cleaner. One well-known sample car carries every triangle twice.
