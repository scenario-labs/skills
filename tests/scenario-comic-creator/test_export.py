import io
import json
import pathlib
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[2] / "skills" / "scenario-comic-creator" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))

import build_book  # noqa: E402

from PIL import Image, ImageDraw  # noqa: E402


def panel_page(path, size=(400, 600), gutter_rows=(290, 310)):
    """A page with two dark panels and a white gutter between them."""
    image = Image.new("RGB", size, (255, 255, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((10, 10, size[0] - 10, gutter_rows[0]), fill=(30, 30, 30))
    draw.rectangle((10, gutter_rows[1], size[0] - 10, size[1] - 10), fill=(60, 60, 60))
    image.save(path)


def make_book(root, count=3, with_cover=False, extra=None):
    pages_dir = root / "pages"
    pages_dir.mkdir()
    entries = []
    numbers = ([0] if with_cover else []) + list(range(1, count + 1))
    for number in numbers:
        path = pages_dir / f"{number:03d}.png"
        panel_page(path)
        entries.append({"page": number, "file": f"pages/{number:03d}.png", "asset_id": f"asset_{number}"})
    manifest = {"title": "Tide & <Ink>", "pages": entries}
    manifest.update(extra or {})
    manifest_path = root / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return manifest_path


def size_of(path):
    with Image.open(path) as image:
        return image.size


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = build_book.main(argv)
    return code, out.getvalue(), err.getvalue()


class CbzTests(unittest.TestCase):
    def test_cbz_holds_pages_in_order_and_comicinfo(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root, count=3, with_cover=True, extra={"series": "Tide", "language": "en"})
            cbz = root / "book.cbz"
            code, out, err = run(["export", str(manifest), "--cbz", str(cbz)])
            self.assertEqual(code, 0, err)
            with zipfile.ZipFile(cbz) as archive:
                names = archive.namelist()
                info = archive.read("ComicInfo.xml").decode("utf-8")
                first = archive.read("000.png")
            self.assertEqual(names, ["000.png", "001.png", "002.png", "003.png", "ComicInfo.xml"])
            self.assertEqual(first, (root / "pages" / "000.png").read_bytes())
            self.assertIn("<Manga>No</Manga>", info)
            self.assertIn("<PageCount>4</PageCount>", info)
            self.assertIn("<Series>Tide</Series>", info)
            self.assertIn("<LanguageISO>en</LanguageISO>", info)
            self.assertIn("Tide &amp; &lt;Ink&gt;", info)
            self.assertIn('<Page Image="0" Type="FrontCover" />', info)
            self.assertIn("left to right", out)

    def test_rtl_marks_manga(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            cbz = root / "book.cbz"
            code, out, _ = run(["export", str(manifest), "--cbz", str(cbz), "--rtl", "--language", "ja"])
            self.assertEqual(code, 0)
            with zipfile.ZipFile(cbz) as archive:
                info = archive.read("ComicInfo.xml").decode("utf-8")
            self.assertIn("<Manga>YesAndRightToLeft</Manga>", info)
            self.assertIn("<LanguageISO>ja</LanguageISO>", info)
            self.assertIn("right to left", out)

    def test_cbz_over_an_input_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            code, _, err = run(["export", str(manifest), "--cbz", str(root / "pages" / "001.png")])
            self.assertEqual(code, 2)
            self.assertIn("is one of the inputs", err)
            self.assertEqual(size_of(root / "pages" / "001.png"), (400, 600))


    def test_existing_cbz_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            cbz = root / "book.cbz"
            cbz.write_text("keep me")
            code, _, err = run(["export", str(manifest), "--cbz", str(cbz)])
            self.assertEqual(code, 2)
            self.assertIn("already exists", err)
            self.assertEqual(cbz.read_text(), "keep me")

    def test_cbz_inside_an_export_folder_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            out = root / "out"
            code, _, err = run(["export", str(manifest), "--cbz", str(out / "001.png"), "--png-dir", str(out)])
            self.assertEqual(code, 2)
            self.assertIn("overlaps the export folder", err)
            self.assertFalse(out.exists())

    def test_cbz_names_follow_page_numbers_without_a_cover(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root, count=3)
            cbz = root / "out" / "nested" / "book.cbz"
            code, _, err = run(["export", str(manifest), "--cbz", str(cbz)])
            self.assertEqual(code, 0, err)
            with zipfile.ZipFile(cbz) as archive:
                self.assertEqual(archive.namelist(), ["001.png", "002.png", "003.png", "ComicInfo.xml"])


class PagePathTests(unittest.TestCase):
    """An export packs only images from the manifest's own folder, --no-verify or not."""

    def refuse(self, page_file, prepare=None):
        with tempfile.TemporaryDirectory() as tmp:
            top = pathlib.Path(tmp)
            (top / "secret.txt").write_text("private", encoding="utf-8")
            root = top / "book"
            root.mkdir()
            manifest = make_book(root)
            if prepare:
                prepare(top, root)
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data["pages"][1]["file"] = page_file(top) if callable(page_file) else page_file
            manifest.write_text(json.dumps(data), encoding="utf-8")
            outputs = [root / "book.cbz", root / "png", root / "strip"]
            argv = ["export", str(manifest), "--cbz", str(outputs[0])]
            argv += ["--png-dir", str(outputs[1]), "--webtoon-dir", str(outputs[2])]
            results = [run(argv), run(argv + ["--no-verify"])]
            for output in outputs:
                self.assertFalse(output.exists(), output)
            return results

    def test_paths_out_of_the_folder_are_refused(self):
        for page_file in ("../secret.txt", lambda top: str(top / "secret.txt")):
            for code, _, err in self.refuse(page_file):
                self.assertEqual(code, 2)
                self.assertIn("outside the manifest's folder", err)

    def test_link_out_of_the_folder_is_refused(self):
        def link(top, root):
            try:
                (root / "pages" / "link.png").symlink_to(top / "secret.txt")
            except OSError as error:
                self.skipTest(f"links are not available here: {error}")

        for code, _, err in self.refuse("pages/link.png", link):
            self.assertEqual(code, 2)
            self.assertIn("outside the manifest's folder", err)

    def test_file_that_is_not_an_image_is_refused(self):
        def note(_, root):
            (root / "notes.png").write_text("private", encoding="utf-8")

        for code, _, err in self.refuse("notes.png", note):
            self.assertEqual(code, 1)
            self.assertIn("does not open as an image", err)

    def test_export_without_pillow_stops_with_a_clear_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            cbz = root / "book.cbz"
            with mock.patch.dict(sys.modules, {"PIL": None}):
                code, _, err = run(["export", str(manifest), "--cbz", str(cbz)])
            self.assertEqual(code, 1)
            self.assertIn("Pillow is needed", err)
            self.assertIn("--with img2pdf==0.6.3 --with pillow==13.0.0", err)
            self.assertFalse(cbz.exists())

    def test_image_cut_off_halfway_is_refused(self):
        for suffix in (".png", ".jpg", ".bmp"):

            def cut(_, root, suffix=suffix):
                path = root / f"cut{suffix}"
                Image.effect_noise((200, 300), 60).convert("RGB").save(path)
                path.write_bytes(path.read_bytes()[: path.stat().st_size // 2])

            with self.subTest(suffix=suffix):
                for code, _, err in self.refuse(f"cut{suffix}", cut):
                    self.assertEqual(code, 1)
                    self.assertIn("does not open as an image", err)


class PngTests(unittest.TestCase):
    def test_png_files_named_by_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root, count=2, with_cover=True)
            code, _, err = run(["export", str(manifest), "--png-dir", str(root / "png")])
            self.assertEqual(code, 0, err)
            self.assertEqual(sorted(p.name for p in (root / "png").iterdir()), ["000.png", "001.png", "002.png"])

    def test_png_names_widen_past_999_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root, count=2)
            data = json.loads(manifest.read_text())
            data["pages"][1]["page"] = 1000
            manifest.write_text(json.dumps(data))
            code, _, err = run(["export", str(manifest), "--png-dir", str(root / "png")])
            self.assertEqual(code, 0, err)
            self.assertEqual(sorted(p.name for p in (root / "png").iterdir()), ["0001.png", "1000.png"])

    def test_non_empty_folder_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            (root / "png").mkdir()
            (root / "png" / "keep.txt").write_text("x")
            code, _, err = run(["export", str(manifest), "--png-dir", str(root / "png")])
            self.assertEqual(code, 2)
            self.assertIn("not empty", err)
            self.assertEqual([p.name for p in (root / "png").iterdir()], ["keep.txt"])

    def test_nothing_to_export_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = make_book(pathlib.Path(tmp))
            code, _, err = run(["export", str(manifest)])
            self.assertEqual(code, 2)
            self.assertIn("at least one", err)


class FolderTests(unittest.TestCase):
    def test_build_creates_missing_output_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            pdf = root / "out" / "v1" / "book.pdf"
            sheet = root / "out" / "v1" / "sheet.png"
            code, _, err = run(["build", str(manifest), "--pdf", str(pdf), "--contact-sheet", str(sheet)])
            self.assertEqual(code, 0, err)
            self.assertTrue(pdf.is_file())
            self.assertTrue(sheet.is_file())


class WebtoonTests(unittest.TestCase):
    def test_slices_fit_the_limits_and_cover_the_strip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root, count=4)
            out_dir = root / "strip"
            code, out, err = run(
                ["export", str(manifest), "--webtoon-dir", str(out_dir), "--slice-width", "200", "--slice-height", "500"]
            )
            self.assertEqual(code, 0, err)
            slices = sorted(out_dir.iterdir())
            sizes = [size_of(p) for p in slices]
            self.assertTrue(all(w == 200 for w, _ in sizes))
            self.assertTrue(all(h <= 500 for _, h in sizes))
            # four 400x600 pages at 200 px wide stack to 4 x 300 = 1200 px
            self.assertEqual(sum(h for _, h in sizes), 1200)
            self.assertIn(f"{len(slices)} slices", out)

    def test_cut_moves_up_to_a_gutter(self):
        # blank rows at 140-160 (a gutter); the 200 px limit would cut inside a panel
        cuts = build_book.slice_points(600, 200, list(range(140, 161)))
        self.assertEqual(cuts[0], 160)

    def test_cut_stays_at_the_limit_without_a_near_gutter(self):
        cuts = build_book.slice_points(600, 200, [10, 20])
        self.assertEqual(cuts, [200, 400])

    def test_gutter_rows_are_found_on_a_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "p.png"
            panel_page(path)
            with Image.open(path) as image:
                blank = build_book._blank_rows(image.convert("RGB"))
            self.assertIn(300, blank)
            self.assertNotIn(100, blank)


class RtlPdfTests(unittest.TestCase):
    def test_build_rtl_sets_the_direction(self):
        import pikepdf

        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            pdf = root / "book.pdf"
            light = root / "light.pdf"
            code, out, err = run(["build", str(manifest), "--pdf", str(pdf), "--light-pdf", str(light), "--rtl"])
            self.assertEqual(code, 0, err)
            for path in (pdf, light):
                with pikepdf.open(path) as doc:
                    self.assertEqual(doc.Root.ViewerPreferences.Direction, pikepdf.Name.R2L)
                    self.assertEqual(len(doc.pages), 3)

    def test_build_without_rtl_leaves_direction_unset(self):
        import pikepdf

        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            manifest = make_book(root)
            pdf = root / "book.pdf"
            code, _, err = run(["build", str(manifest), "--pdf", str(pdf)])
            self.assertEqual(code, 0, err)
            with pikepdf.open(pdf) as doc:
                self.assertNotIn("/ViewerPreferences", doc.Root)


if __name__ == "__main__":
    unittest.main()
