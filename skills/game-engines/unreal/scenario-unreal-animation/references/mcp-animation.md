# Animation through Epic's Unreal MCP toolsets on 5.9

Exact calls, read-backs and traps for skeletal meshes, physics assets, Control Rig, IK retargeting
and Animation Blueprints. The recipes below ran as written on 5.9.0 (2026-12-28, macOS on Apple
silicon) on the engine's own Characters template content. On 5.8 the toolset names, arguments and
batching differ: use [`mcp-animation-5.8.md`](mcp-animation-5.8.md) there.

How a call looks, references, errors and "running a slow task": scenario-unreal-expert,
`references/mcp-toolsets.md` and `references/channels.md`.

**Batch.** Four or more calls in a row go in one
`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` call
(`ue_mcp.Mcp.python(code)`). `await call_tool("Toolset.Tool", argument=value)` returns the unwrapped
value and raises on failure, and `try` catches it. The last expression is the answer. Change only
the capital-letter lines of a recipe.

Epic ships in-editor agent skills on 5.9 that touch this domain (Sequencer keyframing, Control Rig
in Sequencer, animation import and export). Read them with `ToolsetRegistry.AgentSkillToolset`
(`ListSkills`, `GetSkills`) when a task goes past these recipes.

## Which tool for which intent

- **Bones, sockets, slots, LODs, bounds of a mesh**: `EditorToolset.SkeletalMeshToolset` (A1).
- **Physics asset**: `PhysicsToolsets.PhysicsAssetToolset` (A2). Tool names are those of 5.8.
- **Control Rig asset** (hierarchy, controls, solve graphs):
  `animation_toolset.toolsets.controlrig.ControlRigTools` (A3). It keeps snake_case names.
- **Control Rig in a Level Sequence**: `ControlRigEditor.ControlRigSequencerEditorLibrary` (A4). It
  has 238 tools and costs about 134,000 tokens to describe: call `describe_tools` with the names.
- **IK Rigs and chains**: `IKRigEditor.IKRigToolset`; solvers: `IKRigSolverToolset`.
- **Retargeter, poses, op stack**: `IKRigEditor.IKRetargeterToolset`, op settings:
  `IKRetargetOpToolset`, contact numbers without an export: `IKRetargetEvaluationToolset` (A6).
- **AnimGraph, state machines, transition rules as text**:
  `AnimBlueprintToolset.AnimBlueprintDslToolset` (A7). New in 5.9.
- **Rewind Debugger recordings**: `RewindDebuggerToolset.RewindDebuggerToolset` [not yet run].
- **AnimSequence keys, montages, notifies, root motion, imports, batch retarget, Pose Search tags**:
  Python, `scripts/ue_anim.py`. No toolset writes AnimSequence keys.

## Recipes

### A1. Inspect a skeletal mesh and add a socket

```python
# recipe: A1
MESH, BONE, SOCKET = "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple", "hand_r", "weapon_r"
import json
async def sk(tool, **kw):
    return await call_tool("EditorToolset.SkeletalMeshToolset." + tool, mesh={"refPath": MESH + "." + MESH.rsplit("/", 1)[-1]}, **kw)
bones = await sk("GetBoneNames")
if SOCKET not in await sk("GetSocketNames"):
    await sk("AddSocket", boneName=BONE, socketName=SOCKET)
assert await sk("GetSocketBone", socketName=SOCKET) == BONE, SOCKET + " exists on another bone: use a new name"
await sk("SetSocketTransform", socketName=SOCKET, translation={"x": 10, "y": 0, "z": 0}, rotation={"pitch": 0, "yaw": 90, "roll": 0})
json.dumps({"bones": len(bones), "parent": await sk("GetBoneParent", boneName=BONE), "slots": await sk("GetMaterialSlots"),
            "lods": await sk("GetLodCount"), "vertices": await sk("GetVertexCount", lodIndex=0),
            "physics": (await sk("GetPhysicsAsset"))["refPath"], "socket_bone": await sk("GetSocketBone", socketName=SOCKET),
            "socket": await sk("GetSocketTransform", socketName=SOCKET), "bounds": await sk("GetBounds")})
```

On SKM_Quinn_Simple: 161 bones, slots `Quinn_01` and `Quinn_02`, 3 LODs, 45,993 vertices on LOD 0,
physics asset PA_Mannequin, the socket on `hand_r` read back at its offset.

