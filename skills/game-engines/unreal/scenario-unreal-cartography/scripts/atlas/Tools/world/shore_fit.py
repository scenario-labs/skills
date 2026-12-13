"""Fit coastal profiles to mapped shorelines."""
import base64
import hashlib
import json
import math
import os
import zlib

import numpy as np


FILE = 'shore.json'


def plots(rd, name):
	return sorted(t['plot'] for t in rd.part(name, 'places')['towns'].values() if isinstance(t, dict))


def automatic(relief, rules):
	if not rules.get('shore') or relief.get('shore', {}).get('kept'):
		return False
	knee = rules['shore']['top_m'] - rules['heights']['face_drop_m']
	return any(not b.get('sunk') and b['top_m'] + abs(b.get('top_roll', 0.5) * relief.get('roll_m', 3)) > knee
	 for b in relief.get('plateaus', []))


def origin(W):
	x, _, _, y = W.get('frame', {}).get('box', (0, 0, 0, 0))
	return x, y


def source(rd, name, W):
	box = rd.part(name, 'index')['frame']['box']
	rule = W['rules']['shore']
	data = [3, name, box, origin(W), W.get('closure'), plots(rd, name),
	 rule['band_m'], rule['top_m'], W['rules']['heights']['face_drop_m']]
	for entry in W['maps']:
		with open(os.path.join(rd.MAPS, entry['id'], 'shape.json'), encoding='utf-8') as f:
			shape = json.load(f)
		points = shape['land']['outline'] + shape['land'].get('islands', [])
		if any(max(p[i] for p in points) + 300 < box[i] or min(p[i] for p in points) - 300 > box[i + 2] for i in range(2)):
			continue
		data.append([entry['id'], shape['seed'], shape['land']])
	return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def profile(cv, sea, rule, knee, stride=4, foundations=(), own=None, anchor=(0, 0)):
	band = float(rule['band_m'])
	pitch = stride * cv.m
	if not 0 < knee < rule['top_m'] or not 0 < pitch < band:
		raise ValueError('shore needs a positive knee below its ceiling and a lattice finer than the band')
	water = cv.dist(sea) if sea.any() else np.full(sea.shape, np.inf)


	x0, y0 = (anchor[0] - cv.w0) / cv.m, (cv.n0 - anchor[1]) / cv.m
	if abs(x0 - round(x0)) > 1e-6 or abs(y0 - round(y0)) > 1e-6:
		raise ValueError('shore canvas is not aligned with the world cell grid')
	col = round(x0) % stride
	row = round(y0) % stride
	dist = water[row::stride, col::stride]
	if not dist.size:
		raise ValueError('shore canvas needs at least one world lattice sample')


	for w, s, e, n in foundations:
		on_plot = (cv.ee >= w) & (cv.ee <= e) & (cv.nn >= s) & (cv.nn <= n)
		if not (own & on_plot & (water <= band)).any():
			continue
		x, y = cv.E[col::stride][None, :], cv.N[row::stride][:, None]
		dx = np.maximum(0, np.maximum(w - x, x - e))
		dy = np.maximum(0, np.maximum(s - y, y - n))
		dist = np.minimum(dist, np.hypot(dx, dy) + band)
	u = np.clip((dist - band - math.sqrt(2) * pitch) / (band / 3), 0, 1)
	grid = np.rint(255 * (1 - u * u * (3 - 2 * u))).astype(np.uint8)
	return dict(east_m=float(cv.E[col]), north_m=float(cv.N[row]), spacing_m=pitch, rows=grid.shape[0],
	 cols=grid.shape[1], band_m=band, top_m=rule['top_m'], knee_depth_m=knee,
	 weights=base64.b64encode(zlib.compress(grid.tobytes(), 9)).decode('ascii'))


def mend(rd, name, W, enable=False):
	path = os.path.join(rd.MAPS, name, FILE)
	if not enable and not os.path.isfile(path) and not automatic(rd.part(name, 'shape')['relief'], W['rules']):
		return
	key = source(rd, name, W)
	if os.path.isfile(path):
		with open(path, encoding='utf-8') as f:
			if json.load(f)['source'] == key:
				return
	cv = rd.Canvas(rd.part(name, 'index')['frame']['box'], 2.0)
	F = rd.fields(cv, W, name)
	if F['shape']['relief'].get('shore', {}).get('kept'):
		raise ValueError('a map with named shore exceptions needs their review before fitting')
	rules = W['rules']
	fit = profile(cv, F['sea'], rules['shore'], rules['heights']['face_drop_m'],
	 foundations=plots(rd, name), own=F['own'], anchor=origin(W))
	doc = ('WRITTEN by atlas.py change. A sea-facing fold for raised blocks and level coastal plots. The lattice is in '
	 'world metres, row zero north. weights: zlib then base64, row-major unsigned bytes, 255 is the full '
	 'fold. Bilinear weights return smoothly to zero inland. The sea excludes neighbouring land and the '
	 'closing range. The nominal beds and the coastline are unchanged.')
	with open(path, 'w', encoding='utf-8', newline='\n') as f:
		json.dump(dict(doc=doc, source=key, profile=fit), f, indent='\t')
		f.write('\n')
