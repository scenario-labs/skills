"""A ROCK CUT INTO CELLS BY ITS OWN JOINTS, FROM WHICH THE FRONT ONES HAVE FALLEN: granite, columnar basalt. No rock is named here: a rock asks for it by its words (rocks/<rock>.json), a mass by its own. In Blender.
	blocked		"masses": {"built": "blocks"}: the maker of its masses. The wall is filled with cells; those before a target face go, if they could; what is left is the wall, each cell a block
	parted		"cells": "planes": three sets of joints, the longest first, each block then parted in its turn: a joint ENDS on a joint, and there is no grid
	columned	"cells": "columns": prisms of five to seven sides cut in drums, and over them ("above") thinner ones that bend and fan
	fell		which cells went: a side free to leave by, nothing resting on it, a roof left that the rock bears
	borne_up	of those, which are held: from the ground outward, by what is under them or between two that stand
	afloat		THE TEST of it, on the skins: whatever touches nothing under it and is not wedged is taken away; the count is said in the draft's log
	ended		the two ends of a wall between planes, on its own joints, so that the next wall laps
	bundled		the short pieces of thin columns joined to a neighbour: alone, the engine drops them
	flaked		plates gone from a great face: open on a joint, a broken rim, a floor on another plane of the same set
	split_up	"splits": the open cracks that run high, for every maker but the one of one bed, which has its own
	opened		"arris_by": "open": how far each spot of an edge stands out in the air, asked by rock_engine.looked
	shard		a stone of a heap made "from" such a mass: one of the very cells that went, broken again when it is too long
WORDS OF THE ROCK (masses; metres, degrees, shares), in the order of what they do to the picture:
	joints		three lines {"apart_m": [from, to], "low_m": [from, to] (how far apart low down; as at the head when unsaid), "runs": how early it is cut, so how far it runs on, "scatter_deg"}: the side of a block, its front, the joint that follows the ground; their directions are the rock's "planes_deg"
	stray		the share of the cuts that follow no set, aslant between two: the wedges and the slanting faces. None: boxes
	uneven		how unlike two cells are (0.5: from half to twice). Under 0.3 it is masonry
	through		how many joints of the third set cross the whole wall before anything else does. None: towers; over 3: courses
	bend_m		[how much, over how many metres] the joints of the third set wave, all together
	proud_m		[from, to]: how far one block stands behind the next at a joint: two in one plane flicker, and no joint is read
	relief_m	[how much, over how many metres] the face goes in and out, beyond what the mass says
	brow_m, brow_from_m		how far the head goes back, from how many metres under it
	column		{"wide_m" (half way up the bend, for the upper part), "even": 0 dealt at random, 1 all of one size, "drum_m": [from, to], "gape_m", "groove_m": [how deep, how high] a cross-joint opens, "cup_m", "slip_m", "wavy": share of its width, "lean_deg": [along, into the rock]}; "above": the same for the upper part, and "from": its foot as a share of the height, "waves_m", "bends_deg": [along, out], "over_m": how long they bend, "tiers_m": [wide, high, how deep]: they break in tiers, "wander_m": its foot
	crust		over the columns, what cooled last: {"high_m": [from, to], "in_m": how far behind the face, "joints", "uneven", "stray"}: blocks every way, by the words above
	hang		the share of the drums with nothing under them that stay, of those wedged between two that stand and held from over; every other one fell
	flakes		{"per_100m2", "wide_m", "thick_m": how deep the step}
	ends		between planes: {"apart_m": how high a tier of an end is, "out_m": how far past the wall's width it ends, "in_m": how far its front may stand back}. None: the ends are sawn
WORDS OF THE ROCK, OUTSIDE masses: "wears": {<a name>: the words of this file that change when the same rock is worn otherwise}; a mass takes one by "wear": <the name>
	young		the share of the lost cells that went lately: their sockets are sharp and pale
WORDS OF A MASS: "cols": [[how wide, how far in (below 0: out), how much of the head is gone, {"great": how much larger its cells are}], ...] from the left: between two of them a joint runs from head to foot; "lost": [[where along, how wide, from, to (heights), how deep]]: a tower or a bundle that went down; "stands": [[where along, how wide, how high, how far out]]: what is left before the wall at its foot."""
import math

import numpy as np

import stone_cuts as K
from stone_relief import F, hashed, noise3, tell

VOID, ROCK = -1, -2


# ---------------------------------------------------------------- cells between planes

def boxed(lo, hi):
	"""A cell: its faces [(normal, how far, its corners)]."""
	out = []
	for a in range(3):
		for s, far in ((-1, lo), (1, hi)):
			b, c = (a + 1) % 3, (a + 2) % 3
			q = np.zeros((4, 3))
			q[:, a] = far[a]
			q[:, b], q[:, c] = [lo[b], hi[b], hi[b], lo[b]], [lo[c], lo[c], hi[c], hi[c]]
			n = np.eye(3)[a] * s
			out.append((n, float(n @ q[0]), q))
	return {"f": out}


def cut_in_two(cell, n, d):
	"""What is under a plane and what is over it (None: nothing)."""
	halves, rim = ([], []), []
	for no, far, q in cell["f"]:
		s = q @ n - d
		if (np.abs(s) < 1e-7).all():
			continue
		for side, sign in ((0, 1), (1, -1)):
			t, keep = s * sign, []
			for i in range(len(q)):
				j = (i + 1) % len(q)
				if t[i] <= 1e-9:
					keep.append(q[i])
				if t[i] * t[j] < -1e-16 and min(abs(t[i]), abs(t[j])) > 1e-9:
					keep.append(q[i] + (q[j] - q[i]) * (t[i] / (t[i] - t[j])))
			if len(keep) > 2:
				keep = np.array(keep)
				halves[side].append((no, far, keep))
				if not side:
					rim += [x for x in keep if abs(x @ n - d) < 1e-6]
	if len(rim) < 3 or len(halves[0]) < 3 or len(halves[1]) < 3:
		return (cell, None) if max((q @ n - d).max() for _, _, q in cell["f"]) < 1e-3 or not halves[1] else (None, cell) if not halves[0] else (cell, None)
	rim = np.unique(np.round(np.array(rim), 6), axis=0)
	u = K.unit(np.cross(n, (0.31, 0.17, 0.93)))
	v, mid = np.cross(n, u), rim.mean(0)
	rim = rim[np.argsort(np.arctan2((rim - mid) @ v, (rim - mid) @ u))]
	more = {w: x for w, x in cell.items() if w not in ("f", "at", "m3")}
	return {**more, "f": halves[0] + [(n, d, rim)]}, {**more, "f": halves[1] + [(-n, -d, rim[::-1])]}


def corners(cell):
	return np.unique(np.round(np.concatenate([q for _, _, q in cell["f"]]), 4), axis=0)


def weighed(cell):
	"""Its middle and its volume."""
	mid = np.concatenate([q for _, _, q in cell["f"]]).mean(0)
	m3, at = 0.0, np.zeros(3)
	for _, _, q in cell["f"]:
		for i in range(1, len(q) - 1):
			v = abs(np.dot(q[0] - mid, np.cross(q[i] - mid, q[i + 1] - mid))) / 6
			m3, at = m3 + v, at + v * (q[0] + q[i] + q[i + 1] + mid) / 4
	cell["at"], cell["m3"] = at / max(m3, 1e-9), m3
	return cell


def parted(rng, k, ways, cells, face, H, most=1400):
	"""These cells parted by the three sets of joints until each is as large as its place asks. What is far behind the face, or far before it, is left whole."""
	done, todo, sets = [], list(cells), k["joints"]
	uneven = k["uneven"]
	while todo and len(done) + len(todo) < most:
		cell = todo.pop()
		v = np.concatenate([q for _, _, q in cell["f"]])
		in_ = v[:, 1] - face(v[:, 0], v[:, 2], cell.get("col"))
		far = max(in_.min() - 0.8, -in_.max() - 2.0, 0.0)
		low = np.clip(1 - v[:, 2].mean() / H, 0, 1)
		great = 1 + (cell.get("great", 1.0) - 1) * np.clip((H - v[:, 2].max() + 3) / 9, 0, 1)		# (near the head the ground's own joints crowd, over a great face as elsewhere)
		large = (1 + 0.9 * far) * great
		best = None
		for i, (n, j) in enumerate(zip(ways, sets)):
			a, b = np.array(j["apart_m"], float), np.array(j.get("low_m", j["apart_m"]), float)
			a = a + (b - a) * low ** 0.8
			want = a[0] * (a[1] / a[0]) ** rng.random() * large * (1.0 if i != 1 else (1 + 0.3 * (great - 1)) / great)
			long_ = np.ptp(v @ n)
			if long_ > want * 1.35 and (best is None or long_ / want * j.get("runs", 1.0) > best[0]):
				best = long_ / want * j.get("runs", 1.0), i, want, long_
		if best is None:
			done.append(cell)
			continue
		_, i, want, long_ = best
		n = ways[i]
		if rng.random() < k.get("stray", 0.0):		# (a joint of no set, aslant to two of them: a wedge)
			n = K.unit(n + rng.choice((-1, 1)) * rng.uniform(0.35, 0.8) * ways[(i + rng.choice((1, 2))) % 3])
		n = K.unit(n + math.tan(math.radians(sets[i].get("scatter_deg", 3.0))) * rng.normal(0, 0.6, 3))
		s, off = v @ n, 0.22 + 0.28 * (1 - uneven)
		one, two = cut_in_two(cell, n, s.min() + np.ptp(s) * rng.uniform(off, 1 - off))
		for half in (one, two):
			if half is not None:
				(todo if one is not None and two is not None else done).append(half)
	return [weighed(q) for q in done + todo]


