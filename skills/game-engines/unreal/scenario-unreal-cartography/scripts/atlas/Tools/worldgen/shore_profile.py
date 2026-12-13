"""Sample the coast profile from signed shore distances."""
import base64
import zlib

import numpy as np
from scipy import ndimage as ndi


def raster(profile):
	raw = zlib.decompress(base64.b64decode(profile['weights']))
	return np.frombuffer(raw, np.uint8).reshape(profile['rows'], profile['cols'])


def weight(profile, east, north):
	x, y = np.broadcast_arrays(east, north)
	s = profile['spacing_m']
	rc = [(profile['north_m'] - y) / s, (x - profile['east_m']) / s]
	if x.ndim == 0:
		rc = [[a.item()] for a in rc]
	k = ndi.map_coordinates(raster(profile), rc, order=1, mode='nearest', output=np.float64) / 255.0
	return float(k[0]) if x.ndim == 0 else k


def fold(top, profile, k):
	d = profile['knee_depth_m']
	x = np.maximum(top - (profile['top_m'] - d), 0.0)
	return top - k * x * x / (d + x)
