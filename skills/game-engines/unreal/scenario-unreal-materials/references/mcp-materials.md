# Materials through Epic's Unreal MCP toolsets on 5.9

Exact calls, read-backs and traps for materials, instances and textures on 5.9.0. The six recipes
below ran as written on 5.9.0 (2026-12-28, offscreen editor on Apple silicon). On 5.8 the toolsets
are named differently (`MaterialTools`, `MaterialInstanceTools`, snake_case arguments): use
[`mcp-materials-5.8.md`](mcp-materials-5.8.md) there.

How a call looks, references, errors and "running a slow task": scenario-unreal-expert,
`references/mcp-toolsets.md` and `references/channels.md`. Epic's MaterialBasics skill (read it with
`ToolsetRegistry.AgentSkillToolset`) covers how to structure a graph.

## Batch in one script

Four or more calls in a row go in one
`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` call:
`{"script": {"content": "<the block below>", "language": "Python"}}`, or `ue_mcp.Mcp.python(code)`.

- `await call_tool("Toolset.Tool", argument=value)` calls a tool and returns its unwrapped value. It
  takes `unreal` objects and classes where the schema wants a reference.
- A failed call raises, and `try` catches it, so an expected failure stays inside the script.
- The last expression is the answer. `print` goes to the log. Each call starts with empty names.
- `ObjectToolset.SetProperties` takes `values` as a JSON string, and `GetProperties` returns one.

## Intent map

Short names: MT `EditorToolset.MaterialToolset`, MI `EditorToolset.MaterialInstanceToolset`, OT
`EditorToolset.ObjectToolset`, AT `EditorToolset.AssetToolset`, TT `EditorToolset.TextureToolset`.

- **New master**: MT `CreateMaterial(folderPath, assetName)`.
- **Add a node**: MT `AddExpression(materialOrFunction, expressionClass, x?, y?)`. Find a class with
  `ListExpressionClasses(materialOrFunction, search)`.
- **Set node fields** (parameter name, group, default, sampler, texture): OT `ListProperties` to
  read the names, then OT `SetProperties`. Names are camelCase: `parameterName`, `defaultValue`,
  `samplerType`.
- **Wire nodes**: MT
  `ConnectExpressions(fromExpression, fromOutputName, toExpression, toInputName)`. Output `""` is
  the default one. Pin names: `GetExpressionInputNames`, `GetExpressionOutputNames`.
- **Wire to the material**: MT `ConnectToOutput(expression, outputName, materialProperty)` with
  `MP_BaseColor`, `MP_Roughness`, `MP_Normal`, `MP_EmissiveColor`, `MP_FrontMaterial`...
- **Compile**: MT `Recompile(materialOrFunction)`. It waits for the shaders and raises with the node
  and the compiler message.
- **Cost hint**: MT `GetStatistics(material)`. Read it only after a compile that succeeded: on a
  broken material it raises.
- **Read the graph back**: MT `GetPropertyInput`, `GetExpressionInputs`, `GetExpressions`.
- **Compare two versions**: MT `DiffMaterial`, `DiffFunction(newAssetPath, oldAssetPath)` (new in
  5.9). It returns a line diff of the two graphs as text.
- **Parameters of a material**: MI `ListParameters(material)`.
- **Instance**: MI `Create(folderPath, assetName, parent)`, then `SetScalarParameter`,
  `SetVectorParameter`, `SetTextureParameter`, `SetStaticSwitchParameter(instance, name, value)` and
  the matching `Get...`.
- **Remove one override**: MI `SetParameterOverride(instance, name, bOverride=false)`: the only way
  to drop a static switch override.
- **Permutation check**: AT `GetAssetTags(assetPath)` after a save, tag
  `HasStaticPermutationResource`.
- **Compile errors in the log**:
  `Engine.LogSubsystem.GetLogEntries(logCategory="LogMaterial", pattern=<asset>)`.
- **Texture import and flags**: TT `ImportFile(folderPath, assetName, sourceFile)`, then OT
  `GetProperties` and `SetProperties` on `SRGB`, `compressionSettings`, `LODGroup`,
  `virtualTextureStreaming`, `mipGenSettings`. `bSave` is false by default.
- **Project state**: `Engine.ConsoleSubsystem.GetCVarValue(name="r.Substrate")`: an absent name is
  an error.
