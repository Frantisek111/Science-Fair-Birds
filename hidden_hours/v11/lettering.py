"""Editable vocal pages in the world of the shot, built only from the owner's map."""
from bisect import bisect_left
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import accumulate
import json
from math import radians, tanh
from os import environ
from pathlib import Path

import bpy
from mathutils import Euler, Vector as V

from . import cinema
from .contract import NATIVE, OUTDOOR


@dataclass(frozen=True)
class Page:
    line: int
    part: int
    first: int
    stop: int
    words: tuple[str, ...]


def read(ctx, home):
    """Reuse the line audit before letting any text into the scene or its file."""
    import check_words
    import score

    try:
        private = (Path(home)/"Private").resolve(strict=True)
        path = check_words.private(private/"MapV2"/"words.json")
        source = check_words.private(private/"OwnerV1"/"Timing.lrc")
        if (ctx.timeline.get("version") != "MapV2"
                or not all(p.is_relative_to(private) for p in (source, path))
                or sha256(source.read_bytes()).hexdigest() != ctx.timeline["line_source_sha256"]):
            raise ValueError
        phrases = check_words.pages(path, score.read_lines(source))
        rows = json.loads(path.read_text(encoding="utf-8-sig"))
        pages = [Page(row["line"], row["page"], p.first, p.stop, p.words)
                 for row, p in zip(rows, phrases, strict=True)]
        if (len(pages) != 62 or sum(len(p.words) for p in pages) != 194
                or any(not 0 <= p.first < p.stop <= 2880 for p in pages)
                or any(p.stop > q.first for p, q in zip(pages, pages[1:]))):
            raise ValueError
    except Exception:
        raise ValueError("Check the original local cue file and MapV2 page ownership") from None
    return pages


@dataclass(frozen=True)
class Placement:
    # Gate measured left to right and bottom to top. Depth behind focus in m.
    box: tuple
    depth: float
    yaw: float
    alignment: str
    direction: int
    weight: str = "regular"
    two_lines: bool = False
    output: float = 2.6
    register: int | None = None
    right_limit: float = .973


