"""Fit mapped rock fissures to the regional relief."""
import json
import math
import os

import numpy as np
from scipy import ndimage as ndi

import fault_profile as fp

REQUESTS = "rifts.json"
FILE = "rift.json"
CELL = 2.


def request(rd, name):
	path = os.path.join(rd.MAPS, REQUESTS)
	if os.path.isfile(path):
		with open(path, encoding="utf-8") as f:
			return json.load(f)["by_map"].get(name)


def read(rd, name):
	path = os.path.join(rd.MAPS, name, FILE)
	if os.path.isfile(path):
		with open(path, encoding="utf-8") as f:
			return json.load(f)


def mouths(rd, name):
	return (read(rd, name) or {}).get("mouths", [])


def project(profile, origin):
	keys = ("line", "floor_m", "grade", "reach_m", "apron_m", "half_floor_m", "wall_slope", "ramp_m")
	return {"origin": list(origin), "profile": {k: profile[k] for k in keys}}


def runs(valid):
	edges = np.flatnonzero(np.diff(np.r_[False, valid, False].astype(int)))
	return zip(edges[::2], edges[1::2])


def fit(rd, cv, F, spec, limit):
	r = spec["reach_m"]
	minimum = spec["floor_m"] + spec["depth_m"]
	if (not 0 < spec["grade"] + .03 < limit or spec["floor_m"] <= 0 or
	 min(spec["min_length_m"], spec["depth_m"], spec["half_floor_m"], spec["wall_slope"], spec["apron_m"]) <= 0
	 or spec["road_buffer_m"] < 0 or len(spec["reason"]) < 20):
		raise ValueError("invalid heights, slope, dimensions or geological reason")
	if r - spec["apron_m"] <= 1.29 * spec["half_floor_m"] + spec["depth_m"]/spec["wall_slope"]:
		raise ValueError("insufficient rock for both walls and the apron")
	languages = rd.words.project_languages(rd.part("", "atlas"))
	for how in ("entrance", "exit"):
		rd.words.require_caption(spec.get(how), languages, how)
	places = F["places"]
	clear = F["own"] & ~F["fresh"] & ~F["pools"] & ~F["town"] & (F["dland"] > 0)
	for t in places["towns"].values():
		if isinstance(t, dict):
			w, s, e, n = t["plot"]
			clear &= ~((cv.ee >= w) & (cv.ee <= e) & (cv.nn >= s) & (cv.nn <= n))
	for group in places.get("harvest", {}).get("corners", []):
		for q in group["spots"]:
			clear[cv.at(q)] = False
	for q in places["signs"]["list"]:
		clear[cv.at(q["at"])] = False
	margin = r + 2 * cv.m
	clear = ndi.distance_transform_edt(clear) * cv.m > margin
	for way in places["ways"]["list"]:
		buffer = margin + spec["road_buffer_m"]
		clear &= cv.line_dist(way["line"], buffer+1) > buffer
	best = None
	fissures = F["shape"]["relief"]["fissures"]
	for i, fault in enumerate(fissures):
		pts = rd.close_points(fault["line"], every=cv.m)
		cells = tuple(np.asarray([cv.at(p) for p in pts]).T)
		valid = clear[cells] & (F["h"][cells] >= minimum)
		for j, other in enumerate(fissures):
			if i != j:
				valid &= cv.line_dist(other["line"], margin+1)[cells] > margin
		for a, b in runs(valid):
			if b-a < 2:
				continue

			raw = pts[a:b-1:5] + [pts[b-1]]
			line = [[round(float(v), 3) for v in p] for p in raw]
			_, chain = fp.station(line)
			length = chain[-1]
			if length < spec["min_length_m"] or (best and length <= best["length_m"]):
				continue

			top = max(float(F["h"][cv.at(p)]) for p in (line[0], line[-1]))
			ramp = math.ceil((top+2.-spec["floor_m"])/spec["grade"])
			if ramp*3 > length:
				continue
			best = dict(spec, line=line, parent=i, length_m=round(float(length), 3), ramp_m=ramp)
	if not best:
		raise ValueError("no sufficiently high dry fault arm clear of roads, water and places")
	best["mouths"] = []
	for k, how in enumerate(("entrance", "exit")):
		s = best["ramp_m"] + 6.
		if k:
			s = best["length_m"] - s
		p = fp.point(best, s)
		t = fp.point(best, s+1.) - fp.point(best, s-1.)
		side = np.array([-t[1], t[0]]) / np.linalg.norm(t)

		at = p + side * max(0., fp.half_width(best, s) - math.hypot(CELL, CELL) - .25)
		best["mouths"].append(dict(id=best["id"]+"_"+how, kind="cave", at=at.round(2).tolist(),
		 facing_deg=round(math.degrees(math.atan2(*(-side)))) % 360, reason=best["reason"], size="large",
		 direction=how, surface_only=True, label=best[how]))
	return best


