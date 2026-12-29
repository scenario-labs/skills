# UE 5.9 traps that break remembered code and old tutorials

Load before writing Unreal code from memory, running a script or tutorial made for 5.8 or older, or
trusting a doc page that still shows UE4 paths. Every line is old habit, then the current fact, then
the source. How far each fact was checked:

- **[5.9]**: run on 5.9.0 (macOS 27.3, Apple silicon, 2026-12-28).
- **[5.9 read]**: read in the 5.9.0 install (config, headers, console variables) or Epic's 5.9
  release notes, not run.
- **[5.8.3]**: run on 5.8.3 (2026-10-21), not yet run on 5.9.
- No mark: from Epic's documentation or a talk, up to 5.8.
- `[added]`: not stated by a saved source. `[verify]`: check on the installed engine.

Source codes: rnXX = release notes of 5.X; py-ref, py-ed, rc, mcp, mrq-cli, sub, mac-req and the
others are Epic doc pages listed in `sources.md`.

## 0. What 5.9 changed for an agent

- **Most MCP toolsets have new names, tools are PascalCase, arguments camelCase [5.9].** Toolsets
  with a lowercase path (`state_tree_toolset.state_tree.StateTreeToolset`,
  `animation_toolset.toolsets.controlrig.ControlRigTools`, `editor_toolset.toolsets.*`) keep
  `snake_case`. A 5.8 name fails with "Toolset '...' not found" and the closest matches. Table:
  `mcp-toolsets.md`, section "Renamed since 5.8.3".
- **`describe_toolset` is gone [5.9]**: `describe_toolsets` (no schemas unless `include_schemas`)
  and `describe_tools` (full schema of named tools). The old name fails as a protocol error, HTTP
  400 `Unknown tool`, not as a tool result: `ue_mcp` raises `McpError`. An old toolset or tool name
  inside `call_tool` comes back as a result with `ok` false.
- **`ProgrammaticToolset` is gone [5.9]**: `PythonScriptingTools.execute_python` runs real editor
  Python and replaces it, the project-local `run_python`, and most uses of Python Remote Execution.
- **The MCP server starts with the editor [5.9 read]**, plugins on by default. It was opt-in on 5.8.
  Two editors compete for port 8000: give yours `-ModelContextProtocolPort=N`.
- **Early calls are refused [5.9]**: "running a slow task", or HTTP 400 `slowTaskInProgress`, until
  the editor is loaded.
- **A Mac without the Metal Toolchain cannot render [5.9]**: any editor that renders exits at launch
  with "cannot execute tool 'metal' due to missing Metal Toolchain". Xcode 26 and later ship it
  separately: ask the user to run `xcodebuild -downloadComponent MetalToolchain`. `-nullrhi` editors
  and commandlets still run. `ue_env.preflight()` checks it.
- **Embedded Python is 3.13, was 3.11 [5.9]**, at `Engine/Binaries/ThirdParty/Python3/3.13/`:
  packages compiled for 3.11 need new builds.
- **MCP imports do not save [5.9 read]**: `bSave` defaults to false on the import tools.
- **Renderer [5.9 read]**: per-subsystem Lumen hardware ray tracing cvars are removed
  (`r.Lumen.HardwareRayTracing` is the one switch); directional Virtual Shadow Maps use Stochastic
  PCSS at Shadow Quality Low and Medium (`r.Shadow.Virtual.ProjectionMethodDirectional`); two
  MegaLights culling cvars moved to `r.LightCulling.*`; ray traced AO, translucency and skylight
  need `r.RayTracing.<name>.Supported=1`; new projects can pick the tone curve
  (`r.DefaultFeature.TonemappingMethod`).
- **Data cache [5.9 read]**: the file system DDC is deprecated for Zen; `DDC.MountPak` and
  `DDC.UnmountPak` are removed.
- **Renames in code [5.9 read]**: Mover `OnStart`/`OnEnd` are `OnActivated`/`OnDeactivated`;
  Interchange joint and mesh bundle nodes are `InterchangeBoneNode` and
  `InterchangeLODContainerNode`; Sequencer `SetMarkedFrameInSequence` is `SetMarkedFrameRange`;
  Cascade calls moved from `GameplayStatics` to `CascadeFunctionLibrary`;
  `RewindDebugger.DebugRender.*` is `UE.DebugDraw.*`.

## 1. Editor Python API

- **`unreal.EditorLevelLibrary.*` is the pre-subsystem API.** Use
  `unreal.get_editor_subsystem(unreal.EditorActorSubsystem)` for actors (spawn, list, select,
  destroy, duplicate, `convert_actors`), `LevelEditorSubsystem` for levels and PIE (`load_level`,
  `new_level(asset_path, is_partitioned_world=False)`, `save_current_level`,
  `save_all_dirty_levels`, `editor_play_simulate`, `editor_request_end_play`),
  `UnrealEditorSubsystem` for the editor world and primary viewport camera (py-ref; deltas, Python
  section). The old class still exists [5.9]. Epic's own samples still call it: the Python
  automation-test screenshot sample, the Control Rig samples, the Remote Control doc (tests; cr;
  rc).
