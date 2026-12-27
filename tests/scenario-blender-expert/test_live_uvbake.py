"""Runs bx_uvbake's ID bake in a real Blender, in two processes.

Python seeds str hashes per process, so a color derived from hash() changes on every run while
staying stable within one (#476): only a second process shows it. Without Blender every test skips.
"""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from live_blender import BLENDER, SKIP

HERE = Path(__file__).parent
SCRIPTS = HERE.parents[1] / "skills" / "dcc" / "blender" / "scenario-blender-uv-baking" / "scripts"


def bake():
    with tempfile.TemporaryDirectory(prefix="bx_uvbake_test_") as tmp:
        run = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
             "-P", str(HERE / "uvbake_cases.py"), "--", str(SCRIPTS), tmp],
            capture_output=True, text=True, timeout=600,
        )
        if run.returncode != 0:
            raise AssertionError(run.stdout[-3000:] + run.stderr[-3000:])
        return json.loads(Path(tmp, "cases.json").read_text(encoding="utf-8"))


@unittest.skipIf(SKIP, SKIP)
class IdMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.first, cls.second = bake(), bake()

    def test_a_material_keeps_its_color_in_another_process(self):
        self.assertNotEqual(self.first["hash_probe"], self.second["hash_probe"])  # else it proves nothing
        self.assertEqual(self.first["material"], self.second["material"])

    def test_two_materials_get_two_colors(self):
        hull, metal = self.first["material"]
        self.assertNotEqual(hull, metal)

    def test_object_source_colors_each_object(self):
        left, right = self.first["object"]
        self.assertNotEqual(left, right)
        self.assertEqual(self.first["object"], self.second["object"])


if __name__ == "__main__":
    unittest.main()
