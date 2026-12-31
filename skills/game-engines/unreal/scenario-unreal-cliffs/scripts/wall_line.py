"""Which piece of rock stands where on a wall, from the wall's line, or from a river and a stack of beds. No engine: a plan is a file, and it is judged before anything is laid.

	python wall_line.py <wall.json> <out folder>		(system Python: numpy, scipy; 17 s and 2 GB for 14 walls of 876 m, 39 storeys of 30 by 36 m, on eight cores; a gorge of 1,496 pieces 100 s. It says at once how many storeys are asked and how long that takes, then a line a wall.
	A wall that is done is kept beside the plan (<name>.walls) until the plan is written: a run that was stopped takes it up. The GLBs are at their TRUE SIZE in metres: pieces of 1.5 m were drawn for ever on a wall of 100 m, and are refused)

TAKES		<wall.json>, metres, x north, y east, z up (the engine's axes over 100):
	"name"
	"line"		[{"at": [x, y], "foot": z, "head": z}, ...]: the wall's own rock as a walker would draw it from above, a point where it turns or changes height
	"looks_deg"	the way the wall looks, a yaw of the engine (0 to +x, 90 to +y): it says which side of the line is the void
	"river"		(a gorge, in the place of "line" and "looks_deg") {"line": [[x, y], ...], "radius_m": the bends' own, "floor_m": width of the floor, "wide_m": the river's bed, 0 for a dry floor, "deep_m", "back_m": plateau
				behind the rim}: both banks are cut from the one stack of beds. "top_m" and "floor_m" are the heights of the rim and of the floor
	"dip"		{"deg", "to_deg": the yaw it goes down to}: beds and walls lean with it, on both banks
	"family"	("covered": [names] of storeys whose own ends are cut straight for more than 8 m: they stand where a neighbour hides both)
				{"folder": where the GLBs are, "storey": [names], "heap": [...], "block": [...], "stone": [...], "corner": [...], "mirror": true}: storeys are the wall; blocks fill what they leave
				(none: it stays bare, and is counted); heaps lie at the foot; stones (blocks when none is named) are what scree.py sows. A rock in sheets, or in tilted
				beds, keeps their way in the world: a name is then {"name", "looks_deg", "turns_deg", "sheets_deg"}, the bearing the piece was cut for and how far it may be turned (bearings.py; the three may be said once on
				the family). It stands only where the wall looks that way, never mirrored. A bed taller than a piece may be, cut in storeys that share one face: {"name": "a", "parts": ["a_high", "a_low"], "down_m": 30}, the
				meshes from the head down and how far each stands under the one over it. The plan moves them as one rock (one turn, one set back, never one without the other) and writes them one by one
				"event": [...] (the family's): what is known again once seen, an alcove, great arches. It is never drawn: it stands only where "forms" asks it. {"name", "parts", "down_m", "foot": [what fell from it, cut in its own frame]}
	"forms"		[{"name": an event of the family there, "at": [x, y], "mirror": false}, ...]: each has its cause at that place (causes.py), and stands on the nearest wall that has it; one form never twice within once_m
	"beds"		(a stack, from the rim down: a canyon) [{"rise_m", "kind": "wall" | "slope", "deg": 35, "family": {...}}, ...]: "line" is then the rim, "foot" the river; a hard bed is a wall with a family of
				its own when it says one, a soft one a slope of the ground with "ribs" [{"at": 0 to 1 down the slope, "m": how far it stands out}]; each bed starts where the one above it ends.
				wall_ground.py shapes that ground, and reads its walls back from it
	"walls"		(written by wall_ground.py read, from a height map) the lines themselves, with "ground" and "table"
	"ways"		[{"line": [[x, y], ...], "wide_m", "name", "roofed"}, ...] the map's: paths, stairs, chutes, ways back up. No piece, no heap, no stone as high as the walker's step stands on a way's width and margin_m on each side, nor over it (6 m of air alone for one that is "roofed": under an arch, a brow); each is walked again once all is laid ("ways" of the plan)
	"falls"		[a place of the form "fall", as causes.py writes it, ...], or the path of a <name>.causes.json: no rock stands in what it says stays clear of the water ("clear")
	"built"		the path of built.json, or what it holds: {"axes": "[east, north, up]", "built": [{"id", "footprint", "doors", "paving", "feet", "under_m"}, ...]}, what men built as it STANDS. Its axes are read and turned to these; without the word it is refused.
				No heap, block or stone stands in a footprint or on a paving, nor in the door_m before a door; under a bridge ("under_m") only its feet are kept. A wall is not moved for a house: it is told ("built" of the plan)
	"body"		{"slope_deg", "step_m", "tall_m"} of who walks there (a project's profile, its "body"); 45, 0.5 and 1.8 when unsaid. The map, the ways and this plan read one number
	"sun"		{"aside_deg", "up_deg"}, of the plot
	"eyes"		[{"name", "at": [x, y], "over": metres over the ground there, "to": [x, y, z] or "aim": metres over the ground, "fov"}, ...]: eyes that are held from a plan to the next
	"words"		what is not to be as WORDS says
WRITES		<name>.plan.json: "pieces" (mesh, role, at, yaw, pitch, roll, scale, mirror; foot_m, the wall's foot over the piece's own; ladder_from_m, how far under the head of its bed the storey's own head stands: what a cutter
			asks to carry one ladder of beds through a high wall), "walls", "ledges", "ways" (each way up through a wall: its width at the narrowest, its slope), "bears", "never_seen" (how many of each role no eye on walkable ground meets: not laid; word hidden_every_m, how far apart those eyes stand, 0 lays all), "clad" (m2 of the true ground seen bare before each round of clothe; words clothe_rounds, clothe_m2, bare_deg), "unanswered" (the stretches no piece was cut for: "looks_deg", "from_deg", "to_deg", from which s to which), "traps" (hollows a walker gets in and not out of: found, filled with stones, left; "deep": those the ground or a block must close; traps.py), "scree", "eyes", "counts", "times"; <name>.ground.glb: the ground those pieces stand on (its apron, its face, its plateau,
			its slopes), to judge on a plot; a true place has a ground of its own.

A piece is read off its mesh, never off a sheet: what stands before the eye, its foot, its head. Frame of a piece here and in unreal/import_rock.py: it looks along +x, the pivot is under the middle of
its box; its GLB has y up and its face to +z.

THE RULES	A storey hangs by its head: beds told in metres under it run on from a piece to the next, so no piece steps up or down from its neighbour, and all wear one scale: 1, or up to
			scale_most for the whole wall when that spares it a row that would be nearly all buried. The next storey's head stands lap_up_m over the
			foot of the one above. Its face stands out_m before the ground's. Sides lap by lap_m to lap_most_m. A storey is chosen for the whole wall at once (tries): never a neighbour's mesh, beside or over,
			then the nearest twins as far apart as can be, a mirrored one counting for 0.6; no side over a side of the storey above. What rests past the last storey is a storey of its own from slack_m, below
			it the blocks'. A piece cut for a bearing stands only where the wall, over the piece's own width, looks within what it bears; a stretch none answers is left bare to the blocks and said with its bearing. A line that turns by more than corner_deg takes a corner of the family outward, or the storeys of both sides cross their ends; inward they meet in a joint that gapes. In a wall of several storeys no two heads
			of a lower row stand level (stagger_m), and what stands on a storey, of its wall or of another, is set back from its head by set_back_m, uneven; bite_share of a brow's storeys stand bite_m further back, their face lost. A storey whose foot hangs steps back until it stands. A heap has its back to the wall and stands at a joint, where rock falls.
THE COUNTS	bare: share of the wall's face that eyes at 25, 60 and 200 m, 1.7 m over the ground, and to each side, see through its storeys and blocks as they are laid; hole_m2: the largest such place. twins: neighbours of one mesh; the
			nearest twin and the nearest mirrored one, metres. hanging: storeys of the lowest row whose foot is over the ground. join: of the length where a storey stands on another, the share flush, hidden under
			the rock above, or a ledge, and the longest run at one level, metres."""
import hashlib
import json
import math
import os
import pickle
import random
import struct
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, label, maximum_filter1d, minimum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import bearings
import scree
import seats
import traps
import wall_ground
import wall_seen

WORDS = {"seed": 7, "lap_m": 1.5, "lap_most_m": 6.0, "over_m": 3.0, "lap_up_m": 1.5, "bury_m": 0.5, "slack_m": 8.0, "out_m": 0.6, "crest_m": 0.3, "face_deg": 88.0, "scale_most": 1.06, "apart_m": 120.0, "joint_m": 2.0, "tries": 400,
	"corner_deg": 50.0, "stagger_m": 4.0, "sag_most_m": 5.0, "set_back_m": [0.5, 6.0], "bite_share": 0.22, "bite_m": [2.0, 5.0], "least_m": 8.0, "fill_rounds": 4, "fill_scale": [0.3, 1.6], "hole_m2": 1.0, "once_m": 400.0, "heap_every_m": [22.0, 35.0], "heap_scale": [0.6, 1.3], "growth": 1.0, "foot_cost": 0.4, "foot_in_m": 0.4, "foot_scale": 1.0, "foot_down_m": 0.0, "twin_least_m": 40.0, "end_most_m2": 40.0, "front_most_m": 4.0, "bears_most_m": 10, "margin_m": 1.0, "door_m": 3.0, "clothe_rounds": 9, "clothe_m2": 2.0, "bare_deg": 55.0, "other_size": [1.15, 0.86, 1.3], "hidden_every_m": 14.0}
EYE = 1.7
BODY = {"slope_deg": 45.0, "step_m": 0.5, "tall_m": 1.8}
ROLES = ("storey", "corner", "event", "heap", "block", "stone")
PIECES = {}
CELL = 0.5
SECONDS_A_METRE = 0.03
WORK_MOST = 1.5e6		# (pairs of pieces a stretch of wall may ask in its draws, some 2 s: with many pieces it takes fewer draws, and says so)
STOREYS_MOST = 300		# (more than this on one wall, and the files are not at their true size: a wall of 200 by 60 m asks some 15)
KINDS = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}


def glb(path):
	"""The vertices of a GLB, metres, in the piece's frame (out, along, up)."""
	with open(path, "rb") as f:
		raw = f.read()
	size = struct.unpack("<I", raw[12:16])[0]
	said = json.loads(raw[20:20 + size])
	if said.get("extensionsRequired"):
		raise SystemExit("%s: packed (%s): write it again plain" % (path, said["extensionsRequired"]))
	out = []
	for mesh in said["meshes"]:
		for part in mesh["primitives"]:
			a = said["accessors"][part["attributes"]["POSITION"]]
			v = said["bufferViews"][a["bufferView"]]
			out.append(np.frombuffer(raw, "<f4", a["count"] * 3, 28 + size + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3))
	p = np.concatenate(out).astype(np.float64)
	return np.stack((p[:, 2], -p[:, 0], p[:, 1]), 1)


class Piece:
	"""A mesh as an eye meets it, or the storeys of one bed as the one rock they are: parts, their names from the head down; down: metres from one to the next. foot: what fell from it, in the frame of its lowest storey."""

	def __init__(self, folder, name, parts=None, down=0.0, foot=()):
		self.name = name
		clouds = [glb("%s/%s.glb" % (folder, one)) - (0, 0, k * down) for k, one in enumerate(parts or [name])]
		under = lambda q: np.array(((q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2, q[:, 2].min()))
		p = np.concatenate(clouds)
		low, high = p.min(0), p.max(0)
		self.parts = [(one, under(c) - under(p), float(np.ptp(c[:, 2]))) for one, c in zip(parts, clouds)] if parts else []		# (each part's own pivot in this frame, and how tall it is)
		fell = [glb("%s/%s.glb" % (folder, one)) - (0, 0, (len(clouds) - 1) * down) for one in foot]
		self.fell = [(one, under(q) - under(p), (q - under(p))[::7]) for one, q in zip(foot, fell)]
		p = p - under(p)
		_, first = np.unique(np.floor(p / 0.3).astype(np.int64) @ (1, 4096, 4096 ** 2), return_index=True)
		self.cloud = p[first]
		self.size = high - low
		at = np.floor(self.cloud[:, 1:] / CELL).astype(int)
		at -= at.min(0)
		self.front = np.full(at.max(0) + 1, -np.inf)
		np.maximum.at(self.front, (at[:, 0], at[:, 1]), self.cloud[:, 0])
		self.foot = np.full(self.front.shape[0], np.inf)
		np.minimum.at(self.foot, at[:, 0], self.cloud[:, 2])
		full = self.front > -np.inf
		self.face = float(np.percentile(self.front[full], 25))
		rows = full[:, full.any(0)].sum(0) * CELL		# (what it really covers, a row of height at a time: a piece has ragged sides)
		self.wide = float(min(np.median(rows), self.size[1]))
		self.tall = float(self.size[2])
		# a heap's back is its high side
		near, far = (self.cloud[side, 2] for side in (self.cloud[:, 0] > self.size[0] * 0.2, self.cloud[:, 0] < -self.size[0] * 0.2))
		self.backed = float(np.percentile(far, 90) - np.percentile(near, 90)) if len(near) and len(far) else 0.0


def turned(points, piece):
	"""Points of a piece's frame in the world, for its entry in the plan."""
	p = points * piece["scale"] * (1, -1 if piece["mirror"] else 1, 1)
	r = math.radians(piece["roll"]) if piece["role"] == "storey" else 0.0
	if r:
		p = np.stack((p[:, 0], p[:, 1] * math.cos(r) + p[:, 2] * math.sin(r), p[:, 2] * math.cos(r) - p[:, 1] * math.sin(r)), 1)
	a = math.radians(piece["yaw"])
	return np.stack((p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a), p[:, 2]), 1) + piece["at"]


STOOD = {}


def as_stood(p, pieces):
	"""turned(), kept for a piece that has not moved: a wall's neighbours are asked again and again (340 storeys: over half an hour before, all in turning them)."""
	key = (p["mesh"], tuple(p["at"]), p["yaw"], p["roll"], p["scale"], p["mirror"], p["role"])
	if key not in STOOD:
		if len(STOOD) > 1500:
			STOOD.clear()
		STOOD[key] = turned(pieces[p["mesh"]].cloud, p)
	return STOOD[key]


def apart(plan, pieces):
	"""The plan as it is laid: a rock of several storeys is written one mesh after the other, each where it stands in it."""
	out = []
	for p in plan:
		parts = pieces[p["mesh"]].parts if p["mesh"] in pieces else []
		for name, off, tall in parts:
			under = pieces[p["mesh"]].tall - off[2] - tall
			one = dict(p, mesh=name, of=p["mesh"], at=[float(v) for v in turned(off[None], p)[0]])
			if "ladder_from_m" in p:
				one["ladder_from_m"] = round(p["ladder_from_m"] + under * p["scale"], 2)
			out.append(one)
		out += [] if parts else [p]
		for name, off, _ in pieces[p["mesh"]].fell if p["mesh"] in pieces and not p.get("loose") else []:
			out.append({**{k: v for k, v in p.items() if k != "ladder_from_m"}, "mesh": name, "of": p["mesh"], "role": "heap", "at": [float(v) for v in turned(off[None], p)[0]]})
	return out


