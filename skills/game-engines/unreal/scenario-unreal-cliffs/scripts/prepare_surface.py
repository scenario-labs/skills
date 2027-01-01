"""Prepare a ground or rock surface for the engine: its maps, one folder a surface, become
the three textures a rock's skin is read from. A derived step: its output is rebuilt from the folder.

    python prepare_surface.py <source dir> <out dir>

Reads basecolor.png, normal.png, smoothness.png, height.png. Writes:
    basecolor.png   the colour, unchanged but for the extraction's straight lines (below)
    normal.png      tangent-space normal in Unreal's convention: the extracted map is OpenGL (green up) and carries a
                    constant tilt (its mean is not the flat normal), so the green is flipped and the mean tilt removed
    rha.png         R = roughness (1 - smoothness), G = height stretched to the full range, B = cavity (how much a
                    point sits below its surroundings, from the height), one texture for three scalar maps
    surface.json    what was measured: the height's stretch, the removed tilt, the tile's seam error, the straight
                    lines taken out of the relief ("line_removed") and the strongest one left ("line_left")
A map that is not seamless is reported in surface.json ("seam" above 1.5): the materials tile every surface.

A STRAIGHT LINE ACROSS THE TILE THAT THE RELIEF CARRIES AND THE COLOUR HARDLY SHOWS IS THE GENERATION'S, AND IS
TAKEN OUT OF EVERY MAP. The maps of a generated surface carry a crease that runs the whole tile, straight, at about
8 % of its side from an edge: a band of 60 texels where the mean of the normal's columns swings by 15 to 20 levels
of 255, the height dips by a dozen and the colour darkens by 6 (a twentieth of its tone). One tile shows nothing; a
ground that repeats the tile shows a groove every tile, straight for hundreds of metres, lit like a wheel track
when the sun crosses it (an ash ground: a line every 1.5 m, 6.7 % darker than
the ground in a view from 4 m). So: the mean of each column and of each row of the relief (the normal's two
slopes, the height) is read against the slow drift across the tile (stripe); where one stands 4.5 spreads out
(LINE_FROM) and the colour's own columns or rows move there by less than 8 % of the colour's tone (LINE_SHOWN),
that part of the mean is subtracted from every map there, the colour and the smoothness too (unline). A line the
colour shows (the joint of two boards, a course of stone: a fifth of the tone and more) is the surface's own and
stays in all of them, and so does what stands beside it. And A SURFACE MADE OF ROWS KEEPS ALL ITS LINES ALONG
THEM: where the means of the colour's columns (or rows) hold more than 12 % of the colour's own variation
(LINE_ROWS; boards, logs, thatch, courses of stone, the wind's ridges on snow: 0.15 to 0.55; a ground, a rock, a
render: 0.04 to 0.10), the straight lines are the surface's nature (the grain of a board is one, and the colour
does not darken along it) and nothing is taken out along that axis. Judged by the spreads of the colour's own
columns, the boards' joints were taken for creases: a surface of rows has a wide spread, and none of its lines
stands out of it.
Needs numpy and Pillow (system Python)."""
import json
import os
import sys

import numpy as np
from PIL import Image


def blur(a, passes):
	for _ in range(passes):
		a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5.0
	return a


def seam(a):
	"""How much the tile's opposite edges differ, against how much neighbouring rows and columns do (1 = seamless)."""
	edge = 0.5 * (np.abs(a[:, 0] - a[:, -1]).mean() + np.abs(a[0, :] - a[-1, :]).mean())
	inner = 0.5 * (np.abs(a[:, 1] - a[:, 0]).mean() + np.abs(a[1, :] - a[0, :]).mean())
	return float(edge / max(inner, 1e-6))


def smooth(profile, width):
	"""A profile around the tile (it wraps), averaged over width samples."""
	if width <= 1:
		return profile
	lap = np.concatenate([profile[-width:], profile, profile[:width]])
	return np.convolve(lap, np.ones(width) / width, "same")[width:-width]


