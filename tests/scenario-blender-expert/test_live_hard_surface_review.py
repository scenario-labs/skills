"""Runs bx_hardsurface.review() in a real Blender: its _set_mode wrapper must match the call bx_review makes.

A wrapper without `culling` raised TypeError on every call (issue #475).
hard_surface_review_cases.py renders a box in a shared mode and in an extra one, culling off and on.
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
EXPERT = FAMILY / "scenario-blender-expert" / "scripts"
HARD_SURFACE = FAMILY / "scenario-blender-hard-surface" / "scripts"


@unittest.skipIf(SKIP, SKIP)
class HardSurfaceReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.mkdtemp(prefix="bx_hs_review_test_")
        cls.addClassCleanup(shutil.rmtree, tmp, ignore_errors=True)
        out = Path(tmp) / "cases.json"
        run = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
             "-P", str(HERE / "hard_surface_review_cases.py"), "--", str(EXPERT), str(HARD_SURFACE), str(out), tmp],
            capture_output=True, text=True, timeout=600,
        )
        if run.returncode != 0:
            raise AssertionError(run.stdout[-3000:] + run.stderr[-3000:])
        cls.c = json.loads(out.read_text())

    def test_each_mode_renders_with_its_own_matcap(self):
        for case in ("plain", "culled"):
            with self.subTest(case=case):
                self.assertTrue(self.c[case]["sheet"])
                self.assertEqual(self.c[case]["lights"], ["clay_studio.exr", self.c["extra_light"]])

    def test_culling_reaches_both_branches(self):
        for mode in ("matcap", "hsgrey"):
            with self.subTest(mode=mode):
                self.assertEqual(self.c["plain"]["magenta"][mode], 0)
                self.assertGreater(self.c["culled"]["magenta"][mode], 0.2)

    def test_bx_review_and_the_scene_are_left_as_found(self):
        self.assertTrue(self.c["set_mode_restored"])
        self.assertEqual(self.c["objects_after"], ["Box"])


if __name__ == "__main__":
    unittest.main()
