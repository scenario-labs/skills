"""ROCK BROKEN BY TAKING BODIES AWAY. A block is a closed solid; a scar is what a closed cutter takes out of it (Blender's boolean, solver MANIFOLD). An edge is where two true surfaces meet: it has stone behind it, and no flap or sliver can exist.
The cuts alone: rock_engine.py says which block takes which, and every number is the rock's own (rocks/<rock>.json, "breaks"): what it does not say is refused by name (dialled). In Blender.
	sites		where rock breaks: its convex edges and corners first, in busy places parted by calm ones, then along the breaks already made; few on an even face. Told by rays: how much of the space round a spot is open, and which way
	bodies		the cutters: two to seven planes along the rock's own directions (its bed, its two upright joints), deep at one end where they stop on a joint, running out at the other; two of their planes meet on a third (square). One with rock all round its mouth is not struck: a body leaves by a free side
	bedded		the ladder of beds, cut in each face that shows; cracked: the joints that gape
	finished	a cutter's faces given the small relief of a fracture. It is cut fine where it will be the skin alone (band): the most of a cutter is in the air or in rock another one takes
	taken		each block less the cutters that touch it
	worn		the edges of old scars worn round
	corners		the shading normals, split at a break
WHAT HERE STILL THINKS OF ONE PLACE: height 0 is the ground (sites: nothing breaks under 0.1 m, and the foot is busier); a bed is level (a mass whose beds tilt is brought to where they are level first: its `space`)."""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import stone_mesh as R
from stone_relief import F, noise3, step, tell

WIDE_M = 0.08		# (an old edge rounder than this is eased over as many triangles as it takes; under it, worn as it always was)
COARSE_M = 0.25		# (a cutter's edge where it will be nobody's skin, and in the draft)
ASKED = ("rounds", "power", "busy", "calm", "deep", "long", "tilt_deg", "joints_deg", "scatter_deg", "seam", "leaf_m", "warp", "grain_m", "stairs_m", "crease_m", "fine_m", "round_m", "fresh", "faded", "relief", "beds", "joints", "edges", "tier_m",
	"square", "corner", "rim", "free_m", "torn", "oblique", "foot", "behind_m", "hidden_m", "angle", "least_m3", "short_m", "short_within_m", "set_back_m")		# (what a rock that breaks must say)


def dialled(k, d):
	"""The hand's dials carried to these numbers: age, erosion, softness, sharpness (1: as tuned)."""
	missing = [w for w in ASKED if w not in k and not (w in ("beds", "seam", "joints_deg") and "leaves" in k)]		# (a rock says its beds, or the leaves it splits in)
	if missing:
		raise SystemExit("this rock does not say how it breaks: " + ", ".join(missing))
	k = {**k, "beds": dict(k.get("beds", {"old": 0.0})), "joints": dict(k["joints"])}
	age = d.get("age", 1.0)
	k["rounds"] = [{**r, "old": min(1.0, r["old"] * age), "per_100m2": r["per_100m2"] * d.get("sharpness", 1.0)} for r in k["rounds"]]
	k["beds"]["old"] = min(1.0, k["beds"]["old"] * (0.4 + 0.6 * age))
	k["round_m"] *= d.get("softness", 1.0) * (0.5 + 0.5 * age)
	k["joints"]["per_100m2"] *= d.get("erosion", 1.0)
	return k


def unit(a):
	return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def faces_of(at, tri):
	n = np.cross(at[tri[:, 1]] - at[tri[:, 0]], at[tri[:, 2]] - at[tri[:, 0]]).astype(np.float64)
	big = np.linalg.norm(n, axis=1)
	return n / np.maximum(big, 1e-14)[:, None], big / 2


def shells(at, tri):
	got = R.shells_of(len(at), np.concatenate((tri[:, 0], tri[:, 1])), np.concatenate((tri[:, 1], tri[:, 2])))
	got = np.asarray(got[1] if isinstance(got, tuple) else got)
	return np.unique(got[tri[:, 0]], return_inverse=True)[1].ravel()


def whole(tri, count):
	"""Every edge between two faces that run it both ways: a solid the boolean can read."""
	e = np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]))
	a = np.sort(e[:, 0] * count + e[:, 1])
	b = np.sort(e[:, 1] * count + e[:, 0])
	return len(a) == len(b) and bool((a == b).all()) and bool((a[1:] != a[:-1]).all())


