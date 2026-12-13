"""Derive mountain spines from regional input data."""
import json
import math
import os

import numpy as np
from scipy import ndimage as ndi

import mount_spine

FILE = 'spines.json'


def read(rd, j):
	path = os.path.join(rd.MAPS, j, FILE)
	if os.path.isfile(path):
		with open(path, encoding='ascii') as f:
			return json.load(f)


def range_axes(line, rule, cell):
	for k in rule['columns']:
		yield axis(line, rule, str(k), (k + .5) * cell, rule)
	for spur in rule.get('spurs', []):
		yield axis(line, rule, spur['id'], float(spur['east_m']), spur)


def axis(line, rule, suffix, east, size):
	foot = float(np.interp(east, [p[0] for p in line], [p[1] for p in line]))
	return dict(id=rule['id'] + '_' + suffix, centre=(east, foot + size['half_across_m']),
	 half_along=size['half_along_m'], half_across=size['half_across_m'], height=size['height_m'])


def recipe(rd, j, world):
	source = os.path.join(rd.MAPS, world['id'], 'ground.json')
	if os.path.isfile(source):
		with open(source, encoding='utf-8') as f:
			rules = json.load(f)
		own = rules['regions'].get(j, {}).get('closure', {})
		if own.get('inside'):
			return world['closure']['mountain']['line'], dict(rules['mounts']['closure'], **own), rules['grid']['square_m']


def axes(rd, j, world, policy):
	shape = rd.part(j, 'shape')
	beds = {}
	for q in shape['relief'].get('mounts', []):
		e, n = q['half_east'], q['half_north']
		if min(e, n) >= policy['minimum_half_m'] and max(e, n) >= policy['elongation'] * min(e, n):
			beds[q['id']] = dict(half=[e, n], dip=round(math.cos(q.get('turn', .4)), 5))
	closing = {}
	inside = recipe(rd, j, world)
	if inside:
		line, rule, cell = inside
		cv = rd.Canvas(rd.part(j, 'index')['frame']['box'], 2.)
		inland = rd.land_of(cv, shape)['land']


		pad = 2 * math.sqrt(2.) * cv.m
		for q in range_axes(line, rule, cell):
			e, n = q['half_along'], q['half_across']
			x, y = q['centre']

			left, right = np.interp([x - e, x + e], *np.array(line).T[:2])
			col = np.abs(cv.E - x) <= mount_spine.REACH * e + pad
			rows = inland[:, col].any(axis=1)
			south = float(cv.N[rows].max()) + pad - y if rows.any() else -n
			closing[q['id']] = dict(centre=[x, y], half=[e, n], dip=round(float(np.tanh((right - left) / n)), 5),
			 keep_south_m=round(max(-n, south), 3))
	return dict(policy=policy, beds=beds, closing=closing)


def mend(rd, j, world, request):
	old = read(rd, j)
	if not old and not request:
		return
	policy = old['policy'] if old else dict(minimum_half_m=150, elongation=1.3)
	now = axes(rd, j, world, policy)
	if now != old:
		with open(os.path.join(rd.MAPS, j, FILE), 'w', encoding='ascii', newline='\n') as f:
			json.dump(now, f, indent='\t')
			f.write('\n')


def check_warp(spine):
	e, n = spine['half']
	if not (0 < e and 0 < n and abs(spine['dip']) <= 1):
		return False
	points = np.linspace(-.75, .75, 81)
	u, v = np.meshgrid(points, points)
	x, y = mount_spine.warp(u * e, v * n, spine)
	a, b = np.gradient(x / e, points[1] - points[0])
	c, d = np.gradient(y / n, points[1] - points[0])
	r = np.hypot(u, v)
	held = (r < .12) | (r > mount_spine.REACH)
	return bool(np.all(b * c - a * d > 0) and np.all(x[held] == u[held] * e) and np.all(y[held] == v[held] * n))


def check(rd, j, world):
	got = read(rd, j)
	if not got:
		return []
	if axes(rd, j, world, got['policy']) != got:
		return ['massif spines disagree with the mountain axes: run atlas.py change --map ' + j]
	return ['the spine of %s folds a cell or moves the summit or foot' % name
	 for part in ('beds', 'closing') for name, spine in got[part].items() if not check_warp(spine)]


def closure(cv, h, inside_m, closing):
	out = h.copy()
	for spine in closing.values():
		x, y = spine['centre']
		c = cv.win(x, y, max(spine['half']) * mount_spine.REACH)
		if c is None:
			continue
		dx, dy = cv.ee[c] - x, cv.nn[c] - y
		px, py = mount_spine.warp(dx, dy, spine)
		use = ((px != dx) | (py != dy)) & (inside_m[c] > 0)
		if not use.any():
			continue
		scale = np.clip(inside_m[c][use] / spine['half'][1] * 4., 0, 1)
		scale = scale * scale * (3. - 2. * scale)
		row, col = np.nonzero(use)
		coords = (row + c[0].start - scale * (py[use] - dy[use]) / cv.m,
		 col + c[1].start + scale * (px[use] - dx[use]) / cv.m)
		out[c][use] = ndi.map_coordinates(h, coords, order=1, mode='nearest')
	return out
