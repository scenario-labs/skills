"""WHERE A ROOT CAN HOLD ON ROCK THAT IS LAID: the ledges, the joints, the hollows and the foot of every piece, read off the meshes and told in the world. What a plant's rule opens next: it never guesses a ledge.

	python seats.py <name>.plan.json <folder of the GLBs> <seats.json> [options]		(a plan of wall_line.py)
	python seats.py <marks.json> <folder of the GLBs> <seats.json> [options]			(any list of what is laid: [{"mesh" or "piece", "location": [cm], "yaw", "pitch", "roll", "scale": one or three, "mirror"}, ...], a scale under 0 on y mirrors)
	(system Python: numpy, scipy; Pillow for a picture. The meshes once each, a second or two, kept by their hash; then some 0.02 s a piece laid)

	--middle a,b		the pieces whose name begins so have their pivot in the middle of their box; the others under the middle of it, at the foot, as import_rock.py sets it
	--ground <height.npy | png> <table.json>	the ground, as wall_ground.py reads it: what it buries is no ledge, and the foot is where the face meets it. A plan's own ground is not read: give the height map it stands on
	--causes <name>.causes.json		its falls are handed on (lip, hollow, pool), and a ledge within SPRAY_M of one is damp
	--cache <folder>	where what is read of a mesh is kept (the machine's temporary folder, rock_seats, when unsaid)
	--draw <picture.png> [<bearing>]	the rock seen level from that side, its seats over it, to judge: a gardener would plant there

WRITES		{"ledges", "joints", "hollows", "feet", "falls", "counts"}; metres, x north, y east, z up, one line a seat:
	a ledge		"line" [[x, y, z], ...] along its middle; "width_m", its middling width; "long_m"; "slope", degrees, over 0 down toward the void, under 0 back toward the wall (it holds rain and earth); "looks_deg", 0 north, 90 east; "soil", 0 to 1, what the
				cutter's blue says is held there (left out when the mesh has no colour); "shade", the share of the sky that is hidden: a plain wall hides half; "damp", 0 to 1, left out when nothing says water; "piece", its number in the list
	a joint		an upright cleft, narrow and deep: "line" from its foot to its head, "width_m", "deep_m", "looks_deg", "shade"
	a hollow	a pocket no higher than HOLLOW_M: "at", "width_m", "high_m", "deep_m", "looks_deg", "shade"
	a foot		where the face leaves the ground, a point a metre: "line", "looks_deg", "shade". With no ground given, the piece's own lowest edge
THE RULES	A ledge is a surface that lies within SLOPE_DEG of level over a forearm, not facet by facet, wide enough for a root (WIDE_M) and LONG_M long. What another piece or the ground covers is none; nor what has rock over it nearer than ROOF_M: no rain comes
			there. A joint is what a straight edge laid across the face for SPAN_M does not touch by DEEP_M or more, and longer than high.
			All these numbers are chosen, by what is seen on one pale limestone; SLOPE_DEG is about where loose earth begins to slide."""
import argparse
import hashlib
import json
import math
import os
import struct
import sys
import tempfile
import time

import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CELL = 0.125		# metres: what is read of a mesh
SLOPE_DEG, WIDE_M, LONG_M, ROOF_M = 35.0, 0.25, 0.5, 6.0
SPAN_M, DEEP_M, HOLLOW_M, JOINT_M = 1.4, 0.35, 1.2, 1.8
SPRAY_M = 8.0
COLUMN = 0.25		# metres: a column of the world, asked what stands over a place
METHOD = 5			# (changed with what mesh() keeps: an older cache is read again)
SHORT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
KINDS = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}


