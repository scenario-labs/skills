"""Pillow fallback renderer tests: layout, font resolution, and the font cache.

Runs offline: font downloads are stubbed, so system fonts or Pillow's default render.
Needs Pillow (requirements.txt).
"""

import errno
import gc
import io
import os
import pathlib
import sys
import tempfile
import unittest
import unittest.mock as mock
import warnings
import weakref
from contextlib import redirect_stderr

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[2] / "skills" / "scenario-text-overlay" / "scripts"
)
sys.path.insert(0, str(SCRIPTS))

import pillow_render  # noqa: E402


def offline(url):
    raise OSError("offline test")


def payload(**overrides):
    data = {
        "text_template": "{{line}}",
        "font_family": "Inter",
        "font_url": None,
        "font_weight": 400,
        "font_style": "normal",
        "size": 36,
        "color": "#FFFFFF",
        "align": "left",
        "line_height": 1.2,
        "letter_spacing": 0.0,
        "overflow": "wrap",
        "bbox": [{"x": 40, "y": 40, "w": 300, "h": 100}],
        "canvas_width": 400,
        "canvas_height": 400,
    }
    data.update(overrides)
    return data


class PillowRenderTests(unittest.TestCase):
    def setUp(self):
        self.original_download = pillow_render._download
        pillow_render._download = offline

    def tearDown(self):
        pillow_render._download = self.original_download

    def render(self, data, text):
        with redirect_stderr(io.StringIO()):
            return pillow_render.render_text_payload(data, text)

    def test_canvas_is_transparent_rgba(self):
        image = self.render(payload(), "Night, distilled.")
        self.assertEqual(image.mode, "RGBA")
        self.assertEqual(image.size, (400, 400))
        self.assertEqual(image.getpixel((0, 0))[3], 0)
        self.assertIsNotNone(image.getchannel("A").getbbox())

    def test_clip_keeps_ink_inside_the_box(self):
        long_text = "one reason to buy stated plainly " * 6
        image = self.render(payload(overflow="clip"), long_text)
        x0, y0, x1, y1 = image.getchannel("A").getbbox()
        self.assertGreaterEqual(x0, 40)
        self.assertGreaterEqual(y0, 40)
        self.assertLessEqual(x1, 40 + 300)
        self.assertLessEqual(y1, 40 + 100)

    def test_shrink_fits_the_box_height(self):
        long_text = "one reason to buy stated plainly " * 6
        image = self.render(payload(overflow="shrink", size=200), long_text)
        _, y0, _, y1 = image.getchannel("A").getbbox()
        self.assertGreaterEqual(y0, 40)
        self.assertLessEqual(y1, 40 + 100 + 2)

    def test_shrink_that_cannot_fit_fails(self):
        data = payload(overflow="shrink", bbox=[{"x": 0, "y": 0, "w": 30, "h": 5}])
        with self.assertRaises(SystemExit):
            self.render(data, "far too many words for a tiny box " * 3)

    def test_alignment_moves_the_ink(self):
        left = self.render(payload(align="left"), "hi")
        right = self.render(payload(align="right"), "hi")
        self.assertLess(
            left.getchannel("A").getbbox()[0], right.getchannel("A").getbbox()[0]
        )

    def test_letter_spacing_widens_the_line(self):
        plain = self.render(payload(), "WIDE")
        spaced = self.render(payload(letter_spacing=8.0), "WIDE")
        plain_width = plain.getchannel("A").getbbox()[2]
        spaced_width = spaced.getchannel("A").getbbox()[2]
        self.assertGreater(spaced_width, plain_width + 16)

    def test_long_word_breaks_inside_the_box(self):
        image = self.render(
            payload(overflow="clip"), "unbreakablesupercalifragilistic" * 3
        )
        x0, _, x1, _ = image.getchannel("A").getbbox()
        self.assertGreaterEqual(x0, 40)
        self.assertLessEqual(x1, 40 + 300)

    def test_newlines_are_preserved(self):
        one = self.render(payload(), "a")
        two = self.render(payload(), "a\nb")
        self.assertGreater(
            two.getchannel("A").getbbox()[3], one.getchannel("A").getbbox()[3]
        )


