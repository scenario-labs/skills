"""WHY A FORM STANDS ON A WALL: a ground read for what made its walls, and the few places where a notch, a brow, an alcove, a cave, a gully, a scar, a stack, an arch or a fall has a reason. Asked before a form is drawn,
never after: a form with no cause is refused, and the answer says what the place would need.

	python causes.py read <height.npy | png> <table.json> <wall.json> <rock> [<folder>]			the list, <name>.causes.json, and one picture from above, <name>.causes.png, beside the wall's file or in the folder
	python causes.py why  <height.npy | png> <table.json> <wall.json> <rock> <x>,<y> <form>		yes and why, or no and what the place would need
	(system Python: numpy, scipy, Pillow; a few seconds for a square kilometre)

TAKES		<height>, <table.json> and <wall.json> of wall_ground.py read: metres, a line of the map a step to the north (x), a column a step to the east (y). <rock>: a name of rocks.json, what it bears and never stands as.
			The table says more, and each word it does not say is a cause that is never found:
			"sea_m"			the level of the sea. None said: no wave, no stack, no arch
			"river"			{"line": [[x, y], ...], "level_m", "wide_m"}, or a list of them; [x, y, level, width] a point where they change. A point each few metres: three corners are no bend
							"flow_m3_s": what it carries; when it is not said, what a bed that wide is made by (Lacey). A river that starts in a wall is a spring of it; two that share their upper line are the two arms of one
			"weak"			[{"top_m", "hard_m"}, ...] the thin tight or soft beds inside the hard ones, by the height of their top where the dip is told from, and the thickness of the one hard bed each carries
			"joints_deg"	[bearings, 0 north, 90 east] the way the upright joints run
			"sun_deg"		where the sun stands at noon, 180 when it is not said
KNOWS		what waves, a river, rain, springs and falls have done, by the ground alone. It does not know wind, frost, water that dissolves, lava, nor what a map does not say. The words of each form, what it needs, how large it is
			and how far apart: causes.json, data. This file holds the measures, and knows no form by name.
	a wall		its line; a station each step_m along it, looking the way the line looks there
	the beds	the table's: a slope between two hard beds is a soft bed, never a heap
	the sea		rays over the water: a wave needs fetch_m of it. A river: its line and its width, the outer bank of its bends. Rain: the ground that drains to each spot of the rim, its hollows filled first.
	a fall		where the bed of a river goes down steeper than fall_deg, by fall_m or more; what follows within a short tread is the same fall, a stair. Its lip, what is behind it, its basin and the blocks under it: falling()
	a narrow	of the ground over some height: where a disc no longer passes though it passes on both sides
Past its edges the ground goes on as it ends: give the map 600 m round the walls when the sea or the rain counts. The answer hangs on the ground, the table and the words, on nothing else: whoever asks, whenever, it is the same."""
import heapq
import json
import math
import os
import sys
import time

import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS, ROCKS = os.path.join(HERE, "causes.json"), os.path.join(HERE, "cutter", "rocks.json")
COARSE = 4		# metres: the cell of what is read far (rain, open water); the rest is read each metre
FAR = 999.0		# what is not there
BEARS = 0.75	# of the lean at which a bed breaks, what is asked of it at most: the cutter's own share
NO_SEA = -1e6		# the level of a sea that is not there


def read_json(path):
	with open(path, encoding="utf-8") as f:
		return json.load(f)


# 1 --- the ground and the rock, as they are given

class Ground:
	"""h: heights, a cell a metre, [north][east], its first cell at n0, e0. far: the same or more of it, a cell each COARSE metres, from fn0, fe0. rivers: [points of (north, east, level, width)]; flows: what each carries, m3/s, or None."""
	def __init__(self, h, n0, e0, far, fn0, fe0, sea=NO_SEA, rivers=(), flows=()):
		self.h, self.n0, self.e0, self.far, self.fn0, self.fe0, self.sea, self.rivers = h, n0, e0, far, fn0, fe0, sea, list(rivers)
		self.flows = list(flows) + [None] * (len(self.rivers) - len(flows))

	def at(self, n, e):
		i = np.clip(np.round(np.asarray(n) - self.n0).astype(int), 0, self.h.shape[0] - 1)
		j = np.clip(np.round(np.asarray(e) - self.e0).astype(int), 0, self.h.shape[1] - 1)
		return self.h[i, j]

	def coarse(self, n, e):
		i = np.clip(((np.asarray(n) - self.fn0) / COARSE).astype(int), 0, self.far.shape[0] - 1)
		j = np.clip(((np.asarray(e) - self.fe0) / COARSE).astype(int), 0, self.far.shape[1] - 1)
		return i, j


def lean(rock, bed_m):
	"""How far a bed can stand out before it breaks at its root: 3 g L2 / h = what the jointed mass bears in tension."""
	return math.sqrt(rock["tension_kpa"] * bed_m / (3.0 * rock["weight_kn_m3"]))


class Rock:
	"""What a wall is made of: sheet, its words in rocks.json; joints, degrees from east to north; dip, metres down a metre; weak, [(the height of a weak bed's top at the origin of the dip, the hard bed over it)];
	soft, [(low, high)] the slopes between two hard beds; low, how much lower a bed lies at some places; masses, bodies of rock the map says and the ground does not hold: {"id", "line": [north, east, half its width, its top], "anchor_m", "mass_m"}."""
	def __init__(self, name, sheet, joints=(), dip=0.0, weak=(), soft=(), low=None, sun_deg=None, masses=()):
		self.id, self.sheet, self.joints, self.dip, self.beds, self.slopes, self.low, self.sun_deg, self.masses = name, sheet, list(joints), dip, weak, soft, low, sun_deg, masses

	def weak(self, n, e, foot, head, said):
		"""The weak beds of a wall: [(height of its top, the hard bed over it, metres)], the lowest first."""
		down = float(self.low(np.array((n, e))))
		return sorted((top - down, hard) for top, hard in self.beds if foot < top - down < head - 0.5)

	def soft(self, p):
		down = self.low(p)
		return [(low - down, high - down) for low, high in self.slopes]

	def off(self, north, east):
		"""Degrees between a way (north, east) and the joint nearest to it."""
		if not self.joints:
			return FAR
		deg = math.degrees(math.atan2(north, east)) % 180
		return min(abs((deg - j + 90) % 180 - 90) for j in self.joints)


# 2 --- what is measured

def drained(far, sea=0.0):
	"""How much ground drains through each cell, m2: the hollows filled from the sea and the edges up, each cell giving to the one the water reached it from."""
	rows, cols = far.shape
	h, seen = far.ravel().tolist(), bytearray(rows * cols)
	edge = np.zeros(far.shape, bool)
	edge[[0, -1]] = edge[:, [0, -1]] = True
	land = far > sea
	first = np.flatnonzero((~land & nd.binary_dilation(land)) | (edge & land))
	for k in np.flatnonzero(~land):
		seen[k] = 1
	heap = [(h[k], k) for k in first.tolist()]
	for _, k in heap:
		seen[k] = 1
	heapq.heapify(heap)
	to, order = [-1] * len(h), []
	push, pop = heapq.heappush, heapq.heappop
	steps = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
	while heap:
		z, k = pop(heap)
		order.append(k)
		i, j = divmod(k, cols)
		for di, dj in steps:
			a, b = i + di, j + dj
			if 0 <= a < rows and 0 <= b < cols:
				m = a * cols + b
				if not seen[m]:
					seen[m] = 1
					to[m] = k
					v = h[m]
					push(heap, (v if v > z else z, m))
	got = [float(COARSE * COARSE)] * len(h)
	for k in reversed(order):
		if to[k] >= 0:
			got[to[k]] += got[k]
	return np.array(got).reshape(far.shape)


