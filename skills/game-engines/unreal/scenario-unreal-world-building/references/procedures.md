# Procedures: scenario-unreal-world-building (Editor Python, commandlets, ue_world)

**Status (2026-12-28).** Run on 5.9.0 in an offscreen editor: P0 probe, P2 (template map, grid read,
the empty 500 m map), P4 landscape creation, edit layers and heightmap import, P5, P6 (HLOD layers,
`set_streaming`), P7b, the P7c checks, the P8 dry run, P9 volume and graph dump, the P11 builders,
P12, the P14 census and validator registration. Blocks marked **[not yet run]** have not run in the
engine. The same steps through Epic's MCP server: `mcp-world-building.md`.

Rules from scenario-unreal-expert apply to all of it: one job per stage, results as `UE_RESULT`
JSON, never point a saving commandlet at a project an open editor has loaded, save a new map version
before destructive steps (copy to `versions/vN YYYY-MM-DD label/`), never delete source levels.

## P0. Imports and channels

```python
import sys
SKILLS = "/abs/path/skills"                                   # adjust
sys.path[:0] = [SKILLS + "/scenario-unreal-world-building/scripts", SKILLS + "/scenario-unreal-expert/scripts"]
import ue_world as W, ue_run
UPROJECT = "/Users/Shared/UEProjects/Valley/Valley.uproject"  # a path without spaces (Allar; version deltas)
```

- Headless job: `ue_run.run_python(UPROJECT, "job.py", args={...}, map="/Game/Maps/L_Valley")`
  (commandlet, no level loaded unless `map=`; no rendering).
- Full editor, no ticks: `mode="editor"` (map creation, asset edits that want the whole editor).
- Ticks needed (screenshots, PIE): `mode="latent"` with a generator `main` (P13).
- Builders: `ue_run.run_commandlet(UPROJECT, name, args)` with the tuples from `W.*_args` (P11).
- Live editor: Epic's MCP server first, else Python remote execution. `PythonRemote.call` only
  imports from scenario-unreal-expert's scripts folder, so pass this skill's folder:
  `rx = ue_remote.PythonRemote(); rx.open(); rx.exec(ue_remote.call_code("ue_world", "world_facts", scripts_dir=SKILLS + "/scenario-unreal-world-building/scripts"))`
  [not yet run].

**Engine calls behind the toolkit.** A written plan names these next to each `W.*` step, so a reader
without the toolkit can still execute it. Run on 5.9.0 unless marked.

- `new_open_world_map`: `LevelEditorSubsystem.new_level_from_template(path, template)` or
  `new_level(path, is_partitioned_world=True)`, then `save_current_level()`. `"ok": False` when the
  map exists: nothing is saved and the old map stays open, so stop there.
- `world_facts`, `runtime_partitions`: `UnrealEditorSubsystem.get_editor_world()`,
  `unreal.get_world_subsystem(world, unreal.WorldPartitionSubsystem)`, then
  `get_runtime_partition_names()` and `get_runtime_partition(name)` (`cell_size`, `loading_range`).
  On 5.8 the hash is not readable from Python: read its object path with MCP
  `ObjectTools.get_properties`.
- `create_landscape`: `LandscapeEditorSubsystem.create_landscape(...)`,
  `import_heightmap_from_file(landscape, layer, path)`, `Landscape.create_edit_layer(name)` (5.9
  only, Experimental).
- `landscape_facts`: `get_components_by_class(LandscapeComponent)` per `LandscapeProxy`,
  `get_edit_layers()`.
- `console(cmd)`: `SystemLibrary.execute_console_command(world, cmd)`.
- `create_data_layer_asset`:
  `AssetTools.create_asset(name, folder, DataLayerAsset, DataLayerFactory())`.
- `assign_data_layer`: `DataLayerEditorSubsystem.create_data_layer_instance(params)`,
  `add_actors_to_data_layer(actors, instance)`.
- `create_hlod_layer`: `create_asset(name, folder, HLODLayer, HLODLayerFactory())`, then the
  `layer_type` property (`HLODLayerType.INSTANCING`, `MESH_MERGE`, `MESH_SIMPLIFY`,
  `MESH_APPROXIMATE`). `parent_layer` is [not yet run].
- `set_streaming`: the actor properties `hlod_layer`, `runtime_grid`, `is_spatially_loaded`.
- `batch_nanite`: `EditorAssetLibrary.list_assets`, `load_asset`, the mesh's `nanite_settings`
  property, `save_loaded_asset` (dry run only).
- `spawn_pcg_volume`: `EditorActorSubsystem.spawn_actor_from_class(PCGVolume, location)`, the
  component's `set_graph(graph)`, `generation_trigger`, `is_component_partitioned`, `seed`, then
  `PCGEditorSubsystem.execute_graph_instance(component)`. The component has no `generate()` in 5.9
  Python, and the points appear a few ticks later: count them in the next call.
- `set_graph_params`: `PCGGraphParametersHelpers.set_double_parameter(gi, name, v)` [not yet run].
- `dump_pcg_graph`: the `PCGGraph.nodes` property, `node.get_settings()`,
  `settings.get_editor_property(...)`.
- `load_matching`: `WorldPartitionBlueprintLibrary.get_actor_descs()` (saved actors, loaded or not),
  `load_actors(guids)`.
- `region_batch`: `WorldPartitionBlueprintLibrary.get_intersecting_actor_descs(box)`,
  `load_actors(guids)`, `LevelEditorSubsystem.save_all_dirty_levels()`, `unload_actors(guids)`.
- `tour`: `UnrealEditorSubsystem.set_level_viewport_camera_info(loc, rot)`,
  `AutomationLibrary.take_high_res_screenshot(w, h, path)` (the loop is [not yet run]).
- `register_world_validator`: an `@unreal.uclass()` subclass of `EditorValidatorBase` with
  `k2_can_validate_asset` and `k2_validate_loaded_asset`,
  `EditorValidatorSubsystem.add_validator(v)`.
- `landscape_builder_args`:
  `UnrealEditor-Cmd <uproject> -run=WorldPartitionBuilderCommandlet <Map> -Builder=WorldPartitionLandscapeBuilder -AllowCommandletRendering`.
