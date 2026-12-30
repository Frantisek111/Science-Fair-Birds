"""By hour on the physical notebook. Dimensions in mm, pictures in MapV2."""
import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Vector

import edit
from .displays import _MM, _box


_LEFT, _RIGHT = -125., 139.
_PITCH = (_RIGHT-_LEFT)/24
_BASE, _STEP = -27., 10.
_DOT = 3.2
_TRAVEL, _GROW = 17, 5


def _bin(hour):
    return _LEFT + (hour+.5)*_PITCH


def _keys(target, prop, pairs, *, step=False):
    """Keep the full movement on the object even for a single study picture."""
    for frame, value in pairs:
        setattr(target, prop, value)
        target.keyframe_insert(data_path=prop, frame=frame)
    anim = target.id_data.animation_data
    bag = action_get_channelbag_for_slot(anim.action, anim.action_slot)
    for curve in bag.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'CONSTANT' if step else 'SINE'
            if not step:
                key.easing = 'EASE_IN_OUT'


def _move(obj, *poses, step=False):
    z = obj.location.z
    _keys(obj, "location", [(f, (x*_MM, y*_MM, z)) for f, x, y in poses], step=step)


def _ink(p, group, colour, keys):
    """Fade a copy of the display emission. Leave the Visits inks alone."""
    name = "By hour | " + group + " | " + colour
    if name in p.inks:
        return name
    mat = p._material(colour).copy()
    mat.name = "Notebook | " + name
    tree = mat.node_tree
    out = next(n for n in tree.nodes if n.bl_idname == "ShaderNodeOutputMaterial")
    surface = out.inputs["Surface"]
    source = surface.links[0].from_socket
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (1., 1., 1., 1.)
    mix = tree.nodes.new("ShaderNodeMixShader")
    clear.location = (0, 170)
    mix.location = (260, 100)
    out.location.x = 510
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(source, mix.inputs[2])
    tree.links.new(mix.outputs[0], surface)
    _keys(mix.inputs[0], "default_value", keys)
    p.inks[name] = mat
    return name


def _title(p, tab, clock, disclosure, dates):
    # Keep one named, opaque disclosure even when a handle crosses chapter 11.
    _move(disclosure, (clock.first-1, 139., 78.), (clock.first, 139., 48.),
          (clock.stop-1, 139., 48.), (clock.stop, 139., 78.), step=True)
    p.interval = (clock.first, clock.stop)
    p.label_at("Tab", "By hour", -139., 48., 33., 6.1, bold=True)
    p.box("Tab underline", -122.5, 42.6, 33., .65, 1, "active")
    span = f"{dates[0]} – {dates[-1]}"
    coverage = f"{len(tab['rows'])} visits · {len(dates)} dates · {span}"
    p.label_at("Coverage", coverage, -99., 48., 108., 6.1, "muted")
    p.label_at("Workbook", edit.QUESTION, -139., 35., 278., 8.1, bold=True)
    p.box("Heading rule", 0., 27.5, 278., .32, 1, "rule")


def _sheet(p, tab, clock):
    """Retain the spreadsheet columns and 15 mm row pitch through the cut."""
    focus = [tab["focus"][key] for key in ("first", "later", "noon", "late")]
    rows = {index: 6.-15.*j for j, index in enumerate(focus)}
    p.interval = (clock.first, clock.sheet+6)
    leave = ((clock.sheet, 1.), (clock.sheet+6, 0.))
    text = _ink(p, "Sheet", "ink", leave)
    label = _ink(p, "Sheet", "muted", leave)
    rule = _ink(p, "Sheet", "rule", leave)
    p.box("Fields", 2.5, 20.25, 273., 13.5, 1, _ink(p, "Sheet", "group", leave))
    for j in range(len(rows)+1):
        p.box("Row rule", 2.5, 13.5-15.*j, 273., .28, 2, rule)
    for title, field, x, w in (("ID", "id", -129., 44.), ("Date", "date", -75., 51.),
                               ("Local time", "time", -14., 50.), ("Species", "species", 46., 93.)):
        p.label_at("Field | "+title, title, x, 20., w, 6.9, label, True)
        if field == "time":
            continue  # These four curves stay with their marks as the sheet clears.
        for index, y in rows.items():
            row = tab["rows"][index]
            p.label_at(title+" | "+row["id"], row[field], x, y, w, 6.25,
                       label if field == "id" else text)
    return rows


