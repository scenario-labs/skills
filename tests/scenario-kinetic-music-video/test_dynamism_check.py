"""dynamism_check.py: holds, still share and flashes judged on synthetic clips, and the sections it judges them by.
test_dynamism_motion.py covers what it measures, test_dynamism_outputs.py what it writes."""

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import numpy as np

import dynamism_fixtures as fx
from dynamism_project import FFMPEG, NODE, SKILL, MeasureCase, Project, dc


class PureTest(unittest.TestCase):
    """No ffmpeg, no node: the flash counter, windows, section rules and targets."""

    def flashes(self, lum):
        tr = dc.flash_transitions(np.asarray(lum, float))
        return len(tr), dc.max_flashes(tr)[0]

    def test_flash_counter_follows_wcag_pairs(self):
        t = np.arange(0, 3, 1 / 60)
        self.assertEqual(self.flashes(np.clip(t / 2, 0, 1))[0], 1)  # a slow fade is one change, half a flash
        self.assertEqual(self.flashes(np.where(np.arange(len(t)) == 60, 1.0, 0.0)), (2, 1.0))  # one-frame flash
        self.assertEqual(self.flashes(np.where(t >= 1, 0.9, 0.05))[0], 1)  # a cut from dark to a white ground
        self.assertEqual(self.flashes(0.4 + 0.025 * np.sin(2 * np.pi * 10 * t))[0], 0)  # a 0.05 ripple
        self.assertEqual(self.flashes(np.where((t % 0.2) < 0.1, 0.85, 0.97))[0], 0)  # darker side above 0.80
        self.assertGreaterEqual(self.flashes(0.3 + 0.06 * np.sign(np.sin(2 * np.pi * 8 * t)))[1], 7.5)  # 8 Hz, 0.12
        self.assertGreaterEqual(self.flashes(np.where((t % 0.2) < 0.1, 0.0, 1.0))[1], 4.5)  # 5 Hz strobe
        self.assertEqual(self.flashes(0.1 + 0.3 * ((t % 0.5) < 1 / 30))[1], 2.0)  # a flash on every beat at 120 BPM
        three = self.flashes(np.where((t % (1 / 3)) < 1 / 6, 0.05, 0.9))[1]
        four = self.flashes(np.where((t % 0.25) < 0.125, 0.05, 0.9))[1]
        self.assertLessEqual(three, dc.FLASH_MAX)
        self.assertGreater(four, dc.FLASH_MAX)

    def test_flash_amplitude_spans_the_whole_swing(self):
        tr = dc.flash_transitions(np.array([0.0] * 10 + [0.5] * 10 + [1.0] * 10 + [0.0] * 10))
        self.assertEqual([(d, round(a, 2)) for _, d, a in tr], [(1, 1.0), (-1, 1.0)])

    def test_max_in_window(self):
        self.assertEqual(dc.max_in_window([0, 0.5, 0.99, 1.0, 1.5])[0], 3)
        self.assertEqual(dc.max_in_window([]), (0, None))

    def test_sections_are_the_lowest_z_entry_at_each_instant(self):
        tl = [
            {"id": "verse", "start": 0, "end": 4, "z": 0},
            {"id": "lyrics", "start": 0, "end": 8, "z": 50},  # covered wherever a section plays: an overlay
            {"id": "flash", "start": 1, "end": 1.5, "z": 10},  # fully covered by verse: never a section
            {"id": "chorus", "start": 4, "end": 6, "z": 1},  # z only orders the stack: nothing covers it
            {"id": "bridge", "start": 6, "end": 8},  # no z reads as 0
            {"id": "twin", "start": 6, "end": 8, "z": 0},  # a tie: the first listed is drawn at the bottom
            {"id": "hud", "start": 0, "end": 9999, "z": 100},
            {"id": "spine", "start": 0, "end": 1e9, "z": 90},  # end: Infinity, as node serializes it
        ]
        secs = dc.sections_from_timeline(tl, "landscape")
        self.assertEqual([(s["id"], s["start"], s["end"]) for s in secs],
                         [("verse", 0, 4), ("chorus", 4, 6), ("bridge", 6, 8)])
        tail = dc.sections_from_timeline([{"id": "a", "start": 0, "end": 2}, {"id": "o", "start": 0, "end": 3, "z": 5}],
                                         "landscape")
        self.assertEqual([(s["id"], s["start"], s["end"]) for s in tail], [("a", 0, 2), ("o", 2, 3)])

    def test_sections_filter_like_the_engine(self):
        tl = [
            {"id": "hook", "start": 0, "end": 2, "canvas": ["LANDSCAPE", "square"]},
            {"id": "hook_v", "start": 0, "end": 2, "canvas": "Portrait "},
            {"id": "outro", "start": 2, "end": 4, "variant": "a"},
            {"id": "outro_b", "start": 2, "end": 5, "variant": "b"},
        ]
        def ids(secs):
            return [s["id"] for s in secs]

        self.assertEqual(ids(dc.sections_from_timeline(tl, "landscape")), ["hook", "outro"])
        self.assertEqual(ids(dc.sections_from_timeline(tl, "portrait", "b")), ["hook_v", "outro_b"])
        self.assertEqual(ids(dc.sections_from_timeline(tl, "square")), ["hook", "outro"])
        only = dc.sections_from_timeline(tl, "landscape", "a", only=["outro_b", "hud"])  # --only skips the variant
        self.assertEqual([(s["id"], s["end"]) for s in only], [("outro_b", 5)])
        with self.assertRaises(dc.BadInput):
            dc.sections_from_timeline([{"id": "x", "start": 0, "end": 1, "canvas": "tall"}], "landscape")
        with self.assertRaises(dc.BadInput):
            dc.sections_from_timeline([{"id": "x", "start": 0, "end": 1, "energy": "loud"}], "landscape")

    def test_energy_from_the_song_envelope(self):
        audio = json.loads(fx.audio_json())
        self.assertEqual(dc.energy_of({"start": 3.0, "end": 4.2}, audio), ("calm", "audio"))
        self.assertEqual(dc.energy_of({"start": 0.0, "end": 3.0}, audio), ("mid", "audio"))
        loud = json.loads(fx.audio_json(quiet=(0.0, 6.0)))
        self.assertEqual(dc.energy_of({"start": 6.0, "end": 9.0}, loud), ("high", "audio"))
        # At 3:00 the 60 Hz nominal rate lands 0.24 s late, half of this 0.5 s quiet span.
        late = json.loads(fx.audio_json(duration=200.0, quiet=(180.0, 180.5), level=0.45))
        self.assertEqual(dc.energy_of({"start": 180.0, "end": 180.5}, late), ("calm", "audio"))
        self.assertEqual(dc.energy_of({"start": 9.0, "end": 11.0}, audio), ("showcase", "audio"))
        self.assertEqual(dc.energy_of({"start": 0, "end": 1, "energy": "mid", "from": "timeline"}, audio),
                         ("mid", "timeline"))
        self.assertEqual(dc.energy_of({"start": 0, "end": 1}, None), ("mid", "default"))

    def test_bar_and_beat(self):
        audio = json.loads(fx.audio_json())
        self.assertEqual(dc.bar_beat(3.0, audio), (2, 3))
        self.assertEqual(dc.bar_beat(5.0, audio), (3, 3))
        self.assertEqual(dc.bar_beat(1.0, None), (None, None))

    def test_targets_merge_key_by_key_and_reject_unknown_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.json"
            p.write_text(json.dumps({"high": {"motion_min": 3}, "from": "a note"}))
            tg, src = dc.load_targets(str(p))
            self.assertEqual(tg["high"], dict(dc.DEFAULT_TARGETS["high"], motion_min=3.0))
            self.assertEqual(tg["calm"], dc.DEFAULT_TARGETS["calm"])
            for bad in ({"loud": {}}, {"high": {"hold": 1}}, {"high": {"hold_max_s": "1"}}, {"showcase": {}}):
                p.write_text(json.dumps(bad))
                with self.assertRaises(dc.BadInput):
                    dc.load_targets(str(p))

    def test_targets_out_of_order_across_energies(self):
        self.assertEqual(dc.out_of_order(dc.DEFAULT_TARGETS), [])
        inverted = {"high": {"still_max": 0.178, "hold_max_s": 0.3, "motion_min": 1.67},
                    "calm": {"still_max": 0.344, "hold_max_s": 0.3, "motion_min": 1.01},
                    "mid": {"still_max": 0.333, "hold_max_s": 0.3, "motion_min": 0.9}, "from": {}}
        self.assertEqual(dc.out_of_order(inverted), ["motion_min calm 1.01 > mid 0.9"])
        partial = {"calm": {"hold_max_s": 1.2}, "high": {"hold_max_s": 1.5, "motion_min": 2.0}}
        self.assertEqual(dc.out_of_order(partial), ["hold_max_s mid 1 (default) < high 1.5"])

    def test_targets_order_counts_the_defaults_the_gate_fills_in(self):
        # calm and high spans only, as the measure example writes: the gate holds mid to its defaults
        written = {"calm": {"still_max": 0.344, "hold_max_s": 0.3, "motion_min": 1.01},
                   "high": {"still_max": 0.178, "hold_max_s": 0.3, "motion_min": 1.67}, "from": {}}
        self.assertEqual(dc.out_of_order(written),
                         ["motion_min calm 1.01 > mid 1 (default)", "hold_max_s calm 0.3 < mid 1 (default)"])
        effective, _ = dc.load_targets(None)
        effective.update({k: v for k, v in written.items() if k != "from"})
        self.assertEqual([s.replace(" (default)", "") for s in dc.out_of_order(written)], dc.out_of_order(effective))

    def test_documented_targets_example_parses(self):
        doc = (SKILL / "references" / "dynamism.md").read_text()
        block = re.search(r"```json\n(.*?)```", doc, re.S).group(1)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "targets.json"
            p.write_text(block)
            tg, _ = dc.load_targets(str(p))
        self.assertIn("from", json.loads(block))
        self.assertNotEqual(tg["high"], dc.DEFAULT_TARGETS["high"])