# Each composition has a physical offset from the focal plane. This keeps
# the captured image and the true emissive screen graphics independent.
_LAYOUTS = {
    # A quiet left opening beside the branch, a sweep behind the feeder
    # and a shorter response on the far side of the tree.
    "glade": Placement((.077, .427, .599, .768), 1.67, -6., "LEFT", 1, "light"),
    "trunk": Placement((.093, .584, .701, .892), 2.21, 4., "RIGHT", -1, "semi"),
    "path": Placement((.077, .522, .604, .828), 1.27, -4., "LEFT", 1, "regular", True),
    "canopy": Placement((.406, .623, .913, .905), 1.84, 5., "RIGHT", -1, "semi"),
    # A change in scale and direction around the physical cabinet.
    "eave": Placement((.067, .533, .415, .863), .47, -8., "LEFT", 1, "semi", True),
    "wall": Placement((.602, .473, .931, .809), .39, 7., "RIGHT", -1, "regular", True),
    "glass": Placement((.061, .331, .409, .637), .51, -5., "RIGHT", 1),
    # Leave the bird's gaze and the right edge of the cheek clear.
    "nape": Placement((.070, .571, .438, .866), .027, -3., "LEFT", 1, "semi"),
    "crown": Placement((.077, .649, .492, .917), .032, -4., "LEFT", -1, "regular"),
    "back": Placement((.075, .637, .415, .893), .023, 3., "RIGHT", 1, "semi", True),
    # Let the near fan cross the last strokes. The long lens has its own drift.
    "wing": Placement((.065, .534, .507, .866), .216, -6., "LEFT", 1, "semi", False, 3.),
    "ahead": Placement((.576, .449, .931, .812), .227, 7., "RIGHT", -1, "semi", True, 3.),
    "rise": Placement((.101, .627, .593, .901), .182, -4., "RIGHT", 1, "semi", False, 3.),
    "brake": Placement((.075, .449, .473, .790), .215, 4., "LEFT", 1, "semi"),
    # Keep text a few millimetres beyond the claws, clear of the pad.
    "ice": Placement((.062, .594, .357, .875), .018, -4., "LEFT", 1, "semi", False, 2.25),
    "grip": Placement((.679, .526, .934, .839), .015, 3., "RIGHT", -1, "semi", True, 2.4),
    "lip": Placement((.062, .517, .381, .801), .017, -4., "RIGHT", 1, "semi"),
    # Landing proof. The first power stroke crosses a broad page, a shorter
    # reply sits ahead of the beak, then the phrase follows the rear toes.
    "launch": Placement((.072, .482, .560, .851), .155, -7., "LEFT", 1, "semi", False, 2.92),
    "lead": Placement((.539, .477, .914, .856), .162, 5., "RIGHT", -1, "semi", True, 2.78),
    "fan": Placement((.089, .582, .551, .901), .152, -3., "LEFT", 1, "regular", False, 3.),
    "reach": Placement((.067, .459, .428, .815), .016, -4., "LEFT", 1, "semi", False, 2.48),
    "grasp": Placement((.065, .541, .415, .811), .012, -5., "LEFT", 1, "semi", False, 2.48),
    "fold": Placement((.067, .564, .471, .898), .080, 4., "LEFT", 1, "regular", True, 2.76),
    # Follow the beak down the right side of the tray and lift the
    # next phrase above the gap from the bird's eye to the fixed optic.
    "perch": Placement((.684, .512, .927, .848), .018, -5., "LEFT", 1, "regular", True),
    "dip": Placement((.699, .437, .937, .833), .011, 4., "RIGHT", -1, "semi", True,
                     2.48, register=801),
    "seed": Placement((.648, .518, .925, .881), .009, 4., "LEFT", 1, "semi", True, 2.38),
    "turn": Placement((.486, .715, .807, .909), .016, -3., "LEFT", 1, "regular", False,
                      2.54, register=880),
    "look": Placement((.346, .692, .682, .908), .027, 3., "RIGHT", -1, "semi"),
    # The barrel sits on the right. Follow the left-hand space through the
    # reverse cut. The response begins on the same side as the indoor rail.
    "barrel": Placement((.073, .492, .417, .816), .006, -4., "LEFT", 1,
                        "regular", True, 2.44),
    "aperture": Placement((.081, .338, .389, .612), .006, 2., "LEFT", 1,
                          "semi", False, 2.41, right_limit=.412),
    "through": Placement((.081, .338, .389, .612), .142, 2., "LEFT", 1,
                         "semi", False, 2.41, right_limit=.412),
    "reply": Placement((.602, .588, .924, .882), .136, 3., "RIGHT", -1,
                       "regular", False, 2.27),
    # The observer's hand defines a negative space beside the phone.
    "pick": Placement((.069, .523, .405, .819), .112, -5., "LEFT", 1, "regular", True, 1.94),
    "tap": Placement((.077, .609, .450, .901), .121, 3., "RIGHT", -1, "semi", True, 2.02),
    "rail": Placement((.602, .588, .924, .882), .154, 7., "RIGHT", -1, "regular", False, 2.),
    # Constrain the letterforms to the other side of the notebook lid.
    "keys": Placement((.690, .546, .937, .864), .152, 6., "RIGHT", -1, "semi", True, 2.),
    "row": Placement((.676, .353, .924, .717), .162, 5., "RIGHT", 1, "regular", True, 1.96),
    "edge": Placement((.063, .546, .273, .866), .128, -7., "LEFT", 1, "semi", True, 1.88),
    # The rail stays almost fixed through the day. Leave room for the
    # raised bill and let the tail pass under the lower line.
    "morning": Placement((.065, .610, .415, .900), .043, -4., "LEFT", 1,
                         "regular", True, 2.41, right_limit=.436),
    "noon": Placement((.071, .451, .364, .786), .027, 3., "RIGHT", -1,
                      "semi", True, 2.63, right_limit=.394),
    "afternoon": Placement((.080, .557, .401, .850), .036, -6., "LEFT", 1,
                           "regular", True, 2.34, right_limit=.429),
    "departed": Placement((.068, .506, .437, .848), .094, 4., "LEFT", 1,
                          "semi", True, 2.23, right_limit=.467),
    "clearing": Placement((.083, .436, .408, .765), .150, 6., "RIGHT", -1,
                          "light", True, 2.55, right_limit=.453),
    # Keep the graph and its visible disclosure clear. The angled lid
    # straightens before the camera moves in to read the date columns.
    "lid": Placement((.716, .407, .934, .819), .096, 5., "RIGHT", -1, "regular", True, 1.97),
    "column": Placement((.706, .223, .938, .597), .081, -3., "LEFT", 1,
                        "semi", True, 2.08, register=2025),
    "tick": Placement((.731, .568, .939, .848), .072, -6., "RIGHT", 1, "semi", False, 2.02),
    "stack": Placement((.715, .389, .907, .817), .114, 5., "LEFT", 1, "regular", True, 1.86),
    "still": Placement((.694, .244, .922, .555), .087, 3., "RIGHT", -1, "light", False, 2.24),
    "count": Placement((.708, .313, .942, .753), .094, 6., "RIGHT", -1, "semi", True, 2.),
    "away": Placement((.705, .512, .927, .886), .122, -4., "LEFT", 1, "regular", True, 1.92),
    # Look out past the newly visible eye. Then carry 29.1 through the
    # reverse, leaving the central band of the clearing for the inscription.
    "return": Placement((.078, .524, .440, .864), .081, -4., "LEFT", 1, "semi"),
    "breath": Placement((.113, .656, .467, .905), .113, 5., "RIGHT", -1, "regular"),
    "settle": Placement((.089, .261, .455, .624), .092, -3., "LEFT", 1, "regular", True),
    "depart": Placement((.076, .534, .456, .898), .152, 3., "RIGHT", -1, "semi", True),
    "lift": Placement((.069, .626, .486, .898), .238, -5., "LEFT", 1, "semi"),
    "echo": Placement((.133, .744, .603, .922), .328, 2., "CENTER", 1, "regular", output=2.24),
    "bough": Placement((.111, .738, .635, .899), .371, -3., "LEFT", 1, "light", output=2.14),
    "winter": Placement((.139, .752, .613, .906), .296, 1., "RIGHT", -1, "regular", output=2.20),
}


