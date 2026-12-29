# Performance through Epic's Unreal MCP (5.9)

Read this before calling a toolset for performance work: it gives the calls and argument shapes, so
`describe_toolsets` is not needed. "Run on 5.9.0" means executed through `ue_mcp.Mcp` against an
offscreen editor (macOS, Apple silicon) on a level built to be slow: 1,600 movable cubes, 60 movable
261k-triangle spheres with one LOD, 48 shadowed point lights with a 30 m radius, and a 4096 px
uncompressed texture with no mips that never streams. On a 5.8 editor read
[`mcp-performance-5.8.md`](mcp-performance-5.8.md): other tool names, other arguments.

## 1. What goes where

| Task                                                   | Channel                                                            |
| ------------------------------------------------------ | ------------------------------------------------------------------ |
| Read or set a cvar, run a console command              | `Engine.ConsoleSubsystem` (R1)                                     |
| Change a project setting (ini)                         | `ConfigSettingsToolset` (R2)                                       |
| Audit and fix mobility, lights, merges, LODs, textures | one `execute_python` script each (R3 to R8)                        |
| Run an automation test                                 | `AutomationTestToolset` (R9)                                       |
| Triage frame, GPU and memory in the open editor        | `PerfToolset` (section 4)                                          |
| Read a CSV profile                                     | `PerfToolset.CsvProfilerToolset` or, without an editor, `ue_perf`  |
| Measure for a budget or a proof                        | not MCP: a separate `-game` or packaged run (section 5)            |
| Read a trace                                           | `ue_perf.insights_export`, or `UnrealInsightsMCP` (section 5)      |
| Whole-project audit with estimates and owners          | `ue_perf.perf_audit_level`, `perf_audit_assets`, `change_requests` |

An editor number is never a budget number: the editor's own panels, windows and debug paths are in
it. Use it to rank suspects, then capture.

## 2. Prelude and single calls

`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` runs a script with
`await call_tool("<toolset>.<Tool>", arg=value)` and returns its last expression. Each script starts
from an empty namespace: put this prelude on top of each recipe.

```python
# prelude
import asyncio, json, unreal
LEVEL, OBJECT = "EditorToolset.LevelToolset.", "EditorToolset.ObjectToolset."
MESH, ASSET = "EditorToolset.StaticMeshToolset.", "EditorToolset.AssetToolset."

async def call(tool, **args):
    for _ in range(120):                 # while shaders compile the editor refuses calls, unchanged
        try:
            return await call_tool(tool, **args)
        except Exception as exc:
            if "slow task" not in str(exc):
                raise
            await asyncio.sleep(1)
    raise RuntimeError("the editor stayed busy: " + tool)

async def props(path, *names):
    return json.loads(await call(OBJECT + "GetProperties", instance={"refPath": path}, properties=list(names)))

async def put(path, **values):
    return await call(OBJECT + "SetProperties", instance={"refPath": path}, values=json.dumps(values))

async def find(**filters):               # records with actorPath, not refPath
    return [a["actorPath"] for a in await call(LEVEL + "FindActors", filter=filters)]
```

- `GetProperties` returns JSON text with PascalCase names (`Mobility`, `CastShadows`);
  `SetProperties` takes the same names as JSON text.
- `Engine.LogSubsystem.GetLogEntries {"pattern": "Hitch", "maxEntries": 20}`: a regular expression
  over the log. `logCategory` is optional.
- `SearchCVars` matches part of a name and returns `{cvar: {help, value}}`; `GetCVarValue` needs the
  exact name. Commands (`ProfileGPU`, `snapshothitches`, `r.RHISetGPUCaptureOptions`) are in
  `SearchConsoleCommands`, never in `SearchCVars`.

## 3. Recipes

Paths and tags are the test level's: change them. Fix scripts save what they changed, so take the
before capture first.

**R1. Do the cvars exist, and what are they set to?**

```python
# script: R1
NAMES = ["r.ShaderPrint", "r.Shadow.Virtual.Stats.Visible", "r.GPUCsvStatsEnabled",
         "r.DynamicGlobalIlluminationMethod", "r.ReflectionMethod", "t.HitchFrameTimeThreshold"]
values = {}
for name in NAMES:
    try:
        values[name] = await call("Engine.ConsoleSubsystem.GetCVarValue", name=name)
    except Exception as exc:
        if "variable not found" not in str(exc):
            raise                        # a busy editor or a lost connection says nothing about the name
        values[name] = None              # fix this name before it goes into a capture command
values
```