class Line:
	"""A wall's line, every half metre: where, its foot, its head, the way it looks there. The void is on the side a quarter turn from the way s runs: s runs to the right of who comes out of the wall."""

	def __init__(self, points, looks=None, face=88.0, bed=None, name=""):
		at = np.array([p["at"] for p in points], float)
		if looks is not None:
			x = np.array((math.cos(math.radians(looks)), math.sin(math.radians(looks))))
			if (at[-1] - at[0]) @ (-x[1], x[0]) < 0:
				points, at = points[::-1], at[::-1]
		s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(at, axis=0), axis=1))))
		self.long = float(s[-1])
		self.s = np.linspace(0, self.long, int(self.long / CELL) + 1)
		self.at = np.stack([np.interp(self.s, s, at[:, k]) for k in (0, 1)], 1)
		self.foot, self.head = (np.interp(self.s, s, [p[k] for p in points]) for k in ("foot", "head"))
		self.sags, self.ways, self.holds = {}, {}, {}
		self.lean, self.bed, self.name = 1.0 / math.tan(math.radians(face)), bed, name

	def way(self, s, wide):
		"""The yaw of the wall over a piece's width: square to its chord."""
		key = (round(s * 4), round(wide * 4))
		if key not in self.ways:
			a, b = self.where(s - wide / 2), self.where(s + wide / 2)
			self.ways[key] = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) - 90.0
		return self.ways[key]

	def where(self, s):
		if s < 0 or s > self.long:		# (past its ends the wall runs on straight)
			k = (0, 1) if s < 0 else (-2, -1)
			one, two = self.at[k[0]], self.at[k[1]]
			t = (two - one) / np.linalg.norm(two - one)
			return (one + t * s) if s < 0 else (two + t * (s - self.long))
		k = min(int(s / self.s[1]), len(self.s) - 2)
		t = s / self.s[1] - k
		return self.at[k] * (1 - t) + self.at[k + 1] * t

	def tell(self, what, s):
		k = min(max(int(s / self.s[1]), 0), len(self.s) - 2)
		t = min(max(s / self.s[1] - k, 0.0), 1.0)
		return float(what[k] * (1 - t) + what[k + 1] * t)

	def turn(self, s, half=9.0):
		"""How far the wall turns about a place, degrees: over 0 outward (a nose), under it inward."""
		return (self.way(min(s + half, self.long - 1), 8.0) - self.way(max(s - half, 1), 8.0) + 180) % 360 - 180

	def held(self, s, wide):
		"""How much of the line a piece of that width covers there: more on a nose, where its ends must cross its neighbours', a little more in a recess."""
		k = math.radians(self.turn(s, wide / 2)) / wide
		if abs(k) < 2e-3:
			return wide
		return 2 / k * math.atan(k * wide / 2) if k > 0 else 2 / -k * math.asin(min(1.0, -k * wide / 2))

	def bends(self, most):
		"""Where it turns sharply, outward or inward: [(s, degrees)]."""
		if self.long < 24:
			return []
		at = np.arange(6.0, self.long - 6, 1.0)
		turn, out = np.array([self.turn(s) for s in at]), []
		for k in np.argsort(-np.abs(turn)):
			if abs(turn[k]) < most:
				break
			if all(abs(at[k] - s) > 24 for s, _ in out):
				near = np.abs(turn) > abs(turn[k]) - 3		# (the middle of the turn, not the first place that sees it whole)
				near &= np.abs(at - at[k]) < 12
				out.append((float(at[near].mean()), float(turn[k])))
		return sorted(out)


def told(family):
	"""A family whose lists hold names alone, and "cut": what is said of the pieces made for one bearing."""
	if not family or "cut" in family:
		return family
	out = dict(family, cut={}, parts={})
	for role in ROLES:
		if role in family:
			rows = [one if isinstance(one, dict) else {"name": one} for one in family[role]]
			out[role] = [one["name"] for one in rows]
			out["parts"].update({one["name"]: (one.get("parts"), float(one.get("down_m", 0)), one.get("foot", ())) for one in rows if "parts" in one or "foot" in one})
			out["cut"].update({one["name"]: said for one in rows for said in [bearings.words(one, family)] if said and role != "stone"})
	return out


def looks(family, name):
	"""The two ways a piece may be laid, mirrored or not: one alone when its rock has a way in the world."""
	return (False, True) if family.get("mirror", True) and name not in family["cut"] else (False,)


def answers(family, name, way):
	return bearings.past(family["cut"].get(name), way) <= 0.0


def runs(on):
	"""The stretches of a row of yes and no: [(first, one past the last)]."""
	edges = np.flatnonzero(np.diff(np.concatenate(([0], np.asarray(on, int), [0]))))
	return list(zip(edges[::2], edges[1::2]))


def answered(line, family, pieces, k, parts):
	"""The stretches of a row where some piece may look the way its wall does, each as far as a piece may stand whose middle is in it."""
	if not all(n in family["cut"] for n in family["storey"]):
		return parts
	half, out = 0.5 * float(np.median([pieces[n].wide for n in family["storey"]])) * k, []
	at = np.arange(0.0, line.long + 0.5, 1.0)
	on = [(float(at[i]), float(at[j - 1])) for i, j in runs([any(answers(family, n, line.way(s, pieces[n].wide * k)) for n in family["storey"]) for s in at])]
	for a, b in parts:
		mine = [(lo, hi) for lo, hi in on if hi > a and lo < b]
		for i, (lo, hi) in enumerate(mine):
			lo = max(a, lo - half, (mine[i - 1][1] + lo) / 2 if i else a)
			hi = min(b, hi + half, (hi + mine[i + 1][0]) / 2 if i + 1 < len(mine) else b)
			if hi - lo > 3:
				out.append((lo, hi))
	return out


def unanswered(line, family, pieces, laid):
	"""Where the wall stands without a storey because none was cut for the way it looks there."""
	if not all(n in family["cut"] for n in family["storey"]):
		return []
	at, wide = line.s, float(np.median([pieces[n].wide for n in family["storey"]]))
	bare = np.ones(len(at), bool)
	for p in laid:
		if p["role"] == "storey":
			bare &= np.abs(at - p["s"]) > p["wide"] / 2
	out = []
	for i, j in runs(bare):
		if at[j - 1] - at[i] < 2.0:
			continue
		ways = [line.way(float(s), wide) for s in at[i:j]]
		if any(not any(answers(family, n, v) for n in family["storey"]) for v in ways):
			out.append({"wall": line.name, "from_s": round(float(at[i]), 1), "to_s": round(float(at[j - 1]), 1), "long_m": round(float(at[j - 1] - at[i]), 1), "looks_deg": round(bearings.middle(ways)) % 360, "from_deg": round(ways[0]) % 360, "to_deg": round(ways[-1]) % 360})
	return out


def beside(one, two):
	return one["wall"] == two["wall"] and abs(one["s"] - two["s"]) < (one["wide"] + two["wide"]) / 2 + 1.0


def like_size(one, two):
	return abs(math.log(one["scale"] / two["scale"])) < 0.11


def twins(one, two, w):
	"""What it costs that two pieces wear one mesh."""
	if one["mesh"] != two["mesh"]:
		return 0.0
	far = math.dist(one["at"], two["at"])
	near = 8.0 if beside(one, two) and abs(one["row"] - two["row"]) < 2 else 7.0 if far < w["twin_least_m"] else 0.0		# (at hand, the eye knows a face in a mirror as well)
	return near + max(0.0, 1 - far / w["apart_m"]) * 2 * (0.6 if one["mirror"] != two["mirror"] else 1.0)


def stand(line, piece, s, head, row, mirror, w, role="storey", scale=1.0, out=None, yaw=None, roll=0.0):
	"""A piece hung by its head at a place of the wall, its face before the ground's over its whole width."""
	yaw = line.way(s, piece.wide * scale) if yaw is None else yaw
	x = np.array((math.cos(math.radians(yaw)), math.sin(math.radians(yaw))))
	here = line.where(s)
	key = (round(s * 4), round(piece.wide * scale * 4), round(yaw))
	sag = line.sags.get(key)
	if sag is None:
		near = line.at[max(0, int((s - piece.wide * scale / 2) / CELL)):max(0, int((s + piece.wide * scale / 2) / CELL) + 1)]
		sag = line.sags[key] = max(0.0, float(((near - here) @ x).max())) if len(near) else 0.0
	z = head - piece.tall * scale
	back = max(0.0, max(z, line.tell(line.foot, s)) - line.tell(line.foot, s)) * line.lean		# (a face that leans takes its storeys back with it)
	off = (w["out_m"] if out is None else out) + min(sag, w["sag_most_m"]) - piece.face * scale - back
	aside = -piece.tall * scale * math.sin(math.radians(roll))		# (its head stays where it hangs)
	return {"mesh": piece.name, "role": role, "row": row, "s": s, "wide": piece.wide * scale, "at": [float(here[0] + x[0] * off - x[1] * aside), float(here[1] + x[1] * off + x[0] * aside), float(z)], "yaw": yaw, "pitch": 0.0, "roll": roll,
		"scale": scale, "mirror": mirror, "off": off, "wall": line.n}


def along(p, piece):
	"""The columns of a piece's face as it stands: (their s, how far each cell stands before the line, its height), a row a column."""
	n, m = piece.front.shape
	y = ((np.arange(n) + 0.5) * CELL - piece.size[1] / 2) * p["scale"] * (-1 if p["mirror"] else 1)
	return p["s"] + y, p["off"] + piece.front * p["scale"], p["at"][2] + (np.arange(m) + 0.5) * CELL * p["scale"]


def joins(laid, pieces, line):
	"""Every join of a storey and the one under it, a column a metre: [(s, its height, how far the lower one stands before the upper)]."""
	out = []
	rock = [p for p in laid if p["role"] == "storey"]
	for up in rock:
		su, fu, zu = along(up, pieces[up["mesh"]])
		for low in rock:
			if low["row"] != up["row"] + 1 or not beside(low, up):
				continue
			sl, fl, zl = along(low, pieces[low["mesh"]])
			for s in np.arange(max(su.min(), sl.min()), min(su.max(), sl.max()), 1.0):
				a, b = fu[int(np.abs(su - s).argmin())], fl[int(np.abs(sl - s).argmin())]
				if not (b > -1e8).any():
					continue
				head = float(zl[b > -1e8].max())
				one, two = a[(zu > head - 0.5) & (zu < head + 2.5) & (a > -1e8)], b[(zl > head - 2.5) & (b > -1e8)]
				if len(one) and len(two):
					out.append((float(s), head, float(np.median(two) - np.median(one)), up, low))
	return out


def corner_way(piece):
	"""(the way a corner piece's nose points in its own frame, degrees; how far its nose stands from its middle; the length of its arms): it is an L, and its hollow is behind."""
	c = piece.cloud
	at = np.floor(c[:, :2] / CELL).astype(int)
	filled = np.unique(at, axis=0) * CELL + CELL / 2
	mid = filled.mean(0) - (c[:, :2].min(0) + c[:, :2].max(0)) / 2
	sign = np.where(mid > 0, 1.0, -1.0)
	nose = np.array([np.percentile((c[:, k] * sign[k]).reshape(-1), 97) for k in (0, 1)]) - 1.0
	return math.degrees(math.atan2(sign[1], sign[0])), nose * sign, nose + piece.size[:2] / 2


def storeys(line, family, pieces, w, rng, others):
	"""The storeys of a wall, row by row from its head, each row the best of many draws. others: what stands on other walls already.
	A row runs where the wall is not yet covered, and stops at a sharp bend: outward a corner of the family takes it, or the storeys of both sides cross their ends; inward they meet in a joint that gapes."""
	laid, row = [], 0
	names = family["storey"]
	rise = lambda s: line.tell(line.head, s) + w["crest_m"] - line.tell(line.foot, s) + w["bury_m"]
	short = min(pieces[n].tall for n in names)
	k = (max(rise(s) for s in line.s) + 0.3) / short
	k = k if 1 < k <= w["scale_most"] else 1.0
	slack = w["slack_m"] + (w["foot_scale"] - 1) * float(np.median([pieces[n].tall for n in names])) + w["foot_down_m"] if family.get("block") else 4.0 if line.seats else 0.0		# (the slope of a made ground comes up to a foot that hangs by so little: seat)
	sharp = line.bends(w["corner_deg"])
	roll = lambda s: float(np.clip(-math.degrees(math.atan2(line.tell(line.head, min(s + 14, line.long)) - line.tell(line.head, max(s - 14, 0)), min(s + 14, line.long) - max(s - 14, 0))), -4, 4)) if line.dips else 0.0
	ask = [(0.0, line.long)]
	while row < 12 and ask:
		over = [p for p in laid if p["row"] == row - 1]

		def head_at(s, wide, up=0.0):
			on = [p["at"][2] for p in laid if abs(p["s"] - s) < (p["wide"] + wide) / 2]
			return (max(on) + w["lap_up_m"] + up) if on and row else line.tell(line.head, s) + w["crest_m"]
		# the corners of this row, then the stretches between them
		stops = []
		for s, turn in sharp:
			if not any(a - 1 < s < b + 1 for a, b in ask):
				continue
			if turn > 0 and family.get("corner"):
				best = None
				for name in family["corner"]:
					for mirror in looks(family, name):
						c = pieces[name]
						way, nose, arms = corner_way(c)
						way, nose = (-way, nose * (1, -1)) if mirror else (way, nose)
						yaw = line.way(s, 30.0) - way
						if not answers(family, name, yaw):
							continue
						a = math.radians(yaw)
						nose = np.array((nose[0] * math.cos(a) - nose[1] * math.sin(a), nose[0] * math.sin(a) + nose[1] * math.cos(a)))
						b = math.radians(line.way(s, 30.0))
						# (the two legs carried on to where they meet: a round of the line is inside its corner)
						ends = [(line.where(s + e), math.radians(line.way(s + e, 8.0))) for e in (-14.0, 14.0)]
						d = np.array([(-math.sin(q), math.cos(q)) for _, q in ends])
						try:
							t = np.linalg.solve(np.stack((d[0], -d[1]), 1), ends[1][0] - ends[0][0])
							tip = ends[0][0] + d[0] * t[0]
						except np.linalg.LinAlgError:
							tip = line.where(s)
						tip = tip if np.linalg.norm(tip - line.where(s)) < 8 else line.where(s)
						at = tip + np.array((math.cos(b), math.sin(b))) * w["out_m"] - nose
						top = head_at(s, 20.0)
						one = {"mesh": name, "role": "storey", "row": row, "s": s, "wide": 2 * float(arms.min()), "at": [float(at[0]), float(at[1]), top - c.tall], "yaw": yaw, "pitch": 0.0, "roll": 0.0, "scale": 1.0, "mirror": mirror, "off": 0.0, "wall": line.n, "corner": True}
						cost = sum(twins(one, two, w) for two in laid + others)
						if best is None or cost < best[0]:
							best = (cost, one)
				if best and best[0] < 1.0:		# (never over its own twin: there the storeys cross)
					laid.append(best[1])
					stops.append((s - best[1]["wide"] / 2 + 2.0, s + best[1]["wide"] / 2 - 2.0))
					continue
			stops.append((s + (3.5 if turn < 0 else 6.0), s - (3.5 if turn < 0 else 6.0)))		# (each side runs on past the bend, into the other)
		for s, name, mirror in line.asked if row == 0 else []:		# (a form with its cause: there, and nowhere else)
			wide = pieces[name].wide
			laid.append(dict(stand(line, pieces[name], s, head_at(s, wide), row, mirror, w), event=True))
			stops.append((s - wide / 2 + w["lap_m"], s + wide / 2 - w["lap_m"]))
		parts = []
		for a, b in ask:
			for lo, hi in sorted(q for q in stops if a - 1 < (q[0] + q[1]) / 2 < b + 1):
				if lo - a > 3:
					parts.append((a, lo))
				a = hi
			if b - a > 3:
				parts.append((a, b))
		for a, b in answered(line, family, pieces, k, parts):
			best, draw, draws = None, 0, w["tries"]
			while draw < draws:
				draw += 1
				chain, at = [], a
				while at < b - 0.5:
					last = chain[-1][0] if chain else None
					choice = [(n, m) for n in names for m in looks(family, n) if len(names) == 1 or n != last or n in family["cut"]]
					if family["cut"]:		# (of the pieces cut for a bearing, those the wall asks for there: the nearest when none answers yet, and it is slid along)
						off = {n: bearings.past(family["cut"].get(n), line.way(min(at + pieces[n].wide * k / 2, line.long), pieces[n].wide * k)) for n, _ in choice}
						choice = [c for c in choice if off[c[0]] <= min(off.values())]
						choice = [c for c in choice if c[0] != last] or choice		# (a twin beside its twin, where the bearing has one piece)
					left = b - at
					if chain and family["cut"] and left < 0.4 * chain[-1][2] and rng.random() < 0.5:		# (a bearing the wall soon leaves: one piece rather than its twin over it)
						break
					# (a piece too short for the wall asks for a row under it: the tall are drawn first)
					weight = [(1.0 if row or pieces[n].tall * k >= rise(min(at + pieces[n].wide * k / 2, line.long)) else 0.25) * (2.0 if abs(pieces[n].wide * k - left) < 5 else 1.0) for n, _ in choice]
					n, m = rng.choices(choice, weight)[0]
					chain.append((n, m, line.held(min(at + pieces[n].wide * k / 2, line.long), pieces[n].wide * k)))
					no_wider(line, n, chain[-1][2], w)		# (on a sharp nose it covers less than its width)
					at += chain[-1][2] - w["lap_m"]
				if draw == 1:
					draws = int(min(w["tries"], max(20, WORK_MOST / (len(chain) * (len(chain) + len(laid) + len(others))))))
					line.short += draws < w["tries"]
				wide = [c[2] for c in chain]
				gaps = len(chain) - 1
				spare = sum(wide) - (b - a)
				lap = min(w["lap_most_m"], max(w["lap_m"], (spare - 1.0) / gaps)) if gaps else 0.0
				out = (spare - lap * gaps) / 2		# (how far the row stands past each end)
				tried, cost, start = [], 3.0 * max(0.0, out - w["over_m"]) + max(0.0, -out) * 6 + 0.1 * lap, a - out
				for n, m, across in chain:
					s = start + across / 2
					if n in family["cut"]:
						aside = next((d for d in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6) if 0 <= s + d <= line.long and answers(family, n, line.way(s + d, pieces[n].wide * k))), None)
						cost += 60.0 if aside is None else 0.3 * abs(aside)
						s += aside or 0
					tried.append(stand(line, pieces[n], s, head_at(s, across, rng.uniform(0, w["stagger_m"]) if row else 0.0), row, m, w, scale=k, roll=roll(s)))
					start += across - lap
					if row == 0:
						cost += w["foot_cost"] * max(0.0, tried[-1]["at"][2] - min(line.tell(line.foot, s + a * across) for a in (-0.4, 0.0, 0.4)) + w["bury_m"])		# (foot_cost, a metre of wall left under it, against 2 for a twin at hand: raise it where the tall pieces are few)
					if len(tried) > 1 and row:		# (two heads at one level carry the seam on)
						cost += 0.5 * max(0.0, 1.5 - abs(tried[-1]["at"][2] + pieces[n].tall * k - tried[-2]["at"][2] - pieces[tried[-2]["mesh"]].tall * k))
					if best is not None and cost > best[0]:
						break
				for i, one in enumerate(tried):
					if best is not None and cost > best[0]:
						break
					cost += sum(twins(one, two, w) for two in tried[:i] + laid + others)
					cost += sum(0.4 for two in over for e in (-1, 1) for f in (-1, 1) if abs(one["s"] + e * one["wide"] / 2 - two["s"] - f * two["wide"] / 2) < w["joint_m"])
				if best is None or cost < best[0]:
					best = (cost, tried)
			laid += [p for p in best[1] if answers(family, p["mesh"], p["yaw"])]
		# what is not covered yet
		rest = np.full(len(line.s), 1e9)
		for p in laid:
			on = np.abs(line.s - p["s"]) < p["wide"] / 2
			rest[on] = np.minimum(rest[on], p["at"][2] - line.foot[on])
		need = np.where(rest > 1e8, 0, rest) > slack
		edges = np.flatnonzero(np.diff(np.concatenate(([0], need.astype(int), [0]))))
		ask = []
		for a, b in zip(line.s[np.minimum(edges[::2], len(line.s) - 1)], line.s[np.minimum(edges[1::2], len(line.s) - 1)]):
			if ask and a - ask[-1][1] < 10:
				ask[-1] = (ask[-1][0], b)
			elif b - a > 4:
				ask.append((a, b))
		row += 1
	return laid


