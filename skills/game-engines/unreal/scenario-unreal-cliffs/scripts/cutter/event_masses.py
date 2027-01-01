"""THE ROCK OF A PLACE, FROM ITS CAUSE: a fall or a hollow as causes.py tells it, turned into the masses hew.py cuts. No number of a rock and none of a place is here: the beds come from the rock's file, the lip, the drop, the flow and
the pool from the place.

	python event_masses.py <rock> <place.json> <family.json> [--name <prefix>] [--out <where the pieces are written>]		writes the family, and says what each piece is and where it stands; then: hew.py <rock> <family>

TAKES	<place.json>: one line of <name>.causes.json, or several under "places". Metres of the world: [x north, y east, z up] in "lip", "outline" and "at". What is read of a line:
		"fall"		lip (two points), wide_m, pool {outline, level_m}, blocks {stones}; and, if said: bank_m (the level of the ground beside the lip: how much rock goes over it on each side), looks_deg (the way the water falls; the line of the lip
					says the way, the pool the side), clear_m (1.5), id, flank_m (how far the sides of the notch come out before the lip: 3.4)
		"hollow"	at (its middle at the foot of the wall), looks_deg, head_m (the level of the wall's head there), wide_m, floor_m; deep_m if said (else a third of its width, or what its beds bear), and id.
					An "alcove", a "brow" or a "notch" of the list is one of them: its depth is read in the list's own "size", and the floor of a notch in its "lip_m", the water it was cut at. The list does not know the rest:
					write wide_m and head_m into the line, and floor_m for an alcove or a brow
WRITES	the family's pieces, and "stands": {the event: {at: [x, y, z], turn_deg, parts, lip, behind, pool}}: the spot every part is modelled round (z the floor one walks on), and of a hollow "fallen": [{at, size_m, turn_deg}], the stones to lay on the ground before it, how far the whole is turned from looking south, and what the water and the plants read.

THE RULE OF A FALL IN LEVEL BEDS
	the lip		the first beds are gone over the water down to the sole of a soft one: the brook leaves on the bed under it, one body from side to side, level; the ground beside keeps them, broken along the water slab by slab
	the brow	of the beds in the upper two fifths, the thickest: it holds. What is under it has gone back by 0.9 of what that bed bears, so the water falls free of the wall
	the hollow	the bed over the first soft one above the pool: under it a slot from side to side, and over the middle of the slot the roof has fallen up to its next joint. Only where one can stand in it: else it is said and left out
	the sides	the notch has walked back along a joint: two steps of rock on each side, unequal, each looking a little toward the water, clear of it by clear_m and more
	the basin	never a ring: the floor behind the water, a worn shelf on each side with a lower one in the water, the blocks of the place's own list at the sill
THE RULE OF A SHELTER IN LEVEL BEDS	two to four times as wide as it is high: the weak bed at its floor is eaten all along, and each bed over it falls only as far as the bed above bears, so its roof is a stair of soles that climbs to the middle, its ends are the roof come down, its back thin beds eaten to unequal depths (stone_shells.shelter). Its floor is the head of the bed under it, with the slabs of the roof under the steps they left. Cut to the sole of one thick bed it was a doorway: a level head and two jambs.
REFUSED, with what is missing: a hollow whose line lacks one of these words, a form of the list that is neither a fall nor a hollow, a rock that is not built of level beds (its file says no ladder), a wall taller than one storey can be (40 m), a pool that is wider than its notch."""
import json
import math
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places


SAFE, MOST_M, STAND_M = 0.75, 40.0, 2.3
BURIED_M = 5.0		# (how far its rock goes on behind the deepest of the hollow: the ground comes up inside it there, and a brook runs onto it before it falls. At 3 m less the ground showed in the hollow's back, and a pit opened behind the lip)


def read(path):
	with open(path, encoding="utf-8") as f:
		return json.load(f)


