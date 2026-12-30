"""LOOSE STONES WITH A LIFE OF THEIR OWN, not blocks made small (rock_steps.loose asks for them): what water has worn ("worn"), several of them at rest against one another ("heaped"), a broken length of a column ("column").
Each is made whole from a mass's own numbers; the engine then chips it, gives it its weight and its normals as any stone.
WHY A WORN STONE IS MADE SO. Water wears what stands out: first the edges go round and the three sizes hold, then the whole shrinks, always convex (Domokos and others 2014). So it is what is left between a block's own planes, their meetings round: a convex body of planes, never a ball pushed about by a noise (a potato) nor a block rubbed smooth (a melted edge).
A beach slides its stones: discs, max projection sphericity (c2 / ab)^(1/3) of 0.58, for 0.68 in a river (Dobkins and Folk 1970, 961 stones of basalt, which has no beds; a bedded rock starts as a plate and lies under that). Zingg's disc: b/a over 2/3, c/b under 2/3."""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import stone_mesh as R
from stone_relief import F, noise3, normals, step, tell

SCALE = 10.0		# (the solver's own margins are made for bodies of a metre: a stone of a hand is dropped ten times as large)
TOUCH_M, INTO_M = 0.004, 0.003		# (two stones touch under this gap; more than this one into the other is a fault)


