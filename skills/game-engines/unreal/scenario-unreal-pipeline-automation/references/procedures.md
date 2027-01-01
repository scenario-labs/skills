# Procedures: pipeline automation for Unreal Engine 5.9

**Status (2026-12-28, UE 5.9.0, macOS 27.3, Apple silicon).** Run on 5.9.0: P2 (presets, FBX flags),
P3 and the calls behind P3b, P5 (validators, `validate` job, DataValidation), P6 (headless run and
report), P7, P8 (query and ResavePackages with nothing to fix), P9 (cook, BuildCookRun). Run on
5.8.3 only: `describe` and the 10-file import trial. Still **[not yet run]**: P4 in a loop, the
Python pipeline filter in P2, the raw P3b sketch as written, screenshot comparison in P6, Gauntlet,
P10 to P14. MCP side: [`mcp-pipeline.md`](mcp-pipeline.md). Generated assets: `generated-assets.md`.

Layers, same as the lead skill: `scripts/ue_pipeline.py` (import as `P`) plus the lead's
`<skills>/scenario-unreal-expert/scripts` (`ue_env`, `ue_run`, `ue_remote`, `ue_audit`,
`ue_review`). `P` finds the lead's folder itself. [not yet run] marks a name or behavior no run has
confirmed yet; [added] marks this skill's own rule. Toolkit calls are thin: **P3b shows the engine
calls under the import, P5 the raw validator, P7 the raw screenshot loop, P8 the raw redirector
query**, so a run can be checked, or rebuilt, without the toolkit.

The procedures are written for any batch, from one reimported asset to thousands: a new batch runs
P0 to P9; changed sources run P1 with `previous=` and `policy=` then P3 (P11); a live project
adopting rules runs P5 with an allow list; a build alone runs P9.

```python
# parent-side imports used by every procedure below (system python3)
import sys
SK = "/abs/skills"                     # where the scenario-unreal-* skills live (no spaces is safest)
sys.path[:0] = [SK + "/scenario-unreal-pipeline-automation/scripts", SK + "/scenario-unreal-expert/scripts"]
import ue_pipeline as P
import ue_env
import ue_run
```

---

## P0. Preflight: Mac, engine, project, channel

Run on 5.8.3 and 5.9.0 (`ue_env.preflight`, `project_path_problems`, the pgrep check,
`P.api_presence`).

```python
import subprocess, json
UPROJECT = "/abs/Dev/MyGame/MyGame.uproject"
pf = ue_env.preflight()                       # macOS >= 14.5, Apple Silicon, RAM, Xcode window
print("\n".join(pf["lines"]))                 # Xcode inside the engine's range
eng = ue_env.find_engine()                    # None until the launcher install exists
prj = ue_env.find_project(UPROJECT)
problems = P.project_path_problems(UPROJECT)  # spaces, non-ASCII (Allar 2.1)
need = ["PythonScriptPlugin", "EditorScriptingUtilities", "DataValidation", "PythonAutomationTest"]
plan_plugins = ue_env.plan_plugins(UPROJECT, need)   # what enable_plugins would change
# Write-lock rule (Jamie Dale [01:17:18]): is an editor holding this project?
ps = subprocess.run(["pgrep", "-fl", "UnrealEditor"], capture_output=True, text=True).stdout
editor_open = UPROJECT in ps or prj and prj.get("root", "~") in ps
channel = "in-editor (MCP toolset or PythonRemote)" if editor_open else "headless (ue_run.run_python)"
# Perforce: files another user holds will refuse our save; 5.8's PythonScript commandlet enables
# source control before the script, and run_import_plan(rules={"require_checkout": True}) checks
# out each chunk and stops if checkout fails (Bardoux, MjjkWH0eT3U [00:55:27]).
opened = subprocess.run(["p4", "opened"], capture_output=True, text=True).stdout if prj else ""
print(json.dumps({"engine": bool(eng), "problems": problems, "plugins": plan_plugins, "channel": channel,
                  "p4_opened": opened.count("\n")}, default=str))
```

Gate: no `error:` line, no path problem, channel chosen, no file of the destination opened by
someone else. Interchange Editor and Interchange Framework are on by default (Interchange doc); Data
Validation is on by default (data validation doc). Enabling PythonAutomationTest needs an editor
restart.

---

## P1. Plan and stage the DCC exports (offline)

Pure Python, no Unreal.

```python
EXPORTS = "/abs/Exports/Props"                 # scenario-maya-pipeline-scripting <out>/fbx, or ZBrush/Blender exports
plan = P.plan_imports(
    P.scan_sources(EXPORTS),                   # mesh files, textures <stem>_<ROLE>, sidecars, sha1
    "/Game/MyGame/Art/Props",
    convention="epic",                         # or "allar", once per project
    dcc_manifest=P.read_dcc_manifest("/abs/maya_out/summary.json"),   # presets: skeletal -> handoff
    previous=None,                             # after the first run: P.read_json(".../manifest.json") (P11)
    policy="PL_PropsImport@1",                 # bump when the preset changes: unchanged files then reimport
    project_root="/Game/MyGame",
    master="/Game/MyGame/MaterialLibrary/M_PropMaster",               # from scenario-unreal-materials
    param_map={"base_color": "BaseColor", "normal": "Normal", "pack": "ORM"})
plan["meta"]["pipeline"] = "/Game/MyGame/Pipelines/PL_PropsImport"   # P2
plan["meta"]["category_classes"] = {"walls": "architecture", "foliage": "foliage"}
plan["meta"]["target"] = {"nanite": True, "name": "PC, console, Mac M2+"}
P.stage_plan(plan, "/abs/Staging/Props")       # copies under target names; sources never written
P.write_json("/abs/Staging/plan.json", plan)
print(len(plan["items"]), "items,", len(plan["rejected"]), "rejected")
for r in plan["rejected"]:
    print("REJECTED", r["source"], r["reason"])
for it in plan["items"]:
    for i in it["issues"]:
        print(it["mesh_name"], i["id"], i["msg"])  # D01 units, D02 scale, D03 FBX version, N01...
```

CLI equivalent:
`python3 ue_pipeline.py plan --src /abs/Exports/Props --dest /Game/MyGame/Art/Props --out /abs/Staging/plan.json --master /Game/MyGame/MaterialLibrary/M_PropMaster --param-map '{"base_color":"BaseColor","normal":"Normal","pack":"ORM"}' --dcc-manifest /abs/maya_out/summary.json --project-root /Game/MyGame --pipeline /Game/MyGame/Pipelines/PL_PropsImport --stage /abs/Staging/Props`.

Why stage: Interchange ignores `AssetImportTask.destination_name` for meshes (5.8 API; run on 5.8.3
for FBX and glTF, while a single PNG did take the name); the preset sets "use source name for
asset", and a file staged as `SM_CrateWood_03.obj` became `SM_CrateWood_03` with no rename and no
redirector (run on 5.8.3). The material sidecar `<stem>.materials.json` carries what FBX cannot
(Bardoux, MjjkWH0eT3U [00:06:30]):

```json
{
  "asset_class": "architecture",
  "normal_convention": "opengl",
  "slots": {
    "Frame": { "base_color": "tex/wall_Frame_BC.png", "normal": "tex/wall_Frame_N.png" },
    "Panel": { "BaseColor": "tex/wall_Panel_BC.png", "pack:ORM": "tex/wall_Panel_ORM.png" }
  }
}
```

Gate: items plus rejections equal the scanned files; every rejection has a reason; the staging copy
left the sources byte-identical (the test checks sha1 before and after).

---

