# Niagara and Dataflow through Epic's Unreal MCP (5.9.0)

Lookup file for `scenario-unreal-vfx`. Read the table, copy the call. Every recipe ran on 5.9.0
(2026-12-28) in an offscreen editor on macOS, unless its line says otherwise. On 5.8 read
[`mcp-niagara-5.8.md`](mcp-niagara-5.8.md): the Niagara tool names are the same, several arguments
and all the level, actor, object and asset toolsets are not.

Nothing here needs `describe_toolsets`: `NiagaraToolset_System` with schemas costs about 121,000
tokens. For one unlisted tool, call
`describe_tools {"tool_names": ["NiagaraToolsets.NiagaraToolset_System.GetEmitterSchema"]}`.

Toolsets: `NiagaraToolsets.NiagaraToolset_System` (46 tools), `_Component`, `_Assets`, `_Blueprint`,
`_Info`; `DataflowAgent.DataflowAgentToolset` (23) and `DataflowEditor.DataflowScriptingSubsystem`
(47, not used here). Placement and saving: `EditorToolset.LevelToolset`, `.ActorToolset`,
`.ObjectToolset`, `.AssetToolset`. The `AllToolsets` plugin loads them all; nothing to add to the
`.uproject`. Epic marks them Experimental.

## 1. Intent to tool

| Intent                         | Toolset and tool                                                             | Notes                                                               |
| ------------------------------ | ---------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| New system from a template     | System `CreateNiagaraSystem`                                                 | template refs under `/Niagara/DefaultAssets/Templates/Systems`      |
| What is in it                  | System `GetSystemSummary`, `GetEmitterSummary`                               | small answers                                                       |
| Module and input names         | System `GetEmitterInputValues`, `GetEmitterTopology`                         | 24 to 61 KB per emitter: return only names (section 2)              |
| Add an emitter, a renderer     | System `AddEmitter`, `AddRenderer`, `SetRendererData`                        | classes `/Script/Niagara.Niagara<Kind>RendererProperties`           |
| Module input value             | System `SetStackInputData`, `GetStackInputData`, `GetModuleInputValues`      | typed value (section 3); hidden inputs are refused                  |
| User parameter                 | System `AddUserVariables`, `GetUserVariables`, `RemoveUserVariables`         | "Radius" and "User.Radius" both land as `User.Radius`               |
| Bind an input to a parameter   | System `SetStackInputData` with `NiagaraExt_StackInputData_Linked`           | an unknown name silently creates that User parameter                |
| Sim target, bounds, pool, type | System `SetEmitterData`, `SetSystemData`                                     | `propertyValues` is a JSON string; a partial object merges          |
| Errors after an edit           | System `GetSystemCompileState`, `GetStackIssues`, `ApplyStackIssueFix`       | full or headless editor, not a commandlet; wait for the compile     |
| Find a module                  | Assets `FindNiagaraScripts`, `GetNiagaraScriptDigest`                        | `name` is a substring; all seven arguments required (section 2)     |
| Enum names                     | Info `UEnum_Info`                                                            | `NewEnumerator0`-style names with display names                     |
| Place in a level               | LevelToolset `AddToSceneFromAsset`; ActorToolset `GetComponents`             | a NiagaraActor with `NiagaraComponent0`                             |
| Parameter on a placed effect   | Component `SetVariable`, `GetVariable`, `GetUserVariables`                   | wrong type or name: accepted, adds a stray override                 |
| Effect Type caps               | ObjectToolset `SetProperties`, `GetProperties` on the Effect Type            | Python struct fields do not reach them                              |
| Geometry Collection            | Dataflow `CreateDataflowCompatibleAssetFromTemplate`, `SetVariable`          | some outputs are JSON text: parse them                              |
| Frame of an effect             | Python `ue_vfx.capture_ages`, or `SceneCaptureToolset.Capture` after advance | a placed effect does not tick by itself in an offscreen editor (R9) |
| Cvars, console                 | `Engine.ConsoleSubsystem` `SearchCVars`, `GetCVarValue`, `RunConsoleCommand` | partial names work in the two search tools only                     |
| Save                           | AssetToolset `SaveAsset`, LevelToolset `SaveCurrentLevel`                    | one asset per call                                                  |

