"""Resolve translated labels, captions and elevation placeholders."""
import json
import re
import sys
from pathlib import Path

LANGUAGES = ('en', 'fr', 'es', 'pt-BR', 'ja')
WRITTEN = 'en'

def project_languages(atlas):
	langs = atlas.get('languages', [WRITTEN])
	if (not isinstance(langs, list) or not langs or any(lang not in LANGUAGES for lang in langs)
	 or len(set(langs)) != len(langs)):
		raise ValueError('languages must be a nonempty list of distinct codes from ' + ', '.join(LANGUAGES))
	return langs

def require_caption(labels, languages, where):
	for lang in languages:
		value = labels.get(lang) if isinstance(labels, dict) else None
		if not isinstance(value, str) or not value.strip():
			raise ValueError('missing %s caption in %s' % (where, lang))

def is_text(node):
	return isinstance(node, dict) and bool(node) and all(k in LANGUAGES for k in node)

def suffix(lang):
	return '_' + lang

HEIGHT = re.compile(r'\{height:([^{}]+)\}')

def check_fields(names):
	for row in [l['text'] for l in names['labels']['list']] + names.get('legend', {}).get('notes', []):
		if is_text(row) and len({tuple(sorted(HEIGHT.findall(s))) for s in row.values()}) > 1:
			raise ValueError('inconsistent translated elevations: %s' % row)

def height_text(names, relief, lang, towns):
	beds = {b['id']: b['top_m'] for b in relief.get('plateaus', [])}
	mounts = {m['id']: m for m in relief.get('mounts', []) if m.get('steps')}
	def number(v):
		text = '%g' % v
		return text.replace('.', ',') if lang == 'fr' else text
	def field(match):
		kind, _, key = match[1].partition(':')
		if kind == 'bed' and key in beds:
			return number(beds[key])
		if kind == 'town' and not key and towns:
			return ' / '.join(map(number, towns))
		if kind == 'range' and not key and beds:
			steps = {s for m in mounts.values() for s in m['steps']}
			levels = [v for k, v in beds.items() if k not in steps]
			if levels:
				return '%s - %s' % (number(min(levels)), number(max(levels)))
		if kind in ('steps', 'summit') and key in mounts:
			mount = mounts[key]
			missing = [k for k in mount['steps'] if k not in beds]
			if missing:
				raise ValueError('missing beds for %s: %s' % (key, ', '.join(missing)))
			steps = [beds[k] for k in mount['steps']]
			if kind == 'steps':
				return ' / '.join(map(number, steps))
			return number(steps[-1] + mount['height_m'])
		raise ValueError('unknown height field %s' % match[0])
	def resolve(s):
		out = HEIGHT.sub(field, s)
		if '{height:' in out:
			raise ValueError('incomplete height field in %s' % s)
		return out
	for label in names['labels']['list']:
		label['text'] = resolve(label['text'])
	if 'notes' in names.get('legend', {}):
		names['legend']['notes'] = [resolve(s) for s in names['legend']['notes']]
	return names

def bind_heights(path, relief, languages, first_note, towns):
	path = Path(path)
	original = text = path.read_text(encoding='utf-8')
	names = json.loads(text)
	mounts = [q for q in relief.get('mounts', []) if q.get('steps')]
	def replace(before, after):
		nonlocal text
		old = json.dumps(before, ensure_ascii=False)
		if text.count(old) != 1:
			raise ValueError('need one unambiguous inline source: %s' % old)
		text = text.replace(old, json.dumps(after, ensure_ascii=False))
	for label in names['labels']['list']:
		caption = label['text']
		if not is_text(caption) or not all(re.fullmatch(r'\d+(?:[.,]\d+)?\s*m', s) for s in caption.values()):
			continue
		x, y = label['at']
		near = [q['id'] for q in mounts if ((x - q['centre'][0]) / q['half_east'])**2 + ((y - q['centre'][1]) / q['half_north'])**2 <= 1]
		if len(near) != 1:
			raise ValueError('no unique stepped massif for %s' % caption)
		replace(label, dict(label, text={l: '{height:summit:%s} m' % near[0] for l in caption}))

	rows = [{'fr': 'Strates hors massifs   {height:range} m', 'en': 'Beds outside massifs   {height:range} m'}]
	if towns:
		rows.append({'fr': 'Altitude en ville   {height:town} m', 'en': 'Town elevation   {height:town} m'})
	for q in mounts:
		key = q['id']
		rows.append({'fr': 'Gradins   {height:steps:%s} m' % key, 'en': 'Rock steps   {height:steps:%s} m' % key})
		rows.append({'fr': 'Sommet   {height:summit:%s} m' % key, 'en': 'Summit   {height:summit:%s} m' % key})
	notes = names['legend']['notes']
	if first_note < 1 or first_note - 1 + len(rows) > len(notes):
		raise ValueError('not enough height notes for this key')
	for i, row in enumerate(rows, first_note - 1):
		old = notes[i]
		if not is_text(old) or not set(languages) <= set(old) <= set(row):
			raise ValueError('height note %d needs project translations supported by --height-key (en, fr)' % (i + 1))
		row = {lang: row[lang] for lang in old}
		if old == row:
			continue
		if any(not re.search(r'\d+\s*m\b', s) or re.search(r'contour|scale', s, re.I) for s in old.values()):
			raise ValueError('expected a height note at line %d' % (i + 1))
		replace(old, row)
	result = json.loads(text)
	check_fields(result)
	for lang in languages:
		height_text(in_language(result, lang, path.parent.name), relief, lang, towns)
	if original != text:
		path.write_text(text, encoding='utf-8', newline='\n')

def in_language(names, lang, where):
	if lang not in LANGUAGES:
		sys.exit('%s is not a supported language: %s' % (lang, ', '.join(LANGUAGES)))
	lacking = []
	def shown(node, path):
		if isinstance(node, str) and (lang != WRITTEN or not node.strip()):
			lacking.append('%s: %s' % (path, node))
	def walk(node, path, text=False):
		if is_text(node):
			if not isinstance(node.get(lang), str) or not node[lang].strip():
				lacking.append('%s: %s' % (path, node.get(WRITTEN, next(iter(node.values())))))
				return node.get(WRITTEN)
			return node[lang]
		if isinstance(node, dict):
			return {k: (v if k == 'doc' else walk(v, path + '.' + k, text)) for k, v in node.items()}
		if isinstance(node, list):
			return [walk(v, '%s[%d]' % (path, i), text) for i, v in enumerate(node)]
		if text:
			shown(node, path)
		return node
	out = dict(names)
	labels = names.get('labels', {})
	out['labels'] = dict(labels, list=[])
	for i, l in enumerate(labels.get('list', [])):
		shown(l.get('text'), 'labels[%d]' % i)
		out['labels']['list'].append(walk(l, 'labels[%d]' % i))
	if 'legend' in names:
		out['legend'] = walk(names['legend'], 'legend', True)
	if lacking:
		print('%s: %d texts are not written in %s (%s/names.json):' % (where, len(lacking), lang, where))
		for s in lacking[:12]:
			print('    ' + s.encode('ascii', 'replace').decode())
		if len(lacking) > 12:
			print('    ... and %d more' % (len(lacking) - 12))
		sys.exit(1)
	return out
