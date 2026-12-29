"""Write a bare crown in stock space, in centimeters, +Z up. Python 3.9+, no packages."""

import argparse
import json
import math
import random
from pathlib import Path


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x * k for x in a)


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def unit(a):
    length = math.hypot(*a)
    if length < 1e-10 or not math.isfinite(length):
        raise ValueError("Degenerate direction")
    return mul(a, 1 / length)


def side_of(axis):
    return unit(cross(axis, (0, 0, 1) if abs(axis[2]) < .9 else (1, 0, 0)))


def direction(axis, phase, turn):
    u = side_of(axis)
    v = cross(axis, u)
    a, e = math.radians(phase), math.radians(turn)
    around = add(mul(u, math.cos(a)), mul(v, math.sin(a)))
    return unit(add(mul(axis, math.cos(e)), mul(around, math.sin(e))))


class Mesh:
    """Shared positions at the bark seam, separate UVs and hard cap normals."""
    def __init__(self, bark_uv=False):
        self.vertices, self.uv, self.normals, self.groups = [], [], [], {}
        self.bark_uv = bark_uv

    def cap(self, faces, ring, normal, reverse):
        self.normals.append(normal)
        corners = []
        for j, vertex in enumerate(ring):
            a = math.tau*j/len(ring)
            self.uv.append((.5 + .5*math.cos(a), .5 + .5*math.sin(a)))
            corners.append((vertex, len(self.uv), len(self.normals)))
        for j in range(1, len(ring)-1):
            face = (corners[0], corners[j], corners[j+1])
            faces.append(face[::-1] if reverse else face)

    def branch(self, faces, path, radii, sides, rng, collar):
        ridges = [rng.uniform(.89, 1.09) for _ in range(sides)]
        # Keep shape draws independent of whether the destination imports vertex colors.
        shades = [rng.uniform(.72, 1.18) for _ in range(sides)]
        # Set the repeat before the buried collar adjustment. Offset the pattern
        # per shoot using its position without advancing the growth RNG.
        pitch_cm = max(12., math.tau * radii[0]) if self.bark_uv else 100.
        phase = sum(path[0]) / pitch_cm % 1. if self.bark_uv else 0.
        distance = 0.
        u = None
        previous = None
        for i, center in enumerate(path):
            axis = unit(sub(path[min(i+1, len(path)-1)], path[max(i-1, 0)]))
            if u is not None:
                # Parallel transport prevents a sudden seam flip near vertical.
                u = unit(cross(cross(axis, u), axis))
                distance += math.dist(center, path[i-1])
            else:
                u = side_of(axis)
                # Move the buried cap only, leaving the transported frame intact.
                if collar:
                    offset, scale = collar
                    center = add(center, offset)
                    radii[0] *= scale
            v = cross(axis, u)
            ring = []
            normal_start = len(self.normals) + 1
            for j in range(sides):
                a = math.tau*j/sides + .06*i
                out = add(mul(u, math.cos(a)), mul(v, math.sin(a)))
                point = add(center, mul(out, radii[i]*ridges[j]))
                self.vertices.append((point, shades[j]))
                self.normals.append(out)
                ring.append(len(self.vertices))
            row = []
            along = phase + distance/pitch_cm
            for j in range(sides + 1):
                self.uv.append((j/sides, along))
                row.append((ring[j % sides], len(self.uv), normal_start + j % sides))
            if previous is not None:
                for j in range(sides):
                    a, b = previous[j:j+2]
                    d, c = row[j:j+2]
                    faces.extend(((a, b, c), (a, c, d)))
            else:
                self.cap(faces, ring, mul(axis, -1), True)
            previous = row
        self.cap(faces, ring, axis, False)

    def graft(self, socket, seed):
        rng = random.Random((seed << 32) + socket["seed"])
        faces = self.groups[socket["seed"]] = []

        def grow(start, axis, radius, length, order, collar=None):
            steps = 3 + order
            path = [tuple(start)]
            heading = axis
            phase = rng.uniform(0., 360.)
            for i in range(steps):
                turn = 0. if i == 0 else rng.uniform(9., 29.)
                heading = direction(heading, phase, turn)
                phase += rng.uniform(112., 208.)
                heading = unit(add(add(heading, mul(sub(axis, heading), .21)),
                                   (0., 0., .09 if order < 3 else .018)))
                path.append(add(path[-1], mul(heading, length/steps*rng.uniform(.82, 1.18))))
            leader = rng.uniform(.53, .68) if order else .08
            radii = [radius*(1. - (1.-leader)*i/steps)**.82 for i in range(steps+1)]
            radii[0] *= 1.13
            tint = rng.uniform(.88, 1.10)
            first = len(self.vertices)
            self.branch(faces, path, radii, max(4, min(16, 5 + round(radius*1.6))), rng, collar)
            for index in range(first, len(self.vertices)):
                p, shade = self.vertices[index]
                self.vertices[index] = (p, min(1., .75 * tint * shade))
            if not order:
                return
            grow(path[-1], direction(heading, phase, rng.uniform(10., 32.)),
                 radii[-1], length*rng.uniform(.51, .70), order-1)
            sites = [steps-1, steps//2]
            if order > 1 and rng.random() < .72:
                sites.append(1)
            for i in sites:
                phase += rng.uniform(106., 174.)
                tangent = unit(sub(path[i+1], path[i-1]))
                side = direction(tangent, phase, rng.uniform(38., 72.))
                grow(path[i], side, radii[i]*rng.uniform(.36, .57),
                     length*rng.uniform(.34, .63), order-1)

        grow(socket["base_cm"], unit(socket["axis"]), socket["radius_cm"],
             socket["length_cm"], socket["orders"], collar_fit(socket))

    def write(self, path, vertex_color):
        with path.open("x", encoding="ascii", newline="\n") as out:
            repeat = "per shoot circumference (minimum 12 cm)" if self.bark_uv else "per meter"
            out.write(f"# Centimeters, Z up, stock origin. UV V repeats {repeat}.\n")
            for p, shade in self.vertices:
                rgb = (shade,) * 3 if vertex_color else ()
                out.write("v " + " ".join(f"{n:.12g}" for n in p + rgb) + "\n")
            for uv in self.uv:
                out.write("vt %.10g %.10g\n" % uv)
            for normal in self.normals:
                out.write("vn %.10g %.10g %.10g\n" % normal)
            for seed, faces in self.groups.items():
                out.write(f"g shoot_{seed}\n")
                for face in faces:
                    out.write("f " + " ".join("%d/%d/%d" % c for c in face) + "\n")


def collar_fit(socket):
    offset = socket.get("collar_offset_cm", [0., 0., 0.])
    scale = socket.get("collar_scale", 1.)
    if (not isinstance(offset, list) or len(offset) != 3
            or not all(type(x) in (float, int) and math.isfinite(x) for x in (*offset, scale)) or scale <= 0.):
        raise ValueError(f"Invalid collar for socket {socket['seed']}")
    return offset, scale


def validate(spec):
    sockets = spec["sockets"]
    if not isinstance(sockets, list) or not sockets:
        raise ValueError("Provide at least one socket")
    for item in [spec, *sockets]:
        if type(item["seed"]) is not int or not 0 <= item["seed"] < 2**32:
            raise ValueError("Each seed must be an unsigned 32-bit integer")
    if len({s["seed"] for s in sockets}) != len(sockets):
        raise ValueError("Duplicate socket seed")
    for s in sockets:
        collar_fit(s)
        p, a = s["base_cm"], s["axis"]
        r, length, order = s["radius_cm"], s["length_cm"], s["orders"]
        if (len(p) != 3 or len(a) != 3 or not all(math.isfinite(x) for x in (*p, *a, r, length))
                or math.hypot(*a) < 1.e-6 or r <= 0. or length < 7*r
                or type(order) is not int or not 1 <= order <= 5):
            raise ValueError(f"Invalid socket {s['seed']}")


def stock_faces(path):
    """Yield triangular OBJ faces in stock space, then raise if the mesh has open edges.

    A cap can leave through a hole without touching any face, so an open stock proves nothing.
    Edges are matched by position: exporters split vertices at UV seams.
    """
    points = []
    welded = {}
    unpaired = set()
    seen = set()
    with path.open(encoding="utf-8-sig") as file:
        for line in file:
            row = line.split("#", 1)[0].split()
            if not row:
                continue
            if row[0] == "v":
                point = tuple(map(float, row[1:4]))
                if len(point) != 3 or not all(map(math.isfinite, point)):
                    raise ValueError("Invalid stock vertex")
                points.append(point)
            if row[0] != "f":
                continue
            if len(row) != 4:
                raise ValueError("Triangulate the stock OBJ first")
            ids = [int(field.split("/")[0]) for field in row[1:]]
            if any(not idx or abs(idx) > len(points) for idx in ids):
                raise ValueError("Invalid stock vertex index")
            face = tuple(points[i-1 if i > 0 else i] for i in ids)
            corners = [welded.setdefault(p, len(welded)) for p in face]
            key = tuple(sorted(corners))
            if key in seen and len(set(key)) == 3:
                raise ValueError("The stock holds a face twice. Remove duplicate faces first")
            seen.add(key)
            for i, first in enumerate(corners):
                second = corners[i-1]
                if first != second:
                    unpaired ^= {(min(first, second), max(first, second))}
            yield face
    if unpaired or not welded:
        raise ValueError(f"The stock is not closed: {len(unpaired)} open edges. Close it before fitting")


def inside(hits):
    """Require odd parity in both directions and reject points on the surface."""
    return (not any(abs(h) <= 1e-6 for h in hits)
            and all(sum(h*sign > 0 for h in hits) % 2 for sign in (-1, 1)))


def on_face(point, a, b, c):
    """Whether the point lies on the triangle, within 1e-6 cm of its plane."""
    if any(not min(axis)-1e-6 <= p <= max(axis)+1e-6 for p, axis in zip(point, zip(a, b, c))):
        return False
    normal = cross(sub(b, a), sub(c, a))
    size = math.hypot(*normal)
    if size < 1e-12 or abs(dot(normal, sub(point, a))) > 1e-6*size:
        return False
    return all(dot(normal, cross(sub(q, p), sub(point, p))) >= -1e-6*size
               for p, q in ((a, b), (b, c), (c, a)))


def side(point, a, b):
    """Side of edge ab the point is on, seen along X. Faces sharing an edge must agree.

    A point exactly on the edge counts as moved by (e, e*e) in YZ for a vanishing e. A crossing
    through an edge or a vertex then counts once, and a tangency counts zero or two times.
    """
    if a[1:] > b[1:]:
        return -side(point, b, a)
    y, z = b[1]-a[1], b[2]-a[2]
    return y*(point[2]-a[2]) - z*(point[1]-a[1]) or -z or y


def ray_hit(point, a, b, c):
    """Signed X distance from point to the triangle, 0 on the surface, or None for a miss."""
    if on_face(point, a, b, c):
        return 0.
    signs = [side(point, p, q) > 0 for p, q in ((a, b), (b, c), (c, a))]
    v, w = sub(b, a), sub(c, a)
    det = v[1]*w[2] - w[1]*v[2]
    if len(set(signs)) > 1 or not det:
        return None
    t = ((point[1]-a[1])*w[2] - (point[2]-a[2])*w[1]) / det
    u = ((point[2]-a[2])*v[1] - (point[1]-a[1])*v[2]) / det
    return a[0] + t*v[0] + u*w[0] - point[0]


def check_stock(path, sockets):
    """Test fitted collar centers with +/- X rays through a closed triangular OBJ."""
    probes = [(add(s["base_cm"], collar_fit(s)[0]), s["seed"], []) for s in sockets]
    for a, b, c in stock_faces(path):
        low, high = min(a[2], b[2], c[2]), max(a[2], b[2], c[2])
        for center, _, hits in probes:
            if not low <= center[2] <= high:
                continue
            hit = ray_hit(center, a, b, c)
            if hit is not None:
                hits.append(hit)
    for _, seed, hits in probes:
        if not inside(hits):
            raise ValueError(f"Socket {seed} outside, on the surface or ambiguous. Check stock closure and axes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--stock", type=Path, help="check centers against a closed triangular stock OBJ")
    parser.add_argument("--vertex-color", action="store_true", help="append RGB shading to OBJ vertices")
    parser.add_argument("--bark-uv", action="store_true",
                        help="tile bark along each shoot by its initial circumference (minimum 12 cm)")
    args = parser.parse_args()
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8-sig"))
        validate(spec)
        if args.stock:
            check_stock(args.stock, spec["sockets"])
        mesh = Mesh(bark_uv=args.bark_uv)
        for socket in spec["sockets"]:
            mesh.graft(socket, spec["seed"])
        mesh.write(args.output, args.vertex_color)
    except (OSError, KeyError, ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))
    axes = list(zip(*(p for p, _ in mesh.vertices)))
    print(json.dumps({"shoots": len(mesh.groups), "triangles": sum(map(len, mesh.groups.values())),
                      "min_cm": list(map(min, axes)), "max_cm": list(map(max, axes))}))


if __name__ == "__main__":
    main()
