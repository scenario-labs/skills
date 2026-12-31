"""Building materials by script: a thin layer over Unreal's MaterialEditingLibrary so a material reads as the
arithmetic it is. A value is (expression, output name); every helper returns one. Nothing here knows a biome: the kit
steps describe their materials with these helpers, from the kit's and the biome's data.

A MATERIAL IS MADE AGAIN WHEN WHAT IT IS MADE FROM HAS MOVED, AND ONLY THEN. A Graph is first a description: its
nodes, their values, their links and what is set on the material are written down as the builder asks for them, and
nothing of the engine is touched. The description is the material's key, in three parts (MaterialKeys/<the asset's
path>.json, in the project's Saved folder):
	graph   the hash of the description: every node with its values, every link, every property set, the textures it
	        samples by their paths
	reads   the content of each texture it reads, for those whose content is known (a Ref with its content, or a path
	        told to wears()): the hash of the file the texture was imported from, never its date
	code    the code that turns a description into the asset (Graph._make, _make_instance), by its syntax tree: a
	        comment or the layout makes nothing again
The key stands and the asset stands: nothing is made, no shader compiles, no file is written, and the asset is not
even loaded when the caller asks for it lazily (lazy=True gives a Ref, a path that loads when something is made with
it). Anything else: the material is made as it always was (every node deleted and made again, compiled, saved) and
the key is written. An instance has the same key over its parent's path, its values and its textures.
So a number of a biome's ground makes that biome's M_Ground and no other, a texture prepared again makes the
materials that read it, and a builder's code may be edited freely: what counts is the graph it gives.
Until 2026-12-09 a Graph deleted and rebuilt its material at every call: the step kit recompiled ten masters and
saved 137 materials at each run whatever had changed, and every map that wore them paid their shaders again.

THE ENGINE IS NOT TOLD OF EACH VALUE OF A MATERIAL. A value set on a node or on a material with the engine told of
it (set_editor_property's default) compiles the material and makes the render state of every component of every open
world again, whether it wears the material or not. A step plays in one frame, and what that frees is given back at the
next: with a map of 4 km2 open, 0.06 GB and 0.18 s a value, 650 values a material, 66 GB of commit before the second
material was made, no memory left and the graphics card lost (DXGI_ERROR_DEVICE_HUNG, seven times on 21 and 22 December 2026).
_make sets the values quietly (_set_quietly): the engine is told four or five times a material.

LOG says what a run made and kept (the steps read it for their report): one entry a material, with why it was made."""
import ast
import hashlib
import inspect
import json
import os
import textwrap
import time

import unreal

MEL = unreal.MaterialEditingLibrary
KEYS = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()).replace("\\", "/") + "MaterialKeys/"
# what was made and kept since a step last emptied it: {"path", "made": why it was made or None, "seconds"}
LOG = []
# the content of an asset a material reads, for an asset given as an object: {asset path: content key}
CONTENT = {}
_CODE = {}
# a code that was proven to make the very asset another made, under the key of that other: nothing is made again for it
# (the quiet making of 22 December: ten materials made both ways, their text export and their shader counts equal)
# (then: the making reads what the compiler answers, and makes what it made)
SAME_CODE = {"8b7cc02ecdd2ca3e606b": "310ebbd59e214ff638da", "0646c58069f370338172": "e2c3ee4500c38fc3d081"}
# the nodes that hear nothing of a value set on them but "compile the material" (no PostEditChangeProperty of their own or
# of a parent in MaterialExpressions.cpp, 5.9), and those whose own hearing is said in _set_quietly
QUIET = frozenset("""Abs Add AppendVector CameraVectorWS ComponentMask Constant Constant2Vector Constant3Vector DepthFade Divide
DotProduct LinearInterpolate MakeMaterialAttributes Max Multiply Normalize ObjectPositionWS OneMinus PerInstanceCustomData
PerInstanceRandom PixelDepth PixelNormalWS Power Saturate Sine SquareRoot Subtract TextureCoordinate Time Transform
VertexNormalWS WorldPosition ScalarParameter VectorParameter Custom TextureSample TextureSampleParameter2D""".split())


