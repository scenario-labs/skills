"""Runs the MCP client, the signature generator, the in-editor Python toolset, the preflight
checks and the bounding-thread verdict with no Unreal installed.

A local HTTP server stands in for Epic's MCP server, once with the 5.8 meta-tools and once with
the 5.9 ones. The reply shapes are the ones the two engines returned (5.8.3 and 5.9.0).
"""

import importlib.util
import json
import os
import socket
import sys
import tempfile
import threading
import time
import types
import unittest
import unittest.mock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).parent
EXPERT = HERE.parents[1] / "skills" / "game-engines" / "unreal" / "scenario-unreal-expert" / "scripts"
sys.path.insert(0, str(EXPERT))

import gen_toolset_map  # noqa: E402
import ue_audit  # noqa: E402
import ue_env  # noqa: E402
import ue_mcp  # noqa: E402
import ue_remote  # noqa: E402
import ue_review  # noqa: E402
import ue_stat  # noqa: E402

ACTORS = {
    "name": "EditorToolset.ActorToolset",
    "description": "Actors",
    "tools": [
        {
            "name": "EditorToolset.ActorToolset.SetLabel",
            "inputSchema": {
                "properties": {
                    "actor": {"title": "/Script/Engine.Actor", "type": "object", "properties": {"refPath": {"type": "string"}}},
                    "label": {"type": "string"},
                    "offset": {"title": "/Script/CoreUObject.Vector", "type": "object", "properties": {"x": {"type": "number"}}},
                    "tags": {"type": "array", "items": {"type": "string"}},
                    "mode": {"enum": ["A", "B"]},
                },
                "required": ["actor", "label"],
            },
            "outputSchema": {"properties": {"returnValue": {"type": "boolean"}}},
        }
    ],
}


