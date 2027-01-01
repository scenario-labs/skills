"""qa.py's own logic, run in-process against fake_playwright's simulated playable instead of Chromium.

The browser is the only thing faked: bot actions, storyboard triggers, the check verdicts, size and
package limits, report naming and the exit code all run as shipped. test_qa.py covers the real
browser run where Playwright is installed.
"""

import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path
import unittest.mock as mock

from PIL import Image

importlib.import_module("numpy")  # qa.py imports it; loaded here once, since patch.dict would unload and reload it

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fake_playwright  # noqa: E402
import playable  # noqa: E402

QA = playable.SCRIPTS / "qa.py"
MB = 1024 * 1024
API = {"meta": "FbPlayableAd.onCTAClick", "google": "ExitApi.exit", "moloco": "FbPlayableAd.onCTAClick",
       "applovin": "mraid.open", "unity": "mraid.open", "mraid": "mraid.open", "mintegral": "install",
       "liftoff": "postMessage:download", "pangle": "openAppStore",
       "ironsource": "dapi.openStoreUrl", "chartboost": "mraid.open"}
STRICT = ("applovin", "unity", "mraid", "ironsource", "chartboost")  # the first tap and the pill wait for play
GATED = ("applovin", "unity", "mraid", "mintegral", "ironsource", "chartboost")
ZIPPED = ("meta", "google", "liftoff", "pangle")

# One action per tick from 0.4 s: every action kind, each right after a joystick press so qa.py must
# lift the finger first, and one idle tick while pressed. Seven taps land, which wins the fake game.
BOT = '''
_script = [{"move": (1, 0)}, None, {"move": (0, -1)}, {"click": (100, 200)}, {"move": (1, 0)},
           {"drag": ((100, 300), (200, 300))}, {"move": (0, 1)}, {"tap_rel": (0.5, 0.5)}]
_state = {"i": 0}


def active(snap, t):
    if t < 0.4 or snap["phase"] != "play" or _state["i"] >= len(_script):
        return None
    _state["i"] += 1
    return _script[_state["i"] - 1]
'''
FAIL = '''

_fails = {"n": 0}


def fail(snap, t):  # six of the seven taps: loses one step short of the goal
    if t < 0.4 or _fails["n"] >= 6:
        return None
    _fails["n"] += 1
    return {"click": (100, 200)}
'''
FAR_FAIL = '''

def fail(snap, t):  # one tap, then nothing: loses far from the goal
    return {"click": (100, 200)} if 0.4 <= t < 0.5 else None
'''
HOLD = '''

def hold(snap, t):  # presses once at the starting position and holds it without moving again
    return {"move": (0, 0)} if t >= 0.4 and snap["phase"] == "play" else None
'''
HOLD_NONE = '''

def hold(snap, t):  # never touches: ends without a win result
    return None
'''
STORY = '''

STORYBOARD = [
    ("a-start", {"time": 0.2}),
    ("b-third-pop", {"event": "pop", "nth": 2, "delay": 0.1}),
    ("c-score-five", {"event": "pop", "data": {"score": {">=": 5}}}),
    ("d-end", {"snap": lambda s: s["phase"] == "end"}),
    ("e-never", {"event": "bonus"}),
]
STORYBOARD_IDLE = [("f-idle", {"time": 1.0}), ("g-idle-end", {"event": "endcard", "delay": 0.5})]
COMPARE = {"a-start": "frames/real.png"}
CTA_WAIT = "endcard"
ACTIVE_LENGTH = (1, 4)
'''


def write_zip(path, files):
    with zipfile.ZipFile(path, "w") as z:
        for name, data in files.items():
            z.writestr(name, data)


def new_project(parent, bot=BOT + FAIL + STORY, nets=tuple(API) + ("web",)):
    """A project as build.py leaves it: dist/<net>/index.html, the zipped networks' packages, a qa_bot.py."""
    project = Path(parent) / "demo"
    project.mkdir()
    (project / "qa_bot.py").write_text(bot, encoding="utf-8")
    for net in nets:
        (project / "dist" / net).mkdir(parents=True)
        (project / "dist" / net / "index.html").write_text("<!doctype html><title>demo</title>", encoding="utf-8")
        if net in ZIPPED:
            files = {"index.html": "<!doctype html>"}
            if net == "pangle":
                files["config.json"] = json.dumps({"playable_orientation": 1})
            write_zip(project / "dist" / net / f"demo-{net}.zip", files)
    (project / "frames").mkdir()
    Image.new("RGB", (300, 600), (200, 40, 40)).save(project / "frames" / "real.png")
    return project


