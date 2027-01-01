"""THE MASSES A WALL IS MADE OF, and what weather and colour do to them, for rock_engine.py (mass_of and what it calls). In Blender (its own numpy, no other package)."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places
import stone_cuts as K
import stone_mesh as R
from rock_tests import celled
import stone_blocks
import stone_loose
import stone_sheets
import stone_shells
from stone_relief import F, hashed, lattice, noise3, scoops, spread, step, tell


def about(axis, degrees):
	return np.array(Matrix.Rotation(math.radians(degrees), 3, axis))


# ---------------------------------------------------------------- the wall composed

def placed(p, c, x, y, z):
	"""A spot of the flat wall (along it, into it, up) on the piece's own line: straight, or turned round a corner. Its place and its yaw."""
	turn, over = p.get("turn_deg", 0.0), p.get("turn_m", 1.0)
	if not turn:
		return np.array((x, y, z)), 0.0
	r = over / math.radians(turn)
	t = min(max(x / over + 0.5, 0), 1) * math.radians(turn)
	at = np.array((r * math.sin(t), r - r * math.cos(t)))
	ahead = np.array((math.cos(t), math.sin(t)))
	at = at + ahead * (x - (t / math.radians(turn) - 0.5) * over if abs(x) > over / 2 else 0) + np.array((-ahead[1], ahead[0])) * y
	return np.array((at[0], at[1], z)), math.degrees(t)


def rank(box, others):
	"""One scar crosses blocks that lap: each has a face of it, in one plane, and the two would flicker. The first keeps it as it is, one that laps into it takes it a set-back deeper, and so on: a scar steps at a joint. box: this block's; others: [(box, rank)] of the blocks it was taken from already."""
	had = {r for (lo, hi), r in others if (box[0] < hi).all() and (box[1] > lo).all()}
	return next(r for r in range(99) if r not in had)


def deeper(cut, box, had, far):
	"""A scar of the masses as this one takes it: rank, so many set-backs deeper."""
	r = rank(box, had)
	had.append((box, r))
	return {**cut, "planes": [(np.asarray(co, float) + np.asarray(no, float) / np.linalg.norm(no) * r * far, no) for co, no in cut["planes"]]} if r else cut


def convex(planes, half=60.0):
	"""The solid under all these planes ([a point, its outward normal]), as a bmesh."""
	import bmesh
	bm = bmesh.new()
	bmesh.ops.create_cube(bm, size=2 * half)
	for co, no in planes:
		got = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
		rim = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
		if len(rim) > 2:
			bmesh.ops.edgeloop_fill(bm, edges=rim)
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
	return bm


def hewn(planes, scars, cell, fine_m, solver="MANIFOLD"):
	"""A mass of rock: what is under its planes less the union of its scars, cut on an even grid (fine_m from its front, four times as coarse behind). Points, triangles, and how freshly broken each point is."""
	import bmesh
	bm = convex(planes)
	m = bpy.data.meshes.new("mass")
	bm.to_mesh(m)
	bm.free()
	o = bpy.data.objects.new("mass", m)
	bpy.context.scene.collection.objects.link(o)
	gone, group = [o], bpy.data.collections.new("scars")
	for cut in scars:
		bm = convex(cut["planes"])
		if len(bm.faces) < 4:
			bm.free()
			continue
		t = bpy.data.meshes.new("scar")
		bm.to_mesh(t)
		bm.free()
		q = bpy.data.objects.new("scar", t)
		group.objects.link(q)
		gone.append(q)
	if len(gone) > 1:		# (all in one cut: one after another, the engine of the cuts read its own last answer and now and then left one out)
		way = o.modifiers.new("less", "BOOLEAN")
		way.operation, way.solver, way.operand_type, way.collection = "DIFFERENCE", solver, "COLLECTION", group
	bpy.context.view_layer.update()
	bm = bmesh.new()
	bm.from_object(o, bpy.context.evaluated_depsgraph_get())
	for q in gone:
		bpy.data.objects.remove(q)
	bpy.data.collections.remove(group)
	if not bm.verts:
		return None
	v = np.array([q.co for q in bm.verts])
	lo, hi = v.min(0), v.max(0)
	lines = [(0, np.arange(lo[0] + cell, hi[0], cell)), (2, np.arange(lo[2] + cell, hi[2], cell)), (1, np.r_[np.arange(lo[1] + cell, min(lo[1] + fine_m, hi[1]), cell), np.arange(lo[1] + fine_m, hi[1], 4 * cell)])]
	for axis, spots in lines:
		no = np.eye(3)[axis]
		for x in spots:
			bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * x, plane_no=no)
	bmesh.ops.triangulate(bm, faces=bm.faces[:])
	bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-3)
	bm.verts.index_update()
	at = np.array([q.co for q in bm.verts])
	tri = np.array([[q.index for q in f.verts] for f in bm.faces])
	bm.free()
	tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 2] != tri[:, 0])]
	fresh = np.zeros(len(at))
	for cut in scars:
		off = np.max([(at - co) @ (np.array(no) / np.linalg.norm(no)) for co, no in cut["planes"]], 0)
		fresh = np.maximum(fresh, (np.abs(off) < 0.03) * cut["fresh"])
	return at, tri, fresh


def hewn_true(planes, cuts, cell, fine_m, seed):
	"""hewn, its volume held against the planes': the engine of the cuts now and then leaves one out in silence (a block kept 850 m3 it had lost, others hung under the roof as boards). Then every cut is moved by a hair and it is asked again. What hewn gives, the cuts that reach this block, and how far off the best one stayed, in m3."""
	told = lambda q: [(np.array(co, float), np.array(no, float)) for co, no in q]
	planes, cuts = told(planes), [{**q, "planes": told(q["planes"])} for q in cuts]
	luck_ = np.random.default_rng(seed)
	bare = hewn(planes, [], 1e3, fine_m)
	if bare is None:
		return None, [], 0.0
	lo, hi = bare[0].min(0), bare[0].max(0)
	p = luck_.uniform(lo, hi, (240000, 3))
	p = p[np.all([(p - co) @ no <= 0 for co, no in planes], 0)]
	whole = float(np.einsum("ij,ij->i", bare[0][bare[1][:, 0]], np.cross(bare[0][bare[1][:, 1]], bare[0][bare[1][:, 2]])).sum()) / 6		# (the points say a share of a volume that is known: counted in their box, a block with no cut at all was told 29 m3 off)
	kept, left = [], np.ones(len(p), bool)
	for q in cuts:
		on = np.all([(p - co) @ no <= 0 for co, no in q["planes"]], 0)
		if (on & left).any():		# (a cut that takes nothing more is only one more chance to fail)
			kept.append(q)
			left &= ~on
	true, best = left.mean() * whole if len(p) else whole, None
	blur = 3 * whole * math.sqrt(max(left.mean() * (1 - left.mean()), 0.0) / len(p)) if len(p) else 0.0		# (three times what so few points can be wrong by)
	if true < 0.02:		# (not a failure: the cuts take all of it)
		return None, kept, None
	def tried(some, cell, turn=0):
		try:
			return hewn(planes, some, cell, fine_m, "EXACT" if turn % 2 else "MANIFOLD")
		except IndexError:		# (the engine left nothing at all)
			return None
	for turn in range(8):
		some = [{**q, "planes": [(co + no * luck_.uniform(-0.004, 0.02) * (turn > 0), no) for co, no in q["planes"]]} for q in kept]
		got = tried(some, 1e3, turn)
		m3 = 0.0 if got is None or len(got[1]) < 4 else float(np.einsum("ij,ij->i", got[0][got[1][:, 0]], np.cross(got[0][got[1][:, 1]], got[0][got[1][:, 2]])).sum()) / 6
		off = abs(m3 - true)
		if best is None or off < best[0]:
			best = off, some, turn
		if off < max(0.005 * true, 0.3) + blur:
			break
	return tried(best[1], cell, best[2]), best[1], max(0.0, best[0] - blur)


def levels_of(c, own, a, b, thin=(0.35, 1.25)):
	"""The levels rock parts at between a and b metres under the head: its beds, its partings and its joints, and where none is near, a thin bed's own; unequal."""
	told = sorted({round(float(v), 3) for q in [*c.get("ladder", ()), *c.get("partings", ())] for v in q[:2]} | {float(v) for v in c["masses"].get("joints_m", ())})
	out = [a]
	for v in [*(v for v in told if a + 0.3 < v < b - 0.3), b]:
		while v - out[-1] > thin[1]:
			out.append(out[-1] + min(own.uniform(*thin) * own.choice((1.0, 1.0, 1.7)), v - out[-1] - 0.3))
		if v - out[-1] > 0.2 or v == b:
			out.append(v)
	return out


def bitten(own, x0, x1, y0, y1, head, low, ends=(1, 1, 1, 1), much=1.0):
	"""WHAT THE YEARS TOOK OF A BED ONE SEES FROM ABOVE: its head and its edges, never one plane nor one line from end to end. Along each side open to the air (ends: left, right, front, back) pieces are gone, each its own length, in as far as it broke and down to a leaf of the bed; from the sides inward leaves of a hand's
	thickness came off in broad sheets; and rain stood in shallow pans. Closed cutters for hewn(), x to the right, y inward."""
	out, tall, wide, long_ = [], head - low, x1 - x0, y1 - y0
	leaves = [d for d in np.cumsum(own.uniform(0.1, 0.36, 12)) if d < 0.8 * tall]
	if not leaves:
		return out
	def put(planes, x, z):
		out.append({"fresh": 0.0, "x": x, "z": z, "deep": 0.3, "planes": planes})
	for side, on in enumerate(ends):
		if not on:
			continue
		along, across = (long_, wide) if side < 2 else (wide, long_)
		s = own.uniform(-0.6, 0.0)
		while s < along - 0.3:
			run = float(np.clip(own.lognormal(math.log(1.25), 0.5), 0.45, 0.45 * along + 0.6))
			if own.random() < 0.8:
				in_ = min(own.lognormal(math.log(0.42 if side < 3 else 1.1), 0.65) * much, 0.4 * across)
				d = float(own.choice(leaves[:max(1, len(leaves) - (side < 3))] if own.random() < 0.75 else leaves))
				m, turn = s + run / 2, own.normal(0, 0.38)
				spot, no = {0: ((x0 + in_, y0 + m), (1, turn)), 1: ((x1 - in_, y0 + m), (-1, turn)), 2: ((x0 + m, y0 + in_), (turn, 1)), 3: ((x0 + m, y1 - in_), (turn, -1))}[side]
				far = np.array((0.0, 1.0) if side < 2 else (1.0, 0.0))
				tilt = own.uniform(0.0, 0.1)
				z = head - d
				planes = [((*spot, z), (*no, -own.uniform(0.05, 0.8))), ((*spot, z), (tilt * no[0], tilt * no[1], -1))]
				for w in (-1, 1):
					planes.append(((spot[0] + w * far[0] * (run / 2 + 0.04), spot[1] + w * far[1] * (run / 2 + 0.04), z), (w * far[0] + own.uniform(-1.0, 0.1) * -no[0], w * far[1] + own.uniform(-1.0, 0.1) * -no[1], -own.uniform(0.0, 0.6))))
				put(planes, (spot[0] - run - across, spot[0] + run + across), (z, head))
			s += run
	for n in range(int(1 + much * wide * long_ / 26)):		# (sheets off the head: each begins at an edge and dies out, or ends on a joint)
		x, y, size = own.uniform(x0, x1), own.uniform(y0, y1), own.uniform(0.9, 2.6)
		d = float(own.choice(leaves[:2])) * own.uniform(0.5, 1.0)
		a = own.uniform(0, 2 * math.pi)
		planes = [((x, y, head - d), (own.uniform(-0.035, 0.035), own.uniform(-0.035, 0.035), -1))]
		for i in range(6):
			b = a + i * math.pi / 3 + own.uniform(-0.3, 0.3)
			planes.append(((x + size * own.uniform(0.6, 1.25) * math.cos(b), y + size * own.uniform(0.6, 1.25) * math.sin(b), head - d), (math.cos(b), math.sin(b), -own.uniform(0.1, 0.9))))
		put(planes, (x - 2 * size, x + 2 * size), (head - d, head))
	for n in range(int(much * wide * long_ / 14)):		# (pans)
		x, y, size, d = own.uniform(x0, x1), own.uniform(y0, y1), own.uniform(0.18, 0.6), own.uniform(0.03, 0.1)
		planes = [((x, y, head - d), (own.uniform(-0.05, 0.05), own.uniform(-0.05, 0.05), -1))]
		for i in range(8):
			b = i * math.pi / 4 + own.uniform(-0.2, 0.2)
			planes.append(((x + size * own.uniform(0.7, 1.2) * math.cos(b), y + size * own.uniform(0.7, 1.2) * math.sin(b), head - d), (math.cos(b), math.sin(b), -own.uniform(1.5, 4.0))))
		put(planes, (x - 1, x + 1), (head - d, head))
	return out


def hewn_whole(planes, cuts, cell, seed, tries=12):
	"""hewn_true, asked again on another grid until its skin is closed and the solver reads it: many cuts at the same beds leave corners a hair apart, and a block that is not closed refuses in silence every cutter after."""
	best = None
	for n in range(tries):
		own = np.random.default_rng(seed + n)
		some = [q for q in cuts if n < 3 or own.random() > 0.05 * (n - 2)]		# (no grid closes it: two of its cuts end on one line. It goes without a few of them, others each time)
		got = hewn_true(planes, some, cell * (1 + 0.017 * n), 6.0, seed + n)[0]
		if got is None:
			return None
		v, f = got[0], got[1]
		if K.whole(f, len(v)):
			half = K.solid([((v.min(0) + v.max(0)) / 2 + s * np.ptp(v, axis=0) * np.eye(3)[a] * (0.6 if (a, s) != (0, -1) else 0.03), s * np.eye(3)[a]) for a in range(3) for s in (-1, 1)], (v.min(0) + v.max(0)) / 2, float(np.ptp(v, axis=0).max()) * 4)
			rest = K.taken(v, f, [half], (np.zeros(len(f), np.int32), [1]))
			if len(rest[1]) > 3 and K.whole(rest[1], len(rest[0])):
				return got
			best = best or got
	tell("a mass no grid closes:", {"cuts": len(cuts), "tries": tries, "whole": best is not None})
	return best or got


