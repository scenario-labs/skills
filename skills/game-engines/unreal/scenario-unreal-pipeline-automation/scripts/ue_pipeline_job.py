"""
ue_pipeline_job: the job file ue_run.run_python executes inside Unreal for this skill.
Run on UE 5.9.0 in a commandlet (all five actions) and on 5.8.3 (import, preset, describe, flags).

Parent side (system python3):
    import sys; sys.path.insert(0, "<skills>/scenario-unreal-expert/scripts"); import ue_run
    job = "<skills>/scenario-unreal-pipeline-automation/scripts/ue_pipeline_job.py"
    env = ue_run.run_python("/abs/MyGame/MyGame.uproject", job,
                            args={"action": "import", "plan": "/abs/plan.json"}, timeout=7200)
    env["ok"], env["result"]["summary"], env["log"]["python_errors"]

Actions (args["action"]):
    import    plan (abs path), out_dir, chunk (25), pipeline, rules    -> run_import_plan
    preset    dest (content path), route (post_import | file_materials | interchange_mi), master, vertex_color (False),
              source (engine pipeline to copy; for glTF /Interchange/Pipelines/DefaultGLTFAssetsPipeline),
              settings ({"mesh_pipeline.generate_lightmap_u_vs": true}: your own values, on top of the route's),
              overwrite (False: an existing preset is left as it is, "kept": true) -> ensure_pipeline_preset
    describe  path (default engine generic assets pipeline)            -> describe_pipeline
    validate  paths (packages or folders), rules                       -> validate_paths
    flags                                                              -> Interchange FBX cvars + API presence
Never point a saving job at a project an open editor has loaded (write lock): run the same
action in that editor through the MCP toolset or ue_remote.PythonRemote instead.
"""

__version__ = "0.3.0"  # 2026-12-28, Unreal Engine 5.9

import json
import os
import sys

try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:  # exec() without __file__
    _HERE = os.getcwd()


def parse_args(args):
    """Dict args from ue_run.run_python (a dict), or from the ue_run.py CLI (a list holding one
    JSON string, or key=value strings)."""
    if isinstance(args, dict):
        return args
    if isinstance(args, (list, tuple)):
        if len(args) == 1 and str(args[0]).strip().startswith("{"):
            return json.loads(args[0])
        out = {}
        for x in args:
            if "=" in str(x):
                k, v = str(x).split("=", 1)
                out[k.lstrip("-")] = v
        return out
    return {}



def _truthy(v):
    return str(v).strip().lower() not in ("0", "false", "no", "off", "")


def _own_toolkit():
    """ue_pipeline from this folder. A project's init_unreal.py may already have loaded an older copy (5.9.0)."""
    loaded = sys.modules.get("ue_pipeline")
    if loaded is not None and os.path.realpath(os.path.dirname(loaded.__file__)) != os.path.realpath(_HERE):
        del sys.modules["ue_pipeline"]
    if sys.path[:1] != [_HERE]:
        sys.path.insert(0, _HERE)
    import ue_pipeline
    return ue_pipeline


def main(args):
    P = _own_toolkit()
    a = parse_args(args)
    act = a.get("action", "import")
    if act == "import":
        return P.run_import_plan(a["plan"], a.get("out_dir"), int(a.get("chunk", 25)), a.get("rules"),
                                 a.get("pipeline"), _truthy(a.get("validate", True)))
    if act == "preset":
        rows = P.pipeline_settings(a.get("route", "post_import"), a.get("master"),
                                   _truthy(a.get("vertex_color", False)))
        rows += [([path], value, "project setting") for path, value in (a.get("settings") or {}).items()]
        return P.ensure_pipeline_preset(a["dest"], settings=rows, source=a.get("source") or P.DEFAULT_PIPELINE,
                                        overwrite=_truthy(a.get("overwrite", False)))
    if act == "describe":
        return P.describe_pipeline(a.get("path", P.DEFAULT_PIPELINE))
    if act == "validate":
        return P.validate_paths(a["paths"], a.get("rules"))
    if act == "flags":
        return {"interchange": P.interchange_fbx_flags(), "api": P.api_presence()}
    raise ValueError("unknown action %r (import, preset, describe, validate, flags)" % act)
