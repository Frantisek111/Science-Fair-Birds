"""One demonstration visit across a phone alert, a clean capture and a study sheet.

The builder supplies the packed 07 capture and validated records. Offsets below
are local edit pictures. The hands, hardware, lenses and chart have other owners.

On the private PC, compare 08 at notice-1, notice, tap-1, tap and tap+4 to
09 at zero. Inspect 09 and 10d at key-1, key and key+1. The time marker and
next ID caret appear together on the press. Seek backwards to check the reveal.
10b holds the second alert through its last picture. The 11 chart owns its sheet.
"""
import bpy

import display as d
import edit
import records
import world as w


# Shared with the opening sheet of 11. All critical ink is inside ±2.08 by ±.82.
COLUMNS = (("id", "ID", -1.94, .52), ("date", "Date", -1.25, .64),
           ("time", "Local time", -.44, .79), ("species", "Species", .54, 1.44))
ROWS = (.100, -.108, -.316, -.524)
DEMO = "Demonstration data"


def _window(obj, first, stop=None):
    """Key a half-open interval. A renderable child needs its own visibility keys."""
    if first == 0 and stop is None:
        return
    keys = [(first, False)]
    if first:
        keys.insert(0, (first-1, True))
    if stop is not None:
        keys.append((stop, True))
    for offset, hidden in keys:
        obj.hide_render = obj.hide_viewport = hidden
        for prop in ("hide_render", "hide_viewport"):
            obj.keyframe_insert(data_path=prop, frame=offset+1)


def _layer(parent, first, stop=None):
    for item in parent.children_recursive:
        if item.type != 'EMPTY':
            _window(item, first, stop)


def _arrive(parent, first, distance):
    """Settle in four pictures without changing depth or the final touch target."""
    for i in range(5):
        parent.location.y = distance * (1-i/4)**3
        parent.keyframe_insert(data_path="location", index=1, frame=first+i+1)


def _lens(parent, x, y, field):
    # A small iris continues the eye / objective motif without copying an app icon.
    for j, (diameter, color) in enumerate(((.074, "ink"), (.058, field), (.030, "ink"))):
        d.rect(parent, "Camera iris", x, y, .003 + .0005*j, diameter, diameter,
               color, diameter/2)


def _alert(stage, row, notice, stop):
    group = w.obj("Incoming visit", parent=stage.glass)
    d.label(group, "Local clock", row["time"], -.431, .822, .004, .149, .56, bold=True)
    d.label(group, "Visit date", row["date"], .426, .788, .004, .052, .259,
            "muted", align="RIGHT")

    # The right index approaches from below. Keep the identification above it.
    d.rect(group, "Notice hairline", 0, .336, .002, .956, .652, "rule", .064)
    d.rect(group, "Notice", 0, .336, .0025, .950, .646, "raised", .061)
    _lens(group, -.370, .552, "raised")
    d.label(group, "Source", "Birdfy", -.306, .552, .0045, .054, .32, bold=True)
    d.label(group, "Arrival", "New visit", .400, .552, .0045, .042, .30, "muted", align="RIGHT")
    d.label(group, "Visitor", row["species"], -.404, .416, .0045, .078, .812, bold=True)
    stage.alert = w.obj("Open capture", parent=group, pos=(-.12, .235, .006))
    stage.alert.empty_display_size = .02
    d.rect(stage.alert, "Touch field", 0, 0, -.001, .568, .126, "accent", .045)
    d.label(stage.alert, "Open action", "View photo", 0, 0, 0, .047, .47,
            "night", bold=True, align="CENTER")
    d.label(group, "Visit ID", row["id"], .402, .235, .0045, .046, .196, align="RIGHT")
    d.label(group, "Illustrative alert", DEMO, -.404, .092, .0045, .040, .816, "muted")
    _arrive(group, notice, .018)
    _layer(group, notice, stop)
    stage.alert["notice_frame"] = notice + 1
    if stop is not None:
        stage.alert["tap_frame"] = stop + 1


