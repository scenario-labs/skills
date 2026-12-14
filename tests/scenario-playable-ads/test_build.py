import json
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import playable  # noqa: E402

BUILD = playable.SCRIPTS / "build.py"


@unittest.skipUnless(playable.HAS_FFMPEG, "ffmpeg is required")
class BuildAllNetworksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.project = playable.new_project(cls.tmp)
        cls.out = playable.build(cls.project, "--networks", "all").stdout
        cls.dist = cls.project / "dist"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def html(self, net):
        return (self.dist / net / "index.html").read_text(encoding="utf-8")

    def test_every_network_gets_its_file_and_its_name(self):
        for net in playable.NETWORKS:
            self.assertIn(f'window.NETWORK="{net}"', self.html(net), net)

    def test_every_asset_token_is_inlined(self):
        for net in playable.NETWORKS:
            html = self.html(net)
            self.assertNotIn("{{", html, net)
            self.assertNotIn("<!-- network:", html, net)
            self.assertIn("data:image/webp;base64,", html)
            self.assertIn("data:audio/mpeg;base64,", html)
            self.assertIn("data:font/woff2;base64,", html)

    def test_only_google_and_pangle_reference_one_external_file(self):
        for net in playable.NETWORKS:
            urls = re.findall(r'(?:src|href)=["\']((?:https?:)?//[^"\']+)', self.html(net))
            want = {"google": [playable.EXITAPI], "pangle": [playable.PANGLE_SDK]}.get(net, [])
            self.assertEqual(urls, want, net)

    def test_google_head_declares_the_orientation_from_intake(self):
        # the template's intake.json says "both": the runtime letterboxes the game in landscape
        self.assertIn('<meta name="ad.orientation" content="portrait,landscape">', self.html("google"))

    def test_every_file_carries_a_build_stamp_naming_its_network(self):
        for net in playable.NETWORKS:
            stamp = json.loads(re.search(r"window\.PA_BUILD=(\{.*?\});", self.html(net)).group(1))
            self.assertEqual(stamp["network"], net)
            self.assertEqual(stamp["game"], "GAME NAME")
            self.assertTrue(stamp["id"].endswith(f"-{net}"), stamp)

    def test_pangle_sdk_sits_in_body_before_the_game_code(self):
        html = self.html("pangle")
        sdk = html.index(playable.PANGLE_SDK)
        self.assertGreater(sdk, html.index("<body"))
        self.assertLess(sdk, html.index("window.GAME_CFG"))
        # the runtime's own window.PA, not the build stamp (window.PA_BUILD) in the head
        self.assertLess(sdk, re.search(r"window\.PA\b(?!_)", html).start())

    def test_zip_networks_hold_index_html_at_the_root(self):
        for net in playable.ZIPPED:
            with zipfile.ZipFile(self.dist / net / f"demo-{net}.zip") as z:
                self.assertIn("index.html", z.namelist(), net)
                self.assertEqual(z.read("index.html").decode("utf-8"), self.html(net))

    def test_pangle_zip_declares_portrait_only(self):
        with zipfile.ZipFile(self.dist / "pangle" / "demo-pangle.zip") as z:
            self.assertEqual(sorted(z.namelist()), ["config.json", "index.html"])
            self.assertEqual(json.loads(z.read("config.json")), {"playable_orientation": 1})

    def test_bundle_holds_one_file_per_network_without_the_preview(self):
        with zipfile.ZipFile(self.dist / "demo-networks.zip") as z:
            names = sorted(z.namelist())
        want = sorted(f"demo-{n}.zip" if n in playable.ZIPPED else f"demo-{n}.html" for n in playable.NETWORKS[:-1])
        self.assertEqual(names, want)

    def test_sizes_stay_under_every_cap(self):
        self.assertLess((self.dist / "meta" / "index.html").stat().st_size, 2 * 1024 * 1024)
        self.assertNotIn("OVER LIMIT", self.out)

    def test_hint_hand_falls_back_to_the_vector_hand(self):
        self.assertRegex(self.html("web"), r"""HAND = \{\s*src:\s*(""|'')""")


