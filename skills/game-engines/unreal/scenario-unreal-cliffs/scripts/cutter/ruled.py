"""NO RAIL ON A WALL: every upright edge of a finished wall that runs straight past what its beds allow, found as an eye finds it.

	python Tools/forms/ruled.py <finished.glb> [more.glb ...]		says the longest lines of each; exit 1 when one passes RULED_M away from the ends

The wall is seen from before it, a depth each CELL. An edge is where the depth jumps by STEP_M within three hands across, thinned to its steepest cell; the lines are looked for at every lean up to LEAN_DEG, in strips STRAIGHT_M wide, a break shorter than SHUT_M (a notch, a shadow) not ending one.
WHY		A joint through beds stops at a bed or jumps aside there: a straight dark line of 12 m beside a fall was one plane left between two masses.
AND IN THE FINE CUT	A draft that held was refused eight minutes later: its skin is a third of a metre coarse, so its arrises waver by a hand and are told in two; cut at their true fineness the same planes meet in one true line, and the small breaks along it are lower than SHUT_M. So the last stage breaks what it draws (struck, called by hew.py, the measure asked again after it).
THE ENDS	within END_M of the piece's own ends a line is told apart: the neighbour covers it, and who lays a piece free at its end asks for it."""
import json, os, struct, sys

import numpy as np

CELL, STEP_M, STRAIGHT_M, SHUT_M, LEAN_DEG, END_M = 0.05, 0.18, 0.07, 0.6, 16.0, 1.4
RULED_M = 8.0		# (chosen: some three to four beds of the white limestone; what the finished walls held before was 9.8 to 28.5)