def resolve(rd, name, W):
	spec = request(rd, name)
	if spec:
		cv = rd.Canvas(rd.part(name, "index")["frame"]["box"], CELL)
		F = rd.fields(cv, W, name, survey=True)
		return fit(rd, cv, F, spec, W["rules"]["heights"]["path_slope"])


def mend(rd, name, W):
	try:
		q = resolve(rd, name, W)
	except (ValueError, KeyError) as err:
		print("%s: open fault: %s" % (name, err))
		return 1
	path = os.path.join(rd.MAPS, name, FILE)
	if not q and os.path.isfile(path):
		os.remove(path)
	elif q and read(rd, name) != q:
		with open(path, "w", encoding="utf-8", newline="\n") as f:
			json.dump(q, f, indent="\t")
			f.write("\n")
	return 0


def measure(cv, F, q, limit):
	length = q["length_m"]
	s = np.linspace(0., length, math.ceil(length/cv.m)+1)
	x, y = fp.point(q, s)
	pos = [(cv.n0-y)/cv.m - .5, (x-cv.w0)/cv.m - .5]
	trace = ndi.map_coordinates(F["h"], pos, order=1)
	grade = float(np.max(np.abs(np.diff(trace))/np.diff(s)))
	idx, d, along, _ = fp.section(q, cv.ee, cv.nn)
	if not np.all((F["own"] & ~F["fresh"] & ~F["pools"])[idx]) or min(trace) <= 0:
		raise ValueError("fault meets water or leaves its region")
	if grade > limit:
		raise ValueError("escape grade %.3f exceeds %.3f" % (grade, limit))
	for mouth in q["mouths"]:
		if F["h"][cv.at(mouth["at"])] > q["floor_m"] + 1.:
			raise ValueError("mouth is not on the dry floor")
	middle = (along > q["ramp_m"]) & (along < length-q["ramp_m"])
	rims = F["h"][idx][middle & (d > q["reach_m"]-q["apron_m"])]
	depth = float(np.median(rims) - np.min(trace))
	if not math.isfinite(depth) or depth < q["depth_m"]:
		raise ValueError("median rim only %.2f m above throat" % depth)
	return depth, grade


def check(rd, name, W, coarse, model):
	try:
		q = resolve(rd, name, W)
		if q != read(rd, name):
			return ["stale open fault, run atlas.py change"]
		if q:
			if coarse.m == 2*CELL:
				measure(coarse, model, q, W["rules"]["heights"]["path_slope"])
			cv = rd.Canvas(rd.part(name, "index")["frame"]["box"], CELL)
			F = rd.fields(cv, W, name)
			depth, grade = measure(cv, F, q, W["rules"]["heights"]["path_slope"])
			print("%s: %.1f m open fault, %.2f m median rim to throat, %.3f peak escape grade" %
			 (name, q["length_m"], depth, grade))
	except (ValueError, KeyError) as err:
		return ["open fault: %s" % err]
	return []
