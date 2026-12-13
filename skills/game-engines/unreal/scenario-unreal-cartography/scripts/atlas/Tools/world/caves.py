"""Process cave entrance requests and topographic constraints."""
import json
import math
import os

import numpy as np
from scipy import ndimage as ndi


REQUESTS = 'caves.json'
SITES = 'mouths.json'
CELL = 4.0


def read(rd, map_id, name):
	if name == REQUESTS:
		path = os.path.join(rd.MAPS, name)
		if not os.path.isfile(path):
			return []
		with open(path, encoding='utf-8') as f:
			return json.load(f)['by_map'].get(map_id, [])
	path = os.path.join(rd.MAPS, map_id, name)
	if not os.path.isfile(path):
		return []
	return rd.part(map_id, name[:-5])['list']


def approach(cv, F, clear, at, target, limit):
	dist = math.dist(at, target)
	count = max(1, math.ceil(2 * dist / cv.m))
	last = None
	worst = 0.0
	for i in range(count + 1):
		x, y = cv.px([a + (b - a) * i / count for a, b in zip(at, target)])
		p = (math.floor(y), math.floor(x))
		if p == last:
			continue
		r, c = p
		if not (0 <= r < cv.H and 0 <= c < cv.W and clear[p]):
			return None
		if last is not None:
			if not clear[r, last[1]] or not clear[last[0], c]:
				return None
			s = abs(float(F['h'][p]) - float(F['h'][last])) / (cv.m * math.dist(last, p))
			if s > limit:
				return None
			worst = max(worst, s)
		last = p
	return worst


def fit(rd, cv, F, req, clear, slope, occupied, fine):
	blocks = [b['id'] for b in F['shape']['relief']['plateaus']]
	if req['block'] not in blocks:
		raise ValueError('unknown cave block ' + req['block'])
	block = F['block'] == blocks.index(req['block'])
	ways = {w['id']: rd.close_points(w['line'], cv.m) for w in F['places']['ways']['list'] if w.get('id') in req['ways']}
	if not ways or set(ways) != set(req['ways']):
		raise ValueError('unknown or missing cave approach')
	if req['size'] not in ('small', 'medium', 'large') or not req['reason'].strip() or not req['id'].strip():
		raise ValueError('cave needs id, size and reason')
	lo, aim, hi = req['detour_m']
	if not (0 < lo <= aim <= hi and 0 < req['rise_m'] and 0 < req['back_m']):
		raise ValueError('invalid cave search distances')
	face = F['face'] > 0


	candidates = clear & ~block & ndi.binary_dilation(face | block, np.ones((3, 3), bool), iterations=2)
	paths = [(wid, np.asarray(ways[wid], dtype=float)) for wid in sorted(ways)]
	ranked = []
	for r, c in zip(*np.nonzero(candidates)):
		at = [float(cv.E[c]), float(cv.N[r])]
		if any(math.dist(at, p) < lo for p in occupied):
			continue
		near = []
		for wid, points in paths:
			delta = points - at
			d = np.hypot(delta[:, 0], delta[:, 1])
			if d.min() < lo:
				near = []
				break
			for j in np.flatnonzero(d <= hi):
				near.append((float(d[j]), wid, points[j]))
		if not near:
			continue
		foot = float(F['h'][r, c])
		for dr, dc in ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)):
			step = cv.m * math.hypot(dr, dc)
			n = math.floor(req['back_m'] / step)
			i, j = r + dr * n, c + dc * n
			if not (n and 0 <= i < cv.H and 0 <= j < cv.W and block[i, j]):
				continue


			if n < 2 or not clear[r + dr, c + dc] or abs(F['h'][r + dr, c + dc] - foot) > slope * step:
				continue
			if F['h'][r + dr * 2, c + dc * 2] - foot < step:
				continue
			if not all(F['own'][r + dr * t, c + dc * t] and (face[r + dr * t, c + dc * t] or block[r + dr * t, c + dc * t]) for t in range(2, n + 1)):
				continue
			rise = float(F['h'][i, j]) - foot
			if rise < req['rise_m']:
				continue
			for d, wid, p in near:

				dot = ((p[0] - at[0]) * -dc + (p[1] - at[1]) * dr) / (d * math.hypot(dr, dc))
				if dot < 0.5:
					continue
				score = abs(d - aim) + (1 - dot) * aim
				bearing = round(math.degrees(math.atan2(-dc, dr)) % 360)
				ranked.append((score, -rise, at, bearing, wid, p.tolist(), d))
	for _, neg_rise, at, bearing, wid, target, d in sorted(ranked):
		grade = approach(cv, F, clear, at, target, slope)
		if grade is not None and fine:
			other = approach(*fine, at, target, slope)
			if other is None:
				continue
			grade = max(grade, other)
		if grade is not None:
			return dict(id=req['id'], kind='cave', size=req['size'], block=req['block'], reason=req['reason'], label=req['label'],
			 at=at, facing_deg=bearing, direction='both', rise_m=round(-neg_rise, 3), way=wid,
			 approach=[round(v, 6) for v in target], way_m=round(d, 3), grade=round(grade, 4))
	raise ValueError('no dry reachable foot of ' + req['block'])


