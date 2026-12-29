"""Runs the input checks of ue_perf and ue_vfx with system Python.

It covers missing CSV files, columns without a number, failed Insights exports and the folder each
one gets, event files without a game frame, the texture size cap, niagara_facts read errors,
set_user_params type dispatch, live_particles and the restarts of capture_ages. The Insights program
is a small stand-in script and the `unreal` module is a stub. It needs no Unreal Editor.
"""

import contextlib
import io
import os
import pathlib
import shutil
import sys
import tempfile
import types
import unittest
import unittest.mock as mock

REPO = pathlib.Path(__file__).resolve().parents[2]
FAMILY = REPO / "skills" / "game-engines" / "unreal"
for skill in ("scenario-unreal-performance", "scenario-unreal-vfx"):
    sys.path.insert(0, str(FAMILY / skill / "scripts"))

import ue_perf  # noqa: E402
import ue_vfx  # noqa: E402

EVENTS = ("TimerName,ThreadName,StartTime,EndTime,Duration,Depth\n"
          "FEngineLoop::Tick,GameThread,0.0,0.02,0.02,0\n"
          "Tick_Core,GameThread,0.001,0.015,0.014,1\n")
STATS = "Name,Count,C.Avg,Incl,I.Max,Excl\nTick_Core,1,1,0.014,0.014,0.014\n"


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ue_perf._main(list(argv))
    return code, out.getvalue(), err.getvalue()


