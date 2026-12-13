"""Evaluate a mountain profile along its spine."""
import numpy as np

REACH = .64


def warp(x, y, spine):
	e, n = spine["half"]
	u, v = x / e, y / n
	s, t = (u, v) if e >= n else (v, u)
	r = np.hypot(s, t)
	def ease(z):
		a = np.clip(z, 0., 1.)
		return a * a * (3. - 2. * a)
	weight = ease((r - .12) / .18) * ease((REACH - r) / .33)
	if "keep_south_m" in spine:
		weight *= ease((y - spine["keep_south_m"]) / (.40 * n))


	d = spine["dip"]
	slip = (.22 * s + .32 * s * s) * d
	ds = -weight * s * (.21 + .12 * s)
	dt = weight * (.16 * t + .12 * d * t * t + slip)
	du, dv = (ds, dt) if e >= n else (dt, ds)
	return x + du * e, y + dv * n