def run_qa(project, *args, faults=()):
    """Execute qa.py as `python3 qa.py <project> <args>` would, with the fake browser; returns (module, exit code, stdout)."""
    fake_playwright.reset(*faults)
    pkg = types.ModuleType("playwright")
    pkg.sync_api = fake_playwright
    spec = importlib.util.spec_from_file_location("playable_ads_qa", QA)
    mod = importlib.util.module_from_spec(spec)
    out = io.StringIO()
    code = None
    with (mock.patch.dict(sys.modules, {"playwright": pkg, "playwright.sync_api": fake_playwright}),
          mock.patch.object(sys, "argv", ["qa.py", str(project), *args]), contextlib.redirect_stdout(out)):
        try:
            spec.loader.exec_module(mod)
        except SystemExit as e:
            code = e.code
    return mod, code, out.getvalue()


def expected_checks():
    names = {"hook_moves_without_input", "audio_off_before_first_touch", "mute_button_toggles_without_starting",
             "idle_reaches_endcard", "idle_never_autoplays", "idle_timeout_endcard_by_15s",
             "touch_once_then_idle_reaches_endcard", "touch_idle_line_at_most_1_5s", "replay_restarts_game", "active_wins", "active_length_1_4s",
             "fail_path_loses", "fail_path_ends_close", "cta_mintegral_load_calls_gameReady", "cta_mintegral_endcard_signals_gameEnd",
             "cta_mintegral_replay_signals_gameRetry", "cta_liftoff_endcard_posts_complete",
             "zero_network_requests", "no_console_errors"}
    for net, api in API.items():
        names |= {f"cta_{net}_endcard_calls_{api}", f"cta_{net}_pill_calls_{api}", f"{net}_size_ok"}
    for net in STRICT:
        names |= {f"cta_{net}_first_tap_never_opens_store", f"cta_{net}_pill_waits_for_first_move"}
    for net in GATED:
        names |= {f"gate_{net}_{k}" for k in ("nothing_runs_before_viewable", "runs_after_viewable",
                                              "pauses_when_hidden", "resumes")}
    names |= {f"package_ok_{net}" for net in ZIPPED}
    names |= {"analytics_funnel_active", "analytics_near_fail_tracked", "analytics_idle_timeout_tracked",
              "analytics_cta_sources_tracked", "analytics_meta_logs_game_load", "analytics_moloco_logs_game_load",
              "build_stamp_names_network", "no_missing_strings"}
    names |= {"no_text_overlap_in_play", "endcard_no_text_overlap", "endcard_hero_clear_of_stats_and_button",
              "labels_not_buried_under_sprites", "hud_numbers_move_in_play", "text_inside_view_in_play",
              "endcard_text_inside_view", "tall_screen_no_seam"}
    for lang in fake_playwright.LANGS:
        names |= {f"lang_{lang}_picked", f"lang_{lang}_no_default_language_text", f"lang_{lang}_text_inside_view"}
    return names


class FullQaRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.project = new_project(cls.tmp)
        cls.mod, cls.code, cls.out = run_qa(cls.project)
        cls.pages = list(fake_playwright.PAGES)
        cls.qa = cls.project / "qa"
        cls.report = json.loads((cls.qa / "report.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def shot(self, name):
        return next(s for p in self.pages for s in p.screenshots if s["name"] == name)

    def test_a_healthy_playable_passes_every_check_and_exits_zero(self):
        failed = [k for k, v in self.report["checks"].items() if not v]
        self.assertEqual(failed, [], self.out)
        self.assertEqual(self.code, 0)
        self.assertIn("PASS zero_network_requests", self.out)

    def test_every_built_network_gets_its_checks(self):
        self.assertEqual(set(self.report["checks"]), expected_checks())

    def test_the_report_records_each_run(self):
        runs = self.report["runs"]
        self.assertEqual(runs["idle"]["max_progress"], 0)
        self.assertFalse(runs["idle"]["progress_missing"])
        self.assertAlmostEqual(runs["idle"]["endcard_at"], fake_playwright.IDLE, delta=0.1)
        self.assertIsNone(runs["idle"]["result"])
        self.assertEqual(runs["active"]["result"], "win")
        self.assertEqual(runs["fail"]["result"], "lose")
        self.assertEqual(self.report["sizes"]["meta"], len("<!doctype html><title>demo</title>"))
        self.assertEqual(self.report["speed"], 2)
        self.assertEqual(self.report["project"], "demo")

    def test_first_party_and_allowed_external_requests_do_not_count(self):
        # every page requested its own file: and data: URLs, google and pangle their one allowed file
        self.assertTrue(all(r.get("requests", []) == [] for r in self.report["runs"].values()))

    def test_the_mraid_first_tap_starts_the_game_without_opening_the_store(self):
        for net in ("applovin", "unity", "mraid"):
            cta = self.report["runs"][f"cta_{net}"]
            self.assertEqual(cta["first_calls"], [])
            self.assertEqual(cta["pill_calls"], ["mraid.open"])
        self.assertIsNone(self.report["runs"]["cta_meta"]["first_calls"])

    def test_bot_actions_become_mouse_input(self):
        page = next(p for p in self.pages if ("down", 202.5, 561.6) in p.mouse_log)
        log = page.mouse_log
        # the joystick drags from (0.5, 0.78) of the viewport by 70 px times the snapshot's scale
        self.assertIn(("move", 237.5, 561.6), log)
        self.assertIn(("move", 202.5, 526.6), log)
        i = log.index(("move", 100, 300))
        self.assertEqual(log[i + 1:i + 4], [("down", 100, 300), ("move", 200, 300), ("up",)])
        self.assertIn(("click", 202.5, 360.0), log)
        # a click, drag or relative tap lifts a held joystick first, and an idle tick lifts it too
        for action in (("click", 100, 200), ("move", 100, 300), ("click", 202.5, 360.0)):
            self.assertEqual(log[log.index(action) - 1], ("up",), action)
        self.assertEqual(log[log.index(("move", 237.5, 561.6)) + 1], ("up",))

    def test_storyboard_frames_fire_on_their_triggers_while_paused(self):
        pops = [e for e in self.report["runs"]["active"]["events"] if e["name"] == "pop"]
        third = self.shot("story_b-third-pop.png")
        self.assertGreaterEqual(third["t"], pops[2]["t"] + 0.1)
        self.assertLess(third["t"], pops[2]["t"] + 0.3)
        five = self.shot("story_c-score-five.png")
        self.assertGreaterEqual(five["t"], next(e["t"] for e in pops if e["data"]["score"] == 5))
        self.assertLessEqual(five["t"], pops[5]["t"])  # the next tick, before the sixth tap lands
        self.assertGreaterEqual(self.shot("story_a-start.png")["t"], 0.2)
        idle_end = self.shot("story_g-idle-end.png")
        self.assertGreaterEqual(idle_end["t"], self.report["runs"]["idle"]["endcard_at"] + 0.5)
        for name in ("a-start", "b-third-pop", "c-score-five", "d-end", "f-idle", "g-idle-end"):
            self.assertTrue(self.shot(f"story_{name}.png")["paused"], name)
        self.assertFalse((self.qa / "story_e-never.png").exists())

    def test_compare_sheet_pairs_a_real_frame_with_its_storyboard_frame(self):
        # six frames at 640 px high: 405 x 720 shots become 360 wide, the 300 x 600 real frame 320,
        # its tile adds a 12 px gap, and 16 px margins surround seven gaps
        self.assertEqual(playable.image_size(self.qa / "storyboard_vs_real.jpg"), (2604, 716))

    def test_hook_and_orientation_frames_are_written(self):
        for name, size in (("view_portrait.png", (405, 720)), ("view_landscape.png", (844, 390)),
                           ("view_tablet.png", (768, 1024)), ("hook_0.0s.png", (405, 720)),
                           ("replay_after.png", (405, 720))):
            self.assertEqual(playable.image_size(self.qa / name), size, name)
        self.assertGreaterEqual(self.report["runs"]["hook"]["changed_pixels"], 0.03)

    def test_each_run_network_and_viewport_gets_a_fresh_page(self):
        self.assertTrue(self.pages)
        # one language probe and three pages per language (idle, active, fail), then the four viewports
        self.assertEqual(len(self.pages), 4 + 2 + len(API) + len(GATED) + 1 + 3 * len(fake_playwright.LANGS) + 4)

    def test_language_endcard_shots_are_written(self):
        for lang in fake_playwright.LANGS:
            for suffix in ("end", "active_end", "fail_end"):
                self.assertTrue(self.shot(f"lang_{lang}_{suffix}.png")["paused"], f"{lang}_{suffix}")


class DataMatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.mod, _, _ = run_qa(new_project(cls.tmp, nets=()), "--only", "none")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_plain_values_match_by_equality(self):
        self.assertTrue(self.mod.data_match({"tier": 3, "x": 1}, {"tier": 3}))
        self.assertFalse(self.mod.data_match({"tier": 2}, {"tier": 3}))
        self.assertTrue(self.mod.data_match(None, {}))

    def test_comparisons(self):
        dm = self.mod.data_match
        for op, ref, hit, miss in ((">=", 3, 3, 2), (">", 3, 4, 3), ("<=", 3, 3, 4), ("<", 3, 2, 3),
                                   ("!=", 3, 2, 3), ("==", 3, 3, 2)):
            self.assertTrue(dm({"n": hit}, {"n": {op: ref}}), op)
            self.assertFalse(dm({"n": miss}, {"n": {op: ref}}), op)
        self.assertTrue(dm({"n": 5}, {"n": {">": 3, "<": 9}}))
        self.assertFalse(dm({"n": 10}, {"n": {">": 3, "<": 9}}))

    def test_a_changing_number_under_a_label_is_one_persistent_overlap(self):
        # the active run samples about once a second; the fake game ends too soon for three samples
        ovs = [{"a": "SCORE", "b": str(100 + i), "x": 100, "y": 40, "t": float(i)} for i in range(3)]
        self.assertEqual(self.mod._persistent(ovs), [{"texts": ["102", "SCORE"], "x": 96, "y": 48, "samples": 3}])
        self.assertEqual(self.mod._persistent(ovs[:2] + [dict(ovs[1])]), [])  # two sample times only

    def test_a_changing_number_under_a_sprite_is_one_buried_label(self):
        covs = [{"s": str(100 + i), "x": 200, "y": 40, "t": float(i)} for i in range(3)]
        self.assertEqual(self.mod._buried(covs), [{"label": "102", "x": 192, "y": 48, "samples": 3}])
        self.assertEqual(self.mod._buried(covs[:2]), [])

    def test_a_missing_field_never_matches_a_comparison(self):
        self.assertFalse(self.mod.data_match({}, {"n": {">=": 0}}))
        self.assertFalse(self.mod.data_match(None, {"n": {">=": 0}}))


class PartialRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def report(self, project, only):
        return json.loads((project / "qa" / f"report_{only}.json").read_text(encoding="utf-8"))

    def test_a_partial_run_writes_its_own_report_and_leaves_the_full_one_alone(self):
        project = new_project(self.tmp)
        _, code, out = run_qa(project, "--only", "idle,hook")
        self.assertEqual(code, 0, out)
        self.assertFalse((project / "qa" / "report.json").exists())
        self.assertEqual(set(self.report(project, "hook+idle")["runs"]), {"hook", "idle"})

    def test_a_frozen_hook_and_a_leaking_page_fail_their_checks(self):
        project = new_project(self.tmp)
        _, code, out = run_qa(project, "--only", "hook", faults=("frozen_hook", "leak"))
        checks = self.report(project, "hook")["checks"]
        self.assertFalse(checks["hook_moves_without_input"])
        self.assertFalse(checks["zero_network_requests"])
        self.assertFalse(checks["no_console_errors"])
        self.assertTrue(checks["audio_off_before_first_touch"])
        self.assertTrue(checks["mute_button_toggles_without_starting"])
        hook = self.report(project, "hook")["runs"]["hook"]
        self.assertEqual(hook["requests"], ["https://tracker.invalid/pixel.gif"])
        self.assertEqual(hook["errors"], ["error: Uncaught ReferenceError: x is not defined", "pageerror: boom"])
        self.assertEqual(code, 1)
        self.assertIn("FAIL hook_moves_without_input", out)

    def test_an_autoplaying_idle_run_fails_the_never_autoplay_rule(self):
        project = new_project(self.tmp)
        _, code, _ = run_qa(project, "--only", "idle", faults=("autoplay",))
        checks = self.report(project, "idle")["checks"]
        self.assertFalse(checks["idle_never_autoplays"])
        self.assertTrue(checks["idle_reaches_endcard"])
        self.assertEqual(code, 1)

    def test_a_snapshot_without_progress_and_a_run_out_of_time_fail_the_idle_checks(self):
        project = new_project(self.tmp)
        _, code, _ = run_qa(project, "--only", "idle", "--timeout", "3", faults=("no_progress",))
        rep = self.report(project, "idle")
        self.assertTrue(rep["runs"]["idle"]["progress_missing"])
        self.assertIsNone(rep["runs"]["idle"]["endcard_at"])
        for k in ("idle_reaches_endcard", "idle_never_autoplays", "idle_timeout_endcard_by_15s"):
            self.assertFalse(rep["checks"][k], k)
        self.assertEqual(code, 1)

    def test_store_on_first_tap_and_a_missing_retry_fail_their_cta_checks(self):
        project = new_project(self.tmp)
        _, code, _ = run_qa(project, "--only", "cta", faults=("store_on_first_tap", "no_retry"))
        checks = self.report(project, "cta")["checks"]
        failed = {k for k, v in checks.items() if not v}
        self.assertEqual(failed, {f"cta_{net}_first_tap_never_opens_store" for net in STRICT}
                         | {"cta_mintegral_replay_signals_gameRetry"})
        self.assertEqual(code, 1)

    def test_a_store_cap_of_one_passes_and_tests_the_end_card_on_a_fresh_page(self):
        project = new_project(self.tmp)
        _, code, out = run_qa(project, "--only", "cta", faults=("store_cap_1",))
        report = self.report(project, "cta")
        self.assertEqual([k for k, v in report["checks"].items() if not v], [], out)
        self.assertEqual(code, 0)
        self.assertEqual([p.opens for p in fake_playwright.PAGES], [1, 1] * len(API))
        self.assertTrue(all(p.endcard or p.net == "mintegral" for p in fake_playwright.PAGES))  # Mintegral replays
        for net in API:
            self.assertEqual(report["runs"][f"cta_{net}"]["store_open_cap"], 1)
            self.assertIn(f"cta_{net}_store_cap_holds", report["checks"])

    def test_without_a_cap_of_one_both_buttons_open_the_store_on_the_same_page(self):
        project = new_project(self.tmp)
        _, code, out = run_qa(project, "--only", "cta")
        self.assertEqual(code, 0, out)
        self.assertFalse([k for k in self.report(project, "cta")["checks"] if k.endswith("_store_cap_holds")])
        self.assertEqual([p.opens for p in fake_playwright.PAGES], [2] * len(API))

    def test_a_store_cap_of_one_hides_no_defect(self):
        def dead(button):
            return {f"cta_{n}_{button}_calls_{a}" for n, a in API.items()} | {"analytics_cta_sources_tracked"}

        cases = {"dead_pill": dead("pill"), "dead_endcard_cta": dead("endcard"),
                 "leaky_cap": {f"cta_{n}_store_cap_holds" for n in API},
                 # signals sent after the pill opened the store: only the first page can miss them
                 "silent_after_store": {"cta_mintegral_endcard_signals_gameEnd", "cta_liftoff_endcard_posts_complete",
                                        "cta_mintegral_replay_signals_gameRetry"},
                 # only the fresh page reaches its end card with no store open
                 "endcard_leak": {"zero_network_requests", "no_console_errors"}}
        for fault, expected in cases.items():
            with self.subTest(fault), tempfile.TemporaryDirectory() as d:
                project = new_project(d)
                _, code, _ = run_qa(project, "--only", "cta", faults=("store_cap_1", fault))
                checks = self.report(project, "cta")["checks"]
                self.assertEqual({k for k, v in checks.items() if not v}, expected)
                self.assertEqual(code, 1)

    def test_an_ad_that_ignores_the_container_fails_the_gate(self):
        project = new_project(self.tmp)
        _, code, _ = run_qa(project, "--only", "gate", faults=("ignores_gate",))
        checks = self.report(project, "gate")["checks"]
        for net in GATED:
            self.assertFalse(checks[f"gate_{net}_nothing_runs_before_viewable"], net)
            self.assertTrue(checks[f"gate_{net}_pauses_when_hidden"], net)
            self.assertTrue(checks[f"gate_{net}_resumes"], net)
        self.assertEqual(code, 1)

    def test_sound_that_keeps_playing_while_hidden_fails_the_pause(self):
        project = new_project(self.tmp)
        _, code, _ = run_qa(project, "--only", "gate", faults=("loud_when_hidden",))
        rep = self.report(project, "gate")
        for net in GATED:
            self.assertEqual(rep["runs"][f"gate_{net}"]["t_hold_a"], rep["runs"][f"gate_{net}"]["t_hold_b"], net)
            self.assertFalse(rep["checks"][f"gate_{net}_pauses_when_hidden"], net)
            self.assertTrue(rep["checks"][f"gate_{net}_runs_after_viewable"], net)
        self.assertEqual(code, 1)

    def test_a_container_that_never_says_viewable_fails_runs_after_viewable(self):
        project = new_project(self.tmp)
        _, code, _ = run_qa(project, "--only", "gate", faults=("never_viewable",))
        checks = self.report(project, "gate")["checks"]
        for net in GATED:
            self.assertTrue(checks[f"gate_{net}_nothing_runs_before_viewable"], net)
            self.assertFalse(checks[f"gate_{net}_runs_after_viewable"], net)
        self.assertEqual(code, 1)

    def test_each_fault_fails_exactly_its_own_checks(self):
        cases = (
            ("audio_at_load", ("hook",), {"audio_off_before_first_touch"}),
            ("mute_starts_game", ("hook",), {"mute_button_toggles_without_starting"}),
            ("slow_idle", ("idle",), {"idle_timeout_endcard_by_15s"}),
            ("hangs_after_first_touch", ("touch_idle", "--timeout", "12"), {"touch_once_then_idle_reaches_endcard"}),
            ("long_idle_line", ("touch_idle",), {"touch_idle_line_at_most_1_5s"}),
            ("cant_win", ("active",), {"active_wins", "active_length_1_4s", "analytics_funnel_active"}),
            ("no_lose", ("fail",), {"fail_path_loses", "analytics_near_fail_tracked"}),
            ("frozen_replay", ("replay",), {"replay_restarts_game"}),
            ("replay_ends_at_once", ("replay",), {"replay_restarts_game"}),
            ("dead_pill", ("cta",), {f"cta_{n}_pill_calls_{a}" for n, a in API.items()}
             | {"analytics_cta_sources_tracked"}),
            ("dead_endcard_cta", ("cta",), {f"cta_{n}_endcard_calls_{a}" for n, a in API.items()}
             | {"analytics_cta_sources_tracked"}),
            ("pill_before_play", ("cta",), {f"cta_{n}_pill_waits_for_first_move" for n in STRICT}),
            ("unstamped", ("cta",), {"build_stamp_names_network"}),
            ("no_game_load_log", ("cta",), {"analytics_meta_logs_game_load", "analytics_moloco_logs_game_load"}),
            ("untracked", ("active",), {"analytics_funnel_active"}),
            ("untracked", ("idle",), {"analytics_idle_timeout_tracked"}),
            ("overlapping_text", ("active",), {"endcard_no_text_overlap"}),
            ("clipped_text", ("active",), {"text_inside_view_in_play", "endcard_text_inside_view"}),
            ("clipped_counter", ("active",), {"text_inside_view_in_play"}),
            ("hero_on_button", ("active",), {"endcard_hero_clear_of_stats_and_button"}),
            ("wrong_lang", ("lang",), {"lang_es_picked"}),
            ("leaked_default_text", ("lang",), {"lang_es_no_default_language_text"}),
            ("leaked_win_text", ("lang",), {"lang_es_no_default_language_text"}),
            ("leaked_fail_text", ("lang",), {"lang_es_no_default_language_text"}),
            ("clipped_win_text", ("lang",), {"lang_en_text_inside_view", "lang_es_text_inside_view"}),
            ("clipped_text", ("lang",), {"lang_en_text_inside_view", "lang_es_text_inside_view"}),
            ("lang_no_endcard", ("lang",), {f"lang_{lg}_{c}" for lg in fake_playwright.LANGS
                                            for c in ("no_default_language_text", "text_inside_view")}),
            ("no_game_ready", ("cta",), {"cta_mintegral_load_calls_gameReady"}),
            ("late_game_end", ("cta",), {"cta_mintegral_endcard_signals_gameEnd"}),
            ("no_complete", ("cta",), {"cta_liftoff_endcard_posts_complete"}),
            ("early_touch", ("gate",), {f"gate_{n}_nothing_runs_before_viewable" for n in GATED}),
            ("runs_while_hidden", ("gate",), {f"gate_{n}_pauses_when_hidden" for n in GATED}),
            ("silent_after_resume", ("gate",), {f"gate_{n}_resumes" for n in GATED}),
        )
        for fault, args, want in cases:
            with self.subTest(fault=fault, run=args[0]):
                parent = Path(self.tmp) / f"{fault}-{args[0]}"
                parent.mkdir()
                project = new_project(parent)
                _, code, out = run_qa(project, "--only", *args, faults=(fault,))
                checks = self.report(project, args[0])["checks"]
                self.assertEqual({k for k, v in checks.items() if not v}, want, out)
                self.assertGreater(len(checks), len(want))
                self.assertEqual(code, 1)

    def test_the_applovin_analytics_script_is_allowed_only_where_the_build_opted_in(self):
        project = new_project(self.tmp)
        # without --applovin-analytics the applovin file does not name the script: a request for it is stray
        _, code, out = run_qa(project, "--only", "cta,gate", faults=("applovin_analytics",))
        self.assertFalse(self.report(project, "cta+gate")["checks"]["zero_network_requests"], out)
        self.assertEqual(code, 1)
        page = project / "dist" / "applovin" / "index.html"
        page.write_text(page.read_text(encoding="utf-8") + f'<script src="{fake_playwright.AL_ANALYTICS}"></script>',
                        encoding="utf-8")
        _, code, out = run_qa(project, "--only", "cta,gate", faults=("applovin_analytics",))
        self.assertTrue(self.report(project, "cta+gate")["checks"]["zero_network_requests"], out)
        self.assertEqual(code, 0, out)

    def test_a_declared_best_beat_that_never_fires_fails(self):
        bot = BOT + FAIL + STORY + (
            'STORYBOARD.append(("h-best-never", {"event": "bonus", "best": lambda s: 1}))\n'
            'STORYBOARD.append(("j-payoff-never", {"event": "bonus", "payoff": "boss"}))\n')
        project = new_project(self.tmp, bot=bot)
        _, code, out = run_qa(project, "--only", "active,shots")
        checks = self.report(project, "active+shots")["checks"]
        self.assertIs(checks["story_h-best-never_payoff_on_screen"], False, out)
        self.assertIs(checks["story_j-payoff-never_payoff_on_screen"], False, out)  # scored on its payoff
        self.assertEqual(code, 1)
        # a run without storyboard shots plays no beat, so it judges none
        run_qa(project, "--only", "active")
        self.assertNotIn("story_h-best-never_payoff_on_screen", self.report(project, "active")["checks"])

    def test_an_end_card_reached_at_the_timeout_still_has_its_text_measured(self):
        project = new_project(self.tmp, bot=BOT)
        _, code, out = run_qa(project, "--only", "lang", "--timeout", "2", faults=("clipped_win_text",))
        checks = self.report(project, "lang")["checks"]
        for lang in fake_playwright.LANGS:
            self.assertIs(checks[f"lang_{lang}_text_inside_view"], False, out)
        self.assertEqual(code, 1)

    def test_lang_active_and_fail_runs_respect_speed_flag(self):
        project = new_project(self.tmp)
        _, code, out = run_qa(project, "--only", "lang", "--speed", "6")
        self.assertEqual(code, 0, out)
        # per language: idle stays at speed 2, active and fail inherit --speed (6)
        played = [p for p in fake_playwright.PAGES if p.lang and p.result in ("win", "lose")]
        self.assertEqual(len(played), 2 * len(fake_playwright.LANGS))
        self.assertTrue(all(p.speed == 6.0 for p in played), [p.speed for p in played])

    def test_a_named_payoff_is_not_checked_on_the_global_box(self):
        bot = BOT + FAIL + STORY + (
            'STORYBOARD.append(("h-any", {"event": "pop", "best": lambda s: 1}))\n'
            'STORYBOARD.append(("i-boss", {"event": "pop", "best": lambda s: 1, "payoff": "boss"}))\n')
        project = new_project(self.tmp, bot=bot)
        _, _, out = run_qa(project, "--only", "active,shots", faults=("payoff_rect",))
        checks = self.report(project, "active+shots")["checks"]
        self.assertIs(checks["story_h-any_banner_clear_of_payoff"], True, out)
        self.assertIs(checks["story_i-boss_banner_clear_of_payoff"], False, out)

    def test_midway_is_required_only_when_the_round_reaches_it(self):
        project = new_project(self.tmp)
        # the default 18 s mark is past this short round: no midway is fine, as is one
        run_qa(project, "--only", "active", faults=("no_midway",))
        self.assertTrue(self.report(project, "active")["checks"]["analytics_funnel_active"])
        run_qa(project, "--only", "active")
        self.assertTrue(self.report(project, "active")["checks"]["analytics_funnel_active"])
        # a 1 s mark the round outlasts: midway is due, exactly once
        run_qa(project, "--only", "active", faults=("no_midway", "midway_at_1"))
        self.assertFalse(self.report(project, "active")["checks"]["analytics_funnel_active"])
        run_qa(project, "--only", "active", faults=("midway_at_1",))
        self.assertTrue(self.report(project, "active")["checks"]["analytics_funnel_active"])

    def test_a_fail_run_far_from_the_goal_fails_ends_close(self):
        project = new_project(self.tmp, bot=BOT + FAR_FAIL)
        _, code, out = run_qa(project, "--only", "fail")
        checks = self.report(project, "fail")["checks"]
        self.assertTrue(checks["fail_path_loses"])
        self.assertFalse(checks["fail_path_ends_close"])
        self.assertNotIn("NOTE", out)  # the bot has no hold(), but --only left it out
        self.assertEqual(code, 1)

    def test_a_bot_without_fail_or_length_uses_the_default_window(self):
        project = new_project(self.tmp, bot=BOT)
        _, code, out = run_qa(project, "--only", "active,fail,hold")
        rep = self.report(project, "active+fail+hold")
        self.assertEqual(set(rep["runs"]), {"active"})
        self.assertTrue(rep["checks"]["active_wins"])
        # the fake game ends in about 2 s, far under the default 33 to 52 s
        self.assertFalse(rep["checks"]["active_length_33_52s"])
        self.assertNotIn("fail_path_loses", rep["checks"])
        self.assertNotIn("hold_path_does_not_lose", rep["checks"])
        self.assertIn("NOTE fail: not tested, qa_bot.py defines no fail()", out)
        self.assertIn("NOTE hold: not tested, qa_bot.py defines no hold()", out)
        self.assertEqual(code, 1)

    def test_a_hold_bot_that_wins_passes_and_reports_its_result(self):
        project = new_project(self.tmp, bot=BOT + FAIL + HOLD)
        _, code, out = run_qa(project, "--only", "hold", faults=("holding_scores",))
        rep = self.report(project, "hold")
        self.assertEqual(rep["runs"]["hold"]["result"], "win")
        self.assertIs(rep["checks"]["hold_path_does_not_lose"], True)
        self.assertIn("PASS hold_path_does_not_lose", out)
        self.assertIn("hold: result=win", out)
        self.assertEqual(code, 0)
        self.assert_one_held_press()

    def test_a_hold_bot_that_loses_is_flagged(self):
        project = new_project(self.tmp, bot=BOT + FAIL + HOLD)
        _, code, out = run_qa(project, "--only", "hold")
        rep = self.report(project, "hold")
        self.assertEqual(rep["runs"]["hold"]["result"], "lose")
        self.assertIs(rep["checks"]["hold_path_does_not_lose"], False)
        self.assertIn("FAIL hold_path_does_not_lose", out)
        self.assertIn("hold: result=lose", out)
        self.assertEqual(code, 1)
        self.assert_one_held_press()

    def assert_one_held_press(self):
        """The finger went down once and stayed down until the round ended."""
        log = fake_playwright.PAGES[0].mouse_log
        self.assertEqual(sum(1 for e in log if e[0] == "down"), 1)
        self.assertEqual(log.count(("up",)), 1)
        self.assertEqual(log[-1], ("up",))

    def test_a_hold_bot_without_a_result_fails(self):
        project = new_project(self.tmp, bot=BOT + FAIL + HOLD_NONE)
        _, code, _ = run_qa(project, "--only", "hold")
        rep = self.report(project, "hold")
        self.assertIsNone(rep["runs"]["hold"]["result"])
        self.assertIs(rep["checks"]["hold_path_does_not_lose"], False)
        self.assertEqual(code, 1)

    def test_a_full_run_includes_hold_when_the_bot_defines_it(self):
        project = new_project(self.tmp, bot=BOT + FAIL + HOLD + STORY)
        _, code, out = run_qa(project)
        rep = json.loads((project / "qa" / "report.json").read_text(encoding="utf-8"))
        self.assertIn("hold", rep["runs"])
        self.assertEqual(rep["runs"]["hold"]["result"], "lose")
        self.assertIs(rep["checks"]["hold_path_does_not_lose"], False)
        self.assertIn("FAIL hold_path_does_not_lose", out)
        self.assertNotIn("NOTE", out)  # the bot defines both fail() and hold()
        self.assertEqual(code, 1)


class SizeAndPackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = new_project(self.tmp, nets=("meta", "google", "liftoff", "pangle", "unity"))
        self.dist = self.project / "dist"

    def checks(self):
        _, code, _ = run_qa(self.project, "--only", "shots")
        rep = json.loads((self.project / "qa" / "report_shots.json").read_text(encoding="utf-8"))
        return rep, code

    def test_meta_html_over_two_megabytes_fails_and_the_rest_pass(self):
        (self.dist / "meta" / "index.html").write_bytes(b" " * (2 * MB + 1))
        rep, code = self.checks()
        c = rep["checks"]
        self.assertFalse(c["meta_size_ok"])
        self.assertEqual(rep["sizes"]["meta"], 2 * MB + 1)
        for k in ("google_size_ok", "liftoff_size_ok", "pangle_size_ok", "unity_size_ok", "package_ok_meta",
                  "package_ok_google", "package_ok_liftoff", "package_ok_pangle"):
            self.assertTrue(c[k], k)
        self.assertNotIn("package_ok_unity", c)
        self.assertNotIn("moloco_size_ok", c)
        self.assertEqual(code, 1)

    def test_a_zip_over_five_megabytes_fails(self):
        for net in ("google", "liftoff", "pangle"):
            with self.subTest(net):
                z = self.dist / net / f"demo-{net}.zip"
                saved = z.read_bytes()
                with zipfile.ZipFile(z, "a", zipfile.ZIP_STORED) as f:
                    f.writestr("filler.bin", b"x" * (5 * MB))
                rep, _ = self.checks()
                failed = {k for k, v in rep["checks"].items() if not v}
                self.assertEqual(failed, {f"{net}_size_ok"})
                self.assertGreater(rep["sizes"][net], 5 * MB)
                z.write_bytes(saved)

    def test_a_package_without_index_html_at_the_root_fails(self):
        write_zip(self.dist / "liftoff" / "demo-liftoff.zip", {"game/index.html": "<!doctype html>"})
        rep, code = self.checks()
        self.assertFalse(rep["checks"]["package_ok_liftoff"])
        self.assertEqual(code, 1)

    def test_pangle_needs_a_config_with_playable_orientation(self):
        z = self.dist / "pangle" / "demo-pangle.zip"
        for config, ok in ((None, False), ("{not json", False), ('{"orientation": 1}', False),
                           ('{"playable_orientation": 2}', True)):
            files = {"index.html": "<!doctype html>"}
            if config is not None:
                files["config.json"] = config
            write_zip(z, files)
            rep, code = self.checks()
            self.assertEqual(rep["checks"]["package_ok_pangle"], ok, config)
            self.assertEqual(code, 0 if ok else 1, config)


if __name__ == "__main__":
    unittest.main()
