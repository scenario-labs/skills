# First clip from nothing, and proof that it moves

Start here when the project has no character and no clip. Both recipes run inside the editor with
the setup lines of [`procedures.md`](procedures.md). Change only the capital-letter lines. They ran
as written on 5.9.0 (2026-12-28, macOS on Apple silicon).

## A skinned character from the engine

The engine installs its template content under `Templates/TemplateResources`, next to `Engine`. Copy
a `Content` folder while no editor has the project open. The asset paths inside need these folder
names:

| Copy from `Templates/TemplateResources/` | To the project's     | Gives                                                        |
| ---------------------------------------- | -------------------- | ------------------------------------------------------------ |
| `High/Characters/Content`                | `Content/Characters` | `/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple`, Quinn |
| `High/Mannequin/Content`                 | `Content/Mannequin`  | `/Game/Mannequin/Character/Mesh/SK_Mannequin`, the UE4 biped |

## Order of helpers

1. `skeletal_mesh_facts`, then `import_audit`: bone names, parents, scale.
2. `create_keyed_sequence`, then `anim_clip_facts`: the bones move, and a loop ends where it starts.
3. `create_montage`, when gameplay triggers the clip.
4. The play check below, on a level actor.
5. For a second skeleton: `create_ik_rig` for each mesh, `create_retargeter`, `add_blend_to_source`,
   `batch_retarget`, `compare_contact` (P4 to P6 of `procedures.md`).

`create_keyed_sequence` takes offsets in each bone's own axes. `turn` below converts a rotation
given in the character's axes, where +Y is forward and the right arm points to -X.

```python
# recipe: F1
MESH, CLIP = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", "/Game/Anim/AS_RaiseArm"
FRAMES, FPS = 60, 30
import math
E, WORLD = unreal.AnimPoseExtensions, unreal.AnimPoseSpaces.WORLD
print([i["message"] for i in A.import_audit(A.skeletal_mesh_facts(MESH))["issues"]])
skeleton = unreal.load_asset(MESH).get_editor_property("skeleton")
ref = E.get_reference_pose(skeleton)

def turn(bone, roll=0.0, pitch=0.0, yaw=0.0):
    c = E.get_ref_bone_pose(ref, bone, WORLD).rotation
    r = (c.inversed() * unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw).quaternion() * c).rotator()
    return (r.pitch, r.yaw, r.roll)

swing = [0.5 - 0.5 * math.cos(2 * math.pi * f / FRAMES) for f in range(FRAMES + 1)]   # 0, 1, 0: it loops
A.create_keyed_sequence(CLIP, skeleton, FRAMES, FPS,
                        {"upperarm_r": [turn("upperarm_r", pitch=-60 * s) for s in swing],
                         "head": [turn("head", yaw=15 * s) for s in swing]})
A.create_montage(CLIP, CLIP + "_Montage")
hand = A.anim_clip_facts(CLIP, bones=("hand_r",))["samples"]["hand_r"]
print("hand rises %.1f cm, loop gap %.4f cm" % (hand[FRAMES // 2][2] - hand[0][2], math.dist(hand[0], hand[-1])))
```

Loop flag and a notify of your own, on the clip (run on 5.9.0 in a commandlet):

```python
clip = unreal.load_asset(CLIP)
clip.set_editor_property("loop", True)
factory = unreal.BlueprintFactory()
factory.set_editor_property("parent_class", unreal.AnimNotify)
notify = unreal.AssetToolsHelpers.get_asset_tools().create_asset("AN_ArmUp", "/Game/Anim", unreal.Blueprint, factory)
unreal.BlueprintEditorLibrary.compile_blueprint(notify)
A.save(notify)
unreal.AnimationLibrary.add_animation_notify_track(clip, "Gameplay")
unreal.AnimationLibrary.add_animation_notify_event(clip, "Gameplay", 18 / FPS, notify.generated_class())   # seconds
A.save(clip)
```

- The new notify class has no logic: add it in its graph.
- A notify on the clip is not listed on the montage made from it. Whether it fires when the montage
  plays was not tested: check in play, or give `create_montage` its own `notifies`.
