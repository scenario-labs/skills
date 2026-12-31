"""WHAT A BROKEN ROCK IS ASKED, whatever its shape: is there a face everywhere and is each hollow as deep as it was asked (faced), does anything hang, is there a shaft, a plate, do two blocks lie in one plane (they flicker); and of loose stones: does each lie on something (leaning) (scipy, out of Blender; hew.py asks it of the draft, before the fine cut, and of what is written)."""
import numpy as np


def celled(at, tri, lo, n, cell):
	"""Where a closed skin has rock, a cell a spot: each upright line through the cells' middles, in at a face that looks down, out at one that looks up."""
	p = (at[tri] - lo) / cell - 0.5
	x0, x1 = np.ceil(p[:, :, :2].min(1)).astype(int).clip(0), np.minimum(np.floor(p[:, :, :2].max(1)).astype(int), np.array(n[:2]) - 1)
	area = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (p[:, 2, 0] - p[:, 0, 0])
	todo = np.flatnonzero((x1 >= x0).all(1) & (np.abs(area) > 1e-12))
	span = (x1 - x0 + 1)[todo]
	many = span.prod(1)
	face = np.repeat(todo, many)
	k = np.arange(len(face)) - np.repeat(np.cumsum(many) - many, many)
	wide = np.repeat(span[:, 1], many)
	i, j = x0[face, 0] + k // wide, x0[face, 1] + k % wide
	q, a = p[face], area[face]
	e = 1.3e-5
	x, y = i + e, j + 0.7 * e
	w1 = ((x - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (y - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])) / a
	w2 = ((q[:, 1, 0] - q[:, 0, 0]) * (y - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (x - q[:, 0, 0])) / a
	on = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1) & (i >= 0) & (j >= 0) & (i < n[0]) & (j < n[1])
	z = q[:, 0, 2] + w1 * (q[:, 1, 2] - q[:, 0, 2]) + w2 * (q[:, 2, 2] - q[:, 0, 2])
	out = np.zeros((n[0], n[1], n[2] + 1), np.int16)
	np.add.at(out, (i[on], j[on], np.clip(np.ceil(z[on]), 0, n[2]).astype(int)), np.where(a[on] < 0, 1, -1))
	return np.cumsum(out, 2)[:, :, :-1] > 0


def first(at, tri, xs, zs):
	"""How far in a look straight in from the front (along y) meets rock, at each of these evenly spaced x and z: inf where it meets none."""
	q, y, n = (at[tri][:, :, [0, 2]] - (xs[0], zs[0])) / (xs[1] - xs[0], zs[1] - zs[0]), at[tri][:, :, 1], (len(xs), len(zs))
	a, b = np.ceil(q.min(1)).astype(int).clip(0), np.minimum(np.floor(q.max(1)).astype(int), np.array(n) - 1)
	area = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])
	todo = np.flatnonzero((b >= a).all(1) & (np.abs(area) > 1e-12))
	span = (b - a + 1)[todo]
	many = span.prod(1)
	f = np.repeat(todo, many)
	k = np.arange(len(f)) - np.repeat(np.cumsum(many) - many, many)
	i, j = a[f, 0] + k // np.repeat(span[:, 1], many), a[f, 1] + k % np.repeat(span[:, 1], many)
	o = q[f]
	w1 = ((i - o[:, 0, 0]) * (o[:, 2, 1] - o[:, 0, 1]) - (j - o[:, 0, 1]) * (o[:, 2, 0] - o[:, 0, 0])) / area[f]
	w2 = ((o[:, 1, 0] - o[:, 0, 0]) * (j - o[:, 0, 1]) - (o[:, 1, 1] - o[:, 0, 1]) * (i - o[:, 0, 0])) / area[f]
	on = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
	out = np.full(n, np.inf)
	np.minimum.at(out, (i[on], j[on]), y[f[on], 0] + w1[on] * (y[f[on], 1] - y[f[on], 0]) + w2[on] * (y[f[on], 2] - y[f[on], 0]))
	return out


