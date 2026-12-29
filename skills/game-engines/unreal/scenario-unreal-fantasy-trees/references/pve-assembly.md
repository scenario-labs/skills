# Assemble the plant in PVE from Python

Read this to build the two-palette graph of a rigid tree with a script. Run in UE 5.9.0 on macOS.
PVE is experimental, so confirm names with `list_node_types()` and `get_node_schema(type)` in
another version.

## Set up the project

- Enable the plugins `ProceduralVegetationEditor`, `GeometryScripting` and `PythonScriptPlugin`.
- Set `r.Nanite.Foliage=True` under `[/Script/Engine.RendererSettings]` in `DefaultEngine.ini`. It
  is read at startup. `get_export_support()` must then show all three fields true. Otherwise the
  parts are merged and `Voxelize` is not applied.
- Import the stock and the crown as one static mesh each, and **save** them. A skeletal export makes
  its own copy of each part: `SKM_<part>` and `SK_<part>`, beside the static mesh. Check before the
  first export that both names are free, because `overwrite_existing=False` does not protect them.
  PVE rebuilds a copy only when the file of the static mesh is newer, so an unsaved change exports
  the old shape.
- Turn on `used_with_nanite`, `used_with_skeletal_mesh`, `used_with_voxels` and
  `used_with_nanite_assemblies` on both parent materials, then save them. A game build shows the
  default material when a flag is missing.
- Execution and export finish on later editor ticks. Run the script with `ue_run.py --mode latent`
  and `yield` while waiting. A commandlet never finishes them.

## Import both parts the same way

The OBJ importer negates Y: a point at (x, y, z) in the fitted frame lands at (x, -y, z) in Unreal.
Both parts flip together, so the grafts still meet. Flip Y on any socket or root measurement you
take from the OBJ into the map.

```python
# First script: import. Run it with --mode latent too: a commandlet cannot compile materials.
import unreal

SOURCE = "<folder that holds SM_Stock.obj and SM_Crown.obj>"


def import_part(path, folder, keep_normals):
    pipeline = unreal.InterchangeGenericAssetsPipeline()
    meshes = pipeline.get_editor_property("mesh_pipeline")
    # The crown has one OBJ group per shoot. Combine them, or each becomes its own mesh.
    meshes.set_editor_property("combine_static_meshes_behavior",
                               unreal.InterchangeCombineStaticMeshesBehavior.ALL)
    # Normals are recomputed by default, which discards the crown's seam and cap normals.
    pipeline.get_editor_property("common_meshes_properties").set_editor_property(
        "recompute_normals", not keep_normals)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(pipeline.get_path_name())]
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    if not manager.import_asset(folder, manager.create_source_data(path), params):
        raise RuntimeError(f"Import failed: {path}")
    if not unreal.EditorAssetLibrary.save_directory(folder):
        raise RuntimeError(f"Could not save {folder}")


def main(args=None):
    # The stock file must hold smooth normals or none, never flat ones. See below.
    import_part(f"{SOURCE}/SM_Stock.obj", "/Game/Tree", keep_normals=False)
    import_part(f"{SOURCE}/SM_Crown.obj", "/Game/Tree", keep_normals=True)
```

The asset takes the name of the file. Pass `keep_normals=True` for the crown.

Check the normals of the stock **before** the import. A sculpt is often flat shaded, and `Voxelize`
then tears holes in solid wood. `recompute_normals` does not repair it, because it keeps the hard
edges of the file. Write one smooth normal per point, or export the file without normals (no `vn`
lines, and faces as `v/vt`) and let the import compute them. Both gave a solid trunk from the same
points in UE 5.9.0.

## Build, execute and export

