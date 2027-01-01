"""Every clip tool keeps a clip inside assets/video: a clip name is one folder name, never a path."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import kinetic_host_stubs

SCRIPTS = Path(__file__).resolve().parents[2] / "skills" / "scenario-kinetic-music-video" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import clip_paths  # noqa: E402

TOOLS = {
    "prep_video.py": lambda clip: ["in.mp4", clip],
    "beatwarp.py": lambda clip: [clip, "0"],
    "track.py": lambda clip: [clip],
    "fixmatte.py": lambda clip: [clip],
    "matte_keyed.py": lambda clip: [clip, "keyed.mp4", "--force"],
}


class ClipNames(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.env = kinetic_host_stubs.install(self.cwd / "_stubs")
        # A folder beside assets/video holding files named like frames and mattes.
        (self.cwd / "assets" / "video").mkdir(parents=True)
        self.outside = self.cwd / "assets" / "other"
        self.outside.mkdir()
        for name in ("f_00001.jpg", "m_00001.png"):
            (self.outside / name).write_bytes(b"keep")

    def assert_untouched(self):
        self.assertEqual(sorted(p.name for p in self.outside.iterdir()), ["f_00001.jpg", "m_00001.png"])
        self.assertEqual({p.read_bytes() for p in self.outside.iterdir()}, {b"keep"})
        self.assertEqual(list((self.cwd / "assets" / "video").iterdir()), [])

    def run_tool(self, script, *argv):
        return subprocess.run([sys.executable, str(SCRIPTS / script), *argv], cwd=self.cwd, capture_output=True,
                              text=True, env=self.env)

    def test_a_folder_name_is_kept(self):
        for clip in ("take", "lip_a", "v1.2", "dance b", "été"):
            with self.subTest(clip=clip):
                self.assertEqual(clip_paths.clip_dir(clip), f"assets/video/{clip}")

    def test_anything_else_is_refused(self):
        for clip in ("../other", "/abs", "a/b", "a\\b", "C:other", "..", ".", "", "*", "take?", "take[1]", "take\n"):
            with self.subTest(clip=clip), self.assertRaisesRegex(SystemExit, "clip name"):
                clip_paths.clip_dir(clip)

    def test_every_tool_refuses_a_path(self):
        for script, argv in TOOLS.items():
            with self.subTest(script=script):
                r = self.run_tool(script, *argv("../other"))
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("clip name", r.stderr)
                self.assert_untouched()

    def test_a_pattern_never_reaches_another_clip(self):
        clip = self.cwd / "assets" / "video" / "take"
        clip.mkdir()
        for name in ("f_00001.jpg", "m_00001.png"):
            (clip / name).write_bytes(b"keep")
        r = self.run_tool("fixmatte.py", "*")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("clip name", r.stderr)
        self.assertEqual({p.name: p.read_bytes() for p in clip.iterdir()},
                         {"f_00001.jpg": b"keep", "m_00001.png": b"keep"})

    @unittest.skipUnless(os.name == "posix" and shutil.which("bash") and shutil.which("ffprobe"),
                         "needs bash and ffprobe")
    def test_prep_clip_skips_a_path_and_goes_on(self):
        tools = self.cwd / "tools"
        shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
        python = self.cwd / ".venv" / "bin" / "python"
        python.parent.mkdir(parents=True)
        python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
        python.chmod(0o755)
        (tools / "matte").write_text('#!/bin/sh\necho "matte $1" >> matte.log\n', encoding="utf-8")
        (tools / "matte").chmod(0o755)
        (self.cwd / "assets" / "clips").mkdir()
        (self.cwd / "assets" / "other.mp4").write_bytes(b"")  # assets/clips/../other.mp4 exists
        r = subprocess.run(["bash", "tools/prep_clip.sh", "../other"], cwd=self.cwd, capture_output=True, text=True,
                           env=self.env)
        self.assertIn("clip name", r.stderr)
        self.assertIn("PREP_DONE", r.stdout)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.cwd / "matte.log").exists())
        self.assert_untouched()


if __name__ == "__main__":
    unittest.main()
