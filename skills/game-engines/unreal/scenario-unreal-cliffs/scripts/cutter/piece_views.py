"""ONE PIECE, OR SEVERAL SIDE BY SIDE, IN GREY, AS A BODY SEES THEM: from 3, 15, 60 and 200 m, eyes at 1.7 m, a man of 1.8 m at the foot, the sun low from the left. The form alone is judged; colour is the engine's.

	<blender> -b --factory-startup -P piece_views.py -- <piece .glb or .draft.npz> [<another> ...] --to <folder>/<tag> [--eyes 3,60] [--at 0.3] [--samples 32] [--sun right] [--stone 0.3] [--crystals 0.012] [--foot <a heap>] [--exposure -0.7] [--matter <a rock's file> --photographs <folder> --pictures <folder> [--snow 55]]

low.glb+high.glb: the second stands on the first, --storey metres up (30). --exposure, --look: a pale wall under this sun came out near white and its small breaks were lost: 0.7 stop darker, the contrast look of AgX.
--at: where along the row one stands for 3 and 15 m, 0 to 1. --stone: how pale the stone is (0.55: a plain face lit square on hides what is under 10 cm; 0.3 shows it). --crystals: grains so many metres across, as a bump: what the rock's picture will hold and no mesh can. --foot: a heap, stood at the wall's foot with its back in the face. --matter: the piece in its colours, told by the points' four masks and the file's words (unreal/rocks/<rock>.json: living, photographs), pictures: the folder living_rock_pictures.py wrote; a first look at colour with no engine, never its judge. --snow: snow lies up to that slope. STONE_GPU=1: on the graphics card. A picture of 1280 by 720 takes some seconds to a minute."""
import json
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places
from body_views import glb, matter, mesh, stood

EYE = 1.7
LOOKS = {3: (28, 1.9), 15: (24, 5.0), 60: (24, 0.42), 200: (50, 0.45)}		# (lens; how high it looks: metres near, a share of the height far)


def read(path):
	if path.endswith(".npz"):
		with np.load(path) as z:
			return z["at"].astype(float), z["tri"].astype(np.int64), None
	v, n, t = glb(path)
	turn = lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1]]
	return turn(v), t, turn(n)


def masks(path):
	"""The four masks a point carries: R fresh, G rust, B soil, A seep; None for a draft."""
	if not path.endswith(".glb"):
		return None
	with open(path, "rb") as f:
		b = f.read()
	n = struct.unpack("<I", b[12:16])[0]
	j, d = json.loads(b[20:20 + n]), memoryview(b)[28 + n:]
	a = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["COLOR_0"]]
	v = j["bufferViews"][a["bufferView"]]
	kind, most = {5121: ("u1", 255.0), 5123: ("<u2", 65535.0), 5126: ("<f4", 1.0)}[a["componentType"]]
	return np.frombuffer(d, kind, a["count"] * 4, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 4).astype(np.float32) / most