def _opened(ctx, stage, row, first):
    group = w.obj("Feeder moment", parent=stage.glass)
    _lens(group, -.398, .637, "night")
    d.label(group, "Source", "Birdfy", -.333, .637, .004, .062, .36, bold=True)
    d.label(group, "View", "Moments", .426, .637, .004, .045, .34, "muted", align="RIGHT")
    stage.capture = d.capture(group, ctx.photo, 0, .335, .006, .956)
    stage.capture["opened_frame"] = first + 1
    if first:
        # A small opening gesture keeps every edge of the capture visible.
        for i in range(5):
            scale = 1 - .026*(1-i/4)**3
            stage.capture.scale = (scale, scale, 1)
            stage.capture.keyframe_insert(data_path="scale", frame=first+i+1)
    d.label(group, "Captured species", row["species"], -.434, .032, .004, .076, .866, bold=True)
    d.label(group, "Local time", row["time"], -.434, -.087, .004, .056, .244,
            "accent", bold=True)
    d.label(group, "Local date", row["date"], -.130, -.087, .004, .049, .271)
    d.label(group, "Visit ID", row["id"], .434, -.087, .004, .045, .213, "muted", align="RIGHT")
    d.rect(group, "Caption rule", 0, -.159, .003, .868, .003, "rule")
    d.label(group, "Illustrative moment", DEMO, -.434, -.211, .004, .043, .868, "muted")
    _layer(group, first)


def _phone(ctx, stage, row):
    w.group("Display | Birdfy")
    opened = ctx.id == "09"
    notice = 0 if opened else ctx.event("notice")
    tap = ctx.event("tap") if ctx.id == "08" else None
    shell = w.obj("Active phone glass", parent=stage.glass)
    d.rect(shell, "Lit glass", 0, 0, .001, 1.044, 2.250, "night", .102)
    d.rect(shell, "Home indicator", 0, -1.054, .002, .284, .011, "muted", .0055)
    _layer(shell, notice)
    if not opened:
        _alert(stage, row, notice, tap)
    if opened or tap is not None:
        _opened(ctx, stage, row, 0 if opened else tap)


def _paper(screen):
    d.rect(screen, "Study sheet", 0, 0, .0012, 4.574, 2.856, "panel")
    d.label(screen, "Evidence status", DEMO, -2.02, .739, .007, .062, 1.54,
            "accent", bold=True)
    d.label(screen, "Study", edit.QUESTION, -2.02, .552, .007, .094, 4.04, bold=True)
    d.rect(screen, "Heading rule", 0, .410, .003, 4.04, .004, "rule")
    for _, header, left, width in COLUMNS:
        d.label(screen, "Header | " + header, header, left, .295, .007, .062,
                width, "muted", bold=True)
    for j in range(5):
        d.rect(screen, "Row rule", 0, .204-.208*j, .003, 4.04, .003, "rule")


def _field(screen, row, col, y):
    field, heading, left, width = COLUMNS[col]
    return d.label(screen, "Visit | " + heading, row[field], left, y, .007, .074, width)


def _mark(parent, y):
    # A single dot per committed time becomes one unit of a bar in shot 11.
    return d.rect(parent, "Entered time", -.52, y, .005, .038, .038, "accent", .019)


def _partial(full, count):
    """Shorter keyed runs share the final line's baseline, font and tracking."""
    obj = full.copy()
    obj.data = full.data.copy()
    obj.data.body = full.data.body[:count]
    obj.name = full.name + " | typing"
    full.users_collection[0].objects.link(obj)
    bpy.context.view_layer.update()
    shape = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    obj["ink_width"] = max(p[0] for p in shape.bound_box) + obj.delta_location.x
    ys = [p[1] for p in shape.bound_box]
    obj["ink_height"] = max(ys)-min(ys)
    return obj


