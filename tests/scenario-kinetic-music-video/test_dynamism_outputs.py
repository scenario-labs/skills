"""dynamism_check.py: the targets, reports and sheets it writes, and the input it refuses. dynamism_fixtures.py
encodes with ffmpeg."""

import json
import re
import subprocess
import unittest

import numpy as np

import dynamism_fixtures as fx
from dynamism_project import MeasureCase, Project, run


class OutputTest(MeasureCase):
    """The command line on clips with known content."""

    def test_usage_without_arguments(self):
        r = run(self.dir)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("usage", r.stderr)

    def test_write_targets_round_trips_through_the_gate(self):
        p = Project(self)
        r, _ = p.measure(self.two, "--span", "high=0:3", "--span", "end=3:5:calm", "--write-targets",
                         "analysis/targets.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("WARN", r.stdout)
        tg = json.loads((p.dir / "analysis" / "targets.json").read_text())
        self.assertEqual(set(tg), {"high", "calm", "from"})
        self.assertEqual(set(tg["from"]), {"high", "calm"})
        self.assertIn("high 0-3 s", tg["from"]["high"])
        self.assertAlmostEqual(tg["calm"]["hold_max_s"], 2.5, delta=0.05)  # 2.0 s card hold x 1.25
        r, j = p.gate(self.two, "--span", "a=0:3:high", "--span", "end=3:5:calm")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(j["targets"]["calm"], tg["calm"])
        again, _ = p.measure(self.two, "--span", "high=0:3", "--write-targets", "analysis/targets.json")
        self.assertEqual(again.returncode, 2)
        self.assertIn("--force", again.stderr)
        mid, _ = p.measure(self.two, "--span", "mid=0:3", "--write-targets", "analysis/targets.json")
        self.assertEqual(mid.returncode, 0, mid.stderr)  # a new energy merges in
        self.assertEqual(set(json.loads((p.dir / "analysis" / "targets.json").read_text())),
                         {"high", "calm", "mid", "from"})
        forced, _ = p.measure(self.two, "--span", "chorus=0.5:2.5:high", "--write-targets", "analysis/targets.json",
                              "--force")
        self.assertEqual(forced.returncode, 0, forced.stderr)
        src = json.loads((p.dir / "analysis" / "targets.json").read_text())["from"]
        self.assertEqual(set(src), {"high", "calm", "mid"})
        self.assertIn("chorus 0.5-2.5 s", src["high"])
        self.assertNotIn("high 0-3 s", src["high"])  # the replaced span no longer reads as the source
        self.assertEqual(src["calm"], tg["from"]["calm"])

    def test_write_targets_warns_when_energies_run_backwards(self):
        p = Project(self)
        r, _ = p.measure(self.two, "--span", "verse=0:3:calm", "--span", "pre=3:5:mid", "--write-targets",
                         "analysis/targets.json")
        self.assertEqual(r.returncode, 0, r.stderr)  # a warning, never a failure
        self.assertTrue((p.dir / "analysis" / "targets.json").exists())
        warn = re.search(r"WARN targets out of order across energies: (.+)", r.stdout)
        self.assertIsNotNone(warn, r.stdout)
        for k in ("motion_min calm", "still_max calm", "hold_max_s calm"):
            self.assertIn(k, warn.group(1))

    def test_write_targets_warns_against_a_default_energy(self):
        p = Project(self)
        r, _ = p.measure(self.two, "--span", "verse=0:3:calm", "--write-targets", "analysis/targets.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(set(json.loads((p.dir / "analysis" / "targets.json").read_text())), {"calm", "from"})
        warn = re.search(r"WARN targets out of order across energies: (.+)", r.stdout)
        self.assertIsNotNone(warn, r.stdout)  # the busy calm span is held to more than the default mid
        self.assertIn("motion_min calm", warn.group(1))
        self.assertIn("mid 1 (default)", warn.group(1))

    def test_write_targets_keeps_a_note_until_an_energy_is_replaced(self):
        p = Project(self)
        path = p.write("analysis/targets.json", json.dumps({"calm": {"hold_max_s": 1.2}, "from": "set by hand"}))
        r, _ = p.measure(self.two, "--span", "high=0:3", "--write-targets", str(path))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(set(json.loads(path.read_text())["from"]), {"note", "high"})
        r, _ = p.measure(self.two, "--span", "calm=3:5", "--write-targets", str(path), "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(set(json.loads(path.read_text())["from"]), {"high", "calm"})

    def test_measure_reports_and_never_fails(self):
        r, j = Project(self).measure(self.five)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["per_second"]), 9)
        self.assertIn(6.0, [x["t"] for x in j["busiest"]])  # the strobe second
        self.assertIn("busiest", r.stdout)

    def test_crop_keeps_a_caption_band_out(self):
        still = self.view(300)
        frames = []
        for i in range(120):
            f = still.copy()
            f[150:, :] = np.random.default_rng(i // 5).integers(0, 255, (30, fx.W), dtype=np.uint8)
            frames.append(f)
        clip = self.dir / "caption.mp4"
        fx.encode(clip, frames)
        p = Project(self)
        _, raw = p.measure(clip)
        _, cropped = p.measure(clip, "--crop", f"{fx.W}:150:0:0")
        self.assertLess(raw["spans"][0]["still_share"], 0.1)
        self.assertGreater(cropped["spans"][0]["still_share"], 0.9)
        self.assertEqual(cropped["crop"], f"{fx.W}:150:0:0")

    def test_cut_density_warns_when_it_falls(self):
        frames = [self.view(3000 + i if (i // 15) % 2 else 100 + i) for i in range(120)]
        frames += fx.five_segments(self.view)[:120]
        clip = self.dir / "density.mp4"
        fx.encode(clip, frames)
        r, j = Project(self).gate(clip, "--span", "c=0:2:calm", "--span", "h=2:4:high")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertGreaterEqual(j["sections"][0]["cuts"], 6)
        self.assertEqual(j["sections"][0]["cuts_per_bar"], j["sections"][0]["cuts"])  # 2 s, with a 2 s bar
        self.assertIn("WARN cut density", r.stdout)
        self.assertFalse(j["cut_density"]["climbs"])

    def test_preview_agrees_with_master(self):
        big = fx.viewer(fx.texture(5, 4000, 440), 640, 360)
        master = self.dir / "master.mp4"
        frames = [big(8 * int(i / 60 * 24)) for i in range(120)] + [big(900)] * 54
        frames += [np.full((360, 640), 235 if (i // 6) % 2 else 16, np.uint8) for i in range(60)]
        fx.encode(master, frames, size=(640, 360))
        preview = self.dir / "preview.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(master), "-vf", "fps=30,scale=320:180",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(preview)], check=True)
        p = Project(self)
        spans = ("--span", "f=0:2:high", "--span", "h=2:2.9:calm", "--span", "s=2.9:3.9:showcase")
        _, jm = p.gate(master, *spans)
        _, jp = p.gate(preview, *spans)
        for a, b in zip(jm["sections"], jp["sections"]):
            self.assertAlmostEqual(a["still_share"], b["still_share"], delta=0.05, msg=a["id"])
            self.assertAlmostEqual(a["longest_hold_s"], b["longest_hold_s"], delta=0.05, msg=a["id"])
            self.assertAlmostEqual(a["median_motion"], b["median_motion"], delta=0.2 * max(a["median_motion"], 1))
        self.assertEqual(jm["photosensitivity"]["max_flashes_per_s"], jp["photosensitivity"]["max_flashes_per_s"])

    def test_outputs_refuse_overwrite_without_force(self):
        p = Project(self)
        r = run(p.dir, "gate", str(self.two), "--span", "a=0:3:high", "--json", "out.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        again = run(p.dir, "gate", str(self.two), "--span", "a=0:3:high", "--json", "out.json")
        self.assertEqual(again.returncode, 2)
        self.assertIn("--force", again.stderr)
        forced = run(p.dir, "gate", str(self.two), "--span", "a=0:3:high", "--json", "out.json", "--force")
        self.assertEqual(forced.returncode, 0, forced.stderr)
        onto = run(p.dir, "gate", str(self.two), "--span", "a=0:3:high", "--json", str(self.two))
        self.assertEqual(onto.returncode, 2)
        self.assertIn("is the video", onto.stderr)
        r = run(p.dir, "gate", str(self.five), "--span", "h=3:4.2:mid", "--sheets", "sheets")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(list((p.dir / "sheets").glob("hold_h_*.jpg")))
        again = run(p.dir, "gate", str(self.five), "--span", "h=3:4.2:mid", "--sheets", "sheets")
        self.assertEqual(again.returncode, 2)
        self.assertIn("--force", again.stderr)

    def test_outputs_make_missing_folders(self):
        p = Project(self)
        for args in (("gate", str(self.two), "--span", "a=0:3:high", "--json", "out/final/v1.json"),
                     ("measure", str(self.two), "--json", "analysis/refs/two.json")):
            r = run(p.dir, *args)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue((p.dir / args[-1]).is_file(), args[0])
        p.write("blocked", "a file, not a folder")
        for flag in ("--json", "--sheets"):
            r = run(p.dir, "measure", str(self.two), flag, "blocked/two")
            self.assertEqual(r.returncode, 2, flag)
            self.assertIn("cannot write there", r.stderr)
            self.assertNotIn("dynamism measure", r.stdout)  # refused before decoding

    def test_bad_input_exits_2(self):
        p = Project(self)
        r = run(p.dir, "gate", "missing.mp4", "--span", "a=0:1")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no such file", r.stderr)
        r = run(p.dir, "gate", str(self.two))
        self.assertEqual(r.returncode, 2)
        self.assertIn("no sections", r.stderr)
        r = run(p.dir, "gate", str(self.two), "--span", "a=0:3:loud")
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
