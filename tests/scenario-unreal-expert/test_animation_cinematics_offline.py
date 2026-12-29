"""Offline tests of ue_anim and ue_cine logic that needs an editor only for its last step.

A small stand-in replaces the `unreal` module, so no Unreal Editor is needed. The tests pin
what a failed import record holds, that a refused keyed clip leaves no asset and no open
bracket, that a retarget override set is applied or raises, that a chain plan makes its
goals first, that a retarget op keeps its type under a new name and its place under its
parent, that a batch retarget saves its clips, that contact is read against each skeleton's
own rest height, that a retimed shot is either whole or untouched, and when a render graph
counts as OCIO.
"""

import contextlib
import pathlib
import sys
import types
import unittest
import unittest.mock as mock

FAMILY = pathlib.Path(__file__).resolve().parents[2] / "skills" / "game-engines" / "unreal"
for skill in ("scenario-unreal-animation", "scenario-unreal-cinematics"):
    sys.path.insert(0, str(FAMILY / skill / "scripts"))

import ue_anim  # noqa: E402
import ue_cine  # noqa: E402


class ImportRecords(unittest.TestCase):
    def test_a_refused_import_still_has_skeleton_ok(self):
        with mock.patch.multiple(ue_anim, load=mock.DEFAULT, _legacy_fbx_options=mock.DEFAULT,
                                 _log_size=mock.DEFAULT, _import_errors=mock.Mock(return_value=["refused"]),
                                 _import_one=mock.Mock(return_value=([], "legacy"))):
            rows = ue_anim.import_animations(["a.fbx"], "/Game/A", "/Game/SK", use_interchange=False)
        self.assertEqual(len(rows), 1)
        self.assertIs(rows[0]["skeleton_ok"], False)
        self.assertEqual(rows[0]["errors"], ["refused"])


class KeyedSequence(unittest.TestCase):
    def run_it(self, unreal, keys):
        tools = mock.MagicMock()
        with mock.patch.multiple(ue_anim, _u=lambda: unreal, load=mock.DEFAULT, save=mock.DEFAULT,
                                 _asset_tools=lambda: tools):
            try:
                ue_anim.create_keyed_sequence("/Game/A/Clip", "/Game/SK", 2, 30, {"head": keys})
                error = None
            except Exception as exc:  # noqa: BLE001
                error = exc
        return tools.create_asset, error

    def test_a_wrong_key_count_creates_no_asset(self):
        create, error = self.run_it(mock.MagicMock(), [(0, 0, 0)] * 2)
        self.assertIsInstance(error, ValueError)
        create.assert_not_called()

    def test_the_bracket_closes_when_a_call_raises(self):
        unreal = mock.MagicMock()
        unreal.AnimPoseExtensions.get_ref_bone_pose.side_effect = RuntimeError("no bone")
        create, error = self.run_it(unreal, [(0, 0, 0)] * 3)
        self.assertIsInstance(error, RuntimeError)
        controller = create.return_value.get_editor_property.return_value
        controller.open_bracket.assert_called_once()
        controller.close_bracket.assert_called_once()


class RetargetOverrideSet(unittest.TestCase):
    def run_it(self, missing=()):
        got = {}

        def set_property(name, value):
            if name in missing:
                raise Exception("no property %s" % name)
            got[name] = value

        unreal = mock.MagicMock()
        unreal.IKRetargetBatchOperationInputs.return_value.set_editor_property = set_property
        with mock.patch.multiple(ue_anim, _u=lambda: unreal, load=mock.DEFAULT):
            ue_anim.batch_retarget(["/Game/A"], "/Game/S", "/Game/T", "/Game/R", override_set="Crouch")
        return got

    def test_the_set_is_applied_under_either_engine_name(self):
        self.assertEqual(self.run_it()["override_set_names"], ["Crouch"])
        self.assertEqual(self.run_it({"override_set_names"})["in_override_set_names"], ["Crouch"])

    def test_a_set_that_cannot_be_applied_is_an_error(self):
        with self.assertRaisesRegex(RuntimeError, "override set was not applied"):
            self.run_it({"override_set_names", "in_override_set_names"})