def inside(p, planes):
	"""In which cell each point is (VOID: in none). planes: cells x faces x 4."""
	out = np.full(len(p), VOID)
	for a in range(0, len(p), 1200):
		q = p[a:a + 1200]
		on = ((q @ planes[:, :, :3].reshape(-1, 3).T - planes[:, :, 3].ravel()).reshape(len(q), *planes.shape[:2]) < 1e-6).all(2)
		out[a:a + 1200] = np.where(on.any(1), on.argmax(1), VOID)
	return out


def touching(cells, rng, lo, hi, solid=None):
	"""Each cell's contacts: [(which cell, or VOID, or ROCK, how much of its skin, the way out, which of its faces)]."""
	most = max(len(q["f"]) for q in cells)
	planes = np.zeros((len(cells), most, 4))
	planes[:, :, 3] = 1.0
	p, own, big, way, face = [], [], [], [], []
	for i, q in enumerate(cells):
		for j, (n, d, c) in enumerate(q["f"]):
			planes[i, j] = (*n, d)
			t = np.linalg.norm(np.cross(c[1:-1] - c[0], c[2:] - c[0]), axis=1) / 2
			area = t.sum()
			if area < 1e-3:
				continue
			many = int(np.clip(area * 2, 4, 24))
			w = rng.choice(len(t), many, p=t / area)
			a, b = rng.random((2, many, 1))
			a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
			p.append(c[0] + a * (c[w + 1] - c[0]) + b * (c[w + 2] - c[0]) + 0.03 * n)
			own.append(np.full(many, i)); big.append(np.full(many, area / many)); way.append(np.tile(n, (many, 1))); face.append(np.full(many, j))
	p, own, big, way, face = (np.concatenate(x) for x in (p, own, big, way, face))
	to = inside(p, planes)
	to[(to == VOID) & ((p[:, 0] < lo[0]) | (p[:, 0] > hi[0]) | (p[:, 1] > hi[1]) | (p[:, 2] < lo[2]))] = ROCK
	if solid is not None:
		to[(to == VOID) & solid(p)] = ROCK
	key, first, back = np.unique(np.c_[own, face, to], axis=0, return_index=True, return_inverse=True)
	sums, out = np.bincount(back.ravel(), big), [[] for _ in cells]
	for (i, j, t), f, s in zip(key, first, sums):
		out[i].append((int(t), float(s), way[f], int(j)))
	return out


# ---------------------------------------------------------------- what fell

def fell(cells, touch, gone_by, face, borne, tall, hang=1.0, rng=None):
	"""Which cells went. gone_by: those that stand before the target face. One goes when a side of it is free (not its back), when nothing that must go too still rests on it, and when the roof it leaves is one the rock bears; then what nothing holds any more. here: True where it still stands."""
	here = np.ones(len(cells), bool)
	want = np.array(gone_by, bool)
	order = [i for i in sorted(range(len(cells)), key=lambda i: (-cells[i]["at"][2], cells[i]["at"][1])) if want[i]]
	kept = {}
	for turn in range(200):
		moved = 0
		for i in order:
			if not here[i] or i in kept:
				continue
			q, open_, roof = cells[i], 0.0, False
			for j, s, n, _ in touch[i]:
				if (j == VOID or j >= 0 and not here[j]) and n[1] < 0.35:
					open_ += s * (n[2] > -0.8)
				elif j >= 0 and here[j] and n[2] > 0.5 and s > 0.1:
					if want[j] and j not in kept:
						open_ = -1e9		# (that one first)
					roof = True
			if open_ < 0.15:
				continue
			if roof:
				top = q["at"][2] + q["half"][2]
				over = q["at"][1] + q["half"][1] - float(face(q["at"][0], top + 1.0, q.get("col")))
				if over > borne(float(np.clip(tall - top, 0.5, 2.5 * q["half"][2] + 2.0))):
					kept[i] = "roof"
					continue
			here[i], moved = False, moved + 1
		if not moved:
			left = [i for i in order if here[i] and i not in kept]
			waits = [i for i in left if any(j >= 0 and here[j] and n[2] > 0.5 and want[j] and j not in kept for j, s, n, _ in touch[i])]
			if not waits:
				break
			break
	return here & borne_up(cells, touch, here, hang, rng)


def borne_up(cells, touch, here, hang=1.0, rng=None):
	"""Which of those that stand are held, FROM THE ROCK OUTWARD: under it one that is held, or it is wedged between two that are (by its flanks: two at its back let it go), or, for a block or a bent column, its back and a side of it are. (Asked the other way, which ones have lost their hold, two drums bore each other in the air: the upper hung nowhere and stood on the lower, which hung from it.)"""
	held, dealt = np.zeros(len(cells), bool), {}
	todo = [i for i in np.argsort([q["at"][2] for q in cells], kind="stable") if here[i]]
	for turn in range(200):
		left = []
		for i in todo:
			q, under, back, west, east, up = cells[i], 0.0, 0.0, 0.0, 0.0, 0.0
			flank = 0.75 if q.get("part") == "high" else 0.2		# (bent ones are locked in one another, whatever side they touch by)
			for j, s, n, _ in touch[i]:
				if j == ROCK or j >= 0 and held[j]:
					under, back, up = under + s * (n[2] < -0.4), back + s * (n[1] > 0.45), up + s * (n[2] > 0.5)
					west, east = west + s * (n[0] < -0.4 and n[1] < flank), east + s * (n[0] > 0.4 and n[1] < flank)
			part, side = q.get("part"), 0.25 * 4 * q["half"][1] * q["half"][2]
			ok = under > 0.12 * q_foot(q)
			if not ok and part is None:
				ok = back > 0.35 * q_back(q)
			elif not ok:
				ok = west > side and east > side and (part == "high" or up > 0 and dealt.setdefault(q["column"], 0.0 if rng is None else rng.random()) < hang)
				ok = ok or part == "high" and back > 0.15 * q_back(q) and max(west, east) > side
			if ok:
				held[i] = True
			else:
				left.append(i)
		if len(left) == len(todo):
			break
		todo = left
	return held


def afloat(bodies, bent=None, reach=0.06):
	"""THE TEST, on the skins themselves and not on what the maker believes: the numbers of the bodies that touch nothing under them and are not wedged between two, all of them held in their turn from the ground up (of blocks between planes, a back that is held is enough; of columns, a back and a side, and only over "bent", the height where they begin to bend); and how many square metres of the plain body behind the columns are seen from before the wall."""
	from mathutils import Vector
	from mathutils.bvhtree import BVHTree
	base = np.cumsum([0] + [len(b["at"]) for b in bodies])
	at, tri = np.concatenate([b["at"] for b in bodies]), np.concatenate([b["tri"] + n for b, n in zip(bodies, base)])
	own = np.repeat(np.arange(len(bodies)), [len(b["tri"]) for b in bodies])
	tree, rng, on = BVHTree.FromPolygons(at.tolist(), tri.tolist()), np.random.default_rng(5), []
	for i, b in enumerate(bodies):
		n, big = K.faces_of(b["at"], b["tri"])
		if b["at"][:, 2].min() < 0.3 or b.get("plain"):
			on.append(None)
			continue
		sums, flank = {}, 0.75 if bent is not None and b["at"][:, 2].min() > bent else 0.2
		size = np.maximum(np.ptp(b["at"], 0), 0.2)
		for ways, name in ((n[:, 2] < -0.35, "under"), ((n[:, 0] < -0.5) & (n[:, 1] < flank), "west"), ((n[:, 0] > 0.5) & (n[:, 1] < flank), "east"), (n[:, 1] > 0.5, "back")):
			some = np.flatnonzero(ways & (big > 1e-6))
			if not len(some):
				continue
			share = min(1.0, float(big[some].sum()) / (0.35 * size.prod() / size[{"under": 2, "back": 1}.get(name, 0)])) / 24		# (the rim of a cross-joint is no flank)
			for f in rng.choice(some, 24, p=big[some] / big[some].sum()):
				w = rng.dirichlet((1, 1, 1))
				for j in {int(own[q[2]]) for q in tree.find_nearest_range(Vector(w @ b["at"][b["tri"][f]]), reach)} - {i}:
					sums.setdefault(name, {}).setdefault(j, 0)
					sums[name][j] += share
		on.append(sums)
	held = np.array([q is None for q in on])
	while True:
		new = []
		for i in np.flatnonzero(~held):
			got = {w: sum(v for j, v in q.items() if held[j]) for w, q in on[i].items()}
			if got.get("under", 0) > 0.25 or got.get("west", 0) > 0.3 and got.get("east", 0) > 0.3 or got.get("back", 0) > 0.3 and (bent is None or bodies[i]["at"][:, 2].min() > bent and max(got.get("west", 0), got.get("east", 0)) > 0.25):
				new.append(i)
		if not new:
			break
		held[new] = True
	plain, seen = {i for i, b in enumerate(bodies) if b.get("plain")}, 0
	if plain:
		lo, hi = at.min(0), at.max(0)
		for x in np.arange(-0.48, 0.48, 0.006) * (hi[0] - lo[0]) + (hi[0] + lo[0]) / 2:
			for z in np.arange(0.2, hi[2], 0.2):
				hit = tree.ray_cast(Vector((x, lo[1] - 5, z)), Vector((0, 1, 0)))
				seen += hit[2] is not None and int(own[hit[2]]) in plain
	return np.flatnonzero(~held).tolist(), round(seen * 0.2 * 0.006 * float(at[:, 0].max() - at[:, 0].min()), 1) if plain else 0.0


