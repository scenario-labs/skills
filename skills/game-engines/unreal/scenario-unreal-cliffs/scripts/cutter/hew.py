"""THE ONE DOOR: A ROCK, A MASS.

	python hew.py white_limestone white_storey.e		(one mass; several: white_storey.a,b,c or white_storey for all)
	... white_loose.a | white_storey.heap_a; slate slate_wall.storey_a | slate_wall.heap_a; massive_sandstone sandstone_wall.storey_a; a part of an arch: <rock> <its family>.<part>
	--draft		stops at the draft: the shape, its large breaks and the tests, seconds, its skin in <mass>.draft.npz (looked at by piece_views.py); --out <folder>: where it is written; --keep: its stages are kept beside when it passes (they always are when it fails); --cuts N: how many blocks at once (6), about 2 GB of memory each; --overwrite: takes the place of files of the same names that it did not make (its own it always replaces)
	--blender <its program>, --data <folder of rocks/ and masses/>, --work <folder>: where things are, when places.py does not already know

It needs numpy and scipy, and Blender, which it starts itself.
THE ROCK is one file, rocks/<rock>.json: its beds, joints, breaks, wear, matter. THE MASS is a line of masses/<family>.json: its shape, its place, its seed, the rock it is of; never a number of the rock. A maker turns that line into closed blocks: rock_steps.py (a wall's storey, a block, a heap, loose stones), arch_cut.py (a part of a body read in its ground).
rock_engine.py breaks any of them: this file starts it, a process for the draft, then --cuts processes that take the blocks one by one, the largest first, one thread each; and sets the blocks end to end.
	1 draft		what is seen and what crosses two blocks, for all; tests asked, faults mended there
	2 fine		each block cut
	3 weight	what each may weigh: by what is seen of it and by how much edge it has
	4 thin		each block thinned, coloured, given its picture and its normals
	5 written	<out>/<mass>.glb, .json (what it weighs, the tests, the time and the memory of each stage), .fallen.json (what fell from it, for the heap at its foot to answer); an arch's part also .npz, its skin in the world
Each stage has a key (the rock, the mass, the code it runs): asked again, what still holds is not made again."""
import argparse
import concurrent.futures as pool
import glob
import hashlib
import json
import math
import os
import pickle
import queue
import re
import struct
import subprocess
import sys
import time
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places

CODE = ("rock_engine.py", "stone_cuts.py", "stone_relief.py", "rock_steps.py", "rock_rails.py", "ruled.py", "stone_mesh.py", "rock_tests.py", "stone_shells.py", "stone_sheets.py", "stone_blocks.py", "stone_loose.py")
HID_M2, UNSEEN_M2, EDGE_M = 1.5, 4.0, 0.3		# (triangles a square metre in a neighbour, and where nobody looks; a metre of edge weighs as so many square metres of face)
HEAP_IN_M = 0.6		# (how deep the flat back of a heap stands in the face it lies against)
FOLDS_PCT = 0.57		# (faces turned the wrong way that an accepted storey has)
ONE_BY_ONE = ("weather", "broad", "edge", "masses", "breaks", "dials")		# (what a family may say word by word over its rock: loose stones, broken at their own size)


def read(path):
	with open(path, encoding="utf-8") as f:
		return json.load(f)


def key_of(*what):
	return hashlib.sha1(json.dumps(what, sort_keys=True).encode()).hexdigest()[:16]


def mass_said(m):
	"""What a mass read in its place says of itself, for the key: read again and changed, its parts are cut again (the paths of its files alone said nothing)."""
	if m["maker"] != "arch_cut":
		return []
	said = read(places.under("DATA", m["body"]["mass"]))
	return [said[w] for w in ("request", "top_m", "mass_beds", "taken_solids", "give_way", "runs")]


def keyed(c, m, code):
	"""The key of a mass's draft and of its fine blocks. What a square metre may weigh is no part of it: asked otherwise, only the thinning is made again."""
	return key_of({k: v for k, v in c.items() if k != "tris_m2"}, {**m, "piece": {k: v for k, v in m["piece"].items() if k != "tris_m2"}}, code, *mass_said(m))


def footed(m):
	"""The heap at a body's foot is the rock's own heap (rock_steps.fallen) as large as the body says, and it is turned where it lies."""
	said = read(places.under("DATA", m["body"]["mass"]))
	p, foot = m["piece"], said["foot"][m["piece"]["foot"]]
	return {**m, "piece": {**p, "wide_m": foot["wide_m"], "fallen": {**p["fallen"], "fans": foot["fans"]}}, "lies": {"at": foot["at"], "looks_deg": foot["looks_deg"], "origin": np.round(said["frame"]["o"][:2]).tolist()}}


