"""Editable anatomical hands and surface checks for the interior studies."""
import json
from math import hypot, isfinite
from types import SimpleNamespace

import bpy
from mathutils import Euler, Matrix, Vector as V

from . import collision, human_pose, human_rig, interaction, saddle, skin


def _rounded(x, y, width, height, radius):
    a = abs(x) - width/2 + radius
    b = abs(y) - height/2 + radius
    return hypot(max(a, 0.), max(b, 0.)) + min(0., max(a, b)) - radius


def _case_gap(point):
    x, y, z = point
    edge = _rounded(x, y, *interaction.PHONE_SIZE[:2], interaction.PHONE_RADIUS)
    face = abs(z) - interaction.HALF_D
    return hypot(max(0., edge), max(0., face)) + min(0., max(edge, face))


def _deck(x, y):
    """Match the finite openings in devices._deck without loading the room."""
    dx, dy, _ = interaction.DECK.location
    u, v = x-dx, y-dy
    if abs(u) > interaction.DECK_SIZE[0]/2 or abs(v) > interaction.DECK_SIZE[1]/2:
        return None
    if _rounded(u, v, *interaction.DECK_SIZE, .0105) > 0.:
        return None
    wx, wy, _ = interaction.WELL_CENTER
    if _rounded(x-wx, y-wy, *interaction.WELL_SIZE, .0033) <= 0.:
        return "Key bed", interaction.BED_TOP
    px, py, _ = interaction.TRACKPAD
    w, h = interaction.TRACKPAD_SIZE
    if _rounded(x-px, y-py, w+.00054, h+.00054, .00402) <= 0.:
        if _rounded(x-px, y-py, w, h, .00375) <= 0.:
            return "Trackpad", interaction.DECK_TOP
        return "Trackpad recess", interaction.BED_TOP + .0003
    if _rounded(u, y-interaction.HINGE.location[1], .279, .0076, .0024) <= 0.:
        return "Hinge recess", interaction.BED_TOP
    if _rounded(abs(u)-.150, v-.041, .007, .087, .0033) <= 0.:
        return "Speaker grille", interaction.DECK_TOP - .00004
    return "Palm rest", interaction.DECK_TOP


def _patch(vertices, group, world, point, normal, target):
    """Signed surface clearance and tangential error of the loaded patch, in mm."""
    origin, n = V(point), V(normal)
    rim = [world @ v.co for v in vertices if any(g.group == group and g.weight > .98
                                                for g in v.groups)]
    if not rim:
        raise ValueError("No evaluated distal weights on " + str(group))
    heights = [(p-origin).dot(n) for p in rim]
    gap = min(heights)
    near = [p for p, h in zip(rim, heights) if h < gap + .00032]
    delta = sum(near, V())/len(near) - V(target)
    lateral = (delta - n*delta.dot(n)).length
    expected_gap = (V(target) - origin).dot(n)
    return dict(gap_mm=round(1000*gap, 4), error_mm=round(1000*(gap - expected_gap), 4),
                lateral_mm=round(1000*lateral, 4))


def _contacts(rig, state, mesh, matrix):
    checks = {}
    if rig.left and state.left.pinch == 1.:
        axis = V(state.phone.vector((1, 0, 0)))
        planes = [("Thumb", state.left.thumb, axis), ("Index", state.left.index, -axis)]
        if state.left.support == 1.:
            planes.append(("Middle", state.left.middle, -V(state.glass.normal)))
        for name, point, normal in planes:
            checks[name] = _patch(mesh.vertices, rig.pads[name].group, matrix, point, normal, point)
    if not rig.left and state.right.approach == 1.:
        if state.right.normal[2] < .95:
            name, point = "Glass", state.tap
        else:
            name = state.key or min(interaction.KEYS, key=lambda k:
                                     (V(state.key_top(k)) - V(state.right.pad)).length_squared)
            point = state.key_top(name)
        checks[name] = _patch(mesh.vertices, rig.pads["Index"].group, matrix,
                              point, state.right.normal, state.right.pad)
    return checks