def q_foot(q):
	return 4 * q["half"][0] * q["half"][1] * 0.8


def q_back(q):
	return 4 * q["half"][0] * q["half"][2] * 0.6


# ---------------------------------------------------------------- columns

def tiled(rng, w, lo, hi, even):
	"""The plane parted as a flow parts when it cools: random points, eased toward one size. [(middle, corners, the neighbour across each side or -1)]."""
	xs = np.arange(lo[0], hi[0] + w, w)
	p = np.array([(x + (0.5 * w if j % 2 else 0), y) for j, y in enumerate(np.arange(lo[1], hi[1] + w, 0.866 * w)) for x in xs])
	p = p + rng.normal(0, 0.42 * w * (1 - even), p.shape)
	p = np.clip(p, np.array(lo) + 0.05 * w, np.array(hi) - 0.05 * w)
	for turn in range(3):
		out, mids = [], []
		near = np.argsort(((p[:, None] - p[None]) ** 2).sum(2), 1)[:, 1:22]
		for i, c in enumerate(p):
			q, by = np.array([(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])], float), [-1, -1, -1, -1]
			for j in near[i]:
				n = p[j] - c
				s = q @ n - n @ (p[j] + c) / 2
				if (s <= 0).all():
					continue
				new, own = [], []
				for a in range(len(q)):
					b = (a + 1) % len(q)
					if s[a] <= 0:
						new.append(q[a]); own.append(by[a])
					if s[a] * s[b] < 0:
						new.append(q[a] + (q[b] - q[a]) * s[a] / (s[a] - s[b]))
						own.append(int(j) if s[a] <= 0 else by[a])
				if len(new) < 3:
					break
				q, by = np.array(new), own
			out.append((c, q, by))
			a2 = np.cross(np.c_[q, 0 * q[:, 0]], np.c_[np.roll(q, -1, 0), 0 * q[:, 0]])[:, 2]
			mids.append(((q + np.roll(q, -1, 0)) * a2[:, None]).sum(0) / (3 * a2.sum()))
		if turn < 2:
			p = p + (np.array(mids) - p) * (0.45 + 0.4 * even)
	return out


def loft(rings, caps):
	"""A closed skin through rings of the same number of points; caps: the middle of the first and of the last, each with one ring between."""
	m, n = len(rings[0]), len(rings)
	at, tri = np.concatenate(rings), []
	a = np.arange(m)
	b = (a + 1) % m
	for i in range(n - 1):
		o, u = i * m, (i + 1) * m
		tri += [np.stack((o + a, o + b, u + b), 1), np.stack((o + a, u + b, u + a), 1)]
	for end, (ring, mid) in zip((0, n - 1), caps):
		base, o = len(at), end * m
		at = np.concatenate((at, ring, mid[None]))
		new = [np.stack((o + a, o + b, base + b), 1), np.stack((o + a, base + b, base + a), 1), np.stack((base + a, base + b, np.full(m, base + m)), 1)]
		tri += new if end else [q[:, ::-1] for q in new]
	tri = np.concatenate(tri)
	q = at - at.mean(0)
	return at, tri if np.einsum("ij,ij->i", q[tri[:, 0]], np.cross(q[tri[:, 1]], q[tri[:, 2]])).sum() > 0 else tri[:, ::-1]


class Flow:
	"""Where a point of the cooling plane is, so far along its column. The lower part leans; the upper one bends and fans."""
	def __init__(self, p, k, H):
		self.k, self.H, self.s0 = k["column"], H, p["seed"]
		self.up = {**self.k["above"], **p.get("above", {})} if self.k.get("above") else None
		self.lean = np.tan(np.radians(self.k.get("lean_deg", (0, 0))))
		if self.up:
			a = np.linspace(-80, 80, 1601)
			w = self.up["waves_m"]
			t = noise3(np.c_[a, a * 0, a * 0], w, self.s0 + 301, 1)
			t = np.clip(t / max(np.abs(t).max() * 0.8, 1e-6), -1, 1) * math.radians(self.up["bends_deg"][0])
			far = max(self.up["over_m"], (1 - self.up["from"]) * H - 0.5 * self.up["over_m"])
			d = np.clip(np.gradient(t, a), -0.75 / far, 1.6 / far)		# (no two may cross where they come together, at the head either; where they part they may part faster)
			on = np.abs(a) < 0.55 * p["wide_m"]
			t = np.cumsum(d) * (a[1] - a[0])
			t = t - (t[on].max() + t[on].min()) / 2
			self.a, self.t = a, np.clip(t * min(1.0, math.radians(self.up["bends_deg"][0]) / max(np.abs(t[on]).max(), 1e-6)), -1.2, 1.2)
			d = np.clip(1 + np.gradient(self.t, a) * np.cos(self.t) * 0.45 * far, 0.5, 2.2)		# (how much wider they are half way up than at their foot: dealt so much closer there, for one width where they are seen)
			self.u = np.cumsum(d) * (a[1] - a[0])
			self.u -= np.interp(0.0, a, self.u)
			o = noise3(np.c_[a, a * 0 + 7, a * 0], 0.8 * w, self.s0 + 302, 1)
			self.o = np.clip(o / max(np.abs(o).max() * 0.8, 1e-6), -0.35, 1) * math.radians(self.up["bends_deg"][1])

	def foot(self, q):
		"""How high the upper part begins over this point."""
		if not self.up:
			return np.full(len(q), 1e3)
		return self.up["from"] * self.H + 2 * self.up["wander_m"] * noise3(np.c_[q, 0 * q[:, 0]], 9.0, self.s0 + 303, 2)

	def low(self, q, s):
		z = np.c_[q * 0.25, s]
		wob = self.k.get("wander_m", 0.12)
		return np.c_[q[:, 0] + self.lean[0] * s + 2 * wob * noise3(z, 8.0, self.s0 + 305, 2), q[:, 1] + self.lean[1] * s + 2 * wob * noise3(z, 8.0, self.s0 + 306, 2), s]

	def high(self, q, s):
		z0, L = self.foot(q), self.up["over_m"]
		at = self.low(q, z0)
		g = np.clip(s / L, 0, None)
		g = np.where(g < 1, g * g / 2, g - 0.5) * L
		t, o = np.interp(q[:, 0], self.a, self.t), np.interp(q[:, 0], self.a, self.o)
		return at + np.c_[np.sin(t) * g, np.sin(o) * g, s - (1 - np.cos(t)) * g]


