# Procedures (Editor Python and ue_light, full code)

Status (2026-12-28): the blocks ran in an offscreen 5.9.0 editor (macOS 27.3, Apple silicon) on a
small street and bar scene, except where a block's status line says otherwise. The same code ran on
5.8.3. Frame analysis (`frame_report`, `meter_pretonemap`, `albedo_check`, `red_fraction`) runs on
the host: the editor's Python has no numpy. `# soft-block` marks a block whose result depends on
something the test scene did not have.

Context the blocks assume (define it first): `OUT` an output folder; `CAMS` bookmark camera labels
(`CAM_Street`, `CAM_BarWide`, `CAM_Counter`); `PENDANTS` list of `(label, location)` of pendant
fixture meshes; `CANDLES`, `SHELF` (min, max of the back-bar shelf), `SIGN_FACE` (min, max of the
neon sign face), `WINDOW` (min, max of the window opening, inward `+X`), `ROOM_DEPTH` cm;
`MEGALIGHTS` bool (project setting, read in P0); `NEW_PROJECT` bool; `SKY_LUMINANCE` cd/m2 measured
in P11 (placeholder until then); `R` is scenario-unreal-expert's `ue_review`. **Screenshots are
latent.** The frame renders after the call returns, with the state the call left:

- a call that turns a view or the buffer dumps on, shoots and turns them off captures the plain lit
  frame and writes no dump (run on 5.9.0), and a loop of twelve shots in one call wrote one PNG;
- so each capture is two calls below: view on and shoot, then, once the file exists, view off;
- a view left on overlays every later frame.

**An idle offscreen editor does not draw between calls**, so Lumen keeps the lighting from before
the last change. Run on 5.9.0: one interior read mean luma 0.44 right after a sun change and 0.06
after 150 drawn frames, stable from there. After any light, sun, camera or exposure change, call
`L.redraw(150)`, wait about 5 s for `UE_LIGHT_REDRAWN` in the log, and shoot in the next call. Each
redraw writes its own line, so wait for a new one. Shaded walls outdoors settle later: one still
read 0.4 stop low after about 350 frames, and view B was still patchy (5.9.0). There, meter the
shade twice and shoot once two readings agree within 0.1 stop. A block below that ends with
`L.redraw` is one call, and the block after it is the next.

## P0. Probe the engine and the project before planning

Why: names and defaults move between versions and projects; the Mac clears the M2+ bars (Nanite, VSM
Beta; Lumen HWRT, MegaLights Experimental) and macOS 26.4 for the path tracer (deltas file, "This
Mac"). Converted projects keep old renderer settings (deltas file, Lighting).

```python
# test: P0_probe
# status: run on 5.9.0 and 5.8.3
import json, os
import unreal
import ue_light as L

facts = L.probe()                                   # classes, enums, property names, cvar values; changes nothing
with open(os.path.join(OUT, "probe_lighting.json"), "w") as f:
    json.dump(facts, f, indent=1, default=str)
ini = os.path.join(unreal.Paths.project_config_dir(), "DefaultEngine.ini")
settings = L.render_settings_report(open(ini, encoding="utf-8").read(), wants=("lumen", "vsm", "megalights", "path_tracer", "extended_range"))
for x in settings["findings"]:
    print(x["status"], x["id"], x["message"])
bad_pp = [k for k, ok in facts["pp_fields"].items() if not ok] if isinstance(facts["pp_fields"], dict) else facts["pp_fields"]
print("engine", facts["engine"], "| PostProcessSettings names to fix:", bad_pp)
ml = facts["cvars"].get("r.MegaLights.EnableForProject")     # a string means the cvar name is wrong: keep the value set above
MEGALIGHTS = bool(ml) if isinstance(ml, (int, float, bool)) else MEGALIGHTS
```

## P1. Project rendering settings (text edit, then restart)

Why: Lumen GI and reflections, VSM, distance fields for software Lumen, Support Hardware Ray Tracing
for MegaLights, the path tracer and hit lighting (MegaLights doc; path tracer doc; Lumen doc).
Extended luminance range only at project start: switching later breaks every exposure setup
(exposure doc). Version before overwrite (project rule).

```python
# test: P1_project_settings
# status: run on 5.9.0 and 5.8.3
import shutil, time
wanted = {"r.DynamicGlobalIlluminationMethod": "1", "r.ReflectionMethod": "1", "r.Shadow.Virtual.Enable": "1",
          "r.GenerateMeshDistanceFields": "True", "r.RayTracing": "True", "r.Lumen.HardwareRayTracing": "True",
          "r.MegaLights.EnableForProject": "True", "r.PathTracing": "True", "r.SkinCache.CompileShaders": "True"}
if NEW_PROJECT:
    wanted["r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange"] = "True"
backup = ini + ".v" + time.strftime("%Y%m%d_%H%M%S")      # never overwrite without a copy
shutil.copy2(ini, backup)
with open(ini, encoding="utf-8") as f:
    new_text = L.ini_patch(f.read(), wanted)
with open(ini, "w", encoding="utf-8") as f:
    f.write(new_text)
print("backup", backup, "; restart the editor, then re-run P0 and read the log for RHI, ray tracing and MegaLights status")
```

## P2. Calibrate the camera (and place the chrome ball) before any light

Why: auto exposure "childproofs" Unreal, a 10 lux and a 100,000 lux sun look the same; Exposure
Compensation 0 and Min/Max EV100 clamped to the conditions the player walks between (Gobey
nlbJwMoj1Dg [00:02:38] [00:11:40] [00:12:14]). Local Exposure is always set up with Lumen GI; Film
settings live only in this project-wide PPV (exposure doc). Viewport exposure must be on Game
Settings or screenshots bypass the PPV (Gobey [00:21:56]). The chrome and gray balls go in first, at
the subject: the chrome ball shows what the environment reflects before any light exists (Faucher
BGoaPyfZlYg [00:01:34]); the chart checks albedo (Gobey [00:07:30]). Low/High Percent stay inside
the doc's 70 to 80 and 80 to 95, Speed Up above Speed Down (3 and 1 on Gobey's frame [00:21:52]).

```python
# test: P2_exposure_first
# status: run on 5.9.0 and 5.8.3
probe_actor = L.spawn_calibrator(PENDANTS[0][1][:2] + (100.0,))   # chrome + gray balls at the subject, before any light
ppv = L.get_or_spawn_ppv("PPV_Global", unbound=True, priority=0.0)
gameplay = L.exposure_plan("gameplay", ("interior", "blue_hour"))       # EV100 4 to 6.5, comp 0; other sun heights: P3
changes = L.apply_exposure(ppv, gameplay)
changes += L.apply_look(ppv, L.look_values(dark_interior=False, lumen_gi=True))
print([c[0] for c in changes])
# HDR (Eye Adaptation) meter: L.VIEW_MODES["hdr"][0] on, one screenshot per bookmark, each in its own call,
# then L.VIEW_MODES["hdr"][1] off.
for cmd in L.VIEW_MODES["hdr"][1]:
    L.console(cmd)
```

