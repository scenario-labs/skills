"""A BODY READ IN ITS PLACE (arch_body.py), AS A MASS FOR THE ENGINE: the great faces of an arch and of the walls it leaves become closed blocks between their beds and joints. It makes the solid and nothing else: hew.py breaks it, as it breaks a storey, by the rock's own file.

	python arch_cut.py <rock> <family>				(the blocks and the parts, said: seconds, no Blender)
	python hew.py <rock> <family>.crown				(one part)

Its lines (masses/<family>.json; arch_example.json names each): body: what arch_body.py is asked with (zone, arch, ground, corner, storeys, laid, pieces), beside: the family of storeys that stands at its seams; parts [{name, side (right, left, both), along: [from, to] metres of the arch's line, up: [from, to]}]: a block goes whole to the first part that takes
its middle, so a part ends on joints and beds; the blocks go one lap into each other, so two parts meet with no gap.
	1 blocks	every great face of the mass is one closed block between its joints, the rock's own depth behind it, its arrises split and its face folded as the rock's masses are; at an arris one block has both faces; blocks behind close the back that is walked on; what was taken from the mass is taken from each.
				ALL IN THE BEDS' OWN SPACE: there each bed is level and at one height from seam to seam; the finished points go back to the world (Raised)
	2 beds		the ladder of the two seams (arch_body.runs), at each face the share of it that its place says; by a seam it is the storey's, to the number
	3 soles		the roof of what is open is the sole of a bed: flat, metres wide, up to the next bed where a slab let go from joint to joint (soles)
Every part has one origin and stands at one place, east to the right, north behind: `stands_at`."""
import argparse
import json
import math
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places
LAP, STEP_M, ARRIS_M = 0.5, 2.6, 4.0		# (how far a block goes into the next; a face shorter than this is the side of a mass; how much of the next face an arris takes with it)


