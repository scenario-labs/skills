"""Runs the Unreal toolkit's host-side process and file handling with no Unreal installed.

`ue_run._spawn` starts the editor in its own session and copies its output to a log from a
thread. A real child process stands in for the editor. POSIX only: `_spawn` stops the editor
through its process group.
"""

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
EXPERT = HERE.parents[1] / "skills" / "game-engines" / "unreal" / "scenario-unreal-expert" / "scripts"
sys.path.insert(0, str(EXPERT))

import ue_env  # noqa: E402
import ue_review  # noqa: E402
import ue_run  # noqa: E402
import ue_stat  # noqa: E402

# Prints its pid, then floods stdout well past a pipe buffer, then leaves a marker.
CHATTY = """
import sys, time
print("pid", __import__("os").getpid(), flush=True)
time.sleep(0.5)
for _ in range(1024):
    sys.stdout.write("x" * 1023 + "\\n")
sys.stdout.flush()
open(sys.argv[1], "w").close()
time.sleep(30)
"""


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


@unittest.skipUnless(os.name == "posix", "_spawn stops the editor through its POSIX process group")
class Spawn(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ue_spawn_test_"))
        self.log = self.tmp / "stdout.log"

    def spawn(self, script, *args, **kwargs):
        cmd = [sys.executable, "-c", script, *map(str, args)]
        return ue_run._spawn(cmd, str(self.log), **kwargs)

    def test_returns_exit_code_and_writes_the_log(self):
        code, seconds, timed_out = self.spawn("import sys; print('hello'); sys.exit(3)", timeout=30)
        self.assertEqual((code, timed_out), (3, False))
        self.assertGreaterEqual(seconds, 0)
        self.assertEqual(self.log.read_text(), "hello\n")

    def test_timeout_terminates_the_group(self):
        code, _, timed_out = self.spawn("import time; print('a', flush=True); time.sleep(60)", timeout=1)
        self.assertTrue(timed_out)
        self.assertNotEqual(code, 0)
        self.assertEqual(self.log.read_text(), "a\n")

    def test_until_file_ends_the_run_after_grace(self):
        marker = self.tmp / "done"
        script = "import sys, time; open(sys.argv[1], 'w').close(); print('b', flush=True); time.sleep(60)"
        code, _, timed_out = self.spawn(script, marker, timeout=30, until_file=str(marker), grace=0.5)
        self.assertFalse(timed_out)
        self.assertNotEqual(code, 0)
        self.assertEqual(self.log.read_text(), "b\n")

    def test_interrupted_wait_stops_the_editor_and_keeps_the_log(self):
        # A caller that survives Ctrl-C (a REPL, a long-lived agent session) must not be left
        # with an editor blocked on a full pipe nobody drains.
        marker = self.tmp / "flooded"
        errors = []
        state = {"calls": 0, "raised": False}
        real_sleep = time.sleep

        def interrupt_once_flooded(seconds):
            # Raise once, in the wait loop; _terminate_group's own sleeps must run.
            state["calls"] += 1
            if not state["raised"] and (marker.exists() or state["calls"] > 100):
                state["raised"] = True
                raise KeyboardInterrupt
            real_sleep(seconds)

        hook = threading.excepthook
        threading.excepthook = lambda a: errors.append(a.exc_type.__name__)
        self.addCleanup(setattr, threading, "excepthook", hook)
        with unittest.mock.patch.object(ue_run.time, "sleep", interrupt_once_flooded):
            with self.assertRaises(KeyboardInterrupt):
                self.spawn(CHATTY, marker, timeout=60)
        text = self.log.read_text()
        pid = int(text.split()[1])
        self.addCleanup(lambda: alive(pid) and os.kill(pid, 9))
        self.assertFalse(alive(pid), "the editor's process group was left running")
        self.assertEqual(errors, [], "the log pump died on a closed file")
        self.assertGreaterEqual(text.count("x" * 1023), 1024)


class NewProject(unittest.TestCase):
    ENGINE = {"version": {"major": 5, "minor": 9, "patch": 0, "string": "5.9.0"}}

    def test_a_blank_project_has_the_renderer_lines_of_the_dialog(self):
        with tempfile.TemporaryDirectory() as tmp:
            got = ue_env.new_project(tmp, "Demo", engine=self.ENGINE, ray_tracing=False)
            data = json.loads(Path(got["uproject"]).read_text(encoding="utf-8"))
            ini = Path(got["ini"]).read_text(encoding="utf-8")
            self.assertEqual(data["EngineAssociation"], "5.9")
            self.assertIn("r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange=True", ini)
            self.assertIn("r.Substrate.ProjectGBufferFormat=0", ini)
            self.assertNotIn("r.RayTracing", ini)
            with self.assertRaises(FileExistsError):
                ue_env.new_project(tmp, "Demo", engine=self.ENGINE)
            with self.assertRaises(ValueError):
                ue_env.new_project(tmp, "My Game", engine=self.ENGINE)


@unittest.skipUnless(hasattr(os, "killpg"), "process groups")
class StopFromAnotherProcess(unittest.TestCase):
    def handle(self, uproject="/p/Demo.uproject"):
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
        self.addCleanup(lambda: (proc.poll() is None and proc.kill(), proc.wait()))
        return proc, {"pid": proc.pid, "command": ["UnrealEditor", uproject]}

    def test_a_pid_that_still_has_the_project_open_is_stopped(self):
        proc, handle = self.handle()
        ps = "%d /E/UnrealEditor /p/Demo.uproject" % proc.pid
        with mock.patch.object(ue_run, "_ps_text", return_value=ps):
            self.assertTrue(ue_run.stop_editor(handle, timeout=10)["stopped"])
        self.assertIsNotNone(proc.poll())

    def test_a_pid_that_is_no_longer_that_editor_is_left_alone(self):
        proc, handle = self.handle()
        with mock.patch.object(ue_run, "_ps_text", return_value="%d /bin/sleep 60" % proc.pid):
            self.assertTrue(ue_run.stop_editor(handle)["already_exited"])
        self.assertIsNone(proc.poll())
        with mock.patch.object(ue_run, "_ps_text", return_value=None), self.assertRaises(RuntimeError):
            ue_run.stop_editor(handle)


@unittest.skipUnless(os.name == "posix", "symlinks")
class SameProject(unittest.TestCase):
    def test_another_path_to_the_same_project_counts_and_a_namesake_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            for folder in ("my game", "other"):
                Path(tmp, folder).mkdir()
                Path(tmp, folder, "Arena.uproject").write_text("{}")
            Path(tmp, "alias dir").symlink_to(Path(tmp, "my game"))
            target = str(Path(tmp, "my game", "Arena.uproject"))
            row = "7 /E/Epic Games/UnrealEditor %s/Arena.uproject -game"
            self.assertTrue(ue_run.parse_ps(row % Path(tmp, "alias dir"), target))
            self.assertFalse(ue_run.parse_ps(row % Path(tmp, "other"), target))
            self.assertTrue(ue_run.parse_ps("7 UnrealEditor Arena.uproject", target))


class StatFiles(unittest.TestCase):
    def test_a_missing_file_is_not_read_as_text(self):
        for name in ("no/such/Profile.csv", "missing.log"):
            with self.subTest(name), self.assertRaises(FileNotFoundError):
                ue_stat.parse_csv_profile(name)

    def test_text_is_still_accepted(self):
        self.assertEqual(ue_stat.parse_csv_profile("FrameTime\n16.6\n")["columns"], ["FrameTime"])
        self.assertEqual(len(ue_stat.parse_stat_unit("Frame: 26.31 ms")), 1)


class StillSampling(unittest.TestCase):
    def test_a_still_without_a_preset_replaces_tsr_with_temporal_samples(self):
        unreal = mock.MagicMock()
        found = {}

        def add(cls):
            return found.setdefault(cls, mock.MagicMock())

        job = unreal.new_object.return_value.allocate_new_job.return_value
        job.get_configuration.return_value.find_or_add_setting_by_class.side_effect = add
        unreal.CameraActor, unreal.LevelSequence, unreal.MovieGraphConfig = (
            type(n, (), {"get_path_name": lambda self: "/Game/LS"}) for n in ("Cam", "Seq", "Graph"))
        with tempfile.TemporaryDirectory() as out, mock.patch.dict(sys.modules, {"unreal": unreal}):
            ue_review.render_still(unreal.LevelSequence(), out)
            preset = dict(found)
            found.clear()
            ue_review.render_still(unreal.LevelSequence(), out, preset=object())
        aa = preset[unreal.MoviePipelineAntiAliasingSetting]
        values = dict(c.args for c in aa.set_editor_property.call_args_list)
        self.assertEqual(values["temporal_sample_count"], 32)
        self.assertIs(values["override_anti_aliasing"], True)
        self.assertIs(values["anti_aliasing_method"], unreal.AntiAliasingMethod.AAM_NONE)
        self.assertNotIn(unreal.MoviePipelineAntiAliasingSetting, found)     # a preset keeps its own


class CameraBookmarks(unittest.TestCase):
    def test_a_bookmark_keeps_its_lens(self):
        class CameraActor(mock.Mock):
            pass

        camera = CameraActor(tags=["AgentView"])
        camera.camera_component.get_editor_property.side_effect = {"field_of_view": 35.0}.__getitem__
        untagged = CameraActor(tags=[])
        unreal = mock.Mock(CameraActor=CameraActor)
        unreal.get_editor_subsystem.return_value.get_all_level_actors.return_value = [camera, untagged]
        with mock.patch.dict(sys.modules, unreal=unreal):
            self.assertEqual([v["fov"] for v in ue_review.camera_views_from_actors()], [35.0])


if __name__ == "__main__":
    unittest.main()
