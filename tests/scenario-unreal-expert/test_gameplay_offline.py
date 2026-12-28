"""Runs the asset-editing logic of ue_gameplay with system Python, without Unreal.

fixed_magnitude_values is pure. create_gameplay_effect, set_state_tree_parameters,
blueprint_components and ai_setup_facts run against small stand-ins for the unreal module
that record what was saved.
"""

import json
import pathlib
import sys
import types
import unittest
import unittest.mock as mock

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "skills" / "game-engines" / "unreal" / "scenario-unreal-gameplay" / "scripts"))

import ue_gameplay as G  # noqa: E402


def modifiers(scalable):
    return json.dumps(
        {
            "Modifiers": [
                {
                    "attribute": {"attributeName": "Damage"},
                    "modifierOp": "AddBase",
                    "evaluationChannelSettings": {"channel": 0},
                    "modifierMagnitude": {
                        "magnitudeCalculationType": "SetByCaller",
                        "scalableFloatMagnitude": scalable,
                        "setByCallerMagnitude": {"dataTag": {"tagName": "Data.Damage"}},
                    },
                }
            ]
        }
    )


class FixedMagnitude(unittest.TestCase):
    def fixed(self, scalable, value=25):
        mod = json.loads(G.fixed_magnitude_values(modifiers(scalable), value))["Modifiers"][0]
        return mod, mod["modifierMagnitude"]["scalableFloatMagnitude"]

    def test_curve_and_registry_are_cleared(self):
        _, scalable = self.fixed(
            {"value": 1, "curve": {"curveTable": "/Game/CT.CT", "rowName": "Two"}, "registryType": "Damage"}
        )
        self.assertEqual(
            scalable, {"value": 25.0, "curve": {"curveTable": None, "rowName": "None"}, "registryType": "None"}
        )

    def test_absent_fields_are_not_added(self):
        mod, scalable = self.fixed({"value": 1})
        self.assertEqual(scalable, {"value": 25.0})
        self.assertEqual(mod["attribute"], {"attributeName": "Damage"})
        self.assertEqual(mod["modifierOp"], "AddBase")
        self.assertNotIn("evaluationChannelSettings", mod)
        self.assertNotIn("setByCallerMagnitude", mod["modifierMagnitude"])


class PendingGameplayEffect(unittest.TestCase):
    def create(self, **kwargs):
        cdo = mock.MagicMock()
        cdo.get_editor_property.side_effect = lambda name: [] if name == "ge_components" else mock.MagicMock()
        unreal = mock.MagicMock()
        unreal.get_default_object.return_value = cdo
        unreal.new_object.return_value.get_path_name.return_value = "/Game/GE.Default__GE_C:Tags_0"
        unreal.EditorAssetLibrary.save_loaded_asset.return_value = True
        with mock.patch.object(G, "_u", return_value=unreal), mock.patch.object(G, "create_blueprint"):
            return G.create_gameplay_effect("/Game", "GE", "HAS_DURATION", 1.5, **kwargs), unreal

    def test_saved_while_tags_are_pending(self):
        rep, unreal = self.create(granted_tags=["Cooldown.Dash"])
        self.assertEqual(len(rep["object_tools"]), 1)
        self.assertTrue(rep["saved"])
        self.assertFalse(rep["compiled"])
        unreal.EditorAssetLibrary.save_loaded_asset.assert_called_once()
        unreal.BlueprintEditorLibrary.compile_blueprint.assert_not_called()

    def test_compiled_and_saved_without_tags(self):
        rep, unreal = self.create()
        self.assertEqual(rep["object_tools"], [])
        self.assertTrue(rep["compiled"] and rep["saved"])
        unreal.BlueprintEditorLibrary.compile_blueprint.assert_called_once()