- **World values**: MT `CreateParameterCollection`, then OT `SetProperties` on `scalarParameters`
  and `vectorParameters`.
- **Save**: AT `SaveAsset(assetPath)`. Nothing above saves by itself.

## Recipes

Each block is one `execute_python` script. Edit the constants in its first lines.

### R1. Master with parameters and a texture-gating switch

```python
# recipe: R1 master with parameters
import json
FOLDER, NAME = "/Game/MatScripts", "M_Script_Master"
MT = "EditorToolset.MaterialToolset."

mat = await call_tool(MT + "CreateMaterial", folderPath=FOLDER, assetName=NAME)

async def node(cls, x, y, **props):
    e = await call_tool(MT + "AddExpression", materialOrFunction=mat, expressionClass=cls, x=x, y=y)
    if props:
        await call_tool("EditorToolset.ObjectToolset.SetProperties", instance=e, values=json.dumps(props))
    return e

async def wire(a, out, b, pin):
    await call_tool(MT + "ConnectExpressions", fromExpression=a, fromOutputName=out, toExpression=b, toInputName=pin)

tint = await node(unreal.MaterialExpressionVectorParameter, -600, 0, parameterName="BaseTint", group="Surface",
                  defaultValue={"r": 0.5, "g": 0.5, "b": 0.5, "a": 1.0})
rough = await node(unreal.MaterialExpressionScalarParameter, -600, 300, parameterName="Roughness", group="Surface",
                   defaultValue=0.5)
tex = await node(unreal.MaterialExpressionTextureSampleParameter2D, -900, -250, parameterName="BaseColorMap",
                 group="Surface", samplerType="SAMPLERTYPE_Color",
                 texture={"refPath": "/Engine/EngineMaterials/DefaultDiffuse.DefaultDiffuse"})
mul = await node(unreal.MaterialExpressionMultiply, -350, -150)
sw = await node(unreal.MaterialExpressionStaticSwitchParameter, -150, 0, parameterName="UseBaseColorMap",
                group="Features", defaultValue=False)
await wire(tex, "RGB", mul, "A")
await wire(tint, "", mul, "B")
await wire(mul, "", sw, "True")
await wire(tint, "", sw, "False")
for e, prop in ((sw, "MP_BaseColor"), (rough, "MP_Roughness")):
    await call_tool(MT + "ConnectToOutput", expression=e, outputName="", materialProperty=prop)
await call_tool(MT + "Recompile", materialOrFunction=mat)          # raises with the compiler message
pin = await call_tool(MT + "GetPropertyInput", material=mat, materialProperty="MP_BaseColor")
params = await call_tool("EditorToolset.MaterialInstanceToolset.ListParameters", material=mat)
stats = await call_tool(MT + "GetStatistics", material=mat)
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + NAME)
{"material": mat, "base_color_from": pin, "parameters": sorted([p["type"], p["name"]] for p in params), "stats": stats}
```

It returned four parameters, the switch as the Base Color input, and 343 pixel instructions with
Substrate off (the count is context, never the verdict).

### R2. Instances, overrides, readback

```python
# recipe: R2 instances, overrides, readback
FOLDER = "/Game/MatScripts"
MASTER = unreal.load_asset(FOLDER + "/M_Script_Master")
MI = "EditorToolset.MaterialInstanceToolset."

red = await call_tool(MI + "Create", folderPath=FOLDER, assetName="MI_Script_Red", parent=MASTER)
await call_tool(MI + "SetVectorParameter", instance=red, name="BaseTint", value={"r": 0.6, "g": 0.05, "b": 0.04, "a": 1.0})
await call_tool(MI + "SetScalarParameter", instance=red, name="Roughness", value=0.35)
textured = await call_tool(MI + "Create", folderPath=FOLDER, assetName="MI_Script_Textured", parent=MASTER)
await call_tool(MI + "SetStaticSwitchParameter", instance=textured, name="UseBaseColorMap", value=True)
await call_tool(MI + "SetTextureParameter", instance=textured, name="BaseColorMap",
                value=unreal.load_asset("/Engine/EngineMaterials/DefaultWhiteGrid"))
for n in ("MI_Script_Red", "MI_Script_Textured"):
    await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + n)
try:                                                    # a misspelt name raises instead of doing nothing
    await call_tool(MI + "SetScalarParameter", instance=red, name="NoSuchParam", value=1.0)
    misspelt = "accepted"
except Exception as error:
    misspelt = str(error)
{"roughness": await call_tool(MI + "GetScalarParameter", instance=red, name="Roughness"),
 "tint": await call_tool(MI + "GetVectorParameter", instance=red, name="BaseTint"),
 "switch": await call_tool(MI + "GetStaticSwitchParameter", instance=textured, name="UseBaseColorMap"),
 "misspelt": misspelt}
```

