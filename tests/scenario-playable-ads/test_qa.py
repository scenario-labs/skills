"""The full QA run on the template's placeholder game, built for every network.

It needs Playwright for Python and a Chromium build it can launch, which the CI environment does not
install, so it skips there. Locally: python3 -m pip install playwright && python3 -m playwright install
chromium, then run this suite. A full run takes two to three minutes.
"""

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402


def chromium_available():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False
    try:
        with sync_playwright() as pw:
            pw.chromium.launch().close()
        return True
    except Exception:
        return False


class TouchPage:
    """A built playable driven by real touches. State is read over CDP: page.evaluate would itself grant activation."""

    def __init__(self, test, page):
        self.test, self.page = test, page
        self.cdp = page.context.new_cdp_session(page)

    def js(self, expression):
        out = self.cdp.send("Runtime.evaluate", {"expression": expression, "returnByValue": True})
        return out["result"].get("value")

    def wait(self, expression):
        for _ in range(200):
            if self.js(expression):
                return
            self.page.wait_for_timeout(50)
        self.test.fail(f"never true: {expression}")

    def _touch(self, kind, *points):
        self.cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": list(points)})
        self.page.wait_for_timeout(100)

    def press(self, point):
        self._touch("touchStart", point)

    def move(self, point):
        self._touch("touchMove", point)

    def release(self):
        self._touch("touchEnd")

    def store_button(self, center):
        """How the store button at `center` looks, and what assistive technology is told about it.

        Its white label is pure white only when nothing dims it.
        """
        from PIL import Image

        self.page.wait_for_timeout(200)
        p = self.js(center)
        shot = self.page.screenshot(clip={"x": p["x"] - 25, "y": p["y"] - 8, "width": 50, "height": 16})
        red = Image.open(io.BytesIO(shot)).convert("RGB").getextrema()[0][1]
        nodes = self.cdp.send("Accessibility.getFullAXTree")["nodes"]
        buttons = [n for n in nodes if n.get("role", {}).get("value") == "button"]
        label = self.js("PA.ctaLabel()")
        said = [any(q["name"] == "disabled" and q["value"].get("value") for q in n["properties"])
                for n in buttons if n["name"]["value"] == label]
        return "live" if red >= 250 else "dimmed", ["disabled" if off else "enabled" for off in said]


@contextlib.contextmanager
def touch_page(test, network, init=""):
    """Opens one built network file on a touch phone with the popup blocker on.

    The headless shell never blocks a popup, so this needs the full Chromium build, without the flag Playwright
    adds to turn the blocker off.
    """
    from playwright.sync_api import Error, sync_playwright

    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel="chromium", ignore_default_args=["--disable-popup-blocking"])
        except Error:
            test.skipTest("needs ffmpeg, Playwright and a full Chromium build")
        try:
            ctx = browser.new_context(**pw.devices["Pixel 7"])
            ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.fulfill(body=""))
            if init:
                ctx.add_init_script(init)
            page = ctx.new_page()
            page.goto((test.project / "dist" / network / "index.html").as_uri())
            yield TouchPage(test, page)
        finally:
            browser.close()


