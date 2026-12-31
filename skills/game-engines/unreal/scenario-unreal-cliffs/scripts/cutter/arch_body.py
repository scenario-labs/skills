"""THE BODY OF AN ARCH, READ IN ITS PLACE: one mass from inside the wall it leaves to the wall it joins (or to a far mass that falls to the sea), and what went through it. arch_plan.py says the opening, this says the rock.

	python arch_body.py <place .json> <arch id> --ground <heights .npz> --corner <east,north of its first cell> [--storeys <laid pieces .json> --laid <east,north>] --out <folder> [--read]	(--read: the anchors alone)

THE GROUND: `height_cm` in the .npz, one height a metre, rows from south to north. THE PLACE: a .json whose `front` says how its rock lies there, `bedding` {levels: the weak beds, metres, at the spot `at` [east, north]; dip: metres a metre; turn: the bearing they climb to} and `joints` {turn: degrees}, and `arches`, what is asked. THE LAID PIECES: [{id, piece, location [north, east, up] in cm, yaw, pitch, scale}].
The request is one entry of `front.arches`, metres of the world; no word of a rock or of a place is here:
	cause		sea, river, cave, alcove: with none there is no arch
	rock		its sheet (rocks.json)
	line		[[east, north, half as wide, top]]: the arch's back, from inside the wall; top is said for who draws it by another tool: the body's own top is the wall's bed going on
	anchor_m	where along the line the wall ends and the arch's own rock begins
	mass_m		where the far mass begins; or `to`: true when the line ends inside another wall
	waves_deg	where the water comes from, degrees from east to north
	hollow		{at_m along the line, half_m: [towards the wall, away from it], high_m, seed, key, tall, mouths (arch_plan.py), carries_m: how much rock over the roof is one bed, off_deg: how far its joint stands off its set, no more than the ground shows}; the way through follows the joint that crosses the line best, never the square; the roof is the weak bed nearest high_m
	next		{at_m, side (front: where the waves come, back), high_m, deep_m, wide_m}: the joint the next one starts from
	seam_m		how far along the line each wall is left to its storeys: [left of the line, right of it], each a number or [below half its height, above]: the storeys' joints do not stand one over the other; a wish: joined() draws it back under the edge of the last storey that stays (`seam_m` of the answer)
	events		[{at: [east, north], turn_deg: the way the broken plane looks, lean_deg, roll_deg, low_m, high_m, half_m, slope_deg}]: what fell from it, one great plane each, its roof a bed
What it does:
	1 read		each anchor on the drawn ground: head and its slope, edges, widths, lean and ledges, the void on both sides, the beds and joints that cross it, the storeys laid there (anchor())
	2 refuse	with its reason (refused()): an arch is born of its ground
	3 beds		THE STANDING WALL RULES (runs()): at each seam the beds are those of the storeys laid there, their rock's ladder hung from their heads, and from one seam to the other each runs in one even slope; a bed only one side has dies out on
				the way. Never courses of blocks (equal blocks with every joint drawn are a built wall): between two weak beds the rock is one storey, its outline the GROUND'S OWN contour in the wall and the line's past
				it, told in great faces that meet on the joints, each one leaning plane as the storeys lean; a joint of the lattice goes through the storeys or breaks at a weak bed, as theirs do
	4 taken		the opening along its joint in a few great steps under the weak bed that roofs it, one bed hanging, the bed over it broken where the waves strike; blocks gone by groups along a joint, few, beside calm rock; the few joints that gape; the
				next opening's; the great scars: convex solids
	5 made one	Blender's exact union less what was taken: one closed skin (in_blender())
	6 give way	the laid storeys this body replaces, its two seams, the cells of the height map that must go down
What fell lies against both legs (`foot`, feet()): where, how far it goes, looking which way; hew.py cuts it as the rock's own heap, a part of the config with `foot`: 0 (the greater) or 1.
It writes <out>/<id>.json (all of the above; for the fine cut `mass_beds`: each bed's ring at its foot and at its head, corner to corner, its sides the planes one sees; `taken_solids`: the corners of each convex solid taken), <id>.npz (the skin, its heap, `down`: the height
map as it must be under it; metres of the world). hangs() reads what a neck alone holds, in cells of half a metre: it is asked here before any break, and is to be asked again after them. A mass is a draft of a form: no break, no matter, no weight."""
import argparse
import itertools
import json
import math
import os
import random
import subprocess
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places

SEA = 0.0
FAR_HEAP, PACKED = 0.22, 0.62		# the share of what fell that lies against the other leg; rock in a heap, the rest is air
NOTCH = (-0.7, 2.4)		# (where the sea eats a foot: a roof, a hollow, and a floor it covers)
SAME = 0.42		# the share of joints past which the rock goes on in one plane
SEAM_LAP = 8.0		# metres the arch goes on behind the edge of the last storey that stays (a wall that runs aslant of the line ends sooner on its face than its middle says: at 2.5 a strip of 4 m stood open)
NOTCH_M = 1.6		# (how deep, at the most)
CAUSES = ("sea", "river", "cave", "alcove")


def luck(*key):
	"""A number of 0 to 1 that is always the same for these words."""
	return (zlib.crc32(repr(key).encode()) * 2654435761 % 2 ** 32) / 2 ** 32


def turned(deg):
	return np.array((math.cos(math.radians(deg)), math.sin(math.radians(deg))))


# 1 --- what stands there

class Drawn:
	"""One height a spot, metres, one cell a metre. corner: east and north of the first cell."""
	def __init__(self, heights, corner):
		self.h, self.corner = np.asarray(heights, float), np.array(corner, float)

	def at(self, q):
		from scipy.ndimage import map_coordinates
		q = np.atleast_2d(q) - self.corner
		return map_coordinates(self.h, (q[:, 1], q[:, 0]), order=1, mode="nearest")


class Line:
	"""The arch's back: metres along it, metres off it."""
	def __init__(self, line):
		self.p = np.array(line, float)
		d = np.diff(self.p[:, :2], axis=0)
		self.long = np.r_[0, np.cumsum(np.hypot(*d.T))]
		self.way = d / np.hypot(*d.T)[:, None]

	def spot(self, s):
		return np.array([np.interp(s, self.long, self.p[:, k]) for k in range(3)])

	def ahead(self, s):
		return self.way[min(max(int(np.searchsorted(self.long, s)) - 1, 0), len(self.way) - 1)]

	def off(self, q):
		"""(metres along, metres to its left, metres inside its edge: under 0 outside)"""
		q = np.atleast_2d(q)
		best, along, left, inside = np.full(len(q), 1e9), np.zeros(len(q)), np.zeros(len(q)), np.full(len(q), -1e9)
		for k, w in enumerate(self.way):
			a, long = self.p[k], self.long[k + 1] - self.long[k]
			r = q - a[:2]
			t = r @ w
			first, last = k == 0, k == len(self.way) - 1
			u = np.clip(t, 0, long)
			side = r @ np.array((-w[1], w[0]))
			far = np.hypot(t - u, side)
			on = far < best - 1e-9
			half = a[2] + (self.p[k + 1][2] - a[2]) * u / long
			got = half - far
			if last:		# (it ends square: a far mass is no round tower)
				got = np.where(t > long, np.minimum(half - np.abs(side), long - t), got)
			if first:
				got = np.where(t < 0, np.minimum(half - np.abs(side), t), got)
			best[on], along[on], left[on], inside[on] = far[on], (self.long[k] + (t if first or last else u))[on], side[on], got[on]
		return along, left, inside


def beds_at(front, q):
	"""The front's weak beds over this spot, and the plane they lie in: metres a metre [east, north]."""
	b = front["bedding"]
	a = math.radians(b["turn"])
	slope = b["dip"] * np.array((math.sin(a), math.cos(a)))
	return [z + float(slope @ (np.array(q[:2]) - b["at"])) for z in b["levels"]], slope


