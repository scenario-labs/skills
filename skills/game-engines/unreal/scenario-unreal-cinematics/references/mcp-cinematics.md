# Sequencer through Epic's Unreal MCP on 5.9

Exact calls, read-backs and traps for Level Sequences, cameras, keys, camera cuts and validation.
The recipes ran as written on 5.9.0 (2026-12-28, offscreen editor on Apple silicon). On 5.8 one
`SequencerTools` toolset did all of this under other names: use
[`mcp-cinematics-5.8.md`](mcp-cinematics-5.8.md) there.

How a call looks, references, errors and "running a slow task": scenario-unreal-expert,
`references/mcp-toolsets.md` and `references/channels.md`.

**Batch.** Four or more calls in a row go in one
`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` call
(`ue_mcp.Mcp.python(code)`). `await call_tool("Toolset.Tool", argument=value)` returns the unwrapped
value and raises on failure. The last expression is the answer. Change only the names, poses and
frames of a recipe.

**Renders** have no toolset: Movie Render Graph and the queue are Python (`ue_cine`, section 4).

Epic ships in-editor skills on 5.9 for Sequencer (core, camera, keyframing, bindings) and Movie
Render Graph. Read them with `ToolsetRegistry.AgentSkillToolset` (`ListSkills`, `GetSkills`) when a
task goes past these recipes.

## 1. Which tool for which intent

Short names: **LIB** `LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary`, **SUB**
`LevelSequenceEditor.LevelSequenceEditorSubsystem`, and four toolsets of `SequencerScripting`:
**SEQ** `MovieSceneSequenceExtensions`, **BND** `MovieSceneBindingExtensions`, **TRK**
`MovieSceneTrackExtensions`, **SEC** `MovieSceneSectionExtensions`. SUB has 145 tools (41,000
tokens) and SEC 65 (26,000): call `describe_tools` with the names, never the whole toolset.

- **New sequence, rate, length**: LIB `CreateLevelSequence`; SEQ `SetDisplayRate`,
  `SetPlaybackRange`. The end is exclusive: 0 to 120 is 120 frames.
- **Open, close, focus a shot**: SUB `OpenLevelSequenceAsync`, `CloseLevelSequenceAsync`,
  `FocusLevelSequenceAsync`, `FocusParentSequenceAsync`; LIB `GetCurrentLevelSequence`.
- **Bind a level actor**: SUB `AddActors`, on the open sequence only (R3).
- **Camera with lens tracks and a camera cut**: SUB `CreateCameraBinding(bSpawnable)` (R6).
- **Spawnable**: SUB `AddSpawnableFromClass`, `AddSpawnableFromInstance`, on the open sequence.
- **Tracks and sections**: SEQ `AddTrack`, `GetTracks` (sequence); BND `AddTrack`, `GetTracks`,
  `FindTracksByType`, `RemoveTrack` (binding); TRK `AddSection`, `GetSections`; SEC `SetRange`,
  `SetStartFrameBounded`, `SetEndFrameBounded`, `TrimSection`, `SplitSection`.
- **Keys**: SEC `GetNumericChannels`, then `AddDoubleKey` or `AddFloatKey` by the channel's type;
  `AddBoolKey`, `AddIntegerKey`, `AddStringKey`; `GetChannelKeys`, `EvaluateChannelKeys`,
  `RemoveChannelKeyAtFrame`; defaults with `SetDoubleDefault` and `SetFloatDefault`.
- **Animation on a character**: SUB `AddActors` already gives a skeletal mesh actor an animation
  track and a Control Rig track. Reuse that animation track (BND `GetTracks`), then TRK
  `AddSection`, SEC `SetRange` and `SetSkeletalAnimation(section, animationAssetPath)`.
- **Camera cut**: SEC `SetCameraCutBinding` with the camera's binding proxy; TRK
  `SetCameraCutCanBlend` (R5).
- **What plays**: SUB `SetPlayheadFrameAsync`, `ForceUpdateAsync`, `WaitForEvaluationAsync`,
  `GetBoundObjectsForBinding`; `EditorToolset.ActorToolset.GetActorTransform`.
