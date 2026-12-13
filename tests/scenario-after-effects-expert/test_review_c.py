"""Review round 1, group C: compositing scripts fail closed and never wrap.

integration_check.py: unknown --only names, empty selections, a matte that fills the frame, resting columns with no
shadow, the material gate without a neutral. matte_metrics.py: no neighborhood wraps across the frame edge, empty
plate selections.

numpy and Pillow only. Each case builds its frames in a temporary folder.
"""

import argparse
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
FAMILY = HERE.parents[1] / "skills" / "dcc" / "after-effects"
COMPOSITING = FAMILY / "scenario-after-effects-compositing" / "scripts"
INTEGRATION = COMPOSITING / "integration_check.py"
sys.path.insert(0, str(COMPOSITING))

import integration_check as ic  # noqa: E402
import matte_metrics as mm  # noqa: E402


def run(script, *args, timeout=120):
    p = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def save(path, a, mode=None):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), mode).save(path)
    return path


class Temp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()


# ---------------------------------------------------------------- integration_check


def namespace(p, sc, out, **over):
    ns = argparse.Namespace(
        comp=p["comp"],
        plate=p["plate"],
        elem=p["elem"],
        matte=p["matte"],
        neutral=p["neutral"],
        shadow=p["shadow"],
        sun=sc["sun"],
        plate_shadow=sc["plate_shadow"],
        plate_lit=sc["plate_lit"],
        plate_length=sc["plate_length"],
        object_height=sc["object_height"],
        only=None,
        no_shadow=None,
        light="back",
        out=str(out),
        selftest=None,
        rendered=False,
        comp_rim=False,
        ground_shadow=None,
        ground_albedo=0.35,
    )
    for k, v in over.items():
        setattr(ns, k, v)
    return ns


def run_inproc(ns):
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        rc = ic.run(ns)
    return rc, json.loads(buf.getvalue())


class IntegrationFailsClosed(Temp):
    def planted(self, variant="good", **arrays):
        sc = ic._scene(variant)
        sc.update(arrays)
        p = {}
        for k in ("comp", "plate", "elem", "neutral", "matte", "shadow"):
            p[k] = str(save(self.tmp / ("%s.png" % k), sc[k]))
        return sc, p

    def test_unknown_or_empty_only_exits_2_without_a_gate(self):
        sc, p = self.planted()
        for only in ("ligth", "light,shdae", ",", ""):
            with self.subTest(only=only):
                rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json", only=only))
                self.assertEqual(rc, 2, r)
                self.assertEqual(r["verdict"], "incomplete")
                self.assertIn("error", r)
                self.assertNotIn("gates", r)

    def test_unknown_only_on_the_command_line_exits_2(self):
        sc, p = self.planted()
        rc, out, err = run(
            INTEGRATION, "--comp", p["comp"], "--elem", p["elem"], "--matte", p["matte"], "--neutral", p["neutral"],
            "--sun=" + sc["sun"], "--only", "ligth",
        )  # fmt: skip
        self.assertEqual(rc, 2, out + err)
        self.assertNotEqual(json.loads(out)["verdict"], "pass")

    def test_light_shade_selection_still_returns_the_rim(self):
        sc, p = self.planted()
        rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json", only="light,shade"))
        self.assertEqual(rc, 0, r["failed"])
        self.assertEqual(sorted(r["gates"]), ["light", "rim", "shade"])

    def test_material_selected_without_a_neutral_is_skipped_not_passed(self):
        sc, p = self.planted()
        p["neutral"] = None
        rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json", only="material"))
        self.assertEqual(rc, 2, r)
        self.assertEqual(r["skipped"], ["material"])
        self.assertEqual(r["verdict"], "incomplete")

    def test_every_gate_is_reported_without_a_neutral(self):
        sc, p = self.planted()
        p["neutral"] = None
        rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json"))
        self.assertIn("material", r["skipped"])
        self.assertEqual(sorted(r["gates"]), sorted(ic.GATES))
        self.assertNotEqual(rc, 0)

    def test_empty_matte_exits_2_with_an_error(self):
        sc, p = self.planted(matte=np.zeros((540, 960), np.float32))
        rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json"))
        self.assertEqual(rc, 2, r)
        self.assertIn("error", r)

    def test_a_matte_too_small_for_a_core_skips_instead_of_raising(self):
        m = np.zeros((540, 960), np.float32)
        m[300:306, 400:406] = 1.0
        sc, p = self.planted(matte=m)
        rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json"))
        for name in ("light", "shade", "rim", "finish", "material"):
            self.assertIsNone(r["gates"][name]["pass"], name)
            self.assertIn("skipped", r["gates"][name], name)
        self.assertNotEqual(rc, 0)

    def test_a_matte_that_fills_the_frame_ends_and_does_not_pass_light(self):
        h, w = 120, 160
        yy, xx = np.mgrid[:h, :w]
        lit = np.repeat((0.3 + 0.5 * xx / w)[..., None], 3, -1)
        for k, a in (("elem", lit), ("comp", lit), ("neutral", np.full((h, w, 3), 0.6)), ("matte", np.ones((h, w)))):
            save(self.tmp / (k + ".png"), a)
        rc, out, err = run(
            INTEGRATION, "--comp", self.tmp / "comp.png", "--elem", self.tmp / "elem.png", "--matte", self.tmp / "matte.png",
            "--neutral", self.tmp / "neutral.png", "--sun", "400,-200", "--only", "light", timeout=60,
        )  # fmt: skip
        r = json.loads(out)
        self.assertNotEqual(rc, 0, out + err)
        self.assertNotEqual(r["verdict"], "pass")
        self.assertIsNone(r["gates"]["light"]["pass"])
        self.assertIn("fills the frame", r["gates"]["light"]["skipped"])

    def test_shadow_under_part_of_the_footprint_fails_contact(self):
        sc = ic._scene("good")
        good_s = sc["shadow"]
        # the planted shadow removed under the left half of the resting footprint (and everywhere left of it)
        cut = good_s.copy()
        cut[380:, :425] = 0
        _, p = self.planted(shadow=cut)
        rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json", only="contact"))
        c = r["gates"]["contact"]
        self.assertFalse(c["pass"], c)
        self.assertLess(c["coverage"], ic.LIMITS["contactCoverage"])
        self.assertLessEqual(c["value"], ic.LIMITS["gap"])  # the covered columns alone would pass
        self.assertEqual(rc, 1)

    def test_reference_scene_passes_contact_with_its_coverage_reported(self):
        sc, p = self.planted()
        rc, r = run_inproc(namespace(p, sc, self.tmp / "r.json", only="contact"))
        c = r["gates"]["contact"]
        self.assertTrue(c["pass"], c)
        self.assertGreaterEqual(c["coverage"], ic.LIMITS["contactCoverage"])
        self.assertLessEqual(c["columns"], c["restingColumns"])
        self.assertEqual(rc, 0)


