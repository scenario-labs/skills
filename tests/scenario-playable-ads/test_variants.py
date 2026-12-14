"""variants.py: each cell of variants.json is built in its own mirror of the project, which stays untouched."""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402

VARIANTS = playable.SCRIPTS / "variants.py"


def tree_hash(folder):
    """One hash over every file under a folder: its relative path and its bytes."""
    h = hashlib.sha256()
    for p in sorted(Path(folder).rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(folder)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def stamp(html_path):
    html = Path(html_path).read_text(encoding="utf-8")
    return json.loads(re.search(r"window\.PA_BUILD=(\{.*?\});", html).group(1))


def add_skin(project, name, raw=None, **skin):
    """skins/<name>/skin.json, and raw/<file> painted one flat color for each (file, color) in raw."""
    folder = project / "skins" / name
    folder.mkdir(parents=True)
    (folder / "skin.json").write_text(json.dumps(skin), encoding="utf-8")
    for file, color in (raw or {}).items():
        (folder / "raw").mkdir(exist_ok=True)
        with Image.open(project / "assets" / "raw" / file) as base:
            Image.new("RGB", base.size, color).save(folder / "raw" / file)


@unittest.skipUnless(playable.HAS_FFMPEG, "ffmpeg is required")
class VariantBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.project = playable.new_project(cls.tmp)
        add_skin(cls.project, "night", raw={"plate.png": (20, 10, 60)}, label="Night",
                 cfg={"clearColor": "#140a3c"})
        add_skin(cls.project, "tint", cfg={"clearColor": "#224466"})
        (cls.project / "variants.json").write_text(json.dumps({"variants": [
            {"name": "control", "note": "the base game"},
            {"name": "night_en", "skin": "night", "cfg": {"ctaLabel": "PLAY TONIGHT"}},
            {"name": "tint_en", "skin": "tint"},
        ]}), encoding="utf-8")
        cls.before = tree_hash(cls.project / "assets")
        cls.built = playable.run(VARIANTS, cls.project, "--networks", "meta", "--no-qa", "--draft")
        cls.cells = cls.project / "variants"
        cls.summary = {r["variant"]: r for r in json.loads((cls.cells / "summary.json").read_text())}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def cell(self, name):
        return self.cells / f"demo-{name}"

    def test_every_cell_builds_and_is_listed(self):
        self.assertEqual(sorted(self.summary), ["control", "night_en", "tint_en"])
        for name, row in self.summary.items():
            self.assertTrue(row["build_ok"], row)
            self.assertTrue((self.cell(name) / "dist" / "web" / "index.html").is_file(), name)
        self.assertIn("| night_en | night | ok | skipped |", (self.cells / "summary.md").read_text())

    def test_the_summary_lists_every_network_files_build_id(self):
        meta = stamp(self.cell("night_en") / "dist" / "meta" / "index.html")["id"]
        self.assertEqual(self.summary["night_en"]["stamps"]["meta"], meta)
        self.assertTrue(meta.endswith("-night_en-meta"), meta)
        self.assertIn(f"| {meta} |", (self.cells / "summary.md").read_text())

    def test_the_stamp_names_the_cell_and_its_skin(self):
        got = stamp(self.cell("night_en") / "dist" / "web" / "index.html")
        self.assertEqual((got["variant"], got["skin"]), ("night_en", "night"))
        self.assertEqual(self.summary["night_en"]["stamp"], got["id"])
        self.assertNotIn("skin", stamp(self.cell("control") / "dist" / "web" / "index.html"))

    def test_the_skin_config_reaches_the_page_under_the_cell_s_own(self):
        html = (self.cell("night_en") / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        cfg = json.loads(re.search(r"window\.PA_VARIANT=(\{.*?\});", html).group(1))["cfg"]
        self.assertEqual(cfg, {"clearColor": "#140a3c", "ctaLabel": "PLAY TONIGHT"})

    def test_a_skin_with_art_gets_its_own_prepared_assets(self):
        assets = self.cell("night_en") / "assets"
        self.assertEqual((assets / ".skin").read_text(), "night")
        entry = next(e for e in json.loads((assets / "manifest.json").read_text())["images"] if e["name"] == "bg")
        self.assertEqual(entry["skin"], "night")
        r, g, b = playable.rgba(assets / "web" / "bg.webp")[10, 10, :3]
        self.assertLess(int(r) + int(g), 60)  # the night plate, not the template's
        self.assertGreater(int(b), 40)

    def test_a_skin_without_art_shares_the_project_assets(self):
        self.assertFalse((self.cell("tint_en") / "assets" / ".skin").exists())
        self.assertEqual(tree_hash(self.cell("tint_en") / "assets" / "web"), tree_hash(self.project / "assets" / "web"))

    def test_the_project_itself_is_never_changed(self):
        self.assertEqual(tree_hash(self.project / "assets"), self.before)
        self.assertFalse((self.project / "dist").exists())


@unittest.skipUnless(playable.HAS_FFMPEG, "ffmpeg is required")
class VariantRefusalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.base = playable.new_project(cls.tmp, "base")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def project(self, name, variants):
        p = Path(self.tmp) / name / "demo"
        shutil.copytree(self.base, p)
        (p / "variants.json").write_text(json.dumps({"variants": variants}), encoding="utf-8")
        return p

    def run_cells(self, p, *args):
        return playable.run(VARIANTS, p, "--networks", "web", "--no-qa", "--draft", *args, check=False)

    def test_a_skin_file_that_replaces_nothing_fails_that_cell(self):
        p = self.project("stray", [{"name": "a", "skin": "s"}])
        add_skin(p, "s", raw={"plate.png": (0, 0, 0)})
        shutil.copy(p / "skins" / "s" / "raw" / "plate.png", p / "skins" / "s" / "raw" / "typo.png")
        out = self.run_cells(p)
        self.assertEqual(out.returncode, 1)
        self.assertIn("raw files that replace nothing in assets/manifest.json: ['typo.png']", out.stdout)

    def test_a_manifest_override_for_an_unknown_entry_fails_that_cell(self):
        p = self.project("unknown", [{"name": "a", "skin": "s"}])
        add_skin(p, "s", manifest={"dragon": {"height": 90}})
        out = self.run_cells(p)
        self.assertEqual(out.returncode, 1)
        self.assertIn("names entries the project does not have: ['dragon']", out.stdout)

    def test_only_builds_the_named_cells(self):
        p = self.project("only", [{"name": "a"}, {"name": "b"}])
        out = self.run_cells(p, "--only", "b")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertFalse((p / "variants" / "demo-a").exists())
        self.assertTrue((p / "variants" / "demo-b" / "dist" / "web" / "index.html").is_file())

    def test_only_with_no_matching_cell_is_refused_before_any_report(self):
        p = self.project("typo", [{"name": "a"}, {"name": "b"}])
        self.assertEqual(self.run_cells(p).returncode, 0)
        summary = (p / "variants" / "summary.json").read_text()
        for only in ("typo", "a,typo", ","):
            with self.subTest(only=only):
                out = self.run_cells(p, "--only", only)
                self.assertNotEqual(out.returncode, 0)
                self.assertIn("--only names no variant of variants.json", out.stderr)
                self.assertEqual((p / "variants" / "summary.json").read_text(), summary)

    def test_a_refused_skin_leaves_no_partial_assets_for_the_next_run(self):
        p = self.project("partial", [{"name": "a", "skin": "s"}])
        add_skin(p, "s", raw={"plate.png": (0, 0, 0)}, manifest={"dragon": {"height": 90}})
        self.assertEqual(self.run_cells(p).returncode, 1)
        self.assertFalse((p / "variants" / "demo-a" / "assets").exists())
        shutil.rmtree(p / "skins" / "s" / "raw")
        (p / "skins" / "s" / "skin.json").write_text("{}", encoding="utf-8")
        out = self.run_cells(p)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertEqual(tree_hash(p / "variants" / "demo-a" / "assets" / "web"), tree_hash(p / "assets" / "web"))

    def test_a_rebuild_removes_every_report_of_the_earlier_build_and_nothing_else(self):
        p = self.project("reports", [{"name": "a"}])
        qa = p / "variants" / "demo-a" / "qa"
        qa.mkdir(parents=True)
        cell_report = "report_active+cta+fail+hook+idle+lang+shots.json"
        for f in ("report.json", cell_report, "report_hook.json", "story_1-hook.png"):
            (qa / f).write_text("{}", encoding="utf-8")
        self.assertEqual(self.run_cells(p).returncode, 0)
        self.assertEqual(sorted(f.name for f in qa.iterdir()), ["story_1-hook.png"])

    def test_the_summary_lists_only_the_files_this_run_built(self):
        p = self.project("subset", [{"name": "a"}])
        self.assertEqual(self.run_cells(p, "--networks", "meta").returncode, 0)  # run_cells passes web; last wins
        self.assertEqual(self.run_cells(p).returncode, 0)
        row = json.loads((p / "variants" / "summary.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(sorted(row["stamps"]), ["web"])  # the earlier run's meta file stays on disk, unlisted
        self.assertTrue((p / "variants" / "demo-a" / "dist" / "meta" / "index.html").exists())

    def test_a_refused_rebuild_keeps_the_last_good_files(self):
        p = self.project("keep", [{"name": "a"}])
        self.assertEqual(self.run_cells(p).returncode, 0)
        page = p / "variants" / "demo-a" / "dist" / "web" / "index.html"
        good = page.read_bytes()
        (p / "variants.json").write_text(json.dumps({"variants": [
            {"name": "a", "cfg": {"logo": "{{missing.webp}}"}}]}), encoding="utf-8")
        self.assertNotEqual(self.run_cells(p).returncode, 0)
        self.assertEqual(page.read_bytes(), good)
        self.assertEqual(sorted(f.name for f in (p / "variants" / "demo-a").iterdir() if f.name.startswith("dist")),
                         ["dist"])
        row = json.loads((p / "variants" / "summary.json").read_text(encoding="utf-8"))[0]
        self.assertFalse(row["build_ok"])
        self.assertEqual(row["stamps"], {})  # the kept files are the earlier build's, not this run's

    @unittest.skipIf(sys.version_info < (3, 10), "EncodingWarning needs Python 3.10")
    def test_text_files_are_read_and_written_as_utf8(self):
        # a call without encoding= uses the locale's code page on Windows: the warning, made an error, catches it here
        p = self.project("utf8", [{"name": "noel", "skin": "s", "note": "Noël ❄ 雪"}])
        add_skin(p, "s", label="Hiver ☃", manifest={"bg": {"alt": "Plaine enneigée"}})
        out = subprocess.run([sys.executable, "-X", "warn_default_encoding", "-W", "error::EncodingWarning",
                              str(VARIANTS), str(p), "--networks", "web", "--no-qa", "--draft"],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("Noël ❄ 雪", (p / "variants" / "summary.md").read_text(encoding="utf-8"))
        man = json.loads((p / "variants" / "demo-noel" / "assets" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(next(e for e in man["images"] if e["name"] == "bg")["alt"], "Plaine enneigée")

    def test_copies_made_where_links_are_refused_follow_the_project(self):
        p = self.project("copies", [{"name": "a"}, {"name": "b", "skin": "t"}])
        add_skin(p, "t", cfg={"clearColor": "#224466"})
        no_links = Path(self.tmp) / "no_links.py"
        no_links.write_text(
            "import os, runpy, sys\n"
            "def refuse(*a, **k):\n    raise OSError('symlinks refused')\n"
            "os.symlink = refuse\n"
            "sys.argv = sys.argv[1:]\n"
            "runpy.run_path(sys.argv[0], run_name='__main__')\n", encoding="utf-8")
        args = [VARIANTS, p, "--networks", "web", "--no-qa", "--draft"]
        self.assertEqual(playable.run(no_links, *args, check=False).returncode, 0)
        cell = p / "variants" / "demo-a"
        self.assertFalse((cell / "qa_bot.py").is_symlink())
        with (p / "qa_bot.py").open("a", encoding="utf-8") as f:
            f.write("# edited after the first run\n")
        (p / "assets" / "web" / "extra.txt").write_text("new", encoding="utf-8")
        out = playable.run(no_links, *args, check=False)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        for name in ("a", "b"):
            c = p / "variants" / f"demo-{name}"
            self.assertEqual((c / "qa_bot.py").read_text(), (p / "qa_bot.py").read_text(), name)
            self.assertEqual((c / "assets" / "web" / "extra.txt").read_text(), "new", name)

    def test_links_stay_links(self):
        p = self.project("links", [{"name": "a"}])
        self.assertEqual(self.run_cells(p).returncode, 0)
        self.assertEqual(self.run_cells(p).returncode, 0)
        self.assertTrue((p / "variants" / "demo-a" / "qa_bot.py").is_symlink())
        self.assertEqual((p / "variants" / "demo-a" / ".copies.json").read_text(), "[]")

    def test_duplicate_names_are_refused(self):
        p = self.project("dupes", [{"name": "a"}, {"name": "a"}])
        out = self.run_cells(p)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("variant names must be unique", out.stderr)

    def test_a_cell_that_loses_its_skin_goes_back_to_the_project_assets(self):
        p = self.project("unskin", [{"name": "a", "skin": "s"}])
        add_skin(p, "s", raw={"plate.png": (0, 0, 0)})
        self.assertEqual(self.run_cells(p).returncode, 0)
        (p / "variants.json").write_text(json.dumps({"variants": [{"name": "a"}]}), encoding="utf-8")
        self.assertEqual(self.run_cells(p).returncode, 0)
        cell = p / "variants" / "demo-a" / "assets"
        self.assertFalse((cell / ".skin").exists())
        self.assertEqual(tree_hash(cell / "web"), tree_hash(p / "assets" / "web"))


if __name__ == "__main__":
    unittest.main()
