"""Draw a preset's plate with a labelled coordinate grid and what config.json already places on it, so paths and
pads are traced from one image and checked with a second.

Usage: python3 preset_overlay.py <project_dir> [--step 40] [--width 540] [--out qa/overlay.jpg]

The plate is the manifest image named by config.world.plate (default "bg"), stretched over the world
(config.world.w x h, plate units). Grid lines every --step units, labelled every second line, in world units: read
a point off the grid and write it into config.json as is. Drawn on top when present: every config.paths[] as a
numbered polyline (entry green, goal red), config.pads[] as numbered rings, config.goal and config.helper as crosses.
The image is written small (--width px wide) so opening it costs little context. Typical use: run it once to trace
(paths and pads empty), fill config.json, run it again to check, then run tune.py.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--step", type=int, default=40)
ap.add_argument("--width", type=int, default=540)
ap.add_argument("--out", default="qa/overlay.jpg")
a = ap.parse_args()
root = Path(a.project)
cfg = json.loads((root / "config.json").read_text(encoding="utf-8"))
man = json.loads((root / "assets" / "manifest.json").read_text(encoding="utf-8"))
world = cfg.get("world", {})
W, H = world.get("w", 720), world.get("h", 1280)
key = world.get("plate", "bg")
entry = next((e for e in man.get("images", []) if e.get("name") == key or e.get("id") == key), None)
src = None
if entry:
    for k in ("src", "file", "path"):
        if entry.get(k) and (root / entry[k]).exists():
            src = root / entry[k]
            break
if src is None:
    for p in ("assets/raw/plate.png", "assets/raw/plate.jpg", "assets/web/bg.webp"):
        if (root / p).exists():
            src = root / p
            break
k = a.width / W
im = (Image.open(src).convert("RGB").resize((a.width, round(H * k))) if src
      else Image.new("RGB", (a.width, round(H * k)), (60, 60, 60)))
d = ImageDraw.Draw(im, "RGBA")
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 11)
except OSError:
    font = ImageFont.load_default()


def P(x, y):
    return x * k, y * k


for i, x in enumerate(range(0, W + 1, a.step)):
    d.line([P(x, 0), P(x, H)], fill=(255, 255, 255, 110 if i % 2 == 0 else 45))
    if i % 2 == 0:
        d.text((x * k + 2, 2), str(x), fill=(255, 255, 0, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
for i, y in enumerate(range(0, H + 1, a.step)):
    d.line([P(0, y), P(W, y)], fill=(255, 255, 255, 110 if i % 2 == 0 else 45))
    if i % 2 == 0:
        d.text((2, y * k + 2), str(y), fill=(255, 255, 0, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
for path in cfg.get("paths", []):
    pts = [P(*p) for p in path.get("points", [])]
    if len(pts) > 1:
        d.line(pts, fill=(255, 0, 255, 230), width=3)
    for j, p in enumerate(pts):
        c = (0, 220, 0) if j == 0 else (230, 0, 0) if j == len(pts) - 1 else (255, 0, 255)
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=c)
        if j % 3 == 0 or j == len(pts) - 1:
            d.text((p[0] + 4, p[1] - 6), f"{path.get('id', '')}{j}", fill=(255, 255, 255), font=font,
                   stroke_width=2, stroke_fill=(0, 0, 0))
for j, pad in enumerate(cfg.get("pads", [])):
    x, y = P(pad["x"], pad["y"])
    d.ellipse([x - 14, y - 9, x + 14, y + 9], outline=(0, 255, 255), width=3)
    d.text((x - 3, y - 6), str(j), fill=(0, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
for name in ("goal", "helper"):
    o = cfg.get(name)
    if isinstance(o, dict) and "x" in o:
        x, y = P(o["x"], o["y"])
        d.line([(x - 8, y), (x + 8, y)], fill=(255, 140, 0), width=3)
        d.line([(x, y - 8), (x, y + 8)], fill=(255, 140, 0), width=3)
        d.text((x + 9, y - 6), name, fill=(255, 140, 0), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
out = root / a.out
out.parent.mkdir(parents=True, exist_ok=True)
im.save(out, quality=85)
print(out, f"{im.width}x{im.height}", "plate:", src or "none (gray)")
