"""WHAT AN EYE SEES OF A WALL ONCE ITS PIECES STAND ON THEIR GROUND: rock, or the bare smooth relief behind it, before it or over it. Asked of what the engine will be handed, and refused past MOST_PERCENT. No engine.

	python wall_seen.py <name>.plan.json <folder of the GLBs> <height.npy | png> <table.json> [options]		(system Python: numpy, scipy, Pillow)

	--marks <marks.json>	what is really laid, in the place of the plan's own pieces: [{"mesh" or "piece", "location": [cm], "yaw", "pitch", "roll", "scale", "mirror"}, ...]. ASK IT OF THIS FILE: a plan that is right and handed over wrong is a bare wall
	--middle a,b			(marks) the pieces whose name begins so have their pivot in the middle of their box in the engine; the others under it, at the foot
	--ways <wall.json>		the ways a walker takes ("ways" of the wall's file): his eyes are there. Without it, eyes stand straight before each wall
	--most <percent>		what is refused, MOST_PERCENT unsaid; --bare-deg <degrees>, what is steep enough to be a rock's face, BARE_DEG unsaid
	--section <picture.png>	each wall cut upright every 10 m: the ground in black, the rock before it in red
	--look <picture.jpg> [n]	the n worst eyes (4), the bare relief in red, the rock grey, the blocks blue
	--write <seen.json>		what is printed, as a file
	--gb <n>				the memory it may take, GB_MOST unsaid: it refuses to start when it would need more, stops when it passes it, and says its peak at the end (exit 3)

MEMORY: a mesh is read once, thinned to FINE_M at the size it is laid at, and let go; pieces are placed BATCH points at a time, asked of every eye, and let go. All the skins placed at once took 63 GB for 4,263 pieces and 29,000 stones.

A plan's own count (`bare_percent` of wall_line.py) asks whether pieces stand before the wall's DRAWN LINE, a plane from its foot to its head. It knows nothing of ground that stands out before that plane, of relief that goes on over the last head, nor of a
piece handed to the engine with another pivot. This asks the ground as it is meshed, two triangles a cell, against the pieces' own triangles, from EYES_M before each wall and from a walker's height.
Bare is ground steeper than BARE_DEG that belongs to a face: a run of steep cells RISE_M high or more. One no line of the plan is near is said by itself: `no wall`. Exit 1 when a wall, or the faces no wall reads, is past the limit, or when a mesh the plan names is not in the folder: nothing is judged then."""
import argparse
import ctypes
import json
import math
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

import seats
import wall_ground

MOST_PERCENT, BARE_DEG, RISE_M, EYES_M, EYE = 2.0, 55.0, 5.0, (40.0, 150.0), 1.7		# (snow and loose soil lie up to 55 degrees: past it only rock is true)
STEP = {40.0: 0.0075, 150.0: 0.0035}		# radians a cell: a third of a metre at 40 m, half at 150
ROCK = 10000
POINT_M = 0.42		# metres: how wide a point of the rock is seen; its net is 0.25 to 0.45 m
FINE_M, BATCH, GB_MOST = 0.3, 1000000, 8.0		# metres between two points of a piece AS IT IS LAID, under POINT_M; points placed at once
STAND_DEG = 42.0		# the steepest ground an eye stands on
SMALL_M2 = 12.0		# a wall is not refused for less than this, all its eyes together: three metres by four, once
NEAR_M = 14.0		# metres from a wall's line to the steep ground that is its own: a crown stands back from its foot


def peak_gb():
	"""The most memory this process has asked for so far, GB."""
	if os.name != "nt":
		import resource
		return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6)
	names = ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")
	Told = type("Told", (ctypes.Structure,), {"_fields_": [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in names]})
	told, ask, me = Told(cb=ctypes.sizeof(Told)), ctypes.windll.psapi.GetProcessMemoryInfo, ctypes.windll.kernel32.GetCurrentProcess
	me.restype, ask.argtypes = ctypes.c_void_p, (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong)
	return told.PeakPagefileUsage / 1e9 if ask(me(), ctypes.byref(told), told.cb) else 0.0


