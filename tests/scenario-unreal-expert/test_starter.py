"""Exercise starter templates and update guards, with optional offline rendering."""

import copy
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


RUNNER = Path(__file__).resolve().parents[2] / "skills/game-engines/unreal/scenario-unreal-cartography/scripts/atlas"


class Starter(unittest.TestCase):
    def setUp(self):
        with patch.object(sys, "path", [str(RUNNER), *sys.path]), patch.dict(sys.modules):
            self.starter = runpy.run_path(str(RUNNER / "starter.py"))
        self.spec = json.loads((RUNNER / "starter.json").read_bytes())

    def test_summit_edit_stays_in_the_east(self):
        compose = self.starter["compose"]
        original = compose(self.spec)
        self.assertEqual(json.loads(original["atlas.json"])["languages"], ["en"])
        for region in ("terrace_coast", "back_country"):
            self.assertEqual(json.loads(original[region + "/places.json"])["towns"], {})
            title = json.loads(original[region + "/names.json"])["legend"]["cartouche"]["title"]
            self.assertEqual(set(title), {"en"})
        self.spec["back_country"]["summit_m"] = 88
        updated = compose(self.spec)
        changed = {key for key, data in original.items() if updated[key] != data}
        self.assertEqual(changed, {"back_country/shape.json", "back_country.md"})
        self.spec["back_country"]["summit_m"] = "88 meters"
        with self.assertRaisesRegex(ValueError, "summit_m"):
            compose(self.spec)

    def add_french(self):
        self.spec["title"]["fr"] = "La passe"
        self.spec["snow_label"]["fr"] = "Neige"
        self.spec["upland_label"]["fr"] = "Plateau"
        self.spec["terrace_coast"]["name"]["fr"] = "Rivage"
        self.spec["back_country"]["name"]["fr"] = "Corniche"

    def test_brief_controls_languages(self):
        compose = self.starter["compose"]
        english = compose(self.spec)
        del self.spec["languages"]
        self.assertEqual(compose(self.spec), english)
        self.spec["languages"] = ["fr", "en"]
        with self.assertRaisesRegex(ValueError, "title needs"):
            compose(self.spec)
        self.add_french()
        for languages in (["fr", "en"], ["fr"]):
            self.spec["languages"] = languages
            files = compose(self.spec)
            self.assertEqual(json.loads(files["atlas.json"])["languages"], languages)
            for key in ("sample", "terrace_coast", "back_country"):
                names = json.loads(files[key + "/names.json"])
                self.assertEqual(set(names["legend"]["cartouche"]["title"]), set(languages))
                for label in names["labels"]["list"]:
                    self.assertEqual(set(label["text"]), set(languages))

    @unittest.skipUnless(os.environ.get("TEST_ATLAS_RENDER") == "1", "requires atlas requirements and a full render")
    def test_starter_render_and_update(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        parent = Path(workspace.name)
        root = parent / "two regions"
        brief = parent / "brief.json"

        def run(update=True):
            args = [sys.executable, "-B", str(RUNNER / "starter.py"), str(root)]
            if update:
                brief.write_text(json.dumps(self.spec), encoding="utf-8")
                args.extend(["--brief", str(brief), "--update"])
            proc = subprocess.run(
                args, cwd=parent, env=dict(os.environ, PYTHONPATH="", PYTHONUTF8="1"),
                capture_output=True, encoding="utf-8", timeout=180,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            paths = [*root.glob("world/*.jpg"), *root.glob("layers/*/*")]
            return {p.relative_to(root).as_posix(): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
                    for p in paths}

        initial = run(update=False)
        names = ("sample", "terrace_coast", "back_country")
        self.assertEqual({p for p in initial if p.startswith("world/")}, {f"world/{name}_en.jpg" for name in names})
        for region in names[1:]:
            folder = root / "layers" / region
            meta = json.loads((folder / "manifest.json").read_bytes())
            self.assertEqual(meta["frame"]["cell_m"], 2)
            self.assertEqual(len(meta["layers"]), 13)
            for entry in meta["layers"].values():
                self.assertEqual(initial[f"layers/{region}/{entry['file']}"][0], entry["sha256"])
        self.assertEqual(initial, run())
        self.spec["back_country"]["summit_m"] = 88
        edited = run()
        for path, state in initial.items():
            if path.startswith("layers/terrace_coast/") or path == "world/terrace_coast_en.jpg":
                self.assertEqual(state, edited[path], path)
        for path in ("layers/back_country/height.png", "world/back_country_en.jpg", "world/sample_en.jpg"):
            self.assertNotEqual(initial[path][0], edited[path][0], path)
        self.add_french()
        self.spec["languages"].append("fr")
        bilingual = run()
        self.assertEqual(bilingual.keys() - edited.keys(), {f"world/{name}_fr.jpg" for name in names})
        self.assertEqual(edited, {name: bilingual[name] for name in edited})
        self.assertEqual(bilingual, run())
        self.spec["languages"] = ["en"]
        self.assertEqual(bilingual, run())
        for region in names[1:]:
            record = json.loads((root / "world" / region / "level.json").read_bytes())["made"]
            self.assertNotIn("picture_fr", record)
            self.assertNotIn("world_sample_fr", record)

    def test_failed_edit_can_retry_and_local_edits_are_protected(self):
        build = self.starter["build"]
        with tempfile.TemporaryDirectory() as tmp, patch.object(subprocess, "run") as run:
            root = Path(tmp) / "two regions"
            build(root, self.spec, update=False)
            tree = root / "world"
            saved = {p: p.read_bytes() for p in tree.rglob("*") if p.is_file()}
            variant = copy.deepcopy(self.spec)
            variant["back_country"]["summit_m"] = 88
            run.side_effect = subprocess.CalledProcessError(1, ["atlas.py", "change"])
            with self.assertRaises(subprocess.CalledProcessError):
                build(root, variant, update=True)
            self.assertTrue(all(p.read_bytes() == data for p, data in saved.items()))
            run.side_effect = None
            build(root, variant, update=True)
            shape = tree / "back_country/shape.json"
            self.assertNotEqual(shape.read_bytes(), saved[shape])
            shape.write_bytes(b"local edit")
            run.reset_mock()
            with self.assertRaisesRegex(ValueError, "local changes"):
                build(root, self.spec, update=True)
            run.assert_not_called()
            self.assertEqual(shape.read_bytes(), b"local edit")
