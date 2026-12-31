"""The ground of rock walls, as a height map: made from a stack of beds and a line, read back into the lines of its walls, and dressed with what falls from them.

	python wall_ground.py read <height.npy | height.png> <table.json> <wall.json>		(system Python: numpy, scipy, Pillow; a second or two for a map of 600 by 600)
	python wall_ground.py make <wall.json> <height.npy> <table.json>					(the ground of a stack or of a river before anything stands on it, and the table that reads it: to try causes.py on, then the plan; seconds for a line, two or three minutes for a gorge of a million cells)
	python wall_ground.py beds <map.json> <table.json> <rim> <foot> [<soft_m>]			(the map's bedding, put in the table in the words read wants; the table is made when there is none)

BEDS		<map.json> says, as a map may, metres of the world, east before north: "bedding" {"levels": [the top of each weak bed where "at": [east, north] is], "dip": how much they rise a metre, "turn": the bearing they rise
			toward, 0 north, 90 east}, "joints" {"turn": a set's way, degrees from east to north; the other is square to it}. Written: "beds" (a hard bed from one weak bed to the next, from the rim's height to the foot's, both
			as at "at"), "weak", "dip" {"deg", "to_deg", "from"} (the way they go DOWN), "joints_deg" (bearings). A weak bed is soft_m thick, 0.6 when the map does not say (chosen).

READ		the rim and the foot of each steep face of a plain height map, split in beds by a table of heights, written as the file wall_line.py plans from. No cause is read here.
			<height>	metres, a line of the map a step to the north (x), a column a step to the east (y). A png of 16 bits says "low_m" and "high_m" in the table: what 0 and 65535 are.
			(one contour is followed a bed; in a bed thicker than ONE_LEVEL_M, one each "levels_m" of the table, least_m or 6 unsaid: 0 for one alone)
			<table>		{"name", "cell_m", "at": [x, y] of the first cell, "beds": [{"name", "top_m", "foot_m"}, ...] the hard beds from the top, "dip": {"deg", "to_deg"}: how much the beds go down, and
						toward which bearing (0 north, 90 east), from the first cell's place "from": [x, y], (0, 0) when it is not said; "steep_deg": 55 a face; "least_m": 8 the lowest face that is a wall;
						"long_m": 14 the shortest; "family": {...}, handed on}. What only causes.py reads is let through: "sea_m", "river", "weak", "joints_deg", "sun_deg".
						"made": [[x, y], ...], written by make, the line it was made along: past its two ends the ground is nobody's, and no wall is read there
			A bed that is one with the bed under it (the soft one between is not there, or as steep) goes on down to that one's head. A face lower than least_m, or less steep, is left out, and leaves a gap.

MADE AND DRESSED by wall_line.py, for a plot:
make		the stack along a line or along both banks of a river. A soft bed's width is never one number: it widens, narrows and here and there dies out ("uneven", "dies"); a river narrows the ledges of its
			outer bank and widens those of its inner one ("cut"), and in a bend it runs by its outer bank ("lean_m" of the river, how far off the middle: as far as the floor lets it when it is not said, 0 in the middle); thin hard ribs stand in the slope by "ribs"; the head of a wall and its ledges each wander by a noise of their own.
dress		once the pieces stand: a gully under each deep cleft of the wall above, down to the next brow; a cone of rubble under the cleft, and one at the foot of the wall the gully falls over; an apron of
			rubble of uneven height along each foot. What the ground is goes in the colours of its points: red a soft bed, green rubble, blue a gully, alpha under a half in the water."""
import heapq
import json
import math
import os
import struct
import sys

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, gaussian_filter1d, grey_erosion, label, map_coordinates, median_filter
from scipy.spatial import cKDTree
from scipy.special import ndtri

GROUND = {"cell_m": 1.0, "apron_m": 300.0, "back_m": 150.0, "uneven": 0.5, "dies": 0.25, "lie_deg": 36.0, "cut": 0.45, "wander_m": 2.6, "fade_m": 70.0, "gully_every_m": [14.0, 34.0], "gully_m": [1.2, 3.4], "cone_m": [2.5, 9.0], "behind_m": 2.5, "nose_m": 14.0, "recess_m": 20.0, "rubble_deg": [32.0, 36.0],
	"apron_rise_m": 0.6, "bare_rim_m": [0.4, 7.0], "ways": 1, "way_deg": 36.0, "way_m": 13.0}


ONE_LEVEL_M = 60.0		# metres: a hard bed thicker than this is read at every level, least_m apart. A massive rock has no beds: one contour through a fold 150 m thick found 15 walls of 58, and what stood over or under it stayed a bare smooth hill


def field(seed, wide, p):
	"""A noise with no grid in it: mean 0, spread 1, its waves about `wide` metres."""
	rng = np.random.default_rng(seed)
	out = np.zeros(p.shape[:-1])
	for _ in range(9):
		a, f, c = rng.uniform(0, 2 * math.pi), 2 * math.pi / (wide * rng.uniform(0.65, 1.7)), rng.uniform(0, 2 * math.pi)
		out += np.sin((p[..., 0] * math.cos(a) + p[..., 1] * math.sin(a)) * f + c)
	return out / math.sqrt(4.5)


def smooth(a, b, x):
	x = np.clip((x - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)


def dip_of(said):
	"""How much lower a bed lies at a place than where its height is told."""
	dip = said.get("dip")
	if not dip:
		return lambda p: np.zeros(np.shape(p)[:-1])
	a, k, at = math.radians(dip["to_deg"]), math.tan(math.radians(dip["deg"])), dip.get("from", [0, 0])
	return lambda p: ((np.asarray(p)[..., 0] - at[0]) * math.cos(a) + (np.asarray(p)[..., 1] - at[1]) * math.sin(a)) * k


class Ground:
	"""A height map, and what each of its points is (red, green, blue, alpha of the docstring, 0 to 1)."""

	def __init__(self, h, at, cell, paint=None):
		self.h, self.at, self.cell = np.asarray(h, float), np.asarray(at, float), float(cell)
		self.paint = np.zeros(self.h.shape + (4,)) if paint is None else paint
		self.paint[..., 3] = 1.0 if paint is None else self.paint[..., 3]
		self.keep = np.ones(self.h.shape, bool)

	def places(self):
		i, j = np.meshgrid(np.arange(self.h.shape[0]), np.arange(self.h.shape[1]), indexing="ij")
		return np.stack((i, j), -1) * self.cell + self.at

	def z(self, p, of=None):
		q = (np.asarray(p, float)[..., :2] - self.at) / self.cell
		out = map_coordinates(self.h if of is None else of, [np.atleast_1d(q[..., 0]), np.atleast_1d(q[..., 1])], order=1, mode="nearest")
		return out if q.ndim > 1 else float(out[0])

	def window(self, p, far):
		"""The cells within far metres of some points, as a slice and their places."""
		low, high = (np.asarray(p)[:, :2].min(0) - far - self.at) / self.cell, (np.asarray(p)[:, :2].max(0) + far - self.at) / self.cell
		i0, j0 = np.maximum(np.floor(low).astype(int), 0)
		i1, j1 = np.minimum(np.ceil(high).astype(int) + 1, self.h.shape)
		i, j = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing="ij")
		return (slice(i0, i1), slice(j0, j1)), np.stack((i, j), -1) * self.cell + self.at


def rounded(points, radius):
	"""A line of points, its corners turned on an arc of that radius: a point a metre."""
	p = np.asarray(points, float)
	out = [p[0]]
	for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
		u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
		half = math.acos(float(np.clip(u @ v, -1, 1))) / 2
		cut = min(radius / math.tan(half), 0.49 * np.linalg.norm(a - b), 0.49 * np.linalg.norm(c - b))
		if half > 1.55 or cut < 0.5:
			out.append(b)
			continue
		r = cut * math.tan(half)
		mid = b + (u + v) / np.linalg.norm(u + v) * r / math.sin(half)
		one, two = b + u * cut - mid, b + v * cut - mid
		turn = math.atan2(one[0] * two[1] - one[1] * two[0], one @ two)
		for t in np.linspace(0, turn, max(3, int(abs(turn) * r))):
			out.append(mid + np.array((one[0] * math.cos(t) - one[1] * math.sin(t), one[0] * math.sin(t) + one[1] * math.cos(t))))
	out.append(p[-1])
	out = np.array(out)
	s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))))
	even = np.linspace(0, s[-1], int(s[-1]) + 1)
	return np.stack([np.interp(even, s, out[:, k]) for k in (0, 1)], 1), even


def make(said, w, face_deg, shelf, seed):
	"""The height map of a stack, its ways cut: made again, a bay deeper, for each way that found no slope long enough to come out on."""
	cuts, never = None, []
	for _ in range(26):
		out = shape(said, w, face_deg, shelf, seed, cuts, never)
		cuts = out.cuts
		bad = [c for c in cuts if c.get("bad") or c["more"] > 34 and c.get("short", 0.0) > 0]
		if bad:		# (a ledge that is not there to land on, or a bay past all likeness: another place of that wall)
			never += [(c["bed"], c["side"], c["s"]) for c in bad]
			cuts = None
			continue
		short = [c for c in cuts if c.get("short", 0.0) > 0]
		if not short:
			break
		for c in short:
			c["more"] += 1.2 * c["short"] + 1.0
	return out