class Ref:
	"""An asset by its path, loaded only when something is made with it. content: the key of what it was made from
	(a texture: the hash of its image), which the materials that read it carry in their own key."""

	def __init__(self, path, content=None, asset=None):
		self.path = path.split(".")[0]
		self.content = content
		self.asset = asset

	def load(self):
		if self.asset is None:
			self.asset = unreal.EditorAssetLibrary.load_asset(self.path)
			if self.asset is None:
				raise RuntimeError("the asset %s does not load" % self.path)
		return self.asset

	def get_name(self):
		return self.path.rsplit("/", 1)[1]

	def get_path_name(self):
		return "%s.%s" % (self.path, self.get_name())


def ref(thing):
	"""The Ref of an asset given as a Ref or as the asset itself."""
	if isinstance(thing, Ref):
		return thing
	path = thing.get_path_name().split(".")[0]
	return Ref(path, CONTENT.get(path), thing)


def loaded(thing):
	"""The asset itself, of a Ref or of an asset."""
	return thing.load() if isinstance(thing, Ref) else thing


def wears(path, content):
	"""Says the content of an asset materials read (a texture a step imports and hands on as an object)."""
	CONTENT[path.split(".")[0]] = content


class _Pins:
	"""The named inputs of a custom node: made in the engine with the node."""

	def __init__(self, names):
		self.names = list(names)

	def make(self):
		pins = []
		for name in self.names:
			pin = unreal.CustomInput()
			pin.set_editor_property("input_name", name)
			pins.append(pin)
		return pins


class _Outs(_Pins):
	"""The outputs a custom node has beside its own: names is a list of (name, type)."""

	def make(self):
		outs = []
		for name, kind in self.names:
			out = unreal.CustomOutput()
			out.set_editor_property("output_name", name)
			out.set_editor_property("output_type", kind)
			outs.append(out)
		return outs


def _canon(value, reads):
	"""A value as it is written in a key: the same text for the same value, whatever the run. An asset is its path,
	and its content goes to reads."""
	if value is None or isinstance(value, (bool, int, float, str)):
		return value
	if isinstance(value, Ref) or isinstance(value, unreal.Object):
		asset = ref(value)
		reads[asset.path] = asset.content
		return {"asset": asset.path}
	if isinstance(value, _Outs):
		return {"outs": [[name, _canon(kind, reads)] for name, kind in value.names]}
	if isinstance(value, _Pins):
		return {"pins": value.names}
	if isinstance(value, unreal.LinearColor):
		return {"colour": [value.r, value.g, value.b, value.a]}
	if isinstance(value, unreal.EnumBase):
		return {"enum": "%s.%s" % (type(value).__name__, getattr(value, "name", None) or str(value))}
	if isinstance(value, unreal.StructBase):
		return {"struct": type(value).__name__, "is": value.export_text()}
	if isinstance(value, (list, tuple)):
		return [_canon(one, reads) for one in value]
	if isinstance(value, dict):
		return {str(key): _canon(one, reads) for key, one in sorted(value.items())}
	raise TypeError("a material's key cannot hold a %s (%r): say in material_graph._canon how it is written" % (type(value).__name__, value))


def _real(value):
	"""A value as the engine takes it."""
	if isinstance(value, Ref):
		return value.load()
	if isinstance(value, _Pins):
		return value.make()
	return value


def _hash(described):
	return hashlib.sha1(json.dumps(described, sort_keys=True).encode("utf-8")).hexdigest()[:20]