## P3. Physically based dusk exterior

Why: Sky Atmosphere with a real sun lets the atmosphere make the sky (Epic sky doc: 120,000 lux,
0.545 degrees); the strong directional stays on deferred plus VSM, out of MegaLights (MegaLights
doc, Directional Lights); height fog inscattering black when the atmosphere drives the fog,
volumetric fog on (sky doc; Faucher 1LfiYtKDsac [00:11:12]). Scattering Distribution follows the key
camera's angle to the light: near 0.9 looking into it, near 0 for shafts seen from the side (Faucher
[00:16:06]; sky doc, Common Questions); pass `key_to_light` when the brightest source is a street
lamp, not the sun. Steady street lamps take Volumetric Scattering Intensity above 1 for halos in the
haze (Faucher [00:13:23]; 0GYyHDuaPcg [00:12:51]); flickering ones stay at 0.

**Late afternoon or low sun:** pass `"late_afternoon"` (sun at 20 degrees) or `"low_sun"` (8
degrees) instead of `"blue_hour"`. Then replace P2's bracket:
`L.apply_exposure(ppv, rig["exposure"])` for a fixed view, or
`L.exposure_plan("gameplay", ("interior", rig["condition"]))` when the player also walks indoors.

- Keep the sun's Intensity at 120,000 lux. With a Sky Atmosphere it is the sunlight above the
  atmosphere, which dims and tints what reaches the ground (Directional Lights doc, Atmosphere Sun
  Light). Typing a ground value there dims the sun twice.
- Starting points [added], metered on 5.9.0 in this rig: default atmosphere, no clouds, open ground
  of 0.18 gray. Buildings and clouds shift them, so confirm on the HDR view.
- Lux is sun plus sky. The sun alone gave 26,100 on the ground and 76,400 facing it at 20 degrees,
  6,200 and 45,000 at 8 degrees.

| Condition        | Sun elevation | Lux, level ground | Lux, facing the sun | `ev100` | Ground to sunlit wall |
| ---------------- | ------------- | ----------------- | ------------------- | ------- | --------------------- |
| `late_afternoon` | 20 degrees    | about 32,000      | about 84,000        | 13      | 13 to 14.7            |
| `low_sun`        | 8 degrees     | about 11,700      | about 52,000        | 12      | 11 to 14              |

- Expose toward the top of the range when a sunlit wall is the subject, toward the bottom for the
  ground. The ground figures are for sunlit ground, and a low sun leaves most of a courtyard in
  shade.
- A still needs a daylight shutter and aperture, not P13's interior ones:
  `L.camera_for_ev100(14.5, shutter_s=1/500, aperture=8.0)` gives about ISO 140.
- `sun_elevation=` sets another angle. Then take the EV100 from the HDR view.

Far planes (B11) take their haze from height fog density and falloff. Volumetric fog ends at its
View Distance: read `volumetric_fog_distance` (cm) on the scene's fog component before blaming
either one [added].

Seen on 5.9.0 on a flat 4 km ground, cause not studied:

- The rig's fog drew a dark band at the horizon under a clear sky. Hiding the fog removed it.
- A polished metal ball reflected black ground. `r.Lumen.Reflections.ScreenTraces 0` corrected it.

```python
# test: P3_exterior_rig
# status: run on 5.9.0 ("blue_hour", "late_afternoon", "low_sun") and 5.8.3 ("blue_hour")
street_cam = next(a for a in L.level_actors() if a.get_actor_label() == "CAM_Street")
r = street_cam.get_actor_rotation()
rig = L.exterior_rig_plan("blue_hour", moon=False, sun_azimuth=225.0, volumetric_fog=True, atmosphere_drives_fog=True,
                          key_camera_forward=L.forward_from_rotator({"pitch": r.pitch, "yaw": r.yaw}))
made = L.build_exterior_rig(rig)          # reuses actors with the same labels, never deletes
print(sorted(made), rig["lights"][0]["rotation"], "scattering", rig["fog"]["volumetric_fog_scattering_distribution"],
      rig["fog"].get("needs_project_setting"))
```

## P3b. Meter the sun: predicted EV100, one capture, measured luminance

Why: test agents set a sunset sun and an exposure that did not match it (a 100,000 lux sun with a
manual EV100 near 10 and a large compensation gave a white frame) and never looked at a frame. The
loop: predict EV100 from the sun's lux and elevation with the measured transmittance
(`ev100_for_sun`), lint the exposure against it (`exposure_check`), render one frame at a known
manual EV100 with the buffer dumps on, read the ground's luminance from
`<shot>_PreTonemapHDRColor.exr` on the host (`meter_pretonemap`, calibrated with an emissive card),
and correct by the difference. The prediction is sun only: with the sky, open ground metered 0.3
stop above it at 20 degrees, 1.1 stops at 8 and 1.9 at 6 (5.9.0). The meter PPV is separate and
switched off afterwards so the gameplay PPV keeps its own exposure. Sun color at sunset: a
SkyAtmosphere already reddens a low sun (ground color at 5 degrees measured (0.24, 0.10, 0.026)), so
leave Use Temperature off by default. Only when the brief asks for a warmer light than that frame
shows, turn it on at 5,500 K and stop at 4,500 K. Read the color back after setting it
(`set_light_physical` uses `set_light_color`, the only write that converts linear to the stored
FColor).

```python
# test: P3b_meter_sun
# status: run on 5.9.0 and 5.8.3 (the meter itself is a host step)
sun = next(a for a in L.level_actors() if a.get_actor_label() == "Sun")
sun_c = sun.get_component_by_class(unreal.DirectionalLightComponent)
sun_lux = float(sun_c.get_editor_property("intensity"))
elevation = -float(sun.get_actor_rotation().pitch)                 # pitch -35 is elevation 35
if elevation > 0.5:
    ev_pred = L.ev100_for_sun(sun_lux, elevation)                    # 120,000 lux: 14.4 at 45 degrees, 9.7 at 5
    print("sun %.0f lux at %.1f deg: ground %.0f lux, EV100 %.2f" % (sun_lux, elevation, L.ground_lux_from_sun(sun_lux, elevation), ev_pred))
    as_set = next((p for p in L.collect_ppvs() if p["unbound"] and p["label"] != "PPV_Meter"), {"values": {}})   # the gameplay PPV as set
    print("exposure lint:", L.exposure_check(sun_lux, elevation, as_set["values"]))
else:
    ev_pred = gameplay["max_ev100"]                                  # sun under the horizon: start from P2's plan, the meter decides
    print("sun below the horizon (%.1f deg): metering from the plan's EV100 %.1f" % (elevation, ev_pred))
meter_ppv = L.get_or_spawn_ppv("PPV_Meter", unbound=True, priority=10.0)
meter_ppv.set_editor_property("enabled", True)
L.set_pp(meter_ppv, L.exposure_settings_for_ev100(ev_pred, "manual"))
L.redraw(150)
```

