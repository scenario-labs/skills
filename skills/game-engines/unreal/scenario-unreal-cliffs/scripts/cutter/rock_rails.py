"""NO CARD AND NO RAIL IN A WALL, asked of its closed masses before anything finer is cut. Called by rock_steps.massed; in Blender (its rays), numpy alone.

faced	A mass was a few planes from its head to its foot: lit from the side, cut card. A true face lost its slabs bed by bed: each run of beds stands at its own depth, turned by a few degrees; a slab went from one joint to a flaw in the middle of the face, not always the whole width; what fell yesterday is flat, the rest pitted (its "fresh").
unruled	The side of a mass that stands out was one plane from head to foot: a rail, black where the sun left it (20 m straight). So the wall is looked at from before it by the very measure that will refuse it (ruled.lines), and every line past "asks_m", and no other, loses a wedge near its middle, its foot on a bed (ruled.wedge), and a flake or two beside it. Again until none is left, or "rounds".
	Never a run of beds set back between two levels: every arris so broken, level above, level under, upright behind, was a battlement, teeth of one size from foot to brow.

The rock's words, in `masses`:
	"faces": {"run_m": heights a run may have, one is drawn, "share": how many runs lost a slab, "in_m": [from, to] how deep, most of them thin, "turn_deg", "whole": how many of them over the whole width, "wide_m": no narrower mass, "aslant": [from, to] how far a slab's two ends lean, metres aside a metre up, both one way}
	"rails": {"asks_m": the longest straight edge let stand here, "high_m": [from, to] how high a wedge, many small and few large, "flake_m": the same of what went with it, "beside": how many of those at most, "in_m": how far into the face at most, "young": how many are pale, fallen yesterday, "rounds"}"""
import math

import numpy as np

from ruled import CELL, END_M, lines, sized, wedge
from stone_relief import F, tell

UP = 0.1		# (metres between two rows of looks)


def looks(out):
	"""(look: a ray from before the wall at x, z: (depth, whose)), of the masses as they stand."""
	from mathutils import Vector
	from mathutils.bvhtree import BVHTree
	base = np.cumsum([0] + [len(o["at"]) for o in out])
	tree = BVHTree.FromPolygons(np.concatenate([o["at"] for o in out]).tolist(), np.concatenate([o["tri"] + n for o, n in zip(out, base)]).tolist())
	whose, way = np.repeat(np.arange(len(out)), [len(o["tri"]) for o in out]), Vector((0, 1, 0))
	def look(x, z):
		at, _, face, _ = tree.ray_cast(Vector((float(x), -60.0, float(z))), way)
		return (at.y, int(whose[face])) if at is not None else (np.nan, -1)
	return look


def again(out, new, k, seed):
	"""The masses that lost more, hewn again from their planes and all their cuts."""
	from rock_steps import hewn_whole
	for i, some in new.items():
		planes, cut, young, way, off = out[i]["hewn"]
		got = hewn_whole(planes, cut + some, k["cell_m"], seed + i)
		if got is not None and len(got[1]) > 3:
			out[i].update(at=got[0], tri=got[1], fresh=np.maximum(got[2], young).astype(F), hewn=(planes, cut + some, young, way, off))
	return len(new)


def runs(c, own, D, head, low, heights, thin=(0.5, 1.9)):
	"""The levels a mass parts at, metres under the head, no run of them higher than drawn."""
	from rock_steps import levels_of
	lv = levels_of(c, own, D - head, D - low, thin)
	some = [lv[0]]
	for v in lv[1:-1]:
		if v - some[-1] > own.choice(heights):
			some.append(v)
	return [*some, lv[-1]]


