"""Runs ue_world and ue_pipeline logic with system Python and a fake `unreal` module.

It covers wall segments, instance counts, loading World Partition actors before a count, the PCG
volume size and builder arguments, the import rules for existing assets and skipped mesh work, the
pipeline rows, presets that already exist, the job's preset action, the forced save of re-parented
instances and the package command line. It needs no Unreal Editor.
"""

import contextlib
import inspect
import io
import json
import math
import os
import pathlib
import sys
import tempfile
import types
import unittest
import unittest.mock as mock

REPO = pathlib.Path(__file__).resolve().parents[2]
FAMILY = REPO / "skills" / "game-engines" / "unreal"
for skill in ("scenario-unreal-world-building", "scenario-unreal-pipeline-automation"):
    sys.path.insert(0, str(FAMILY / skill / "scripts"))

import ue_contact_sheet_job  # noqa: E402
import ue_pipeline  # noqa: E402
import ue_pipeline_job  # noqa: E402
import ue_world  # noqa: E402


class WallWithGate(unittest.TestCase):
    def test_short_segments_are_kept(self):
        segments = ue_world.wall_with_gate(100.0, 99.0)
        self.assertEqual([round(s["length_cm"], 6) for s in segments], [0.5, 0.5])

    def test_segments_and_gate_equal_the_wall(self):
        for length, gate, center in ((4000, 600, 0), (100, 99.5, 0.1), (500, 500, 0), (400, 100, 150)):
            total = sum(s["length_cm"] for s in ue_world.wall_with_gate(length, gate, center)) + gate
            self.assertAlmostEqual(total, length, places=6)


class LevelCounts(unittest.TestCase):
    def test_actors_that_share_a_label_are_summed(self):
        def actor(label, *counts):
            comps = [mock.Mock(**{"get_instance_count.return_value": n}) for n in counts]
            return mock.Mock(**{"get_actor_label.return_value": label, "get_components_by_class.return_value": comps})

        actors = [actor("Colonnade", 12), actor("Colonnade", 7, 1), actor("Wall")]
        fake = types.SimpleNamespace(InstancedStaticMeshComponent=object)
        subsystem = mock.Mock(**{"get_all_level_actors.return_value": actors})
        with mock.patch.object(ue_world, "_ue", return_value=fake), \
                mock.patch.object(ue_world, "_sub", return_value=subsystem):
            counts = ue_world.level_counts(["Colonnade"])
        self.assertEqual(counts, {"Colonnade": 2, "instances:Colonnade": 20})


class LoadMatching(unittest.TestCase):
    """level_counts sees loaded actors only: W4 loads the brief's actors from their descriptors first."""

    def run_load(self, descs, loaded, refuses=(), **wanted):
        def desc(guid, label, folder="None", nested=False):
            props = {"guid": guid, "instance_guid": guid + "@1" if nested else guid, "label": label,
                     "folder_path": folder, "actor_path": "/L." + guid}
            return mock.Mock(**{"get_editor_property.side_effect": props.__getitem__})

        here = ["/L." + g for g in loaded]
        lib = mock.Mock()
        lib.get_actor_descs.return_value = None if descs is None else [desc(*d) for d in descs]
        lib.load_actors.side_effect = lambda guids: here.extend("/L." + g for g in guids if g not in refuses)
        subsystem = mock.Mock()
        subsystem.get_all_level_actors.side_effect = lambda: [
            mock.Mock(**{"get_path_name.return_value": path}) for path in here]
        fake = types.SimpleNamespace(WorldPartitionBlueprintLibrary=lib)
        with mock.patch.object(ue_world, "_ue", return_value=fake), \
                mock.patch.object(ue_world, "_sub", return_value=subsystem):
            return ue_world.load_matching(**wanted), lib

    def test_only_unloaded_matches_are_loaded(self):
        descs = [("a", "Colonnade"), ("b", "Colonnade2"), ("c", "Tree"), ("d", "Lamp", "Build/Lights"), ("e", "Hut", "Builder")]
        out, lib = self.run_load(descs, ["a"], prefixes=["Colonnade"], folders=["Build"])
        lib.load_actors.assert_called_once_with(["b", "d"])
        self.assertEqual(out, {"loaded": ["Colonnade2", "Lamp"], "missing": []})

    def test_an_actor_that_stays_unloaded_is_reported(self):
        out, _ = self.run_load([("a", "Wall")], [], refuses=["a"], prefixes=["Wall"])
        self.assertEqual(out, {"loaded": [], "missing": ["Wall"]})

    def test_actors_inside_level_instances_are_left_out(self):
        out, lib = self.run_load([("a", "Wall", "None", True)], [], prefixes=["Wall"])
        lib.load_actors.assert_not_called()
        self.assertEqual(out, {"loaded": [], "missing": []})

    def test_an_empty_prefix_loads_every_actor(self):
        descs = [("a", "Hut"), ("b", "Tree", "Nature"), ("c", "Rock"), ("d", "Inside", "None", True)]
        out, lib = self.run_load(descs, ["c"], prefixes=[""])
        lib.load_actors.assert_called_once_with(["a", "b"])
        self.assertEqual(out, {"loaded": ["Hut", "Tree"], "missing": []})

    def test_a_map_without_world_partition_has_nothing_to_load(self):
        out, lib = self.run_load(None, [], prefixes=["Wall"])
        lib.load_actors.assert_not_called()
        self.assertEqual(out, {"loaded": [], "missing": []})


