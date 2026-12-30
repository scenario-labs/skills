---
name: scenario-unreal-expert
description: "Use when an agent drives Unreal Engine 5.9 (or 5.8) on a Mac for any task: editing a project through Epic's Unreal MCP toolsets (list_toolsets, describe_toolsets, describe_tools, call_tool, execute_python), Editor Python in a headless or open editor, Remote Control, console commands and cvars; when a call or script written for 5.8 breaks on 5.9 (Toolset not found, describe_toolset or ProgrammaticToolset gone, renamed tools, slowTaskInProgress), or a 5.8 script fails (execute_tool_script has no unreal module, EditorLevelLibrary, Substrate materials black); when an offscreen editor exits at launch (missing Metal Toolchain); when work must be judged by numbers and a screenshot before it is called done; when generated assets must land in a project; or when a brief must go to the right scenario-unreal-* specialist. Works with Epic's own skills."
license: MIT
---

# Unreal expert (technical director and agent protocol)

Expert Unreal work is a loop run against numbers: set the budget, build one stage, measure it, look
at it, fix it, then advance. An agent without a mouse gets there by choosing the right channel for
each action, working like the Details panel (one transaction, explicit saves), paying for as little
tool schema as the task needs, and never trusting its own eyes alone. This skill is the protocol,
the shared toolkit in `scripts/`, and the map to the team. Target: UE 5.9 on macOS Apple Silicon;
5.8 differs where a line says so. If a sibling skill named here is missing from your available
skills, load it with `skill_get` (Scenario MCP) or ask the user to install it
(https://github.com/scenario-labs/skills#install); unattended, proceed from tool schemas and flag
the gap.

**Status (2026-12-28):** run on 5.9.0 on a Mac (macOS 27.3, Apple silicon): the MCP client and
Python tool, headless and offscreen editors, screenshots, a still, audits, saves and undo. The
pipeline skill packaged a Mac build. Not yet run on 5.9: Python Remote Execution,
`ue_run.run_commandlet` and `run_uat`, Windows, Linux. Facts marked 5.8.3 were not rerun.

## 1. Pick the channel (details: [`references/channels.md`](references/channels.md))

- **Structured edits an Epic toolset covers** (actors, assets, material graphs and instances,
  Blueprints, UMG, Sequencer, PCG, Niagara, tests, logs, captures): **Epic Unreal MCP**, section 2.
- **Loops, audits, anything toolsets lack, with an editor open**: **`execute_python` on the same MCP
  server** (5.9). The toolkit modules import there after
  `sys.path.insert(0, "<this skill>/scripts")`. On 5.8 there is no such tool:
  `ue_env.install_python_toolset(project)` adds a `run_python` tool (opt-in, unsafe), or use
  [`ue_remote.PythonRemote`](scripts/ue_remote.py) after
  [`ue_env.enable_remote_execution(project)`](scripts/ue_env.py). On macOS and Linux that binds
  0.0.0.0, which lets any host on the local network run code: say so first.
- **Audits, imports, batch edits, validation, no editor open**: a **headless commandlet**,
  [`ue_run.run_python(uproject, script)`](scripts/ue_run.py).
- **A rendered frame without a window**: an editor you own,
  `ue_run.launch_editor(uproject, mcp_port=N, mode="offscreen")`, or
  `ue_run.run_python(..., mode="latent")`.
- **Property batches on known objects, presets**: Remote Control (function calls refused by
  default).

Rules that hold for every channel: check `ue_run.editor_processes(uproject)` first and never start a
second editor on a project that is open; never kill or relaunch an editor you did not start; no
windows and no sound (the toolkit adds `-RenderOffscreen -nosound`); a new MCP port per launch;
state on disk is the truth, so save before stopping an editor.

## 2. Epic MCP protocol (5.9)

The Unreal MCP plugin and All Toolsets are on by default and the server starts with the editor (port
8000). An editor you launch gets its own port. `tools/list` shows four meta-tools: `list_toolsets`,
`describe_toolsets(toolset_names, include_schemas)`, `describe_tools(tool_names)`,
`call_tool(toolset_name, tool_name, arguments)`. On 5.8: both plugins and the server start are
opt-in, `describe_toolset` always returns every schema, and most toolsets have other names
([`references/mcp-toolsets-5.8.md`](references/mcp-toolsets-5.8.md)).

1. **Find the tool, then read only its schema.**
   [`references/mcp-toolsets.md`](references/mcp-toolsets.md) lists the 119 toolsets with owner
   skill, the 5.8 renames, struct shapes and core signatures; each specialist's
   `references/mcp-<domain>.md` has tested recipes. Then `describe_tools` for the few tools you
   call. `include_schemas: true` on a large toolset costs up to 134,000 tokens (Control Rig in
   Sequencer, Niagara system, IK retarget ops). After an engine update run
   [`ue_mcp.snapshot`](scripts/ue_mcp.py) and [`gen_toolset_map.py`](scripts/gen_toolset_map.py).
2. **Read the engine's own skill for the domain.** `ToolsetRegistry.AgentSkillToolset`:
   `ListSkills`, then `GetSkills(skillPaths=[...])`. 5.9 has 85, from Blueprints to MetaSounds. Read
   them, do not copy them. When Epic's own Claude Code plugin is installed, follow its MCP skill for
   the protocol and use this one for craft, budgets and checks.
3. **Pass references as the engine returned them.** Object arguments are
   `{"refPath": "<path from a previous call>"}`. Results come as `{"returnValue": ...}`; errors have
   `isError: true` and a reason, and a wrong name comes back with the closest ones. Read
   `Engine.LogSubsystem.GetLogEntries` before retrying a call that failed without a clear message.
   "Running a slow task": the editor is still loading, wait and retry (`ue_mcp.wait_ready`).
4. **Batch.** Four or more calls in a row go through one `execute_python` script (toolset
   `editor_toolset.toolsets.python_scripting.PythonScriptingTools`, argument
   `script: {"content": "...", "language": "Python"}`):
   - It runs real editor Python with `unreal`, and `await call_tool("Toolset.Tool", arg=value)` for
     toolset tools. A failed call raises, so `try` works.
   - It returns the last expression. `print` goes to the log. Every call starts with no variables.
   - `time.sleep`, `subprocess.run` and star imports are refused: use `await asyncio.sleep(s)`.
   - It has full access to the machine, like any Python: run only code you wrote or read.
   - On 5.8 the batch tool is `ProgrammaticToolset.execute_tool_script`, a sandbox without `unreal`;
     step 5 uses `AssetTools.save_assets`, `ObjectTools`, `SceneTools` and `ActorTools`.
5. **Save and verify from disk.** `AssetToolset.SaveAsset` (and the level) before any stop; read the
   result back with `ObjectToolset`, `LevelToolset` or `ActorToolset`; check logs; capture a frame
   ([`ue_review.screenshot`](scripts/ue_review.py) in an offscreen editor, where
   `SceneCaptureToolset.CaptureEditorViewport` fails) and run `ue_review.image_checks`. Calls from
   separate sessions run concurrently: serialize calls that depend on each other.
6. **When no toolset covers it**, use Python instead of looping after the same error twice. Foliage
   painting and Fracture Mode have no toolset.

## 3. The expert loop

**Name the engine call behind every toolkit call**, in plans as in reports: a reader without
`scripts/` must be able to check each step. Write `ue_review.screenshot(p, 1920, 1080)`
(`AutomationLibrary.take_high_res_screenshot`, fallback `HighResShot 1920x1080`), cvars and console
commands literally, and close with **Verified** (what ran, with the number, log line or frame that
proves it) and **Assumed** (not run in Unreal, [verify] names, defaults taken). Mapping and
template: [`references/toolkit-map.md`](references/toolkit-map.md).

1. **Brief in numbers.** Platform and device class; frame budget in ms per thread and GPU (16.67 at
   60 fps, 33.3 at 30; Ari Arnbjornsson, GuIav71867E [00:03:53]); output resolution and upscaler;
   scale (world size, actors, NPCs); gameplay or cinematic; references. When silent, take the domain
   skill's default and write it down.
2. **Preflight.** `ue_env.preflight()` (chip, macOS, Xcode, Metal Toolchain),
   `ue_env.find_project()` (plugins, path spaces), and the project settings that change the plan:
   `r.Substrate`, Lumen, VSM, Nanite, hardware ray tracing (`ue_env.read_ini_value`, or the probe).
   A bare project is not "new project" defaults: `r.Substrate` reads 0 without config. Upgraded
   projects keep old renderer settings.
3. **Build one stage** with small idempotent steps: get-or-create by path, mark what you create, one
   transaction per logical operation, explicit saves.
4. **Measure.** [`ue_audit.verdict`](scripts/ue_audit.py) for content; `stat unit` to classify
   (Frame, Game, Draw, GPU, RHIT), then Insights (lean capture for "are we on budget", rich with
   `-statnamedevents` for "why", about 20% overhead, C-AjCqjKRSs [00:11:27]);
   [`ue_stat.budget_check`](scripts/ue_stat.py) on CSV profiler files. Profile a cooked Development
   or Test build on target hardware; this Mac is a proxy for a console. Measure before any rewrite
   (VMZftEVDuCE [00:16:33]).
5. **Look AND check.** Screenshots from fixed camera bookmarks or an MRG still, opened with the
   image reader. An idle offscreen editor does not draw, so after any light, sun or camera change
   call `ue_review.redraw(150, done_file)` and wait for the file, or Lumen shows the old light. Then
   `ue_review.image_checks`: Epic's lighting agent approved an all-white frame (lDf_y-YPELo
   [00:17:29]), and an empty map screenshots as all black. `review_images` gives flags and a contact
   sheet in one call. Judge with the domain skill's `references/critique.md`. After a render, look
   for the on-screen exposure-range warning; an MRG frame that differs from the viewport: suspect
   Game Overrides first (fVg5ihB8Wdc [00:03:33]).