```python
# test: P3b2_meter_shot
# status: run on 5.9.0
for c in L.VIEW_MODES["buffer_dump"][0]:            # next call, once the log has a new UE_LIGHT_REDRAWN
    L.console(c)
meter_shot = os.path.join(OUT, "meter_sun.png")
R.screenshot(meter_shot, 960, 540)
```

```python
# test: P3c_meter_off
# status: run on 5.9.0 and 5.8.3 (the meter itself is a host step)
for c in L.VIEW_MODES["buffer_dump"][1]:
    L.console(c)
meter_ppv.set_editor_property("enabled", False)
pre = L.buffer_dump_paths(meter_shot)["PreTonemapHDRColor"]
print("dump written:", os.path.exists(pre))
print("host step (numpy): L.meter_pretonemap(%r, %.2f, {'ground': {'box': [0.3, 0.8, 0.7, 0.95]}})" % (pre, ev_pred))
```

Then set the gameplay exposure from the measured value, not the predicted one, and capture again:
the gray card should sit within half a stop of mid gray and `image_checks` should report no
`all_white` or `all_black`.

## P4. Practicals from the fixture table

Why: real lumens and temperatures (Gobey chart: candle 12 lm at 1,900 K, decorative 300 lm, interior
1,000 lm; Argyriou street lamps 2,500 to 10,000 lm); think in fixtures, so mostly spotlights
(Argyriou [00:19:37]); every light has a visible fixture and a source shaped like it: Source Radius
about the bulb, Source Length for a tube, Source Width and Height for a panel (Faucher 0GYyHDuaPcg
[00:15:14] [00:15:47]; `light_lint` checks both halves: `fixture_missing`, `source_shape`,
`source_point`); tight attenuation (Argyriou [00:26:32]); merge a row of shelf lights into one rect
(MegaLights doc). The radius is the smaller of the 6-stops-under rule and the room depth [added].
Glossy surfaces under these lights (bar top, bottles, wet street) need a direct light they can
reflect: Lumen indirect gives them little specular (Faucher [00:10:28]); `frame_report` role
`glossy` checks it.

```python
# test: P4_practicals
# status: run on 5.9.0 and 5.8.3
EV_INTERIOR = 4.0
spawned = []
for label, loc in PENDANTS:
    cd = L.lumens_to_candela(600, "spot", 60.0)
    radius = min(L.tight_attenuation_radius(cd, EV_INTERIOR), ROOM_DEPTH)
    spawned.append(L.spawn_light("spot", (loc[0], loc[1], loc[2] - 15), L.aim_rotator(loc, (loc[0], loc[1], 0)), label="L_" + label,
                                 tags=["fixture:pendant", "room:bar", "role:practical"], intensity=600, units="lumens", kelvin=2700,
                                 outer_cone_angle=60.0, source_radius=3.0, attenuation_radius=radius, max_draw_distance=3000.0,
                                 cast_shadows=True))
for label, loc in CANDLES:
    spawned.append(L.spawn_light("point", loc, label="L_" + label, tags=["fixture:candle", "room:bar", "role:practical"],
                                 intensity=12, units="lumens", kelvin=1900, source_radius=1.0, attenuation_radius=150.0,
                                 max_draw_distance=1500.0, cast_shadows=False))
smin, smax = SHELF
center = ((smin[0] + smax[0]) / 2, smin[1] - 5, (smin[2] + smax[2]) / 2)
spawned.append(L.spawn_light("rect", center, L.aim_rotator(center, (center[0], center[1] - 100, center[2])), label="L_BackBar",
                             tags=["fixture:decorative", "room:bar", "role:practical"], intensity=300, units="lumens", kelvin=2700,
                             source_width=smax[0] - smin[0], source_height=20.0, barn_door_angle=45.0, attenuation_radius=300.0,
                             max_draw_distance=2500.0, cast_shadows=MEGALIGHTS))
print(len(spawned), "practicals")
```

## P5. Neon signs and the window opening

Why: emissive is the look, a real light does the lighting; small bright emissive is noisy and
screen-space, and 5.6 clamps it harder (`r.Lumen.ScreenProbeGather.MaxRayIntensity` 10) (Faucher
1e6oOiKh91U [00:12:30]; Gobey Q&A [00:37:33]; Lumen doc; deltas file). The light sits in front of
the sign, not inside it (MegaLights doc). Set the emissive only after exposure (Gobey [00:02:38]); a
flickering sign gets no volumetric scattering (sky doc). A small bright opening needs a rect sized
to it (Faucher 0GYyHDuaPcg [00:06:18]).

```python
# test: P5_neon_and_opening
# status: run on 5.9.0 and 5.8.3 (light_color is an FColor: ue_light writes it with set_light_color)
tube_L = L.emissive_for_stops(EV_INTERIOR, stops=4.0)          # cd/m2, 4 stops over mid gray at EV100 4 [added default]
sign = L.neon_sign_light(SIGN_FACE[0], SIGN_FACE[1], outward="+X", tube_length_cm=420, tube_diameter_cm=1.5,
                         tube_luminance=tube_L, color=(1.0, 0.1, 0.6), ev100=EV_INTERIOR)
L.spawn_light("rect", sign["location"], sign["rotation"], label="L_Neon_Open", tags=sign["tags"] + ["room:bar", "flicker"],
              intensity=sign["intensity"], units="candelas", color=sign["light_color"], source_width=sign["source_width"],
              source_height=sign["source_height"], attenuation_radius=sign["attenuation_radius"],
              volumetric_scattering_intensity=0.0, cast_shadows=MEGALIGHTS, max_draw_distance=3000.0)
win = L.opening_rect_light(WINDOW[0], WINDOW[1], inward="+X", room_depth_cm=ROOM_DEPTH, sky_luminance=SKY_LUMINANCE)
L.spawn_light("rect", win["location"], win["rotation"], label="L_Window_Sky", tags=win["tags"] + ["room:bar"],
              intensity=win["intensity"], units=win["intensity_units"], color=win["light_color"], source_width=win["source_width"],
              source_height=win["source_height"], barn_door_angle=88.0, barn_door_length=20.0,
              attenuation_radius=win["attenuation_radius"], max_draw_distance=4000.0)
print("neon", round(sign["intensity"], 2), "cd; window", win["intensity"], "cd; tube emissive", round(tube_L, 1))
```