def proud(up, low, x, y, face, col, mine, pieces):
	"""How far a storey stands before the head of one under it, a column of 1.5 m at a time, metres: none when they do not meet."""
	top, steps = low["at"][2] + pieces[low["mesh"]].tall * low["scale"], []
	if math.dist(low["at"][:2], up["at"][:2]) > 34 or not up["at"][2] - 2 < top < up["at"][2] + 14:
		return steps
	his = as_stood(low, pieces)
	his = his[his[:, 2] > top - 7]
	f, c = his[:, :2] @ x, np.floor(his[:, :2] @ y / 1.5).astype(int)
	for k in np.intersect1d(c, col):
		head = float(his[c == k, 2].max())
		one, two = face[(col == k) & (mine[:, 2] > head - 1) & (mine[:, 2] < head + 5)], f[(c == k) & (his[:, 2] > head - 4)]
		if len(one) and len(two) and abs(one.max() - two.max()) < 16:
			steps.append(float(one.max() - two.max()))
	return steps


def stepped(plan, pieces):
	"""For each storey that stands on another, how far it stands before it, metres; under 0, back from its head."""
	rock, out = [p for p in plan if p["role"] == "storey"], []
	for up in rock:
		x, y, mine, face, col = facing(up, pieces)
		steps = [v for low in rock if low["at"][2] < up["at"][2] for v in proud(up, low, x, y, face, col, mine, pieces)]
		if len(steps) > 4:
			out.append(float(np.percentile(steps, 88)))
	return out


def facing(p, pieces):
	"""(the way a storey looks, the way it runs, its points, how far out each stands, their column of 1.5 m)"""
	a = math.radians(p["yaw"])
	x, y = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
	mine = as_stood(p, pieces)
	return x, y, mine, mine[:, :2] @ x, np.floor(mine[:, :2] @ y / 1.5).astype(int)


def ends_seen(p, near, pieces, ground, step=2.0, deep=12.0):
	"""What is seen of a storey's two ends, m2: [(which: -1 or 1 along its wall, m2, the one beside it or None, how far that one stands back, metres)]. An end is bare, a square metre at a time, where past it stand neither the ground nor another
	rock's front, to 12 m behind its own front."""
	x, y, mine, out, _ = facing(p, pieces)
	run, found, depths = mine[:, :2] @ y, [], np.arange(0.5, deep, 1.0)
	level = lambda q: np.floor(q[:, 2] / step).astype(int)
	for side in (-1, 1):
		edge = np.percentile(run * side, 99.5) * side
		own = np.abs(run - edge) < 3.0
		rows, m2 = {}, 0.0
		for z, v in zip(level(mine[own]), out[own]):
			rows[z] = max(rows.get(z, -1e9), v)
		beside_ = {}
		for q in near:
			if q is p or math.dist(q["at"][:2], p["at"][:2]) > 45:
				continue
			c = as_stood(q, pieces)
			c = c[np.abs(c[:, :2] @ y - edge - side * 1.5) < 2.0]
			for z, v in zip(level(c), c[:, :2] @ x):
				if v > beside_.get(z, (-1e9, None))[0]:
					beside_[z] = (v, q)
		gaps = []
		for z, v in rows.items():
			his, q = beside_.get(z, (-1e9, None))
			lies = ground.z(x[None] * (v - depths)[:, None] + y[None] * (edge + side * 1.5))
			bare = float(((v - depths > his + 0.5) & (lies < z * step + 1.0)).sum())
			m2 += bare * step
			if q is not None and q["role"] == "storey" and bare:
				gaps.append((bare, q))
		gaps.sort(key=lambda g: g[0])
		best = (gaps[len(gaps) // 2][1], gaps[len(gaps) // 2][0] + 1.0) if gaps else (None, 0.0)
		found.append((side, m2, *best))
	return found


def forward(plan, pieces, ground, w):
	"""Before a ground that stays: what bears comes out under what it bears, and a storey whose neighbour shows a bare end stands up to it. Returns [how far each was moved, metres]. (To take the upper one back would put it in the hill.)"""
	rock, went = sorted((p for p in plan if p["role"] == "storey"), key=lambda p: -p["at"][2]), []
	def move(p, x, m, most):
		m, was = min(m, most - p.get("went", 0.0)), list(p["at"])
		if m > 0.3:
			p["at"] = [was[0] + x[0] * m, was[1] + x[1] * m, was[2]]
			if in_ways(p, pieces, ground):		# (it would be sent back, or taken out, and what it bears would hang)
				p["at"] = was
				return
			p["off"], p["went"] = p["off"] + m, p.get("went", 0.0) + m
			went.append(round(m, 1))
	for _ in range(2):
		for up in rock:		# (from the highest: each has moved before it is asked what bears it)
			x, y, mine, face, col = facing(up, pieces)
			for low in rock:
				if low is not up and low["at"][2] < up["at"][2]:
					steps = proud(up, low, x, y, face, col, mine, pieces)
					if len(steps) > 4 and np.percentile(steps, 88) > 0.5:
						move(low, x, float(np.percentile(steps, 88)) + 0.5, w["bears_most_m"])
		for p in rock:
			for side, m2, q, back in ends_seen(p, rock, pieces, ground):
				if m2 > w["end_most_m2"] and q is not None and q["wall"] == p["wall"] and back > 2.0:
					move(q, facing(q, pieces)[0], min(back - 1.0, 4.0), w["front_most_m"])
	for p in rock:
		p.pop("went", None)
	return went


def under_foot(p, pieces, ground, heads, w):
	"""The lowest rock of each square metre of a storey's foot (points), and how far each stands over where it should be, foot_in_m under the ground: over 0, it hangs. heads: a tree of the other storeys' points; where one is close under it, it bears."""
	cloud = pieces[p["mesh"]].cloud
	c = turned(cloud[cloud[:, 2] * p["scale"] < 3.5 + 0.08 * np.abs(cloud[:, 1]) * p["scale"]], p)		# (no more than its foot is turned)
	c = c[c[:, 2] < p["at"][2] + 3.0]
	c = c[np.argsort(c[:, 2])]
	_, first = np.unique(np.floor(c[:, :2]).astype(np.int64) @ (1, 100003), return_index=True)
	c = c[first]
	over = c[:, 2] - ground.z(c) + w["foot_in_m"]
	if heads is not None:
		over[heads.query(c, distance_upper_bound=2.5)[0] < 2.5] = -1.0
	return c, over


def firm(lines, plan, families, pieces, ground, w, rounds=4, wedge=True):
	"""EVERY FOOT IN THE GROUND, NO FACE TWICE AT HAND, before a ground that stays. Each storey is asked again where it stands, its face and its head kept: another mesh or the same mirrored, up to foot_scale larger, up to foot_down_m lower (a rock of level
	beds bears neither: 1 and 0 unsaid); what still hangs gets blocks wedged under it, each with its reason. Returns (how many changed, the blocks)."""
	rock, changed = [p for p in plan if p["role"] == "storey"], set()
	for p in rock:
		x, y = facing(p, pieces)[:2]
		q = pieces[p["mesh"]]
		p["was"] = (float(np.array(p["at"][:2]) @ x) + q.face * p["scale"], float(np.array(p["at"][:2]) @ y) + q.tall * p["scale"] * math.sin(math.radians(p["roll"])), p["at"][2] + q.tall * p["scale"], p["scale"], q.wide)
	def heads_of(p):
		near = [as_stood(q, pieces)[::4] for q in rock if q is not p and q["at"][2] < p["at"][2] - 3 and q["at"][2] + pieces[q["mesh"]].tall * q["scale"] < p["at"][2] + 14 and math.dist(q["at"][:2], p["at"][:2]) < 45]		# (by its head: a neighbour as high as it bears nothing)
		return cKDTree(np.concatenate(near)) if near else None
	def stood(p, name, mirror, heads):
		q, (face, run, head, k, _), a = pieces[name], p["was"], math.radians(p["yaw"])
		x, y = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
		def at(scale, down):
			xy = x * (face - q.face * scale) + y * (run - q.tall * scale * math.sin(math.radians(p["roll"])))
			return dict(p, mesh=name, mirror=mirror, scale=scale, wide=q.wide * scale, at=[float(xy[0]), float(xy[1]), head - q.tall * scale - down], down=down)
		hang = lambda one: max(0.0, float(np.percentile(under_foot(one, pieces, ground, heads, w)[1], 98)))
		one, scale = at(k, 0.0), k
		left = hang(one)
		if left:
			scale = min(k * max(1.0, w["foot_scale"]), k + (left + 0.2) / q.tall)
			one = at(scale, 0.0)
			left = hang(one)
		if left and w["foot_down_m"]:
			one = at(scale, min(left + 0.1, w["foot_down_m"]))
			left = hang(one)
		return left, one
	for k in range(rounds + 1):
		moved, last = 0, k == rounds
		alike = lambda one, p: sum(twins(one, two, w) for two in rock if two is not p)
		for p in sorted(rock, key=lambda p: p["at"][2] if last else -alike(p, p)):		# (last, from the lowest up and the feet alone: one had been chosen short on a head that was then changed under it, and hung by 20 m)
			if p.get("corner") or p.get("event"):
				continue
			family, heads, best = families[lines[p["wall"]].bed], heads_of(p), None
			if last and stood(p, p["mesh"], p["mirror"], heads)[0] < 0.05:
				continue
			for name in family["storey"]:
				if name != p["mesh"] and not -3.0 < (pieces[name].wide - p["was"][4]) * p["was"][3] < 6.0 or not answers(family, name, p["yaw"]):
					continue
				for mirror in looks(family, name):
					left, one = stood(p, name, mirror, heads)
					cost = alike(one, p) + w["foot_cost"] * left + 4.0 * (one["scale"] / p["was"][3] - 1) + 0.25 * one["down"] - (0.1 if (name, mirror) == (p["mesh"], p["mirror"]) else 0.0)
					cost += 0.04 * max(0.0, pieces[name].tall * one["scale"] - (p["was"][2] - lines[p["wall"]].tell(lines[p["wall"]].foot, p["s"])) - 6.0)		# (a tall one all but buried is wasted on a low wall)
					if name in family.get("covered", ()) and (best is None or cost < best[0]):		# (its ends are cut straight for more than 8 m: a neighbour stands before them, or it is not the piece of that place)
						cost += 3.0 * sum(m2 > w["end_most_m2"] for _, m2, _, _ in ends_seen(one, [q for q in rock if q is not p], pieces, ground))
					if best is None or cost < best[0]:
						best = (cost, one)
			if best and ((best[1]["mesh"], best[1]["mirror"]) != (p["mesh"], p["mirror"]) or abs(best[1]["at"][2] - p["at"][2]) > 0.05):
				moved += 1
				changed.add(id(p))
				p.update(best[1])
	wedges = []
	for p in rock:
		family = families[lines[p["wall"]].bed]
		c, over = under_foot(p, pieces, ground, heads_of(p), w)
		x, y, _, _, _ = facing(p, pieces)
		c, over = c[over > 0.05], over[over > 0.05]
		blocks = [n for n in family.get("block", []) if answers(family, n, p["yaw"])]
		if wedge and len(c) > 2 and blocks:
			run = c[:, :2] @ y
			for a in np.arange(run.min(), run.max() + 0.1, 8.0):
				on = (run >= a) & (run < a + 8.0)
				if on.sum() < 2:
					continue
				head, low = float(c[on, 2].max()) + 1.5, float((c[on, 2] - over[on]).min())
				q = pieces[blocks[len(wedges) % len(blocks)]]
				scale = float(np.clip(max((head - low) / q.tall, (np.ptp(run[on]) + 2.0) / q.wide), *w["fill_scale"]))
				face, mid = float(np.percentile(c[on, :2] @ x, 90)) + 0.4, float(run[on].mean())
				xy = x * (face - q.face * scale) + y * mid
				wedges.append({"mesh": q.name, "role": "block", "row": p["row"], "s": p["s"] + mid - float(np.array(p["at"][:2]) @ y), "wide": q.wide * scale, "at": [float(xy[0]), float(xy[1]), head - q.tall * scale], "yaw": p["yaw"], "pitch": 0.0, "roll": 0.0, "scale": scale,
					"mirror": bool(len(wedges) % 2) and True in looks(family, q.name), "off": p["off"] + face - p["was"][0], "wall": p["wall"], "wedge": "under %s, %.1f m over the ground there" % (p["mesh"], float(over[on].max()) - w["foot_in_m"])})
		p.pop("was")
	return len(changed), wedges


def bear(lines, plan, pieces, w, rng, ours=True):
	"""What stands on a storey stands back from its head, by some half a metre here and some metres there: from the lowest to the highest, each storey against those it stands on, whichever wall they are of (a ledge
	that died sets one wall on another). A storey of a brow, here and there, has lost its face, and stands back further. ours: the ground
	is this plan's and gives way behind it; before a ground that is not, the wall comes forward by as much as its storeys went back, or they would be in it, and no face is lost. Returns how far each stood before its bearers and does now, metres: [(before, after)]."""
	rock = sorted((p for p in plan if p["role"] == "storey"), key=lambda p: p["at"][2])
	out, least, most = [], *w["set_back_m"]
	for n, up in enumerate(rock):
		line = lines[up["wall"]]
		a = math.radians(line.way(up["s"], 30.0) if up.get("corner") else up["yaw"])
		x, y = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
		mine = turned(pieces[up["mesh"]].cloud, up)
		face, col = mine[:, :2] @ x, np.floor(mine[:, :2] @ y / 1.5).astype(int)
		steps = [v for low in rock[:n] for v in proud(up, low, x, y, face, col, mine, pieces)]
		stands = float(np.percentile(steps, 88)) if len(steps) > 4 else None
		move = 0.0
		if stands is not None:
			back = min(most, least + rng.expovariate(1 / 1.1))
			move = min(max(0.0, stands + back), 15.0 if ours else 3.0)		# (before a ground that stays, the wall comes forward by as much: past a step or two it leaves a chimney behind it)
			out.append((stands, stands - move))
		if ours and up["row"] == 0 and not up.get("corner") and not up.get("event") and rng.random() < w["bite_share"]:
			move += rng.uniform(*w["bite_m"])
			up["bite"] = True
		if move:
			up["at"] = [up["at"][0] - x[0] * move, up["at"][1] - x[1] * move, up["at"][2]]
			up["off"] -= move
			up["went"] = move
	for line in [] if ours else lines:
		mine = [p for p in rock if p["wall"] == line.n]
		on = max((p.get("went", 0.0) for p in mine), default=0.0)
		for p in mine:
			a = math.radians(p["yaw"])
			p["at"], p["off"] = [p["at"][0] + math.cos(a) * on, p["at"][1] + math.sin(a) * on, p["at"][2]], p["off"] + on
	for p in rock:
		p.pop("went", None)
	return out


def of_map(said, w):
	"""The ways and the falls a map gives, as wall_ground.cut_way says its own: a path a metre a point, half its width, and how high over it no rock hangs (a fall: two levels)."""
	out = []
	for n, x in enumerate(said.get("ways", [])):
		p = np.array([q[:2] for q in x["line"]], float)
		run = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))))
		at = np.linspace(0, run[-1], max(3, int(round(run[-1])) + 1))
		out.append({"bed": x.get("name", str(n)), "bank": "map", "path": np.stack([np.interp(at, run, p[:, k]) for k in (0, 1)], 1), "half_m": x.get("wide_m", 2.0) / 2, "keep": x.get("wide_m", 2.0) / 2 + w["margin_m"], "high_m": 6.0 if x.get("roofed") else 999.0, "more_m": 0.0})
	return out


