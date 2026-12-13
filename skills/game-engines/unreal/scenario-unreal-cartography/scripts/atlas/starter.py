"""Build a town-free coastal pass from the supplied two-region terrain templates.

python scripts/atlas/starter.py <new-directory> [--brief my-starter.json]
Repeat with --update and your edited brief to revise the generated inputs.
"""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from init import MODULES, init


HERE = Path(__file__).resolve().parent
SAMPLE = HERE.parents[1] / "assets/sample/world"
COAST, UPLAND = "terrace_coast", "back_country"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def encode(data):
    return (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def number(value, lower, upper):
    return type(value) in (float, int) and lower <= value <= upper


def validate(spec, available):
    keys = {"languages", "title", "snow_label", "upland_label", COAST, UPLAND}
    if not isinstance(spec, dict) or set(spec) != keys:
        raise ValueError(f"expected {sorted(keys)}")
    languages = spec["languages"]
    if (not isinstance(languages, list) or not languages
            or any(not isinstance(lang, str) or lang not in available for lang in languages)
            or len(set(languages)) != len(languages)):
        raise ValueError(f"choose distinct languages with sample labels from {sorted(available)}")

    def translated(name, mapping):
        if not isinstance(mapping, dict) or not set(mapping) <= available or not all(
            isinstance(mapping.get(lang), str) and mapping[lang].strip() for lang in languages
        ):
            raise ValueError(f"{name} needs a nonempty label for every language in {languages}")

    for label in ("title", "snow_label", "upland_label"):
        translated(label, spec[label])
    for region in (COAST, UPLAND):
        fields = spec[region]
        if not isinstance(fields, dict):
            raise ValueError(f"{region} must be an object")
        required = {"biome", "name", "woods", "rock"}
        if region == UPLAND:
            required.update(("snow_from_m", "summit_m"))
            if not number(fields.get("summit_m"), 80, 100) or not number(fields.get("snow_from_m"), 0, 80):
                raise ValueError("use summit_m between 80 and 100 and snow_from_m between 0 and 80")
        if set(fields) != required:
            raise ValueError(f"{region} needs exactly {sorted(required)}")
        translated(f"{region}.name", fields["name"])
        if not isinstance(fields["biome"], str) or not fields["biome"].strip():
            raise ValueError(f"{region} needs a biome")
        if not number(fields["rock"], 0, 1):
            raise ValueError(f"{region}.rock must be between 0 and 1")
        if not isinstance(fields["woods"], list):
            raise ValueError(f"{region}.woods must be a list of [east, north, radius] entries")
        west, south, east, north = read(SAMPLE / region / "index.json")["frame"]["box"]
        for blob in fields["woods"]:
            if not isinstance(blob, list) or len(blob) != 3:
                raise ValueError(f"{region}.woods entries use [east, north, radius] in meters")
            if not (number(blob[0], west, east) and number(blob[1], south, north)
                    and number(blob[2], 1, max(east - west, north - south))):
                raise ValueError(f"place {blob} within the {region} frame with a positive radius in meters")


def sheet(region, shape, places):
    lines = [f"# {region['biome']}", "", shape["relief"]["reason"], "",
             "Follow the road through Back Pass at the shared 44 m bench. The shore approach",
             "comes from the west and the trail to the high remnant continues east.",
             "Look for a continuous crossing and distinct country on either side.", ""]
    for level in shape["relief"]["plateaus"]:
        lines.append(f"- {level['id']} at {level['top_m']} m. {level['cause']}.")
    lines.extend(["", shape["water"]["reason"], ""])
    for way in places["ways"]["list"]:
        lines.append(f"- {way['id']} links {way['line'][0]} to {way['line'][-1]} in meters.")
    return ("\n".join(lines) + "\n").encode("utf-8")


def compose(spec):
    overview = read(SAMPLE / "sample/names.json")
    available = set(overview["legend"]["title"])
    if isinstance(spec, dict):
        spec = {"languages": ["en"], **spec}
    validate(spec, available)
    languages = spec["languages"]

    def localized(data):
        if isinstance(data, dict):
            if data and set(data) <= available:
                return {lang: data[lang] for lang in languages}
            return {k: localized(v) for k, v in data.items()}
        if isinstance(data, list):
            return [localized(item) for item in data]
        return data

    atlas = read(SAMPLE / "atlas.json")
    atlas.update(languages=languages, sheets={k: k + ".md" for k in (COAST, UPLAND)})
    brief = read(SAMPLE / "sample/brief.json")
    brief["doc"] = "Two new wilderness drafts derived from the coast and upland templates."
    shared = read(SAMPLE / "sample/index.json")
    shared["maps"]["list"][1]["tone"] = [190, 210, 224]
    overview["legend"]["cartouche"]["title"] = spec["title"]
    files = {"atlas.json": encode(atlas), "sample/index.json": encode(localized(shared))}
    for index, region in enumerate(brief["regions"]):
        key = region["id"]
        config = spec[key]
        high = key == UPLAND
        region.update(state="draft", biome=config["biome"])
        region["holds"].remove("town")
        region.pop("town")
        region["constraints"] = [c for c in region["constraints"] if c["kind"] == "no_enemy_zone"]
        data = {part: read(SAMPLE / key / (part + ".json")) for part in ("index", "shape", "places", "names")}
        meta, shape, places, names = data["index"], data["shape"], data["places"], data["names"]
        meta.update(doc="Wilderness draft.", holds=region["holds"])
        meta["parts"]["places.json"] = "Routes, woods and sites"
        meta["region"]["name"] = config["name"][languages[0]]
        # A town normally masks broad flat ground. In this unbuilt landscape
        # a weathered rock rib occupies the upper half of the same terrace.
        center = places["key_places"]["town"]["at"]
        rim = [(-108, 24), (-75, -24), (15, -29), (105, 13), (78, 118), (-15, 137), (-104, 115)]
        plateaus = shape["relief"]["plateaus"]
        bed = next(p for p in plateaus if p["id"].startswith("town_"))
        bed["id"] = "hard_bench" if not high else "snow_shelf"
        plateaus.append({
            "id": "ridge_cap",
            "cause": "a resistant rib left where the upper bed thinned toward the basin",
            "top_m": bed["top_m"] + 16,
            "outline": [[center[0] + x, center[1] + y] for x, y in rim],
            "ramps": [[center[0], center[1] + 130]],
            "lobes_m": 9,
            "teeth_m": 4,
        })
        places["towns"] = {}
        places["key_places"].pop("town")
        places["woods"]["blobs"] = config["woods"]
        # Reconnect every spoke at the former gate's common junction.
        junction = places["thread"]["line"][1]
        for way in places["ways"]["list"]:
            route = way["line"]
            if way["id"] in {"shore_road", "pass_road"}:
                route.append(junction)
            elif way["id"] != "tower_path":
                route.insert(0, junction)
        labels = [label for label in names["labels"]["list"] if label["style"] != "town"]
        names["labels"]["list"] = labels
        title = {lang: config["name"][lang] for lang in languages}
        labels[0]["text"] = overview["labels"]["list"][index]["text"] = {lang: text.upper() for lang, text in title.items()}
        names["legend"]["cartouche"]["title"] = title
        for country in shape["countries"]["list"].values():
            country["rock"] = config["rock"]
            if high:
                country["snow_from_m"] = config["snow_from_m"]
                country["palette"][0] = [130, 152, 158]
                country["palette"][1] = [171, 183, 197]
        if high:
            table = next(p for p in shape["relief"]["plateaus"] if p["id"] == "far_table")
            table["top_m"] = config["summit_m"]
            table["cause"] = "an erosion-resistant remnant of the upper bed above the shelf"
            shared_key = UPLAND + "/heath"
            for legend in (names["legend"], overview["legend"]):
                legend["countries"][shared_key] = spec["upland_label"]
                legend["grounds"]["snow"] = spec["snow_label"]
        else:
            slab = next(p for p in shape["relief"]["plateaus"] if p["id"] == "west_slab")
            slab["cause"] = "hard bed west of the fault dipping below the terrace"
            shape["water"]["rivers"]["beck"]["cause"] = "spring line at the foot of the hard bed"
            names["legend"]["notes"] = [note for note in names["legend"]["notes"] if not note["en"].startswith("Levels:")]
        data["names"] = localized(names)
        files[key + ".md"] = sheet(region, shape, places)
        files.update({key + "/" + part + ".json": encode(value) for part, value in data.items()})
    files["sample/brief.json"] = encode(brief)
    files["sample/names.json"] = encode(localized(overview))
    return files


def digest(data):
    return hashlib.sha256(data).hexdigest()


def layers_current(folder, key, fields, sources):
    """Verify all 13 files against a manifest for this exact set of terrain inputs."""
    manifest = folder / "manifest.json"
    if not manifest.is_file():
        return False
    meta = read(manifest)
    if meta["region"] != key or meta["biome"] != fields["biome"] or meta["frame"]["cell_m"] != 2:
        return False
    if meta["files"] != {name: digest(sources[key + "/" + name])
                         for name in ("index.json", "shape.json", "places.json")}:
        return False
    if len(meta["layers"]) != 13:
        return False
    for entry in meta["layers"].values():
        name = entry["file"]
        if Path(name).name != name or not (folder / name).is_file():
            return False
        if digest((folder / name).read_bytes()) != entry["sha256"]:
            return False
    return True


def build(root, spec, update):
    files = compose(spec)
    world = root / "world"
    receipt = root / "starter-applied.json"
    previous = {}
    if update:
        if not receipt.is_file():
            raise ValueError("choose a workspace created by this starter or omit --update for a new one")
        for folder, modules in MODULES.items():
            for name in modules:
                tool = Path("Tools") / folder / (name + ".py")
                if (root / tool).read_bytes() != (HERE / tool).read_bytes():
                    raise ValueError(f"{tool} differs from the installed runner. Start a new workspace.")
        previous = compose(read(receipt))
        for region in (COAST, UPLAND):
            if (world / region / "frozen.json").exists():
                raise ValueError("a region has been frozen, use the normal atlas workflow")
        for name, old in previous.items():
            if (world / name).read_bytes() != old:
                raise ValueError(f"{name} has local changes, use the normal atlas workflow")
    else:
        init(root, empty=True)
    def atlas(*args):
        subprocess.run([sys.executable, "Tools/world/atlas.py", "--maps", "world", "--kept", "kept", *args],
                       cwd=root, check=True)

    changed = [name for name, data in files.items() if previous.get(name) != data]
    try:
        for name in changed:
            target = world / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(files[name])
        atlas("change", "--sheet")
        for key in (COAST, UPLAND):
            if not layers_current(root / "layers" / key, key, spec[key], files):
                atlas("export", "--map", key, "--cell", "2", "--to", "layers")
        if not update or receipt.read_bytes() != encode(spec):
            temporary = receipt.with_suffix(".tmp")
            temporary.write_bytes(encode(spec))
            temporary.replace(receipt)
    except (Exception, KeyboardInterrupt):
        # Restore managed inputs. Atlas and the export hashes detect any stale
        # derived outputs on the next run. Do not copy entire terrain caches.
        if update:
            for name in changed:
                (world / name).write_bytes(previous[name])
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--brief", type=Path, default=HERE / "starter.json")
    parser.add_argument("--update", action="store_true", help="revise only a workspace this starter created")
    args = parser.parse_args()
    if args.directory.resolve().is_relative_to(HERE.parents[1]):
        parser.error("choose a workspace outside the installed skill")
    if args.directory.exists() and not args.update:
        parser.error("choose a new directory or use --update with an existing starter workspace")
    try:
        build(args.directory, read(args.brief), args.update)
    except (OSError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