- **`unreal.EditorAssetLibrary.*`: prefer `EditorAssetSubsystem`**, same operations (`list_assets`,
  `does_asset_exist`, `rename_asset`, `duplicate_asset`, `save_asset`, `delete_asset`,
  `find_package_referencers_for_asset`, `load_blueprint_class`). Both exist [5.9]; subsystems are
  the direction.
- `EditorStaticMeshLibrary` becomes `StaticMeshEditorSubsystem`; `EditorSkeletalMeshLibrary` becomes
  `SkeletalMeshEditorSubsystem` (old and new names all exist [5.9]); `EditorFilterLibrary.by_class`
  becomes `isinstance` (deltas, deprecated list).
- **Destructive calls with silent side effects** (API docstrings, py-ref): `load_level` closes the
  current level WITHOUT saving: a spawned actor was gone after the reload [5.9]. 5.9 adds a second
  argument, `unreal.LevelEditorUnsavedChangesPolicy.FAIL`, `SAVE` or `DISCARD` (the default);
  `delete_asset`, `delete_loaded_asset(s)`, `delete_directory` are force deletes with no reference
  check, close asset editors and may clear the undo history; `consolidate_assets` deletes and saves;
  spawning may select the new actor (it did not in an offscreen editor [5.9]);
  `get_all_level_actors` returns loaded actors only (World Partition cells not loaded are
  invisible).
- `AssetImportTask.result` is deprecated: use `task.get_objects()`. `destination_name` is ignored
  when Interchange handles the file: the name comes from the pipeline, so import into a per-asset
  folder and rename, or configure the pipeline (py-ref).
- `AssetTools.create_asset(..., overwrite_existing=False)` gained its overwrite flag in 5.8;
  `open_editor_for_assets` moved to `AssetEditorSubsystem` (py-ref; rn58-pipe).
- `@unreal.ufunction(ret=(a, b))` multi-returns are now packed in declared order (they came back
  reversed before 5.8); Optional properties read as None when unset; TraceType and ObjectType names
  were regenerated, old names are deprecated aliases (rn58-pipe § Scripting).
- Instantiating a BlueprintFunctionLibrary (`unreal.SomeLibrary()`) is deprecated since 5.5: call
  its classmethods. A Python-defined BlueprintFunctionLibrary exposed to Blueprint is no longer
  supported: use the Execute Python Script node (rn55; py-ed).
- Validators override `k2_can_validate`, `k2_can_validate_asset`, `k2_validate_loaded_asset` (old
  names deprecated), must call `asset_passes` on success, and Python validators must register
  themselves each session (py-ref). Scripted action utilities with empty SupportedClasses fail data
  validation in 5.8 (rn58-pipe).
- Slate tick callbacks for multi-tick work: use `unreal.register_ticker_callback` (5.7).
  `unreal.collect_garbage()` runs immediately and is commandlet-safe (5.6). Generated names changed
  from `lo_ds` to `lods` (5.6) (deltas, Python section).
- 5.8 opens Blueprint graph editing to Python through `unreal.BlueprintGraphEditor` and new
  `BlueprintEditorLibrary` functions (rn58 § Blueprint). The scope is [verify]: do not promise graph
  authoring before the probe confirms it.
- Asset Registry filters take class paths (`TopLevelAssetPath`, `ARFilter.class_paths`), not class
  names (UE 5.1 change, py-ref § AssetRegistryHelpers; added).
- Python 2 syntax in saved Epic samples (`print "x"`, `xrange` in the Datasmith and latent-test
  pages) is a syntax error in Python 3 (py-ed; dsm; tests).
- `unreal.Rotator` positional order is roll, pitch, yaw (`Rotator(1, 2, 3)` has roll 1, pitch 2, yaw
  3 [5.9]): pass keywords. `ue_review._rot` does.
- **Found by running the toolkit [5.9]:** `unreal.ObjectRedirector` does not exist: detect
  redirectors by the asset registry class name `ObjectRedirector`.
  `LevelEditorSubsystem.set_level_viewport_fov(fov, viewport_config_key)` needs the key from
  `get_active_viewport_config_key()`. `Actor.add_component_by_class` is not exposed to Python:
  `SubobjectDataSubsystem.add_new_subobject` adds a component and it persists.
  `PostProcessVolume.settings` must be assigned back after editing: a copy on 5.8.3, a live view
  without change notification on 5.9 (`python-reliability.md` section 4); `exposure_offset` is an
  alias of `auto_exposure_bias`. A spawned DirectionalLight is already the atmosphere sun (index 0).
  `MoviePipelineQueueSubsystem`, `MoviePipelinePrimaryConfig` and `MovieGraphConfig` exist only when
  the `MovieRenderPipeline` plugin is enabled in the project. The commandlet can exit 1 after
  printing a good `UE_RESULT` envelope: the envelope is the verdict. Renamed cvar:
  `r.Shadow.Virtual.ShowStats` is now `r.Shadow.Virtual.Stats.Visible`.

## 2. Headless and command line

