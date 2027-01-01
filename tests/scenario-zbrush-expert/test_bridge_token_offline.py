"""The bridge runs code only for a client that sends the session token.

The real server file loads in a child Python, as ZBrush loads it, with a stand-in `zbrush` module.
Server and client share a temporary home folder, where the server leaves its token.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "skills" / "dcc" / "zbrush" / "scenario-zbrush-expert" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import zb_bridge  # noqa: E402
import zb_launch  # noqa: E402

ZBRUSH = """
class commands:
    add_subpalette = add_button = staticmethod(lambda *a, **k: None)
    update = staticmethod(lambda redraw_ui=False: None)
    zbrush_info = staticmethod(lambda what: 2026.2)
"""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@unittest.skipUnless(os.name == "posix", "ZBrush support is macOS only; the token file relies on POSIX modes")
class Token(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="zb_token_test_"))
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        (self.home / "Library" / "Logs").mkdir(parents=True)
        (self.home / "stub" / "zbrush").mkdir(parents=True)
        (self.home / "stub" / "zbrush" / "__init__.py").write_text(ZBRUSH, encoding="utf-8")
        home = unittest.mock.patch.dict(os.environ, {"HOME": str(self.home)})
        home.start()
        self.addCleanup(home.stop)
        self.port = free_port()
        self.marker = self.home / "ran"

    def start_server(self):
        env = {**os.environ, "PYTHONPATH": str(self.home / "stub"), "ZB_BRIDGE_PORT": str(self.port),
               "ZB_BRIDGE_AUTOSERVE": "1"}
        server = subprocess.Popen([sys.executable, "-B", str(SCRIPTS / "zb_plugins" / "zb_bridge_server.py")], env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(server.wait, 10)
        self.addCleanup(server.kill)
        end = time.time() + 15
        while not zb_launch.port_open(self.port):
            self.assertIsNone(server.poll(), "the server exited")
            self.assertLess(time.time(), end, "the server never listened")
            time.sleep(0.02)
        return server

    def raw(self, **request):
        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as s:
            s.sendall((json.dumps(request) + "\n").encode())
            return json.loads(s.makefile().readline())

    def touch(self):
        return f"open({str(self.marker)!r}, 'w').close()"

    def test_client_with_the_token_runs_code(self):
        self.start_server()
        for mode in ("main", "thread"):
            with self.subTest(mode=mode):
                self.assertEqual(zb_bridge.send("result = 6 * 7", mode, self.port, 10)["result"], "42")
        self.assertEqual(zb_launch.ping(self.port)["version"], 2026.2)

    def test_code_without_the_token_never_runs(self):
        self.start_server()
        for extra in ({}, {"token": ""}, {"token": "guess"}, {"token": "é"}, {"token": "\ud800"}, {"token": None}, {"token": 1}):
            for mode in ("main", "thread"):
                with self.subTest(mode=mode, **extra):
                    reply = self.raw(code=self.touch(), mode=mode, timeout=5, **extra)
                    self.assertTrue(reply["refused"])
                    self.assertIn("token", reply["error"])
                    self.assertFalse(self.marker.exists())
        self.assertEqual(zb_bridge.send("result = 1", "main", self.port, 10)["result"], "1")  # still serving

    def test_token_is_private_and_changes_each_session(self):
        first = self.start_server()
        path = Path(zb_bridge.token_path(self.port))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(path.parent.stat().st_mode & 0o777, 0o700)
        token = path.read_text()
        self.assertGreaterEqual(len(token), 32)
        self.assertNotIn(token, (self.home / "Library" / "Logs" / "zb_bridge.log").read_text())
        first.kill()
        first.wait(10)
        self.start_server()
        self.assertNotEqual(path.read_text(), token)
        self.assertFalse(self.raw(code=self.touch(), mode="main", token=token)["ok"])
        self.assertFalse(self.marker.exists())

    def test_a_second_server_leaves_the_live_token(self):
        self.start_server()
        env = {**os.environ, "PYTHONPATH": str(self.home / "stub"), "ZB_BRIDGE_PORT": str(self.port)}
        code = f"import runpy, time; runpy.run_path({str(SCRIPTS / 'zb_plugins' / 'zb_bridge_server.py')!r}); time.sleep(0.5)"
        subprocess.run([sys.executable, "-B", "-c", code], env=env, stderr=subprocess.DEVNULL, timeout=20)
        self.assertEqual(zb_bridge.send("result = 1", "main", self.port, 10)["result"], "1")

    def test_a_server_that_cannot_write_its_token_stays_closed_and_logs_why(self):
        (self.home / ".zb_bridge").write_text("a file where the folder goes")
        env = {**os.environ, "PYTHONPATH": str(self.home / "stub"), "ZB_BRIDGE_PORT": str(self.port)}
        code = f"import runpy, time; runpy.run_path({str(SCRIPTS / 'zb_plugins' / 'zb_bridge_server.py')!r}); time.sleep(0.5)"
        subprocess.run([sys.executable, "-B", "-c", code], env=env, stderr=subprocess.DEVNULL, timeout=20)
        log = (self.home / "Library" / "Logs" / "zb_bridge.log").read_text()
        self.assertIn("server stopped", log)
        self.assertIn("FileExistsError", log)
        self.assertNotIn("listening", log)

    def test_missing_or_wrong_token_is_explained(self):
        self.start_server()
        path = Path(zb_bridge.token_path(self.port))
        path.write_text("stale")
        with self.assertRaisesRegex(zb_launch.ZBError, "token"):
            zb_launch.send("result = 1", port=self.port, timeout=5)
        path.unlink()
        with self.assertRaisesRegex(zb_launch.ZBError, "restart ZBrush"):
            zb_launch.send("result = 1", port=self.port, timeout=5)

    def test_no_server_still_reads_as_not_answering(self):
        with unittest.mock.patch.object(zb_launch, "diagnose", return_value={}):
            with self.assertRaisesRegex(zb_launch.ZBError, "bridge not answering"):
                zb_launch.send("result = 1", port=self.port, timeout=5)


if __name__ == "__main__":
    unittest.main()