class FakeEditor:
    """An MCP endpoint that behaves like the 5.8 or the 5.9 editor."""

    def __init__(self, version, slow_calls=0, sse=False, drop_session_once=False, python=True, slow_http=0):
        self.slow_http = slow_http
        self.version, self.slow_calls, self.sse = version, slow_calls, sse
        self.drop, self.python, self.calls, self.sessions = drop_session_once, python, [], 0
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                msg = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                outer.reply(self, msg)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = "http://127.0.0.1:%d/mcp" % self.server.server_port
        threading.Thread(target=self.server.serve_forever, args=(0.01,), daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def reply(self, http, msg):
        if "id" not in msg:
            http.send_response(202)
            http.send_header("Content-Length", "0")
            http.end_headers()
            return
        if msg["method"] == "initialize":
            self.sessions += 1
        elif self.drop:
            self.drop = False
            http.send_response(404)
            http.send_header("Content-Length", "0")
            http.end_headers()
            return
        elif self.slow_http:
            self.slow_http -= 1
            raw = json.dumps({"error": {"code": -32603, "data": {"reason": "slowTaskInProgress"}}}).encode("utf-8")
            http.send_response(400)
            http.send_header("Content-Length", str(len(raw)))
            http.end_headers()
            http.wfile.write(raw)
            return
        body = {"jsonrpc": "2.0", "id": msg["id"], "result": self.result(msg)}
        raw = json.dumps(body).encode("utf-8")
        if self.sse:
            note = json.dumps({"jsonrpc": "2.0", "method": "notifications/progress"}).encode("utf-8")
            raw = b"event: message\ndata: " + note + b"\n\nevent: message\ndata: " + raw + b"\n\n"
        http.send_response(200)
        http.send_header("Content-Type", "text/event-stream" if self.sse else "application/json")
        http.send_header("Mcp-Session-Id", "s%d" % self.sessions)
        http.send_header("Content-Length", str(len(raw)))
        http.end_headers()
        http.wfile.write(raw)

    def metas(self):
        new = ["call_tool", "describe_tools", "describe_toolsets", "list_toolsets"]
        return new if self.version == "5.9" else ["list_toolsets", "describe_toolset", "call_tool"]

    def result(self, msg):
        def text(value, error=False):
            value = value if isinstance(value, str) else json.dumps(value)
            return {"content": [{"type": "text", "text": value}], "isError": error}

        if msg["method"] == "initialize":
            return {"serverInfo": {"name": "unreal-mcp", "version": self.version}}
        if msg["method"] == "tools/list":
            return {"tools": [{"name": n} for n in self.metas()]}
        name, args = msg["params"]["name"], msg["params"]["arguments"]
        self.calls.append((name, args))
        if name not in self.metas():
            return text("Unknown tool %s" % name, True)
        if self.slow_calls:
            self.slow_calls -= 1
            return text("Not run: the Unreal Editor is running a slow task", True)
        if name == "list_toolsets":
            lines = ["- EditorToolset.ActorToolset: Actors", "- Plain.NoDescription"]
            if self.python:
                lines.append("- %s: Python" % (ue_mcp.ENGINE_PYTHON if self.version == "5.9" else ue_mcp.AGENT_PYTHON))
            return text("\n".join(lines))
        if name == "describe_toolsets":
            known = {n: ACTORS for n in args["toolset_names"] if n == ACTORS["name"]}
            errors = {n: "not found" for n in args["toolset_names"] if n not in known}
            return text({"toolsets": known, "errors": errors})
        if name == "describe_toolset":
            return text(ACTORS) if args["toolset_name"] == ACTORS["name"] else text("not found", True)
        return text({"returnValue": args})


class McpCase(unittest.TestCase):
    def editor(self, *args, **kwargs):
        fake = FakeEditor(*args, **kwargs)
        self.addCleanup(fake.close)
        return fake, ue_mcp.Mcp(fake.url, timeout=10)


class Client(McpCase):
    def test_the_first_request_connects(self):
        _, m = self.editor("5.9")
        self.assertEqual(m.toolsets()[0], ("EditorToolset.ActorToolset", "Actors"))
        self.assertIsNotNone(m.server_info)

    def test_lists_toolsets_with_and_without_a_description(self):
        _, m = self.editor("5.9")
        m.connect()
        self.assertEqual(m.toolsets()[:2], [("EditorToolset.ActorToolset", "Actors"), ("Plain.NoDescription", "")])

    def test_describe_uses_the_meta_tool_the_server_has(self):
        for version, meta in (("5.8", "describe_toolset"), ("5.9", "describe_toolsets")):
            with self.subTest(version):
                fake, m = self.editor(version)
                m.connect()
                self.assertEqual(m.describe(ACTORS["name"])["tools"], ACTORS["tools"])
                self.assertEqual(fake.calls[-1][0], meta)
                with self.assertRaisesRegex(ue_mcp.McpError, "not found"):
                    m.describe("Nope.Toolset")

    def test_describe_can_leave_schemas_out(self):
        fake, m = self.editor("5.9")
        m.connect()
        m.describe(ACTORS["name"], schemas=False)
        self.assertIs(fake.calls[-1][1]["include_schemas"], False)

    def test_python_picks_the_toolset_of_each_version(self):
        expected = {
            "5.8": (ue_mcp.AGENT_PYTHON, "run_python", {"code": "1"}),
            "5.9": (ue_mcp.ENGINE_PYTHON, "execute_python", {"script": {"content": "1", "language": "Python"}}),
        }
        for version, (toolset, tool, arguments) in expected.items():
            with self.subTest(version):
                _, m = self.editor(version)
                m.connect()
                sent = m.python("1").value
                self.assertEqual((sent["toolset_name"], sent["tool_name"], sent["arguments"]), (toolset, tool, arguments))

    def test_python_without_a_python_toolset_says_what_to_do(self):
        _, m = self.editor("5.8", python=False)
        m.connect()
        with self.assertRaisesRegex(ue_mcp.McpError, "install_python_toolset"):
            m.python("1")

    def test_reads_the_answer_out_of_an_event_stream(self):
        _, m = self.editor("5.9", sse=True)
        m.connect()
        self.assertTrue(m.call("A.B", "C", {"x": 1}).ok)

    def test_a_dropped_session_reconnects_and_repeats_the_call_once(self):
        fake, m = self.editor("5.9")
        m.connect()
        fake.drop = True
        self.assertTrue(m.call_top("list_toolsets").ok)
        self.assertEqual(fake.sessions, 2)
        # Another project's editor may own the port now, so a call that can edit is not replayed.
        fake.drop, ran = True, len(fake.calls)
        with self.assertRaisesRegex(ue_mcp.McpError, "was not run"):
            m.call("A.B", "C")
        self.assertEqual((fake.sessions, len(fake.calls)), (3, ran))
        self.assertTrue(m.call("A.B", "C").ok)

    def test_a_call_refused_by_a_slow_task_is_sent_again(self):
        fake, m = self.editor("5.9", slow_calls=2)
        with unittest.mock.patch.object(ue_mcp.time, "sleep"):
            self.assertEqual(m.call("T.S", "Go", {"a": 1}).value["arguments"], {"a": 1})
        self.assertEqual(len(fake.calls), 3)

    def test_a_request_refused_with_http_400_by_a_slow_task_is_sent_again(self):
        fake, m = self.editor("5.9", slow_http=2)
        with unittest.mock.patch.object(ue_mcp.time, "sleep"):
            self.assertTrue(m.describe("EditorToolset.ActorToolset")["tools"])
        self.assertEqual(fake.slow_http, 0)
        fake.slow_http = 1
        with self.assertRaisesRegex(ue_mcp.McpError, "slowTaskInProgress"):
            m.call("T.S", "Go", busy_wait=0)

    def test_a_slow_task_right_after_the_launch_does_not_break_the_first_script(self):
        # Seen on 5.9.0: wait_ready passed, then the list_toolsets inside python() was refused.
        fake, m = self.editor("5.9", slow_calls=1)
        with unittest.mock.patch.object(ue_mcp.time, "sleep"):
            self.assertTrue(m.python("1").ok)

    def test_a_slow_task_that_outlasts_the_wait_is_returned(self):
        fake, m = self.editor("5.9", slow_calls=10**6)
        self.assertIn("slow task", m.call("T.S", "Go", busy_wait=0).text)
        self.assertEqual(len(fake.calls), 1)

    def test_tool_errors_are_results_not_exceptions(self):
        _, m = self.editor("5.9")
        m.connect()
        res = m.call_top("describe_toolset", {})
        self.assertFalse(res.ok)
        self.assertIn("Unknown tool", res.text)


class WaitReady(McpCase):
    def test_waits_while_the_editor_refuses_calls(self):
        fake, m = self.editor("5.9", slow_calls=2)
        ue_mcp.wait_ready(m, timeout=10, every=0.01)
        self.assertEqual([c[0] for c in fake.calls], ["list_toolsets"] * 3)

    def test_times_out_with_the_reason(self):
        _, m = self.editor("5.9", slow_calls=10**6)
        with self.assertRaisesRegex(ue_mcp.McpError, "slow task"):
            ue_mcp.wait_ready(m, timeout=0.05, every=0.01)

    def test_a_server_that_never_answers_does_not_outlast_the_deadline(self):
        with socket.create_server(("127.0.0.1", 0)) as mute:
            m = ue_mcp.Mcp("http://127.0.0.1:%d/mcp" % mute.getsockname()[1], timeout=60)
            started = time.time()
            with self.assertRaisesRegex(ue_mcp.McpError, "not ready"):
                ue_mcp.wait_ready(m, timeout=0.2)
            self.assertLess(time.time() - started, 5)
            self.assertEqual(m.timeout, 60)

    def test_no_request_starts_after_the_deadline(self):
        _, m = self.editor("5.9")
        m.connect()
        m._deadline = time.time() - 0.01
        with unittest.mock.patch.object(ue_mcp.urllib.request, "urlopen") as sent:
            with self.assertRaisesRegex(ue_mcp.McpError, "no time left"):
                m.call_top("list_toolsets", busy_wait=0)
        sent.assert_not_called()

    def test_a_short_deadline_is_not_rounded_up(self):
        _, m = self.editor("5.9")
        limits = []

        def record(_req, timeout):
            limits.append(timeout)
            raise ue_mcp.urllib.error.URLError("down")

        with unittest.mock.patch.object(ue_mcp.urllib.request, "urlopen", side_effect=record):
            with self.assertRaises(ue_mcp.McpError):
                ue_mcp.wait_ready(m, timeout=0.05, every=0.01)
        self.assertLessEqual(max(limits), 0.05)

    def test_every_request_gets_only_the_time_left(self):
        _, m = self.editor("5.9")
        limits, real = [], ue_mcp.urllib.request.urlopen

        def slow(req, timeout):
            limits.append(timeout)
            time.sleep(0.1)
            return real(req, timeout=timeout)

        with unittest.mock.patch.object(ue_mcp.urllib.request, "urlopen", side_effect=slow):
            ue_mcp.wait_ready(m, timeout=5)
        self.assertGreaterEqual(len(limits), 3)            # initialize, initialized, list_toolsets
        self.assertTrue(all(b < a - 0.05 for a, b in zip(limits, limits[1:])), limits)
        self.assertIsNone(m._deadline)

    def test_stops_at_once_when_the_editor_exited(self):
        proc = types.SimpleNamespace(poll=lambda: 1, returncode=1)
        with self.assertRaisesRegex(ue_mcp.McpError, "exited with code 1.*editor.log"):
            ue_mcp.wait_ready(ue_mcp.Mcp("http://127.0.0.1:9/mcp"), handle={"process": proc, "log_path": "editor.log"})


class Catalog(McpCase):
    def test_snapshot_then_diff(self):
        _, old = self.editor("5.8")
        _, new = self.editor("5.9")
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp, "a"), Path(tmp, "b")
            for m, out in ((old, a), (new, b)):
                m.connect()
                index = ue_mcp.snapshot(m, str(out))
            self.assertEqual(index["toolsets"][ACTORS["name"]]["tool_names"], ["SetLabel"])
            self.assertIn("not found", index["toolsets"]["Plain.NoDescription"]["error"])
            changes = ue_mcp.diff(str(a), str(b))
            self.assertEqual((changes["added"], changes["removed"]), ([ue_mcp.ENGINE_PYTHON], [ue_mcp.AGENT_PYTHON]))
            self.assertNotIn(ACTORS["name"], changes["changed"])
            rendered = gen_toolset_map.render(str(b), ["ActorToolset"])
            self.assertIn("EditorToolset.ActorToolset", rendered)
            self.assertIn("`Plain.NoDescription` (not described: ", gen_toolset_map.render(str(b)))
            self.assertIn("Vector {x: float}", gen_toolset_map.struct_legend(str(b)))

    def test_signature(self):
        self.assertEqual(
            gen_toolset_map.signature(ACTORS["tools"][0]),
            "SetLabel(actor: Ref<Actor>, label: str, offset?: {Vector}, tags?: [str], mode?: enum(A|B)) -> bool",
        )


