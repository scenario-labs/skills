"""Playwright QA for a built playable.

Usage: python3 qa.py <project_dir> [--speed 2]
                    [--only hook,idle,touch_idle,active,fail,hold,replay,cta,gate,lang,shots]  (the default: all)

Needs <project_dir>/qa_bot.py with:
  def active(snap, t) -> action      # a good player
  def fail(snap, t) -> action        # a player who loses (optional)
  def hold(snap, t) -> action        # a player who holds one position from the first touch (optional)
  STORYBOARD = [(name, trigger)]     # active run; trigger: {"time": s} | {"snap": fn} |
                                     #   {"event": n, "nth": k, "delay": s, "data": {key: value | {">=": v}}}
                                     # v5: add "best": fn(snap) -> score and "window": s (default 1.5) to keep
                                     #   the frame with the highest score in that window after the trigger
                                     #   (the payoff at its biggest, not the instant it fires); "min": the score
                                     #   it must beat, checked as story_<name>_payoff_on_screen
                                     # v7: "payoff": key scores the beat on qa().payoffs[key] (and its box on
                                     #   qa().payoffRects[key]) when no "best" is given: one score per beat, so
                                     #   a hero beat cannot pass on a crowd that is bigger on screen
  STORYBOARD_IDLE = [(name, trigger)]  # optional: frames from the untouched run (near-fail ending)
  COMPARE = {storyboard_name: real_frame_path}   # paths relative to project_dir (optional)
  CTA_WAIT = "endcard"               # event after which the end-card CTA is clicked
  ACTIVE_LENGTH = (33, 52)           # optional: allowed end-card time of the active run, in seconds
  PLAY_TAP = (0.5, 0.55)             # v7, optional: a viewport fraction where one tap is a real move (CTA test)
Bots may read any field of the snapshot (game state such as vy, rest or ground, not only tap targets).
Actions: {"move": (dx, dy)} joystick-style drag from a fixed origin, in units of 70 px x scale (1 = one
         stick radius, more reaches further; 0 = hold still),
         {"click": (x, y)} client coords, {"tap_rel": (fx, fy)} fraction of the viewport,
         {"drag": ((x1, y1), (x2, y2))} press, move in steps, release (client coords),
         {"path": [(x1, y1), (x2, y2), ...]} v4: press, pass through every point in steps, release (a word wheel,
         a drawn line), client coords,
         None = no input (lift the finger).
The game exposes window.__qa() (snapshot with client-coordinate targets) and window.__events.

Checks: the untouched hook moves within 1.5 s and stays silent, the idle run and a touch-once-then-idle
run reach the end card (untouched: nothing plays, qa().progress stays 0, end card by 15 s; a started round's line
holds at most 1.5 s), Replay restarts the game, the active run wins in 33-52 s, the fail run loses (within a quarter
of the goal when the result reports score and goal), the hold run wins (when qa_bot.hold is defined), both the in-play pill
(PA.pillRect) and the end-card CTA call the network API, zero network
requests, no console errors, file sizes under each network's limit. Writes qa/report.json and qa/*.png.
A partial run (--only) writes qa/report_<only>.json and leaves the full report.json alone.

Every network that was built (dist/<net>/index.html) gets its own fake container (FAKES_BY_NET): FbPlayableAd
(meta, moloco), ExitApi (google), mraid with a delayed ready and viewable (applovin, unity, mraid), Mintegral's
gameReady / gameStart / install / gameEnd / gameRetry, Liftoff's postMessage, the playable SDK's openAppStore (pangle).
  cta    the pill and the end-card button call that network's CTA API (API map below); on FIRST_TAP_NO_STORE
         the viewer's first tap must not; with a pill and cfg.ctaPolicy.storeOpenCap 1, the end card must open
         nothing after the pill did, then open the store on a fresh page; mintegral also checks
         gameReady at load, gameEnd at the end card and gameRetry on Replay; liftoff checks 'complete' at the end card
  gate   (GATED below) nothing runs before the container says viewable, it runs after,
         it pauses when the container hides the ad and resumes when it shows it again
  size / package   each built network's deliverable is under its cap; zip networks have index.html at the root
         (pangle also a config.json with playable_orientation)
v4 checks: every built file carries a build stamp (PA.build) naming its network; the analytics funnel fires each
step once (load, viewable, first_touch, win, endcard on the active run, and midway when the round outlasts
cfg.analytics.midwayAt; near_fail on the fail run;
idle_timeout with no first_touch on the untouched run; cta with its source on the CTA runs; Meta's logGameLoad);
no run emits missingString; with cfg.strings, each language loads and renders (qa/lang_<code>.png,
qa/lang_<code>_end.png, and qa/lang_<code>_{active,fail}_end.png); ironsource
(fake DAPI) and chartboost (fake MRAID) get the same cta and gate checks as the MRAID targets.
v7 checks: on those strict targets the pill also waits for one real move (cta_<net>_pill_waits_for_first_move);
no text runs past the screen edge in play, on the end card or in any language (text_inside_view_*); a game that
reports several payoffs (qa().payoffs) scores each "best" beat on its own one (story_beats_score_own_payoff).
A fake container proves the wiring, not the network's own validator: test in each network's preview tool.
Needs Playwright for Python with a Chromium build installed (python3 -m playwright install chromium).
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--speed", type=float, default=2)
ap.add_argument("--only", default="hook,idle,touch_idle,active,fail,hold,replay,cta,gate,lang,shots")
ap.add_argument("--timeout", type=float, default=95, help="max in-game seconds per run")
args = ap.parse_args()
root = Path(args.project).resolve()
qa_dir = root / "qa"
qa_dir.mkdir(exist_ok=True)
# qa.py tests dist/ as it was last built: say so when the sources are newer (a refused or skipped build)
_web = root / "dist" / "web" / "index.html"
_src = [p for d in ("src", "assets/web", "runtime") for p in (root / d).rglob("*") if p.is_file()] + \
       [p for p in (root / "config.json", root / "assets" / "manifest.json") if p.exists()]
if _web.exists() and _src and max(p.stat().st_mtime for p in _src) > _web.stat().st_mtime + 1:
    print(f"WARNING: {max(_src, key=lambda p: p.stat().st_mtime).relative_to(root)} is newer than dist/: "
          "this QA tests the previous build. Run build.py first and check that it succeeded.")
def load_bot():
    spec = importlib.util.spec_from_file_location("qa_bot", root / "qa_bot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bot = load_bot()
only = set(args.only.split(","))

PORTRAIT = {"width": 405, "height": 720}
EXITAPI = "https://tpc.googlesyndication.com/pagead/gadgets/html5/api/exitapi.js"
PANGLE_SDK = "https://sf16-muse-va.ibytedtos.com/obj/union-fe-nc-i18n/playable/sdk/playable-sdk.js"
# build.py --applovin-analytics loads this AppLovin-hosted file; QA serves a stand-in so the run stays offline
AL_ANALYTICS = "https://artifacts.applovin.com/assets/analytics/ALPlayableAnalytics-1.0.0.js"
MB = 1024 * 1024
# the call each network's container receives for a CTA tap
API = {"meta": "FbPlayableAd.onCTAClick", "google": "ExitApi.exit", "moloco": "FbPlayableAd.onCTAClick",
       "applovin": "mraid.open", "unity": "mraid.open", "mraid": "mraid.open", "mintegral": "install",
       "liftoff": "postMessage:download", "pangle": "openAppStore",
       "ironsource": "dapi.openStoreUrl", "chartboost": "mraid.open"}
GATED = ("applovin", "unity", "mraid", "mintegral", "ironsource", "chartboost")  # containers that say when to start
FIRST_TAP_NO_STORE = ("applovin", "unity", "mraid", "ironsource", "chartboost")  # first tap must not open the store
BASE = "window.__cta = []; window.__fake = {}; window.__log = [];\n"
# v4: Meta's logging calls go to window.__log, apart from the CTA calls
FB = ("window.FbPlayableAd = { onCTAClick: function () { window.__cta.push('FbPlayableAd.onCTAClick'); },"
      " logGameLoad: function () { window.__log.push('logGameLoad'); },"
      " logLevelComplete: function (n) { window.__log.push('logLevelComplete:' + n); },"
      " logButtonClick: function (n) { window.__log.push('logButtonClick:' + n); } };\n")
# v4: a fake ironSource DAPI container: not ready -> ready at 600 ms, viewable at 2500 ms
DAPI = """
(function () {
  var L = {}, ready = false, viewable = false;
  function fire(e, v) { (L[e] || []).slice().forEach(function (h) { h(v); }); }
  window.dapi = {
    isReady: function () { return ready; }, isViewable: function () { return viewable; },
    getAudioVolume: function () { return 0.5; }, getScreenSize: function () { return {width: 405, height: 720}; },
    addEventListener: function (e, h) { (L[e] = L[e] || []).push(h); },
    removeEventListener: function (e, h) { L[e] = (L[e] || []).filter(function (x) { return x !== h; }); },
    openStoreUrl: function () { window.__cta.push('dapi.openStoreUrl'); }
  };
  setTimeout(function () { ready = true; fire('ready'); }, 600);
  setTimeout(function () { viewable = true; fire('viewableChange', {isViewable: true}); }, 2500);
  window.__fake.setViewable = function (v) { viewable = v; fire('viewableChange', {isViewable: v}); };
})();
"""
# a fake MRAID container: loading -> ready at 600 ms, viewable at 2500 ms; setViewable() plays the container hiding the ad
MRAID = """
(function () {
  var L = {}, state = 'loading', viewable = false;
  function fire(e, v) { (L[e] || []).slice().forEach(function (h) { h(v); }); }
  window.mraid = {
    getState: function () { return state; }, getVersion: function () { return '3.0'; },
    getPlacementType: function () { return 'interstitial'; }, isViewable: function () { return viewable; },
    addEventListener: function (e, h) { (L[e] = L[e] || []).push(h); },
    removeEventListener: function (e, h) { L[e] = (L[e] || []).filter(function (x) { return x !== h; }); },
    open: function (u) { window.__cta.push('mraid.open'); window.__fake.openUrl = u; },
    close: function () {}, expand: function () {}, useCustomClose: function () {}
  };
  setTimeout(function () { state = 'default'; fire('ready'); }, 600);
  setTimeout(function () { viewable = true; fire('viewableChange', true); fire('exposureChange', 100); }, 2500);
  window.__fake.setViewable = function (v) { viewable = v; fire('viewableChange', v); fire('exposureChange', v ? 100 : 0); };
})();
"""
# a fake Mintegral container: it defines gameReady and calls the game's gameStart 2.5 s later
MINTEGRAL = """
window.gameReady = function () {
  window.__cta.push('gameReady');
  setTimeout(function () { if (window.gameStart) window.gameStart(); }, 2500);
};
window.install = function () { window.__cta.push('install'); };
window.gameEnd = function () { window.__cta.push('gameEnd'); };
window.gameRetry = function () { window.__cta.push('gameRetry'); };
window.__fake.setViewable = function (v) { if (v) { if (window.gameStart) window.gameStart(); } else if (window.gameClose) window.gameClose(); };
"""
# Liftoff's container listens for postMessage; the test page is top level, so window.open is stubbed (no real store tab)
# (it returns a stand-in tab: null means a blocked popup, which the runtime does not count as a store open)
LIFTOFF = """
window.addEventListener('message', function (e) {
  if (e.data === 'download') window.__cta.push('postMessage:download');
  if (e.data === 'complete') window.__cta.push('postMessage:complete');
});
window.open = function () { window.__cta.push('window.open'); return {}; };
"""
FAKES_BY_NET = {
    # "web" (local preview) gets both stand-ins, FbPlayableAd and ExitApi
    "web": BASE + FB + "window.__fakeExit = function () { window.ExitApi = { exit: function () { window.__cta.push('ExitApi.exit'); } }; };\n",
    "meta": BASE + FB, "moloco": BASE + FB,
    "google": BASE + "window.__fakeExit = function () { window.ExitApi = { exit: function () { window.__cta.push('ExitApi.exit'); } }; };\n",
    "applovin": BASE + MRAID, "unity": BASE + MRAID, "mraid": BASE + MRAID,
    "mintegral": BASE + MINTEGRAL, "liftoff": BASE + LIFTOFF, "pangle": BASE,
    "ironsource": BASE + DAPI, "chartboost": BASE + MRAID,
}


def allowed_external(net):
    """The one external file a network's build may load: its own, and AppLovin's analytics script only in an
    applovin file that build.py --applovin-analytics wrote it into."""
    if net == "applovin":
        page = root / "dist" / "applovin" / "index.html"
        return {AL_ANALYTICS} if page.exists() and AL_ANALYTICS in page.read_text(encoding="utf-8") else set()
    return {EXITAPI} if net == "google" else {PANGLE_SDK} if net == "pangle" else set()


report = {"project": root.name, "speed": args.speed, "runs": {}, "checks": {}, "sizes": {}}


def built(net):
    return (root / "dist" / net / "index.html").exists()


def chromium(pw):
    # Playwright for Python looks for its own pinned build; fall back to any installed headless shell
    # (Linux and macOS cache paths) so a version mismatch does not stop QA
    try:
        return pw.chromium.launch()
    except Exception:
        import glob
        caches = [Path.home() / "Library/Caches/ms-playwright", Path.home() / ".cache/ms-playwright"]
        exe = sorted(p for c in caches for p in glob.glob(str(c / "chromium_headless_shell-*/*/chrome-headless-shell")))
        if not exe:
            raise
        return pw.chromium.launch(executable_path=exe[-1])


def open_page(browser, net="web", viewport=PORTRAIT, speed=None, lang=None, log=None):
    ctx = browser.new_context(viewport=viewport, device_scale_factor=2, has_touch=False)
    page = ctx.new_page()
    log = log or {"errors": [], "requests": []}  # a check that opens a second page passes the first one's log
    page.on("console", lambda m: log["errors"].append(f"{m.type}: {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: log["errors"].append(f"pageerror: {e}"))
    page.on("request", lambda r: log["requests"].append(r.url)
            if not r.url.startswith(("data:", "file:", "blob:")) else None)
    if net == "google":
        # exitapi.js is google's allowed external file; serve a stand-in so the test stays offline
        page.route(EXITAPI, lambda route: route.fulfill(status=200, content_type="text/javascript",
                                                        body="window.__fakeExit();"))
    if net == "pangle":
        # the playable SDK is pangle's allowed external file; a stand-in that defines openAppStore
        page.route(PANGLE_SDK, lambda route: route.fulfill(
            status=200, content_type="text/javascript",
            body="window.openAppStore = function(){ window.__cta.push('openAppStore'); };"))
    if AL_ANALYTICS in allowed_external(net):
        # only an applovin build made with --applovin-analytics; anywhere else the request fails QA
        page.route(AL_ANALYTICS, lambda route: route.fulfill(
            status=200, content_type="text/javascript",
            body="window.ALPlayableAnalytics = { trackEvent: function(){} };"))
    qa_init = {"speed": speed or args.speed, "track": True}  # v5: track: text rects for the overlap checks
    if lang:
        qa_init["lang"] = lang
    page.add_init_script(f"window.__QA = {json.dumps(qa_init)};" + FAKES_BY_NET.get(net, FAKES_BY_NET["web"]))
    page.goto((root / "dist" / net / "index.html").as_uri())
    page.wait_for_function("typeof window.__qa === 'function'")
    return ctx, page, log


def _cover(a, b):
    """v6: the fraction of rect b that rect a covers (both {x, y, w, h}, client pixels)."""
    if not a or not b or not b.get("w") or not b.get("h"):
        return 0.0
    ix = max(0, min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]))
    iy = max(0, min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]))
    return round(ix * iy / (b["w"] * b["h"]), 3)


OPS = {">=": lambda a, b: a >= b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b, "<": lambda a, b: a < b,
       "!=": lambda a, b: a != b, "==": lambda a, b: a == b}


def data_match(data, want):
    """Storyboard filter: {"tier": 3} matches by equality, {"count": {">=": 3}} by comparison."""
    for k, v in want.items():
        got = (data or {}).get(k)
        if isinstance(v, dict):
            if got is None or not all(OPS[op](got, ref) for op, ref in v.items()):
                return False
        elif got != v:
            return False
    return True


def events(page):
    return page.evaluate("window.__events")


def has_event(evs, name):
    return any(e["name"] == name for e in evs)


def sim_time(page):
    return page.evaluate("PA.realTime")


def run(browser, mode, shots=False, lang=None, policy_bot=None, lang_shot=None):
    ctx, page, log = open_page(browser, lang=lang)
    vw, vh = PORTRAIT["width"], PORTRAIT["height"]
    origin = (vw * 0.5, vh * 0.78)
    pressed = False
    once = {"done": False}
    active_bot = policy_bot or bot

    def touch_once(snap, t):
        # one tap on the play area, then hands off: the 2.5 s hint returns and the 10 s idle timeout ends the ad
        if not once["done"] and t >= 0.8:
            once["done"] = True
            return {"tap_rel": (0.5, 0.55)}
        return None
    policy = {"active": getattr(active_bot, "active", None), "fail": getattr(active_bot, "fail", None),
              "hold": getattr(active_bot, "hold", None), "touch_idle": touch_once}.get(mode)
    taken, board = set(), (list(getattr(bot, "STORYBOARD_IDLE" if mode == "idle" else "STORYBOARD", []))
                           if shots else [])
    pending, best_scores = {}, {}          # v5: "best" storyboard frames still being chosen
    overlaps, next_ov, end_sample = [], 0.0, None  # v5: text overlaps sampled about once a second
    offview, pkeys = [], set()                      # v7: texts cut off at the screen edge; payoff names seen
    covers, huds, banner_hits = [], [], {}           # v6: buried labels, HUD numbers, banners on the payoff
    t0 = time.time()
    max_prog, prog_missing = 0, False
    while True:
        evs = events(page)
        snap = page.evaluate("window.__qa()")
        if isinstance(snap.get("payoffs"), dict):
            pkeys.update(snap["payoffs"].keys())
        if not has_event(evs, "endcard"):
            if snap.get("progress") is None:
                prog_missing = True
            else:
                max_prog = max(max_prog, snap["progress"])
        t = sim_time(page)
        if t >= next_ov and not has_event(evs, "endcard"):
            next_ov = t + 1.0
            for o in page.evaluate("window.PA && PA.textOverlaps ? PA.textOverlaps() : []"):
                overlaps.append(dict(o, t=round(t, 1)))
            for o in page.evaluate("window.PA && PA.textOffView ? PA.textOffView() : []"):
                offview.append(dict(o, t=round(t, 1)))
            if has_event(evs, "firstTouch"):
                smp = page.evaluate("window.PA && PA.labelCovers ? {c: PA.labelCovers(), "
                                    "t: PA.textRects.filter(r => !r.f).map(r => [r.s, Math.round(r.x), Math.round(r.y)])} : null")
                if smp:
                    covers.extend(dict(o, t=round(t, 1)) for o in smp["c"])
                    huds.append({"t": round(t, 1), "texts": smp["t"]})
        if (end_sample is None and has_event(evs, "endcard")
                and t - next(e["t"] for e in evs if e["name"] == "endcard") > 1.0):
            end_sample = page.evaluate("({ov: PA.textOverlaps ? PA.textOverlaps() : [], lay: PA.endLayout || null,"
                                       " off: PA.textOffView ? PA.textOffView() : []})")
        if has_event(evs, "endcard") and t - next(e["t"] for e in evs if e["name"] == "endcard") > 1.5:
            break
        if t > args.timeout or time.time() - t0 > args.timeout / args.speed + 30:
            break
        for name, trig in board:
            if name in taken:
                continue
            fire = False
            if "time" in trig:
                fire = t >= trig["time"]
            elif "event" in trig:
                hits = [e for e in evs if e["name"] == trig["event"]
                        and data_match(e.get("data"), trig.get("data", {}))]
                k = trig.get("nth", 0)
                fire = len(hits) > k and t >= hits[k]["t"] + trig.get("delay", 0)
            elif "snap" in trig:
                fire = bool(trig["snap"](snap))
            if fire and "payoff" in trig and "best" not in trig:
                key = trig["payoff"]
                trig = dict(trig, best=lambda s_, k=key: (s_.get("payoffs") or {}).get(k, 0))
            if fire and "best" in trig:
                pending[name] = {"until": t + trig.get("window", 1.5), "best": None, "trig": trig}
                taken.add(name)
            elif fire:
                # freeze the game so the bot does not lose time while Chromium captures
                page.evaluate("window.__QA.pause = true")
                page.screenshot(path=str(qa_dir / f"story_{name}.png"))
                page.evaluate("window.__QA.pause = false")
                taken.add(name)
        for name, pd in list(pending.items()):
            try:
                sc = float(pd["trig"]["best"](snap) or 0)
            except Exception:
                sc = 0.0
            if pd["best"] is None or sc > pd["best"]:
                pd["best"] = sc
                # v6: a banner on the payoff at its biggest hides what it announces
                # a named payoff is checked on its own box only: the global one may sit elsewhere
                pr = ((snap.get("payoffRects") or {}).get(pd["trig"]["payoff"]) if "payoff" in pd["trig"]
                      else snap.get("payoffRect"))
                br = page.evaluate("PA.bannerRects || []")
                banner_hits[name] = {"rect": pr, "cover": max([_cover(b, pr) for b in br] or [0]) if pr else None}
                page.evaluate("window.__QA.pause = true")
                page.screenshot(path=str(qa_dir / f"story_{name}.png"))
                page.evaluate("window.__QA.pause = false")
            if t >= pd["until"]:
                best_scores[name] = {"score": pd["best"], "min": pd["trig"].get("min", 0)}
                del pending[name]
        act = policy(snap, t) if policy else None
        if act and "click" in act:
            if pressed:
                page.mouse.up(); pressed = False
            page.mouse.click(*act["click"])
        elif act and "drag" in act:
            # press, travel in steps, release: merge and draw-line games
            if pressed:
                page.mouse.up(); pressed = False
            (x1, y1), (x2, y2) = act["drag"]
            page.mouse.move(x1, y1); page.mouse.down()
            page.mouse.move(x2, y2, steps=12)
            page.mouse.up()
        elif act and "path" in act:
            # v4: one press through several points (word wheels, drawn paths)
            if pressed:
                page.mouse.up(); pressed = False
            pts = act["path"]
            page.mouse.move(*pts[0]); page.mouse.down()
            for pt in pts[1:]:
                page.mouse.move(*pt, steps=8)
            page.mouse.up()
        elif act and "tap_rel" in act:
            if pressed:
                page.mouse.up(); pressed = False
            page.mouse.click(vw * act["tap_rel"][0], vh * act["tap_rel"][1])
        elif act and "move" in act:
            dx, dy = act["move"]
            r = 70 * snap.get("scale", 0.5625)
            if not pressed:
                page.mouse.move(*origin); page.mouse.down(); pressed = True
            page.mouse.move(origin[0] + dx * r, origin[1] + dy * r)
        elif pressed:
            page.mouse.up(); pressed = False
        page.wait_for_timeout(40)
    evs = events(page)
    res = next((e["data"] for e in evs if e["name"] == "result"), None)
    end = next((e["t"] for e in evs if e["name"] == "endcard"), None)
    out = {"result": res and res.get("result"), "endcard_at": end, "events": evs,
           "errors": log["errors"], "requests": log["requests"],
           "max_progress": max_prog, "progress_missing": prog_missing,
           "midway_at": page.evaluate("((PA.cfg && PA.cfg.analytics) || {}).midwayAt || 18"),
           "story_best": dict(best_scores, **{n: {"score": pd["best"], "min": pd["trig"].get("min", 0)}
                                              for n, pd in pending.items()}),
           "overlaps": overlaps, "end_overlaps": (end_sample or {}).get("ov"),
           "end_layout": (end_sample or {}).get("lay"),
           "label_covers": covers, "hud_samples": huds, "banner_on_payoff": banner_hits,
           "text_off_view": offview, "end_off_view": (end_sample or {}).get("off"),
           "payoff_keys": sorted(pkeys)}
    if lang_shot and end is not None:
        page.evaluate("window.__QA.pause = true")
        page.screenshot(path=str(qa_dir / lang_shot))
        out["end_texts"] = page.evaluate("PA.textRects.map(r => r.s)")
        out["end_off_view"] = page.evaluate("PA.textOffView ? PA.textOffView() : []")
        out["lang_info"] = page.evaluate(LANG_INFO_JS)
    ctx.close()
    return out


def open_cta_page(browser, net, log=None):
    ctx, page, log = open_page(browser, net, speed=6, log=log)
    # v4: cfg.ctaPolicy.pill === false means no in-play pill; the end card is then the only CTA to test
    # (without a pill, wait until the container lets the ad run, or the first tap would be ignored, not counted)
    page.wait_for_function("window.PA && PA.cfg && (PA.pillRect || ((PA.cfg.ctaPolicy || {}).pill === false"
                           " && window.__events.some(e => e.name === 'viewable')))", timeout=20000)
    page.wait_for_timeout(300)
    return ctx, page, log


def play_tap(page):
    """One tap on the play area: the real move that a strict network's pill waits for."""
    fx, fy = getattr(bot, "PLAY_TAP", (0.5, 0.55))
    page.mouse.click(page.viewport_size["width"] * fx, page.viewport_size["height"] * fy)
    page.wait_for_timeout(200)


