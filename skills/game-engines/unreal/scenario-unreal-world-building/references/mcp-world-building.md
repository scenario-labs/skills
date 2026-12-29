# World building through Epic's Unreal MCP toolsets on 5.9

Exact calls, read-backs and traps for levels, repeated geometry, landscapes and PCG on 5.9.0.
Recipes W1 to W7 ran as written on 5.9.0 (2026-12-28, offscreen editor on Apple silicon), in this
order, in one map. W8 is the short form of a graph that ran there. On 5.8 the toolsets are named
differently, scripts have no `unreal` module and landscapes have no API: use
[`mcp-world-building-5.8.md`](mcp-world-building-5.8.md) there.

How a call looks, references, errors and pictures: scenario-unreal-expert,
`references/mcp-toolsets.md` and `references/channels.md`.

## Batch in one script

Four or more calls in a row go in one
`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` call:
`{"script": {"content": "<the block below>", "language": "Python"}}`, or `ue_mcp.Mcp.python(code)`.

- `await call_tool("Toolset.Tool", argument=value)` returns the unwrapped value. A failed call
  raises, and `try` catches it. Actors made before the failure stay: read the level before running
  again.
- The last expression is the answer. Each call starts with empty names.
- The script has the full `unreal` module, so toolset calls and `ue_world` mix.
- Results that need editor ticks are read in the next call: navmesh, PCG started from Python, and
  traces against instanced meshes right after a map or its actors load (procedures P7c).
- Transforms are `{"translation", "rotation": {"pitch", "yaw", "roll"}, "scale3D"}`, in cm and
  degrees.
- `/abs/skills/` and `/abs/in/` are placeholders for your folders.

## Intent map

Short names: LT `EditorToolset.LevelToolset`, AC `EditorToolset.ActorToolset`, OT
`EditorToolset.ObjectToolset`, PR `EditorToolset.PrimitiveToolset`, PCG `PCGToolset.PCGToolset`.

- **New or open level**: LT `CreateLevel(levelPath, bWorldPartition?)`, `LoadLevel(levelPath)`,
  `GetCurrentLevel()`, `SaveCurrentLevel()`. Open World template: `W.new_open_world_map(path)`.
- **Read the streaming grid**: `W.runtime_partitions()` (`unreal.WorldPartitionSubsystem`).
- **Place**: LT `AddToSceneFromClass(actorType, name, xform)`,
  `AddToSceneFromAsset(assetPath, name, xform)`, `CreateLevelInstance(levelPath, name, xform)`.
- **Repeat a mesh**: W2. Never N actors.
- **Walls, slabs, blocks**: PR `AddCube(actor, name, dimensions, localTransform)`, in cm.
- **Group and find**: AC `AddTag(actor, tag)`, LT `SetActorFolder(actor, folderPath)`,
  `FindActors(filter)`, `GetActorsInFolder` (W4).
- **Merge**: LT `MergeActors(actors, outputPath, name?, bDestroySourceActors?)`. `outputPath` is the
  whole asset path and `name` only the actor's label. The engine adds `SM_`: `/Game/M/SM_Wall` gives
  `SM_SM_Wall`, and a path ending in `/` gives an asset called `SM_`. Pass `/Game/M/Wall`, and read
  the mesh path back from the returned actor.
- **Data Layers**: LT `CreateDataLayerAsset(assetPath, bIsRuntime?)`,
  `AddActorsToDataLayer(actors, assetPath)`, `GetActorsInDataLayer(assetPath)`.
- **HLOD layers, streaming flags**: Python, `W.create_hlod_layer`, `W.set_streaming`.
- **Landscape**: no toolset. Python `unreal.LandscapeEditorSubsystem` (W5).
- **PCG**: PCG `CreateGraph`, `AddNode`, `ConnectNodePins`, `GetNodeInfo`, `SpawnGraphInstance`,
  `ExecuteGraphInstance`, `ListNativeNodes` (W6).
- **Navigation**: spawn and scale a `NavMeshBoundsVolume`, then `W.nav_ready(point)` in a later
  call.