class Pcg(unittest.TestCase):
    def test_volume_scale_gives_the_asked_size(self):
        scale = {}
        volume = mock.Mock()
        volume.set_actor_scale3d.side_effect = lambda v: scale.update(v=v)
        fake = types.SimpleNamespace(PCGVolume=object, PCGComponent=object, Vector=lambda *v: v)
        with mock.patch.object(ue_world, "_ue", return_value=fake), \
                mock.patch.object(ue_world, "_sub", return_value=mock.Mock(**{"spawn_actor_from_class.return_value": volume})), \
                mock.patch.object(ue_world, "MISSING", {}):
            ue_world.spawn_pcg_volume(object(), (0, 0, 0), (2000, 1000, 400), generate=False)
        self.assertEqual(scale["v"], (10.0, 5.0, 2.0))

    def test_builder_includes_normal_components_of_named_graphs_only(self):
        switch = "-GenerateComponentEditingModeNormal"
        self.assertIn(switch, ue_world.pcg_builder_args("/Game/L", ["PCG_Forest"])[1])
        self.assertNotIn(switch, ue_world.pcg_builder_args("/Game/L", ["PCG_Forest"], normal_components=False)[1])
        self.assertNotIn(switch, ue_world.pcg_builder_args("/Game/L")[1])


class PipelineRows(unittest.TestCase):
    @staticmethod
    def row(rows, wanted):
        for candidates, value, _why in rows:
            for candidate in candidates:
                path, val = candidate if isinstance(candidate, tuple) else (candidate, value)
                if path == wanted:
                    return val
        return None

    def test_material_instance_route_imports_materials(self):
        rows = ue_pipeline.pipeline_settings("interchange_mi", "/Game/M/M_Master")
        self.assertIs(self.row(rows, "material_pipeline.import_materials"), True)

    def test_file_materials_route_imports_materials_and_textures(self):
        texture_row = "material_pipeline.texture_pipeline.import_textures"
        for route, expected in (("file_materials", True), ("post_import", False)):
            rows = ue_pipeline.pipeline_settings(route)
            self.assertIs(self.row(rows, "material_pipeline.import_materials"), expected)
            self.assertIs(self.row(rows, texture_row), expected)

    def test_job_preset_passes_the_source_pipeline(self):
        source = "/Interchange/Pipelines/DefaultGLTFAssetsPipeline"
        for given, expected in ((source, source), (None, ue_pipeline.DEFAULT_PIPELINE)):
            with mock.patch.object(ue_pipeline, "ensure_pipeline_preset", return_value={}) as made:
                ue_pipeline_job.main({"action": "preset", "dest": "/Game/P/PL", "source": given})
            self.assertEqual(made.call_args.kwargs["source"], expected)


    def test_job_preset_adds_the_project_settings_last(self):
        path = "mesh_pipeline.generate_lightmap_u_vs"
        with mock.patch.object(ue_pipeline, "ensure_pipeline_preset", return_value={}) as made:
            ue_pipeline_job.main({"action": "preset", "dest": "/Game/P/PL", "settings": {path: True}})
        self.assertEqual(made.call_args.kwargs["settings"][-1][:2], ([path], True))