def tap_end_card(page):
    """Waits for the end card and taps its button: the container's calls before the tap, then with it."""
    page.wait_for_function("window.__events.some(e => e.name === %s)" % json.dumps(getattr(bot, "CTA_WAIT", "endcard")),
                           timeout=60000)
    page.wait_for_timeout(500)
    end_calls = page.evaluate("window.__cta.slice()")  # what the container saw when the end card appeared
    target = page.evaluate("window.__qa()").get("cta")
    page.mouse.click(target["x"], target["y"])
    page.wait_for_timeout(300)
    return end_calls, page.evaluate("window.__cta.slice()")


def cta_check(browser, net):
    ctx, page, log = open_cta_page(browser, net)
    boot_calls = page.evaluate("window.__cta.slice()")  # what the container saw at load (Mintegral: gameReady)
    pill = page.evaluate("PA.pillRect")
    first_calls, pill_calls, held_calls = None, None, None
    vw, vh = page.viewport_size["width"], page.viewport_size["height"]
    if net in FIRST_TAP_NO_STORE:  # the first tap only starts the game; the second may open the store
        page.mouse.click(*((pill["x"], pill["y"]) if pill else (vw * 0.5, vh * 0.55)))
        page.wait_for_timeout(200)
        first_calls = page.evaluate("window.__cta.splice(0)")
        if pill:
            # v7: the pill waits for a real move (Unity: the store opens only after gameplay), so a second tap on
            # it with no play still opens nothing; then one tap on the play area, and the pill opens the store
            page.mouse.click(pill["x"], pill["y"])
            page.wait_for_timeout(200)
            held_calls = page.evaluate("window.__cta.splice(0)")
            play_tap(page)
            held_calls += page.evaluate("window.__cta.splice(0)")
            pill = page.evaluate("PA.pillRect") or pill
    if pill:
        page.mouse.click(pill["x"], pill["y"])
        page.wait_for_timeout(200)
        pill_calls = page.evaluate("window.__cta.splice(0)")
    end_calls, calls = tap_end_card(page)
    retry_calls = None
    if net == "mintegral":
        rr = page.evaluate("PA.replayRect || null")
        if rr:
            page.mouse.click(rr["x"], rr["y"])
            page.wait_for_timeout(300)
            retry_calls = page.evaluate("window.__cta.slice()")
    out = {"boot_calls": boot_calls, "first_calls": first_calls, "held_calls": held_calls, "pill_calls": pill_calls,
           "capped_calls": None, "end_calls": end_calls, "calls": calls, "retry_calls": retry_calls,
           "events": events(page), "log": page.evaluate("window.__log || []"), "stamp": page.evaluate("PA.build"),
           "pill": bool(pill), "store_open_cap": page.evaluate("(PA.cfg.ctaPolicy || {}).storeOpenCap || 0")}
    ctx.close()
    if pill and out["store_open_cap"] == 1:
        # the pill spent the only open, so the end card tap above must have opened nothing. What the end card's
        # button does with an open left is read on a fresh page: errors, requests and analytics count on both
        out["capped_calls"] = calls
        ctx, page, log = open_cta_page(browser, net, log)
        play_tap(page)  # a strict network holds an untouched viewer's first tap, on the end card too
        page.evaluate("window.__cta.splice(0)")
        out["calls"] = tap_end_card(page)[1]
        out["events"] += events(page)
        ctx.close()
    out["errors"] = log["errors"]
    out["requests"] = [u for u in log["requests"] if u not in allowed_external(net)]
    return out


