"""AN ARCH FROM ITS CASE: the rock, the span, the height, the rock left over it, how deep the wall is, the ground at its two feet, who opened it.
No arch is ever modelled or bought: this draws the opening its rock would leave, says no when it would fall, and a cutter takes it out of the wall.

	python arch_plan.py --rock white_limestone --span 24 --rise 18 --over 9 --deep 14 [--ground 0,2.5] [--by sea|river|spring|frost] [--seed 3] [--out arch.json]
	python arch_plan.py --cases <picture.png>        a drawing of the cases below, a person of 1.8 m in each

The rock says the kind (rocks.json, `arch`):
	bedded		a roof that is the underside of one bed, shoulders that step out bed by bed, uprights on joints
	massive		no plane to follow: what is under the line of thrust falls in shells, a curve is left, faceted
	leaves		one side slides along the sheets, the other breaks across: lopsided
	columns		uprights are columns, the roof is their broken ends at unequal heights
	blocks		uprights on joints, one slab or a wedged block over them, round corners
	melted		tall, smooth, scalloped (ice)
	tube		what is left of a lava tunnel: low, wide, plates hanging
What it answers: `sections`, the opening at the front, the waist and the back of the wall (metres: along, up; from the left foot to the right one), `fell_m3` (on the
ground, already swollen, less what the water took), `crown_m`, `story`; and what a cutter needs (arch_cut.py):
	lattice		the wall's own joints (`x` along it, `y` through it) and, block by block, the level its underside is left at (`under`; null: it stands on the ground). THIS is the opening: no two
			rows of blocks broke at one level, some hang, some went with the one below
	legs		where water reaches: each leg is wide and pitted under `reach_m` (`foot_m` out), drawn in over it (`waist_m`)
	oblique		the long joint that crosses one shoulder: a point of it, its lean, how far back what lay under it fell
	heap		the leg it lies against and its blocks (`at`, `size_m`, `turn_deg`, `tilt_deg`, `roll_deg`), set one on the other, the passage left free
In a place (arch_body.py) the ask also says `key` (how far the key stands off the middle, in spans: over 0 nearer the right leg), `tall` (each leg's upright, in rises), `mouths` (how wide the front, the waist
and the back are) and `heap_side`; then nothing is turned round by chance. `--joints` and `bears`: a wall read as thick beds and as the thin levels within them steps by all of them and is borne by the thick ones. Bounds: a bed as a beam held at both ends breaks when w L2 / (2 h) passes what the rock bears; as a
bracket when 3 w L2 / h does; a curve in compression asks a crown of the span / `crown` at least. Orders of size, not an engineer's."""
import argparse, json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAFE = 0.75		# the share of a bound that is used
CASES = [("white_limestone", 9, 7, 5, 6, "sea"), ("white_limestone", 34, 26, 14, 16, "sea"), ("white_limestone", 34, 26, 14, 16, "river"), ("red_beds", 62, 34, 7, 9, "spring"), ("slate", 7, 10, 6, 7, "sea"),
	("granite", 9, 7, 4, 6, "frost"), ("basalt_columns", 13, 17, 8, 12, "sea"), ("reef_limestone", 22, 15, 8, 10, "river"), ("ice", 12, 15, 8, 12, "river")]


def rocks():
	with open(os.path.join(HERE, "rocks.json"), encoding="utf-8") as f:
		return json.load(f)["rocks"]


def beam(rock, h):
	return SAFE * math.sqrt(2.0 * rock["tension_kpa"] * h / rock["weight_kn_m3"])


def bracket(rock, h):
	return SAFE * math.sqrt(rock["tension_kpa"] * h / (3.0 * rock["weight_kn_m3"]))


def ladder(rng, least, most, top):
	"""Unequal beds or joints, from 0 to past top."""
	at, out = 0.0, [0.0]
	while at < top:
		at += least * (most / least) ** (rng.random() ** 1.3)
		out.append(at)
	return out