- **Markers**: SEQ `AddMarkedFrameRangeToSequence`, `GetMarkedFramesFromSequence`,
  `FindMarkedFrameByLabel` (R1).
- **Blend, completion, pre-roll**: SEC `SetBlendType` (`Absolute`), `SetCompletionMode`
  (`RestoreState`), `SetPreRollFrames`.
- **Check a sequence**: `SequenceValidator.SequenceValidatorSubsystem.ValidateSequence` (R5).
- **EDL**: `ExportLevelSequenceEDL(sequence, saveFilename)` of
  `SequencerScriptingEditor.SequencerToolsFunctionLibrary` ran on a master and wrote a `.bat` and an
  `.rv` file beside the `.edl`. `ExportLevelSequenceFCPXML` failed on the same master ("Generic
  error occurred"). FBX export [not yet run]. `ue_cine.edl(plan)` writes an EDL offline.
- **Place and save**: `EditorToolset.LevelToolset.AddToSceneFromClass`,
  `EditorToolset.AssetToolset.SaveAsset`.

## 2. The order for a camera path that plays as keyed

1. Load the level: the sequence binds into the open one.
2. LIB `CreateLevelSequence`, SEQ `SetDisplayRate` and `SetPlaybackRange`.
3. Place a `CineCameraActor` at the start pose. Its location becomes the default of the section that
   step 5 makes.
4. SUB `OpenLevelSequenceAsync`. Without it, step 5 returns `[]` and no error.
5. SUB `AddActors`: one binding, one transform track, one infinite section.
6. BND `GetTracks`, TRK `GetSections`: key **that** section. Never add a second transform track or
   section.
7. Key the first and last frame per channel. For a camera that faces a point, key the rotation every
   few frames from the evaluated locations.
8. Read back what plays: `SetPlayheadFrameAsync`, `ForceUpdateAsync`, `GetActorTransform` at 5 or
   more frames, both ends and the middle. Compare with the intended path, not with the keys.
9. Check that `GetTracks` lists one transform track, then save the sequence and the level. The
   camera is a level actor: without the level save it is gone after a reload.

**Why a second transform track halves the path.** The section from `AddActors` is infinite, absolute
and holds the actor's location. Sequencer blends overlapping absolute sections by weight, so the
result is the average of the keyed section and the unkeyed one. With keys from -1000 to 1000 on an
extra track, the camera played y = -1000, -495.8, 0 at frames 0, 60 and 119. After `RemoveTrack` and
the same keys on the first section it played -1000, 8.4, 1000. The keys read back right in both
cases: only the evaluated transform shows the fault.

## 3. Recipes

### R1. Sequence, rate, range, markers

```python
# recipe: R1
FOLDER, NAME, FPS, LAST = "/Game/Cine/Recipes", "LS_R1", 24, 120
import json
SEQ = "SequencerScripting.MovieSceneSequenceExtensions."
ls = await call_tool("LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary.CreateLevelSequence", assetName=NAME, packagePath=FOLDER)
await call_tool(SEQ + "SetDisplayRate", sequence=ls, displayRate={"numerator": FPS, "denominator": 1})
await call_tool(SEQ + "SetPlaybackRange", sequence=ls, startFrame=0, endFrame=LAST)
await call_tool(SEQ + "AddMarkedFrameRangeToSequence", sequence=ls, startFrame={"value": 60}, endFrame={"value": 61}, label="cut")
await call_tool(SEQ + "AddMarkedFrameRangeToSequence", sequence=ls, startFrame={"value": 72}, endFrame={"value": 96}, label="range")
marks = {u: await call_tool(SEQ + "GetMarkedFramesFromSequence", sequence=ls, timeUnit=u) for u in ("DisplayRate", "TickResolution")}
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=FOLDER + "/" + NAME)
json.dumps({"rate": await call_tool(SEQ + "GetDisplayRate", sequence=ls), "start": await call_tool(SEQ + "GetPlaybackStart", sequence=ls),
            "end": await call_tool(SEQ + "GetPlaybackEnd", sequence=ls), "marks": marks})
```

Read-back: rate 24, 0 to 120, two markers. `timeUnit` chooses the unit of the frames read:
`DisplayRate` gave 60, `TickResolution` gave 60000 (1000 ticks per frame at 24 fps). Frames passed
in are display frames. `SetMarkedFrameInSequence` is deprecated: use `SetMarkedFrameRange`.

### R4. Eased camera move that keeps facing a point

```python
# recipe: R4
import json, math
SEQ, SUB = "SequencerScripting.MovieSceneSequenceExtensions.", "LevelSequenceEditor.LevelSequenceEditorSubsystem."
BND, TRK, SEC = "SequencerScripting.MovieSceneBindingExtensions.", "SequencerScripting.MovieSceneTrackExtensions.", "SequencerScripting.MovieSceneSectionExtensions."
NAME, TARGET = "LS_R4", (800.0, 0.0, 100.0)
START, END, LAST = (0.0, -1000.0, 200.0), (0.0, 1000.0, 200.0), 119
ls = await call_tool("LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary.CreateLevelSequence", assetName=NAME, packagePath="/Game/Cine/Recipes")
await call_tool(SEQ + "SetDisplayRate", sequence=ls, displayRate={"numerator": 24, "denominator": 1})
await call_tool(SEQ + "SetPlaybackRange", sequence=ls, startFrame=0, endFrame=LAST + 1)
cam = await call_tool("EditorToolset.LevelToolset.AddToSceneFromClass", actorType={"refPath": "/Script/CinematicCamera.CineCameraActor"}, name="Cam_" + NAME,
                      xform={"translation": dict(zip("xyz", START)), "rotation": {"pitch": 0, "yaw": 0, "roll": 0}, "scale3D": {"x": 1, "y": 1, "z": 1}})
await call_tool(SUB + "OpenLevelSequenceAsync", sequence=ls)
b = (await call_tool(SUB + "AddActors", actors=[cam]))[0]
sec = (await call_tool(TRK + "GetSections", track=(await call_tool(BND + "GetTracks", inBinding=b))[0]))[0]
chan = {c["channelName"]: c for c in await call_tool(SEC + "GetNumericChannels", section=sec)}

async def key(name, frame, value, interp="SmartAuto"):
    await call_tool(SEC + ("AddDoubleKey" if chan[name]["channelType"] == "Double" else "AddFloatKey"),
                    channel=chan[name], inTime={"value": frame}, newValue=value, inInterpolation=interp)

def aim(p):
    dx, dy, dz = TARGET[0] - p["x"], TARGET[1] - p["y"], TARGET[2] - p["z"]
    return math.degrees(math.atan2(dz, math.hypot(dx, dy))), math.degrees(math.atan2(dy, dx))

for i, axis in enumerate("XYZ"):
    await key("Location." + axis, 0, START[i])
    await key("Location." + axis, LAST, END[i])
path = {a: await call_tool(SEC + "EvaluateChannelKeys", section=sec, channelName="Location." + a.upper(), startFrame=0, endFrame=LAST + 1) for a in "xyz"}
prev = None
for f in list(range(0, LAST, 6)) + [LAST]:
    pitch, yaw = aim({a: path[a][f] for a in "xyz"})
    yaw += 0 if prev is None else 360.0 * round((prev - yaw) / 360.0)
    prev = yaw
    await key("Rotation.Z", f, yaw, "Linear")
    await key("Rotation.Y", f, pitch, "Linear")
rows, worst = [], 0.0
for f in (0, 15, 33, 60, 87, 110, LAST):
    await call_tool(SUB + "SetPlayheadFrameAsync", frame=f)
    await call_tool(SUB + "ForceUpdateAsync")
    x = await call_tool("EditorToolset.ActorToolset.GetActorTransform", actor=cam)
    pitch, yaw = aim(x["translation"])
    err = max(abs((x["rotation"]["yaw"] - yaw + 180) % 360 - 180), abs(x["rotation"]["pitch"] - pitch))
    worst = max(worst, err)
    rows.append([f] + [round(x["translation"][a], 1) for a in "xyz"] + [round(err, 3)])
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath="/Game/Cine/Recipes/" + NAME)
level = await call_tool("EditorToolset.LevelToolset.GetCurrentLevel")
assert level.startswith("/Game/"), "not saved: %s is not a map of this project" % level
await call_tool("EditorToolset.LevelToolset.SaveCurrentLevel")       # the camera is an actor of the open level
ys = [r[2] for r in rows]
assert abs(ys[0] - START[1]) < 1 and abs(ys[-1] - END[1]) < 1 and ys == sorted(set(ys)), "the camera did not travel: %s" % ys
json.dumps({"rows": rows, "worst_deg": round(worst, 3), "tracks": len(await call_tool(BND + "GetTracks", inBinding=b)), "chan": sorted(chan)})
```

A straight dolly from `START` to `END` that eases in and out and keeps `TARGET` in the center.
Played y at frames 0, 15, 33, 60, 87, 110, 119: -1000, -912.7, -623.9, 12.6, 643.9, 967.4, 1000. The
worst aim error was 0.175 degrees. The rotation keys sit every 6 frames: halve the step for a
tighter aim.

`SaveCurrentLevel` writes every unsaved change of the open level. When the level must not change,
use a spawnable camera (R6), which lives in the sequence.

### R5. Camera cut and validation

```python
# recipe: R5
import json
LS, LAST = {"refPath": "/Game/Cine/Recipes/LS_R4.LS_R4"}, 120
SEQ, TRK, SEC = "SequencerScripting.MovieSceneSequenceExtensions.", "SequencerScripting.MovieSceneTrackExtensions.", "SequencerScripting.MovieSceneSectionExtensions."
camera = (await call_tool(SEQ + "GetBindings", sequence=LS))[0]
cut = await call_tool(SEQ + "AddTrack", sequence=LS, trackType={"refPath": "/Script/MovieSceneTracks.MovieSceneCameraCutTrack"})
sec = await call_tool(TRK + "AddSection", track=cut)
await call_tool(SEC + "SetRange", section=sec, startFrame=0, endFrame=LAST)
await call_tool(SEC + "SetCameraCutBinding", section=sec, cameraBinding=camera)
read = await call_tool("EditorToolset.ObjectToolset.GetProperties", instance=sec, properties=["cameraBindingId", "sectionRange"])
found = await call_tool("SequenceValidator.SequenceValidatorSubsystem.ValidateSequence", sequence=LS, ruleNames=[])
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath=LS["refPath"].split(".")[0])
json.dumps({"same_guid": json.loads(read)["cameraBindingId"]["guid"] == camera["bindingId"], "read": read, "validate": found})
```

Uses the sequence of R4. Pass the camera's binding proxy whole, as `GetBindings` or `AddActors`
returned it: `cameraBindingId.guid` then equals its `bindingId`. The bare GUID string is refused
("Unable to import JSON value into property CameraBinding"). On 5.8.3 this call failed and the
binding had to be written as a property.

`ValidateSequence` with an empty `ruleNames` runs the default rules (section alignments, unassigned
bindings, whole section ranges, duplicate keys) and returns the findings: `[]` here. It does not see
a wrong camera path: keep step 8.

### R6. Spawnable camera with keyed lens

```python
# recipe: R6
import json
import unreal
NAME, FRAMES = "LS_R6", 48
POSE = {"Location.X": -400.0, "Location.Y": -500.0, "Location.Z": 160.0, "Rotation.Y": -5.0, "Rotation.Z": 45.0}
LENS = {"CurrentFocalLength": 35.0, "CurrentAperture": 4.0, "ManualFocusDistance": 700.0}
SEQ, SUB = "SequencerScripting.MovieSceneSequenceExtensions.", "LevelSequenceEditor.LevelSequenceEditorSubsystem."
BND, TRK, SEC = "SequencerScripting.MovieSceneBindingExtensions.", "SequencerScripting.MovieSceneTrackExtensions.", "SequencerScripting.MovieSceneSectionExtensions."
ls = await call_tool("LevelSequenceEditor.LevelSequenceEditorBlueprintLibrary.CreateLevelSequence", assetName=NAME, packagePath="/Game/Cine/Recipes")
await call_tool(SEQ + "SetDisplayRate", sequence=ls, displayRate={"numerator": 24, "denominator": 1})
await call_tool(SEQ + "SetPlaybackRange", sequence=ls, startFrame=0, endFrame=FRAMES)
await call_tool(SUB + "OpenLevelSequenceAsync", sequence=ls)
cam = await call_tool(SUB + "CreateCameraBinding", bSpawnable=True)

async def first_section(track):
    return (await call_tool(TRK + "GetSections", track=track))[0]

move = [t for t in await call_tool(BND + "GetTracks", inBinding=cam) if "3DTransform" in t["refPath"]][0]
sec = await first_section(move)
chan = {c["channelName"]: c for c in await call_tool(SEC + "GetNumericChannels", section=sec)}
for name, value in POSE.items():
    await call_tool(SEC + ("AddDoubleKey" if chan[name]["channelType"] == "Double" else "AddFloatKey"),
                    channel=chan[name], inTime={"value": 0}, newValue=value)
component = (await call_tool(BND + "GetChildPossessables", inBinding=cam))[0]
lens = {}
for track in await call_tool(BND + "GetTracks", inBinding=component):
    prop = str(unreal.load_object(None, track["refPath"]).get_property_name())
    s = await first_section(track)
    ch = (await call_tool(SEC + "GetNumericChannels", section=s))[0]
    await call_tool(SEC + "AddFloatKey", channel=ch, inTime={"value": 0}, newValue=LENS[prop])
    lens[prop] = json.loads(await call_tool(SEC + "GetChannelKeys", section=s, channelName=ch["channelName"]))[0]["value"]
await call_tool(SUB + "SetPlayheadFrameAsync", frame=0)
await call_tool(SUB + "ForceUpdateAsync")
actor = (await call_tool(SUB + "GetBoundObjectsForBinding", binding=cam))[0]
pose = await call_tool("EditorToolset.ActorToolset.GetActorTransform", actor=actor)
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath="/Game/Cine/Recipes/" + NAME)
json.dumps({"lens": lens, "pose": pose, "tracks": len(await call_tool(SEQ + "GetTracks", sequence=ls))})
```

`CreateCameraBinding` makes the spawnable camera, a component child with tracks for
`CurrentFocalLength`, `CurrentAperture` and `ManualFocusDistance`, and a camera cut over the
playback range. Its transform section starts with zeroed defaults that override the spawn pose: key
the transform. Set the playback range before the call: here the cut covered it.

## 4. Renders (Python, in the editor)

Run these in one `execute_python` script or a toolkit job, in an offscreen editor.

- **Author**: `ue_cine.create_render_graph(path, width, height, output_dir, formats)`.
- **Audit**: `ue_cine.audit_render_settings(normalize_graph_snapshot(graph_snapshot(graph)))`.
- **Queue and render**: `ue_cine.queue_render_jobs(specs)`, then `start_render()`, and poll
  `render_status()` on later calls. Six frames of one shot at 1280 x 536 wrote 6 EXR (half, PIZ) and
  6 PNG.
- **Command line**: `ue_cine.mrq_command_line` with a sequence and a graph. It ran in 12 s, starting
  the engine included (`-RenderOffscreen` added). 5.9 also takes the `.utxt` manifest that
  `MoviePipelineEditorLibrary.save_queue_to_manifest_file(queue)` writes to
  `Saved/MovieRenderPipeline/QueueManifest.utxt`: pass `MovieRenderPipeline/QueueManifest.utxt`,
  relative to `Saved` (6 EXR and 6 PNG). A copy outside the project was not found, and the process
  still exited 0.

Property names that changed or trap on 5.9:

- **Success is not proof.** A job reported `success: true` and wrote no file: its playback range had
  zero length. Exit code 0 means the same on the command line. Count the files.
- **Custom range**: `custom_playback_range_start` and `_end` hold `type`
  (`MovieGraphSequenceRangeType.CUSTOM`) and `value`. Set both before their `override_` flags: a
  flag on an untouched bound gave the zero-length range above.
- **Console variables**: one `MovieGraphSetCVarValueNode` holds the list. Call
  `set_console_variable_int`, `_float`, `_bool` or `_string(name, value)`. An unknown name only logs
  a warning.
- **Execute Script node**: `editor_only_script` takes `unreal.SoftClassPath` of the Python class;
  `script` and `mode` are deprecated. Import the module in the project's `init_unreal.py` and take
  the class from the copy in `Content/Python` (`/Game/Python/<module>_PY.<Class>`). A class loaded
  from another folder is named `/Engine/PythonTypes.<Class>_0x...`: a new process logs "Failed to
  find object" and renders without the callback.
- **Every property** also needs its `override_<name>` flag set to true.
- **Edges**: `add_labeled_edge(from, label, to, label)` returns false when a pin is missing.
  `graph.get_graph_topology()` prints the whole graph as text: read it before a long render.
- **Variables**: `add_variable(name)`, `node.promote_property_to_pin("TemporalSampleCount")`
  (PascalCase), a `MovieGraphVariableNode`, then the edge. Per-job values are in
  `job.get_or_create_variable_overrides(graph)`.

## 5. Traps (run on 5.9.0)

- `AddActors`, `CreateCameraBinding` and the spawnable tools act on the sequence open in Sequencer.
  With none open, `AddActors` returned `[]` and the subsystem's add-spawnable call (from Python) an
  empty binding, both without an error.
- One transform track per binding (section 2).
- `GetChannelKeys` returns JSON text: parse it. `GetProperties` too.
- Channel names over MCP are `Location.X` to `Scale.Z`; `Rotation.X` is roll, `.Y` pitch, `.Z` yaw.
  A float track has one channel named `None`. Python adds an index: `Location.X_0`.
- `AddDoubleKey` on a float channel is the wrong call: read `channelType` first.
- `SmartAuto` and `Auto` keys read back as `cubic`, `Linear` as `linear`. `Constant` read back as
  `constant` on a transform channel, but as `cubic` on a lens channel: read the keys when the
  interpolation matters.
- `ObjectToolset.GetProperties` cannot read the property name of a float track. In Python,
  `unreal.load_object(None, refPath).get_property_name()` can.
- A property track refuses a change to another property type [5.9 source, not run].
- Undo no longer re-evaluates the sequence [5.9 release notes]: call `ForceUpdateAsync` after one.
- Guessed names that fail: `add_camera`, `add_actor`, `place_actor`, `add_key`, `set_key`,
  `get_level_info`. The 5.8 `SequencerTools` toolset is gone.

## 6. Shapes

- Reference: `{"refPath": "/Game/Cine/LS_Shot.LS_Shot"}`; for a level actor, the path that the
  placing tool returned.
- Rate `{"numerator": 24, "denominator": 1}`; frame number `{"value": 60}`; class
  `{"refPath": "/Script/MovieSceneTracks.MovieScene3DTransformTrack"}`.
- Binding proxy `{"bindingId": "<guid>", "sequence": {"refPath": "..."}}`: pass it whole.
- Channel
  `{"section": {...}, "channelType": "Double", "channelIndex": 0, "channelName": "Location.X"}`:
  pass it whole to the key tools.
- Transform `{"translation": {...}, "rotation": {"pitch", "yaw", "roll"}, "scale3D": {...}}`. On 5.8
  the keys were `location` and `scale`.
- Interpolation: `SmartAuto`, `Auto`, `Linear`, `Constant`.