def step(a, b, x):
	t = np.clip((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- 1 the blocks (out of Blender)

class Raised:
	"""From the beds' space (each bed level, at its height over the opening) to the world, and back; numpy alone, for Blender's python."""
	def __init__(self, z):
		self.z = {k: z[k] for k in z}

	def grid(self, name, xy):
		g, lo = self.z[name], self.z["corner"]
		q = xy - lo
		i = np.clip(np.floor(q).astype(int), 0, np.array(g.shape) - 2)
		f = np.clip(q - i, 0, 1)
		return g[i[:, 0], i[:, 1]] * (1 - f[:, 0]) * (1 - f[:, 1]) + g[i[:, 0] + 1, i[:, 1]] * f[:, 0] * (1 - f[:, 1]) + g[i[:, 0], i[:, 1] + 1] * (1 - f[:, 0]) * f[:, 1] + g[i[:, 0] + 1, i[:, 1] + 1] * f[:, 0] * f[:, 1]

	def climbs(self, z, xy):
		s = self.z
		return np.interp(z, s["ties"][:, 0], s["ties"][:, 1]) * ((xy - s["first"]) @ s["way"] - s["here"])

	def world(self, at):
		s = self.z
		at = np.array(at, float)
		if "deep" in s:		# (what is under the water is drawn down to the sea's floor)
			low = at[:, 2] < -0.6
			at[low, 2] = -0.6 + (at[low, 2] + 0.6) * float(s["deep"])
		xy = at[:, :2] + s["o"]
		z, last, top = at[:, 2], float(s["last"]), float(s["top"])
		up = z + self.climbs(z, xy)
		under = last + self.climbs(np.full(len(z), last), xy)
		k = np.clip((z - last) / (top - last), 0, 1.2)
		up = np.where(z > last, under + (self.grid("crest", xy) - under) * k, up)
		out = np.c_[xy, up]
		lo, cell, g = s["swell_low"], float(s["swell_cell"]), s["swell"]
		q = (out - lo) / cell
		i = np.clip(np.floor(q).astype(int), 0, np.array(g.shape[:3]) - 2)
		f = np.clip(q - i, 0, 1)
		move = np.zeros((len(out), 3))
		for a in (0, 1):
			for b in (0, 1):
				for c in (0, 1):
					move += g[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * ((f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2]))[:, None]
		out = out + move
		# (arch_body.turfed, on its own grids)
		edge, ground, t, most = (self.grid(w, out[:, :2]) for w in ("edge", "ground", "past", "most"))
		on = (edge > 1) & (out[:, 2] > ground - 2.5) & (out[:, 2] < ground + 6) & (t < 1)
		out[:, 2] = np.where(on & ((out[:, 2] > most) | (t > 0)), out[:, 2] * t + most * (1 - t), out[:, 2])
		return out - np.r_[s["o"], 0] if "deep" in s else out

	def beds(self, at):
		at = np.asarray(at, float)
		z = at[:, 2].copy()
		for _ in range(8):
			z = at[:, 2] - self.climbs(z, at[:, :2])
		return np.c_[at[:, :2] - self.z["o"], z]


def raising(B, body):
	"""The grids of Raised, from the body."""
	from scipy import ndimage as nd
	q = np.c_[body.E.ravel(), body.N.ravel()]
	shape = body.E.shape
	s, _, _ = body.line.off(q)
	anchor = body.a["anchor_m"]
	edge, ground = np.array([body.deep_in(v) for v in q]), body.g.at(q)
	last = max(b.z[0] for b in body.made)
	z = {"o": np.round(body.o), "corner": np.array((body.e[0], body.n[0])), "first": np.array(body.run["spots"][0]), "here": body.across[2], "ties": body.ties, "last": last, "top": body.top,
		"crest": nd.gaussian_filter(np.array([body.crest(body.top, v) for v in q]).reshape(shape), 0.7), "edge": edge.reshape(shape), "ground": ground.reshape(shape), "past": np.clip((s - anchor + 2) / 14, 0, 1).reshape(shape),
		"most": (ground - 0.1 - 0.6 * np.clip((edge - 3.5) / 2, 0, 1) * np.clip((anchor - 4 - s) / 3, 0, 1)).reshape(shape)}
	d = np.array(body.run["spots"][1]) - z["first"]
	z["way"] = d / (d @ d)
	lo, hi = np.r_[z["corner"], body.foot - 6], np.r_[z["corner"] + shape, body.top + 8]
	cell = 2.0
	n = np.ceil((hi - lo) / cell).astype(int) + 1
	at = np.stack(np.meshgrid(*[lo[k] + np.arange(n[k]) * cell for k in range(3)], indexing="ij"), -1).reshape(-1, 3)
	z.update(swell=(B.uneven(at, body.seed) - at).reshape(*n, 3).astype(np.float32), swell_low=lo, swell_cell=cell)
	return {k: np.asarray(v) for k, v in z.items()}


def planes_of(q):
	from scipy.spatial import ConvexHull
	e = ConvexHull(q).equations
	e = e[np.unique(np.round(e, 3), axis=0, return_index=True)[1]]
	return [(-v[3] * v[:3], v[:3]) for v in e]


def clip(poly, at, no):
	"""A plan's ring less what lies past a line."""
	d, out = (poly - at) @ no, []
	for i in range(len(poly)):
		j = (i + 1) % len(poly)
		if d[i] <= 0:
			out.append(poly[i])
		if (d[i] <= 0) != (d[j] <= 0):
			out.append(poly[i] + (poly[j] - poly[i]) * d[i] / (d[i] - d[j]))
	return np.array(out)


def blocked(B, body, up, taken, c):
	"""The mass as blocks. Each: planes [(a point, its outward normal)], shown [the same, with the box of what is seen of it: `lo`, `hi`, and how calm it is], cuts (which of the taken solids touch it), z, s (metres along), side, m2 (what is seen)."""
	from matplotlib.path import Path
	k, o, luck = c["masses"], up.z["o"], B.luck
	f_, a_, along_ = k["fold"], k["arris"], lambda r, x: r[0] + (r[1] - r[0]) * x
	# where there is rock, half a metre a cell, in the beds' space
	cell, lo = 0.5, np.r_[up.z["corner"] - o, body.foot - 1]
	n = np.ceil((np.r_[up.z["corner"] - o + body.E.shape, body.top + 2] - lo) / cell).astype(int)
	rock = np.zeros(n, bool)
	X, Y = np.meshgrid(*[lo[a] + (np.arange(n[a]) + 0.5) * cell for a in (0, 1)], indexing="ij")
	xy = np.c_[X.ravel(), Y.ravel()]
	rings, inner = [], np.ones(len(xy), bool)
	for f in body.faces:
		ring = f["ring"] - o
		on = Path(ring).contains_points(xy)
		rings.append((ring, on.reshape(X.shape)))
		inner &= on
		a, b = ((z - lo[2]) / cell for z in f["z"])
		rock[:, :, int(round(a)):int(round(b))] |= on.reshape(X.shape)[:, :, None]
	for q in taken:
		a, b = np.floor((q["lo"] - lo) / cell).astype(int).clip(0), (np.ceil((q["hi"] - lo) / cell).astype(int) + 1).clip(None, n)
		if (b > a).all():
			p = np.stack(np.meshgrid(*[lo[i] + (np.arange(a[i], b[i]) + 0.5) * cell for i in range(3)], indexing="ij"), -1)
			rock[a[0]:b[0], a[1]:b[1], a[2]:b[2]] &= ~np.all([(p - co) @ no <= 0 for co, no in q["planes"]], 0)
	def stands(p):
		i = np.floor((p - lo) / cell).astype(int)
		return rock[tuple(np.clip(i, 0, n - 1).T)] & ((i >= 0) & (i < n)).all(1)
	def seen_along_(p, no):
		"""which spots of a plane are the skin of the mass"""
		q = p + 0.8 * no
		return stands(p - 0.8 * no) & ~stands(q) & (p[:, 2] > -0.6) & (q[:, 2] + up.climbs(q[:, 2], q[:, :2] + o) > up.grid("down", q[:, :2] + o))		# (not under the land)
	def patch(p, no, calm=0.0, fresh=0.0):
		on = seen_along_(p, no)
		if on.sum() < 3:
			return None
		return {"co": p[0], "no": no, "lo": p[on].min(0) - 0.3, "hi": p[on].max(0) + 0.3, "calm": calm, "many": int(on.sum())}
	def lattice(corner, u, v, wide, high, by=0.7):
		a, b = np.meshgrid(np.arange(by / 2, max(wide, by), by), np.arange(by / 2, max(high, by), by))
		return corner + a.ravel()[:, None] * u + b.ravel()[:, None] * v
	out = []
	for number, f in enumerate(body.faces):
		(a, b), (ring, _), d, w, long = f["z"], rings[number], None, f["out"], f["long"]
		m, high, mid = len(ring), b - a, (a + b) / 2
		d = np.c_[-w[:, 1], w[:, 0]]
		bend = np.array([d[i - 1][0] * d[i][1] - d[i - 1][1] * d[i][0] for i in range(m)])		# (at the first corner of each face: over 0 an arris)
		same = lambda i: bend[i] * bend[(i + 1) % m] > 0
		whole = [bool(long[i] >= STEP_M or (long[i] > 1.2 and same(i))) for i in range(m)]
		last = number == len(body.faces) - 1
		grown = Path(ring)
		for i in range(m):
			if not whole[i]:
				continue
			key = (body.seed, number, i)
			lean = np.r_[w[i], f["lean"][i]] / math.hypot(1, f["lean"][i])
			p0, p1 = ring[i], ring[(i + 1) % m]
			sides, faces, arris, from_, to = [], [], [], 0.0, long[i]
			for end, corner, j, at in ((-1, i, (i - 1) % m, p0), (1, (i + 1) % m, (i + 1) % m, p1)):
				along = d[i] * end
				turn = 0.16 * (luck(*key[:2], "joint", corner) - 0.5)
				if bend[corner] > 0.1:
					mine = not whole[j] or (long[i], i) > (long[j], j)
					if mine:		# (this block has the arris: both its faces, and of the next one as much as an arris takes)
						t = long[j] if not whole[j] else min(ARRIS_M, 0.45 * long[j])
						nj = np.r_[w[j], f["lean"][j]] / math.hypot(1, f["lean"][j])
						sides.append((np.r_[at, mid], nj))
						faces.append((np.r_[at, mid], nj, at, d[j] * end, t))
						arris.append((at, w[j], t, end))
						if whole[j]:
							u = -w[j] + d[j] * end * 0.6
							no = np.array((u[1], -u[0])) / np.hypot(*u)
							no = no * np.sign(no @ (d[j] * end))
							sides.append((np.r_[at + d[j] * end * t, mid], np.r_[no, 0.0]))
					else:
						t = min(ARRIS_M, 0.45 * long[i]) - LAP
						sides.append((np.r_[at - along * t, mid], np.r_[along, turn * end]))
						if end < 0:
							from_ = t
						else:
							to = long[i] - t
				else:
					t = LAP if bend[corner] > -0.1 else 2 * LAP
					sides.append((np.r_[at + along * t, mid], np.r_[along, turn * end]))
			stand = -0.10 - 0.16 * luck(*key, "stands") * (1 if long[i] > STEP_M else 0.3)		# (each mass at its own depth, a hand)
			face = np.r_[(p0 + p1) / 2, mid] + np.r_[w[i], 0] * (0.12 + stand)
			deep, plan = k["deep_m"], None
			for _ in range(12):
				plan = np.array(((-90, -90), (90, -90), (90, 90), (-90, 90)), float)
				for co, no in [(face, lean), (face - np.r_[w[i], 0] * deep, np.r_[-w[i], 0])] + sides:
					plan = clip(plan, co[:2], no[:2]) if len(plan) else plan
				if len(plan) < 3:
					break
				q = np.concatenate([plan + (np.roll(plan, -1, 0) - plan) * t for t in (0.0, 0.5)])
				q = q + (plan.mean(0) - q) * 0.12
				if grown.contains_points(q).all() or deep < 2.5:
					break
				deep *= 0.85
			if len(plan) < 3:
				continue
			tilt = (0.0, 0.0) if last else w[i] * 0.13 * luck(*key, "falls") + d[i] * 0.1 * (luck(*key, "tips") - 0.5)
			top = b - (0.11 * luck(*key, "top") if last else 0.0)
			planes = [(face, lean), (face - np.r_[w[i], 0] * deep, np.r_[-w[i], 0]), (np.r_[face[:2], top], np.r_[tilt, 1.0]), (np.r_[face[:2], a - (0.0 if number == 0 else 0.6)], np.array((0, 0, -1.0)))] + sides
			wide = to - from_
			faces.append((face, lean, p0 + d[i] * from_, d[i], wide))
			more = []
			if wide > f_["over_m"] and a > 2:		# (a wide face is two that meet on a line: rock_steps.massed, its numbers; wider than a storey's widest it turns by less, or the mass would lose its outline)
				t = min(math.radians(along_(f_["turn_deg"], luck(*key, "fold"))), math.atan(f_["most_out_m"] / wide)) * (1 if luck(*key, "way") < 0.5 else -1)
				no = np.r_[w[i] * math.cos(t) + d[i] * math.sin(t), f["lean"][i] + along_(f_["nods"], luck(*key, "nods"))]
				more.append((face + np.r_[d[i], 0] * ((from_ + to - long[i]) / 2 + (luck(*key, "at") - 0.5) * 2 * f_["aside"] * wide), no / np.linalg.norm(no)))
			for at, wj, t, end in arris:
				for turn in range(2):
					if a > 2 and luck(*key, end, turn, "splits") < k["split"] * (1 - a_["second"] * turn):
						x = along_(a_["in"], luck(*key, end, turn, "wide")) * min(wide, a_["of_m"])
						x = min(x, 0.6 * t)
						r = math.radians(along_(a_["turn_deg"], luck(*key, end, turn, "turns")))
						no = np.r_[w[i] * math.cos(r) + wj * math.sin(r), along_(a_["nods"], luck(*key, end, turn, "nods"))]
						more.append((np.r_[at - d[i] * end * x, a + high * (0.1 + 0.8 * luck(*key, end, turn, "high"))], no / np.linalg.norm(no)))
			planes += more
			shown = []
			for co, no, at, u, t in faces:
				q = patch(np.r_[[co], lattice(np.r_[at, a], np.r_[u, 0], np.array((0, 0, 1.0)), t, high)], no)
				if q:
					q["co"] = co
					shown.append(q)
			main = shown[-1] if shown else None
			for co, no in more:
				if main:
					shown.append({"co": co, "no": no, "lo": main["lo"], "hi": main["hi"], "calm": 0.0, "many": 0})
			out.append({"planes": planes, "shown": shown, "plan": plan, "z": (a - 0.6, top), "band": number, "face": i, "last": last})
	# what closes the rock behind its faces, bed by bed: strips from joint to joint, as far in as a storey's own back (a scar that went through a face opened on nothing: seen at 15 m, a black window)
	from scipy import ndimage as nd
	for number, (f, (_, on)) in enumerate(zip(body.faces, rings)):
		a, b = f["z"]
		last = number == len(body.faces) - 1
		free = nd.distance_transform_edt(on) * cell > 0.75 * k["back_m"]
		for i, x0 in enumerate(np.arange(xy[:, 0].min() + 1.7 * luck(body.seed, "strips", number), xy[:, 0].max(), 4.5)):
			of, many = nd.label(free[(X[:, 0] > x0 - LAP) & (X[:, 0] < x0 + 4.5 + LAP)].all(0))
			for one in range(1, many + 1):
				y = Y[0][of == one]
				if np.ptp(y) < 1.5:
					continue
				top, foot = b - 0.14 - 0.1 * luck(body.seed, "core", i, one) if last else b + 0.1, a - 0.3
				xm, ym = x0 + 2.25, (y.min() + y.max()) / 2
				plan = np.array(((x0 - LAP, y.min()), (x0 + 4.5 + LAP, y.min()), (x0 + 4.5 + LAP, y.max()), (x0 - LAP, y.max())))
				out.append({"planes": [((x0 - LAP, ym, foot), (-1, 0, 0)), ((x0 + 4.5 + LAP, ym, foot), (1, 0, 0)), ((xm, y.min(), foot), (0, -1, 0)), ((xm, y.max(), foot), (0, 1, 0)), ((xm, ym, top), (0, 0, 1)), ((xm, ym, foot), (0, 0, -1))], "shown": [], "plan": plan, "z": (foot, top), "band": -1 - number, "face": 1000 * one + i, "last": last})
	# what no block took, where faces meet at odd angles: one more block each, no hollow is left behind a face
	from scipy.spatial import ConvexHull
	for number, (f, (_, on)) in enumerate(zip(body.faces, rings)):
		a, b = f["z"]
		had = np.zeros(len(xy), bool)
		for q in out:
			if q["z"][0] < (a + b) / 2 < q["z"][1]:
				had |= Path(q["plan"]).contains_points(xy)
		of, many = nd.label(on & ~had.reshape(X.shape))
		for one, box in enumerate(nd.find_objects(of), 1):
			cells = np.argwhere(of[box] == one) + [v.start for v in box]
			for key in np.unique(cells // 8, axis=0):
				p = cells[(cells // 8 == key).all(1)]
				if len(p) < 4 or min(np.ptp(p, 0)) < 1:
					continue
				p = np.unique((p[:, None] + np.array(((0, 0), (0, 1), (1, 0), (1, 1)))).reshape(-1, 2), axis=0) * cell + lo[:2]
				plan, sides = np.array(((-90, -90), (90, -90), (90, 90), (-90, 90)), float), []
				for e in ConvexHull(p).equations:
					no = e[:2]
					edge = p[(p @ no) > -e[2] - 0.02]
					out_ = not Path(rings[number][0]).contains_point(edge.mean(0) + 0.7 * no)
					co = -e[2] * no + no * (-0.1 if out_ else 0.6)
					plan = clip(plan, co, no)
					sides.append((np.r_[co, (a + b) / 2], np.r_[no, 0.0], out_, edge))
				if len(plan) < 3:
					continue
				last = number == len(body.faces) - 1
				top = b - (0.1 if last else 0.0)
				shown = []
				for co, no, out_, edge in sides:
					if out_ and len(edge) > 1:
						u = np.array((-no[1], no[0], 0.0))
						t = edge @ u[:2]
						q = patch(lattice(np.r_[edge[t.argmin()], a], u, np.array((0, 0, 1.0)), float(np.ptp(t)), b - a), no)
						if q:
							q["co"] = co
							shown.append(q)
				mid = plan.mean(0)
				out.append({"planes": [(co, no) for co, no, _, _ in sides] + [(np.r_[mid, top], np.array((0, 0, 1.0))), (np.r_[mid, a - 0.5], np.array((0, 0, -1.0)))], "shown": shown, "plan": plan, "z": (a - 0.5, top), "band": number, "face": 5000 + one, "last": last})
	# what was taken from the mass is taken from each block it touches; its sides are faces too
	high_up = float(np.median([t["lo"][2] for t in taken[:taken[0]["roofs"]]])) if taken else 0.0		# (of the opening, the recesses over its spring)
	falls, done, levels = [], set(), sorted(float(body.across[1](q[0])) for q in body.run["rows"])
	for number, q in enumerate(out):
		b0, b1 = np.r_[q["plan"].min(0), q["z"][0]], np.r_[q["plan"].max(0), q["z"][1]]
		q["cuts"], q["cut_planes"] = [], []
		ring = Path(q["plan"])
		for n_, t in enumerate(taken):
			if (t["lo"] > b1).any() or (t["hi"] < b0).any():
				continue
			q["cuts"].append(n_)
			for (co, no), p in zip(t["planes"], t["spots"]):
				if not len(p):
					continue
				on = (p >= b0 - 0.2).all(1) & (p <= b1 + 0.2).all(1)
				on[on] = ring.contains_points(p[on][:, :2])
				if on.sum() < 4:
					continue
				got = patch(p[on], -no, t["calm"])
				if got:
					got["co"] = co
					q["shown"].append(got)
				if got and (n_ >= t["rooms"] or n_ < t["roofs"] and (t["lo"][2] > high_up or no[2] > 0.8)) and len(p) >= 8 and (n_, tuple(np.round(no, 2))) not in done:
					done.add((n_, tuple(np.round(no, 2))))
					if abs(no[2]) > 0.5 or free_before(t["planes"], p, no) > c["masses"]["spread_m"][0]:
						falls += soles(p, co, no, levels, c, (body.seed, n_, len(done)))
		mid = np.r_[q["plan"].mean(0) + o, 0]
		s, left, _ = (float(v[0]) for v in body.line.off(mid[:2]))
		q.update(s=s, side="left" if left > 0 else "right", m2=round(0.49 * sum(v["many"] for v in q["shown"]) + (max(0.0, body.area(q["plan"]) * 0.5) if q["last"] else 0)), lo=b0, hi=b1)
	for q in out:		# (what fell from a roof is one body, taken from every block it reaches: taken from one alone, the block that laps it stays as a board or a frame)
		q["cut_planes"] = [t["planes"] for t in falls if (t["lo"] < q["hi"]).all() and (t["hi"] > q["lo"]).all()]
	inside = lambda q: q["s"] < body.a["anchor_m"] - 14
	kept = [q for q in out if q["shown"] or (q["last"] and not inside(q))]
	behind = [q for q in out if not q["shown"] and not (q["last"] and not inside(q)) and any((q["lo"] < v["hi"]).all() and (q["hi"] > v["lo"]).all() for v in kept)]
	return kept + behind, rock, lo		# (what only the land touches is not made, but for what stands behind a face)


def free_before(planes, p, no):
	"""How wide what is open is before one of its sides (its spots p, metres, the middle one): a slab leaves by a gap it can go through. A cleft two metres wide whose sides both went back slab by slab was eleven square pits one behind another round its mouth."""
	off = np.array([(co - p) @ n for co, n in planes]).T
	way = np.array([-no @ n for _, n in planes])
	on = way > 1e-3
	return float(np.median((off[:, on] / way[on]).min(1))) if on.any() else 99.0


def soles(p, co, no, levels, c, key):
	"""What let go behind a side of what is open (by its spots), by the rock's own ladder and joints. A roof is the sole of a bed: flat, from joint to joint metres wide; where a slab let go it is up at the next bed, seldom two, and once in a great while a fresh hole is left where a small one fell. A wall is the same seen from its side: a panel
	from bed to bed, as wide as its joints say, gone back by one. Most of it is where it was: what is small is the breaks' work, at the edges alone. -> bodies."""
	luck_ = np.random.default_rng([int(abs(k)) for k in key])
	wide, k, out = c["masses"]["spread_m"], c["breaks"], []
	def joints(a, b):
		x = [a - 0.1 - luck_.uniform(0, 0.4) * wide[0]]
		while x[-1] < b - 0.5 * wide[0]:
			x.append(x[-1] + luck_.uniform(*wide))
		return x[:-1] + [max(x[-1], b + 0.1)] if len(x) > 1 else [a - 0.1, b + 0.1]
	def solid(planes, mid, r):
		out.append({"planes": [(np.asarray(co_, float), np.asarray(n, float) / np.linalg.norm(n)) for co_, n in planes], "lo": mid - r, "hi": mid + r})
	if no[2] > 0.8:
		u, v = (np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0)) for a in k["joints_deg"])
		z = float(p[:, 2].mean())
		over = [q for q in levels if z + 0.25 < q < z + 5.0]
		a, b = p @ u, p @ v
		xs, ys = joints(a.min(), a.max()), joints(b.min(), b.max())
		lx, ly = luck_.uniform(-0.14, 0.14, len(xs)), luck_.uniform(-0.14, 0.14, len(ys))		# (a joint is one plane for the slabs on both its sides: each closing on its own left a leaning board between two holes)
		for i, (x0, x1) in enumerate(zip(xs[:-1], xs[1:])):
			for j, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
				if not ((a > x0) & (a < x1) & (b > y0) & (b < y1)).any():
					continue
				luck = luck_.random()
				up = 0 if luck < 0.5 else 1 if luck < 0.9 else 2
				up = min(up, len(over))
				small = up == 0 and luck_.random() < 0.06
				if not up and not small:
					continue
				(xa, xb), (ya, yb) = (x0, x1), (y0, y1)
				if small:
					xa, ya = luck_.uniform(x0, x1 - 0.4 * (x1 - x0)), luck_.uniform(y0, y1 - 0.4 * (y1 - y0))
					xb, yb = xa + luck_.uniform(1.0, 1.8), ya + luck_.uniform(1.0, 1.8)
				top = over[up - 1] if up else z + luck_.uniform(0.25, 0.5)
				c_ = u @ v		# (the two sets are not quite square: a corner by its distances along both)
				spot = lambda x, y: ((x - c_ * y) * u + (y - c_ * x) * v) / (1 - c_ * c_)
				mid = spot((xa + xb) / 2, (ya + yb) / 2) + (0, 0, (z + top) / 2)
				lean = luck_.uniform(0, 0.22, 4) if small else np.array((lx[i + 1], -lx[i], ly[j + 1], -ly[j]))
				over_ = 0.0 if small else 0.04
				low_ = mid + (0, 0, z - mid[2])
				solid([(mid + (0, 0, top - mid[2]), (0, 0, 1)), (mid + (0, 0, z - 0.4 - mid[2]), (0, 0, -1)), (low_ + u * ((xb - xa) / 2 + over_), u + (0, 0, lean[0])), (low_ - u * ((xb - xa) / 2 + over_), -u + (0, 0, lean[1])), (low_ + v * ((yb - ya) / 2 + over_), v + (0, 0, lean[2])), (low_ - v * ((yb - ya) / 2 + over_), -v + (0, 0, lean[3]))],
					mid, np.r_[(np.abs(u) * (xb - xa) + np.abs(v) * (yb - ya))[:2] / 2 + 0.8, (top - z) / 2 + 0.6])
		return out
	if abs(no[2]) > 0.5:
		return out
	u = np.array((-no[1], no[0], 0.0))
	u /= np.linalg.norm(u)
	v, a, b = np.array((0, 0, 1.0)), p @ u, p[:, 2]
	rows = [b.min() - 0.1]
	for z in levels:		# (thin beds came down with the thick one over them)
		if z > rows[-1] + 2.2 and z < b.max() - 1.2:
			rows.append(z)
	rows.append(b.max() + 0.1)
	for z0, z1 in zip(rows[:-1], rows[1:]):
		xs = joints(a.min(), a.max())
		lx = luck_.uniform(-0.2, 0.2, len(xs))
		for i, (x0, x1) in enumerate(zip(xs[:-1], xs[1:])):
			deep = (0.0, 0.0, 0.0, 0.25, 0.5, 0.9)[luck_.integers(6)]
			if deep == 0:
				continue
			mid = u * (x0 + x1) / 2 + v * (z0 + z1) / 2
			mid = mid + no * ((co - mid) @ no)
			n2 = no + u * luck_.uniform(-0.16, 0.16) + v * luck_.uniform(-0.06, 0.1)
			t0, t1 = lx[i + 1], -lx[i]
			solid([(mid + no * deep, n2), (mid - no * 0.3, -no), (mid + u * ((x1 - x0) / 2 + 0.04), u + no * t0), (mid - u * ((x1 - x0) / 2 + 0.04), -u + no * t1), (mid + v * (z1 - z0) / 2, v), (mid - v * (z1 - z0) / 2, -v)], mid, np.abs(u) * (x1 - x0) / 2 + np.abs(v) * (z1 - z0) / 2 + np.abs(no) * (deep + 0.6) + 0.4)
	return out


def teeth(body, up, stand, gone, rock, low, folder):
	"""A seam is no straight upright line: at two or three beds of each storey the arch's bed runs on past the joint, over the storey's edge, a hand prouder than its skin. One block each, where the arch stands back beside that edge."""
	import glob
	import struct
	from arch_body import luck
	o, skins, out = up.z["o"], {}, []
	levels = sorted(float(body.across[1](q[0])) for q in body.run["rows"])
	def skin(piece):
		if piece not in skins:
			with open(os.path.join(folder, piece + ".glb"), "rb") as f:
				b = f.read()
			n = struct.unpack("<I", b[12:16])[0]
			j = json.loads(b[20:20 + n])
			a = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
			w = j["bufferViews"][a["bufferView"]]
			v = np.frombuffer(b, "<f4", a["count"] * 3, 28 + n + w.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3).astype(float)
			skins[piece] = v - (v.min(0) + v.max(0)) / 2
		return skins[piece]
	def solid(p):
		i = np.floor((p - low) / 0.5).astype(int)
		return bool(((i >= 0) & (i < rock.shape)).all() and rock[tuple(i)])
	have = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(folder, "*.glb"))}
	for number, q in enumerate(stand):
		spot = min(body.run["spots"], key=lambda v: np.hypot(*(np.array(v) - q["at"][:2])))
		if q["id"] in gone or q["high_m"] < 12 or q["piece"] not in have or np.hypot(*(np.array(spot) - q["at"][:2])) > 26:
			continue
		t, tip = math.radians(q["looks_deg"]), math.radians(q["lean_deg"])
		f, r = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))
		v = skin(q["piece"])
		size = np.array((q["wide_m"], q["high_m"])) / np.ptp(v, 0)[:2]
		v = v * np.array((*size, size[1]))
		d, z = v[:, 2] * math.cos(tip) - v[:, 1] * math.sin(tip), v[:, 1] * math.cos(tip) + v[:, 2] * math.sin(tip)
		at = np.array(q["at"]) + (0, 0, q["high_m"] / 2)
		w = 1 if (np.array(up.z["o"]) - q["at"][:2]) @ r[:2] > 0 else -1		# (the arch's side of it)
		a = w * v[:, 0]
		base = float(up.beds(np.array([at]))[0][2]) - at[2]
		last, why, bears = -9, [], True
		for i, (z0, z1) in enumerate(zip(levels[:-1], levels[1:])):
			on = (z + at[2] + base > z0) & (z + at[2] + base < z1)
			due = 0.8 < z1 - z0 < 4.0 and z0 > 2.5 and z0 - last >= 2.5 + 4 * luck(body.seed, "tooth", number, i)
			if on.sum() < 300 or z1 > at[2] + base + q["high_m"] / 2 - 1 or not (due or bears):
				continue
			edge = float(np.percentile(a[on & (d > np.percentile(d[on], 90) - 2.0)], 99))
			lap, wide = 0.5 + 0.5 * luck(body.seed, "lap", number, i), 0.9 + 1.7 * luck(body.seed, "reach", number, i)
			by = on & (a > edge - lap - 0.2)
			if by.sum() < 30:
				continue
			front = float(np.percentile(d[by], 98)) + 0.06 + 0.12 * luck(body.seed, "proud", number, i)
			mid = np.array([at + f * front + r * w * (edge + (wide - lap) / 2)])
			mid = np.r_[mid[0, :2] - o, (z0 + z1) / 2]
			beyond = mid + r * w * (wide + lap) / 2 * 0.6
			back = next((x for x in np.arange(0.2, 11.0, 0.2) if solid(beyond - f * x)), None)
			why.append((round(z0, 1), None if back is None else round(float(back), 1)))
			corner = back is not None and back > 4.0		# (a corner that goes in: what is left there stands on the ground, bed on bed, each as wide as it broke; with nothing under it no block hangs out that far)
			low_ = last < -8		# (the lowest one: it goes down to the sea's floor)
			bears = corner and bears and (z0 < 4.0 if low_ else last > z0 - 0.5)
			if corner and not bears or not corner and not due:
				continue
			if back is None or back < 0.25:		# (nothing behind to hold it, or the arch is as far out as the storey: no step to hide)
				continue
			last = z1
			half, deep = (wide + lap) / 2, back + 2.2
			turn = 0.2 * (luck(body.seed, "tooth turn", number, i) - 0.5)
			n1, n2 = f + r * turn + (0, 0, 0.05), r * w + f * (0.25 + turn)
			planes = [(mid, n1), (mid - f * deep, -f), (mid + r * w * half, n2), (mid - r * w * half, -r * w + f * 0.3), (np.r_[mid[:2], z1], np.array((0, 0, 1.0)) + f * 0.08), (np.r_[mid[:2], -9.0 if corner and low_ else z0 - 0.05 - 0.3 * corner], np.array((0, 0, -1.0)))]
			planes = [(c2, n / np.linalg.norm(n)) for c2, n in planes]
			plan = np.array([(mid + r * w * x * (half + 0.3) - f * y)[:2] for x, y in ((-1, deep), (1, deep), (1, -0.2), (-1, -0.2))])
			if body.area(np.r_[plan]) and np.cross(np.r_[plan[1] - plan[0], 0], np.r_[plan[2] - plan[1], 0])[2] < 0:
				plan = plan[::-1]
			box = lambda *ps: {"lo": np.min(ps, 0) - 0.3, "hi": np.max(ps, 0) + 0.3}
			h = np.array((0, 0, (z1 - z0) / 2))
			shown = [{"co": mid, "no": planes[0][1], "calm": 0.0, "many": 8, **box(mid - r * half - h, mid + r * half + h)}, {"co": planes[2][0], "no": planes[2][1], "calm": 0.0, "many": 4, **box(planes[2][0] - h, planes[2][0] + h - f * back)}]
			b0, b1 = np.r_[plan.min(0), planes[5][0][2] - 0.1], np.r_[plan.max(0), z1 + 0.2]
			s_, left, _ = (float(x[0]) for x in body.line.off((mid[:2] + o)[None]))
			out.append({"planes": planes, "shown": shown, "plan": plan, "z": (float(planes[5][0][2]), z1), "band": 90, "face": number * 100 + i, "last": False, "cuts": [], "cut_planes": [], "s": s_, "side": "left" if left > 0 else "right", "m2": round(6 * half), "lo": b0, "hi": b1, "tooth": (mid + np.r_[o, 0]).round(1).tolist()})
		print("a seam's storey", q["id"], "its beds and how far the arch stands behind there:", why)
	return out