class EnsurePreset(unittest.TestCase):
    ROWS = [(["import_offset_uniform_scale"], 100.0, "meters")]

    def ensure(self, exists, **options):
        asset = mock.Mock()
        eas = mock.Mock(**{"does_asset_exist.return_value": exists, "load_asset.return_value": asset})
        fake = mock.Mock()
        fake.AssetToolsHelpers.get_asset_tools.return_value.duplicate_asset.return_value = asset
        with mock.patch.multiple(ue_pipeline, _u=mock.Mock(return_value=fake), _eas=mock.Mock(return_value=eas)):
            rec = ue_pipeline.ensure_pipeline_preset("/Game/P/PL", settings=self.ROWS, **options)
        return rec, asset, eas

    def test_an_existing_preset_is_left_as_it_is(self):
        rec, asset, eas = self.ensure(exists=True)
        self.assertEqual((rec["created"], rec["kept"], rec["set"]), (False, True, []))
        asset.set_editor_property.assert_not_called()
        eas.save_loaded_asset.assert_not_called()

    def test_overwrite_applies_the_rows_again(self):
        rec, asset, eas = self.ensure(exists=True, overwrite=True)
        self.assertEqual((rec["created"], rec["kept"]), (False, False))
        asset.set_editor_property.assert_called_once_with("import_offset_uniform_scale", 100.0)
        eas.save_loaded_asset.assert_called_once()

    def test_a_new_preset_gets_the_rows(self):
        rec, asset, eas = self.ensure(exists=False)
        self.assertEqual((rec["created"], rec["kept"]), (True, False))
        asset.set_editor_property.assert_called_once_with("import_offset_uniform_scale", 100.0)
        eas.save_loaded_asset.assert_called_once()


class ImportItem(unittest.TestCase):
    ITEM = {"source": "/in/SM_Box.fbx", "mesh_path": "/Game/A/SM_Box", "mesh_name": "SM_Box", "folder": "/Game/A",
            "action": "import", "textures": [], "material_instances": {}}

    def run_item(self, rules=None, existing=(), applied=None, made=None, **changes):
        class StaticMesh:
            pass

        eas = mock.Mock(**{"does_asset_exist.side_effect": lambda path: path in existing})
        fake = types.SimpleNamespace(StaticMesh=StaticMesh, Texture2D=type("Texture2D", (), {}))
        decision = {"collision": {}, "asset_class": "prop", "nanite": {"nanite": True}}
        importer = mock.Mock(return_value=[StaticMesh()])
        patches = {"_u": mock.Mock(return_value=fake), "_eas": mock.Mock(return_value=eas), "import_source": importer,
                   "_rename_to_plan": mock.Mock(return_value=object()), "mesh_facts": mock.Mock(side_effect=lambda *a: {}),
                   "pipeline_builds_hull": mock.Mock(return_value=True), "mesh_rules": mock.Mock(return_value=decision),
                   "apply_mesh_rules": mock.Mock(return_value=applied or {}), "validate_mesh_facts": mock.Mock(return_value=[])}
        with mock.patch.multiple(ue_pipeline, **patches):
            rec = ue_pipeline._import_item(dict(self.ITEM, **changes), {}, rules or {}, None, [], set(),
                                           set() if made is None else made)
        return rec, importer

    @staticmethod
    def ids(rec):
        return [issue["id"] for issue in rec["issues"]]

    def test_a_new_import_never_replaces_an_existing_asset(self):
        rec, importer = self.run_item(existing=("/Game/A/SM_Box",))
        self.assertEqual((rec["status"], self.ids(rec)), ("fail", ["I04"]))
        importer.assert_not_called()

    def test_replacement_needs_the_exact_rule(self):
        rec, importer = self.run_item(rules={"replace_existing": "no"}, existing=("/Game/A/SM_Box",))
        self.assertEqual(self.ids(rec), ["I04"])
        rec, importer = self.run_item(rules={"replace_existing": True}, existing=("/Game/A/SM_Box",))
        self.assertEqual((rec["status"], self.ids(rec)), ("pass", []))
        self.assertIs(importer.call_args.kwargs["replace_existing"], True)

    def test_a_free_path_imports_without_replacing(self):
        made = set()
        rec, importer = self.run_item(made=made)
        self.assertEqual(rec["status"], "pass")
        self.assertIs(importer.call_args.kwargs["replace_existing"], False)
        self.assertIn("/Game/A/SM_Box", made)

    def test_a_reimport_may_replace(self):
        rec, importer = self.run_item(existing=("/Game/A/SM_Box",), action="reimport")
        self.assertEqual(rec["status"], "pass")
        self.assertIs(importer.call_args.kwargs["replace_existing"], True)

    def test_skipped_mesh_work_fails_the_item(self):
        rec, _ = self.run_item(applied={"needs_editor": ["LOD chain"]})
        self.assertEqual((rec["status"], self.ids(rec)), ("fail", ["E02"]))