def ball(turns):
	"""Directions all round, even: an icosahedron divided. Points and triangles."""
	import bmesh
	bm = bmesh.new()
	bmesh.ops.create_icosphere(bm, subdivisions=turns, radius=1.0)
	bm.verts.ensure_lookup_table()
	at, tri = np.array([v.co for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
	bm.free()
	return at, tri


def tumbled(rng, k, L, turns=5):
	"""ONE STONE WATER HAS WORN, L metres long, its bed level. k: wide, thick: its breadth and thickness in its length; sides: how many broken sides it began with; even: how alike they are (5: a wedge, a drop; 30: near a round); round: from and to, how sharp their meetings still are (4: an egg; 7: a worn cobble; 14: its edges hardly gone); lean: how far each side was broken aslant, above and under;
	crown: how much one face is fuller than the other; uneven: how much its skin comes and goes, a share of its thickness."""
	size = np.array((L, L * rng.uniform(*k["wide"]), L * rng.uniform(*k["thick"])))
	planes = [((*rng.normal(0, 0.05, 2), 1.0), 1.0), ((*rng.normal(0, 0.05, 2), -1.0), 1.0)]
	n, a = int(rng.integers(k["sides"][0], k["sides"][1] + 1)), rng.uniform(0, 2 * math.pi)
	turn = 2 * math.pi * np.cumsum(rng.dirichlet(np.full(n, float(k["even"]))))		# (sides of unequal lengths)
	for t in turn:
		meet, reach = rng.uniform(-0.35, 0.2), rng.uniform(0.86, 1.0)
		for up in (1, -1):
			s = up * rng.uniform(*k["lean"])
			planes.append(((math.cos(a + t), math.sin(a + t), s), reach + s * meet))
	for t in range(3):		# (the fuller face: three slopes that meet near its middle, each its own)
		b, s = a + 2.1 * t + rng.uniform(-0.4, 0.4), k["crown"] * rng.uniform(0.6, 1.2)
		planes.append(((s * math.cos(b), s * math.sin(b), 1.0), 1.0 + 0.3 * s))
	way, tri = ball(turns)
	no, off = np.array([q for q, _ in planes]), np.array([q for _, q in planes])
	p = rng.uniform(*k["round"])
	at = way * [1, 1, 0.6]
	for _ in range(2):		# (a disc looked at from its middle has its points on its rim: spread again by where they fell)
		at = at / (np.maximum(at @ (no / off[:, None]).T, 0) ** p).sum(1)[:, None] ** (1 / p)
	at = (at - (at.min(0) + at.max(0)) / 2) * size / np.ptp(at, 0)
	seed = int(rng.integers(1 << 20))
	n_v = normals(at, tri)
	return (at + n_v * (k["uneven"] * size[2] * (1.6 * noise3(at, 0.55 * L, seed, 2) + 0.5 * noise3(at, 0.2 * L, seed + 1, 2)))[:, None]).astype(np.float64), tri, size


def apart(a, b):
	"""How two stones stand (points, triangles): the least gap, and how deep one is in the other, metres."""
	gap, into = 9.0, 0.0
	for (v, _), (w, t) in ((a, b), (b, a)):
		near = v[((v > w.min(0) - 0.02) & (v < w.max(0) + 0.02)).all(1)]
		if not len(near):
			continue
		tree = BVHTree.FromPolygons(w.tolist(), t.tolist())
		for q in near:
			co, no, _, far = tree.find_nearest(Vector(q))
			if (Vector(q) - co).dot(no) < 0:
				into = max(into, far)
				gap = 0.0
			else:
				gap = min(gap, far)
	return gap, into


def dropped(stones, rng, k):
	"""Stones let fall one by one, the largest first, each on the rim of what lies there, on a ground dished by dish_deg (they run together, as where the wave leaves them): each one's 4 by 4, in metres."""
	bpy.ops.wm.read_factory_settings(use_empty=True)
	scene = bpy.context.scene
	bpy.ops.rigidbody.world_add()
	world = scene.rigidbody_world
	group = world.collection = bpy.data.collections.new("bodies")
	world.substeps_per_frame, world.solver_iterations = 20, 40
	def stand(name, v, f, kind, shape):
		o = bpy.data.objects.new(name, R.mesh_of(name, v * SCALE, f))
		scene.collection.objects.link(o)
		group.objects.link(o)
		b = o.rigid_body
		b.type, b.collision_shape, b.friction, b.restitution, b.linear_damping, b.angular_damping = kind, shape, math.sqrt(k["grip"]), 0.0, 0.15, 0.4
		b.use_margin, b.collision_margin = True, 0.004
		return o
	t = np.linspace(0, 2 * math.pi, 48, endpoint=False)
	rim = np.stack((3 * np.cos(t), 3 * np.sin(t), np.full(48, 3 * math.tan(math.radians(k["dish_deg"])))), 1)
	a = np.arange(48)
	stand("ground", np.concatenate((rim, np.zeros((1, 3)))), np.stack((a, (a + 1) % 48, np.full(48, 48)), 1), "PASSIVE", "MESH")
	lie, out = [], []
	for v, f, size in stones:
		o = stand("stone", v, f, "ACTIVE", "CONVEX_HULL")
		o.rigid_body.mass = 2600 * float(np.prod(size)) * SCALE ** 3 * 0.55
		if lie:
			mid = np.mean([q[:2] for q, _ in lie], 0)
			best = None
			for _ in range(24):		# (over the rim of two that lie there, near their middle; from the fourth on, into the hollow the first ones leave: dealt as wide as they, all seven lay side by side)
				q = mid + rng.normal(0, 0.24 if len(lie) < 3 else 0.1, 2)
				reach = sorted((np.hypot(*(q - w[:2])) - 0.5 * (l_ + size[0])) for w, l_ in lie)
				cost = np.abs(np.array(reach[:2]) + 0.35 * size[0]).sum() + 0.3 * np.hypot(*(q - mid))
				if best is None or cost < best[0]:
					best = cost, q
			x, y = best[1]
		else:
			x = y = 0.0
		top = max([q[2] + 0.4 * l_ for q, l_ in lie], default=0.0)
		o.location = (x * SCALE, y * SCALE, (top + 0.55 * size[2] + 0.02) * SCALE)
		o.rotation_euler = (rng.normal(0, 0.22), rng.normal(0, 0.22), rng.uniform(-math.pi, math.pi))
		scene.frame_end = world.point_cache.frame_end = 300
		was = None
		for frame in range(1, 301):
			scene.frame_set(frame)
			if frame > 40 and frame % 10 == 0:
				m = np.array(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world)
				if was is not None and np.abs(m - was).max() < 0.002:
					break
				was = m
		m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
		scene.frame_set(1)
		o.rigid_body.type, o.matrix_world = "PASSIVE", m
		m = np.array(m)
		m[:3, 3] /= SCALE
		out.append(m)
		lie.append((m[:3, 3], size[0]))
	bpy.ops.wm.read_factory_settings(use_empty=True)
	return out


def heaped(rng, k):
	"""SEVERAL WORN STONES AT REST ("heaped": tumbled's words, and sizes_m: each one's length, the largest first; tries: how many falls are looked at; off_ground: how many at least lie on others alone; dish_deg, grip; sink_m: how deep the lowest lie in the ground). [(points, triangles, its own axes)].
	Refused: a stone that touches fewer than two things (others, the ground), one that goes into another, one that rolled away. Of the falls that pass, the one where most stones lean on others, and the closest."""
	best = None
	for go in range(k["tries"]):
		stones = [tumbled(rng, k, L * rng.uniform(0.94, 1.06), 4) for L in k["sizes_m"]]
		lie = [(v @ m[:3, :3].T + m[:3, 3], f) for (v, f, _), m in zip(stones, dropped(stones, rng, k))]
		slope = math.tan(math.radians(k["dish_deg"]))
		on = [min(float((v[:, 2] - slope * np.hypot(v[:, 0], v[:, 1])).min()), 9) < TOUCH_M for v, _ in lie]
		gaps = {(i, j): apart(lie[i], lie[j]) for i in range(len(lie)) for j in range(i)}
		touch = [sum(g < TOUCH_M for w, (g, _) in gaps.items() if i in w) for i in range(len(lie))]
		into = max(x for _, x in gaps.values())
		wide = max(np.ptp(np.concatenate([v[:, a] for v, _ in lie])) for a in (0, 1))
		held = all(t >= 2 or g and t >= 1 for t, g in zip(touch, on)) and into < INTO_M and len(on) - sum(on) >= k["off_ground"]
		said = {"touches": touch, "on_ground": sum(on), "into_mm": round(1000 * into, 1), "wide_m": round(float(wide), 2), "held": bool(held)}
		score = (held, sum(touch) - 2.0 * sum(on) - 7 * wide)
		if best is None or score > best[0]:
			best = score, lie, said, stones, go
	_, lie, said, stones, go = best
	tell("heaped: fall", go, "of", k["tries"], said)
	if not said["held"]:
		raise SystemExit("no fall of %d leaves every stone at rest: %s" % (k["tries"], said))
	mid = np.concatenate([v for v, _ in lie])
	mid = (mid.min(0) + mid.max(0)) / 2
	out = []
	for (v, f), (v0, _, _) in zip(lie, stones):
		turn = np.linalg.lstsq(v0 - v0.mean(0), v - v.mean(0), rcond=None)[0].T
		out.append((v - (mid[0], mid[1], k["sink_m"]), f, turn))
	return out


def column(rng, k, L):
	"""A BROKEN LENGTH OF A COLUMN, L metres long, lying on a side: wide_m; sides; even: how unlike its sides are (0: a pencil); band_m: how far apart the bands are that the crack left as it ran, band_deep_m; cup: the depth of its socket, a share of its width; torn_deg: how aslant its other end broke.
	One end is the joint it had with the next length, clean, hollow, its corners standing up; the other broke when it fell: two or three shells that meet on an edge."""
	n, w = k["sides"], k["wide_m"] / 2
	a = 2 * math.pi * (np.arange(n) + rng.uniform(-0.5, 0.5, n) * k["even"] * 0.55) / n
	d = w * (1 + rng.uniform(-0.5, 0.5, n) * k["even"] * 0.55)
	t = np.linspace(0, 2 * math.pi, 168, endpoint=False)
	ways = np.stack((np.cos(t), np.sin(t)), 1)
	near = np.maximum(np.cos(t[:, None] - a) / d, 1e-9)		# (one over how far each side stands, that way)
	p = 26.0
	r0 = (near ** p).sum(1) ** (-1 / p)
	share = near ** p / (near ** p).sum(1)[:, None]
	corner = step(1.03, 1.13, r0 / d.mean())
	seed, lean = int(rng.integers(1 << 20)), rng.uniform(0, 2 * math.pi)
	way = np.array((math.cos(lean), math.sin(lean)))
	side = np.array((-way[1], way[0]))
	steep, off = [math.tan(math.radians(q)) for q in (k["torn_deg"][0], k["torn_deg"][1])], rng.uniform(-0.25, 0.1) * w
	def torn(q):		# (two shells that meet on an edge, one with a curved step near its rim; a straight step across both drew a cross)
		u, v = q @ way, q @ side
		shell = np.minimum(steep[0] * (u + 0.25 * v) + 0.10 * w * (v / w) ** 2, -steep[1] * (u - off - 0.3 * v) + 0.12 * w * ((u - off) / w) ** 2 + 0.1 * w)
		z = np.c_[q, np.zeros(len(q))]
		return shell - 0.10 * w * step(0.0, 0.06, v / w + 0.9 * (u / w) ** 2 - 0.45) * step(0.0, 0.3, (u - off - 0.3 * v) / w) + 0.03 * w * noise3(z, 0.45 * w, seed, 3)
	def socket(q, far, up):		# (a round dish inside the sides, its lip level between it and the corners: as deep as the corners all over, it read as a dent)
		return L - k["cup"] * 2 * w * np.maximum(1 - (np.hypot(*q.T) / (0.96 * d.min())) ** 2, 0) + 0.035 * w * up * far ** 6 + 0.008 * w * noise3(np.c_[q, np.zeros(len(q))], 0.6 * w, seed + 3, 2)
	rim = ways * r0[:, None]
	foot, head = torn(rim), socket(rim, np.ones(len(t)), corner)
	edges = [np.cumsum(rng.uniform(*k["band_m"], 80)) - 1.0 for _ in range(n)]
	rings = []
	many = int(L / 0.014)
	for i in range(many + 1):
		z = foot + (head - foot) * i / many
		q = np.c_[rim, z]
		band = np.stack([(np.searchsorted(e, z) % 2) - 0.5 for e in edges], 1)
		out_ = k["band_deep_m"] * (share * band).sum(1) + k["wavy"] * w * (noise3(np.c_[ways * 0.4, z], 0.5, seed + 5, 2)) + 0.006 * w * noise3(q, 0.12, seed + 6, 2)
		rings.append(np.c_[rim + ways * out_[:, None], z])
	at, tri, m, o = list(rings), [], np.arange(len(t)), (np.arange(len(t)) + 1) % len(t)
	for i in range(many):
		b, u = i * len(t), (i + 1) * len(t)
		tri += [np.stack((b + m, b + o, u + o), 1), np.stack((b + m, u + o, u + m), 1)]
	base = (many + 1) * len(t)
	for end in (0, 1):
		last, ring = (many if end else 0) * len(t), rings[-1 if end else 0][:, :2]
		for far in (*np.linspace(1, 0, 24)[1:-1], 0.0):
			q = ring * far if far else np.zeros((1, 2))
			at.append(np.c_[q, socket(q, np.full(len(q), far), corner if far else np.zeros(1)) if end else torn(q)])
			new = [np.stack((last + m, last + o, base + o), 1), np.stack((last + m, base + o, base + m), 1)] if far else [np.stack((last + m, last + o, np.full(len(t), base)), 1)]
			tri += new if end else [x[:, ::-1] for x in new]
			last, base = base, base + len(q)
	at, tri = np.concatenate(at), np.concatenate(tri)
	low = a[int(np.argmax(np.cos(a - rng.uniform(0, 2 * math.pi))))]		# (it lies on one of its sides)
	x, y = np.array((math.cos(low), math.sin(low), 0)), np.array((-math.sin(low), math.cos(low), 0))
	turn = np.stack(((0, 0, 1.0), y, -x))
	if np.linalg.det(turn) < 0:
		turn[1] *= -1
	return (at @ turn.T).astype(np.float64), tri, turn


def worn(c, p, at, more, n_v, h):
	"""The relief of a stone water has worn: how far out, and the four matters (none: it is dressed by the rock it lies among). "weather": rim {thick_m: its beds, from and to; deep_m: how far a soft one stands back; share: of the rim they show on}: THE BEDS ARE SEEN ON THE RIM ALONE, where they are cut across, faint, and here and there."""
	k, move = c["weather"], np.zeros(len(at), F)
	r = k.get("rim")
	if r:
		number = np.round(more[:, 2]).astype(int)
		for one in np.unique(number):
			mine = np.flatnonzero(number == one)
			bed = np.asarray(p["ways"][int(one)][0], float)
			rng = np.random.default_rng([int(one), 77])
			edges = np.cumsum(rng.uniform(*r["thick_m"], 400))
			s = at[mine] @ bed + 0.5 * edges[-1] + 0.0025 * noise3(at[mine], 0.09, int(one) + 5, 2)
			i = np.clip(np.searchsorted(edges, s), 1, 399)
			soft, near = rng.uniform(-1, 0.3, 400)[i], np.minimum(s - edges[i - 1], edges[i] - s)
			cut = step(0.35, 0.75, 1 - np.abs(n_v[mine] @ bed))
			here = step(0.5 - 0.5 * r["share"], 0.85 - 0.5 * r["share"], 0.5 + 0.8 * noise3(at[mine], 0.16, int(one) + 9, 2))
			move[mine] = r["deep_m"] * cut * here * (0.6 * np.minimum(soft, 0) - (1 - step(0.0, 0.0022, near)))
	g = k["grain"]
	move += g[0] * noise3(at, 0.05, p["seed"] + 11, 3)
	return np.stack((move, 0.08 * more[:, 1], move * 0, move * 0, move * 0), 1).astype(F)