def laid_down(q, lies):
	"""A heap as it was made (its back to the north, round its own middle), turned and set where it lies, round the body's one origin."""
	a = math.radians(lies["looks_deg"] + 90.0)
	turn = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)))
	shift = np.r_[np.array(lies["at"][:2]) - lies["origin"], lies["at"][2]] - turn @ (0, float(q["solid"][:, 1].max()) - HEAP_IN_M, 0)
	return {**q, "at": q["at"] @ turn.T + shift, "solid": q["solid"] @ turn.T + shift, **({"n": q["n"] @ turn.T} if "n" in q else {})}


def fed(m, c, folders):
	"""A heap that says "from": the mass whose hollow it fell from ("hollow": which, 0). It is as large as what is missing there, swollen by the rock's "swell" (1.3), less the share that water or wind took ("took", 0); as wide as the hollow, its back against the hollow's."""
	p = m["piece"]
	path = next((q for q in (os.path.join(f, m["from"] + end) for end in (".json", ".draft.json") for f in folders) if os.path.exists(q)), None)
	if not path:
		raise Stopped("%s fell from %s, which is not cut: cut it first" % (p["name"], m["from"]))
	q = read(path)["hollows"][p.get("hollow", 0)]
	if not q["m3"]:
		raise Stopped("%s fell from hollow %d of %s, and nothing fell from there" % (p["name"], p.get("hollow", 0), m["from"]))
	m3, w = q["m3"] * c["fallen"].get("swell", 1.3) * (1 - p.get("took", 0.0)), q["wide_m"]
	fans = p["fallen"].get("fans") or [[x * w, r * w] for x, r in ((-0.36, 0.18), (-0.17, 0.33), (0.04, 0.38), (0.22, 0.27), (0.37, 0.16))]
	return {**m, "piece": {**p, "wide_m": p.get("wide_m", round(1.1 * w, 1)), "fallen": {**p["fallen"], "fans": fans, "m3": round(m3, 1), **({"thick_m": q["slabs_m"]} if q.get("slabs_m") else {}), **({"shapes": q["shapes"]} if q.get("shapes") else {})}}, "fell_from": {"mass": m["from"], "missing_m3": round(q["m3"], 1), "heap_m3": round(m3, 1), "stands_at": q["back"]}}


def over(a, b):
	"""b's words over a's, word by word however deep: what b does not say stays the rock's"""
	return {**a, **{w: over(a[w], x) if isinstance(x, dict) and isinstance(a.get(w), dict) else x for w, x in b.items()}}


def asked(rock, words):
	"""[(name, the rock as this mass is made of it, the mass's own line)]"""
	c0, out = {**read(os.path.join(places.said("ROCKS"), rock + ".json")), "rock": rock}, []
	name, _, only = words.partition(".")
	fam = read(os.path.join(places.said("MASSES"), name + ".json"))
	if fam.get("rock") not in (rock, "*"):		# ("*": a mass of any rock, named after the one it is cut from)
		sys.exit("%s is a mass of %s" % (name, fam.get("rock")))
	def rock_of(p):
		c = over(c0, {"breaks": c0["fallen"]["breaks"]}) if p.get("loose") or p.get("fallen") else c0		# (what lies loose is broken as the rock breaks at a stone's size)
		if "planes_deg" in c:		# (its planes keep their way in the world, the wall turns: "looks_deg" of a mass, the bearing it looks to, 180 when it says none)
			c = {**c, "planes_deg": [[steep, side + p.get("looks_deg", 180) - 180] for steep, side in c["planes_deg"]]}
		c = {**c, **{k: v for k, v in fam.items() if k not in ("doc", "rock", "out", "pieces", "parts", "body", "eyes", "men")}, **{k: over(c.get(k, {}), fam.get(k, {})) for k in ONE_BY_ONE if k in c or k in fam}}
		return {**c, **{k: over(c.get(k, {}), p[k]) for k in ("edge", "weather") if k in p}}		# (a stone of a hand is cut finer than one of a metre: its own words, last)
	if fam["rock"] == "*" and not fam.get("one_for_all"):		# ("one_for_all": the same shape whatever the rock, which only dresses it: it bears no rock's name)
		fam["out"] = fam["out"].replace("<rock>", rock)
		fam["pieces"] = [{**p, "name": rock + "_" + p["name"]} for p in fam["pieces"]]
	lines = fam.get("pieces") or [{"maker": "rock_steps" if p.get("heap") else "arch_cut", **p} for p in fam["parts"]]
	names = [p["name"] for p in lines]
	wanted = {next((n for n in names if n in (w, name + "_" + w)), None) or next((n for n in names if n.endswith("_" + w)), None) for w in only.split(",")}		# (white_storey.a is the storey a, and not the roof a too)
	for p in lines:
		if not only or p["name"] in wanted:
			m = {"maker": p.get("maker", "rock_steps"), "piece": p, "body": fam.get("body"), "parts": fam.get("parts")}
			out.append((p["name"], rock_of(p), footed(m) if "foot" in p else {**m, "from": p["from"]} if "from" in p else m))
	if not out:
		sys.exit("no mass %s in %s: %s" % (only, name, ", ".join(p["name"] for p in lines)))
	return out, places.under("OUT", fam["out"])