class Beds:
	"""The rock's ladder as a mason reads it: its soles, metres under the head, and what each bed bears."""
	def __init__(self, name):
		self.rock = read(rock_file(name))
		if self.rock["masses"].get("built", "beds") != "beds" or not self.rock.get("ladder"):
			sys.exit("REFUSED: %s is not built of level beds: this rule knows no fall and no hollow in it (references/open.md)" % name)
		sheet = read(os.path.join(HERE, "rocks.json"))
		self.sheet = sheet.get("rocks", sheet)[name]
		self.rows = [(float(q[0]), float(q[1]), float(q[2])) for q in self.rock["ladder"]]
		self.soft = [q for q in self.rows if q[2] <= -0.3]
		self.joints = [float(v) for v in self.rock["masses"].get("joints_m", [])]
		self.lean = math.tan(math.radians(self.rock["masses"].get("lean_deg", 0.0)))

	def bears(self, thick):
		return SAFE * math.sqrt(self.sheet["tension_kpa"] * thick / (3.0 * self.sheet["weight_kn_m3"]))

	def slot(self, high):
		"""(its roof, the bed that holds over it), metres under the head: the lowest soft bed with standing room under the thick one over it."""
		found = []
		for a, b, out in self.rows:
			if out > -0.15 and b - a >= 3.0 and STAND_M <= high - b <= 5.5:
				found.append((b, b - a))
		return max(found) if found else None


def rock_file(name):
	for folder in (places.said("ROCKS"), os.path.join(HERE, "rocks"), os.path.join(HERE, "..", "rocks")):
		if os.path.exists(os.path.join(folder, name + ".json")):
			return os.path.join(folder, name + ".json")
	sys.exit("no rock is called %s" % name)


def r2(v, k=2):
	return round(float(v), k)


def headed(W, cols, lean, beds):
	"""The words "roof" of rock_steps.py from where each slab's face is wanted: [[from, to, y], ...] a bed."""
	xs = np.r_[0, np.cumsum([c[0] for c in cols])]
	xs = xs * W / xs[-1] - W / 2
	line = [min(cols[max(n - 1, 0)][1], cols[min(n + 1, len(cols) - 1)][1]) if c[0] < 3.0 or c[1] >= 3.0 else c[1] for n, c in enumerate(cols)]
	of = lambda x: int(np.clip(np.searchsorted(xs, x) - 1, 0, len(cols) - 1))
	out = []
	for d0, d1, slabs in beds:
		out.append([d0, d1, [[r2(a / W, 3), r2(b / W, 3), r2(np.mean([line[of(x)] for x in np.linspace(a, b, 9)[1:-1]]) - lean * (d0 + d1) / 2 - y)] for a, b, y in slabs]])
	return out


def undercut(beds, high, wide, deep, at, side, rng):
	"""The slot along the soft bed, and what fell of its roof: (hollows, scars, what is said), or None."""
	got = beds.slot(high)
	if not got:
		return None
	roof, thick = got
	deep = min(deep, 0.95 * beds.bears(thick))
	up = [v for v in beds.joints if roof - thick + 2.0 <= v <= roof - 2.0]
	hollow = {"form": "notch", "at_m": r2(at), "wide_m": r2(wide, 1), "high_m": r2(high - roof), "deep_m": r2(deep), "wet": 0.7}
	scars = []
	if up:
		scars.append([at + side * 0.06 * wide, r2(0.5 * wide * rng.uniform(0.9, 1.1), 1), up[0], r2(roof - up[0] + 0.6, 1), r2(0.55 * deep, 1), 0.3])
	return [hollow], scars, {"high_m": r2(high - roof), "deep_m": r2(deep), "bears_m": r2(beds.bears(thick), 1), "bed_m": r2(thick, 1)}


def way_of(q):
	"""The way a fall looks, from its lip and its pool: a unit vector [north, east]."""
	a, b = np.array(q["lip"][0], float), np.array(q["lip"][1], float)
	if "looks_deg" in q:
		return np.array((math.cos(math.radians(q["looks_deg"])), math.sin(math.radians(q["looks_deg"]))))
	along = (b - a)[:2] / np.hypot(*(b - a)[:2])
	out = np.array((-along[1], along[0]))
	return out if out @ (np.mean([p[:2] for p in q["pool"]["outline"]], 0) - (a + b)[:2] / 2) > 0 else -out


