# Import and asset hygiene through Epic's Unreal MCP toolsets on 5.9

Exact calls, read-backs and traps for imports, texture flags, LODs, collision, renames and checks on
5.9.0. The seven recipes below ran as printed on 5.9.0 (2026-12-28, offscreen editor on Apple
silicon) with small synthetic files. On 5.8 the toolsets are named differently, `.glb` is refused
and scripts run in a sandbox: use [`mcp-pipeline-5.8.md`](mcp-pipeline-5.8.md) there.

How a call looks, references, errors and slow tasks: scenario-unreal-expert,
`references/mcp-toolsets.md` and `references/channels.md`.

## What changed from 5.8

- **`.glb` imports.** `StaticMeshToolset.ImportFile` goes through Interchange and takes FBX, OBJ and
  glTF. Presets still need Python (recipe 6).
- **One script holds everything.** `execute_python` has the full `unreal` module, so toolset calls,
  `ue_pipeline` and presets mix in one call. No project-local `run_python` tool is needed.
- **MCP imports now match Python imports**: Nanite on, one generated convex hull, material
  instances. On 5.8 the MCP path gave Nanite off and plain materials.
- **`TextureToolset.ImportFile` does not detect normal maps.** Every PNG lands sRGB `TC_Default`,
  normal maps included. The Python path still detects them.

## Batch in one script

Four or more calls in a row go in one
`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` call:
`{"script": {"content": "<the block below>", "language": "Python"}}`, or `ue_mcp.Mcp.python(code)`.

- `await call_tool("Toolset.Tool", argument=value)` returns the unwrapped value. A failed call
  raises, and `try` catches it.
- The last expression is the answer. `print` goes to the log. Each call starts with empty names.
- Imported assets are unsaved unless `bSave` is true. Save with `AssetToolset.SaveAsset`, one path
  per call; it returns nothing.
- `bReplaceExisting` is off by default: keep it off for a new import and check
  `AssetToolset.Exists`. Replace only when the user agreed; unattended, report the existing asset.
- Paths like `/abs/in/...` are placeholders for your files.

## Intent map

Short names: SM `EditorToolset.StaticMeshToolset`, SK `EditorToolset.SkeletalMeshToolset`, TT
`EditorToolset.TextureToolset`, SW `EditorToolset.SoundWaveToolset`, AT
`EditorToolset.AssetToolset`, OT `EditorToolset.ObjectToolset`.

- **Import a mesh**: SM
  `ImportFile(assetName, folderPath, sourceFile, bCombineMeshes?, bImportCollision?, bImportMaterials?, bImportTextures?, bRecomputeNormals?, bReplaceExisting?, bSave?, importUniformScale?)`.
  It returns every created object.
- **Read a mesh back**: SM `GetBounds`, `GetMaterialSlots`, `GetTriangleCount(mesh, lodIndex?)`,
  `GetLodCount`, `IsNaniteMesh`. Count hulls in Python, from `body_setup.agg_geom`.
- **LODs, collision, Nanite**: SM `GenerateLods(mesh, trianglePercents)`,
  `SetLodThresholds(mesh, thresholds)`, `GenerateConvexCollisions(mesh, hullCount?)`,
  `SetNaniteEnabled(mesh, bEnabled)`.
- **Assign a material**: SM `SetMaterial(mesh, material, slotName)`.
- **Import a skinned FBX**: SK `ImportFile`, then `GetBoneNames`, `AddSocket`.
- **Import an image or a WAV**: TT `ImportFile`, SW `ImportFile` (same first three arguments).
- **Read or fix flags**: OT `GetProperties(instance, properties)` and
  `SetProperties(instance, values)`. Both use JSON text.
- **Find, move, check**: AT `FindAssets(filter)`, `Move(path, newPath)`, `Exists`, `GetAssetClass`,
  `GetDependencies`, `GetReferencers`, `FixUpRedirectors(path, bDeleteRedirectors?)`.