```python
# Second script: build, execute, export.
import re

import unreal

FOLDER = "/Game/PVE"
FLAT = "(EditorCurveData=(Keys=((Value=1.000000),(Time=1.000000,Value=1.000000))))"


def change(owner, name, **values):
    """Struct properties are copies: read, change, write back."""
    struct = owner.get_editor_property(name)
    for key, value in values.items():
        struct.set_editor_property(key, value)
    owner.set_editor_property(name, struct)


def flat_ramp(struct, name):
    ramp = struct.get_editor_property(name)
    ramp.import_text(FLAT)
    return ramp


def build(pve, stock, crown):
    graph = pve.create_graph("PVE_Tree", FOLDER)

    def add(kind, name):
        node = pve.add_node(graph, kind, name).node
        return node, node.get_settings()

    grower, s = add("ProceduralVegetationGrower", "Carrier")
    params = s.get_editor_property("grower_params")
    # One stem, 20 cm tall: hidden inside the bole.
    change(params, "trunk_growth", max_generation=1, plant_target_length=0.2, segment_length=0.05)
    params.set_editor_property("growth_cycles", 8)
    s.set_editor_property("grower_params", params)
    mesher, _ = add("ProceduralVegetationMesher", "Mesher")
    bones, s = add("ProceduralVegetationBoneReduction", "Bones")
    s.set_editor_property("strength", 1.0)
    chain = [grower, mesher, bones]
    for name, mesh in (("Stock", stock), ("Crown", crown)):
        palette, s = add("ProceduralVegetationFoliage", "Palette" + name)
        entry = unreal.PVFoliageInfo()
        entry.set_editor_property("mesh", mesh)
        s.set_editor_property("foliage_infos", [entry])
        spread, s = add("ProceduralVegetationFoliageDistributor", "Place" + name)
        s.set_editor_property("mode", unreal.PVDistributionSettingsMode.PARAMETRIC_SETTINGS)
        p = s.get_editor_property("parametric_settings")
        basis = type(p.get_editor_property("spacing_settings").get_editor_property("spacing_basis"))
        change(p, "spacing_settings", spacing_basis=basis.BRANCH, branch_density=1,
               relative_start=0.0, relative_end=0.05)
        change(p, "phyllotaxy_settings", minimum_node_buds=1, maximum_node_buds=1)
        angles = p.get_editor_property("angle_settings")
        change(p, "angle_settings", axil_angle=90.0,
               axil_angle_ramp=flat_ramp(angles, "axil_angle_ramp"))
        scales = p.get_editor_property("scale_settings")
        change(p, "scale_settings", scale_ramp=flat_ramp(scales, "scale_ramp"))
        s.set_editor_property("parametric_settings", p)
        graph.add_edge(palette, "Out", spread, "Foliage")
        chain.append(spread)
    chain.append(add("Export", "Out")[0])
    for left, right in zip(chain, chain[1:]):
        graph.add_edge(left, "Out", right, "In")
    return graph


def finish(result):
    while not result.is_complete:
        yield
    # PVE reports a failed node or a refused save in the value, with no error.
    if result.error or not result.value.succeeded:
        raise RuntimeError(result.error or result.value.export_text())
    unreal.log(result.value.export_text())


def export(pve, graph, name, shape):
    settings = pve.get_export_settings(graph, "")[0].settings.copy()
    settings.set_editor_property("mesh_name", name)
    settings.set_editor_property("content_browser_folder", unreal.DirectoryPath(path=FOLDER))
    settings.set_editor_property("export_mesh_type", unreal.PVExportMeshType.SKELETAL_MESH)
    settings.set_editor_property("nanite_shape_preservation", shape)
    yield from finish(pve.export_with_settings(graph, "", settings, save=True, overwrite_existing=False))
    nanite = unreal.load_asset(f"{FOLDER}/{name}").get_editor_property("nanite_settings")
    if nanite.get_editor_property("shape_preservation") != shape:
        raise RuntimeError(f"{name}: PVE did not apply {shape}")
    text = nanite.export_text()
    parts = re.findall(r'MeshObjectPath="([^"]+)"', text)
    nodes = re.findall(r"PartIndex=(\d+),Transform=\((.*?)\),BoneInfluences=(\(.*?\)\))", text)
    unreal.log(f"{name}: {parts} {nodes}")
    if len(parts) != 2 or sorted(n[0] for n in nodes) != ["0", "1"] or nodes[0][1:] != nodes[1][1:]:
        raise RuntimeError(f"{name}: expected the stock and the crown once each, at one transform")
    x, y = (float(v) for v in re.search(r"Rotation=\(X=(.*?),Y=(.*?),", nodes[0][1]).groups())
    if 1 - 2 * (x * x + y * y) < 0.99:
        raise RuntimeError(f"{name}: the parts do not stand upright")


def main(args=None):
    pve = unreal.get_editor_subsystem(unreal.ProceduralVegetationEditorSubsystem)
    support = pve.get_export_support()
    if not (support.nanite_supported and support.nanite_foliage_supported
            and support.nanite_voxels_supported):
        raise RuntimeError(f"Fix the project settings first: {support}")
    graph = build(pve, unreal.load_asset("/Game/Tree/SM_Stock"), unreal.load_asset("/Game/Tree/SM_Crown"))
    yield from finish(pve.execute_graph(graph))
    yield from export(pve, graph, "SK_Tree", unreal.NaniteShapePreservation.VOXELIZE)
    yield from export(pve, graph, "SK_Tree_None", unreal.NaniteShapePreservation.NONE)
    # The export saved the meshes, not the graph.
    if not unreal.EditorAssetLibrary.save_directory(FOLDER):
        raise RuntimeError("Graph not saved. Fix the cause in the log, then rerun with a new FOLDER")
```

`get_graph(asset)` returns the graph of a saved plant for later changes.

If the last save fails, the exported meshes stay on disk, but the graph is lost: the latent run
closes the editor. The export never overwrites, so a rerun in the same folder fails. Use a new
`FOLDER`, which rebuilds the graph and keeps the first meshes.

## Why these settings

- **Empty plant, no error**: with the default `PLANT` basis and start 0, a single instance lands on
  the root point of the stem, which the distributor skips. Execution and export both report success,
  and only the 20 cm carrier comes out. Always count the parts, as `export` does.
- **Tree lying on its side**: the part's +Z follows the bud, which leaves the stem sideways. An axil
  angle of 90 turns it upright. At 0 the part's +Y points up.
- **Density**: the default is 45 instances per plant. The default mode ignores the parametric
  settings.
- **Transform**: both parts share one transform, here a yaw of 90 degrees and a lift of 1 cm (5 % of
  the stem). Read it back before measuring root heights in the map.