# One cut can interrupt a sung page. The unsplit page owns its timing,
# while each side of the cut uses a composition specific to its subject.
_SHOTS = {
    "garden": ("glade", "trunk", "path", "canopy"),
    "product": ("eave", "wall", "glass"),
    "portrait": ("nape", "crown", "back"),
    "flight": ("wing", "ahead", "rise", "brake"),
    "feet": ("ice", "lip", "grip"),
    "feeding": ("perch", "dip", "seed", "turn", "look"),
    "lens": ("barrel", "aperture"),
    "record": ("through", "reply"),
    "phone": ("pick", "tap", "rail"),
    "desk": ("keys", "row", "edge"),
    "visits": ("morning", "noon", "afternoon"),
    "dusk": ("departed", "clearing"),
    "departure": ("return", "breath", "lift", "echo"),
    "titles": ("echo", "bough", "winter"),
}
# The landing phrase carries movement from the retreating wing to the left
# of the foot without making the distant words sit across the point of grip.
_MARKS = {
    "garden": {1: ("glade", "trunk", "path"), 2: ("canopy", "glade")},
    "product": {3: ("wall", "eave"), 4: ("glass", "wall")},
    "portrait": {4: ("crown", "back"), 5: ("nape", "crown"), 6: ("back", "nape")},
    "flight": {6: ("ahead", "wing"), 7: ("ahead", "rise"), 8: ("wing", "brake")},
    "feet": {8: ("lip", "ice"), 9: ("ice", "grip", "lip")},
    "feeding": {9: ("perch", "perch", "perch"), 10: ("dip", "seed"), 11: ("turn", "look")},
    "lens": {11: ("barrel", "barrel"), 12: ("barrel", "aperture")},
    "record": {12: ("through", "through"), 13: ("reply",)},
    "phone": {13: ("rail",), 14: ("pick", "tap"), 17: ("rail", "pick"),
              19: ("rail", "tap", "pick")},
    "desk": {15: ("edge", "keys"), 16: ("keys", "row"), 17: ("row", "edge"),
             20: ("keys", "edge", "row"),
             23: ("lid", "column"), 24: ("tick", "stack", "still"), 25: ("count", "away")},
    "visits": {19: ("morning", "noon", "morning"), 20: ("noon", "morning", "afternoon"),
               21: ("afternoon", "morning")},
    "dusk": {22: ("departed", "clearing")},
    "departure": {26: ("return", "breath"), 27: ("settle", "depart"),
                  28: ("lift",), 29: ("echo", "bough")},
    "titles": {29: ("echo", "bough"), 30: ("winter", "echo")},
}


_ANGLE_MARKS = {
    "release": {(6, 2): "launch"},
    "pass": {(7, 1): "lead", (7, 2): "fan", (8, 1): "wing", (8, 2): "brake"},
    "reach": {(8, 2): "reach"},
    "grasp": {(9, 1): "grasp"},
    "rest": {(9, 2): "fold"},
}


