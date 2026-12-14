"""Offline checks for the Unreal fantasy tree example."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[2] / "skills/game-engines/unreal/scenario-unreal-fantasy-trees"


def run_tool(script, *args, status=0):
    result = subprocess.run(
        [sys.executable, SKILL / "scripts" / script, SKILL / "assets/branch-pair.json", *args],
        capture_output=True, text=True,
    )
    if result.returncode != status:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    return json.loads(result.stdout)


def make_box(path, top):
    corners = [(-20, -40), (20, -40), (20, 40), (-20, 40)]
    vertices = [f"v {x} {y} {z}" for z in (0, top) for x, y in corners]
    faces = ["f 1 3 2", "f 1 4 3", "f 5 6 7", "f 5 7 8"]
    for a, b in ((1, 2), (2, 3), (3, 4), (4, 1)):
        faces.extend([f"f {a} {b} {b+4}", f"f {a} {b+4} {a+4}"])
    path.write_text("\n".join(vertices + faces) + "\n", encoding="ascii")


class FantasyTrees(unittest.TestCase):
    def test_bark_uv_preserves_the_example_geometry(self):
        with tempfile.TemporaryDirectory() as folder:
            box = Path(folder) / "stock.obj"
            make_box(box, 220)
            plain = Path(folder) / "plain.obj"
            bark = Path(folder) / "bark.obj"
            result = run_tool("crown.py", plain)
            self.assertEqual((result["shoots"], result["triangles"]), (2, 4040))
            self.assertEqual(run_tool("crown.py", bark, "--stock", box, "--bark-uv"), result)
            a, b = [p.read_text(encoding="ascii").splitlines() for p in (plain, bark)]
            self.assertNotEqual([s for s in a if s.startswith("vt ")], [s for s in b if s.startswith("vt ")])
            geometry = ("v ", "vn ", "f ", "g ")
            self.assertEqual([s for s in a if s.startswith(geometry)], [s for s in b if s.startswith(geometry)])

    def test_collar_can_hit_stock_even_with_both_centres_inside(self):
        with tempfile.TemporaryDirectory() as folder:
            box = Path(folder) / "stock.obj"
            make_box(box, 220)
            self.assertEqual(run_tool("check_collars.py", box)["cap_contact"], [])
            make_box(box, 206.5)
            report = run_tool("check_collars.py", box, status=1)
            self.assertEqual(report["outside_or_ambiguous"], [])
            self.assertEqual(report["cap_contact"], [102])

