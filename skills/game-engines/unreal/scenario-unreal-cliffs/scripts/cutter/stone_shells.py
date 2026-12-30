"""A ROCK OF ONE THICK BED, AND WHAT LETS GO OF IT IN CURVES. No rock is named here: a rock asks for it by its words (rocks/<rock>.json), a mass by its own. In Blender.
	one_bed		"masses": {"built": "bed"}: the maker of its masses: unequal tall prisms at unequal depths (plan_of), shorter ones that broke at their feet (stubs_of), thin beds over and under (beds_of), a tight joint here and there (tight_joint). EVERYTHING IS TOLD FROM THE BED'S HEAD (top_of), and dealt by the bed's own seed: two storeys of one bed, one over the other, are one wall ("ladder_from_m", "on_bed", "bed_seed", "bed_m")
	shells		"breaks": {"shells"}: the slabs that peeled off a face, one inside the other: closed curved cutters (dish) with outlines in chords, so an edge is a cut
	flake		the kind "shell" of a round of breaks: the same, a metre across
	hollows		"hollows" of a mass, in any rock: a notch, a brow, an alcove, as deep as its roof bears and no deeper, broken in shells where the rock peels and in slabs, bed by bed, where it does not; what is missing is said in m3, and a heap is fed from that figure
	stepped		the kind "stepped" of a round, in any rock: plates as thick as a hand that broke off one inside the other, beside a joint or over the ground: what makes a face at 3 m
	grained		"relief": "grains": the skin of a rock that wears grain by grain: cross-beds here and not there, pits under a shelter
	wetted		the water at the back of a hollow
WHAT MAKES IT ROCK AND NOT PLASTER, in this order (each word: its unit, what worked on a wall of 30 x 36 m, what goes wrong without it):
	masses.prisms	wide_m [3.6, 12.5], step_m [1.4, 5.0], out_m [-3, 3], yaw_deg [2, 14], flanks 0.7 (share), flank_deg [38, 78], in [0.08, 0.35] (share of the width), chimney 0.15 (share of the joints), chimney_m [0.9, 2.2], chimney_in_m [3, 5], gone_m [0, 0, 0.5, 1.2]. Without the step in depth the wall is one slab, scored; with a flank on both sides of a joint it is a row of towers
	masses.stubs	per_10m 0.8, wide_m [3.6, 7.5] (and a quarter of its height at least: STUB_WIDE), out_m [1.4, 3.4], high [0.12, 0.5] (share of the bed), steps [3, 5], drop [0.15, 0.8] (of its width), scar [0.25, 0.8] (of its height), scar_m [0.4, 1.2]. Without them every prism goes from foot to head
	masses.splits	share 0.6, gape_m [0.05, 0.1], deep_m [0.35, 0.7], chip_m [0.05, 0.28], chips_m 1.6, stops 0 (share). Not asked: none
	masses.cap, base	rows [from, to, out, {its own words}], metres: beds_of. At the head six rows set BACK, thicker as they go down, the lowest flush; their runs 2.4 to 7.5 m (of 0.4 to 3 m up there they are a row of teeth from 60 m), the ends of all of them no farther back than SET_BACK_M; behind their joints each prism has its own rock. At the foot two hard rows 0.2 to 0.4 m out and no recess between them: with recesses, a wall had letterboxes with pillars at 3 m. A bed out over a scar as if the scar were not there is a shelf: it stands back with the face
	masses.ledges	what breaks those beds, LEDGES when unsaid: run_m, jog_m, there, stretch_m, thins_m, lost, gone_m, lone, over_m 0.35, swell 0.55, uneven 0.35, worn_m, open, gape_m
	masses.swell_m [[0.12, 12]], wander_m [0.25, 7], side_lean 0.05: more, and the planes bend as clay
	breaks.shells	per_100m2 0.15, span_m [7, 17], nested 1.6 (a mean), thick [0.09, 0.2] (of the span), thick_m [0.3, 3], rough 0.03 and jogs 0.3 (the lip's corners: share of half the span, share of the corners), lip [0, 0.12] (its lean: over 0.3 the step is a fold), to_joint 0.6, runs_out 0.35, under_m 5 (clear of the cap), apart 1.15 (no dealt scar nearer another than this, in their half widths added; unsaid: no rule), nested_over_m 10 (narrower, it is one step; unsaid 0), comb (a honeycomb of small shells: none, it was a hand's work at 3 m). A mass says its own one by one: "shells_at"
	shells.family	the one scar with arches one in the other, of a mass's "shells_at" (ordered; unsaid, they are dealt as the others are): step_m [0.4, 0.85], inside [0.76, 0.86], drop [0.45, 0.62], rise [0.95, 1.1], legs [1.2, 2.0], aside 0.3, chord [0.12, 0.42], jogs 0.2, rough 0.015, lip [0, 0.06], calm 0.05. over_m [11, 13.5, 17]: how wide it is for two arches, three, four; narrower, one is dropped and the log says so. The face it is cut in is wider than it by 3 m, or its legs are lost in the joints and it reads as ribs; legs_m reaches the foot or a stub
	arris_m [0.03, 0.3] with arris_top_m [2, 7], arris_else 0.06 (rock_engine.relieved): rounded from head to foot, all of it is soap
	weather.facets	{size, deep, least}: 3.0/0.2/0.15 and no smaller: planes that meet (planed); of a metre and less they were soft dents on the calm stone
	weather.cross	share 0: layers of 2 to 6 cm are the material's, the mesh makes dough of them
WHAT IS MESH AND WHAT IS PICTURE. A storey of 750,000 triangles has an edge of 7 cm in reach of a hand, 12 above: the mesh holds a step of 4 cm and a layer of 15 and over; ribs of 1 to 5 cm, grain and hairlines under 3 cm are the material's pictures."""
import math

import numpy as np

import stone_mesh as R
import stone_cuts as K
from stone_relief import F, hashed, noise3, scoops, step, tell

SAFE = 0.75		# (the share of what a roof bears that is asked of it: arch_plan.py's)
WINDOW_M = 12.0		# (the bed is dealt its shells by lengths of this height, each its own draw: a storey under another finds those that hang down into it)


def top_of(p):
	"""The head of the bed over this piece's ground: its own head, or as far over it as the piece starts under it."""
	return p.get("high_m", 0.0) + p.get("ladder_from_m", 0.0)


def bed_of(p):
	return p.get("bed_seed", p["seed"])


def drawn(p, *what):
	return np.random.default_rng([bed_of(p), *[int(w) for w in what]])


def closed_out(at, tri):
	"""Its triangles turned so that they look out."""
	q = at - at.mean(0)
	return tri if np.einsum("ij,ij->i", q[tri[:, 0]], np.cross(q[tri[:, 1]], q[tri[:, 2]])).sum() > 0 else tri[:, ::-1]


def m3_of(at, tri):
	q = at - at.mean(0)
	return float(np.einsum("ij,ij->i", q[tri[:, 0]], np.cross(q[tri[:, 1]], q[tri[:, 2]])).sum()) / 6


def dish(line, depth, co, no, air, bevel, cell=0.45, row=None, tries=0):
	"""A closed curved cutter. line: its outline on the face (n x 2, along and up from co, once round its middle); depth(xy, r): how deep under the face (r: 1 at the outline, 0 at its middle): what it is at the outline is the lip's height; no: the way the face looks; air: how far before the face it begins; bevel: how much the lip leans in for a metre of it; cell: the side of its triangles; row: a height one line of them follows (where its depth bends)."""
	from mathutils.geometry import delaunay_2d_cdt
	no = K.unit(np.asarray(no, float))
	u = K.unit(np.cross((0, 0, 1.0), no))
	v, mid, n = np.cross(no, u), line.mean(0), len(line)
	ray = line - mid
	long_ = np.maximum(np.linalg.norm(ray, axis=1), 1e-6)[:, None]
	put = lambda xy, d: co + xy[:, :1] * u + xy[:, 1:] * v - np.asarray(d, float).reshape(-1, 1) * no
	lip = np.maximum(depth(line, np.ones(n)), 0.0)[:, None]
	foot = np.clip((line[:, 1:] - line[:, 1].min()) / max(0.4 * np.ptp(line[:, 1]), 1e-6), 0, 1)		# (its foot does not lean: the floor of a hollow would climb to its back wall)
	inner = mid + ray * np.maximum(1 - bevel * foot * lip / long_, 0.3)
	if (np.cross(np.c_[inner, 0 * long_], np.c_[np.roll(inner, -1, 0), 0 * long_])[:, 2]).sum() < 0:
		line, ray, long_, inner = line[::-1], ray[::-1], long_[::-1], inner[::-1]
	turn = np.arctan2(ray[:, 1], ray[:, 0])
	order = np.argsort(turn)
	reach = lambda q: np.interp(np.arctan2(q[:, 1] - mid[1], q[:, 0] - mid[0]), turn[order], np.linalg.norm(inner - mid, axis=1)[order], period=2 * math.pi)
	lo, hi = inner.min(0), inner.max(0)
	zs = (row if row is not None else mid[1]) + 0.87 * cell * np.arange(-200, 201)
	zs = zs[(zs > lo[1]) & (zs < hi[1])]
	some = [np.c_[np.arange(lo[0], hi[0], cell) + (i % 2) * cell / 2, np.full(len(np.arange(lo[0], hi[0], cell)), z)] for i, z in enumerate(zs)]
	grid = np.concatenate(some) if some else np.zeros((0, 2))
	if len(grid):		# (no star of needles round its middle: a skin moved on such triangles is a fan of folds)
		grid = grid[np.linalg.norm(grid - mid, axis=1) < reach(grid) - 0.45 * cell]
	xy, _, faces, *_ = delaunay_2d_cdt([tuple(q) for q in np.concatenate((inner, grid))], [], [list(range(n))], 1, 1e-6)
	xy, faces = np.array([tuple(q) for q in xy]), np.array([f for f in faces if len(f) == 3])
	if len(xy) < n or not np.allclose(xy[:n], inner, atol=1e-4) or len(xy) > n + len(grid) or not len(faces):
		# (its lip leaned in until it crossed itself: no lean; its own corners crossed: eased, a little more each time)
		if tries > 8:
			raise ValueError("an outline that crosses itself")
		return dish(line if tries < 1 else 0.5 * line + 0.25 * (np.roll(line, 1, 0) + np.roll(line, -1, 0)), depth, co, no, air, 0.0, cell, row, tries + 1)
	r = np.clip(np.linalg.norm(xy - mid, axis=1) / np.maximum(reach(xy), 1e-6), 0, 1)
	back = put(xy, np.maximum(depth(xy, r), -0.8 * air))
	brim, i, j, m = put(line + ray / long_ * air * bevel, np.full(n, -air)), np.arange(n), (np.arange(n) + 1) % n, len(xy)
	rows = max(1, int(math.ceil((float(lip.max()) + air) / max(0.8 * cell, 0.12))))		# (its lip in rows: long needles from the back to the air came out of the weather fluted, like a curtain)
	rings = [back[:n] + (brim - back[:n]) * (one / rows) for one in range(1, rows + 1)]
	at = np.concatenate((back, *rings, put(mid[None], [-air])))
	p = xy[faces]
	faces = np.where((np.cross(np.c_[p[:, 1] - p[:, 0], 0 * p[:, 0, 0]], np.c_[p[:, 2] - p[:, 0], 0 * p[:, 0, 0]])[:, 2] < 0)[:, None], faces[:, ::-1], faces)
	tri, low = [faces], 0
	for one in range(rows):
		up = m + one * n
		tri += [np.stack((low + j, low + i, up + i), 1), np.stack((low + j, up + i, up + j), 1)]
		low = up
	tri = np.concatenate(tri + [np.stack((low + j, low + i, np.full(n, m + rows * n)), 1)])
	return at, closed_out(at, tri)


def chorded(p, half, seed, rough, jogs, chord=(0.07, 0.55)):
	"""An outline (n x 2, closed, dense) broken as rock breaks: short straight runs between corners that stay corners, unequal (a rock's shells say "chord": from and to, in its half width, 0.07 to 0.55 unsaid; 0.3 to 1.0 gives long straight runs and a handful of corners, shorter ones on a small shell are torn paper), each corner off the curve by rough, and here and there a jog: the line leaves square, by a hand to a metre, and goes on beside itself. A lip drawn by a wave is the hem of a cloth."""
	rng, q = np.random.default_rng([seed % 1000003, 9]), np.r_[p, p[:1]]
	far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
	out_ = K.unit(np.roll(p, 1, 0) - np.roll(p, -1, 0))[:, ::-1] * (1, -1)
	out_ = -out_ if (out_ * (p - p.mean(0))).sum() < 0 else out_
	out_ = np.r_[out_, out_[:1]]
	at = lambda t: np.array([np.interp(t, far, q[:, a]) for a in (0, 1)])
	way = lambda t: K.unit(np.array([np.interp(t, far, out_[:, a]) for a in (0, 1)]))
	t, off, knots, just = 0.0, 0.0, [], False
	while t < far[-1] - 0.05 * half:
		knots.append(at(t) + way(t) * (off + rng.normal(0, rough) * half))
		just = rng.random() < jogs and not just		# (two on end are a button on the lip)
		if just:
			step_ = rng.choice((-1, 1)) * rng.uniform(0.06, 0.16) * half
			step_ = -step_ if abs(off + step_) > 0.2 * half else step_
			knots.append(at(t + 0.03 * half) + way(t) * (off + step_ + rng.normal(0, 0.3 * rough) * half))
			off, t = off + step_, t + 0.03 * half
		t += half * chord[0] * (chord[1] / chord[0]) ** rng.random()
		off *= 0.75
	knots = np.array(knots)
	return knots


def arch_line(half, rise, leg, seed, skew=0.0, square=2.2, rough=0.03, narrow=0.9, gap=0.5, jogs=0.25, chord=(0.07, 0.55)):
	"""The outline of what let go: an arch on two legs, in chords (chorded), its foot a shallow bow."""
	t = np.linspace(0, math.pi, 60)
	x, z = half * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / square), rise * np.abs(np.sin(t)) ** (2 / square)
	s = np.linspace(0, 1, 12)[:-1]
	low = np.linspace(-half * narrow, half * narrow, 16)[1:-1]
	p = np.concatenate((np.c_[half * (narrow + (1 - narrow) * s), leg * (s - 1)], np.c_[x, z], np.c_[-half * (1 - (1 - narrow) * (s + s[1])), -leg * (s + s[1])], np.c_[low, -leg - 0.12 * half * (1 - (low / (half * narrow)) ** 2)]))
	p[:, 0] += skew * p[:, 1]
	k = chorded(p, half, seed, rough, jogs, chord)
	out = []
	for a, b in zip(k, np.roll(k, -1, 0)):		# (its corners kept, its runs divided)
		n = max(1, int(math.ceil(np.linalg.norm(b - a) / gap)))
		out.append(a + (b - a) * (np.arange(n) / n)[:, None])
	return np.concatenate(out)


