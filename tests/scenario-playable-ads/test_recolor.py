"""recolor.py: one hue family moves to another, shading and every other color stay."""

import colorsys
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402

RECOLOR = playable.SCRIPTS / "recolor.py"
BLUE, DARK_BLUE, WHITE, RED = (40, 120, 255, 255), (20, 60, 128, 255), (255, 255, 255, 255), (230, 40, 40, 255)


def hue(px):
    return colorsys.rgb_to_hsv(*(c / 255 for c in px[:3]))[0] * 360


class RecolorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        im = Image.new("RGBA", (40, 20), (0, 0, 0, 0))
        for x, color in ((0, BLUE), (10, DARK_BLUE), (20, WHITE), (30, RED)):
            im.paste(color, (x, 0, x + 10, 20))
        self.src = self.tmp / "in.png"
        im.save(self.src)

    def recolor(self, *args):
        out = self.tmp / "out.png"
        log = playable.run(RECOLOR, self.src, out, *args).stdout
        with Image.open(out) as im:
            return im.convert("RGBA").copy(), log

    def test_a_numeric_range_across_zero_degrees_moves_the_reds(self):
        im, log = self.recolor("--from", "340-20", "--to", "120")
        self.assertAlmostEqual(hue(im.getpixel((35, 10))), 120, delta=3)
        self.assertEqual(im.getpixel((5, 10)), BLUE)
        self.assertNotIn(" 0% of", log)

    def test_a_named_hue_moves_and_keeps_its_shading(self):
        im, log = self.recolor("--from", "blue", "--to", "green")
        light, dark = im.getpixel((5, 10)), im.getpixel((15, 10))
        self.assertAlmostEqual(hue(light), 120, delta=12)
        self.assertAlmostEqual(hue(dark), 120, delta=12)
        self.assertGreater(max(light[:3]), max(dark[:3]) + 60)  # the dark blue is still the darker one
        self.assertIn("of the opaque pixels changed", log)

    def test_other_colors_and_transparency_are_untouched(self):
        im, _ = self.recolor("--from", "blue", "--to", "green")
        self.assertEqual(im.getpixel((25, 10)), WHITE)
        self.assertEqual(im.getpixel((35, 10)), RED)
        self.assertEqual(im.size, (40, 20))

    def test_a_degree_range_and_value_scale(self):
        im, _ = self.recolor("--from", "190-235", "--to", "0", "--val", "0.5")
        px = im.getpixel((5, 10))
        self.assertLess(min(hue(px), 360 - hue(px)), 12)
        self.assertLess(max(px[:3]), 140)

    def test_box_limits_the_change_to_one_object(self):
        im, _ = self.recolor("--from", "blue", "--to", "green", "--box", "0,0,10,20")
        self.assertAlmostEqual(hue(im.getpixel((5, 10))), 120, delta=12)
        self.assertEqual(im.getpixel((15, 10)), DARK_BLUE)

    def test_never_overwrites_its_input(self):
        out = playable.run(RECOLOR, self.src, self.src, "--from", "blue", "--to", "green", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("never overwrites its input", out.stdout + out.stderr)
        with Image.open(self.src) as im:
            self.assertEqual(im.convert("RGBA").getpixel((5, 10)), BLUE)


if __name__ == "__main__":
    unittest.main()
