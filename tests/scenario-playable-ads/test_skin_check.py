"""skin_check.py: a reskinned cell is compared with the base build, file against file. No browser is involved."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402

CHECK = playable.SCRIPTS / "skin_check.py"
SHEET = {"w": 100, "h": 100, "anims": {"walk": {"frames": 4, "views": {"dr": 0, "ur": 1}}}}


def plate(ground, road, across=False):
    """A plate with one road down the middle, or across it when the edit moved the layout."""
    im = Image.new("RGB", (360, 640), ground)
    box = (0, 260, 360, 380) if across else (120, 0, 240, 640)
    ImageDraw.Draw(im).rectangle(box, fill=road)
    return im


def flat(size, color):
    return Image.new("RGBA", size, color + (255,))


def write_build(folder, images, sheets, runs, skin=None, built=True):
    """What prep_assets.py, build.py and qa.py leave in a project or a cell: only the files skin_check.py reads."""
    web = folder / "assets" / "web"
    web.mkdir(parents=True)
    entries = []
    for name, (im, is_plate) in images.items():
        im.save(web / f"{name}.png")
        entry = {"name": name, "src": f"assets/raw/{name}.png"}
        if is_plate:
            entry["size"] = [360, 640]
        if skin:
            entry["skin"] = skin
        entries.append(entry)
    (folder / "assets" / "manifest.json").write_text(json.dumps({"images": entries}), encoding="utf-8")
    (web / "sheets.js").write_text("window.PA_SHEETS = " + json.dumps(sheets) + ";\n", encoding="utf-8")
    (folder / "qa").mkdir()
    (folder / "qa" / "report.json").write_text(json.dumps({"runs": runs}), encoding="utf-8")
    flat((90, 160), (10, 10, 10)).save(folder / "qa" / "story_3-payoff.png")
    if built:
        (folder / "dist").mkdir()


BASE_RUNS = {"active": {"result": "win", "endcard_at": 35.0}, "fail": {"result": "close", "endcard_at": 44.0}}


class SkinCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = self.tmp / "demo"
        write_build(self.root, {
            "bg": (plate((90, 90, 100), (150, 150, 160)), True),
            "blue": (flat((100, 100), (60, 140, 255)), False),
            "red": (flat((100, 100), (230, 50, 50)), False),
            "cannon": (flat((80, 120), (60, 140, 255)), False),
        }, {"blue": SHEET, "red": SHEET}, BASE_RUNS)
        (self.root / "variants.json").write_text(json.dumps({
            "skin_check": {"pairs": [["blue", "red"]], "plate": "bg"},
            "variants": [{"name": "control"}, {"name": "winter_en", "skin": "winter"}],
        }), encoding="utf-8")
        (self.root / "skins" / "winter").mkdir(parents=True)
        self.skin_json({})

    def skin_json(self, data):
        (self.root / "skins" / "winter" / "skin.json").write_text(json.dumps(data), encoding="utf-8")

    def cell(self, images=None, sheets=None, runs=None, built=True):
        """The winter cell: a healthy reskin unless a part is replaced."""
        healthy = {
            "bg": (plate((235, 240, 250), (120, 200, 220)), True),
            "blue": (flat((100, 100), (220, 40, 40)), False),
            "red": (flat((100, 100), (40, 170, 70)), False),
            "cannon": (flat((80, 120), (220, 40, 40)), False),
        }
        healthy.update(images or {})
        write_build(self.root / "variants" / "demo-winter_en", healthy, sheets or {"blue": SHEET, "red": SHEET},
                    runs or BASE_RUNS, skin="winter", built=built)

    def check(self):
        out = playable.run(CHECK, self.root, check=False)
        report = json.loads((self.root / "variants" / "skin_check.json").read_text())
        return out, report[0]

    def test_a_healthy_reskin_passes_and_writes_the_three_reports(self):
        self.cell()
        out, row = self.check()
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertEqual(row["checks"], {"same_sheets": True, "same_size": True, "same_layout": True,
                                         "teams_apart": True, "same_game": True})
        self.assertEqual(row["details"]["replaced"], ["bg", "blue", "cannon", "red"])
        self.assertIn("| winter_en | winter | bg, blue, cannon, red | ok |",
                      (self.root / "variants" / "skin_check.md").read_text())
        # one column for the base and one per skin, at the same storyboard moment
        self.assertEqual(playable.image_size(self.root / "variants" / "skins.jpg")[0], 10 + 2 * 310)

    def failing(self, **cell):
        self.cell(**cell)
        out, row = self.check()
        self.assertEqual(out.returncode, 1)
        return {k for k, ok in row["checks"].items() if not ok}, row

    def test_a_plate_whose_structure_moved_fails_same_layout(self):
        bad, row = self.failing(images={"bg": (plate((235, 240, 250), (120, 200, 220), across=True), True)})
        self.assertEqual(bad, {"same_layout"})
        self.assertLess(row["details"]["layout_bg"], 0.35)

    def test_a_cut_out_with_other_proportions_fails_same_size(self):
        bad, row = self.failing(images={"cannon": (flat((110, 120), (220, 40, 40)), False)})
        self.assertEqual(bad, {"same_size"})
        self.assertIn("problem", row["details"]["shape_cannon"])

    def test_size_ok_in_skin_json_turns_that_failure_into_a_warning(self):
        self.skin_json({"size_ok": {"cannon": "wings make it wider; the palette draws the body at the base size"}})
        self.cell(images={"cannon": (flat((110, 120), (220, 40, 40)), False)})
        out, row = self.check()
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertTrue(row["checks"]["same_size"])
        self.assertTrue(any(w.startswith("size_ok: cannon") for w in row["warnings"]))

    def test_a_sheet_with_other_frames_or_frame_size_fails(self):
        fewer = dict(SHEET, anims={"walk": {"frames": 2, "views": {"dr": 0, "ur": 1}}})
        bad, _ = self.failing(sheets={"blue": fewer, "red": SHEET})
        self.assertEqual(bad, {"same_sheets"})

    def test_a_taller_frame_fails_same_size(self):
        bad, _ = self.failing(sheets={"blue": dict(SHEET, h=130), "red": SHEET})
        self.assertEqual(bad, {"same_size"})

    def test_a_missing_sheet_fails_same_sheets(self):
        bad, row = self.failing(sheets={"blue": SHEET})
        self.assertEqual(bad, {"same_sheets"})
        self.assertEqual(row["details"]["sheet_red"], "missing")

    def test_a_skin_that_changes_the_outcome_or_the_length_fails_same_game(self):
        for runs in ({"active": {"result": "close", "endcard_at": 35.0}, "fail": BASE_RUNS["fail"]},
                     {"active": {"result": "win", "endcard_at": 42.0}, "fail": BASE_RUNS["fail"]}):
            with self.subTest(runs=runs["active"]):
                shutil.rmtree(self.root / "variants", ignore_errors=True)
                bad, _ = self.failing(runs=runs)
                self.assertEqual(bad, {"same_game"})

    def declare_sheets(self, folder):
        """The manifest lists the blue and red sheets, as a project with sprite sheets does."""
        path = folder / "assets" / "manifest.json"
        man = json.loads(path.read_text())
        man["sheets"] = [{"name": n, "src": f"assets/raw/{n}_sheet.png"} for n in ("blue", "red")]
        path.write_text(json.dumps(man), encoding="utf-8")

    def test_declared_sheets_that_cannot_be_read_fail_same_sheets(self):
        cell = self.root / "variants" / "demo-winter_en"
        for who in ("skin", "base"):  # the base last: its sheets.js is not rewritten between subtests
            with self.subTest(unreadable=who):
                shutil.rmtree(self.root / "variants", ignore_errors=True)
                self.cell()
                self.declare_sheets(self.root)
                self.declare_sheets(cell)
                if who == "base":
                    (self.root / "assets" / "web" / "sheets.js").unlink()
                else:
                    (cell / "assets" / "web" / "sheets.js").write_text("window.PA_SHEETS = {broken", encoding="utf-8")
                out, row = self.check()
                self.assertEqual(out.returncode, 1)
                self.assertFalse(row["checks"]["same_sheets"])
                self.assertIn("missing or unreadable", row["details"][f"sheets_{who}"])

    def test_a_declared_sheet_sheets_js_lacks_fails_same_sheets(self):
        self.cell()
        self.declare_sheets(self.root)
        (self.root / "assets" / "web" / "sheets.js").write_text(
            "window.PA_SHEETS = " + json.dumps({"blue": SHEET}) + ";\n", encoding="utf-8")
        out, row = self.check()
        self.assertEqual(out.returncode, 1)
        self.assertIn("no entry for ['red']", row["details"]["sheets_base"])

    def test_missing_gameplay_evidence_fails_same_game(self):
        cell = self.root / "variants" / "demo-winter_en"
        cases = {
            "a --no-qa cell": lambda: (cell / "qa" / "report.json").unlink(),
            "a cell without the careless run": lambda: (cell / "qa" / "report.json").write_text(
                json.dumps({"runs": {"active": BASE_RUNS["active"]}}), encoding="utf-8"),
            "a base never QA'd": lambda: (self.root / "qa" / "report.json").rename(self.tmp / "base_report.json"),
        }
        for label, damage in cases.items():
            with self.subTest(label):
                shutil.rmtree(self.root / "variants", ignore_errors=True)
                if (self.tmp / "base_report.json").exists():
                    (self.tmp / "base_report.json").rename(self.root / "qa" / "report.json")
                self.cell()
                damage()
                out, row = self.check()
                self.assertEqual(out.returncode, 1)
                self.assertFalse(row["checks"]["same_game"])
                self.assertIn("no QA evidence for", row["details"]["same_game"])

    def test_the_newest_report_wins_over_an_older_one(self):
        cell = self.root / "variants" / "demo-winter_en"
        changed = {"active": {"result": "close", "endcard_at": 35.0}, "fail": BASE_RUNS["fail"]}
        for newest, code in ((BASE_RUNS, 0), (changed, 1)):
            with self.subTest(newest=newest["active"]["result"]):
                shutil.rmtree(self.root / "variants", ignore_errors=True)
                self.cell(runs=changed if newest is BASE_RUNS else BASE_RUNS)
                newer = cell / "qa" / "report_active+fail.json"
                newer.write_text(json.dumps({"runs": newest}), encoding="utf-8")
                old = (cell / "qa" / "report.json").stat().st_mtime
                os.utime(cell / "qa" / "report.json", (old - 60, old - 60))
                out, row = self.check()
                self.assertEqual(out.returncode, code, row)
                self.assertEqual(row["checks"]["same_game"], code == 0)

    def test_active_and_fail_come_from_one_report(self):
        # a later partial run (active only, another build) must not be paired with the full report's fail run
        cell = self.root / "variants" / "demo-winter_en"
        self.cell()
        newer = cell / "qa" / "report_active.json"
        newer.write_text(json.dumps({"runs": {"active": {"result": "close", "endcard_at": 20.0}}}), encoding="utf-8")
        old = (cell / "qa" / "report.json").stat().st_mtime
        os.utime(cell / "qa" / "report.json", (old - 60, old - 60))
        out, row = self.check()
        self.assertEqual(out.returncode, 0, row)
        self.assertEqual(row["details"]["runs"]["skin"]["report"], "report.json")

    def test_text_files_are_read_and_written_as_utf8(self):
        self.skin_json({"label": "Hiver ☃", "size_ok": {"cannon": "ailes plus larges ❄"}})
        self.cell(images={"cannon": (flat((110, 120), (220, 40, 40)), False)})
        out = subprocess.run([sys.executable, "-X", "warn_default_encoding", "-W", "error::EncodingWarning",
                              str(CHECK), str(self.root)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("ailes plus larges ❄", (self.root / "variants" / "skin_check.md").read_text(encoding="utf-8"))

    def test_two_sides_in_one_color_fail_teams_apart(self):
        bad, row = self.failing(images={"red": (flat((100, 100), (230, 60, 50)), False)})
        self.assertEqual(bad, {"teams_apart"})
        self.assertLess(row["details"]["pair_blue_red"]["hue_apart"], 40)

    def pairs(self, pairs):
        spec = json.loads((self.root / "variants.json").read_text())
        spec["skin_check"]["pairs"] = pairs
        (self.root / "variants.json").write_text(json.dumps(spec), encoding="utf-8")

    def test_code_drawn_teams_are_read_from_the_skin_palette(self):
        self.pairs([["palette:team", "palette:enemy"]])
        self.skin_json({"cfg": {"palette": {"team": "#e0322e", "enemy": "rgba(31,154,74,0.9)"}}})
        self.cell()
        out, row = self.check()
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertGreaterEqual(row["details"]["pair_palette:team_palette:enemy"]["hue_apart"], 40)

    def test_the_cell_s_own_palette_goes_over_the_skin_s(self):
        self.pairs([["palette:team", "palette:enemy"]])
        self.skin_json({"cfg": {"palette": {"team": "#e0322e", "enemy": "#1f9a4a"}}})
        spec = json.loads((self.root / "variants.json").read_text())
        spec["variants"][1]["cfg"] = {"palette": {"enemy": "#e2382f"}}
        (self.root / "variants.json").write_text(json.dumps(spec), encoding="utf-8")
        bad, _ = self.failing()
        self.assertEqual(bad, {"teams_apart"})

    def test_a_pair_the_check_cannot_see_fails_instead_of_passing(self):
        self.pairs([["palette:team", "ghost"]])
        self.skin_json({"cfg": {"palette": {"team": "#e0322e"}}})
        bad, row = self.failing()
        self.assertEqual(bad, {"teams_apart"})
        self.assertIn("ghost", row["details"]["pair_palette:team_ghost"]["problem"])

    def test_a_sprite_the_plate_swallows_is_a_warning_not_a_failure(self):
        self.cell(images={"blue": (flat((100, 100), (236, 240, 248)), False)})
        out, row = self.check()
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertTrue(any(w.startswith("stands_out: blue") for w in row["warnings"]), row["warnings"])

    def test_a_cell_that_was_never_built_fails(self):
        bad, _ = self.failing(built=False)
        self.assertEqual(bad, {"built"})

    def test_a_project_without_a_skin_cell_is_refused(self):
        (self.root / "variants.json").write_text(json.dumps({"variants": [{"name": "control"}]}), encoding="utf-8")
        out = playable.run(CHECK, self.root, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn('no variant with a "skin"', out.stderr)


if __name__ == "__main__":
    unittest.main()