class ResolveFontTests(unittest.TestCase):
    def setUp(self):
        self.original_download = pillow_render._download
        pillow_render._download = offline

    def tearDown(self):
        pillow_render._download = self.original_download

    def test_woff_font_url_is_rejected(self):
        data = payload(font_family=None, font_url="https://example.com/brand.woff2")
        with self.assertRaises(SystemExit):
            pillow_render.resolve_font_file(data)

    def test_offline_google_font_falls_back_with_a_warning(self):
        stream = io.StringIO()
        with redirect_stderr(stream):
            self.assertIsNone(pillow_render.resolve_font_file(payload()))
        self.assertIn("system font", stream.getvalue())


class CacheFontTests(unittest.TestCase):
    """_cache_font keeps the file, closes its handle, and raises a failed write.

    The spy wraps tempfile.NamedTemporaryFile, so a rewrite to another temp API fails it
    even when it leaks nothing.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # _cache_font writes into tempfile's default directory; point it at a private one.
        patcher = mock.patch.object(pillow_render.tempfile, "tempdir", self.tmp.name)
        patcher.start()
        self.addCleanup(patcher.stop)

    def leaks(self, call):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ResourceWarning)
            call()
            gc.collect()
        return [
            str(w.message)
            for w in caught
            if issubclass(w.category, ResourceWarning) and self.tmp.name in str(w.message)
        ]

    def spy_handles(self, fail_write=False, keep=True):
        """Record each NamedTemporaryFile handle _cache_font opens.

        keep=False records weak references, so a dropped handle can still be collected.
        fail_write=True makes write raise ENOSPC, as a full disk would.
        """
        handles = []
        real = tempfile.NamedTemporaryFile

        def spy(*args, **kwargs):
            handle = real(*args, **kwargs)
            if fail_write:
                handle.write = mock.Mock(side_effect=OSError(errno.ENOSPC, "No space left"))
            handles.append(handle if keep else weakref.ref(handle))
            return handle

        patcher = mock.patch.object(pillow_render.tempfile, "NamedTemporaryFile", spy)
        patcher.start()
        self.addCleanup(patcher.stop)
        return handles

    def test_returns_a_kept_file_with_the_suffix_and_exact_bytes(self):
        data = b"\x00\x01FONTDATA\xff"
        path = pillow_render._cache_font(data, ".otf")
        self.assertEqual(os.path.dirname(path), self.tmp.name)
        self.assertTrue(path.endswith(".otf"))
        self.assertEqual(pathlib.Path(path).read_bytes(), data)

    def test_success_closes_the_handle(self):
        handles = self.spy_handles()
        paths = []
        # The spy keeps the handle alive, so leaks() only sees other files left open.
        self.assertEqual(
            self.leaks(lambda: paths.append(pillow_render._cache_font(b"ttf", ".ttf"))), []
        )
        self.assertEqual(len(handles), 1)
        self.assertTrue(handles[0].closed)
        self.assertTrue(os.path.exists(paths[0]))

    def test_write_failure_raises_and_closes_the_handle(self):
        handles = self.spy_handles(fail_write=True)
        with self.assertRaises(OSError) as raised:
            pillow_render._cache_font(b"ttf", ".ttf")
        self.assertEqual(raised.exception.errno, errno.ENOSPC)
        self.assertEqual(len(handles), 1)
        self.assertTrue(handles[0].closed)
        # A failed write may leave an empty file behind; the temp dir cleanup removes it.
        left = os.listdir(self.tmp.name)
        self.assertLessEqual(len(left), 1)
        self.assertTrue(all(name.endswith(".ttf") for name in left))

    @unittest.skipUnless(
        sys.version_info >= (3, 14),
        "Python 3.13 and older drop an unclosed temp file without a ResourceWarning",
    )
    def test_write_failure_leaks_no_handle(self):
        handles = self.spy_handles(fail_write=True, keep=False)

        def failing_write():
            with self.assertRaises(OSError):
                pillow_render._cache_font(b"ttf", ".ttf")

        self.assertEqual(self.leaks(failing_write), [])
        self.assertEqual(len(handles), 1)


class ArabicShapingAndFontTests(unittest.TestCase):
    def setUp(self):
        self.original_download = pillow_render._download
        pillow_render._download = offline

    def tearDown(self):
        pillow_render._download = self.original_download

    def test_basic_layout_preserves_harakat_and_placement(self):
        from PIL import ImageFont

        basic_font = mock.Mock(layout_engine=ImageFont.Layout.BASIC)
        shaped = pillow_render._shape_arabic_if_needed("بُ", font=basic_font)
        self.assertIn("\u064f", shaped)
        self.assertEqual(list(shaped), ["\u064f", "\ufe8f"])

        mixed_short = pillow_render._shape_arabic_if_needed("A بُ", font=basic_font)
        self.assertEqual(list(mixed_short), ["A", " ", "\u064f", "\ufe8f"])

        mixed_parens = pillow_render._shape_arabic_if_needed(
            "Hello (بُ) world", font=basic_font
        )
        self.assertEqual(mixed_parens, "Hello (\u064f\ufe8f) world")

        vocalized = pillow_render._shape_arabic_if_needed("مَرْحَبًا", font=basic_font)
        for mark in ("\u064e", "\u0652", "\u064b"):
            self.assertIn(mark, vocalized)
        mixed_vocalized = pillow_render._shape_arabic_if_needed(
            "A مَرْحَبًا B", font=basic_font
        )
        self.assertEqual(mixed_vocalized, f"A {vocalized} B")

        shadda_isolated = pillow_render._shape_arabic_if_needed("بَّ", font=basic_font)
        self.assertEqual(list(shadda_isolated), ["\u0651", "\u064e", "\ufe8f"])
        self.assertEqual(
            pillow_render._shape_arabic_if_needed("A بَّ B", font=basic_font),
            f"A {shadda_isolated} B",
        )

        ligature_allah = pillow_render._shape_arabic_if_needed("اللَّهِ", font=basic_font)
        self.assertEqual(list(ligature_allah), ["\u0650", "\u0651", "\u064e", "\ufdf2"])
        self.assertEqual(
            pillow_render._shape_arabic_if_needed("A اللَّهِ B", font=basic_font),
            f"A {ligature_allah} B",
        )

    def test_basic_layout_draws_each_mark_over_its_base(self):
        from PIL import Image, ImageChops, ImageDraw, ImageFont

        font = None
        for candidate in pillow_render._ARABIC_FONT_CANDIDATES:
            try:
                font = ImageFont.truetype(candidate, 96, layout_engine=ImageFont.Layout.BASIC)
                break
            except OSError:
                continue
        if font is None:
            self.skipTest("no system Arabic font")

        def ink(text):
            image = Image.new("L", (400, 200))
            ImageDraw.Draw(image).text((100, 40), text, font=font, fill=255)
            return image

        base = ink(pillow_render._shape_arabic_if_needed("ب", font=font))
        marked = ink(pillow_render._shape_arabic_if_needed("بَ", font=font))
        base_box = base.getbbox()
        mark_box = ImageChops.subtract(marked, base).getbbox()
        self.assertIsNotNone(mark_box)
        self.assertLess(mark_box[0], base_box[2])
        self.assertGreater(mark_box[2], base_box[0])

    def test_basic_arabic_font_swap_warns_once_on_stderr(self):
        system_font = next(
            (c for c in pillow_render._ARABIC_FONT_CANDIDATES if pathlib.Path(c).exists()), None
        )
        if system_font is None:
            self.skipTest("no system Arabic font")
        err = io.StringIO()
        with (
            mock.patch.object(pillow_render, "_has_raqm", return_value=False),
            mock.patch.object(pillow_render, "_WARNED", set()),
            redirect_stderr(err),
        ):
            pillow_render._load_font("/missing/Payload.ttf", 40, is_arabic=True)
            pillow_render._load_font("/missing/Payload.ttf", 41, is_arabic=True)
        self.assertEqual(err.getvalue().count("instead of the payload font"), 1)
        self.assertIn(system_font, err.getvalue())

    def test_basic_layout_survives_zero_width_joiner_before_ligature(self):
        from PIL import ImageFont

        basic_font = mock.Mock(layout_engine=ImageFont.Layout.BASIC)
        shaped = pillow_render._shape_arabic_if_needed("ب\u200dلا", font=basic_font)
        # arabic-reshaper 3.1 fails here and takes the fallback; 3.2 joins the ligature.
        self.assertIn(shaped, ("\ufe8e\ufee0\ufe91", "\ufefc\ufe91"))
        self.assertEqual(pillow_render._shape_arabic_if_needed("لا", font=basic_font), "\ufefb")

    def test_reshape_retries_without_ligatures_when_the_reshaper_fails(self):
        failing = mock.Mock()
        failing.reshape.side_effect = IndexError("list index out of range")
        with mock.patch.dict(pillow_render._ARABIC_RESHAPERS, {True: failing}):
            self.assertEqual(pillow_render._reshape("لا"), "\ufedf\ufe8e")
        failing.reshape.assert_called_once_with("لا")

    def test_basic_layout_warns_once_that_vowel_marks_are_rough(self):
        from PIL import ImageFont

        basic_font = mock.Mock(layout_engine=ImageFont.Layout.BASIC)
        err = io.StringIO()
        with (
            mock.patch.object(pillow_render, "_WARNED", set()),
            redirect_stderr(err),
        ):
            pillow_render._shape_arabic_if_needed("مرحبا", font=basic_font)
            self.assertEqual(err.getvalue(), "")
            pillow_render._shape_arabic_if_needed("مَرْحَبًا", font=basic_font)
            pillow_render._shape_arabic_if_needed("بُ", font=basic_font)
        self.assertEqual(err.getvalue().count("vowel marks are placed roughly"), 1)

    def test_missing_arabic_shaping_packages_warns_once_on_stderr(self):
        from PIL import ImageFont

        basic_font = mock.Mock(layout_engine=ImageFont.Layout.BASIC)
        stderr = io.StringIO()
        with (
            mock.patch.object(pillow_render, "_ARABIC_RESHAPERS", {}),
            mock.patch.object(pillow_render, "_WARNED", set()),
            mock.patch("importlib.import_module", side_effect=ImportError("missing")),
            redirect_stderr(stderr),
        ):
            first = pillow_render._shape_arabic_if_needed("مرحبا", font=basic_font)
            second = pillow_render._shape_arabic_if_needed("عالم", font=basic_font)
        self.assertEqual(first, "مرحبا")
        self.assertEqual(second, "عالم")
        lines = stderr.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("arabic-reshaper", lines[0])
        self.assertIn("python-bidi", lines[0])

    def test_raqm_layout_passes_logical_text_unchanged(self):
        from PIL import ImageFont

        raqm_font = mock.Mock(layout_engine=ImageFont.Layout.RAQM)
        text = "مرحبا بالعالم"
        self.assertEqual(pillow_render._shape_arabic_if_needed(text, font=raqm_font), text)

    def test_load_font_prefers_explicit_face_when_raqm_available(self):
        sentinel = object()
        seen = []

        def fake_truetype(path, size):
            seen.append(path)
            return sentinel

        with (
            mock.patch.object(pillow_render, "_has_raqm", return_value=True),
            mock.patch("PIL.ImageFont.truetype", side_effect=fake_truetype),
        ):
            loaded = pillow_render._load_font("/custom/Brand.ttf", 36, is_arabic=True)
        self.assertIs(loaded, sentinel)
        self.assertEqual(seen, ["/custom/Brand.ttf"])

        seen.clear()
        with (
            mock.patch.object(pillow_render, "_has_raqm", return_value=False),
            mock.patch("PIL.ImageFont.truetype", side_effect=fake_truetype),
        ):
            pillow_render._load_font("/custom/Brand.ttf", 36, is_arabic=True)
        self.assertEqual(seen, [pillow_render._ARABIC_FONT_CANDIDATES[0]])

    def test_arabic_with_bidi_isolates_renders_and_handles_legacy_assertion(self):
        with redirect_stderr(io.StringIO()):
            image = pillow_render.render_text_payload(
                payload(), "مرحبا \u2067عالم\u2069 123"
            )
        self.assertIsNotNone(image.getchannel("A").getbbox())

        def legacy_get_display(value):
            if any(ch in value for ch in "\u2066\u2067\u2068\u2069"):
                raise AssertionError("isolate unsupported")
            return value[::-1]

        fake_bidi = mock.Mock(spec=[])
        fake_algo = mock.Mock(get_display=legacy_get_display)

        def fake_import(name):
            if name == "bidi":
                return fake_bidi
            if name == "bidi.algorithm":
                return fake_algo
            raise ImportError(name)

        with mock.patch("importlib.import_module", side_effect=fake_import):
            out = pillow_render._bidi_display("abc\u2067def\u2069")
        self.assertEqual(out, "fedcba")

        def legacy_mixed(value):
            return "A \u0651\u064e\ufe8f"

        with mock.patch(
            "importlib.import_module",
            side_effect=lambda name: (
                fake_bidi if name == "bidi" else mock.Mock(get_display=legacy_mixed)
            ),
        ):
            self.assertEqual(
                pillow_render._bidi_display("A \ufe8f\u064e\u0651"),
                "A \u0651\u064e\ufe8f",
            )

    def test_basic_layout_mirrors_paired_punctuation_and_retains_isolates(self):
        from PIL import ImageFont

        basic_font = mock.Mock(layout_engine=ImageFont.Layout.BASIC)
        shaped_parens = pillow_render._shape_arabic_if_needed("(مرحبا)", font=basic_font)
        self.assertEqual(shaped_parens, "(ﺎﺒﺣﺮﻣ)")

        shaped_mixed = pillow_render._shape_arabic_if_needed(
            "مرحبا (Hello) عالم", font=basic_font
        )
        self.assertIn("(Hello)", shaped_mixed)
        self.assertNotIn(")Hello(", shaped_mixed)

        shaped_ltr = pillow_render._shape_arabic_if_needed(
            "Hello (مرحبا) world", font=basic_font
        )
        self.assertEqual(shaped_ltr, "Hello (ﺎﺒﺣﺮﻣ) world")

        shaped_rli = pillow_render._shape_arabic_if_needed(
            "مرحبا \u2067(عالم)\u2069 123", font=basic_font
        )
        self.assertEqual(shaped_rli, "123 (ﻢﻟﺎﻋ) ﺎﺒﺣﺮﻣ")

        shaped_lri = pillow_render._shape_arabic_if_needed(
            "مرحبا \u2066(Hello)\u2069 عالم", font=basic_font
        )
        self.assertEqual(shaped_lri, "ﻢﻟﺎﻋ (Hello) ﺎﺒﺣﺮﻣ")

        shaped_math = pillow_render._shape_arabic_if_needed(
            "1 < 2 و 3 < 4", font=basic_font
        )
        self.assertEqual(shaped_math, "4 > 3 ﻭ 2 > 1")

    def test_arabic_skips_positive_letter_spacing(self):
        with redirect_stderr(io.StringIO()):
            plain = pillow_render.render_text_payload(payload(), "مرحبا")
            spaced = pillow_render.render_text_payload(
                payload(letter_spacing=12.0), "مرحبا"
            )
        self.assertEqual(
            plain.getchannel("A").getbbox(), spaced.getchannel("A").getbbox()
        )


if __name__ == "__main__":
    unittest.main()