def told(path, photographs, pictures, snow):
	"""The matter of a rock from its file: washed and old by large places, the break where it is fresh, rust and film where the points say, the grain of its photograph over all, snow on what is level enough."""
	with open(path, encoding="utf-8") as f:
		said = json.load(f)
	k, look, m = said["surface"]["living"], said["look"], bpy.data.materials.new("told")
	m.use_nodes = True
	n, l = m.node_tree.nodes, m.node_tree.links
	s, where = n["Principled BSDF"], n.new("ShaderNodeTexCoord").outputs["Object"]
	def math_(kind, *values, clamp=False):
		q = n.new("ShaderNodeMath")
		q.operation, q.use_clamp = kind, clamp
		for i, v in enumerate(values):
			l.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v)
		return q.outputs[0]
	def mix(x, y, f, kind="MIX"):
		q = n.new("ShaderNodeMix")
		q.data_type, q.blend_type = "RGBA", kind
		for i, v in ((0, f), (6, x), (7, y)):
			l.new(v, q.inputs[i]) if hasattr(v, "links") else setattr(q.inputs[i], "default_value", v if i == 0 else (*v, 1))
		return q.outputs[2]
	def picture(file, across, colour):
		q, by = n.new("ShaderNodeTexImage"), n.new("ShaderNodeMapping")
		q.image, q.projection, q.projection_blend = bpy.data.images.load(os.path.abspath(file)), "BOX", 0.25
		q.image.colorspace_settings.name = "sRGB" if colour else "Non-Color"
		by.inputs["Scale"].default_value = (1 / across,) * 3
		l.new(where, by.inputs["Vector"])
		l.new(by.outputs[0], q.inputs["Vector"])
		q.image.update()
		px = np.empty(len(q.image.pixels), np.float32)
		q.image.pixels.foreach_get(px)
		px = px.reshape(-1, 4)[::37, :3]
		px = np.where(px < 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4) if colour else px
		return q.outputs[0], tuple(float(v) for v in px.mean(0))
	def noise(across, detail=5.0):
		q = n.new("ShaderNodeTexNoise")
		q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = 1 / across, detail
		l.new(where, q.inputs["Vector"])
		return q.outputs[0]
	def step(v, a, b):
		q = n.new("ShaderNodeMapRange")
		q.interpolation_type, q.inputs[1].default_value, q.inputs[2].default_value = "SMOOTHSTEP", a, b
		l.new(v, q.inputs[0])
		return q.outputs[0]
	paint = n.new("ShaderNodeVertexColor")
	paint.layer_name = "matter"
	each = n.new("ShaderNodeSeparateColor")
	l.new(paint.outputs[0], each.inputs[0])
	fresh, rust, _soil, seep = *each.outputs[:3], paint.outputs[1]
	over = lambda v, mean: mix(v, tuple(1 / max(q, 1e-3) for q in mean), 1.0, "MULTIPLY")		# (a picture over its own mean: what it says beside its colour)
	age = step(noise(look["blotch_m"]), 0.62 - 0.4 * k["age"], 0.95 - 0.4 * k["age"])
	base = mix(tuple(k["washed_colour"]), tuple(k["old_colour"]), age)
	base = mix(base, mix(base, over(*picture(os.path.join(pictures, "wall.png"), 12.0, True)), 1.0, "MULTIPLY"), k["chroma"])
	base = mix(base, tuple(k["fresh_colour"]), math_("MULTIPLY", step(fresh, 0.15, 0.75), 0.9))
	base = mix(base, mix(base, (2.2, 1.05, 0.42), 1.0, "MULTIPLY"), math_("MULTIPLY", rust, k["iron"], clamp=True))
	crust = math_("MULTIPLY", step(noise(0.35, 8.0), 0.60, 0.66), math_("MULTIPLY", step(noise(4.0), 0.45, 0.6), math_("SUBTRACT", 1.0, fresh)))
	base = mix(base, tuple(look["pale_lichen_colour"]), math_("MULTIPLY", crust, min(1.0, 5 * look["pale_lichen_amount"])))
	grain, mean = picture(os.path.join(photographs, said["photographs"]["skin"], "basecolor.png"), said["surface"]["tile_m"], True)
	base = mix(base, mix(base, over(grain, mean), 1.0, "MULTIPLY"), min(1.0, 0.9 * k["skin_contrast"]))
	base = mix(base, tuple(k["film_colour"]), math_("MULTIPLY", step(seep, 0.15, 0.8), 0.9 * k["film"], clamp=True))
	wet = math_("SUBTRACT", 0.88, math_("MULTIPLY", step(seep, 0.2, 0.8), 0.88 - look["wet_roughness"]))
	broken = picture(os.path.join(pictures, "fracture.png"), k["fracture_m"], False)[0]
	light = n.new("ShaderNodeSeparateColor")
	l.new(broken, light.inputs[0])
	bump, fine = n.new("ShaderNodeBump"), n.new("ShaderNodeBump")
	bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.8, 0.02
	fine.inputs["Strength"].default_value, fine.inputs["Distance"].default_value = 0.6, 0.004
	l.new(light.outputs[1], bump.inputs["Height"])
	l.new(grain, fine.inputs["Height"])
	l.new(bump.outputs[0], fine.inputs["Normal"])
	l.new(fine.outputs[0], s.inputs["Normal"])
	if snow:
		up = n.new("ShaderNodeSeparateXYZ")
		l.new(n.new("ShaderNodeNewGeometry").outputs["Normal"], up.inputs[0])
		c = math.cos(math.radians(snow))
		lies = step(math_("ADD", up.outputs[2], math_("MULTIPLY", math_("SUBTRACT", noise(0.5, 6.0), 0.5), 0.3)), c, c + 0.12)
		base, wet = mix(base, (0.8, 0.83, 0.87), lies), math_("MAXIMUM", wet, math_("MULTIPLY", lies, 0.9))
	l.new(base, s.inputs["Base Color"])
	l.new(wet, s.inputs["Roughness"])
	return m


