"""Genre presets: placeholder stills, the tracing overlay, and a preset project built as a test build.

The browser side (tune.py and the full QA of a preset) is in test_qa.py, which needs Chromium.
"""

import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402

PLACEHOLDERS = playable.SCRIPTS / "preset_placeholders.py"
TUNE = playable.SCRIPTS / "tune.py"
OVERLAY = playable.SCRIPTS / "preset_overlay.py"
GENRES = sorted(p.name for p in playable.PRESETS.iterdir() if p.is_dir())


def sha1(path):
    return hashlib.sha1(Path(path).read_bytes()).hexdigest()


class PresetFilesTests(unittest.TestCase):
    def test_every_preset_ships_the_files_its_start_copies(self):
        self.assertTrue(GENRES)
        for genre in GENRES:
            folder = playable.PRESETS / genre
            for rel in ("PRESET.md", "slots.md", "config.example.json", "qa_bot.py", "assets/manifest.json",
                        "src/game.js", "src/parts.js", "src/index.src.html"):
                self.assertTrue((folder / rel).is_file(), f"{genre}/{rel}")

    def test_every_config_is_json_with_a_tune_block_and_asset_tokens(self):
        for genre in GENRES:
            folder = playable.PRESETS / genre
            for path in [folder / "config.example.json", *sorted((folder / "variants").glob("*.json"))]:
                cfg = json.loads(path.read_text(encoding="utf-8"))
                self.assertTrue(cfg["tune"]["knobs"], path.name)
                for token in cfg["images"].values():
                    self.assertRegex(token, r"^\{\{[\w.-]+\}\}$", path.name)

    def test_every_bot_has_a_good_and_a_careless_player(self):
        for genre in GENRES:
            spec = importlib.util.spec_from_file_location(f"bot_{genre}", playable.PRESETS / genre / "qa_bot.py")
            bot = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(bot)
            self.assertTrue(callable(bot.active) and callable(bot.fail), genre)


