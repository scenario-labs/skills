"""Check the blank project installer without requiring Unreal on CI."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


EDITOR = Path(__file__).resolve().parents[2] / "skills/game-engines/unreal/scenario-unreal-terrain/scripts/editor"


class ProjectCreation(unittest.TestCase):
    def install(self, target):
        return subprocess.run(
            [sys.executable, str(EDITOR / "create_project.py"), str(target)],
            capture_output=True,
            text=True,
            cwd=target.parent,
        )

    def test_blank_project_and_editor_plugin(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "New Atlas"
            result = self.install(target)
            self.assertEqual(result.returncode, 0, result.stderr)
            descriptor = target / "AtlasWalk.uproject"
            self.assertEqual(Path(result.stdout.strip()), descriptor.resolve())
            project = json.loads(descriptor.read_bytes())
            self.assertIn({"Name": "AtlasTerrain", "Enabled": True}, project["Plugins"])
            plugin = target / "Plugins/AtlasTerrain"
            module = json.loads((plugin / "AtlasTerrain.uplugin").read_bytes())["Modules"][0]
            self.assertEqual(module["Type"], "Editor")
            self.assertTrue((plugin / "Source/AtlasTerrain/Private/AtlasTerrainCommandlet.cpp").is_file())
            self.assertTrue((target / "Source/AtlasWalkEditor.Target.cs").is_file())
            self.assertTrue((target / "Source/AtlasWalk/AtlasWalkMode.cpp").is_file())
            self.assertEqual(list((target / "Content").iterdir()), [])
            settings = (target / "Config/DefaultEngine.ini").read_text(encoding="utf-8")
            self.assertIn("GameDefaultMap=/Game/AtlasDemo/World", settings)
            self.assertIn("GlobalDefaultGameMode=/Script/AtlasWalk.AtlasWalkMode", settings)

    def test_existing_folder_is_untouched(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root)
            sentinel = target / "AtlasWalk.uproject"
            sentinel.write_bytes(b"existing project")
            result = self.install(target)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Refusing to overwrite", result.stderr)
            self.assertEqual(list(target.iterdir()), [sentinel])
            self.assertEqual(sentinel.read_bytes(), b"existing project")


if __name__ == "__main__":
    unittest.main()