- A socket keeps its bone: when the name already exists on another bone, the recipe stops and asks
  for a new name.
- `GetBoneNames` lists the Skeleton's bones (161), not the mesh's own reference skeleton (89 on
  SKM_Manny_Simple). Count mesh bones in Python (`ue_anim.skeletal_mesh_facts`).
- `SetSocketTransform` takes `translation`, `rotation` and `scale` as separate arguments and returns
  null.
- `ImportFile(sourceFile, folderPath, assetName, skeleton?, bImportAnimations?, bCreatePhysicsAsset?, bReplaceExisting?, bSave?)`
  imports an FBX [not yet run]. `bSave` is false by default. Prefer `ue_anim.import_character`: it
  sets the Interchange options and returns the log errors.

### A2. Physics asset: head sphere, pinned pelvis, knee and neck limits

```python
# recipe: A2
MESH = "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple"      # package path, not a refPath
import json
assert not unreal.EditorAssetLibrary.does_asset_exist(MESH + "_PhysicsAsset"), "the physics asset exists: get approval, or duplicate the mesh"
async def pa(tool, **kw):
    return await call_tool("PhysicsToolsets.PhysicsAssetToolset." + tool, **kw)
a = await pa("CreateFromMesh", meshPath=MESH, bAssignToMesh=False)
bodies = await pa("GetBodyNames", physicsAsset=a)
if "head" not in bodies:
    await pa("AddBody", physicsAsset=a, boneName="head")
for s in await pa("GetBodyShapes", physicsAsset=a, boneName="head"):
    await pa("RemoveShape", physicsAsset=a, boneName="head", shapeName=s["shapeName"])
await pa("SetSphere", physicsAsset=a, boneName="head", shapeName="head_s", center={"x": 6, "y": 0, "z": 0}, radius=11)
parent = next(b for b in ("neck_02", "neck_01", "spine_05") if b in bodies)
if not [c for c in await pa("GetConstraints", physicsAsset=a) if c["bone1Name"] == "head"]:
    await pa("AddConstraint", physicsAsset=a, bone1Name="head", bone2Name=parent)
await pa("SetConstraintLimits", physicsAsset=a, info={"bone1Name": "head", "bone2Name": parent, "swing1Motion": "Limited",
         "swing1LimitDegrees": 30, "swing2Motion": "Limited", "swing2LimitDegrees": 30, "twistMotion": "Limited", "twistLimitDegrees": 40})
await pa("SetConstraintLimits", physicsAsset=a, info={"bone1Name": "calf_l", "bone2Name": "thigh_l", "swing1Motion": "Locked",
         "swing2Motion": "Limited", "swing2LimitDegrees": 70, "twistMotion": "Locked"})
await pa("SetBodyPhysicsMode", physicsAsset=a, boneName="pelvis", mode="Kinematic")
json.dumps({"asset": a["refPath"], "bodies": await pa("GetBodyNames", physicsAsset=a), "parent": parent,
            "head": await pa("GetBodyShapes", physicsAsset=a, boneName="head"), "arm": await pa("GetBodyShapes", physicsAsset=a, boneName="upperarm_l"),
            "pelvis": await pa("GetBodyPhysicsMode", physicsAsset=a, boneName="pelvis"),
            "constraints": [c for c in await pa("GetConstraints", physicsAsset=a) if c["bone1Name"] in ("calf_l", "head", "hand_l")]})
```

On Quinn: 13 generated bodies plus the head, capsules on limbs (`upperarm_l` radius 8.64, length
29.02), every generated constraint Limited 45/45/45.

- `meshPath` is the package path, not `/Pkg.Asset`. On an existing `<Mesh>_PhysicsAsset`,
  `CreateFromMesh` rebuilds it: the added head body and the Kinematic pelvis were gone. The
  assertion prevents that.
- The generated body set varies per mesh, hence the parent lookup.
- Modes: `Default`, `Kinematic`, `Simulated`. Motions: `Free`, `Limited`, `Locked`. Other shapes:
  `SetCapsule`, `SetBox`.

### A3. Control Rig with imported bones, a control and a forward-solve graph