def free(rd, cv, F):
	rivers = F['shape']['water'].get('rivers', {})
	wet = F['fresh'] | F['pools'] | ~F['own'] | (F['h'] <= 0)
	if rivers:
		wet |= cv.mask(lambda d: [d.line(cv.line(rd.rm.smooth(r['line'])), fill=255, width=cv.w(r['width_m'] + 4, 2)) for r in rivers.values()])
	return ~(ndi.binary_dilation(wet) | F['town'] | (F['face'] > 0) | (F['cut'] > 0.3))


def solve(rd, cv, F, requests, slope, fine=None):
	clear = free(rd, cv, F)
	places = F['places']
	occupied = [p['at'] for p in places['signs']['list'] + places.get('hollows', {}).get('list', [])]
	seen = set(places['key_places']) | {s.get('id') for s in places['signs']['list'] + places.get('hollows', {}).get('list', [])}
	out = []
	for req in sorted(requests, key=lambda a: a['id']):
		if req['id'] in seen:
			raise ValueError('duplicate cave id ' + req['id'])
		site = fit(rd, cv, F, req, clear, slope, occupied, fine)
		out.append(site)
		occupied.append(site['at'])
		seen.add(site['id'])
	return out


def resolve(rd, map_id, W, cv=None, F=None):
	requests = read(rd, map_id, REQUESTS)
	if not requests:
		return []
	languages = rd.words.project_languages(rd.part('', 'atlas'))
	for req in requests:
		rd.words.require_caption(req.get('label'), languages, 'cave')
	if cv is None or cv.m != CELL:
		cv = rd.Canvas(rd.part(map_id, 'index')['frame']['box'], CELL)
		F = rd.fields(cv, W, map_id)
	sub = rd.Canvas(cv.box, CELL / 2)
	G = rd.fields(sub, W, map_id)
	return solve(rd, cv, F, requests, W['rules']['heights']['path_slope'], (sub, G, free(rd, sub, G)))


def mend(rd, map_id, W):
	path = os.path.join(rd.MAPS, map_id, SITES)
	try:
		sites = resolve(rd, map_id, W)
	except (ValueError, KeyError) as err:
		print('%s: cave rule does not hold: %s' % (map_id, err))
		return 1
	if not sites and os.path.isfile(path):
		os.remove(path)
	elif sites and sites != read(rd, map_id, SITES):
		with open(path, 'w', encoding='utf-8', newline='\n') as f:
			json.dump(dict(doc='Surface entrances from atlas.py change. Metres east and north, degrees clockwise from north. No interior.', list=sites), f, indent='\t')
			f.write('\n')
	return 0


def check(rd, map_id, W, cv, F):
	try:
		sites = resolve(rd, map_id, W, cv, F)
		if sites != read(rd, map_id, SITES):
			return ['stale cave sites, run atlas.py change']
	except (ValueError, KeyError) as err:
		return ['cave rule: %s' % err]
	for s in sites:
		print('%s: %s at %s facing %d deg, %.2f m of rock, %.2f m to %s at %.3f grade' % (
		 map_id, s['id'], s['at'], s['facing_deg'], s['rise_m'], s['way_m'], s['way'], s['grade']))
	return []
