"""Write placeholder assets for a genre preset project, so it builds and passes QA before the real art exists.

Usage: python3 preset_placeholders.py <project_dir> --font <OFL font, e.g. $SKILL/assets/fonts/fredoka/Fredoka-Bold.woff2>

Reads <project_dir>/assets/manifest.json: every image, audio and font entry with a "placeholder" key gets a file at
its "src" when none exists yet (stills only: never a sheet). The plate is drawn from <project_dir>/config.json, so
the path and pads (tower defense), the runway (crowd runner) or the arena (lane battle) sit where the config says. Replace each file with the
real asset (a recording frame crop, or a Scenario edit of a frame; prompts in the preset's slots.md). Never ship a
placeholder: every file written here is listed in assets/raw/.placeholders.json (path -> sha1), and build.py refuses
a network build while any of them is unchanged (only --draft builds, for tests, take them).
"""
import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--font", required=True)
a = ap.parse_args()
root = Path(a.project)
man = json.loads((root / "assets" / "manifest.json").read_text(encoding="utf-8"))
cfg_path = root / "config.json"
cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
INK = (19, 36, 77, 255)


def font(size):
    try:
        return ImageFont.truetype(a.font, size)
    except OSError:
        return ImageFont.load_default(size=size)


def rgb(h, alpha=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)