Epic's in-editor Niagara skill says the toolset does not cover Lightweight Emitters and Data
Channels (not tested here): use templates or the GUI (`gui-paths.md`), or say so.

## 2. Signatures used below

`Ref<X>` is `{"refPath": "/Path/Asset.Asset"}`: a bare package path (`/Game/VFX/NS_X`) is refused.
`?` marks an optional argument. `StackRef` is
`{system: Ref, emitterName, simulationStage, scriptName, moduleName, inputNameStack: [str], rendererIndex}`:
send only the keys the call needs. Script names: `SystemSpawnScript`, `SystemUpdateScript`,
`EmitterSpawnScript`, `EmitterUpdateScript`, `ParticleSpawnScript`, `ParticleUpdateScript`.
**Changed from 5.8**: the reference argument is now named after its kind (bold lines).

System:

- `CreateNiagaraSystem(assetName, assetPath, templateSystem: Ref) -> Ref`
- `GetSystemSummary(system)`, `GetSystemData(system)`, `GetSystemCompileState(system)`,
  `GetStackIssues(system)`, `GetUserVariables(system)`
- `SetSystemData(system, systemData: {propertyValues: str})`
- `AddEmitter(system, emitterName, templateEmitter: Ref)`
- **`RemoveEmitter(emitterRef: StackRef)`**, **`GetEmitterSummary(emitterRef)`**,
  **`SetEmitterData(emitterRef, emitterData: {propertyValues: str})`**
- `AddRenderer(newRendererLocation: StackRef, rendererClass: Ref) -> {rendererIndex, ...}`
- **`SetRendererData(rendererRef, rendererData: {propertyValues: str})`**,
  **`RemoveRenderer(rendererRef)`**
- **`GetModuleInputValues(moduleRef)`**, **`GetModuleSchema(moduleRef)`**,
  **`RemoveModule(moduleRef)`**
- **`GetStackInputData(stackInputRef)`**,
  **`SetStackInputData(stackInputRef, inputData: InstancedValue)`**
- `AddUserVariables(system, variablesToAdd: [{name, type, description, defaultValue}])`
- `RemoveUserVariables(system, variablesToRemove: [{name, type}])`
- `ApplyStackIssueFix(system, issueId, fixId) -> {applyResult: {bApplied}, postFixIssues}`

- `GetEmitterTopology(emitterRef)`: structure and input names (31 KB for SimpleSpriteBurst, 61 KB
  for OmnidirectionalBurst). `GetEmitterInputValues(emitterRef)`: a list of
  `{moduleName, inputs: [{name, value}]}` (24 and 49 KB). Return only the names from the script:
  `[(m["moduleName"], [i["name"] for i in m["inputs"]]) for m in values]`.

Assets (the seven arguments are all required; 5.8 has `moduleUsageBitmask` instead of
`supportedUsages`):

- `FindNiagaraScripts(folderPath, name, usages: [], visibilities: [], supportedUsages: [], bRecursive, bIncludeDeprecated)`.
  An empty list sets no filter, except empty `visibilities`, which means Library. Run:
  `folderPath="/Niagara/Modules", name="Curl", usages=[], visibilities=[], supportedUsages=[], bRecursive=True, bIncludeDeprecated=False`.

Component: `SetVariable(component: Ref, variable: {name, type, value})`,
`GetVariable(component, var: {name, type})`, `GetUserVariables(component)`.

Dataflow: `ListDataflowTemplatesForAssetClass(className, bIncludeBlank?)`,
`CreateDataflowCompatibleAssetFromTemplate(className, name, path, templateId)`,
`GetGraphStructure(graph: Ref)`, `ListVariables(graph)`, `SetVariable(graph, name, value: str)`.

Results:

- `GetStackIssues`:
  `{issues: [{issueId, severity: Error|Warning|Info, shortDescription, fixes: [{fixId, description}], location}], numErrors, numWarnings, numInfos}`.
- `GetSystemCompileState`:
  `{aggregateStatus: Unknown|Dirty|Error|UpToDate|..., bHasErrors, bIsCompiling, scripts: [{scriptName, emitterName, lastCompileStatus, compileEvents}]}`.

## 3. Value shapes for SetStackInputData (all run)