# ---------------------------------------------------------------- what peels off

FAMILY_OVER_M = [11.0, 13.5, 17.0]		# (how wide a scar is at least to hold two arches, three, four: two in 9.5 m were a star of splinters at its crown)


def shell_family(rng, k, half, seed, many=None):
	"""One place that peels: the shells that left it, the widest and the shallowest first, each inside the last. [(outline, depth, lip's lean, fresh)] in the face's own metres, the crown of the widest at height 0. Each is a step as high as its slab was thick, its back near flat: "lip": how much its edge leans in for a metre of it (0: square to the face)."""
	if many and k.get("family"):
		held = sum(2 * half >= m for m in k["family"].get("over_m", FAMILY_OVER_M)) + 1
		if many > held:
			tell("too many arches for so narrow a scar:", {"wide_m": round(2 * half, 1), "asked": many, "cut": held})
			many = held
		return ordered(rng, {**k, **k["family"]}, half, seed, many)
	said, many = bool(many), many or 1 + min(int(rng.poisson(k["nested"])), 4)
	many = many if said or 2 * half >= k.get("nested_over_m", 0.0) else 1
	rise, leg = half * rng.uniform(*k["rise"]), half * rng.uniform(*k["legs"])
	total = float(np.clip(2 * half * rng.uniform(*k["thick"]), *k["thick_m"]))
	share = np.cumsum(rng.uniform(0.35, 1.0, many) ** (0.4 if said else 1.5))
	share = share / share[-1]
	skew, runs, young = rng.normal(0, 0.10), rng.choice((-1, 1)) * (rng.random() < k["runs_out"]) * (not said), rng.random() < k["young"]
	x, z, f, out = 0.0, -rise, 1.0, []
	for i in range(many):
		s, r_, l_ = half * f, rise * f, leg * (0.45 + 0.55 * f)
		t, thin, own = total * share[i], rng.uniform(0.3, 0.7), seed + 11 * i
		line = arch_line(s, r_, l_, own, skew + rng.normal(0, 0.03), rng.uniform(1.9, 2.8), k["rough"], 0.9, float(np.clip(half / 12, 0.2, 0.5)), k.get("jogs", 0.25), k.get("chord", (0.07, 0.55))) + (x, z)
		tip = rng.normal(0, 0.10, 2) * t / s		# (its back is a plane of its own, a little aslant)
		def depth(q, r, s=s, l_=l_, r_=r_, t=t, thin=thin, own=own, x=x, z=z, tip=tip):
			up = np.clip((q[:, 1] - z + l_) / (thin * (l_ + r_)), 0, 1)
			d = t * (up * (2 - up)) * (1 + 0.10 * (1 - r * r)) + (q - (x, z)) @ tip - 0.06 * (1 - up)
			d = d * (1 - 0.95 * step(0.0, 1.0, runs * (q[:, 0] - x) / s)) if runs else d
			return d + 0.10 * t * noise3(np.c_[q, np.full(len(q), 5.0 * i)], 0.7 * s, own + 3, 2) * (1 - 0.6 * r)
		out.append((line, depth, rng.uniform(*k.get("lip", (0.0, 0.15))), (rng.uniform(0.55, 0.9) if young and i == many - 1 else rng.uniform(0.0, 0.15))))
		x, z, f = x + rng.uniform(-0.12, 0.12) * s, z - rng.uniform(0.0, 0.10) * s, f * (rng.uniform(0.66, 0.78) if said else rng.uniform(0.55, 0.85))
	return out


def ordered(rng, k, half, seed, many):
	"""ONE SCAR A WALL IS KNOWN BY, asked for by a mass ("shells_at"), in the terms of shell_family: arches one inside the other, each a clear step, all on one foot. What makes them read from 60 m: the crowns stand well apart (dealt as the others are, three crowns stood within a metre and a half and were a pile of lips), the legs keep their step to the foot, the backs are flat. "family": {"step_m": how much deeper each is than the last, from and to; "inside": how wide each is, a share of the last; "drop": how far each crown is under the last, a share of half the widest; "rise", "legs": of half the widest; "legs_m": the legs in metres, said by the mass, over "legs"; "aside": how far the inner ones stand to one side, a share of the room they have; "chord", "jogs", "rough", "lip": as in shells; "calm": how much a back swells, a share of its step}."""
	rise, side = half * rng.uniform(*k["rise"]), rng.choice((-1, 1)) * k["aside"]
	foot = -rise - (k["legs_m"] if k.get("legs_m") else half * rng.uniform(*k["legs"]))
	s, x, crown, t, out = half, 0.0, 0.0, 0.0, []
	for i in range(many):
		own, r_ = seed + 11 * i, rise * s / half
		z = crown - r_
		if z - foot < 0.1 * half:
			break
		was, t = t, t + rng.uniform(*k["step_m"])
		line = arch_line(s, r_, z - foot, own, 0.0, rng.uniform(1.9, 2.3), k["rough"], 0.97, float(np.clip(half / 12, 0.2, 0.5)), k["jogs"], k["chord"]) + (x, z)
		tip = rng.normal(0, 0.04, 2) * (t - was) / s
		def depth(q, r, t=t, was=was, own=own, x=x, z=z, tip=tip):
			return t + (q - (x, z)) @ tip + k["calm"] * (t - was) * 2 * noise3(np.c_[q, np.full(len(q), 5.0)], 0.7 * half, own + 3, 2) * (1 - 0.6 * r)
		out.append((line, depth, rng.uniform(*k.get("lip", (0.0, 0.1))), 0.6 if i == many - 1 else 0.3))
		less = s * (1 - rng.uniform(*k["inside"]))
		s, x, crown = s - less, x + side * less, crown - half * rng.uniform(*k["drop"])
	return out


TAPER = 0.4		# (where one storey goes on from another, each skin goes on past the join by PASS_M, the very same skin, then leans in behind the other's by this for a metre: leaning from the join itself, the two met in a groove that was seen at 60 m, and leaning from a level, in a ruled line)
PASS_M = 1.1


