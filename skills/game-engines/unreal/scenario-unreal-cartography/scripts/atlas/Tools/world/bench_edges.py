"""Derive stable bench boundaries and grades for stepped terrain."""
import json
import math
import os

import numpy as np
from scipy.spatial import cKDTree


def rule(rd, name):
	path = os.path.join(rd.MAPS, name, rd.SHELVES)
	if os.path.isfile(path):
		with open(path, encoding='utf-8') as f:
			return json.load(f).get('benches')


DEFAULT = dict(reach_m=160, retreat_m=32, narrow_share=0.105, keep_share=0.89, protect_m=20, spring_m=200)


def area(ring):
	p = np.asarray(ring, float)
	q = np.roll(p, -1, axis=0)
	return float(np.sum(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0])) * 0.5


def simple(ring):
	p = np.asarray(ring, float)
	q = np.roll(p, -1, axis=0)
	lo, hi = np.minimum(p, q), np.maximum(p, q)
	def side(a, b, x):
		return (b[0] - a[0]) * (x[:, 1] - a[1]) - (b[1] - a[1]) * (x[:, 0] - a[0])
	for i, (a, b) in enumerate(zip(p, q)):
		if np.all(a == b):
			return False
		j = np.arange(i + 2, len(p) - int(i == 0))
		j = j[np.all((lo[j] <= hi[i]) & (hi[j] >= lo[i]), axis=1)]
		for k in j:
			if np.prod(side(a, b, p[[k, (k + 1) % len(p)]])) <= 0 and np.prod(side(p[k], q[k], np.array([a, b]))) <= 0:
				return False
	return True


def guard(rd, shape, places, controls):
	points, sources = [], []
	for line in places.get('ways', {}).get('list', []):
		points.extend(rd.close_points(line['line']))
	water = shape.get('water', {})
	for river in water.get('rivers', {}).values():
		if isinstance(river, dict) and 'line' in river:
			points.extend(rd.close_points(river['line']))
			sources.append(river['line'][0])
	for q in places.get('key_places', {}).values():
		if isinstance(q, dict) and q.get('at'):
			points.append(q['at'][:2])
	for block in shape['relief'].get('plateaus', []):
		points.extend(q[:2] for q in block.get('ramps', []))
	if 'outline' in shape.get('land', {}):
		points.extend(rd.closed(shape['land']['outline'], 24))
	tree = cKDTree(points) if points else None
	boxes = [t['plot'] for t in places.get('towns', {}).values() if isinstance(t, dict) and 'plot' in t]
	crops = []
	for field in places.get('fields', {}).get('list', []):
		x, y = zip(*field)
		crops.append((min(x), min(y), max(x), max(y)))
	wet = []
	for lake in water.get('lakes', []):
		for e, n, x, y in lake['lobes']:
			wet.append((e - x, n - y, e + x, n + y))
	for e, n, r in water.get('pools', []):
		wet.append((e - r, n - r, e + r, n + r))
	def distance(a, apron=0, free=False):
		d = tree.query(a)[0] if tree else np.full(len(a), np.inf)


		for e, n in sources:
			d = np.minimum(d, np.hypot(a[:, 0] - e, a[:, 1] - n) - controls['spring_m'])
		for w, s, e, n in boxes:
			d = np.minimum(d, np.hypot(a[:, 0] - a[:, 0].clip(w, e), a[:, 1] - a[:, 1].clip(s, n)))
		for w, s, e, n in wet:
			d = np.minimum(d, np.hypot(a[:, 0] - a[:, 0].clip(w, e), a[:, 1] - a[:, 1].clip(s, n)) - apron)
		if free:
			return d
		for w, s, e, n in crops:
			d = np.minimum(d, np.hypot(a[:, 0] - a[:, 0].clip(w, e), a[:, 1] - a[:, 1].clip(s, n)) - apron)
		return d
	return distance