def composed(c, m):
	"""(blocks, taken, Raised, the ladder of each side, the body)."""
	import arch_body as B
	a = m["body"]
	path = lambda w: places.under("DATA", w)
	with open(path(a["zone"]), encoding="utf-8") as f:
		front = json.load(f)["front"]
	ask = next(k for k in front["arches"] if k["id"] == a["arch"])
	ground = B.Drawn(np.load(path(a["ground"]))["height_cm"] / 100.0, a["corner"])
	with open(os.path.join(places.said("MASSES"), a["beside"] + ".json"), encoding="utf-8") as f:
		family = {**json.load(f), "ladder": c["ladder"], "masses": c["masses"]}
	stand = B.laid(path(a["storeys"]), a["laid"], B.sizes_of(path(a["pieces"])))
	body, said = B.made(ground, front, ask, stand, family)
	if body is None:
		sys.exit("REFUSED: " + "; ".join(said["refused"]))
	body.made = body.beds()
	body.area = lambda q: abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])) / 2
	with np.load(path(a["mass"])[:-5] + ".npz") as z:
		up = Raised({**raising(B, body), "down": z["down"]})
	with open(path(a["mass"]), encoding="utf-8") as f:
		mass = json.load(f)
	if abs(mass["top_m"] - round(body.top, 1)) > 0.05 or mass["request"] != json.loads(json.dumps(ask)):
		sys.exit("the mass %s is not made from this request: make it again (arch_body.py)" % a["mass"])
	body.beside = []		# (the walls that stay stand before what of it nobody sees: a box in the middle of each)
	for q in stand:
		if q["id"] not in mass["give_way"] and q["high_m"] > 20:
			t = math.radians(q["looks_deg"])
			f, r_, x = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0)), q["wide_m"] / 2 - 2.0
			body.beside.append(np.array([np.r_[q["at"][:2], q["at"][2] + z] + f * y * 4 + r_ * w * x for w in (-1, 1) for y in (-1, 1) for z in (1.0, q["high_m"] - 2.0)]))
	taken, events = [], len(body.scars())
	great = len(body.opening()), len(body.cleft())
	for n, q in enumerate(mass["taken_solids"]):
		q = up.beds(np.array(q))
		planes, spots = planes_of(q), []
		for co, no in planes:		# (spots of each of its sides, 0.7 m apart)
			on = np.abs((q - co) @ no) < 0.05
			p = q[on]
			mid = p.mean(0)
			u = np.cross(no, (0.31, 0.2, 0.93))
			u /= np.linalg.norm(u)
			v = np.cross(no, u)
			x, y = (p - mid) @ u, (p - mid) @ v
			g = np.stack(np.meshgrid(np.arange(x.min(), x.max() + 0.1, 0.7), np.arange(y.min(), y.max() + 0.1, 0.7)), -1).reshape(-1, 2)
			g = mid + g[:, :1] * u + g[:, 1:] * v
			spots.append(g[np.all([(g - c2) @ n2 < 0.02 for c2, n2 in planes], 0)])
		calm = 0.75 if sum(great) <= n < sum(great) + events else 0.0		# (a great plane a fall left is calm)
		taken.append({"planes": planes, "spots": spots, "lo": q.min(0), "hi": q.max(0), "calm": calm, "roofs": great[0], "rooms": sum(great) + events})
	blocks, rock, low = blocked(B, body, up, taken, c)
	more = teeth(body, up, stand, mass["give_way"], rock, low, path(a["skins"]))
	print("the seams step at", [(q["side"], *q["tooth"]) for q in more])
	blocks += more
	# the ladder: each bed between two levels of the beds' space, and what the storeys of each seam say of it
	def like(out):
		r = min(family["ladder"], key=lambda r: abs(r[2] - out) + (0.001 if r[3] < 90 and abs(out) < 0.06 else 0))
		return [r[3], r[4]]
	z_ = body.across[1]
	rows = [[z_(q[0]), z_(q[1]), q[4], q[5], *like(q[4]), *like(q[5])] for q in body.run["rows"]]
	hair = []
	for side in (0, 1):
		n = [(q[2 * side], z_(q[0])) for q in body.run["rows"]] + [(body.run["rows"][-1][2 * side + 1], z_(body.run["rows"][-1][1]))]
		hair.append(sorted(float(np.interp(e["head"] - e.get("tall", 1.0) * h, [v[0] for v in n], [v[1] for v in n])) for e in body.run["beside"][side] for h in c["weather"]["hair_m"] if e["head"] - e.get("tall", 1.0) * h > 3))
	for number, q in enumerate(blocks):
		q["number"] = number + 1
		q["part"] = next((p["name"] for p in m["parts"] if "along" in p and p.get("side", "both") in ("both", q["side"]) and p["along"][0] <= q["s"] < p["along"][1] and p["up"][0] <= (q["z"][0] + q["z"][1]) / 2 < p["up"][1]), None)
	far = lambda xy: float(np.clip((xy + up.z["o"] - up.z["first"]) @ up.z["way"], 0, 1))
	for q in blocks:
		q["t"] = far(q["plan"].mean(0))
	return blocks, taken, up, rows, hair, body, rock, low