class Reference:
    def __init__(self, tree, values=(), marked=()):
        self.tree, self.values, self.marked = tree, dict(values), set(marked)

    def copy(self):
        return Reference(self.tree, self.values, self.marked)

    def get_editor_property(self, name):
        assert name == "state_tree"
        return self.tree

    def set_editor_property(self, name, value):
        assert name == "state_tree"
        self.tree = value


class Subsystem:
    KNOWN = ("AttackRange",)

    def sync_state_tree_reference_parameters(self, ref):
        return Reference(ref.tree, ref.values, ref.marked)

    def set_state_tree_reference_parameter_value(self, ref, key, value):
        if key not in self.KNOWN:
            return ref
        return Reference(ref.tree, {**ref.values, key: value}, ref.marked | {key})

    def get_state_tree_reference_parameter_value(self, ref, key):
        return ref.values.get(key, "")

    def get_state_tree_reference_overridden_parameter_names(self, ref):
        return sorted(ref.marked)


class Component:
    def __init__(self, ref):
        self.ref = ref

    def get_path_name(self):
        return "/Game/BP_C.BP_C:Tree_GEN_VARIABLE"

    def get_editor_property(self, name):
        assert name == "state_tree_ref"
        return self.ref

    def set_editor_property(self, name, value):
        assert name == "state_tree_ref"
        self.ref = value


def asset(path):
    return types.SimpleNamespace(get_path_name=lambda: path)


class StateTreeParameters(unittest.TestCase):
    def tune(self, params, subsystem=True, components=("Tree",), **kwargs):
        assets = {"/Game/ST_New": asset("/Game/ST_New.ST_New"), "/Game/BP": asset("/Game/BP.BP")}
        unreal = types.SimpleNamespace(
            EditorAssetLibrary=types.SimpleNamespace(load_asset=assets.get),
            get_editor_subsystem=lambda cls: Subsystem(),
        )
        if subsystem:
            unreal.StateTreeEditingSubsystem = object
        self.components = {n: Component(Reference(asset("/Game/ST_Old.ST_Old"))) for n in components}
        self.component = next(iter(self.components.values()), None)
        with mock.patch.object(G, "_u", return_value=unreal), mock.patch.object(
            G, "blueprint_components", return_value=self.components
        ), mock.patch.object(G, "compile_and_save", return_value={"compiled": True, "saved": True}) as self.save:
            return G.set_state_tree_parameters("/Game/BP", params, **kwargs)

    def test_report_names_the_tree_already_bound(self):
        rep = self.tune({"AttackRange": 180.0})
        self.assertEqual(rep["tree"], "/Game/ST_Old.ST_Old")
        self.assertEqual(rep["values"], {"AttackRange": "180.0"})
        self.assertEqual(rep["overridden"], ["AttackRange"])

    def test_tree_is_bound_before_the_parameters(self):
        rep = self.tune({"AttackRange": 180.0}, tree="/Game/ST_New")
        self.assertEqual(rep["tree"], "/Game/ST_New.ST_New")
        self.assertEqual(self.component.ref.tree.get_path_name(), "/Game/ST_New.ST_New")
        self.assertTrue(rep["saved"])

    def test_unknown_parameter_saves_nothing(self):
        rep = self.tune({"AttackRange": 180.0, "Typo": 1}, tree="/Game/ST_New")
        self.assertIn("Typo", rep["error"])
        self.assertEqual(self.component.ref.tree.get_path_name(), "/Game/ST_Old.ST_Old")
        self.assertEqual(self.component.ref.marked, set())
        self.save.assert_not_called()

    def test_missing_tree_saves_nothing(self):
        rep = self.tune({}, tree="/Game/Nope")
        self.assertIn("/Game/Nope", rep["error"])
        self.save.assert_not_called()

    def test_older_engine_is_told_to_bind_the_tree(self):
        rep = self.tune({"AttackRange": 180.0}, subsystem=False, tree="/Game/ST_New")
        self.assertIn("stateTree to /Game/ST_New", rep["next"])
        self.save.assert_not_called()

    def test_the_named_component_is_tuned(self):
        for name in ("CombatTree", "combat_tree"):   # as in the Blueprint, or as Python spells a C++ property
            with self.subTest(name=name):
                rep = self.tune({"AttackRange": 180.0}, components=("AmbientTree", "CombatTree"), component_prop=name)
                self.assertEqual(rep["component"], "CombatTree")
                self.assertEqual(self.components["CombatTree"].ref.marked, {"AttackRange"})
                self.assertEqual(self.components["AmbientTree"].ref.marked, set())

    def test_an_unknown_or_missing_choice_saves_nothing(self):
        for name in ("Typo", None):
            with self.subTest(name=name):
                rep = self.tune({"AttackRange": 180.0}, components=("AmbientTree", "CombatTree"), component_prop=name)
                self.assertIn("AmbientTree, CombatTree", rep["error"])
                self.save.assert_not_called()

    def test_no_state_tree_component(self):
        self.assertIn("needs_gui", self.tune({"AttackRange": 180.0}, components=()))