Run on 5.9.0: 0, false, 0, 0, 2 and 60 in that test project.

**R2. Read, set and read back a project setting.**

```python
# script: R2
CONFIG = "ConfigSettingsToolset.ConfigSettingsToolset."
SECTION = {"containerName": "Project", "categoryName": "Engine", "sectionName": "Physics"}
async def get():
    return await call(CONFIG + "GetSectionPropertyValues", propertyNames=["defaultShapeComplexity"], **SECTION)
before = await get()
ok = await call(CONFIG + "SetSectionProperties", **SECTION,
                propertiesJson=json.dumps({"defaultShapeComplexity": "CTF_UseSimpleAsComplex"}))
{"before": before, "set": ok, "after": await get()}
```

Run on 5.9.0: the change is in `DefaultEngine.ini` at once.
`ConfigSettingsToolset.SearchSettings {"query": "shape complexity"}` finds the container, category,
section and property names.

**R3. Audit the open level (read only).**

```python
# script: R3
out = {"static_mesh_actors": 0, "not_static": 0, "meshes": {}, "lights": 0, "shadowed": 0, "over_10_m": 0}
for actor in await find(actorType={"refPath": "/Script/Engine.StaticMeshActor"}):
    p = await props(actor + ".StaticMeshComponent0", "Mobility", "StaticMesh")
    out["static_mesh_actors"] += 1
    out["not_static"] += p["Mobility"] != "Static"
    path = (p["StaticMesh"] or {}).get("refPath")
    if path and path not in out["meshes"]:
        mesh = {"refPath": path}
        out["meshes"][path] = {"lods": await call(MESH + "GetLodCount", mesh=mesh),
                               "triangles": await call(MESH + "GetTriangleCount", mesh=mesh, lodIndex=0),
                               "nanite": await call(MESH + "IsNaniteMesh", mesh=mesh)}
for actor in await find(actorType={"refPath": "/Script/Engine.PointLight"}):
    p = await props(actor + ".LightComponent0", "CastShadows", "AttenuationRadius")
    out["lights"] += 1
    out["shadowed"] += bool(p["CastShadows"])
    out["over_10_m"] += p["AttenuationRadius"] > 1000
out
```

Run on 5.9.0 in 0.3 s for about 1,700 actors (1,660 not Static, 48 shadowed lights over 10 m, a
261,120-triangle mesh with one LOD). On a Nanite mesh `GetTriangleCount` reads the fallback mesh,
not the source: 256 for that same mesh. The 5.9 import had turned Nanite on by itself.

**R4. Set Mobility to Static on actors nothing moves.**

```python
# script: R4
TAGS = ["PerfCube", "PerfDense"]         # checked: neither Sequencer nor a Blueprint moves them
done, failed = 0, []
for tag in TAGS:
    for actor in await find(tag=tag):
        if await put(actor + ".StaticMeshComponent0", Mobility="Static"):
            done += 1
        else:
            failed.append(actor)
{"static": done, "failed": failed[:5], "saved": await call(LEVEL + "SaveCurrentLevel")}
```

Run on 5.9.0: 1,660 actors in 1.3 s, none failed. `SaveCurrentLevel` returns null, not true.

**R5. Tighten light radii, keep shadows on the lights the owner chose.**

```python
# script: R5
ROOT = "/Game/Perf/L_Heavy.L_Heavy:PersistentLevel."
KEEP = {ROOT + "PointLight_%d" % i for i in (0, 8, 16, 24, 32, 40)}   # the lighting owner's answer
lights = await find(actorType={"refPath": "/Script/Engine.PointLight"})
if not KEEP <= set(lights):
    raise RuntimeError("not in this level: %s" % sorted(KEEP - set(lights)))
done, failed, shadowed = 0, [], 0
for actor in lights:
    light = actor + ".LightComponent0"
    if await put(light, AttenuationRadius=1200, **({} if actor in KEEP else {"CastShadows": False})):
        done += 1
    else:
        failed.append(actor)
    shadowed += (await props(light, "CastShadows"))["CastShadows"]
{"lights": len(lights), "changed": done, "failed": failed[:5], "shadowed": shadowed,
 "saved": await call(LEVEL + "SaveCurrentLevel")}
```

