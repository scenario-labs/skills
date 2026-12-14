"""Check every skin cell of a project against its base build.

Usage: python3 skin_check.py <project_dir> [--shots story_2-core-loop,story_3-payoff,story_5-end-card]

Run it after variants.py. For each variant of variants.json that has a "skin", it compares the cell in
variants/<project>-<name>/ with the project's own build and writes variants/skin_check.json, skin_check.md and
skins.jpg (the base and every skin side by side at the same storyboard moments).

Fails (exit 1):
  same_sheets      a reskinned sheet has the animations, views and frame counts of the base sheet. A sheet the
                   manifest declares that sheets.js does not hold (missing or unreadable file) fails
  same_size        each reskinned sprite's frame, and each cut-out, keeps its proportions (within 15%): the game's
                   hit areas and layout were tuned for the base sizes. A cut-out named in skin.json "size_ok"
                   ({"cannon": "why, and what compensates"}) is reported as a warning instead
  same_layout      a full-frame picture (a plate) keeps its structure: the edges of the base picture are still
                   where they were (score >= 0.35; an edit that moved the road scores near 0)
  same_game        the careful bot and the careless bot end the same way as in the base build, and the careful
                   bot's run is within 15% of the base length (a skin changes no rule). A base or cell without
                   both runs and the careful run's length (a --no-qa build, a project never QA'd) fails
  teams_apart      pairs listed in variants.json "skin_check": {"pairs": [["blue", "red"]]} stay at least 40
                   degrees of hue apart, or 25 points of lightness. A name is a web image (a sprite sheet), or
                   "palette:<key>" for a color the game draws in code: the cell's GAME_CFG.palette value, from
                   skin.json "cfg" with the cell's own "cfg" over it. A name that resolves to neither fails
Warns:
  stands_out       every sprite sheet still reads against the plate, by lightness (contrast at least 1.25) or by
                   color (mean color at least 70 apart in RGB), and its contrast is at least 60% of the base's
  no_new_art       a skin that replaces no file (palette and weather only)
"""
import argparse
import colorsys
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--shots", default=None, help="comma list of qa/story_<name>.png names for skins.jpg")
args = ap.parse_args()
root = Path(args.project).resolve()
spec = json.loads((root / "variants.json").read_text(encoding="utf-8"))
opts = spec.get("skin_check") or {}
cells = [v for v in spec["variants"] if v.get("skin")]
assert cells, "variants.json has no variant with a \"skin\""


def manifest(d):
    return json.loads((d / "assets" / "manifest.json").read_text(encoding="utf-8"))


def sheets_js(d, man):
    """(PA_SHEETS of a build, problem): a sheet the manifest declares and sheets.js lacks is a problem, never "no
    sheets", so an unreadable file cannot pass same_sheets."""
    declared = {e["name"] for e in man.get("sheets", [])}
    p = d / "assets" / "web" / "sheets.js"
    try:
        m = re.search(r"window\.PA_SHEETS\s*=\s*(\{.*\});?\s*$", p.read_text(encoding="utf-8").strip(), flags=re.S)
        sheets = json.loads(m.group(1)) if m else None
    except (OSError, ValueError):
        sheets = None
    if not isinstance(sheets, dict):
        return {}, (f"{p.relative_to(root)} is missing or unreadable" if declared else None)
    missing = sorted(declared - set(sheets))
    return sheets, (f"{p.relative_to(root)} has no entry for {missing}" if missing else None)


def web(d, name):
    for ext in ("webp", "png", "jpg"):
        p = d / "assets" / "web" / f"{name}.{ext}"
        if p.exists():
            return Image.open(p).convert("RGBA")
    return None


def edges(img):
    g = np.asarray(img.convert("L").resize((180, 320)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32)
    gx, gy = np.abs(np.diff(g, axis=1))[:-1, :], np.abs(np.diff(g, axis=0))[:, :-1]
    m = np.hypot(gx, gy)
    m = (255.0 * m / max(float(m.max()), 1e-6)).astype(np.uint8)
    e = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(2.0)), dtype=np.float32)
    return e - e.mean()


def layout_score(a, b):
    ea, eb = edges(a), edges(b)
    den = float(np.sqrt((ea * ea).sum() * (eb * eb).sum()))
    return round(float((ea * eb).sum()) / den, 3) if den else 0.0


def mean_color(img):
    a = np.asarray(img, dtype=np.float32)
    w = a[..., 3:4] / 255.0
    if w.sum() < 1:
        return (0.0, 0.0, 0.0)
    return tuple(float(x) for x in (a[..., :3] * w).sum(axis=(0, 1)) / w.sum())


def luminance(rgb):
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(c1, c2):
    a, b = sorted((luminance(c1), luminance(c2)), reverse=True)
    return round((a + 0.05) / (b + 0.05), 2)