def shape(said, w, face_deg, shelf, seed, cuts=None, never=()):
	"""The height map of a stack (wall_line.py's words) before anything stands on it. shelf: how far the rock of a high wall stands out before its foot."""
	river = said.get("river")
	points = river["line"] if river else [p["at"] for p in said["line"]]
	line, s = rounded(points, river.get("radius_m", 50.0) if river else 0.0)
	long_ = s[-1]
	run = np.arange(1.0, 420.0)
	one, two = line[0] - line[2], line[-1] - line[-3]
	drawn = np.concatenate((line[0] + (one / np.linalg.norm(one)) * run[::-1, None], line, line[-1] + (two / np.linalg.norm(two)) * run[:, None]))
	s = np.concatenate((-run[::-1], s, long_ + run))
	beds = said.get("beds") or [{"kind": "wall", "rise_m": None}]
	if not river:
		a = math.radians(said["looks_deg"])
		void = np.array((math.cos(a), math.sin(a)))
		around = np.concatenate((line + void * w["apron_m"], line - void * w["back_m"], line[[0, -1]] + (one / np.linalg.norm(one)) * 160.0, line[[0, -1]] + (two / np.linalg.norm(two)) * 160.0))
	else:
		wide = sum(b["rise_m"] / math.tan(math.radians(b["deg"])) * 1.6 if b["kind"] == "slope" else shelf + 2 for b in beds) + river["floor_m"] / 2 + river.get("back_m", 45.0)
		around = np.concatenate((line + wide, line - wide))
	at = np.floor(around.min(0))
	n = np.ceil((around.max(0) - at) / w["cell_m"]).astype(int) + 1
	out = Ground(np.zeros(n), at, w["cell_m"])
	p = out.places()
	far, i = cKDTree(drawn).query(p)
	way = np.gradient(drawn, axis=0)
	way /= np.linalg.norm(way, axis=1, keepdims=True)
	rel = p - drawn[i]
	side = np.where(way[i, 0] * rel[..., 1] - way[i, 1] * rel[..., 0] > 0, 1.0, -1.0)		# (1 on the left of who walks the line, x to the north and y to the east: his right)
	past = np.maximum(0, np.maximum(-s[i], s[i] - long_))
	out.keep = past <= 0
	dip = dip_of(said)
	# (past some way from the line a width goes by the place it is seen from: with its own noise there, an island of rock stood on the plateau)
	place = drawn[i] + rel * np.minimum(1.0, 0.5 * (wide if river else 120.0) / np.maximum(far, 1.0))[..., None]
	if river:
		top, foot = np.full(far.shape, float(said["top_m"])) - dip(p), np.full(far.shape, float(said.get("floor_m", 0.0)))
		yaw = np.unwrap(np.arctan2(way[:, 1], way[:, 0]))
		bend = np.tanh(gaussian_filter1d(np.gradient(yaw), 12.0)[i] * side * 50.0)		# (over 0 the inner bank, under it the outer one)
	else:
		h_, f_ = ([p_[k] for p_ in said["line"]] for k in ("head", "foot"))
		base = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(np.asarray(points, float), axis=0), axis=1))))
		top, foot = np.interp(s[i], base, h_) - dip(p), np.interp(s[i], base, f_)
		bend = 0.0
	t = np.minimum(1.0, np.maximum(0, past - 1) / w["fade_m"]) * (1.0 if not river else 1 - smooth(wide - 10, wide + 60, far))		# (past its ends the wall goes down into the ground: a face with no rock on it is nobody's)
	high = top - foot
	many = len(beds) > 1
	widths, closed = [], []
	for k, bed in enumerate(beds):
		if bed["kind"] == "slope":
			n1 = 0.8 * field(seed + 11 * k, 95.0, place) + 0.6 * field(seed + 11 * k + 1, 38.0, place)
			q = float(ndtri(max(w["dies"], 1e-6)))
			opens = smooth(q - 0.15, q + 0.4, n1)
			widths.append(np.maximum(1.5, bed["rise_m"] / math.tan(math.radians(bed["deg"])) * np.exp(w["uneven"] * n1 + (w["cut"] * bend)) * opens))
			closed.append(opens)
		else:
			rise = bed["rise_m"] if bed.get("rise_m") is not None else np.maximum(1.0, high - sum(b["rise_m"] for b in beds[:-1]))
			widths.append(rise / math.tan(math.radians(face_deg)) * np.ones(far.shape))
			closed.append(None)
	for k, bed in enumerate(beds[:-1]):		# (the level shelf before a high wall, gone where its soft bed is)
		if bed["kind"] == "wall":
			widths[k + 1] = widths[k + 1] + shelf * closed[k + 1]
	if cuts is None:
		cuts = stations(beds, widths, high, s[i], side, far, bend, long_, w, drawn, way, s, never) if many and w["ways"] else []
	for c in cuts:
		if c["bed"] and c["more"] > 0:		# (a way needs a longer slope than its wall has over it: the wall above stands back in a bay, wide enough for the pieces to follow)
			widths[c["bed"] - 1] = widths[c["bed"] - 1] + (side == c["side"]) * c["more"] * smooth(42.0, 13.0, np.abs(s[i] - c["s"]))
	if river:
		inner = far - river["floor_m"] / 2 - 0.09 * river["floor_m"] * field(seed + 5, 70.0, place)
		d = sum(widths) - inner
	else:
		d = far * side * (1.0 if _left(way, void) else -1.0) + (widths[0] if beds[0]["kind"] == "wall" else 0.0)
	d = d + (w["wander_m"] * (0.7 * field(seed + 3, 60.0, place) + 0.5 * field(seed + 4, 27.0, place)) if many else 0.0)
	# each brow is a curve of its own, and none turns tighter than the pieces that will stand on it can follow
	starts = [np.zeros(far.shape)]
	for x in widths:
		starts.append(starts[-1] + x)
	heads = {k: d - starts[k] for k in range(len(beds) + 1) if k == len(beds) or beds[k]["kind"] == "wall" or k == 0}
	if many:
		seed_at = tuple(np.clip(((line - at) / w["cell_m"]).round().astype(int), 0, n - 1).T)
		heads = {k: brow(f, w, None if not river else seed_at) for k, f in heads.items()}
		order = sorted(heads)
		for k, under in zip(order[-2::-1], order[:0:-1]):		# (a brow is never past the one under it)
			heads[k] = np.maximum(heads[k], heads[under] + (widths[k] if beds[k]["kind"] == "wall" else 0.0) + 1.5)
		for k, under in zip(order[-2::-1], order[:0:-1]):		# (a ledge too narrow for its slope to lie on is none: the wall above comes forward and stands on the one below. Left between the two it was a steep bare bank)
			soft_ = [b for b in beds[k:under] if b["kind"] == "slope"]
			if soft_ and beds[k]["kind"] == "wall":
				gap, least = heads[k] - widths[k] - heads[under], sum(b["rise_m"] for b in soft_) / math.tan(math.radians(w["lie_deg"])) + shelf
				dies = 1 - smooth(0.42 * least, 0.62 * least, gap)
				heads[k] = heads[k] - gaussian_filter((gap - 4.0) * dies - np.maximum(least - gap, 0.0) * (1 - dies), 1.5 / w["cell_m"])		# (one nearly wide enough is given what it lacks: the wall over it goes back)
	z, soft, leave, zone = np.zeros(far.shape), np.zeros(far.shape), heads[0], np.where(heads[0] <= 0, -1, -2)		# (zone: which bed of the stack a slope is, -1 the plateau, -2 no slope)
	for k, bed in enumerate(beds):
		rise = bed["rise_m"] if bed.get("rise_m") is not None else np.maximum(1.0, high - sum(b["rise_m"] for b in beds[:-1]))
		if bed["kind"] == "slope":
			gone, left = np.maximum(leave, 0.0), np.maximum(-heads.get(k + 1, leave - widths[k]), 0.0)
			wide_ = np.maximum(gone + left, 0.5)
			level = np.minimum(shelf / wide_, 0.35) if k else 0.0
			v = np.where(leave <= 0, 0.0, np.clip((gone / wide_ - level) / (1 - level), 0, 1))
			fall = v + 0.10 * np.sin(math.pi * v)		# (steeper under the wall that feeds it)
			for q, rib in enumerate(bed.get("ribs", [])):
				told = smooth(-0.5, 0.5, field(seed + 31 * k + 7 * q, 46.0, p)) * rib["m"] / bed["rise_m"]
				edge = rib["at"] + 0.02 * field(seed + 31 * k + 7 * q + 1, 15.0, p)
				fall = fall - told * smooth(edge - 0.30, edge, v) + told * smooth(edge, edge + np.maximum(0.9 / wide_, 0.004), v)
			z += rise * np.clip(fall, 0, 1)
			soft = np.maximum(soft, (leave > 0) * smooth(0.0, 1.0, left))
			zone = np.where((leave > 0) & (left > 0.5), k, zone)
		else:
			z += rise * np.clip(heads[k] / widths[k], 0, 1)
			leave = heads[k] - widths[k]
	d, start = heads[0], heads[0] - (leave if beds[-1]["kind"] == "wall" else heads[len(beds)])
	h = top - z
	h = np.where(t > 0, h + (foot + 0.5 - h) * smooth(0, 1, t) ** 0.6, h)
	h = np.maximum(h, foot)
	flat = np.where(d < 0, np.minimum(1.0, -d / 40.0), np.where(d > start, np.minimum(1.0, (d - start) / 40.0), 0.0))
	h += flat * (0.9 * field(seed + 6, 60.0, p) + 0.35 * field(seed + 7, 21.0, p)) + soft * (0.18 * field(seed + 8, 17.0, p) + 0.12 * field(seed + 9, 5.5, p))
	paint = np.stack((soft, np.zeros_like(soft), np.zeros_like(soft), np.ones_like(soft)), -1)
	out.h, out.zone, out.fall = h, zone, np.full(far.shape, -1.0)
	out.ways = [x for x in (cut_way(out, c, drawn, way, s, beds, top, foot, paint, w, seed + 200 + q) for q, c in enumerate(cuts)) if x]
	h, out.cuts = out.h, cuts
	if river and river.get("wide_m"):
		foot = np.where(out.fall > -1, np.maximum(foot, h), foot)
		most = river["lean_m"] if "lean_m" in river else max(0.0, (river["floor_m"] - river["wide_m"]) / 2 - 2.0)		# (in the middle of its floor a river undercuts nothing, and no notch had a cause)
		share = np.tanh(gaussian_filter1d(np.gradient(yaw), 12.0) * 150.0)		# (of a bend, and to which side: over 0 the inner bank is on the left)
		off = np.abs(far * side + most * share[i] + 0.12 * river["floor_m"] * field(seed + 12, 85.0, p) * (1 - np.abs(share[i]) * (most > 0)))
		half = river["wide_m"] / 2 * (1 + 0.22 * field(seed + 13, 40.0, p))
		bed_ = 1 - smooth(half - 1.5, half + 5.0, off)
		bed_ *= smooth(0.5, 5.0, distance_transform_edt(h < foot + 1.5) * w["cell_m"])		# (dry ground is left under a wall: the bed cut into its foot was a comb of cells)
		deep, wet_z = river.get("deep_m", 1.6), float(said.get("floor_m", 0.0)) - 0.55 * river.get("deep_m", 1.6)
		h = np.where(bed_ > 0, h * (1 - bed_) + (foot - deep) * bed_ + 0.3 * bed_ * (1 - bed_) * field(seed + 14, 7.0, p), h)
		wet = (h < wet_z) & (bed_ > 0)
		over = np.where(bed_ > 0, h - wet_z, 9.0)
		h = np.where(wet, wet_z, h)
		paint[..., 3] = gaussian_filter(np.clip(0.5 + over / 1.5, 0, 1), 0.8)		# (told by its depth, so that the edge runs between the points)
		paint[..., 2] = np.maximum(paint[..., 2], 0.8 * smooth(wet_z + 1.0, wet_z, h) * (bed_ > 0))
	out.h, out.paint = h, paint
	out.river = None
	if river:
		lean = most * share if river.get("wide_m") else np.zeros(len(drawn))
		out.river = (drawn - np.stack((-way[:, 1], way[:, 0]), 1) * lean[:, None])[len(run):len(run) + len(line)]
	return out


