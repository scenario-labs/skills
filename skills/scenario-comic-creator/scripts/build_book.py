#!/usr/bin/env python3
"""Build a reading PDF and a contact sheet from a page manifest, and check page hashes.

The manifest is a JSON file naming the accepted file of every page, in
reading order:

  {
    "title": "My Comic",
    "trim_mm": [170, 240],
    "pages": [
      {"page": 1, "file": "pages/001.png", "asset_id": "asset_x", "sha256": "..."}
    ]
  }

`file` is relative to the manifest and must stay inside the manifest's folder,
links followed: every command refuses a page outside it, so an export never
packs another file from the computer. `check`, `build` and `export` also refuse
a page that is not an image. Number the cover 0 and the back cover one past the last page. `sha256` is optional; when present it must match. `trim_mm` is optional; without it each PDF page takes the image's
size at --dpi. Images are embedded without re-encoding, so the PDF carries the
pixels the review accepted. An image with transparency is flattened onto
white first and reported.

--grayscale converts every page to 8-bit gray before embedding, which cuts a
black-and-white book to a third of its size; use it only for such books.

A light PDF (--light-pdf) re-encodes the pages as downsized JPEG so the file
is small enough to send. It is a proof copy: the lossless PDF stays the
archive. --rtl marks every PDF right to left (/ViewerPreferences /Direction
/R2L), so a viewer that honors it lays out two-page view as a manga.

`export` writes the reader and platform files from the same manifest:
  --cbz       a comic-reader archive: the pages in reading order plus a
              ComicInfo.xml (Manga is YesAndRightToLeft with --rtl)
  --png-dir   one PNG per page, named by page number (000.png is the cover)
  --webtoon-dir  every page scaled to one width, stacked, and cut into slices
              no taller than --slice-height, each cut moved up to the nearest
              blank row so no slice ends inside a panel when a gutter is near
Output folders must be new or empty. Optional manifest keys used by the CBZ:
"series", "number", "summary", "writer", "language" (ISO code).

Usage:
  build_book.py hash   manifest.json [--write]   # print sha256 per page; --write fills missing ones
  build_book.py check  manifest.json             # verify files, order, hashes
  build_book.py build  manifest.json --pdf book.pdf [--light-pdf light.pdf]
                       [--contact-sheet sheet.png] [--columns 4] [--grayscale] [--rtl]
  build_book.py export manifest.json [--cbz book.cbz] [--png-dir png/]
                       [--webtoon-dir strip/] [--slice-width 800] [--slice-height 1280] [--rtl]
  build_book.py sheet  --out sheet.png [--columns 4] image [image ...]

Requires img2pdf (which brings pikepdf) and Pillow (build, export, sheet).
`check` runs without Pillow and then says that it did not open the images.
"""

import argparse
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

CONTACT_SHEET_MAX_WIDTH = 1600
# A row counts as blank (a gutter) when its pixels stay within this distance of
# its own mean on every channel; scans and dot tone keep a little noise.
BLANK_ROW_TOLERANCE = 6
# A slice cut may move up by at most this share of the slice height to land on
# a blank row; past it the cut stays at the height limit.
BLANK_SEARCH_SHARE = 0.35
MM_PER_INCH = 25.4
POINTS_PER_INCH = 72


class ManifestError(Exception):
    pass


def load_manifest(path):
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ManifestError(f"cannot read manifest {path}: {error}") from error
    pages = data.get("pages")
    if not isinstance(pages, list) or not pages:
        raise ManifestError("manifest needs a non-empty 'pages' list")
    for entry in pages:
        if not isinstance(entry, dict) or "page" not in entry or "file" not in entry:
            raise ManifestError("each page entry needs 'page' and 'file'")
        if not isinstance(entry["file"], str):
            raise ManifestError(f"page {entry['page']}: 'file' must be text")
    data["_base"] = path.parent
    for entry in pages:
        page_path(data, entry)
    return data


def page_path(manifest, entry):
    """The page's real path. Raises ManifestError when it is outside the manifest's folder."""
    base = manifest["_base"].resolve()
    path = (base / entry["file"]).resolve()
    if path != base and base not in path.parents:
        raise ManifestError(
            f"page {entry['page']} ({entry['file']}): the file is outside the manifest's folder; "
            "copy the page into that folder"
        )
    return path


