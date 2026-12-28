"""Uses actions shared by several objects through bx_anim.push_layer and bx_rig.action_drive.

Run by test_live_slots.py:
  blender -b --factory-startup --python-exit-code 1 -P slot_cases.py -- <dcc/blender> <out.json>
"""

import json
import math
import sys

import bpy

FAMILY, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
sys.path[:0] = [f"{FAMILY}/scenario-blender-{s}/scripts" for s in ("animation", "rigging")]
import bx_anim as A  # noqa: E402
import bx_rig as R  # noqa: E402

scene = bpy.context.scene
result = {}


def new(name, data=None):
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    return ob


def evaluated(ob):
    bpy.context.view_layer.update()
    return ob.evaluated_get(bpy.context.evaluated_depsgraph_get())


def track(ob, frames=range(1, 46)):
    out = []
    for frame in frames:
        scene.frame_set(frame)
        out.append([round(v, 3) for v in evaluated(ob).matrix_world.translation])
    return out


def pose_track(ob):
    out = []
    for frame in range(-3, 20):
        scene.frame_set(frame)
        out.append([round(v, 3) for row in evaluated(ob).matrix_world for v in row])
    return out


def share(objects):
    """Keys every object in one action, each in its own slot: (object, first frame, end)."""
    act = None
    for ob, first, key in objects:
        if act:
            ob.animation_data_create().action = act
        key(ob, first)
        act = ob.animation_data.action
    return act


def move(end):
    def key(ob, first):
        ob.keyframe_insert("location", frame=first)
        ob.location = end
        ob.keyframe_insert("location", frame=first + 10)
    return key


# C's motion is lent to a double, then layered; C starts later than A and B
a, b, c = new("A"), new("B"), new("C")
act = share([(a, 1, move((5, 0, 0))), (b, 1, move((0, 5, 0))), (c, 21, move((0, 0, 5)))])
double = new("Double")
ad = double.animation_data_create()
ad.action = act
ad.action_slot = c.animation_data.action_slot
result["source"] = track(c)
A.push_layer(double, "noise")
result["double_layered"] = track(double)
A.push_layer(c, "noise")
result["source_layered"] = track(c)

# the whole action after, before or across frames 0 to 1, the range of a strip made without a slot
result["ranges"] = {}
for first in (21, -30, -6):
    d, e = new("D"), new("E")
    act = share([(d, first, move((5, 0, 0))), (e, first + 4, move((0, 0, 5)))])
    lent = new("Lent")
    ad = lent.animation_data_create()
    ad.action = act
    ad.action_slot = e.animation_data.action_slot
    want = track(e, range(first - 3, first + 20))
    A.push_layer(lent, "noise")
    strip = ad.nla_tracks[0].strips[0]
    result["ranges"][first] = {
        "action": [strip.action_frame_start, strip.action_frame_end],
        "strip": [strip.frame_start, strip.frame_end],
        "source": want,
        "layered": track(lent, range(first - 3, first + 20)),
    }
    for ob in (d, e, lent):
        bpy.data.objects.remove(ob)

# a keyed layer gets another layer on top, which is empty at first and then keyed
result["stacked"] = {}
for blend, influence in (("ADD", 1.0), ("ADD", 0.5), ("COMBINE", 1.0), ("COMBINE", 0.5)):
    ob = new("Stack")
    ob.rotation_mode = "QUATERNION"
    turn = [(math.cos(v / 2), 0, 0, math.sin(v / 2)) for v in (0.0, 0.8, 0.4)]
    A.key_pose(ob, {"location": (0, 0, 0), "rotation_quaternion": turn[0]}, 1)
    A.key_pose(ob, {"location": (2, 0, 0), "rotation_quaternion": turn[1]}, 11)
    A.push_layer(ob, "shake", blend=blend, influence=influence)
    delta = {} if blend == "ADD" else {"rotation_quaternion": turn[2]}
    A.key_pose(ob, {"location": {0: 0.0}} | {k: turn[0] for k in delta}, 1)
    A.key_pose(ob, {"location": {0: 0.5}} | delta, 11)
    before = pose_track(ob)
    A.push_layer(ob, "detail", blend="ADD")
    after = pose_track(ob)
    A.key_pose(ob, {"location": {0: 0.25}}, 11)
    result["stacked"][f"{blend} {influence}"] = {
        "before": before, "after": after, "x": [t[14][3] for t in (before, after, pose_track(ob))]}
    bpy.data.objects.remove(ob)

