"""A folder of GLBs into static meshes that a wall is laid with: Nanite, the colours of their points and their UVs kept, a collision a body and a camera meet, their material set.

	-ExecutePythonScript="import_rock.py <folder or file.glb> ... [--only a,b] [--to /Game/Rocks/Pieces] [--material /Game/Rocks/slate/MI_slate] [--fallback 2] [--check] [--overwrite]"

TAKES		GLBs in metres, y up, the face to +z, one colour a point (four masks, data), plain (no Draco, no meshopt). --only: these names alone.
WRITES		<to>/<name>, one mesh a file. It looks along +X; its pivot is under the middle of its box, wherever it was modelled: wall_line.py reads a piece the same way, and the two are held to each other (the
			size that came in is compared with the file's, and a piece that differs stops the run). A file whose content is another is imported again, the others are kept.
			Again is over the mesh that stands, never after its deletion: the walls that wear it keep it, and a file that does not come in leaves the saved one. With no --material it keeps the one it wore.
			A mesh of that name that this script did not make (it notes its own in the project's Saved folder) is refused; --overwrite takes it, with the build settings it had.
COSTS		8 to 15 s and 3 to 5 GB of memory a piece of 750,000 triangles.

--fallback	the share, percent, of the triangles kept for what does not read Nanite: collision, ray tracing, distance fields. 2 was played on; more where a ray must be true to the centimetre.
--check		rays at the points of the file: how many meet the collision within 30 cm, and how far from the rock an eye sees."""
import hashlib
import json
import os
import random
import shutil
import struct
import sys

import unreal

LIB = unreal.EditorAssetLibrary


def _known():
	return unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()).replace("\\", "/") + "MaterialKeys/imported.json"


def _stands(path, key):
	"""Whether the asset at path was imported with this key."""
	file = _known()
	if not os.path.exists(file) or not LIB.does_asset_exist(path):
		return False
	with open(file, encoding="utf-8") as f:
		return json.load(f).get(path) == key


def _ours(path):
	"""Whether this script made the asset at path, whatever its content was."""
	file = _known()
	if not os.path.exists(file):
		return False
	with open(file, encoding="utf-8") as f:
		return path in json.load(f)


def _note(path, key):
	file, said = _known(), {}
	if os.path.exists(file):
		with open(file, encoding="utf-8") as f:
			said = json.load(f)
	said[path] = key
	os.makedirs(os.path.dirname(file), exist_ok=True)
	with open(file, "w", encoding="utf-8", newline="\n") as f:
		json.dump(said, f, indent=1, sort_keys=True)


def content(file):
	h = hashlib.sha1()
	with open(file, "rb") as f:
		for part in iter(lambda: f.read(1 << 20), b""):
			h.update(part)
	return h.hexdigest()[:20]


def _import(file, folder, pipeline):
	params = unreal.ImportAssetParameters()
	params.is_automated = True
	params.replace_existing = True
	params.override_pipelines = [unreal.SoftObjectPath(pipeline.get_path_name())]
	manager = unreal.InterchangeManager.get_interchange_manager_scripted()
	if manager.import_asset(folder, unreal.InterchangeManager.create_source_data(file), params) is None:
		raise RuntimeError("the importer refused %s" % file)


def texture(file, folder, name, kind, overwrite=False):
	"""An image as the texture folder/name, a Ref that carries its content. kind: "colour" (sRGB), "normal" (green down) or "masks" (data)."""
	from material_graph import Ref
	path, key = "%s/%s" % (folder, name), content(file)
	if _stands(path, key + kind):
		return Ref(path, key)
	if LIB.does_asset_exist(path) and not overwrite and not _ours(path):
		raise RuntimeError("%s stands and this script did not make it: another folder" % path)
	pipeline = unreal.InterchangeGenericAssetsPipeline()
	pipeline.set_editor_property("use_source_name_for_asset", False)
	pipeline.set_editor_property("asset_name", name)
	pictures = pipeline.get_editor_property("material_pipeline").get_editor_property("texture_pipeline")
	pictures.set_editor_property("import_textures", True)
	pictures.set_editor_property("detect_normal_map_texture", False)
	# (the importer names a texture after its file, whatever name is asked: a copy bears the name)
	scratch = os.path.dirname(_known()) + "/import"
	os.makedirs(scratch, exist_ok=True)
	named = "%s/%s%s" % (scratch, name, os.path.splitext(file)[1])
	shutil.copyfile(file, named)
	try:
		_import(named, folder, pipeline)
	finally:
		shutil.rmtree(scratch, ignore_errors=True)
	made = LIB.load_asset(path)
	if not isinstance(made, unreal.Texture2D):
		raise RuntimeError("%s did not come in as %s" % (file, path))
	made.set_editor_property("srgb", kind == "colour")
	made.set_editor_property("compression_settings", {"colour": unreal.TextureCompressionSettings.TC_BC7, "normal": unreal.TextureCompressionSettings.TC_NORMALMAP, "masks": unreal.TextureCompressionSettings.TC_MASKS}[kind])
	if not LIB.save_loaded_asset(made):		# (its key is written once it is on the disk, never before)
		raise RuntimeError("%s is not saved: is its file read-only, or open elsewhere?" % path)
	_note(path, key + kind)
	return Ref(path, key, made)