- `UE4Editor-Cmd` is `UnrealEditor-Cmd`; cook platform `WindowsNoEditor` and `MacNoEditor` are
  `Windows` and `Mac` (deltas § Command line). On Mac `UnrealEditor-Cmd` is at
  `Engine/Binaries/Mac/UnrealEditor-Cmd` (found on 5.8.3 from the Launcher); `ue_env.find_engine`
  falls back to `UnrealEditor.app/Contents/MacOS/UnrealEditor` with `-run=` when it is missing. Add
  `-nosound` to every unattended run; a full editor with `-RenderOffscreen` shows no window and
  takes no focus on macOS (checked), a plain `UnrealEditor ... -ExecCmds=` launch opens a window.
- **A project copied with its `Saved` folder can ignore the map on the command line [5.9].** The
  editor remembers where each map file was (`CommandLineMapCache` in
  `EditorPerProjectUserSettings.ini`), still finds the original, and opens an empty `Untitled` level
  without an error. Copy a project without `Saved`, and read the open world's path before working.
- `-ExecCmds="py script.py"` at startup is discouraged: it can run before the editor is ready. Use
  `-run=pythonscript -script=` (headless, loads NO level) or `-ExecutePythonScript=` (full editor,
  shuts down right after the script) (py-ed § The Command Line). `ue_run` mode `latent` still uses
  `-ExecCmds py`, but only to register a ticker that waits for warm-up ticks.
- The Python commandlet loads fewer modules than the full editor (Aaron Carlisle, 0guOMTiwmhk
  [01:23:04]) and the Asset Registry may still be scanning: call
  `unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()` before any registry
  query, as the 5.8 batch-processor example does (rn58-pipe). `ue_run`'s boot does it before every
  job and records it as `registry_wait`; call `ue_run.wait_for_registry()` yourself in code sent to
  a just-launched editor.
- 5.8 enables source control before the PythonScript commandlet runs the script, because Python
  cannot enable it (rn58-pipe § Scripting Bug Fix) [verify with Perforce and with no provider].
- 5.5: a failing `-ExecutePythonScript` now logs an error "to match the commandlet behavior", and
  `-ScriptErrorsAreFatal` makes it fatal (rn55 § Editor > Scripting); `ue_run` adds the flag in mode
  `editor`. The boot catches job exceptions, so the verdict is the envelope: `ue_run` passes a job
  only on the `UE_RESULT` envelope carrying its job id, never on the exit code (v0.1 took the last
  `UE_RESULT` line in the log, so a job that printed its own "ok" and then crashed the engine
  passed).
- 5.6 lazy Python initialization: with `Engine.Python.IsEnabledByDefault` false, the commandlet and
  `-ExecutePythonScript` force-enable Python; otherwise pass `-EnablePython` (rn56 § Scripting).
- Cooking inside the editor process is deprecated since 5.7 and off by default
  (`bDisableCookInEditor=true`), still present in 5.9 [5.9 read]: cook with the CookCommandlet or
  UAT. `-DDC=None` was removed in 5.8. Zen is the cooked output store by default for new 5.8
  projects; where cooked data lands is [verify] (the packaging page still shows
  `Saved/Sandboxes/Cooked-<Platform>`). Set `[Zen.AutoLaunch] LimitProcessLifetime=false` for CI
  (rn57; rn58 § Developer Iteration). Incremental cook for content iteration:
  `BuildCookRun -cookincremental` (Experimental 5.6, Beta 5.7 and 5.8, against Zen); the packaging
  page only knows `-iterate` (deltas, Incremental and multi-process cook).
- Cook-time validation: `-RunAssetValidation -RunMapValidation -ValidationErrorsAreFatal`; without
  the last flag errors become warnings (rn54). `ue_run.build_buildcookrun` adds them. 5.8 adds
  `DataValidation.ReportCookValidationStats` (per-validator duration, on by default) and
  `DataValidation.LoadExternalObjectsForCookValidation` (on) (dval): they name the slow validator in
  a long cook.
- Source control from headless jobs: `ResavePackages` needs `-autocheckout` (`-autocheckin` for
  automated runs) under Perforce, or read-only files are not resaved (naming doc). OFPA changelists
  must be validated and submitted from inside the editor: partial submits leave dangling references,
  and changelist support requires Perforce (World Partition doc, Using OFPA With Source Control).
  Content a builder regenerates on CI, such as PCG partition actors, is not checked in (TbNZ4GKaTow
  [00:26:23]).
- Profiling: the Session Frontend profiler and `stat startfile` are legacy; Unreal Insights plus
  `-trace=` channels, and over MCP `PerfToolset.*` (5.9). 5.8 introduced `TraceQuery` (utrace to
  JSONL) as a program to build: it is not in the launcher installs of 5.8.3 or 5.9.0 [5.9].
  `snapshothitches -start` writes Saved/Profiling/Hitches and needs `stat default` (rn58 § Insights,
  Dev Tools). Set cvars at launch with `-DPCVars=` (applies before init, can override read-only
  cvars), not `-ExecCmds` (C-AjCqjKRSs [00:14:13]). 5.8 adds World Partition Insights (Spatial
  Profiler tab, trace channel `WorldStreaming` [verify]) for per-cell streaming cost (Looman part
  2). When instrumentation cannot explain a hitch, add a sampling profiler: sampling is Beta inside
  Insights since 5.7; the talk's standalone samplers (PIX, Superluminal) are Windows tools [added]
  (C-AjCqjKRSs [00:17:30] to [00:18:58]).

