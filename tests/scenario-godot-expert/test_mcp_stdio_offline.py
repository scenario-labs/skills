"""gd_pipeline.mcp_stdio and gd_live.mcp_probe hand an MCP server a minimal environment.

The server is a real child process: a small Python script that speaks enough of the protocol to
list one tool, and that writes its own environment to a file when the tool is called (the reply text
is cut at 4000 characters). No Godot is needed.
"""

import json
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

GODOT = Path(__file__).resolve().parents[2] / "skills" / "game-engines" / "godot"
sys.path[:0] = [
    str(GODOT / "scenario-godot-pipeline-automation" / "scripts"),
    str(GODOT / "scenario-godot-expert" / "scripts"),
]

import gd_live  # noqa: E402
import gd_pipeline  # noqa: E402

SERVER = """
import json, os, sys
for line in sys.stdin:
    msg = json.loads(line)
    if "id" not in msg:
        continue
    if msg["method"] == "initialize":
        result = {"serverInfo": {"name": "fake"}}
    elif msg["method"] == "tools/list":
        result = {"tools": [{"name": "environment"}]}
    else:
        with open(msg["params"]["arguments"]["path"], "w", encoding="utf-8") as fh:
            json.dump(dict(os.environ), fh)
        result = {"content": [{"type": "text", "text": "written"}]}
    print(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": result}), flush=True)
"""


class ServerEnvironment(unittest.TestCase):
    def server_env(self, parent, env=None):
        with tempfile.TemporaryDirectory() as tmp:
            script, dump = Path(tmp) / "server.py", Path(tmp) / "env.json"
            script.write_text(SERVER, encoding="utf-8")
            with unittest.mock.patch.dict(os.environ, parent):
                out = gd_pipeline.mcp_stdio([sys.executable, str(script)], [("environment", {"path": str(dump)})],
                                            env=env, timeout=30)
            self.assertTrue(out["ok"], out)
            return json.loads(dump.read_text(encoding="utf-8"))

    def test_other_variables_of_the_caller_stay_out(self):
        got = self.server_env({"GD_TEST_API_KEY": "parent-only"})
        self.assertNotIn("GD_TEST_API_KEY", sorted(got))  # names only: a failure must not print values

    def test_variables_the_caller_names_arrive(self):
        got = self.server_env({"GD_TEST_API_KEY": "parent-only"}, env={"GODOT_PATH": "/opt/godot"})
        self.assertEqual(got["GODOT_PATH"], "/opt/godot")
        self.assertNotIn("GD_TEST_API_KEY", sorted(got))  # names only: a failure must not print values

    def test_what_a_program_needs_to_start_arrives(self):
        got = self.server_env({"XDG_DATA_HOME": "/data"})
        self.assertIn("PATH", sorted(got))
        self.assertEqual(got["XDG_DATA_HOME"], "/data")

    def test_a_named_variable_replaces_the_inherited_one(self):
        got = self.server_env({"XDG_DATA_HOME": "/data"}, env={"XDG_DATA_HOME": "/other"})
        self.assertEqual(got["XDG_DATA_HOME"], "/other")


class ProbeEnvironment(unittest.TestCase):
    def test_other_variables_of_the_caller_stay_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            script, dump = Path(tmp) / "server.py", Path(tmp) / "env.json"
            script.write_text(SERVER, encoding="utf-8")
            config = {"command": sys.executable, "args": [str(script)], "env": {"GODOT_PATH": "/opt/godot"}}
            with unittest.mock.patch.dict(os.environ, {"GD_TEST_API_KEY": "parent-only"}), \
                    unittest.mock.patch.object(gd_live, "mcp_config",
                                               return_value={"mcpServers": {"godot-fake": config}}):
                out = gd_live.mcp_probe("fake", timeout=30, call=("environment", {"path": str(dump)}),
                                        env={"UV_OFFLINE": "1"})
            self.assertTrue(out["ok"], out)
            got = json.loads(dump.read_text(encoding="utf-8"))
        self.assertEqual((got["GODOT_PATH"], got["UV_OFFLINE"]), ("/opt/godot", "1"))
        self.assertIn("PATH", sorted(got))
        self.assertNotIn("GD_TEST_API_KEY", sorted(got))


if __name__ == "__main__":
    unittest.main()