def columned(p, c, k, rng, face, H, W, foot, roof):
	"""The drums of all the columns, as cells, and what they touch. Only those near the face are made: what stood far before it is air, what stands far behind it is rock. roof(x, y): how high the columns go."""
	flow, cells, touch = Flow(p, k, H), [], []
	front, deep = p.get("front_m", -3.5), k.get("deep_rows_m", 5.0)
	parts = [("low", k["column"])] + ([("high", {**k["column"], **k["column"]["above"], **p.get("above", {})})] if flow.up else [])
	rows = {}
	lean = max(0.0, flow.lean[1]) * H + H * math.tan(math.radians(k.get("lean_deg", 0.0)))
	for name, w in parts:
		lo, hi = (-W / 2 - 0.5, front), (W / 2 + 0.5, deep + (lean if name == "high" else 0.6 * lean))
		if name == "high":		# (they bend in from beside)
			lo, hi = (lo[0] - 4, lo[1] - 3.0), (hi[0] + 4, hi[1])
		if name == "high":
			hi = hi[0], hi[1] + 1.2
			tiles, back = tiled(rng, w["wide_m"], (np.interp(lo[0], flow.a, flow.u), lo[1]), (np.interp(hi[0], flow.a, flow.u), hi[1]), w["even"]), lambda q: np.stack((np.interp(q[..., 0], flow.u, flow.a), q[..., 1]), -1)
			tiles = [(back(np.array(mid)), back(poly), by) for mid, poly, by in tiles]
		else:
			tiles = tiled(rng, w["wide_m"], lo, hi, w["even"])
		made = []
		fly, first = flow.low if name == "low" else flow.high, flow.foot(np.array([q[0] for q in tiles]))
		for t in range(len(tiles)):
			z0 = float(first[t])
			a, b = (-foot, min(z0, H)) if name == "low" else (-0.3, 1.5 * (H - z0) + 3.0)
			s, x = [a], a + rng.uniform(0.2, 1.0) * w["drum_m"][1]
			while x < b - 0.5 * w["drum_m"][0]:
				s.append(x)
				x += w["drum_m"][0] * (w["drum_m"][1] / w["drum_m"][0]) ** (rng.random() ** 0.8)
			made.append((s + [b], []))
		many = np.array([len(s) - 1 for s, _ in made])
		mids = fly(np.repeat(np.array([q[0] for q in tiles]), many, 0), np.concatenate([(np.array(s[1:]) + s[:-1]) / 2 for s, _ in made]))
		x, y, z = mids.T
		x = np.repeat(np.array([q[0][0] for q in tiles]), many) if name == "low" else x		# (a column goes or stays by where its foot is: by where each drum is, those that lean over the edge of a bundle lost their feet, all rows of them)
		air = (y < face(x, z, whole=True) - k.get("before_m", 1.6)) | (z > H + 1.0)
		rock = (y > np.maximum(face(x, z), face(x, z, bare=True)) + w["rows_m"]) | (np.abs(x) > W / 2 + 0.5) | (z > roof(x, y) + 1.4)
		n = 0
		for t, ((mid, poly, by), (s, drums)) in enumerate(zip(tiles, made)):
			area = 0.5 * abs(np.cross(np.c_[poly, 0 * poly[:, 0]], np.c_[np.roll(poly, -1, 0), 0 * poly[:, 0]])[:, 2].sum())
			for s0, s1 in zip(s, s[1:]):
				if air[n] or rock[n]:
					drums.append(VOID if air[n] else ROCK)
				else:
					drums.append(len(cells))
					cells.append({"at": mids[n], "m3": area * (s1 - s0), "half": np.array((*(np.ptp(poly, 0) / 2), (s1 - s0) / 2)), "column": (name, t), "s": (s0, s1), "poly": poly, "mid": mid, "part": name})
					touch.append([])
				n += 1
		for t, ((mid, poly, by), (s, drums)) in enumerate(zip(tiles, made)):
			for n, i in enumerate(drums):
				if i < 0:
					continue
				s0, s1 = s[n], s[n + 1]
				area = cells[i]["m3"] / (s1 - s0)
				if n:
					touch[i].append((drums[n - 1], area, np.array((0, 0, -1.0)), 0))
				elif name == "low":
					touch[i].append((ROCK, area, np.array((0, 0, -1.0)), 0))
				if n + 1 < len(drums):
					touch[i].append((drums[n + 1], area, np.array((0, 0, 1.0)), 0))
				elif n + 1 == len(drums) and (name == "high" or not flow.up):
					touch[i].append((VOID, area, np.array((0, 0, 1.0)), 0))
				for e, j in enumerate(by):
					u = poly[(e + 1) % len(poly)] - poly[e]
					no, long_ = np.array((u[1], -u[0], 0.0)) / max(np.linalg.norm(u), 1e-9), np.linalg.norm(u)
					no = no if no[:2] @ (poly[e] - mid) > 0 else -no
					if j < 0:
						touch[i].append((VOID if no[1] < -0.5 else ROCK, long_ * (s1 - s0), no, 0))
						continue
					for m, i2 in enumerate(made[j][1]):
						lap = min(s1, made[j][0][m + 1]) - max(s0, made[j][0][m])
						if lap > 0.02:
							touch[i].append((i2, long_ * lap, no, 0))
		rows[name] = tiles, made
	if flow.up:		# (the upper part stands on the lower: whose middle is over whom)
		(low, lm), (high, hm) = rows["low"], rows["high"]
		mids = np.array([q[0] for q in low])
		for t, (mid, poly, _) in enumerate(high):
			i, j = hm[t][1][0], lm[int(((mids - mid) ** 2).sum(1).argmin())][1][-1]
			area = 0.8 * w["wide_m"] ** 2
			if i >= 0:
				touch[i].append((j, area, np.array((0, 0, -1.0)), 0))
			if j >= 0:
				touch[j].append((i, area, np.array((0, 0, 1.0)), 0))
	return cells, touch, flow


def stacked(cells, run, flow, w, rng, seed):
	"""One length of a column, its drums end to end, as one body: a groove at each cross-joint, no two drums quite in line, each face a little hollow or full, its ends cupped. Points, triangles, its axes."""
	q = cells[run[0]]
	mid, poly = q["mid"], q["poly"]
	keep = np.linalg.norm(poly - np.roll(poly, 1, 0), axis=1) > 0.16 * w["wide_m"]
	poly = poly[keep] if keep.sum() > 4 else poly
	m = len(poly)
	mids = w["wide_m"] > 0.6		# (corners, and the middle of each side of a wide one)
	line = np.stack((poly, (poly + np.roll(poly, -1, 0)) / 2), 1).reshape(-1, 2) if mids else poly
	fly = flow.low if q["part"] == "low" else flow.high
	r = np.linalg.norm(line - mid, axis=1)
	small = 1 - 0.5 * w["gape_m"] / np.maximum(r.min(), 0.05)
	rings = []
	deep, high = w["groove_m"]
	side = np.tile((0.0, 1.0), m)[:, None] if mids else np.zeros((m, 1))
	def ring(s, scale, slip, bow, tip, cup=0.0):
		x = mid + (line - mid) * scale * (1 + bow * side) + slip
		return x, s + (line - mid) @ tip + cup * (r / r.max()) ** 2
	tips = [rng.normal(0, 0.05, 2) for _ in range(len(run) + 1)]
	cups = [rng.choice((-1, 1), p=(0.35, 0.65)) * rng.uniform(*w["cup_m"]) for _ in range(len(run) + 1)]
	ends = []
	for n, i in enumerate(run):
		s0, s1 = cells[i]["s"]
		own = np.random.default_rng([seed, i])
		slip, full, bow = own.normal(0, w["slip_m"], 2), small * (1 + own.uniform(-1, 0.3) * w["wavy"]), own.normal(-0.01, 0.02)
		h = min(high, 0.3 * (s1 - s0))
		at_groove = 1 - own.uniform(0.6, 1.4) * deep / r.mean()
		if not n:
			ends.append((mid + slip, s0, full * at_groove, tips[0], cups[0]))
			rings.append(ring(s0, full * at_groove, slip, bow, tips[0], cups[0]))
		rings.append(ring(s0 + h, full, slip, bow, tips[n], cups[n]))
		inner = max(1, int((s1 - s0 - 2 * h) / 0.7))
		for x in range(1, inner):
			f = x / inner
			rings.append(ring(s0 + h + (s1 - s0 - 2 * h) * f, full * (1 + own.uniform(-1, 1) * 0.6 * w["wavy"]), slip, bow, tips[n] * (1 - f) + tips[n + 1] * f))
		rings.append(ring(s1 - h, full, slip, bow, tips[n + 1], cups[n + 1]))
		last = n == len(run) - 1
		rings.append(ring(s1, full * at_groove, slip, bow, tips[n + 1], cups[n + 1]))
		if last:
			ends.append((mid + slip, s1, full * at_groove, tips[n + 1], cups[n + 1]))
	caps = []
	for o, s, scale, tip, cup in ends:
		x = o + (line - mid) * scale * 0.55
		caps += [(x, s + (line - mid) @ tip * 0.55 + cup * 0.3 * (r / r.max()) ** 2), (o[None], np.array([s]))]
	some = rings + caps		# (carried along the column all at once: ring by ring, the noise of 80,000 of them was half the maker's time)
	went = np.split(fly(np.concatenate([x for x, _ in some]), np.concatenate([z for _, z in some])), np.cumsum([len(x) for x, _ in some])[:-1])
	at, tri = loft(went[:len(rings)], [(went[-4], went[-3][0]), (went[-2], went[-1][0])])
	a, b = fly(mid[None], np.array([cells[run[0]]["s"][0]]))[0], fly(mid[None], np.array([cells[run[-1]]["s"][1]]))[0]
	axis = K.unit(b - a)
	one = K.unit(np.cross(axis, (0.0, 1.0, 0.0)) + 1e-6)
	return at, tri, np.stack((axis, np.cross(axis, one), one))


def united(some):
	"""Closed skins that go into one another, as one skin with nothing buried in it. Points, triangles."""
	import bpy
	import stone_mesh as R
	made = []
	for v, f in some:
		o = bpy.data.objects.new("column", R.mesh_of("column", v, f))
		bpy.context.scene.collection.objects.link(o)
		made.append(o)
	group = bpy.data.collections.new("others")
	for o in made[1:]:
		group.objects.link(o)
	way = made[0].modifiers.new("with", "BOOLEAN")
	way.operation, way.solver, way.operand_type, way.collection = "UNION", "MANIFOLD", "COLLECTION", group
	bpy.context.view_layer.update()
	got = bpy.data.meshes.new_from_object(made[0].evaluated_get(bpy.context.evaluated_depsgraph_get()))
	at, tri = R.arrays(got)
	for m in [got] + [o.data for o in made]:
		bpy.data.meshes.remove(m)
	bpy.data.collections.remove(group)
	return at.astype(np.float64), tri