def gate_check(browser, net):
    """MRAID and Mintegral containers say when the ad may start: nothing may run before, it must run after, it
    must pause when the container hides the ad and resume when it shows it again (fake container timings:
    ready at 0.6 s, viewable or gameStart at 2.5 s). A tap before the start must do nothing, and a tab that turns
    visible while the container still hides the ad must not bring the sound back."""
    ctx, page, log = open_page(browser, net, speed=2)
    cx, cy = page.viewport_size["width"] / 2, page.viewport_size["height"] / 2
    page.wait_for_timeout(800)
    page.mouse.click(cx, cy)
    page.wait_for_timeout(100)
    before = {"real_time": page.evaluate("PA.realTime"),
              "touched": page.evaluate("PA.input.touched"),
              "viewable_event": any(e["name"] == "viewable" for e in events(page)),
              "audio_ctx_null": page.evaluate("PA.audio.ctx === null")}
    try:
        page.wait_for_function("window.__events.some(e => e.name === 'viewable') || PA.realTime > 0", timeout=15000)
    except PlaywrightTimeoutError:
        pass  # the ad never started: t_run stays 0 and gate_*_runs_after_viewable fails below
    page.wait_for_timeout(800)
    t_run = page.evaluate("PA.realTime")
    page.mouse.click(cx, cy)  # creates the AudioContext, so the hold below can be read on it
    page.wait_for_timeout(300)
    page.evaluate("window.__fake.setViewable(false)")
    page.wait_for_timeout(200)
    t_hold_a = page.evaluate("PA.realTime")
    page.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => false});"
                  "document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(800)
    t_hold_b = page.evaluate("PA.realTime")
    audio_held = page.evaluate("PA.audio.ctx ? PA.audio.ctx.state : null")
    page.evaluate("window.__fake.setViewable(true)")
    page.wait_for_timeout(800)
    t_resume = page.evaluate("PA.realTime")
    audio_resumed = page.evaluate("PA.audio.ctx ? PA.audio.ctx.state : null")
    ctx.close()
    return {"before": before, "t_run": t_run, "t_hold_a": t_hold_a, "t_hold_b": t_hold_b, "t_resume": t_resume,
            "audio_held": audio_held, "audio_resumed": audio_resumed,
            "errors": log["errors"], "requests": [u for u in log["requests"] if u not in allowed_external(net)]}