## P2. Import policy: a project pipeline preset, and a Python pipeline only when filtering is needed

Run on 5.9.0 (actions `preset` and `flags` as commandlet jobs; every `post_import` row set, `failed`
empty; both FBX flags on) and on 5.8.3 (`describe` too). The Python pipeline filter below is [not
yet run].

```python
job = SK + "/scenario-unreal-pipeline-automation/scripts/ue_pipeline_job.py"
d = ue_run.run_python(UPROJECT, job, args={"action": "describe"})        # real property names on this build
p = ue_run.run_python(UPROJECT, job, args={"action": "preset", "dest": "/Game/MyGame/Pipelines/PL_PropsImport",
                                           "route": "post_import",      # or "file_materials", "interchange_mi" (below)
                                           "master": "/Game/MyGame/MaterialLibrary/M_PropMaster",
                                           "vertex_color": False})      # True only if the master reads vertex color
print(p["result"]["kept"], p["result"]["set"], p["result"]["failed"])   # failed: fix the row names from `describe`
f = ue_run.run_python(UPROJECT, job, args={"action": "flags"})           # Interchange FBX cvars, API presence
stack = ["/Interchange/Pipelines/DefaultAssetsPipeline", "/Game/MyGame/Pipelines/PL_FolderRouting"]
print(P.pipeline_stack_problems(stack))            # P02 Graph Inspector, P03 order (Oq6KbrqkGnw [00:20:22])
```

`kept` true means the preset already existed and nothing was changed. To change it, ask, then pass
`"overwrite": True`. Unattended, use a new `dest` or report it. An overwrite writes the route's rows
again, then your own `settings`, a map of property path to value:
`{"mesh_pipeline.generate_lightmap_u_vs": True}`. Keeping, overwriting, `settings` and the
`file_materials` route ran on 5.9.0.

The policy (`P.PROP_PIPELINE_SETTINGS`, returned by `P.pipeline_settings()`):

- use source name for asset; static meshes only; combine static meshes;
- collision by DCC name (`UCX_` `UBX_` `UCP_` `USP_`, Interchange doc) and no generated collision:
  `fallback_collision_type` NONE keeps custom collision and builds no hull (run on 5.9.0), and the
  class rule adds collision after import, in an editor (a commandlet reports `needs_editor`);
- Build Nanite off at import (decided per mesh, P3); Generate Lightmap UVs off for Lumen (Nanite
  doc);
- **Vertex Color Import Option = Ignore** unless the master reads vertex color (pipeline digest P2
  preset; the Interchange reference lists Replace, Ignore, Override);