def anchor(ground, front, at, way, storeys=(), sea=SEA, back=34.0):
	"""The wall where the arch leaves it, `way` pointing out of the wall: what it is, never what one would like."""
	at, way = np.array(at[:2], float), np.array(way, float) / np.hypot(*way)
	left = np.array((-way[1], way[0]))
	s = np.arange(-back, 61.0, 2.0)
	c = np.arange(-70.0, 70.5, 1.0)
	H = ground.at((at + s[:, None, None] * way + c[None, :, None] * left).reshape(-1, 2)).reshape(len(s), len(c))
	inside = H[s <= -8][:, np.abs(c) < 9]
	head = float(np.median(ground.at(np.array([at - k * way + m * left for k in np.arange(0, 9) for m in np.arange(-4, 5)]))))		# (where the arch leaves it: a table sinks and swells behind)
	S, C = np.meshgrid(s[s <= -8], c[np.abs(c) < 9], indexing="ij")
	fit = np.linalg.lstsq(np.c_[S.ravel(), C.ravel(), np.ones(S.size)], inside.ravel(), rcond=None)[0]
	out, middle = [], 0.0
	for i, one in enumerate(s):
		on = H[i] > head - 6
		near = np.flatnonzero(on)
		if not len(near) or np.abs(c[near] - middle).min() > 8:
			out.append({"in_m": float(-one), "wide_m": 0.0})
			continue
		k = lo = hi = near[np.argmin(np.abs(c[near] - middle))]
		while lo > 0 and on[lo - 1]:
			lo -= 1
		while hi < len(c) - 1 and on[hi + 1]:
			hi += 1
		middle = (c[lo] + c[hi]) / 2 if hi - lo < 100 else middle
		said = {"in_m": float(-one), "wide_m": float(hi - lo), "edge_m": [float(c[hi]), float(c[lo])], "foot_m": [], "ledge": []}
		for k, step in ((hi, 1), (lo, -1)):		# (left, then right: down to the water or to where the ground stops going down)
			j = k
			while 0 < j < len(c) - 1 and H[i][j] > sea + 1.5 and abs(j - k) < 30:
				j += step
			said["foot_m"].append(float(abs(j - k)))
			half = np.flatnonzero(H[i][min(j, k):max(j, k) + 1] > head * 0.5)
			said["ledge"].append(float(len(half)))
		out.append(said)
	wide = {o["in_m"]: o["wide_m"] for o in out}
	ends = [o["in_m"] for o in out if o["wide_m"] >= 10]
	near = [o for o in out if o["in_m"] >= 0 and o["wide_m"]]
	spread = [float(np.median([o["foot_m"][k] for o in near])) for k in (0, 1)] if near else [0.0, 0.0]
	sides = [bool((H[i][c > 0 if k == 0 else c < 0] < sea).any()) for k in (0, 1) for i in [int(np.argmin(np.abs(s)))]]
	joints, turns = [front["joints"]["turn"] % 180, (front["joints"]["turn"] + 90) % 180], []
	for k in (0, 1):		# (the way each wall runs, and the joint it follows)
		q = np.array([(-o["in_m"], o["edge_m"][k]) for o in near if o["wide_m"] < 90])
		if len(q) > 3:
			run = np.linalg.svd(q - q.mean(0))[2][0]
			run = run[0] * way + run[1] * left
			deg = math.degrees(math.atan2(run[1], run[0])) % 180
			turns.append({"runs_deg": round(deg), "off_joint_deg": round(min(abs((deg - j + 90) % 180 - 90) for j in joints))})
	from scipy.ndimage import gaussian_filter
	gn, ge = np.gradient(gaussian_filter(ground.h, 1.0))
	i, j = (np.round(at[::-1] - ground.corner[::-1])).astype(int)
	near = (slice(max(i - 100, 1), i + 100), slice(max(j - 60, 1), j + 170))
	steep = (np.hypot(gn, ge)[near] > 1.5) & (ground.h[near] > sea + 8)
	run_, scatter = (np.degrees(np.arctan2(gn[near], ge[near])) + 90)[steep] % 180, []
	for one in joints:		# (how far the faces of this place stand off each set of joints)
		d = (run_ - one + 90) % 180 - 90
		d = d[np.abs(d) < 30]
		scatter.append(np.percentile(d, (10, 50, 90)).round(1).tolist() if len(d) > 60 else [-5.0, 0.0, 5.0])
	levels, slope = beds_at(front, at)
	beside = []
	for p in storeys:
		d = np.array(p["at"][:2]) - at
		if np.hypot(*d) < back + 6 and p.get("high_m", 0) > 20:
			beside.append({"id": p["id"], "foot_m": round(p["at"][2], 1), "head_m": round(p["at"][2] + p["high_m"], 1), "looks_deg": round(p["looks_deg"]), "lean_deg": p["lean_deg"]})
	return {"at": at.tolist(), "way": way.tolist(), "head_m": round(head, 2), "head_slope": [round(float(v), 4) for v in fit[:2]], "stops_m": -min(ends) if ends else None, "wide_m": {str(int(k)): v for k, v in wide.items() if -20 <= k <= 30},
		"spread_m": [round(v, 1) for v in spread], "lean_deg": [round(math.degrees(math.atan2(v, head - sea)), 1) for v in spread], "void": sides, "beds_m": [round(z, 1) for z in levels], "bed_slope": slope.round(4).tolist(),
		"joints_deg": joints, "scatter_deg": scatter, "walls": turns, "storeys": beside}


# 2 --- when there is none

def through(line, hollow, joints):
	"""The way through: the joint that crosses the line best. (its direction, degrees off the square)"""
	w = line.ahead(hollow["at_m"])
	square = np.array((-w[1], w[0]))
	best = turned(max(joints, key=lambda j: abs(turned(j) @ square)) + hollow.get("off_deg", 0.0))
	return best * np.sign(best @ square), math.degrees(math.acos(min(1.0, abs(best @ square))))


def refused(ground, front, a, anchors, sea=SEA):
	"""Why no arch stands here: [] when one may."""
	why, line, hollow = [], Line(a["line"]), a["hollow"]
	if a.get("cause") not in CAUSES:
		return ["no cause: what went through this wall? one of %s" % ", ".join(CAUSES)]
	one = anchors[0]
	if one["head_m"] < sea + 5 or one["stops_m"] is None or max(one["wide_m"].values()) < 10:
		why.append("no wall stands where it leaves: nothing 10 m wide at the anchor's head")
	b = one["bed_slope"]
	if a.get("to"):
		two = anchors[1]
		fall = float(np.array(b) @ (np.array(two["at"]) - one["at"]))
		apart = two["head_m"] - one["head_m"] - fall
		if abs(apart) > 1.5:
			why.append("its two heads differ by %.1f m more than the dip of the beds: it would lean on one of them" % abs(apart))
	elif "mass_m" not in a:
		why.append("one anchor and no far mass: a leg, or a cut end")
	else:
		k = line.long >= a["mass_m"] - 0.5
		long, wide = line.long[-1] - a["mass_m"], 2 * float(np.median(line.p[k, 2]))
		neck = 2 * line.spot(hollow["at_m"])[2]
		if min(long, wide) < 0.3 * one["head_m"] or long < 0.8 * wide and long < 1.5 * neck:
			why.append("the far end is a leg, %.0f by %.0f m under %.0f m of height: a mass is at least 0.3 of its height each way" % (long, wide, one["head_m"]))
		if wide < 1.4 * neck:
			why.append("the far end is the blade's own cut end (%.0f m wide for a blade of %.0f)" % (wide, neck))
		reach = [n for n in np.arange(4, 40, 2.0) if (ground.at([line.p[-1, :2] + n * line.way[-1]]) < sea).all()]
		if not reach:
			why.append("the far mass does not fall to the sea")
	way, skew = through(line, hollow, one["joints_deg"])
	if a["cause"] in ("sea", "river"):
		mid, half = line.spot(hollow["at_m"]), line.spot(hollow["at_m"])[2]
		for side, word in ((1, "one side"), (-1, "the other side")):
			q = np.array([mid[:2] + side * way * (half + m) for m in np.arange(4, 34, 2.0)])
			if (ground.at(q) < sea).mean() < 0.4:
				why.append("the water does not reach the opening on %s" % word)
	ahead = line.ahead(hollow["at_m"])
	low, _, high = one["scatter_deg"][min((0, 1), key=lambda k: abs(turned(one["joints_deg"][k]) @ ahead))]
	if "off_deg" in hollow and not low - 0.5 <= hollow["off_deg"] <= high + 0.5:
		why.append("no such joint: the faces of this place stand %.0f to %.0f degrees off their set, not %.0f" % (low, high, hollow["off_deg"]))
	if skew > 40:
		why.append("no joint crosses the line within 40 degrees of the square (%.0f)" % skew)
	return why


# 3 --- the rock

def shell(q):
	from scipy.spatial import ConvexHull, QhullError
	if len(q) < 4:
		return None
	q = np.unique(np.round(q, 4), axis=0)
	try:
		h = ConvexHull(q)
	except (QhullError, ValueError):
		return None
	if h.volume < 0.02:
		return None
	f = h.simplices.copy()
	p = q[f]
	back = (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * h.equations[:, :3]).sum(1) < 0
	f[back] = f[back][:, ::-1]
	used, f = np.unique(f, return_inverse=True)
	return q[used], f.reshape(-1, 3)


def clipped(ring):
	"""The triangles of a simple ring, counter-clockwise (ears)."""
	left, out = list(range(len(ring))), []
	side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
	while len(left) > 3:
		best = None
		for k in range(len(left)):
			i, j, l = left[k - 1], left[k], left[(k + 1) % len(left)]
			a, b, c = ring[i], ring[j], ring[l]
			if side(a, b, c) <= 1e-9 or any(side(a, b, ring[q]) >= 0 and side(b, c, ring[q]) >= 0 and side(c, a, ring[q]) >= 0 for q in left if q not in (i, j, l)):
				continue
			long = np.hypot(*(c - a))
			if best is None or long < best[0]:
				best = (long, k, (i, j, l))
		if best is None:
			break
		out.append(best[2])
		left.pop(best[1])
	return out + [(left[0], left[k], left[k + 1]) for k in range(1, len(left) - 1)]


def met(p, d, q, e):
	"""Where two lines cross, or None when they hardly do."""
	c = d[0] * e[1] - d[1] * e[0]
	return None if abs(c) < 0.17 else p + d * ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / c


class Bed:
	"""One bed of the mass: its ring at its foot and at its head, corner to corner."""
	def __init__(self, low, high, z0, z1, level, back):
		self.low, self.high, self.z, self.level, self.back = low, high, (z0, z1), level, back

	def skin(self):
		n = len(self.low)
		at = np.r_[[np.r_[q, self.level(self.z[0], q)] for q in self.low], [np.r_[q, self.level(self.z[1], q)] for q in self.high]]
		tri = [(a, (a + 1) % n, n + (a + 1) % n) for a in range(n)] + [(a, n + (a + 1) % n, n + a) for a in range(n)]
		return at, np.array(tri + [(n + a, n + b, n + c) for a, b, c in clipped(self.high)] + [(c, b, a) for a, b, c in clipped(self.low)])