class Health(McpCase):
    def test_tool_search_is_recognized_on_both_versions(self):
        for version in ("5.8", "5.9"):
            with self.subTest(version):
                fake, _ = self.editor(version)
                self.assertTrue(ue_remote.McpHttp(fake.url).health()["tool_search"])


class AgentToolset(unittest.TestCase):
    """The module an editor imports, with `unreal` and `toolset_registry` replaced."""

    def setUp(self):
        registered = self.registered = []
        unreal = types.ModuleType("unreal")
        unreal.uclass = lambda: lambda cls: cls
        unreal.ToolsetDefinition = object
        unreal.ToolsetRegistry = types.SimpleNamespace(register_toolset_class=registered.append)
        registry = types.ModuleType("toolset_registry")
        registry.tool_call = lambda f: f
        with unittest.mock.patch.dict(sys.modules, {"unreal": unreal, "toolset_registry": registry}):
            spec = importlib.util.spec_from_file_location("agent_python_toolset", EXPERT / "agent_python_toolset.py")
            self.module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.module)
        self.run_python = self.module.AgentPythonToolset.run_python

    def test_returns_output_and_result_and_keeps_variables(self):
        self.assertEqual(self.run_python("x = 3\nprint('hi')\nresult = x * 2"), "hi\nresult=6")
        self.assertEqual(self.run_python("print(x)"), "3\n")

    def test_an_error_carries_the_output_and_the_traceback(self):
        with self.assertRaisesRegex(RuntimeError, r"(?s)before.*ZeroDivisionError"):
            self.run_python("print('before')\n1 / 0")

    def test_register(self):
        self.module.register()
        self.assertEqual(self.registered, [self.module.AgentPythonToolset])