def _clearance(rig, state, surface):
    """Inspect actual vertices after armature, subdivision and plate thickness."""
    case = Matrix.Translation(state.phone.location) @ Euler(state.phone.rotation).to_matrix().to_4x4()
    inverse = case.inverted()
    keys = [(name, key, state.key_top(name)[2]) for name, key in interaction.KEYS.items()]
    desk, handset = (float("inf"), ""), (float("inf"), "")
    desk_site, below = {}, {}
    deck = (float("inf"), "")
    deck_site = {}
    nail_gap = float("inf")
    neighbour = (float("inf"), "", "")
    active = (float("inf"), "")
    contacts = {}
    tissue = {}
    for obj in (rig.body, *rig.nails, rig.sleeve):
        with human_rig.evaluated(obj) as mesh:
            world = obj.matrix_world.copy()
            local = inverse @ world
            if obj == rig.body:
                contacts = _contacts(rig, state, mesh, world)
            points = [world @ v.co for v in mesh.vertices]
            if obj == rig.body and hasattr(surface.rest, "first_web"):
                tissue["first_web"] = surface.rest.first_web.measure(mesh, points)
            if obj != rig.sleeve:
                surface.add(obj, mesh, points)
            is_nail = obj != rig.body and obj != rig.sleeve
            for vertex, point in zip(mesh.vertices, points):
                x, y, z = point
                if not isfinite(x + y + z):
                    raise ValueError("Non-finite deformed hand on " + obj.name)
                if z - interaction.DESK_Z < desk[0]:
                    desk = z - interaction.DESK_Z, obj.name
                    desk_site = dict(vertex=vertex.index, bone=collision.bone(obj, vertex),
                                     phone_mm=[round(v*1000, 5) for v in local @ vertex.co])
                if obj == rig.body and z < interaction.DESK_Z:
                    name = collision.bone(obj, vertex)
                    below[name] = below.get(name, 0) + 1
                gap = _case_gap(local @ vertex.co)
                if is_nail:
                    nail_gap = min(nail_gap, gap)
                if gap < handset[0]:
                    handset = gap, obj.name
                if z > interaction.KEY_TOP + .020 and z - interaction.DECK_TOP >= deck[0]:
                    continue
                plane = _deck(x, y)
                if plane is None:
                    continue
                region, height = plane
                if z - height < deck[0]:
                    deck = z - height, obj.name
                    deck_site = dict(region=region, vertex=vertex.index, bone=collision.bone(obj, vertex),
                                     xyz_mm=[round(value*1000, 3) for value in point])
                if region != "Key bed" or z > interaction.KEY_TOP + .020:
                    continue
                for label, key, top in keys:
                    if abs(y-key.y) > key.height/2 or abs(x-key.x) > key.width/2:
                        continue
                    if label == state.key:
                        if z-top < active[0]:
                            active = z-top, obj.name
                    elif z-top < neighbour[0]:
                        neighbour = z-top, label, obj.name
    return dict(pads=contacts, desk_mm=round(1000*desk[0], 3), desk_part=desk[1],
                desk_site=desk_site, skin_below_desk=below,
                deck_mm=round(1000*deck[0], 3) if deck[1] else None, deck_part=deck[1],
                deck_site=deck_site, nail_case_mm=round(1000*nail_gap, 3),
                case_mm=round(1000*handset[0], 3), case_part=handset[1],
                active_key_mm=round(1000*active[0], 3) if active[1] else None,
                active_part=active[1],
                other_key_mm=round(1000*neighbour[0], 3) if neighbour[1] else None,
                other_key=neighbour[1], key_part=neighbour[2], **tissue)


def _neutral(rigs):
    controls = []
    for rig in rigs:
        rig.root.location = (-rig.sign*.102, -.06, .061)
        surface = collision.Surface(rig)
        for obj in (rig.body, *rig.nails):
            with human_rig.evaluated(obj) as mesh:
                world = obj.matrix_world.copy()
                surface.add(obj, mesh, [world @ v.co for v in mesh.vertices])
                if obj == rig.body:
                    surface.first_web = saddle.Reference(surface.web, mesh)
        controls.append(surface)
    return controls


def verify(ctx, hands):
    """Keep warnings inspectable in the saved file, including failed first studies."""
    results = {}
    try:
        for f in ctx.frames:
            ctx.scene.frame_set(f)
            state = interaction.sample(ctx, f)
            pair = [collision.Surface(rest.rig, rest) for rest in hands.controls]
            row = {s.rig.side: _clearance(s.rig, state, s) for s in pair}
            warnings = []
            for side, values in row.items():
                web = values["first_web"]
                if web["above_1_8"] or web["below_half"] or web["faces_below_half"]:
                    warnings.append(side + " thumb saddle")
                if values["skin_below_desk"]:
                    warnings.append(side + " skin below desk")
                for key in ("desk_mm", "deck_mm", "case_mm", "active_key_mm", "other_key_mm"):
                    if values[key] is not None and values[key] < -.15:
                        warnings.append(side + " " + key)
                for name, patch in values["pads"].items():
                    if abs(patch["error_mm"]) > .20 or patch["lateral_mm"] > .70:
                        warnings.append(side + " " + name)
            row["crossings"] = collision.inspect(*pair)
            row["neutral"] = hands.baseline
            for key in ("left_self", "right_self", "between"):
                if row["crossings"][key] or hands.baseline[key]:
                    warnings.append(key)
            row["review"] = warnings
            print("Hand surfaces", f, json.dumps(row, sort_keys=True), flush=True)
            results[f] = row
        ctx.scene["Hand surface measurements"] = json.dumps(results, sort_keys=True)
    finally:
        ctx.scene.frame_set(ctx.frame)
    return results


def build(ctx, *, neutral=False):
    """Append the approved hand once. Neutral places both hands in open rest pose."""
    collection = bpy.data.collections.new("Observer | Studio hands")
    ctx.scene.collection.children.link(collection)
    source = human_rig.append(ctx, collection)
    materials = skin.finishes(ctx)
    rigs = []
    for left in (True, False):
        group = bpy.data.collections.new("Left | Support" if left else "Right | Touch")
        collection.children.link(group)
        rig = human_rig.Hand(source, group, materials, left, ctx.detail == "hero")
        human_pose.calibrate(rig, ctx)
        rigs.append(rig)
    bpy.data.meshes.remove(source)
    hands = SimpleNamespace(left=rigs[0], right=rigs[1], collection=collection, checks={})
    hands.controls = _neutral(rigs)
    hands.baseline = collision.inspect(*hands.controls)
    ctx.scene["Hand neutral crossings"] = json.dumps(hands.baseline, sort_keys=True)
    print("Hand neutral crossings", ctx.scene["Hand neutral crossings"], flush=True)
    if neutral:
        return hands

    for f in ctx.frames:
        state = interaction.sample(ctx, f)
        for rig in rigs:
            human_pose.pose(rig, state, f)
    hands.checks = verify(ctx, hands)
    return hands