def faced(out, p, c, k):
	f, D, own, look = k["faces"], p["high_m"], np.random.default_rng(p["seed"] + 151), looks(out)
	new, told = {}, []
	for i, o in enumerate(out):
		x0, x1, head, low = o.get("sides", (0, 0, 0, 0))
		low = max(low, -0.8)
		if x1 - x0 < f["wide_m"] or head - low < 1.5:
			continue
		for d0, d1 in zip(*(lambda v: (v[:-1], v[1:]))(runs(c, own, D, head, low, f["run_m"]))):
			if d1 - d0 < 0.4 or own.random() > f["share"]:
				continue
			a, b = x0, x1
			if own.random() > f["whole"]:
				at = x0 + own.uniform(0.25, 0.78) * (x1 - x0)
				a, b = ((x0, at), (at, x1))[int(own.random() < 0.5)]
			z = D - (d0 + d1) / 2
			seen = [(x, *look(x, z + h)) for x in np.linspace(a + 0.25, b - 0.25, 5) for h in (-0.25 * (d1 - d0), 0.25 * (d1 - d0))]
			seen = np.array([(x, y) for x, y, w in seen if w == i])
			if len(seen) < 5:
				continue
			lean, here = np.polyfit(seen[:, 0], seen[:, 1], 1)
			if abs(lean) > 0.9:
				continue
			lo, hi = f["in_m"]
			in_ = lo * (hi / lo) ** own.random()
			flat = lambda much, half: float(np.clip(much, -0.6 * in_ / half, 0.6 * in_ / half))		# (a slab ends on a break: turned more than it is thick it ran out to a point, and the face was full of spears)
			turn = flat(math.tan(math.radians(own.uniform(-1, 1) * f["turn_deg"])), (b - a) / 2)
			xm, zm, way = (a + b) / 2, z, own.choice((-1, 1)) * own.uniform(*f["aslant"], 2)		# (its two ends lean one way: a scar, never a frame)
			at_ = lean * xm + here + in_
			new.setdefault(i, []).append({"fresh": float(own.choice((0.0, 0.0, 0.15, 0.55))) * own.uniform(0.7, 1.0), "x": (a - 1, b + 1), "z": (D - d1, D - d0), "deep": in_, "planes": [((xm, at_, zm), (-(lean + turn), 1, flat(own.uniform(-0.05, 0.07), (d1 - d0) / 2))),
				((xm, at_, D - d0 + 0.02), (own.uniform(-0.03, 0.03) if own.random() < 0.5 else own.uniform(-0.5, 0.5), own.uniform(-0.05, 0.12), 1)), ((xm, at_, D - d1 - 0.02), (own.uniform(-0.04, 0.04), -own.uniform(0.0, 0.3), -1)),
				((a - (0.6 if a == x0 else 0.0), at_, zm), (-1, -own.uniform(0.0, 1.1), way[0])), ((b + (0.6 if b == x1 else 0.0), at_, zm), (1, -own.uniform(0.0, 1.1), -way[1]))]})
			told.append(in_)
	again(out, new, k, p["seed"] + 300)
	tell("slabs its faces lost, run by run:", {"masses": len(new), "slabs": len(told), "in_m": [round(float(q), 2) for q in np.percentile(told or [0], (10, 50, 90))]})


def wedged(own, seen, edge, side, here, deep, foot, sets):
	"""The wedge as planes of a cutter for hewn: its breaks go in by the rock's own upright joints, or between them, opening to who stands in front; as deep as the arris stands out."""
	planes, room = [((edge, here + deep + own.uniform(0.04, 0.14), foot), (side * own.uniform(-0.1, 0.25), 1, own.uniform(-0.2, 0.2))), ((edge + side * 1.2, here, foot), (side, 0, 0))], -seen[:, 0].min()
	for (u0, w0), (u1, w1) in zip(seen, seen[1:]):
		no = np.array((w1 - w0, u0 - u1)) / math.hypot(w1 - w0, u0 - u1)
		no = no if (seen.mean(0) - (u0, w0)) @ no < 0 else -no
		if abs(no[0]) < 0.15:		# (the bed)
			planes.append(((edge + side * u0, here, foot + w0 + 0.02 * np.sign(no[1])), (side * no[0], own.uniform(-0.08, 0.08), no[1])))
			continue
		along = own.choice(sets) + own.normal(0, 0.12) if own.random() < 0.5 else own.uniform(0.15, 0.9)
		planes.append(((edge + side * u0, here, foot + w0), (side * no[0], -float(np.clip(abs(along), 0.0, 0.55 * room / max(deep, 0.3))) * abs(no[0]), no[1])))
	return {"x": (edge - 7, edge + 7), "z": (foot + seen[:, 1].min(), foot + seen[:, 1].max()), "deep": 1.0, "planes": planes}


