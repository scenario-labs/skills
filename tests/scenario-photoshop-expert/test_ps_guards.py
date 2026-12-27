"""Offline regression tests for the guards and gates: the runner's prelude under Node with a fake
Photoshop, the document pin, the ledger of written files, and gates that must fail on a planted
defect or a missing reading.

None of these talk to Photoshop.
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest.mock

from PIL import Image

mock = unittest.mock
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAMILY = os.path.join(ROOT, "skills", "dcc", "photoshop")
for skill in ("expert", "compositing", "game-art", "generative-edit", "key-art", "mockups", "upscale-restore"):
    sys.path.insert(0, os.path.join(FAMILY, "scenario-photoshop-" + skill, "scripts"))

import ps_audit  # noqa: E402
import ps_composite  # noqa: E402
import ps_gameart  # noqa: E402
import ps_gates  # noqa: E402
import ps_generative  # noqa: E402
import ps_keyart  # noqa: E402
import ps_mockup  # noqa: E402
import ps_retouch  # noqa: E402
import ps_review  # noqa: E402
import ps_run  # noqa: E402
import ps_upscale  # noqa: E402



def setUpModule():
    """A missing mock must fail here, never drive a Photoshop the developer has open."""
    stop = mock.patch.object(ps_run, "_osascript", side_effect=AssertionError("reached Photoshop"))
    stop.start()
    unittest.addModuleCleanup(stop.stop)


FAKE_APP = r"""
const disk = new Set(DISK);
class File { constructor(p) { this.fsName = p; this.parent = {exists: true}; }
  get exists() { return disk.has(this.fsName); }
  get length() { return 11; }
  get modified() { return new Date(5000); } }
class UnitValue {}
const Units = {}, TypeUnits = {}, DialogModes = {}, Extension = {}, SaveOptions = {};
const SelectionType = {REPLACE: 1};
class PNGSaveOptions {}
let next = 1;
class Doc {
  constructor(name, path) { this.id = next++; this.name = name; this.path = path; this.closed = false; }
  get fullName() { if (!this.path) throw new Error("not saved"); return new File(this.path); }
  duplicate(n) { const d = new Doc(n, null); app.documents.push(d); app.activeDocument = d; return d; }
  suspendHistory(name, code) { this.history = name; (0, eval)(code); }
  saveAs(f) { disk.add(f.fsName); }
  close() { app.documents.splice(app.documents.indexOf(this), 1); this.closed = true;
            app.activeDocument = app.documents[app.documents.length - 1]; }
}
const app = {documents: [], preferences: {}, reuse: null,
  open(f) { if (app.reuse) return app.reuse; const d = new Doc(f.fsName.split("/").pop(), f.fsName);
            app.documents.push(d); app.activeDocument = d; return d; }};
const mine = new Doc("poster.psd", "/work/Poster.psd"), other = new Doc("other.psd", "/work/other.psd");
app.documents.push(mine, other); app.activeDocument = mine;
Object.assign(globalThis, {File, UnitValue, Units, TypeUnits, DialogModes, Extension, SaveOptions,
  SelectionType, PNGSaveOptions, app, mine, other});
