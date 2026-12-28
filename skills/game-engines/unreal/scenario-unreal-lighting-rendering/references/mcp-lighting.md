# Lighting through Epic's Unreal MCP on 5.9

Every recipe ran as written on 5.9.0 (2026-12-28, macOS 27.3, offscreen editor), S5 after the fix
noted in it. On 5.8 the toolsets are named differently: use
[`mcp-lighting-5.8.md`](mcp-lighting-5.8.md) there. How a call looks, references and errors:
scenario-unreal-expert, `references/mcp-toolsets.md` and `references/channels.md`.

**Batch.** Each script below is one
`editor_toolset.toolsets.python_scripting.PythonScriptingTools.execute_python` call:
`{"script": {"content": "<the block>", "language": "Python"}}`, or `ue_mcp.Mcp.python(code)`.
`await call_tool("Toolset.Tool", argument=value)` returns the unwrapped value, takes `unreal`
objects and classes as references, and raises on failure, so `try` catches an expected one. The last
expression is the answer.

## 1. Intent to tool

Short names: LT `EditorToolset.LevelToolset`, AC `EditorToolset.ActorToolset`, OT
`EditorToolset.ObjectToolset`, CS `Engine.ConsoleSubsystem`, SC
`SceneCaptureToolset.SceneCaptureToolset`.

- **New level**: LT `CreateLevel(levelPath, bWorldPartition=false)`, LT `LoadLevel(levelPath)`, LT
  `SaveCurrentLevel()`.
- **Place a light, sky, fog or PPV**: LT `AddToSceneFromClass(actorType, name, xform)`. `xform` is
  `{"translation", "rotation", "scale3D"}`. A new DirectionalLight is 10 lux and Stationary, a
  SkyLight Stationary: S1 sets both Movable. A second SkyAtmosphere is refused
  ("singleton-by-convention"): find the existing one.
- **Light settings**: AC `GetComponents(actor, componentType)`, then OT `SetProperties` on the
  COMPONENT. On the actor the call fails with "no such property on DirectionalLight: 'Intensity'"
  and lists the valid names.
- **Sun direction**: AC `SetActorTransform(actor, rotation)`: pitch 0 is the horizon, -90 overhead,
  -5 a 5 degree sunset.
- **Light color**: OT `SetProperties {"LightColor": {"r","g","b","a"}}`. Values are 0 to 1 and are
  the DISPLAY value, not linear: 0.2 is stored as byte 51, linear 0.033. Bytes (255, 128, 51) clamp
  to white. Read it back.
- **Exposure**: OT `SetProperties` on the PPV: `{"bUnbound": true, "Settings": {...}}`. Partial
  nested JSON merges, and each value needs its `bOverride_*`. Dotted names
  (`"Settings.AutoExposureBias"`) work for reading and writing.
- **Read anything back**: OT `GetProperties(instance, properties)` returns a JSON string.
- **Does a cvar exist, and its value**: CS `GetCVarValue(name)`; an absent name is an error. CS
  `SearchCVars(name)` matches partly, so it is no proof.
- **Set a cvar or run a command**: CS `SetCVarValue(name, value)`, CS `RunConsoleCommand(command)`.
- **Count lights before handover**: LT `FindActors(filter={"actorType": ...})`. Each row has
  `actorPath`, `label`, `class`.
- **Import an equirect sky**: `EditorToolset.TextureToolset.ImportFile`. An `.hdr` becomes a
  TextureCube. The sky light's cubemap properties are locked while Real Time Capture is on (S5).
- **Look at a frame**: SC `Capture` or `CaptureEditorViewport`. Its Lit image has no Lumen bounce
  and its own exposure: a closed room lit by one spot came back black outside the direct light and
  over-exposed on it, with the same picture whether Lumen was on or off. Use it for layout,
  BaseColor, Roughness, collision and the virtual shadow map or MegaLights views (`ListModes` gives
  39 names, with the reason when one is unavailable). Judge light on `ue_review.screenshot`.
- **Frame to measure**: Python `ue_review.screenshot` with `r.BufferVisualizationDumpFrames 1`
  (section 3).

## 2. Recipes

### S1. Outdoor rig with exposure from the sun