def css_rgb(value):
    """An (r, g, b) tuple from "#rgb", "#rrggbb", "#rrggbbaa" or "rgb(a)(r, g, b[, a])", else None."""
    if not isinstance(value, str):
        return None
    v = value.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(float(int(h[i:i + 2], 16)) for i in (0, 2, 4))
    m = re.fullmatch(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*[\d.]+\s*)?\)", v)
    return tuple(float(m.group(i)) for i in (1, 2, 3)) if m else None


def cell_palette(sj, v):
    """The palette a skin cell runs with: skin.json "cfg" "palette", with the cell's own "cfg" "palette" over it."""
    pal = dict(((sj.get("cfg") or {}).get("palette")) or {})
    pal.update(((v.get("cfg") or {}).get("palette")) or {})
    return pal


def team_color(d, name, pal):
    """The mean color of a pair member: a web image, or "palette:<key>" from the cell's palette."""
    if name.startswith("palette:"):
        return css_rgb(pal.get(name[len("palette:"):]))
    img = web(d, name)
    return None if img is None else mean_color(img)


def hue_light(rgb):
    h, l, s = colorsys.rgb_to_hls(*(c / 255.0 for c in rgb))
    return h * 360.0, l * 100.0, s


def bot_runs(d):
    """The active and fail runs of the newest QA report that has both, read from that one report so two builds'
    runs are never mixed. {} when no report has both."""
    for p in sorted((d / "qa").glob("report*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        runs = json.loads(p.read_text(encoding="utf-8")).get("runs", {})
        if "active" in runs and "fail" in runs:
            out = {k: {"result": runs[k].get("result"), "endcard_at": runs[k].get("endcard_at")} for k in ("active", "fail")}
            out["report"] = p.name
            return out
    return {}


base_man, base_runs = manifest(root), bot_runs(root)
base_sheets, base_sheets_problem = sheets_js(root, base_man)
plate_names = [e["name"] for e in base_man.get("images", []) if e.get("size")]
plate_name = opts.get("plate") or (plate_names[0] if plate_names else None)
base_plate = web(root, plate_name) if plate_name else None
report, failed = [], False
for v in cells:
    d = root / "variants" / f"{root.name}-{v['name']}"
    row = {"variant": v["name"], "skin": v["skin"], "checks": {}, "warnings": [], "details": {}}
    report.append(row)
    if not (d / "dist").exists():
        row["checks"]["built"] = False
        failed = True
        continue
    C, D = row["checks"], row["details"]
    man = manifest(d)
    sh, sh_problem = sheets_js(d, man)
    sj = json.loads((root / "skins" / v["skin"] / "skin.json").read_text(encoding="utf-8"))
    size_ok = sj.get("size_ok") or {}  # {"cannon": "why its proportions may differ, and what compensates"}
    changed = sorted({e["name"] for k in ("images", "sheets", "audio") for e in man.get(k, []) if e.get("skin")})
    D["replaced"] = changed
    if not changed:
        row["warnings"].append("no_new_art: palette and weather only")
    # sheets: same animations, same frame proportions
    C["same_sheets"], C["same_size"] = True, True
    for who, problem in (("base", base_sheets_problem), ("skin", sh_problem)):
        if problem:
            C["same_sheets"] = False
            D[f"sheets_{who}"] = problem
    for name, b in base_sheets.items():
        s = sh.get(name)
        if not s:
            C["same_sheets"] = False
            D[f"sheet_{name}"] = "missing"
            continue
        same = {a: (x["frames"], sorted(x["views"])) for a, x in b["anims"].items()} == \
               {a: (x["frames"], sorted(x["views"])) for a, x in s["anims"].items()}
        C["same_sheets"] &= same
        dw, dh = s["w"] / b["w"], s["h"] / b["h"]
        D[f"sheet_{name}"] = {"frame": [s["w"], s["h"]], "base": [b["w"], b["h"]]}
        if abs(dw / dh - 1) > 0.15 or abs(dh - 1) > 0.15:
            C["same_size"] = False
            D[f"sheet_{name}"]["problem"] = "frame proportions changed by more than 15%"
    # images: plates keep their structure, cut-outs keep their proportions
    C["same_layout"] = True
    for e in man.get("images", []):
        if not e.get("skin"):
            continue
        a, b = web(root, e["name"]), web(d, e["name"])
        if a is None or b is None:
            continue
        if e.get("size"):
            sc = layout_score(a, b)
            D[f"layout_{e['name']}"] = sc
            C["same_layout"] &= sc >= 0.35
        else:
            ra, rb = a.width / a.height, b.width / b.height
            D[f"shape_{e['name']}"] = {"base": [a.width, a.height], "skin": [b.width, b.height]}
            if abs(rb / ra - 1) > 0.15:
                if e["name"] in size_ok:
                    D[f"shape_{e['name']}"]["accepted"] = size_ok[e["name"]]
                    row["warnings"].append(f"size_ok: {e['name']}: {size_ok[e['name']]}")
                else:
                    C["same_size"] = False
                    D[f"shape_{e['name']}"]["problem"] = "proportions changed by more than 15%"
    # readability against the plate
    plate = web(d, plate_name) if plate_name else None
    if plate is not None and base_plate is not None:
        pc, bpc = mean_color(plate), mean_color(base_plate)
        for name in sh:
            if name in opts.get("skip_contrast", []):
                continue
            s_img, b_img = web(d, name), web(root, name)
            if s_img is None or b_img is None:
                continue
            mc = mean_color(s_img)
            k, kb = contrast(mc, pc), contrast(mean_color(b_img), bpc)
            dist = round(float(np.sqrt(sum((x - y) ** 2 for x, y in zip(mc, pc)))))
            D[f"contrast_{name}"] = {"skin": k, "base": kb, "color_distance": dist}
            # a sprite reads by lightness or by color: warn only when it has neither
            if (k < 1.25 and dist < 70) or k < 0.6 * kb:
                row["warnings"].append(f"stands_out: {name} has contrast {k} and color distance {dist} "
                                       f"with the plate (base contrast {kb})")
    pairs = opts.get("pairs") or []
    if pairs:
        C["teams_apart"] = True
        pal = cell_palette(sj, v)
        for x, y in pairs:
            cx, cy = team_color(d, x, pal), team_color(d, y, pal)
            if cx is None or cy is None:
                # a pair the check cannot see would pass silently: fail it and say which name is missing
                C["teams_apart"] = False
                D[f"pair_{x}_{y}"] = {"problem": "no web image or palette color for "
                                      + ", ".join(n for n, c in ((x, cx), (y, cy)) if c is None)}
                continue
            (hx, lx, _), (hy, ly, _) = hue_light(cx), hue_light(cy)
            dh = min(abs(hx - hy), 360 - abs(hx - hy))
            D[f"pair_{x}_{y}"] = {"hue_apart": round(dh), "lightness_apart": round(abs(lx - ly))}
            C["teams_apart"] &= dh >= 40 or abs(lx - ly) >= 25
    # the same game
    runs = bot_runs(d)
    D["runs"] = {"base": base_runs, "skin": runs}
    # no evidence is a failure: a --no-qa cell or an un-QA'd base would otherwise pass without a comparison
    lacking = [f"{who} {k}" for who, rs in (("base", base_runs), ("skin", runs)) for k in ("active", "fail")
               if rs.get(k, {}).get("result") is None]
    lacking += [f"{who} active length" for who, rs in (("base", base_runs), ("skin", runs))
                if not rs.get("active", {}).get("endcard_at")]
    if lacking:
        C["same_game"] = False
        D["same_game"] = "no QA evidence for " + ", ".join(lacking) + \
            ": run qa.py on the project and variants.py without --no-qa"
    else:
        a, b = base_runs["active"]["endcard_at"], runs["active"]["endcard_at"]
        C["same_game"] = all(runs[k]["result"] == base_runs[k]["result"] for k in ("active", "fail")) \
            and abs(b / a - 1) <= 0.15
    failed |= not all(C.values())

# side by side: the base and every skin at the same storyboard moments
shots = args.shots.split(",") if args.shots else None
if shots is None:
    have = [p.stem for p in sorted((root / "qa").glob("story_*.png"))]
    pick = [n for n in have if any(t in n for t in ("core-loop", "payoff", "boss", "end-card")) and "idle" not in n]
    shots = (pick or have)[:4]
cols = [("base", root)] + [(v["skin"], root / "variants" / f"{root.name}-{v['name']}") for v in cells]
W, PAD, HEAD = 300, 10, 34
tiles = []
for n in shots:
    line = []
    for label, d in cols:
        p = d / "qa" / f"{n}.png"
        line.append(Image.open(p).convert("RGB") if p.exists() else None)
    tiles.append(line)
ref = next((t for line in tiles for t in line if t is not None), None)
if ref is not None:
    H = round(W * ref.height / ref.width)
    sheet = Image.new("RGB", (PAD + len(cols) * (W + PAD), HEAD + len(shots) * (H + PAD)), (24, 26, 32))
    dr = ImageDraw.Draw(sheet)
    for i, (label, _) in enumerate(cols):
        dr.text((PAD + i * (W + PAD) + 4, 10), label, fill=(255, 255, 255))
    for r, line in enumerate(tiles):
        for i, t in enumerate(line):
            if t is not None:
                sheet.paste(t.resize((W, H)), (PAD + i * (W + PAD), HEAD + r * (H + PAD)))
    sheet.save(root / "variants" / "skins.jpg", quality=86)

(root / "variants" / "skin_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
lines = ["| Variant | Skin | Replaced | Checks | Warnings |", "|---|---|---|---|---|"]
for r in report:
    bad = [k for k, ok in r["checks"].items() if not ok]
    lines.append(f"| {r['variant']} | {r['skin']} | {', '.join(r['details'].get('replaced', [])) or 'nothing'} | "
                 f"{'ok' if not bad else 'FAILED: ' + ', '.join(bad)} | {'; '.join(r['warnings']) or ''} |")
(root / "variants" / "skin_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
print(f"side by side: {root / 'variants' / 'skins.jpg'}")
sys.exit(1 if failed else 0)
