"""Inline the runtime, game code and every {{asset}} into one self-contained playable per network.

Usage: python3 build.py <project_dir> [--networks meta,google,web | all] [--bundle] [--draft]
                        [--variant NAME] [--pack] [--applovin-analytics]

Reads <project_dir>/src/index.src.html:
  <!-- include: path -->   replaced by a <script> with that file (path relative to project_dir); a .json file
                           (a genre preset's config.json) becomes window.PRESET_CONFIG = {...}
  <!-- network:head -->    replaced by the network's head tags
  {{name.ext}}            replaced by a data URI of assets/web/name.ext
Writes dist/<network>/index.html for every network and for "web", the preview qa.py loads, plus the package each network takes (see NETWORKS):
  dist/google/<project>-google.zip, dist/meta/<project>-meta.zip, dist/liftoff/<project>-liftoff.zip,
  dist/pangle/<project>-pangle.zip (index.html + config.json). --bundle (or --networks all) also writes
  dist/<project>-networks.zip with one deliverable per network, named <project>-<network>.html|zip.
Refuses external references (two allowed exceptions, Google's exitapi.js and the TikTok/Pangle playable SDK),
emoji in the source, builds over a network's size limit, and fetch/XHR/storage calls in the game's own code.
The per-network contract, and what is still unconfirmed, is in the skill's references/networks.md.

Third-party bundles (an include whose path ends in .min.js or sits under vendor/, such as a tree-shaken
three.js) are not scanned for fetch/XHR/storage: libraries carry unused loader code. The hard guard is
still zero network requests at run time (qa.py zero_network_requests) and no external src/href here.

v4 additions:
  every file carries a build stamp, window.PA_BUILD = {id, skill, game, variant, network, date}, so a live ad
  traces back to its build and notes.md (the runtime adds it to every analytics event);
  (v7.3: a variant with "skin": NAME also takes skins/NAME/skin.json's cfg)
  --variant NAME reads variants.json: its "cfg" overrides merge into window.GAME_CFG at
  boot (window.PA_VARIANT) and its "preset" overrides merge into config.json before it is inlined;
  --pack deflates every included script (runtime, game, vendor such as three.js) into one base64 blob unpacked by
  DecompressionStream at load: a 3D build saves most of its library size (media is already compressed and is not
  packed); needs iOS 16.4+ / Chrome 80+, so it is opt-in;
  --applovin-analytics adds AppLovin's ALPlayableAnalytics script to the applovin file (the one extra external
  file that network hosts), so the runtime's AppLovin analytics sink has something to call;
  two more targets: ironsource (DAPI: dapi.openStoreUrl, ready / viewableChange) and chartboost (MRAID 2.0).

{{hand.webp}} (the hint hand) is optional: without assets/web/hand.webp the runtime draws an arrow pointer.

Recording first: a network build (anything but web alone) ships only art with a source. Every image it inlines must
have a manifest entry with "from": the recording frame(s) or client file(s) it was made from, all present in the
project; no image or sound may still be an unchanged placeholder (assets/raw/.placeholders.json); and every
prepared file must be the one prep_assets.py wrote from its current source (assets/web/.sources.json). --draft skips
this for test builds, which must never be delivered.
"""
import argparse
import base64
import datetime
import hashlib
import json
import re
import sys
import zipfile
import zlib
from pathlib import Path

SKILL_VERSION = "7.5.0"

MIME = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".mp3": "audio/mpeg",
        ".woff2": "font/woff2", ".glb": "model/gltf-binary", ".bin": "application/octet-stream",
        ".json": "application/json"}
FORBIDDEN = re.compile(r"localStorage|sessionStorage|XMLHttpRequest|fetch\(")
EXITAPI = "https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js"
PANGLE_SDK = "https://sf16-muse-va.ibytedtos.com/obj/union-fe-nc-i18n/playable/sdk/playable-sdk.js"
# the script AppLovin's own playable templates load for ALPlayableAnalytics.trackEvent (seen in the teardown)
AL_ANALYTICS = "https://artifacts.applovin.com/assets/analytics/ALPlayableAnalytics-1.0.0.js"
MB = 1024 * 1024


def net_tag(name):
    return f'<script>window.NETWORK="{name}";</script>'