Emissive by renderer (`emissive_strategy`): in real time a small emissive mesh is culled from the
Lumen Scene, so the sign mesh gets Emissive Light Source (Lumen doc, troubleshooting); an optional
Lumen-only boost of 5 to 10 times the visible value through a Ray Tracing Quality Switch master adds
bounce without blow-out (Campbell BKaAzhMHJZ0 [00:14:09]; Avowed quoted about 1 visible against 5 to
10 in the Lumen scene, read here as a ratio [added]), listed in `cheat_inventory`; fill lights are
the fallback when it stays noisy or lacks specular [00:14:42]. The path tracer ignores the Ray
Tracing Quality Switch (it takes the Normal input), so the boost does not exist in the still, and
the tube plus its rect light double count there (P13).

```python
# test: P5b_neon_emissive
# soft-block: the material instance and its parameter names come from scenario-unreal-materials; emissive_light_source is a mesh component flag
# status: run on 5.9.0 and 5.8.3
strategy = L.emissive_strategy("gameplay", small=True, lumen=True, path_traced_still=True)
L.set_mi_scalar("/Game/Materials/MI_Neon_Pink", "EmissiveIntensity", tube_L)              # visible value, after exposure
if strategy["emissive_light_source"]:
    L.set_emissive_light_source("SM_Neon_Sign")
if strategy["lumen_boost"]:                                                                # only with the switch master
    L.set_mi_scalar("/Game/Materials/MI_Neon_Pink", "LumenEmissiveScale", strategy["lumen_boost"][0])
print(strategy["why"])
```

## P6. Light lint, safe fixes only

Why: the MegaLights noise and cost causes are content (hidden lights, huge bounds, clusters, a sun
indoors: SIGGRAPH [00:10:37] [00:16:40]; MegaLights doc); Argyriou's audit list (max draw distance,
one shadowed dynamic light per room without MegaLights, Static lights ignored by Lumen, indirect
intensity cheats); the fixture rule with source shapes (Faucher 0GYyHDuaPcg [00:15:14] [00:15:47]);
local lights on VSM under gameplay, where every character moving through the light invalidates its
pages, so ray-traced shadows (the MegaLights default) scale better and give free penumbras (Campbell
BKaAzhMHJZ0 [00:26:25] [00:31:42]): keep VSM only with a written `vsm_reason:` tag (dense alpha
foliage, content ray tracing cannot represent); still-only cheat lights left active in the gameplay
level. Only mechanical fixes are automatic; the rest goes in the report.

```python
# test: P6_light_lint
# status: run on 5.9.0 and 5.8.3
lights = L.collect_lights()
rooms = L.collect_rooms("room")
ctx = {"profile": "gameplay", "lumen": True, "megalights": MEGALIGHTS, "megalights_directional": False,
       "has_interiors": True, "rooms": rooms, "ev100": EV_INTERIOR}
findings = L.light_lint(lights, ctx)
fixed = []
for x in findings:
    if x["id"] in ("max_draw_distance", "volumetric_trails"):
        actor = next(a for a in L.level_actors() if a.get_actor_label() == x["subject"])
        comp = actor.get_component_by_class(unreal.LightComponent)
        if x["id"] == "max_draw_distance":
            comp.set_editor_property("max_draw_distance", 3000.0)
        else:
            comp.set_editor_property("volumetric_scattering_intensity", 0.0)
        fixed.append((x["id"], x["subject"]))
with open(os.path.join(OUT, "light_lint.json"), "w") as f:
    json.dump(findings, f, indent=1, default=str)
print(len(findings), "findings, fixed:", fixed)
```

## P7. Representation views: is the renderer seeing my scene?

Why: most artifacts are proxy mismatches, so compare a representation view with the lit view from
the same camera: Lumen Scene and Surface Cache (black = screen traces only, pink = no cards), mesh
distance fields for software Lumen (Faucher 1e6oOiKh91U [00:07:21] [00:14:40]; Lumen doc). The
chrome and gray probes placed in P2 show what the environment reflects (Faucher BGoaPyfZlYg
[00:01:34]); `spawn_calibrator` reuses them. Pink on a room shell usually means one mesh holds the
whole room: split walls, floors and ceilings (Faucher [00:06:09] [00:06:42]) or raise Max Lumen Mesh
Cards from 12 in the mesh Build Settings (Lumen doc, Surface Cache); `room_shell_lint` finds them
(P7b).

```python
# test: P7_lumen_views
# status: run on 5.9.0; frames of all the views looked at
probe_actor = L.spawn_calibrator(PENDANTS[0][1][:2] + (100.0,))
steps = L.capture_plan(CAMS, ("lit", "lumen_overview", "lumen_cards", "mesh_distance_fields"), OUT, "lumen")
STEP = 0                                            # send this block and the next two once per step (0, 1, 2, ...)
step = steps[STEP]
L.view_from(step["camera"])
L.redraw(150)
```

```python
# test: P7_view_shot
# status: run on 5.9.0; frames of all the views looked at
for c in step["enable"]:                            # next call, once the log has a new UE_LIGHT_REDRAWN
    L.console(c)
R.screenshot(step["file"], 1920, 1080)
print("step %d/%d %s %s, view known to change the frame: %s" % (STEP + 1, len(steps), step["camera"], step["mode"], step["changed_frame"]))
```

```python
# test: P7a_view_off
# status: run on 5.9.0; frames of all the views looked at
for c in step["disable"]:
    L.console(c)                                    # once the file has landed
```

```python
# test: P7b_room_shells
# status: run on 5.9.0 and 5.8.3
shells = L.room_shell_lint(L.collect_mesh_bounds(), L.collect_rooms("room"))
for x in shells:
    print(x["status"], x["subject"], "->", x["fix"])      # a content fix: hand to scenario-unreal-world-building
```

## P8. MegaLights: noise is stolen samples

Why: hidden lights take up to 20 percent of samples (50 after failed reprojection), a directional up
to 50; quality is per-pixel light complexity (SIGGRAPH [00:10:37] [00:16:40] [00:48:40]). Light
Complexity names the thieves; the mismatch view with screen traces off shows proxy shadows
(MegaLights doc).