# The change to the toes cuts a single phrase in two. Use the same portion
# of the gate and the same outline on both sides. The stationary points
# belong to two sets at different distances from their respective lenses.
_BRIDGE = Placement((.067, .560, .300, .873), .215, -3., "LEFT", 1,
                    "semi", register=608, right_limit=.309)
_LANDING = {
    ("release", 6, 2): ("lift", Placement((.066, .554, .407, .904), .155, -5.,
                                           "LEFT", 1, "semi", True, 2.92, right_limit=.432)),
    ("pass", 7, 2): ("overwing", Placement((.068, .588, .418, .897), .152, -3.,
                                           "LEFT", 1, "regular", output=3., right_limit=.439)),
    ("pass", 8, 2): ("outgoing", _BRIDGE),
    ("reach", 8, 2): ("incoming", replace(_BRIDGE, depth=.016, register=609)),
}


def _gesture_placement(cut, page):
    # In the first picture the phone is only 10 mm above the desk. Set
    # the words just behind the glass, high on the far edge of the frame.
    # When the handset rises the space beside it opens up in two steps.
    if cut == "Handset":
        if page.line == 13:
            return "arrival", Placement((.602, .588, .924, .882), .010, 1., "RIGHT", -1,
                                        "regular", output=2.)
        if page.part == 1:
            return "raise", Placement((.080, .604, .358, .887), .015, -2., "LEFT", 1,
                                      "regular", True, 1.94)
        return "glass edge", Placement((.070, .585, .421, .881), .056, 4., "RIGHT", -1,
                                       "semi", True, 1.99)
    if cut == "Set down":
        return "across", Placement((.064, .536, .307, .885), .041, -4., "LEFT", 1,
                                    "regular" if page.part == 1 else "semi", True, 1.96)
    if cut == "Keystroke":
        # The higher camera looks farther down onto the deck. Carry the
        # lower strokes above the key tops while leaving the nail clear.
        return "press", Placement((.064, .594, .307, .885), .008, -3., "LEFT", 1,
                                   "semi" if page.line == 15 or page.part == 2 else "regular",
                                   True, 1.96)
    if cut == "Saved row":
        if page.line == 16:
            return "first row", Placement((.064, .536, .286, .885), .092, -4., "LEFT", 1,
                                           "semi", True, 1.96)
        if page.part == 1 and page.line == 17:
            return "margin", Placement((.075, .250, .291, .623), .115, 3., "RIGHT", -1,
                                        "regular", True, 1.88)
        return "recorded", Placement((.066, .438, .279, .837), .082, -3., "LEFT", 1,
                                      "light" if page.line == 18 else "semi", True, 2.01)
    raise ValueError("Check the registered gesture cut")


def placement(kind, page, angle=None, *, tracked=False, gesture=None):
    if gesture:
        return _gesture_placement(gesture, page)
    if angle:
        registered = _LANDING.get((angle, page.line, page.part))
        if registered and not tracked:
            return registered
        key = _ANGLE_MARKS[angle].get((page.line, page.part))
        if key:
            return key, _LAYOUTS[key]
        # A handle at a shot boundary can contain its neighbour's page.
    authored = _MARKS[kind].get(page.line)
    variants = _SHOTS[kind]
    key = (authored[page.part-1] if authored else
           variants[(page.line+page.part-2) % len(variants)])
    return key, _LAYOUTS[key]


_TRACK = 1.052


def _font(weight):
    folder = Path(environ.get("WINDIR", "C:/Windows"))/"Fonts"
    style = {"light": "segoeuisl.ttf", "regular": "segoeui.ttf", "semi": "seguisb.ttf"}
    path = folder/style[weight]
    if bpy.data.use_autopack or not path.is_file():
        raise ValueError("Check external Segoe UI faces on the Windows workstation")
    face = bpy.data.fonts.load(str(path), check_existing=True)
    if face.packed_file:
        raise ValueError("Keep the system face external")
    return face


def _measure(obj):
    bpy.context.view_layer.update()
    shape = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    xs, ys, _ = zip(*shape.bound_box)
    dx, dy = max(xs)-min(xs), max(ys)-min(ys)
    if min(dx, dy) <= .00001:
        raise ValueError("Check the physical type outline")
    return V(((min(xs)+max(xs))/2, (min(ys)+max(ys))/2, 0.)), dx, dy