class Glb:
	"""What is asked of a GLB without numpy (the engine's Python has none): its box, some of its points."""

	def __init__(self, file):
		with open(file, "rb") as f:
			head = f.read(20)
			self.said = json.loads(f.read(struct.unpack("<I", head[12:16])[0]))
		if self.said.get("extensionsRequired"):
			raise RuntimeError("%s is packed (%s): write it plain" % (file, self.said["extensionsRequired"]))
		self.file, self.start = file, 28 + struct.unpack("<I", head[12:16])[0]
		self.parts = [p for m in self.said["meshes"] for p in m["primitives"]]
		boxes = [self.said["accessors"][p["attributes"]["POSITION"]] for p in self.parts]
		self.low = [min(b["min"][k] for b in boxes) for k in range(3)]
		self.high = [max(b["max"][k] for b in boxes) for k in range(3)]
		self.colours = all("COLOR_0" in p["attributes"] for p in self.parts)

	def some(self, many):
		"""Points and the way each looks, in the file's frame."""
		rng, out = random.Random(1), []
		part = self.parts[0]["attributes"]
		with open(self.file, "rb") as f:
			for _ in range(many):
				i, pair = rng.randrange(self.said["accessors"][part["POSITION"]]["count"]), []
				for word in ("POSITION", "NORMAL"):
					a = self.said["accessors"][part[word]]
					v = self.said["bufferViews"][a["bufferView"]]
					f.seek(self.start + v.get("byteOffset", 0) + a.get("byteOffset", 0) + i * v.get("byteStride", 12))
					pair.append(struct.unpack("<3f", f.read(12)))
				out.append(pair)
		return out