class GateTest(MeasureCase):
    """What the gate fails, on clips with known content."""

    def test_frozen_stretch_is_a_hold_with_bar_and_beat(self):
        r, j = Project(self).gate(self.five, "--span", "h=3:4.2:mid")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        sec = j["sections"][0]
        self.assertAlmostEqual(sec["holds"][0]["t"], 3.0, delta=0.02)
        self.assertAlmostEqual(sec["holds"][0]["s"], 1.2, delta=0.03)
        self.assertEqual((sec["holds"][0]["bar"], sec["holds"][0]["beat"]), (2, 3))
        self.assertEqual(sec["result"], "fail")
        self.assertTrue(any("hold" in f for f in sec["failures"]))

    def test_spans_and_holds_use_song_time_under_start(self):
        r, j = Project(self).gate(self.five, "--start", "2", "--span", "h=5:6.2:mid")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        hold = j["sections"][0]["holds"][0]
        self.assertAlmostEqual(hold["t"], 5.0, delta=0.02)
        self.assertEqual((hold["bar"], hold["beat"]), (3, 3))
        self.assertEqual(j["per_second"][0]["t"], 2.0)

    def test_still_share_and_motion_each_fail_a_section(self):
        frames, x = [], 0
        for i in range(120):  # 6 moving frames, then a 0.4 s hold, every 0.5 s: each hold passes high's 0.5 s
            frames.append(self.view(x))
            x += 4 if i % 30 < 6 else 0
        frames += fx.drift(fx.texture(3, 2 * fx.W + 800, 2 * fx.H), 1.0)  # live but slow: 1.0 against high's 2.0
        clip = self.dir / "share_motion.mp4"
        fx.encode(clip, frames)
        r, j = Project(self).gate(clip, "--span", "parked=0:2:high", "--span", "slow=2:4:high")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        parked, slow = j["sections"]
        self.assertRegex(" | ".join(parked["failures"]), r"^still \d+% > 15%$")
        self.assertRegex(" | ".join(slow["failures"]), r"^motion \d\.\d < 2\.0$")
        self.assertIn("GATE FAILED: parked@0, slow@2", r.stdout)

    def test_section_under_1s_is_reported_not_judged(self):
        r, j = Project(self).gate(self.two, "--span", "a=0:3:high", "--span", "tail=3:3.9:high")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        tail = j["sections"][1]
        self.assertEqual((tail["result"], tail["failures"]), ("short", []))
        self.assertGreater(tail["longest_hold_s"], dc.DEFAULT_TARGETS["high"]["hold_max_s"])  # judged, it fails

    def test_a_flash_in_and_out_is_one_cut(self):
        white = np.full((fx.H, fx.W), 250, np.uint8)
        before, after = [self.view(300 + 2 * i) for i in range(60)], [self.view(420 + 2 * i) for i in range(60)]
        for k in (1, 4, 6):  # 4 frames at 60 fps, or 2 in a 30 fps preview, read as two cuts
            m, _ = self.summary(f"flash{k}", before + [white] * k + after)
            self.assertEqual(m["cuts"], [60], f"a {k}-frame flash")
        m, _ = self.summary("insert", before + [self.view(2000)] * 6 + [self.view(3000 + 2 * i) for i in range(60)])
        self.assertEqual(m["cuts"], [60, 66])  # an insert, then a third shot: two cuts

    def test_rotation_tag_is_applied(self):
        tall = fx.viewer(fx.texture(9, 600, 3000), 180, 320)
        frames = [tall(0, 4 * i) for i in range(120)]
        upright, coded, rotated = (self.dir / f"{n}.mp4" for n in ("upright", "coded", "rotated"))
        fx.encode(upright, frames, size=(180, 320))
        fx.encode(coded, [np.ascontiguousarray(np.rot90(f)) for f in frames], size=(320, 180))
        tag = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-display_rotation:v:0", "-90", "-i",
                              str(coded), "-c", "copy", str(rotated)], capture_output=True)
        shown = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(rotated), "-frames:v", "1", "-f",
                                "image2pipe", "-c:v", "ppm", "-"], capture_output=True).stdout[:16].split()[1:3]
        if tag.returncode or shown != [b"180", b"320"]:
            self.skipTest("this ffmpeg cannot tag a display rotation")
        m = dc.measure(str(upright))
        want = dc.summarize(m, 0, m["n"], 0, None)["median_motion"]
        m = dc.measure(str(rotated))
        self.assertEqual(m["size"], [180, 320])  # ffprobe's coded size is 320x180
        self.assertAlmostEqual(dc.summarize(m, 0, m["n"], 0, None)["median_motion"], want, delta=0.05 * want)
        _, j = Project(self).gate(rotated, "--span", "a=0:2:high")
        self.assertEqual(j["canvas"], "portrait")

    def test_strobe_fails_photosensitivity_even_in_showcase(self):
        r, j = Project(self).gate(self.five, "--span", "s=6:7:showcase")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertGreaterEqual(j["photosensitivity"]["max_flashes_per_s"], 4.5)
        self.assertEqual(j["sections"][0]["result"], "exempt")
        self.assertIn("flashes", r.stdout)
        self.assertIn("FAIL", r.stdout)
        self.assertIn("photosensitivity", j["failed"])

    def test_showcase_is_exempt_from_holds(self):
        p = Project(self)
        r, j = p.gate(self.two, "--span", "a=0:3:high", "--span", "end=3:5:showcase")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([s["result"] for s in j["sections"]], ["pass", "exempt"])
        self.assertIn("ALL GATES PASS", r.stdout)
        r, j = p.gate(self.two, "--span", "a=0:3:high", "--span", "end=3:5:mid")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(any("hold" in f for f in j["sections"][1]["failures"]))
        self.assertIn("GATE FAILED: end@3", r.stdout)

    def test_targets_file_overrides_defaults(self):
        p = Project(self)
        p.write("analysis/targets.json", json.dumps({"mid": {"hold_max_s": 3, "still_max": 1.0, "motion_min": 0}}))
        r, j = p.gate(self.two, "--span", "a=0:3:high", "--span", "end=3:5:mid")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(j["targets"]["source"], "analysis/targets.json")
        p.write("analysis/targets.json", json.dumps({"mid": {"hold": 3}}))
        r, _ = p.gate(self.two, "--span", "a=0:3:high")
        self.assertEqual(r.returncode, 2)
        self.assertIn("hold", r.stderr)