def _outline(collection, page, style, tracked):
    code = "Voice | %02d.%02d" % (page.line, page.part)
    lettering = bpy.data.curves.new(code, "FONT")
    lettering.font = _font(style.weight)
    lettering.align_x, lettering.align_y = style.alignment, "CENTER"
    lettering.size = 1.
    lettering.space_character = _TRACK
    lettering.space_line = .925
    lettering.resolution_u = 16
    lettering.extrude, lettering.bevel_depth = .0032, .00104
    lettering.bevel_resolution = 2
    obj = bpy.data.objects.new(code, lettering)
    obj.rotation_mode = 'QUATERNION'
    obj.visible_shadow = obj.visible_diffuse = obj.visible_volume_scatter = False
    collection.objects.link(obj)
    lettering.body = " ".join(page.words)
    l, b, r, t = style.box
    w, h = r-l, (t-b)*NATIVE[1]/NATIVE[0]
    single = lettering.body
    center, width, height = _measure(obj)
    scale = min(w/width, h/height)
    if len(page.words) >= 2 and (style.two_lines or scale*height < .043):
        # Break only at existing spaces. Preserve case, punctuation and order.
        candidates = [(" ".join(page.words[:j]), " ".join(page.words[j:]))
                      for j in range(1, len(page.words))]
        if tracked:
            candidates = [min(candidates, key=lambda a: max(map(len, a))+.21*abs(len(a[1])-len(a[0])))]
        # A long run of narrow glyphs often fits more comfortably than a
        # shorter run of wide letters. Measure each legal break on this face.
        proofs = []
        for pair in candidates:
            lettering.body = "\n".join(pair)
            c, dx, dy = _measure(obj)
            proofs.append((min(w/dx, h/dy), dx, dy, c, lettering.body))
        double, w2, h2, c2, best = max(proofs, key=lambda p: (p[0], -p[1]))
        if double > scale*.94 or (style.two_lines and double > scale*.82):
            lettering.body = best
            center, width, height, scale = c2, w2, h2, double
        else:
            lettering.body = single
    if tuple(lettering.body.split()) != page.words:
        raise ValueError("Unexpected change to vocal content")
    lettering.space_character = 1.
    narrow, _, _ = _measure(obj)
    return obj, center, narrow, width, height, scale


def _mask(obj, style, center, width):
    """Measure a soft travelling cut on each native curve in its own local space."""
    mat = bpy.data.materials.new(obj.name+" | Porcelain")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    link = tree.links.new

    def node(code, x, y):
        item = tree.nodes.new("ShaderNode"+code)
        item.location = x, y
        return item

    coord = node("TexCoord", -1140, 170)
    xyz = node("SeparateXYZ", -930, 170)
    link(coord.outputs["Object"], xyz.inputs[0])
    field = node("Math", -720, 175)
    field.operation = "MULTIPLY_ADD"
    link(xyz.outputs["X"], field.inputs[0])
    field.inputs[1].default_value = style.direction/width
    field.inputs[2].default_value = .5-style.direction*center.x/width
    edge = node("Math", -510, 210)
    edge.operation, edge.label = "SUBTRACT", "Sweep over local outlines"
    link(field.outputs[0], edge.inputs[1])
    ramp = node("Math", -290, 210)
    ramp.operation, ramp.use_clamp = "MULTIPLY", True
    link(edge.outputs[0], ramp.inputs[0])
    ramp.inputs[1].default_value = 4.6
    alpha = node("Math", -80, 190)
    alpha.operation = "MULTIPLY"
    link(ramp.outputs[0], alpha.inputs[0])
    thin = node("BsdfTransparent", -60, -64)
    ivory = node("BsdfPrincipled", -90, -248)
    ivory.inputs["Base Color"].default_value = (.31, .315, .298, 1.)
    ivory.inputs["Roughness"].default_value = .48
    ivory.inputs["Emission Color"].default_value = (.992, .976, .916, 1.)
    ivory.inputs["Emission Strength"].default_value = style.output
    mix = node("MixShader", 238, 170)
    link(alpha.outputs[0], mix.inputs[0])
    link(thin.outputs[0], mix.inputs[1])
    link(ivory.outputs[0], mix.inputs[2])
    end = node("OutputMaterial", 492, 170)
    link(mix.outputs[0], end.inputs["Surface"])
    obj.data.materials.append(mat)
    return edge.inputs[0], alpha.inputs[1]


def _ease(value):
    t = min(1., max(0., value))
    return t*t*(3.-2.*t)


