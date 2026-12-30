"""Where cold air lies and where the crowns close, read from the ground's height map. numpy, scipy, Pillow.

    python hollows.py height.png --cell 0.5 --unit 0.0078125 --zero -256 [--wood wood.png] [--sea 0] [--margin 240] --out ground.json

height.png    16 bits, one sample every --cell metres; metres over the sea = pixel x --unit + --zero. An Unreal landscape of
              scale Z s: --unit s / 12800, --zero (the actor's height in metres) - 32768 x s / 12800; the numbers above are for s 100
--wood        8 bits, same size: white under closed crowns
--margin      metres of the picture, on each side, that belong to the neighbours: read, never written. Two squares whose
              pictures overlap by it agree along their common edge; without it each edge is guessed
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


def hollows(z, wood, step, margin, rule):
	"""z, wood: samples every step metres, the margin's cells included."""
	pad = math.ceil(rule["round_m"] / step)
	own = len(z) - 2 * margin
	more = max(pad - margin, 0)
	z, wood = np.pad(z, more, mode="edge"), np.pad(wood, more)
	first = margin + more
	disk = np.hypot(*np.ogrid[-pad:pad + 1, -pad:pad + 1]) <= pad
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
	a = ask.parse_args()
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json"), encoding="utf-8") as f:
		rule = json.load(f)["ground"]
	k = max(round(rule["read_m"] / a.cell), 1)
	z = np.maximum(picture(a.height, a.axes)[::k, ::k].astype(np.float32) * a.unit + a.zero, a.sea)
	if z.shape[0] != z.shape[1]:
		raise SystemExit("a square picture is wanted: cut the land in squares")
	wood = nd.uniform_filter(picture(a.wood, a.axes).astype(np.float32) / 255, k)[::k, ::k] if a.wood else np.zeros_like(z)
	out = hollows(z, wood, k * a.cell, round(a.margin / (k * a.cell)), rule)
	with open(a.out, "w", encoding="utf-8", newline="\n") as f:
		json.dump(out, f)
		f.write("\n")
	print("%d x %d every %g m: floor %.0f to %.0f m, pool %.2f and crowns %.2f on average" % (out["side"], out["side"], out["step_m"], min(out["level_m"]), max(out["level_m"]), np.mean(out["pool"]), np.mean(out["crowns"])))
	if max(out["pool"]) == 0:
		print("no hollow here: a mist needs mist.everywhere, or relief over %g m within %g m" % (rule["flat_m"], rule["round_m"]))


if __name__ == "__main__":
	main()