def pairs(tri, count):
	"""Each edge once: its two points, its two faces (an edge of one face, or of more than two, is left out of the faces), and which edge each side of a face is."""
	e = np.stack((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]), 1).reshape(-1, 2)
	key, first, back, many = np.unique(e.min(1) * count + e.max(1), return_index=True, return_inverse=True, return_counts=True)
	back = back.ravel()
	face = np.arange(len(e)) // 3
	last = np.zeros(len(key), np.int64)
	last[back] = face
	two = np.stack((face[first], last), 1)
	return np.stack((key // count, key % count), 1), two, many == 2, back.reshape(-1, 3)


def corners(at, tri, degrees, power=1.0):
	"""A shading normal a corner: the mean of the faces one reaches round the point without crossing a break, by their angle there. The points told again where they have two. Points, triangles, normals, and which point each one was."""
	e, two, ok, side = pairs(tri, len(at))
	n, _ = faces_of(at, tri)
	joined = ok & ((n[two[:, 0]] * n[two[:, 1]]).sum(1) > math.cos(math.radians(degrees)))
	group = np.arange(3 * len(tri)).reshape(-1, 3)
	where = np.full((len(e), 2, 2), -1)		# (for each edge, each of its faces, the corner at its first and its second point)
	for k in range(3):
		s = side[:, k]
		second = (two[s, 0] != np.arange(len(tri))).astype(int)
		for c in (k, (k + 1) % 3):
			where[s, second, (tri[:, c] != e[s, 0]).astype(int)] = 3 * np.arange(len(tri)) + c
	a = np.concatenate((where[joined, 0, 0], where[joined, 0, 1]))
	b = np.concatenate((where[joined, 1, 0], where[joined, 1, 1]))
	label = group.ravel().copy()
	for _ in range(60):
		low = np.minimum(label[a], label[b])
		new = label.copy()
		np.minimum.at(new, a, low)
		np.minimum.at(new, b, low)
		new = new[new]
		if (new == label).all():
			break
		label = new
	p = at[tri].astype(np.float64)
	wide = np.empty((len(tri), 3))
	for k in range(3):
		u, v = unit(p[:, (k + 1) % 3] - p[:, k]), unit(p[:, (k + 2) % 3] - p[:, k])
		wide[:, k] = np.arccos(np.clip((u * v).sum(1), -1, 1))
	area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
	kept, back = np.unique(label, return_inverse=True)
	back = back.ravel()
	w = (wide * (area ** power)[:, None]).ravel()
	normal = unit(np.stack([np.bincount(back, w * np.repeat(n[:, q], 3), len(kept)) for q in range(3)], 1))
	old = tri.ravel()[kept]
	return back.reshape(-1, 3), old, normal.astype(F)


# ---------------------------------------------------------------- the cutters

def solid(planes, centre, half):
	import bmesh
	bm = bmesh.new()
	bmesh.ops.create_cube(bm, size=2 * half)
	bmesh.ops.translate(bm, verts=bm.verts[:], vec=centre)
	for co, no in planes:
		got = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
		rim = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
		if len(rim) > 2:
			bmesh.ops.edgeloop_fill(bm, edges=rim)
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
	bmesh.ops.triangulate(bm, faces=bm.faces[:])
	bm.verts.index_update()
	out = np.array([v.co for v in bm.verts]).reshape(-1, 3), np.array([[v.index for v in f.verts] for f in bm.faces], np.int64).reshape(-1, 3)
	bm.free()
	return out


def split(at, tri, fine, of, band=None):
	"""Every edge longer than its place asks cut in two, both its sides at once, until none is. fine: metres, a point; of: whose each point is; band(points): where the fine edge is asked, COARSE_M elsewhere."""
	for _ in range(14):
		e = np.stack((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]), 1)
		key, back = np.unique((e.min(2) * len(at) + e.max(2)).ravel(), return_inverse=True)
		a, b = key // len(at), key % len(at)
		long_, want = np.linalg.norm(at[a] - at[b], axis=1), 0.7 * (fine[a] + fine[b])
		cut = long_ > want
		if band is not None and cut.any():
			cut &= long_ > 1.4 * COARSE_M
			some = np.flatnonzero((long_ > want) & ~cut)
			cut[some] = band((at[a[some]] + at[b[some]]) / 2)
		if not cut.any():
			break
		new = np.full(len(key), -1)
		new[cut] = len(at) + np.arange(cut.sum())
		at, fine, of = np.concatenate((at, (at[a[cut]] + at[b[cut]]) / 2)), np.concatenate((fine, (fine[a[cut]] + fine[b[cut]]) / 2)), np.concatenate((of, of[a[cut]]))
		m = new[back.reshape(-1, 3)]
		marks = (m >= 0).sum(1)
		out = [tri[marks == 0]]
		for count in (1, 2, 3):
			on = np.flatnonzero(marks == count)
			if not len(on):
				continue
			g = m[on] >= 0
			first = np.argmax(g, 1) if count == 1 else (np.argmin(g, 1) + 1) % 3 if count == 2 else np.zeros(len(on), np.int64)
			ix, r = (first[:, None] + np.arange(3)) % 3, np.arange(len(on))[:, None]
			v, w = tri[on][r, ix], m[on][r, ix]
			P = (v[:, 0], v[:, 1], v[:, 2], w[:, 0], w[:, 1], w[:, 2])
			for f in {1: ((0, 3, 2), (3, 1, 2)), 2: ((3, 1, 4), (0, 3, 4), (0, 4, 2)), 3: ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))}[count]:
				out.append(np.stack([P[q] for q in f], 1))
		tri = np.concatenate(out)
	return at, tri, of


def body(p, g, axes, s, k, rng, made, level):
	"""One cutter at the spot p of a face or an edge that is open towards g. axes: the bed's normal and the two joints'. Its breaks, and its bounds: planes that must stand in the air (bodies)."""
	aside = np.abs(axes @ g) + rng.uniform(0, 0.25, 3)
	t = axes[aside.argmin()] * rng.choice((-1, 1))		# (along the edge, or along the face)
	t = unit(t - 0.6 * (t @ g) * g)
	o = unit(np.cross(g, t))
	d, L = s * rng.uniform(*k["deep"]), s * rng.uniform(*k["long"])
	kind = rng.choice(list(made), p=np.array(list(made.values())) / sum(made.values()))
	lean = lambda v: unit(v + math.tan(math.radians(k["tilt_deg"])) * rng.normal(0, 0.6, 3))
	if kind in ("block", "chip") and (np.abs(axes @ g) > 0.38).sum() < 2:		# (a face open one way alone loses a scale, never a box: a box punched in it is a post hole)
		kind, s = "leaf", min(3 * s, 1.6)
		d, L = d, s * rng.uniform(*k["long"])
	wall = lambda low, high: rng.uniform(low, high)
	if kind == "plate":		# (between two planes of the sheets: what comes off a rock that splits. It lies along them exactly, is long down them, and ends torn, on no joint)
		q = k["plate"]
		c = axes[0] * (1 if axes[0] @ g >= 0 else -1)
		th = rng.uniform(*q["thick_m"]) * (0.5 + 0.5 * min(s, 2.0))
		w = g - (g @ c) * c
		w = unit(w if np.linalg.norm(w) > 0.25 else np.cross(c, rng.normal(0, 1, 3)))
		along = np.cross(c, w)
		L, a = s * rng.uniform(*q["long"]), s * rng.uniform(*q["in"])
		hair = lambda v: unit(v + 0.012 * rng.normal(0, 1, 3))
		planes = [(p - c * th, -hair(c))] + ([] if c @ g > 0.3 else [(p + c * rng.uniform(0.1, 0.8) * th, hair(c))])
		for side in (1, -1):
			t = math.radians(rng.uniform(*q["torn_deg"]))
			planes.append((p - w * a * rng.uniform(0.7, 1.0) + side * along * L * rng.uniform(0.0, 0.2), -unit(math.cos(t) * w - side * math.sin(t) * along + 0.15 * rng.normal(0, 1) * c)))
		return planes, [(p + w * 1.2 * s, w), (p + along * L / 2, along), (p - along * L / 2, -along)] + ([(p + c * 0.7 * s, c)] if c @ g > 0.3 else [])
	if kind == "chip":		# (a flake: deep near one end, it runs out at both, a third face now and then)
		d *= 0.8
		long_, short = L * rng.uniform(0.5, 0.9), L * rng.uniform(0.12, 0.4)
		q = p - g * d
		planes = [(q, -lean(unit(g - d / long_ * t + wall(-0.35, 0.35) * o))), (q, -lean(unit(g + d / short * t + wall(-0.35, 0.35) * o)))]
		if rng.random() < 0.45:
			planes += [(q + g * 0.25 * d, -lean(unit(g + rng.choice((-1, 1)) * wall(0.5, 1.1) * o)))]
		return planes, [(p + t * 1.3 * L, t), (p - t * 1.3 * L, -t), (p + o * 1.3 * s, o), (p - o * 1.3 * s, -o), (p + g * 0.9 * s, g)]
	if kind == "leaf":		# (a leaf: thin, wide; it stops on one joint, or two that meet, runs out everywhere else, and its outline is torn. Stopped on three sides it was a panel let into the wall)
		d = rng.uniform(*k["leaf_m"]) * (0.7 + 0.3 * s)
		q = p - g * d - t * 0.5 * L
		aside = rng.choice((-1, 1)) * d / s * rng.uniform(0.5, 1.4)
		planes = [(q - o * np.sign(aside) * 0.6 * s, -unit(g - d / L * wall(0.7, 1.3) * t - aside * o)), (q, -unit(t + wall(-0.35, 0.35) * o + wall(0.0, 0.8) * g))]
		if rng.random() < 0.5:
			planes += [(p - o * np.sign(aside) * s * wall(0.3, 0.8), unit(-np.sign(aside) * o + wall(-0.35, 0.35) * t - wall(0.1, 1.0) * g))]
		for _ in range(rng.integers(2, 5)):
			a = rng.uniform(0, 2 * math.pi)
			w = math.cos(a) * t + math.sin(a) * o
			planes += [(p + w * wall(0.45, 0.8) * (abs(math.cos(a)) * 0.6 * L + abs(math.sin(a)) * s), unit(w - wall(0.2, 2.0) * g))]
		return planes, [(p + t * 1.2 * L, t), (p + o * 1.5 * s, o), (p - o * 1.5 * s, -o), (p + g * 0.5 * s, g)]
	# what falls has the shape of the joints round it: a face of the scar on each set of planes that the spot is open to, and two on each it is not
	def snap(v):
		much = math.tan(math.radians(k["scatter_deg"])) * 0.6 if rng.random() > k["oblique"] else 0.45
		return unit(v + much * rng.normal(0, 1, 3).clip(-1.4, 1.4))
	planes, bounds, open_, deep_ = [], [], axes @ g, []
	for i in np.argsort(-np.abs(open_)):
		ax, reach = axes[i], s * (rng.uniform(0.35, 0.75) if i else rng.uniform(0.3, 0.8))
		if abs(open_[i]) > 0.38:
			ax = ax * np.sign(open_[i])
			deep_.append((level(p - ax * d * rng.uniform(0.7, 1.4), i, s), -snap(ax)))
			planes.append(deep_[-1])
			bounds.append((p + ax * 0.9 * s, ax))
		else:
			hard = rng.choice((1, -1))
			for side in (1, -1):		# (it stops on a joint at one end alone and runs out at the other: two walls face to face are a doorway. A wall never leans into the rock: undercut, a scar is a slit and its lip a blade)
				ends = side == hard and rng.random() > k["torn"]
				slope = rng.uniform(0.0, 0.35) if ends else rng.uniform(1.2, 3.0)
				at = p + side * ax * reach * rng.uniform(0.5, 1.1) - g * d
				planes += [(level(at, i, s) if ends else at, unit(side * snap(ax) - slope * g))]
				if ends:
					deep_.append(planes[-1])
	for a in range(len(deep_)):		# (its planes seldom meet square: a corner of rock tears across. Square corners everywhere are a mason's)
		for b in range(a):
			(qa, na), (qb, nb) = deep_[a], deep_[b]
			if abs(na @ nb) > 0.6 or rng.random() < k["square"]:
				continue
			c = na @ nb
			u, v = (qa - p) @ na, (qb - p) @ nb
			edge = p + (u - c * v) / (1 - c * c) * na + (v - c * u) / (1 - c * c) * nb
			no = unit(rng.uniform(0.35, 1.0) * na + rng.uniform(0.35, 1.0) * nb + rng.normal(0, 0.16, 3))
			planes.append((edge - no * s * rng.uniform(*k["corner"]), no))
	return planes, bounds