def blender(threads, order, **more):
	return [places.blender(), "-b", "--factory-startup", "-t", str(threads), "--python-exit-code", "7", "-P", os.path.join(HERE, "rock_engine.py"), "--", json.dumps(order)], {"creationflags": getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0), "env": {**os.environ, "STONE_THREADS": str(threads), "OPENBLAS_NUM_THREADS": "1"}, **more}


def answer(line, log):
	if line.startswith("@@"):
		return json.loads(line[2:])
	if line.startswith("REFINE"):
		print(line.rstrip()[:400], flush=True)
	log.write(line)
	return None


class Cutter:
	"""One process that takes blocks, one at a time."""
	def __init__(self, order, log):
		args, more = blender(1, order)
		self.log = open(log, "w", encoding="utf-8", errors="replace")  # noqa: SIM115 (it stays open as long as the process it listens to, and is closed with it)
		self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", **more)
		self.wait()

	def wait(self):
		for line in self.p.stdout:
			if line.startswith("@@"):
				return json.loads(line[2:])
			self.log.write(line)
			self.log.flush()
		raise RuntimeError("a cutter died: " + self.log.name)

	def ask(self, q):
		self.p.stdin.write(json.dumps(q) + "\n")
		self.p.stdin.flush()
		return self.wait()

	def end(self):
		self.p.stdin.close()
		self.p.wait()
		self.log.close()


def spread(cutters, tasks, name):
	"""Every task to the first cutter free. Their answers in the tasks' order."""
	free, got = queue.Queue(), [None] * len(tasks)
	for q in cutters:
		free.put(q)
	def one(i):
		q = free.get()
		try:
			got[i] = q.ask(tasks[i])
		finally:
			free.put(q)
	t = time.time()
	with pool.ThreadPoolExecutor(len(cutters)) as p:
		list(p.map(one, range(len(tasks))))
	print("%-6s %3d blocks, %5.1f s (all of them one after another %.0f), %.1f GB in one at most" % (name, len(tasks), time.time() - t, sum(q["seconds"] for q in got), max(q["most_gb"] for q in got)), flush=True)
	return got


def glb(path, at, n, colour, tri, uv=None):
	"""Points, normals, one colour a point, one pair a point: nothing the kit does not read. Its weight, MB."""
	F = np.float32
	turn = lambda a: np.stack((a[:, 0], a[:, 2], -a[:, 1]), 1).astype(F)
	p = turn(at)
	parts = [p.tobytes(), turn(n).tobytes(), colour.astype(np.uint8).tobytes(), tri.astype(np.uint32).tobytes()] + ([uv.astype(F).tobytes()] if uv is not None else [])
	views, off = [], 0
	for k, b in enumerate(parts):
		views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b), "target": 34963 if k == 3 else 34962})
		off += len(b)
	point = lambda view, kind, **more: {"bufferView": view, "componentType": 5126, "count": len(at), "type": kind, **more}
	j = {"asset": {"version": "2.0", "generator": "hew"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": os.path.basename(path)[:-4]}],
		"meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2, **({"TEXCOORD_0": 4} if uv is not None else {})}, "indices": 3, "material": 0}]}], "materials": [{"name": "rock"}],
		"accessors": [point(0, "VEC3", min=p.min(0).tolist(), max=p.max(0).tolist()), point(1, "VEC3"), {"bufferView": 2, "componentType": 5121, "normalized": True, "count": len(at), "type": "VEC4"}, {"bufferView": 3, "componentType": 5125, "count": int(tri.size), "type": "SCALAR"}] + ([point(4, "VEC2")] if uv is not None else []),
		"bufferViews": views, "buffers": [{"byteLength": off}]}
	head = json.dumps(j).encode()
	head += b" " * (-len(head) % 4)
	with open(path, "wb") as f:
		f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + off) + struct.pack("<II", len(head), 0x4E4F534A) + head + struct.pack("<II", off, 0x004E4942))
		for b in parts:
			f.write(b)
	return os.path.getsize(path) / 1e6


class Stopped(Exception):
	"""This mass goes no further; the others of its family do."""