### R3. Which instances fork the shader map

```python
# recipe: R3 which instances fork the shader map
FOLDER = "/Game/MatScripts"
MI = "EditorToolset.MaterialInstanceToolset."

async def forks(name):                                  # registry tag: save before reading it
    path = FOLDER + "/" + name
    await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=path)
    tags = await call_tool("EditorToolset.AssetToolset.GetAssetTags", assetPath=path)
    return tags.get("HasStaticPermutationResource")

out = {n: await forks(n) for n in ("MI_Script_Red", "MI_Script_Textured")}
mi = await call_tool(MI + "Create", folderPath=FOLDER, assetName="MI_Script_SwitchAtDefault",
                     parent=unreal.load_asset(FOLDER + "/M_Script_Master"))
await call_tool(MI + "SetStaticSwitchParameter", instance=mi, name="UseBaseColorMap", value=False)
out["switch_set_to_default"] = await forks("MI_Script_SwitchAtDefault")
await call_tool(MI + "SetParameterOverride", instance=mi, name="UseBaseColorMap", bOverride=False)
out["after_clearing_override"] = await forks("MI_Script_SwitchAtDefault")
out
```

Measured: `False`, `True`, then `True` for a switch override set to the parent's own value, and
`False` once the override is cleared.

### R4. Prove the compile, catch the failure

```python
# recipe: R4 a compile failure and its fix
import json
FOLDER, NAME = "/Game/MatScripts", "M_Script_Broken"
MT, OT = "EditorToolset.MaterialToolset.", "EditorToolset.ObjectToolset."

mat = await call_tool(MT + "CreateMaterial", folderPath=FOLDER, assetName=NAME)
tex = await call_tool(MT + "AddExpression", materialOrFunction=mat,
                      expressionClass=unreal.MaterialExpressionTextureSampleParameter2D)
await call_tool(OT + "SetProperties", instance=tex, values=json.dumps({"parameterName": "NormalMap", "samplerType": "SAMPLERTYPE_Normal"}))
await call_tool(MT + "ConnectToOutput", expression=tex, outputName="RGB", materialProperty="MP_Normal")
try:
    await call_tool(MT + "Recompile", materialOrFunction=mat)
    broken = "compiled"
except Exception as error:
    broken = str(error)
log = await call_tool("Engine.LogSubsystem.GetLogEntries", logCategory="LogMaterial", pattern=NAME, maxEntries=5)
await call_tool(OT + "SetProperties", instance=tex,
                values=json.dumps({"texture": {"refPath": "/Engine/EngineMaterials/FlatNormal.FlatNormal"}}))
await call_tool(MT + "Recompile", materialOrFunction=mat)
{"broken": broken, "log": log, "fixed": await call_tool(MT + "GetStatistics", material=mat)}
```

The error read "Sampler type is Normal, should be Color for
/Engine/EngineResources/DefaultTexture.DefaultTexture", with the path of the node. `log` came back
empty: the log lines are readable from the next call on.

### R5. Texture import flags (packed ORM)

```python
# recipe: R5 texture import flags (packed ORM)
import json
SOURCE = "/abs/T_Crate_ORM.png"                         # the file to import
FOLDER, NAME = "/Game/MatScripts/Tex", "T_Script_ORM"
OT, TT = "EditorToolset.ObjectToolset.", "EditorToolset.TextureToolset."
KEYS = ["SRGB", "compressionSettings", "LODGroup", "virtualTextureStreaming", "mipGenSettings"]

async def flags(t):                                     # GetProperties returns a JSON string
    return json.loads(await call_tool(OT + "GetProperties", instance=t, properties=KEYS))

tex = (await call_tool(TT + "ImportFile", folderPath=FOLDER, assetName=NAME, sourceFile=SOURCE))[0]
before = await flags(tex)
await call_tool(OT + "SetProperties", instance=tex, values=json.dumps({"compressionSettings": "TC_Masks", "SRGB": False}))
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + NAME)
{"before": before, "after": await flags(tex), "size": await call_tool(TT + "GetSize", texture=tex)}
```