def stations(beds, widths, high, along, side, far, bend, long_, w, drawn, way, s, never):
	"""Where each hard bed of each bank is let go so that a walker climbs through it: [{"bed", "side", "s", "more": metres its upper ledge must gain}, ...]. A wall that falls does so where the slope over it is
	widest and there is a ledge to land on under it; two ways of a bank are never one over the other, or there is no walk between them."""
	out = []
	sides = [q for q in (1.0, -1.0) if ((side == q) & (far < 60)).mean() > 0.05]
	tan = math.tan(math.radians(w["way_deg"]))
	for q in sides:
		taken = []
		for k in range(len(beds) - 1, -1, -1):
			if beds[k]["kind"] != "wall":
				continue
			rise = beds[k]["rise_m"] if beds[k].get("rise_m") is not None else float(np.median(high)) - sum(b["rise_m"] for b in beds[:-1])
			over = beds[k - 1] if k and beds[k - 1]["kind"] == "slope" else None
			need = 0.87 * (rise + (over["rise_m"] if over else 0.0)) / tan - 4.0
			best = []
			for at in np.arange(26.0, long_ - 25.0, 5.0):
				if any(b == k and e == q and abs(at - v) < 9 for b, e, v in never):
					continue
				near = (np.abs(along - at) < 3) & (side == q) & (far < 90)
				if near.sum() < 20 or (np.median(bend[near]) if np.ndim(bend) else 0.0) > 0.12:		# (never at the turn of an inner bank: there all its beds stand on one point)
					continue
				wide = float(np.median(widths[k - 1][near])) if over else need
				land = float(np.median(widths[k + 1][near])) if k + 1 < len(beds) else 30.0
				o = int(np.argmin(np.abs(s - at)))
				ray = drawn[o] + np.array((-way[o, 1], way[o, 0])) * q * np.array((25.0, 50.0, 80.0))[:, None]		# (as the ground lies, not along the river: at a bend an inner bank's ways all led to one place)
				close = min((float(np.linalg.norm(ray[:, None] - t[None], axis=2).min()) for t in taken), default=1e9)
				best.append((min(wide, need) + 0.6 * min(land, 22.0) - 120.0 * (land < 11) - 1.5 * max(0.0, 66.0 - close), at, wide, ray))
			best.sort(reverse=True)
			for score, at, wide, ray in best[:1] if w["ways"] == 1 else best:
				if sum(c["bed"] == k and c["side"] == q for c in out) >= w["ways"]:
					continue
				taken.append(ray)
				out.append({"bed": k, "side": q, "s": float(at), "more": max(0.0, need + 2.0 - wide) if over else 0.0})
	return out


def cut_way(ground, c, drawn, way, s, beds, top, foot, paint, w, seed):
	"""A fallen piece of a wall: a chute of rubble at way_deg from the ledge under it (or the floor) back to where the slope over it comes down to it. Its sides are walls as far as its bed is hard, slopes over that."""
	k = c["bed"]
	i = int(np.argmin(np.abs(s - c["s"])))
	n = np.array((-way[i, 1], way[i, 0])) * c["side"]
	ray = drawn[i] + n * np.arange(0.0, 170.0, 0.5)[:, None]
	z, zt = ground.z(ray), ground.z(ray, top)
	down = sum(b["rise_m"] for b in beds[:k])
	last = beds[k].get("rise_m") is None or k == len(beds) - 1
	low = ground.z(ray, foot) if last else zt - down - beds[k]["rise_m"]
	up = np.flatnonzero(z > low + 2.0)
	if not len(up):
		return None
	at = drawn[i] + n * (up[0] * 0.5 - 4.0)
	head, tan, z0 = float((zt - down)[up[0]]), math.tan(math.radians(w["way_deg"])), float(ground.z(at))
	if z0 < float(low[up[0]]) - 5.0:
		c["bad"] = True
		return None
	# (straight back, or askew: whichever comes out on the slope over it with the least of a bay; askew it is longer, so less steep)
	best = None
	for skew in (0.0, 14.0, -14.0, 26.0, -26.0, 38.0, -38.0, 48.0, -48.0):
		path = [at]
		for q in range(1, 120):
			a = math.radians(skew) * float(smooth(5.0, 15.0, q)) + 0.10 * math.sin(q * 0.17)
			path.append(path[-1] + np.array((n[0] * math.cos(a) - n[1] * math.sin(a), n[0] * math.sin(a) + n[1] * math.cos(a))))
		path = np.array(path)
		q = np.round((path - ground.at) / ground.cell).astype(int)
		ok = ((q >= 1) & (q < np.array(ground.h.shape) - 1)).all(1)
		on = ok & (ground.zone[tuple(np.clip(q, 0, np.array(ground.h.shape) - 1).T)] == k - 1) & (np.arange(120) > 10)
		if not on.any():
			continue
		first = int(np.argmax(on))
		stop = first + int(np.argmin(np.append(on[first:], False)))
		rise = (ground.z(path) - z0)[first:stop] / np.arange(first, stop)
		fits = np.flatnonzero(rise <= tan)
		m = int(fits[0]) if len(fits) else int(rise.argmin())
		short = 0.0 if len(fits) else float((ground.z(path[first + m]) - z0) / tan - (first + m)) * math.cos(math.radians(skew))
		cost = short + 0.12 * abs(skew) * (short == 0) + 0.05 * (first + m)
		if best is None or cost < best[0]:
			best = (cost, short, path[:first + m + 1], float(rise[m]))
	if best is None:
		c["bad"] = True
		return None
	if float(ground.z(best[2][-1])) - z0 < 0.5 * (head - float(low[up[0]])):		# (it came out at once: the end of the line, not a wall)
		c["bad"] = True
		return None
	c["short"] = best[1] if k else 0.0
	path, tan = best[2], best[3]
	cut, p = ground.window(path, 34.0)
	v, j = cKDTree(path).query(p)
	inside = (j > 0) & (j < len(path) - 1)
	t = np.gradient(path, axis=0)
	t /= np.linalg.norm(t, axis=1, keepdims=True)
	j = j + ((p - path[j]) * t[j]).sum(-1)		# (between two points of the path: by the nearest alone, its floor was a stair)
	floor = z0 + tan * np.maximum(j - 1.5, 0.0)
	half = w["way_m"] / 2 * (1 + 0.14 * field(seed + 1, 13.0, p)) * (1 + 0.35 * j / len(path))
	deep = head - floor
	steep = 0.72 + 3.6 * smooth(w["least_m"] + 0.5, w["least_m"] + 2.5, deep)		# (steep only where a wall is read there and rock stands before it)
	side_ = np.maximum(v - half, 0.0)
	hard = np.maximum(deep, 0.0) / steep		# (how far out its side reaches the head of the hard bed: over it the slope lies as rubble does)
	carved = floor + 0.35 * np.minimum(v / half, 1.0) ** 2 + 0.10 * field(seed + 2, 7.0, p) + np.where(side_ < hard, side_ * steep, np.maximum(deep, 0.0) + (side_ - hard) * 0.72)
	lower = inside & (carved < ground.h[cut])
	ground.h[cut] = np.where(lower, carved, ground.h[cut])
	on = inside & (v < half + 0.8) & (carved < ground.h[cut] + 0.5)
	paint[cut][..., 1] = np.maximum(paint[cut][..., 1], on * smooth(half + 0.8, half - 1.5, v) * 0.85)
	paint[cut][..., 0] = np.maximum(paint[cut][..., 0], on)
	ground.fall[cut] = np.where(on, 1.0 - j / len(path), ground.fall[cut])
	ground.zone[cut] = np.where(on, k, ground.zone[cut])
	return {"bed": beds[k].get("name", str(k)), "bank": "left" if c["side"] > 0 else "right", "path": path, "half": float(w["way_m"] / 2), "z": z0, "tan": tan, "more_m": round(c["more"], 1)}