def main():
	args = sys.argv[sys.argv.index("--") + 1:]
	def opt(word, plain):
		if word not in args:
			return plain
		i = args.index(word)
		got = args[i + 1]
		del args[i:i + 2]
		return got
	foot, pale, grain = opt("--foot", ""), float(opt("--stone", "0.55")), float(opt("--crystals", "0"))
	matter_, photographs, pictures, snow = opt("--matter", ""), opt("--photographs", ""), opt("--pictures", ""), float(opt("--snow", "0"))
	storey, stops, look_ = float(opt("--storey", "30")), float(opt("--exposure", "-0.7")), opt("--look", "AgX - Medium High Contrast")
	to, eyes, share, samples, sun_from = opt("--to", "eye"), [int(e) for e in opt("--eyes", "3,15,60,200").split(",")], float(opt("--at", "0.35")), int(opt("--samples", "32")), opt("--sun", "left")
	bpy.ops.wm.read_factory_settings(use_empty=True)
	sc, x, high = bpy.context.scene, 0.0, 0.0
	grey = matter("stone", (pale, pale * 0.54 / 0.55, pale * 0.52 / 0.55))
	if grain:
		t = grey.node_tree
		cells, bump, where = t.nodes.new("ShaderNodeTexVoronoi"), t.nodes.new("ShaderNodeBump"), t.nodes.new("ShaderNodeTexCoord")
		cells.inputs["Scale"].default_value, bump.inputs["Distance"].default_value, bump.inputs["Strength"].default_value = 1 / grain, 1.2 * grain, 1.0
		t.links.new(where.outputs["Object"], cells.inputs["Vector"])
		t.links.new(cells.outputs["Color"], bump.inputs["Height"])
		t.links.new(bump.outputs["Normal"], next(q for q in t.nodes if "BSDF" in q.bl_idname.upper()).inputs["Normal"])
	if matter_:
		grey = told(matter_, photographs, pictures, snow)
	for path in args:
		left, wide = x, 0.0
		for up, one in enumerate(path.split("+")):		# (a storey on a storey: the one that has no foot goes over the one that has)
			at, tri, n = read(one)
			at = at + (left + 0.5 * wide if up else left - at[:, 0].min(), 0, up * storey)
			at[:, 0] -= 0.5 * (at[:, 0].min() + at[:, 0].max()) - left - 0.5 * wide if up else 0.0
			wide = wide or np.ptp(at[:, 0])
			skin = mesh(os.path.basename(one), at, tri, grey, n)
			own = masks(one) if matter_ else None
			if own is not None:
				skin.color_attributes.new("matter", "FLOAT_COLOR", "POINT").data.foreach_set("color", own.ravel())
			stood(os.path.basename(one), skin)
			x, high = left + wide - 0.8, max(high, at[:, 2].max())		# (as they are laid: each a little into the next)
	stood("ground", mesh("ground", np.array([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], float), np.array([(0, 1, 2, 3)]), matter("ground", (0.72, 0.75, 0.79) if snow else (0.30, 0.32, 0.27))))
	bpy.context.view_layer.update()
	graph = bpy.context.evaluated_depsgraph_get()
	def front(px, z):
		hit = sc.ray_cast(graph, Vector((px, -400, z)), Vector((0, 1, 0)))
		return hit[1].y if hit[0] else 0.0
	if foot:
		at, tri, n = read(foot)
		stood("foot", mesh("foot", at + (0.56 * x, min(front(q * x, 1.0) for q in (0.4, 0.5, 0.6, 0.7)) + 1.6 - at[:, 1].max(), 0), tri, grey, n))
		bpy.context.view_layer.update()
		graph = bpy.context.evaluated_depsgraph_get()
	bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(x * share + 1.2, front(x * share + 1.2, 1.0) - 0.8, 0.9))
	bpy.context.object.scale = (0.52, 0.4, 1.8)
	bpy.context.object.data.materials.append(matter("man", (0.5, 0.02, 0.02)))
	world = bpy.data.worlds.new("sky")
	sc.world, world.use_nodes = world, True
	sky = world.node_tree.nodes["Background"].inputs
	sky[0].default_value, sky[1].default_value = (0.62, 0.72, 0.86, 1), 0.75
	sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
	sun.data.energy, sun.data.angle, sun.data.color = 3.4, 0.02, (1, 0.95, 0.87)
	sun.rotation_euler = Vector((0.78 if sun_from == "left" else -0.78, 0.5, -0.55)).to_track_quat("-Z", "Y").to_euler()
	sc.collection.objects.link(sun)
	sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CYCLES", samples, True, 4
	if places.said("GPU"):
		have = bpy.context.preferences.addons["cycles"].preferences
		have.compute_device_type = "METAL" if sys.platform == "darwin" else "OPTIX"
		have.get_devices()
		for d in have.devices:
			d.use = d.type != "CPU"
		sc.cycles.device = "GPU"
	sc.render.resolution_x, sc.render.resolution_y, sc.view_settings.view_transform = 1280, 720, "AgX"
	sc.view_settings.look, sc.view_settings.exposure = look_, stops
	os.makedirs(os.path.dirname(os.path.abspath(to)), exist_ok=True)
	for far in eyes:
		lens, look = LOOKS[min(LOOKS, key=lambda d: abs(math.log(d / far)))]
		px = x * share if far < 40 else x / 2
		aim = Vector((px, front(px, 1.7), look if far < 40 else look * high))
		cam = bpy.data.objects.new(str(far), bpy.data.cameras.new(str(far)))
		sc.collection.objects.link(cam)
		cam.data.lens, cam.data.clip_start, cam.data.clip_end = lens, 0.05, 9000
		cam.location = (px - 0.25 * far, aim.y - far, EYE)
		cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
		sc.camera, sc.render.filepath = cam, "%s_%d.png" % (os.path.abspath(to), far)
		bpy.ops.render.render(write_still=True)
		print("EYE", far, "m:", sc.render.filepath, flush=True)


if __name__ == "__main__":
	main()