"""


@unittest.skipUnless(shutil.which("node"), "needs node to run the prelude")
class PreludeTest(unittest.TestCase):
    def job(self, body, disk=(), setup="", **kw):
        code = (FAKE_APP.replace("DISK", json.dumps(list(disk))) + setup +
                "\nconst out = (0, eval)(" + json.dumps(ps_run.build(body, **kw)) + ");\n"
                "console.log(JSON.stringify({out, open: app.documents.map(d => d.name), front: app.activeDocument.name}));")
        p = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertTrue(r["out"].startswith(ps_run.RESULT_TAG), r)
        return json.loads(r["out"][len(ps_run.RESULT_TAG):]), r

    def test_open_refuses_a_file_the_user_has_open(self):
        res, r = self.job("return psr_open('/work/poster.PSD').name;", disk=["/work/poster.PSD"])
        self.assertIn("already open", res["error"])
        self.assertEqual(r["open"], ["poster.psd", "other.psd"])

    def test_open_never_owns_a_document_photoshop_hands_back(self):
        res, r = self.job("var d = psr_open('/work/alias.psd'); psr_close(d); return 1;",
                          disk=["/work/alias.psd"], setup="app.reuse = other;")
        self.assertIn("already open", res["error"])
        self.assertEqual(r["open"], ["poster.psd", "other.psd"])

    def test_open_then_close_returns_the_front(self):
        res, r = self.job("var d = psr_open('/work/new.psd'); psr_close(d); return d.name;", disk=["/work/new.psd"])
        self.assertEqual((res["ok"], res["result"]), (True, "new.psd"))
        self.assertEqual((r["open"], r["front"]), (["poster.psd", "other.psd"], "poster.psd"))

    def test_failed_job_closes_its_copy_and_returns_the_front(self):
        res, r = self.job("psr_dup(app.activeDocument, 'tmp', true); throw new Error('boom');")
        self.assertIn("boom", res["error"])
        self.assertEqual((r["open"], r["front"]), (["poster.psd", "other.psd"], "poster.psd"))

    def test_export_refuses_any_open_documents_file(self):
        for path in ("/work/poster.psd", "/work/other.psd"):
            res, _ = self.job("var d = psr_dup(app.activeDocument, 'c', true);"
                              " return psr_export(d, %s, 'png', {overwrite: true});" % json.dumps(path), disk=[path])
            self.assertIn("psr_export refused", res["error"], path)

    def test_export_overwrites_only_its_own_files(self):
        body = "return psr_export(app.activeDocument, '/out/a.png', 'png'%s);"
        res, _ = self.job(body % "", disk=["/out/a.png"])
        self.assertIn("did not write it", res["error"])
        for kw, opts in ((dict(ours=["/out/a.png"]), ""), ({}, ", {overwrite: true}")):
            res, _ = self.job(body % opts, disk=["/out/a.png"], **kw)
            self.assertEqual((res["ok"], res["wrote"]), (True, ["/out/a.png"]))
        res, _ = self.job((body % "").replace("return ", "") + (body % ""))      # twice in one job
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["stamps"], [[11, 5000]] * 2)

    def test_a_name_that_differs_by_case_is_not_ours(self):
        res, _ = self.job("return psr_export(app.activeDocument, '/out/A.png', 'png');", disk=["/out/A.png"], ours=["/out/a.png"])
        self.assertIn("did not write it", res["error"])

    def test_the_swatch_check_keeps_the_asked_layer_when_two_share_a_name(self):
        js = "var d = app.activeDocument, ARGS = {product: 12, keep: [], path: '/out/p.png'};" + ps_mockup.SOLO_EXPORT_JS
        tree = ("""
const mk = (id, name, kids) => ({id, name, visible: true, typename: kids ? "LayerSet" : "ArtLayer", layers: kids});
const wire = (c) => { for (const l of c.layers) { l.parent = c; if (l.layers) wire(l); } return c; };
const build = (c, o) => { c.typename = "Document"; c.layers = [mk(o + 1, "Product"), mk(o + 2, "Set", [mk(o + 4, "Product"), mk(o + 3, "Other")])]; return wire(c); };
build(mine, 0); mine.layers[1].layers[0].id = 12;
mine.duplicate = function (n) { const s = Doc.prototype.duplicate.call(this, n); build(s, 100); s.mergeVisibleLayers = () => {};
  s.saveAs = function () { app.shown = [s.layers[0].visible, s.layers[1].visible, s.layers[1].layers[0].visible, s.layers[1].layers[1].visible]; }; return s; };