# Per network: head tags, body tags, the package the network takes, its size cap, the one external file it may load.
#   head:    replaces <!-- network:head -->
#   body:    goes right before the first <script> in <body>, ahead of the game's own JS
#   package: "html" = dist/<net>/index.html is the deliverable; "zip" = <project>-<net>.zip with index.html at its root
#   extra:   files that go in the ZIP next to index.html
#   html_cap applies to the HTML file, cap to the deliverable (the ZIP when there is one)
# Sources and the unconfirmed items: the skill's references/networks.md.
NETWORKS = {
    # Meta: single HTML up to 2 MB, or a ZIP up to 5 MB whose index.html is also capped at 2 MB
    "meta":      {"head": net_tag("meta"), "package": "zip", "html_cap": 2 * MB, "cap": 5 * MB, "external": None},
    # Google App campaigns: ZIP up to 5 MB; orientation meta, exitapi.js and ExitApi.exit() for the CTA
    "google":    {"head": ('<meta name="ad.orientation" content="__ORIENT__">\n'
                           f'<script src="{EXITAPI}"></script>\n' + net_tag("google")),
                  "package": "zip", "html_cap": None, "cap": 5 * MB, "external": EXITAPI},
    # MRAID containers inject window.mraid; the runtime waits for ready and for viewable
    "applovin":  {"head": net_tag("applovin"), "package": "html", "html_cap": 5 * MB, "cap": 5 * MB, "external": None},
    "unity":     {"head": net_tag("unity"), "package": "html", "html_cap": 5 * MB, "cap": 5 * MB, "external": None},
    "mraid":     {"head": net_tag("mraid"), "package": "html", "html_cap": 5 * MB, "cap": 5 * MB, "external": None},
    # Moloco: FbPlayableAd.onCTAClick() rather than MRAID
    "moloco":    {"head": net_tag("moloco"), "package": "html", "html_cap": 5 * MB, "cap": 5 * MB, "external": None},
    # Mintegral: single HTML; lifecycle gameReady, gameStart, gameEnd, gameRetry, gameClose, install
    "mintegral": {"head": net_tag("mintegral"), "package": "html", "html_cap": 5 * MB, "cap": 5 * MB, "external": None},
    # Liftoff: parent.postMessage('download'); its MRAID buyers take the "mraid" file
    "liftoff":   {"head": net_tag("liftoff"), "package": "zip", "html_cap": 5 * MB, "cap": 5 * MB, "external": None},
    # TikTok / Pangle: playable SDK at the end of body before the game's JS, config.json orientation (1 = portrait only)
    "pangle":    {"head": net_tag("pangle"), "body": f'<script src="{PANGLE_SDK}"></script>',
                  "package": "zip", "html_cap": 5 * MB, "cap": 5 * MB, "external": PANGLE_SDK,
                  "extra": {"config.json": json.dumps({"playable_orientation": 1})}},
    # v4. ironSource / Unity LevelPlay DAPI: dapi.openStoreUrl(); cap from ironSource's MRAID guideline (4 MB,
    # references/networks.md); not yet run in ironSource's own preview tool
    "ironsource": {"head": net_tag("ironsource"), "package": "html", "html_cap": 4 * MB, "cap": 4 * MB, "external": None},
    # v4. Chartboost serves playables through MRAID 2.0: the MRAID contract; cap unconfirmed, 5 MB assumed
    "chartboost": {"head": net_tag("chartboost"), "package": "html", "html_cap": 5 * MB, "cap": 5 * MB, "external": None},
    "web":       {"head": net_tag("web"), "package": "html", "html_cap": None, "cap": None, "external": None},
}
ALL = list(NETWORKS)

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--networks", default="meta,google", help="comma list, or 'all'")
ap.add_argument("--bundle", action="store_true", help="also write dist/<project>-networks.zip")
ap.add_argument("--draft", action="store_true", help="test build: allow placeholders and art with no recorded source")
ap.add_argument("--variant", default=None, help="a variant name from variants.json")
ap.add_argument("--pack", action="store_true", help="deflate every included script into one blob (3D builds)")
ap.add_argument("--orientation", choices=["portrait", "landscape", "both"], default=None,
                help="v6: what the ad declares where a network asks (Google's ad.orientation); default: intake.json "
                     "\"orientation\", else both, since the runtime letterboxes every game in landscape")
