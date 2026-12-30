"""NO HOLLOW BETWEEN STONES THAT KEEPS A WALKER: what is laid is flooded from its edges, on foot and by any fall; a place reached that does not lead back is a trap, and is filled with stones to a step under its lowest rim, then asked again.

	python traps.py <plan.json | marks.json> <folder of the GLBs> <traps.json> --ground <height.npy | png> <table.json> [--middle a,b] [--slope 45] [--step 0.5] [--radius 0.34] [--cache <folder>]
	(system Python: numpy, scipy; 5 to 20 s a hectare at a quarter of a metre a cell. The list, the pivots and the ground: as seats.py takes them. wall_line.py asks it of each plan, its scree included, and lays the filling)

WRITES		"traps" [{"at": [x, y, z], "m2", "deep_m": from its floor to its lowest rim, "to_m": the height it is filled to}], "fill" [{"at": [x, y, z of its head], "size_m"}], "left": how many the filling leaves. One deeper than FILL_M and wider than CHOKE_M is no work for stones: it is named ("deep") and left, for the ground to be raised there or a block laid
THE RULES	From a cell to the next he climbs what is no steeper than slope, or one step onto ground that is not steep itself; he falls from any height. A gap narrower than his body holds nobody. The edges of what is read are the way out: give
			a ground that goes a few metres past the last stone. What is under a roof is not seen: the ground is known by its top."""
import argparse
import json
import math
import os
import sys
import tempfile
import time

import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order

CELL = 0.25
FILL_M = 3.0		# (chosen)
CHOKE_M = 4.0		# (a chimney no wider than this, by the largest round it holds, is choked at any depth: a fallen block of that size jams in it. Chosen: the size of the largest block a wall in beds of 1 to 3 m drops)
BODY = {"slope_deg": 45.0, "step_m": 0.5, "radius_m": 0.34}
WAYS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


class Top:
	"""The highest thing over each cell: the ground, then what is laid on it."""
	def __init__(self, low, high, ground):
		self.low = np.asarray(low, float)
		self.h = np.zeros(np.ceil((np.asarray(high, float) - low) / CELL).astype(int) + 1)
		i, j = np.indices(self.h.shape)
		self.h[:] = ground.z(np.stack((i, j), -1).reshape(-1, 2) * CELL + self.low).reshape(self.h.shape)

	def lay(self, p):
		q = np.round((p[:, :2] - self.low) / CELL).astype(int)
		on = ((q >= 0) & (q < self.h.shape)).all(1)
		np.maximum.at(self.h, (q[on, 0], q[on, 1]), p[on, 2])


def disc(radius):
	k = max(1, int(round(radius / CELL)))
	i, j = np.indices((2 * k + 1, 2 * k + 1)) - k
	return i * i + j * j <= k * k + 1


def held(h, body):
	"""The cells one gets to from the edges and cannot leave by them, and the surface a body really stands on."""
	h = nd.grey_closing(h, footprint=disc(body["radius_m"]), mode="nearest")
	n, number = h.size, np.arange(h.size).reshape(h.shape)
	rise = math.tan(math.radians(body["slope_deg"]))
	wide = np.pad(h, 2, mode="edge")
	at = lambda i, j: wide[2 + i:2 + i + h.shape[0], 2 + j:2 + j + h.shape[1]]
	from_, to = [], []
	inside = np.pad(number, 1, constant_values=-1)
	for i, j in WAYS:
		far = CELL * math.hypot(i, j)
		up, more = at(i, j) - h, at(2 * i, 2 * j) - at(i, j)
		next_ = inside[1 + i:1 + i + h.shape[0], 1 + j:1 + j + h.shape[1]]
		on = (next_ >= 0) & ((up <= rise * far) | (up <= body["step_m"]) & (more <= rise * far))
		from_.append(number[on])
		to.append(next_[on])
	edge = np.unique(np.concatenate((number[0], number[-1], number[:, 0], number[:, -1])))
	def reached(a, b):		# (one more place, joined to all the edges)
		a, b = np.concatenate((*a, np.full(len(edge), n))), np.concatenate((*b, edge))
		out = np.zeros(n + 1, bool)
		out[breadth_first_order(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(n + 1, n + 1)).tocsr(), n, return_predecessors=False)] = True
		return out[:n].reshape(h.shape)
	return reached(from_, to) & ~reached(to, from_), h