def shells(p, c, n, a, b, co, no, ends=(None, None)):
	"""What peeled off one face, from joint to joint (a, b: metres along the wall; co, no: its plane; ends: the heights where another storey of the bed goes on, over and under): [(points, triangles, fresh)]. Dealt over the whole bed, by its lengths: a piece takes those that reach it."""
	k, out = {**c["breaks"]["shells"], **p.get("shells", {})}, []
	top, from_, w = top_of(p), p.get("ladder_from_m", 0.0), b - a
	some = []		# (which draw, along, the height of its crown, half its width, how many one in the other)
	for j in range(max(0, int((from_ - 70) // WINDOW_M)), int((from_ + p["high_m"] + c["foot_m"]) // WINDOW_M) + 1):
		for one in range(int(drawn(p, n, j, 7).poisson(k["per_100m2"] * w * WINDOW_M / 100))):
			own = drawn(p, n, j, 8, one)
			down, x = (j + own.random()) * WINDOW_M, a + w * own.uniform(-0.05, 1.05)
			half = 0.5 * min(k["span_m"][0] * (k["span_m"][1] / k["span_m"][0]) ** own.random(), 2.0 * w)
			if own.random() < k["to_joint"]:		# (it let go from a joint: that side stops there, square)
				x = (a if own.random() < 0.5 else b) + own.uniform(-0.6, 0.6) * half
			some.append((own, 100 * j + 10 * one, x, top - max(down, k["under_m"]), half, None, False))
	said = []
	for i, q in enumerate(p.get("shells_at", ())):		# (said one by one: [along, its crown in metres under the bed's head, wide, how many, "comb" when it has honeycomb, and its own words of "family"])
		if a < q[0] < b:
			said.append((drawn(p, n, i, 9), 90000 + 10 * i, q[0], top - q[1], q[2] / 2, q[3], "comb" in q))
	if k.get("apart"):		# (a scar beside a scar beside a scar is a pile: of those the bed deals, one that comes too near another is not cut)
		free = []
		for q in some:
			if all(math.hypot(q[2] - o[2], q[3] - q[4] - o[3] + o[4]) > k["apart"] * (q[4] + o[4]) for o in said + free):
				free.append(q)
		some = free
	for own, number, x, z, half, many, comb in some + said:
			y = co[1] - (no[0] * (x - co[0]) + no[2] * (z - co[2])) / no[1]
			last = None
			for line, depth, bevel, fresh in shell_family(own, {**k, "family": {**k["family"], **next((w for w in p["shells_at"][(number - 90000) // 10] if isinstance(w, dict)), {})}} if many and k.get("family") else k, half, bed_of(p) + 1000 * n + number, many):
				if z < -c["foot_m"] or z + line[:, 1].min() > p["high_m"] + 1:
					continue
				over, under = ends
				deep = lambda q, r, depth=depth: depth(q, r) + TAPER * ((np.clip(z + q[:, 1] - over - PASS_M, 0, 1.2) if over is not None else 0) + (np.clip(under - PASS_M - z - q[:, 1], 0, 1.2) if under is not None else 0)) * (depth(q, r) > 0)
				reach = z + line[:, 1].min(), z + line[:, 1].max()
				row = next((e - z for e in (over + PASS_M if over is not None else None, under - PASS_M if under is not None else None) if e is not None and reach[0] < e < reach[1]), None)
				out.append((*dish(line, deep, np.array((x, y, z)), no, 2.5, bevel, float(np.clip(half / 12, 0.25, 0.55)), row), fresh))
				last = line, deep, np.array((x, y, z))
			if k.get("comb") and last and (comb or own.random() < k["comb"]["share"]) and half > 1.2 and -0.5 < z - half < k["comb"].get("low_m", 8.0) and not p.get("on_bed"):
				line, deep, at = last
				u = K.unit(np.cross((0, 0, 1.0), no))
				got = cups(own, k["comb"], line, deep, lambda q, d: at + q[:, :1] * u + q[:, 1:] * np.cross(no, u) - np.reshape(d, (-1, 1)) * no)
				out += [(*got, 0.1)] if got else []
	return out


def cups(own, k, line, depth, put):
	"""HONEYCOMB under the lip of a scar ("comb": {"share": of the scars that have it, "patch_m": how wide the patch is, "cup_m": the smallest and the largest hole}): round holes side by side, the large ones in the middle, thin walls between them. One cutter, or None. put(points on the face, how deep): where that is."""
	lo, hi = line.min(0), line.max(0)
	wide = min(own.uniform(*k["patch_m"]), 0.6 * (hi[0] - lo[0]))
	mid = np.array(((lo[0] + hi[0]) / 2 + own.uniform(-0.2, 0.2) * (hi[0] - lo[0]), hi[1] - 0.18 * (hi[1] - lo[1]) - 0.3 * wide))
	import bmesh
	bm = bmesh.new()
	bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
	bm.verts.ensure_lookup_table()
	ball, tri = np.array([v.co for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
	bm.free()
	had, out, base = [], [], []
	for turn in range(900):
		q = mid + own.normal(0, 1, 2) * (0.24 * wide, 0.13 * wide)
		far = np.linalg.norm((q - mid) / (0.5 * wide, 0.27 * wide))
		r = k["cup_m"][1] / 2 * own.uniform(0.35, 1.0) * (1.15 - 0.8 * min(far, 1.0))
		if far < 1 and r > k["cup_m"][0] / 2 and all(np.linalg.norm(q - a) > 1.12 * (r + b) for a, b in had):
			had.append((q, r))
	for n, (q, r) in enumerate(had):
		at = put(q[None], depth(q[None], np.array([0.5])) + 0.25 * r)[0]
		out.append(at + ball * r * own.uniform(0.85, 1.15, 3) * (1, 1.25, 1))
		base.append(tri + n * len(ball))
	return (np.concatenate(out), np.concatenate(base)) if len(had) > 5 else None


def flake(p, g, s, k, rng, seed, corner=False):
	"""The kind "shell" of a round: a scale a metre or so across, off an even face, or off an arris (corner), deeper. (points, triangles), or None where the rock lies flat."""
	if abs(g[2]) > 0.75:
		return None
	half = 0.5 * s
	q = {**k["shells"], "nested": 0.3, "legs": [0.1, 0.9], "rise": [0.5, 1.1], "runs_out": 1.0, "rough": 0.09, **({"thick": k["shells"].get("corner", [0.1, 0.22]), "thick_m": [0.02, 0.8]} if corner else {"thick": k["shells"].get("scale", [0.012, 0.04]), "thick_m": [0.01, 0.3]})}
	line, depth, bevel, _ = shell_family(rng, q, half, seed)[-1]
	line, off = line - line.mean(0), line.mean(0)
	deep = lambda xy, r: depth(xy + off, r)
	return dish(line, deep, p, g, 0.25 + 0.3 * s, bevel, max(0.1, s / 14))


def stepped(v, f, look, whose, tree, r, k, rng, p):
	"""STEPPED SCALES, the kind "stepped" of a round: plates as thick as a hand that broke off an even face one inside the other. Each has a true step along its lip, sharp and in uneven chords, runs into a joint or an arris on one side when there is one in reach, and dies out below, back to the face, or goes down into the ground. They stand in groups, low on the wall and beside its joints; the stone between them is calm. For any maker: they are told from the face as it stands (tree: the draft's blocks, their beds and scars gone), never from a plane it was made of.
	"per_100m2": groups on 100 m2 of the foot, "size_m": how wide the first plate is, from and to, "tall": how tall, in its width, "thick_m": each plate, "many": how many one in the other, from and to, "low_m": the height the foot goes to, "high": what of it is struck higher up, a share. v, f: every block's skin, whose: a triangle's block."""
	from mathutils import Vector
	n, big = K.faces_of(v, f)
	mid = v[f].mean(1)
	low = 0.0 if p.get("on_bed") else 1 - step(0.6 * r["low_m"], r["low_m"], mid[:, 2])
	can = big * (look[f].min(1) > 0.3) * (np.abs(n[:, 2]) < 0.4) * (n[:, 1] < -0.3) * (mid[:, 2] > 0.1) * (r["high"] + (1 - r["high"]) * low)
	want, out, had = int(rng.poisson(r["per_100m2"] * can.sum() / 100)), [], []
	if not want:
		return out
	for i in rng.choice(len(f), 14 * want + 60, p=can / can.sum()):
		if len(had) >= want:
			break
		own = np.random.default_rng(int(rng.integers(1, 2 ** 31)))
		at, g = mid[i], K.unit(n[i])
		u = K.unit(np.cross((0.0, 0.0, 1.0), g))
		w_ = np.cross(g, u)
		def in_(x, z):		# (how far in the rock stands there; 9: nowhere near)
			hit = tree.ray_cast(Vector(at + x * u + z * w_ + 0.9 * g), Vector(-g), 2.4)
			return 9.0 if hit[0] is None else hit[3] - 0.9
		wide = r["size_m"][0] * (r["size_m"][1] / r["size_m"][0]) ** own.random()
		tall = float(np.clip(wide * own.uniform(*r["tall"]), 0.45, 3.0))
		side, joint, was = own.choice((-1, 1)), None, in_(0, 0)
		for way in (side, -side):
			last = was
			for d in np.arange(0.2, 1.2 * wide, 0.15):
				one = in_(way * d, 0.0)
				if abs(one - last) > 0.2:
					side, joint = way, d - 0.05
					break
				last = one
			if joint:
				break
		foot = at[2] < 0.7 * r["low_m"] and not p.get("on_bed")
		if joint is None and (not foot or at[2] - 0.5 * tall >= 0.9) or any(np.linalg.norm(at - a) < 0.55 * (wide + b) for a, b in had) or any(abs(at[2] - z) < tall / 2 + 0.7 for z in k.get("joins", ())):
			continue		# (with no joint beside it and no ground under it, it is an eye in the face)
		top, sole = 0.5 * tall, -0.5 * tall
		buried = foot and at[2] + sole < 0.9
		sole = -at[2] - 0.5 if buried else sole
		x_of = (lambda s: side * (joint - s)) if joint else (lambda s: side * (0.5 * wide - s))
		s_, z_ = (q.ravel() for q in np.meshgrid(np.linspace(0.12, 0.95 * wide, 7), np.linspace(max(sole, 0.15 - at[2]), top, 6)))
		d_ = np.array([in_(x_of(a), b) for a, b in zip(s_, z_)])
		good = np.abs(d_ - np.median(d_)) < 0.3
		if good.mean() < 0.7:		# (no even face: it broke there before)
			continue
		plane = np.linalg.lstsq(np.c_[np.ones(good.sum()), x_of(s_)[good], z_[good]], d_[good], rcond=None)[0]
		s0, s1, deep, young, made = -0.4 if joint else 0.0, wide, 0.0, own.random() >= r["old"], 0
		for number in range(int(own.integers(r["many"][0], r["many"][1] + 1))):
			if s1 - s0 < 0.35 or top - sole < 0.3:
				break
			deep += own.uniform(*r["thick_m"])
			s, lip, h = [s0], [top + own.uniform(-0.1, 0.05) * tall], top - sole
			fall = own.uniform(0.25, 0.75) * min(h, 1.6 * tall)
			while s[-1] < s1 - 0.12:		# (its lip: straight runs between corners, some of them square; lower the farther from the joint it goes)
				a = min(s[-1] + own.uniform(0.18, 0.75) * min(1.0, 0.5 * wide), s1)
				b = top - fall * ((a - s0) / (s1 - s0)) ** 1.6 + own.uniform(-0.12, 0.12) * min(h, tall)
				if own.random() < 0.4 and a < s1:
					s.append(a - own.uniform(0.02, 0.06)), lip.append(lip[-1] + own.uniform(-0.05, 0.05))
				s.append(a), lip.append(b)
			end = np.array([(s1 - (s1 - s0) * own.uniform(0.0, 0.16) * (j > 0) - 0.3 * (s1 - s0) * j / 4 * own.uniform(0.5, 1.2), lip[-1] + (sole - lip[-1]) * j / 4) for j in range(1, 5)])
			line = np.concatenate((np.c_[s, lip], end, [(s0, sole)]))
			line = np.concatenate([a + (b - a) * (np.arange(m) / m)[:, None] for a, b in zip(line, np.roll(line, -1, 0)) for m in (max(1, int(math.ceil(np.linalg.norm(b - a) / 0.22))),)])
			line[:, 0] = x_of(line[:, 0])
			order = np.argsort(x_of(np.array(s)))
			def depth(q, r_, deep=deep, xs=x_of(np.array(s))[order], ls=np.array(lip)[order], number=number):
				down = np.clip((np.interp(q[:, 0], xs, ls) - q[:, 1]) / (0.9 * h), 0, 1)
				fade = 0.0 if buried else (deep + 0.1) * down ** 2.4
				return plane[0] + plane[1] * q[:, 0] + plane[2] * q[:, 1] + deep - fade + 0.02 * noise3(np.c_[q, 0 * q[:, 0] + 3.0 * number], 0.6, k["seed"] + len(had), 2)
			try:
				a, t = dish(line, depth, at, g, 0.6, own.uniform(0.0, 0.1), 0.3)
			except ValueError:
				continue
			out.append({"at": a, "tri": t, "big": 0.6, "g": g, "lay": w_, "warp": 0.1, "creased": 0.12, "fine": 0.06, "age": not (young and number), "kind": "plate", "only": int(whose[i])})
			made += 1
			s0 = s0 if joint and own.random() < 0.7 else s0 + (s1 - s0) * own.uniform(0.1, 0.3)
			s1, top = s0 + (s1 - s0) * own.uniform(0.5, 0.85), top - own.uniform(0.12, 0.35) * min(h, tall)
		if made:
			had.append((at, wide))
	tell("stepped scales:", {"groups": len(had), "plates": len(out), "asked": want, "at": [a.round(1).tolist() for a, _ in had]})
	return out


# ---------------------------------------------------------------- the masses of one bed

def joined(p, n, down):
	"""Where one storey ends on another in one bed, column by column: metres under the lower one's head."""
	return float(drawn(p, n, round(down * 10), 3).uniform(0.0, 1.4))


def readable(at, tri):
	"""A block the solver can read. It was left with corners a hair apart by the scars taken out of it: whole to the count of its edges, open to the solver, which then refused every cutter after. They are made one corner, and the slivers between them go."""
	def reads(v, f):
		mid, big = (v.min(0) + v.max(0)) / 2, np.ptp(v, axis=0)
		tool = K.solid([(mid + s * big * np.eye(3)[a] * 0.6, s * np.eye(3)[a]) for a in range(3) for s in (-1, 1)], mid, float(big.max()) * 4)
		half = tool[0] + (0.5 * big[0], 0, 0)
		return K.whole(f, len(v)) and len(K.taken(v, f, [(half, tool[1])], (np.zeros(len(f), np.int32), [1]))[1]) > 3 and abs(m3_of(*K.taken(v, f, [(half, tool[1])], (np.zeros(len(f), np.int32), [1]))[:2]) - m3_of(v, f)) > 1e-3
	if reads(at, tri):
		return at, tri
	for near, by in ((n, b) for n in (1e-4, 1e-3, 5e-3, 2e-2) for b in (0.0, 0.5)):
		_, first_, of = np.unique(np.floor(at / near + by).astype(np.int64), axis=0, return_index=True, return_inverse=True)
		to = first_[of.ravel()]
		f = to[tri]
		f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
		key = np.sort(f, 1)
		_, of, many = np.unique(key, axis=0, return_inverse=True, return_counts=True)
		f = f[many[of.ravel()] == 1]		# (two faces back to back)
		v, f = R.compact(at, f)
		if len(f) > 3 and reads(v, f):
			tell("corners made one so that the solver reads the block, metres:", near)
			return v, f
	tell("a block no solver reads:", {"whole": K.whole(tri, len(at)), "corners": len(at), "m3": round(float(m3_of(at, tri)), 1)})
	return at, tri


CRUMB_M3 = 0.02		# (under it a cutter is not asked: it grazes. A block with no more than that left is gone)


def lessened(at, tri, some):
	"""A block less these cutters [(number, (points, triangles))], one after another, each asked whether it took what it should: all in one, the engine of the cuts gave a block back whole in silence for one it could not read. NOTHING LEFT IS AN ANSWER: a slab leaning on the face before a hollow stands wholly in what the hollow takes. The block comes back with no triangle and who called lets it go; told as "took nothing", it stopped the cutter after it (small), or stayed in the air of the hollow (large)."""
	from mathutils import Vector
	from mathutils.bvhtree import BVHTree
	cut, luck = np.zeros(len(tri), np.int32), np.random.default_rng(5)
	at, tri = readable(at, tri)
	cut = np.zeros(len(tri), np.int32)
	def inside(tree, p):
		hit = tree.ray_cast(Vector(p), Vector((0.31, 0.17, 0.93)))
		return hit[0] is not None and hit[1].dot(Vector((0.31, 0.17, 0.93))) > 0
	for number, (v, f) in some:
		lo, hi = np.maximum(v.min(0), at.min(0)), np.minimum(v.max(0), at.max(0))
		if (hi <= lo).any():
			continue
		block, tool, p = BVHTree.FromPolygons(at.tolist(), tri.tolist()), BVHTree.FromPolygons(v.tolist(), f.tolist()), luck.uniform(lo, hi, (700, 3))
		want, was = np.mean([inside(tool, q) and inside(block, q) for q in p]) * np.prod(hi - lo), m3_of(at, tri)
		if want < CRUMB_M3:		# (it only grazes the block)
			continue
		for turn in range(4):
			got = K.taken(at, tri, [(v + luck.normal(0, 0.004, 3) * (turn > 0), f)], (cut, [number]), "MANIFOLD" if turn < 2 else "EXACT")		# (a block the fast solver calls open refuses every cutter after it, in silence: the right half of a shelter stayed whole rock)
			left = was - m3_of(got[0], got[1]) if len(got[1]) > 3 else was
			if left > 0.4 * want - 0.3 and K.whole(got[1], len(got[0])) and left < 3 * want + 3:
				if len(got[1]) < 4 or was - left < CRUMB_M3:
					return at[:0], tri[:0], cut[:0]
				at, tri, cut = got[0].astype(np.float64), got[1], got[2]
				break
		else:
			tell("a cutter that took nothing is left out:", {"number": number, "asked_m3": round(float(want), 1), "took_m3": round(left, 1), "closed": K.whole(f, len(v))})
	return at, tri, cut


def bowed(p, k, at):
	"""The wall's own bend, one field for the whole bed: its faces swell and go back by "swell_m" [[how much, over how many metres]], its joints wander by "wander_m" [how much, over how many metres], its two ends stay where the width says. It moves the body, not the skin: an edge goes with its two faces."""
	q, s0, at = at - (0, 0, top_of(p)), bed_of(p), at.copy()
	q = q * (1, 0.25, 1)
	for n, (much, wide) in enumerate(k["swell_m"]):
		at[:, 1] += much * 2 * noise3(q * (1, 1, 0.6), wide, s0 + 31 + n, 2)
	much, wide = k["wander_m"]
	at[:, 0] += much * 2 * noise3(q * (0.3, 1, 1), wide, s0 + 38, 3) * (1 - step(0.55, 0.95, np.abs(at[:, 0]) / (0.5 * p["wide_m"])))
	return at


def plan_of(p, k):
	"""The wall's plan: its prisms, [wide, how far in (below 0: in front), metres of the head gone, {"yaw", "left", "right": [degrees a flank turns, how far in along the face it begins, a share of the width]}]. A mass says them ("cols"), or the rock deals them ("prisms"):
	wide_m: from joint to joint, from and to (unequal: as many narrow as wide); step_m: how much deeper or nearer each stands than the one beside it (1 to 8 m: under 1 the wall is one slab, scored); out_m: the nearest and the farthest; yaw_deg: how far a face looks aside; flanks: how often a side shows a second face, flank_deg: how far that turns, in: where it begins; chimney: how many joints stand open, chimney_m: how wide, chimney_in_m: how deep; gone_m: what the heads have lost, one drawn."""
	if p.get("cols"):
		return [[*q[:3], next((x for x in q if isinstance(x, dict)), {})] for q in p["cols"]]
	q, rng, left, out = {**k["prisms"], **p.get("prisms", {})}, drawn(p, 70), p["wide_m"], []
	y, way = rng.uniform(-0.3, 0.3) * q["step_m"][0], rng.choice((-1, 1))
	def flank():
		return [rng.uniform(*q["flank_deg"]), rng.uniform(*q["in"])] if rng.random() < q["flanks"] else None
	while left > 0:
		w = q["wide_m"][0] * (q["wide_m"][1] / q["wide_m"][0]) ** rng.random()
		w = left if left - w < 1.2 * q["wide_m"][0] else w
		out.append([w, y, float(rng.choice(q["gone_m"])), {"yaw": rng.uniform(*q["yaw_deg"]) * rng.choice((-1, 1)), "left": None, "right": None}])
		left -= w
		if left > 3.0 and rng.random() < q["chimney"]:
			w = rng.uniform(*q["chimney_m"])
			out.append([w, y + rng.uniform(*q["chimney_in_m"]), 0.0, {}])
			left -= w
		way = -way if rng.random() < 0.8 else way
		step_ = q["step_m"][0] * (q["step_m"][1] / q["step_m"][0]) ** rng.random()
		way = -way if not q["out_m"][0] <= y + way * step_ <= q["out_m"][1] else way
		y = float(np.clip(y + way * step_, *q["out_m"]))
	for a, b in zip([None] + out, out + [None]):		# (it is the one in front that shows a flank: both turned away from their joint, two prisms are two towers)
		if a and (not b or a[1] < b[1] - 0.5):
			a[3]["right"] = flank()
		if b and (not a or b[1] < a[1] - 0.5):
			b[3]["left"] = flank()
	return out


def dealt_apart(p, k, cols):
	"""THE JOINTS OF ONE BED STAND AT NO EVEN DISTANCE, whoever drew them: by hand or by chance prisms come out near one width (11 m, give or take 45%), and from 200 m their dark joints are a beat. "apart": {"power": the wide grow and the narrow shrink, the wall's width kept (1: as drawn), "least_m": under it a prism is a chimney, "shut": the share of the joints inside a wall that never opened: the two faces go on in one plane, a hair between them}.
	Not where a hollow, a stub or a scar has its place said along the wall. The storeys of one bed draw the same."""
	q = {**k.get("apart", {}), **p.get("apart", {})}
	if not q or p.get("hollows") or p.get("stubs_at") or p.get("shells_at"):
		return cols
	wide = np.array([c[0] for c in cols], float)
	new, some = wide.copy(), wide >= 3.0
	v = wide[some] ** q["power"]
	v *= wide[some].sum() / v.sum()
	least = q["least_m"] * drawn(p, 72).uniform(1.0, 1.6, len(v))		# (each its own: held at one number, two narrow ones side by side were twins)
	for _ in range(8):
		low = v < least
		if not low.any() or low.all():
			break
		v[low] = least[low]
		v[~low] *= (wide[some].sum() - v[low].sum()) / v[~low].sum()
	new[some] = v
	out = [[float(w), *c[1:3], dict(c[3])] for w, c in zip(new, cols)]
	rng = drawn(p, 71)
	for n in range(len(out) - 1):
		dice, step_ = rng.random(), float(rng.uniform(0.08, 0.3)) * rng.choice((-1, 1))
		if dice < q["shut"] and some[n] and some[n + 1]:		# (the narrow one comes into the plane of the wide one, never the wide one into a recess)
			a, b = (n, n + 1) if out[n][0] >= out[n + 1][0] else (n + 1, n)
			out[b][1], out[b][3] = out[a][1] + step_, {**out[b][3], "yaw": out[a][3].get("yaw", 0.0)}
			out[n][3]["right"] = out[n + 1][3]["left"] = None
	return out


SET_BACK_M = 0.4
LEDGES = {"run_m": [0.4, 3.0], "jog_m": [0.1, 0.8], "there": [0.4, 0.8], "stretch_m": [3.0, 9.0], "thins_m": 1.5, "lost": 0.15, "gone_m": [0.5, 1.8], "lone": 0.1, "over_m": 0.4, "swell": 0.4, "uneven": 0.3, "worn_m": [0.0, 0.35], "gape_m": [0.06, 0.2], "open": 0.35}


def loft(xs, y0, y1, back, z0, z1, row=0.3):
	"""A closed slab told station by station along the wall (xs, rising): its edge at its sole and at its head (y0, y1), its back, its sole and its head (z0, z1). Two stations a hand apart are a joint: the edge steps there."""
	n, m = len(xs), max(1, int(math.ceil(float(np.max(z1 - z0)) / row)))
	f = np.arange(m + 1) / m
	deep = np.array((0.12, 0.4, 1.0))
	mid = (y0 + y1) / 2
	ring = [np.c_[xs, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t] for t in f] + [np.c_[xs, y1 + (back - y1) * t, z1] for t in deep] + [np.c_[xs, y0 + (back - y0) * t, z0] for t in deep[::-1]]
	k, at = len(ring), np.stack(ring, 1).reshape(-1, 3)
	i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing="ij")
	a, b, c, d = i * k + j, i * k + (j + 1) % k, (i + 1) * k + j, (i + 1) * k + (j + 1) % k
	tri = [np.stack((a, c, b), -1).reshape(-1, 3), np.stack((b, c, d), -1).reshape(-1, 3)]
	at = np.concatenate((at, [(xs[e], mid[e] + 0.3 * (back[e] - mid[e]), (z0[e] + z1[e]) / 2) for e in (0, n - 1)]))
	j = np.arange(k)
	tri += [np.stack((np.full(k, n * k), j, (j + 1) % k), 1), np.stack((np.full(k, n * k + 1), (n - 1) * k + (j + 1) % k, (n - 1) * k + j), 1)]
	return at, closed_out(at, np.concatenate(tri))


def broken_edge(rng, k, x0, x1, shun=()):
	"""The joints of one thin bed between two places, unequal, none in line with those of the bed beside it (shun): [(from, to)]."""
	cuts = [x0]
	while cuts[-1] < x1:
		x = cuts[-1] + k["run_m"][0] * (k["run_m"][1] / k["run_m"][0]) ** rng.random()
		x += 0.3 if any(abs(x - q) < 0.2 for q in shun) else 0.0
		cuts.append(x)
	cuts = cuts[:1] + [x for x in cuts[1:] if x < x1 - 0.6 * k["run_m"][0]] + [x1]		# (its own start stays however short it is: an empty list stopped the run)
	return list(zip(cuts, cuts[1:]))


def beds_of(p, k, rows, way, face, xs, cols, back, name, scale):
	"""THIN BEDS over a wall ("cap") or under it ("base"): BROKEN LEDGES, never planks nor a moulding. rows: [from, to: metres under the head, or over the ground; how far its edge stands out over the face, below 0 back from it], and a dict when the row has words of its own. What breaks them ("ledges", each word a rock's, or a mass's; unsaid, LEDGES):
	run_m	metres of edge between two small joints, from and to: no straight edge is longer
	jog_m	how far the edge steps in or out at a joint, metres
	there	the share of the wall's length a bed of the base is on, one drawn a bed: it dies out into the face at both ends; a cap's top bed too: elsewhere it is worn away
	stretch_m	how long one length of such a bed is, metres; "thins_m": over how many metres it thins to its end
	lost, gone_m	the share of its runs whose block is gone, and how far back the edge is there
	lone, over_m	a cap's: the share of runs that stand out alone; the most a bed may stand out over the one under it, or over the face, metres
	swell	how much a bed swells and thins, a share of its thickness; "uneven": how much thicker or thinner the whole cap is from prism to prism, a share
	worn_m	what each slab of the top bed has lost of its thickness, metres
	open, gape_m	the share of the joints that gape, and how wide, metres (twice as deep)
	A row of the base with its edge back from the face is the weak bed between two: a recess cut into the wall. way: a level of these rows as a height; face(n, x, z): how far in the prism's face stands there and how much of a metre out counts along y; scale: a prism's share of the levels. [(row, prism, points, triangles, is it a recess)]"""
	out, W, order, was, edge_was = [], p["wide_m"], range(len(rows)), [], {}
	s0 = bed_of(p) + 700 + 50 * name
	thick = {}
	for q in rows:
		for z in q[:2]:
			thick[round(z, 3)] = min(thick.get(round(z, 3), 9.0), abs(q[1] - q[0]))
	def level(z, x, n):
		"""Where one bed gives way to the next: one line for the two, along the whole wall."""
		z_ = round(z, 3)
		return way(z, n) + k["swell"] * thick[z_] * 0.9 * noise3(np.c_[x, 0 * x, 0 * x + 9.7 * z_], 3.2, s0, 2) * (z_ > 0 or name == 0)
	for i in (order if name else reversed(order)):		# (from the lowest up: a bed of the cap is told by the one it lies on)
		a, b, forth, *more = rows[i]
		k_ = {**k, **(more[0] if more and isinstance(more[0], dict) else {})}
		rng, ends = drawn(p, i, 80 + name), []
		if name or i == 0:
			share = rng.uniform(*k_["there"])
			x = -W / 2 - rng.uniform(0, 1) * k_["stretch_m"][0]
			while x < W / 2:
				on = k_["stretch_m"][0] * (k_["stretch_m"][1] / k_["stretch_m"][0]) ** rng.random()
				ends.append((x, x + on))
				x += on * (1 + (1 - share) / share * rng.uniform(0.6, 1.4))
		else:
			ends, share = [(-W, W)], 1.0
		joints = []
		for n, col in enumerate(cols):
			if xs[n + 1] - xs[n] < 3.0 or col[1] >= 5.0:
				continue
			for e0, e1 in ends:
				ends_ = [0.06 - (min(0.14, SET_BACK_M / max(1, (len(rows) | 1) - 1)) * ((2 * i + 1 + side) % (len(rows) | 1)) if name == 0 else 0.0) for side in (0, 1)]		# (at a prism's side no two beds end in one plane; however many the rows, none ends farther back than that: six left a slit of 0.8 m, and the sky in it)
				x0, x1 = max(xs[n] - (0.6 if n == 0 else ends_[0]), e0), min(xs[n + 1] + (0.6 if n == len(cols) - 1 else ends_[1]), e1)
				if x1 - x0 < 1.0:
					continue
				runs, off, at_x, at_o, at_w, at_t = broken_edge(rng, k_, x0, x1, was), rng.normal(0, 0.3) * k_["jog_m"][1] * 0.5, [], [], [], []
				for r, (c0, c1) in enumerate(runs):
					step_ = rng.choice((-1, 1)) * k_["jog_m"][0] * (k_["jog_m"][1] / k_["jog_m"][0]) ** rng.random()
					off = off + (step_ if abs(off + step_) < 0.6 * k_["jog_m"][1] else -step_)
					o, turn, luck = forth + off, rng.normal(0, 0.07), rng.random()
					o = o - rng.uniform(*k_["gone_m"]) if luck < k_["lost"] else forth + abs(o - forth) + 0.5 * k_["over_m"] if name == 0 and luck > 1 - k_["lone"] else o
					if ends[0][0] > -W and ((r == 0 and c0 > xs[n] + 0.1) or (r == len(runs) - 1 and c1 < xs[n + 1] - 0.1)):		# (it dies out)
						o = min(o, forth * 0.4) if name else o - 0.4
					o = -abs(o) if name and forth < 0 else o
					m = max(2, int(math.ceil((c1 - c0) / 0.4)) + 1)
					x = np.linspace(c0 + (0.03 if r else 0.0), c1 - (0.03 if r < len(runs) - 1 else 0.0), m)
					oo = o + turn * (x - (c0 + c1) / 2)
					wear, lean = rng.uniform(*k_["worn_m"]), rng.uniform(-0.1, 0.35)
					if r and rng.random() < k_["open"]:
						g = rng.uniform(*k_["gape_m"])
						g = min(g, 0.2 * (c1 - c0))
						x = np.r_[c0 + 0.02, c0 + 0.02 + g, np.maximum(x, c0 + g + 0.05 + 0.001 * np.arange(m))]
						oo = np.r_[(o - 2 * g,) * 2, oo]
					at_x.append(x), at_o.append(oo), at_w.append(np.full(len(x), wear)), at_t.append(np.full(len(x), lean))
				joints += [q[1] for q in runs]
				x, o, wear, lean = (np.concatenate(q) for q in (at_x, at_o, at_w, at_t))
				z0, z1 = np.sort(np.stack((level(a, x, n), level(b, x, n))), 0)
				if name:		# (it thins to where it dies: cut square there, a recess was a slot made by a tool)
					dies = [np.abs(x - e) for e, is_ in ((x0, x0 > xs[n] + 0.1), (x1, x1 < xs[n + 1] - 0.1)) if is_]
					left = np.clip(np.min(dies, 0) / k_["thins_m"], 0.0, 1.0) if dies else np.ones(len(x))
					z0, z1 = z0 + (0.35 * (1 - left) * (z1 - z0) if forth < 0 else 0.0), z1 - (0.35 if forth < 0 else 0.6) * (1 - left) * (z1 - z0)
					o = o * (0.3 + 0.7 * left) if forth < 0 else o
				if name == 0 and i == 0:
					z1 = np.maximum(z1 - wear, z0 + 0.15)
				if not name or forth > 0 and a > 0:		# (it lies on the bed under it: no slab stands out over nothing)
					o = np.minimum(o, np.max([np.interp(x, *q, left=-9.0, right=-9.0) for q in edge_was.get((n, i + 1 if name == 0 else i - 1), [])] + [np.zeros(len(x))] * (name == 1 or i == len(rows) - 1) or [np.zeros(len(x))], 0) + k_["over_m"])
				if name and forth > 0:		# (a hand out or none: an edge in the wall's own plane is two blocks in one plane, seen as a stain)
					o = np.where(o < 0.1, -0.15, o)
				edge_was.setdefault((n, i), []).append((x, o))
				y, per = face(n, x, (z0 + z1) / 2)
				y_ = np.stack((y - (o + 0.0) * per, y - (o - np.abs(z1 - z0) * lean) * per))
				if name and forth < 0:		# (a recess: what is taken goes from before the face to its broken back)
					v, f = loft(x, -y_[0], -y_[1], -(y - 3.0), z0 - 0.01, z1 + 0.01)
					v = v * (1, -1, 1)
					f = closed_out(v, f)
				else:
					v, f = loft(x, *y_, np.full(len(x), back + 0.2 * (i % 3)) if name == 0 else y + 3.2 + 0.2 * (i % 3), z0 - (0.1 if name == 0 else 0.04), z1 + (0.0 if name == 0 else 0.02))
				out.append((i, n, v, f, bool(name and forth < 0)))
		was = joints
	return out


STUB_WIDE = 0.25		# (a stub's width, of its height, at least)


def stubs_of(p, k, xs, cols, bed):
	"""PRISMS THAT BROKE: shorter ones that stand against the wall, where the rest fell, their tops in rough steps. "stubs": {"per_10m": how many on ten metres of wall, "wide_m", "out_m": how far before the face behind it, "high": the head of each, a share of the bed's height ("bed_m": how high the whole bed is over its foot, asked of the upper storeys alone), "steps": how many its head broke in, "drop": how far they go down, in its width, "scar": how far up the paler face it left goes, a share of its own height, "scar_m": how deep that is}. A mass may say them one by one: "stubs_at": [[along, wide, out, high (share), yaw]]."""
	q, out, whole = {**k["stubs"], **p.get("stubs", {})}, [], bed
	rng, W = drawn(p, 77), p["wide_m"]
	some = p.get("stubs_at")
	if some is None:
		some, joints = [], [x for n, x in enumerate(xs[1:-1]) if min(cols[n][1], cols[n + 1][1]) < 5.0]
		for _ in range(int(rng.poisson(q["per_10m"] * W / 10))):		# (it stands in a corner between two prisms, on the side that is farther in)
			w = q["wide_m"][0] * (q["wide_m"][1] / q["wide_m"][0]) ** rng.random()
			if joints and rng.random() < 0.7:
				i = int(rng.integers(len(joints)))
				n = int(np.searchsorted(xs, joints[i] + 0.01))
				side = 1 if cols[min(n, len(cols) - 1)][1] > cols[n - 1][1] else -1
				x = joints[i] + side * w * rng.uniform(0.3, 0.5)
			else:
				x = rng.uniform(-0.45, 0.45) * W
			some.append([x, w, rng.uniform(*q["out_m"]), rng.uniform(*q["high"]), rng.uniform(-18, 18)])
	for x, w, forth, share, yaw in some:
		if w < STUB_WIDE * whole * share:		# (a prism 2 m wide and 37 tall is a plank leaned on the wall: it widens with its height, and where the wall has no room for that it is less tall)
			w = min(STUB_WIDE * whole * share, max(w, 0.3 * W))
			share = min(share, w / (STUB_WIDE * whole))
		x = float(np.clip(x, -W / 2 + w / 2 + 0.5, W / 2 - w / 2 - 0.5))
		if any(abs(x - o["x"]) < 0.42 * (w + o["w"]) for o in out):
			continue
		n = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(cols) - 1))
		n = n if xs[n + 1] - xs[n] > 3.0 else max(n - 1, 0)
		out.append({"x": x, "w": w, "n": n, "out": forth, "head": top_of(p) - whole * (1 - share), "high": whole * share, "yaw": yaw, "steps": int(rng.integers(q["steps"][0], q["steps"][1] + 1)), "drop": q["drop"], "scar": rng.uniform(*q["scar"]), "deep": rng.uniform(*q["scar_m"]), "seed": int(rng.integers(1, 99999))})
	return out


def tight_joint(own, k, x, z0, z1, at, tri, seed):
	"""A JOINT INSIDE A PRISM: a tight upright crack from the bed's head to its foot, its two arrises chipped. "splits": {"share": of the prisms that have one, "gape_m": how wide it is, "deep_m": how far in from the face as it stands there, shells gone, "chip_m": how wide a chip opens it, "chips_m": metres of it between two chips, "stops": the share that dies between a quarter and three quarters of the way down}. A closed wedge, its corners its own."""
	zs = [z0]
	while zs[-1] < z1:
		zs.append(zs[-1] + own.uniform(0.25, 1.0))
	zs = np.array(zs)
	mid = x + 0.10 * noise3(np.c_[zs * 0, zs * 0, zs], 5.0, seed, 2) + 0.03 * own.normal(0, 1, len(zs))
	gape, deep = own.uniform(*k["gape_m"]), own.uniform(*k["deep_m"])
	left, right = (gape / 2 + own.uniform(*k["chip_m"], len(zs)) * (own.random(len(zs)) < 0.6 / k["chips_m"]) for _ in range(2))
	from mathutils import Vector
	from mathutils.bvhtree import BVHTree
	tree = BVHTree.FromPolygons(at.tolist(), tri.tolist())
	hit = lambda x_, z: tree.ray_cast(Vector((x_, -60.0, z)), Vector((0, 1, 0)))[0]
	y = [hit(a, float(np.clip(z, at[:, 2].min() + 0.1, at[:, 2].max() - 0.1))) for a, z in zip(mid, zs)]
	known = np.array([q is not None for q in y])
	if known.sum() < 2:
		return None
	y = np.interp(zs, zs[known], [q.y for q in y if q is not None])
	chip = np.minimum(0.8 * np.maximum(left, right), 0.25)		# (a chip is about as deep as it is wide)
	wide = 1.0 + 0.5 / np.maximum(chip, 0.05)		# (its lips are told at the face, and go on before it as they were opening)
	rows = [np.c_[mid - left * wide, y - 0.5, zs], np.c_[mid - 0.4 * gape, y + chip, zs], np.c_[mid, y + chip + deep, zs], np.c_[mid + 0.4 * gape, y + chip, zs], np.c_[mid + right * wide, y - 0.5, zs]]
	at, n, m, tri = np.concatenate(rows), len(zs), len(rows), []
	for i in range(m):
		a, b = i * n + np.arange(n - 1), (i + 1) % m * n + np.arange(n - 1)
		tri += [np.stack((a, b, a + 1), 1), np.stack((b, b + 1, a + 1), 1)]
	for end, turn in ((0, 1), (n - 1, -1)):
		tri.append(np.array([(0 * n + end, (i + 1) * n + end, i * n + end)[::turn] for i in range(1, m - 1)]))
	return at, closed_out(at, np.concatenate(tri))


def cut_down(at, tri, some, fresh_, fresh, n):
	"""A block less these cutters, and how fresh each point is: what a cutter left by its own figure, the rest as it was."""
	some = [(i + 1, q) for i, q in enumerate(some) if (q[0].min(0) < at.max(0)).all() and (q[0].max(0) > at.min(0)).all()]
	if not some:
		return at, tri, fresh
	v, f, cut = lessened(at, tri, some)
	if not len(f):		# (all of it was in the hollow)
		return at[:0], tri[:0], fresh[:0]
	of = K.shells(v, f)
	big = np.bincount(of, minlength=int(of.max()) + 1)
	if len(big) > 1:		# (a crumb between two of them is no rock)
		keep = of == big.argmax()
		v, f2 = R.compact(v, f[keep])
		f, cut = f2, cut[keep]
	young = np.zeros(len(v))
	np.maximum.at(young, f.ravel(), np.repeat(np.array([0.0] + list(fresh_))[cut], 3))
	return v.astype(np.float64), f, np.maximum(young, K.told((v,), (at, tri, fresh[:, None]), 0) * (np.bincount(f.ravel(), np.repeat(cut > 0, 3), len(v)) == 0))


def one_bed(p, c):
	"""A wall of one thick bed: unequal tall prisms between a few upright joints, each at its own depth (plan_of), what peeled off them (shells), prisms that broke at their feet (stubs_of), thin beds over it and under it ("cap", "base": beds_of). Its planes stand where the bed's head says, whatever part of the bed this piece is.
	"ladder_from_m": how far under the bed's head this piece's own head is; "on_bed": it stands on more of the same bed, not on the ground; "bed_seed": what the storeys of one bed share (with wide_m and cols); "bed_m": how high the whole bed is. "shells", "cap", "base", "stubs": its own numbers. "hollows": see hollows."""
	import rock_steps as S
	from mathutils import Vector
	from mathutils.bvhtree import BVHTree
	k, D, W, out = {**c["masses"], **p.get("masses", {})}, p["high_m"], p["wide_m"], []
	from_, top, foot, holes = p.get("ladder_from_m", 0.0), top_of(p), c["foot_m"], p.get("hollows", [])
	deep = max([k["deep_m"]] + [q["deep_m"] + 6.0 for q in holes])
	if holes:
		c["breaks"]["behind_m"] = max(c["breaks"]["behind_m"], max(q["deep_m"] for q in holes) + 3.0)
	cols = dealt_apart(p, k, plan_of(p, k))
	wide = np.array([q[0] for q in cols], float)
	xs = np.r_[0, np.cumsum(wide * W / wide.sum())] - W / 2
	batter, lap = math.tan(math.radians(k["lean_deg"])), k["lap_m"]
	cap = p.get("cap", k.get("cap", [])) if from_ < 0.01 else []
	base = p.get("base", k.get("base", [])) if not p.get("on_bed") else []
	under_cap, broken = max((q[1] for q in cap), default=0.0), {**LEDGES, **k.get("ledges", {}), **p.get("ledges", {})}
	scale = [1 + broken["uneven"] * drawn(p, 97, n).uniform(-1, 1) for n in range(len(cols))]
	lean = [drawn(p, 90 + i, 1).uniform(-1, 1) * k["side_lean"] for i in range(len(xs))]		# (a joint is one plane for the two it parts)
	gone_out, said = hollows(p, c, [(xs[n], xs[n + 1], col[1]) for n, col in enumerate(cols)], batter) if holes else ([], [])
	stubs = stubs_of(p, k, xs, cols, p.get("bed_m", top)) if k.get("stubs") or p.get("stubs_at") else []
	if holes:		# (nothing stands before a hollow)
		stubs = [o for o in stubs if all(abs(o["x"] - q["at_m"]) > (o["w"] + q["outer_m"]) / 2 - 0.5 for q in said)]
	faces, joins = [], []
	for n, (w_, y0, gone, more) in enumerate(cols):
		rng, x0, x1 = drawn(p, n, 1), xs[n], xs[n + 1]
		xm, w, yaw = (x0 + x1) / 2, x1 - x0, math.radians(more.get("yaw", 0.0))
		look = lambda a, nod=0.0: K.unit(np.array((math.sin(a), -math.cos(a), batter + nod)))
		fronts = [(np.array((xm, y0, top)), look(yaw))]
		if w >= 3.0:
			for side, x, one in ((-1, x0, more.get("left")), (1, x1, more.get("right"))):
				if one:		# (a second face: an upright arris, as sharp as the joint that made it)
					x_ = x - side * one[1] * w
					fronts.append((np.array((x_, y0 + (x_ - xm) * math.tan(yaw), top)), look(side * math.radians(one[0]), rng.uniform(-0.05, 0.05))))
		faces.append(fronts)
		joins.append((D - joined(p, n, from_) if from_ > 0.01 else None, -joined(p, n, from_ + D) if p.get("on_bed") else None))
	c["breaks"].setdefault("joins", []).extend(z for q in joins for z in q if z is not None)
	def reached(n, planes, fronts):
		"""These planes, and how the block gives way to the storey over it and under it."""
		over, under = joins[n]
		if over is not None:
			planes = [((0, 0, over + 1.1), (0, 0, 1))] + planes + [(co - (0, (no[2] * (over + PASS_M - co[2])) / no[1], co[2] - over - PASS_M), K.unit(no + (0, 0, TAPER))) for co, no in fronts]
		if under is not None:
			planes = planes + [(co - (0, (no[2] * (under - PASS_M - co[2])) / no[1], co[2] - under + PASS_M), K.unit(no - (0, 0, TAPER))) for co, no in fronts]
		return planes + [((0, 0, -foot), (0, 0, -1))]
	def face(n, x, z):
		"""How far in a prism's own face stands there, and what a metre straight out of it is along y."""
		ys = np.stack([co[1] - (no[0] * (x - co[0]) + no[2] * (z - co[2])) / no[1] for co, no in faces[n]])
		y, per = ys.max(0), np.minimum(np.array([1 / -no[1] for _, no in faces[n]])[ys.argmax(0)], 2.0)
		for tree in trees[n]:		# (and where a scar took it back, the bed stands back with it: told by the first face, it was a shelf across the scar)
			hit = [tree.ray_cast(Vector((a, 60.0, b)), Vector((0, -1, 0)))[0] for a, b in zip(x, z)]
			y = np.maximum(y, [q.y if q is not None else -99.0 for q in hit])
		return y, per
	peeled = [[] if xs[n + 1] - xs[n] < 3.0 or col[1] >= 5.0 else shells(p, c, n, xs[n], xs[n + 1], *faces[n][0], joins[n]) for n, col in enumerate(cols)]
	trees = [[BVHTree.FromPolygons(q[0].tolist(), q[1].tolist()) for q in some if len(q[0]) and q[0][:, 2].min() < 4.0 + max((r[1] for r in base), default=0.0)] if base else [] for some in peeled]
	slabs = [(name, *q) for name, rows, way in ((0, cap, lambda q, n: D - cols[n][2] - q * scale[n]), (1, base, lambda q, n: q)) if rows for q in beds_of(p, broken, rows, way, face, xs, cols, max(k["back_m"], 3.5) + 1.0, name, scale)]
	slabs = [q for q in slabs if not (q[0] and any(abs((xs[q[2]] + xs[q[2] + 1]) / 2 - o["at_m"]) < o["wide_m"] / 2 for o in holes))]
	def set_(at, n):
		at, (over, under) = np.asarray(at, float), joins[n]
		gone_in = np.zeros(len(at))
		for way, z in ((1, over), (-1, under)):
			if z is not None:		# (where the one gives way to the other wanders: a level line across a wall is found at once)
				gone_in += TAPER * np.clip(way * (at[:, 2] - z) - 0.4 - 0.55 * np.clip(2 * noise3(at * (1, 0, 0), 2.6, bed_of(p) + 61 + int(way), 3), -0.7, 1), 0, 0.8)
		return bowed(p, k, at) + gone_in[:, None] * (0, 1, 0)
	def stands(at, tri, fresh, planes, fronts, n, high, cracks=()):
		at = set_(at, n)
		lo, hi = at.min(0), at.max(0)
		hi = np.minimum(hi, (np.inf, lo[1] + c["breaks"]["behind_m"], np.inf))
		weak = [q for q in c["ladder"] if q[2] < -0.1] if high else []
		seams = c["breaks"]["seams_m"] if high else []
		out.append({"at": at, "tri": tri, "fresh": np.asarray(fresh).astype(F), "seed": len(out) + 97 * bed_of(p) % 1000, "name": "mass", "bed": 0.0, "hewn": (planes, [], 0.0, np.eye(3), np.zeros(3)), "cutters": [{"at": set_(v, n), "tri": f, "big": 0.5, "g": np.array((0.0, -1.0, 0.0)), "warp": 0.0, "creased": 0.0, "fine": 0.06, "age": True, "kind": "joint"} for v, f in cracks],
			"faces": [{"co": co, "no": no, "lo": lo, "hi": hi, "high": top, "calm": 0.0, "ladder": weak, "hair": seams} for co, no in fronts] if weak or seams else []})
	for n, (w_, y0, gone, more) in enumerate(cols):
		rng, x0, x1, fronts = drawn(p, n, 2), xs[n], xs[n + 1], faces[n]
		xm, thin = (x0 + x1) / 2, x1 - x0 < 3.0 or y0 >= 5.0
		planes = fronts + [((0, deep + 0.3 * (n % 2), 0), (0, 1, 0))]
		for side, i, x in ((-1, n, x0), (1, n + 1, x1)):
			end = i in (0, len(xs) - 1)
			planes.append(((x + side * (k["side_m"] if end else lap), y0, top), (side, -rng.uniform(0.0, 0.06), 0.0 if end else side * lean[i])))
		if from_ < 0.01:
			head = D - gone - max(under_cap * scale[n] - 0.1, 0.0)
			planes.append(((xm, y0, head), (*rng.uniform(-0.05, 0.05, 2), 1)))
			if not thin and not cap:		# (a head worn down to the void by two slants, never a corner)
				s = rng.uniform(*k["shoulder_m"])
				planes += [((xm, y0 - batter * gone, head - s), K.unit(np.array((rng.uniform(-0.2, 0.2), -rng.uniform(0.7, 1.3), 1.0)))), ((xm, y0 - batter * gone, head - 0.35 * s), K.unit(np.array((rng.uniform(-0.12, 0.12), -rng.uniform(0.2, 0.4), 1.0))))]
		planes = reached(n, planes, fronts)
		got = S.hewn(planes, [], k["cell_m"], deep)
		if got is None:
			continue
		at, tri, _ = got
		bare, some, (co, no) = m3_of(at, tri), list(peeled[n]), fronts[0]
		some += [(v, f, 0.0) for _, _, m, v, f, recess in slabs if recess and m == n]
		for o in stubs:		# (the paler face over what broke, from its head up, square at its joints)
			if not thin and min(x1, o["x"] + o["w"] / 2) - max(x0, o["x"] - o["w"] / 2) > 0.5:
				half, z = 0.5 * o["w"] * 0.95, o["head"]
				tall = o["scar"] * o["high"]
				line = arch_line(half, 0.35 * half + 0.1 * tall, tall, o["seed"], 0.0, 5.0, 0.03, 0.97, 0.4) + (0, tall - 1.0)
				at_ = np.array((o["x"], co[1] - (no[0] * (o["x"] - co[0]) + no[2] * (z - co[2])) / no[1], z))
				some.append((*dish(line, lambda q, r, o=o: np.full(len(q), o["deep"]) + 0.12 * o["deep"] * noise3(np.c_[q, 0 * q[:, 0]], 1.8, o["seed"], 2), at_, no, 4.0, 0.05, 0.5), 0.55))
		fresh = np.zeros(len(at))
		at, tri, fresh = cut_down(at, tri, [q[:2] for q in some], [q[2] for q in some], fresh, n)
		if not len(tri):
			continue
		own, j, cracks = drawn(p, n, 95), k.get("splits"), []
		if j and not thin and own.random() < j["share"] and x1 - x0 > 4.0:
			x, low, ends = x0 + (x1 - x0) * own.uniform(0.3, 0.7), max(-foot, (joins[n][1] or 0) - 2.0) - 1.0, drawn(p, n, 96)
			if ends.random() < j.get("stops", 0.0):		# (it dies on a parting of the bed, some way under its head: every joint from head to foot, a wall is a row of planks)
				low = max(low, top - p.get("bed_m", top) * ends.uniform(0.25, 0.75))
			got = tight_joint(own, j, x, low, D + 1.0, at, tri, bed_of(p) + n) if low < D - 1.0 else None
			cracks = [got] if got else []		# (taken by the engine once the weather has moved the face, as every small break is: cut here, its two lips were moved into one another)
		was = m3_of(at, tri)
		if gone_out:
			at, tri, fresh = cut_down(at, tri, [(q[0] + K.unit(q[0] - q[0].mean(0)) * 0.08 * (n % 2), q[1]) for q in gone_out], [q[2] for q in gone_out], fresh, n)
			if not len(tri):
				continue
			for q in said:
				q["m3"] += was - m3_of(at, tri) if len(said) == 1 else 0.0
		tell("one bed, column", n, {"wide_m": round(x1 - x0, 1), "in_m": round(y0, 1), "whole_m3": round(bare), "left_m3": round(m3_of(at, tri)), "triangles": len(tri), "closed": K.whole(tri, len(at))})
		stands(at, tri, fresh, planes, fronts, n, True, cracks)
	for o in stubs:
		rng, n, w = np.random.default_rng(o["seed"]), o["n"], o["w"]
		if o["head"] < 0.5 or (joins[n][1] is not None and o["head"] < joins[n][1]):
			continue
		(co, no), a = faces[n][0], math.radians(o["yaw"])
		at_ = np.array((o["x"], co[1] - (no[0] * (o["x"] - co[0])) / no[1] - o["out"], top))
		look = lambda a, nod=0.0: K.unit(np.array((math.sin(a), -math.cos(a), 1.6 * batter + nod)))
		fronts = [(at_, look(a))]
		for side in (-1, 1):
			if rng.random() < 0.6:
				fronts.append((at_ + (side * rng.uniform(0.12, 0.35) * w, 0, 0), look(side * math.radians(rng.uniform(35, 75)), rng.uniform(-0.04, 0.04))))
		planes = fronts + [((0, at_[1] + o["out"] + 3.0 + batter * o["high"], 0), (0, 1, 0)), ((o["x"] - w / 2, 0, o["head"]), (-1, 0, -rng.uniform(-0.02, 0.05))), ((o["x"] + w / 2, 0, o["head"]), (1, 0, -rng.uniform(-0.02, 0.05))), ((o["x"], at_[1], o["head"]), (*rng.uniform(-0.22, 0.22, 2), 1))]
		scars, x = [], o["x"] - w / 2
		side = rng.choice((-1, 1))
		for i in range(o["steps"]):		# (it broke in steps, down to one side and to the front)
			drop = w * rng.uniform(*o["drop"]) * (i + 1) / o["steps"]
			x = o["x"] + side * w * (0.5 - (o["steps"] - i) / (o["steps"] + 1) + rng.uniform(-0.08, 0.08))
			scars.append({"fresh": 0.35, "planes": [((x, 0, o["head"]), (-side, rng.uniform(-0.3, 0.3), rng.uniform(-0.15, 0.15))), ((x, at_[1], o["head"] - drop), (*rng.uniform(-0.3, 0.3, 2), -1)), ((x + side * 30, 0, 0), (side, 0, 0)), ((0, 0, o["head"] + 9), (0, 0, 1)), ((0, at_[1] - 9, 0), (0, -1, 0)), ((0, at_[1] + 14, 0), (0, 1, 0))]})
		scars.append({"fresh": 0.25, "planes": [((o["x"], at_[1] - batter * o["head"] + rng.uniform(0.3, 0.6) * o["out"], o["head"]), (rng.uniform(-0.3, 0.3), 1, rng.uniform(-0.1, 0.3))), ((o["x"], at_[1], o["head"] - w * rng.uniform(*o["drop"]) * 1.2), (*rng.uniform(-0.2, 0.2, 2), -1)), ((0, 0, o["head"] + 9), (0, 0, 1)), ((0, at_[1] - 9 - batter * top, 0), (0, -1, 0)), ((o["x"] - w, 0, 0), (-1, 0, 0)), ((o["x"] + w, 0, 0), (1, 0, 0))]})
		for _ in range(int(rng.integers(2, 5))):		# (and a length of an arris is gone, here and there down it: whole from head to foot it is a plank)
			side, z, tall, turn = rng.choice((-1, 1)), rng.uniform(0.1, 1.0) * o["head"], rng.uniform(0.5, 1.6) * w, math.radians(rng.uniform(25, 70))
			mid = at_ + (side * w * rng.uniform(0.28, 0.42), 0, z - top)
			mid[1] = at_[1] - 1.6 * batter * (top - z) + rng.uniform(0.0, 0.25) * w
			way = np.array((side * math.sin(turn), -math.cos(turn), 0.0))
			scars.append({"fresh": 0.2, "planes": [(mid, (*(-way[:2]), rng.uniform(-0.2, 0.2))), (mid + (0, 0, tall / 2), (*(0.5 * way[:2]), 1)), (mid - (0, 0, tall / 2), (*(1.2 * way[:2]), -1)), (mid + 9 * way, way), (mid + (9, 0, 0), (1, 0, 0)), (mid - (9, 0, 0), (-1, 0, 0)), (mid - (0, 9, 0), (0, -1, 0)), (mid + (0, 9, 0), (0, 1, 0))]})
		planes = reached(n, planes, fronts)
		got = S.hewn_true(planes, scars, k["cell_m"], 6.0, o["seed"])[0]
		if got is not None and len(got[1]) > 3:
			stands(*got, planes, fronts, n, False)
	for name, i, n, v, f, recess in slabs:
		if not recess:
			stands(v, f, np.zeros(len(v)), faces[n], faces[n][:1], n, False)
	got = S.hewn([((0, max(k["back_m"], deep - 4.0), top), (0, -1, batter)), ((0, deep + 0.6, 0), (0, 1, 0)), ((-W / 2 + 1.2, 0, 0), (-1, 0, 0)), ((W / 2 - 1.2, 0, 0), (1, 0, 0)), ((0, 0, -foot), (0, 0, -1)), ((0, 0, D - (1.6 if from_ > 0.01 else 0.6 + 0.35 * under_cap * max(scale) + max(q[2] for q in cols))), (0, 0, 1))], [], 1.4, deep)
	behind = [got]
	if cap:		# (THE ROCK BEHIND THE CAP: a cap's bed ends at each joint, stands on no narrow prism, and a head has lost some of it: with the wall's back stopped under it all, one saw the sky through every joint of the head. Each prism has its own back there, up to its own first bed)
		for n in range(len(cols)):
			head = D - cols[n][2] - 0.35 * scale[n] * (cap[0][1] - cap[0][0]) - 0.5 - (2.5 if xs[n + 1] - xs[n] < 3.0 or cols[n][1] >= 5.0 else 0.0)
			front_ = max(k["back_m"], 3.2 + max(0.0, -min(q[2] for q in cap)) - 1.0, cols[n][1] + 1.0) + 0.17 * (n % 3)
			behind.append(S.hewn([((0, front_, D), (0.02 * (n % 2), -1, batter)), ((0, deep + 0.6 + 0.1 * (n % 3), 0), (0, 1, 0)), ((max(xs[n] - 0.9 - 0.1 * (n % 3), -W / 2 + 0.6), 0, 0), (-1, 0, 0)), ((min(xs[n + 1] + 0.9 + 0.1 * (n % 3), W / 2 - 0.6), 0, 0), (1, 0, 0)), ((0, 0, D - under_cap * max(scale) - 6.0), (0, 0, -1)), ((0, 0, head), (0.03, -0.05, 1))], [], 1.0, deep))
	for got in behind:
		out.append({"at": got[0], "tri": got[1], "fresh": np.zeros(len(got[0]), F), "seed": len(out) + 97 * bed_of(p) % 1000, "name": "mass", "bed": 0.0, "hewn": ([], [], 0.0, np.eye(3), np.zeros(3)), "faces": []})
	if len(said) > 1:
		for q in said:
			q["m3"] = q["asked_m3"]
	p["said_hollows"] = said
	return out


# ---------------------------------------------------------------- a hollow in its place

def borne(c, h):
	"""How far a roof with h metres of whole rock over it may go out over nothing: 0.75 of L = sqrt(T h / 3 g). The rock's "bears": tension_kpa, weight_kn_m3; else what rocks.json says of it."""
	b = c.get("bears")
	if not b:
		import json
		import os
		import places
		with open(os.path.join(places.FOLDER, "rocks.json"), encoding="utf-8") as f:
			q = json.load(f)
		b = q.get("rocks", q).get(c["rock"])
	if not b:
		raise SystemExit('this rock does not say what it bears: "bears": {"tension_kpa", "weight_kn_m3"}')
	return SAFE * math.sqrt(b["tension_kpa"] * h / (3.0 * b["weight_kn_m3"]))


def form_of(form, a, h):
	"""How deep a hollow of this form is, 0 to 1, at a (0 its middle, 1 its end) and h (0 its floor, 1 its roof). A notch is deepest a third of the way up; a brow under the bed that holds; an alcove is a vault. All die out at both ends."""
	a, h = np.clip(np.abs(a), 0, 1), np.clip(h, 0, 1)
	if form == "alcove":
		return (1 - a ** 2.4) ** 0.45 * (1 - h ** 2.2) ** 0.5
	ends = np.cos(0.5 * math.pi * a) ** 0.7
	if form == "notch":
		return ends * np.where(h > 0.35, np.sqrt(np.clip(1 - 0.75 * ((h - 0.35) / 0.65) ** 2, 0, 1)), 1 - 0.45 * ((0.35 - h) / 0.35) ** 2)
	if form == "brow":
		return ends * (0.12 + 0.88 * h ** 0.8)
	raise SystemExit("no such hollow: " + form)


def shelter(rng, c, q, half, high, floor, low, levels, face, beside, x0):
	"""A SHELTER IN LEVEL BEDS: wide and low. Water and frost eat the weak bed at its floor far along the wall; each bed over it falls as far as the bed above it bears, so each opens less wide and less deep than the one under it. Its roof is a stair of soles that climbs toward the middle and toward the light, its two ends are the roof come down, never an upright side, and its back is thin beds eaten each to its own depth. levels: every level a slab can part at, up from the ground. (cutters, how far in it goes, what bears it)"""
	out, tiers, went, bears = [], [low] + [float(z) for z in levels if floor + 0.4 < z < floor + high - 0.3] + [floor + high], 0.0, 99.0
	whole = np.sort(q["soles"])
	def slab(x, wide, z0, z1, d, lean, over=0.0, young=0.0):
		"""One slab out: its ends lean in as they climb (lean), its roof climbs to the face by so much (over)."""
		mid = np.array((x0 + x, face((z0 + z1) / 2) + beside(x), (z0 + z1) / 2))
		v, f = K.solid([(mid + (0, d, 0), (rng.uniform(-0.16, 0.16), 1, rng.uniform(-0.04, 0.16))), (mid - (0, 4, 0), (0, -1, 0)), ((mid[0], mid[1], z1), (rng.uniform(-0.02, 0.02), over, 1)), ((mid[0], mid[1], z0 - (0.16 if q.get("ragged") else 0.04)), (0, 0, -1)),
			(mid - (wide / 2 + 0.06, 0, 0), (-1, -rng.uniform(0.1, 0.6), lean[0])), (mid + (wide / 2 + 0.06, 0, 0), (1, -rng.uniform(0.1, 0.6), lean[1]))], mid, wide + d + z1 - z0 + 8)
		if len(f) > 3:
			out.append((v, f, young))
	aside = 0.0
	for i, (z0, z1) in enumerate(zip(tiers, tiers[1:])):
		h = np.clip((z0 - floor) / high, 0, 1)
		over = whole[whole > z1 + 0.6]
		holds = borne(c, max(float(over.min() - z1) if len(over) else 1.0, 0.6))
		w, d = half * (1 - 0.72 * h ** 0.9), min(q["deep_m"] * (1 - 0.5 * h), 0.95 * holds)
		aside += rng.uniform(-0.13, 0.13) * half * (i > 0)
		went, bears = max(went, d), min(bears, holds)
		x, end = -w, w
		while x < end - 0.4:
			run = min(rng.uniform(0.5, 1.15) * float(np.mean(c["masses"].get("spread_m", (2.6, 8.5)))) * 0.7, end - x)
			run = end - x if end - x - run < 1.0 else run
			first, last = x <= -w + 1e-6, x + run >= end - 1e-6
			lean = [rng.uniform(0.5, 1.1) if side else 0.12 * rng.normal() for side in (first, last)]
			a = abs(x + run / 2) / w
			deep = d * (1 - 0.55 * a ** 3) * rng.uniform(0.82, 1.0)
			z = z0
			while z < z1 - 0.05:		# (the thin beds of its back; "ragged": each ends at its own joint, so far further at most: with one end for all of a run what was left between two runs was a pile of boxes)
				to = min(z + rng.uniform(0.35, 1.0), z1)
				to = z1 if z1 - to < 0.3 else to
				if q.get("ragged"):
					l, r_ = rng.uniform(0, q["ragged"], 2) * (not first, not last)
					slab(aside + x + run / 2 + (r_ - l) / 2, run + l + r_, z, to, deep * rng.uniform(0.6, 1.0), [v + rng.uniform(-0.25, 0.25) for v in lean], young=q.get("young", 0.3) * (rng.random() < 0.3))
				else:
					slab(aside + x + run / 2, run, z, to, deep * rng.uniform(0.66, 1.0), lean, young=q.get("young", 0.3) * (rng.random() < 0.3))
				z = to
			if rng.random() < 0.65:		# (its lip broke higher than its sole: no line runs along the overhang)
				much = min(rng.uniform(0.3, 1.0), 0.3 * holds)
				slab(aside + x + run * rng.uniform(0.3, 0.7), run * rng.uniform(0.4, 0.8), z1 - 0.2, z1 + much, deep * rng.uniform(0.2, 0.5), [rng.uniform(0.2, 0.9), rng.uniform(0.2, 0.9)], rng.uniform(0.4, 0.9), 0.35)
			x += run
	return out, went, bears


def hollows(p, c, cols, batter, front=None):
	"""What a cause took out of a wall ("hollows": a list): {"form": "notch" (water or sand at the foot), "brow" (a soft bed gone under a hard one), "alcove" (water comes out over a tight bed), "shelter" (level beds fallen one by one over a weak one: wide and low), "at_m": its middle along the wall, "wide_m", "high_m", "deep_m", "floor_m": its floor over the ground (0), "young": how fresh its inmost break is (0.3), "slab_m": how thick the slabs are that came off before the vault, from and to (0.5, 1.6; a word of "masses" too): each is a step across the roof, "wet", "seep_m" (and the tight bed there is cut as a slot), "stain": wetted}. cols: [(from, to, how far in)].
	Its cutters, all [(points, triangles, fresh)], and what is said of each: bears_m, over_m (the whole rock over its roof), m3. Deeper than its roof bears, it is refused with the figure: what stands there then is a scar and a heap.
	"wide_m" and "high_m" are the CLEAR opening of the inmost vault; where the rock peels, the steps that lead to it go outward from there ("outer_m": how wide the first is), as far as the wall has room.
	front(x, z): how far in the masses' own face stands there, and what the ladder will still draw it back (hollowed). A hollow is as deep as it goes back under the face OVER its roof: told from the plane of its column alone, a notch of 1.5 m under beds drawn back by one was half a metre deep."""
	out, said, top = [], [], top_of(p)
	slabs, levels = "shells" not in c["breaks"], np.sort(top - np.array(sorted({float(v) for q in c.get("ladder", ()) for v in q[:2]})))
	for number, q in enumerate(p["hollows"]):
		rng, x0, floor = drawn(p, 60 + number, 5), q["at_m"], q.get("floor_m", 0.0)
		half, high, deep = q["wide_m"] / 2, q["high_m"], q["deep_m"]
		if slabs and len(levels):		# (its roof is the sole of a bed)
			high = float(levels[np.abs(levels - floor - high).argmin()]) - floor
		if q["form"] == "shelter":		# (a slab parts at a joint of the masses as well as at a bed's sole)
			parts = np.sort(np.r_[levels, top - np.array(c["masses"].get("joints_m", []), float)])
			high = float(parts[np.abs(parts - floor - q["high_m"]).argmin()]) - floor
		roof = floor + high
		above = levels[levels > roof + 0.6]
		over = float((above.min() if slabs and len(above) else top) - roof)
		bears = borne(c, max(over, 0.01))
		if q["form"] != "shelter" and deep > bears + 1e-6 or over <= 0:
			raise SystemExit("REFUSED: the %s at %.1f m goes %.1f m back and its roof, %.1f m of whole rock, bears %.1f m: it would have fallen. Less deep, or a scar and its heap." % (q["form"], x0, deep, over, bears))
		in_ = float(np.average([y for _, _, y in cols], weights=[max(0.01, min(b, x0 + half) - max(a, x0 - half)) for a, b, _ in cols]))
		beside = lambda x: 0.0
		if front:
			some = np.linspace(-0.85 * half, 0.85 * half, 25)
			ys = np.array([front(x0 + x, roof + 0.4) for x in some])
			own_ = float(np.median(ys))
			in_, beside = own_ + batter * (top - roof - 0.4), lambda x: float(np.interp(x, some, np.clip(ys - own_, -0.8, 0.8)))
		face = lambda z: in_ - batter * (top - z)
		no, low, mine = K.unit(np.array((0.0, -1.0, batter))), (floor - 1.2 if floor < 0.4 else floor), []
		worn_ = slabs and q["form"] == "notch" and not ((levels > floor + 0.4) & (levels < roof - 0.3)).any()		# (water in one thick bed wears it round: no slab parts there)
		if q["form"] == "shelter":
			mine, went, bears = shelter(rng, c, {**q, "soles": levels}, half, high, floor, low, parts, face, beside, x0)
			if went < 0.95 * deep:
				raise SystemExit("REFUSED: the shelter at %.1f m goes %.1f m back and its beds bear %.1f m at most. Less deep." % (x0, deep, went))
		elif slabs and not worn_:
			tiers = [low] + [float(z) for z in levels if floor + 0.4 < z < roof - 0.3] + [roof]
			for i, (z0, z1) in enumerate(zip(tiers, tiers[1:])):
				x = -half - rng.uniform(0, 1.5)
				while x < half:
					run = rng.uniform(0.6, 1.3) * float(np.mean(c["masses"].get("spread_m", (2.6, 8.5)))) * 0.7
					h = np.clip(((z0 + z1) / 2 - floor) / high, 0, 1)
					d = deep * float(form_of(q["form"], (x + run / 2) / half, h)) * rng.uniform(0.78, 1.0)
					if d > 0.25 and x + run / 2 < half:
						mid = np.array((x0 + x + run / 2, face((z0 + z1) / 2) + beside(x + run / 2), (z0 + z1) / 2))
						turn, l0, l1 = rng.uniform(-0.12, 0.12), rng.uniform(0.0, 0.5), rng.uniform(0.0, 0.5)
						if q.get("ragged"):		# (thin beds, each eaten to its own depth and ended at its own joint)
							z = z0
							while z < z1 - 0.05:
								to = min(z + rng.uniform(0.3, 0.95), z1)
								to = z1 if z1 - to < 0.28 else to
								l, r_, d_ = *rng.uniform(0, q["ragged"], 2), d * rng.uniform(0.76, 1.08)
								m_ = np.array((mid[0] + (r_ - l) / 2, face((z + to) / 2) + beside(x + run / 2), (z + to) / 2))
								w_ = (run + l + r_) / 2 + 0.06		# (0.16 under its sole: two tilted beds that only met left a leaf of rock as thin as paper between them, and the thinning folded it over: 0.75 % of the skin inside out, for 0.57 allowed)
								v, f = K.solid([(m_ + (0, d_, 0), (rng.uniform(-0.14, 0.14), 1, rng.uniform(-0.06, 0.12))), (m_ - (0, 4, 0), (0, -1, 0)), ((m_[0], m_[1], to), (rng.uniform(-0.02, 0.02), rng.uniform(0.0, 0.05), 1)), ((m_[0], m_[1], z - 0.16), (0, 0, -1)), (m_ - (w_, 0, 0), (-1, -rng.uniform(0.0, 0.6), 0.12 * rng.normal())), (m_ + (w_, 0, 0), (1, -rng.uniform(0.0, 0.6), 0.12 * rng.normal()))], m_, run + deep + z1 - z0 + 8)
								if len(f) > 3:
									mine.append((v, f, q.get("young", 0.3) * (rng.random() < 0.4)))
								z = to
							x += run
							continue
						v, f = K.solid([(mid + (0, d, 0), (turn, 1, rng.uniform(-0.05, 0.12))), (mid - (0, 4, 0), (0, -1, 0)), ((mid[0], mid[1], z1), (0, 0, 1)), ((mid[0], mid[1], z0 - 0.04), (0, 0, -1)), (mid - (run / 2 + 0.06, 0, 0), (-1, -l0, 0.1 * rng.normal())), (mid + (run / 2 + 0.06, 0, 0), (1, -l1, 0.1 * rng.normal()))], mid, run + deep + z1 - z0 + 8)
						if len(f) > 3:
							mine.append((v, f, q.get("young", 0.3) * (rng.random() < 0.4)))
					x += run
		else:		# (slab by slab: first the thick ones off the face, each a step square to it, then the vault, that broke back twice)
			steps, slab = [], q.get("slab_m", c["masses"].get("slab_m", (0.5, 1.6)))
			while not slabs and sum(steps) < 0.4 * deep and len(steps) < 4:
				steps.append(rng.uniform(*slab))
			tall, d, x = q["form"] == "alcove", 0.0, x0
			out_ = np.r_[np.cumsum(rng.uniform(0.07, 0.14, len(steps) + 1))[::-1], 0.0]		# (how much wider each is than the inmost: the steps go outward)
			room = (p["wide_m"] / 2 - abs(x0) - 0.8) / half - 1
			if out_[0] > room:
				out_ = out_ * max(room, 0.0) / out_[0]
				tell("the steps of a hollow have less room than they want:", {"clear_m": 2 * half, "first_m": round(2 * half * (1 + out_[0]), 1), "wall_m": p["wide_m"]})
			outer, slabs_m = 2 * half * (1 + out_[0]), [round(min(steps), 2), round(max(steps), 2)] if steps else None
			for i in range(len(steps) + 2):
				own, last = bed_of(p) + 900 + 40 * number + 7 * i, i - len(steps)
				s, h_ = half * (1 + out_[i]), high * (1 + (0.9 if tall else 0.3) * out_[i])
				to = d + steps[i] if last < 0 else d + (0.6 if last == 0 else 1.0) * (deep - d)
				rise, leg, square = (0.62 * h_, 0.38 * h_ + floor - low, rng.uniform(1.9, 2.5)) if tall else (0.45 * h_, 0.55 * h_ + floor - low, 2.8)
				line = arch_line(s, rise, leg, own, rng.normal(0, 0.05) if tall else 0.0, square, 0.02, 0.97, 0.5, 0.12) + (0, h_ - rise)
				lip = to if last < 0 else d + rng.uniform(0.4, 0.9)
				form = lambda xy, s=s, h_=h_: form_of(q["form"], xy[:, 0] / s, xy[:, 1] / h_)
				if last < 0:		# (it thins to nothing down one leg)
					side = rng.choice((-1, 1))
					depth = lambda xy, r, s=s, h_=h_, to=to, d=d, own=own, side=side: d + (to - d) * step(-0.05, 0.5, xy[:, 1] / h_ + 0.35 * side * xy[:, 0] / s) + 0.12 * (to - d) * noise3(np.c_[xy, 0 * xy[:, :1]], 2.5, own, 2) + 0.05
				else:
					depth = lambda xy, r, to=to, lip=lip, own=own, form=form: lip + (to - lip) * form(xy) + 0.05 * deep * noise3(np.c_[xy, 0 * xy[:, :1]], 0.3 * half, own, 2) * (1 - r)
				v, f = dish(line, depth, np.array((x, face(floor), floor)), no, 4.0, rng.uniform(0.0, 0.12), 0.5)
				mine.append((v, f, q.get("young", 0.3) if last > 0 else 0.12 + 0.3 * rng.random() * (last < 0)))
				d, x = (to if last < 0 else d + 0.35 * (to - d)), x0 + rng.uniform(-0.04, 0.04) * half * min(1.0, 4 * out_[i])
			if q.get("seep_m"):		# (the tight thin bed the water comes out over: a slot along the back, and what is under it stands out as a sill)
				z, w = floor + q["seep_m"], half * 0.72
				at_ = np.array((x0, face(z), z))
				mine.append((*K.solid([(at_ + (0, 1.05 * deep, 0), (0.05, 1, 0)), (at_ - (0, 1, 0), (0, -1, 0)), (at_ + (0, 0, 0.22), (0.01, 0.02, 1)), (at_ - (0, 0, 0.2), (-0.01, 0.03, -1)), (at_ + (w, 0, 0), (1, 0.8, 0)), (at_ - (w, 0, 0), (-1, 0.8, 0))], at_, half + deep + 6), 0.1))
		out += mine
		said.append({**q, **({} if slabs and not worn_ or q["form"] == "shelter" else {"outer_m": round(outer, 1), **({"slabs_m": slabs_m} if slabs_m else {})}), "high_m": round(high, 2), "over_m": round(over, 1), "bears_m": round(bears, 1), "face_y": [round(face(floor), 2), round(-batter, 4)], "m3": 0.0, "asked_m3": round(2 * half * high * deep * {"alcove": 0.56, "notch": 0.55, "brow": 0.36, "shelter": 0.42}[q["form"]], 1), "back": [round(x0, 2), round(face(floor) + 0.8 * deep, 2), round(floor, 2)]})
	return out, said


def lintel(blocks, q, seed):
	"""THE EDGE OF A HOLLOW'S ROOF IS NO BEAM: the sole of one bed, seen from before it, was a ruled line of ten metres. Pieces of it fell: each up to a bed or a flaw, between two breaks of which one is steep and the other is not, many small and few large, and between them lengths that held. [(points, triangles, how fresh)]"""
	from mathutils import Vector
	from mathutils.bvhtree import BVHTree
	from ruled import sized
	out, own, wide = [], np.random.default_rng(seed + 191), q.get("wide_m", 0.0)
	if wide < 5.0 or not q.get("high_m") or q.get("form") == "cells":
		return out
	base = np.cumsum([0] + [len(b["at"]) for b in blocks])
	tree = BVHTree.FromPolygons(np.concatenate([b["at"] for b in blocks]).tolist(), np.concatenate([b["tri"] + n for b, n in zip(blocks, base)]).tolist())
	x, floor = q["at_m"] - wide / 2 + own.uniform(0.2, 1.0), q.get("floor_m", 0.0)
	while x < q["at_m"] + wide / 2 - 0.4:
		w = sized(own, 0.6, 3.6, 1.7)
		mid, high = x + w / 2, float(np.clip(w * own.uniform(0.3, 0.6), 0.2, 1.4))
		x += w + min(own.lognormal(math.log(0.9), 0.8), 3.2)
		face = tree.ray_cast(Vector((mid, -60.0, floor + q["high_m"] + 0.5)), Vector((0, 1, 0)))[0]
		roof = tree.ray_cast(Vector((mid, face.y + 0.5, floor + 0.7)), Vector((0, 0, 1)))[0] if face is not None else None
		if roof is None or roof.z > floor + q["high_m"] + 1.0:
			continue
		deep, z, lean = own.uniform(0.5, 1.6), roof.z, [own.uniform(0.1, 0.45), own.uniform(0.7, 1.7)]
		own.shuffle(lean)
		v, f = K.solid([((mid, face.y - 1.2, z), (0, -1, 0)), ((mid, 0, z - 0.6), (0, 0, -1)), ((mid, 0, z + high), (own.uniform(-0.12, 0.12), own.uniform(-0.1, 0.2), 1)), ((mid, face.y + deep, z), (own.uniform(-0.3, 0.3), 1, own.uniform(0.2, 0.9))),
			((mid - w / 2, 0, z), (-1, own.uniform(-0.3, 0.1), lean[0])), ((mid + w / 2, 0, z), (1, own.uniform(-0.3, 0.1), lean[1]))], np.array((mid, face.y, z)), 12.0)
		if len(f) > 3:
			out.append((v, f, 0.6 * own.random()))
	tell("pieces a hollow's lintel lost:", len(out))
	return out


def hollowed(blocks, p, c):
	"""The masses of a rock in beds or in sheets less its "hollows", slab by slab between its own beds."""
	W, k = p["wide_m"], c["masses"]
	cols = p.get("cols") or [[W, 0.0]]
	xs = np.r_[0, np.cumsum([float(q[0]) for q in cols])]
	xs = xs * W / xs[-1] - W / 2
	from mathutils import Vector
	from mathutils.bvhtree import BVHTree
	base, top = np.cumsum([0] + [len(b["at"]) for b in blocks]), top_of(p)
	tree = BVHTree.FromPolygons(np.concatenate([b["at"] for b in blocks]).tolist(), np.concatenate([b["tri"] + n for b, n in zip(blocks, base)]).tolist())
	out_m = c["breaks"].get("beds", {}).get("out_m", 0.0)
	def front(x, z):
		hit = tree.ray_cast(Vector((x, -60.0, z)), Vector((0, 1, 0)))[0]
		far = next((q[2] for q in c.get("ladder", ()) if q[0] <= top - z < q[1] and q[2] > -0.1), out_m)		# (a bed that stands less far out than the lips is drawn back behind them)
		return (hit.y if hit is not None else 0.0) + 0.6 * max(0.0, out_m - far)
	gone, said = hollows(p, c, [(xs[n], xs[n + 1], float(q[1])) for n, q in enumerate(cols)], math.tan(math.radians(k.get("lean_deg", 0.0))), front if not p.get("turn_deg") else None)
	c["breaks"]["behind_m"] = max(c["breaks"]["behind_m"], max(q["deep_m"] for q in said) + 3.0)
	emptied_ = []
	def cut_all(gone):
		for b in blocks:
			at, tri = np.asarray(b["at"], np.float64), b["tri"]
			some = [(i + 1, q[:2]) for i, q in enumerate(gone) if (q[0].min(0) < at.max(0)).all() and (q[0].max(0) > at.min(0)).all()]
			if not some:
				continue
			v, f, cut = lessened(at, tri, some)
			if not len(f):
				emptied_.append(b)
				for q in said:
					q["m3"] += m3_of(at, tri) / len(said)
				continue
			of = K.shells(v, f)
			keep = of == np.bincount(of).argmax()
			v, f2 = R.compact(v, f[keep])
			cut, young = cut[keep], np.zeros(len(v))
			np.maximum.at(young, f2.ravel(), np.repeat(np.array([0.0] + [q[2] for q in gone])[cut], 3))
			old = K.told((v,), (at, tri, np.asarray(b["fresh"], float)[:, None]), 0) * (np.bincount(f2.ravel(), np.repeat(cut > 0, 3), len(v)) == 0)
			for q in said:
				q["m3"] += (m3_of(at, tri) - m3_of(v, f2)) / len(said)
			b.update(at=v.astype(np.float64), tri=f2, fresh=np.maximum(young, old).astype(F))
		blocks[:] = [b for b in blocks if not any(b is q for q in emptied_)]
	cut_all(gone)
	cut_all([x for q in said for x in lintel(blocks, q, p["seed"])])
	if emptied_:
		tell("masses wholly inside a hollow, gone with it:", [b["seed"] for b in emptied_])
	p["said_hollows"] = said


def wetted(p, said, at, colour):
	"""The back of a hollow: "wet" (0 to 1): how much water comes out of it, "seep_m": how high over its floor (a quarter of its height), and it runs from there down; "stain": iron in clouds under the vault."""
	colour, s0 = colour.copy(), bed_of(p)
	for n, q in enumerate(said):
		x, z = np.abs(at[:, 0] - q["at_m"]) / (q["wide_m"] / 2), at[:, 2] - q.get("floor_m", 0.0)
		in_ = at[:, 1] - (q["face_y"][0] - q["face_y"][1] * -z)
		on = (1 - step(0.75, 1.0, x)) * step(0.2, 0.5, in_ / q["deep_m"]) * (1 - step(1.0, 1.05, z / q["high_m"]))
		line = q.get("seep_m", 0.25 * q["high_m"]) + 0.8 * noise3(at * (1, 0, 0), 4.0, s0 + 71 + n, 2)
		runs = step(0.42, 0.6, 0.5 + noise3(at * (1, 1, 0.1), 1.3, s0 + 73 + n, 3))
		wet = np.maximum((1 - step(0.0, 0.35, np.abs(z - line))) * 0.9, (1 - step(-0.2, 0.2, z - line)) * (0.35 + 0.65 * runs))
		colour[:, 3] = np.maximum(colour[:, 3], q.get("wet", 0.0) * on * wet)
		colour[:, 1] = np.maximum(colour[:, 1], q.get("stain", 0.0) * on * step(0.42, 0.66, 0.5 + 0.9 * noise3(at * (1, 1, 0.6), 3.0, s0 + 75 + n, 3)))
	return colour


# ---------------------------------------------------------------- its skin

def cross_beds(q, k, h, seed):
	"""THE CROSS-BEDS OF A DUNE OR OF A BAR: sets ("sets_m" thick, from and to) each cut by the next; inside one the layers all dip one way ("dip_deg"), steep at its head and laid flat on its foot. How far out each layer stands, -0.4 to 1, one for a layer thickness of "layers_m" each. "share": how many of the sets show them in the FORM. Layers of 2 to 6 cm need a net of 1 cm: on a wall whose net is 4 to 7 cm say 0, the face is flat and they are the matter's (its photograph and its normal); thicker ones put in their place are the folds of a cloth. q: from the bed's head; h: the finest edge there."""
	lo, hi = k["sets_m"]
	m = 0.5 * (lo + hi)
	t = (q[:, 2] + 0.9 * lo ** 0.5 * noise3(q * (1, 1, 0.25), 13.0, seed, 2) + 0.05 * q[:, 0]) / m
	i = np.floor(t)
	line = lambda j: j + 0.08 + 0.84 * hashed(j, j * 0, seed + 1)
	up = t >= line(i)
	s = i + up
	foot, head = np.where(up, line(i), line(i - 1)), np.where(up, line(i + 1), line(i))
	x, H = (t - foot) * m, np.maximum((head - foot) * m, 0.05)
	way = (hashed(s, s * 0, seed + 3) - 0.5) * 1.5 + np.where(hashed(s, s * 0, seed + 4) < 0.25, math.pi, 0.0)
	dip = np.radians(k["dip_deg"][0] + (k["dip_deg"][1] - k["dip_deg"][0]) * hashed(s, s * 0, seed + 5))
	run = q[:, 0] * np.cos(way) + q[:, 1] * np.sin(way)
	lam = (run - np.clip(x / H, 0, 1) ** 0.6 * H / np.tan(dip)) * np.sin(dip) + 0.03 * noise3(q, 0.8, seed + 6, 2)
	out, shown = np.zeros(len(q), F), hashed(s, s * 0, seed + 7) < k["share"]		# (a set shows its layers or does not: they are cut off by the next, never faded out)
	for n, (thick, much) in enumerate(k["layers_m"]):
		hold = (1 - step(0.16, 0.30, h / thick)) * shown		# (a layer needs four edges of the net, or it is a row of dashes: thinner ones are the picture's)
		if hold.max() <= 0:
			continue
		v = lam / thick
		j = np.floor(v)
		one = lambda j: 1.3 * hashed(j, s, seed + 20 + n) - 0.65
		out += much * hold * (one(j) + (one(j + 1) - one(j)) * step(1 - np.clip(4.5 * h / thick, 0.15, 1.0), 1.0, v - j))
	out *= step(0.0, np.maximum(0.08, 3 * h), np.minimum(x, H - x))
	beside = hashed(np.where(x < H - x, s - 1, s + 1), s * 0, seed + 7) < k["share"]
	return out - 0.4 * (shown | beside) * k["layers_m"][0][1] * (1 - step(0.0, np.maximum(0.16, 5 * h), np.minimum(x, H - x)))		# (and a groove where a set is cut by the next, the same from both its sides: told by one alone, it was a row of teeth)


def planed(p, size, seed):
	"""A face that runs flat, then takes another way: planes that MEET along creases, -0.5 to 0.5 (rock_steps.facets has a cell a plane, and a step between two cells: moved by the weather, that step was a saw across the face)."""
	q = (p @ np.array(((0.80, 0.36, -0.48), (-0.60, 0.48, -0.64), (0.0, 0.80, 0.60)))) / size
	i = np.floor(q)
	f = q - i
	order = np.argsort(-f, 1)
	g = np.take_along_axis(f, order, 1)
	weight = np.stack((1 - g[:, 0], g[:, 0] - g[:, 1], g[:, 1] - g[:, 2], g[:, 2]), 1)
	out, row = np.zeros(len(p), F), np.arange(len(p))
	for n in range(4):
		out += weight[:, n] * (hashed(i[:, 0], i[:, 1], seed, i[:, 2]) - 0.5)
		if n < 3:
			i[row, order[:, n]] += 1
	return out


def grained(c, p, at, more, n_v, h):
	"""The answer of rock_steps.limestone (how far out, and four matters) for a rock that wears grain by grain. "weather": cross {share: of the faces it shows on, over_m: how large those places are, sets_m, dip_deg, layers_m [[thick, how far out]]}; pits {size, deep, share}: under a shelter alone; facets [{size: metres, deep: metres, least: what of it an old calm face keeps}]: planes that meet (planed); grain; tones."""
	free, scar, seed, _, edge, seen, sky = more.T
	k, s0, heap_ = c["weather"], bed_of(p), bool(p.get("heap"))
	if heap_:
		axes = np.array([p["ways"][int(round(float(q)))] for q in np.unique(seed)])[np.unique(seed, return_inverse=True)[1].ravel()]
		q = np.stack([np.einsum("ij,ij->i", at, axes[:, i]) for i in (1, 2, 0)], 1) + 7.31 * (seed[:, None] % 101)
	else:
		q = at - (0.0, 0.0, top_of(p))
	across = 1 - step(0.6, 0.92, np.abs(n_v[:, 2]))
	move = np.zeros(len(at), F)
	x = k["cross"]
	there = step(0.42, 0.50, 0.5 + 0.8 * noise3(q * (1, 1, 0.7), x["over_m"] * (0.2 if heap_ else 1.0), s0 + 41, 2)) * (1 - 0.8 * scar) * (across if not heap_ else 1.0)
	move += there * cross_beds(q, x, h, s0 + 200) * (0.6 if heap_ else 1.0) * (1 - step(0.01, 0.08, edge))		# (on an arris the layers would be a zip)
	r = k["pits"]
	dry = (1 - step(0.2, 0.5, sky)) * (at[:, 2] > 0.3) * (1 - scar) * step(0.62 - 0.4 * r["share"], 0.72 - 0.4 * r["share"], 0.5 + 0.8 * noise3(q, 2.6, s0 + 24, 2))
	for n, share in enumerate((1.0, 0.45)):
		hold = 1 - step(0.3, 0.55, h / (r["size"] * share))
		if hold.max() > 0 and not heap_ and dry.max() > 0:
			move -= dry * hold * r["deep"] * share * np.sqrt(np.clip((scoops(q, r["size"] * share, s0 + 500 + 20 * n)[0] - 0.25) / 0.75, 0, 1))		# (a bowl cut by a face: its rim is an edge)
	r = k["grain"]
	move += r[0] * noise3(q, 0.30, s0 + 11, 3) * (1 - step(0.07, 0.15, h)) + r[1] * noise3(q, 0.09, s0 + 12, 2) * (1 - step(0.03, 0.06, h))
	soil = step(0.66, 0.88, n_v[:, 2]) * step(0.3, 0.9, sky) * step(0.40, 0.58, 0.5 + 0.8 * noise3(q, 1.3, s0 + 13, 2) + p.get("moss", 0.0))
	move += soil * 0.02
	broken = np.maximum(scar, step(0.5, 0.62, 0.5 + 0.8 * noise3(q, 6.0, s0 + 70, 3)))
	for n, one in enumerate(k.get("facets", ())):		# (a break runs flat, then takes another way: planes, where a smooth wave is dough)
		hold = 1 - step(0.25, 0.5, h / one["size"])
		if hold.max() > 0:
			move += 2 * one["deep"] * planed(q * (1, 1, 0.7) + 0.3 * one["size"] * noise3(q, one["size"] * 2.3, s0 + 60 + n, 2)[:, None], one["size"], s0 + 400 + 20 * n) * hold * (one["least"] + (1 - one["least"]) * broken)
	move *= p.get("carved", 1.0) * (step(-0.35, -0.02, free) * 0.75 + 0.25)
	t = k["tones"]
	fresh = np.clip(scar * (0.8 + 0.4 * noise3(q, 1.6, s0 + 15, 2)) + t["cream"] * step(0.42, 0.66, 0.5 + 0.8 * noise3(q * (1, 1, 0.5), 5.0, s0 + 25, 3)) * (1 - scar), 0, 1)
	rust = np.clip(t["ochre"] * (1 - step(0.2, 0.7, sky)) * step(0.4, 0.62, 0.5 + 0.8 * noise3(q, 3.0, s0 + 17, 3)), 0, 1)
	broad = 0.5 + noise3(q * (1, 1, 0.05), 2.4, s0 + 19, 3)		# (the varnish hangs in curtains from the bed's head, over what has not moved for long)
	reach = t["run_m"] * (0.35 + 1.4 * np.clip(0.5 + noise3(q * (1, 1, 0), 5.0, s0 + 20, 2), 0, 1))
	black = step(0.40, 0.56, broad) * step(*t["flow"], 0.5 + 0.9 * noise3(q * (1, 1, 0.2), 9.0, s0 + 21, 2)) * (1 - step(0.55, 1.0, -q[:, 2] / reach)) * across * (1 - scar)
	low = 0.0 if p.get("on_bed") else 0.3 * (1 - step(0.3, 1.8, at[:, 2] + noise3(at, 1.7, s0 + 27, 2)))
	wet = np.clip(t["dark_runs"] * black * (not heap_) + low, 0, 1)
	return np.stack((move, fresh, rust, soil, wet), 1).astype(F)