def massed(p, c):
	"""A cliff of a rock in level beds, as its own masses: columns that run through its beds or break at a strong ledge, each at its own depth; clefts between some; the hollows where a slab fell, each under a bed that held;
	flakes still leaning on the face. THE BEDS are not here: they are the relief's (limestone), the same levels under the head of every piece, so that they run on from one mass and one piece to the next.
	"cols": [wide, out (below 0: in front), how many metres of the head are gone, "through": it breaks nowhere, {"yaw": degrees its face looks to the right, "aside": how far it leans to the right a metre up, "flare": [left, right] how much each of its sides opens to who stands in front: a cleft beside it narrows inward}]; one narrower than 3 m, or 3 m or more in, is a cleft.
	"back": [[metres under the head, how far in]]: the whole face goes back or comes out with its height. "stones": [from, to (-0.5 to 0.5), out, its head and its foot under the head, how deep, "yaw", "slope": how far its bed has tipped]: a mass by itself (a slab wedged in a cleft, a thick bed that stands out). "roof": {"under_m": where the hollow under it begins, "beds": [[from, to, metres under the head, at beds of the rock; [[from, to along (-0.5 to 0.5), how far it stands out]]]]}. "parted": its thick beds have come apart in thin ones, at the rock's levels ("partings"). "masses", "breaks": its own numbers. "scars": [where along (-0.5 to 0.5), wide, its roof under the head, high, deep, how fresh].
	"stepped": its own scars are what fell slab by slab: a stair of beds and joints, never one hole with one back. "wings": {"out_m", "in_m": [from, to]}: THE JOIN WITH WHO STANDS BESIDE IT: under the neighbour, behind this piece's own end, the wall goes on bed by bed, each at its own depth, and the end's arris is broken at the beds: what is left between two pieces is a joint with a bottom. "worn": the banks of its head ("stones" and the first row of its roof) are old: bitten."""
	k, rng, D = {**c["masses"], **p.get("masses", {})}, np.random.default_rng(p["seed"]), p["high_m"]
	W, out, r, a_, f_ = p["wide_m"], [], p.get("roof"), k["arris"], k["fold"]
	cols = [q[:2] + [q[2], "through" in q, next((x for x in q if isinstance(x, dict)), {})] for q in p["cols"]]
	joints = np.array([t for t in k["joints_m"] if t < D - 2.0])
	wide = np.array([q[0] for q in cols], float)
	xs = np.r_[0, np.cumsum(wide * W / wide.sum())] - W / 2
	batter = math.tan(math.radians(k["lean_deg"]))
	line = [min(cols[max(n - 1, 0)][1], cols[min(n + 1, len(cols) - 1)][1]) if (col[0] < 3.0 or col[1] >= 3.0) else col[1] for n, col in enumerate(cols)]		# (a cleft's is its neighbours')
	set_back = lambda d: float(np.interp(d, *zip(*p["back"]))) if "back" in p else 0.0
	of = lambda x: int(np.clip(np.searchsorted(xs, x) - 1, 0, len(cols) - 1))
	turned_ = [math.tan(math.radians(q[4].get("yaw", 0.0))) for q in cols]
	base = lambda x, d: line[of(x)] + (x - (xs[of(x)] + xs[of(x) + 1]) / 2) * turned_[of(x)] - batter * d + set_back(d)		# (the face's own line: out as it goes down, and as its column is turned: a hollow told from the middle of a turned face bit it by one corner, a triangle)
	def hollow(x, w, under, high, deep, fresh, out_at_foot=0.0):
		"""Its roof level, its sides and its floor broken on a slant, its back a plane of its own."""
		z, lean, away = D - under, rng.uniform(-0.15, 0.6, 2), rng.uniform(0.5, 1.7, 2)
		if "slant" in k:		# (its two sides lean one way: a scar, never a frame)
			own = np.random.default_rng(int(abs(x) * 1000) + p["seed"] + 77)
			lean = np.array((1, -1)) * own.choice((-1, 1)) * own.uniform(*k["slant"])
		said = {"fresh": fresh, "x": (x - w / 2 - 1, x + w / 2 + 1), "z": (z - high, z), "deep": deep, "planes": [((x - w / 2, 0, z - high / 2), (-1, -away[0], lean[0])), ((x + w / 2, 0, z - high / 2), (1, -away[1], lean[1])),
			((x, 0, z), (rng.uniform(-0.03, 0.03), rng.uniform(-0.05, 0.12), 1)), ((x, 0, z - high), (rng.uniform(-0.35, 0.35), -rng.uniform(0.2, 0.9), -1)), ((x, base(x, under + 0.3) + deep, z - 0.3), (rng.uniform(-0.22, 0.22) * (1 + out_at_foot), 1, -batter - out_at_foot * deep / high + rng.uniform(-0.08, 0.04)))]}
		if "corners" in k:		# (a slab breaks out with its corners held: the hole is no window. Dealt apart: what comes after keeps its own draws)
			own = np.random.default_rng(int(abs(x) * 1000) + p["seed"])
			for side in (-1, 1):
				for up, much in ((1, k["corners"][0]), (-1, k["corners"][1])):
					turn = own.uniform(0.35, 1.2)
					a = own.uniform(0.15, 1.0) * much
					said["planes"].append(((x + side * w * (0.5 - 0.5 * a), 0, z - high / 2 + up * high / 2 * own.uniform(0.75, 1.0)), (side * math.sin(turn), own.uniform(-0.5, 0.1), up * math.cos(turn))))
			said["planes"].append(((x + own.uniform(-0.2, 0.2) * w, base(x, under) + own.uniform(0.0, 0.3) * deep, z), (own.uniform(-0.25, 0.25), own.uniform(0.25, 0.8), 1)))		# (its roof climbs out to the face)
		return said
	def stair(x, w, under, high, deep, fresh):
		"""What fell slab by slab under a bed that held: at each level the slabs between two joints went, each to its own depth, the deepest under the roof; the foot comes out to the face. No side is one line, no back one plane."""
		own, some = np.random.default_rng(int(abs(x) * 1000) + p["seed"] + 79), []
		lv, joints_ = [under], np.sort(own.uniform(-0.36, 0.36, max(1, int(w / 3.2)))) * w
		for v in levels_of(c, own, under, under + high, (0.5, 2.4))[1:-1]:		# (slabs of a hand and of a man one over the other, few joints through them: courses of one height with a joint each were a mason's)
			if v - lv[-1] > own.choice((0.25, 0.6, 1.3, 2.2)):
				lv.append(v)
		lv.append(under + high)
		ends = [own.uniform(0.0, 0.2) * w, own.uniform(0.0, 0.2) * w]
		for i, (d0, d1) in enumerate(zip(lv, lv[1:])):
			h = ((d0 + d1) / 2 - under) / high
			for e in (0, 1):
				if own.random() < 0.65:		# (a side goes from joint to joint: some beds share it, most do not; under the roof it closes)
					ends[e] = (own.uniform(0.0, 0.17) + 0.26 * own.uniform(0.4, 1.0) * max(0.0, 1 - 2.2 * h) + 0.2 * own.random() * max(0.0, h - 0.6)) * w
			a, b = x - w / 2 + ends[0], x + w / 2 - ends[1]
			cuts = [a, *(x + j + own.uniform(-0.12, 0.12) for j in joints_ if a + 0.5 < x + j < b - 0.5 and own.random() < 0.5), b]
			for x0, x1 in zip(cuts, cuts[1:]):
				far = deep * (1 - 0.8 * h ** 1.15) * own.uniform(0.62, 1.0) * (0.75 if (x0 == a) != (x1 == b) else 1.0)
				if far < 0.12 or own.random() < 0.08:
					continue
				xm, zm = (x0 + x1) / 2, D - (d0 + d1) / 2
				some.append({"fresh": fresh * own.uniform(0.4, 1.3), "x": (x0 - 1, x1 + 1), "z": (D - d1, D - d0), "deep": far, "planes": [((xm, base(xm, (d0 + d1) / 2) + far, zm), (own.uniform(-0.3, 0.3), 1, -batter + own.uniform(-0.16, 0.1))), ((xm, 0, D - d0 + 0.03), (own.uniform(-0.03, 0.03), own.uniform(-0.02, 0.14), 1)),
					((xm, 0, D - d1 - 0.03), (own.uniform(-0.03, 0.03), -own.uniform(0.0, 0.16), -1)), ((x0 - 0.04, 0, zm), (-1, -own.uniform(0.1, 1.3), own.uniform(-0.35, 0.35))), ((x1 + 0.04, 0, zm), (1, -own.uniform(0.1, 1.3), own.uniform(-0.35, 0.35)))]})
		return some
	scars = [hollow(at * W, w, under, high, deep, fresh) for at, w, under, high, deep, fresh in p.get("scars", [])]
	if p.get("stepped"):
		scars = [q for one in p.get("scars", []) for q in stair(one[0] * W, *one[1:])]
	for _ in range(int(round(k["hollows_100m2"] * W * D / 100))):
		w = float(np.clip(rng.lognormal(math.log(k["hollow_m"]), 0.45), 2.2, 8.0))		# (its back comes out to the face again at its foot: a slab that slid, never a niche)
		x = xs[rng.integers(1, len(xs) - 1)] + rng.uniform(-1, 1) if len(xs) > 2 and rng.random() < 0.4 else rng.uniform(-0.48, 0.48) * W		# (at an arris more than elsewhere)
		heads = joints[joints > r["under_m"] + 3.0] if r else joints
		if not len(heads):		# (no joint so high in so low a mass: nothing fell from under one)
			continue
		under, high, deep = rng.choice(heads), w * rng.uniform(0.5, 1.5), rng.uniform(*k["hollow_deep_m"]) * min(1.0, 0.3 + w / 6)
		if "slot_m" in k:		# (one deep hollow a piece, its own "scars": the others are a long low slot under a bed, or a scar too shallow to be dark. A hole as high as it is deep was a window at 60 m)
			own = np.random.default_rng(int(w * 1000) + p["seed"] + 78)
			if own.random() < k["slots"]:
				w, high = 1.4 * w, own.uniform(*k["slot_m"])
			else:
				deep = min(deep, k["scar_deep"][0] * min(w, high), k["scar_deep"][1])
		scars.append(hollow(x, w, under, high, deep, 0.85 * (rng.random() < k["young"]), 1.0))
	if "hollows_kept" in k:
		own, told = np.random.default_rng(p["seed"] + 5), len(scars) - int(round(k["hollows_100m2"] * W * D / 100))
		scars = scars[:told] + [q for q in scars[told:] if own.random() < k["hollows_kept"] * k.get("fallen", 1.0)]
	wings = p.get("wings")
	if wings:		# (the arris of an end that a neighbour stands beside: cut by the width alone it was a ruled line from foot to brow)
		own = np.random.default_rng(p["seed"] + 83)
		for side in (-1, 1):
			lv = levels_of(c, own, 0.0, D + 1.0, (0.5, 1.9))
			for d0, d1 in zip(lv, lv[1:]):
				if own.random() < 0.62:
					in_, x, zm = own.lognormal(math.log(0.5), 0.6), side * W / 2, D - (d0 + d1) / 2
					in_ = min(in_, 1.7)
					scars.append({"fresh": 0.12 * own.random(), "x": (x - 3, x + 3), "z": (D - d1, D - d0), "deep": 1.0, "planes": [((x - side * in_, 0, zm), (-side, own.uniform(-0.5, 0.25), own.uniform(-0.14, 0.14))), ((x, base(x - side * 0.5, (d0 + d1) / 2) + own.uniform(0.25, 1.2), zm), (-side * own.uniform(0.0, 0.7), 1, own.uniform(-0.12, 0.12))),
						((x, 0, D - d0 + 0.02), (own.uniform(-0.05, 0.05), own.uniform(-0.03, 0.1), 1)), ((x, 0, D - d1 - 0.02), (own.uniform(-0.05, 0.05), -own.uniform(0.0, 0.12), -1))]})
	def mass(x0, x1, y, head, low, lap, thin=False, deep=None, split=k["split"], turned=0.0, aside=0.0, slope=0.0, flare=(0.0, 0.0), square=1.0, worn=()):
		"""One closed block between two joints: a face or two, its arrises split off, what fell from it taken out."""
		xm, w, zm = (x0 + x1) / 2, x1 - x0, (head + low) / 2
		yaw = math.radians(rng.uniform(-1, 1) * k["yaw_deg"] + turned)
		planes = [((xm, y, zm), (math.sin(yaw), -math.cos(yaw), batter)), ((xm, k["deep_m"] if deep is None else y + deep, zm), (0, 1, 0)), ((xm, y, head), (square * rng.uniform(-0.07, 0.07) + slope, -square * rng.uniform(0.0, 0.16), 1)), ((xm, y, low - lap), (-slope, 0, -1)),
			((x0 - lap, y, zm), (-1, -square * rng.uniform(0.0, 0.3) - flare[0], rng.uniform(-1, 1) * k["side_lean"] + aside)), ((x1 + lap, y, zm), (1, -square * rng.uniform(0.0, 0.3) - flare[1], rng.uniform(-1, 1) * k["side_lean"] - aside))]
		if "side_m" in k and deep is None and not p.get("turn_deg"):		# (a neighbour is laid by this piece's width: its two ends stand where the width says and a lap further, from head to foot, whatever its joints drew)
			for i, end, x in ((4, x0, -W / 2), (5, x1, W / 2)):
				if abs(end - x) < k["shift_m"] + 0.01:
					planes[i] = ((x + (k["side_m"] if x > 0 else -k["side_m"]), y, zm), (planes[i][1][0], planes[i][1][1] * 0.4, 0.0))
		if not thin:
			for side, x in ((-1, x0), (1, x1)):
				for more in range(2):		# (a long break and a short one, or none)
					if rng.random() < split * (1 - a_["second"] * more):
						turn = math.radians(rng.uniform(*a_["turn_deg"]))
						planes.append(((x - side * rng.uniform(*a_["in"]) * min(w, a_["of_m"]), y, low + rng.uniform(0.1, 0.9) * (head - low)), (side * math.sin(turn), -math.cos(turn), rng.uniform(*a_["nods"]))))
			if w > f_["over_m"]:
				turn = math.radians(rng.uniform(*f_["turn_deg"])) * rng.choice((-1, 1))
				planes.append(((xm + rng.uniform(-1, 1) * f_["aside"] * w, y, zm), (math.sin(yaw + turn), -math.cos(yaw + turn), batter + rng.uniform(*f_["nods"]))))
			if rng.random() < k["shoulder"]:
				planes.append(((xm, y, head - rng.uniform(*k["shoulder_m"])), (rng.uniform(-0.4, 0.4), -0.75, rng.uniform(0.4, 0.9))))
		cut = [q for q in scars if q["x"][0] < x1 + 1 and q["x"][1] > x0 - 1 and q["z"][0] < head and q["z"][1] > low + 0.2]
		if "breaks" in c:
			box = np.array((x0 - lap - 0.3, low - lap - 0.3)), np.array((x1 + lap + 0.3, head + 0.3))
			cut = [deeper(q, box, q.setdefault("had", []), c["breaks"]["set_back_m"]) for q in cut]
		if worn:
			own = np.random.default_rng(p["seed"] + 89 + 7 * len(out))
			back_ = k["deep_m"] if deep is None else y + deep
			cut = cut + bitten(own, x0 - lap, x1 + lap, min(y, back_ - 0.5), back_, head, low, worn)
		got = hewn_whole(planes, cut, k["cell_m"], p["seed"]) if p.get("stepped") else hewn_true(planes, cut, k["cell_m"], 6.0, p["seed"])[0]
		if got is None:
			return
		at, tri, fresh = got
		young = 0.4 * (rng.random() < k["young"])
		fresh = np.maximum(fresh, young)
		way, off = np.eye(3), np.zeros(3)
		if p.get("turn_deg"):
			spot, turned = placed(p, c, xm, 0.0, 0.0)
			at = (at - (xm, 0, 0)) @ about("Z", turned).T + spot
			way = about("Z", turned)
			off = spot - way @ np.array((xm, 0, 0))
		out.append({"at": at, "tri": tri, "fresh": fresh.astype(F), "seed": len(out) + 97 * p["seed"] % 1000, "name": "mass", "bed": 0.0, "hewn": (planes, cut, young, way, off), "sides": (x0, x1, head, low)})
	for n, col in enumerate(cols):
		a, b, gone = xs[n], xs[n + 1], col[2]
		thin = b - a < 3.0 or col[1] >= 3.0
		breaks = [] if thin or col[3] else [t for t in p.get("tiers_m", k["tiers_m"]) if t < D - 5.0 and rng.random() < (1.0 if r and t <= r["under_m"] else k["breaks"])]
		if "breaks" in c:		# (a joint between two tiers is at no level of its neighbours': it would run from side to side like a ruled line)
			own = np.random.default_rng(p["seed"] * 31 + n)
			breaks = [t + (0 if r and t <= r["under_m"] else own.uniform(-1, 1) * c["breaks"]["tier_m"]) for t in breaks]
		bounds = [0.0] + breaks + [D + c["foot_m"]]
		for i, (d0, d1) in enumerate(zip(bounds, bounds[1:])):
			if d1 - gone < 1.0 or r and d1 <= r["under_m"] + 0.01:
				continue
			spots, crown = [a, b], i == 0 and not thin and d1 < 7.0
			if crown:
				while spots[-2] + k["crown_m"][0] * 1.6 < b:
					spots.insert(-1, min(spots[-2] + rng.uniform(*k["crown_m"]), b - 1.5))
			elif i and not thin:
				spots = [a + rng.uniform(-1, 1) * k["shift_m"], b + rng.uniform(-1, 1) * k["shift_m"]]
				if b - a > 7.0 and rng.random() < 0.5:
					spots.insert(1, a + (b - a) * rng.uniform(0.35, 0.65))
			for x0, x1 in zip(spots, spots[1:]):
				head = D - max(d0, gone, rng.choice(k["crown_gone_m"]) if crown else 0.0)
				if head - D + d1 < 0.8:
					continue
				mid = (max(d0, gone) + d1) / 2
				y = col[1] - batter * mid + set_back(mid) + rng.uniform(-1, 1) * (0 if thin else k["tier_out_m"])
				mass(x0, x1, y, head, D - d1, k["lap_m"], thin, turned=col[4].get("yaw", 0.0), aside=col[4].get("aside", 0.0), flare=col[4].get("flare", (0.0, 0.0)))
	for d0, d1, slabs in r["beds"] if r else ():		# (A ROOF'S BEDS ARE LONG BODIES, each with its own joints, over joints that are none of theirs: cut by the columns under them they were bricks in courses)
		for x0, x1, forth in slabs:
			under = [line[of(x)] for x in np.linspace(x0, x1, 9)[1:-1] * W]
			mass(x0 * W, x1 * W, float(np.mean(under)) - batter * (d0 + d1) / 2 - forth, D - d0, D - d1, k["lap_m"], square=0.06 if r.get("square") else 1.0, worn=(1, 1, 1, 1) if p.get("worn") and d0 == 0 else ())		# ("square": heads level and sides straight back, for a bed a river runs over and those it runs between. Drawn as the others, a head climbed 2 m in 11 and two neighbours met behind the lip: the river had to go through rock)
	for x0, x1, y, d0, d1, deep, turned, *slope in p.get("stones", ()):
		mass(x0 * W, x1 * W, y - batter * (d0 + d1) / 2, D - d0, D - d1, 0.0, deep=deep, turned=turned, slope=slope[0] if slope else 0.0, worn=(1, 1, 1, 1) if p.get("worn") else ())
	for _ in range(int(round(k["flakes_100m2"] * W * D / 100))):		# (a slab parted from the face behind it and not fallen: its head at a joint of the beds, its foot on one)
		x, w = rng.uniform(-0.45, 0.45) * W, rng.uniform(1.4, 4.8)
		n = of(x)
		if wide[n] < 3.0 or cols[n][1] >= 3.0:
			n += 1 if n + 1 < len(cols) else -1
		w = min(w, xs[n + 1] - xs[n] - 0.6)		# (on one column's face: over the next, that stands farther in, it hung in the air like a box)
		x = float(np.clip(x, xs[n] + 0.3 + w / 2, xs[n + 1] - 0.3 - w / 2))
		heads = joints[joints < D - 3.0]
		if not len(heads):
			continue
		top = rng.choice(heads)
		under = joints[joints > top + 1.0]
		foot = rng.choice(under[:4]) if len(under) and rng.random() < 0.7 else D + 1.0
		mass(x - w / 2, x + w / 2, base(x, (top + foot) / 2) - rng.uniform(0.15, 0.8), D - top, D - foot, 0.0, deep=2.6, split=0.9)
	if not p.get("turn_deg"):
		mass(-W / 2 + 1.2, W / 2 - 1.2, k["back_m"], D - 3.0, -c["foot_m"], 0.0, True)		# what closes the wall behind its joints
	if wings:
		from mathutils import Vector
		from mathutils.bvhtree import BVHTree
		count = np.cumsum([0] + [len(o["at"]) for o in out])
		tree = BVHTree.FromPolygons(np.concatenate([o["at"] for o in out]).tolist(), np.concatenate([o["tri"] + n for o, n in zip(out, count)]).tolist())
		own, (near, far) = np.random.default_rng(p["seed"] + 97), wings["in_m"]
		scars[:] = []
		for side in (-1, 1):
			lv, in_ = levels_of(c, own, own.uniform(0.2, 0.9), D + c["foot_m"], (0.8, 3.6)), own.uniform(near, far)
			some = [lv[0]]
			for v in lv[1:-1]:		# (beds of a man's height and more, a thin one between: at every level the rock knows it was a ladder of twenty rungs)
				if v - some[-1] > own.choice((0.5, 1.5, 2.2, 3.0)):
					some.append(v)
			lv = [*some, lv[-1]]
			for d0, d1 in zip(lv, lv[1:]):
				hits = [tree.ray_cast(Vector((side * (W / 2 - s), -60.0, D - min((d0 + d1) / 2, D - 0.3))), Vector((0, 1, 0)))[0] for s in (0.4, 1.2, 2.0)]		# (the face of its own end at that bed, what the bites left out)
				hits = [h.y for h in hits if h is not None]
				if not hits:
					continue
				step_ = own.uniform(0.2, 1.1) * own.choice((-1, 1))
				in_ = in_ + step_ if near <= in_ + step_ <= far else in_ - step_
				in_ = float(np.clip(in_, near, far))
				a, b = sorted((side * (W / 2 - 1.9), side * (W / 2 + wings["out_m"] + own.uniform(-0.3, 0.3))))
				mass(a, b, min(hits) + in_, D - d0, D - d1, 0.12, deep=max(k["back_m"], 5.0), split=0.5, turned=side * own.uniform(0, 12))
	for q in p.get("hollows", ()) if not p.get("turn_deg") else ():		# (THE JOINTS IN THE BACK OF A HOLLOW HAVE A BOTTOM: cut 5 m in, the masses' own joints stood open there to what closes the wall 3 m behind, black slots from floor to roof. One body more stands a forearm behind the hollow's back)
		if q.get("deep_m") and q.get("wide_m") and q.get("high_m"):
			y = base(q["at_m"], D - 1.0) + q["deep_m"] + 0.45
			if y + 0.6 < k["back_m"] + 0.5:
				mass(q["at_m"] - q["wide_m"] / 2 - 0.6, q["at_m"] + q["wide_m"] / 2 + 0.6, y, q.get("floor_m", 0.0) + q["high_m"] + 1.3, q.get("floor_m", 0.0) - c["foot_m"], 0.0, True, deep=k["back_m"] + 0.5 - y)
	if not p.get("turn_deg"):
		import rock_rails
		if "faces" in k:
			rock_rails.faced(out, p, c, k)
		if "rails" in k:
			rock_rails.unruled(out, p, c, k)
		for x0, x1, y, roof in rock_rails.slits(out, p, k):		# (a mass whose foot stops a hand over the ground, or a scar that opens under it, left a flat black slit several metres deep: under a roof that low nothing hollows a wall, the bed goes on)
			mass(x0 - 0.35, x1 + 0.35, y, roof + 0.3, -c["foot_m"], 0.0, True, deep=k["back_m"] + 1.0 - y)
	lean = np.array(((1, 0, -math.tan(math.radians(c["joints_lean_deg"]))), (0, 1, 0), (0, 0, 1)))
	for o in out:
		o["at"] = o["at"] @ lean.T if not p.get("turn_deg") else o["at"]
		if not p.get("turn_deg"):
			o["hewn"] = o["hewn"][:3] + (lean @ o["hewn"][3], lean @ o["hewn"][4])
	return [o for o in (freed(out, k, whole_=bool(p.get("stepped"))) if "sliver_m" in k else out) if len(o["tri"]) > 3]