def fetch(ground, n, e, said):
	"""Which ways the water before these spots is open: [spot][ray], and the rays (degrees, 0 north, 90 east)."""
	rays = np.arange(0, 360, said["rays_deg"])
	a = np.radians(rays)
	t = np.arange(8.0, said["fetch_m"] + 1, 6.0)
	i, j = ground.coarse(n[:, None, None] + np.cos(a)[None, :, None] * t, e[:, None, None] + np.sin(a)[None, :, None] * t)
	return (ground.far[i, j] < ground.sea).all(2), rays


def river_by(rivers, p, sea=0.0):
	"""The river nearest to a spot: (metres to its edge, its level, its width over the radius of its bend, over 0 when the spot is on the outer bank)."""
	best = (FAR, sea, 0.0)
	for r in rivers:
		d = np.hypot(r[:, 0] - p[0], r[:, 1] - p[1])
		k = int(np.argmin(d))
		edge = max(float(d[k] - r[k, 3] / 2), 0.0)
		if edge >= best[0]:
			continue
		run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(r[:, :2], axis=0).T))])
		a, c = (r[int(np.argmin(np.abs(run - run[k] - s * 1.5 * r[k, 3]))), :2] for s in (-1, 1))
		b = r[k, :2]
		area = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
		bend = 4 * area * r[k, 3] / max(math.dist(a, b) * math.dist(b, c) * math.dist(a, c), 1e-6)
		best = (edge, float(r[k, 2]), bend * (1.0 if (np.array(p) - b) @ (b - (a + c) / 2) > 0 else -1.0))
	return best


def of_walls(ground, rock, said, flow, s):
	"""What is measured at each station s: [{measure: value}]."""
	sea_z = ground.sea
	p, out, foot, head = s["p"], s["out"], s["foot"], s["head"]
	if not len(p):
		return []
	t = np.arange(-6.0, 81.0)
	line = ground.at(p[:, :1] + out[:, :1] * t, p[:, 1:] + out[:, 1:] * t)
	def first(under):
		return np.where(under.any(1), t[under.argmax(1)], FAR)
	wet = first(line < sea_z)
	strand = np.where((wet < FAR) & (foot <= sea_z + said["splash_m"] + 1), wet - np.minimum(first(line < sea_z + said["splash_m"]), wet), FAR)
	sea = p + out * (np.minimum(wet, 80.0) + 10.0)[:, None]
	ways, rays = fetch(ground, sea[:, 0], sea[:, 1], said)
	ways &= (wet < FAR)[:, None]
	a = np.radians(rays)
	face = np.maximum(out[:, :1] * np.cos(a) + out[:, 1:] * np.sin(a), 0.0)
	tree, nose = cKDTree(p), np.zeros(len(p))
	for k, near in enumerate(tree.query_ball_point(p, said["plan_m"])):
		if "line" in s:		# (the other bank of a gorge is no part of this wall)
			near = [q for q in near if s["line"][q] == s["line"][k]]
		nose[k] = -float(((p[near] - p[k]) @ out[k]).mean())
	# (a wave turns toward a nose and spreads in a hollow: half as much again at 12 m forward, half as much at 12 m back)
	attack = (ways * face).sum(1) / face.sum(1) * (1.0 + 0.5 * np.clip(nose / 12.0, -1.0, 1.0))
	right = np.stack([out[:, 1], -out[:, 0]], 1)
	back = s["rim"] - out * 9.0
	rim = np.stack([ground.at(*(back + right * v).T) for v in (-22, -14, -7, 0, 7, 14, 22)], 1)
	low = rim.mean(1) - rim[:, 2:5].min(1)
	i, j = ground.coarse(*(s["rim"] - out * 5.0).T)
	drain = np.max([flow[np.clip(i + a, 0, flow.shape[0] - 1), np.clip(j + b, 0, flow.shape[1] - 1)] * (ground.far[np.clip(i + a, 0, flow.shape[0] - 1), np.clip(j + b, 0, flow.shape[1] - 1)] > head - 7.0) for a in range(-2, 3) for b in range(-2, 3)], 0)
	sun = math.radians(said["sun_deg"] if rock.sun_deg is None else rock.sun_deg)
	# the broken rock at its foot: the longest slope of a heap under the wall's middle
	soft = nd.uniform_filter1d(line, 3, axis=1)
	slope = np.degrees(np.arctan(-np.gradient(soft, axis=1)))
	into = np.arange(2.0, 81.0, 2.0)
	mass = ground.at(p[:, :1] - out[:, :1] * into, p[:, 1:] - out[:, 1:] * into) > ((foot + head) / 2)[:, None]
	behind = np.where(mass.all(1), 80.0, into[(~mass).argmax(1)] - 2.0)
	lain = (slope > 22) & (slope < 44) & (line > sea_z - 3) & (line < (foot + 0.7 * (head - foot))[:, None])
	for low_z, high_z in rock.soft(p):		# (a soft bed is a slope of its own, and no heap)
		lain &= ~((line > low_z[:, None]) & (line < high_z[:, None]))
	rows = []
	for k in range(len(p)):
		best = (0.0, 0.0)
		label, count = nd.label(lain[k])
		for a, in nd.find_objects(label) if count else ():
			fall = float(line[k, a.start] - line[k, a.stop - 1])
			if fall > best[0] and a.stop - a.start > 3:
				best = (fall, math.degrees(math.atan(fall / (a.stop - 1 - a.start))))
		edge, level, bend = river_by(ground.rivers, s["toe"][k], sea_z) if ground.rivers else (FAR, sea_z, 0.0)
		water = level if edge < strand[k] else sea_z
		weak = [q for q in rock.weak(*p[k], foot[k], head[k], said) if q[0] > water + 2.0]
		z, hard = weak[0] if weak else (FAR, 0.0)
		vault = min(max(0.3 * (head[k] - foot[k]), 5.0), 25.0, 0.7 * hard) if weak else 0.0		# (the hollow's height, and what the whole rock left over it bears: the cutter refuses deeper)
		rows.append({"rise_m": head[k] - foot[k], "vault_m": 0.7 * hard if weak else FAR, "roof_m": BEARS * lean(rock.sheet, hard - vault) if weak and rock.sheet and rock.sheet.get("tension_kpa") else FAR, "strand_m": strand[k], "open_deg": float(ways[k].sum() * said["rays_deg"]), "attack": attack[k], "nose_m": nose[k], "hollow_m": -nose[k], "river_m": edge, "river_rise_m": level - foot[k] if edge < FAR else -FAR,
			"bend": bend, "drain_m2": drain[k], "rim_low_m": low[k], "joint_off_deg": rock.off(*-out[k]), "weak_on_wall": float(bool(weak)), "weak_m": z, "weak_up_m": z - water if weak else FAR, "hard_m": hard, "water_m": water, "splash_m": said["splash_m"],
			"lean_m": lean(rock.sheet, hard) if weak and rock.sheet and rock.sheet.get("tension_kpa") else 0.0, "shade": 0.5 - 0.5 * float(out[k] @ (math.cos(sun), math.sin(sun))), "heap_m": best[0], "heap_deg": best[1], "behind_m": behind[k]})
	return [{m: float(v) for m, v in r.items()} for r in rows]