```python
# test: P8_megalights
# status: run on 5.9.0
L.view_from("CAM_BarWide")
L.redraw(150)
```

```python
# test: P8_complexity_shot
# status: run on 5.9.0
for c in L.VIEW_MODES["megalights_complexity"][0]:   # next call, once the log has a new UE_LIGHT_REDRAWN
    L.console(c)                     # heatmap of the sampling cost
R.screenshot(os.path.join(OUT, "megalights_complexity.png"), 1920, 1080)
```

The light list and `LightComplexity.Dump` describe the pixel under the mouse. An offscreen editor
has no mouse, so both list 0 lights there (run on 5.9.0): find the thief with the heatmap and by
switching lights off one at a time. In an editor with a window, hover the noisy pixel, run
`VIEW_MODES["megalights_complexity_dump"][0]`, let it draw, and rank the table with
`L.rank_lights_in_dump(log_text)`.

```python
# test: P8a_mismatch
# status: run on 5.9.0
for c in L.VIEW_MODES["megalights_complexity"][1] + L.VIEW_MODES["megalights"][0] + L.VIEW_MODES["megalights_raw_rt_shadows"][0]:
    L.console(c)                     # shadow caster mismatch, raw ray-traced shadows
R.screenshot(os.path.join(OUT, "megalights_mismatch.png"), 1920, 1080)   # latent: leave the views on in this call
```

```python
# test: P8b_views_off
# status: run on 5.9.0
for c in L.VIEW_MODES["megalights"][1] + L.VIEW_MODES["megalights_raw_rt_shadows"][1]:
    L.console(c)                     # once the file has landed
```

Fix order from what the heatmap and the lint say: move lights out of walls, or switch them off with
Affects World (never delete); shrink radius, cone and barn doors; fit rect Source Width and Height
to the opening; merge clusters; keep the sun out of MegaLights (`r.MegaLights.DirectionalLights 0`,
default) or cap `r.MegaLights.Directional.LightSampleFraction` (default 0.5); lower Nanite Fallback
Relative Error on mismatching meshes, or move a hero light to VSM (MegaLights doc). Re-capture under
a scripted camera move: noise shows in motion.

Alpha-masked casters: MegaLights ray tracing ignores masks by default (only screen traces see them),
so a grille, a plant or a bead curtain casts a solid shadow once it leaves the screen (MegaLights
doc, Alpha Masking; SIGGRAPH [00:26:09]). Order of fixes: model the holes as geometry
(scenario-unreal-world-building), `r.MegaLights.HardwareRayTracing.EvaluateMaterialMode 1` at a real
cost (0 is the default, 2 does it in a separate pass; both need ray tracing shaders), or VSM on the
one light that must show the pattern.

```python
# test: P8c_masked_casters
# soft-block: a scene without masked materials returns an empty list
# status: run on 5.9.0 and 5.8.3
masked = L.collect_masked_casters()
print([(x["id"], x["message"]) for x in L.scene_lint({"megalights": MEGALIGHTS, "masked_casters": masked}, "lumen")])
```

## P9. VSM cache and cost

Why: VSM cost is invalidation: with a still camera the Cached Page view should be green, static
invalidated pages near 0; WPO, Blueprint property writes, inflated bounds and any light rotation
invalidate; reduce Source Radius or Angle before SMRT counts (VSM doc).

```python
# test: P9_vsm
# status: run on 5.9.0
L.view_from("CAM_Street")
L.redraw(150)
```

```python
# test: P9_vsm_shot
# status: run on 5.9.0
for c in L.VIEW_MODES["vsm_cache"][0]:               # next call, once the log has a new UE_LIGHT_REDRAWN
    L.console(c)
R.screenshot(os.path.join(OUT, "vsm_cache_still.png"), 1920, 1080)   # camera still: red = invalidated pages
```

```python
# test: P9a_vsm_view_off
# status: run on 5.9.0
for c in L.VIEW_MODES["vsm_cache"][1]:
    L.console(c)                     # next call, once the file has landed
```

Then on the host: `L.red_fraction("vsm_cache_still.png")`, near 0 with a still camera.

## P10. Look: tone mapper, local exposure, grade last

Why: a dark interior under a correct exterior is a tone-mapper problem first; the shadow-lift ladder
goes from honest to dishonest (Gobey [00:14:58] [00:15:32]; Faucher 0GYyHDuaPcg [00:08:14]
[00:13:42]). Light it before you grade it (Oakley rX0wZZxpB-U [00:10:18]). Check the white-balance
direction on a screenshot (exposure doc vs Gobey [00:17:31]). Art-direction order before any grade
(Oakley): the ambient first, shape and color transitions in the shadows, from a balanced skylight
([00:07:34]; `shadow_shape`); then the eye's path, a limited hue range with the focal element across
the wheel ([00:09:19]; `focal_hue_contrast`); then "the promise of more", light leaving the frame, a
side street lit, shafts composed with blockers ([00:08:44]; Faucher 1LfiYtKDsac [00:13:55]), judged
by eye on the thumbnail.

```python
# test: P10_look
# status: run on 5.9.0 and 5.8.3
for step, what, honesty in L.SHADOW_LIFT_LADDER:
    print(honesty, "|", step, "|", what)
DARK_INTERIOR = True                                  # decided from P11's frame report (crushed_playable, shadow_shape)
if DARK_INTERIOR:
    L.apply_look(ppv, L.look_values(dark_interior=True))
L.apply_look(ppv, {"white_temp": 5000.0})              # candidate; keep only if the A/B screenshots show the intended warm/cool split
```

**Sun shadows too hard, shaded side too dark** (outdoor sunset, sun at 6 degrees, 5.9.0):

- Softness is the sun's Source Angle. From 0.545 to 4 degrees the median ground shadow edge went
  from 20 to 62 cm. It is a cheat, so `cheat_inventory` lists it. A wide angle leaves speckle on
  long shadow edges: look at them at full size.
- Lift the shade with Shadow Contrast 0.8 to 0.6 and the toe. Toe 0.3 is the dark-interior value:
  here it washed out the color, and 0.38 held. The shade rose 0.45 to 0.82 stop, and the sunlit
  ground did not move.
- Keep the sun's Intensity and the EV100, then meter the sunlit ground again to prove it.

## P11. Review loop: capture, measure, critique, change one thing