class TempDirCase(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def write(self, name, text):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return str(path)


class CsvInput(TempDirCase):
    def test_missing_csv_is_an_error(self):
        code, out, err = run_cli("steps", "--csv", "before=%s" % (self.tmp / "missing.csv"))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("no such file", err)

    def test_file_parsed_dictionary_and_text_still_work(self):
        text = "FrameTime,GPUTime\n10,5\n12,7\n"
        path = self.write("a.csv", text)
        parsed = ue_perf._csv_parsed(path)
        for source in (path, parsed, text):
            self.assertEqual(ue_perf.csv_counters(source, ("FrameTime",)), {"FrameTime": 11.0})

    def test_column_without_a_number_is_none(self):
        empty = {"columns": ["FrameTime"], "rows": []}
        words = {"columns": ["FrameTime"], "rows": [{"FrameTime": None}, {"FrameTime": "n/a"}]}
        for source in (empty, words):
            self.assertEqual(ue_perf.csv_counters(source, ("FrameTime",)), {"FrameTime": None})
        full = {"columns": ["FrameTime"], "rows": [{"FrameTime": 10.0}]}
        for steps in ([("a", empty), ("b", full)], [("a", full), ("b", empty)]):
            rows = ue_perf.csv_step_table(steps, ("FrameTime",))
            self.assertEqual([r["values"]["FrameTime"] for r in rows],
                             [None if source is empty else 10.0 for _, source in steps])
            self.assertIsNone(rows[1]["ratio_to_first"]["FrameTime"])


class StaleThread(unittest.TestCase):
    def test_frozen_game_thread_gives_no_verdict(self):
        frames = [{"frame": 20 + i % 3, "game": 0, "draw": 9 + i % 2, "gpu": 19 + i % 3} for i in range(30)]
        res = ue_perf.diagnose_bound(frames)
        self.assertEqual((res["bound"], res["stale"]), ("unknown", ["game"]))
        for i, frame in enumerate(frames):
            frame["game"] = 5 + i % 2
        self.assertEqual(ue_perf.diagnose_bound(frames)["bound"], "gpu")


class CapturePlan(unittest.TestCase):
    def test_a_run_can_keep_its_settings_to_itself(self):
        args = ue_perf.capture_plan("budget", platform="mac", settings_ini="/w/run.ini")["args"]
        self.assertIn("-GameUserSettingsINI=/w/run.ini", args)
        self.assertNotIn("GameUserSettingsINI", " ".join(ue_perf.capture_plan("budget", platform="mac")["args"]))


class CompareRuns(unittest.TestCase):
    def test_one_bad_run_fails_the_gates(self):
        good, spike = [{"frame": 14.0, "gpu": 13.0}] * 50, [{"frame": 40.0, "gpu": 13.0}]
        before = [[{"frame": 20.0, "gpu": 19.0}] * 50] * 3
        self.assertEqual(ue_perf.compare_runs(before, [good] * 3)["verdict"], "stable_at_target")
        res = ue_perf.compare_runs(before, [good, good + spike, good])
        self.assertEqual({g["id"] for g in res["gates"] if not g["pass"]}, {"G1", "G2"})
        self.assertEqual(res["verdict"], "improved_not_stable")


class InsightsExport(TempDirCase):
    def setUp(self):
        super().setUp()
        self.trace = self.write("a.utrace", "trace")
        self.out = self.tmp / "out"

    def export(self, written, code=0):
        """insights_export with a stand-in program that writes `written` and exits with `code`."""
        def program(argv, **_):
            log = next(a.split("=", 1)[1] for a in argv if a.startswith("-ABSLOG="))
            for name, text in written.items():
                (pathlib.Path(log).parent / name).write_text(text, encoding="utf-8")
            return types.SimpleNamespace(returncode=code)
        with mock.patch("subprocess.run", program):
            return ue_perf.insights_export("insights", self.trace, str(self.out))

    def full(self):
        return {"threads.csv": "Id\n1\n", "events.csv": EVENTS, "timer_stats.csv": STATS, "counters.csv": "Id\n"}

    def test_fresh_export(self):
        self.assertTrue(os.path.isfile(self.export(self.full())["outputs"]["events"]))

    def test_earlier_export_is_never_returned(self):
        self.export(self.full())
        for code in (0, 1):
            with self.assertRaisesRegex(OSError, "events"):
                self.export({}, code)

    def test_each_export_has_its_own_folder(self):
        self.out.mkdir()
        names = ("insights_export.rsp", "insights_export.log", "threads.csv", "events.csv")
        for name in names:
            (self.out / name).write_text("mine", encoding="utf-8")
        plans = [self.export(self.full()) for _ in range(2)]
        folders = {os.path.dirname(p) for plan in plans
                   for p in [plan["rsp"], plan["log"], *plan["outputs"].values()]}
        self.assertEqual(folders, {plan["dir"] for plan in plans})
        self.assertEqual(len(folders), 2)
        self.assertEqual([(self.out / name).read_text(encoding="utf-8") for name in names], ["mine"] * 4)

    def test_failed_exit_code(self):
        with self.assertRaisesRegex(OSError, "exit code 3"):
            self.export(self.full(), 3)

    def test_missing_counter_list_is_reported_as_none(self):
        written = self.full()
        del written["counters.csv"]
        self.assertIsNone(self.export(written)["outputs"]["counters"])

    def test_paths_with_spaces(self):
        folder = str(self.tmp / "in put")
        lines = ue_perf.insights_export_plan("a b.utrace", folder)["rsp_text"].splitlines()
        for line, name in zip(lines, ("threads.csv", "events.csv", "timer_stats.csv")):
            self.assertIn(' "%s"' % os.path.join(folder, name), line)
        # ExportCounters takes the rest of its line as the path: a quote would end up in the name
        self.assertTrue(lines[3].endswith("ExportCounters " + os.path.join(folder, "counters.csv")), lines[3])

    def test_missing_trace(self):
        with self.assertRaisesRegex(OSError, "no such file"):
            ue_perf.insights_export("insights", str(self.tmp / "none.utrace"), str(self.out))


class EventFiles(TempDirCase):
    def test_wrong_empty_and_frameless_files_are_errors(self):
        header = EVENTS.splitlines()[0] + "\n"
        for text in (STATS, "", header, header + "RenderPass,RenderThread,0,0.01,0.01,0\n"):
            report = self.tmp / "report"
            code, out, _ = run_cli("trace", "--events", self.write("e.csv", text), "--out", str(report))
            self.assertEqual((code, out), (1, ""), text)
            self.assertFalse(report.exists())

    def test_event_file_with_a_frame(self):
        code, _, err = run_cli("trace", "--events", self.write("e.csv", EVENTS))
        self.assertEqual((code, err), (0, ""))


class TextureCap(unittest.TestCase):
    def test_cap_counts_only_when_it_lowers_the_size(self):
        for cap, oversized in ((0, True), (None, True), (4096, True), (8192, True), (2048, False), (1024, False)):
            row = {"width": 4096, "height": 4096, "max_texture_size": cap}
            self.assertEqual("texture_oversized" in ue_perf.texture_findings(row), oversized, cap)

    def test_built_size_wins_while_the_texture_rebuilds(self):
        row = {"width": 32, "height": 32, "max_texture_size": 4096, "built_size": [4096, 4096], "never_stream": True}
        self.assertEqual(ue_perf.texture_findings(row), ["texture_oversized", "texture_never_streamed"])
        row = {"width": 4096, "height": 4096, "max_texture_size": 3000, "built_size": [2048, 2048]}
        self.assertEqual(ue_perf.texture_findings(row), [])


class FakeSystem:
    def get_editor_property(self, _name):
        return None

    def get_path_name(self):
        return "/Game/NS_A"


class NiagaraFacts(unittest.TestCase):
    def facts(self, targets, data, names):
        emitters = names if isinstance(names, Exception) else [
            types.SimpleNamespace(get_editor_property=lambda _p, n=n: n) for n in names]
        library = types.SimpleNamespace(get_all_emitters=mock.Mock(
            side_effect=emitters if isinstance(emitters, Exception) else None, return_value=emitters))
        fake = types.SimpleNamespace(NiagaraFunctionLibrary=library)
        with mock.patch.object(ue_vfx, "_ue", lambda: fake), \
                mock.patch.object(ue_vfx, "emitter_sim_targets", mock.Mock(side_effect=[targets])), \
                mock.patch.object(ue_vfx, "system_data", mock.Mock(side_effect=[data])), \
                mock.patch.object(ue_vfx, "user_parameters", lambda _s: []):
            return ue_vfx.niagara_facts(FakeSystem())

    def test_failed_system_data_keeps_the_emitters(self):
        f = self.facts({"Sparks": "GPU_COMPUTE_SIM", "Smoke": "CPU_SIM"}, RuntimeError("no data"), [])
        self.assertEqual((f["emitters"], f["gpu_emitters"]), (["Smoke", "Sparks"], 1))
        self.assertIsNone(f["fixed_bounds_enabled"])
        self.assertEqual(f["errors"], ["system_data: no data"])
        self.assertIn("FACTS_INCOMPLETE", [p["code"] for p in ue_vfx.niagara_system_verdict(f)])

    def test_failed_sim_targets_keep_names_and_bounds(self):
        f = self.facts(RuntimeError("no toolset"), {"bFixedBounds": True}, ["Sparks"])
        self.assertEqual((f["emitters"], f["gpu_emitters"], f["fixed_bounds_enabled"]), (["Sparks"], None, True))

    def test_error_text_is_never_an_emitter(self):
        f = self.facts(RuntimeError("a"), RuntimeError("b"), RuntimeError("c"))
        self.assertEqual((f["emitters"], len(f["errors"])), ([], 3))

    def test_clean_read_has_no_errors(self):
        f = self.facts({"Smoke": "CPU_SIM"}, {"bFixedBounds": False}, [])
        self.assertEqual((f["errors"], f["fixed_bounds_enabled"]), ([], False))
        self.assertNotIn("FACTS_INCOMPLETE", [p["code"] for p in ue_vfx.niagara_system_verdict(f)])


class Value(tuple):
    """Base of the stub math types: Vector(1, 2, 3) == (1, 2, 3)."""

    def __new__(cls, *items):
        return super().__new__(cls, items)


def stub_unreal():
    kinds = {n: type(n, (Value,), {}) for n in ("Vector", "Vector2D", "Vector4", "Quat", "LinearColor")}
    kinds["Object"] = type("Object", (), {})
    for n in ("MaterialInterface", "StaticMesh", "Texture", "Actor"):
        kinds[n] = type(n, (kinds["Object"],), {})
    return types.SimpleNamespace(**kinds)


class Component:
    """Records each setter call; getters return (value, found) like the engine."""

    def __init__(self):
        self.calls = []

    def get_asset(self):
        return "system"

    def __getattr__(self, name):
        if name.startswith("set_variable_"):
            return lambda n, v: self.calls.append((name[13:], n, v))
        if name.startswith("get_variable_"):
            return lambda n: (self.calls[-1][2], True)
        raise AttributeError(name)


class UserParams(unittest.TestCase):
    def call(self, declared, params):
        comp, self.u = Component(), stub_unreal()
        if isinstance(declared, Exception):
            read = mock.Mock(side_effect=declared)
        else:
            read = mock.Mock(return_value=[{"name": k, "type": v, "raw": k} for k, v in declared.items()])
        with mock.patch.object(ue_vfx, "_ue", lambda: self.u), mock.patch.object(ue_vfx, "user_parameters", read):
            values = params(self.u) if callable(params) else params
            return comp.calls, ue_vfx.set_user_params(comp, values)

    def test_unreadable_declarations_refuse_every_name(self):
        calls, log = self.call(RuntimeError("no asset"), {"Radius": 1.0, "Typo": 2.0})
        self.assertEqual(calls, [])
        self.assertEqual(set(log), {"Radius", "Typo"})
        self.assertTrue(all(v.startswith("REFUSED") for v in log.values()), log)

    def test_unknown_name_is_refused(self):
        for declared in ({"Radius": "NiagaraFloat"}, {}):
            calls, log = self.call(declared, {"User.Missing": 1.0})
            self.assertEqual(calls, [])
            self.assertTrue(log["User.Missing"].startswith("REFUSED"))

    def test_declared_type_picks_the_setter(self):
        cases = (("NiagaraFloat", 3, "float"), ("NiagaraInt32", 3, "int"), ("NiagaraBool", True, "bool"),
                 ("NiagaraFloat", True, "float"), ("LinearColor", (1, 0, 0, 1), "linear_color"),
                 ("NiagaraPosition", (1, 2, 3), "position"), ("Vector3f", (1, 2, 3), "vec3"),
                 ("Vector2f", (1, 2), "vec2"), ("Vector4f", (1, 2, 3, 4), "vec4"), ("Quat4f", (0, 0, 0, 1), "quat"))
        for typ, value, setter in cases:
            calls, log = self.call({"P": typ}, {"User.P": value})
            self.assertEqual([c[:2] for c in calls], [(setter, "P")], typ)
            self.assertTrue(log["User.P"].startswith("set, read back"), log)

    def test_a_vector_named_position_uses_its_declared_type(self):
        calls, _ = self.call({"SpawnPosition": "Vector3f"}, lambda u: {"SpawnPosition": u.Vector(1, 2, 3)})
        self.assertEqual(calls[0][0], "vec3")

    def test_wrong_value_never_reaches_a_setter(self):
        for typ, value in (("LinearColor", True), ("Vector3f", 2.0), ("SomeStruct", (1, 2)), (None, 1.0)):
            calls, log = self.call({"P": typ}, {"P": value})
            self.assertEqual(calls, [], typ)
            self.assertRegex(log["P"], "^(FAILED|REFUSED)")

    def test_objects_go_by_class(self):
        calls, _ = self.call({"Mesh": "StaticMesh", "Any": "Object"},
                             lambda u: {"Mesh": u.StaticMesh(), "Any": u.Object()})
        self.assertEqual([c[0] for c in calls], ["static_mesh", "object"])


class Effect:
    """A Niagara component of ten particles a step: it logs what drives it."""

    def __init__(self, active=True):
        self.log, self.age, self.paused, self.active = [], 0, False, active

    def set_paused(self, on):
        self.paused = on

    def is_paused(self):
        return self.paused

    def is_active(self):
        return self.active

    def is_visible(self):
        return True

    def set_visibility(self, on):
        self.log.append(("visible", on))

    def set_age_update_mode(self, _mode):
        pass

    def reinitialize_system(self):
        self.age = 0
        self.log.append("restart")

    def activate(self, _reset):
        pass

    def advance_simulation(self, ticks, step):
        self.age += ticks
        self.log.append((ticks, round(step, 4)))


class Capture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = tmp.name

        def cache(_empty, _params, comp):
            if comp.paused or not comp.active:
                return None             # the engine call returns false: Python gets None
            return types.SimpleNamespace(
                get_emitter_names=lambda: ["Sparks", "Smoke"],
                read_position_attribute=lambda _name, e, _frame: [0] * (comp.age * 10 if e == "Sparks" else 1))

        unreal = types.SimpleNamespace(
            NiagaraSimCacheCreateParameters=lambda: None,
            NiagaraAgeUpdateMode=types.SimpleNamespace(TICK_DELTA_TIME=1),
            NiagaraSimCacheFunctionLibrary=types.SimpleNamespace(
                create_niagara_sim_cache=lambda comp: "empty", capture_niagara_sim_cache_immediate=cache))

        def wait(path):
            return path
            yield

        self.shots = []

        def shoot(path, *_, **__):
            self.shots.append(os.path.basename(path))
            with open(path, "wb") as fh:
                fh.write(b"png")
            return path

        review = types.SimpleNamespace(screenshot=shoot, wait_screenshot=wait)
        for patch in (mock.patch.object(ue_vfx, "_ue", lambda: unreal),
                      mock.patch.dict(sys.modules, {"ue_review": review})):
            patch.start()
            self.addCleanup(patch.stop)

    def run_series(self, comp, ages, **kw):
        gen = ue_vfx.capture_ages(comp, ages, self.out, step=0.1, **kw)
        while True:
            try:
                next(gen)
            except StopIteration as end:
                return end.value

    def test_live_particles_counts_each_emitter(self):
        comp = Effect()
        comp.age = 3
        self.assertEqual(ue_vfx.live_particles(comp), {"Sparks": 30, "Smoke": 1})

    def test_no_count_is_never_a_zero(self):
        paused = Effect()
        paused.paused = True
        with self.assertRaisesRegex(RuntimeError, "paused"):
            ue_vfx.live_particles(paused)
        self.assertEqual(ue_vfx.live_particles(Effect(active=False)), {})

    def test_each_age_restarts_and_is_counted_before_the_pause(self):
        comp = Effect()
        got = self.run_series(comp, [0.1, 0.3])
        self.assertEqual(comp.log, ["restart", (1, 0.1), "restart", (3, 0.1)])
        self.assertEqual([p["Sparks"] for p in got["particles"]], [10, 30])

    def test_first_picture_is_taken_twice_and_the_blank_one_is_dropped(self):
        got = self.run_series(Effect(), [0.1, 0.3])
        kept = [os.path.basename(f) for f in got["files"]]
        self.assertEqual(self.shots, ["fx_warmup.png"] + kept)      # 5.9.0: the first one shows no sprites
        self.assertEqual(sorted(f for f in os.listdir(self.out) if f.endswith(".png")), sorted(kept))

    def test_continuous_series_restarts_once(self):
        comp = Effect()
        got = self.run_series(comp, [0.1, 0.3, 0.4, 1.0], restart=False)
        self.assertEqual(comp.log, ["restart", (1, 0.1), (2, 0.1), (1, 0.1), (6, 0.1)])
        self.assertEqual([p["Sparks"] for p in got["particles"]], [10, 30, 40, 100])
        self.assertTrue(got["continuous"])

    def test_first_age_waits_for_a_component_spawned_in_this_tick(self):
        comp = Effect()
        gen = ue_vfx.capture_ages(comp, [0.1], self.out, step=0.1, settle_ticks=2)
        next(gen)
        self.assertEqual(comp.log, [])      # 5.9.0: no simulation data yet, a step now is lost
        next(gen)
        self.assertEqual(comp.log, [])
        next(gen)
        self.assertEqual(comp.log, ["restart", (1, 0.1)])

    def test_continuous_series_needs_rising_ages(self):
        for kw in ({"ages": [0.3, 0.1]}, {"ages": [0.1, 0.3], "method": "seek"}):
            comp = Effect()
            with self.assertRaises(ValueError):
                self.run_series(comp, restart=False, **kw)
            self.assertEqual(comp.log, [])


class ExistingEffectType(unittest.TestCase):
    def test_an_asset_the_engine_did_not_create_is_an_error(self):
        unreal = mock.MagicMock()
        unreal.AssetToolsHelpers.get_asset_tools.return_value.create_asset.return_value = None
        with mock.patch.object(ue_vfx, "_ue", return_value=unreal):
            with self.assertRaisesRegex(RuntimeError, "NET_A was not created"):
                ue_vfx.create_effect_type("/Game/VFX/NET_A", "NET_OneShot")


if __name__ == "__main__":
    unittest.main()
