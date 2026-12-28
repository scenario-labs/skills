"""integration_check.py on its planted scene: a defect in the shadow's softness or contact, the material or the rim
fails its gate and no other, and --no-shadow marks the shadow gates as not applicable."""

import argparse
import unittest
from pathlib import Path

from integration_planted import _SHARED, ic, planted, planted_paths, run_inproc


class IntegrationSurfaceGates(unittest.TestCase):
    def test_uniform_penumbra_fails_softness_only(self):
        rc, r = planted("uniform")
        self.assertEqual(rc, 1)
        self.assertEqual(r["failed"], ["softness"])
        self.assertLess(r["gates"]["softness"]["value"], ic.LIMITS["softness"])

    def test_wide_contact_shadow_fails_contact_only(self):
        rc, r = planted("wide")
        self.assertEqual(rc, 1)
        self.assertEqual(r["failed"], ["contact"])

    def test_off_color_material_fails_material_only(self):
        rc, r = planted("offcolor")
        self.assertEqual(rc, 1)
        self.assertEqual(r["failed"], ["material"])
        self.assertGreater(r["gates"]["material"]["value"], ic.LIMITS["material"])

    def test_hard_outline_fails_rim_on_a_keyed_relight_and_is_read_when_rendered(self):
        rc, r = planted("stroke")
        self.assertEqual(r["failed"], ["rim"])
        self.assertEqual(rc, 1)
        # a 3D render is read, not gated, on the rim (the selftest's own expectation)
        rc, r = planted("stroke", rendered=True)
        self.assertEqual(r["failed"], [])
        self.assertEqual(rc, 0)
        # the comp-rim flag says a rim layer was added over the render: its hardness is gated again
        rc, r = planted("stroke", rendered=True, comp_rim=True)
        self.assertEqual(r["failed"], ["rim"])
        self.assertEqual(rc, 1)

    def test_no_shadow_marks_the_shadow_gates_na_and_not_skipped(self):
        sc, p = planted_paths("good", _SHARED.name)
        ns = argparse.Namespace(
            comp=p["comp"],
            plate=p["plate"],
            elem=p["elem"],
            matte=p["matte"],
            neutral=p["neutral"],
            shadow=None,
            sun=sc["sun"],
            plate_shadow=None,
            plate_lit=None,
            plate_length=None,
            object_height=None,
            only=None,
            no_shadow="held in the air",
            light="back",
            out=str(Path(_SHARED.name) / "noshadow.json"),
            selftest=None,
            rendered=False,
            comp_rim=False,
            ground_shadow=None,
            ground_albedo=0.35,
        )
        rc, r = run_inproc(ns)
        self.assertEqual(r["failed"], [])
        self.assertEqual(r.get("skipped", []), [])
        self.assertEqual(rc, 0)
        for name in ("density", "hue", "length", "softness", "contact"):
            self.assertEqual(r["gates"][name].get("na"), "held in the air", name)
            self.assertIsNone(r["gates"][name].get("pass"), name)


if __name__ == "__main__":
    unittest.main()