```python
# recipe: A3
PATH, MESH, BONE, CTRL = "/Game/Rigs/CR_Script", "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", "hand_r", "hand_r_ctrl"
import json
cr = await call_tool("animation_toolset.toolsets.controlrig.ControlRigTools.create", path=PATH)
async def rig(tool, **kw):
    return await call_tool("animation_toolset.toolsets.controlrig.ControlRigTools." + tool, control_rig=cr, **kw)
bones = await rig("import_bones_from_asset", skeletal_mesh={"refPath": MESH + "." + MESH.rsplit("/", 1)[-1]})
bone = {"type": "Bone", "name": BONE}
ctrl = await rig("add_control", name=CTRL, parent=bone)
xf = await rig("get_global_transform", item=bone, initial=True)
await rig("set_global_transform", item=ctrl, transform=xf, initial=True)
g = await rig("get_forward_solve_graph")
begin = [n for n in await rig("list_nodes", graph=g) if "BeginExecution" in n["refPath"]]
ev = begin[0] if begin else await rig("add_event_node", graph=g, event_type="FORWARD_SOLVE")
get = await rig("create_node", graph=g, node_name="GetCtrl", node_type="RigUnit_GetTransform", position={"x": 200, "y": 0})
put = await rig("create_node", graph=g, node_name="SetBone", node_type="RigUnit_SetTransform", position={"x": 500, "y": 0})
pin = lambda node, p: {"refPath": node["refPath"] + "." + p}
await rig("set_pin_value", graph=g, pin=pin(get, "Item"), value='(Type=Control,Name="%s")' % CTRL)
await rig("set_pin_value", graph=g, pin=pin(put, "Item"), value='(Type=Bone,Name="%s")' % BONE)
await rig("connect_pins", graph=g, source_pin=pin(get, "Transform"), target_pin=pin(put, "Value"))
await rig("connect_pins", graph=g, source_pin=pin(ev, "ExecutePin"), target_pin=pin(put, "ExecutePin"))
bp = unreal.load_asset(PATH)
bp.recompile_vm()
unreal.EditorAssetLibrary.save_asset(PATH)
json.dumps({"rig": cr["refPath"], "bones": len(bones), "controls": await rig("get_all_controls"), "begin_existed": bool(begin),
            "control_at": (await rig("get_global_transform", item=ctrl, initial=True))["translation"], "bone_at": xf["translation"],
            "nodes": [n["refPath"].rsplit(".", 1)[-1] for n in await rig("list_nodes", graph=g)],
            "value_from": await rig("get_connected_pins", pin=pin(put, "Value"))})
```

161 bones, the control on its bone, three nodes, `Value` fed by `GetCtrl.Transform`.

- `node_type` takes the RigUnit struct name. Node and pin refs are `<rig>:RigVMModel.<Node>.<Pin>`.
- `set_pin_value` takes struct text: `(Type=Bone,Name="hand_r")`.
- A rig may arrive without the event node: the recipe looks for it first.

### A4. Control Rig track in a Level Sequence, keys and read-back

