"""Make a new, empty Unreal 5.8 project for testing the editor plugin."""
import argparse
from pathlib import Path
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    target = args.target.resolve()
    if target.is_relative_to(source):
        parser.error("Use a new folder outside the installed skill")
    if target.exists():
        parser.error("Refusing to overwrite an existing folder")
    shutil.copytree(source / "Starter", target)
    shutil.copytree(source / "AtlasTerrain", target / "Plugins" / "AtlasTerrain")
    (target / "Content").mkdir()
    print(target / "AtlasWalk.uproject")


if __name__ == "__main__":
    main()