def freed(blocks, k, turns=3, whole_=False):
	"""The masses without what is too thin to have stood ("sliver_m"): a needle or a board left between two hollows, or a wedge between a joint and a break, is sounded through all the masses together, and what is under that thickness for more than a hand is broken off
	(a box round each metre of it, one scar more of its mass)."""
	for turn in range(turns):
		at, tri, whose, n = [], [], [], 0
		for i, b in enumerate(blocks):
			at.append(b["at"])
			tri.append(b["tri"] + n)
			whose.append(np.full(len(b["tri"]), i))
			n += len(b["at"])
		at, tri, whose = np.concatenate(at), np.concatenate(tri), np.concatenate(whose)
		spot, face, m = sampled(at, tri, 60000, 5 + turn, -0.5)
		thick, flat = thickness(BVHTree.FromPolygons(at.tolist(), tri.tolist()), spot, m, 1.0)
		on = np.flatnonzero((thick >= 0) & (thick < k["sliver_m"]) & (flat > 0.7))
		cuts, gone = {}, 0
		for i in np.unique(whose[face[on]]):
			mine = on[whose[face[on]] == i]
			key = np.floor(spot[mine] / 1.2).astype(int)
			for one in np.unique(key, axis=0):
				s = mine[(key == one).all(1)]
				if len(s) < 2:
					continue
				q = np.concatenate((spot[s], spot[s] - m[s] * thick[s][:, None]))
				out_ = m[s] * np.sign(m[s] @ m[s[0]])[:, None]
				x = out_.mean(0) / np.linalg.norm(out_.mean(0))
				rest = (q - q.mean(0)) - ((q - q.mean(0)) @ x)[:, None] * x
				y = np.linalg.svd(rest, full_matrices=False)[2][0]
				z = np.cross(x, y)
				if max(np.ptp(q @ y), np.ptp(q @ z)) < 0.15:
					continue
				_, _, _, way, off = blocks[i]["hewn"]
				back = np.linalg.inv(way)
				cuts.setdefault(i, []).append({"fresh": 0.3, "planes": [(back @ (q.mean(0) + a * s_ * (np.abs((q - q.mean(0)) @ a).max() + more) - off), way.T @ (a * s_)) for a, more in ((x, 0.05), (y, 0.18), (z, 0.18)) for s_ in (1, -1)]})
				gone += 1
		tell("slivers:", {"turn": turn, "boxes": gone, "masses": len(cuts)})
		if not gone:
			break
		for i, new in cuts.items():
			b = blocks[i]
			planes, cut, young, way, off = b["hewn"]
			b["hewn"] = (planes, cut + new, young, way, off)
			got = hewn_whole(planes, cut + new, k["cell_m"], turn) if whole_ else hewn_true(planes, cut + new, k["cell_m"], 6.0, turn)[0]
			if got is not None:
				b.update(at=got[0] @ way.T + off, tri=got[1], fresh=np.maximum(got[2], young).astype(F))
			elif hewn_true(planes, cut + new, k["cell_m"], 6.0, turn)[2] is None:		# (all of it was too thin: it goes. A cut that failed leaves it as it was)
				b.update(at=b["at"][:0], tri=b["tri"][:0], fresh=b["fresh"][:0])
		blocks = [b for b in blocks if len(b["tri"])]
		if not blocks:		# (nothing is left to sound)
			break
	return [b for b in blocks if len(b["tri"])]