## 3. Remote Control and MCP

- **Remote Control server: probe before starting it [5.9].** With the plugin on, an offscreen editor
  listens on 30010 (HTTP) and 30020 (WebSocket) by itself; with `-nullrhi` neither port opens.
- **The WebSocket server is open to the local network by default [5.9].** 30020 binds every
  interface. `RemoteControlWebsocketServerBindAddress=127.0.0.1` closes it only in
  `Config/DefaultRemoteControl.ini`, section `[/Script/RemoteControlCommon.RemoteControlSettings]`
  (`ue_env.set_ini_values`). In `DefaultEngine.ini` the same lines are ignored. Set it before the
  first start with the plugin on.
- **Every editor also listens on port 1985 (trace control), on every interface [5.9].** Not checked:
  whether a setting closes it. On an untrusted network, block inbound 1985 in the firewall.
- **Remote function calls are refused by default [5.9], since 5.8**: HTTP 400, "not allowed by
  remote control settings". Allow them under 'Custom Allowed Remote Function Calls'. Console
  commands need 'Allow Console Command Remote Execution' as well. Property reads and transactional
  writes work without any setting.
- Remote Control uses C++ names (`bSweep`, not `Sweep`), needs public EditAnywhere properties in the
  editor (BlueprintVisible in PIE and -game), calls static functions on the CDO
  (`/Script/Module.Default__Class`, Python classes at `/Engine/PythonTypes.Default__Class`), and PIE
  objects carry a `UEDPIE_N_` map prefix (rc). 5.5 made per-preset transactions and change events
  opt-in and added an option to block console commands over the web API (rn55); in 5.8
  `ExecuteConsoleCommand` needs 'Allow Console Command Remote Execution'
  (`bAllowConsoleCommandRemoteExecution`), separate from the remote-call permission.
- **Epic Unreal MCP is Experimental** (plugin `ModelContextProtocol`); its tools come from
  `AllToolsets`. 5.9: both on by default, server started with the editor. 5.8: enable both and start
  the server. `127.0.0.1:8000/mcp`, HTTP and SSE only, no authentication. A client that accepts an
  event stream and sends a progress token gets one instead of plain JSON (rn59). Calls from separate
  sessions run concurrently [5.9]: serialize calls that depend on each other. Schemas are large on
  5.9 (tokens, 4 bytes each): Control Rig in Sequencer 134k, Niagara system 121k, IK retarget ops
  87k, Mutable 77k, Blueprint 46k, Sequencer 41k. On 5.8.3: Niagara system 113k, Sequencer 42k,
  Control Rig 28k, Blueprint 26k. On 5.8 `ProgrammaticToolset.execute_tool_script` is a sandbox
  (imports only json, math, re, time, datetime, copy): it batches `execute_tool(name, json_string)`
  calls inside `run()` and does not run editor Python.
- **A port freed by a hard-killed editor can refuse to bind again** ("HttpListener unable to bind"):
  use a new `-ModelContextProtocolPort` for each launch. A headless editor on a blank project
  listens about 20 s after the launch [5.9] (30 s on 5.8.3).
- **Python Remote Execution on macOS and Linux needs bind address 0.0.0.0 in the editor and the
  client.** Epic's default `127.0.0.1` finds no editor there (a socket bound to one unicast address
  never receives datagrams sent to the multicast group; editor run on macOS, socket test on Linux).
  It stays right on Windows. `ue_env.enable_remote_execution(project)` writes the editor side,
  `ue_remote.PythonRemote` the client side (run on 5.8.3 with Epic's `remote_execution.py` and with
  our fallback client).
- **With 0.0.0.0, any host on the local network can run code in the editor.** The editor joins the
  group on the network interface; TTL 0 limits what it sends, not what it receives. Use it on a
  trusted network or behind a firewall that drops inbound UDP 6766 from other hosts. Without
  multicast: `ue_env.install_python_toolset(project)` adds `run_python` to the loopback MCP server
  (a project-local `unreal.ToolsetDefinition`, registered from `Content/Python/init_unreal.py`;
  opt-in and unsafe).
- `[HTTPServer.Listeners] DefaultBindAddress=0.0.0.0` (the RC LAN recipe) is read by the MCP
  listener too, so it likely exposes the unauthenticated MCP server [added inference, verify with
  `ue_remote.loopback_only(8000)`].
- Community MCP servers: chongdashu/unreal-mcp is unmaintained since April 2025; prebuilt bridge
  binaries are engine-version locked; Monolith listens on all interfaces (mcp-comm). Install none
  without the user's approval.
- The 5.7 in-editor AI Assistant panel is not an MCP server (rn57).

## 4. Rendering defaults an agent must read before acting