```json
{"struct": {"refPath": "/Script/Niagara.NiagaraInt32"}, "value": {"value": 40}}
{"struct": {"refPath": "/Script/Niagara.NiagaraFloat"}, "value": {"value": 0.6}}
{"struct": {"refPath": "/Script/CoreUObject.LinearColor"}, "value": {"r": 4.0, "g": 1.2, "b": 0.2, "a": 1.0}}
{"struct": {"refPath": "/Script/NiagaraEditor.NiagaraExt_StackInputData_Enum"},
 "value": {"enum": {"refPath": "/Niagara/Enums/ENiagara_LifetimeMode.ENiagara_LifetimeMode"}, "enumName": "ENiagara_LifetimeMode::NewEnumerator0"}}
{"struct": {"refPath": "/Script/NiagaraEditor.NiagaraExt_StackInputData_Linked"},
 "value": {"linkedVariable": {"name": "User.Radius", "type": {"classStructOrEnum": {"refPath": "/Script/Niagara.NiagaraFloat"}}}}}
{"struct": {"refPath": "/Script/NiagaraEditor.NiagaraExt_StackInputData_HlslExpression"}, "value": {"hlslExpression": "0.4 + 0.2 * abs(sin(Engine.Time))"}}
```

`/Script/Niagara.NiagaraBool` takes `{"value": -1}` for true and `{"value": 0}` for false. When
unsure, read the current value with `GetStackInputData`: it has the same shape, with the enum asset
for an enum input. `NiagaraExt_StackInputData_Unsupported` in `GetModuleInputValues` marks an
inactive input.

## 4. The rule that saves an edit: retry a call that did not run

While shaders compile or a level opens, 5.9 answers any tool with "Not run: the Unreal Editor is
running a slow task, which blocks editor tools. This call made no changes." This comes right after
most Niagara edits. A missed `SaveAsset` or link then looks like a finished step. Check every answer
for that text, wait one second, send the same call again (1.5 to 4 s here).

## 5. Recipes as `execute_python` scripts

`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` runs a script with
`await call_tool("<toolset>.<Tool>", arg=value)` and returns its last expression. A refused call
raises, and `try` catches it. Results are dicts and lists with the keys above; a missing key raises
even through `.get`. Each script starts from an empty namespace, so put this prelude on top of each:

```python
# prelude
import asyncio, json, unreal
SYSTEM = "NiagaraToolsets.NiagaraToolset_System."
LEVEL = "EditorToolset.LevelToolset."
NS = {"refPath": "/Game/VFX/Batch/NS_Batch.NS_Batch"}
FLOAT = {"refPath": "/Script/Niagara.NiagaraFloat"}

async def call(tool, **args):
    for _ in range(120):                       # section 4: a slow task refuses the call, unchanged
        try:
            result = await call_tool(tool, **args)
            break
        except Exception as exc:
            if "slow task" not in str(exc) and "in flight" not in str(exc):
                raise                          # "in flight": the compile started again after compiled()
            await asyncio.sleep(1)
    else:
        raise RuntimeError("the editor stayed busy: " + tool)
    if tool.startswith(tuple(SYSTEM + verb for verb in ("Add", "Apply", "Remove", "Set"))):
        await compiled()                       # an edit made during a compile may never compile (section 6)
    return result

async def compiled():
    while (await call(SYSTEM + "GetSystemCompileState", system=NS))["bIsCompiling"]:
        await asyncio.sleep(0.5)
    return await call(SYSTEM + "GetSystemCompileState", system=NS)

async def save():                              # a system with an error never reaches the disk
    state = await compiled()
    issues = (await call(SYSTEM + "GetStackIssues", system=NS))["issues"]
    errors = [i["shortDescription"] for i in issues if i["severity"] == "Error"]
    if errors or state["bHasErrors"] or "UpToDate" not in state["aggregateStatus"]:
        raise RuntimeError("not saved: %s %s" % (state["aggregateStatus"], errors))
    await call("EditorToolset.AssetToolset.SaveAsset", assetPath=NS["refPath"].split(".")[0])
    return state

def at(emitter, script=None, module=None, *names, **extra):
    ref = {"system": NS, "emitterName": emitter, **extra}
    if script:
        ref.update(scriptName=script, moduleName=module)
    if names:
        ref["inputNameStack"] = list(names)
    return ref

async def put(ref, struct, value):
    return await call(SYSTEM + "SetStackInputData", stackInputRef=ref,
                      inputData={"struct": {"refPath": struct}, "value": value})
```

