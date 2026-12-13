"""Verify the atlas-to-Landscape bridge without launching Unreal."""

import hashlib
import json
import os
from pathlib import Path
import runpy
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
BRIDGE = runpy.run_path(str(ROOT / "skills/game-engines/unreal/scenario-unreal-terrain/scripts/prepare/prepare.py"))


class Output(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.out = self.root / "terrain"

    def write(self, data=b"first"):
        BRIDGE["save_result"](self.out, {"tiles": []}, {"tile.r16": data})

    def test_unrelated_or_modified_files_are_safe(self):
        self.out.mkdir()
        raw = self.out / "tile.r16"
        raw.write_bytes(b"other")
        with self.assertRaises(ValueError):
            self.write()
        self.assertEqual(raw.read_bytes(), b"other")
        raw.unlink()
        self.write()
        raw.write_bytes(b"my edit")
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.write(b"second")
        self.assertEqual(raw.read_bytes(), b"my edit")
        raw.write_bytes(b"first")
        spec = self.out / "world.json"
        world = json.loads(spec.read_bytes())
        world["tiles"] = ["my edit"]
        spec.write_text(json.dumps(world), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.write()
        self.assertEqual(json.loads(spec.read_bytes()), world)

    def test_hardlinks_are_rejected_before_publication(self):
        self.write()
        raw = self.out / "tile.r16"
        duplicate = self.root / "outside"
        try:
            duplicate.hardlink_to(raw)
        except OSError as error:
            self.skipTest(f"no hardlink privileges: {error}")
        with self.assertRaisesRegex(ValueError, "links"):
            self.write(b"second")
        self.assertEqual(duplicate.read_bytes(), b"first")

    def test_symlinks_are_rejected_before_publication(self):
        self.write()
        raw = self.out / "tile.r16"
        duplicate = self.root / "outside"
        raw.rename(duplicate)
        try:
            raw.symlink_to(duplicate)
        except OSError as error:
            self.skipTest(f"no symlink privileges: {error}")
        with self.assertRaisesRegex(ValueError, "links"):
            self.write(b"second")
        self.assertEqual(duplicate.read_bytes(), b"first")

    def test_hash_and_id_validation(self):
        manifest = self.root / "manifest.json"
        source = self.root / "ways.json"
        source.write_bytes(b"stale")
        data = dict(format=1, region="west", frame=dict(unit="m", axes=["east", "north"], box=[0, 0, 2, 2],
                    cell_m=2, rows=1, cols=1, sea_level_m=0), layers={"ways": {"file": source.name, "sha256": "0"*64}})
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "stale"):
            BRIDGE["read_region"](self.root)
        data["region"] = "a" * 81
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "region ID"):
            BRIDGE["read_region"](self.root)


