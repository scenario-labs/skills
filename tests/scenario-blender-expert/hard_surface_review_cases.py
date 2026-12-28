"""Renders a box with one face pointing inward through bx_hardsurface.review(), with and without culling.

Run by test_live_hard_surface_review.py:
  blender -b --factory-startup --python-exit-code 1 -P hard_surface_review_cases.py -- <expert scripts> \
    <hard-surface scripts> <out.json> <tmp dir>
"""

import functools
import json
import os
import sys

import bmesh
import bpy

EXPERT, HARD_SURFACE, OUT, TMP = sys.argv[sys.argv.index("--") + 1:][:4]
sys.path[:0] = [EXPERT, HARD_SURFACE]
import bx_hardsurface  # noqa: E402
import bx_review  # noqa: E402

MODES = ("matcap", "hsgrey")  # one of bx_review's own modes, one of bx_hardsurface.EXTRA_MODES


def magenta_share(path):
    """Share of the frame that shows the magenta culling background."""
    img = bpy.data.images.load(path)
    px = list(img.pixels)
    n = len(px) // 4
    hit = sum(1 for i in range(n) if px[4 * i] > 0.9 and px[4 * i + 1] < 0.1 and px[4 * i + 2] > 0.9)
    bpy.data.images.remove(img)
    return round(hit / n, 4)


bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("Box")
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
front = next(f for f in bm.faces if f.normal.y < -0.9)
bmesh.ops.reverse_faces(bm, faces=[front])  # the face the front camera sees now points inward
bm.to_mesh(me)
bm.free()
box = bpy.data.objects.new("Box", me)
bpy.context.scene.collection.objects.link(box)

lights = []
bpy.app.handlers.render_pre.append(lambda scene, *_: lights.append(scene.display.shading.studio_light))
set_mode, shared_review = bx_review._set_mode, bx_review.review

cases = {}
for culling in (False, True):
    if culling:  # bx_hardsurface.review() has no culling argument: turn it on in the review it calls
        bx_review.review = functools.partial(shared_review, culling=True)
    name = "culled" if culling else "plain"
    out = os.path.join(TMP, name)
    lights.clear()
    sheet = bx_hardsurface.review([box], out, views=("front",), modes=MODES, res=96)
    cases[name] = {
        "sheet": os.path.exists(sheet),
        "lights": list(lights),
        "magenta": {mode: magenta_share(os.path.join(out, f"{mode}_front.png")) for mode in MODES},
    }
bx_review.review = shared_review
cases["extra_light"] = bx_hardsurface.EXTRA_MODES["hsgrey"]
cases["set_mode_restored"] = bx_review._set_mode is set_mode
cases["objects_after"] = [o.name for o in bpy.data.objects]

with open(OUT, "w") as f:
    json.dump(cases, f, indent=1)
print("HARD SURFACE REVIEW CASES", len(cases))
