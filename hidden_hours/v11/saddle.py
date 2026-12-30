"""Fit editable first-web shapes on the bent cage and measure the final skin."""
from heapq import heappop, heappush

from mathutils import Matrix, Vector as V

from .human_rig import ease, evaluated


WEB = "Thumb/Index"


def _mobility(rig, rest):
    """Spread load along the sculpt, without jumping across the thumb cleft."""
    links = [[] for _ in rest]
    for edge in rig.body.data.edges:
        i, j = edge.vertices
        length = (rest[i]-rest[j]).length
        links[i].append((length, j))
        links[j].append((length, i))
    distance = {}
    queue = []
    for i, point in enumerate(rest):
        radius = (point-rig.webs[WEB]).length
        if radius <= .013:
            heappush(queue, (radius, i))
    while queue:
        radius, i = heappop(queue)
        if i in distance:
            continue
        distance[i] = radius
        for length, j in links[i]:
            if j not in distance and radius+length < .054:
                heappush(queue, (radius+length, j))

    tips = {rig.body.vertex_groups[d.bones[-1]].index for d in rig.digits}
    mobile = {}
    for i, radius in distance.items():
        point = rest[i]
        # Leave room for Thumb 1 and the base of Thumb 2 to move together.
        # The pressure bands and the other measured webs stay fixed.
        distal = sum(g.weight for g in rig.body.data.vertices[i].groups if g.group in tips)
        weight = (1-ease(radius, .017, .054))*(1-ease(distal, .20, .70))
        weight *= ease(point.y, .016, .034)
        for name, anchor in rig.webs.items():
            if name != WEB:
                weight *= ease((point-anchor).length, .016, .025)
        if weight > 0.:
            mobile[i] = weight
    if not mobile:
        raise ValueError("No mobile skin in the Studio thumb saddle")
    return mobile


class Saddle:
    """Neutral edge, shear and area constraints shared by all phone poses."""
    def __init__(self, rig):
        self.obj = rig.body
        self.rest = [v.co.copy() for v in self.obj.data.vertices]
        self.mobile = _mobility(rig, self.rest)
        self.bars, self.faces = [], []
        for edge in self.obj.data.edges:
            self._bar(*edge.vertices, .78)
        for face in self.obj.data.polygons:
            ids = tuple(face.vertices)
            weights = tuple(self.mobile.get(i, 0.) for i in ids)
            if not any(weights):
                continue
            # The working mesh is the level-one Studio multires surface.
            # Even an original pole is surrounded by quadrilaterals here.
            a, b, c, d = ids
            self._bar(a, c, .45)
            self._bar(b, d, .45)
            twice_area = (self.rest[c]-self.rest[a]).cross(self.rest[d]-self.rest[b]).length
            self.faces.append((a, b, c, d, *weights, twice_area))

    def _bar(self, i, j, strength):
        a, b = self.mobile.get(i, 0.), self.mobile.get(j, 0.)
        if a+b:
            # Share the excess length with the outer palm. Close to the
            # landmark the same strain would show up across the whole fold.
            width = .245 - .155*min(a, b)
            length = (self.rest[i]-self.rest[j]).length
            scale = strength/max(.65, a+b)
            self.bars.append((i, j, length*(1-width), length*(1+width), a*scale, b*scale))

    def _relax(self, held, pull, *, extra_sweeps):
        goal = {i: held[i] + pull*w for i, w in self.mobile.items()}
        points = [goal.get(i, p).copy() for i, p in enumerate(held)]
        # Form the hollow first. Then taper off the pull toward that target
        # so the last few stretched edges can share their load with the palm.
        # Beyond step 111 only the alternating constraints remain active.
        # Mobility and all of the pinned contact vertices stay unchanged.
        for step in range(112 + extra_sweeps):
            attraction = 1 - ease(step, 80, 104)
            for i, weight in self.mobile.items():
                points[i] = points[i].lerp(goal[i], attraction*(.0006+.045*(1-weight)**2))
            # Alternate the sweep to keep the direction of the mesh indices
            # out of the relief. Both diagonals resist shear of each face.
            for i, j, lo, hi, a, b in (self.bars if step % 2 else reversed(self.bars)):
                span = points[j]-points[i]
                length = span.length
                if length > 1e-9 and not lo <= length <= hi:
                    correction = span*((length-min(hi, max(lo, length)))/length)
                    points[i] += correction*a
                    points[j] -= correction*b
            # The cross of the diagonals gives twice the projected area.
            # Its two gradients move opposite corners in opposite directions.
            for i, j, k, last, a, b, c, d, area in self.faces:
                u, v = points[k]-points[i], points[last]-points[j]
                normal = u.cross(v)
                size = normal.length
                if size < 1e-12 or .82*area <= size <= 1.22*area:
                    continue
                normal /= size
                du, dv = v.cross(normal), normal.cross(u)
                denom = (a+c)*du.length_squared + (b+d)*dv.length_squared
                # Let the effect fade if all four corners are near a pin.
                denom = max(denom, .40*(du.length_squared+dv.length_squared))
                scale = .42*(size-min(1.22*area, max(.82*area, size)))/denom
                points[i] += du*(a*scale)
                points[k] -= du*(c*scale)
                points[j] += dv*(b*scale)
                points[last] -= dv*(d*scale)
        return points

    def _cage(self):
        self.obj.data.shape_keys.update_tag()
        with evaluated(self.obj) as mesh:
            if len(mesh.vertices) != len(self.rest):
                raise ValueError("Check the Studio cage before fitting the first web")
            return [v.co.copy() for v in mesh.vertices]

    def fit(self, name, palm, support, *, extra_sweeps=0):
        """Store a displacement before skinning, using the posed armature's inverse."""
        key = self.obj.shape_key_add(name=name, from_mix=False)
        smooth = self.obj.modifiers["Final curvature"]
        enabled = smooth.show_viewport
        try:
            smooth.show_viewport = False
            held = self._cage()
            pull = palm.inverted() @ V((-.001, -.012, -.0035))
            cupped = self._relax(held, pull if support else .68*pull, extra_sweeps=extra_sweeps)
            # The three probes include the volume-preserving quaternion blend.
            axes = []
            key.value = 1.
            for step in (V((.001, 0, 0)), V((0, .001, 0)), V((0, 0, .001))):
                for i in self.mobile:
                    key.data[i].co = self.rest[i]+step
                axes.append(self._cage())
            for i in self.mobile:
                basis = Matrix(tuple((p[i]-held[i])*1000 for p in axes)).transposed()
                if not .95 < basis.determinant() < 1.05:
                    raise ValueError(f"Check the held first web deformation at vertex {i}")
                key.data[i].co = self.rest[i] + basis.inverted() @ (cupped[i]-held[i])
        finally:
            key.value = 0.
            smooth.show_viewport = enabled
        return key


