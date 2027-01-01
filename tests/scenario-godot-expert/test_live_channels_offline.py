"""gd_live and gd_pipeline without Godot: channels() answers, and no script starts an MCP server.

The family once launched community Godot MCP servers, third-party code run as the user. They were
removed (skills/game-engines/godot/README.md says why), and this keeps them out.
"""

import re
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

FAMILY = Path(__file__).resolve().parents[2] / "skills" / "game-engines" / "godot"
sys.path.insert(0, str(FAMILY / "scenario-godot-expert" / "scripts"))

import gd_env  # noqa: E402
import gd_live  # noqa: E402

LAUNCHES = re.compile(r"godot[-_]mcp|godot-editor-mcp|mcpServers|\.mcp\.json|def \w*mcp\w*\(")


class Channels(unittest.TestCase):
    def test_reports_a_project_without_godot(self):
        with tempfile.TemporaryDirectory() as project:
            (Path(project) / "addons" / "gut").mkdir(parents=True)
            with unittest.mock.patch.object(gd_env, "find_godot", side_effect=FileNotFoundError("none")):
                info = gd_live.channels(project)
        self.assertEqual(info["godot_error"], "none")
        self.assertTrue(info["gut_installed"])
        self.assertFalse(info["agentkit_installed"])
        self.assertEqual(info["gui_on_project"], [])


class NoMcpServer(unittest.TestCase):
    def test_no_script_configures_or_starts_one(self):
        scripts = sorted(FAMILY.glob("scenario-*/scripts/**/*.py"))
        self.assertTrue(scripts)
        for script in scripts:
            with self.subTest(script=script.name):
                self.assertIsNone(LAUNCHES.search(script.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