def _dates(p, clock, dates):
    """Open five columns, each with its own local timestamps."""
    p.interval = (clock.dates-4, clock.lift)
    enter = ((clock.dates-4, 0.), (clock.dates, 1.))
    leave = ((clock.lift-7, 1.), (clock.lift, 0.))
    title = _ink(p, "Days", "muted", enter+leave)
    rule = _ink(p, "Days", "rule", enter+leave)
    centres = {}
    for j, day in enumerate(dates):
        x = 275.*((j+.5)/len(dates)-.5)
        centres[day] = x
        p.label_at("Day | "+day, day, x, 20., 45., 5.5, title, True, "CENTER")
        p.box("Day rule", x, 13.5, 43., .28, 2, rule)
    p.label_at("Local clock", "Local time", 0., -47., 75., 6.1, title, True, "CENTER")
    return centres, enter, leave


def _unit(p, clock, row, index, level, origin, source_y, start, colour):
    """Keep the original visit mesh as the dot becomes a unit of the stack."""
    hour = int(row["time"][:2])
    x, y = origin
    # Give crossing paths distinct depths within the last two drawing layers.
    mark = p.box("Visit | "+row["id"], x-5., y, 1., 1., 4.1+.095*index, colour, .49)
    mark["visit_id"], mark["hour"], mark["level"] = row["id"], hour, level
    mark.shape_key_add(name="Timestamp", from_mix=False)
    block = mark.shape_key_add(name="One visit", from_mix=False)
    for vertex, (u, v) in zip(block.data, _box(1., 1., .045), strict=True):
        vertex.co = (u*_MM, v*_MM, 0.)
    arrive, settle = start+_TRAVEL, start+_TRAVEL+_GROW
    mark["depart"], mark["settle"] = start, settle
    column, base = _bin(hour), _BASE + level*_STEP
    path = []
    if source_y is not None:
        path.extend(((clock.sheet+4, -19., source_y), (clock.dates, x-5., y)))
    path.extend(((start, x-5., y), (arrive, column, base+_DOT/2),
                 (settle, column, base+_STEP/2)))
    _move(mark, *path)
    _keys(mark, "scale", ((arrive, (_DOT, _DOT, 1.)),
                          (settle, (_PITCH*.74, _STEP-.30, 1.))))
    _keys(block, "value", ((arrive, 0.), (settle, 1.)))


def _visits(p, tab, clock, focus, dates):
    centres, enter, leave = _dates(p, clock, dates)
    earlier = _ink(p, "Days", "ink", enter+leave)
    latest = _ink(p, "Times", "ink", leave)
    dots = _ink(p, "Marks", "teal", enter)
    rows = tab["rows"]
    levels, positions = [0]*24, dict.fromkeys(dates, 0)
    travel = clock.last-clock.lift-_TRAVEL-_GROW
    if travel < len(rows)-1:
        raise ValueError("Check the chart cut and time for individual visits")
    for i, row in enumerate(rows):
        day, hour = row["date"], int(row["time"][:2])
        x = centres[day]-11.
        y = 8.-9.5*positions[day]
        positions[day] += 1
        begin = clock.first if i in focus else clock.dates-4
        p.interval = (begin, clock.lift)
        stamp = p.label_at("Time | "+row["id"], row["time"], x, y, 31., 6.25,
                           latest if i in focus else earlier)
        if i in focus:
            _move(stamp, (clock.sheet+4, -14., focus[i]), (clock.dates, x, y))
        p.interval = (begin, clock.stop)
        start = clock.lift + round(i*travel/(len(rows)-1))
        _unit(p, clock, row, i, levels[hour], (x, y), focus.get(i), start,
              "teal" if i in focus else dots)
        levels[hour] += 1
    if levels != tab["counts"]:
        raise ValueError("The hourly stacks disagree with the observation rows")


def _axes(p, clock, counts):
    enter = ((clock.lift, 0.), (clock.lift+9, 1.))
    final = ((clock.last, 0.), (clock.hold, 1.))
    ticks = _ink(p, "Axes", "muted", enter)
    names = _ink(p, "Axes", "ink", enter)
    grid = _ink(p, "Axes", "rule", enter)
    p.interval = (clock.lift, clock.stop)
    p.label_at("Count axis", "Visits", -139., 20., 46., 5.9, names, True)
    p.label_at("Hour axis", "Hour of day (local time)", 0., -47., 145., 6.1,
               names, True, "CENTER")
    for n in range(max(counts)+1):
        y = _BASE+n*_STEP
        p.box("Grid", (_LEFT+_RIGHT)/2, y, _RIGHT-_LEFT, .28 if n else .44,
              1, grid if n else ticks)
        p.label_at("Tick | "+str(n), str(n), -132., y, 6., 5.7, ticks, align="CENTER")
    for h in range(24):
        p.label_at(f"Hour | {h:02d}", f"{h:02d}", _bin(h), -36., .82*_PITCH,
                   5.7, ticks, align="CENTER")
    p.interval = (clock.last, clock.stop)
    for h, n in enumerate(counts):
        colour = _ink(p, "Totals", "ink" if n else "muted", final)
        p.label_at(f"Total | {h:02d}", str(n), _bin(h), _BASE+n*_STEP+6.,
                   .8*_PITCH, 5.9, colour, bool(n), "CENTER")