- `pcg_builder_args`: the same commandlet with
  `-Unattended -AllowCommandletRendering -Builder=PCGWorldPartitionBuilder -IncludeGraphNames=PCG_Forest;PCG_Rocks -GenerateComponentEditingModeNormal`.
- `hlod_builder_args`: the same with `-Builder=WorldPartitionHLODsBuilder` and optionally
  `-SetupHLODs` or `-BuildHLODs`.
- `convert_args`:
  `-run=WorldPartitionConvertCommandlet <Map>.umap -AllowCommandletRendering -ReportOnly`, then
  `-ConversionSuffix` [not yet run].

## P1. World spec, probe, brief

```python
spec = json.load(open("valley_spec.json"))      # start from W.U1_EXAMPLE_SPEC and edit
res = W.check_world_spec(spec)                   # {"ok", "counts", "findings", "derived"}
for f in res["findings"]:
    print(f["severity"], f["rule"], f["detail"], f["source"])
```

Job `job_probe.py`: `def main(args): import ue_world as W; return W.probe()`. Run it once per
install and paste the misses into the facts-to-verify list of scenario-unreal-expert. Answer every
`info` finding (speed unknown, frame time unset, streaming margin unmeasured) or write it into the
report as an assumption. CLI: `python3 ue_world.py check-spec valley_spec.json` exits 1 on errors.
The probe found every name on 5.9.0.

## P2. Map: template or conversion

```python
# job_map.py, run with mode="editor"
import ue_world as W
def main(args):
    print(W.template_candidates())               # /Engine/Maps/Templates/OpenWorld.OpenWorld
    out = W.new_open_world_map(args["map"], args.get("template"))
    out["facts"] = W.world_facts()
    out["findings"] = W.wp_facts_check(out["facts"])
    return out
```

Without the template, add sky atmosphere, sky light, directional light, height fog, volumetric
clouds and set Enable Streaming (games templates ship it off, WP doc). Converting a UE4-era level,
dry run first, keep the source:

```python
name, args = W.convert_args("/Game/Maps/L_Old.umap", report_only=True)
print(ue_run.run_commandlet(UPROJECT, name, args)["log"]["summary"])
name, args = W.convert_args("/Game/Maps/L_Old.umap", report_only=False)   # writes L_Old_WP, keeps L_Old
```

GATE: `wp_facts_check` returns no error; one grid; PIE screenshot with
`wp.Runtime.ToggleDrawRuntimeHash2D` (P13).

Two different defaults, both read on 5.9.0:

- The Open World template has one partition, `MainGrid`: cell 25,200 cm, range 76,800 cm, 138 loaded
  actors.
- A blank partitioned map (`new_level` or MCP `CreateLevel`) has `MainPartition`: cell 12,800 cm,
  range 25,600 cm, with an Instanced and a Merged HLOD layer already created beside the map. It has
  no light and no sky.

**An area of about 500 m.** Do not use the template: it brings its own 2 km landscape. Make an empty
World Partition map and a landscape that fits (run on 5.9.0):

```python
import unreal, ue_world as W
assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level("/Game/Maps/L_Village", is_partitioned_world=True)
land = W.create_landscape(components=4, quads_per_section=63, sections=2, xy_scale_cm=100.0,
                          z_scale=meta["z_scale"], actor_z_cm=meta["actor_z_cm"], center_cm=(0.0, 0.0),
                          heightmap="/abs/out/HM_Village.png")      # 505 x 505 pixels, meta: its import.json
```

- `W.plan_landscape(size_m=500, quad_m=1.0)` gives this size: 505 pixels, 504 m, 16 components. It
  landed on 4 streaming proxies.
- Add the sun, sky and fog yourself.
- A level without World Partition also holds 500 m. Keep World Partition when the area may grow,
  several people edit it, or the landscape and HLOD builders are needed. The PCG builder also
  accepts a level without it (5.9 source).

Conversion: [not yet run].

## P3. Landscape plan and heightmap (offline)

```python
plan = W.plan_landscape(size_m=2000, quad_m=1.0)
b = plan["best"]    # 2017 vertices, 63 quads/section, 2x2, 16 x 16 = 256 components
v = W.valley_heightmap(b["vertices"], b["extent_m"], relief_m=250, river_width_m=14, river_depth_m=2.5,
                       pads=[{"x_m": 820, "y_m": 900, "radius_m": 90, "falloff_m": 40}])   # village plot
hm = W.export_heightmap("/abs/out/HM_Valley.png", v["heights"])   # z_scale="fit": Z and actor Z from min/max
gate = W.heightmap_clip_gate(hm)                                     # [] required: 0 clipped pixels, valid size
assert not gate, gate
json.dump({"z_scale": hm["z_scale"], "actor_z_cm": hm["actor_z_cm"], "min_m": hm["height_min_m"],
           "max_m": hm["height_max_m"]}, open("/abs/out/HM_Valley.import.json", "w"))
json.dump(v["river_points_m"], open("/abs/out/river_points.json", "w"))   # world meters, unaffected by the actor Z
```

