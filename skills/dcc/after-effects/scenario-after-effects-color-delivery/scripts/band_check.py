#!/usr/bin/env python3
"""Measure banding on one row or column of a rendered frame: distinct 8-bit levels and flat-run widths.

Usage: python3 band_check.py FRAME.(png|tif) [row] [--col X] [--span A B] [--max-run N]
A gradient bands across its slope. On a vertical one (a sky) every row is one flat level: measure a column with --col X.
--span A B keeps pixels A to B of the line: the sky alone, without the flat ground under it.
Hard banding shows as few levels and long, equal runs (every run the same width). Dithered or grained output shows
a median run of 1 or 2 px. With --max-run N, exit 1 when the median run is over 2 px or the widest run over N px
(16 = one x264 macroblock: an encoder that flattened grain over two blocks shows 32). Needs ImageMagick (`magick`) on PATH. Standard library only.
"""
import subprocess
import sys


def main():
    args = sys.argv[1:]
    max_run = None
    if "--max-run" in args:
        i = args.index("--max-run"); max_run = int(args[i + 1]); del args[i:i + 2]
    col = span = None
    if "--col" in args:
        i = args.index("--col"); col = int(args[i + 1]); del args[i:i + 2]
    if "--span" in args:
        i = args.index("--span"); span = (int(args[i + 1]), int(args[i + 2])); del args[i:i + 3]
    f = args[0]
    y = int(args[1]) if len(args) > 1 else None
    if col is not None:
        crop, line = "1x0+%d+0" % col, "column %d" % col
    else:
        if y is None:
            h = int(subprocess.run(["magick", "identify", "-format", "%h", f], capture_output=True, text=True).stdout.split()[0])
            y = h // 2
        crop, line = "0x1+0+%d" % y, "row %d" % y
    raw = subprocess.run(["magick", f, "-alpha", "off", "-colorspace", "gray", "-depth", "8", "-crop", crop, "+repage", "gray:-"],
                         capture_output=True).stdout
    row = list(raw)
    if span:
        row = row[span[0]:span[1]]
        line += ", px %d to %d" % span
    if not row:
        sys.exit("band_check: no pixel read on %s of %s" % (line, f))
    runs, cur = [], 1
    for a, b in zip(row, row[1:]):
        if a == b:
            cur += 1
        else:
            runs.append(cur)
            cur = 1
    runs.append(cur)
    print("%s %s: %d levels (min %d, max %d), widest flat run %d px, median run %d px"
          % (f, line, len(set(row)), min(row), max(row), max(runs), sorted(runs)[len(runs) // 2]))
    med = sorted(runs)[len(runs) // 2]
    if max_run is not None and (med > 2 or max(runs) > max_run):
        print("FAIL: median run %d px (limit 2), widest run %d px (limit %d)" % (med, max(runs), max_run))
        sys.exit(1)


if __name__ == "__main__":
    main()
