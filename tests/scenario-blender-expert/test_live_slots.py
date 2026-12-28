"""Runs the helpers that reuse an action in a real Blender, on actions several objects share.

slot_cases.py builds the scenes and writes the results to JSON; these tests read them.
Without Blender, or below the family's version floor (live_blender.py), every test skips.
"""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from live_blender import BLENDER, SKIP

HERE = Path(__file__).parent
FAMILY = HERE.parents[1] / "skills" / "dcc" / "blender"


@unittest.skipIf(SKIP, SKIP)
class SharedActionSlots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.mkdtemp(prefix="bx_slots_test_")
        out = Path(tmp) / "cases.json"
        run = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
             "-P", str(HERE / "slot_cases.py"), "--", str(FAMILY), str(out)],
            capture_output=True, text=True, timeout=600,
        )
        if run.returncode != 0:
            raise AssertionError(run.stdout[-3000:] + run.stderr[-3000:])
        cls.r = json.loads(out.read_text())
        shutil.rmtree(tmp, ignore_errors=True)

    def test_push_layer_keeps_a_borrowed_slot(self):
        self.assertEqual(self.r["source"][-1], [0, 0, 5])
        self.assertEqual(self.r["double_layered"], self.r["source"])

    def test_push_layer_keeps_the_timing_of_a_slot_that_starts_late(self):
        self.assertEqual(self.r["source_layered"], self.r["source"])

    def test_push_layer_keeps_the_range_of_an_action_after_before_or_across_frame_0(self):
        self.assertEqual(len(self.r["ranges"]), 3)
        for first, got in self.r["ranges"].items():
            with self.subTest(first=first):
                whole = [int(first), int(first) + 14]
                self.assertEqual(got["action"], whole)
                self.assertEqual(got["strip"], whole)
                self.assertEqual(got["source"][-1], [0, 0, 5])
                self.assertEqual(got["layered"], got["source"])

    def test_push_layer_keeps_the_blend_and_influence_of_the_layer_below(self):
        self.assertEqual(len(self.r["stacked"]), 4)
        for name, got in self.r["stacked"].items():
            with self.subTest(layer=name):
                x = 2.25 if name.endswith("0.5") else 2.5
                self.assertEqual(got["x"], [x, x, x + 0.25])
                self.assertEqual(got["after"], got["before"])

    def test_push_layer_keeps_the_influence_of_a_layer_keyed_between_frames(self):
        self.assertEqual(self.r["between_frames"], {"20.75": [2.5], "-6.5": [2.5]})

    def test_push_layer_keeps_an_action_that_has_no_strip_below(self):
        self.assertEqual(len(self.r["alone"]), 3)
        for name, got in self.r["alone"].items():
            with self.subTest(action=name):
                self.assertEqual(got["before"][-1], [4, 0, 0])
                self.assertEqual(got["after"], got["before"])

    def test_action_drive_refuses_to_guess(self):
        self.assertIn("OBRigA", self.r["ambiguous"] or "")
        self.assertIn("OBRigB", self.r["ambiguous"] or "")
        self.assertEqual(self.r["constraints_left"], 0)

    def test_action_drive_uses_the_right_slot(self):
        self.assertEqual(self.r["given_slot"], -40.0)
        self.assertEqual(self.r["name_match"], -40.0)
        self.assertEqual(self.r["single_slot"], 30.0)

    def test_action_drive_takes_the_only_slot_that_fits_beside_shape_keys(self):
        self.assertEqual(self.r["one_fits_beside_shape_keys"], 30.0)

    def test_action_drive_leaves_no_constraint_after_a_slot_it_cannot_use(self):
        self.assertEqual(len(self.r["bad_slots"]), 4)
        for name, (error, left) in self.r["bad_slots"].items():
            with self.subTest(slot=name):
                self.assertIn("slot", error or "")
                self.assertEqual(left, 0)


if __name__ == "__main__":
    unittest.main()