6. **Fix before advancing**, one change at a time, with `ue_review.compare` for before and after
   parity from the same views.
7. **Deliver with evidence**: saved assets and levels, audit and stat JSON, the frames you looked at
   with their checks, the Verified and Assumed lists.

Never report a level, material, shot or build as done without numbers and a frame you looked at.

## 4. Generated assets

Assets made with Scenario MCP arrive as GLB or FBX meshes, PNG or EXR textures, equirectangular
skies and audio. They are finished in this team's skills, not in the generator: scale and axes on
import, texture roles and sRGB flags, collision, LODs and Nanite, naming and folders. Route them to
`scenario-unreal-pipeline-automation` (import and validation, intake rules in its
`references/generated-assets.md`), then `scenario-unreal-materials` (PBR hookup, masked or packed
maps), `scenario-unreal-lighting-rendering` (skies and HDRIs, its `references/generated-skies.md`)
or `scenario-unreal-world-building` (placement).

## 5. Persona pipelines

| Brief                              | Chain                                                                                                                                       | Deliverable                            |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| Open world or level                | scenario-unreal-world-building, scenario-unreal-materials (landscape, RVT), scenario-unreal-lighting-rendering, scenario-unreal-performance | streamed level, HLODs, budget report   |
| Outdoor place: plants              | scenario-unreal-vegetation                                                                                                                  | judged plot                            |
| Building from a plan               | scenario-unreal-buildings                                                                                                                   | style sheet, plan, checked building    |
| Sculpted fantasy tree              | scenario-unreal-fantasy-trees (when native PVE growth falls short)                                                                          | fitted crown, test plant               |
| Regional map or world plan         | scenario-unreal-cartography                                                                                                                 | region sheets, checked map, layers     |
| Village, town or site plan         | scenario-unreal-sites                                                                                                                       | site plan walked in gray volumes       |
| Stone, vaults, glass, statues      | scenario-unreal-stone                                                                                                                       | checked stone pieces, laid             |
| Timber house, roof, joinery        | scenario-unreal-timber                                                                                                                      | checked timber pieces, laid            |
| Aged, ruined or overgrown building | scenario-unreal-ruins                                                                                                                       | wear settings, checked ruin            |
| Material kit                       | scenario-unreal-materials, then scenario-unreal-lighting-rendering (test bench), scenario-unreal-performance (shader cost)                  | masters, instances, permutation audit  |
| Lit interior or hero still         | scenario-unreal-lighting-rendering (scenario-unreal-materials for emissives), scenario-unreal-cinematics for MRG output                     | gameplay lighting at budget, EXR still |
| Gameplay prototype                 | scenario-unreal-gameplay, scenario-unreal-animation, scenario-unreal-vfx for abilities, scenario-unreal-performance                         | playable map, automation tests         |
| Character from Maya                | scenario-unreal-pipeline-automation (import), scenario-unreal-animation, scenario-unreal-gameplay                                           | retargeted, locomotion-ready character |
| Trailer                            | scenario-unreal-cinematics (scenario-unreal-animation, scenario-unreal-lighting-rendering)                                                  | Sequencer shots, reviewed renders      |
| VFX or destruction                 | scenario-unreal-vfx, scenario-unreal-performance                                                                                            | systems within budget                  |
| Batch import and build             | scenario-unreal-pipeline-automation, scenario-unreal-performance (packaging)                                                                | report, validated package              |
| Frame-rate rescue                  | scenario-unreal-performance, routing fixes to owners                                                                                        | proof capture, parity frames           |

