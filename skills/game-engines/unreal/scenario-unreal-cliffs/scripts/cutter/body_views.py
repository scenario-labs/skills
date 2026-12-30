"""A BODY AMONG THE STOREYS IT JOINS, IN GREY: what arch_body.py read and hew.py cut (its drafts or its fine parts), the laid storeys that stay, the ground gone down under it, the sea. Nothing is lit nor coloured: the form alone is judged.

	<blender> -b --factory-startup -t 6 --python-exit-code 7 -P body_views.py -- <family> <folder>/<tag> [--draft] [--eyes a,b] [--samples 32] [--no-storeys] [--relief]

One piece alone: piece_views.py. The config is the one the parts are cut with (masses/<family>.json): its `body` says the storeys, the ground and the mass, and its `eyes` are {name: {at: [east, north, metres over the ground or the sea], to: [east, north, height], lens, south: true when the sun must come from the south; level: true when the third number of `at` is a height}}.
--draft: <out>/<part>.draft.npz of `hew.py --draft`, flat; else <out>/<part>.glb with its own normals; a part that has neither is the mass's own skin.
A man of 1.8 m stands at every `men` [east, north] of the config."""
import json, math, os, struct, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places


def glb(path):
	with open(path, "rb") as f:
		b = f.read()
	n = struct.unpack("<I", b[12:16])[0]
	j, d = json.loads(b[20:20 + n]), memoryview(b)[28 + n:]
	p = j["meshes"][0]["primitives"][0]
	def arr(i, w, t):
		a = j["accessors"][i]
		v = j["bufferViews"][a["bufferView"]]
		return np.frombuffer(d, t, a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
	return arr(p["attributes"]["POSITION"], 3, "<f4").astype(float), arr(p["attributes"]["NORMAL"], 3, "<f4").astype(float), arr(p["indices"], 1, "<u4").reshape(-1, 3).astype(np.int64)


def matter(name, colour, rough=0.9):
	m = bpy.data.materials.new(name)
	m.use_nodes = True
	b = m.node_tree.nodes["Principled BSDF"]
	b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*colour, 1), rough
	if "Specular IOR Level" in b.inputs:
		b.inputs["Specular IOR Level"].default_value = 0.1
	return m


def mesh(name, v, t, m, n=None, smooth=False):
	me = bpy.data.meshes.new(name)
	me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
	me.loops.add(t.size); me.loops.foreach_set("vertex_index", t.ravel().astype(np.int32))
	me.polygons.add(len(t)); me.polygons.foreach_set("loop_start", np.arange(0, t.size, t.shape[1]).astype(np.int32))
	me.update()
	me.polygons.foreach_set("use_smooth", np.full(len(t), n is not None or smooth))
	if n is not None:
		me.normals_split_custom_set_from_vertices(n.tolist())
	me.materials.append(m)
	return me


def stood(name, me, matrix=None):
	o = bpy.data.objects.new(name, me)
	bpy.context.scene.collection.objects.link(o)
	if matrix is not None:
		o.matrix_world = Matrix(matrix.tolist())
	return o


def turned(p, at):
	"""How a laid piece stands: the engine's yaw and pitch, its own scale; its middle at `at` (metres of the world)."""
	y, q = math.radians(p["yaw"]), math.radians(p.get("pitch", 0))
	out, right, up = np.array((math.cos(y), math.sin(y), 0)), np.array((math.sin(y), -math.cos(y), 0)), np.array((0, 0, 1.0))
	o, u, s = out * math.cos(q) + up * math.sin(q), up * math.cos(q) - out * math.sin(q), p["scale"]
	t = np.eye(4)
	t[:3, :3] = np.stack([right * s[1], u * s[2], o * s[0]])[:, [1, 0, 2]].T
	t[:3, 3] = at
	return t