def beds_of(a, rng, ask):
	"""The wall's own ladder when no other is given: the bed over the key is one of the thick ones, as a roof's is."""
	beds = ladder(rng, *a["beds_m"], ask["rise"] + ask["over"] + 8)
	near = min(range(1, len(beds) - 1), key=lambda i: abs(beds[i] - ask["rise"]))
	move = ask["rise"] - beds[near]
	beds = [b + move for b in beds if b + move > 0.05]
	i = min(range(len(beds)), key=lambda i: abs(beds[i] - ask["rise"]))
	thick = min(ask["over"], a["beds_m"][1])
	beds = beds[:i + 1] + [b for b in beds[i + 1:] if b >= beds[i] + 0.7 * thick]
	return beds if len(beds) > i + 1 else beds + [beds[i] + thick]


def crossed(o):
	"""An outline that cuts itself."""
	side = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
	n = len(o)
	for a in range(n):
		for b in range(a + 2, n - (a == 0)):
			p, q, r, t = o[a], o[(a + 1) % n], o[b], o[(b + 1) % n]
			if side(p, q, r) * side(p, q, t) < 0 and side(r, t, p) * side(r, t, q) < 0:
				return True
	return False


def curve(t, full):
	"""How wide an opening is, 1 at its foot and 0 at its key: t the height, 0 to 1; full: 2 a circle's, more is squarer."""
	return max(0.0, 1.0 - t ** full) ** (1.0 / full)


def bedded(rock, a, rng, ask):
	beds = ask["beds"]
	i = min(range(len(beds) - 1), key=lambda i: abs(beds[i] - ask["rise"]))
	roof = beds[i]
	bears = min([b for b in ask.get("bears") or beds if b > roof + 0.3] + [roof + ask["over"]]) - roof
	key = min(beam(rock, min(bears, ask["over"])), 0.62 * ask["span"]) * 0.5
	levels = [0.0] + beds[:i + 1]
	left = key * rng.uniform(0.55, 1.45)
	shift = rng.uniform(-0.1, 0.1) * ask["span"]		# (the key stands off the middle)
	if "key" in ask:		# (the place says which leg it stands nearer to)
		shift = ask["key"] * ask["span"]
	sides = []
	lame = rng.random() < 0.5		# (one leg stands as one upright, the other goes up by steps: never the same stair twice)
	for start, aim in ((left, 0.5 * ask["span"] + shift), (2 * key - left, 0.5 * ask["span"] - shift)):
		tall = rng.uniform(0.62, 0.9) if lame == (len(sides) == 0) else rng.uniform(0.25, 0.5)		# (from the foot to here one joint has opened the whole leg: one upright, whatever the beds)
		if "tall" in ask:
			tall = ask["tall"][len(sides)]
		wide, saved, side = start, 0.0, []
		for low, high in reversed(list(zip(levels, levels[1:]))):
			saved += bracket(rock, high - low)		# (beds that did not step let the next one step further: they fell together)
			want = aim * curve(max(low / roof, 0.0), 2.6)
			if high <= tall * roof:
				want, go = aim, not side or side[-1][0] >= tall * roof or wide < aim
			else:
				go = rng.random() < 0.42
			if go and want > wide:
				wide, saved = min(wide + saved, want), 0.0
			side.append((low, high, wide))
		sides.append((side, wide))
	(lefts, left), (rights, right) = sides
	got = left + right
	if got < 0.86 * ask["span"]:
		return None, "its beds carry %.0f m here, not %.0f: a thicker bed over the key, a higher opening, or two openings with a leg between" % (got, ask["span"])
	pts = []
	def leg(side):		# (one upright from step to step, leaning a little, never twice alike)
		runs = []
		for low, high, w in side:
			if runs and abs(runs[-1][2] - w) < 0.12:
				runs[-1][0] = low
			else:
				runs.append([low, high, w])
		return [(w + rng.uniform(-0.01, 0.05) * (high - low), low, w - rng.uniform(0, 0.04) * (high - low), high) for low, high, w in runs]
	for w0, low, w1, high in reversed(leg(lefts)):
		pts += [(-w0, low), (-w1, high)]
	for w0, low, w1, high in leg(rights):
		pts += [(w1, high), (w0, low)]
	return pts, "a softer bed went first, then each bed above fell at its next joint, until one was thick enough to span what was left"