def canvas(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def eyes(d, cx, cy, r, mood=None):
    for sx in (-1, 1):
        d.ellipse((cx + sx * r - r * 0.5, cy - r * 0.5, cx + sx * r + r * 0.5, cy + r * 0.5), fill=(255, 255, 255, 255), outline=INK, width=4)
        d.ellipse((cx + sx * r - r * 0.22, cy - r * 0.2, cx + sx * r + r * 0.22, cy + r * 0.24), fill=INK)
    if mood == "sad":
        d.arc((cx - r, cy + r * 0.9, cx + r, cy + r * 2.2), 200, 340, fill=INK, width=6)
    elif mood == "happy":
        d.arc((cx - r, cy + r * 0.2, cx + r, cy + r * 1.5), 20, 160, fill=INK, width=6)


def draw_still(ph):
    s, col = ph["shape"], rgb(ph.get("color", "#ff7a4d"))
    if s == "blob":  # an enemy, a helper, a boss: body, eyes, little feet (two frames differ by the feet)
        im, d = canvas(300, 300)
        legs = ph.get("legs", 0)
        for i, fx in enumerate((-70, -25, 25, 70)):
            dy = 10 if (i + legs) % 2 else 0
            d.ellipse((150 + fx - 22, 236 - dy, 150 + fx + 22, 280 - dy), fill=shade(col, 0.7), outline=INK, width=6)
        d.ellipse((40, 60, 260, 260), fill=col, outline=INK, width=10)
        d.ellipse((80, 85, 140, 125), fill=(255, 255, 255, 120))
        eyes(d, 150, 150, 34, ph.get("mood"))
        if ph.get("crown"):
            d.polygon([(95, 70), (110, 18), (130, 55), (150, 8), (170, 55), (190, 18), (205, 70)], fill=(255, 210, 50, 255), outline=INK)
        return im
    if s == "person":  # a crowd unit, seen from behind (frame 0/1 swap the legs)
        im, d = canvas(200, 300)
        legs = ph.get("legs", 0)
        for i, fx in enumerate((-30, 30)):
            dy = 0 if ph.get("stand") else 18 if (i + legs) % 2 else 0  # stand: legs apart on one baseline (leg swap)
            d.rounded_rectangle((100 + fx - 18, 200 - dy, 100 + fx + 18, 290 - dy), 14, fill=shade(col, 0.6), outline=INK, width=6)
        d.rounded_rectangle((40, 100, 160, 230), 40, fill=col, outline=INK, width=8)
        d.ellipse((55, 18, 145, 108), fill=shade(col, 1.15), outline=INK, width=8)
        if ph.get("front"):
            eyes(d, 100, 62, 18, "happy")
        return im
    if s == "tower":  # a base and a barrel (front, up), a dome or spikes; level 2 is taller with a gold band
        lv = ph.get("level", 1)
        im, d = canvas(240, 300)
        top = 120 - (lv - 1) * 30
        d.rounded_rectangle((40, top, 200, 290), 30, fill=shade(col, 0.85), outline=INK, width=8)
        if lv > 1:
            d.rectangle((44, top + 40, 196, top + 62), fill=(255, 210, 50, 255))
        b = ph.get("barrel", "front")
        if b == "front":
            d.rounded_rectangle((110, top - 10, 236, top + 50), 24, fill=col, outline=INK, width=8)
        elif b == "up":
            d.polygon([(120, top + 20), (180, top + 40), (232, top - 80), (190, top - 100)], fill=col, outline=INK)
        elif b == "dome":
            d.ellipse((50, top - 90, 190, top + 40), fill=col, outline=INK, width=8)
        else:
            for k in range(5):
                x = 52 + k * 34
                d.polygon([(x, top + 10), (x + 17, top - 70), (x + 34, top + 10)], fill=col, outline=INK)
        return im
    if s == "castle":  # a lane battle tower in its side's color; main: bigger, with a crown; wide: a side-view base
        wide = ph.get("wide")
        im, d = canvas(320 if wide else 240, 300)
        W = im.width
        top = 70 if ph.get("main") else 100
        d.rounded_rectangle((30, top, W - 30, 290), 24, fill=shade(col, 0.9), outline=INK, width=8)
        for k in range(4 if wide else 3):  # battlements
            x = 30 + k * ((W - 60) / (3.4 if wide else 2.4))
            d.rectangle((x, top - 34, x + 40, top + 4), fill=shade(col, 0.9), outline=INK, width=6)
        d.rounded_rectangle((W / 2 - 34, 200, W / 2 + 34, 290), 30, fill=shade(col, 0.5), outline=INK, width=6)
        d.rectangle((W / 2 - 40, top + 30, W / 2 + 40, top + 60), fill=(255, 255, 255, 180))
        if ph.get("main"):
            d.polygon([(W / 2 - 50, top - 40), (W / 2 - 34, top - 90), (W / 2 - 12, top - 56), (W / 2, top - 100),
                       (W / 2 + 12, top - 56), (W / 2 + 34, top - 90), (W / 2 + 50, top - 40)], fill=(255, 210, 50, 255), outline=INK)
        return im
    if s == "rubble":  # a fallen tower: a low pile of stones
        im, d = canvas(260 if ph.get("main") else 220, 140)
        for k, (x, y, r) in enumerate(((60, 90, 40), (120, 80, 48), (180, 95, 36), (95, 110, 30), (150, 112, 30))):
            d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), fill=shade(col, 0.8 + 0.08 * (k % 3)), outline=INK, width=5)
        return im
    if s == "card":  # a card's art, frame only: the cost badge and name are drawn in code
        im, d = canvas(150, 190)
        d.rounded_rectangle((4, 4, 146, 186), 18, fill=col, outline=INK, width=6)
        d.ellipse((25, 35, 125, 135), fill=shade(col, 1.25), outline=INK, width=6)
        d.text((75, 88), ph.get("text", "?"), fill=(255, 255, 255, 255), font=font(70), anchor="mm", stroke_width=5, stroke_fill=INK)
        return im
    if s == "fireball":
        im, d = canvas(160, 160)
        for r, k in ((70, 0.7), (52, 1.0), (30, 1.3)):
            d.ellipse((80 - r, 80 - r, 80 + r, 80 + r), fill=shade(col, k))
        return im
    if s == "drop":  # an energy drop
        im, d = canvas(128, 128)
        d.polygon([(64, 6), (106, 70), (22, 70)], fill=col)
        d.ellipse((22, 40, 106, 122), fill=col, outline=INK, width=6)
        d.ellipse((44, 60, 64, 84), fill=(255, 255, 255, 150))
        return im
    if s == "crown":
        im, d = canvas(128, 128)
        d.polygon([(10, 100), (16, 30), (42, 64), (64, 18), (86, 64), (112, 30), (118, 100)], fill=col, outline=INK)
        d.rectangle((14, 96, 114, 118), fill=shade(col, 0.8), outline=INK, width=5)
        return im
    if s == "chest":  # the objective
        im, d = canvas(320, 260)
        d.rounded_rectangle((20, 90, 300, 250), 30, fill=col, outline=INK, width=10)
        d.pieslice((20, 10, 300, 170), 180, 360, fill=shade(col, 1.15), outline=INK, width=10)
        d.ellipse((130, 120, 190, 180), fill=(255, 255, 255, 255), outline=INK, width=6)
        return im
    if s == "coin":
        im, d = canvas(128, 128)
        d.ellipse((6, 6, 122, 122), fill=col, outline=(160, 100, 0, 255), width=10)
        d.text((64, 66), "$", fill=(160, 100, 0, 255), font=font(70), anchor="mm")
        return im
    if s == "heart":
        im, d = canvas(128, 128)
        d.ellipse((8, 14, 68, 74), fill=col, outline=INK, width=6)
        d.ellipse((60, 14, 120, 74), fill=col, outline=INK, width=6)
        d.polygon([(12, 56), (64, 120), (116, 56)], fill=col)
        return im
    if s == "panel":  # a blank gate or card panel; numbers and icons are drawn in code
        im, d = canvas(400, 300)
        d.rounded_rectangle((10, 10, 390, 290), 40, fill=col[:3] + (200,), outline=(255, 255, 255, 255), width=12)
        d.rounded_rectangle((40, 30, 360, 90), 30, fill=(255, 255, 255, 70))
        return im
    if s == "icon":  # an icon for an icon gate (weapon, character, skin)
        im, d = canvas(200, 200)
        d.ellipse((10, 10, 190, 190), fill=col, outline=INK, width=10)
        d.text((100, 104), ph.get("text", "?"), fill=(255, 255, 255, 255), font=font(110), anchor="mm", stroke_width=6, stroke_fill=INK)
        return im
    if s == "barrel":
        im, d = canvas(240, 240)
        d.ellipse((10, 10, 230, 230), fill=col, outline=INK, width=12)
        for r in (70, 40):
            d.ellipse((120 - r, 120 - r, 120 + r, 120 + r), outline=shade(col, 0.6), width=10)
        d.line((30, 120, 210, 120), fill=shade(col, 0.6), width=10)
        return im
    if s == "saw":
        im, d = canvas(260, 260)
        pts = []
        for k in range(32):
            ang = k / 32 * math.tau
            r = 125 if k % 2 else 98
            pts.append((130 + r * math.cos(ang), 130 + r * math.sin(ang)))
        d.polygon(pts, fill=col, outline=INK)
        d.ellipse((100, 100, 160, 160), fill=INK)
        return im
    if s == "wall":
        im, d = canvas(400, 240)
        for row in range(3):
            for k in range(5):
                x = k * 84 - (42 if row % 2 else 0)
                d.rectangle((x + 4, row * 78 + 4, x + 80, row * 78 + 74), fill=col, outline=INK, width=6)
        return im
    if s == "flag":
        im, d = canvas(160, 220)
        d.rectangle((20, 10, 34, 215), fill=INK)
        for r in range(4):
            for k in range(4):
                if (r + k) % 2 == 0:
                    d.rectangle((34 + k * 30, 10 + r * 24, 64 + k * 30, 34 + r * 24), fill=(0, 0, 0, 255))
                else:
                    d.rectangle((34 + k * 30, 10 + r * 24, 64 + k * 30, 34 + r * 24), fill=(255, 255, 255, 255))
        return im
    if s == "jar":  # an empty glass container, seen from the front (sort)
        im, d = canvas(200, 300)
        d.rounded_rectangle((14, 40, 186, 292), 40, fill=col[:3] + (90,), outline=(255, 255, 255, 235), width=8)
        d.rounded_rectangle((28, 60, 44, 250), 8, fill=(255, 255, 255, 110))
        d.ellipse((24, 22, 176, 62), outline=(255, 255, 255, 235), width=8)
        return im
    if s == "hole":  # a gap in a runway, seen from the camera (crowd runner)
        im, d = canvas(400, 140)
        d.rounded_rectangle((6, 6, 394, 134), 30, fill=col, outline=shade(col, 1.6), width=8)
        d.rectangle((20, 70, 380, 128), fill=shade(col, 0.6))
        return im
    if s == "gem":  # an XP gem (survivor)
        im, d = canvas(128, 160)
        d.polygon([(64, 6), (120, 60), (64, 154), (8, 60)], fill=col, outline=INK)
        d.polygon([(64, 6), (92, 60), (64, 60)], fill=(255, 255, 255, 150))
        return im
    # sort puzzle: a glossy ball, a hex nut seen from the front (light gray: the engine tints it per color),
    # a bolt on its base plate, a lid
    if s == "ball":
        im, d = canvas(200, 184)
        d.ellipse((8, 8, 192, 176), fill=col, outline=INK, width=8)
        d.ellipse((44, 30, 100, 74), fill=(255, 255, 255, 150))
        return im
    if s == "nut":
        im, d = canvas(240, 108)
        d.polygon([(30, 6), (210, 6), (236, 54), (210, 102), (30, 102), (4, 54)], fill=col, outline=INK)
        for x in (80, 160):
            d.line((x, 8, x, 100), fill=shade(col, 0.75), width=6)
        d.rectangle((10, 18, 230, 30), fill=(255, 255, 255, 140))
        return im
    if s == "bolt":
        im, d = canvas(264, 720)
        d.rounded_rectangle((6, 672, 258, 714), 18, fill=shade(col, 0.62), outline=INK, width=6)
        d.rounded_rectangle((106, 20, 158, 680), 24, fill=col, outline=INK, width=6)
        for y in range(60, 660, 26):
            d.line((108, y, 156, y - 12), fill=shade(col, 0.7), width=5)
        return im
    if s == "lid":
        im, d = canvas(394, 92)
        d.rounded_rectangle((6, 18, 388, 86), 26, fill=col, outline=INK, width=8)
        d.rounded_rectangle((150, 4, 244, 30), 12, fill=shade(col, 1.15), outline=INK, width=6)
        return im
    # match-3: a piece per kind (its own color and outline shape, so kinds read apart without color), the color
    # bomb, the blockers (ice and chain over a piece, a crate in a cell, jelly under a piece) and an item to bring down
    if s == "piece":
        im, d = canvas(160, 160)
        f, hi = ph.get("form", "circle"), (255, 255, 255, 150)
        if f == "square":
            d.rounded_rectangle((14, 14, 146, 146), 30, fill=col, outline=INK, width=8)
        elif f == "diamond":
            d.polygon([(80, 6), (154, 80), (80, 154), (6, 80)], fill=col, outline=INK, width=8)
        elif f == "triangle":
            d.polygon([(80, 10), (152, 144), (8, 144)], fill=col, outline=INK, width=8)
        elif f == "hex":
            d.polygon([(80 + 70 * math.cos(math.pi / 3 * k + math.pi / 6), 80 + 70 * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)], fill=col, outline=INK, width=8)
        elif f == "star":
            d.polygon([(80 + (72 if k % 2 == 0 else 32) * math.cos(math.pi / 5 * k - math.pi / 2), 84 + (72 if k % 2 == 0 else 32) * math.sin(math.pi / 5 * k - math.pi / 2)) for k in range(10)], fill=col, outline=INK, width=8)
        elif f == "drop":
            d.polygon([(80, 6), (140, 92), (20, 92)], fill=col)
            d.ellipse((20, 40, 140, 154), fill=col, outline=INK, width=8)
        else:
            d.ellipse((10, 10, 150, 150), fill=col, outline=INK, width=8)
        d.ellipse((46, 38, 82, 64), fill=hi)
        return im
    if s == "orb":  # a color bomb: rainbow rings
        im, d = canvas(160, 160)
        for r, c in zip(range(72, 8, -12), ("#ff4f6d", "#ff9a3c", "#ffd23a", "#5fdc5a", "#3fa2ff", "#b06bff")):
            d.ellipse((80 - r, 80 - r, 80 + r, 80 + r), fill=rgb(c))
        d.ellipse((8, 8, 152, 152), outline=INK, width=8)
        d.ellipse((50, 34, 86, 60), fill=(255, 255, 255, 170))
        return im
    if s == "ice":
        im, d = canvas(160, 160)
        d.rounded_rectangle((6, 6, 154, 154), 26, fill=col[:3] + (150,), outline=(255, 255, 255, 230), width=7)
        d.line((30, 40, 70, 20), fill=(255, 255, 255, 220), width=8)
        d.line((100, 140, 140, 110), fill=(255, 255, 255, 180), width=6)
        return im
    if s == "chain":
        im, d = canvas(160, 160)
        for a, b in (((10, 10), (150, 150)), ((150, 10), (10, 150))):
            for k in range(5):
                x = a[0] + (b[0] - a[0]) * k / 4
                y = a[1] + (b[1] - a[1]) * k / 4
                d.ellipse((x - 16, y - 11, x + 16, y + 11), outline=INK, width=11)
                d.ellipse((x - 16, y - 11, x + 16, y + 11), outline=col, width=6)
        return im
    if s == "crate":
        im, d = canvas(160, 160)
        d.rectangle((8, 8, 152, 152), fill=col, outline=INK, width=8)
        for y in (52, 100):
            d.line((12, y, 148, y), fill=shade(col, 0.7), width=6)
        d.line((14, 14, 146, 146), fill=shade(col, 0.6), width=10)
        return im
    if s == "jelly":
        im, d = canvas(160, 160)
        d.rounded_rectangle((4, 4, 156, 156), 30, fill=col[:3] + (170,), outline=shade(col, 0.8)[:3] + (230,), width=6)
        return im
    if s == "acorn":  # an item to bring down
        im, d = canvas(160, 170)
        d.ellipse((24, 50, 136, 166), fill=col, outline=INK, width=8)
        d.pieslice((14, 10, 146, 110), 180, 360, fill=shade(col, 0.6), outline=INK, width=8)
        d.rectangle((74, 0, 86, 22), fill=INK)
        d.ellipse((50, 80, 76, 104), fill=(255, 255, 255, 130))
        return im
    raise SystemExit(f"unknown placeholder shape {s}")