def finished(raw, k, seed, band=None, coarse=False):
	"""The cutters' triangles cut fine and their faces broken: warped a little by their size, stepped by a few millimetres, a grain on them. raw: a list of {at, tri, big (its size), g (the way it is open), wave (it follows the beds), warp, n: its number, which its relief is drawn from, so that two blocks it crosses are broken by one surface}. band: split. coarse: for the draft. A list of (points, triangles)."""
	if not raw:
		return []
	at, tri, of, base = [], [], [], 0
	for n, q in enumerate(raw):
		if len(q["tri"]) < 4:
			continue
		at.append(q["at"])
		tri.append(q["tri"] + base)
		of.append(np.full(len(q["at"]), n))
		base += len(q["at"])
	at, tri, of = np.concatenate(at).astype(np.float64), np.concatenate(tri), np.concatenate(of)
	size, g = np.array([q["big"] for q in raw]), np.array([q["g"] for q in raw])
	fine = np.array([q.get("fine") or np.clip(0.07 * q["big"], *k["fine_m"]) for q in raw])[of]
	up = (at * g[of]).sum(1)		# (what stands out in the air cuts nothing: coarse)
	low, high = np.full(len(raw), np.inf), np.full(len(raw), -np.inf)
	np.minimum.at(low, of, up)
	np.maximum.at(high, of, up)
	fine = fine * (1 + 5 * step(0.55, 0.95, (up - low[of]) / np.maximum(high - low, 1e-6)[of]))
	at, tri, of = split(at, tri, np.maximum(fine, COARSE_M) if coarse else fine, of, None if coarse else band)
	own = np.array([q.get("n", i) for i, q in enumerate(raw)])[of]
	big, g = size[of][:, None], g[of]
	wavy, bent = np.array([q.get("wave", 0.0) for q in raw])[of], np.array([q.get("warp", 1.0) for q in raw])[of][:, None]
	def warp(x, wide, s0):
		return np.stack([noise3(x / wide, 1.0, s0 + 50 * a, 2) for a in range(3)], 1)
	out = at + bent * k["warp"] * 2 * big * warp(at + 13.7 * own[:, None], 0.55 * big, seed + 1)
	bend = np.array([q.get("bend", 0.0) for q in raw])[of]
	if bend.any():		# (a crack wanders, a hand at a time and a metre at a time, both its lips together)
		away = 0.16 * noise3(at / 1.6 + 3.1 * own[:, None], 1.0, seed + 8, 2) + 0.05 * noise3(at / 0.35, 1.0, seed + 9, 2)
		out = out + g * (bend * (away + 0.02 * np.round(2.5 * noise3(at / 0.8, 1.0, seed + 10, 1))))[:, None]
	if wavy.any():
		out[:, 2] -= wavy * waved(at, k)
	out = out + 2 * k["grain_m"] * warp(at, 0.07, seed + 2)
	q = 3.5 * noise3(at / (0.4 * big) + 5.1 * own[:, None], 1.0, seed + 3, 3) + (at @ np.array((0.3, 0.5, 0.8))) / (0.35 * big[:, 0])
	stair = np.floor(q) + step(0.42, 0.58, q - np.floor(q)) - q		# (hackle: it runs flat, then drops to the next)
	low, high = k["stairs_m"]
	out = out + bent * g * (stair * np.clip(0.02 * big[:, 0], low, high))[:, None]
	if "leaf_steps" in k:		# (a break across the sheets is a book's edge: each leaf ends a little before the next)
		lay = np.array([q.get("lay", (0.0, 0.0, 0.0)) for q in raw])[of]
		flat = g - (g * lay).sum(1)[:, None] * lay
		for n, (thick, much) in enumerate(k["leaf_steps"]):
			v = (at * lay).sum(1) / thick + 0.3 * noise3(at, 0.9, seed + 40 + n, 2)
			out = out + flat * (much * ends_of(v, (at * np.cross(lay, g)).sum(1) / (9 * thick), np.clip(3 * k["fine_m"][0] / thick, 0.15, 1.0), seed + 50 + n))[:, None]
	soft = np.array([q.get("creased", 1.0) for q in raw])[of]
	for much, wide, s0 in ((k["crease_m"][0], 0.42, 20), (k["crease_m"][1], 0.15, 22)):
		up, down = (np.abs(noise3(at + 7.3 * own[:, None], wide, seed + s0 + j, 1)) for j in (0, 1))
		out = out + g * (soft * 2.2 * much * (up - down) * np.clip(big[:, 0] / (1.5 * wide), 0.15, 1))[:, None]
	order = np.argsort(of[tri[:, 0]], kind="stable")
	tri = tri[order]
	ends = np.searchsorted(of[tri[:, 0]], np.arange(len(raw) + 1))
	return [R.compact(out, tri[a:b]) if b > a else None for a, b in zip(ends, ends[1:])]