ap.add_argument("--applovin-analytics", action="store_true", help="load ALPlayableAnalytics in the applovin file")
args = ap.parse_args()
nets = ALL if args.networks == "all" else args.networks.split(",")
if "web" not in nets:
    nets.append("web")  # the local preview qa.py loads: a bare build once left dist/web missing
unknown = [n for n in nets if n not in NETWORKS]
assert not unknown, f"unknown network(s) {unknown}; known: {', '.join(ALL)}"
root = Path(args.project).resolve()
src = (root / "src" / "index.src.html").read_text(encoding="utf-8")

# v4 variant: variants.json {"variants": [{"name", "cfg": {...}, "preset": {...}, "lang": "fr"?}]}
VARIANT = {"name": "base", "cfg": {}, "preset": {}}
if args.variant:
    vfile = root / "variants.json"
    assert vfile.exists(), "--variant needs variants.json in the project"
    vs = {v["name"]: v for v in json.loads(vfile.read_text())["variants"]}
    assert args.variant in vs, f"unknown variant {args.variant}; variants.json has {', '.join(vs)}"
    VARIANT = dict(vs[args.variant])
    VARIANT.setdefault("cfg", {})
    VARIANT.setdefault("preset", {})
    if VARIANT.get("skin"):
        # v7.3 variation build: the skin's cfg (palette, ambient, strings) comes first,
        # the cell's own cfg on top. The skin's art is in this cell's assets/, prepared by variants.py.
        sfile = root / "skins" / VARIANT["skin"] / "skin.json"
        assert sfile.exists(), f"variant {args.variant}: no skins/{VARIANT['skin']}/skin.json"
        skin = json.loads(sfile.read_text())
        mark = root / "assets" / ".skin"
        has_art = (sfile.parent / "raw").is_dir() or skin.get("manifest")
        assert not has_art or (mark.exists() and mark.read_text().strip() == VARIANT["skin"]), \
            f"skin {VARIANT['skin']} has its own art: build this cell with variants.py, which prepares its assets"
        merged = json.loads(json.dumps(skin.get("cfg") or {}))
        for k, v in VARIANT["cfg"].items():
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged[k] = {**merged[k], **v}
            else:
                merged[k] = v
        VARIANT["cfg"] = merged
    if VARIANT.get("lang"):
        VARIANT["cfg"] = dict(VARIANT["cfg"], lang=VARIANT["lang"])


def deep_merge(base, over):
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            deep_merge(base[k], v)
        else:
            base[k] = v
    return base


OWN, VENDOR = [], []


def third_party(path):
    return path.endswith(".min.js") or path.startswith("vendor/") or "/vendor/" in path


def include(m):
    path = m.group(1).strip()
    if path == "assets/web/sheets.js" and not (root / path).exists():
        return ""  # written by prep_assets.py; a project with no sprite sheets may not have run it
    code = (root / path).read_text(encoding="utf-8")
    if path.endswith(".json"):
        # a genre preset's level config (assets/presets/): window.PRESET_CONFIG; its {{asset}} tokens are inlined below
        # (v4: a variant's "preset" overrides merge in first)
        conf = deep_merge(json.loads(code), VARIANT.get("preset"))
        code = "window.PRESET_CONFIG = " + json.dumps(conf, separators=(",", ":")) + ";"
    (VENDOR if third_party(path) else OWN).append((path, code))
    assert "</script" not in code.lower(), f"{m.group(1)} contains </script"
    return f"<script>\n/*pa-include*/\n{code}\n</script>"


OPTIONAL = {"hand.webp"}  # the runtime draws an arrow pointer without it
INLINED = []  # every asset file inlined, for the source check


def inline(m):
    path = root / "assets" / "web" / m.group(1)
    if not path.exists() and m.group(1) in OPTIONAL:
        return ""
    INLINED.append(m.group(1))
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{MIME[path.suffix]};base64,{data}"


html = re.sub(r"<!--\s*include:\s*(.+?)\s*-->", include, src)
# a network's body tags go right before the first script in <body>, ahead of the game's own JS
BODY_MARK = "<!-- network:body -->"
first_script = html.find("<script", max(html.find("<body"), 0))
assert html.find("<body") >= 0 and first_script >= 0, "template needs a <body> holding the game's scripts"
html = html[:first_script] + BODY_MARK + "\n" + html[first_script:]
# no emoji anywhere in the ad: check the code before assets are inlined
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️⬀-⯿]")
bad = sorted(set(EMOJI.findall(html)))
assert not bad, f"emoji in the source: {bad}"
# the game's own code (and the page) must never call the network or storage
for path, code in [("src/index.src.html", src)] + OWN:
    hit = FORBIDDEN.search(code)
    assert not hit, f"{path}: storage or network API in the game's code: {hit.group(0)}"