def of_built(said, home, w):
	"""What men built, from built.json, in these axes: [{"id", "outline", "margin_m", "from_m": what is over it alone is asked, or None}]. A door is a room of air before it."""
	if isinstance(said, str):
		with open(os.path.join(home, said), encoding="utf-8") as f:
			said = json.load(f)
	first = str(said.get("axes", "")).strip("[] ").split(",")[0].strip()
	if first not in ("east", "north"):
		sys.exit('built: it does not say its axes: "axes": "[east, north, up]" or "[north, east, up]"')
	turn = (lambda p: np.array([q[:2] for q in p], float)[:, ::-1]) if first == "east" else (lambda p: np.array([q[:2] for q in p], float))
	out = []
	for one in said["built"]:
		def add(line, margin, from_m=None):
			if line and len(line) > 2:
				out.append({"id": one["id"], "outline": turn(line), "margin_m": margin, "from_m": from_m})
		add(one["footprint"], w["margin_m"], one.get("under_m"))
		if one.get("under_m") is not None:
			for foot in one.get("feet", []):
				add(foot, w["margin_m"])
		for floor in one.get("paving", []) if one.get("under_m") is None else ():
			add(floor["outline"], 0.0)
		for door in one.get("doors", []):
			a, (at,) = math.radians(door["looks_deg"]), turn([door["at"]])		# (a bearing: 0 north, 90 east)
			out_, side, half = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a))), door["width_m"] / 2 + 0.5
			out.append({"id": one["id"] + ", a door", "outline": np.stack((at - side * half, at + side * half, at + side * half + out_ * w["door_m"], at - side * half + out_ * w["door_m"])), "margin_m": 0.0, "from_m": None})
	return out


def in_built(c, ground):
	"""The first of what men built a cloud of rock stands in, or None."""
	for one in getattr(ground, "built", []):
		on = c[scree.within(c[:, :2], one["outline"], one["margin_m"])]
		if len(on) >= 3 and int((on[:, 2] > (ground.z(on[:, :2]) + 0.3 if one["from_m"] is None else one["from_m"])).sum()) >= 3:
			return one["id"]
	return None


def kept_clear(falls):
	"""The bodies of air of the falls: [(the outline, a quarter turn at each corner; from, to, the lip, metres of river bed before it)]."""
	return [(np.array(one["outline"], float), one["from_m"], one["to_m"], one["lip_m"], one["bed_m"]) for f in falls for one in f.get("clear", [])]


def in_air(c, air):
	"""Which points of rock stand in the water's own room: before the lip from the basin up, behind it over the lip alone (the river's bed)."""
	(a, b, _, d), low, high, lip, bed = air
	u, v = b - a, d - a
	o, s = (c[:, :2] - a) @ u / (u @ u), (c[:, :2] - a) @ v / (v @ v)
	on = (o > 0) & (o < 1) & (s > 0) & (s < 1) & (c[:, 2] < high)
	return on & (c[:, 2] > np.where(o < bed / float(np.hypot(*u)), lip + 0.3, low + 0.3))


def in_ways(p, pieces, ground, close=False):
	"""Does a storey reach into a way of the ground? close: what clads the bank a way is cut in may stand as near as the bank: half the way and half a metre."""
	c = turned(pieces[p["mesh"]].cloud[::2], p)
	for x in ground.ways:
		if np.linalg.norm(x["path"] - p["at"][:2], axis=1).min() < 32:
			d, i = cKDTree(x["path"]).query(c[:, :2])
			z = ground.z(x["path"])
			if ((d < (x.get("half_m", 1.5) + 0.5 if close else x.get("keep", 3.6))) & (i > 0) & (i < len(z) - 1) & (c[:, 2] > z[i] + 0.3) & (c[:, 2] < z[i] + x.get("high_m", 6.0))).sum() > 2:
				return True
	return False


def none_in_the_air(lines, results, pieces, ground, w):
	"""A storey whose foot still hangs after all was tried is taken away, the worst of a wall first: what it covered is clad after, by what an eye sees bare. Returns how many."""
	gone = 0
	for line in lines:
		laid = results[line.n][0]
		under = heads_under(line, [p for one in results.values() for p in one[0]], pieces)
		while True:
			rock = [p for p in laid if p["role"] == "storey"]
			h = [hangs(p, rock, pieces, ground, under) for p in rock]
			if not h or max(h) <= w["slack_m"]:
				break
			out = rock[int(np.argmax(h))]
			laid[:] = [p for p in laid if p is not out]
			gone += 1
	return gone


def on_its_foot(lines, results, pieces, ground, w):
	"""Every storey asked again once the wall is clad, the ones that clad it too: its foot in the ground or on another rock, by the two tests of count(). What fails goes, whoever it bears is asked after it. Returns how many went."""
	gone = 0
	for _ in range(5):
		out, everywhere = [], [p for one in results.values() for p in one[0]]
		near = [p for p in everywhere if p["role"] in ("storey", "block")]
		for line in lines:
			rock = [p for p in results[line.n][0] if p["role"] == "storey"]
			under = heads_under(line, everywhere, pieces) if rock else None
			for p in rock:
				bad = hangs(p, rock, pieces, ground, under) > 0
				if not bad:
					heads = [as_stood(q, pieces)[::4] for q in near if q is not p and q["at"][2] < p["at"][2] - 1 and math.dist(q["at"][:2], p["at"][:2]) < 45]
					bad = float(np.percentile(under_foot(p, pieces, ground, cKDTree(np.concatenate(heads)) if heads else None, w)[1], 98)) - w["foot_in_m"] > -0.5 * w["foot_in_m"]
				if bad and not p.get("event"):
					out.append(id(p))
		if not out:
			break
		gone += len(out)
		for line in lines:
			laid = results[line.n][0]
			laid[:] = [p for p in laid if id(p) not in out]
	return gone


def unalike(lines, plan, families, pieces, ground, w):
	"""Two storeys at hand that still wear one mesh, when no other would stand: one takes another size and turns a little, its head and its face held (a rock with no level bed bears it: `other_size`, [1] forbids it); one cut for a bearing turns no further than it bears. Returns how many."""
	rock, changed = [p for p in plan if p["role"] == "storey" and not p.get("event")], 0
	alike = lambda a, b: a is not b and a["mesh"] == b["mesh"] and like_size(a, b) and (beside(a, b) or math.dist(a["at"], b["at"]) < w["twin_least_m"])
	for p in rock:
		if not any(alike(p, q) for q in rock):
			continue
		q_, a, cut = pieces[p["mesh"]], math.radians(p["yaw"]), families[lines[p["wall"]].bed]["cut"].get(p["mesh"])
		for f in w["other_size"]:
			for turn in (9.0, -9.0):
				one = dict(p, scale=p["scale"] * f, wide=p["wide"] * f, yaw=bearings.held(cut, p["yaw"] + turn), at=[p["at"][0] + math.cos(a) * q_.face * p["scale"] * (1 - f), p["at"][1] + math.sin(a) * q_.face * p["scale"] * (1 - f), p["at"][2] + q_.tall * p["scale"] * (1 - f)])
				if f != 1 and not any(alike(one, q) for q in rock if q is not p) and not in_ways(one, pieces, ground, True) and not in_built(turned(q_.cloud[::2], one), ground):
					p.update(one)
					changed += 1
					break
			else:
				continue
			break
	return changed


def looked_at(lines, ground):
	"""The lines as wall_seen.py reads them, and the places the ways pass: the eyes that clothe a wall, those that say what is never seen and those of the check are the same."""
	flat = [np.column_stack((l.at, l.foot, l.head))[::6 if len(l.at) > 12 else max(1, len(l.at) // 2)] for l in lines]
	return flat, np.concatenate([x["path"][:, :2] for x in ground.ways if x.get("bed") != "the river"] or [np.zeros((0, 2))])


def clothe(lines, plan, families, pieces, ground, w, storeys_too=True, only=None):
	"""WHAT AN EYE STILL SEES OF THE TRUE GROUND IS CLAD, before a ground that stays. `seen` asks each wall's drawn line and never the hill: what stands out before the line, goes on over its head, or lies between two walls of one tor was counted as clad.
	Eyes on the ways and before each wall meet the ground itself (wall_seen.py); each bare place gets a piece that looks the way the hill falls there, its face before the most forward of it and its head over the highest: a storey when it is as large as one, else a block. Only a piece that bears that way (bearings.py): where none does, the place stays bare and is said.
	Returns (the pieces, m2 bare before and after a round)."""
	out, told = [], []
	flat, walked = looked_at(lines, ground)
	soft = wall_ground.Ground(gaussian_filter(ground.h, 2.0 / ground.cell), ground.at, ground.cell)
	e = ground.cell
	near = cKDTree(np.concatenate([l.at for l in lines]))
	of = np.concatenate([np.full(len(l.at), l.n) for l in lines])
	points = lambda some: (np.concatenate([turned(pieces[p["mesh"]].cloud, p) for p in some]), np.concatenate([np.full(len(pieces[p["mesh"]].cloud), wall_seen.ROCK + 2 * p["wall"] + (p["role"] != "storey")) for p in some]))
	looks_on = wall_seen.Looks(flat, ground, walked, w["bare_deg"], True)
	looks_on.add(*points(plan))
	print("CLAD: %d eyes" % len(looks_on.eyes), flush=True)
	refused, lone = np.zeros((0, 3)), {}
	for turn in range(w["clothe_rounds"]):
		_, bare, spots, _ = looks_on.told()
		told.append(round(float(bare.sum())))
		if not len(spots):
			break
		p = spots[np.unique(np.floor(spots[:, :3] / 0.5).astype(np.int64) @ (1, 1 << 20, 1 << 40), return_index=True)[1], :3]
		if only is not None and len(p):		# (these walls alone: asked for all, 2,800 small blocks were stuck on walls that had passed)
			p = p[np.isin(of[near.query(p[:, :2])[1]], only)]
		if len(refused) and len(p):
			p = p[cKDTree(refused).query(p)[0] > 2.0]
		if not len(p):
			break
		pairs = cKDTree(p).query_pairs(1.3, output_type="ndarray")
		which = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), shape=(len(p), len(p))), directed=False)[1]
		more = []
		for c in np.argsort(-np.bincount(which)):
			mine = p[which == c]
			if len(mine) * 0.25 < w["clothe_m2"]:
				break
			left = mine
			while len(left) * 0.25 >= w["clothe_m2"] * 0.5:
				top = left[left[:, 2].argmax()]		# (from the head down, a piece's width at a time)
				fall = np.array([soft.z(top[:2] + d) - soft.z(top[:2] - d) for d in ((e, 0), (0, e))])
				close = left[np.linalg.norm(left[:, :2] - top[:2], axis=1) < 9.0]
				g_ = np.stack([soft.z(close[:, :2] + d) - soft.z(close[:, :2] - d) for d in ((e, 0), (0, e))], 1)
				fall = -(g_ / np.maximum(np.linalg.norm(g_, axis=1, keepdims=True), 1e-6)).mean(0)
				if np.linalg.norm(fall) < 0.2:
					fall = -g_[0]
				x = fall / max(np.linalg.norm(fall), 1e-6)
				y = np.array((-x[1], x[0]))
				d = left[:, :2] - top[:2]
				run, ahead = d @ y, d @ x
				on = (np.abs(run) < 13.0) & (left[:, 2] > top[2] - 26.0) & (np.abs(ahead) < 9.0)
				wide, tall = float(np.ptp(run[on])) + 1.5, float(np.ptp(left[on, 2])) + 1.5
				line = lines[int(of[near.query(top[:2])[1]])]
				family = families[line.bed]
				yaw = math.degrees(math.atan2(x[1], x[0]))
				great = storeys_too and tall > 11.0 and wide > 9.0 and any(answers(family, n, yaw) for n in family["storey"])
				if not great:
					on &= (np.abs(run - np.clip(np.median(run[on]), -5, 5)) < 7.0) & (left[:, 2] > top[2] - 15.0)
					on[left[:, 2].argmax()] = True
					wide, tall = float(np.ptp(run[on])) + 1.5, float(np.ptp(left[on, 2])) + 1.5
				names = [n for n in (family["storey"] if great else family.get("block") or family["storey"]) if answers(family, n, yaw)]
				part, best = left[on], None
				if not names:
					lone[round(yaw / 10) * 10 % 360] = lone.get(round(yaw / 10) * 10 % 360, 0.0) + on.sum() * 0.25
					refused, left = np.concatenate((refused, part)), left[~on]
					continue
				mid = float((run[on].min() + run[on].max()) / 2)
				for name in names:
					for mirror in looks(family, name):
						q = pieces[name]
						scale = 1.0 if great else float(np.clip(max(wide / q.wide, tall / q.tall) * 1.1, *w["fill_scale"]))
						at = top[:2] + x * (float(np.percentile(ahead[on], 92)) + 0.4 - q.face * scale) + y * mid
						one = {"mesh": name, "role": "storey" if great else "block", "row": 0, "s": float(line.s[np.linalg.norm(line.at - at, axis=1).argmin()]), "wide": q.wide * scale, "at": [float(at[0]), float(at[1]), float(part[:, 2].max()) + 0.5 - q.tall * scale], "yaw": yaw,
							"pitch": 0.0, "roll": 0.0, "scale": scale, "mirror": mirror, "off": 0.0, "wall": line.n, "clothes": "%.0f m2 bare" % (on.sum() * 0.25)}
						cost = sum(twins(one, two, w) for two in plan + out + more if two["mesh"] == name and math.dist(two["at"][:2], at) < w["apart_m"]) + (0.05 * max(0.0, tall - q.tall * scale) if great else 0.0)
						if best is None or cost < best[0]:
							best = (cost, one)
				one = best[1]
				for less in (1.0, 0.7, 0.45):		# (beside a way, a smaller one)
					q = pieces[one["mesh"]]
					two = dict(one, scale=one["scale"] * less, wide=one["wide"] * less, at=[one["at"][0] + x[0] * q.face * one["scale"] * (1 - less), one["at"][1] + x[1] * q.face * one["scale"] * (1 - less), one["at"][2] + q.tall * one["scale"] * (1 - less)])
					if (less == 1.0 or not great) and not in_ways(two, pieces, ground, True) and not in_built(turned(q.cloud[::2], two), ground):
						more.append(two)
						break
				else:
					refused = np.concatenate((refused, part))
				left = left[~on]
		if not more:
			break
		out += more
		looks_on.add(*points(more))
		print("CLAD, round %d: %d m2 seen bare, %d pieces (%d storeys)" % (turn + 1, told[-1], len(more), sum(q["role"] == "storey" for q in more)), flush=True)
	if lone:
		print("CLAD: left bare, no piece looks to %s: cut one" % ", ".join("%d (%.0f m2)" % (k, lone[k]) for k in sorted(lone, key=lone.get, reverse=True)[:8]), flush=True)
	return out, told