Why: judge through the game's own camera and exposure, at fixed bookmarks, with numbers and eyes
(Argyriou [00:08:36]; Oakley's rubric; MCP talk lesson in scenario-unreal-expert: an agent approved
an all-white frame). `frame_report` runs offline on the captured files. Give it the frame's EV100:
it fails an exposure outside the range Lumen's and the Sky Light's cached lighting support
(`r.EyeAdaptation.CachedLightingPreExposure`: the default 4 covers EV100 -8 to 12, 8 covers -4 to
16, so a physical noon sun near EV100 14 needs 8). The engine draws that warning on the viewport
("Cached lighting in Lumen and real-time sky capture lighting is going to be clipped") and never
logs it, so a clean log proves nothing (5.9 source). Glossy regions (wet street, bar top) must hold
a highlight (Faucher 0GYyHDuaPcg [00:10:28]). Walk the player path between the conditions (street to
bar) with a scripted camera move to judge adaptation, and noise in motion (Gobey [00:19:12];
SIGGRAPH [00:48:40]).

```python
# test: P11_review_loop
# status: run on 5.9.0 and 5.8.3
L.view_from("CAM_Street")
L.redraw(150)
```

```python
# test: P11_shot
# status: run on 5.9.0
frame = os.path.join(OUT, "iter01_street_lit.png")   # next call, once the log has a new UE_LIGHT_REDRAWN
R.screenshot(frame, 1920, 1080)    # returns a request: the file lands once the editor ticks, after this call
```

Never wait for the file in that call: it blocks the thread that writes it. Then, on the host (numpy
needed):

```python
# test: P11b_frame_report agent-side
# status: run on frames from 5.9.0
import json, os
import ue_light as L, ue_review as R
brief = {"use": "gameplay", "ev100": EV100, "regions": {   # the EV100 the frame was rendered at
    "window_from_street": {"box": [0.35, 0.30, 0.65, 0.70], "role": "focal"},
    "street_ground": {"box": [0.0, 0.75, 1.0, 1.0], "role": "playable"},
    "street_shadow": {"box": [0.0, 0.0, 0.25, 0.6], "role": "shadow"},
    "neon": {"box": [0.40, 0.10, 0.60, 0.25], "role": "neon"},
    "bar_glow": {"box": [0.40, 0.35, 0.60, 0.65], "role": "practical"},
    "street_wet": {"box": [0.30, 0.85, 0.70, 1.0], "role": "glossy"},
    "sky": {"box": [0.0, 0.0, 1.0, 0.15], "role": "ambient"}}}
frame = os.path.join(OUT, "iter01_street_lit.png")
R.wait_for_file(frame)
report = L.frame_report(frame, brief)                      # a blank frame or an exposure out of range fails
L.write_report(report, os.path.join(OUT, "iter01_street"), frame)
with open(os.path.join(OUT, "iterations.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps({"iter": 1, "camera": "CAM_Street", "verdict": report["verdict"],
                        "changed": "P2 to P6 baseline", "findings": [x["id"] for x in report["findings"] if x["status"] != "pass"]}) + "\n")
print(report["verdict"], [(x["id"], x["status"]) for x in report["findings"]])
```

## P12. Gameplay budget capture (hand the numbers to scenario-unreal-performance)

Why: measure passes, not FPS; async compute off to isolate, dynamic resolution off, fixed cameras, a
no-lights baseline (Argyriou [00:08:36]; Campbell BKaAzhMHJZ0 [00:38:37] [00:39:10]; Lumen, VSM,
MegaLights docs). Lumen GI plus reflections at or under 4 ms at 60 fps, 1080p internal on console
(Lumen doc). A Mac number is a relative proxy, never the console figure.

**Profile a `-game` run, not an offscreen editor**: on 5.9.0, two cameras on a lit level each
returned 17 rows of editor UI from the editor, with P12a's redraw. Save the level and close the
editor, then run P12_game on the host, one launch per camera, and P12b from its `rows =` line. P12b
refuses a table without a scene.

```python
# test: P12_game agent-side
# status: run on 5.9.0, two cameras, about 25 s each; a screenshot in the same run showed the lit view
import json, os
import ue_light as L, ue_run                               # host python3, both scripts folders on its path
UPROJECT, LEVEL = "/abs/Game.uproject", "/Game/Maps/L_Lit"  # OUT as in the other blocks
CAM, VIEW = "CAM_Street", (-900, 400, 170, 0, 0, 0)        # the camera's x y z pitch yaw roll
LOG = os.path.join(OUT, "gpu_%s.log" % CAM)
cvars = dict({k: v[0] for k, v in L.CVAR_PRESETS["measure"]["cvars"].items()},
             **{"r.VSync": 0, "t.MaxFPS": 0, "r.ProfileGPU.ShowUI": 0, "r.ProfileGPU.ThresholdPercent": 1})
h = ue_run.launch_editor(UPROJECT, map=LEVEL, mode="offscreen", log_path=LOG, extra=[
    "-game", "-windowed", "-ResX=1920", "-ResY=1080", "-DPCVars=" + ",".join("%s=%s" % c for c in cvars.items()),
    "-csvCaptureFrames=600", "-ExitAfterCsvProfiling",     # the run ends by itself
    "-csvExecCmds=100:BugItGo %g %g %g %g %g %g,400:ProfileGPU" % VIEW])   # frame:command, once it has settled
try:
    h["process"].wait(timeout=600)
finally:
    ue_run.stop_editor(h)                                  # nothing to do when it ended by itself
with open(LOG, encoding="utf-8", errors="replace") as f:
    text = f.read()
```

Those two logs held 48 and 47 passes under a `Scene` node, with Lumen, MegaLights, shadow,
translucency and post groups. Passes under 1% of the frame are left out: lower the threshold for a
small one. To check the view, add `,500:HighResShot 1280x720 filename=/abs/view.png` to the frame
commands and look at the picture.

In a visible editor, use the blocks below instead.

```python
# test: P12_budget
# status: run on 5.9.0
prev = L.apply_cvars(L.CVAR_PRESETS["measure"]["cvars"])   # once: a second run would save the measurement values
```

```python
# test: P12_camera
# status: run on 5.9.0
CAM = CAMS[0]                        # one round per camera: this block and the next two
L.view_from(CAM)
L.redraw(150)
```

```python
# test: P12a_profile
# status: run on 5.9.0: the dump held no scene in an offscreen editor; for a visible editor, not yet run
L.log_mark("gpu_" + CAM)             # a new call, once UE_LIGHT_REDRAWN is in the log
L.console("ProfileGPU")              # the table reaches the log after a frame (LogRHI)
L.redraw(10)
```