- materials not imported (Maya's `lambert1` never becomes an asset; instances come from the plan);
- textures imported separately from staged files with explicit roles.

Enum values are `P.EnumRef` rows resolved inside Unreal; a row whose names do not exist lands in
`failed`, never silently. Run on 5.8.3:

- `InterchangeVertexColorImportOption.IVCIO_IGNORE` exists. `InterchangeMaterialImportOption` has
  only `IMPORT_AS_MATERIALS` (the default) and `IMPORT_AS_MATERIAL_INSTANCES`: "no materials" is
  `material_pipeline.import_materials = False`.
- `common_meshes_properties.recompute_normals` is on by default: Unreal then ignores the normals of
  the file, and a smooth barrel hoop looks faceted [5.9]. The preset rows turn it off; missing
  normals are still computed. `mesh_facts` reads `recompute_normals` in an editor only: in a
  commandlet the engine answers with the default.
- The texture pipeline sits under the material pipeline:
  `material_pipeline.texture_pipeline.import_textures`, `.detect_normal_map_texture` (default on),
  `.flip_normal_map_green_channel`, `.detect_long_lat_cubemap` (default off),
  `.file_extensions_to_import_as_long_lat_cubemap` (default `{"hdr"}`).
- `mesh_pipeline.combine_static_meshes` is deprecated and setting it raises a DeprecationWarning;
  use `combine_static_meshes_behavior = InterchangeCombineStaticMeshesBehavior.ALL`
  (`DO_NOT_COMBINE`, `VISIBLE_ONLY`).
- The engine ships two generic presets, `/Interchange/Pipelines/DefaultAssetsPipeline` and
  `/Interchange/Pipelines/DefaultGLTFAssetsPipeline`. A preset duplicated from the first turned glTF
  materials into `Material` assets in a flat folder; duplicated from the glTF one, it kept material
  instances (parent `/InterchangeAssets/Materials/PBRSurfaceMaterial_MR`) in
  `<file>/StaticMeshes|Materials|Textures` folders. Duplicate the glTF one for glTF sources
  (`ensure_pipeline_preset(..., source=P.GLTF_PIPELINE)`), with the `file_materials` route: the
  default rows import no material.
- The default stack differs per format (`P.default_stack(path)`, run on 5.9.0): glTF gets
  `DefaultGLTFAssetsPipeline` then `DefaultGLTFPipeline`; FBX and OBJ get
  `DefaultFBXOBJAssetsPipeline`; images get `DefaultTexturePipeline`. `override_pipelines` replaces
  all of it. A glTF preset alone gave instances of `PBRSurfaceMaterial_MR`; passing
  `/Interchange/Pipelines/DefaultGLTFPipeline` after it kept the stock glTF parents
  (`MI_Default_Opaque_DS`, or `M_GLTF` with textures imported too).
- In a commandlet, `EditorAssetSubsystem.duplicate_asset` cannot find plugin content
  (`/Interchange/...` is not in that registry) and logs an Error;
  `AssetTools.duplicate_asset(name, folder, unreal.load_asset(source))` works in both channels, and
  `ensure_pipeline_preset` uses it first.

Two material routes for production, chosen per project (`file_materials` keeps the file's own
materials and textures, for a quick look):

| Route                   | Pipeline rows                                                                                                                                      | Use when                                                                                 | Caveat                                                                                                                                                                                                                                         |
| ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `post_import` (default) | Material Import off; one `MI_` per slot created after import from the plan's parameter map (P3b)                                                   | the master's parameter names are the studio's own, several slots, packed maps            | more code; every parameter is checked on the master (M04)                                                                                                                                                                                      |
| `interchange_mi`        | Material Import = Import as Material Instance, Parent Material = master, textures with the mesh, Detect Normal Map on (Interchange doc, Materials) | the master uses the parameter names Interchange fills (base color, normal, roughness...) | Interchange fills only the parameters it knows, by the parent's names (Interchange note, agent translation): map the rest after import, then validate (M02, M04). With no Parent Material it picks its own parents in `/Interchange/Materials` |

Reimport reuses the pipeline stack stored on each asset (Interchange doc, Reimporting Assets): after
changing this preset, bump `policy=` in P1 so unchanged files reimport with the new preset passed
explicitly (P11). Point the project to the preset in Project Settings > Engine > Interchange if
humans import too (Interchange PM [00:12:40]), and hide nothing in it that a scripted import needs:
scripted imports read the preset's defaults [00:39:28].

When unwanted content must never be created (hidden helper meshes, a name filter), add a Python
pipeline after the default one and disable factory nodes plus their dependencies (Interchange PM
[00:31:33], [00:32:39]). Sketch, every Interchange Python name [not yet run] (the doc's sample is
truncated):

```python
# <Project>/Content/Python/pl_filter_by_name.py, imported from init_unreal.py so it exists before
# any stack references it; then create an "Interchange Python Pipeline" asset pointing to the class.
import unreal

@unreal.uclass()
class PipelineFilterByName(unreal.InterchangePythonPipelineBase):
    exclude_substring = unreal.uproperty(str, meta=dict(Category="Filter"))

    @unreal.ufunction(override=True)
    def scripted_execute_pipeline(self, base_node_container, source_datas, content_base_path):  # [not yet run: name, args]
        needle = (self.get_editor_property("exclude_substring") or "").lower()
        if not needle:
            return True
        for uid in base_node_container.get_nodes(unreal.InterchangeStaticMeshFactoryNode):    # [not yet run]
            node = base_node_container.get_node(uid)
            if needle in str(node.get_display_label()).lower():
                node.set_enabled(False)                                                       # [not yet run]
                for dep in node.get_factory_dependencies():                                   # [not yet run]
                    base_node_container.get_node(dep).set_enabled(False)
        return True
```

Debug a pipeline with the Graph Inspector pipeline at the end of a manual import, never in an
automated stack ([00:40:00]).

---

## P3. Headless import job (any batch size)

Run on 5.9.0 as a commandlet job: two FBX, one GLB and one broken file in 16 s. The two-node GLB
became one mesh, the `UCX_` hull was kept, the broken file gave I01 and the others went on. Run on
5.8.3 with 10 fixture files: I03-style name collision, S01 on a meter-scaled OBJ, T01 on a 100 x 60
texture, the skeletal handoff. Checkout under Perforce (SC01) is [not yet run].

```python
res = ue_run.run_python(UPROJECT, job, args={"action": "import", "plan": "/abs/Staging/plan.json",
                                             "chunk": 25}, timeout=4 * 3600)
if not res["ok"]:
    print(res.get("error"), res["log"]["python_errors"][:5], res["log_tail"][-20:])
else:
    r = res["result"]
    print(r["summary"])            # status counts, issue ids, Nanite count, collision kinds, classes
    print(r["report"], r["csv"], r["manifest"], "redirectors:", r["redirectors_found"])
```

What `run_import_plan` does (`scripts/ue_pipeline.py`; raw engine calls in P3b):

- It waits for the asset registry.
- Per item, an Interchange import with `is_automated` and the preset in `override_pipelines`. A
  changed source or policy reimports with the preset passed again: reimport otherwise reuses the
  stack stored on the asset (Interchange doc).
- It renames to the planned name only if the importer disagreed (I02), and refuses when the name is
  already taken (I03). I02 is usual for glTF, which lands in `<file>/StaticMeshes`; a run of three
  GLB files left no redirector (5.9.0).
- With Nanite on, the master needs `used_with_nanite`: the masters of scenario-unreal-materials turn
  the automatic usage flags off, so set the flag before the batch.
- Textures are imported, then compression, sRGB and texture group are set from the role, and the
  green channel is flipped for `opengl` normals.
- One instance per slot from the master; texture parameters are set only if the master has them (M04
  otherwise).
- Facts, then `P.mesh_rules` (class, Nanite, collision, LODs), applied in one pass. The LOD count is
  checked after the LOD group, with an explicit chain when it is short.
- When the pipeline builds a fallback hull (`P.pipeline_builds_hull`, always without a preset),
  existing collision may be that hull, not `UCX_`: it is kept and flagged C02. With the preset
  (`fallback_collision_type` NONE) no hull is built and `UCX_` survives (run on 5.9.0).
- Facts again, then `validate_mesh_facts` / `validate_texture_facts` (L01 count, L02 screen sizes
  decreasing).
- Per chunk: checkout when `rules["require_checkout"]` (stop on failure, SC01),
  `save_loaded_assets(..., only_if_is_dirty=False)`, `unreal.collect_garbage()` (commandlet-safe
  since 5.6). With `True`, 5.9.0 returns True and writes nothing for a saved instance that was only
  re-parented: `set_material_instance_parent` does not mark the package dirty.
- After all: `engine_validate` (every registered validator), the lead's
  `ue_audit.audit_assets(folders, rules, profile="game")`, and `redirectors_under(folders)` from the
  registry.

One exception fails one record (E01), never the run.

**The exit code follows the log.** A commandlet that logged an Error exits 1 although the job itself
finished and returned its result (run on 5.9.0: one broken FBX in the batch, `ok` true, exit 1).

Commandlet facts behind the toolkit (run on 5.8.3; the first three checked again on 5.9.0):
`StaticMeshEditorSubsystem` is None, and the deprecated `EditorStaticMeshLibrary` refuses
(`get_lod_count`, `set_lods`, `add_simple_collisions` return -1, `get_lod_screen_sizes` returns []).
`StaticMesh.get_num_lods()` works, setting the `lod_group` property rebuilds the chain (1 to 4 LODs
for `LargeProp`), and simple collision is counted from `body_setup.agg_geom`
(`get_simple_collision_count` read -1 there and 0 in an editor for a mesh that had a convex hull).
So `apply_mesh_rules` records `needs_editor` when a class needs an explicit LOD chain or added
collision in a commandlet: run those meshes again in an editor. An OBJ without `vt` lines raised a
handled ensure in the Interchange OBJ translator (`UVs.IsValidIndex`), logged as errors, and still
imported.

Numbers to expect: the first run is DDC-heavy (Nanite builds, distance fields, shaders) [added];
measure seconds per file on the 5 to 10 file trial and set the timeout from it. The ScopedSlowTask
dialog is a no-op headless [not yet run].

Verdict: the envelope, not the exit code (a Python failure only logs an error unless
`-ScriptErrorsAreFatal`, 5.5 notes). `ue_run.py` exits 1 when the job is not ok; in Python:
`v = P.job_verdict(res, require_summary_ok=True)`, CLI
`python3 ue_pipeline.py verdict import.json --require-summary-ok`. A raw call without `ue_run`
(`P.python_job_command`) adds `-ScriptErrorsAreFatal`; under `-run=pythonscript` 5.9.0 exits 255 on
an exception with or without it. It must still print a result line.

Gate: `len(records) == items + rejected`; `summary["ok"]` or every failure explained by an issue id;
`job_verdict` exit 0; `stopped` is None (SC01 means a checkout failed and nothing of that chunk was
saved); `redirectors_found` handled in P8; I03 (a planned name already held by another asset) means
the item should have been a reimport.

### P3b. The engine calls under `run_import_plan` (no toolkit)

The calls ran on 5.8.3 through the toolkit (P3); this sketch as written is [not yet run].
`P.api_presence()` checks the names on your build.

What each file goes through, written against `unreal` only, so a reviewer can check the engine calls
behind `P.*` and a run can be rebuilt without the toolkit. Confirmed by the saved 5.8 API page:
`InterchangeManager.get_interchange_manager_scripted`, `create_source_data`, `import_asset` and
`reimport_asset` (both return the imported objects, or None on failure),
`AssetTools.create_asset(..., overwrite_existing)`, `EditorAssetSubsystem` load, save, rename and
checkout calls; `ImportAssetParameters.is_automated` and `override_pipelines`,
`MaterialEditingLibrary` instance calls and the `lod_group` property ran on 5.8.3 through the
toolkit. The sketch uses the editor subsystem: in a commandlet see the facts under P3.

```python
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)        # None in a commandlet (P3)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()   # headless: registry may still scan

PIPELINE = "/Game/MyGame/Pipelines/PL_PropsImport"
MASTER = unreal.load_asset("/Game/MyGame/MaterialLibrary/M_PropMaster")
PARAMS = {"base_color": "BaseColor", "normal": "Normal", "pack": "ORM"}      # from scenario-unreal-materials


def interchange(path, folder, existing=None):
    params = unreal.ImportAssetParameters()
    params.set_editor_property("is_automated", True)                        # no dialog (run on 5.8.3)
    params.set_editor_property("override_pipelines", [unreal.SoftObjectPath(PIPELINE)])  # also on reimport
    if existing is not None:                                                # reads the file named on the asset
        existing.get_editor_property("asset_import_data").scripted_add_filename(path, 0, "")
        return list(mgr.reimport_asset(existing, params) or [])             # stored stack unless overridden
    src = unreal.InterchangeManager.create_source_data(path)
    return list(mgr.import_asset(folder, src, params) or [])


def import_one(staged_mesh, textures, folder, mesh_name, existing=None):
    """textures: [(staged_path, role, T_name)]. Returns the mesh and its dirty assets."""
    meshes = [o for o in interchange(staged_mesh, folder, existing) if isinstance(o, unreal.StaticMesh)]
    if len(meshes) != 1:
        raise RuntimeError("I01: expected 1 static mesh, got %d" % len(meshes))
    mesh, dirty = meshes[0], []
    if mesh.get_name() != mesh_name:                                         # staging should make this rare
        want = folder + "/" + mesh_name
        if eas.does_asset_exist(want):
            raise RuntimeError("I03: %s exists: reimport it instead of importing again" % want)
        eas.rename_loaded_asset(mesh, want)                                  # leaves a redirector (P8)
    by_param = {}
    for path, role, name in textures:
        tex = [o for o in interchange(path, folder) if isinstance(o, unreal.Texture2D)][0]
        linear = role != "base_color"
        tex.set_editor_property("srgb", not linear)
        tex.set_editor_property("compression_settings",
                                unreal.TextureCompressionSettings.TC_NORMALMAP if role == "normal"
                                else unreal.TextureCompressionSettings.TC_MASKS if linear
                                else unreal.TextureCompressionSettings.TC_DEFAULT)
        by_param[PARAMS["pack" if role.startswith("pack") else role]] = tex
        dirty.append(tex)
    mi_name = "MI_" + mesh_name[3:]
    mi = tools.create_asset(mi_name, folder, unreal.MaterialInstanceConstant,
                            unreal.MaterialInstanceConstantFactoryNew(), overwrite_existing=False)
    mel.set_material_instance_parent(mi, MASTER)
    known = set(str(n) for n in mel.get_texture_parameter_names(MASTER))   # M04 when a name is missing
    for param, tex in by_param.items():
        if param in known:
            mel.set_material_instance_texture_parameter_value(mi, param, tex)
    for i in range(len(mesh.get_editor_property("static_materials"))):
        mesh.set_material(i, mi)
    dirty.append(mi)
    # one pass: Nanite, collision, LODs (each rebuilds the mesh)
    nanite = True                                                            # P.nanite_decision(...) decides
    ns = mesh.get_editor_property("nanite_settings")
    ns.set_editor_property("enabled", nanite)
    sms.set_nanite_settings(mesh, ns, apply_changes=True)
    ag = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
    if not (len(ag.convex_elems) + len(ag.box_elems) + len(ag.sphyl_elems) + len(ag.sphere_elems)):  # UCX_ wins
        sms.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.NDOP26)
    if not nanite:
        mesh.set_editor_property("lod_group", "SmallProp")                  # rebuilds the chain (run on 5.8.3)
        if mesh.get_num_lods() < 3:                                          # count anyway
            opts = unreal.EditorScriptingMeshReductionOptions()
            opts.set_editor_property("auto_compute_lod_screen_size", False)
            opts.set_editor_property("reduction_settings", [
                unreal.EditorScriptingMeshReductionSettings(percent_triangles=p, screen_size=s)
                for p, s in ((1.0, 1.0), (0.5, 0.5), (0.25, 0.25))])       # [added] halving chain
            sms.set_lods(mesh, opts)
        sizes = list(sms.get_lod_screen_sizes(mesh))                        # L02: must decrease
        assert all(b < a for a, b in zip(sizes, sizes[1:])), sizes
    dirty.append(mesh)
    return mesh, dirty


def save_chunk(dirty, require_checkout=False):
    if require_checkout and not eas.checkout_loaded_assets(dirty):          # Bardoux: stop, save nothing
        raise RuntimeError("SC01: checkout failed")
    eas.save_loaded_assets(dirty, only_if_is_dirty=False)                   # False: a re-parent is not marked dirty
    unreal.collect_garbage()                                                 # commandlet-safe since 5.6
```

The toolkit adds what this sketch leaves out: plan names and staging, per-slot instances, the class
rules, the OpenGL green-channel flip, texture groups, facts and validation per record, error
isolation per file, reports and manifests.

---

## P4. The same job inside an open editor (write lock)

Run on 5.9.0 through `execute_python`: the same plan imported in the open editor, preset and
explicit LODs included, and the broken file was reported as I01.

A second run of a plan is refused with I04, because its assets exist. To replace them on purpose,
build the plan with `previous=` (a reimport), or pass `rules={"replace_existing": True}` after the
user agreed. Unattended, leave them and report the list.

Option A, 5.9: Epic's MCP server, `execute_python` (full editor Python, the last expression is the
answer):

