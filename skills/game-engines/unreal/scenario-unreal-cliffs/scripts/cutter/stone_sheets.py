"""A ROCK THAT SPLITS IN ONE STEEP DIRECTION: slate, schist, gneiss, granite in sheets. No rock is named here: a rock asks for it by its words (rocks/<rock>.json), a mass by its own. In Blender.
	stood		how its face stands on its sheets, by the angle between them
	planes_of	"planes_deg": the three ways it comes apart, already turned for the way the wall looks
	sheeted		"masses": {"built": "sheets"}: the maker of its masses
	lies		how what fell from it lies in the heap (rock_steps.fallen)
	edges		"breaks": {"leaves"}: which of its faces are a book's edge
	cleaved		"relief": "sheets": its skin"""
import math

import numpy as np
from mathutils import Quaternion, Vector

import stone_cuts as K
from stone_relief import F, hashed, noise3, step, tell


def planes_of(c):
	"""The three directions a rock comes apart in, when its file says them ("planes_deg": how steep each lies and to which side it dips, degrees; the first governs: its beds, or its cleavage)."""
	return np.array([(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)) for a, b in np.radians(c["planes_deg"])])


def stood(c, k):
	"""How the wall stands on its sheets, from its planes alone (x along it, -y the void). Its sheets' normal, their ends' (turned to look at the void), the way up along both; the tangent of the lean of its face, and of what closes it behind.
	Sheets that lean to the void: nothing steeper stands, the face lies back as they do, and more where they slid ("slid_deg", the more they look at the void). Sheets that lean into the rock hold it up: the face stands at "stands_deg", and each breaks off where it would hang out."""
	lay, end, up = planes_of(c)
	end = -end if end[1] > 1e-9 else end
	way = K.unit(np.cross(lay, end))
	way = way if way[2] > 0 else -way
	way = way if abs(way @ up) < math.cos(math.radians(10)) else up		# (the third plane's own normal is the way up along the two others only where it is square to them, or nearly: a flat joint of 19 degrees under two upright ones read as a lean of 16 for 2)
	along = math.degrees(math.atan2(way[1], way[2]))
	slides = max(0.0, -lay[1] / math.hypot(lay[0], lay[1]) - 0.5) * 2
	face = max(along + k["slid_deg"] * slides, k["stands_deg"]) if slides > 1e-6 or along < k["stands_deg"] else along
	return lay, end, up, math.tan(math.radians(face)), math.tan(math.radians(max(k["back_lean_deg"], face - 3.0))), abs(math.tan(math.radians(face - along)))