globalThis.pm_find = (c, k) => { for (const l of c.layers) { if (l.id === k) return l; const r = l.layers && pm_find(l, k); if (r) return r; } return null; };
""")
        res, _ = self.job(js.replace("return ARGS.path;", "return app.shown;"), setup=tree)
        self.assertEqual(res.get("result"), [False, True, True, False], res)

    def test_wrong_document_is_refused_before_the_body(self):
        body = "app.touched = true; return app.activeDocument.name;"
        for want in ("other.psd", 99):
            res, _ = self.job(body, doc=want, undo="Scenario: x")
            self.assertIn("wrong document", res["error"])
        for want in ("poster.psd", 1):
            res, _ = self.job(body, doc=want, undo="Scenario: x")
            self.assertEqual(res["result"], "poster.psd")


class RunnerTest(unittest.TestCase):
    def test_lint_catches_the_common_forms(self):
        for body in ("executeAction(pc_c('save'), d);", "x.exportDocument(f);", "app.activeDocument.flatten();",
                     "app.purge(PurgeTarget.ALLCACHES);", "$.evalFile('/tmp/x.jsx');",
                     "app.runMenuItem(stringIDToTypeID('x'));", "new File('/a/b.psd').remove();"):
            self.assertTrue(ps_run.lint(body), body)
        for body in ("d.layers.getByName('save');", "var t = psr_dup(d, 't', true); t.flatten();", "ch.remove();"):
            self.assertEqual(ps_run.lint(body), [], body)

    def test_pin_reaches_every_job_and_lifts(self):
        seen = []

        def build(body, undo=None, doc=None, ours=()):
            seen.append(doc)
            raise RuntimeError("stop here")
        with mock.patch.object(ps_run, "build", build), mock.patch.object(ps_run, "is_running", lambda ps=None: True):
            ps = {"path": "/x", "name": "x", "version": "0"}

            def go(**kw):
                with contextlib.suppress(RuntimeError):
                    ps_run.run("return 1;", ps=ps, **kw)
            ps_run.pin("poster.psd")
            try:
                go()
                go(doc="other.psd")
                go(doc=ps_run.ANY_DOC)
                with ps_run.pinned(7):
                    go()
                go()
            finally:
                ps_run.pin(None)
            go()
        self.assertEqual(seen, ["poster.psd", "other.psd", None, 7, "poster.psd", None])

    def test_a_new_document_takes_over_an_active_pin(self):
        with mock.patch.object(ps_run, "run", lambda *a, **k: {"ok": True, "result": {"id": 12}}):
            ps_keyart.new_canvas("youtube-thumbnail")
            self.assertIsNone(ps_run._pinned[0])
            with ps_run.pinned("poster.psd"):
                ps_keyart.new_canvas("youtube-thumbnail")
                self.assertEqual(ps_run._pinned[0], 12)

    def test_the_running_photoshop_wins_over_the_newest(self):
        with tempfile.TemporaryDirectory() as tmp:
            apps = []
            for name, ver in (("2026", "27.11"), ("2027", "28.1"), ("(Beta)", "28.1")):
                app = os.path.join(tmp, "Adobe Photoshop %s.app" % name)
                os.makedirs(os.path.join(app, "Contents"))
                with open(os.path.join(app, "Contents", "Info.plist"), "wb") as f:
                    f.write(b'<?xml version="1.0"?><plist version="1.0"><dict>'
                            b"<key>CFBundleShortVersionString</key><string>" + ver.encode() + b"</string></dict></plist>")
                apps.append(app)
            for running, want in (("2026", "27.11"), ("nothing", "28.1")):
                with mock.patch.object(ps_run.glob, "glob", lambda p: apps), \
                        mock.patch.object(ps_run, "is_running", lambda ps=None: running in ps["path"]):
                    self.assertEqual(ps_run.find_photoshop()["version"], want)

    def test_ledger_forgets_a_file_someone_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "a.png")
            with open(out, "w", encoding="utf-8") as f:
                f.write("ours")
            with mock.patch.object(ps_run, "_ledger_path", lambda: os.path.join(tmp, "written.json")):
                ps_run._record([out])
                self.assertIn(out, ps_run._ours())
                with open(out, "w", encoding="utf-8") as f:
                    f.write("the user's own file now")
                self.assertNotIn(out, ps_run._ours())
                size, ms = os.path.getsize(out), os.stat(out).st_mtime_ns / 1e6
                for at, ours in (([size, ms - 900], True), ([size + 1, ms], False), ([size, ms - 5000], False)):
                    ps_run._record([out], [at])           # edited by someone while the job still ran
                    self.assertEqual(out in ps_run._ours(), ours, at)

    def test_python_writes_never_replace_a_users_file(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(ps_run, "_ledger_path", lambda: os.path.join(tmp, "written.json")):
            photo, sheet = os.path.join(tmp, "photo.png"), os.path.join(tmp, "sheet.jpg")
            Image.new("RGB", (40, 30)).save(photo)
            with open(photo, "rb") as f:
                before = f.read()
            self.assertRaisesRegex(RuntimeError, "did not write", ps_review.sheet, [photo], photo)
            for _ in range(2):                            # its own sheet may be made again
                ps_review.before_after(photo, photo, sheet)
            manifest = os.path.join(tmp, "capture.json")
            with open(manifest, "w", encoding="utf-8") as f:
                f.write("mine")
            for call in (lambda: ps_generative.capture(tmp), lambda: ps_generative.expand(tmp, left=10),
                         lambda: ps_run.main(["-e", "return 1;", "--json", manifest])):
                self.assertRaisesRegex(RuntimeError, "did not write", call)
            with open(photo, "rb") as f, open(manifest, encoding="utf-8") as g:
                self.assertEqual((f.read(), g.read()), (before, "mine"))

    def test_job_raises_where_run_reports(self):
        with mock.patch.object(ps_run, "run", lambda *a, **k: {"ok": False, "error": "boom", "line": 3}):
            with self.assertRaisesRegex(RuntimeError, "boom"):
                ps_run.job("x")


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)


class GateTest(unittest.TestCase):
    """Each gate with the defect it exists for, or with nothing measured."""

    def check_raw(self, **kw):
        raw = {"aspect": [1.0, 1.0], "aspect_ok": True, "inside": {"mean": 20.0, "max": 90},
               "outside": {"mean": 5.0, "max": 30}, "seam": {"bias": 2.0, "residual": 3.0}}
        raw.update(kw)
        return raw

    def test_a_texture_needs_both_sides_in_range(self):
        for size, want in (((1024, 64), 1), ((1024, 256), 0), ((64, 64), 1)):
            state = {"open": True, "width": size[0], "height": size[1], "mode": "rgb", "bits": 8, "ppi": 72, "layers": []}
            self.assertEqual(len(ps_audit.deliverable("game-texture", state)), want, size)

    def test_a_region_layer_name_may_hold_colons(self):
        for text, want in (("alpha:Hero", {"alpha": "Hero"}), ("alpha:7:ring:4:gap:2", {"alpha": 7, "ring": 4, "gap": 2}),
                           ("alpha:Grain match: element", {"alpha": "Grain match: element"}),
                           ("alpha:Grain match: element:contract:3", {"alpha": "Grain match: element", "contract": 3})):
            self.assertEqual(ps_gates._region(text), want)

    def test_a_truncated_document_is_not_a_clean_handoff(self):
        s = {"open": True, "mode": "rgb", "bits": 8, "profile": "sRGB IEC61966-2.1", "width": 1000, "height": 1000, "ppi": 72,
             "layers": [], "truncated": True, "layer_count_walked": 400}
        self.assertTrue(any("400" in p for p in ps_audit.deliverable("psd-handoff", state=s)))

    def test_tile_check_reads_each_channel_and_refuses_a_flat_tile(self):
        raw = {"size": [64, 64], "cells": [100.0, 101.0], "seam_x": [2.0, 30.0, 2.0], "base_x": [2.0, 2.0, 2.0],
               "seam_y": [2.0, 2.0, 2.0], "base_y": [2.0, 2.0, 2.0]}
        with mock.patch.object(ps_gameart, "_run", lambda *a, **k: json.loads(json.dumps(raw))):
            r = ps_gameart.tile_check()                       # a step in green alone
            self.assertEqual((r["seam_ok"], r["ratio_x"], r["ratio_y"]), (False, 15.0, 1.0))
            self.assertEqual(quiet(ps_gameart.main, ["check"]), 1)
            raw["seam_x"] = [2.0, 2.0, 2.0]
            self.assertTrue(ps_gameart.tile_check()["seam_ok"])
            self.assertEqual(quiet(ps_gameart.main, ["check"]), 0)
            for k in ("seam_x", "base_x", "seam_y", "base_y"):
                raw[k] = [0.0, 0.0, 0.0]
            with self.assertRaisesRegex(RuntimeError, "flat"):
                ps_gameart.tile_check()

    def test_nine_slice_sees_a_rivet_the_mean_misses(self):
        parts = ("top", "bottom", "left", "right", "center_x", "center_y")
        raw = dict({p: 0.2 for p in parts}, size=[256, 256], peaks={p: 3 for p in parts})
        with mock.patch.object(ps_gameart, "_run", lambda *a, **k: json.loads(json.dumps(raw))):
            self.assertTrue(ps_gameart.nine_slice_check(8, 8, 8, 8)["ok"])
            raw["peaks"]["top"] = 180
            r = ps_gameart.nine_slice_check(8, 8, 8, 8)
            self.assertEqual((r["ok"], r["over"]), (False, ["top"]))
            self.assertEqual(quiet(ps_gameart.main, ["slice-check", "8", "8", "8", "8"]), 1)

    def test_no_text_read_is_a_problem(self):
        raw = {"canvas": [1280, 720], "texts": [], "unreadable": []}
        with mock.patch.object(ps_keyart, "_run", lambda *a, **k: json.loads(json.dumps(raw))):
            self.assertTrue(ps_keyart.check("youtube-thumbnail")["problems"])
            self.assertEqual(ps_keyart.check("youtube-thumbnail", expect_text=False)["problems"], [])
            self.assertEqual(ps_keyart.check("steam-library-hero")["problems"], [])
            self.assertFalse(ps_keyart.check()["size_checked"])
            self.assertEqual(quiet(ps_keyart.main, ["check", "youtube-thumbnail"]), 1)
            raw["unreadable"] = ["Title"]
            self.assertIn("Title", ps_keyart.check(expect_text=False)["problems"][0])

    def test_export_that_misses_its_cap_or_profile_fails_the_shell(self):
        for fits, srgb, code in ((True, True, 0), (False, True, 1), (True, False, 1)):
            with mock.patch.object(ps_keyart, "_run", lambda *a, **k: {"fits": fits, "srgb": srgb}), \
                    tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(quiet(ps_keyart.main, ["export", os.path.join(tmp, "a.jpg"), "1000"]), code)

    def test_frequency_separation_verify_fails_the_shell(self):
        for worst, passed, code in ((2, True, 0), (3, False, 1)):
            with mock.patch.object(ps_retouch.ps_gates, "diff", lambda *a, **k: {"worst": {"mean": 0.1, "max": worst}}):
                self.assertIs(ps_retouch.verify_fs()["passed"], passed)
                self.assertEqual(quiet(ps_retouch.main, ["verify"]), code)

    def test_flat_when_the_blacks_are_crushed(self):
        base = [(v, v, v) for v in range(100, 200)]
        self.assertTrue(ps_mockup.swatch_check(base, [(0, 0, 0)] * 100, [0, 0, 0])["flat"])

    def test_mockup_outputs_never_collide(self):
        with tempfile.TemporaryDirectory() as tmp:
            for call in (lambda: ps_mockup.batch("L", ["/a/logo.png", "/b/Logo.png"], os.path.join(tmp, "o")),
                         lambda: ps_mockup.colorways("P", {"Navy": "#000080", "navy": "#000090"}, os.path.join(tmp, "o"))):
                with mock.patch.object(ps_run, "run", side_effect=AssertionError("reached Photoshop")):
                    with self.assertRaisesRegex(ValueError, "same file name"):
                        call()

    def test_colorways_need_srgb(self):
        for profile, ok in (("Adobe RGB (1998)", False), ("untagged", False), ("sRGB IEC61966-2.1", True)):
            with mock.patch.object(ps_run, "run", lambda *a, **k: {"ok": True, "result": profile}):
                if ok:
                    ps_mockup._need_srgb()
                else:
                    self.assertRaisesRegex(RuntimeError, "sRGB", ps_mockup._need_srgb)

    def test_placeholder_size_keeps_real_proportions(self):
        w, h = ps_mockup._content_size((8.5, 11))
        self.assertAlmostEqual(w / h, 8.5 / 11, places=2)
        self.assertEqual(ps_mockup._content_size((2000, 1500)), (2000, 1500))
        for bad in ((0, 10), (10, -1)):
            self.assertRaises(ValueError, ps_mockup._content_size, bad)

    def test_a_failed_reading_after_align_shows_the_result_again(self):
        calls = []

        def run(js, args, undo=None, timeout=300):
            calls.append(js)
            if js is ps_upscale.ALIGN_JS:
                return {"before": [0, 0, 9, 9], "after": [0, 0, 9, 9], "error": None, "id": 5, "canvas": [9, 9]}
            return True
        with mock.patch.object(ps_upscale, "_run", run), \
                mock.patch.object(ps_upscale.G, "structure", side_effect=[{"score": 9.0}, RuntimeError("timed out")]):
            with self.assertRaisesRegex(RuntimeError, "timed out"):
                ps_upscale.align("Restore", "Background")
        self.assertIs(calls[-1], ps_upscale.STEP_BACK_JS)

    def test_compositing_steps_give_the_selection_back(self):
        for name in ("MASK_JS", "SHADOWS_JS", "HALO_FIX_JS", "CURVES_JS", "GRAIN_JS"):
            js = getattr(ps_composite, name)
            hold, back = js.index("psr_hold_selection(d)"), js.rindex("psr_return_selection(d, held)")
            touched = [js.find(t) for t in ("deselect()", "selectAll()", "autoCutout") if t in js]
            self.assertTrue(all(hold < i < back for i in touched), name)

    def test_a_placed_edit_gives_the_selection_back(self):
        js = ps_generative.PLACE_JS
        hold, back = js.index("psr_hold_selection(d)"), js.rindex("psr_return_selection(d, held)")
        self.assertLess(js.index("pg_mask_channel(d, ARGS.mask, b)"), hold)
        self.assertTrue(hold < js.index("d.selection.load(ch)") < back)

    def test_verify_leaves_no_margin_beside_a_hard_edge(self):
        for feather, scale, gap in ((0, 1, 0), (0, 0.5, 2), (2, 1, 6)):
            with mock.patch.object(ps_generative, "_load", lambda c: c), \
                    mock.patch.object(ps_generative, "_captured_doc", lambda c: 1), \
                    mock.patch.object(ps_generative.IO, "export_region", return_value={"path": "/a.png"}), \
                    mock.patch.object(ps_generative, "_diff_files", return_value={}) as diff:
                ps_generative.verify({"dir": "/d", "bounds": [], "context": "/c", "mask_edit": "/m",
                                      "scale": scale}, feather=feather)
            self.assertEqual(diff.call_args[0][3], gap)

    def test_a_masked_placeholder_gives_the_selection_back(self):
        js = ps_mockup.PLACEHOLDER_JS
        self.assertRegex(js, r"pm_mask_from_selection\(\);\s+d\.selection\.load\(ch\); ch\.remove\(\)")

    def test_the_runner_survives_a_job_that_closes_the_front_document(self):
        after = ps_run.WRAPPER.split("else __psr_main();")[1]
        self.assertNotRegex(after, r"src\s*[!=]==")   # comparing a closed document throws in Photoshop

    def test_the_cast_shadow_leans_away_from_the_light(self):
        js = ps_composite.SHADOWS_JS
        self.assertRegex(js, r"[^-]Math\.cos\(rad\) \* ARGS\.cast_lean")
        self.assertRegex(js, r'if \(dx > 2\) falls = "right";\s+if \(dx < -2\) falls = "left";')

    def test_a_displace_map_is_centered_on_no_movement(self):
        js = ps_mockup.DISPLACE_JS
        shift, export = js.index("var shift = 128 - Math.round(sum / n)"), js.index("psr_export(t, map")
        self.assertTrue(js.index("applyGaussianBlur") < shift < js.index("adjustLevels(-shift") < export)

    def test_match_tone_reads_before_and_after_the_same_way(self):
        seen = []

        def stats(layer=None, region=None):
            seen.append((layer, json.dumps(region, sort_keys=True)))
            return dict({c: {"mean": 100.0, "std": 5.0} for c in ("red", "green", "blue")}, luminance=100.0)
        with mock.patch.object(ps_composite.G, "stats", stats), \
                mock.patch.object(ps_composite, "_run", lambda *a, **k: {"clipped": True}):
            ps_composite.match_tone("Hero")
        self.assertEqual(seen[0], seen[-1])


class GenerativeGateTest(unittest.TestCase):
    CAP = {"bounds": [0, 0, 100, 100], "size": [100, 100], "canvas": [400, 400], "mask_edit": "/m.png", "context": "/c.png",
           "input": "/i.png", "dir": "/d", "doc": {"id": 4, "name": "poster.psd"}, "max_px": None}
    DIFF = {"size": [100, 100], "a_size": [100, 100], "b_size": [100, 100], "aspect_ok": True,
            "inside": {"mean": 20.0, "max": 90}, "outside": {"mean": 5.0, "max": 1},
            "seam": {"bias": 2.0, "residual": 3.0}}

    def gate(self, fn, **kw):
        with mock.patch.object(ps_generative, "_diff_files", lambda *a, **k: dict(json.loads(json.dumps(self.DIFF)), **kw)), \
                mock.patch.object(ps_generative, "_captured_doc", lambda cap: 4), \
                mock.patch.object(ps_generative.IO, "export_region", lambda *a, **k: {"path": "/d/after.png"}):
            with mock.patch.object(ps_generative, "_run", lambda *a, **k: kw.get("seam", self.DIFF["seam"])):
                return fn()

    def test_check_fails_an_unmeasured_seam(self):
        def check(**kw):
            return self.gate(lambda: ps_generative.check(self.CAP, "/r.png"), **kw)
        self.assertTrue(check()["passed"])
        r = check(seam={"bias": None, "residual": None})
        self.assertEqual((r["seam_ok"], r["passed"]), (False, False))
        self.assertFalse(check(seam={"bias": 2.0, "residual": 17.2})["passed"])
        self.assertFalse(check(inside={"mean": 0.0, "max": 0})["passed"])

    def test_verify_never_passes_unmeasured_pixels(self):
        def verify(**kw):
            return self.gate(lambda: ps_generative.verify(self.CAP), **kw)
        self.assertTrue(verify()["passed"])
        self.assertEqual([verify(outside=None)[k] for k in ("untouched", "passed")], [None, False])
        self.assertFalse(verify(outside={"mean": 1.0, "max": 40})["passed"])

    def test_the_shell_reports_a_failed_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "capture.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.CAP, f)
            for args in (["check", path, "/r.png"], ["verify", path]):
                self.assertEqual(self.gate(lambda: quiet(ps_generative.main, args)), 0, args)
                bad = {"seam": {"bias": 40.0, "residual": 3.0}, "outside": {"mean": 9.0, "max": 40}}
                self.assertEqual(self.gate(lambda: quiet(ps_generative.main, args), **bad), 1, args)

    def test_a_take_lands_only_in_the_document_it_was_captured_from(self):
        def now(id_, name, others=()):
            doc = {"id": id_, "name": name, "size": [400, 400], "open": [[id_, name]] + [list(o) for o in others]}
            with mock.patch.object(ps_generative, "_doc", lambda: doc):
                return ps_generative._captured_doc(self.CAP)
        self.assertEqual(now(4, "poster v2.psd"), 4)          # renamed by a Save As
        for args in ((9, "other.psd"), (9, "poster.psd"), (9, "poster.psd", [(4, "poster.psd")])):   # never saved: a name is no proof
            with self.assertRaisesRegex(RuntimeError, "bring the captured document"):
                now(*args)
        cap = dict(self.CAP, doc={"id": 4, "name": "poster.psd", "path": "/a/poster.psd"})
        # Saved, closed and reopened, as after a restart.
        for path, ok in (("/a/poster.psd", True), ("/b/poster.psd", False), (None, False)):
            doc = {"id": 9, "name": "poster.psd", "path": path, "size": [400, 400], "open": [[9, "poster.psd"]]}
            with mock.patch.object(ps_generative, "_doc", lambda: doc):
                if ok:
                    self.assertEqual(ps_generative._captured_doc(cap), 9)
                else:
                    self.assertRaisesRegex(RuntimeError, "bring the captured document", ps_generative._captured_doc, cap)


if __name__ == "__main__":
    unittest.main()