Run on 5.9.0: 48 lights changed, none failed, only the six in `KEEP` shadowed. With an unknown name
in `KEEP` it stopped before any change.

Which lights keep shadows is the lighting owner's call: send the change request with the `actorPath`
of each light, then put the answer in `KEEP`. Unattended with no answer, report the list and change
no light.

**R6. Merge many small actors into one.**

```python
# script: R6
cubes = [{"refPath": path} for path in await find(tag="PerfCube")]
merged = await call(LEVEL + "MergeActors", actors=cubes, outputPath="/Game/Perf/CubesOut",
                    name="CubesMerged", bDestroySourceActors=True)
p = await props(merged["refPath"] + ".StaticMeshComponent0", "StaticMesh", "Mobility")
mesh = p["StaticMesh"]["refPath"]
await call(ASSET + "SaveAsset", assetPath=mesh.split(".")[0])
{"from": len(cubes), "mesh": mesh, "mobility": p["Mobility"], "left": len(await find(tag="PerfCube")),
 "triangles": await call(MESH + "GetTriangleCount", mesh={"refPath": mesh}, lodIndex=0),
 "saved": await call(LEVEL + "SaveCurrentLevel")}
```

Run on 5.9.0: 1,600 actors to 1 in 1.4 s. The asset is `SM_` plus the last part of `outputPath`, not
`name`: read the path back. One merged mesh is drawn whole when any part is visible: merge what is
seen together, or use instances (world-building owns that choice).

**R7. LODs with explicit screen sizes.**

```python
# script: R7
mesh = {"refPath": "/Game/Perf/Mesh/SM_Dense.SM_Dense"}
lods = await call(MESH + "GenerateLods", mesh=mesh, trianglePercents=[0.5, 0.25, 0.1])
auto = await call(MESH + "GetLodThresholds", mesh=mesh)
await call(MESH + "SetLodThresholds", mesh=mesh, thresholds=[1.0, 0.5, 0.25, 0.1])
await call(ASSET + "SaveAsset", assetPath="/Game/Perf/Mesh/SM_Dense")
{"lods": lods, "auto": auto, "now": await call(MESH + "GetLodThresholds", mesh=mesh),
 "triangles": [await call(MESH + "GetTriangleCount", mesh=mesh, lodIndex=i) for i in range(4)]}
```

Run on 5.9.0: 261,120, 130,560, 65,280 and 26,112 triangles, 75 s. The automatic screen sizes were
2, 1.78, 1.77 and 1.76, so the last LOD shows almost at once: always set them. For a mesh that
should be Nanite, `SetNaniteEnabled {"mesh", "bEnabled"}` is the other answer.

**R8. Find and fix costly texture settings.**

```python
# script: R8
ROOT, MAX = "/Game/Perf", 2048
RAW = ("TC_EditorIcon", "TC_HDR", "TC_VectorDisplacementmap", "TC_HDR_F32")
async def findings(path):                # {finding: the one setting that answers it}
    p = await props(path, "CompressionSettings", "SRGB", "MipGenSettings", "NeverStream", "LODGroup")
    size = unreal.load_asset(path).blueprint_get_built_texture_size()     # after MaxTextureSize
    color = p["CompressionSettings"] == "TC_EditorIcon" and p["SRGB"]     # not a normal map, mask or HDR
    if p["LODGroup"] == "TEXTUREGROUP_UI":
        return {}
    return {name: fix for name, bad, fix in (
        ("oversized", max(size.x, size.y) > MAX, {"MaxTextureSize": MAX}),
        ("uncompressed", p["CompressionSettings"] in RAW, {"CompressionSettings": "TC_Default"} if color else {}),
        ("no_mips", p["MipGenSettings"] == "TMGS_NoMipmaps", {"MipGenSettings": "TMGS_FromTextureGroup"}),
        ("never_streamed", p["NeverStream"], {"NeverStream": False})) if bad}
out = {}
for package in await call(ASSET + "FindAssets", filter={
        "assetType": {"refPath": "/Script/Engine.Texture2D"}, "folderPath": ROOT, "bRecursive": True}):
    path = package if "." in package else package + "." + package.rsplit("/", 1)[1]
    before = await findings(path)
    values = {key: value for fix in before.values() for key, value in fix.items()}
    if values:
        await put(path, **values)
        await call(ASSET + "SaveAsset", assetPath=path.split(".")[0])
    out[path] = {"before": list(before), "after": list(await findings(path))}
out
```