@unittest.skipUnless(FFMPEG and NODE, "needs ffmpeg, ffprobe and node")
class TimelineTest(unittest.TestCase):
    """Sections read from engine/timeline.js through node, as the engine composites them."""

    TIMELINE = """const B = (n) => n * 0.5;
export const CANVAS = 'landscape';
export const TIMELINE = [
  { id: 'verse', start: 0, end: B(6), z: 0, energy: 'high' },
  { id: 'hold', start: B(6), end: 4.2, z: 0 },
  { id: 'chorus', start: 4.2, end: 6, z: 0, canvas: 'landscape', energy: 'high' },
  { id: 'chorus_v', start: 4.2, end: 6, z: 0, canvas: 'portrait' },
  { id: 'flash', start: 6, end: 7, z: 0, energy: 'showcase' },
  { id: 'end', start: 7, end: 9, z: 0, variant: 'a', energy: 'showcase' },
  { id: 'end_b', start: 7, end: 9, z: 0, variant: 'b', energy: 'mid' },
  { id: 'lyrics', start: 0, end: 9, z: 50 },
  { id: 'spine', start: 0, end: Infinity, z: 60 },
  { id: 'hud', start: 0, end: 9999, z: 100 },
];
"""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.view = staticmethod(fx.viewer(fx.texture()))
        cls.five = cls.dir / "five.mp4"
        fx.encode(cls.five, fx.five_segments(cls.view))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def project(self, timeline=None, audio=None):
        p = Project(self, audio)
        p.write("engine/timeline.js", timeline or self.TIMELINE)
        return p

    def test_sections_follow_canvas_variant_and_base_layer(self):
        p = self.project()
        r, j = p.gate(self.five)
        self.assertEqual([s["id"] for s in j["sections"]], ["verse", "hold", "chorus", "flash", "end"], r.stderr)
        self.assertEqual(j["sections_from"], "engine/timeline.js")
        r, j = p.gate(self.five, "--variant", "b")
        self.assertEqual([s["id"] for s in j["sections"]][-1], "end_b", r.stderr)
        self.assertTrue(any("hold" in f for f in j["sections"][-1]["failures"]))

    def test_untagged_section_takes_energy_from_audio(self):
        _, j = self.project().gate(self.five)
        hold = j["sections"][1]
        self.assertEqual((hold["id"], hold["energy"], hold["energy_from"]), ("hold", "calm", "audio"))
        self.assertEqual(j["sections"][0]["energy_from"], "timeline")
        self.assertEqual(hold["result"], "fail")  # 1.2 s frozen against calm's 1.0 s

    def test_section_after_song_end_is_showcase(self):
        tl = self.TIMELINE.replace("energy: 'showcase' }", "}")
        _, j = self.project(tl, fx.audio_json(duration=7.0)).gate(self.five)
        end = j["sections"][-1]
        self.assertEqual((end["id"], end["energy"], end["energy_from"]), ("end", "showcase", "audio"))

    def test_only_judges_the_named_variant(self):
        tl = """export const TIMELINE = [
  { id: 'outro', start: 4, end: 6, z: 0, variant: 'a' },
  { id: 'outro_b', start: 4, end: 9, z: 0, variant: 'b' },
  { id: 'hud', start: 0, end: 9999, z: 100 },
];
"""
        p = self.project(tl)
        two = self.dir / "two.mp4"
        if not two.exists():
            fx.encode(two, fx.five_segments(self.view)[:180] + [self.view(2600)] * 120)
        r, j = p.gate(two, "--only", "outro_b,hud", "--start", "4")
        self.assertEqual([(s["id"], s["start"], s["end"]) for s in j["sections"]], [("outro_b", 4, 9)], r.stderr)
        self.assertEqual(j["only"], ["outro_b", "hud"])
        r, j = p.gate(two, "--start", "4")
        self.assertEqual([s["id"] for s in j["sections"]], ["outro"], r.stderr)
        self.assertIn("WARN gap 6.00-9.00", r.stdout)

    def test_portrait_video_takes_portrait_entries(self):
        tall = fx.viewer(fx.texture(9, 600, 3000), 180, 320)
        clip = self.dir / "tall.mp4"
        fx.encode(clip, [tall(0, 4 * int(i / 60 * 24)) for i in range(90)], size=(180, 320))
        tl = """export const TIMELINE = [
  { id: 'chorus', start: 0, end: 1.5, z: 0, canvas: 'landscape' },
  { id: 'chorus_v', start: 0, end: 1.5, z: 0, canvas: 'portrait', energy: 'high' },
];
"""
        r, j = self.project(tl).gate(clip)
        self.assertEqual(j["canvas"], "portrait", r.stderr)
        self.assertEqual([s["id"] for s in j["sections"]], ["chorus_v"])
        self.assertEqual(j["sections"][0]["result"], "pass", r.stdout)

    def test_unknown_canvas_tag_exits_2(self):
        p = self.project("export const TIMELINE = [{ id: 'a', start: 0, end: 9, canvas: 'tall' }];\n")
        r, _ = p.gate(self.five)
        self.assertEqual(r.returncode, 2)
        self.assertIn("must be landscape, portrait or square", r.stderr)


if __name__ == "__main__":
    unittest.main()
