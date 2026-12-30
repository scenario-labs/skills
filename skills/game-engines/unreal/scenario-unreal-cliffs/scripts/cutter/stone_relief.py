"""THE RELIEF OF A STONE AS NUMBERS: noise, plates, cracks, chips, and the slate made of them. numpy alone: used in Blender (rock_steps.py, refine_steps.py) and out of it (the cliffs: cliff_skin.py)."""
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")		# (its own threads under ours stop the machine for minutes)
import numpy as np

import places

F, U32 = np.float32, np.uint32
CLOCK = time.time()


def tell(*words):
	print("REFINE %6.1f s" % (time.time() - CLOCK), *words, flush=True)


def hashed(ix, iy, seed, iz=None):
	with np.errstate(over="ignore"):
		h = np.asarray(ix).astype(np.int64).astype(U32) * U32(374761393) + np.asarray(iy).astype(np.int64).astype(U32) * U32(668265263) + U32(seed * 1442695 & 0xffffffff)
		if iz is not None:
			h = h + np.asarray(iz).astype(np.int64).astype(U32) * U32(2147483647 - 1234567)
		h = (h ^ (h >> U32(13))) * U32(1274126177)
		h = (h ^ (h >> U32(15))) * U32(2246822519)
		h ^= h >> U32(16)
	return h.astype(F) / F(4294967296.0)


def noise3(p, size, seed, octaves=3):
	def job(s):
		total, k = 0, 1.0
		q = p[s] / size
		for o in range(octaves):
			w = q * (2 ** o) + 17.3 * o
			i = np.floor(w).astype(np.int64)
			f = (w - i).astype(F)
			f = f * f * (3 - 2 * f)
			got = 0
			for x in (0, 1):
				for y in (0, 1):
					for z in (0, 1):
						k3 = (f[:, 0] if x else 1 - f[:, 0]) * (f[:, 1] if y else 1 - f[:, 1]) * (f[:, 2] if z else 1 - f[:, 2])
						got = got + k3 * hashed(i[:, 0] + x, i[:, 1] + y, seed + 31 * o, i[:, 2] + z)
			total = total + k * (got - 0.5)
			k *= 0.5
		return total.astype(F)
	return spread(job, len(p))


def spread(job, n, size=250000):
	"""job(slice) over n in threads; its answers set end to end."""
	if n <= size:
		return job(slice(0, n))
	parts = [slice(i, min(i + size, n)) for i in range(0, n, size)]
	with ThreadPoolExecutor(int(places.said("THREADS"))) as pool:
		got = list(pool.map(job, parts))
	return tuple(np.concatenate(one) for one in zip(*got)) if isinstance(got[0], tuple) else np.concatenate(got)


def step(a, b, x):		# (b under a: it falls)
	t = np.clip((x - a) / (b - a), 0, 1)
	return t * t * (3 - 2 * t)


def normals(at, tri):
	a, b, d = (at[tri[:, k]] for k in range(3))
	n = np.cross(b - a, d - a)
	out = np.stack([np.bincount(tri.ravel(), np.repeat(n[:, k], 3), len(at)) for k in range(3)], 1)
	return (out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]).astype(F)


def plates_of(u, w, b, thick, plate, seed):
	"""A solid of beds: which bed a point is in, and in which plate of that bed. How far out this plate stands (0 to 1), how far one is from its joint (in plates), how far from the bed's own planes (0 at one, 1 at its middle)."""
	def job(s):
		q = b[s] / thick
		i = np.floor(q)
		cut = i + 0.12 + 0.76 * hashed(i, i * 0, seed)
		up = q >= cut
		k = i + up
		lo = np.where(up, cut, i - 1 + 0.12 + 0.76 * hashed(i - 1, i * 0, seed))
		hi = np.where(up, i + 1 + 0.12 + 0.76 * hashed(i + 1, i * 0, seed), cut)
		inside = np.minimum(q - lo, hi - q) / (hi - lo) * 2
		big = plate * (0.55 + 1.3 * hashed(k, k * 0, seed + 3))
		x, y = u[s] / big + 91.7 * hashed(k, k * 0, seed + 5), w[s] / big + 57.3 * hashed(k, k * 0, seed + 6)
		ix, iy = np.floor(x), np.floor(y)
		f1, f2, cx, cy = np.full(len(x), 9, F), np.full(len(x), 9, F), np.zeros(len(x)), np.zeros(len(x))
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				jx, jy = ix + dx, iy + dy
				d = np.hypot(x - jx - hashed(jx, jy, seed + 11, k), y - jy - hashed(jx, jy, seed + 12, k)).astype(F)
				near = d < f1
				f2 = np.where(near, f1, np.minimum(f2, d))
				cx, cy, f1 = np.where(near, jx, cx), np.where(near, jy, cy), np.where(near, d, f1)
		return hashed(cx, cy, seed + 21, k), (f2 - f1).astype(F), inside.astype(F)
	return spread(job, len(b))