Run on 5.9.0: the test texture had all four findings, then none. A normal map kept `TC_Normalmap`,
and a mask and an HDR texture kept their format: they are still reported as `uncompressed`. Do not
use `TextureToolset.GetSize` right after an edit: while the texture rebuilds it returns the size of
the default texture, so an oversized one passes.

Each finding changes only its own setting. `TC_Default` goes on sRGB color only: it is wrong for
normal maps, masks and HDR. Those keep `uncompressed` in `after`: the materials owner chooses their
format.

**R9. Run an automation test.** `AutomationTestToolset`: `DiscoverTests`, then
`ListTests {"nameFilter": "FrameRate", "limit": 5}`, then `RunTests {"testNames": [...]}`. The
answer holds passed, failed and one record per test. One engine test ran on 5.9.0. `RunTests` blocks
the editor until it ends.

## 4. PerfToolset (Experimental plugin, 5.9)

Toolset names: `PerfToolset.StatsToolset`, `.GpuProfilerToolset`, `.CsvProfilerToolset`,
`.MemoryToolset` (check with `list_toolsets`). All of these ran on 5.9.0:

- `GetFrameTimings`: frame, game, render, RHI and GPU ms of the last frame. One reading proves
  nothing: after a blocking call it showed a 5,619 ms game thread.
- `GetFrameTree`: the CPU scopes of a frame, nested, with inclusive and exclusive ms.
- `ListStatGroups`, then `GetStatCounters {"groupName": "STATGROUP_SceneRendering"}`. The name
  without `STATGROUP_` returns an empty list, not an error.
- `GetProcessMemory`: used, peak and available bytes.
- `TriggerGPUProfile {"minInclusiveMs": 0.5}`: one frame's pass tree. Always pass the floor: without
  one, one frame is thousands of rows. On the heavy level it read 58 ms of Scene, 52 ms of it
  ShadowDepths, with each light named.
- `GetCsvInfo {"path"}`, `TopStats {"path", "count", "statNameFilter"}`,
  `ReduceStat {"path", "statNames"}` (average, p50, p90, p95, p99), `ReadStatValues`, `ListEvents`.
  The path starts at the project: `/Saved/Profiling/CSV/<file>.csv`. `TopStats` without a filter
  ranks memory counters first, since it sorts by raw value: ask for named stats.

Take a GPU profile from a `-game` run (section 5). An offscreen editor draws no level by itself: the
profile then held the editor interface only (6.9 ms, 6.7 of it the "Profile Data Visualizer" window
that an earlier profile had opened). `ue_review.redraw` did not help on 5.9.0: a profile fired just
before 10 redraw frames, and one 0.8 s after 150 frames had ended, were the interface again. A tree
without a `Scene` node is void.

## 5. Measure (separate processes)

```python
import ue_perf as P, ue_run
plan = P.capture_plan("budget", platform="mac", build="Development", csv_frames=500, trace=False,
                      settings_ini="/abs/run.ini")   # sg.* levels stay out of the user's saved settings
h = ue_run.launch_editor("/abs/Game.uproject", map="/Game/Perf/L_Heavy", mode="offscreen",
                         log_path="/abs/game.log", extra=["-game", "-windowed", "-ResX=1280", "-ResY=720"] + plan["args"])
h["process"].wait()
csv = P.csv_path_from_log(open("/abs/game.log", encoding="utf-8").read(), "<engine>/Engine/Binaries/Mac")
P.csv_step_table([("before", "/abs/before.csv"), ("after", csv)], tail=250)
```

Run on 5.9.0 (Mac, editor binary with `-game`, offscreen 1280 x 720, VSync off, median of the last
250 of 500 frames, shared machine: read ratios and counters):