def prepared(c, m, stem):
	"""Out of Blender: the part's blocks as planes (<stem>.in.json, .up.npz), and what stands round it for the tests (.rest.pickle)."""
	blocks, taken, up, rows, hair, body, rock, low = composed(c, m)
	part = m["piece"]["name"]
	mine = [q for q in blocks if q["part"] == part]
	lo, hi = np.min([q["lo"] for q in mine], 0) - 2.5, np.max([q["hi"] for q in mine], 0) + 2.5
	near = [q for q in blocks if q["part"] != part and (q["lo"] < hi).all() and (q["hi"] > lo).all() and any((q["lo"] < v["hi"] + 1.0).all() and (q["hi"] > v["lo"] - 1.0).all() for v in mine)]
	plain = lambda q: q.tolist() if isinstance(q, np.ndarray) else [plain(v) for v in q] if isinstance(q, (list, tuple)) else {k: plain(v) for k, v in q.items()} if isinstance(q, dict) else q.item() if isinstance(q, np.generic) else q
	used = sorted({n for q in mine + near for n in q["cuts"]})
	some = lambda qs: [{k: v for k, v in q.items() if k != "plan"} for q in qs]
	with open(stem + ".in.json", "w", encoding="utf-8", newline="\n") as f:
		json.dump(plain({"seed": body.seed, "top": body.top, "foot": body.foot, "legs": body.plan["legs"], "blocks": some(mine), "near": some(near), "beside": [up.beds(v) for v in body.beside if np.abs(v[:, :2].mean(0) - up.z["o"] - (lo + hi)[:2] / 2).max() < 60],
			"taken": {str(n): {"planes": taken[n]["planes"], "calm": taken[n]["calm"]} for n in used}, "rows": rows, "hair": hair, "spots": [np.array(v) - up.z["o"] for v in body.run["spots"]]}), f)
	np.savez(stem + ".up.npz", **up.z)
	with open(stem + ".rest.pickle", "wb") as f:
		pickle.dump({"others": [{w: q[w] for w in ("lo", "hi", "plan")} for q in blocks if q["part"] != part], "rock": rock, "low": low, "up": up.z}, f)