HOLLOWS = ("notch", "brow", "alcove", "shelter")
OPEN_M, OPEN_M2, FOOT_M, CUT = 2.5, 0.3, 2.0, 2 / 3		# (a face farther in than it stands over that place by this much, on so much of it, is no face; the foot is what stands under this height; the least of a hollow asked that is cut)


def faced(at, tri, p, sky_m2=0.0):
	"""IS THERE A FACE EVERYWHERE, AND ARE ITS HOLLOWS CUT. at, tri: a wall seen along y, its foot at height 0; p: the mass (its "hollows"). {"open": where no rock stands behind what one looks at: along the foot, one looks farther in than the face over it stands by OPEN_M; anywhere, one sees through to the air, or past everything the wall has at its deepest; "hollows": each one asked, and how deep it was cut under the face over it}. sky_m2: how large a gap one may see the air through (a rock's "sky_m2": leaning blades stand apart at their heads)."""
	from scipy import ndimage as nd
	d = 0.25
	W, high = p.get("wide_m") or np.ptp(at[:, 0]), p.get("high_m") or at[:, 2].max()
	xs, zs = np.arange(max(at[:, 0].min() + 0.4, -W / 2), min(at[:, 0].max() - 0.4, W / 2), d) + 0.013, np.arange(0.12, min(at[:, 2].max() + 0.5, high), d)		# (what laps past its width or over its head stands in the next piece)
	y = first(at.astype(float), tri, xs, zs)
	some = [q for q in p.get("hollows", ()) if q.get("form") in HOLLOWS]
	free, (X, Z) = np.zeros(y.shape, bool), np.meshgrid(xs, zs, indexing="ij")
	for q in some:
		free |= (np.abs(X - q["at_m"]) < 0.8 * q["wide_m"]) & (Z > q.get("floor_m", 0.0) - 0.5) & (Z < q.get("floor_m", 0.0) + 1.5 * q["high_m"])
	void = np.isinf(y)
	sky = nd.label(np.pad(void, ((1, 1), (0, 1)), constant_values=True))[0]
	thru = void & (sky[1:-1, :-1] != sky[0, -1])		# (shut in by rock: what the sky enters from over the head or past an end is the wall's own line)
	over = (zs > FOOT_M) & (zs < 3 * FOOT_M)
	face = np.where(void | free, np.nan, y)
	mean = np.array([np.median(q[np.isfinite(q)]) if np.isfinite(q).any() else np.inf for q in face[:, over]])
	high = face[:, zs > FOOT_M]
	depth = np.percentile(high[np.isfinite(high)], 98) if np.isfinite(high).any() else np.inf
	low = nd.binary_opening((zs < FOOT_M) & (y > mean[:, None] + OPEN_M) & (y > depth) & ~free, np.ones((3, 1)))		# (a joint that wanders shows a strip of the cleft beside it; blades that lean show one another's feet, no farther in than the wall goes)
	at_most = np.percentile(high[np.isfinite(high)], 99) + OPEN_M if np.isfinite(high).any() else np.inf
	front = np.minimum.accumulate(y[:, ::-1], 1)[:, ::-1]		# (the nearest rock at this height or over it: past a head that is gone one sees the top of the wall, and that is no hole)
	past = ~void & ~free & (y > at_most) & (front < y - OPEN_M) & (np.abs(X) < W / 2 - 1.0)		# (its last metre is ragged, and the next piece stands in it)
	out, (of, many) = [], nd.label(thru | low | past, np.ones((3, 3)))
	for n in range(1, many + 1):
		on = of == n
		if on.sum() * d * d >= OPEN_M2:
			in_ = y[on][np.isfinite(y[on])]
			if not len(in_) and on.sum() * d * d <= sky_m2:
				continue
			out.append({"m2": round(float(on.sum()) * d * d, 1), "along_m": [round(float(X[on].min()), 1), round(float(X[on].max()), 1)], "up_m": [round(float(Z[on].min()), 1), round(float(Z[on].max()), 1)], "rock_at_m": round(float(np.median(in_)), 1) if len(in_) else None})
	cut = []
	for q in some:
		floor, roof = q.get("floor_m", 0.0), q.get("floor_m", 0.0) + q["high_m"]
		steps = q["high_m"] * (0.6 if q["form"] == "alcove" else 0.0)		# (over the steps that lead to it)
		mid, in_, up = np.abs(xs - q["at_m"]) < 0.3 * q["wide_m"], (zs > floor) & (zs < roof - 0.1), (zs > roof + steps + 0.2) & (zs < roof + steps + 2.5)
		if not mid.any() or not up.any() or not in_.any():		# (a hollow that no sample meets is not one that passed)
			cut.append({"form": q["form"], "at_m": q["at_m"], "asked_m": q["deep_m"], "cut_m": 0.0, "unread": "none of it, or nothing over its roof, stands in this mass"})
			continue
		deep = np.max(np.where(void, -99.0, y)[:, in_], 1) - np.min(np.where(void, 99.0, y)[:, up], 1)
		cut.append({"form": q["form"], "at_m": q["at_m"], "asked_m": q["deep_m"], "cut_m": round(float(np.median(deep[mid])), 2)})
	return {"open": sorted(out, key=lambda q: -q["m2"]), "hollows": cut}