def bundled(out, wide=1.5, least=5.5, near=0.17):
	"""THIN COLUMNS SIDE BY SIDE MADE ONE BODY. The engine drops a body with less than 4 m2 of skin (rock_steps.looked_at), and every piece of a thin column under three metres is one: 160 of 880 went, and left the head full of holes with loose blocks over them. And a third of the bodies is a third of the time. They are united (left whole side by side in one body, each buried a little in the next, 1.3 % of the skin was told as turned inside out); a piece that touches no other shares one corner with the nearest."""
	skin = [float(K.faces_of(b["at"], b["tri"])[1].sum()) for b in out]
	lo, hi = np.array([b["at"].min(0) for b in out]) - near / 2, np.array([b["at"].max(0) for b in out]) + near / 2
	top = np.arange(len(out))
	def root(i):
		while top[i] != i:
			i = top[i]
		return i
	def nearest(p, q):
		d = np.linalg.norm(p[:, None] - q[None], axis=2)
		a, b = divmod(int(d.argmin()), d.shape[1])
		return float(d[a, b]), a, b
	spot = [tuple(np.floor((q + p) / 2 / (wide, wide, 2.5 * wide)).astype(int).tolist()) if b.get("thin") else None for b, q, p in zip(out, lo, hi)]
	pairs = []
	for i, b in enumerate(out):
		if b.get("plain") or not b.get("thin") and skin[i] > least:
			continue
		for j in np.flatnonzero((lo < hi[i]).all(1) & (hi > lo[i]).all(1)):
			apart = spot[i] is None or spot[i] != spot[j]
			if j == i or out[j].get("plain") or j < i and out[j].get("thin") or apart and min(skin[i], skin[j]) > least:
				continue
			d = nearest(b["at"], out[j]["at"])[0]
			if d < near:
				pairs.append((apart, d, i, int(j)))
	area, groups, new, apart_ = dict(enumerate(skin)), {}, [], 0
	for apart, _, i, j in sorted(pairs):
		i, j = root(i), root(j)
		if i != j and not (apart and min(area[i], area[j]) > least):
			top[j], area[i] = i, area[i] + area[j]
	for i in range(len(out)):
		groups.setdefault(root(i), []).append(i)
	for i, those in groups.items():
		if len(those) == 1:
			new += [out[i]] if out[i].get("plain") or area[i] > 4.2 else []
			continue
		at, tri = united([(out[j]["at"], out[j]["tri"]) for j in those])
		if not K.whole(tri, len(at)):		# (two faces in one plane: the cut left an edge of three. They stay side by side)
			n = np.cumsum([0] + [len(out[j]["at"]) for j in those])
			at, tri, apart_ = np.concatenate([out[j]["at"] for j in those]).astype(np.float64), np.concatenate([out[j]["tri"] + m for j, m in zip(those, n)]), apart_ + 1
		was, fresh = np.concatenate([out[j]["at"] for j in those]), np.concatenate([out[j]["fresh"] for j in those])
		if fresh.any():
			fresh = np.concatenate([fresh[np.linalg.norm(q[:, None] - was[None], axis=2).argmin(1)] for q in np.array_split(at, len(at) // 400 + 1)])
		else:
			fresh = np.zeros(len(at), F)
		while True:		# (what touched by less than a skin's thickness is still by itself)
			of = K.shells(at, tri)
			if not of.max():
				break
			own = np.full(len(at), -1)
			own[tri] = of[:, None]
			big = np.bincount(of, K.faces_of(at, tri)[1])
			small = int(big.argmin())
			mine, rest = np.flatnonzero(own == small), np.flatnonzero((own != small) & (own >= 0))
			d, a, b = nearest(at[mine], at[rest])
			if d > near:
				tri = tri[of != small] if big[small] < 4.2 else tri
				if big[small] >= 4.2:
					break
				continue
			a, b = mine[a], rest[b]
			at[b] = (at[a] + at[b]) / 2
			tri = np.where(tri == a, b, tri)
		ids, tri = np.unique(tri, return_inverse=True)
		new.append({**out[i], "at": at[ids], "tri": tri.reshape(-1, 3), "fresh": fresh[ids]})
	tell("bundles:", {"of": len(groups), "not united": apart_, "not whole": sum(not K.whole(b["tri"], len(b["at"])) for b in new)})
	return new


# ---------------------------------------------------------------- what a great face carries

def flaked(own, k, n, poly, seed):
	"""SHEETS THAT CAME OFF A GREAT FACE, along it: closed cutters. Each begins at an edge of the face, a joint, and stops inside in a step that runs in chords; a second lies deeper in one of some."""
	u = K.unit(np.cross((0.0, 0.0, 1.0), n))
	v, mid = np.cross(n, u), poly.mean(0)
	q = np.c_[(poly - mid) @ u, (poly - mid) @ v]
	area = 0.5 * abs(np.cross(np.c_[q, 0 * q[:, 0]], np.c_[np.roll(q, -1, 0), 0 * q[:, 0]])[:, 2].sum())
	out, m0 = [], len(q)
	turn = 1 if (np.cross(np.c_[q, 0 * q[:, 0]], np.c_[np.roll(q, -1, 0), 0 * q[:, 0]])[:, 2]).sum() > 0 else -1
	q = q[::turn]
	ways = np.array([w / max(np.linalg.norm(w), 1e-9) for w in np.roll(q, -1, 0) - q])
	long_ = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1)
	put = lambda x, d: mid + x[:, :1] * u + x[:, 1:] * v + np.reshape(d, (-1, 1)) * n
	for _ in range(own.poisson(k["per_100m2"] * area / 100)):
		e = own.choice(m0, p=long_ / long_.sum())
		wide = min(k["wide_m"][0] * (k["wide_m"][1] / k["wide_m"][0]) ** own.random(), 0.8 * long_[e])
		thick = min(k["thick_m"][0] * (k["thick_m"][1] / k["thick_m"][0]) ** own.random(), 0.22 * wide)
		if wide < k["wide_m"][0] or thick < k["thick_m"][0]:
			continue
		along, inward = ways[e], np.array((-ways[e][1], ways[e][0]))
		corner = own.random() < 0.6		# (it left by a corner, open on two joints, or by the middle of one)
		start = -0.5 if corner else own.uniform(0.1, 0.9) * (long_[e] - wide)
		sides = [inward if abs(w @ inward) < 0.6 else w * np.sign(w @ inward) for w in (ways[e - 1], ways[(e + 1) % m0])]		# (its own sides run as the joints beside it do)
		a, b = q[e] + along * start - 0.5 * inward, q[e] + along * (start + wide + 0.5 * corner) - 0.5 * inward
		tall = wide * own.uniform(0.6, 1.5)
		turns = [a, b, b + sides[1] * (tall * own.uniform(0.75, 1.1) + 0.5), a + sides[0] * (tall * own.uniform(0.75, 1.1) + 0.5)]
		line = []
		for i, (x, y) in enumerate(zip(turns, turns[1:] + turns[:1])):		# (chords, and a step now and then: an edge that breaks, never one that is drawn)
			far, s_, off = np.linalg.norm(y - x), 0.0, 0.0
			no = np.array((-(y - x)[1], (y - x)[0])) / far
			while s_ < far - 0.2:
				line.append(x + (y - x) * s_ / far + no * off * (i > 0))
				s_ += own.uniform(0.25, 0.9) * min(1.0, 0.35 * wide)
				off = 0.7 * off + own.normal(0, 0.05 * min(wide, 3.0)) if own.random() < 0.6 else off
				if own.random() < 0.3 and s_ < far - 0.3:
					line.append(line[-1] * 0 + x + (y - x) * (s_ - 0.06) / far + no * off * (i > 0))
					off = -0.5 * off + own.choice((-1, 1)) * own.uniform(0.04, 0.1) * min(wide, 3.0)
		line = np.array(line)
		centre = line.mean(0)
		angle = np.unwrap(np.arctan2(*(line - centre).T[::-1]))
		ahead = np.maximum.accumulate(np.r_[-9e9, angle[:-1]])
		line = line[(angle > ahead + 1e-3) & (angle < angle[0] + 2 * math.pi - 1e-3)]		# (it is seen whole from its middle: no fold)
		if len(line) < 5:
			continue
		reach, m = np.linalg.norm(line - centre, axis=1), len(line)
		slope = own.normal(0, 0.12, 2) * thick / (0.5 * wide)		# (its floor is another plane of the same set, not quite the first)
		floor = lambda x: -np.maximum(thick * 0.6, thick + 0.02 - (x - centre) @ slope)
		first, then = own.uniform(0.05, 0.5, m) * thick, own.uniform(0.15, 0.9, m) * thick
		drawn = lambda by: centre + (line - centre) * (1 - np.minimum(by / reach, 0.6))[:, None]
		half, foot = drawn(first), drawn(first + then)
		rings = [put(centre + (line - centre) * (1 + 0.15 / reach[:, None]), np.full(m, 0.5)), put(line, np.full(m, 0.04)), put(half, floor(half) * own.uniform(0.3, 0.75, m)), put(foot, floor(foot))]
		inner = centre + (foot - centre) * 0.5
		at, tri = loft(rings, [(put(centre + (line - centre) * 0.5, np.full(m, 0.5)), put(centre[None], 0.5)[0]), (put(inner, floor(inner)), put(centre[None], floor(centre[None]))[0])])
		out.append({"at": at, "tri": tri, "big": 0.8, "g": n, "warp": 0.12, "creased": 0.3, "fine": 0.07, "age": own.random() < 0.5, "kind": "flake"})
	return out


def split_up(blocks, k, p, W):
	"""OPEN CRACKS THAT RUN HIGH: "splits": {"share": how many for five metres of wall, "gape_m", "deep_m", "chip_m", "chips_m" (stone_shells.tight_joint), "high": [from, to] of the wall's height, "wide_m": the narrowest block it takes, 3.4}. One line through every block it meets, the same wander in each. A mass may say where: "splits_at": [[where along, from, to]]."""
	import stone_shells
	H, some = p["high_m"], []
	own = np.random.default_rng([p["seed"], 13])
	for x, z0, z1 in p.get("splits_at", []):
		some.append((x, z0, z1))
	for _ in range(own.poisson(k["share"] * W / 5.0)):
		tall = own.uniform(*k.get("high", (0.3, 0.9))) * H
		z0 = own.uniform(-0.1 * H, H - tall)
		some.append((own.uniform(-0.45, 0.45) * W, z0, z0 + tall))
	for n, (x, z0, z1) in enumerate(some):
		for b in blocks:
			lo, hi = b["at"].min(0), b["at"].max(0)
			if len(b["tri"]) < 12 or hi[0] - lo[0] < k.get("wide_m", 3.4) or not lo[0] + 0.7 < x < hi[0] - 0.7 or lo[2] > z1 - 0.3 or hi[2] < z0 + 0.3:
				continue
			got = stone_shells.tight_joint(np.random.default_rng([p["seed"], n, 14]), k, x, z0, z1, b["at"], b["tri"], p["seed"] + n)
			if got:
				b.setdefault("cutters", []).append({"at": got[0], "tri": got[1], "big": 0.5, "g": np.array((0.0, -1.0, 0.0)), "warp": 0.0, "creased": 0.0, "fine": 0.06, "age": True, "kind": "joint"})
	return blocks


# ---------------------------------------------------------------- the maker

def ended(rng, k, ways, some, cols, W, tilt):
	"""THE TWO ENDS OF A WALL, on its own joints: cut at the ground's joints in tiers ("apart_m"), each tier ends on a side joint of its own, so far past the wall's width ("out_m"), and its front stands back by up to "in_m". So the next wall laps, block over block. What is the wall's, and what is past it (it still bears, it is never laid)."""
	for end, last in ((-1, 0), (1, len(cols) - 1)):
		tiers = []
		for q in some:
			if q["col"] != last:
				tiers.append(q)
				continue
			v, parts, z = corners(q), [q], corners(q)[:, 2].min() + rng.uniform(0.4, 1.0) * k["apart_m"][1]
			while z < v[:, 2].max() - 1.5:
				n = tilt(ways[2], 3.0)
				parts = [h for x in parts for h in cut_in_two(x, n, float(n @ (end * W / 2, 0, z))) if h is not None]
				z += rng.uniform(*k["apart_m"])
			tiers += [{**x, "in": rng.uniform(0, k["in_m"]), "end": end} for x in parts]
		some = tiers
	own, beyond = [], []
	for q in some:
		if "end" not in q:
			own.append(q)
			continue
		n = tilt(ways[0], 3.0)
		n = n * np.sign(n[0]) * q["end"]
		one, two = cut_in_two(q, n, float(n @ (q["end"] * (W / 2 + rng.uniform(*k["out_m"])), cols[q["col"]][1], corners(q)[:, 2].mean())))
		own += [one] if one is not None else []
		beyond += [{**weighed(two), "beyond": True}] if two is not None else []
	return own, beyond


def laid(p, k, cells, touch, here, young, turned, put):
	"""The cells between planes that still stand, each made a block: drawn a little behind its neighbours at a joint where it is seen, let a little into them where it is not."""
	import rock_steps as S
	rng, ranks = np.random.default_rng([p["seed"], len(cells), 22]), {}
	for i in np.flatnonzero(here):
		had = {ranks[j] for j, _, _, _ in touch[i] if j in ranks}
		ranks[i] = next(r for r in (*rng.permutation(5), 5, 6, 7, 8, 9, 10, 11) if r not in had)
	a, b = k["proud_m"]
	for i in np.flatnonzero(here):
		q, planes, new, flakes = cells[i], [], [], []
		if q.get("beyond"):
			continue
		own = np.random.default_rng([p["seed"], int(i), 21])
		back = a + (b - a) * (ranks[i] / 4) ** 1.5
		for j, (n, d, poly) in enumerate(q["f"]):
			airs = sum(s for t, s, _, f_ in touch[i] if f_ == j and (t == VOID or t >= 0 and not here[t]))
			lately = sum(s for t, s, _, f_ in touch[i] if f_ == j and t in young)
			area = np.linalg.norm(np.cross(poly[1:-1] - poly[0], poly[2:] - poly[0]), axis=1).sum() / 2
			off = back if airs > (0.05 if n[1] < -0.45 else 0.6) * area else 0.0		# (its side stays shut on the next: drawn back too, every joint was a black slot)
			off = off or -k.get("lap_m", 0.08) * (airs < 0.5 * area)		# (let into the next one: two skins that only touch, once the weather has moved them, leave a sieve of small holes)
			planes.append((n * (d - off), n))
			if lately > 0.3 * area:
				new.append((n, d - off))
			elif airs > 9.0 and airs > 0.6 * area and abs(n[2]) < 0.5 and n[1] < -0.3 and k.get("flakes"):
				flakes += flaked(own, k["flakes"], n, poly - n * off, p["seed"])
		got = S.hewn(planes, [], k["cell_m"], 6.0)
		if got is None or len(got[1]) < 4:
			continue
		v, f, _ = got
		fresh = np.zeros(len(v))
		for n, d in new:
			fresh = np.maximum(fresh, 0.75 * (np.abs(v @ n - d) < 0.02))
		for x in flakes:
			x["at"] = turned(x["at"])
		put(turned(v), f, fresh, {"cutters": flakes} if flakes else {})



def blocked(p, c):
	"""A wall cut into cells by its joints, the front ones fallen. See the head of this file."""
	import rock_steps as S
	import stone_sheets
	import stone_shells
	if p.get("wear"):		# (one rock, worn otherwise where it stands otherwise: the words of its file's "wears", for this mass alone)
		for w, x in c["wears"][p["wear"]].items():
			c[w] = {**c[w], **x} if isinstance(x, dict) else x
	k, H, W, rng = {**c["masses"], **p.get("masses", {})}, p["high_m"], p["wide_m"], np.random.default_rng(p["seed"])
	foot, deep, cols = c["foot_m"], k["deep_m"], p.get("cols") or [[W, 0.0, 0.0]]
	wide = np.array([q[0] for q in cols], float)
	xs = np.r_[0, np.cumsum(wide * W / wide.sum())] - W / 2
	lean, (much, over) = math.tan(math.radians(k.get("lean_deg", 0.0))), k.get("relief_m", (0.0, 8.0))
	lost, stands, columns = p.get("lost", []), p.get("stands", []), k["cells"] == "columns"
	tiers = {**k["column"].get("above", {}), **p.get("above", {})} if columns else {}
	tiers = tiers if tiers.get("tiers_m") else None
	def face(x, z, col=None, whole=False, bare=False):
		"""Where the wall is to stand, there; whole: before what is "lost" went down; bare: without what "stands" before it."""
		x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))
		i = np.clip(np.searchsorted(xs, x) - 1, 0, len(cols) - 1) if col is None else np.broadcast_to(col, x.shape)
		y = np.array([q[1] for q in cols], float)[i] + lean * z + 2 * much * noise3(np.c_[x, 0 * x, z], over, p["seed"] + 31, 2)
		y = y + k.get("brow_m", 0.0) * np.clip((z - (H - k.get("brow_from_m", 6.0))) / k.get("brow_from_m", 6.0), 0, 1.3) ** 2
		if tiers:		# (the upper columns are short and break in tiers: their ends show, one row over another)
			(a, b, much_), z0 = tiers["tiers_m"], tiers["from"] * H
			up = z / b + noise3(np.c_[x, 0 * x, z], 6.0, p["seed"] + 33, 2) * 2
			y = y + much_ * (hashed(np.floor(x / a + 0.37 * np.floor(up)), np.floor(up), p["seed"] + 35) - 0.35) * (z > z0 + 0.5)
		for at_, w_, high, out_ in () if bare else stands:
			y = y - out_ * (np.abs(x - at_) < w_ / 2) * (z < high)
		for at_, w_, z0, z1, in_ in () if whole else lost:
			y = np.where((np.abs(x - at_) < w_ / 2) & (z > z0) & (z < z1), np.maximum(y, np.array([q[1] for q in cols], float)[i] + lean * z + in_), y)
		return y
	if columns:
		crust = k.get("crust")
		roof = lambda x, y: H - crust["high_m"][0] - (crust["high_m"][1] - crust["high_m"][0]) * np.clip(0.5 + noise3(np.c_[x, y, 0 * x], 7.0, p["seed"] + 51, 2), 0, 1) if crust else np.full(len(x), H + 9.0)
		cells, touch, flow = columned(p, c, k, rng, face, H, W, foot, roof)
	else:
		ways = stone_sheets.planes_of(c)
		ways = np.array([w if w @ s > 0 else -w for w, s in zip(ways, np.array(((1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0))))])
		ends = k.get("ends")
		side = ends["out_m"][1] + 2.0 if ends else k["side_m"]
		lo, hi = np.array((-W / 2 - side, -6.0, -foot)), np.array((W / 2 + side, deep, H + 4.0))
		some = [boxed(lo, hi)]
		def through(n, co):
			nonlocal some
			some = [h for q in some for h in cut_in_two(q, n, float(n @ co)) if h is not None]
		tilt = lambda n, deg: K.unit(n + math.tan(math.radians(deg)) * rng.normal(0, 0.6, 3))
		for z in p.get("through_m", [H * (n + rng.uniform(0.25, 0.75)) / max(k["through"], 1) for n in range(k["through"])]):
			through(tilt(ways[2], 2.0), (0, 0, z))
		for i, x in enumerate(xs[1:-1]):
			through(tilt(ways[0], 2.0), (x, (cols[i][1] + cols[i + 1][1]) / 2, H / 2))
		for q in some:
			mid = weighed(q)["at"]
			q["col"] = int(np.clip(np.searchsorted(xs, mid[0] - (mid[1] - cols[0][1]) * -ways[0][1] / ways[0][0]) - 1, 0, len(cols) - 1))
			q["great"] = (cols[q["col"]][3:] or [{}])[0].get("great", 1.0)
		if ends:
			some, beyond = ended(rng, ends, ways, some, cols, W, tilt)
		cells = parted(rng, k, ways, some, face, H) + (beyond if ends else [])
		for q in cells:
			v = corners(q)
			q["half"] = np.ptp(v, 0) / 2
		touch = touching(cells, rng, lo, hi)
	at = np.array([q["at"] for q in cells])
	own_col = np.array([q["col"] for q in cells]) if not columns else np.clip(np.searchsorted(xs, at[:, 0]) - 1, 0, len(cols) - 1)
	front, head = face(at[:, 0] if not columns else np.array([q["mid"][0] if q["part"] == "low" else x for q, x in zip(cells, at[:, 0])]), at[:, 2], own_col), H - np.array([q[2] for q in cols], float)[own_col]
	want = (at[:, 1] < front) | (at[:, 2] > head)
	if not columns:		# (what is past its end joints is the next wall's rock; and the end itself stands back, a tier here, a tier there)
		want = (want | (at[:, 1] < front + np.array([q.get("in", 0.0) for q in cells]) * (np.abs(at[:, 0]) > W / 2 - 2.5))) & ~np.array([q.get("beyond", False) for q in cells])
	if columns:		# (no two columns break at one height, nor in one line)
		luck = {}
		want = np.array([w or q["at"][1] < f + 0.3 * q["half"][0] * luck.setdefault(q["column"], rng.normal()) for w, q, f in zip(want, cells, front)])
	here = fell(cells, touch, want, face, lambda h: stone_shells.borne(c, h), H, k.get("hang", 1.0), rng)
	went = np.flatnonzero(~here)
	late = noise3(at, 5.0, p["seed"] + 77, 2) + 0.5 < k["young"] + 0.15 * rng.random(len(at))
	young = {int(i) for i in went if late[i]}
	open_ = np.array([sum(s for j, s, _, _ in t if j == VOID or j >= 0 and not here[j]) for t in touch])
	seen = here & (open_ > 0.05)
	out, turned = [], lambda v: v
	def put(v, f, fresh, more):
		out.append({"at": v, "tri": f, "fresh": np.asarray(fresh).astype(F), "seed": len(out) + 97 * p["seed"] % 1000, "name": "mass", "bed": 0.0, "hewn": ([], [], 0.0, np.eye(3), np.zeros(3)), "faces": [], **more})
	if columns:
		part = {"low": k["column"], "high": {**k["column"], **k["column"].get("above", {}), **p.get("above", {})}}
		runs, near = {}, {cells[j]["column"] for i in np.flatnonzero(seen) for j, _, _, _ in touch[i] if j >= 0}
		for i, q in enumerate(cells):
			if here[i]:
				r = runs.setdefault(q["column"], [])
				if r and r[-1][-1] == i - 1:
					r[-1].append(i)
				else:
					r.append([i])
		for col in runs:
			for run in runs[col]:
				if not seen[run].any() and col not in near:
					continue
				v, f, axes = stacked(cells, run, flow, part[col[0]], rng, p["seed"])
				if v[:, 2].min() > H or np.abs(v[:, 0]).min() > W / 2 + 0.6 or np.ptp(v, 0).max() < 0.4:
					continue
				fresh = np.zeros(len(v))
				for i in run:
					side = max((s for j, s, n, _ in touch[i] if j in young and n[1] < 0.3), default=0.0)
					if side:
						fresh = np.maximum(fresh, 0.7 * ((v[:, 2] > cells[i]["at"][2] - cells[i]["half"][2]) & (v[:, 2] < cells[i]["at"][2] + cells[i]["half"][2])))
				put(v, f, fresh, {"ways": axes, "thin": part[col[0]]["wide_m"] < 0.7})
		ins, z0 = max(q[1] for q in cols), k["column"]["above"]["from"] * H + k["column"]["above"].get("wander_m", 0.0) if flow.up else H
		def body(back, z_lo, z_hi, more=()):		# (struck through the gaps, one bad cut took all of it: 1,270 m3 gone, and every gap a shaft to fill)
			got = S.hewn([((0, back, 0), (0, -1, lean)), ((0, back + lean * H + 3.0, 0), (0, 1, 0)), ((-W / 2 + 0.6, 0, 0), (-1, 0, 0)), ((W / 2 - 0.6, 0, 0), (1, 0, 0)), ((0, 0, z_lo), (0, 0, -1)), ((0, 0, z_hi), (0, 0, 1)), *more], [], 1.4, 3.0)
			if got is not None:
				put(got[0], got[1], np.zeros(len(got[0])), {"plain": True})
		top, low = min(head.min(), H) - 1.5, ins + max([q[4] for q in lost] + [0.0]) + 0.6 + 2 * much
		body(low, -foot, min(top, z0))
		if flow.up:		# (it goes back with the face, by its tiers and its brow: upright, it stood before the columns at the head, a smooth patch with none)
			brow, from_ = k.get("brow_m", 0.0), k.get("brow_from_m", 6.0)
			up = ins + 1.2 * much + 0.65 * (tiers["tiers_m"][2] if tiers else 0.0) + 1.0
			body(up, z0, top, [((0, up + lean * (H - from_), H - from_), (0, -1, lean + brow / from_))] if brow else ())
		if crust:		# (what cooled last, at the head: no column, blocks every way)
			k2, ways = {**k, **crust}, stone_sheets.planes_of(c)
			ways = np.array([w if w @ s > 0 else -w for w, s in zip(ways, np.eye(3))])
			top = lambda x, z, col=None: face(x, z, col) + crust["in_m"]
			spots = top(np.linspace(-W / 2, W / 2, 60), np.full(60, H - 2.0))
			lo, hi = np.array((-W / 2 - k["side_m"], spots.min() - 1.6, H - crust["high_m"][1] - 0.8)), np.array((W / 2 + k["side_m"], spots.max() + 3.4, H + 1.5))
			some = [weighed(q) for q in parted(rng, k2, ways, [boxed(lo, hi)], top, H)]
			some = [q for q in some if q["at"][2] > roof(q["at"][:1], q["at"][1:2])[0] - 0.5]
			for q in some:
				q["half"] = np.ptp(corners(q), 0) / 2
			near2 = touching(some, rng, lo, hi, lambda v: v[:, 2] < roof(v[:, 0], v[:, 1]) + 0.8)
			at2 = np.array([q["at"] for q in some])
			gone = (at2[:, 1] < top(at2[:, 0], at2[:, 2])) | (at2[:, 2] > H - np.array([q[2] for q in cols], float)[np.clip(np.searchsorted(xs, at2[:, 0]) - 1, 0, len(cols) - 1)])
			stay = fell(some, near2, gone, top, lambda h: stone_shells.borne(c, h), H, 1.0, rng)
			laid(p, k2, some, near2, stay, set(), lambda v: v, put)
	else:
		amp, long_ = k["bend_m"]
		def turned(v):
			"""The joints wave, all together: two that touch go on touching."""
			up = np.clip((v[:, 2] + foot) / 6, 0, 1)
			z = 2 * amp * noise3(v * (1, 0.6, 0.15), long_, p["seed"] + 41, 2)
			y = 0.7 * amp * noise3(v * (1, 0.3, 0.8), 0.6 * long_, p["seed"] + 43, 2)
			return v + np.stack((0.7 * amp * noise3(v * (0.3, 1, 0.8), 0.6 * long_, p["seed"] + 42, 2), y, z * up), 1)
		laid(p, k, cells, touch, here, young, turned, put)
	off, bare = [], 0.0
	for _ in range(12):		# (what lay on one that is taken away is asked again)
		some, bare = afloat(out, (tiers or {"from": 9.0})["from"] * H - 2.0 if columns else None, 0.06 if columns else 0.05 + 2 * k.get("lap_m", 0.08))
		off, out = off + some, [q for i, q in enumerate(out) if i not in set(some)]
		if not some:
			break
	bodies = len(out)
	out = bundled(out) if columns else out
	if k.get("splits"):
		split_up(out, k["splits"], p, W)
	told(p, cells, went, at, front, face, lost, turned, W, H, young)
	tell("blocks:", {"cells": len(cells), "went": len(went), "of them lately": len(young), "bodies": bodies, "bundled in": len(out), "seen": int(seen.sum()), "wanted and kept": int((want & here).sum()), "afloat, taken away": len(off), "plain body seen, m2": bare})
	return out