def _entry(ctx, stage, row):
    screen, y = stage.screen, ROWS[2]
    key = ctx.event("key")
    # In 09 the operator sets the phone down before entering the fields.
    # In the shorter montage the noon ID and date are already in the sheet.
    short = ctx.id == "10d"
    begin = 0 if short else 42
    ready = key - 3 if short else min(key - 3, ctx.cuts[0]-3)
    cells = [_field(screen, row, col, y) for col in range(len(COLUMNS))]
    columns = range(2 if short else 0, len(cells))
    if ready-begin < 4*len(columns):
        raise ValueError("The edit needs more room before the Enter press")
    # In 09 the two smaller key strokes land at 3/7 and 7/7 of this span,
    # completing the date and species. The final glyph arrives on the press.
    times = [begin + round((ready-begin)*j/(2*len(columns)-1)) for j in range(2*len(columns))]
    steps = []
    for j, col in enumerate(columns):
        cell = cells[col]
        text = cell.data.body
        split = next((i for i, char in enumerate(text) if char in " :"), len(text)//2)
        a, b = times[j*2:j*2+2]
        steps.append((a, col, _partial(cell, split)))
        if split < len(text)-1:
            steps.append(((a+b)//2, col, _partial(cell, len(text)-1)))
        steps.append((b, col, cell))

    active = w.obj("Entry in progress", parent=screen)
    d.rect(active, "Current entry", 0, y, .002, 4.04, .201, "raised")
    d.label(active, "Input state", "Editing", 2.02, .739, .007, .062, .84,
            "muted", align="RIGHT")
    _layer(active, 0, key)
    if begin:
        caret = d.rect(screen, "Ready for ID", -1.94, y, .008, .008, .098, "accent")
        _window(caret, 0, begin)
    for j, (start, col, obj) in enumerate(steps):
        stop = steps[j+1][0] if j+1 < len(steps) else key
        _window(obj, start, stop if obj != cells[col] else None)
        left = COLUMNS[col][2]
        caret = d.rect(screen, "Insertion point", left + obj["ink_width"]+.018,
                       y, .008, .008, .098, "accent")
        _window(caret, start, stop)

    # The same edit event drives the physical key. Keep the completed row
    # marked while the insertion point moves to the next empty ID cell.
    committed = w.obj("Entry accepted", parent=screen)
    d.rect(committed, "Selected row", 0, y, .002, 4.04, .201, "selected")
    stage.record = _mark(committed, y)
    stage.record["commit_frame"] = key+1
    d.label(committed, "Commit state", "Entered", 2.02, .739, .007, .062, .84,
            "accent", bold=True, align="RIGHT")
    d.rect(committed, "Next cell", -1.675, ROWS[3], .004, .683, .200, "accent")
    d.rect(committed, "Empty field", -1.675, ROWS[3], .005, .671, .188, "panel")
    stage.cursor = d.rect(committed, "Next ID caret", -1.94, ROWS[3], .008,
                          .008, .098, "accent")
    _layer(committed, key)


def _sheet(ctx, stage, index):
    w.group("Display | Observation sheet")
    _paper(stage.screen)
    if index < 2:
        raise ValueError("Expected the preceding observations for the study sheet")
    for slot in (0, 1):
        previous = ctx.data["rows"][index-2+slot]
        _mark(stage.screen, ROWS[slot])
        for col in range(len(COLUMNS)):
            _field(stage.screen, previous, col, ROWS[slot])
    _entry(ctx, stage, ctx.data["rows"][index])


def build(ctx, stage):
    """Draw the private observation screens before hand and camera animation."""
    if ctx.id not in {"08", "09", "10b", "10d"}:
        return
    records.validate(ctx.data)
    if ctx.data["demonstration"] is not True:
        raise ValueError("This illustrated sequence requires demonstration data")
    focus = {"08": "first", "09": "first", "10b": "later", "10d": "noon"}[ctx.id]
    index = ctx.data["focus"][focus]
    row = ctx.data["rows"][index]
    if row["species"] != "Eurasian robin":
        raise ValueError("Check the illustrative visit against the feeder capture")
    if ctx.id in {"08", "09", "10b"}:
        _phone(ctx, stage, row)
        stage.glass["HH demonstration"] = True
        stage.glass["HH visit index"] = index
    if ctx.id in {"09", "10d"}:
        _sheet(ctx, stage, index)
        stage.screen["HH demonstration"] = True
        stage.screen["HH visit index"] = index
    w.scene.frame_set(1)