Put `compressionSettings` before `SRGB`. `TC_Masks` and `TC_Normalmap` hold `SRGB` at false, so a
`SRGB: true` sent before leaving them is lost without an error.

### R6. Substrate state and a parameter collection

```python
# recipe: R6 Substrate state and a parameter collection
import json
FOLDER, NAME = "/Game/MatScripts", "MPC_Script_World"
OT = "EditorToolset.ObjectToolset."

state = {n: await call_tool("Engine.ConsoleSubsystem.GetCVarValue", name=n)
         for n in ("r.Substrate", "r.Substrate.ProjectGBufferFormat", "r.Substrate.ProjectClosuresPerPixel")}
mpc = await call_tool("EditorToolset.MaterialToolset.CreateParameterCollection", folderPath=FOLDER, assetName=NAME)
await call_tool(OT + "SetProperties", instance=mpc, values=json.dumps({
    "scalarParameters": [{"parameterName": "Wetness", "defaultValue": 0.0}],
    "vectorParameters": [{"parameterName": "WindDir", "defaultValue": {"r": 1, "g": 0, "b": 0, "a": 0}}]}))
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + NAME)
back = json.loads(await call_tool(OT + "GetProperties", instance=mpc, properties=["scalarParameters", "vectorParameters"]))
{"state": state, "scalars": [p["parameterName"] for p in back["scalarParameters"]],
 "vectors": [p["parameterName"] for p in back["vectorParameters"]]}
```

## Traps

- **"Running a slow task"**: a call sent just after a script that created or compiled assets can be
  refused before it runs. Wait a second and send it again.
- **Existing name**: `CreateMaterial` and `Create` raise "An asset already exists at ...". In
  Python, `AssetTools.create_asset` returns None instead, and also with `overwrite_existing=True`
  when a loaded level uses the asset: use a new versioned name.
- **Misspelt parameter**: the tool raises. Python's `set_material_instance_scalar_parameter_value`
  returns True and changes nothing.
- **Re-parenting is not saved**: `MaterialEditingLibrary.set_material_instance_parent` does not mark
  the package dirty and records no undo, so `EditorAssetLibrary.save_loaded_asset(mi)` returns True
  and writes nothing (run on 5.9.0). Call `save_loaded_asset(mi, only_if_is_dirty=False)`. For a
  batch with its check, use P5b in [`procedures.md`](procedures.md).
- **A failed script keeps its assets**: what ran before the error stays in the project.
- **Default texture**: a new texture parameter holds `DefaultTexture` (Color). Assigning a texture
  also sets the matching sampler type (seen from Python), so assign it first and compile.
- **Grayscale sampler**: it wants a `TC_Grayscale` texture with `SRGB` true
  (`/Engine/EngineMaterials/DefaultCalibrationGrayscale`). With `SRGB` false the sampler is
  `SAMPLERTYPE_LinearGrayscale` (`BaseFlattenGrayscaleMap`).
- **Per-instance usage flags**: no toolset covers them. Python has
  `MaterialEditingLibrary.set_material_usage_override(instance, usage, override, value)`.
- **View modes for a check**:
  `SceneCaptureToolset.SceneCaptureToolset.Capture(world, camera, mode, options)` with mode
  `ShaderComplexity` or `BaseColor` returns the image. The console command `viewmode ...` changed
  nothing in an offscreen editor.
- **`-nullrhi`**: nothing compiles there: `recompile_material` and `get_statistics` raise "this
  editor has no renderer" on a sound graph as on a broken one (run on 5.9.0).

## When to use `ue_materials` in Python instead

- Whole masters (`build_kit_surface`, glass, screen, decals), lint, census and texture audits:
  [`../scripts/ue_materials.py`](../scripts/ue_materials.py), inside `execute_python` or a headless
  job. Put its folder on `sys.path` first.
- Compile checks without an open editor: `um.compile_check` in a job started with
  `ue_run.run_python(..., render=True)`.
- Screenshots: `um.capture` in one call, then read the file: a capture lands after the call returns.
