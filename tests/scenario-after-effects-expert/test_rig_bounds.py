"""AEX.rig.bounds under Node: the box holds the figure, not the comp's audio.

An audio-only layer is an enabled AVLayer with an empty source rect at its Position. Counted, a voice line
at the comp center pulled the box's left edge to x 960 (measured on 27.0). The module is loaded as shipped in
a Node vm with After Effects stand-ins. No After Effects, no network.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).parent
RIG = HERE.parents[1] / "skills" / "dcc" / "after-effects" / "scenario-after-effects-character-rigging" / "scripts" / "rig.jsx"

HARNESS = r"""
const fs = require("fs"), vm = require("vm");
const [file, spec] = process.argv.slice(1);
const S = JSON.parse(spec);
function ShapeLayer() {}
function AVLayer() {}
const layers = S.layers.map((l, i) => {
  const transform = {
    "ADBE Opacity": { valueAtTime: () => (l.opacity === undefined ? 100 : l.opacity) },
    "ADBE Scale": { valueAtTime: () => [100, 100] },
  };
  return Object.assign(Object.create((l.shape ? ShapeLayer : AVLayer).prototype), {
    name: l.name, id: i + 1, enabled: l.enabled !== false, hasVideo: l.hasVideo !== false, guideLayer: false, nullLayer: false,
    parent: null, _at: l.at,
    property: (n) => (n === "ADBE Transform Group" ? { property: (m) => transform[m] } : null),
    sourceRectAtTime: () => ({ left: l.rect[0], top: l.rect[1], width: l.rect[2], height: l.rect[3] }),
  });
});
// world() reads a point through a probe null: Position = thisComp.layer("name").toComp([x, y]). The stand-in
// layers have no rotation and no scale, so toComp is the layer's place plus the point.
function probe() {
  let ex = "";
  const pos = {
    expressionError: "",
    valueAtTime: () => {
      const m = /layer\("([^"]*)"\); L\.toComp\(\[([-\d.e]+),([-\d.e]+)\]\)/.exec(ex);
      const l = layers.find((x) => x.name === m[1]);
      return [l._at[0] + Number(m[2]), l._at[1] + Number(m[3])];
    },
  };
  Object.defineProperty(pos, "expression", { get: () => ex, set: (v) => { ex = v; } });
  return { name: "", remove() {}, property: () => ({ property: () => pos }) };
}
const comp = { width: 1920, height: 1080, duration: 6, numLayers: layers.length, layer: (i) => layers[i - 1], layers: { addNull: probe } };
const ctx = { ShapeLayer, AVLayer };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(file, "utf8"), ctx);
const out = {};
try { out.result = ctx.AEX.rig.bounds(comp, 0); } catch (e) { out.error = String(e); }
process.stdout.write(JSON.stringify(out));
"""

FIGURE = {"name": "torso", "shape": True, "at": [1280, 600], "rect": [-50, -200, 100, 400]}
VOICE = {"name": "VO line", "hasVideo": False, "at": [960, 540], "rect": [0, 0, 0, 0]}


def bounds(layers):
    r = subprocess.run(["node", "-e", HARNESS, str(RIG), json.dumps({"layers": layers})], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise AssertionError(r.stderr)
    out = json.loads(r.stdout)
    if "error" in out:
        raise AssertionError(out["error"])
    return out["result"]


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class RigBounds(unittest.TestCase):
    def test_an_audio_only_layer_is_not_part_of_the_figure(self):
        b = bounds([VOICE, FIGURE])
        self.assertEqual([b["left"], b["right"], b["top"], b["bottom"]], [1230, 1330, 400, 800])

    def test_footage_with_video_still_counts(self):
        plate = {"name": "prop.png", "at": [900, 700], "rect": [-20, -20, 40, 40]}
        b = bounds([plate, FIGURE])
        self.assertEqual([b["left"], b["right"]], [880, 1330])
        self.assertEqual(b["height"], 400)


if __name__ == "__main__":
    unittest.main()