def image_problem(path):
    """Why the file cannot be used as a page image, or None when it opens as one."""
    from PIL import Image

    try:
        with Image.open(path) as image:
            image.load()  # decode the pixels: a cut-off file still opens
    except Exception as error:  # Pillow's decoders raise many types on a bad file
        return f"does not open as an image ({type(error).__name__})"
    return None


def image_problems(manifest):
    problems = []
    for entry in manifest["pages"]:
        path = page_path(manifest, entry)
        problem = image_problem(path) if path.is_file() else "file is missing"
        if problem:
            problems.append(f"page {entry['page']} ({entry['file']}): {problem}")
    return problems


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_manifest(manifest):
    """Return a list of problems; an empty list means the manifest is sound."""
    problems = []
    numbers = [entry["page"] for entry in manifest["pages"]]
    if any(not isinstance(number, int) for number in numbers):
        problems.append("page numbers must be integers")
    else:
        if numbers != sorted(numbers):
            problems.append("pages are not in ascending order")
        if len(set(numbers)) != len(numbers):
            problems.append("a page number appears twice")
    for entry in manifest["pages"]:
        path = page_path(manifest, entry)
        label = f"page {entry['page']} ({entry['file']})"
        if not path.is_file():
            problems.append(f"{label}: file is missing")
            continue
        recorded = entry.get("sha256")
        if recorded and file_sha256(path) != recorded:
            problems.append(f"{label}: sha256 does not match the manifest")
    return problems


def _flatten_if_transparent(path, scratch, index, grayscale=False):
    """Return (path_to_embed, flattened), alpha flattened onto white, gray if asked.

    index names the converted file: pages in two folders can share a file name."""
    from PIL import Image

    with Image.open(path) as image:
        has_alpha = image.mode in ("RGBA", "LA") or (
            image.mode == "P" and "transparency" in image.info
        )
        if not has_alpha and not grayscale:
            return path, False
        rgba = image.convert("RGBA")
        canvas = Image.new("RGB", rgba.size, (255, 255, 255))
        canvas.paste(rgba, mask=rgba.getchannel("A"))
        if grayscale:
            canvas = canvas.convert("L")
        converted = Path(scratch) / f"{index:04d}-flat.png"
        canvas.save(converted)
        return converted, has_alpha


def build_pdf(manifest, pdf_path, dpi=300, grayscale=False):
    import img2pdf

    trim = manifest.get("trim_mm")
    if trim:
        page_points = tuple(float(v) / MM_PER_INCH * POINTS_PER_INCH for v in trim)
        layout = img2pdf.get_layout_fun(
            page_points, fit=img2pdf.FitMode.into, auto_orient=False
        )
    else:
        layout = img2pdf.get_layout_fun(
            None, fit=img2pdf.FitMode.into, auto_orient=False
        )
    flattened = []
    with tempfile.TemporaryDirectory() as scratch:
        sources = []
        for index, entry in enumerate(manifest["pages"]):
            source, was_flat = _flatten_if_transparent(
                page_path(manifest, entry), scratch, index, grayscale
            )
            if was_flat:
                flattened.append(entry["page"])
            sources.append(str(source))
        kwargs = {"layout_fun": layout}
        if not trim:
            kwargs["layout_fun"] = img2pdf.get_fixed_dpi_layout_fun((dpi, dpi))
        pdf_bytes = img2pdf.convert(
            sources,
            title=manifest.get("title"),
            **kwargs,
        )
    Path(pdf_path).write_bytes(pdf_bytes)
    return flattened


def contact_sheet(items, out_path, columns=4):
    """items: list of (label, image path). One labeled grid, 1600 px wide at most."""
    from PIL import Image, ImageDraw

    columns = max(1, min(columns, len(items)))
    gap = 12
    thumb_w = (CONTACT_SHEET_MAX_WIDTH - gap * (columns + 1)) // columns
    thumbs = []
    for label, path in items:
        with Image.open(path) as image:
            image = image.convert("RGB")
            ratio = thumb_w / image.width
            thumbs.append(
                (label, image.resize((thumb_w, max(1, round(image.height * ratio))), Image.LANCZOS))
            )
    rows = [thumbs[i : i + columns] for i in range(0, len(thumbs), columns)]
    row_heights = [max(t.height for _, t in row) + 24 for row in rows]
    sheet = Image.new(
        "RGB",
        (CONTACT_SHEET_MAX_WIDTH, gap + sum(h + gap for h in row_heights)),
        (245, 245, 245),
    )
    draw = ImageDraw.Draw(sheet)
    y = gap
    for row, height in zip(rows, row_heights):
        x = gap
        for label, thumb in row:
            sheet.paste(thumb, (x, y + 18))
            draw.text((x, y + 2), label, fill=(40, 40, 40))
            x += thumb_w + gap
        y += height + gap
    sheet.save(out_path)


