"""Evaluate a cross section through an open rock fault."""

import numpy as np


def station(line):
	points = np.asarray(line, dtype=float)
	lengths = np.linalg.norm(np.diff(points, axis=0), axis=1)
	if not lengths.size or min(lengths) <= 0:
		raise ValueError("rift needs distinct consecutive points")
	return points, np.r_[0., np.cumsum(lengths)]


def point(profile, along):
	axis, s = station(profile["line"])
	return np.array([np.interp(along, s, q) for q in axis.T])


def overlaps(profile, box):
	x, y = zip(*profile["line"])
	w, s, e, n = box
	r = profile["reach_m"]
	return min(x) - r <= e and max(x) + r >= w and min(y) - r <= n and max(y) + r >= s


def half_width(profile, s):

	return profile["half_floor_m"] * (1. + 0.21*np.sin(s/16.) + 0.08*np.sin(s/4.7))


def section(profile, east, north):
	line, chain = station(profile["line"])
	r = profile["reach_m"]
	active = ((east >= min(line[:, 0]) - r) & (east <= max(line[:, 0]) + r) &
	 (north >= min(line[:, 1]) - r) & (north <= max(line[:, 1]) + r))
	row, col = np.nonzero(active)
	x, y = east[row, col].astype(float), north[row, col].astype(float)
	d2 = np.full(x.shape, r*r, dtype=float)
	s = np.zeros_like(x)
	for i, ((a, b), (u, v)) in enumerate(zip(line, line[1:])):
		dx, dy = u-a, v-b
		k = np.flatnonzero((abs(x-a) <= abs(dx)+r) & (abs(y-b) <= abs(dy)+r))
		if not k.size:
			continue
		p, q = x[k]-a, y[k]-b
		t = np.clip((p*dx + q*dy)/(dx*dx + dy*dy), 0., 1.)
		gap = (p-t*dx)**2 + (q-t*dy)**2
		closer = gap < d2[k]
		k = k[closer]
		s[k] = chain[i] + t[closer]*(chain[i+1]-chain[i])
		d2[k] = gap[closer]
	keep = d2 < r*r
	return (row[keep], col[keep]), np.sqrt(d2[keep]), s[keep], chain[-1]


def carve(profile, east, north, heights, scarps, tint=None, parent_cut=None):
	idx, d, s, length = section(profile, east, north)
	if not s.size:
		return
	r = profile["reach_m"]
	half = half_width(profile, s)
	floor = profile["floor_m"] + 0.36*(1.-np.cos(s/12.))
	approach = np.maximum(0., profile["ramp_m"] - np.minimum(s, length-s))
	floor += profile["grade"] * approach
	wall = np.maximum(d-half, 0.) * profile["wall_slope"]
	before = heights[idx].astype(float)

	f = np.clip((r-d)/profile["apron_m"], 0., 1.)
	f = f*f*(3.-2.*f)
	if parent_cut is not None:
		before += f * parent_cut[idx]
	new = before - f * np.maximum(0., before-floor-wall)
	deep = before - new
	heights[idx] = new
	scarps[idx] = np.where(deep > 0., (wall > 0.) & (deep > 0.1), scarps[idx])
	if tint is not None:
		tint[idx] = np.maximum(tint[idx]*(1.-f), np.clip(deep/profile["depth_m"], 0., 1.))


def lay(t):
	for q in t.t.get("fault_cuts", []):
		e, n = q["origin"]
		if "scarp" not in t.masks:
			t.masks["scarp"] = np.zeros_like(t.height)
		carve(q["profile"], t.e + e, t.n + n, t.height, t.masks["scarp"])