LANG_INFO_JS = """(() => { const c = PA.cfg || {}, t = c.strings || {}, k = Object.keys(t);
  const def = c.defaultLang && t[c.defaultLang] ? c.defaultLang : k[0];
  const ui = {}; Object.keys(PA.UI_STRINGS || {}).forEach(key => ui[key] = [PA.UI_STRINGS[key].en, PA.ui(key)]);
  return {def: def, tables: t, ui: ui, cta: PA.ctaLabel()}; })()"""


def _lang_leaks(lang, drawn, info):
    leaks, seen = [], set()
    if info.get("def") and lang != info["def"]:
        dt, lt = info["tables"].get(info["def"], {}), info["tables"].get(lang, {})
        for s_ in sorted(set(drawn)):
            for key, val in dt.items():
                if isinstance(val, str) and "{" not in val and s_ == val and lt.get(key) != val:
                    item = (s_, key)
                    if item not in seen:
                        seen.add(item)
                        leaks.append({"text": s_, "key": key})
            for key, (en, here) in info.get("ui", {}).items():
                if s_ == en and here != en:
                    item = (s_, "runtime:" + key)
                    if item not in seen:
                        seen.add(item)
                        leaks.append({"text": s_, "key": "runtime:" + key})
    return leaks


def lang_check(browser, lang):
    """v4: one language loads, is picked, and draws its text on the idle, active, and fail end cards."""
    ctx, page, log = open_page(browser, lang=lang, speed=2)
    page.wait_for_timeout(1500)
    picked = page.evaluate("PA.lang")
    page.evaluate("window.__QA.pause = true")
    page.screenshot(path=str(qa_dir / f"lang_{lang}.png"))
    off = page.evaluate("PA.textOffView ? PA.textOffView() : []")  # v7: a longer language runs off the edge
    page.evaluate("window.__QA.pause = false")
    # v5: let the untouched run reach its end card and read every word drawn there: a word from the default
    # language (or the runtime's English) in another language's cell is a leak (v4 showed "Replay" in French)
    drawn, info, end_errors = [], {}, []
    try:
        page.wait_for_function("window.__events.some(e => e.name === 'endcard')", timeout=60000)
        page.wait_for_timeout(700)
        page.evaluate("window.__QA.pause = true")
        page.screenshot(path=str(qa_dir / f"lang_{lang}_end.png"))
        drawn = page.evaluate("PA.textRects.map(r => r.s)")
        off += page.evaluate("PA.textOffView ? PA.textOffView() : []")
        info = page.evaluate(LANG_INFO_JS)
    except Exception as e:  # no end card in time: reported by the idle checks, not here
        end_errors.append(str(e)[:200])
    evs, errs, reqs = list(events(page)), list(log["errors"]), list(log["requests"])
    ctx.close()
    for mode in ("active", "fail"):
        if not hasattr(bot, mode):
            continue
        r = run(browser, mode, lang=lang, policy_bot=load_bot(), lang_shot=f"lang_{lang}_{mode}_end.png")
        evs += r["events"]
        errs += r["errors"]
        reqs += r["requests"]
        off += r.get("end_off_view") or []
        drawn += r.get("end_texts") or []
        info = info or r.get("lang_info") or {}
        if r["endcard_at"] is None:
            end_errors.append(f"{mode}: no end card reached")
    leaks = _lang_leaks(lang, drawn, info)
    return {"picked": picked, "events": evs, "errors": errs, "requests": reqs,
            "end_texts": sorted(set(drawn)), "default_text_leaks": leaks, "text_off_view": off,
            "end_error": "; ".join(end_errors) or None}


