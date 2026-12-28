"""Runs ue_world and ue_pipeline logic with system Python and a fake `unreal` module.

It covers wall segments, instance counts, the PCG volume size and builder arguments, the import
rules for existing assets and skipped mesh work, the pipeline rows, the job's preset action and
the forced save of re-parented instances. It needs no Unreal Editor.
"""

import inspect
import pathlib
import sys
import types
import unittest
import unittest.mock as mock

REPO = pathlib.Path(__file__).resolve().parents[2]
FAMILY = REPO / "skills" / "game-engines" / "unreal"
for skill in ("scenario-unreal-world-building", "scenario-unreal-pipeline-automation"):
    sys.path.insert(0, str(FAMILY / skill / "scripts"))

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

    def test_job_preset_passes_the_source_pipeline(self):
        source = "/Interchange/Pipelines/DefaultGLTFAssetsPipeline"
        for given, expected in ((source, source), (None, ue_pipeline.DEFAULT_PIPELINE)):
            with mock.patch.object(ue_pipeline, "ensure_pipeline_preset", return_value={}) as made:
                ue_pipeline_job.main({"action": "preset", "dest": "/Game/P/PL", "source": given})
            self.assertEqual(made.call_args.kwargs["source"], expected)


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


class ChunkSave(unittest.TestCase):
    def test_saves_do_not_rely_on_the_dirty_flag(self):
        # A re-parented material instance is not marked dirty on 5.9.0, so a dirty-only save loses it.
        source = inspect.getsource(ue_pipeline.run_import_plan)
        self.assertIn("only_if_is_dirty=False", source)
        self.assertNotIn("only_if_is_dirty=True", source)


if __name__ == "__main__":
    unittest.main()
