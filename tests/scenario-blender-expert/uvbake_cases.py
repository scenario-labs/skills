"""Bakes the ID map of two flat scenes and writes the color of each patch.

Run by test_live_uvbake.py, twice, in separate processes:
  blender -b --factory-startup --python-exit-code 1 -P uvbake_cases.py -- <uv-baking scripts> <out dir>

Low: one 2 x 1 plane whose UVs fill the tile. High, 2 cm above it: one plane with a material on each
half (MATERIAL), then two planes that share one material (OBJECT).
"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

SCRIPTS, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
sys.path.insert(0, SCRIPTS)
import bx_uvbake as ub  # noqa: E402

RES = 64


def plane(name, x0, x1, z, cuts=1):
    xs = np.linspace(x0, x1, cuts + 1)
    verts = [(x, y, z) for y in (0.0, 1.0) for x in xs]
    faces = [(i, i + 1, i + cuts + 2, i + cuts + 1) for i in range(cuts)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def halves(low, highs, source):
    """The color at the center of the left and the right half of the baked map, 0-255."""
    rep = ub.bake_id(low, highs, OUT, res=RES, source=source, prefix=source.lower(), samples=1)
    img = bpy.data.images.load(rep["paths"]["EMIT"], check_existing=False)
    px = np.empty(RES * RES * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = np.rint(px.reshape(RES, RES, 4)[..., :3] * 255).astype(int)
    return [px[RES // 2, RES // 4].tolist(), px[RES // 2, 3 * RES // 4].tolist()]


bpy.ops.wm.read_factory_settings(use_empty=True)
low = plane("Low", 0.0, 2.0, 0.0)
uv = low.data.uv_layers.new(name="UVMap")
for loop in low.data.loops:
    co = low.data.vertices[loop.vertex_index].co
    uv.data[loop.index].uv = (co.x / 2, co.y)
hull, metal = (bpy.data.materials.new(n) for n in ("HullPaint", "Gunmetal"))

high = plane("High", 0.0, 2.0, 0.02, cuts=2)
high.data.materials.append(hull)
high.data.materials.append(metal)
high.data.polygons[1].material_index = 1
parts = [plane(f"Part{i}", i, i + 1, 0.02) for i in range(2)]
for part in parts:
    part.data.materials.append(hull)

result = {
    "hash_probe": hash("HullPaint"),
    "material": halves(low, [high], "MATERIAL"),
    "object": halves(low, parts, "OBJECT"),
}
Path(OUT, "cases.json").write_text(json.dumps(result), encoding="utf-8")
