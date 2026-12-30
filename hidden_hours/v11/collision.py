"""Sparse evidence of actual crossings on the final skin and nail triangles."""
from collections import Counter

from mathutils import Vector
from mathutils.bvhtree import BVHTree


def bone(obj, vertex):
    weight = max(vertex.groups, key=lambda group: group.weight, default=None)
    return obj.vertex_groups[weight.group].name if weight else obj.name


class Surface:
    """Reuse anatomical labels from the open pair, triangulate each evaluated pose."""
    def __init__(self, rig, rest=None):
        self.rig, self.rest = rig, rest
        self.points = []
        self.faces = []
        self.labels = rest.labels if rest else []
        self.web = rest.web if rest else []
        self.parts = []

    def add(self, obj, mesh, points):
        start = len(self.points)
        self.parts.append((obj.name, len(points), len(mesh.polygons)))
        self.points.extend(points)
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            a, b, c = tri.vertices
            self.faces.append((a+start, b+start, c+start))
        if self.rest:
            return
        if obj != self.rig.body:
            digit = self.rig.digits[self.rig.nails.index(obj)]
            self.labels.extend([digit.name + " nail"]*len(points))
            return
        self.labels.extend(bone(obj, v) for v in mesh.vertices)
        # Connected edges across each measured web provide a local control
        # even when the fold is severe but the skin has yet to intersect.
        for edge in mesh.edges:
            i, j = edge.vertices
            p = mesh.vertices[i].co
            if not .047 < p.y < .126:
                continue
            for name, anchor in self.rig.webs.items():
                if (p-anchor).length_squared < .012**2:
                    length = (points[i] - points[j]).length
                    if length > .0001:
                        self.web.append((i+start, j+start, length, name))
                    break

    def finish(self):
        if self.rest and self.parts != self.rest.parts:
            raise ValueError("Hand surface topology changed during animation")
        self.tree = BVHTree.FromPolygons(self.points, self.faces, all_triangles=True)

    def release(self):
        # Retain only the part table, anatomical labels and neutral web lengths.
        self.points.clear()
        self.faces.clear()
        self.tree = None

    def stretch(self):
        ratio, name = max((((self.points[i]-self.points[j]).length/length, name)
                           for i, j, length, name in self.web), default=(0., ""))
        return [name, round(ratio, 3)]

    def part(self, triangle):
        names = [self.labels[i] for i in triangle]
        return names[1] if names[1] == names[2] else names[0]


def _straddles(triangle, other):
    a, b, c = triangle
    axis = (b-a).cross(c-a)
    epsilon = axis.length * .0000001
    distances = [axis.dot(p-a) for p in other]
    return min(distances) < -epsilon and max(distances) > epsilon


def _attached(a, b):
    # A cuticle enters its own distal skin by design. A nail hitting another
    # digit, even on the same hand, is a real crossing.
    return a.endswith(" nail") and b in (a, a[:-5] + " 3")


def inspect(left, right):
    """Count intersecting face pairs once. Keep only the largest four groups."""
    left.finish()
    right.finish()
    groups, locations = Counter(), {}
    summary = {}
    for key, a, b in (("left_self", left, left), ("right_self", right, right),
                      ("between", left, right)):
        count = 0
        pairs = a.tree.overlap(b.tree)
        if a is b:
            pairs = sorted({(min(i, j), max(i, j)) for i, j in pairs if i != j})
        else:
            pairs.sort()
        for i, j in pairs:
            ta, tb = a.faces[i], b.faces[j]
            if a is b and any(v in tb for v in ta):
                continue
            ma, mb = a.part(ta), b.part(tb)
            if a is b and (_attached(ma, mb) or _attached(mb, ma)):
                continue
            pa, pb = [a.points[v] for v in ta], [b.points[v] for v in tb]
            if not (_straddles(pa, pb) and _straddles(pb, pa)):
                continue
            count += 1
            pair = " / ".join(sorted((a.rig.side+" "+ma, b.rig.side+" "+mb)))
            groups[pair] += 1
            if pair not in locations:
                centre = sum(pa+pb, Vector()) / 6
                locations[pair] = [round(x*1000, 2) for x in centre]
        summary[key] = count
    summary["examples"] = [dict(parts=pair, pairs=count, near_mm=locations[pair])
                           for pair, count in groups.most_common(4)]
    if left.rest:
        summary["max_web_ratio"] = {s.rig.side: s.stretch() for s in (left, right)}
    left.release()
    right.release()
    return summary