def brow(f, w, seed_at):
	"""How far each cell is past the curve where f is 0, once its turns are no tighter than nose_m outward and recess_m inward, and its islands are gone."""
	cell = w["cell_m"]
	grown = lambda m, r: distance_transform_edt(~m) * cell <= r
	m = f > 0
	m = ~grown(~grown(m, w["recess_m"]), w["recess_m"])		# (closed: a recess narrower than the pieces is rock)
	m = grown(~grown(~m, w["nose_m"]), w["nose_m"])
	which, count = label(m)
	if count > 1:
		keep = np.bincount(which[seed_at]) if seed_at is not None else np.bincount(which.ravel())
		keep[0] = 0
		m = which == keep.argmax()
	rock, count = label(~m)
	size = np.bincount(rock.ravel())
	m |= (size[rock] * cell * cell < 1500) & ~m
	return gaussian_filter((distance_transform_edt(m) - distance_transform_edt(~m)) * cell, 1.3 / cell)


def _left(way, void):
	"""Whether the void is on the side the first turn of the axes (x toward y) leads to."""
	return float(np.mean(way[:, 0] * void[1] - way[:, 1] * void[0])) > 0


def trace(f):
	"""The lines where a field on a grid is 0, in cells: each cell cut in two triangles, a piece of line in each, then joined end to end."""
	nx, ny = f.shape
	i = np.arange(nx * ny).reshape(nx, ny)
	tri = np.concatenate([np.stack([a.ravel() for a in t], 1) for t in ((i[:-1, :-1], i[1:, :-1], i[:-1, 1:]), (i[1:, 1:], i[1:, :-1], i[:-1, 1:]))])
	v = f.ravel()
	up = v[tri] > 0
	tri, up = tri[(up.sum(1) % 3) > 0], up[(up.sum(1) % 3) > 0]
	alone = np.where(up.sum(1) == 1, up.argmax(1), (~up).argmax(1))
	a = tri[np.arange(len(tri)), alone]
	ends = [np.sort(np.stack((a, tri[np.arange(len(tri)), (alone + k) % 3]), 1), 1) for k in (1, 2)]
	keys = [e[:, 0].astype(np.int64) * nx * ny + e[:, 1] for e in ends]
	at = {}
	for e, key in zip(ends, keys):
		w = v[e[:, 0]] / (v[e[:, 0]] - v[e[:, 1]])
		p = np.stack(np.unravel_index(e[:, 0], f.shape), 1) * (1 - w[:, None]) + np.stack(np.unravel_index(e[:, 1], f.shape), 1) * w[:, None]
		at.update(zip(key.tolist(), p.tolist()))
	near = {}
	for one, two in zip(*(k.tolist() for k in keys)):
		near.setdefault(one, []).append(two)
		near.setdefault(two, []).append(one)
	out, seen = [], set()
	for first in [k for k, n in near.items() if len(n) == 1] + list(near):
		if first in seen:
			continue
		path, here = [], first
		while here is not None:
			seen.add(here)
			path.append(at[here])
			here = next((n for n in near[here] if n not in seen), None)
		if len(path) > 3:
			out.append(np.array(path))
	return out


def even(p, step):
	s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))))
	t = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1))
	return np.stack([np.interp(t, s, p[:, k]) for k in range(p.shape[1])], 1)


def read(ground, table):
	"""The walls of a height map: [{"name", "bed", "face_deg", "line": [{"at", "foot", "head"}, ...]}, ...], the void on the right of who follows a line with x to the east and y to the north."""
	places = ground.places()
	dip = dip_of(table)
	low = dip(places)
	steep, least, long_ = math.tan(math.radians(table.get("steep_deg", 55.0))), table.get("least_m", 8.0), table.get("long_m", 14.0)
	out, taken = [], np.zeros(ground.h.shape, bool)
	asked = []
	for k, bed in enumerate(table["beds"]):
		first, thick = bed["top_m"] * 0.6 + bed["foot_m"] * 0.4, bed["top_m"] - bed["foot_m"]
		step = table.get("levels_m", max(least, 6.0) if thick > ONE_LEVEL_M else 0.0)
		more = np.arange(max(bed["foot_m"], float((ground.h + low).min())) + step / 2, min(bed["top_m"], float((ground.h + low).max())), step) if step else ()
		asked += [(k, bed, first, False)] + [(k, bed, float(v), True) for v in more]
	for k, bed, level, again in asked:
		under = table["beds"][k + 1]["top_m"] if k + 1 < len(table["beds"]) else -1e9
		for path in trace(ground.h - (level - low)):
			p = path * ground.cell + ground.at
			if len(p) < 6:
				continue
			p = even(p, 1.0)
			p = np.stack([gaussian_filter1d(p[:, a], 2.5, mode="nearest") for a in (0, 1)], 1)
			t = np.gradient(p, axis=0)
			t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
			void = np.stack((t[:, 1], -t[:, 0]), 1)
			if np.median(ground.z(p + void * 2) - ground.z(p - void * 2)) > 0:
				p, void = p[::-1], -void[::-1]
			shift, reach = dip(p), 1.5
			ends = []
			for sign in (1.0, -1.0):		# (from the middle of the face, out to its foot, then in to its head: where it is no longer steep)
				off, done = np.zeros(len(p)), np.zeros(len(p), bool)
				for _ in range(int(40 / 0.5)):
					here = ground.z(p + void * (sign * off)[:, None])
					done |= sign * (here - ground.z(p + void * (sign * (off + reach))[:, None])) < reach * steep * 0.8
					done |= (here < under - shift + 0.5) if sign > 0 else (here > bed["top_m"] - shift + 3.0)
					if done.all():
						break
					off = np.where(done, off, off + 0.5)
				ends.append(gaussian_filter1d(np.minimum(off, 40.0), 1.5, mode="nearest"))
			foot_at, head_at = p + void * ends[0][:, None], p - void * ends[1][:, None]
			foot = np.maximum(ground.z(foot_at), under - shift)
			head = np.minimum(ground.z(head_at), bed["top_m"] - shift + 0.3)
			rise, lean = head - foot, ends[0] + ends[1]
			keep = (ends[0] + ends[1] > 0) & (rise > least) & (rise > lean * steep) & (ground.z(p, ground.keep.astype(float)) > 0.5)
			if again:		# (a face another level has already read)
				i, j = np.clip(np.round((p - ground.at) / ground.cell).astype(int), 0, np.array(taken.shape) - 1).T
				keep &= ~taken[i, j]
			keep = median_filter(keep.astype(int), size=9, mode="nearest") > 0
			edges = np.flatnonzero(np.diff(np.concatenate(([0], keep.astype(int), [0]))))
			for a, b in zip(edges[::2], edges[1::2]):
				if b - a < long_:
					continue
				for t in np.arange(0, 1.01, 0.5 * ground.cell / max(1.0, float(lean[a:b].max()))):
					i, j = np.clip(np.round((foot_at[a:b] * (1 - t) + head_at[a:b] * t - ground.at) / ground.cell).astype(int), 1, np.array(taken.shape) - 2).T
					for u in (-1, 0, 1):
						taken[i + u, j], taken[i, j + u] = True, True
				q = np.concatenate((foot_at[a:b], foot[a:b, None], head[a:b, None]), 1)
				q[:, 2:] = gaussian_filter1d(q[:, 2:], 1.5, axis=0, mode="nearest")
				q[:, :2] = gaussian_filter1d(q[:, :2], 1.5, axis=0, mode="nearest")
				if again and np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1).sum() < 7.0:		# (the back of a gully: its foot closes on itself, no storey stands there; the planner's last step fills it)
					continue
				out.append({"name": "%s_%d" % (bed["name"], sum(o["bed"] == bed["name"] for o in out)), "bed": bed["name"], "face_deg": round(min(89.0, math.degrees(math.atan(float(np.median(rise[a:b] / np.maximum(lean[a:b], 0.1)))))), 1),
					"line": [{"at": [round(float(v[0]), 2), round(float(v[1]), 2)], "foot": round(float(v[2]), 2), "head": round(float(v[3]), 2)} for v in even(q, 3.0)]})
	return out


