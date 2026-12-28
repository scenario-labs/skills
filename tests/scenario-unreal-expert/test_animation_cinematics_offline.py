"""Offline tests of ue_anim and ue_cine logic that needs an editor only for its last step.

A small stand-in replaces the `unreal` module, so no Unreal Editor is needed. The tests pin
what a failed import record holds, that a refused keyed clip leaves no asset and no open
bracket, that a retarget override set is applied or raises, that a chain plan makes its
goals first, and when a render graph counts as OCIO.
"""

import pathlib
import sys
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
