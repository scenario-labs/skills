"""What the dynamism_check.py test modules share: the script, a project folder to run it in, and two encoded clips."""

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import dynamism_fixtures as fx

SKILL = Path(__file__).resolve().parents[2] / "skills" / "scenario-kinetic-music-video"
SCRIPT = SKILL / "scripts" / "dynamism_check.py"
FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
NODE = bool(shutil.which("node"))


def load_module():
    spec = importlib.util.spec_from_file_location("dynamism_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


dc = load_module()


def run(cwd, *args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)


class Project:
    """A project folder: engine/data/audio.json, optional engine/timeline.js and analysis/targets.json."""

    def __init__(self, test, audio=None):
        self.tmp = tempfile.TemporaryDirectory()
        test.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        (self.dir / "engine" / "data").mkdir(parents=True)
        (self.dir / "engine" / "data" / "audio.json").write_text(audio or fx.audio_json())

    def write(self, rel, text):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return p

    def gate(self, video, *args):
        out = self.dir / f"g{len(list(self.dir.glob('g*.json')))}.json"
        r = run(self.dir, "gate", str(video), "--json", str(out), *args)
        return r, (json.loads(out.read_text()) if out.exists() else None)

    def measure(self, video, *args):
        out = self.dir / f"m{len(list(self.dir.glob('m*.json')))}.json"
        r = run(self.dir, "measure", str(video), "--json", str(out), *args)
        return r, (json.loads(out.read_text()) if out.exists() else None)


@unittest.skipUnless(FFMPEG, "needs ffmpeg and ffprobe")
class MeasureCase(unittest.TestCase):
    """The base of the tests that measure clips with known content."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.view = staticmethod(fx.viewer(fx.texture()))
        cls.five = cls.dir / "five.mp4"  # footage24 [0,3), frozen [3,4.2), moving60 [4.2,6), strobe [6,7), card [7,9)
        fx.encode(cls.five, fx.five_segments(cls.view))
        cls.two = cls.dir / "two.mp4"  # footage24 [0,3), card [3,5)
        fx.encode(cls.two, fx.five_segments(cls.view)[:180] + [cls.view(2600)] * 120)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def summary(self, name, frames, size=(fx.W, fx.H)):
        clip = self.dir / f"{name}.mp4"
        fx.encode(clip, frames, size=size)
        m = dc.measure(str(clip))
        return m, dc.summarize(m, 0, m["n"], 0, None)
