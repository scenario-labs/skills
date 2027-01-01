# glb_bake.py: a new light mesh with its own UVs, and the look of the old one baked into its textures. Blender 5.x, headless.
#   blender -b -P glb_bake.py -- IN.glb OUT.glb [--tris 12000] [--tex 2048] [--voxel 0.003] [--cage 0.01] [--ao 32]
# --voxel: rebuilds the skin first, cell size as a share of the diagonal. Only on a closed model (glb_check: open edges under 1%):
#          it fuses loose shells and removes what is inside. An open sheet, a cape, a wing, a leaf falls apart.
# --cage:  how far the rays start outside, as a share of the diagonal. Raise it when dark patches show, lower it when a part paints its neighbor.
# The result is one mesh, one material, no clips, no moving parts: bake each part alone when code turns it.
# Exit code: 0 written, 3 wrong use or failure. The output is always a new file.
import math
import os
import sys
import time
import traceback

import bpy
import numpy as np

START = time.time()


def log(*items):
    print("BAKE", round(time.time() - START, 1), *items, flush=True)


def arguments():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    values = {"tris": 12000, "tex": 2048, "voxel": 0.0, "cage": 0.01, "ao": 32}
    files = []
    i = 0
    while i < len(args):
        if args[i].startswith("--"):
            name = args[i][2:]
            if name not in values or i + 1 >= len(args):
                raise SystemExit(f"unknown or empty option --{name}")
            values[name] = float(args[i + 1])
            i += 2
        else:
            files.append(os.path.abspath(args[i]))
            i += 1
    if len(files) != 2 or not os.path.exists(files[0]):
        raise SystemExit("blender -b -P glb_bake.py -- IN.glb OUT.glb [--tris] [--tex] [--voxel] [--cage] [--ao]")
    if os.path.exists(files[1]):
        raise SystemExit(f"{files[1]} exists already: choose a new name")
    return files[0], files[1], values


def select(objects, active):
    for o in bpy.context.scene.objects:
        o.select_set(o in objects)
    bpy.context.view_layer.objects.active = active


def edit(*steps):
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    for step in steps:
        step()
    bpy.ops.object.mode_set(mode="OBJECT")


def triangle_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    high = [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.polygons)]
    select(high, high[0])
    bpy.ops.object.make_single_user(object=True, obdata=True)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    corners = np.concatenate([np.array([tuple(c) for c in o.bound_box]) for o in high])
    return high, float(np.linalg.norm(corners.max(0) - corners.min(0)))


def make_low(high, size, tris, voxel):
    select(high, high[0])
    bpy.ops.object.duplicate()
    bpy.ops.object.join()
    low = bpy.context.active_object
    low.name = "baked"
    low.data.materials.clear()
    before = triangle_count(low)
    edit(lambda: bpy.ops.mesh.remove_doubles(threshold=size * 1e-5), bpy.ops.mesh.customdata_custom_splitnormals_clear)
    if voxel:
        low.data.remesh_voxel_size = size * voxel
        low.data.remesh_voxel_adaptivity = 0
        bpy.ops.object.voxel_remesh()
        log("voxel skin", len(low.data.polygons))
    for uv in list(low.data.uv_layers):
        low.data.uv_layers.remove(uv)
    decimate = low.modifiers.new("reduce", "DECIMATE")
    decimate.ratio = min(1, tris / triangle_count(low))
    decimate.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="reduce")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(45))
    edit(lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, correct_aspect=True, scale_to_bounds=False))
    low.data.uv_layers[0].name = "UVMap"
    log("triangles", before, "to", triangle_count(low))
    return low