```python
# test: P12b_read
# status: run on 5.9.0 from `rows =` on two -game logs; refuses the table of an offscreen editor
text = L.log_since("gpu_" + CAM)     # a new call
assert "UE_LIGHT_REDRAWN" in text, "still drawing, the table may be incomplete: send this block again"
rows = L.profilegpu_passes(text)
budget = L.pass_budget(rows, fps=60)
assert budget["groups"], "%d rows and no lighting pass: no scene was drawn, profile a -game run" % len(rows)
with open(os.path.join(OUT, "budget_%s.json" % CAM), "w", encoding="utf-8") as f:
    json.dump(budget, f, indent=1, default=str)
print(len(rows), "passes", budget["groups"])
```

```python
# test: P12c_restore
# status: run on 5.9.0
L.restore_cvars(prev)                # once, after the last camera
```

## P13. The cinematic still: path tracer (or deferred) through Movie Render Graph

Why: path-traced stills are all spatial, 1 temporal; the PPV sample count is ignored by MRG; Max
Path Intensity stays default; HDRIBackdrop double counts; Reference Atmosphere for a visible Sky
Atmosphere, and then any Sky Light is ignored, so `r.PathTracing.VisibleLights 2` does nothing (it
only shows a Sky Light's specified cubemap); glass needs bounces (path tracer doc; Faucher
X5zVhc5ahl0 [00:16:47] [00:23:06]). Script variable overrides, never node defaults (scripting doc).
The still's exposure lives on the CineCamera as Manual metering with Apply Physical Camera Exposure,
so ISO, shutter and aperture count and the gameplay PPV stays intact (exposure doc, Manual
Algorithm) [added design]. Mac: path tracing needs macOS 26.4 or later.

First the scene audit (P13a), because the path tracer shows what the scene really is:

- **Albedo** is lighting: base color above 0.8 lengthens paths and washes out, near-black makes
  shadows "incredibly dark" (path tracer doc; Faucher X5zVhc5ahl0 [00:22:24]; Gobey nlbJwMoj1Dg
  [00:07:30]). Capture with the buffer dumps on (`VIEW_MODES["buffer_dump"]`) and run `albedo_check`
  on `<shot>_BaseColor.exr` (linear values); corrections go to scenario-unreal-materials.
- **Emissive plus light double counting**: a tube or bulb with its own real light is counted twice.
  List pairs with `emissive_fixture_pairs`, A/B with `r.PathTracing.EnableEmissive 0`, then decide
  from the two frames: the engine has no Indirect Emissive lighting component (probe: the PPV holds
  `path_tracing_include_emissive` only), so the doc's "Indirect Emissive off" is not available as
  such; what Include Emissive hides is not yet run (path tracer doc, Emissive Materials row;
  `still_plan(..., emissive_fixtures=True)` writes the note).
- **Glass**: Refraction Method Index of Refraction and Lighting Mode Surface ForwardShading,
  otherwise the path tracer uses transparency, not a bounce, roughness ignored; Thin Translucent
  only for thin films (path tracer doc; Faucher [00:14:36] [00:15:43]); `glass_lint`.

```python
# test: P13a_scene_audit
# status: run on 5.9.0 (albedo_check on the host: highest albedo 0.35 and 0.50 in two test scenes)
L.view_from("CINE_BarHero")
L.redraw(150)
```

```python
# test: P13a1_scene_shot
# status: run on 5.9.0 (albedo_check on the host: highest albedo 0.35 and 0.50 in two test scenes)
# next call, once the log has a new UE_LIGHT_REDRAWN
for c in L.VIEW_MODES["buffer_dump"][0]:              # G-buffer dumps beside the screenshot
    L.console(c)
still_png = os.path.join(OUT, "still_lit.png")
R.screenshot(still_png, 1920, 1080)
```

```python
# test: P13a2_scene_audit
# status: run on 5.9.0 (albedo_check on the host: highest albedo 0.35 and 0.50 in two test scenes)
for c in L.VIEW_MODES["buffer_dump"][1]:
    L.console(c)
bc_png = L.buffer_dump_paths(still_png)["BaseColor"]  # still_lit_BaseColor.exr, linear base color
pairs = L.emissive_fixture_pairs(L.collect_lights(), L.collect_emissive_meshes())
print("host step (numpy): L.albedo_check(%r, renderer='path_traced')" % bc_png, os.path.exists(bc_png))
ALBEDO_MAX = None                                     # put the host step's albedo_max here; None fails as albedo_unchecked
scene = {"hdri_backdrop": sum(1 for a in L.level_actors() if "HDRIBackdrop" in type(a).__name__),
         "sky_light": {"real_time_capture": True, "cubemap_resolution": 512}, "sky_atmosphere": True, "reference_atmosphere": True,
         "atmosphere_drives_fog": True, "support_sky_affects_height_fog": True,
         "height_fog": {"volumetric": True, "fog_inscattering_black": True, "directional_inscattering_black": True},
         "albedo_max": ALBEDO_MAX, "emissive_light_pairs": pairs,
         "glass": L.collect_glass_materials(["/Game/Materials/M_Glass_Window"])}   # glass masters from scenario-unreal-materials
audit = L.scene_lint(scene, "path_traced")
print([(x["status"], x["id"]) for x in audit])
```

```python
# test: P13_still
# soft-block: needs the template graph /Game/Cinematics/MRG_LightingStill and a one-frame sequence from scenario-unreal-cinematics
# status: not yet run past the graph load (the test project has no such graph); the plan and mrg_lint ran on 5.9.0
plan = L.still_plan("path_traced", "final", delivery="direct", glass=True, sky_atmosphere_visible=True,
                    emissive_fixtures=bool(pairs))
problems = [x for x in L.mrg_lint(plan) if x["status"] in ("warn", "fail")]
assert not problems, problems
cam = next(a for a in L.level_actors(unreal.CineCameraActor) if a.get_actor_label() == "CINE_BarHero")
still_cam = L.camera_for_ev100(EV_INTERIOR, shutter_s=1 / 48, aperture=2.8)      # aperture from scenario-unreal-cinematics (DOF)
ev = L.set_cine_camera_exposure(cam, still_cam["iso"], still_cam["shutter_s"], still_cam["aperture"])   # Manual + physical camera
L.set_pp(cam.get_cine_camera_component(), {k: v for k, v in plan["ppv"].items() if v is not None})   # still-only settings on the camera
job = L.queue_mrg_still("/Game/Cinematics/LS_BarHero.LS_BarHero", "/Game/Maps/L_Bar.L_Bar",
                        "/Game/Cinematics/MRG_LightingStill", L.mrg_variables(plan), job_name="BarHero_PT")
print("EV100 %.2f" % ev, job)
```

