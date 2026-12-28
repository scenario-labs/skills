"""dynamism_check.py: the motion, still share and hold lengths it measures. dynamism_fixtures.py encodes with ffmpeg."""

import json
import unittest

import numpy as np

import dynamism_fixtures as fx
from dynamism_project import MeasureCase, Project, dc


class MotionTest(MeasureCase):
    """The measurement on clips with known content."""

    def test_footage_at_24fps_in_60fps_is_live(self):
        r, j = Project(self).measure(self.five, "--span", "f=0:3")
        self.assertEqual(r.returncode, 0, r.stderr)
        f = j["spans"][0]
        self.assertLess(f["still_share"], 0.05)  # frame to frame, every repeated frame would read still
        self.assertEqual(f["holds"], [])
        self.assertAlmostEqual(f["median_motion"], 9.6, delta=1.5)  # 4 px per 1/24 s at 320 wide

    def test_motion_is_monotonic_in_speed(self):
        for source_fps in (60, 24):
            read = []
            for speed in (3, 6, 12, 24, 48, 96):
                clip = self.dir / f"pan{speed}_{source_fps}.mp4"
                fx.encode(clip, fx.pan(self.view, speed, 1.0, source_fps))
                m = dc.measure(str(clip))
                s = dc.summarize(m, 0, m["n"], 0, None)
                read.append(s["median_motion"])
                self.assertLess(s["still_share"], 0.05, f"{speed} px per frame at {source_fps} fps")
                if source_fps == 60:
                    self.assertAlmostEqual(read[-1], speed, delta=0.2 * speed)
            self.assertEqual(read, sorted(read), f"{source_fps} fps: {read}")
            self.assertEqual(len(set(read)), len(read), f"{source_fps} fps: {read}")

    def test_low_contrast_pan_is_not_still(self):
        import cv2

        faint = fx.viewer(cv2.normalize(fx.texture(4), None, 112, 128, cv2.NORM_MINMAX))
        clip = self.dir / "faint.mp4"
        fx.encode(clip, fx.pan(faint, 12, 1.0, 24))
        m = dc.measure(str(clip))
        s = dc.summarize(m, 0, m["n"], 0, None)
        self.assertLess(s["still_share"], 0.05)  # under the gray threshold everywhere: the flow sees it move
        self.assertAlmostEqual(s["median_motion"], 12, delta=3)

    def test_slow_moves_at_each_motion_floor_are_not_still(self):
        tex = fx.texture(3, 2 * fx.W + 800, 2 * fx.H)
        for energy, tg in dc.DEFAULT_TARGETS.items():  # per-pair flow alone read the calm and mid floors 100% still
            _, s = self.summary(f"drift_{energy}", fx.drift(tex, tg["motion_min"]))
            self.assertLess(s["still_share"], 0.05, energy)
            self.assertAlmostEqual(s["median_motion"], tg["motion_min"], delta=0.25 * tg["motion_min"], msg=energy)
        push = fx.push_in(fx.texture(3, 2 * fx.W, 2 * fx.H), 0.1)
        _, s = self.summary("push_in", push)
        self.assertLess(s["still_share"], 0.05)  # a 10% push-in over 2 s: the mean flow vector stays near zero
        self.assertGreaterEqual(s["median_motion"], dc.DEFAULT_TARGETS["calm"]["motion_min"])
        calm = fx.drift(tex, dc.DEFAULT_TARGETS["calm"]["motion_min"])
        for source_fps in (24, 25):  # a still run spans 2 new pictures: a 0.4 px limit read these 12-93% still
            for name, frames in (("drift", calm), ("push_in", push)):
                with self.subTest(name, source_fps=source_fps):
                    _, s = self.summary(f"{name}_{source_fps}", fx.held(frames, source_fps))
                    self.assertLess(s["still_share"], 0.05)

    def test_grain_on_a_hold_is_still(self):
        for sigma in (1, 3):  # the drift from the run's first frame stays near 0.15 px at sigma 3
            _, s = self.summary(f"grain{sigma}", fx.grain(self.view(700).astype(np.float32), sigma))
            self.assertGreater(s["still_share"], 0.95, sigma)

    def test_toggle_and_jitter_are_not_still(self):
        for name, frames in (("toggle", [self.view(0 if i % 2 else 20) for i in range(90)]),
                             ("jitter", [self.view([0, 8, 16][i % 3]) for i in range(90)])):
            clip = self.dir / f"{name}.mp4"
            fx.encode(clip, frames)
            m = dc.measure(str(clip))
            s = dc.summarize(m, 0, m["n"], 0, None)
            self.assertLess(s["still_share"], 0.05, name)
            self.assertEqual(s["holds"], [], name)
            self.assertGreater(s["median_motion"], 10, name)

    def test_hold_length_is_frame_exact(self):
        p = Project(self)
        loose = p.write("loose.json", json.dumps({"high": {"still_max": 1.0, "motion_min": 0}}))
        for frames, verdict in ((36, 1), (27, 0)):
            clip = self.dir / f"hold{frames}.mp4"
            fx.encode(clip, [self.view(2 * i) for i in range(60)] + [self.view(700)] * frames
                      + [self.view(1200 + 2 * i) for i in range(60)])
            r, j = p.gate(clip, "--span", f"h=0:{(120 + frames) / 60}:high", "--targets", str(loose))
            self.assertEqual(r.returncode, verdict, r.stdout + r.stderr)
            self.assertAlmostEqual(j["sections"][0]["longest_hold_s"], frames / 60, delta=0.03)
            if verdict:
                self.assertIn("hold", j["sections"][0]["failures"][0])


if __name__ == "__main__":
    unittest.main()