def told(p, cells, went, at, front, face, lost, turned, W, H, young):
	"""WHAT FELL, for the heap at its foot: the cells that stood within three metres of the face as it is now, and those of each place that went down ("lost"), their true corners. A heap says "from": this mass, "hollow": 0 for the first, 1 for the first of "lost" and so on."""
	def shape(i):
		q = cells[i]
		if "poly" not in q:
			return corners(q)
		return np.concatenate([np.c_[q["poly"], np.full(len(q["poly"]), s)] for s in q["s"]])
	in_ = lambda i, l: abs(at[i][0] - l[0]) < l[1] / 2 and l[2] < at[i][2] < l[3] and at[i][1] > front[i] - l[4] - 0.3
	last = [[i for i in went if at[i][1] > front[i] - 3.0 and at[i][2] < H and abs(at[i][0]) < W / 2]] + [[i for i in went if in_(i, l)] for l in lost]
	out = []
	for n, some in enumerate(last):
		m3, x, w = float(sum(cells[i]["m3"] for i in some)), 0.0 if not n else lost[n - 1][0], W if not n else lost[n - 1][1]
		some = sorted(some, key=lambda i: -cells[i]["m3"])
		pick = some if len(some) < 90 else [some[j] for j in np.linspace(0, len(some) - 1, 90).astype(int)]
		y = float(face(x, 1.0)[0])
		out.append({"form": "cells", "at_m": x, "wide_m": round(w, 1), "high_m": H, "deep_m": 3.0, "face_y": [round(y, 2), 0.0], "m3": round(m3, 1), "asked_m3": round(m3, 1), "cells": len(some), "back": [x, round(y, 2), 0.0], "shapes": [np.round(shape(i) - shape(i).mean(0), 2).tolist() for i in pick]})
	p["said_hollows"] = out if any(q["cells"] for q in out) else []		# (a place nothing fell from keeps its number: a heap asks by it)
	p["said_fell"] = [{"m3": round(float(cells[i]["m3"]), 3), "at": np.round(at[i], 2).tolist(), "size_m": round(float(2 * cells[i]["half"].max()), 2), "of": "cell", "age": "fresh" if i in young else "old"} for i in last[0]]