```python
# recipe: A4
FOLDER, NAME, MESH = "/Game/Cine", "LS_RigKeys", "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
RIG, CTRL, KEYS, FPS, END = "/Game/Characters/Mannequins/Rigs/CR_Mannequin_Body", "spine_03_ctrl", [(0, 0.0), (30, 25.0)], 30, 60
import json
SEQ, SUB, CRS = "SequencerScripting.MovieSceneSequenceExtensions.", "LevelSequenceEditor.LevelSequenceEditorSubsystem.", "ControlRigEditor.ControlRigSequencerEditorLibrary."
ls = await call_tool("LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary.CreateLevelSequence", assetName=NAME, packagePath=FOLDER)
await call_tool(SEQ + "SetDisplayRate", sequence=ls, displayRate={"numerator": FPS, "denominator": 1})
await call_tool(SEQ + "SetPlaybackRange", sequence=ls, startFrame=0, endFrame=END)
actor = await call_tool("EditorToolset.LevelToolset.AddToSceneFromAsset", assetPath=MESH, name="RigKeysActor",
                        xform={"translation": {"x": 0, "y": 0, "z": 100}, "rotation": {"pitch": 0, "yaw": 0, "roll": 0}, "scale3D": {"x": 1, "y": 1, "z": 1}})
await call_tool(SUB + "OpenLevelSequenceAsync", sequence=ls)
await call_tool(SUB + "WaitForEvaluationAsync", timeoutSeconds=10)       # without the waits the keys are lost
binding = (await call_tool(SUB + "AddActors", actors=[actor]))[0]
ref = await call_tool(CRS + "MakeControlRigReference", assetOrClassPath=RIG)
level = await call_tool("EditorToolset.LevelToolset.GetCurrentLevel")
track = await call_tool(CRS + "FindOrCreateControlRigTrackFromReference", levelSequence=ls, inRef=ref, inBinding=binding,
                        world={"refPath": level + "." + level.rsplit("/", 1)[-1]})
await call_tool(SUB + "WaitForEvaluationAsync", timeoutSeconds=10)
rig = (await call_tool(CRS + "FindControlRigTracks", levelSequence=ls, inRef=ref))[0]["controlRig"]
info = {c["controlName"]: c["controlType"] for c in await call_tool(CRS + "GetControlRigControls", controlRig=rig)}
assert CTRL in info, "no control " + CTRL
for frame, yaw in KEYS:
    await call_tool(CRS + "SetLocalControlRigEulerTransform", levelSequence=ls, controlRig=rig, controlName=CTRL, frame={"value": frame},
                    value={"location": {"x": 0, "y": 0, "z": 0}, "rotation": {"pitch": 0, "yaw": yaw, "roll": 0}, "scale": {"x": 1, "y": 1, "z": 1}})
read = {}
for f in (0, 15, 30):
    v = await call_tool(CRS + "GetLocalControlRigEulerTransform", levelSequence=ls, controlRig=rig, controlName=CTRL, frame={"value": f})
    read[f] = round(v["rotation"]["yaw"], 3)
section = (await call_tool("SequencerScripting.MovieSceneTrackExtensions.GetSections", track=track))[0]
stored = json.loads(await call_tool("SequencerScripting.MovieSceneSectionExtensions.GetChannelKeys", section=section, channelName=CTRL + ".Rotation.Z"))
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + NAME)
json.dumps({"sequence": ls, "controls": len(info), "type": info[CTRL], "yaw": read, "stored": [(k["frame"], k["value"]) for k in stored]})
```

148 controls on CR_Mannequin_Body, yaw 0, 12.5 and 25 at frames 0, 15 and 30, two stored keys.

- Wait after `OpenLevelSequenceAsync` and after the track is created. Without the waits the calls
  returned, but the section stored no key and every yaw read 0.
- With the sequence closed, each setter and getter raises "is not the sequence focused in
  Sequencer".
- Rigs are named by a reference on 5.9 (`MakeControlRigReference`, then the calls ending in
  `FromReference`). A wrong path raises "is not a Control Rig asset or Control Rig class".
- `GetControlRigControls` gives each control's type. Match the setter to it:
  `SetLocalControlRigEulerTransform`, `SetLocalControlRigBool`, `SetLocalControlRigFloat`.
- An unknown control, or a setter of the wrong type, raises. So does a control the rig overrides:
  with `spine_fk_ik_switch` on IK, `spine_03_ctrl` raises "is driven by the rig" and stores nothing.
- `CTRL + ".Rotation.Z"` read back through `GetChannelKeys` is the proof that a key is stored.
- Channels are named `<control>.Rotation.Z` (yaw), `.Rotation.Y` (pitch), `.Rotation.X` (roll).
- **Do not trust a bake of these keys without reading it back.** `export_anim_sequence` returned
  true each time. With `global_ctrl`, `body_ctrl` and three more keyed, the root turned the keyed 25
  degrees. With `spine_03_ctrl` keyed alone, `spine_03` turned 0 degrees. A rig made by A3 baked no
  motion on any of 161 bones. Scrubbing or reopening the sequence first changed nothing. The cause
  is not found.

### A6. Two IK Rigs, a retargeter, ground snap, validation