```python
import sys
sys.path.insert(0, "/abs/skills/scenario-unreal-pipeline-automation/scripts")
import ue_pipeline as P
r = P.run_import_plan("/abs/Staging/plan.json", chunk=25)
{"report": r["report"], "summary": r["summary"]}
```

One call blocks the editor until it returns: slice a long plan into chunks (`plan["items"]`). Each
call starts with empty names, but an imported module stays loaded: after editing the script,
`importlib.reload(P)`.

Option A without MCP, or on 5.8: Python Remote Execution through the lead's client (run on 5.8.3,
not yet on 5.9). It is off by default. `ue_env.enable_remote_execution(project)` turns it on with
the bind address the OS needs, then the editor must restart:

- Windows: `127.0.0.1`.
- macOS and Linux: `0.0.0.0`, since a socket bound to `127.0.0.1` never receives the discovery
  pings. **Any host on the local network can then run code in the editor**: say so first. Use a
  trusted network, or a firewall that drops inbound UDP 6766 from other hosts.

On every OS, any local process can run code in that editor. Set `bRemoteExecution` back to False
when done. Unattended, do not turn it on: use the headless job (P3) if no editor holds the project,
else stop and report.

```python
import ue_remote
pr = ue_remote.PythonRemote(project="MyGame")
pr.open()
code = "\n".join([
    "import sys, json",
    "sys.path.insert(0, %r)" % (SK + "/scenario-unreal-pipeline-automation/scripts"),
    "import importlib, ue_pipeline as P",
    "importlib.reload(P)",
    "r = P.run_import_plan(%r, chunk=25)" % "/abs/Staging/plan.json",
    "print('UE_RESULT ' + json.dumps({'ok': True, 'result': {'report': r['report'], 'summary': r['summary']}}))",
])
out = pr.exec(code)
print(out["ue_result"] or out["errors"])
pr.close()
```

The same call is how scenario-maya-pipeline-scripting can trigger an import right after an export
(Epic used remote execution from Maya for exactly this, Jamie Dale [01:16:47]). Remote Control is
the wrong tool here: it blocks remote UFUNCTION calls by default since 5.8 (release notes).

Option B, a project MCP toolset, for tools a team shares or a client that may not run free Python
(Unreal MCP doc: Python toolsets under a plugin's `Content/Python`, tools serialized on the game
thread, so keep calls short: one chunk per call):