# ---------------------------------------------------------------- an edge in the air, and a stone of the heap

AROUND = K.unit(np.array([(math.cos(a * 2.399963) * math.sqrt(1 - z * z), math.sin(a * 2.399963) * math.sqrt(1 - z * z), z) for a, z in enumerate(np.linspace(-0.96, 0.96, 32))]))


def opened(at, n_v, more, whole, far=1.4, near=0.35):
	"""How far each point stands out in the air, 0 (a face, a corner that turns in, a joint that is shut) to 1 (an edge of a great block, a corner): the share of the ways round it that meet no rock within far metres; and half of it at most for a lip a hand or two high, which is open within near metres alone. "arris_by": "open" of a rock: its edges go round by it, and a socket that is new does not (rock_engine.relieved)."""
	out = np.zeros(len(at), F)
	for i in np.flatnonzero((more[:, 0] > -0.12) & (more[:, 5] > 0)):
		v = at[i] + 0.04 * n_v[i]
		hit = np.array([9.0 if q is None else q for q in (whole.ray_cast(v, w, far)[3] for w in AROUND)])
		out[i] = max(np.clip(((hit > far).mean() - 0.56) / 0.2, 0, 1), 0.5 * np.clip(((hit > near).mean() - 0.56) / 0.2, 0, 1))
	return out