SLACK_M, TORN_M2, RAYS = 1.5, 0.3, 6000		# (how far past a hollow's own back, ends and roof a look may still go before it is the void behind the mass; how much of that is a tear)


def torn(at, tri, p):
	"""IS A HOLLOW SHUT, SEEN FROM INSIDE. at, tri, p: as faced(). From three spots in each hollow, a look every way meets rock, or leaves by the mouth (before the face over its roof) or by its floor. One that does neither has gone between two blocks into the void behind the mass: [{"form", "at_m", "m2": how much of it, "view_pct": the most any one spot sees, "at": where the worst lets one through}]. No other test sees it: faced() looks straight in from before the wall, tested() asks for narrow shafts."""
	at, out, cell = at.astype(float), [], 0.125
	k = np.arange(RAYS) + 0.5
	up, turn = 1 - 2 * k / RAYS, np.pi * (1 + 5 ** 0.5) * k
	ways = np.stack((np.sqrt(1 - up ** 2) * np.cos(turn), np.sqrt(1 - up ** 2) * np.sin(turn), up), 1)
	for q in p.get("hollows", ()):
		if q.get("form") not in HOLLOWS:
			continue
		floor, half, high, x0 = q.get("floor_m", 0.0), q["wide_m"] / 2, q["high_m"], q["at_m"]
		roof = floor + high
		fell = [p["high_m"] - o[2] for o in p.get("scars", ()) if abs(o[0] * p["wide_m"] - x0) < half + o[1] / 2 and p["high_m"] - o[2] - o[3] < roof]		# (what of its roof has followed)
		tall = max([roof, *fell]) + SLACK_M
		wide = half + max([0.0, *(abs(o[0] * p["wide_m"] - x0) + o[1] / 2 - half for o in p.get("scars", ()) if p["high_m"] - o[2] - o[3] < roof)]) + 1.0 + SLACK_M
		xs, zs = x0 + np.linspace(-wide - 1.0, wide + 1.0, 81), np.arange(tall + 0.2, tall + 2.2, 0.25)
		over = first(at, tri, xs, zs)
		over = np.where(np.isfinite(over), over, np.nan)
		if np.isnan(over[np.abs(xs - x0) < half]).all():
			out.append({"form": q["form"], "at_m": x0, "m2": 0.0, "unread": "no face over its roof to tell its mouth from"})
			continue
		over = np.nanmin(np.where(np.isnan(over), np.inf, over), 1)
		mouth = float(np.median(over[np.isfinite(over) & (np.abs(xs - x0) < half)]))		# (the face over its roof)
		back = mouth + q["deep_m"] + SLACK_M
		lo = np.array((x0 - wide - 0.5, mouth - 1.0, at[:, 2].min() - 0.5))
		n = np.ceil((np.array((x0 + wide + 0.5, back + 0.5, tall + 0.5)) - lo) / cell).astype(int)
		rock = celled(at, tri, lo, n, cell)
		eye_z, most, all_, where = floor + min(1.6, 0.6 * high), 0.0, 0.0, None
		for s in (-0.55, 0.0, 0.55):
			x = x0 + s * half
			line = rock[int((x - lo[0]) / cell), :, int((eye_z - lo[2]) / cell)]
			free = np.flatnonzero(~line)
			if not len(free):
				continue
			met = np.flatnonzero(line[free[0]:])
			end = free[0] + (met[0] if len(met) else len(line) - free[0])
			eye = np.array((x, max(lo[1] + (end + 0.5) * cell - max(0.35 * q["deep_m"], 0.6), mouth), eye_z))
			on, gone = np.ones(RAYS, bool), np.zeros(RAYS)
			for step_ in np.arange(0.0, 2 * wide + 12.0, 0.8 * cell):
				spot = eye + ways[on] * step_
				left = (spot[:, 1] < mouth - 0.3) | (spot[:, 2] < floor) | ((spot[:, 2] > tall) | (np.abs(spot[:, 0] - x0) > half)) & (spot[:, 1] < np.interp(spot[:, 0], xs, over) + 0.6)		# (past its ends and over it the face stands nearer or farther than over its middle)
				void = ~left & ((spot[:, 1] > back) | (np.abs(spot[:, 0] - x0) > wide) | (spot[:, 2] > tall))
				i = np.clip(((spot - lo) / cell).astype(int), 0, n - 1)
				hit = ~left & ~void & rock[tuple(i.T)]
				ids = np.flatnonzero(on)
				gone[ids[void]] = step_
				on[ids[left | void | hit]] = False
				if not on.any():
					break
			lost = gone > 0
			m2 = float((4 * np.pi / RAYS * np.minimum(gone, wide) ** 2).sum())
			if m2 > most:
				most, all_, where = m2, 100 * lost.mean(), eye + (ways[lost] * gone[lost][:, None]).mean(0)
		if most > TORN_M2:
			out.append({"form": q["form"], "at_m": x0, "m2": round(most, 1), "view_pct": round(float(all_), 1), "at": where.round(1).tolist()})
	return out