def sides_of(ground, spots, side, half, said):
	"""How many sides of a narrow fall to the water within a wall's own spread, and the degrees of open water before the better one. spots: along it; half: its half width at each."""
	falls, open_ = 0, 0.0
	for s in (1, -1):
		ends = []
		for at, wide in zip(spots, half):
			t = np.arange(wide, wide + 45.0)
			under = ground.at(at[0] + s * side[0] * t, at[1] + s * side[1] * t) < ground.sea
			if under.any():
				ends.append(at + s * side * (t[under.argmax()] + 10.0))
		if ends:
			falls += 1
			open_ = max(open_, float(fetch(ground, *np.array(ends).T, said)[0].sum(1).max() * said["rays_deg"]))
	return falls, open_


def of_necks(ground, rock, said):
	"""The narrows of the high grounds: where a disc no longer passes though it passes on both sides; and the blades a table ends in, whose far mass, when the ground has none, is the one the map
	says (a body of rock is no height of the ground: front.arches)."""
	if ground.sea <= NO_SEA:
		return []
	h, corner = nd.uniform_filter(ground.h, 3)[::2, ::2], np.array((ground.n0, ground.e0), float)
	narrow, blades = [], []
	for level in range(said["high_ground"], int(h.max() - ground.sea) - 5, 12):
		high = h > level + ground.sea
		deep = nd.distance_transform_edt(high) * 2.0
		held, _ = nd.label(deep > 2.0)
		for r in range(3, 17):
			now, count = nd.label(deep > r)
			if not count:
				break
			boxes, sizes = nd.find_objects(now), np.bincount(now.ravel(), minlength=count + 1)
			of = [int(held[b][now[b] == k][0]) for k, b in enumerate(boxes, 1)]
			for parent in sorted({o for o in of if of.count(o) > 1}):
				kids = sorted([k for k, o in enumerate(of, 1) if o == parent and sizes[k] >= 12 and deep[boxes[k - 1]][now[boxes[k - 1]] == k].max() > r + 1.5], key=lambda k: -sizes[k])
				for kid in kids[1:]:
					one, two = np.argwhere(now == kid), np.argwhere(now == kids[0])
					far, near = cKDTree(two).query(one)
					a = int(np.argmin(far))
					if far[a] <= 40:
						narrow.append((level, r - 0.5, (one[a] + two[near[a]]) / 2 * 2.0, one * 2.0, two * 2.0, float(deep[tuple(one.T)].max())))
			held = now
		# (a blade: what a disc of blade_m does not cover, and the way it runs out from the body that disc covers)
		half = said["blade_m"] / 2.0
		body = nd.distance_transform_edt(deep <= half) * 2.0
		body = np.where(deep.max() > half, nd.distance_transform_edt(~(deep > half)) * 2.0 - half, FAR)
		thin, count = nd.label(high & (body > 1.0))
		for k, box in enumerate(nd.find_objects(thin), 1):
			spots = np.argwhere(thin[box] == k) + [b.start for b in box]
			run = body[tuple(spots.T)]
			if 12.0 <= run.max() < 120.0 and run.min() < 4.0:
				tip, root = spots[run > run.max() - 4].mean(0) * 2.0, spots[run < 4].mean(0) * 2.0
				blades.append((level, tip, root, spots * 2.0, run, deep[tuple(spots.T)]))
	rows, kept = [], []
	def room(mid, far):
		if any(math.dist(mid, q) < far for q in kept):
			return False
		kept.append(mid)
		return True
	for level, half, mid, one, two, peak in sorted(narrow, key=lambda f: (-f[0], f[1], f[2][0], f[2][1])):
		near = [q[np.hypot(*(q - mid).T) < 60] for q in (one, two)]
		if not all(len(q) for q in near) or not room(mid, 30.0):
			continue
		way = near[0].mean(0) - near[1].mean(0)
		way /= max(np.hypot(*way), 1e-6)
		side, at = np.array((-way[1], way[0])), mid + corner
		falls, open_ = sides_of(ground, [at], side, [half], said)
		tops = [float(np.median(ground.at(*(q + corner).T))) for q in near]
		high = float(np.median(ground.at(at[0] + way[0] * np.arange(-4, 5), at[1] + way[1] * np.arange(-4, 5)))) - ground.sea
		dip = rock.dip * math.dist(near[0].mean(0), near[1].mean(0))
		rows.append({"at": at, "out": way, "note": "", "m": {"neck_m": 2 * half, "high_m": high, "void_sides": falls, "open_deg": open_, "far_wide": peak / half, "far_share": min(2 * peak, float(np.ptp((one - mid) @ way))) / max(high, 1.0),
			"heads_off_m": max(abs(tops[0] - tops[1]) - dip, 0.0), "joint_off_deg": rock.off(*side), "water_m": ground.sea}})
	for level, tip, root, spots, run, deep in sorted(blades, key=lambda b: (-b[0], b[1][0], b[1][1])):
		mid = (tip + root) / 2
		if not room(mid, 40.0):
			continue
		way = (tip - root) / max(np.hypot(*(tip - root)), 1e-6)
		side, at = np.array((-way[1], way[0])), tip + corner
		steps = [t for t in np.arange(run.min() + 2, run.max() + 1, 4.0)]
		along = [(spots[np.abs(run - t) < 3].mean(0) + corner, float(deep[np.abs(run - t) < 3].max())) for t in steps]
		falls, open_ = sides_of(ground, [a for a, _ in along], side, [w for _, w in along], said)
		wide = 2.0 * float(np.median([w for _, w in along]))
		m = {"neck_m": wide, "high_m": float(np.median(ground.at(*(spots + corner).T))) - ground.sea, "void_sides": falls, "open_deg": open_, "far_wide": 0.0, "far_share": 0.0, "heads_off_m": 0.0, "joint_off_deg": rock.off(*side), "water_m": ground.sea}
		note = "the ground ends there"
		for body in rock.masses:
			line = np.array(body["line"], float)
			gone = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(line[:, :2], axis=0).T))])
			start = np.array([np.interp(body["anchor_m"], gone, line[:, i]) for i in (0, 1)])
			if "mass_m" in body and math.dist(start, at) < 40:
				far, neck = line[gone >= body["mass_m"] - 0.5], 2 * float(line[:, 2].min())
				m.update(neck_m=max(neck, 2.0), far_wide=2 * float(far[:, 2].max()) / neck, far_share=min(float(gone[-1] - body["mass_m"]), 2 * float(far[:, 2].max())) / m["high_m"], heads_off_m=max(abs(float(far[0, 3]) - ground.sea - m["high_m"]) - rock.dip * float(gone[-1]), 0.0))
				note = "the blade is the ground's, its far mass the map's (%s), a body of rock the ground does not hold yet" % body["id"]
		rows.append({"at": at, "out": way, "note": note, "m": m})
	return rows