def sheeted(p, c):
	"""A cliff of a rock that splits in one steep direction ("masses": "built": "sheets"), WHATEVER WAY ITS WALL LOOKS ("looks_deg" of the piece). The rock is packs of sheets between two planes of the cleavage, broken by the joint that ends them and by the one across them; THE WALL IS WHERE THEY STOP: a face laid through them (stood), each pack drawn back along itself, length by length, to where it meets that face.
	All it shows follows from the angle: sheets that run into the wall end toward you, a book's edge; aslant to it, a saw, each step one pack's side and its broken end; along it, great slabs one behind another, parted by the joints that cross them all; leaning into the rock, short lengths that stand out a little and break off; leaning to the void, a slope of bare slabs.
	"fins": [how thick, metres across the sheets; how far in its end stands (below 0: out); how many metres of the head are gone], from the left (from the back, where the sheets lie along the wall and lean to the void). The rest is the rock's: sheet_m, the packs of a fin; end_m, how far one ends behind the next; part_m, how long a pack is between two breaks across it, part_out_m, how far back the upper part stands; stand_m, how far a length may stand out from the face or behind it before it breaks; slab_m, how far apart the joints are that part a slab along the wall; stray_m, how thick a fin may be, across the wall, before its ends start again from the face; splay, how often an end is broken aslant; deep_m behind its end; lap_m; tilt_deg;
	loose, how many of the slabs that lie against the wall have slid and lean ("loose_deg": in their plane, and out of it)."""
	import rock_steps as S
	k, rng, H, W, out = {**c["masses"], **p.get("masses", {})}, np.random.default_rng(p["seed"]), p["high_m"], p["wide_m"], []
	luck, back_ = np.random.default_rng([p["seed"], 7]), c["breaks"]["set_back_m"]
	lay, end, up, face, behind, leaves_it = stood(c, k)
	def splinter(v, f, broken):
		"""What the side of the piece left of a pack: its breaks would leave it in the air. Where the packs are broken in lengths, a narrow one too, and one that lies whole behind what closes the wall."""
		q = v - v.mean(0)
		m3 = abs(np.einsum("ij,ij->i", q[f[:, 0]], np.cross(q[f[:, 1]], q[f[:, 2]])).sum()) / 6
		return m3 < 0.3 and v[:, 2].min() > foot + 0.5 or broken > 1e-6 and (np.ptp(v[:, 0]) < 1.8 or (v[:, 1] - v[:, 2] * behind).min() > k["core_m"] + 0.3)
	ends = np.linalg.inv(np.stack((lay, end, up)))		# (from how far along each to a point)
	foot, deep = -c["foot_m"], max(k["back_m"], H * face + k["core_m"] + 1.5)
	corners = np.array([(x, y + max(z, 0.0) * lean, z) for x in (-W / 2, W / 2) for y in (0.0, 6.0) for z in (foot, H) for lean in (0.0, face)])
	box, side = corners @ lay, 1 if lay[1] < 0 else -1		# (side: which side of a pack looks at the void)
	slant = lay[0] if abs(lay[0]) > 0.05 else math.copysign(0.05, lay[0])
	def meets(s_, in_, z):
		"""How far along itself the sheet s_ meets the face, in_ metres behind it, at this height."""
		y = z * face + in_
		return np.array(((s_ - lay[1] * y - lay[2] * z) / slant, y, z)) @ end
	s, high, packs = box.min(), box.max(), []
	fins, n = p["fins"], 0
	while s < high:
		thick, in_, gone = fins[n % len(fins)]
		stop, from_, first = s + thick, s, True
		while s < stop - 0.2:
			b = k["sheet_m"][0] + (k["sheet_m"][1] - k["sheet_m"][0]) * rng.random() ** 2
			b = stop - s if stop - s - b < k["sheet_m"][0] else b
			if abs(lay[1]) * (s - from_) > k["stray_m"]:
				from_ = s
			step_ = 0.0 if first else rng.choice((-1, 1), p=(0.62, 0.38)) * min(rng.uniform(*k["end_m"]), 1.2 * b)
			packs.append((s, s + b, (from_, in_, n), step_, gone + rng.uniform(*k["head_m_gone"])))
			s, first = s + b, False
		n += 1
	turned = [K.unit(lay + math.tan(math.radians(k["tilt_deg"])) * rng.normal(0, 0.5, 3)) for _ in range(len(packs) + 1)]
	spot = lambda s_, t_, z: ends @ (s_, t_, (z - ends[2] @ (s_, t_, 0)) / ends[2, 2])		# (the point so far along two of them, at this height)
	where = lambda i, z: meets(*packs[i][2][:2], 0.0) + (meets(*packs[i][2][:2], z) - meets(*packs[i][2][:2], 0.0) if leaves_it > 1e-6 else 0.0) + packs[i][3]
	low_t, high_t = (corners @ end).min(), (corners @ end).max()
	joints = [low_t - luck.uniform(0, k["slab_m"][0])]		# (they cross all the packs)
	while joints[-1] < high_t:
		joints.append(joints[-1] + luck.uniform(*k["slab_m"]))
	shares, made = {}, 0
	for i, (s0, s1, (from_, _, one_), _, gone) in enumerate(packs):
		mid, z, parts = (s0 + s1) / 2, foot, []
		top = H - max(gone, 0.0)
		mine = [t for t in joints if luck.random() < 0.7]
		if side < 0 and leaves_it > 1e-6 and (from_, one_) not in shares:		# (a fin that hangs out breaks as one, on one joint across it: its packs end near one another, a ledge)
			shares[from_, one_], at_ = [], foot - luck.uniform(0, 1) * k["stand_m"][1] / leaves_it
			while at_ < H:
				at_ += max(k["stand_m"][0] * (k["stand_m"][1] / k["stand_m"][0]) ** luck.random() / leaves_it, 1.6)
				shares[from_, one_].append(at_)
		breaks_ = [q + luck.normal(0, 0.35) for q in shares.get((from_, one_), ())]
		while z < top - 1.5:
			long_ = rng.uniform(*k["part_m"])
			long_ = min([long_, *[q - z for q in breaks_ if q > z + 1.2]])
			long_ = top - z if top - z - long_ < min(3.0, long_) else long_
			parts.append((z, z + long_))
			z += long_
		back = 0.0
		for n, (z0, z1) in enumerate(parts):
			back += 0.0 if not n else rng.uniform(*k["part_out_m"]) * (1 if rng.random() < 0.85 else -0.2)
			at_, seen = (z0 + z1) / 2, s1 if side > 0 else s0
			te = where(i, at_) - back		# (end looks out: less of it is farther in)
			fell = te < low_t - 0.5		# (all of it stands before the face)
			reach = (z1 - z0) / 2 + min(0.5 * k["stand_m"][1] / max(leaves_it, 1e-6), 0.25 * sum(k["part_m"])) if leaves_it > 1e-6 else 0.0
			hides = min(where(i + side, at_ + q) for q in (-reach, reach)) - back - k["part_out_m"][1] if 0 <= i + side < len(packs) else -1e9		# (its side is seen as far as the end of the one before it, whose own lengths are not these)
			inner = lambda t: spot(seen, t, at_)[1] - at_ * face		# (how far behind the face it is there)
			cols = [(te, te - k["deep_m"])]
			if te - k["deep_m"] > high_t or te - k["deep_m"] - hides > -10 * end[1] and inner(te - k["deep_m"]) < k["core_m"] - 1.5:		# (a slab along the wall: on from joint to joint as far as it is seen. The more the ends look out, the farther in its flank goes before it is missed: the flank behind it is seen instead)
				cols, t = [], te
				for stop in [*sorted((q for q in mine if q < te - 1.6), reverse=True), low_t - 3.0]:
					if t < low_t or cols and (t < hides or inner(t) > k["core_m"]):
						break
					if stop < high_t:
						cols.append((t, stop))
					t = stop
			for m, (ta, tb) in enumerate(cols):
				buried = inner(max(min(ta, high_t), low_t)) > k["core_m"] + 4.0
				a, aside = spot(mid, ta, at_), k["side_m"] - 1.2 * back_ * ((2 * i + n + m) % 4)		# (cut off beside, no two in one plane)
				ragged = lambda v, much: K.unit(v + much * rng.normal(0, 1, 3))
				one, two = (n % 2 + 2 * (m % 2)) * back_ if side > 0 else 0.0, (n % 2 + 2 * (m % 2)) * back_ if side < 0 else 0.0		# (the side that is seen: two lengths of one pack are never in one plane)
				planes = [(lay * (s1 - one), turned[i + 1]), (lay * (s0 - k["lap_m"] + two), -turned[i]), (a, ragged(end, 0.05)), (a - end * (ta - tb + 0.3 * (len(cols) > 1)), -end), ((0, 0, foot), (0, 0, -1)), ((0, deep, 0), (0, 1, 0)), ((-W / 2 - aside, 0, 0), (-1, 0, 0)), ((W / 2 + aside, 0, 0), (1, 0, 0)), ((0, 0, H), (0, 0, 1))]
				middle = ta if len(cols) < 2 else (ta + tb) / 2
				head, low = spot(mid, middle, z1), spot(mid, middle, z0)
				for way in (1, -1):		# (its two ends torn: a tooth, never a cut)
					planes.append((head + way * lay * rng.uniform(0.0, 0.3) * (s1 - s0), ragged(up + end * rng.uniform(0.15, 1.1) * (1 if len(cols) < 2 else rng.uniform(-0.9, 0.9)) + way * lay * rng.uniform(0.0, k["torn"]), 0.12)))
					if n:
						planes.append((low - up * 0.6 + way * lay * rng.uniform(0.0, 0.3) * (s1 - s0), ragged(-up + end * rng.uniform(0.1, 0.9) * (1 if len(cols) < 2 else 0.2) + way * lay * rng.uniform(0.0, k["torn"]), 0.12)))
				for way, at, near in ((1, head, z1 - z0), (-1, low, z1 - z0)):
					if (way > 0 or n) and not m and rng.random() < k["splay"] * min(1.0, -1.16 * end[1]):		# (broken aslant across the sheets: its corner is gone)
						planes.append((spot(mid, ta, at[2]) - way * up * rng.uniform(0.1, 0.45) * near, ragged(end + way * up * rng.uniform(0.2, 0.9), 0.08)))
				if len(cols) > 1 and side > 0 and s1 - s0 < 1.3 and luck.random() < k["loose"]:		# (a slab of the slope that slid: turned in its plane, and leaning out from its foot)
					turn = np.array(Quaternion(Vector(lay), math.radians(luck.choice((-1, 1)) * luck.uniform(0.4, 1.0) * k["loose_deg"][0])).to_matrix()) @ np.array(Quaternion(Vector(K.unit(np.cross(up, lay))), math.radians(luck.uniform(0.4, 1.0) * k["loose_deg"][1])).to_matrix())
					planes = [(low + turn @ (np.asarray(co, float) - low), turn @ np.asarray(no, float)) if j not in (4, 5, 6, 7, 8) else (co, no) for j, (co, no) in enumerate(planes)]
				got = None if fell or buried else S.hewn(planes, [], k["cell_m"], 6.0)
				if got is None or len(got[1]) < 4 or np.ptp(got[0], 0).max() < 1.0:
					continue
				v, f, _ = got
				young, made = 0.4 * (rng.random() < k["young"]), made + 1
				if splinter(v, f, leaves_it):
					continue
				out.append({"at": v, "tri": f, "fresh": np.full(len(v), young, F), "seed": made - 1 + 97 * p["seed"] % 1000, "name": "mass", "bed": 0.0, "shut": {3} if not m else {2, 3}, "hewn": (planes, [], young, np.eye(3), np.zeros(3))})
	got = S.hewn([((0, k["core_m"], 0), (0, -1, behind)), ((0, deep, 0), (0, 1, 0)), ((-W / 2 + 1, 0, 0), (-1, 0, 0)), ((W / 2 - 1, 0, 0), (1, 0, 0)), ((0, 0, foot), (0, 0, -1)), ((0, 0, H - k["core_gone_m"]), K.unit(up + (0, 0, 1)))], [], 1.0, 6.0)
	out.append({"at": got[0], "tri": got[1], "fresh": np.zeros(len(got[0]), F), "seed": made + 97 * p["seed"] % 1000, "name": "mass", "bed": 0.0, "hewn": ([], [], 0.0, np.eye(3), np.zeros(3))})
	tell("sheets:", {"looks_deg": p.get("looks_deg", 180), "face_deg": round(90 - math.degrees(math.atan(face)), 1), "sheets_to_face_deg": round(math.degrees(math.acos(min(1.0, abs(lay[1]) / math.hypot(lay[0], lay[1])))), 1), "lean": "to the void" if lay[1] < 0 else "into the rock", "packs": len(packs), "masses": len(out)})
	return out