def manifest_items(manifest):
    return [(f"p. {entry['page']}", page_path(manifest, entry)) for entry in manifest["pages"]]


def _original_size_layout(original_points):
    """img2pdf layout that gives page n the size recorded for the original image n."""
    calls = iter(range(10**9))

    def layout(imgwidthpx, imgheightpx, ndpi):
        width, height = original_points[next(calls)]
        return width, height, width, height

    return layout


def build_light_pdf(manifest, pdf_path, max_edge, quality, grayscale=False, dpi=300):
    """Downsized JPEG proof copy. Returns the output size in bytes.

    Page size matches the lossless PDF: the trim size when the manifest has one,
    otherwise each original image's pixel size at dpi.
    """
    import img2pdf
    from PIL import Image

    trim = manifest.get("trim_mm")
    if trim:
        page_points = tuple(float(v) / MM_PER_INCH * POINTS_PER_INCH for v in trim)
        layout = img2pdf.get_layout_fun(
            page_points, fit=img2pdf.FitMode.into, auto_orient=False
        )
    else:
        original_points = []
        layout = _original_size_layout(original_points)
    with tempfile.TemporaryDirectory() as scratch:
        sources = []
        for index, entry in enumerate(manifest["pages"]):
            with Image.open(page_path(manifest, entry)) as image:
                if not trim:
                    original_points.append(
                        (image.width / dpi * POINTS_PER_INCH, image.height / dpi * POINTS_PER_INCH)
                    )
                rgba = image.convert("RGBA")
                canvas = Image.new("RGB", rgba.size, (255, 255, 255))
                canvas.paste(rgba, mask=rgba.getchannel("A"))
                if grayscale:
                    canvas = canvas.convert("L")
                canvas.thumbnail((max_edge, max_edge), Image.LANCZOS)
                target = Path(scratch) / f"{index:04d}.jpg"
                canvas.save(target, "JPEG", quality=quality)
                sources.append(str(target))
        data = img2pdf.convert(sources, layout_fun=layout, title=manifest.get("title"))
    Path(pdf_path).write_bytes(data)
    return len(data)


def write_missing_hashes(manifest_path):
    """Fill `sha256` for pages that have none. Existing values are never changed."""
    manifest = load_manifest(manifest_path)
    raw = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    filled = 0
    for entry in raw["pages"]:
        if not entry.get("sha256"):
            path = page_path(manifest, entry)
            if path.is_file():
                entry["sha256"] = file_sha256(path)
                filled += 1
    Path(manifest_path).write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    return filled


def output_clashes(outputs, inputs):
    """Outputs that would overwrite an input or another output, as messages."""
    sources = {Path(name).resolve() for name in inputs}
    seen = set()
    problems = []
    for name in outputs:
        if not name:
            continue
        target = Path(name).resolve()
        if target in sources:
            problems.append(f"output {name} is one of the inputs; choose another path")
        elif target in seen:
            problems.append(f"output {name} is given twice; choose another path")
        seen.add(target)
    return problems


def set_rtl(pdf_path):
    """Mark a PDF right to left in place: /ViewerPreferences /Direction /R2L."""
    import pikepdf

    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        prefs = pdf.Root.get("/ViewerPreferences", pikepdf.Dictionary())
        prefs.Direction = pikepdf.Name.R2L
        pdf.Root.ViewerPreferences = prefs
        pdf.save(pdf_path)