def of_isles(ground, said):
	"""The masses alone in the water, and the land each was part of: straight, or by the one before it."""
	if ground.sea <= NO_SEA:
		return []
	label, count = nd.label(ground.h > ground.sea + said["splash_m"])
	size = np.bincount(label.ravel(), minlength=count + 1)
	edge = set(np.concatenate([label[0], label[-1], label[:, 0], label[:, -1]]).tolist())
	land = np.isin(label, [k for k in range(1, count + 1) if size[k] > 20000 or k in edge and size[k] > 4000])
	if not land.any():
		return []
	far, near = nd.distance_transform_edt(~land, return_indices=True)
	boxes, rows = nd.find_objects(label), []
	for k in range(1, count + 1):
		if k in edge or not 20 <= size[k] <= 8000 or land[boxes[k - 1]][label[boxes[k - 1]] == k].any():
			continue
		spots = np.argwhere(label[boxes[k - 1]] == k) + [b.start for b in boxes[k - 1]]
		high = float(np.percentile(ground.h[tuple(spots.T)], 95)) - ground.sea
		if high < 8.0:
			continue
		q = spots[int(np.argmin(far[tuple(spots.T)]))]
		rows.append({"spots": spots, "high": high, "off": float(far[tuple(q)]), "from": near[:, q[0], q[1]].astype(float), "mid": spots.mean(0), "last": q.astype(float)})
	# (a row of them: the second stands off the first, not off the land)
	for a in sorted(rows, key=lambda r: r["off"]):
		steps = [(float(cKDTree(b["spots"]).query(a["spots"])[0].min()), i) for i, b in enumerate(rows) if b is not a and b["off"] < a["off"]]
		a["step"], a["by"] = min(steps) if steps else (FAR, None)
	out = []
	for a in rows:
		root, seen = a, 0
		while root["step"] < min(root["off"], 90.0) and seen < 6:
			root, seen = rows[root["by"]], seen + 1
		shore = root["from"]
		i, j = (int(v) for v in shore)
		disc = (slice(max(i - 80, 0), i + 81), slice(max(j - 80, 0), j + 81))
		n, e = np.ogrid[disc[0].start:min(disc[0].stop, land.shape[0]), disc[1].start:min(disc[1].stop, land.shape[1])]
		round_ = (n - i) ** 2 + (e - j) ** 2 <= 6400
		mine = np.argwhere(land[disc] & round_) + (disc[0].start, disc[1].start)
		share = len(mine) / float(round_.sum())
		way, on = shore - mine.mean(0), a["mid"] - shore
		turn = math.degrees(math.acos(np.clip(way @ on / max(np.hypot(*way) * np.hypot(*on), 1e-6), -1, 1)))
		at = a["mid"] + (ground.n0, ground.e0)
		rim = float(np.hypot(*(a["spots"] - a["mid"]).T).max())
		open_ = fetch(ground, at[:1] + on[0] / max(np.hypot(*on), 1e-6) * rim, at[1:] + on[1] / max(np.hypot(*on), 1e-6) * rim, said)[0].sum() * said["rays_deg"]
		out.append({"at": at, "out": on / max(np.hypot(*on), 1e-6), "m": {"high_m": a["high"], "wide_m": 2 * math.sqrt(len(a["spots"]) / math.pi), "off_m": min(a["off"], a["step"]), "land_share": share, "line_off_deg": turn,
			"tall_share": a["high"] / max(float(np.percentile(ground.h[tuple(mine.T)], 90)) - ground.sea, 1.0), "open_deg": float(open_), "water_m": ground.sea}})
	return out


def of_falls(ground, rock, said):
	"""Where a river leaves its bed for a lower one: each fall with its steps, a step where the ground under its line goes down steeper than fall_deg."""
	rows, steep = [], math.tan(math.radians(said["fall_deg"]))
	runs = []
	flows = dict(enumerate(getattr(ground, "flows", ())))
	flows = [flows.get(k) for k, r in enumerate(ground.rivers) if len(r) > 1]
	for r in (r for r in ground.rivers if len(r) > 1):
		run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(r[:, :2], axis=0).T))])
		each = np.arange(0.0, run[-1] + 0.01, 1.0)
		q = np.stack([np.interp(each, run, r[:, k]) for k in range(4)], 1)
		bed = ground.at(q[:, 0], q[:, 1]).astype(float)
		runs.append((q, bed))
	for number, (q, bed) in enumerate(runs):
		if len(q) < 10:
			continue
		down = np.zeros(len(q), bool)
		down[:-1] = bed[:-1] - bed[1:] > 0.5 * steep
		down &= np.append(bed[:-2] - bed[2:], [0, 0]) > 2 * 0.7 * steep
		label, count = nd.label(nd.binary_closing(np.pad(down, 2), np.ones(3))[2:-2])
		steps = [(a.start, min(a.stop, len(q) - 1)) for a, in nd.find_objects(label)] if count else []
		steps = [(a, b) for a, b in steps if bed[a] - bed[b] >= said["step_least_m"]]
		groups = []
		for a, b in steps:		# (a tread no longer than two widths, or than what falls over it: one fall, in steps)
			if groups and a - groups[-1][-1][1] <= max(2.0 * q[a, 3], bed[groups[-1][-1][0]] - bed[groups[-1][-1][1]]):
				groups[-1].append((a, b))
			else:
				groups.append([(a, b)])
		for of in groups:
			a, b = of[0][0], of[-1][1]
			drop = float(bed[a] - bed[b])
			if drop < said["fall_m"]:
				continue
			before, after = max(a - 6, 0), min(a + 6, len(q) - 1)
			way = q[after, :2] - q[before, :2]
			way /= max(np.hypot(*way), 1e-6)
			at, behind = q[a, :2], q[0, :2] - (q[min(6, len(q) - 1), :2] - q[0, :2]) / 6.0 * 12.0
			weak = [w for w in rock.weak(*at, bed[b], bed[a] + 0.6, said) if w[0] > bed[b] + 0.5]
			z, hard = weak[-1] if weak else (FAR, 0.0)
			main, share = FAR, 0.0
			arms, blade = 1, 0.0
			for other, (o, _) in enumerate(runs):
				if other == number:
					continue
				d = np.hypot(*(o[:, :2] - q[b, :2]).T)
				k = int(d.argmin())
				if d[k] < main:
					main, share = float(d[k]), float(o[k, 3] / q[a, 3])
				up = min(a, 40)
				if up > 3 and np.hypot(*(o[:, :2] - q[a - up, :2]).T).min() < q[a, 3] and np.hypot(*(o[:, :2] - at).T).min() > q[a, 3]:		# (one river over it, two at the brink)
					arms, blade = arms + 1, float(np.hypot(*(o[:, :2] - at).T).min())
			flow = flows[number]
			rows.append({"at": at, "out": way, "note": "", "q": q, "bed": bed, "steps": of, "flow": flow, "m": {"drop_m": drop, "wide_m": float(q[a, 3]), "flow_m3_s": float(flow or (q[a, 3] / WIDE) ** 2), "steps": float(len(of)), "weak_on_wall": float(bool(weak)),
				"weak_m": z, "weak_up_m": z - float(bed[b]) if weak else FAR, "hard_m": hard, "lean_m": lean(rock.sheet, hard) if weak and rock.sheet and rock.sheet.get("tension_kpa") else 0.0, "main_m": main, "main_share": share, "arms": float(arms), "blade_m": blade,
				"start_under_m": float(ground.at(*behind) - bed[0]) if a <= 8 else 0.0, "water_m": float(bed[b])}})
	return rows