- The montage starts to blend out 0.25 s before its end, so the last pose of the clip is not held.
- An Animation Blueprint plays the montage only through a slot node with the montage's slot name
  (`DefaultSlot`).

## Play, hold or scrub it on a level actor

Run this as a latent job (`ue_run.run_python(..., mode="latent")`): poses change only on editor
ticks. It holds the clip at three times in the editor, then plays it in PIE. Both times it compares
the evaluated bones with the clip.

```python
# recipe: F2
MESH, CLIP = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", "/Game/Anim/AS_RaiseArm"
LEVEL, BONES = "/Game/Anim/L_ClipReview", ("hand_r", "head", "foot_l")
import math, time

def measured(comp):
    out = {}
    for b in BONES:
        t = comp.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_COMPONENT).translation
        out[b] = (t.x, t.y, t.z)
    return out

def error_cm(comp, clip, seconds):          # evaluated bones against the clip itself
    pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(clip, seconds, unreal.AnimPoseEvaluationOptions())
    now, worst = measured(comp), 0.0
    for b in BONES:
        t = unreal.AnimPoseExtensions.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation
        worst = max(worst, math.dist(now[b], (t.x, t.y, t.z)))
    return worst

def main(args):
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
        raise RuntimeError("%s exists: choose another LEVEL" % LEVEL)
    if not levels.new_level(LEVEL):         # on failure the old map stays open, and the save below would hit it
        raise RuntimeError("%s was not created" % LEVEL)
    actor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
        unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0))
    actor.set_editor_property("tags", ["ClipReview"])
    comp, clip = actor.skeletal_mesh_component, unreal.load_asset(CLIP)
    comp.set_skeletal_mesh_asset(unreal.load_asset(MESH))
    comp.set_editor_property("visibility_based_anim_tick_option",   # before play: PIE copies the actor
                             unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    comp.set_update_animation_in_editor(True)
    report = {"held": [], "played": []}
    for seconds in (0.0, clip.get_play_length() / 4, clip.get_play_length() / 2):
        for _ in range(4):                     # one pass can leave the previous pose: repeat until it matches
            comp.override_animation_data(clip, True, True, seconds, 0.0)   # looping, playing, position, rate 0
            comp.set_position(seconds, False)
            for _ in range(50):
                levels.editor_invalidate_viewports()
                yield
            if error_cm(comp, clip, seconds) < 0.1:
                break
        report["held"].append([seconds, measured(comp)["hand_r"], error_cm(comp, clip, seconds)])
    comp.override_animation_data(clip, True, True, 0.0, 1.0)           # rate 1: play it as a loop
    levels.save_current_level()
    levels.editor_request_begin_play()
    editor, world, start = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem), None, time.time()
    while world is None and time.time() - start < 60:
        yield 0.1
        world = editor.get_game_world()
    if world is None:
        raise RuntimeError("play did not start")
    yield 0.5
    live = unreal.GameplayStatics.get_all_actors_with_tag(world, "ClipReview")[0].skeletal_mesh_component
    for _ in range(8):
        at = live.get_position()
        report["played"].append([at, measured(live)["hand_r"], error_cm(live, clip, at)])
        yield 0.2
    levels.editor_request_end_play()
    yield 1.0
    return report
```

- Pass: `hand_r` differs between rows, and the last number of every row stays under 0.1 cm.
- Offscreen, a mesh that is not drawn keeps its bones frozen while `get_position` advances. The
  visibility option above forces the refresh. Set it for the review actor only: it costs time on
  every character in a game.
- Scrub: run the inner hold loop again with another time. After one pass of 50 ticks the actor still
  held the previous pose, so check `error_cm` before `ue_review.screenshot`.
- Pictures: the level of F2 has no light, floor or exposure. Add them first
  (`scenario-unreal-lighting-rendering`). At each held time call `ue_review.set_camera(...)`, then
  `yield from ue_review.wait_screenshot(ue_review.screenshot(path, 900, 900))`, and join the files
  with `ue_review.contact_sheet`. Say that the pose was held: these are not frames of play.
- Montage in play: `live.play_animation(montage, False)`.
