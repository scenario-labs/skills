"""Exercise the P16 skeleton move example verbatim in background Blender."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from live_blender import BLENDER, SKIP

HERE = Path(__file__).parent
RIGGING = HERE.parents[1] / "skills" / "dcc" / "blender" / "scenario-blender-rigging"


@unittest.skipIf(SKIP, SKIP)
class SkeletonMove(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(prefix="bx_skeleton_test_") as tmp:
            out = Path(tmp) / "cases.json"
            run = subprocess.run(
                [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
                 "-P", str(HERE / "skeleton_cases.py"), "--", str(RIGGING), str(out)],
                capture_output=True, text=True, timeout=600,
            )
            if run.returncode != 0:
                raise AssertionError(run.stdout[-3000:] + run.stderr[-3000:])
            cls.r = json.loads(out.read_text(encoding="utf-8"))

    def test_hierarchy_and_unweighted_socket(self):
        self.assertEqual(self.r["parents"], {"root": None, "shaft": "root", "tip_a": "shaft",
                                             "tip_b": "tip_a", "grip": "tip_b"})
        self.assertFalse(self.r["socket_deforms"])
        self.assertLess(self.r["socket_error"], 1e-5)
        self.assertCountEqual(self.r["groups"], ["root", "shaft", "tip_a", "tip_b"])

    def test_weight_partition(self):
        self.assertLess(self.r["sum_error"], 1e-6)
        self.assertLess(self.r["merge_error"], 1e-6)
        self.assertEqual(self.r["split"], [[1, 0], [0.75, 0.25], [0.5, 0.5], [0.25, 0.75], [0, 1]])

    def test_rest_and_five_moving_poses(self):
        self.assertEqual(self.r["segments"], [1] * 4)
        self.assertEqual(len(self.r["errors"]), 6)
        self.assertLess(max(self.r["errors"]), 1e-4)
        self.assertEqual(len(self.r["motion"]), 5)
        self.assertGreater(min(self.r["motion"]), 0.01)

    def test_repeating_the_split_turn_fails_the_gate(self):
        self.assertIn("Pose 1 differs", self.r["failure"])
        self.assertGreaterEqual(self.r["repeated_error"], 1e-4)

    def test_rest_position_rig_fails_the_motion_gate(self):
        for case in ("target", "source", "both"):
            with self.subTest(rest_position=case):
                self.assertIn("Pose 1 did not move both meshes", self.r["stationary"][case])

    def test_roll_and_baked_rest(self):
        self.assertLess(self.r["roll_error"], 1e-6)
        self.assertLess(self.r["axes_error"], 1e-5)
        for length, expected in zip(self.r["lengths"], [0.125, 0.375, 0.25, 0.25]):
            self.assertAlmostEqual(length, expected, places=5)


if __name__ == "__main__":
    unittest.main()
