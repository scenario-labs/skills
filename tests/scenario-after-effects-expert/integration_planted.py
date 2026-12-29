"""The planted scene of integration_check.py, shared by the test modules that run its gates in process."""

import argparse
import atexit
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
FAMILY = HERE.parents[1] / "skills" / "dcc" / "after-effects"
COMPOSITING = FAMILY / "scenario-after-effects-compositing" / "scripts"
sys.path.insert(0, str(COMPOSITING))

import integration_check as ic  # noqa: E402

# Every module of a whole-folder run shares this folder, so it goes at exit, not after the first of them.
_SHARED = tempfile.TemporaryDirectory()
atexit.register(_SHARED.cleanup)
_CACHE = {}


def save_png(path, a):
    ic._save(str(path), a)


def planted_paths(variant, folder):
    """Writes the planted scene's frames for a variant and returns (scene, {name: path})."""
    sc = ic._scene(variant)
    paths = {}
    for k in ("comp", "plate", "elem", "neutral", "matte", "shadow"):
        paths[k] = str(Path(folder) / ("%s_%s.png" % (variant, k)))
        save_png(paths[k], sc[k])
    return sc, paths


def run_inproc(ns):
    """ic.run with its JSON line swallowed; returns (exit code, result read back from --out)."""
    with contextlib.redirect_stdout(io.StringIO()):
        rc = ic.run(ns)
    with open(ns.out) as f:
        return rc, json.load(f)


def planted(variant, rendered=False, comp_rim=False):
    """Every gate of the script on one planted variant, cached: the frames and the run take about a second."""
    key = (variant, rendered, comp_rim)
    if key not in _CACHE:
        sc, p = planted_paths(variant, _SHARED.name)
        tag = "%s_%s_%s" % key
        ns = argparse.Namespace(
            comp=p["comp"],
            plate=p["plate"],
            elem=p["elem"],
            matte=p["matte"],
            neutral=p["neutral"],
            shadow=p["shadow"],
            sun=sc["sun"],
            plate_shadow=sc["plate_shadow"],
            plate_lit=sc["plate_lit"],
            plate_length=sc["plate_length"],
            object_height=sc["object_height"],
            only=None,
            no_shadow=None,
            light="back",
            out=str(Path(_SHARED.name) / (tag + ".json")),
            selftest=None,
            rendered=rendered,
            comp_rim=comp_rim,
            ground_shadow=None,
            ground_albedo=0.35,
        )
        _CACHE[key] = run_inproc(ns)
    return _CACHE[key]


GATES = ("light", "shade", "rim", "density", "hue", "length", "softness", "contact", "finish", "material")