def shut(deep, lines, families, pieces, ground, w):
	"""A hollow behind the rock too wide for stones to choke is shut by the family's blocks, one each 7 m, their heads at its lowest rim: a shelf of broken rock. In a way, none."""
	out = []
	for t in deep:
		line = min(lines, key=lambda l: float(np.hypot(*(l.at - t["at"][:2]).T).min()))
		family = families[line.bed]
		s = line.s[int(np.hypot(*(line.at - t["at"][:2]).T).argmin())]
		yaw = line.way(s, 12.0)
		some = [n for n in family.get("block", []) if answers(family, n, yaw)]
		cells = np.array(t["spots"])
		for key in {tuple(k) for k in np.floor(cells / 7.0).astype(int)} if some else ():
			mine = cells[(np.floor(cells / 7.0).astype(int) == key).all(1)]
			if len(mine) < 24:		# (a metre and a half: the next one covers it)
				continue
			q, mid = pieces[some[len(out) % len(some)]], mine.mean(0)
			scale = float(np.clip((np.ptp(mine, 0).max() + 2.5) / min(q.size[:2]), *w["fill_scale"]))
			one = {"mesh": q.name, "role": "block", "row": 9, "s": float(s), "wide": q.wide * scale, "at": [float(mid[0]), float(mid[1]), t["to_m"] + 1.0 - q.tall * scale], "yaw": yaw, "pitch": 0.0, "roll": 0.0, "scale": scale, "mirror": bool(len(out) % 2) and True in looks(family, q.name), "off": 0.0, "wall": line.n,
				"wedge": "in a hollow of %.0f m2 behind the rock, %.1f m deep" % (t["m2"], t["deep_m"])}
			if not in_ways(one, pieces, ground):
				out.append(one)
	return out


def leave_open(ways, plan, pieces, ground, falls=()):
	"""No rock stands in a way, nor in the water of a fall: a storey that reaches into one is moved back or aside, by the least that clears it and puts it in no other way; a block or a heap is taken out. Returns what is left."""
	def into(x, c, move):		# (how many points of a rock stand in a way, once it is moved)
		if np.linalg.norm(x["path"] - p["at"][:2] - move, axis=1).min() > 32:
			return 0
		if id(x) not in read:
			read[id(x)] = cKDTree(x["path"]), ground.z(x["path"])
		tree, z = read[id(x)]
		d, i = tree.query(c[:, :2] + move)
		return int(((d < x.get("keep", 3.6)) & (i > 0) & (i < len(z) - 1) & (c[:, 2] > z[i] + 0.3) & (c[:, 2] < z[i] + x.get("high_m", 6.0))).sum())
	out, read = [], {}
	for p in plan:
		if p["role"] in ("heap", "block", "stone") and in_built(turned(pieces[p["mesh"]].cloud, p), ground):
			ground.taken = getattr(ground, "taken", 0) + 1
			continue
		keep = True
		for n, x in enumerate(ways):
			c = turned(pieces[p["mesh"]].cloud[::2], p)
			if into(x, c, np.zeros(2)) < 3:
				continue
			if p["role"] != "storey":
				keep = False
				break
			a = math.radians(p["yaw"])
			tries = [(k * f, np.array((math.cos(a + b), math.sin(a + b))) * k) for k in range(1, 15) for b, f in ((math.pi, 1.0), (math.pi / 2, 0.8), (-math.pi / 2, 0.8))]
			for _, move in sorted(tries, key=lambda t: t[0]):
				if all(into(y, c, move) < 3 for y in (x, *ways[:n])):		# (those after it are asked in their turn)
					p["at"] = [p["at"][0] + float(move[0]), p["at"][1] + float(move[1]), p["at"][2]]
					break
			else:
				keep = False
		for air in falls if keep else ():
			c = turned(pieces[p["mesh"]].cloud[::2], p)
			wet = lambda move: int(in_air(c + (*move, 0), air).sum())
			if wet((0, 0)) < 3:
				continue
			if p["role"] == "storey":		# (back into its wall, as far as the lip asks; past 14 m the face there is the fall's own, and is cut for it)
				a = math.radians(p["yaw"])
				back = next((k for k in np.arange(0.5, 14.5, 0.5) if wet((-k * math.cos(a), -k * math.sin(a))) < 3 and all(into(x, c, np.array((-k * math.cos(a), -k * math.sin(a)))) < 3 for x in ways)), None)
				if back is not None:
					p["at"] = [p["at"][0] - float(back * math.cos(a)), p["at"][1] - float(back * math.sin(a)), p["at"][2]]
					continue
			keep = False
			break
		if keep:
			out.append(p)
	return out


def backs(line, plan, pieces, w):
	"""How far behind its line the ground must keep, at each point, to stay behind the rock that stands there."""
	cloud = np.concatenate([turned(pieces[p["mesh"]].cloud, p) for p in plan if p["role"] == "storey" and p["wall"] == line.n] or [np.zeros((0, 3))])
	d, i = cKDTree(line.at).query(cloud[:, :2])
	level = np.floor((cloud[:, 2] - line.foot[i] - 1.0) / 2.0).astype(int)
	ok = (d < 15) & (level >= 0) & (cloud[:, 2] < line.head[i] - 1.0)
	front = np.full((len(line.s), int((line.head - line.foot).max() / 2) + 2), np.nan)
	if ok.any():
		best = np.full(front.shape, -1e9)
		np.maximum.at(best, (i[ok], level[ok]), ((cloud[ok, :2] - line.at[i[ok]]) * wall_ground.voids(line)[i[ok]]).sum(1))
		front[best > -1e8] = -best[best > -1e8]
	deep = np.array([np.percentile(v[~np.isnan(v)], 88) if (~np.isnan(v)).any() else 0.0 for v in front])
	return np.clip(gaussian_filter1d(maximum_filter1d(deep, 7), 2.0) + 0.8, w["behind_m"], 16.0)		# (as far as bear() may take a storey back, and a little more: under that the ground stood before its rock)


def chosen_again(lines, plan, families, pieces, w, rounds=6):
	"""Once every wall stands, each storey is asked again among them all: a wall drawn first knew nothing of those drawn after it, and two walls that meet at a corner wore one mesh 11 m apart. The worst twin first; another mesh, or the same
	mirrored, takes its place where it is as wide by 3 m and no shorter than its place asks. Returns how many changed."""
	rock, changed = [p for p in plan if p["role"] == "storey"], 0
	cost = lambda one, p: sum(twins(one, two, w) for two in rock if two is not p)
	for _ in range(rounds):
		moved = 0
		for p in sorted(rock, key=lambda p: -cost(p, p)):
			line, was = lines[p["wall"]], cost(p, p)
			if was < 0.2 or p.get("corner") or p.get("event"):
				continue
			family, mine, best = families[line.bed], pieces[p["mesh"]], None
			asks = min(mine.tall * p["scale"], p["at"][2] + mine.tall * p["scale"] - line.tell(line.foot, p["s"]) + w["bury_m"])
			for name in family["storey"]:
				q = pieces[name]
				if name != p["mesh"] and (q.tall * p["scale"] < asks or not -3.0 < (q.wide - mine.wide) * p["scale"] < 6.0):
					continue
				for mirror in looks(family, name):
					one = stand(line, q, p["s"], p["at"][2] + mine.tall * p["scale"], p["row"], mirror, w, scale=p["scale"], roll=p["roll"])
					if answers(family, name, one["yaw"]):
						now = cost(one, p)
						if now < was - 0.1 and (best is None or now < best[0]):
							best = (now, one)
			if best:
				p.update(best[1])
				moved += 1
		changed += moved
		if not moved:
			break
	return changed


def seen(line, laid, pieces, w):
	"""What eyes before the wall see of its bare ground: (share of what they see, the mask of the face by s and height, its heights)."""
	clouds = [turned(pieces[p["mesh"]].cloud, p) for p in laid]
	low, high = float(line.foot.min()), float(line.head.max())
	up = np.arange(low + 0.25, high, CELL)
	k = np.arange(len(line.s))
	kk, zz = np.meshgrid(k, up, indexing="ij")
	real = (zz > line.foot[kk] + 0.1) & (zz < line.head[kk] - 0.4)
	x = np.array([(math.cos(a), math.sin(a)) for a in (math.radians(line.way(s, 12.0)) for s in line.s)])
	back = (zz - line.foot[kk]) * line.lean + (line.back[kk] if line.back is not None else 0.0)		# (a ground of our own is taken back behind its rock)
	face = np.stack((line.at[kk, 0] - x[kk, 0] * back, line.at[kk, 1] - x[kk, 1] * back, zz), -1)[real]
	of, looks_ = line.s[kk][real], x[kk][real]
	bare, asked, holes = 0, 0, np.zeros(real.sum(), bool)
	for far in (25.0, 60.0, 200.0):
		reach = max(35.0, min(far, 75.0) * 1.1)		# (a long wall is looked at by lengths: a picture is no wider)
		for s in np.linspace(line.long * 0.1, line.long * 0.9, max(2, int(line.long / 28))):
			mine = np.flatnonzero(np.abs(of - s) < reach)
			near_ = [c for c, p in zip(clouds, laid) if abs(p["s"] - s) < reach + p["wide"]]
			if not len(mine):
				continue
			points = np.concatenate(near_) if near_ else np.zeros((0, 3))
			if far > 100:
				points = points[::2]
			for side in (-35.0, 0.0, 35.0):
				a = math.radians(line.way(s, 12.0) + side)
				eye = np.array((*(line.where(s) + np.array((math.cos(a), math.sin(a))) * far), line.tell(line.foot, s) + EYE))
				step = 0.36 / far

				def polar(p):
					d = p - eye
					flat = np.hypot(d[:, 0], d[:, 1])
					turn = (np.arctan2(d[:, 1], d[:, 0]) - a - math.pi + math.pi) % (2 * math.pi) - math.pi
					return np.stack((turn / step, np.arctan2(d[:, 2], flat) / step), 1).round().astype(int), np.linalg.norm(d, axis=1)
				(fq, fd), (pq, pd) = polar(face[mine]), polar(points)
				o = fq.min(0) - 2
				shape = fq.max(0) - o + 3
				if shape.prod() > 4e7:		# (an eye inside the wall of a bend sees nothing true)
					continue
				depth = np.full(shape, np.inf)
				pq = pq - o
				ok = ((pq >= 0) & (pq < shape)).all(1)
				np.minimum.at(depth, (pq[ok, 0], pq[ok, 1]), pd[ok])
				through = minimum_filter(depth, size=3)[fq[:, 0] - o[0], fq[:, 1] - o[1]] > fd + 0.15
				# (what the wall itself hides from that eye round a bend is not seen)
				front = np.full(shape, np.inf)
				np.minimum.at(front, (fq[:, 0] - o[0], fq[:, 1] - o[1]), fd)
				# (nor what looks away from it: an eye that stands in the rock across a recess saw every face from behind)
				toward = ((eye[:2] - face[mine][:, :2]) * looks_[mine]).sum(1)
				near = (fd < far * 2.2) & (toward > 0.12 * fd) & (fd < minimum_filter(front, size=3)[fq[:, 0] - o[0], fq[:, 1] - o[1]] + 4.0)
				bare += int((through & near).sum())
				asked += int(near.sum())
				holes[mine] |= through & near
	mask = np.zeros(real.shape, bool)
	mask[real] = holes
	return bare / max(asked, 1), mask, up


def largest(mask):
	which, count = label(mask)
	sizes = np.bincount(which.ravel())
	return [(float(sizes[i]) * CELL * CELL, np.argwhere(which == i)) for i in 1 + np.argsort(-sizes[1:])[:60]] if count else []


def fill(line, family, pieces, laid, w, rng):
	"""Blocks where an eye still sees the ground, the largest holes first; a round that mends nothing is taken back."""
	share, mask, up = seen(line, laid, pieces, w)
	for _ in range(w["fill_rounds"] if family.get("block") else 0):
		more = []
		for area, cells in largest(mask):
			if area < w["hole_m2"] or len(more) > 40:
				break
			s, z = line.s[cells[:, 0]], up[cells[:, 1]]
			for a in np.arange(s.min(), s.max() + 0.1, 9.0):		# (a long strip takes several)
				part = (s >= a) & (s < a + 9.0)
				if not part.any():
					continue
				wide, tall = np.ptp(s[part]) + 1.5, np.ptp(z[part]) + 1.5
				near = [p for p in laid + more if abs(p["s"] - s[part].mean()) < 25]
				blocks = [n for n in family["block"] if answers(family, n, line.way(float(s[part].mean()), pieces[n].wide))] if family["cut"] else family["block"]
				if not blocks:
					continue
				name = min(blocks, key=lambda n: (sum(p["mesh"] == n for p in near), rng.random()))
				b = pieces[name]
				scale = float(np.clip(max(wide / b.wide, tall / b.tall), *w["fill_scale"]))
				more.append(stand(line, b, float(s[part].mean()), float(z[part].max()) + 0.6, 0, bool(family.get("mirror", True) and rng.random() < 0.5) and name not in family["cut"], w, "block", scale, out=0.35 - (max(0.0, line.tell(line.back, float(s[part].mean())) - w["behind_m"]) if line.back is not None else 0.0), yaw=bearings.held(family["cut"][name], line.way(float(s[part].mean()), b.wide * scale)) if name in family["cut"] else None))
		if not more:
			break
		now = seen(line, laid + more, pieces, w)
		if now[0] >= share:
			break
		laid, (share, mask, up) = laid + more, now
	return laid, share, mask


def filled(job):
	"""One wall's blocks, in a process of its own: the walls share nothing by then. Kept on the disk as soon as it is done, under a key of all it was made from: a run that is stopped takes it up again."""
	line, family, home, laid, w, kept = job
	began, path = time.time(), os.path.join(kept, "%d.%s" % (line.n, made_from(line, family, home, laid, w)))
	if os.path.exists(path):
		with open(path, "rb") as f:
			return line.n, pickle.load(f), 0.0, path
	pieces = {n: PIECES.get((home, n)) or PIECES.setdefault((home, n), Piece(home, n, *family["parts"].get(n, ()))) for n in {p["mesh"] for p in laid} | set(family.get("block", []))}
	out = fill(line, family, pieces, laid, w, random.Random(w["seed"] * 100 + line.n))
	with open(path + ".part", "wb") as f:
		pickle.dump(out, f)
	os.replace(path + ".part", path)
	return line.n, out, time.time() - began, path