def tested(at, tri, rest=None, world=lambda p: np.asarray(p), cell=0.25):
	"""TWO TESTS. (a) What hangs: rock with the void under it whose hold on the rest is less than half its own section, at three necks. (b) A shaft: a void open on the skin, less than 0.6 m across both ways and deeper than 1 m; and what is held by nothing at all. at, tri: closed blocks that overlap. rest(low corner, cells, cell): what stands round them and is not theirs, if anything does; world: from their space to the world, for what is said."""
	from scipy import ndimage as nd
	at = at.astype(float)
	lo = at.min(0) - 1.5
	n = np.ceil((at.max(0) + 1.5 - lo) / cell).astype(int)
	own = celled(at, tri, lo, n, cell)
	all_ = own if rest is None else own | rest(lo, n, cell)
	hangs = []
	far = nd.distance_transform_edt(all_) * cell
	for r in (0.0, 0.25, 0.5, 1.0, 1.5):
		deep = far > r
		mark, many = nd.label(deep)
		if many < 2:
			continue
		size = np.bincount(mark.ravel())
		size[0] = 0
		great = size.argmax()
		rim = np.r_[mark[0].ravel(), mark[-1].ravel(), mark[:, 0].ravel(), mark[:, -1].ravel(), mark[:, :, 0].ravel()]
		good = set(np.unique(rim)) | {great, 0}		# (what reaches the edge of the box goes on past it)
		for k, box in enumerate(nd.find_objects(mark), 1):
			if k in good or size[k] * cell ** 3 < 0.03:
				continue
			box = tuple(slice(max(b.start - 9, 0), b.stop + 9) for b in box)
			here, others_ = mark[box] == k, (mark[box] > 0) & (mark[box] != k)
			mine = nd.distance_transform_edt(~here) * cell
			lump = all_[box] & (mine <= r * 1.8 + cell) & (mine < nd.distance_transform_edt(~others_) * cell)
			if not (lump & own[box]).any():
				continue
			hold = sum(int((np.take(lump, range(1, lump.shape[x]), x) & np.take(all_[box] & ~lump, range(0, lump.shape[x] - 1), x)).sum() + (np.take(lump, range(0, lump.shape[x] - 1), x) & np.take(all_[box] & ~lump, range(1, lump.shape[x]), x)).sum()) for x in range(3))
			section = sorted(int(lump.any(x).sum()) for x in range(3))[1]
			foot = lump & ~np.roll(lump, 1, 2)
			under = np.roll(all_[box], 1, 2)
			void = 1 - float(under[foot].mean())
			if hold < 0.5 * section and void > 0.5:
				where = np.argwhere(lump).mean(0) + [b.start for b in box]
				hangs.append({"m3": round(float(lump.sum()) * cell ** 3, 2), "held_by": round(hold / section, 2), "neck_m": 2 * r, "bodies": hulls(np.argwhere(lump & own[box]) + [b.start for b in box], lo, cell, 0.22, 99.0), "at": world([lo + (where + 0.5) * cell])[0].round(1).tolist()})
	# plates: rock less than half a metre thick that stands out by more than a hand and a forearm over a void: what two cutters left between them
	core = nd.distance_transform_edt(all_) * cell > 0.3
	thin = all_ & own & (nd.distance_transform_edt(~core) * cell > 0.85)
	of, many = nd.label(thin, np.ones((3, 3, 3)))
	plates = []
	for k, box in enumerate(nd.find_objects(of), 1):
		on = of[box] == k
		m3 = float(on.sum()) * cell ** 3
		if m3 < 0.06:
			continue
		box = tuple(slice(max(b.start - 2, 0), b.stop + 2) for b in box)
		on = of[box] == k
		foot = on & ~np.roll(on, 1, 2)
		if 1 - float(np.roll(all_[box], 1, 2)[foot].mean()) > 0.5:
			where = np.argwhere(on) + [b.start for b in box]
			plates.append({"m3": round(m3, 2), "plate": True, "bodies": hulls(where, lo, cell, 0.3, 1.0), "at": world([lo + (where.mean(0) + 0.5) * cell])[0].round(1).tolist()})
	# the shafts: what a ball of 0.6 m does not enter, open on the air, and its bottom farther than 1 m from where it does
	air = ~all_
	wide = nd.distance_transform_edt(np.pad(air, 1, constant_values=True))[1:-1, 1:-1, 1:-1] * cell > 0.3
	mark, many = nd.label(wide)
	size = np.bincount(mark.ravel())
	size[0] = 0
	open_ = mark == size.argmax()
	from_ = nd.distance_transform_edt(~open_) * cell - 0.3
	of, many = nd.label(air & (from_ > cell))
	shafts = []
	for k, box in enumerate(nd.find_objects(of), 1):
		on = of[box] == k
		deep = float(from_[box][on].max())
		if deep < 1.0 + cell:
			continue
		mouth = np.argwhere(on & (from_[box] < 3 * cell))
		if not len(mouth):
			continue		# (shut in the rock: nobody sees it)
		long = float(np.ptp(mouth, axis=0).max() * cell)
		if long < 1.6:		# (longer, it is a joint that gapes)
			where = mouth.mean(0) + [b.start for b in box]
			shafts.append({"deep_m": round(deep, 1), "mouth_m": round(long, 1), "bodies": hulls(np.argwhere(on & (from_[box] > 2 * cell)) + [b.start for b in box], lo, cell, 0.3, 1.0), "at": world([lo + (where + 0.5) * cell])[0].round(1).tolist()})
	hangs.sort(key=lambda q: -q["m3"])
	return {"passed": not hangs and not shafts and sum(q["m3"] for q in plates) < 0.5, "plates": plates, "hangs": hangs, "shafts": sorted(shafts, key=lambda q: -q["deep_m"]), "m3": round(float(own.sum()) * cell ** 3)}


