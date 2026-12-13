"""Join two neighboring atlas exports on one north-up vertex lattice for Unreal."""

import argparse
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
import re
import tempfile

try:
    import numpy as np
    from PIL import Image, ImageDraw
    from scipy import ndimage as ndi
except ModuleNotFoundError as error:
    MISSING = error.name
else:
    MISSING = None

QUADS = 63
MAX_CELLS = 8_000_000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_region(folder):
    manifest = json.loads((folder / "manifest.json").read_bytes())
    frame = manifest["frame"]
    name = manifest["region"]
    require(manifest["format"] == 1 and re.fullmatch(r"[a-z][a-z0-9_]{0,79}", name)
            and not re.fullmatch(r"con|prn|aux|nul|(?:com|lpt)[1-9]", name), "invalid atlas format or region ID")
    require(frame["unit"] == "m" and frame["axes"] == ["east", "north"], "expected east and north in meters")
    w, s, e, n = frame["box"]
    step = frame["cell_m"]
    rows, cols = frame["rows"], frame["cols"]
    require(step > 0 and math.isfinite(step) and math.isfinite(frame["sea_level_m"])
            and all(type(n) is int and n > 0 for n in (rows, cols)) and rows * cols <= MAX_CELLS
            and math.isclose(e - w, step * cols) and math.isclose(n - s, step * rows), "invalid cell frame")
    require(isinstance(manifest["layers"], dict), "expected a map of layers")
    fields = {}
    for key, layer in manifest["layers"].items():
        file = layer["file"]
        require(re.fullmatch(r"[a-zA-Z0-9_-]+\.(json|png)", file) and not (folder / file).is_symlink(), "invalid layer path")
        data = (folder / file).read_bytes()
        require(hashlib.sha256(data).hexdigest() == layer["sha256"], f"{name}: stale {file}")
        if key in ("ways", "borders"):
            fields[key] = json.loads(data)
        if key in ("height", "ground", "cover", "vegetation", "water_classes", "faces"):
            with Image.open(BytesIO(data)) as im:
                bits = 16 if key == "height" else 8
                require(im.format == "PNG" and im.size == (cols, rows) and layer["bits"] == bits
                        and im.mode == ("I;16" if bits == 16 else "L"), f"{file}: mismatched raster")
                fields[key] = np.asarray(im)
    encoding = manifest["layers"]["height"]
    require(encoding["step_m"] > 0 and math.isfinite(encoding["step_m"]) and math.isfinite(encoding["offset_m"]),
            "invalid height encoding")
    fields["height"] = fields["height"].astype(float) * encoding["step_m"] + encoding["offset_m"]
    return dict(name=name, world=manifest["world"], frame=frame, **fields)


def connection(west, east):
    a, b = west["frame"], east["frame"]
    require(west["name"] != east["name"] and west["world"] == east["world"]
            and all(a[k] == b[k] for k in ("cell_m", "origin", "sea_level_m"))
            and a["box"][0] < b["box"][0], "expected adjacent west and east regions in the same frame")
    passages = []
    for region, other in ((west, east), (east, west)):
        links = [edge for edge in region["borders"]["borders"] if edge["to"] == other["name"]]
        require(len(links) == 1 and links[0]["kind"] == "land" and links[0]["owner"] == west["name"],
                "the western region must own a declared continuous land connection")
        spans = [p["line"] for p in region["ways"]["passages"]
                 if p["between"] == [west["name"], east["name"]]]
        require(len(spans) == 1, "expected one shared pass")
        passages.append(spans[0])
    line = np.asarray(passages[0], float)
    require(passages[0] == passages[1] and line.ndim == 2 and line.shape[1] == 2 and len(line) >= 2
            and np.isfinite(line).all() and (np.diff(line[:, 0]) > 0).all(), "pass must run west to east")
    return line


def vertices(cells):
    """Average adjacent cell centers once before splitting tiles."""
    h = np.pad(cells, 1, mode="edge")
    return 0.25 * (h[1:, 1:] + h[1:, :-1] + h[:-1, 1:] + h[:-1, :-1])