for path, code in VENDOR:
    if FORBIDDEN.search(code):
        print(f"note: {path} (third-party) contains fetch/XHR/storage code; QA must still see zero requests")
html = re.sub(r"\{\{([\w.-]+)\}\}", inline, html)
assert "{{" not in html, "unresolved asset token"
# a cell's cfg (a fallback font, a skin's image) carries the same tokens: inline them here, before the source check
for tok in sorted(set(re.findall(r"\{\{([\w.-]+)\}\}", json.dumps(VARIANT["cfg"])))):
    assert (root / "assets" / "web" / tok).exists() or tok in OPTIONAL, \
        f"variant {VARIANT['name']}: cfg names {{{{{tok}}}}}, but assets/web/{tok} does not exist"
VARIANT["cfg"] = json.loads(re.sub(r"\{\{([\w.-]+)\}\}", inline, json.dumps(VARIANT["cfg"])))


def pack_scripts(page):
    """v4 --pack: every <script>...</script> from an include goes into one deflated, base64 blob, unpacked in order
    by DecompressionStream; the inline GAME_CFG script and the network's head tags stay as they are."""
    own = re.findall(r"<script>\n/\*pa-include\*/\n(.*?)\n</script>", page, flags=re.S)
    if not own:
        return page, 0
    # the packed scripts run last, after the page has loaded: an inline script below the first include (one that
    # uses an included library) would run before it. GAME_CFG and the network's tags sit above the includes.
    after = re.sub(r"<script>\n/\*pa-include\*/\n.*?\n</script>", "", page[page.find("<script>\n/*pa-include*/"):],
                   flags=re.S)
    assert "<script" not in after.lower(), \
        "--pack runs the included scripts last: move every inline <script> above the first include, or build without --pack"
    joined = "\n;\n".join(own)
    page = re.sub(r"<script>\n/\*pa-include\*/\n.*?\n</script>", "", page, flags=re.S)
    z = base64.b64encode(zlib.compress(joined.encode("utf-8"), 9)).decode("ascii")
    loader = ('<script type="text/pa-packed" id="pa-packed">' + z + '</script>\n<script>\n(function () {\n'
              '  var b = atob(document.getElementById("pa-packed").textContent), a = new Uint8Array(b.length);\n'
              '  for (var i = 0; i < b.length; i++) a[i] = b.charCodeAt(i);\n'
              '  if (!window.DecompressionStream) { console.error("packed build needs DecompressionStream"); return; }\n'
              '  new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream("deflate"))).text()\n'
              '    .then(function (code) { var s = document.createElement("script"); s.text = code;'
              ' document.body.appendChild(s); });\n})();\n</script>')
    # before </body>, else before </html>, else at the end (both tags are optional in HTML): a page whose loader
    # found no place would ship with its scripts removed and nothing to run them
    tag = next((t for t in ("</body>", "</html>") if t in page), None)
    page = page.replace(tag, loader + "\n" + tag, 1) if tag else page + "\n" + loader
    return page, len(joined) - len(z)


packed_saving = 0
if args.pack:
    html, packed_saving = pack_scripts(html)


MAN_P = root / "assets" / "manifest.json"
MAN = json.loads(MAN_P.read_text(encoding="utf-8")) if MAN_P.exists() else {}
# PA.img holds one bitmap per name: a still image and a sheet named alike would hand the actor the wrong art
_clash = sorted({e["name"] for e in MAN.get("images", [])} & {e["name"] for e in MAN.get("sheets", [])})
assert not _clash, f"assets/manifest.json: {_clash} name both an image and a sheet; give each its own name"


def prepared_name(kind, e):
    """The file prep_assets.py writes in assets/web for one manifest entry."""
    ext = e.get("format", "webp") if kind == "images" else "webp" if kind == "sheets" else "mp3"
    return f"{e['name']}.{ext}"