WIDE = 4.0		# a bed as wide as water makes it: width = 4 times the root of what it carries, m, m3/s: a stream in stones, as the river of this place is laid (Lacey 1930 says 4.8, for canals in silt)
G = 9.81


def sheet_of(flow, wide, drop):
	"""(how deep the water passes the lip, how far it lands from it, how deep it digs): critical depth on a level lip; a free throw at the speed of that depth; Veronese 1937, 1.90 H^0.225 q^0.54 from the water's own level, the most a bed of
	loose stones gives, rock being slower."""
	q = flow / wide
	deep = (q * q / G) ** (1 / 3.0)
	return deep, math.sqrt(G * deep) * math.sqrt(2 * drop / G), 1.90 * drop ** 0.225 * q ** 0.54


def falling(q, rock, said):
	"""What the rock of a fall must be, from what the river brings: its lips, what is behind the water, its basins, what stays clear of it, the blocks under it. World metres."""
	m, line, bed = q["m"], q["q"], q["bed"]
	flow, wide, clear = m["flow_m3_s"], m["wide_m"], said["clear_m"]
	def at(k, o, a, z):
		w = line[min(k + 6, len(line) - 1), :2] - line[max(k - 6, 0), :2]
		w = w / max(np.hypot(*w), 1e-6)
		return [round(float(v), 2) for v in (*(line[k, :2] + w * o + np.array((-w[1], w[0])) * a), z)]
	steps, lips = [], []
	for n, (a, b) in enumerate(q["steps"]):
		drop = float(bed[a] - bed[b])
		over, throw, dug = sheet_of(flow, wide, drop)
		# its basin: the length that is left to it is the tread; its water is level with the sill it leaves by
		room = float(q["steps"][n + 1][0] - b) if n + 1 < len(q["steps"]) else FAR
		long_ = min(throw + 3.0 * dug, max(room, throw + 1.0))
		half = wide / 2 + 1.5 * min(dug, long_ / 3.0)
		lip = [at(a, 0, -wide / 2, bed[a]), at(a, 0, wide / 2, bed[a])]
		mid, reach = (long_ - 0.15 * throw) / 2, (long_ + 0.15 * throw) / 2
		steps.append({"lip": lip, "drop_m": round(drop, 1), "over_lip_m": round(over, 2), "lands_m": round(throw, 1), "pool": {"outline": [at(a, mid + reach * math.cos(t), half * math.sin(t), bed[b])[:2] for t in np.radians(np.arange(0, 360, 30))],
			"level_m": round(float(bed[b]) + over, 2), "deep_m": round(min(dug, long_ / 3.0), 1), "deepest": at(a, throw, 0, bed[b])[:2], "sill_m": round(float(bed[b]), 2)}})
	a, b = q["steps"][0]
	last, (_, foot) = steps[-1], q["steps"][-1]
	behind = None
	if m["lean_m"] >= 1.0 and m["weak_m"] - max(bed[b], bed[q["steps"][0][1]] if m["weak_m"] > bed[q["steps"][0][1]] else bed[b]) <= said["spray_up_m"]:
		deep = min(BEARS * m["lean_m"], 5.0)
		over = m["weak_m"] - bed[b]
		high = float(np.clip(1.2 * deep + 1.0, 1.5, max(over, 1.5)))
		if over - high < 3.0:		# (so near the basin's level, it goes down to it)
			high = float(over)
		floor = m["weak_m"] - high
		behind = {"form": "brow", "deep_m": round(deep, 1), "high_m": round(high, 1), "wide_m": round(wide + 2 * clear, 1), "floor_m": round(floor, 1), "roof_m": round(m["weak_m"], 1), "bears_m": round(m["lean_m"], 1),
			"walk": bool(high >= 2.2 and deep + steps[0]["lands_m"] * 0.7 >= 1.2 and floor - steps[0]["pool"]["level_m"] <= 2.0)}
	side = wide / 2 + clear
	out = {"kind": q["cause"].get("kind", "veil"), "lip": steps[0]["lip"], "drop_m": round(m["drop_m"], 1), "wide_m": round(wide, 1), "flow_m3_s": round(flow, 2), "flow": "said" if q["flow"] else "from its width", "behind": behind or "none", "pool": last["pool"],
		"clear": [{"outline": [at(i, -4.0 if n == 0 else 0.0, -side, 0)[:2], at(i, one["lands_m"] + clear, -side, 0)[:2], at(i, one["lands_m"] + clear, side, 0)[:2], at(i, -4.0 if n == 0 else 0.0, side, 0)[:2]], "from_m": one["pool"]["level_m"], "to_m": round(float(bed[i]) + max(1.0, one["over_lip_m"] + 0.5), 1), "lip_m": round(float(bed[i]), 1), "bed_m": 4.0 if n == 0 else 0.0}
			for n, (one, (i, _)) in enumerate(zip(steps, q["steps"]))]}
	if len(steps) > 1:
		out["steps"] = steps
	# the blocks that stay under it: what the stream cannot move (Shields 0.045, its depth by Manning, 0.05), no larger than the bed that fell
	end = min(foot + int(6 * wide) + 1, len(line) - 1)
	first = min(foot + int(last["lands_m"] + 3 * last["pool"]["deep_m"]) + 1, end)
	slope = max(float(bed[first] - bed[end]) / max(end - first, 1), 0.005)
	deep = (flow / wide * 0.05 / math.sqrt(slope)) ** 0.6
	least = max(deep * slope / (1.65 * 0.045), 0.5)
	most = max(min(m["hard_m"] or 2.0, float((rock.sheet or {}).get("block_m", [0, 3])[1]), 0.6 * wide), least)
	out["blocks"] = {"stay_from_m": round(least, 2), "stones": []}
	for n in range(int(np.clip((end - first) / max(wide, 1.0) * 1.5, 0, 7))):		# (wedged from bank to bank: by one side, then the other, the largest first)
		k, size = first + int((n + 0.5) * wide / 1.5), max(most * 0.82 ** n, least)
		if k < end:
			out["blocks"]["stones"].append({"at": at(k, 0, (0.5 * wide - 0.35 * size) * (1 if n % 2 else -1), bed[k] - 0.3 * size), "size_m": round(size, 1)})
	return out


# 3 --- what has a cause

def lacking(m, needs, but=()):
	"""The needs a place does not meet: [(what the place would need, the measure, what it is, the bound)]."""
	out = []
	for measure, way, bound, words in needs:
		if measure not in but and not (m[measure] >= bound if way == "at least" else m[measure] <= bound):
			out.append((words, measure, m[measure], way, bound))
	return out


def stretches(s, on, rows=(), follows=None):
	"""The stations that hold, in stretches: [their numbers], each looking the way of its neighbour. follows: [measure, metres]: what runs on from one to the next (a bed), and ends the stretch where it does not."""
	on = np.flatnonzero(on)
	if not len(on):
		return []
	pairs = cKDTree(s["p"][on]).query_pairs(9.5, output_type="ndarray")
	pairs = pairs[(s["out"][on[pairs[:, 0]]] * s["out"][on[pairs[:, 1]]]).sum(1) > 0.5]
	if follows and len(pairs):
		v = np.array([rows[k][follows[0]] for k in on])
		pairs = pairs[np.abs(v[pairs[:, 0]] - v[pairs[:, 1]]) < follows[1]]
	_, of = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), shape=(len(on), len(on))), directed=False)
	return [on[of == k] for k in range(of.max() + 1)]


