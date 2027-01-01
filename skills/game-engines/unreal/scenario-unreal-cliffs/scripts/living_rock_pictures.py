"""The pictures the matter of a rock wall asks (unreal/living_rock.py), from photographs of that rock and a few numbers. No generation, and a second run gives the same bytes.

	python living_rock_pictures.py <rock.json> <out folder> [only,names] [--photographs <folder>]		(system Python: numpy, scipy, Pillow; about 40 s and 3 GB)

TAKES		<rock.json>, the one file of a rock (unreal/rocks/*.json), of which it reads three words. A rock is a file: no line here knows its name.
	"photographs"	{"wall": <a blank wall, some 12 m wide>, "wall_relief": <the same or another, whose relief is lit; "wall" when not said>, "fracture": <a break, 2 to 3 m>, "skin": <even stone, 1.3 to 2 m>,
				"slope": {"coarse", "fine", "earth"}: the broken stone and the earth of the slopes under it, when they are wanted}
			each a folder of --photographs (or "photographs", beside the rock's file) with basecolor.png, and height.png, normal.png (green up), smoothness.png when they are known. A height that is missing is
			summed from the normal map when there is one (a model that reads a photograph's normals gives it: summed()); what is missing beside is read from the colour's light, which is good for a grain and dough for anything wide. A photograph that does not tile is faded into itself, and said.
	"take_out"	what is no colour of the stone and goes out of the photographs, each nothing when it is not said (TAKE_OUT): "shadow_px", the tallest level shadow that a bed or a leaf draws (the mesh has its own),
				with "shadow_most", the most it is lifted, and "shadow_share"; "veins", pale lines that would come back every tile; "even_px", light that changes over more than so many pixels (a sun on one side, a
				band that the material will draw itself); "fracture_px", what is wider than so many in the breaks; "ochre", from how far off its own grey a stain begins and is whole: raise both for a red rock, whose
				every face is far from grey
	"bring_out"	what of the wall's photograph speaks louder than it was taken, each nothing when it is not said (BRING_OUT): a wall photographed in flat light has a third of the contrast that the same stone has in the sun, and
				is a smear at 15 m. "grain_px", what is finer goes out of its relief: seen from afar it is fur; "to_px", the widest mark that is brought out (chips, lips, cracks, films: wider ones would say the tile);
				"colour", "relief", how many times; "lips", 0 to 1, how dark it is under a lip and in a crack of its own relief: an edge as sharp as the picture's pixel
	"life"		what grows on it (LIFE): "shells", pits and prints of a limestone in the breaks; "orange", "pale": [how many colonies, their least and largest size in pixels, how few are large, how ragged]
WRITES		wall.png		the wall as a colour alone				wall_n.png	its relief, green up (the material turns it)
			fracture.png	R ochre in the cracks, G the light of the grain round 0.5, B cavities	fracture_n.png	its relief, the engine's convention
			lichen.png		R where an orange lichen starts, G where a pale crust starts (each spread evenly over 0 to 1: the share asked is the share covered), B the crackle of a crust. One for all rocks
			skin_basecolor.png, skin_normal.png, skin_rha.png	(prepare_surface.py)		blotch.png	three even noises (make_blotch.py), one for all rocks
			slope_<name>_basecolor.png, _normal.png, _rha.png	of each surface of the slopes
			wall_height.png	only when the wall has a normal map and no height: its relief for the cutter ("broad.of"), and "wall_deep_m" in pictures.json, how deep it is (its "deep_m")
			pictures.json	the mean colours, in linear light, that the material divides by"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, grey_closing, grey_dilation, grey_opening, map_coordinates
from scipy.spatial import cKDTree

N = 2048
TAKE_OUT = {"shadow_px": 0, "shadow_most": 5, "shadow_share": 0.8, "veins": False, "even_px": 0, "fracture_px": 30, "ochre": [0.10, 0.52]}
BRING_OUT = {"grain_px": 0, "to_px": 100, "colour": 1.0, "relief": 1.0, "lips": 0.0}
LIFE = {"shells": False, "orange": [3800, 5, 44, 2.2, 4], "pale": [2200, 10, 105, 1.7, 7]}
HERE = os.path.dirname(os.path.abspath(__file__))


def photo(folder, file="basecolor.png"):
	"""One map of a photograph, 0 to 1, N on a side."""
	im = Image.open(folder + "/" + file).convert("RGB" if file != "height.png" else "F")
	im = np.asarray(im if im.size == (N, N) else im.resize((N, N), Image.LANCZOS), np.float32)
	if file == "height.png":
		return (im - im.min()) / max(im.max() - im.min(), 1e-6)
	return im / 255.0


def maps_of(folder):
	"""Colour, height, normal (green up) and smoothness of a photograph's folder: read, or made from the colour's light where there is none; tiled."""
	rgb = photo(folder)
	has = lambda file: os.path.exists(folder + "/" + file)
	if has("height.png"):
		high = photo(folder, "height.png")
	elif has("normal.png"):
		high, _, turned = summed(photo(folder, "normal.png"), rgb, os.path.basename(folder))
	else:
		lum = rgb @ np.array((0.3, 0.59, 0.11), np.float32)
		high = soft(lum, 1.0) - soft(lum, 60)
		high = np.clip(0.5 + high / max(6 * float(high.std()), 1e-6), 0, 1)
	if has("normal.png"):
		normal = photo(folder, "normal.png") if has("height.png") else turned
	else:
		dx, dy = ((np.roll(high, -1, a) - np.roll(high, 1, a)) * 6 for a in (1, 0))
		normal = np.stack((-dx, dy, np.ones_like(dx)), -1)
		normal = normal / np.linalg.norm(normal, axis=-1, keepdims=True) * 0.5 + 0.5
	smooth = photo(folder, "smoothness.png") if has("smoothness.png") else np.repeat(0.25 + 0.2 * high[:, :, None], 3, 2)
	light = rgb.mean(2)
	jump = 0.5 * (np.abs(light[:, 0] - light[:, -1]).mean() + np.abs(light[0] - light[-1]).mean()) / max(0.5 * (np.abs(light[:, 1] - light[:, 0]).mean() + np.abs(light[1] - light[0]).mean()), 1e-6)
	if jump > 3.0:
		ramp = np.minimum(np.arange(N), np.arange(N)[::-1]) / (0.14 * N)
		inside = step(0, 1, np.minimum(ramp[:, None], ramp[None, :]).astype(np.float32))[:, :, None]
		rgb, high3, normal, smooth = (a * inside + np.roll(a, (N // 2, N // 2), (0, 1)) * (1 - inside) for a in (rgb, high[:, :, None], normal, smooth))
		high = high3[:, :, 0]
		print("%s: does not tile (its edges differ %.1f times as much as two neighbours): faded into itself" % (os.path.basename(folder), jump))
	return rgb, high, normal, smooth


def summed(normal, rgb, name, widest=0.2, steps=0.0):
	"""The height that a normal map is the slope of, 0 to 1, how deep it is in widths of the picture, and the map itself set level: its slopes summed by a Fourier sum, so that it tiles. A height read from the colour takes a pale streak of water
	for a rib; this one has nothing of the streaks in it. widest: swellings longer than this share of the picture go out, they are the mass's own; steps: the length, in the same shares, that speaks loudest (0: none).
	Which way the green looks is asked of the light: what faces up is the brighter in a true photograph, whatever a model says of its normal map."""
	n = normal * 2 - 1
	n[:, :, :2] -= n[:, :, :2].mean((0, 1))
	light = rgb.mean(2)
	light = light - soft(light, 40)
	told = float(np.corrcoef(light[::4, ::4].ravel(), n[::4, ::4, 1].ravel())[0, 1])
	z = np.maximum(n[:, :, 2], 0.2)
	right, up = -n[:, :, 0] / z, (n[:, :, 1] if told > -0.2 else -n[:, :, 1]) / z
	f = np.fft.fftfreq(N) * 2 * np.pi * N
	fx, fy = np.meshgrid(f, f)
	k2 = fx ** 2 + fy ** 2
	k2[0, 0] = 1
	sums = (-1j * fx * np.fft.fft2(right) - 1j * fy * np.fft.fft2(up)) / k2
	sums[0, 0] = 0
	sums *= 1 - np.exp(-k2 * (widest / (2 * np.pi)) ** 2)
	if steps:
		sums *= np.clip(np.sqrt(k2) * steps / (2 * np.pi), 0.15, 1.6) ** 0.7
	high = np.fft.ifft2(sums).real.astype(np.float32)
	low, top = np.percentile(high, (0.2, 99.8))
	deep = float(np.percentile(high, 98) - np.percentile(high, 2))
	print("%s: its height summed from its normal map, green %s (the light follows it by %.2f), %.4f of its width deep" % (name, "up" if told > 0.2 else "down, turned" if told < -0.2 else "taken as up, the light does not say", told, deep))
	even_ = np.stack((n[:, :, 0], n[:, :, 1] if told > -0.2 else -n[:, :, 1], z), -1)		# (a model's normals lean all one way by a few degrees: gone with their mean, the green up)
	return np.clip((high - low) / max(float(top - low), 1e-9), 0, 1), deep, even_ / np.linalg.norm(even_, axis=-1, keepdims=True) * 0.5 + 0.5


def soft(a, s):
	return gaussian_filter(a, s, mode="wrap")


def even(a):
	"""The same field, its values spread evenly over 0 to 1."""
	order = np.argsort(a, axis=None, kind="stable")
	out = np.empty(a.size, np.float32)
	out[order] = np.linspace(0, 1, a.size, dtype=np.float32)
	return out.reshape(a.shape)


def noise(seed, size, tall=1.0, octaves=4):
	"""Noise that tiles: size and size * tall in pixels, its grains; mean 0, spread 1."""
	rng = np.random.default_rng(seed)
	fy, fx = np.meshgrid(np.fft.fftfreq(N), np.fft.rfftfreq(N), indexing="ij")
	out = np.zeros((N, N), np.float32)
	for o in range(octaves):
		s = size / 2 ** o
		keep = np.exp(-0.5 * ((fx * s * 2.2) ** 2 + (fy * s * tall * 2.2) ** 2))
		one = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((N, N))) * keep, (N, N))
		out += (one / one.std()).astype(np.float32) * 0.55 ** o
	return out / out.std()


def step(a, b, x):
	x = np.clip((x - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)


GY, GX = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32), indexing="ij")


def moved(field, dx, dy):
	return map_coordinates(field, [GY + dy, GX + dx], order=1, mode="grid-wrap").astype(np.float32)


def nearest(points, k, dx=0, dy=0):
	tree = cKDTree(points, boxsize=N)
	return tree.query(np.stack(((GX + dx) % N, (GY + dy) % N), -1).reshape(-1, 2), k=k, workers=-1)


def ochre_of(rgb, ends):
	"""How far a point of a photographed rock is from its own grey, toward ochre: 0 to 1."""
	lum = rgb @ np.array((0.3, 0.59, 0.11), np.float32) + 0.02
	return step(*ends, (rgb[:, :, 0] - rgb[:, :, 2]) / lum)


def wall_colour(rgb, take):
	"""The photograph of a wall as a colour alone: what TAKE_OUT names goes, its runs, its rust, its film and its crusts stay as they are."""
	luma = np.array((0.3, 0.59, 0.11), np.float32)
	if take["shadow_px"]:
		# (dark, up and down no more than a hand or two: a shadow under a bed or a leaf; a run is thin the other way and stays)
		lum = rgb @ luma + 0.02
		open_ = grey_closing(soft(lum, 1.0), size=(take["shadow_px"], 1), mode="wrap")
		lift = np.clip(soft(open_, 2.5) / np.maximum(soft(lum, 1.0), 0.03), 1, take["shadow_most"]) ** take["shadow_share"]
		rgb = rgb * lift[:, :, None]
	if take["even_px"]:
		lum = rgb @ luma + 0.02
		rgb = rgb * (float(lum.mean()) / np.maximum(soft(lum, take["even_px"]), 0.03))[:, :, None]
	return without_veins(rgb, luma) if take["veins"] else rgb


def brought_out(rgb, normal, out):
	"""The wall's colour and its relief with what BRING_OUT names made louder: the same marks at the same places, never a sharper picture than was taken."""
	n = normal * 2 - 1
	z = np.maximum(n[:, :, 2], 0.2)
	sx, sy = -n[:, :, 0] / z, n[:, :, 1] / z		# (green up: the slope down the picture is its own sign)
	fine = out["grain_px"] / 4.0
	sx, sy = ((soft(a, fine) if fine else a) - soft(a, 2.0 * out["to_px"]) for a in (sx, sy))
	if out["lips"]:
		# (the height in pixels, summed again from its slopes; then how much stone stands over a point within a hand, as a share of the way to it: what the sky does not see)
		f = np.fft.fftfreq(N) * 2 * np.pi
		fx, fy = np.meshgrid(f, f)
		k2 = fx ** 2 + fy ** 2
		k2[0, 0] = 1
		tall = np.fft.ifft2((-1j * fx * np.fft.fft2(sx) - 1j * fy * np.fft.fft2(sy)) / k2).real.astype(np.float32) * out["relief"]
		over = np.zeros_like(tall)
		for k in (1, 2, 3, 4, 6, 8, 11):
			for side in (-k // 2, 0, k // 2):
				over += np.clip((np.roll(tall, (k, side), (0, 1)) - tall) / k - 0.12, 0, 1.2) / 21.0
		most = np.percentile(over, 99.5)
		over = np.clip(over / most if most > 0 else over, 0, 1)		# (a flat wall has no lip: nothing over nothing was no number, and black)
		print("wall: %.1f %% of it under a lip or in a crack" % (100 * float((over > 0.3).mean())))
	lum = np.log(rgb @ np.array((0.3, 0.59, 0.11), np.float32) + 0.02)
	band = soft(lum, 1.0) - soft(lum, out["to_px"])
	rgb = rgb * np.exp((out["colour"] - 1.0) * band)[:, :, None]
	if out["lips"]:
		rgb = rgb * (1 - out["lips"] * over)[:, :, None]
	sx, sy = sx * out["relief"], sy * out["relief"]
	lean = np.sqrt(1 + (np.hypot(sx, sy) / 1.2) ** 2)		# (the steepest are held under 50 degrees)
	n = np.stack((-sx / lean, sy / lean, np.ones_like(sx)), -1)
	return np.clip(rgb, 0, 1), n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5


def without_veins(rgb, luma):
	"""Its quartz veins nearly gone: one that comes back every tile is the first thing an eye finds from afar."""
	# a vein: pale, without a hue, thin up and down and long across (a crust is as pale but round: it is thin neither way)
	lum = rgb @ luma + 0.02
	even_ = soft(lum, 1.2)
	proud = np.clip(even_ / np.maximum(grey_opening(even_, size=(27, 1), mode="wrap"), 0.03) - 1.12, 0, 1)
	pale = 1 - step(0.12, 0.3, np.abs(rgb[:, :, 0] - rgb[:, :, 2]) / lum)
	long_ = grey_opening(step(0.05, 0.3, proud) * pale, size=(1, 13), mode="wrap")
	vein = np.clip(soft(grey_dilation(long_, size=(7, 7), mode="wrap"), 1.5), 0, 1)
	under = soft(grey_opening(even_, size=(31, 1), mode="wrap"), 2) * 1.12
	rgb = rgb * (1 + vein * (np.minimum(under / np.maximum(even_, 0.03), 1) - 1))[:, :, None]
	print("wall: veins on %.1f %% of it" % (100 * float((vein > 0.3).mean())))
	return rgb


def relief():
	"""The height of the grain in pixels of its own size, and its prints."""
	rng = np.random.default_rng(77)
	h = np.zeros((N, N), np.float32)
	# pits where water dissolved it, gathered
	gather = step(-0.1, 1.2, noise(31, 260))
	for count, least, most, deep in ((900, 4, 11, 0.55), (5200, 1.6, 4, 0.6)):
		at = rng.random((count * 3, 2)) * N
		at = at[rng.random(len(at)) < gather[at[:, 1].astype(int), at[:, 0].astype(int)]]
		size = least + (most - least) * rng.random(len(at)) ** 2.5
		far, who = nearest(at, 2, 1.6 * noise(33, 9)[:, :], 1.6 * noise(34, 9))
		for k in range(2):
			hole = 1 - step(0.55, 1.05, far[:, k] / size[who[:, k]])
			h = np.minimum(h, -(deep * size[who[:, k]] * hole).reshape(N, N))
	# shells cut by the break: thin crescents that stand out; stems of sea lilies: small rings
	for n in range(130):
		cx, cy, r, turn = rng.random() * N, rng.random() * N, rng.uniform(6, 20), rng.uniform(0, 6.28)
		if gather[int(cy), int(cx)] > 0.55 and n % 3:
			continue
		w = int(r * 1.6) + 4
		ys, xs = np.mgrid[-w:w + 1, -w:w + 1].astype(np.float32)
		u, v = xs * np.cos(turn) + ys * np.sin(turn), -xs * np.sin(turn) + ys * np.cos(turn)
		if n % 4:
			d = np.abs(np.hypot(u, v * rng.uniform(1.2, 2.2)) - r)
			mark = np.exp(-(d / 1.3) ** 2) * step(-0.25, 0.35, (v if n % 2 else u) / r) * 1.5
		else:
			d = np.hypot(u, v) / (r * 0.35)
			mark = 1.3 * np.exp(-((d - 0.8) / 0.22) ** 2) - 0.8 * np.exp(-(d / 0.3) ** 2)
		yy, xx = (np.arange(-w, w + 1) + int(cy)) % N, (np.arange(-w, w + 1) + int(cx)) % N
		h[np.ix_(yy, xx)] += mark
	# crystals: a grit of the size of a pixel or two
	h += 0.22 * noise(41, 2.2, 1, 2) * (0.5 + 0.5 * step(-1, 1, noise(42, 120)))
	return h


def fracture(rgb, high, normal, wide, shells, ochre=TAKE_OUT["ochre"]):
	"""The small breaks: R the ochre held in the cracks, G the light of the grain round its mean, B the cavities; and their relief, nothing wider than twice `wide` pixels in it
	(at 90, 20 cm of a tile of 2.3 m, two round scars side by side were known again every 2.3 m; 30 is a hollow of 13 cm). normal: OpenGL's, green up. shells: pits and prints of a limestone."""
	lum = rgb @ np.array((0.3, 0.59, 0.11), np.float32)
	own = relief() if shells else 0.35 * noise(43, 2.4, 0.5, 2) * (0.4 + 0.6 * step(-1, 1, noise(44, 160)))		# (no shell and no pit in a slate: the grit of its leaf)
	grain = lum / np.maximum(soft(lum, min(55, wide)), 0.05) - 1
	light = np.clip(0.5 + 0.95 * grain + 0.03 * np.clip(own, -2, 2), 0, 1)
	sunk = np.clip((soft(high, 9) - high) * 9, 0, 1) + np.clip(-grain * 2.2 - 0.25, 0, 1) + np.clip(-own * 0.16, 0, 0.8)
	n = normal * 2 - 1
	z = np.maximum(n[:, :, 2], 0.2)
	sx, sy = -n[:, :, 0] / z, n[:, :, 1] / z		# (OpenGL's green, up: the slope down the picture is its own sign)
	sx, sy = sx - soft(sx, wide), sy - soft(sy, wide)
	if wide < 90:		# (what stands out of the rest is what is known again: the steep are brought near the others)
		lean = np.hypot(sx, sy)
		sx, sy = (a / (1 + soft(lean, 12) / 0.35) for a in (sx, sy))
	dx, dy = (np.roll(own, -1, 1) - np.roll(own, 1, 1)) / 2, (np.roll(own, -1, 0) - np.roll(own, 1, 0)) / 2
	sx, sy = sx + 0.75 * dx, sy + 0.75 * dy
	n = np.stack((-sx, -sy, np.ones_like(sx)), -1)
	n /= np.linalg.norm(n, axis=-1, keepdims=True)
	return np.stack((ochre_of(rgb, ochre), light, 1 - np.clip(sunk, 0, 1)), -1), n * 0.5 + 0.5


def lichen(life=LIFE):
	rng = np.random.default_rng(5)

	def crusts(seed, count, least, most, power, ragged):
		"""Colonies that grow from their middle, lobed at the edge, in company: how near its middle a point stands."""
		company = noise(seed, 330, 1, 3)
		at = rng.random((count * 4, 2)) * N
		at = at[rng.random(len(at)) < step(-0.6, 1.6, company[at[:, 1].astype(int), at[:, 0].astype(int)])][:count]
		size = least * (most / least) ** (rng.random(len(at)) ** power)
		far, who = nearest(at, 7, ragged * noise(seed + 1, 26) + 0.35 * ragged * noise(seed + 2, 7), ragged * noise(seed + 3, 26) + 0.35 * ragged * noise(seed + 4, 7))
		return (1.25 - far / size[who]).max(1).reshape(N, N).astype(np.float32) + 0.045 * noise(seed + 5, 5, 1, 2) + 0.03 * company

	orange = crusts(51, *life["orange"])
	pale = crusts(61, *life["pale"])
	at = rng.random((60000, 2)) * N
	far, _ = nearest(at, 2, 1.2 * noise(71, 6), 1.2 * noise(72, 6))
	crackle = step(0.2, 2.0, far[:, 1] - far[:, 0]).reshape(N, N)
	return np.stack((even(orange), even(pale), 0.25 + 0.75 * crackle * (0.8 + 0.2 * step(-1, 1, noise(73, 14)))), -1)


def linear_mean(rgb):
	"""The mean colour as the engine's sampler hands it over: of the pixels each brought to linear light, never of their bytes (11 to 20 % low on dark stones)."""
	rgb = np.asarray(rgb, np.float64)
	return np.where(rgb > 0.04045, ((np.clip(rgb, 0, 1) + 0.055) / 1.055) ** 2.4, rgb / 12.92).reshape(-1, 3).mean(0)


def write(image, path):
	Image.fromarray((np.clip(image, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path)
	print(os.path.basename(path), "mean", image.reshape(-1, 3).mean(0).round(3), "spread", image.reshape(-1, 3).std(0).round(3))


def skin(folder, out, name_="skin"):
	"""The three textures of a surface, by prepare_surface.py, and its mean colour: a folder with a map missing is filled in a folder of its own first."""
	work = tempfile.mkdtemp(prefix="_%s_" % name_, dir=out).replace("\\", "/")		# (its own, and the only one it removes)
	if not all(os.path.exists("%s/%s.png" % (folder, name)) for name in ("height", "normal", "smoothness")):
		made = work + "/skin"
		os.makedirs(made)
		for name, image in zip(("basecolor", "height", "normal", "smoothness"), maps_of(folder)):
			Image.fromarray((np.clip(image, 0, 1) * 255 + 0.5).astype(np.uint8)).save("%s/%s.png" % (made, name))
		folder = made
	subprocess.run([sys.executable, HERE + "/prepare_surface.py", folder, work + "/out"], check=True)
	for name in ("basecolor", "normal", "rha"):
		os.replace("%s/out/%s.png" % (work, name), "%s/%s_%s.png" % (out, name_, name))
	shutil.rmtree(work, ignore_errors=True)
	return [round(float(v), 5) for v in linear_mean(np.asarray(Image.open("%s/%s_basecolor.png" % (out, name_)).convert("RGB")) / 255.0)]


def main():
	args = sys.argv[1:]
	root = args.pop(args.index("--photographs") + 1) if "--photographs" in args else None
	args = [a for a in args if a != "--photographs"]
	if len(args) < 2:
		sys.exit(__doc__)
	with open(args[0], encoding="utf-8") as f:
		said = json.load(f)
	shown, take, life = said.get("photographs", {}), dict(TAKE_OUT, **said.get("take_out", {})), dict(LIFE, **said.get("life", {}))
	out_loud = dict(BRING_OUT, **said.get("bring_out", {}))
	unknown = (set(shown) - {"doc", "wall", "wall_relief", "fracture", "skin", "slope"}) | ((set(take) - set(TAKE_OUT)) | (set(life) - set(LIFE)) | (set(out_loud) - set(BRING_OUT))) - {"doc"}
	if unknown or not {"wall", "fracture", "skin"} <= set(shown):
		sys.exit("%s: %s" % (args[0], "unknown words %s" % sorted(unknown) if unknown else '"photographs" names a wall, a fracture and a skin'))
	root = root or os.path.join(os.path.dirname(os.path.abspath(args[0])), "photographs")
	at = lambda name: os.path.normpath(os.path.join(os.path.abspath(root), name)).replace("\\", "/")
	out = os.path.abspath(args[1]).replace("\\", "/")
	only = args[2].split(",") if len(args) > 2 else ("wall", "fracture", "lichen", "skin", "blotch", "slope")
	os.makedirs(out, exist_ok=True)
	means = {}
	if os.path.exists(out + "/pictures.json"):
		with open(out + "/pictures.json", encoding="utf-8") as f:
			means = json.load(f)
	if "wall" in only:
		rgb, _, normal, _ = maps_of(at(shown["wall"]))
		rgb = wall_colour(rgb, take)
		if "bring_out" in said:
			rgb, normal = brought_out(rgb, normal, out_loud)
		write(rgb, out + "/wall.png")
		means["wall_mean"] = [round(float(v), 4) for v in linear_mean(rgb)]
		lit = at(shown.get("wall_relief", shown["wall"]))
		if os.path.exists(lit + "/normal.png") and not os.path.exists(lit + "/height.png"):
			# (for whoever cuts the mesh too: the middle relief of a true wall, steps of a hand to an arm louder than its swells)
			high, deep, _ = summed(photo(lit, "normal.png"), photo(lit), os.path.basename(lit), steps=0.033)
			Image.fromarray((high * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(out + "/wall_height.png")
			means["wall_deep_m"] = round(deep * said.get("surface", {}).get("living", {}).get("wall_m", 12.0), 3)
		write(maps_of(at(shown["wall_relief"]))[2] if "wall_relief" in shown else normal, out + "/wall_n.png")
	if "fracture" in only:
		rgb, high, normal, _ = maps_of(at(shown["fracture"]))
		for name, image in zip(("fracture", "fracture_n"), fracture(rgb, high, normal, take["fracture_px"], life["shells"], take["ochre"])):
			write(image, "%s/%s.png" % (out, name))
	if "lichen" in only:
		write(lichen(life), out + "/lichen.png")
	if "skin" in only:
		means["skin_mean"] = skin(at(shown["skin"]), out)
	for name in sorted(shown.get("slope", {})) if "slope" in only else ():
		means["slope_%s_mean" % name] = skin(at(shown["slope"][name]), out, "slope_" + name)
	if "blotch" in only:
		subprocess.run([sys.executable, HERE + "/make_blotch.py", out + "/blotch.png"], check=True)
	with open(out + "/pictures.json", "w", encoding="utf-8", newline="\n") as f:
		json.dump(means, f, indent="\t")
	print("PICTURES %s -> %s %s" % (said.get("name"), out, json.dumps(means)))


if __name__ == "__main__":
	main()