@unittest.skipUnless(playable.HAS_FFMPEG and chromium_available(), "needs ffmpeg, Playwright and a Chromium build")
class FullQaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.project = playable.new_project(cls.tmp)
        playable.build(cls.project, "--networks", "all")
        cls.out = playable.run(playable.SCRIPTS / "qa.py", cls.project, "--speed", "2", check=False)
        cls.report = json.loads((cls.project / "qa" / "report.json").read_text())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_every_check_passes(self):
        failed = [k for k, v in self.report["checks"].items() if not v]
        self.assertEqual(failed, [], self.out.stdout)
        self.assertEqual(self.out.returncode, 0)

    def test_every_network_is_checked(self):
        checks = self.report["checks"]
        for net in playable.NETWORKS[:-1]:
            self.assertTrue(any(k.startswith(f"cta_{net}_") for k in checks), net)
            self.assertIn(f"{net}_size_ok", checks)
        for net in ("applovin", "unity", "mraid", "mintegral", "ironsource", "chartboost"):
            self.assertIn(f"gate_{net}_nothing_runs_before_viewable", checks)
        for net in ("applovin", "unity", "mraid", "ironsource", "chartboost"):
            self.assertIn(f"cta_{net}_first_tap_never_opens_store", checks)
            self.assertIn(f"cta_{net}_pill_waits_for_first_move", checks)

    def test_the_funnel_languages_and_layout_are_checked(self):
        checks = self.report["checks"]
        for name in ("analytics_funnel_active", "build_stamp_names_network", "no_text_overlap_in_play",
                     "endcard_text_inside_view", "tall_screen_no_seam"):
            self.assertIn(name, checks)
        self.assertTrue(any(k.startswith("lang_") and k.endswith("_picked") for k in checks))

    def test_the_untouched_viewer_reaches_the_end_card_without_play(self):
        idle = self.report["runs"]["idle"]
        self.assertEqual(idle["max_progress"], 0)
        self.assertLessEqual(idle["endcard_at"], 15)

    def test_storyboard_frames_are_written(self):
        qa = self.project / "qa"
        for name in ("hook_0.0s.png", "hook_1.5s.png", "view_portrait.png", "view_tall.png", "view_tablet.png", "view_landscape.png"):
            self.assertTrue((qa / name).is_file(), name)
        self.assertTrue(list(qa.glob("story_*.png")))

    def test_the_first_touch_opens_the_store_past_the_popup_blocker(self):
        """A touch grants activation on release, so a store opened on press is refused."""
        with touch_page(self, "web") as t:
            t.wait("!!(window.PA && PA.pillRect)")
            t.press(t.js("PA.pillRect"))
            on_press = t.js("PA.events.filter(e => e.name === 'cta').length")
            t.release()
            t.wait("PA.events.some(e => e.name === 'cta')")
            t.page.wait_for_timeout(500)
            tabs = len(t.page.context.pages)
        self.assertEqual(on_press, 0)
        self.assertEqual(tabs, 2, "the store tab did not open")

    def test_the_store_button_looks_live_exactly_when_a_tap_opens_the_store(self):
        """On a strict network with a cap of one: held, then live after the first drag, then capped on the end card."""
        init = """window.opens = 0; window.__QA = {speed: 1};
            window.PA_VARIANT = {cfg: {ctaPolicy: {storeOpenCap: 1}}};
            window.mraid = {getState: () => 'default', isViewable: () => true, addEventListener() {},
                            open() { window.opens++; }};"""
        with touch_page(self, "applovin", init) as t:
            t.wait("!!(window.PA && PA.pillRect)")
            seen = [t.store_button("PA.pillRect")]
            t.press({"x": 200, "y": 500})
            t.move({"x": 240, "y": 540})
            t.release()
            seen.append(t.store_button("PA.pillRect"))
            t.js("window.__QA.speed = 6")
            t.wait("PA.events.some(e => e.name === 'endcard')")
            seen.append(t.store_button("__qa().cta"))
            opens = []
            for _ in range(2):  # the second tap is over the cap
                t.press(t.js("__qa().cta"))
                t.release()
                seen.append(t.store_button("__qa().cta"))
                opens.append(t.js("window.opens"))
            capped = t.js("PA.events.filter(e => e.name === 'ctaCapped').length")
        self.assertEqual((opens, capped), ([1, 1], 1))
        self.assertEqual([look for look, _ in seen], ["dimmed", "live", "live", "dimmed", "dimmed"])
        self.assertEqual([said for _, said in seen],
                         [["disabled"], ["enabled"], ["enabled"], ["disabled"], ["disabled"]])


@unittest.skipUnless(playable.HAS_FFMPEG and chromium_available(), "needs ffmpeg, Playwright and a Chromium build")
class StoreOpenCapQaTests(unittest.TestCase):
    """The template with one store open allowed: the CTA checks still see both buttons open the store."""

    def test_the_cta_checks_pass_with_a_cap_of_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = playable.new_project(tmp)
            (project / "variants.json").write_text(json.dumps({"variants": [
                {"name": "capped", "cfg": {"ctaPolicy": {"storeOpenCap": 1}}}]}), encoding="utf-8")
            # one target of each kind; FullQaTests covers all eleven uncapped
            playable.build(project, "--networks", "meta,unity,mintegral,liftoff", "--variant", "capped")
            out = playable.run(playable.SCRIPTS / "qa.py", project, "--only", "cta", check=False)
            report = json.loads((project / "qa" / "report_cta.json").read_text())
        self.assertEqual([k for k, v in report["checks"].items() if not v], [], out.stdout)
        self.assertEqual(out.returncode, 0)
        for net, call in (("meta", "FbPlayableAd.onCTAClick"), ("unity", "mraid.open"), ("mintegral", "install"),
                          ("liftoff", "postMessage:download")):
            run = report["runs"][f"cta_{net}"]
            self.assertEqual(run["store_open_cap"], 1)
            self.assertEqual((run["pill_calls"].count(call), run["calls"].count(call)), (1, 1), net)
            self.assertNotIn(call, run["capped_calls"], net)