def clefts(line, cloud, w, rng):
	"""Where a wall as it stands is deeply cut at its foot, or, where it is nowhere, at uneven steps: [s, ...]. cloud: its rock, in the world."""
	near = cloud[(cloud[:, 2] > line.foot.min() - 1) & (cloud[:, 2] < line.foot.max() + 8)]
	out = np.full(len(line.s), -9.0)
	if len(near):
		_, i = cKDTree(line.at).query(near[:, :2])
		up = (near[:, 2] > line.foot[i] + 0.5) & (near[:, 2] < line.foot[i] + 7)
		t = np.gradient(line.at, axis=0)
		t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
		np.maximum.at(out, i[up], ((near[up, :2] - line.at[i[up]]) * np.stack((t[i[up], 1], -t[i[up], 0]), 1)).sum(1))
	deep = median_filter(out, size=41, mode="nearest") - out
	order, taken = np.argsort(-deep), []
	for k in order:
		s = line.s[k]
		if deep[k] < 0.8 or not 4 < s < line.long - 4:
			continue
		if all(abs(s - t) > rng.uniform(*w["gully_every_m"]) for t in taken):
			taken.append(float(s))
	return sorted(taken)


def voids(line):
	"""The way out of a wall at each point of its line."""
	t = np.gradient(line.at, axis=0)
	t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
	return np.stack((t[:, 1], -t[:, 0]), 1)


def rock_top(ground, laid, pieces, turned):
	"""The highest rock over each cell of the ground, metres; -1e9 where there is none."""
	out = np.full(ground.h.shape, -1e9)
	for p in laid:
		if p["role"] == "stone":
			continue
		c = turned(pieces[p["mesh"]].cloud, p)
		q = np.round((c[:, :2] - ground.at) / ground.cell).astype(int)
		ok = ((q >= 0) & (q < out.shape)).all(1)
		np.maximum.at(out, (q[ok, 0], q[ok, 1]), c[ok, 2])
	low = np.where(out < -1e8, 1e9, out)
	full = -grey_erosion(-out, size=3)
	return np.where((out < -1e8) & (grey_erosion(np.where(low > 1e8, 1e9, 0.0), size=3) < 1), full, out)		# (a hole of one cell in the net of its points is no hole)


def laid_back(top, step, rounds):
	"""The highest a slope can be over some cells whose height is told (1e9 elsewhere), rising from them by step a cell at the most."""
	out = top.copy()
	for _ in range(rounds):
		was = out.copy()
		for axis in (0, 1):
			for way in (1, -1):
				near = np.roll(out, way, axis)
				out = np.minimum(out, near + step)
		for way in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
			out = np.minimum(out, np.roll(out, way, (0, 1)) + step * 1.414)
		if np.array_equal(was, out):
			break
	return out


def at_rest(ground, lines, w, rounds=450):
	"""Loose ground lies no steeper than lie_deg and a little: what is, slides, a grain at a time, from the high to the low, and stops against rock. A bank no rock stands before had been a pale smooth face."""
	at = np.concatenate([l.at for l in lines])
	cut, p = ground.window(at, 36.0)
	h, most = ground.h[cut], math.tan(math.radians(w["lie_deg"] + 3.0)) * ground.cell
	free = ((ground.rock[cut] < h + 0.1) & (cKDTree(at).query(p)[0] < 35.0) & (ground.paint[cut][..., 3] > 0.55)).astype(float)
	was = h.copy()
	for _ in range(rounds):
		for axis in (0, 1):
			a, b = (slice(None, -1), slice(1, None)) if axis == 0 else ((slice(None), slice(None, -1)), (slice(None), slice(1, None)))
			d = h[a] - h[b]
			go = 0.42 * np.sign(d) * np.maximum(np.abs(d) - most, 0.0) * free[a] * free[b]
			h[a] -= go
			h[b] += go
	fell = np.abs(h - was)
	ground.paint[cut][..., 1] = np.maximum(ground.paint[cut][..., 1], 0.8 * smooth(0.4, 1.6, fell))
	ground.paint[cut][..., 0] = np.maximum(ground.paint[cut][..., 0], smooth(0.2, 1.0, fell))


def no_bank(ground, lines, feet, front=16.0, reach=6.0, steep=44.0):
	"""No ground stands up before a face: near a wall it rises no steeper than a heap would. Before calm faces, with no broken prism at their foot, the ground's own wall showed as brown spikes of 10 m, their picture stretched.
	feet: for each wall, by its number, points of the undersides of its rock: the ground stays a metre over them (the line's own foot is no such bound: rock goes down 5 to 30 m under it, and the spikes stood up to it).
	front: how far before the line, metres: rock stands out up to 9 m before it, and the spikes are at its face. reach: how far a cell is told by its neighbours, metres. A spike is narrow; told from farther, by the gorge past the brink of its bench, the rule dug a trench of 20 m and the wall hung over it.
	Returns how many square metres went down by more than a metre."""
	went, grade = 0.0, math.tan(math.radians(steep))
	for line in lines:
		void, rock = voids(line), feet.get(line.n)
		if rock is None or not len(rock):
			continue
		cut, p = ground.window(line.at, front + reach + 4.0)
		d, i = cKDTree(line.at).query(p)
		back = -((p - line.at[i]) * void[i]).sum(-1)
		ours = (i > 2) & (i < len(line.s) - 3) & (ground.paint[cut][..., 3] > 0.55)
		near = ours & (d < front) & (back < np.maximum(line.back[i], 1.0))
		h, under = ground.h[cut], np.minimum(rock[cKDTree(rock[:, :2]).query(p)[1], 2] + 1.0, line.foot[i])
		most = laid_back(np.where(ours & (d < front + reach) & (h > under - grade * np.maximum(-back, 0.0) - 2.0), h, 1e9), grade * ground.cell, int(reach / ground.cell))
		new = np.where(near, np.minimum(h, np.maximum(most, under)), h)
		fell = h - new
		ground.h[cut] = new
		ground.paint[cut][..., 1] = np.maximum(ground.paint[cut][..., 1], 0.8 * smooth(0.4, 1.6, fell))
		ground.paint[cut][..., 0] = np.maximum(ground.paint[cut][..., 0], smooth(0.2, 1.0, fell))
		went += float((fell > 1.0).sum()) * ground.cell ** 2
	return round(went)


def no_pit(ground, lines, far=26.0, deep=0.5):
	"""No pit behind a brow: the ground goes down behind the rock that hides it, and where that rock is less deep than its neighbours the hole was open to the sky, square, its sides one stretched picture.
	What rock and ground close all round is filled to the brim it would spill over. Returns how many square metres were."""
	went = 0.0
	for line in lines:
		void = voids(line)
		cut, p = ground.window(line.at, far)
		d, i = cKDTree(line.at).query(p)
		back = -((p - line.at[i]) * void[i]).sum(-1)
		top = np.maximum(ground.h[cut], ground.rock[cut])
		brim, seen = top.copy(), np.zeros(top.shape, bool)
		seen[[0, -1]] = seen[:, [0, -1]] = True
		heap = [(float(top[a, b]), int(a), int(b)) for a, b in np.argwhere(seen)]
		heapq.heapify(heap)
		while heap:
			z, a, b = heapq.heappop(heap)
			for a2, b2 in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)):
				if 0 <= a2 < top.shape[0] and 0 <= b2 < top.shape[1] and not seen[a2, b2]:
					seen[a2, b2] = True
					brim[a2, b2] = max(z, top[a2, b2])
					heapq.heappush(heap, (float(brim[a2, b2]), a2, b2))
		pit = (brim - top > deep) & (d < far) & (back > 0.5) & (ground.paint[cut][..., 3] > 0.55)
		ground.h[cut] = np.where(pit, brim - 0.15, ground.h[cut])
		ground.paint[cut][..., 0] = np.maximum(ground.paint[cut][..., 0], pit)
		went += float(pit.sum()) * ground.cell ** 2
	return round(went)