def plate_td(ph):
    W, H = cfg.get("world", {}).get("w", 720), cfg.get("world", {}).get("h", 1280)
    k = 2
    im = Image.new("RGB", (W * k, H * k), rgb(ph["color"])[:3])
    d = ImageDraw.Draw(im)
    for y in range(0, H * k, 8):  # soft vertical gradient
        t = y / (H * k)
        d.line([(0, y), (W * k, y)], fill=tuple(int(v * (1 - 0.25 * t)) for v in rgb(ph["color"])[:3]), width=8)
    for p in cfg.get("paths", []):
        pts = [(x * k, y * k) for x, y in p["points"]]
        d.line(pts, fill=rgb(ph["path"])[:3], width=84 * k, joint="curve")
        for x, y in pts:
            d.ellipse((x - 42 * k, y - 42 * k, x + 42 * k, y + 42 * k), fill=rgb(ph["path"])[:3])
    for p in cfg.get("pads", []):
        x, y = p["x"] * k, p["y"] * k
        d.ellipse((x - 62 * k, y - 38 * k, x + 62 * k, y + 38 * k), fill=shade(rgb(ph["pad"]), 0.75)[:3])
        d.ellipse((x - 56 * k, y - 40 * k, x + 56 * k, y + 28 * k), fill=rgb(ph["pad"])[:3])
    return im


