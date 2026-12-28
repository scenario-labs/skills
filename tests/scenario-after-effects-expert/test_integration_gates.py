"""integration_check.py on its own planted scene (a sphere on a textured ground, sun low on the left): the good scene
passes every gate, and a defect in the light, shade, density, finish, hue or length fails its gate and no other.
test_integration_gates_surface.py has the other gates, test_integration_offline.py the command line."""

import unittest

from integration_planted import GATES, ic, planted


class IntegrationGates(unittest.TestCase):
    def test_good_scene_passes_every_gate(self):
        rc, r = planted("good")
        self.assertEqual(rc, 0, r["failed"])
        self.assertEqual(r["failed"], [])
        self.assertEqual(r.get("skipped", []), [])
        self.assertEqual(sorted(r["gates"]), sorted(GATES))
        for name, g in r["gates"].items():
            self.assertTrue(g["pass"], (name, g))

    def test_good_scene_values_sit_inside_the_documented_limits(self):
        _, r = planted("good")
        g = r["gates"]
        self.assertLessEqual(g["shade"]["value"], ic.LIMITS["shade"])
        self.assertLessEqual(g["density"]["value"], ic.LIMITS["density"])
        self.assertGreaterEqual(g["softness"]["value"], ic.LIMITS["softness"])
        self.assertLessEqual(g["material"]["value"], ic.LIMITS["material"])
        self.assertGreaterEqual(g["rim"]["value"], ic.LIMITS["rim"])

    def test_front_lit_element_fails_light_shade_and_rim(self):
        rc, r = planted("frontlit")
        self.assertEqual(rc, 1)
        self.assertEqual(sorted(r["failed"]), ["light", "rim", "shade"])
        self.assertGreater(r["gates"]["shade"]["value"], ic.LIMITS["shade"])

    def test_pale_shadow_fails_density_only(self):
        rc, r = planted("pale")
        self.assertEqual(rc, 1)
        self.assertEqual(r["failed"], ["density"])
        # the shadow is lighter than the plate's own (gap beyond the limit)
        self.assertGreater(r["gates"]["density"]["value"], ic.LIMITS["density"])

    def test_crushed_blacks_fail_finish_only(self):
        rc, r = planted("crushed")
        self.assertEqual(rc, 1)
        self.assertEqual(r["failed"], ["finish"])

    def test_neutral_shadow_hue_fails_hue_only(self):
        rc, r = planted("neutralhue")
        self.assertEqual(rc, 1)
        self.assertEqual(r["failed"], ["hue"])

    def test_short_shadow_fails_length_only(self):
        rc, r = planted("short")
        self.assertEqual(rc, 1)
        self.assertEqual(r["failed"], ["length"])


if __name__ == "__main__":
    unittest.main()