def spots(at, tri, own, apart, seed=0):
	"""Points strewn evenly on a skin, one for apart x apart metres: where, the way the face looks, whose they are."""
	p = at[tri].astype(float)
	n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
	big = np.linalg.norm(n, axis=1)
	rng = np.random.default_rng(seed)
	many = big / 2 / apart ** 2
	f = np.repeat(np.arange(len(tri)), np.floor(many + rng.random(len(tri))).astype(int))
	a, b = rng.random((2, len(f)))
	flip = a + b > 1
	a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
	return p[f, 0] * (1 - a - b)[:, None] + p[f, 1] * a[:, None] + p[f, 2] * b[:, None], n[f] / np.maximum(big[f], 1e-12)[:, None], own[f]


FLUSH_M, FLUSH_DEG, FLUSH_M2 = 0.03, 7.0, 0.02		# (nearer than this, turned the same way within this, on more than a palm: the two skins pass through one another, and flicker)


def flush(at, tri, own, looked=None, back=0.14, apart=0.05):
	"""TWO BLOCKS THAT LIE IN ONE PLANE where both are seen (looked: the triangles somebody can look at). [{m2, blocks, at, block: the one to set back, bodies: what to take from it: the patch, this deep under the lower of the two}]. own: whose each triangle is."""
	from scipy.spatial import ConvexHull, cKDTree
	from scipy import ndimage as nd
	looked = np.ones(len(tri), bool) if looked is None else np.asarray(looked) > 0
	p, n, i = spots(at, tri[looked], own[looked], apart)
	lo = at.min(0).astype(float) - 0.3
	size = np.ceil((at.max(0) + 0.3 - lo) / 0.1).astype(int)
	rock = celled(at.astype(float), tri, lo, size, 0.1)
	of, _ = nd.label(~rock)
	cell = tuple(np.clip(((p + 0.1 * n - lo) / 0.1).astype(int), 0, size - 1).T)
	seen = np.flatnonzero((of[cell] == of[0, 0, -1]) & (p[:, 2] > -0.3))
	del rock, of
	if not len(seen):
		return []
	p, n, i = p[seen], n[seen], i[seen]
	near, who = cKDTree(p).query(p, 24, distance_upper_bound=1.6 * apart, workers=4)
	ok = np.isfinite(near)
	who = np.where(ok, who, 0)
	ok &= (i[who] != i[:, None]) & ((n[who] * n[:, None]).sum(2) > np.cos(np.radians(FLUSH_DEG)))
	off = ((p[who] - p[:, None]) * n[:, None]).sum(2)
	ok &= np.abs(off) < FLUSH_M
	a, b = np.nonzero(ok)
	b = who[a, b]
	pair = np.minimum(i[a], i[b]) * 100000 + np.maximum(i[a], i[b])
	out = []
	for one in np.unique(pair):
		s = np.unique(a[pair == one])
		key = np.floor(p[s] / 0.2).astype(int)
		key -= key.min(0) - 1
		box = np.zeros(key.max(0) + 2, bool)
		box[tuple(key.T)] = True
		patch = nd.label(box, np.ones((3, 3, 3)))[0][tuple(key.T)]
		for k in np.unique(patch):
			q = s[patch == k]
			m2 = len(q) / 2 * apart ** 2
			if m2 < FLUSH_M2:
				continue
			two, mid, no = np.unique(i[q]), p[q].mean(0), n[q].mean(0)
			no /= np.linalg.norm(no)
			high = [(((p[q] - mid) @ no)[i[q] == t]).mean() if (i[q] == t).any() else 0.0 for t in two]
			lose = int(two[int(np.argmin(high))])		# (the lower one goes back: most of its scar stands behind the other)
			flat = p[q] - ((p[q] - mid) @ no)[:, None] * no
			u = np.cross(no, (0.31, 0.17, 0.93))
			u /= np.linalg.norm(u)
			v = np.cross(no, u)
			ring = [(x * u + y * v) for x, y in ((np.cos(t), np.sin(t)) for t in np.arange(8) * np.pi / 4)]
			flat = np.concatenate([flat + 0.12 * w for w in ring])
			flat = flat[ConvexHull(np.stack((flat @ u, flat @ v), 1)).vertices]
			low = ((p[q] - mid) @ no).min() - back
			in_ = mid + (flat - mid) * np.maximum(0.3, 1 - 0.1 / np.maximum(np.linalg.norm(flat - mid, axis=1), 0.1))[:, None]
			out.append({"m2": round(float(m2), 3), "blocks": two.tolist(), "block": lose, "at": mid.round(2).tolist(), "bodies": [{"corners": np.concatenate((flat + 0.25 * no, in_ + low * no)).round(3).tolist(), "g": no.round(4).tolist()}]})
	return sorted(out, key=lambda q: -q["m2"])


