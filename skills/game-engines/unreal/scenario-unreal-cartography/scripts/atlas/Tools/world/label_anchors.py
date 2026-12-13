"""Resolve labels attached to map geometry."""
import json
import math
from pathlib import Path


def sources(shape, places):
	relief = shape.get('relief', {})
	water = shape.get('water', {})
	for kind, rows in (
	 ('mount', relief.get('mounts', [])), ('bed', relief.get('plateaus', [])),
	 ('lake', water.get('lakes', [])), ('river', water.get('rivers', {})),
	 ('way', places.get('ways', {}).get('list', [])), ('key', places.get('key_places', {})),
	 ('sign', places.get('signs', {}).get('list', [])),
	 ('wood', places.get('woods', {}).get('stands', [])), ('hollow', places.get('hollows', {}).get('list', []))):
		yield kind, rows


def catalog(shape, places):
	index = {}
	for kind, rows in sources(shape, places):
		field = 'kind' if kind == 'sign' else 'id'
		entries = rows.items() if isinstance(rows, dict) else ((v.get(field), v) for v in rows if isinstance(v, dict))
		index[kind] = {}
		for name, feature in entries:
			if not name or not isinstance(feature, dict):
				continue
			index[kind][name] = feature if name not in index[kind] else None
	return index


def target(index, ref):
	kind, _, name = str(ref).partition('/')
	if kind not in index or not name or '/' in name:
		raise ValueError('invalid label reference %s' % ref)
	if name not in index[kind]:
		return None
	if index[kind][name] is None:
		raise ValueError('ambiguous label reference %s' % ref)
	return index[kind][name]


def pair(q):
	if not isinstance(q, (list, tuple)) or len(q) != 2 or not all(type(v) in (float, int) and math.isfinite(v) for v in q):
		raise ValueError('expected a finite pair of metres')
	return q


def anchor(feature, label, old=None):
	if feature.get('outline') and label['of'].startswith('bed/') and ('along' in label or old is not None):
		outline = feature['outline']
		return anchor({'line': outline + outline[:1]}, label, old)
	if 'line' in feature:
		line = feature['line']
		legs = [(a, b, math.dist(pair(a), pair(b))) for a, b in zip(line, line[1:]) if a != b]
		length = sum(d for a, b, d in legs)
		if not length:
			raise ValueError('label has a zero-length line')
		if old is not None:
			best = math.inf
			start = 0.
			for a, b, d in legs:
				t = max(0., min(1., sum((x - u) * (v - u) for x, u, v in zip(old, a, b)) / (d * d)))
				gap = math.dist(old, [u + t * (v - u) for u, v in zip(a, b)])
				if gap < best:
					best = gap
					label['along'] = round((start + t * d) / length, 9)
				start += d
		fraction = label.get('along')
		if type(fraction) not in (int, float) or not 0 <= fraction <= 1:
			raise ValueError('label needs along in [0,1]')
		left = fraction * length
		for a, b, d in legs:
			if left <= d:
				return [u + left / d * (v - u) for u, v in zip(a, b)]
			left -= d
		return line[-1]
	if 'along' in label:
		raise ValueError('only a line accepts along')
	if feature.get('outline'):
		return [(min(c) + max(c)) / 2 for c in zip(*(pair(q) for q in feature['outline']))]
	if feature.get('lobes'):
		return pair(feature['lobes'][0][:2])
	return pair(feature.get('centre', feature.get('at')))


def position(feature, label, reach):
	off = pair(label['off'])
	if type(reach) not in (int, float) or not math.isfinite(reach) or reach < 0:
		raise ValueError('labels need a non-negative reach_m')
	if math.hypot(*off) > reach:
		raise ValueError('label too far from %s' % label['of'])
	return [round(v + t, 3) for v, t in zip(anchor(feature, label), off)]


def resolve(names, shape, places, frame, mend=False):
	labels = names['labels']
	rows = []
	index = catalog(shape, places)
	for row in labels['list']:
		if 'of' not in row:
			if 'off' in row or 'along' in row:
				raise ValueError('offset without a label target')
			rows.append(row)
			continue
		if 'at' in row:
			raise ValueError('bound label %s also has fixed coordinates' % row['of'])
		feature = target(index, row['of'])
		if feature is None:
			if mend and labels.get('retire_missing') is True:
				print('  retiring label of missing %s' % row['of'])
				continue
			raise ValueError('label has no feature %s' % row['of'])
		at = position(feature, row, labels.get('reach_m'))
		if not (frame[0] <= at[0] <= frame[2] and frame[1] <= at[1] <= frame[3]):
			raise ValueError('label of %s is outside its frame' % row['of'])
		rows.append(row if mend else dict(row, at=at))
	return dict(names, labels=dict(labels, list=rows))