def _code_key(*functions):
	"""The key of some functions' code: their syntax trees, docstrings out. A comment or the layout changes nothing."""
	if functions in _CODE:
		return _CODE[functions]
	parts = []
	for function in functions:
		tree = ast.parse(textwrap.dedent(inspect.getsource(function)))
		for node in ast.walk(tree):
			body = getattr(node, "body", None)
			if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
				node.body = body[1:] or [ast.Pass()]
		parts.append(ast.dump(tree))
	_CODE[functions] = hashlib.sha1("".join(parts).encode("utf-8")).hexdigest()[:20]
	return _CODE[functions]


def key_file(path):
	return KEYS + path[len("/Game/"):] + ".json" if path.startswith("/Game/") else KEYS + path.strip("/") + ".json"


def _due(path, record):
	"""Why the asset at path is to be made for this key, or None when it stands as its key says."""
	if not unreal.EditorAssetLibrary.does_asset_exist(path):
		return "it does not stand"
	file = key_file(path)
	if not os.path.exists(file):
		return "it has no key"
	with open(file, encoding="utf-8") as f:
		was = json.load(f)
	if was == record:
		LOG.append({"path": path, "made": None, "seconds": 0.0})
		return None
	why = []
	if was.get("graph") != record["graph"]:
		why.append("its graph is another")
	other = sorted(asset.rsplit("/", 1)[1] for asset, content in record["reads"].items() if asset in was.get("reads", {}) and was["reads"][asset] != content)
	if other:
		why.append("it reads a texture whose content is another (%s)" % ", ".join(other))
	if was.get("code") != record["code"]:
		why.append("the code that makes a material is another")
	return "; ".join(why) or "its key is another"


def _set_quietly(node, cls, props):
	"""Sets a node's values. The engine is told of a value only when the node does something of its own with it: a texture
	with no sampler type given after it finds its own, a custom node's outputs and a parameter's channel names are laid
	out. A class that is not in QUIET hears of every value, as set_editor_property does it."""
	quiet = cls.__name__.replace("MaterialExpression", "", 1) in QUIET
	names = list(props)
	for at, key in enumerate(names):
		heard = not quiet or key in ("additional_outputs", "channel_names", "primitive_data_index") or (key == "texture" and "sampler_type" not in names[at + 1:])
		if heard:
			node.set_editor_property(key, _real(props[key]))
		else:
			node.set_editor_property(key, _real(props[key]), notify_mode=unreal.PropertyAccessChangeNotifyMode.NEVER)


def _write(path, record):
	"""The key of an asset just made: written only when it was saved, asked of the asset itself (what does not compile stopped before: Graph._make). This text is in no key."""
	if not unreal.EditorAssetLibrary.save_loaded_asset(Ref(path).load()):		# (what is saved already is not written twice)
		raise RuntimeError("%s is not saved: it has no key and is made again" % path)
	file = key_file(path)
	os.makedirs(os.path.dirname(file), exist_ok=True)
	with open(file, "w", encoding="utf-8", newline="\n") as f:
		json.dump(record, f, indent=1, sort_keys=True)


def _made(path, record, why, make, lazy):
	"""Makes the asset when it is due (why), writes its key and says so in LOG; gives it back, or its Ref when the
	caller asked for it lazily."""
	if why is None:
		return Ref(path) if lazy else Ref(path).load()
	began = time.time()
	# the key it had goes first: a run stopped inside the making would leave an asset that key does not describe
	if os.path.exists(key_file(path)):
		os.remove(key_file(path))
	asset = make()
	_write(path, record)
	LOG.append({"path": path, "made": why, "seconds": round(time.time() - began, 2)})
	return Ref(path, asset=asset) if lazy else asset


