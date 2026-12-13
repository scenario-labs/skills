import io
import json
import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[2] / "skills" / "scenario-comic-creator" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))

import cells  # noqa: E402

from PIL import Image, ImageDraw  # noqa: E402

# A 600 x 900 page: white margin and gutters, five bordered panels.
# Tier 1: one wide panel. Tier 2: two panels. Tier 3: two panels.
PANELS = [
    (30, 30, 540, 250),
    (30, 300, 260, 270),
    (310, 300, 260, 270),
    (30, 620, 340, 250),
    (420, 620, 150, 250),
]


def make_page(path, panels=PANELS, gutter="white", fill=(90, 120, 160)):
    page = Image.new("RGB", (600, 900), gutter)
    draw = ImageDraw.Draw(page)
    for x, y, w, h in panels:
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill=fill, outline="black", width=4)
    page.save(path)
    return path


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cells.main(argv)
    return code, out.getvalue(), err.getvalue()


def close(box, expected, tolerance=6):
    return all(abs(a - b) <= tolerance for a, b in zip(box, expected))


class DetectTest(unittest.TestCase):
    def test_finds_every_panel_in_reading_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = make_page(pathlib.Path(tmp) / "page.png")
            with Image.open(page) as image:
                found = cells.detect_cells(image)
            self.assertEqual(len(found), 5)
            for entry, expected in zip(found, PANELS):
                self.assertTrue(close(entry["box"], expected), (entry["box"], expected))
            self.assertEqual([entry["cell"] for entry in found], [1, 2, 3, 4, 5])

    def test_right_to_left_numbering_for_manga(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = make_page(pathlib.Path(tmp) / "page.png")
            with Image.open(page) as image:
                found = cells.detect_cells(image, rtl=True)
            order = [PANELS[0], PANELS[2], PANELS[1], PANELS[4], PANELS[3]]
            for entry, expected in zip(found, order):
                self.assertTrue(close(entry["box"], expected), (entry["box"], expected))

    def test_dark_gutters(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = make_page(pathlib.Path(tmp) / "page.png", gutter="black", fill=(230, 230, 220))
            with Image.open(page) as image:
                self.assertEqual(len(cells.detect_cells(image)), 5)

    def test_balloon_across_a_gutter_merges_two_cells(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = make_page(pathlib.Path(tmp) / "page.png")
            with Image.open(path) as page:
                page.load()
            ImageDraw.Draw(page).ellipse((240, 380, 360, 460), fill="white", outline="black", width=3)
            page.save(path)
            with Image.open(path) as image:
                found = cells.detect_cells(image)
            self.assertEqual(len(found), 4)
            self.assertTrue(close(found[1]["box"], (30, 300, 540, 270)))

    def test_cli_writes_cells_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = make_page(root / "page.png")
            code, out, _ = run(["detect", str(page), "--out", str(root / "cells.json")])
            self.assertEqual(code, 0)
            data = json.loads((root / "cells.json").read_text())
            self.assertEqual(data["size"], [600, 900])
            self.assertEqual(data["direction"], "ltr")
            self.assertEqual(len(data["cells"]), 5)
            self.assertIn("5 cells", out)


class CropTest(unittest.TestCase):
    def test_crops_at_native_size_with_sheet_checklist_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = make_page(root / "page.png")
            cells_path = root / "cells.json"
            cells_path.write_text(json.dumps({"cells": [{"cell": 1, "box": [30, 300, 260, 270]}]}))
            code, _, _ = run(
                ["crop", str(page), "--cells", str(cells_path), "--out-dir", str(root / "review"), "--pad", "10"]
                + ["--page-number", "3"]
            )
            self.assertEqual(code, 0)
            with Image.open(root / "review" / "p03_c01.png") as crop:
                self.assertEqual(crop.size, (280, 290))
            self.assertTrue((root / "review" / "p03_sheet.png").is_file())
            checklist = (root / "review" / "cell_checklist.md").read_text()
            self.assertIn("Cell 1", checklist)
            self.assertIn("thumb", checklist)
            report = json.loads((root / "review" / "cell_report.json").read_text())
            self.assertEqual(report["page"], 3)
            self.assertEqual(report["cells"][0]["box"], [30, 300, 260, 270])
            self.assertIsNone(report["cells"][0]["verdict"])

    def test_crop_refuses_a_filled_review_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = make_page(root / "page.png")
            cells_path = root / "cells.json"
            cells_path.write_text(json.dumps({"cells": [{"cell": 1, "box": [30, 300, 260, 270]}]}))
            argv = ["crop", str(page), "--cells", str(cells_path), "--out-dir", str(root / "review")]
            self.assertEqual(run(argv)[0], 0)
            report_path = root / "review" / "cell_report.json"
            report_path.write_text('{"filled": true}')
            code, _, err = run(argv)
            self.assertEqual(code, 2)
            self.assertIn("--force", err)
            self.assertEqual(report_path.read_text(), '{"filled": true}')
            self.assertEqual(run(argv + ["--force"])[0], 0)
            self.assertIn("cells", json.loads(report_path.read_text()))

    def test_crop_reads_a_cell_number_written_as_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = make_page(root / "page.png")
            cells_path = root / "cells.json"
            cells_path.write_text(json.dumps({"cells": [{"cell": "2", "box": [30, 300, 260, 270], "panels": 2}]}))
            code, _, err = run(["crop", str(page), "--cells", str(cells_path), "--out-dir", str(root / "r")])
            self.assertEqual(code, 0, err)
            report = json.loads((root / "r" / "cell_report.json").read_text())
            self.assertEqual(report["cells"][0]["cell"], 2)
            self.assertEqual(report["cells"][0]["panels"], 2)

    def test_missing_cells_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = make_page(root / "page.png")
            code, _, err = run(["crop", str(page), "--cells", str(root / "none.json"), "--out-dir", str(root)])
            self.assertEqual(code, 2)
            self.assertIn("cannot read cells file", err)

    def test_zoom_scales_the_box(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = make_page(root / "page.png")
            code, _, _ = run(["zoom", str(page), "--box", "40,40,50,30", "--scale", "3", "--out", str(root / "z.png")])
            self.assertEqual(code, 0)
            with Image.open(root / "z.png") as zoomed:
                self.assertEqual(zoomed.size, (150, 90))


class MaskAndPasteTest(unittest.TestCase):
    def test_white_mask_grows_and_excludes(self):
        mask = cells.build_mask((200, 100), [[50, 20, 40, 40]], excludes=[[60, 30, 10, 10]], grow=5)
        self.assertEqual(mask.mode, "L")
        self.assertEqual(mask.getpixel((46, 16)), 255)
        self.assertEqual(mask.getpixel((40, 20)), 0)
        self.assertEqual(mask.getpixel((65, 35)), 0)

    def test_alpha_mask_is_transparent_where_edited(self):
        mask = cells.build_mask((200, 100), [[50, 20, 40, 40]], convention="alpha")
        self.assertEqual(mask.mode, "RGBA")
        self.assertEqual(mask.getpixel((60, 30))[3], 0)
        self.assertEqual(mask.getpixel((10, 10))[3], 255)

    def test_paste_keeps_every_pixel_outside_the_mask(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            Image.new("RGB", (120, 80), (10, 20, 30)).save(root / "orig.png")
            Image.new("RGB", (120, 80), (200, 210, 220)).save(root / "edit.png")
            cells.build_mask((120, 80), [[40, 20, 40, 40]], grow=0).save(root / "mask.png")
            result = cells.paste_back(root / "orig.png", root / "edit.png", root / "mask.png", root / "out.png")
            with Image.open(root / "out.png") as out:
                self.assertEqual(out.getpixel((5, 5)), (10, 20, 30))
                self.assertEqual(out.getpixel((39, 40)), (10, 20, 30))
                self.assertEqual(out.getpixel((60, 40)), (200, 210, 220))
            self.assertGreater(result["collateral_outside_mask"], 0.9)
            self.assertFalse(result["edited_resized"])

    def test_paste_reads_an_alpha_mask_and_resizes_the_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            Image.new("RGB", (120, 80), (10, 20, 30)).save(root / "orig.png")
            edit = Image.new("RGB", (240, 160), (10, 20, 30))
            ImageDraw.Draw(edit).rectangle((80, 40, 159, 119), fill=(250, 0, 0))
            edit.save(root / "edit.png")
            cells.build_mask((120, 80), [[40, 20, 40, 40]], convention="alpha").save(root / "mask.png")
            result = cells.paste_back(
                root / "orig.png", root / "edit.png", root / "mask.png", root / "out.png", feather=0
            )
            self.assertTrue(result["edited_resized"])
            self.assertEqual(result["collateral_outside_mask"], 0.0)
            with Image.open(root / "out.png") as out:
                self.assertEqual(out.getpixel((60, 40)), (250, 0, 0))

    def test_mask_of_another_size_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            Image.new("RGB", (120, 80)).save(root / "orig.png")
            Image.new("RGB", (120, 80)).save(root / "edit.png")
            Image.new("L", (60, 40)).save(root / "mask.png")
            code, _, err = run(
                ["paste", str(root / "orig.png"), str(root / "edit.png"), "--mask", str(root / "mask.png")]
                + ["--out", str(root / "out.png")]
            )
            self.assertEqual(code, 2)
            self.assertIn("mask is 60x40", err)


class CheckTest(unittest.TestCase):
    def report(self, verdicts):
        entries = []
        for index, verdict in enumerate(verdicts, start=1):
            entry = {"cell": index, "box": [0, 0, 10, 10], "verdict": verdict, "defects": []}
            if verdict != "ok":
                entry["defects"] = [{"class": "hand", "box": [1, 1, 4, 4], "note": "six fingers", "fix": "one thumb, on the inner side"}]
            entries.append(entry)
        return {"page": 1, "cells": entries}

    def test_ship_fix_and_regenerate_decisions(self):
        self.assertEqual(cells.check_report(self.report(["ok"] * 5))["decision"], "ship")
        self.assertEqual(cells.check_report(self.report(["ok", "fix", "ok", "ok"]))["decision"], "fix cells")
        self.assertEqual(cells.check_report(self.report(["ok", "fix", "regenerate"]))["decision"], "regenerate page")

    def test_one_and_two_cell_pages_fix_before_regenerating(self):
        self.assertEqual(cells.check_report(self.report(["fix"]))["decision"], "fix cells")
        self.assertEqual(cells.check_report(self.report(["fix", "fix"]))["decision"], "fix cells")
        self.assertEqual(cells.check_report(self.report(["ok", "regenerate"]))["decision"], "regenerate page")
        self.assertEqual(cells.check_report(self.report(["regenerate"]))["decision"], "regenerate page")

    def test_problems_are_listed(self):
        report = self.report(["ok", "fix", "maybe"])
        report["cells"][1]["defects"] = [{"class": "elbows", "fix": ""}]
        report["cells"][1]["rounds"] = 3
        problems = cells.check_report(report)["problems"]
        self.assertTrue(any("verdict must be" in p for p in problems))
        self.assertTrue(any("defect class" in p for p in problems))
        self.assertTrue(any("fix instruction" in p for p in problems))
        self.assertTrue(any("two edit rounds" in p for p in problems))

    def test_fixed_cells_no_longer_fail(self):
        report = self.report(["ok", "fixed", "fixed", "ok"])
        for entry in report["cells"][1:3]:
            entry["rounds"] = 1
        summary = cells.check_report(report)
        self.assertEqual(summary["decision"], "ship")
        self.assertEqual(summary["failing"], 0)
        self.assertEqual(summary["problems"], [])

    def test_ok_records_no_defects(self):
        report = self.report(["ok", "ok", "ok"])
        report["cells"][0]["defects"] = [{"class": "hand", "box": [1, 1, 4, 4], "note": "thumb", "fix": "redraw thumb", "severity": "minor"}]
        problems = cells.check_report(report)["problems"]
        self.assertTrue(any("ok verdict records no defects" in p for p in problems))
        report["cells"][0]["verdict"] = "accepted"
        report["cells"][0]["final"] = "minor thumb left: budget spent"
        summary = cells.check_report(report)
        self.assertEqual(summary["problems"], [])
        self.assertEqual(summary["accepted"], 1)

    def test_fixed_needs_its_history(self):
        report = self.report(["fixed", "ok", "ok"])
        report["cells"][0]["defects"] = []
        problems = cells.check_report(report)["problems"]
        self.assertTrue(any("keeps the defects" in p for p in problems))
        self.assertTrue(any("edit round" in p for p in problems))

    def test_fixed_defects_carry_every_field(self):
        report = self.report(["fixed", "ok", "ok"])
        report["cells"][0]["rounds"] = 1
        report["cells"][0]["defects"] = [{"class": "elbows"}]
        problems = cells.check_report(report)["problems"]
        self.assertTrue(any("defect class" in p for p in problems))
        self.assertTrue(any("fix instruction" in p for p in problems))
        self.assertTrue(any("its box" in p for p in problems))
        self.assertTrue(any("needs a note" in p for p in problems))

    def test_panel_count_against_the_script(self):
        report = self.report(["ok"] * 8)
        summary = cells.check_report(report, expect_panels=7)
        self.assertEqual(summary["decision"], "regenerate page")
        self.assertIn("the page has 8 panels, the script has 7", summary["layout"])
        report["expected_panels"] = 8
        self.assertEqual(cells.check_report(report)["decision"], "ship")

    def test_defect_needs_box_and_note(self):
        report = self.report(["ok", "fix", "ok"])
        report["cells"][1]["defects"] = [{"class": "hand", "fix": "repair thumb"}]
        problems = cells.check_report(report)["problems"]
        self.assertTrue(any("needs its box" in p for p in problems))
        self.assertTrue(any("needs a note" in p for p in problems))

    def test_merged_cell_counts_its_drawn_panels(self):
        report = self.report(["ok"] * 4)
        report["cells"][1]["panels"] = 2
        summary = cells.check_report(report, expect_panels=5)
        self.assertEqual(summary["decision"], "ship")
        self.assertNotIn("layout", summary)

    def test_layout_defect_regenerates(self):
        report = self.report(["ok", "ok", "ok", "ok", "ok", "ok", "fix"])
        report["cells"][6]["defects"] = [{"class": "layout", "box": [0, 0, 10, 10], "note": "empty panel", "fix": "remove the empty panel"}]
        summary = cells.check_report(report)
        self.assertEqual(summary["decision"], "regenerate page")
        self.assertEqual(summary["layout"], ["cell 7: layout defect"])

    def test_cli_expect_panels(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "r.json"
            path.write_text(json.dumps(self.report(["ok", "ok", "ok"])))
            code, out, _ = run(["check", str(path), "--expect-panels", "2"])
            self.assertEqual(code, 0)
            self.assertIn("regenerate page", out)

    def test_cli_refuses_to_overwrite_an_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = pathlib.Path(tmp) / "page.png"
            Image.new("RGB", (40, 40), "white").save(page)
            before = page.read_bytes()
            code, _, err = run(["detect", str(page), "--out", str(page)])
            self.assertEqual(code, 2)
            self.assertIn("one of the inputs", err)
            code, _, err = run(["zoom", str(page), "--box", "0,0,10,10", "--out", str(page)])
            self.assertEqual(code, 2)
            self.assertEqual(page.read_bytes(), before)

    def test_cli_refuses_to_overwrite_an_unrelated_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = root / "page.png"
            Image.new("RGB", (40, 40), "white").save(page)
            other = root / "p04.png"
            Image.new("RGB", (40, 40), "black").save(other)
            before = other.read_bytes()
            code, _, err = run(["zoom", str(page), "--box", "0,0,10,10", "--out", str(other)])
            self.assertEqual(code, 2)
            self.assertIn("already exists", err)
            self.assertEqual(other.read_bytes(), before)
            code, _, _ = run(["zoom", str(page), "--box", "0,0,10,10", "--out", str(other), "--force"])
            self.assertEqual(code, 0)

    def test_accepted_cells_no_longer_fail(self):
        report = self.report(["ok", "accepted", "accepted", "ok", "ok"])
        for entry in report["cells"][1:3]:
            entry["final"] = "thumb still short; budget spent, logged for the delivery report"
        summary = cells.check_report(report)
        self.assertEqual(summary["decision"], "redraw page while budget remains")
        self.assertEqual(summary["failing"], 0)
        self.assertEqual(summary["problems"], [])
        report["cells"][2]["verdict"] = "ok"
        self.assertEqual(cells.check_report(report)["decision"], "ship")
        report["cells"][1]["final"] = ""
        self.assertTrue(any("logs the residual" in p for p in cells.check_report(report)["problems"]))

    def test_reality_defects_are_never_accepted(self):
        report = self.report(["ok", "accepted", "ok"])
        report["cells"][1]["final"] = "budget spent"
        report["cells"][1]["defects"] = [
            {"class": "pass-through", "box": [1, 1, 4, 4], "note": "figure inside the wall", "fix": "redraw"}
        ]
        problems = cells.check_report(report)["problems"]
        self.assertTrue(any("never accepted" in p for p in problems))
        report["cells"][1]["defects"][0]["class"] = "place"
        self.assertTrue(any("never accepted" in p for p in cells.check_report(report)["problems"]))
        report["cells"][1]["defects"][0]["class"] = "worn-object"
        self.assertEqual(cells.check_report(report)["problems"], [])

    def test_minor_defects_do_not_send_the_page_back(self):
        report = self.report(["fix", "fix", "ok", "ok", "ok"])
        for entry in report["cells"][:2]:
            entry["defects"][0]["severity"] = "minor"
        summary = cells.check_report(report)
        self.assertEqual(summary["decision"], "fix cells")
        self.assertEqual(summary["major"], 0)
        report["cells"][0]["defects"][0]["severity"] = "major"
        report["cells"][1]["defects"][0]["severity"] = "major"
        self.assertEqual(cells.check_report(report)["decision"], "regenerate page")

    def test_reality_defects_are_always_major(self):
        report = self.report(["ok", "fix", "ok"])
        report["cells"][1]["defects"][0].update({"class": "place", "severity": "minor"})
        self.assertTrue(any("always major" in p for p in cells.check_report(report)["problems"]))

    def test_accepted_defects_keep_their_fields(self):
        report = self.report(["ok", "accepted", "ok", "ok"])
        report["cells"][1]["final"] = "thumb still short; budget spent"
        report["cells"][1]["defects"] = [{"class": "hand"}]
        problems = cells.check_report(report)["problems"]
        for field in ("box", "note", "fix instruction"):
            self.assertTrue(any(field in p for p in problems), field)
        report["cells"][1]["defects"] = [{"class": "elbow", "box": [1, 1, 4, 4], "note": "n", "fix": "f"}]
        self.assertTrue(any("defect class" in p for p in cells.check_report(report)["problems"]))

    def test_small_page_with_an_accepted_cell_ships(self):
        report = self.report(["ok", "accepted"])
        report["cells"][1]["final"] = "residual logged"
        summary = cells.check_report(report)
        self.assertEqual(summary["decision"], "ship")
        self.assertNotIn("accepted_note", summary)

    def test_summary_counts_accepted_cells(self):
        report = self.report(["accepted", "accepted", "ok"])
        for entry in report["cells"][:2]:
            entry["final"] = "residual logged"
        summary = cells.check_report(report)
        self.assertEqual(summary["accepted"], 2)
        self.assertIn("redraw the page", summary["accepted_note"])
        report["cells"][1]["verdict"] = "ok"
        self.assertNotIn("accepted_note", cells.check_report(report))

    def test_malformed_values_are_reported_not_raised(self):
        report = self.report(["ok", "fix", "ok"])
        report["expected_panels"] = "six"
        report["cells"][1]["defects"] = ["a hand"]
        problems = cells.check_report(report)["problems"]
        self.assertTrue(any("whole number" in p for p in problems))
        self.assertTrue(any("list of objects" in p for p in problems))

    def test_cli_exit_code_follows_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "good.json").write_text(json.dumps(self.report(["ok", "fix", "ok"])))
            (root / "bad.json").write_text(json.dumps(self.report([None])))
            self.assertEqual(run(["check", str(root / "good.json")])[0], 0)
            self.assertEqual(run(["check", str(root / "bad.json")])[0], 1)


if __name__ == "__main__":
    unittest.main()