def loose(p, c):
	"""Stones that lie by themselves, and beds that come out of the ground ("loose": a list): {"size": [wide, deep, high], "at", "turn", "tilt" (degrees, about its own length), "rises" (degrees, across), "sides": how many, "breaks": how many corners are gone, "old": 0 to 1, how round rain has made it,
	"split": [where, how far its halves have parted, by how many degrees]}, or {"bed": [from, to], "x": [from, to], "y": [from, to], "blocks": how many}: one level bed, cut by its joints, its head a floor; "bitten": how much of its sides and its head the years took. "skin_to_m": how far under height 0 its skin is kept and seen (1.2; a pool's rock goes to the pool's bed: under the water one looks at it)."""
	rng, out = np.random.default_rng(p["seed"]), []
	def stone(size, at, turn=0.0, tilt=0.0, rises=0.0, sides=5, breaks=4, old=0.0, more=(), away=(0, 0, 0), spin=0.0, square_=0.25, bites=0.0):
		w, d, h = np.array(size) / 2
		planes = [((0, 0, h), (*rng.uniform(-0.07, 0.07, 2), 1)), ((0, 0, -h), (*rng.uniform(-0.07, 0.07, 2), -1))]
		first = rng.uniform(-0.2, 0.2)
		for n in range(sides):
			a = first + 2 * math.pi * n / sides + rng.uniform(-square_, square_)
			no = np.array((math.cos(a), math.sin(a), rng.uniform(-0.22, 0.22)))
			far = math.hypot(w * no[0], d * no[1]) * rng.uniform(0.86, 1.0)
			planes.append((no * (far, far, 0), no))
		for _ in range(breaks):
			no = rng.normal(size=3)
			no[2] = abs(no[2]) * 0.9 + 0.1
			no /= np.linalg.norm(no)
			planes.append((no * (np.linalg.norm(no * (w, d, h)) * rng.uniform(0.86, 1.06)), no))
		if bites:		# ("bitten": how much the years took of its sides and its head)
			got = hewn_true(planes + list(more), bitten(np.random.default_rng(p["seed"] + 89 + 7 * len(out)), -w, w, -d, d, h, -h, much=bites), max(size) / (26 if old else 14), 99.0, p["seed"])[0]
		else:
			got = hewn(planes + list(more), [], max(size) / (26 if old else 14), 99.0)
		if got is None:
			return
		v, tri, fresh = got
		if old:
			v = rounded(v, tri, old, min(size))
		v = v @ about("Z", spin).T + np.array(away)
		v = v @ (about("Z", turn) @ about("X", tilt) @ about("Y", rises)).T + np.array(at)
		way = about("Z", turn) @ about("X", tilt) @ about("Y", rises)
		p.setdefault("ways", {})[len(out) + 97 * p["seed"] % 1000] = way.T[[2, 0, 1]]		# (its bed and its two joints went with it)
		out.append({"at": v, "tri": tri, "fresh": np.full(len(v), 0.0 if old else rng.choice((0.0, 0.35, 0.7)), F), "seed": len(out) + 97 * p["seed"] % 1000, "name": "stone", "bed": 0.0})
	for one in p["loose"]:
		if {"worn", "heaped", "column"} & set(one):		# (a stone with a life of its own: stone_loose.py. {"worn": {...}, "long_m"}, {"heaped": {...}}, {"column": {...}, "long_m"})
			if "heaped" in one:
				some = stone_loose.heaped(rng, one["heaped"])
			elif "worn" in one:
				v, tri, _ = stone_loose.tumbled(rng, one["worn"], one["long_m"])
				some = [(v - (0, 0, v[:, 2].min()), tri, np.eye(3))]
			else:
				v, tri, way = stone_loose.column(rng, one["column"], one["long_m"])
				some = [(v - (0, 0, v[:, 2].min()), tri, way)]
			for v, tri, way in some:
				number = len(out) + 97 * p["seed"] % 1000
				p.setdefault("ways", {})[number] = np.asarray(way).T[[2, 0, 1]]
				out.append({"at": v, "tri": tri, "fresh": np.full(len(v), one.get("fresh", 0.0), F), "seed": number, "name": "stone", "bed": 0.0})
			continue
		if "block_m" in one:		# (a stone of any rock: a block between its beds and its joints, by its "fallen", which way up nobody knows)
			made, tries = None, 0
			while made is None and tries < 9:
				made, tries = block_of(c["fallen"], rng, one["block_m"], c["fallen"]["thick"], 24), tries + 1
			v, tri, size = made
			v = rounded(v, tri, one["old"], float(np.ptp(v, 0).min())) if one.get("old") else v
			number = len(out) + 97 * p["seed"] % 1000
			p.setdefault("ways", {})[number] = np.eye(3)[[2, 0, 1]]
			out.append({"at": v - (0, 0, v[:, 2].min() - 0.4), "tri": tri, "fresh": np.full(len(v), one.get("fresh", 0.0), F), "seed": number, "name": "stone", "bed": 0.0})
			continue
		if "bed" in one:
			(z0, z1), (x0, x1), (y0, y1), n = one["bed"], one["x"], one["y"], one["blocks"]
			xs = np.r_[x0, np.sort(x0 + (x1 - x0) * (np.arange(1, n) + rng.uniform(-0.25, 0.25, n - 1)) / n), x1]
			for a, b in zip(xs, xs[1:]):
				front, gap = y0 + rng.uniform(-0.3, 0.35), rng.uniform(0.0, 0.05)
				stone((b - a + 0.25 - gap, y1 - front, z1 - z0 + 0.1), ((a + b) / 2, (front + y1) / 2, (z0 + z1) / 2 + rng.uniform(-0.05, 0.05)), turn=rng.uniform(-8, 8), rises=rng.uniform(-3, 3), sides=int(rng.choice((4, 5))), breaks=5, old=one.get("old", 0.0), square_=0.2, bites=one.get("bitten", 0.0))
			continue
		say = {k: one[k] for k in ("turn", "tilt", "rises", "sides", "breaks", "old") if k in one}
		if "split" in one:
			where, apart_, turned = one["split"]
			state = rng.bit_generator.state
			for side in (1, -1):		# (the two halves are of one stone: the same draws)
				rng.bit_generator.state = state
				stone(one["size"], one["at"], more=[((where * one["size"][0], 0, 0), (side, side * 0.22, side * 0.12))], away=(-side * apart_ / 2, 0, 0), spin=side * turned / 2, **say)
			continue
		stone(one["size"], one["at"], bites=one.get("bitten", 0.0), **say)
	return out


# ---------------------------------------------------------------- a mass for the engine

def mass_of(c, m, stem):
	"""One line of a family of walls, blocks, heaps or loose stones, as rock_engine.py asks for it."""
	p = m["piece"]
	alone = bool(p.get("loose") or p.get("fallen"))
	p["heap"] = alone
	blocks, k = loose(p, c) if p.get("loose") else fallen(p, c) if p.get("fallen") else {"beds": massed, "sheets": stone_sheets.sheeted, "bed": stone_shells.one_bed, "blocks": stone_blocks.blocked}[c["masses"].get("built", "beds")](p, c), c["breaks"]
	more = {}
	if not alone and c["masses"].get("splits") and c["masses"].get("built", "beds") in ("beds", "sheets"):		# (the two others open theirs themselves)
		stone_blocks.split_up(blocks, c["masses"]["splits"], p, p["wide_m"])
	if p.get("hollows") and "said_hollows" not in p:
		if alone:
			raise SystemExit("a hollow is cut in a wall, not in a heap nor in a stone")
		stone_shells.hollowed(blocks, p, c)
	if p.get("on_bed"):		# (more of the same bed is under it: no ground, nobody at its foot)
		more["stand"], c["breaks"]["foot"] = np.zeros((0, 3)), 0.0
		c["edge"] = {**c["edge"], "reach": c["edge"]["far"], "reach_z": [-1.7, 3.0]}
	if p.get("said_hollows"):
		more["hollows"] = p.pop("said_hollows")
		if any(q["form"] != "cells" for q in more["hollows"]):
			more["reach"] = 0.0
	more.update({"fell": p.pop("said_fell")} if "said_fell" in p else {})
	for b in blocks:
		if alone:
			b["ways"] = p["ways"][b["seed"]]
			continue
		if "faces" in b:
			continue
		planes, _, _, way, off = b["hewn"]
		if "leaves" in k:
			b["faces"] = stone_sheets.edges(b, planes, c)
			continue
		turn = np.linalg.inv(way).T
		lo, hi = b["at"].min(0), b["at"].max(0)
		if not p.get("turn_deg"):
			hi = np.minimum(hi, (np.inf, lo[1] + k["behind_m"], np.inf))
		b["faces"] = []
		for co, no in planes:
			no = K.unit(turn @ np.asarray(no, float))
			if abs(no[2]) < 0.6 and no[1] < 0.35:		# (what lies flat is a head or a sole; what looks into the wall is seen by nobody)
				b["faces"].append({"co": way @ np.asarray(co, float) + off, "no": no, "lo": lo, "hi": hi, "high": p["high_m"], "calm": 0.0, "ladder": [*c["ladder"], *(c["partings"] if p.get("parted") else ())], "hair": k["seams_m"]})
	return {**more, "blocks": blocks, "piece": p, "alone": alone, "weight": {"most": p["most_triangles"] if "most_triangles" in p else c["most_triangles"]}}


def rounded(at, tri, much, across):
	"""A stone rain has gone over for ever: its arrises worn round over a share of its own size, its weight kept."""
	e = np.unique(np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), 1), axis=0)
	many = np.maximum(np.bincount(e.ravel(), minlength=len(at)), 1)[:, None]
	long_ = np.median(np.linalg.norm(at[e[:, 0]] - at[e[:, 1]], axis=1))
	size, mid = np.ptp(at, 0), (at.min(0) + at.max(0)) / 2
	for _ in range(int(np.clip((0.38 * much * across / long_) ** 2 * 2.5, 2, 400))):
		at = 0.4 * at + 0.6 * np.stack([np.bincount(e[:, 0], at[e[:, 1], a], len(at)) + np.bincount(e[:, 1], at[e[:, 0], a], len(at)) for a in range(3)], 1) / many
	return (at - (at.min(0) + at.max(0)) / 2) * size / np.ptp(at, 0) + mid


def block_of(k, rng, L, thick, cells=0):
	"""One block of the rock's "fallen", L metres long, as it parted between two beds and its joints. Points, triangles, its size. cells: how many triangles' edges in its length."""
	size = np.array((L, L * rng.uniform(*k["wide"]), L * rng.uniform(*thick)))
	if k.get("thick_m"):		# (what fell from a hollow is as thick as the shells that left it)
		size[2] = min(size[2] if L < 1.2 else rng.uniform(*k["thick_m"]), 0.36 * L)
	n = int(rng.integers(k["sides"][0], k["sides"][1] + 1))
	turn = math.radians(rng.uniform(-k["skew_deg"], k["skew_deg"]))
	planes = [((0, 0, size[2] / 2), (*rng.normal(0, 0.05, 2), 1)), ((0, 0, -size[2] / 2), (*rng.normal(0, 0.05, 2), -1))]
	for i in range(n):
		a = 2 * math.pi * i / n + (turn * (0.6 if i % 2 else 1.0) if n == 4 else rng.uniform(-0.5, 0.5) * 2 * math.pi / n)
		out_ = np.array((math.cos(a), math.sin(a), 0.0))
		reach = (np.abs(out_) @ (size / 2)) * (1.0 if n == 4 else rng.uniform(0.8, 1.0))
		meet = rng.uniform(*k["step"]) * size[2]
		over = 1 if rng.random() < 0.65 else -1
		for up in (1, -1):		# (a side breaks on two slants that meet somewhere in its thickness: one near square, one that thins it out)
			lean = math.tan(math.radians(rng.uniform(*k["edge_deg"][0 if up == over else 1])))
			planes.append((out_ * reach + (0, 0, meet), K.unit(out_ + (0, 0, up * lean))))
	for _ in range(rng.integers(1, 4)):		# (a corner or an arris broken off)
		no = K.unit(rng.normal(0, 1, 3) * (1 / size))
		planes.append((no * (np.abs(no) @ (size / 2)) * rng.uniform(0.62, 0.9), no))
	got = hewn(planes, [], max(L / 9, 0.12) if not cells else L / cells, 99.0)
	return None if got is None else (got[0] - (got[0].min(0) + got[0].max(0)) / 2, got[1], size)