def last_error(log):
	"""What a stopped run says of itself at the end of its log."""
	with open(log, encoding="utf-8") as f:
		lines = [q.strip() for q in f if q.strip() and not q.startswith(("Error: script failed", "Blender quit"))]		# (Blender's own last words say nothing)
	return next((q for q in reversed(lines) if re.match(r"([\w.]*(Error|Exception|Exit|Interrupt)\b|REFUSED|this rock does not|no such hollow|a hollow is cut)", q)), lines[-1] if lines else "nothing was said")


def tests(stem, at, tri, own, looked, only=None):
	"""rock_tests.tested, with what stands round this mass when its maker said it; of loose stones, that each lies on something. own: whose each triangle is; looked: whether anybody can see it; only: of loose stones, those that are asked."""
	import rock_tests, ruled
	p = read(stem + ".mass.json")["piece"]
	if p.get("loose") or p.get("fallen"):
		off = rock_tests.leaning(at, tri, own, bool(p.get("fallen")), only) if not p.get("thrown") else []		# (one that will be sown any way up lies on nothing yet)
		return {"passed": not off, "hangs": off, "shafts": [], "plates": [], "flush": [], "m3": round(float(sum(rock_tests.np.einsum("ij,ij->i", at[tri[:, 0]].astype(float), rock_tests.np.cross(at[tri[:, 1]], at[tri[:, 2]])))) / 6, 1)}
	rest = world = None
	if os.path.exists(stem + ".rest.pickle"):
		import arch_cut
		with open(stem + ".rest.pickle", "rb") as f:
			rest, world = arch_cut.rest_of(pickle.load(f))
	with pool.ThreadPoolExecutor(2) as two:		# (side by side: neither reads the other's)
		flat = two.submit(rock_tests.flush, at, tri, own, looked)
		got = rock_tests.tested(at, tri, rest, **({"world": world} if world else {}))
		got["flush"] = flat.result()
	got.update({**rock_tests.faced(at, tri, p, read(stem + ".rock.json").get("sky_m2", 0.0)), "torn": rock_tests.torn(at, tri, p)} if rest is None and not p.get("turn_deg") else {"open": [], "hollows": []})
	if rest is None and abs(p.get("turn_deg", 0)) < 1 and (p.get("high_m", 0) > 2 * ruled.RULED_M or p.get("wall")):		# (a cave's own outer wall is a wall like another)
		got["ruled"] = [q for q in ruled.ruled(at, tri) if q["long_m"] > ruled.RULED_M and not q["end"]]
	got["passed"] = got["passed"] and not got["flush"] and not unfaced(got) and not got.get("ruled")
	return got


def unfaced(got):
	"""What no later stage mends: a place with no face, a hollow that lets one see behind the mass, or that was cut under two thirds of what was asked."""
	return [*got.get("open", ()), *got.get("torn", ()), *(q for q in got.get("hollows", ()) if q["cut_m"] < 2 / 3 * q["asked_m"])]


def beds_of(c, m):
	"""The levels its beds part at, metres over its foot: where a joint may end."""
	p = m["piece"]
	if p.get("wall"):
		p = next(q for q in read(os.path.join(places.said("MASSES"), p["wall"]["family"] + ".json"))["pieces"] if q["name"] == p["wall"]["piece"])
	return sorted({p["high_m"] - float(v) for e in c.get("ladder", ()) for v in e[:2]} | {p["high_m"] - v for v in c["masses"].get("joints_m", ())}) if p.get("high_m") else []


def weighed(got, w):
	"""How many triangles each block may have, by zone: in a neighbour, unseen, seen, seen from near."""
	m2, edge = np.array([q["m2"] for q in got]), np.array([q["edge_m"] for q in got])
	want = m2 * (HID_M2, UNSEEN_M2, 0, 0) + 40
	if "near" in w:
		want[:, 2:] = m2[:, 2:] * (w["far"], w["near"]) + 40
	else:
		share = m2[:, 2] + EDGE_M * edge
		want[:, 2] = (w["most"] - want[:, :2].sum()) * share / share.sum()
	return np.round(want).astype(int)


def ours(path):
	"""Whether what stands under a name this writes is what a run of this wrote, by what is in it."""
	end = path[path.rindex("."):]
	try:
		if end == ".glb":
			with open(path, "rb") as f:
				return b'"generator": "hew"' in f.read(65536)
		if end == ".npz":
			with np.load(path) as z:
				return {"at", "tri"} <= set(z.files)
		said = read(path)
		return all("m3" in q for q in said) if isinstance(said, list) else "hollows" in said or {"rock", "tests"} <= set(said)
	except (OSError, ValueError, zipfile.BadZipFile):
		return False