def mesh(file, folder, name, material=None, fallback=2.0, piece=True, overwrite=False):
	"""A GLB as the static mesh folder/name. piece: turned to look along +X, its pivot under the middle of its box; otherwise (a ground) it stays where its file has it."""
	path = "%s/%s" % (folder, name)
	key = "%s %s %g %s" % (content(file), material, fallback, piece)
	if _stands(path, key):
		return LIB.load_asset(path)
	glb = Glb(file)
	wear = LIB.load_asset(material) if material else None
	if material and not isinstance(wear, unreal.MaterialInterface):
		raise RuntimeError("%s is no material: %s was left as it was" % (material, path))
	if LIB.does_asset_exist(path):
		if not overwrite and not _ours(path):
			raise RuntimeError("%s stands and this script did not make it: another --to, or --overwrite" % path)
		if not isinstance(LIB.load_asset(path), unreal.StaticMesh):
			raise RuntimeError("%s is no static mesh: another --to" % path)
	pipeline = unreal.InterchangeGenericAssetsPipeline()
	pipeline.set_editor_property("use_source_name_for_asset", False)
	pipeline.set_editor_property("asset_name", name)
	if piece:
		# (a glTF scene comes in as 100 * (x, z, y): its face looks along +Y, and a quarter turn brings it to +X)
		pipeline.set_editor_property("import_offset_rotation", unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
		pipeline.set_editor_property("import_offset_translation", unreal.Vector(-50.0 * (glb.low[2] + glb.high[2]), 50.0 * (glb.low[0] + glb.high[0]), -100.0 * glb.low[1]))
	common = pipeline.get_editor_property("common_meshes_properties")
	common.set_editor_property("force_all_mesh_as_type", unreal.InterchangeForceMeshType.IFMT_STATIC_MESH)
	common.set_editor_property("bake_meshes", True)
	common.set_editor_property("recompute_normals", False)		# (recomputed, the split at the breaks is lost)
	common.set_editor_property("recompute_tangents", True)
	common.set_editor_property("use_mikk_t_space", True)
	common.set_editor_property("vertex_color_import_option", unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE)
	meshes = pipeline.get_editor_property("mesh_pipeline")
	meshes.set_editor_property("import_static_meshes", True)
	meshes.set_editor_property("combine_static_meshes_behavior", unreal.InterchangeCombineStaticMeshesBehavior.ALL)
	meshes.set_editor_property("build_nanite", True)
	meshes.set_editor_property("collision", False)
	meshes.set_editor_property("generate_lightmap_u_vs", False)
	pipeline.get_editor_property("material_pipeline").set_editor_property("import_materials", False)
	_import(file, folder, pipeline)
	made = LIB.load_asset(path)
	if not isinstance(made, unreal.StaticMesh):
		raise RuntimeError("%s did not come in as the mesh %s" % (file, path))
	box = made.get_bounding_box()
	came = (box.max.x - box.min.x, box.max.y - box.min.y, box.max.z - box.min.z)
	asked = [100 * (glb.high[k] - glb.low[k]) for k in ((2, 0, 1) if piece else (0, 2, 1))]
	if max(abs(a - b) for a, b in zip(came, asked)) > 2.0 or (piece and max(abs(box.min.x + box.max.x), abs(box.min.y + box.max.y), abs(box.min.z)) > 2.0):
		raise RuntimeError("%s came in as %s cm from %s, its file says %s: the importer turned or moved it" % (name, came, box.min, asked))
	editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
	nanite = editor.get_nanite_settings(made)
	nanite.enabled = True
	nanite.keep_percent_triangles = 1.0
	nanite.fallback_target = unreal.NaniteFallbackTarget.PERCENT_TRIANGLES
	nanite.fallback_percent_triangles = fallback / 100.0
	nanite.fallback_relative_error = 1.0
	editor.set_nanite_settings(made, nanite, apply_changes=True)
	if wear:
		made.set_material(0, wear)
	made.get_editor_property("body_setup").set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
	if not LIB.save_loaded_asset(made):
		raise RuntimeError("%s is not saved: is its file read-only, or open elsewhere?" % path)
	_note(path, key)
	unreal.log("ROCK %s: %.1f x %.1f x %.1f m, %d triangles, fallback %g %%%s" % (path, came[0] / 100, came[1] / 100, came[2] / 100, glb.said["accessors"][glb.parts[0]["indices"]]["count"] // 3, fallback,
		"" if glb.colours or not piece else ": ITS POINTS HAVE NO COLOUR, the material reads fresh breaks everywhere"))
	return made


def check(file, made, many=400):
	"""Rays at points of the file, along the way each looks: what a body meets against what an eye sees."""
	glb = Glb(file)
	actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
	base = unreal.Vector(0.0, 0.0, 500000.0)
	actor = actors.spawn_actor_from_object(made, base)
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	mid = [(glb.low[k] + glb.high[k]) / 2 for k in range(3)]
	far = []
	for p, n in glb.some(many):
		at = unreal.Vector(100 * (p[2] - mid[2]), -100 * (p[0] - mid[0]), 100 * (p[1] - glb.low[1])) + base
		way = unreal.Vector(n[2], -n[0], n[1])
		hit = unreal.SystemLibrary.line_trace_single(world, at + way * 30.0, at - way * 30.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
		if hit is not None:
			far.append(abs((hit.to_tuple()[4] - at).dot(way)))
	actors.destroy_actor(actor)
	far.sort()
	unreal.log("ROCK %s: %d of %d rays meet it within 30 cm; %.1f cm from the rock for the middle one, %.1f for the tenth worst" % (made.get_name(), len(far), many, far[len(far) // 2] if far else -1, far[int(len(far) * 0.9)] if far else -1))


def main():
	args = sys.argv[1:]
	said = {word: args.pop(args.index(word) + 1) for word in ("--only", "--to", "--material", "--fallback") if word in args}
	files = []
	for one in (a for a in args if not a.startswith("--")):
		files += sorted(os.path.join(one, f) for f in os.listdir(one) if f.endswith(".glb")) if os.path.isdir(one) else [one]
	if "--only" in said:
		files = [f for f in files if os.path.splitext(os.path.basename(f))[0] in said["--only"].split(",")]
	if not files:
		raise SystemExit(__doc__)
	for file in files:
		made = mesh(file, said.get("--to", "/Game/Rocks/Pieces"), os.path.splitext(os.path.basename(file))[0], said.get("--material"), float(said.get("--fallback", 2.0)), overwrite="--overwrite" in args)
		if "--check" in args:
			check(file, made)


if __name__ == "__main__":
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	main()