**Handoff contract:** saved assets in a named folder, the `ue_audit.verdict` for the receiver's
profile with no error, stat or trace numbers when performance matters, the frames the sender looked
at with their `image_checks`, each toolkit call with its engine call, and the Verified and Assumed
lists. Units are centimeters, Z-up. Sister teams: scenario-maya-expert (1 unit = 1 cm, Y-up in
Maya), scenario-zbrush-expert, scenario-blender-expert (FBX through scenario-blender-export);
scenario-3d for generated meshes to finish.

## 6. Shared toolkit (`scripts/`)

Import: `import sys; sys.path.insert(0, "<this skill>/scripts")`. `PythonRemote.call` adds that
folder in the editor for one call.

- `ue_env.py`: `find_engine(version=None)` (editor, editor_cmd, uat, version; `UE_ROOT` override),
  `find_project(path)`, `preflight()`, `plan_plugins` / `enable_plugins` (timestamped backup),
  `enable_remote_execution`, `install_python_toolset`, `set_ini_values` (backup first),
  `read_ini_value`, `xcode_status`, `metal_toolchain`.
- `ue_run.py`:
  `run_python(uproject, script, args=None, map=None, timeout=1800, mode="commandlet"|"editor"|"latent", strict=False, lock_check="warn")`
  returns the `UE_RESULT` envelope plus log scan and `warnings`; job side `result(obj)`, `args()`,
  `in_commandlet()`, `to_jsonable()`, `wait_for_registry()`; `run_commandlet`, `run_uat`,
  `build_buildcookrun`, `launch_editor(mcp_port=, mode="headless"|"offscreen"|"window")`,
  `stop_editor`, `editor_processes`, `scan_log`, `parse_ue_result`.