def ends_of(v, along, wide, seed):
	"""How far out each leaf of a book's edge ends, -1 to 1: v, across the leaves, one a leaf; along: down them, one a length over which its end wanders; wide: over what share of a leaf it goes to the next (a step sharper than the mesh is a row of teeth)."""
	i = np.floor(v)
	one = lambda q: (2.4 * noise3(np.stack((17.3 * q, along, 5.1 * q), 1), 1.0, seed, 2)).clip(-1, 1)
	a = one(i)
	return a + (one(i + 1) - a) * step(1 - wide, 1.0, v - i)


def waved(at, k):
	"""How the beds bend: one field for the whole piece, so that a bed goes on from a block to the next."""
	w = k["beds"].get("wave_m", (0.0, 0.0, 0.0))
	return w[0] * noise3(at * (1, 1, 0.3), 10.0, k["seed"] + 2, 2) + w[1] * noise3(at, 1.7, k["seed"] + 3, 2) + w[2] * noise3(at, 0.45, k["seed"] + 28, 2)


def buried(tree, p, g):
	"""Whether a spot is inside rock, looked for along g, through every block that overlaps there."""
	spot, way, gone, deep = Vector(p), Vector(g), 0.0, 0
	for _ in range(12):
		hit = tree.ray_cast(spot + way * gone, way, 12.0)
		if hit[0] is None:
			return False
		gone += hit[3] + 1e-3
		deep += -1 if hit[1].dot(way) > 0 else 1
		if deep < 0:
			return True
	return False


def shut_in(p, v, f, g, tree, least, s):
	"""Whether a cutter would leave a hole with a rim all round it. A body leaves by a side that is free: an edge, a bed that gapes, a joint, an older scar. Half way down the scar, of sixteen ways along the face,
	at least this many must come out of the cutter in open air."""
	n, big = faces_of(v, f)
	mid = np.average(v[f].mean(1), axis=0, weights=np.maximum(big, 1e-12))
	low = p + g * min(-0.02, 0.5 * ((v - p) @ g).min())
	off = ((v[f[:, 0]] - low) * n).sum(1)
	if off.min() < 0:		# (the spot's own foot is out of a leaning cutter)
		low = low + 0.5 * (mid - g * ((mid - low) @ g) - low)
		off = np.maximum(((v[f[:, 0]] - low) * n).sum(1), 0)
	a = unit(np.cross(g, (0.31, 0.17, 0.93)))
	b = np.cross(g, a)
	free = 0
	for t in np.arange(16) * math.pi / 8:
		w = math.cos(t) * a + math.sin(t) * b
		along = n @ w
		on = along > 1e-6
		end = (off[on] / along[on]).min() + 0.02 + 0.05 * s
		free += not (buried(tree, low + w * end, g) or buried(tree, low + w * (end + 0.09 + 0.1 * s), g))		# (a crack as wide as a finger is no free side)
	return free < least


def broken_out(p, g, breaks, bounds, tree, rng, s):
	"""A cutter none of whose bounds is a face of the rock: where one would stand in it (four square corners, a slot in the middle of a wall), the scar ends broken there, its end climbing out to the face. None: the rock shuts it in even so."""
	for turn in range(3):
		v, f = solid(breaks + bounds, p, 4 * s)
		if len(f) < 4:
			return v, f
		n, big = faces_of(v, f)
		mid, bad = v[f].mean(1), []
		for i, (co, no) in enumerate(bounds):
			on = np.flatnonzero((np.abs((mid - co) @ no) < 1e-3) & (n @ no > 0.999) & (big > 1e-5))
			if not len(on):
				continue
			q = np.concatenate([np.einsum("nkd,k->nd", v[f[on]], w) for w in ((1 / 3, 1 / 3, 1 / 3), (0.7, 0.15, 0.15), (0.15, 0.7, 0.15), (0.15, 0.15, 0.7))]) - 0.02 * s * no
			if (np.array([buried(tree, x, g) for x in q]) * np.tile(big[on], 4)).sum() > 0.08 * 4 * big[on].sum():
				bad.append(i)
		if not bad:
			return v, f
		if turn == 2 or any(bounds[i][1] @ g > 0.9 for i in bad):
			return None
		for i in bad:
			co, no = bounds[i]
			w = unit(no - (no @ g) * g)
			at = p + w * abs((co - p) @ no) * rng.uniform(0.6, 0.95) / (1 + turn)
			breaks = breaks + [(at, unit(w - rng.uniform(1.0, 2.4) * g + 0.25 * rng.normal(0, 1, 3)))]
	return None


def bodies(spots, ways, axes, sizes, k, rng, kinds, high=0.0, tree=None):
	def level(q, i, s):		# (a bed's plane goes to the joint of the beds near it: a roof is the underside of a bed)
		if i or s < 0.4 or not k["levels_m"]:
			return q
		at = high - np.asarray(k["levels_m"]) - waved(q[None], k)[0]
		near = at[np.abs(at - q[2]).argmin()]
		return np.array((q[0], q[1], near)) if abs(near - q[2]) < 0.5 * s else q
	raw, windows = [], 0
	for p, g, ax, s in zip(spots, ways, axes, sizes):
		if any(abs(p[2] - z) < 0.9 * s + 0.3 for z in k.get("joins", ())):		# (one storey would lose what the other keeps)
			continue
		if "shell" in kinds:		# (what peels: a closed curved cutter)
			import stone_shells
			got = stone_shells.flake(p, g, s, k, rng, k["seed"] + len(raw), (np.abs(ax @ g) > 0.38).sum() > 1)
			if got:
				raw.append({"at": got[0], "tri": got[1], "big": s, "g": g, "spot": len(raw), "lay": ax[0], "kind": "scale", "creased": 0.0, "warp": 0.1, "fine": max(k["fine_m"][1], 0.03 * s)})
			continue
		for _ in range(4 if tree else 1):		# (one body does not leave by this side: another, of other joints, may)
			breaks, bounds = body(p, g, ax, s, k, rng, kinds, level)
			got = broken_out(p, g, breaks, bounds, tree, rng, s) if tree else solid(breaks + bounds, p, 4 * s)
			if got and tree and not {"leaf", "plate"} & set(kinds) and len(got[1]) > 3 and shut_in(p, *got, g, tree, k["rim"], s):
				got = None
			if got:
				break
		else:
			windows += 1
			continue
		v, f = got
		raw.append({"at": v, "tri": f, "big": s, "g": g, "spot": len(raw) + windows, "lay": ax[0], "kind": "scale" if {"leaf", "plate"} & set(kinds) else "scar", "creased": 0.0 if {"leaf", "plate"} & set(kinds) else 1.7 if rng.random() < k["torn"] else 0.8, "warp": 0.15 if {"leaf", "plate"} & set(kinds) else 1.0})
	if windows:
		tell("windows not struck:", windows, "of", len(spots))
	return raw