```python
# <Project>/Plugins/AgentPipeline/Content/Python/pipeline_toolset.py  (.uplugin "CanContainContent": true)
import sys
import unreal
import toolset_registry
sys.path.insert(0, "/abs/skills/scenario-unreal-pipeline-automation/scripts")
import ue_pipeline as P


@unreal.uclass()
class PipelineTools(unreal.ToolsetDefinition):
    """Import, validate and report DCC exports with the project's pipeline rules."""

    @toolset_registry.tool_call
    @staticmethod
    def import_plan_chunk(plan_path: str, start: int, count: int) -> str:
        """Import items [start, start+count) of a plan written by ue_pipeline.plan_imports.

        Args:
            plan_path: Absolute path to plan.json, without spaces.
            start: First item index.
            count: Number of items; 25 keeps each call short.

        Returns:
            Absolute path of the report.json written for this chunk.
        """
        plan = P.read_json(plan_path)
        plan["items"] = plan["items"][start:start + count]
        plan["rejected"] = [] if start else plan["rejected"]
        part = plan_path.replace(".json", "_%04d.json" % start)
        P.write_json(part, plan)
        return P.run_import_plan(part, chunk=count)["report"]

    @toolset_registry.tool_call
    @staticmethod
    def validate_folder(folder: str) -> str:
        """Run the pipeline validators on every static mesh and texture under a folder.

        Args:
            folder: Content path such as /Game/MyGame/Art/Props.

        Returns:
            JSON summary with status counts and issue ids.
        """
        import json
        return json.dumps(P.validate_paths([folder])["summary"])
```

Decorator order copied from the doc excerpt; check the shipped
`toolset_registry/toolsets/core/actor.py` [not yet run]. After editing:
`ModelContextProtocol.RefreshTools`, reconnect the client. Await each `call_tool` before the next.

---

## P5. Validators: register, prove, allow-list, run in CI and in the cook

Run on 5.9.0 in a commandlet job: `register_validators` then `engine_validate` (our
`PipelineMeshValidator` and `PipelineTextureValidator` appear in `validator_statistics` with their
durations, beside the C++ validators; two meshes without collision failed with C01). On 5.8.3 the
DataValidation commandlet once failed on an unrelated `LogGameFeatures` error, so read its error
lines before blaming a validator.

```python
# <Project>/Content/Python/init_unreal.py   (runs at editor start, from any Content/Python path)
import sys
sys.path.insert(0, "/abs/skills/scenario-unreal-pipeline-automation/scripts")
try:
    import ue_pipeline
    ue_pipeline.register_validators({
        "project_root": "/Game/MyGame",
        "masters": ["/Game/MyGame/MaterialLibrary/M_PropMaster"],
        "convention": "epic",
    })
except Exception as e:                       # never block editor start-up
    import unreal
    unreal.log_warning("pipeline validators not registered: %s" % e)
# No job launching here: a script imported from init_unreal must guard its entry point with
# `if __name__ == "__main__":` (5.8 batch processor note: fork bomb).
```

The validators (`PipelineMeshValidator`, `PipelineTextureValidator`) filter by class only in
`k2_can_validate_asset` (cheap, Fray [00:31:47]) and run the same pure rules as the import report in
`k2_validate_loaded_asset`, calling `asset_passes` whenever no error was found (a path without
passes or fails is reported "not checked", data validation doc). They run on save (on by default),
from Content Browser > Validate Assets, and in our jobs. The same thing without the toolkit (5.8
override names from the saved API page; `add_validator` and keeping a module-level reference [not
yet run]):

```python
import unreal

@unreal.uclass()
class MeshCollisionValidator(unreal.EditorValidatorBase):
    @unreal.ufunction(override=True)
    def k2_can_validate_asset(self, asset):
        return isinstance(asset, unreal.StaticMesh)          # runs before load: a class test only

    @unreal.ufunction(override=True)
    def k2_validate_loaded_asset(self, asset):
        sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        if sms.get_simple_collision_count(asset) == 0:
            self.asset_fails(asset, unreal.Text("[C01] %s has no simple collision" % asset.get_name()))
        else:
            self.asset_passes(asset)                          # every path: passes or fails
        return self.get_validation_result()


_KEEP = [MeshCollisionValidator()]                            # keep a reference alive for the session
unreal.get_editor_subsystem(unreal.EditorValidatorSubsystem).add_validator(_KEEP[0])
```

Cost: 5.8 reports each validator's duration during cook (`DataValidation.ReportCookValidationStats`,
on by default; data validation note, cross-source). Read the stats block of the cook log
(`grep -i validat <cook log>`; exact wording [not yet run]) and keep ours from dominating. Locally,
`validate_paths(...)["cost"]` gives our rules' own seconds per asset (load plus facts plus rules): a
validator that needs more than a class test in `k2_can_validate_asset`, or loads other assets, is
the usual culprit.

Prove each rule before trusting it (Fray [01:46:04]): make one small fixture file per rule (S01 unit
error, T01 non-power-of-two, name collision, broken file). A new rule gets a new fixture, and the
run must show it failing for the right reason before the fix.

CI, three layers, because none covers the others:

```python
ALLOW = "/abs/ci/validation_allow.json"
v = ue_run.run_python(UPROJECT, job, args={"action": "validate", "paths": ["/Game/MyGame"]}, timeout=3600)
recs = v["result"]["records"] if v["ok"] else []
allow = set(P.read_json(ALLOW)) if __import__("os").path.isfile(ALLOW) else P.allow_list_from(recs)
new = P.new_issues(recs, allow)              # red must mean new (Fray [00:38:07])
dv = ue_run.run_commandlet(UPROJECT, "DataValidation")   # C++ rules, plus ours if init_unreal.py registers them
print(len(new), "new errors;", "DataValidation ok" if dv["ok"] else dv["log"]["errors"][:5])
# third layer: the cook in P9 carries -RunAssetValidation -RunMapValidation -ValidationErrorsAreFatal
```

Where Python validators run (run on 5.9.0):

- **DataValidation**: yes, when `Content/Python/init_unreal.py` registers them. Both of ours
  reported C01 there and the commandlet exited 1. Without that file only C++ rules ran.
- **Cook**: never. `BaseEditor.ini` lists `Cook` under `DisablePythonForCommandlet`, and the log
  says "Python disabled via config setting". A fatal-validation cook passes with C01 meshes in it.
- So keep the `validate` job or DataValidation in front of the cook [added].

`P.validation_messages(log)` turns the `[AssetLog]` lines into asset and message pairs. On a live
project, write the first run's errors to the allow list, then burn it down (Fray: "faster than you
think"). The `validate` job waits for the asset registry before listing (`wait_for_completion()`,
5.8 batch example) because headless it may still be scanning.

---

## P6. Automation tests: Python editor tests, headless run, report

Run on 5.9.0 with the PythonAutomationTest plugin enabled (off by default; without it
`unreal.AutomationScheduler` is absent, on 5.8.3 too). What the runs showed:

- One file `test_*.py` under `Content/Python` is one test, named by its path:
  `Editor.Python.<Project>.Tests.test_pipeline_rules`.
- **Unreal runs the file, not its functions.** A file that only defines `test_*` functions, one of
  them failing on purpose, passed. Call them under `__main__`, or through Epic's `TestRunner`.
- A raised exception fails the test, in a plain function, a `TestRunner` test and a latent command.
- **The process exited 0 with three tests failed**, although the log said `EXIT CODE: -1`. Judge by
  the report: `P.parse_automation_report`.
- `Automation RunTest` and `RunTests` both ran the matching tests.