def thin(p, extra, cell):
	_, first = np.unique(np.floor(p / cell).astype(np.int64) @ (1, 1 << 20, 1 << 40), return_index=True)
	return p[first], [e[first] for e in extra]


def faces(g, lines, bare_deg):
	"""For each cell of the ground: the number of the wall whose face it is, -2 for a face no wall reads, -1 when it is no face."""
	slope = np.degrees(np.arctan(np.hypot(*np.gradient(nd.gaussian_filter(g.h, 0.7), g.cell))))
	which, _ = nd.label(slope > bare_deg, np.ones((3, 3)))
	out = np.full(g.h.shape, -1)
	at = np.concatenate([l[:, :2] for l in lines])
	of = np.concatenate([np.full(len(l), n) for n, l in enumerate(lines)])
	far, near = cKDTree(at).query(g.places())
	for n, where in enumerate(nd.find_objects(which), 1):
		on = which[where] == n
		if np.ptp(g.h[where][on]) >= RISE_M:
			out[where] = np.where(on, np.where(far[where] < NEAR_M, of[near[where]], -2), out[where])
	return out


def ways_of(line):
	line = line if len(line) > 1 else np.concatenate((line, line + (0.5, 0.0, 0.0, 0.0)[:line.shape[1]]))		# (a wall of one point still has a way it faces)
	t = np.gradient(line[:, :2], axis=0)
	t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
	return np.stack((t[:, 1], -t[:, 0]), 1)


def eyes_of(n, line, g, walked):
	"""Where this wall is looked at from: at each of EYES_M, from the ways when one passes there, else straight before it. [(name, eye, the way it looks, metres)]"""
	void, out, size = ways_of(line), [], np.array(g.h.shape)
	inside = lambda p: bool(((p - g.at) / g.cell > 1).all() and ((p - g.at) / g.cell < size - 2).all())
	steep = lambda p: math.degrees(math.atan(math.hypot(*(float(g.z(p + d) - g.z(p - d)) / (2 * g.cell) for d in ((g.cell, 0.0), (0.0, g.cell))))))
	for far in EYES_M:
		for share in (0.2, 0.5, 0.8) if len(line) > 14 else (0.5,):
			k = int(share * (len(line) - 1))
			at, best, from_ = line[k, :2], None, "way"
			if len(walked):
				d = walked - at
				r = np.linalg.norm(d, axis=1)
				ok = np.flatnonzero((np.abs(r - far) < 0.3 * far) & ((d @ void[k]) > 0.5 * r))
				if len(ok):
					best = walked[ok[np.argmin(np.abs(r[ok] - far))]]
			if best is None:
				from_ = "before"
				some = [at + void[k] * far * less for less in (1.0, 0.85, 0.7, 1.15, 0.55) if inside(at + void[k] * far * less)]		# (where one can stand: an eye on another wall's face judged the slope at its own nose)
				best = next((p for p in some if steep(p) < STAND_DEG), some[0] if some else None)
			if best is not None:
				eye = np.array((*best, g.z(best) + EYE))
				out.append(("%d_%s_%d_%d" % (n, from_, far, 10 * share), eye, np.array((*at, (line[k, 2] + line[k, 3]) / 2)) - eye, far))
	return out