**R1. System from a template, an emitter, a Light renderer; GPU breaks it; fix from the stack.**

```python
# script: R1
T = "/Niagara/DefaultAssets/Templates/"
await call(SYSTEM + "CreateNiagaraSystem", assetName="NS_Batch", assetPath="/Game/VFX/Batch",
           templateSystem={"refPath": T + "Systems/RadialBurst.RadialBurst"})
await call(SYSTEM + "AddEmitter", system=NS, emitterName="Sparks",
           templateEmitter={"refPath": T + "Emitters/Fountain.Fountain"})
light = await call(SYSTEM + "AddRenderer", newRendererLocation=at("Sparks"),
                   rendererClass={"refPath": "/Script/Niagara.NiagaraLightRendererProperties"})
await call(SYSTEM + "SetRendererData", rendererRef=at("Sparks", rendererIndex=light["rendererIndex"]),
           rendererData={"propertyValues": json.dumps({"RadiusScale": 0.5})})
await call(SYSTEM + "SetEmitterData", emitterRef=at("Sparks"),
           emitterData={"propertyValues": json.dumps({"SimTarget": "GPUComputeSim"})})
await compiled()
issues = (await call(SYSTEM + "GetStackIssues", system=NS))["issues"]
error = [i for i in issues if i["severity"] == "Error" and i["fixes"]][0]
fix = await call(SYSTEM + "ApplyStackIssueFix", system=NS, issueId=error["issueId"],
                 fixId=error["fixes"][0]["fixId"])
await compiled()
summary = await call(SYSTEM + "GetSystemSummary", system=NS)
{"error": error["shortDescription"], "errors_left": fix["postFixIssues"]["numErrors"],
 "emitters": {e["emitterName"]: e["simTarget"] for e in summary["emitters"]}}
```

RadialBurst brings RibbonTrailFollower, OmnidirectionalBurst and Ribbon_Trail_Leader. The fix is
"Change Sim Target to CPUSim": a Light renderer does not run on a GPU emitter.

**R2. Inputs (switch first), a User parameter, a link, the save.**

```python
# script: R2
SPAWN, INIT = "ParticleSpawnScript", "InitializeParticle"
await put(at("OmnidirectionalBurst", "EmitterUpdateScript", "SpawnBurst_Instantaneous", "Spawn Count"),
          "/Script/Niagara.NiagaraInt32", {"value": 40})
mode = at("Sparks", SPAWN, INIT, "Lifetime Mode")
enum = (await call(SYSTEM + "GetStackInputData", stackInputRef=mode))["value"]["enum"]
await put(mode, "/Script/NiagaraEditor.NiagaraExt_StackInputData_Enum",
          {"enum": enum, "enumName": "ENiagara_LifetimeMode::NewEnumerator0"})   # Direct Set
await put(at("Sparks", SPAWN, INIT, "Lifetime"), FLOAT["refPath"], {"value": 0.6})
await put(at("Sparks", SPAWN, INIT, "Color"), "/Script/CoreUObject.LinearColor",
          {"r": 4.0, "g": 1.2, "b": 0.2, "a": 1.0})
kind = {"classStructOrEnum": FLOAT}
await call(SYSTEM + "AddUserVariables", system=NS, variablesToAdd=[
    {"name": "Radius", "type": kind, "description": "damage radius, cm",
     "defaultValue": {"struct": FLOAT, "value": {"value": 300.0}}}])
radius = at("OmnidirectionalBurst", SPAWN, "ShapeLocation", "Sphere Radius")
await put(radius, "/Script/NiagaraEditor.NiagaraExt_StackInputData_Linked",
          {"linkedVariable": {"name": "User.Radius", "type": kind}})
state = await save()                           # raises instead of saving an error
link = await call(SYSTEM + "GetStackInputData", stackInputRef=radius)
users = await call(SYSTEM + "GetUserVariables", system=NS)
{"status": state["aggregateStatus"], "link": link["value"]["linkedVariable"]["name"],
 "users": [u["name"] for u in users["userVariables"]]}
```

Refusals seen: "Refusing to set input 'Lifetime': input is hidden by static-switch / conditional
logic" before the switch; "Type mismatch for input 'Lifetime': expected 'NiagaraFloat' but got
'NiagaraInt32'".