def runs(a, front, read, storeys, family):
	"""THE STANDING WALL RULES. What the storeys kept at the two seams say of the beds, and how the arch's run from one to the other: {spots of the two seams, rows: [height at the first, at the second, how far out there, and there], great: the weak beds,
	lean_deg, tier_out_m, wide_m}. The weak beds are matched so that they tilt least, never one with two."""
	line, seam = Line(a["line"]), a.get("seam_m", [0.0, 0.0])
	high = {p["name"]: p.get("high_m") for p in family["pieces"]}
	half, sides = read["head_m"] / 2, []
	for side, start in zip((1, -1), seam):
		start = [start, start] if isinstance(start, (int, float)) else start
		mine = []
		for p in storeys:
			if (high.get(p["piece"]) or 0) < 20:		# (a storey, never a block)
				continue
			along, left, _ = (float(k[0]) for k in line.off(np.array(p["at"][:2])))
			up = p["at"][2] + p["high_m"] / 2 > half
			if left * side > 0 and along <= start[int(up)] and abs(left) < 75:
				mine.append((up, along, p))
		ends = []
		for up in (False, True):
			got = max((q for q in mine if q[0] == up), key=lambda q: q[1], default=None)
			if got:
				tall = got[2].get("tall", 1.0)		# (laid taller or lower than it was cut: its beds are so many times farther apart)
				ends.append({"piece": got[2]["piece"], "id": got[2]["id"], "at": got[2]["at"], "head": got[2]["at"][2] - got[2].get("low_m", 0.0) + tall * high[got[2]["piece"]], **({"tall": tall} if tall != 1.0 else {})})
		sides.append(ends)
	if not all(len(q) == 2 for q in sides):
		return None
	def ladder(ends):
		lower, upper = ends
		rows = [(e["head"] - e.get("tall", 1.0) * q[1], e["head"] - e.get("tall", 1.0) * q[0], q[2]) for e in ends for q in family["ladder"]]
		cut_ = lower["head"] - 0.4
		return sorted([(max(lo, NOTCH[0]), min(hi, cut_), o) for lo, hi, o in rows[:len(family["ladder"])] if min(hi, cut_) - max(lo, NOTCH[0]) > 0.15] + [(max(lo, cut_), min(hi, upper["head"]), o) for lo, hi, o in rows[len(family["ladder"]):] if min(hi, upper["head"]) - max(lo, cut_) > 0.15])
	L = [ladder(q) for q in sides]
	weak = [[q for q in l if q[2] <= -0.4 and q[0] > NOTCH[1] + 5] for l in L]
	best = None		# (the pairing that tilts least, most beds paired)
	def pair(i, j, got):
		nonlocal best
		cost = sum(abs(weak[0][m][0] - weak[1][n][0]) for m, n in got) - 6.0 * len(got)
		if best is None or cost < best[0]:
			best = (cost, list(got))
		for m in range(i, len(weak[0])):
			for n in range(j, len(weak[1])):
				if abs(weak[0][m][0] - weak[1][n][0]) < 5.5:
					pair(m + 1, n + 1, got + [(m, n)])
	pair(0, 0, [])
	ties = [(NOTCH[0], NOTCH[0])] + [(weak[0][m][e], weak[1][n][e]) for m, n in best[1] for e in (0, 1)]
	spots = []
	for ends, side, start in zip(sides, (1, -1), seam):
		q = np.mean([e["at"][:2] for e in ends], axis=0)
		p = line.spot(np.mean(start) + 4)[:2]
		d = q - p
		spots.append(p + d * max(0.0, 1 - 14.0 / np.hypot(*d)))		# (its near side: half a storey before its middle)
	d = spots[1] - spots[0]
	head = [read["head_m"] + float(np.array(read["slope"]) @ (q - read["at"])) if "slope" in read else read["head_m"] for q in spots]
	ties.append(tuple(head))
	ties = np.array(ties)
	to, back = (lambda z: float(np.interp(z, ties[:, 0], ties[:, 1]))), (lambda z: float(np.interp(z, ties[:, 1], ties[:, 0])))
	marks = sorted({round(v, 3) for q in L[0] for v in q[:2]} | {round(back(v), 3) for q in L[1] for v in q[:2]} | {float(ties[0, 0]), round(float(ties[-1, 0]), 3)})
	keep = [marks[0]]
	exact = {round(float(v), 3) for v in ties[:, 0]}
	for v in marks[1:]:		# (two lines closer than a hand are one)
		if v - keep[-1] < 0.22:
			if v in exact:
				keep[-1] = v
			continue
		keep.append(v)
	out_at = lambda l, z: next((o for lo, hi, o in l if lo <= z < hi), 0.0)
	rows = [(lo, hi, to(lo), to(hi), out_at(L[0], (lo + hi) / 2), out_at(L[1], to((lo + hi) / 2))) for lo, hi in zip(keep, keep[1:])]
	gap = []
	for l, w, lines in ((L[0], weak[0], [q[0] for q in rows]), (L[1], weak[1], [q[2] for q in rows])):
		gap.append([[round(q[0], 2), round(min(abs(q[0] - v) for v in lines), 2)] for q in w])
	m = family["masses"]
	return {"spots": [q.tolist() for q in spots], "beside": sides, "rows": rows, "great": [[weak[0][i][0], weak[1][j][0]] for i, j in best[1]], "ties": ties.tolist(), "gap_m": gap, "lean_deg": m["lean_deg"], "tier_out_m": m["tier_out_m"], "breaks": m["breaks"]}