def glb(path):
	"""Points (out, along, up) in metres, the pivot under the middle of the box; triangles; colours, 0 to 1, or None."""
	with open(path, "rb") as f:
		raw = f.read()
	size = struct.unpack("<I", raw[12:16])[0]
	said = json.loads(raw[20:20 + size])
	if said.get("extensionsRequired"):
		sys.exit("%s: packed (%s): write it again plain" % (path, said["extensionsRequired"]))
	def of(k):
		a = said["accessors"][k]
		v, wide, kind = said["bufferViews"][a["bufferView"]], SHORT[a["type"]], KINDS[a["componentType"]]
		at, step = 28 + size + v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0)
		if step and step != wide * np.dtype(kind).itemsize:
			return np.ndarray((a["count"], wide), kind, raw, at, (step, np.dtype(kind).itemsize))
		return np.frombuffer(raw, kind, a["count"] * wide, at).reshape(-1, wide)
	points, faces, tones, first = [], [], [], 0
	for one in said["meshes"]:
		for part in one["primitives"]:
			p = of(part["attributes"]["POSITION"])
			points.append(p)
			faces.append(of(part["indices"]).reshape(-1, 3).astype(np.int64) + first)
			if "COLOR_0" in part["attributes"]:
				c = of(part["attributes"]["COLOR_0"])
				tones.append(c.astype(np.float32) / (np.iinfo(c.dtype).max if c.dtype.kind == "u" else 1.0))
			first += len(p)
	p = np.concatenate(points).astype(np.float64)
	p = np.stack((p[:, 2], -p[:, 0], p[:, 1]), 1)
	low, high = p.min(0), p.max(0)
	tone = np.concatenate(tones) if sum(map(len, tones)) == len(p) and tones[0].shape[1] == 4 else None
	return p - ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]), np.concatenate(faces), tone, high - low


def meaned(key, weight, *what):
	"""Rows with one key, as one: their weighted means. key: whole numbers, a row each."""
	key = key - key.min(0)
	_, of = np.unique(key[:, 0] * 2 ** 42 + key[:, 1] * 2 ** 21 + key[:, 2], return_inverse=True)
	sum_ = np.maximum(np.bincount(of, weight), 1e-12)
	return [np.stack([np.bincount(of, weight * w[:, k]) for k in range(w.shape[1])], 1) / sum_[:, None] for w in what]


def linked(p, reach, step):
	"""Points joined when they are neighbours from above and no more than step apart in height: a number each."""
	pairs = cKDTree(p[:, :2]).query_pairs(reach, output_type="ndarray")
	pairs = pairs[np.abs(p[pairs[:, 0], 2] - p[pairs[:, 1], 2]) < step]
	return connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), shape=(len(p), len(p))), directed=False)[1]


