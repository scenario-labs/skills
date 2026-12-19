"""Enabled Mix sockets for the AO preview, without Blender.

ShaderNodeMix keeps a disabled socket of every data type under one name.
`inputs["A"]` is then ambiguous. `_rgba_mix_sockets` walks the collection and
returns the socket that is both named and enabled.
"""

import ast
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[2] / "skills" / "dcc" / "blender"
          / "scenario-blender-uv-baking" / "scripts" / "bx_uvbake.py")

# Disabled duplicates, then the RGBA sockets a preview actually uses.
INPUTS = (
    ("Factor", "Factor_Vector", False),
    ("A", "A_Float", False),
    ("B", "B_Float", False),
    ("A", "A_Vector", False),
    ("B", "B_Vector", False),
    ("A", "A_Rotation", False),
    ("B", "B_Rotation", False),
    ("Factor", "Factor_Float", True),
    ("A", "A_Color", True),
    ("B", "B_Color", True),
)
OUTPUTS = (
    ("Result", "Result_Float", False),
    ("Result", "Result_Vector", False),
    ("Result", "Result_Rotation", False),
    ("Result", "Result_Color", True),
)


def _rgba_mix_sockets():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT))
    found = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name == "_rgba_mix_sockets"]
    if len(found) != 1:
        raise AssertionError("_rgba_mix_sockets is not a single module-level function")
    module = ast.Module(body=found, type_ignores=[])
    ast.fix_missing_locations(module)
    namespace = {}
    exec(compile(module, str(SCRIPT), "exec"), namespace)
    return namespace["_rgba_mix_sockets"]


class Socket:
    def __init__(self, name, identifier, enabled):
        self.name = name
        self.identifier = identifier
        self.enabled = enabled


class SocketCollection:
    def __init__(self, sockets):
        self._sockets = tuple(sockets)

    def __iter__(self):
        return iter(self._sockets)


def mix_node(reverse=False):
    def build(rows):
        ordered = tuple(reversed(rows)) if reverse else rows
        sockets = [Socket(name, identifier, enabled) for name, identifier, enabled in ordered]
        return SocketCollection(sockets), {socket.identifier: socket for socket in sockets}

    inputs, in_ids = build(INPUTS)
    outputs, out_ids = build(OUTPUTS)
    node = type("Mix", (), {})()
    node.inputs = inputs
    node.outputs = outputs
    return node, {**in_ids, **out_ids}


HELPER = _rgba_mix_sockets()


class RgbaMixSockets(unittest.TestCase):
    def test_returns_enabled_rgba_sockets(self):
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                node, by_id = mix_node(reverse=reverse)
                factor, a, b, result = HELPER(node)
                self.assertIs(factor, by_id["Factor_Float"])
                self.assertIs(a, by_id["A_Color"])
                self.assertIs(b, by_id["B_Color"])
                self.assertIs(result, by_id["Result_Color"])

    def test_disabled_a_color_raises(self):
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                node, by_id = mix_node(reverse=reverse)
                by_id["A_Color"].enabled = False
                named_a = [socket for socket in node.inputs if socket.name == "A"]
                self.assertGreater(len(named_a), 1)
                self.assertTrue(all(not socket.enabled for socket in named_a))
                with self.assertRaises(KeyError) as caught:
                    HELPER(node)
                self.assertEqual(caught.exception.args, ("A",))


if __name__ == "__main__":
    unittest.main()