def ask(top, body):
	"""The traps of a surface: [{at, m2, deep_m, to_m, cells}], the largest first. What is smaller than the body's own round is none."""
	inside, h = held(top.h, body)
	out, of = [], nd.label(inside, np.ones((3, 3)))[0]
	for k, box in enumerate(nd.find_objects(of), 1):
		box = tuple(slice(max(b.start - 1, 0), b.stop + 1) for b in box)
		on = of[box] == k
		if on.sum() * CELL * CELL < math.pi * body["radius_m"] ** 2:
			continue
		rim = h[box][nd.binary_dilation(on, np.ones((3, 3))) & ~on]
		z = np.where(on, h[box], np.inf)
		i, j = np.unravel_index(z.argmin(), z.shape)
		cells = np.argwhere(on) + [b.start for b in box]
		out.append({"at": [round(float(v), 2) for v in ((box[0].start + i) * CELL + top.low[0], (box[1].start + j) * CELL + top.low[1], z.min())], "m2": round(float(on.sum()) * CELL * CELL, 1),
			"deep_m": round(float(rim.min() - z.min()), 2), "to_m": round(float(rim.min()) - 0.9 * body["step_m"], 2), "cells": cells})
	return sorted(out, key=lambda t: -t["m2"])


def wide(cells):
	"""The largest round a trap holds, metres across."""
	on = np.zeros(np.ptp(cells, axis=0) + 3, bool)
	on[tuple((cells - cells.min(0) + 1).T)] = True
	return 2 * CELL * float(nd.distance_transform_edt(on).max())


def choked(top, cells, to, rng):
	"""The blocks of a deep chimney, from its floor up: each as large as its place lets it, on what is there, down to a last course of small ones under its rim."""
	out, at, z = [], cells * CELL, top.h[cells[:, 0], cells[:, 1]].copy()
	while (to - z).max() > 0.6 and len(out) < 400:
		k = int(np.argmax(to - z))		# (the deepest place left)
		far = np.hypot(*(at - at[k]).T)
		size = float(np.clip(min(1.15 * (to - z[k]), CHOKE_M * 0.7), 0.7, 2.6)) * rng.uniform(0.85, 1.1)
		on = far < 0.42 * size
		head = float(min(z[k] + 0.75 * size, to))
		out.append({"at": [round(float(v), 2) for v in (at[k, 0] + top.low[0], at[k, 1] + top.low[1], head)], "size_m": round(size, 2)})
		z[on] = np.maximum(z[on], head)
	return out, z


def course(top, under, raised, rng):
	"""The stones of the filled hollows: ONE course at the height the floor was raised to, a stone where none covers yet, the deepest first. Those under it are neither seen nor walked on: laid too, turn after turn, they were four fifths of all the stones of a plan."""
	cells = np.argwhere(raised)
	if not len(cells):
		return []
	to = top.h[cells[:, 0], cells[:, 1]]
	deep, tree, bare, out = to - under[cells[:, 0], cells[:, 1]], cKDTree(cells * CELL), np.ones(len(cells), bool), []
	for k in np.argsort(-deep, kind="stable"):
		if bare[k]:
			size = float(np.clip(deep[k] * 0.8, 0.6, 1.3)) * rng.uniform(0.9, 1.1)
			by = np.array(tree.query_ball_point(cells[k] * CELL, 0.45 * size), int)
			bare[by[np.abs(to[by] - to[k]) < 0.35]] = bare[k] = False
			out.append({"at": [round(float(v), 2) for v in (cells[k, 0] * CELL + top.low[0], cells[k, 1] * CELL + top.low[1], to[k] - rng.uniform(0, 0.08))], "size_m": round(size, 2)})
	return out