class ChainPlanGoals(unittest.TestCase):
    def test_goals_exist_before_the_chains_that_name_them(self):
        controller = mock.MagicMock()
        controller.get_all_goals.return_value = []
        controller.get_num_solvers.return_value = 0
        unreal = mock.MagicMock()
        unreal.IKRigController.get_controller.return_value = controller
        plan = {"pelvis": "hips", "chains": [
            {"name": "Spine", "start": "s1", "end": "s2", "goal": None},
            {"name": "LeftArm", "start": "arm", "end": "hand", "goal": "LeftHandIK"}]}
        with mock.patch.multiple(ue_anim, _u=lambda: unreal, load=mock.DEFAULT, save=mock.DEFAULT,
                                 _create_asset=mock.DEFAULT):
            report = ue_anim.create_ik_rig("/Game/M", "/Game/IK", plan=plan)
        calls = [c for c in controller.mock_calls if c[0] in ("add_new_goal", "add_retarget_chain")]
        self.assertEqual([c[0] for c in calls], ["add_retarget_chain", "add_new_goal", "add_retarget_chain"])
        self.assertEqual(calls[1][1], ("LeftHandIK", "hand"))
        self.assertEqual(report["goals"], ["LeftHandIK"])


class RetargetOpTypes(unittest.TestCase):
    """Ops are (editable name, struct or controller stem)."""

    def facts(self, ops, with_types=True):
        names = [name for name, _ in ops]
        controller = types.SimpleNamespace(
            get_num_retarget_ops=lambda: len(ops),
            get_op_name=lambda i: names[i],
            get_retarget_op_enabled=lambda i: True,
            get_op_controller=lambda i: type("IKRetarget%sController" % ops[i][1], (), {})())
        if with_types:
            controller.get_op_type_by_name = lambda name: (
                "/Script/IKRig.IKRetarget%sOp" % ops[names.index(name)][1])
        unreal = mock.MagicMock()
        unreal.IKRetargeterController.get_controller.return_value = controller
        with mock.patch.multiple(ue_anim, _u=lambda: unreal, load=mock.DEFAULT):
            return ue_anim.retargeter_facts("/Game/RTG")

    STACK = [("Pelvis Motion", "PelvisMotion"), ("FK Chains", "FKChains"), ("LegSolve", "RunIKRig"),
             ("Root Motion", "RootMotion"), ("Remap Curves", "CurveRemap")]

    def test_a_renamed_op_keeps_its_type(self):
        for with_types in (True, False):   # 5.9 call, then the op controller's class
            with self.subTest(with_types=with_types):
                ops = self.facts(self.STACK, with_types)
                self.assertEqual((ops[2]["type"], ops[2]["name"]), ("Run IK Rig", "LegSolve"))
                issues = ue_anim.op_stack_check(ops, proportions_differ=True)["issues"]
                self.assertNotIn("R04", str(issues))
                self.assertIn("R06", str(issues))

    def test_every_default_op_is_known_by_its_type(self):
        ops = self.facts([("Op %d" % i, stem) for i, (_, stem) in enumerate(self.STACK)])
        self.assertEqual([o["type"] for o in ops], list(ue_anim.RETARGET_DEFAULT_OPS))

    def test_an_unread_root_motion_source_is_not_a_warning(self):
        for settings, level in (({}, "info"), ({"settings": {}}, "warn"),
                                ({"settings": {"root_motion_source": "Copy From Source Root"}}, None)):
            with self.subTest(settings=settings):
                ops = [dict({"type": "Root Motion", "enabled": True}, **settings)]
                found = [i["severity"] for i in ue_anim.op_stack_check(ops)["issues"] if i["code"] == "R13"]
                self.assertEqual(found, [level] if level else [])

    def test_an_unknown_type_falls_back_to_the_name(self):
        self.assertEqual(self.facts([("My Op 1", "Custom")])[0]["type"], "My Op")


class FakeRetargeter:
    """Controller stand-in: ops are [name, stem, parent name], a child stands before its parent."""

    def __init__(self, blend=None, chains=("LeftLeg", "LeftArm", "RightLeg", "RightArm")):
        self.ops = [["Pelvis Motion", "PelvisMotion", None], ["FK Chains", "FKChains", None],
                    ["LegSolve", "RunIKRig", None], ["Root Motion", "RootMotion", None],
                    ["Remap Curves", "CurveRemap", None]]
        self.settings = types.SimpleNamespace(alpha=1.0, chains=[
            types.SimpleNamespace(target_chain_name=c, blend_to_source=0.0, translation_alpha=1.0,
                                  translation_per_axis_alpha=None) for c in chains])
        self.added = []
        if blend is not None:
            self.add_retarget_op("/Script/IKRig.IKRetargetBlendToSourceOp")
            self.added.clear()
            for row in self.settings.chains:
                row.blend_to_source = blend.get(row.target_chain_name, 0.0)

    def get_num_retarget_ops(self):
        return len(self.ops)

    def get_op_name(self, index):
        return self.ops[index][0]

    def get_op_type_by_name(self, name):
        return "/Script/IKRig.IKRetarget%sOp" % next(o[1] for o in self.ops if o[0] == name)

    def get_parent_op_by_name(self, name):
        return next(o[2] for o in self.ops if o[0] == name) or "None"

    def get_retarget_op_enabled(self, index):
        return True

    def get_op_controller(self, index):
        return types.SimpleNamespace(get_settings=lambda: self.settings,
                                     set_settings=lambda s: setattr(self, "settings", s))

    def add_retarget_op(self, op_type):
        self.added.append(op_type)
        self.ops.insert(2, ["Blend to Source", "BlendToSource", "LegSolve"])
        return 2

    def remove_retarget_op(self, index):
        del self.ops[index]
        return True