def mesh(path, cache):
	"""What is read of a mesh once: skin (points, normals), level (points that lie, with soil and wet), joints, box."""
	with open(path, "rb") as f:
		kept = os.path.join(cache, "%s_%d.npz" % (hashlib.sha1(f.read()).hexdigest()[:16], METHOD))
	if os.path.exists(kept):
		with np.load(kept) as f:
			return {k: f[k] for k in f.files}
	p, faces, tone, box = glb(path)
	a, b, c = (p[faces[:, k]] for k in range(3))
	n = np.cross(b - a, c - a)
	area = np.linalg.norm(n, axis=1) / 2
	n /= np.maximum(2 * area, 1e-12)[:, None]
	if (area * (((a + b + c) / 3 - p.mean(0)) * n).sum(1)).sum() < 0:		# (a frame turned over turns its faces too: a closed body looks outward)
		n = -n
	# a point for each half of a cell, laid evenly on its triangle
	many = np.maximum(1, np.ceil(area / (CELL * CELL / 4))).astype(int)
	of = np.repeat(np.arange(len(faces)), many)
	k = np.arange(len(of)) - np.repeat(np.cumsum(many) - many, many)
	u, v = np.sqrt((k + 0.5) / many[of]), (k * 0.6180339887 + 0.5) % 1.0
	w = np.stack((1 - u, u * (1 - v), u * v), 1)
	q = (np.stack((a, b, c), 1)[of] * w[..., None]).sum(1)
	t = (tone[faces][of] * w[..., None]).sum(1)[:, 2:] if tone is not None else np.zeros((len(q), 2))
	weight, n = (area / many)[of], n[of]
	skin, look = meaned(np.floor(q / CELL).astype(np.int64), weight, q, n)
	look /= np.maximum(np.linalg.norm(look, axis=1, keepdims=True), 1e-9)
	# what lies: the up side, a layer at a time in each column, then the plane it lies in over a forearm
	up = n[:, 2] > 0.3
	key = np.column_stack((np.floor(q[up, :2] / CELL), np.floor(q[up, 2] / 0.3))).astype(np.int64)
	level, held = meaned(key, weight[up] * n[up, 2], q[up], t[up])
	pairs = cKDTree(level * (1, 1, 0.7)).query_pairs(0.36, output_type="ndarray")
	i, j = np.concatenate((pairs, pairs[:, ::-1], np.repeat(np.arange(len(level))[:, None], 2, 1))).T
	count = np.bincount(i, minlength=len(level)).astype(float)
	mean = lambda values: np.bincount(i, values[j], len(level)) / count
	m = [mean(level[:, k]) for k in range(3)]
	s = lambda x, y: mean(level[:, x] * level[:, y]) - m[x] * m[y]
	xx, yy, xy, xz, yz = s(0, 0) + 1e-5, s(1, 1) + 1e-5, s(0, 1), s(0, 2), s(1, 2)
	det = np.maximum(xx * yy - xy * xy, 1e-9)
	gx, gy = (xz * yy - yz * xy) / det, (yz * xx - xz * xy) / det
	flat = (np.hypot(gx, gy) < math.tan(math.radians(SLOPE_DEG))) & (count >= 5)
	lies = np.column_stack((level, gx, gy, held))[flat]
	# the clefts: what a straight edge laid across the face does not touch
	cells = np.floor(skin[:, 1:] / CELL).astype(int)
	base = cells.min(0)
	cells -= base
	front = np.full(cells.max(0) + 1, -np.inf)
	np.maximum.at(front, tuple(cells.T), skin[:, 0])
	full = front > -np.inf
	front = np.where(full, front, nd.grey_dilation(np.where(full, front, -99.0), size=(3, 3)))
	span = int(round(SPAN_M / CELL)) | 1
	gap = np.where(front > -90, nd.grey_closing(front, size=(span, 1)) - front, 0.0)
	seen, rows = nd.label(nd.binary_opening((gap > DEEP_M) & full, np.ones((1, 3))), np.ones((3, 3)))[0], []
	for number, where in enumerate(nd.find_objects(seen), 1):
		on = seen[where] == number
		high, wide = on.any(0).sum() * CELL, float(np.median(on.sum(0)[on.any(0)])) * CELL
		if on.sum() < 6 or wide > SPAN_M:
			continue
		if high >= JOINT_M:		# (a joint is a plane of the rock: what wanders over the face is the meeting of several faces, and no crack)
			y, z = np.nonzero(on)
			if np.sqrt(np.mean((y - np.polyval(np.polyfit(z, y, 1), z)) ** 2)) * CELL > 0.2 + wide / 4 or float(np.median(gap[where][on])) < 0.5 * wide:
				continue
		line = []
		for z in np.linspace(0, on.shape[1] - 1, max(2, int(high / 1.5) + 1)).round().astype(int):
			y = np.flatnonzero(on[:, z])
			if len(y):
				y = int(np.median(y))
				line.append((front[where][y, z] + gap[where][y, z], (where[0].start + base[0] + y + 0.5) * CELL, (where[1].start + base[1] + z + 0.5) * CELL))
		for q in line:
			rows.append((number, *q, wide, float(np.median(gap[where][on])), high))
	out = {"skin": np.column_stack((skin, look)).astype("f4"), "lies": lies.astype("f4"), "clefts": np.array(rows, "f4").reshape(-1, 7), "box": box, "told": np.array(tone is not None)}
	os.makedirs(cache, exist_ok=True)
	np.savez(kept, **out)
	return out


class Laid:
	"""A piece as it stands: its turn as the engine makes it (yaw, pitch, roll), its three scales, its pivot."""
	def __init__(self, one, folder, middle):
		self.name = one.get("mesh") or one["piece"]
		scale = one.get("scale", 1.0)
		self.scale = np.array(scale if isinstance(scale, list) else [scale] * 3, float) * (1, -1 if one.get("mirror") else 1, 1)
		self.at = np.array(one["at"] if "at" in one else [v / 100.0 for v in one["location"]], float)
		self.yaw = float(one.get("yaw", 0.0))
		a, b, c = (math.radians(one.get(k, 0.0)) for k in ("yaw", "pitch", "roll"))
		ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
		self.turn = np.array(((cb * ca, cb * sa, sb), (sc * sb * ca - cc * sa, sc * sb * sa + cc * ca, -sc * cb), (-(cc * sb * ca + sc * sa), ca * sc - cc * sb * sa, cc * cb)))
		self.middle = any(self.name.startswith(m) for m in middle)
		self.path = os.path.join(folder, self.name + ".glb")

	def world(self, p, box):
		return ((p - (0, 0, box[2] / 2 if self.middle else 0)) * self.scale) @ self.turn + self.at

	def way(self, n):
		n = (n / self.scale) @ self.turn
		return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