def bedded(faces, k, rng, blank):
	"""The ladder of a rock of level beds cut in one block: for each of its faces that show, what stands before the face drawn back by a bed's depth, between the bed's two levels, length by length between two joints.
	The union of its faces' cutters is the block less the block drawn in: a bed turns its corners. faces: [{co, no: a point and its outward normal; lo, hi: the box of what is seen of it; high: the level its ladder is told from; calm; ladder: [from, to: metres under high, how far out, how long its slabs are, how many fell,
	and when it is of this piece alone how far from its middle it goes: metres]; hair: the hairlines' levels}]."""
	raw, b_ = [], k["beds"]
	shift = rng.uniform(-1, 1) * b_["shift_m"]		# (a bed steps at the joint between two blocks, and turns the corners of each)
	def field(at, n, j, wide=4.5):
		return 0.5 + 1.1 * float(noise3(np.array([[at[0], at[1], 0.0]]) + 17.3 * n, wide, k["seed"] + 60 + j, 2)[0])
	for number in range(max((len(q["ladder"]) for q in faces), default=0)):
		for q in (q for q in faces if number < len(q["ladder"])):
			co, no, lo, hi, high = np.asarray(q["co"], float), unit(np.asarray(q["no"], float)), q["lo"], q["hi"], q["high"]
			a, b, far, long_, fell, *within = q["ladder"][number]
			top, foot = high - a + shift, high - b + shift
			if top < lo[2] + 0.1 or foot > hi[2] - 0.1 or foot < -2.5:
				continue
			o = unit(np.cross((0, 0, 1), no))
			corners = np.array([(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]) @ o[:2]
			x, end, cuts = corners.min(), corners.max(), []
			while x < end:
				run = (long_ if long_ < 90 else 4.0) * rng.uniform(0.3, 1.3)
				mid = co + o * (x + run / 2 - co @ o)
				mid = mid - no * 0 + np.array((0, 0, 1)) * ((top + foot) / 2 - mid[2])
				mid = mid - no * ((mid - co) @ no)
				calm = max(q["calm"], float(blank(mid)))
				if far < -0.1:		# (a slot between two beds)
					gape = step(b_["gone"] - 0.02, b_["gone"] + 0.22, field(mid, number, 0))
					deep = -far * gape * rng.uniform(*b_["wide"]) * (1 - 0.7 * calm)
				else:		# (a length drawn back behind the lips, or a piece of a lip fallen)
					deep = (b_["out_m"] * max(0.0, 1 - far / max(b_["out_m"], 1e-3)) * rng.uniform(0.4, 1.3) if far < 0.15 else rng.uniform(0.15, 0.5) * (rng.random() < fell / b_["back"])) * (field(mid, number, 1) < b_["back"] + 0.04) * (calm < 0.6)
				if deep > 0.03 and not (within and abs(mid[0]) + 0.3 * run > within[0]):
					lean = lambda much: rng.normal(0, much)
					sides = [(mid - o * run * 0.5, unit(-o - no * rng.uniform(0.0, 0.7) + np.array((0, 0, lean(0.12))))), (mid + o * run * 0.5, unit(o - no * rng.uniform(0.0, 0.7) + np.array((0, 0, lean(0.12)))))]
					tilt = unit(no + 0.06 * rng.normal(0, 1) * o + np.array((0, 0, lean(0.05))))
					cut = [(mid - no * deep, -tilt), (mid + no * 0.8, no), ((mid[0], mid[1], top), (lean(0.02), lean(0.02), 1)), ((mid[0], mid[1], foot), (lean(0.02), lean(0.02), -1))] + sides
					cuts.append([x, x + run, deep, mid, cut, rng.random() < b_["old"]])
				x += run
			own = np.random.default_rng([k["seed"], number, int(abs(co[0]) * 1000), 11])
			for n, (x0, x1, deep, mid, cut, old) in enumerate(cuts):
				for side, end_, to in ((-1, x0, cuts[n - 1] if n else None), (1, x1, cuts[n + 1] if n + 1 < len(cuts) else None)):
					if to is None or abs(to[0 if side > 0 else 1] - end_) > 0.05 or to[2] < 0.6 * deep:		# (nothing was taken on past it: the bed is broken there and climbs out to the face. Cut square, it was a slot let into the wall)
						cut[4 + (side > 0)] = (cut[4 + (side > 0)][0], unit(side * o - no * own.uniform(0.9, 2.4) + np.array((0, 0, own.normal(0, 0.35)))))
				v, f = solid(cut, mid, 0.6 * (x1 - x0) + (b - a) + 3)
				if len(f) > 3:
					raw.append({"at": v, "tri": f, "big": min(1.6, 0.5 * (b - a) + 0.6), "g": no, "wave": 1.0, "fine": 0.05, "age": old})
	s = k["seam"]
	for number in range(max((len(q["hair"]) for q in faces), default=0)):
		for q in (q for q in faces if number < len(q["hair"])):
			co, no, lo, hi = np.asarray(q["co"], float), unit(np.asarray(q["no"], float)), q["lo"], q["hi"]
			z = q["high"] - q["hair"][number] + shift
			if not lo[2] + 0.3 < z < hi[2] - 0.3 or z < 0.2:
				continue
			o = unit(np.cross((0, 0, 1), no))
			corners = np.array([(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]) @ o[:2]
			x, end = corners.min() - rng.uniform(0, 3), corners.max()
			while x < end:
				run, d, w = rng.uniform(*s["long_m"]), rng.uniform(*s["deep_m"]), rng.uniform(*s["gape_m"])
				if rng.random() < s["share"]:
					mid = co + o * (x + run / 2 - co @ o)
					mid = mid + np.array((0, 0, z - mid[2]))
					mid = mid - no * ((mid - co) @ no)
					tip, up = mid - no * d, np.array((0, 0, 1.0))
					cut = [(tip, unit(up - w / 2 / d * no)), (tip, unit(-up - w / 2 / d * no)), (mid + o * run / 2, unit(o - 1.5 * d / run * no)), (mid - o * run / 2, unit(-o - 1.5 * d / run * no)), (mid + no * 0.6, no)]
					v, f = solid(cut, mid, run + 1)
					if len(f) > 3:
						raw.append({"at": v, "tri": f, "big": 0.8, "g": no, "wave": 1.0, "fine": 0.05, "warp": 0.12, "creased": 0.0, "age": True})
				x += run
	return raw


def leaved(faces, k, rng, blank):
	"""The edge of a book: a face that crosses the sheets drawn back leaf by leaf, length by length, each to its own depth, its ends torn. bedded's, for a rock with no ladder: the sheets lie as its planes say, and how thick each is, how long, how far back is drawn ("leaves": stands: how many times its thickness one may stand out alone, torn: how aslant its ends are; thick_m, long_m, back_m from and to, share: how many went back, busy: how much more where it breaks). faces: [{co, no, lay: the sheets' normal, on: the points of the block on that face}]."""
	raw, q_ = [], k["leaves"]
	for q in faces:
		co, no, lay = q["co"], q["no"], q["lay"]
		o = unit(np.cross(lay, no))
		in_ = unit(lay - (lay @ no) * no)
		s, end = (q["on"] @ lay).min() - 0.1, (q["on"] @ lay).max() + 0.1
		spots = np.arange((q["on"] @ o).min() - 2, (q["on"] @ o).max() + 2 + q_["long_m"][1], 0.4)
		was = [(np.zeros(len(spots)), 9.0)] * 2		# (how far back the two leaves before this one were drawn, along them, and how thick each is)
		while s < end:
			thick = q_["thick_m"][0] + (q_["thick_m"][1] - q_["thick_m"][0]) * rng.random() ** 2
			near = q["on"][np.abs(q["on"] @ lay - s - thick / 2) < 1.0]
			near = near if len(near) > 1 else q["on"]
			x, far, now = (near @ o).min() - rng.uniform(0, 1.5), (near @ o).max(), np.zeros(len(spots))
			while x < far:
				run = rng.uniform(*q_["long_m"])
				mid = co + o * (x + run / 2 - co @ o)
				mid = mid + in_ * ((s + thick / 2 - mid @ lay) / (in_ @ lay))
				field = 0.5 + 1.1 * float(noise3(mid[None], 4.0, k["seed"] + 61, 2)[0])
				deep = q_["back_m"][0] * (q_["back_m"][1] / q_["back_m"][0]) ** (rng.random() ** 1.3)
				if rng.random() < q_["share"] + q_["busy"] * (field - 0.5) and mid[2] > -2.5:
					on = (spots > x) & (spots < x + run)
					(d2, _), (d1, thin) = was		# (a leaf left between two stands out by a few times its thickness, or it fell with them)
					deep = min(deep, float(np.where(d2 > d1 + q_["stands"] * thin, d1 + q_["stands"] * thin, 9.0)[on].min(initial=9.0)))
					now[on] = deep
					tear = lambda way: unit(way * o - no * rng.uniform(0.3, 2.0) + q_["torn"] * rng.normal(0, 1) * lay)
					v, f = solid([(mid - no * deep, -unit(no + 0.07 * rng.normal(0, 1, 3))), (mid + no * 0.8, no), (lay * (s + thick), unit(lay + 0.006 * rng.normal(0, 1, 3))), (lay * s, -unit(lay + 0.006 * rng.normal(0, 1, 3))), (mid - o * run / 2, tear(-1)), (mid + o * run / 2, tear(1))], mid, run + 2)
					if len(f) > 3:
						raw.append({"at": v, "tri": f, "big": min(1.2, thick + 0.3), "g": no, "lay": lay, "fine": 0.05, "warp": 0.12, "creased": 0.25, "age": rng.random() < q_["old"]})
				x += run
			s, was = s + thick, [was[1], (now, thick)]
	return raw


def cracked(spots, ways, axes, k, rng):
	"""Joints that gape: thin wedges, deep as a forearm, along an upright joint or along a bed."""
	j, raw = k["joints"], []
	for p, g, ax in zip(spots, ways, axes):
		level = rng.random() < j["level"]
		no = ax[0] if level else ax[1 + int(np.abs(ax[1:] @ g).argmin())]
		no = unit(no - 0.9 * (no @ g) * g + rng.normal(0, 0.07, 3))
		t = unit(np.cross(no, g))
		L, d, w = rng.uniform(*j["long_m"]) ** 1.0, rng.uniform(*j["deep_m"]), rng.uniform(*j["gape_m"])
		tip = p - g * d
		slope = w / 2 / d
		cut = [(tip, unit(no - slope * g)), (tip, unit(-no - slope * g)), (p + t * L / 2, unit(t + 0.8 * d / L * g * -1)), (p - t * L / 2, unit(-t)), (p + g * 0.5, g)]
		v, f = solid(cut, p, L)
		if len(f) > 3:
			raw.append({"at": v, "tri": f, "big": 0.8, "g": no, "wave": float(level), "fine": 0.04, "warp": 1.0, "bend": 1.0, "creased": 0.0, "age": True})
	return raw


# ---------------------------------------------------------------- where

LOOKS = unit(np.array([(math.cos(a * 2.399963) * math.sqrt(1 - z * z), math.sin(a * 2.399963) * math.sqrt(1 - z * z), z) for a, z in enumerate(np.linspace(-0.97, 0.97, 40))]))


def sites(at, tri, seen, near, k, r, seed, area, tree, close=None):
	"""The spots of a round, which way each is open, and its size. close: a share a point, where this round may be struck in the middle of a face: along an arris it is struck at any height, the eye reads that from afar."""
	rng = np.random.default_rng(seed)
	n, big = faces_of(at, tri)
	mid = at[tri].mean(1)
	can = big * (seen[tri].min(1) > 0.08) * (mid[:, 2] > 0.1)
	if close is not None:
		inner = can * close[tri].min(1)
		area = area * (k["edges"] + (1 - k["edges"]) * inner.sum() / max(can.sum(), 1e-9))
	want = r["per_100m2"] * area / 100
	want = int(want) + int(rng.random() < want - int(want))		# (a small block has its share of what is rare)
	if not want or can.sum() <= 0:
		return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0), np.zeros(0, int)
	# (half of the spots looked at lie on the breaks themselves: they are a hundredth of the skin)
	e = np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]))
	key = e.min(1) * len(at) + e.max(1)
	order = np.argsort(key, kind="stable")
	two = np.flatnonzero(key[order][1:] == key[order][:-1])
	fa, fb = order[two] % len(tri), order[two + 1] % len(tri)
	out = (n[fa] * (mid[fb] - mid[fa])).sum(1) < 0
	long_ = np.linalg.norm(at[e[order[two], 0]] - at[e[order[two], 1]], axis=1) * out * ((n[fa] * n[fb]).sum(1) < 0.88) * (can[fa] > 0) * (can[fb] > 0)
	many = min(20 * want + 400, 24000)
	face = can if close is None or inner.sum() <= 0 else inner
	pick = rng.choice(len(tri), many, p=face / face.sum())
	if long_.sum() > 0 and k["edges"]:
		pick = np.r_[pick, fa[rng.choice(len(two), many, p=long_ / long_.sum())]]
	a, b = rng.random((2, len(pick)))
	flip = a + b > 1
	a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
	p = at[tri[pick, 0]] * (1 - a - b)[:, None] + at[tri[pick, 1]] * a[:, None] + at[tri[pick, 2]] * b[:, None]
	low, high = r["size_m"]
	u, m = rng.random(len(pick)), 1 - k["power"]
	size = (low + u * (high - low)) if abs(m) < 1e-3 else (low ** m + u * (high ** m - low ** m)) ** (1 / m)
	open_, way = np.zeros(len(pick)), np.zeros((len(pick), 3))
	for i in range(len(pick)):
		reach = 0.42 * size[i]
		s = Vector(p[i] + n[pick[i]] * max(0.002, 0.03 * reach))
		free = np.array([tree.ray_cast(s, w, reach)[0] is None for w in VLOOKS])
		open_[i], way[i] = free.mean(), LOOKS[free].sum(0)
	way = unit(way + 0.02 * n[pick])
	busy = step(k["busy"][0], k["busy"][1], k["foot"] * (1 - step(1.5, 5.0, p[:, 2])) + 0.5 + 0.8 * noise3(p * (1, 1, 0.8), k["busy"][2], k["seed"], 3))
	flat = np.arange(len(pick)) < many
	r = r if close is None or inner.sum() > 0 else {**r, "even": 0.0}
	for i in np.flatnonzero(~flat & (open_ > 0.54) & (size < k["free_m"] / 0.42)):		# (a step of three centimetres is no free side: a hole struck there is a pocket in an even face)
		s = Vector(p[i] + n[pick[i]] * 0.01)
		open_[i] = min(open_[i], np.mean([tree.ray_cast(s, w, k["free_m"])[0] is None for w in VLOOKS]))
	worth = np.where(flat, r["even"] * (open_ > 0.40), step(0.56, 0.70, open_)) * (k["calm"] + (1 - k["calm"]) * busy)
	spare = int((1 - k["edges"]) * want)
	if near is not None:		# (rock goes on breaking where it broke)
		worth = worth * (0.5 + 1.5 * near[tri[pick]].max(1))
	order = np.argsort(rng.exponential(size=len(pick)) / np.maximum(worth, 1e-9))
	kept = []
	for i in order:
		if worth[i] < 1e-6 or len(kept) >= want:
			break
		if behind(tree, p[i], -way[i], 1.3 * size[i] + 0.1) < 1.3 * size[i]:		# (not where the rock behind it is thin: a scar is no window, and leaves no blade)
			continue
		if flat[i]:
			if not spare:
				continue
			spare -= 1
		if kept and (np.linalg.norm(p[kept] - p[i], axis=1) < r["apart"] * 0.5 * (size[kept] + size[i])).any():
			continue
		kept.append(i)
	return p[kept], way[kept], size[kept], pick[kept]