@unittest.skipIf(BRIDGE["MISSING"], "requires the cartography Python dependencies")
class Landscapes(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.out = self.root / "terrain"
        self.west = self.export("west", "east", 0, 112)
        self.east = self.export("east", "west", 112, 252)

    def export(self, name, other, left, right):
        # A true biome boundary at 112 m and a rectangular split at 126 m.
        folder = self.root / name
        folder.mkdir()
        width = (right - left) // 2
        frame = dict(unit="m", axes=["east", "north"], box=[left, 0, right, 126],
                     origin="sample", cell_m=2, rows=63, cols=width, sea_level_m=0)
        layers = {}

        def register(key, file, **meta):
            layers[key] = dict(file=file.name, sha256=hashlib.sha256(file.read_bytes()).hexdigest(), **meta)

        for key in ("height", "ground", "cover", "faces", "vegetation", "water_classes"):
            height = key == "height"
            file = folder / (key + ".png")
            value = {"height": 700, "ground": 1}.get(key, 0)
            BRIDGE["Image"].new("I;16" if height else "L", (width, 63), value).save(file)
            register(key, file, bits=16 if height else 8)
        layers["height"].update(step_m=0.02, offset_m=0)
        border = dict(to=other, kind="land", owner="west")
        route = dict(between=["west", "east"], line=[[84, 64], [168, 64]])
        for key, data in (("ways", dict(ways=[], passages=[route])), ("borders", dict(borders=[border]))):
            file = folder / (key + ".json")
            file.write_text(json.dumps(data), encoding="utf-8")
            register(key, file)
        spec = dict(region=name, world="test", frame=frame, format=1, layers=layers)
        (folder / "manifest.json").write_text(json.dumps(spec), encoding="utf-8")
        return BRIDGE["read_region"](folder)

    def build(self, bindings=None):
        BRIDGE["prepare"](self.west, self.east, self.out, bindings or {})
        return json.loads((self.out / "world.json").read_bytes())

    def test_height_masks_and_geographic_transition(self):
        np = BRIDGE["np"]
        spec = self.build()
        a, b = spec["tiles"]
        self.assertEqual(a["color"], b["color"])
        self.assertEqual(a["secondary_color"], b["secondary_color"])
        self.assertEqual(a["origin_cm"], [0, -12600, 0])
        self.assertEqual(b["origin_cm"], [12600, -12600, 0])
        self.assertEqual(spec["start_cm"], [8400, -6400, 1510])
        self.assertEqual(spec["crossing_cm"], [[x, -6400, 1400] for x in range(8400, 16801, 200)])
        for key in ("height", "Biome", "Trail", "Rock"):
            def read(tile):
                name = tile["file"] if key == "height" else tile["masks"][key]
                return np.fromfile(self.out / name, dtype="<u2" if key == "height" else "u1").reshape(64, 64)
            left, right = read(a), read(b)
            np.testing.assert_array_equal(left[:, -1], right[:, 0])
            if key == "height":
                self.assertTrue((left == 32768 + 700).all())
            if key == "Biome":
                self.assertLessEqual(abs(int(left[31, 56]) - 128), 1)
                self.assertGreater(left[31, 63], 250)
                width = ((left[31] >= 26) & (left[31] <= 229)).sum() * 2
                self.assertTrue(10 <= width <= 20)
        self.west["cover"] = self.west["cover"].copy()
        self.west["cover"][:24, :24] = 3
        self.build()
        self.assertEqual((self.out / a["masks"]["Biome"]).read_bytes()[0], 255)

    def test_repeat_surface_only_and_eastern_summit(self):
        self.build()
        for f in self.out.iterdir():
            os.utime(f, (1000000000, 1000000000))
        old = {f: f.stat().st_mtime_ns for f in self.out.iterdir()}
        self.build()
        self.assertEqual(old, {f: f.stat().st_mtime_ns for f in self.out.iterdir()})
        bindings = {"east": {"rock": "/Game/Examples/Rock"}}
        before = self.build(bindings)
        self.assertTrue(before["tiles"][1]["instances"])
        self.assertEqual([f.name for f, stamp in old.items() if stamp != f.stat().st_mtime_ns], ["world.json"])
        self.east["height"][12:18, 45:54] += 4
        after = self.build(bindings)
        self.assertEqual(before["tiles"][0], after["tiles"][0])
        self.assertEqual({f.name for f, stamp in old.items() if stamp != f.stat().st_mtime_ns},
                         {"east.r16", "east_rock.raw", "world.json"})

    def test_join_preserves_owner_water_and_faces(self):
        np = BRIDGE["np"]
        owner = np.ones((32, 96), dtype=np.uint8)
        owner[:, 24:] = 2
        heights = np.where(owner == 1, 23.0, 43.0)
        water = np.zeros_like(heights, dtype=bool)
        stone = water.copy()
        water[1, 24] = stone[2, 24] = True
        BRIDGE["join_land"](heights, owner, water, stone, 2)
        self.assertTrue((heights[:, :24] == 23).all())
        self.assertTrue((heights[water | stone] == 43).all())
        self.assertEqual(heights[10, 24], 23)
        self.assertTrue(23 < heights[10, 25] < 43)
        self.assertEqual(heights[10, -1], 43)

    def test_bad_pass_and_oversized_tile_fail_before_writing(self):
        self.east["water_classes"] = self.east["water_classes"].copy()
        self.east["water_classes"][31, 7] = 2
        with self.assertRaisesRegex(ValueError, "water"):
            self.build()
        self.east["frame"]["box"][2] = 6000
        with self.assertRaisesRegex(ValueError, "oversized"):
            self.build()
        self.assertFalse(self.out.exists())