@unittest.skipUnless(playable.HAS_FFMPEG and chromium_available(), "needs ffmpeg, Playwright and a Chromium build")
class PresetTuneAndQaTests(unittest.TestCase):
    """The sort preset from placeholders: tune.py sets its difficulty, then the full QA passes."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.project = playable.new_preset_project(cls.tmp, "sort")
        cls.config = cls.project / "config.json"
        cfg = json.loads(cls.config.read_text())
        cfg["difficulty"]["spare"] = 3  # too few spare moves: the good bot wins with too little left
        cls.config.write_text(json.dumps(cfg))
        cls.dry = playable.run(playable.SCRIPTS / "tune.py", cls.project, "--dry", check=False)
        cls.after_dry = json.loads(cls.config.read_text())["difficulty"]["spare"]
        # read now: the run below writes tune.json too, so a dry run that failed would otherwise pass
        cls.dry_report = (cls.project / "qa" / "tune.json").is_file()
        cls.tuned = playable.run(playable.SCRIPTS / "tune.py", cls.project, check=False)
        # one target of each kind (a ZIP, a strict MRAID container, the preview): the template run above
        # covers every network, and this one keeps the browser job short
        playable.build(cls.project, "--networks", "web,meta,unity")
        cls.out = playable.run(playable.SCRIPTS / "qa.py", cls.project, "--speed", "2", check=False)
        cls.report = json.loads((cls.project / "qa" / "report.json").read_text())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_a_dry_run_reports_and_leaves_the_config_alone(self):
        self.assertEqual(self.dry.returncode, 0, self.dry.stdout + self.dry.stderr)
        self.assertEqual(self.after_dry, 3)
        self.assertTrue(self.dry_report)

    def test_tuning_converges_and_writes_the_knob(self):
        self.assertEqual(self.tuned.returncode, 0, self.tuned.stdout + self.tuned.stderr)
        self.assertIn("CONVERGED", self.tuned.stdout)
        spare = json.loads(self.config.read_text())["difficulty"]["spare"]
        self.assertGreater(spare, 3)
        self.assertIn(f"wrote difficulty.spare = {spare} into config.json", self.tuned.stdout)

    def test_the_tuned_preset_passes_every_check(self):
        failed = [k for k, v in self.report["checks"].items() if not v]
        self.assertEqual(failed, [], self.out.stdout)
        self.assertEqual(self.report["runs"]["active"]["result"], "win")
        self.assertEqual(self.report["runs"]["fail"]["result"], "close")

    def test_the_fail_run_ends_close_to_the_goal(self):
        # the result event carries score and goal, so qa.py can prove "one step short", not a wipeout
        self.assertIs(self.report["checks"].get("fail_path_ends_close"), True)
        res = next(e["data"] for e in self.report["runs"]["fail"]["events"] if e["name"] == "result")
        # goal is the ending level's optimum (LEVEL 24: 11 moves), not a count of containers, so a
        # small board one move short still reads as close
        self.assertEqual((res["score"], res["goal"]), (10, 11))


@unittest.skipUnless(playable.HAS_FFMPEG and chromium_available(), "needs ffmpeg, Playwright and a Chromium build")
class PresetVariantQaTests(unittest.TestCase):
    """The nuts-and-bolts variant: its long intro and callouts must fit the view, and every check passes."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.project = playable.new_preset_project(cls.tmp, "sort", config="variants/nuts-bolts-hidden-moves.json")
        playable.build(cls.project, "--networks", "web")
        cls.out = playable.run(playable.SCRIPTS / "qa.py", cls.project, "--speed", "2", check=False)
        cls.report = json.loads((cls.project / "qa" / "report.json").read_text())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_no_text_leaves_the_view(self):
        self.assertEqual(self.report.get("texts_cut_off_in_play"), [], self.out.stdout)

    def test_the_variant_passes_every_check(self):
        failed = [k for k, v in self.report["checks"].items() if not v]
        self.assertEqual(failed, [], self.out.stdout)

    def test_a_timed_out_round_holds_its_line_at_most_1_5s(self):
        self.assertIs(self.report["checks"].get("touch_idle_line_at_most_1_5s"), True)


if __name__ == "__main__":
    unittest.main()
