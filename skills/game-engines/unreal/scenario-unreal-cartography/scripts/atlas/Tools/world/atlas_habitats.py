"""Draw reproducible woodland footprints from habitat data."""
import copy
import json
import os

import numpy as np
from scipy import ndimage as ndi


CODES = {'open': 0, 'thicket': 1, 'snags': 2, 'canopy': 3}


def step_height(relief, habitat):
	levels = [p[2] for p in relief['levels']]
	tops = {p['id']: p['top_m'] for p in relief['plateaus']}
	ledge = habitat['ledge']
	if ledge not in tops or not levels or tops[ledge] <= np.median(levels):
		raise ValueError('the reference ledge must stand above the background level')
	return float(tops[ledge] - np.median(levels))


def validate(woods, shape):
	rule = woods['habitat']
	step_height(shape['relief'], rule)
	if woods.get('stands') or woods.get('blobs'):
		raise ValueError('use one source of habitat sites')
	if rule['background'] not in ('snags', 'thicket') or len(rule['reason']) < 20:
		raise ValueError('the background needs its own non-canopy role and reason')
	if set(rule['bare']) - {b['id'] for b in shape['relief']['plateaus']}:
		raise ValueError('unknown bare bed')
	if set(rule['countries']) - set(shape['countries']['list']):
		raise ValueError('unknown background country')
	seen = set()
	for patch in rule['patches']:
		if not patch['id'] or patch['id'] in seen or len(patch['reason']) < 20:
			raise ValueError('each habitat patch needs a distinct id and a reason')
		seen.add(patch['id'])
		if patch['role'] not in ('thicket', 'snags', 'canopy') or len(patch['disk']) != 3 or patch['disk'][2] <= 0:
			raise ValueError('invalid habitat role or footprint')


def bind(path, shape, request):
	path = os.fspath(path)
	with open(path, encoding='utf-8') as f:
		raw = f.read()
		data = json.loads(raw)
	woods = data['woods']
	old = woods.get('habitat')
	patches = request['patches']
	if old:
		sites = {s['id']: s['disk'] for s in old['patches']}
		if sites.keys() != {s['id'] for s in patches}:
			raise ValueError('bind the same habitat ids on a repeat')
		disks = [sites[s['id']] for s in patches]
	else:
		disks = woods['blobs']
	if len(patches) != len(disks):
		raise ValueError('every original grove needs one role in source order')
	rule = dict(request, patches=[dict(s, disk=q) for s, q in zip(patches, disks)])
	woods.pop('blobs', None)
	woods.update(habitat=rule, doc='Habitat patches keep the original [east, north, radius] in metres. Only canopy is forest. The background keeps its own role outside the patches. The local rise spans the median low control to the named bed.')
	validate(woods, shape)
	if old != rule:
		start = raw.index('{', raw.index('"woods"') + len('"woods"'))
		_, end = json.JSONDecoder().raw_decode(raw, start)
		new = json.dumps(woods, indent='\t', ensure_ascii=False).replace('\n', '\n\t')
		if json.loads(raw[:start] + new + raw[end:]) != data:
			raise ValueError('ambiguous woods entry')
		with open(path + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
			f.write(raw[:start] + new + raw[end:])
		os.replace(path + '.tmp', path)


def projection(cv, source_box):
	view = copy.copy(cv)
	view.habitat_frame = source_box
	return view


def classify(cv, rule, candidate, lab, names, plateaus, block, excluded):
	allowed = candidate & ~excluded
	for i, bed in enumerate(plateaus):
		if bed['id'] in rule['bare']:
			allowed &= block != i
	cover = np.zeros(allowed.shape, np.uint8)
	cover[allowed & np.isin(lab, [names.index(c) for c in rule['countries']])] = CODES[rule['background']]

	score = np.ones(cover.shape, np.float32)
	owner = np.zeros(cover.shape, np.int32)
	patches = sorted(rule['patches'], key=lambda p: p['id'])
	frame = getattr(cv, 'habitat_frame', None)
	for i, patch in enumerate(patches, 1):
		e, n, radius = patch['disk']
		zone = cv.win(e, n, radius)
		if frame is not None:
			west, south, east, north = frame
			if e + radius <= west or e - radius >= east or n + radius <= south or n - radius >= north:
				raise ValueError('habitat patch outside the frame: ' + patch['id'])
			if zone is None:
				continue
		elif zone is None:
			raise ValueError('habitat patch outside the frame: ' + patch['id'])
		d = ((cv.ee[zone] - e) ** 2 + (cv.nn[zone] - n) ** 2) / radius ** 2
		take = allowed[zone] & (d < score[zone])
		score[zone][take] = d[take]
		cover[zone][take] = CODES[patch['role']]
		owner[zone][take] = i
	counts = np.bincount(owner.ravel(), minlength=len(patches) + 1)
	return cover, {p['id']: int(counts[i]) for i, p in enumerate(patches, 1)}


def check(cv, F, level, dry, rise_rule, wood_rule):
	rule = F['places']['woods']['habitat']
	cover = F['habitat']
	height = step_height(F['shape']['relief'], rule)

	high = dry & ~F['pools'] & (F['block'] >= 0) & (F['h'] - level >= height)
	walk = dry & ~F['pools']
	far = cv.dist(high)[walk] if high.any() else []
	reach = float(np.quantile(far, 0.9)) if len(far) else float('inf')
	dense = cover == CODES['canopy']
	depth = float(ndi.distance_transform_edt(dense).max() * cv.m)
	print('  local ledge %s: %.2f m above country, 90th percentile %.1f m, canopy depth %.1f m' % (
	 rule['ledge'], height, reach, depth))
	print('  habitat ha: ' + ', '.join('%s %.2f' % (k, (cover == v).sum() * cv.m ** 2 / 1e4)
	 for k, v in CODES.items() if v))
	bad = []
	if reach > rise_rule['within_m']:
		bad.append('no nearby exposed ledge across a tenth of dry ground (%.1f m)' % reach)
	if depth > wood_rule['dense_reach_m']:
		bad.append('dense canopy deeper than its permitted reach (%.1f m)' % depth)
	for patch in rule['patches']:
		if patch['role'] == 'canopy' and not F['habitat_cells'][patch['id']]:
			bad.append('no viable canopy in ' + patch['id'])
	return bad