```python
# recipe: S1 outdoor rig
import json
SUN_LUX, ELEVATION, YAW, EV100, KELVIN = 120000.0, 5.0, 30.0, 9.69, None   # KELVIN None: white, the atmosphere reddens it
LT, AT, OT = "EditorToolset.LevelToolset.", "EditorToolset.ActorToolset.", "EditorToolset.ObjectToolset."

async def spawn(cls, name, pitch=0.0, yaw=0.0):
    xform = {"translation": {"x": 0, "y": 0, "z": 500}, "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0},
             "scale3D": {"x": 1, "y": 1, "z": 1}}
    return await call_tool(LT + "AddToSceneFromClass", actorType=cls, name=name, xform=xform)

async def comp(actor, cls):
    return (await call_tool(AT + "GetComponents", actor=actor, componentType=cls))[0]

async def put(obj, **values):
    await call_tool(OT + "SetProperties", instance=obj, values=json.dumps(values))

async def get(obj, *names):                             # GetProperties returns a JSON string
    return json.loads(await call_tool(OT + "GetProperties", instance=obj, properties=list(names)))

sun = await spawn(unreal.DirectionalLight, "Sun", -ELEVATION, YAW)
await spawn(unreal.SkyAtmosphere, "SkyAtmosphere")
sky = await spawn(unreal.SkyLight, "SkyLight")
await spawn(unreal.ExponentialHeightFog, "HeightFog")
ppv = await spawn(unreal.PostProcessVolume, "PPV_Global")
sun_c, sky_c = await comp(sun, unreal.DirectionalLightComponent), await comp(sky, unreal.SkyLightComponent)
LIGHT = ("Intensity", "Mobility", "bUseTemperature", "Temperature", "bAtmosphereSunLight", "LightColor")
defaults = await get(sun_c, *LIGHT)
await put(sun_c, Mobility="Movable", Intensity=SUN_LUX, bUseTemperature=KELVIN is not None, Temperature=KELVIN or 6500.0)
await put(sky_c, Mobility="Movable", bRealTimeCapture=True)
await put(ppv, bUnbound=True, Settings={
    "bOverride_AutoExposureMethod": True, "AutoExposureMethod": "AEM_Manual",
    "bOverride_AutoExposureApplyPhysicalCameraExposure": True, "AutoExposureApplyPhysicalCameraExposure": False,
    "bOverride_AutoExposureBias": True, "AutoExposureBias": -EV100})   # manual, no physical camera: EV100 = -bias
BIAS = ("Settings.bOverride_AutoExposureBias", "Settings.AutoExposureBias")
{"sun": sun, "sun_c": sun_c, "sky_c": sky_c, "ppv": ppv, "defaults": defaults, "after": await get(sun_c, *LIGHT),
 "sky_light": await get(sky_c, "Mobility", "bRealTimeCapture", "SourceType"), "exposure": await get(ppv, *BIAS)}
```

### S2. Sun color and position read-back, plus the scene audit

```python
# recipe: S2 color and audit
import json
LT, AT, OT = "EditorToolset.LevelToolset.", "EditorToolset.ActorToolset.", "EditorToolset.ObjectToolset."

async def find(cls):
    return await call_tool(LT + "FindActors", filter={"actorType": cls})

sun = (await find(unreal.DirectionalLight))[0]
await call_tool(AT + "SetActorTransform", actor=sun["actorPath"], rotation={"pitch": -5.0, "yaw": 30.0, "roll": 0})
rotation = (await call_tool(AT + "GetActorTransform", actor=sun["actorPath"]))["rotation"]
sun_c = (await call_tool(AT + "GetComponents", actor=sun["actorPath"], componentType=unreal.DirectionalLightComponent))[0]

async def tint(value):
    await call_tool(OT + "SetProperties", instance=sun_c, values=json.dumps({"LightColor": value}))
    return json.loads(await call_tool(OT + "GetProperties", instance=sun_c, properties=["LightColor"]))["LightColor"]

floats = await tint({"r": 1.0, "g": 0.2, "b": 0.2, "a": 1.0})
bytes_written = await tint({"r": 255, "g": 128, "b": 51, "a": 255})
white = await tint({"r": 1, "g": 1, "b": 1, "a": 1})
counts = {c.__name__: len(await find(c)) for c in (unreal.DirectionalLight, unreal.SkyLight, unreal.SkyAtmosphere,
                                                   unreal.PostProcessVolume, unreal.ExponentialHeightFog)}
{"pitch": rotation["pitch"], "floats": floats, "bytes_written": bytes_written, "white": white, "counts": counts}
```

### S4. Every cvar the plan uses exists

```python
# recipe: S4 cvars exist
NAMES = ["r.MegaLights.Allowed", "r.EyeAdaptation.CachedLightingPreExposure", "r.Shadow.Virtual.Stats.Visible",
         "r.BufferVisualizationDumpFrames", "r.LightCulling.LightAttenuationFalloff", "r.MegaLights.LightAttenuationFalloff",
         "r.MegaLights.Allow", "r.Shadow.Virtual.ShowStats"]
out = {}
for n in NAMES:
    try:
        out[n] = await call_tool("Engine.ConsoleSubsystem.GetCVarValue", name=n)
    except Exception:                                   # "Console variable not found": the exact name is absent
        out[n] = None
out
```