def on_retargeter(controller, call, save=None):
    unreal = mock.MagicMock()
    unreal.IKRetargeterController.get_controller.return_value = controller
    unreal.Vector = lambda *v: v
    with mock.patch.multiple(
            ue_anim, _u=lambda: unreal, load=mock.DEFAULT, save=save or mock.Mock(),
            _get=lambda obj, names, default=None: getattr(obj, names[0], default),
            _set=lambda obj, names, value: setattr(obj, names[0], value) or names[0]):
        return call()


class RetargetSubOps(unittest.TestCase):
    def check(self, controller):
        ops = on_retargeter(controller, lambda: ue_anim.retargeter_facts("/Game/RTG"))
        codes = [i["code"] for i in ue_anim.op_stack_check(ops, proportions_differ=True)["issues"]]
        return ops, codes

    def test_a_child_op_is_listed_under_its_parent(self):
        ops, codes = self.check(FakeRetargeter(blend={"LeftLeg": 1.0, "RightLeg": 1.0}))
        self.assertEqual([o["type"] for o in ops], list(ue_anim.RETARGET_DEFAULT_OPS))
        self.assertEqual([(s["type"], s["index"], s["chains"]) for s in ops[2]["sub_ops"]],
                         [("Blend to Source", 2, ["LeftLeg", "RightLeg"])])
        self.assertNotIn("R06", codes)
        self.assertNotIn("R07", codes)

    def test_an_op_that_blends_no_chain_does_not_count(self):
        self.assertIn("R06", self.check(FakeRetargeter(blend={}))[1])
        self.assertIn("R07", self.check(FakeRetargeter(blend={"LeftLeg": 1.0}))[1])

    def test_adding_blend_to_source_weights_the_leg_chains(self):
        controller, save = FakeRetargeter(), mock.Mock()
        report = on_retargeter(controller, lambda: ue_anim.add_blend_to_source("/Game/RTG"), save)
        self.assertEqual(report["chains"], ["LeftLeg", "RightLeg"])
        self.assertEqual(controller.added, ["/Script/IKRig.IKRetargetBlendToSourceOp"])
        save.assert_called_once()
        self.assertNotIn("R06", self.check(controller)[1])

    def test_a_second_call_reuses_the_op(self):
        controller = FakeRetargeter(blend={"LeftLeg": 1.0})
        on_retargeter(controller, lambda: ue_anim.add_blend_to_source("/Game/RTG"))
        self.assertEqual(controller.added, [])
        self.assertNotIn("R07", self.check(controller)[1])

    def test_an_unknown_chain_leaves_the_stack_as_it_was(self):
        controller, save = FakeRetargeter(chains=("LeftLeg",)), mock.Mock()
        with self.assertRaisesRegex(ValueError, "RightLeg"):
            on_retargeter(controller, lambda: ue_anim.add_blend_to_source("/Game/RTG"), save)
        self.assertEqual(len(controller.ops), 5)
        save.assert_not_called()


class BatchRetargetSaves(unittest.TestCase):
    def run_it(self, saved):
        unreal, save = mock.MagicMock(), mock.Mock(side_effect=saved)
        unreal.IKRetargetBatchOperation.run_batch_retarget.return_value = [
            types.SimpleNamespace(package_name="/Game/T/%s" % n, asset_name=n) for n in ("A", "B")]
        with mock.patch.multiple(ue_anim, _u=lambda: unreal, load=mock.DEFAULT, save=save):
            return ue_anim.batch_retarget(["/Game/A", "/Game/B"], "/Game/S", "/Game/T", "/Game/R"), save

    def test_every_new_clip_is_saved(self):
        report, save = self.run_it([True, True])
        self.assertEqual([c.args[0] for c in save.call_args_list], ["/Game/T/A", "/Game/T/B"])
        self.assertEqual((report["created"], report["unsaved"]), (["/Game/T/A.A", "/Game/T/B.B"], []))

    def test_a_clip_that_did_not_save_is_named(self):
        self.assertEqual(self.run_it([True, False])[0]["unsaved"], ["/Game/T/B.B"])