def bind(names, shape, places, request):
	index = catalog(shape, places)
	labels = names['labels']
	reach = request['reach_m']
	rows = []
	seen = set()
	links = request['bindings']
	dropped = request.get('retired', {})
	for text, ref in dropped.items():
		if target(index, ref) is not None or text in links:
			raise ValueError('refusing to retire a living subject %s' % ref)
	for row in labels['list']:
		text = row['text']
		if isinstance(text, dict):
			text = text.get(request['language'])
		if text in dropped:
			if 'of' in row and row['of'] != dropped[text]:
				raise ValueError('retirement does not match %s' % row['of'])
			continue
		if text not in links:
			rows.append(row)
			continue
		ref = links[text]
		if text in seen or target(index, ref) is None:
			raise ValueError('missing feature or duplicate name for %s' % ref)
		seen.add(text)
		if 'of' in row:
			if row['of'] != ref:
				raise ValueError('cannot rebind %s to %s' % (row['of'], ref))
			rows.append(row)
			continue
		bound = dict(row, of=ref)
		old = pair(bound.pop('at'))
		base = anchor(target(index, ref), bound, old)
		shift = [round(v - u, 3) for v, u in zip(old, base)]
		bound['off'] = shift if math.hypot(*shift) <= reach else [0, 0]
		rows.append(bound)
	if set(links) != seen:
		raise ValueError('unknown labels: %s' % sorted(set(links) - seen))
	out = dict(labels, list=rows, reach_m=reach, retire_missing=request.get('retire_missing', False))
	out['doc'] = ('Fixed names say at in metres. A feature label says of (kind/id), off (east, north in metres), '
	 'and along for lines and bed rims (fraction of length). All languages follow one position. '
	 'Only a missing subject retires a bound name. The reach limits its offset, not the size of the feature.')
	return dict(names, labels=out)


def encode(value):
	return json.dumps(value, ensure_ascii=False, allow_nan=False)


def label_text(text, labels):
	key = text.index('"labels"')
	start = text.index('{', key)
	end = json.JSONDecoder().raw_decode(text, start)[1]
	rows = [',\n'.join('\t' * 4 + encode(k) + ': ' + encode(v) for k, v in row.items()) for row in labels['list']]
	body = ['\t\t' + encode(k) + ': ' + encode(v) for k, v in labels.items() if k != 'list']
	body.append('\t\t"list": [\n' + ',\n'.join('\t\t\t{\n' + row + '\n\t\t\t}' for row in rows) + '\n\t\t]')
	out = text[:start] + '{\n' + ',\n'.join(body) + '\n\t}' + text[end:]
	if json.loads(out) != dict(json.loads(text), labels=labels):
		raise ValueError('the label edit touched another map field')
	return out


def amend_reasons(text, reasons):
	places = json.loads(text)
	index = catalog({}, places)
	for wood, reason in reasons.items():
		stand = target(index, 'wood/' + wood)
		if not stand or not isinstance(reason, str) or not reason.strip():
			raise ValueError('missing stand or reason for %s' % wood)
		old = encode(stand['reason'])
		if text.count(old) != 1:
			raise ValueError('ambiguous stand reason for %s' % wood)
		text = text.replace(old, encode(reason))
		stand['reason'] = reason
	if json.loads(text) != places:
		raise ValueError('the reason edit touched another map field')
	return text


def mend(rd, map_id, request=None):
	root = Path(rd.MAPS) / map_id
	path = root / 'names.json'
	source = path.read_text(encoding='utf-8')
	names = json.loads(source)
	if not request and not any('of' in r for r in names.get('labels', {}).get('list', [])):
		return
	shape, places = rd.part(map_id, 'shape'), rd.part(map_id, 'places')
	plan = json.loads(Path(request).read_text(encoding='utf-8')) if request else {}
	fixed = bind(names, shape, places, plan) if request else names
	fixed = resolve(fixed, shape, places, rd.part(map_id, 'index')['frame']['box'], mend=True)
	new_names = label_text(source, fixed['labels']) if fixed != names else source
	if plan.get('wood_reasons'):
		if (root / 'frozen.json').exists():
			raise ValueError('cannot edit the stands of a frozen map')
		wood_path = root / 'places.json'
		original = wood_path.read_text(encoding='utf-8')
		changed = amend_reasons(original, plan['wood_reasons'])
		if original != changed:
			wood_path.write_text(changed, encoding='utf-8', newline='\n')
	if new_names != source:
		path.write_text(new_names, encoding='utf-8', newline='\n')