def made_from(line, family, home, laid, w):
	"""What a wall's blocks are made from, in one word: its line, its storeys, the words, the files of its pieces, this script."""
	files = [os.path.abspath(__file__)] + ["%s/%s.glb" % (home, m) for n in sorted({p["mesh"] for p in laid} | set(family.get("block", []))) for m in family["parts"].get(n, ([n],))[0] or [n]]
	said = [[(f, os.path.getsize(f), os.path.getmtime(f)) for f in files], laid, w, {k: v for k, v in family.items() if k != "folder"}, line.back is not None and np.asarray(line.back).tolist()]
	return hashlib.sha1(json.dumps(said, sort_keys=True, default=float).encode() + line.at.tobytes() + line.foot.tobytes() + line.head.tobytes()).hexdigest()[:16]


def no_wider(line, name, covers, w):
	"""A storey that covers no more of its wall than it laps its neighbour is refused: its row would never come to the end of the wall."""
	if covers <= w["lap_m"]:
		sys.exit("%s: %s covers %.1f m of this wall and laps its neighbour by %.1f m (lap_m): a row of it never ends. Write its GLB at its true size in metres, name wider storeys, or give a smaller lap_m in words" % (line.name, name, covers, w["lap_m"]))


def asked(lines, families, pieces, w):
	"""How many storeys each wall asks, before one is drawn. A family whose files are not at their true size is refused here: pieces of 1.4 m on a wall of 100 by 30 m were drawn for ever, 1,500 of them each compared with all."""
	out = {}
	for line in lines:
		names = families[line.bed]["storey"]
		for n in names:
			no_wider(line, n, pieces[n].wide, w)
		wide, tall = (float(np.median([getattr(pieces[n], q) for n in names])) for q in ("wide", "tall"))
		rise = line.head - line.foot
		out[line.n] = math.ceil(line.long / max(wide - w["lap_m"], 0.1)) * max(1, math.ceil(float(np.median(rise)) / tall - 0.2))
		if out[line.n] > STOREYS_MOST or float(rise.max()) > 12 * max(pieces[n].tall for n in names):
			sys.exit("%s: %.0f m long and %.0f m high, it asks some %d storeys of %.1f by %.1f m. The files of this family (%s) are not at their true size in metres, or they are stones and no storeys: "
				"write each GLB at its size (a storey is 8 m high or more), or name the pieces cut for this rock" % (line.name, line.long, rise.max(), out[line.n], wide, tall, ", ".join(names[:3])))
	return out


def shelf(names, pieces, w):
	"""How far the rock of a family stands out before its line, at its foot: the ground is level that far under a high wall, or the wall hangs over its slope."""
	out = [0.0]
	for n in names:
		p = pieces[n]
		low = p.cloud[(p.cloud[:, 2] < p.tall * 0.45) & (p.cloud[:, 0] > 0), 0]
		out.append(float(np.percentile(low, 97)) - p.face + w["out_m"])
	return float(np.median(out[1:])) + 0.5


def heaps(line, family, pieces, laid, ground, w, rng):
	"""What fell: a heap at a joint of the lowest row each heap_every_m, its back to the rock as it truly stands.
	On a slope over 11 degrees, or on a cone, there is no heap (it would float, or be buried): the slope is the heap, and scree.py sows its stones."""
	out = []
	if not family.get("heap"):
		return out
	low = [p for p in laid if p["role"] == "storey" and p["at"][2] < line.tell(line.foot, p["s"]) + 0.5]
	joints = sorted(p["s"] + p["wide"] / 2 for p in low)
	cloud = np.concatenate([turned(pieces[p["mesh"]].cloud, p) for p in laid] or [np.zeros((0, 3))])
	s = rng.uniform(0.3, 0.7) * w["heap_every_m"][0]
	last = before = None
	while s < line.long - 5:
		if any(p.get("event") and abs(p["s"] - s) < p["wide"] / 2 for p in laid):		# (what fell there is the event's own)
			s += 5.0
			continue
		near = [j for j in joints if abs(j - s) < 6 and j < line.long - 5]
		s = near[0] if near else s
		able = [n for n in family["heap"] if answers(family, n, line.way(s, pieces[n].wide))]
		if not able:		# (its plates lie the way the sheets of its wall let them go)
			line.lone.append((s, line.way(s, 20.0) % 360))
			s += rng.uniform(*w["heap_every_m"])
			continue
		names = [n for n in able if n != last] or able
		h = pieces[rng.choice(names)]
		scale = rng.uniform(*w["heap_scale"])
		for _ in range(60):		# (another size than the heap before it, where heap_scale leaves one to draw)
			if not before or abs(scale / before - 1) >= 0.15:
				break
			scale = rng.uniform(*w["heap_scale"])
		before = scale
		yaw = bearings.held(family["cut"].get(h.name), line.way(s, h.wide * scale) + rng.uniform(-8, 8))
		x = np.array((math.cos(math.radians(yaw)), math.sin(math.radians(yaw))))
		here, foot = line.where(s), line.tell(line.foot, s)
		d = cloud - (*here, foot)
		by = d[(np.abs(d[:, 0] * -x[1] + d[:, 1] * x[0]) < h.wide * scale * 0.35) & (d[:, 2] > 0) & (d[:, 2] < h.tall * scale)]
		rock = float(np.percentile(by[:, 0] * x[0] + by[:, 1] * x[1], 80)) if len(by) else 0.0
		off = rock + h.size[0] * scale / 2 - 0.22 * h.size[0] * scale		# (pressed into the wall: no gap behind it)
		last = h.name
		one, two = float(ground.z(here + x * (off - 2))), float(ground.z(here + x * (off + 5)))
		level = abs(one - two) < 7 * 0.2 and foot - 3 < two and one < foot + 5
		if level:
			out.append({"mesh": h.name, "role": "heap", "row": 0, "s": s, "wide": h.wide * scale, "at": [float(here[0] + x[0] * off), float(here[1] + x[1] * off), min(one, two) - 0.06 * h.tall * scale - 0.1], "yaw": yaw,
				"pitch": 0.0, "roll": 0.0, "scale": scale, "mirror": bool(family.get("mirror", True) and rng.random() < 0.5) and h.name not in family["cut"], "wall": line.n})
		s += rng.uniform(*w["heap_every_m"])
	return out


def falls(plan, pieces, ground, most=1.0):
	"""What fell from an event is one mesh, cut for level ground: on a slope it stood in the air, flat, 7 m over it. Where its underside is over the ground by more than most, metres, it is not laid ("loose"), and its place is returned:
	its stones are sown there one by one, each on the ground it lies on (wall_ground.fallen, scree.py)."""
	out = []
	for p in plan:
		for name, _, cloud in pieces[p["mesh"]].fell if p["mesh"] in pieces else []:
			c = turned(cloud, p)
			_, cell = np.unique(np.floor(c[:, :2]).astype(np.int64) @ (1, 100003), return_inverse=True)
			under = np.full(cell.max() + 1, np.inf)
			np.minimum.at(under, cell, c[:, 2] - ground.z(c))
			if float(np.percentile(under, 80)) <= most:
				continue
			p["loose"] = True
			x = np.array((math.cos(math.radians(p["yaw"])), math.sin(math.radians(p["yaw"]))))
			o, v = c[:, :2] @ x, c[:, :2] @ (-x[1], x[0])
			out.append({"mesh": name, "x": x, "back": float(o.min()), "deep": float(np.ptp(o)), "mid": float(v.min() + v.max()) / 2, "wide": float(np.ptp(v)), "low": float(c[:, 2].min()), "tall": float(np.ptp(c[:, 2])), "over_m": round(float(np.percentile(under, 80)), 1)})
	return out


def under_rock(lines, plan, pieces):
	"""For each wall, by its number, points of the undersides of its storeys."""
	out = {}
	for p in plan:
		if p["role"] == "storey":
			c = turned(pieces[p["mesh"]].cloud, p)
			out.setdefault(p["wall"], []).append(c[c[:, 2] < p["at"][2] + 1.5])
	return {line.n: np.concatenate(out[line.n]) for line in lines if line.n in out}


def heads_under(line, everywhere, pieces):
	under = [turned(pieces[p["mesh"]].cloud[::6], p) for p in everywhere if p["wall"] != line.n and p["role"] == "storey"]
	return cKDTree(np.concatenate(under)) if under else None


def hangs(p, rock, pieces, ground, under):
	"""How far the foot of a storey of the lowest row stands over the ground, metres: 0 when it stands."""
	if any(q["row"] > p["row"] and abs(q["s"] - p["s"]) < (q["wide"] + p["wide"]) / 4 for q in rock):
		return 0.0
	c = turned(pieces[p["mesh"]].cloud[::3], p)
	c = c[c[:, 2] < p["at"][2] + 1.5]
	over = c[:, 2] - ground.z(c)
	if under is not None:		# (on the head of the wall under it, where the slope between them died out)
		over[under.query(c, distance_upper_bound=3.0)[0] < 3.0] = 0.0
	return float(np.percentile(over, 90)) if len(over) and float((over > 0.05).mean()) > 0.1 else 0.0


def settle(line, family, laid, pieces, ground, everywhere, w, back=8):
	"""back: how many metres it may step; 1 before a ground that is read and stays where it is: there it would go into the hill, and is given a storey under it at once. A storey whose foot hangs steps back, a metre at a time, until it stands; where it never does within 7 m it stays, and a storey is set under it."""
	under, rock = heads_under(line, everywhere, pieces), [p for p in laid if p["role"] == "storey"]
	slack = 0.3 + 0.7 * w["behind_m"] if back > 1 else w["slack_m"]		# (the ground is asked as far back as it will be taken: before that a foot seemed to stand that hung once it was)
	rock.sort(key=lambda p: -p["row"])
	for p in rock:		# (the list grows: what is set under another is asked the same)
		was, a = list(p["at"]), math.radians(p["yaw"])
		for k in range(back):
			p["at"] = [was[0] - k * math.cos(a), was[1] - k * math.sin(a), was[2]]
			h = hangs(p, rock, pieces, ground, under)
			if h < slack:
				break
		else:
			p["at"] = was
			if p["row"] > 4:
				continue
			best = None
			for name in family["storey"]:
				for mirror in looks(family, name):
					for aside in (-4.0, 0.0, 4.0):
						one = stand(line, pieces[name], min(max(p["s"] + aside, 0.0), line.long), was[2] + w["lap_up_m"] + w["stagger_m"] / 2, p["row"] + 1, mirror, w, scale=p["scale"])
						if not answers(family, name, one["yaw"]):
							continue
						b = math.radians(one["yaw"])
						face = lambda q: q["at"][0] * math.cos(b) + q["at"][1] * math.sin(b) + pieces[q["mesh"]].face * q["scale"]
						c, leans = pieces[name].cloud, 0.0
						if back == 1:		# (by its head, not by its face: one that leans back under a brow bore the storey over it 11 m before its own head, and the whole wall was drawn forward to answer it, a chimney behind)
							leans = max(0.0, pieces[name].face - float(np.percentile(c[c[:, 2] > pieces[name].tall - 4.0, 0], 80))) * one["scale"]
						push = face(p) - 0.5 - face(one) + leans + (back == 1)
						one["at"] = [one["at"][0] + push * math.cos(b), one["at"][1] + push * math.sin(b), one["at"][2]]
						cost = sum(twins(one, two, w) for two in laid + [q for q in everywhere if q["wall"] != line.n and q["role"] == "storey"]) + 0.1 * abs(aside) + 0.1 * leans
						if best is None or cost < best[0]:
							best = (cost, one)
			if best is None:
				continue
			laid.append(best[1])
			rock.append(best[1])


def seat(lines, plan, pieces, ground, w):
	"""The slope comes up to the feet that hang over it, as rubble does against a wall: no more than 14 m, and never into a way."""
	was = ground.h.copy()
	for line in lines:
		under, rock = heads_under(line, plan, pieces), [p for p in plan if p["wall"] == line.n and p["role"] == "storey"]
		for p in rock + [p for p in plan if p["wall"] == line.n and p["role"] == "block"]:
			if p["role"] == "storey" and hangs(p, rock, pieces, ground, under) < 0.2:
				continue
			c = turned(pieces[p["mesh"]].cloud, p)
			c = c[c[:, 2] < p["at"][2] + 1.5]
			over, all_ = c[:, 2] - ground.z(c, was), len(c)
			c = c[(over > 0) & (over < (14 if p["role"] == "storey" else 6))]		# (a block near the ground too; one high in the wall fills a hole there, and rests on its neighbours)
			if len(c) < (1 if p["role"] == "storey" else 0.3 * all_):
				continue
			cut, q = ground.window(c, 20.0)
			d, i = cKDTree(c[:, :2]).query(q)
			up = c[i, 2] + 0.6 - 0.72 * d
			ground.h[cut] = np.where((up > ground.h[cut]) & (was[cut] > c[i, 2] - 14.0) & (ground.fall[cut] < 0) & (ground.paint[cut][..., 3] > 0.55), up, ground.h[cut])


def count(line, laid, pieces, share, mask, ground, everywhere, w):
	rock = [p for p in laid if p["role"] == "storey"]
	pairs = [(math.dist(a["at"], b["at"]), a["mirror"] != b["mirror"], beside(a, b) and abs(a["row"] - b["row"]) < 2) for a in rock for b in everywhere if b is not a and b["role"] == "storey" and a["mesh"] == b["mesh"] and like_size(a, b)]
	last = max((p["row"] for p in rock), default=0)
	under = heads_under(line, everywhere, pieces)
	hanging = [[p["mesh"], round(p["s"], 1), round(h, 2)] for p, h in ((p, hangs(p, rock, pieces, ground, under)) for p in rock) if h]
	holes = largest(mask)
	by = lambda role: sum(p["role"] == role for p in laid)
	out = {"storeys": len(rock), "rows": last + 1, "corners": sum(bool(p.get("corner")) for p in rock), "blocks": by("block"), "heaps": by("heap"), "bare_percent": round(100 * share, 2), "holes_over_1_m2": int(sum(h[0] > 1 for h in holes)),
		"hole_m2": round(holes[0][0], 1) if holes else 0.0, "hole_at": [round(float(line.s[holes[0][1][:, 0]].mean()), 1), round(float(line.foot.min() + CELL * holes[0][1][:, 1].mean()), 1)] if holes else [], "twins": int(sum(p[2] for p in pairs)) // 2, "nearest_twin_m": round(min((p[0] for p in pairs if not p[1]), default=-1), 1),
		"nearest_mirrored_m": round(min((p[0] for p in pairs if p[1]), default=-1), 1), "hanging": hanging}
	near = [p for p in everywhere if p["role"] in ("storey", "block")]
	out["ends_m2"] = sorted((round(m2) for p in rock for _, m2, _, _ in ends_seen(p, near, pieces, ground) if m2 > w["end_most_m2"]), reverse=True)
	out["feet_out"] = []
	for p in rock:
		heads = [turned(pieces[q["mesh"]].cloud[::4], q) for q in near if q is not p and q["at"][2] < p["at"][2] - 1 and math.dist(q["at"][:2], p["at"][:2]) < 45]
		out_ = float(np.percentile(under_foot(p, pieces, ground, cKDTree(np.concatenate(heads)) if heads else None, w)[1], 98)) - w["foot_in_m"]
		if out_ > -0.5 * w["foot_in_m"]:
			out["feet_out"].append([p["mesh"], round(p["s"], 1), round(out_, 2)])
	if last:
		steps = sorted((j[0], j[1], j[2]) for j in joins(rock, pieces, line))
		level = best = 0
		for a, b in zip(steps[:-1], steps[1:]):		# (the longest run of the seam that is a step of half a metre and stays at one height)
			level = level + b[0] - a[0] if abs(a[1] - b[1]) < 0.4 and min(abs(a[2]), abs(b[2])) > 0.5 and b[0] - a[0] < 2 else 0
			best = max(best, level)
		out["join"] = {"long_m": len(steps), "flush_percent": round(100 * float(np.mean([abs(j[2]) < 0.5 for j in steps] or [1]))), "hidden_percent": round(100 * float(np.mean([j[2] < -0.5 for j in steps] or [0]))),
			"ledge_percent": round(100 * float(np.mean([j[2] > 0.5 for j in steps] or [0]))), "level_run_m": round(best, 1)}
	return out