def parted_block(v, f, rng):
	"""A slab that broke in two where it fell: [(where the middle of each half was, points, triangles)], a hand apart, across its length."""
	import bmesh
	x, out = rng.uniform(-0.2, 0.2) * np.ptp(v[:, 0]), []
	no = np.array((1.0, rng.uniform(-0.45, 0.45), rng.uniform(-0.2, 0.2)))
	for side in (1, -1):
		bm = bmesh.new()
		bm.from_mesh(R.mesh_of("half", v, f))
		got = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=no * side, clear_outer=True)
		bmesh.ops.edgeloop_fill(bm, edges=[e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
		bmesh.ops.triangulate(bm, faces=bm.faces[:])
		bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
		bm.verts.index_update()
		a, t = np.array([q.co for q in bm.verts]), np.array([[q.index for q in g.verts] for g in bm.faces])
		bm.free()
		if len(t) < 4:
			return [(np.zeros(3), v, f)]
		mid = (a.min(0) + a.max(0)) / 2
		out.append((mid - no * side * 0.06, a - mid, t))
	return out


def fallen(p, c):
	"""The heap at a wall's foot, made of the wall's own rock and FED UNTIL IT RESTS AT THE ROCK'S SLOPE (rest_deg): blocks between its beds and its joints let fall, a few dozen at a time, where the heap still lies under that slope, on what already rests there (Blender's rigid bodies). Large ones where it is low and far, small ones high against the wall.
	(Dealt by number instead, on a flat ground, a foot 7 m deep had a third of the rock its slope asks for and lay at 13 degrees; friction alone brought 4 degrees, falling nearer the wall 6.)
	THE ROCK'S "fallen": rest_deg; thick, wide: a block's bed and its breadth in its length; skew_deg: how far its corners are from square; split: how many of its slabs over a metre broke in two where they fell (0); tumbled: how many came down turning and lie on any side (0: a rock of plates, all let down flat); arris_m: its edges round before it falls; packs: the same of what lies buried, thicker, where a rock comes down in packs before it splits; sides: how many broken sides, from and to; edge_deg: how aslant a side is broken, each of its two slants from and to (0: square to the bed; 60: it thins out to an edge), step: where, in the thickness, its two slants meet.
	THE HEAP'S "fallen": "fans": [[where along the wall, metres, how far its foot goes]]: the places it was fed from; "sizes_m": [[from, to, how many at most (0: until nothing lacks), where: 0 at the foot, 1 at the head, -1: anywhere it is deep enough to bury them, or -2: in the holes between those that lie there]], "cover_m": how much of the depth is kept for what is seen; "sink_m": how deep it lies in the ground; "fresh": how many are of the last fall."""
	k, rng, out, W = {**c.get("fallen", {}), **p["fallen"]}, np.random.default_rng(p["seed"]), [], p["wide_m"]
	scene, slope, cell = bpy.context.scene, math.tan(math.radians(k["rest_deg"] + 3.5)), 0.2		# (the tops of stones held under a line lie 3 or 4 degrees flatter than the line: measured, two rocks)
	bpy.ops.rigidbody.world_add()
	group = scene.rigidbody_world.collection = bpy.data.collections.new("bodies")
	scene.rigidbody_world.substeps_per_frame, scene.rigidbody_world.solver_iterations = 20, 30
	grip = math.sqrt(math.tan(math.radians(k["rest_deg"] + 6.0)))		# (the solver multiplies the two bodies' friction)
	full, ways_ = {}, np.arange(160) + 0.5
	ways_ = np.stack((np.sqrt(1 - (1 - ways_ / 80) ** 2) * np.cos(2.39996 * ways_), np.sqrt(1 - (1 - ways_ / 80) ** 2) * np.sin(2.39996 * ways_), 1 - ways_ / 80), 1)
	def stand(name, v, f, kind, at=(0, 0, 0)):
		own = (v, f)
		if len(v) > 200:		# (a worn stone has a thousand points, and the solver takes its time by the point: it falls as the hull of the hundred that stand out farthest)
			import rock_engine
			q = rock_engine.hull(v[np.unique((v @ ways_.T).argmax(0))])
			v, f = q["at"], q["tri"]
		o = bpy.data.objects.new(name, R.mesh_of(name, np.asarray(v, float), np.asarray(f)))
		full[o.name] = own
		scene.collection.objects.link(o)
		group.objects.link(o)
		o.location = at
		b = o.rigid_body
		b.type, b.collision_shape, b.friction, b.restitution, b.linear_damping, b.angular_damping = kind, "CONVEX_HULL", grip, 0.0, 0.1, 0.3
		b.use_margin, b.collision_margin = True, 0.004
		return o
	box = lambda x0, x1, y0, y1, z0, z1: K.solid([((x1, 0, 0), (1, 0, 0)), ((x0, 0, 0), (-1, 0, 0)), ((0, y1, 0), (0, 1, 0)), ((0, y0, 0), (0, -1, 0)), ((0, 0, z1), (0, 0, 1)), ((0, 0, z0), (0, 0, -1))], (0, 0, 0), 60.0)
	stand("ground", *box(-40, 40, -40, 12, -4, 0), "PASSIVE")
	stand("wall", *box(-40, 40, 0, 12, -3, 40), "PASSIVE")
	if k.get("m3"):		# (room for the search below to reach that figure: it stopped at 477 m3 of 1053)
		k = {**k, "fans": [[x, 2.2 * r] for x, r in k["fans"]]}
	far = max(r for _, r in k["fans"]) + 1.0
	xs, ys = np.arange(-W / 2, W / 2, cell) + cell / 2, -np.arange(0, far, cell) - cell / 2
	X, Y = np.meshgrid(xs, ys, indexing="ij")
	ragged = 1 + 0.12 * noise3(np.stack((X, Y, 0 * X), -1).reshape(-1, 3), 2.2, p["seed"]).reshape(X.shape)
	heaped = lambda s: np.max([slope * (s * r * ragged - np.hypot(X - x, Y)) for x, r in k["fans"]], 0)
	want = heaped(1.0)		# (the heap as it will rest)
	if k.get("m3"):		# (fed from what is missing over it: its feet go as far as that figure asks)
		a, b = 0.05, 1.0
		for _ in range(24):
			a, b = (a, (a + b) / 2) if np.maximum(heaped((a + b) / 2), 0).sum() * cell ** 2 > k["m3"] else ((a + b) / 2, b)
		want = heaped(b)
	top, high = np.zeros(X.shape), want.max()
	wide_of = lambda many: np.stack(np.meshgrid(*[np.arange(-many, many + 1)] * 2, indexing="ij"), -1).reshape(-1, 2)
	share, down = stone_sheets.lies(c)		# (a plate lies as the sheets of its wall let it go)
	made_ = (lambda L, thick: stone_blocks.shard(k["shapes"], rng, L, k)) if k.get("shapes") else lambda L, thick: block_of(k, rng, L, thick)		# (made "from" a wall of blocks: of the very ones that went)
	def block(L, thick):		# ("arris_m": worn round BEFORE it falls, by a share of its size at most, and it lies on what it is: drawn in once it lay, a stone touches nothing; left sharp, a heap of blunt blocks was one of shards)
		got = made_(L, thick)
		if got is None or not k.get("arris_m"):
			return got
		new = hewn(stone_blocks.arrised(got[0], got[1], [min(q, 0.12 * L) for q in k["arris_m"]], rng), [], max(L / 9, 0.12), 99.0)
		return got if new is None or len(new[1]) < 4 else (new[0], new[1], got[2])
	bodies, lost, falls, left_ = [], 0, 0, []
	for low, large, most, where in k["sizes_m"]:
		left, dry = most or 900, 0
		while left > 0 and dry < 2 and (most or np.maximum(want - top - k["cover_m"], 0).sum() > 0.025 * np.maximum(want, 0).sum()):
			now, taken, lack_ = [], np.zeros(X.shape, bool), want - top - (k["cover_m"] if where == -1 else 0.0)
			if where == -2:		# (the small ones of the fall stop in its holes: where the heap lies lower than what is round it)
				round_ = np.mean([np.roll(top, (a, b), (0, 1)) for a in range(-3, 4) for b in range(-3, 4)], 0)
				lack_ = np.where((want > -0.3) & (round_ > 0.2), np.maximum(round_ + 0.1 - top, 0), 0)
			for _ in range(min(left, 40)):
				L = (low ** -1.2 + rng.random() * (large ** -1.2 - low ** -1.2)) ** (-1 / 1.2)
				made = block(L, k.get("packs", k["thick"]) if where < 0 else k["thick"])
				if made is None:
					continue
				v, f, size = made
				near = wide_of(max(1, int(0.32 * L / cell)))
				i = np.stack(np.nonzero((lack_ > ((1.3 if where < 0 and most else 0.8) * size[2] if where > -2 else 0.12)) & ~taken), 1)
				if not len(i):
					break
				lack = lack_[tuple(i.T)]
				if where < 0:
					lack = lack ** 3
				else:
					lack = np.minimum(lack, 2 * size[2]) * np.exp(-((np.maximum(want[tuple(i.T)], 0) / high - where) / 0.3) ** 2)
				spot = i[rng.choice(len(i), p=lack / lack.sum())]
				under = np.clip(spot + near, 0, np.array(X.shape) - 1)
				x, y = X[tuple(spot)], min(Y[tuple(spot)], -0.36 * size[:2].min() - 0.05)
				spot, way = np.array((x, y, top[tuple(under.T)].max() + 0.5 * size[2] + 0.25 + 0.12 * L)), (math.atan(slope) * share + rng.normal(0, 0.15), rng.normal(0, 0.15), rng.uniform(-math.pi, math.pi) if L < 2.5 else down + rng.uniform(-0.6, 0.6))
				if rng.random() < k.get("tumbled", 0.0):		# (a block as thick as it is wide comes to rest on any of its sides, leaning; let down level it is one laid beside another)
					way = tuple(rng.uniform(-math.pi, math.pi, 3))
					spot[2] += 0.5 * (L - size[2])
				halves = parted_block(v, f, rng) if k.get("split") and L > 1.0 and rng.random() < k["split"] else [(np.zeros(3), v, f)]
				for off, v, f in halves:
					o = stand("stone", v, f, "ACTIVE", spot + np.array(Euler(way).to_matrix()) @ off)
					o.rotation_euler = way
					o.rigid_body.mass = 2600 * float(np.prod(size)) / len(halves)
					now.append(o)
				taken |= np.hypot(X - x, Y - y) < 0.75 * L + 0.3
			left -= len(now)
			if not now:
				break
			scene.frame_end = scene.rigidbody_world.point_cache.frame_end = 140
			was, falls = None, falls + 1
			for frame in range(1, 141):
				scene.frame_set(frame)
				if frame > 30 and frame % 10 == 0:		# (until all of them are still)
					got = bpy.context.evaluated_depsgraph_get()
					at = np.array([o.evaluated_get(got).matrix_world for o in now])
					if was is not None and np.abs(at - was).max() < 0.004:
						break
					was = at
			got, kept = bpy.context.evaluated_depsgraph_get(), 0
			at = [o.evaluated_get(got).matrix_world.copy() for o in now]
			scene.frame_set(1)
			for o, m in zip(now, at):
				w = full[o.name][0] @ np.array(m)[:3, :3].T + np.array(m)[:3, 3]
				mid = w.mean(0)
				spot = np.clip(np.array(((mid[0] + W / 2) / cell, -mid[1] / cell)).astype(int), 0, np.array(X.shape) - 1)
				if np.abs(w[:, 0]).max() > W / 2 or w[:, 1].min() < -far or mid[2] > max(want[tuple(spot)], 0.0) + 0.3 * np.ptp(w[:, 2]) + 0.05:		# (one that rolled away is no part of a heap, nor one the slope does not hold: it went on)
					bpy.data.objects.remove(o)
					lost += 1
					continue
				o.rigid_body.type = "PASSIVE"
				o.matrix_world = m
				bodies.append(o)
				kept += 1
				s = sampled(w, full[o.name][1], max(60, int(60 * np.ptp(w, 0).max() ** 2)), len(bodies))[0]
				i = np.clip(np.stack(((s[:, 0] + W / 2) / cell, -s[:, 1] / cell), 1).astype(int), 0, np.array(X.shape) - 1)
				np.maximum.at(top, tuple(i.T), s[:, 2])
			dry = 0 if kept else dry + 1
		left_.append(left)
	p["ways"] = {}
	for o in bodies:
		m = np.array(o.matrix_world)
		v, f = full[o.name]
		v = v @ m[:3, :3].T + m[:3, 3] - (0, 0, k["sink_m"])
		if v[:, 2].max() < 0.05:
			continue
		number = len(out) + 97 * p["seed"] % 1000
		p["ways"][number] = m[:3, :3].T[[2, 0, 1]]
		out.append({"at": v, "tri": f, "fresh": np.full(len(v), 0.6 if rng.random() < k["fresh"] else 0.0, F), "seed": number, "name": "stone", "bed": 0.0})
	empty()
	tell("fallen:", {"stones": len(out), "falls": falls, "rolled away": lost, "not needed": left_, "asked_m3": round(float(np.maximum(want, 0).sum() * cell ** 2)), "lacks_m3": round(float(np.maximum(want - top, 0)[want > 0].sum() * cell ** 2)), "size_m": (np.max([b["at"].max(0) for b in out], 0) - np.min([b["at"].min(0) for b in out], 0)).round(1).tolist()})
	back = (np.max([b["at"].max(0) for b in out], 0) + np.min([b["at"].min(0) for b in out], 0)) / 2
	for b in out:
		b["at"] = (b["at"] - (back[0], back[1], 0)).astype(np.float64)
	return out


# ---------------------------------------------------------------- what is seen

HOLLOW_M3, FRONT_M = 0.3, 1.5		# (rock lost this near behind what is seen, more than so much of it: that block keeps its whole skin)


def emptied(blocks, at, tri, front=True, hollows=()):
	"""THE BLOCKS THAT SHUTTING THEIR SKINS HAS EMPTIED: what of the masses' rock, near what is seen of them, no skin holds any more. The hidden side and the foot of a block are dropped, and the rim is shut by one fan from its middle: where back and foot went in one piece the fan ran from the foot of the face to the head of the back, the face stood there a hand thick, the tests called it a plate and took it: a wall open along its foot. Told in cells of 0.25 m, all blocks together. front: a wall is seen from before it; else from anywhere. hollows: a mass's own; one stands in those, so the rock round them counts too, far behind the face: a slot of 4.8 m opened into the empty inside of the two masses beside it."""
	cell = 0.25
	lo, hi = np.min([b["at"].min(0) for b in blocks], 0) - 0.5, np.max([b["at"].max(0) for b in blocks], 0) + 0.5
	n = np.ceil((hi - lo) / cell).astype(int)
	own = [celled(np.asarray(b["at"], float), b["tri"], lo, n, cell) for b in blocks]
	was = np.logical_or.reduce(own)
	lost = was & ~celled(at.astype(float), tri, lo, n, cell)
	lost[:, :, :max(0, int((-0.5 - lo[2]) / cell))] = False
	if front:
		first = np.where(was.any(1), was.argmax(1), n[1])
		near = np.arange(n[1])[None, :, None] <= first[:, None, :] + int(FRONT_M / cell)
		x, z = (lo[a] + (np.arange(n[a]) + 0.5) * cell for a in (0, 2))
		for q in hollows:
			face = np.median(first[np.abs(x - q["at_m"]) < q["wide_m"] / 2][:, np.abs(z - q.get("floor_m", 0.0) - q["high_m"] - 1.0) < 0.6]) * cell
			near |= (np.abs(x - q["at_m"]) < q["wide_m"] / 2 + 2 * FRONT_M)[:, None, None] & (np.arange(n[1]) * cell < face + q["deep_m"] + 2 * FRONT_M)[None, :, None] & (z < q.get("floor_m", 0.0) + q["high_m"] + 2 * FRONT_M)[None, None, :]
		lost &= near
	else:
		near = ~was
		for _ in range(int(FRONT_M / cell)):
			new = near.copy()
			for a in range(3):
				new |= np.roll(near, 1, a) | np.roll(near, -1, a)
			near = new
		lost &= near
	return {int(b["seed"]) for b, q in zip(blocks, own) if (lost & q).sum() * cell ** 3 > HOLLOW_M3}


def looked_at(blocks, p, c, whole_=()):
	"""Every block's points told how deep they stand in another (free < 0: inside), how open they are to who stands in front and to the sky; the triangles inside others dropped. One mesh. whole_: the blocks (their numbers) that keep all of theirs (emptied)."""
	trees, boxes = [], []
	for b in blocks:
		trees.append(BVHTree.FromPolygons(b["at"].tolist(), b["tri"].tolist()))
		boxes.append((b["at"].min(0), b["at"].max(0)))
	at, tri, free, fresh, seed, bed, edge, base = [], [], [], [], [], [], [], 0
	for i, b in enumerate(blocks):
		v = b["at"]
		out = np.full(len(v), 1.0)
		for k, (lo, hi) in enumerate(boxes):
			if k == i:
				continue
			near = np.flatnonzero(((v > lo - 0.6) & (v < hi + 0.6)).all(1))
			find = trees[k].find_nearest
			for n in near.tolist():
				got = find(v[n], 3.0)
				if got[0] is not None and got[3] > 1 and out[n] < -1:
					continue
				# (the nearest face's side lies at a corner; a block is closed: whoever is inside meets the back of a face whichever way he looks)
				inside = ((v[n] > lo) & (v[n] < hi)).all()
				for way in ((0.31, 0.17, 0.93), (-0.87, 0.41, -0.27), (0.23, -0.95, 0.19)):
					if not inside:
						break
					hit = trees[k].ray_cast(v[n], way)
					inside = hit[0] is not None and hit[1].dot(way) > 0
				far = 3.0 if got[0] is None else got[3]
				out[n] = min(out[n], -far if inside else far)
		# how sharp the block is there: how far a point stands off its own softened form
		e = np.unique(np.sort(np.concatenate((b["tri"][:, [0, 1]], b["tri"][:, [1, 2]], b["tri"][:, [2, 0]])), 1), axis=0)
		count = np.bincount(e.ravel(), minlength=len(v))[:, None]
		long_ = np.median(np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1))
		soft = v.copy()
		for _ in range(int(np.clip((0.35 / long_) ** 2 * 3, 2, 40))):
			soft = 0.4 * soft + 0.6 * np.stack([np.bincount(e[:, 0], soft[e[:, 1], a], len(v)) + np.bincount(e[:, 1], soft[e[:, 0], a], len(v)) for a in range(3)], 1) / count
		n_v = R.normals(v, b["tri"])
		edge.append(((v - soft) * n_v).sum(1))
		keep = ~(out[b["tri"]] < -(c["breaks"]["hidden_m"] if "breaks" in c else 0.4)).all(1) | (b["seed"] in whole_)
		at.append(v)
		tri.append(b["tri"][keep] + base)
		free.append(out)
		fresh.append(b["fresh"])
		seed.append(np.full(len(v), b["seed"]))
		bed.append(np.full(len(v), b["bed"]))
		base += len(v)
	at, tri = np.concatenate(at), np.concatenate(tri)
	more = np.stack([np.concatenate(a) for a in (free, fresh, seed, bed, edge)], 1).astype(F)
	at, tri, more = R.compact(at, tri, more)
	# (a shaving of a block left between two others is no rock: nothing holds it, and navigation cannot be told of it)
	one, two = np.concatenate((tri[:, 0], tri[:, 1])), np.concatenate((tri[:, 1], tri[:, 2]))
	shell = R.shells_of(len(at), one, two)
	shell = np.asarray(shell[1] if isinstance(shell, tuple) else shell)[tri[:, 0]]
	area = np.linalg.norm(np.cross(at[tri[:, 1]] - at[tri[:, 0]], at[tri[:, 2]] - at[tri[:, 0]]), axis=1) / 2
	shell = np.unique(shell, return_inverse=True)[1].ravel()
	least = np.full(len(area), 0.15 if p.get("heap") else 4.0)
	if p.get("loose"):		# (a stone of a hand has less skin than that in all: it is itself no shaving)
		_, own = np.unique(more[tri[:, 0], 2], return_inverse=True)
		least = np.minimum(least, 0.3 * np.bincount(own.ravel(), area)[own.ravel()])
	whole = np.bincount(shell, area)[shell] > least
	at, tri, more = R.compact(at, tri[whole], more)
	deep = (at[tri][:, :, 2].max(1) > -p.get("skin_to_m", 1.2)) | np.isin(np.round(more[tri[:, 0], 2]).astype(int), list(whole_))
	at, tri, more = R.compact(at, tri[deep], more)
	# each shell shut again where it was cut, deep in its neighbours: an open rim is drawn back by whatever simplifies the piece (navigation's shape stood 2 m off it)
	n = len(tri)
	shut = {"at": at, "tri": tri, "uv": np.zeros((n, 3, 2), F), "matter": np.zeros(n), "part": np.zeros(n), "shell": np.zeros(n)}
	tell("rims:", R.closed(shut))
	new = shut["at"][len(at):]
	if len(new):
		rim = [shut["tri"][n:][shut["tri"][n:, 2] == len(at) + k][:, 0] for k in range(len(new))]
		more = np.concatenate((more, np.stack([np.r_[more[r, 0].min(), more[r].mean(0)[1:]] if len(r) else more[0] for r in rim]).astype(F)))
		for k, r in enumerate(rim):
			if len(r):
				more[len(at) + k, 2:4] = more[r[0], 2:4]
	at, tri = shut["at"], shut["tri"]
	if (c.get("keeps_rock") or p.get("hollows")) and not p.get("heap") and not whole_:		# (a rock's word, or the draft's own when a wall came out open: a rock that was cut and accepted before it keeps its pieces to the byte)
		bad = emptied(blocks, at, tri, not p.get("turn_deg"), p.get("hollows", ()))
		if bad:
			tell("shut across their own rock, their skins kept whole:", sorted(bad))
			return looked_at(blocks, p, c, bad)
	n_v = R.normals(at, tri)
	whole = BVHTree.FromPolygons(at.tolist(), tri.tolist())
	seen, sky = np.zeros(len(at), F), np.zeros(len(at), F)
	ways = [np.array(w) / np.linalg.norm(w) for w in ((0, -1, 0.05), (0.7, -0.7, 0.1), (-0.7, -0.7, 0.1), (0.25, -0.8, 0.55), (-0.3, -0.75, -0.3), (0.95, -0.3, 0.1), (-0.95, -0.3, 0.1), (0.1, -0.35, 0.95), (0.9, 0.35, 0.3), (-0.9, 0.35, 0.3))]
	if p.get("loose"):		# (one walks round it)
		ways = [np.array((math.cos(a), math.sin(a), b)) / math.hypot(1, b) for a in np.arange(8) * math.pi / 4 for b in (0.1, 0.8)]
	if p.get("thrown"):		# (sown any way up: all of it is seen)
		ways += [w * (1, 1, -1) for w in ways]
	ups = [np.array(w) / np.linalg.norm(w) for w in ((0, -0.2, 1), (0.5, -0.5, 0.8), (-0.5, -0.5, 0.8))]
	for n, (v, m) in enumerate(zip(at + n_v * 0.05, n_v)):
		if more[n, 0] < -0.12 or v[2] < -p.get("skin_to_m", 1.2) / 2:
			continue
		for w in ways:
			if m @ w > -0.15 and whole.ray_cast(v, w)[0] is None:
				seen[n] += 1
		if m[2] > -0.2:
			for w in ups:
				sky[n] += whole.ray_cast(v, w)[0] is None
	return at, tri, np.c_[more, seen / len(ways), sky / 3], whole


def holes(whole, p, lean=0.0):
	"""The share of the face, its ragged sides left out, that a look from the front goes through."""
	if p.get("heap"):
		return 0.0
	got = []
	for x in np.linspace(-0.34, 0.34, 40) * p["wide_m"]:
		for z in np.linspace(0.02, 0.68, 40) * p["high_m"]:
			got.append(whole.ray_cast((x - z * lean, -60, z), (0, 1, 0))[0] is None)
	return float(np.mean(got)) if not p.get("turn_deg") else 0.0


# ---------------------------------------------------------------- the relief of a limestone

def facets(p, size, seed):
	"""A break that runs flat for a while, then takes another way: each cell a plane of its own. How far out it stands (-1 to 1), how far one is from the cell's edge (0 at it)."""
	def job(s):
		q = p[s] / size
		i = np.floor(q)
		f1, f2 = np.full(len(q), 9, F), np.full(len(q), 9, F)
		out = np.zeros(len(q), F)
		for x in (-1, 0, 1):
			for y in (-1, 0, 1):
				for z in (-1, 0, 1):
					a, b, d = i[:, 0] + x, i[:, 1] + y, i[:, 2] + z
					o = q - np.stack((a, b, d), 1) - np.stack([hashed(a, b, seed + n, d) for n in range(3)], 1)
					far = np.abs(o).sum(1).astype(F) * 0.6 + np.linalg.norm(o, axis=1).astype(F) * 0.4
					near = far < f1
					f2 = np.where(near, f1, np.minimum(f2, far))
					lie = sum(o[:, n] * (hashed(a, b, seed + 7 + n, d) - 0.5) for n in range(3)) * 2.2 + 0.7 * (hashed(a, b, seed + 5, d) - 0.5)
					out, f1 = np.where(near, lie, out).astype(F), np.where(near, far, f1)
		return out, (f2 - f1).astype(F)
	return spread(job, len(p))


HEIGHTS = {}


def picture(folder, low, high, lumps, tile):
	"""The height of a broad picture by its own two levels (percentiles) as 0 to 1, its pockets under 0, halved again and again for the places where the mesh is coarse. lumps: the share of its swellings wider than a metre that goes:
	a height read from a photograph is dough there, and sharp only at its rims."""
	if folder not in HEIGHTS:
		im = bpy.data.images.load(places.under("DATA", folder + "/height.png"), check_existing=True)
		im.colorspace_settings.name = "Non-Color"
		w, t = im.size
		px = np.empty(w * t * im.channels, F)
		im.pixels.foreach_get(px)
		px = px.reshape(t, w, -1)[:, :, 0]
		a, b = np.percentile(px, (low, high))
		px = (px - a) / (b - a)
		n = len(px)
		q = np.fft.fftfreq(n) * n * 0.9 / tile
		px = px - lumps * (np.fft.ifft2(np.fft.fft2(px) * np.exp(-2 * (math.pi ** 2) * (q[:, None] ** 2 + q[None, :] ** 2) / 4)).real.astype(F) - 0.6)
		levels = [np.clip(px, -0.25, 1.3)]		# (a pocket deeper than this is wider than two points nowhere: it came out as a black beak)
		while len(levels[-1]) > 32:
			a = levels[-1]
			levels.append((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4)
		HEIGHTS[folder] = levels
	return HEIGHTS[folder]


UP = 8		# (the ninth way a face can look: at the sky, or at the ground)


def window(at, seed, way, tile):
	"""Where a point reads the broad picture, in tiles from its left and from its foot: along the wall and up it, each mass and each way it looks its own place of the picture, one in two mirrored. The step from a mass to the next
	is the golden one: two neighbours are never near in it."""
	leans = np.where(way > UP, np.where(way < 17, 1, -1), 0)		# (9 to 16: the eight ways, half turned to the sky; 17 to 24: half turned to the ground)
	turn = np.where(way > UP, (way - 9) % 8, way) * (math.pi / 4)
	along = np.where(way == UP, at[:, 0], -np.sin(turn) * at[:, 0] + np.cos(turn) * at[:, 1])
	up = np.where(way == UP, at[:, 1], at[:, 2])
	if np.any(leans):
		up = np.where(leans != 0, math.sqrt(0.5) * (at[:, 2] - leans * (np.cos(turn) * at[:, 0] + np.sin(turn) * at[:, 1])), up)
	n = seed + 5.0 * way
	side = np.where(np.floor(n * 0.5698403) % 2 > 0, 1.0, -1.0)
	return np.stack((side * along / tile + n * 0.6180340 % 1, up / tile + n * 0.7548777 % 1), 1)


def broad_of(c, at, seed, n_v, h):
	"""The height of the broad picture as the mass wears it, 0 to 1: read on the way the face looks, on the two nearest where it turns."""
	b = c["broad"]
	if not b.get("of"):		# (no picture is given: swells and hollows of a noise, the same size, no mark of a true face)
		if "" not in HEIGHTS:
			HEIGHTS[""] = None
			tell("NO PICTURE of the wall (\"broad\": \"of\"): its middle relief is a plain noise")
		return np.clip(0.6 + 0.9 * noise3(at + np.outer(seed, (37.1, 11.7, 23.9)), b["tile_m"] / 5, 93, 5), -0.25, 1.3).astype(F)
	levels = picture(b["of"], *b["levels"], b["lumps"], b["tile_m"])
	level = np.clip(np.ceil(np.log2(np.maximum(1.4 * h / (b["tile_m"] / len(levels[0])), 1))), 0, len(levels) - 1).astype(int)
	round_ = np.arctan2(n_v[:, 1], n_v[:, 0]) / (math.pi / 4)
	one = np.round(round_)
	two = one + np.where(round_ > one, 1, -1)
	flat = np.abs(n_v[:, 2])
	top = step(0.72, 0.82, flat)
	share = 0.5 * step(0.38, 0.5, np.abs(round_ - one))
	out = np.zeros(len(at), F)
	for way, weight in ((one % 8, (1 - top) * (1 - share)), (two % 8, (1 - top) * share), (np.full(len(at), UP), top)):
		def job(s):
			got = np.zeros(len(at[s]), F)
			on_ = weight[s] > 1e-3
			uv = window(at[s], seed[s], way[s], b["tile_m"])
			for l in np.unique(level[s][on_]):
				on, a = np.flatnonzero(on_ & (level[s] == l)), levels[l]
				n = len(a)
				u, v = uv[on, 0] * n - 0.5, uv[on, 1] * n - 0.5
				i, j = np.floor(u).astype(int), np.floor(v).astype(int)
				fu, fv = u - i, v - j
				got[on] = (a[j % n, i % n] * (1 - fu) + a[j % n, (i + 1) % n] * fu) * (1 - fv) + (a[(j + 1) % n, i % n] * (1 - fu) + a[(j + 1) % n, (i + 1) % n] * fu) * fv
			return got * weight[s]
		out += spread(job, len(at)).astype(F)
	return out


SKIN = 25		# (the way of a face that wears the skin alone)
FACING = np.array([(math.cos(a * math.pi / 4) * math.cos(b), math.sin(a * math.pi / 4) * math.cos(b), math.sin(b)) for b, many in ((0, 8), (math.pi / 2, 1), (math.pi / 4, 8), (-math.pi / 4, 8)) for a in range(many)])		# (what each way looks at, window's numbers)
PLAIN = {}


def plain_of(b):
	"""The spot of the broad picture where it says nothing: its own mean light, no streak and no relief. A face that must wear the skin alone reads it there, a hand's width of it drawn over the whole face. "plain" says it, in shares of the picture;
	else it is looked for in basecolor.png and height.png of "of"."""
	if "plain" in b or not b.get("of"):
		return tuple(b.get("plain", (0.5, 0.5)))
	if b["of"] not in PLAIN:
		def lit(file):
			im = bpy.data.images.load(places.under("DATA", b["of"] + "/" + file), check_existing=True)
			px = np.empty(im.size[0] * im.size[1] * im.channels, F)
			im.pixels.foreach_get(px)
			px = px.reshape(im.size[1], im.size[0], -1)[:, :, :3]
			if file == "basecolor.png":		# (a file's own numbers are not light: read as they stand, the spot was half as bright as the mean, and every roof came out black)
				px = np.where(px > 0.04045, ((px + 0.055) / 1.055) ** 2.4, px / 12.92)
			px = px.mean(2)
			n = len(px) // 32
			px = px[:32 * n, :32 * n].reshape(n, 32, n, 32)
			return px.mean((1, 3)), px.std((1, 3))
		light, loud = lit("basecolor.png")
		_, rough = lit("height.png")
		cost = np.abs(light - b["mean"]) * 3 + loud + rough
		j, i = np.unravel_index(cost.argmin(), cost.shape)
		tell("the skin alone is read at:", {"plain": [(i + 0.5) / cost.shape[1], (j + 0.5) / cost.shape[0]], "light": round(float(light[j, i]), 3), "loud": round(float(loud[j, i]), 3)})
		PLAIN[b["of"]] = ((i + 0.5) / cost.shape[1], (j + 0.5) / cost.shape[0])
	return PLAIN[b["of"]]


def evenly(x, tri, area, e, count, turns=3):
	"""A number a face, told as its neighbourhood has it, over a hand's width: not a triangle in one way and the next in another."""
	told = np.stack([sum(np.bincount(tri[:, k], area * q, count) for k in range(3)) for q in (*x.T, np.ones(len(tri)))], 1)
	for _ in range(turns):
		told = told + np.stack([np.bincount(e[:, 0], told[e[:, 1], k], count) + np.bincount(e[:, 1], told[e[:, 0], k], count) for k in range(told.shape[1])], 1)
	told = told[tri].sum(1)
	return told[:, :-1] / np.maximum(told[:, -1:], 1e-12)


def dressed(c, at, tri, frame):
	"""The piece's points told where they read the broad picture (the first pair of a point: glTF's, from the left and from the top): a point is there twice where two triangles at it look two ways. Points, triangles, the pair, and
	which point each one was. frame: where each point stood before it was moved, and its mass; then the way it looked. The way it looked is kept, for the colour to lie on the height
	cut from the same picture; but a face drawn out past "stretch_most" that way takes another of twenty-five. All read where the point stands now: it was moved straight out of its window, not across it. The underside of a bed has no window: no rain ran there; it wears the skin alone."""
	b = c["broad"]
	seed, n_v = np.round(frame[:, 3]), frame[:, 4:7]
	e = np.unique(np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), 1), axis=0)
	for _ in range(3):		# (a face that looks between two ways does not change its mind from a triangle to the next)
		n_v = n_v + np.stack([np.bincount(e[:, 0], n_v[e[:, 1], k], len(at)) + np.bincount(e[:, 1], n_v[e[:, 0], k], len(at)) for k in range(3)], 1)
		n_v = n_v / np.maximum(np.linalg.norm(n_v, axis=1), 1e-9)[:, None]
	n = n_v[tri].sum(1)
	n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
	way = np.where(np.abs(n[:, 2]) > 0.77, UP, np.round(np.arctan2(n[:, 1], n[:, 0]) / (math.pi / 4)) % 8).astype(np.int64)
	face = np.cross(at[tri[:, 1]] - at[tri[:, 0]], at[tri[:, 2]] - at[tri[:, 0]]).astype(np.float64)
	big = np.linalg.norm(face, axis=1)
	face /= np.maximum(big, 1e-12)[:, None]
	soft = evenly(face, tri, big, e, len(at), 6)
	soft = soft / np.maximum(np.linalg.norm(soft, axis=1), 1e-9)[:, None]
	fits = np.where(face @ FACING.T >= 1.0 / b["stretch_most"], 1.0, np.where(face @ FACING.T >= (1.0 if "breaks" in c else 0.75) / b["stretch_most"], 0.45, 0.0))		# (a face or two a little past it stay with a neighbourhood that is not; read straight through, a picture is drawn out by one over the cosine of how far the face looks aside of it)
	best = (face @ FACING.T).argmax(1)
	fits[np.arange(len(tri)), best] = 1.0
	rows = np.arange(len(tri))
	near = (soft @ FACING.T).argmax(1)
	way = np.where(fits[rows, way] == 1, way, np.where(fits[rows, near] == 1, near, best))
	skin = soft[:, 2] < -b["under"]
	for _ in range(12):		# (each face takes the way most of its neighbourhood has, of those that fit it: large windows, few seams, each a point told twice)
		votes = np.stack([sum(np.bincount(tri[:, k], big * ((way == w) & ~skin), len(at)) for k in range(3)) for w in range(len(FACING))], 1)
		for _ in range(2):
			votes = votes + np.stack([np.bincount(e[:, 0], votes[e[:, 1], k], len(at)) + np.bincount(e[:, 1], votes[e[:, 0], k], len(at)) for k in range(len(FACING))], 1)
		votes = np.where(fits > 0, fits * votes[tri].sum(1), -1.0)
		way = votes.argmax(1)
	way = np.where(skin, SKIN, way)
	key, back = np.unique((tri * 26 + way[:, None]).ravel(), return_inverse=True)
	old, way = key // 26, key % 26
	spot = at[old]
	uv = window(spot.astype(np.float64), seed[old].astype(np.float64), np.where(way == SKIN, UP, way), b["tile_m"])
	uv = np.where((way == SKIN)[:, None], np.array(plain_of(b)) + 0.002 * (uv - np.floor(uv)), uv)
	uv[:, 1] = 8.0 - uv[:, 1]
	return at[old], back.reshape(-1, 3), uv.astype(F), old


