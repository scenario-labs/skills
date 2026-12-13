"""Compute terrain, water and places, check regional constraints and render labeled maps."""
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

import region_map as rm
import region_words as words

ROOT = rm.ROOT
sys.path.append(os.path.join(ROOT, 'Tools', 'worldgen'))
import shore_profile
import shore_fit
import fault_profile
import mount_spine
import spines
import rifts
MAPS = os.path.join(ROOT, 'world')
ATLAS = 'atlas.json'
PANEL = rm.PANEL
INK, PAPER = rm.INK, rm.PAPER
FRESH, FRESH_EDGE = rm.FRESH, rm.FRESH_EDGE
ICE = (212, 230, 238, 255)
FEN = (112, 152, 158)
SNOW = (240, 243, 247)
MIST = (222, 226, 224)
RESOURCE = {'ore': (150, 156, 176), 'wood': (206, 150, 52), 'fibre': (120, 170, 96)}
SWATCH = {'wood': ((70, 112, 62),), 'beach': ((234, 218, 174),), 'cliff': ((104, 100, 96),), 'snow': (SNOW,), 'ice': (ICE[:3],), 'fen': (FEN,),
 'fresh': (FRESH[:3],), 'sea': ((70, 124, 160),), 'mountain': ((132, 130, 134), SNOW), 'mist': (MIST,), 'ember': ((176, 78, 40),), 'wall': ((214, 206, 190),)}

SOURCES = 'sources.json'
RAW = False

def sources_of(map_id):
	path = os.path.join(MAPS, map_id, SOURCES)
	if not os.path.exists(path):
		return {}
	with open(path, encoding='utf-8') as f:
		return json.load(f).get('rivers', {})

SHELVES = 'shelves.json'

def shelves_of(map_id):
	path = os.path.join(MAPS, map_id, SHELVES)
	if not os.path.exists(path):
		return {}
	with open(path, encoding='utf-8') as f:
		return json.load(f).get('steps', {})

def part(map_id, name, raw_ways=False):
	with open(os.path.join(MAPS, map_id, name + '.json'), encoding='utf-8') as f:
		data = json.load(f)
	if name == 'places' and not raw_ways and not RAW:
		import fords
		if os.path.exists(os.path.join(MAPS, map_id, fords.FILE)):
			lines = part(map_id, 'fords')['ways']
			for way in data['ways']['list']:
				fit = lines.get(way.get('id'))
				if fit and way['line'] == fit['original']:
					way['line'] = fit['line']
	if name == 'shape' and not RAW:
		rivers = data.get('water', {}).get('rivers', {})
		for rid, s in sources_of(map_id).items():
			r = rivers.get(rid)
			if s.get('head') and isinstance(r, dict) and [float(v) for v in r['line'][0]] == [float(v) for v in s['from']]:
				r['line'] = [s['head']] + r['line']


				r['cause'] = 'ITS HEAD IS COMPUTED: %s at %s, %g m to the %s of the first point the map writes (%s, written by atlas.py mend). The map\'s words, written for that first point: %s' % (s.get('cause'), s['head'], s.get('moved_m', 0), s.get('to_the'), SOURCES, r.get('cause', '(none)'))
	if name == 'shape':
		rift = rifts.read(sys.modules[__name__], map_id)
		folds = spines.read(sys.modules[__name__], map_id)
		if folds:
			data['relief']['spines'] = folds
		if rift:
			data['relief']['rift'] = rift
		path = os.path.join(MAPS, map_id, shore_fit.FILE)
		if os.path.isfile(path):
			with open(path, encoding='utf-8') as f:
				data['relief']['shore'] = json.load(f)


		blocks = {b['id']: b for b in data.get('relief', {}).get('plateaus', [])}
		for bid, s in shelves_of(map_id).items():
			if bid in blocks and s.get('outline') and blocks[bid]['outline'] == s['from']:
				blocks[bid]['outline'] = [list(p) for p in s['outline']]
	if name == 'shape' and data.get('relief', {}).get('climb'):


		told = climb_of(map_id, data); R = data['relief']
		R['kept_levels'] = R['levels']; R['levels'] = [list(q) for q in told['levels']]; R['climb_laid'] = told['said']
		for b in R.get('plateaus', []):
			if b['id'] in told['tops']:
				b['top_m'] = told['tops'][b['id']]
			if b['id'] in told['lows']:
				b['low_m'] = told['lows'][b['id']]
	return data

CLIMBS = {}

def climb_of(map_id, data):
	R = data['relief']; C = R['climb']; blocks = R.get('plateaus', []); box = part(map_id, 'index')['frame']['box']
	told = json.dumps([data['seed'], data['land'], R['levels'], {k: v for k, v in C.items() if k != 'doc'}, [[b['id'], b['outline'], b.get('rides')] for b in blocks if 'rides' in b or b['id'] == C['foot']], box, world_of(map_id).get('closure')], sort_keys=True)
	key = hashlib.sha1(told.encode('utf-8')).hexdigest()
	if key in CLIMBS:
		return CLIMBS[key]
	g = float(C.get('grid_m', 100)); reach = float(C.get('reach_m', 0.7 * g)); m = float(C.get('cell_m', 10))
	es = np.arange(math.floor(box[0] / g) * g, math.ceil(box[2] / g) * g + g / 2, g); ns = np.arange(math.floor(box[1] / g) * g, math.ceil(box[3] / g) * g + g / 2, g)
	cv = Canvas([es[0] - g - m / 2, ns[0] - g - m / 2, es[-1] + g + m / 2, ns[-1] + g + m / 2], m)
	def low(points, ee, nn):
		num = np.zeros(np.shape(ee), np.float64); den = np.zeros(np.shape(ee), np.float64) + 1e-9
		for e, n, hgt, r in points:
			wgt = 1.0 / (1.0 + ((ee - e) ** 2 + (nn - n) ** 2) / float(r * r)) ** 2
			num += wgt * hgt; den += wgt
		return num / den
	me = land_of(cv, data); land = me['land'] & ~me['isles']
	K = low(R['levels'], cv.ee, cv.nn)
	foot = cv.polygon(next(b['outline'] for b in blocks if b['id'] == C['foot']))
	sd = np.where(foot, -cv.dist(~foot), cv.dist(foot))
	prof = sorted(C['profile']); P = np.interp(sd, [q[0] for q in prof], [q[1] for q in prof])
	S = C['shore']; closing = mountain_of(cv, world_of(map_id))[0]
	dsea = cv.dist(~(land | foot | closing))
	near = 1 - np.clip(sd / float(S['foot_m']), 0, 1) if S.get('foot_m') else np.zeros((cv.H, cv.W), np.float64)
	near = near * near * (3 - 2 * near)
	grade = float(S['grade']) + (float(S.get('flank', S['grade'])) - float(S['grade'])) * near
	hold = K + grade * np.clip(dsea - float(S['band_m']), 0, None)
	T = K + np.clip(np.minimum(P, hold) - K, 0, None)
	pts = [(float(e), float(n)) for n in ns for e in es]
	want = np.array([T[cv.at(p)] for p in pts]); X = np.array(pts)
	wt = 1.0 / (1.0 + ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1) / (reach * reach)) ** 2
	heights = np.linalg.solve(wt / wt.sum(1, keepdims=True), want)
	levels = [[p[0], p[1], round(float(v), 2), reach] for p, v in zip(pts, heights)]
	off = np.abs(low(levels, cv.ee, cv.nn) - T)[land & ~foot]
	band = land & ~foot & (dsea <= float(S['band_m']))


	corners = lambda b: [float(T[cv.at(p)]) for p in b['outline']]
	riders = [b for b in blocks if 'rides' in b]
	tops = {b['id']: round(max(corners(b)) + float(b['rides'].get('over_m', 0)), 1) for b in riders if 'top_of' not in b['rides']}
	tops.update({b['id']: tops[b['rides']['top_of']] for b in riders if 'top_of' in b['rides']})
	lows = {b['id']: round(min(corners(b)) + float(b['rides'].get('low_over_m', 0)), 1) for b in riders if 'dips_to' in b}
	said = {'points': len(levels), 'grid_m': g, 'reach_m': reach, 'off_most_m': round(float(off.max()), 2), 'off_nine_tenths_m': round(float(np.quantile(off, 0.9)), 2),
	 'band_most_m': round(float(T[band].max()), 1) if band.any() else 0.0, 'tops': tops,
	 'rows': [[int(n), round(float(np.median(T[(np.abs(cv.nn - n) < m) & land])), 1)] for n in ns if ((np.abs(cv.nn - n) < m) & land).any()]}
	CLIMBS[key] = {'levels': levels, 'tops': tops, 'lows': lows, 'said': said}
	return CLIMBS[key]

def reference():
	with open(os.path.join(MAPS, ATLAS), encoding='utf-8') as f:
		return json.load(f)['reference']

def world():
	W = part(reference(), 'index')
	for k in ('maps', 'arms', 'passages', 'signs'):
		W[k] = W.get(k, {}).get('list', [])
	W['id'] = reference()
	return W

# ---------------------------------------------------------------- a canvas: a frame of the world at a scale
def lattice(seed, xs, ys):
	a = ((xs[None, :].astype(np.int64) * 73856093) ^ (ys[:, None].astype(np.int64) * 19349663) ^ (int(seed) * 83492791)).astype(np.uint64)
	a ^= a >> np.uint64(33); a *= np.uint64(0xff51afd7ed558ccd); a ^= a >> np.uint64(33); a *= np.uint64(0xc4ceb9fe1a85ec53); a ^= a >> np.uint64(33)
	return (a >> np.uint64(40)).astype(np.float32) / float(1 << 24)

class Canvas:
	def __init__(self, box, m):
		self.box = [float(v) for v in box]; self.m = float(m)
		self.w0, self.s0, self.e0, self.n0 = self.box
		self.W = int(round((self.e0 - self.w0) / self.m)); self.H = int(round((self.n0 - self.s0) / self.m))
		self.E = (self.w0 + (np.arange(self.W) + 0.5) * self.m).astype(np.float32)
		self.N = (self.n0 - (np.arange(self.H) + 0.5) * self.m).astype(np.float32)
		self.ee, self.nn = np.meshgrid(self.E, self.N)
	def px(self, q):
		return ((q[0] - self.w0) / self.m, (self.n0 - q[1]) / self.m)
	def line(self, pts):
		return [self.px(q) for q in pts]
	def w(self, metres, least=1):
		return max(least, int(round(metres / self.m)))
	def noise(self, seed, wavelength):
		def axis(v):
			g = v.astype(np.float64) / wavelength
			i = np.floor(g).astype(np.int64); t = (g - i).astype(np.float32)
			return i, (-0.5 * t ** 3 + t * t - 0.5 * t, 1.5 * t ** 3 - 2.5 * t * t + 1, -1.5 * t ** 3 + 2 * t * t + 0.5 * t, 0.5 * t ** 3 - 0.5 * t * t)
		ix, wx = axis(self.E); iy, wy = axis(self.N)
		xs = np.arange(ix.min() - 1, ix.max() + 3); ys = np.arange(iy.min() - 1, iy.max() + 3)
		T = lattice(seed, xs, ys)
		A = sum(T[:, ix - xs[0] - 1 + k] * wx[k][None, :] for k in range(4))
		return sum(A[iy - ys[0] - 1 + k, :] * wy[k][:, None] for k in range(4)).astype(np.float32)
	def fractal(self, seed, wavelength, octaves=4):
		acc = np.zeros((self.H, self.W), np.float32); tot = 0.0
		for i in range(octaves):
			a = 0.5 ** i
			acc += self.noise(seed + 7 * i, max(4.0, wavelength / 2 ** i)) * a; tot += a
		return acc / tot
	def mask(self, fn):
		im = Image.new('L', (self.W, self.H), 0)
		fn(ImageDraw.Draw(im))
		return np.asarray(im) > 0
	def polygon(self, pts):
		return self.mask(lambda d: d.polygon(self.line(pts), fill=255))
	def blur(self, a, metres):
		return ndi.gaussian_filter(a, metres / self.m)
	def blur_mask(self, mask, metres):
		out = np.zeros(mask.shape, np.float32)
		columns = np.flatnonzero(mask.any(axis=0))
		if columns.size:
			rows = np.flatnonzero(mask.any(axis=1))
			r = int(4.0 * (metres / self.m) + 0.5)
			box = (slice(max(0, rows[0] - r), rows[-1] + r + 1), slice(max(0, columns[0] - r), columns[-1] + r + 1))
			out[box] = self.blur(mask[box].astype(np.float32), metres)
		return out
	def dist(self, mask):
		return (ndi.distance_transform_edt(~mask) * self.m).astype(np.float32)
	def win(self, e, n, reach):
		c0 = int(max(0, math.floor((e - reach - self.w0) / self.m))); c1 = int(min(self.W, math.ceil((e + reach - self.w0) / self.m)))
		r0 = int(max(0, math.floor((self.n0 - n - reach) / self.m))); r1 = int(min(self.H, math.ceil((self.n0 - n + reach) / self.m)))
		return (slice(r0, r1), slice(c0, c1)) if r1 > r0 and c1 > c0 else None
	def box_win(self, w, s, e, n):
		c0 = int(max(0, math.floor((w - self.w0) / self.m))); c1 = int(min(self.W, math.ceil((e - self.w0) / self.m)))
		r0 = int(max(0, math.floor((self.n0 - n) / self.m))); r1 = int(min(self.H, math.ceil((self.n0 - s) / self.m)))
		return (slice(r0, r1), slice(c0, c1)) if r1 > r0 and c1 > c0 else None
	def at(self, q):
		x, y = self.px(q)
		return min(max(int(y), 0), self.H - 1), min(max(int(x), 0), self.W - 1)
	def line_near(self, s, cap):
		es = [q[0] for q in s]; ns = [q[1] for q in s]
		c = self.box_win(min(es) - cap, min(ns) - cap, max(es) + cap, max(ns) + cap)
		if c is None:
			return None, None, None
		im = Image.new('I', (c[1].stop - c[1].start, c[0].stop - c[0].start), 0); d = ImageDraw.Draw(im)
		px = [(x - c[1].start, y - c[0].start) for x, y in self.line(s)]
		for i in range(len(px) - 1):
			d.line([px[i], px[i + 1]], fill=i + 1, width=1)
		a = np.asarray(im)
		if not a.any():
			return None, None, None
		dist, (ri, ci) = ndi.distance_transform_edt(a == 0, return_indices=True)
		return c, np.minimum(dist * self.m, cap).astype(np.float32), a[ri, ci] - 1
	def line_dist(self, pts, cap, n=10):
		s = rm.smooth(pts, n) if len(pts) > 2 else list(pts)
		out = np.full((self.H, self.W), cap, np.float32)
		es = [q[0] for q in s]; ns = [q[1] for q in s]
		c = self.win((min(es) + max(es)) / 2, (min(ns) + max(ns)) / 2, max(max(es) - min(es), max(ns) - min(ns)) / 2 + cap)
		if c is None:
			return out
		h, w = c[0].stop - c[0].start, c[1].stop - c[1].start
		im = Image.new('L', (w, h), 0)
		ImageDraw.Draw(im).line([(x - c[1].start, y - c[0].start) for x, y in self.line(s)], fill=255, width=1)
		out[c] = np.minimum(ndi.distance_transform_edt(np.asarray(im) == 0) * self.m, cap)
		return out

def closed(pts, n=10):
	k = len(pts); out = []
	for i in range(k):
		a, b, e, f = pts[i - 1], pts[i], pts[(i + 1) % k], pts[(i + 2) % k]
		for j in range(n):
			t = j / n
			out.append(tuple(0.5 * ((2 * b[c]) + (-a[c] + e[c]) * t + (2 * a[c] - 5 * b[c] + 4 * e[c] - f[c]) * t * t + (-a[c] + 3 * b[c] - 3 * e[c] + f[c]) * t ** 3) for c in (0, 1)))
	return out

def close_points(pts, every=4.0):
	s = rm.smooth(pts, 10) if len(pts) > 2 else list(pts)
	out = [(float(s[0][0]), float(s[0][1]))]
	for a, b in zip(s, s[1:]):
		n = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / every)))
		out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
	return out

def along(pts, v):
	s = rm.smooth(pts, 10)
	a = np.array([q[0] for q in s]); b = np.array([q[1] for q in s]); o = np.argsort(a)
	return np.interp(v, a[o], b[o]).astype(np.float32)

step = rm.step

# ---------------------------------------------------------------- the land of each region, the mountain
def land_of(cv, shape):
	L = shape['land']; seed = shape['seed']; wp = L['warp_m']
	calm = np.ones((cv.H, cv.W), np.float32)
	for c in L.get('calm', []):
		calm = np.minimum(calm, np.clip(np.hypot(cv.ee - c[0], cv.nn - c[1]) / c[2], 0.08, 1))
	ew = cv.ee + ((cv.fractal(seed + 21, wp['swell_wavelength'], 3) - 0.5) * wp['swell'] + (cv.fractal(seed + 22, wp['teeth_wavelength'], 3) - 0.5) * wp['teeth']) * calm
	nw = cv.nn + ((cv.fractal(seed + 23, wp['swell_wavelength'], 3) - 0.5) * wp['swell'] + (cv.fractal(seed + 24, wp['teeth_wavelength'], 3) - 0.5) * wp['teeth']) * calm
	plain = cv.polygon(closed(L['outline']))
	land = ndi.map_coordinates(plain.astype(np.float32), [(cv.n0 - nw) / cv.m - 0.5, (ew - cv.w0) / cv.m - 0.5], order=1, mode='nearest') > 0.5
	reach = wp['swell'] + wp['teeth']
	def blob(e, n, re, rn):
		c = cv.win(e, n, max(re, rn) + reach)
		if c is None:
			return None, None
		return c, np.hypot((ew[c] - e) / re, (nw[c] - n) / rn) < 1
	for q in L.get('coves', []):
		c, b = blob(*q[:4])
		if c is not None:
			land[c] &= ~b
	for q in L.get('capes', []):
		c, b = blob(*q[:4])
		if c is not None:
			land[c] |= b
	cap = np.full((cv.H, cv.W), 1e6, np.float32)
	isles = np.zeros((cv.H, cv.W), bool)
	for q in L.get('islets', []):
		c, b = blob(q[0], q[1], q[2], q[2])
		if c is not None:
			land[c] |= b; isles[c] |= b
			cap[c] = np.where(ndi.binary_dilation(b, iterations=3), q[3], cap[c])
	for q in L.get('islands', []):
		c, b = blob(*q[:4])
		if c is not None:
			land[c] |= b; isles[c] |= b
			cap[c] = np.where(ndi.binary_dilation(b, iterations=3), q[4], cap[c])
	return dict(land=land, plain=plain, ew=ew, nw=nw, cap=cap, isles=isles)