class ContactAgainstRest(unittest.TestCase):
    """Ankle rest heights measured on 5.9.0: Manny 8.238 cm, the UE4 mannequin 13.466 cm."""

    def codes(self, target_ankle, source_ankle=8.238):
        source, target = (ue_anim.foot_contact_metrics([(0, 0, z)] * 5, 30) for z in (source_ankle, target_ankle))
        return [i["code"] for i in ue_anim.compare_contact(
            source, target, 1.011, source_rest_cm=8.238, target_rest_cm=13.466)["issues"]]

    def test_an_ankle_at_its_own_rest_height_is_clean(self):
        self.assertEqual(self.codes(13.468), [])

    def test_sinking_and_floating_are_still_found(self):
        self.assertEqual(self.codes(8.3), ["F01"])
        self.assertEqual(self.codes(17.0), ["F02"])

    def test_a_raised_source_foot_is_expected_on_the_target(self):
        self.assertEqual(self.codes(18.5, source_ankle=13.238), [])
        self.assertEqual(self.codes(13.468, source_ankle=13.238), ["F01"])


class Section:
    def __init__(self, start, end, sequence=None):
        self.start, self.end, self.sequence = start, end, sequence

    def has_start_frame(self):
        return self.start is not None

    def has_end_frame(self):
        return self.end is not None

    def get_start_frame(self):
        if self.start is None:
            raise Exception("Section does not have a start frame")
        return self.start

    def get_end_frame(self):
        if self.end is None:
            raise Exception("Section does not have an end frame")
        return self.end

    def set_range(self, start, end):
        if start > end:
            raise Exception("Invalid range specified")
        self.start, self.end = start, end

    def set_end_frame(self, end):
        self.end = end

    def get_sequence(self):
        return self.sequence


class Track:
    def __init__(self, *sections):
        self.sections = list(sections)

    def get_sections(self):
        return self.sections


class ShotTrack(Track):
    pass


class CutTrack(Track):
    pass


class SubTrack(Track):
    pass


class AnimTrack(Track):
    pass


class Sequence:
    def __init__(self, name, end, tracks=(), bindings=()):
        self.name, self.end, self.tracks, self.bindings = name, end, list(tracks), list(bindings)

    def get_name(self):
        return self.name

    def get_playback_start(self):
        return 0

    def get_playback_end(self):
        return self.end

    def set_playback_end(self, end):
        self.end = end

    def get_tracks(self):
        return self.tracks

    def get_bindings(self):
        return self.bindings

    def find_tracks_by_type(self, cls):
        return [t for t in self.tracks if isinstance(t, cls)]

    def find_tracks_by_exact_type(self, cls):
        return [t for t in self.tracks if type(t) is cls]


class RetimeShot(unittest.TestCase):
    def setUp(self):
        self.cuts = [Section(0, 50), Section(50, 100)]
        hero = types.SimpleNamespace(get_display_name=lambda: "Hero",
                                     get_tracks=lambda: [AnimTrack(Section(0, 100))])
        self.shot = Sequence("sh010", 100, [CutTrack(*self.cuts), SubTrack(Section(0, 100)),
                                            AnimTrack(Section(None, None))], [hero])
        self.sections = [Section(0, 100, self.shot), Section(100, 160, Sequence("sh020", 60))]
        self.master = Sequence("master", 160, [ShotTrack(*self.sections)])

    def retime(self, frames):
        unreal = types.SimpleNamespace(MovieSceneCinematicShotTrack=ShotTrack, MovieSceneSubTrack=SubTrack,
                                       MovieSceneCameraCutTrack=CutTrack)

        @contextlib.contextmanager
        def tool(name, steps):
            yield mock.MagicMock()

        with mock.patch.multiple(ue_cine, _u=lambda: unreal, editor_tool=tool):
            return ue_cine.retime_shot(self.master, "sh010", frames)

    def state(self):
        return [(s.start, s.end) for s in self.cuts + self.sections] + [self.shot.end, self.master.end]

    def test_a_cut_past_the_new_out_point_refuses_before_any_change(self):
        for frames in (25, 50, 0):
            with self.subTest(frames=frames):
                before = self.state()
                with self.assertRaises((RuntimeError, ValueError)):
                    self.retime(frames)
                self.assertEqual(self.state(), before)

    def test_a_shorter_shot_stays_consistent(self):
        self.retime(75)
        self.assertEqual(self.state(), [(0, 50), (50, 75), (0, 75), (75, 135), 75, 135])

    def test_a_cut_over_the_new_out_point_is_trimmed(self):
        self.cuts[0].end, self.cuts[1].start = 90, 90
        del self.shot.tracks[0].sections[1]
        self.retime(75)
        self.assertEqual((self.cuts[0].start, self.cuts[0].end), (0, 75))

    def test_sections_left_at_the_old_out_point_are_reported(self):
        report = self.retime(112)
        self.assertEqual(self.state(), [(0, 50), (50, 112), (0, 112), (112, 172), 112, 172])
        self.assertEqual(report["ends_at_old_out"], ["sh010: SubTrack", "Hero: AnimTrack"])

    def test_the_same_length_reports_nothing(self):
        self.assertEqual(self.retime(100)["ends_at_old_out"], [])