def plate_lb(ph):
    # a lane battle arena from config.json: field, river and bridges, dirt lanes and tower pads (top);
    # sky, ground and the lane strip (side)
    w, f = cfg.get("world", {}), cfg.get("field", {})
    W, H = w.get("w", 720), w.get("h", 1280)
    k = 2
    im = Image.new("RGB", (W * k, H * k), rgb(ph["color"])[:3])
    d = ImageDraw.Draw(im)
    lanes = cfg.get("lanes", [])
    if w.get("camera") == "side":
        y0 = f.get("y0", H * 0.6)
        for y in range(0, int(y0 * k), 4):
            t = y / (y0 * k)
            d.line([(0, y), (W * k, y)], fill=tuple(int(v * (0.8 + 0.2 * t)) for v in rgb(ph["sky"])[:3]), width=4)
        for l in lanes:
            d.rectangle((0, (l["y"] - 50) * k, W * k, (l["y"] + 40) * k), fill=rgb(ph["path"])[:3])
        d.rectangle((0, (f.get("y1", H) + 0) * k, W * k, H * k), fill=shade(rgb(ph["color"]), 0.7)[:3])
    else:
        d.rectangle((f.get("x0", 0) * k, f.get("y0", 0) * k, f.get("x1", W) * k, f.get("y1", H) * k), fill=shade(rgb(ph["color"]), 1.08)[:3])
        for l in lanes:
            d.rectangle(((l["x"] - 40) * k, f.get("y0", 0) * k, (l["x"] + 40) * k, f.get("y1", H) * k), fill=rgb(ph["path"])[:3])
        rv = f.get("river")
        if rv:
            d.rectangle((0, (rv["y"] - rv["half"]) * k, W * k, (rv["y"] + rv["half"]) * k), fill=rgb(ph["river"])[:3])
            for bx in f.get("bridges", []):
                d.rectangle(((bx - 42) * k, (rv["y"] - rv["half"] - 8) * k, (bx + 42) * k, (rv["y"] + rv["half"] + 8) * k),
                            fill=rgb(ph["bridge"])[:3], outline=INK[:3], width=3 * k)
        for t in (cfg.get("towers") or {}).values():
            if not t:
                continue
            r = t.get("r", 40) * 1.3
            d.ellipse(((t["x"] - r) * k, (t["y"] - r * 0.5) * k, (t["x"] + r) * k, (t["y"] + r * 0.5) * k), fill=rgb(ph["pad"])[:3])
    return im