def mountain_of(cv, W):
	M = W.get('closure', {}).get('mountain')
	if not M:
		return np.zeros((cv.H, cv.W), bool), np.zeros((cv.H, cv.W), np.float32), np.full((cv.H, cv.W), -1e6, np.float32)
	spurs = 1 - np.abs(2 * cv.fractal(M['seed'] + 2, 200, 3) - 1)
	foot = along(M['line'], cv.E)[None, :] + (cv.fractal(M['seed'], 420, 3) - 0.5) * M['wander_m'] - (spurs - 0.6) * M['spurs_m']
	base = ndi.gaussian_filter1d(np.interp(cv.E, [q[0] for q in M['line']], [q[2] for q in M['line']]).astype(np.float32), 60 / cv.m)[None, :]
	up = cv.nn - foot
	if not (up > -200).any():
		return np.zeros((cv.H, cv.W), bool), np.zeros((cv.H, cv.W), np.float32), up
	inside = up > 0
	for q in M.get('inlets', []):
		c = cv.win(q[0], q[1], max(q[2], q[3]) * 1.3)
		if c is not None:
			inside[c] &= np.hypot((cv.ee[c] - q[0]) / q[2], (cv.nn[c] - q[1]) / q[3]) * (1 + 0.5 * (cv.fractal(M['seed'] + 3, 90, 3)[c] - 0.5)) > 1
	ridged = 1 - np.abs(2 * cv.fractal(M['seed'] + 5, 260, 4) - 1)
	inn = np.clip(up, 0, None)
	h = base + inn * M['rise'] * np.clip(inn / 260.0, 0.3, 1) * (0.7 + 0.6 * cv.fractal(M['seed'] + 9, 340, 3)) + (ridged - 0.55) * M['ridges_m'] * np.clip(inn / 220.0, 0, 1)
	return inside, h.astype(np.float32), up

def dsea_of(cv, sea):
	return cv.dist(sea) if sea.any() else np.full((cv.H, cv.W), 1e4, np.float32)

def neighbours(cv, W, mid):
	out = {}
	for entry in W['maps']:
		j = entry['id']
		shape = part(j, 'shape')
		es = [q[0] for q in shape['land']['outline']] + [q[0] for q in shape['land'].get('islands', [])]
		ns = [q[1] for q in shape['land']['outline']] + [q[1] for q in shape['land'].get('islands', [])]
		if max(es) + 300 < cv.w0 or min(es) - 300 > cv.e0 or max(ns) + 300 < cv.s0 or min(ns) - 300 > cv.n0:
			continue
		got = land_of(cv, shape)
		out[j] = got if j == mid else got['land']
	return out

# ---------------------------------------------------------------- the model of a draft
def plateau_edge(cv, b, lobes, teeth, cracks, trodden):
	es = [q[0] for q in b['outline']]; ns = [q[1] for q in b['outline']]
	pad = 2 * (b.get('lobes_m', 36) + b.get('teeth_m', 12)) + 280
	c = cv.box_win(min(es) - pad, min(ns) - pad, max(es) + pad, max(ns) + pad)
	if c is None:
		return None, None
	im = Image.new('L', (c[1].stop - c[1].start, c[0].stop - c[0].start), 0)
	ImageDraw.Draw(im).polygon([(x - c[1].start, y - c[0].start) for x, y in cv.line(b['outline'])], fill=255)
	inside = np.asarray(im) > 0
	sd = (ndi.distance_transform_edt(inside) - ndi.distance_transform_edt(~inside)) * cv.m
	inside = sd + 2 * lobes[c] * b.get('lobes_m', 36) + 2 * teeth[c] * b.get('teeth_m', 12) > 0
	if not inside.any():
		return None, None
	if b.get('gully_m', 60):
		d, (ri, ci) = ndi.distance_transform_edt(inside, return_indices=True)
		inside &= d * cv.m > b.get('gully_m', 60) * step((cracks[c][ri, ci] - 0.60) / 0.14) * trodden[c]
	return c, ((ndi.distance_transform_edt(inside) - ndi.distance_transform_edt(~inside)) * cv.m).astype(np.float32)

def ramps_of(cv, b, c, sd, ways):
	gy, gx = np.gradient(ndi.gaussian_filter(sd, 5.0 / cv.m)); out = []
	for q in b.get('ramps', []):
		x, y = cv.px(q); r_ = min(max(int(y) - c[0].start, 0), sd.shape[0] - 1); c_ = min(max(int(x) - c[1].start, 0), sd.shape[1] - 1)
		n = math.hypot(gx[r_, c_], gy[r_, c_]) or 1.0
		out.append([q[0], q[1], (gx[r_, c_] / n, -gy[r_, c_] / n), q[2] if len(q) > 2 else b.get('ramp_half_m', 18)])
	for s in ways:
		before = None; off = None
		for q in s:
			x, y = cv.px(q); r_ = int(y) - c[0].start; c_ = int(x) - c[1].start
			if not (0 <= r_ < sd.shape[0] and 0 <= c_ < sd.shape[1]):
				before = None
				continue
			now = bool(sd[r_, c_] > 0)
			if before is not None and now != before:
				if off is None:
					im = Image.new('L', (sd.shape[1], sd.shape[0]), 0)
					ImageDraw.Draw(im).line([(x_ - c[1].start, y_ - c[0].start) for x_, y_ in cv.line(s)], fill=255, width=1)
					off = (ndi.distance_transform_edt(np.asarray(im) == 0) * cv.m).astype(np.float32)
				out.append([q[0], q[1], off, b.get('ramp_half_m', 18)])
			before = now
	return out