def massive(rock, a, rng, ask, full=2.0):
	n = max(7, int(9 + ask["span"] / 6))
	turns, at = [0.0], 0.0
	while at < 1.0:		# (shells: unequal chords)
		at += rng.uniform(0.6, 1.8) / n
		turns.append(min(at, 1.0))
	lean = rng.uniform(-0.12, 0.12)
	pts = []
	for t in turns:
		angle = math.pi * (1.0 - t)
		c, s = math.cos(angle), math.sin(angle)
		x = 0.5 * ask["span"] * math.copysign(abs(c) ** (2.0 / full), c)
		z = ask["rise"] * abs(s) ** (2.0 / full)
		off = rng.uniform(-0.018, 0.018) * ask["span"] * (1.0 if 0.02 < t < 0.98 else 0.0)
		pts.append((x + lean * z + off * c, z + off * s))
	return pts, "shell after shell fell from under the line of thrust; what is left is held by its own weight"


def leaves(rock, a, rng, ask):
	dip = math.radians(ask.get("dip") or a["dip_deg"])
	roof = min(beam(rock, ask["over"]), 0.4 * ask["span"])
	slide = ask["rise"] / math.tan(dip)
	rest = ask["span"] - roof - slide
	if rest < -0.15 * ask["span"] or roof < 0.12 * ask["span"]:
		return None, "its sheets lean %d degrees and its roof bears %.1f m: ask a span of %.0f m, or a higher opening" % (math.degrees(dip), roof, roof + slide * 1.15)
	pts, z, x = [], 0.0, -0.5 * ask["span"]
	pts.append((x, 0.0))
	while z < ask["rise"]:		# (along the sheets, with small steps from one sheet to the next)
		dz = min(rng.uniform(0.8, 2.6), ask["rise"] - z)
		x, z = x + dz / math.tan(dip), z + dz
		pts.append((x, z))
		if z < ask["rise"]:
			x += rng.uniform(-0.25, 0.1)
			pts.append((x, z))
	pts.append((x + roof, ask["rise"] - rng.uniform(0.0, 0.08) * ask["rise"]))
	steps, z, x = rng.randint(3, 5), ask["rise"], x + roof
	for k in range(steps, 0, -1):		# (across the sheets: broken steps)
		low = ask["rise"] * (k - 1) / steps
		over = x + max(rest, 0.0) * (1.0 / steps) * rng.uniform(0.7, 1.3)
		pts += [(over, low + 0.35 * ask["rise"] / steps), (over, low)]
		x = over
	return pts, "a wedge slid out along the sheets; the other side broke across them"


def columns(rock, a, rng, ask):
	if ask["over"] < ask["span"] / 4.0:
		return None, "columns do not hang: over %.0f m of opening it wants %.0f m of the tight upper tier" % (ask["span"], ask["span"] / 4.0)
	wide, x, pts = a["column_m"], -0.5 * ask["span"], []
	pts.append((x, 0.0))
	while x < 0.5 * ask["span"] - 0.3 * wide:
		w = wide * rng.uniform(0.75, 1.25)
		mid = min(abs(x + 0.5 * w) / (0.5 * ask["span"]), 0.99)
		z = ask["rise"] * (0.66 + 0.34 * curve(mid, 2.2)) - rng.choice((0.0, 0.0, 0.4, 0.9)) * wide
		pts += [(x, z), (x + w, z + rng.uniform(-0.1, 0.1) * wide)]
		x += w
	pts.append((x, 0.0))
	return pts, "the sea took the columns one by one; the tight tier over them holds as a flat arch"


