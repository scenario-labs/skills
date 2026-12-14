"""Put an edited sprite sheet back on the base sheet's grid.

Usage: python3 align_sheet.py <base_sheet.png> <edited_sheet.png> <cols> <rows> --out <file> [--alpha 40]

An image edit of a sheet that is cut as a fixed grid ("cut": "grid", for example frames keyed from a video) often
comes back at another canvas size, or with the figures a little smaller or shifted, and the grid then cuts through
them. This finds the figures of the edited sheet (rows and columns by the gaps between them), scales them all by
one factor so that their median height matches the base figures', and pastes each one into the base sheet's cell
with its feet where the base figure's feet are (bottom center of the opaque box). The result has the base sheet's
size, so the manifest cuts it as it cuts the base. It writes --out and never the edited file: keep the edit as
it came outside the skin's raw/ folder (for example skins/<name>/unaligned/) and write the result into raw/.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("base")
ap.add_argument("edited")
ap.add_argument("cols", type=int)
ap.add_argument("rows", type=int)
ap.add_argument("--out", required=True)
ap.add_argument("--alpha", type=int, default=40)
args = ap.parse_args()
base, edit = Image.open(args.base).convert("RGBA"), Image.open(args.edited).convert("RGBA")


def bands(profile, n):
    """n runs of True in a 1-D boolean profile: merge the closest runs, or split the longest, until there are n."""
    idx = np.where(profile)[0]
    if not len(idx):
        return None
    runs, start = [], idx[0]
    for a, b in zip(idx, idx[1:]):
        if b - a > 1:
            runs.append([start, a + 1])
            start = b
    runs.append([start, idx[-1] + 1])
    while len(runs) > n:  # merge the two runs with the smallest gap (a stray speck, a detached hat bobble)
        gaps = [runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)]
        i = int(np.argmin(gaps))
        runs[i:i + 2] = [[runs[i][0], runs[i + 1][1]]]
    while len(runs) < n:  # figures that touch: split the longest run in two
        i = int(np.argmax([b - a for a, b in runs]))
        a, b = runs[i]
        runs[i:i + 1] = [[a, (a + b) // 2], [(a + b) // 2, b]]
    return runs


def boxes(img):
    """Opaque box of every figure, row by row: [[(x0, y0, x1, y1), ...], ...]."""
    a = np.asarray(img)[..., 3] > args.alpha
    out = []
    for y0, y1 in bands(a.any(axis=1), args.rows):
        row = []
        for x0, x1 in bands(a[y0:y1].any(axis=0), args.cols):
            ys = np.where(a[y0:y1, x0:x1].any(axis=1))[0]
            row.append((x0, y0 + ys[0], x1, y0 + ys[-1] + 1))
        out.append(row)
    return out


def cell_boxes(img):
    """Opaque box inside each grid cell of the base sheet (the manifest's own cut)."""
    a = np.asarray(img)[..., 3] > args.alpha
    H, W = a.shape
    out = []
    for r in range(args.rows):
        row = []
        for c in range(args.cols):
            x0, y0 = round(c * W / args.cols), round(r * H / args.rows)
            cell = a[y0:round((r + 1) * H / args.rows), x0:round((c + 1) * W / args.cols)]
            ys, xs = np.where(cell.any(axis=1))[0], np.where(cell.any(axis=0))[0]
            row.append((x0 + xs[0], y0 + ys[0], x0 + xs[-1] + 1, y0 + ys[-1] + 1))
        out.append(row)
    return out


B, E = cell_boxes(base), boxes(edit)
k = float(np.median([(b[3] - b[1]) / (e[3] - e[1]) for rb, re in zip(B, E) for b, e in zip(rb, re)]))
out = Image.new("RGBA", base.size, (0, 0, 0, 0))
W, H = base.size
too_big = []
for r, (rb, re) in enumerate(zip(B, E)):
    for c, (b, e) in enumerate(zip(rb, re)):
        fig = edit.crop(e)
        fig = fig.resize((max(1, round(fig.width * k)), max(1, round(fig.height * k))), Image.LANCZOS)
        cx, foot = (b[0] + b[2]) / 2, b[3]
        x, y = round(cx - fig.width / 2), round(foot - fig.height)
        # a figure that does not fit its cell would spill into the next one, which the grid cut then splits
        if (x < round(c * W / args.cols) or y < round(r * H / args.rows)
                or x + fig.width > round((c + 1) * W / args.cols) or y + fig.height > round((r + 1) * H / args.rows)):
            too_big.append(f"row {r} column {c} ({fig.width}x{fig.height} px)")
            continue
        out.alpha_composite(fig, (x, y))
if too_big:
    sys.exit("figures too big for their cell once scaled, so nothing was written: " + ", ".join(too_big)
             + ". Redo the edit with every figure the same size as the others")
dst = Path(args.out)
if dst.resolve() in (Path(args.base).resolve(), Path(args.edited).resolve()):
    sys.exit("--out must be a new file: this script never overwrites its inputs")
out.save(dst)
print(f"{dst.name}: {edit.size} -> {base.size}, figures scaled by {k:.3f}")
sys.exit(0)