def rest_of(d):
	"""For the tests: the rest of the mass stands round a part as it was before its breaks, and the land behind and under it."""
	from matplotlib.path import Path
	up, rock, low = Raised(d["up"]), d["rock"], d["low"]
	def rest(lo, n, cell):
		on_, (X, Y) = np.zeros(n, bool), np.meshgrid(*[lo[k] + (np.arange(n[k]) + 0.5) * cell for k in (0, 1)], indexing="ij")
		for q in d["others"]:
			a, b = np.floor((q["lo"] - lo) / cell).astype(int).clip(0), np.ceil((q["hi"] - lo) / cell).astype(int).clip(None, n)
			if (b > a).all():
				on = Path(q["plan"]).contains_points(np.c_[X[a[0]:b[0], a[1]:b[1]].ravel(), Y[a[0]:b[0], a[1]:b[1]].ravel()]).reshape(b[0] - a[0], b[1] - a[1])
				on_[a[0]:b[0], a[1]:b[1], a[2]:b[2]] |= on[:, :, None]
		on_ &= rock[np.ix_(*[np.floor((lo[k] + (np.arange(n[k]) + 0.5) * cell - low[k]) / 0.5).astype(int).clip(0, rock.shape[k] - 1) for k in range(3)])]
		q = np.c_[X.ravel(), Y.ravel()] + up.z["o"]
		land = up.grid("down", q)
		for _ in range(3):
			land = up.grid("down", q) - up.climbs(land, q)
		return on_ | ((lo[2] + (np.arange(n[2]) + 0.5) * cell)[None, None] < land.reshape(X.shape)[:, :, None])
	return rest, up.world