LEAN_M = 0.06		# (a stone touches what is this near: its breaks took a little of what it lay on)


def leaning(at, tri, own, wall=True, only=None):
	"""LOOSE STONES: each lies on the ground or on others, at three points at least, its weight between them. [{block, m3, touches, off_m: how far its weight falls outside them, drop_m: how far down it would touch something}]. only: the stones that are asked (all)"""
	from scipy.spatial import ConvexHull, cKDTree
	p, n, i = spots(at, tri, own, 0.05)
	back, tree, out = at[:, 1].max(), cKDTree(p), []
	for one in np.unique(own) if only is None else np.intersect1d(own, only):
		f = at[tri[own == one]].astype(float)
		m3 = np.einsum("ij,ij->i", f[:, 0], np.cross(f[:, 1], f[:, 2])) / 6
		if f[:, :, 2].min() < -0.05 and f[:, :, 2].mean() < 0.05:
			continue		# (more than half in the ground)
		mid = (f.sum(1) / 4 * m3[:, None]).sum(0) / max(m3.sum(), 1e-9)
		mine = i == one
		q = p[mine & (n[:, 2] < 0.35)]
		near = np.array([len(x) for x in tree.query_ball_point(q, LEAN_M)]) - np.array([len(x) for x in cKDTree(p[mine]).query_ball_point(q, LEAN_M)]) > 0
		near |= (q[:, 2] < LEAN_M) | (wall & (q[:, 1] > back - LEAN_M))
		t = q[near][:, :2]
		off = 9.0
		if len(t) >= 3 and np.linalg.svd(t - t.mean(0), compute_uv=False)[1] > 0.02:
			off = float((ConvexHull(t).equations @ np.r_[mid[:2], 1]).max())
		if off > 0.05 * np.ptp(f.reshape(-1, 3), axis=0).max():
			low = p[(~mine) & (n[:, 2] > 0.1)]
			under, drop = cKDTree(low[:, :2]) if len(low) else None, q[:, 2].min()
			if under is not None:
				for s, x in zip(q, under.query_ball_point(q[:, :2], 0.05)):
					x = [low[y, 2] for y in x if low[y, 2] < s[2] + 0.02]
					if x:
						drop = min(drop, s[2] - max(x))
			out.append({"block": int(one), "m3": round(float(m3.sum()), 3), "touches": len(t), "off_m": round(off, 2), "drop_m": round(float(max(drop, 0.0)), 3), "at": mid.round(1).tolist(), "bodies": []})
	return out


def hulls(cells, lo, cell, grown, long):
	"""The bodies that hold these cells, none longer than so many metres: the corners of each."""
	from scipy.spatial import ConvexHull
	out, key = [], np.floor(cells * cell / long).astype(int)
	for one in np.unique(key, axis=0):
		q = cells[(key == one).all(1)]
		q = (q[:, None] + np.array([(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)])).reshape(-1, 3) * cell + lo
		q = q[ConvexHull(q).vertices]
		mid = q.mean(0)
		out.append((mid + (q - mid) * (1 + grown / np.maximum(np.linalg.norm(q - mid, axis=1), 0.1))[:, None]).round(3).tolist())
	return out