def vertex_heights(cells):
    raw = np.rint(vertices(cells) / 0.02) + 32768
    require(np.isfinite(raw).all() and raw.min() >= 0 and raw.max() <= 65535, "height exceeds the R16 range")
    return raw.astype("<u2")


def digest(world, files):
    checksum = hashlib.sha256(json.dumps(world, sort_keys=True, allow_nan=False).encode())
    for name in sorted(files):
        checksum.update(name.encode())
        checksum.update(hashlib.sha256(files[name]).digest())
    return checksum.hexdigest()


def save_result(out, world, files):
    """Only update a previous, unmodified export for this pair of IDs."""
    require(not out.is_symlink() and not out.is_junction(), "refusing a linked output directory")
    out.mkdir(parents=True, exist_ok=True)
    previous = {}
    if any(out.iterdir()):
        for name in [*files, "world.json"]:
            path = out / name
            require(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
                    "choose an empty directory or a previous terrain output without links")
            previous[name] = path.read_bytes()
        spec = previous.pop("world.json")
        original = json.loads(spec)
        require(isinstance(original, dict) and original.get("generator") == "atlas-pair-v1",
                "choose an empty directory or a previous terrain output")
        checksum = original.pop("sha256", None)
        require(checksum == digest(original, previous),
                "local changes or unrelated files in output, choose a new directory")
        previous["world.json"] = spec
    world["generator"] = "atlas-pair-v1"
    world["sha256"] = digest(world, files)
    files["world.json"] = (json.dumps(world, indent=2, allow_nan=False) + "\n").encode()
    changed = [name for name, data in files.items() if previous.get(name) != data]
    if changed:
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            for name in changed:
                (Path(tmp) / name).write_bytes(files[name])
            for name in changed:
                (Path(tmp) / name).replace(out / name)


def byte_mask(values):
    return np.rint(np.clip(values, 0, 1) * 255).astype(np.uint8)


def biome_mask(owner, snow, step):
    """Blend across geography, independent of the rectangular Landscape split."""
    # A 5.5 m Gaussian gives a 14 m transition (10% to 90%). Normalize
    # by land coverage so the sea adds no green fringe to snowy coasts.
    weight = ndi.gaussian_filter((owner != 0).astype(float), 5.5 / step)
    cold = ndi.gaussian_filter(((owner == 2) | snow).astype(float), 5.5 / step)
    np.divide(cold, weight, out=cold, where=weight > 0)
    return byte_mask(vertices(cold))


def join_land(heights, owner, water, stone, step):
    """Match the western bank and relax only the correction into the eastern bank."""
    # Independently sampled coasts can disagree where a pass meets the sea.
    # Keep authored cliffs, water and the owning side fixed. Pin each eastern
    # edge cell to its western neighbors, then diffuse just the height delta.
    west = (owner == 1) & ~water
    east = (owner == 2) & ~water & ~stone
    cross = ndi.generate_binary_structure(2, 1)
    cross[1, 1] = False

    def neighbors(values):
        return ndi.convolve(values, cross, mode="constant")

    count = neighbors(west.astype(float))
    edge = east & (count > 0)
    delta = np.zeros_like(heights)
    delta[edge] = neighbors(heights * west)[edge] / count[edge] - heights[edge]
    delta[np.abs(delta) <= 0.02 + 1e-8] = 0  # one R16 unit
    if not delta.any():
        return
    # No flux across the shoreline or a cliff. About 12 m diffusion length
    # at the starter resolution, bounded on very fine grids.
    iterations = min(64, max(1, round((12 / step) ** 2)))
    rows, cols = np.nonzero(delta)
    region = (slice(max(0, rows.min() - iterations), rows.max() + iterations + 1),
              slice(max(0, cols.min() - iterations), cols.max() + iterations + 1))
    interior = east[region] & ~edge[region]
    count = np.maximum(1, neighbors(east[region].astype(float)))
    values = delta[region]
    for _ in range(iterations):
        values[interior] = neighbors(values)[interior] / count[interior]
    heights[region] += values