def blocks(rock, a, rng, ask):
	slab = min(ask["over"], a["slab_m"])
	most = beam(rock, slab)
	if ask["span"] > most * 1.45:
		return None, "a slab of %.1f m spans %.0f m, a little more on two shoulders: past %.0f m granite stands as a gorge or a wedged boulder" % (slab, most, most * 1.45)
	roof, side = min(most, 0.8 * ask["span"]), 0.5 * ask["span"]
	pts, step = [(-side, 0.0)], 0.5 * (ask["span"] - roof)
	z = ask["rise"] * rng.uniform(0.5, 0.75)
	pts += [(-side + 0.15 * step, z), (-side + step, z + 0.3), (-side + step, ask["rise"])]
	z = ask["rise"] * rng.uniform(0.35, 0.65)
	pts += [(side - step, ask["rise"] - 0.03 * ask["span"]), (side - step, z + 0.2), (side - 0.1 * step, z), (side, 0.0)]
	return pts, "frost took the blocks between two joints; a sheet lies across what is left"


def plan(ask):
	"""The first of the draws from this seed whose outlines are clean."""
	for more in range(12):
		got = drawn(dict(ask, seed=ask["seed"] + 1000 * more))
		if not got["stands"] or not any(crossed(s["outline"]) for s in got["sections"]):
			return got
	return {"stands": False, "why": "no clean outline in twelve draws: the opening is too flat or too narrow for this rock"}


def drawn(ask):
	everything = rocks()
	rock = everything[ask["rock"]]
	a = rock.get("arch")
	form = "arch" if ask["span"] <= 15 else "arch_wide"
	if not a or form in rock["no_form"]:
		return {"stands": False, "why": "%s carries no arch %s" % (ask["rock"], "at all" if not a else "over 15 m")}
	if ask["span"] > a["most_m"]:
		return {"stands": False, "why": "%s: %.0f m at most" % (ask["rock"], a["most_m"])}
	if a["kind"] == "bedded" and ask.get("beds"):		# (the roof is a joint of the wall: another height asked is that joint's, and what is left over it is told from there to the same head)
		if len(ask["beds"]) < 2:
			return {"stands": False, "why": "one joint alone: the roof is one and the bed over it ends at another"}
		roof = min(ask["beds"][:-1], key=lambda b: abs(b - ask["rise"]))
		if abs(roof - ask["rise"]) > 0.01:
			ask = dict(ask, rise=roof, over=ask["rise"] + ask["over"] - roof)
	crown = max(a["crown_least_m"], ask["span"] / a["crown"])
	if ask["over"] < crown:
		return {"stands": False, "why": "it wants %.1f m of rock over its key, not %.1f" % (crown, ask["over"])}
	made = {"bedded": bedded, "leaves": leaves, "columns": columns, "blocks": blocks}.get(a["kind"], massive)
	more = {"melted": {"full": 1.7}, "tube": {"full": 2.6}, "massive": {"full": 2.15}}.get(a["kind"], {})
	if a["kind"] == "bedded" and not ask.get("beds"):
		ask = dict(ask, beds=beds_of(a, random.Random(ask["seed"]), ask))
	sections = []
	for share, inside in zip(ask.get("mouths", (1.0, 0.86, 0.97)), (0.0, 0.5, 1.0)):		# (narrow at its waist: the weather comes from the two faces; `mouths`: the wider one is where the waves come from)
		one = dict(ask, span=ask["span"] * share, rise=ask["rise"] * (1.0 if a["kind"] == "bedded" else 0.5 + 0.5 * share))
		pts, story = made(rock, a, random.Random(ask["seed"]), one, **more)
		if pts is None:
			return {"stands": False, "why": story}
		wide = max(p[0] for p in pts) - min(p[0] for p in pts)
		low, high = ask["ground"]
		x0 = min(p[0] for p in pts)
		pts = [(x, z if z > 0.01 else low + (high - low) * (x - x0) / wide) for x, z in pts]		# (its feet go down to the ground there is)
		sections.append({"in_m": round(inside * ask["deep"], 2), "outline": [[round(x, 2), round(z, 2)] for x, z in pts]})
	placed = "key" in ask		# (an arch read in its place is never turned round: its left is its far side)
	turned = not placed and random.Random(ask["seed"] * 7 + 1).random() < 0.5		# (which leg the weather comes to)
	if turned:
		for s in sections:
			s["outline"] = [[-x, z] for x, z in reversed(s["outline"])]
	legs = legs_of(rock, ask)
	if legs:		# (wide where the water reaches, drawn in over it)
		for s in sections:
			s["outline"] = waisted(s["outline"], legs, ask["rise"])
	if not placed and turned != (random.Random(ask["seed"] * 11 + 5).random() < 0.5):		# (and which side of the drawing that is)
		for s in sections:
			s["outline"] = [[-x, z] for x, z in reversed(s["outline"])]
	area = [abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(s["outline"], s["outline"][1:] + s["outline"][:1]))) / 2 for s in sections]
	volume = ask["deep"] * (area[0] + 4 * area[1] + area[2]) / 6
	joints = lattice(rock, a, ask, sections)
	taken = {"sea": 0.9, "river": 0.8, "spring": 0.35, "frost": 0.3}.get(ask["by"], 0.3)
	fell = volume * 1.3 * (1 - taken)
	return {"stands": True, "kind": a["kind"], "ask": ask, "sections": sections, "crown_m": round(ask["over"], 1), "opened_m3": round(volume), "fell_m3": round(fell), "blocks_m": rock["block_m"],
		"edge_cm": rock["edge_cm"], "story": story, "lattice": joints, "legs": legs, "oblique": oblique(rock, ask, sections, joints), "heap": heap(rock, ask, sections, fell)}