def of_form(name, form, rock, s, rows, said):
	"""Every place where this form has a cause, the strongest first: [{..., "by"}], before any is set aside for a stronger one beside it."""
	out = []
	if rock.id in form["never"] or name in (rock.sheet or {}).get("no_form", []):
		return out
	for cause in form["causes"]:
		if form["at"] == "wall":
			on = np.array([not lacking(m, cause["needs"], ("reach_m",)) for m in rows], bool)
			for of in stretches(s, on, rows, form.get("follows")):
				p = s["p"][of]
				best = int(of[max(range(len(of)), key=lambda k: (round(rows[of[k]][form["strength"]], 3), -p[k, 0], -p[k, 1]))])
				m = dict(rows[best], reach_m=float(max(len(of) * said["step_m"], np.hypot(*np.ptp(p, axis=0)))))
				if not lacking(m, cause["needs"]):
					out.append({"cause": cause, "m": m, "at": s["p"][best], "out": s["out"][best], "of": of})
		else:
			out += [{**{k: v for k, v in r.items() if k in ("q", "bed", "steps", "flow")}, "cause": cause, "m": r["m"], "at": r["at"], "out": r["out"], "of": None, "note": r.get("note")} for r in rows if not lacking(r["m"], cause["needs"])]
	return sorted(out, key=lambda q: (-round(q["m"][form["strength"]], 3), q["at"][0], q["at"][1]))


def told(name, form, q, s, rows):
	"""A place as it is written: its spot and its line in the ground's own metres, its cause in words, its size, its band of lips."""
	m = q["m"]
	size = {k: round(min(float(np.clip(m[v[0]] * v[1], v[2], v[3])), m[v[4]] if len(v) > 4 else FAR), 1) for k, v in form["size"].items() if abs(m[v[0]]) < FAR}		# (a measure that found nothing gives no size: a rock with no weak bed roofs a cave where its joint ends)
	line = [[round(float(v), 1) for v in s["p"][k]] for k in q["of"]] if q["of"] is not None else []
	out = {"form": name, "by": q["cause"]["by"], "why": q["cause"]["says"] + (": " + q["note"] if q.get("note") else ""), "at": [round(float(v), 1) for v in q["at"]],
		"looks_deg": round(math.degrees(math.atan2(q["out"][1], q["out"][0])) % 360), "strength": round(m[form["strength"]], 2), "size": size, "bounded_by": form["bounded_by"],
		"measured": {k: round(m[k], 2) for k in dict.fromkeys(n[0] for n in q["cause"]["needs"])}, "line": line}
	if q["of"] is not None:
		out["reach_m"] = round(m["reach_m"])
		out["looks"] = [[round(float(v), 2) for v in s["out"][k]] for k in q["of"]]
	if form["at"] == "fall":
		out.update(q["falls"])
	if form.get("lip"):
		out["lip_m"] = [[round(rows[k][a] + more, 1) for a, more in form["lip"]] for k in q["of"]]
	return out


class Reading:
	"""A ground, read. stations(ground, said): the spots along its walls, {"p", "out", "foot", "head", "rim", "toe"} (of_lines, or a reader of its own)."""
	def __init__(self, words, ground, rock, stations, tell=lambda *_: None):
		began = time.time()
		def cost(what):
			nonlocal began
			tell(what, time.time() - began)
			began = time.time()
		self.words, self.said, self.ground, self.rock = words, words["read"], ground, rock
		flow = drained(ground.far, ground.sea)
		cost("the rain")
		self.s = stations(ground, self.said)
		self.walls = of_walls(ground, rock, self.said, flow, self.s)
		cost("the walls, %d stations: water, waves, rim, beds, heaps" % len(self.walls))
		self.necks = of_necks(ground, rock, self.said)
		cost("the narrows, %d" % len(self.necks))
		self.isles = of_isles(ground, self.said)
		cost("the masses alone in the water, %d" % len(self.isles))
		self.falls = of_falls(ground, rock, self.said) if "fall" in words["forms"] else []
		cost("the falls, %d" % len(self.falls))
		self.places, self.beaten = {}, {}
		for name, form in words["forms"].items():
			self.places[name], self.beaten[name] = [], []
			for q in of_form(name, form, rock, self.s, self.rows(form), self.said):
				over = next((o for o in self.places[name] if math.dist(o["at"], q["at"]) < form["apart_m"]), None)
				if over is None:
					if form["at"] == "fall":
						q["falls"] = falling(q, rock, self.said)
					self.places[name].append(q)
				else:
					self.beaten[name].append((q, over))
		cost("the causes")

	def rows(self, form):
		return {"wall": self.walls, "neck": self.necks, "isle": self.isles, "fall": self.falls}[form["at"]]

	def inside(self, at):
		return True

	def where(self, at):
		"""A spot as it is said to who asks: north, east."""
		return "%.0f, %.0f" % (at[0], at[1])

	def told(self, name, q):
		return told(name, self.words["forms"][name], q, self.s, self.walls)

	def list(self):
		return [self.told(name, q) for name, found in self.places.items() for q in found if self.inside(q["at"])]

	def never(self, name):
		return self.rock.id in self.words["forms"][name]["never"] or name in (self.rock.sheet or {}).get("no_form", [])

	def in_words(self, q, at):
		size = ", ".join("%s %g" % (k.replace("_m", ""), v) for k, v in q["size"].items())
		return "%s%-6s %5d, %5d  looks %3d%s  %s m | %s | until %s" % (q["kind"] + ": " if "kind" in q else "", q["form"], *at, q["looks_deg"], "  %3d m along" % q["reach_m"] if "reach_m" in q else "", size, q["why"], q["bounded_by"])

	def nearest(self, name):
		"""Of a form that stands nowhere, the place that lacks the least: (where, the cause, what it lacks), or None when the ground has no such place at all."""
		form = self.words["forms"][name]
		rows = self.rows(form)
		at = self.s["p"] if form["at"] == "wall" else [r["at"] for r in rows]
		but = ("reach_m",) if form["at"] == "wall" else ()
		tried = [(len(short), k, c["by"], short) for c in form["causes"] for k, r in enumerate(rows) for short in [lacking(r if form["at"] == "wall" else r["m"], c["needs"], but)]]
		if not tried:
			return None
		_, k, by, short = min(tried, key=lambda t: t[:2])
		return at[k], by, short

	def why(self, name, at):
		"""One spot asked for one form, said aloud: 0 yes, 1 no."""
		form, words = self.words["forms"][name], self.words
		if self.never(name):
			print("NO: %s never stands so (%s)" % (self.rock.id, "; ".join(self.rock.sheet["fails"] if self.rock.sheet else [])))
			return 1
		def off(q):
			return math.dist(q["at"], at) if q["of"] is None else float(np.hypot(*(self.s["p"][q["of"]] - at).T).min())
		for q in self.places[name]:
			if off(q) < 20:
				said = self.told(name, q)
				print("YES, %s: %s" % (q["cause"]["by"], self.in_words(said, said.get("world", said.get("at")))))
				for k, v in said["measured"].items():
					print("   %s: %g" % (words["measures"][k], v))
				return 0
		for q, over in self.beaten[name]:
			if off(q) < 20:
				print("NO: the cause is there (%s) but a stronger one stands %.0f m away, at %s: %s" % (q["cause"]["says"], math.dist(q["at"], over["at"]), self.where(over["at"]), form["why_apart"]))
				return 1
		rows = self.rows(form)
		spots = self.s["p"] if form["at"] == "wall" else np.array([q["at"] for q in rows]).reshape(-1, 2)
		far = np.hypot(*(spots - at).T) if len(spots) else np.array([FAR])
		what, most = {"wall": ("great wall", 25), "neck": ("narrow of a high ground", 40), "isle": ("mass alone in the water", 40), "fall": ("river that leaves its bed", 40)}[form["at"]]
		if far.min() > most:
			print("NO: no %s here%s" % (what, ": the nearest is %.0f m away, at %s" % (far.min(), self.where(spots[far.argmin()])) if len(spots) else ""))
			for one in form.get("not_read", []):
				print("  not read yet: %s" % one)
			return 1
		m = rows[int(far.argmin())] if form["at"] == "wall" else rows[int(far.argmin())]["m"]
		print("NO. It would need:")
		for cause in form["causes"]:
			short = lacking(m, cause["needs"], ("reach_m",) if form["at"] == "wall" else ())
			print("  by %s:%s" % (cause["by"], "" if short else " a longer stretch (%g m)" % next((n[2] for n in cause["needs"] if n[0] == "reach_m"), 0)))
			for one in short:
				print("    - %s" % self.need(one))
		for one in form.get("not_read", []):
			print("  not read yet: %s" % one)
		return 1

	def need(self, one):
		words, k, v, way, bound = one
		return "%s (%s: %s, %s %g)" % (words, self.words["measures"][k], "none" if abs(v) >= FAR else "%.1f" % v, way, bound)