def standing(stem, out, name, q):
	"""Beside a part that is written: where its origin stands, and its skin in the world, for eyes and tests."""
	with np.load(stem + ".up.npz") as z:
		o = z["o"]
	np.savez(os.path.join(out, name + ".npz"), at=q["at"] + np.r_[o, 0], tri=q["tri"], bed_at=q["solid"])
	return {"stands_at": [float(o[0]), float(o[1]), 0.0]}


def main():
	import hew
	p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	p.add_argument("rock"); p.add_argument("mass")
	o = p.parse_args()
	(_, c, m), *_ = hew.asked(o.rock, o.mass)[0]
	c["breaks"].setdefault("seams_m", [])
	blocks = composed(c, m)[0]
	for name in [*(q["name"] for q in m["parts"]), None]:
		mine = [q for q in blocks if q["part"] == name]
		if mine:
			print("%-14s %3d blocks, %6d m2 seen, along %5.1f to %5.1f, up %5.1f to %5.1f" % (name, len(mine), sum(q["m2"] for q in mine), min(q["s"] for q in mine), max(q["s"] for q in mine), min(q["z"][0] for q in mine), max(q["z"][1] for q in mine)))


# ---------------------------------------------------------------- 2 in Blender: planes to solids

def here(rows, hair, high, t):
	"""The ladder of a place, metres under the head, from the two seams': by a seam it is that wall's own, on the way each bed goes from what the one says to what the other does."""
	t = float(step(0.12, 0.88, t))
	out = []
	for lo, hi, n0, s0, l0, f0, l1, f1 in rows:
		far = n0 * (1 - t) + s0 * t
		long_, fell = (l0, f0) if t < 0.5 else (l1, f1)
		if out and abs(out[-1][2] - far) < 0.05:
			out[-1][0] = high - hi
			continue
		out.append([high - hi, high - lo, far, long_, fell])
	return out, [high - z for z in hair[int(t > 0.5)]]


