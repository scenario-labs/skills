"""THE ENGINE: ANY ROCK, ANY MASS OF CLOSED BLOCKS, BROKEN (hew.py starts it, in Blender). It knows no word of a rock (c: its file, the hand's dials turned) and no word of a form (m: what a maker of masses gives).
A MASS  {blocks	[{at, tri, fresh, seed: its number, bed, guest: it only stands by, faces: [stone_cuts.bedded's] that show, ways: its bed and joints where it has turned, area_out: ...}]
	piece	{name, seed, high_m: the level its ladder is told from, wide_m, ...}: what the weather (rock_steps.limestone) reads
	eyes	{ways: from where it is looked at, land: (points, triangles) of what hides it, up_to: how low one sees}, or none: a wall seen from before it, or a stone one walks round
	alone	its blocks are loose stones: what is taken from one is not taken from the one it lies on
	stand	points where a body stands (ground, water, a way), or none: the ground at height 0 before it
	space	from where its beds are level to the world (world(points)), or none
	reach	how high the water reaches, where rain comes no more under a roof (sheltered), or none
	weight	{most: triangles in all} or {near, far: triangles a square metre, within near_m of where one stands and past it}}
DRAFT	what is seen, and every scar that crosses two blocks, decided once for all the blocks, on blocks cut coarse; the tests asked there and the faults mended there. Everything after it is one block's own.
A BLOCK	in a process of its own (serve): its skin divided and weathered, the draft's cutters taken from it at their true fineness, then what it breaks alone (cracks, scales, the small breaks); then thinned to what the eye is given, told its matters, its picture and its normals.
NO UNION. The blocks stay closed and lap into one another, each skin whole: what stands inside a neighbour is brought down to a handful of large triangles, never cut away. An open rim is drawn back by whatever simplifies the piece later (navigation's shape stood 2 m off it), and the union of 17 M triangles
was the memory's peak and a fifth of the time; what it also did, taking off what hangs free, the tests do.
KEPT	<stem>.draft (pickle), <stem>.<block>.fine.npz, <stem>.<block>.thin.npz: hew.py says which are still good."""
import json
import math
import os
import pickle
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stone_mesh as R
import rock_steps as S
import stone_cuts as K
import stone_relief
import stone_blocks
import stone_sheets
import stone_shells
from rock_tests import celled
from stone_relief import F, moved, step, tell

MENDS = 6
CELL = 0.1
DRAFT_M = 0.32		# (the draft's own skin)


def held():
	"""What this process holds now and held at most, in GB."""
	if os.name != "nt":
		import resource
		most = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** (30 if sys.platform == "darwin" else 20)
		return {"holds_gb": round(most, 2), "most_gb": round(most, 2)}
	import ctypes
	n = (ctypes.c_size_t * 10)()
	call = ctypes.windll.kernel32.K32GetProcessMemoryInfo
	call.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
	ctypes.windll.kernel32.GetCurrentProcess.restype = ctypes.c_void_p
	call(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(n), 72)
	return {"holds_gb": round(n[2] / 2 ** 30, 2), "most_gb": round(n[1] / 2 ** 30, 2)}


# ---------------------------------------------------------------- grids: where a place is rock, skin, a neighbour's