- **Validate**: AT `ValidateAssets(assetPaths)`: it runs the registered validators.
- **Provenance**: AT `UpdateMetadataTags(assetPath, setTags)`, a list of `{"key", "value"}`.
- **Is an importer on**: `PluginToolset.PluginToolset.ListDiscoveredPlugins`, then `IsEnabled`.
- **Find a project setting**: `ConfigSettingsToolset.ConfigSettingsToolset.SearchSettings(query)`.

## Recipes

### 1. Import a mesh and read it back

```python
import unreal

SM = "EditorToolset.StaticMeshToolset."
SOURCE, FOLDER, NAME = "/abs/in/crate2.glb", "/Game/Props/Crate", "SM_Crate"

made = await call_tool(SM + "ImportFile", folderPath=FOLDER, assetName=NAME, sourceFile=SOURCE,
                       bCombineMeshes=True, bImportMaterials=True, bImportTextures=True)
paths = [m["refPath"] for m in made]
meshes = [p for p in paths if isinstance(unreal.load_object(None, p), unreal.StaticMesh)]
report = []
for p in meshes:
    ref = {"refPath": p}
    box = await call_tool(SM + "GetBounds", mesh=ref)
    geom = unreal.load_object(None, p).get_editor_property("body_setup").get_editor_property("agg_geom")
    report.append({
        "mesh": p,
        "size_cm": [round(box["max"][k] - box["min"][k], 1) for k in "xyz"],
        "min_z": round(box["min"]["z"], 2),
        "slots": await call_tool(SM + "GetMaterialSlots", mesh=ref),
        "tris": await call_tool(SM + "GetTriangleCount", mesh=ref),
        "nanite": await call_tool(SM + "IsNaniteMesh", mesh=ref),
        "hulls": len(geom.get_editor_property("convex_elems")),
    })
{"created": paths, "meshes": report}
```

Seen on 5.9.0 with a crate of 1 x 0.5 x 2 m, exported from Blender:

- FBX and GLB land in centimeters, Z up, pivot kept. OBJ lands unscaled, lying along -Y:
  `importUniformScale=100` fixes the size, not the axis (recipe 6 fixes both).
- FBX assets sit flat in the folder. GLB assets sit in
  `<folder>/<file name>/StaticMeshes|Materials|Textures`: use the returned paths, never a guessed
  one.
- Without `bCombineMeshes`, a GLB with two nodes gives two meshes named after the nodes, and
  `assetName` is ignored.
- `bImportCollision=False` gives no hull at all and drops `UCX_` meshes too.

### 2. Textures: import, then set the flags yourself

```python
import json

TT, OT = "EditorToolset.TextureToolset.", "EditorToolset.ObjectToolset."
FOLDER = "/Game/Props/Tex"
FILES = {
    "T_Crate_D": ("/abs/in/T_Gen_BaseColor.png", None),
    "T_Crate_N": ("/abs/in/T_Gen_Normal.png", {"compressionSettings": "TC_Normalmap", "SRGB": False,
                                               "LODGroup": "TEXTUREGROUP_WorldNormalMap"}),
    "T_Crate_ORM": ("/abs/in/T_Gen_ORM.png", {"compressionSettings": "TC_Masks", "SRGB": False}),
    "HDR_Sky": ("/abs/in/HDR_Gen_Sky.hdr", None),
}
KEYS = ["SRGB", "compressionSettings", "LODGroup"]
out = {}
for name, (source, fix) in FILES.items():
    tex = (await call_tool(TT + "ImportFile", folderPath=FOLDER, assetName=name, sourceFile=source))[0]
    before = json.loads(await call_tool(OT + "GetProperties", instance=tex, properties=KEYS))
    if fix:
        await call_tool(OT + "SetProperties", instance=tex, values=json.dumps(fix))
    after = json.loads(await call_tool(OT + "GetProperties", instance=tex, properties=KEYS))
    kind = await call_tool("EditorToolset.AssetToolset.GetAssetClass", assetPath=FOLDER + "/" + name)
    await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + name)
    out[name] = {"class": kind, "before": before, "after": after}
out
```