- `ue_remote.py`: `PythonRemote().open/exec/call/close`,
  `RemoteControl(host, port).info/describe/get_property/set_property/call/batch/search_assets/console`
  (errors carry fix hints), `McpHttp().health()`, `loopback_only(port)`, `multicast_self_test()`,
  `pie_path`, `cdo_path`.
- `ue_mcp.py`: a client for Epic's MCP server (`Mcp().connect/toolsets/describe/call/python`),
  `wait_ready`, `snapshot(m, dir)`, `diff(old, new)`, `big_toolsets(index)`, `reachable(m)`. Use it
  for scripted checks and catalog snapshots; your own MCP client does the normal work.
- `gen_toolset_map.py`: turns a snapshot into signature lines
  (`name(arg: type, optional?: type) -> return`).
- `ue_review.py`: in editor `set_camera`, `redraw`, `screenshot`, `wait_screenshot`,
  `screenshot_views`, `camera_views_from_actors`, `render_still` (MRG or MRQ preset, own queue),
  `wait_render`; offline `image_checks`, `image_verdict`, `compare`, `contact_sheet`,
  `review_images`, `wait_for_file`, `build_render_command`.
- `ue_audit.py`: in editor `audit_assets(paths, rules, profile)`, `collect_facts`; anywhere
  `evaluate`, `build_report`, `verdict(report, "game"|"cinematic"|"mobile"|"prototype")`; Epic
  prefixes, texture size and compression, Nanite, collision, LODs, slots, instance parents, Custom
  HLSL, After-DOF translucency, redirectors.
- `ue_stat.py`: `parse_stat_unit`, `parse_csv_profile` + `csv_frames`, `parse_jsonl` +
  `sniff_schema` + `trace_frames` + `timer_totals`, `budget_check(frames, target_ms)`, `bound_by`,
  `summarize`.

Domain skills add `scripts/ue_<domain>.py`; they never copy these.

## 7. Top 5.9 traps (full list: [`references/ue-5.9-traps.md`](references/ue-5.9-traps.md))

- **5.8 MCP names fail on 5.9**: most toolsets were renamed, tools are PascalCase, arguments
  camelCase (toolsets with a lowercase path keep `snake_case`). Look the old name up in
  `references/mcp-toolsets.md`, "Renamed since 5.8.3".
- **An offscreen editor that exits at launch** on a Mac usually lacks the Metal Toolchain:
  `ue_env.preflight()` says so. Ask the user to run `xcodebuild -downloadComponent MetalToolchain`.
