"""The colour of the light in a picture, in linear light. numpy, Pillow.

    python read_light.py shot.png [more.png ...] [--box 0.33,0.33,0.67,0.45]

--box    left, top, right, bottom, in shares of the picture. Unsaid: the middle, just over a level horizon, where a mist is read
Printed, a picture: the mean of the whole (0 to 255); in the box, red over blue, and green over the two (under 1 is violet).
What the figures mean: references/judging.md. They are read after the engine's tone curve: compare pictures of one exposure."""
import argparse

import numpy as np
from PIL import Image


def linear(a):
	a = a / 255
	return np.where(a > 0.04045, ((a + 0.055) / 1.055) ** 2.4, a / 12.92)


def main():
	ask = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	ask.add_argument("pictures", nargs="+")
	ask.add_argument("--box", default="0.33,0.33,0.67,0.45")
	a = ask.parse_args()
	try:
		left, top, right, bottom = (float(x) for x in a.box.split(","))
	except ValueError:
		raise SystemExit("--box wants four numbers: left,top,right,bottom")
	if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
		raise SystemExit("--box %s: shares of the picture are wanted, 0 to 1, left before right and top before bottom" % a.box)
	for path in a.pictures:
		with Image.open(path) as im:
			seen = np.asarray(im.convert("RGB"), dtype=np.float64)
		high, wide = seen.shape[:2]
		box = seen[int(top * high):int(bottom * high), int(left * wide):int(right * wide)]
		if not box.size:
			raise SystemExit("%s: the box %s holds no pixel of %d x %d" % (path, a.box, wide, high))
		r, g, b = linear(box).mean(axis=(0, 1))
		print("%s  mean %.0f %.0f %.0f  in the box: red over blue %.2f, green over the two %.2f" % (path, *seen.mean(axis=(0, 1)), r / max(b, 1e-6), g / max((r * b) ** 0.5, 1e-6)))


if __name__ == "__main__":
	main()
