# Generated assets: what lands in Unreal 5.9 and what to fix, in order

Intake guide for files that come out of a generator rather than a DCC artist: meshes and textures
downloaded with Scenario MCP, or output of any other image, 3D, sky or audio model. These files
carry no studio conventions: no `UCX_` collision, no sidecar, names like `crate.glb` or
`image_0.png`, meters and Y-up for glTF, packed maps that look like color. Lines marked "5.9.0" or
"5.8.3" were imported on that version with small synthetic files, in a commandlet and in an editor
without a window. Without a mark, both gave the same result. When something else did the import for
you, start at step 2 on what it created.

## The order

1. **Pick the channel.** On 5.9 the MCP tool `StaticMeshToolset.ImportFile` takes FBX, OBJ and GLB,
   and there are import tools for skinned FBX, images and WAV. Presets go through Python:
   `InterchangeManager.import_asset` with `ImportAssetParameters` (`is_automated`,
   `override_pipelines`), or `AssetImportTask`, in `execute_python` or a commandlet job
   (`ue_run.run_python`). A commandlet imports everything an editor imports. On 5.8 the MCP mesh
   tool refuses `.glb`.
2. **Do not replace by default.** Check the destination first (`AssetToolset.Exists`), and leave
   `bReplaceExisting` and `replace_existing` off for a new import. If the asset exists, ask.
   Unattended, import under a new name or stop and report it.
3. **Count and classes.** What did one file become? A glTF or FBX with two nodes became two static
   meshes. Read the objects the import returns, or list the folder.
4. **Scale, axis, pivot.** `get_bounds` against the size you expect. glTF and FBX through
   Interchange arrive in centimeters, Z up, pivot kept; OBJ arrives unconverted (below).
5. **Names and folders.** Read the names the import returned, then rename into the convention
   (`AssetToolset.Move`, which leaves no asset at the old path). Staging the file under its target
   name names the mesh only when the import combines the file into one mesh: a glTF with several
   nodes keeps its node names. `destination_name` is ignored for meshes.
6. **Materials.** Generated materials are instances of engine parents or plain Materials: replace
   them with instances of the project master (scenario-unreal-materials), or keep them for a quick
   look only.
7. **Texture flags.** Read `SRGB`, `compressionSettings`, `LODGroup` on every map and fix packed and
   data maps (ORM, height). Normal maps: undetected through the 5.9 MCP tool, sometimes wrongly
   detected through Python.
8. **Nanite, collision, LODs.** Interchange turns Nanite on and builds one convex hull; decide per
   asset class (`P.mesh_rules`), and count collision from `body_setup.agg_geom`.
9. **Provenance.** `AssetToolset.UpdateMetadataTags` with
   `setTags=[{"key": "Source", "value": "generated"}, {"key": "Reviewed", "value": "no"}]`, so
   review can find them later.
10. **Look.** A screenshot next to a mannequin, under a neutral light rig
    (scenario-unreal-lighting-rendering): scale, pivot, normals, texture on the right slot.

## Meshes

### glTF and GLB (Interchange)

Default stack, a two-node textured crate exported in meters, Y up, pivot at the base and 0.3 m
off-center:

| Aspect         | What landed                                                                                                                                                           |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Scale and axis | meters to centimeters, Y up to Z up, pivot kept (bounds min `[-20, -25, 0]`)                                                                                          |
| Meshes         | one static mesh per glTF node (`Crate_Part0`, `Crate_Part1`), not combined                                                                                            |
| Folders        | nested `<dest>/<file>/StaticMeshes`, `/Materials`, `/Textures`                                                                                                        |
| Names          | node names; `destination_name` on the task ignored                                                                                                                    |
| Materials      | `MaterialInstanceConstant` per glTF material, named after it, parent `/InterchangeAssets/gltf/MaterialInstances/MI_Default_Opaque` (`_DS` when double-sided)          |
| Textures       | `crate_texture_<n>`; base color sRGB; metallic-roughness and occlusion linear `TC_Default`; normal `TC_Normalmap` with `flip_green_channel` on, texture group `World` |
| Build          | Nanite on, one convex hull (`agg_geom.convex_elems` = 1), 1 LOD, one UV channel                                                                                       |

Fixes that ran on both, all through a preset passed in `override_pipelines`
(`P.ensure_pipeline_preset`, then `P.import_source(path, folder, pipeline=...)`). An existing preset
is left as it is (`kept`): use a new name, or ask before `overwrite=True`.