def _gate(setup, style):
    position, target, focus, lens, _ = setup
    axis = (target-position).normalized()
    orient = axis.to_track_quat('-Z', 'Y')
    distance = (focus-position).dot(axis) + style.depth
    if distance <= .001:
        raise ValueError("Check distance to the vocal plane")
    w = distance*36./lens
    h = w*NATIVE[1]/NATIVE[0]
    l, b, r, t = style.box
    point = position + orient @ V(((l+r-1.)*.5*w, (b+t-1.)*.5*h, -distance))
    return orient, point, w, h


def _visibility(obj, page):
    for frame, hidden in ((page.first-1, True), (page.first, False), (page.stop, True)):
        obj.hide_render = obj.hide_viewport = hidden
        cinema._key(obj, frame, ("hide_viewport", "hide_render"))


# Entry travel in film-gate units, maximum attack in frames, portion of the
# phrase used to finish the tracking. Feet barely move during the touchdown.
_ENTRIES = {
    "garden": (.004, -.028, 8., .81), "product": (.019, .003, 5., .63),
    "portrait": (.004, -.009, 7., .74), "flight": (.026, -.006, 4., .49),
    "feet": (.003, -.004, 3., .43), "phone": (.014, -.016, 5., .58),
    "desk": (.009, .004, 4., .54), "feeding": (.012, -.006, 4., .55),
    "lens": (.009, -.007, 5., .51), "record": (.008, -.005, 4., .57),
    "visits": (.012, -.006, 4., .59), "dusk": (.004, -.018, 6., .83),
    "departure": (.013, -.004, 4., .68), "titles": (.007, -.008, 6., .76),
}


def _transform(gate, reference, amount, tilt, slide):
    q, nominal, w, h = gate
    axis, origin, width, _ = reference
    if amount is None:
        # Retain the former tracking as an isolated still control.
        offset = q.inverted() @ (origin-nominal)
        dx = .035*tanh(offset.x/(.052*w))
        dy = .025*tanh(offset.y/(.048*h))
        pivot = nominal + q @ V((w*dx, h*dy, 0.))
        rotation, size = q, w
    else:
        pivot = nominal.lerp(origin, amount)
        rotation = q.slerp(axis, amount)
        size = w+(width-w)*amount
    pivot += q @ V((slide.x*w, slide.y*h, 0.))
    return pivot, rotation @ tilt, size


def _mount(samples, reference, style, corners, tilt):
    """Keep one physical mount throughout the phrase when its whole outline fits.

    On longer moves, solve for a single blend across the complete page. An
    independent damped correction at each picture would slide on the set.
    """
    l, b, r, t = style.box
    left, right = max(.027, l-.051), min(style.right_limit, r+.051)
    bottom, top = max(.044, b-.069), min(.956, t+.069)
    aspect = NATIVE[0]/NATIVE[1]

    def fits(amount):
        for gate, eye, ratio, distance, slide in samples:
            p, q, size = _transform(gate, reference, amount, tilt, slide)
            inverse = gate[0].inverted()
            local = inverse @ (p-eye)
            if (abs(-local.z-distance) > .48*style.depth
                    or not .88 <= size/gate[2] <= 1.12):
                return False
            basis = inverse @ q
            for corner in corners:
                v = local + basis @ (corner*size)
                if -v.z < distance-.78*style.depth:
                    return False
                x, y = .5-ratio*v.x/v.z, .5-ratio*aspect*v.y/v.z
                if not (left <= x <= right and bottom <= y <= top):
                    return False
        return True

    if fits(1.):
        return 1.
    if not fits(0.):
        raise ValueError("Check vocal outline, entry or distance to the subject")
    lo, hi = 0., 1.
    for _ in range(10):
        mid = (lo+hi)*.5
        if fits(mid):
            lo = mid
        else:
            hi = mid
    return lo