class Cells:
	"""A box of cells and a yes or a no for each."""
	def __init__(self, lo, hi, cell=CELL):
		self.lo, self.cell = np.asarray(lo, float), cell
		self.n = np.maximum(np.ceil((np.asarray(hi) - lo) / cell).astype(int), 1)
		self.on = np.zeros(self.n, bool)

	def at(self, p):
		i = np.floor((np.asarray(p) - self.lo) / self.cell).astype(int)
		ok = ((i >= 0) & (i < self.n)).all(1)
		out = np.zeros(len(i), bool)
		out[ok] = self.on[tuple(i[ok].T)]
		return out

	def skin(self, at, tri):
		"""every cell a skin goes through"""
		p = at[tri]
		p = p[((p.max(1) > self.lo) & (p.min(1) < self.lo + self.n * self.cell)).all(1)]
		m = np.ceil(np.maximum.reduce([np.linalg.norm(p[:, i] - p[:, i - 1], axis=1) for i in range(3)]) / (0.8 * self.cell)).astype(int).clip(1, 200)
		for one in np.unique(m):
			q = p[m == one]
			a, b = np.meshgrid(np.arange(one + 1), np.arange(one + 1), indexing="ij")
			on = a + b <= one
			w = np.stack((one - a[on] - b[on], a[on], b[on]), 1) / one
			for part in range(0, len(q), max(1, 2000000 // len(w))):
				i = np.floor((np.einsum("kj,njd->nkd", w, q[part:part + max(1, 2000000 // len(w))]).reshape(-1, 3) - self.lo) / self.cell).astype(int)
				i = i[((i >= 0) & (i < self.n)).all(1)]
				self.on[tuple(i.T)] = True
		return self

	def grown(self, times, less=False):
		on = ~self.on if less else self.on
		for _ in range(times):
			new = on.copy()
			for a in range(3):
				x = [slice(None)] * 3
				y = [slice(None)] * 3
				x[a], y[a] = slice(1, None), slice(None, -1)
				new[tuple(x)] |= on[tuple(y)]
				new[tuple(y)] |= on[tuple(x)]
			on = new
		self.on = ~on if less else on
		return self


def nearest(stand, p, most=60.0):
	"""How far each point is from where a body stands."""
	if stand is None:
		return np.maximum(p[:, 2], 0.0)
	key, back = np.unique(np.floor(p / 0.75).astype(int), axis=0, return_inverse=True)
	lo, hi = p.min(0) - 25, p.max(0) + 25
	near = stand[((stand > lo) & (stand < hi)).all(1)]
	if not len(near):
		return np.full(len(p), most)
	tree = KDTree(len(near))
	for n, q in enumerate(near.tolist()):
		tree.insert(q, n)
	tree.balance()
	return np.array([tree.find(q)[2] for q in ((key + 0.5) * 0.75).tolist()])[back.ravel()]


# ---------------------------------------------------------------- the draft

def looked(m, c):
	"""The blocks told how open they are and who sees them: one mesh, its shells the blocks (rock_steps.looked_at, and for a body one walks round or under, its own eyes)."""
	blocks, p, eyes = m["blocks"], m["piece"], m.get("eyes")
	at, tri, more, whole = S.looked_at(blocks, p, c)
	if eyes:
		base = np.cumsum([0] + [len(b["at"]) for b in blocks])
		land = eyes.get("land", (np.zeros((0, 3)), np.zeros((0, 3), int)))
		all_ = BVHTree.FromPolygons(np.concatenate([b["at"] for b in blocks] + [land[0]]).tolist(), np.concatenate([b["tri"] + n for b, n in zip(blocks, base)] + [land[1] + base[-1]]).tolist())
		ways, n_v = [Vector(w).normalized() for w in eyes["ways"]], R.normals(at, tri)
		guests = [b["seed"] for b in blocks if b.get("guest")]
		seen = np.zeros(len(at))
		for i in np.flatnonzero((more[:, 0] > -0.3) & (at[:, 2] > eyes.get("up_to", -0.6)) & ~np.isin(np.round(more[:, 2]).astype(int), guests)):
			n, v = Vector(n_v[i]), Vector(at[i] + 0.06 * n_v[i])
			seen[i] = sum(n.dot(w) > -0.1 and all_.ray_cast(v, w)[0] is None for w in ways)
		more[:, 5] = np.minimum(1, seen / 9)
	elif not m.get("alone") and not p.get("turn_deg"):		# (a wall is seen from before it)
		shell = K.shells(at, tri)
		first, of = np.full(int(shell.max()) + 1, np.inf), np.zeros(len(at), np.int64)
		of[tri.ravel()] = np.repeat(shell, 3)
		np.minimum.at(first, of, at[:, 1])
		head = (at[:, 2] > p["high_m"] - p["walked_m"]) if p.get("walked_m") else np.zeros(len(at), bool)		# ("walked_m": one walks on its head, to so far under it: seen from behind and from above as well)
		more[((at[:, 1] > first[of] + c["breaks"]["behind_m"]) | (R.normals(at, tri)[:, 1] > 0.45)) & ~head, 5] = 0
		if p.get("wings"):		# (what goes on under a neighbour is seen as far as the join is wide)
			more[np.abs(at[:, 0] - at[:, 2] * math.tan(math.radians(c["joints_lean_deg"]))) > p["wide_m"] / 2 + 2.2, 5] = 0
		if p.get("walked_m"):		# (and one stands in its hollows: from before the wall their backs were out of sight, so no break was struck there and their skin was left coarse)
			for q in m.get("hollows", ()):
				in_ = at[:, 1] - (q["face_y"][0] - q["face_y"][1] * at[:, 2])
				inside = (np.abs(at[:, 0] - q["at_m"]) < q["wide_m"] / 2 + 0.6) & (at[:, 2] < q.get("floor_m", 0.0) + q["high_m"] + 1.0) & (at[:, 2] > -0.3) & (in_ > -0.2) & (in_ < q["deep_m"] + 0.7) & (more[:, 0] > -0.1)
				more[inside, 5] = np.maximum(more[inside, 5], 0.4)
	if c.get("arris_by") == "open" and not m.get("alone"):		# (its edges go round by how far they stand out in the air: told in the place of how sharp the block is there)
		more[:, 4] = stone_blocks.opened(at, R.normals(at, tri), more, whole)
	return at, tri, more, whole


def relieved(c, p, at, tri, more, coarse=False, band=None):
	"""A block's skin divided and weathered: points, triangles, and a point's numbers: seen, sky, four matters, then where it reads its picture (where it stood, its mass, the way it looked)."""
	want = lambda v, m: S.wanted(c, v, m[:, 5], coarse) if band is None else np.where(band(v), S.wanted(c, v, m[:, 5], coarse), np.maximum(S.wanted(c, v, m[:, 5], coarse), DRAFT_M))
	at, tri, more, n_v, told = stone_relief.divided(at, tri, more, want, lambda v, m, n, h: S.RELIEFS[c["relief"]](c, p, v, m, n, h), c["edge"]["step"], coarse)
	frame = np.concatenate((at, more[:, 2:3], n_v, n_v[:, :1] * 0), 1)
	at = moved(at, tri, n_v, told)
	if c.get("blunt") and (p.get("loose") or not p.get("heap")):		# (a stone of a hand's width would be drawn in to nothing)
		at = S.blunted(at, tri, c["blunt"])
	if c.get("arris_m"):		# (a rock that wears grain by grain: its old edges go round, where rain stays, at the head. "arris_top_m": from how many metres under the head this dies out, and to; "arris_else": what is left of it below: an arris all round from head to foot is modelling clay)
		here, old = None, np.maximum(told[:, 1], 0.9 * (1 - step(0.25, 0.6, more[:, 6])) if c.get("arris_by") != "open" or p.get("heap") else 1 - more[:, 4])
		if c.get("arris_top_m") and p.get("heap"):		# (what fell broke as it fell; a loose stone says itself how round it is: "old")
			here = c.get("arris_else", 0.15)
		elif c.get("arris_top_m"):
			here = c.get("arris_else", 0.15) + (1 - c.get("arris_else", 0.15)) * (1 - step(*c["arris_top_m"], stone_shells.top_of(p) - at[:, 2]))
		at = K.eased(at, tri, [q * (0.12 if p.get("heap") and not p.get("loose") else 1.0) for q in c["arris_m"]], old if here is None else 1 - here * (1 - old), p["seed"] + 17)		# (nor one that rain never reached a round one; in a heap an eighth of it: stones drawn in once they had settled touched no more, and 244 of 320 were taken as hanging)
	return at.astype(np.float64), tri, np.concatenate((more[:, 5:7], told[:, 1:], frame), 1)


def turns_of(c, m):
	"""The rounds of breaks in their order, the largest first, and which are decided on the draft for all blocks at once: those that cross two of them."""
	k = c["breaks"]
	out = [{"beds": True, "all": True}, {"joints": True, "per_100m2": k["joints"]["per_100m2"], "size_m": [0.5, 1.0], "apart": 1.5, "even": 1.0, "edges": False, "all": False}]
	for r in k["rounds"]:
		out.append({**r, "all": not m.get("alone") and not {"leaf", "plate"} & set(r["kinds"]) and r["size_m"][1] > k["short_m"]})
	return out


def struck(r, turn, v, f, look, near, axes_of, k, rng, seed, area, tree, high, close=None):
	"""The cutters of one round on these blocks (not the beds)."""
	p, g, s, spot = K.sites(v, f, look, near, {**k, "edges": 0.0 if "joints" in r else r.get("edges", k["edges"]), "calm": r.get("calm", k["calm"])}, r, seed, area, tree, close)
	own = [axes_of(i) for i in spot]
	raw = K.cracked(p, g, own, k, rng) if "joints" in r else K.bodies(p, g, own, s, k, rng, r["kinds"], high, tree)
	if "old" in r:
		for q in raw:
			q["age"] = rng.random() < r["old"]
	return raw


def aged(raw, k, rng):
	"""For each cutter: how fresh what it left is, and whether it is old."""
	old = np.array([bool(q["age"]) for q in raw])
	return np.stack((np.where(old, rng.uniform(*k["faded"], len(raw)), rng.uniform(*k["fresh"], len(raw))), old), 1)


def less(block, made, numbers, k, fallen=None, raws=None, crumbs=True):
	"""A block (points, triangles, which cutter made each) less those cutters that touch it."""
	v, f, c = block
	lo, hi = v.min(0), v.max(0)
	mine = [j for j, q in enumerate(made) if q is not None and (q[0].min(0) < hi).all() and (q[0].max(0) > lo).all()]
	if not mine:
		return block, []
	v2, f2, c2 = K.taken(v, f, [made[j] for j in mine], (c, [numbers[j] for j in mine]))
	if not len(f2):		# (all of it is taken: held by nothing, it fell)
		if fallen is not None:
			fallen.append({"m3": round(float(K.volumes(v, f, np.zeros(len(f), int), 1)[0]), 4), "at": ((lo + hi) / 2).round(2).tolist(), "size_m": round(float((hi - lo).max()), 2), "of": "hung", "age": "old"})
		return (v[:0], f[:0], c[:0]), mine
	if fallen is not None:
		one = lambda q: K.volumes(q[0], q[1], np.zeros(len(q[1]), int), 1)[0]
		lost = float(one((v, f)) - one((v2, f2)))
		share = np.array([one(made[j]) * max(0.05, np.prod((np.minimum(made[j][0].max(0), hi) - np.maximum(made[j][0].min(0), lo)) / np.maximum(np.ptp(made[j][0], 0), 1e-6))) for j in mine])
		for j, m3 in zip(mine, lost * share / max(share.sum(), 1e-9)):
			fallen.append({"m3": round(float(m3), 4), "at": ((made[j][0].min(0) + made[j][0].max(0)) / 2).round(2).tolist(), "size_m": round(float(raws[j]["big"]), 2), "of": raws[j].get("kind", "bed"), "age": "old" if raws[j].get("age") else "fresh"})
	if crumbs:
		of = K.shells(v2, f2)
		big = K.volumes(v2, f2, of, int(of.max()) + 1)
		keep = (big > k["least_m3"]) | (big == big.max())
		if not keep.all():
			v2, f3 = R.compact(v2, f2[keep[of]])
			c2, f2 = c2[keep[of]], f3
	return (v2, f2, c2), mine


def set_back(q, far):
	"""A convex cutter, every plane of it so much farther out."""
	n, big = K.faces_of(q["at"], q["tri"])
	some = np.flatnonzero(big > 1e-6)
	off = (q["at"][q["tri"][some, 0]] * n[some]).sum(1)
	_, first = np.unique(np.round(np.c_[n[some], off], 3), axis=0, return_index=True)
	if len(first) > 16:		# (a hull of many small faces: its corners go out)
		mid = q["at"].mean(0)
		return {**q, "at": q["at"] + K.unit(q["at"] - mid) * far * 1.4}
	v, f = K.solid([(n[some[i]] * (off[i] + far), n[some[i]]) for i in first], q["at"].mean(0), float(np.ptp(q["at"], 0).max()) + 2 * far + 1)
	return {**q, "at": v, "tri": f} if len(f) > 3 else q


def hull(body):
	"""The convex cutter over these corners, or over {corners, g: the way it is open}: then a face set back, even, not a break."""
	import bmesh
	corners, bm = body["corners"] if isinstance(body, dict) else body, bmesh.new()
	for v in corners:
		bm.verts.new(v)
	got = bmesh.ops.convex_hull(bm, input=bm.verts[:])
	bmesh.ops.delete(bm, geom=list({v for v in got["geom_interior"] + got["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
	bmesh.ops.triangulate(bm, faces=bm.faces[:])
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
	bm.verts.index_update()
	v, f = np.array([v.co for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
	bm.free()
	if isinstance(body, dict):
		return {"at": v, "tri": f, "big": min(float(np.ptp(v, 0).max()), 1.6), "g": np.array(body["g"]), "warp": 0.1, "fine": 0.05, "creased": 0.15}
	return {"at": v, "tri": f, "big": min(float(np.ptp(v, 0).max()), 1.6), "g": np.array((0.0, -0.8, 0.6)), "warp": 0.5, "fine": 0.05, "creased": 0.6}


def crossed(blocks, raw, k, seed, fallen):
	"""These cutters taken from every block they touch ("only": from that one alone), each block told in "who" and how deep it takes it in "back": two that lap never share a face."""
	made = {0: K.finished(raw, k, seed, coarse=True)}
	for i, q in enumerate(blocks):
		if not q["whole"] or not len(q["rough"][1]):
			continue
		box = q["rough"][0].min(0), q["rough"][0].max(0)
		some = [j for j, x in enumerate(raw) if x.get("only", i) == i and made[0][j] is not None and (made[0][j][0].min(0) < box[1]).all() and (made[0][j][0].max(0) > box[0]).all()]
		if not some:
			continue
		own = [S.rank(box, raw[j].get("had", ())) for j in some]
		for r in sorted(set(own) - {0}):
			new = [j for j, x in zip(some, own) if x == r and made.setdefault(r, {}).get(j) is None]
			made[r].update(zip(new, K.finished([set_back(raw[j], r * k["set_back_m"]) for j in new], k, seed, coarse=True)))
		q["rough"], hit = less(q["rough"], [made[r][j] for j, r in zip(some, own)], [raw[j]["number"] for j in some], k, fallen, [raw[j] for j in some])
		for j in hit:
			raw[some[j]].setdefault("who", {})[i] = own[j]
			raw[some[j]].setdefault("had", []).append((box, own[j]))


def draft(c, m, stem, python):
	"""What is decided once for all the blocks. It writes <stem>.draft and says what it found."""
	p, k0, seed = m["piece"], c["breaks"], m["piece"]["seed"]
	k = {**k0, **{w: {**k0[w], **x} if isinstance(x, dict) else x for w, x in p.get("breaks", {}).items()}, "seed": seed + 700}
	high, rng = p.get("high_m", 0.0), np.random.default_rng(seed + 5)
	at, tri, more, whole = looked(m, c)
	said = {"holes_pct": round(100 * S.holes(whole, p, math.tan(math.radians(c["joints_lean_deg"]))), 2) if not m.get("eyes") else None}
	faces = {b["seed"]: b.get("faces", ()) for b in m["blocks"]}
	ways = {b["seed"]: b["ways"] for b in m["blocks"] if "ways" in b}
	guests = {b["seed"] for b in m["blocks"] if b.get("guest")}
	own_cuts = {b["seed"]: b["cutters"] for b in m["blocks"] if b.get("cutters")}		# (what its maker wants taken from that block alone, after the weather: closed cutters, as stone_cuts.bodies gives them)
	plain = {b["seed"] for b in m["blocks"] if b.get("plain")}		# (what only closes a wall behind its blocks: never broken)
	shell = K.shells(at, tri)
	rough_c = {**c, "edge": {**c["edge"], "far": DRAFT_M, "hidden": 1.2}}
	blocks, others = [], []
	tilt, much = math.tan(math.radians(0.0 if p.get("turn_deg") or m.get("eyes") else c["joints_lean_deg"])), math.tan(math.radians(k["scatter_deg"])) * 0.5
	a, b = (math.radians(q) for q in k.get("joints_deg", (0.0, 90.0)))
	for i in range(int(shell.max()) + 1):
		v, f, x = K.mended(*R.compact(at, tri[shell == i], more))
		number = int(round(float(x[0, 2])))
		if number in guests:
			others.append((v, f))
			continue
		axes = K.unit((ways[number] if number in ways else stone_sheets.planes_of(c) if "planes_deg" in c else np.array(((tilt, 0, 1), (math.cos(a), math.sin(a), 0), (math.cos(b), math.sin(b), 0)))) + rng.normal(0, 0.5 * much, (3, 3)))
		blocks.append({"base": (v, f, x), "number": number, "axes": axes, "whole": number not in plain and K.whole(f, len(v))})
	for q in blocks:
		v, f, x = relieved(rough_c, p, *q["base"], coarse=True)
		q["frame"], q["rough"] = (v, f, x[:, :1]), (v, f, np.zeros(len(f), np.int32))
		q["area"] = float((K.faces_of(v, f)[1] * (x[f, 0].min(1) > 0.08) * (v[f][:, :, 2].mean(1) > 0.1)).sum())
	area = sum(q["area"] for q in blocks)
	tell("draft:", {"blocks": len(blocks), "guests": len(others), "open_m2": round(area), "not closed, left whole": [q["number"] for q in blocks if not q["whole"]]})
	kind, cutters, fallen = [np.array(((0.0, 0.0),))], [], list(m.get("fell", ()))
	blank = K.blank_of(p, seed) if p.get("wide_m") and not m.get("eyes") else (lambda q: 0.0)
	for turn, r in enumerate(turns_of(c, m)):
		if not r["all"]:
			continue
		if "beds" in r:
			raw = []
			for i, q in enumerate(blocks):
				got = (K.leaved if "leaves" in k else K.bedded)(faces.get(q["number"], ()), k, rng, blank)
				raw += [{**x, "only": i} for x in [*got, *own_cuts.get(q["number"], ())]]
		else:
			v = np.concatenate([q["rough"][0] for q in blocks] + [q[0] for q in others])
			own = np.cumsum([0] + [len(q["rough"][0]) for q in blocks] + [len(q[0]) for q in others])
			f = np.concatenate([q["rough"][1] + n for q, n in zip(blocks, own)])
			tree = BVHTree.FromPolygons(v.tolist(), np.concatenate([f] + [q[1] + n for q, n in zip(others, own[len(blocks):])]).tolist())
			mine = np.concatenate([np.full(len(q["rough"][1]), i) for i, q in enumerate(blocks)])
			look = np.concatenate([np.maximum(K.told(q["rough"], q["frame"], 0), 0) for q in blocks] + [np.zeros(len(q[0])) for q in others])
			near = np.zeros(len(v))
			near[f[np.concatenate([q["rough"][2] for q in blocks]) > 0]] = 1
			raw = stone_shells.stepped(v, f, look, mine, tree, r, k, np.random.default_rng(seed + 31 * turn), p) if "stepped" in r["kinds"] else struck(r, turn, v, f, look, near, lambda i: blocks[mine[i]]["axes"], k, rng, seed + 31 * turn, area, tree, high)
		if not raw:
			continue
		first = sum(len(x) for x in kind)
		kind.append(aged(raw, k, rng))
		for n, q in enumerate(raw):
			q.update(n=n, number=first + n, turn=turn)
		crossed(blocks, raw, k, seed + 100 * turn, fallen)
		cutters += [q for q in raw if q.get("who")]
		tell("draft,", "beds" if "beds" in r else "scars of %s m" % r["size_m"], {"cutters": len(raw), "triangles": sum(len(q["rough"][1]) for q in blocks)})
	stones, told, got, only = [], [], {}, {}
	mends = p.get("mends", MENDS)		# (a mass of many small cuts comes to rest later)
	for turn in range(mends + 1):
		base = np.cumsum([0] + [len(q["rough"][0]) for q in blocks] + [len(q[0]) for q in stones])
		for q in blocks:		# (what is seen of it, told again when it was cut again)
			if q.get("told") is not q["rough"][0]:
				q["told"], q["looked"] = q["rough"][0], (K.told(q["rough"], q["frame"], 0) > 0.04)[q["rough"][1]].all(1)
		np.savez(stem + ".asked.npz", looked=np.concatenate([q["looked"] for q in blocks] + [np.ones(len(q[1]), bool) for q in stones]), at=np.concatenate([q["rough"][0] for q in blocks] + [q[0] for q in stones]), tri=np.concatenate([q["rough"][1] + n for q, n in zip(blocks, base)] + [q[1] + n for q, n in zip(stones, base[len(blocks):])]), own=np.concatenate([np.full(len(q["rough"][1]), i) for i, q in enumerate(blocks)] + [np.full(len(q[1]), len(blocks) + i) for i, q in enumerate(stones)]), **only)
		subprocess.run([python, os.path.join(HERE, "hew.py"), "--ask", stem], check=True, env={w: v for w, v in os.environ.items() if not w.startswith("PYTHON")})
		with open(stem + ".asked.json", encoding="utf-8") as f:
			got = json.load(f)
		if turn > 1 and got["hangs"]:
			tell("still hangs:", [{w: x[w] for w in x if w != "bodies"} for x in got["hangs"]][:4])
		told.append([len(got["hangs"]), len(got["shafts"]), len(got["plates"]), len(got["flush"])])
		if got["passed"] and not got["plates"] or turn == mends:
			break
		if m.get("alone"):		# (a stone its breaks left without a bed comes down on it, or, held by nothing, is no part of the heap)
			box = lambda q: (q["rough"][0].min(0) - 0.15, q["rough"][0].max(0) + 0.15) if len(q["rough"][0]) else (np.full(3, 9e9), np.full(3, -9e9))
			was = {x["block"]: box(blocks[x["block"]]) for x in got["hangs"] if x["block"] < len(blocks)}
			for x in got["hangs"]:
				if x["block"] < len(blocks) and turn > 2:		# (it comes to no rest: it rolled away)
					q = blocks[x["block"]]
					q["rough"] = tuple(s[:0] for s in q["rough"])
				elif x["block"] < len(blocks):
					fall = np.array((0, 0, x["drop_m"] + 0.01))
					q = blocks[x["block"]]
					q["base"], q["frame"], q["rough"] = ((s[0] - fall, *s[1:]) for s in (q["base"], q["frame"], q["rough"]))
			near = [*was.values(), *(box(blocks[i]) for i in was)]
			only = {"only": np.array([i for i, q in enumerate(blocks) if any((a < box(q)[1]).all() and (b > box(q)[0]).all() for a, b in near)], int)}		# (what lay on one that moved is asked again, the others lie as they lay)
			continue
		gone, fill = ([hull(corners) for q in some for corners in q["bodies"]] for some in (got["hangs"] + got["plates"], got["shafts"]))
		if got.get("ruled") and turn > 0:		# (an arris that would be refused on the finished wall is broken here, in any rock, and the fine cut then weathers the break: joints few and long are a granite's nature, a line past 8 m is not. After the first turn: what hangs is gone by then)
			import ruled
			at = np.concatenate([q["rough"][0] for q in blocks])
			gone += [hull(q) for q in ruled.struck(at, np.concatenate([q["rough"][1] + n for q, n in zip(blocks, base)]), got["ruled"], (), seed + 700 + turn)]
		if not gone and not fill and not got["flush"]:		# (a wall open somewhere, a hollow that was not cut: nothing here mends it)
			break
		for q in got["flush"]:		# (two stones that fell into one shaft: the second a little smaller)
			if min(q["blocks"]) >= len(blocks):
				v, f, i = stones[q["block"] - len(blocks)]
				stones[q["block"] - len(blocks)] = v.mean(0) + 0.88 * (v - v.mean(0)), f, i
		gone += [{**hull(q["bodies"][0]), "only": q["block"] if q["block"] < len(blocks) else min(q["blocks"])} for q in got["flush"]]
		if gone:
			first = sum(len(x) for x in kind)
			kind.append(np.tile((0.12, 1.0), (len(gone), 1)))
			for n, q in enumerate(gone):
				q.update(n=n, number=first + n, turn=90 + turn, age=True, kind="hung")
			crossed(blocks, gone, k, seed + 91 + turn, fallen)
			cutters += [q for q in gone if q.get("who")]
		for x in K.finished(fill, k, seed + 191 + turn, coarse=True):		# (a stone that fell in and stayed: the matters of the block it lies in)
			if x is not None:
				mid = x[0].mean(0)
				i = min((i for i in range(len(blocks)) if len(blocks[i]["rough"][1])), key=lambda i: np.linalg.norm(np.maximum(np.maximum(blocks[i]["rough"][0].min(0) - mid, mid - blocks[i]["rough"][0].max(0)), 0)))
				stones.append((x[0].astype(np.float64), x[1], i))
	tell("draft, tests: hang, shafts, plates, one plane, turn by turn", told, {w: got[w] for w in ("passed", "m3", "open", "torn", "hollows") if got.get(w) or w == "passed"})
	if got.get("open") and not c.get("keeps_rock") and not m.get("eyes"):		# (a face that is not there: the masses had one, and the shutting of their skins lost it)
		tell("open, drafted again, the skins of its blocks kept whole where shutting them emptied them:", got["open"][:3])
		return draft({**c, "keeps_rock": True}, m, stem, python)
	if m.get("hollows"):
		said["hollows"] = m["hollows"]
	said.update(mended=told, draft={w: got[w] for w in ("passed", "m3", "open", "torn", "hollows") if got.get(w) or w in ("passed", "m3")}, blocks=len(blocks), open_m2=round(area), fallen=fallen)
	for w in (".asked.npz", ".asked.json"):
		os.remove(stem + w)
	left = [i for i, q in enumerate(blocks) if len(q["rough"][1])]		# (a block that fell whole is no block of what follows)
	new = {i: n for n, i in enumerate(left)}
	blocks, stones = [blocks[i] for i in left], [(*q[:2], new[q[2]]) for q in stones]
	for q in cutters:
		q["who"] = {new[i]: r for i, r in q["who"].items() if i in new}
	said["blocks"] = len(blocks)
	for q in blocks:
		q.pop("told", 0), q.pop("looked", 0)
	with open(stem + ".draft", "wb") as f:
		pickle.dump({"rock": c, "blocks": blocks, "others": others, "stones": stones, "cutters": cutters, "kind": np.concatenate(kind), "k": k, "said": said, "mass": {w: v for w, v in m.items() if w not in ("blocks",)}}, f, protocol=4)
	return said


# ---------------------------------------------------------------- one block

def younger(new, was):
	"""NOTHING INSIDE A SCAR IS OLDER THAN THE SCAR: how fresh a break is, struck in a face that is itself so fresh. An old one fell with it: the same age, and no more."""
	return np.maximum(new, was)


def inherited(fresh, cut, two, ok, long_):
	"""The freshness of each cutter's faces once told what it was struck in: one more than half of whose rim lies in earlier cuts is no older than they are. (What a scar of the maker's own is, thin() reads from the skin at the place.)"""
	a, b = cut[two[:, 0]], cut[two[:, 1]]
	on = np.flatnonzero(ok & (a != b))
	hi, lo, w, fresh = np.maximum(a, b)[on], np.minimum(a, b)[on], long_[on], fresh.copy()
	rim, in_ = np.bincount(hi, w, len(fresh)), np.bincount(hi, w * (lo > 0), len(fresh))
	order = np.argsort(hi, kind="stable")
	ends = np.searchsorted(hi[order], np.arange(len(fresh) + 1))
	for c in np.flatnonzero(in_ > 0.5 * np.maximum(rim, 1e-9)):		# (the earliest first)
		q = order[ends[c]:ends[c + 1]]
		q = q[lo[q] > 0]
		fresh[c] = younger(fresh[c], (fresh[lo[q]] * w[q]).sum() / w[q].sum())
	return fresh


class Drafted:
	"""The draft as a block's process reads it, once."""
	def __init__(self, stem):
		with open(stem + ".draft", "rb") as f:
			self.d = pickle.load(f)
		self.c, self.stem, self.m, self.p = self.d["rock"], stem, self.d["mass"], self.d["mass"]["piece"]
		self.roughs = [q["rough"][:2] for q in self.d["blocks"]] + [q[:2] for q in self.d["others"]] + [q[:2] for q in self.d["stones"]]
		self.boxes = [(q[0].min(0), q[0].max(0)) for q in self.roughs]

	def beside(self, lo, hi, but):
		"""the skins of what stands in this box, one mesh"""
		some = [q for i, (q, (a, b)) in enumerate(zip(self.roughs, self.boxes)) if i != but and (a < hi).all() and (b > lo).all()]
		if not some:
			return np.zeros((0, 3)), np.zeros((0, 3), np.int64)
		base = np.cumsum([0] + [len(q[0]) for q in some])
		return np.concatenate([q[0] for q in some]), np.concatenate([q[1] + n for q, n in zip(some, base)])

	def cells(self, v, i):
		"""(where this block's skin will be seen, where it stands inside its neighbours)"""
		lo, hi = v.min(0) - 0.35, v.max(0) + 0.35
		inside, skin = Cells(lo, hi), Cells(lo, hi)
		at, tri = self.beside(lo, hi, i)
		if len(tri):
			q = at[tri]
			q = tri[((q.max(1) > lo) & (q.min(1) < hi))[:, :2].all(1)]
			inside.on = celled(at, q, lo, inside.n, CELL)
		inside.grown(1, less=True)
		skin.skin(*self.roughs[i]).grown(2)
		skin.on &= ~inside.on
		i_ = np.argwhere(skin.on)		# (and where somebody looks)
		key, back = np.unique(i_ // 3, axis=0, return_inverse=True)
		v, f, x = self.d["blocks"][i]["base"]
		seen = K.told((lo + (key + 0.5) * 3 * CELL,), (v, f, x[:, 5:6]), 0) > 0.02
		skin.on[tuple(i_.T)] = seen[back.ravel()]
		return skin, inside


def fine(D, i):
	"""One block cut at its true fineness: <stem>.<i>.fine.npz. What it weighs: {near, far, edge...}."""
	c, p, k, q, seed = D.c, D.p, D.d["k"], D.d["blocks"][i], D.p["seed"]
	skin, inside = D.cells(q["base"][0], i)
	v, f, x = relieved(c, p, *q["base"], band=skin.at)
	frame = (v, f, x)
	v, f, x = K.mended(v, f, x) if not K.whole(f, len(v)) else (v, f, x)
	block, rng = (v, f, np.zeros(len(f), np.int32)), np.random.default_rng([seed, i, 5])
	kind, had, fallen = [D.d["kind"]], len(D.d["kind"]), []
	low = q["base"]
	lo, hi = v.min(0) - 2.5, v.max(0) + 2.5
	near_by = D.beside(lo, hi, i)
	far_, gone_ = k["short_within_m"]
	turns = turns_of(c, D.m)
	extra = sorted({z["turn"] for z in D.d["cutters"]} - set(range(len(turns))))
	for turn, r in [*enumerate(turns), *((t, {"all": True}) for t in extra)]:
		if not q["whole"]:
			break
		if r["all"]:
			raw = [set_back(z, z["who"][i] * k["set_back_m"]) if z["who"][i] else z for z in D.d["cutters"] if z["turn"] == turn and i in z["who"]]
		elif not q["area"]:
			raw = []
		else:
			v, f, cut = block
			tree = BVHTree.FromPolygons(v.tolist() + near_by[0].tolist(), f.tolist() + (near_by[1] + len(v)).tolist())
			key, back = np.unique(np.floor(v / 0.15).astype(int), axis=0, return_inverse=True)		# (how much a place is seen, told a hand at a time)
			look = np.maximum(K.told(((key + 0.5) * 0.15,), (low[0], low[1], low[2][:, 5:6]), 0), 0)[back.ravel()] * ~inside.at(v)
			near = np.zeros(len(v))
			near[f[cut > 0]] = 1
			close = None
			if r["size_m"][1] <= k["short_m"] and "joints" not in r:
				close = 1 - step(far_, gone_, nearest(D.m.get("stand"), v))
			raw = struck(r, turn, v, f, look, near if (cut > 0).any() else None, lambda _: q["axes"], k, rng, seed + 31 * turn + 1009 * i, q["area"], tree, p.get("high_m", 0.0), close)
			if raw:
				kind.append(aged(raw, k, rng))
				for n, z in enumerate(raw):
					z.update(n=n + 100 * i, number=had + n)
				had += len(raw)
		if not raw:
			continue
		made = K.finished(raw, k, seed + (100 * turn if turn < 90 else 1 + turn), skin.at)
		block, hit = less(block, made, [z["number"] for z in raw], k, None if r["all"] else fallen, raw)
		if not len(block[1]):
			break
		if hit and k["round_m"] and not ("joints" in r and k["round_m"] > K.WIDE_M):		# (a joint that gapes by a finger, eased over a hand, was a slot)
			age = np.zeros(had + 1, bool)
			age[[z["number"] for z in raw if z["age"]]] = True
			block = (K.worn(*block, age, k["round_m"], seed + 7 * turn).astype(np.float64), *block[1:])
	v, f, cut = block
	tell("block", i, {"cutters of its own, round by round": [len(q) for q in kind[1:]], "triangles": len(f)})
	kind = np.concatenate(kind)
	many = np.maximum(np.bincount(f.ravel(), minlength=len(v)), 1)
	mine = np.bincount(f.ravel(), np.repeat(cut > 0, 3), len(v)) / many
	e, two, ok, _ = K.pairs(f, len(v))
	fresh = inherited(kind[:, 0], cut, two, ok, np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1)) if D.d["k"].get("scar_age", 1) else kind[:, 0]
	new = np.bincount(f.ravel(), np.repeat(fresh[cut], 3), len(v)) / np.maximum(mine * many, 1)
	key, back = np.unique(np.floor(v / 0.15).astype(int), axis=0, return_inverse=True)
	look = np.maximum(K.told(((key + 0.5) * 0.15,), (low[0], low[1], low[2][:, 5:6]), 0), 0)[back.ravel()]
	hid = inside.at(v)
	zone = np.where(hid, 0, np.where(look < 0.04, 1, 2))		# (in a neighbour; where nobody looks; seen)
	w = D.m["weight"]
	if "near" in w:
		zone = np.where((zone == 2) & (np.minimum(nearest(D.m.get("stand"), v), nearest(w.get("beside", np.zeros((0, 3))), v)) < w["near_m"]), 3, zone)
	n, big = K.faces_of(v, f)
	of = zone[f].max(1)
	m2 = [float(big[of == z].sum()) for z in range(4)]
	turned = np.where(ok, np.arccos(np.clip((n[two[:, 0]] * n[two[:, 1]]).sum(1), -1, 1)), 0)
	edge = float((np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) * (turned > 0.38) * (np.maximum(of[two[:, 0]], of[two[:, 1]]) > 1)).sum())
	np.savez(D.stem + ".%d.fine.npz" % i, at=v, tri=f, told=np.stack((step(0.3, 0.9, mine), new, look, zone), 1).astype(F), base=frame[0], base_tri=frame[1], base_more=frame[2].astype(F))
	return {"m2": m2, "edge_m": edge, "triangles": len(f), "seen": int((of > 1).sum()), "fallen": fallen, **held()}


def mend(D, i, bodies):
	"""What the last test found on a block, taken from it as it was kept."""
	path = D.stem + ".%d.fine.npz" % i
	with np.load(path) as z:
		q = {w: z[w] for w in z.files}
	raw = [{**hull(b), "n": n} for n, b in enumerate(bodies)]
	k = {**D.d["k"], "least_m3": 0.02}
	(v, f, cut), hit = less((q["at"], q["tri"], np.zeros(len(q["tri"]), np.int32)), K.finished(raw, k, D.p["seed"] + 391), list(range(1, len(raw) + 1)), k)
	of, gone = K.shells(v, f), np.zeros(len(f), bool)		# (and what is a shell of its own in there goes whole: a hull left its rim)
	size = np.bincount(of)
	for b in bodies if len(f) else ():		# (a small block may be taken whole)
		b = np.asarray(b["corners"] if isinstance(b, dict) else b)
		out = ((v < b.min(0) - 0.15) | (v > b.max(0) + 0.15)).any(1)[f].any(1)
		gone |= (np.bincount(of, out) == 0)[of] & (of != size.argmax())
	if gone.any():
		used, back = np.unique(f[~gone], return_inverse=True)
		v, f, cut = v[used], back.reshape(-1, 3), cut[~gone]
	if hit or gone.any():
		x = K.told((v,), (q["at"], q["tri"], q["told"].astype(np.float64)))
		on = np.zeros(len(v), bool)
		on[f[cut > 0]] = True
		x[on, 0], x[on, 1], x[:, 3] = 1.0, 0.12, np.round(x[:, 3])
		np.savez(path, **{**q, "at": v, "tri": f, "told": x.astype(F)})
	return {"hit": len(hit), "shells": int(gone.sum()), **held()}


def fewer(at, tri, x, on, many):
	"""No more triangles than that, taken from this zone of points alone; their numbers go with them (four a point)."""
	if len(tri) <= many or not on.any():
		return at, tri, x
	m = R.mesh_of("whole", at, tri)
	m.attributes.new("told", "FLOAT_COLOR", "POINT").data.foreach_set("color", x.astype(F).ravel())
	o = bpy.data.objects.new("whole", m)
	bpy.context.scene.collection.objects.link(o)
	less_ = o.modifiers.new("fewer", "DECIMATE")
	if not on.all():
		o.vertex_groups.new(name="on").add(np.flatnonzero(on).tolist(), 1.0, "REPLACE")
		less_.vertex_group, less_.vertex_group_factor = "on", 1000.0		# (less, and one zone's thinning eats the others: the crown came out at 1.45 M for the 0.92 M asked)
	less_.ratio = many / len(tri)
	bpy.context.view_layer.update()
	got = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
	at, tri = R.arrays(got)
	x = np.empty(4 * len(at), F)
	got.attributes["told"].data.foreach_get("color", x)
	bpy.data.objects.remove(o)
	for q in (m, got):
		bpy.data.meshes.remove(q)
	return at.astype(np.float64), tri, x.reshape(-1, 4)


def thin(D, i, want):
	"""One block given its weight, its matters, its picture and its normals: <stem>.<i>.thin.npz. want: triangles for each zone (in a neighbour, unseen, seen, seen from near)."""
	with np.load(D.stem + ".%d.fine.npz" % i) as z:
		at, tri, x, frame = z["at"], z["tri"], z["told"], (z["base"], z["base_tri"], z["base_more"].astype(np.float64))
	for one in range(4):
		zone = np.round(x[:, 3])
		face = zone[tri].max(1)
		at, tri, x = fewer(at, tri, x, zone == one, int((face != one).sum() + min((face == one).sum(), want[one])))
	m = K.told((at,), frame)
	# (up to "cream" the first matter may be a mere tone of an old face: it says no age)
	was = np.clip(m[:, 2], 0, 1) * D.d["k"].get("scar_age", 1)
	on, new = x[:, 0], younger(x[:, 1], was * (was > 1.02 * D.c["weather"].get("tones", {}).get("cream", 0.0)))
	n = R.normals(at, tri)
	m[:, 2] = m[:, 2] * (1 - on) + new * on
	m[:, 3:6] *= (1 - on * np.clip(0.35 + 0.65 * new, 0, 1))[:, None]
	m[:, 9] = D.d["blocks"][i]["number"]
	m[:, 10:13] = np.where((on > 0)[:, None], n, m[:, 10:13])
	return dressed(D, i, at, tri, m[:, 2:6], m[:, 6:], np.round(x[:, 3])[tri].min(1) > 1.5)


def dressed(D, i, at, tri, colour, frame, seen):
	c, p = D.c, D.p
	colour = S.roofed(c, p, at, tri, colour)
	if D.m.get("reach") is not None:
		around = D.beside(at.min(0) - 1, at.max(0) + (1, 1, 60), i)
		tree = BVHTree.FromPolygons(at.tolist() + around[0].tolist(), tri.tolist() + (around[1] + len(at)).tolist())
		colour = S.sheltered(c, D.m["reach"], p["seed"], at, tri, colour, tree)
	if D.m.get("hollows"):
		colour = stone_shells.wetted(p, D.m["hollows"], at, colour)
	# (a face that meets its own block's back going out from it is turned: inside a neighbour it is nobody's)
	n, big = K.faces_of(at, tri)
	tree, rng = BVHTree.FromPolygons(at.tolist(), tri.tolist()), np.random.default_rng(3)
	big = big * seen
	pick = rng.choice(len(tri), min(4000, len(tri)), p=big / big.sum()) if seen.any() else np.zeros(0, int)
	wrong = crumbs = 0
	for q, w in zip(at[tri[pick]].mean(1), n[pick]):
		hit = tree.ray_cast(Vector(q + 0.003 * w), Vector(w))
		back = hit[0] is not None and hit[1].dot(Vector(w)) > 1e-3
		wrong += back and hit[3] > 0.05
		crumbs += back and hit[3] <= 0.05
	up = np.array((0.0, 0.0, stone_shells.top_of(p) if p.get("ladder_from_m") or p.get("on_bed") else 0.0))		# (one bed, one picture: the storeys of a bed read it from its head)
	spot, own, uv, old = S.dressed(c, at - up, tri, frame)
	space = D.m.get("space")
	out = at if space is None else space.world(at)
	group, of, ns = K.corners(out, tri, c["breaks"]["angle"])
	key, back = np.unique(own.ravel() * len(ns) + group.ravel(), return_inverse=True)
	own, group = key // len(ns), key % len(ns)
	np.savez(D.stem + ".%d.thin.npz" % i, at=out[of[group]].astype(F), n=ns[group], colour=np.round(np.clip(colour[of[group]], 0, 1) * 255).astype(np.uint8), uv=uv[own], tri=back.reshape(-1, 3), solid=at, solid_tri=tri, looked=seen)
	return {"triangles": len(tri), "m2": float(big.sum()), "inside_out": wrong / max(len(pick), 1), "crumbs": crumbs / max(len(pick), 1), **held()}


def stone(D, i, body=None, by=1.0):
	"""What fell in a shaft and stayed: one of the mass's own stones; or one more, for a shaft the last test found (its corners)."""
	if body is None:
		at, tri, of = D.d["stones"][i]
	else:
		at, tri = K.finished([{**hull(body), "n": i}], D.d["k"], D.p["seed"] + 491)[0]
		mid = at.mean(0)
		of = min(range(len(D.d["blocks"])), key=lambda n: np.linalg.norm(np.maximum(np.maximum(D.boxes[n][0] - mid, mid - D.boxes[n][1]), 0)))
	at = at.mean(0) + by * (at - at.mean(0))
	q = D.d["blocks"][of]
	x = K.told((at,), (q["base"][0], q["base"][1], np.c_[q["base"][2]]))
	frame = np.c_[at, np.full(len(at), q["number"]), R.normals(at, tri), np.zeros(len(at))]
	return dressed(D, len(D.d["blocks"]) + i, at, tri, np.c_[np.full(len(at), 0.12), np.zeros((len(at), 2)), np.full(len(at), 0.4)] + 0 * x[:, :1], frame, np.ones(len(tri), bool))


# ---------------------------------------------------------------- a process

def main():
	a = json.loads(sys.argv[sys.argv.index("--") + 1])
	with open(a["rock"], encoding="utf-8") as f:
		c = json.load(f)
	say = lambda q: print("@@" + json.dumps(q), flush=True)
	if a["do"] == "draft":
		import importlib
		with open(a["mass"], encoding="utf-8") as f:
			m = json.load(f)
		S.dialled(c)
		made = importlib.import_module(m["maker"]).mass_of(c, m, a["stem"])
		tell("the mass:", {"blocks": len(made["blocks"])})
		say({**draft(c, made, a["stem"], a["python"]), "seconds": round(stone_relief.time.time() - stone_relief.CLOCK, 1), **held()})
		return
	D = Drafted(a["stem"])
	say({"ready": True})
	for line in sys.stdin:
		q = json.loads(line)
		t = stone_relief.time.time()
		got = fine(D, q["block"]) if q["do"] == "fine" else stone(D, q["block"], q.get("body"), q.get("by", 1.0)) if q["do"] == "stone" else mend(D, q["block"], q["bodies"]) if q["do"] == "mend" else thin(D, q["block"], q["want"])
		say({**got, "seconds": round(stone_relief.time.time() - t, 1)})


if __name__ == "__main__":
	main()