class Eye:
	"""One eye: the nearest thing in each direction, `step` radians a cell. depth, metres; value: ROCK and over, what is said of the rock there; under it, what `face` says of the ground there; -9 the sky.
	The ground is met by rays on the height map, once; the rock is its points, each as wide as POINT_M is at its distance, and is added as it is laid."""
	def __init__(self, name, eye, to, far, g, face, wide=70.0, tall=50.0):
		self.name, self.eye, self.far, self.step, self.reach = name, eye, far, STEP[far], far * 1.6 + 30
		self.yaw, self.up, self.half = math.atan2(to[1], to[0]), math.atan2(to[2], math.hypot(to[0], to[1])), math.radians(wide / 2)
		step, shape = self.step, (int(math.radians(tall) / self.step), int(math.radians(wide) / self.step))
		self.turn, self.rise = self.yaw + (np.arange(shape[1]) + 0.5 - shape[1] / 2) * step, self.up - (np.arange(shape[0]) + 0.5 - shape[0] / 2) * step
		r = np.concatenate((np.arange(0.75, 60, 0.25), np.arange(60, self.reach, 0.5)))
		at = eye[:2] + r[:, None, None] * np.stack((np.cos(self.turn), np.sin(self.turn)), 1)[None]
		z = g.z(at.reshape(-1, 2)).reshape(at.shape[:2])
		q = (at - g.at) / g.cell
		z[((q < 0) | (q > np.array(g.h.shape) - 1)).any(2)] = -1e4
		high = np.maximum.accumulate(np.arctan2(z - eye[2], r[:, None]), 0)
		hit = np.stack([np.searchsorted(high[:, c], self.rise) for c in range(shape[1])], 1)
		met, hit = hit < len(r), np.minimum(hit, len(r) - 1)
		i, j = np.clip(np.round(q[hit, np.arange(shape[1])[None]]).astype(int), 0, np.array(g.h.shape) - 1).transpose(2, 0, 1)
		self.depth, self.value = np.where(met, r[hit] / np.cos(self.rise)[:, None], np.inf).astype(np.float32), np.where(met, face[i, j], -9).astype(np.int32)

	def add(self, tiles):
		"""tiles: [(middle, half its width, points, what is said of each)]."""
		shape, step = self.depth.shape, self.step
		some = []
		for middle, half, p, of in tiles:
			d = middle - self.eye[:2]
			r = math.hypot(*d)
			if r - half < self.reach and (r < half + 4 or abs((math.atan2(d[1], d[0]) - self.yaw + math.pi) % (2 * math.pi) - math.pi) < self.half + math.asin(min(1.0, half / r))):
				some.append((p, of))
		if not some:
			return
		d, of = np.concatenate([q[0] for q in some]) - self.eye, np.concatenate([q[1] for q in some])
		flat = np.hypot(d[:, 0], d[:, 1])
		x = ((np.arctan2(d[:, 1], d[:, 0]) - self.yaw + math.pi) % (2 * math.pi) - math.pi) / step + shape[1] / 2
		y = shape[0] / 2 - (np.arctan2(d[:, 2], flat) - self.up) / step
		ok = (x > -9) & (x < shape[1] + 9) & (y > -9) & (y < shape[0] + 9) & (flat > 1.0) & (flat < self.reach)
		x, y, far, of = x[ok], y[ok], np.sqrt(flat[ok] ** 2 + d[ok, 2] ** 2), of[ok]
		size = np.clip(np.ceil(POINT_M / (far * step)), 1, 15).astype(int)
		for k in np.unique(size)[::-1]:
			on = np.flatnonzero(size == k)
			on = on[np.argsort(-far[on])]
			for a in range(k):
				for b in range(k):
					u, v = np.floor(y[on] - k / 2 + a + 0.5).astype(int), np.floor(x[on] - k / 2 + b + 0.5).astype(int)
					fit = (u >= 0) & (u < shape[0]) & (v >= 0) & (v < shape[1])
					u, v, o = u[fit], v[fit], on[fit]
					near = far[o] < self.depth[u, v] + np.where(self.value[u, v] < ROCK, 0.2, 0.0)
					self.depth[u[near], v[near]], self.value[u[near], v[near]] = far[o[near]], of[o[near]]		# (the nearest comes last)

	def told(self, many):
		"""(m2 of rock a wall, m2 bare a wall and, last, on faces no wall reads, the bare places [x, y, z, m2, wall or -2])"""
		m2 = np.where(np.isfinite(self.depth), (self.depth * self.step) ** 2, 0)
		on, bare = self.value >= ROCK, np.zeros(many + 1)
		seen = np.bincount((self.value[on] - ROCK) // 2, m2[on], many)
		on = (self.value >= 0) & (self.value < ROCK)
		bare[:many], bare[-1] = np.bincount(self.value[on], m2[on], many), m2[self.value == -2].sum()
		on |= self.value == -2
		i, j = np.nonzero(on)
		r = self.depth[on]
		flat = r * np.cos(self.rise[i])
		return seen, bare, np.column_stack((self.eye[0] + flat * np.cos(self.turn[j]), self.eye[1] + flat * np.sin(self.turn[j]), self.eye[2] + r * np.sin(self.rise[i]), m2[on], self.value[on]))


class Looks:
	"""All the eyes of all the walls. straight: eyes right before each wall too, for who fills."""
	def __init__(self, lines, g, walked, bare_deg, straight=False):
		self.many, self.g = len(lines), g
		face = faces(g, lines, bare_deg)
		asked = [e for n, line in enumerate(lines) for e in eyes_of(n, line, g, walked) + (eyes_of(n, line, g, np.zeros((0, 2))) if straight and len(walked) else [])]
		with ThreadPoolExecutor(6) as pool:
			self.eyes = list(pool.map(lambda e: Eye(*e, g, face), asked))

	def add(self, rock, of):
		"""More rock is laid: its points, and what is said of each, ROCK + 2 x its wall, one more for a block."""
		out = rock[:, 2] > self.g.z(rock) - 0.3		# (what is under the ground is never seen: the half of a wall)
		rock, of = rock[out], of[out]
		tiles = {}
		for far, size in ((40.0, 0.25), (150.0, 0.45)):
			p, (o,) = thin(rock, (of,), size)
			key = np.floor(p[:, :2] / 16.0).astype(np.int64) @ (1, 1 << 20)
			order = np.argsort(key, kind="stable")
			tiles[far] = [((p[m, :2].min(0) + p[m, :2].max(0)) / 2, float(np.linalg.norm(np.ptp(p[m, :2], 0))) / 2, p[m], o[m]) for m in np.split(order, np.flatnonzero(np.diff(key[order])) + 1)] if len(p) else []
		with ThreadPoolExecutor(6) as pool:
			list(pool.map(lambda e: e.add(tiles[e.far]), self.eyes))

	def told(self):
		all_ = [e.told(self.many) for e in self.eyes]
		return sum(a[0] for a in all_), sum(a[1] for a in all_), np.concatenate([a[2] for a in all_]), [(float(a[2][:, 3].sum()), e.name, e.depth, e.value) for a, e in zip(all_, self.eyes)]


def hidden(g, clouds, every=14.0, walk_deg=42.0, near=60.0, reach=260.0, least=2, more=()):
	"""Which pieces nobody ever sees: for each cloud of points, True when from none of the places one can stand on (ground under walk_deg, every `every` metres, the crests between them too) more than `least` cells of it are met, over the ground and past the other rocks.
	Two nets: 0.7 m as far as `near`, 2 m as far as `reach`. What stands behind, inside, past a ridge or under the ground is found so; it is not a rule on heights.
	more: other eyes, [x, y] (those the check itself looks from: a piece it sees is never taken away)."""
	step, slope = 0.012, np.degrees(np.arctan(np.hypot(*np.gradient(g.h, g.cell))))
	size = np.array(g.h.shape)
	n = max(1, int(round(every / g.cell)))
	eyes = []
	for i in range(0, size[0], n):
		for j in range(0, size[1], n):		# (of each square, its middle, and its highest place one can stand on)
			box = (slice(i, i + n), slice(j, j + n))
			ok = slope[box] < walk_deg
			if ok.any():
				k = np.unravel_index(np.argmax(np.where(ok, g.h[box], -1e9)), ok.shape)
				far = np.where(ok, np.hypot(*(np.indices(ok.shape) - n / 2)), 1e9)
				eyes += {(i + k[0], j + k[1]), tuple(int(v) for v in np.array((i, j)) + np.unravel_index(np.argmin(far), ok.shape))}
	eyes += {tuple(int(v) for v in np.clip(np.rint((np.asarray(p[:2], float) - g.at) / g.cell), 0, size - 1)) for p in more} - set(eyes)
	nets = []
	for cell in (0.7, 2.0):
		p = [thin(c[c[:, 2] > g.z(c) - 0.2], (), cell)[0].astype(np.float32) for c in clouds]
		nets.append((np.concatenate(p), np.concatenate([np.full(len(q), k, np.int32) for k, q in enumerate(p)]), cell * 1.25))
	turns, rises = int(2 * math.pi / step), int(2.2 / step)
	r = np.concatenate((np.arange(1.0, 60, 1.0), np.arange(60, reach, 2.0)))
	a = (np.arange(turns) + 0.5) * step - math.pi
	ray = np.stack((np.cos(a), np.sin(a)), 1)[None] * r[:, None, None] / g.cell
	trees = [cKDTree(p[:, :2]) for p, _, _ in nets]
	middle = np.array([(c[:, :2].min(0) + c[:, :2].max(0)) / 2 for c in clouds])
	round_ = np.array([np.linalg.norm(np.ptp(c[:, :2], axis=0)) / 2 + 1.0 for c in clouds])
	seen = np.zeros(len(clouds), bool)

	def one(eye):		# (only toward what nobody has seen yet, and no farther than it: most eyes have nothing left to ask)
		away = middle - (np.array(eye) * g.cell + g.at)
		range_ = np.hypot(*away.T)
		todo = np.flatnonzero(~seen & (range_ - round_ < reach))
		if not len(todo):
			return seen
		asked, bearing = np.zeros(turns, bool), np.arctan2(away[todo, 1], away[todo, 0]) + math.pi
		for b, h in zip(bearing, np.arcsin(np.minimum(1.0, round_[todo] / np.maximum(range_[todo], 1e-3)))):
			asked[np.arange(int((b - h) / step) - 1, int((b + h) / step) + 2) % turns] = True
		most = float((range_[todo] + round_[todo]).max())
		i, j = eye
		at = np.array((*(np.array((i, j)) * g.cell + g.at), g.h[i, j] + EYE))
		q = np.round(ray + (i, j)).astype(int)
		out = ((q < 0) | (q >= size)).any(2)
		q = np.clip(q, 0, size - 1)
		high = np.maximum.accumulate(np.where(out, -1.5, np.arctan2(g.h[q[..., 0], q[..., 1]] - 0.3 - at[2], r[:, None])), 0)
		depth, whose = np.full((rises, turns), np.inf, np.float32), np.full((rises, turns), -1, np.int32)
		for (p, of, wide), tree, (a0, a1) in zip(nets, trees, ((0.0, near), (near, reach))):
			if a0 > most:
				continue
			on = np.array(tree.query_ball_point(at[:2], min(a1, most)), int)
			d = p[on] - at.astype(np.float32)
			flat = np.hypot(d[:, 0], d[:, 1])
			on, d, flat = (v[(flat > max(a0, 0.5))] for v in (on, d, flat))
			x, up = ((np.arctan2(d[:, 1], d[:, 0]) + math.pi) / step).astype(int) % turns, np.arctan2(d[:, 2], flat)
			ok = asked[x]
			ok[ok] = up[ok] > high[np.maximum(np.searchsorted(r, flat[ok]) - 1, 0), x[ok]]
			on, x, up, flat = on[ok], x[ok], up[ok], flat[ok]
			y = ((up + 1.0) / step).astype(int)
			many = np.clip(np.ceil(wide / (flat * step)), 1, 25).astype(int)
			for k in np.unique(many)[::-1]:
				s = np.flatnonzero(many == k)
				s = s[np.argsort(-flat[s])]
				for u0 in range(k):
					for v0 in range(k):
						u, v = y[s] - k // 2 + u0, (x[s] - k // 2 + v0) % turns
						fit = (u >= 0) & (u < rises)
						u, v, t = u[fit], v[fit], s[fit]
						less = flat[t] < depth[u, v]
						depth[u[less], v[less]], whose[u[less], v[less]] = flat[t[less]], of[on[t[less]]]
		return np.bincount(whose[whose >= 0], minlength=len(clouds)) > least
	eyes = [eyes[k] for k in np.random.default_rng(1).permutation(len(eyes))]
	with ThreadPoolExecutor(6) as pool:
		for k in range(0, len(eyes), 12):
			for got in list(pool.map(one, eyes[k:k + 12])):
				seen |= got
	print("HIDDEN: %d eyes, %.1f GB at most" % (len(eyes), peak_gb()), flush=True)
	return ~seen


def sections(lines, g, rock, bare_deg, every=10.0):
	"""Each wall cut upright every 10 m: [(wall, s, heights, the ground's front, the rock's front, the share of the face that has rock before it, by how many metres at its middle, how far the relief goes on over the last rock)]"""
	out, tree = [], cKDTree(rock[:, :2])
	for n, line in enumerate(lines):
		s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line[:, :2], axis=0), axis=1))))
		void = ways_of(line)
		for at_s in np.arange(min(5.0, s[-1] / 2), s[-1], every):
			k = int(np.argmin(np.abs(s - at_s)))
			at, x = line[k, :2], void[k]
			run = np.arange(-24.0, 14.0, 0.25)
			low = g.z(at + x[None] * run[:, None])
			cut = rock[tree.query_ball_point(at - x * 5, 22.0)]
			d = cut[:, :2] - at
			cut = np.stack((d @ x, cut[:, 2]), 1)[np.abs(d @ (-x[1], x[0])) < 0.75]
			z = np.arange(line[k, 2] + 0.5, max(float(low[(run > -16) & (run < 6)].max()), line[k, 2] + 2.0), 0.5)
			front = np.array([run[np.flatnonzero(low >= v)[-1]] if (low >= v).any() else np.nan for v in z])		# (from the void inward: where the ground first stands as high)
			before = np.array([cut[np.abs(cut[:, 1] - v) < 0.5, 0].max(initial=-np.inf) for v in z])
			ok = np.isfinite(front) & (np.gradient(np.nan_to_num(front, nan=-24.0), 0.5) > -1 / math.tan(math.radians(bare_deg)))
			held = before[ok] - front[ok]
			real = held[np.isfinite(held)]
			out.append((n, float(at_s), z, front, before, float((held > 0.1).mean()) if ok.any() else 1.0, float(np.median(real)) if len(real) else 0.0, max(0.0, float(z[ok].max() - cut[:, 1].max(initial=line[k, 2]))) if ok.any() else 0.0))
	return out


