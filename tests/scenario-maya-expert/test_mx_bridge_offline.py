"""The Maya bridge end to end, with no Maya installed.

The real server runs in a child Python whose main thread plays Maya's: it executes what
maya.utils defers, one call at a time. The `maya` package is a stand-in whose commandPort only
lists and closes ports, so the server cannot open one. The client is the real one.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "skills" / "dcc" / "maya" / "scenario-maya-expert" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import mx_bridge  # noqa: E402

HOST = """
import importlib, pathlib, queue, sys, threading, types
scripts, root, port = sys.argv[1], pathlib.Path(sys.argv[2]), int(sys.argv[3])
calls = queue.Queue()

command_ports = []

def command_port(q=False, listPorts=False, name=None, close=False):
    if q:
        return list(command_ports) or None
    if not close:
        raise RuntimeError("commandPort opened")
    command_ports.remove(name)

def in_main(fn, *args):
    box = queue.Queue()
    calls.put(lambda: box.put(fn(*args)))
    return box.get()

maya, api = types.ModuleType("maya"), types.ModuleType("maya.api")
cmds = types.ModuleType("maya.cmds")
cmds.about = lambda version=False, batch=False: "2027" if version else False
cmds.file = lambda q=True, sceneName=False, modified=False: "/abs/shot.ma" if sceneName else False
cmds.undoInfo = lambda **k: None
cmds.commandPort = command_port
utils = types.ModuleType("maya.utils")
utils.executeDeferred = calls.put
utils.executeInMainThreadWithResult = in_main
maya.cmds, maya.mel, maya.utils, maya.api = cmds, types.ModuleType("maya.mel"), utils, api
api.OpenMaya = types.ModuleType("maya.api.OpenMaya")
sys.modules.update({"maya": maya, "maya.cmds": cmds, "maya.mel": maya.mel, "maya.utils": utils,
                    "maya.api": api, "maya.api.OpenMaya": api.OpenMaya})
sys.path.insert(0, scripts)
import mx_bridge_server as server

def script_editor():
    # What a user types in the Script Editor, one line per stdin line, on the main thread.
    for line in sys.stdin:
        def typed(line=line):
            try:
                exec(line, globals())
            except Exception as exc:
                print("raised", exc, flush=True)
            print("done", flush=True)
        calls.put(typed)
    calls.put(sys.exit)

server.start(port=port, root=str(root))
threading.Thread(target=script_editor, daemon=True).start()
print("done", flush=True)
while True:
    calls.get()()
