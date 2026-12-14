#!/usr/bin/env python3
"""Split a comic page into cells, crop them for inspection, and build masks for cell repairs.

Usage:
  cells.py detect page.png --out cells.json [--rtl] [--min-area 0.004]
  cells.py crop   page.png --cells cells.json --out-dir review/p03 [--pad 12] [--page-number 3]
  cells.py zoom   page.png --box X,Y,W,H --scale 3 --out zoom.png
  cells.py mask   page.png --box X,Y,W,H [--box ...] [--exclude X,Y,W,H ...]
                  [--grow 12] [--convention white|alpha] --out mask.png
  cells.py paste  original.png edited.png --mask mask.png --out fixed.png [--feather 6]
  cells.py check  cell_report.json

detect finds panels by their gutters with a recursive cut: a row or column
counts as gutter when every pixel across the region has the page's margin
tone. A balloon or a figure that crosses a gutter merges two cells into one;
inspect the merged cell as one, or write boxes from the page layout into
cells.json by hand. Boxes are [x, y, width, height] in page pixels, numbered
in reading order (left to right, or right to left with --rtl).

crop writes every cell at native resolution, one crop sheet for the page, a
per-cell checklist and a cell_report.json skeleton with every verdict empty.

mask writes a mask at the page's exact size. --convention white paints the
edit area white on black; alpha makes it transparent on opaque black. Read
the edit model's mask field before choosing. --exclude keeps balloons and
captions out of the edit area.

paste copies only the masked pixels of an edited image back onto the
original, so lettering and every other cell stay byte-identical. It prints
how much of the edited image changed outside the mask (collateral).

check validates a cell_report.json and prints the page decision: regenerate
the page when more than a third of its cells fail. A page of one or two cells
is regenerated only when a cell's verdict is regenerate. A cell repaired and
inspected again takes the verdict fixed, keeps its defects as history and no
longer counts as failing. A cell whose residual is accepted and logged (the
fix ladder or the budget ran out) takes the verdict accepted, keeps its
defects and a "final" note, and no longer counts as failing either. A pass-through, layout or place defect
is never accepted: check lists it as a problem. When more than a third of a page of three or more
cells is accepted, the decision is "redraw page while budget remains"; once the cap is spent the
page ships with its residuals listed.

A defect may carry "severity": "minor" (a reader would not notice it at reading
size). Only cells with a major defect count toward the third that sends a page
back; pass-through, layout and place defects are always major. An ok cell
records no defects: a minor left unfixed takes accepted, with its final note.
The summary counts accepted cells and notes when they pass a third of the page.

Every command refuses to write over an existing file (crop: an out-dir that
already holds its files) unless --force is given: write each inspection round
to a new folder, so the before and after crops survive. --expect-panels N (or "expected_panels" in the
report) compares the drawn panels with the script (a cell merged across a
gutter records "panels": 2): a missing, extra or empty
panel, or any defect of class layout, regenerates the page, since a masked
edit cannot change a layout.

Requires Pillow.
"""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ANALYSIS_LONG_EDGE = 1000
GUTTER_TOLERANCE = 28
GUTTER_FILL = 0.995
MIN_GUTTER = 2
SHEET_MAX_WIDTH = 1600
COLLATERAL_DELTA = 24

VERDICTS = ("ok", "fixed", "accepted", "fix", "regenerate")
# Defects a reader sees at once; they are fixed or the page is redrawn, never accepted.
NEVER_ACCEPTED = ("pass-through", "layout", "place")
DEFECT_CLASSES = (
    "contact",
    "hand",
    "pass-through",
    "long-object",
    "direction",
    "worn-object",
    "perspective",
    "scale",
    "shadow",
    "lettering",
    "duplicate",
    "continuity",
    "composition",
    "layout",
    "place",
    "face",
    "stray-mark",
    "other",
)
CHECKLIST = (
    "Hands: one thumb and four fingers each, thumb on the side this hand and view require",
    "Contact: every held object gripped, every lean supported, every perch has feet",
    "Pass-through: no object runs through a body or another object",
    "Long objects: oars, ropes, poles, reins start, pivot and end where they can",
    "Worn objects: watch, glasses, straps, hats sit where they are worn",
    "Direction: gaze, head and motion match the script in screen terms",
    "Perspective: one vantage point, buildable architecture, one horizon",
    "Place: each landmark on its side and at its size, as the place plan and the last panel show it",
    "Scale: hands, props, children, animals in proportion",
    "Shadows: each shadow has the shape and side of its caster",
    "Lettering: no clipping, right speaker, tail to the mouth, reading order",
    "Figures: no duplicate, merged or extra figure or limb",
    "Continuity: costume, injury, held object as the In and Out state say",
    "Composition: no tangent at a border, no face cut by a balloon or the frame",
)