def fall(q, beds, name):
	seed = zlib.crc32(name.encode()) % 100000
	rng = np.random.default_rng(seed)
	out, wide, clear, flank = way_of(q), float(q["wide_m"]), q.get("clear_m", 1.5), q.get("flank_m", 3.4)
	lip = np.mean([p for p in q["lip"]], 0).astype(float)
	level = float(q["pool"]["level_m"])
	bank = q.get("bank_m", lip[2] + 1.7)
	gone = min((b for a, b, o in beds.soft if b > 0.5), key=lambda v: abs(v - (bank - lip[2])))
	floor = level + 0.2
	high = lip[2] + gone - floor
	if high > MOST_M:
		sys.exit("REFUSED: %s: %.0f m of wall, and one storey is %.0f at most: a fall in storeys is not written yet (references/open.md)" % (name, high, MOST_M))
	hold = [(b - a, a, b) for a, b, o in beds.rows if o > -0.15 and a >= gone - 0.01 and gone + 2.0 <= b <= max(0.4 * high, 6.0)]
	if not hold:
		sys.exit("REFUSED: %s: no bed of the upper two fifths holds a brow over %.0f m of drop" % (name, high))
	thick, top, sole = max(hold)
	free = min(0.9 * beds.bears(thick), 4.2)
	side = 1 if rng.random() < 0.5 else -1		# (the side whose steps stand further out)
	j = lambda v, much=0.12: v * rng.uniform(1 - much, 1 + much)
	half = wide / 2 + clear + 0.9
	room = half + 0.9
	inner, outer = [j(3.4), j(3.4)], [j(5.8), j(5.8)]
	W = 2 * room + sum(inner) + sum(outer)
	# (its columns, from the left; the middle ones are what has gone back, three masses of three depths, never one flat back. They begin under the brow: with their heads at the wall's they stood in the river, 2 m high, three steps behind the lip)
	parts = np.array([j(0.38), j(0.27), j(0.35)])
	parts = parts / parts.sum() * 2 * room
	wall = -1.4 + free - 2.0 + 1.0 + beds.lean * (sole + high) / 2 - beds.lean * (0.5 * (high - sole) - 0.5)		# (the face of the middle under the brow stands `free` behind the lip)
	y1 = [-1.4 - 0.35 * flank * (1.25 if side < 0 else 0.85) - 0.0, -1.4 - 0.35 * flank * (1.25 if side > 0 else 0.85)]
	y2 = [-1.4 - flank * (1.1 if side < 0 else 0.92), -1.4 - flank * (1.1 if side > 0 else 0.92)]
	low = beds.lean * (sole + high) / 2 - 2.0		# (what the lean and the set-back of the low masses do to a column's word)
	head = lambda y: y + 0.5		# (a side's head beds stand half a metre behind its face)
	cols = [[r2(outer[0], 1), r2(y2[0] + low), 0, {"yaw": 13}], [r2(inner[0], 1), r2(y1[0] + low), 0, {"yaw": 8}],
		*[[r2(w, 1), r2(min(wall + d, 2.9)), r2(sole), "through", {"yaw": a}] for w, d, a in zip(parts, rng.permutation([-0.2, 0.8, 0.1]), (5, 0, -7))],
		[r2(inner[1], 1), r2(y1[1] + low), 0, {"yaw": -9}], [r2(outer[1], 1), r2(y2[1] + low), 0, {"yaw": -14}]]
	W = r2(sum(c[0] for c in cols), 1)
	e = [-W / 2, -W / 2 + outer[0], -room, room, W / 2 - outer[1], W / 2]
	s = rng.uniform(-0.5, 0.5, 8)
	rows = [[0.0, gone, [[e[0], e[1] + s[0], head(y2[0])], [e[1] + s[0], -half - 0.7, head(y1[0])], [half + 0.7, e[4] + s[1], head(y1[1])], [e[4] + s[1], e[5], head(y2[1])]]]]
	if top - gone > 1.0:
		rows.append([gone, top, [[e[0], e[1] + s[2], head(y2[0]) - 0.3], [e[1] + s[2], -half, head(y1[0]) - 0.2], [-half, half, -1.4], [half, e[4] + s[3], head(y1[1]) - 0.2], [e[4] + s[3], e[5], head(y2[1]) - 0.3]]])
	cut = rng.uniform(-0.1, 0.25) * half * side
	rows.append([top if top - gone > 1.0 else gone, sole, [[e[0], e[1] + s[4], head(y2[0])], [e[1] + s[4], -room, head(y1[0])], [-room, cut, -0.6], [cut, room, -0.95], [room, e[4] + s[5], head(y1[1])], [e[4] + s[5], e[5], head(y2[1])]]])
	# (the banks: the bed the river runs between is broken along the water, slab by slab, each its own length, its own height and its own way: as one slab a side it ended on a ruled edge 15 m long)
	stones = []
	for k in (-1, 1):
		y = head(y1[0 if k < 0 else 1]) + 0.3
		while y < 12.5:
			long_ = rng.uniform(1.6, 4.4)
			a, b = sorted((k * (half + 1.6), k * (half + rng.uniform(-0.75, 0.35))))
			top_ = float(rng.choice((0.0, 0.0, rng.uniform(0.1, 0.35), rng.uniform(0.35, 0.8))))
			stones.append([r2(a / W, 3), r2(b / W, 3), r2(y + beds.lean * (top_ + gone) / 2), r2(top_), r2(gone + 0.1), r2(long_ + 0.25), r2(rng.uniform(-7, 7), 0), r2(rng.uniform(-0.03, 0.03), 3)])
			y += long_
	brow = {"name": name + "_brow", "is": "EVENT. The head of a notch a river cut back along a joint: a lip of one bed %.0f m long out over a wall gone back by %.1f m, and the two sides of the notch" % (2 * half, free), "wide_m": W, "high_m": r2(high), "seed": seed,
		"most_triangles": int(min(1250 * W * high, 1500000)), "cols": cols, "stones": stones, "back": [[0, 0], [r2(sole), 0], [r2(sole + 0.1), 2.0], [MOST_M + 5, 2.0]], "roof": {"under_m": r2(sole), "square": True, "beds": headed(W, cols, beds.lean, rows)}}
	got, behind = undercut(beds, high, 2 * room + 1.4, 4.8, -0.02 * W * side, -side, rng), "none"
	back = 5.0
	if got:
		brow["hollows"], scars, said = got
		brow["scars"] = [[r2(q_[0] / W, 3), *q_[1:]] for q_ in scars]
		behind = dict(said, floor_m=r2(floor), walk=True, wide_m=brow["hollows"][0]["wide_m"])
		back += said["deep_m"] - 1.0
		brow["is"] += "; behind the water a hollow %.1f m high under a bed of %.1f m" % (said["high_m"], said["bed_m"])
	# (tier_out_m: the hollow is told from the columns' own line; a tier drawn half a metre out of it took that off the hollow, and the cut was refused)
	brow["masses"] = {"back_m": r2(back, 1), "deep_m": r2(back + BURIED_M, 1), "tier_out_m": 0.2, "shoulder": 0.0, "hollows_100m2": 0.1, "flakes_100m2": 0.1, "split": 0.4}
	# where it stands: its y = 0 is 1.4 m behind the lip
	right = np.array((out[1], -out[0]))		# (the right of who faces it, looking against `out`)
	at = lip[:2] - out * 1.4
	local = lambda p: np.array(((np.array(p[:2], float) - at) @ right, -(np.array(p[:2], float) - at) @ out))
	ring = np.array([local(p) for p in q["pool"]["outline"]])
	# the basin
	loose, z = [], lambda v: r2(v - floor)
	bottom = z(level - min(q["pool"].get("deep_m", 2.5), 3.2) - 0.4)
	near = ring[:, 1].max()		# (its edge under the wall)
	if behind != "none":
		loose.append({"bed": [bottom, -0.08], "x": [r2(-room - 1.0), r2(room + 0.6)], "y": [r2(max(near, -4.4) + 0.4 if near > -4.0 else -3.6), r2(back + 1.0)], "blocks": 4, "old": 0.35})
	for s_ in (-1, 1):
		edge = abs(ring[:, 0].min() if s_ < 0 else ring[:, 0].max())
		long_ = (0.62 if s_ == side else 0.42) * (near - ring[:, 1].min())
		y0 = near - long_
		span = lambda a, b: sorted((r2(s_ * a), r2(s_ * b)))
		loose.append({"bed": [bottom, 0.32 if s_ == side else 0.2], "x": span(edge - 0.6, edge + 3.0), "y": [r2(y0), r2(near + 0.5)], "blocks": 2, "old": 0.4})
		loose.append({"bed": [bottom, z(level - 0.3)], "x": span(edge - 2.6, edge - 0.3), "y": [r2(y0 - 1.6), r2(near - 0.4)], "blocks": 1, "old": 0.6})
	for n, one in enumerate(q.get("blocks", {}).get("stones", [])[:7]):
		p, size = local(one["at"]), float(one["size_m"])
		loose.append({"size": [r2(size), r2(0.76 * size), r2(0.66 * size)], "at": [r2(p[0]), r2(p[1]), z(one["at"][2] + 0.33 * size)], "turn": r2(rng.uniform(-60, 60), 0), "tilt": r2(rng.uniform(-10, 10), 0), "rises": r2(rng.uniform(-10, 10), 0), "sides": int(rng.choice((4, 5))), "old": r2(rng.uniform(0.3, 0.6))})
	rim = {"name": name + "_basin", "is": "EVENT. The basin under it: a level floor behind the water, a worn shelf on each side and a lower one in the water, wedged blocks at the sill; never a ring", "seed": seed + 1, "wide_m": r2(np.ptp(ring[:, 0]) + 6.0, 1), "most_triangles": 420000, "loose": loose}
	# (the spot turned back to the world, for who reads it)
	world = lambda x, y, up: [r2(v) for v in (*(at + right * x - out * y), up)]
	turn = r2((math.degrees(math.atan2(out[1], out[0])) - 180.0 + 180.0) % 360.0 - 180.0)
	return [brow, rim], {"at": [r2(at[0]), r2(at[1]), r2(floor)], "turn_deg": turn, "parts": [brow["name"], rim["name"]], "floor_from_m": 4.0, "lip": [world(-wide / 2, -1.4, lip[2]), world(wide / 2, -1.4, lip[2])], "behind": behind if behind == "none" else dict(behind, line=[world(-room, 1.0, floor), world(room, 1.0, floor)]),
		"pool": q["pool"], "clear": [[*world(x, y, 0)[:2]] for x, y in ((-wide / 2 - clear, 4), (wide / 2 + clear, 4), (wide / 2 + clear, -8), (-wide / 2 - clear, -8))], "wide_m": wide}