def mass_of(c, m, stem):
	"""One part, as rock_engine.py asks for it. The rock's ladder is told to the engine as it lies here, between the two seams."""
	import rock_steps as S
	from stone_relief import F, tell
	with open(stem + ".in.json", encoding="utf-8") as f:
		j = json.load(f)
	with np.load(stem + ".up.npz") as z:
		up = Raised(z)
	D, k, w = j["top"], c["masses"], m["piece"].get("tris_m2") or c["tris_m2"]
	c["ladder"], hair = here(j["rows"], j["hair"], D, float(np.mean([q["t"] for q in j["blocks"]])))
	c["breaks"]["seams_m"] = c["weather"]["hair_m"] = hair
	c["breaks"]["levels_m"] = sorted({round(q[1], 3) for q in c["ladder"]})
	vec = lambda ps: [(np.array(co, float), np.array(no, float)) for co, no in ps]
	blocks, missed, had = [], [], {}
	for guest, some in ((False, j["blocks"]), (True, j["near"])):
		for q in some:
			off = (np.array(q["lo"]) + q["hi"]) / 2
			shifted = lambda ps: [(co - off, no) for co, no in vec(ps)]
			cuts = [S.deeper({"planes": shifted(j["taken"][str(n)]["planes"]), "fresh": 0.25 if j["taken"][str(n)]["calm"] else 0.0}, (np.array(q["lo"], float) - 0.1, np.array(q["hi"], float) + 0.1), had.setdefault(n, []), c["breaks"]["set_back_m"]) for n in q["cuts"]] + [{"planes": shifted(p), "fresh": 0.0} for p in q["cut_planes"]]
			got, cuts, off_m3 = S.hewn_true(shifted(q["planes"]), cuts, k["cell_m"] if q["shown"] or q["last"] else 2.5, 60.0, q["number"])
			missed.append((round(float(off_m3 or 0.0), 1), q["number"]))
			if got is None or len(got[1]) < 4:
				continue
			at, tri, fresh = got
			young = 0.4 * (np.random.default_rng(q["number"] * 7 + j["seed"]).random() < k["young"])
			lad, hair = here(j["rows"], j["hair"], D, q["t"])
			blocks.append({"at": at + off, "tri": tri, "fresh": np.maximum(fresh, young).astype(F), "seed": q["number"], "name": "mass", "bed": 0.0, "guest": guest, "hewn": (shifted(q["planes"]), cuts, young, np.eye(3), off),
				"faces": [{**{w_: np.array(v[w_], float) for w_ in ("co", "no", "lo", "hi")}, "high": D, "calm": v["calm"], "ladder": lad, "hair": hair} for v in q["shown"] if abs(v["no"][2]) < 0.6]})
	tell("cuts the engine left out, m3 and block, the worst:", sorted(missed)[-3:])
	blocks = S.freed([b for b in blocks if not b["guest"]], k) + [b for b in blocks if b["guest"]]
	g, z = up.z["down"], up.z		# (the land, over what it hides)
	i, e = np.arange(g.size).reshape(g.shape), np.indices(g.shape).reshape(2, -1).T + z["corner"]
	q = np.stack((i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]), -1).reshape(-1, 4)
	land = up.beds(np.c_[e, g.ravel()]), np.concatenate((q[:, [0, 1, 2]], q[:, [0, 2, 3]]))
	box = np.array(((0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (1, 5, 7), (1, 7, 3), (0, 2, 6), (0, 6, 4)))
	hides = np.concatenate([land[0], *[np.array(v) for v in j["beside"]]]), np.concatenate([land[1], *[box + len(land[0]) + 8 * i for i in range(len(j["beside"]))]])
	ways = [(math.cos(t), math.sin(t), b) for b, n in ((0.1, 10), (0.8, 6), (-0.6, 8), (-2.0, 6)) for t in np.arange(n) * 2 * math.pi / n + b] + [(0, 0, -1), (0, 0, 1)]
	stand = np.concatenate([land[0] * (1, 1, 0) + np.maximum(land[0], 0) * (0, 0, 1), np.c_[e[z["edge"].ravel() > 0.5] - z["o"], np.full(int((z["edge"] > 0.5).sum()), D)]])		# (the ground, the water a boat is on, the back that is walked)
	beside = np.array([(*v, h) for v in j["spots"] for h in np.arange(0, D, 2.0)])
	low = min(float(b["at"][:, 2].min()) for b in blocks if not b["guest"])
	return {"blocks": blocks, "piece": {"name": m["piece"]["name"], "seed": 9000 + j["seed"], "high_m": D, "wide_m": 1e4, "loose": True, "turn_deg": 1e-6}, "eyes": {"ways": ways, "land": hides}, "stand": stand, "reach": j["legs"]["reach_m"] if j["legs"] else 0.0,
		"space": Raised({**up.z, "deep": np.array((j["foot"] + 0.6) / (min(low, -1.0) + 0.6))}), "weight": {**w, "near_m": 10.0, "beside": beside}}


if __name__ == "__main__":
	main()