class EmptyLevelTest(unittest.TestCase):
    TEMP = "/Game/_Temp/L_EmptyTest"

    def run_test(self, exists, open_map, opened=True):
        unreal, levels, editor = mock.MagicMock(), mock.Mock(), mock.Mock()
        levels.new_level.return_value = opened and not exists   # the engine refuses a path that exists
        levels.load_level.return_value = opened
        editor.get_editor_world.return_value.get_path_name.return_value = open_map
        unreal.get_editor_subsystem.side_effect = {unreal.LevelEditorSubsystem: levels,
                                                   unreal.UnrealEditorSubsystem: editor}.__getitem__
        unreal.EditorAssetLibrary.does_asset_exist.return_value = exists
        with mock.patch.multiple(ue_cine, _u=lambda: unreal, _sections=lambda *a: []):
            return ue_cine.empty_level_test("master"), levels

    def test_the_second_call_opens_the_level_it_left(self):
        for exists in (False, True):
            with self.subTest(exists=exists):
                deps, levels = self.run_test(exists, self.TEMP + ".L_EmptyTest")
                self.assertEqual(deps, {})
                self.assertEqual(levels.load_level.called, exists)

    def test_the_old_map_is_not_taken_for_the_empty_one(self):
        with self.assertRaisesRegex(RuntimeError, "L_Street"):
            self.run_test(False, "/Game/Maps/L_Street.L_Street", opened=False)


class WarmUpInGraphSnapshot(unittest.TestCase):
    def test_the_layer_value_does_not_hide_the_warm_up_count(self):
        for order in (("num_warm_up_frames", "layer_warm_up_frames"), ("layer_warm_up_frames", "num_warm_up_frames")):
            values = {"num_warm_up_frames": 32, "layer_warm_up_frames": 0}
            nodes = [{"class": "MovieGraphWarmUpSettingNode", "properties": {k: values[k] for k in order}}]
            settings = ue_cine.normalize_graph_snapshot({"nodes": nodes})
            self.assertEqual((settings["warmup_frames"], settings["layer_warmup_frames"]), (32, 0))


class OcioInGraphSnapshot(unittest.TestCase):
    def mode(self, **properties):
        nodes = [{"class": "MovieGraphDeferredRenderPassNode",
                  "properties": {"disable_tone_curve": True, "allow_ocio": True}},
                 {"class": "MovieGraphImageSequenceOutputNode_EXR", "properties": properties}]
        return ue_cine.color_mode(ue_cine.normalize_graph_snapshot({"nodes": nodes}))

    def test_an_applied_configuration_is_not_linear_srgb(self):
        self.assertEqual(self.mode(override_ocio_configuration=True, ocio_enabled=True), "ocio_other")
        self.assertEqual(self.mode(override_ocio_configuration=True), "ocio_other")

    def test_a_configuration_that_is_off_or_not_overridden_does_not_count(self):
        self.assertEqual(self.mode(override_ocio_configuration=True, ocio_enabled=False), "linear_srgb")
        self.assertEqual(self.mode(override_ocio_configuration=False, ocio_enabled=True), "linear_srgb")
        self.assertEqual(self.mode(override_compression=True), "linear_srgb")


if __name__ == "__main__":
    unittest.main()