def _reference(page, style, scene, kind):
    """Keep the original vocal clock while choosing a plane in one camera."""
    tracked = scene["Word motion"] == "tracked"
    start, stop = page.first, page.stop
    if not tracked and kind in ("lens", "record"):
        from .detection import CUT, WINDOWS
        first, end = WINDOWS[kind]
        if start < CUT < stop:
            style = replace(style, register=CUT-1 if kind == "lens" else CUT)
        if start < end and stop > first:
            start, stop = max(start, first), min(stop, end)
    if not tracked and "Visit cut" in scene:
        from .visits import WINDOWS
        first, end = WINDOWS[scene["Visit cut"]]
        if start < end and stop > first:
            start, stop = max(start, first), min(stop, end)
    if "Last cut" in scene:
        from .ending import CUT, WINDOWS
        first, end = WINDOWS[scene["Last cut"]]
        if start < CUT < stop:
            style = replace(style, register=CUT-1 if kind == "departure" else CUT)
        if start < end and stop > first:
            start, stop = max(start, first), min(stop, end)
    if "Gesture cut" in scene:
        from .desk_lens import GESTURES
        first, end = GESTURES[scene["Gesture cut"]]
        if start < first < stop:
            style = replace(style, register=first)
        elif start < end < stop:
            style = replace(style, register=end-1)
        if start < end and stop > first:
            start, stop = max(start, first), min(stop, end)
    if not tracked and "Angle" in scene:
        from .angles import BY_NAME
        cut = BY_NAME[scene["Angle"]]
        # Each lens owns its own plane. The original page still owns age,
        # release and kerning on both sides of any intervening cut.
        if start < cut.stop and stop > cut.first:
            start, stop = max(start, cut.first), min(stop, cut.stop)
    anchor = style.register if style.register is not None else (start+stop-1)//2
    if not start <= anchor < stop:
        raise ValueError("Check the placement reference against the active camera and vocal page")
    return start, stop, style, anchor


def _animate(collection, page, style, key, setup, frames, scene, kind):
    tracked = scene["Word motion"] == "tracked"
    start, stop, style, anchor = _reference(page, style, scene, kind)
    obj, wide, narrow, width, height, scale = _outline(collection, page, style, tracked)
    edge, opacity = _mask(obj, style, wide, width)
    obj["Cue"], obj["Part"] = page.line, page.part
    obj["First"], obj["Stop"] = page.first, page.stop
    obj["Layout"], obj["Offset m"] = key, style.depth
    obj["Reference frame"] = anchor
    _visibility(obj, page)
    reference = _gate(setup(anchor), style)
    tilt = Euler((radians(-1.5), radians(style.yaw), 0.)).to_quaternion()
    length = page.stop-page.first
    ex, ey, attack, tracking = (.014, -.012, 6., 1.) if tracked else _ENTRIES[kind]
    if style.register is not None:
        # Settle the spacing before the cut and resume at the same age.
        ex, ey, attack, tracking = .019, -.004, 3., .30
    attack = min(attack, max(2., .20*length))
    release = min(4., max(1., length*.12))
    entry = V((-ex*style.direction, ey))
    amount = None
    if not tracked:
        corners = [V((x*width, y*height, .0043))*scale
                   for x in (-.501, .501) for y in (-.501, .501)]
        samples = []
        for f in range(start, stop):
            camera = setup(f)
            gate = _gate(camera, style)
            ratio = camera.mm/36.
            slide = entry*(1.-_ease((f-page.first)/attack))
            samples.append((gate, camera.position, ratio, gate[2]*ratio, slide))
        amount = _mount(samples, reference, style, corners, tilt)
    obj["World fraction"] = -1. if tracked else amount
    for f in frames:
        age = f-page.first
        arrive = _ease(age/attack)
        leave = _ease((length-age-.25)/release)
        track = 1.-(1.-min(1., age/max(1., (length-1)*tracking)))**2
        pivot, rotation, w = _transform(_gate(setup(f), style), reference, amount, tilt,
                                        entry*(1.-arrive))
        if rotation.dot(obj.rotation_quaternion) < 0:
            rotation.negate()
        obj.rotation_quaternion = rotation
        obj.location = pivot - rotation @ (narrow.lerp(wide, track)*(scale*w))
        obj.scale = (scale*w,)*3
        cinema._key(obj, f, ("location", "rotation_quaternion", "scale"))
        obj.data.space_character = 1.+(_TRACK-1.)*track
        obj.data.keyframe_insert(data_path="space_character", frame=f)
        edge.default_value = .58+.72*arrive
        opacity.default_value = (.78+.22*arrive)*(.26+.74*leave)
        for socket in (edge, opacity):
            socket.keyframe_insert(data_path="default_value", frame=f)
    return obj


def bake(ctx, home, override=None):
    """Key the selected intervals. Keep the originals in memory for the reopen audit."""
    if ctx.kind not in _SHOTS:
        raise ValueError("This camera must stay clean")
    shot = cinema.exterior if ctx.kind in OUTDOOR else cinema.interior

    def setup(f):
        return override or shot(ctx, f)

    source = read(ctx, home)
    angle = ctx.scene.get("Angle")
    if angle:
        from . import angles
        angles.check_pages(source)
    pages = [p for p in source if p.first <= ctx.last and p.stop > ctx.first]
    collection = bpy.data.collections.new("Voice | In the scene")
    ctx.scene.collection.children.link(collection)
    for page in pages:
        key, style = placement(ctx.kind, page, angle, tracked=ctx.scene["Word motion"] == "tracked",
                               gesture=ctx.scene.get("Gesture cut"))
        frames = range(max(page.first, ctx.first), min(page.stop, ctx.last+1))
        _animate(collection, page, style, key, setup, frames, ctx.scene, ctx.kind)
    return pages