def glb(path):
	"""A piece as it is laid: points (x along the wall, y into it, z up) and triangles."""
	with open(path, "rb") as f:
		b = f.read()
	n = struct.unpack("<I", b[12:16])[0]
	said, start = json.loads(b[20:20 + n]), 28 + n
	def told(i):
		a = said["accessors"][i]
		v, kind, many = said["bufferViews"][a["bufferView"]], {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
		step, size = v.get("byteStride") or np.dtype(kind).itemsize * many, np.dtype(kind).itemsize * many
		raw = np.frombuffer(b, np.uint8, v["byteLength"], start + v.get("byteOffset", 0))[a.get("byteOffset", 0):]
		return np.frombuffer(np.lib.stride_tricks.as_strided(raw, (a["count"], step), (step, 1))[:, :size].tobytes(), kind).reshape(-1, many)
	p = said["meshes"][0]["primitives"][0]
	v = told(p["attributes"]["POSITION"]).astype(float)
	return np.c_[v[:, 0], -v[:, 2], v[:, 1]], told(p["indices"]).reshape(-1, 3).astype(np.int64)


def highest(g, k):
	"""The highest of 2k + 1 cells across, a cell."""
	out = g.copy()
	for s in range(1, k + 1):
		out[s:] = np.maximum(out[s:], g[:-s])
		out[:-s] = np.maximum(out[:-s], g[s:])
	return out


def lines(y, xs, zs, least_m=3.0):
	"""The upright edges of a wall seen as depths y [across, up]: [{long_m, at_m: along the wall at its own middle, leans, foot_m, side}], the longest first. numpy alone: the cutter asks it too, in Blender."""
	k, jump, up, out = max(1, int(round(0.15 / (xs[1] - xs[0])))), np.zeros(y.shape), float(zs[1] - zs[0]), []
	jump[k:-k] = y[2 * k:] - y[:-2 * k]
	jump = np.nan_to_num(jump)
	for side in (1, -1):
		g = np.where(side * jump > STEP_M, side * jump, 0)
		i, j = np.nonzero((g >= highest(g, k) - 1e-6) & (g > 0))
		if not len(i):
			continue
		some = []
		for lean in np.tan(np.radians(np.arange(-LEAN_DEG, LEAN_DEG + 0.1, 0.5))):
			c = xs[i] - lean * (zs[j] - zs.mean())
			b = np.floor(c / STRAIGHT_M).astype(int)
			b -= b.min()
			on = np.zeros((b.max() + 2, len(zs)), bool)
			on[b, j] = on[b + 1, j] = True
			n, z = np.nonzero(on)		# (row by row, its cells in order: a run ends where the next cell is farther than a notch)
			new = np.r_[True, (n[1:] != n[:-1]) | ((z[1:] - z[:-1]) * up > SHUT_M + up + 1e-6)]
			first_, last = np.flatnonzero(new), np.r_[np.flatnonzero(new)[1:] - 1, len(n) - 1]
			long_ = (z[last] - z[first_] + 1) * up
			for m in np.flatnonzero(long_ > least_m):
				foot = zs[z[first_[m]]]
				some.append((long_[m], n[first_[m]] * STRAIGHT_M + c.min() + lean * (foot + long_[m] / 2 - zs.mean()), lean, foot))
		some.sort(reverse=True)
		kept = []
		for q in some:
			if all(abs(q[1] - o[1]) > 0.5 or abs(q[3] + q[0] / 2 - o[3] - o[0] / 2) > (q[0] + o[0]) / 2 for o in kept):
				kept.append(q)
		out += [{"long_m": round(float(q[0]), 1), "at_m": round(float(q[1]), 2), "leans": round(float(q[2]), 3), "foot_m": round(float(q[3]), 1), "side": side} for q in kept]
	return sorted(out, key=lambda q: -q["long_m"])


def ruled(at, tri, least_m=3.0):
	"""lines() of a finished wall, each told whether it is at the piece's own end ("end")."""
	from rock_tests import first
	xs, zs = np.arange(at[:, 0].min() + 0.3, at[:, 0].max() - 0.3, CELL) + 0.007, np.arange(0.1, at[:, 2].max() - 0.05, CELL)
	y = first(at, tri, xs, zs)
	return [{**q, "end": bool(q["at_m"] < xs[0] + END_M or q["at_m"] > xs[-1] - END_M)} for q in lines(np.where(np.isfinite(y), y, np.nan), xs, zs, least_m)]


def sized(own, least, most, power=2.2):
	"""A size of a break: many small, few large (how many are over s falls as s to the power - 1)."""
	a, b = least ** (1 - power), most ** (1 - power)
	return (a + own.random() * (b - a)) ** (1 / (1 - power))


def wedge(own, high, most_in):
	"""WHAT LEAVES AN ARRIS, seen from before the face: corners (out of the edge, over the foot), closed and convex, run on past the edge. A bed gives one side of it and one alone, the others are breaks aslant: a box with a level head, a level foot and an upright back is a tooth, and a row of them a battlement.
	foot	on a bed, under a break that leans out over it (two of three): a small overhang
	head	under a bed that held, over a break that comes out to the edge
	none	between two breaks that meet inside the rock"""
	kind = own.choice(("foot", "head", "none"), p=(0.62, 0.23, 0.15))
	steep = np.tan(np.radians(own.uniform(38, 72) if high > 0.7 else own.uniform(22, 68)))
	q = own.uniform(0.2, 0.45) if kind == "none" else 0.0
	in_, out = min(high * (1 - q) / steep, most_in), 0.5
	rise = high * (1 - q) / in_		# (metres up a metre out, of the long break)
	some = [(out, high + out * rise), (-in_, q * high)] if high < 0.35 else None
	if some is None:		# (its inner tip stayed: a steep break stops the long one. Run to their point, two breaks leave a paper dart)
		t = own.uniform(0.3, 0.65)
		u = -in_ * (1 - t)
		some = [(out, high + out * rise), (u, (q + t * (1 - q)) * high), (max(-in_, u + own.uniform(-0.28, 0.2) * t * high), q * high)]
	low = -out * q * high / in_ if q else -out * own.uniform(-0.05, 0.05)		# (the lower break, or the bed)
	at = np.array([*some, *([(0.0, 0.0)] if not q and abs(low) < 1e-9 else []), (out, low)])
	return (at * (1, -1) + (0, high))[::-1] if kind == "head" else at		# (its corners go round one way: down the inside, then out along the foot)


def struck(at, tri, found, levels, seed):
	"""What parts these lines where they stand, on the finished blocks: for each, a wedge lost at a bed near its middle and a flake or two beside it, so that the line ends there. levels: the beds, metres up. [corners of a closed convex body]"""
	from rock_tests import first
	own, out = np.random.default_rng(seed), []
	for q in found:
		many = max(1, int(np.ceil(q["long_m"] / (0.72 * RULED_M))) - 1)
		for n in range(many):
			high, side = sized(own, 1.0, 2.6), q["side"]
			z = q["foot_m"] + q["long_m"] * (n + 1) / (many + 1) + own.uniform(-0.8, 0.8) - high / 2
			foot = min(levels, key=lambda v: abs(v - z)) if len(levels) else z
			foot = foot if abs(foot - z) < 0.9 else z
			for m in range(1 + int(own.integers(0, 3))):		# (the wedge, then what went with it: smaller, near it, at no bed)
				if m:
					foot, high = foot + own.uniform(-1.4, 1.8), sized(own, 0.2, 0.8)
				z = foot + high / 2
				edge = q["at_m"] + q["leans"] * (z - q["foot_m"] - q["long_m"] / 2)
				look = lambda some: float(np.nanmedian(np.where(np.isfinite(y := first(at, tri, np.sort(edge + side * np.array(some)), np.linspace(z - 0.3 * high, z + 0.3 * high, 7))), y, np.nan)))
				here, there = look((-0.32, -0.24, -0.16)), look((0.2, 0.28, 0.36))
				if not np.isfinite(here):
					continue
				deep = max((there if np.isfinite(there) else here + 1.5) - here, 0.2)
				back = here + deep + own.uniform(0.02, 0.1) if not m or deep < 0.6 else here + min(deep, high * own.uniform(0.4, 1.0))
				seen, turn = wedge(own, high, 1.3), own.uniform(0.0, 0.45)
				less = min(turn * (back - here), 0.5 * -seen[:, 0].min())		# (it closes as it goes in: its side opens to who stands in front)
				out.append(np.array([(edge + side * (min(u, 0.35) if y < 0 else min(u, 0.35) - less * (u < 0.3) * -1), here - 0.6 if y < 0 else back, foot + w) for y in (-1, 1) for u, w in seen]))
	return out


def main():
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	bad = 0
	if len(sys.argv) < 2:
		sys.exit(__doc__)
	for path in sys.argv[1:]:
		got = ruled(*glb(path))
		off = [q for q in got if q["long_m"] > RULED_M and not q["end"]]
		bad += bool(off)
		print("%-24s %s  inside: %s; at its ends: %s" % (os.path.basename(path)[:-4], "RULED" if off else "holds", ", ".join("%.1f m at %.1f" % (q["long_m"], q["at_m"]) for q in [q for q in got if not q["end"]][:5]), ", ".join("%.1f" % q["long_m"] for q in [q for q in got if q["end"]][:3])), flush=True)
	return 1 if bad else 0


if __name__ == "__main__":
	sys.exit(main())