def fallen(ground, spots, rock, ours=True):
	"""What fell from an event onto a slope: loose ground against the back of its hollow, at its angle of rest, until it meets the slope; then blocks down the slope, wider as they go. Tells scree.py where (ground.fresh, 0 to 1).
	spots: wall_line.falls. rock: the points of the storeys. ours: whether the ground may be raised. Returns what was made, a line a fall."""
	ground.fresh, out = np.zeros(ground.h.shape), []
	tree = cKDTree(rock)
	for n, spot in enumerate(spots):
		x, y = spot["x"], np.array((-spot["x"][1], spot["x"][0]))
		run, head = spot["deep"] + 2.2 * spot["tall"], x * spot["back"] + y * spot["mid"]
		cut, p = ground.window(np.stack((head, head + x * run)), spot["wide"])
		o, v = (p - head) @ x, np.abs((p - head) @ y)
		u = o / run
		half = 0.5 * spot["wide"] * (0.8 + 0.75 * np.clip(u, 0, 1)) * (1 + 0.22 * field(610 + n, 7.0, p))
		h = ground.h[cut].copy()
		# (the ground's own face, behind the wall, came through the back of the hollow as planks 40 m high: it goes down there, where rock covers it)
		plank = ours & (h > spot["low"] + 0.9 * spot["tall"]) & (o > -5) & (o < spot["deep"]) & (v < half + 4) & (ground.rock[cut] > h - 1.5)
		h = np.where(plank, spot["low"] + 0.5 * spot["tall"], h)
		z = spot["low"] + 0.6 * spot["tall"] - 0.7 * np.maximum(o, 0) - 0.45 * np.maximum(v - 0.2 * spot["wide"], 0) + 0.25 * field(630 + n, 3.0, p)
		# (the ground behind the rock's own face is no floor of the hollow: what is open has a man's room over it)
		able = lambda q: (q < spot["low"] + 0.9 * spot["tall"]) & (tree.query(np.concatenate((p, (q + 1.6)[..., None]), -1))[0] > 0.9)
		if ours:
			up = np.maximum(h, np.where((o > -1.5) & (u < 1) & (v < half + 2), z, -1e9))
			h = np.where(able(up), up, h)
		was, ground.h[cut] = ground.h[cut].copy(), h
		open_ = able(ground.h[cut])
		fresh = smooth(-1.0, 0.5, o) * smooth(1.0, 0.45, u) * smooth(1.05, 0.7, v / half) * (0.55 + 0.45 * smooth(-0.8, 0.6, field(620 + n, 5.0, p))) * open_
		ground.fresh[cut] = np.maximum(ground.fresh[cut], fresh)
		ground.paint[cut][..., 1] = np.maximum(ground.paint[cut][..., 1], 0.8 * fresh)
		ground.fall[cut] = np.where(fresh > 0.05, 0.6 + 0.4 * np.clip(u, 0, 1), ground.fall[cut])
		out.append({"mesh": spot["mesh"], "over_m": spot["over_m"], "raised_m": round(float((h - was).max()), 1), "planks_m2": round(float(plank.sum()) * ground.cell ** 2), "on_m2": round(float((fresh > 0.3).sum()) * ground.cell ** 2)})
	return out


def walks(ground, ways, body):
	"""Each way as it stands once all is laid: how wide it is at its narrowest for a walker who climbs no more than body's slope_deg, how steep."""
	out = []
	over = np.where((ground.rock > ground.h + 0.1), ground.rock, ground.h)		# (he walks on the rock where it is over the ground)
	for x in ways:
		cut, p = ground.window(x["path"], 24.0)
		z = over[cut]
		e = max(1, int(round(1.6 / ground.cell)))
		gx, gy = (np.abs(np.roll(z, -e, a) - np.roll(z, e, a)) / (2 * e * ground.cell) for a in (0, 1))
		ok = np.hypot(gx, gy) < math.tan(math.radians(body["slope_deg"]))
		ok[[0, -1]] = ok[:, [0, -1]] = False
		room = distance_transform_edt(ok) * ground.cell
		one, two = (np.linalg.norm(p - x["path"][k], axis=-1) < 4.0 for k in (1, max(2, len(x["path"]) - 6)))
		wide = 0.0
		for r in np.arange(0.5, 9.0, 0.25):
			which, _ = label(room >= r)
			if not (set(np.unique(which[one])) & set(np.unique(which[two]))) - {0}:
				break
			wide = 2 * r
		zs = ground.z(x["path"][:max(8, len(x["path"]) - 5)])		# (its last metres are the rubble at the foot of the wall over it)
		k = max(1, min(5, len(zs) - 1))
		out.append({"bed": x["bed"], "bank": x["bank"], "at": [round(float(v), 1) for v in x["path"][0]], "to": [round(float(v), 1) for v in x["path"][-1]], "climbs_m": round(float(zs[-1] - zs[0]), 1), "wide_m": round(float(wide), 1),
			"deg": round(math.degrees(math.atan(float((zs[-1] - zs[0]) / (len(zs) - 1)))), 1), "steepest_deg": round(math.degrees(math.atan(float(np.max(zs[k:] - zs[:-k])) / k)), 1), "bay_m": x["more_m"]})
	return out


def behind(ground, w):
	"""The ground as far back as it will be taken behind its walls."""
	size = 2 * int(round(w["behind_m"] / ground.cell)) + 1
	return Ground(grey_erosion(ground.h, size=(size, size)), ground.at, ground.cell)