def legs_of(rock, ask):
	"""What the water does to a leg, metres: it reaches so high, the foot stands out under it, the leg is drawn in over it. None where no water comes."""
	if ask["by"] not in ("sea", "river"):
		return None
	rng = random.Random(ask["seed"] * 13 + 3)
	reach = min(0.16 * ask["rise"], 2.4) * rng.uniform(0.85, 1.1)
	return {"reach_m": round(reach, 2), "foot_m": [round(min(reach * rng.uniform(0.25, 0.5), 0.045 * ask["span"]), 2) for _ in range(2)], "waist_m": [round(min(0.045 * ask["span"], 1.6) * rng.uniform(0.6, 1.1), 2) for _ in range(2)]}


def waisted(o, legs, rise):
	"""An outline whose two feet come in under the water's reach and go back over it."""
	top, out = 0.42 * rise, []
	for side, run in ((0, o), (1, o[::-1])):
		way = 1 if side == 0 else -1
		(x0, z0), rest = run[0], [p for p in run[1:]]
		k = next(i for i, p in enumerate(rest) if p[1] > top)
		p, q = ([x0, z0], *rest)[k], rest[k]
		x = p[0] + (q[0] - p[0]) * (top - p[1]) / max(q[1] - p[1], 1e-6) if q[1] > p[1] else p[0]
		reach, foot, waist = legs["reach_m"], legs["foot_m"][side], legs["waist_m"][side]
		side_x = way * min(way * p[0] for p in [run[0]] + rest[:k])		# (the leg as far back as it ever stood)
		out.append([[side_x + way * foot, z0], [side_x + way * 0.8 * foot, z0 + 0.65 * reach], [side_x - way * waist, z0 + 1.35 * reach], [x, top]])
	first = next(i for i, p in enumerate(o) if i and p[1] > top)
	last = len(o) - 1 - next(i for i, p in enumerate(o[::-1]) if i and p[1] > top)
	return [[round(x, 2), round(z, 2)] for x, z in out[0] + o[first:last + 1] + out[1][::-1]]


def over_at(o, x):
	"""How high an outline stands over x: 0 outside of it."""
	got = 0.0
	for (x0, z0), (x1, z1) in zip(o, o[1:]):
		if min(x0, x1) <= x <= max(x0, x1):
			got = max(got, max(z0, z1) if x0 == x1 else z0 + (z1 - z0) * (x - x0) / (x1 - x0))
	return got