def draw_sections(path, cuts, names):
	from PIL import Image, ImageDraw
	w, h, px, across = 190, 230, 5.0, 10
	sheet = Image.new("RGB", (across * w, ((len(cuts) - 1) // across + 1) * h), "white")
	d = ImageDraw.Draw(sheet)
	for i, (n, s, z, front, before, share, much, over) in enumerate(cuts):
		x0, y0 = (i % across) * w, (i // across) * h
		spot = lambda a, b: (x0 + 125 + a * px, y0 + h - 14 - (b - z[0]) * px)
		d.rectangle((x0, y0, x0 + w - 2, y0 + h - 2), outline=(200, 200, 200))
		for q, b in zip(z, before):
			if np.isfinite(b):
				d.line((*spot(b - 1.2, q), *spot(b, q)), fill=(215, 60, 40), width=3)
		d.line([spot(a, b) for a, b in zip(front, z) if np.isfinite(a)], fill=(20, 20, 20), width=2)
		d.text((x0 + 4, y0 + 3), "%s, %d m\n%d%% clad, %+.1f m\n%.1f over" % (names[n], s, 100 * share, much, over), fill=(0, 0, 0))
	sheet.save(path)


def draw_looks(path, pictures, many):
	from PIL import Image, ImageDraw
	shown = []
	for here, name, depth, value in sorted(pictures, key=lambda q: -q[0])[:many]:
		im = np.zeros(value.shape + (3,), np.uint8)
		im[:] = (150, 175, 205)
		im[value == -1], im[(value >= 0) & (value < ROCK)], im[value == -2] = (236, 236, 240), (225, 60, 40), (240, 140, 30)
		im[(value >= ROCK) & (value % 2 == 0)], im[(value >= ROCK) & (value % 2 == 1)] = (128, 124, 120), (96, 120, 170)
		d = np.where(np.isfinite(depth), depth, 1e3)
		tone = np.clip(1 + 0.9 * (np.roll(d, 1, 1) - d) - 0.15 * (np.roll(d, 1, 0) - d), 0.55, 1.25)
		im = Image.fromarray((im * tone[..., None]).clip(0, 255).astype(np.uint8)).resize((960, 686))
		ImageDraw.Draw(im).text((8, 6), "%s: bare, %.0f m2 seen" % (name, here), fill=(0, 0, 0))
		shown.append(np.asarray(im))
	shown += [np.zeros_like(shown[0])] * (len(shown) % 2)
	Image.fromarray(np.concatenate([np.concatenate(shown[i:i + 2], 1) for i in range(0, len(shown), 2)])).save(path, quality=90)


def main():
	ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	for word in ("plan", "folder", "height", "table"):
		ask.add_argument(word)
	for word in ("--marks", "--ways", "--section", "--write"):
		ask.add_argument(word)
	ask.add_argument("--middle", default="")
	ask.add_argument("--most", type=float, default=MOST_PERCENT)
	ask.add_argument("--bare-deg", type=float, default=BARE_DEG)
	ask.add_argument("--look", nargs="+")
	ask.add_argument("--gb", type=float, default=GB_MOST)
	ask.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "rock_seats"))
	a = ask.parse_args()

	def read(path):
		with open(path, encoding="utf-8") as f:
			return json.load(f)
	plan, g = read(a.plan), wall_ground.load(a.height, read(a.table))
	lines, names = [np.array(w["line"], float) for w in plan["walls"]], [w["name"] for w in plan["walls"]]
	near_line, line_of = cKDTree(np.concatenate([l[:, :2] for l in lines])), np.concatenate([np.full(len(l), n) for n, l in enumerate(lines)])
	pieces, known, needed, lost, others = [], {}, {p["mesh"] for p in plan["pieces"]}, set(), 0
	for one in read(a.marks) if a.marks else plan["pieces"]:
		piece = seats.Laid(one, a.folder, tuple(m for m in a.middle.split(",") if m) if a.marks else ())
		if not os.path.exists(piece.path):
			if piece.name in needed:
				lost.add(piece.name)
			others += 1		# (in the marks, a piece of another kit: a bridge's foot, a stone of the ground)
			continue
		if piece.name not in known:		# (one mesh at a time: its skin is let go once it is thinned)
			mesh = seats.mesh(piece.path, a.cache)
			known[piece.name] = {None: mesh["box"], 0: thin(mesh["skin"][:, :3], (), FINE_M / 1.7)[0].astype(np.float32)}
			del mesh
		grain = int(np.floor(2 * np.log2(1.7 / max(1e-3, float(np.abs(np.atleast_1d(one.get("scale", 1.0))).max())))))		# (a block laid at a third of its size needs a tenth of its points)
		if grain > 0 and grain not in known[piece.name]:
			known[piece.name][grain] = thin(known[piece.name][0], (), FINE_M / 1.7 * 2 ** (grain / 2))[0]
		pieces.append((piece, max(grain, 0), ROCK + 2 * int(one["wall"] if "wall" in one else line_of[near_line.query(piece.at[:2])[1]]) + int(one.get("role", "storey") != "storey")))
	if lost or not pieces:
		print("NOT JUDGED: %s in %s: give the folder these pieces were written to" % ("no %s.glb" % ".glb, ".join(sorted(lost)) if lost else "none of the pieces laid is", a.folder))
		return 1
	if others:
		print("SEEN: laid, but of another kit than the plan's, and not read: %d" % others)
	walked = np.zeros((0, 2))
	if a.ways:
		walked = np.concatenate([np.array(w["line"], float)[:, :2] for w in read(a.ways)["ways"] if "river" not in w.get("name", "")] or [walked])
	placed = sum(len(known[piece.name][grain]) for piece, grain, _ in pieces)
	need = max(peak_gb(), 0.3) + len(lines) * 6 * 0.7e-3 + BATCH * 1.2e-6 + placed * 0.4 * 70e-9		# (the eyes; a batch, in six hands; what the cuts keep, with its tree: the rock out of the ground, thinned again. The peak is asked at every batch all the same)
	print("SEEN: %d pieces, %.1f million points to place, about %.1f GB for %.1f given" % (len(pieces), placed / 1e6, need, a.gb), flush=True)
	if need > a.gb:
		print("NOT STARTED: give it --gb %d, or a coarser FINE_M" % math.ceil(need))
		return 3
	looks, near = Looks(lines, g, walked, a.bare_deg), []
	batch, many = [], 0
	for n, (piece, grain, says) in enumerate(pieces):
		p = piece.world(known[piece.name][grain], known[piece.name][None]).astype(np.float32)
		batch.append((p, np.full(len(p), says, np.int32)))
		many += len(p)
		if many >= BATCH or n == len(pieces) - 1:
			rock, of = np.concatenate([b[0] for b in batch]), np.concatenate([b[1] for b in batch])
			looks.add(rock, of)
			near.append(thin(rock[rock[:, 2] > g.z(rock) - 0.3], (), 0.35)[0])
			batch, many = [], 0
			if peak_gb() > a.gb:
				print("STOPPED at %.1f GB, %d pieces of %d placed: %.1f were given" % (peak_gb(), n + 1, len(pieces), a.gb))
				return 3
	seen, bare, spots, pictures = looks.told()
	share = 100 * bare / np.maximum(np.append(seen + bare[:-1], seen.sum() + bare.sum()), 1e-9)		# (a wall, of what is seen of it; the faces no wall reads, of all that is seen)
	cuts = sections(lines, g, np.concatenate(near), a.bare_deg)
	bad, told = 0, []
	for n, name in enumerate(names):
		mine = [c for c in cuts if c[0] == n]
		one = {"wall": name, "bare_percent": round(float(share[n]), 1), **dict(zip(("clad_percent", "before_m", "relief_over_m"), (round(100 * float(np.nan_to_num(np.mean([c[5] for c in mine])))), round(float(np.nan_to_num(np.median([c[6] for c in mine]))), 1), round(float(np.nan_to_num(max(c[7] for c in mine))), 1)) if mine else (0, 0.0, 0.0)))}		# (a wall shorter than the step of the cuts has none)
		told.append(one)
		no = share[n] > a.most and bare[n] > SMALL_M2
		one["bare_m2_seen"] = round(float(bare[n]), 1)
		bad |= no
		if no or len(names) < 40:
			print("SEEN %s: bare %.1f %% (%.0f m2 seen)%s; cut every 10 m, %d %% of the face has rock before it, by %.1f m at its middle; the relief goes on %.1f m over the last rock at most" % (name, share[n], bare[n], " REFUSED" if no else "", one["clad_percent"], one["before_m"], one["relief_over_m"]))
	whole = 100 * bare.sum() / max(seen.sum() + bare.sum(), 1e-9)
	bad |= share[-1] > a.most
	print("SEEN %d walls, the worst: %s" % (len(names), "; ".join("%s %.1f %%" % (names[k], share[k]) for k in np.argsort(-bare[:-1])[:8])))
	print("SEEN faces no wall reads: %.1f %% of all that is seen%s; the whole: bare %.1f %%, from %d eyes" % (share[-1], " REFUSED" if share[-1] > a.most else "", whole, len(pictures)))
	where = []
	if len(spots):
		p = spots
		back = np.unique(np.floor(p[:, :3] / 5).astype(int), axis=0, return_inverse=True)[1].ravel()
		weight = np.bincount(back, p[:, 3])
		where = [{"at": [round(float(np.average(p[back == k, c], weights=p[back == k, 3])), 1) for c in range(3)], "m2_seen": round(float(weight[k]), 1)} for k in np.argsort(-weight)[:12]]
		print("WHERE (north, east, up: m2 over all eyes): " + "; ".join("%s: %.0f" % (w["at"], w["m2_seen"]) for w in where))
	if len(walked) and len(spots):
		by = cKDTree(walked).query(spots[:, :2])[0] < 4.0
		print("SEEN within 4 m of a way: %.0f m2 of the %.0f seen bare" % (spots[by, 3].sum(), spots[:, 3].sum()))
	if a.section:
		draw_sections(a.section, cuts, names)
	if a.look:
		draw_looks(a.look[0], pictures, int(a.look[1]) if len(a.look) > 1 else 4)
	if a.write:
		with open(a.write, "w", encoding="utf-8", newline="\n") as f:
			json.dump({"most_percent": a.most, "bare_deg": a.bare_deg, "walls": told, "no_wall_percent": round(float(share[-1]), 1), "whole_percent": round(float(whole), 1), "where": where}, f, indent="\t")
	print("SEEN took %.1f GB at most" % peak_gb())
	return int(bool(bad))


if __name__ == "__main__":
	sys.exit(main())