def slopes(q, y, xs, zs):
	"""Whether a line is told across a side that opens to the front: no arris is there, its depth changes as much at every cell. Struck, a slope was pecked with triangles from foot to brow; the weather breaks it."""
	z = np.arange(len(zs))[(zs > q["foot_m"]) & (zs < q["foot_m"] + q["long_m"])]
	i = np.clip(np.searchsorted(xs, q["at_m"] + q["leans"] * (zs[z] - q["foot_m"] - q["long_m"] / 2)), 5, len(xs) - 6)
	near, far = (np.max([np.abs(y[i + a + s, z] - y[i + a - s, z]) for a in (-1, 0, 1)], 0) for s in (1, 3))
	return np.nanmedian(near / np.maximum(far, 1e-3)) < 0.55 and np.nanmedian(near) < 1.4 * 2 * CELL		# (steeper than that a side reads as an edge, however it opens)


def slits(out, p, k, roof_m=1.2, in_m=0.8):
	"""[from, to, where its back should stand, its roof]: what is open at the ground under a roof lower than roof_m, in_m deeper than the wall over it: a slit, not a hollow. A hollow the piece asks for is left."""
	W, look, found, run = p["wide_m"], looks(out), [], []
	asked = [(q["at_m"] - q["wide_m"] / 2 - 1.0, q["at_m"] + q["wide_m"] / 2 + 1.0) for q in p.get("hollows", ()) if q.get("wide_m")]
	xs, up = np.arange(-W / 2 + 0.6, W / 2 - 0.6, 0.2), np.arange(-0.5, roof_m + 0.31, 0.1)
	for x in [*xs, None]:
		here = None
		if x is not None and not any(a < x < b for a, b in asked):
			y = np.array([look(x, z)[0] for z in up])
			over = np.nanmin(y[-4:]) if np.isfinite(y[-4:]).any() else np.nan
			open_ = np.flatnonzero(~(y[:-4] < over + in_m))
			if np.isfinite(over) and over < k["back_m"] - 0.3 and len(open_):
				here = (x, over, up[open_[-1]] + 0.1)
		if here:
			run.append(here)
		elif run:
			if len(run) > 2:
				q = np.array(run)
				found.append((q[0, 0], q[-1, 0], float(np.median(q[:, 1])) + 0.45, float(q[:, 2].max())))
			run = []
	tell("slits at its foot, shut:", [[round(float(v), 2) for v in q] for q in found])
	return found