def behind(tree, p, w, most):
	"""How much rock lies behind a spot, straight in, through every block that overlaps there."""
	spot, w, gone, deep = Vector(p), Vector(w), 0.004, 1
	for _ in range(14):
		hit = tree.ray_cast(spot + w * gone, w, most - gone)
		if hit[0] is None:
			return most
		gone += hit[3] + 1e-3
		deep += -1 if hit[1].dot(w) > 0 else 1
		if deep <= 0:
			return gone
	return most


VLOOKS = [Vector(w) for w in LOOKS]


def taken(at, tri, cutters, numbers, solver="MANIFOLD"):
	"""One closed block less the union of its cutters: points, triangles, and for each triangle which cutter made it (0: none, the block's own)."""
	scene = bpy.context.scene.collection
	def stand(name, v, f, number, where):
		m = R.mesh_of(name, v, f)
		m.attributes.new("cut", "INT", "FACE").data.foreach_set("value", np.broadcast_to(number, len(f)).astype(np.int32))
		o = bpy.data.objects.new(name, m)
		where.objects.link(o)
		return o
	group = bpy.data.collections.new("cutters")
	o = stand("block", at, tri, numbers[0], scene)
	gone = [o] + [stand("cutter", v, f, i, group) for (v, f), i in zip(cutters, numbers[1])]
	way = o.modifiers.new("less", "BOOLEAN")
	way.operation, way.solver, way.operand_type, way.collection = "DIFFERENCE", solver, "COLLECTION", group
	bpy.context.view_layer.update()
	got = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
	got.calc_loop_triangles()
	face = np.empty(len(got.loop_triangles), np.int32)
	got.loop_triangles.foreach_get("polygon_index", face)
	cut = np.zeros(len(got.polygons), np.int32)
	if len(cut):		# (a small stone taken whole leaves nothing, not even the word)
		got.attributes["cut"].data.foreach_get("value", cut)
	v, f = R.arrays(got)
	for q in gone:
		m = q.data
		bpy.data.objects.remove(q)
		bpy.data.meshes.remove(m)
	bpy.data.meshes.remove(got)
	bpy.data.collections.remove(group)
	return v, f, cut[face]