def roofed(c, p, at, tri, colour):
	"""What is under a bed, once the bed is cut: iron and damp, here and not there, where no rain washes them (limestone told them of the masses, before their undersides were there)."""
	n = R.normals(at, tri)
	e = np.unique(np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), 1), axis=0)
	for _ in range(3):
		n = n + np.stack([np.bincount(e[:, 0], n[e[:, 1], k], len(at)) + np.bincount(e[:, 1], n[e[:, 0], k], len(at)) for k in range(3)], 1)
		n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
	under = step(0.4, 0.75, -n[:, 2])
	t = c["weather"]["tones"]
	colour = colour.copy()
	colour[:, 1] = np.maximum(colour[:, 1], t.get("roof_ochre", 0.0) * t["ochre"] * under * step(0.35, 0.65, 0.5 + 0.9 * noise3(at, 2.4, p["seed"] + 91, 3)))
	colour[:, 3] = np.maximum(colour[:, 3], t.get("roof_damp", 0.0) * under * step(0.3, 0.7, 0.5 + 0.9 * noise3(at, 1.6, p["seed"] + 92, 3)))
	return colour


def sheltered(c, reach, seed, at, tri, colour, tree):
	"""Under the roof no rain comes: no run, no soil, iron in clouds. Water passes the lip by a forearm and drips there."""
	n = R.normals(at, tri)
	ways = [Vector(w).normalized() for w in ((0, 0, 1), (0.5, 0.1, 0.86), (-0.5, -0.1, 0.86), (0.1, 0.62, 0.8), (-0.1, -0.62, 0.8))]
	dry = np.zeros(len(at))
	for i in np.flatnonzero(at[:, 2] > -0.3):
		v = Vector(at[i] + 0.3 * n[i] + np.array((0, 0, 0.1)))
		dry[i] = np.mean([tree.ray_cast(v, w, 60.0)[0] is not None for w in ways])
	e = np.unique(np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), 1), axis=0)
	count = np.maximum(np.bincount(e.ravel(), minlength=len(at)), 1)
	for _ in range(8):
		dry = 0.4 * dry + 0.6 * (np.bincount(e[:, 0], dry[e[:, 1]], len(at)) + np.bincount(e[:, 1], dry[e[:, 0]], len(at))) / count
	over, t = step(reach, reach + 1.8, at[:, 2]), c["weather"]["tones"]
	in_ = step(0.55, 0.9, dry) * over
	lip = step(0.3, 0.5, dry) * (1 - step(0.6, 0.85, dry)) * over * (n[:, 2] < 0.3)
	runs = step(0.5, 0.68, 0.5 + noise3(at * (1, 1, 0.12), 0.9, seed + 51, 3))
	colour = colour.copy()
	colour[:, 3] = np.maximum(colour[:, 3] * (1 - 0.88 * in_), t["dark_runs"] * 0.8 * lip * runs)
	colour[:, 1] = np.maximum(colour[:, 1], t["ochre"] * 0.75 * in_ * step(0.4, 0.68, 0.5 + 0.9 * noise3(at, 2.8, seed + 52, 3)))
	colour[:, 2] *= 1 - in_
	return colour


