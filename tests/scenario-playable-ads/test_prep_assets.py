import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402


def peak(path):
    """Peak sample of an audio file, decoded by ffmpeg to mono 16-bit PCM, as a fraction of full scale."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-"],
                         capture_output=True, check=True).stdout
    return np.abs(np.frombuffer(raw, np.int16).astype(np.int32)).max() / 32768


@unittest.skipUnless(playable.HAS_FFMPEG, "ffmpeg is required")
class PreparedTemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.project = playable.new_project(cls.tmp)
        cls.web = cls.project / "assets" / "web"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def rgba(self, name):
        return playable.rgba(self.web / name)

    def test_every_manifest_entry_is_written(self):
        man = json.loads((self.project / "assets" / "manifest.json").read_text())
        names = [f"{i['name']}.{i.get('format', 'webp')}" for i in man["images"]]
        names += [f"{a['name']}.mp3" for a in man["audio"]]
        names += [f"{f['name']}.woff2" for f in man["fonts"]]
        for name in names:
            self.assertTrue((self.web / name).is_file(), name)

    def test_plate_is_cover_cropped_to_the_exact_size(self):
        self.assertEqual(playable.image_size(self.web / "bg.webp"), (720, 1280))

    def test_blob_keeps_a_sprite_that_crosses_the_grid(self):
        # the placeholder hero is about 1030 px wide on a sheet of 512 px cells: a grid cut would clip it
        w, h = playable.image_size(self.web / "hero.webp")
        self.assertGreater(w / h, 2.2)
        w, h = playable.image_size(self.web / "piece.webp")
        self.assertAlmostEqual(w / h, 1, delta=0.1)

    def test_cut_out_sprites_are_trimmed_and_transparent_around(self):
        a = self.rgba("star.webp")[:, :, 3]
        self.assertEqual(a[0, 0], 0)
        self.assertTrue((a[0] > 8).any() or (a[:, 0] > 8).any())  # trimmed to the opaque bounds

    def test_logo_background_is_keyed_and_trimmed(self):
        a = self.rgba("logo.webp")[:, :, 3]
        h, w = a.shape
        # the teal plate is gone and the crop hugs the rounded badge (1024 x 424 on the 1536 x 1024 source)
        self.assertAlmostEqual(w / h, 1024 / 424, delta=0.1)
        self.assertEqual(a[0, 0], 0)  # outside the badge's rounded corner
        self.assertEqual(a[h // 2, w // 2], 255)

    def test_round_hud_crop_gets_an_ellipse_mask(self):
        a = self.rgba("coin.webp")[:, :, 3]
        self.assertEqual(a[0, 0], 0)
        self.assertEqual(a[a.shape[0] // 2, a.shape[1] // 2], 255)

    def test_quiet_take_is_boosted_under_the_limiter(self):
        before = peak(self.project / "assets" / "raw" / "win.wav")
        after = peak(self.web / "win.mp3")
        self.assertLess(before, 0.07)
        self.assertGreater(after, 2.5 * before)
        self.assertLessEqual(after, 0.95)

    def test_font_is_subset_to_woff2(self):
        out = self.web / "font.woff2"
        self.assertEqual(out.read_bytes()[:4], b"wOF2")
        self.assertLess(out.stat().st_size, playable.FONT.stat().st_size)

    def test_font_keeps_a_letter_that_config_json_escapes(self):
        from fontTools.ttLib import TTFont

        (self.project / "config.json").write_text('{"strings": {"de": {"cta": "GRO\\u00dfE"}}}', encoding="utf-8")
        try:
            playable.run(playable.SCRIPTS / "prep_assets.py", self.project)
            self.assertIn(ord("\u00df"), TTFont(str(self.web / "font.woff2")).getBestCmap())
        finally:
            (self.project / "config.json").unlink()
            playable.run(playable.SCRIPTS / "prep_assets.py", self.project)

    def test_blobs_preview_lists_three_sprites_after_clearing_the_grid(self):
        out = playable.run(playable.SCRIPTS / "prep_assets.py", self.project, "--blobs", "assets/raw/sheet.png")
        self.assertIn("cleared opaque grid lines", out.stdout)
        self.assertEqual(len(re.findall(r"^\d+ \(", out.stdout, re.M)), 3)
        self.assertTrue((self.project / "assets" / "raw" / "sheet_blobs.png").is_file())

    def test_placeholders_never_overwrite_existing_files(self):
        plate = self.project / "assets" / "raw" / "plate.png"
        before = plate.stat().st_mtime_ns
        playable.run(self.project / "make_placeholders.py", self.project, "--font", playable.FONT)
        self.assertEqual(plate.stat().st_mtime_ns, before)


@unittest.skipUnless(playable.HAS_FFMPEG, "ffmpeg is required")
class SpriteSheetTests(unittest.TestCase):
    """A "sheets" entry: a walker drawn as two rows of four frames becomes one atlas for PA.actor."""

    @classmethod
    def setUpClass(cls):
        from PIL import Image, ImageDraw

        cls.tmp = tempfile.mkdtemp()
        cls.project = playable.new_project(cls.tmp)
        sheet = Image.new("RGBA", (800, 400), (0, 0, 0, 0))
        d = ImageDraw.Draw(sheet)
        for row in range(2):
            for col in range(4):
                x, y = col * 200 + 100, row * 200
                d.ellipse((x - 40, y + 30, x + 40, y + 130), fill=(60, 140, 255, 255))  # the body
                leg = 20 if col % 2 else -20  # one leg forward, then the other
                d.rectangle((x + leg - 10, y + 120, x + leg + 10, y + 180), fill=(30, 60, 160, 255))
        sheet.save(cls.project / "assets" / "raw" / "walker_sheet.png")
        manifest_path = cls.project / "assets" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["sheets"] = [{"name": "walker", "src": "assets/raw/walker_sheet.png", "grid": [4, 2], "height": 120,
                               "rows": [{"anim": "walk", "view": "dr"}, {"anim": "walk", "view": "ur"}]}]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        cls.out = playable.run(playable.SCRIPTS / "prep_assets.py", cls.project).stdout
        cls.web = cls.project / "assets" / "web"
        text = (cls.web / "sheets.js").read_text(encoding="utf-8")
        cls.sheets = json.loads(text[len("window.PA_SHEETS = "):].rstrip().rstrip(";"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_a_sheet_whose_check_image_would_overwrite_its_source_is_refused(self):
        p = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, p)
        project = p / "demo"
        shutil.copytree(self.project, project)
        src = project / "assets" / "raw" / "hero_sheet_check.png"
        shutil.copy(project / "assets" / "raw" / "walker_sheet.png", src)
        before = src.read_bytes()
        manifest = json.loads((project / "assets" / "manifest.json").read_text(encoding="utf-8"))
        manifest["sheets"] = [dict(manifest["sheets"][0], name="hero", src="assets/raw/hero_sheet_check.png")]
        manifest["images"] = [e for e in manifest["images"] if e["name"] != "hero"]
        (project / "assets" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        out = playable.run(playable.SCRIPTS / "prep_assets.py", project, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("would overwrite a source", out.stdout + out.stderr)
        self.assertEqual(src.read_bytes(), before)

    def test_every_prepared_file_records_its_source(self):
        stamps = json.loads((self.web / ".sources.json").read_text(encoding="utf-8"))
        self.assertEqual(stamps["walker.webp"]["src"], "assets/raw/walker_sheet.png")
        self.assertIn("pop.mp3", stamps)
        raw = (self.project / "assets" / "raw" / "walker_sheet.png").read_bytes()
        import hashlib
        self.assertEqual(stamps["walker.webp"]["raw"], hashlib.sha1(raw).hexdigest())

    def test_the_atlas_and_its_check_image_are_written(self):
        self.assertTrue((self.web / "walker.webp").is_file())
        self.assertTrue((self.project / "assets" / "raw" / "walker_sheet_check.png").is_file())

    def test_sheets_js_names_each_row_by_animation_and_view(self):
        self.assertEqual(list(self.sheets), ["walker"])
        self.assertEqual(sorted(self.sheets["walker"]["anims"]["walk"]["views"]), ["dr", "ur"])

    def test_every_frame_shares_one_cell_size_in_the_atlas(self):
        sheet = self.sheets["walker"]
        self.assertEqual(sheet["anims"]["walk"]["frames"], 4)
        self.assertEqual(playable.image_size(self.web / "walker.webp"), (sheet["w"] * 4, sheet["h"] * 2))
        self.assertEqual(sheet["anchor"], "base")
        self.assertEqual(sheet["src"], "{{walker.webp}}")

    def test_sheets_js_carries_every_row_frame_count(self):
        self.assertEqual(self.sheets["walker"]["counts"], [4, 4])

    def test_a_project_without_sheets_still_gets_an_empty_sheets_js(self):
        plain = playable.new_project(Path(self.tmp) / "plain-parent")
        text = (plain / "assets" / "web" / "sheets.js").read_text(encoding="utf-8")
        self.assertEqual(text.strip(), "window.PA_SHEETS = {};")


if __name__ == "__main__":
    unittest.main()
