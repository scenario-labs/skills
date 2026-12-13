"""Shared raster coordinates, strokes and canvas helpers for map rendering."""
import os

import numpy as np
from PIL import ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
PANEL = 640
INK, PAPER = (34, 30, 26), (250, 246, 236)
FRESH, FRESH_EDGE = (84, 156, 212, 255), (40, 100, 160, 255)
WAY, WAY_EDGE = (242, 224, 178, 255), (92, 68, 42, 255)

# ---------------------------------------------------------------- helpers
def font(face, size):
	name = {'roman': 'georgia.ttf', 'bold': 'georgiab.ttf', 'italic': 'georgiai.ttf', 'bold_italic': 'georgiaz.ttf'}[face]
	for n in (name, 'DejaVuSerif.ttf', 'arial.ttf'):
		try:
			return ImageFont.truetype(n, size)
		except OSError:
			pass
	return ImageFont.load_default()

def smooth(pts, n=8):
	if len(pts) < 3:
		return list(pts)
	p = [pts[0]] + list(pts) + [pts[-1]]
	out = []
	for i in range(1, len(p) - 2):
		for k in range(n):
			t = k / n
			q = []
			for c in (0, 1):
				a, b, e, f = p[i - 1][c], p[i][c], p[i + 1][c], p[i + 2][c]
				q.append(0.5 * ((2 * b) + (-a + e) * t + (2 * a - 5 * b + 4 * e - f) * t * t + (-a + 3 * b - 3 * e + f) * t ** 3))
			out.append(tuple(q))
	out.append(tuple(pts[-1]))
	return out

def step(t):
	t = np.clip(t, 0, 1)
	return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- what is drawn over the ground

def sign(dr, kind, x, y):
	r = 15
	dr.ellipse((x - r, y - r, x + r, y + r), fill=PAPER + (255,), outline=INK + (255,), width=2)
	if kind == 'farm':
		dr.rectangle((x - 7, y - 1, x + 7, y + 8), fill=(196, 150, 60, 255)); dr.polygon([(x - 9, y - 1), (x, y - 10), (x + 9, y - 1)], fill=(150, 84, 44, 255))
	elif kind == 'camp':
		dr.polygon([(x - 9, y + 7), (x, y - 9), (x + 9, y + 7)], fill=(214, 120, 40, 255))
	elif kind == 'elite':
		dr.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), outline=(232, 186, 40, 255), width=4)
		dr.polygon([(x - 8, y + 8), (x - 8, y - 9), (x + 9, y - 3), (x - 5, y + 1), (x - 5, y + 8)], fill=(176, 28, 40, 255))
	elif kind == 'view':
		dr.polygon([(x - 9, y + 6), (x - 2, y - 8), (x + 2, y - 1), (x + 6, y - 6), (x + 10, y + 6)], fill=(90, 96, 104, 255))
	elif kind == 'den':
		dr.pieslice((x - 9, y - 9, x + 9, y + 11), 180, 360, fill=(40, 36, 34, 255))
	elif kind == 'mine':
		dr.polygon([(x - 9, y + 7), (x, y - 8), (x + 9, y + 7)], fill=(120, 112, 104, 255)); dr.rectangle((x - 3, y, x + 3, y + 7), fill=(30, 26, 24, 255))
	elif kind == 'entry':
		dr.polygon([(x, y - 10), (x - 9, y + 7), (x + 9, y + 7)], fill=(226, 176, 30, 255))
	elif kind == 'fall':
		for k in (-5, 0, 5):
			dr.line((x + k, y - 8, x + k, y + 8), fill=(60, 130, 200, 255), width=2)
	elif kind == 'ford':
		dr.line((x - 8, y - 3, x + 8, y - 3), fill=(96, 72, 44, 255), width=3); dr.line((x - 8, y + 3, x + 8, y + 3), fill=(96, 72, 44, 255), width=3)
	elif kind == 'hamlet':
		dr.rectangle((x - 6, y - 2, x + 6, y + 7), fill=(176, 122, 86, 255)); dr.polygon([(x - 8, y - 2), (x, y - 10), (x + 8, y - 2)], fill=(96, 62, 42, 255))
	elif kind == 'ruin':
		dr.rectangle((x - 7, y - 2, x - 3, y + 7), fill=(110, 110, 112, 255)); dr.rectangle((x - 1, y - 8, x + 3, y + 7), fill=(110, 110, 112, 255)); dr.rectangle((x + 5, y + 1, x + 8, y + 7), fill=(110, 110, 112, 255))
	elif kind == 'temple':
		dr.polygon([(x - 10, y - 3), (x, y - 10), (x + 10, y - 3)], fill=(94, 70, 150, 255)); dr.rectangle((x - 9, y + 6, x + 9, y + 8), fill=(94, 70, 150, 255))
		for k in (-6, 0, 6):
			dr.rectangle((x + k - 1, y - 2, x + k + 1, y + 6), fill=(94, 70, 150, 255))
	elif kind == 'door':
		dr.pieslice((x - 8, y - 10, x + 8, y + 6), 180, 360, fill=(30, 26, 24, 255)); dr.rectangle((x - 8, y - 2, x + 8, y + 8), fill=(30, 26, 24, 255))
		dr.rectangle((x - 3, y + 1, x + 3, y + 8), fill=(214, 120, 40, 255))
	elif kind == 'tower':
		dr.rectangle((x - 4, y - 4, x + 4, y + 9), fill=(86, 104, 116, 255)); dr.polygon([(x - 6, y - 4), (x, y - 11), (x + 6, y - 4)], fill=(52, 66, 78, 255))
		dr.rectangle((x - 1, y - 1, x + 1, y + 3), fill=PAPER + (255,))
	elif kind == 'group':
		dr.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), outline=(232, 186, 40, 255), width=4)
		dr.line((x - 7, y - 7, x + 7, y + 7), fill=(176, 28, 40, 255), width=5); dr.line((x - 7, y + 7, x + 7, y - 7), fill=(176, 28, 40, 255), width=5)

def text(dr, xy, s, f, fill=INK, halo=PAPER, anchor='la', width=3):
	dr.text(xy, s, font=f, fill=tuple(fill), stroke_width=width, stroke_fill=tuple(halo), anchor=anchor)