- **Substrate**: Production Ready and on by default for NEW projects since 5.7; projects upgraded to
  5.7+ keep the legacy path until Project Settings > Rendering > Substrate materials is enabled
  (restart). Read `r.Substrate` in `Config/DefaultEngine.ini` (`ue_env.read_ini_value`) before
  authoring. Substrate materials render black with Substrate off; "Convert to Substrate" is one-way;
  the Slab has no Metallic input (Diffuse Albedo, F0, F90); the default GBuffer is Blendable;
  Adaptive needs SM6 on Mac; with `r.Substrate` 0 a Substrate glass or Toon material compiles and
  renders black [5.9]; the Substrate water node does not compile on 5.9.0 with ray tracing on (known
  issue UE-384718) [5.9]; the Substrate page lists Mac among paths with known issues; the Path
  Tracer page still calls Substrate experimental (sub; rn57; deltas Conflicts 4).
- Global illumination: Lumen; Lumen Lite at Medium scalability is Beta in 5.8; Ray Tracing GI
  removed (5.4); SSGI deprecated (5.8); Lumen mesh SDF detail tracing deprecated
  (`r.Lumen.TraceMeshSDFs 0` default since 5.7). Projects converted from UE4 keep their old renderer
  settings: read `r.DynamicGlobalIlluminationMethod`, `r.ReflectionMethod`,
  `r.Shadow.Virtual.Enable` first [added] (deltas, Lighting).
- MegaLights is Production Ready in 5.8 (Experimental 5.5, Beta 5.7); the sun stays on deferred plus
  VSM unless `r.MegaLights.DirectionalLights 1` (ml).
- Static lighting is off in new templates (`r.AllowStaticLighting=False`, 5.5): UE4 "Build Lighting"
  steps do not apply (rn55).