def plate_arena(ph):
    # a survivor arena from config.json: grass around the floor polygon (arena.points, world units), stone tiles
    w = cfg.get("world", {})
    W, H = w.get("w", 1080), w.get("h", 1920)
    im = Image.new("RGB", (W, H), rgb(ph["color"])[:3])
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):
        d.line([(0, y), (W, y)], fill=tuple(int(v * (0.85 + 0.15 * ((y // 6) % 2))) for v in rgb(ph["color"])[:3]), width=6)
    pts = [tuple(p) for p in cfg.get("arena", {}).get("points", [])]
    if pts:
        d.polygon(pts, fill=rgb(ph["floor"])[:3], outline=rgb(ph["edge"])[:3])
        d.line(pts + [pts[0]], fill=rgb(ph["edge"])[:3], width=18)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        tiles = Image.new("RGB", (W, H), rgb(ph["floor"])[:3])
        td = ImageDraw.Draw(tiles)
        for ty in range(int(min(ys)), int(max(ys)), 90):
            for tx in range(int(min(xs)) - 90, int(max(xs)), 120):
                ox = 60 if (ty // 90) % 2 else 0
                td.rectangle((tx + ox + 4, ty + 4, tx + ox + 116, ty + 86), outline=shade(rgb(ph["floor"]), 0.85)[:3], width=4)
        im.paste(tiles, (0, 0), mask)
    return im


def plate_sort(ph):
    # a sort puzzle backdrop: a soft gradient wall and a table edge under the board band (world.bottom)
    W, H, k = 720, 1280, 2
    base = rgb(ph["color"])[:3]
    im = Image.new("RGB", (W * k, H * k), base)
    d = ImageDraw.Draw(im)
    for y in range(0, H * k, 8):
        t = y / (H * k)
        d.line([(0, y), (W * k, y)], fill=tuple(int(v * (1.08 - 0.3 * t)) for v in base), width=8)
    for i in range(7):  # big soft circles so the plate is not flat
        x, y, r = (90 + i * 113) * k, (180 + (i % 3) * 260) * k, (60 + (i % 2) * 40) * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(min(255, int(v * 1.12)) for v in base))
    ty = (cfg.get("world", {}).get("bottom", 1090) + 10) * k
    d.rectangle((0, ty, W * k, H * k), fill=rgb(ph.get("table", "#c98a4b"))[:3])
    d.rectangle((0, ty, W * k, ty + 14 * k), fill=shade(rgb(ph.get("table", "#c98a4b")), 1.2)[:3])
    return im


def plate_runner(ph):
    w = cfg.get("world", {})
    hor, kz, hw = w.get("horizon", 144), w.get("kz", 816), w.get("halfW", 424)
    skew, skewY = w.get("skew", 0.09), w.get("skewY", 287.5)
    k = 2
    im = Image.new("RGB", (720 * k, 1280 * k), rgb(ph["color"])[:3])
    d = ImageDraw.Draw(im)
    sky = rgb(ph.get("sky", "#8fd6ff"))[:3]
    d.rectangle((0, 0, 720 * k, hor * k + 60 * k), fill=sky)
    left, right = [], []
    for zi in range(0, 200):
        z = 0.62 + zi * 0.05
        yp = hor + kz / z
        if yp > 1280:
            continue
        cx = 360 - (yp - skewY) * skew
        left.append(((cx - hw / z * 1.04) * k, yp * k))
        right.append(((cx + hw / z * 1.04) * k, yp * k))
    d.polygon(left + right[::-1], fill=rgb(ph["track"])[:3])
    for i in range(len(left) - 1):  # side rails
        d.line([left[i], left[i + 1]], fill=shade(rgb(ph["track"]), 0.7)[:3], width=10 * k)
        d.line([right[i], right[i + 1]], fill=shade(rgb(ph["track"]), 0.7)[:3], width=10 * k)
    gx, gy = 360 * k, (hor + 30) * k  # the goal on the horizon
    d.rectangle((gx - 120 * k, gy - 90 * k, gx + 120 * k, gy + 40 * k), fill=rgb(ph.get("goal", "#c9b6ff"))[:3])
    for t in range(5):
        d.rectangle((gx - 120 * k + t * 54 * k, gy - 120 * k, gx - 90 * k + t * 54 * k, gy - 90 * k), fill=rgb(ph.get("goal", "#c9b6ff"))[:3])
    return im


def plate_plain(ph):
    # a backdrop with nothing laid out on it (match-3: the board is drawn in code): a gradient and soft bubbles
    W, H = 720, 1280
    a, b = rgb(ph["color"])[:3], rgb(ph.get("color2", ph["color"]))[:3]
    im = Image.new("RGB", (W, H), a)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 4):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a[n] + (b[n] - a[n]) * t) for n in range(3)), width=4)
    for k in range(14):
        x, y, r = (k * 263) % W, (k * 419) % H, 40 + (k * 37) % 90
        d.ellipse((x - r, y - r, x + r, y + r), outline=tuple(min(255, v + 30) for v in a), width=6)
    return im


def logo(ph, path):
    im = Image.new("RGB", (1536, 1024), rgb(ph["color"])[:3])
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((268, 312, 1268, 712), radius=120, fill=(255, 196, 40), outline=INK[:3], width=24)
    d.text((768, 512), ph.get("text", "GAME NAME"), fill=INK[:3], font=font(120), anchor="mm")
    im.save(path)


TONES = {
    "shot": ("0.6*sin(2*PI*(900-600*t)*t)*exp(-25*t)", 0.3),
    "pop": ("0.8*sin(2*PI*(600+900*t)*t)*exp(-12*t)", 0.35),
    "build": ("0.6*(sin(2*PI*392*t)+sin(2*PI*523*t))/2*exp(-4*t)", 0.7),
    "chime": ("0.6*(sin(2*PI*659*t)+sin(2*PI*988*t))/2*exp(-3*t)", 1.0),
    "stomp": ("0.9*sin(2*PI*(90-40*t)*t)*exp(-2.5*t)", 1.5),
    "thud": ("0.8*sin(2*PI*(160-100*t)*t)*exp(-8*t)", 0.45),
    "good": ("0.6*(sin(2*PI*523*t)+sin(2*PI*784*t))/2*exp(-4*t)", 0.8),
    "bad": ("0.6*sin(2*PI*(300-150*t)*t)*exp(-4*t)", 0.8),
    "clash": ("0.7*sin(2*PI*(200+40*sin(60*t))*t)*exp(-2*t)", 1.5),
    "win": ("0.03*(sin(2*PI*784*t)+sin(2*PI*988*t))*exp(-1*t)", 2.0),   # quiet on purpose: boost_db
    "fail": ("0.5*sin(2*PI*(500-250*t)*t)*exp(-1.2*t)", 1.5),
}


def tone(path, kind):
    if kind == "music":
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                        "aevalsrc='0.25*sin(2*PI*(262+131*floor(mod(t*2,4)))*t)*(0.6+0.4*sin(2*PI*2*t))':s=44100:d=8",
                        "-b:a", "96k", str(path)], check=True)
        return
    expr, dur = TONES[kind]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=44100:d={dur}",
                    str(path)], check=True)


