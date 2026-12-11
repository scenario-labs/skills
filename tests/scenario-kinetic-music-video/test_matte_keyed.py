"""matte_keyed.py: a subject keyed on a solid color becomes a white-on-black matte on the clip's frame grid."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills" / "scenario-kinetic-music-video" / "scripts" / "matte_keyed.py"


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class MatteKeyedTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name)
        clip = self.cwd / "assets" / "video" / "c"
        clip.mkdir(parents=True)
        (clip / "meta.json").write_text(json.dumps({"fps": 24, "n": 6, "w": 64, "h": 36}))
        # A white subject (the hard case: white on white sets) on the magenta key, 6 frames at 24 fps.
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=magenta:s=64x36:r=24:d=0.25",
             "-vf", "drawbox=x=20:y=8:w=24:h=20:color=white:t=fill", "-c:v", "libx264", "-pix_fmt", "yuv420p",
             str(self.cwd / "keyed.mp4")],
            check=True,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.cwd, capture_output=True, text=True)

    def test_usage_without_arguments(self):
        r = self.run_script()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("usage", r.stderr)

    def test_white_subject_on_magenta_becomes_matte(self):
        import cv2

        r = self.run_script("c", "keyed.mp4")
        self.assertEqual(r.returncode, 0, r.stderr)
        clip = self.cwd / "assets" / "video" / "c"
        mattes = sorted(clip.glob("m_*.png"))
        self.assertEqual(len(mattes), 6)
        m = cv2.imread(str(mattes[2]), cv2.IMREAD_GRAYSCALE)
        self.assertEqual(m.shape, (36, 64))
        self.assertGreater(m[18, 32], 230)  # subject
        self.assertLess(m[2, 2], 25)  # key color
        self.assertTrue(json.loads((clip / "meta.json").read_text())["mask"])
        again = self.run_script("c", "keyed.mp4")
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("--force", again.stderr)

    def test_force_replaces_mattes_and_drops_the_stale_fixmatte_backup(self):
        import cv2
        import numpy as np

        clip = self.cwd / "assets" / "video" / "c"
        for i in range(1, 7):
            cv2.imwrite(str(clip / f"m_{i:05d}.png"), np.zeros((36, 64), np.uint8))
        (clip / "m_vision").mkdir()
        cv2.imwrite(str(clip / "m_vision" / "m_00001.png"), np.zeros((36, 64), np.uint8))
        r = self.run_script("c", "keyed.mp4", "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreater(cv2.imread(str(clip / "m_00003.png"), cv2.IMREAD_GRAYSCALE)[18, 32], 230)
        # fixmatte.py would rebuild the replaced matte from this backup.
        self.assertFalse((clip / "m_vision").exists())

    def test_green_key_reads_a_green_render(self):
        import cv2

        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=0x00FF00:s=64x36:r=24:d=0.25",
             "-vf", "drawbox=x=20:y=8:w=24:h=20:color=white:t=fill", "-c:v", "libx264", "-pix_fmt", "yuv420p",
             str(self.cwd / "green.mp4")],
            check=True,
        )
        r = self.run_script("c", "green.mp4", "--key", "green")
        self.assertEqual(r.returncode, 0, r.stderr)
        m = cv2.imread(str(self.cwd / "assets" / "video" / "c" / "m_00003.png"), cv2.IMREAD_GRAYSCALE)
        self.assertGreater(m[18, 32], 230)
        self.assertLess(m[2, 2], 25)

    def test_wrong_key_stops_before_writing_a_full_frame_matte(self):
        clip = self.cwd / "assets" / "video" / "c"
        r = self.run_script("c", "keyed.mp4", "--key", "green")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("shows no green background", r.stderr)
        self.assertEqual(list(clip.glob("m_*.png")), [])
        self.assertNotIn("mask", json.loads((clip / "meta.json").read_text()))

    def test_subject_filling_the_frame_still_keys_a_small_background(self):
        import cv2

        # 24 of 2304 pixels are key color: the subject covers 99% of every frame.
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=0x00FF00:s=64x36:r=24:d=0.25",
             "-vf", "drawbox=x=0:y=0:w=64:h=30:color=white:t=fill,drawbox=x=4:y=30:w=60:h=6:color=white:t=fill",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(self.cwd / "tight.mp4")],
            check=True,
        )
        r = self.run_script("c", "tight.mp4", "--key", "green")
        self.assertEqual(r.returncode, 0, r.stderr)
        m = cv2.imread(str(self.cwd / "assets" / "video" / "c" / "m_00003.png"), cv2.IMREAD_GRAYSCALE)
        self.assertGreater(m[18, 32], 230)
        self.assertLess(m[34, 1], 60)

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "needs POSIX permissions")
    def test_backup_that_cannot_be_removed_stops_before_writing(self):
        import cv2
        import numpy as np

        clip = self.cwd / "assets" / "video" / "c"
        for i in range(1, 7):
            cv2.imwrite(str(clip / f"m_{i:05d}.png"), np.zeros((36, 64), np.uint8))
        backup = clip / "m_vision"
        backup.mkdir()
        cv2.imwrite(str(backup / "m_00001.png"), np.zeros((36, 64), np.uint8))
        backup.chmod(0o500)
        try:
            r = self.run_script("c", "keyed.mp4", "--force")
        finally:
            backup.chmod(0o700)
        self.assertNotEqual(r.returncode, 0)
        # The old mattes stay: fixmatte.py would otherwise rebuild them over the new ones from the backup.
        self.assertEqual(int(cv2.imread(str(clip / "m_00003.png"), cv2.IMREAD_GRAYSCALE).max()), 0)
        self.assertTrue((backup / "m_00001.png").exists())

    def test_key_without_a_value_prints_usage(self):
        r = self.run_script("c", "keyed.mp4", "--key")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("usage", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