class World:
	"""All that stands, a column a COLUMN: what is over a place, and how much of the sky it sees."""
	def __init__(self, skin, look, ground):
		self.low = skin[:, :2].min(0) - 1
		self.size = ((skin[:, :2].max(0) + 1 - self.low) / COLUMN).astype(int) + 1
		self.ground = ground
		keep = np.abs(look[:, 2]) > 0.25
		column, z = self.column(skin[keep]), skin[keep, 2]
		self.base = float(z.min()) - 1
		self.key = column * 10000.0 + (z - self.base)
		order = np.argsort(self.key)
		self.key, self.up = self.key[order], look[keep, 2][order] > 0
		n = (self.size * COLUMN).astype(int) + 1
		self.top = np.full(n, -1e9)
		np.maximum.at(self.top, tuple((skin[:, :2] - self.low).astype(int).T), skin[:, 2])
		if ground is not None:
			i, j = np.meshgrid(*(np.arange(k) + 0.5 for k in n), indexing="ij")
			self.top = np.maximum(self.top, ground.z(np.stack((i, j), -1).reshape(-1, 2) + self.low).reshape(n))

	def column(self, p):
		i, j = ((p[:, :2] - self.low) / COLUMN).astype(int).T
		return i * self.size[1] + j

	def bare(self, p):
		"""Whether nothing covers these places: no rock they are in, no roof nearer than ROOF_M, no ground."""
		column = self.column(p)
		k = np.searchsorted(self.key, column * 10000.0 + p[:, 2] - self.base + 0.4)
		over = np.r_[self.key, np.inf][k] - (column * 10000.0 + p[:, 2] - self.base)		# (over the last of all there is nothing)
		out = (over > 5000) | ~np.r_[self.up, False][k] & (over > ROOF_M)
		return out & (self.ground.z(p[:, :2]) < p[:, 2] + 0.1) if self.ground is not None else out

	def shade(self, p):
		"""The share of the sky the rock and the ground hide, by the horizon each 30 degrees, out to 60 m."""
		a = np.radians(np.arange(0, 360, 30))
		far = np.array((1.5, 2.5, 4, 6, 9, 13, 19, 28, 41, 60.0))
		q = p[:, None, None, :2] + np.stack((np.cos(a), np.sin(a)), 1)[None, :, None] * far[None, None, :, None] - self.low
		i, j = q[..., 0].astype(int), q[..., 1].astype(int)
		on = (q.min(-1) >= 0) & (i < self.top.shape[0]) & (j < self.top.shape[1])
		rise = np.where(on, self.top[np.clip(i, 0, self.top.shape[0] - 1), np.clip(j, 0, self.top.shape[1] - 1)] - p[:, None, None, 2] - 0.3, -1.0) / far
		rise = np.maximum(rise.max(2), 0)
		return (rise ** 2 / (1 + rise ** 2)).mean(1)


def bearing(v):
	return round(math.degrees(math.atan2(v[1], v[0]))) % 360


def rounded(line):
	return [[round(float(v), 2) for v in p] for p in line]