class Baker:
    def __init__(self, high, low, size, tex, cage):
        self.high, self.low, self.tex, self.images = high, low, tex, {}
        self.reach = size * cage
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.world = bpy.data.worlds.new("world")
        self.material = bpy.data.materials.new("baked")
        self.material.use_nodes = True
        low.data.materials.append(self.material)
        self.node = self.material.node_tree.nodes.new("ShaderNodeTexImage")
        plain = bpy.data.materials.new("plain")  # a mesh without a material would bake black
        plain.use_nodes = True
        for o in high:
            if not any(s.material for s in o.material_slots):
                o.data.materials.clear()
                o.data.materials.append(plain)
        self.sources = {s.material for o in high for s in o.material_slots if s.material and s.material.node_tree}

    def bake(self, name, kind, samples=1, color=False):
        image = bpy.data.images.new(name, self.tex, self.tex, alpha=False)
        image.colorspace_settings.name = "sRGB" if color else "Non-Color"
        self.node.image = image
        self.material.node_tree.nodes.active = self.node
        bpy.context.scene.cycles.samples = samples
        select([*self.high, self.low], self.low)
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=self.reach, max_ray_distance=self.reach * 2.5, margin=max(4, self.tex // 128), margin_type="EXTEND", use_clear=True)
        self.images[name] = image
        log("baked", name)

    def bake_input(self, name, socket, color=False):
        """Color, roughness and metalness: the input goes through an Emission node, so no light and no metal can darken it."""
        undo = []
        for source in self.sources:
            tree = source.node_tree
            shader = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            output = next((n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
            if not shader or not output:
                continue
            emission, value = tree.nodes.new("ShaderNodeEmission"), shader.inputs[socket]
            before = output.inputs["Surface"].links[0].from_socket if output.inputs["Surface"].links else None
            if value.links:
                tree.links.new(value.links[0].from_socket, emission.inputs["Color"])
            else:
                v = value.default_value
                emission.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
            tree.links.new(emission.outputs[0], output.inputs["Surface"])
            undo.append((tree, emission, output, before))
        self.bake(name, "EMIT", 1, color)
        for tree, emission, output, before in undo:
            if before:
                tree.links.new(before, output.inputs["Surface"])
            tree.nodes.remove(emission)

    def pixels(self, name):
        out = np.empty(self.tex * self.tex * 4, dtype=np.float32)
        self.images[name].pixels.foreach_get(out)
        return out.reshape(-1, 4)

    def finish(self):
        """Occlusion, roughness and metalness in one picture, then a material the glTF exporter reads."""
        orm = self.pixels("ao")
        orm[:, 1] = self.pixels("rough")[:, 0]
        orm[:, 2] = self.pixels("metal")[:, 0]
        orm[:, 3] = 1
        packed = bpy.data.images.new("orm", self.tex, self.tex, alpha=False)
        packed.colorspace_settings.name = "Non-Color"
        packed.pixels.foreach_set(orm.ravel())
        packed.update()
        self.images["orm"] = packed
        tree = self.material.node_tree
        tree.nodes.remove(self.node)
        shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
        maps = {}
        for name in ("color", "normal", "orm"):
            self.images[name].pack()
            maps[name] = tree.nodes.new("ShaderNodeTexImage")
            maps[name].image = self.images[name]
        bend, split = tree.nodes.new("ShaderNodeNormalMap"), tree.nodes.new("ShaderNodeSeparateColor")
        tree.links.new(maps["color"].outputs[0], shader.inputs["Base Color"])
        tree.links.new(maps["normal"].outputs[0], bend.inputs["Color"])
        tree.links.new(bend.outputs[0], shader.inputs["Normal"])
        tree.links.new(maps["orm"].outputs[0], split.inputs[0])
        tree.links.new(split.outputs[1], shader.inputs["Roughness"])
        tree.links.new(split.outputs[2], shader.inputs["Metallic"])
        group = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")  # the name the exporter looks for
        group.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        extra = tree.nodes.new("ShaderNodeGroup")
        extra.node_tree = group
        tree.links.new(split.outputs[0], extra.inputs["Occlusion"])


def main():
    src, dst, v = arguments()
    high, size = load(src)
    low = make_low(high, size, int(v["tris"]), v["voxel"])
    baker = Baker(high, low, size, int(v["tex"]), v["cage"])
    baker.bake_input("color", "Base Color", color=True)
    baker.bake_input("rough", "Roughness")
    baker.bake_input("metal", "Metallic")
    baker.bake("normal", "NORMAL", 4)
    baker.bake("ao", "AO", int(v["ao"]))
    baker.finish()
    select([low], low)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB", export_image_format="AUTO", export_tangents=False)
    log("written", dst, triangle_count(low), "triangles")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as stop:
        print(stop)
        os._exit(3)
    except Exception:
        traceback.print_exc()
        os._exit(3)