def hook_check(browser):
    """Untouched first seconds: something must move by 1.5 s, and audio must stay off before a touch."""
    ctx, page, log = open_page(browser, "web", speed=1)
    page.screenshot(path=str(qa_dir / "hook_0.0s.png"))
    page.wait_for_function("PA.realTime >= 1.5")
    page.screenshot(path=str(qa_dir / "hook_1.5s.png"))
    audio_off = page.evaluate("PA.audio.ctx === null")
    # the shared mute button: toggles, and does not start the game
    mute_ok = None
    r = page.evaluate("PA.muteRect || null")
    if r:
        page.mouse.click(r["x"], r["y"]); page.wait_for_timeout(150)
        on = page.evaluate("PA.audio.muted")
        page.mouse.click(r["x"], r["y"]); page.wait_for_timeout(150)
        off = page.evaluate("PA.audio.muted")
        started = page.evaluate("PA.input.touched")
        mute_ok = bool(on) and not off and not started
    ctx.close()
    a = Image.open(qa_dir / "hook_0.0s.png").convert("L").resize((90, 160))
    b = Image.open(qa_dir / "hook_1.5s.png").convert("L").resize((90, 160))
    changed = sum(1 for p, q in zip(a.tobytes(), b.tobytes()) if abs(p - q) > 24) / (90 * 160)
    return {"changed_pixels": round(changed, 4), "audio_off_before_touch": audio_off, "mute_ok": mute_ok,
            "errors": log["errors"], "requests": log["requests"]}