"""


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Bridge(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="mx_bridge_test_"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root, self.port = self.tmp / "exchange", free_port()
        (self.tmp / "host.py").write_text(HOST, encoding="utf-8")
        self.host = subprocess.Popen(
            [sys.executable, "-B", str(self.tmp / "host.py"), str(SCRIPTS), str(self.root), str(self.port)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.addCleanup(self.close_host)
        self.wait_done()
        self.bridge = mx_bridge.Bridge(port=self.port, root=str(self.root), timeout=15, start_timeout=5)
        self.token = self.root / f"token-{self.port}"

    def close_host(self):
        self.host.kill()
        self.host.wait(10)
        self.host.stdin.close()
        self.host.stdout.close()

    def wait_done(self):
        printed = ""
        for line in self.host.stdout:
            if line == "done\n":
                break
            printed += line
        else:
            self.fail("the stand-in Maya exited")
        return printed

    def script_editor(self, line):
        self.host.stdin.write(line + "\n")
        self.host.stdin.flush()
        return self.wait_done()

    def raw(self, line):
        with socket.create_connection(("127.0.0.1", self.port), timeout=10) as s:
            s.sendall(line.encode() + b"\n")
            return json.loads(s.makefile(encoding="utf-8").readline())

    def job(self, name="ran"):
        marker = self.tmp / name
        return self.bridge.write_job(f"open({str(marker)!r}, 'w').close()"), marker

    def test_round_trip(self):
        rec = self.bridge.ping()
        self.assertTrue(rec["ok"], rec)
        self.assertEqual(rec["result"]["maya"], "2027")
        rec = self.bridge.run("print('made')\nresult = {'n': 6 * 7}")
        self.assertEqual((rec["ok"], rec["result"], rec["stdout"]), (True, {"n": 42}, "made\n"))
        rec = self.bridge.run("result = 1", deferred=False)
        self.assertEqual((rec["ok"], rec["result"]), (True, 1))
        rec = self.bridge.run("1 / 0")
        self.assertFalse(rec["ok"])
        self.assertIn("ZeroDivisionError", rec["traceback"])

    def test_info(self):
        info = self.bridge.info()
        self.assertEqual((info["ok"], info["maya_version"], info["scene"]), (True, "2027", "/abs/shot.ma"))
        self.assertNotIn(self.token.read_text(), json.dumps(info))
        self.assertNotIn(self.token.read_text(), (self.root / "server.json").read_text())

    def test_a_request_without_the_token_runs_nothing(self):
        job, marker = self.job()
        for extra in ({}, {"token": ""}, {"token": "guess"}, {"token": "é"}, {"token": "\ud800"}, {"token": None}, {"token": 1}):
            for op in ("run", "info"):
                with self.subTest(op=op, **extra):
                    reply = self.raw(json.dumps({"op": op, "id": job, **extra}))
                    self.assertTrue(reply["refused"])
                    self.assertIn("token", reply["error"])
                    self.assertNotIn(str(self.root), json.dumps(reply))
        self.assertTrue(self.bridge.ping()["ok"])  # a full main-thread turn: a queued job would have run
        self.assertFalse(marker.exists())

    def test_the_port_takes_no_code(self):
        marker = self.tmp / "ran"
        code = f"open({str(marker)!r}, 'w').close()"
        self.assertFalse(self.raw(code)["ok"])
        token = self.token.read_text()
        for request in ({"op": code}, {"op": "run", "id": code}, {"op": "run", "id": "../x"}, {"code": code}, {}):
            with self.subTest(request=request):
                self.assertFalse(self.raw(json.dumps({"token": token, **request}))["ok"])
        self.assertTrue(self.bridge.ping()["ok"])
        self.assertFalse(marker.exists())

    @unittest.skipUnless(os.name == "posix", "POSIX file modes")
    def test_token_and_folder_are_private(self):
        self.assertEqual(self.token.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.root.stat().st_mode & 0o777, 0o700)

    def test_start_again_replaces_the_session(self):
        old = self.token.read_text()
        for line in (f"server.start(port={self.port}, root={str(self.root)!r})",
                     f"importlib.reload(server); server.start(port={self.port}, root={str(self.root)!r})"):
            with self.subTest(line=line):
                self.script_editor(line)
                self.assertNotEqual(self.token.read_text(), old)
                self.assertTrue(self.raw(json.dumps({"token": old, "op": "info"}))["refused"])
                self.assertTrue(self.bridge.ping()["ok"])
                old = self.token.read_text()

    def test_reload_over_the_version_before_the_token_closes_its_command_port(self):
        name = f"127.0.0.1:{self.port}"
        for call in ("stop()", f"start(port={self.port}, root={str(self.root)!r})"):
            with self.subTest(call=call):
                printed = self.script_editor(
                    f"server.stop(); command_ports.append({name!r}); "
                    f"server._STATE = dict(name={name!r}, root={str(self.root)!r}, ns=None, started=None, jobs=0); "
                    f"importlib.reload(server); server.{call}; print('left', command_ports)")
                self.assertNotIn("raised", printed)
                self.assertIn("left []", printed)
        self.assertTrue(self.bridge.ping()["ok"])

    def test_a_port_in_use_is_named(self):
        with socket.socket() as other:
            other.bind(("127.0.0.1", 0))
            other.listen()
            port = other.getsockname()[1]
            printed = self.script_editor(f"server.start(port={port}, root={str(self.root)!r})")
        self.assertIn(f"raised port {port} is in use", printed)
        self.assertFalse((self.root / f"token-{port}").exists())

    @unittest.skipUnless(os.name == "posix", "POSIX links and owners")
    def test_a_linked_exchange_folder_is_refused_on_both_sides(self):
        real, link = self.tmp / "real", self.tmp / "link"
        real.mkdir()
        link.symlink_to(real)
        for root in (str(link), str(link) + "/"):
            with self.subTest(root=root):
                self.assertIn("raised bridge dir", self.script_editor(f"server.start(port={free_port()}, root={root!r})"))
                rec = mx_bridge.Bridge(port=self.port, root=root).run("result = 1")
                self.assertFalse(rec["ok"])
                self.assertIn("bridge dir", rec["error"])
        self.assertEqual(list(real.iterdir()), [])

    def test_another_service_on_the_port_is_an_error_record(self):
        for reply in (b"HTTP/1.1 400 Bad Request\r\n", b"[]\n", b""):
            with self.subTest(reply=reply), socket.socket() as other:
                other.bind(("127.0.0.1", 0))
                other.listen()
                port = other.getsockname()[1]
                (self.root / f"token-{port}").write_text("stale")

                def answer():
                    conn, _ = other.accept()
                    with conn:
                        conn.recv(65536)
                        conn.sendall(reply)

                service = threading.Thread(target=answer)
                service.start()
                t0 = time.time()
                rec = mx_bridge.Bridge(port=port, root=str(self.root), start_timeout=5).run("result = 1")
                service.join(10)
                self.assertFalse(rec["ok"])
                self.assertIn("not the Maya bridge", rec["error"])
                self.assertLess(time.time() - t0, 3)

    def test_info_from_another_service_is_an_error_record(self):
        with unittest.mock.patch.object(mx_bridge.Bridge, "request", return_value=42):
            info = self.bridge.info()
        self.assertFalse(info["ok"])
        self.assertIn("not the Maya bridge", info["error"])

    def test_an_exchange_path_through_a_missing_folder_works(self):
        root = self.root.parent / "missing" / ".." / self.root.name
        self.assertEqual(mx_bridge.Bridge(port=self.port, root=str(root), timeout=15).run("result = 1")["result"], 1)

    def test_stop_closes_the_port_and_removes_the_token(self):
        self.script_editor("server.stop()")
        self.assertFalse(self.token.exists())
        rec = self.bridge.run("result = 1")
        self.assertFalse(rec["ok"])
        self.assertIn("cannot connect", rec["error"])

    def test_missing_or_wrong_token_is_explained(self):
        self.token.write_text("stale")
        t0 = time.time()
        self.assertIn("token", self.bridge.run("result = 1")["error"])
        self.token.unlink()
        self.assertIn("mx_bridge_server.start()", self.bridge.run("result = 1")["error"])
        self.assertLess(time.time() - t0, 4, "a refusal must not wait for the job to start")

    def test_a_busy_main_thread_does_not_block_the_port(self):
        job = self.bridge.write_job("import time; time.sleep(1.5); result = 'slept'")
        self.bridge.request("run", id=job)
        t0 = time.time()
        second = self.bridge.write_job("result = 2")
        self.assertEqual(self.bridge.request("run", id=second), f"queued:{second}")
        self.assertLess(time.time() - t0, 1)
        self.assertEqual(self.bridge.wait(job)["result"], "slept")
        self.assertEqual(self.bridge.wait(second)["result"], 2)


if __name__ == "__main__":
    unittest.main()