```python
# <Project>/Content/Python/Tests/test_pipeline_rules.py    Import the P5 fixture files with P3 first.
import unreal
import ue_pipeline as P                                     # on sys.path through init_unreal.py (P5)
from automation_test.unittest_utilities import TestRunner, expect

FIXTURES = "/Game/MyGame/Tests/Pipeline"
runner = TestRunner()


@runner.add_test
def test_unit_error_is_flagged():
    mesh = unreal.load_asset(FIXTURES + "/Crates/CrateMeters/SM_CrateMeters")
    expect(mesh is not None).to_be(True)                    # fixture missing: import it with P3 first
    expect("S01" in [i["id"] for i in P.validate_mesh_facts(P.mesh_facts(mesh))]).to_be(True)


@runner.add_test
def test_clean_crate_passes():
    mesh = unreal.load_asset(FIXTURES + "/Crates/CrateWood_03/SM_CrateWood_03")
    issues = P.validate_mesh_facts(P.mesh_facts(mesh), {"project_root": "/Game/MyGame"})
    expect([i for i in issues if i["severity"] == "error"]).to_be([])


if __name__ == "__main__":                                  # without this line nothing above runs
    runner.run_all()
```

A latent test lives in its own file: the decorator schedules it when the file runs, so it needs no
`__main__` block. A screenshot comparison needs a rendering editor and is [not yet run]:

```python
import unreal


@unreal.AutomationScheduler.add_latent_command
def screenshot_matches_reference():
    task = unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, "PipelineCrate")
    while not task.is_task_done():
        yield
    unreal.AutomationLibrary.compare_image_against_reference("PipelineCrate", "PipelineCrate", 0.02)
```

Run and read:

```python
REPORT = "/abs/ci/automation"
cmd = P.automation_command(UPROJECT, ["Editor.Python"], REPORT, engine=eng)          # -nullrhi: no screenshots
subprocess.run(cmd, timeout=3600)
print(P.parse_automation_report(REPORT))   # ok, failed, failures[name, errors]
shots = P.automation_command(UPROJECT, "Editor.Python.MyGame.Tests.test_pipeline_rules", REPORT, rendering=True, engine=eng)
```

Rules from the sources: any error log fails a test, so a smoke test needs no assert, only a clean
log and a 0.5 to 1 s settle (Fray [01:04:47], [01:03:07]); Epic's Smoke flag means under 1 s each
(automation doc), so tag slow walk-throughs as Product or Stress; do not assume editor state, clean
up files (Test Design Guidelines); Blueprint functional tests take their name from the actor label
and their time limit doubles as a speed check (Hamilton [00:22:12], [00:26:46]). Tiers: push
(validators and fast tests), build (full suite), weekend (packaged smoke) (Fray [01:31:46]). Review
any AI-written test: it must fail when the bug is put back (Fray [02:02:02]).

Gauntlet from the terminal:
`P.gauntlet_command(UPROJECT, test="UE.EditorAutomation", build="editor", runtest="Editor.Python")`
for editor tests, `test="UE.TargetAutomation", build=<staged build>` for packaged ones (Gauntlet
doc) [not yet run: on Mac].

---

## P7. Contact sheet review

Run on 5.9.0: three meshes, 36 s, no blank frame. Read the picture as well as the checks: a two-node
GLB showed its small second part beside the body, which no number flagged.

```python
import glob, os
meshes = [r["mesh_path"] for r in P.read_json(REPORT_JSON)["records"] if r.get("status") in ("pass", "warn", "fail") and r.get("facts")]
shots = ue_run.run_python(UPROJECT, SK + "/scenario-unreal-pipeline-automation/scripts/ue_contact_sheet_job.py",
                          args={"meshes": meshes, "out_dir": "/abs/review/shots",
                                "level": "/Game/MyGame/Dev/L_Lookdev"},          # from scenario-unreal-lighting-rendering
                          mode="latent", timeout=3600)
import ue_review
pngs = sorted(glob.glob("/abs/review/shots/*.png"))
rev = ue_review.review_images(pngs, sheet="/abs/review/sheet.png")   # image_checks per frame + a tiled PNG
P.contact_sheet_html([{"path": f["path"], "caption": os.path.basename(f["path"]),
                       "flags": [l for l in f["verdict"] if l.startswith(("error", "warn"))]} for f in rev["frames"]],
                     "/abs/review/index.html")
print(rev["errors"], rev["warnings"])   # then LOOK at sheet.png: an agent approved an all-white frame once (lDf_y-YPELo [00:17:29])
```

The loop inside `ue_contact_sheet_job.py`, without the toolkit: it needs editor ticks and rendering,
so it runs in a rendering editor (`ue_run.run_python(..., mode="latent")`, or a Python automation
test run with `Automation RunTest` in the GUI binary), never in the commandlet (no level, no
rendering) or under `-nullrhi`. Screenshot calls from the automation doc (Screenshot Support);
camera and FOV from the 5.8 Level Editor Subsystem notes; `P.frame_camera` is pure:

```python
import os
import unreal
import ue_pipeline as P


@unreal.AutomationScheduler.add_latent_command          # automation-test form; ue_run's latent mode drives the same generator
def contact_sheet(meshes=("/Game/MyGame/Art/Props/Crates/CrateWood_03/SM_CrateWood_03",), out_dir="/abs/review/shots"):
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les.load_level("/Game/MyGame/Dev/L_Lookdev")        # closes the current level without saving
    les.set_level_viewport_fov(40.0, les.get_active_viewport_config_key())   # horizontal, clamped 5 to 170
    for path in meshes:
        mesh = unreal.load_asset(path)
        actor = actors.spawn_actor_from_object(mesh, unreal.Vector(0, 0, 0))
        box = mesh.get_bounding_box()
        mn, mx = box.get_editor_property("min"), box.get_editor_property("max")
        cam = P.frame_camera([mn.x, mn.y, mn.z], [mx.x, mx.y, mx.z], fov_deg=40.0)
        ues.set_level_viewport_camera_info(unreal.Vector(*cam["location"]),
                                           unreal.Rotator(pitch=cam["rotation"][0], yaw=cam["rotation"][1], roll=0.0))
        for _ in range(30):                              # settle: let streaming and lighting catch up
            yield
        task = unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, os.path.join(out_dir, mesh.get_name() + ".png"))
        while not task.is_task_done():                   # the editor must tick for the file to appear
            yield
        actors.destroy_actor(actor)
```

Then on the parent side `ue_review.review_images` (numeric check of every frame) before anyone,
human or model, judges the look.

What to look for (pipeline digest): scale next to a mannequin, pivot, normal map green channel
(bumps inverted means the convention was wrong), texture on the right slot, no default grid
material; on a sample, collision in the collision view mode and LOD transitions with `r.ForceLOD 1`
to `3` on non-Nanite meshes. An M2 or later can show Nanite and VSM; an M1 could not (macOS doc).

---

## P8. Redirectors and resave

Run on 5.9.0: the registry query (empty after a staged import) and the ResavePackages commandlet (15
s, exit 0). `EditorAssetSubsystem.rename_asset` on a master with instances left no redirector there:
the instances were updated and saved in the same job. Fixing a real redirector is [not yet run].

```python
if r["redirectors_found"]:                        # from the registry, not from our rename count
    # editor closed; under Perforce -autocheckout (read-only files cannot be resaved otherwise),
    # then a human submits, or -autocheckin on an automated run (naming doc)
    out = ue_run.run_commandlet(UPROJECT, "ResavePackages", ["-fixupredirects", "-autocheckout", "-projectonly"])
    print(out["ok"], out["log"]["summary"])
```

The measurement, raw (AssetData fields `package_name`, `asset_class_path.asset_name`, run on 5.8.3);
`P.redirectors_under(folders)` wraps it:

```python
import unreal
reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.wait_for_completion()
left = [str(d.package_name) for d in reg.get_assets_by_path("/Game/MyGame/Art/Props", recursive=True)
        if str(d.asset_class_path.asset_name) == "ObjectRedirector"]
print(len(left), left[:10])
```

Spelling: the naming doc's prose says `-FixupRedirectors`, its example `-fixupredirects`; use the
example (accepted on 5.9.0). Fix redirectors before deleting anything renamed, and before cooking
(the Zen loader ignores core redirects). After an engine upgrade, resave the whole project once so
loads stop paying the PostLoad upgrade path (Ari [00:10:13]): same commandlet without
`-fixupredirects`.

---

## P9. Cook, package, boot

Run on 5.9.0 with a content-only project: `P.cook_command` cooked 619 packages in 36 s, and
`P.package_command` built, cooked, staged, packaged and archived a 958 MB Development `.app` in 122
s with Xcode 27.3 (ad hoc signature, "Sign to Run Locally"). The app was not launched; Gauntlet is
[not yet run].

```python
import os
ini = os.path.join(os.path.dirname(UPROJECT), "Config", "DefaultEngine.ini")
with open(ini, encoding="utf-8") as fh:
    patched = P.zen_ci_patch(fh.read())            # [Zen.AutoLaunch] LimitProcessLifetime=false (5.8 notes)
# write `patched` back only on CI machines, after a versioned copy of the ini (never-delete rule)
cmd = P.package_command(UPROJECT, "/abs/Builds/MyGame_Dev", platform="Mac", config="Development")
print(P.shell_line(cmd))
assert not [x for x in P.buildcookrun_problems(cmd) if x.startswith("error")]
b = ue_run.run_uat(cmd[1:], timeout=6 * 3600)
u = P.parse_uat_log("\n".join(b["log_tail"]))    # or the full stdout.log in b["job_dir"]
apps = [os.path.join(dp, d) for dp, ds, _ in os.walk("/abs/Builds/MyGame_Dev") for d in ds if d.endswith(".app")]
boot = ue_run.run_uat(P.gauntlet_command(UPROJECT, test="UE.BootTest", build="local")[1:], timeout=3600)
print(b["ok"], u["ok"], apps, boot["ok"])
```