def opened_at(sections, deep, x, y):
	"""The height of the opening at x, y metres into the wall: between the outlines in front of it and behind it."""
	t = min(max(y / deep, 0.0), 1.0) * 2
	k = min(int(t), 1)
	return over_at(sections[k]["outline"], x) * (1 - t + k) + over_at(sections[k + 1]["outline"], x) * (t - k)


def filled(rng, known, low, high, least, most):
	"""Joints from low to high: the known ones that stand apart enough, and new ones wherever two are too far apart."""
	out = [low]
	for x in sorted(known):
		if x > out[-1] + least and x < high - least:
			out.append(x)
	out.append(high)
	i = 0
	while i < len(out) - 1:
		wide = out[i + 1] - out[i]
		if wide > most and wide > 2 * least:
			out.insert(i + 1, out[i] + min(max(wide * rng.uniform(0.3, 0.7), least), wide - least))
		else:
			i += 1
	return out


def lattice(rock, a, ask, sections):
	"""The wall's blocks between their joints, and at what level each was left."""
	rng, span, deep = random.Random(ask["seed"] * 17 + 7), ask["span"], ask["deep"]
	apart = a.get("joints_m") or (rock["block_m"][1] * 0.2, rock["block_m"][1] * 1.3)
	least, most = max(min(apart[0], 0.13 * span), 0.07 * span), min(apart[1], max(0.27 * span, apart[0] * 1.6))
	front = sections[0]["outline"]
	low, high = min(p[0] for p in front), max(p[0] for p in front)
	leg = ask.get("legs") or [round(1.5 + 0.38 * span, 1)] * 2
	steps = [end[0] for p, q in zip(front, front[1:]) if abs(p[0] - q[0]) > 0.4 for end in (p, q)]
	xs = filled(rng, [x + rng.uniform(-0.15, 0.15) * least for x in steps], low - leg[0], high + leg[1], least, most)
	ys = filled(rng, [], 0.0, deep, min(least * 0.9, deep / 4), min(most * 0.8, deep / 2.4))
	beds, reach = ask.get("beds"), 0.45 * ask["rise"]
	top = ask["rise"] + ask["over"] - max(a["crown_least_m"], 0.35 * ask["over"])
	if beds:		# (the last bed it may break up to)
		beds = [b for b in beds if b <= top + 0.01] or beds[:1]
	under = []
	for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
		row = []
		for y0, y1 in zip(ys, ys[1:]):
			got = sum(opened_at(sections, deep, x0 + (x1 - x0) * s, (y0 + y1) / 2) for s in (0.2, 0.5, 0.8)) / 3
			open_ = sum(opened_at(sections, deep, x0 + (x1 - x0) * s, (y0 + y1) / 2) > 0.3 * ask["rise"] for s in (0.2, 0.5, 0.8)) > 1
			if not open_:
				row.append(None)
				continue
			luck = rng.random()
			if beds:
				k = min(range(len(beds)), key=lambda k: abs(beds[k] - got))
				k += 1 if luck > 0.72 else -1 if luck < 0.22 else 0
				k = min(max(k, 0), len(beds) - 1)
				while k < len(beds) - 1 and beds[k] < reach:
					k += 1
				got = beds[k]
			else:
				got = min(max(got * (1 + (0.09 * rng.random() if luck > 0.7 else -0.12 * rng.random() if luck < 0.25 else 0)), reach), top)
			row.append(round(got, 2))
		under.append(row)
	# (nothing hangs by itself: a block lower than every one it touches by more than it is wide went with the others)
	for i, row in enumerate(under):
		for j, z in enumerate(row):
			if z is not None:
				by = [under[i + a][j + b] if 0 <= i + a < len(under) and 0 <= j + b < len(row) else 99.0 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
				near = min(0.0 if q is None else q for q in by)
				if near - z > 0.7 * (xs[i + 1] - xs[i]):
					row[j] = near
	return {"x": [round(x, 2) for x in xs], "y": [round(y, 2) for y in ys], "under": under}


def oblique(rock, ask, sections, joints):
	"""One long joint that leans across a shoulder, from the opening's edge up into the wall."""
	rng, front = random.Random(ask["seed"] * 19 + 1), sections[0]["outline"]
	side = rng.choice((-1, 1))
	z = ask["rise"] * rng.uniform(0.62, 0.8)
	x = [p[0] for p in front]
	edge = side * max(side * v for v in x)
	return {"side": side, "at": [round(edge - side * 0.08 * ask["span"], 2), round(z, 2)], "lean_deg": round(rng.uniform(42, 58), 1), "back_m": round(min(0.05 * ask["deep"] + 0.15, 0.9), 2), "low_m": round(ask["rise"] * rng.uniform(0.34, 0.46), 2)}


def heap(rock, ask, sections, fell):
	"""What fell and was left, against ONE leg: big ones first, each set down where the heap is lowest, near the leg; the passage is left free."""
	rng, (least, most), outline = random.Random(ask["seed"] * 23 + 9), rock["block_m"], sections[1]["outline"]
	side = ask.get("heap_side", rng.choice((-1, 1)))
	(x0, z0), (x1, z1) = outline[0], outline[-1]
	ends = [x for x, z in outline if z < 0.3 * ask["rise"] + z0 + (z1 - z0) * min(max((x - x0) / (x1 - x0), 0.0), 1.0)]		# (over the ground between its two feet)
	foot, wide = side * max(side * x for x in ends), max(ends) - min(ends)
	most = min(most, 0.3 * ask["span"], 0.5 * ask["rise"])
	sizes, left = [], fell
	while left > 0.02 * fell and len(sizes) < 90:		# (many small ones, few large: most of the stone is in the large)
		small = max(least, (0.2 if "heap_side" in ask and ask["by"] == "sea" else 0.07) * most)		# (the sea carries the small ones off)
		s = most * (small / most) ** (rng.random() ** (1.7 if small > 0.1 * most else 0.55) if len(sizes) > 1 else 0.12)
		sizes.append(s)
		left -= 0.42 * s ** 3
	sizes.sort(reverse=True)
	reach = min(0.42 * wide, 2.2 * (3 * fell / (math.pi * 0.7)) ** (1 / 3) + most * 0.4)
	cell = max(0.25, reach / 40)
	high, out = {}, []
	low = ask["ground"][0 if side < 0 else 1]
	middle = ask["deep"] * rng.uniform(0.2, 0.8)		# (it came down nearer one face than the other)
	for s in sizes:
		best = None
		for _ in range(24):
			d = abs(rng.gauss(0, 0.5)) * reach
			x, y = foot - side * (0.25 * s + min(d, 0.45 * ask["span"])), middle + rng.gauss(0, 0.32) * max(ask["deep"], 1.6 * reach)
			if side * (foot - side * (0.25 * s + d)) < -0.1 * ask["span"] or d + 0.5 * s > reach and s > 0.8:
				continue
			on = [(i, j) for i in range(int((x - 0.38 * s) / cell), int((x + 0.38 * s) / cell) + 1) for j in range(int((y - 0.38 * s) / cell), int((y + 0.38 * s) / cell) + 1)]
			h = sorted(high.get(q, 0.0) for q in on)
			z = h[int(0.55 * (len(h) - 1))]
			cost = z + 0.45 * d + 0.4 * (h[-1] - h[0]) + rng.uniform(0, 0.25) * s
			if best is None or cost < best[0]:
				best = (cost, x, y, z, on, h[-1] - h[0])
		if best is None:
			continue
		_, x, y, z, on, rough = best
		for q in on:
			high[q] = max(high.get(q, 0.0), z + 0.5 * s)
		tilt = 1.0 if z > 0.1 else 0.45
		out.append({"at": [round(x, 2), round(y, 2), round(low + z, 2)], "size_m": round(s, 2), "turn_deg": round(rng.uniform(0, 360)), "tilt_deg": round(rng.gauss(0, 13) * tilt, 1), "roll_deg": round(rng.gauss(0, 13) * tilt, 1)})
	return {"side": side, "m3": round(fell), "laid_m3": round(sum(0.42 * b["size_m"] ** 3 for b in out)), "reach_m": round(reach, 1), "blocks": out}


def picture(path):
	import matplotlib
	matplotlib.use("Agg")
	import matplotlib.pyplot as plt
	tint = {"white_limestone": "#e6dfcd", "red_beds": "#b5623f", "slate": "#6f7885", "granite": "#a9a39c", "basalt_columns": "#4d4b4c", "reef_limestone": "#d2c7a8", "ice": "#bcdcea", "lava_flows": "#5c4742"}
	fig, axes = plt.subplots(3, 3, figsize=(18, 15), dpi=110)
	for seed, ax, (rock, span, rise, over, deep, by) in zip(range(11, 20), axes.flat, CASES):
		got = plan({"rock": rock, "span": span, "rise": rise, "over": over, "deep": deep, "by": by, "ground": [0.0, 0.0], "seed": seed})
		ax.set_title("%s, %d m wide, %d m high%s" % (rock.replace("_", " "), span, rise, "" if got["stands"] else ": REFUSED"), fontsize=13)
		side = 0.5 * span + max(0.28 * span, 3)
		ax.fill([-side, side, side, -side], [0, 0, rise + over, rise + over], color=tint[rock])
		if got["stands"]:
			for s, shade in ((got["sections"][0], "#8f8778"), (got["sections"][1], "white")):
				ax.fill(*zip(*s["outline"]), color=shade)
			ax.plot(*zip(*got["sections"][0]["outline"]), color="#222", lw=1.6)
			j = got["lattice"]		# (each row of blocks through the wall, the deeper the paler)
			for r in range(len(j["y"]) - 1):
				line = [(x, 0.0 if row[r] is None else row[r]) for x0, x1, row in zip(j["x"], j["x"][1:], j["under"]) for x in (x0, x1)]
				ax.plot(*zip(*line), color=(0.75, 0.25, 0.1), lw=1.0, alpha=0.85 - 0.6 * r / len(j["y"]))
			for b in got["heap"]["blocks"]:
				ax.add_patch(plt.Rectangle((b["at"][0] - b["size_m"] / 2, b["at"][2]), b["size_m"], 0.55 * b["size_m"], angle=b["tilt_deg"], fc=tint[rock], ec="#444", lw=0.5))
			ax.text(0, -0.07 * (rise + over), "%s; %d m3 of blocks at its foot" % (got["kind"], got["fell_m3"]), ha="center", va="top", fontsize=11)
		else:
			ax.text(0, rise / 2, got["why"], ha="center", wrap=True)
		ax.fill([-0.25, 0.25, 0.25, -0.25], [0, 0, 1.8, 1.8], color="#c02020")
		ax.set_aspect("equal"); ax.axis("off")
	fig.tight_layout(); fig.savefig(path); print(path)


def main():
	p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	p.add_argument("--rock"); p.add_argument("--span", type=float); p.add_argument("--rise", type=float); p.add_argument("--over", type=float); p.add_argument("--deep", type=float)
	p.add_argument("--ground", default="0,0"); p.add_argument("--by", default="sea"); p.add_argument("--seed", type=int, default=1); p.add_argument("--dip", type=float); p.add_argument("--out"); p.add_argument("--cases"); p.add_argument("--joints", default="", help="the wall's own levels, metres over its foot")
	o = p.parse_args()
	if o.cases:
		picture(o.cases)
		return 0
	got = plan({"rock": o.rock, "span": o.span, "rise": o.rise, "over": o.over, "deep": o.deep, "by": o.by, "ground": [float(v) for v in o.ground.split(",")], "seed": o.seed, "dip": o.dip, **({"beds": sorted(float(v) for v in o.joints.split(","))} if o.joints else {})})
	if o.out:
		with open(o.out, "w", encoding="utf-8", newline="\n") as f:
			json.dump(got, f, indent="\t")
	print(json.dumps({k: v for k, v in got.items() if k not in ("sections", "lattice", "heap")}))
	return 0 if got["stands"] else 1


if __name__ == "__main__":
	sys.exit(main())