def dress(ground, lines, laid, pieces, turned, w, rng, seat=None):
	"""Gullies, cones and aprons under the walls as they stand. Returns what was made: {"gullies", "cones", ...}. seat: what raises the ground to the feet that hang."""
	rock = rock_top(ground, laid, pieces, turned)
	ground.rock = rock
	if w["behind_m"]:
		for n, line in enumerate(lines):
			void = voids(line)
			cut, p = ground.window(line.at, 26.0)
			d, i = cKDTree(line.at).query(p)
			back = -((p - line.at[i]) * void[i]).sum(-1)
			# (the ground's own face goes down behind the rock that stands before it, as far back as that rock stands there)
			gone = (d < line.back[i] + 1.5) & (back > -1.6) & (back < line.back[i]) & (i > 2) & (i < len(line.s) - 3) & (ground.h[cut] > line.foot[i])
			ground.h[cut] = np.where(gone, np.minimum(ground.h[cut], line.foot[i] - 0.3), ground.h[cut])
			# (rock is bare from the brow back to where the slope over it runs out on it: here a step, there several, never one ribbon. The slope meets the rock's head at a shallow angle, and no bank of the ground stands over it)
			run = w["bare_rim_m"][0] + (w["bare_rim_m"][1] - w["bare_rim_m"][0]) * smooth(-0.6, 1.6, field(80 + n, 23.0, line.at) + 0.5 * field(81 + n, 8.0, line.at)) ** 1.3
			edge = line.back + run
			head = np.minimum(rock[cut], line.head[i] + 0.3)
			head = np.where(head > line.head[i] - 6.0, head, line.head[i] - 1.0) - 0.35
			slope = (d < 25) & (back > -0.5) & (ground.h[cut] < line.head[i] + 0.85 * np.maximum(back, 0) + 3.0)
			top = laid_back(np.where(slope & (back <= edge[i]) & (d < edge[i] + 1.0), head, 1e9), 0.74 * ground.cell, int(26 / ground.cell))		# (a wall at a time: told by the head of the wall under it, a plateau went down to that one)
			ground.h[cut] = np.where(slope, np.minimum(ground.h[cut], top + 0.12 * field(83, 5.0, p)), ground.h[cut])
		if seat:
			seat(ground)
		at_rest(ground, lines, w)
	base = ground.h.copy()
	# (rubble thins out toward the brow under it, and none hangs past it: carried on, a cone was a pillar of stones before the wall below; cut short, a pleated curtain along the ledge)
	most_here, flat = np.full(base.shape, 99.0), ground.places().reshape(-1, 2)
	for bed in {l.bed for l in lines}:
		some = [l for l in lines if l.bed == bed]
		brow_, high = np.concatenate([l.at for l in some]), np.concatenate([l.head for l in some])
		d, i = cKDTree(brow_).query(flat, distance_upper_bound=60.0)
		z = base.reshape(-1)
		near = (d < 60) & (z > np.append(high, 1e9)[i] - 3.0) & (z < np.append(high, -1e9)[i] + 45.0)
		most_here = np.minimum(most_here, np.where(near, 0.32 * np.maximum(d - 2.0, 0.0), 99.0).reshape(base.shape))
	most_here = np.minimum(most_here, 0.65 * np.maximum(distance_transform_edt(ground.paint[..., 3] > 0.55) * ground.cell - 1.0, 0.0))		# (and toward the river, that keeps its bed: a heap cut by it stood as a 5 m wall)
	most_here = gaussian_filter(np.minimum(most_here, 9.0), 1.0)
	made = {"gullies": 0, "gully_m": 0.0, "cones": 0}
	tan = lambda: math.tan(math.radians(rng.uniform(*w["rubble_deg"])))

	def lay(cut, z, most):
		"""Rubble up to z, no thicker than most."""
		more = np.minimum(np.minimum(z, base[cut] + most_here[cut]) - ground.h[cut], most) * smooth(most + 5.0, most + 1.0, z - base[cut])
		more = gaussian_filter(np.maximum(more, 0.0), 0.7)		# (a heap cut short in one cell was a fluted wall)
		ground.paint[cut][..., 1] = np.maximum(ground.paint[cut][..., 1], smooth(-0.05, 0.45, more) * (more > 0))
		ground.h[cut] += np.maximum(more, 0.0)

	def rubble(at, rise, slope):
		"""A cone whose head is the mouth of its cleft, in the rock: straight down at its angle, hollow at its foot, three times as wide as it is high. It is cut by the wall behind it, so half of it is seen."""
		low = float(ground.z(at, base))
		far = 1.21 * rise / slope		# (straight for two thirds of its length; what is left eases to the ground)
		cut, p = ground.window(np.array([at]), far + 1.0)
		rel = p - at
		turn = np.arctan2(rel[..., 1], rel[..., 0])
		a, b = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
		d = np.linalg.norm(rel, axis=-1) * (1 + 0.07 * np.sin(3 * turn + a) + 0.04 * np.sin(8 * turn + b))
		u = d / far
		fall = np.where(u < 0.65, 1 - 1.21 * u, 1.21 * np.maximum(1 - u, 0) ** 2 / 0.7)
		z = low + rise * fall + 0.10 * np.sin(17 * turn + b) * np.minimum(u * 3, 1) * (u < 0.9)
		was = ground.h[cut].copy()
		lay(cut, np.where(u < 1, z, -1e9), rise + 1.5)
		ground.fall[cut] = np.where((ground.h[cut] > was + 0.05) & (u < 1), np.clip(u, 0, 1), ground.fall[cut])
		made["cones"] += 1

	for n, line in enumerate(lines):
		mine = [p for p in laid if p["wall"] == n and p["role"] in ("storey", "block")]
		if not mine:
			continue
		cloud = np.concatenate([turned(pieces[p["mesh"]].cloud[::4], p) for p in mine])
		t = np.gradient(line.at, axis=0)
		t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
		void = np.stack((t[:, 1], -t[:, 0]), 1)
		# along the foot, rubble of uneven height: none where the wall goes on down
		open_ = ground.z(line.at + void * 5, base) > line.foot - 5.5
		tall = np.maximum(0, w["apron_rise_m"] * (1.0 + 1.2 * field(90 + n, 34.0, line.at) + 0.6 * field(91 + n, 11.0, line.at))) * open_
		cut, p = ground.window(line.at, 14.0)
		d, i = cKDTree(line.at).query(p)
		out = ((p - line.at[i]) * void[i]).sum(-1)
		z = np.where((out > -1.0) & (d < 14) & (tall[i] > 0.3) & (i > 0) & (i < len(line.s) - 1), line.foot[i] + tall[i] - np.maximum(out - 1.0, 0) * 0.7 + 0.18 * field(92 + n, 3.4, p), -1e9)
		lay(cut, z, 6.0)
		for s in clefts(line, cloud, w, rng):
			k = int(np.argmin(np.abs(line.s - s)))
			if not open_[k] or any(np.linalg.norm(x["path"] - line.at[k], axis=1).min() < 11 for x in ground.ways):
				continue
			mouth = line.at[k] - void[k] * 1.0
			room = next((e for e in np.arange(3.0, 30.0, 1.0) if float(ground.z(line.at[k] + void[k] * e, ground.paint[..., 3])) < 0.6 or ground.z(line.at[k] + void[k] * e, base) < line.foot[k] - 0.55 * e - 3), 30.0)
			start, way = line.at[k] + void[k] * 2.0, void[k]
			path, here = [start], start.copy()
			wind = rng.uniform(0, 6)
			for step in range(110):
				e = 2.0
				down = -np.array([ground.z(here + (e, 0), base) - ground.z(here - (e, 0), base), ground.z(here + (0, e), base) - ground.z(here - (0, e), base)]) / (2 * e)
				steep = np.linalg.norm(down)
				if step > 9 and (steep < 0.2 or steep > 1.9):
					break
				side = np.array((-way[1], way[0])) * 0.45 * math.sin(step * 0.16 + wind)
				way = way * 0.72 + 0.28 * (down / max(steep, 1e-6)) + side * 0.25
				way /= np.linalg.norm(way)
				here = here + way
				path.append(here)
			path = np.array(path)
			fell = float(ground.z(path[0], base) - ground.z(path[-1], base))
			if fell > 4 and len(path) > 8:
				deep = rng.uniform(*w["gully_m"])
				cut, p = ground.window(path, 9.0)
				d, i = cKDTree(path).query(p)
				wide = (1.3 + 0.9 * deep) * (0.55 + 0.45 * np.minimum(1, i / 14.0)) * (1 + 0.25 * field(int(rng.random() * 1e6), 8.0, p))
				depth = deep * smooth(-2, 9, i) * (1 - 0.6 * smooth(len(path) - 9, len(path), i)) * np.clip(1 - d / wide, 0, 1) ** 0.85
				bank = 0.22 * deep * np.exp(-((d - wide * 1.15) / (0.35 * wide)) ** 2) * smooth(3, 12, i) * smooth(len(path), len(path) - 6, i)
				ground.h[cut] += bank - depth
				ground.paint[cut][..., 2] = np.maximum(ground.paint[cut][..., 2], np.clip(depth / max(deep, 0.1) * 1.4, 0, 1))
				ground.paint[cut][..., 1] *= 1 - 0.7 * np.clip(depth / max(deep, 0.1), 0, 1)
				made["gullies"] += 1
				made["gully_m"] += len(path)
				# what went down it lies at the foot of the wall it falls over, against that wall. Where the slope ends on a floor there is no cone: with nothing behind it, it was a dome
				end = path[-1]
				under_ = [(float(d.min()), o, int(d.argmin())) for o in lines if o is not line for d in [np.linalg.norm(o.at - end, axis=1)]]
				far, other, at = min(under_, key=lambda q: q[0]) if under_ else (99.0, None, 0)
				if far < 10 and other.foot[at] < ground.z(end, base) - 9 and 3 < at < len(other.s) - 4:
					rubble(other.at[at] - voids(other)[at] * 1.0, rng.uniform(*w["cone_m"]) * (1.0 if other.foot[at] < line.foot.min() - 60 else 0.7), tan())
			slope_ = tan()
			rubble(mouth, max(1.2, min(rng.uniform(*w["cone_m"]) * (0.5 if fell > 4 else 1.0), 0.8 * room * slope_)), slope_)
	if w["behind_m"]:
		at_rest(ground, lines, w, 160)		# (a gully's sides slide too)
	for x in (x for x in ground.ways if "half" in x):		# (what was done to the walls beside it, a way's floor is as it was cut: at its mouth it had become a step)
		cut, p = ground.window(x["path"], 12.0)
		v, j = cKDTree(x["path"]).query(p)
		t = np.gradient(x["path"], axis=0)
		t /= np.linalg.norm(t, axis=1, keepdims=True)
		floor = x["z"] + x["tan"] * np.maximum(j + ((p - x["path"][j]) * t[j]).sum(-1) - 1.5, 0.0)
		on = smooth(x["half"] + 0.5, x["half"] - 1.5, v) * (j < len(x["path"]) - 6)
		ground.h[cut] += on * (np.clip(ground.h[cut], floor - 0.25, floor + 0.35) - ground.h[cut])
	ground.h = np.where(ground.paint[..., 3] < 0.5, np.minimum(ground.h, base), ground.h)		# (the river takes what reaches it)
	even_ = gaussian_filter(ground.h, 0.6)
	ground.h = np.where((np.abs(even_ - ground.h) < 0.4) & (ground.paint[..., 3] > 0.55), even_, ground.h)
	made["gully_m"] = round(made["gully_m"])
	return made