def lattice(u, v, cell, seed):
	"""Joints across the beds: long cells, each corner thrown aside. How far one is from the nearest joint (metres), and a number of the cell."""
	def job(s):
		x, y = u[s] / cell[0], v[s] / cell[1]
		ix, iy = np.floor(x), np.floor(y)
		f1, f2, best = np.full(len(x), 9, F), np.full(len(x), 9, F), np.zeros(len(x), F)
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				jx, jy = ix + dx, iy + dy
				d = (np.abs(x - jx - hashed(jx, jy, seed)) + 0.6 * np.abs(y - jy - hashed(jx, jy, seed + 1))).astype(F)
				near = d < f1
				f2 = np.where(near, f1, np.minimum(f2, d))
				best, f1 = np.where(near, hashed(jx, jy, seed + 2), best), np.where(near, d, f1)
		return ((f2 - f1) * 0.5 * cell[0]).astype(F), best
	return spread(job, len(u))


def scoops(p, size, seed):
	"""Shells struck from the stone: round bites of every size. How deep (0 to 1), how far from the bite's middle."""
	def job(s):
		q = p[s] / size
		i = np.floor(q)
		best, way = np.zeros(len(q), F), np.zeros(len(q), F)
		for x in (-1, 0, 1):
			for y in (-1, 0, 1):
				for z in (-1, 0, 1):
					a, b, d = i[:, 0] + x, i[:, 1] + y, i[:, 2] + z
					o = np.stack([hashed(a, b, seed + n, d) for n in range(3)], 1)
					r = 0.35 + 0.65 * hashed(a, b, seed + 4, d)
					far = np.linalg.norm(q - np.stack((a, b, d), 1) - o, axis=1) / r
					deep = np.maximum(0, 1 - far * far) * r * (hashed(a, b, seed + 5, d) < 0.6)
					on = deep > best
					best, way = np.where(on, deep, best).astype(F), np.where(on, far, way).astype(F)
		return best, way
	return spread(job, len(p))