# the record build.py checks: a file still matching its placeholder hash is a placeholder. Only the files this run
# writes are recorded, and the record is written even when a later step fails, so no placeholder escapes it.
import hashlib
mark = root / "assets" / "raw" / ".placeholders.json"
written = []  # the manifest "src" of each placeholder file this run wrote


def record():
    marks = json.loads(mark.read_text(encoding="utf-8")) if mark.exists() else {}
    for src in written:
        marks[src] = hashlib.sha1((root / src).read_bytes()).hexdigest()
    mark.parent.mkdir(parents=True, exist_ok=True)
    mark.write_text(json.dumps(marks, indent=1) + "\n", encoding="utf-8")


made = 0
try:
    for spec in man.get("images", []):
        ph = spec.get("placeholder")
        path = root / spec["src"]
        if not ph or path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        if ph["shape"] == "plate-td":
            plate_td(ph).save(path)
        elif ph["shape"] == "plate-lb":
            plate_lb(ph).save(path)
        elif ph["shape"] == "plate-runner":
            plate_runner(ph).save(path)
        elif ph["shape"] == "plate-arena":
            plate_arena(ph).save(path)
        elif ph["shape"] == "plate-sort":
            plate_sort(ph).save(path)
        elif ph["shape"] == "plate-plain":
            plate_plain(ph).save(path)
        elif ph["shape"] == "logo":
            logo(ph, path)
        else:
            draw_still(ph).save(path)
        written.append(spec["src"])
        made += 1
    for spec in man.get("audio", []):
        ph = spec.get("placeholder")
        path = root / spec["src"]
        if ph and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            tone(path, ph["tone"])
            written.append(spec["src"])
            made += 1
    for spec in man.get("fonts", []):
        path = root / spec["src"]
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(a.font, path)
            lic, lic_to = Path(a.font).with_name("OFL.txt"), path.with_name(path.stem + "-OFL.txt")
            if lic.exists() and lic_to.exists():
                print(f"kept the existing {lic_to.relative_to(root)}: check that it is the license of {a.font}")
            elif lic.exists():
                shutil.copy(lic, lic_to)
            made += 1
finally:
    record()
print(f"{made} placeholders written in {root}")