class CellsError(Exception):
    pass


def parse_box(text):
    try:
        values = [int(round(float(part))) for part in text.split(",")]
    except ValueError as error:
        raise CellsError(f"box must be X,Y,W,H: {text}") from error
    if len(values) != 4 or values[2] <= 0 or values[3] <= 0:
        raise CellsError(f"box must be X,Y,W,H with positive size: {text}")
    return values


def clamp_box(box, width, height):
    x, y, w, h = box
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(width, x + w), min(height, y + h)
    if x1 <= x0 or y1 <= y0:
        raise CellsError(f"box {box} lies outside the {width}x{height} image")
    return [x0, y0, x1 - x0, y1 - y0]


def _gutter_grid(image):
    gray = image.convert("L")
    scale = min(1.0, ANALYSIS_LONG_EDGE / max(gray.size))
    if scale < 1.0:
        size = (max(1, round(gray.width * scale)), max(1, round(gray.height * scale)))
        gray = gray.resize(size, Image.Resampling.BOX)
    width, height = gray.size
    pixels = gray.load()
    border = []
    step = max(1, min(width, height) // 200)
    for x in range(0, width, step):
        border.extend((pixels[x, 0], pixels[x, height - 1]))
    for y in range(0, height, step):
        border.extend((pixels[0, y], pixels[width - 1, y]))
    border.sort()
    tone = border[len(border) // 2]
    low, high = tone - GUTTER_TOLERANCE, tone + GUTTER_TOLERANCE
    rows = []
    for y in range(height):
        rows.append(bytes(1 if low <= pixels[x, y] <= high else 0 for x in range(width)))
    return rows, width, height, scale


def _is_gutter_row(rows, y, x0, x1):
    span = rows[y][x0:x1]
    return sum(span) >= GUTTER_FILL * len(span)


def _is_gutter_col(rows, x, y0, y1):
    count = sum(rows[y][x] for y in range(y0, y1))
    return count >= GUTTER_FILL * (y1 - y0)


def _trim(rows, region):
    x0, y0, x1, y1 = region
    while y0 < y1 and _is_gutter_row(rows, y0, x0, x1):
        y0 += 1
    while y1 > y0 and _is_gutter_row(rows, y1 - 1, x0, x1):
        y1 -= 1
    while x0 < x1 and _is_gutter_col(rows, x0, y0, y1):
        x0 += 1
    while x1 > x0 and _is_gutter_col(rows, x1 - 1, y0, y1):
        x1 -= 1
    return x0, y0, x1, y1


def _spans(flags, start):
    spans, begin = [], None
    for index, flag in enumerate(flags):
        if not flag and begin is None:
            begin = index
        elif flag and begin is not None:
            spans.append((start + begin, start + index))
            begin = None
    if begin is not None:
        spans.append((start + begin, start + len(flags)))
    merged = []
    for span in spans:
        if merged and span[0] - merged[-1][1] < MIN_GUTTER:
            merged[-1] = (merged[-1][0], span[1])
        else:
            merged.append(span)
    return merged


def _cut(rows, region, rtl, depth=0):
    x0, y0, x1, y1 = _trim(rows, region)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return []
    if depth > 8:
        return [(x0, y0, x1, y1)]
    row_flags = [_is_gutter_row(rows, y, x0, x1) for y in range(y0, y1)]
    bands = _spans(row_flags, y0)
    if len(bands) > 1:
        cells = []
        for top, bottom in bands:
            cells.extend(_cut(rows, (x0, top, x1, bottom), rtl, depth + 1))
        return cells
    col_flags = [_is_gutter_col(rows, x, y0, y1) for x in range(x0, x1)]
    columns = _spans(col_flags, x0)
    if len(columns) > 1:
        if rtl:
            columns.reverse()
        cells = []
        for left, right in columns:
            cells.extend(_cut(rows, (left, y0, right, y1), rtl, depth + 1))
        return cells
    return [(x0, y0, x1, y1)]


def detect_cells(image, rtl=False, min_area=0.004):
    rows, width, height, scale = _gutter_grid(image)
    regions = _cut(rows, (0, 0, width, height), rtl)
    page_area = image.width * image.height
    cells = []
    for x0, y0, x1, y1 in regions:
        box = [
            int(x0 / scale),
            int(y0 / scale),
            int(round((x1 - x0) / scale)),
            int(round((y1 - y0) / scale)),
        ]
        box = clamp_box(box, image.width, image.height)
        if box[2] * box[3] >= min_area * page_area:
            cells.append(box)
    return [{"cell": index, "box": box} for index, box in enumerate(cells, start=1)]


def _font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def crop_sheet(crops, out_path, columns=3):
    if not crops:
        raise CellsError("no cells to put on a sheet")
    columns = max(1, min(columns, len(crops)))
    cell_width = SHEET_MAX_WIDTH // columns
    thumbs = []
    for label, image in crops:
        thumb = image.convert("RGB")
        thumb.thumbnail((cell_width - 16, cell_width * 2), Image.Resampling.LANCZOS)
        thumbs.append((label, thumb))
    rows = [thumbs[i : i + columns] for i in range(0, len(thumbs), columns)]
    label_height = 34
    row_heights = [max(t.height for _, t in row) + label_height + 16 for row in rows]
    sheet = Image.new("RGB", (cell_width * columns, sum(row_heights)), "white")
    draw = ImageDraw.Draw(sheet)
    font = _font(24)
    top = 0
    for row, row_height in zip(rows, row_heights):
        for index, (label, thumb) in enumerate(row):
            left = index * cell_width + 8
            draw.text((left, top + 4), label, fill="black", font=font)
            sheet.paste(thumb, (left, top + label_height))
        top += row_height
    sheet.save(out_path)
    return out_path


def load_cells(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CellsError(f"cannot read cells file {path}: {error}") from error
    cells = data.get("cells") if isinstance(data, dict) else data
    if not isinstance(cells, list) or not cells:
        raise CellsError(f"{path} holds no cells")
    for entry in cells:
        if not isinstance(entry, dict) or "box" not in entry:
            raise CellsError(f"every cell needs a box: {entry}")
    return cells


def _open(path):
    with Image.open(path) as image:
        image.load()
        return image


def crop_cells(image_path, cells, out_dir, pad=12, page=None):
    image = _open(image_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"p{page:02d}_" if page is not None else ""
    crops, report_cells = [], []
    for position, entry in enumerate(cells, start=1):
        number = _int(entry.get("cell", position), position)
        box = clamp_box(entry["box"], image.width, image.height)
        x, y, w, h = clamp_box(
            [box[0] - pad, box[1] - pad, box[2] + 2 * pad, box[3] + 2 * pad], image.width, image.height
        )
        crop = image.crop((x, y, x + w, y + h))
        name = f"{prefix}c{number:02d}.png"
        crop.save(out_dir / name)
        crops.append((f"cell {number}", crop))
        report_cells.append(
            {
                "cell": number,
                "box": box,
                "panels": max(1, _int(entry.get("panels", 1), 1)),
                "crop": name,
                "verdict": None,
                "defects": [],
                "rounds": 0,
                "final": None,
            }
        )
    crop_sheet(crops, out_dir / f"{prefix}sheet.png")
    report = {
        "page": page,
        "image": str(image_path),
        "asset_id": None,
        "size": [image.width, image.height],
        "cells": report_cells,
    }
    (out_dir / "cell_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [f"# Cell checklist, page {page if page is not None else ''}".rstrip(), ""]
    for entry in report_cells:
        lines.append(f"## Cell {entry['cell']} ({entry['crop']}, box {entry['box']})")
        lines.extend(f"- [ ] {item}" for item in CHECKLIST)
        lines.append("")
    (out_dir / "cell_checklist.md").write_text("\n".join(lines), encoding="utf-8")
    return report


def zoom(image_path, box, scale, out_path):
    image = _open(image_path)
    x, y, w, h = clamp_box(box, image.width, image.height)
    region = image.crop((x, y, x + w, y + h))
    region = region.resize((round(w * scale), round(h * scale)), Image.Resampling.LANCZOS)
    region.save(out_path)
    return region.size


def build_mask(size, boxes, excludes=(), grow=0, convention="white"):
    width, height = size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for box in boxes:
        x, y, w, h = clamp_box([box[0] - grow, box[1] - grow, box[2] + 2 * grow, box[3] + 2 * grow], width, height)
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill=255)
    for box in excludes:
        x, y, w, h = clamp_box(box, width, height)
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill=0)
    if convention == "white":
        return mask
    if convention == "alpha":
        alpha = ImageChops.invert(mask)
        result = Image.new("RGBA", size, (0, 0, 0, 255))
        result.putalpha(alpha)
        return result
    raise CellsError(f"unknown mask convention: {convention}")


def _edit_area(mask):
    if mask.mode == "RGBA":
        return ImageChops.invert(mask.getchannel("A"))
    return mask.convert("L")


def paste_back(original_path, edited_path, mask_path, out_path, feather=6):
    original = _open(original_path).convert("RGB")
    edited = _open(edited_path).convert("RGB")
    mask = _edit_area(_open(mask_path))
    resized = edited.size != original.size
    if resized:
        edited = edited.resize(original.size, Image.Resampling.LANCZOS)
    if mask.size != original.size:
        raise CellsError(f"mask is {mask.size[0]}x{mask.size[1]}, page is {original.size[0]}x{original.size[1]}")
    hard = mask.point(lambda value: 255 if value >= 128 else 0)
    outside = ImageChops.invert(hard)
    diff = ImageChops.difference(original, edited).convert("L").point(lambda v: 255 if v > COLLATERAL_DELTA else 0)
    changed_outside = ImageChops.multiply(diff, outside)
    outside_count = outside.histogram()[255]
    changed_count = changed_outside.histogram()[255]
    # Feather inward only, so every pixel outside the mask stays byte-identical.
    blend = ImageChops.multiply(hard.filter(ImageFilter.GaussianBlur(feather)), hard) if feather > 0 else hard
    result = Image.composite(edited, original, blend)
    result.save(out_path)
    return {
        "out": str(out_path),
        "edited_resized": resized,
        "collateral_outside_mask": round(changed_count / outside_count, 4) if outside_count else 0.0,
    }


def _int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _panel_count(entry):
    try:
        return max(1, int(entry.get("panels", 1)))
    except (TypeError, ValueError):
        return 1


def reject_existing(outputs, force=False):
    """Refuse to write over a file that already exists, unless the user passed --force."""
    if force:
        return
    for name in outputs:
        if name and Path(name).exists():
            raise CellsError(f"{name} already exists; choose a new path or pass --force")


def reject_aliases(outputs, inputs):
    """Refuse to run when an output path is one of the input files."""
    sources = {Path(name).resolve() for name in inputs if name}
    for name in outputs:
        if name and Path(name).resolve() in sources:
            raise CellsError(f"output {name} is one of the inputs; choose another path")


def crop_outputs(cells, out_dir, page=None):
    """Every file crop_cells writes, so they can be checked before anything is written."""
    out_dir = Path(out_dir)
    prefix = f"p{page:02d}_" if page is not None else ""
    names = [f"{prefix}c{_int(entry.get('cell', position), position):02d}.png" for position, entry in enumerate(cells, start=1)]
    names += [f"{prefix}sheet.png", "cell_report.json", "cell_checklist.md"]
    return [out_dir / name for name in names]


def _defect_field_problems(label, defect):
    """The fields every recorded defect carries, whatever its cell's verdict."""
    problems = []
    if defect.get("class") not in DEFECT_CLASSES:
        problems.append(f"{label}: defect class must be one of {', '.join(DEFECT_CLASSES)}")
    if not str(defect.get("fix", "")).strip():
        problems.append(f"{label}: every defect needs a one-line fix instruction")
    defect_box = defect.get("box")
    if not (isinstance(defect_box, list) and len(defect_box) == 4):
        problems.append(f"{label}: every defect needs its box [x, y, width, height] in page pixels")
    if not str(defect.get("note", "")).strip():
        problems.append(f"{label}: every defect needs a note")
    return problems


def check_report(report, expect_panels=None):
    cells = report.get("cells") if isinstance(report, dict) else None
    if not isinstance(cells, list) or not cells:
        raise CellsError("the report holds no cells")
    problems = []
    failing = 0
    major_failing = 0
    for entry in cells:
        label = f"cell {entry.get('cell', '?')}"
        verdict = entry.get("verdict")
        if verdict not in VERDICTS:
            problems.append(f"{label}: verdict must be one of {', '.join(VERDICTS)}")
            continue
        box = entry.get("box")
        if not (isinstance(box, list) and len(box) == 4):
            problems.append(f"{label}: box must be [x, y, width, height]")
        defects = entry.get("defects") or []
        if verdict == "ok":
            if defects:
                problems.append(f"{label}: an ok verdict records no defects; a minor left unfixed is accepted, with final")
            continue
        if not isinstance(defects, list) or not all(isinstance(defect, dict) for defect in defects):
            problems.append(f"{label}: defects must be a list of objects")
            continue
        if verdict == "fixed":
            if not defects:
                problems.append(f"{label}: a fixed verdict keeps the defects it repaired")
            if _int(entry.get("rounds", 0)) < 1:
                problems.append(f"{label}: a fixed verdict needs at least one edit round")
            for defect in defects:
                problems.extend(_defect_field_problems(label, defect))
            continue
        if verdict == "accepted":
            if not defects:
                problems.append(f"{label}: an accepted verdict keeps the defects it accepts")
            if not str(entry.get("final") or "").strip():
                problems.append(f"{label}: an accepted verdict logs the residual in final")
            for defect in defects:
                problems.extend(_defect_field_problems(label, defect))
                if defect.get("class") in NEVER_ACCEPTED:
                    problems.append(f"{label}: a {defect.get('class')} defect is never accepted; fix it or redraw the page")
            continue
        failing += 1
        if verdict == "regenerate" or not defects or any(
            defect.get("severity", "major") != "minor" for defect in defects
        ):
            major_failing += 1
        if not defects:
            problems.append(f"{label}: a {verdict} verdict needs at least one defect")
        for defect in defects:
            if defect.get("severity", "major") not in ("major", "minor"):
                problems.append(f"{label}: severity must be major or minor")
            if defect.get("severity") == "minor" and defect.get("class") in NEVER_ACCEPTED:
                problems.append(f"{label}: a {defect.get('class')} defect is always major")
            problems.extend(_defect_field_problems(label, defect))
        if _int(entry.get("rounds", 0)) > 2:
            problems.append(f"{label}: more than two edit rounds; regenerate or accept and log")
    # On a one- or two-cell page (a webtoon screen, a splash), one fixable cell is already more
    # than a third: only a regenerate verdict sends such a page back. Only cells with a major
    # defect count toward the third: minor ones are fixed while budget remains.
    if len(cells) < 3:
        regenerate = any(entry.get("verdict") == "regenerate" for entry in cells)
    else:
        regenerate = major_failing * 3 > len(cells)
    layout = []
    expected = expect_panels if expect_panels is not None else report.get("expected_panels")
    if expected is not None and _int(expected, None) is None:
        problems.append(f"expected_panels must be a whole number, not {expected!r}")
        expected = None
    # A cell merged across a gutter (a balloon crossing it) holds more than one drawn panel and
    # records how many in "panels"; the script is compared with drawn panels, not cells.
    drawn = sum(_panel_count(entry) for entry in cells)
    if expected is not None and int(expected) != drawn:
        layout.append(f"the page has {drawn} panels, the script has {int(expected)}")
    for entry in cells:
        if entry.get("verdict") in ("fix", "regenerate") and any(
            isinstance(defect, dict) and defect.get("class") == "layout" for defect in entry.get("defects") or []
        ):
            layout.append(f"cell {entry.get('cell', '?')}: layout defect")
    if layout:
        regenerate = True
    accepted = sum(1 for entry in cells if entry.get("verdict") == "accepted")
    # The small-page rule above applies to accepted cells too: one accepted cell is already more
    # than a third of a one- or two-cell page.
    too_many_accepted = len(cells) >= 3 and accepted * 3 > len(cells)
    if regenerate:
        decision = "regenerate page"
    elif failing:
        decision = "fix cells"
    elif too_many_accepted:
        # check cannot know the budget, so the decision names the condition instead of "ship".
        decision = "redraw page while budget remains"
    else:
        decision = "ship"
    summary = {"cells": len(cells), "failing": failing, "decision": decision, "problems": problems}
    summary["major"] = major_failing
    summary["accepted"] = accepted
    if too_many_accepted:
        summary["accepted_note"] = "more than a third of the cells are accepted: redraw the page while budget remains"
    if layout:
        summary["layout"] = layout
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    detect_cmd = sub.add_parser("detect")
    detect_cmd.add_argument("page")
    detect_cmd.add_argument("--out", required=True)
    detect_cmd.add_argument("--force", action="store_true", help="overwrite existing output files")
    detect_cmd.add_argument("--rtl", action="store_true", help="number cells right to left (manga)")
    detect_cmd.add_argument("--min-area", type=float, default=0.004, help="smallest cell, as a share of the page")

    crop_cmd = sub.add_parser("crop")
    crop_cmd.add_argument("page")
    crop_cmd.add_argument("--cells", required=True)
    crop_cmd.add_argument("--out-dir", required=True)
    crop_cmd.add_argument("--force", action="store_true", help="overwrite existing output files")
    crop_cmd.add_argument("--pad", type=int, default=12)
    crop_cmd.add_argument("--page-number", type=int)

    zoom_cmd = sub.add_parser("zoom")
    zoom_cmd.add_argument("page")
    zoom_cmd.add_argument("--box", required=True)
    zoom_cmd.add_argument("--scale", type=float, default=3.0)
    zoom_cmd.add_argument("--out", required=True)
    zoom_cmd.add_argument("--force", action="store_true", help="overwrite existing output files")

    mask_cmd = sub.add_parser("mask")
    mask_cmd.add_argument("page")
    mask_cmd.add_argument("--box", action="append", required=True)
    mask_cmd.add_argument("--exclude", action="append", default=[])
    mask_cmd.add_argument("--grow", type=int, default=12)
    mask_cmd.add_argument("--convention", choices=("white", "alpha"), default="white")
    mask_cmd.add_argument("--out", required=True)
    mask_cmd.add_argument("--force", action="store_true", help="overwrite existing output files")

    paste_cmd = sub.add_parser("paste")
    paste_cmd.add_argument("original")
    paste_cmd.add_argument("edited")
    paste_cmd.add_argument("--mask", required=True, help="the mask sent with the edit, either convention")
    paste_cmd.add_argument("--out", required=True)
    paste_cmd.add_argument("--force", action="store_true", help="overwrite existing output files")
    paste_cmd.add_argument("--feather", type=int, default=6)

    check_cmd = sub.add_parser("check")
    check_cmd.add_argument("report")
    check_cmd.add_argument("--expect-panels", type=int, help="panel count from the page script")

    args = parser.parse_args(argv)
    try:
        if args.command == "detect":
            reject_aliases([args.out], [args.page])
            reject_existing([args.out], args.force)
            image = _open(args.page)
            cells = detect_cells(image, rtl=args.rtl, min_area=args.min_area)
            data = {
                "page": args.page,
                "size": [image.width, image.height],
                "direction": "rtl" if args.rtl else "ltr",
                "cells": cells,
            }
            Path(args.out).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            print(f"{len(cells)} cells: {args.out}")
        elif args.command == "crop":
            cell_list = load_cells(args.cells)
            outputs = crop_outputs(cell_list, args.out_dir, args.page_number)
            reject_aliases(outputs, [args.page, args.cells])
            reject_existing(outputs, args.force)
            report = crop_cells(args.page, cell_list, args.out_dir, args.pad, args.page_number)
            print(f"{len(report['cells'])} crops, sheet, checklist and cell_report.json in {args.out_dir}")
        elif args.command == "zoom":
            reject_aliases([args.out], [args.page])
            reject_existing([args.out], args.force)
            width, height = zoom(args.page, parse_box(args.box), args.scale, args.out)
            print(f"zoom {width}x{height}: {args.out}")
        elif args.command == "mask":
            reject_aliases([args.out], [args.page])
            reject_existing([args.out], args.force)
            size = _open(args.page).size
            boxes = [parse_box(text) for text in args.box]
            excludes = [parse_box(text) for text in args.exclude]
            build_mask(size, boxes, excludes, args.grow, args.convention).save(args.out)
            print(f"mask {size[0]}x{size[1]} ({args.convention}): {args.out}")
        elif args.command == "paste":
            reject_aliases([args.out], [args.original, args.edited, args.mask])
            reject_existing([args.out], args.force)
            print(json.dumps(paste_back(args.original, args.edited, args.mask, args.out, args.feather)))
        elif args.command == "check":
            try:
                report = json.loads(Path(args.report).read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                raise CellsError(f"cannot read report {args.report}: {error}") from error
            summary = check_report(report, args.expect_panels)
            print(json.dumps(summary, indent=2))
            return 1 if summary["problems"] else 0
    except CellsError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