**A looping effect: modules and renderers.** Calls of a campfire built on 5.9.0, on R1's system:

```python
# script: R2b
await put({"system": NS, "scriptName": "SystemUpdateScript", "moduleName": "SystemState",
           "inputNameStack": ["Loop Behavior"]},             # RadialBurst runs Once: Infinite here
          "/Script/NiagaraEditor.NiagaraExt_StackInputData_Enum",
          {"enum": {"refPath": "/Niagara/Enums/ENiagara_EmitterStateOptions.ENiagara_EmitterStateOptions"},
           "enumName": "ENiagara_EmitterStateOptions::NewEnumerator0"})
await call(SYSTEM + "AddModule", moduleLocationRef=at("Sparks", scriptName="ParticleUpdateScript"),
           moduleAsset={"refPath": "/Niagara/Modules/Update/Forces/V2/CurlNoiseForce.CurlNoiseForce"})
await call(SYSTEM + "SetRendererData", rendererRef=at("Sparks", rendererIndex=0),
           rendererData={"propertyValues": json.dumps(
               {"Material": "/Game/VFX/MI_Spark.MI_Spark", "Alignment": "VelocityAligned"})})
```

- **A one-shot needs two loop settings.** An emitter from the Fountain template loops by itself: a
  burst with `SystemState` on Once fired again after 2.2 s. Set `Loop Behavior` on the module
  `EmitterState` (`EmitterUpdateScript`) of every emitter to `NewEnumerator1`, "Once". A capture at
  4 to 5 s shows whether it ended.
- A particle light takes its brightness from the particle color. In a dark level a campfire light
  lit the ground only with the color multiplied by about 1,500, in an expression that also reads a
  User parameter: `float4(User.FlameColor.rgb * 1500.0, 1.0)`.
- `AddModule` appends to the stack. A force then lands after the solver: "The module has unmet
  dependencies." Apply the fix that `GetStackIssues` offers, as in R1.
- A `ScaleSpriteSize` module added this way starts in Uniform Curve mode, which hides the constant
  inputs: set `Scale Sprite Size Mode` first. Uniform mode (`NewEnumerator0`) takes
  `Uniform Scale Factor`.
- An enum's names: `NiagaraToolsets.NiagaraToolset_Info.UEnum_Info` with
  `enum={"refPath": "/Niagara/Enums/ENiagara_SizeScaleMode.ENiagara_SizeScaleMode"}`. For an input
  already in the stack, read the path from `GetStackInputData`.