`.hdr` becomes a `TextureCube`, `.exr` a `Texture2D`, both `TC_HDR_Compressed`. Put
`compressionSettings` before `SRGB`: on 5.8 leaving `TC_Normalmap` reset sRGB.

### 3. LODs, collision, Nanite

```python
import unreal

SM = "EditorToolset.StaticMeshToolset."
made = await call_tool(SM + "ImportFile", folderPath="/Game/Props/Ball", assetName="SM_Ball",
                       sourceFile="/abs/in/SM_Ball.fbx", bImportCollision=False)
mesh = [m for m in made if m["refPath"].endswith(".SM_Ball")][0]
await call_tool(SM + "GenerateLods", mesh=mesh, trianglePercents=[0.5, 0.25, 0.125])
count = await call_tool(SM + "GetLodCount", mesh=mesh)
tris = [await call_tool(SM + "GetTriangleCount", mesh=mesh, lodIndex=i) for i in range(count)]
await call_tool(SM + "SetLodThresholds", mesh=mesh, thresholds=[1.0, 0.5, 0.25, 0.1])
await call_tool(SM + "GenerateConvexCollisions", mesh=mesh, hullCount=1)
await call_tool(SM + "SetNaniteEnabled", mesh=mesh, bEnabled=False)
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath="/Game/Props/Ball/SM_Ball")
geom = unreal.load_object(None, mesh["refPath"]).get_editor_property("body_setup").get_editor_property("agg_geom")
{"lods": count, "tris": tris, "screen": await call_tool(SM + "GetLodThresholds", mesh=mesh),
 "hulls": len(geom.get_editor_property("convex_elems")), "nanite": await call_tool(SM + "IsNaniteMesh", mesh=mesh)}
```

`GenerateLods` keeps LOD0 and adds one LOD per entry. Compare the triangle counts: a small mesh
stops reducing (258, 128, 64, 64 here).

### 4. Skinned FBX

```python
SK = "EditorToolset.SkeletalMeshToolset."
made = await call_tool(SK + "ImportFile", folderPath="/Game/Chars/Tube", assetName="SK_Tube",
                       sourceFile="/abs/in/tube_armature.fbx")
mesh = [m for m in made if m["refPath"].endswith(".SK_Tube")][0]
try:
    physics = await call_tool(SK + "GetPhysicsAsset", mesh=mesh)
except Exception as error:
    physics = str(error)[:120]
{"created": [m["refPath"] for m in made], "bones": await call_tool(SK + "GetBoneNames", mesh=mesh), "physics": physics}
```

- A Blender armature object named "Armature" adds no bone. Any other name becomes an extra root bone
  ("Rig", then `root`, `tip`).
- A physics asset is created beside the mesh but not assigned to it.

### 5. Rename, tag, validate, clean redirectors

```python
AT = "EditorToolset.AssetToolset."
OLD, NEW = "/Game/Props/Ball/SM_Ball", "/Game/Props/Final/SM_Prop_Ball"
await call_tool(AT + "CreateFolder", path=NEW.rsplit("/", 1)[0])
await call_tool(AT + "Move", path=OLD, newPath=NEW)
await call_tool(AT + "UpdateMetadataTags", assetPath=NEW,
                setTags=[{"key": "Source", "value": "generated"}, {"key": "Reviewed", "value": "no"}])
await call_tool(AT + "SaveAsset", assetPath=NEW)
await call_tool(AT + "FixUpRedirectors", path=OLD, bDeleteRedirectors=True)   # this asset only
check = await call_tool(AT + "ValidateAssets", assetPaths=[NEW])
{"old": await call_tool(AT + "Exists", path=OLD), "new": await call_tool(AT + "Exists", path=NEW),
 "tags": await call_tool(AT + "GetMetadataTags", assetPath=NEW),
 "invalid": check["numInvalid"], "errors": check["errors"]}
```