def dialled(c):
	"""THE DIALS a hand turns ("dials": {word: {"is": 1 as it was tuned, 0 none, 2 twice, "doc"}}), each carried to the numbers it rules."""
	d = {k: v["is"] for k, v in c["dials"].items() if k != "doc"}
	k, t = c["weather"], c["weather"]["tones"]
	for part, word in (("runnels", "deep"), ("pits", "deep"), ("chips", "deep"), ("cracks", "deep")):
		if part in k:
			k[part][word] *= d["erosion"]
	c["broad"]["deep_m"] *= 0.4 + 0.6 * d["erosion"]
	c["blunt"] *= d["softness"]
	if "breaks" in c:		# (a rock that breaks by what is taken away: what moves its points is the weather's part alone)
		b = c["breaks"] = K.dialled(c["breaks"], d)
		b["levels_m"] = b.get("levels_m") or sorted({q[1] for q in c.get("ladder", ())} | set(c.get("masses", {}).get("joints_m", ())))
		b["seams_m"] = b.get("seams_m") or k.get("hair_m", [])
		for word, share in b["relief"].items():
			if word == "facets":
				for one in k.get("facets", ()):
					one["deep"] *= share
			elif word == "broad":
				c["broad"]["deep_m"] *= share
			elif isinstance(k.get(word), dict):
				k[word]["deep"] *= share
			else:
				k[word] = k.get(word, 1.0) * share
	if "chips" in k:
		k["chips"]["round_m"] *= d["softness"]
	for one in k.get("facets", ()):		# (a soft rock breaks in no planes)
		one["deep"] *= max(0.0, 1.5 - 0.5 * d["softness"])
	for word in ("dark_runs", "grey", "dark"):
		if word in t:
			t[word] *= d["water_streaks"]
	if "run_m" in t:
		t["run_m"] *= 0.5 + 0.5 * d["water_streaks"]
	t["ochre"] *= d["stains"]
	if "age" in d and "cream" in t:		# (fresh rock is cream, a century whitens it, then it greys. The kit's surface says the rest: its tint, tone and lichen)
		t["cream"] *= max(0.0, 2 - d["age"])
		t["grey"] = t.get("grey", 0.0) * d["age"]
	c["masses"]["fallen"] = d["fallen_rock"]


def blunted(at, tri, share, turns=4):
	"""The lip of a bed given back its thickness: a point that stands off the middle of its neighbours by more than a third of the way to them is on an edge as thin as paper, and is drawn in. What is even is not moved."""
	e = np.unique(np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), 1), axis=0)
	many = np.maximum(np.bincount(e.ravel(), minlength=len(at)), 1)
	around = lambda x: (np.bincount(e[:, 0], x[e[:, 1]], len(at)) + np.bincount(e[:, 1], x[e[:, 0]], len(at))) / many
	long_ = np.linalg.norm(at[e[:, 0]] - at[e[:, 1]], axis=1)
	reach = (np.bincount(e[:, 0], long_, len(at)) + np.bincount(e[:, 1], long_, len(at))) / many
	for _ in range(turns):
		to = np.stack([around(at[:, k]) for k in range(3)], 1) - at
		thin = step(0.22, 0.5, np.linalg.norm(to, axis=1) / np.maximum(reach, 1e-6)) * share
		at = at + to * np.maximum(thin, 0.35 * around(thin))[:, None]
	return at.astype(F)


