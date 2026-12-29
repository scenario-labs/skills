"""Offline checks for the Unreal fantasy tree example."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[2] / "skills/game-engines/unreal/scenario-unreal-fantasy-trees"
EXAMPLE = SKILL / "assets/branch-pair.json"


def run_tool(script, *args, status=0, spec=EXAMPLE):
    result = subprocess.run(
        [sys.executable, SKILL / "scripts" / script, spec, *args],
        capture_output=True, text=True,
    )
    if result.returncode != status:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    return json.loads(result.stdout) if status < 2 else result.stderr


def make_box(path, top, lid=True, split=False):
    corners = [(-20, -40), (20, -40), (20, 40), (-20, 40)]
    vertices = [f"v {x} {y} {z}" for z in (0, top) for x, y in corners]
    faces = ["f 1 3 2", "f 1 4 3"]
    if split:  # The lid gets its own vertices, as at a UV seam.
        vertices += vertices[4:]
        faces += ["f 9 10 11", "f 9 11 12"]
    elif lid:
        faces += ["f 5 6 7", "f 5 7 8"]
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

    def test_collar_can_hit_stock_even_with_both_centers_inside(self):
        with tempfile.TemporaryDirectory() as folder:
            box = Path(folder) / "stock.obj"
            make_box(box, 220)
            self.assertEqual(run_tool("check_collars.py", box)["cap_contact"], [])
            make_box(box, 206.5)
            report = run_tool("check_collars.py", box, status=1)
            self.assertEqual(report["outside_or_ambiguous"], [])
            self.assertEqual(report["cap_contact"], [102])

    def test_collar_fit_moves_the_first_ring_only_and_clears_the_contact(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            box = folder / "stock.obj"
            make_box(box, 206.5)
            spec = json.loads(EXAMPLE.read_text(encoding="utf-8"))
            spec["sockets"][1].update(collar_offset_cm=[0, 0, -4], collar_scale=.9)
            fitted = folder / "fitted.json"
            fitted.write_text(json.dumps(spec), encoding="utf-8")
            report = run_tool("check_collars.py", box, spec=fitted)
            self.assertEqual((report["outside_or_ambiguous"], report["cap_contact"]), ([], []))
            run_tool("crown.py", folder / "plain.obj", "--bark-uv")
            run_tool("crown.py", folder / "fitted.obj", "--bark-uv", spec=fitted)
            a, b = [(folder / name).read_text(encoding="ascii").splitlines()
                    for name in ("plain.obj", "fitted.obj")]
            self.assertEqual(len(a), len(b))
            moved = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
            self.assertTrue(all(a[i].startswith("v ") for i in moved))
            # One contiguous ring: round(2.8 * 1.6) + 5 sides.
            self.assertEqual(moved, list(range(moved[0], moved[0] + 9)))

    def test_center_outside_the_stock_is_refused_by_both_tools(self):
        with tempfile.TemporaryDirectory() as folder:
            box, crown = Path(folder) / "stock.obj", Path(folder) / "crown.obj"
            make_box(box, 190)
            report = run_tool("check_collars.py", box, status=1)
            self.assertEqual(report["outside_or_ambiguous"], [102])
            self.assertIn("Socket 102", run_tool("crown.py", crown, "--stock", box, status=2))
            self.assertFalse(crown.exists())

    def test_an_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            crown = Path(folder) / "crown.obj"
            crown.write_text("mine", encoding="ascii")
            run_tool("crown.py", crown, status=2)
            self.assertEqual(crown.read_text(encoding="ascii"), "mine")

    def test_an_open_stock_is_refused_by_both_tools(self):
        with tempfile.TemporaryDirectory() as folder:
            box, crown = Path(folder) / "stock.obj", Path(folder) / "crown.obj"
            # The cap of socket 102 leaves through the missing lid without touching a face.
            make_box(box, 206.5, lid=False)
            self.assertIn("4 open edges", run_tool("check_collars.py", box, status=2))
            self.assertIn("4 open edges", run_tool("crown.py", crown, "--stock", box, status=2))
            self.assertFalse(crown.exists())
            # Doubled faces make every edge count even. The hole is still there.
            rows = box.read_text(encoding="ascii").splitlines()
            box.write_text("\n".join(rows + [r for r in rows if r[0] == "f"]), encoding="ascii")
            self.assertIn("face twice", run_tool("check_collars.py", box, status=2))
            make_box(box, 220, split=True)
            self.assertEqual(run_tool("check_collars.py", box)["cap_contact"], [])

    def test_a_center_on_a_flat_face_is_refused_by_both_tools(self):
        with tempfile.TemporaryDirectory() as folder:
            box, crown = Path(folder) / "stock.obj", Path(folder) / "crown.obj"
            make_box(box, 206)
            self.assertEqual(run_tool("check_collars.py", box, status=1)["outside_or_ambiguous"], [102])
            self.assertIn("Socket 102", run_tool("crown.py", crown, "--stock", box, status=2))

    def test_a_ray_that_only_touches_two_tips_is_not_inside(self):
        with tempfile.TemporaryDirectory() as folder:
            stock, spec = Path(folder) / "stock.obj", Path(folder) / "spec.json"
            tips = [(10, 0, 0), (11, 1, 0), (11, 1, 1), (10, 1, 1)]
            rows = [f"v {x*m} {y} {z}" for m in (1, -1) for x, y, z in tips]
            rows += [f"f {a+n} {b+n} {c+n}" for n in (0, 4)
                     for a, b, c in ((1, 2, 3), (1, 3, 4), (1, 4, 2), (2, 4, 3))]
            stock.write_text("\n".join(rows), encoding="ascii")
            socket = {"seed": 1, "base_cm": [0, 0, 0], "axis": [0, 0, 1], "radius_cm": 1,
                      "length_cm": 10, "orders": 1}
            spec.write_text(json.dumps({"seed": 1, "sockets": [socket]}), encoding="utf-8")
            report = run_tool("check_collars.py", stock, status=1, spec=spec)
            self.assertEqual(report["outside_or_ambiguous"], [1])