def replay_check(browser):
    """End card -> Replay: the game must restart (screen changes, no new end card at once, no errors)."""
    ctx, page, log = open_page(browser, "web", speed=6)
    page.wait_for_function("window.__events.some(e => e.name === 'endcard')", timeout=90000)
    page.wait_for_function("window.PA && PA.replayRect", timeout=5000)
    page.wait_for_timeout(400)
    page.evaluate("window.__QA.pause = true")
    page.screenshot(path=str(qa_dir / "replay_before.png"))
    page.evaluate("window.__QA.pause = false")
    n_end = page.evaluate("window.__events.filter(e => e.name === 'endcard').length")
    r = page.evaluate("PA.replayRect")
    page.mouse.click(r["x"], r["y"])
    t0 = page.evaluate("PA.realTime")
    page.wait_for_function(f"PA.realTime >= {t0 + 3}")
    page.evaluate("window.__QA.pause = true")
    page.screenshot(path=str(qa_dir / "replay_after.png"))
    still_end = page.evaluate("window.__events.filter(e => e.name === 'endcard').length") > n_end
    ctx.close()
    a = Image.open(qa_dir / "replay_before.png").convert("L").resize((90, 160))
    b = Image.open(qa_dir / "replay_after.png").convert("L").resize((90, 160))
    changed = sum(1 for p, q in zip(a.tobytes(), b.tobytes()) if abs(p - q) > 24) / (90 * 160)
    return {"changed_pixels": round(changed, 4), "new_endcard_within_3s": still_end,
            "errors": log["errors"], "requests": log["requests"]}


TALL = {"width": 390, "height": 844}  # v5: a 19.5:9 phone (every current iPhone); PORTRAIT is 16:9


def seam_rows(path):
    """v5: rows where the picture breaks across nearly the whole width in the top or bottom fifth: the edge of a
    plate fitted inside a tall screen with a different picture (a dimmed cover-fit copy) in the band."""
    a = np.asarray(Image.open(path).convert("L").resize((130, 282)), dtype=np.float32)
    d = np.abs(np.diff(a, axis=0))
    frac = (d > 22).mean(axis=1)
    h = a.shape[0]
    # v7: 0.9, not 0.65. A band's edge breaks the whole row (1.0 on a synthetic v4 seam); a HUD bar of pills with gaps
    # reaches about 0.7, and the crowd-runner preset's HUD top paired with a line near the bottom by chance
    rows = [int(i) / h for i in np.where(frac > 0.9)[0] if 3 < i < h * 0.2 or h * 0.8 < i < h - 4]
    # a centered world leaves equal bands: its seam is a pair of rows at y and 1 - y. A lone full-width edge (a
    # hook banner, a HUD bar) has no partner and is not a seam.
    top, bot = [r for r in rows if r < 0.5], [r for r in rows if r > 0.5]
    return sorted({round(r, 3) for r in top for q in bot if abs(r + q - 1) < 0.025}
                  | {round(q, 3) for r in top for q in bot if abs(r + q - 1) < 0.025})


def orientation_shots(browser):
    seams = {}
    for name, vp in (("portrait", PORTRAIT), ("tall", TALL), ("landscape", {"width": 844, "height": 390}),
                     ("tablet", {"width": 768, "height": 1024})):
        ctx, page, log = open_page(browser, "web", vp, speed=1)
        page.wait_for_timeout(3500)
        page.screenshot(path=str(qa_dir / f"view_{name}.png"))
        ctx.close()
        if name in ("tall", "tablet"):
            seams[name] = seam_rows(qa_dir / f"view_{name}.png")
    return seams


def compare_sheet():
    pairs = getattr(bot, "COMPARE", {})
    names = [n for n, _ in getattr(bot, "STORYBOARD", []) + getattr(bot, "STORYBOARD_IDLE", [])
             if (qa_dir / f"story_{n}.png").exists()]
    if not names:
        return
    H = 640
    font = ImageFont.load_default(size=26) if hasattr(ImageFont, "load_default") else None
    tiles = []
    for n in names:
        ad = Image.open(qa_dir / f"story_{n}.png").convert("RGB")
        ad = ad.resize((round(ad.width * H / ad.height), H))
        real = pairs.get(n)
        if real and (root / real).exists():
            im = Image.open(root / real).convert("RGB")
            im = im.resize((round(im.width * H / im.height), H))
            tile = Image.new("RGB", (ad.width + im.width + 12, H + 44), "white")
            tile.paste(im, (0, 44)); tile.paste(ad, (im.width + 12, 44))
            ImageDraw.Draw(tile).text((8, 8), f"{n}: real gameplay | playable", fill="black", font=font)
        else:
            tile = Image.new("RGB", (ad.width, H + 44), "white")
            tile.paste(ad, (0, 44))
            ImageDraw.Draw(tile).text((8, 8), n, fill="black", font=font)
        tiles.append(tile)
    W = sum(t.width for t in tiles) + 16 * (len(tiles) + 1)
    sheet = Image.new("RGB", (W, H + 44 + 32), "#e9eef5")
    x = 16
    for t in tiles:
        sheet.paste(t, (x, 16)); x += t.width + 16
    sheet.save(qa_dir / "storyboard_vs_real.jpg", quality=88)


with sync_playwright() as pw:
    browser = chromium(pw)
    if "hook" in only:
        report["runs"]["hook"] = hook_check(browser)
    if "idle" in only:
        report["runs"]["idle"] = run(browser, "idle", shots="shots" in only)
    if "touch_idle" in only:
        report["runs"]["touch_idle"] = run(browser, "touch_idle")
    if "active" in only:
        report["runs"]["active"] = run(browser, "active", shots="shots" in only)
    if "fail" in only and hasattr(bot, "fail"):
        report["runs"]["fail"] = run(browser, "fail")
    if "hold" in only and hasattr(bot, "hold"):
        report["runs"]["hold"] = run(browser, "hold")
    if "replay" in only:
        report["runs"]["replay"] = replay_check(browser)
    if "cta" in only:
        for net in API:
            if built(net):
                report["runs"][f"cta_{net}"] = cta_check(browser, net)
    if "gate" in only:
        for net in GATED:
            if built(net):
                report["runs"][f"gate_{net}"] = gate_check(browser, net)
    if "lang" in only and built("web"):
        ctx0, p0, _ = open_page(browser, speed=1)
        langs = p0.evaluate("Object.keys((PA.cfg && PA.cfg.strings) || {})")
        ctx0.close()
        for lg in langs:
            report["runs"][f"lang_{lg}"] = lang_check(browser, lg)
    if "shots" in only:
        report["runs"]["views"] = {"seams": orientation_shots(browser)}
        compare_sheet()
    browser.close()

R, C = report["runs"], report["checks"]
if "hook" in R:
    C["hook_moves_without_input"] = R["hook"]["changed_pixels"] >= 0.03
    C["audio_off_before_first_touch"] = R["hook"]["audio_off_before_touch"]
    C["mute_button_toggles_without_starting"] = bool(R["hook"].get("mute_ok"))
if "idle" in R:
    C["idle_reaches_endcard"] = R["idle"]["endcard_at"] is not None
    # never-autoplay rule: an untouched viewer sees nothing play, then the end card by the 10 s idle timeout
    C["idle_never_autoplays"] = not R["idle"]["progress_missing"] and R["idle"]["max_progress"] == 0
    C["idle_timeout_endcard_by_15s"] = R["idle"]["endcard_at"] is not None and R["idle"]["endcard_at"] <= 15
