"""Checks the values and the wear wiring two Unreal specialists hand to the editor, without Unreal.

- ue_light: the sun conditions pair an illuminance with an EV100 that exposes for it.
- ue_materials: worn coatings reveal what the piece is made of, on the Substrate and the legacy path.
  A recording stand-in replaces the material graph, so this proves the wiring, never engine names.
"""

import pathlib
import sys
import unittest
import unittest.mock as mock

REPO = pathlib.Path(__file__).resolve().parents[2]
FAMILY = REPO / "skills" / "game-engines" / "unreal"
for skill in ("scenario-unreal-lighting-rendering", "scenario-unreal-materials"):
    sys.path.insert(0, str(FAMILY / skill / "scripts"))

import ue_light  # noqa: E402
import ue_materials as um  # noqa: E402

SUN = ("sunlit", "late_afternoon", "low_sun")


class SunConditions(unittest.TestCase):
    def test_ev100_exposes_for_the_stated_lux(self):
        for name in SUN:
            c = ue_light.CONDITIONS[name]
            with self.subTest(name):
                self.assertLessEqual(abs(ue_light.ev100_for_illuminance(c["lux"]) - c["ev100"]), 1.0)

    def test_lower_sun_is_dimmer(self):
        for key in ("lux", "ev100"):
            values = [ue_light.CONDITIONS[n][key] for n in SUN]
            self.assertEqual(values, sorted(values, reverse=True))

    def test_rig_keeps_intensity_and_exposes_for_the_condition(self):
        elevations = {"sunlit": 55.0, "late_afternoon": 20.0, "low_sun": 8.0}
        for name in SUN:
            with self.subTest(name):
                rig = ue_light.exterior_rig_plan(name)
                sun = rig["lights"][0]
                self.assertEqual(sun["intensity"], ue_light.SKY["sun_zenith_lux"])
                self.assertAlmostEqual(-sun["rotation"]["pitch"], elevations[name])
                self.assertEqual(rig["exposure"]["min_ev100"], ue_light.CONDITIONS[name]["ev100"])
                self.assertEqual(rig["exposure"]["max_ev100"], ue_light.CONDITIONS[name]["ev100"])


class ConditionFinding(unittest.TestCase):
    def finding(self, lux, condition):
        return ue_light.condition_finding("wall", ue_light.ev100_for_illuminance(lux), condition)

    def test_sunlit_ground_and_wall_both_pass(self):
        for condition, ground, wall in (("late_afternoon", 32000, 84000), ("low_sun", 11700, 52000)):
            for lux in (ground, wall):
                with self.subTest(condition=condition, lux=lux):
                    self.assertEqual(self.finding(lux, condition)["status"], "pass")

    def test_sun_advice_keeps_the_intensity(self):
        f = self.finding(400, "low_sun")
        self.assertEqual(f["status"], "warn")
        self.assertIn("keep the sun at 120,000 lux", f["fix"])

    def test_other_conditions_stay_within_one_stop(self):
        for reads, status in ((7.4, "pass"), (7.6, "warn"), (5.4, "warn")):
            self.assertEqual(ue_light.condition_finding("street", reads, "blue_hour")["status"], status)
        self.assertIsNone(ue_light.condition_finding("street", 5.0))
        self.assertEqual(ue_light.condition_finding("street", 5.0, target_ev100=5.5)["status"], "pass")


class RecordingGraph:
    """Stands in for ue_materials.Graph: nodes are dicts, links go into each target's `pins`."""

    last = None

    def __init__(self, material):
        RecordingGraph.last = self
        self.nodes, self.outputs = [], {}

    def node(self, key, x, y, **props):
        n = {"key": key, "pins": {}, **props}
        self.nodes.append(n)
        return n

    def scalar(self, name, value, x, y, group="", priority=0, cpd_index=None):
        return self.node("scalar", x, y, name=name, value=value)

    def vector(self, name, rgb, x, y, group="", priority=0):
        return self.node("vector", x, y, name=name, value=tuple(rgb))

    def texture(self, name, x, y, *args, **kwargs):
        return self.node("tex", x, y, name=name)

    def switch(self, name, default, x, y, group="Features"):
        return self.node("switch", x, y, name=name)

    def const(self, value, x, y):
        return self.node("const", x, y, value=value)

    def link(self, a, a_out, b, pin):
        b["pins"][pin] = (a, a_out)

    def out(self, a, a_out, prop):
        self.outputs[prop] = a

    def op(self, key, a, b, x, y, a_out="", b_out=""):
        n = self.node(key, x, y)
        self.link(a, a_out, n, "A")
        self.link(b, b_out, n, "B")
        return n

    def finish(self):
        return {"failed_links": []}