### S5. Generated equirect as the sky light's cubemap

```python
# recipe: S5 generated sky
import json
HDR, ANGLE, SUN_PITCH, SUN_YAW = "/abs/path/sky.hdr", 270.0, -19.86, 269.82
LT, AT, OT = "EditorToolset.LevelToolset.", "EditorToolset.ActorToolset.", "EditorToolset.ObjectToolset."

async def first(cls, component):
    actor = (await call_tool(LT + "FindActors", filter={"actorType": cls}))[0]["actorPath"]
    return actor, (await call_tool(AT + "GetComponents", actor=actor, componentType=component))[0]

tex = (await call_tool("EditorToolset.TextureToolset.ImportFile", folderPath="/Game/Sky", assetName="T_Sky", sourceFile=HDR))[0]
_, sky_c = await first(unreal.SkyLight, unreal.SkyLightComponent)
sun, _ = await first(unreal.DirectionalLight, unreal.DirectionalLightComponent)
# Real Time Capture locks the cubemap properties: turn it off first, in a call of its own
await call_tool(OT + "SetProperties", instance=sky_c, values=json.dumps({"bRealTimeCapture": False}))
await call_tool(OT + "SetProperties", instance=sky_c, values=json.dumps({"SourceType": "SLS_SpecifiedCubemap"}))
await call_tool(OT + "SetProperties", instance=sky_c, values=json.dumps({"Cubemap": tex, "SourceCubemapAngle": ANGLE}))
await call_tool(AT + "SetActorTransform", actor=sun, rotation={"pitch": SUN_PITCH, "yaw": SUN_YAW, "roll": 0})
await call_tool("EditorToolset.AssetToolset.SaveAsset", assetPath="/Game/Sky/T_Sky")
{"class": await call_tool(OT + "GetClass", instance=tex),
 "sky_light": json.loads(await call_tool(OT + "GetProperties", instance=sky_c,
                                         properties=["SourceType", "Cubemap", "SourceCubemapAngle"]))}
```

### S3. Exposure check against the sun, then the measured correction

Host side, before any frame: `ue_light.exposure_check(sun_lux, elevation, pp)` returns problems.
After a capture (section 3) the correction is one call: OT `SetProperties` on the PPV with

```json
{ "Settings": { "bOverride_AutoExposureBias": true, "AutoExposureBias": -10.69 } }
```

## 3. The measurement loop (editor for the frame, host for the numbers)

The meter needs a linear buffer, which no toolset returns, and numpy, which the editor's Python does
not have.

1. Predict: `ev = ue_light.ev100_for_sun(sun_lux, elevation)`. Write it with S1 or S3.
2. Draw: `ue_light.redraw(150)`, then wait for `UE_LIGHT_REDRAWN` in the log. An idle offscreen
   editor does not draw between calls, so Lumen still shows the lighting from before the change.
3. Capture, one call: CS `RunConsoleCommand` for each of `ue_light.VIEW_MODES["buffer_dump"][0]`
   (`r.BufferVisualizationDumpFrames 1`, `r.BufferVisualizationDumpFramesAsHDR 1`), then
   `ue_review.screenshot(path, 960, 540, camera=...)` in `execute_python`. The file lands after the
   call returns, with `<stem>_PreTonemapHDRColor.exr`, `_BaseColor.exr` and a dozen more beside it.
   Next call: the off list.
4. Meter on the host:
   `ue_light.meter_pretonemap(<stem>_PreTonemapHDRColor.exr, ev, {"ground": {"box": [0.3, 0.82, 0.7, 0.97]}})`
   returns cd/m2, lux for a 0.18 surface, and the EV100 that puts it on mid gray. The buffer carries
   the frame's exposure, compensation included: pass the EV100 the frame was rendered at.
5. Correct and capture again. `ue_review.image_checks(png)` must report neither `all_white` nor
   `all_black`.

Measured with this loop on 5.9.0, S1 as written (5 degree sun, EV100 9.69): the 0.18 floor read 278
cd/m2, 4,850 lux, gray-card EV100 10.6. The sun alone gives 2,650 lux there; the sky gives the rest.

## 4. When to use Python or a commandlet instead

- `LightComponent.set_light_color(LinearColor)` when the color is LINEAR. The toolset takes display
  values (see above).
- Whole rigs, lint and view modes: [`../scripts/ue_light.py`](../scripts/ue_light.py) inside
  `execute_python`.
- Material and texture authoring for calibration: scenario-unreal-materials owns the masters.
- Movie Render Graph stills (`ue_light.queue_mrg_still`, not yet run end to end).
- Headless (`-nullrhi`) jobs for settings and lint only: nothing renders there.