class Body:
	def __init__(self, ground, front, a, rock, plan, read, run):
		self.g, self.a, self.rock, self.plan = ground, a, rock, plan
		self.line, self.h, self.seed = Line(a["line"]), a["hollow"], a["hollow"].get("seed", 1)
		self.rng = random.Random(self.seed * 101 + 5)
		self.read = read
		mid = self.line.spot(self.h["at_m"])
		self.o = mid[:2]
		self.roof = plan["ask"]["rise"]
		out, self.skew = through(self.line, self.h, read["joints_deg"])
		w = turned(a.get("waves_deg", 180))
		self.out = out if out @ w > 0 else -out		# (the mouth the waves come to)
		self.x = np.array((-self.out[1], self.out[0]))
		self.x = self.x * np.sign(self.x @ -self.line.ahead(self.h["at_m"]))		# (x: towards the wall it leaves; y: from the waves' mouth to the other)
		self.slope = beds_at(front, mid)[1]
		self.run = run
		self.across = lay_of(run, mid[:2])
		self.levels = [self.across[1](q[0]) for q in run["great"]]
		self.top = read["head_m"] + float(self.slope @ (self.o - read["at"]))
		self.spread = float(np.clip(np.median(read["spread_m"]), 3.5, 6.0))
		self.foot = min(SEA - 9.0, float(ground.at([mid[:2] + d * self.out * k for k in (12, 18, 24) for d in (1, -1)]).min()) - 1.5)
		self.ties = np.array([[self.across[1](q[0]), q[1] - q[0]] for q in run["ties"]])		# (its height here, how far it climbs from one seam to the other)
		self.lean = math.tan(math.radians(run["lean_deg"]))
		self.lattice = {}

	def local(self, q):
		r = np.atleast_2d(q)[:, :2] - self.o
		return np.c_[r @ self.x, -(r @ self.out)]

	def world(self, x, y):
		return self.o + x * self.x - y * self.out

	def level(self, z, q):
		"""A bed's height over a spot, z its height at the opening: between the two seams each runs in one even slope."""
		return z + float(np.interp(z, self.ties[:, 0], self.ties[:, 1])) * (self.across[0](q) - self.across[2])

	def outside(self, z):
		"""How far a wall stands out of its head at this height: as the storeys beside it lean, a ledge at each weak bed, and the foot the water widened."""
		if NOTCH[0] <= z < NOTCH[1]:
			return self.outside(NOTCH[1] + 0.1) - NOTCH_M		# (the notch)
		return self.lean * (self.top - z) + 0.5 * self.run["tier_out_m"] * sum(z < q for q in self.levels) + (1.5 if z < NOTCH[0] else 0)

	def seam(self, z):
		"""How far along the line its rock begins at this height, on the left and on the right."""
		return [q if isinstance(q, (int, float)) else q[int(z > self.read["head_m"] / 2)] for q in self.a.get("seam_m", [0.0, 0.0])]

	def region(self, z):
		"""Metres inside the rock at this height, on the plan's grid: the ground's own contour in the wall, the line's past it."""
		from scipy import ndimage as nd
		if not hasattr(self, "E"):
			lo, hi = self.line.p[:, :2].min(0) - 72, self.line.p[:, :2].max(0) + 72
			self.e, self.n = np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])
			self.E, self.N = np.meshgrid(self.e, self.n, indexing="ij")
			q = np.c_[self.E.ravel(), self.N.ravel()]
			self.H = self.g.at(q).reshape(self.E.shape)
			self.along, self.left, self.inside = (k.reshape(self.E.shape) for k in self.line.off(q))
			head = self.H > self.read["head_m"] - 7
			mine = nd.label(head)[0]
			at = np.round(self.line.spot(max(self.a["anchor_m"] - 12, 2))[:2] - (self.e[0], self.n[0])).astype(int)
			self.table = mine == mine[tuple(at)]
			self.from_table = nd.distance_transform_edt(~self.table)
			self.edge = nd.distance_transform_edt(self.table) - self.from_table
			self.slim = 1 - 0.35 * np.clip(1 - np.abs(self.along - self.h["at_m"]) / (sum(self.h["half_m"]) * 0.75), 0, 1)		# (the water passes there on three sides: its feet are worn too)
			self.wall = self.along < self.a["anchor_m"] + 2
		seam = self.seam(z)
		past = self.along - np.where(self.left > 0, *seam) + 3.0		# (it goes on behind the last storeys)
		mine = self.wall & (past > 0)
		land = nd.binary_opening((self.H > max(z, NOTCH[1] + 1.5)) & mine & (self.from_table < 16), iterations=5) | (self.table & mine)
		d = np.where(land, nd.distance_transform_edt(land), 0.5 - nd.distance_transform_edt(~land)) + 2.2 + (0.25 * self.outside(z)) - 1.8 * np.clip((8.5 - past) / 3.0, 0, 1)		# (THE SEAM FALLS IN A CLEFT: there the rock stands back behind both, in the shade)
		mine = self.inside + self.outside(z) * self.slim
		return np.maximum(np.where(self.along < self.a["anchor_m"] + 8, d, -99), np.where(self.along > self.a["anchor_m"] - 10, mine, -99))

	def joint_of(self, w):
		"""The set of joints a face steps along, its lattice: [where a joint falls, how far the mass after it stands out, how it breaks]."""
		deg = max(self.read["joints_deg"], key=lambda j: abs(turned(j) @ w))
		j = turned(deg)
		m = np.array((-j[1], j[0]))
		if deg not in self.lattice:
			o0, rng = self.o @ m, random.Random(self.seed * 7 + int(deg))
			seams = [np.array(q) @ m for q in self.run["spots"]]
			at, before, rows = o0 - 130, 0.0, []
			while at < o0 + 130:
				near = min(abs(at - q) for q in seams) < 34
				at += rng.uniform(4.5, 9.5) if near else rng.uniform(9, 23)		# (by the seams the masses are the storeys' own)
				if rng.random() > SAME:		# (a joint one sees by its line alone: out and back at every joint is a row of pilasters)
					before = rng.uniform(0.35, 1.5) * (-1 if before > 0 else 1) * (0.55 if rng.random() < 0.4 else 1.0)
				else:
					before += rng.uniform(-0.14, 0.14)
				rows.append((at, before, rng.random()))
			self.lattice[deg] = rows
		return j, m, self.lattice[deg]

	def outline(self, z, number):
		"""The storey's plan: great faces that meet on the joints: corners, counter-clockwise."""
		import contourpy
		from scipy import ndimage as nd
		R = nd.gaussian_filter(np.clip(self.region(z), -12, 12), 1.3)
		lines = contourpy.contour_generator(self.n, self.e, R).lines(0.0)
		one = max((q for q in lines if len(q) > 20 and np.hypot(*(q[0] - q[-1])) < 2), key=lambda q: abs(np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1])))[:-1, ::-1]
		if np.sum(one[:, 0] * np.roll(one[:, 1], -1) - np.roll(one[:, 0], -1) * one[:, 1]) < 0:
			one = one[::-1]
		def simple(q, most):
			keep, todo = [0, len(q) - 1], [(0, len(q) - 1)]
			while todo:
				a, b = todo.pop()
				if b - a < 2:
					continue
				d = (q[b] - q[a]) / max(np.hypot(*(q[b] - q[a])), 1e-6)
				off = np.abs((q[a + 1:b, 0] - q[a, 0]) * d[1] - (q[a + 1:b, 1] - q[a, 1]) * d[0])
				k = int(off.argmax())
				if off[k] > most:
					keep.append(a + 1 + k)
					todo += [(a, a + 1 + k), (a + 1 + k, b)]
			return q[sorted(keep)]
		far = int(np.hypot(*(one - one[0]).T).argmax())
		q = np.concatenate((simple(one[:far + 1], 1.5)[:-1], simple(np.r_[one[far:], one[:1]], 1.5)[:-1]))
		while len(q) > 6:		# (a face shorter than a mass is no face)
			d = np.hypot(*(np.roll(q, -1, 0) - q).T)
			k = int(d.argmin())
			if d[k] > 4.5:
				break
			q[k] = (q[k] + q[(k + 1) % len(q)]) / 2
			q = np.delete(q, (k + 1) % len(q), 0)
		parts, share = [], 0.6 if z > self.levels[-1] else 1.0		# (its back is walked on: it stays whole)
		for k in range(len(q)):
			a, b = q[k], q[(k + 1) % len(q)]
			long = np.hypot(*(b - a))
			d = (b - a) / long
			w = np.array((d[1], -d[0]))
			j, m, rows = self.joint_of(w)
			j = j * np.sign(j @ w)
			if abs(d @ m) < 0.5:
				parts.append([(a, b)])
				continue
			told = lambda c: next((v * share * (1 if u > self.run["breaks"] else 0.35 + 1.3 * luck(self.seed, "breaks", number, round(x))) for x, v, u in reversed(rows) if x <= c), 0.0)
			if min(np.hypot(*((a + b) / 2 - v)) for v in self.run["spots"]) < 26:		# (by a seam every joint is a step one sees, and the same from storey to storey: a storey's masses go through its beds)
				told = lambda c: next((v * share for x, v, _ in reversed(rows) if x <= c), 0.0)
			cuts = sorted(t for t in ((x - a @ m) / (d @ m) for x, _, _ in rows) if 4.0 < t < long - 4.0)
			got = []
			for t0, t1 in zip([0.0, *cuts], [*cuts, long]):
				o = j * told((a + d * (t0 + t1) / 2) @ m)
				got.append((a + d * t0 + o, a + d * t1 + o))
			parts.append(got)
		out = []
		for k, mine in enumerate(parts):
			(p0, p1), (q0, q1) = parts[k - 1][-1], mine[0]
			x = met(p0, (p1 - p0) / np.hypot(*(p1 - p0)), q0, (q1 - q0) / np.hypot(*(q1 - q0)))
			out += [x] if x is not None and np.hypot(*(x - q0)) < 4 else [p1, q0]
			for (_, u), (v, _) in zip(mine, mine[1:]):
				out += [u, v]
		out = np.array(out)
		return out[np.hypot(*(out - np.roll(out, 1, 0)).T) > 0.12]

	def beds(self):
		"""Every bed of the mass: each storey's faces are leaning planes, whole from its foot to its head; in them the beds stand out or back as far as the ladder says at each seam."""
		z_ = self.across[1]
		rows = [(z_(q[0]), z_(q[1]), q[4], q[5]) for q in self.run["rows"]]
		great = [self.foot, *NOTCH, *self.levels, self.top]
		out, self.faces = [], []
		for number, (a, b) in enumerate(zip(great, great[1:])):
			ring = self.outline((a + b) / 2, number)
			n = len(ring)
			d = np.roll(ring, -1, 0) - ring
			long = np.hypot(*d.T)
			d = d / long[:, None]
			w = np.c_[d[:, 1], -d[:, 0]]
			def pushed(move):
				"""the ring, each of its faces that far out"""
				p, got = ring + w * move[:, None], []
				for k in range(n):
					plain = ring[k] + (w[k - 1] * move[k - 1] + w[k] * move[k]) / 2
					x = met(p[k - 1], d[k - 1], p[k], d[k])
					got.append(plain if x is None or np.hypot(*(x - plain)) > 3 else x)
				return np.array(got)
			if (a, b) == NOTCH:		# (the sea eats the arch's own foot, here deep and there hardly; the wall beside it has no notch, so by a seam there is none)
				far = np.min([np.hypot(*((ring + np.roll(ring, -1, 0)) / 2 - v).T) for v in self.run["spots"]], 0)
				ring = pushed(NOTCH_M * (1 - np.clip((far - 9) / 24, 0, 1) * np.array([min(max(1.9 * luck(self.seed, "notch", k) - 0.75, 0.0), 1.0) for k in range(n)])))
				long = np.hypot(*(np.roll(ring, -1, 0) - ring).T)
			lean = np.array([self.lean * (0.55 + 0.9 * luck(self.seed, "lean", k)) for k in range(n)]) if b - a > 5 else np.zeros(n)
			middle = (ring + np.roll(ring, -1, 0)) / 2
			t = np.clip([self.across[0](q) for q in middle], 0, 1)
			away = np.min([np.hypot(*(middle - v).T) for v in self.run["spots"]], 0)
			shows = np.interp(away, (34, 70), self.a.get("ledges", (0.55, 0.55)))
			def at(z, stands):
				move = lean * ((a + b) / 2 - z) + stands
				return pushed(move)
			mine = [(max(lo, a), min(hi, b), n0, s0) for lo, hi, n0, s0 in rows if min(hi, b) - max(lo, a) > 0.02] if a >= NOTCH[1] - 0.01 else [(a, b, 0.0, 0.0)]
			if b - mine[-1][1] > 0.02:
				mine.append((mine[-1][1], b, 0.0, 0.0))
			for lo, hi, n0, s0 in mine:
				lap = 0.04 if lo > self.foot else 0
				stands = shows * (n0 * (1 - t) + s0 * t)		# (a laid storey shows a third of its ladder: its breaks and its scars take the rest; measured at the two seams, 0.23 and 0.25 m a ledge)
				out.append(Bed(at(lo - lap, stands), at(hi, stands), lo - lap, hi, self.crest if hi >= self.top - 0.02 else self.level, [n0, s0]))
			self.faces.append({"z": [a, b], "ring": ring, "out": w, "long": long, "lines": [q[0] for q in mine] + [b], "lean": lean})
		return out

	def crest(self, z, q):
		"""The head of the last bed: the wall's own bed; inside the wall it goes under the turf there is."""
		if z < self.top - 0.02:
			return self.level(z, q)
		top = self.top + float(self.slope @ (np.asarray(q)[:2] - self.o))
		t = min(max((float(self.line.off(np.asarray(q)[:2])[0][0]) - self.a["anchor_m"] + 2) / 14, 0), 1)
		return top * t + min(top, max(float(self.g.at(np.asarray(q)[:2])[0]) - 0.35 - 1.6 * min(max((self.deep_in(q) - 5) / 3, 0), 1), z - 6)) * (1 - t)

	def deep_in(self, q):
		i, j = (int(np.clip(round(q[k] - v[0]), 0, len(v) - 1)) for k, v in enumerate((self.e, self.n)))
		return float(self.edge[i, j])

	# 4 --- what was taken

	def gone(self):
		"""Blocks that went by groups along a joint, few; and the joint that gapes, one in five or six; never about the opening's crown, whose rock is counted."""
		out = []
		def box(at, w, d, wide, deep, low, high, narrow, slid=(1.0, 1.0)):
			"""slid: how deep and how wide it is at its foot, in parts of its head: a slab that slid leaves a scar under a bed, never a hole with a floor and two posts"""
			q = []
			for z, u, v in ((low, *slid), (high, 1.0, 1.0)):
				for s in (-1, 1):
					for y, m in ((3.0, 1.25 * v), (-deep * u, narrow * v * (1.0 if s < 0 else 0.72))):
						p = np.r_[at + d * s * wide / 2 * m + w * y, 0]
						p[2] = self.level(z, p)
						q.append(p)
			got = shell(np.array(q))
			if got:
				out.append(got)
		for number, f in enumerate(self.faces):
			(a, b), lines, n = f["z"], f["lines"], len(f["ring"])
			if b - a < 5:
				continue
			for k in range(n):
				if f["long"][k] < 7:
					continue
				for share in (0, 1):
					at = f["ring"][(k + share) % n]
					s = float(self.line.off(at)[0][0])
					w = f["out"][k]
					d, one = np.array((-w[1], w[0])) * (1 - 2 * share), (number, k, share)
					near = abs(s - self.h["at_m"]) < sum(self.h["half_m"]) * 0.75
					if s < 8 or near:		# (its jambs and its crown stay whole: a joint cut beside them leaves fins that all come down)
						continue
					if luck(self.seed, "gone", *one) < 0.22:
						wide, deep = 3.5 + 8 * luck(self.seed, "wide", *one), 1.2 + 2.2 * luck(self.seed, "deep", *one)
						i = int(luck(self.seed, "bed", *one) * (len(lines) - 1))
						j = min(i + 1, len(lines) - 1)
						while j < len(lines) - 1 and lines[j] - lines[i] < 3 + 6 * luck(self.seed, "beds", *one):
							j += 1
						box(at + d * wide * 0.3, w, d, wide, deep, lines[i], lines[j], 0.8, (0.08, 0.4 + 0.5 * luck(self.seed, "foot", *one)))
						if j < len(lines) - 1:		# (the next one up went half as far)
							box(at + d * wide * 0.12, w, d, wide * 0.55, deep * 0.5, lines[i] + 0.1, lines[j + 1], 0.7, (0.6, 0.9))
					elif luck(self.seed, "gape", *one) < (0.6 if min(np.hypot(*(at - v)) for v in self.run["spots"]) < 34 else 0.17):
						j = self.joint_of(w)[0]
						j = j * np.sign(j @ w)
						box(at + d * 0.4, j, np.array((-j[1], j[0])), 0.5 + 0.6 * luck(self.seed, "open", *one), 2.5 + 3 * luck(self.seed, "in", *one), a + (b - a) * 0.5 * luck(self.seed, "from", *one), b, 0.25)
		return out

	def opening(self):
		"""The opening bed by bed along its joint, a pocket where a block of the roof went with the bed below."""
		P, deep = self.plan, self.plan["ask"]["deep"]
		def ends(z, y):		# (how far it opens at this height, this deep in the wall)
			t = min(max(y / deep, 0.0), 1.0) * 2
			k = min(int(t), 1)
			got = []
			for s in P["sections"][k:k + 2]:
				hits = []
				for (x0, z0), (x1, z1) in zip(s["outline"], s["outline"][1:]):
					if min(z0, z1) <= z <= max(z0, z1) and z0 != z1:
						hits.append(x0 + (x1 - x0) * (z - z0) / (z1 - z0))
				got.append((min(hits), max(hits)) if len(hits) > 1 else None)
			if None in got:
				return next((g for g in got if g), None)
			return [got[0][m] * (1 - t + k) + got[1][m] * (t - k) for m in (0, 1)]
		roof = max(z for s in P["sections"] for _, z in s["outline"])
		zs = sorted({0.0, *[b for b in P["ask"]["beds"] if 0.5 < b < roof - 0.2], roof})
		lines = sorted(self.across[1](q[0]) for q in self.run["rows"])
		drop = max([z for z in lines if roof - 5 < z < roof - 1.0] or [roof - 2.0])		# (the bed that broke and hangs: on the far side, in the depth of it)
		up = min([z for z in lines if roof + 2.6 < z < roof + 8] or [roof + 4.0])		# (and where the waves strike, the bed over the roof lost its front, over half the way)
		cut = [-26.0, deep * 0.34, deep * 0.72, deep + 26.0]
		bow = self.h.get("bend_m", 0.0)
		path = lambda y: bow * (1 - (2 * min(max(y / deep, -0.6), 1.6) - 1) ** 2)		# (a joint is no ruled line)
		out = []
		def push(x, y, z):
			"""eight corners: x four of them low then high"""
			q = [np.r_[self.world(x[m][h][s] + path(y[m]), y[m] - deep / 2), 0] for m in (0, 1) for h in (0, 1) for s in (0, 1)]
			for v, h in zip(q, [h for _ in (0, 1) for h in (0, 1) for _ in (0, 1)]):
				v[2] = self.level(z[h], v)
			got = shell(np.array(q))
			if got:
				out.append(got)
		for m, (y0, y1) in enumerate(zip(cut, cut[1:])):
			for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
				low, high = [ends(z0 + 0.03, y) for y in (y0, y1)], [ends(z1 - 0.03, y) for y in (y0, y1)]
				if None in low or None in high:
					continue
				x, bottom, last = [[list(low[q]), list(high[q])] for q in (0, 1)], z0 - 0.02 if k else self.foot - 6, k == len(zs) - 2
				if last and m == 1:
					push(x, (y0 - 0.02, y1 + 0.02), (bottom, drop))
					x = [[[u + 0.45 * (v - u), v] for u, v in q] for q in x]
				push(x, (y0 - 0.02, y1 + 0.02), (bottom, z1 + 0.02))
				if last and m == 0:
					u, v = high[1]
					push([[[u + 0.42 * (v - u), v], [u + 0.5 * (v - u), v - 0.4]]] * 2, (y0, y1 - deep * 0.06), (z1 - 1.0, up))
		return out

	def together(self, lumps):
		"""What fell side by side fell as one block, up to the bed that held: cut one by one they are a heap of cubes in the face."""
		lines, groups = sorted(self.across[1](q[0]) for q in self.run["rows"]), []
		for q in lumps:
			q = np.c_[self.local(q), q[:, 2]]
			near = [g for g in groups if (np.maximum(g.min(0) - q.max(0), q.min(0) - g.max(0)) < (1.5, 1.5, 3.0)).all()]
			groups = [g for g in groups if not any(g is k for k in near)] + [np.concatenate([q, *near])]
		out = []
		for q in groups:
			lo, hi = q.min(0) - 0.15, q.max(0) + 0.15
			up = min([z for z in lines if z > hi[2] + 0.2] or [hi[2]])
			if up - hi[2] < 6 and up < self.top - 2:
				hi[2] = up
			box = []
			for x, y, z in itertools.product((0, 1), (0, 1), (0, 1)):
				k = 0.0 if z else 0.35		# (wider at its foot: it leaned out of the wall)
				v = np.r_[self.world((hi if x else lo)[0] + (k if x else -k), (hi if y else lo)[1] + (k if y else -k)), 0]
				v[2] = self.level(hi[2], v) if z else lo[2] - 0.2
				box.append(v)
			got = shell(np.array(box))
			if got:
				out.append(got)
		return out

	def cleft(self):
		"""The joint the next opening starts from: gaping at the water, a hand wide high up, and the cave the sea works in."""
		n = self.a.get("next")
		if not n:
			return []
		side = -1 if n.get("side", "front") == "front" else 1
		at = self.local([self.line.spot(n["at_m"])[:2]])[0]
		ray = np.arange(0, 60, 0.5)
		def face(z):
			R = self.region(z)
			from scipy.ndimage import map_coordinates
			w = np.array([self.world(at[0], at[1] + side * r) for r in ray])
			v = map_coordinates(R, (w[:, 0] - self.e[0], w[:, 1] - self.n[0]), order=1, mode="nearest")
			return at[1] + side * ray[np.flatnonzero(v > 0).max()] if (v > 0).any() else at[1]
		wide, high, deep = n.get("wide_m", 3.4), n["high_m"], n["deep_m"]
		low_, up_ = face(4.0), face(min(high, self.top - 4))
		out = []
		for z0, z1, w0, w1, d0, d1, x in ((-14, high * 0.42, wide / 2, wide * 0.3, 1.0, 0.8, 0.0), (high * 0.42 - 0.05, high, wide * 0.27, 0.35, 0.72, 0.4, 0.35), (-14, 5.4, wide * 0.95, wide * 0.7, 0.75, 0.6, -0.5)):
			q = []
			for z, w, d in ((z0, w0, d0), (z1, w1, d1)):
				f = low_ if z1 < 6 else min(low_ * side, up_ * side) * side		# (one joint through ledge and wall)
				for y, s in ((f - side * deep * d, 0.35), (max(low_ * side, up_ * side) * side + side * 9, 1.0)):
					for m in (-1, 1):
						q.append(np.r_[self.world(at[0] + x + m * w * s, y), z])
			got = shell(np.array(q))
			if got:
				out.append(got)
		return out

	def scars(self):
		"""A great plane each, under a bed, its floor sloping out: what a fall leaves."""
		out = []
		for v in self.a.get("events", []):
			at = np.r_[np.array(v["at"], float), (v["low_m"] + v["high_m"]) / 2]
			n2 = turned(v["turn_deg"])
			lean, roll = math.radians(v.get("lean_deg", 8)), math.radians(v.get("roll_deg", 0))
			n = np.r_[n2 * math.cos(lean), math.sin(lean)]
			t = np.r_[-n2[1], n2[0], 0]
			up = np.cross(n, t)
			t, up = t * math.cos(roll) + up * math.sin(roll), up * math.cos(roll) - t * math.sin(roll)
			w, far, fall = v["half_m"], np.r_[n2, 0], math.tan(math.radians(v.get("slope_deg", 38)))
			q = []
			for s in (-1, 1):
				lo, hi = v["low_m"] - at[2], v["high_m"] - at[2]
				a, b = at + s * w * t + up * lo, at + s * w * 0.86 * t + up * hi
				if not v.get("roll_deg"):
					b[2] = self.level(v["high_m"], b)
				q += [a, b, a + 34 * far - np.array((0, 0, 34 * fall)), b + 34 * far + np.array((0, 0, 1.5))]
			got = shell(np.array(q))
			if got:
				out.append(got)
		return out

	def feet(self, solid, low, rest_deg, cell=0.5):
		"""What fell, where it lies: against each leg, a heap at the rock's own slope on the sea's floor, the greater one where the plan lays it. [{at: where the leg's face meets the floor, looks_deg, fans (rock_steps.fallen), wide_m, m3}].
		Each is fed most in the middle of its leg, so that its ends lie low and what stands back at the leg's corners shows none of its flat back."""
		deep, laid, floor = self.plan["ask"]["deep"], self.plan["heap"]["laid_m3"], round(self.foot + 1.0, 2)
		slope, out = math.tan(math.radians(rest_deg)), []
		for side, share in ((self.plan["heap"]["side"], 1 - FAR_HEAP), (-self.plan["heap"]["side"], FAR_HEAP)):
			face, x = {}, np.arange(0, 45, cell / 2)
			for v in np.arange(-deep / 2 + 2, deep / 2 - 1, 1.0):		# (how far the leg's face is from the middle of the way through, at the height of a man)
				w = self.o + np.multiply.outer(side * x, self.x) + v * self.out
				i, j = (np.floor((w[:, k] - low[k]) / cell).astype(int).clip(0, solid.shape[k] - 1) for k in (0, 1))
				on = solid[i, j, int((1.5 - low[2]) / cell)]
				if on.any():
					face[v] = float(x[on.argmax()])
			near = min(face.values()) + 1.5
			whole = [v for v in face if face[v] < near + 1.0]
			mid, half = (min(whole) + max(whole)) / 2, (max(whole) - min(whole)) / 2 + 0.5
			X, Y = np.meshgrid(np.arange(-40, 40, 0.5), np.arange(0, 40, 0.5), indexing="ij")
			for r in np.arange(6.0, 30.0, 0.25):
				fans = [[-0.55 * half, 0.72 * r], [0.1 * half, r], [0.6 * half, 0.66 * r]]
				m3 = float(np.maximum(np.max([slope * (q - np.hypot(X - u, Y)) for u, q in fans], 0), 0).sum() * 0.25)
				if m3 * PACKED >= laid * share:
					break
			looks = -side * self.x
			along = np.array((-looks[1], looks[0]))		# (the maker's x, as its front looks this way)
			at = self.o + side * self.x * float(np.median([face[v] for v in whole])) + self.out * mid
			fans = [[round(u, 2), round(q, 2)] for u, q in fans]
			out.append({"at": [round(float(at[0]), 2), round(float(at[1]), 2), floor], "looks_deg": round(math.degrees(math.atan2(looks[1], looks[0])), 2), "fans": fans, "wide_m": round(2 * max(abs(u) + q for u, q in fans) + 2, 1), "m3": round(m3 * PACKED), "over_sea_m": round(slope * r + floor, 1),
				"solids": [np.array([np.r_[at + along * u, floor + slope * q]] + [np.r_[at + along * (u + q * math.cos(t)) + looks * q * math.sin(t), floor] for t in np.linspace(0, math.pi, 9)]) for u, q in fans]})
		return out