def ledge(p, g, held, yaw, told):
	"""One ledge of its places p, each with the fall of the ground there (g): its line, its measures; None when no root fits."""
	mid = p[:, :2].mean(0)
	out = np.array((math.cos(math.radians(yaw)), math.sin(math.radians(yaw))))
	d = p[:, :2] - mid
	_, axes = np.linalg.eigh(d.T @ d + 1e-9 * np.eye(2))
	way = axes[:, 1]
	if np.ptp(d @ way) < 1.3 * np.ptp(d @ axes[:, 0]):		# (as wide as it is long: along the wall)
		way = np.array((-out[1], out[0]))
	side = np.array((way[1], -way[0]))
	side = side if side @ out >= 0 else -side
	s, o = d @ way, d @ side
	cell = np.floor((s - s.min()) / 0.25).astype(int)
	low, high = np.full(cell.max() + 1, np.inf), np.full(cell.max() + 1, -np.inf)
	np.minimum.at(low, cell, o)
	np.maximum.at(high, cell, o)
	wide = high - low
	wide = wide[wide > -np.inf] + CELL * 0.8
	good = wide >= WIDE_M
	long_ = float(good.sum() * 0.25)
	if long_ < LONG_M:
		return None
	line, step = [], max(1, int(round(1.0 / 0.25)))
	for k in range(0, cell.max() + 1, step):
		on = (cell >= k) & (cell < k + step)
		if on.sum() > 2:
			line.append(p[on].mean(0))
	if len(line) < 2:
		line = [p[s <= np.percentile(s, 25)].mean(0), p[s >= np.percentile(s, 75)].mean(0)]
	fall = g.mean(0)
	leans = math.degrees(math.atan(float(np.hypot(*fall))))
	said = {"line": rounded(line), "width_m": round(float(np.median(wide[good])), 2), "long_m": round(long_, 1), "slope": round(leans if -fall @ side >= 0 else -leans), "looks_deg": bearing(side)}
	said["m2"] = len(p) * CELL * CELL
	if told:
		said["soil"] = round(float(held[:, 0].mean()), 2)
		if float(held[:, 1].mean()) > 0.3:
			said["damp"] = round(float(held[:, 1].mean()), 2)
	return said


def foot(piece, skin, look, world):
	"""Where the face leaves the ground: the outermost of what crosses it, a point a metre along the piece."""
	out = np.array((math.cos(math.radians(piece.yaw)), math.sin(math.radians(piece.yaw))))
	side = np.array((-out[1], out[0]))
	over = skin[:, 2] - (world.ground.z(skin[:, :2]) if world.ground is not None else float(skin[:, 2].min()) + 0.4)
	on = (np.abs(over) < 0.4) & (look[:, :2] @ out > 0.1)
	if on.sum() < 4:
		return []
	p, line = skin[on], []
	cell = np.floor(p[:, :2] @ side).astype(int)
	for k in range(cell.min(), cell.max() + 1):
		mine = p[cell == k]
		if len(mine):
			one = mine[np.argmax(mine[:, :2] @ out)]
			line.append((*one[:2], one[2] if world.ground is None else float(world.ground.z(one[None, :2])[0])))
	line = np.array(line)
	line = line[world.bare(line + (0, 0, 0.3))]
	if len(line) < 2:
		return []
	cuts = np.flatnonzero(np.linalg.norm(np.diff(line, axis=0), axis=1) > 3.0) + 1
	return [q for q in np.split(line, cuts) if len(q) > 1]


