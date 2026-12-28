"""Bakes one high onto one low with `maps` in several orders and writes the results.

Run by test_live_bake.py:
  blender -b --factory-startup --python-exit-code 1 -P bake_cases.py -- <uv-baking scripts> <out.json> <dir>

Low: an icosphere of radius 1. High: a finer one pushed in and out by noise, so the adaptive bake
picks different extrusions across the map.
"""

import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import noise

SCRIPTS, OUT, DIR = sys.argv[sys.argv.index("--") + 1:][:3]
sys.path.insert(0, SCRIPTS)
import bx_uvbake as ub  # noqa: E402

CASES = {
    "normal_ao": {"maps": ("NORMAL", "AO")},
    "ao_normal": {"maps": ("AO", "NORMAL")},
    "diffuse_ao_normal": {"maps": ("DIFFUSE", "AO", "NORMAL")},
    "ao_only": {"maps": ("AO",)},
    "ao_normal_one_pass": {"maps": ("AO", "NORMAL"), "adaptive": False},
}


def ball(name, subdivisions, bump=0.0):
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0, calc_uvs=True)
    for v in bm.verts:
        v.co *= 1 + bump * noise.noise(v.co * 2.2)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def pixels(path):
    img = bpy.data.images.load(path, check_existing=False)
    px = np.empty(len(img.pixels), dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px


bpy.ops.wm.read_factory_settings(use_empty=True)
low, high = ball("Low", 2), ball("High", 5, bump=0.12)
bpy.context.view_layer.update()

results, maps = {}, {}
for name, kw in CASES.items():
    folder = Path(DIR) / name
    try:
        rep = ub.bake_high_to_low(low, [high], str(folder), res=64, samples=4, **kw)
    except Exception as exc:
        results[name] = {"error": f"{type(exc).__name__}: {exc}"}
        continue
    maps[name] = {kind: pixels(path) for kind, path in rep["paths"].items()}
    results[name] = {
        "error": None,
        "reported": sorted(rep["paths"]),
        "files": sorted(p.name for p in folder.iterdir()),
        "texel_share": rep.get("adaptive", {}).get("texel_share"),
        "same_as_normal_ao": {kind: bool(np.array_equal(px, maps["normal_ao"][kind]))
                              for kind, px in maps[name].items() if kind in maps["normal_ao"]},
    }
Path(OUT).write_text(json.dumps(results), encoding="utf-8")