After the render (the log shows `UE_LIGHT_MRG_DONE`), offline:
`frame_report(exr, {"ev100": ev, "regions": {... "grey_card": ...}})` on the linear EXR (gray card
within 1/3 stop of intent, no exposure-range warning), then a Lumen deferred layer of the same
camera and `compare_ground_truth(lumen_exr, pt_exr, regions)`: regions more than a stop apart are
setup problems (Faucher 0GYyHDuaPcg [00:07:43]), except where `cheat_inventory` lists a Lumen-only
cheat (indirect boost, Diffuse Color Boost, Lumen-only emissive boost). Judge at 100 percent:
denoiser mush on roughness breakup (Faucher X5zVhc5ahl0 [00:06:39]); toggle `r.PathTracing.Denoiser`
after convergence to compare without re-accumulating (path tracer doc).

If the rendered frame differs from the viewport, walk `L.RENDER_DIFF_TRIAGE` in order: Global Game
Overrides first (it raises quality at render time and, in MRG, acts only while connected: disconnect
it to test), then cvar nodes and the job's console variable overrides, Use LODZero and the foliage
triangle cap, warm-up, the exposure path, then the renderer's own blind spots (MRG doc, Globals and
Game Overrides; Comly demystifying-mrq, CVARS; Faucher fVg5ihB8Wdc [00:03:33]).

Still-only cheats (a rim on the hero, a small fill, a faked bounce) are fine for one shot and wrong
for the game (Faucher 1LfiYtKDsac [00:25:40]). Isolate each with lighting channels: light on channel
1 only, hero meshes on channels 0 and 1 (Faucher [00:24:02]). Direct light honors channels and
MegaLights supports them since 5.8; Lumen GI bounce probably does not [not yet run], hence Indirect
Lighting Intensity 0 [added]; whether the path tracer honors channels is not in the notes [not yet
run: an A/B render with the light hidden]. The light belongs in the shot's Level Sequence as a
spawnable (scenario-unreal-cinematics); if spawned in the level for a test, switch Affects World off
after the render (`light_lint` flags `still_only_in_gameplay`).

```python
# test: P13b_still_only_rim
# status: run on 5.9.0 and 5.8.3
hero_meshes = ["SM_BackBar_Shelf"]                    # the still's hero props, from the brief
rim = L.still_only_light_plan(hero_meshes, kind="rect", intensity=2.0)
src, dst = (300.0, 700.0, 330.0), (300.0, 790.0, 150.0)
rim_actor = L.spawn_light("rect", src, L.aim_rotator(src, dst), label="L_Rim_Still_BackBar", tags=rim["tags"],
                          intensity=rim["intensity"], units=rim["units"], lighting_channels=rim["lighting_channels"],
                          indirect_lighting_intensity=rim["indirect_lighting_intensity"], source_width=64.0, source_height=64.0,
                          attenuation_radius=300.0, max_draw_distance=1500.0)
for label, channels in rim["targets"].items():
    L.set_lighting_channels(label, channels)
# after the render: rim_actor's light component affects_world False, and the plan goes to scenario-unreal-cinematics
print(rim["home"], rim["verify"])
```

Deferred alternative when the path tracer is unavailable or too slow:
`L.still_plan("deferred", "final", thin_bright=True)` gives 31 spatial samples, AA None, Motion Blur
Amount 0, 250 warm-up frames and PPV Lumen quality 4 with hit lighting for reflections; prove
warm-up by rendering 125 and 250 and checking `temporal_flicker([a, b])` passes. The draft and
preview warm-ups (64, 32) are this skill's shortcuts for layout, not finals [added].

## Handoffs

- **Receives** from scenario-unreal-world-building: the level, modular walls, floors and ceilings 10
  cm or thicker, correct mobility, room volumes tagged `room`, fixture meshes tagged
  `fixture:<name>`, emissive meshes tagged `emissive`. From scenario-unreal-materials: masters
  exposing `EmissiveIntensity` (and `LumenEmissiveScale` behind a Ray Tracing Quality Switch),
  albedo 0.02 to 0.8, IOR glass on Surface ForwardShading. From scenario-unreal-vfx: particle lights
  (shadows off, Allow MegaLights).
- **Delivers** to scenario-unreal-cinematics: the lit level, `lighting_manifest.json`, the exposure
  plan (EV100, ISO and shutter for their aperture), `still_plan` presets, MRG variables, still-only
  cheat plans. To scenario-unreal-performance: light counts, shadow methods, measured passes. To
  scenario-unreal-materials and scenario-unreal-world-building: albedo, glass, masked-caster and
  room-shell fixes.

## P14. Handoff manifest

Why: scenario-unreal-cinematics needs the rig, the exposure and the still template;
scenario-unreal-performance needs light counts, shadow methods and measured passes; both need the
cheat list.

```python
# test: P14_handoff
# status: run on 5.9.0 and 5.8.3
manifest = L.lighting_manifest(os.path.join(OUT, "lighting_manifest.json"),
                               {"profile": "gameplay", "lumen": True, "megalights": MEGALIGHTS, "ev100": EV_INTERIOR})
print("manifest", manifest)
```

## Without a script: what stays GUI or graph work

- **Material graphs** (the neon master with exposed `EmissiveIntensity` and `LumenEmissiveScale`
  behind a Ray Tracing Quality Switch for a Lumen-only boost as in Avowed, glass with Index of
  Refraction and Surface ForwardShading, PathTracingQualitySwitch, cloud volume materials):
  scenario-unreal-materials authors the masters once; this skill sets instance scalars
  (`set_mi_scalar`) and checks the glass masters (`glass_lint`).
- **Movie Render Graph template** `MRG_LightingStill`: authored once by a human or an MCP session
  with exposed variables `SpatialSamples`, `TemporalSamples`, `WarmUpFrames`, `UsePathTracer`,
  `DisableToneCurve`, `ReferenceMotionBlur` (Comly: promote pins to variables; one graph, many
  shots). Engine example to read first: `MovieGraphCreateConfigExample.py` in
  `/Engine/Plugins/MovieScene/MovieRenderPipeline/Content/Python/`.
- **Light Complexity probe pixel** (mouse hover): offscreen, use the heatmap (P8).
- **Viewport exposure menu (Game Settings)**, the backslash calibration chart, the HDR meter
  numbers: judge through bookmark cameras and linear EXRs (P11, P13); spawn the calibrator mesh
  instead of the backslash chart.
- **Day Sequence and Celestial Vault** time-of-day plugins (Experimental): scriptable through
  Sequencer Python once class names are listed (`[n for n in dir(unreal) if "DaySequence" in n]`);
  hand to scenario-unreal-cinematics for keyed sequences.