def parted(v, f, m):
	"""Where a skin touches itself along a line (an edge of four faces), each side given points of its own."""
	n = len(v)
	c = np.arange(f.size).reshape(-1, 3)
	a, b = f.ravel(), np.roll(f, -1, 1).ravel()
	ca, cb = c.ravel(), np.roll(c, -1, 1).ravel()
	key, back = a * n + b, b * n + a
	order = np.argsort(key, kind="stable")
	ks = key[order]
	lo, hi = np.searchsorted(ks, back), np.searchsorted(ks, back, side="right")
	own = np.searchsorted(ks, key, side="right") - np.searchsorted(ks, key)
	good = (hi - lo == 1) & (own == 1)
	other = order[lo[good]]
	one, two = np.concatenate((ca[good], cb[good])), np.concatenate((cb[other], ca[other]))
	got = R.shells_of(f.size, one, two)
	got = np.asarray(got[1] if isinstance(got, tuple) else got)
	kept, first, new = np.unique(got, return_index=True, return_inverse=True)
	was = a[first]
	return v[was], new.ravel().reshape(-1, 3), m[was]


def mended(v, f, m):
	"""A block whose skin has a fault (an edge of three faces, a rim left open): the faces at the fault taken out, the hole shut on its middle."""
	if not whole(f, len(v)):
		v, f, m = parted(v, f, m)
	for _ in range(6):
		if whole(f, len(v)):
			break
		a = np.stack((f, np.roll(f, -1, 1)), 2).reshape(-1, 2)
		one, back, many = np.unique(a[:, 0] * len(v) + a[:, 1], return_inverse=True, return_counts=True)
		twice = many[back.ravel()] > 1
		drop = twice.reshape(-1, 3).any(1)
		f = f[~drop]
		n = len(v)
		s = {"at": v, "tri": f, "uv": np.zeros((len(f), 3, 2), F), "matter": np.zeros(len(f)), "part": np.zeros(len(f)), "shell": np.zeros(len(f))}
		R.closed(s)
		v, f = s["at"], s["tri"]
		more = np.zeros((len(v) - n, m.shape[1]))
		for i in range(len(more)):
			on = f[(f == n + i).any(1)].ravel()
			on = on[on < n]
			more[i] = m[on].mean(0) if len(on) else 0
		m = np.concatenate((m, more))
		of = shells(v, f)
		if of.max():		# (a crumb parted from it is no block)
			f = f[of == np.bincount(of).argmax()]
			v, f, m = R.compact(v, f, m)
	return v, f, m