- Pass `FixUpRedirectors` the old path of each asset you moved. A folder path also rewires and
  deletes every other redirector under it: ask first, and unattended leave them.
- `FindAssets` listed only saved assets. For unsaved ones use the import's return value or
  `unreal.EditorAssetLibrary.list_assets(folder)`.
- `GetDependencies` and `GetReferencers` answered empty in the script that saved the asset and
  correctly in the next call: ask in a second script.

### 6. Presets and stacks (Python inside the same call)

```python
import sys
sys.path.insert(0, "/abs/skills/scenario-unreal-pipeline-automation/scripts")
import unreal
import ue_pipeline as P

GLB, OBJ = "/abs/in/crate2.glb", "/abs/in/crate_plain.obj"
GLTF_SECOND = "/Interchange/Pipelines/DefaultGLTFPipeline"
PL_GLTF, PL_OBJ = "/Game/Pipelines/PL_Gltf", "/Game/Pipelines/PL_ObjMeters"
taken = [p for p in (PL_GLTF, PL_OBJ) if unreal.EditorAssetLibrary.does_asset_exist(p)]
if taken:
    raise RuntimeError("presets already in the project, use other names: %s" % taken)

METERS = [(["import_offset_uniform_scale"], 100.0, "meters to centimeters"),
          (["import_offset_rotation"], unreal.Rotator(roll=90, pitch=0, yaw=0), "Y up to Z up")]
made = [P.ensure_pipeline_preset(PL_GLTF, P.pipeline_settings("file_materials"), source=P.GLTF_PIPELINE),
        P.ensure_pipeline_preset(PL_OBJ, P.pipeline_settings() + METERS,
                                 source="/Interchange/Pipelines/DefaultFBXOBJAssetsPipeline")]
glb = P.import_source(GLB, "/Game/Props/Preset", [PL_GLTF, GLTF_SECOND])
obj = P.import_source(OBJ, "/Game/Props/PresetObj", PL_OBJ)
box = [o for o in obj if isinstance(o, unreal.StaticMesh)][0].get_bounding_box()
parents = {o.get_name(): o.get_editor_property("parent").get_name() for o in glb if isinstance(o, unreal.MaterialInstanceConstant)}
{"failed": [m["failed"] for m in made], "glb": [o.get_path_name() for o in glb], "parents": parents, "obj_max": [round(v, 1) for v in box.max.to_tuple()],
 "stack_glb": P.default_stack(GLB)}
```

A preset that exists is someone's import policy. `ensure_pipeline_preset` leaves it as it is and
returns `kept`; pass `overwrite=True` only when the user agreed. Its default rows import no material
and no texture; the `file_materials` route turns both on.

Seen: no failed row, a mesh, two material instances and a texture from the GLB, the texture set on
its instance, OBJ top at 200 cm. A second run stopped at `taken`. With the default rows the same GLB
gave the mesh alone.

`override_pipelines` replaces the whole stack. The glTF default stack has two pipelines: with the
preset alone the parent became `PBRSurfaceMaterial_MR`; with `DefaultGLTFPipeline` passed after it,
the stock glTF materials stayed as parents: `M_GLTF` with this recipe, `MI_Default_Opaque_DS` when
textures were not imported.

### 7. Importers and settings

```python
PT = "PluginToolset.PluginToolset."
found = await call_tool(PT + "ListDiscoveredPlugins")
wanted = ["Interchange", "GLTFImporter", "USDImporter", "DataValidation", "PythonAutomationTest"]
plugins = {n: (await call_tool(PT + "IsEnabled", pluginName=n)) if n in found else "not installed" for n in wanted}
hits = await call_tool("ConfigSettingsToolset.ConfigSettingsToolset.SearchSettings", query="interchange")
{"plugins": plugins, "settings": [(h["containerName"], h["categoryName"], h["sectionName"], h["propertyName"]) for h in hits][:8]}
```

`GLTFImporter` is not part of 5.9: glTF goes through Interchange. `USDImporter` is installed but
off.
