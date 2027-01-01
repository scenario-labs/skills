"""The blotch texture: three tiling noises a material reads to break its bands (lichen colonies, stains, crusts).

    python make_blotch.py <out.png> [size=1024] [seed=7]

Red: slow, soft stains (a few across the tile). Green: colonies, a dozen across the tile, with ragged edges.
Blue: speckles, a hundred across the tile. Each channel is made in the frequency domain, so it tiles exactly, and is
then spread evenly over 0..1: a material that keeps "green above 0.8" covers a fifth of the surface, whatever the seed.
One picture for every rock: living_rock_pictures.py asks for it.
"""
import os
import sys

import numpy as np
from PIL import Image


def noise(size, seed, slope, low, high):
	"""A tiling noise whose spectrum falls as frequency ** -slope between low and high cycles per tile, spread evenly
	over 0..1."""
	rng = np.random.default_rng(seed)
	f = np.fft.fftfreq(size) * size
	fx, fy = np.meshgrid(f, f)
	r = np.hypot(fx, fy)
	amplitude = np.where((r >= low) & (r <= high), np.maximum(r, 1.0) ** -slope, 0.0)
	field = np.real(np.fft.ifft2(amplitude * np.exp(2j * np.pi * rng.random((size, size)))))
	order = np.argsort(field, axis=None)
	even = np.empty(size * size, dtype=np.float64)
	even[order] = np.linspace(0.0, 1.0, size * size)
	return even.reshape(size, size)


def main():
	out = sys.argv[1]
	size = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
	seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
	stains = noise(size, seed, 2.2, 1.0, size / 2.0)
	colonies = noise(size, seed + 1, 1.5, 5.0, size / 2.0)
	speckles = noise(size, seed + 2, 0.4, 40.0, 220.0)
	image = np.stack([stains, colonies, speckles], axis=-1)
	os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
	Image.fromarray(np.round(image * 255.0).astype(np.uint8)).save(out)
	print("BLOTCH %s %d px seed %d" % (out, size, seed))


if __name__ == "__main__":
	main()
