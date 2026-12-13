"""Create an independent atlas workspace from the installed skill. Never replace an existing map."""
import argparse
import json
from pathlib import Path
import shutil

RUNNER = Path(__file__).resolve().parent
SAMPLE = RUNNER.parents[1] / "assets" / "sample" / "world"
MODULES = {
    "world": (
        "atlas", "approaches", "atlas_habitats", "atlas_seams", "bench_edges", "caves", "fords",
        "label_anchors", "region_draft", "region_map", "region_words", "rifts", "shore_fit", "spines",
    ),
    "worldgen": ("fault_profile", "mount_spine", "shore_profile"),
}
REGIONS = ("terrace_coast", "back_country")


def init(target, *, empty=False):
    """Copy the runner and, by default, just the editable sample inputs and review sheets."""
    target = Path(target)
    target.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(RUNNER / "requirements.txt", target / "requirements.txt")
    for folder, modules in MODULES.items():
        dest = target / "Tools" / folder
        dest.mkdir(parents=True)
        for module in modules:
            shutil.copyfile(RUNNER / "Tools" / folder / f"{module}.py", dest / f"{module}.py")
    if empty:
        return
    world = target / "world"
    (world / "sample").mkdir(parents=True)
    for name in ("brief", "index", "names"):
        shutil.copyfile(SAMPLE / "sample" / f"{name}.json", world / "sample" / f"{name}.json")
    for region in REGIONS:
        (world / region).mkdir()
        for name in ("index", "shape", "places", "names"):
            shutil.copyfile(SAMPLE / region / f"{name}.json", world / region / f"{name}.json")
        shutil.copyfile(SAMPLE / f"{region}.md", world / f"{region}.md")
    freeze = Path("terrace_coast/frozen.json")
    shutil.copyfile(SAMPLE / freeze, world / freeze)
    atlas = json.loads((SAMPLE / "atlas.json").read_bytes())
    atlas.setdefault("languages", ["en"])
    atlas["sheets"] = {name: f"{name}.md" for name in REGIONS}
    (world / "atlas.json").write_bytes((json.dumps(atlas, indent="\t") + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="a NEW directory outside the installed skill")
    parser.add_argument("--empty", action="store_true", help="copy the runner only, without the sample world")
    args = parser.parse_args()
    if args.directory.resolve().is_relative_to(RUNNER.parents[1]):
        parser.error("choose a workspace outside the installed skill")
    try:
        init(args.directory, empty=args.empty)
    except FileExistsError:
        parser.error("choose a new directory, never overwrite a working map")
    print(f"Created {args.directory.resolve()}. Install requirements.txt in a Python 3.13 environment.")


if __name__ == "__main__":
    main()