class Reference:
    """Keep the original directed edge sample and its incident faces after subdivision."""
    def __init__(self, web, mesh):
        self.edges = {(i, j): length for i, j, length, name in web if name == WEB}
        selected = {tuple(sorted(e)): e for e in self.edges}
        self.faces = {e: [] for e in self.edges}
        self.areas = {}
        for face in mesh.polygons:
            ids = tuple(face.vertices)
            for i, j in zip(ids, ids[1:]+ids[:1]):
                edge = selected.get((min(i, j), max(i, j)))
                if edge is not None:
                    self.faces[edge].append(face.index)
                    self.areas[face.index] = face.area
        if not self.edges or not all(self.faces.values()) or min(self.areas.values()) <= 0.:
            raise ValueError("Incomplete neutral first web")

    def measure(self, mesh, points):
        lengths = {(i, j): (points[i]-points[j]).length/d for (i, j), d in self.edges.items()}
        areas = {i: mesh.polygons[i].area/a for i, a in self.areas.items()}
        high = [edge for edge, ratio in lengths.items() if ratio > 1.8]
        touched = {i for edge in high for i in self.faces[edge]}
        # Follow the same W01 edges even if the maximum moves elsewhere.
        witnesses = ((35419, 35422), (17306, 35418), (35404, 35405))
        watched = {f"{i}-{j}": round(lengths[i, j], 6)
                   for i, j in witnesses if (i, j) in lengths}
        return dict(edges=len(lengths), faces=len(areas),
                    edge_min=round(min(lengths.values()), 6), edge_max=round(max(lengths.values()), 6),
                    shortest=list(min(lengths, key=lengths.get)),
                    longest=list(max(lengths, key=lengths.get)), watched=watched,
                    above_1_8=len(high), below_half=sum(x < .5 for x in lengths.values()),
                    rest_mm2=round(sum(self.areas.values())*1e6, 5),
                    affected_mm2=round(sum(self.areas[i] for i in touched)*1e6, 5),
                    area_min=round(min(areas.values()), 6), area_max=round(max(areas.values()), 6),
                    smallest_face=min(areas, key=areas.get), largest_face=max(areas, key=areas.get),
                    faces_below_half=sum(x < .5 for x in areas.values()))