# ---------------------------------------------------------------- matte_metrics


class MatteMetricsNoWrap(Temp):
    def test_dilation_does_not_reach_the_opposite_edge(self):
        m = np.zeros((20, 30), bool)
        m[0, 0] = True
        d = mm.shift_or(m, 2)
        self.assertTrue(d[2, 2])
        self.assertFalse(d[-1].any())
        self.assertFalse(d[:, -1].any())

    def test_erosion_keeps_a_subject_cut_by_the_frame_edge(self):
        m = np.ones((20, 30), bool)
        m[:, 0] = False
        e = mm.erode(m, 1)
        self.assertTrue(e[:, -1].all())  # the right frame edge is not an outline
        self.assertFalse(e[:, 1].any())  # one px from the real outline at column 0

    def test_depth_counts_from_the_outline_not_from_the_frame_edge(self):
        m = np.zeros((40, 30), bool)
        m[20:] = True
        d = mm.depth_in(m, 5)
        self.assertEqual(d[-1, 15], 5)
        self.assertEqual(d[20, 15], 0)
        self.assertEqual(d[21, 15], 1)

    def test_local_mean_reads_nothing_from_the_opposite_edge(self):
        v = np.zeros((20, 30), np.float32)
        v[:, :2] = 1.0
        out = mm.local_mean(v, np.ones((20, 30), bool), 3)
        np.testing.assert_allclose(out[:, -1], 0.0)
        self.assertGreater(out[10, 0], 0.0)

    def test_light_reports_unavailable_plate_levels_and_keeps_the_subject(self):
        h, w = 80, 120
        fg = np.zeros((h, w, 4))
        fg[20:60, 40:80] = [0.5, 0.4, 0.3, 1.0]
        save(self.tmp / "fg.png", fg, "RGBA")
        save(self.tmp / "bg.png", np.ones((h, w, 3)))
        res = mm.cmd_light(argparse.Namespace(fg=str(self.tmp / "fg.png"), bg=str(self.tmp / "bg.png"), alpha=None, ring=3))
        self.assertIsNone(res["plate_near_luma_p1_p99"])
        self.assertIsNone(res["plate_luma_p1_p99"])
        self.assertEqual(len(res["subject_luma_p1_p99"]), 2)
        json.dumps(res)

    def test_light_on_an_empty_subject_returns_an_error(self):
        save(self.tmp / "fg.png", np.zeros((40, 40, 4)), "RGBA")
        save(self.tmp / "bg.png", np.full((40, 40, 3), 0.5))
        res = mm.cmd_light(argparse.Namespace(fg=str(self.tmp / "fg.png"), bg=str(self.tmp / "bg.png"), alpha=None, ring=3))
        self.assertIn("error", res)


if __name__ == "__main__":
    unittest.main()