def filled(top, body, rng, rounds=6, loose=False):
	"""loose: no block will go in the deep ones, stones choke them too. (the traps as first found, the stones that fill them, how many are left). top is raised by them. A trap whose floor is a step under its rim already has a face too steep to walk: its floor goes up to the rim itself."""
	first, stones, deep = None, [], set()
	under, raised = top.h.copy(), np.zeros(top.h.shape, bool)
	for turn in range(rounds + 1):
		found = ask(top, body)
		found = [t for t in found if not deep.intersection(map(tuple, t["cells"].tolist()))]
		for t in found:
			t["deep"] = not loose and t["deep_m"] > FILL_M and wide(t["cells"]) > CHOKE_M
			if t["deep"]:
				deep.update(map(tuple, t["cells"].tolist()))
		first = found if first is None else first + [t for t in found if t["deep"]]		# (filling one may open the way to a deeper one)
		found = [t for t in found if not t["deep"]]
		if not found or turn == rounds:
			return first, stones + course(top, under, raised, rng), len(found) + sum(t["deep"] for t in first)
		for t in found:
			c = t["cells"]
			to = t["to_m"] + 0.45 * body["step_m"] * min(turn, 2)
			low = top.h[c[:, 0], c[:, 1]]
			if t["deep_m"] > FILL_M:
				more, low = choked(top, c, to, rng)
				stones += more
				top.h[c[:, 0], c[:, 1]] = low
			on = c[low < to - 0.02]
			under[c[:, 0], c[:, 1]] = np.maximum(under[c[:, 0], c[:, 1]], low) if t["deep_m"] > FILL_M else under[c[:, 0], c[:, 1]]
			raised[on[:, 0], on[:, 1]] = True
			top.h[c[:, 0], c[:, 1]] = np.maximum(low, to)


def main():
	import seats
	import wall_ground
	said = argparse.ArgumentParser(usage=__doc__)
	for word in ("laid", "folder", "out"):
		said.add_argument(word)
	said.add_argument("--ground", nargs=2, required=True)
	said.add_argument("--middle", default="")
	for word, value in (("slope", BODY["slope_deg"]), ("step", BODY["step_m"]), ("radius", BODY["radius_m"])):
		said.add_argument("--" + word, type=float, default=value)
	said.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "rock_seats"))
	a = said.parse_args()
	began = time.time()
	def opened(path):
		with open(path, encoding="utf-8") as f:
			return json.load(f)
	marks = opened(a.laid)
	pieces = [seats.Laid(one, a.folder, [m for m in a.middle.split(",") if m]) for one in (marks if isinstance(marks, list) else marks["pieces"])]
	known = {q.name: seats.mesh(q.path, a.cache) for q in {q.name: q for q in pieces}.values()}
	clouds = [q.world(known[q.name]["skin"][:, :3], known[q.name]["box"]) for q in pieces]
	ground = wall_ground.load(a.ground[0], opened(a.ground[1]))
	end = ground.at + (np.array(ground.h.shape) - 1) * ground.cell
	low, high = np.maximum(np.min([c[:, :2].min(0) for c in clouds], 0) - 6, ground.at), np.minimum(np.max([c[:, :2].max(0) for c in clouds], 0) + 6, end)
	top = Top(low, high, ground)
	for c in clouds:
		top.lay(c)
	body = {"slope_deg": a.slope, "step_m": a.step, "radius_m": a.radius}
	found, stones, left = filled(top, body, np.random.default_rng(7))
	with open(a.out, "w", encoding="utf-8", newline="\n") as f:
		json.dump({"traps": [{k: v for k, v in t.items() if k != "cells"} for t in found], "fill": stones, "left": left}, f, indent="\t")
	print("%d traps, %.1f m2, the deepest %.1f m; %d stones fill them, %d left; %.1f s -> %s" % (len(found), sum(t["m2"] for t in found), max((t["deep_m"] for t in found), default=0), len(stones), left, time.time() - began, a.out))
	return 1 if left else 0


if __name__ == "__main__":
	sys.exit(main())
