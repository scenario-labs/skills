"""The installed sample is independent of the source tree. No editor or network access required."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[2] / "skills/game-engines/unreal/scenario-unreal-cartography"
RUNNER = SKILL / "scripts/atlas"
ATLAS = "Tools/world/atlas.py"


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


class Cartography(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.parent = Path(workspace.name)
        self.root = self.parent / "fresh atlas"

    def run_tool(self, *args, cwd=None, status=0):
        proc = subprocess.run(
            [sys.executable, "-B", *args],
            cwd=cwd or self.parent,
            env=dict(os.environ, PYTHONPATH="", PYTHONUTF8="1"),
            capture_output=True, encoding="utf-8", timeout=120,
        )
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def test_create_and_preserve_inputs(self):
        self.run_tool(RUNNER / "init.py", self.root)
        world = self.root / "world"
        self.assertEqual(list(world.rglob("*.jpg")), [])
        self.assertFalse((self.root / "layers").exists())
        self.assertFalse((self.root / "kept").exists())
        self.assertEqual(digest(self.root / "requirements.txt"), digest(RUNNER / "requirements.txt"))
        atlas = json.loads((world / "atlas.json").read_bytes())
        self.assertEqual(atlas["languages"], ["en"])
        self.assertEqual(set(atlas["sheets"]), {"terrace_coast", "back_country"})
        for name in atlas["sheets"].values():
            self.assertTrue((world / name).is_file())
        coast = world / "terrace_coast"
        for name, expected in json.loads((coast / "frozen.json").read_bytes())["files"].items():
            data = (coast / name).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(data).hexdigest(), expected)
        for script in (RUNNER / "Tools").rglob("*.py"):
            self.assertEqual(digest(script), digest(self.root / script.relative_to(RUNNER)))
        help_text = self.run_tool(ATLAS, "--help", cwd=self.root)
        self.assertIn("export", help_text)
        self.assertNotIn("--wall-site", help_text)
        self.assertNotIn(",game,", help_text)
        local_file = world / "back_country/names.json"
        local_file.write_bytes(b"edited")
        self.assertIn("never overwrite", self.run_tool(RUNNER / "init.py", self.root, status=2))
        self.assertEqual(local_file.read_bytes(), b"edited")

    def test_empty_workspace_has_no_sample_world(self):
        self.run_tool(RUNNER / "init.py", "--empty", self.root)
        self.assertTrue((self.root / ATLAS).is_file())
        self.assertFalse((self.root / "world").exists())

    def test_project_languages_and_captions(self):
        words = runpy.run_path(str(RUNNER / "Tools/world/region_words.py"))
        languages = words["project_languages"]
        self.assertEqual(languages({}), ["en"])
        self.assertEqual(languages({"languages": ["fr"]}), ["fr"])
        for invalid in ([], "en", ["fr", "fr"], ["xx"], [None]):
            with self.assertRaises(ValueError):
                languages({"languages": invalid})
        for lang in words["LANGUAGES"]:
            self.assertEqual(words["suffix"](lang), "_" + lang)
        words["require_caption"]({"en": "Upper"}, languages({}), "entrance")
        with self.assertRaisesRegex(ValueError, "entrance caption in fr"):
            words["require_caption"]({"en": "Upper"}, ["en", "fr"], "entrance")
        words["require_caption"]({"fr": "Grotte"}, ["fr"], "cave")
        names = {"labels": {"list": [{"text": "Sea"}]}}
        self.assertEqual(words["in_language"](names, "en", "sample"), names)

    @unittest.skipUnless(os.environ.get("TEST_ATLAS_RENDER") == "1", "requires atlas requirements and a full render")
    def test_render_and_reuse(self):
        self.run_tool(RUNNER / "init.py", self.root)

        def atlas(*cmd, status=0):
            return self.run_tool(ATLAS, "--maps", "world", "--kept", "kept", *cmd, cwd=self.root, status=status)

        def layers():
            hashes = {}
            for region in ("terrace_coast", "back_country"):
                atlas("export", "--map", region, "--cell", "4", "--to", "layers")
                folder = self.root / "layers" / region
                manifest = folder / "manifest.json"
                items = json.loads(manifest.read_bytes())["layers"]
                self.assertEqual(len(items), 13)
                for item in items.values():
                    self.assertEqual(digest(folder / item["file"]), item["sha256"])
                hashes[region] = digest(manifest)
            return hashes

        world = self.root / "world"
        project = world / "atlas.json"
        config = json.loads(project.read_bytes())
        del config["languages"]
        project.write_text(json.dumps(config), encoding="utf-8")
        self.assertIn("configured in atlas.json", atlas("draw", "--lang", "fr", status=2))
        self.assertIn("0 faults of the frozen regions", atlas("check"))
        atlas("change", "--sheet")
        atlas("stale")
        maps = ("sample", "terrace_coast", "back_country")
        english = {p.name: digest(p) for p in world.glob("*.jpg")}
        self.assertEqual(set(english), {f"{name}_en.jpg" for name in maps})
        config["languages"] = ["en", "fr"]
        project.write_text(json.dumps(config), encoding="utf-8")
        self.assertIn("picture_fr", atlas("stale", status=1))
        atlas("draw")
        self.assertTrue((world / "sample_fr.jpg").is_file())
        atlas("change", "--cached-pictures")
        initial = {p.name: digest(p) for p in world.glob("*.jpg")}
        self.assertEqual(set(initial), set(english) | {f"{name}_fr.jpg" for name in maps})
        for name, old in english.items():
            self.assertEqual(initial[name], old)
            self.assertNotEqual(old, initial[name.replace("_en.jpg", "_fr.jpg")])
        exports = layers()
        names = world / "back_country/names.json"
        original = names.read_bytes()
        self.assertEqual(original.count(b"Shelf Town"), 1)
        names.write_bytes(original.replace(b"Shelf Town", b"Shelf Market"))
        atlas("stale", status=1)
        atlas("change", "--map", "back_country", "--sheet")
        self.assertEqual(layers(), exports)
        self.assertNotEqual(initial["back_country_en.jpg"], digest(world / "back_country_en.jpg"))
        for name in set(initial) - {"back_country_en.jpg"}:
            self.assertEqual(initial[name], digest(world / name))
        names.write_bytes(original)
        atlas("change", "--map", "back_country", "--sheet")
        self.assertIn("all maps current", atlas("change"))
        self.assertEqual(initial, {p.name: digest(p) for p in world.glob("*.jpg")})
        self.assertIn("0 faults of the frozen regions", atlas("check"))