def level_field(cv, levels):
	from concurrent.futures import ThreadPoolExecutor


	terms = [((cv.E - e) ** 2, (cv.N - n) ** 2, h, float(r * r)) for e, n, h, r in levels]
	out = np.empty((cv.H, cv.W), np.float32)
	rows = max(1, 160000 // cv.W)
	def blend(i):
		s = slice(i, i + rows)
		num = out[s]
		num.fill(0)
		den = np.full_like(num, 1.e-9)
		w = np.empty_like(num)
		for x2, y2, h, r2 in terms:
			np.add(x2, y2[s, None], out=w)
			w /= r2
			w += 1.0
			np.square(w, out=w)
			np.reciprocal(w, out=w)
			den += w
			w *= h
			num += w
		num /= den
	starts = range(0, cv.H, rows)
	if out.size * len(terms) >= 50000000 and len(starts) > 1:
		with ThreadPoolExecutor(max_workers=min(6, len(starts))) as workers:
			list(workers.map(blend, starts))
	else:
		for i in starts:
			blend(i)
	return out

def fields(cv, W, mid, raw_ways=False, survey=False):
	zeros = lambda t=np.float32: np.zeros((cv.H, cv.W), t)
	f1, f2, f3 = cv.fractal(3, 260, 4), cv.fractal(9, 96, 3), cv.fractal(5, 70, 3)
	grain = (cv.fractal(13, 64, 4) - 0.5) * 6
	lands = neighbours(cv, W, mid) if mid else {}
	order = [e['id'] for e in W['maps']]
	mount_land, mount_h, mount_in = mountain_of(cv, W)
	F = dict(f1=f1, f2=f2, f3=f3)
	if mid is None:
		own = zeros(bool); far = zeros(bool); others = {}
	else:
		me = lands[mid]; own = me['land'].copy(); others = {}
		for j in order:
			if j == mid or j not in lands:
				continue
			if order.index(j) < order.index(mid):
				own &= ~lands[j]
			others[j] = lands[j]
		far = zeros(bool)
		for j in others:
			far |= others[j] & ~own
	fog = zeros(bool)
	for q in W.get('closure', {}).get('fog', []):
		c = cv.win(q['at'][0], q['at'][1], max(q['spread']) * 1.6)
		if c is not None:
			fog[c] |= np.hypot((cv.ee[c] - q['at'][0]) / q['spread'][0], (cv.nn[c] - q['at'][1]) / q['spread'][1]) * (1 + 0.7 * (cv.fractal(71, 150, 3)[c] - 0.5)) < 1
	far |= fog & ~own
	mountain = mount_land & ~own & ~far
	land_any = own | far | mountain
	sea = ~land_any
	dsea = cv.dist(land_any)
	dland = np.where(own, dsea_of(cv, sea), 0).astype(np.float32) if own.any() else zeros()
	dfar_in = cv.dist(~far) if far.any() else zeros()
	h = zeros(); mount_up = zeros(); beach = zeros(); fresh = zeros(bool); ice = zeros(bool); town = zeros(bool); wood = zeros()
	cwt = {}; pools = zeros(bool); snow = zeros(); cut = zeros(); shape = places = None; falls = {}
	if mid:
		shape = part(mid, 'shape'); places = part(mid, 'places', raw_ways)
		seed = shape['seed']; R = shape['relief']

		roll = (f1 - 0.5) * R.get('roll_m', 3) + grain * R.get('roll_m', 3) / 12.0
		base = level_field(cv, R['levels']) + roll
		h = base.copy()
		profile = R.get('shore', {}).get('profile')
		if profile:
			coastal = shore_profile.weight(profile, cv.ee, cv.nn)


		ways_ = [close_points(x['line']) for x in places['ways']['list']]
		wayd = cv.dist(cv.mask(lambda d: [d.line(cv.line(s), fill=255, width=1) for s in ways_])) if ways_ else zeros() + 1e4
		trodden = np.clip(wayd / 50.0 - 0.5, 0, 1)
		face = zeros(); tops = zeros(bool); climbed = {}; gentle = {}; stands = {}; ramps_at = {}; block = np.full((cv.H, cv.W), -1, np.int16)
		lobes = cv.fractal(seed + 43, 260, 2) - 0.5; teeth = cv.fractal(seed + 44, 64, 3) - 0.5
		cracks = 1 - np.abs(2 * cv.fractal(seed + 45, 230, 2) - 1)
		for i_, b in enumerate(R.get('plateaus', [])):
			c, sd = plateau_edge(cv, b, lobes, teeth, cracks, trodden)
			if c is None:
				continue
			run = float(b.get('run_m', 8)); top = b['top_m'] + roll[c] * b.get('top_roll', 0.5)
			if 'low_m' in b:
				a = math.radians(b['dips_to']); along_ = cv.ee[c] * math.sin(a) + cv.nn[c] * math.cos(a)
				ends = along_[(sd > 0) & own[c]] if ((sd > 0) & own[c]).any() else along_
				top = top - (b['top_m'] - b['low_m']) * np.clip((along_ - float(ends.min())) / max(float(ends.max() - ends.min()), 1.0), 0, 1)
			if profile and not b.get('sunk'):
				top = shore_profile.fold(top, profile, coastal[c])
			soft = np.full(sd.shape, run, np.float32)
			ramps = ramps_of(cv, b, c, sd, ways_)
			for e, n, way, half in ramps:
				r_, c_ = cv.at((e, n))
				here = float(top[min(max(r_ - c[0].start, 0), sd.shape[0] - 1), min(max(c_ - c[1].start, 0), sd.shape[1] - 1)])
				length = min(max(abs(here - float(h[r_, c_])) / b.get('ramp_slope', 0.3), run), b.get('ramp_most_m', 130))
				de = cv.ee[c] - e; dn = cv.nn[c] - n
				if not isinstance(way, tuple):
					across = way; near = np.hypot(de, dn) < 1.6 * length
				else:
					across = np.abs(de * way[1] - dn * way[0]); near = np.abs(de * way[0] + dn * way[1]) < 1.6 * length
				soft = np.maximum(soft, run + (length - run) * step(1.6 - across / half) * near)
			rise = step(sd / soft + np.where(soft > run, 0.25, 0.5))
			was = h[c].copy()
			if b.get('sunk'):
				h[c] = np.minimum(h[c], h[c] * (1 - rise) + top * rise)
			else:
				k = np.where(sd > -0.5 * soft, 0.1 + 0.9 * rise, 0.1 * np.clip(1 + (sd + 0.5 * soft) / b.get('talus_m', 14), 0, 1) ** 2)
				h[c] = np.maximum(h[c], h[c] * (1 - k) + top * k)
			drop = ((was - top) if b.get('sunk') else (top - was)) > 2.5
			meets = (np.abs(top - was) <= 2.5) | (drop == 0 if 'low_m' in b else False)
			gentle[b['id']] = float(((np.abs(sd) < run) & meets & own[c] & (dland[c] > 20)).sum()) * cv.m * cv.m / (2 * run)
			band = (np.abs(sd) < run) & own[c] & (dland[c] > 60)
			over_ = ((was - top) if b.get('sunk') else (top - was))[band]
			stands[b['id']] = (float(np.median(over_)), float(np.quantile(over_, 0.9))) if band.sum() >= 20 else (0.0, 0.0)
			ramps_at[b['id']] = [[float(q[0]), float(q[1])] for q in ramps]
			climbed[b['id']] = len(ramps) + (1 if gentle[b['id']] >= 40 else 0)
			face[c] = np.maximum(face[c], ((rise > 0.04) & (rise < 0.96) & (soft < 1.6 * run) & drop).astype(np.float32))
			mine = (sd > 0.5 * run) & (np.abs(h[c] - was) > 1.0)
			block[c] = np.where(mine, i_, block[c])
			if not b.get('sunk'):
				tops[c] |= mine

		gully = 1 - np.abs(2 * cv.fractal(seed + 33, 110, 4) - 1)
		turn_noise = ridge_noise = None
		for q in R.get('mounts', []):
			c = cv.win(q['centre'][0], q['centre'][1], max(q['half_east'], q['half_north']) * 1.6)
			if c is None:
				continue
			if turn_noise is None:
				turn_noise = cv.fractal(seed + 30, 300, 2)
				ridge_noise = cv.fractal(seed + 31, 90, 3)
			dx, dy = cv.ee[c] - q['centre'][0], cv.nn[c] - q['centre'][1]
			spine = R.get('spines', {}).get('beds', {}).get(q['id'])
			if spine:
				dx, dy = mount_spine.warp(dx, dy, spine)
			th = np.arctan2(dy, dx) + (turn_noise[c] - 0.5) * 1.1
			ridge = 1 + 0.13 * np.sin(3 * th + q.get('turn', 0.4)) + 0.10 * np.sin(4 * th + 2.1) + 0.07 * np.sin(7 * th + 1.0) + (ridge_noise[c] - 0.5) * 0.30
			up = np.clip(1 - np.hypot(dx / q['half_east'], dy / q['half_north']) / ridge, 0, 1).astype(np.float32)
			h[c] += q['height_m'] * up ** q.get('power', 1.35) + np.clip(up * 3, 0, 1) * (gully[c] - 0.6) * q['height_m'] * 0.12
			mount_up[c] = np.maximum(mount_up[c], up * min(1.0, q['height_m'] / 140.0))
		del turn_noise, ridge_noise


		rivers = shape['water'].get('rivers', {}); wet = zeros() + 1e4
		def lake_of(q):
			return max([lk['level_m'] for lk in shape['water'].get('lakes', []) if 'level_m' in lk and any(math.hypot((q[0] - e) / re, (q[1] - n) / rn) < 1.15 for e, n, re, rn in lk['lobes'])] or [None], key=lambda v: -1e9 if v is None else v)
		for rid, r in rivers.items():
			s = close_points(r['line'])
			half = r.get('valley_half_m', r['width_m']); cap = half + 110.0
			c, d, rank = cv.line_near(s, cap)
			if c is None:
				continue
			cells = [cv.at(q) for q in s]
			bed = np.minimum.accumulate(np.array([h[q] for q in cells], np.float64))
			if not r.get('goes_on_in') and not r.get('falls_to_sea') and (sea[cells[-1]] or (own[cells[-1]] and dland[cells[-1]] < 40)):
				bed[-1] = min(bed[-1], 0.6)
			back = r.get('fall_slope', 0.5)
			for i in range(len(s) - 2, -1, -1):
				bed[i] = min(bed[i], bed[i + 1] + back * math.hypot(s[i + 1][0] - s[i][0], s[i + 1][1] - s[i][1]))
			floor = bed - r.get('valley_m', 2.0)
			if wet[cells[-1]] < 1e4:
				floor = np.maximum(floor, float(wet[cells[-1]]))
			if lake_of(s[-1]) is not None:
				floor = np.maximum(floor, lake_of(s[-1]))
			floor = floor[np.clip(rank, 0, len(s) - 1)].astype(np.float32)
			wall = 0.3 + (r.get('wall_slope', 2.2) - 0.3) * np.clip(np.maximum(wayd[c] / 30.0 - 0.3, d / 30.0 - 1.0), 0, 1)
			h[c] = np.where(d < cap, np.minimum(h[c], floor + np.clip(d - half, 0, None) * wall), h[c])
			falls[rid] = [[int(s[i][0]), int(s[i][1]), round(float(bed[i - 3] - bed[i + 3]), 1)] for i in range(3, len(s) - 3, 6) if bed[i - 3] - bed[i + 3] > 8]
			wet[c] = np.where(d < half + 2, np.minimum(wet[c], floor), wet[c])
		rift = R.get('rift') if not survey else None
		parent_cut = None
		for i, q in enumerate([] if survey else R.get('fissures', [])):
			d = cv.line_dist(q['line'], 60)
			k = np.exp(-(d / q.get('half_m', 9)) ** 2) * np.clip(wayd / 14.0 - 0.4, 0, 1)
			h -= q.get('depth_m', 25) * k; cut = np.maximum(cut, k)
			if rift and i == rift['parent']:
				parent_cut = q.get('depth_m', 25) * k
		if rift:
			fault_profile.carve(rift, cv.ee, cv.nn, h, face, cut, parent_cut)
		for q in shape['water'].get('lakes', []):
			m_ = zeros(bool)
			for e, n, re, rn in q['lobes']:
				c = cv.win(e, n, max(re, rn) * 1.4)
				if c is None:
					continue
				a = np.arctan2(cv.nn[c] - n, cv.ee[c] - e)
				wob = 1 + 0.10 * np.sin(3 * a + 0.6 + e * 0.01) + 0.07 * np.sin(5 * a + 1.0 + n * 0.01)
				m_[c] |= np.hypot((cv.ee[c] - e) / re, (cv.nn[c] - n) / rn) < wob
			for e, n, r_ in q.get('isles', []):
				c = cv.win(e, n, r_ * 1.5)
				if c is not None:
					m_[c] &= np.hypot(cv.ee[c] - e, cv.nn[c] - n) * (1 + 0.4 * (f3[c] - 0.5)) > r_
			m_ &= own
			if not m_.any():
				continue
			k = np.clip(cv.blur_mask(m_, 14) * 1.6, 0, 1)
			level = q['level_m'] if 'level_m' in q else float(np.median(h[m_]))
			if q.get('sill') and 'level_m' not in q:


				level = float(h[m_ & ~ndi.binary_erosion(m_, iterations=2)].min())
			h = np.where(m_, level, h * (1 - k) + level * k)
			fresh |= m_
			if q.get('ice'):
				ice |= m_
		for q in shape['water'].get('pools', []):
			c = cv.win(q[0], q[1], q[2] * 1.5)
			if c is not None:
				fresh[c] |= (np.hypot(cv.ee[c] - q[0], cv.nn[c] - q[1]) < q[2]) & own[c]

		for t in places['towns'].values():
			if not isinstance(t, dict):
				continue
			w0, s0, e0, n0 = t['ring']
			ring = (cv.ee >= w0) & (cv.ee <= e0) & (cv.nn >= s0) & (cv.nn <= n0)
			p0, q0, p1, q1 = t['plot']
			kt = np.clip(cv.blur(((cv.ee >= p0 - 10) & (cv.ee <= p1 + 10) & (cv.nn >= q0 - 10) & (cv.nn <= q1 + 10)).astype(np.float32), 30) * 1.15, 0, 1)
			if ring.any():
				kt = np.where(block == int(block[cv.at(((w0 + e0) / 2.0, (s0 + n0) / 2.0))]), kt, 0)
				h = h * (1 - kt) + float(np.median(h[ring])) * kt
			town |= ring

		if R.get('spines', {}).get('closing'):
			mount_h = spines.closure(cv, mount_h, mount_in, R['spines']['closing'])
		h = np.where(mount_land, np.maximum(h, mount_h), h)

		shore = zeros() + R.get('shore_m', 15)
		for q in R.get('low_shores', []):
			shore = np.maximum(shore, q[3] * np.exp(-((cv.ee - q[0]) ** 2 + (cv.nn - q[1]) ** 2) / float(q[2] * q[2])))
		low = shore > 40
		coves = shape['land'].get('coves', [])

		strands = shape['land'].get('strands', {})
		rise = zeros() + 0.10
		for i in shape['land'].get('strand_coves', []):
			e, n, re, rn = coves[i][:4]; strand = strands.get(str(i), {})
			c = cv.win(e, n, max(re, rn) * 1.6 + 60)
			if c is not None:
				rn_ = np.hypot((me['ew'][c] - e) / re, (me['nw'][c] - n) / rn)
				beach[c] = np.where((rn_ < 1.5) & (dland[c] < float(strand.get('width_m', 24)) + 10 * f2[c]), 3.0, beach[c])
				rise[c] = np.where(rn_ < 1.5, float(strand.get('slope', 0.10)), rise[c])
				shore[c] = np.where(rn_ < 1.7, 60, shore[c])
		beach = np.where(low & (dland < R.get('strand_m', 14) + 12 * f2) & own, 3.0, beach)
		ramp = np.clip(dland / shore, 0.02, 1) ** np.where(shore > 40, 0.9, 0.55)
		up = np.clip(h - base, 0, None)
		h = np.where(own, (h - up) * ramp + up * np.clip(dland / R.get('sea_face_m', 9), 0.02, 1) ** 0.5, h)
		h = np.where(own & (beach > 0), np.minimum(h, 0.5 + rise * dland), h)
		h = np.where(own, np.maximum(np.minimum(h, me['cap'] * np.clip(dland / 6.0, 0.2, 1)), 0.4), h)

		cl = shape['countries']['list']; names = list(cl)
		lab = np.zeros((cv.H, cv.W), np.int16); best = np.full((cv.H, cv.W), 1e12, np.float32)
		for i, c_ in enumerate(names):
			for q in cl[c_]['seeds']:
				dd = (cv.ee - q[0]) ** 2 + (cv.nn - q[1]) ** 2
				lab = np.where(dd < best, i, lab); best = np.minimum(dd, best)
		cwt = {c_: cv.blur_mask(lab == i, shape['countries'].get('blend_m', 70)) for i, c_ in enumerate(names)}

		for c_ in names:
			if 'snow_from_m' in cl[c_]:
				snow += cwt[c_] * np.clip((h - cl[c_]['snow_from_m']) / 45.0 + (f2 - 0.5) * 1.6, 0, 1)
			if cl[c_].get('pools'):
				p = cv.fractal(seed + 91, 120, 4); braid = np.abs(2 * cv.fractal(seed + 93, 150, 3) - 1)
				q_ = float(np.quantile(p[::6, ::6], 1 - cl[c_]['pools']))
				pools |= (cwt[c_] > 0.5) & ((p > q_) | (braid < 0.05 + 0.10 * cl[c_]['pools'])) & (h < cl[c_].get('pools_under_m', 14))
		keep = cv.mask(lambda d: ([d.line(cv.line(s), fill=255, width=cv.w(16, 3)) for s in ways_],
		 [d.rectangle(cv.px((t['plot'][0], t['plot'][3])) + cv.px((t['plot'][2], t['plot'][1])), fill=255) for t in places['towns'].values() if isinstance(t, dict)],
		 [d.ellipse(cv.px((s['at'][0] - 26, s['at'][1] + 26)) + cv.px((s['at'][0] + 26, s['at'][1] - 26)), fill=255) for s in places['signs']['list']]))
		pools &= own & ~keep & ~fresh & (dland > 8) & (mount_up < 0.05)

		gy, gx = np.gradient(cv.blur(h, 1.6)); slope = np.hypot(gx, gy) / cv.m
		wd = places['woods']
		habitat = wd.get('habitat')
		disks = [s['disk'] for s in habitat['patches']] if habitat else wd['blobs']
		wm = cv.mask(lambda d: ([d.ellipse(cv.px((b[0] - b[2], b[1] + b[2])) + cv.px((b[0] + b[2], b[1] - b[2])), fill=255) for b in disks],
		 [d.line(cv.line(rm.smooth(rivers[rid]['line'])), fill=255, width=cv.w(2 * reach), joint='curve') for rid, reach in wd.get('river_reach_m', {}).items()]))
		rag = cv.fractal(seed + 41, 130, 5) - 0.5
		wsoft = cv.blur(wm.astype(np.float32), 26) * 1.25 + rag * 2.0
		for c_ in names:
			if cl[c_].get('forest'):
				wsoft = np.maximum(wsoft, cwt[c_] * 1.1 * np.clip((cv.fractal(seed + 51, 180, 4) - (1 - cl[c_]['forest'])) * 6, 0, 1))
		wsoft = np.maximum(wsoft, cv.blur(me['isles'].astype(np.float32), 8) * 1.4 * (dland > 14) + rag)
		clear = cv.mask(lambda d: ([d.line(cv.line(s), fill=255, width=cv.w(11, 2)) for s in ways_],
		 [d.rectangle(cv.px((t['plot'][0] + 20, t['plot'][3] - 20)) + cv.px((t['plot'][2] - 20, t['plot'][1] + 20)), fill=255) for t in places['towns'].values() if isinstance(t, dict)],
		 [d.ellipse(cv.px((c_[0] - c_[2], c_[1] + c_[2])) + cv.px((c_[0] + c_[2], c_[1] - c_[2])), fill=255) for c_ in wd.get('clearings', [])]))


		dens = zeros()
		for s_ in wd.get('stands', []):
			dens = np.maximum(dens, ((cv.blur_mask(cv.polygon(s_['outline']), 14) * 1.25 + rag * 0.9) > 0.5) * np.float32(wd['densities'][s_['density']]))
		if wd.get('stands'):
			wsoft = (dens > 0).astype(np.float32)
		wood = ((wsoft > 0.5) & ~clear & (mount_up < 0.24) & ~fresh & ~pools & (slope < 0.6) & (dland > 12) & (snow < 0.55) & (cut < 0.2) & own & ~(mount_land & (mount_in > 30)) & (h < wd.get('tree_line_m', 1e9))).astype(np.float32)
		if habitat:
			import atlas_habitats as habitats
			habitats.validate(wd, shape)
			F['habitat'], F['habitat_cells'] = habitats.classify(cv, habitat, wood > 0, lab, names, R['plateaus'],
			 block, (beach > 0) | (face > 0) | town)
			wood = (F['habitat'] == habitats.CODES['canopy']).astype(np.float32)
		F['wood_density'] = wood * np.where(dens > 0, dens, 1.0).astype(np.float32)
		F.update(face=face, falls=falls, tops=tops, climbed=climbed, gentle=gentle, stands=stands, block=block, ramps=ramps_at)

	h = np.where(mountain, mount_h * np.clip(cv.dist(~(mountain | own)) / 15.0, 0.05, 1) ** 0.5 if mountain.any() else h, h)
	h = np.where(far, (46 + (f1 - 0.5) * 24) * np.clip(dfar_in / 16.0, 0.03, 1) ** 0.6, h)
	h = np.where(sea, -np.minimum(dsea * 0.06 + 0.5, 40), h)
	F.update(h=h, own=own, far=far, mountain=mountain, sea=sea, dsea=dsea, dland=dland, dfar_in=dfar_in, mount=mount_up, mount_in=mount_in, mount_land=mount_land,
	 beach=beach, fresh=fresh, ice=ice, town=town, wood=wood, cwt=cwt, pools=pools, snow=snow, cut=cut, others=others, shape=shape, places=places, lands=lands)
	return F

# ---------------------------------------------------------------- the painter
def lerp(a, b, t):
	return np.asarray(a, np.float32) * (1 - t[..., None]) + np.asarray(b, np.float32) * t[..., None]

def sea_colour(cv, W, dsea, tone):
	shape3 = (cv.H, cv.W, 3)
	col = lerp(np.broadcast_to(np.asarray((132, 190, 204), np.float32), shape3), np.broadcast_to(np.asarray((38, 84, 130), np.float32), shape3), np.clip(dsea / 300.0, 0, 1) ** 0.6)
	for a in W['arms']:
		k = np.clip(1.25 - cv.line_dist(a['line'], a['reach_m'] * 1.3) / a['reach_m'], 0, 1)
		if k.any():
			armcol = lerp(np.broadcast_to(np.asarray(a['shallow'], np.float32), shape3), np.broadcast_to(np.asarray(a['deep'], np.float32), shape3), np.clip(dsea / 110.0, 0, 1) ** 0.7)
			col = lerp(col, armcol, k)
	col = col * (0.97 + 0.06 * tone)[..., None]
	return np.where((dsea < 3.2 * max(1.0, cv.m))[..., None], np.asarray((234, 244, 244), np.float32), col)

def snow_highlights(rgb, snow, max_light):
	sel = snow > 0
	if not sel.any():
		return
	pixels = rgb[sel]
	peak = pixels.max(axis=1)


	shoulder = 210.0
	slope = (252.0 - shoulder) / (255.0 * max_light - shoulder)
	cut = np.maximum(peak - shoulder, 0) * (1.0 - slope) * np.minimum(2 * snow[sel], 1)
	rgb[sel] = pixels * (1 - cut / np.maximum(peak, 1))[:, None]

def paint(cv, W, F):
	h, own, sea, far, mountain = F['h'], F['own'], F['sea'], F['far'], F['mountain']
	shape3 = (cv.H, cv.W, 3)
	gy, gx = np.gradient(cv.blur(h, 1.4)); gx /= cv.m; gy /= cv.m
	slope = np.hypot(gx, gy)
	tone = cv.fractal(61, 180, 3); fine = cv.fractal(63, 28, 3)
	shade_of = (0.92 + 0.12 * tone + 0.06 * (fine - 0.5))[..., None]
	canopy = cv.noise(77, 7); clumps = cv.noise(79, 15)
	rgb = np.zeros(shape3, np.float32)
	snow = np.zeros((cv.H, cv.W), np.float32)
	if F['cwt']:
		cl = F['shape']['countries']['list']
		tot = sum(F['cwt'].values()) + 1e-6
		cw_ = {c: w / tot for c, w in F['cwt'].items()}
		def blend(k):
			out = np.zeros(shape3, np.float32)
			for c, w in cw_.items():
				out += np.asarray(cl[c]['palette'][k], np.float32) * w[..., None]
			return out
		wt = {}
		for k, f in (('heath', F['f2']), ('rock', F['f3'])):
			acc = np.zeros((cv.H, cv.W), np.float32)
			for c in cw_:
				q = float(np.quantile(f[::8, ::8], 1 - cl[c][k]))
				acc += cw_[c] * np.clip((f - q) * 14 + 0.5, 0, 1.4)
			wt[k] = acc
		wt['heath'] *= 1 - 0.75 * cv.blur(F['tops'].astype(np.float32), 6.0)
		wt['rock'] = np.maximum(np.maximum(np.maximum(wt['rock'], np.clip((slope - 0.42) * 5, 0, 2)), F['face'] * 1.6), np.clip((F['mount'] - 0.30) * 6 + (F['f3'] - 0.5) * 2.2, 0, 2))
		stack = np.stack([np.full((cv.H, cv.W), 0.62, np.float32), cv.blur(wt['heath'], 5.0), cv.blur(wt['rock'], 5.0), cv.blur(F['beach'], 5.0)])
		idx = np.argmax(stack, axis=0)
		span = F['shape']['relief'].get('palette_span_m', [30, 120])
		level = np.clip((h - span[0]) / float(span[1] - span[0]), 0, 1)
		rgb = lerp(blend(0), blend(1), level) * shade_of * (0.82 + 0.4 * level)[..., None]
		rgb = np.where((idx == 1)[..., None], blend(2) * shade_of, rgb)
		rock = blend(3) * (0.95 + 0.1 * fine)[..., None]
		rgb = np.where((idx == 2)[..., None], rock, rgb)
		rgb = np.where((idx == 3)[..., None], np.asarray(F['shape']['relief'].get('strand_colour', (234, 218, 174)), np.float32), rgb)

		sn = np.clip(F['snow'] * 1.25 - np.clip((slope - 0.5) * 2.5, 0, 1), 0, 1) * (0.86 + 0.14 * fine)
		rgb = lerp(rgb, np.broadcast_to(np.asarray(SNOW, np.float32), shape3), sn)

		rgb = np.where(F['pools'][..., None], np.asarray(FEN, np.float32) * (0.9 + 0.2 * tone)[..., None], rgb)
		wsoft = cv.blur(F['wood'], 2.5) > 0.42
		thin = (F['wood_density'] > 0) & (F['wood_density'] < 0.99) if 'wood_density' in F else None
		if thin is not None and thin.any():
			clump = cv.fractal(89, 26, 3)
			wsoft &= ~thin | (clump > np.quantile(clump[::4, ::4], 0.58))
		second = np.zeros(shape3, np.float32)
		for c, w in cw_.items():
			second += np.asarray(cl[c].get('wood2', cl[c]['palette'][4]), np.float32) * w[..., None]
		wcol = lerp(blend(4), second, np.clip((cv.fractal(83, 22, 3) - 0.5) * 7, 0, 1)) * (0.80 + 0.30 * canopy + 0.16 * clumps)[..., None]
		rgb = np.where((wsoft & own & ~F['town'])[..., None], wcol, rgb)
		if 'habitat' in F:
			import atlas_habitats as habitats

			brush = F['habitat'] == habitats.CODES['thicket']
			dead = F['habitat'] == habitats.CODES['snags']
			rgb = lerp(rgb, wcol, (0.50 * brush).astype(np.float32))
			rgb = np.where((dead & (clumps > 0.56))[..., None], blend(4) * shade_of, rgb)
		cliff = ndi.binary_opening(own & (slope > 0.80 + 0.75 * np.clip(F['mount'] * 4, 0, 1)), iterations=1) | (own & (F['face'] > 0) & (slope > 0.5))
		rgb = np.where(cliff[..., None], blend(3) * 0.66 * (0.9 + 0.2 * canopy)[..., None], rgb)
		ember = np.asarray(F['shape']['relief'].get('fissure_colour', (30, 26, 28)), np.float32)
		rgb = lerp(rgb, np.broadcast_to(ember, shape3), np.clip(F['cut'] * 1.6, 0, 1))
		rgb = np.where(F['town'][..., None], np.asarray((226, 206, 172), np.float32), rgb)

		snow = sn * (1 - np.clip(F['cut'] * 1.6, 0, 1))
		snow[F['pools'] | (wsoft & own) | cliff | F['town']] = 0

	if mountain.any() or (F['mount_land'] & own).any():
		M = W['closure']['mountain']
		mrock = np.asarray((132, 130, 134), np.float32) * (0.9 + 0.2 * fine)[..., None] * shade_of
		msnow = np.clip((h - M['snow_from_m']) / 60.0 + (F['f2'] - 0.5) * 1.4, 0, 1) * np.clip(1.3 - np.clip((slope - 0.8) * 2.0, 0, 1), 0, 1)
		mcol = lerp(mrock, np.broadcast_to(np.asarray(SNOW, np.float32), shape3), np.clip(msnow, 0, 1))
		deep = np.clip(F['mount_in'] / 120.0, 0, 1) * F['mount_land']
		rgb = np.where(mountain[..., None], mcol, lerp(rgb, mcol, deep * own))
		snow += (msnow - snow) * np.where(mountain, 1.0, deep * own)

	for j, m_ in F['others'].items():
		tone_ = next(e.get('tone', (150, 160, 140)) for e in W['maps'] if e['id'] == j)
		rgb = np.where((m_ & far)[..., None], np.asarray(tone_, np.float32) * (0.94 + 0.12 * tone)[..., None], rgb)
	left = far.copy()
	for m_ in F['others'].values():
		left &= ~m_
	rgb = np.where(left[..., None], np.asarray((176, 170, 160), np.float32) * (0.94 + 0.12 * tone)[..., None], rgb)
	rgb = np.where((far & (slope > 0.8))[..., None], rgb * 0.7, rgb)
	rgb = np.asarray(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9)), np.float32)

	z = 1.7
	nrm = np.sqrt((gx * z) ** 2 + (gy * z) ** 2 + 1)
	flat = 1.25 / math.sqrt(2 + 1.25 ** 2)
	shade = np.clip((gx * z + gy * z + 1.25) / nrm / math.sqrt(2 + 1.25 ** 2), 0, 1)
	max_light = 1.36
	lit = np.clip(1.0 + (shade - flat) * 1.5, 0.5, max_light)
	sheer = own & (slope > 0.8) & (F['mount'] < 0.05) if F['cwt'] else np.zeros((cv.H, cv.W), bool)
	rgb *= np.where(sheer, np.minimum(lit, 0.92), lit)[..., None]
	rgb += (255.0 - rgb) * (0.24 * np.clip((shade - flat) / (1 - flat), 0, 1) * ((own | mountain) & ~sheer))[..., None]

	low = np.zeros((cv.H, cv.W), np.float32); px = max(1, int(round(3.0 / cv.m)))
	for k in range(1, int(96 / (px * cv.m * 1.414)) + 1):
		j = k * px
		low[j:, j:] = np.maximum(low[j:, j:], np.clip((h[:-j, :-j] - h[j:, j:] - k * px * cv.m * 1.414 * 0.85) / 5.0, 0, 1))
	rgb *= (1 - 0.34 * cv.blur(low, 2.0) * (own | mountain))[..., None]

	near = ndi.maximum_filter(h, size=2 * int(round(20.0 / cv.m)) + 1)
	foot = np.clip((near - h - 6.0) / 16.0, 0, 1) * (slope < 0.35) * own
	rgb *= (1 - 0.20 * cv.blur(foot.astype(np.float32), 3.0))[..., None]
	snow[~(own | mountain) | far] = 0
	snow_highlights(rgb, snow, max_light)
	hc = cv.blur(h, 3.0)
	for stp, k in ((20.0, 0.91), (100.0, 0.82)):
		lev = np.floor(hc / stp)
		edge = (lev != np.roll(lev, 1, 0)) | (lev != np.roll(lev, 1, 1))
		rgb = np.where((edge & (own | mountain) & ~F['town'] & ~F['fresh'] & ((F['dland'] > 22) | mountain))[..., None], rgb * k, rgb)
	rgb = np.where(sea[..., None], sea_colour(cv, W, F['dsea'], tone), rgb)
	edge = ndi.binary_dilation(F['fresh'], iterations=1) & ~F['fresh'] & own
	rgb = np.where(edge[..., None], np.asarray(FRESH_EDGE[:3], np.float32), rgb)
	rgb = np.where(F['fresh'][..., None], np.asarray(FRESH[:3], np.float32), rgb)
	rgb = np.where(F['ice'][..., None], np.asarray(ICE[:3], np.float32) * (0.95 + 0.1 * fine)[..., None], rgb)
	clear = rgb.copy()
	fog = np.where(far, 0.30 + 0.62 * np.clip((F['dfar_in'] - 30) / 230.0, 0, 1) ** 0.7, 0).astype(np.float32)
	fog = np.maximum(fog, np.where(mountain, np.clip((F['mount_in'] - 220) / 420.0, 0, 0.8), 0))
	rgb = rgb * (1 - fog[..., None]) + np.asarray(MIST, np.float32) * fog[..., None]
	return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), Image.fromarray(np.clip(clear, 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- what is drawn over the ground
class Pen:
	def __init__(self, cv, im):
		self.cv = cv; self.d = ImageDraw.Draw(im, 'RGBA')
	def line(self, pts, fill, width, least=1):
		self.d.line(self.cv.line(pts), fill=fill, width=self.cv.w(width, least), joint='curve')
	def dashed(self, pts, fill, width, least=1):
		s = self.cv.line(pts)
		for i in range(0, len(s) - 2, 3):
			self.d.line((s[i], s[i + 2]), fill=fill, width=self.cv.w(width, least))

class Stamp:
	def __init__(self, d, x, y, k):
		self.d, self.x, self.y, self.k = d, x, y, k
	def _p(self, xy):
		xy = list(xy)
		if xy and isinstance(xy[0], (tuple, list)):
			return [(self.x + q[0] * self.k, self.y + q[1] * self.k) for q in xy]
		return [(self.y if i % 2 else self.x) + v * self.k for i, v in enumerate(xy)]
	def _w(self, k):
		if 'width' in k:
			k = dict(k, width=max(1, int(round(k['width'] * self.k))))
		return k
	def line(self, xy, **k): self.d.line(self._p(xy), **self._w(k))
	def polygon(self, xy, **k): self.d.polygon(self._p(xy), **self._w(k))
	def ellipse(self, xy, **k): self.d.ellipse(self._p(xy), **self._w(k))
	def rectangle(self, xy, **k): self.d.rectangle(self._p(xy), **self._w(k))
	def pieslice(self, xy, a, b, **k): self.d.pieslice(self._p(xy), a, b, **self._w(k))

def stamp(d, kind, x, y, k=1.0):
	rm.sign(Stamp(d, x, y, k), kind, 0, 0)

def passages(cv, W, im):
	pen = Pen(cv, im)
	for p in W['passages']:
		if p['kind'] not in ('bridge', 'causeway'):
			continue
		a, b = p['line']
		pen.line([a, b], rm.WAY_EDGE, 13, 3); pen.line([a, b], (222, 216, 204, 255) if p['kind'] == 'bridge' else (86, 80, 80, 255), 7, 2)
		n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 30))
		ux, uy = (b[1] - a[1]), -(b[0] - a[0]); ln = math.hypot(ux, uy) or 1.0
		for k in range(1, n):
			x = a[0] + (b[0] - a[0]) * k / n; y = a[1] + (b[1] - a[1]) * k / n
			pen.line([(x - ux / ln * 9, y - uy / ln * 9), (x + ux / ln * 9, y + uy / ln * 9)], rm.WAY_EDGE, 3)

