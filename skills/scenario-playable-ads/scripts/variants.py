"""Build and QA every variant of a project: a reskin, a language, or another config of the same game.

Usage: python3 variants.py <project_dir> [--networks all] [--speed 2] [--only NAME,NAME] [--no-qa]

Reads <project_dir>/variants.json (references/variants.md; skins in references/variations.md):
  {"variants": [{"name": "hookB_fr", "cfg": {...GAME_CFG overrides...}, "preset": {...config.json overrides...},
                 "lang": "fr", "skin": "winter", "note": "what this cell tests"}]}
"skin" names a folder skins/<skin>/ with skin.json and, when the skin brings art,
raw/: such a cell gets its own assets/ (the project's raw files with the skin's over them, run through
prep_assets.py) instead of a link to the project's.
For each variant it makes variants/<project>-<name>/, a mirror of the project (src, assets, runtime, intake,
qa_bot.py, config.json and variants.json are linked, or copied anew each run where the system refuses links, and never edited), runs
build.py --variant <name> there, then qa.py, and writes variants/summary.json and variants/summary.md:
one row per variant with the build id of each network file, sizes and the QA result. The deliverables of variant
X are in variants/<project>-X/dist/<network>/: a ZIP is named <project>-X-<network>.zip, an HTML file is
index.html (rename it <project>-X-<network>.html on handover); the stamp's "variant" field carries X into every
analytics event, so a network report maps back to the cell.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def link(target, at):
    """A symlink to target at `at`; a copy where the system refuses one (Windows without Developer Mode).
    Returns True when it copied."""
    try:
        os.symlink(target, at)
        return False
    except OSError:
        if Path(target).is_dir():
            shutil.copytree(target, at)
        else:
            shutil.copy2(target, at)
        return True


def unlink(p):
    """Remove a link, or the copy that stands in for one."""
    if p.is_symlink() or p.is_file():
        p.unlink()
    elif p.exists():
        shutil.rmtree(p)

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--networks", default="all")
ap.add_argument("--speed", default="2")
ap.add_argument("--only", default=None, help="comma list of variant names")
ap.add_argument("--no-qa", action="store_true")
ap.add_argument("--draft", action="store_true", help="pass --draft to build.py (test builds only)")
ap.add_argument("--pack", action="store_true", help="pass --pack to build.py")
ap.add_argument("--full-qa", action="store_true",
                help="run every QA run per cell (default: only what a cell can change; see CELL_QA)")
args = ap.parse_args()
root = Path(args.project).resolve()
spec = json.loads((root / "variants.json").read_text(encoding="utf-8"))
names = [v["name"] for v in spec["variants"]]
if args.only is not None:
    wanted = [n for n in args.only.split(",") if n]
    unknown = sorted(set(wanted) - set(names))
    if unknown or not wanted:
        sys.exit(f"--only names no variant of variants.json: {unknown or args.only!r}")
    names = [n for n in names if n in wanted]
assert len(set(names)) == len(names), "variant names must be unique"
# link everything the project has except what each cell makes for itself.
# A fixed list would miss the analysis/ frames a manifest's "from" points at.
OWN = {"dist", "qa", "variants", "capture", "notes.md", ".DS_Store"}
LINKS = sorted(p.name for p in root.iterdir() if p.name not in OWN and not p.name.startswith("."))
CELL_QA = "hook,idle,active,fail,cta,lang,shots"
COPIES = ".copies.json"  # a cell's mirrors that are copies, not links: remade each run so project edits reach them
BY_NAME = {v["name"]: v for v in spec["variants"]}


def mirror(d, item, copies):
    """d/item mirrors the project's item: a link kept as it is, or a copy of this script's that it remakes."""
    target, at = root / item, d / item
    if item in copies and at.exists() and not at.is_symlink():
        unlink(at)
    copies.discard(item)
    if target.exists() and not at.exists():
        if link(target, at):
            copies.add(item)


def skin_assets(d, skin, copies):
    """A cell with a skin that brings art gets its own assets/. assets/raw is the project's
    raw files (linked) with skins/<skin>/raw/* over them, the manifest is the project's with the skin's "manifest"
    overrides (by entry name), and prep_assets.py makes assets/web and sheets.js from them, so a reskinned sheet
    gets its own frame size and anchors. Returns an error string, or None."""
    sdir = root / "skins" / skin
    sj = json.loads((sdir / "skin.json").read_text(encoding="utf-8"))
    over = sorted(p for p in (sdir / "raw").iterdir() if not p.name.startswith(".")) if (sdir / "raw").is_dir() else []
    a = d / "assets"
    if not over and not sj.get("manifest"):
        if (a / ".skin").exists():
            unlink(a)  # this cell had a skin with art before
        mirror(d, "assets", copies)
        return None
    names_over = {p.name for p in over}
    man = json.loads((root / "assets" / "manifest.json").read_text(encoding="utf-8"))
    patch = sj.get("manifest") or {}
    seen = set()
    for kind in ("images", "sheets", "audio", "fonts"):
        for e in man.get(kind, []):
            if e["name"] in patch:
                e.update(patch[e["name"]])
                seen.add(e["name"])
            if Path(e.get("src", "")).name in names_over and e.get("src", "").startswith("assets/raw/"):
                e["skin"] = skin
    unknown = sorted(set(patch) - seen)
    if unknown:
        return f"skin {skin}: \"manifest\" names entries the project does not have: {unknown}"
    used = {Path(e.get("src", "")).name for k in ("images", "sheets", "audio", "fonts") for e in man.get(k, [])}
    stray = sorted(names_over - used)
    if stray:
        return f"skin {skin}: raw files that replace nothing in assets/manifest.json: {stray}"
    # checked before the cell's assets/ is touched: a refused skin leaves no partial folder for a later run to keep
    unlink(a)
    copies.discard("assets")
    (a / "raw").mkdir(parents=True)
    for p in (root / "assets").iterdir():
        if p.name not in ("raw", "web", "manifest.json"):
            link(p, a / p.name)
    for p in (root / "assets" / "raw").iterdir():
        if p.name not in names_over:
            link(p, a / "raw" / p.name)
    for p in over:
        link(p, a / "raw" / p.name)
    (a / "manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
    (a / ".skin").write_text(skin, encoding="utf-8")
    r = subprocess.run([sys.executable, str(HERE / "prep_assets.py"), str(d)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return None if r.returncode == 0 else "prep_assets failed: " + (r.stdout + r.stderr)[-1500:]


rows = []
for name in names:
    d = root / "variants" / f"{root.name}-{name}"
    d.mkdir(parents=True, exist_ok=True)
    skin = BY_NAME[name].get("skin")
    # a rebuild drops every QA report of the earlier build (the cell is this script's), so skin_check.py never reads one
    for rep in (d / "qa").glob("report*.json"):
        rep.unlink()
    rec = d / COPIES
    copies = set(json.loads(rec.read_text(encoding="utf-8"))) if rec.exists() else set()
    for item in LINKS:
        if item == "assets" and skin:
            continue
        if item == "assets" and (d / item / ".skin").exists():
            unlink(d / item)  # this cell had a skin before
        mirror(d, item, copies)
    err = skin_assets(d, skin, copies) if skin else None
    rec.write_text(json.dumps(sorted(copies)), encoding="utf-8")
    if skin:
        if err:
            print(f"[{name}] skin FAILED: {err}")
            rows.append({"variant": name, "skin": skin, "dir": str(d.relative_to(root)), "build_ok": False,
                         "build_log": err, "note": BY_NAME[name].get("note")})
            continue
    cmd = [sys.executable, str(HERE / "build.py"), str(d), "--networks", args.networks, "--variant", name]
    if args.draft:
        cmd.append("--draft")
    if args.pack:
        cmd.append("--pack")
    # the cell's dist/ is build.py's output for this cell: the last build waits in dist.prev until this one succeeds,
    # so a refused or interrupted rebuild keeps it, and a narrower rebuild never lists the older build's files
    dist, prev = d / "dist", d / "dist.prev"
    if prev.is_dir() and not dist.exists():
        prev.rename(dist)  # an interrupted run's last good build
    elif prev.is_dir():
        shutil.rmtree(prev)
    if dist.is_dir() and not dist.is_symlink():
        dist.rename(prev)
    b = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if prev.is_dir():
        if b.returncode == 0:
            shutil.rmtree(prev)
        else:
            if dist.is_dir():
                shutil.rmtree(dist)
            prev.rename(dist)
    row = {"variant": name, "skin": skin, "dir": str(d.relative_to(root)), "build_ok": b.returncode == 0,
           "note": next((v.get("note") for v in spec["variants"] if v["name"] == name), None)}
    print(f"[{name}] build {'ok' if row['build_ok'] else 'FAILED'}")
    if not row["build_ok"]:
        row["build_log"] = (b.stdout + b.stderr)[-2000:]
    elif not args.no_qa:
        # a cell changes the hook, the art, the language, the CTA policy or the length, never the runtime's
        # container handling, so the touch-once, Replay and container-gate runs (identical in every cell, and
        # already passed by the base build) are skipped.
        qa_cmd = [sys.executable, str(HERE / "qa.py"), str(d), "--speed", args.speed]
        rep_name = "report.json"
        if not args.full_qa:
            qa_cmd += ["--only", CELL_QA]
            rep_name = "report_" + "+".join(sorted(CELL_QA.split(","))) + ".json"
        q = subprocess.run(qa_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        rp = d / "qa" / rep_name
        rep = json.loads(rp.read_text(encoding="utf-8")) if rp.exists() else {}
        checks = rep.get("checks", {})
        row.update({"qa_ok": q.returncode == 0, "passed": sum(checks.values()), "checks": len(checks),
                    "failed": [k for k, v in checks.items() if not v], "sizes": rep.get("sizes", {})})
        print(f"[{name}] qa {row['passed']}/{row['checks']}" + (f"  FAILED {row['failed']}" if row["failed"] else ""))
    # every network's build id, so the ids handed over match a network report (the web preview's alone did not)
    import re
    row["stamps"] = {}
    for page in sorted((d / "dist").glob("*/index.html")) if row["build_ok"] else []:
        m = re.search(r'window\.PA_BUILD=(\{.*?\});', page.read_text(encoding="utf-8"))
        if m:
            row["stamps"][page.parent.name] = json.loads(m.group(1))["id"]
    row["stamp"] = row["stamps"].get("web")
    rows.append(row)
out = root / "variants"
(out / "summary.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
lines = ["| Variant | Skin | Build | QA | Build ids | Note |", "|---|---|---|---|---|---|"]
for r in rows:
    qa = "skipped" if "passed" not in r else f"{r['passed']}/{r['checks']}"
    ids = ", ".join(i for n, i in sorted(r.get("stamps", {}).items()) if n != "web") or r.get("stamp")
    lines.append(f"| {r['variant']} | {r.get('skin') or ''} | {'ok' if r['build_ok'] else 'FAILED'} | {qa} | {ids} | {r.get('note') or ''} |")
(out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"summary: {out / 'summary.md'}")
sys.exit(0 if all(r["build_ok"] and r.get("qa_ok", True) for r in rows) else 1)
