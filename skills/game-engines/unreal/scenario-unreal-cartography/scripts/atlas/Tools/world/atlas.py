"""Validate, render, compare and export a regional map workspace."""
import argparse
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STATES = ('draft', 'proposal', 'in_use', 'in_production')
FROZEN = ('in_use', 'in_production')
SIDES = ('north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west')
CLOSURES = ('sea', 'mountain', 'mist')
BORDERS = {'sea': ('coast',), 'region': ('arm', 'land', 'rock_face'), 'closure': CLOSURES}
CONSTRAINTS = {
 'closed_edge': ('side', 'by', 'ways_through'),
 'seen_from': ('what', 'from'),
 'keep': ('what',),
 'level_ground': ('what',),
 'apart': ('what', 'from', 'least_m'),
 'reuses_elements_of': ('what',),
 'no_enemy_zone': ('around', 'radius_m')}
ENEMY_SIGNS = ('camp', 'elite', 'group', 'den')
LOCK = 'frozen.json'
LOCK_CELL = 4.0
LOCK_TILE = 32

def load(path):
	with open(path, encoding='utf-8') as f:
		return json.load(f)

def sha(path):
	with open(path, 'rb') as f:
		data = f.read()
	if path.endswith('.json'):
		data = data.replace(b'\r\n', b'\n')
	return hashlib.sha256(data).hexdigest()

# ---------------------------------------------------------------- the brief: its form
def brief_faults(B):
	bad = []
	def say(where, what):
		bad.append('%s: %s' % (where, what))
	def pair(v, kind=(int, float)):
		return isinstance(v, list) and len(v) == 2 and all(isinstance(x, kind) and not isinstance(x, bool) for x in v) and v[0] <= v[1]
	if not isinstance(B, dict):
		return ['the brief is not an object']
	if B.get('format') != 1:
		say('format', 'is %r: this tool reads the format 1' % B.get('format'))
	Wd = B.get('world')
	if not isinstance(Wd, dict):
		return bad + ['world: is missing (its id, its frame, what closes it)']
	if not isinstance(Wd.get('id'), str) or not Wd.get('id'):
		say('world.id', 'is missing')
	fr = Wd.get('frame')
	if not isinstance(fr, dict):
		say('world.frame', 'is missing (unit, axes, origin, sea_level_m)')
	else:
		if fr.get('unit') != 'm':
			say('world.frame.unit', 'is %r: every measure of a map is in metres ("m")' % fr.get('unit'))
		if fr.get('axes') != ['east', 'north']:
			say('world.frame.axes', 'is %r: a point is [east, north]' % fr.get('axes'))
		if not isinstance(fr.get('origin'), str) or not fr.get('origin'):
			say('world.frame.origin', 'is missing: say in words what the point [0, 0] is, so that the engine and the map share it')
		if fr.get('sea_level_m') != 0:
			say('world.frame.sea_level_m', 'is %r: the sea is the zero of every height' % fr.get('sea_level_m'))
	closures = {}
	for i, c in enumerate(Wd.get('closures', [])):
		where = 'world.closures[%d]' % i
		if not isinstance(c, dict) or not isinstance(c.get('id'), str):
			say(where, 'has no id'); continue
		if c['id'] in closures:
			say(where, 'the id %s is written twice' % c['id'])
		closures[c['id']] = c
		if c.get('kind') not in CLOSURES:
			say(where, 'its kind is %r: one of %s' % (c.get('kind'), ', '.join(CLOSURES)))
		if c.get('side') not in SIDES:
			say(where, 'its side is %r: one of %s' % (c.get('side'), ', '.join(SIDES)))
		if c.get('kind') == 'mist' and not c.get('toward'):
			say(where, 'a bank of mist covers a ground that waits: say what is meant to open there (toward)')
	R = B.get('regions')
	if not isinstance(R, list) or not R:
		return bad + ['regions: is empty: a world has one region at least']
	ids = [r.get('id') for r in R if isinstance(r, dict)]
	for i, r in enumerate(R):
		where = 'regions[%d]' % i
		if not isinstance(r, dict) or not isinstance(r.get('id'), str) or not r.get('id'):
			say(where, 'has no id'); continue
		where = 'regions[%d] (%s)' % (i, r['id'])
		if ids.count(r['id']) > 1:
			say(where, 'its id is written %d times' % ids.count(r['id']))
		if r['id'] in closures or r['id'] == 'sea':
			say(where, 'its id is also the name of what closes the world')
		if not isinstance(r.get('map'), str) or not r.get('map'):
			say(where, 'has no map (the folder that holds its data)')
		if r.get('state') not in STATES:
			say(where, 'its state is %r: one of %s' % (r.get('state'), ', '.join(STATES)))
		if not isinstance(r.get('biome'), str) or not r.get('biome'):
			say(where, 'has no biome')
		if not pair(r.get('levels'), (int,)):
			say(where, 'its levels are %r: [lowest, highest], whole numbers' % (r.get('levels'),))
		if not pair(r.get('size_km2')) or r['size_km2'][0] <= 0:
			say(where, 'its size_km2 is %r: [least, most] of its own land, in km2' % (r.get('size_km2'),))
		if not isinstance(r.get('shape'), str) or len(r.get('shape', '')) < 12:
			say(where, 'has no shape: one sentence of its broad shape (what it is, what it lies along)')
		if not isinstance(r.get('holds'), list) or not all(isinstance(x, str) for x in r.get('holds', [0])):
			say(where, 'holds is missing: the kinds of place it must hold (an empty list when none)')
		if 'town' in r and not (isinstance(r['town'], dict) and isinstance(r['town'].get('plot_m'), list) and len(r['town']['plot_m']) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in r['town']['plot_m'])):
			say(where, 'its town says no plot_m: [east-west, north-south], in metres')

		seen = set()
		if not isinstance(r.get('borders'), list) or not r.get('borders'):
			say(where, 'has no borders: say what it ends on, on each side'); r_b = []
		else:
			r_b = r['borders']
		for j, b in enumerate(r_b):
			w2 = '%s, borders[%d]' % (where, j)
			if not isinstance(b, dict):
				say(w2, 'is not an object'); continue
			if b.get('side') not in SIDES:
				say(w2, 'its side is %r: one of %s' % (b.get('side'), ', '.join(SIDES)))
			elif b['side'] in seen:
				say(w2, 'the side %s is written twice' % b['side'])
			seen.add(b.get('side'))
			wth = b.get('with')
			what = 'sea' if wth == 'sea' else 'closure' if wth in closures else 'region' if wth in ids else None
			if what is None:
				say(w2, 'it names %r, which is neither the sea, a closure of the world nor a region of the brief' % wth); continue
			if wth == r['id']:
				say(w2, 'a region does not border itself')
			if what == 'closure' and b.get('kind') != closures[wth].get('kind'):
				say(w2, 'its kind is %r and the closure %s is a %s' % (b.get('kind'), wth, closures[wth].get('kind')))
			elif what != 'closure' and b.get('kind') not in BORDERS[what]:
				say(w2, 'its kind is %r: with %s, one of %s' % (b.get('kind'), 'the sea' if what == 'sea' else 'a region', ', '.join(BORDERS[what])))
			if 'passage' in b and what != 'region':
				say(w2, 'a way through (passage) leads to a region: this side ends on %s' % wth)
			if what == 'region':
				other = next(x for x in R if isinstance(x, dict) and x.get('id') == wth)
				back = [x for x in other.get('borders', []) if isinstance(x, dict) and x.get('with') == r['id']]
				if not back:
					say(w2, 'the region %s names no border with %s' % (wth, r['id']))
				elif all((x.get('kind'), x.get('passage')) != (b.get('kind'), b.get('passage')) for x in back):
					say(w2, 'the region %s says this border another way (%s): one border has one kind and one way through' % (wth, ', '.join('%s%s' % (x.get('kind'), ' by ' + x['passage'] if x.get('passage') else '') for x in back)))

		wi = r.get('way_in', 'missing')
		if wi == 'missing':
			say(where, 'way_in is missing: null for a region that is entered from nowhere, else {"from": a region, "passage": its id}')
		elif wi is not None:
			if not isinstance(wi, dict) or wi.get('from') not in ids[:i]:
				say(where, 'its way in comes from %r: a region written before it in the brief' % (wi.get('from') if isinstance(wi, dict) else wi))
			elif not any(isinstance(b, dict) and b.get('with') == wi['from'] and b.get('passage') == wi.get('passage') for b in r_b):
				say(where, 'its way in is %r from %s, and no border of it with %s names that way through' % (wi.get('passage'), wi['from'], wi['from']))

		for j, c in enumerate(r.get('constraints', [])):
			w2 = '%s, constraints[%d]' % (where, j)
			if not isinstance(c, dict) or c.get('kind') not in CONSTRAINTS:
				say(w2, 'its kind is %r: one of %s (a new kind is a rule added to the skill, with its check)' % (c.get('kind') if isinstance(c, dict) else c, ', '.join(sorted(CONSTRAINTS)))); continue
			for k in CONSTRAINTS[c['kind']]:
				if k not in c:
					say(w2, 'a constraint %s says its %s' % (c['kind'], k))
			if c['kind'] == 'closed_edge' and c.get('side') not in SIDES:
				say(w2, 'its side is %r: one of %s' % (c.get('side'), ', '.join(SIDES)))
	if not any(isinstance(r, dict) and r.get('way_in', 0) is None for r in R):
		say('regions', 'no region is entered from nowhere (way_in: null): the world has no start')
	return bad