def main():
	args = sys.argv[sys.argv.index("--") + 1:]
	name, tag = args[:2]
	opt = lambda w, d: args[args.index(w) + 1] if w in args else d
	with open(os.path.join(places.said("MASSES"), name + ".json"), encoding="utf-8") as f:
		conf = json.load(f)
	a, path = conf["body"], lambda w: places.under("DATA", w)
	bpy.ops.wm.read_factory_settings(use_empty=True)
	sc = bpy.context.scene
	with open(path(a["mass"]), encoding="utf-8") as f:
		said = json.load(f)
	mass = np.load(path(a["mass"])[:-5] + ".npz")
	o = np.round(said["frame"]["o"][:2])
	stone, man = matter("stone", (0.55, 0.54, 0.52)), matter("man", (0.5, 0.02, 0.02))
	h = np.load(path(a["ground"]))["height_cm"] / 100.0
	c = np.array(a["corner"])
	h = h.copy()
	i0, j0 = int(mass["e"][0] - c[0]), int(mass["n"][0] - c[1])
	h[j0:j0 + len(mass["n"]), i0:i0 + len(mass["e"])] = mass["down"].T
	lo, hi = np.maximum(o - c - 260, 0).astype(int), np.minimum(o - c + 260, np.array(h.shape)[::-1] - 1).astype(int)
	g = h[lo[1]:hi[1], lo[0]:hi[0]]
	X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + c[0], np.arange(lo[1], hi[1]) + c[1])
	k = np.arange(g.size).reshape(g.shape)
	stood("ground", mesh("ground", np.c_[X.ravel(), Y.ravel(), g.ravel()], np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4), matter("ground", (0.30, 0.32, 0.27)), smooth=True))
	stood("sea", mesh("sea", np.array([(-9000, -6000, 0), (9000, -6000, 0), (9000, 14000, 0), (-9000, 14000, 0)]), np.array([(0, 1, 2, 3)]), matter("sea", (0.10, 0.15, 0.19), 0.35)))
	made = {}
	with open(os.path.join(places.said("MASSES"), a["beside"] + ".json"), encoding="utf-8") as f:
		low = {p["name"] for p in json.load(f)["pieces"] if p.get("heap")}		# (a heap is laid by its foot, a storey by its middle)
	def piece(k):
		if k not in made:
			v, n, t = glb(os.path.join(path(a.get("skins", a["pieces"])), k + ".glb"))
			made[k] = mesh(k, v - (v.min(0) + v.max(0)) / 2 * (1, 0 if k in low else 1, 1), t, stone, n)
		return made[k]
	gone = set(said["give_way"])
	if "--no-storeys" not in args:
		with open(path(a["storeys"]), encoding="utf-8") as f:
			laid = json.load(f)
		for p in laid:
			n, e, u = (v / 100 for v in p["location"])
			at = np.array((e + a["laid"][0], n + a["laid"][1], u))
			if p["id"] not in gone and np.abs(at[:2] - o).max() < 240:
				stood(p["id"], piece(p["piece"]), turned(p, at))
	folder, whole = places.under("OUT", conf["out"]), True
	for p in conf["parts"]:
		stem = os.path.join(folder, p["name"])
		if "--draft" in args and os.path.exists(stem + ".draft.npz"):
			with np.load(stem + ".draft.npz") as z:
				stood("part " + p["name"], mesh(p["name"], z["at"], z["tri"], stone))
		elif "--draft" not in args and os.path.exists(stem + ".glb"):
			with open(stem + ".json", encoding="utf-8") as f:
				at = json.load(f)["stands_at"]
			v, n, t = glb(stem + ".glb")
			sw = lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1]]
			stood("part " + p["name"], mesh(p["name"], sw(v) + at, t, stone, sw(n)))
		else:
			whole = False
			print("NOT CUT:", p["name"])
	if not whole:
		stood("mass", mesh("mass", mass["at"], mass["tri"], stone))
	if len(mass["heap_at"]) and not all(os.path.exists(os.path.join(folder, p["name"] + (".draft.npz" if "--draft" in args else ".glb"))) for p in conf["parts"] if p.get("heap")):
		stood("heap", mesh("heap", mass["heap_at"], mass["heap_tri"], stone))
	bpy.context.view_layer.update()
	dg = bpy.context.evaluated_depsgraph_get()
	def floor(x, y):
		return max(sc.ray_cast(dg, Vector((x, y, 300)), Vector((0, 0, -1)))[1].z, 0.0)
	def under(x, y):		# (the ground, whatever stands over it)
		return max(float(h[int(y - c[1]), int(x - c[0])]), 0.0)
	if "--relief" in args:		# (across each seam, square to the storey kept there: how far the skin is, metre by metre)
		with open(path(a["storeys"]), encoding="utf-8") as f:
			laid = {p["id"]: p for p in json.load(f)}
		for s in said["seams"]:
			y = math.radians(laid[s["last_kept"]]["yaw"])
			look, along = np.array((math.sin(y), math.cos(y))), np.array((math.cos(y), -math.sin(y)))
			X, Z = np.arange(-28, 28, 0.25), np.arange(3, 66, 0.25)
			D, A = np.full((len(Z), len(X)), np.nan), np.zeros((len(Z), len(X)), int)
			for i, z in enumerate(Z):
				for j, x in enumerate(X):
					p0 = np.array(s["at"]) + along * x + look * 34
					ok, p, _, _, ob, _ = sc.ray_cast(dg, Vector((*p0, z)), Vector((*-look, 0)), distance=70)
					if ok:
						D[i, j], A[i, j] = 34 - math.hypot(p.x - p0[0], p.y - p0[1]), 1 if ob.name.startswith(("part", "mass")) else 0 if ob.name in ("ground", "sea") else 2
			np.savez("%s_relief_%s.npz" % (tag, s["side"].split()[0]), D=D, A=A)
	eyes = {k: v for k, v in conf["eyes"].items() if not opt("--eyes", "") or k in opt("--eyes", "").split(",")}
	spots = {k: (v["at"][0], v["at"][1], v["at"][2] + (0 if v.get("level") else floor(*v["at"][:2]) if v.get("on") else under(*v["at"][:2]))) for k, v in eyes.items()}
	for x, y in conf.get("men", ()):
		z = floor(x, y)
		bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(x, y, z + 0.9))
		bpy.context.object.scale = (0.52, 0.4, 1.8)
		bpy.context.object.data.materials.append(man)
	w = bpy.data.worlds.new("w")
	sc.world, w.use_nodes = w, True
	w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (0.62, 0.72, 0.86, 1), 0.75
	sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
	sun.data.energy, sun.data.angle, sun.data.color = 3.4, 0.02, (1, 0.95, 0.87)
	sc.collection.objects.link(sun)
	sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CYCLES", int(opt("--samples", "32")), True, 4
	if places.said("GPU"):
		q = bpy.context.preferences.addons["cycles"].preferences
		q.compute_device_type = "OPTIX"
		q.get_devices()
		for d in q.devices:
			d.use = d.type != "CPU"
		sc.cycles.device = "GPU"
	sc.render.resolution_x, sc.render.resolution_y, sc.view_settings.view_transform = 1280, 720, "AgX"
	for k, v in eyes.items():
		sun.rotation_euler = Vector((0.62, 0.52, -0.6) if v.get("south") else (0.72, -0.50, -0.62)).to_track_quat("-Z", "Y").to_euler()
		cam = bpy.data.objects.new(k, bpy.data.cameras.new(k))
		sc.collection.objects.link(cam)
		cam.data.clip_end, cam.location = 20000, spots[k]
		if v.get("plan"):
			cam.data.type, cam.data.ortho_scale = "ORTHO", v["plan"]
		else:
			cam.data.lens = v["lens"]
			cam.rotation_euler = (Vector(v["to"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
		sc.camera, sc.render.filepath = cam, "%s_%s.png" % (tag, k)
		bpy.ops.render.render(write_still=True)
		print("EYE", k, [round(x, 1) for x in spots[k]])


if __name__ == "__main__":
	main()