# a layer keyed between frames keeps its influence on every frame, also from before frame 0
result["between_frames"] = {}
for first in (20.75, -6.5):
    ob = new("Between")
    A.key_pose(ob, {"location": (2, 0, 0)}, 1)
    A.push_layer(ob, "shake", influence=0.5)
    for frame in (first, first + 10):
        A.key_pose(ob, {"location": {0: 1.0}}, frame)
    A.push_layer(ob, "detail")
    result["between_frames"][first] = sorted({p[0] for p in track(ob, range(-10, 40))})
    bpy.data.objects.remove(ob)

# with no strip below, Blender plays an action in full, whatever its blend and influence
result["alone"] = {}
for blend, influence in (("REPLACE", 0.5), ("ADD", 0.5), ("SUBTRACT", 1.0)):
    ob = new("Alone")
    move((4, 0, 0))(ob, 1)
    ob.animation_data.action_blend_type = blend
    ob.animation_data.action_influence = influence
    before = track(ob)
    A.push_layer(ob, "noise")
    result["alone"][f"{blend} {influence}"] = {"before": before, "after": track(ob)}
    bpy.data.objects.remove(ob)


# two rigs pose the same bone in one action; other rigs are driven by it
def rig(name):
    arm = bpy.data.armatures.new(name)
    ob = new(name, arm)
    R.activate(ob, "EDIT")
    for bone, x in (("plate", 0), ("ctrl", 2)):
        eb = arm.edit_bones.new(bone)
        eb.head, eb.tail = (x, 0, 0), (x, 1, 0)
    R.activate(ob, "OBJECT")
    ob.pose.bones["plate"].rotation_mode = "XYZ"
    return ob


def tilt(degrees):
    def key(ob, first):
        plate = ob.pose.bones["plate"]
        for frame, angle in ((first, 0), (first + 9, degrees)):
            plate.rotation_euler.x = math.radians(angle)
            plate.keyframe_insert("rotation_euler", frame=frame)
    return key


def driven(ob, action, **kw):
    ob.animation_data_clear()
    ob.pose.bones["plate"].rotation_euler.x = 0
    R.action_drive(ob, ["plate"], action, "ctrl", **kw)
    ob.pose.bones["ctrl"].location.y = 1
    pose = evaluated(ob).pose.bones["plate"].matrix
    rest = ob.data.bones["plate"].matrix_local
    return round(math.degrees((rest.inverted() @ pose).to_euler().x), 1)


rig_a, rig_b, hero = rig("RigA"), rig("RigB"), rig("Hero")
act = share([(rig_a, 1, tilt(25)), (rig_b, 1, tilt(-40))])
try:
    R.action_drive(hero, ["plate"], act, "ctrl")
    result["ambiguous"] = None
except ValueError as err:
    result["ambiguous"] = str(err)
result["constraints_left"] = len(hero.pose.bones["plate"].constraints)
result["given_slot"] = driven(hero, act, slot=act.slots["OBRigB"])
result["name_match"] = driven(rig_b, act)
one = R.key_action(rig("Solo"), "One", {"plate": {"rotation_euler": (math.radians(30), 0, 0)}})
result["single_slot"] = driven(rig("Other"), one)

# a rig and its shape keys in one action: only one slot fits a rig, but Blender picks none
mesh = bpy.data.meshes.new("Face")
mesh.from_pydata([(0, 0, 0)], [], [])
face = new("Face", mesh)
face.shape_key_add(name="Basis")
smile = face.shape_key_add(name="smile")
mesh.shape_keys.animation_data_create().action = one
smile.keyframe_insert("value", frame=1)
result["one_fits_beside_shape_keys"] = driven(rig("Third"), one)

result["bad_slots"] = {}
bad = {"other_action": (act, one.slots["OBSolo"]), "wrong_type": (one, one.slots["KEKey"]),
       "string": (act, "OBRigB"), "empty_action": (bpy.data.actions.new("Empty"), None)}
for name, (action, slot) in bad.items():
    ob = rig("Bad")
    try:
        R.action_drive(ob, ["plate"], action, "ctrl", slot=slot)
        error = None
    except ValueError as err:
        error = str(err)
    result["bad_slots"][name] = [error, len(ob.pose.bones["plate"].constraints)]

with open(OUT, "w") as f:
    json.dump(result, f, indent=1)