def slate(c, p, at, more, n_v, h):
	"""At each spot of the stone: how far out it stands (metres), and its four matters. h: the finest edge the mesh has there, nothing finer is asked of it."""
	free, stock_fresh, seed, bed, edge, seen, sky = more.T
	s0 = p["seed"]
	dip = math.radians(c["dip_deg"]) if not p.get("heap") else 0
	u, v = at[:, 0] * math.cos(dip) + at[:, 2] * math.sin(dip), -at[:, 0] * math.sin(dip) + at[:, 2] * math.cos(dip)
	w = at[:, 1]
	if p.get("heap"):		# (a fallen slab has its beds along its own flat side, whatever way it lies)
		v = v * 0.9 + 0.35 * u * np.sin(seed) + 0.35 * w * np.cos(seed * 1.7)
	# the beds bend, pinch and part: their coordinate is warped at three sizes, and no two blocks agree exactly
	v = v + bed + 0.55 * noise3(at, 7.0, s0 + 1, 2) + 0.16 * noise3(at, 1.7, s0 + 2, 2) + 0.03 * noise3(at, 0.4, s0 + 3, 2)
	flat = np.abs(n_v[:, 2])
	across = 1 - step(0.55, 0.9, flat)		# (a bed shows its edge on a face, its back on a ledge)
	k = c["broken"]
	block = hashed(seed, seed * 0, s0 + 9)
	broken = step(k["sound"] - 0.16, k["sound"] + 0.2, 0.5 + 0.75 * noise3(at, k["size_m"], s0 + 4, 3) + 0.34 * (block - 0.5) + 1.2 * np.clip(edge, 0, 0.2))
	move, fell, lifted = np.zeros(len(at), F), np.zeros(len(at), F), np.zeros(len(at), F)
	fine = np.zeros(len(at), F)
	for n, one in enumerate(c["beds"]):
		hold = 1 - step(0.55, 1.1, h / one["thick"]) if n else 1.0
		if np.isscalar(hold) or hold.max() > 0:
			o, joint, inside = plates_of(u, w, v, one["thick"], one["plate"], s0 + 40 * n + 50)
			much = one["least"] + (1 - one["least"]) * broken
			stands = np.where(o > 0.86, 1.0, np.where(o < 0.24, -0.9, 0.55 * (o - 0.5)))		# (most plates nearly flush, a few lifted, a few gone)
			lip = np.where(inside < 0.25, inside / 0.25, 1) ** 0.6 * 0.35 + 0.65
			d = one["out"] * much * hold * (across * stands * lip + (1 - across) * 0.45 * (stands - 0.3))
			d -= one["out"] * 0.5 * much * hold * (1 - step(0, 0.10, joint)) * (0.3 + 0.7 * across) * (o > 0.35)
			move += d
			fell = np.maximum(fell, (o < 0.24) * much * hold * (1.0 if n < 2 else 0.4))
			lifted = np.maximum(lifted, (o > 0.86) * much * hold)
			if n:
				fine += (1 - np.minimum(inside * 2.2, 1)) * much * hold
	# joints across the sound faces: hairlines, some open
	k = c["cracks"]
	face = np.where(np.abs(n_v[:, 0]) > np.abs(n_v[:, 1]), w, u) + 0.12 * noise3(at, 1.1, s0 + 6, 2)
	gap, cell = lattice(face + 31 * block, v, k["cell"], s0 + 200)
	wide = np.maximum(k["wide"], 2.4 * h)
	open_ = (cell < k["share"]) * step(0.38, 0.6, 0.5 + noise3(at, 2.6, s0 + 7, 2))
	crack = np.maximum(0, 1 - gap / wide) * open_ * across
	move -= k["deep"] * crack * np.minimum(1, 0.03 / wide + 0.5)
	move += 0.025 * (cell - 0.5) * across		# (each panel a hair in or out: the light takes them apart)
	# chips on the edges
	k = c["chips"]
	sharp = step(0.035, 0.16, edge)
	bite, way = scoops(np.stack((u, w, 2.3 * v), 1), k["size_m"], s0 + 300)
	small, way2 = scoops(np.stack((u, w, 2.8 * v), 1), k["size_m"] * 0.35, s0 + 320)
	hold = 1 - step(0.06, 0.12, h)
	move -= sharp * (k["deep"] * bite + 0.18 * k["deep"] * small * hold)
	move += sharp * 0.004 * np.sin(way * 21) * (bite > 0.05) * (1 - step(0.02, 0.035, h))
	# the weather: broad hollows, and a grain where the mesh holds it
	move += 0.10 * noise3(at, 2.3, s0 + 8, 2)
	move += 0.012 * noise3(at, 0.16, s0 + 11, 2) * (1 - step(0.04, 0.09, h)) * (0.4 + 0.6 * broken)
	soil = step(0.62, 0.86, n_v[:, 2]) * step(0.3, 0.9, sky) * step(0.36, 0.55, 0.5 + 0.8 * noise3(at, 1.3, s0 + 12, 2) + 0.25 * (at[:, 2] > 4))
	move *= 1 - 0.72 * soil
	move += soil * (0.035 + 0.05 * noise3(at, 0.3, s0 + 13, 2))
	move *= step(-0.35, -0.02, free) * 0.75 + 0.25
	# the matters
	near_joint = 1 - step(0.02, 0.5, np.abs(free))
	young = np.clip(0.75 * fell + 0.8 * sharp * (bite > 0.12) * (block > 0.35) + 0.55 * (block > 0.8) * stock_fresh, 0, 1) * step(0.3, 0.6, 0.5 + 0.7 * noise3(at, 3.1, s0 + 14, 2))
	drip = 0.5 + noise3(at * (1, 1, 0.12), 0.55, s0 + 15, 3)
	rust = np.clip((near_joint * 0.9 + 0.7 * crack + 0.45 * step(0.52, 0.72, drip) * across) * step(0.5, 0.75, 0.5 + 0.8 * noise3(at, 3.7, s0 + 16, 2)), 0, 1)
	foot = 1 - step(0.35, 1.5, at[:, 2] + 0.9 * noise3(at, 1.6, s0 + 17, 2))
	seep = step(0.6, 0.72, 0.5 + noise3(at * (1, 1, 0.06), 1.5, s0 + 18, 2)) * step(0.62, 0.72, 0.5 + 0.8 * noise3(at, 8.0, s0 + 19, 2)) * across
	wet = np.clip(0.8 * foot + seep, 0, 1)
	return np.stack((move, young, rust, soil, wet), 1).astype(F)