def lies(c):
	"""How a plate that fell from such a wall comes to rest, before it is let go: what share of the heap's slope it lies at (over 0: down with it, as it slid; under 0: tilted back to the wall, as it toppled), and how far its long side is turned from along the wall to down the slope, radians."""
	if "planes_deg" not in c:
		return 0.6, 0.0
	lay = planes_of(c)[0]
	void = -lay[1] / math.hypot(lay[0], lay[1])
	return 0.35 + 0.5 * void, math.pi * max(0.0, void - 0.5 - 1e-9)


def edges(b, planes, c):
	"""The faces of a mass that cross its sheets, where leaves are drawn back (stone_cuts.leaved)."""
	lay, out = planes_of(c)[0], []
	for j, (co, no) in enumerate(planes):
		if j in b.get("shut", ()):
			continue		# (parted inside the rock: nobody sees that end)
		no = K.unit(np.asarray(no, float))
		on = b["at"][np.abs((b["at"] - co) @ no) < 0.02]
		if abs(no @ lay) < 0.7 and no[1] < 0.5 and no[2] > -0.6 and len(on) > 3:
			out.append({"co": np.asarray(co, float), "no": no, "lay": lay, "on": on})
	return out


def cleaved(c, p, at, more, n_v, h):
	"""The same answer as limestone's, for a rock that splits in sheets: its sides bowed and stepped by a leaf where one came off, its ends a book's edge, veins that stand out across it. Numbers: "weather": bow_m, sheet_m, leaves, veins, tones."""
	free, scar, seed, _, edge, seen, sky = more.T
	k, s0, heap_ = c["weather"], p["seed"], bool(p.get("heap"))
	axes = np.array([p["ways"][int(round(float(q)))] for q in np.unique(seed)])[np.unique(seed, return_inverse=True)[1].ravel()] if heap_ else np.broadcast_to(planes_of(c), (len(at), 3, 3))
	s, t, d = (np.einsum("ij,ij->i", at, axes[:, i]) for i in range(3))
	flat = np.abs(np.einsum("ij,ij->i", n_v, axes[:, 0]))
	across, own = 1 - step(0.55, 0.9, flat), hashed(seed, seed * 0, s0 + 9)
	b = k["bow_m"][0] * noise3(at + 9.1 * own[:, None], 4.5, s0 + 1, 2) + k["bow_m"][1] * noise3(at + 9.1 * own[:, None], 1.1, s0 + 2, 3)
	q = b / k["sheet_m"] + 0.3
	rim = q - np.floor(q)
	move = (1 - across) * (0.35 * b + 0.65 * k["sheet_m"] * (np.floor(q) + step(0.8, 1.0, rim))) * (0.12 if heap_ else 1.0)
	at_leaf = np.zeros(len(at), F)
	for n, one in enumerate(k["leaves"]):
		hold = 1 - step(0.5, 1.0, h / one["thick_m"])
		v = s / one["thick_m"] + 0.25 * noise3(at, 2.0, s0 + 20 + n, 2)
		move += across * hold * one["out_m"] * K.ends_of(v, d / one["long_m"], np.clip(2 * h / one["thick_m"], 0.15, 1.0), s0 + 40 + n) * (0.5 if heap_ else 1.0)
		at_leaf = np.maximum(at_leaf, across * hold * (1 - step(0.0, 0.25, v - np.floor(v))))
	vein = np.zeros(len(at), F)
	for n in range(k["veins"]["many"]):		# (quartz in old cracks, across the sheets: harder, it stands out)
		r = np.random.default_rng([s0, n, 3])
		no = K.unit(planes_of(c)[1 + n % 2] + r.normal(0, 0.25, 3))
		far = at @ no - r.uniform(*k["veins"]["at_m"]) + 0.12 * noise3(at, 1.5, s0 + 60 + n, 3) + k["veins"].get("slip_m", 0.0) * across * (hashed(np.floor(s / 0.34), s * 0, s0 + 70 + n) - 0.5)		# (each leaf slid a little on the next since it was filled)
		wide = r.uniform(*k["veins"]["wide_m"]) * (0.25 + 0.75 * step(0.35, 0.7, 0.5 + 0.8 * noise3(at, 0.9, s0 + 90 + n, 2)))		# (it swells and pinches: of one width, it was laid on)
		vein = np.maximum(vein, (1 - step(0.5, 1.0, np.abs(far) / np.maximum(wide, 0.6 * h))) * step(0.45, 0.55, 0.5 + 0.8 * noise3(at, 3.5, s0 + 80 + n, 2)))
	move += k["veins"]["out_m"] * vein
	move += k["grain"][0] * noise3(at, 0.3, s0 + 11, 3) * (1 - step(0.07, 0.15, h))
	soil = step(0.6, 0.85, n_v[:, 2]) * step(0.3, 0.9, sky) * step(0.42, 0.6, 0.5 + 0.8 * noise3(at, 1.3, s0 + 13, 2) + p.get("moss", 0.0))
	move += soil * 0.03
	move *= p.get("carved", 1.0) * (step(-0.35, -0.02, free) * 0.75 + 0.25)
	o = k["tones"]
	fresh = np.clip(scar * (0.75 + 0.5 * noise3(at, 1.6, s0 + 15, 2)) + 0.8 * vein, 0, 1)
	rust = np.clip(o["ochre"] * (step(0.52, 0.7, 0.5 + 0.8 * noise3(at * (1, 1, 0.4), 3.2, s0 + 17, 3)) * (0.35 + 0.65 * across) + 0.4 * at_leaf) * (1 - vein), 0, 1)
	foot = 1 - step(0.3, 1.8, at[:, 2] + noise3(at, 1.7, s0 + 27, 2))
	wet = np.clip(o["dark"] * (0.6 * at_leaf + step(0.5, 0.66, 0.5 + noise3(at * (1, 1, 0.1), 1.6, s0 + 19, 2)) * (1 - scar)) + 0.4 * foot, 0, 1)
	return np.stack((move, fresh, rust, soil, wet), 1).astype(F)