```python
# recipe: A6
SRC, DST = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple", "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple"
FOLDER, CLIP = "/Game/Retarget", "/Game/Characters/Mannequins/Anims/Death/MM_Death_Front_01"
import json
ref = lambda p: {"refPath": p + "." + p.rsplit("/", 1)[-1]}
RT, IK, EV = "IKRigEditor.IKRetargeterToolset.", "IKRigEditor.IKRigToolset.", "IKRigEditor.IKRetargetEvaluationToolset."
rigs = {}
for side, mesh in (("Source", SRC), ("Target", DST)):
    r = await call_tool(IK + "CreateIKRig", inPackagePath=FOLDER, inAssetName="IK_M_" + side)
    await call_tool(IK + "SetSkeletalMesh", iKRig=r, skeletalMesh=ref(mesh))
    ok = await call_tool(IK + "ApplyAutoGeneratedRetargetDefinition", iKRig=r)
    rep = await call_tool(IK + "ApplyAutoFBIKWithReport", iKRig=r)
    rigs[side] = {"ref": r, "auto": ok, "fbik": rep, "chains": len(await call_tool(IK + "GetRetargetChains", iKRig=r)),
                  "root": await call_tool(IK + "GetRetargetRoot", iKRig=r)}
unreal.AssetToolsHelpers.get_asset_tools().create_asset("RTG_M", FOLDER, unreal.IKRetargeter, unreal.IKRetargetFactory())
rtg = ref(FOLDER + "/RTG_M")
for side, mesh in (("Source", SRC), ("Target", DST)):
    await call_tool(RT + "SetIKRig", retargeter=rtg, sourceOrTarget=side, iKRig=rigs[side]["ref"])
    await call_tool(RT + "SetPreviewMesh", retargeter=rtg, sourceOrTarget=side, inPreviewMesh=ref(mesh))
await call_tool(RT + "AddDefaultOps", retargeter=rtg)
await call_tool(RT + "AutoMapChains", retargeter=rtg, autoMapType="Exact", bForceRemap=True)
pose = await call_tool(RT + "CreateRetargetPose", retargeter=rtg, newPoseName="Aligned", sourceOrTarget="Target")
await call_tool(RT + "AutoAlignAllBones", retargeter=rtg, sourceOrTarget="Target", method="ChainToChain")
z0 = await call_tool(RT + "GetRootOffsetInRetargetPose", retargeter=rtg, sourceOrTarget="Target")
await call_tool(RT + "SnapBoneToGround", retargeter=rtg, referenceBone="foot_l", sourceOrTarget="Target")
z1 = await call_tool(RT + "GetRootOffsetInRetargetPose", retargeter=rtg, sourceOrTarget="Target")
n = await call_tool(RT + "GetNumRetargetOps", retargeter=rtg)
ops = [await call_tool(RT + "GetOpName", retargeter=rtg, inOpIndex=i) for i in range(n)]
report = await call_tool(RT + "ValidateRetargeter", retargeter=rtg)
pose60 = await call_tool(EV + "RetargetFrame", retargeter=rtg, sequence=ref(CLIP), frameIndex=20, overrideSetNames=[])
for a in ("IK_M_Source", "IK_M_Target", "RTG_M"):
    await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + a)
json.dumps({"rigs": rigs, "pose": pose, "root_offset": [z0, z1], "ops": ops, "report": report, "pose_keys": str(pose60)[:300]})
```

Both IK Rigs got 29 chains and the pelvis. The default stack is Pelvis Motion, FK Chains, Run IK
Rig, Root Motion, Remap Curves. `ValidateRetargeter` reported ready with no error.

- `SnapBoneToGround` works: a target root offset pushed to 12 cm came back to -0.14 with `foot_l`.
  An unknown bone raises "Bone does not exist". It needs both preview meshes set first.
- No tool creates the retargeter asset: use `IKRetargetFactory` in Python, as above.
- The auto template returns without error and makes no chain on a skeleton it does not know: count
  `GetRetargetChains`, then build chains with `AddRetargetChain` (`ue_anim.biped_chain_plan`).
- `RetargetFrame` and `RetargetFrames` return the retargeted pose without writing an asset: compare
  foot heights there before a batch.
- Batch: `ue_anim.batch_retarget` (it saves the new clips; the engine call does not), or
  `IKRetargetEvaluationToolset.RunBatchRetargetWithResults` [not yet run].

### A7. Read and edit an Animation Blueprint as text

```python
# recipe: A7
SRC, DST = "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed", "/Game/Anims/ABP_Edit"
import json
D = "AnimBlueprintToolset.AnimBlueprintDslToolset."
assert not unreal.EditorAssetLibrary.does_asset_exist(DST), DST + " exists: use a new name"
unreal.EditorAssetLibrary.duplicate_asset(SRC, DST)
r = await call_tool(D + "Read", assetPath=DST, scope="Locomotion")
w = await call_tool(D + "Edit", assetPath=DST, scope="Locomotion", revision=r["revision"],
                    edits=[{"oldString": ":`CrossfadeDuration` 0.3", "newString": ":`CrossfadeDuration` 0.25"}])
r2 = await call_tool(D + "Read", assetPath=DST, scope="Locomotion")
unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(DST))
unreal.EditorAssetLibrary.save_asset(DST)
json.dumps({"edited": "`CrossfadeDuration` 0.25" in r2["dsl"], "revision_changed": r["revision"] != r2["revision"], "chars": len(r2["dsl"])})
```