# ---------------------------------------------------------------- the brief and the layout: one world
def maps_of(B):
	out = []
	for r in B['regions']:
		if r['map'] not in out:
			out.append(r['map'])
	return out

def layout_faults(B, W, rd):
	bad = []
	if B['world']['id'] != W['id']:
		bad.append('the brief is of the world %s and stands in the folder of %s' % (B['world']['id'], W['id']))
	listed = [e['id'] for e in W['maps']]
	if maps_of(B) != listed:
		bad.append('the brief\'s maps, in the order of its regions, are %s; the world\'s index.json lists %s' % (', '.join(maps_of(B)), ', '.join(listed)))
		return bad
	entry = {e['id']: e for e in W['maps']}; passages = {p['id']: p for p in W['passages']}
	for r in B['regions']:
		e = entry[r['map']]; who = '%s (%s)' % (r['id'], r['map'])
		if e.get('as_in') != r.get('as_in'):
			bad.append('%s: the brief says as_in %r and the index %r' % (who, r.get('as_in'), e.get('as_in')))
		if not os.path.isdir(os.path.join(rd.MAPS, r['map'])):
			bad.append('%s: its folder is missing' % who); continue
		idx = rd.part(r['map'], 'index')
		if not r.get('as_in') and idx.get('world', rd.reference()) != W['id']:
			bad.append('%s: its index.json says it is of the world %s' % (who, idx.get('world', rd.reference())))
		if idx.get('region', {}).get('levels') != r['levels']:
			bad.append('%s: the brief asks for levels %s, its index.json says %s' % (who, r['levels'], idx.get('region', {}).get('levels')))
		if sorted(idx.get('holds', [])) != sorted(r['holds']):
			bad.append('%s: the brief asks it to hold %s, its index.json says %s' % (who, ', '.join(sorted(r['holds'])), ', '.join(sorted(idx.get('holds', [])))))
		if list(idx.get('area_km2', W['rules']['area_km2'])) != list(r['size_km2']):
			bad.append('%s: the brief asks for %s km2 and the check measures it against %s' % (who, r['size_km2'], idx.get('area_km2', W['rules']['area_km2'])))
		if 'town' in r and min(r['town']['plot_m']) != W['rules']['town_plot_m']:
			bad.append('%s: the brief asks for a plot of %s m and the world\'s rules hold a town to %s m' % (who, r['town']['plot_m'], W['rules']['town_plot_m']))
		for b in r['borders']:
			if 'passage' not in b:
				continue
			other = next(x for x in B['regions'] if x['id'] == b['with'])
			if other['map'] == r['map']:
				continue
			p = passages.get(b['passage'])
			if p is None:
				bad.append('%s: its way through %s to %s is not in the world\'s index.json (passages)' % (who, b['passage'], b['with']))
			elif sorted(p['between']) != sorted([r['map'], other['map']]):
				bad.append('%s: the way through %s links %s in the index, and %s and %s in the brief' % (who, b['passage'], ' and '.join(p['between']), r['map'], other['map']))
	return bad

# ---------------------------------------------------------------- the causes: of each height, of each river
def cause_faults(rd, W, map_id):
	shape = rd.part(map_id, 'shape'); R = shape['relief']; Wt = shape['water']; bad = []
	P = R.get('plateaus', [])
	if not R.get('reason'):
		bad.append('its relief says no reason (shape.json, relief, reason): one reason for the whole region, before any outline')
	lacking = [b['id'] for b in P if not b.get('cause')]
	if lacking:
		bad.append('%d of its %d levels say no cause for their height (shape.json, relief, plateaus, cause: which bed, which throw, which terrace, which flow): %s' % (len(lacking), len(P), ', '.join(lacking)))
	counted = [b['top_m'] for b in P if not b.get('stack') and not b.get('sunk') and not b.get('from')]
	most = W['rules']['heights'].get('same_height_share_max', 0.5)
	if counted:
		top = max(set(counted), key=counted.count); n = counted.count(top)
		print('%s, its heights: %d blocks at %d heights (%s m), the commonest (%g m) %d of them; %d of %d levels say their cause' % (map_id, len(counted), len(set(counted)), ', '.join('%g' % v for v in sorted(set(counted))), top, n, len(P) - len(lacking), len(P)))
		if len(counted) >= 4 and n > most * len(counted):
			bad.append('%d of its %d blocks stand at %g m: the levels of a region have different heights, each with its cause (%.0f%% of them at one height at most)' % (n, len(counted), top, 100 * most))
	rivers = Wt.get('rivers', {})
	if rivers and not Wt.get('reason'):
		bad.append('its water says no reason (shape.json, water, reason): where water appears in this region, from its relief and its biome')
	dry = [k for k, r in rivers.items() if not r.get('cause')]
	if dry:
		bad.append('%d of its %d rivers say no cause (shape.json, water, rivers, cause: a spring line at a bed\'s foot, a valley between two benches, a basin\'s outlet): %s' % (len(dry), len(rivers), ', '.join(dry)))
	print('%s, its water: %d rivers, %d with their cause, %d lakes (their number is not a rule: each has its cause)' % (map_id, len(rivers), len(rivers) - len(dry), len(Wt.get('lakes', []))))
	return bad

def zone_faults(rd, region):
	import math
	bad = []; places = rd.part(region['map'], 'places'); zones = places.get('zones', {}).get('no_enemy', [])
	for c in region.get('constraints', []):
		if c['kind'] != 'no_enemy_zone':
			continue
		z = next((x for x in zones if x.get('around') == c['around']), None); p = places['key_places'].get(c['around'])
		if z is None or not isinstance(p, dict):
			bad.append('the brief asks for a zone with no enemy round %s and places.json holds none (zones, no_enemy) or no such place' % c['around']); continue
		room = z['radius_m'] - math.hypot(p['at'][0] - z['at'][0], p['at'][1] - z['at'][1])
		if room < c['radius_m']:
			bad.append('the zone with no enemy %s leaves %d m round %s: %d m at least' % (z.get('id'), room, c['around'], c['radius_m']))
		inside = [s for s in places['signs']['list'] if s['kind'] in ENEMY_SIGNS and math.hypot(s['at'][0] - z['at'][0], s['at'][1] - z['at'][1]) < z['radius_m']]
		for s in inside:
			bad.append('a sign of enemies (%s at %s) stands in the zone with no enemy %s' % (s['kind'], s['at'], z.get('id')))
		print('%s: the zone with no enemy %s, %d m across, keeps %d m round %s; no sign of enemies in it' % (region['map'], z.get('id'), 2 * z['radius_m'], room, c['around']))
	return bad

