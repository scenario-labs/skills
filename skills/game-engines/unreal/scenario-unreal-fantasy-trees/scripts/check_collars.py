"""Check all first caps against a closed, triangulated stock OBJ. Python 3.9+, no packages."""
import argparse
import json
import math
from pathlib import Path

import crown


EPS = 1.e-6  # cm. Count grazing contact as a failure.


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


def edges(triangle):
    a, b, c = triangle
    return crown.sub(b, a), crown.sub(c, b), crown.sub(a, c)


def axes(first, second):
    """Separating axes, including in-plane edge normals for coplanar faces."""
    left, right = edges(first), edges(second)
    for sides in (left, right):
        normal = crown.cross(sides[0], sides[1])
        yield normal
        for side in sides:
            yield crown.cross(normal, side)
    for a in left:
        for b in right:
            yield crown.cross(a, b)


def touches(first, second):
    for axis in axes(first, second):
        margin = EPS * math.hypot(*axis)
        a = [dot(axis, p) for p in first]
        b = [dot(axis, p) for p in second]
        if max(a) + margin < min(b) or max(b) + margin < min(a):
            return False
    return True


class FirstCap(crown.Mesh):
    """Keep the actual first fan, including its random ridges and fitted transform."""
    def cap(self, faces, ring, normal, reverse):
        first = not faces
        super().cap(faces, ring, normal, reverse)
        if first:
            self.triangles = [tuple(self.vertices[i-1][0] for i, _, _ in f) for f in faces]


class Probe:
    def __init__(self, socket, seed):
        mesh = FirstCap()
        mesh.graft(socket, seed)
        self.seed = socket["seed"]
        self.centre = crown.add(socket["base_cm"], crown.collar_fit(socket)[0])
        self.faces = mesh.triangles
        points = [p for f in self.faces for p in f]
        self.low = [min(coords) - EPS for coords in zip(*points)]
        self.high = [max(coords) + EPS for coords in zip(*points)]
        self.hits = []
        self.contact = False


def check(spec, path):
    crown.validate(spec)
    probes = [Probe(s, spec["seed"]) for s in spec["sockets"]]
    for face in crown.stock_faces(path):
        a, b, c = face
        z0, z1 = min(a[2], b[2], c[2]), max(a[2], b[2], c[2])
        y0, y1 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        for p in probes:
            if z1 < p.low[2] or z0 > p.high[2] or y1 < p.low[1] or y0 > p.high[1]:
                continue
            # Keep both X rays even when the bark is far outside the cap bounds.
            if y0 <= p.centre[1] <= y1 and z0 <= p.centre[2] <= z1:
                hit = crown.ray_hit(p.centre, a, b, c)
                if hit is not None:
                    p.hits.append(hit)
                elif touches((p.centre,) * 3, face):
                    # The ray can run along a flat face with odd parity at both ends.
                    p.hits.append(0.)
            if p.contact or max(a[0], b[0], c[0]) < p.low[0] or min(a[0], b[0], c[0]) > p.high[0]:
                continue
            p.contact = any(touches(cap, face) for cap in p.faces)
    return {"sockets": len(probes),
            "outside_or_ambiguous": [p.seed for p in probes if not crown.inside(p.hits)],
            "cap_contact": [p.seed for p in probes if p.contact]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("stock", type=Path)
    args = parser.parse_args()
    try:
        report = check(json.loads(args.spec.read_text(encoding="utf-8-sig")), args.stock)
    except (OSError, KeyError, ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(report))
    return int(bool(report["outside_or_ambiguous"] or report["cap_contact"]))


if __name__ == "__main__":
    raise SystemExit(main())
