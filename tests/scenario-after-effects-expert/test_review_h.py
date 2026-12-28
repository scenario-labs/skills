"""Review round 2, expression references: AEX.expressions.renameLayer and AEX.project.rewriteRefs under Node.

- A layer reference inside a string literal, a template literal, a regex literal, a line comment or a block
  comment stays byte for byte; real calls are rewritten in both quote styles, with spaces inside the parentheses.
- An escaped quote inside a string does not end it; a disabled expression stays disabled.
- A comp named hasOwnProperty or __proto__ does not break the comp name lookup of rewriteRefs.
- Review round 3: a line comment ends at CR, CRLF, LS and PS; a slash after postfix ++ or -- divides; a JSON
  field named hasOwnProperty gets its header column in AEX.batch.fromJson.
- AEX.batch.diskCheck counts running aerender processes without reading the whole process list: on a machine
  with many processes that list passed the pipe buffer and system.callSystem never returned.

The module files are loaded as shipped in a Node vm with After Effects stand-ins. No After Effects, no network.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).parent
FAMILY = HERE.parents[1] / "skills" / "dcc" / "after-effects"
EXPRESSIONS = FAMILY / "scenario-after-effects-expressions" / "scripts" / "expressions.jsx"
PROJECT = FAMILY / "scenario-after-effects-project" / "scripts" / "project.jsx"
BATCH = FAMILY / "scenario-after-effects-scripting" / "scripts" / "batch.jsx"

HARNESS = r"""
const fs = require("fs"), vm = require("vm");
const [file, mode, spec] = process.argv.slice(1);
const S = JSON.parse(spec);
function prop(name, ex, on) {
  const p = { name, propertyType: 1, canSetExpression: true, expressionEnabled: on !== false, _ex: ex };
  // After Effects turns an expression back on when its text is assigned (measured in 27.0)
  Object.defineProperty(p, "expression", { get() { return this._ex; }, set(v) { this._ex = v; this.expressionEnabled = true; } });
  return p;
}
const comps = S.comps.map((c) => {
  const layers = c.layers.map((l) => ({ name: l.name, props: l.exprs.map((e, i) => prop("P" + i, e.text, e.on)) }));
  return { name: c.name, id: c.id, numLayers: layers.length, layer: (j) => layers[j - 1], _layers: layers };
});
const ctx = {
  PropertyType: { PROPERTY: 1 }, CompItem: function () {}, FootageItem: function () {}, SolidSource: function () {},
  AEK: {
    core: {
      comps: () => comps,
      layer: (c, n) => c._layers.find((l) => l.name === n),
      walk: (l, fn) => l.props.forEach(fn),
    },
    expr: { check: () => ({ errors: [] }) },
  },
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(file, "utf8"), ctx);
const out = {};
try {
  if (mode === "rename") { out.result = ctx.AEX.expressions.renameLayer(comps[0], S.from, S.to); }
  else if (mode === "rows") { out.result = ctx.AEX.batch.fromJson(S.rows); }
  else if (mode === "disk") {
    out.calls = [];
    ctx.system = { callSystem: (cmd) => {
      out.calls.push(cmd);
      if (/\/df /.test(cmd)) { return "Filesystem 1024-blocks Used Available Capacity\n/dev/disk1 1000000 1 512000 1% /\n"; }
      return /pgrep/.test(cmd) ? S.pgrep : S.ps;
    } };
    ctx.Folder = function (p) { this.fsName = p; this.exists = true; this.create = () => true; };
    ctx.File = function () { this.open = () => true; this.write = () => true; this.close = () => true; this.remove = () => true; };
    out.result = ctx.AEX.batch.diskCheck("/out", 1048576, 2);
  }
  else { out.result = ctx.AEX.project.rewriteRefs(S.pairs); }
} catch (e) { out.error = String(e); }
out.exprs = comps.map((c) => c._layers.map((l) => l.props.map((p) => ({ text: p._ex, on: p.expressionEnabled }))));
out.parses = [].concat(...out.exprs.map((c) => [].concat(...c))).map((e) => {
  try { new vm.Script(e.text); return true; } catch (err) { return false; }
});
process.stdout.write(JSON.stringify(out));
"""

# (expression before, expression after) for renameLayer(comp, "CTRL", "Controls")
RENAME_CASES = [
    ('var label = "layer(\'CTRL\')"; thisComp.layer("CTRL").transform.opacity',
     'var label = "layer(\'CTRL\')"; thisComp.layer("Controls").transform.opacity'),
    ("var label = 'layer(\"CTRL\")'; thisComp.layer('CTRL').transform.opacity",
     "var label = 'layer(\"CTRL\")'; thisComp.layer('Controls').transform.opacity"),
    ('// was layer("CTRL")\nthisComp.layer( \'CTRL\' ).effect("Size")(1)',
     '// was layer("CTRL")\nthisComp.layer( \'Controls\' ).effect("Size")(1)'),
    ('/* layer("CTRL") and\n layer(\'CTRL\') */ thisComp.layer ("CTRL").index',
     '/* layer("CTRL") and\n layer(\'CTRL\') */ thisComp.layer ("Controls").index'),
    ('var s = "say \\"layer(\'CTRL\')\\" twice"; thisComp.layer("CTRL").index',
     'var s = "say \\"layer(\'CTRL\')\\" twice"; thisComp.layer("Controls").index'),
    ('`${thisComp.layer("CTRL").name} is layer("CTRL")`',
     '`${thisComp.layer("Controls").name} is layer("CTRL")`'),
    ('var r = /layer\\("CTRL"\\)/; thisComp.layer("CTRL").index / 2',
     'var r = /layer\\("CTRL"\\)/; thisComp.layer("Controls").index / 2'),
    ('thisComp.layer("CTRL2").index + mylayer("CTRL") + thisComp.layer("CTRL").index',
     'thisComp.layer("CTRL2").index + mylayer("CTRL") + thisComp.layer("Controls").index'),
]


def node(file, mode, spec):
    r = subprocess.run(["node", "-e", HARNESS, str(file), mode, json.dumps(spec)], capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class RenameLayer(unittest.TestCase):
    def test_only_real_calls_are_rewritten(self):
        exprs = [{"text": a, "on": True} for a, _ in RENAME_CASES] + [{"text": 'thisComp.layer("CTRL").index', "on": False}]
        spec = {"from": "CTRL", "to": "Controls",
                "comps": [{"name": "Main", "id": 1, "layers": [{"name": "CTRL", "exprs": []}, {"name": "A", "exprs": exprs}]}]}
        out = node(EXPRESSIONS, "rename", spec)
        self.assertNotIn("error", out)
        got = out["exprs"][0][1]
        for (before, want), g in zip(RENAME_CASES, got):
            self.assertEqual(g["text"], want, before)
        self.assertEqual(got[-1], {"text": 'thisComp.layer("Controls").index', "on": False})
        self.assertTrue(all(out["parses"]), out["exprs"])
        # every case but the disabled one still quotes the old name somewhere: a person checks those
        self.assertEqual(len(out["result"]["review"]), len(RENAME_CASES))

    def test_name_with_a_quote_in_both_quote_styles(self):
        exprs = [{"text": "thisComp.layer('Joe\\'s').index + thisComp.layer(\"Joe's\").index", "on": True}]
        spec = {"from": "Joe's", "to": 'Big "J"',
                "comps": [{"name": "Main", "id": 1, "layers": [{"name": "Joe's", "exprs": []}, {"name": "A", "exprs": exprs}]}]}
        out = node(EXPRESSIONS, "rename", spec)
        self.assertEqual(out["exprs"][0][1][0]["text"], "thisComp.layer('Big \"J\"').index + thisComp.layer(\"Big \\\"J\\\"\").index")
        self.assertTrue(all(out["parses"]))

    def test_line_terminators_and_postfix_division(self):
        cases = [
            ('// note\rthisComp.layer("CTRL").transform.opacity', '// note\rthisComp.layer("Controls").transform.opacity'),
            ('// note\r\nthisComp.layer("CTRL").index', '// note\r\nthisComp.layer("Controls").index'),
            ('// note\u2028thisComp.layer("CTRL").index', '// note\u2028thisComp.layer("Controls").index'),
            ('var n = 10; n++ / thisComp.layer("CTRL").transform.opacity', 'var n = 10; n++ / thisComp.layer("Controls").transform.opacity'),
            ('var n = 10; n-- / thisComp.layer("CTRL").index', 'var n = 10; n-- / thisComp.layer("Controls").index'),
            ('var a = [1]; a[0]++ / thisComp.layer("CTRL").index', 'var a = [1]; a[0]++ / thisComp.layer("Controls").index'),
            ('var x = 1; x = ++x / 2 + thisComp.layer("CTRL").index; var r = /layer\\("CTRL"\\)/',
             'var x = 1; x = ++x / 2 + thisComp.layer("Controls").index; var r = /layer\\("CTRL"\\)/'),
        ]
        spec = {"from": "CTRL", "to": "Controls",
                "comps": [{"name": "Main", "id": 1, "layers": [{"name": "CTRL", "exprs": []},
                                                                {"name": "A", "exprs": [{"text": a, "on": True} for a, _ in cases]}]}]}
        out = node(EXPRESSIONS, "rename", spec)
        self.assertNotIn("error", out)
        for (before, want), g in zip(cases, out["exprs"][0][1]):
            self.assertEqual(g["text"], want, before)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class RewriteRefs(unittest.TestCase):
    def spec(self, exprs):
        return {"pairs": [{"kind": "comp", "from": "Pre-comp 1", "to": "PC_Logo"},
                          {"kind": "layer", "from": "Pre-comp 1", "to": "PC_Logo", "scope": 10}],
                "comps": [{"name": "hasOwnProperty", "id": 7, "layers": []},
                          {"name": "__proto__", "id": 8, "layers": []},
                          {"name": "MAIN", "id": 10, "layers": [{"name": "A", "exprs": [{"text": t, "on": True} for t in exprs]}]},
                          {"name": "PC_Logo", "id": 11, "layers": []}]}

    def test_comp_named_hasOwnProperty_and_strings_and_comments(self):
        exprs = [
            'comp("Pre-comp 1").layer(1).index + thisComp.layer("Pre-comp 1").index',
            'var s = "comp(\'Pre-comp 1\')"; // layer("Pre-comp 1")\ncomp(\'MAIN\').layer(\'Pre-comp 1\').index',
            'comp("hasOwnProperty").layer("Pre-comp 1").index',
        ]
        out = node(PROJECT, "refs", self.spec(exprs))
        self.assertNotIn("error", out)
        got = [e["text"] for e in out["exprs"][2][0]]
        self.assertEqual(got[0], 'comp("PC_Logo").layer(1).index + thisComp.layer("PC_Logo").index')
        self.assertEqual(got[1], 'var s = "comp(\'Pre-comp 1\')"; // layer("Pre-comp 1")\ncomp(\'MAIN\').layer(\'PC_Logo\').index')
        # comp "hasOwnProperty" is not the comp that holds the renamed layer: its reference stays
        self.assertEqual(got[2], exprs[2])
        self.assertEqual(out["result"]["rewritten"], 2)
        self.assertTrue(all(out["parses"]))

    def test_postfix_division_and_carriage_return(self):
        exprs = ['var i = 1; i++ / thisComp.layer("Pre-comp 1").transform.opacity',
                 '// note\rthisComp.layer("Pre-comp 1").index']
        out = node(PROJECT, "refs", self.spec(exprs))
        self.assertNotIn("error", out)
        got = [e["text"] for e in out["exprs"][2][0]]
        self.assertEqual(got, ['var i = 1; i++ / thisComp.layer("PC_Logo").transform.opacity',
                               '// note\rthisComp.layer("PC_Logo").index'])


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class BatchFromJson(unittest.TestCase):
    def test_a_field_named_hasOwnProperty_gets_its_column(self):
        out = node(BATCH, "rows", {"comps": [], "rows": [{"id": "1", "hasOwnProperty": "label"}, {"id": "2", "toString": "x"}]})
        self.assertNotIn("error", out)
        self.assertEqual(out["result"]["header"], ["id", "hasOwnProperty", "toString"])
        self.assertEqual(out["result"]["rows"][0]["hasOwnProperty"], "label")
        # a row without the field reads empty, never the inherited function's text
        self.assertEqual(out["result"]["rows"][1]["hasOwnProperty"], "")
        self.assertEqual(out["result"]["rows"][0]["toString"], "")
        self.assertEqual(out["result"]["rows"][1]["toString"], "x")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class BatchDiskCheck(unittest.TestCase):
    PS = "/sbin/launchd\n/Applications/Adobe After Effects 2026/aerender\n/usr/local/bin/aerender\n/bin/zsh\n"

    def disk(self, pgrep):
        out = node(BATCH, "disk", {"comps": [], "ps": self.PS, "pgrep": pgrep})
        self.assertNotIn("error", out)
        return out

    def test_never_reads_the_whole_process_list(self):
        out = self.disk("")
        self.assertEqual([c for c in out["calls"] if "/ps " in c], [])
        self.assertTrue(out["result"]["ok"])
        self.assertEqual(out["result"]["freeMB"], 500)

    def test_counts_one_aerender_per_pid(self):
        self.assertEqual(self.disk("4012\n4377\n")["result"]["aerenders"], 2)
        self.assertEqual(self.disk("")["result"]["aerenders"], 0)


if __name__ == "__main__":
    unittest.main()