def source_check():
    """Every inlined image has a recorded source ("from") that exists; nothing inlined is an unchanged placeholder
    or a prepared file older than its source."""
    import hashlib
    sha = lambda p: hashlib.sha1(p.read_bytes()).hexdigest()  # noqa: E731
    # each prepared file belongs to the entries that write it, matched on the exact file name
    owners = {}
    for kind in ("images", "sheets", "audio"):
        for e in MAN.get(kind, []):
            owners.setdefault(prepared_name(kind, e), []).append(e)
    mark_p = root / "assets" / "raw" / ".placeholders.json"
    marks = json.loads(mark_p.read_text()) if mark_p.exists() else {}
    stamp_p = root / "assets" / "web" / ".sources.json"
    stamps = json.loads(stamp_p.read_text(encoding="utf-8")) if stamp_p.exists() else {}
    errs = []
    for f in sorted(set(INLINED)):
        ext = f.rsplit(".", 1)[1]
        if ext in ("woff2", "ttf", "glb", "bin", "json"):  # an optional image is only here when it exists
            continue
        own = owners.get(f, [])
        if len(own) > 1:
            errs.append(f"{f}: {len(own)} manifest entries write it ({', '.join(e['src'] for e in own)}); rename one")
            continue
        e = own[0] if own else None
        if not e:
            errs.append(f"{f}: not in assets/manifest.json, so it has no recorded source")
            continue
        src, st = root / e.get("src", ""), stamps.get(f) or {}
        if not (src.is_file() and st.get("src") == e.get("src") and st.get("raw") == sha(src)
                and st.get("out") == sha(root / "assets" / "web" / f)):
            errs.append(f"{f}: assets/web/{f} was not prepared from the current {e.get('src')}; run prep_assets.py")
            continue
        if marks.get(e["src"]) == st["raw"]:
            fix = ("replace it with a generated or supplied sound, or drop its entry" if ext == "mp3"
                   else "make it from the recording")
            errs.append(f"{f}: still the placeholder ({e['src']}); {fix}")
            continue
        if ext == "mp3":
            continue  # sounds are generated to match, not cut from frames
        refs = e.get("from")
        refs = [refs] if isinstance(refs, str) else refs or []
        # "" or "." would name the project folder itself: each entry must be a file
        missing = [r for r in refs if not (isinstance(r, str) and r.strip() and (root / r).is_file())]
        if not refs:
            errs.append(f"{f}: no \"from\" in its manifest entry: name the recording frame(s) or client file it was made from."
                        " If no frame shows it, the game does not have it: take it out of the level (config) instead")
        elif missing:
            errs.append(f"{f}: \"from\" names files that are not in the project: {missing}")
    return errs


if not args.draft and any(n != "web" for n in nets):
    errs = source_check()
    if errs:
        print("REFUSED: art without a source in the recording (a test build takes --draft; never deliver one)")
        for e in errs:
            print("  " + e)
        sys.exit(1)
assert "<!-- network:head -->" in html, "template needs a <!-- network:head --> marker"

ok = True
deliverables = {}  # network -> path of the file a network takes
game_name = root.name
_intake = root / "intake" / "intake.json"
orientation = args.orientation
if _intake.exists():
    try:
        _in = json.loads(_intake.read_text())
        game_name = _in.get("game_name") or game_name
        orientation = orientation or _in.get("orientation")
    except ValueError as e:
        # the build goes on with the folder's name and the default orientation; say so, or a typo in intake.json
        # ships a wrong game name in every build stamp
        print(f"WARNING: intake/intake.json is not valid JSON ({e}); using the game name \"{game_name}\" "
              "and the default orientation")
# v6: Google's ad.orientation took "portrait" for every build in v3 to v5, so a playable that works in landscape was
# served portrait-only there. Google accepts "portrait", "landscape" or "portrait,landscape".
orientation = orientation or "both"
ORIENT_VALUE = {"portrait": "portrait", "landscape": "landscape", "both": "portrait,landscape"}[orientation]
VARIANT_SETTER = (
    "(function(){var v,o=window.PA_VARIANT.cfg;function m(b,x){Object.keys(x||{}).forEach(function(k){if(k==='__proto__'||k==='constructor'||k==='prototype')return;var y=x[k];"
    "if(y&&typeof y==='object'&&!Array.isArray(y)&&b[k]&&typeof b[k]==='object')m(b[k],y);else b[k]=y;});}"
    "Object.defineProperty(window,'GAME_CFG',{configurable:true,get:function(){return v;},set:function(c){"
    "if(c&&typeof c==='object'&&!c.__paVariant){m(c,o);Object.defineProperty(c,'__paVariant',{value:true});}v=c;}});})();"
)
build_day = datetime.date.today().isoformat()