def ladder(c, p, u, w, d, hold, seed):
	"""THE BEDS: how far out the rock stands at the depth d under the head, bed by bed ("ladder": [from, to, out_m, how long its slabs are, how many of them fell]), how near a point is to the joint over or under it, and how deep
	it lies under the last lip water falls from. The levels are the config's, the same for every piece: hold (0 to 1) says where they show, all of it at the sides of a piece."""
	out, joint, lip = np.zeros(len(d), F), np.full(len(d), 9.0, F), np.full(len(d), 99.0, F)
	for n, (a, b, far, long_, fell) in enumerate(c["ladder"]):
		on = (d >= a) & (d < b)
		if on.any():
			spot = np.stack((u, w, d), 1)[on]
			line = u[on] + 0.35 * noise3(spot, 1.8, seed + n, 2) + 1.1 * long_ * noise3(spot * (1, 1, 0.2), 2.3 * long_, seed + 60 + n, 1) * (long_ < 90) + (hashed(np.floor(u[on] / long_), np.full(on.sum(), n), seed + 44) - 0.5) * (d[on] - a) * 0.5
			q = line / long_ + hashed(np.full(on.sum(), n), np.zeros(on.sum()), seed + 40) * 7
			i = np.floor(q)
			f = q - i
			gone = hashed(i, np.full(on.sum(), n), seed + 41) < fell
			own = (hashed(i, np.full(on.sum(), n), seed + 42) - 0.5) * min(0.22, 0.35 * (b - a)) * (long_ < 90)
			side = np.minimum(f, 1 - f) * long_
			wide = 0.35 + 1.1 * step(0.28, 0.72, 0.5 + 0.9 * noise3(spot * (1, 1, 0.3), 4.5, seed + 80 + n, 2))		# (a joint gapes here and is shut there, a lip stands out here and is worn there)
			out[on] = far * wide + own - gone * min(0.55, 0.5 * (b - a)) - (long_ < 90) * 0.07 * (1 - step(0.0, 0.10, side)) * (hashed(i, np.full(on.sum(), n), seed + 43) < 0.5)
		joint = np.minimum(joint, np.abs(d - b))
		if far > 0.1:
			lip = np.where(d > b - 0.2, d - b, lip)
	return out * hold, joint, lip


def limestone(c, p, at, more, n_v, h):
	"""The same answer as slate's (how far out, and the four matters), for a rock of level beds: the beds' own ladder, faces broken in planes, runnels and pits where rain came, chips on the edges. The matters: R a fresh break,
	G the ochre of the breaks alone, B a ledge's soil, A the dark runs that come down from the lips. Every number is the config's, keys "ladder" and "weather"."""
	free, scar, seed, _, edge, seen, sky = more.T
	k, s0, D = c["weather"], p["seed"], p.get("high_m", 6.0)
	heap_ = bool(p.get("heap"))
	u, w, v = at[:, 0], at[:, 1], at[:, 2]
	if heap_:
		v = v * 0.9 + 0.35 * u * np.sin(seed) + 0.35 * w * np.cos(seed * 1.7)
	flat, block = np.abs(n_v[:, 2]), hashed(seed, seed * 0, s0 + 9)
	across = 1 - step(0.55, 0.9, flat)
	young_ = np.clip(scar + 0.45 * step(0.55, 0.72, 0.5 + 0.8 * noise3(at, k["size_m"], s0 + 4, 3)), 0, 1)		# (where a slab fell)
	old = 1 - young_
	move, d, drawn = np.zeros(len(at), F), D - v, np.zeros(len(at), F)
	lip, joint = np.full(len(at), 99.0, F), np.full(len(at), 9.0, F)
	if not heap_:
		aside = np.abs(u) / (0.5 * p["wide_m"])
		blank = step(0.46, 0.62, 0.5 + 0.9 * noise3(at * (1, 1, 0.75), 11.0, s0 + 1, 2) + p.get("blank", 0.0)) * (1 - step(0.62, 0.86, aside))		# (a face that no bed crosses)
		wave = 0.45 * noise3(at * (1, 1, 0.3), 10.0, s0 + 2, 2) * (1 - step(0.6, 0.95, aside)) + 0.22 * noise3(at, 1.7, s0 + 3, 2) + 0.09 * noise3(at, 0.45, s0 + 28, 2)
		beds, joint, lip = ladder(c, p, u, w, d + wave, (1 - 0.85 * blank) * p.get("beds", 1.0), s0 + 600)
		move += beds * across * k.get("beds", 1.0)		# (0: they are cut, stone_cuts.py)
		# (the hairline between two beds of one mass)
		wide = np.maximum(0.03, 1.6 * h)
		fine = np.min([np.abs(d + wave - t) for t in k["hair_m"]], 0)
		gape = step(0.35, 0.62, 0.5 + 0.8 * noise3(at * (1, 1, 0.3), 4.0, s0 + 30, 2))
		drawn = np.maximum((1 - step(0.02, np.maximum(0.10, 1.2 * h), joint)) * (1 - 0.6 * blank), (1 - step(0.01, np.maximum(0.07, 1.1 * h), fine)) * gape) * across		# (what the mesh is too coarse to cut, its points still say dark)
		move -= k["hairline"] * np.maximum((1 - step(0.0, wide, joint)) * (1 - 0.7 * blank), (1 - step(0.0, wide, fine)) * gape) * across
	broken = np.maximum(young_, step(k["broken"][0], k["broken"][1], 0.5 + 0.8 * noise3(at * (1, 1, 0.8), k["broken"][2], s0 + 70, 3)))		# (calm here, broken there: never one density all over)
	for n, one in enumerate(k["facets"]):
		hold = 1 - step(0.22, 0.45, h / one["size"])
		if hold.max() > 0:
			lie, rim = facets(np.stack((u, w, 1.25 * v), 1) + 0.04 * one["size"] * noise3(at, one["size"] * 0.7, s0 + 60 + n, 2)[:, None], one["size"], s0 + 400 + 20 * n)
			move += one["deep"] * lie * hold * (one["least"] + (1 - one["least"]) * broken)
	sharp = step(0.03, 0.14, edge)
	move += c["broad"]["deep_m"] * (broad_of(c, at, seed, n_v, h) - 0.6)		# (a picture of a real wall at its true size, each mass its own window of it)
	# joints: few, tall, some open
	j = k["cracks"]
	face = np.where(np.abs(n_v[:, 0]) > np.abs(n_v[:, 1]), w, u) + 0.30 * noise3(at, 2.3, s0 + 6, 3) + 0.10 * v * (hashed(np.floor(v / 9), v * 0, s0 + 26) - 0.5)
	gap, cell = lattice(face + 31 * block, v, j["cell"], s0 + 200)
	wide = np.maximum(j["wide"], 1.6 * h)
	crack = np.maximum(0, 1 - gap / wide) * (cell < j["share"]) * step(0.36, 0.6, 0.5 + noise3(at, 3.6, s0 + 7, 2)) * across
	move -= j["deep"] * crack * np.minimum(1, 0.03 / wide + 0.5)
	# what rain dug: runnels down the old faces, deepest under a head; pits in the beds of the crown
	r = k["runnels"]
	run = noise3(at * (1, 1, r["long"]) + 0.12 * noise3(at, 0.9, s0 + 21, 2)[:, None] * (1, 1, 0), r["size"], s0 + 22, 2)
	groove = step(0.02, 0.32, -run) * across * (1 - 0.8 * scar)
	where = step(0.44, 0.62, 0.5 + 0.8 * noise3(at * (1, 1, 0.4), 7.0, s0 + 23, 2) + 0.12 * sky)
	move -= r["deep"] * groove * where
	r = k["pits"]
	there = old * (0.25 + 0.75 * broken) * step(0.50, 0.66, 0.5 + 0.8 * noise3(at, 4.0, s0 + 24, 2) + r["crown"] * (1 - step(1.0, 6.0, d)) - 0.05)
	for n, share in enumerate((1.0, 0.4, 0.17)):
		size = r["size"] * share
		hold = 1 - step(0.25, 0.5, h / size)
		if hold.max() > 0:
			bite, _ = scoops(np.stack((u, w, 1.15 * v), 1), size, s0 + 500 + 20 * n)
			move -= there * hold * r["deep"] * share ** 0.7 * step(0.18, 0.5, bite)
	# chips on the edges: planes, not hollows, large on a young face
	r = k["chips"]
	move -= r["round_m"] * sharp * old
	lie, _ = facets(np.stack((u, w, 1.4 * v), 1), r["size_m"], s0 + 300)
	small, _ = facets(np.stack((u, w, 1.4 * v), 1), r["size_m"] * 0.35, s0 + 340)
	chip = np.maximum(lie, 0) + 0.35 * np.maximum(small, 0) * (1 - step(0.06, 0.12, h))
	move -= sharp * (0.55 + 0.45 * young_) * r["deep"] * chip
	# the grain
	r = k["grain"]
	move += k["hollows"] * noise3(at, 2.6, s0 + 8, 2) + p.get("swell", k.get("swell", 0.0)) * noise3(at * (1, 1, 0.7), 7.5, s0 + 31, 2)		# (the calmest face swells slowly, over several metres)
	move += r[0] * noise3(at, 0.30, s0 + 11, 3) * (1 - step(0.07, 0.15, h)) + r[1] * noise3(at, 0.09, s0 + 12, 2) * (1 - step(0.03, 0.06, h))
	soil = step(0.66, 0.88, n_v[:, 2]) * step(0.3, 0.9, sky) * step(0.40, 0.58, 0.5 + 0.8 * noise3(at, 1.3, s0 + 13, 2) + 0.2 * (at[:, 2] > 4) + p.get("moss", 0.0))
	move *= 1 - 0.7 * soil
	move += soil * (0.03 + 0.05 * noise3(at, 0.3, s0 + 14, 2))
	move *= p.get("carved", 1.0) * (step(-0.35, -0.02, free) * 0.75 + 0.25)		# (carved: a wall's relief on a fallen stone hollows it like a shell)
	# the matters
	t = k["tones"]
	fresh = np.clip(scar * (0.75 + 0.5 * noise3(at, 1.6, s0 + 15, 2)) + t["cream"] * step(0.42, 0.66, 0.5 + 0.8 * noise3(at * (1, 1, 0.5), 5.0, s0 + 25, 3)) * (1 - scar), 0, 1)
	drip = 0.5 + noise3(at * (1, 1, 0.12), 0.8, s0 + 16, 3)
	rust = np.clip(t["ochre"] * scar * step(0.42, 0.60, drip + 0.12 * (1 - step(0.0, 1.5, joint))) * step(0.36, 0.56, 0.5 + 0.8 * noise3(at, 3.0, s0 + 17, 2)) + 0.25 * t["ochre"] * crack, 0, 1)
	rust *= (block < 0.05) if heap_ else 1 - step(0.2, 0.7, sky)		# (iron stays where rain does not wash it: under a roof, and on one fallen stone in twenty)
	# (water comes down from a lip in groups, some a metre long, some ten, here and not there; more under the head. WHERE is the points': they stand 12 cm apart and a thread is 2 to 5 wide; the threads are the broad picture's)
	broad = 0.5 + noise3(at * (1, 1, 0.07), 2.2, s0 + 19, 2)
	runs_ = step(*t["flow"], 0.5 + 0.9 * noise3(at * (1, 1, 0.25), 6.5, s0 + 20, 2))
	reach = t["run_m"] * (0.25 + 1.5 * np.clip(broad - 0.25, 0, 1))
	fall = np.minimum(np.where(d < 14, d, 99), np.maximum(lip, 0))
	black = step(0.40, 0.56, broad) * runs_ * (1 - step(0.35, 1.0, fall / np.maximum(reach, 0.3))) * across * (1 - 0.7 * scar)
	foot = 1 - step(0.3, 1.8, at[:, 2] + 1.0 * noise3(at, 1.7, s0 + 27, 2))
	grey = old * step(0.48, 0.68, 0.5 + 0.85 * noise3(at * (1, 1, 0.45), 7.5, s0 + 29, 3) + 0.10 * (1 - step(0.0, 5.0, d)))		# (where rain has gone over it longest)
	wet = np.clip(t["grey"] * grey + t["dark_runs"] * black + t["lines"] * np.maximum(drawn, crack) + 0.4 * foot + 0.35 * (1 - step(0.0, 0.25, joint)) * (sky < 0.5) * (1 - scar), 0, 1) if not heap_ else 0.3 * foot + p.get("grey", 0.0) * grey
	return np.stack((move, fresh, rust, soil, wet), 1).astype(F)


RELIEFS = {"limestone": limestone, "sheets": stone_sheets.cleaved, "grains": stone_shells.grained, "worn": stone_loose.worn}


# ---------------------------------------------------------------- divided

def wanted(c, at, seen, coarse):
	"""The edge where the stone is even; the edge where it steps is e["step"] of it."""
	e = c["edge"]
	z = at[:, 2]
	far = e["far"] * (1 + 0.5 * step(18, 30, z))
	away = np.maximum(np.maximum(e["reach_z"][0] - z, z - e["reach_z"][1]), 0)
	fine = far if coarse else np.minimum(far, e["reach"] + (far - e["reach"]) * np.minimum(away / e["fade_m"], 1))
	fine = np.where(z < e["reach_z"][0], e["hidden"], fine)
	return fine + (e["hidden"] - fine) * (1 - step(0.0, 0.1, seen))


# ---------------------------------------------------------------- what is read of a finished mesh

def thickness(tree, at, n, most=1.5):
	"""How much rock lies behind each point of a skin (at, its outward n), going straight in through all the closed blocks it is made of, metres (most: that or more; -1: the point is inside a block, nobody sees it), and how squarely the far side faces away (1: a board's; 0: an edge's)."""
	out, far = np.full(len(at), most), np.zeros(len(at))
	for k in range(len(at)):
		p, m = Vector(at[k]), Vector(n[k])
		hit = tree.ray_cast(p + m * 0.01, m)
		if hit[0] is not None and hit[1].dot(m) > 0:
			out[k] = -1
			continue
		spot, gone, deep = p - m * 0.004, 0.004, 1
		for _ in range(12):
			hit = tree.ray_cast(spot, -m, most - gone)
			if hit[0] is None:
				break
			gone += hit[3] + 1e-4
			spot = p - m * gone
			deep += 1 if hit[1].dot(m) > 0 else -1
			if deep == 0:
				out[k], far[k] = gone, -hit[1].dot(m)
				break
	return out, far


def sampled(at, tri, many, seed=3, over=0.0):
	"""Points strewn evenly over a mesh above this height: where, which face, and that face's normal."""
	n = np.cross(at[tri[:, 1]] - at[tri[:, 0]], at[tri[:, 2]] - at[tri[:, 0]]).astype(np.float64)
	area = np.linalg.norm(n, axis=1)
	rng = np.random.default_rng(seed)
	share = area * (at[tri][:, :, 2].mean(1) > over)
	face = rng.choice(len(tri), many, p=share / share.sum())
	a, b = rng.random((2, many))
	a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
	q = at[tri[face]]
	return q[:, 0] + (q[:, 1] - q[:, 0]) * a[:, None] + (q[:, 2] - q[:, 0]) * b[:, None], face, n[face] / area[face][:, None]


def empty():
	bpy.ops.wm.read_factory_settings(use_empty=True)