**Why the fit.** Z scale and actor Z come from the real height range, never from a declared relief.
The v1 procedure passed `relief_m=250` to `plan_landscape`, which kept Z 100 (+/-256 m); the
blockout reached 314.3 m (the valley profile keeps rising toward the corners, plus noise), and
123,356 pixels clipped (U1 GREEN run). `fit_heightmap_z(min_m, max_m)` gives Z = span cm / 512 x
1.02 (doc formula, 2% headroom [added]) and puts the actor at the midpoint: here Z 63.68, actor
+15,443 cm, 0 clipped (the GREEN agent's 63.95 also passes). Heights are exported relative to that
actor Z, so world heights, river points and later placement stay in world meters. Use
`mode="keep100"` to keep Z 100 and only move the actor when later sculpting needs the extra range
(0.78 cm steps instead of 0.49 cm) [added]. A DCC heightmap already normalized to 0..65535 over its
own range: `fit_heightmap_z(dcc_min_m, dcc_max_m, headroom=0)`, and
`heightmap_clip_gate(res, values)` counts samples stuck at 0 or 65535. The generator is a blockout
[added]; a DCC heightmap (World Machine, Gaea) replaces it when art direction exists. For RAW:
`raw=True` writes r16 plus the JSON sidecar the importer reads (key `bbp` as the doc prints it; [not
yet run]). Spec level: give `terrain.height_min_m`, `height_max_m`, `actor_z_cm`; `check_world_spec`
errors with `landscape.heightmap_clips` and prints the fitted values. CLI:
`python3 ue_world.py plan-landscape --size-m 2000`; `python3 ue_world.py heightmap out.png` (fits Z,
exits 1 when the gate fails). A 505 pixel PNG imported on 5.9.0 with the expected heights (P4).

## P4. Landscape creation, material, edit layers, river, build

1. **Create.** On 5.9 a script creates it (Experimental API, run on 5.9.0):

```python
land = W.create_landscape(components=16, quads_per_section=63, sections=2, xy_scale_cm=100.0,
                          z_scale=meta["z_scale"], actor_z_cm=meta["actor_z_cm"], center_cm=(100800.0, 100800.0),
                          heightmap="/abs/out/HM_Valley.png")        # meta: HM_Valley.import.json
```

- `center_cm` is the middle of the landscape. The actor itself sits at its corner. P3 counts river,
  pad and path meters from that corner, so the corner goes at the world origin: center = half the
  extent, 2016 m / 2 = 100,800 cm. Centered on the origin, the river and the PCG volume (P9) miss
  the terrain by 1,008 m on each axis. On 5.9.0 this call put the actor at (0, 0, 0). The river and
  the forest have not been run on it.
- On a World Partition map one call makes at most 16 x 16 components. More raises an error and needs
  landscape regions, or Landscape mode.
- `quads_per_section` must be 7, 15, 31, 63, 127 or 255.
- Stored height = 32768 + (height - actor Z) * 128 / Z scale, the P3 formula.
- On 5.8, or by hand: Landscape mode > Manage > New > Import from File, with the plan's numbers
  (Section Size 63x63 quads, Sections Per Component 2x2, Number of Components 16 x 16, Overall
  Resolution 2017, Location 100800, 100800, `actor_z_cm`, Scale 100, 100, `z_scale`). Location is
  the middle there too.

2. **Check.**

```python
# job_land.py, commandlet with map=
import ue_world as W
def main(args):
    facts = W.landscape_facts()
    want = args["plan"]                       # plan best + the import json (z_scale, actor_z_cm)
    # on a World Partition map the parent holds 0 components: the streaming proxies carry them
    ok = (facts and sum(f["components"] for f in facts) == want["components"]
          and abs(facts[0]["scale"][2] - want["z_scale"]) < 0.01
          and abs(facts[0]["location_z_cm"] - want["actor_z_cm"]) < 1.0)
    return {"facts": facts, "ok": bool(ok)}
```

3. **Edit layers** (doc hierarchy): Base, Sculpt Details, Paint, Splines, Patches. On 5.9 a script
   adds and sculpts them, run on 5.9.0:

```python
les = unreal.get_editor_subsystem(unreal.LandscapeEditorSubsystem)
land.create_edit_layer("Sculpt Details")                       # create_landscape adds this one already
n = les.get_landscape_resolution(land).x
heights = [land.get_actor_location().z] * (n * n)              # actor Z = no change on an additive layer
heights[(n // 2) * n + n // 2] -= 300.0                        # index = y * n + x, world cm
les.set_heightmap_data(land, "Sculpt Details", heights)
merged = les.get_heightmap_data(land, "")                      # "" = all layers merged; needs a rendering editor
```

Each write is one undo step. The first layer of a new landscape is named `Layer`. Weightmaps have
the same get, set, import and export calls [not yet run]. On 5.8, edit layers are edited by hand.

4. **Material.** `W.assign_landscape_material(landscape_actor, "/Game/Env/Landscape/MI_Valley")`
   with the instance from scenario-unreal-materials, then:

```python
f = W.landscape_material_check(
    layers=[{"name": "Soil", "blend": "Alpha", "large_area": True, "anti_tiling": "distance_blend"},
            {"name": "Rock", "blend": "Height", "steep": True, "projection": "triplanar"}, ...],
    layer_infos=["Soil", "Rock", ...], blend_mode="Opaque", opacity_mask_wired=True,
    specular=0.02, specular_from_cavity=False)
```

What the contract checks, and why: Opaque with Opacity Mask wired, one Alpha base (all-height blends
give black spots), a Layer Info per name (LANDdoc); the steep layer triplanar or side-projected with
Landscape Layer Coords XZ/YZ, never top-down on cliffs (Sensei [00:15:36]; LANDdoc Layer Coords);
anti-tiling on large layers, Distance Blend or Cell Bombing (costlier, not on every layer) (Sensei
[00:11:46]-[00:14:30]); specular: Sensei sets 0.02 on all layers against plastic-looking grass
[00:11:12], Cloward keeps 0.5 as a ceiling driven by a cavity map and warns that 0 kills sky
reflections (0L5Azq6ugyo [00:01:19] [00:01:53]). The materials owner builds it; the world artist
decides on the sun capture of grass. Layer Info assets: Paint tab > + per layer (5.5+: target layers
are added explicitly, "Add" or "Populate from materials").

5. **River.** Hand-placed course (placement tier "hand"). The Water plugin is off by default. With
   it on, spawn a Water Body River and set its spline from `river_points_m` (cm = m x 100):

```python
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
river = eas.spawn_actor_from_class(unreal.WaterBodyRiver, unreal.Vector(0, 0, 0))
spline = river.get_component_by_class(unreal.SplineComponent)
pts = [unreal.Vector(x * 100, y * 100, z * 100) for x, y, z in river_points]
spline.set_spline_points(pts, unreal.SplineCoordinateSpace.WORLD)                       # block [not yet run]
```

Width, depth and velocity per point live in the water spline metadata [not yet run]. Rivers carve
the landscape only with edit layers, and water brushes force a global merge (5.6 notes), so edit the
river before heavy painting. Without the Water plugin: a spline on the Splines edit layer carves the
bed, the surface is a spline mesh (water: scenario-unreal-materials P4).

6. **Build.** `ue_run.run_commandlet(UPROJECT, *W.landscape_builder_args("/Game/Maps/L_Valley"))`.
   Force a merge in a live editor with `land.force_layers_full_update()`, or the console command
   `landscape.ForceLayersFullUpdate`.

GATE: components, Scale Z and Location Z equal the plan; Layer Debug view screenshot (View >
Landscape Visualizers); mannequin shots at 2, 10, 100 m (tiling); cliff close-up (no stretching);
grass in sun (no plastic sheen); no black spots. The river and the material are [not yet run].

## P5. Data Layers

```python
# job_datalayers.py, mode="editor", map loaded
import ue_world as W
def main(args):
    out = []
    for name in ("DL_Forest", "DL_Rocks", "DL_Village", "DL_River"):
        out.append(W.create_data_layer_asset(name, "/Game/Env/DataLayers", runtime=False))
    return {"assets": out, "missing": dict(W.MISSING)}
```

Assign: `W.assign_data_layer(actors, asset)` (creates the instance in the world if needed). Runtime
layers only for gameplay state (quests, destruction states); check with
`W.data_layer_check(layers)`. Make Current Data Layer before scripted spawns so new actors
auto-assign (doc). PCG actors on a Data Layer and HLOD Layer pass both to what they spawn (PCG doc).
Run on 5.9.0: asset, instance and assignment.

## P6. HLOD layers and streaming sources

```python
plan = W.hlod_plan(["trees", "rocks", "buildings"])     # HLOD_Trees Instancing (trees+rocks), HLOD_Buildings Merged -> HLOD_Far Simplified
# job_hlod.py, mode="editor"
def main(args):
    made = {}
    for l in reversed(args["plan"]):                      # parents first
        parent = made.get(l["parent"]) if l["parent"] else None
        made[l["name"]] = W.create_hlod_layer(l["name"], "/Game/Env/HLOD", l["layer_type"], parent)
    return made
```

Assign actors per layer (`W.set_streaming(actor, hlod_layer=layer)`), per Data Layer default, or
World Settings default; PCG volumes get their layer before generating (P9). Actors must be Static
(`W.hlod_actor_check`). Merge and proxy settings from the doc: Use Landscape Culling on merged
layers; no Merge Equivalent Materials with world-position color; Simplified Merge Distance closes
doors and windows (Unresolved Geometry Color shows what closed); Allow Distance Fields off on
far-only proxies saves memory, once the lighter confirms Lumen far field does not need it; Override
Spatial Sampling Distance small on large geometry costs a lot of memory. Per-layer options since
5.8: editor loading behavior, `bForceRayTracingFarField` (decide with the lighter). Review: View
Mode > Level of Detail Coloration > Hierarchical LOD Coloration (sources green, proxies blue as the
camera leaves), then the `wp.Runtime.HLOD 0/1` A/B (P13). Streaming sources: add a World Partition
Streaming Source component where the game teleports, wait for Is Streaming Completed, then disable
it (doc; Deiter [00:16:39]). Runtime PCG needs its own PCG Generation Source at the target (P10).
Run on 5.9.0: layers and `set_streaming`. Streaming sources are [not yet run].

## P7. Village: kits, Level Instances, assemblies

1. Audit the kit from scenario-unreal-pipeline-automation:

```python
bmin, bmax = mesh_bounds_cm   # from ue_audit or StaticMesh bounds [not yet run]
W.kit_piece_check("SM_Wall_Plain", bmin, bmax, footprint_cm=(400, 400, 300), tiling_edges=("+x", "-x"), min_inset_cm=1)
W.door_width_check({"SM_Wall_Door": 120}, standards_cm=[120, 240])   # the project's two standards
```

Footprint and door values are the project's (the talk fixes the rule, not the numbers).

2. Houses: gameplay content in Level Instances, static dressing in Packed Level Actors (Deiter
   [00:30:59]). On 5.9 place an existing level with MCP `LevelToolset.CreateLevelInstance` (run on
   5.9.0). `unreal.LevelInstanceSubsystem` also makes one from actors, edits, commits and breaks it
   [not yet run]. On 5.8 it is absent: use the GUI step (select > right-click > Level > Create ...;
   pivot Center Min Z). Copy the map to `versions/` before any Break. A placed level brings its own
   landscape along: look at the frame.
3. Assemblies for yard clutter: spawn a cluster, tag it from a fixed vocabulary, make a Level
   Instance, export a PCG Data Asset (native exporter since 5.4; Python entry point unknown, GUI:
   right-click > asset action), then Load PCG Data Asset > Copy Points > Attribute Filter on the
   tag > Static Mesh Spawner (Oztalay [00:15:00]-[00:17:12]).

```python
VOCAB = ["ASM", "STL", "Clutter", "ClutterLow", "ClutterMed", "ClutterHigh", "Pick1", "Pick2", "RandScale", "HLOD", "CULL", "intensity"]
W.tag_actors(cluster_actors, ["Clutter", "intensity:0.5"], VOCAB)     # refuses typos (Oztalay [00:29:42])
```

4. **Paths from doors to the road** (Oztalay [00:19:25]-[00:21:09]): the recursive pattern, each
   found path joins the goal set so the next house connects to the nearest path already built
   (nested networks). Offline, on the blockout heights downsampled to a few meters per cell:

```python
import numpy as np
hs = v["heights"][::4, ::4]                                   # 4 m cells from the 1 m blockout
net = W.village_paths(hs.tolist(), 4.0, doors_m=[(812, 930), (840, 880)], network_m=road_points_m,
                      max_slope_deg=25, slope_weight=8)       # slope limit and weight: project values [added]
for p in net["paths"]:
    spline_points_cm = [(x * 100, y * 100, z * 100) for x, y, z in p["points_m"]]   # landscape spline, Splines layer
```

Then carve with landscape splines on the Splines edit layer or a patch. In the graph editor the same
pattern is the Recursive Pathfinding subgraph (Search Grid, Start Positions, Goals; frame 00:20:55).
Hand-placed splines are fine for a few houses: decide what stays manual (Oztalay [00:32:26]).

5. **Fences and walls along splines** by shape grammar, not hand placement: a module table (end,
   straight, gate) and a grammar string as a graph parameter, e.g.
   `W.grammar_string("End", {"Straight": 3, "Gate": 1}, "End")` checked by `W.grammar_check`
   (Oztalay [00:18:51]; Epic PCG team j3ke6MmcaeY [00:10:31], syntax `[ ]`, `{A:w, B}`, `*`, `+`;
   weight syntax [not yet run]). 90-degree corners need extra handling [00:15:14].
6. **Gameplay on scenery** (harvestable plants, interactive props): static meshes with Asset User
   Data read in the order component, root component, root mesh, not thousands of Blueprints;
   aggregate ticks for any type with more than 10 to 15 instances (Dark [00:23:04] [00:27:49]);
   `W.world_rules_check(W.world_census(), VOCAB)` flags both (P14). The data classes are C++ (hand
   to scenario-unreal-gameplay).

GATE: no kit errors; village screenshots show no z-fighting, repetition not obvious from the main
paths; paths join the nearest path, not all the road. Not run in the editor, except the level
instance.

## P7b. Repeated geometry and the count audit (run on 5.9.0)

Plan the numbers on the host, build one instanced component, read the level back, compare. MCP form:
`mcp-world-building.md` W2 to W4 (one `execute_python` call each). Python form:

```python
import unreal, ue_world as W
pts = W.ring_layout(12, 1000.0, (0, 0, 150))                 # or line_layout(n, start, end), wall_with_gate(...)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
a.set_actor_label("Colonnade")
W.add_instanced_mesh(a, "/Engine/BasicShapes/Cylinder.Cylinder", [{"location": p, "scale": (0.6, 0.6, 3.0)} for p in pts])
got = list(W.instance_positions(a).values())[0]
issues = W.position_audit(pts, got, 1.0, "pillars") + W.count_audit({"instances:Colonnade": 12}, W.level_counts(["Colonnade"]))
```

On a World Partition map, `level_counts` sees loaded actors only: call
`W.load_matching(["Colonnade"])` first (run on 5.9.0), and call the count incomplete while `missing`
is not empty. **To load every actor of the map** in a new process, pass an empty prefix:
`W.load_matching([""])`, since every label starts with it. Level Instances load their own content.
On 5.9.0 a whole map of 42 actors loaded through the same `load_actors` call; the empty prefix
itself was tested offline only.

GATE: `issues == []`. A count alone is not the audit: through MCP `SetProperties`, a first
`PerInstanceSMData` write reports 12 instances and leaves all 12 at the origin (W2). Walls:
`wall_with_gate` gives the segments; check spans and the gap from component location and scale, not
actor bounds.

## P7c. Can a player walk it? Doors, slopes, collision (run on 5.9.0)

**Instanced meshes have no collision until the world ticks.** A trace or sweep right after the map
or its actors load passes through every instance, and a door check then passes for the wrong reason.
On 5.9.0 ten walls out of ten let the capsule through before ticks, and ten out of ten stopped it 5
seconds later. Before ticks, the components a PCG volume saved read `NoCollision`, and `BlockAll`
after: wait before calling it a defect.

- In a job use `mode="latent"` and `yield` after loading. A commandlet has no ticking world.
- Through MCP, load in one call and trace in the next.
- `line_trace_single` and `capsule_trace_single` return None without a hit. In `hit.to_tuple()`,
  index 5 is the impact point and index 9 the actor (run on 5.9.0).
- **Always run the control:** the same sweep against a wall must hit. If it does not, the check
  proves nothing.

```python
# job_walk.py, mode="latent", map loaded. doors: [{"out": [x, y, z], "in": [x, y, z], "side": [dx, dy]}] in cm
import unreal, ue_world as W
def main(args):
    W.load_matching([""])
    yield 5.0                                                    # collision exists only after ticks
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    def hits(a, b):                                              # capsule center: floor + half height + 5
        return unreal.SystemLibrary.capsule_trace_single(
            world, unreal.Vector(*a), unreal.Vector(*b), args["radius"], args["half_height"],
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True) is not None
    out = []
    for d in args["doors"]:
        dx, dy = d["side"]                                       # 2 m along the wall, away from the opening
        beside = [[p[0] + dx, p[1] + dy, p[2]] for p in (d["out"], d["in"])]
        out.append({"passes": not hits(d["out"], d["in"]), "control_hits": hits(*beside)})
    return {"doors": out}
```

The calls and the wait ran on 5.9.0; this job as printed has not. GATE: every door has `passes` and
`control_hits` true.

Take the numbers from the project's own Character first. Without one:

- **Engine defaults** (`ACharacter` and its movement component, 5.9 source): capsule radius 34 cm,
  half height 88 cm (176 cm tall), step height 45 cm, walkable floor Z 0.71, a slope of 44.8
  degrees.
- **Epic's Third Person template:** radius 42 cm, half height 96 cm (192 cm tall). A door sized for
  the engine default can be tight for it.
- **Choices, not engine values** [added]: a 180 cm player (half height 90 cm, radius 34 cm), a slope
  limit of 44 degrees, doors of 120 x 220 cm, a path 4 m wide. State them in the report.

Slopes: trace the ground on a grid with complex collision, compare neighbors 1 m apart, and count
the samples over the limit. Sweeps are not a play test: say so in the report.

## P8. Nanite and tessellation

```python
# job_nanite.py, commandlet
def main(args):
    plan = W.batch_nanite(["/Game/Env"], enable=True, dry_run=args.get("dry_run", True),
                          voxelize_foliage=args.get("nanite_foliage", False))
    return plan        # changed, skipped (translucent), errors
```

Run dry, read `skipped`, then `dry_run=False`. Per exception use `W.nanite_decision(mesh_info)`
(platform, blend modes, morph targets, foliage, lightmap UVs, WPO). Turn off Generate Lightmap UVs
on import in Lumen projects (doc).

**Construction before import** (Epic tech artist, 6igUsOp8FdA [00:02:46]-[00:10:06]): the same look
was 250 MB built one way and 12 MB another. Disconnected triangle groups (kitbashed rock walls with
hidden interiors, tile-soup roofs), hard-edge splits, UV seams and noisy vertex colors all stop
Nanite from simplifying. Audit the DCC export of every rock, cliff and kit piece:

```python
stats = W.obj_construction_stats(open("/abs/export/SM_CliffWall.obj").read())
issues = W.nanite_construction_check(stats, role="rock", disk_mb=size_mb, reference_disk_mb=similar_asset_mb)
```

`nanite.porous` means rebuild as one connected base with a tiling texture (better texel density,
reusable) or bake repeats to a height map; `nanite.hard_edge_splits` means consistent smoothing with
support loops. Thresholds (8 islands, 30% split positions, 5x disk size) are project defaults
[added]; send failures back to scenario-unreal-pipeline-automation and the DCC team
(scenario-maya-expert, scenario-blender-expert). In the editor, the Triangles and Clusters views
while dollying show the same fault: a good asset swaps clusters with distance, a bad one barely
changes [00:05:52].

**Distance culling does not thin Nanite.** Minimum Screen Radius, distance culling, min/max draw
distance and Cull Distance Volumes do not apply to Nanite meshes (Nanite doc Rendering; Looman).
Distance is handled by Nanite itself and by HLOD; never plan "cull distance on the tree ISM" as a
Nanite budget lever.

**Tessellation per layer** (6igUsOp8FdA [00:20:46]-[00:26:52]): no collision, so center each
walkable layer at 0.5 on the collision surface and vertical rock faces at 1; magnitudes per layer
(grass small, rock large), heights normalized 0..1 and remapped with
`W.displacement_layer_value(h, magnitude, center)` in the landscape master (materials owner). Check
with `W.tessellation_check({"layers": [...], "feet_tolerance_cm": t, "dicing_rate": 2, ...})`;
`W.displacement_feet_error_cm(magnitude, center)` gives how far feet sink or float (tolerance: the
project's). Dicing rate stays 2; Height textures HDR Compressed (Sensei [00:31:32]).

**Nanite Foliage (Experimental), as an informed option** (Quixel team, aZr-mWAzoTg): Nanite
Assemblies of instanced branch parts cut asset size to about 5 to 10% [00:07:13]; wind moves to a
skeleton of a few hundred to 1,000 bones driven by Dynamic Wind instead of WPO, with tighter bounds
[00:09:17] [00:09:51]; Shape Preservation Voxelize keeps volume from every side where impostors do
not [00:12:16]; build more branch variants per zone of the tree, since instances store only
transforms [00:05:35]. Accept it only with the lead's Experimental sign-off; otherwise opaque
modeled leaves plus canopy blockers three or four trees deep [00:35:17].

GATE: no translucent Nanite mesh; construction check clean or waived; Overdraw and Triangles views
(P13) over the canopy; a character walking on displaced ground and rocks (feet neither sink nor
float). Run on 5.9.0: the dry run only.

## P9. Baked PCG: forest and rocks

1. **Template graph** (graph editor work, once, by hand or by a computer-use agent): Get Landscape
   Data > Surface Sampler > Attribute Filter on the forest layer weight (constant threshold 0.5,
   Warn on Data Missing Attribute on) > Normal To Density (slopes) > Spatial Noise (clumps) >
   Difference with Differences = Get Spline Data > Spline Sampler > Extents Modifier (paths, river)
   and the village volume > Distance to river points (thin the banks) > Density Filter > Self
   Pruning (Large to Small) > Transform Points (yaw -180 to 180, Absolute Rotation, scale 0.75 to
   1.25) > Match And Set Attributes from a species Data Table > Static Mesh Spawner (By Attribute).
   Rocks: a separate branch denser on slopes. Every threshold and density is a graph parameter
   (Oztalay frames 00:10:47, 00:11:58, 00:14:55; node reference). Prefer Branch over Select (Select
   does not cull), Density Filter over Attribute Filter where it fits, collision off for clutter.
   Lint the template once it exists:
   `W.pcg_graph_lint(W.dump_pcg_graph(graph)["nodes"], role="forest")` (run on 5.9.0: node types;
   settings keys only when set; else write the node dict from a graph screenshot). It flags a
   layer-weight filter with Warn on Data Missing Attribute off (a renamed layer then empties the
   forest silently, Oztalay frame 00:10:47 [00:32:26]), no Distance node for bank and edge thinning
   (node reference: Distance is the tool for trees "too close to a stream"), understory not
   differenced against tree locations (frame 00:14:55), Select where Branch should cull, superseded
   Distance to Density, costly Mesh or Volume Samplers, clutter spawned with collision, trunks and
   boulders spawned without it (spawner collision is off by default, j3ke6MmcaeY [00:17:30]).
2. **Instances and volumes, on their layers first:** PCG output inherits the PCG actor's Data Layer
   and HLOD Layer (PCG overview, World Partition Support), so a forest volume without them bakes
   thousands of trees outside the HLOD plan.

```python
# job_pcg_forest.py, mode="editor", map loaded
import unreal, ue_world as W
def main(args):
    load = unreal.EditorAssetLibrary.load_asset
    gi = load(args["graph_instance"])                                       # GI_Forest_Valley, parent PCG_Forest
    r = W.spawn_pcg_volume(gi, (100800, 100800, 12000), (201600, 201600, 60000), partitioned=True,
                           trigger="OnDemand", seed=1234, generate=False, label="PCG_Forest",
                           hlod_layer=load("/Game/Env/HLOD/HLOD_Foliage"),          # Instancing layer
                           data_layer=load("/Game/Env/DataLayers/DL_Forest"))
    p = W.set_graph_params(gi, {"TreeDensity": 0.03, "SlopeMaxDeg": 32.0, "ForestWeightMin": 0.5})
    return {"volume": r, "params": p, "missing": dict(W.MISSING)}
```

`r["used"]` reports whether both layers were set; if not, Make Current Data Layer before spawning so
the new volume auto-assigns (WP doc), and set the HLOD layer in the volume's Details. Parameter
names are the template's; densities are the project's (expected count:
`W.expected_points(area_m2, ppm2)`). Species weights: `W.mesh_probabilities`.

3. **Debug small first:** a 256 m volume, D on the filter node, screenshot top-down; then the
   valley.
4. **Generate:** in editor (`generate=True`) for a solo project and commit the partition actors, or
   on the build machine (P11) where builders own generation and artists do not check in generated
   actors (Oztalay [00:26:23]): `W.changelist_check(entries)` flags generated partition actors in a
   changelist and OFPA files submitted outside the editor.

GATE: `W.pcg_component_check(components, world_actor)` clean (no `pcg.no_hlod_layer`); graph lint
clean; instance counts in range; no trees on paths, river or village; banks thinned; nothing on
curated compositions; after the HLOD build, forest proxies visible in Hierarchical LOD Coloration.
Run on 5.9.0: a volume with a small grid graph (16 points), its layers and the dump, and a jittered
rock field of 388 points in a 60 x 40 m volume (`mcp-world-building.md` W8). The forest graph is
[not yet run].

## P10. Runtime grass

```python
rings = W.grass_rings(dense_radius_m=128, sparse_radius_m=256, dense_grid_m=32, sparse_grid_m=128,
                      dense_ppm2=None, sparse_ppm2=None)     # densities: the project's, then measured
W.check_hier_grids(["unbounded", 128, 32], landscape_read_grid=128)
```

Graph (template): unbounded level uploads graph parameters once (Attribute Set Processor, 5.7) and
renormalizes weights; 128 m level reads heights (Get Landscape Data with Get Height Only, layer
weights off; or Generate Landscape Textures, 5.7) and grass maps (Generate Grass Maps, Skip Readback
to CPU); 32 m level scatters with a custom HLSL Point Generator into a GPU-backend Static Mesh
Spawner. **Where the grass mask comes from on the GPU:** layer weights are not available on GPU
(icIFFlOyob4 [00:24:12]). Set up landscape grass types fully but with no meshes, paint with them,
and read them with Generate Grass Maps [00:13:36]; the grass-map value biases a random layer pick so
overlapping layers blend [00:18:05]. **Placeholders:** settings order keys grass maps, settings and
assets, so add one placeholder item to every asset array; an empty artist array otherwise collapses
the stream and breaks the keys [00:12:42].

```python
W.runtime_grass_check({"mask_source": "grass_maps", "grass_types_have_meshes": False,
                       "asset_arrays": {"grass": ["SM_Grass_A", "SM_Placeholder"], "rocks": ["SM_Placeholder"]},
                       "placeholder_entries": True, "params_upload_grid": "unbounded",
                       "landscape_read": "height_only", "nanite_instances": True, "ring_handover": "generation_radius"})
```

**Nanite grass and the ring handover:** the talk hands rings over with min and max draw distances;
those do not apply to Nanite instances (Nanite doc; Looman), so with Nanite grass the ring edges are
each grid's generation radius, `W.grass_rings(nanite=True)`, and the handover is checked frame by
frame on the first run [not yet run]. Component:
`W.spawn_pcg_volume(gi_grass, center, size, trigger="AtRuntime", generate=False)`. PCG World Actor
(select it in the Outliner; Python names: treat_editor_viewport_as_generation_source,
enable_world_partition_generation_sources, partition_grid_size): Treat Editor Viewport as Generation
Source on, Enable World Partition Generation Sources on, landscape cache on. Budget:
`W.console("pcg.FrameTime 2")` style per area, with `pcg.RuntimeGeneration.NumGeneratingComponents`
as the concurrency cap. FastGeo option: PCG FastGeo Interop plugin plus
`pcg.RuntimeGeneration.ISM.ComponentlessPrimitives 1` (Experimental). **Teleports:** latency is
worse after a teleport than along a continuous path (icIFFlOyob4 [00:36:44]). Place a PCG Generation
Source component (`unreal.PCGGenSourceComponent`; rn54) at the target before the teleport [not yet
run], alongside the World Partition Streaming Source (P6), wait for both, and cap concurrent
generation with `pcg.RuntimeGeneration.NumGeneratingComponents`.
`W.pcg_component_check(..., teleports=True)` warns while no generation source is planned; CDPR had
not used generation sources much in production yet, so measure the result. Transfers: dump nodes as
`{id: {"title", "gpu", "grid", "skip_readback"}}` and edges (graph nodes read from Python through
`nodes`; else read the yellow arrows on a graph screenshot) and run
`W.find_gpu_transfers(nodes, edges)`. Latency:
`W.generation_lead_check(camera_speed_mps, 256, cull_distance_m, measured_latency_s, build="Test")`,
latency read from a Test build video, frame by frame, with the generation debug draw. For Nanite
grass, `cull_distance_m` is the distance at which a newly generated cell becomes noticeable (inside
the recolored edge), since Nanite ignores cull distances [added]. In editor: [not yet run].

## P11. Headless builds

```python
MAP = "/Game/Maps/L_Valley"
for name, args in W.build_pipeline(MAP, pcg_graphs=["PCG_Forest", "PCG_Rocks"], minimap=False):
    r = ue_run.run_commandlet(UPROJECT, name, args, timeout=7200)
    print(args[1], r["ok"], r["exit_code"], r["log"]["summary"])
    if not r["ok"]:
        break
```

Order: `WorldPartitionLandscapeBuilder` (grass maps, physical materials, Nanite, 5.7),
`PCGWorldPartitionBuilder -IncludeGraphNames=...` (5.4 form; the 5.8 PCG Builder commandlet and PCG
Builder Volume are [not yet run]), `WorldPartitionHLODsBuilder` (HLODs after generated content). A
minimap (`minimap=True`) builds but displays only with Project Settings > Rendering > Enable virtual
texture support (WP doc); `W.project_settings_check` flags it, and RVT blending needs the same
setting (Sensei [00:47:11]). Submitting the results: OFPA changelists are validated and submitted
from inside the editor (View Changelists), since partial submits leave dangling references (WP doc;
source control doc). Split HLOD steps with `W.hlod_builder_args(MAP, "setup")` then `"build"`;
`-DeleteHLODs` needs `allow_delete=True`. Close the editor on this project first (write locks). Map
argument position after `-run=` is [not yet run]. In-editor region builds: Build HLOD for Selection
or Region, or `BuildHLODForActors` / `BuildHLODForVolume` from an Editor Utility (5.8). GATE: exit 0
for each step, no fatal lines, HLOD actors per layer counted in a census.

Run on 5.9.0, on a small map: all three steps exit 0, in 76, 121 and 36 seconds. The landscape
builder saved 16 proxies and the HLOD builder built 22 actors.

**PCG builder.** Without `-GenerateComponentEditingModeNormal` it takes only components in Load As
Preview mode: it generated nothing, logged "No components found to generate" and still exited 0.
`W.pcg_builder_args` adds the switch. With it, on 5.9.0, one volume that held no instance was
generated: exit 0 in 186 seconds, "Generation complete, 2 packages dirtied", the volume and a new
PCG World Actor saved. A separate process then read 388 points (384 rocks, 4 corner stakes). Search
the log for the "No components" line, and count the instances after the build.

## P12. Region-by-region batch edits

```python
# job_region.py, mode="editor", map loaded
import ue_world as W
def main(args):
    def process(actors, tile):
        changed = []
        for a in actors:
            if a.get_actor_label().startswith("SM_Fence"):
                W.set_streaming(a, hlod_layer=None)       # example edit
                changed.append(a.get_name())
        return changed
    return W.region_batch(process, tile_m=256.0, dry_run=args.get("dry_run", True))
```

Dry run first (actor counts per tile). Tiles come from `W.region_tiles` in serpentine order. Save a
map version first; log every changed actor; re-run the validators after. When a job needs the whole
world or C++, write a `UWorldPartitionBuilder` subclass and run it through
`WorldPartitionBuilderCommandlet` (WP doc). Run on 5.9.0 with a read-only `process`: `actors` holds
the tile's actors only, but an actor that crosses a tile edge comes back in each tile it touches,
and actors that are never unloaded (landscape parent, lights) in every tile. Keep the edit safe to
repeat.

## P13. Review tour, stats, handoffs

```python
# job_tour.py, run with mode="latent"
import ue_world as W
def main(args):
    vps = W.tour_viewpoints((0, 0), (2016, 2016), ground_z_m=args["ground_z_m"], named=args["named"])
    return W.tour(vps, args["out_dir"], console_per_view=args.get("console", []))
```

Named viewpoints for the valley: village square, river bank, forest edge, ridge overlook, plus
quadrants and an overview (Dark [00:23:36]; viewpoint list [added]). Passes from `W.REVIEW_CONSOLE`:
`frame` (stat unit, stat gpu), `streaming` in PIE, `hlod_off` / `hlod_on`, `hlod_coloration`
(Hierarchical LOD Coloration; command [not yet run], GUI path in gui-paths), `nanite_overdraw`,
`nanite_triangles` (mode names [not yet run]). Add the terrain captures: cliff close-up, grass in
direct sun, a character on displaced rock. Every capture goes through `ue_review.image_checks(path)`
(all-white or all-black flag) before it is looked at. PIE for streaming:
`LevelEditorSubsystem.editor_request_begin_play()` / `editor_request_end_play()` (doc). Numbers:
`stat unit` per viewpoint, PCG subsystem time from an Insights trace of a Test build (parse with
`ue_stat`), cell loads with `-trace=WorldStreaming` (World Streaming Insights plugin must be enabled
in UnrealInsights config). Handoffs:

```python
sheet = W.budget_sheet(spec, measured={"pcg_gt_ms": 0.18, "frame_ms_by_viewpoint": {...}})
json.dump(sheet, open("handoff/performance_budget.json", "w"), indent=1)
json.dump(W.lighting_handoff(spec, "/Game/Maps/L_Valley", vps), open("handoff/lighting.json", "w"), indent=1)
```

GATE: critique rubric passes; every claim in the report has its capture or number. The tour loop is
[not yet run]. An idle offscreen editor on 5.9.0 may keep an old picture after a light or camera
change: call `ue_review.redraw(150, done_file)`, wait for the file, then shoot in a later call
(`ue_review.screenshot_views` does it).

`redraw` does not wait for texture streaming. On 5.9.0 a painted path on the ground came out as soft
blocks in one session and sharp in another. Look at the ground in every picture. If it is blurred,
set `never_stream` on that texture and shoot again: the path was sharp after that. The flag is saved
with the asset and keeps the full texture in memory, so set it on your own textures, or ask first.

## P14. World rules as validators and a census

Rules that documents only request need a check that fails (Dark, AalP65lrtpo [00:23:04]: "a
validator makes sure that actually happens"). World rules from this skill: tags from the fixed
vocabulary, clutter without collision, no construction-script scatter (170,000 bodies and a 7-minute
map open in Epic's example, Oztalay [00:30:49]), ticking Blueprint types above 10 to 15 placed
instances aggregated (Dark [00:23:04]), data-only Blueprints placed in numbers moved to static
meshes with Asset User Data (Dark [00:27:49]).

```python
# job_world_rules.py, mode="editor", map loaded (load a region first in WP maps, P12)
import ue_world as W
VOCAB = ["ASM", "STL", "Clutter", "ClutterLow", "ClutterMed", "ClutterHigh", "Pick1", "Pick2", "RandScale", "HLOD", "CULL", "intensity"]
def main(args):
    census = W.world_census()
    return {"findings": W.world_rules_check(census, VOCAB), "actors": len(census),
            "validator": W.register_world_validator(VOCAB)}      # per-actor rules on save [verify reach]
```

`register_world_validator` follows the scenario-unreal-pipeline-automation pattern
(`EditorValidatorBase` subclass, `k2_can_validate_asset` / `k2_validate_loaded_asset`,
self-registration each session through `init_unreal.py`); that skill owns the validator framework
and the headless `-run=DataValidation` run, this one delivers the world rules. Construction-script
spawning cannot be read from Python; flag it from a code review or a component count before and
after a rerun [added]. GATE: no `error` findings; warnings answered or handed to
scenario-unreal-gameplay (tick aggregation, Asset User Data classes in C++). Run on 5.9.0: the
census, its check and the registration, not a validation of a real asset.

## Handoffs (moved from SKILL.md in v0.2)

- **Receives from scenario-unreal-pipeline-automation:** meshes passed by `ue_audit`, standard kit
  pieces, DCC heightmaps with their height range; construction failures go back (and to
  scenario-maya-expert, scenario-blender-expert).
- **Receives from scenario-unreal-materials:** the landscape instance and layer list (blend types,
  steep layer, anti-tiling), RVTs with bounds, grass type names, the rock RVT blend, opaque foliage,
  the water surface. Specular is theirs; the world artist reports sheen from the sun capture.
- **Delivers to scenario-unreal-lighting-rendering:** the map, World Bookmarks or `tour_viewpoints`,
  `W.lighting_handoff` (template lights, GPU-only roles outside the Lumen scene, HLOD far-field and
  distance-field flags, Data Layer states).
- **Delivers to scenario-unreal-performance:** `W.budget_sheet` and the tour path.
- **Also:** scenario-unreal-gameplay (streaming and generation sources, Asset User Data, tick
  aggregation); scenario-unreal-pipeline-automation (world rules for its validators);
  scenario-unreal-cinematics (`pcg.FrameTime` pauses, icIFFlOyob4 [00:28:51]); scenario-unreal-vfx
  (destructible placements).
