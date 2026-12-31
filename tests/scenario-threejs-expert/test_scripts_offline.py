"""Checks the three.js family without a browser: every .js and .mjs file parses in Node, the toolkit
answers without Playwright, and the lint finds planted faults and leaves a clean page alone.

The live suites run in Chrome in the author's build project."""

import json
import pathlib
import shutil
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).parent
FAMILY = HERE.parents[1] / "skills" / "game-engines" / "threejs"
TOOLKIT = FAMILY / "scenario-threejs-expert" / "scripts" / "tj.mjs"
NODE = shutil.which("node")

FAULTS = {
    "removed.js": "import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';\n",
    "renamed.js": "import { directionToColor } from 'three/tsl';\nexport const color = directionToColor( normal );\n",
}
CLEAN = "import * as THREE from 'three';\nconst scene = new THREE.Scene();\nconst timer = new THREE.Timer();\n"


def run(*args, cwd=None):
    return subprocess.run([NODE, *map(str, args)], capture_output=True, text=True, timeout=120, cwd=cwd)


@unittest.skipUnless(NODE, "needs Node")
class Scripts(unittest.TestCase):
    def test_every_file_parses(self):
        scripts = sorted(p for kind in ("scripts", "assets") for ext in ("js", "mjs") for p in FAMILY.glob(f"*/{kind}/**/*.{ext}"))
        self.assertGreater(len(scripts), 40)
        with tempfile.TemporaryDirectory() as folder:
            for script in scripts:
                with self.subTest(script=str(script.relative_to(FAMILY))):
                    # A copy named .mjs: Node takes a .js file outside a package for a classic script.
                    copy = pathlib.Path(folder) / "script.mjs"
                    copy.write_text(script.read_text(encoding="utf-8"), encoding="utf-8")
                    result = run("--check", copy)
                    self.assertEqual(result.returncode, 0, result.stderr[-600:])

    def lint(self, files):
        with tempfile.TemporaryDirectory() as folder:
            for name, text in files.items():
                (pathlib.Path(folder) / name).write_text(text, encoding="utf-8")
            result = run(TOOLKIT, "lint", folder)
        return result.returncode, json.loads(result.stdout)

    def test_lint_finds_planted_faults(self):
        code, report = self.lint(FAULTS)
        found = {(f["severity"], f["where"].split(":")[0]) for f in report["findings"]}
        self.assertEqual(code, 2, json.dumps(report))
        self.assertEqual(found, {("error", "removed.js"), ("warn", "renamed.js")})

    def test_lint_passes_a_clean_page(self):
        code, report = self.lint({"main.js": CLEAN})
        self.assertEqual(code, 0, json.dumps(report))


if __name__ == "__main__":
    unittest.main()