@unittest.skipUnless(playable.HAS_FFMPEG, "ffmpeg is required")
class BuildGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.base = playable.new_project(cls.tmp, "base")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def copy(self, name):
        project = Path(self.tmp) / name
        shutil.copytree(self.base, project)
        return project

    def edit(self, path, old, new):
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def refused(self, project, needle, *args):
        out = playable.build(project, *args, check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(needle, out.stdout + out.stderr)

    def test_refuses_emoji(self):
        p = self.copy("emoji")
        self.edit(p / "src" / "index.src.html", "<title>GAME NAME</title>", "<title>GAME NAME \U0001F525</title>")
        self.refused(p, "emoji in the source")

    def test_refuses_an_external_script(self):
        p = self.copy("external")
        self.edit(p / "src" / "index.src.html", "</head>", '<script src="https://cdn.example.com/lib.js"></script>\n</head>')
        self.refused(p, "external resource reference", "--networks", "meta")

    def test_refuses_network_calls_in_the_game_code(self):
        p = self.copy("fetch")
        (p / "src" / "game.js").write_text((p / "src" / "game.js").read_text() + "\nfetch('/config');\n")
        self.refused(p, "storage or network API")

    def test_allows_loader_code_in_a_vendored_bundle(self):
        p = self.copy("vendor")
        (p / "vendor").mkdir()
        (p / "vendor" / "lib.min.js").write_text("window.LIB={load:function(u){return fetch(u)}};\n")
        self.edit(p / "src" / "index.src.html", "<!-- include: src/game.js -->",
                  "<!-- include: vendor/lib.min.js -->\n<!-- include: src/game.js -->")
        out = playable.build(p, "--networks", "web")
        self.assertIn("third-party", out.stdout)

    def test_refuses_an_unknown_network(self):
        self.refused(self.copy("unknown"), "unknown network", "--networks", "meta,myspace")

    def test_flags_a_build_over_the_meta_html_cap(self):
        p = self.copy("big")
        (p / "assets" / "web" / "big.bin").write_bytes(os.urandom(1_700_000))  # about 2.3 MB as base64
        self.edit(p / "src" / "index.src.html", "</body>", "<script>window.BIG='{{big.bin}}';</script>\n</body>")
        out = playable.build(p, "--networks", "meta,applovin", check=False)
        self.assertEqual(out.returncode, 1)
        self.assertIn("HTML OVER LIMIT", out.stdout)
        self.assertNotIn("OVER LIMIT", out.stdout.split("applovin", 1)[1])  # 5 MB cap

    def test_refuses_art_without_a_source_unless_draft(self):
        p = self.copy("nosource")
        (p / "assets" / "raw" / ".placeholders.json").unlink()  # as if the art were real: only "from" is missing
        out = playable.run(BUILD, p, "--networks", "meta", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("REFUSED: art without a source", out.stdout)
        self.assertIn('bg.webp: no "from"', out.stdout)
        self.assertFalse((p / "dist" / "meta" / "index.html").exists())

    def test_the_local_preview_builds_without_sources(self):
        p = self.copy("preview")
        playable.run(BUILD, p, "--networks", "web")
        self.assertTrue((p / "dist" / "web" / "index.html").is_file())

    def test_every_build_also_writes_the_web_preview_qa_loads(self):
        p = self.copy("withweb")
        playable.build(p, "--networks", "meta")
        self.assertTrue((p / "dist" / "meta" / "index.html").is_file())
        self.assertTrue((p / "dist" / "web" / "index.html").is_file())

    def sourced(self, name):
        """A project whose images all name a source frame, still holding the template's placeholder files."""
        p = self.copy(name)
        (p / "analysis").mkdir()
        shutil.copy(p / "assets" / "web" / "piece.webp", p / "analysis" / "f_1.0.webp")
        manifest = json.loads((p / "assets" / "manifest.json").read_text(encoding="utf-8"))
        for entry in manifest["images"]:
            entry["from"] = "analysis/f_1.0.webp"
        (p / "assets" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        return p, manifest

    def test_refuses_an_unchanged_placeholder_even_with_a_source(self):
        p, _ = self.sourced("placeholder")
        out = playable.run(BUILD, p, "--networks", "meta", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("still the placeholder (assets/raw/plate.png)", out.stdout)
        self.assertIn("still the placeholder (assets/raw/pop.wav)", out.stdout)
        # a sound is generated or supplied, never cut from the recording: its refusal says so
        sound = next(line for line in out.stdout.splitlines() if "(assets/raw/pop.wav)" in line)
        self.assertNotIn("recording", sound)
        self.assertIn("generated or supplied sound", sound)

    def delivered(self, name, prepare=True):
        """A sourced project whose placeholder files were all replaced (any change to their bytes clears the mark),
        then prepared again, as the skill's steps do after new art lands."""
        p, manifest = self.sourced(name)
        for entry in manifest["images"] + manifest.get("sheets", []) + manifest["audio"]:
            with open(p / entry["src"], "ab") as f:
                f.write(b"\0")
        if prepare:
            playable.run(playable.SCRIPTS / "prep_assets.py", p)
        return p

    def test_art_with_a_source_frame_builds_for_delivery(self):
        p = self.delivered("sourced")
        playable.run(BUILD, p, "--networks", "meta")
        self.assertTrue((p / "dist" / "meta" / "index.html").is_file())

    def test_refuses_prepared_files_older_than_their_source(self):
        p = self.delivered("stale", prepare=False)  # new raw files, but assets/web still holds the placeholders
        out = playable.run(BUILD, p, "--networks", "meta", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("bg.webp: assets/web/bg.webp was not prepared from the current assets/raw/plate.png", out.stdout)
        self.assertIn("pop.mp3: assets/web/pop.mp3 was not prepared", out.stdout)

    def test_refuses_an_empty_or_folder_source_reference(self):
        p = self.delivered("emptyfrom")
        manifest = json.loads((p / "assets" / "manifest.json").read_text(encoding="utf-8"))
        manifest["images"][0]["from"] = [""]
        manifest["images"][1]["from"] = "analysis"
        (p / "assets" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        out = playable.run(BUILD, p, "--networks", "meta", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("\"from\" names files that are not in the project: ['']", out.stdout)
        self.assertIn("\"from\" names files that are not in the project: ['analysis']", out.stdout)

    def test_refuses_two_entries_writing_one_prepared_file(self):
        p = self.delivered("twoowners")
        manifest = json.loads((p / "assets" / "manifest.json").read_text(encoding="utf-8"))
        manifest["images"].append(dict(manifest["images"][0], src="analysis/f_1.0.webp"))
        (p / "assets" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        name = manifest["images"][0]["name"]
        out = playable.run(BUILD, p, "--networks", "meta", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(f"{name}.webp: 2 manifest entries write it", out.stdout)

    def test_refuses_an_image_and_a_sheet_with_one_name(self):
        p = self.copy("sameshape")
        manifest = json.loads((p / "assets" / "manifest.json").read_text(encoding="utf-8"))
        name = manifest["images"][0]["name"]
        manifest["sheets"] = [{"name": name, "src": "assets/raw/sheet.png", "grid": [3, 2], "rows": []}]
        (p / "assets" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        self.refused(p, "name both an image and a sheet", "--networks", "web")

    def test_a_script_closing_tag_in_project_text_stays_data(self):
        p = self.copy("scriptclose")
        (p / "intake").mkdir(exist_ok=True)
        (p / "intake" / "intake.json").write_text(json.dumps({"game_name": "a</script><b>x"}), encoding="utf-8")
        (p / "variants.json").write_text(json.dumps({"variants": [
            {"name": "v", "cfg": {"ctaLabel": "</script><script>alert(1)</script>"}}]}), encoding="utf-8")
        playable.build(p, "--networks", "web", "--variant", "v")
        html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("</script><b>", html)
        self.assertNotIn("<script>alert(1)", html)
        stamp = json.loads(re.search(r"window\.PA_BUILD=(\{.*?\});", html).group(1))
        self.assertEqual(stamp["game"], "a</script><b>x")

    def test_refuses_a_hand_image_with_no_recorded_source(self):
        p = self.delivered("handnosource")
        shutil.copy(p / "assets" / "web" / "piece.webp", p / "assets" / "web" / "hand.webp")
        out = playable.run(BUILD, p, "--networks", "meta", check=False)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("hand.webp: not in assets/manifest.json", out.stdout)

    def test_the_orientation_flag_overrides_intake(self):
        p = self.copy("orient")
        playable.build(p, "--networks", "google", "--orientation", "portrait")
        html = (p / "dist" / "google" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="ad.orientation" content="portrait">', html)

    def test_a_variant_puts_its_config_and_name_in_the_page(self):
        p = self.copy("variant")
        (p / "variants.json").write_text(json.dumps({"variants": [
            {"name": "fasthook", "cfg": {"ctaLabel": "TRY IT"}}]}), encoding="utf-8")
        playable.build(p, "--networks", "web", "--variant", "fasthook")
        html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        stamp = json.loads(re.search(r"window\.PA_BUILD=(\{.*?\});", html).group(1))
        self.assertEqual(stamp["variant"], "fasthook")
        self.assertIn('window.PA_VARIANT={"name":"fasthook","cfg":{"ctaLabel":"TRY IT"}};', html)

    def test_the_build_id_changes_with_the_variant_config(self):
        p = self.copy("variantid")
        ids = []
        for label in ("TRY IT", "PLAY NOW"):
            (p / "variants.json").write_text(json.dumps({"variants": [
                {"name": "fasthook", "cfg": {"ctaLabel": label}}]}), encoding="utf-8")
            playable.build(p, "--networks", "web", "--variant", "fasthook")
            html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
            ids.append(json.loads(re.search(r"window\.PA_BUILD=(\{.*?\});", html).group(1))["id"])
        self.assertNotEqual(ids[0], ids[1])

    def test_refuses_an_unknown_variant(self):
        p = self.copy("novariant")
        (p / "variants.json").write_text(json.dumps({"variants": [{"name": "a"}]}), encoding="utf-8")
        self.refused(p, "unknown variant b", "--networks", "web", "--variant", "b")

    def test_pack_places_its_loader_without_a_body_end_tag(self):
        p = self.copy("packnobody")
        self.edit(p / "src" / "index.src.html", "</body>", "")
        playable.build(p, "--networks", "web", "--pack")
        packed = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<script type="text/pa-packed" id="pa-packed">', packed)
        self.assertIn("DecompressionStream", packed)

    def test_pack_refuses_an_inline_script_after_an_include(self):
        p = self.copy("packorder")
        self.edit(p / "src" / "index.src.html", "<!-- include: src/game.js -->",
                  "<!-- include: src/game.js -->\n<script>window.AFTER = PA.cfg;</script>")
        self.refused(p, "--pack runs the included scripts last", "--networks", "web", "--pack")
        playable.build(p, "--networks", "web")  # unpacked, the order holds and the page builds

    def test_pack_moves_the_included_scripts_into_one_deflated_blob(self):
        p = self.copy("packed")
        playable.build(p, "--networks", "web")
        plain = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        playable.build(p, "--networks", "web", "--pack")
        packed = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<script type="text/pa-packed" id="pa-packed">', packed)
        self.assertNotIn("PA.boot(", packed)  # the game code is inside the blob
        self.assertIn("window.GAME_CFG", packed)  # the page config stays readable
        self.assertLess(len(packed), len(plain))

    def test_a_broken_intake_file_is_reported_and_the_build_goes_on(self):
        p = self.copy("badintake")
        (p / "intake" / "intake.json").write_text('{"game_name": "X",', encoding="utf-8")
        out = playable.build(p, "--networks", "web")
        self.assertIn("WARNING: intake/intake.json is not valid JSON", out.stdout)
        html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        stamp = json.loads(re.search(r"window\.PA_BUILD=(\{.*?\});", html).group(1))
        self.assertEqual(stamp["game"], "badintake")

    def test_a_variant_cannot_reach_object_prototypes(self):
        p = self.copy("proto")
        (p / "variants.json").write_text(
            '{"variants": [{"name": "bad", "cfg": {"__proto__": {"polluted": 1}, "ctaLabel": "OK"}}]}',
            encoding="utf-8")
        playable.build(p, "--networks", "web", "--variant", "bad")
        html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn("if(k==='__proto__'||k==='constructor'||k==='prototype')return;", html)

    def test_a_cell_s_asset_tokens_are_inlined_like_the_page_s(self):
        p = self.copy("celltoken")
        (p / "variants.json").write_text(json.dumps({"variants": [
            {"name": "ar", "cfg": {"fallbackFonts": [{"family": "HudArabic", "data": "{{font.woff2}}"}]}}]}),
            encoding="utf-8")
        playable.build(p, "--networks", "web", "--variant", "ar")
        html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("{{font.woff2}}", html)
        cell = json.loads(re.search(r"window\.PA_VARIANT=(\{.*?\});", html).group(1))
        self.assertTrue(cell["cfg"]["fallbackFonts"][0]["data"].startswith("data:font/woff2;base64,"))

    def test_refuses_a_cell_token_with_no_asset(self):
        p = self.copy("celltokenmissing")
        (p / "variants.json").write_text(json.dumps({"variants": [
            {"name": "ar", "cfg": {"fallbackFonts": [{"family": "HudArabic", "data": "{{arabic.woff2}}"}]}}]}),
            encoding="utf-8")
        self.refused(p, "arabic.woff2", "--networks", "web", "--variant", "ar")

    def test_a_project_hand_image_is_inlined(self):
        p = self.copy("hand")
        shutil.copy(p / "assets" / "web" / "piece.webp", p / "assets" / "web" / "hand.webp")
        playable.build(p, "--networks", "web")
        html = (p / "dist" / "web" / "index.html").read_text(encoding="utf-8")
        self.assertRegex(html, r"""HAND = \{\s*src:\s*["']data:image/webp;base64,""")


if __name__ == "__main__":
    unittest.main()
