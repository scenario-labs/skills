"""align_sheet.py: an edited sheet that came back on another canvas goes back onto the base sheet's grid."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402

ALIGN = playable.SCRIPTS / "align_sheet.py"


def sheet(size, cell, figure, color):
    """A 4 by 2 sheet: one figure of `figure` (w, h) per cell, its feet 10 px above the cell's bottom."""
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for row in range(2):
        for col in range(4):
            cx, foot = col * cell[0] + cell[0] // 2, (row + 1) * cell[1] - 10
            d.rectangle((cx - figure[0] // 2, foot - figure[1], cx + figure[0] // 2 - 1, foot - 1), fill=color)
    return im


def boxes(path):
    """The opaque box of each cell of a 4 by 2 sheet."""
    with Image.open(path) as im:
        a = np.asarray(im.convert("RGBA"))[..., 3] > 40
    h, w = a.shape
    out = []
    for row in range(2):
        for col in range(4):
            cell = a[row * h // 2:(row + 1) * h // 2, col * w // 4:(col + 1) * w // 4]
            ys, xs = np.where(cell.any(axis=1))[0], np.where(cell.any(axis=0))[0]
            out.append((int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1))
    return out


class AlignSheetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.base, self.edit, self.out = self.tmp / "base.png", self.tmp / "edit.png", self.tmp / "aligned.png"
        sheet((400, 200), (100, 100), (40, 60), (60, 140, 255, 255)).save(self.base)
        # the edit came back larger, on a taller canvas, with the figures 20% bigger
        sheet((480, 300), (120, 150), (48, 72), (220, 60, 60, 255)).save(self.edit)

    def test_the_result_has_the_base_canvas_and_the_base_figure_boxes(self):
        log = playable.run(ALIGN, self.base, self.edit, 4, 2, "--out", self.out).stdout
        self.assertEqual(playable.image_size(self.out), (400, 200))
        for got, want in zip(boxes(self.out), boxes(self.base)):
            for g, w in zip(got, want):
                self.assertAlmostEqual(g, w, delta=2)
        self.assertIn("figures scaled by 0.833", log)

    def test_a_figure_too_big_for_its_cell_is_refused(self):
        # one top-row figure came back twice as tall: at the median scale it would reach into the next row
        with Image.open(self.edit) as im:
            big = im.copy()
        d = ImageDraw.Draw(big)
        d.rectangle((60 - 24, 140 - 144, 60 + 23, 139), fill=(220, 60, 60, 255))
        big.save(self.edit)
        out = playable.run(ALIGN, self.base, self.edit, 4, 2, "--out", self.out, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("figures too big for their cell", out.stderr)
        self.assertIn("row 0 column 0", out.stderr)
        self.assertFalse(self.out.exists())

    def test_the_figures_keep_the_edit_s_look(self):
        playable.run(ALIGN, self.base, self.edit, 4, 2, "--out", self.out)
        with Image.open(self.out) as im:
            self.assertEqual(im.convert("RGBA").getpixel((50, 60))[:3], (220, 60, 60))

    def test_never_overwrites_the_edit_or_the_base(self):
        before = self.edit.read_bytes()
        for target in (self.edit, self.base):
            out = playable.run(ALIGN, self.base, self.edit, 4, 2, "--out", target, check=False)
            self.assertNotEqual(out.returncode, 0)
            self.assertIn("never overwrites its inputs", out.stdout + out.stderr)
        self.assertEqual(self.edit.read_bytes(), before)

    def test_out_is_required(self):
        out = playable.run(ALIGN, self.base, self.edit, 4, 2, check=False)
        self.assertNotEqual(out.returncode, 0)


if __name__ == "__main__":
    unittest.main()