def read(marks, folder, middle, ground, cache, falls=()):
	pieces = [Laid(one, folder, middle) for one in marks]
	missing = sorted({q.name for q in pieces if not os.path.exists(q.path)})
	if missing:
		sys.exit("no mesh in %s for %s" % (folder, ", ".join(missing)))
	began = time.time()
	known = {name: mesh(path, cache) for name, path in sorted({(q.name, q.path) for q in pieces})}
	print("%d meshes read, %.1f s" % (len(known), time.time() - began))
	skins = [(q.world(known[q.name]["skin"][:, :3], known[q.name]["box"]), q.way(known[q.name]["skin"][:, 3:])) for q in pieces]
	world = World(np.concatenate([s for s, _ in skins]), np.concatenate([n for _, n in skins]), ground)
	out = {"ledges": [], "joints": [], "hollows": [], "feet": [], "falls": list(falls)}
	area = 0.0
	wet = np.array([p for f in falls for p in (*f.get("lip", ()), *([[*f["at"][:2], f["pool"]["level_m"]]] if f.get("pool") else ()))], float).reshape(-1, 3)
	for number, q in enumerate(pieces):
		k = known[q.name]
		if len(k["lies"]):
			p = q.world(k["lies"][:, :3], k["box"])
			g = k["lies"][:, 3:5] / q.scale[:2] * q.scale[2]
			n = np.column_stack((-g, np.ones(len(g)))) @ q.turn
			g = -n[:, :2] / np.maximum(n[:, 2:], 0.2)
			on = world.bare(p) & (np.hypot(*g.T) < math.tan(math.radians(SLOPE_DEG)))
			p, g, held = p[on], g[on], k["lies"][on, 5:]
			if len(p):
				of = linked(p, 1.6 * CELL * max(abs(q.scale)), 0.22)
				order = np.argsort(of, kind="stable")
				for mine in np.split(order, np.flatnonzero(np.diff(of[order])) + 1):
					if len(mine) >= 6:
						said = ledge(p[mine], g[mine], held[mine], q.yaw, bool(k["told"]))
						if said:
							area += said.pop("m2") * abs(q.scale[0] * q.scale[1])
							out["ledges"].append(dict(said, piece=number))
		for one in np.unique(k["clefts"][:, 0]):
			c = k["clefts"][k["clefts"][:, 0] == one]
			line = q.world(c[:, 1:4], k["box"])
			line = line[world.bare(line + 0.3 * np.array((math.cos(math.radians(q.yaw)), math.sin(math.radians(q.yaw)), 0)))]
			wide, deep, high = c[0, 4] * abs(q.scale[1]), c[0, 5] * abs(q.scale[0]), c[0, 6] * abs(q.scale[2])
			if not len(line) or deep < DEEP_M * 0.7 or wide < 0.1:
				continue
			said = {"width_m": round(float(wide), 2), "deep_m": round(float(deep), 2), "looks_deg": round(q.yaw) % 360, "piece": number}
			if high >= JOINT_M and high > 2 * wide and len(line) > 1:
				out["joints"].append({"line": rounded(line), **said})
			elif high <= HOLLOW_M and wide >= WIDE_M:
				out["hollows"].append({"at": rounded(line[:1])[0], "high_m": round(float(high), 2), **said})
		out["feet"] += [{"line": rounded(line), "looks_deg": round(q.yaw) % 360, "piece": number} for line in foot(q, *skins[number], world)]
	for kind in ("ledges", "joints", "hollows", "feet"):
		if out[kind]:
			at = np.array([s["at"] if "at" in s else s["line"][len(s["line"]) // 2] for s in out[kind]], float)
			dark = world.shade(at)
			near = cKDTree(wet).query(at)[0] if len(wet) else np.full(len(at), 1e9)
			for s, v, d in zip(out[kind], dark, near):
				s["shade"] = round(float(v), 2)
				if d < SPRAY_M:
					s["damp"] = 1.0
	wide, long_ = (np.array([s[k] for s in out["ledges"]] or [0.0]) for k in ("width_m", "long_m"))
	out["counts"] = {"pieces": len(pieces), "ledges": len(out["ledges"]), "by_width": {"%g to %g m" % (a, b) if b < 99 else "over %g m" % a: int(((wide >= a) & (wide < b)).sum()) for a, b in ((0.25, 0.5), (0.5, 1), (1, 2), (2, 4), (4, 99))}, "ledges_m": round(float(long_.sum())), "ledges_m2": round(float(area)),
		"joints": len(out["joints"]), "hollows": len(out["hollows"]), "foot_m": sum(len(s["line"]) - 1 for s in out["feet"])}
	return out, skins, world


def draw(path, said, skins, looks, ground=None):
	"""The rock seen level from the bearing it looks to, lit from the upper left, 12 dots a metre at most; ledges in green to yellow by width, joints blue, hollows violet, feet red."""
	from PIL import Image, ImageDraw
	out = np.array((math.cos(math.radians(looks)), math.sin(math.radians(looks))))
	side = np.array((out[1], -out[0]))		# (the right of who faces the wall)
	p, n = (np.concatenate([s[k] for s in skins]) for k in (0, 1))
	on = n[:, :2] @ out > -0.2
	p, n, rock = p[on], n[on], int(on.sum())
	if ground is not None:
		low, high = p[:, :2].min(0), p[:, :2].max(0)
		g = np.stack(np.meshgrid(np.arange(low[0], high[0], 0.12), np.arange(low[1], high[1], 0.12), indexing="ij"), -1).reshape(-1, 2)
		p = np.concatenate((p, np.column_stack((g, ground.z(g)))))
		n = np.concatenate((n, np.tile((0.0, 0.0, 0.7), (len(g), 1))))
	u, z, d = p[:, :2] @ side, p[:, 2], p[:, :2] @ out
	big = min(12.0, 3600.0 / np.ptp(u))
	u0, z1 = u.min(), z.max() + 1
	wide, tall = int(np.ptp(u) * big) + 4, int((z1 - z.min()) * big) + 4
	earth = np.arange(len(p)) >= rock
	light = np.clip(0.30 + 0.45 * (n[:, :2] @ (0.5 * out - 0.6 * side)) + 0.5 * n[:, 2], 0.05, 1)
	near, tone = np.full((tall, wide), -1e9), np.zeros((tall, wide))
	i, j = ((z1 - z) * big).astype(int), ((u - u0) * big).astype(int)
	for a in (0, 1, -1):
		for b in (0, 1, -1):
			x, y = np.clip(i + a, 0, tall - 1), np.clip(j + b, 0, wide - 1)
			np.maximum.at(near, (x, y), d - 0.1 * (abs(a) + abs(b)))
	on = d >= near[i, j] - 0.15
	tone[i[on], j[on]] = light[on]
	soil = np.zeros((tall, wide), bool)
	soil[i[on], j[on]] = earth[on]
	hole = (tone == 0) & (near > -1e8)
	tone = np.where(hole, nd.grey_dilation(tone, size=(3, 3)), tone)
	im = Image.fromarray(np.where((near > -1e8)[..., None], tone[..., None] * np.where(soil[..., None], np.array((150, 130, 95)), np.array((235, 228, 210))), np.array((150, 178, 205))).astype(np.uint8))
	pen = ImageDraw.Draw(im)
	def xy(q):
		return (float(q[0] * side[0] + q[1] * side[1]) - u0) * big, (z1 - q[2]) * big
	def seen(q):
		a, b = xy(q)
		return 0 <= b < tall and 0 <= a < wide and q[0] * out[0] + q[1] * out[1] > near[int(b), int(a)] - 2.0
	def line(points, tone_, thick):
		for a, b in zip(points, points[1:]):
			if seen(a) and seen(b):
				pen.line((*xy(a), *xy(b)), fill=tone_, width=thick)
	for s in said["feet"]:
		line(s["line"], (220, 60, 50), 3)
	for s in said["joints"]:
		line(s["line"], (40, 90, 230), 3)
	for s in said["hollows"]:
		if seen(s["at"]):
			a, b = xy(s["at"])
			pen.ellipse((a - 4, b - 4, a + 4, b + 4), outline=(170, 40, 200), width=2)
	for s in said["ledges"]:
		k = min(s["width_m"] / 2.0, 1.0)
		line(s["line"], (int(20 + 235 * k), int(130 + 90 * k), 30), 3 if s["width_m"] < 1 else 6)
	im.save(path)


def main():
	ask = argparse.ArgumentParser(usage=__doc__)
	for word in ("laid", "folder", "out"):
		ask.add_argument(word)
	ask.add_argument("--middle", default="")
	ask.add_argument("--ground", nargs=2)
	ask.add_argument("--causes")
	ask.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "rock_seats"))
	ask.add_argument("--draw", nargs="+")
	a = ask.parse_args()
	began = time.time()
	def opened(path):
		with open(path, encoding="utf-8") as f:
			return json.load(f)
	marks = opened(a.laid)
	marks = marks if isinstance(marks, list) else marks.get("pieces") or marks.get("marks")
	ground = None
	if a.ground:
		import wall_ground
		ground = wall_ground.load(a.ground[0], opened(a.ground[1]))
	falls = [q for q in opened(a.causes)["places"] if q["form"] == "fall"] if a.causes else []
	said, skins, _ = read(marks, a.folder, [m for m in a.middle.split(",") if m], ground, a.cache, falls)
	said = {"axes": "[north, east, up]", "unit": "metres", **said}
	with open(a.out, "w", encoding="utf-8", newline="\n") as f:
		f.write("{\n" + ",\n".join('"%s": %s' % (k, json.dumps(v) if not isinstance(v, list) or not v else "[\n\t" + ",\n\t".join(json.dumps(one) for one in v) + "\n]") for k, v in said.items()) + "\n}\n")
	if a.draw:
		draw(a.draw[0], said, skins, float(a.draw[1]) if len(a.draw) > 1 else 0.0, ground)
	print("%s\n%.1f s -> %s" % (json.dumps(said["counts"]), time.time() - began, a.out))


if __name__ == "__main__":
	main()
