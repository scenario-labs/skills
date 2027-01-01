"""Resolve a clip name to its folder under assets/video/. The clip tools replace and delete files there, so a
name that is a path or a glob pattern is refused.
usage: python tools/clip_paths.py <clip>   (prints the folder)"""
import sys


def clip_dir(name):
    if name in ('', '.', '..') or any(c in '/\\:*?[' or c < ' ' for c in name):
        sys.exit(f'{name!r} is not a clip name: give the name of one folder under assets/video/, not a path or a pattern')
    return f'assets/video/{name}'


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    print(clip_dir(sys.argv[1]))