def prepare(west, east, out, bindings):
    line = connection(west, east)
    step = west["frame"]["cell_m"]
    sea = west["frame"]["sea_level_m"]
    boxes = np.array([r["frame"]["box"] for r in (west, east)], dtype=float)
    left, bottom = boxes[:, :2].min(axis=0)
    right, top = boxes[:, 2:].max(axis=0)
    require(((left <= line[:, 0]) & (line[:, 0] <= right)
             & (bottom <= line[:, 1]) & (line[:, 1] <= top)).all(), "pass outside the world")
    split = round(((line[0, 0] + line[-1, 0]) * 0.5 - left) / step)

    def padded(count):
        return QUADS * math.ceil(count / QUADS)

    cut = padded(split)
    cols = cut + padded((right - left) / step - split)
    rows = padded((top - bottom) / step)
    require(0 < cut < cols and rows * cols <= MAX_CELLS
            and all(QUADS <= n <= 2016 for n in (cut, cols - cut, rows)), "invalid or oversized output")
    left -= (cut - split) * step
    shape = (rows, cols)
    heights = np.full(shape, sea - 30.0)
    owner = np.zeros(shape, np.uint8)
    water = np.ones(shape, bool)
    forest = np.zeros(shape, bool)
    stone = np.zeros(shape, bool)
    snow = np.zeros(shape, bool)
    roads = Image.new("L", (cols + 1, rows + 1))
    pen = ImageDraw.Draw(roads)

    def xy(x, y):
        return round((x - left) / step), round((top - y) / step)

    # A region's padded frame may contain the other region's land and unowned
    # placeholders. Only the ground mask conveys title. Sea fills spare cells.
    for index, region in ((2, east), (1, west)):
        x, _, _, y = region["frame"]["box"]
        j, i = xy(x, y)
        require(abs(left + step*j - x) < 1e-5 and abs(top - step*i - y) < 1e-5, "unaligned cell centers")
        own = region["ground"] > 0
        block = np.s_[i:i+own.shape[0], j:j+own.shape[1]]
        bottom_cells = (region["water_classes"] == 1) & (owner[block] == 0)
        heights[block][bottom_cells] = region["height"][bottom_cells]
        heights[block][own] = region["height"][own]
        owner[block][own] = index
        water[block][own] = region["water_classes"][own] != 0
        forest[block][own] = region["vegetation"][own] > 0
        stone[block][own] = ((region["faces"] > 0) | (region["cover"] == 2))[own]
        snow[block][own] = region["cover"][own] == 3
        for way in region["ways"]["ways"]:
            width = 6 if way["kind"] == "road" else 3
            pen.line([xy(*p) for p in way["line"]], 255, width=max(1, round(width / step)))
    for point, expected in zip((line[0], line[-1]), (1, 2)):
        j, i = xy(*point)
        require(0 < i < rows and 0 < j < cols and owner[i, j] == expected, "pass must enter the other region")
    pen.line([xy(*p) for p in line], 255, width=max(1, round(6 / step)))
    join_land(heights, owner, water, stone, step)
    # Smooth the underwater transition to the apron without lifting any dry land.
    ocean = owner == 0
    require((heights[ocean] <= sea).all(), "non-submerged sea cells")
    depth = ndi.gaussian_filter(np.minimum(heights - sea, 0), max(1, 5 / step))
    heights[ocean] = sea + np.minimum(depth[ocean], -0.5)
    raw = vertex_heights(heights)
    meters = (raw.astype(float) - 32768) * 0.02
    slope = np.hypot(*np.gradient(meters, step))
    rock = byte_mask(np.maximum(np.pad(stone, ((0, 1), (0, 1))), (slope - 0.24) / 0.55))
    trail = byte_mask(ndi.gaussian_filter(np.asarray(roads, float) / 255, 0.6))
    biome = biome_mask(owner, snow, step)
    path = []
    for j in range(xy(*line[0])[0], xy(*line[-1])[0] + 1):
        x = left + j * step
        _, i = xy(x, np.interp(x, line[:, 0], line[:, 1]))
        require(0 < i < rows and 0 < j < cols and not water[i-1:i+1, j-1:j+1].any(),
                "pass touches water or leaves owned land")
        path.append([x * 100, (i * step - top) * 100, round(meters[i, j] * 100)])
    edge_x = (left + cut * step) * 100
    require(path[0][0] < edge_x < path[-1][0], "pass does not cross the joint")
    require(all(abs(a[2]-b[2]) <= 0.5 * math.dist(a[:2], b[:2]) for a, b in zip(path, path[1:])),
            "pass too steep to use as a walking test")
    start = path[0].copy()
    start[2] += 110

    # A six-meter clearance around the access route also keeps asset origins
    # out of collision probes. Use local random streams per tile and role.
    clear = (owner > 0) & ~water & (heights > sea + 1)
    clear = ndi.binary_erosion(clear, iterations=max(1, math.ceil(3 / step)))
    clear &= (slope[:-1, :-1] < 0.19) & (ndi.distance_transform_edt(trail == 0)[:-1, :-1] * step > 6)
    tiles = []
    files = {}
    slices = [(0, cut, west, "west"), (cut, cols, east, "east")]
    for k, (first, last, region, side) in enumerate(slices):
        key = region["name"]
        vertex = np.s_[:, first:last + 1]
        filename = key + ".r16"
        files[filename] = raw[vertex].tobytes()
        masks, instances = {}, []
        for label, pixels in (("Rock", rock), ("Trail", trail), ("Biome", biome)):
            masks[label] = key + "_" + label.lower() + ".raw"
            files[masks[label]] = pixels[vertex].tobytes()
        for role, mesh in sorted(bindings.get(side, {}).items()):
            require(role in ("rock", "tree") and isinstance(mesh, str) and re.fullmatch(r"/Game/(?:\w+/)*\w+", mesh),
                    "expected tree or rock with a /Game/ package path")
            tree = role == "tree"
            rng = np.random.default_rng(550 + 2*k + int(tree))
            valid = clear[:, first:last] & (owner[:, first:last] == k+1)
            valid &= forest[:, first:last] if tree else ~forest[:, first:last]
            candidates = np.argwhere(valid)
            transforms = []
            for row, col in rng.permutation(candidates):
                if len(transforms) == (54 if tree else 44):
                    break
                x, y = float((left + (first+col)*step)*100), float((row*step-top)*100)
                if any(math.hypot(x-a, y-b) < (850 if tree else 500) for a,b,*_ in transforms):
                    continue
                z = round(meters[row, first+col]*100 - (45 if tree else 38))
                transforms.append([x, y, z, int(rng.integers(360)), round(float(rng.uniform(0.82, 1.18)), 3)])
            if transforms:
                instances.append(dict(mesh=mesh, transforms=transforms, skeletal=tree))
        tiles.append(dict(id=key, width=last-first+1, height=rows+1, origin_cm=[(left+first*step)*100, -top*100, 0],
                          scale_cm=[step*100, step*100, 256], file=filename, color=[0.12, 0.27, 0.08],
                          secondary_color=[0.76, 0.83, 0.91], masks=masks, instances=instances))
    world = dict(tiles=tiles, sea_level_cm=sea*100, start_cm=start, crossing_cm=path)
    save_result(out, world, files)
    return world


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("west", type=Path)
    parser.add_argument("east", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bindings", type=Path)
    args = parser.parse_args()
    if MISSING:
        parser.error(f"missing {MISSING}: install NumPy, Pillow and SciPy from the cartography requirements")
    try:
        bindings = json.loads(args.bindings.read_bytes()) if args.bindings else {}
        require(isinstance(bindings, dict) and set(bindings) <= {"west", "east"}
                and all(isinstance(item, dict) for item in bindings.values()), "invalid bindings")
        world = prepare(read_region(args.west), read_region(args.east), args.output, bindings)
    except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    for tile in world["tiles"]:
        print(tile["id"], tile["width"], tile["height"], "instances", sum(len(g["transforms"]) for g in tile["instances"]))
    print(args.output / "world.json", len(world["crossing_cm"]), "pass samples")


if __name__ == "__main__":
    main()