TONES = {"notch": (60, 170, 255), "brow": (255, 150, 40), "alcove": (170, 110, 255), "cave": (20, 60, 200), "gully": (60, 200, 120), "scar": (235, 70, 60), "stack": (255, 225, 60), "arch": (255, 60, 200), "fall": (120, 230, 255)}


def draw(r, title, places, path, box=None, more=()):
	"""The ground from above, north up: the relief, the walls, each place with its number, the words beside. box: (north, east) of its first cell and its two sides, metres; more: lines said under the places."""
	from PIL import Image, ImageDraw, ImageFont
	g = r.ground
	n0, e0, tall, wide = box or (g.n0, g.e0, *g.h.shape)
	big = 1512.0 / max(tall, wide)
	h = g.h[n0 - g.n0:n0 - g.n0 + tall, e0 - g.e0:e0 - g.e0 + wide]
	dry = g.sea <= NO_SEA
	base = float(h.min()) if dry else g.sea
	gn, ge = np.gradient(h)
	light = np.clip(0.62 + (ge * 0.5 - gn * 0.6) / np.sqrt(1 + gn * gn + ge * ge) * 0.6, 0, 1)[..., None]
	land = np.clip((h - base) / 90.0, 0, 1)[..., None]
	im = np.where(h[..., None] < g.sea, np.array((52, 84, 112)) * (0.75 + 0.25 * light) * np.clip(1 + (h[..., None] - base) / 60, 0.6, 1), (np.array((120, 128, 104)) * (1 - land) + np.array((206, 200, 184)) * land) * (0.45 + 0.6 * light))
	high_, wide_ = int(tall * big), int(wide * big)
	try:
		type_, small = ImageFont.truetype("arialbd.ttf", 22), ImageFont.truetype("arial.ttf", 17)
	except OSError:
		type_ = small = ImageFont.load_default()
	# (the words first: they say how tall the sheet is)
	x, y, lines, pen = wide_ + 18, 14, [], ImageDraw.Draw(Image.new("RGB", (4, 4)))
	def folded(text, tone):
		nonlocal y
		line = ""
		for word in text.split() + [None]:
			if word is None or pen.textlength(line + " " + word, font=small) > 715:
				lines.append((x + 22, y, line, tone, small))
				y, line = y + 20, ""
			line = (line + " " + word).strip() if word else ""
	lines.append((x, y, title, (240, 240, 240), type_))
	y += 40
	for number, q in enumerate(places, 1):
		tone = TONES.get(q["form"], (255, 255, 255))
		lines.append((x, y, "%d  %s  %d, %d  %s" % (number, q["form"], *q.get("world", q.get("at")), "%d m along" % q["reach_m"] if "reach_m" in q else ""), tone, type_))
		y += 26
		folded(q["why"] + " (" + ", ".join("%s %g" % (k.replace("_m", " m"), v) for k, v in q["size"].items()) + ")", (205, 205, 205))
		y += 9
	for name, text in more:
		lines.append((x, y, name, tuple(int(0.6 * v + 40) for v in TONES.get(name.split()[-1], (200, 200, 200))), type_))
		y += 26
		folded(text, (150, 150, 150))
		y += 9
	sheet = Image.new("RGB", (wide_ + 760, max(high_, y)), (24, 26, 30))
	sheet.paste(Image.fromarray(np.clip(im[::-1], 0, 255).astype(np.uint8)).resize((wide_, high_), Image.LANCZOS), (0, 0))
	pen = ImageDraw.Draw(sheet)
	def xy(n, e):
		return (e - e0) * big, high_ - (n - n0) * big
	if dry:
		for v in g.rivers:
			for q in v:
				(a, b), c = xy(*q[:2]), max(1.5, q[3] * big / 2)
				pen.ellipse((a - c, b - c, a + c, b + c), fill=(70, 120, 160))
	for p in r.s["p"]:
		if r.inside(p):
			a, b = xy(*p)
			pen.rectangle((a - 1, b - 1, a + 1, b + 1), fill=(90, 84, 74))
	seen, labels = {}, []		# (two forms of one spot stand side by side in the picture)
	for number, q in enumerate(places, 1):
		tone = TONES.get(q["form"], (255, 255, 255))
		for (n, e), (on, oe) in zip(q["line"], q.get("looks", [])):
			k = seen[(n, e)] = seen.get((n, e), -1) + 1
			a, b = xy(n + (5 + 6 * k) * on, e + (5 + 6 * k) * oe)
			pen.ellipse((a - 4, b - 4, a + 4, b + 4), fill=tone)
		a, b = xy(*q.get("laid", q.get("at")))
		if not q["line"]:
			pen.ellipse((a - 17, b - 17, a + 17, b + 17), outline=tone, width=4)
		out = math.radians(q["looks_deg"])
		for far in range(34, 400, 30):
			c, d = a + far * math.sin(out), b - far * math.cos(out)
			c, d = min(max(c, 16), wide_ - 16), min(max(d, 16), high_ - 16)
			if all(math.dist((c, d), one) > 28 for one in labels):
				break
		labels.append((c, d))
		pen.line((a, b, c, d), fill=tone, width=2)
		pen.ellipse((c - 14, d - 14, c + 14, d + 14), fill=(20, 20, 24), outline=tone, width=3)
		pen.text((c, d), str(number), fill=(255, 255, 255), font=small, anchor="mm")
	for a, b, text, tone, font in lines:
		pen.text((a, b), text, fill=tone, font=font)
	sheet.save(path)


