"""Tune a genre preset's difficulty: play it headless with a good bot and a careless bot, move the difficulty
multipliers until the good bot wins and the careless bot loses narrowly, and write the values into config.json.

Usage: python3 tune.py <project_dir> [--speed 8] [--rounds 7] [--dry] [--variant NAME]

Needs a preset project (assets/presets/<genre>/ copied, config.json filled, assets prepared) with qa_bot.py, whose
active(snap, t) and fail(snap, t) are the good and the careless player. config.json has a "tune" block:

  "tune": {"speed": 8, "knobs": [
     {"path": "difficulty.good", "bot": "active", "lo": 0.6, "hi": 1.8, "target": [0.04, 0.3]},
     {"path": "difficulty.careless", "bot": "fail", "lo": 0.6, "hi": 2.5, "target": [-0.35, -0.02]}]}

Each knob is a config value where higher is harder, tuned by bisection on its bot's result margin. The game reports
the margin in its "result" event: > 0 a win (how much was left over), < 0 a loss (how much the other side had left).
Every knob of a preset acts on one bot only (good players get one multiplier, careless ones the other), so the
knobs are tuned side by side, one game per bot per round, then both bots play once more with the final values.

The project is built once (web only); each try sets its values through window.PRESET_CONFIG at load, so nothing is
rebuilt per try. Writes the values into config.json (not with --dry) and qa/tune.json. Run qa.py afterwards: tuning
plays fast and coarse, qa.py --speed 2 is the check that counts. A page error stops the run at once and prints it:
a config the engine cannot run is fixed first, never tuned around.

--variant NAME, run on the base project, tunes one cell of variants.json in the folder variants.py built for it
(variants/<project>-NAME/, with that cell's prepared skin art and its own dist/web): the cell's "preset" overrides
apply first, the report is that folder's qa/tune_<NAME>.json, and no config.json is written. It prints the tuned
values as the "preset" to put in that cell's variants.json entry. A cell's folder links or copies the base
config.json, so tune.py refuses to write one there without --variant.
"""
import argparse
import glob
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path


def get(d, path):
    for k in path.split("."):
        d = d[k]
    return d


def start_value(cfg, k):
    """The knob's value in config.json; a knob the config leaves to the game's defaults starts midway."""
    try:
        return get(cfg, k["path"])
    except (KeyError, TypeError):
        return (k["lo"] + k["hi"]) / 2


def deep_merge(base, over):
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            deep_merge(base[k], v)
        else:
            base[k] = v
    return base


def variant_preset(root, name):
    vfile = root / "variants.json"
    if not vfile.exists():
        sys.exit("--variant needs variants.json in the project")
    cells = {v["name"]: v for v in json.loads(vfile.read_text(encoding="utf-8")).get("variants", [])}
    if name not in cells:
        sys.exit(f"unknown variant {name}; variants.json has {', '.join(cells) or 'none'}")
    return cells[name].get("preset") or {}


def is_cell_mirror(root, cfg_path):
    # variants.py links config.json into each cell, or copies it where links are refused and lists it in .copies.json
    if cfg_path.is_symlink():
        return True
    rec = root / ".copies.json"
    return rec.exists() and "config.json" in json.loads(rec.read_text(encoding="utf-8"))


def put(d, path, v):
    ks = path.split(".")
    for k in ks[:-1]:
        d = d.setdefault(k, {})
    d[ks[-1]] = v


# set the tried values on window.PRESET_CONFIG as the page assigns it, before the game reads it
OVERRIDE = """
(function (ov) {
  var held;
  Object.defineProperty(window, 'PRESET_CONFIG', { configurable: true,
    get: function () { return held; },
    set: function (c) {
      Object.keys(ov).forEach(function (p) {
        var ks = p.split('.'), o = c;
        for (var i = 0; i < ks.length - 1; i++) o = o[ks[i]] = o[ks[i]] || {};
        o[ks[ks.length - 1]] = ov[p];
      });
      held = c;
    } });
})(%s);
"""


def chromium(pw):
    try:
        return pw.chromium.launch()
    except Exception:
        caches = [Path.home() / "Library/Caches/ms-playwright", Path.home() / ".cache/ms-playwright"]
        exe = sorted(p for c in caches for p in glob.glob(str(c / "chromium_headless_shell-*/*/chrome-headless-shell")))
        if not exe:
            raise
        return pw.chromium.launch(executable_path=exe[-1])