def standing(name, m, out, draft):
	"""The files this mass will be written to that stand and are not a run's of this: they are nobody's to replace but who asks (--overwrite)."""
	if not draft and os.path.exists(os.path.join(out, name + ".glb")) and ours(os.path.join(out, name + ".glb")):		# (what is told beside a piece of ours goes with it, whoever wrote in it since)
		return []
	some = [".draft.npz", ".draft.json"] if draft else [".glb", ".json", ".fallen.json", ".npz", *("_%s.glb" % q for q in m["piece"].get("weights", ()))]
	return [q for q in (os.path.join(out, name + end) for end in some) if os.path.exists(q) and not ours(q)]


def made(name, c, m, out, o):
	t0, stages = time.time(), {}
	theirs = [] if o.overwrite else standing(name, {"piece": {**m["piece"], "weights": m["piece"].get("weights", c.get("weights", ()))}}, out, o.draft)
	if theirs:
		raise Stopped("%s stands and was not made here: another --out, or --overwrite" % ", ".join(theirs))
	os.makedirs(out, exist_ok=True)
	folder = os.path.join(places.said("WORK"), name)
	os.makedirs(folder, exist_ok=True)
	stem = os.path.join(folder, name)
	for old in glob.glob(os.path.join(out, name + ".draft.*")):		# (of another run: looked at after this one stopped, it was taken for its answer)
		if o.overwrite or ours(old):
			os.remove(old)
	code = {}
	for one in (*CODE, m["maker"] + ".py"):
		with open(os.path.join(HERE, one), "rb") as f:
			code[one] = hashlib.sha1(f.read()).hexdigest()
	key = keyed(c, m, code)
	kept = read(stem + ".key.json") if os.path.exists(stem + ".key.json") else {}
	with open(stem + ".rock.json", "w", encoding="utf-8") as f:
		json.dump(c, f)
	with open(stem + ".mass.json", "w", encoding="utf-8") as f:
		json.dump(m, f)
	order = {"rock": stem + ".rock.json", "mass": stem + ".mass.json", "stem": stem, "python": sys.executable}
	if kept.get("draft") != key or not os.path.exists(stem + ".draft"):
		for f in glob.glob(stem + ".*.npz"):
			os.remove(f)
		if m["maker"] == "arch_cut":
			import arch_cut
			arch_cut.prepared(c, m, stem)
		args, more = blender(o.cuts, {**order, "do": "draft"})
		p, said = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", **more), None
		with open(stem + ".draft.log", "w", encoding="utf-8") as log:
			for line in p.stdout:
				said = answer(line, log) or said
		if p.wait() or not said:
			raise Stopped("the draft stopped: %s\n\t(%s)" % (last_error(stem + ".draft.log"), stem + ".draft.log"))
		kept = {"draft": key, "said": said, "fine": {}}
		with open(stem + ".key.json", "w", encoding="utf-8") as f:
			json.dump(kept, f)
	said = kept["said"]
	stages["draft"] = {"s": round(time.time() - t0, 1), "gb": said["most_gb"]}
	print("draft  %5.1f s, %.1f GB, tests %s, mended %s" % (stages["draft"]["s"], said["most_gb"], said["draft"], said["mended"]), flush=True)
	if "rails" in c.get("masses", {}) and m["piece"].get("cols") and m["piece"].get("wide_m", 0) > 16:		# (a rail that the breaks themselves drew is found here, not eight minutes later: the joints are dealt again, nothing else)
		import ruled
		at, tri = skin(stem)[:2]
		off = [q for q in ruled.ruled(at, tri) if q["long_m"] > ruled.RULED_M and not q["end"]]
		print("       straight edges of the draft past %.1f m: %s" % (ruled.RULED_M, ", ".join("%.1f at %.1f" % (q["long_m"], q["at_m"]) for q in off) or "none"), flush=True)
		if off and m["piece"].get("rails_turn", 0) < 4:
			return made(name, c, {**m, "piece": {**m["piece"], "rails_turn": m["piece"].get("rails_turn", 0) + 1}}, out, o)
	if o.draft:
		drafted(stem, out, name, m)
		return said["draft"]["passed"]
	if unfaced(said["draft"]):
		raise Stopped("REFUSED at the draft, no face there, or a hollow that was not cut: %s" % unfaced(said["draft"])[:4])
	with open(stem + ".draft", "rb") as f:
		D = pickle.load(f)
	n, stones, w = len(D["blocks"]), len(D["stones"]), D["mass"]["weight"]
	size = [q["area"] + 0.02 * len(q["rough"][1]) for q in D["blocks"]]
	big = sorted(range(n), key=lambda i: -size[i])
	if "near" in w:
		w = {**w, **(m["piece"].get("tris_m2") or c["tris_m2"])}
	D_alone = D["mass"].get("alone")
	del D
	t = time.time()
	with pool.ThreadPoolExecutor(o.cuts) as p:
		cutters = list(p.map(lambda i: Cutter({**order, "do": "cut"}, stem + ".cutter%d.log" % i), range(min(o.cuts, n))))
	stages["cutters start"] = {"s": round(time.time() - t, 1), "gb": 0}
	try:
		t = time.time()
		todo = [i for i in big if str(i) not in kept["fine"] or not os.path.exists(stem + ".%d.fine.npz" % i)]
		if todo:
			got = spread(cutters, [{"do": "fine", "block": i} for i in todo], "fine")
			kept["fine"].update({str(i): q for i, q in zip(todo, got)})
			with open(stem + ".key.json", "w", encoding="utf-8") as f:
				json.dump(kept, f)
		fine = [kept["fine"][str(i)] for i in range(n)]
		stages["fine"] = {"s": round(time.time() - t, 1), "gb": round(sum(sorted((q["most_gb"] for q in fine), reverse=True)[:len(cutters)]), 1), "triangles": sum(q["triangles"] for q in fine)}
		want = weighed(fine, w)
		t = time.time()
		def assembled():
			parts, base, solid_base = {w_: [] for w_ in ("at", "n", "colour", "uv", "tri", "solid", "solid_tri", "own", "looked")}, 0, 0
			for i in (i for i in range(n + stones) if i not in rolled):
				with np.load(stem + ".%d.thin.npz" % i) as z:
					for one in parts:
						parts[one].append(np.full(len(z["solid_tri"]), i) if one == "own" else z[one] + (base if one == "tri" else solid_base if one == "solid_tri" else 0))
					base, solid_base = base + len(z["at"]), solid_base + len(z["solid"])
			return {one: np.concatenate(v) for one, v in parts.items()}, [(v.min(0), v.max(0)) if len(v) else (np.full(3, 9e9), np.full(3, -9e9)) for v in parts["solid"]]		# (one its own breaks took whole: nothing is left of it)
		thin = dict(zip(big + list(range(n, n + stones)), spread(cutters, [{"do": "thin", "block": i, "want": want[i].tolist()} for i in big] + [{"do": "stone", "block": i} for i in range(stones)], "thin")))
		stages["thin"] = {"s": round(time.time() - t, 1), "gb": round(sum(sorted((q["most_gb"] for q in thin.values()), reverse=True)[:len(cutters)]), 1)}
		t, last, small, filled, rolled, only = time.time(), [], {}, {}, set(), None
		turns = 40 if D_alone else 16		# (a stone taken off a heap may be the bed of another; a face that goes back may meet a third: a large part had 3 to 5 left of 86 after six turns)
		for turn in range(turns):		# (what the fine breaks left hanging: mended where it is, on the blocks as they were kept)
			q, boxes = assembled()
			asked_ = tests(stem, q["solid"], q["solid_tri"], q["own"], q["looked"], only)
			last.append([len(asked_[w_]) for w_ in ("hangs", "shafts", "plates", "flush")])
			if D_alone and asked_["hangs"] and turn < turns - 1:		# (a stone its last breaks left without a rest is no part of the heap)
				new, box = {x["block"] for x in asked_["hangs"]}, dict(zip((i for i in range(n + stones) if i not in rolled), boxes))
				only = [i for i, (a, b) in box.items() if i not in new and any((a < box[j][1] + 0.15).all() and (b > box[j][0] - 0.15).all() for j in new)]		# (what lay on one that is gone: the others lie as they lay. All of them asked again seventeen times was 40 s)
				rolled |= new
				continue
			faults = [np.array(b) for x in asked_["hangs"] + asked_["plates"] for b in x["bodies"]]
			if asked_.get("ruled"):		# (what the draft told in two and the fine cut drew in one: broken here, where it is drawn)
				print("       straight edges of the fine cut: %s" % ", ".join("%.1f at %.1f" % (x["long_m"], x["at_m"]) for x in asked_["ruled"]), flush=True)
				if turn < 9:
					import ruled
					faults += ruled.struck(q["solid"], q["solid_tri"], asked_["ruled"], beds_of(c, m), m["piece"]["seed"] + 700 + turn)
			fill = [b for x in asked_["shafts"] for b in x["bodies"]]
			if not faults and not fill and not asked_["flush"] or turn == turns - 1 or D_alone:
				break
			hit = {i: [b.tolist() for b in faults if (b.min(0) < boxes[i][1]).all() and (b.max(0) > boxes[i][0]).all()] for i in range(n)}
			for x in asked_["flush"]:		# (one of the two goes back, the other stays)
				if x["block"] < n:
					hit[x["block"]] += x["bodies"]
				elif min(x["blocks"]) < n:
					hit[min(x["blocks"])] += x["bodies"]
				else:		# (two stones that fell into one shaft: the second a little smaller)
					small[x["block"] - n] = 0.88 * small.get(x["block"] - n, 1.0)
			if turn and asked_["flush"]:
				print("in one plane still:", [{w_: x[w_] for w_ in ("m2", "blocks", "block", "at")} for x in asked_["flush"]][:3], flush=True)
			if small:
				spread(cutters, [{"do": "stone", "block": i, "by": by, **({"body": filled[i]} if i in filled else {})} for i, by in small.items()], "small")
			hit = [i for i in hit if hit[i]], hit
			if fill:
				got = spread(cutters, [{"do": "stone", "block": stones + i, "body": b} for i, b in enumerate(fill)], "fill")
				thin.update({n + stones + i: q_ for i, q_ in enumerate(got)})
				filled.update({stones + i: b for i, b in enumerate(fill)})
				stones += len(fill)
			if not hit[0]:
				continue
			spread(cutters, [{"do": "mend", "block": i, "bodies": hit[1][i]} for i in hit[0]], "mend")
			thin.update(zip(hit[0], spread(cutters, [{"do": "thin", "block": i, "want": want[i].tolist()} for i in hit[0]], "thin")))
		stages["last test"] = {"s": round(time.time() - t, 1), "turns": last}
		light = {}
		for most in m["piece"].get("weights", c.get("weights", ()) if D_alone and m["piece"].get("thrown") else ()):		# (the same stone, lighter: each thinned from the fine one)
			less_ = weighed(fine, {"most": most})
			spread(cutters, [{"do": "thin", "block": i, "want": less_[i].tolist()} for i in range(n)], "light")
			light[most] = assembled()[0]
		thin = list(thin.values())
	finally:
		for x in cutters:
			x.end()
	t = time.time()
	level = m["piece"].get("high_m") if m["maker"] == "rock_steps" and not (m["piece"].get("heap") or m["piece"].get("loose")) else None
	if level is not None:
		q["at"] = levelled(q["at"], level, c["masses"]["head_m"])
	if "lies" in m:
		q = laid_down(q, m["lies"])
	if m["piece"].get("thrown"):		# (told from the middle of its foot)
		foot = lambda a: a - (*(a.min(0) + a.max(0))[:2] / 2, a[:, 2].min())
		q["at"] = foot(q["at"])
		for most, x in light.items():
			glb(os.path.join(out, "%s_%d.glb" % (name, most)), foot(x["at"]), x["n"], x["colour"], x["tri"], x["uv"])
	mb = glb(os.path.join(out, name + ".glb"), q["at"], q["n"], q["colour"], q["tri"], q["uv"])
	m2 = sum(f["m2"] for f in thin)
	inside_out = round(100 * sum(f["inside_out"] * f["m2"] for f in thin) / m2, 3)
	say = {"rock": c["rock"], "triangles": len(q["tri"]), "points": len(q["at"]), "glb_mb": round(mb, 1), "box_m": [q["at"].min(0).round(2).tolist(), q["at"].max(0).round(2).tolist()], "blocks": n - len(rolled), "stones": stones, "m2": dict(zip(("in a neighbour", "unseen", "seen", "seen from near"), np.array([f["m2"] for f in fine]).sum(0).round().astype(int).tolist())), "edge_m": round(sum(f["edge_m"] for f in fine)),
		"holes_pct": said["holes_pct"], "mended": said["mended"], "tests": {"passed": asked_["passed"] and inside_out <= FOLDS_PCT, "inside_out_pct": inside_out, **{w: [{x: y for x, y in z.items() if x != "bodies"} for z in asked_[w]] for w in ("hangs", "shafts", "plates", "flush")}, **{w: asked_[w] for w in ("open", "hollows", "torn", "ruled") if asked_.get(w)}, "m3": asked_["m3"]}}
	lost = [f for f in said["fallen"] + [f for x in fine for f in x["fallen"]] if f["m3"] >= 0.004]
	say["fallen_m3"] = {w: round(sum(f["m3"] for f in lost if f["of"] == w), 1) for w in sorted({f["of"] for f in lost})}
	with open(os.path.join(out, name + ".fallen.json"), "w", encoding="utf-8", newline="\n") as f:
		f.write("[\n" + ",\n".join(json.dumps(x) for x in sorted(lost, key=lambda x: -x["m3"])) + "\n]\n")
	if m["maker"] == "arch_cut":
		import arch_cut
		say.update(arch_cut.standing(stem, out, name, q))
	if said.get("hollows"):
		say["hollows"] = [{**q, **next(({"cut_m": x["cut_m"]} for x in asked_.get("hollows", ()) if x["at_m"] == q.get("at_m")), {})} for q in said["hollows"]]		# (of a wall of blocks: the cells that went, their corners in "shapes")
	if "fell_from" in m:
		say["fell_from"] = m["fell_from"]
	if light:
		say["weights"] = {str(k): len(x["tri"]) for k, x in light.items()}
	if "lies" in m:
		say["stands_at"] = [*m["lies"]["origin"], 0.0]
		np.savez(os.path.join(out, name + ".npz"), at=q["at"] + (*m["lies"]["origin"], 0), tri=q["tri"], bed_at=q["solid"])
	stages["written"] = {"s": round(time.time() - t, 1)}
	say["stages"], say["seconds"] = stages, round(time.time() - t0, 1)
	with open(os.path.join(out, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
		json.dump(say, f, indent="\t")
	print(json.dumps(say), flush=True)
	if say["tests"]["passed"] and not o.keep:
		import shutil
		shutil.rmtree(folder)
		if not os.listdir(places.said("WORK")):
			os.rmdir(places.said("WORK"))
	return say["tests"]["passed"]


def skin(stem):
	"""The draft's points and triangles, and what it holds."""
	with open(stem + ".draft", "rb") as f:
		d = pickle.load(f)
	some = [q["rough"][:2] for q in d["blocks"]] + [q[:2] for q in d["stones"]]
	base = np.cumsum([0] + [len(q[0]) for q in some])
	return np.concatenate([q[0] for q in some]), np.concatenate([q[1] + n for q, n in zip(some, base)]).astype(np.int64), d


def drafted(stem, out, name, m):
	"""The draft's skin, for the eyes (piece_views.py, or body_views.py --draft): <out>/<mass>.draft.npz, in the world when the mass has a place there."""
	at, tri, d = skin(stem)
	space = d["mass"].get("space")
	if space is not None:
		at = space.world(at)
		with np.load(stem + ".up.npz") as z:
			at = at + np.r_[z["o"], 0]
	if "lies" in m:
		at = laid_down({"at": at, "solid": at}, m["lies"])["at"] + (*m["lies"]["origin"], 0)
	said = read(stem + ".key.json")["said"]
	if said.get("hollows"):		# (its heap may be drafted too)
		with open(os.path.join(out, name + ".draft.json"), "w", encoding="utf-8") as f:
			json.dump({"hollows": said["hollows"]}, f)
	np.savez(os.path.join(out, name + ".draft.npz"), at=at.astype(np.float32), tri=tri.astype(np.int32))


def levelled(at, head, over):
	"""The buried foot drawn down so that what lays the piece finds its beds at the same height as its neighbours': a storey is hung by its head, told to the metre from the middle of its bounds."""
	high, was = at[:, 2].max(), at[:, 2].min()
	f = (1.0 + high - head - over) % 1.0
	low = high - 2 * (np.floor((high - was) / 2) + 1 + f)
	at = at.copy()
	deep = at[:, 2] < -0.6
	at[deep, 2] = -0.6 + (at[deep, 2] + 0.6) * (low + 0.6) / (was + 0.6)
	return at


def main():
	p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	p.add_argument("rock", nargs="?"); p.add_argument("mass", nargs="?"); p.add_argument("--draft", action="store_true"); p.add_argument("--keep", action="store_true"); p.add_argument("--overwrite", action="store_true"); p.add_argument("--out", default=""); p.add_argument("--cuts", type=int, default=6); p.add_argument("--blender", default=""); p.add_argument("--data", default=""); p.add_argument("--work", default=""); p.add_argument("--ask", default="", help=argparse.SUPPRESS)
	o = p.parse_args()
	os.environ.update({"STONE_" + w.upper(): os.path.abspath(getattr(o, w)) for w in ("blender", "data", "work") if getattr(o, w)})		# (what this starts is told the same)
	if o.data:
		os.environ.update({"STONE_" + w.upper(): os.path.join(os.path.abspath(o.data), w) for w in ("rocks", "masses")})
	if o.ask:		# (asked from Blender, which has no scipy)
		with np.load(o.ask + ".asked.npz") as z:
			got = tests(o.ask, z["at"], z["tri"], z["own"], z["looked"], z["only"] if "only" in z.files else None)
		with open(o.ask + ".asked.json", "w", encoding="utf-8") as f:
			json.dump(got, f)
		return 0
	if not o.mass:
		p.error("a rock and a mass")
	masses, out = asked(o.rock, o.mass)
	folder = os.path.abspath(o.out) if o.out else out
	good = []
	for name, c, m in masses:
		try:
			good.append(made(name, c, fed(m, c, (folder, out)) if "from" in m else m, folder, o))
		except (Stopped, RuntimeError) as why:
			print("%s: %s" % (name, why), flush=True)
			good.append(False)
	if len(good) > 1:
		print("passed %d of %d%s" % (sum(good), len(good), "".join("; not: " + n for (n, _, _), g in zip(masses, good) if not g)), flush=True)
	return 0 if all(good) else 7


if __name__ == "__main__":
	sys.exit(main())