# 4 --- a plain ground: a height map, its table, its walls' lines

def of_lines(walls, step, looks=None):
	"""Stations along the lines of a wall.json. Each line has its void on the side a quarter turn to the right of who follows it with x to the east and y to the north, as wall_ground.py writes them; looks: the way a wall alone looks."""
	out = {k: [] for k in ("p", "out", "foot", "head", "rim", "toe", "line")}
	for number, wall in enumerate(walls):
		q = np.array([[*p["at"][:2], p["foot"], p["head"]] for p in wall["line"]], float)
		if looks is not None and (q[-1, :2] - q[0, :2]) @ (-math.sin(math.radians(looks)), math.cos(math.radians(looks))) < 0:
			q = q[::-1]
		run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))])
		each = np.arange(0.0, run[-1] + 0.01, 1.0)
		q = np.stack([np.interp(each, run, q[:, k]) for k in range(4)], 1)
		if len(q) < 3:
			continue
		way = np.gradient(nd.gaussian_filter1d(q[:, :2], 3.0, axis=0, mode="nearest"), axis=0)
		way /= np.maximum(np.hypot(*way.T), 1e-9)[:, None]
		void = np.stack([way[:, 1], -way[:, 0]], 1)
		deep = np.maximum(q[:, 3] - q[:, 2], 0.0) / math.tan(math.radians(wall.get("face_deg", 85.0)))
		at = np.arange(min(int(step / 2), len(q) - 1), len(q), max(int(step), 1))
		for key, value in (("toe", q[:, :2]), ("p", q[:, :2] - void * deep[:, None] / 2), ("rim", q[:, :2] - void * deep[:, None]), ("out", void), ("foot", q[:, 2]), ("head", q[:, 3]), ("line", np.full(len(q), number))):
			out[key].append(value[at])
	return {k: np.concatenate(v) if v else np.zeros((0, 2) if k in ("p", "out", "rim", "toe") else 0) for k, v in out.items()}


def plain_ground(path, table):
	if path.lower().endswith(".npy"):
		h = np.load(path).astype(float)
	else:
		from PIL import Image
		h = np.asarray(Image.open(path)).astype(float) / 65535.0 * (table["high_m"] - table["low_m"]) + table["low_m"]
	n0, e0 = (int(round(v)) for v in table.get("at", [0, 0]))
	cell = float(table["cell_m"])
	if cell != 1.0:
		n, e = (np.arange(0, (k - 1) * cell + 0.01) / cell for k in h.shape)
		h = nd.map_coordinates(h, np.stack(np.meshgrid(n, e, indexing="ij")), order=1, mode="nearest")
	h = h.astype(np.float32)
	n, e = (k // COARSE for k in h.shape)
	far = h[:n * COARSE, :e * COARSE].reshape(n, COARSE, e, COARSE).mean((1, 3))
	said, rivers, flows = table.get("river") or [], [], []
	for one in said if isinstance(said, list) else [said]:
		p = np.array([[*q, *(one["level_m"], one["wide_m"])[len(q) - 2:]] for q in one["line"]], float)
		run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))])
		rivers.append(np.stack([np.interp(np.arange(0.0, run[-1], 2.0), run, p[:, k]) for k in range(4)], 1))
		flows.append(one.get("flow_m3_s"))
	return Ground(h, n0, e0, far, n0, e0, float(table["sea_m"]) if table.get("sea_m") is not None else NO_SEA, rivers, flows)


def plain_rock(name, table):
	sheets = read_json(ROCKS)["rocks"]
	if name not in sheets:
		sys.exit("no rock is called %s: %s" % (name, ", ".join(sheets)))
	dip = table.get("dip") or {"deg": 0.0, "to_deg": 0.0}
	a, k, at = math.radians(dip["to_deg"]), math.tan(math.radians(dip["deg"])), dip.get("from", [0, 0])
	beds = table.get("beds", [])
	return Rock(name, sheets[name], [(90.0 - v) % 180 for v in table.get("joints_deg", [])], k, [(q["top_m"], q["hard_m"]) for q in table.get("weak", [])], [(low["top_m"], up["foot_m"]) for up, low in zip(beds, beds[1:]) if up["foot_m"] > low["top_m"]],
		lambda p: ((p[..., 0] - at[0]) * math.cos(a) + (p[..., 1] - at[1]) * math.sin(a)) * k, table.get("sun_deg"))


def main():
	if len(sys.argv) not in ((6, 7) if sys.argv[1:2] == ["read"] else (8,)) or sys.argv[1] not in ("read", "why"):
		sys.exit(__doc__)
	what, height, table, wall, name = sys.argv[1:6]
	began, table, said, words = time.time(), read_json(table), read_json(wall), read_json(WORDS)
	walls = said.get("walls") or ([{"line": said["line"]}] if "line" in said else None)
	if not walls:
		sys.exit("%s has no line of a wall: python wall_ground.py read %s <table.json> %s writes them" % (wall, height, wall))
	if what == "why" and sys.argv[7] not in words["forms"]:
		sys.exit("no form is called %s: %s" % (sys.argv[7], ", ".join(words["forms"])))
	r = Reading(words, plain_ground(height, table), plain_rock(name, table), lambda ground, read: of_lines(walls, read["step_m"], None if "walls" in said else said["looks_deg"]))
	if what == "why":
		at = [float(v) for v in sys.argv[6].split(",")]
		print("%s at %g, %g (%s)?" % (sys.argv[7], *at, name))
		return r.why(sys.argv[7], at)
	places, km, refused = r.list(), max(len(r.walls) * r.said["step_m"], 1) / 1000.0, []
	for form, words_ in words["forms"].items():
		if not r.places[form]:
			near = None if r.never(form) else r.nearest(form)
			none = {"neck": "no narrow of a high ground between two waters", "isle": "no mass alone in the water", "fall": "no river leaves its bed for a lower one", "wall": "no wall"}[words_["at"]]
			refused.append(("no " + form, "%s never stands so" % name if r.never(form) else none if near is None else "the place that lacks the least, %s, would need, by %s: %s" % (r.where(near[0]), near[1], "; ".join(r.need(v) for v in near[2]) or "a longer stretch")))
	title = "%s: %d place%s on %.1f km of wall (%s)" % (table.get("name", said.get("name", "")), len(places), "" if len(places) == 1 else "s", km, name)
	folder = sys.argv[6] if len(sys.argv) > 6 else os.path.dirname(os.path.abspath(wall))
	os.makedirs(folder, exist_ok=True)
	base = os.path.join(folder, table.get("name") or said["name"])
	with open(base + ".causes.json", "w", encoding="utf-8", newline="\n") as f:
		json.dump({"rock": name, "wall_m": round(1000 * km), "places": places, "refused": {k[3:]: v for k, v in refused}}, f, indent="\t")
	draw(r, title, places, base + ".causes.png", None, refused)
	print(title)
	for number, q in enumerate(places, 1):
		print("  %2d %s" % (number, r.in_words(q, q["at"])))
	for form, text in refused:
		print("  %s: %s" % (form, text))
	print("  %.1f s; %s.causes.json, .png" % (time.time() - began, base.replace("\\", "/")))
	return 0


if __name__ == "__main__":
	sys.exit(main())
