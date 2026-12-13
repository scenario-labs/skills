"""Transfer shared heights from an adjoining region onto the receiving edge."""
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy import sparse


def land_pair(B, W, owner, other, frozen):
	regions = {r['map']: r for r in B['regions']}
	order = [e['id'] for e in W['maps']]
	if owner == other or owner not in regions or other not in regions:
		raise ValueError('name two different maps of the same world')
	for a, b in ((owner, other), (other, owner)):
		r = regions[a]
		kinds = {e['kind'] for e in r['borders'] if e.get('with') == regions[b]['id']}
		if kinds != {'land'} or r.get('as_in'):
			raise ValueError('only an unambiguous two-sided land border can be fitted')
	if order.index(owner) >= order.index(other) or regions[other]['state'] in frozen:
		raise ValueError('the earlier owner stays fixed and the receiving map must be editable')


def corners(mask):
	out = np.zeros(tuple(n + 1 for n in mask.shape), bool)
	for i in (0, 1):
		for j in (0, 1):
			out[i:i + mask.shape[0], j:j + mask.shape[1]] |= mask
	return out


def shared(a, b):
	if np.any(a & b):
		raise ValueError('ambiguous ownership')
	nodes = np.zeros(tuple(n + 1 for n in a.shape), bool)
	for x, y, z in ((a, b, nodes), (a.T, b.T, nodes.T)):
		edge = (x[:, :-1] & y[:, 1:]) | (y[:, :-1] & x[:, 1:])
		z[:-1, 1:-1] |= edge
		z[1:, 1:-1] |= edge
	if not nodes.any():
		raise ValueError('no common land edges on this grid')
	return nodes


def trace(F, rc):
	h = np.pad(F['h'], 3)
	mask = np.pad(F['own'], 3)
	acc = np.zeros(len(rc[0]))
	count = np.zeros_like(acc)
	for i in (0, 1):
		for j in (0, 1):
			r, c = rc[0] + 3 - i, rc[1] + 3 - j
			valid = mask[r, c]
			r, c = r[valid], c[valid]
			centre = h[r, c].astype(float)
			v = centre.copy()
			for dr, dc, offset in ((1, 0, i - 0.5), (0, 1, j - 0.5)):
				u, w = (r - dr, c - dc), (r + dr, c + dc)
				uu, ww = (r - 2*dr, c - 2*dc), (r + 2*dr, c + 2*dc)
				lo = np.where(mask[u], centre - h[u], np.where(mask[w] & mask[ww], h[ww] - h[w], 0.))
				hi = np.where(mask[w], h[w] - centre, np.where(mask[u] & mask[uu], h[u] - h[uu], 0.))
				v += offset * np.where(lo * hi > 0, np.sign(lo) * np.minimum(abs(lo), abs(hi)), 0.)
			acc[valid] += v
			count[valid] += 1
	if not np.all(count) or not np.isfinite(acc).all():
		raise ValueError('missing or non-finite terrain at a seam node')
	return acc / count


def fit(A, B, cv, width):
	step = cv.m
	if not math.isfinite(width) or width < step:
		raise ValueError('the transfer strip must span at least one cell')
	edge = shared(A['own'], B['own'])
	rc = np.nonzero(edge)
	left, right = trace(A, rc), trace(B, rc)
	residual = left - right
	locked = corners((B['town'] | B['fresh'] | B['pools']) & B['own'])
	if np.any(locked[rc] & (residual != 0)):
		raise ValueError('seam would move a protected town or water surface')
	land = corners(B['own'])
	rim = np.zeros(edge.shape, float)
	rim[rc] = residual
	movable = land & ~locked & ~edge & (ndi.distance_transform_edt(~edge) * step < width)
	rr, cc = np.nonzero(movable)
	if rr.size:
		index = np.full(edge.shape, -1, np.int32)
		index[rr, cc] = np.arange(rr.size)
		diag = np.zeros(rr.size)
		rhs = np.zeros(rr.size)
		I, J = [], []
		own = np.pad(B['own'], 1)
		for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
			r, c = rr + dr, cc + dc
			inside = np.nonzero((r >= 0) & (r < edge.shape[0]) & (c >= 0) & (c < edge.shape[1]))[0]

			y, x = np.minimum(rr, r)[inside], np.minimum(cc, c)[inside]
			p = inside[own[y + 1, x + 1] | own[y + 1 - abs(dc), x + 1 - abs(dr)]]
			diag[p] += 1
			rhs[p] += rim[r[p], c[p]]
			target = index[r[p], c[p]]
			I.append(p[target >= 0])
			J.append(target[target >= 0])
		i, j = np.concatenate(I), np.concatenate(J)
		lap = sparse.diags(diag, format='csr') - sparse.csr_matrix((np.ones(len(i)), (i, j)), shape=(rr.size, rr.size))

		_, groups = sparse.csgraph.connected_components(lap, directed=False)
		use = np.isin(groups, groups[rhs != 0])
		if use.any():
			rim[rr[use], cc[use]] = sparse.linalg.spsolve(lap[use][:, use], rhs[use])
	if not np.isfinite(rim).all():
		raise ValueError('unresolved transfer strip')
	def xyz(r, c, z):
		return [cv.w0 + int(c) * step, cv.n0 - int(r) * step, float(z)]
	nodes = [xyz(r, c, z) + [float(v)] for r, c, z, v in zip(*rc, left, right)]
	change = np.nonzero(movable & (rim != 0))
	before = trace(B, change)
	patch = [xyz(r, c, new) + [float(old)] for r, c, new, old in zip(*change, before + rim[change], before)]
	return dict(cell_m=step, strip_m=width, frame=cv.box, boundary=nodes, interior=patch)


def apply(profile, points):
	result = points.copy()
	for part in ('boundary', 'interior'):
		for x, y, z, before in profile[part]:
			if points.get((x, y)) != before:
				raise ValueError('missing or stale receiver vertex at %g, %g' % (x, y))
			result[x, y] = z
	return result


def run(rd, B, W, args, frozen):
	owner, other = args.against, args.map
	land_pair(B, W, owner, other, frozen)
	step = float(args.cell)
	if not math.isfinite(step) or step <= 0:
		raise ValueError('cell must be positive')
	w, s, e, n = rd.part(other, 'index')['frame']['box']
	cv = rd.Canvas([w, n - math.ceil((n - s) / step) * step, w + math.ceil((e - w) / step) * step, n], step)
	A, C = (rd.fields(cv, W, j) for j in (owner, other))
	recipe = fit(A, C, cv, args.strip_m)
	recipe.update(world=W['id'], owner=owner, receiver=other,
	 doc='boundary and interior: [east,north,new receiver Z,old receiver Z] in metres. '
	  'Boundary uses the owner Z. Only valid on this common lattice. Rebuild when either input changes.')
	d = np.array([abs(z - v) for _, _, z, v in recipe['boundary']])
	peak = int(np.argmax(d))
	print('%d common land nodes, median %.4f m, peak %.4f m at %s, %d interior adjustments' %
	 (len(d), np.median(d), d[peak], recipe['boundary'][peak][:2], len(recipe['interior'])))
	with Path(args.to).open('x', encoding='ascii', newline='\n') as f:
		json.dump(recipe, f, allow_nan=False, separators=(',', ':'))
		f.write('\n')