class BlueprintComponents(unittest.TestCase):
    """A child Blueprint with an inherited, an own, a C++ and an unusable component."""

    def components(self):
        child, parent = object(), object()
        blueprint = types.SimpleNamespace(get_outermost=lambda: child)
        make = lambda package: types.SimpleNamespace(get_outermost=lambda: package)  # noqa: E731
        self.override, self.own, self.native = make(child), make(child), make(child)
        rows = {   # name: (get_object, get_object_for_blueprint)
            "Inherited": (make(parent), self.override),
            "Own": (self.own, self.own),
            "Native": (self.native, None),       # a C++ component without an editable property
            "Broken": (make(parent), None),
        }
        library = types.SimpleNamespace(
            get_data=lambda handle: handle, get_variable_name=lambda data: data,
            get_object=lambda data: rows[data][0],
            get_object_for_blueprint=lambda data, bp: rows[data][1] if bp is blueprint else None)
        unreal = types.SimpleNamespace(
            Actor=type("Actor", (), {}), SubobjectDataSubsystem=object,
            SubobjectDataBlueprintFunctionLibrary=library,
            EditorAssetLibrary=types.SimpleNamespace(load_asset=lambda path: blueprint),
            get_engine_subsystem=lambda cls: types.SimpleNamespace(
                k2_gather_subobject_data_for_blueprint=lambda bp: list(rows)))
        with mock.patch.object(G, "_u", return_value=unreal):
            return G.blueprint_components("/Game/BP_Child")

    def test_inherited_components_resolve_in_the_child(self):
        found = self.components()
        self.assertIs(found["Inherited"], self.override)
        self.assertIs(found["Own"], self.own)
        self.assertIs(found["Native"], self.native)

    def test_a_parent_template_is_never_returned(self):
        self.assertNotIn("Broken", self.components())


class SetupFacts(unittest.TestCase):
    def test_the_named_tree_component_is_read(self):
        controller = types.SimpleNamespace(get_path_name=lambda: "/Game/BP_AI.BP_AI_C")
        pawn = {"ai_controller_class": controller, "auto_possess_ai": "PLACED"}
        found = {n: Component(Reference(asset("/Game/%s" % n))) for n in ("AmbientTree", "CombatTree")}
        unreal = mock.MagicMock()
        unreal.NavMeshBoundsVolume = object
        unreal.get_default_object.side_effect = [
            types.SimpleNamespace(get_editor_property=pawn.__getitem__),
            types.SimpleNamespace(get_editor_property={}.__getitem__)]
        with mock.patch.object(G, "_u", return_value=unreal), mock.patch.object(
            G, "blueprint_components", return_value=found):
            facts = G.ai_setup_facts("/Game/BP_Enemy", "CombatTree")
        self.assertEqual(facts["controller_state_tree"], "/Game/CombatTree")


if __name__ == "__main__":
    unittest.main()