if "touch_idle" in R:
    C["touch_once_then_idle_reaches_endcard"] = R["touch_idle"]["endcard_at"] is not None
    # a started round that times out shows its honest line for at most 1.5 s before the end card; a result
    # 10 s after the run's only tap is that timeout (a cap of 35 s or more comes later)
    _evs = R["touch_idle"]["events"]
    _tap = next((e["t"] for e in _evs if e["name"] == "firstTouch"), None)
    _line = next((e["t"] for e in _evs if e["name"] == "result"), None)
    if _tap is not None and _line is not None and _line - _tap >= 9.5:
        C["touch_idle_line_at_most_1_5s"] = (R["touch_idle"]["endcard_at"] is not None
                                             and R["touch_idle"]["endcard_at"] - _line <= 1.55)
if "replay" in R:
    C["replay_restarts_game"] = R["replay"]["changed_pixels"] >= 0.15 and not R["replay"]["new_endcard_within_3s"]
if "active" in R:
    C["active_wins"] = R["active"]["result"] == "win"
    lo, hi = getattr(bot, "ACTIVE_LENGTH", (33, 52))
    C[f"active_length_{lo:g}_{hi:g}s"] = R["active"]["endcard_at"] is not None and lo <= R["active"]["endcard_at"] <= hi
if "fail" in R:
    C["fail_path_loses"] = R["fail"]["result"] not in (None, "win")
    # "one step short": when the result reports score and goal, a careless run still gets three quarters of the way
    _res = next((e.get("data") or {} for e in R["fail"]["events"] if e["name"] == "result"), {})
    if isinstance(_res.get("score"), (int, float)) and isinstance(_res.get("goal"), (int, float)) and _res["goal"] > 0:
        C["fail_path_ends_close"] = _res["score"] >= 0.75 * _res["goal"]
if "hold" in R:
    # a one-lane strategy is often what viewers try first: losing that way is a design defect QA should flag
    C["hold_path_does_not_lose"] = R["hold"]["result"] == "win"
for net, api in API.items():
    if f"cta_{net}" in R:
        C[f"cta_{net}_endcard_calls_{api}"] = api in R[f"cta_{net}"]["calls"]
        pc = R[f"cta_{net}"]["pill_calls"]
        C[f"cta_{net}_pill_calls_{api}"] = (pc is None and not R[f"cta_{net}"].get("pill")) or (pc is not None and api in pc)
        capped = R[f"cta_{net}"]["capped_calls"]
        if capped is not None:
            C[f"cta_{net}_store_cap_holds"] = (pc + capped).count(api) <= 1  # one of the two taps at most
        if net in FIRST_TAP_NO_STORE:
            first = R[f"cta_{net}"]["first_calls"]
            C[f"cta_{net}_first_tap_never_opens_store"] = first is not None and api not in first
            if R[f"cta_{net}"].get("pill"):
                held = R[f"cta_{net}"].get("held_calls")
                C[f"cta_{net}_pill_waits_for_first_move"] = held is not None and api not in held
if "cta_mintegral" in R:
    C["cta_mintegral_load_calls_gameReady"] = "gameReady" in R["cta_mintegral"]["boot_calls"]
    C["cta_mintegral_endcard_signals_gameEnd"] = "gameEnd" in R["cta_mintegral"]["end_calls"]
    C["cta_mintegral_replay_signals_gameRetry"] = "gameRetry" in (R["cta_mintegral"]["retry_calls"] or [])
if "cta_liftoff" in R:
    C["cta_liftoff_endcard_posts_complete"] = "postMessage:complete" in R["cta_liftoff"]["end_calls"]
for net in GATED:
    g = R.get(f"gate_{net}")
    if g:
        C[f"gate_{net}_nothing_runs_before_viewable"] = (g["before"]["real_time"] == 0 and not g["before"]["viewable_event"]
                                                         and g["before"]["audio_ctx_null"] and not g["before"]["touched"])
        C[f"gate_{net}_runs_after_viewable"] = g["t_run"] > 0.3
        C[f"gate_{net}_pauses_when_hidden"] = (abs(g["t_hold_b"] - g["t_hold_a"]) < 0.02
                                               and g["audio_held"] == "suspended")
        C[f"gate_{net}_resumes"] = g["t_resume"] > g["t_hold_b"] + 0.3 and g["audio_resumed"] == "running"
# ---- v4 checks ----
def tracked(run):
    return [e["data"]["event"] for e in (run or {}).get("events", []) if e["name"] == "track"]


if "active" in R:
    tr = tracked(R["active"])
    # midway fires midwayAt s after the first touch and never after the end card: a shorter round may not reach it
    _at = {e["data"]["event"]: e["t"] for e in reversed(R["active"].get("events", [])) if e["name"] == "track"}
    _span = (_at["endcard"] - _at["first_touch"]) if {"endcard", "first_touch"} <= set(_at) else 0
    _midway_due = _span > R["active"].get("midway_at", 18) + 0.1
    C["analytics_funnel_active"] = (all(tr.count(k) == 1 for k in ("load", "viewable", "first_touch", "win", "endcard"))
                                    and (tr.count("midway") == 1 if _midway_due else tr.count("midway") <= 1))
if "fail" in R:
    C["analytics_near_fail_tracked"] = tracked(R["fail"]).count("near_fail") == 1
if "idle" in R:
    tr = tracked(R["idle"])
    C["analytics_idle_timeout_tracked"] = "idle_timeout" in tr and "first_touch" not in tr
cta_runs = {k: v for k, v in R.items() if k.startswith("cta_")}
if cta_runs:
    C["analytics_cta_sources_tracked"] = all(
        ({"pill", "endcard"} if r.get("pill") else {"endcard"}) <= {
            e["data"].get("source") for e in r["events"] if e["name"] == "track" and e["data"]["event"] == "cta"}
        for r in cta_runs.values())
    C["build_stamp_names_network"] = all((r.get("stamp") or {}).get("network") == k[4:]
                                         and (r.get("stamp") or {}).get("id", "dev") != "dev"
                                         for k, r in cta_runs.items())
for fbnet in ("meta", "moloco"):
    if f"cta_{fbnet}" in R:
        C[f"analytics_{fbnet}_logs_game_load"] = "logGameLoad" in R[f"cta_{fbnet}"]["log"]
C["no_missing_strings"] = all(not any(e["name"] == "missingString" for e in r.get("events", []))
                              for r in R.values())
for k, r in R.items():
    if k.startswith("lang_"):
        C[f"{k}_picked"] = r["picked"] == k[5:]
# ---- v5 checks ----
def _persistent(ovs, n=3):
    """Overlaps seen in at least n samples at the same place (a label under a label), not a passing effect.
    Grouped by place only, so a counter whose digits change under a label is still one overlap."""
    seen = {}
    for o in ovs or []:
        g = seen.setdefault((round(o["x"] / 24), round(o["y"] / 24)), {"times": set()})
        g["times"].add(o["t"])
        g["texts"] = sorted((o["a"], o["b"]))
    return [{"texts": g["texts"], "x": k[0] * 24, "y": k[1] * 24, "samples": len(g["times"])}
            for k, g in seen.items() if len(g["times"]) >= n]


def _hit(a, b, pad=2):
    return a and b and (min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]) > pad
                        and min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]) > pad)