class WearReveal(unittest.TestCase):
    def build(self, **kwargs):
        with mock.patch.multiple(um, Graph=RecordingGraph, new_material=lambda *a, **k: {}, _set=lambda *a: None, _u=mock.MagicMock()):
            um.build_kit_surface("/Game/M", **kwargs)
        return RecordingGraph.last

    def params(self, graph):
        return {n["name"]: n["value"] for n in graph.nodes if n["key"] in ("scalar", "vector")}

    def test_only_metal_reveals_metal(self):
        for made_of, metallic in (("metal", 1.0), ("plaster", 0.0), ("wood", 0.0)):
            for substrate in (True, False):
                with self.subTest(made_of=made_of, substrate=substrate):
                    p = self.params(self.build(substrate=substrate, reveals=made_of))
                    scalars, vectors = um.wear_reveal(made_of)
                    self.assertEqual(p["RevealMetallic"], metallic)
                    self.assertEqual({k: p[k] for k in (*scalars, *vectors)}, {**scalars, **vectors})

    def test_reveal_drives_the_worn_side(self):
        g = self.build(substrate=True)
        blend = g.outputs["MP_FRONT_MATERIAL"]
        worn = blend["pins"]["Foreground"][0]
        helper = worn["pins"]["Diffuse Albedo"][0]
        self.assertIs(worn["pins"]["F0"][0], helper)
        self.assertEqual(helper["pins"]["Base Color"][0]["name"], "RevealColor")
        self.assertEqual(helper["pins"]["Metallic"][0]["name"], "RevealMetallic")
        self.assertEqual(worn["pins"]["Roughness"][0]["name"], "RevealRoughness")
        self.assertEqual(blend["pins"]["Mix"][0]["name"], "UseWear")
        g = self.build(substrate=False)
        for prop, name in (("MP_BASE_COLOR", "RevealColor"), ("MP_METALLIC", "RevealMetallic"), ("MP_ROUGHNESS", "RevealRoughness")):
            self.assertEqual(g.outputs[prop]["pins"]["B"][0]["name"], name)

    def test_unknown_material_is_refused_before_an_asset_exists(self):
        with self.assertRaises(ValueError):
            um.wear_reveal("glass")
        with mock.patch.object(um, "new_material") as new_material, self.assertRaises(ValueError):
            um.build_kit_surface("/Game/M", substrate=True, reveals="glass")
        new_material.assert_not_called()

    def test_reveal_findings_name_the_instance(self):
        records = {"/Game/MI": {"scalars": {"RevealMetallic": 1.0}, "vectors": {"RevealColor": (0.1, 0.1, 0.1)}},
                   "/Game/MI_Old": {"vectors": {"BareMetalF0": (0.2, 0.2, 0.2)}}}
        found = um.audit_instance_values(records)
        self.assertEqual({f["asset"] for f in found}, set(records))
        self.assertTrue(any("/Game/MI:Reveal" in f["message"] for f in found))

    def test_audit_checks_the_reveal_apart_from_the_base(self):
        def rules(scalars, vectors):
            return {f["rule"] for f in um.audit_instance_values({"/Game/MI": {"scalars": scalars, "vectors": vectors}})}

        for made_of in um.WEAR_REVEALS:
            with self.subTest(made_of):
                scalars, vectors = um.wear_reveal(made_of)
                self.assertEqual(rules(scalars, vectors), set())
        plaster_s, plaster_v = um.wear_reveal("plaster")
        self.assertEqual(rules({**plaster_s, "RevealMetallic": 0.5}, plaster_v), {"metallic_not_binary"})
        wood_s, wood_v = um.wear_reveal("wood")
        self.assertEqual(rules({**wood_s, "RevealMetallic": 1.0}, wood_v), {"metal_too_dark", "metal_f0_low"})
        # bright in one channel, too dark on average for a metal's F0
        self.assertEqual(rules({"RevealMetallic": 1.0}, {"RevealColor": (0.9, 0.2, 0.1)}), {"metal_f0_low"})
        # masters built before the reveal parameters keep their metal check
        self.assertEqual(rules({}, {"BareMetalF0": (0.2, 0.2, 0.2)}), {"metal_f0_low"})


if __name__ == "__main__":
    unittest.main()
