"""Genre presets: placeholder stills, the tracing overlay, and a preset project built as a test build.

The browser side (tune.py and the full QA of a preset) is in test_qa.py, which needs Chromium.
"""

import hashlib
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402

PLACEHOLDERS = playable.SCRIPTS / "preset_placeholders.py"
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


if __name__ == "__main__":
    unittest.main()