- **`EditorLevelLibrary` and `EditorAssetLibrary` are the old API**: `EditorActorSubsystem`,
  `LevelEditorSubsystem`, `UnrealEditorSubsystem`, `EditorAssetSubsystem` via
  `unreal.get_editor_subsystem`. `unreal.ObjectRedirector` does not exist (match the asset class
  name `ObjectRedirector`). `set_level_viewport_fov` needs the key from
  `get_active_viewport_config_key()`. `unreal.Rotator(1, 2, 3)` is roll, pitch, yaw. `load_level`
  discards unsaved changes. `new_level` returns False when the level exists and the old map stays
  open, often one of the engine's: check that the open map is yours, under `/Game/`, before
  `save_current_level`. `delete_asset` force-deletes and may clear undo; `destination_name` is
  ignored under Interchange.
- **Substrate defaults depend on project age**: on for projects created in 5.7+, legacy for upgraded
  ones until opted in; Substrate materials render black with it off; no Metallic pin. Read
  `r.Substrate` before authoring.
- **Plugins decide which classes exist**: `MoviePipelineQueueSubsystem`,
  `MoviePipelinePrimaryConfig`, `MovieGraphConfig` are missing without the `MovieRenderPipeline`
  plugin; `ue_env.plan_plugins` first.
- **Mac feature support**: Apple Silicon only; Nanite and VSM Beta on M2+; Lumen HWRT and MegaLights
  Experimental on M2+; path tracing via Metal, macOS 26.4+. Xcode: 26.1.1 is the one version every
  Epic source accepts for 5.9; verify a C++ build on any other.
- **MRG renames**: Movie Render Graph Production Ready, new features graph-only, MRQ presets legacy,
  queue default "Basic"; `set_graph_preset()` for graph jobs; end frames exclusive; H.264 node
  Windows only.
- **Remote Control defaults**: the server may start with the editor ('Auto Start Web Server'), so
  probe 30010 before `WebControl.StartServer`; a `-nullrhi` editor does not run it. Remote function
  calls and console commands are refused until allowed. HTTP binds 127.0.0.1, but **the WebSocket
  server (30020) binds every interface**: set its address in `Config/DefaultRemoteControl.ini`
  before enabling the plugin. Opening `DefaultBindAddress` to the LAN likely exposes the
  unauthenticated MCP server too.

## 8. macOS specifics

- Launcher installs land in `/Users/Shared/Epic Games/UE_5.9/`; the editor is
  `Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor`, the headless binary
  `Engine/Binaries/Mac/UnrealEditor-Cmd`; UAT is `RunUAT.sh`; cook platform `Mac`.
- Keep the Unreal project in a path without spaces (Allar style guide); the toolkit stages jobs in a
  space-free folder anyway.
- Metal only: DX11, DX12 and Vulkan tips do not apply; RenderDoc does not support Metal, use Xcode's
  Metal debugger; Metal System Trace shows shader compiles and thermal throttling that invalidate
  captures (ufPtQEtk-RQ [00:14:06], [00:18:17]). Insights memory callstacks are not listed for Mac.
  Outside Insights, the Mac sampling profiler is Instruments Time Profiler.
- Docs show Ctrl shortcuts and Windows paths: translate to Cmd and POSIX paths. A MacBook has no
  numpad: rebind the Gameplay Debugger's numpad category keys.

## References

- `references/channels.md`: the channels with rules, the capability matrix, write locks, ports and
  cleanup.
- `references/mcp-toolsets.md`: the toolsets of 5.9.0 (section 2). `references/mcp-toolsets-5.8.md`:
  the same for 5.8.3.
- `references/ue-5.9-traps.md`: what 5.9 changed, every older change that breaks remembered code or
  old tutorials, with sources, and the first-run checklist. Load before writing code from memory.
- `references/toolkit-map.md`: the mapping and the report format (section 3).
- [`references/python-reliability.md`](references/python-reliability.md): `unreal` module idioms and
  procedures (subsystems, paths, transactions, saving, get-or-create, marking what you create, the
  write lock and source control, latent work, imports, raw screenshot loop).
- [`references/sources.md`](references/sources.md): every source, with credentials, URLs and best
  timestamps.
- [`scripts/agent_python_toolset.py`](scripts/agent_python_toolset.py): a project-local MCP toolset
  that runs Python in the open editor, for 5.8.