def shard(shapes, rng, L, k):
	"""A stone of a heap (one_shard). "blocky" [how much of its own box it fills, its least side in its longest] of the rock's "fallen": drawn again until it is a block (a wall's front cells are half of them wedges and planks: a heap of all of them was a heap of splinters). A cell that is none is hardly ever drawn. None of three is: the squarest."""
	least, best = k.get("blocky"), None
	for _ in range(3 if least else 1):
		got = one_shard(shapes, rng, L, k)
		if got is None or not least:
			best = best or got
			continue
		n, big = K.faces_of(got[0], got[1])
		full = float((big * (n * got[0][got[1][:, 0]]).sum(1)).sum() / 3 / max(np.prod(got[2]), 1e-9))
		short = min(full / least[0], got[2].min() / got[2].max() / least[1])
		if best is None or len(best) == 3 or short > best[3]:
			best = (*got, short)
		if short >= 1:
			break
	return best and best[:3]


def arrised(at, tri, much, rng):
	"""The planes of a convex block, and three more along each of its edges, tangent to a round of much (metres, from and to, each edge its own): an edge worn with no mesh to carry it. Its points drawn in instead, on a mesh coarse enough to fall, the edges came out scalloped."""
	n, big = K.faces_of(at, tri)
	some = np.flatnonzero(big > 1e-6)
	off = (at[tri[some, 0]] * n[some]).sum(1)
	_, first, own = np.unique(np.round(np.c_[n[some], off], 2), axis=0, return_index=True, return_inverse=True)
	planes, of, sides = [(n[some[i]] * off[i], n[some[i]]) for i in first], np.full(len(tri), -1), {}
	of[some] = own.ravel()
	for i in some:
		for a, b in ((0, 1), (1, 2), (2, 0)):
			sides.setdefault(tuple(sorted((int(tri[i, a]), int(tri[i, b])))), set()).add(int(of[i]))
	done = set()
	for (a, b), two in sides.items():
		if len(two) != 2 or tuple(sorted(two)) in done:
			continue
		done.add(tuple(sorted(two)))
		n1, n2 = (planes[i][1] for i in two)
		c = float(n1 @ n2)
		if c > math.cos(math.radians(25)) or c < -0.9:
			continue
		r = rng.uniform(*much)
		mid = at[a] - r * (n1 + n2) / (1 + c)
		for t in (0.22, 0.5, 0.78):
			no = K.unit((1 - t) * n1 + t * n2)
			planes.append((mid + r * no, no))
	return planes


SQUARE = {}


def squareness(shapes):
	"""How much of its own box each cell that fell fills: 1 a brick, 0.5 a wedge. Told once for a heap."""
	import rock_engine as E
	if id(shapes) not in SQUARE:
		out = []
		for q in shapes:
			h = E.hull(np.array(q))
			v = h["at"] - h["at"].mean(0)
			n, big = K.faces_of(v, h["tri"])
			axes = np.linalg.svd(v, full_matrices=False)[2]
			out.append((big * (n * v[h["tri"][:, 0]]).sum(1)).sum() / 3 / max(np.prod(np.ptp(v @ axes.T, axis=0)), 1e-9))
		SQUARE[id(shapes)] = np.array(out)
	return SQUARE[id(shapes)]


def one_shard(shapes, rng, L, k):
	"""One stone of a heap, about L metres long: a cell that fell, whole when it is that size, broken across its length until it is when it was larger. It is set down on its broad side. Points round its middle, triangles, its size."""
	import rock_engine as E
	import rock_steps as S
	size = np.array([np.linalg.norm(np.ptp(np.array(q), axis=0)) for q in shapes])
	like = np.exp(-1.6 * np.abs(np.log(size / L))) * np.where(size < 0.75 * L, 0.05, 1.0)
	if k.get("blocky"):
		like = like * np.where(squareness(shapes) < 1.1 * k["blocky"][0], 0.02, 1.0)
	q = np.array(shapes[rng.choice(len(size), p=like / like.sum())])
	hulled = E.hull(q)
	n, big = K.faces_of(hulled["at"], hulled["tri"])
	some = np.flatnonzero(big > 1e-5)
	off = (hulled["at"][hulled["tri"][some, 0]] * n[some]).sum(1)
	_, first = np.unique(np.round(np.c_[n[some], off], 2), axis=0, return_index=True)
	planes = [(n[some[i]] * off[i], n[some[i]]) for i in first]
	v = hulled["at"]
	for _ in range(12):
		axes = np.linalg.svd(v - v.mean(0), full_matrices=False)[2]
		long_ = np.ptp(v @ axes.T, axis=0)
		a = int(long_.argmax())
		if long_[a] < 1.2 * L:
			break
		no = K.unit(axes[a] + rng.normal(0, k.get("skewed", 0.22), 3)) * rng.choice((-1, 1))
		s = v @ no
		planes.append((no * (s.min() + np.ptp(s) * (rng.uniform(0.4, 0.62) if long_[a] > 1.7 * L else rng.uniform(0.62, 0.85))), no))
		bm = S.convex(planes)
		v = np.array([x.co for x in bm.verts])
		bm.free()
		if len(v) < 4:
			return None
	axes = np.linalg.svd(v - v.mean(0), full_matrices=False)[2]
	axes[2] = np.cross(axes[0], axes[1])
	for _ in range(rng.integers(0, 1 + k.get("corners_gone", 2))):
		no = K.unit(rng.normal(0, 1, 3))
		s = v @ no
		planes.append((no * (s.max() - np.ptp(s) * rng.uniform(0.04, 0.16)), no))
	got = S.hewn([(axes @ np.asarray(co), axes @ np.asarray(no)) for co, no in planes], [], max(L / 9, 0.12), 99.0)
	if got is None or len(got[1]) < 4:
		return None
	v = got[0] - (got[0].min(0) + got[0].max(0)) / 2
	return v, got[1], np.ptp(v, axis=0)