- **Look**: `SceneCaptureToolset.CaptureEditorViewport` fails in an offscreen editor ("Viewport has
  zero size"). Use `ue_review.screenshot_views` or `ue_review.screenshot`, and open the picture.

## Recipes

### W1. A World Partition map, with its grid read back

```python
import sys

sys.path[:0] = ["/abs/skills/scenario-unreal-world-building/scripts"]
import ue_world as W

LT = "EditorToolset.LevelToolset."
MAP = "/Game/Worlds/L_Valley"

await call_tool(LT + "CreateLevel", levelPath=MAP, bWorldPartition=True)
await call_tool(LT + "LoadLevel", levelPath=MAP)
facts = W.world_facts()
{"level": await call_tool(LT + "GetCurrentLevel"), "partitions": W.runtime_partitions(),
 "findings": W.wp_facts_check(facts)}
```

Seen on 5.9.0: one partition, `MainPartition`, cell 12,800 cm, range 25,600 cm, with an Instanced
and a Merged HLOD layer created beside the map. The Open World template (`W.new_open_world_map`) has
`MainGrid` instead: 25,200 and 76,800 cm. The new map is empty: add lights and a sky before any
picture. This empty map is the start for an area of about 500 m (procedures P2).

### W2. A ring of pillars as one instanced actor

```python
import sys

import unreal

sys.path[:0] = ["/abs/skills/scenario-unreal-world-building/scripts"]
import ue_world as W

LT = "EditorToolset.LevelToolset."
NAME, COUNT, RADIUS = "Colonnade", 12, 1000.0
AT_ORIGIN = {"translation": {"x": 0, "y": 0, "z": 0}, "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
             "scale3D": {"x": 1, "y": 1, "z": 1}}

ref = await call_tool(LT + "AddToSceneFromClass", actorType="/Script/Engine.Actor", name=NAME, xform=AT_ORIGIN)
actor = unreal.load_object(None, ref["refPath"])
wanted = W.ring_layout(COUNT, RADIUS, (0.0, 0.0, 150.0))
W.add_instanced_mesh(actor, "/Engine/BasicShapes/Cylinder.Cylinder",
                     [{"location": p, "scale": (0.6, 0.6, 3.0)} for p in wanted])
await call_tool("EditorToolset.ActorToolset.AddTag", actor=ref, tag="colonnade")
await call_tool(LT + "SetActorFolder", actor=ref, folderPath="Build/Colonnade")
placed = [p for points in W.instance_positions(actor).values() for p in points]
{"actor": ref, "count": len(placed), "problems": W.position_audit(wanted, placed)}
```

Seen: 12 instances, no problem reported. Writing the array with `ObjectToolset.SetProperties`
instead has two traps on 5.9.0:

- The first write of `PerInstanceSMData` gives 12 entries, all at the origin. An added entry lands
  there too. Send the same array a second time, then read the positions back.
- A write that changes the size and existing entries together is refused ("insertion points are
  ambiguous"). Set `[]` first, then the full array twice.

Entries are matrices (`W.ism_matrix`). `W.add_instanced_mesh` avoids both traps.

### W3. A wall with a centered gate, measured

```python
import sys

import unreal

sys.path[:0] = ["/abs/skills/scenario-unreal-world-building/scripts"]
import ue_world as W

LT = "EditorToolset.LevelToolset."
LENGTH, GATE, THICK, HEIGHT = 4000.0, 600.0, 50.0, 400.0


def xform(x=0.0, y=0.0, z=0.0):
    return {"translation": {"x": x, "y": y, "z": z}, "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
            "scale3D": {"x": 1, "y": 1, "z": 1}}


wall = await call_tool(LT + "AddToSceneFromClass", actorType="/Script/Engine.Actor", name="WallNorth",
                       xform=xform(y=-1500.0))
for i, seg in enumerate(W.wall_with_gate(LENGTH, GATE)):
    await call_tool("EditorToolset.PrimitiveToolset.AddCube", actor=wall, name="Segment%d" % i,
                    dimensions={"x": seg["length_cm"], "y": THICK, "z": HEIGHT},
                    localTransform=xform(x=seg["center_cm"][0], z=HEIGHT / 2))
actor = unreal.load_object(None, wall["refPath"])
spans = []
for c in actor.get_components_by_class(unreal.StaticMeshComponent):
    x, size = c.get_editor_property("relative_location").x, 100.0 * c.get_editor_property("relative_scale3d").x
    spans.append((x - size / 2, x + size / 2))          # the engine cube is 100 cm
spans.sort()
{"spans": spans, "length": spans[-1][1] - spans[0][0], "gate": spans[1][0] - spans[0][1]}
```

Seen: spans -2000 to -300 and 300 to 2000 cm, length 4000, gate 600. Do not audit with
`GetActorBounds`: an actor with an empty root adds a phantom 256 cm box at its origin.

### W4. Audit the level against the brief

```python
import sys

sys.path[:0] = ["/abs/skills/scenario-unreal-world-building/scripts"]
import ue_world as W

LT = "EditorToolset.LevelToolset."
BRIEF = {"Wall": 1, "instances:Colonnade": 12}

load = W.load_matching(["Wall", "Colonnade"], folders=["Build"])     # World Partition: counts see loaded actors only
counts = W.level_counts(["Wall", "Colonnade"])
tagged = await call_tool(LT + "FindActors", filter={"tag": "colonnade"})
NONE = "00000000-0000-0000-0000-000000000000"           # without levelInstance the call fails on 5.9.0
foldered = await call_tool(LT + "GetActorsInFolder", folderPath="Build", bRecursive=True,
                           levelInstance={"guid": NONE, "instanceGuid": NONE})
{"not_loaded": load["missing"], "counts": counts, "problems": W.count_audit(BRIEF, counts), "tagged": len(tagged), "foldered": len(foldered)}
```

The audit changes nothing on disk. Save the level (`SaveCurrentLevel`) only when the user asked for
the build or agreed: it also writes edits that were there before you came. While `not_loaded` is not
empty (a Data Layer that is off in the editor, for example), report the counts as incomplete.

Seen after the map was closed and opened again: the plain count missed the Wall, and W4 loaded it
and counted it. `level_counts` sums the instances of actors that share a label, so a second
colonnade shows as 24, not 12. `FindActors` takes one `filter` object: `name` matches a part of the
label, and `tag` and `actorType` also work. `FindActors` and `GetActorsInFolder` see loaded actors
only.

### W5. A landscape from a heightmap, then a sculpt layer

```python
import math
import sys

import unreal

sys.path[:0] = ["/abs/skills/scenario-unreal-world-building/scripts"]
import ue_world as W

HEIGHTMAP = "/abs/in/hill_505.png"                      # 8 components x 63 quads + 1 = 505 pixels
les = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)
land = W.create_landscape(components=8, quads_per_section=63, sections=1, xy_scale_cm=100.0, z_scale=100.0,
                          actor_z_cm=0.0, center_cm=(30000.0, 0.0), heightmap=HEIGHTMAP, layers=("Sculpt Details",))
land.set_actor_label("Landscape_Valley")

n = les.get_landscape_resolution(land).x
base_z, radius, mid = land.get_actor_location().z, 40, n // 2
heights = [base_z] * (n * n)                            # base_z means "no change" on an additive layer
for y in range(mid - radius, mid + radius + 1):
    for x in range(mid - radius, mid + radius + 1):
        k = max(0.0, 1.0 - math.hypot(x - mid, y - mid) / radius)
        heights[y * n + x] = base_z - 1500.0 * k * k * (3 - 2 * k)
les.set_heightmap_data(land, "Sculpt Details", heights)

before = les.get_heightmap_data(land, land.get_edit_layers()[0].get_layer_name())
after = les.get_heightmap_data(land, "")                # all layers merged
{"facts": W.landscape_facts(), "center_before": before[mid * n + mid], "center_after": after[mid * n + mid],
 "range": [min(after), max(after)]}
```

Seen in about 1 s: 64 components on 16 streaming proxies (the parent actor holds 0), layers `Layer`
and `Sculpt Details`, center lowered from 5,960 to 4,460 cm in the merged heights.

- The API is Experimental. Errors raise a clear message.
- World Partition maps take at most 16 x 16 components per call, and `quads_per_section` is 7, 15,
  31, 63, 127 or 255.
- `center_cm` is the middle; the actor sits at the corner.
- The merged read needs a rendering editor (`-nullrhi` has no merge).
- Fit Z before import: `W.export_heightmap` and `W.heightmap_clip_gate`.

### W6. A PCG grid, built, spawned and started

```python
import json

PCG, OT = "PCGToolset.PCGToolset.", "EditorToolset.ObjectToolset."
FOLDER, NAME, HALF, CELL = "/Game/Worlds/PCG", "PCG_Posts", 1000.0, 500.0

graph = await call_tool(PCG + "CreateGraph", name=NAME, path=FOLDER)
grid = await call_tool(PCG + "AddNode", graph=graph, nativeNodeType="Create Points Grid", nodeName="Grid",
                       jsonParams=json.dumps({"gridExtents": {"x": HALF, "y": HALF, "z": 0},
                                              "cellSize": {"x": CELL, "y": CELL, "z": 100},
                                              "coordinateSpace": "LocalComponent", "pointPosition": "CellCenter",
                                              "bCullPointsOutsideVolume": False}))
spawner = await call_tool(PCG + "AddNode", graph=graph, nativeNodeType="Static Mesh Spawner", nodeName="Spawner")
info = await call_tool(PCG + "GetNodeInfo", node=spawner)
await call_tool(OT + "SetProperties", instance=info["paramOverrides"]["meshSelectorParameters"],
                values=json.dumps({"meshEntries": [{"weight": 1, "descriptor": {
                    "staticMesh": {"refPath": "/Engine/BasicShapes/Cube.Cube"}}}]}))
await call_tool(PCG + "ConnectNodePins", fromNode=grid, fromPinLabel="Out", toNode=spawner, toPinLabel="In")
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + NAME)
made = await call_tool(PCG + "SpawnGraphInstance", graph=graph, name=NAME,
                       transform={"translation": {"x": 0, "y": 4000, "z": 0},
                                  "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
                                  "scale3D": {"x": 1, "y": 1, "z": 1}})
part = (await call_tool("EditorToolset.ActorToolset.GetComponents", actor=made["actor"],
                        componentType="/Script/PCG.PCGComponent"))[0]
{"made": made, "messages": await call_tool(PCG + "ExecuteGraphInstance", executionSource=part)}
```

- Node types are display names with spaces. `ListNativeNodes` lists them.
- A Static Mesh Spawner refuses `meshSelectorParameters` in `jsonParams` ("read-only"): set
  `meshEntries` on the selector object, as above.
- `ExecuteGraphInstance` wants the PCG component. The volume gives "must implement
  PCGGraphExecutionSource".
- An empty message list means it started without errors, not that the count is right: run W7 with
  the `actor` reference in `made`.
- LocalComponent space ignores the volume's scale: 500 cm cells stay 500 cm.

### W7. Read what PCG made, in the next call

```python
import sys

import unreal

sys.path[:0] = ["/abs/skills/scenario-unreal-world-building/scripts"]
import ue_world as W

ACTOR = "<made.actor.refPath from the W6 answer>"        # never the label: an older actor can share it
posts = unreal.load_object(None, ACTOR)
points = [p for found in W.instance_positions(posts).values() for p in found]
{"count": len(points), "points": points[:4]}
```

Seen: 16 points, 500 cm apart. In the same script the count can still be 0 (seen when the graph is
started from Python).

### W8. A jittered field that fills its volume, with collision

W6 is a plain grid. This graph has two branches in a 60 x 40 m volume: 384 jittered rocks and 4
corner stakes.

```python
import json
import sys

import unreal

sys.path[:0] = ["/abs/skills/scenario-unreal-world-building/scripts"]
import ue_world as W

PCG, OT = "PCGToolset.PCGToolset.", "EditorToolset.ObjectToolset."
FOLDER, NAME, SIZE = "/Game/PCG", "PCG_RockField", (6000.0, 4000.0, 1000.0)
ROCK, STAKE = "/Engine/BasicShapes/Sphere.Sphere", "/Engine/BasicShapes/Cube.Cube"
graph = await call_tool(PCG + "CreateGraph", name=NAME, path=FOLDER)


def v(x, y, z):
    return {"x": x, "y": y, "z": z}


async def node(kind, name, **params):
    extra = {"jsonParams": json.dumps(params)} if params else {}
    return await call_tool(PCG + "AddNode", graph=graph, nativeNodeType=kind, nodeName=name, **extra)


async def branch(tag, cell, position, mesh, **transform):
    grid = await node("Create Points Grid", tag + "Grid", gridExtents=v(SIZE[0] / 2, SIZE[1] / 2, 0), cellSize=cell,
                      coordinateSpace="LocalComponent", pointPosition=position, bCullPointsOutsideVolume=False)
    move = await node("Transform Points", tag + "Transform", bAbsoluteScale=True, **transform)
    spawner = await node("Static Mesh Spawner", tag + "Spawner")
    info = await call_tool(PCG + "GetNodeInfo", node=spawner)
    await call_tool(OT + "SetProperties", instance=info["paramOverrides"]["meshSelectorParameters"],
                    values=json.dumps({"meshEntries": [{"weight": 1, "descriptor": {
                        "staticMesh": {"refPath": mesh}, "bUseDefaultCollision": True}}]}))
    for a, b in ((grid, move), (move, spawner)):
        await call_tool(PCG + "ConnectNodePins", fromNode=a, fromPinLabel="Out", toNode=b, toPinLabel="In")


await branch("Rock", v(250, 250, 100), "CellCenter", ROCK, offsetMin=v(-100, -100, -5), offsetMax=v(100, 100, 5),
             rotationMin={"pitch": 0, "yaw": -180, "roll": 0}, rotationMax={"pitch": 0, "yaw": 180, "roll": 0},
             scaleMin=v(0.45, 1, 1), scaleMax=v(1.3, 1, 1), bUniformScale=True)          # uniform reads x only
await branch("Stake", v(SIZE[0], SIZE[1], 100), "CellCorners", STAKE, offsetMin=v(0, 0, 50), offsetMax=v(0, 0, 50),
             scaleMin=v(0.3, 0.3, 1.6), scaleMax=v(0.3, 0.3, 1.6), bUniformScale=False)
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + NAME)
W.spawn_pcg_volume(unreal.load_asset(FOLDER + "/" + NAME), (11000, -11000, 0), SIZE, partitioned=False,
                   trigger="OnDemand", seed=1234, generate=False, label=NAME)
```

The same nodes and values ran on 5.9.0 with project meshes. This shorter script has not run as
printed. Save the level once the user agreed, close the editor, then generate with the PCG builder
(procedures P11). Seen: 388 points, `BlockAll` on both components.

- **Jitter leaves a margin.** The rocks span about 59.2 x 39.3 m (59.4 x 39.5 m in another run), not
  60 x 40: a cell center sits 125 cm inside the edge and moves 100 cm at most. The corner stakes
  make the whole output exactly 60 x 40 m. Without them, report the measured span.
- **The grid is flat.** The points do not follow a landscape: flatten the ground under the volume,
  or the rocks float.
- **`bAbsoluteScale`** sets the scale. Off, it multiplies the point's own scale.
- **Collision is off by default** on a spawner. `bUseDefaultCollision` takes the mesh's own.
- **Measure the volume on its brush,** never on actor bounds. Here `get_actor_bounds` gave 140 x 130
  m, a box that reached back to the world origin, and the brush gave 60 x 40 m:
  `unreal.SystemLibrary.get_component_bounds(volume.get_component_by_class(unreal.BrushComponent))`
  returns the origin, the half extent and the radius.

## Epic's PCG graphs

`PCGPrimitives` (Experimental, off by default) adds ready subgraphs and instant graphs. With it on,
`ListAvailableSubgraphs` lists them. Enabling a plugin in someone's project needs their yes.
Unattended, leave it off, build with native nodes as in W6, and say so in the report.

`PCGSpatialToolset.RunPCGInstantGraph` can return ok, even an empty list, and still leave an actor
behind: read the messages and list the level.