def play(browser, jobs, page_url, speed, bot):
    """Play several games side by side, one per job {bot, values}; returns each job's result event data. Every game
    loads paused and starts only once all are ready, so a slow page never lets another reach its idle ending."""
    vw, vh = 405, 720
    origin = (vw * 0.5, vh * 0.78)
    live = []
    for j in jobs:
        ctx = browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=1)
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
        page.add_init_script(f"window.__QA = {{ speed: {speed}, pause: true }};" + OVERRIDE % json.dumps(j["values"]))
        page.goto(page_url)
        try:
            page.wait_for_function("typeof window.__qa === 'function'", timeout=15000)
        except Exception:
            if not errors:
                raise
            sys.exit(f"STOPPED: the game threw a page error while loading with {j['bot']} bot values "
                     f"{j['values']}:\n  {errors[0]}\nFix config.json (or parts.js), then rerun.")
        live.append({"job": j, "ctx": ctx, "page": page, "pressed": False, "out": None, "errors": errors,
                     "policy": getattr(bot, j["bot"])})
    for L in live:
        L["page"].evaluate("window.__QA.pause = false")
    while any(L["out"] is None for L in live):
        for L in live:
            if L["out"] is not None:
                continue
            if L["errors"]:
                # a game that throws cannot be tuned: stop at once instead of bisecting on a broken result
                sys.exit(f"STOPPED: the game threw a page error with {L['job']['bot']} bot values "
                         f"{L['job']['values']}:\n  {L['errors'][0]}\nFix config.json (or parts.js), then rerun.")
            page = L["page"]
            s = page.evaluate("[window.__qa(), window.__events.filter(e => e.name === 'result' || e.name === 'endcard'), PA.realTime]")
            snap, evs, t = s
            res = next((e for e in evs if e["name"] == "result"), None)
            if res or any(e["name"] == "endcard" for e in evs) or t > 90:
                L["out"] = (res or {}).get("data") or {"result": None, "margin": None}
                L["out"]["t"] = res and res["t"]
                continue
            act = L["policy"](snap, t)
            m = page.mouse
            if act and "click" in act:
                if L["pressed"]:
                    m.up(); L["pressed"] = False
                m.click(*act["click"])
            elif act and "tap_rel" in act:
                if L["pressed"]:
                    m.up(); L["pressed"] = False
                m.click(vw * act["tap_rel"][0], vh * act["tap_rel"][1])
            elif act and "drag" in act:
                if L["pressed"]:
                    m.up(); L["pressed"] = False
                (x1, y1), (x2, y2) = act["drag"]
                m.move(x1, y1); m.down(); m.move(x2, y2, steps=6); m.up()
            elif act and "path" in act:
                # one press through several points, as qa.py does (word wheels, drawn paths)
                if L["pressed"]:
                    m.up(); L["pressed"] = False
                pts = act["path"]
                m.move(*pts[0]); m.down()
                for pt in pts[1:]:
                    m.move(*pt, steps=8)
                m.up()
            elif act and "move" in act:
                r = 70 * snap.get("scale", 0.5625)
                if not L["pressed"]:
                    m.move(*origin); m.down(); L["pressed"] = True
                m.move(origin[0] + act["move"][0] * r, origin[1] + act["move"][1] * r)
            elif L["pressed"]:
                m.up(); L["pressed"] = False
        live[0]["page"].wait_for_timeout(8)
    for L in live:
        L["ctx"].close()
    return [L["out"] for L in live]


def in_band(m, k):
    return m is not None and k["target"][0] <= m <= k["target"][1]