# ---------------------------------------------------------------- a frozen region
def ground_sums(rd, np, W, map_id):
	cv = rd.Canvas(rd.part(map_id, 'index')['frame']['box'], LOCK_CELL)
	F = rd.fields(cv, W, map_id)
	own = F['own']; h = np.where(own, np.round(F['h'] * 10.0), 0).astype(np.int32)
	t = LOCK_TILE; rows = (cv.H + t - 1) // t; cols = (cv.W + t - 1) // t
	pad_o = np.zeros((rows * t, cols * t), np.int64); pad_h = np.zeros((rows * t, cols * t), np.int64)
	pad_o[:cv.H, :cv.W] = own; pad_h[:cv.H, :cv.W] = h
	tiles = lambda a: a.reshape(rows, t, cols, t).sum(axis=(1, 3))
	return {'cell_m': LOCK_CELL, 'box': cv.box, 'cells': [cv.H, cv.W], 'land_cells': int(own.sum()),
	 'land': hashlib.sha256(np.packbits(own).tobytes()).hexdigest(), 'heights': hashlib.sha256(h.tobytes()).hexdigest(),
	 'tile_cells': t, 'land_by_tile': tiles(pad_o).tolist(), 'heights_by_tile': tiles(pad_h).tolist()}

def frozen_files(rd, region):
	names = ('index.json', 'shape.json', 'places.json') + tuple(n for n in LATER if os.path.exists(os.path.join(rd.MAPS, region['map'], n)))
	return {n: sha(os.path.join(rd.MAPS, region['map'], n)) for n in names}

def freeze(rd, np, B, W, map_id):
	regions = [r for r in B['regions'] if r['map'] == map_id]
	if not regions:
		sys.exit('%s is the map of no region of the brief of %s' % (map_id, W['id']))
	if any(r['state'] not in FROZEN for r in regions):
		sys.exit('%s: its state is %s; a region is frozen when it is in use or in production (brief.json, state)' % (map_id, ', '.join(r['state'] for r in regions)))
	path = os.path.join(rd.MAPS, map_id, LOCK)
	if os.path.exists(path):
		sys.exit('%s is frozen already (%s): unfreezing it is removing that file, on the owner\'s word' % (map_id, path))
	lock = {'doc': 'THIS REGION IS FROZEN: its files and its ground do not move when a neighbour is added or remade (python Tools/world/atlas.py check proves it at every run). files: the sum (sha256) of each file it is held to. ground: its land and its heights as the model gives them at cell_m, in the world it was frozen in, with their sums by tiles of tile_cells cells (which say where a ground moved). Unfreezing is removing this file, on the owner\'s word.',
	 'world': W['id'], 'regions': [r['id'] for r in regions], 'files': frozen_files(rd, regions[0])}
	lock['ground'] = ground_sums(rd, np, W, map_id)
	with open(path, 'w', encoding='utf-8', newline='\n') as f:
		json.dump(lock, f, indent='\t'); f.write('\n')
	print('%s: frozen (%d files%s), written %s' % (map_id, len(lock['files']), ', %d cells of land at %g m' % (lock['ground']['land_cells'], LOCK_CELL) if 'ground' in lock else '', path))

def frozen_faults(rd, np, B, W, only=None):
	bad = []; done = set()
	for r in B['regions']:
		m = r['map']; path = os.path.join(rd.MAPS, m, LOCK)
		if m in done or (only and m != only) or r.get('as_in'):
			continue
		done.add(m)
		if r['state'] not in FROZEN:
			if os.path.exists(path):
				bad.append('%s: %s stands and its state is %s (a frozen region is in use or in production)' % (m, LOCK, r['state']))
			continue
		if not os.path.exists(path):
			bad.append('%s: its state is %s and it is not frozen (python Tools/world/atlas.py freeze --map %s)' % (m, r['state'], m)); continue
		lock = load(path); now = frozen_files(rd, r); moved = [n for n in lock['files'] if now.get(n) != lock['files'][n]]
		for n in moved:
			bad.append('%s is frozen and its %s has changed' % (m, n))
		told = '%s: frozen (%s): %d files the same to the byte' % (m, r['state'], len(lock['files']) - len(moved))
		if 'ground' in lock:
			was = lock['ground']; got = ground_sums(rd, np, W, m)
			if (got['land'], got['heights']) == (was['land'], was['heights']):
				told += '; its land and its heights the same (%d cells of land at %g m)' % (got['land_cells'], LOCK_CELL)
			else:
				a = np.array(was['heights_by_tile']); b = np.array(got['heights_by_tile']); la = np.array(was['land_by_tile']); lb = np.array(got['land_by_tile'])
				if a.shape != b.shape:
					bad.append('%s is frozen and its frame has changed' % m)
				else:
					diff = (a != b) | (la != lb); rows, cols = np.nonzero(diff); t = was['tile_cells'] * LOCK_CELL
					where = ', '.join('[%d, %d]' % (was['box'][0] + (c + 0.5) * t, was['box'][3] - (r_ + 0.5) * t) for r_, c in list(zip(rows, cols))[:4])
					bad.append('%s is frozen and its ground has moved: %d cells of land then, %d now; %d tiles of %d m differ, near %s' % (m, was['land_cells'], got['land_cells'], int(diff.sum()), t, where))
		print(told)
	return bad

# ---------------------------------------------------------------- the layers of one region
NOT_CARRIED = {
 'walkability': 'slope classes of the heightfield (walked, climbed with effort, never climbed) and what a player cannot jump over: derived from height.png once the game\'s own limits are data (the walkable floor angle, the step, the jump); the draft holds a road and a path to a slope along their course and nothing else',
 'enemy_zones': 'the model holds the zones with no enemy (places.json, zones) and two places of enemies a region (the last fight, the elite camp), and no zone of enemies: it needs polygons with an id, a level range, a density and the families met, laid by rule from the ways, the places and the relief',
 'sight_lines': 'the model measures open ground (how far a player sees level ground) and holds no line: it needs pairs (from, to: ids of places or levels) with what must be seen or hidden, and a check that casts them over the heightfield',
 'vegetation_density': 'vegetation.png carries the density of the trees of a map that names its woods (woods.json: each wood, its density, its reason) and is a mask of woods for a map that names none; a density a kind (bushes, reeds, grass) needs the biome\'s own layers and their shares, which the countries carry only as one number (forest)',
 'place_levels': 'a place carries its kind and no level: the region\'s range is all the map knows; a level a place is given when its quests and its enemies are designed',
 'sign_ids': 'a sign of places.json (a ford, a view, a tower) of this region carries a kind and a point and no id (id: null): every sign is given one before a region is in use, so that the game places a thing by that id'}