- Exposure: EV100 with "Extend default luminance range", "Exposure Compensation" (not "Exposure
  Bias"), `r.EyeAdaptation.Focus` removed (4.25). The viewport EV100 override bypasses the post
  process volume, so screenshots taken with it do not match the game view (expo).
- 5.8 unified cached-lighting pre-exposure as `r.EyeAdaptation.CachedLightingPreExposure` (default
  4); guides naming `r.Lumen.CachedLightingPreExposure` or
  `r.SkyLight.RealTimeReflectionCapture.PreExposure` are stale. The editor now shows an on-screen
  warning when exposure leaves the supported range and lighting would clip (5.6 moved Lumen's cached
  range; the console help on 5.8.3 gives -8 to 12 at the default of 4, run on 5.8.3 by the lighting
  agent): look for it after every render and screenshot, and grep the log (expo; lighting digest,
  exposure range guard; exact warning text [verify]).
- Deprecated cvars now ensure, warn or assert when used (5.8) (rn58 § Core): do not set cvars from
  memory; read the list in the domain skill.

## 5. Movie Render Queue and Movie Render Graph

- MRG is Production Ready in 5.8 and "new features will be graph-only"; MRQ presets are legacy; the
  5.8 queue defaults to a "Basic" config type; Quick Render exists since 5.6 (rn58 § Production
  Rendering Pipeline; rn56). The saved MRG page still shows "Movie Render Graph (Beta)" [verify the
  menu label].
- `MoviePipelineMasterConfig` is `MoviePipelinePrimaryConfig`; graph jobs use
  `job.get_graph_preset()` / `set_graph_preset()`, not `get_configuration()`; keep the PIE executor
  referenced (module-level); callbacks subclass `unreal.MovieGraphScriptBase`; the 5.8 Execute
  Script node needs "Editor Only" mode for Python (mrq-cli; rn58).
- Command line: `-LevelSequence=<seq> -MoviePipelineConfig=<Primary Config preset>` or
  `-MoviePipelineConfig=<saved queue>`, with `-game`; the legacy Render Movie arguments are gone
  (mrq-cli). End frames are exclusive (0 to 50 renders 0 to 49). The path tracer in MRQ ignores the
  PPV samples per pixel (spatial x temporal samples instead) (seq-tips; pt).
- Mac output: the H.264 node is Windows only; ProRes on Mac conflicts between sources [verify]
  (rn56; mrg). Disable the tone curve for EXR output or the grade is baked in (Bardoux, MjjkWH0eT3U
  [00:37:22]).
- Game Overrides act invisibly: legacy MRQ configs apply them even when the setting was never added;
  in MRG only while the Global Game Overrides node is connected. They are the first suspect when a
  render differs from the viewport (William Faucher, fVg5ihB8Wdc [00:03:33]; rendering digest,
  consensus 6 and delta 7; MRG doc, Globals).
- Command-line renders take `-notexturestreaming`, present in every example of the MRQ command line
  doc (`ue_review.build_render_command` adds it). Unattended multi-shot renders need a farm manager
  (Deadline for Unreal): a crash in plain MRQ loses the queue (Glitch Productions, uzTo5vQchkk
  [00:40:14]). A PIE executor that is not kept in a global reference can be garbage collected
  mid-render (mrq-cli).

## 6. Mac

- 5.8 and later render on Apple Silicon only (Intel rendering removed). Lumen SWRT and TSR on M1+;
  Nanite and VSM Beta on M2+; Lumen HWRT and MegaLights Experimental on M2+; path tracing through
  Metal ray shaders with macOS 26.4 or later advised (mac-req; rn58 § All Apple). Check the machine
  with `ue_env.preflight()` before relying on any of these.
- Xcode: Epic's sources disagree for 5.9. Release notes: 16 or later, 26.1.1 recommended. macOS
  page: 26.0 minimum, 26.4 not compatible. The build tool itself accepts 15.2.0 to 27.9.0
  (`Engine/Config/Apple/Apple_SDK.json`, which `ue_env.preflight()` reads). 26.1.1 is the one
  version every source accepts. A C++ or code-plugin build on another version is [verify].
  Blueprint-only projects compile no C++, but any editor that renders needs the Metal Toolchain
  (section 0).
- Docs use `UnrealEditor-Cmd.exe`, `RunUAT.bat`, `C:\` paths and Ctrl shortcuts: on Mac use the
  binaries under `Engine/Binaries/Mac`, `RunUAT.sh`, POSIX paths, and usually Cmd [verify] (uat;
  added). DX11, DX12 and Vulkan cvars and tips do not apply: Metal only. RenderDoc does not support
  Metal: use Xcode's Metal debugger [added]. Unreal Insights memory callstacks are not listed for
  Mac (ins).
- Keep the Unreal project in a path without spaces (Allar 2.1.2): this project's folders contain
  spaces [added suggestion; verify whether spaces break cook or UAT]. The toolkit stages its own
  jobs in a space-free folder regardless.
- A MacBook keyboard has no numpad: the Gameplay Debugger's category keys (Abilities on numpad 3)
  need rebinding (tranek GAS guide 6.2, cited in deltas § GAS). Sampling profiler on Mac:
  Instruments Time Profiler [added].

## 7. First-run checklist for the toolkit

Run once on a new engine version, on a scratch project:

1. `python3 ue_env.py --find` and `--preflight`: engine root, version, `editor_cmd`, Xcode, Metal
   Toolchain.
2. `ue_run.run_python` with a job that returns a value and one that raises, in modes `commandlet`
   and `editor`: the verdicts must be pass and fail.
3. `ue_run.launch_editor(..., mode="offscreen")`, `ue_mcp.wait_ready`, `ue_mcp.snapshot`, then
   `ue_mcp.diff` against the previous catalog.
4. `ue_review.screenshot` of a lit level, then `image_checks`, then look at it.
5. `ue_remote.loopback_only(port)` for the MCP port, and for 30010 and 30020 with Remote Control on.

On 5.9.0 on macOS (2026-12-28) steps 2 to 5 behaved as described. Step 5 found port 30020 (Remote
Control's WebSocket) open to the network by default: bind it to 127.0.0.1 before you continue.

## 8. Version changes in other domains that the blind test caught

Listed here because code written from memory hits them; the owner skill carries the procedure.

- scenario-unreal-materials: a Blendable GBuffer is a ceiling (every platform becomes Blendable, SM6
  included), Adaptive falls back per platform (5.7; material updates note). 5.8 compiles only
  connected, non-zero outputs (`r.Material.UseShaderCompilationParameters`), so "delete the node to
  strip shaders" is obsolete (wobQ8ZKQpbc [00:13:13]). Static Component Mask Parameter is obsolete:
  Channel Mask Parameter, or a dot product with a float3 of 1s and 0s (wobQ8ZKQpbc [00:42:35]). The
  Temporal Responsiveness node (5.7) is Experimental and needs
  `r.Velocity.TemporalResponsiveness.Supported=1`; sampler type errors after a texture swap: Clean
  Graph > Fixup Mismatched Samplers (5.7) (material updates note).
- scenario-unreal-world-building: `landscape.ForceLayersUpdate` is deprecated in 5.8: use the
  command `landscape.ForceLayersFullUpdate` (rn58 via deltas).
- scenario-unreal-performance: VSM receiver masks are the default for directional lights since 5.7;
  5.8 adds `r.Shadow.Virtual.DeferredInvalidationBudget`; 5.7 adds experimental `r.Nanite.PrimeHZB`
  passes against the camera-cut GPU hitch (optimization digest; Looman part 2).

## 9. Import and asset traps (run on 5.8.3 unless marked)

The owner skills carry the procedures; these are the ones an agent hits before it opens a skill.

- Interchange glTF and FBX arrive in centimeters, Z-up, with Nanite on and one convex hull [5.9],
  one mesh per node; `destination_name` is ignored for meshes (they land in
  `<dest>/<name>/StaticMeshes/`). OBJ arrives unconverted [5.9]. The MCP
  `StaticMeshToolset.ImportFile` takes `.glb` too [5.9]; the 5.8 `StaticMeshTools.import_file`
  refuses it; the legacy GLTFImporter plugin is in neither 5.8 nor 5.9.
- A preset duplicated from `DefaultAssetsPipeline` turns glTF materials into plain Materials;
  duplicate `DefaultGLTFAssetsPipeline` to keep material instances. In a commandlet duplicate with
  `AssetTools.duplicate_asset` (`EditorAssetSubsystem.duplicate_asset` fails on plugin content).
- Texture intake [5.9]: an ORM map lands with sRGB on; a Python import can take an LDR
  equirectangular sky for a normal map, while MCP `TextureToolset.ImportFile` detects no normal map
  at all; `.exr` becomes a cube only when the preset lists it.
- A commandlet's asset registry does not know `/Engine` or `/Interchange` content: load those by
  path. `get_dependencies` and `get_referencers` fail for assets created in the same session until
  the registry rescans, and no toolset tool triggers a rescan; use the Python registry call or a
  second process.
- Mesh facts: there is no mesh subsystem in a commandlet. Read LODs with `get_num_lods` and
  collision from `body_setup.agg_geom`; `get_simple_collision_count` reads 0 in the editor and -1 in
  a commandlet. Setting `lod_group` rebuilds LODs even in a commandlet. An OBJ without UVs logs an
  ensure.
- A project can log an error at every startup (one test project: a GameFeatureData error). Any
  commandlet then exits non-zero although the script succeeded. For a script, judge by its
  `UE_RESULT` envelope, as in section 2. For `DataValidation`, never judge by an output file: read
  its own summary line and every validator error, and set aside only the startup error you know.
- `ue_run` makes the `.uproject` path absolute (a relative one resolves against
  `Engine/Binaries/Mac`); keep log and boot paths free of spaces, since quoting of `-abslog=` with
  spaces is still **[not yet run]**.

- **A texture that is still compiling reads as 32x32 [5.9].** `blueprint_get_size_x` and `_y` answer
  with the placeholder's size right after an editor starts, so a size check passes a wrong texture.
  Read `blueprint_get_built_texture_size()`: it works the size out from the source and the settings.

## 10. Epic MCP tool traps (run on 5.8.3 unless marked)

Signatures are in `mcp-toolsets.md` and each domain's `mcp-<domain>.md`; these are the surprises
behind them.

- `SequencerTools.add_actors` returns `[]` until the sequence is open (`open_sequence`), then binds.
  It creates a transform track with one infinite section whose defaults are the actor's location. A
  second transform track or section overlaps that one and is weight-blended with it, so the keys
  read right and the played path is wrong (a path keyed -1000 to 1000 played as -1000, 8, 1000 only
  after the extra track was removed). Read the evaluated transform at several frames, not the keys.
- `SequencerTools.set_camera_cut_binding` builds `unreal.Guid(str)`, which 5.8.3 rejects. Set
  `CameraBindingID` through `ObjectTools.set_properties` instead.
- Two `unreal.Guid` objects for the same id are not `==` in 5.8.3 Python (they are [5.9]):
  `to_string()` compares right on both. `unreal.Guid("...")` is refused on both.
- `EditorAppToolset.CaptureViewport` wants its "optional" `captureTransform` and `annotations`
  passed. An offscreen editor's viewport is 424 x 40, so a capture without a camera follows that
  size; set the camera and resolution first.
- A Niagara `GetStackIssues` call refuses to run while a compile is in flight: wait until
  `bIsCompiling` is false. Setting a user parameter with a wrong type silently adds a stray
  override; check the name and type first.
- In a commandlet, plugin content needs `scan_paths_synchronous` before it is found, and the 57
  Niagara templates need `scan_paths` first.
- **Never duplicate `/Engine/Maps/Entry` with AssetTools.** Loading a level afterwards crashed the
  editor twice ("World Memory Leaks", because the copy still references the engine map) [5.9]; on
  5.8.3 the copy could not be saved. For an empty map use `LevelEditorSubsystem.new_level(path)`
  [5.9] and check its return value (`python-reliability.md`, section 5). After duplicating a project
  map, other levels load, but the copy does not: "has unsaved changes" [5.9]. For a variant of a map
  use `LevelEditorSubsystem.new_level_from_template(new, source)` [5.9].
- The cvar is `r.HeterogeneousVolumes.Allowed`; the `fx.Niagara.Debug.*` names are console commands,
  not cvars. Search cvars with `Engine.ConsoleSubsystem.SearchCVars` (5.8:
  `EditorAppToolset.SearchCVars`) rather than scanning the console log.
- Inside an `execute_tool_script` script, a failing `execute_tool` call stops the whole script with
  that error; `try` does not catch it. Keep a call that is expected to fail (a compile check, a
  refused import) as its own `call_tool`. Keys of one `set_properties` call apply in order, and a
  property can be refused until another one is set [5.9]: moving a texture off `TC_Normalmap` turns
  sRGB back off, so set compression first and sRGB after.
- A cvar exists only if `Engine.ConsoleSubsystem.GetCVarValue` (5.8: `ConsoleHelp`) knows it
  exactly; `SearchCVars` matches part of the name and returns near misses. Check the exact name
  before setting it.
- **An idle offscreen editor does not redraw the level [5.9]**, so Lumen keeps the light from before
  your edit (an interior read luma 0.44, then 0.06 after 150 drawn frames). Call
  `ue_review.redraw(150, done_file)`, wait for the file, then shoot in a later call.
- **One call, one visual state [5.9].** Turning a debug view on, shooting and turning it off in the
  same call captures the wrong view: the shot lands on a later frame. Use separate calls.
- **Never judge light on the MCP `Capture` tool [5.9]**: its Lit image has no Lumen bounce and its
  own exposure. Use `ue_review.screenshot`.
- Scripted screenshots: the HDR capture is taken after tone mapping, so for linear data use
  `r.BufferVisualizationDumpFrames`; `viewmode` commands do not change a scripted shot
  (`shadercomplexity` does nothing offscreen [5.9]), use ShowFlag overrides. `ProfileGPU` now prints
  a box-drawn table and may open a window: run it only in an editor you started offscreen.
- A property write that grows `PerInstanceSMData` leaves new instances at the actor origin while the
  count looks right (all of them [5.9], the last one on 5.8.3); write the array a second time and
  read positions back, not just the count. Actor bounds include a phantom 256 cm box around an empty
  root, so audit placement from instance transforms. A duplicated map cannot be saved with
  `save_assets`.
- Niagara: an edit made while the system still compiles may never compile, and a broken expression
  then saves as UpToDate [5.9]. After every edit, wait until `bIsCompiling` is false, then read the
  compile state. Editor Python sees no emitter handles or scripts of a Niagara system, only names
  and renderer materials; no Niagara tool creates a level. On 5.8.3 the MCP `SceneTools.load_level`
  refuses while the open level has unsaved changes. A refused toolset call inside
  `execute_tool_script` fails the script even in try/except.

## 11. Performance, gameplay and animation traps (run on 5.8.3 unless marked)

- Performance data [5.9]: a `-game` run of the launcher editor writes CSV profiles and hitch
  snapshots to the engine's per-user Saved folder; an open editor writes them to the project's. The
  log names the file. `GPU/<pass>` CSV columns need `r.GPUCsvStatsEnabled=1`; draw-call counters
  read 0 on Metal. Outside Play In Editor the CSV game thread time is one frozen value.
- `ProfileGPU` [5.9] without a threshold writes about 26,000 log rows. Its window opens even with
  `r.ProfileGPU.ShowUI 0` and pollutes the next profile. In `-ExecCmds` it fires on frame 1. In an
  idle offscreen editor it has no `Scene` node, even just after a redraw: profile a `-game` run.
- `TraceQuery` is not in the launcher builds: read `.utrace` files through the UnrealInsights
  command line.
- Not found on 5.9.0: `r.ShaderPrintEnable` (now `r.ShaderPrint`), `r.Nanite.ShowMeshDrawEvents`,
  `s.UnifiedTimeBudgetForStreaming.Enabled`. `r.Shadow.Virtual.ShowStats` still answers there; on
  5.8.3 it fires an ensure, use `r.Shadow.Virtual.Stats.Visible`.
- An imported mesh can arrive with Nanite on: `GetTriangleCount` then reads the fallback mesh [5.9].
- Niagara does not tick in an idle offscreen editor [5.9]: step the simulation, as
  `scenario-unreal-vfx` does. `image_checks` flags a few sparks over black as blank: look at the
  frame before you believe the flag.
- `AutomationTestToolset.RunTests` blocks until done, and a test that creates a world crashed a
  `-nullrhi` editor. `MergeActors` names the asset from `outputPath`, not from `name` [5.9].
  `spawn_actor_from_object` returns None in a commandlet. `GetLogEntries` on 5.8.3 needs
  `"category": ""`, although its schema marks it optional; `logCategory` is truly optional on 5.9.
- Blueprint DSL: members of a Blueprint made in the same session are not listed by
  `find_node_types`; write `Class|BPHero|GetCoins` (the Blueprint name without underscores). A
  function with the same name in a second Blueprint binds to the first one's; `read_graph_dsl` can
  print the wrong class name. Integer add is `(+ a b)` or `Utilities|Operators|Add`, which reads
  back as `Math|Integer|int+int` (not writable). A trigger's radius scales with its parent's
  smallest axis.
- Sequencer Control Rig needs the sequence open and returns true for unknown control names, so check
  the control exists first. Await `WaitForEvaluationAsync` before keying, or no key is stored [5.9].
  A Control Rig bake through `export_anim_sequence` returns true whatever it baked: some controls
  never reached the clip [5.9], and 5.8.3 held one pose. Key agent-made clips directly.
- A Python class stored in an asset keeps the path it was loaded from. Load it from the project's
  `Content/Python`: a render graph that took its callback from the skill's folder skipped it
  silently on the command line [5.9].
- A render queue manifest must sit under the project's `Saved` and be passed relative to it. Not
  found, the render does nothing and still exits 0 [5.9].
- Gameplay through MCP [5.9]:
  - `SetProperties` refuses native class defaults, and a bare `0` where the enum wants `"Channel0"`.
  - StateTree parameters written with `SetProperties` return true, but the tree default still plays:
    use `StateTreeEditingSubsystem` (`ue_gameplay.set_state_tree_parameters`).
  - A tool that returns a struct needs its field (`["widget"]`).
  - Navigation data registers a few ticks after its volume is placed: read it in a second script.
  - A new Python test file needs an editor restart. An unknown test name gives total 0, not an
    error.
  - `load_level` refuses to open a level that has unsaved changes of its own, such as a fresh
    duplicate: save it first.
- PIE runs headless (a coin pickup test went from 0 to 3 in a headless PIE); Control Rig is not
  evaluated there for a bake.
