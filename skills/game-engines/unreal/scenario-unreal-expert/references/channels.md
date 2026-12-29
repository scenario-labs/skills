# Execution channels: which door into the engine, and how to open it safely

Evidence: "5.9" entries ran on UE 5.9.0 (macOS 27.3, Apple silicon) on 2026-12-28. "5.8.3" entries
ran there on 2026-10-21 and not on 5.9. "Not yet run" means neither.

## Choose in this order

1. **Is an editor already open on this project?** Check with `ue_run.editor_processes(uproject)`. If
   yes, never start a second one on it and never kill it: use its MCP server or its Python channel.
   If you did not start it, you do not stop it.
2. **Editor closed, edits and audits only:** headless commandlet (`ue_run.run_python`). No window,
   no GPU, about 13 to 16 s per job on a blank project (5.9.0).
3. **Editor closed, you need Epic's toolsets or a rendered frame:** start one you own with
   `ue_run.launch_editor(uproject, mcp_port=N, mode="headless" | "offscreen")`. `offscreen` renders
   without a window and without taking focus; `headless` has no renderer (no screenshots, no lit
   viewport). Use a new port each launch. Save before `stop_editor`. Across separate shell calls,
   write the handle's `pid` and `command` to a JSON file at launch and pass them to `stop_editor`
   later.
4. **Something no toolset covers:** `execute_python` in the running editor (below), or a headless
   job.

**No project yet:** `ue_env.new_project(folder, name)` writes a blank project with the rendering
settings of the New Project dialog. A project without them has no Lumen, and its exposure limits are
not in EV100.

Never open a visible window, play sound, send keystrokes, or `kill` a process you did not start. A
plain `UnrealEditor ... -ExecCmds=...` launch opens a window; the toolkit adds
`-RenderOffscreen -nosound` for you, so go through `ue_run`.

## The channels

Each channel: what it is for, then its rules.

- **Epic Unreal MCP** (plugin `ModelContextProtocol`, Experimental; toolsets from `AllToolsets`),
  your MCP client via `.mcp.json`.
  - For structured edits covered by shipped toolsets (actors, level, assets, materials, Blueprints,
    UMG, Sequencer, PCG, Niagara, animation), in the open editor.
  - 5.9: both plugins are on by default and the editor starts the server on port 8000
    (`bAutoStartServer=True` in `BaseEditorPerProjectUserSettings.ini`). A project can still turn
    them off: check with `list_toolsets`. A commandlet starts no server unless told to.
  - An editor you launch: `-ModelContextProtocolStartServer -ModelContextProtocolPort=N`, a new port
    each time. It listened 18 to 23 s after a headless launch of a blank project. 5.8 needs these
    flags, or the console command `ModelContextProtocol.StartServer`, and both plugins enabled.
  - While the editor loads or compiles it answers "running a slow task" (or HTTP 400
    `slowTaskInProgress`): wait and retry (`ue_mcp.wait_ready`).
  - `tools/list` shows four meta-tools: `list_toolsets`, `describe_toolsets`, `describe_tools`,
    `call_tool`. 5.8 has three, with `describe_toolset`.
  - Calls from separate sessions run concurrently (5.9: four 2 s scripts finished in 2.1 s; same on
    5.8.3): serialize calls that depend on each other.
  - Loopback by default, no authentication: any local process can use it. A project whose
    `[HTTPServer.Listeners] DefaultBindAddress` is `0.0.0.0` likely exposes it, and `run_python`, to
    the network [verify]: check with `ue_remote.loopback_only(port)`. Protocol, batching, sizes:
    SKILL.md section 2 and `references/mcp-toolsets.md`.