class BoundBy(unittest.TestCase):
    def test_a_frozen_game_thread_is_reported_and_never_blamed(self):
        frames = [{"frame": 8.33, "game": 11.063, "gpu": 2.0 + i / 100} for i in range(20)]
        got = ue_stat.bound_by(frames)
        self.assertEqual((got["bound"], got["stale"]), (None, ["game"]))

    def test_a_measured_game_thread_still_bounds_the_frame(self):
        frames = [{"frame": 20.0 + i / 10, "game": 19.5 + i / 10, "gpu": 9.0 + i / 10} for i in range(20)]
        got = ue_stat.bound_by(frames)
        self.assertEqual(got["bound"], "game")
        self.assertNotIn("stale", got)

    def test_one_transcribed_frame_is_not_stale(self):
        self.assertEqual(ue_stat.bound_by({"frame": 26.3, "game": 14.2, "gpu": 26.0})["bound"], "gpu")


class RenderVerdict(unittest.TestCase):
    def test_a_queue_that_wrote_nothing_is_a_failure(self):
        out = ue_review._render_verdict(True, [])
        self.assertIs(out["success"], False)
        self.assertIn("wrote no file", out["error"])

    def test_a_written_frame_passes_and_a_failed_queue_does_not(self):
        self.assertIs(ue_review._render_verdict(True, ["/a.png"])["success"], True)
        self.assertIs(ue_review._render_verdict(False, ["/a.png"])["success"], False)