The command (lead's builder plus `-nop4`):
`RunUAT.sh BuildCookRun -project=... -platform=Mac -clientconfig=Development -unattended -utf8output -build -cook -stage -pak -package -iostore -archive -archivedirectory=... -additionalcookeroptions="-RunAssetValidation -RunMapValidation -ValidationErrorsAreFatal" -nop4`.
Flags from the batch sources:
`-project -platform -clientconfig -build -cook -stage -pak -package -archive`; the rest [added],
accepted on 5.9.0. Package is its own stage: without `-package` the archive holds staged files, not
a finished `.app` (UAT doc; Josh Adams [00:19:48]); `buildcookrun_problems` warns.

Reference line, never hand-typed (UAT doc, Command Line): in the editor, Platforms > Project
Launcher > add a custom profile for Mac, Development, by-the-book cook, package and archive; run it
once; copy the Output Log line after `BuildCookRun` into `ci/launcher_buildcookrun.txt` (versioned).
Then:

```python
with open("/abs/ci/launcher_buildcookrun.txt", encoding="utf-8") as fh:
    diff = P.buildcookrun_diff(cmd, fh.read())    # missing / extra / differ, path values ignored
print(diff)   # decide each flag: adopt the launcher's, or keep ours with a reason (e.g. cook validation)
```

CLI:
`python3 ue_pipeline.py compare-launcher --project ... --archive ... --launcher ci/launcher_buildcookrun.txt`
(exit 1 while flags are missing or differ).

Iterating on content, not shipping: `P.cook_command(UPROJECT)` cooks only
(`-run=cook -targetplatform=Mac` with fatal validation) and catches cook errors without packaging;
against Zen, `package_command(..., incremental=True)` adds `-cookincremental` (Beta; off by default,
so every cook above was a full one).

Mac specifics (Josh Adams, uxdEt9XXKb8): Xcode assembles and signs the app "whether or not you edit
in Xcode" [00:03:33]; a content-only BuildCookRun called `xcodebuild` too (run on 5.9.0); 5.9
accepts 15.2 to 27.9 (`Engine/Config/Apple/Apple_SDK.json`), 5.8 wanted 26.0 to 26.1.x (macOS doc);
command-line builds regenerate the Xcode project each time [00:28:26]; `-distribution` makes an
`.xcarchive` with dSYMs; build machines sign with an App Store Connect `.p8` key of the smallest
sufficient role [00:13:34]; a received zip gets the quarantine attribute:
`xattr -dr com.apple.quarantine MyGame.app` [added exact command]. Incremental cook against Zen:
`package_command(..., incremental=True)` adds `-cookincremental` (Beta).

Gate: UAT exit 0, `.app` in the archive, BootTest passes, no error lines; then hand the archive
path, UAT verdict, BootTest result and changelist to QA and scenario-unreal-performance.

---

## P10. Batch processor for thousands of assets (5.8)

[not yet run].

```python
# <Project>/Content/Python/pipeline_batch.py   imported from init_unreal.py so the uclass is registered
import json
import unreal


@unreal.uclass()
class PipelineBatch(unreal.Object):
    @unreal.ufunction(static=True, params=[str], ret=str)
    def audit_one(args_json):
        import ue_pipeline as P
        a = json.loads(args_json)
        mesh = unreal.load_asset(a["asset"])
        issues = P.validate_mesh_facts(P.mesh_facts(mesh), a.get("rules")) if mesh else [{"id": "I01", "severity": "error", "msg": "missing"}]
        return json.dumps({"asset": a["asset"], "errors": [i["id"] for i in issues if i["severity"] == "error"]})


if __name__ == "__main__":        # critical: init_unreal imports this module (5.8 notes: fork bomb)
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.wait_for_completion()
    assets = [str(d.package_name) for d in reg.get_assets_by_path("/Game/MyGame", recursive=True)]   # [not yet run]
    job = {"function": "/Game/Python/pipeline_batch_PY.PipelineBatch:audit_one",               # [not yet run: path format]
           "arguments": [{"asset": a} for a in assets]}
    print(unreal.BatchProcessLibrary.run_batch(json.dumps(job), num_workers=8))
```

Command line: `UnrealEditor MyGame -run=BatchProcessCommandlet Jobs.json -numworkers=8`, results in
`Saved/MultiprocessResults/results.txt`, read with `P.parse_batch_results(path)`. Use it for audits
over tens of thousands of assets; a few hundred do not need it.

---

## P11. Reimport only what changed

Planned offline against the last manifest; the reimport passes the preset.

```python
old = P.read_json("/abs/runs/2026-09-20/manifest.json")          # written by every run_import_plan
plan = P.plan_imports(P.scan_sources(EXPORTS), "/Game/MyGame/Art/Props", previous=old,
                      master="/Game/MyGame/MaterialLibrary/M_PropMaster")
print([(i["mesh_name"], i["action"], i["reason"]) for i in plan["items"]])
new = {__import__("os").path.basename(i["source"]): {"sha1": i["sha1"]} for i in plan["items"]}
print(P.publish_diff(old, new)["removed"])    # sources that are gone; it compares mesh files only
bumped = P.plan_imports(P.scan_sources(EXPORTS), "/Game/MyGame/Art/Props", previous=old, policy="PL_PropsImport@2")
print([(i["mesh_name"], i["reason"]) for i in bumped["items"] if i["action"] == "reimport"])
```

The manifest holds a hash of the mesh file, of each texture and of the material sidecar, so the plan
knows what changed (four runs over three GLB props on 5.9.0 rewrote only the changed packages):

- `skip`: nothing changed. An asset that is gone from the project fails with I05.
- `reimport` with `changed` names: only those assets are imported and saved. A new material sidecar,
  a new set of textures or a new policy redoes the whole prop.
- `recheck`: nothing changed, but the last run ended with errors. The assets are validated again and
  not rewritten, so a known fault stays red until it is fixed.
- A prop whose last import broke off is imported again.
- An older manifest without texture hashes reimports every prop once.

Mesh `reimport` items go through `InterchangeManager.reimport_asset`, which takes no path: it reads
the file named on the asset. After a move to another staging folder it read the old copy again and
the batch passed (5.9.0). `import_source` therefore writes the new path on the asset first
(`asset_import_data.scripted_add_filename`), and fails when the asset names another file afterwards.
In a script of your own, do the same, then compare the size in the engine with the source.

Each asset also stores the stack it was imported with and reimport reuses it (Interchange doc), so
`import_source` passes the preset in `override_pipelines` on reimport too; and a preset change with
unchanged sources is still a reimport: bump `policy=` and the plan marks those items `reimport` with
the reason `import policy <old> -> <new>` (the manifest stores the policy per source). The reimport
conflict window can no longer keep material assignments: change the source or reassign by script.

Passing the preset is not enough: with its default `reimport_strategy`, `APPLY_NO_PROPERTIES`, a
reimport changes the source data and no setting [5.9]. A new policy left `recompute_normals` as it
was on three props. `import_source(..., apply_settings=True)` applies the preset's settings; the
import job passes it whenever the whole prop is redone, and leaves settings alone when only a source
changed.

Removed sources are reported, never deleted automatically (check
`find_package_referencers_for_asset` and ask before any delete; `delete_asset` is a force delete
that may clear undo, 5.8 API).

---

## P12. A button for humans (Editor Utility)

[not yet run]. No offline test (Blueprint asset).

The agent needs no button; artists do. Build an Asset Action Utility (Content Browser > Editor
Utilities > Editor Utility Blueprint > Asset Action Utility), set Supported Classes first
(StaticMesh; empty SupportedClasses is a data validation error in 5.8), add a function whose body is
one Execute Python Script node (the supported bridge; Python-defined Blueprint Function Libraries
are not, Python doc):

```python
# body of the Execute Python Script node (input pin: none; output pin: report_path)
import unreal, ue_pipeline as P
sel = [a for a in unreal.EditorUtilityLibrary.get_selected_assets() if isinstance(a, unreal.StaticMesh)]
res = P.validate_paths([a.get_path_name().split(".")[0] for a in sel])
report_path = P.write_report(res["records"], unreal.Paths.project_saved_dir() + "PipelineReports/manual")["json"]
unreal.log("pipeline check: %s" % res["summary"])
```

Wrap edits in one transaction so Undo reverts the batch (Oztalay, m6mJ9r7ytks [00:05:10]); for long
jobs use an Editor Utility Task that always calls Finish Executing Task [00:22:03].

---

## P13. Datasmith (CAD, archviz) import

[not yet run]. No offline test.

```python
import unreal
scene = unreal.DatasmithSceneElement.construct_datasmith_scene_from_file("/abs/cad/plant.udatasmith")
if scene is None:
    raise RuntimeError("Datasmith could not read the file")
opts = scene.get_options(unreal.DatasmithImportOptions)
opts.base_options.scene_handling = unreal.DatasmithImportScene.NEW_LEVEL   # headless: load or create a level first [not yet run]
tess = scene.get_options(unreal.DatasmithCommonTessellationOptions)
if tess:
    tess.options.chord_tolerance, tess.options.max_edge_length, tess.options.normal_tolerance = 0.1, 0, 30
result = scene.import_scene("/Game/MyGame/CAD/Plant")
ok = result.import_succeed
scene.destroy_scene()        # frees memory
print(ok)                    # then P3-style post-processing (names, collision, Nanite) on the created assets
```

Do most edits after import: pre-import scene filtering is bypassed on reimport (Datasmith doc),
unlike Interchange pipelines, which are stored on the asset.

---

## P14. CI script (tiers)

[not yet run]. The shell calls the CLI (`plan`, `verdict`, `compare-launcher`, `package`,
`parse-uat`) and the lead's `ue_run.py`.

```bash
#!/bin/bash
# ci_pipeline.sh  PUSH | BUILD | WEEKEND     (project path without spaces; editor closed on this machine)
# Exit codes: every step is judged by its own verdict, never by the engine's exit code alone.
set -euo pipefail
TIER="${1:-PUSH}"
SK=/abs/skills
P="$SK/scenario-unreal-pipeline-automation/scripts"
R="$SK/scenario-unreal-expert/scripts"
PROJ=/abs/Dev/MyGame/MyGame.uproject
OUT=/abs/ci/$(date +%Y%m%d-%H%M%S)
mkdir -p "$OUT"
POLICY=PL_PropsImport@3 # bump when the preset changes
python3 "$P/ue_pipeline.py" plan --src /abs/Exports/Props --dest /Game/MyGame/Art/Props --out "$OUT/plan.json" \
  --previous /abs/ci/last/manifest.json --pipeline /Game/MyGame/Pipelines/PL_PropsImport --policy "$POLICY" \
  --stage "$OUT/staging"
python3 "$R/ue_run.py" --project "$PROJ" --timeout 14400 "$P/ue_pipeline_job.py" -- \
  "{\"action\": \"import\", \"plan\": \"$OUT/plan.json\", \"out_dir\": \"$OUT/import\"}" >"$OUT/import.json" || true
python3 "$P/ue_pipeline.py" verdict "$OUT/import.json" --require-summary-ok # red on a crashed or failed job
python3 "$R/ue_run.py" --project "$PROJ" --commandlet DataValidation >"$OUT/dv.json"
[ "$TIER" = PUSH ] && exit 0
SC=${P4PORT:+-autocheckout} # Perforce: read-only files need a checkout to resave
python3 "$R/ue_run.py" --project "$PROJ" --commandlet ResavePackages -- -fixupredirects $SC -projectonly >"$OUT/resave.json"
python3 "$P/ue_pipeline.py" compare-launcher --project "$PROJ" --archive "$OUT/build" \
  --launcher /abs/ci/launcher_buildcookrun.txt >"$OUT/launcher_diff.json" || echo "launcher diff: review $OUT/launcher_diff.json"
python3 "$P/ue_pipeline.py" package --project "$PROJ" --archive "$OUT/build" --run >"$OUT/uat.log" 2>&1 && RC=0 || RC=$?
python3 "$P/ue_pipeline.py" parse-uat "$OUT/uat.log" # red on a failed build, with its errors
[ "$RC" = 0 ]
UE_ROOT="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}"
[ "$TIER" = WEEKEND ] && "$UE_ROOT/Engine/Build/BatchFiles/RunUAT.sh" RunUnreal \
  -project="$PROJ" -platform=Mac -configuration=Development -build=local -test=UE.BootTest
cp "$OUT/import/manifest.json" /abs/ci/last/manifest.json 2>/dev/null || true
```

Run it identically on a workstation and the build machine (Hamilton [00:25:15]); keep known failures
disabled rather than red so a new break shows (Hamilton [00:28:26]); zero warnings as the target
(Ari [00:19:59]); push when you can watch for about an hour (Fray [01:56:41]).