def script_json(obj, **kw):
    """JSON safe inside an inline <script>: a "</script>" in a game name or a variant string stays data."""
    return json.dumps(obj, **kw).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


# the id covers everything that changes the delivered page: the shared html, the variant's config and skin, the
# orientation and the optional AppLovin analytics script (the network is appended to it below)
content_id = hashlib.sha1((html + json.dumps({"variant": VARIANT, "orientation": ORIENT_VALUE,
                                              "al": bool(args.applovin_analytics)}, sort_keys=True))
                          .encode("utf-8")).hexdigest()[:10]
if packed_saving:
    print(f"pack      scripts deflated: {packed_saving / 1024:.0f} KB saved before base64 of media")
for net in nets:
    spec = NETWORKS[net]
    stamp = {"id": f"{content_id}-{VARIANT['name']}-{net}", "skill": SKILL_VERSION, "game": game_name,
             "variant": VARIANT["name"], "network": net, "date": build_day}
    if VARIANT.get("skin"):
        stamp["skin"] = VARIANT["skin"]
    head = spec["head"].replace("__ORIENT__", ORIENT_VALUE) + "\n<script>window.PA_BUILD=" + script_json(stamp) + ";"
    if VARIANT.get("cfg"):
        head += "window.PA_VARIANT=" + script_json({"name": VARIANT["name"], "cfg": VARIANT["cfg"]},
                                                   separators=(",", ":")) + ";"
        # v5: merge the variant the moment the page assigns window.GAME_CFG, before any game code can read it
        # (v4 merged inside PA.boot, so a game that read its hook settings at load showed the control's hook)
        head += VARIANT_SETTER
    head += "</script>"
    allowed = {spec["external"]}
    if net == "applovin" and args.applovin_analytics:
        head += f'\n<script src="{AL_ANALYTICS}"></script>'
        allowed.add(AL_ANALYTICS)
    out_html = html.replace("<!-- network:head -->", head).replace(BODY_MARK, spec.get("body", ""))
    # a playable must not load anything from the network (each network's own SDK file is the one exception)
    external = [u for u in re.findall(r'(?:src|href)=["\']((?:https?:)?//[^"\']+)', out_html) if u not in allowed]
    assert not external, f"{net}: external resource reference: {external}"
    d = root / "dist" / net
    d.mkdir(parents=True, exist_ok=True)
    out = d / "index.html"
    out.write_text(out_html, encoding="utf-8")
    size = out.stat().st_size
    msg = f"{net:9s} {out.relative_to(root)}  {size / 1024:.0f} KB"
    if spec["html_cap"] and size > spec["html_cap"]:
        msg += f"  HTML OVER LIMIT ({spec['html_cap'] // 1024} KB)"
        ok = False
    deliverable = out
    if spec["package"] == "zip":
        z = d / f"{root.name}-{net}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(out, "index.html")
            for name, body in spec.get("extra", {}).items():
                zf.writestr(name, body)
        deliverable = z
        msg += f"  zip {z.name} {z.stat().st_size / 1024:.0f} KB"
    for name, body in spec.get("extra", {}).items():
        (d / name).write_text(body, encoding="utf-8")  # also beside index.html so the folder mirrors the zip
    dsize = deliverable.stat().st_size
    if spec["cap"] and dsize > spec["cap"]:
        msg += f"  OVER LIMIT ({spec['cap'] // 1024} KB)"
        ok = False
    deliverables[net] = deliverable
    print(msg)

if args.bundle or args.networks == "all":
    b = root / "dist" / f"{root.name}-networks.zip"
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as zf:
        for net, f in deliverables.items():
            if net != "web":  # "web" is the local preview, not something a network takes
                zf.write(f, f"{root.name}-{net}{f.suffix}")
    n_files = sum(1 for n in deliverables if n != "web")
    print(f"bundle    {b.relative_to(root)}  {b.stat().st_size / 1024:.0f} KB  ({n_files} files)")
sys.exit(0 if ok else 1)