def _fill_array(path, sources):
	"""UE 5.8 creates arrays without mips and with streaming disabled. Keep the source family's settings."""
	items = [loaded(source) for source in sources]
	props = ("compression_settings", "srgb", "lod_group", "mip_gen_settings", "never_stream")

	def settings(item):
		return (item.blueprint_get_size_x(), item.blueprint_get_size_y(), *(item.get_editor_property(p) for p in props))

	first = settings(items[0])
	if min(first[:2]) <= 0 or first[-1] or first[-2] == unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS:
		raise RuntimeError("%s requires streamed source textures with mipmaps" % path)
	if any(settings(item) != first or item.get_editor_property("virtual_texture_streaming") for item in items):
		raise RuntimeError("%s cannot combine textures of different sizes or settings, or virtual textures" % path)
	if unreal.EditorAssetLibrary.does_asset_exist(path):
		array = unreal.EditorAssetLibrary.load_asset(path)
	else:
		folder, name = path.rsplit("/", 1)
		array = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Texture2DArray, unreal.Texture2DArrayFactory())
	if not isinstance(array, unreal.Texture2DArray):
		raise RuntimeError("could not create or load %s as a texture array" % path)
	# All slices at once. With two or more, PostEditChangeProperty does not copy the source settings.
	# Notify even on reimport at the same paths so the array reads the new pixels.
	for key, value in zip(props, first[2:]):
		array.set_editor_property(key, value, notify_mode=unreal.PropertyAccessChangeNotifyMode.NEVER)
	array.set_editor_property("source_textures", items, notify_mode=unreal.PropertyAccessChangeNotifyMode.ALWAYS)
	if list(array.get_editor_property("source_textures")) != items or any(
			array.get_editor_property(key) != value for key, value in zip(props, first[2:])):
		raise RuntimeError("source slices or sampling settings changed in %s" % path)
	if not unreal.EditorAssetLibrary.save_loaded_asset(array, only_if_is_dirty=False):
		raise RuntimeError("could not save %s" % path)
	return array


def texture_array(folder, family, sources):
	"""Share an ordered family between any number of materials, independent of which map ran first."""
	if len(sources) < 2:
		raise ValueError("use the original texture for a single slice")
	paths = [s.path for s in sources]
	path = "%s/T_%s_%s" % (folder, family, _hash(paths))
	record = {"graph": _hash(paths), "reads": {s.path: s.content for s in sources}, "code": _code_key(_fill_array)}
	result = _made(path, record, _due(path, record), lambda: _fill_array(path, sources), True)
	result.content = _hash(record)
	return result


class _Node:
	"""A node of a graph being described."""

	def __init__(self, index, cls, props):
		self.index = index
		self.cls = cls
		self.props = props
		self.real = None

	def get_name(self):
		return "%s %d" % (self.cls.__name__, self.index)


class _Settings:
	"""What a builder sets on the material itself (g.material.set_editor_property): written down with the graph, in
	its order."""

	def __init__(self, graph):
		self._graph = graph

	def set_editor_property(self, name, value):
		self._graph.ops.append(("set", name, value, False))

	def set_optional(self, name, value):
		"""A property this engine may not have: set when it is there."""
		self._graph.ops.append(("set", name, value, True))