class AuditInstanceParent(unittest.TestCase):
    def codes(self, facts):
        return [i["code"] for i in ue_audit.evaluate({"class": "MaterialInstanceConstant", "path": "/Game/MI_A",
                                                      "name": "MI_A", **facts})]

    def test_an_instance_without_a_parent_is_an_error(self):
        self.assertIn("mi.no_parent", self.codes({"parent": None}))

    def test_a_parent_or_an_unread_parent_is_not(self):
        self.assertNotIn("mi.no_parent", self.codes({"parent": "/Game/M_A.M_A"}))
        self.assertNotIn("mi.no_parent", self.codes({}))


class ParseSse(unittest.TestCase):
    def test_an_event_may_span_data_lines(self):
        body = 'event: message\ndata: {"jsonrpc":"2.0",\ndata: "id":1}\n\n: ping\n\ndata: {"id":2}'
        self.assertEqual([e["id"] for e in ue_mcp.parse_sse(body)], [1, 2])


class SnapshotDiff(unittest.TestCase):
    def test_a_toolset_that_failed_is_not_reported_as_unchanged(self):
        def write(folder, toolsets):
            Path(folder).mkdir()
            Path(folder, "index.json").write_text(json.dumps({"toolsets": toolsets}))
            return folder
        with tempfile.TemporaryDirectory() as tmp:
            old = write(str(Path(tmp, "a")), {"T": {"error": "slow task"}, "U": {"sha": "1", "tool_names": ["x"]}})
            new = write(str(Path(tmp, "b")), {"T": {"error": "slow task"}, "U": {"sha": "2", "tool_names": ["y"]}})
            out = ue_mcp.diff(old, new)
        self.assertEqual(out["not_compared"], {"T": "slow task"})
        self.assertEqual(out["changed"], {"U": {"added": ["y"], "removed": ["x"]}})


class InstallToolset(unittest.TestCase):
    def test_a_project_file_of_the_same_name_is_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp, "Content", "Python", "agent_python_toolset.py")
            dst.parent.mkdir(parents=True)
            dst.write_text("theirs")
            with self.assertRaises(FileExistsError):
                ue_env.install_python_toolset(tmp)
            self.assertEqual(dst.read_text(), "theirs")
            ue_env.install_python_toolset(tmp, replace=True)
            self.assertNotEqual(dst.read_text(), "theirs")
            self.assertEqual([p.read_text() for p in dst.parent.glob("_backup/agent_python_toolset.*")], ["theirs"])
            ue_env.install_python_toolset(tmp)
            self.assertEqual((dst.parent / "init_unreal.py").read_text().count("register()"), 1)

    def test_an_interrupted_install_leaves_the_startup_script_whole(self):
        with tempfile.TemporaryDirectory() as tmp:
            init = Path(tmp, "Content", "Python", "init_unreal.py")
            init.parent.mkdir(parents=True)
            init.write_text("theirs()\n")
            real = os.replace

            def stop(src, dst):
                if str(dst) == str(init):
                    raise KeyboardInterrupt
                real(src, dst)

            with unittest.mock.patch.object(ue_env.os, "replace", stop), self.assertRaises(KeyboardInterrupt):
                ue_env.install_python_toolset(tmp)
            self.assertEqual(init.read_text(), "theirs()\n")
            ue_env.install_python_toolset(tmp)
            self.assertTrue(init.read_text().startswith("theirs()\n"))
            self.assertIn("register()", init.read_text())


