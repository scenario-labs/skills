"""Where cold air lies and where the crowns close, read from the ground's height map. numpy, scipy, Pillow.

    python hollows.py height.png --cell 0.5 --unit 0.0078125 --zero -256 [--wood wood.png] [--sea 0] [--margin 420] --out ground.json [--overwrite]

height.png    16 bits, one sample every --cell metres; metres over the sea = pixel x --unit + --zero. An Unreal landscape of
              scale Z s: --unit s / 12800, --zero (the actor's height in metres) - 32768 x s / 12800; the numbers above are for s 100
--wood        8 bits, same size: white under closed crowns
--margin      metres of the picture, on each side, that belong to the neighbours: read, never written. Two squares whose
              pictures overlap by it agree along their common edge. The reading goes past round_m by its softening: 420 is
              enough with the numbers of rules.json, and less than the reading needs is refused, with the number. Left out:
              a square alone, whose edges are guessed
--overwrite   write over a file that stands at --out: without it, that is refused
--axes        xy when a picture's columns run along X (an Unreal export), yx when its rows do

Out: a coarse grid, rows along X, each along Y, first to last on the square's edges. level_m: the floor cold air lies on.
pool: 0 to 1, how much of a hollow it is. ground_m: the ground, its small forms smoothed out. crowns: 0 to 1.
The numbers of the reading are "ground" in rules.json: references/mist-and-relief.md says why."""
import argparse
import json
import math
import os

import numpy as np
from PIL import Image
from scipy import ndimage as nd

Image.MAX_IMAGE_PIXELS = None


def picture(path, axes):
	with Image.open(path) as im:
		a = np.array(im)
	return a.T if axes == "xy" else a


def reach(rule, step):
	"""Samples read past a spot: the disk of the floor, then its softening (scipy's Gaussian ends at 4 sigma), and one more."""
	return math.ceil(rule["round_m"] / step) + int(4 * rule["soften_m"] / step + 0.5) + 1


def every_cells(wide, near):
	"""Cells from a sample to the next: the number nearest to `near` that divides the square's width, so that both its edges are read."""
	fits = [k for k in range(max(math.ceil(near / 2), 1), max(int(near * 2), 1) + 1) if wide > 0 and wide % k == 0]
	if not fits:
		raise SystemExit("the square is %d cells wide without its margins, and no step of %g to %g cells divides it: its far edge would not be read. Give squares of another width (a power of two is easy)" % (wide, max(math.ceil(near / 2), 1), max(int(near * 2), 1)))
	return min(fits, key=lambda k: abs(k - near))


def hollows(z, wood, step, margin, rule):
	"""z, wood: samples every step metres, the margin's cells included."""
	pad, far = reach(rule, step), math.ceil(rule["round_m"] / step)
	own = len(z) - 2 * margin
	more = max(pad - margin, 0)
	z, wood = np.pad(z, more, mode="edge"), np.pad(wood, more)
	first = margin + more
	disk = np.hypot(*np.ogrid[-far:far + 1, -far:far + 1]) <= far
	soft, fine = rule["soften_m"] / step, rule["crowns_soften_m"] / step
	low = nd.gaussian_filter(nd.percentile_filter(z, rule["floor_share"], footprint=disk, mode="nearest"), soft)
	high = nd.gaussian_filter(nd.percentile_filter(z, 100 - rule["floor_share"], footprint=disk, mode="nearest"), soft)
	pool = np.clip((high - low - rule["flat_m"]) / (rule["deep_m"] - rule["flat_m"]), 0, 1)
	every = max(round(min(rule["said_m"], (own - 1) * step / 8) / step), 1)
	while (own - 1) % every:
		every -= 1

	def said(v, digits):
		return [round(float(x), digits) for x in v[first:first + own:every, first:first + own:every].ravel()]
	return {
		"side": (own - 1) // every + 1, "step_m": every * step,
		"level_m": said(low, 1), "pool": said(pool, 2), "ground_m": said(nd.gaussian_filter(z, fine), 1), "crowns": said(nd.gaussian_filter(wood, fine), 2),
	}


def main():
	ask = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	ask.add_argument("height")
	ask.add_argument("--cell", type=float, required=True)
	ask.add_argument("--unit", type=float, required=True)
	ask.add_argument("--zero", type=float, required=True)
	ask.add_argument("--wood")
	ask.add_argument("--sea", type=float, default=0.0)
	ask.add_argument("--margin", type=float, default=0.0)
	ask.add_argument("--axes", choices=("xy", "yx"), default="xy")
	ask.add_argument("--out", required=True)
	ask.add_argument("--overwrite", action="store_true")
	a = ask.parse_args()
	if os.path.exists(a.out) and not a.overwrite:
		raise SystemExit("%s exists: name another file, or say --overwrite" % a.out)
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json"), encoding="utf-8") as f:
		rule = json.load(f)["ground"]
	beside, high = round(a.margin / a.cell), picture(a.height, a.axes)
	if high.ndim != 2 or high.shape[0] != high.shape[1]:
		raise SystemExit("a square picture of one channel is wanted: cut the land in squares")
	k = every_cells(high.shape[0] - 1 - 2 * beside, rule["read_m"] / a.cell)
	wanted = reach(rule, k * a.cell)
	if a.margin and beside // k < wanted:
		raise SystemExit("--margin %g is too little: an edge reads %g m of the neighbours. Give the picture that much, or leave --margin out for a square alone" % (a.margin, wanted * k * a.cell))
	# the samples are counted from the square's own edge, which its neighbour counts from too
	first = beside % k
	z = np.maximum(high[first::k, first::k].astype(np.float32) * a.unit + a.zero, a.sea)
	wood = nd.uniform_filter(picture(a.wood, a.axes).astype(np.float32) / 255, k)[first::k, first::k] if a.wood else np.zeros_like(z)
	out = hollows(z, wood, k * a.cell, beside // k, rule)
	with open(a.out, "w" if a.overwrite else "x", encoding="utf-8", newline="\n") as f:
		json.dump(out, f)
		f.write("\n")
	print("%d x %d every %g m: floor %.0f to %.0f m, pool %.2f and crowns %.2f on average" % (out["side"], out["side"], out["step_m"], min(out["level_m"]), max(out["level_m"]), np.mean(out["pool"]), np.mean(out["crowns"])))
	if max(out["pool"]) == 0:
		print("no hollow here: a mist needs mist.everywhere, or relief over %g m within %g m" % (rule["flat_m"], rule["round_m"]))


if __name__ == "__main__":
	main()
