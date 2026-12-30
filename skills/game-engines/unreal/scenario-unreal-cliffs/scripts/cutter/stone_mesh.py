"""A MESH AS NUMBERS, AND BACK: what every step of the engine does with points and triangles. In Blender."""
import bpy
import numpy as np

from stone_relief import F, normals  # noqa: F401 (the engine and the makers ask it of this module)


def mesh_of(name, at, tri):
	m = bpy.data.meshes.new(name)
	m.vertices.add(len(at))
	m.vertices.foreach_set("co", at.astype(F).ravel())
	m.loops.add(3 * len(tri))
	m.loops.foreach_set("vertex_index", tri.astype(np.int32).ravel())
	m.polygons.add(len(tri))
	m.polygons.foreach_set("loop_start", np.arange(0, 3 * len(tri), 3, dtype=np.int32))
	m.update(calc_edges=True)
	return m


def arrays(m):
	m.calc_loop_triangles()
	at, tri = np.empty(3 * len(m.vertices), F), np.empty(3 * len(m.loop_triangles), np.int32)
	m.vertices.foreach_get("co", at)
	m.loop_triangles.foreach_get("vertices", tri)
	return at.reshape(-1, 3), tri.reshape(-1, 3).astype(np.int64)


def compact(at, tri, *more):
	used, back = np.unique(tri, return_inverse=True)
	return (at[used], back.reshape(-1, 3)) + tuple(one[used] for one in more)


def closed(s):
	"""Every open rim closed by a fan on its middle. How many rims."""
	t = s["tri"]
	e = np.concatenate((t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]))
	of = np.tile(np.arange(len(t)), 3)
	key = np.sort(e, 1) @ np.array((len(s["at"]), 1))
	_, first, count = np.unique(key, return_index=True, return_counts=True)
	rim = first[count == 1]
	after, which = {}, {}
	for a, b, k in zip(e[rim, 0].tolist(), e[rim, 1].tolist(), of[rim].tolist()):
		after.setdefault(b, []).append(a)		# (the fan runs against the face it closes)
		which[b] = k
	loops = 0
	at, tri, like = [], [], []
	n = len(s["at"])
	while after:
		start = one = next(iter(after))
		loop = []
		while one in after:
			loop.append(one)
			go = after[one].pop()
			if not after[one]:
				del after[one]
			one = go
			if one == start:
				break
		loops += 1
		if len(loop) < 3:
			continue
		at.append(s["at"][loop].mean(0))
		for a, b in zip(loop, loop[1:] + loop[:1]):
			tri.append((a, b, n))
			like.append(which[start])
		n += 1
	if tri:
		like = np.array(like)
		s["at"] = np.concatenate((s["at"], np.array(at, F)))
		s["tri"] = np.concatenate((t, np.array(tri)))
		s["uv"] = np.concatenate((s["uv"], np.repeat(s["uv"][like][:, :1], 3, 1)))		# (no grain of its own: the neighbours' is taken)
		for k in ("matter", "part", "shell"):
			s[k] = np.concatenate((s[k], s[k][like]))
	return {"open_edges": int(len(rim)), "rims_closed": loops, "edges_of_three": int((count > 2).sum())}


def shells_of(n, a, b):
	"""The number of the connected piece each point belongs to."""
	label = np.arange(n)
	while len(a):
		la, lb = label[a], label[b]
		low = np.minimum(la, lb)
		np.minimum.at(label, la, low)
		np.minimum.at(label, lb, low)
		while True:
			up = label[label]
			if (up == label).all():
				break
			label = up
		on = label[a] != label[b]
		a, b = a[on], b[on]
	return label