def over_ground(cv, W, F, im):
	shape, places = F['shape'], F['places']
	wl = Image.new('RGBA', im.size, (0, 0, 0, 0)); pen = Pen(cv, wl)
	for r in shape['water'].get('rivers', {}).values():
		s = rm.smooth(r['line'])
		pen.line(s, FRESH_EDGE, r['width_m'] + 5, 2); pen.line(s, FRESH, r['width_m'] + 2)
	a = np.asarray(wl).copy(); a[..., 3] = np.where(F['own'] & ~F['fresh'], a[..., 3], 0)
	im.alpha_composite(Image.fromarray(a))
	pen = Pen(cv, im)
	lines = [(x.get('kind', 'road'), rm.smooth(x['line'], 4)) for x in places['ways']['list']]
	for kind, s in lines:
		if kind == 'road':
			pen.line(s, rm.WAY_EDGE, 8, 3)
	for kind, s in lines:
		if kind == 'road':
			pen.line(s, rm.WAY, 5, 1)
		else:
			s = rm.smooth(s, 2)
			pen.dashed(s, rm.WAY_EDGE, 6, 2); pen.dashed(s, rm.WAY, 3)
	for wall in places.get('walls', {}).get('list', []):
		s = rm.smooth(wall['line'], 5)
		pen.line(s, (60, 54, 50, 255), 16, 3); pen.line(s, (214, 206, 190, 255), 10, 2)
		for q in wall['line']:
			x, y = cv.px(q); r = cv.w(11, 2)
			pen.d.rectangle((x - r, y - r, x + r, y + r), fill=(214, 206, 190, 255), outline=(60, 54, 50, 255))
		for q in wall.get('gates', []):
			x, y = cv.px(q); r = cv.w(13, 2)
			pen.d.rectangle((x - r, y - r, x + r, y + r), fill=(60, 54, 50, 255), outline=(214, 206, 190, 255), width=cv.w(3))
	passages(cv, W, im)

# ---------------------------------------------------------------- over the ground


OVER = '# ' + '-' * 64 + ' over the ground'

def world_of(map_id):
	W = world()
	idx = part(map_id, 'index') if map_id else {}
	wid = map_id if idx.get('model') == 'overview' else idx.get('world', W['id'])
	if wid != W['id']:
		own = part(wid, 'index')
		for k in ('maps', 'arms', 'passages', 'signs'):
			if k in own:
				W[k] = own[k]['list']
		for k in ('frame', 'closure', 'rules'):
			if k in own:
				W[k] = own[k]
	W['id'] = wid
	return W

KEPT = os.path.join(ROOT, 'kept')

FIELD = ((222, 196, 104), (204, 180, 126), (170, 176, 96))