def asked(ground, a, rock_id, rock, read, front, run):
	"""The opening's ask, from the place: the wall's beds, how deep the blade is on the joint's way, the sea's floor for its heap."""
	line, h = Line(a["line"]), a["hollow"]
	mid = line.spot(h["at_m"])
	way, skew = through(line, h, read["joints_deg"])
	slope = beds_at(front, mid)[1]
	top = read["head_m"] + float(slope @ (mid[:2] - read["at"]))
	z_, thick = lay_of(run, mid[:2])[1], h.get("carries_m", rock["arch"]["beds_m"][1])
	great = [z_(q[0]) for q in run["great"]]
	rise = min(great, key=lambda z: abs(z - h["high_m"]))
	beds, lines = [0.0], sorted(z_(q[0]) for q in run["rows"])
	for hi in [*[z for z in great if z > 8], top]:		# (few steps, unequal: the wall's own beds, not every line in it)
		while hi - beds[-1] > 1.6 * thick:
			beds.append(min((q for q in lines if q > beds[-1] + 0.5 * thick), key=lambda q: abs(q - beds[-1] - 1.05 * thick)))
		if hi - beds[-1] < 2.0 and len(beds) > 1:
			beds.pop()
		beds.append(hi)
	beds = sorted({round(z, 3) for z in beds})
	deep = 2 * mid[2] / math.cos(math.radians(skew)) + 5.0
	floor = float(np.clip(np.median(ground.at([mid[:2] + s * way * d for s in (-1, 1) for d in (14, 20, 26)])), -12, -3))
	return {"rock": rock_id, "span": float(sum(h["half_m"])), "rise": round(rise, 3), "over": round(top - rise, 2), "deep": round(deep, 2), "by": a["cause"] if a["cause"] in ("sea", "river") else "frost", "ground": [0.0, 0.0], "seed": h.get("seed", 1), "dip": None,
		"beds": beds, "bears": [rise + min(thick, next((z for z in great if z > rise + 0.5), top) - rise)], "heap_floor": floor, **{k: h[k] for k in ("key", "tall", "mouths", "heap_side") if k in h}}


