"""Real stones on the ground under rock walls, sown by a rule and never by hand: what makes a slope a scree at 3 m, where a picture alone is a picture. Called by wall_line.py once the ground is dressed.

THE RULE	A scree sorts itself: the small stay high, the large roll low. So a stone's size follows how far down its slope or its cone it lies (fall, 0 at the head, 1 at the foot), and so does their number. They lie
			dense at the foot of a cone and in the chute of a way, in trains down a gully, in loose drifts on a soft bed, rare on a rib and on the bare rock of a brow, none in the water. A place is drawn at random in
			its cell, so no grid is seen. A stone lies on its flat side, more or less, and is sunk by a share of its thickness that is its own.
THE WORDS	(wall.json, "words") scree_per_m2: how many stones a square metre at the densest, 0 for none; scree_m: [the smallest, the largest], metres; scree_power: how fast their number falls with their size (2 many
			large, 3 hardly one); scree_sunk: the share of its thickness a middling one is sunk by; fall_per_m2: how many blocks of 0.9 m or more a square metre where an event's rock fell on a slope (wall_ground.fallen); scree_far: 1, how far each size is drawn, of the distance where it is a pixel and a half wide.
WRITES		<name>.scree.bin, ten numbers of 32 bits a stone (x, y, z, metres; its turn x, y, z, w; its scale on three axes), in the order of the plan's "scree": {"file", "count", "groups": [{"mesh", "first", "count",
			"far_m" (0: always drawn), "solid"}]}: a group is one mesh and one step of size. Every step vanishes at its own distance, each under two pixels: none is seen to go."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
from scipy.spatial import cKDTree

import wall_ground

SCREE = {"fall_per_m2": 0.4, "scree_per_m2": 60.0, "scree_m": [0.06, 2.8], "scree_power": 2.2, "scree_sunk": 0.4, "scree_far": 1.0}
STEPS = [0.0, 0.1, 0.17, 0.3, 0.5, 1.0, 1e9]
PIXEL = 0.0012		# (a pixel and a half of a picture 2560 wide that sees 90 degrees)


def where(ground, lines):
	"""(how dense, 0 to 1; how far down its slope, 0 to 1; the ground's own steepness) of each cell."""
	places = ground.places()
	smooth, field = wall_ground.smooth, wall_ground.field
	paint, fall = ground.paint, getattr(ground, "fall", np.full(ground.h.shape, -1.0))
	near = np.full(ground.h.shape, 99.0)
	foot = np.concatenate([l.at for l in lines])
	d, i = cKDTree(foot).query(places.reshape(-1, 2), distance_upper_bound=60.0)
	level = np.append(np.concatenate([l.foot for l in lines]), 1e9)[i].reshape(near.shape)
	d = d.reshape(near.shape)
	d = np.minimum(d, 99.0)
	under = np.where(np.abs(ground.h - level) < 1.0 + 0.9 * d, d, 99.0)
	t = np.where(fall >= 0, fall, np.clip(under / 22.0, 0.0, 1.0))
	gx, gy = np.gradient(gaussian_filter(ground.h, 0.8), ground.cell)
	steep = np.hypot(gx, gy)
	drift = smooth(0.1, 1.5, field(501, 19.0, places) + 0.6 * field(502, 7.0, places))
	run = smooth(0.15, 0.6, gaussian_filter(paint[..., 2], 1.0)) * (paint[..., 0] > 0.3)
	dense = np.maximum.reduce([paint[..., 1] * (0.22 + 0.78 * t ** 1.4), 0.7 * run * (0.4 + 0.6 * t), paint[..., 0] * (0.12 + 0.5 * drift) * (0.45 + 0.55 * t), 0.5 * np.exp(-under / 5.0), np.full(t.shape, 0.004)])
	dense *= 0.35 + 0.65 * smooth(-0.9, 0.9, field(503, 3.6, places) + 0.5 * field(504, 1.9, places))
	dense *= np.where(steep > math.tan(math.radians(43)), 0.04, 1.0) * (paint[..., 3] > 0.6) * ground.keep
	return dense, t, (gx, gy)


def quat(a, b):
	"""The product of turns, (x, y, z, w) a row."""
	x1, y1, z1, w1 = a.T
	x2, y2, z2, w2 = b.T
	return np.stack((w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2), 1)


def lying(at, z, normal, size, names, pieces, w, rng):
	"""Stones of these sizes on the ground at these places: (ten numbers a row, which mesh each is)."""
	lean = normal + rng.normal(0, 0.22, normal.shape)
	lean /= np.linalg.norm(lean, axis=1, keepdims=True)
	# its thin side is its depth (+x), and looks up: the face that was cut is the one that is seen
	turn = np.stack((np.zeros(len(at)), -lean[:, 2], lean[:, 1], 1 + lean[:, 0]), 1)
	turn /= np.linalg.norm(turn, axis=1, keepdims=True)
	a = rng.uniform(0, math.pi, len(at))
	turn = quat(turn, np.stack((np.sin(a), np.zeros(len(a)), np.zeros(len(a)), np.cos(a)), 1))
	kind = rng.integers(0, len(names), len(at))
	own = np.array([pieces[m].size.max() for m in names])
	if len(at) and own.max() > 6 * own.min():		# (a family cut in sizes: a stone of a hand blown up to a room's has no edge left, so each takes one of the two nearest its size)
		kind = np.argsort(np.abs(np.log(size[:, None] / own)), 1)[np.arange(len(at)), (rng.random(len(at)) < 0.35).astype(int)]
	box = np.array([pieces[m].size for m in names])[kind]
	thick, broad = rng.uniform(0.38, 0.8, len(at)), rng.uniform(0.6, 1.0, len(at))
	scale = size[:, None] * np.stack((thick, np.ones(len(at)), broad), 1) / box
	sunk = np.clip(w["scree_sunk"] + rng.normal(0, 0.14, len(at)), 0.12, 0.75)
	middle = np.concatenate((at, z[:, None]), 1) + normal * (size * thick * (0.5 - sunk))[:, None]
	half = np.stack((np.zeros(len(at)), np.zeros(len(at)), box[:, 2] * scale[:, 2] / 2), 1)		# (the pivot is under the middle of the box)
	q, r = turn[:, :3], turn[:, 3:]
	place = middle - (half + 2 * np.cross(q, np.cross(q, half) + r * half))
	return np.concatenate((place, turn, scale), 1), kind


def tops(rows, names, kind, pieces, least):
	"""Points of the stones that stop a walker (over least, metres), as they lie."""
	out = []
	for k, name in enumerate(names):
		cloud = pieces[name].cloud
		cloud = cloud[::max(1, len(cloud) // 300)]
		on = rows[(kind == k) & (rows[:, 7:].max(1) * pieces[name].size.max() > least)]
		q, r = on[:, None, 3:6], on[:, None, 6:7]
		p = cloud[None] * on[:, None, 7:]
		out.append((p + 2 * np.cross(q, np.cross(q, p) + r * p) + on[:, None, :3]).reshape(-1, 3))
	return np.concatenate(out) if out else np.zeros((0, 3))


def within(p, outline, margin=0.0):
	"""Which points stand in an outline, or nearer to it than margin."""
	out = np.zeros(len(p), bool)
	near = ((p > outline.min(0) - margin - 0.01) & (p < outline.max(0) + margin + 0.01)).all(1)
	if not near.any():
		return out
	q, a, u = p[near], outline, np.roll(outline, -1, 0) - outline
	rise = np.where(u[:, 1] == 0, 1e-12, u[:, 1])
	odd = (((a[:, 1] > q[:, 1:]) != (a[:, 1] + u[:, 1] > q[:, 1:])) & (q[:, :1] < u[:, 0] * (q[:, 1:] - a[:, 1]) / rise + a[:, 0])).sum(1) % 2 == 1
	t = np.clip(((q[:, None] - a) * u).sum(2) / np.maximum((u * u).sum(1), 1e-9), 0, 1)
	out[near] = odd | (np.linalg.norm(q[:, None] - a - t[..., None] * u, axis=2).min(1) < margin)
	return out


def built_on(ground, at):
	"""Which places men have built on (wall_line.of_built): no stone lies there."""
	out = np.zeros(len(at), bool)
	for one in getattr(ground, "built", []):
		if one["from_m"] is None:		# (under a bridge the stones lie on)
			out |= within(at, one["outline"], one["margin_m"])
	return out


def sow(ground, lines, names, pieces, w, seed):
	"""(the stones, ten numbers a row; their sizes; which mesh each is; the ground they lie on, m2). names: the meshes of loose stones."""
	rng = np.random.default_rng(seed)
	dense, t, (gx, gy) = where(ground, lines)
	rock = getattr(ground, "rock", np.full(ground.h.shape, -1e9))
	fresh = getattr(ground, "fresh", np.zeros(ground.h.shape))
	hidden = (rock > ground.h + 0.15) & (fresh < 0.05)		# (what fell from a hollow lies in it too, under its roof)
	# (the bare head of a wall: a few stones, where its rock is level)
	top = np.zeros(hidden.shape, bool)
	places = ground.places()
	for line in lines:
		cut, p = ground.window(line.at, 14.0)
		d, i = cKDTree(line.at).query(p)
		top[cut] |= (d < 13) & (np.abs(rock[cut] - line.head[i]) < 3.0)
	top &= hidden & (maximum_filter(rock, 3) - minimum_filter(rock, 3) < 0.3)
	many = np.where(hidden, 0.22 * top * wall_ground.smooth(0.0, 1.5, wall_ground.field(505, 9.0, places)), dense)
	count = rng.poisson(w["scree_per_m2"] * ground.cell ** 2 * many)
	i, j = np.nonzero(count)
	n = count[i, j]
	i, j = np.repeat(i, n), np.repeat(j, n)
	p = np.stack((i, j), 1) + rng.uniform(-0.5, 0.5, (len(i), 2))
	at = p * ground.cell + ground.at
	small, large = w["scree_m"]
	size = small * rng.random(len(i)) ** (-1.0 / w["scree_power"])
	size *= 0.75 + 0.7 * t[i, j] ** 1.5
	# (what fell at once was not sorted: great blocks from the head of the fall to its foot, among the small)
	a, b = np.nonzero(rng.poisson(w["fall_per_m2"] * ground.cell ** 2 * fresh)) if fresh.any() else (i[:0], j[:0])
	i, j, at = np.concatenate((i, a)), np.concatenate((j, b)), np.concatenate((at, (np.stack((a, b), 1) + rng.uniform(-0.5, 0.5, (len(a), 2))) * ground.cell + ground.at))
	size = np.concatenate((size, np.minimum(0.9 * rng.random(len(a)) ** (-1.0 / 1.9), large)))
	# (a boulder rolls to the foot; one that is drawn high is broken small, and on a way none is left that stops a walker)
	most = np.where(top[i, j], 0.5, np.where(t[i, j] > 0.55, large, 0.55))
	way = getattr(ground, "ways", [])
	if way:
		for x in way:
			most = np.where(cKDTree(x["path"]).query(at)[0] < x.get("keep", 4.0), np.minimum(most, x["stone_m"]), most)
	size = np.where(size > most, small + (most - small) * rng.random(len(i)) ** 2, size)
	free = ~built_on(ground, at)
	i, j, at, size = i[free], j[free], at[free], size[free]
	normal = np.stack((-gx[i, j], -gy[i, j], np.ones(len(i))), 1)
	normal[top[i, j]] = (0, 0, 1)
	normal /= np.linalg.norm(normal, axis=1, keepdims=True)
	z = np.where(top[i, j], minimum_filter(rock, 3)[i, j], ground.z(at)) if len(at) else np.zeros(0)
	rows, kind = lying(at, z, normal, size, names, pieces, w, rng)
	return rows, size, kind, float(((~hidden) & (dense > 0.02)).sum()) * ground.cell ** 2


def grouped(rows, size, kind, names, w, area):
	"""(the stones, a mesh and a step of size after the other; their groups; the counts)."""
	step = np.digitize(size, STEPS) - 1
	small = w["scree_m"][0]
	order = np.lexsort((kind, step))
	rows = rows[order].astype("<f4")
	groups, first = [], 0
	for s in range(len(STEPS) - 1):
		for k, mesh in enumerate(names):
			m = int(((step == s) & (kind == k)).sum())
			if m:
				groups.append({"mesh": mesh, "first": first, "count": m, "from_m": max(STEPS[s], small), "far_m": 0 if s == len(STEPS) - 2 else round(max(STEPS[s], small) / PIXEL * w["scree_far"]), "solid": STEPS[s] >= 0.5})
				first += m
	counts = {"stones": len(rows), "on_m2": round(area), "by_size": {"%g" % max(STEPS[s], small): int((step == s).sum()) for s in range(len(STEPS) - 1)}, "over_1_m": int((size > 1).sum())}
	return rows, groups, counts