- **One mesh per file:**
  `mesh_pipeline.combine_static_meshes_behavior = InterchangeCombineStaticMeshesBehavior.ALL` gave
  one mesh `crate`, 100 x 50 x 200 cm. The older bool `combine_static_meshes` raises a
  DeprecationWarning.
- **Keep material instances with a custom preset:** duplicate
  `/Interchange/Pipelines/DefaultGLTFAssetsPipeline`, not `DefaultAssetsPipeline`, and turn material
  and texture import on, since the default rows turn both off:
  `P.ensure_pipeline_preset(dest, P.pipeline_settings("file_materials"), source=P.GLTF_PIPELINE)`
  (`mcp-pipeline.md` recipe 6). From the generic one, glTF materials became plain `Material` assets
  in a flat folder; from the glTF one, instances stayed (parent
  `/InterchangeAssets/Materials/PBRSurfaceMaterial_MR`) in the nested folders.
- **The preset replaces the whole default stack:** `override_pipelines` uses "the specific custom
  set of pipelines" (5.8 Python reference). With the glTF preset alone, the parent moved from the
  default stack's `MI_Default_Opaque` to `PBRSurfaceMaterial_MR`. Stacks differ per format on 5.9.0:
  glTF gets `DefaultGLTFAssetsPipeline` plus `DefaultGLTFPipeline`, FBX and OBJ get
  `DefaultFBXOBJAssetsPipeline`, images `DefaultTexturePipeline`. Read it before overriding:
  `P.default_stack(path)`, or Project Settings > Engine > Interchange > Pipeline Stacks. To keep one
  of its pipelines, pass it after the preset (`pipeline=[preset, other]`): with
  `DefaultGLTFPipeline` second, the parent stayed `MI_Default_Opaque_DS`, or `M_GLTF` with textures
  imported too (5.9.0).
- **Nanite and collision decided later:** `mesh_pipeline.build_nanite = False` and
  `mesh_pipeline.collision = False` gave Nanite off and no convex hull. `collision = False` also
  drops `UCX_` meshes (5.9.0), so the preset sets
  `fallback_collision_type = InterchangeMeshCollision.NONE` instead: it "generates no collisions"
  but keeps custom ones: `UCX_` survived and no hull was built, FBX and GLB (5.9.0). The older
  `import_collision` is deprecated for `collision`.

### FBX

