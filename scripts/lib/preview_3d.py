"""Runs inside Blender for scripts/preview-3d.mjs, which passes one JSON argument after `--`.

Imports a GLB or glTF, renders labeled views and turntable frames with Cycles on the CPU (EEVEE
needs a GPU or display that a Linux runner lacks), and writes the mesh as an ASCII STL. A failed
import, an unreadable texture or an empty mesh raises, so Blender exits nonzero under
--python-exit-code.
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

# Blender's importer turns glTF's +Z front into -Y, so azimuth 0 looks at the front.
VIEWS = [
    ("front", 0, 0),
    ("side", 90, 0),
    ("back", 180, 0),
    ("top", 0, 90),
    ("three-quarter", 35, 25),
    ("three-quarter, no texture", 35, 25),
]
TURNTABLE_ELEVATION = 20


def mesh_objects():
    """Visible meshes only: the importer hides bone shapes in a glTF_not_exported collection."""
    return [o for o in bpy.context.view_layer.objects if o.type == "MESH" and o.visible_get()]


def check_textures():
    """The importer keeps going past a missing or corrupt image, which then renders magenta."""
    broken = [i.name for i in bpy.data.images if i.source == "FILE" and not all(i.size)]
    if broken:
        raise SystemExit(f"The import could not read these textures: {', '.join(broken)}")


def bounds(points):
    """Center and radius of the box around the points, and its size."""
    low = Vector(min(p[i] for p in points) for i in range(3))
    high = Vector(max(p[i] for p in points) for i in range(3))
    return (low + high) / 2, max((high - low).length / 2, 1e-6), high - low


def motion_bounds(scene, objects, frames):
    """Bounds over every rendered frame, so an animated model never leaves the picture."""
    corners = []
    for frame in frames:
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        for obj in objects:
            evaluated = obj.evaluated_get(graph)
            corners += [evaluated.matrix_world @ Vector(c) for c in evaluated.bound_box]
    return bounds(corners)


def world_mesh(objects):
    """One bmesh of the evaluated objects (modifiers and pose applied), in world space."""
    graph = bpy.context.evaluated_depsgraph_get()
    whole = bmesh.new()
    for obj in objects:
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        mesh.transform(obj.matrix_world)
        if obj.matrix_world.determinant() < 0:
            mesh.flip_normals()
        whole.from_mesh(mesh)
        evaluated.to_mesh_clear()
    return whole


def write_stl(whole, limit, center, radius, path):
    """Decimates toward `limit` triangles and scales to about 100 units, so five digits suffice."""
    # Split vertices along UV seams would tear open under decimation.
    bmesh.ops.remove_doubles(whole, verts=whole.verts, dist=radius * 1e-5)
    bmesh.ops.triangulate(whole, faces=whole.faces)
    mesh = bpy.data.meshes.new("preview-stl")
    whole.to_mesh(mesh)
    obj = bpy.data.objects.new("preview-stl", mesh)
    bpy.context.scene.collection.objects.link(obj)
    if len(mesh.polygons) > limit:
        obj.modifiers.new("decimate", "DECIMATE").ratio = limit / len(mesh.polygons)
    result = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    result.calc_loop_triangles()
    lines = ["solid model"]
    for triangle in result.loop_triangles:
        # GitHub's viewer shades by these normals: zeros render black.
        lines.append("facet normal " + " ".join(f"{n:.2g}" for n in triangle.normal))
        lines.append("outer loop")
        for index in triangle.vertices:
            point = (result.vertices[index].co - center) * (50 / radius)
            lines.append("vertex " + " ".join(f"{c:.5g}" for c in point))
        lines += ["endloop", "endfacet"]
    lines.append("endsolid model")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    count = len(result.loop_triangles)
    if not count:
        raise SystemExit("The orbitable mesh is empty after welding and decimation")
    bpy.data.objects.remove(obj)
    return count


def frame_camera(scene, center, radius):
    camera = scene.camera
    camera.parent.location = center
    camera.data.ortho_scale = radius * 2.1
    camera.data.clip_start = radius * 0.01
    camera.data.clip_end = radius * 10
    camera.matrix_local = Matrix.Translation((0, -radius * 4, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")


def add_rig(scene):
    """Camera and lights on one pivot, so the side facing the camera is always lit."""
    pivot = bpy.data.objects.new("pivot", None)
    scene.collection.objects.link(pivot)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.type = "ORTHO"  # one scale in every view, so the views match
    lights = [("key", 3.0, (55, 0, -35)), ("fill", 1.2, (70, 0, 50))]
    for name, energy, angles in lights:
        light = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        light.data.energy = energy
        light.data.angle = 0.2
        light.rotation_euler = [math.radians(a) for a in angles]
        light.parent = pivot
        scene.collection.objects.link(light)
    camera.parent = pivot
    scene.collection.objects.link(camera)
    scene.camera = camera
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
    background.inputs["Strength"].default_value = 0.8
    scene.world = world
    return pivot


def aim(pivot, azimuth, elevation):
    pivot.rotation_euler = (math.radians(-elevation), 0, math.radians(azimuth))


def render(scene, path, label):
    scene.render.stamp_note_text = label
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main(job):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=job["model"])
    check_textures()
    objects = mesh_objects()
    whole = world_mesh(objects)
    if not whole.faces:
        raise SystemExit("The import produced no visible mesh faces")
    center, radius, size = bounds([v.co for v in whole.verts])
    counts = {
        "objects": len(objects),
        "vertices": len(whole.verts),
        "triangles": sum(len(f.verts) - 2 for f in whole.faces),
        "size": [round(c, 4) for c in size],
        "blender": bpy.app.version_string,
    }
    out = Path(job["out"])
    counts["stlTriangles"] = write_stl(whole, job["stlTriangles"], center, radius, out / "mesh.stl")
    whole.free()

    pivot = add_rig(scene)
    frame_camera(scene, center, radius)
    settings = scene.render
    settings.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = job["samples"]
    settings.use_persistent_data = True
    scene.view_settings.view_transform = "Standard"
    settings.image_settings.file_format = "PNG"
    settings.resolution_x = settings.resolution_y = job["size"]
    settings.resolution_percentage = 100
    settings.use_stamp = True
    for name in ("date", "time", "render_time", "frame", "scene", "camera", "filename", "hostname",
                 "memory", "frame_range", "lens", "marker", "sequencer_strip"):
        if hasattr(settings, f"use_stamp_{name}"):
            setattr(settings, f"use_stamp_{name}", False)
    settings.use_stamp_note = True
    settings.stamp_font_size = max(12, job["size"] // 24)

    clay = bpy.data.materials.new("clay")
    clay.use_nodes = True
    shader = next(n for n in clay.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    # Mid gray: the default near-white burns out under the lights and hides the surface.
    shader.inputs["Base Color"].default_value = (0.25, 0.25, 0.25, 1)
    for index, (label, azimuth, elevation) in enumerate(VIEWS):
        aim(pivot, azimuth, elevation)
        scene.view_layers[0].material_override = clay if "no texture" in label else None
        render(scene, out / f"view-{index}.png", label)
    scene.view_layers[0].material_override = None
    # The active clip of an animated model plays while the camera turns.
    first = scene.frame_start
    center, radius, _ = motion_bounds(scene, objects, range(first, first + job["frames"]))
    frame_camera(scene, center, radius)
    for frame in range(job["frames"]):
        scene.frame_set(first + frame)
        angle = 360 * frame / job["frames"]
        aim(pivot, angle, TURNTABLE_ELEVATION)
        render(scene, out / f"turn-{frame:04d}.png", f"{angle:.0f} degrees")
    (out / "counts.json").write_text(json.dumps(counts), encoding="utf-8")


main(json.loads(sys.argv[sys.argv.index("--") + 1]))