def stripe(profile):
	"""What the means of a map's columns (or rows) hold of a straight line across the tile: each mean less the slow
	drift across the tile, and how far it stands out, in spreads of the others (a map with no line: 3 to 4 at most)."""
	count = len(profile)
	line = smooth(profile - smooth(profile, int(count * 0.147) | 1), max(count // 256, 1))
	return line, line / max(1.4826 * float(np.median(np.abs(line))), 1e-9)


LINE_FROM = 4.5
LINE_SHOWN = 0.08
LINE_ROWS = 0.12


def unline(relief, others, colour):
	"""Takes out of the maps (lists of H x W x channels arrays, changed in place: relief, the ones a line is looked
	for in; others, the ones that follow) the straight lines that cross the whole tile in the relief and that the
	colour (H x W) does not show as a line of the surface (the module's header). Returns the strongest line taken
	out and the strongest left in the relief where the colour shows none, in spreads."""
	removed, left = 0.0, 0.0
	for axis in (0, 1):
		count = colour.shape[1 - axis]
		reach = max(count // 32, 1)
		across = colour.mean(axis=axis)
		if float((across - smooth(across, int(count * 0.147) | 1)).std()) > LINE_ROWS * float(colour.std()):
			continue
		# (what the colour shows, and 1/128 of the tile on each side of it, is the surface's own)
		shown = np.abs(stripe(colour.mean(axis=axis))[0]) >= LINE_SHOWN * float(colour.mean())
		hidden = smooth(shown.astype(np.float64), 2 * max(count // 128, 1) + 1) <= 0.0
		# (a line taken out lowers the spread of the others, and a weaker one then stands out: three passes at most)
		for _ in range(3):
			seeds = np.zeros(count, dtype=bool)
			for a in relief:
				for channel in range(a.shape[2]):
					far = np.abs(stripe(a[..., channel].mean(axis=axis))[1])
					found = (far >= LINE_FROM) & hidden
					if found.any():
						removed = max(removed, float(far[found].max()))
					seeds |= found
			if not seeds.any():
				break
			# the whole crease: what stands within reach of where it stands out, faded at both ends
			weight = np.clip(smooth((smooth(seeds.astype(np.float64), 2 * reach + 1) > 0.0).astype(np.float64), reach | 1), 0.0, 1.0) * hidden
			for a in relief + others:
				for channel in range(a.shape[2]):
					line = stripe(a[..., channel].mean(axis=axis))[0] * weight
					a[..., channel] -= line[None, :] if axis == 0 else line[:, None]
		for a in relief:
			for channel in range(a.shape[2]):
				far = np.abs(stripe(a[..., channel].mean(axis=axis))[1])
				if hidden.any():
					left = max(left, float(far[hidden].max()))
	return round(removed, 1), round(left, 1)


def main():
	if len(sys.argv) != 3:
		print(__doc__)
		sys.exit(2)
	src, out = sys.argv[1], sys.argv[2]
	os.makedirs(out, exist_ok=True)
	base = np.asarray(Image.open(os.path.join(src, "basecolor.png")).convert("RGB")).astype(np.float64) / 255.0
	normal = np.asarray(Image.open(os.path.join(src, "normal.png")).convert("RGB")).astype(np.float64) / 255.0
	smooth_in = np.asarray(Image.open(os.path.join(src, "smoothness.png")).convert("L")).astype(np.float64) / 255.0
	height = np.asarray(Image.open(os.path.join(src, "height.png")).convert("L")).astype(np.float64) / 255.0

	# normal: remove the constant tilt; then the generation's straight lines, out of every map
	xy = normal[..., :2] * 2.0 - 1.0
	tilt = xy.reshape(-1, 2).mean(0)
	xy = xy - tilt
	height = height[..., None]
	smooth_map = smooth_in[..., None]
	line_removed, line_left = unline([xy, height], [base, smooth_map], base.mean(2))
	height = np.clip(height[..., 0], 0.0, 1.0)
	smooth_map = np.clip(smooth_map[..., 0], 0.0, 1.0)
	colour = np.clip(np.round(base * 255.0), 0, 255).astype(np.uint8)
	Image.fromarray(colour).save(os.path.join(out, "basecolor.png"))

	# normal: flip the green to Unreal's convention, renormalise
	xy[..., 1] = -xy[..., 1]
	z = np.sqrt(np.clip(1.0 - (xy ** 2).sum(-1), 0.04, 1.0))
	n = np.dstack([xy, z])
	n = n / np.linalg.norm(n, axis=2, keepdims=True)
	Image.fromarray(np.clip(np.round((n * 0.5 + 0.5) * 255.0), 0, 255).astype(np.uint8)).save(os.path.join(out, "normal.png"))

	# height: the range the map really uses, stretched to the whole byte
	low, high = np.percentile(height, [0.5, 99.5])
	h = np.clip((height - low) / max(high - low, 1e-4), 0.0, 1.0)
	# cavity: a point lower than its blurred surroundings is darker (pores, cracks, the gaps between pebbles)
	cavity = np.clip(0.5 + (h - blur(h, 12)) * 4.0, 0.0, 1.0)
	rough = 1.0 - smooth_map
	rha = np.dstack([rough, h, cavity])
	Image.fromarray(np.clip(np.round(rha * 255.0), 0, 255).astype(np.uint8)).save(os.path.join(out, "rha.png"))

	info = {
		"size": [int(height.shape[1]), int(height.shape[0])],
		"height_low": round(float(low), 4), "height_high": round(float(high), 4),
		"normal_tilt_removed": [round(float(tilt[0]), 4), round(float(tilt[1]), 4)],
		"roughness_mean": round(float(rough.mean()), 3),
		"basecolor_mean": [round(float(v), 3) for v in (colour.reshape(-1, 3).mean(0) / 255.0)],
		"seam": round(max(seam(colour.astype(np.float64).mean(2) / 255.0), seam(height)), 2),
		"line_removed": line_removed,
		"line_left": line_left,
	}
	with open(os.path.join(out, "surface.json"), "w", encoding="utf-8", newline="\n") as f:
		json.dump(info, f, indent=1)
	print("SURFACE OK: %s -> %s (%s)" % (src, out, json.dumps(info)))


if __name__ == "__main__":
	main()