def eyes(line, laid, pieces, ground, before="", room=1e9):
	"""Where to judge it from: 3, 15, 60 and 200 m of the rock as it stands, a person's height, aimed at a joint, not at the best piece. room: how far the ground before a high wall runs before the next one: nobody stands past it."""
	rock = [p for p in laid if p["role"] in ("storey", "block")]
	cloud = np.concatenate([turned(pieces[p["mesh"]].cloud, p) for p in rock] or [np.zeros((0, 3))])
	fallen = [p for p in laid if p["role"] == "heap"]
	low = sorted((p for p in rock if p["role"] == "storey"), key=lambda p: abs(p["s"] - line.long * 0.5))
	joints = [p["s"] + a * p["wide"] / 2 for p in low for a in (0.9, 0.3, -0.3)]
	clear = [s for s in joints if 6 < s < line.long - 6 and all(abs(s - h["s"]) > h["wide"] / 2 + 2 for h in fallen)] or [line.long / 2]
	out = []

	def eye(name, s, far, aside, up, fov):
		if far > room:
			return
		x = np.array((math.cos(math.radians(line.way(s, 12.0))), math.sin(math.radians(line.way(s, 12.0)))))
		here, foot = line.where(s), line.tell(line.foot, s)
		d = cloud - (*here, foot)
		by = d[(np.abs(d[:, 0] * -x[1] + d[:, 1] * x[0]) < 1.5) & (np.abs(d[:, 2] - EYE) < 2.0)]
		rock_ = float((by[:, 0] * x[0] + by[:, 1] * x[1]).max()) if len(by) else 0.0
		at = here + x * (rock_ + far) + np.array((-x[1], x[0])) * aside
		to = here + x * rock_
		out.append({"name": before + name, "at": [float(at[0]), float(at[1]), float(ground.z(at)) + EYE], "to": [float(to[0]), float(to[1]), foot + up], "fov": fov})
	tall = float((line.head - line.foot).mean())
	eye("d3", clear[0], 3.0, 1.0, 2.2, 70)
	eye("d15", clear[0], 15.0, 4.0, 7.0, 70)
	eye("d60", line.long * 0.5, 60.0, 12.0, tall * 0.42, 60)
	eye("d200", line.long * 0.5, 200.0, -45.0, tall * 0.4, 40)
	eye("along", line.long * 0.2, 12.0, -10.0, tall * 0.3, 80)
	if out and out[-1]["name"].endswith("along"):
		out[-1]["to"] = [*(float(v) for v in line.where(line.long * 0.75)), line.tell(line.foot, line.long * 0.75) + tall * 0.35]
	if fallen:
		h = min(fallen, key=lambda p: abs(p["s"] - line.long * 0.5))
		eye("heap", h["s"], 9.0 + h["wide"] * 0.4, 3.0, 1.4, 65)
	return out


def gorge_eyes(ground, lines, laid, pieces, names):
	"""The eyes of two banks: from the floor by the outer bank of the bend at 3, 15 and 60 m, from 200 m along the river, from a brow across, from a slope between two walls, and from high over it."""
	river = ground.river
	yaw = np.unwrap(np.arctan2(*np.gradient(river, axis=0).T[::-1]))
	turn = np.abs(np.gradient(np.convolve(np.pad(yaw, 20, "edge"), np.ones(41) / 41, "valid")))
	k = int(np.average(np.arange(len(river)), weights=turn ** 3)) if turn.max() > 1e-6 else len(river) // 2		# (a straight river has no bend to look at: its middle)
	base = [l for l in lines if l.bed == names[-1]]
	t = river[min(k + 5, len(river) - 1)] - river[max(k - 5, 0)]
	outer = np.array((t[1], -t[0])) / np.linalg.norm(t) * (1.0 if yaw[-1] > yaw[0] else -1.0)
	wall = min(base, key=lambda l: float(np.linalg.norm(l.at - (river[k] + outer * 30), axis=1).min()))
	mine = [p for p in laid if p["wall"] == wall.n]
	s = float(wall.s[np.linalg.norm(wall.at - (river[k] + outer * 30), axis=1).argmin()])
	out = [e for e in eyes(wall, mine, pieces, ground) if e["name"] in ("d3", "d15")]
	x = np.array((math.cos(math.radians(wall.way(s, 12))), math.sin(math.radians(wall.way(s, 12)))))
	tall = float(max(l.head.max() for l in lines))
	foot = wall.where(s)

	rock = cKDTree(np.concatenate([turned(pieces[p["mesh"]].cloud[::5], p) for p in laid if p["role"] != "stone"]))

	def eye(name, at, to, fov, up=EYE):
		out.append({"name": name, "at": [float(at[0]), float(at[1]), float(ground.z(at)) + up], "to": [float(v) for v in to], "fov": fov})
	bank = lambda i, off: river[int(np.clip(i, 0, len(river) - 1))] + off
	ahead = k > len(river) / 2		# (the longer leg is the one looked along)
	leg = -1 if ahead else 1
	eye("d60", bank(k + leg * 48, x * 6), (*foot, tall * 0.33), 75)
	eye("d200", bank(k + leg * 175, x * 5), (*foot, tall * 0.42), 50)
	eye("away", bank(k - leg * 10, x * 8), (*bank(k + leg * 130, 0 * x), tall * 0.35), 80)
	rims = [l for l in lines if l.bed == names[0]]
	inner = min(rims, key=lambda l: float(np.linalg.norm(l.at - (river[k] - outer * 60), axis=1).min()))
	i = int(np.linalg.norm(inner.at - (river[k] - outer * 60), axis=1).argmin())
	v = np.array((math.cos(math.radians(inner.way(inner.s[i], 12))), math.sin(math.radians(inner.way(inner.s[i], 12)))))
	eye("across", inner.at[i] - v * 6.0, (*(foot - x * 25), tall * 0.45), 85, 2.2)
	# (on a slope between two walls, where one sees farthest along it)
	best = None
	for l in rims:
		out_ = lambda s, far: l.where(s) + np.array((math.cos(math.radians(l.way(s, 30.0))), math.sin(math.radians(l.way(s, 30.0))))) * far
		for s in np.arange(20.0, l.long - 90, 6.0):
			for to in (s + 70, s - 70):
				if 5 < to < l.long - 5:
					one, two = out_(s, 13.0), l.where(to)
					way = np.linspace(0, 0.8, 9)[:, None] * (two - one) + one
					clear = float(rock.query(np.concatenate((way, ground.z(way)[:, None] + 2.5), 1))[0].min()) + min(0.0, float(ground.z(one)) - l.tell(l.foot, s) + 10)
					if best is None or clear > best[0]:
						best = (clear, one, two, l.tell(l.foot, to) + 8)
	if best:
		eye("ledge", best[1], (*best[2], best[3]), 85)
	eye("over", river[k] - outer * 95 + (river[max(0, k + leg * 60) if k + leg * 60 < len(river) else -1] - river[k]) * 0.6, (*(river[k] + outer * 25), tall * 0.35), 75, 45.0)
	return out, math.degrees(math.atan2(x[1], x[0]))


