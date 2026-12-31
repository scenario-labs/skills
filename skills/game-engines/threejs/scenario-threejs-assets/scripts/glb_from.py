# glb_from.py: a GLB from what clients send: .fbx .obj .blend .usd .usda .usdc .usdz .stl .ply. Blender 5.x, headless.
#   blender -b --factory-startup -P glb_from.py -- IN.fbx OUT.glb
# It converts and prints what it saw: size, parts, clips, pictures not found. It repairs nothing: glb_check.mjs and glb_look.mjs come next.
# Put the pictures beside the file: names are searched in its folder and below. Lights, cameras and what the file hides from render stay out.
# STEP, IGES and native CAD files are surfaces, not triangles: Blender does not read them. Ask for an export from the CAD tool.
# Exit code: 0 written, 1 written but pictures are missing, 3 wrong use or failure. The output is always a new file.
import os
import sys
import traceback

import bpy
from mathutils import Vector


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ops = bpy.ops.wm
    readers = {".fbx": ops.fbx_import, ".obj": ops.obj_import, ".usd": ops.usd_import, ".usda": ops.usd_import, ".usdz": ops.usd_import, ".usdc": ops.usd_import, ".stl": ops.stl_import, ".ply": ops.ply_import, ".blend": None}
    if len(args) != 2 or not os.path.exists(args[0]):
        raise SystemExit("blender -b --factory-startup -P glb_from.py -- IN.fbx OUT.glb")
    src, dst = map(os.path.abspath, args)
    kind = os.path.splitext(src)[1].lower()
    if kind not in readers:
        raise SystemExit(f"{kind} is not read here. Known: {' '.join(readers)}")
    if os.path.exists(dst):
        raise SystemExit(f"{dst} exists already: choose a new name")
    if kind == ".blend":
        ops.open_mainfile(filepath=src, use_scripts=False)
    else:
        ops.read_factory_settings(use_empty=True)
        readers[kind](filepath=src)
    bpy.ops.file.find_missing_files(directory=os.path.dirname(src))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render]
    if not meshes:
        raise SystemExit("no mesh in the file")
    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    size = [max(c[i] for c in corners) - min(c[i] for c in corners) for i in range(3)]
    used = [i for i in bpy.data.images if i.source == "FILE" and i.users and not i.packed_file]
    missing = [i.filepath or i.name for i in used if not os.path.exists(bpy.path.abspath(i.filepath))]
    mats = {s.material for o in meshes for s in o.material_slots if s.material}
    pictured = [m for m in mats if m.node_tree and any(n.type == "TEX_IMAGE" and n.image for n in m.node_tree.nodes)]
    # Applying the modifiers is what shows in Blender, but the exporter then drops the shape keys.
    morphs = any(o.data.shape_keys for o in meshes)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_apply=not morphs, use_renderable=True, export_lights=False, export_cameras=False, export_image_format="AUTO")
    print(f"FROM {kind}: {size[0]:.3f} wide, {size[2]:.3f} high, {size[1]:.3f} deep, in meters if the file told its unit | {len(meshes)} parts, {len(bpy.data.actions)} clips, {len(pictured)} of {len(mats)} materials with a picture" + (" | shape keys kept, modifiers not applied" if morphs else ""))
    for name in missing:
        print("  picture not found:", name)
    print("  written:", dst, flush=True)
    os._exit(1 if missing else 0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit as stop:
        print(stop)
        os._exit(3)
    except Exception:
        traceback.print_exc()
        os._exit(3)