def comic_info(manifest, rtl, language=None):
    """ComicInfo.xml text for a CBZ, pages in archive order."""
    fields = [("Title", manifest.get("title"))]
    for key, tag in (("series", "Series"), ("number", "Number"), ("summary", "Summary"), ("writer", "Writer")):
        if manifest.get(key) not in (None, ""):
            fields.append((tag, manifest[key]))
    fields.append(("PageCount", len(manifest["pages"])))
    lang = language or manifest.get("language")
    if lang:
        fields.append(("LanguageISO", lang))
    fields.append(("Manga", "YesAndRightToLeft" if rtl else "No"))
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<ComicInfo>"]
    for tag, value in fields:
        if value is not None:
            lines.append(f"  <{tag}>{escape(str(value))}</{tag}>")
    lines.append("  <Pages>")
    for index, entry in enumerate(manifest["pages"]):
        kind = ' Type="FrontCover"' if entry["page"] == 0 else ""
        lines.append(f'    <Page Image="{index}"{kind} />')
    lines.append("  </Pages>")
    lines.append("</ComicInfo>")
    return "\n".join(lines) + "\n"


def build_cbz(manifest, cbz_path, rtl=False, language=None):
    """Zip the page files unchanged, in reading order, with a ComicInfo.xml.

    Entries are named by page number, like the PNG export (000 is the cover)."""
    width = max(3, len(str(max(int(entry["page"]) for entry in manifest["pages"]))))
    with zipfile.ZipFile(cbz_path, "x", compression=zipfile.ZIP_STORED) as archive:
        for entry in manifest["pages"]:
            source = page_path(manifest, entry)
            archive.write(source, f"{int(entry['page']):0{width}d}{source.suffix.lower()}")
        archive.writestr("ComicInfo.xml", comic_info(manifest, rtl, language))
    return len(manifest["pages"])


def _flat_rgb(path):
    from PIL import Image

    with Image.open(path) as image:
        rgba = image.convert("RGBA")
    canvas = Image.new("RGB", rgba.size, (255, 255, 255))
    canvas.paste(rgba, mask=rgba.getchannel("A"))
    return canvas