- `ApplyStackIssueFix` can refuse an id that `GetStackIssues` has just listed ("No stack issue with
  IssueId"). Read the issues again: the fix before it may have cleared that one.
- Random speed in an expression: `lerp(200.0, 600.0, rand(1.0))`.
- Stack issues of severity Info named "Version upgrade note" come with Epic's template modules and
  offer no fix. Errors and warnings are what must be 0.

**R3. System properties, then an Effect Type with caps.**

```python
# script: R3
import ue_vfx as V                             # put the skill's and the lead's scripts/ on sys.path first
effect_type, log = V.create_effect_type("/Game/VFX/Batch/NET_Batch", "NET_OneShot")
async def system_data(**values):
    await call(SYSTEM + "SetSystemData", system=NS, systemData={"propertyValues": json.dumps(values)})
await system_data(bFixedBounds=True, MaxPoolSize=15, bRequireCurrentFrameData=False,
                  EffectType="/Game/VFX/Batch/NET_Batch.NET_Batch")
await system_data(FixedBounds={"min": {"x": -400, "y": -400, "z": -50},      # a second call, see below
                               "max": {"x": 400, "y": 400, "z": 400}, "isValid": True})
await save()
caps = await call("EditorToolset.ObjectToolset.GetProperties", instance=effect_type,
                  properties=["UpdateFrequency", "CullReaction", "SystemScalabilitySettings"])
data = json.loads((await call(SYSTEM + "GetSystemData", system=NS))["propertyValues"])
{"log": log, "caps": json.loads(caps), "bounds": data["FixedBounds"], "pool": data["MaxPoolSize"]}
```

- `bFixedBounds` and `FixedBounds` in one call fail: "'FixedBounds' is disabled by its EditCondition
  (bFixedBounds)". The other keys of that call are applied all the same. Use two calls.
- The caps entry takes `platforms.qualityLevelMask`, `bCullByDistance`, `maxDistance`,
  `bCullMaxInstanceCount`, `maxInstances`, `bCullPerSystemMaxInstanceCount`, `maxSystemInstances`.
- Effect Types are shared: list the existing ones and ask before creating one. Unattended, assign an
  existing type or report that none fits.
- Epic ships four in `/NiagaraToolsets/Templates/EffectType/`. `NET_Environment_Burst` and
  `NET_Gameplay_Burst`: SpawnOnly, DeactivateImmediate. `NET_Environment_Looping`: High,
  PauseResume. `NET_Gameplay_Looping`: Continuous, PauseResume.
- `NET_Environment_Looping` and `NET_Gameplay_Burst` scale the spawn count by 1, 0.8, 0.6 and 0.3 at
  `sg.EffectsQuality` 3, 2, 1 and 0 (5.9.0: a burst of 90 sparks gave 90, 72, 54 and 27). They set
  no instance cap.
- That plugin is Experimental and off by default. Copy the type into the project with
  `AssetToolset.Duplicate(path, newPath)` and assign the copy, so the shipped system does not depend
  on the plugin.

**R4. Place it, drive it from the level, read it back.**

```python
# script: R4
await call(LEVEL + "CreateLevel", levelPath="/Game/Maps/L_BatchReview")       # opens the new level
actor = await call(LEVEL + "AddToSceneFromAsset", assetPath="/Game/VFX/Batch/NS_Batch", name="FX_Batch",
                   xform={"translation": {"x": 0, "y": 0, "z": 100},
                          "rotation": {"pitch": 0, "yaw": 0, "roll": 0}, "scale3D": {"x": 1, "y": 1, "z": 1}})
component = (await call("EditorToolset.ActorToolset.GetComponents", actor=actor,
                        componentType={"refPath": "/Script/Niagara.NiagaraComponent"}))[0]
kind = {"classStructOrEnum": FLOAT}
await call("NiagaraToolsets.NiagaraToolset_Component.SetVariable", component=component,
           variable={"name": "User.Radius", "type": kind, "value": {"struct": FLOAT, "value": {"value": 450.0}}})
seen = await call("NiagaraToolsets.NiagaraToolset_Component.GetUserVariables", component=component)
await call(LEVEL + "SaveCurrentLevel")
[(v["name"], v["value"]["value"]) for v in seen]
```

A typo (`User.Radiuss`) or an Int32 sent to the float `Radius` is accepted without an error and adds
a stray override the effect never reads: compare the list with the system's own.
`LevelToolset.FindActors {"filter": {"name": "FX_Batch"}}` returns records whose path is
`actorPath`, not `refPath`.

**R5. Geometry Collection from a Dataflow template.**

```python
# script: R5
DF = "DataflowAgent.DataflowAgentToolset."
await call(DF + "CreateDataflowCompatibleAssetFromTemplate", className="GeometryCollection",
           name="GC_Batch", path="/Game/VFX/Batch", templateId="/GeometryCollectionPlugin/"
           "DataflowTemplates/DF_GC_Template_StaticMesh.DF_GC_Template_StaticMesh")
graph = {"refPath": "/Game/VFX/Batch/GC_Batch.GC_Batch:EmbeddedDataflow"}
await call(DF + "SetVariable", graph=graph, name="SourceStaticMesh",
           value="/Engine/BasicShapes/Cylinder.Cylinder")
await call("EditorToolset.AssetToolset.SaveAsset", assetPath="/Game/VFX/Batch/GC_Batch")
json.loads(await call(DF + "ListVariables", graph=graph))
```

Templates for GeometryCollection: Blank, DF_GC_Template_Source, DF_GC_Template_StaticMesh. The new
asset has Nanite off, the user-defined damage model and thresholds [500000, 50000, 5000]: run
`ue_vfx.harden_gc` before shipping.

**R6. Prove that compile errors show, on a copy.** A plain value written afterwards does not bring
back the expression or link that an input held, so never break the real system.

```python
# script: R6
source, copy = NS["refPath"].split(".")[0], "/Game/VFX/Batch/NS_CompileTest"
await call("EditorToolset.AssetToolset.Duplicate", path=source, newPath=copy)
NS = {"refPath": copy + "." + copy.rsplit("/", 1)[1]}        # the prelude's functions now use the copy
await compiled()
await put(at("Sparks", "ParticleSpawnScript", "InitializeParticle", "Lifetime"),
          "/Script/NiagaraEditor.NiagaraExt_StackInputData_HlslExpression", {"hlslExpression": "this_is_not_hlsl(("})
bad = await compiled()
await call("EditorToolset.AssetToolset.Delete", path=copy)
{"status": bad["aggregateStatus"], "has_errors": bad["bHasErrors"],
 "events": [e["message"][:80] for s in bad["scripts"] for e in s["compileEvents"] if e["severity"] == "Error"][:1]}
```

Run on 5.9.0: "Error", true, and an event starting "The Vector VM compile failed".

**R7. Cvars.** `Engine.ConsoleSubsystem.SearchCVars {"name": "fx.Budget"}` matches part of a name;
`GetCVarValue` needs the exact one ("Console variable not found: X" otherwise). Read on 5.9.0:
`fx.Budget.Enabled` false, `fx.Budget.EnabledInEditor` false, `fx.Budget.GameThread` 2,
`fx.Budget.AdjustedUsageDecayRate` 0.1, `fx.Niagara.QualityLevel` 3,
`r.HeterogeneousVolumes.Allowed` 1 (there is no `.Allow`), `t.OverrideFPS` 0.
`SearchConsoleCommands {"name": "fx.Niagara.Debug"}` lists `.Hud`, `.KillSpawned`, `.PlaybackMode`,
`.PlaybackRate`, `.SpawnComponent`.

**R8. Fixed ages, from Python.** `R4` first, then:

```python
# script: R8
import ue_vfx as V
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
fx = [a for a in actors.get_all_level_actors() if a.get_actor_label() == "FX_Batch"][0]
sun = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500), unreal.Rotator(0, -50, 30))
camera = actors.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(-900, 0, 350), unreal.Rotator(0, -15, 0))
component = fx.get_component_by_class(unreal.NiagaraComponent)
done = []
V.run_on_ticker(V.capture_ages(component, [0.05, 0.15, 0.4, 0.8], OUT, 1280, 720, camera=camera), done.append)
while not done:
    await asyncio.sleep(0.3)
str(done[0])
```

`OUT` is an absolute folder. `done[0]` holds the files, or the exception. Each age restarts the
system, and an emitter without determinism draws new random particles at each restart. A difference
between two frames then does not prove motion. Two ways to prove it:

- `capture_ages(..., restart=False)`: one run stepped forward through rising ages (run on 5.9.0: the
  particle counts follow the ages, and a seeded system gives the same counts as with restarts).
- `SetEmitterData` with `{"bDeterminism": true, "RandomSeed": 7}` on every emitter, then the ages.

`particles` in the result counts live particles per emitter and age (`ue_vfx.live_particles`, run on
5.9.0). It reads a NiagaraSimCache, which is empty while the component is paused and in the tick
that spawned it: count before the pause, one tick after the spawn.

Two ways to get an empty picture while the particles are there (5.9.0). `capture_ages` handles both;
a capture of your own has to:

- **The first picture after a level opens shows no sprites.** More ticks, a shader wait or a
  pipeline wait before it did not help. Take one picture, drop it, take it again.
- **A quality change and a restart in the same tick.** The picture is empty. Let two ticks pass
  after `sg.EffectsQuality`, then call `reinitialize_system`.

So compare each picture with `particles`: a count above 0 and no sprite is a failed capture, not a
broken effect.

Then open the frames and run `ue_review.image_checks`: it flags sparks over an empty black level as
blank, so light the review level and give it a background. After opening the level or changing a
light, run `ue_review.redraw(150, done_file)` and wait for the file before this recipe: an idle
offscreen editor keeps the old lighting. For clean plates run the same ages again with `hide=True`.

**R9. One frame through MCP.** `SceneCaptureToolset.SceneCaptureToolset.Capture` renders a camera
given as `{location, rotation, fOV}`, but does not run the effect. In the offscreen editor a placed
system stayed at age 0 (bounds 1 x 1 x 1) after `activate` and with the viewport set to real time.
Step it first: `reinitialize_system()`, `activate(True)`, `advance_simulation_by_time(0.4, 1 / 60)`,
`set_paused(True)`, then capture.

**R10. Contact sheet of a system, no level needed.** The 5.9 Python API has
`unreal.NiagaraBakerFunctionLibrary`; no MCP tool wraps it, so call it from `execute_python`.

```python
# script: R10
system = unreal.load_asset("/Game/VFX/Batch/NS_Batch")
sheet = unreal.NiagaraBakerFunctionLibrary.preview_niagara_system(
    system, start_seconds=0.05, end_seconds=1.0, num_frames=8,
    view=unreal.NiagaraSystemPreviewView.THREE_QUARTER, frame_size=256, output_directory=OUT)
{"ok": sheet.succeeded, "sheet": sheet.sheet_image_path, "warnings": [str(w) for w in sheet.warnings],
 "errors": [str(e) for e in sheet.errors],
 "coverage": [(round(f.time_seconds, 2), round(f.coverage, 3)) for f in sheet.frames]}
```

Open the sheet and look. Read `coverage` first: near 0 means nothing was visible.

- Start above 0: the frame at 0.0 s showed a developed effect, not the first one.
- Frames are over black and tone mapped: judge shape and motion there, never exposure or contrast.
- Emitters without Determinism differ on each call: do not diff two sheets.
- It is a quick look at a template or an edit. The scored review stays R8, in the game's light.

## 6. Traps

- `GetStackIssues` during a compile fails: wait for `bIsCompiling` false. It works in an editor with
  no window. In a commandlet both `GetSystemCompileState` and `GetStackIssues` returned a pending
  object and no result (run on 5.9.0).
- **Wait for the compile after every edit, before the next one.** An edit made while the system
  still compiles may never compile itself: a broken expression then stays UpToDate and is saved
  (5.9.0). `save()` cannot see that case.
  - Seen after a plain value, an expression, an enum or bool switch, `AddModule` and
    `SetEmitterData`. Not after a link, `AddUserVariables`, `AddEmitter` or `RemoveEmitter`.
  - The prelude's `call` waits after every tool of the System toolset that edits. An edit through
    `call_tool` directly has no such wait.
  - Already stuck: write a plain value, wait, write the edit again (Error, 3 of 3).
- Right after an edit that does compile, the first read still says UpToDate, with `bIsCompiling`
  true. Never read `aggregateStatus` alone.
- A value and the toggle that enables it need two calls, toggle first. "Disabled by its
  EditCondition" was seen on these:
  - `FixedBounds`: set `bFixedBounds` true first;
  - `DefaultExponent` of a Light renderer: set `bUseInverseSquaredFalloff` false first;
  - "Scale RGB" of ScaleColor in SimpleSpriteBurst: set the bool input `ScaleRGB` first.
- `smoothstep` does not compile in a CPU expression ("VM does not have a valid operation for float
  smoothstep"). A linear ramp does: `1.0 - saturate((Particles.NormalizedAge - 0.5) / 0.5)`.
- The velocity cone of OmnidirectionalBurst points along X, not up: AddVelocity is "From Point" by
  default, and after a switch to "In Cone" its `Cone Axis` reads (1, 0, 0). Set (0, 0, 1) for up.
  Fountain already has (0, 0, 1).
- `GetUserVariables` can list the parameters in another order after a reload: compare by name.
- An old argument name is refused with the valid ones: "unrecognized parameter(s) [renderer]. Valid
  parameters: [rendererData, rendererRef]".
- A GPU emitter with dynamic bounds gives a stack Warning without a fix: set fixed bounds.
- `simulationStage` in a StackRef addresses modules inside a simulation stage [not yet run].

## 7. When Python or a commandlet is the better channel

- `ue_vfx.niagara_tool("GetSystemData", system)` calls the same toolset class from editor Python
  without the server. Use it for batches: one Effect Type on 40 systems, `audit_niagara`.
- Plain editor Python cannot read the stack: modules, inputs and renderer settings come only from
  the toolset (5.8.3 record).
- Geometry Collection hardening (Nanite, removal, damage model, root proxy): `ue_vfx.harden_gc`.
- Commandlet jobs do not start MCP. Engine template folders stay invisible there until
  `ue_vfx.scan_paths` runs (run on 5.9.0).
