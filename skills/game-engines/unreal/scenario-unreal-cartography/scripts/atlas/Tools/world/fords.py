"""Locate crossings and check their approach slopes against a supplied water recipe."""
import json
import math
import os

import numpy as np


FILE = 'fords.json'


def checked_water(recipe, source):
	for key in ('water.ford_m', 'water.by_width.ford.bank_slope'):
		value = recipe
		for part in key.split('.'):
			value = value.get(part) if isinstance(value, dict) else None
		if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
			raise SystemExit('%s: W11 needs a positive finite number for %s' % (source, key))
	return recipe['water']


def water_rule(rd, W, required=False):
	for world in (W['id'], rd.reference()):
		path = os.path.join(rd.MAPS, world, 'ground.json')
		if os.path.isfile(path):
			return checked_water(rd.part(world, 'ground'), path)
	if required:
		raise SystemExit('%s: W11 needs ground.json in this world or its reference' % W['id'])
	return None


def crossings(line, river):
	def cross(a, b):
		return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
	a = np.asarray(line, float)[:, None, :]
	c = np.asarray(river, float)[None, :, :]
	v, w = np.diff(a, axis=0), np.diff(c, axis=1)
	d = c[:, :-1] - a[:-1]
	det = cross(v, w)
	det[abs(det) < 1e-9] = np.nan
	u, t = cross(d, w) / det, cross(d, v) / det
	for i, j in zip(*np.where((u >= 0) & (u < 1) & (t >= 0) & (t < 1))):
		dx, dy = w[0, j]
		yield i, a[i, 0] + v[i, 0] * u[i, j], np.array([-dy, dx]) / math.hypot(dx, dy)


def steep(cv, h, at, normal, rule):
	slope = rule['by_width']['ford']['bank_slope']
	reach = 3 * rule['ford_m']
	z = float(h[cv.at(at)])
	for sign in (-1, 1):
		edge = at + sign * reach * normal
		top = float(h[cv.at(edge)])
		rise = top - float(h[cv.at((edge + at) / 2)])
		if top - z > slope * (reach + cv.m / 2) and rise > slope * (reach / 2 + cv.m / 2):
			return 'the bank towards [%d, %d] rises %.1f m in %g m and still climbs at %.2f (ford %.2f)' % (
			 *edge, top - z, reach, rise / (reach / 2), slope)


def faults(rd, W, cv, F):
	rule = water_rule(rd, W)
	if not rule:
		return
	for rid, r in F['shape']['water'].get('rivers', {}).items():
		course = rd.close_points(r['line'])
		for way in F['places']['ways']['list']:
			if way.get('bridge', {}).get('river') == rid:
				continue
			for i, at, normal in crossings(way['line'], course):
				reason = steep(cv, F['h'], at, normal, rule)
				if reason:
					yield way, rid, i, at, 'way %s, ford of %s at [%d, %d]: %s' % (way['id'], rid, *at, reason)


def around(lobe, a, b, clearance):
	x, y, rx, ry = lobe
	rx += clearance
	ry += clearance
	angle = lambda p: math.atan2((p[1] - y) / ry, (p[0] - x) / rx)
	start = angle(a)
	def tangent(p):
		return math.acos(1.0 / max(1.0, math.hypot((p[0] - x) / rx, (p[1] - y) / ry)))
	for sign in (1, -1):
		t0 = start + sign * tangent(a)
		delta = ((angle(b) - start) * sign) % math.tau - tangent(a) - tangent(b)
		if delta <= 0:
			continue
		steps = max(1, math.ceil(delta / (math.pi / 6)))
		yield [[round(x + rx * math.cos(t)), round(y + ry * math.sin(t))]
		 for t in np.linspace(t0, t0 + delta * sign, steps + 1)]


def route(rd, W, cv, F, way, rid, i, at):
	rule = water_rule(rd, W)
	water = F['shape']['water']
	course = rd.close_points(water['rivers'][rid]['line'])
	H = W['rules']['heights']
	limit = H['road_slope' if way.get('kind', 'road') == 'road' else 'path_slope']
	line = way['line']
	span = rule['ford_m']
	left, right = i, i + 1
	while left > 0 and math.dist(line[left], at) < span:
		left -= 1
	while right < len(line) - 1 and math.dist(line[right], at) < span:
		right += 1

	def fits(points, count):
		segment = [line[left]] + points + [line[right]]
		hits = list(crossings(segment, course))
		if len(hits) != count or any(steep(cv, F['h'], p, n, rule) for _, p, n in hits):
			return False
		for other, r in water['rivers'].items():
			if other != rid and list(crossings(segment, rd.close_points(r['line']))):
				return False

		legs = np.diff(line[max(0, left-1):left+1] + points + line[right:right+2], axis=0)
		if any(np.dot(a, b) <= 0 for a, b in zip(legs, legs[1:])):
			return False
		samples = rd.close_points(segment, cv.m)
		if any(not F['own'][cv.at(p)] or F['fresh'][cv.at(p)] for p in samples):
			return False
		n = round(H['slope_over_m'] / cv.m)
		return all(abs(float(F['h'][cv.at(p)]) - float(F['h'][cv.at(q)])) <= limit * math.dist(p, q)
		 for p, q in zip(samples, samples[n:]))

	def changed(points):
		return line[:left+1] + points + line[right:]

	for p in sorted(course, key=lambda p: math.dist(at, p)):
		if math.dist(at, p) > 2.5 * span:
			break
		points = [[round(v) for v in p]]
		if fits(points, 1):
			return changed(points)
	for lake in water.get('lakes', []):
		for lobe in lake['lobes']:
			x, y, rx, ry = lobe
			if math.hypot((course[0][0] - x) / rx, (course[0][1] - y) / ry) > 1.15 or math.dist(at, course[0]) > 2.5 * span:
				continue


			def anchors(start, direction):
				yield start
				while 0 < start < len(line) - 1 and math.hypot((line[start][0] - x) / (rx + 2 * span), (line[start][1] - y) / (ry + 2 * span)) < 1:
					start += direction
					yield start
			pairs = [(a, b) for a in anchors(left, -1) for b in anchors(right, 1)]
			for left, right in sorted(pairs, key=lambda pair: pair[1] - pair[0]):
				options = []
				for margin in (span, 1.5 * span, 2 * span):
					for points in around(lobe, line[left], line[right], margin):
						if fits(points, 0):
							options.append(changed(points))
				if options:
					return min(options, key=lambda path: sum(map(math.dist, path, path[1:])))


def mend(rd, map_id, W):
	path = os.path.join(rd.MAPS, map_id, FILE)
	if not water_rule(rd, W) or os.path.isfile(os.path.join(rd.MAPS, map_id, 'frozen.json')):
		return 0
	cv = rd.Canvas(rd.part(map_id, 'index')['frame']['box'], 4.0)
	F = rd.fields(cv, W, map_id, raw_ways=True)
	out = {}
	for way, rid, i, at, why in faults(rd, W, cv, F):
		print(why)
		line = route(rd, W, cv, F, way, rid, i, at)
		if not line or way['id'] in out:
			print('No safe local route for this way. The crossing needs review.')
			return 1
		out[way['id']] = dict(original=way['line'], line=line, river=rid)
	if out:
		data = dict(doc='Written by atlas.py mend. A way round a bank too steep to ford, only while its authored line matches original.', ways=out)
		if not os.path.exists(path) or rd.part(map_id, 'fords') != data:
			with open(path, 'w', encoding='utf-8', newline='\n') as f:
				f.write(json.dumps(data, indent='\t') + '\n')
	elif os.path.exists(path):
		os.remove(path)
	return 0
