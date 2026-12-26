"""Runs bx_uvbake's high to low bake in a real Blender with `maps` in several orders.

The adaptive bake takes each texel's extrusion from the NORMAL pass, and every later pass reuses
it. bake_cases.py bakes the same pair in each order and writes the results to JSON; these tests
read them. Without Blender every test skips.
"""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from live_blender import BLENDER, SKIP

HERE = Path(__file__).parent
SCRIPTS = HERE.parents[1] / "skills" / "dcc" / "blender" / "scenario-blender-uv-baking" / "scripts"


@unittest.skipIf(SKIP, SKIP)
class BakeOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.mkdtemp(prefix="bx_bake_test_")
        out = Path(tmp) / "cases.json"
        run = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
             "-P", str(HERE / "bake_cases.py"), "--", str(SCRIPTS), str(out), tmp],
            capture_output=True, text=True, timeout=600,
        )
        if run.returncode != 0:
            raise AssertionError(run.stdout[-3000:] + run.stderr[-3000:])
        cls.r = json.loads(out.read_text(encoding="utf-8"))
        shutil.rmtree(tmp, ignore_errors=True)

    def test_the_fixture_needs_several_extrusions(self):
        share = self.r["normal_ao"]["texel_share"]
        self.assertGreater(sum(s > 0.05 for s in share), 1, share)

    def test_normal_listed_after_other_maps_bakes_every_map(self):
        for name, files in (("ao_normal", ["Low_ao.png", "Low_normal.png"]),
                            ("diffuse_ao_normal", ["Low_ao.png", "Low_diffuse.png", "Low_normal.png"])):
            with self.subTest(case=name):
                self.assertIsNone(self.r[name]["error"])
                self.assertEqual(self.r[name]["files"], files)

    def test_the_order_of_maps_does_not_change_the_pixels(self):
        self.assertEqual(self.r["ao_normal"].get("same_as_normal_ao"), {"NORMAL": True, "AO": True})

    def test_normal_is_saved_only_when_maps_names_it(self):
        r = self.r["ao_only"]
        self.assertEqual(r["files"], ["Low_ao.png"])
        self.assertEqual(r["reported"], ["AO"])
        self.assertEqual(r["same_as_normal_ao"], {"AO": True})

    def test_a_single_pass_bake_takes_any_order(self):
        r = self.r["ao_normal_one_pass"]
        self.assertIsNone(r["error"])
        self.assertIsNone(r["texel_share"])
        self.assertEqual(r["files"], ["Low_ao.png", "Low_normal.png"])


if __name__ == "__main__":
    unittest.main()