def _survey(scene, obj, count=72):
    """Approximate geometric overlaps on front caps, excluding empty counters."""
    graph = bpy.context.evaluated_depsgraph_get()
    curve = obj.evaluated_get(graph)
    mesh = curve.to_mesh()
    cam = scene.camera
    position = cam.matrix_world.translation
    inverse = cam.matrix_world.inverted()
    ratio = cam.data.lens/cam.data.sensor_width

    def project(p):
        x, y, z = inverse @ p
        if z >= -cam.data.clip_start:
            raise ValueError("A vocal object crosses the camera")
        return .5-x*ratio/z, .5-y*ratio*NATIVE[0]/(z*NATIVE[1])

    try:
        mesh.calc_loop_triangles()
        caps = [face for face in mesh.loop_triangles if face.normal.z > .995 and face.area > 0]
        if not caps:
            raise ValueError("No front face on a vocal object")
        weights = list(accumulate(face.area for face in caps))
        vertices = [curve.matrix_world @ v.co for v in mesh.vertices]
        xs, ys = zip(*(project(v) for v in vertices))
        covered, sites = 0, []
        for i in range(count):
            face = caps[bisect_left(weights, weights[-1]*(i+.5)/count)]
            a, b, c = (vertices[j] for j in face.vertices)
            # Deterministic interior points, even when a large cap recurs.
            u, v = (.5+.61803399*i) % 1., (.5+.41421356*i) % 1.
            if u+v > 1.:
                u, v = 1.-u, 1.-v
            point = a + u*(b-a) + v*(c-a)
            ray = point - position
            hit, _, _, _, obstacle, _ = scene.ray_cast(
                graph, position, ray.normalized(), distance=ray.length)
            blocked = bool(hit and obstacle.original != obj.original)
            covered += int(blocked)
            # Keep the same probes for physical, paired PNG measurements.
            # Coordinates start at the lower left of the film gate.
            px, py = project(point)
            sites.append((round(px, 5), round(py, 5), blocked))
        bounds = [round(x, 5) for x in (min(xs), min(ys), max(xs), max(ys))]
        return dict(bounds=bounds, covered=covered, rays=count, sites=sites)
    finally:
        curve.to_mesh_clear()


def inspect(scene, pages):
    """Check all rebuilt curves, including the handles. Export numeric metadata only."""
    active = []
    objects = [o for o in scene.objects if o.type == 'FONT' and "Cue" in o]
    indexed = {(o["Cue"], o["Part"]): o for o in objects}
    if len(indexed) != len(objects) or len(indexed) != len(pages):
        raise ValueError("Check vocal page count after reload")
    for p in pages:
        obj = indexed[p.line, p.part]
        key, style = placement(scene["Study"], p, scene.get("Angle"),
                               tracked=scene["Word motion"] == "tracked",
                               gesture=scene.get("Gesture cut"))
        _, _, style, anchor = _reference(p, style, scene, scene["Study"])
        visible = p.first <= scene.frame_current < p.stop
        amount = obj["World fraction"]
        if not (scene["Word motion"] == "tracked" and amount == -1.
                or scene["Word motion"] == "scene" and 0. <= amount <= 1.):
            raise ValueError("Check vocal movement after reopening")
        if (obj.hide_render == visible or obj.hide_viewport == visible
                or (obj["First"], obj["Stop"], obj["Layout"]) != (p.first, p.stop, key)
                or obj["Reference frame"] != anchor
                or tuple(obj.data.body.split()) != p.words
                or not obj.animation_data or not obj.data.animation_data
                or obj.data.font.packed_file or obj.data.font.filepath in ("", "<builtin>")
                or not obj.active_material.node_tree.animation_data):
            raise ValueError("Check vocal content, source, animation or interval after reload")
        if visible:
            active.append(dict(line=p.line, part=p.part, first=p.first, stop=p.stop,
                               treatment=key, depth=style.depth, world_fraction=amount,
                               register=style.register,
                               lines=obj.data.body.count("\n")+1, **_survey(scene, obj)))
    if len(active) > 1:
        raise ValueError("Overlapping vocal pages")
    return dict(pages=len(objects), visible=active)