The whole ABP_Unarmed graph reads as 3,347 characters. The edit moved one transition's crossfade
from 0.3 to 0.25 s, read back in the text, and the Blueprint compiled.

- `scope` names one entry; leave it out for the whole asset. `Docs` gives the language,
  `Schema(assetPath, nodeType)` the pins and properties of a node.
- `Edit` replaces exact text and needs the `revision` of the last `Read`: read again after each
  edit. An old one is refused with `[revision-mismatch]`.
- A property at its default is not in the text: a crossfade of 0.2 s disappears from `Read`.
- `Write` keeps each entry (graph, state machine) you omit. **Inside an entry you write, every node,
  state or transition you leave out is deleted**, and every property you leave out returns to its
  default (engine docs, not run). Start from the text `Read` gave, or use `Edit`.
- `Schema` answered for `MotionMatching`, `BlendStack`, `OffsetRootBone`, `Steering`,
  `OrientationWarping`, `StrideWarping`, `FootPlacement`, `ControlRig` and `Inertialization`. The
  type is the node class without `AnimGraphNode_`: Pose History is `PoseSearchHistoryCollector`.
- Work on a duplicate (the recipe stops when `DST` exists), compile, then scan the log
  (`ue_anim.compile_and_scan`).

## Python beside the tools

- `ue_anim.create_keyed_sequence(path, skeleton, frames, fps, tracks)` writes agent-made clips
  through `AnimationDataController`. Keys of 0, 10 and 20 degrees read back at frames 0, 10 and 20.
- `ue_anim.import_animations(..., sample_rate=30)` on a 24 fps clip of 4.958 s imports nothing and
  raises nothing: "Animation length 4.958 is not compatible with import frame-rate 30 fps" is only
  in the log. `sample_rate=None` keeps the source rate.
- `ue_anim.create_ik_rig` falls back to a chain plan when the template makes 0 chains. 5.9 raises
  "Goal does not exist" for a chain that names a missing goal: call `add_new_goal(goal, bone)`
  first.
- `ue_anim.create_montage`, `ensure_root_motion`, `add_pose_search_tag` (all five kinds),
  `animbp_settings`, `compile_and_scan` and `review_sequence` ran on 5.9.0 too.

## Signatures used above

Optional arguments end in `?`. Ask `describe_tools` for any other tool.

- `EditorToolset.SkeletalMeshToolset`: `GetBoneNames(mesh)`,
  `AddSocket(mesh, socketName, boneName)`,
  `SetSocketTransform(mesh, socketName, translation?, rotation?, scale?)`.
- `IKRigEditor.IKRigToolset`: `CreateIKRig(inPackagePath, inAssetName)`,
  `SetSkeletalMesh(iKRig, skeletalMesh)`, `ApplyAutoGeneratedRetargetDefinition(iKRig)`,
  `GetRetargetChains(iKRig)`,
  `AddRetargetChain(iKRig, chainName, startBoneName, endBoneName, goalName)`,
  `SetRetargetRoot(iKRig, rootBoneName)`.
- `IKRigEditor.IKRetargeterToolset`: `SnapBoneToGround(retargeter, referenceBone, sourceOrTarget)`,
  `AutoMapChains(retargeter, autoMapType, bForceRemap, inOpName?)` with `Exact`, `Fuzzy` or `Clear`,
  `CreateRetargetPose(retargeter, newPoseName, sourceOrTarget)`,
  `AutoAlignAllBones(retargeter, sourceOrTarget, method?)`.
- `ControlRigEditor.ControlRigSequencerEditorLibrary`:
  `FindOrCreateControlRigTrackFromReference(world, levelSequence, inRef, inBinding, bIsLayeredControlRig?)`,
  `SetLocalControlRigEulerTransform(levelSequence, controlRig, controlName, frame, value, timeUnit?, bSetKey?)`,
  `CreateLinkedAnimSequence(binding, packagePath?, assetName?)`, `BakeToControlRigFromReference`
  [not yet run].
- `AnimBlueprintToolset.AnimBlueprintDslToolset`: `Read(assetPath, scope?)`,
  `Edit(assetPath, revision, edits, scope?)`, `Schema(assetPath, nodeType)`, `Docs()`,
  `Write(assetPath, dsl, scope?)`.