@unittest.skipUnless(playable.HAS_FFMPEG, "ffmpeg is required")
class PresetProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.base = playable.new_preset_project(cls.tmp, "sort", "base")
        cls.manifest = json.loads((cls.base / "assets" / "manifest.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def copy(self, name):
        project = Path(self.tmp) / name / "demo"
        shutil.copytree(self.base, project)
        return project

    def test_every_placeholder_slot_gets_a_file_and_a_recorded_hash(self):
        marks = json.loads((self.base / "assets" / "raw" / ".placeholders.json").read_text(encoding="utf-8"))
        slots = [e for e in self.manifest["images"] + self.manifest["audio"] if e.get("placeholder")]
        self.assertTrue(slots)
        for entry in slots:
            self.assertTrue((self.base / entry["src"]).is_file(), entry["src"])
            self.assertEqual(marks[entry["src"]], sha1(self.base / entry["src"]), entry["src"])

    def test_the_font_comes_with_its_license(self):
        font = self.base / self.manifest["fonts"][0]["src"]
        self.assertTrue(font.is_file())
        self.assertTrue(font.with_name(font.stem + "-OFL.txt").is_file())

    def test_a_second_run_never_overwrites_a_file_that_is_there(self):
        p = self.copy("rerun")
        real = p / next(e["src"] for e in self.manifest["images"] if e.get("placeholder"))
        real.write_bytes(b"the real asset")
        out = playable.run(PLACEHOLDERS, p, "--font", playable.FONT).stdout
        self.assertEqual(real.read_bytes(), b"the real asset")
        self.assertIn("0 placeholders written", out)

    def marks(self, p):
        return json.loads((p / "assets" / "raw" / ".placeholders.json").read_text(encoding="utf-8"))

    def test_an_existing_font_license_is_kept(self):
        p = self.copy("license")
        font = p / self.manifest["fonts"][0]["src"]
        lic = font.with_name(font.stem + "-OFL.txt")
        font.unlink()
        lic.write_text("the project's own license", encoding="utf-8")
        out = playable.run(PLACEHOLDERS, p, "--font", playable.FONT).stdout
        self.assertTrue(font.is_file())
        self.assertEqual(lic.read_text(encoding="utf-8"), "the project's own license")
        self.assertIn("kept the existing", out)

    def test_a_real_asset_put_in_just_before_a_run_is_never_recorded(self):
        p = self.copy("fresh-real")
        src = next(e["src"] for e in self.manifest["images"] if e.get("placeholder"))
        before = self.marks(p)[src]
        (p / src).write_bytes(b"the real asset")
        playable.run(PLACEHOLDERS, p, "--font", playable.FONT)
        self.assertEqual(self.marks(p)[src], before)

    @unittest.skipIf(os.name == "nt", "a stand-in ffmpeg script needs a POSIX shell")
    def test_placeholders_written_before_a_failure_are_still_recorded(self):
        p = self.copy("failed")
        image = next(e["src"] for e in self.manifest["images"] if e.get("placeholder"))
        audio = next(e["src"] for e in self.manifest["audio"] if e.get("placeholder"))
        (p / image).unlink()
        (p / audio).unlink()
        marks = self.marks(p)
        del marks[image]
        (p / "assets" / "raw" / ".placeholders.json").write_text(json.dumps(marks), encoding="utf-8")
        bin_dir = Path(self.tmp) / "failing-bin"
        bin_dir.mkdir(exist_ok=True)
        (bin_dir / "ffmpeg").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        (bin_dir / "ffmpeg").chmod(0o755)
        env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ.get("PATH", ""))
        out = subprocess.run([sys.executable, str(PLACEHOLDERS), str(p), "--font", str(playable.FONT)],
                             capture_output=True, text=True, encoding="utf-8", env=env)
        self.assertNotEqual(out.returncode, 0)
        self.assertEqual(self.marks(p)[image], sha1(p / image))

    def test_a_delivery_build_refuses_unchanged_placeholders(self):
        p = self.copy("refused")
        out = playable.run(playable.SCRIPTS / "build.py", p, "--networks", "meta", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("still the placeholder", out.stdout)
        self.assertFalse((p / "dist" / "meta" / "index.html").exists())

    def test_a_test_build_inlines_the_config_with_its_asset_tokens(self):
        p = self.copy("draft")
        playable.build(p, "--networks", "web")
        html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        cfg = json.loads(re.search(r"window\.PRESET_CONFIG = (\{.*?\});\n", html).group(1))
        self.assertEqual(cfg["rules"]["onto"], "same")
        self.assertTrue(cfg["images"]["bg"].startswith("data:image/webp;base64,"))
        self.assertNotIn("{{", html)

    def test_the_overlay_draws_the_plate_small_and_leaves_the_config_alone(self):
        p = self.copy("overlay")
        before = sha1(p / "config.json")
        out = playable.run(OVERLAY, p).stdout
        self.assertEqual(playable.image_size(p / "qa" / "overlay.jpg"), (540, 960))
        self.assertIn("plate:", out)
        playable.run(OVERLAY, p, "--width", "270", "--out", "qa/small.jpg")
        self.assertEqual(playable.image_size(p / "qa" / "small.jpg"), (270, 480))
        self.assertEqual(sha1(p / "config.json"), before)

    def test_the_overlay_marks_paths_and_pads_from_the_config(self):
        p = self.copy("paths")
        plain = p / "qa" / "plain.jpg"
        playable.run(OVERLAY, p, "--out", "qa/plain.jpg")
        cfg = json.loads((p / "config.json").read_text(encoding="utf-8"))
        cfg["paths"] = [{"id": "a", "points": [[100, 100], [600, 1100]]}]
        cfg["pads"] = [{"x": 360, "y": 640}]
        (p / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        playable.run(OVERLAY, p, "--out", "qa/traced.jpg")
        self.assertNotEqual(sha1(p / "qa" / "traced.jpg"), sha1(plain))


def load_tune():
    spec = importlib.util.spec_from_file_location("tune_under_test", TUNE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class FakePage:
    def __init__(self, log, name):
        self.log, self.name = log, name

    def on(self, *a):
        pass

    def add_init_script(self, script):
        self.log.append((self.name, "init", script))

    def goto(self, url):
        self.log.append((self.name, "goto"))

    def wait_for_function(self, *a, **k):
        pass

    def evaluate(self, expr):
        self.log.append((self.name, "evaluate", expr))
        if expr.startswith("window.__QA"):
            return None
        return [{}, [{"name": "result", "t": 1.0, "data": {"result": "win", "margin": 0.5}}], 1.0]

    def wait_for_timeout(self, ms):
        pass


class FakeBrowser:
    def __init__(self):
        self.log, self.n = [], 0

    def new_context(self, **k):
        self.n += 1
        page = FakePage(self.log, self.n)
        return type("Ctx", (), {"new_page": lambda _s: page, "close": lambda _s: None})()


class TuneTests(unittest.TestCase):
    """tune.py's own logic, without a browser: the knob diagnostics, the paused start, UTF-8 text."""

    @classmethod
    def setUpClass(cls):
        cls.tune = load_tune()

    def test_a_reversed_knob_is_diagnosed_by_its_distance_to_each_end(self):
        knob = {"path": "difficulty.spare", "lo": 24, "hi": 4, "target": [0.4, 0.7]}
        self.assertEqual(self.tune.limit_note(knob, 13.5, False), "difficulty.spare outside [0.4, 0.7]")
        self.assertIn("hard end hi = 4", self.tune.limit_note(knob, 4.2, False))
        self.assertIn("easy end lo = 24", self.tune.limit_note(knob, 23.8, False))
        self.assertIsNone(self.tune.limit_note(knob, 4, True))

    def test_an_ordered_knob_is_diagnosed_the_same_way(self):
        knob = {"path": "difficulty.good", "lo": 0.6, "hi": 1.8, "target": [0.04, 0.3]}
        self.assertIn("hard end hi = 1.8", self.tune.limit_note(knob, 1.79, False))
        self.assertIn("easy end lo = 0.6", self.tune.limit_note(knob, 0.61, False))
        self.assertEqual(self.tune.limit_note(knob, 1.2, False), "difficulty.good outside [0.04, 0.3]")

    def test_a_knob_the_config_omits_starts_between_its_ends(self):
        knob = {"path": "difficulty.spare", "lo": 24, "hi": 4, "target": [0.4, 0.7]}
        self.assertEqual(self.tune.start_value({"difficulty": {}}, knob), 14)
        self.assertEqual(self.tune.start_value({}, knob), 14)
        self.assertEqual(self.tune.start_value({"difficulty": {"spare": 9}}, knob), 9)
        self.assertEqual(self.tune.start_value({"difficulty": {"spare": 0}}, knob), 0)

    def test_every_game_loads_paused_and_starts_once_all_are_ready(self):
        browser = FakeBrowser()
        bot = type("Bot", (), {"active": staticmethod(lambda s, t: None), "fail": staticmethod(lambda s, t: None)})
        jobs = [{"bot": "active", "values": {}}, {"bot": "fail", "values": {}}]
        outs = self.tune.play(browser, jobs, "file:///x.html", 8, bot)
        self.assertEqual([o["result"] for o in outs], ["win", "win"])
        log = browser.log
        inits = [e for e in log if e[1] == "init"]
        self.assertTrue(all("pause: true" in e[2] for e in inits), inits)
        resumes = [i for i, e in enumerate(log) if e[1] == "evaluate" and e[2] == "window.__QA.pause = false"]
        last_goto = max(i for i, e in enumerate(log) if e[1] == "goto")
        first_poll = min(i for i, e in enumerate(log) if e[1] == "evaluate" and e[2].startswith("[window.__qa()"))
        self.assertEqual(len(resumes), 2)
        self.assertTrue(last_goto < min(resumes) and max(resumes) < first_poll, log)

    def tuned_cell(self, argv, cell_link=False, built_cell=False, base_edit=None):
        """Run tune.main() on a small project with a fake browser whose bots always land in their bands."""
        import contextlib
        import io
        import types
        from unittest import mock

        base = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, base)
        cfg = {"difficulty": {"spare": 3}, "tune": {"knobs": [
            {"path": "difficulty.spare", "bot": "active", "lo": 24, "hi": 4, "target": [0.0, 1.0]},
            {"path": "difficulty.careless", "bot": "fail", "lo": 0.6, "hi": 2.5, "target": [-1.0, 0.0]}]}}
        (base / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        (base / "variants.json").write_text(json.dumps({"variants": [
            {"name": "short", "preset": {"difficulty": {"spare": 6}}}]}), encoding="utf-8")
        (base / "qa_bot.py").write_text("def active(s, t):\n    pass\n\n\ndef fail(s, t):\n    pass\n",
                                        encoding="utf-8")
        root = base
        if built_cell:  # what variants.py leaves: the cell's own folder, mirroring the project
            cell = base / "variants" / f"{base.name}-short"
            cell.mkdir(parents=True)
            for f in ("config.json", "variants.json", "qa_bot.py"):
                shutil.copy(base / f, cell / f)
        if base_edit:  # the base project changed after variants.py copied it into the cell
            (base / "variants.json").write_text(json.dumps({"variants": [
                {"name": "short", "preset": {"difficulty": {"spare": 8}}}]}), encoding="utf-8")
        if cell_link:
            root = base / "variants" / "demo-short"
            root.mkdir(parents=True)
            try:
                os.symlink(base / "config.json", root / "config.json")
            except OSError:
                self.skipTest("this system refuses symlinks")
            (root / "qa_bot.py").write_text((base / "qa_bot.py").read_text(encoding="utf-8"), encoding="utf-8")
        before = (base / "config.json").read_bytes()
        builds = []

        def fake_play(browser, jobs, page_url, speed, bot):
            return [{"result": "win", "margin": 0.5} if j["bot"] == "active" else {"result": "close", "margin": -0.5}
                    for j in jobs]

        @contextlib.contextmanager
        def fake_pw():
            yield object()

        fake = types.ModuleType("playwright.sync_api")
        fake.sync_playwright = fake_pw
        out = io.StringIO()
        with mock.patch.dict(sys.modules, {"playwright": types.ModuleType("playwright"), "playwright.sync_api": fake}), \
                mock.patch.object(self.tune, "play", fake_play), \
                mock.patch.object(self.tune, "chromium", lambda pw: mock.Mock()), \
                mock.patch.object(self.tune.subprocess, "run", lambda cmd, **k: builds.append(cmd)), \
                mock.patch.object(sys, "argv", ["tune.py", str(root), *argv]), \
                contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as end:
            self.tune.main()
        return base, root, before, builds, out.getvalue(), end.exception.code

    def test_a_cell_is_tuned_from_its_own_overrides_and_never_edits_the_base_config(self):
        base, _, before, builds, out, code = self.tuned_cell(["--variant", "short"], built_cell=True)
        self.assertEqual(code, 0, out)
        cell = base / "variants" / f"{base.name}-short"
        self.assertEqual((base / "config.json").read_bytes(), before)
        self.assertEqual((cell / "config.json").read_bytes(), before)
        # built and played in the cell's own folder: its prepared skin art, its own dist/web, no other cell's page
        self.assertEqual([(Path(c[2]).resolve(), c[-2:]) for c in builds], [(cell.resolve(), ["--variant", "short"])])
        report = json.loads((cell / "qa" / "tune_short.json").read_text(encoding="utf-8"))
        self.assertEqual(report["log"][0]["value"], 6)  # the cell's spare, not the base's 3
        self.assertIn('"preset"', out)
        self.assertIn("variants.json", out)

    def test_variant_tuning_refuses_a_cell_copied_from_an_older_project(self):
        _, _, _, builds, out, code = self.tuned_cell(["--variant", "short"], built_cell=True, base_edit=True)
        self.assertNotEqual(code, 0)
        self.assertEqual(builds, [])
        self.assertIn("variants.json", str(code))
        self.assertIn("variants.py", str(code))

    def test_variant_tuning_needs_the_cell_variants_py_built(self):
        _, _, _, builds, out, code = self.tuned_cell(["--variant", "short"])
        self.assertNotEqual(code, 0)
        self.assertEqual(builds, [])
        self.assertIn("variants.py", out + str(code))

    def test_tuning_inside_a_cell_refuses_to_write_through_its_linked_config(self):
        base, _, before, builds, out, code = self.tuned_cell([], cell_link=True)
        self.assertNotEqual(code, 0)
        self.assertEqual(builds, [])
        self.assertEqual((base / "config.json").read_bytes(), before)
        self.assertIn("--variant", out + str(code))

    @unittest.skipIf(sys.version_info < (3, 10), "EncodingWarning needs Python 3.10")
    def test_the_config_is_read_as_utf8(self):
        p = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, p)
        (p / "config.json").write_text(json.dumps({"text": {"hook": "café ☕"}}, ensure_ascii=False), encoding="utf-8")
        out = subprocess.run([sys.executable, "-X", "warn_default_encoding", "-W", "error::EncodingWarning",
                              str(TUNE), str(p)], capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(out.returncode, 0)
        self.assertNotIn("EncodingWarning", out.stderr)
        self.assertIn("config.json has no tune.knobs", out.stderr)


if __name__ == "__main__":
    unittest.main()