| Path                                                    | What landed (Blender export with Apply Unit Scale, forward -Z, up Y)                                                                                                                                      |
| ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AssetImportTask` (Interchange)                         | centimeters, Z up, pivot kept; one mesh per node; flat folder; `destination_name` ignored; instances parented to `/InterchangeAssets/Materials/FBXLegacyPhongSurfaceMaterial`; Nanite on; one convex hull |
| MCP `StaticMeshTools.import_file` with `combine_meshes` | one mesh, 100 x 50 x 200 cm; `Material` assets (not instances) named after the slots; textures `Image_<n>`; Nanite off                                                                                    |

Skinned FBX (a two-bone Blender tube): the skeleton lands as `<name>_Skeleton`; the armature object
became an extra root bone (`Rig`, then `root`, `tip`); the MCP import with `create_physics_asset`
made no physics asset, the Interchange task made `<name>_PhysicsAsset` but the mesh's
`physics_asset` read None. Check `get_bone_names`, then hand the mesh to scenario-unreal-animation.
5.9.0 does the same: a physics asset is made and not assigned. Name the armature object `Armature`
and no extra root bone appears (5.9.0). Assigning the physics asset is [not yet run].

### OBJ

No unit or axis conversion on either path: a 2 m box written in meters landed 1 x 2 x 0.5 units,
lying along -Y. With an `.mtl` beside it, 5.9.0 made instances of `PhongSurfaceMaterial`; without
one, 5.8.3 used `WorldGridMaterial`. An OBJ without `vt` lines triggered a handled ensure in the OBJ
translator (`UVs.IsValidIndex`), logged as errors, and still imported. Prefer glTF or FBX from the
generator. Otherwise import with a preset: `import_offset_uniform_scale` 100 and
`import_offset_rotation` roll 90 landed it upright at 100 x 50 x 200 cm (5.9.0). The MCP tool has
`importUniformScale` only.

## Textures

`AssetImportTask`, 5.9.0 and 5.8.3. The 5.9 MCP tool skips detection: every PNG lands sRGB
`TC_Default`, normal maps too.

| File                        | Landed as                                                                                                           | Fix                                                                                                                                                              |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| base color PNG              | sRGB, `TC_Default`                                                                                                  | none                                                                                                                                                             |
| tangent normal PNG          | detected: `TC_Normalmap`, `TEXTUREGROUP_WorldNormalMap`, sRGB off                                                   | check the green channel convention (OpenGL from many generators: `flip_green_channel`)                                                                           |
| packed ORM PNG              | sRGB **on**, `TC_Default`                                                                                           | `SRGB` false, `compressionSettings` `TC_Masks` (ran through `ObjectToolset.SetProperties`)                                                                       |
| 16-bit height PNG           | sRGB on, `TC_Default`                                                                                               | `SRGB` false and a single-channel compression [not yet run]                                                                                                      |
| equirect sky PNG (sky blue) | may be detected as a **normal map**: 1024 x 512 on 5.8.3; on 5.9.0 that one stayed color and 512 x 256 was detected | `compressionSettings` `TC_Default` first, then `SRGB` true (in the other order the compression change turned sRGB off again, 5.8.3), or import as a cube (below) |

A single PNG did take the task's `destination_name`. Fix through MCP:
`ObjectToolset.SetProperties {"instance": <t>, "values": "{\"compressionSettings\": \"TC_Masks\", \"SRGB\": false}"}`
(a JSON string, reflected enum spellings); in Python, `P.apply_texture_role(tex, role)`.

## Skies and HDR images

| File                         | Default (both versions)                    | With a texture-pipeline preset                                                                                                                                        |
| ---------------------------- | ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Radiance `.hdr` equirect     | `TextureCube`, `TC_HDR_Compressed` (BC6H)  | already a cube                                                                                                                                                        |
| `.exr` equirect              | `Texture2D`, `TC_HDR_Compressed`           | `TextureCube` with `material_pipeline.texture_pipeline.file_extensions_to_import_as_long_lat_cubemap = ["hdr", "exr"]`                                                |
| LDR PNG equirect, 1024 x 512 | `Texture2D`, wrongly a normal map on 5.8.3 | `detect_long_lat_cubemap = True` alone: a `TextureCube` that is still `TC_Normalmap`; add `detect_normal_map_texture = False`: a `TextureCube`, `TC_Default`, sRGB on |

Long-lat detection needs an image at least 512 pixels high
(`Interchange.Textures.MinCubeMapDetection`, engine source, default 512). Importing an `.exr` with
the same base name as an existing cube in the same folder failed with "nothing to import" (5.8.3):
give each sky its own name or folder. Using the cube in a Sky Light or an HDRI backdrop is
scenario-unreal-lighting-rendering's step [not yet run here].

## Audio

WAV (mono 48 kHz, stereo 44.1 kHz), MP3, OGG and FLAC each became a `SoundWave` with the right
duration, channel count and sample rate (5.8.3, `AssetImportTask`; WAV also through
`SoundWaveToolset.ImportFile` on 5.9.0), `looping` off, `SOUNDGROUP_DEFAULT`. An ambience loop needs
`looping` on and a seam check by ear [not yet run]; sound classes and attenuation belong to the
game's audio setup.

## Headless commandlet: what it can and cannot do

Run with `ue_run.run_python` (plain commandlet, `-nullrhi` not needed for imports):

- **Can:** every import above, with the same results as a headless editor; presets duplicated with
  `AssetTools.duplicate_asset(name, folder, unreal.load_asset(source))`;
  `StaticMesh.get_num_lods()`; setting the `lod_group` property (it rebuilt 1 LOD into 4 for
  `LargeProp`); Nanite through the `nanite_settings` property; reading `body_setup.agg_geom`; Python
  validators and `EditorValidatorSubsystem.validate_assets_with_settings`.
- **Cannot:** `StaticMeshEditorSubsystem` is None; the deprecated `EditorStaticMeshLibrary` returns
  -1 for `get_lod_count`, `set_lods`, `add_simple_collisions` and `get_simple_collision_count`, and
  [] for `get_lod_screen_sizes`. Explicit LOD chains and added collision need an editor (MCP
  `GenerateLods`, `GenerateConvexCollisions`, or the latent mode).
- **Registry:** a commandlet's registry misses `/Engine` and `/Interchange` content
  (`EditorAssetSubsystem.duplicate_asset` of `/Interchange/Pipelines/...` failed with an Error);
  `unreal.load_asset` finds it. Dependency queries for assets made in the same session lag: on 5.9.0
  ask in a second call after saving; on 5.8.3 without a renderer they needed
  `AssetRegistry.scan_paths_synchronous(paths, True)`.
- **Shaders:** no material compiles in a plain commandlet; a material check needs an editor or
  `-AllowCommandletRendering` (scenario-unreal-materials).