def retreat(block, levels, distance, controls):
	before = block['outline']
	ring = np.array(before, float)
	mass = abs(area(ring))
	if mass == 0 or not simple(ring):
		raise ValueError('invalid bed outline: %s' % block['id'])

	if area(ring) < 0:
		ring = ring[::-1]
	ring = np.roll(ring, -min(range(len(ring)), key=lambda k: tuple(ring[k])), axis=0)
	edges = np.roll(ring, -1, axis=0) - ring
	length = np.linalg.norm(edges, axis=1)
	unit = edges / length[:, None]
	narrow = min(np.ptp(ring @ np.array([-v[1], v[0]])) for v in unit)
	cap = min(controls['retreat_m'], narrow * controls['narrow_share'])
	if cap < 4:
		return before


	lower = [(np.array([e, n]), block['top_m'] - z, radius) for e, n, z, radius in levels if z < block['top_m']]
	if not lower:
		return before
	apron = block.get('lobes_m', 36) + block.get('teeth_m', 12) + block.get('gully_m', 60) + block.get('talus_m', 14)
	dip = math.radians(block.get('dips_to', 0))
	down = np.array([math.sin(dip), math.cos(dip)]) if 'low_m' in block else np.zeros(2)
	pts = []
	def put(p, change, spur=False):
		pts.append((p, change, spur))
	for i, p in enumerate(ring):
		t = unit[i]
		inside = np.array([-t[1], t[0]])
		span = length[i]
		convex = float(-unit[i - 1] @ inside)
		arm = min(2.2 * cap, 0.32 * min(span, length[i - 1]))
		if convex > 0.2:

			put(p, (t - unit[i - 1]) * min(arm * 0.48, cap * 0.65))
		else:
			put(p, np.zeros(2))
		if span < 40:
			continue


		limits = [0.0, span]
		if span > 1.5 * controls['reach_m']:
			for dest, fall, radius in sorted(lower, key=lambda q: q[1] / (q[2] + np.linalg.norm(q[0] - p)), reverse=True):
				along = float((dest - p) @ t)
				if 0 < along < span and min(abs(along - x) for x in limits) > 0.55 * controls['reach_m']:
					limits.append(along)
		limits.sort()
		for start, stop in zip(limits, limits[1:]):
			a, run = p + t * start, stop - start
			mid = a + t * (0.5 * run)
			outlets, backed = [], []
			for dest, fall, radius in lower:
				d = dest - mid
				cross = -d @ inside
				if cross > 0:
					outlets.append((fall * cross / (d @ d + radius * radius), float(d @ t), cross))
				else:
					backed.append((fall / (d @ d + radius * radius), float(d @ t), -cross))
			pull, along, cross = max(outlets or backed)
			if not outlets:
				pull = 0.0
			lean = along / max(math.hypot(cross, along), 1.0)
			incision = min(0.20 * run, cap) * (0.42 + 0.58 * min(1.0, pull * controls['reach_m'] / 2))
			incision *= 1.0 - 0.22 * float(down @ inside)


			f = np.linspace(0.32, 0.68, 7)
			samples = a + t * (run * f[:, None])
			room = distance(samples, apron) - controls['protect_m']


			spur = False
			clear = distance(samples, apron, free=True) - controls['protect_m']
			if max(room) <= 0 and max(clear) > 0:
				spur_room = np.where(distance(samples + cap * inside) < distance(samples - cap * inside), clear, 0)
				if max(spur_room) > 0:
					room = spur_room
					spur = True
			best = int(np.argmax(np.minimum(room, cap) - cap * np.abs(f - (0.5 + 0.16 * lean))))
			centre = f[best]
			splay = min(0.52, max(0.13, cross / (cross + run) * 0.6))
			for f, share in ((centre * (0.50 - splay * 0.76), 0), (centre * (1 - splay), 0.72 - 0.12 * lean), (centre, 1),
			  (centre + (0.58 - splay) * (1 - centre), 0.65 + 0.16 * lean), (centre + (0.9 - splay * 0.65) * (1 - centre), 0)):
				put(a + t * (run * f), inside * (incision * share * (-0.75 if spur else 1)), spur)
	plain, delta, spurs = (np.array(a) for a in zip(*pts))
	outer = distance(plain, apron, free=True)
	guarded = distance(plain, apron)

	away = spurs & (distance(plain + delta, apron) > guarded)
	room = np.maximum(0, np.where(away, outer, guarded) - controls['protect_m'])
	delta *= np.minimum(1, room / np.maximum(1, np.linalg.norm(delta, axis=1)))[:, None]


	for factor in (1, 0.5, 0.25):
		after = np.round(plain + factor * delta, 2)
		if np.max(np.linalg.norm(after - plain, axis=1)) < 1:
			return before
		out = []
		for i, q in enumerate(after):
			if not np.any(delta[i]) and not np.any(delta[i - 1]) and not np.any(delta[(i + 1) % len(plain)]):
				if not np.any(np.all(ring == plain[i], axis=1)):
					continue
			out.append(q.tolist())
		if simple(out) and controls['keep_share'] * mass <= area(out) <= (2 - controls['keep_share']) * mass:
			return out
	raise ValueError('cannot retain a simple working core for bed %s' % block['id'])


def weather(rd, shape, places, controls):
	if not controls:
		return {}
	if set(controls) != set(DEFAULT) or min(controls.values()) <= 0 or max(controls['keep_share'], controls['narrow_share']) >= 1:
		raise ValueError('invalid bench retreat rule')
	R = shape['relief']
	steps = {s for mount in R.get('mounts', []) for s in mount.get('steps', [])}
	def runs(ring):
		return {frozenset((tuple(a), tuple(b))) for a, b in zip(ring, ring[1:] + ring[:1])}
	joins = runs(shape.get('land', {}).get('outline', []))
	distance = guard(rd, shape, places, controls)
	out = {}
	for b in R.get('plateaus', []):
		if b.get('sunk') or b['id'] in steps or 'top_m' not in b:
			continue


		if joins & runs(b['outline']):
			continue
		after = retreat(b, R['levels'], distance, controls)
		if after != b['outline']:
			out[b['id']] = {'outline': after, 'from': b['outline'], 'retained': round(abs(area(after) / area(b['outline'])), 5)}
	return out


def expected(rd, name, controls):
	with open(os.path.join(rd.MAPS, name, 'shape.json'), encoding='utf-8') as f:
		return weather(rd, json.load(f), rd.part(name, 'places', raw_ways=True), controls)


def check(rd, name):
	controls = rule(rd, name)
	if controls is None:
		return []
	got = {k: v for k, v in rd.shelves_of(name).items() if 'retained' in v}
	if got != expected(rd, name, controls):
		return ['bench edges do not match the bed, drainage or guards. Run atlas.py change --map %s' % name]
	if got:
		print('%s: %d exposed beds recut, least retained area %.2f%%' % (name, len(got), 100 * min(v['retained'] for v in got.values())))
	return []