class PlanDiff(unittest.TestCase):
    """The next plan compares every file a prop is made of with the manifest of the last run."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = os.path.join(tmp.name, "src")
        for name in ("crate.fbx", "crate_D.png", "crate_N.png", "crate.materials.json"):
            self.write("Boxes/" + name, "{}" if name.endswith("json") else name)

    def write(self, rel, text):
        path = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def plan(self, previous=None, policy="P@1", dest="/Game/Props"):
        return ue_pipeline.plan_imports(ue_pipeline.scan_sources(self.root), dest, previous=previous,
                                        policy=policy)["items"]

    def manifest(self, **state):
        records = [ue_pipeline._new_record(it) for it in self.plan()]
        for rec in records:
            rec.update(dict({"status": "pass", "imported": True, "complete": True}, **state))
        return json.loads(json.dumps(ue_pipeline.manifest_from_records(records)))

    def diff(self, previous, **kw):
        item, = self.plan(previous, **kw)
        return item["action"], item["changed"]

    def test_unchanged_sources_are_skipped(self):
        self.assertEqual(self.diff(self.manifest()), ("skip", []))

    def test_only_the_changed_asset_is_named(self):
        man = self.manifest()
        self.write("Boxes/crate_D.png", "new color")
        self.assertEqual(self.diff(man), ("reimport", ["T_Crate_D"]))
        self.write("Boxes/crate.fbx", "new shape")
        self.assertEqual(self.diff(man), ("reimport", ["SM_Crate", "T_Crate_D"]))

    def test_a_new_texture_sidecar_or_policy_redoes_the_prop(self):
        man = self.manifest()
        self.assertEqual(self.diff(man, policy="P@2"), ("reimport", None))
        self.write("Boxes/crate_ORM.png", "x")
        self.assertEqual(self.diff(man), ("reimport", None))
        man = self.manifest()
        self.write("Boxes/crate.materials.json", '{"normal_convention": "opengl"}')
        self.assertEqual(self.diff(man), ("reimport", None))

    def test_a_failed_prop_is_never_skipped(self):
        self.assertEqual(self.diff(self.manifest(status="fail")), ("recheck", []))
        self.assertEqual(self.diff(self.manifest(status="fail", complete=False)), ("reimport", None))
        self.assertEqual(self.diff(self.manifest(status="fail", imported=False)), ("import", None))

    def test_a_manifest_without_texture_hashes_reimports_once(self):
        man = self.manifest()
        del man["crate.fbx"]["textures"]
        self.assertEqual(self.diff(man), ("reimport", None))

    def test_the_same_file_name_in_two_folders_keeps_two_entries(self):
        self.write("Crates/crate.fbx", "another crate")
        man = self.manifest()
        self.assertEqual(len(man), 2)
        self.assertEqual([it["action"] for it in self.plan(man)], ["skip", "skip"])

    def test_a_new_destination_is_a_new_import(self):
        self.assertEqual(self.diff(self.manifest(), dest="/Game/Other"), ("import", None))

    def test_gltf_buffers_count_and_travel_with_the_file(self):
        self.write("Boxes/pot.gltf", json.dumps({"buffers": [{"uri": "pot%20data.bin"}, {"uri": "../secret.bin"}],
                                                "images": [{"uri": "data:image/png;base64,AA"}, {"uri": "pot_D.png"}]}))
        for name in ("Boxes/pot data.bin", "Boxes/pot_D.png", "secret.bin"):
            self.write(name, name)
        pot = os.path.join(self.root, "Boxes", "pot.gltf")
        self.assertEqual(ue_pipeline.gltf_files(pot), {"buffers": ["pot data.bin"], "images": ["pot_D.png"]})
        before = ue_pipeline._mesh_sha1(pot)
        self.write("Boxes/pot data.bin", "new geometry")
        after = ue_pipeline._mesh_sha1(pot)
        self.assertNotEqual(after, before)
        self.write("Boxes/pot_D.png", "new color")
        self.assertNotEqual(ue_pipeline._mesh_sha1(pot), after)
        color = [os.path.join(self.root, "Boxes", "pot_D.png")]
        alone = ue_pipeline._mesh_sha1(pot, color)
        self.write("Boxes/pot_D.png", "another color")
        self.assertEqual(ue_pipeline._mesh_sha1(pot, color), alone)
        stage = os.path.join(self.root, "..", "stage")
        ue_pipeline.stage_plan({"items": self.plan()}, stage)
        self.assertTrue({"SM_Pot.gltf", "pot data.bin", "pot_D.png"} <= set(os.listdir(os.path.join(stage, "Pot"))))


class ReimportParts(unittest.TestCase):
    """A reimport writes the changed assets only; a recheck writes none and keeps the fault."""

    ITEM = dict(ImportItem.ITEM, action="reimport", material_instances={"*": "MI_Box"},
                textures=[{"source": "/in/a.png", "role": "base_color", "name": "T_Box_D", "sha1": "1"},
                          {"source": "/in/b.png", "role": "normal", "name": "T_Box_N", "sha1": "2"}])
    PATHS = ("/Game/A/SM_Box", "/Game/A/T_Box_D", "/Game/A/T_Box_N", "/Game/A/MI_Box")

    def run_item(self, texture_issues=(), existing=PATHS, **changes):
        classes = {n: type(n, (), {}) for n in ("StaticMesh", "Texture2D")}
        eas = mock.Mock(**{"does_asset_exist.side_effect": lambda path: path in existing,
                           "load_asset.side_effect": lambda path: classes["StaticMesh" if "SM_" in path else "Texture2D"]()})
        imported = []

        def importer(_src, _folder, _pipe, expect_name=None, **_kw):
            imported.append(expect_name)
            return [classes["StaticMesh" if expect_name.startswith("SM_") else "Texture2D"]()]

        decision = {"collision": {}, "asset_class": "prop", "nanite": {"nanite": True}}
        patches = {"_u": mock.Mock(return_value=types.SimpleNamespace(**classes)), "_eas": mock.Mock(return_value=eas),
                   "import_source": importer, "_rename_to_plan": lambda obj, *_: obj, "mesh_facts": lambda *_: {},
                   "pipeline_builds_hull": lambda *_: False, "mesh_rules": lambda *_: decision,
                   "apply_mesh_rules": mock.Mock(return_value={}), "validate_mesh_facts": lambda *_: [],
                   "apply_texture_role": mock.Mock(), "texture_facts": lambda *_: {}, "assign_materials": mock.Mock(),
                   "validate_texture_facts": lambda *_: list(texture_issues),
                   "create_material_instance": mock.Mock(return_value=(object(), "existed", []))}
        dirty = []
        with mock.patch.multiple(ue_pipeline, **patches):
            rec = ue_pipeline._import_item(dict(self.ITEM, **changes), {"master": "/Game/M"}, {}, None, dirty, set(), set())
        return rec, imported, dirty

    def test_one_texture(self):
        rec, imported, dirty = self.run_item(changed=["T_Box_D"])
        self.assertEqual((imported, rec["written"], len(dirty)), (["T_Box_D"], ["/Game/A/T_Box_D"], 1))
        self.assertEqual((rec["status"], rec["complete"]), ("pass", True))

    def test_the_mesh_alone(self):
        rec, imported, dirty = self.run_item(changed=["SM_Box"])
        self.assertEqual((imported, rec["written"], len(dirty)), (["SM_Box"], ["/Game/A/SM_Box"], 1))

    def test_everything(self):
        _, imported, dirty = self.run_item(changed=None)
        self.assertEqual((imported, len(dirty)), (["SM_Box", "T_Box_D", "T_Box_N"], 4))

    def test_a_deleted_asset_comes_back(self):
        _, imported, _ = self.run_item(changed=[], existing=self.PATHS[:2] + self.PATHS[3:])
        self.assertEqual(imported, ["T_Box_N"])

    def test_a_recheck_keeps_the_fault_and_writes_nothing(self):
        fault = {"id": "T01", "severity": "error", "msg": "size"}
        rec, imported, dirty = self.run_item(texture_issues=[fault], action="recheck", changed=[])
        self.assertEqual((imported, dirty, rec["written"]), ([], [], []))
        self.assertEqual((rec["status"], rec["imported"], rec["complete"]), ("fail", True, True))

    def test_a_skipped_prop_that_is_gone_fails(self):
        rec, imported, _ = self.run_item(action="skip", changed=[], existing=())
        self.assertEqual((rec["status"], [i["id"] for i in rec["issues"]], imported), ("fail", ["I05"], []))
        self.assertFalse(rec["complete"])                  # so the next plan reimports the whole prop

    def test_unsaved_work_is_not_called_done(self):
        rec, _, _ = self.run_item(changed=["T_Box_D"])
        idle, _, _ = self.run_item(action="recheck", changed=[])
        ue_pipeline._not_saved([rec, idle], {"id": "SC01", "severity": "error", "msg": "x"})
        self.assertEqual((rec["status"], rec["complete"], idle["status"]), ("fail", False, "pass"))


class ReimportReadsTheNewFile(unittest.TestCase):
    """reimport_asset takes no path: it reads the file named on the asset."""

    def reimport(self, obeys=True):
        names, read = ["/old/SM_Box.glb"], []
        data = mock.Mock(**{"get_first_filename.side_effect": lambda: names[0]})
        if obeys:
            data.scripted_add_filename.side_effect = lambda path, index, _label: names.__setitem__(index, path)
        asset = mock.Mock(**{"get_editor_property.return_value": data})
        manager = mock.Mock(**{"reimport_asset.side_effect": lambda obj, _params: read.append(names[0]) or [obj]})
        unreal = mock.Mock(**{"InterchangeManager.get_interchange_manager_scripted.return_value": manager})
        with mock.patch.multiple(ue_pipeline, _u=lambda: unreal,
                                 _eas=lambda: mock.Mock(**{"list_assets.return_value": []})):
            return ue_pipeline.import_source("/new/SM_Box.glb", "/Game/A", reimport_of=asset), asset, read

    def test_the_path_goes_on_the_asset_first(self):
        objs, asset, read = self.reimport()
        self.assertEqual((objs, read), ([asset], ["/new/SM_Box.glb"]))

    def test_a_new_policy_applies_its_settings_and_leaves_the_preset(self):
        log, data = [], mock.Mock(**{"get_first_filename.return_value": "/new/SM_Box.glb"})
        asset = mock.Mock(**{"get_editor_property.return_value": data})
        preset = mock.Mock(**{"get_editor_property.return_value": "none",
                              "set_editor_property.side_effect": lambda _name, value: log.append(value)})
        manager = mock.Mock(**{"reimport_asset.side_effect": lambda obj, _params: log.append("reimport") or [obj]})
        unreal = mock.Mock(**{"InterchangeManager.get_interchange_manager_scripted.return_value": manager,
                              "ImportAssetParameters.return_value.get_editor_property.return_value": [],
                              "load_asset.return_value": preset})
        with mock.patch.multiple(ue_pipeline, _u=lambda: unreal, _enum=lambda _cls, name: name,
                                 _eas=lambda: mock.Mock(**{"list_assets.return_value": []})):
            ue_pipeline.import_source("/new/SM_Box.glb", "/Game/A", "/Game/PL", asset)
            self.assertEqual(log, ["reimport"])
            ue_pipeline.import_source("/new/SM_Box.glb", "/Game/A", "/Game/PL", asset, apply_settings=True)
        self.assertEqual(log[1:], ["APPLY_PIPELINE_PROPERTIES", "reimport", "none"])

    def test_an_old_file_is_an_error(self):
        with self.assertRaisesRegex(RuntimeError, "read /old/SM_Box.glb"):
            self.reimport(obeys=False)


class ContactSheetCamera(unittest.TestCase):
    def test_a_tall_prop_fits_a_wide_picture(self):
        low, high = [-35, -35, 0], [35, 35, 104]
        for aspect in (16 / 9, 1.0, 9 / 16):
            distance = ue_pipeline.frame_camera(low, high, fov_deg=40, aspect=aspect)["distance"]
            half = math.radians(20)
            narrow = min(half, math.atan(math.tan(half) / aspect))
            self.assertGreater(distance * math.sin(narrow), 0.5 * math.dist(low, high))


class JobsUseTheirOwnToolkit(unittest.TestCase):
    def test_an_older_copy_loaded_first_is_replaced(self):
        for job in (ue_pipeline_job, ue_contact_sheet_job):
            older = types.ModuleType("ue_pipeline")
            older.__file__ = "/old/skills/scripts/ue_pipeline.py"
            with mock.patch.dict(sys.modules, ue_pipeline=older), mock.patch.object(sys, "path", list(sys.path)):
                self.assertEqual(os.path.dirname(job._own_toolkit().__file__), job._HERE)
            with mock.patch.dict(sys.modules, ue_pipeline=ue_pipeline), mock.patch.object(sys, "path", list(sys.path)):
                self.assertIs(job._own_toolkit(), ue_pipeline)


class ChunkSave(unittest.TestCase):
    def test_saves_do_not_rely_on_the_dirty_flag(self):
        # A re-parented material instance is not marked dirty on 5.9.0, so a dirty-only save loses it.
        source = inspect.getsource(ue_pipeline.run_import_plan)
        self.assertIn("only_if_is_dirty=False", source)
        self.assertNotIn("only_if_is_dirty=True", source)


class SaveOnlyTheProjectMap(unittest.TestCase):
    MAP = "/Game/Maps/L_New"

    def create(self, created, open_map):
        subsystem = mock.Mock()
        subsystem.new_level_from_template.return_value = created
        subsystem.get_editor_world.return_value.get_path_name.return_value = open_map
        with mock.patch.object(ue_world, "_sub", return_value=subsystem):
            try:
                return ue_world.new_open_world_map(self.MAP, "/Engine/T"), subsystem.save_current_level
            except RuntimeError as exc:
                return str(exc), subsystem.save_current_level

    def test_the_new_map_is_saved(self):
        out, save = self.create(True, self.MAP + ".L_New")
        self.assertTrue(out["ok"])
        save.assert_called_once_with()

    def test_a_failed_creation_saves_nothing(self):
        out, save = self.create(False, "/Engine/Maps/Entry.Entry")
        self.assertFalse(out["ok"])
        save.assert_not_called()

    def test_another_open_map_is_never_saved(self):
        for open_map in ("/Engine/Maps/Entry.Entry", "/Game/Maps/L_Old.L_Old"):
            with self.subTest(open_map=open_map):
                out, save = self.create(True, open_map)
                self.assertIn("not saved", out)
                save.assert_not_called()


@unittest.skipUnless(os.name == "posix", "the stand-in RunUAT is a shell script")
class PackageRun(unittest.TestCase):
    """`package --run` starts RunUAT itself, so no shell reads the project or archive path."""

    def package(self, code, *flags, stderr=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name).resolve()
        uat = root / "Run UAT.sh"
        uat.write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > "{root}/argv"\nexit {code}\n', encoding="utf-8")
        uat.chmod(0o755)
        project, archive = root / "My Game.uproject", root / "a b; touch $HOME `x`"
        with mock.patch.object(ue_pipeline, "_engine", return_value={"uat": str(uat)}), \
                contextlib.redirect_stdout(io.StringIO()) as out, \
                contextlib.redirect_stderr(stderr or io.StringIO()):
            exit_code = ue_pipeline._main(["package", "--project", str(project), "--archive", str(archive), *flags])
        argv = (root / "argv").read_text(encoding="utf-8").splitlines() if (root / "argv").exists() else None
        return exit_code, argv, project, archive, out.getvalue()

    def test_arguments_arrive_as_written(self):
        exit_code, argv, project, archive, _ = self.package(0, "--run")
        self.assertEqual(exit_code, 0)
        self.assertEqual(argv[0], "BuildCookRun")
        self.assertIn(f"-project={project}", argv)
        self.assertIn(f"-archivedirectory={archive}", argv)

    def test_exit_code_is_the_tool_s(self):
        self.assertEqual(self.package(6, "--run")[0], 6)

    def test_a_command_with_an_error_never_starts(self):
        err = io.StringIO()
        exit_code, argv, *_ = self.package(0, "--run", "--platform", "MacNoEditor", stderr=err)
        self.assertNotEqual(exit_code, 0)
        self.assertIsNone(argv)
        self.assertIn("error:", err.getvalue())

    def test_without_run_it_only_prints(self):
        exit_code, argv, _, _, out = self.package(6)
        self.assertEqual((exit_code, argv), (0, None))
        self.assertIn("BuildCookRun", out)


if __name__ == "__main__":
    unittest.main()