def field_plots(cv, places, im):
	d = ImageDraw.Draw(im, 'RGBA')
	for i, f in enumerate(places.get('fields', {}).get('list', [])):
		d.polygon(cv.line(f), fill=FIELD[(i * 2 + i // 3) % 3] + (255,), outline=(120, 104, 62, 255))

ZONE = (36, 104, 62, 255)

def zones(cv, places, im, k=1.0):
	d = ImageDraw.Draw(im, 'RGBA')
	for z in places.get('zones', {}).get('no_enemy', []):
		x, y = cv.px(z['at']); r = z['radius_m'] / cv.m; n = max(24, int(2 * math.pi * z['radius_m'] / 26.0))
		for i in range(n):
			a0 = 360.0 * i / n; a1 = a0 + 360.0 * 0.6 / n
			d.arc((x - r, y - r, x + r, y + r), a0, a1, fill=PAPER + (255,), width=max(3, int(round(7 * k))))
			d.arc((x - r, y - r, x + r, y + r), a0, a1, fill=ZONE, width=max(2, int(round(4 * k))))

def town_blocks(cv, towns, im):
	d = ImageDraw.Draw(im, 'RGBA')
	for t in towns.values():
		if not isinstance(t, dict):
			continue
		(x0, y0), (x1, y1) = cv.px((t['ring'][0], t['ring'][3])), cv.px((t['ring'][2], t['ring'][1]))
		d.rectangle((x0, y0, x1, y1), fill=(226, 206, 172, 255), outline=(66, 48, 34, 255), width=cv.w(6, 2))
		n = max(2, int((t['ring'][2] - t['ring'][0]) / 34)); m = max(2, int((t['ring'][3] - t['ring'][1]) / 34)); g = 14 / cv.m
		for i in range(n):
			for j in range(m):
				if (i * 7 + j * 3) % 5 == 0:
					continue
				cx = x0 + g + (x1 - x0 - 2 * g) * (i + 0.5) / n; cy = y0 + g + (y1 - y0 - 2 * g) * (j + 0.5) / m
				d.rectangle((cx - 9 / cv.m, cy - 7 / cv.m, cx + 9 / cv.m, cy + 7 / cv.m), fill=(176, 122, 86, 255), outline=(96, 62, 42, 255))
		for q in t['gates']:
			x, y = cv.px(q); r = 8 / cv.m
			d.rectangle((x - r, y - r, x + r, y + r), fill=PAPER + (255,), outline=(66, 48, 34, 255), width=cv.w(2))

def spots(cv, places, im, k=1.0):
	d = ImageDraw.Draw(im, 'RGBA')
	for corner in places.get('harvest', {}).get('corners', []):
		for q in corner['spots']:
			x, y = cv.px(q)
			d.regular_polygon((x, y, 10 * k), 4, fill=RESOURCE[corner['resource']] + (255,), outline=PAPER + (255,))

LIGHT, DARK, BLUE, BLUE_HALO = (255, 252, 240), (40, 44, 30), (24, 70, 124), (236, 244, 250)
STYLE = {
 'region': dict(face='bold', size=50, ink=LIGHT, halo=DARK, anchor='mm', stroke=4), 'region_sub': dict(face='italic', size=26, ink=LIGHT, halo=DARK, anchor='mm'),
 'country': dict(face='bold', size=30, ink=LIGHT, halo=DARK, anchor='mm'), 'country_sub': dict(face='italic', size=21, ink=LIGHT, halo=DARK, anchor='mm'),
 'town': dict(face='bold', size=24, ink=INK, halo=PAPER, anchor='ma'), 'key': dict(face='bold', size=21, ink=INK, halo=PAPER, anchor='la'),
 'place': dict(face='roman', size=21, ink=INK, halo=PAPER, anchor='la'), 'note': dict(face='italic', size=20, ink=INK, halo=PAPER, anchor='mm'),
 'lake': dict(face='italic', size=20, ink=BLUE, halo=BLUE_HALO, anchor='mm'), 'river': dict(face='italic', size=18, ink=BLUE, halo=BLUE_HALO, anchor='la'),
 'sea': dict(face='bold_italic', size=40, ink=(244, 250, 252), halo=(30, 70, 110), angle=0, spacing=2),
 'arm': dict(face='bold_italic', size=26, ink=(244, 250, 252), halo=(24, 84, 84), angle=0, spacing=2),
 'dark_arm': dict(face='bold_italic', size=26, ink=(244, 250, 252), halo=(22, 36, 52), angle=0, spacing=2),
 'far': dict(face='bold_italic', size=28, ink=(84, 96, 104), halo=(232, 236, 236), angle=0, spacing=2)}

def labels(cv, names, im, k=1.0):
	d = ImageDraw.Draw(im, 'RGBA'); covered = []
	for l in names['labels']['list']:
		l = dict(STYLE[l['style']], **l) if 'style' in l else l
		f = rm.font(l['face'], max(8, int(round(l['size'] * k)))); x, y = cv.px(l['at'])
		if 'angle' in l:
			s = (' ' * l['spacing']).join(l['text']) if l.get('spacing') else l['text']
			tmp = Image.new('RGBA', (int(f.getlength(s)) + 40, int(l['size'] * k) * 2 + 20), (0, 0, 0, 0))
			ImageDraw.Draw(tmp).text((20, 10), s, font=f, fill=tuple(l['ink']) + (255,), stroke_width=3, stroke_fill=tuple(l['halo']) + (255,))
			tmp = tmp.rotate(l['angle'], expand=True, resample=Image.BICUBIC)
			im.alpha_composite(tmp, (max(0, int(x - tmp.width / 2)), max(0, int(y - tmp.height / 2))))
			if not l['angle']:
				covered.append((x - tmp.width / 2 + 14, y - tmp.height / 2 + 6, x + tmp.width / 2 - 14, y + tmp.height / 2 - 6))
		else:
			d.text((x, y), l['text'], font=f, fill=tuple(l['ink']), stroke_width=l.get('stroke', 3), stroke_fill=tuple(l['halo']), anchor=l.get('anchor', 'mm'))
			covered.append(d.textbbox((x, y), l['text'], font=f, anchor=l.get('anchor', 'mm'), stroke_width=l.get('stroke', 3)))
	return covered

# ---------------------------------------------------------------- the heights, written on the picture
SPOT_INK = (64, 52, 40)
_heights = {}

def heights_of(map_id, W, m=8.0, least_m2=2400.0):
	key = (map_id, key_of(map_id, W, m), least_m2)
	if key in _heights:
		return _heights[key]
	cv = Canvas(part(map_id, 'index')['frame']['box'], m)
	F = fields(cv, W, map_id); h = F['h']; own = F['own']; block = F['block']; R = F['shape']['relief']
	cell = m * m; out = []
	dry = own & ~F['fresh'] & ~F['sea']
	def far_in(mask, most, apart, least=14.0):
		pts = []; mask = mask.copy()
		for _ in range(most):
			if not mask.any():
				break
			dt = ndi.distance_transform_edt(mask) * m
			r, c = np.unravel_index(int(np.argmax(dt)), dt.shape)
			if dt[r, c] < least:
				break
			pts.append((int(r), int(c)))
			mask &= np.hypot(cv.ee - cv.ee[r, c], cv.nn - cv.nn[r, c]) > apart
		return pts
	def spot(mask, q, value, kind):
		near = mask & (np.hypot(cv.ee - cv.ee[q], cv.nn - cv.nn[q]) < 150)
		at = [q] + [x for x in far_in(near, 6, 40, 6.0) if x != q]
		out.append({'kind': kind, 'at': [[float(cv.ee[x]), float(cv.nn[x]), int(round(value(x)))] for x in at]})
	profile = R.get('shore', {}).get('profile')
	for i, b in enumerate(R.get('plateaus', [])):
		lab, n = ndi.label((block == i) & dry)
		def value(x, b=b):

			if profile and not b.get('sunk') and b['top_m'] > profile['top_m'] - profile['knee_depth_m'] and shore_profile.weight(profile, cv.ee[x], cv.nn[x]) > 0:
				return float(h[x])
			for known in (b['top_m'], b.get('low_m')):
				if known is not None and abs(float(h[x]) - known) <= 3:
					return known
			return float(h[x])
		for j in range(1, n + 1):
			comp = lab == j; area = comp.sum() * cell
			if area < least_m2:
				continue
			if 'low_m' in b:
				dt = ndi.distance_transform_edt(comp) * m; core = comp & (dt >= min(16.0, 0.5 * dt.max()))
				for end in (core & (h >= np.quantile(h[core], 0.9)), core & (h <= np.quantile(h[core], 0.1))):
					for q in far_in(end, 1, 1e9, 0.0):
						spot(end, q, value, 'land')
			else:
				for q in far_in(comp, 1 + int(area / 90000.0), 280):
					spot(comp, q, value, 'land')
	low = dry & (block < 0) & (F['mount'] < 0.05) & (F['beach'] <= 0) & (F['dland'] > 16) & ~F['town'] & ~(F['mount_land'] & own)
	lab, n = ndi.label(low)
	for j in range(1, n + 1):
		comp = lab == j; area = comp.sum() * cell
		if area >= max(least_m2, 6000.0):
			for q in far_in(comp, min(9, 1 + int(area / 120000.0)), 300):
				spot(comp, q, lambda x: float(h[x]), 'land')
	lab, n = ndi.label(F['fresh'] & own)
	for j in range(1, n + 1):
		comp = lab == j
		if comp.sum() * cell >= 3000:
			for q in far_in(comp, 1, 1e9, 8.0):
				spot(comp, q, lambda x: float(h[x]), 'water')
	for q in R.get('mounts', []):
		near = np.hypot(cv.ee - q['centre'][0], cv.nn - q['centre'][1]) < 0.4 * max(q['half_east'], q['half_north'])
		if (near & own).any():
			top = np.unravel_index(int(np.argmax(np.where(near & own, h, -1e9))), h.shape)
			if not any(abs(s['at'][0][2] - h[top]) <= 6 and math.hypot(s['at'][0][0] - cv.ee[top], s['at'][0][1] - cv.nn[top]) < 90 for s in out):
				out.append({'kind': 'land', 'at': [[float(cv.ee[top]) + de, float(cv.nn[top]) + dn, int(round(float(h[top])))] for de, dn in ((0, 0), (0, 26), (26, 0), (-26, 0), (0, -26))]})
	for t in F['places']['towns'].values():
		if isinstance(t, dict):
			w0, s0, e0, n0 = t['ring']; ring = (cv.ee >= w0) & (cv.ee <= e0) & (cv.nn >= s0) & (cv.nn <= n0)
			if ring.any():
				v = int(round(float(np.median(h[ring]))))
				out.append({'kind': 'land', 'town': True, 'at': [[e, n, v] for e, n in (((w0 + e0) / 2.0, n0 + 20), (w0 - 28, (s0 + n0) / 2.0), (e0 + 28, (s0 + n0) / 2.0), (w0 + 30, n0 + 20), (e0 - 30, n0 + 20), ((w0 + e0) / 2.0, s0 - 44))]})
	_heights[key] = out
	return out

def spot_heights(cv, found, im, covered, k=1.0):
	d = ImageDraw.Draw(im, 'RGBA'); f = rm.font('italic', max(10, int(round(17 * k)))); n = 0; said = []
	for s in found:
		for e, north, v in s['at']:
			x, y = cv.px((e, north))
			if not (12 <= x < cv.W - 12 and 12 <= y < cv.H - 12):
				continue
			if any(v == o[2] and math.hypot(e - o[0], north - o[1]) < 110 for o in said):
				break
			b = d.textbbox((x, y), '%d' % v, font=f, anchor='mm', stroke_width=2); b = (b[0] - 5, b[1] - 4, b[2] + 5, b[3] + 4)
			if any(b[0] < o[2] and o[0] < b[2] and b[1] < o[3] and o[1] < b[3] for o in covered):
				continue
			water = s['kind'] == 'water'
			d.text((x, y), '%d' % v, font=f, fill=(BLUE if water else SPOT_INK) + (255,), stroke_width=2, stroke_fill=(BLUE_HALO if water else PAPER) + (225,), anchor='mm')
			covered.append(b); said.append((e, north, v)); n += 1
			break
	return n

def around(cv, places, k):
	out = []
	for s in places['signs']['list']:
		x, y = cv.px(s['at']); out.append((x - 17 * k, y - 17 * k, x + 17 * k, y + 17 * k))
	for corner in places.get('harvest', {}).get('corners', []):
		for q in corner['spots']:
			x, y = cv.px(q); out.append((x - 12 * k, y - 12 * k, x + 12 * k, y + 12 * k))
	for t in places['towns'].values():
		if isinstance(t, dict):
			out.append(cv.px((t['ring'][0], t['ring'][3])) + cv.px((t['ring'][2], t['ring'][1])))
	return out

def cartouche(cv, names, im):
	c = names['legend']['cartouche']; d = ImageDraw.Draw(im, 'RGBA')
	x, y = cv.px(c['at'])
	d.rounded_rectangle((x - 30, y - 34, x + 530, y + 150), radius=10, fill=PAPER + (240,), outline=INK + (255,), width=2)
	rm.text(d, (x, y), c['title'], rm.font('bold', 30), halo=PAPER, width=0)
	rm.text(d, (x, y + 40), c['sub'], rm.font('italic', 19), halo=PAPER, width=0)
	unit = c.get('bar_m', 100); px = unit / cv.m
	for i in range(4):
		d.rectangle((x + i * px, y + 84, x + (i + 1) * px, y + 94), fill=(INK if i % 2 == 0 else PAPER) + (255,), outline=INK + (255,))
	for i in range(0, 5, 2):
		rm.text(d, (x + i * px, y + 100), ('%d m' % (i * unit)) if unit < 1000 else ('%d km' % (i * unit // 1000)), rm.font('roman', 16), anchor='ma', width=0)
	nx, ny = x + 470, y + 70
	d.polygon([(nx, ny - 46), (nx - 13, ny + 6), (nx, ny - 4), (nx + 13, ny + 6)], fill=INK + (255,))
	rm.text(d, (nx, ny + 12), 'N', rm.font('bold', 20), anchor='ma', width=0)

def legend(full, x0, names, countries, heights=None):
	L = names['legend']; d = ImageDraw.Draw(full, 'RGBA'); y = 40
	rm.text(d, (x0, y), L['title'], rm.font('bold', 32), width=0); y += 60
	def row(draw, s):
		nonlocal y
		draw(x0 + 18, y + 13); rm.text(d, (x0 + 50, y), s, rm.font('roman', 21), width=0); y += 38
	def sw(*cols):
		def fn(x, yc):
			n = len(cols)
			for i, c in enumerate(cols):
				d.rectangle((x - 14 + 28 * i / n, yc - 11, x - 14 + 28 * (i + 1) / n, yc + 11), fill=tuple(c) + (255,))
			d.rectangle((x - 14, yc - 11, x + 14, yc + 11), outline=INK + (255,))
		return fn
	if L.get('countries'):
		rm.text(d, (x0, y), L['countries_title'], rm.font('bold', 22), width=0); y += 36
		for key, s in L['countries'].items():
			m_, c = key.split('/')
			p = countries[m_][c]['palette']
			row(sw(p[0], p[2], p[3]), s)
		y += 10
	for k, s in L.get('grounds', {}).items():
		row(sw(*(SWATCH[k] if k in SWATCH else FIELD[:2])), s)
	y += 10
	for kind, s in L.get('signs', {}).items():
		row(lambda x, yc, k=kind: stamp(d, k, x, yc), s)
	y += 10
	for k, s in L.get('harvest', {}).items():
		row(lambda x, yc, c=RESOURCE[k]: d.regular_polygon((x, yc, 10), 4, fill=c + (255,), outline=INK + (255,)), s)
	if heights:
		y += 10
		row(lambda x, yc: d.text((x, yc), '136', font=rm.font('italic', 17), fill=SPOT_INK + (255,), anchor='mm'), heights['spot'])
		def tones(x, yc):
			for i in range(28):
				g = int(96 + 132 * i / 27.0); d.line((x - 14 + i, yc - 11, x - 14 + i, yc + 11), fill=(g, g, int(g * 0.86), 255))
			d.rectangle((x - 14, yc - 11, x + 14, yc + 11), outline=INK + (255,))
		row(tones, heights['tone'])
	y += 18
	for s in (heights['notes'] if heights else []) + L.get('notes', []):
		rm.text(d, (x0, y), s, rm.font('italic', 19), width=0); y += 27

# ---------------------------------------------------------------- the ground of a map, kept
def painter_key():
	import inspect
	key = hashlib.sha256()
	with open(os.path.abspath(__file__), encoding='utf-8') as f:
		lines = f.read().splitlines()
	if lines.count(OVER) != 1:
		sys.exit('region_draft.py: the line that ends the part that makes a ground is missing or written twice')
	makes = lines[:lines.index(OVER)] + inspect.getsource(ground_of).splitlines()
	key.update(hashlib.sha256(chr(10).join(makes).encode('utf-8')).digest())
	with open(os.path.abspath(rm.__file__), 'rb') as f:
		key.update(hashlib.sha256(f.read()).digest())
	with open(shore_profile.__file__, 'rb') as f:
		key.update(hashlib.sha256(f.read()).digest())
	return key

def key_of(map_id, W, m):
	import PIL
	import scipy
	key = painter_key()
	if part(map_id, 'places').get('woods', {}).get('habitat'):
		import atlas_habitats as habitats
		with open(habitats.__file__, 'rb') as f:
			key.update(f.read())
	if spines.read(sys.modules[__name__], map_id):
		for module in (spines, mount_spine):
			with open(module.__file__, 'rb') as f:
				key.update(f.read())
	if rifts.read(sys.modules[__name__], map_id):
		with open(fault_profile.__file__, 'rb') as f:
			key.update(f.read())
	mine = [part(map_id, 'shape'), {k: v for k, v in part(map_id, 'places').items() if k not in ('signs', 'harvest', 'key_places')}, part(map_id, 'index')['frame']]
	others = [part(e['id'], 'shape').get('land') for e in W['maps'] if e['id'] != map_id] + [part(e['id'], 'shape').get('seed') for e in W['maps']]
	key.update(json.dumps([mine, others, {k: W[k] for k in ('maps', 'closure', 'arms', 'passages')}, m, np.__version__, scipy.__version__, PIL.__version__], sort_keys=True).encode('utf-8'))
	return key.hexdigest()

def ground_of(map_id, W, kept_dir, m=1.0, fresh=False):
	tag = map_id if m == 1.0 else '%s_%gm' % (map_id, m)
	picture = os.path.join(kept_dir, tag + '_base.png'); own_file = os.path.join(kept_dir, tag + '_own.png'); key_file = os.path.join(kept_dir, tag + '_base.key')
	key = key_of(map_id, W, m)
	cv = Canvas(part(map_id, 'index')['frame']['box'], m)
	if not fresh and all(os.path.exists(f) for f in (picture, own_file, key_file)):
		with open(key_file, encoding='utf-8') as f:
			kept = json.load(f)
		if kept.get('key') == key:
			base = Image.open(picture); base.load(); own = Image.open(own_file); own.load()
			print('%s: ground kept (nothing it is made from has moved)' % map_id)
			return cv, base.convert('RGBA'), np.asarray(own) > 0
	F = fields(cv, W, map_id)
	base, clear = paint(cv, W, F)
	base = base.convert('RGBA')
	over_ground(cv, W, F, base)
	os.makedirs(kept_dir, exist_ok=True)
	if os.path.exists(key_file):
		os.remove(key_file)
	base.convert('RGB').save(picture, 'PNG', compress_level=1)
	Image.fromarray((F['own'] * 255).astype(np.uint8)).save(own_file)
	with open(key_file, 'w', encoding='utf-8') as f:
		json.dump({'key': key}, f)
	print('%s: ground drawn (%d by %d cells of %g m), and kept in %s' % (map_id, cv.W, cv.H, m, picture))
	return cv, base, F['own']

def cave_signs(map_id, cv, im, covered, lang, k):
	import caves
	d = ImageDraw.Draw(im, 'RGBA')
	for s in caves.read(sys.modules[__name__], map_id, caves.SITES) + rifts.mouths(sys.modules[__name__], map_id):
		x, y = cv.px(s['at'])
		st = Stamp(d, x, y, k)
		st.polygon([(-15, 8), (-9, -6), (-3, -11), (4, -10), (11, -4), (15, 8)], fill=PAPER)
		st.polygon([(-12, 6), (-7, -5), (-2, -9), (3, -8), (9, -3), (12, 6)], fill=DARK)
		st.pieslice((-6, -4, 6, 16), 180, 360, fill=PAPER)
		covered.append((x - 16*k, y - 12*k, x + 16*k, y + 10*k))
		if lang is None:
			continue
		f = rm.font('italic', round(17 * k))
		text = s['label'][lang]
		for dx, dy, anchor in ((19, 0, 'lm'), (-19, 0, 'rm'), (0, 23, 'mm'), (0, -25, 'mm')):
			q = (x + dx*k, y + dy*k)
			a, b, c, e = d.textbbox(q, text, font=f, anchor=anchor, stroke_width=2)
			if min(a, b, cv.W - c, cv.H - e) < 0 or any(a < r and c > l and b < bottom and e > top for l, top, r, bottom in covered):
				continue
			d.text(q, text, font=f, anchor=anchor, fill=INK, stroke_width=2, stroke_fill=PAPER)
			covered.append((a, b, c, e))
			break


def town_heights(found):
	return [s['at'][0][2] for s in found if s.get('town')]

def save_picture(full, path, quality):
	import io
	import tempfile
	buf = io.BytesIO()
	full.convert('RGB').save(buf, format='JPEG', quality=quality)
	data = buf.getvalue()
	if os.path.exists(path):
		with open(path, 'rb') as f:
			if f.read() == data:
				print('identical', path)
				return
	with tempfile.NamedTemporaryFile(dir=os.path.dirname(path), delete=False) as f:
		tmp = f.name
	try:
		with open(tmp, 'wb') as f:
			f.write(data)
		os.replace(tmp, path)
	finally:
		if os.path.exists(tmp):
			os.remove(tmp)
	print('written', path)

CACHED_PICTURES = False

def cached_region(map_id, W):
	path = os.path.join(KEPT, map_id + '_base')
	with open(path + '.key', encoding='utf-8') as f:
		if json.load(f).get('key') != key_of(map_id, W, 1.0):
			sys.exit('%s: cached ground is stale' % map_id)
	cv = Canvas(part(map_id, 'index')['frame']['box'], 1.0)
	with Image.open(path + '.png') as im:
		if im.size != (cv.W, cv.H):
			sys.exit('%s: cached ground has the wrong dimensions' % map_id)
		return cv, im.convert('RGBA'), None

def draw_region(map_id, W, to=None, m=1.0, fresh=False, lang=None, ground=None):
	if lang is None:
		lang = words.project_languages(part('', 'atlas'))[0]
	names = words.in_language(part(map_id, 'names'), lang, map_id)
	import label_anchors
	names = label_anchors.resolve(names, part(map_id, 'shape'), part(map_id, 'places'), part(map_id, 'index')['frame']['box'])
	found = heights_of(map_id, W)
	words.height_text(names, part(map_id, 'shape')['relief'], lang, town_heights(found))
	kept = to or KEPT
	cv, base, own = ground or ground_of(map_id, W, kept, m, fresh)
	if ground:
		base = base.copy()
	places = part(map_id, 'places'); k = 1.0 / m if m > 1 else 1.0
	field_plots(cv, places, base)
	zones(cv, places, base, max(0.6, k))
	town_blocks(cv, places['towns'], base)
	d = ImageDraw.Draw(base, 'RGBA')
	spots(cv, places, base, max(0.6, k))
	for s in places['signs']['list']:
		stamp(d, s['kind'], *cv.px(s['at']), k=max(0.6, k))
	covered = labels(cv, names, base, max(0.55, k)) + around(cv, places, max(0.6, k))
	if m == 1.0:
		cartouche(cv, names, base)
		x, y = cv.px(names['legend']['cartouche']['at']); covered.append((x - 30, y - 34, x + 530, y + 150))
	cave_signs(map_id, cv, base, covered, lang, max(0.6, k))
	spot_heights(cv, found, base, covered, max(0.62, k))
	full = Image.new('RGBA', (cv.W + (PANEL if m == 1.0 else 0), cv.H), PAPER + (255,))
	full.paste(base, (0, 0))
	if m == 1.0:
		legend(full, cv.W + 34, names, {map_id: part(map_id, 'shape')['countries']['list']}, W['rules']['heights']['legend'][lang])
	out = os.path.join(to or MAPS, map_id + words.suffix(lang) + '.jpg')
	save_picture(full, out, 86)

# ---------------------------------------------------------------- every region together
def kept_image(path, key, fresh, make):
	from PIL.PngImagePlugin import PngInfo
	import tempfile
	if not fresh:
		try:
			with Image.open(path) as im:
				if im.info.get('key') == key:
					return im.copy()
		except (OSError, ValueError):
			pass
	if CACHED_PICTURES:
		sys.exit('%s: no current cached image' % path)
	im = make()
	os.makedirs(os.path.dirname(path), exist_ok=True)
	meta = PngInfo(); meta.add_text('key', key)
	with tempfile.NamedTemporaryFile(dir=os.path.dirname(path), delete=False) as f:
		tmp = f.name
	try:
		im.save(tmp, 'PNG', pnginfo=meta, compress_level=1)
		os.replace(tmp, path)
	finally:
		if os.path.exists(tmp):
			os.remove(tmp)
	return im

def overview_layer(entry, W, cv, fresh):
	import inspect
	j = entry['id']
	home = world_of(entry['as_in']) if entry.get('as_in') else W
	box = part(j, 'index')['frame']['box']
	size = tuple(int(round((box[i + 2] - box[i]) / cv.m)) for i in (0, 1))
	key = hashlib.sha256((key_of(j, home, 1.0) + str(size) + inspect.getsource(overview_layer)).encode()).hexdigest()
	def make():
		_, base, own = ground_of(j, home, KEPT, 1.0, fresh)
		small = base.convert('RGB').resize(size, Image.LANCZOS)
		small.putalpha(Image.fromarray((own * 255).astype(np.uint8)).resize(size, Image.BOX))
		return small
	tile = kept_image(os.path.join(KEPT, j + '_overview.png'), key, fresh, make)
	return tile, tuple(int(round(x)) for x in cv.px((box[0], box[3])))

def overview_background(cv, W, held, fresh):
	import inspect
	import PIL
	import scipy
	key = painter_key()
	key.update(inspect.getsource(overview_background).encode())
	key.update(json.dumps([cv.box, cv.m, W['closure'], W['arms'], np.__version__, scipy.__version__, PIL.__version__], sort_keys=True).encode())
	key.update(held.tobytes())
	def make():
		F = fields(cv, W, None)
		mountain = F['mountain'] & ~held
		F['mountain'] = mountain; F['sea'] = ~(held | mountain | F['far'])
		F['dsea'] = cv.dist(held | mountain | F['far'])
		return paint(cv, W, F)[0]
	return kept_image(os.path.join(KEPT, W['id'] + '_background.png'), key.hexdigest(), fresh, make)

def overview_ground(W, m=None, fresh=False):
	m = m or W['frame']['metres_a_pixel']
	cv = Canvas(W['frame']['box'], m)
	layers = [overview_layer(entry, W, cv, fresh) for entry in W['maps']]
	land = Image.new('L', (cv.W, cv.H), 0)
	for tile, at in layers:
		mask = tile.getchannel('A')
		land.paste(mask, at, mask)
	held = np.asarray(land) > 127
	im = overview_background(cv, W, held, fresh).convert('RGBA')
	for tile, at in layers:
		im.paste(tile.convert('RGB'), at, tile.getchannel('A'))
	passages(cv, W, im)
	d = ImageDraw.Draw(im, 'RGBA'); k = W['frame'].get('sign_scale', 0.8) * (2.0 / m if m > 2 else 1.0)
	for entry in W['maps']:
		places = part(entry['id'], 'places')
		field_plots(cv, places, im)
		zones(cv, places, im, k)
		town_blocks(cv, places['towns'], im)
		for s in places['signs']['list'] + places['signs'].get('proposals', []):
			if s['kind'] in W['signs']:
				stamp(d, s['kind'], *cv.px(s['at']), k=k)
	return cv, im, k

def overview_heights(entry, W, fresh):
	import inspect
	j = entry['id']
	home = world_of(entry['as_in']) if entry.get('as_in') else W
	scale, least = 8.0, 9000.0
	key = hashlib.sha256((key_of(j, home, scale) + str(least) + inspect.getsource(heights_of)).encode()).hexdigest()
	path = os.path.join(KEPT, j + '_heights.json')
	if not fresh:
		try:
			with open(path, encoding='utf-8') as f:
				kept = json.load(f)
			if kept.get('key') == key:
				return kept['spots']
		except (OSError, ValueError, KeyError):
			pass
	if CACHED_PICTURES:
		sys.exit('%s: no current cached spot heights' % path)
	spots = heights_of(j, home, scale, least)
	with open(path, 'w', encoding='utf-8') as f:
		json.dump(dict(key=key, spots=spots), f)
	return spots

def draw_overview(W, to=None, m=None, fresh=False, lang=None, ground=None):
	if lang is None:
		lang = words.project_languages(part('', 'atlas'))[0]
	names = words.in_language(part(W['id'], 'names'), lang, W['id'])
	cv, im, k = ground or overview_ground(W, m, fresh)
	if ground:
		im = im.copy()
	covered = labels(cv, names, im)
	cartouche(cv, names, im)
	x, y = cv.px(names['legend']['cartouche']['at']); covered.append((x - 30, y - 34, x + 530, y + 150))
	for entry in W['maps']:
		places = part(entry['id'], 'places')
		covered += [b for b, s in zip(around(cv, places, k), places['signs']['list']) if s['kind'] in W['signs']] + around(cv, dict(places, signs={'list': []}, harvest={}), k)
		cave_signs(entry['id'], cv, im, covered, None, max(0.6, k))
		spot_heights(cv, overview_heights(entry, W, fresh), im, covered, 0.86)
	full = Image.new('RGBA', (cv.W + PANEL, cv.H), PAPER + (255,))
	full.paste(im, (0, 0))
	legend(full, cv.W + 34, names, {e['id']: part(e['id'], 'shape')['countries']['list'] for e in W['maps']}, W['rules']['heights']['legend'][lang])
	out = os.path.join(to or MAPS, W['id'] + words.suffix(lang) + '.jpg')
	save_picture(full, out, 88)

# ---------------------------------------------------------------- the rules of a draft, measured
def straightest(outline, hidden, within=15.0):
	s = np.asarray(closed(outline, 8), np.float64); n = len(s); best = 0.0; ends = None
	out = [hidden(q) for q in s]
	for i in range(0, n, 2):
		j = i + 4
		while j < i + n:
			if out[i] or out[j % n]:
				break
			a = s[i]; b = s[j % n]; ab = b - a; ln = float(np.hypot(*ab))
			if ln > 1:
				seg = s[np.arange(i, j + 1) % n] - a
				if np.abs(seg[:, 0] * ab[1] - seg[:, 1] * ab[0]).max() / ln > within:
					break
				if ln > best:
					best = ln; ends = [[int(a[0]), int(a[1])], [int(b[0]), int(b[1])]]
			j += 2
	return best, ends

def open_ground(h, land, stand, m, S, seen=None):
	st = max(1, int(round(S['every_m'] / m))); step_m = max(m, 8.0)
	rr, cc = np.nonzero(stand[::st, ::st]); rr = rr * st; cc = cc * st
	if not len(rr):
		return 0.0, 0.0, 0, 0.0
	h0 = h[rr, cc]; eye = h0 + S['eye_m']; H, Wd = h.shape
	reach = np.zeros((S['rays'], len(rr)), np.float32)
	for k in range(S['rays']):
		a = 2 * math.pi * k / S['rays']; dx, dy = math.cos(a), math.sin(a)
		highest = np.full(len(rr), -1e9, np.float32); going = np.ones(len(rr), bool); out = np.full(len(rr), float(S['reach_m']), np.float32)
		d = step_m
		while d <= S['reach_m'] and going.any():
			r = rr - int(round(dy * d / m)); c = cc + int(round(dx * d / m))
			inside = (r >= 0) & (r < H) & (c >= 0) & (c < Wd)
			r = np.clip(r, 0, H - 1); c = np.clip(c, 0, Wd - 1)
			hh = h[r, c]
			open_ = inside & land[r, c] & ((hh + S['target_m'] - eye) / d >= highest) & (np.abs(hh - h0) <= S['level_m'])
			cut = going & ~open_
			out[cut] = d - step_m; going &= ~cut
			highest = np.maximum(highest, (hh - eye) / d)
			d += step_m
		reach[k] = out
	half = np.sort(reach, axis=0)[S['rays'] // 2]
	if seen is not None:
		seen.update(rows=rr, cols=cc, half=half)
	return float((half >= S['stretch_m']).mean()), float(reach.mean()), len(rr), 2 * float(half.max())

def walled(towns, ee, nn):
	out = np.zeros(ee.shape, bool)
	for t in towns.values():
		if isinstance(t, dict) and 'ring' in t:
			w0, s0, e0, n0 = t['ring']
			out |= (ee >= w0) & (ee <= e0) & (nn >= s0) & (nn <= n0)
	return out

def open_ground_picture(F, cv, seen, S, path):
	h = F['h']; own = F['own']
	gy, gx = np.gradient(h); slope = np.hypot(gx, gy) / cv.m
	im = (np.where(own, 200.0, 118.0) * np.clip(0.66 + (gx + gy) / cv.m * 0.9, 0.3, 1.25))[..., None] * np.ones(3, np.float32)
	im[own & (slope > 0.42)] *= 0.74
	im[F['fresh'] | F['pools']] = (126, 156, 194); im[F['sea']] = (92, 112, 142); im[F['town']] = (226, 206, 172)
	k = max(1, int(round(4.0 / cv.m * 2)))
	pic = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((cv.W * k, cv.H * k), Image.BILINEAR)
	d = ImageDraw.Draw(pic)
	for r, c, v in zip(seen['rows'], seen['cols'], seen['half']):
		if v >= S['stretch_m']:
			d.ellipse([c * k - 4, r * k - 4, c * k + 4, r * k + 4], fill=(226, 40, 40))
		elif v >= 0.7 * S['stretch_m']:
			d.ellipse([c * k - 2, r * k - 2, c * k + 2, r * k + 2], fill=(240, 170, 40))
	box = cv.box
	for e in range(int(math.ceil(box[0] / 500.0)) * 500, int(box[2]) + 1, 500):
		x = cv.px((e, box[1]))[0] * k; d.line([x, 0, x, pic.size[1]], fill=(255, 255, 255)); d.text((x + 3, 3), str(e), fill=(255, 255, 0))
	for n in range(int(math.ceil(box[1] / 500.0)) * 500, int(box[3]) + 1, 500):
		y = cv.px((box[0], n))[1] * k; d.line([0, y, pic.size[0], y], fill=(255, 255, 255)); d.text((3, y + 3), str(n), fill=(255, 255, 0))
	os.makedirs(os.path.dirname(path), exist_ok=True)
	pic.save(path)
	print('written ' + path)

def source_of(cv, F, W, map_id, rid, rivers, beside):
	rules = W['rules']; hm = F['h']; own = F['own']; reach = rules['river_source_m']; least = rules['heights']['face_drop_m']
	r = rivers[rid]; q = r['line'][0]; c = cv.win(q[0], q[1], rules['river_end_m'])
	x, y = cv.px(q); p = (int(y), int(x)) if 0 <= int(y) < cv.H and 0 <= int(x) < cv.W else None
	others = cv.mask(lambda d: [d.line(cv.line(rm.smooth(o['line'])), fill=255, width=cv.w(o['width_m'] + 4, 2)) for k, o in rivers.items() if k != rid])
	came = ['%s of %s' % (k, j) for j, (k, o) in beside if o.get('goes_on_in') == map_id and math.hypot(o['line'][-1][0] - q[0], o['line'][-1][1] - q[1]) <= rules['river_end_m']]
	if r.get('spring'):
		return 'a spring the map names', None
	if came:
		return 'the river %s goes on' % came[0], None
	if c is not None and (F['fresh'][c] & own[c]).any():
		return 'a lake', None
	if c is not None and others[c].any():
		return 'the river it leaves', None
	if p is None or not own[p]:
		return None, 'the river %s takes its source at %s, off the region\'s land, and no neighbour\'s river goes on there' % (rid, q)
	c = cv.win(q[0], q[1], reach); near = np.hypot(cv.ee[c] - q[0], cv.nn[c] - q[1]) <= reach
	banks = float(hm[p]) + r.get('valley_m', 2.0); rise = float(hm[c][near].max()) - banks
	if rise >= least:
		return 'a wall\'s foot (%.1f m of face within %d m)' % (rise, reach), None
	c = cv.win(q[0], q[1], 400); wall = (hm[c] >= banks + least) & own[c]; where = ''
	if wall.any():
		d = np.where(wall, np.hypot(cv.ee[c] - q[0], cv.nn[c] - q[1]), 1e9); i = np.unravel_index(int(np.argmin(d)), d.shape)
		e_, n_ = float(cv.ee[c][i]), float(cv.nn[c][i])
		where = '; the nearest wall stands %d m to the %s, at [%d, %d]' % (d[i], COMPASS[int(round(math.degrees(math.atan2(e_ - q[0], n_ - q[1])) / 45.0)) % 8], e_, n_)
	return None, 'the river %s takes its source in open ground at %s: neither a lake, the river it leaves, a neighbour\'s river, a named spring nor a wall\'s foot (the ground rises %.1f m over its banks within %d m: %g at least)%s; the tool moves it: python Tools/world/atlas.py mend --map %s' % (rid, q, max(rise, 0.0), reach, least, where, map_id)

def fitted_shelves(map_id, shape, H, report=print):
	blocks = {b['id']: b for b in shape.get('relief', {}).get('plateaus', [])}
	out = {}; left = 0
	def wide(q, drawn):
		part = {'plateaus': [dict(blocks[i], outline=drawn[i]) for i in q['steps']], 'mounts': [q]}
		return [b for b in massif_steps(map_id, {'relief': part}, H, lambda *a: None) if b.startswith('the shelf')]
	for q in shape.get('relief', {}).get('mounts', []) if 'massif_shelf_from_risers' in H else []:
		ids = q.get('steps', [])
		typed = {i: [list(p) for p in blocks[i]['outline']] for i in ids}
		if len(ids) < 2 or not wide(q, typed):
			continue
		drawn = dict(typed); rounds = 0

		coords = [v for ring in typed.values() for p in ring for v in p]
		grid = math.gcd(*map(int, coords)) if all(float(v).is_integer() for v in coords) else 1
		for k in range(len(ids) - 2, -1, -1):
			pair = dict(q, steps=ids[k:k + 2])
			riser = float(blocks[ids[k + 1]]['top_m']) - float(blocks[ids[k]]['top_m'])
			keep = H['massif_shelf_from_risers'] * riser; cap = H['massif_shelf_cap_risers'] * riser
			snap = grid if 0 < grid <= keep / 10 else 1
			upper = drawn[ids[k + 1]]
			ring = np.array(close_points(upper + upper[:1], min(2.0, snap)), float)
			for turn in range(8):
				if turn and not wide(pair, drawn):
					break
				new = []
				for p in drawn[ids[k]]:
					d = np.hypot(ring[:, 0] - p[0], ring[:, 1] - p[1]); i = int(d.argmin()); far = float(d[i])
					if far > keep:
						to = min(keep + H['massif_shelf_keeps'] * (far - keep), cap)
						p = [snap * round(v / snap) for v in ring[i] + (p - ring[i]) * to / far]
					new.append(p)
				if new == drawn[ids[k]]:
					break
				drawn[ids[k]] = new
				rounds = max(rounds, turn + 1)
		still = wide(q, drawn)
		left += int(bool(still))
		for i in ids:
			if drawn[i] != typed[i]:
				moved = [math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(typed[i], drawn[i])]
				out[i] = {'outline': drawn[i], 'from': typed[i], 'massif': q['id'], 'points_moved': sum(1 for v in moved if v > 0), 'moved_most_m': round(max(moved), 1), 'rounds': rounds}
		report('%s: the massif %s, its shelves over the rule as the map writes them: %s drawn again in %d round%s (%s)%s' % (map_id, q['id'], ', '.join(i for i in ids if i in out) or 'no step', rounds, 's' if rounds != 1 else '',
		 '; '.join('%s %d points, %.0f m at the most' % (i, out[i]['points_moved'], out[i]['moved_most_m']) for i in ids if i in out), '; STILL OVER THE RULE: %s' % still[0] if still else ''))
	return out, left


def recover_shelves(map_id, W, source):
	import re
	path = os.path.join(MAPS, map_id, 'shape.json')
	with open(path, encoding='utf-8') as f:
		text = f.read()
	shape = json.loads(text)
	with open(source, encoding='utf-8') as f:
		authored = {b['id']: b['outline'] for b in json.load(f)['relief']['plateaus']}
	ids = {i for q in shape['relief']['mounts'] for i in q.get('steps', [])}
	active = {b['id']: b['outline'] for b in part(map_id, 'shape')['relief']['plateaus'] if b['id'] in ids}
	edits = []
	for b in shape['relief']['plateaus']:
		if b['id'] not in ids or b['outline'] == authored[b['id']]:
			continue
		hits = []
		for match in re.finditer(r'"outline"\s*:\s*', text):
			value, end = json.JSONDecoder().raw_decode(text, match.end())
			if value == b['outline']:
				hits.append((match.end(), end))
		if len(hits) != 1:
			raise ValueError('ambiguous shelf source for ' + b['id'])
		b['outline'] = authored[b['id']]
		edits.append((*hits[0], json.dumps(b['outline'])))
	fit, left = fitted_shelves(map_id, shape, W['rules']['heights'])
	if left or any(fit[i]['outline'] != active[i] if i in fit else authored[i] != active[i] for i in ids):
		raise ValueError('the recovered controls change a live shelf; no source written')
	if edits:
		for start, end, value in sorted(edits, reverse=True):
			text = text[:start] + value + text[end:]
		if shape != json.loads(text):
			raise ValueError('shelf controls do not match the candidate shape')
		with open(path, 'w', encoding='utf-8', newline='\n') as f:
			f.write(text)


def mend_shelves(map_id, W, weather_benches=False):
	H = W['rules'].get('heights', {}); path = os.path.join(MAPS, map_id, SHELVES); out = {}; left = 0
	import bench_edges
	controls = bench_edges.rule(sys.modules[__name__], map_id)
	if weather_benches and controls is None:
		controls = bench_edges.DEFAULT
	if ('massif_shelf_from_risers' not in H and controls is None) or not os.path.exists(os.path.join(MAPS, map_id, 'shape.json')):
		return 0
	with open(os.path.join(MAPS, map_id, 'shape.json'), encoding='utf-8') as f:
		shape = json.load(f)
	out, left = fitted_shelves(map_id, shape, H)
	if controls is not None:
		out.update(bench_edges.weather(sys.modules[__name__], shape, part(map_id, 'places', raw_ways=True), controls))
	if out or controls is not None:
		doc = 'WRITTEN by python Tools/world/atlas.py mend --map %s, NEVER BY HAND: the outlines of the steps of a massif in steps whose shelves were wider than the rule as the map writes them (shape.json, relief, mounts, steps; the rule and its numbers: the world\'s index.json, rules, heights, massif_doc), each computed by the one rule of Tools/world/region_draft.py, mend_shelves (from the top down, the last table untouched: a point further than massif_shelf_from_risers faces from the edge of the step above keeps massif_shelf_keeps of what is over, massif_shelf_cap_risers faces at the most). outline stands in place of the map\'s for as long as the map\'s outline is from (the outline its author composed); an outline made for another one is laid nowhere and the map\'s check says the shelf. Made again by the same command whenever a step\'s outline or the rule changes.' % map_id
		if controls is not None:
			doc += ' The benches policy recuts exposed non-massif beds towards lower ground while reserving roads, springs and plots. retained is the fraction of control area kept.'
		lines = ['{', '\t"doc": %s,' % json.dumps(doc)]
		if controls is not None:
			lines.append('\t"benches": %s,' % json.dumps(controls))
		lines.extend(['\t"steps": {', ',\n'.join('\t\t%s: %s' % (json.dumps(k_), json.dumps(v)) for k_, v in out.items()), '\t}', '}'])
		with open(path, 'w', encoding='utf-8', newline='\n') as f:
			f.write('\n'.join(lines) + '\n')
	elif os.path.exists(path):
		os.remove(path)
	return left

def mend_sources(map_id, W, again=()):
	global RAW
	rules = W['rules']
	if not rules.get('river_source_m'):
		print('%s: the rules of its world give no river_source_m: its rivers are held to no source, and none is mended' % map_id)
		return 0
	reach = rules['river_source_m']; least = rules['heights']['face_drop_m']; far = 400.0; m = 4.0
	kept = sources_of(map_id); order = [e['id'] for e in W['maps']]
	RAW = True
	try:
		cv = Canvas(part(map_id, 'index')['frame']['box'], m); F = fields(cv, W, map_id)
		beside = [(j, o) for j in order if j != map_id and os.path.exists(os.path.join(MAPS, j, 'shape.json')) for o in part(j, 'shape')['water'].get('rivers', {}).items()]
	finally:
		RAW = False
	rivers = F['shape']['water'].get('rivers', {}); hm = F['h']; own = F['own']; out = {}; left = 0
	dry = own & ~F['fresh'] & ~F['sea']
	k = int(round(reach / m)); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
	top = ndi.maximum_filter(hm, footprint=np.hypot(yy, xx) * m <= reach, mode='nearest')
	low = ndi.minimum_filter(hm, size=5, mode='nearest')
	lake = F['fresh'] & own
	shore = (cv.dist(lake) <= rules['river_end_m'] - 2 * m) if lake.any() else np.zeros_like(own)
	for rid, r in rivers.items():
		why, fault = source_of(cv, F, W, map_id, rid, rivers, beside)
		was = kept.get(rid, {}); q0, q1 = r['line'][0], r['line'][1]
		same = [float(v) for v in was.get('from', [])] == [float(v) for v in q0]
		refused = [list(v) for v in was.get('refused', [])] if same else []
		if rid in again and same and was.get('head') and was['head'] not in refused:
			refused.append(was['head'])
		if why:
			if was:
				print('%s: the river %s has a cause as the map writes it (%s): the head computed for it is removed' % (map_id, rid, why))
			continue
		p0 = cv.at(q0); valley = r.get('valley_m', 2.0); bed = float(hm[p0])
		others = cv.mask(lambda d: [d.line(cv.line(rm.smooth(o['line'])), fill=255, width=cv.w(o['width_m'] + 16, 2)) for k_, o in rivers.items() if k_ != rid])
		c = cv.win(q0[0], q0[1], far); de = cv.ee[c] - q0[0]; dn = cv.nn[c] - q0[1]; d = np.hypot(de, dn)
		foot = (top[c] - hm[c] >= least + valley + 0.5) & (hm[c] - low[c] <= 1.0)
		ok = dry[c] & ~others[c] & (d <= far) & (d >= 2 * m) & (hm[c] >= bed + valley - 0.5) & (de * (q0[0] - q1[0]) + dn * (q0[1] - q1[1]) >= 0) & (foot | shore[c])
		for e_, n_ in refused:
			ok &= np.hypot(cv.ee[c] - e_, cv.nn[c] - n_) > 3 * m
		rows, cols = np.nonzero(ok); found = None
		for i in np.argsort(d[rows, cols], kind='stable')[:4000]:
			at = (rows[i], cols[i]); e_, n_, span, head = float(cv.ee[c][at]), float(cv.nn[c][at]), float(d[at]), float(hm[c][at]); n = max(2, int(span / (m / 2.0)))
			way = [cv.at((e_ + (q0[0] - e_) * t / n, n_ + (q0[1] - n_) * t / n)) for t in range(n + 1)]
			if all(dry[p] and not others[p] for p in way) and max(float(hm[p]) for p in way) <= head + 1.0:
				found = (e_, n_, span, bool(foot[at]), float(top[c][at]) - head); break
		if found is None:
			left += 1
			print('%s: the river %s keeps its head at %s, with no cause: no wall\'s foot and no lake\'s shore upstream of it within %d m that its bed reaches without climbing%s' % (map_id, rid, q0, far, ' (%d refused by the ground)' % len(refused) if refused else ''))
			if refused:
				out[rid] = {'head': None, 'from': q0, 'refused': refused}
			continue
		e_, n_, span, at_foot, rise = found
		told = {'head': [int(round(e_)), int(round(n_))], 'from': q0, 'cause': 'a wall\'s foot' if at_foot else 'a lake\'s shore', 'rise_m': round(rise, 1), 'moved_m': round(span, 1),
		 'to_the': COMPASS[int(round(math.degrees(math.atan2(e_ - q0[0], n_ - q0[1])) / 45.0)) % 8]}
		if refused:
			told['refused'] = refused
		out[rid] = told
		print('%s: the river %s, its head with no cause at %s -> %s, %.0f m to the %s: %s (the ground rises %.1f m over it within %d m)%s' % (map_id, rid, q0, told['head'], span, told['to_the'], told['cause'], rise, reach, '; %d refused by the ground' % len(refused) if refused else ''))
	path = os.path.join(MAPS, map_id, SOURCES)
	if out:
		doc = 'WRITTEN by python Tools/world/atlas.py mend --map %s, NEVER BY HAND: the heads of the rivers whose head had no cause as the map writes it (shape.json, a river\'s line), each computed by the one rule of Tools/world/region_draft.py, mend_sources (the nearest wall\'s foot or lake\'s shore upstream of the course, which the bed reaches without climbing). head leads the line for as long as the line starts at from (the map\'s own first point: the old head, kept as the second point); a head made for another line is laid nowhere and the map\'s check says so. rise_m: what the ground rises over the head within the rule\'s reach; moved_m, to_the: from the old head. refused: the heads the generated ground refused (atlas.py mend --map %s --again <river>), never taken again. Made again by the same command whenever the map\'s relief or the river\'s line changes.' % (map_id, map_id)
		lines = ['{', '\t"doc": %s,' % json.dumps(doc), '\t"rivers": {', ',\n'.join('\t\t%s: %s' % (json.dumps(k_), json.dumps(v)) for k_, v in out.items()), '\t}', '}']
		with open(path, 'w', encoding='utf-8', newline='\n') as f:
			f.write('\n'.join(lines) + '\n')
	elif os.path.exists(path):
		os.remove(path)
	print('%s, its sources mended: %d head%s computed (%s), %d left with no cause' % (map_id, sum(1 for v in out.values() if v.get('head')), 's' if len(out) != 1 else '', SOURCES if out else 'no file', left))
	return left

def massif_steps(map_id, shape, H, say=print):
	bad = []; blocks = {b['id']: b for b in shape['relief'].get('plateaus', [])}
	for q in shape['relief'].get('mounts', []):
		ids = q.get('steps', [])
		if len(ids) < 2 or 'massif_shelf_risers' not in H:
			continue
		rings = [np.array(close_points(blocks[i]['outline'] + blocks[i]['outline'][:1], 4.0), float) for i in ids]
		tops = [float(blocks[i]['top_m']) for i in ids]
		wide = [2.0 * math.sqrt(abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(blocks[i]['outline'], blocks[i]['outline'][1:] + blocks[i]['outline'][:1]))) / 2.0 / math.pi) for i in ids]
		told = []
		for k in range(len(ids) - 1):
			d = np.sqrt(((rings[k + 1][:, None, :] - rings[k][None, :, :]) ** 2).sum(axis=2)).min(axis=1)
			riser = tops[k + 1] - tops[k]; mid = float(np.median(d)); most = float(np.percentile(d, 90))
			told.append('%s %.0f m in the middle and %.0f m at its widest under a face of %g m (%.1f and %.1f faces)' % (ids[k], mid, most, riser, mid / riser, most / riser))
			if mid > H['massif_shelf_risers'] * riser or most > H['massif_shelf_widest_risers'] * riser:
				bad.append('the shelf of %s, a step of the massif %s, is %.0f m wide in the middle and %.0f m at its widest under a face of %g m: %g and %g faces at the most (rules, heights, massif_shelf_risers, massif_shelf_widest_risers: a massif in steps is a mountain, not stacked plains); draw the step\'s outline nearer the next one' % (
				 ids[k], q['id'], mid, most, riser, H['massif_shelf_risers'], H['massif_shelf_widest_risers']))
		if wide[-1] > H['massif_top_share'] * wide[0]:
			bad.append('the last table of the massif %s, %s, is %.0f m across for a massif of %.0f m: %.0f%% at the most (rules, heights, massif_top_share)' % (q['id'], ids[-1], wide[-1], wide[0], 100 * H['massif_top_share']))
		say('%s, the massif %s in %d steps at %s m, its summit at %g m, %.0f m across at its foot: the shelves, each against the face behind it (%g faces at the most in the middle, %g at the widest): %s; its last table %.0f m across (%.0f%% of the massif, %.0f%% at the most)' % (
		 map_id, q['id'], len(ids), ', '.join('%g' % t for t in tops), tops[-1] + float(q['height_m']), wide[0], H['massif_shelf_risers'], H['massif_shelf_widest_risers'], '; '.join(told), wide[-1], 100 * wide[-1] / wide[0], 100 * H['massif_top_share']))
	return bad

def check_region(map_id, W, m=4.0, to=None):
	idx = part(map_id, 'index'); rules = W['rules']; bad = []
	cv = Canvas(idx['frame']['box'], m)
	F = fields(cv, W, map_id)
	import caves
	import bench_edges
	bad.extend(bench_edges.check(sys.modules[__name__], map_id))
	with open(os.path.join(MAPS, map_id, 'shape.json'), encoding='utf-8') as f:
		expected, _ = fitted_shelves(map_id, json.load(f), W['rules'].get('heights', {}), lambda *a: None)
	if expected != {i: v for i, v in shelves_of(map_id).items() if 'massif' in v}:
		bad.append('shelves do not match the massif controls. Run atlas.py change --map %s' % map_id)
	bad.extend(caves.check(sys.modules[__name__], map_id, W, cv, F))
	bad.extend(rifts.check(sys.modules[__name__], map_id, W, cv, F))
	bad.extend(spines.check(sys.modules[__name__], map_id, W))
	shape, places = F['shape'], F['places']; own = F['own']
	import label_anchors
	try:
		names = label_anchors.resolve(part(map_id, 'names'), shape, places, idx['frame']['box'])
		rows = names['labels']['list']
		print('%s, its names: %d bound to features, %d fixed' % (map_id, sum('of' in r for r in rows), sum('of' not in r for r in rows)))
	except (KeyError, ValueError) as err:
		bad.append('its names: %s' % err)
	order = [e['id'] for e in W['maps']]; first = order.index(map_id) == 0; before = order[order.index(map_id) - 1]
	cell = cv.m * cv.m
	area = own.sum() * cell / 1e6; asked = idx.get('area_km2', rules['area_km2'])
	if not asked[0] <= area <= asked[1]:
		bad.append('its land is %.2f km2: %g to %g are asked of it' % (area, asked[0], asked[1]))
	def at(q):
		x, y = cv.px(q); r, c = int(y), int(x)
		return (r, c) if 0 <= r < cv.H and 0 <= c < cv.W else None
	def on_land(q, what, dry=True):
		p = at(q)
		if p is None or not own[p]:
			bad.append('%s at %s is not on the region\'s land' % (what, q)); return False
		if dry and (F['fresh'][p] or F['sea'][p]):
			bad.append('%s at %s stands in water' % (what, q)); return False
		return True
	rivers = shape['water'].get('rivers', {})
	river = cv.mask(lambda d: [d.line(cv.line(rm.smooth(r['line'])), fill=255, width=cv.w(r['width_m'] + 4, 2)) for r in rivers.values()]) if rivers else np.zeros_like(own)

	import approaches
	for way in places['ways']['list']:
		try:
			approaches.check_span(way, rivers)
		except ValueError as exc:
			bad.append(str(exc))
	towns = {k: t for k, t in places['towns'].items() if isinstance(t, dict)}
	wanted = int('town' in idx['holds'])
	if len(towns) != wanted:
		bad.append('%d towns: expected %d from holds' % (len(towns), wanted))
	for name, t in towns.items():
		w0, s0, e0, n0 = t['plot']
		if e0 - w0 < rules['town_plot_m'] or n0 - s0 < rules['town_plot_m']:
			bad.append('the plot of %s is %d m by %d m: %d m at least' % (name, e0 - w0, n0 - s0, rules['town_plot_m']))
		plot = (cv.ee >= w0) & (cv.ee <= e0) & (cv.nn >= s0) & (cv.nn <= n0)
		if (plot & ~own).any():
			bad.append('the plot of %s leaves the region\'s land (%d m2 of it)' % (name, (plot & ~own).sum() * cell))
		if (plot & (F['fresh'] | river)).any():
			bad.append('a river or a lake runs through the plot of %s' % name)
		if not (t['plot'][0] <= t['ring'][0] and t['plot'][1] <= t['ring'][1] and t['plot'][2] >= t['ring'][2] and t['plot'][3] >= t['ring'][3]):
			bad.append('the ring of %s leaves its plot' % name)
		if first:
			continue
		earlier = [x for x in part(before, 'places')['towns'].values() if isinstance(x, dict)]
		if not earlier:
			continue
		last = earlier[-1]['ring']
		apart = math.hypot((w0 + e0) / 2 - (last[0] + last[2]) / 2, (s0 + n0) / 2 - (last[1] + last[3]) / 2)
		print('%s: the town stands %d m from the town of %s' % (map_id, apart, before))
		if apart < rules['town_apart_m']:
			bad.append('%s stands %d m from the last region\'s town: %d m at least' % (name, apart, rules['town_apart_m']))
	plot = towns[next(iter(towns))]['plot'] if towns else None

	ways_in = [p for p in W['passages'] if p['between'] == [before, map_id]] if not first else []
	if not ways_in and not first:
		bad.append('no way in from %s (%s/index.json, passages)' % (before, W['id']))
	for p in ways_in:
		a, b = at(p['line'][0]), at(p['line'][-1]); reach = cv.w(rules['passage_touch_m'])
		theirs = F['others'].get(before)
		if b is None or not ndi.binary_dilation(own, iterations=reach)[b]:
			bad.append('the way in %s does not reach the region\'s land' % p['id'])
		if theirs is None or a is None or not ndi.binary_dilation(theirs | own, iterations=reach)[a]:
			bad.append('the way in %s does not leave the ground of %s' % (p['id'], before))

	K = {k: v for k, v in places['key_places'].items() if isinstance(v, dict)}
	for need in idx['holds']:
		if need not in K:
			bad.append('no %s (places.json, key_places)' % need)
	for name, q in K.items():
		on_land(q['at'], name)
	thread = places['thread']['line']
	if 'elite_camp' in K and len(thread) > 1:
		d = float(cv.line_dist(thread, 2000, 1)[at(K['elite_camp']['at'])])
		print('%s: the elite camp stands %d m off the thread of the story' % (map_id, d))
		if d < rules['elite_camp_off_thread_m']:
			bad.append('the elite camp stands %d m from the thread of the story: %d m at least' % (d, rules['elite_camp_off_thread_m']))
	if len(thread) > 1:
		ln = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(thread, thread[1:]))
		print('%s: the thread of the story is %.1f km as the crow flies from place to place (%d min at a run)' % (map_id, ln / 1000, ln / 6.0 / 60))

	for corner in places.get('harvest', {}).get('corners', []):
		for q in corner['spots']:
			on_land(q, 'a spot of %s (%s)' % (corner['resource'], corner['id']))
			if plot:
				d = math.hypot(max(plot[0] - q[0], 0, q[0] - plot[2]), max(plot[1] - q[1], 0, q[1] - plot[3]))
				if d < rules['spot_from_town_m']:
					bad.append('a spot of %s (%s) stands %d m from the town\'s plot: %d m at least' % (corner['resource'], corner['id'], d, rules['spot_from_town_m']))
		for a, b in zip(corner['spots'], corner['spots'][1:]):
			d = math.hypot(b[0] - a[0], b[1] - a[1])
			if not rules['spot_step_m'][0] <= d <= rules['spot_step_m'][1]:
				bad.append('two spots of %s (%s) are %d m apart: the next spot is %d to %d m further' % (corner['resource'], corner['id'], d, rules['spot_step_m'][0], rules['spot_step_m'][1]))

	fields_ = cv.mask(lambda d: [d.polygon(cv.line(f), fill=255) for f in places.get('fields', {}).get('list', [])]) if places.get('fields', {}).get('list') else None
	for rid, r in rivers.items():
		p = at(r['line'][-1]); ok = False
		if r.get('goes_on_in'):
			ok = True
		elif p is None:
			ok = True
		else:
			c = cv.win(r['line'][-1][0], r['line'][-1][1], rules['river_end_m'])
			others = cv.mask(lambda d: [d.line(cv.line(rm.smooth(o['line'])), fill=255, width=cv.w(o['width_m'] + 4, 2)) for k, o in rivers.items() if k != rid])
			ok = bool((F['sea'][c] | F['fresh'][c] | others[c]).any())
		if not ok:
			bad.append('the river %s ends at %s: neither the sea, a lake nor another river within %d m' % (rid, r['line'][-1], rules['river_end_m']))
		if fields_ is not None and (fields_ & cv.mask(lambda d: d.line(cv.line(rm.smooth(r['line'])), fill=255, width=cv.w(r['width_m'], 1)))).any():
			bad.append('the river %s runs through a field' % rid)


	told = []
	beside = [(j, o) for j in order if j != map_id and os.path.exists(os.path.join(MAPS, j, 'shape.json')) for o in part(j, 'shape')['water'].get('rivers', {}).items()]
	computed = sources_of(map_id)
	held = bool(rules.get('river_source_m'))
	for rid in (rivers if held else {}):
		why, fault = source_of(cv, F, W, map_id, rid, rivers, beside)
		if fault:
			bad.append(fault)
		else:
			told.append('%s %s%s' % (rid, why, ', its head the tool\'s' if computed.get(rid, {}).get('head') == rivers[rid]['line'][0] else ''))
	for rid, s in computed.items():
		if s.get('head') and (rid not in rivers or rivers[rid]['line'][0] != s['head']):
			bad.append('the head the tool computed for the river %s (%s) was made for a line the map no longer writes: python Tools/world/atlas.py mend --map %s' % (rid, SOURCES, map_id))
	if rivers and held:
		print('%s, its sources: %d river%s, %d with no cause; %s' % (map_id, len(rivers), 's' if len(rivers) > 1 else '', len(rivers) - len(told), '; '.join(told) or '-'))

	def hidden(q):
		p = at(q)
		return p is None or bool(F['mount_land'][p]) or any(bool(F['others'][j][p]) for j in order[:order.index(map_id)] if j in F['others'])
	run, ends = straightest(shape['land']['outline'], hidden)
	print('%s: %.2f km2 of land; the straightest run of its outline is %d m (%s)' % (map_id, area, run, ends))
	if run > rules['straight_run_m']:
		bad.append('its outline runs straight for %d m, from %s to %s: %d m at most' % (run, ends[0], ends[1], rules['straight_run_m']))

	S = rules['sight']
	dry = own & ~F['fresh'] & ~walled(places['towns'], cv.ee, cv.nn)
	seen = {}
	share, mean, asked, widest = open_ground(F['h'], dry, dry, cv.m, S, seen)
	if to:
		open_ground_picture(F, cv, seen, S, os.path.join(to, map_id + '_open_ground.png'))
	print(SIGHT % (map_id, 100 * share, S['stretch_m'], mean, widest, asked))


	Rr = rules.get('rises'); massifs = shape['relief'].get('mounts', []); held = shape['relief'].get('rises')
	if Rr:
		sig = Rr['level_over_m'] / cv.m
		level = ndi.gaussian_filter(np.where(own, F['h'], 0).astype(np.float64), sig) / np.maximum(ndi.gaussian_filter(own.astype(np.float64), sig), 1e-6)
		rise = own & (F['h'] - level >= Rr['rise_m'])
		far = (ndi.distance_transform_edt(~rise) * cv.m)[dry] if rise.any() else np.full(max(int(dry.sum()), 1), 1e6)
		apart = [min(math.hypot(q['centre'][0] - o['centre'][0], q['centre'][1] - o['centre'][1]) for o in massifs if o is not q) for q in massifs] if len(massifs) > 1 else []
		even = float(np.std(apart) / max(np.mean(apart), 1e-6)) if apart else 0.0
		print('%s, its rises: %.1f%% of its land stands %g m and more over its country (the level read over %d m); a walker is %d m from one in the middle, %d m for nine tenths of the ground (%d m at the most%s), %d m at the furthest; %d massifs and hills, the nearest neighbour of each %s m away (their spread %.2f)' % (
		 map_id, 100.0 * rise.sum() / max(own.sum(), 1), Rr['rise_m'], Rr['level_over_m'], np.median(far), np.quantile(far, 0.9), Rr['within_m'], ': held' if held else ': not held, measured', far.max(), len(massifs), ', '.join('%d' % a for a in sorted(apart)) or '-', even))
		if held:
			if np.quantile(far, 0.9) > Rr['within_m']:
				bad.append('nine tenths of its ground lie within %d m of a rise of %g m: %d m at the most (lay a hill, with its cause, where the ground is furthest from one)' % (np.quantile(far, 0.9), Rr['rise_m'], Rr['within_m']))
			if len(apart) >= Rr['spread_from'] and even < Rr['spread_least']:
				bad.append('its %d massifs and hills stand as on a grid (the spread of their nearest neighbours %.2f: %g at the least): groups, single ones and open stretches between' % (len(massifs), even, Rr['spread_least']))
			bad += ['the massif %s says no cause: a hill is laid with its reason (what it hides, what goes round it, what is seen from it)' % q['id'] for q in massifs if len(q.get('cause', '')) < 20]

	laid = shape['relief'].get('climb_laid')
	if laid:
		print('%s, its climb: %d level points computed on a grid of %g m (reach %g m), the low ground exact at each and %.1f m from the surface at the most between them (%.1f m for nine tenths of the land); the surface in its shores\' band %.1f m at the most; by latitude (the middle of the land): %s; the blocks that ride it: %s' % (
		 map_id, laid['points'], laid['grid_m'], laid['reach_m'], laid['off_most_m'], laid['off_nine_tenths_m'], laid['band_most_m'],
		 ', '.join('%d: %g m' % (n, v) for n, v in laid['rows'][::2]), ', '.join('%s %g m' % kv for kv in sorted(laid['tops'].items(), key=lambda kv: kv[1])) or 'none'))


	Rs = rules.get('shore'); held_shore = shape['relief'].get('shore')
	if held_shore and 'profile' in held_shore and held_shore.get('source') != shore_fit.source(sys.modules[__name__], map_id, W):
		bad.append('the shore profile is stale: run atlas.py change --map %s' % map_id)
	if Rs:
		band = own & (F['dland'] <= Rs['band_m']) & ~F['fresh'] & ~ndi.binary_dilation(F['lands'][map_id]['isles'], iterations=max(1, int(round(16 / cv.m)))) & ~F['mount_land']
		stood = (held_shore or {}).get('kept', {}); not_counted = np.zeros_like(own)
		for i_, b in enumerate(shape['relief'].get('plateaus', [])):
			if b['id'] in stood:
				not_counted |= cv.dist(F['block'] == i_) <= (stood[b['id']].get('within_m', 32) if isinstance(stood[b['id']], dict) else 32)
		for q in massifs:
			if q['id'] in stood:
				not_counted |= np.hypot((cv.ee - q['centre'][0]) / q['half_east'], (cv.nn - q['centre'][1]) / q['half_north']) < 1.45
		rows_, cols_ = np.nonzero(own); mid_e, mid_n = float(cv.ee[rows_, cols_].mean()), float(cv.nn[rows_, cols_].mean())
		side = (np.round(np.degrees(np.arctan2(cv.ee - mid_e, cv.nn - mid_n)) / 90.0).astype(int)) % 4
		reads = []; over_ = []
		for k_, name_ in ((2, 'south'), (3, 'west'), (0, 'north'), (1, 'east')):
			here = band & ~not_counted & (side == k_)
			if not here.any():
				continue
			p = np.unravel_index(int(np.argmax(np.where(here, F['h'], -1e9))), own.shape); top = float(F['h'][p])
			reads.append('%s %.1f m at [%d, %d]' % (name_, top, cv.ee[p], cv.nn[p]))
			if top > Rs['top_m']:
				over_.append('its %s shore stands %.1f m high at [%d, %d], %d m and less from the sea: %g m at the most (rules, shore; fit the bed through atlas.py change or move the rise inland by rule)' % (name_, top, cv.ee[p], cv.nn[p], Rs['band_m'], Rs['top_m']))
		print('%s, its shores: within %d m of the sea the highest ground is %s (%g m at the most: held)%s' % (map_id, Rs['band_m'], '; '.join(reads) or '-', Rs['top_m'],
		 '; kept as it stood and not counted: %s' % ', '.join(sorted(stood)) if stood else ''))
		bad += over_
		bad += ['relief.shore.kept names %s with no reason' % k_ for k_, why in stood.items() if len(str(why.get('why', '') if isinstance(why, dict) else why)) < 20]

	wd = places.get('woods', {}); stands = wd.get('stands', []); Rw = rules.get('woods', {})
	wooded = (F['wood'] > 0) & own; wdens = F.get('wood_density', F['wood']) * own; land_ = float(max(own.sum(), 1))
	trees = float(wdens.sum()) / land_
	print('%s, its woods: %.1f%% of its land wooded (%.1f%% dense, %.1f%% sparse), the trees of %.1f%% of its land at the biome\'s full density%s' % (
	 map_id, 100 * wooded.sum() / land_, 100 * (wdens > 0.99).sum() / land_, 100 * ((wdens > 0) & (wdens <= 0.99)).sum() / land_, 100 * trees,
	 '; ' + '; '.join('%s %s %.1f ha' % (s_['id'], s_.get('density'), (cv.polygon(s_['outline']) & wooded).sum() * cell / 1e4) for s_ in stands) if stands else ' (living canopy only)' if wd.get('habitat') else ' (no wood named: the countries\' own shares)'))
	if wd.get('habitat'):
		import atlas_habitats as habitats
		if not Rr or not Rw:
			bad.append('terrace habitats require both rise and wood rules')
		else:
			bad += habitats.check(cv, F, level, dry, Rr, Rw)
	if stands:
		bad += ['the wood %s says no reason: a wood stands where the ground gives it one (a bank, a hollow, a lee, a place)' % s_['id'] for s_ in stands if len(s_.get('reason', '')) < 20]
		bad += ['the wood %s is %s: a density is one of %s' % (s_['id'], s_.get('density'), ', '.join(wd.get('densities', {}))) for s_ in stands if s_.get('density') not in wd.get('densities', {})]
		bad += ['the country %s lays a wood of its own (forest %g) beside the named woods: a wood nobody named' % (c, v['forest']) for c, v in shape['countries']['list'].items() if v.get('forest')]
		if wd.get('blobs') or wd.get('river_reach_m'):
			bad.append('a blob or a river\'s reach lays a wood beside the named woods: a wood nobody named')
		if 'trees_share_most' in wd and trees > wd['trees_share_most']:
			bad.append('its woods carry the trees of %.1f%% of its land at the biome\'s full density: %.1f%% at the most (places.json, woods, trees_share_most)' % (100 * trees, 100 * wd['trees_share_most']))
		deep = cv.dist(~(wooded & (wdens > 0.99))); p = np.unravel_index(int(np.argmax(deep)), deep.shape)
		if Rw and deep[p] > Rw['dense_reach_m']:
			bad.append('a dense wood is %d m deep at [%d, %d] with no clearing and no way: %d m at the most' % (deep[p], cv.ee[p], cv.nn[p], Rw['dense_reach_m']))

	P = [b for b in shape['relief'].get('plateaus', []) if not b.get('sunk')]
	if P:
		tops = sorted(set(b['top_m'] for b in P))
		print('%s: %d plateaus at %s m over a low ground at %d m, %d of them rocks no way climbs (stack)' % (map_id, len(P), ', '.join('%g' % v for v in tops), round(float(np.median(F['h'][dry & ~F['tops']]))), sum(1 for b in P if b.get('stack'))))
		H_ = rules.get('heights', {}); most_ = float(H_.get('plateau_step_m', 1e6)); side_ = float(H_.get('plateau_side_m', 1e6)); Q = [b for b in P if not b.get('from')]
		st = {b['id']: F['stands'].get(b['id'], (0.0, 0.0)) for b in Q}; over = [b for b in Q if st[b['id']][0] > most_ or st[b['id']][1] > side_]
		if Q:
			print('%s, its steps: a plateau stands %.1f m over the ground at its foot in the middle (%g m at the most), %.1f m the tallest side of all (%g m at the most), %d of %d taller with their reason, %d with none; each block, the middle of its edge / its tallest side: %s' % (map_id, sorted(v[0] for v in st.values())[len(st) // 2], most_, max(v[1] for v in st.values()), side_, sum(1 for b in over if b.get('tall')), len(Q), sum(1 for b in over if not b.get('tall')), ', '.join('%s %.1f/%.1f' % (b['id'], st[b['id']][0], st[b['id']][1]) for b in Q)))
		for b in over:
			if not b.get('tall'):
				bad.append('the plateau %s stands %.0f m over the ground at its foot in the middle and %.0f m at its tallest side: %g m and %g m at the most (rules, heights, plateau_step_m, plateau_side_m: a plateau stands a few metres over its ground), or it says why it is tall (shape.json, relief, plateaus, tall)' % (b['id'], st[b['id']][0], st[b['id']][1], most_, side_))
	bad += massif_steps(map_id, shape, rules.get('heights', {}))
	for b in P:
		if not b.get('stack') and not b.get('from') and not F['climbed'].get(b['id']):
			bad.append('the plateau %s has no way up: a relief is never a closed ring (a ramp in its data, a way across its edge, or "stack": true for a rock no one climbs)' % b['id'])
	if share > S['flat_share_max']:
		bad.append('%.1f%% of its ground lies in a large flat zone (half the directions open over %d m of level ground): %.0f%% at most' % (100 * share, S['stretch_m'], 100 * S['flat_share_max']))
	bad += heights_hold(map_id, W, cv, F, at)

	n = np.zeros((cv.H, cv.W), np.int16); win = cv.w(rules['four_regions_window_m'])
	for j, land in list(F['others'].items()) + [(map_id, own)]:
		n += ndi.maximum_filter(land.astype(np.uint8), size=win).astype(np.int16)
	if n.max() >= 4:
		bad.append('four regions are seen in one window of %d m' % rules['four_regions_window_m'])
	return bad

COMPASS = ('north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west')

def heights_hold(map_id, W, cv, F, at):
	H = W['rules']['heights']; h = F['h']; own = F['own']; shape, places = F['shape'], F['places']; bad = []; cell = cv.m * cv.m
	order = [e['id'] for e in W['maps']]

	told = []
	for i, b in enumerate(shape['relief'].get('plateaus', [])):
		ha = ((F['block'] == i) & own).sum() * cell / 1e4
		if ha < 0.2:
			continue
		how = ['the ground of %s carried on' % b['from']] if b.get('from') else []; meets = F['gentle'].get(b['id'], 0.0) >= 40
		if 'low_m' in b:
			how.append(('its slope from the %s' if meets else 'a tilted top, low to the %s') % COMPASS[int(round(b['dips_to'] / 45.0)) % 8])
		elif meets:
			how.append('level with the ground beside it over %d m' % F['gentle'][b['id']])
		ways_up = F['climbed'].get(b['id'], 0) - (1 if meets else 0)
		if ways_up:
			how.append('%d ramp%s' % (ways_up, 's' if ways_up > 1 else ''))
		told.append('%s %g%s m (%.1f ha; %s)' % (b['id'], b['top_m'], ' down to %d' % round(max(float(h[(F['block'] == i) & own].min()), b['low_m'])) if 'low_m' in b else '', ha, 'sunk' if b.get('sunk') and not how else ', '.join(how) or 'a rock no way climbs'))
	low = own & (F['block'] < 0) & ~F['fresh'] & (F['dland'] > 30) & (F['mount'] < 0.05)
	print('%s, its levels: the low ground %s m; %s' % (map_id, ('%d to %d' % (np.quantile(h[low], 0.1), np.quantile(h[low], 0.9))) if low.any() else '-', '; '.join(told)))

	for rid, r in shape['water'].get('rivers', {}).items():
		hs = np.array([float(h[at(q)]) for q in close_points(r['line'], 6.0) if at(q) is not None and own[at(q)] and not F['fresh'][at(q)]])
		if len(hs) and float((hs - np.minimum.accumulate(hs)).max()) > H['river_climb_m']:
			i = int(np.argmax(hs - np.minimum.accumulate(hs)))
			bad.append('the river %s climbs %.1f m along its course (to %.0f m after %.0f m)' % (rid, float((hs - np.minimum.accumulate(hs)).max()), hs[i], float(np.minimum.accumulate(hs)[i])))

	lab, n = ndi.label(F['fresh'] & own)
	for j in range(1, n + 1):
		inner = ndi.binary_erosion(lab == j, iterations=2)
		if inner.sum() * cell >= 2000 and float(h[inner].max() - h[inner].min()) > H['lake_level_m']:
			r, c = [int(v.mean()) for v in np.nonzero(inner)]
			bad.append('the lake at [%d, %d] is not level: its water stands from %.1f to %.1f m' % (cv.ee[r, c], cv.nn[r, c], h[inner].min(), h[inner].max()))


	hold, under = float(H.get('lake_hold_m', 10.0)), float(H.get('lake_under_m', 3.0))
	for lk in shape['water'].get('lakes', []):
		worst = None
		for e, n, re, rn in lk['lobes']:
			p = at((e, n))
			if p is None or not own[p]:
				continue
			for a in np.arange(0.0, 2 * math.pi, math.pi / 36):
				q = (e + (1.17 * re + hold) * math.cos(a), n + (1.17 * rn + hold) * math.sin(a))
				if at(q) is None or not own[at(q)] or F['fresh'][at(q)]:
					continue
				low = float(h[p] - h[at(q)])
				if worst is None or low > worst[0]:
					worst = (low, q, float(h[p]))
		if worst is not None and worst[0] > under:
			bad.append('the lake %s is not held: %d m past its shore the ground stands %.1f m under its water (%.1f m) at [%d, %d]: draw it smaller or further inside its level, or say sill (its water at its lowest shore)' % (lk.get('id', '?'), hold, worst[0], worst[2], worst[1][0], worst[1][1]))

	size = 2 * int(round(16.0 / cv.m)) + 1
	thin = (F['face'] > 0) & own & (F['dland'] > 30) & (ndi.maximum_filter(h, size=size) - ndi.minimum_filter(h, size=size) < H['face_drop_m'])
	lab, n = ndi.label(thin)
	for j in range(1, n + 1):
		if (lab == j).sum() * cell >= 800:
			r, c = [int(v.mean()) for v in np.nonzero(lab == j)]
			bad.append('a rock face is drawn at [%d, %d] where the ground drops by less than %g m' % (cv.ee[r, c], cv.nn[r, c], H['face_drop_m']))

	import fords
	bad.extend(why for *_, why in fords.faults(sys.modules[__name__], W, cv, F))
	bridges = [p_['line'][k] for p_ in W['passages'] if p_['kind'] in ('bridge', 'causeway') for k in (0, -1)]
	step_ = 8.0; n_ = int(round(H['slope_over_m'] / step_)); worst_of = {}
	for wy in places['ways']['list']:
		pts = close_points(wy['line'], step_)
		ok = [at(q) is not None and bool(own[at(q)]) and F['beach'][at(q)] <= 0 and F['dland'][at(q)] > 24 and all(math.hypot(q[0] - b[0], q[1] - b[1]) > 70 for b in bridges) for q in pts]
		worst = 0.0; where = None
		for i in range(len(pts) - n_):
			if ok[i] and ok[i + n_]:
				sl = abs(float(h[at(pts[i + n_])]) - float(h[at(pts[i])])) / (step_ * n_)
				if sl > worst:
					worst = sl; where = [int(pts[i][0]), int(pts[i][1])]
		kind = wy.get('kind', 'road'); most = H['road_slope'] if kind == 'road' else H['path_slope']
		worst_of[kind] = max(worst_of.get(kind, 0.0), worst)
		if worst > most:
			bad.append('the %s %s climbs at %.2f over %d m near %s: %.2f at most' % (kind, wy.get('id', '?'), worst, H['slope_over_m'], where, most))
	print('%s, its ways: the steepest %d m of a road %.2f, of a path %.2f' % (map_id, H['slope_over_m'], worst_of.get('road', 0.0), worst_of.get('path', 0.0)))

	for name, t in places['towns'].items():
		if isinstance(t, dict):
			w0, s0, e0, n0 = t['plot']; inner = (cv.ee >= w0 + 16) & (cv.ee <= e0 - 16) & (cv.nn >= s0 + 16) & (cv.nn <= n0 - 16) & own
			if inner.any():
				print('%s, the plot of %s: %d m (from %.1f to %.1f)' % (map_id, name, round(float(np.median(h[inner]))), h[inner].min(), h[inner].max()))
				if float(h[inner].max() - h[inner].min()) > H['plot_level_m']:
					bad.append('the plot of %s is not level: its ground stands from %.1f to %.1f m' % (name, h[inner].min(), h[inner].max()))

	for j in order[:order.index(map_id)]:
		theirs = F['others'].get(j)
		if theirs is None:
			continue
		edge = own & ndi.binary_dilation(theirs & ~own, iterations=2)
		if edge.sum() < 12:
			continue
		Fj = fields(cv, W, j)
		_, (ri, ci) = ndi.distance_transform_edt(~Fj['own'], return_indices=True)
		edge &= (F['dland'] > 30) & (Fj['dland'][ri, ci] > 30)
		if edge.sum() < 12:
			continue
		gap = np.abs(h[edge] - Fj['h'][ri[edge], ci[edge]])
		print('%s, its border with %s: %d m of it; the two grounds stand %.1f m apart in the middle, %.1f m at the most' % (map_id, j, edge.sum() * cv.m / 2, float(np.median(gap)), float(gap.max())))
		if float(np.quantile(gap, 0.9)) > H['border_m']:
			r, c = [v[int(np.argmax(gap))] for v in np.nonzero(edge)]
			bad.append('its ground and the ground of %s do not meet along their border: %.0f m apart at [%d, %d]' % (j, float(gap.max()), cv.ee[r, c], cv.nn[r, c]))

	print('%s, the sea is 0: its land stands from %.1f m at the shore to %d m' % (map_id, float(h[own].min()), round(float(h[own].max()))))
	if float(h[own].min()) < 0:
		bad.append('its land goes %.1f m under the sea' % float(h[own].min()))
	return bad

SIGHT = '%s: %.1f%% of its ground in a large flat zone (half the directions open over %d m), %d m of open level ground seen on average, the widest level %d m across (%d points)'

def check(W, map_id=None, to=None):
	ids = [map_id] if map_id and map_id != W['id'] else [e['id'] for e in W['maps'] if not e.get('as_in')]
	total = 0
	for j in ids:
		bad = check_region(j, W, to=to)
		for b in bad:
			print('%s, does not hold: %s' % (j, b))
		print('%s: %d faults' % (j, len(bad)))
		total += len(bad)
	return total