def main():
	if len(sys.argv) != 3:
		sys.exit(__doc__)
	began = time.time()
	home = os.path.dirname(os.path.abspath(sys.argv[1]))
	with open(sys.argv[1], encoding="utf-8") as f:
		said = json.load(f)
	words = dict(WORDS, **wall_ground.GROUND, **scree.SCREE)
	unknown = (set(said) - {"doc", "name", "line", "looks_deg", "river", "top_m", "floor_m", "dip", "family", "beds", "walls", "ground", "table", "wear", "sun", "eyes", "forms", "ways", "falls", "built", "body", "words"}) | (set(said.get("words", {})) - set(words))
	if unknown:
		sys.exit("wall.json: unknown words %s" % sorted(unknown))
	w = dict(words, **said.get("words", {}))
	body = dict(BODY, **{k: v for k, v in said.get("body", {}).items() if v is not None})
	falls_ = said.get("falls", [])
	if isinstance(falls_, str):
		with open(os.path.join(home, falls_), encoding="utf-8") as f:
			falls_ = [q for q in json.load(f)["places"] if q["form"] == "fall"]
	air = kept_clear(falls_)
	rng = random.Random(w["seed"])
	beds = said.get("beds") or [{"kind": "wall", "rise_m": None}]
	if any(b.get("rise_m") is None for b in beds[:-1]):
		sys.exit("beds: only the last may leave its rise_m to the river")
	hard = [dict(b, name=b.get("name", str(k))) for k, b in enumerate(beds) if b["kind"] == "wall"]
	known, families, folders = {}, {}, {}
	for name, family in [(b["name"], b.get("family", said.get("family"))) for b in hard] + [(x["bed"], x.get("family", said.get("family"))) for x in said.get("walls", [])]:
		family = families[name] = told(family)
		folder = os.path.normpath(os.path.join(home, family["folder"]))
		for role in ROLES:
			for one in family.get(role, []):
				folders[one] = folder
				known[one] = known.get(one) or Piece(folder, one, *family["parts"].get(one, ()))
		for one in family.get("heap", []):
			if known[one].backed < 0:
				print("%s: its high side is its front: a heap has its back to the wall" % one)
	wide = max(float(np.median([known[n].wide for n in f_["storey"]])) for f_ in families.values())
	for word, share in (("nose_m", 0.6), ("recess_m", 0.9)):		# (no brow turns tighter than its widest family can follow: on a nose of 14 m rocks of 35 m stood as a fan of cards)
		if word not in said.get("words", {}):
			w[word] = max(w[word], round(share * wide, 1))
	times = {"pieces_s": time.time() - began}
	# the ground, and the lines of its walls
	table, stack = said.get("table"), (len(beds) > 1 or "river" in said) and "walls" not in said		# (stack: the walls are read back from the ground that was shaped; a river has two, even in one bed)
	if "walls" in said:
		ground = wall_ground.load(os.path.join(home, said["ground"]), table)
		walls = said["walls"]
	else:
		out = max((shelf(families[b["name"]]["storey"], known, w) for b in hard[:-1]), default=0.0)
		ground = wall_ground.make(said, w, w["face_deg"], out, w["seed"])
		if stack:
			top = float(said["top_m"]) if "top_m" in said else float(np.mean([p["head"] for p in said["line"]]))
			table, down = {"beds": [], "dip": said.get("dip"), "least_m": w["least_m"]}, 0.0
			river = float(said["floor_m"]) if "floor_m" in said else (0.0 if "river" in said else float(np.mean([p["foot"] for p in said["line"]])))
			for b in beds:
				rise = b["rise_m"] if b.get("rise_m") is not None else top - down - river
				if b["kind"] == "wall":
					table["beds"].append({"name": b.get("name", str(beds.index(b))), "top_m": top - down, "foot_m": top - down - rise})
				down += rise
			walls = wall_ground.read(ground, table)
		else:
			walls = [{"name": said["name"], "bed": hard[0]["name"], "face_deg": w["face_deg"], "line": said["line"]}]
	times["ground_s"] = time.time() - began - sum(times.values())
	lines, plan = [], []
	dip = wall_ground.dip_of(table or {})
	tops = {b["name"]: b["top_m"] for b in (table or {}).get("beds", [])}
	for n, x in enumerate(walls):
		line = Line(x["line"], None if "walls" in said or stack else said["looks_deg"], x["face_deg"], x["bed"], x["name"])
		line.back, line.lone, line.asked, line.short = None, [], [], 0
		line.n, line.dips, line.seats = n, bool((table or {}).get("dip")), stack
		lines.append(line)
	for one in said.get("forms", []):
		able = [(float(np.hypot(*(l.at - one["at"][:2]).T).min()), l.n) for l in lines if one["name"] in families[l.bed].get("event", [])]
		if not able or min(able)[0] > 25:
			sys.exit("forms: no wall within 25 m of %s has the event %s" % (one["at"], one["name"]))
		line = lines[min(able)[1]]
		s, half = float(line.s[np.hypot(*(line.at - one["at"][:2]).T).argmin()]), known[one["name"]].wide / 2
		if half * 2 > line.long:
			sys.exit("forms: %s is %.0f m wide, its wall %.0f m long" % (one["name"], half * 2, line.long))
		line.asked.append((min(max(s, half), line.long - half), one["name"], bool(one.get("mirror"))))
	for i, one in enumerate(said.get("forms", [])):
		for two in said["forms"][:i]:
			if one["name"] == two["name"] and math.dist(one["at"][:2], two["at"][:2]) < w["once_m"]:
				sys.exit("forms: %s stands twice within %d m: seen again, it is known again" % (one["name"], w["once_m"]))
	results, many = {}, asked(lines, families, known, w)
	long_ = sum(l.long for l in lines)
	print("%d walls, %.0f m, some %d storeys: about %.0f s, %.2f s a metre (measured with pieces of 700,000 triangles)" % (len(lines), long_, sum(many.values()), 30 + long_ * SECONDS_A_METRE, SECONDS_A_METRE), flush=True)
	for line in sorted(lines, key=lambda l: -l.long):		# (the longest first: the short ones have the most to choose from)
		family, since = families[line.bed], time.time()
		laid = storeys(line, family, known, w, random.Random(w["seed"] * 1000 + line.n), [p for p in plan if p["role"] == "storey"])		# (each its own draws: a wall is the same whatever was drawn before it)
		results[line.n] = laid
		plan += laid
		print("STOREYS %s: %.0f m, %d in %d rows, %.1f s%s" % (line.name, line.long, len(laid), 1 + max((p["row"] for p in laid), default=-1), time.time() - since, ", fewer draws than asked: too many pieces to compare" if line.short else ""), flush=True)
	print("CHOSEN AGAIN: %d storeys, for a twin too near" % chosen_again(lines, plan, families, known, w), flush=True)
	if stack:
		back = wall_ground.behind(ground, w)
		for line in lines:
			settle(line, families[line.bed], results[line.n], known, back, plan, w)
			plan = [p for one in results.values() for p in one]
	elif "walls" in said:
		firm(lines, plan, families, known, ground, w, wedge=False)		# (first, so that no storey is set under one that a taller mesh would have stood)
		for line in lines:
			settle(line, families[line.bed], results[line.n], known, ground, plan, w, 1)
			plan = [p for one in results.values() for p in one]
	ours = stack
	steps = bear(lines, plan, known, w, rng, ours)
	ground.ways = ways = list(getattr(ground, "ways", [])) + of_map(said, w)
	ground.built = of_built(said["built"], home, w) if said.get("built") else []
	after = None
	if not ours and "walls" in said:
		went = forward(plan, known, ground, w)
		many, wedges = firm(lines, plan, families, known, ground, w)
		after = stepped(plan, known)
		plan += wedges
		for p in wedges:
			results[p["wall"]].append(p)
		print("FEET: %d storeys brought forward (%.1f m at most), %d asked again (another mesh, larger or lower), %d blocks wedged under what still hung" % (len(went), max(went, default=0.0), many, len(wedges)), flush=True)
	for x in ways:
		x["stone_m"] = max(body["step_m"] - 0.08, 0.05)
	if ways or air or ground.built:
		plan = leave_open(ways, plan, known, ground, air)
		results = {line.n: [p for p in plan if p["wall"] == line.n] for line in lines}
	if ours:
		for line in lines:
			line.back = backs(line, plan, known, w)
	times["storeys_s"] = time.time() - began - sum(times.values())
	kept = "%s/%s.walls" % (sys.argv[2], said["name"])		# (one file a wall, there while the plan is not written)
	os.makedirs(kept, exist_ok=True)
	jobs = [(line, families[line.bed], os.path.normpath(os.path.join(home, families[line.bed]["folder"])), results[line.n], w, kept) for line in lines]
	done, own = [None] * len(jobs), []
	def told_(one):
		n, got, took, path = one
		done[n] = got
		own.append(path)
		print("BLOCKS %s: %d, bare %.2f %%, %s" % (lines[n].name, sum(p["role"] == "block" for p in got[0]), 100 * got[1], "%.1f s" % took if took else "kept from the run before"), flush=True)
	if len(jobs) == 1:
		told_(filled(jobs[0]))
	else:
		with ProcessPoolExecutor(min(len(jobs), 8, os.cpu_count() or 1)) as pool:
			for one in as_completed([pool.submit(filled, job) for job in sorted(jobs, key=lambda j: -j[0].long)]):
				told_(one.result())
	stands = lambda some: [(p["mesh"], *p["at"], p["yaw"], p["roll"], p["scale"], p["mirror"]) for p in some if p["role"] in ("storey", "block")]
	covered = [stands(one[0]) for one in done]		# (what the shares of bare wall were read from)
	results = {line.n: (leave_open(ways, one[0], known, ground, air) if ways or air or ground.built else one[0], *one[1:]) for line, one in zip(lines, done)}
	clad = []
	if not ours and "walls" in said and w["clothe_rounds"]:
		gone = none_in_the_air(lines, results, known, ground, w)
		if gone:
			print("IN THE AIR: %d storeys taken away" % gone, flush=True)
		for again in range(4):		# (what hangs once all is clad goes too, and its place is clad again, by blocks: they stand where a storey does not)
			more, some = clothe(lines, [p for one in results.values() for p in one[0]], families, known, ground, w if again == 0 else dict(w, clothe_rounds=5), again == 0)
			clad += some
			for p in more:
				results[p["wall"]][0].append(p)
			gone = on_its_foot(lines, results, known, ground, w)
			print("ON ITS FOOT, turn %d: %d storeys hung once the wall was clad, and went" % (again + 1, gone), flush=True)
			if not gone:
				break
		print("UNALIKE: %d storeys of another size beside their twin" % unalike(lines, [p for one in results.values() for p in one[0]], families, known, ground, w), flush=True)
	plan = [p for one in results.values() for p in one[0]]
	times["blocks_s"] = time.time() - began - sum(times.values())
	made = wall_ground.dress(ground, lines, plan, known, turned, w, rng, lambda g: seat(lines, plan, known, g, w)) if len(beds) > 1 or "river" in said else {}
	if made:
		ours = [line for line in lines if getattr(line, "back", None) is not None]
		made["banks_m2"], made["pits_m2"] = wall_ground.no_bank(ground, ours, under_rock(ours, plan, known)), wall_ground.no_pit(ground, ours)
	loose_ = falls(plan, known, ground)
	if loose_:
		if not hasattr(ground, "fall"):		# (a ground that was read has neither)
			ground.fall = np.full(ground.h.shape, -1.0)
		if not hasattr(ground, "rock"):
			ground.rock = wall_ground.rock_top(ground, plan, known, turned)
		made["falls"] = wall_ground.fallen(ground, loose_, np.concatenate([turned(known[p["mesh"]].cloud, p) for p in plan if p["role"] in ("storey", "block")]), bool(made))
	names = [b["name"] for b in (table or {}).get("beds", [])]
	eyes_, looks = [], said.get("looks_deg", 0.0)
	for line in lines:
		laid = results[line.n][0]
		more = heaps(line, families[line.bed], known, laid, ground, w, rng)
		more = leave_open(ways, more, known, ground, air) if ways or air or ground.built else more
		plan += more
		if "river" not in said and (len(lines) < 4 or line.long > 60):
			eyes_ += eyes(line, laid + more, known, ground, "" if len(lines) == 1 else line.name + "_", 1e9 if line.bed == (names or [line.bed])[-1] else 16.0)
	if "river" in said:
		eyes_, looks = gorge_eyes(ground, lines, plan, known, names)
	elif len(lines) > 1:		# (the whole stack, from the far bank)
		last = max((l for l in lines if l.bed == names[-1]), key=lambda l: l.long)
		looks = last.way(last.long / 2, last.long * 0.6)
		a = math.radians(looks)
		at = last.where(last.long * 0.4) + np.array((math.cos(a), math.sin(a))) * 170.0
		eyes_.append({"name": "whole", "at": [float(at[0]), float(at[1]), float(ground.z(at)) + EYE], "to": [*(float(v) for v in last.where(last.long * 0.5)), float(max(l.head.max() for l in lines) + last.foot.mean()) / 2], "fov": 60})
	unseen = {}
	if not ours and "walls" in said and w["hidden_every_m"]:
		flat, walked = looked_at(lines, ground)
		judges = [e[1] for n, l in enumerate(flat) for some in (walked, np.zeros((0, 2))) for e in wall_seen.eyes_of(n, l, ground, some)]
		blind = wall_seen.hidden(ground, [as_stood(p, known) for p in plan], w["hidden_every_m"], more=judges)
		for p, no in zip(plan, blind):
			unseen[p["role"]] = unseen.get(p["role"], 0) + int(no)
		plan = [p for p, no in zip(plan, blind) if not no or p.get("event")]
		print("NEVER SEEN, from the ground anyone can stand on, and not laid: %s; %d pieces stay" % (unseen, len(plan)), flush=True)
	if not ours and "walls" in said and w["clothe_rounds"]:		# (the check's own question, asked of the plan as it will be laid: a wall it would refuse is clad again, by smaller pieces each turn)
		flat, walked = looked_at(lines, ground)
		for fine in (1.0, 0.5, 0.25, 0.25):
			judge = wall_seen.Looks(flat, ground, walked, w["bare_deg"])
			judge.add(np.concatenate([turned(known[p["mesh"]].cloud, p) for p in plan]), np.concatenate([np.full(len(known[p["mesh"]].cloud), wall_seen.ROCK + 2 * p["wall"] + (p["role"] != "storey")) for p in plan]))
			met, bare, _, _ = judge.told()
			share = 100 * bare[:-1] / np.maximum(met + bare[:-1], 1e-9)
			over = [n for n in range(len(lines)) if share[n] > 1.0 and bare[n] > 6.0]
			print("JUDGED as the check does: %s" % ("; ".join("%s %.1f %% (%.0f m2)" % (lines[n].name, share[n], bare[n]) for n in over) or "no wall over 1 %"), flush=True)
			if not over:
				break
			more, _ = clothe(lines, plan, families, known, ground, dict(w, clothe_rounds=4, clothe_m2=w["clothe_m2"] * fine), False, only=over)
			print("CLAD AGAIN: %d pieces on %d walls" % (len(more), len(over)), flush=True)
			plan += more
	for p in plan:
		if p["role"] == "storey" and p["mesh"] in known:		# (where the piece's own ladder of beds begins, metres under the head of its bed: a cutter that has one ladder for a high bed asks it)
			line = lines[p["wall"]]
			top = tops[line.bed] - float(dip(np.array(p["at"][:2]))) if line.bed in tops else line.tell(line.head, p["s"])
			p["ladder_from_m"] = round(max(0.0, top + w["crest_m"] - p["at"][2] - known[p["mesh"]].tall * p["scale"]), 2)
	for e in said.get("eyes", []):		# (eyes that are held: a wall planned again is judged from where it was)
		at = float(ground.z(e["at"]))
		eyes_ = [x for x in eyes_ if x["name"] != e["name"]] + [{"name": e["name"], "at": [*e["at"][:2], at + e.get("over", EYE)], "to": [*e["to"][:2], float(ground.z(e["to"])) + e["aim"] if "aim" in e else e["to"][2]], "fov": e["fov"]}]
	stood = [v[1] for v in steps] if after is None else after
	alone = [one for line in lines for one in unanswered(line, families[line.bed], known, [p for p in plan if p["wall"] == line.n])]
	bears = {"storeys_on_others": len(steps), "before_over_half_m": sum(v[0] > 0.5 for v in steps), "before_most_m": round(max((v[0] for v in steps), default=0.0), 1), "after_most_m": round(max(stood, default=0.0), 1),
		"set_back_m": [round(float(v), 1) for v in np.percentile(np.maximum(-np.array(stood), 0), (10, 50, 90))] if stood else [], "bites": sum(bool(p.pop("bite", False)) for p in plan)}
	print("heaps, eyes: %.1f s; now the stones and the traps" % (time.time() - began - sum(times.values())), flush=True)
	ground.rock = wall_ground.rock_top(ground, plan, known, turned)
	ways = wall_ground.walks(ground, ground.ways, body)
	loose = sorted({n for f_ in families.values() for n in (f_.get("stone") or f_.get("block") or [])})
	stones = scree.sow(ground, lines, loose, known, w, w["seed"] + 900) if loose and w["scree_per_m2"] > 0 else (np.zeros((0, 10)), np.zeros(0), np.zeros(0, int), 0.0)
	# (no hollow between what lies keeps a walker: asked round the lines, and filled with more of the same stones)
	near = np.concatenate([l.at for l in lines])
	top = traps.Top(np.maximum(near.min(0) - 30, ground.at), np.minimum(near.max(0) + 30, ground.at + (np.array(ground.h.shape) - 1) * ground.cell), ground)
	skins, cache = {}, os.path.join(tempfile.gettempdir(), "rock_seats")
	for p in apart(plan, known):		# (read off the triangles: a hidden head is a few great ones, and its points alone left shafts of 30 m in whole rock)
		one = seats.Laid(p, folders[p.get("of", p["mesh"])], ())
		if one.name not in skins:
			skins[one.name] = seats.mesh(one.path, cache)
		top.lay(one.world(skins[one.name]["skin"][:, :3], skins[one.name]["box"]))
	top.lay(scree.tops(stones[0], loose, stones[2], known, body["step_m"]))
	found, fill, left = traps.filled(top, {"radius_m": 0.34, **body}, np.random.default_rng(w["seed"] + 901))
	still = found
	for again in range(14):		# (one block leaves a hollow beside it, as deep as the block is short of the rim: asked until none is left)
		deep = [dict(t, spots=(np.asarray(t["cells"]) * traps.CELL + top.low).tolist()) for t in still if t["deep"]]
		if not deep:
			break
		for t in deep if again else ():		# (asked again where it is deepest: over its middle, the same block would come back to the same place)
			t["spots"] = [q for q in t["spots"] if math.dist(q[:2], t["at"][:2]) < 1.5 + again] or t["spots"]
		placed = 0
		for one in shut(deep, lines, families, known, ground, w) if "walls" in said else ():
			laid_ = seats.Laid(one, folders[one["mesh"]], ())
			if laid_.name not in skins:
				skins[laid_.name] = seats.mesh(laid_.path, cache)
			top.lay(laid_.world(skins[laid_.name]["skin"][:, :3], skins[laid_.name]["box"]))
			plan.append(one)
			placed += 1
		still, stones_, left = traps.filled(top, {"radius_m": 0.34, **body}, np.random.default_rng(w["seed"] + 903 + again), loose=not placed or again > 9)		# (no block goes there: stones do)
		found, fill = found + still, fill + stones_
	fill = [q for q, on in zip(fill, scree.built_on(ground, np.array([q["at"][:2] for q in fill]))) if not on] if fill else fill
	if fill and loose:
		at, size = np.array([q["at"] for q in fill]), np.array([q["size_m"] for q in fill])
		more, kind = scree.lying(at[:, :2], at[:, 2] - 0.25 * size, np.tile((0.0, 0.0, 1.0), (len(at), 1)), size, loose, known, dict(w, scree_sunk=0.5), np.random.default_rng(w["seed"] + 902))
		stones = (np.concatenate((stones[0], more)), np.concatenate((stones[1], size)), np.concatenate((stones[2], kind)), stones[3])
	rows, groups, strewn = scree.grouped(*stones[:3], loose, w, stones[3]) if len(stones[0]) else (np.zeros((0, 10), "<f4"), [], {"stones": 0})
	caught = {"found": len(found), "m2": round(sum(t["m2"] for t in found), 1), "stones": len(fill), "left": left if loose else len(found), "deep": [{k: v for k, v in t.items() if k not in ("cells", "deep")} for t in found if t["deep"]]}
	def bare_now(line):		# (once no piece moves, comes or goes any more: asked again where they have since the wall was filled)
		rock = [p for p in plan if p["wall"] == line.n and p["role"] in ("storey", "block")]
		return results[line.n][1:] if stands(rock) == covered[line.n] else seen(line, rock, known, w)[:2]
	with ThreadPoolExecutor(6) as pool:
		counts = [dict(count(line, [p for p in plan if p["wall"] == line.n], known, *now, ground, plan, w), wall=line.name, bed=line.bed, long_m=round(line.long, 1), rise_m=round(float((line.head - line.foot).mean()), 1)) for line, now in zip(lines, pool.map(bare_now, lines))]
	times["dress_s"] = time.time() - began - sum(times.values())
	plan = apart(plan, known)
	os.makedirs(sys.argv[2], exist_ok=True)
	base = "%s/%s" % (sys.argv[2], said["name"])
	wall_ground.write(ground, base + ".ground.glb")
	with open(base + ".scree.bin", "wb") as f:
		f.write(rows.tobytes())
	for p in plan:
		p["foot_m"] = round(lines[p["wall"]].tell(lines[p["wall"]].foot, p["s"]) - p["at"][2], 2)
		p.update(at=[round(v, 3) for v in p["at"]], yaw=round(p["yaw"], 2), pitch=round(p["pitch"], 1), roll=round(p["roll"], 1), scale=round(p["scale"], 4), s=round(p["s"], 1), wide=round(p["wide"], 1))
		p.pop("off", None)
		p.pop("loose", None)
	stand_in = {"read": len({b["id"].split(", a door")[0] for b in ground.built}), "taken_out": getattr(ground, "taken", 0), "walls_in": []}
	for p in plan if ground.built else ():
		if p["mesh"] not in known:		# (a storey of a rock of several, or what fell from an event: a mesh of its own, on its own pivot)
			known[p["mesh"]] = Piece(folders[p["of"]], p["mesh"])
		one = in_built(turned(known[p["mesh"]].cloud, p), ground)
		if one:
			stand_in["walls_in"].append({"mesh": p["mesh"], "role": p["role"], "at": p["at"], "in": one})
	ledge = wall_ground.ledges(lines, names) if len(names) > 1 else []
	times["write_s"] = time.time() - began - sum(times.values())
	times = {k: round(v, 1) for k, v in times.items()}
	with open(base + ".plan.json", "w", encoding="utf-8", newline="\n") as f:
		json.dump({"axes": "[north, east, up]", "unit": "metres", "name": said["name"], "looks_deg": round(looks, 1), "sun": said.get("sun"), "ground": said["name"] + ".ground.glb", "wear": said.get("wear"), "table": table, "counts": counts, "ledges": ledge, "dressed": made, "bears": bears, "unanswered": alone, "clad": clad, "never_seen": unseen, "ways": ways, "traps": caught, "built": stand_in, "growth": w["growth"], "scree": dict(strewn, file=said["name"] + ".scree.bin", groups=groups), "times": times, "eyes": eyes_,
			"walls": [{"name": l.name, "bed": l.bed, "line": [[round(float(v), 1) for v in (*l.at[i], l.foot[i], l.head[i])] for i in range(0, len(l.s), 6)]} for l in lines], "pieces": plan}, f, indent="\t")
	for path in own:		# (the walls this plan was made from, and nothing else that lies there)
		os.remove(path)
	if os.listdir(kept):
		print("%s: %d files there are not of this run, and stay" % (kept, len(os.listdir(kept))))
	else:
		os.rmdir(kept)
	for one in counts:
		print("WALL %s: %s" % (said["name"], json.dumps(one)))
	for one in ledge:
		print("LEDGE %s: %s" % (said["name"], json.dumps(one)))
	for one in ways:
		print("WAY %s: %s" % (said["name"], json.dumps(one)))
	for one in alone:
		print("UNANSWERED %s: %s, s %.0f to %.0f, looks %d to %d" % (one["wall"], bearings.missing(one["looks_deg"], one["long_m"]), one["from_s"], one["to_s"], one["from_deg"], one["to_deg"]))
	for line in lines:
		if line.lone:
			print("UNANSWERED %s: no heap looks to %s" % (line.name, ", ".join("%.0f" % v for _, v in line.lone)))
	for one in stand_in["walls_in"]:
		print("BUILT %s: %s, a %s, stands in %s: ask the rock or the house again there" % (said["name"], one["mesh"], one["role"], one["in"]))
	print("BEARS %s: %s" % (said["name"], json.dumps(bears)))
	print("TRAPS %s: %s" % (said["name"], json.dumps(caught)))
	print("SCREE %s: %s" % (said["name"], json.dumps(strewn)))
	print("%d pieces, %s, %s -> %s.plan.json" % (len(plan), json.dumps(made), json.dumps(times), base))


if __name__ == "__main__":
	main()