def ledges(lines, names):
	"""How wide each ledge is, from the foot of a bed's walls to the nearest rim under it, metres: the tenth, the middle and the ninth of ten, and the share that is under 4 m."""
	out = []
	for up, low in zip(names[:-1], names[1:]):
		a, b = ([l for l in lines if l.bed == n] for n in (up, low))
		if a and b:
			d, _ = cKDTree(np.concatenate([l.at for l in b])).query(np.concatenate([l.at for l in a]))
			out.append({"under": up, "p10_m": round(float(np.percentile(d, 10)), 1), "p50_m": round(float(np.median(d)), 1), "p90_m": round(float(np.percentile(d, 90)), 1), "died_percent": round(100 * float((d < 6).mean()), 1)})
	return out


def write(ground, path):
	"""The ground as one GLB (metres, y up), a point a cell, what it is in the colours of its points."""
	places = ground.places()
	p = np.stack((places[..., 0], ground.h, places[..., 1]), -1).reshape(-1, 3).astype("<f4")		# (y up: the engine turns it back)
	gx, gy = np.gradient(ground.h, ground.cell)
	normal = np.stack((-gx, np.ones_like(gx), -gy), -1).reshape(-1, 3)
	normal = (normal / np.linalg.norm(normal, axis=1, keepdims=True)).astype("<f4")
	n = ground.h.shape[1]
	i, j = np.meshgrid(np.arange(ground.h.shape[0] - 1), np.arange(n - 1), indexing="ij")
	q = (i * n + j).ravel()
	tri = np.concatenate((np.stack((q, q + 1, q + n), 1), np.stack((q + 1, q + n + 1, q + n), 1)))
	uv = (np.stack((p[:, 0], p[:, 2]), 1) / 10).astype("<f4")
	colour = (np.clip(ground.paint, 0, 1) * 255 + 0.5).astype(np.uint8).reshape(-1, 4)
	parts = [p.tobytes(), normal.tobytes(), uv.tobytes(), colour.tobytes(), tri.astype("<u4").tobytes()]
	views, at = [], 0
	for b in parts:
		views.append({"buffer": 0, "byteOffset": at, "byteLength": len(b)})
		at += len(b)
	said = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "ground"}], "buffers": [{"byteLength": at}], "bufferViews": views,
		"meshes": [{"name": "ground", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2, "COLOR_0": 3}, "indices": 4}]}],
		"accessors": [{"bufferView": 0, "componentType": 5126, "count": len(p), "type": "VEC3", "min": p.min(0).tolist(), "max": p.max(0).tolist()}, {"bufferView": 1, "componentType": 5126, "count": len(p), "type": "VEC3"},
			{"bufferView": 2, "componentType": 5126, "count": len(p), "type": "VEC2"}, {"bufferView": 3, "componentType": 5121, "normalized": True, "count": len(p), "type": "VEC4"},
			{"bufferView": 4, "componentType": 5125, "count": tri.size, "type": "SCALAR"}]}
	text = json.dumps(said).encode("ascii")
	text += b" " * (-len(text) % 4)
	with open(path, "wb") as f:
		f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + at) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", at, b"BIN\0") + b"".join(parts))


def load(file, table):
	if file.lower().endswith(".npy"):
		h = np.load(file)
	else:
		from PIL import Image
		h = np.asarray(Image.open(file)).astype(float) / 65535.0 * (table["high_m"] - table["low_m"]) + table["low_m"]
	out = Ground(h, table.get("at", [0, 0]), table["cell_m"])
	if table.get("made"):
		line = np.array(table["made"], float)
		p, one, two = out.places(), line[0] - line[1], line[-1] - line[-2]
		near = cKDTree(line).query(p)[1]
		out.keep = ~((near == 0) & ((p - line[0]) @ one > 0) | (near == len(line) - 1) & ((p - line[-1]) @ two > 0))
	return out


def bedded(source, table, rim, foot, soft="0.6"):
	"""A map's bedding in the words of the table: its levels are the tops of the weak beds, its dip is a rise and looks the other way, its joints are told from the east."""
	with open(source, encoding="utf-8") as f:
		said = json.load(f)
	b, joints = said["bedding"], said.get("joints", {})
	rim, foot, soft = float(rim), float(foot), float(soft)
	levels = sorted(v for v in b["levels"] if foot < v < rim)
	tops, feet = [*levels, rim + soft], [foot, *levels]
	out = {}
	if os.path.exists(table):
		with open(table, encoding="utf-8") as f:
			out = json.load(f)
	out["beds"] = [{"name": "bed_%d" % k, "top_m": round(top - soft, 2), "foot_m": low} for k, (top, low) in enumerate(reversed(list(zip(tops, feet)))) if top - soft > low]
	out["weak"] = [{"top_m": v, "hard_m": round(up - soft - v, 2)} for v, up in zip(levels, tops[1:])]
	out["dip"] = {"deg": round(math.degrees(math.atan(b.get("dip", 0.0))), 3), "to_deg": (b.get("turn", 0.0) + 180) % 360, "from": list(reversed(b["at"])) if "at" in b else [0, 0]}
	if "turn" in joints:
		out["joints_deg"] = [(90 - joints["turn"]) % 180, (180 - joints["turn"]) % 180]
	with open(table, "w", encoding="utf-8", newline="\n") as f:
		json.dump(out, f)
	print("%d hard beds, %d weak ones, %.2f degrees down to %g -> %s" % (len(out["beds"]), len(out["weak"]), out["dip"]["deg"], out["dip"]["to_deg"], table))


def made(source, height, table):
	"""A stack's ground as a height map a cell a cell_m, with the table of its beds and its river."""
	with open(source, encoding="utf-8") as f:
		said = json.load(f)
	w = dict(GROUND, face_deg=88.0, seed=7, least_m=8.0)
	w.update({k: v for k, v in said.get("words", {}).items() if k in w})
	ground = make(said, w, w["face_deg"], said.get("shelf_m", 3.0), w["seed"])
	top = float(said["top_m"]) if "top_m" in said else float(np.mean([p["head"] for p in said["line"]]))
	low = float(said["floor_m"]) if "floor_m" in said else 0.0 if "river" in said else float(np.mean([p["foot"] for p in said["line"]]))
	out, down = {"name": said["name"], "cell_m": w["cell_m"], "at": [float(v) for v in ground.at], "beds": [], "dip": said.get("dip"), "least_m": w["least_m"]}, 0.0
	beds = said.get("beds") or [{"kind": "wall", "rise_m": None}]
	for k, bed in enumerate(beds):
		rise = bed["rise_m"] if bed.get("rise_m") is not None else top - down - low
		if bed["kind"] == "wall":
			out["beds"].append({"name": bed.get("name", str(k)), "top_m": round(top - down, 2), "foot_m": round(top - down - rise, 2)})
		down += rise
	if "river" in said and said["river"].get("wide_m"):
		out["river"] = {"line": [[round(float(v), 1) for v in p] for p in ground.river[::3]], "level_m": round(low - 0.55 * said["river"].get("deep_m", 1.6), 2), "wide_m": said["river"]["wide_m"]}
	along = ground.river[::3] if "river" in said else np.array([p["at"] for p in said["line"]], float)
	out["made"] = [[round(float(v), 1) for v in p] for p in along]
	np.save(height, ground.h.astype(np.float32))
	with open(table, "w", encoding="utf-8", newline="\n") as f:
		json.dump({k: v for k, v in out.items() if v is not None}, f)
	print("%d by %d cells, %.0f to %.0f m -> %s, %s" % (*ground.h.shape, ground.h.min(), ground.h.max(), height, table))


def main():
	if len(sys.argv) == 5 and sys.argv[1] == "make":
		made(*sys.argv[2:])
		return
	if len(sys.argv) in (6, 7) and sys.argv[1] == "beds":
		bedded(*sys.argv[2:])
		return
	if len(sys.argv) != 5 or sys.argv[1] != "read":
		sys.exit(__doc__)
	with open(sys.argv[3], encoding="utf-8") as f:
		table = json.load(f)
	unknown = set(table) - {"doc", "name", "cell_m", "at", "low_m", "high_m", "beds", "dip", "steep_deg", "least_m", "long_m", "levels_m", "family", "sea_m", "river", "weak", "joints_deg", "sun_deg", "made"}
	if unknown:
		sys.exit("table.json: unknown words %s" % sorted(unknown))
	walls = read(load(sys.argv[2], table), table)
	home = os.path.dirname(os.path.abspath(sys.argv[4]))
	said = {"name": table["name"], "ground": os.path.relpath(os.path.abspath(sys.argv[2]), home).replace("\\", "/"), "table": table, "family": table.get("family"), "walls": walls}
	with open(sys.argv[4], "w", encoding="utf-8", newline="\n") as f:
		json.dump(said, f, indent="\t")
	for one in walls:
		rise = [p["head"] - p["foot"] for p in one["line"]]
		print("LINE %s: %d m long, %.0f to %.0f m high, %.0f degrees" % (one["name"], 3 * (len(rise) - 1), min(rise), max(rise), one["face_deg"]))
	print("%d walls -> %s" % (len(walls), sys.argv[4]))


if __name__ == "__main__":
	main()