class Graph:
	"""The node graph of one material: described first, made in the engine only when its key says so (the header)."""

	def __init__(self, path):
		self.path = path
		self.ops = []
		self.count = 0
		self.material = _Settings(self)

	# nodes -----------------------------------------------------------------------------------------------------------
	def node(self, cls, **props):
		n = _Node(self.count, cls, props)
		self.count += 1
		self.ops.append(("node", n))
		return n

	def link(self, value, node, pin):
		expression, output = value
		self.ops.append(("link", expression, output, node, pin))

	def _binary(self, cls, a, b, pin_a="A", pin_b="B"):
		n = self.node(cls)
		self.link(self.value(a), n, pin_a)
		self.link(self.value(b), n, pin_b)
		return (n, "")

	def value(self, v):
		"""A number or a 3-tuple becomes a constant node; a value stays as it is."""
		if isinstance(v, (int, float)):
			return (self.node(unreal.MaterialExpressionConstant, r=float(v)), "")
		if isinstance(v, (list, tuple)) and len(v) == 3 and all(isinstance(c, (int, float)) for c in v):
			return (self.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(v[0], v[1], v[2], 1.0)), "")
		return v

	def add(self, a, b):
		return self._binary(unreal.MaterialExpressionAdd, a, b)

	def sub(self, a, b):
		return self._binary(unreal.MaterialExpressionSubtract, a, b)

	def mul(self, a, b):
		return self._binary(unreal.MaterialExpressionMultiply, a, b)

	def div(self, a, b):
		return self._binary(unreal.MaterialExpressionDivide, a, b)

	def power(self, a, b):
		return self._binary(unreal.MaterialExpressionPower, a, b, "Base", "Exp")

	def dot(self, a, b):
		return self._binary(unreal.MaterialExpressionDotProduct, a, b)

	def lerp(self, a, b, alpha):
		n = self.node(unreal.MaterialExpressionLinearInterpolate)
		self.link(self.value(a), n, "A")
		self.link(self.value(b), n, "B")
		self.link(self.value(alpha), n, "Alpha")
		return (n, "")

	def unary(self, cls, a, pin=""):
		n = self.node(cls)
		self.link(self.value(a), n, pin)
		return (n, "")

	def saturate(self, a):
		return self.unary(unreal.MaterialExpressionSaturate, a)

	def normalize(self, a):
		return self.unary(unreal.MaterialExpressionNormalize, a, "VectorInput")

	def one_minus(self, a):
		return self.unary(unreal.MaterialExpressionOneMinus, a)

	def abs(self, a):
		return self.unary(unreal.MaterialExpressionAbs, a)

	def mask(self, a, channels):
		n = self.node(unreal.MaterialExpressionComponentMask, r="r" in channels, g="g" in channels, b="b" in channels, a="a" in channels)
		self.link(self.value(a), n, "")
		return (n, "")

	def append(self, a, b):
		return self._binary(unreal.MaterialExpressionAppendVector, a, b)

	def total(self, values):
		out = values[0]
		for v in values[1:]:
			out = self.add(out, v)
		return out

	def world_position(self):
		return (self.node(unreal.MaterialExpressionWorldPosition), "")

	def vertex_normal(self):
		return (self.node(unreal.MaterialExpressionVertexNormalWS), "")

	def texture_coordinate(self, channel=0):
		return (self.node(unreal.MaterialExpressionTextureCoordinate, coordinate_index=channel), "")

	def scalar(self, name, default, group="Kit"):
		return (self.node(unreal.MaterialExpressionScalarParameter, parameter_name=name, default_value=float(default), group=group), "")

	def colour(self, name, default, group="Kit"):
		return (self.node(unreal.MaterialExpressionVectorParameter, parameter_name=name,
			default_value=unreal.LinearColor(default[0], default[1], default[2], 1.0), group=group), "")

	def landscape_weight(self, layer):
		return (self.node(unreal.MaterialExpressionLandscapeLayerSample, parameter_name=layer, preview_weight=0.0), "")

	def sample(self, texture, uv, normal=False, linear=False):
		"""A texture sampled at uv through the shared wrap sampler (a material may sample far more than 16 textures).
		linear: a packed masks texture (the importer's "masks" kind)."""
		kind = unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else (unreal.MaterialSamplerType.SAMPLERTYPE_MASKS if linear else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
		n = self.node(unreal.MaterialExpressionTextureSample, texture=texture, sampler_type=kind,
			sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
		self.link(self.value(uv), n, "UVs")
		return n

	def bind_slices(self, bindings):
		"""Retain each sample and its UVs. Append the constant array slice before connecting its coordinates.
		A texture handed to a custom node that reads it by a macro (#define READ_<pin>(U)) becomes the array, and the
		macro reads its slice."""
		ops, self.ops = self.ops, []
		slices = {}
		handed = {}
		for op in ops:
			if op[0] == "node" and op[1].cls is unreal.MaterialExpressionTextureObject and op[1].props["texture"] in bindings:
				op[1].props["texture"], handed[op[1]] = bindings[op[1].props["texture"]]
			if op[0] == "link" and op[1] in handed:
				one, many = "Texture2DSampleGrad(%s, View.MaterialTextureBilinearWrapedSampler, U," % op[4], "Texture2DArraySampleGrad(%s, View.MaterialTextureBilinearWrapedSampler, float3(U, %d.0)," % (op[4], handed[op[1]])
				if op[3].props.get("code", "").count(one) != 1:
					raise ValueError("an array is handed to a node that has no macro to read its slice")
				op[3].props["code"] = op[3].props["code"].replace(one, many)
			if op[0] == "node" and op[1].cls is unreal.MaterialExpressionTextureSample:
				node = op[1]
				if node.props["texture"] in bindings:
					node.props["texture"], slices[node] = bindings[node.props["texture"]]
			if op[0] == "link" and op[4] == "UVs" and op[3] in slices:
				self.link(self.append((op[1], op[2]), slices.pop(op[3])), op[3], op[4])
			else:
				self.ops.append(op)
		if slices:
			raise ValueError("an array sample has no coordinates")

	def sample_param(self, name, default, uv, normal=False, linear=False, group="Surface"):
		"""A texture parameter (an instance may give another texture) sampled at uv through the shared wrap sampler."""
		kind = unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else (unreal.MaterialSamplerType.SAMPLERTYPE_MASKS if linear else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
		n = self.node(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name=name, texture=default, sampler_type=kind,
			sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS, group=group)
		self.link(self.value(uv), n, "UVs")
		return n

	def texture_object(self, texture, kind):
		"""A texture handed to a custom node, which reads it itself. kind: its sampler type."""
		return (self.node(unreal.MaterialExpressionTextureObject, texture=texture, sampler_type=kind), "")

	def custom(self, code, inputs, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description="Custom", outputs=()):
		"""An HLSL expression over named inputs: inputs is a list of (name, value). outputs: (name, type) of what it
		gives beside what it returns, each a value (the node, the name); the returned one is then named "return"."""
		more = {"additional_outputs": _Outs(outputs)} if outputs else {}
		n = self.node(unreal.MaterialExpressionCustom, code=code, output_type=output_type, description=description, inputs=_Pins(name for name, _ in inputs), **more)
		for name, v in inputs:
			self.link(self.value(v), n, name)
		return (n, "")

	# outputs ---------------------------------------------------------------------------------------------------------
	def finish(self, attributes, tessellation_cm=0.0, fade_pixels=None, tangent_space_normal=True, two_sided=False, shading_model=None, usage=(), meshes=True, lazy=False):
		"""Wires the material's attributes (a dict: BaseColor, Normal, Roughness, Specular, AmbientOcclusion,
		Displacement...) through a MakeMaterialAttributes node (the displacement pin is reachable only that way from
		Python), sets tessellation, then makes the material when its key says so: compiled and saved. usage: the mesh
		kinds it is drawn on beyond Nanite static instances (the "used_with_..." flags). meshes=False: a material never
		drawn on a static mesh (a particle's), which is not compiled for Nanite and instances. lazy: gives a Ref.
		fade_pixels: (start, end), the pixels the deepest displacement still covers where it begins to flatten, and where the surface
		is drawn as its own triangles: with none, a relief far under a pixel is cut as fine as at one's feet, in every shadow page too."""
		m = self.material
		m.set_editor_property("use_material_attributes", True)
		m.set_editor_property("tangent_space_normal", tangent_space_normal)
		m.set_editor_property("two_sided", two_sided)
		if shading_model is not None:
			m.set_editor_property("shading_model", shading_model)
		m.set_editor_property("enable_tessellation", tessellation_cm > 0.0)
		if tessellation_cm > 0.0:
			self.ops.append(("tessellation", float(tessellation_cm), *(float(v) for v in fade_pixels or ())))
		make = self.node(unreal.MaterialExpressionMakeMaterialAttributes)
		for pin, v in attributes.items():
			self.link(self.value(v), make, pin)
		self.ops.append(("output", make, "", unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES))
		for flag in ("used_with_nanite", "used_with_instanced_static_meshes", "used_with_static_lighting") if meshes else ():
			m.set_optional(flag, flag != "used_with_static_lighting")
		for flag in usage:
			m.set_editor_property(flag, True)
		return self._close(lazy)

	def finish_through(self, value, material_property, lazy=False):
		"""Ends a material that is not written through its attributes (a volume, a post process): value goes to one
		property of the material, then the material is made when its key says so."""
		expression, output = value
		self.ops.append(("output", expression, output, material_property))
		return self._close(lazy)

	def record(self):
		"""The material's key, from its description (the header)."""
		reads = {}
		described = []
		for op in self.ops:
			if op[0] == "node":
				described.append(["node", op[1].cls.__name__, _canon(op[1].props, reads)])
			elif op[0] == "link":
				described.append(["link", op[1].index, op[2], op[3].index, op[4]])
			elif op[0] == "set":
				described.append(["set", op[1], _canon(op[2], reads), op[3]])
			elif op[0] == "output":
				described.append(["output", op[1].index, op[2], _canon(op[3], reads)])
			else:
				described.append(list(op))
		code = _code_key(Graph._make, _set_quietly)
		return {"graph": _hash(described), "reads": reads, "code": SAME_CODE.get(code, code)}

	def _close(self, lazy):
		record = self.record()
		return _made(self.path, record, _due(self.path, record), self._make, lazy)

	def _make(self):
		"""The description played in the engine: the material emptied or created, every node, link and property in the
		order the builder gave them, then laid out, compiled and saved."""
		folder, name = self.path.rsplit("/", 1)
		if unreal.EditorAssetLibrary.does_asset_exist(self.path):
			material = unreal.EditorAssetLibrary.load_asset(self.path)
			MEL.delete_all_material_expressions(material)
		else:
			material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
		never = unreal.PropertyAccessChangeNotifyMode.NEVER
		# of the material's own values the engine is told of the last one, where it stands among the links, and of the
		# optional ones after it: what it derives from them (Substrate's version) is then as it always was
		last = max((at for at, op in enumerate(self.ops) if op[0] == "set" and not op[3]), default=None)
		x, y = -3000, 0
		for at, op in enumerate(self.ops):
			if op[0] == "node":
				n = op[1]
				n.real = MEL.create_material_expression(material, n.cls, x, y)
				y += 120
				if y > 4000:
					y = 0
					x += 260
				_set_quietly(n.real, n.cls, n.props)
			elif op[0] == "link":
				if not MEL.connect_material_expressions(op[1].real, op[2], op[3].real, op[4]):
					raise RuntimeError("%s: cannot connect %s.%s to %s.%s" % (self.path, op[1].get_name(), op[2], op[3].get_name(), op[4]))
			elif op[0] == "set":
				if op[3]:
					try:
						material.set_editor_property(op[1], _real(op[2]))
					except Exception:  # noqa: S110 (a property this version of the engine does not have: the material is made without it)
						pass
				elif at == last:
					material.set_editor_property(op[1], _real(op[2]), notify_mode=unreal.PropertyAccessChangeNotifyMode.ALWAYS)
				else:
					material.set_editor_property(op[1], _real(op[2]), notify_mode=never)
			elif op[0] == "tessellation":
				scaling = material.get_editor_property("displacement_scaling")
				scaling.set_editor_property("magnitude", op[1])
				scaling.set_editor_property("center", 0.5)
				material.set_editor_property("displacement_scaling", scaling, notify_mode=never)
				if len(op) > 2:
					away = material.get_editor_property("displacement_fade_range")
					away.set_editor_property("start_size_pixels", op[2])
					away.set_editor_property("end_size_pixels", op[3])
					material.set_editor_property("displacement_fade_range", away, notify_mode=never)
					material.set_editor_property("enable_displacement_fade", True, notify_mode=never)
			elif op[0] == "output":
				if not MEL.connect_material_property(op[1].real, op[2], op[3]):
					raise RuntimeError("%s: cannot connect %s to the material's %s" % (self.path, op[1].get_name(), op[3]))
		MEL.layout_material_expressions(material)
		faults = MEL.recompile_material(material)		# (it waits for the shaders: a fault of the graph and one of a shader's text are both told)
		if faults:
			raise RuntimeError("%s does not compile: %s" % (self.path, "; ".join(str(one) for one in faults[:3])))
		unreal.EditorAssetLibrary.save_loaded_asset(material)
		return material


def _make_instance(path, parent, scalars, colours, textures):
	folder, name = path.rsplit("/", 1)
	if unreal.EditorAssetLibrary.does_asset_exist(path):
		mi = unreal.EditorAssetLibrary.load_asset(path)
	else:
		mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	MEL.set_material_instance_parent(mi, loaded(parent))
	for key, value in scalars.items():
		MEL.set_material_instance_scalar_parameter_value(mi, key, float(value))
	for key, value in colours.items():
		MEL.set_material_instance_vector_parameter_value(mi, key, unreal.LinearColor(value[0], value[1], value[2], 1.0))
	for key, value in textures.items():
		MEL.set_material_instance_texture_parameter_value(mi, key, loaded(value))
	MEL.update_material_instance(mi)
	unreal.EditorAssetLibrary.save_loaded_asset(mi)
	return mi


def _make_switched(path, parent, scalars, colours, textures, switches):
	"""An instance that also turns static switches of its parent: apart from _make_instance, whose text is in the key of
	every instance that turns none."""
	made = _make_instance(path, parent, scalars, colours, textures)
	for name, value in switches.items():
		unreal.MaterialEditingLibrary.set_material_instance_static_switch_parameter_value(made, name, bool(value))
		if unreal.MaterialEditingLibrary.get_material_instance_static_switch_parameter_value(made, name) != bool(value):
			raise RuntimeError("%s did not take the switch %s" % (path, name))
	unreal.MaterialEditingLibrary.update_material_instance(made)
	unreal.EditorAssetLibrary.save_loaded_asset(made)
	return made


def instance(path, parent, scalars=None, colours=None, textures=None, lazy=False, switches=None):
	"""A material instance of parent at path, with the given parameter values: made when its key says so (the header;
	its key holds its parent's path, its values, its textures and their content). parent and the textures are assets
	or Refs. switches: the static switches of the parent it turns. lazy: gives a Ref."""
	scalars, colours, textures = scalars or {}, colours or {}, textures or {}
	reads = {}
	described = {"parent": ref(parent).path, "scalars": {key: float(value) for key, value in scalars.items()},
		"colours": {key: [float(value[0]), float(value[1]), float(value[2])] for key, value in colours.items()},
		"textures": {key: _canon(value, reads) for key, value in textures.items()}}
	if switches:
		described["switches"] = {key: bool(value) for key, value in switches.items()}
		record = {"graph": _hash(described), "reads": reads, "code": _code_key(_make_instance, _make_switched)}
		return _made(path, record, _due(path, record), lambda: _make_switched(path, parent, scalars, colours, textures, switches), lazy)
	record = {"graph": _hash(described), "reads": reads, "code": _code_key(_make_instance)}
	return _made(path, record, _due(path, record), lambda: _make_instance(path, parent, scalars, colours, textures), lazy)


def take_log():
	"""What was made and kept since the log was last taken, and empties it."""
	out = list(LOG)
	del LOG[:]
	return out