def fell(m3, front, wide, free, rng, frame, floor, took=0.7):
	"""What fell from a hollow and is still there: its rock swollen by a third, less what was carried off, stone by stone, the large ones far and few, the small ones near, a way in left free. frame: a spot of the piece to the world's."""
	left, out, size = 1.33 * m3 * (1 - took), [], min(0.24 * wide, 3.4)
	spots = []
	while left > 0 and size > 0.45 and len(out) < 60:
		for _ in range(40):
			far = (0.25 + 0.75 * size / 3.4) * rng.uniform(0.5, 1.0)
			x, y = rng.uniform(-0.55, 0.55) * wide, front - 0.6 - 0.55 * wide * far
			if abs(x - free - 0.12 * (y - front)) > 1.1 + 0.5 * size and all(math.hypot(x - a, y - b) > 0.42 * (size + c) for a, b, c in spots):
				spots.append((x, y, size))
				at = frame(x, y)
				out.append({"at": [r2(at[0]), r2(at[1])], "size_m": r2(size), "turn_deg": r2(rng.uniform(0, 360), 0)})
				left -= 0.3 * size ** 3
				break
		size *= rng.uniform(0.86, 0.97)
	return out


HOLLOWS = ("hollow", "alcove", "brow", "notch")


def of_list(q, name):
	"""A hollow in this file's words, from a line of causes.py: what the list says in its own way is read, what it does not know is asked for."""
	q, size = dict(q), q.get("size", {})
	if "deep_m" not in q and ("deep_m" in size or "out_m" in size):
		q["deep_m"] = size.get("deep_m", size.get("out_m"))
	lip = None
	if q.get("lip_m"):
		lip = q["lip_m"][min(range(len(q["lip_m"])), key=lambda k: math.dist(q["line"][k], q["at"][:2])) if len(q.get("line", [])) == len(q["lip_m"]) else 0]
	if "floor_m" not in q and q["form"] == "notch" and lip:
		q["floor_m"] = lip[0]
	asked = {"at": "its middle at the foot of the wall", "looks_deg": "the way the wall looks", "head_m": "the level of the wall's head there", "wide_m": "how wide it opens", "floor_m": "the level one walks on in it" + (", under its lip, which the list puts between %g and %g m" % tuple(lip) if lip else "")}
	lacks = [k for k in asked if k not in q]
	if lacks:
		sys.exit("REFUSED: %s: write into its line of the place's file: %s" % (name, "; ".join('"%s", %s' % (k, asked[k]) for k in lacks)))
	return q