def lay_of(run, o):
	"""(how far a spot is from the first seam to the second, 0 to 1; a bed's height at the opening from its height at the first seam; how far the opening is)"""
	p, q = np.array(run["spots"])
	d, ties = q - p, np.array(run["ties"])
	far = lambda v: float((np.asarray(v)[:2] - p) @ d / (d @ d))
	t = far(o)
	return far, (lambda z: float(z + t * np.interp(z, ties[:, 0], ties[:, 1] - ties[:, 0]))), t


# 5 --- made one, in Blender

def in_blender(path):
	import bpy
	z = np.load(path + ".parts.npz")
	at, tri, of, base = z["at"], z["tri"], z["of"], z["base"]
	def stand(i, where):
		me = bpy.data.meshes.new("b")
		a, b = base[i], base[i + 1]
		f = tri[of == i] - a
		me.from_pydata(at[a:b].tolist(), [], f.tolist())
		o = bpy.data.objects.new("b", me)
		where.objects.link(o)
		return o
	kinds, scene = z["kind"], bpy.context.scene.collection
	group = [bpy.data.collections.new("k%d" % k) for k in (0, 1)]
	first = None
	for i, k in enumerate(kinds):
		if k in (0, 1):
			if k == 0 and first is None:
				first = stand(i, scene)
			else:
				stand(i, group[k])
	for k, how in ((0, "UNION"), (1, "DIFFERENCE")):
		if len(group[k].objects):
			m = first.modifiers.new(how, "BOOLEAN")
			m.operation, m.solver, m.operand_type, m.collection = how, "MANIFOLD", "COLLECTION", group[k]
	bpy.context.view_layer.update()
	got = bpy.data.meshes.new_from_object(first.evaluated_get(bpy.context.evaluated_depsgraph_get()))
	import bmesh
	bm = bmesh.new()
	bm.from_mesh(got)
	bmesh.ops.triangulate(bm, faces=bm.faces[:])
	for _ in range(7):
		long = [e for e in bm.edges if e.calc_length() > 2.2]
		if not long:
			break
		bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
		bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
	bm.to_mesh(got)
	bm.free()
	got.calc_loop_triangles()
	v, f = np.empty(len(got.vertices) * 3), np.empty(len(got.loop_triangles) * 3, np.int64)
	got.vertices.foreach_get("co", v)
	got.loop_triangles.foreach_get("vertices", f)
	np.savez(path + ".one.npz", at=v.reshape(-1, 3), tri=f.reshape(-1, 3))
	print("one:", len(v) // 3, "points", len(f) // 3, "triangles")


def uneven(at, seed, much=0.24):
	"""No plane of a wall is ruled: the whole skin moved by a slow swell, one for all that touches."""
	from scipy import ndimage as nd
	lo = at.min(0) - 4
	out, rng = at.copy(), np.random.default_rng(seed)
	for size, deep in ((21.0, much * 1.2), (6.5, much * 0.7), (2.6, much * 0.3)):
		many = np.ceil((at.max(0) + 4 - lo) / size).astype(int) + 4
		for k in range(3):
			out[:, k] += deep * (0.35 if k == 2 else 1.0) * nd.map_coordinates(rng.normal(0, 1, many), ((at - lo) / size + 1).T, order=2, mode="nearest")
	return out


def shells_of(tri, count):
	from scipy.sparse import coo_matrix
	from scipy.sparse.csgraph import connected_components
	a = tri[:, [0, 1, 2]].ravel()
	b = tri[:, [1, 2, 0]].ravel()
	return connected_components(coo_matrix((np.ones(len(a)), (a, b)), (count, count)), directed=False)[1]


def volume(at, tri):
	p = at[tri] - at.mean(0)
	return (np.cross(p[:, 0], p[:, 1]) * p[:, 2]).sum(1) / 6


def filled(solids, less, low, high, cell=0.5):
	"""Where there is rock, a cell a spot, from the convex solids alone: what a skin cannot say of itself."""
	from scipy.spatial import ConvexHull
	many = np.ceil((np.array(high) - low) / cell).astype(int)
	out = np.zeros(many, bool)
	from matplotlib.path import Path
	beds, solids = [q for q in solids if isinstance(q, Bed)], [q for q in solids if not isinstance(q, Bed)]
	X, Y = np.meshgrid(*[low[k] + (np.arange(many[k]) + 0.5) * cell for k in (0, 1)], indexing="ij")
	q = np.c_[X.ravel(), Y.ravel()]
	for one in beds:
		on = np.flatnonzero(Path((one.low + one.high) / 2).contains_points(q))
		if len(on):
			a, b = (np.array([one.level(z, v) for v in q[on]]) for z in one.z)
			for k in range(max(int((a.min() - low[2]) / cell) - 1, 0), min(int((b.max() - low[2]) / cell) + 1, many[2])):
				z = low[2] + (k + 0.5) * cell
				out[:, :, k].reshape(-1)[on[(z >= a) & (z < b)]] = True
	for some, value in ((solids, True), (less, False)):
		for v, _ in some:
			a, b = (np.floor((v.min(0) - low) / cell).astype(int)).clip(0), (np.ceil((v.max(0) - low) / cell).astype(int) + 1).clip(None, many)
			if (b <= a).any():
				continue
			q = np.stack(np.meshgrid(*[low[k] + (np.arange(a[k], b[k]) + 0.5) * cell for k in range(3)], indexing="ij"), -1)
			e = ConvexHull(v).equations
			on = (q @ e[:, :3].T + e[:, 3] <= 1e-6).all(-1)
			out[a[0]:b[0], a[1]:b[1], a[2]:b[2]][on] = value
	return out


def hangs(rock, low, cell=0.5, neck_m=1.0, lumps=None, joints=((1, 0), (0, 1))):
	"""What would come down: rock with the void under it that a ball of neck_m does not enter (a fin, a tongue), or that such necks alone hold to the wall. [(m3, [east, north, up])]; lumps: a list that takes each one as a block between its joints (their two directions): what cannot hold has fallen."""
	from scipy import ndimage as nd
	n = int(round(neck_m / cell))
	ball = np.sum(np.square(np.indices((2 * n + 1,) * 3) - n), 0) <= n * n + 0.5
	core = nd.binary_erosion(rock, ball, border_value=1)
	mark, many = nd.label(core)
	if not many:
		return []
	size = np.bincount(mark.ravel())
	size[0] = 0
	stout = nd.binary_dilation(mark == size.argmax(), ball, border_value=0) & rock
	thin = rock & ~stout
	away = nd.distance_transform_edt(~stout) * cell		# (an arris stands 0.4 of the ball from it, a corner 0.7: neither hangs)
	thin = nd.label(nd.binary_dilation(thin & (away > neck_m), ball) & thin)[0]		# (each tongue by itself, not the arrises that lead to it)
	out = []
	for k, box in enumerate(nd.find_objects(thin), 1):
		on = thin[box] == k
		m3 = float(on.sum()) * cell ** 3
		if m3 < 0.4:
			continue
		foot = np.argmax(on, 2)
		i, j = np.nonzero(on.any(2))
		z = foot[i, j] + box[2].start - 1
		void = (~rock[i + box[0].start, j + box[1].start, z.clip(0)]).mean()
		if void > 0.5:
			if lumps is not None:
				q = low[:2] + cell * (np.argwhere(on)[:, :2] + 0.5 + [b.start for b in box[:2]])
				z = low[2] + cell * (np.nonzero(on)[2] + box[2].start)
				u = q @ np.array(joints, float).T
				lo, hi = np.r_[u.min(0) - 0.9, z.min() - 2.5], np.r_[u.max(0) + 0.9, z.max() + 0.8]		# (a block's size, down through what is void: a tight box leaves teeth)
				q = np.array(list(itertools.product(*zip(lo, hi))))
				got = shell(np.c_[q[:, :2] @ np.linalg.inv(np.array(joints, float)).T, q[:, 2]])
				if got:
					lumps.append(got)
			out.append([round(m3, 1), [round(float(low[a] + cell * (box[a].start + box[a].stop) / 2), 1) for a in range(3)], [round(float(cell * (b.stop - b.start)), 1) for b in box]])
	return sorted(out, reverse=True)


def held(body, at, tri):
	"""What hangs, before any break: each piece of the skin apart from the greatest, metres cubed."""
	of = shells_of(tri, len(at))
	v = np.bincount(of[tri[:, 0]], volume(at, tri), of.max() + 1)
	keep = int(np.argmax(v))
	return of, v, keep


# 6 --- what gives way

def gives_way(body, storeys):
	"""The laid pieces this rock replaces, and the joint of the wall each of its two seams falls on: between the last great piece kept and the first that goes."""
	line = body.line
	got, seams = [], []
	from scipy.ndimage import map_coordinates
	rows = []
	R = np.maximum(body.region(5.0), body.region(40.0))
	for p in storeys:
		q = np.array(p["at"][:2])
		along, left, _ = (float(k[0]) for k in line.off(q))
		near = float(map_coordinates(R, ([q[0] - body.e[0]], [q[1] - body.n[0]]), order=1, mode="constant", cval=-99)[0])
		rows.append({**p, "s": along, "side": 1 if left > 0 else -1, "near": near})
	for side, *start in zip((1, -1), body.seam(5.0), body.seam(body.top)):
		mine = [r for r in rows if r["side"] == side and r["near"] > -(13.0 if r.get("high_m", 0) > 20 else 9.0)]
		half = body.read["head_m"] / 2
		go = [r for r in mine if r["s"] > start[int(r["at"][2] + r.get("high_m", 0) / 2 > half)]]
		got += go
		great = [r for r in mine if r.get("high_m", 0) > 25 and r["wide_m"] > 20]
		left = {r["id"] for r in go}
		kept, first = max((r for r in great if r["id"] not in left), key=lambda r: r["s"], default=None), min((r for r in great if r["id"] in left), key=lambda r: r["s"], default=None)
		if kept and first:
			seams.append({"side": "left of the line" if side > 0 else "right of the line", "at": ((np.array(kept["at"][:2]) + first["at"][:2]) / 2).round(1).tolist(), "last_kept": kept["id"], "first_gone": first["id"]})
	sunk = map_coordinates(lowered(body) - body.H, np.array([(r["at"][0] - body.e[0], r["at"][1] - body.n[0]) for r in rows]).T, order=1, mode="constant", cval=0)
	got += [r for r, d in zip(rows, sunk) if d < -1.5 and 0 < r["high_m"] < 9]		# (a heap or a stone whose ground went down under the sea)
	return sorted({r["id"] for r in got}), seams


def lowered(body):
	"""What the height map must be under this rock, on the plan's grid: the sea's floor where the arch's own rock or its opening stands, and behind the anchor under the wall's skin alone; the table's top stays the land's own."""
	r, top = body.region(5.0), body.region(body.top - 2)
	t = np.clip((r + 13) / 6, 0, 1)
	r_ = np.where(body.table, np.minimum(r, top) - 3.8, r)		# (on the table only what the rock covers goes down: no hole at its lip)
	t = np.where(body.along > body.a["anchor_m"] - 1, t * t * (3 - 2 * t), ((r_ > -3) & (body.edge < 4.5) & (body.along > 1.0 + np.where(body.left > 0, *np.minimum(body.seam(5.0), body.seam(body.top))))).astype(float))
	down = body.H + (np.minimum(body.H, body.foot + 1) - body.H) * t
	from scipy import ndimage as nd
	of, n = nd.label(down > SEA - 1.0)		# (a hummock left alone in the water by its foot is no ground: it goes under)
	for k in range(1, n + 1):
		on = of == k
		if on.sum() < 500 and down[on].max() < 9 and not (on[0].any() or on[-1].any() or on[:, 0].any() or on[:, -1].any()):
			down[nd.binary_dilation(on, iterations=3)] = np.minimum(down[nd.binary_dilation(on, iterations=3)], SEA - 3.0)
	return down


def turfed(body, at):
	"""The crest inside the wall is the land's own surface, a hand under the turf: no slab lies on the table."""
	s = body.line.off(at[:, :2])[0]
	g = body.g.at(at[:, :2])
	edge = np.array([body.deep_in(q) for q in at[:, :2]])
	t = np.clip((s - body.a["anchor_m"] + 2) / 14, 0, 1)
	most = g - 0.1 - 0.6 * np.clip((edge - 3.5) / 2, 0, 1) * np.clip((body.a["anchor_m"] - 4 - s) / 3, 0, 1)
	on = (edge > 1) & (at[:, 2] > g - 2.5) & (at[:, 2] < g + 6) & (t < 1)
	z = at[on, 2]
	at[on, 2] = np.where((z > most[on]) | (s[on] > body.a["anchor_m"] - 9), z * t[on] + most[on] * (1 - t[on]), z)
	return at


def ways(rock, low, body, cell=0.5):
	"""The water a boat passes on, metres, the heap taken off, over the first four of height: at the narrowest, in the mean."""
	deep = body.plan["ask"]["deep"]
	many = np.array(rock.shape)
	def read(x, y, z):
		w = body.o + np.multiply.outer(x, body.x) - np.multiply.outer(y, body.out)
		i, j = ((w[..., k] - low[k]) / cell for k in (0, 1))
		return rock[i.astype(int).clip(0, many[0] - 1), j.astype(int).clip(0, many[1] - 1), int((z - low[2]) / cell)]
	x, y = np.arange(-26, 24, cell), np.arange(-deep / 2, deep / 2 + 0.1, 1.0)
	free = []
	for v in y:
		no = np.zeros(len(x), bool)
		for z in np.arange(0.3, 4.0, 0.5):
			no |= read(x, np.full(len(x), v), z)
		run = best = 0
		for q in no:
			run = 0 if q else run + 1
			best = max(best, run)
		free.append(best * cell)
	return [round(min(free), 1), round(sum(free) / len(free), 1)]


def laid(path, corner, sizes):
	"""The laid pieces in metres of the world: at [east, north, its underside] (a piece is laid by its middle), the way each looks (degrees from east to north)."""
	with open(path, encoding="utf-8") as f:
		raw = json.load(f)
	out = []
	for p in raw:
		n, e, z = (v / 100 for v in p["location"])
		wide, high, low = sizes.get(p["piece"], (0, 0, 0))
		out.append({"id": p["id"], "piece": p["piece"], "at": [e + corner[0], n + corner[1], z - high * abs(p["scale"][2]) / 2], "looks_deg": 90 - p["yaw"], "lean_deg": p.get("pitch", 0), "low_m": low * abs(p["scale"][2]), "wide_m": wide * abs(p["scale"][1]), "high_m": high * abs(p["scale"][2]), "tall": abs(p["scale"][2])})
	return out


def sizes_of(folder):
	import glob, struct
	out = {}
	for path in glob.glob(os.path.join(folder, "*.glb")):
		with open(path, "rb") as f:
			f.read(12)
			n = struct.unpack("<I", f.read(4))[0]
			f.read(4)
			j = json.loads(f.read(n))
		a = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
		out[os.path.splitext(os.path.basename(path))[0]] = (a["max"][0] - a["min"][0], a["max"][1] - a["min"][1], a["min"][1])
	return out


def joined(a, storeys, head_m):
	"""`seam_m` as the storeys laid there allow it: a seam asked past the edge of the last great storey that stays goes back under that edge, or a strip of the land shows between the two."""
	line, out = Line(a["line"]), []
	for side, want in zip((1, -1), a.get("seam_m", [0.0, 0.0])):
		got = []
		for upper, start in enumerate(want if isinstance(want, (list, tuple)) else (want, want)):
			ends = []
			for p in storeys:
				q, t = np.array(p["at"][:2]), math.radians(p["looks_deg"] + 90)
				s, left, _ = (float(k[0]) for k in line.off(q))
				if p["high_m"] > 25 and p["wide_m"] > 20 and -45 < s <= start and (left > 0) == (side > 0) and abs(left) < 75 and (p["at"][2] + p["high_m"] / 2 > head_m / 2) == bool(upper):
					ends.append(max(float(line.off(q + np.array((math.cos(t), math.sin(t))) * p["wide_m"] / 2 * k)[0][0]) for k in (-1, 1)))
			got.append(round(min(start, max(ends) - SEAM_LAP), 2) if ends else start)
		out.append(got)
	return {**a, "seam_m": out}


def made(ground, front, a, storeys, family):
	"""(the body, what it says); the body is None when it is refused."""
	import arch_plan
	line = Line(a["line"])
	rock = arch_plan.rocks()[a["rock"]]
	reads = [anchor(ground, front, line.spot(a["anchor_m"])[:2], line.ahead(a["anchor_m"]), storeys)]
	if a.get("to"):
		reads.append(anchor(ground, front, line.p[-1, :2], -line.way[-1], storeys))
	said = {"id": a["id"], "anchors": reads, "refused": refused(ground, front, a, reads)}
	if said["refused"]:
		return None, said
	a = joined(a, storeys, reads[0]["head_m"])
	said["seam_m"] = a["seam_m"]
	run = runs(a, front, reads[0], storeys, family)
	if run is None:
		said["refused"] = ["no storey stands at one of its seams: the wall's beds are not known there"]
		return None, said
	ask = asked(ground, a, a["rock"], rock, reads[0], front, run)
	plan = arch_plan.plan(ask)
	if not plan["stands"]:
		said["refused"] = ["the rock: " + plan["why"]]
		return None, {**said, "ask": ask}
	for b in plan["heap"]["blocks"]:
		b["at"][2] += ask["heap_floor"]
	return Body(ground, front, a, rock, plan, reads[0], run), {**said, "ask": ask, "runs": run}


def main():
	p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	p.add_argument("zone"); p.add_argument("arch"); p.add_argument("--ground", required=True); p.add_argument("--corner", required=True); p.add_argument("--storeys"); p.add_argument("--laid", default="0,0"); p.add_argument("--pieces", default="", help="where the storeys' .glb are: the family's own \"out\""); p.add_argument("--family", default=os.path.join(places.said("MASSES"), "white_storey.json"), help="the storeys laid beside it: how high each is"); p.add_argument("--rock", default=os.path.join(places.said("ROCKS"), "white_limestone.json"), help="its rock: the ladder of its beds is the wall's, its masses are the wall's"); p.add_argument("--out", required=True); p.add_argument("--read", action="store_true")
	o = p.parse_args()
	two = lambda w: [float(v) for v in w.split(",")]
	with open(o.zone, encoding="utf-8") as f:
		front = json.load(f)["front"]
	a = next(k for k in front["arches"] if k["id"] == o.arch)
	ground = Drawn(np.load(o.ground)["height_cm"] / 100.0, two(o.corner))
	with open(o.family, encoding="utf-8") as f:
		folder = o.pieces or places.under("OUT", json.load(f)["out"])
	storeys = laid(o.storeys, two(o.laid), sizes_of(folder)) if o.storeys else []
	if o.read:
		line = Line(a["line"])
		print(json.dumps(anchor(ground, front, line.spot(a["anchor_m"])[:2], line.ahead(a["anchor_m"]), storeys), indent=1))
		return 0
	with open(o.family, encoding="utf-8") as f, open(o.rock, encoding="utf-8") as g:
		family, rock = json.load(f), json.load(g)
	body, said = made(ground, front, a, storeys, {**family, "ladder": rock["ladder"], "masses": rock["masses"]})
	family["fallen"] = rock["fallen"]
	os.makedirs(o.out, exist_ok=True)
	path = os.path.join(os.path.abspath(o.out), a["id"])
	if body is None:
		print("REFUSED:", *said["refused"], sep="\n  ")
		return 1
	beds = body.beds()
	parts = [(1, g) for g in body.opening() + body.cleft() + body.scars() + body.gone()]
	h = a["hollow"]
	low = np.array([*(body.o - sum(h["half_m"]) * 0.9), 4.0])
	fell = []
	for _ in range(8):		# (what a neck alone holds comes down, and what that leaves hanging)
		more = []
		thin = hangs(filled(beds, [g for _, g in parts], low, [*(body.o + sum(h["half_m"]) * 0.9), body.top + 1]), low, lumps=more, joints=(body.x, body.out))
		if not more:
			break
		fell += [q[:2] for q in thin]
		parts += [(1, g) for g in body.together([g[0] for g in more])]
	low = np.array([*(body.o - 34), -1.0])
	feet = body.feet(filled(beds, [g for _, g in parts], low, [*(body.o + 34), 6.0]), low, family["fallen"]["rest_deg"])
	heap = [shell(q) for f in feet for q in f.pop("solids")]
	boats = ways(filled(beds, [g for _, g in parts], low, [*(body.o + 34), 6.0]) | filled(heap, [], low, [*(body.o + 34), 6.0]), low, body)
	low = np.array([*(body.o - 40), body.top - 4.0])
	crown, wide = filled(beds, [g for _, g in parts], low, [*(body.o + 40), body.top - 2.0]).all(2), []
	for s in np.arange(h["at_m"] - h["half_m"][0], h["at_m"] + h["half_m"][1], 1.0):		# (across the line, metre by metre)
		way = body.line.ahead(s)
		i, j = ((np.array([body.line.spot(s)[:2] + np.array((-way[1], way[0])) * v for v in np.arange(-16, 16, 0.25)])[:, k] - low[k]) / 0.5 for k in (0, 1))
		wide.append(float(crown[i.astype(int).clip(0, crown.shape[0] - 1), j.astype(int).clip(0, crown.shape[1] - 1)].sum() * 0.25))
	parts = [(0, b.skin()) for b in beds] + parts
	base = np.cumsum([0] + [len(g[0]) for _, g in parts])
	np.savez(path + ".parts.npz", at=np.concatenate([g[0] for _, g in parts]), tri=np.concatenate([g[1] + b for (_, g), b in zip(parts, base)]), of=np.concatenate([np.full(len(g[1]), i) for i, (_, g) in enumerate(parts)]), base=base, kind=np.array([k for k, _ in parts]))
	code = subprocess.run([places.blender(), "-b", "--factory-startup", "-t", "6", "--python-exit-code", "7", "-P", os.path.abspath(__file__), "--", path]).returncode
	if code:
		return code
	with np.load(path + ".one.npz") as z:
		at, tri = z["at"], z["tri"]
	of, v, keep = held(body, at, tri)
	at = turfed(body, uneven(at, body.seed))
	loose = np.delete(v, keep)
	tri = tri[of[tri[:, 0]] == keep]
	hb = np.cumsum([0] + [len(g[0]) for g in heap])
	gone, seams = gives_way(body, storeys) if storeys else ([], [])
	down = lowered(body)
	sect = body.plan["sections"]
	said.update({"request": a, "skew_deg": round(body.skew, 1), "top_m": round(body.top, 1), "beds_m": [round(q, 1) for q in body.levels], "faces_m": [[round(float(v), 1) for v in f["long"]] for f in body.faces], "roof_m": round(body.roof, 1), "spread_m": body.spread, "beds": len(beds), "taken": len(parts) - len(beds),
		"boats_m": boats, "ground_cells": int((np.abs(down - body.H) > 0.5).sum()), "ground_box": [float(v) for v in (*[f(k) for f in (np.min, np.max) for k in (body.E[np.abs(down - body.H) > 0.5], body.N[np.abs(down - body.H) > 0.5])],)], "came_down": fell, "hangs": thin, "loose_m3": [round(float(x), 1) for x in loose if abs(x) > 0.05], "m3": round(float(v[keep])), "m2": round(float(np.linalg.norm(np.cross(at[tri[:, 1]] - at[tri[:, 0]], at[tri[:, 2]] - at[tri[:, 0]]), axis=1).sum() / 2)),
		"back_over_opening_m": [round(min(wide), 1), round(max(wide), 1)], "crown_m": body.plan["crown_m"], "opening_m": [[round(max(p[0] for p in s["outline"]) - min(p[0] for p in s["outline"]), 1), round(max(p[1] for p in s["outline"]), 1)] for s in sect],
		"opened_m3": body.plan["opened_m3"], "fell_m3": body.plan["fell_m3"], "heap_laid_m3": body.plan["heap"]["laid_m3"], "foot": feet, "story": body.plan["story"], "give_way": gone, "seams": seams})
	np.savez(path + ".npz", at=at, tri=tri, heap_at=np.concatenate([g[0] for g in heap]) if heap else np.zeros((0, 3)), heap_tri=np.concatenate([g[1] + b for g, b in zip(heap, hb)]) if heap else np.zeros((0, 3), int), down=down, region=body.region(5.0), region_top=body.region(body.top - 2), e=body.e, n=body.n, along=body.along)
	plain = lambda q: q.tolist() if isinstance(q, np.ndarray) else [plain(v) for v in q] if isinstance(q, (list, tuple)) else {k: plain(v) for k, v in q.items()} if isinstance(q, dict) else float(q) if isinstance(q, np.floating) else int(q) if isinstance(q, np.integer) else q
	with open(path + ".json", "w", encoding="utf-8", newline="\n") as f:
		json.dump(plain({**said, "plan": body.plan, "frame": {"o": body.o, "x": body.x, "out": body.out}, "mass_beds": [{"z": b.z, "low": b.low, "high": b.high, "out_m": b.back} for b in beds], "taken_solids": [g[0] for k, g in parts if k == 1]}), f)
	print(json.dumps(plain({k: q for k, q in said.items() if k not in ("anchors", "ask", "faces_m", "runs", "request")}), indent=1))
	for q in (".parts.npz", ".one.npz"):
		os.remove(path + q)
	return 0


if __name__ == "__main__":
	if "bpy" in sys.modules or sys.argv[0].endswith("blender.exe") or "-P" in sys.argv:
		in_blender(sys.argv[sys.argv.index("--") + 1])
	else:
		sys.exit(main())
