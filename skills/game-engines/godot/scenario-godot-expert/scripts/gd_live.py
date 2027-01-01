#!/usr/bin/env python3
"""gd_live: the live channels (what can run now, a capture of the game, the user's GUI editor).

System python3, standard library only. Nothing here edits ~/.claude, installs globally, or closes a
process it did not start.

Channels, most reliable first (see SKILL.md "Execution channels"):
  1. headless jobs (gd_run.run_script)          ground truth for errors, data, tests, exports
  2. windowed jobs (gd_run.capture_scene, ...)  anything that must be rendered: screenshots, GPU timing
  3. headless editor (run_script(editor=True))  EditorInterface work: open, edit, save scenes, reimport
  4. the user's GUI editor                      only through an MCP server the user already connected

    channels(project=None) -> dict
    screenshot_game(project, scene=None, out="captures/live.png", size=(1280, 720), **kw) -> dict
    open_editor(project, wait=False) -> dict            only on the user's request (it takes focus)
"""
from __future__ import annotations

__version__ = "0.1"

import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))


def channels(project=None) -> dict:
    """What can run on this machine right now, and whether a GUI Godot holds the project."""
    import gd_env
    import gd_run
    info: dict = {}
    try:
        g = gd_env.find_godot()
        info["godot"] = g
        info["version"] = gd_env.version(g)
        info["templates_ok"] = gd_env.templates_ok()
    except Exception as exc:  # pragma: no cover
        info["godot_error"] = str(exc)
    info["windowed_possible"] = sys.platform in ("darwin", "win32") and not os.environ.get("SSH_CONNECTION")
    info["running_godot"] = gd_run.running_godot()
    if project:
        info["gui_on_project"] = gd_run.gui_editor_pids(project)
        info["gut_installed"] = (Path(project) / "addons" / "gut").exists()
        info["agentkit_installed"] = (Path(project) / "addons" / "agentkit" / "agent_job.gd").exists()
    info["gd_max"] = gd_run.GD_MAX
    info["gd_max_windowed"] = gd_run.GD_MAX_WINDOWED
    return info


def screenshot_game(project, scene: str | None = None, out: str = "captures/live.png", size=(1280, 720), **kw) -> dict:
    """Screenshot of the game as it renders: a windowed AgentKit capture (tiny window, focus given back)."""
    import gd_run
    return gd_run.capture_scene(project, scene, out=out, size=size, **kw)


def open_editor(project, wait: bool = False) -> dict:
    """Open the GUI editor on a project. It takes focus and then gd_run refuses that project, so do it
    only when the user asks for the editor. Uses `open -n -a Godot.app --args --path P -e`."""
    import gd_env
    p = str(Path(project).resolve())
    g = gd_env.find_godot()
    app = g.split("/Contents/MacOS/")[0] if ".app/Contents/MacOS/" in g else None
    if sys.platform == "darwin" and app:
        cmd = ["open", "-n", "-a", app, "--args", "--path", p, "-e"]
        subprocess.run(cmd, check=True)
    else:
        cmd = [g, "--path", p, "-e"]
        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pids: list[int] = []
    if wait:
        import gd_run
        for _ in range(40):
            time.sleep(0.5)
            pids = gd_run.gui_editor_pids(p)
            if pids:
                break
    return {"cmd": cmd, "pids": pids}


if __name__ == "__main__":
    print(json.dumps(channels(sys.argv[1] if len(sys.argv) > 1 else None), indent=2, default=str))