| Step                    | Frame | Game | Render | GPU  | ShadowDepths | ShadowProjection | Instances | Non-streaming MB |
| ----------------------- | ----- | ---- | ------ | ---- | ------------ | ---------------- | --------- | ---------------- |
| before                  | 18.7  | 1.3  | 18.7   | 18.6 | 6.9          | 3.5              | 1,666     | 106.7            |
| R4 mobility Static      | 11.3  | 1.3  | 11.3   | 11.2 | 0.0          | 3.3              | 1,666     | 106.7            |
| R5 lights               | 8.4   | 1.0  | 8.4    | 7.1  | 0.0          | 0.6              | 1,666     | 106.7            |
| R6 merge                | 8.4   | 0.9  | 8.4    | 7.0  | 0.0          | 0.6              | 67        | 106.7            |
| R7 LODs and R8 textures | 8.5   | 1.1  | 8.4    | 6.4  | 0.0          | 0.5              | 67        | 42.7             |

From R5 on the frame stays near 8.3 ms (120 Hz) while the GPU still falls: read the stages, not the
frame. The 5.8.3 table was taken on another build of the level: do not compare the two engines.

`diagnose_bound` called the before frame "render" with the GPU over budget too. 12.6 ms of the
render thread was `EventWait/Visibility`: `P.csv_breakdown(csv)` lists the columns that say so.

**CSV in the open editor.** `CsvProfile Start` and `Stop` through `RunConsoleCommand` write to the
project's `Saved/Profiling/CSV`. Outside Play In Editor `GameThreadTime` is one frozen value (0 on
all 361 rows): `ue_perf.diagnose_bound` and `ue_stat.bound_by` list it as `stale` and give no
verdict.

**Traces.** `ue_perf.insights_export` turned a 300-frame trace into CSV with no window in 26 s, and
`analyze_trace` read it. 5.9 also ships `Engine/Binaries/Mac/UnrealInsightsMCP`, a stdio program
that opens no window (run on 5.9.0):

- One shot: `UnrealInsightsMCP file.utrace -summary`, or `-mode=Csv` for every event (88 MB for
  those 300 frames: write it to a file).
- As an MCP server (no arguments): `trace_open {"file_path", "include_gpu": true}`, then
  `call_tool {"toolset_name": "trace-cpu", "tool_name": "trace_overview", "arguments": {}}`.
  `toolset_name` is required. Also run: `trace_frame_summary`, `trace_hitch_analysis`,
  `trace_timing_summary`, and `trace_gpu_overview` in `trace-gpu`.
- Its default hitch and GPU budget is 33.3 ms. The first frame of a boot trace is always its worst
  hitch.

## 6. Traps

Run on 5.9.0 unless the line says otherwise.

- "running a slow task" means the call did not run: the prelude sends it again.
- `RunConsoleCommand` returns log category names, not the output: read the log.
- Plugin cvars (`a.Budget.*`) are found only with the plugin enabled. `SearchCVars` on an unknown
  name returns an empty result, not an error.
- Gone or never there on 5.9.0: `r.ShaderPrintEnable` (use `r.ShaderPrint`),
  `r.Nanite.ShowMeshDrawEvents`, `s.UnifiedTimeBudgetForStreaming.Enabled` (use
  `s.UseUnifiedTimeBudgetForStreaming`). `r.PSOPrecache.Validation` is not in the editor binary.
- `ProfileGPU` with no threshold wrote 26,412 rows for one frame: set
  `r.ProfileGPU.ThresholdPercent 1`. `r.ProfileGPU.TableFormatting 0` gives the short text layout,
  the only one with pipe waits. `ue_perf.parse_profilegpu` reads both.
- `-ExecCmds="ProfileGPU"` fires on frame 1, before the level settles (25 ms, against 18.6 ms
  later): trigger it at a waypoint.
- `RHI/DrawCalls`, `RHI/PrimitivesDrawn` and every `DrawCall/*` column read 0 on Metal: count with
  `GPUSceneInstanceCount`. `GPU/<pass>` columns need `r.GPUCsvStatsEnabled=1`.
- With the launcher editor binary and `-game` on a Mac, CSV files and hitch snapshots land in
  `~/Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling`, not in the project: the log
  names the file.
- A mesh that takes `GenerateLods` holds the editor for over a minute: no other call runs.
- A test that creates a world crashed a `-nullrhi` editor (run on 5.8.3, not yet run on 5.9).

Epic's in-editor NiagaraOptimization skill (`ToolsetRegistry.AgentSkillToolset`) covers the Niagara
authoring levers. Measurement, budgets and proof stay here.