def build(p, tab, clock, disclosure):
    """Draw the one validated illustration supplied by logbook.example()."""
    dates = list(dict.fromkeys(row["date"] for row in tab["rows"]))
    counts = tab["counts"]
    if (tab["demonstration"] is not True or len(dates) != 5 or len(counts) != 24
            or any(type(n) is not int or n < 0 for n in counts)
            or max(counts) != 4 or sum(counts) != len(tab["rows"]) or len(tab["rows"]) != 20):
        raise ValueError("Check the twenty illustrative visits before making the hourly view")
    _title(p, tab, clock, disclosure, dates)
    rows = _sheet(p, tab, clock)
    _visits(p, tab, clock, rows, dates)
    _axes(p, clock, counts)
    p.mount["HH counts"] = counts
    p.mount["HH demonstration"] = True
    p.mount["HH chart hold"] = clock.hold


def measure(p, tab, clock):
    """Check the target pose on the actual glass after text fitting and seeking."""
    frame = p.ctx.frame
    if not clock.first <= frame < clock.stop:
        return
    graph = bpy.context.evaluated_depsgraph_get()
    heights, labels, marks = [], {}, {}
    for obj in p.objects.values():
        if obj.hide_render or obj.name == "Notebook | Matrix":
            continue
        if obj.hide_viewport or not obj.visible_camera or obj.parent != p.mount:
            raise ValueError("Check display visibility on "+obj.name)
        layer = obj.evaluated_get(graph)
        points = [(layer.matrix_local @ Vector(v))/_MM for v in layer.bound_box]
        if any(abs(x) > 139.01 or abs(y) > 52.01 or not -.771 <= z <= -.529
               for x, y, z in points):
            raise ValueError("Check hourly ink bounds on "+obj.name)
        if obj.type == 'FONT':
            labels[obj.name.removeprefix("Notebook | ").split(".")[0]] = obj.data.body
            heights.append(max(v.y for v in points)-min(v.y for v in points))
        if "visit_id" in obj:
            if obj["visit_id"] in marks:
                raise ValueError("Duplicate visit on the chart")
            marks[obj["visit_id"]] = (obj, sum(points, Vector())/len(points))
    if labels.get("Disclosure") != "Demonstration data" or labels.get("Workbook") != edit.QUESTION:
        raise ValueError("Keep the demonstration label and research question on the glass")
    expected = len(tab["focus"]) if frame < clock.dates-4 else len(tab["rows"])
    if len(marks) != expected:
        raise ValueError("Check the marks beside the visible timestamps")
    if frame >= clock.hold:
        if (labels.get("Count axis") != "Visits"
                or labels.get("Hour axis") != "Hour of day (local time)"
                or any(labels.get(f"Tick | {i}") != str(i) for i in range(max(tab["counts"])+1))):
            raise ValueError("Check both axes and every count tick")
        levels = [0]*24
        for row in tab["rows"]:
            obj, centre = marks[row["id"]]
            hour = int(row["time"][:2])
            if ((obj["hour"], obj["level"]) != (hour, levels[hour])
                    or abs(centre.x-_bin(hour)) > .01
                    or abs(centre.y-(_BASE+(levels[hour]+.5)*_STEP)) > .01
                    or abs(obj.scale.x-_PITCH*.74) > .01 or abs(obj.scale.y-(_STEP-.30)) > .01):
                raise ValueError("Check the settled unit for "+row["id"])
            levels[hour] += 1
        for h, n in enumerate(levels):
            if (labels.get(f"Hour | {h:02d}") != f"{h:02d}"
                    or labels.get(f"Total | {h:02d}") != str(n)):
                raise ValueError(f"Check the visible hour and count for {h:02d}")
    p.mount["HH measured picture"] = frame
    p.mount["HH minimum ink mm"] = min(heights)
    p.mount["HH marks"] = len(marks)
