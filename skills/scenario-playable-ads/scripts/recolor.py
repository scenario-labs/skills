"""Change one color family of a picture to another, keeping its shading.

Usage: python3 recolor.py <in.png> <out.png> --from blue --to green [--sat 1.0] [--val 1.0] [--box x0,y0,x1,y1]
       python3 recolor.py <in.png> <out.png> --from 185-235 --to 110

A reskin often needs a side in another color: a blue cannon green, blue units red. That is a hue change, not a
new picture, so it costs no credits and cannot move a pose. Pixels whose hue lies in --from (a name or a range in
degrees) and whose saturation is above --min-sat take the hue --to (a name or degrees); their lightness and
saturation stay, times --val and --sat. Everything else (white highlights, eyes, a hat of another color, a gold
trim) is untouched; the edge of the range fades over --feather degrees so no seam shows. --box limits the change
to one object of a sheet (pixels, in the input's own size).

Names: red 0, orange 28, yellow 52, lime 85, green 120, teal 165, cyan 190, blue 210, purple 275, magenta 305,
pink 330. As --from, a name means that hue plus or minus 28 degrees.
Going to a darker color family (yellow to purple) wants --val 0.75 or so; to a lighter one (red to yellow),
--val 1.25 and --sat 0.9. Look at the result: a hue change is exact on glossy single-color toys and poor on
skin, wood and anything with many hues.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

NAMES = {"red": 0, "orange": 28, "yellow": 52, "lime": 85, "green": 120, "teal": 165, "cyan": 190, "blue": 210,
         "purple": 275, "magenta": 305, "pink": 330}
ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--from", dest="frm", required=True)
ap.add_argument("--to", required=True)
ap.add_argument("--sat", type=float, default=1.0)
ap.add_argument("--val", type=float, default=1.0)
ap.add_argument("--min-sat", type=float, default=0.22)
ap.add_argument("--feather", type=float, default=10.0)
ap.add_argument("--box", default=None)
args = ap.parse_args()
if Path(args.dst).resolve() == Path(args.src).resolve():
    sys.exit("<out> must be a new file: this script never overwrites its input")

if args.frm in NAMES:
    lo, hi = NAMES[args.frm] - 28, NAMES[args.frm] + 28
else:
    lo, hi = (float(x) for x in args.frm.split("-"))
    if hi < lo:  # a range across 0 degrees, such as 340-20 for red
        hi += 360.0
to = float(NAMES.get(args.to, args.to if args.to not in NAMES else 0)) if args.to in NAMES else float(args.to)

img = Image.open(args.src).convert("RGBA")
a = np.asarray(img, dtype=np.float32) / 255.0
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mx, mn = a[..., :3].max(-1), a[..., :3].min(-1)
d = mx - mn
m = d > 1e-6
rc, gc, bc = (mx - r) / np.where(m, d, 1), (mx - g) / np.where(m, d, 1), (mx - b) / np.where(m, d, 1)
h = np.where(mx == r, bc - gc, np.where(mx == g, 2.0 + rc - bc, 4.0 + gc - rc))
h = (h / 6.0) % 1.0 * 360.0
s = np.where(mx > 1e-6, d / np.where(mx > 1e-6, mx, 1), 0)
v = mx
# how far each hue is inside the range, on the circle; 1 inside, fading to 0 over the feather
mid, half = (lo + hi) / 2.0, (hi - lo) / 2.0
dist = np.abs((h - mid + 180.0) % 360.0 - 180.0)
w = np.clip((half + args.feather - dist) / max(args.feather, 1e-6), 0, 1)
w *= np.clip((s - args.min_sat) / 0.12, 0, 1)
if args.box:
    x0, y0, x1, y1 = (int(x) for x in args.box.split(","))
    box = np.zeros_like(w)
    box[y0:y1, x0:x1] = 1
    w *= box
# keep each pixel's offset from the middle of the source range, so shading that drifts in hue keeps drifting
nh = ((to + (h - mid + 180.0) % 360.0 - 180.0) % 360.0) / 360.0
ns, nv = np.clip(s * args.sat, 0, 1), np.clip(v * args.val, 0, 1)
i = np.floor(nh * 6.0)
f = nh * 6.0 - i
p, q, t = nv * (1 - ns), nv * (1 - ns * f), nv * (1 - ns * (1 - f))
i = i.astype(int) % 6
nr = np.choose(i, [nv, q, p, p, t, nv])
ng = np.choose(i, [t, nv, nv, q, p, p])
nb = np.choose(i, [p, p, t, nv, nv, q])
out = a.copy()
for k, c in enumerate((nr, ng, nb)):
    out[..., k] = a[..., k] * (1 - w) + c * w
Image.fromarray((out * 255.0 + 0.5).astype(np.uint8)).save(args.dst)
opaque = a[..., 3] > 0.1
changed = float(((w > 0.5) & opaque).sum()) / max(1.0, float(opaque.sum()))
print(f"{args.dst}: hue {lo:.0f}-{hi:.0f} -> {to:.0f}, {changed:.0%} of the opaque pixels changed")
sys.exit(0)