def export_pngs(manifest, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    width = max(3, len(str(max(int(entry["page"]) for entry in manifest["pages"]))))
    for entry in manifest["pages"]:
        target = out_dir / f"{int(entry['page']):0{width}d}.png"
        _flat_rgb(page_path(manifest, entry)).save(target)
        written.append(target)
    return written


def _blank_rows(image):
    """Indices of rows whose pixels are all close to the row's mean color."""
    from PIL import ImageChops, ImageStat

    blank = []
    for y in range(image.height):
        row = image.crop((0, y, image.width, y + 1))
        mean = tuple(round(v) for v in ImageStat.Stat(row).mean)
        flat = row.copy()
        flat.paste(mean, (0, 0, row.width, 1))
        spread = ImageChops.difference(row, flat).getextrema()
        if all(high <= BLANK_ROW_TOLERANCE for _, high in spread):
            blank.append(y)
    return blank


def slice_points(height, max_height, blank_rows):
    """Cut positions for a strip of `height`: each slice <= max_height, moved to a blank row when one is near."""
    blank = sorted(blank_rows)
    cuts = []
    start = 0
    floor_share = 1 - BLANK_SEARCH_SHARE
    while height - start > max_height:
        limit = start + max_height
        floor = start + int(max_height * floor_share)
        candidates = [y for y in blank if floor <= y <= limit]
        cut = candidates[-1] if candidates else limit
        if cut <= start:
            cut = limit
        cuts.append(cut)
        start = cut
    return cuts


def export_webtoon(manifest, out_dir, width=800, max_height=1280, quality=92):
    """Stack pages at one width and cut the strip into upload slices. Returns slice heights."""
    from PIL import Image

    scaled = []
    for entry in manifest["pages"]:
        page = _flat_rgb(page_path(manifest, entry))
        height = max(1, round(page.height * width / page.width))
        scaled.append(page.resize((width, height), Image.LANCZOS))
    strip = Image.new("RGB", (width, sum(p.height for p in scaled)), (255, 255, 255))
    y = 0
    for page in scaled:
        strip.paste(page, (0, y))
        y += page.height
    cuts = slice_points(strip.height, max_height, _blank_rows(strip))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    edges = [0] + cuts + [strip.height]
    heights = []
    for index, (top, bottom) in enumerate(zip(edges, edges[1:]), start=1):
        strip.crop((0, top, width, bottom)).save(out_dir / f"{index:03d}.jpg", "JPEG", quality=quality)
        heights.append(bottom - top)
    return heights


def output_dir_problems(dirs, inputs):
    """Export folders must be new or empty and must not hold an input file."""
    sources = {Path(name).resolve() for name in inputs}
    problems = []
    for name in dirs:
        if not name:
            continue
        target = Path(name).resolve()
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            problems.append(f"output folder {name} exists and is not empty; choose a new folder")
        elif any(target == source.parent or target in source.parents for source in sources):
            problems.append(f"output folder {name} holds input files; choose another folder")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    hash_cmd = sub.add_parser("hash")
    hash_cmd.add_argument("manifest")
    hash_cmd.add_argument("--write", action="store_true", help="fill missing sha256 values in the manifest")

    check_cmd = sub.add_parser("check")
    check_cmd.add_argument("manifest")

    build_cmd = sub.add_parser("build")
    build_cmd.add_argument("manifest")
    build_cmd.add_argument("--pdf", required=True)
    build_cmd.add_argument("--light-pdf")
    build_cmd.add_argument("--light-max-edge", type=int, default=2000)
    build_cmd.add_argument("--light-quality", type=int, default=88)
    build_cmd.add_argument("--contact-sheet")
    build_cmd.add_argument("--columns", type=int, default=4)
    build_cmd.add_argument("--dpi", type=int, default=300)
    build_cmd.add_argument("--no-verify", action="store_true", help="skip the hash check")
    build_cmd.add_argument(
        "--grayscale", action="store_true", help="embed pages as 8-bit gray (black-and-white books only)"
    )

    build_cmd.add_argument("--rtl", action="store_true", help="mark the PDFs right to left (manga)")

    export_cmd = sub.add_parser("export")
    export_cmd.add_argument("manifest")
    export_cmd.add_argument("--cbz")
    export_cmd.add_argument("--png-dir")
    export_cmd.add_argument("--webtoon-dir")
    export_cmd.add_argument("--slice-width", type=int, default=800)
    export_cmd.add_argument("--slice-height", type=int, default=1280)
    export_cmd.add_argument("--language", help="ISO code for ComicInfo.xml, overrides the manifest")
    export_cmd.add_argument("--rtl", action="store_true", help="right-to-left reading in ComicInfo.xml (manga)")
    export_cmd.add_argument("--no-verify", action="store_true", help="skip the hash check")

    sheet_cmd = sub.add_parser("sheet")
    sheet_cmd.add_argument("--out", required=True)
    sheet_cmd.add_argument("--columns", type=int, default=4)
    sheet_cmd.add_argument("images", nargs="+")

    args = parser.parse_args(argv)

    if args.command == "sheet":
        missing = [name for name in args.images if not Path(name).is_file()]
        if missing:
            print(f"error: missing files: {', '.join(missing)}", file=sys.stderr)
            return 1
        unreadable = [(name, image_problem(name)) for name in args.images]
        unreadable = [f"{name}: {problem}" for name, problem in unreadable if problem]
        if unreadable:
            for problem in unreadable:
                print(f"error: {problem}", file=sys.stderr)
            return 1
        clashes = output_clashes([args.out], args.images)
        if clashes:
            for problem in clashes:
                print(f"error: {problem}", file=sys.stderr)
            return 2
        ensure_parents([args.out])
        contact_sheet([(Path(n).stem, n) for n in args.images], args.out, args.columns)
        print(f"contact sheet: {args.out}")
        return 0

    try:
        manifest = load_manifest(args.manifest)
    except ManifestError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if args.command == "hash":
        for entry in manifest["pages"]:
            path = page_path(manifest, entry)
            if not path.is_file():
                print(f"error: page {entry['page']}: file is missing", file=sys.stderr)
                return 1
            print(f"{entry['page']}\t{file_sha256(path)}\t{entry['file']}")
        if args.write:
            print(f"filled {write_missing_hashes(args.manifest)} missing sha256 values")
        return 0

    if args.command == "check" or not args.no_verify:
        problems = check_manifest(manifest)
        if problems:
            for problem in problems:
                print(f"error: {problem}", file=sys.stderr)
            return 1

    # Not part of the hash check, so --no-verify does not skip it.
    try:
        problems = image_problems(manifest)
    except ImportError:
        if args.command != "check":
            print(
                "error: Pillow is needed to open the pages; run this with "
                "uv run --with img2pdf==0.6.3 --with pillow==13.0.0",
                file=sys.stderr,
            )
            return 1
        problems = []
        print("note: Pillow is not installed, so the images were not opened")
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1
    if args.command == "check":
        print(f"ok: {len(manifest['pages'])} pages")
        return 0

    inputs = [args.manifest] + [page_path(manifest, entry) for entry in manifest["pages"]]
    if args.command == "export":
        return run_export(args, manifest, inputs)

    clashes = output_clashes([args.pdf, args.light_pdf, args.contact_sheet], inputs)
    if clashes:
        for problem in clashes:
            print(f"error: {problem}", file=sys.stderr)
        return 2

    ensure_parents([args.pdf, args.light_pdf, args.contact_sheet])
    flattened = build_pdf(manifest, args.pdf, dpi=args.dpi, grayscale=args.grayscale)
    if args.rtl:
        set_rtl(args.pdf)
    size_mb = Path(args.pdf).stat().st_size / 1e6
    print(f"pdf: {args.pdf} ({len(manifest['pages'])} pages, {size_mb:.1f} MB, lossless)")
    if flattened:
        print(f"note: flattened transparency onto white on pages {flattened}")
    if args.light_pdf:
        size = build_light_pdf(
            manifest,
            args.light_pdf,
            args.light_max_edge,
            args.light_quality,
            args.grayscale,
            dpi=args.dpi,
        )
        if args.rtl:
            set_rtl(args.light_pdf)
        print(f"light pdf: {args.light_pdf} ({size / 1e6:.1f} MB, re-encoded proof copy, not the archive)")
    if args.contact_sheet:
        contact_sheet(manifest_items(manifest), args.contact_sheet, args.columns)
        print(f"contact sheet: {args.contact_sheet}")
    if args.rtl:
        print("reading direction: right to left (/Direction /R2L)")
    return 0


def cbz_layout_problems(cbz, dirs, inputs):
    """The archive must be a new file, outside the export folders, and no folder may sit inside it."""
    if not cbz:
        return []
    target = Path(cbz).resolve()
    if target in {Path(name).resolve() for name in inputs}:
        return []  # output_clashes already reports it
    problems = []
    if target.exists():
        problems.append(f"output {cbz} already exists; choose a new path or remove it first")
    for name in dirs:
        if not name:
            continue
        folder = Path(name).resolve()
        if target == folder or folder in target.parents or target in folder.parents:
            problems.append(f"output {cbz} overlaps the export folder {name}; keep the archive outside it")
    return problems


def ensure_parents(paths):
    for name in paths:
        if name:
            Path(name).resolve().parent.mkdir(parents=True, exist_ok=True)


def run_export(args, manifest, inputs):
    if not (args.cbz or args.png_dir or args.webtoon_dir):
        print("error: give at least one of --cbz, --png-dir, --webtoon-dir", file=sys.stderr)
        return 2
    if args.slice_width < 1 or args.slice_height < 1:
        print("error: --slice-width and --slice-height must be positive", file=sys.stderr)
        return 2
    problems = output_clashes([args.cbz], inputs) + output_dir_problems(
        [args.png_dir, args.webtoon_dir], inputs
    )
    if args.png_dir and args.webtoon_dir and Path(args.png_dir).resolve() == Path(args.webtoon_dir).resolve():
        problems.append("--png-dir and --webtoon-dir are the same folder; choose two folders")
    problems += cbz_layout_problems(args.cbz, [args.png_dir, args.webtoon_dir], inputs)
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 2
    ensure_parents([args.cbz])
    if args.cbz:
        count = build_cbz(manifest, args.cbz, rtl=args.rtl, language=args.language)
        direction = "right to left" if args.rtl else "left to right"
        print(f"cbz: {args.cbz} ({count} pages, {direction})")
    if args.png_dir:
        written = export_pngs(manifest, args.png_dir)
        print(f"png: {args.png_dir} ({len(written)} files)")
    if args.webtoon_dir:
        heights = export_webtoon(manifest, args.webtoon_dir, args.slice_width, args.slice_height)
        print(
            f"webtoon: {args.webtoon_dir} ({len(heights)} slices, {args.slice_width} px wide, "
            f"tallest {max(heights)} px)"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