def volumes(at, tri, of, many):
	p = at[tri].astype(np.float64)
	return np.bincount(of, (np.cross(p[:, 0], p[:, 1]) * p[:, 2]).sum(1) / 6, many)


def worn(at, tri, cut, old, much, seed):
	"""The edges of the old scars worn round over about much (metres), unequally; every other edge left as it was cut."""
	e = np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]))
	key = e.min(1) * len(at) + e.max(1)
	order = np.argsort(key, kind="stable")
	two = np.flatnonzero(key[order][1:] == key[order][:-1])
	fa, fb = order[two] % len(tri), order[two + 1] % len(tri)
	n, _ = faces_of(at, tri)
	hit = ((n[fa] * n[fb]).sum(1) < math.cos(math.radians(22))) & (old[cut[fa]] | old[cut[fb]]) & (cut[fa] != cut[fb])
	line = np.unique(e[order[two[hit]]])
	if not len(line):
		return at
	if much > WIDE_M:
		return eased(at, tri, (0.4 * much, 1.6 * much), None, seed, line)
	on = np.zeros(len(at))
	on[line] = 1
	e = np.unique(np.sort(e, 1), axis=0)
	at = at.astype(np.float64)
	long_ = np.linalg.norm(at[e[:, 0]] - at[e[:, 1]], axis=1)
	for _ in range(2):
		on = np.maximum(on, 0.75 * np.maximum(np.bincount(e[:, 0], on[e[:, 1]], len(at)), np.bincount(e[:, 1], on[e[:, 0]], len(at))).clip(0, 1))
	some = np.flatnonzero((on[e] > 0).any(1))
	e, long_ = e[some], np.minimum(long_[some], 3 * much)
	total = np.maximum(np.bincount(e[:, 0], long_, len(at)) + np.bincount(e[:, 1], long_, len(at)), 1e-9)
	share = on * (0.35 + 0.65 * step(0.3, 0.7, 0.5 + 0.9 * noise3(at, 0.7, seed, 2)))
	for _ in range(3):
		mean = np.stack([np.bincount(e[:, 0], long_ * at[e[:, 1], a], len(at)) + np.bincount(e[:, 1], long_ * at[e[:, 0], a], len(at)) for a in range(3)], 1) / total[:, None]
		to = mean - at
		far = np.linalg.norm(to, axis=1)
		at = at + to * (0.55 * share * np.minimum(1, much * 0.6 / np.maximum(far, 1e-9)))[:, None]
	return at.astype(F)


def eased(at, tri, much, fresh, seed, line=None):
	"""THE EDGES OF A ROCK THAT WEARS GRAIN BY GRAIN, round over a hand to a forearm: much (metres, the least and the most), unequal along each, the least where it is fresh (fresh: 0 to 1 a point). Every outer edge of the block, or those of line (points). What is farther from an edge than its own radius is not moved: a face stays a face."""
	e = np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]))
	key = e.min(1) * len(at) + e.max(1)
	order = np.argsort(key, kind="stable")
	two = np.flatnonzero(key[order][1:] == key[order][:-1])
	at = at.astype(np.float64)
	if line is None:
		fa, fb = order[two] % len(tri), order[two + 1] % len(tri)
		n, _ = faces_of(at, tri)
		mid = at[tri].mean(1)
		hit = ((n[fa] * n[fb]).sum(1) < math.cos(math.radians(32))) & ((n[fa] * (mid[fb] - mid[fa])).sum(1) < 0)
		line = np.unique(e[order[two[hit]]])
	if not len(line):
		return at
	e = np.unique(np.sort(e, 1), axis=0)
	long_ = np.linalg.norm(at[e[:, 0]] - at[e[:, 1]], axis=1)
	lo, hi = much
	wide = lo + (hi - lo) * step(0.25, 0.8, 0.5 + 0.9 * noise3(at, 2.2, seed + 5, 2)) * (1.0 if fresh is None else 1 - np.clip(fresh, 0, 1))
	far = np.full(len(at), 9e9)
	far[line] = 0
	near = np.zeros(len(at), bool)
	near[line] = True
	size = float(np.median(long_[near[e].any(1)]))
	for _ in range(int(np.clip(hi / size, 1, 14)) + 1):
		np.minimum.at(far, e[:, 0], far[e[:, 1]] + long_)
		np.minimum.at(far, e[:, 1], far[e[:, 0]] + long_)
	some = np.flatnonzero((far[e] < hi).any(1))
	e, long_ = e[some], np.minimum(long_[some], 3 * hi)
	total = np.maximum(np.bincount(e[:, 0], long_, len(at)) + np.bincount(e[:, 1], long_, len(at)), 1e-9)
	share = 0.6 * (1 - step(0.15, 1.0, far / np.maximum(wide, 1e-6))) * np.clip(wide / hi, 0, 1)
	for _ in range(int(np.clip(2.5 * (0.5 * hi / size) ** 2, 2, 60))):
		mean = np.stack([np.bincount(e[:, 0], long_ * at[e[:, 1], a], len(at)) + np.bincount(e[:, 1], long_ * at[e[:, 0], a], len(at)) for a in range(3)], 1) / total[:, None]
		at = np.where((share > 0)[:, None], at + (mean - at) * share[:, None], at)
	return at


def told(q, frame, *which):
	"""What the points of a cut block had where they stand, or where the stone they were under had its skin."""
	v, f, m = frame
	tree = BVHTree.FromPolygons(v.tolist(), f.tolist())
	face = np.array([(tree.find_nearest(x)[2]) for x in q[0].tolist()], int)		# (a block shut in by its neighbours asks for no point at all)
	a, b, c = (v[f[face, j]] for j in range(3))
	n = np.cross(b - a, c - a)
	d = np.maximum((n * n).sum(1), 1e-18)
	x = q[0]
	w1 = np.clip((np.cross(x - a, c - a) * n).sum(1) / d, 0, 1)
	w2 = np.clip((np.cross(b - a, x - a) * n).sum(1) / d, 0, 1 - w1)
	w = np.stack((1 - w1 - w2, w1, w2), 1)
	if which:
		return (m[f[face]][:, :, which[0]] * w).sum(1)
	return (m[f[face]] * w[:, :, None]).sum(1)


def blank_of(p, seed):
	"""Where a face has no bed across it (rock_steps.limestone's own field), 0 to 1."""
	def look(at):
		at = np.asarray(at, float)[None]
		aside = np.abs(at[:, 0]) / (0.5 * p["wide_m"])
		return (step(0.46, 0.62, 0.5 + 0.9 * noise3(at * (1, 1, 0.75), 11.0, seed + 1, 2) + p.get("blank", 0.0)) * (1 - step(0.62, 0.86, aside)))[0]
	return look