class RenderFiles(unittest.TestCase):
    def test_an_older_frame_in_the_folder_is_not_a_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp, "old.png")
            old.write_bytes(b"x")
            before = ue_review._files_with_mtime(tmp)
            Path(tmp, "new.png").write_bytes(b"y")
            after = ue_review._files_with_mtime(tmp)
            self.assertEqual([p for p, t in after.items() if before.get(p) != t], [str(Path(tmp, "new.png"))])


class Redraw(unittest.TestCase):
    def test_draws_the_asked_frames_then_stops_and_leaves_the_marker(self):
        log = {"drawn": 0, "tick": None, "removed": None}
        level = types.SimpleNamespace(editor_invalidate_viewports=lambda: log.update(drawn=log["drawn"] + 1))
        fake = types.SimpleNamespace(
            LevelEditorSubsystem=object, log=lambda m: log.update(mark=m), get_editor_subsystem=lambda _c: level,
            register_slate_post_tick_callback=lambda fn: log.update(tick=fn) or "handle",
            unregister_slate_post_tick_callback=lambda h: log.update(removed=h))
        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.dict(sys.modules, {"unreal": fake}):
            done = Path(tmp, "new folder", "done")
            done.parent.mkdir()
            done.write_text("old")
            ue_review.redraw(3, str(done))
            self.assertFalse(done.exists())
            for _ in range(3):
                self.assertIsNone(log["removed"])
                log["tick"](0.01)
            self.assertEqual((log["removed"], log["drawn"], log["mark"]), ("handle", 4, "UE_REDRAWN"))
            self.assertTrue(done.exists())
            ue_review.redraw(1, str(Path(tmp, "missing", "done")))
            log["tick"](0.01)
            self.assertTrue(Path(tmp, "missing", "done").exists())


class Preflight(unittest.TestCase):
    def run_with(self, metal, xcode="Xcode 27.3\nBuild version 1"):
        answers = {"sw_vers": "27.3\n", "xcodebuild": xcode, "xcrun": metal}

        def run(cmd, **_):
            if cmd[0] == "sysctl":
                return "Apple M4 Pro\n" if "brand" in cmd[-1] else str(64 * 1024**3)
            return answers.get(cmd[0], "")

        return ue_env.preflight(run)

    def test_a_missing_metal_toolchain_is_an_error_with_the_command(self):
        info = self.run_with("error: cannot execute tool 'metal' due to missing Metal Toolchain; use: ...")
        self.assertIs(info["metal_toolchain"], False)
        self.assertTrue([x for x in info["lines"] if x.startswith("error") and "downloadComponent MetalToolchain" in x])

    def test_a_working_metal_toolchain_adds_no_line(self):
        info = self.run_with("Apple metal version 32023.928 (metalfe-32023.928.1)")
        self.assertIs(info["metal_toolchain"], True)
        self.assertFalse([x for x in info["lines"] if "Metal Toolchain" in x])

    def test_the_installed_engine_gives_the_xcode_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp, "Engine", "Config", "Apple")
            cfg.mkdir(parents=True)
            sdk = {"MinVersion": "15.2.0", "MainVersion": "26.1.1", "MaxVersion": "27.9.0"}
            cfg.joinpath("Apple_SDK.json").write_text("// comment\n" + json.dumps(sdk), encoding="utf-8")
            found = ue_env.engine_xcode_range(tmp)
        self.assertEqual(ue_env.xcode_status((27, 3), found), "supported")
        self.assertNotEqual(ue_env.xcode_status((28, 0), found), "supported")
        self.assertIsNone(ue_env.engine_xcode_range(str(HERE)))


if __name__ == "__main__":
    unittest.main()