- **Python over the MCP server** (5.9:
  `editor_toolset.toolsets.python_scripting.PythonScriptingTools`).
  - `execute_python(script={"content": code, "language": "Python"})`, or `ue_mcp.Mcp.python(code)`.
    For loops, audits, screenshots, batches, and everything toolsets lack.
  - Full `unreal` module, Python 3.13. Top-level `await` works, and
    `await call_tool("Toolset.Tool", arg=value)` calls any toolset tool. A failed call raises an
    exception that `try` catches.
  - A reference comes back as `{"refPath": path}`. `unreal.find_object(None, ref["refPath"])` turns
    it into the `unreal` object; `obj.get_path_name()` goes the other way.
  - It returns the value of the last expression. `print` goes to the log only. Each call starts with
    an empty namespace, while imported modules stay loaded.
  - Refused before running: `time.sleep`, `subprocess.run`, blocking network calls, star imports,
    imports inside a function. Use `await asyncio.sleep(s)`, during which the editor ticks.
  - File writes and `sys.path.insert` work, so toolkit modules import there. It is not a sandbox.
  - `search_symbols` and `get_symbol` in the same toolset look up the `unreal` API.
- **Python Remote Execution** (`ue_remote.PythonRemote`).
  - For an open editor without the MCP server. On 5.9 prefer `execute_python`: same power, loopback
    only. Run on 5.8.3; not yet run on 5.9.
  - Both Epic's `remote_execution.py` and our fallback client connect, execute statements and files,
    report failure. Full `unreal` API; the editor ticks between calls. One call = one named
    transaction that reports what it did.
  - Needs `ue_env.enable_remote_execution(project)` (writes `bRemoteExecution`, bind address and TTL
    0 to `Config/DefaultEngine.ini`, with a backup) and an editor restart.
  - The multicast bind address must match the OS, in the editor and in the client. Windows: Epic's
    default `127.0.0.1`. macOS and Linux: `0.0.0.0`, since a socket bound to `127.0.0.1` never
    receives the group's datagrams (editor run on macOS; socket test on Linux).
  - **Security.** Any local process that can reach the multicast group can run code in the editor.
    With `0.0.0.0` the editor also listens on the network interface, so any host on the local
    network can run code in it: TTL 0 limits what the editor sends, not what it receives. Opt in per
    project, say so to the user, and use it only on a trusted network or behind a firewall that
    drops inbound UDP 6766 from other hosts. Prefer the MCP channels (loopback) when they are
    enough.
- **Project-local Python toolset on the MCP server** (`ue_env.install_python_toolset`), for 5.8.
  - Adds `agent.AgentPythonToolset` with `run_python(code)`: persistent namespace, captured output,
    `result` variable, traceback on error. Run on 5.8.3, and it still registers and runs on 5.9.0.
  - On 5.9 use `execute_python` instead, unless you need variables to persist between calls.
  - Editor restart needed after install. The toolset registry does not exist in 5.6 or 5.7.
  - Unsafe by design (arbitrary code over an unauthenticated port, loopback unless the bind address
    above was changed): throwaway or trusted projects only; say so before installing.
- **Headless commandlet** (`ue_run.run_python`, `UnrealEditor-Cmd <uproject> -run=pythonscript`).
  - For audits, imports, batch edits, validation, CI, when no editor has the project open.
  - No level loaded (`map=` loads one), fewer modules, no rendering.
  - The boot waits for the Asset Registry (`get_asset_registry().wait_for_completion()`); a job
    passes only on its boot's job-id `UE_RESULT` line, never on the exit code (a good run can exit
    1).
  - A commandlet that saves must not touch a project an open editor has loaded: the editor holds a
    write lock (Jamie Dale, 0guOMTiwmhk [01:17:18]). `-nosound` is added by `ue_run`.
- **Full editor, one shot** (`mode="editor"`: `-ExecutePythonScript`; `mode="latent"`: ticking boot
  that quits after).
  - For jobs needing full modules; latent: screenshots and renders without a running editor.
  - `-ExecutePythonScript` shuts down right after the script, so nothing ticks; `ue_run` adds
    `-ScriptErrorsAreFatal` (5.5) so a failing script fails the process.
  - Latent jobs are generators: `yield` = one tick. Both run with `-RenderOffscreen` unless
    `window=True`.