if "active" in R:
    report["text_overlaps_in_play"] = _persistent(R["active"].get("overlaps"))
    C["no_text_overlap_in_play"] = not report["text_overlaps_in_play"]
    if R["active"].get("end_overlaps") is not None:
        C["endcard_no_text_overlap"] = not R["active"]["end_overlaps"]
    lay = R["active"].get("end_layout")
    if lay:
        C["endcard_hero_clear_of_stats_and_button"] = not (_hit(lay.get("hero"), lay.get("stats"))
                                                          or _hit(lay.get("hero"), lay.get("button")))
    # with storyboard shots on, every declared "best" beat gets its check: one whose event never came has no
    # score, and fails (a run without shots plays no beat at all)
    _best = R["active"].get("story_best") or {}
    _declared = ([n for n, trig in getattr(bot, "STORYBOARD", []) if "best" in trig or "payoff" in trig]
                 if "shots" in only else [])
    for n in dict.fromkeys(_declared + list(_best)):
        b = _best.get(n)
        C[f"story_{n}_payoff_on_screen"] = bool(b) and b["score"] is not None and b["score"] > b["min"]
# ---- v6 checks ----
import re as _re
NUM = _re.compile(r"^[+\-]?[\d][\d.,]*\s?[KkMm%]?$")


def _buried(covs, n=3):
    """Labels covered at one place in n samples or more, grouped by place so a changing number stays one label."""
    seen = {}
    for o in covs or []:
        g = seen.setdefault((round(o["x"] / 24), round(o["y"] / 24)), {"times": set()})
        g["times"].add(o["t"])
        g["label"] = o["s"]
    return [{"label": g["label"], "x": k[0] * 24, "y": k[1] * 24, "samples": len(g["times"])}
            for k, g in seen.items() if len(g["times"]) >= n]


def _dead_numbers(samples):
    """Numbers drawn at one place in at least 70% of the active run's samples that never change: a counter that
    is on screen but dead (a coin count stuck at 0 for the whole battle)."""
    if len(samples) < 6:
        return []
    spots = {}
    for smp in samples:
        for s_, x, y in smp["texts"]:
            if NUM.match(s_.strip()):
                spots.setdefault((round(x / 30), round(y / 30)), []).append(s_)
    return [{"x": k[0] * 30, "y": k[1] * 30, "value": v[0], "samples": len(v)} for k, v in spots.items()
            if len(v) >= 0.7 * len(samples) and len(set(v)) == 1]


if "active" in R:
    report["labels_buried_in_play"] = _buried(R["active"].get("label_covers"))
    C["labels_not_buried_under_sprites"] = not report["labels_buried_in_play"]
    # only the battle itself: a counter that jumps once at the result was still dead while the viewer played
    _res_t = next((e["t"] for e in R["active"].get("events", []) if e["name"] == "result"), None)
    report["dead_hud_numbers"] = _dead_numbers([h for h in R["active"].get("hud_samples") or []
                                                if _res_t is None or h["t"] < _res_t])
    C["hud_numbers_move_in_play"] = not report["dead_hud_numbers"]
    for n, b in (R["active"].get("banner_on_payoff") or {}).items():
        # a "best" frame must say where its payoff is (qa().payoffRect) and keep banners off it
        C[f"story_{n}_banner_clear_of_payoff"] = b["rect"] is not None and (b["cover"] or 0) <= 0.25
# ---- v7 checks ----
def _cut_edge(o):
    """Where a cut text sits: the edge it runs past and its 24 px band along that edge. Not its content, so a
    clipped counter whose digits change each sample is still one text; not its x on a side cut, which moves
    with the text's width."""
    if o.get("cut", 1) or not o.get("cutY"):
        return "left" if o["x"] < 0 else "right", round((o["y"] + o.get("h", 0) / 2) / 24)
    return "top" if o["y"] < 0 else "bottom", round((o["x"] + o.get("w", 0) / 2) / 24)


def _cut_texts(offs, n=2):
    seen = {}
    for o in offs or []:
        g = seen.setdefault(_cut_edge(o), {"times": set()})
        g["times"].add(o["t"])
        g["text"] = o["s"]
    return [{"text": g["text"], "edge": k[0], "at": k[1] * 24, "samples": len(g["times"])}
            for k, g in seen.items() if len(g["times"]) >= n]


if "active" in R:
    report["texts_cut_off_in_play"] = _cut_texts(R["active"].get("text_off_view"))
    C["text_inside_view_in_play"] = not report["texts_cut_off_in_play"]
    if R["active"].get("end_off_view") is not None:
        report["texts_cut_off_on_endcard"] = R["active"]["end_off_view"]
        C["endcard_text_inside_view"] = not R["active"]["end_off_view"]
    # a game that reports several payoffs (qa().payoffs) must score each "best" beat on its own one
    if len(R["active"].get("payoff_keys") or []) > 1:
        loose = [n for n, trig in getattr(bot, "STORYBOARD", []) if "best" in trig and "payoff" not in trig]
        C["story_beats_score_own_payoff"] = not loose
        if loose:
            report["story_beats_without_own_payoff"] = loose
for k, r in R.items():
    # an end card the run never reached was never read: its text checks fail instead of passing empty
    if k.startswith("lang_") and "default_text_leaks" in r:
        C[f"{k}_no_default_language_text"] = not r["default_text_leaks"] and not r.get("end_error")
    if k.startswith("lang_") and "text_off_view" in r:
        C[f"{k}_text_inside_view"] = not r["text_off_view"] and not r.get("end_error")
if "views" in R:
    C["tall_screen_no_seam"] = not R["views"]["seams"].get("tall")
C["zero_network_requests"] = all(not r.get("requests") for r in R.values())
C["no_console_errors"] = all(not r.get("errors") for r in R.values())
# size: meta's HTML <= 2 MB, google's ZIP <= 5 MB, every other built network's deliverable <= 5 MB
import zipfile
for net in API:
    if not built(net):
        continue
    d = root / "dist" / net
    z = d / f"{root.name}-{net}.zip"
    if net == "meta":
        f, limit = d / "index.html", 2 * MB
    elif net == "google":
        f, limit = z, 5 * MB
    elif net == "ironsource":
        f, limit = d / "index.html", 4 * MB
    else:
        f, limit = (z if z.exists() else d / "index.html"), 5 * MB
    if f.exists():
        report["sizes"][net] = f.stat().st_size
        C[f"{net}_size_ok"] = f.stat().st_size <= limit
    if net in ("google", "liftoff", "pangle", "meta") and z.exists():
        names = zipfile.ZipFile(z).namelist()
        ok = "index.html" in names
        if net == "pangle":
            try:
                ok = ok and "playable_orientation" in json.loads(zipfile.ZipFile(z).read("config.json"))
            except (KeyError, ValueError):
                ok = False
        C[f"package_ok_{net}"] = ok
for player in ("fail", "hold"):
    if player in only and player not in R:
        print(f"NOTE {player}: not tested, qa_bot.py defines no {player}()")
full = only == set(ap.get_default("only").split(","))
name = "report.json" if full else "report_" + "+".join(sorted(only)) + ".json"
(qa_dir / name).write_text(json.dumps(report, indent=2))
for k, v in C.items():
    print(("PASS " if v else "FAIL ") + k)
for name, r in R.items():
    print(f"{name}: result={r.get('result')} endcard_at={r.get('endcard_at')} calls={r.get('calls')} "
          f"errors={len(r.get('errors', []))} requests={len(r.get('requests', []))}")
sys.exit(0 if all(C.values()) else 1)