def export(rd, np, B, W, map_id, to, cell):
	from PIL import Image
	from scipy import ndimage as ndi
	region = next((r for r in B['regions'] if r['map'] == map_id), None)
	if region is None:
		sys.exit('%s is the map of no region of the brief of %s' % (map_id, W['id']))
	idx = rd.part(map_id, 'index'); out = os.path.join(to, map_id); os.makedirs(out, exist_ok=True)
	w0, s0, e0, n0 = [float(v) for v in idx['frame']['box']]
	cv = rd.Canvas([w0, n0 - math.ceil((n0 - s0) / cell) * cell, w0 + math.ceil((e0 - w0) / cell) * cell, n0], cell); F = rd.fields(cv, W, map_id)
	shape, places = F['shape'], F['places']; h, own = F['h'], F['own']; layers = {}
	def at(q):
		return cv.at(q)
	def raster(name, a, what, key=None, **more):
		a = np.ascontiguousarray(a)
		Image.fromarray(a).save(os.path.join(out, name), 'PNG')
		layers[key or name[:-4]] = dict(file=name, kind='raster', what=what, bits=16 if a.dtype == np.uint16 else 8, **more)
	def vector(name, data, what):
		with open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n') as f:
			json.dump(data, f, indent='\t'); f.write('\n')
		layers[name[:-5]] = dict(file=name, kind='vector', what=what)
	r1 = lambda v: round(float(v), 1)

	OFF, STEP = -200.0, 0.02
	raster('height.png', np.clip(np.round((h - OFF) / STEP), 0, 65535).astype(np.uint16), 'the heightfield, derived from the levels: metres above the sea = value * step_m + offset_m; the sea\'s bed under 0; row 0 is the north', offset_m=OFF, step_m=STEP)
	blocks = []
	for i, b in enumerate(shape['relief'].get('plateaus', [])):
		mine = (F['block'] == i) & own
		blocks.append(dict(id=b['id'], index=i + 1, kind='sunk' if b.get('sunk') else 'stack' if b.get('stack') else 'tilted' if 'low_m' in b else 'level', top_m=b['top_m'],
		 **({'low_m': b['low_m'], 'dips_to_deg': b['dips_to']} if 'low_m' in b else {}), **({'carried_on_from': b['from']} if b.get('from') else {}),
		 outline=b['outline'], area_ha=r1(mine.sum() * cell * cell / 1e4), ramps=[[r1(q[0]), r1(q[1])] for q in F['ramps'].get(b['id'], [])],
		 gentle_side_m=int(F['gentle'].get(b['id'], 0)), ways_up=int(F['climbed'].get(b['id'], 0))))
	massifs = []
	for q in shape['relief'].get('mounts', []):
		near = (np.hypot(cv.ee - q['centre'][0], cv.nn - q['centre'][1]) < 0.4 * max(q['half_east'], q['half_north'])) & own
		massifs.append(dict(centre=q['centre'], half_east=q['half_east'], half_north=q['half_north'], rise_m=q['height_m'], summit_m=r1(h[near].max()) if near.any() else None))
	vector('levels.json', dict(doc='THE LEVELS OF THE REGION, the structure its heightfield is derived from. low: the low ground, [east, north, height, reach] each. blocks: each plateau, its top in metres above the sea, its outline as written (the model adds lobes, teeth and gullies: blocks.png says the ground it holds), how it is climbed (ramps: where; gentle_side_m: the length of the side where it meets the ground; ways_up: their count; a stack is a rock no way climbs). massifs: each summit. spots: the spot heights a picture writes.',
	 **({'shore_profile': shape['relief']['shore']['profile']} if 'profile' in shape['relief'].get('shore', {}) else {}),
	 **({'rift': shape['relief']['rift']} if 'rift' in shape['relief'] else {}),
	 **({'spines': shape['relief']['spines']} if 'spines' in shape['relief'] else {}),
	 low=shape['relief']['levels'], blocks=blocks, massifs=massifs,
	 spots=[dict(kind=s['kind'], at=s['at'][0]) for s in rd.heights_of(map_id, W)]), 'the levels: the low ground, each block with its height, its outline and how it is climbed, the massifs, the spot heights')
	raster('blocks.png', np.where(own, F['block'] + 1, 0).astype(np.uint8 if len(blocks) < 255 else np.uint16), 'which block a ground belongs to: 0 the low ground (and what is not the region\'s land), else the index of levels.json, blocks')
	raster('faces.png', ((F['face'] > 0) & own).astype(np.uint8) * 255, 'the rock faces: 255 where a face stands (a real piece of rock in the engine, never a stretched relief)')

	lakes = []; lab, n = ndi.label(F['fresh'] & own)
	for q in shape['water'].get('lakes', []):
		e, n_, re, rn = q['lobes'][0]; p = at((e, n_))
		lakes.append(dict(id=q.get('id'), level_m=r1(q['level_m'] if 'level_m' in q else h[p]), level_from='data' if 'level_m' in q else 'model', lobes=q['lobes'], isles=q.get('isles', []), ice=bool(q.get('ice'))))
	rivers = []
	for rid, r in shape['water'].get('rivers', {}).items():
		pts = rd.close_points(r['line'], 16.0); last = at(pts[-1])
		ends = 'goes_on_in:%s' % r['goes_on_in'] if r.get('goes_on_in') else 'falls_to_sea' if r.get('falls_to_sea') else 'sea' if (F['sea'][last] or F['dland'][last] < W['rules']['river_end_m']) else 'lake' if F['fresh'][last] or ndi.binary_dilation(F['fresh'], iterations=max(1, int(W['rules']['river_end_m'] / cell)))[last] else 'river'
		rivers.append(dict(id=rid, width_m=r['width_m'], ends=ends, line=r['line'], course=[[r1(q[0]), r1(q[1]), r1(h[at(q)])] for q in pts], falls=F['falls'].get(rid, [])))
	vector('water.json', dict(doc='THE WATER. The sea is 0. rivers: line as written, from the source down; course: [east, north, the level of its bed] every 16 m (it never climbs); ends: sea, lake, river, falls_to_sea or goes_on_in:<region>; falls: [east, north, drop]. lakes: level from shore to shore (level_from: data where the brief of the water gives it, model where it is the middle height of its low). pools: [east, north, radius].',
	 sea_level_m=0, rivers=rivers, lakes=lakes, pools=shape['water'].get('pools', [])), 'the sea\'s level, each river with the level of its bed along its course, each lake with its level')
	raster('water.png', np.where(F['ice'], 4, np.where(F['fresh'], 2, np.where(F['pools'], 3, np.where(F['sea'], 1, 0)))).astype(np.uint8), 'the water by class', key='water_classes', classes={'0': 'land', '1': 'sea', '2': 'lake', '3': 'pools and channels of a wet ground', '4': 'ice'})

	names = list(shape['countries']['list'])
	best = np.argmax(np.stack([F['cwt'][c] for c in names]), axis=0) + 1 if names else np.zeros((cv.H, cv.W), np.int64)
	raster('ground.png', np.where(own, best, 0).astype(np.uint8), 'the country a ground belongs to: 0 none, else its rank in countries (a country is one ground of the region\'s biome: its shares of heath, rock and wood are its numbers)',
	 countries=[dict(index=i + 1, id=c, heath=shape['countries']['list'][c].get('heath'), rock=shape['countries']['list'][c].get('rock'), forest=shape['countries']['list'][c].get('forest'), pools=shape['countries']['list'][c].get('pools', 0)) for i, c in enumerate(names)], blend_m=shape['countries'].get('blend_m', 70))
	raster('cover.png', np.where(F['town'], 5, np.where(F['cut'] > 0.3, 4, np.where(F['snow'] > 0.5, 3, np.where((F['face'] > 0), 2, np.where(F['beach'] > 0, 1, 0))))).astype(np.uint8) * own, 'what lies on the ground', classes={'0': 'the country\'s own ground', '1': 'strand (sand, mud)', '2': 'rock face', '3': 'snow', '4': 'fissure', '5': 'a town\'s ring'})
	woods = places.get('woods', {}); wooded = (F['wood'] > 0) & own
	raster('vegetation.png', np.round(np.clip(F.get('wood_density', F['wood']), 0, 1) * 255).astype(np.uint8) * own, 'the woods: 0 where no wood stands, else the wood\'s density as a share of the biome\'s own for its trees (255: the biome\'s full density). A map that names its woods (woods.json) gives each its density; a map that names none has 255 wherever a wood stands')
	if woods.get('habitat'):
		import atlas_habitats as habitats
		raster('habitat.png', F['habitat'], 'Woody cover by role, nearest neighbour only. Open ground may carry reeds and undergrowth.', codes=habitats.CODES)
		vector('habitats.json', dict(woods['habitat'], codes=habitats.CODES,
		 area_m2={k: v * cell * cell for k, v in F['habitat_cells'].items()}), 'Habitat sites and their effective dry area in square metres. Only canopy contributes to vegetation.png.')
	if woods.get('stands'):
		vector('woods.json', dict(doc='THE WOODS, NAMED: where trees stand and why. densities: the share of the biome\'s own density of trees a wood of each density stands at (vegetation.png holds it, by 255); lone_per_ha: the trees of the open ground, outside every wood (a lone tree, a few a hectare: never a wood). stands: id, density, value (what vegetation.png holds in it), reason, area_m2 (as the model lays it: off the ways, the clearings, the steep, the water, the snow), outline (as written; the model rags its edge).',
		 densities=woods['densities'], lone_per_ha=woods.get('lone_per_ha', 0), clearings=woods.get('clearings', []),
		 stands=[dict(id=s['id'], density=s['density'], value=int(round(255 * woods['densities'][s['density']])), reason=s['reason'], area_m2=int((cv.polygon(s['outline']) & wooded).sum() * cell * cell), outline=s['outline']) for s in woods['stands']]), 'the named woods, each with its density and its reason')

	vector('ways.json', dict(doc='THE WAYS. ways: road or path, its line as written. passages: the ways through to another region (between: the two maps, the earlier first).',
	 ways=[dict(id=w.get('id'), kind=w.get('kind', 'road'), line=w['line'], **({'bridge': w['bridge']} if 'bridge' in w else {})) for w in places['ways']['list']],
	 passages=[p for p in W['passages'] if map_id in p['between']]), 'the roads and the paths with their ids, the ways through to the neighbours')
	towns = [dict(id=k, plot=t['plot'], ring=t['ring'], gates=t['gates'], ground_m=r1(np.median(h[(cv.ee >= t['ring'][0]) & (cv.ee <= t['ring'][2]) & (cv.nn >= t['ring'][1]) & (cv.nn <= t['ring'][3])]))) for k, t in places['towns'].items() if isinstance(t, dict)]
	keyp = [dict(id=k, kind=k, at=v['at'], ground_m=r1(h[at(v['at'])]), **({'proposal': True} if v.get('proposal') else {})) for k, v in places['key_places'].items() if isinstance(v, dict)]
	import caves
	mouths = caves.read(rd, map_id, caves.SITES) + rd.rifts.mouths(rd, map_id)
	signs = [dict(id=s.get('id'), kind=s['kind'], at=s['at']) for s in places['signs']['list']]
	vector('places.json', dict(doc='THE PLACES. Everything the game places is placed by an id of this file, never by a coordinate written elsewhere. towns: plot and ring as [west, south, east, north], gates, the height of its ground. places: what the region must hold, id and kind. signs: the points of interest (id null: not given yet; not_carried, sign_ids). fields: four corners each.',
	 region=dict(id=region['id'], levels=region['levels'], biome=region['biome']), towns=towns, places=keyp, signs=signs, fields=places.get('fields', {}).get('list', []),
	 **({'mouths': mouths} if mouths else {}),
	 zones=places.get('zones', {}), thread=places.get('thread', {}).get('line', [])), 'the town\'s plot, the places a region must hold, the points of interest, the thread of the story')
	vector('resources.json', dict(doc='THE RESOURCE SPOTS of the advanced resources, by corner: a corner is two to four spots. The basic resources are spread by the biome\'s own rules and are no part of the map.',
	 corners=[dict(id=c['id'], resource=c['resource'], spots=c['spots']) for c in places.get('harvest', {}).get('corners', [])]), 'the corners of the advanced resources, each spot a point')

	order = [e['id'] for e in W['maps']]; borders = []
	for j, theirs in F['others'].items():
		edge = own & ndi.binary_dilation(theirs & ~own, iterations=2) & (F['dland'] > 30)
		if edge.sum() < 6:
			continue
		rows, cols = np.nonzero(edge); keep = np.arange(0, len(rows), max(1, int(16.0 / cell)))
		borders.append(dict(to=j, kind='land', owner=j if order.index(j) < order.index(map_id) else map_id, length_m=int(edge.sum() * cell / 2),
		 points=[[r1(cv.ee[rows[k], cols[k]]), r1(cv.nn[rows[k], cols[k]]), r1(h[rows[k], cols[k]])] for k in keep]))
	for b in region['borders']:
		if b['kind'] != 'land':
			borders.append(dict(to=b['with'], kind=b['kind'], side=b['side'], **({'passage': b['passage']} if 'passage' in b else {})))
	vector('borders.json', dict(doc='THE BORDERS, each with its one owner. A land border: owner is the region that holds the ground (the one opened first, or the frozen one); points: [east, north, the height of this region\'s ground] along it, which the other region\'s ground meets. The other sides are the brief\'s: a coast, an arm of the sea, a rock face, what closes the world.',
	 borders=borders), 'what the region ends on, side by side; along a land border the heights both grounds meet at, and who owns it')
	for name, l in layers.items():
		l['sha256'] = sha(os.path.join(out, l['file']))
	not_carried = {k: v for k, v in NOT_CARRIED.items() if k != 'sign_ids' or any(s_['id'] is None for s_ in signs)}
	manifest = dict(doc='THE LAYERS OF ONE REGION, handed to the engine (python Tools/world/atlas.py export). Every point is [east, north] in the world\'s metres; a raster covers frame.box at frame.cell_m, row 0 at the north, column 0 at the west. The specification: the skill scenario-unreal-cartography, references/layers.md. not_carried: the layers the model does not hold yet and what each needs.',
	 format=1, world=W['id'], region=region['id'], map=map_id, state=region['state'], biome=region['biome'], levels=region['levels'],
	 frame=dict(unit='m', axes=['east', 'north'], origin=B['world']['frame']['origin'], sea_level_m=0, box=cv.box, cell_m=cell, rows=cv.H, cols=cv.W),
	 layers=layers, not_carried=not_carried, files={n: sha(os.path.join(rd.MAPS, map_id, n)) for n in ('index.json', 'shape.json', 'places.json')})
	with open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8', newline='\n') as f:
		json.dump(manifest, f, indent='\t'); f.write('\n')
	size = sum(os.path.getsize(os.path.join(out, n)) for n in os.listdir(out))
	print('%s: %d layers at %g m (%d by %d cells), %d KB, written in %s; not carried: %s' % (map_id, len(layers), cell, cv.W, cv.H, size // 1024, out, ', '.join(not_carried)))

# ---------------------------------------------------------------- the commands
LEVEL = 'level.json'
DATA = ('index.json', 'shape.json', 'places.json', 'names.json', 'sources.json')
LATER = ('shelves.json', 'banks.json', 'fords.json', 'mouths.json', 'shore.json', 'rift.json', 'spines.json')
COSTS = {'mend': 'seconds', 'check': 'seconds', 'picture': '22 to 125 s if the base changed, seconds per overlay', 'world': 'seconds with coast kept', 'layers': 'seconds', 'sheet': 'read against the check\'s lines'}

def data_sum(rd, map_id):
	h = hashlib.sha256()
	if rd.part(map_id, 'places').get('woods', {}).get('habitat'):
		import atlas_habitats as habitats
		with open(habitats.__file__, encoding='ascii') as f:
			h.update(f.read().encode('ascii'))
	if any('of' in r for r in rd.part(map_id, 'names').get('labels', {}).get('list', [])):
		import label_anchors
		with open(label_anchors.__file__, encoding='ascii') as f:
			h.update(f.read().encode('ascii'))
	import bench_edges
	if '{height:' in json.dumps(rd.part(map_id, 'names')):
		with open(rd.words.__file__, encoding='ascii') as f:
			h.update(f.read().encode('ascii'))
	if bench_edges.rule(rd, map_id) is not None:
		with open(bench_edges.__file__, encoding='ascii') as f:
			h.update(f.read().encode('ascii'))
	import caves
	requests = caves.read(rd, map_id, caves.REQUESTS)
	rift = rd.rifts.request(rd, map_id)
	if rift:
		h.update(json.dumps(rift, sort_keys=True).encode('utf-8'))
	if requests:
		h.update(json.dumps(requests, sort_keys=True).encode('utf-8'))
	import shore_fit
	world = rd.world_of(map_id)
	if rd.spines.read(rd, map_id):
		h.update(json.dumps(rd.spines.recipe(rd, map_id, world), sort_keys=True).encode('ascii'))
		for module in (rd.spines, rd.mount_spine):
			with open(module.__file__, encoding='ascii') as f:
				h.update(f.read().encode('ascii'))
	if world['rules'].get('shore'):
		h.update(shore_fit.source(rd, map_id, world).encode('ascii'))


	for n in DATA + tuple(n for n in LATER if os.path.exists(os.path.join(rd.MAPS, map_id, n))):
		path = os.path.join(rd.MAPS, map_id, n)
		h.update(('%s %s\n' % (n, sha(path) if os.path.exists(path) else '-')).encode('utf-8'))
	return h.hexdigest()[:16]

def made_of(rd, map_id):
	path = os.path.join(rd.MAPS, map_id, LEVEL)
	return dict(load(path).get('made', {})) if os.path.exists(path) else {}

def made_write(rd, map_id, made, parts):
	doc = 'WRITTEN by python Tools/world/atlas.py change, NEVER BY HAND: what was made from this map\'s data and from which data. made: by part (the map\'s check, its picture in each language, the picture of each world that holds it, its layers, its sheet), the sum of the data it was made from (index, shape, places, names, sources: the first 16 of a sha256 over their own sums). A part whose sum is not the data\'s as they stand is STALE: python Tools/world/atlas.py stale lists them and exits 1; python Tools/world/atlas.py change --map <map> makes them again, in order, and says what each cost.'
	doc += ' Picture sums also cover the painter, shared inputs, overlay, language and JPEG bytes.'
	path = os.path.join(rd.MAPS, map_id, LEVEL)
	result = {'doc': doc, 'made': {p: made[p] for p in parts if p in made}}
	if os.path.exists(path) and load(path) == result:
		return
	import tempfile
	with tempfile.NamedTemporaryFile(dir=os.path.dirname(path), delete=False) as f:
		tmp = f.name
	try:
		with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
			json.dump(result, f, indent='\t'); f.write('\n')
		os.replace(tmp, path)
	finally:
		if os.path.exists(tmp):
			os.remove(tmp)

def door_maps(rd, A):
	maps, worlds = {}, {}
	for w in A['worlds']:
		for e in load(os.path.join(rd.MAPS, w, 'index.json'))['maps']['list']:
			worlds.setdefault(w, []).append(e['id'])
			own, held = maps.get(e['id'], (None, []))
			maps[e['id']] = (own or e.get('as_in') or w, held + [w])
	return maps, worlds

def parts_of(A, held):
	langs = A['languages']
	return ['check'] + ['picture_%s' % l for l in langs] + ['world_%s_%s' % (w, l) for w in held for l in langs] + ['layers', 'sheet']

def picture_inputs(rd, maps, worlds):
	import label_anchors
	def digest(value):
		return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()
	def source(module):
		with open(module.__file__, encoding='utf-8') as f:
			return f.read()
	code = source(rd).split(rd.OVER + '\n', 1)[1].split(' the rules of a draft, measured\n', 1)[0]
	overlay = digest([code, source(rd.words), source(label_anchors)])
	frames = {w: rd.world_of(w) for w in worlds}
	regions = {}
	for j, (own, _) in maps.items():
		W = frames[own] if own in frames else rd.world_of(own)
		regions[j] = digest([overlay, data_sum(rd, j), rd.key_of(j, W, 1.0), W['rules']['heights']['legend']])
	overview = {w: digest([frames[w], rd.part(w, 'names'), [regions[j] for j in js]]) for w, js in worlds.items()}
	return {**regions, **overview}

def picture_sum(rd, keys, j, lang):
	path = os.path.join(rd.MAPS, j + rd.words.suffix(lang) + '.jpg')
	try:
		file_sum = sha(path)
	except FileNotFoundError:
		return None
	return hashlib.sha256(json.dumps([j, lang, keys[j], file_sum]).encode()).hexdigest()[:32]

def picture_parts(A, j, held):
	for lang in A['languages']:
		yield 'picture_' + lang, j, lang
		for w in held:
			yield 'world_%s_%s' % (w, lang), w, lang

def pending_pictures(rd, A, j, held, made, keys, files, fresh=False):
	for p, target, lang in picture_parts(A, j, held):
		if (target, lang) not in files:
			files[target, lang] = picture_sum(rd, keys, target, lang)
		if fresh or not files[target, lang] or made.get(p) != files[target, lang]:
			yield p, target, lang

def stale(rd, A, only=None):
	maps, worlds = door_maps(rd, A); out = []
	keys = picture_inputs(rd, maps, worlds)
	files = {}
	for j, (own, held) in maps.items():
		if only and j != only:
			continue
		now = data_sum(rd, j); made = made_of(rd, j)
		out += [(j, p) for p in ('check', 'layers', 'sheet') if made.get(p) != now]
		out.extend((j, p) for p, _, _ in pending_pictures(rd, A, j, held, made, keys, files))
	return out

def door(rd, A, args, pre):
	import tempfile
	import subprocess
	import time
	maps, worlds = door_maps(rd, A); langs = A['languages']; sheets = A.get('sheets', {})
	pending = stale(rd, A) if not args.map or args.cached_pictures else []
	todo = [args.map] if args.map else sorted({j for j, _ in pending}, key=list(maps).index)
	if args.map and args.map not in maps:
		sys.exit('%s is no drawn map of %s' % (args.map, ', '.join(A['worlds'])))
	if args.habitats:
		import atlas_habitats as habitats
		habitats.bind(os.path.join(rd.MAPS, args.map, 'places.json'), rd.part(args.map, 'shape'), load(args.habitats))
	if args.cached_pictures and any(p in ('check', 'layers') for j, p in pending):
		sys.exit('changed map inputs require change without --cached-pictures')
	if not todo:
		print('the door: all maps current')
		return
	start = time.monotonic()
	spent = []; failed = []; pictures = {}; redraw = {}
	def run(what, *words):
		t = time.monotonic()
		got = subprocess.run([sys.executable, os.path.abspath(__file__)] + pre + list(words), capture_output=True, text=True, encoding='utf-8', errors='replace')
		lines = [l for l in (got.stdout + got.stderr).splitlines() if l.strip()]
		duration = time.monotonic() - t
		spent.append((what, duration))
		print('  %-34s %5.1f s  %s' % (what, duration, (lines[-1] if lines else '')[:200]))
		if got.returncode:
			print('\n'.join('      ' + l for l in lines if 'does not hold' in l or 'Error' in l or 'Traceback' in l or l is lines[-1]))
		return got.returncode == 0
	for j in ([] if args.cached_pictures else todo):
		if not args.map and not any(k == j for k, _ in pending):
			continue
		own, held = maps[j]; made = made_of(rd, j)
		if args.height_key is not None:
			rd.words.bind_heights(os.path.join(rd.MAPS, j, 'names.json'), rd.part(j, 'shape')['relief'],
			 langs, args.height_key, rd.town_heights(rd.heights_of(j, rd.world_of(own))))
		options = (['--low-shores'] if args.low_shores else []) + (['--weather-benches'] if args.weather_benches else [])
		if args.fold_massifs:
			options.append('--fold-massifs')
		if args.recover_shelves:
			options.extend(['--recover-shelves', args.recover_shelves])
		if args.bind_labels:
			options.extend(['--bind-labels', args.bind_labels])
		if not run('%s: mend' % j, 'mend', '--map', j, *options):
			failed.append(j); continue
		now = data_sum(rd, j)
		def keep(part):
			made[part] = now; made_write(rd, j, made, parts_of(A, held))
		if (made.get('check') != now or args.fresh) and not all(run('%s: check in %s' % (j, w), 'check', '--world', w, '--map', j) for w in held):
			failed.append(j); continue
		keep('check')
		if made.get('layers') != now or args.fresh:
			with tempfile.TemporaryDirectory(prefix='atlas-layers-') as to:
				ok = run('%s: layers' % j, 'export', '--world', own, '--map', j, '--to', to)
			if not ok:
				failed.append(j); continue
			keep('layers')
		if args.sheet:
			keep('sheet')


	keys = picture_inputs(rd, maps, worlds)
	files = {}
	for j, (_, held) in maps.items():
		made = made_of(rd, j)
		if j in failed or made.get('check') != data_sum(rd, j):
			continue
		if args.cached_pictures and j not in todo:
			continue
		for p, target, lang in pending_pictures(rd, A, j, held, made, keys, files, args.fresh and j in todo):
			if target == j:
				pictures.setdefault(j, []).append(lang)
			else:
				redraw.setdefault(target, set()).add(lang)
	cache = ['--cached-pictures'] if args.cached_pictures else []
	def draw_map(j):
		languages = ','.join(pictures[j])
		return run('%s: picture %s' % (j, languages), 'draw', '--world', maps[j][0], '--map', j, '--lang', languages, *cache)
	def draw_world(w):
		languages = ','.join(l for l in langs if l in redraw[w])
		return run('%s: world %s' % (w, languages), 'draw', '--world', w, '--lang', languages, *cache)


	results = {}
	if not cache and len(pictures) == len(redraw) == 1 and not failed and (os.cpu_count() or 1) > 1:
		from concurrent.futures import ThreadPoolExecutor
		j = next(iter(pictures)); w = next(iter(redraw))
		for lang in pictures[j]:
			rd.words.in_language(rd.part(j, 'names'), lang, j)
		t = time.monotonic()
		rd.ground_of(j, rd.world_of(maps[j][0]), rd.KEPT)
		spent.append(('%s: base' % j, time.monotonic() - t))
		with ThreadPoolExecutor(max_workers=1) as pool:
			task = pool.submit(draw_world, w)
			results[j] = draw_map(j)
			results[w] = task.result()
	for j, needed in pictures.items():
		if not (results[j] if j in results else draw_map(j)):
			failed.append(j); continue
		made = made_of(rd, j)
		made.update({'picture_%s' % l: picture_sum(rd, keys, j, l) for l in needed})
		made_write(rd, j, made, parts_of(A, maps[j][1]))
	for w, needed in redraw.items():
		if any(j in failed for j in worlds[w]):
			print('  %s: its picture waits for the maps whose check does not hold' % w); continue
		if not (results[w] if w in results else draw_world(w)):
			failed.append(w); continue
		drawn = {'world_%s_%s' % (w, l): picture_sum(rd, keys, w, l) for l in needed}
		for j in worlds[w]:
			made = made_of(rd, j)
			made.update(drawn)
			made_write(rd, j, made, parts_of(A, maps[j][1]))
	left = stale(rd, A)
	by = {}
	for what, t in spent:
		part = what.split(': ')[-1].split(' ')[0]
		by[part] = by.get(part, 0.0) + t
	print('the door: %d map%s (%s), %.1f s elapsed (%s)' % (len(todo), 's' if len(todo) != 1 else '', ', '.join(todo) or '-', time.monotonic() - start, ', '.join('%s %.1f s' % kv for kv in by.items()) or 'nothing to make'))
	for j in sorted({j for j, _ in left}, key=list(maps).index):
		parts = [p for k, p in left if k == j]
		print('STALE  %s: %s%s' % (j, ', '.join(parts), '; its sheet %s is read against the check\'s lines, corrected, then: python Tools/world/atlas.py change --map %s --sheet' % (sheets.get(j, '(atlas.json, sheets, names none)'), j) if parts == ['sheet'] else ''))
	sys.exit(1 if failed or left else 0)

def main():
	ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
	ap.add_argument('command', choices=('brief', 'check', 'draw', 'states', 'freeze', 'export', 'mend', 'stale', 'change', 'seam'))
	ap.add_argument('--against', help='seam: adjacent owner whose relief stays fixed')
	ap.add_argument('--strip-m', type=float, help='seam: width in metres to taper a receiver-side vertex transfer')
	ap.add_argument('--require-fords', action='store_true', help='check: refuse a map-only result without the terrain recipe for W11')
	ap.add_argument('--low-shores', action='store_true', help='change --map: request a shore lattice even for a low bed')
	ap.add_argument('--weather-benches', action='store_true', help='change --map: recut exposed bench outlines, retaining the policy on later changes')
	ap.add_argument('--recover-shelves', help='change --map: recover source shelf polygons from a shape file only if they fit to the existing vertices')
	ap.add_argument('--fold-massifs', action='store_true', help='change --map: bend the shoulders of major elongated massifs and interior ranges')
	ap.add_argument('--habitats', help='change --map: bind dry habitat roles and local terrace prominence from a JSON request')
	ap.add_argument('--height-key', type=int, help='change --map: bind elevations starting at this legend note (from 1, en or fr)')
	ap.add_argument('--bind-labels', help='change --map: convert selected labels using a semantic binding request (JSON)')
	ap.add_argument('--again', help='mend: the rivers (a,b) whose computed head the generated ground refused: the next nearest cause is taken')
	ap.add_argument('--sheet', action='store_true', help='change: the map\'s sheet has been read against the check\'s lines and says what the data say')
	ap.add_argument('--world', help='the world (a folder of the maps\' folder with its brief.json): the reference when none is given')
	ap.add_argument('--map', help='one region\'s map (a folder of the maps\' folder)')
	ap.add_argument('--maps', help='map directory (default: world in this workspace)')
	ap.add_argument('--kept', help='where the grounds of that other folder are kept between two drawings')
	ap.add_argument('--lang', help='draw: comma-separated subset of atlas languages (default: all configured, English if omitted in atlas.json)')
	ap.add_argument('--px', help='draw: metres a pixel (a trial)')
	ap.add_argument('--to', help='draw, check: write the pictures here; export: the folder the layers are written in')
	ap.add_argument('--fresh', action='store_true', help='draw: ignore kept grounds; change: repeat the steps, reusing valid grounds')
	ap.add_argument('--cached-pictures', action='store_true', help='change: repair stale overlays only, fail on a cache miss')
	ap.add_argument('--all', action='store_true', help='draw: every region\'s own picture, then the world\'s')
	ap.add_argument('--cell', default='4', help='export: metres a cell (4 for a trial, 1 for the hand-over)')
	args = ap.parse_args()
	if args.lang is not None and args.command != 'draw':
		ap.error('--lang is for draw. Configure languages in atlas.json for other commands.')
	if args.command == 'seam':
		if not (args.map and args.against and args.to and args.strip_m is not None):
			ap.error('seam requires --map RECEIVER --against OWNER --strip-m METRES --to NEWFILE')
	elif args.against or args.strip_m is not None:
		ap.error('--against and --strip-m are for seam')
	if args.habitats and (args.command != 'change' or not args.map or args.cached_pictures):
		ap.error('--habitats requires change with one --map')
	if args.cached_pictures and (args.command not in ('change', 'draw') or args.fresh or args.px or args.to or args.sheet
	 or args.bind_labels or args.height_key is not None or args.low_shores or args.weather_benches or args.fold_massifs):
		ap.error('--cached-pictures requires change or draw with no rebuild or data edits')
	if args.height_key is not None and (args.command != 'change' or not args.map):
		ap.error('--height-key requires change with one --map')
	if args.bind_labels and (args.command not in ('change', 'mend') or not args.map):
		ap.error('--bind-labels requires change or mend with one --map')
	if args.low_shores and (args.command not in ('change', 'mend') or not args.map):
		ap.error('--low-shores requires change or mend with one --map')
	if args.weather_benches and (args.command not in ('change', 'mend') or not args.map):
		ap.error('--weather-benches requires change or mend with one --map')
	if args.recover_shelves and (args.command not in ('change', 'mend') or not args.map or args.cached_pictures):
		ap.error('--recover-shelves requires change or mend with one --map')
	if args.fold_massifs and (args.command not in ('change', 'mend') or not args.map):
		ap.error('--fold-massifs requires change or mend with one --map')
	if args.require_fords and args.command != 'check':
		ap.error('--require-fords is for check')
	import numpy as np
	import region_draft as rd
	if args.maps:
		rd.MAPS = os.path.abspath(args.maps)
		rd.KEPT = os.path.abspath(args.kept or os.path.join(args.maps, 'kept'))
	A = rd.part('', 'atlas')
	try:
		A['languages'] = rd.words.project_languages(A)
	except ValueError as exc:
		ap.error(str(exc))
	if args.command in ('mend', 'stale', 'change'):
		A.setdefault('worlds', [A['reference']])
		maps, _ = door_maps(rd, A)
		if args.command == 'mend':
			if args.map and args.map not in maps:
				sys.exit('%s is no drawn map of %s' % (args.map, ', '.join(A['worlds'])))

			import caves, fords, shore_fit, label_anchors
			left = 0
			for j in ([args.map] if args.map else list(maps)):
				W = rd.world_of(j)
				if args.recover_shelves:
					rd.recover_shelves(j, W, args.recover_shelves)
				rd.spines.mend(rd, j, W, args.fold_massifs)
				shore_fit.mend(rd, j, W, args.low_shores)
				left += rd.mend_shelves(j, W, args.weather_benches) + rd.mend_sources(j, W, tuple((args.again or '').split(',')) if args.map else ())
				left += fords.mend(rd, j, W)
				left += rd.rifts.mend(rd, j, W)
				left += caves.mend(rd, j, W)
				if not left:
					label_anchors.mend(rd, j, args.bind_labels)
			sys.exit(1 if left else 0)
		if args.command == 'stale':
			left = stale(rd, A, args.map)
			for j in sorted({j for j, _ in left}, key=list(maps).index):
				print('STALE  %s: %s, inputs or outputs do not match: python Tools/world/atlas.py change --map %s' % (j, ', '.join(p for k, p in left if k == j), j))
			print('%d map%s of %d level with %s data%s' % (len(maps) - len({j for j, _ in left}), 's' if len(maps) - len({j for j, _ in left}) != 1 else '', len(maps), 'their', '' if not left else '; what a part costs: %s' % ', '.join('%s %s' % kv for kv in COSTS.items())))
			sys.exit(1 if left else 0)
		return door(rd, A, args, ['--maps', rd.MAPS, '--kept', rd.KEPT] if args.maps else [])
	wid = args.world or rd.reference()
	path = os.path.join(rd.MAPS, wid, 'brief.json')
	if not os.path.exists(path):
		sys.exit('%s has no brief (%s): a world starts as a brief' % (wid, path))
	B = load(path)
	bad = brief_faults(B)
	for b in bad:
		print('brief of %s, does not hold: %s' % (wid, b))
	if bad:
		sys.exit(1)
	print('brief of %s: %d region%s (%s), 0 faults' % (wid, len(B['regions']), 's' if len(B['regions']) > 1 else '', ', '.join('%s: %s' % (r['id'], r['state']) for r in B['regions'])))
	if args.command == 'brief':
		return
	W = rd.world_of(wid)
	bad = layout_faults(B, W, rd)
	for b in bad:
		print('layout of %s, does not say what its brief asks: %s' % (wid, b))
	if bad:
		sys.exit(1)
	if args.map and args.map not in maps_of(B):
		sys.exit('%s is the map of no region of %s (%s)' % (args.map, wid, ', '.join(maps_of(B))))
	if args.command == 'seam':
		import atlas_seams
		faults = frozen_faults(rd, np, B, W)
		if faults:
			sys.exit('\n'.join(faults))
		try:
			atlas_seams.run(rd, B, W, args, FROZEN)
		except (ValueError, OSError) as exc:
			sys.exit(str(exc))
		return
	if args.command == 'states':
		for r in B['regions']:
			print('%s: map %s, %s%s%s' % (r['id'], r['map'], r['state'], ', frozen' if os.path.exists(os.path.join(rd.MAPS, r['map'], LOCK)) else '', ', as in %s' % r['as_in'] if r.get('as_in') else ''))
		return
	if args.command == 'freeze':
		if not args.map:
			sys.exit('freeze --map <map>')
		freeze(rd, np, B, W, args.map); return
	if args.command == 'export':
		if not args.map or not args.to:
			sys.exit('export --map <map> --to <dir>')
		export(rd, np, B, W, args.map, args.to, float(args.cell)); return
	if args.command == 'check':
		import fords
		recipe = fords.water_rule(rd, W, required=args.require_fords)
		faults = rd.check(W, args.map, args.to)
		causes = 0
		for r in B['regions']:
			if r.get('as_in') or (args.map and r['map'] != args.map):
				continue
			bad = cause_faults(rd, W, r['map']) + zone_faults(rd, r)
			names = rd.part(r['map'], 'names')
			if '{height:' in json.dumps(names):
				towns = rd.town_heights(rd.heights_of(r['map'], W))
				try:
					rd.words.check_fields(names)
					for lang in A['languages']:
						rd.words.height_text(rd.words.in_language(names, lang, r['map']), rd.part(r['map'], 'shape')['relief'], lang, towns)
				except ValueError as ex:
					bad.append(str(ex))
			for b in bad:
				print('%s, does not hold: %s' % (r['map'], b))
			causes += len(bad)
		frozen = frozen_faults(rd, np, B, W, args.map)
		for b in frozen:
			print('does not hold: %s' % b)
		scope = '' if recipe else 'map only, W11 skipped (no ground.json); '
		print('%s: %sbrief and layout agree; %d faults of the drafts\' rules; %d faults of the causes and the zones; %d faults of the frozen regions' % (wid, scope, faults, causes, len(frozen)))
		sys.exit(1 if faults or causes or frozen else 0)

	m = float(args.px) if args.px else None
	todo = [e['id'] for e in W['maps'] if not e.get('as_in')] + [wid] if args.all else [args.map or wid]
	languages = args.lang.split(',') if args.lang is not None else A['languages']
	if len(set(languages)) != len(languages) or not set(languages) <= set(A['languages']):
		ap.error('--lang requires distinct languages configured in atlas.json: ' + ', '.join(A['languages']))
	for lang in languages:
		if lang not in W['rules']['heights']['legend']:
			ap.error('missing height legend in %s in %s/index.json' % (lang, wid))
	rd.CACHED_PICTURES = args.cached_pictures
	for j in todo:
		ground = None
		if args.cached_pictures and j != wid:
			ground = rd.cached_region(j, W)
		elif len(languages) > 1:
			for lang in languages:
				rd.words.in_language(rd.part(j, 'names'), lang, j)
			ground = rd.overview_ground(W, m, args.fresh) if j == wid else rd.ground_of(j, W, args.to or rd.KEPT, m or 1.0, args.fresh)
		for lang in languages:
			if j == wid:
				rd.draw_overview(W, args.to, m, args.fresh, lang, ground)
			else:
				rd.draw_region(j, W, args.to, m or 1.0, args.fresh, lang, ground)

if __name__ == '__main__':
	main()