def divided(at, tri, more, wanted, relief, small, coarse=False):
	"""Cut where an edge is too long for its place, and again, finer, only where the relief steps along it. wanted(at, more): the edge where the stone is even, small of it where it steps; relief(at, more, normals, h)."""
	n_v = normals(at, tri)
	at = at.astype(F)
	look = lambda a, m, n: relief(a, m, n, small * wanted(a, m))
	told = look(at, more, n_v)
	for turn in range(16):
		e = np.stack((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]), 1)
		key, back = np.unique((e.min(2) * len(at) + e.max(2)).ravel(), return_inverse=True)
		back = back.reshape(-1, 3)
		a, b = key // len(at), key % len(at)
		mid = (at[a] + at[b]) / 2
		long_, want = np.linalg.norm(at[a] - at[b], axis=1), 1.4 * wanted(mid, np.maximum(more[a], more[b]))
		cut = long_ > want
		if turn > 2 and not coarse:
			cut |= (long_ > small * want) & (np.abs(told[a, 0] - told[b, 0]) > np.maximum(0.3 * long_, 0.12 * small * want))
		if cut.sum() < 50:
			break
		new = np.full(len(key), -1)
		new[cut] = len(at) + np.arange(cut.sum())
		a, b, mid = a[cut], b[cut], mid[cut]
		pa, pb = mid - ((mid - at[a]) * n_v[a]).sum(1)[:, None] * n_v[a], mid - ((mid - at[b]) * n_v[b]).sum(1)[:, None] * n_v[b]
		soft = np.clip((n_v[a] * n_v[b]).sum(1) * 2 - 1, 0, 1)[:, None]		# (an edge of the block stays an edge)
		nn = n_v[a] + n_v[b]
		half = (more[a] + more[b]) / 2
		place, lean = (mid + 0.5 * soft * ((pa + pb) / 2 - mid)).astype(F), nn
		at = np.concatenate((at, place))
		n_v = np.concatenate((n_v, (lean / np.maximum(np.linalg.norm(lean, axis=1), 1e-9)[:, None]).astype(F)))
		half[:, 2:4] = more[a, 2:4]
		more = np.concatenate((more, half))
		told = np.concatenate((told, look(at[-len(a):], half, n_v[-len(a):])))
		m = new[back]
		marks = (m >= 0).sum(1)
		out = [tri[marks == 0]]
		for count in (1, 2, 3):
			on = np.flatnonzero(marks == count)
			if not len(on):
				continue
			g = m[on] >= 0
			first = np.argmax(g, 1) if count == 1 else (np.argmin(g, 1) + 1) % 3 if count == 2 else np.zeros(len(on), np.int64)
			ix = (first[:, None] + np.arange(3)) % 3
			r = np.arange(len(on))[:, None]
			v, w = tri[on][r, ix], m[on][r, ix]
			P = {0: v[:, 0], 1: v[:, 1], 2: v[:, 2], 3: w[:, 0], 4: w[:, 1], 5: w[:, 2]}
			for f in {1: ((0, 3, 2), (3, 1, 2)), 2: ((3, 1, 4), (0, 3, 4), (0, 4, 2)), 3: ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))}[count]:
				out.append(np.stack([P[k] for k in f], 1))
		tri = np.concatenate(out)
	return at, tri, more, n_v, told


def moved(at, tri, n_v, told):
	"""The points set out, the steps kept off saw teeth, no triangle turned inside out."""
	move, e = told[:, 0], np.unique(np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), 1), axis=0)
	many = np.maximum(np.bincount(e.ravel(), minlength=len(at)), 1)
	around = lambda x: (np.bincount(e[:, 0], x[e[:, 1]], len(at)) + np.bincount(e[:, 1], x[e[:, 0]], len(at))) / many
	move = 0.75 * move + 0.25 * around(move)
	flat = np.abs(n_v[:, 2])
	way = np.where((flat > 0.75)[:, None], n_v, n_v * (1, 1, 0.45))		# (a bed slides out along itself)
	face = lambda v: np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]])
	was = face(at)
	for turn in range(14):
		out = at + way * move[:, None]
		bad = (face(out) * was).sum(1) < 0
		if not bad.any():
			break
		on = np.zeros(len(at), bool)
		on[tri[bad]] = True
		on |= np.bincount(e[:, 0], on[e[:, 1]], len(at)) + np.bincount(e[:, 1], on[e[:, 0]], len(at)) > 0
		move = np.where(on, 0.9 * around(move), move)
	tell("turned inside out:", int(bad.sum()), "of", len(tri))
	return out.astype(F)


def even_normals(at, tri):
	"""A point's normal by the angle of each triangle at it: along a sharp edge every point leans the same way (by area they lean in turn, and the edge comes out as a saw)."""
	p = at[tri]
	n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
	n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
	out = np.zeros((len(at), 3))
	for k in range(3):
		a, b = p[:, (k + 1) % 3] - p[:, k], p[:, (k + 2) % 3] - p[:, k]
		w = np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12), -1, 1))
		for x in range(3):
			out[:, x] += np.bincount(tri[:, k], n[:, x] * w, len(at))
	return (out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]).astype(F)