def unruled(out, p, c, k):
	r, W, D, own = k["rails"], p["wide_m"], p["high_m"], np.random.default_rng(p["seed"] + 171 + 1000 * p.get("rails_turn", 0))
	reach = W / 2 - END_M if p.get("wings") else W / 2 + 1.8		# (with no wings its two ends are broken as the rest: who stands beside may stand further in)
	old, xs, zs, said = [], np.arange(-W / 2 - 2.4, W / 2 + 2.4, CELL) + 0.007, np.arange(0.15, D - 0.05, UP), []
	beds = [D - v for v in sorted({float(v) for e in c.get("ladder", ()) for v in e[:2]} | set(c["masses"].get("joints_m", ())))]
	sets = [abs(math.tan(math.radians(a))) for a in c["breaks"].get("joints_deg", (0.0, 90.0)) if abs(a) < 60] or [0.1]		# (the joints that part a face from its side)
	for turn in range(r["rounds"]):
		look = looks(out)
		seen = [[look(x, z) for z in zs] for x in xs]
		y, who = np.array([[q[0] for q in row] for row in seen]), np.array([[q[1] for q in row] for row in seen])
		got = [q for q in lines(y, xs, zs, r["asks_m"]) if abs(q["at_m"]) < reach and q["long_m"] > r["asks_m"] * (1.0 if abs(q["at_m"]) < W / 2 - END_M else 1.5) and not slopes(q, y, xs, zs)]		# (its ends: a neighbour covers most of them)
		said.append([len(got), got[0]["long_m"] if got else 0.0])
		if not got:
			break
		new, done = {}, []
		for q in got:
			middle = q["foot_m"] + q["long_m"] / 2
			if any(abs(q["at_m"] - a) < 2.0 and abs(middle - m) < (q["long_m"] + l) / 2 for a, m, l in done):
				continue		# (lines side by side are steps of one side: the longest is broken, and what is left of the others is asked again. All at once, one end of a wall was struck 88 times and was gravel)
			done.append((q["at_m"], middle, q["long_m"]))
			many, side = max(1, int(math.ceil(q["long_m"] / (0.9 * r["asks_m"]))) - 1), q["side"]
			for n in range(many):
				high = sized(own, *r["high_m"])
				z = q["foot_m"] + q["long_m"] * (n + 1) / (many + 1) + own.uniform(-0.8, 0.8) - high / 2
				foot = min(beds, key=lambda v: abs(v - z))
				foot = foot if abs(foot - z) < 0.9 else z
				for m in range(1 + int(own.integers(0, r["beside"] + 1))):		# (the wedge, then what went with it: smaller, near it, at no bed)
					if m:
						foot, high = foot + own.uniform(-1.6, 2.0), sized(own, *r["flake_m"])
					edge = q["at_m"] + q["leans"] * (foot + high / 2 - middle)
					i, j = int(np.clip(np.searchsorted(xs, edge), 12, len(xs) - 13)), int(np.clip(np.searchsorted(zs, foot + high / 2), 0, len(zs) - 1))
					rows = slice(max(j - int(0.3 * high / UP), 0), j + int(0.3 * high / UP) + 1)
					here, there = (float(np.nanmedian(y[i + s * side - 1:i + s * side + 2, rows])) for s in (-4, 5))
					if not np.isfinite(here):
						continue
					free = not np.isfinite(there) and not m		# (nothing stands beyond: it goes through all that is behind, else the same line stands again a mass further in, turn after turn)
					deep = 14.0 if free else max((there if np.isfinite(there) else here + 1.5) - here, 0.15)
					if m and deep < 0.1 + 0.3 * high:
						continue
					if sum(abs(edge - a) < 0.7 and foot < b and foot + high > f for a, f, b in old) > 1:		# (twice broken: once more is gravel)
						continue
					old.append((edge, foot, foot + high))
					seen = wedge(own, high, r["in_m"])
					cut = wedged(own, seen, edge, side, here, deep if not m or deep < 0.6 else min(deep, high * own.uniform(0.4, 1.0)), foot, sets)
					hit = 0
					cut["fresh"] = own.uniform(0.45, 0.9) if own.random() < r["young"] else 0.2 * own.random()
					in_ = -seen[:, 0].min()
					cells = who[max(i - int(in_ / CELL), 0):i + 1, rows] if side > 0 else who[i:i + int(in_ / CELL) + 1, rows]		# (whose arris it is: the neighbour behind it lost nothing)
					for w in [w for w, o in enumerate(out) if o["at"][:, 0].min() < edge + in_ and o["at"][:, 0].max() > edge - in_] if free else np.unique(cells[cells >= 0]):
						if "hewn" in out[w] and out[w].get("sides"):
							new.setdefault(int(w), []).append({**cut, "planes": [(np.array(co) + 0.07 * hit * np.array(no) / np.linalg.norm(no), no) for co, no in cut["planes"]]})		# (it steps from one mass to the next: never one plane of two)
							hit += 1
		again(out, new, k, p["seed"] + 400 + 50 * turn)
	tell("straight edges past %.1f m, turn by turn [how many, the longest]:" % r["asks_m"], said)