def hollow(q, beds, name):
	q = of_list(q, name)
	seed = zlib.crc32(name.encode()) % 100000
	rng = np.random.default_rng(seed)
	floor, wide = float(q["floor_m"]), float(q["wide_m"])
	high, side = float(q["head_m"]) - floor, 1 if rng.random() < 0.5 else -1
	if high > MOST_M:
		sys.exit("REFUSED: %s: %.0f m of wall, and one storey is %.0f at most" % (name, high, MOST_M))
	# (its roof: the level a slab parts at whose height is nearest to a third of its width, with rock over it: a shelter is two to four times as wide as it is high)
	soles = sorted({b for a, b, o in beds.rows})
	marks = sorted({v for v in [*soles, *beds.joints] if STAND_M <= high - v <= min(0.45 * high, 12.0) and v - max([s for s in soles if s < v - 0.6], default=0.0) >= 2.0})
	roofs = [high - v for v in marks if 2.0 <= wide / (high - v) <= 4.2]
	if not roofs:
		sys.exit("REFUSED: %s: %g m wide, and no level a slab parts at lies between %.1f and %.1f m over that floor: nothing there makes a shelter two to four times as wide as it is high" % (name, wide, max(STAND_M, wide / 4.2), min(0.45 * high, wide / 2)))
	tall = min(roofs, key=lambda r: abs(r - wide / 3))
	low = min((high - v for v in [*soles, *beds.joints] if 0.4 < high - v < tall - 0.3), default=tall)		# (the roof of its lowest slab: the bed over that one bears the whole depth)
	thick = high - low - max([s for s in soles if s < high - low - 0.6], default=0.0)
	deep = min(q.get("deep_m", 0.32 * wide), 0.95 * beds.bears(thick), 4.8)
	W = r2(wide + 12.0, 1)
	at = side * 0.06 * wide
	j = lambda v: v * rng.uniform(0.88, 1.12)
	shares = [j(0.24), j(0.33), j(0.2), j(0.23)][::side]
	cols = [[r2(W * s / sum(shares), 1), y, g, *t] for s, y, g, t in zip(shares, (0.2, -0.4, 0.3, -0.3), (0, 0, 0, 1.5), (["through"], [], ["through"], []))]
	hollows = [{"form": "shelter", "at_m": r2(at), "wide_m": r2(wide, 1), "high_m": r2(tall), "deep_m": r2(deep), "wet": 0.6, "stain": 0.4}]
	up = [v for v in beds.joints if high - tall - 6.0 <= v <= high - tall - 1.0]
	scars = [[r2((at + side * 0.12 * wide) / W, 3), r2(0.3 * wide, 1), up[-1], r2(high - tall - up[-1] + 0.4, 1), 0.9, 0.35]] if up else []		# (what fell last stands over the highest of the roof, shallow: from the front the arch of beds is not a cut line)
	front = -beds.lean * high
	piece = {"name": name, "is": "EVENT. A shelter at a wall's foot: %g m wide and %.1f m high at its middle. The weak bed at its floor has gone %.1f m in under a bed of %.1f m; over it each bed fell less wide and less far than the one under, so its roof is a stair of soles and its ends are that roof come down" % (wide, tall, deep, thick), "wide_m": W, "high_m": r2(high), "seed": seed, "cols": cols, "hollows": hollows, "scars": scars,
		"masses": {"back_m": r2(deep + 3.4, 1), "deep_m": r2(deep + 3.4 + BURIED_M, 1), "tier_out_m": 0.3, "hollows_100m2": 0.1, "flakes_100m2": 0.1, "split": 0.3}}
	# (its floor: the head of the bed under it, and on it the slabs its roof let go, each under the step it left: as thick as the beds, broad, a little tipped; a way in left free on the side where the roof is lowest)
	free = at - side * 0.3 * wide
	loose, spots = [{"bed": [-1.7, -0.02], "x": [r2(at - 0.5 * wide + 0.5), r2(at + 0.5 * wide - 0.5)], "y": [r2(front - 0.2), r2(front + deep + 1.2)], "blocks": max(3, int(wide / 3.6)), "old": 0.35}], []
	for n in range(60):
		if len(loose) > 1 + int(wide / 2.2):
			break
		size = rng.uniform(2.0, 3.6) if len(loose) < 4 else rng.uniform(0.8, 1.9)
		u, v = at + rng.uniform(-0.38, 0.38) * wide, front + rng.uniform(-1.6, 0.45 * deep)
		if abs(u - free) < 1.0 + 0.5 * size or any(math.hypot(u - a, v - b) < 0.5 * (size + c) for a, b, c in spots):
			continue
		spots.append((u, v, size))
		t = r2(min(rng.uniform(0.35, 0.8), 0.45 * size))
		loose.append({"size": [r2(size), r2(size * rng.uniform(0.6, 0.85)), t], "at": [r2(u), r2(v), r2(0.38 * t)], "turn": r2(rng.uniform(0, 180), 0), "tilt": r2(rng.uniform(-9, 9), 0), "rises": r2(rng.uniform(-9, 9), 0), "sides": int(rng.choice((4, 5))), "breaks": 5, "old": r2(rng.uniform(0.1, 0.3))})
	ground = {"name": name + "_floor", "is": "EVENT. The floor of that shelter: the head of the bed under it, and the slabs of its roof where they fell", "seed": seed + 1, "wide_m": r2(wide, 1), "most_triangles": 300000, "loose": loose}
	x, y = q["at"][:2]
	a = math.radians(q["looks_deg"] - 180.0)
	m3 = 0.42 * wide * tall * deep
	frame = lambda u, v: (x + v * math.cos(a) - u * math.sin(a), y + u * math.cos(a) + v * math.sin(a))
	return [piece, ground], {"fallen": fell(m3, front - 2.2, 0.8 * wide, free, rng, frame, floor, 0.85), "floor_from_m": r2(front + 1.2), "at": [r2(x), r2(y), r2(floor)], "turn_deg": r2((q["looks_deg"]) % 360.0 - 180.0), "parts": [name, name + "_floor"], "behind": {"high_m": r2(tall), "deep_m": r2(deep), "bears_m": r2(beds.bears(thick), 1), "bed_m": r2(thick, 1), "wide_m": r2(wide, 1), "floor_m": r2(floor), "walk": True}, "m3": r2(m3, 0)}