def limit_note(k, v, done):
    """Why a knob that left its band stopped: the hard end (hi) or the easy end (lo), in either order, else None.
    "Near" is within 2% of the span from an end, measured as a distance so lo > hi (more spare is easier) works."""
    if done:
        return None
    near = 0.02 * abs(k["hi"] - k["lo"])
    if abs(v - k["hi"]) <= near:
        return (f"{k['path']} ran into its hard end hi = {k['hi']}: still too easy, move hi further from lo "
                f"({k['lo']}) in tune.knobs and rerun")
    if abs(v - k["lo"]) <= near:
        return (f"{k['path']} ran into its easy end lo = {k['lo']}: still too hard, move lo further from hi "
                f"({k['hi']}) in tune.knobs and rerun")
    return f"{k['path']} outside {k['target']}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--speed", type=float, default=None, help="game speed (default: config tune.speed or 8)")
    ap.add_argument("--rounds", type=int, default=7)
    ap.add_argument("--dry", action="store_true", help="report only; leave config.json alone")
    ap.add_argument("--variant", default=None, help="tune this cell of variants.json; config.json stays as it is")
    args = ap.parse_args()
    root = Path(args.project).resolve()
    cfg_path = root / "config.json"
    if not args.variant and not args.dry and is_cell_mirror(root, cfg_path):
        sys.exit(f"{cfg_path} is a variants.py cell's link or copy of the base project's config.json: writing it "
                 "would change the base or be lost. Run tune.py on the base project with --variant <name>.")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    if args.variant:
        cfg = deep_merge(cfg, variant_preset(root, args.variant))
        cell = root / "variants" / f"{root.name}-{args.variant}"
        if not (cell / "config.json").exists():
            sys.exit(f"no cell folder {cell}: run variants.py --only {args.variant} first, then tune it")
        for f in ("config.json", "variants.json"):  # where links are refused the cell holds copies: they must be current
            if not (cell / f).is_symlink() and (cell / f).read_bytes() != (root / f).read_bytes():
                sys.exit(f"{cell / f} is an older copy of the project's {f}: "
                         f"run variants.py --only {args.variant} again, then tune it")
        root = cell  # build and play the cell's own page: its skin art, and never another cell's dist/web
    spec = cfg.get("tune") or {}
    knobs = spec.get("knobs") or []
    assert knobs, "config.json has no tune.knobs"
    speed = args.speed or spec.get("speed", 8)
    skill = Path(__file__).resolve().parent
    bspec = importlib.util.spec_from_file_location("qa_bot", root / "qa_bot.py")
    bot = importlib.util.module_from_spec(bspec)
    bspec.loader.exec_module(bot)
    subprocess.run([sys.executable, str(skill / "build.py"), str(root), "--networks", "web"]
                   + (["--variant", args.variant] if args.variant else []), check=True, stdout=subprocess.DEVNULL)
    page_url = (root / "dist" / "web" / "index.html").as_uri()

    values = {k["path"]: start_value(cfg, k) for k in knobs}
    state = {k["path"]: {"lo": k["lo"], "hi": k["hi"], "done": False} for k in knobs}
    log = []
    from playwright.sync_api import sync_playwright  # here, so the helpers above import without it

    with sync_playwright() as pw:
        browser = chromium(pw)
        for rnd in range(args.rounds):
            todo = [k for k in knobs if not state[k["path"]]["done"]]
            if not todo:
                break
            outs = play(browser, [{"bot": k["bot"], "values": values} for k in todo], page_url, speed, bot)
            for k, out in zip(todo, outs):
                p, st, m = k["path"], state[k["path"]], out.get("margin")
                log.append({"round": rnd + 1, "knob": p, "value": values[p], "bot": k["bot"], "result": out.get("result"),
                            "margin": m, "t": out.get("t")})
                print(f"round {rnd + 1}  {p} = {values[p]:<6g} {k['bot']:6s} -> {out.get('result')} margin {m}")
                if in_band(m, k):
                    st["done"] = True
                    continue
                # higher is harder: too easy (margin above the band) -> raise it; too hard -> lower it
                if m is None or m > k["target"][1]:
                    st["lo"] = values[p]
                else:
                    st["hi"] = values[p]
                values[p] = round((st["lo"] + st["hi"]) / 2, 3)
        final = play(browser, [{"bot": b, "values": values} for b in ("active", "fail")], page_url, speed, bot)
        browser.close()
    good, careless = final
    by_bot = {"active": good, "fail": careless}
    ok_bands = all(state[k["path"]]["done"] for k in knobs)
    # the final games must land in the band too: a bot's timing jitters, so one lucky round is not enough
    final_in_band = {k["path"]: in_band(by_bot[k["bot"]].get("margin"), k) for k in knobs}
    won = good.get("result") == "win"
    lost = careless.get("result") not in (None, "win")
    converged = ok_bands and all(final_in_band.values()) and won and lost
    print(f"final  {values}")
    print(f"final  active -> {good.get('result')} margin {good.get('margin')}   fail -> {careless.get('result')} margin {careless.get('margin')}")
    why = []
    for k in knobs:
        p, v = k["path"], values[k["path"]]
        note = limit_note(k, v, state[p]["done"])
        if note:
            why.append(note)
        elif not final_in_band[p]:
            why.append(f"{p} hit the band in a round but the final {k['bot']} game ended at margin "
                       f"{by_bot[k['bot']].get('margin')} (bot jitter): rerun once; if it repeats, narrow lo/hi around {v}")
    why += ([] if won else ["the good bot did not win"]) + ([] if lost else ["the careless bot did not lose"])
    print("CONVERGED" if converged else "NOT CONVERGED: " + "; ".join(why))
    (root / "qa").mkdir(exist_ok=True)
    (root / "qa" / (f"tune_{args.variant}.json" if args.variant else "tune.json")).write_text(json.dumps({"speed": speed, "values": values, "converged": converged, "log": log,
                                                       "final": {"active": good, "fail": careless}}, indent=2),
                                           encoding="utf-8")
    if converged and args.variant:
        preset = {}
        for p, v in values.items():
            put(preset, p, v)
        print(f'add to variant {args.variant} in variants.json: "preset": {json.dumps(preset)}')
    elif converged and not args.dry:
        for p, v in values.items():
            put(cfg, p, v)
        text = json.dumps(cfg, indent=2, ensure_ascii=False)
        # keep short number lists (points, ranges, targets) on one line, as the config was written
        text = re.sub(r"\[\s+([-\d.,\s]+?)\s+\]", lambda m: "[" + re.sub(r"\s+", " ", m.group(1)) + "]", text)
        cfg_path.write_text(text + "\n", encoding="utf-8")
        print("wrote", ", ".join(f"{p} = {v}" for p, v in values.items()), "into config.json")
    sys.exit(0 if converged else 1)


if __name__ == "__main__":
    main()