- **Remote Control API** (`ue_remote.RemoteControl`, 127.0.0.1:30010).
  - For batched property writes on known objects, live presets, `-game` builds.
  - The server may start with the editor (setting 'Auto Start Web Server'): probe with
    `RemoteControl().info()`, then `WebControl.StartServer` only if nothing answers. A `-nullrhi`
    (headless) editor does not start it (5.9.0): launch offscreen for this channel.
  - HTTP (30010) binds 127.0.0.1. **The WebSocket server (30020) binds 0.0.0.0 by default**, so
    enabling the plugin opens a port to the local network at the next editor start (run on 5.9.0:
    `lsof` shows `*:30020`). Close it before launching: `Config/DefaultRemoteControl.ini`, section
    `[/Script/RemoteControlCommon.RemoteControlSettings]`,
    `RemoteControlWebsocketServerBindAddress=127.0.0.1`. The same lines in `DefaultEngine.ini` do
    nothing. Check with `ue_remote.loopback_only(30020)`.
  - **Remote function calls are refused by default** since 5.8 (HTTP 400, "not allowed by remote
    control settings"); allow them under 'Custom Allowed Remote Function Calls' or 'Allow Any Remote
    Function Call'. `ExecuteConsoleCommand` also needs 'Allow Console Command Remote Execution', a
    separate setting.
  - Property reads and transactional writes work without any setting (5.9.0). C++ names,
    `WRITE_TRANSACTION_ACCESS` for undo, public EditAnywhere properties only.
- **Console and cvars**.
  - For stats, view modes, quality switches, `HighResShot`.
  - From Python `unreal.SystemLibrary.execute_console_command(world, cmd)`;
    `Engine.ConsoleSubsystem` over MCP (`GetCVarValue`, `SetCVarValue`, `SearchCVars`,
    `RunConsoleCommand`; 5.8: `EditorAppToolset.SearchCVars`); at launch `-DPCVars=` (before init,
    overrides read-only cvars; Profiling with Purpose, C-AjCqjKRSs [00:14:13]), not `-ExecCmds`.
  - Restore what you change. `r.Shadow.Virtual.ShowStats` was renamed
    `r.Shadow.Virtual.Stats.Visible`.
- **Commandlets and UAT** (`ue_run.run_commandlet`, `run_uat`).
  - For `DataValidation`, `ResavePackages -fixupredirects`, `WorldPartitionBuilderCommandlet`,
    `BuildCookRun`.
  - Headless; parse the log (`ue_run.scan_log`). Not yet run here except through
    `-run=pythonscript`.

## Capability matrix (5.9.0)

"MCP" names toolsets from the live 5.9.0 catalog (119 toolsets, 2,354 tools; 5.8.3 names in
`mcp-toolsets-5.8.md`). "Python" is `execute_python` in a running editor, or a headless commandlet
unless the line says otherwise. Behavior is run where the domain skill's recipe says so.

- **Actors, assets, properties**: MCP `ActorToolset`, `LevelToolset`, `AssetToolset`,
  `ObjectToolset`. Python: yes (load the level first in a commandlet). Remote Control: public
  EditAnywhere properties.
- **Material instances**: MCP `MaterialInstanceToolset`. Python: yes. Remote Control: properties.
- **Material graphs**: MCP `MaterialToolset`. Python: `MaterialEditingLibrary`, partial, some pins
  unexposed (Matt Oztalay, m6mJ9r7ytks [00:13:39]).
- **Blueprint graphs, widgets**: MCP `BlueprintToolset`, `BlueprintDslToolset` (graphs as text),
  `WidgetBlueprintEditorSubsystem`. Python: `BlueprintGraphEditor` subsystem [scope not yet run].
- **Niagara emitters and modules**: MCP `NiagaraToolset_System` (121k tokens with schemas). Python:
  no emitter or module editing.
- **PCG graphs**: MCP `PCGToolset`, `PCGSpatialToolset`, `PCGEditorSubsystem`. Python: graph API
  [not yet run].
- **Sequencer**: MCP `LevelSequenceEditorSubsystem`, `MovieScene*Extensions` and siblings. Python:
  the `LevelSequence` API.
- **IK Rig and retargeting**: MCP `IKRigToolset`, `IKRetargeterToolset` and siblings (new in 5.9).
- **Screenshots, stills, PIE**: MCP `SceneCaptureToolset`, `EditorAppToolset` (`CaptureAssetImage`,
  PIE tools). Python: yes. All need an offscreen or windowed editor; a commandlet renders nothing
  (use `mode="latent"` or the `-game` render command line).
- **Landscapes**: no MCP toolset. Python: `LandscapeEditorSubsystem` on 5.9 (create, heightmap,
  sculpt layers; `scenario-unreal-world-building`); none on 5.8.
- **Foliage paint, Fracture Mode**: no MCP toolset. Scatter with PCG or instances instead of the
  brush; fracture through the Dataflow toolsets [not yet run] or by hand.
- **Automation tests**: MCP `AutomationTestToolset`; console `Automation RunTests <name>` [not yet
  run].
- **Profiling**: MCP `PerfToolset.*` (CSV, GPU, memory, stats; new in 5.9).
- **Cook, package, validate**: UAT or a commandlet. Cooking inside the editor process is deprecated
  (5.7) and off by default (`bDisableCookInEditor`), still present in 5.9.

## Graph editors and viewport tools, substitutes

Blueprints: logic in C++ (code project, Xcode) with data-only Blueprints, or `BlueprintToolset` when
the graph is the deliverable; template Blueprints duplicated and their defaults set; never 150 Delay
nodes or unjustified Event Tick (k0tgmrBuIJc [00:56:45], [00:57:19]). Materials: instances of
approved masters; node graphs through `MaterialToolset`, never a whole-HLSL Custom node unless
required (k0tgmrBuIJc [00:39:27]). Niagara: duplicate template systems, set user parameters; the
toolset can build emitters (read the engine's Niagara skills through `AgentSkillToolset` first).
PCG: compose Epic's primitives and example graphs (lDf_y-YPELo [00:05:20]). Control Rig: its "Copy
Python Script". Sculpting, painting, fracturing: heightmap import, PCG, Dataflow graphs, or a human
step, said plainly.

## Write locks and source control

`ue_run` lists UnrealEditor processes holding the project (`ps`); pass `lock_check="refuse"` for
jobs that save. Since 5.8 the PythonScript commandlet enables source control before the script, so
saves can check out [verify with Perforce]; `ResavePackages` needs `-autocheckout` (redirectors
doc). Stop when a file you must edit is not checked out (Bardoux, MjjkWH0eT3U [00:55:27]). OFPA
changelists are submitted from inside the editor: partial submits leave dangling references (World
Partition doc). Content a builder regenerates, such as PCG partition actors, stays out of
changelists (TbNZ4GKaTow [00:26:23]).

## Ports, processes, cleanup

- One MCP port per launch (a port freed by a killed editor can refuse to bind again: "HttpListener
  unable to bind"). `launch_editor` returns a handle; `stop_editor(handle)` sends SIGTERM to its
  group, SIGKILL only after a timeout.
- A headless MCP editor is about 3 to 5 GB of RAM: stop it when the task is done.
- State on disk is the truth: an editor stopped before saving loses its work. Save through
  `AssetToolset.SaveAsset` (MCP) or `EditorAssetLibrary`/`EditorAssetSubsystem.save_loaded_assets`
  (Python) and the level through `LevelEditorSubsystem.save_current_level`.
- Headless PIE works (gameplay checked by running it, run on 5.8.3); Control Rig is not evaluated
  for a bake in a headless or offscreen editor.