def main():
	args = sys.argv[1:]
	prefix = args.pop(args.index("--name") + 1) if "--name" in args else ""
	to = args.pop(args.index("--out") + 1) if "--out" in args else ""
	args = [a for a in args if a not in ("--name", "--out")]
	if len(args) != 3:
		sys.exit(__doc__)
	rock, said, path = args
	beds, said = Beds(rock), read(said)
	pieces, stands = [], {}
	for n, q in enumerate(said.get("places", [said])):
		name = prefix + q.get("id", "%s_%d" % (q["form"], n + 1))
		if q["form"] not in ("fall", *HOLLOWS):
			sys.exit("REFUSED: %s: this rule makes a fall or a hollow (%s), not \"%s\": keep the lines you want under \"places\"" % (name, ", ".join(HOLLOWS), q["form"]))
		some, stand = (fall if q["form"] == "fall" else hollow)(q, beds, name)
		pieces, stands[name] = pieces + some, dict(stand, form=q["form"])
		print("%s: %s" % (name, "; ".join("%s, %s" % (p["name"], p["is"]) for p in some)))
		print("	stands round %s, turned %g degrees; %s" % (stand["at"], stand["turn_deg"], "behind it: %s" % json.dumps(stand["behind"])))
	head = {"doc": "WRITTEN by event_masses.py from the places' own causes: change the place or the rule, never this file. Height 0 of a piece is the floor one walks on; words: rock_steps.py (massed: roof, back, scars; loose), stone_shells.py (hollows).", "rock": rock, "out": to or "cut/%s" % os.path.splitext(os.path.basename(path))[0], "most_triangles": 750000, "foot_m": 3.0, "stands": stands}
	with open(path, "w", encoding="utf-8", newline="\n") as f:
		f.write("{\n" + "".join("\t%s: %s,\n" % (json.dumps(k), json.dumps(v)) for k, v in head.items()) + '\t"pieces": [\n' + ",\n".join("\t\t" + json.dumps(p) for p in pieces) + "\n\t]\n}\n")


if __name__ == "__main__":
	main()
