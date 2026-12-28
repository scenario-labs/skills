"""Run the marked P16 example in Blender on a weighted cylinder.

Run by test_live_skeleton.py:
  blender -b --factory-startup --python-exit-code 1 -P skeleton_cases.py -- <rigging folder> <out.json>
"""

import json
import math
import sys
from pathlib import Path
from unittest.mock import patch

import bpy
import numpy as np
from mathutils import Vector

RIGGING, OUT = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
sys.path.insert(0, str(RIGGING / "scripts"))
import bx_rig as R  # noqa: E402

procedures = (RIGGING / "references" / "procedures.md").read_text(encoding="utf-8")
p16 = procedures.split("## P16. ", 1)[1].split("\n## ", 1)[0]
example = p16.split("<!-- P16 skeleton move -->", 1)[1].strip()
assert example.startswith("```python\n")
code = example.split("\n```", 1)[0].split("\n", 1)[1]


def armature(name, segments):
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(rig)
    R.activate(rig, "EDIT")
    parent = None
    head = Vector((0, 0, 0))
    for label, step, roll in segments:
        tail = head + Vector(step)
        parent = R.new_bone(arm.edit_bones, label, head, tail, parent=parent,
                            connect=parent is not None, deform=True, roll=roll)
        head = tail
    if name == "Target":
        start = head + Vector((0.06, -0.03, 0.04))
        R.new_bone(arm.edit_bones, "grip", start, start + Vector((0, 0.08, 0.02)),
                   parent=parent, roll=0.45)
    R.activate(rig)
    return rig


def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source = armature("Source", [
        ("base", (0, 0, 0.125), 0.2),
        ("upper", (0, 0, 0.1875), -0.4),
        ("lower", (0, 0, 0.1875), 0.6),
        ("tip", (0, 0, 0.5), -0.1),
    ])
    source.data.bones["tip"].bbone_segments = 4
    target = armature("Target", [
        ("root", (0.1, 0, 0.4), -0.5),
        ("shaft", (0.2, 0.1, 0.3), 0.7),
        ("tip_a", (0.3, 0, 0.2), -0.8),
        ("tip_b", (0.1, -0.2, 0.1), 1.1),
    ])

    # Rings at both tent centers and at the split, with mixed weights at the joints.
    mesh = bpy.data.meshes.new("Cylinder")
    body = bpy.data.objects.new("Cylinder", mesh)
    bpy.context.scene.collection.objects.link(body)
    circle = [(0.1 * math.cos(i * math.pi / 4), 0.1 * math.sin(i * math.pi / 4)) for i in range(8)]
    vertices = [(x, y, z / 16) for z in range(17) for x, y in circle]
    faces = []
    for i in range(len(vertices) - 8):
        j = i + 1 if i % 8 < 7 else i - 7
        faces.append((i, j, j + 8, i + 8))
    mesh.from_pydata(vertices, [], faces)
    groups = [body.vertex_groups.new(name=n) for n in ("base", "upper", "lower", "tip")]
    for v in mesh.vertices:
        z = v.co.z
        a, b, c = [min(1, max(0, 0.5 + (z - joint) * 8)) for joint in (0.125, 0.3125, 0.5)]
        for group, w in zip(groups, (1 - a, a - b, b - c, c)):
            if w:
                group.add([v.index], w, "REPLACE")
    body.modifiers.new("Armature", "ARMATURE").object = source
    return dict(source=source, target=target, body=body)


def run(repeat_turn=False, rest_position=()):
    scope = scene()
    for name in rest_position:
        scope[name].data.pose_position = "REST"  # the copied rig keeps the target's
    samples = []
    world_coords = R.world_coords

    def observe(obj, *args, **kwargs):
        if obj == scope.get("moved") and kwargs.get("evaluated", True):
            if repeat_turn and len(samples) == 1:
                pose = scope["rig"].pose.bones
                pose["tip_b"].matrix_basis = pose["tip_a"].matrix_basis
                bpy.context.view_layer.update()
            samples.append(world_coords(obj))
            return samples[-1]
        return world_coords(obj, *args, **kwargs)

    with patch.object(R, "world_coords", observe):
        try:
            exec(code, scope)
        except ValueError as error:
            if rest_position:
                return str(error)
            if not repeat_turn:
                raise
            return str(error), scope["errors"][-1]
    if rest_position:
        raise AssertionError("The sweep accepted a rig in Rest Position")
    if repeat_turn:
        raise AssertionError("The sweep accepted a repeated local turn")

    rig, moved = scope["rig"], scope["moved"]
    bones, ref = rig.data.bones, scope["target"].data.bones
    names = ["root", "shaft", "tip_a", "tip_b"]
    weights, _ = R.weight_matrix(moved, names)
    old, _ = R.weight_matrix(scope["body"], ["base", "upper", "lower", "tip"])

    def relative_socket(arm):
        return np.array(arm["tip_b"].matrix_local.inverted() @ arm["grip"].matrix_local)

    return {
        "parents": {b.name: b.parent.name if b.parent else None for b in bones},
        "lengths": [bones[n].length for n in names],
        "axes_error": max((b.matrix_local.col[i] - ref[b.name].matrix_local.col[i]).length
                          for b in bones for i in range(3)),
        "socket_error": float(np.abs(relative_socket(bones) - relative_socket(ref)).max()),
        "socket_deforms": bones["grip"].use_deform,
        "groups": list(moved.vertex_groups.keys()),
        "sum_error": float(np.abs(weights.sum(axis=1) - 1).max()),
        "merge_error": float(np.abs(weights[:, 1] - old[:, 1:3].sum(axis=1)).max()),
        "split": weights.reshape(17, 8, 4)[10:15, 0, 2:].tolist(),
        "segments": [b.bbone_segments for b in scope["source"].data.bones],
        "errors": scope["errors"],
        "motion": [float(np.linalg.norm(s - samples[0], axis=1).max()) for s in samples[1:6]],
        "roll_error": scope["roll_error"],
    }


result = run()
result["failure"], result["repeated_error"] = run(repeat_turn=True)
result["stationary"] = {
    "target": run(rest_position=("target",)),
    "source": run(rest_position=("source",)),
    # Neither mesh moves, so every distance stays near zero: only the motion guard fails this.
    "both": run(rest_position=("source", "target")),
}
OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
