"""Shot 11. Each visit leaves the spreadsheet and becomes one unit of a bar."""
from math import cos, pi, sin
from types import SimpleNamespace

import bpy

import display
import edit
import records
import world as w


# Laptop-local coordinates. Only the background extends beyond the narrow
# film gate. Keep the four leading edges and row centres in sync with 10d.
_COLS = (("ID", "id", -1.94, .52), ("Date", "date", -1.25, .64),
         ("Local time", "time", -.44, .79), ("Species", "species", .54, 1.44))
_HEAD = .295
_LEFT, _RIGHT = -1.795, 2.01
_BASE, _TOP = -.456, .234
_PITCH = (_RIGHT - _LEFT) / 24
_DOT = .038
_TRAVEL, _GROW = 17, 5  # frames at 24 fps


def _bin(hour):
    return _LEFT + _PITCH * (hour + .5)


def _clock(ctx):
    # Keep the sheet motionless through the oblique-to-front camera cut.
    cut, = ctx.cuts
    span = ctx.n - 1 - cut

    def at(fraction):
        return cut + round(span * fraction)

    return SimpleNamespace(sheet=at(.015), dates=at(.11), lift=at(.27),
                           last=at(.54), hold=at(.58))


def _key(obj, prop, i, value):
    setattr(obj, prop, value)
    obj.keyframe_insert(data_path=prop, frame=i + 1)


class _Panel:
    """Use the same type metrics and colours as the preceding laptop shots."""

    def __init__(self, screen, depth):
        self.screen = screen
        self.depth = depth

    @staticmethod
    def ink(name, color, keys=()):
        # Share one opacity control per transition, never change the material
        # on the phone or the adjacent entries that remain on screen.
        source = display.material(color)
        if not keys:
            return source
        mat = source.copy()
        mat.name = "Hours | " + name
        tree = mat.node_tree
        output = next(n for n in tree.nodes if n.bl_idname == "ShaderNodeOutputMaterial")
        surface = output.inputs["Surface"]
        original = surface.links[0].from_socket
        clear = tree.nodes.new("ShaderNodeBsdfTransparent")
        clear.inputs["Color"].default_value = (1., 1., 1., 1.)
        mix = tree.nodes.new("ShaderNodeMixShader")
        clear.location = (output.location.x-240, output.location.y+200)
        mix.location = output.location.copy()
        output.location.x += 230
        tree.links.new(clear.outputs[0], mix.inputs[1])
        tree.links.new(original, mix.inputs[2])
        tree.links.new(mix.outputs[0], surface)
        for i, opacity in keys:
            _key(mix.inputs[0], "default_value", i, opacity)
        return mat

    def text(self, value, x, y, height, width, ink, *, parent=None, **style):
        obj = display.label(parent or self.screen, "Hours | " + value, value,
                            x, y, .004 + self.depth, height, width, **style)
        obj.data.materials[0] = ink
        return obj

    def rect(self, name, x, y, width, height, ink):
        obj = display.rect(self.screen, "Hours | " + name, x, y, .002 + self.depth,
                           width, height)
        obj.data.materials[0] = ink


def _outline(radius):
    """Equal vertex order for the round visit mark and its rectangular unit."""
    for corner, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(6):
            angle = (corner + i / 5) * pi / 2
            yield (sx * (.5-radius) + radius*cos(angle),
                   sy * (.5-radius) + radius*sin(angle), 0.)


def _unit(parent, origin, ink, row, index, level, height, start):
    """Move a single record, then grow its segment up from the existing stack."""
    hour = int(row["time"][:2])
    name = "Visit " + row["id"]
    mesh = bpy.data.meshes.new(name)
    points = list(_outline(.49))
    mesh.from_pydata(points, [], [tuple(range(len(points)))])
    mesh.materials.append(ink)
    mesh.update()
    mark = w.obj(name, mesh, parent=parent)
    mark.visible_shadow = mark.visible_diffuse = mark.visible_glossy = False
    mark["visit_id"], mark["hour"], mark["level"] = row["id"], hour, level
    mark.shape_key_add(name="Round", from_mix=False)
    unit = mark.shape_key_add(name="Count", from_mix=False)
    for vertex, point in zip(unit.data, _outline(.045)):
        vertex.co = point

    # Source positions are relative to the date column. Give intersecting
    # paths a small depth separation without leaving the display surface.
    z = .006 + .00008 * index
    x = _bin(hour) - origin[0]
    y = _BASE + level * height - origin[1]
    arrive = start + _TRAVEL
    settle = arrive + _GROW
    _key(mark, "location", start, (0., 0., z))
    _key(mark, "location", arrive, (x, y + _DOT/2, z))
    _key(mark, "scale", arrive, (_DOT, _DOT, 1.))
    _key(unit, "value", arrive, 0.)
    _key(mark, "location", settle, (x, y + height/2, z))
    _key(mark, "scale", settle, (_PITCH*.74, height - .004, 1.))
    _key(unit, "value", settle, 1.)


def _table(panel, data, clock):
    """The same four visits the audience just saw on the devices."""
    sheet = ((clock.sheet, 1.), (clock.sheet+6, 0.))
    label = panel.ink("sheet headings", "muted", sheet)
    text = panel.ink("sheet entries", "ink", sheet)
    rule = panel.ink("sheet lines", "rule", sheet)
    focus = [data["focus"][key] for key in ("first", "later", "noon", "late")]
    for title, key, x, width in _COLS:
        panel.text(title, x, _HEAD, .062, width, label, bold=True)
        if key == "time":
            continue  # These cells move with their marks in _visits.
        for j, index in enumerate(focus):
            panel.text(data["rows"][index][key], x, .1 - .208*j, .074, width, text)
    for j in range(5):
        panel.rect("Row rule", 0., .204 - .208*j, 4.04, .003, rule)
    return {index: .1 - .208*j for j, index in enumerate(focus)}


def _visits(panel, data, clock, days, focus):
    """Expand the four clock readings into a date-by-date view of the log."""
    reveal = ((clock.dates-4, 0.), (clock.dates, 1.))
    leave = ((clock.lift-7, 1.), (clock.lift, 0.))
    day_ink = panel.ink("dates", "muted", reveal + leave)
    earlier = panel.ink("earlier times", "ink", reveal + leave)
    latest = panel.ink("featured times", "ink", leave)
    dots = panel.ink("earlier marks", "accent", reveal)
    selected = panel.ink("featured marks", "accent")
    rule = panel.ink("day lines", "rule", reveal + leave)
    for day, x in days.items():
        panel.rect("Day rule", x, .204, .61, .003, rule)
        panel.text(day, x, _HEAD, .062, .61, day_ink, align="CENTER", bold=True)
    panel.text("Local time", 0., -.728, .063, 1., day_ink, align="CENTER")

    rows = data["rows"]
    positions = dict.fromkeys(days, 0)
    levels = [0] * 24
    height = (_TOP - _BASE) / max(data["counts"])
    stagger = (clock.last - clock.lift - _TRAVEL - _GROW) / (len(rows)-1)
    for i, row in enumerate(rows):
        day = row["date"]
        x, y = days[day] - .168, .126 - .134*positions[day]
        positions[day] += 1
        entry = w.obj("Timestamp " + row["id"], parent=panel.screen, pos=(x, y, 0.))
        if i in focus:
            _key(entry, "location", clock.sheet+4, (-.52, focus[i], 0.))
            _key(entry, "location", clock.dates, (x, y, 0.))
        panel.text(row["time"], .08, 0., .074, .43,
                   latest if i in focus else earlier, parent=entry)
        hour = int(row["time"][:2])
        first = clock.lift + round(i * stagger)
        color = selected if i in focus else dots
        _unit(entry, (x, y), color, row, i, levels[hour], height, first)
        levels[hour] += 1
    if levels != data["counts"]:
        raise ValueError("The drawn visits and the hourly counts disagree")


def _axes(panel, counts, clock):
    """Keep 00 and 23 at half a column pitch inside the plot on both sides."""
    appear = ((clock.lift, 0.), (clock.lift+9, 1.))
    final = ((clock.last, 0.), (clock.hold, 1.))
    grid = panel.ink("grid", "rule", appear)
    ticks = panel.ink("axis labels", "muted", appear)
    titles = panel.ink("axis names", "ink", appear)
    numbers = panel.ink("visit totals", "ink", final)
    zero = panel.ink("zero visits", "muted", final)
    peak = max(counts)
    height = (_TOP - _BASE) / peak
    title = w.obj("Hours | Count axis", parent=panel.screen,
                  pos=(-1.995, (_BASE + _TOP)/2, 0.))
    title.rotation_euler.z = pi/2
    panel.text("Visits", 0., 0., .065, .60, titles, parent=title,
               align="CENTER", bold=True)
    panel.text("Hour of day (local time)", 0., -.728, .063, 1.84, titles,
               align="CENTER", bold=True)
    for level in range(peak + 1):
        y = _BASE + level*height
        panel.rect("Count rule", (_LEFT+_RIGHT)/2, y, _RIGHT-_LEFT,
                   .005 if not level else .003, ticks if not level else grid)
        panel.text(str(level), _LEFT-.047, y, .064, .10, ticks, align="RIGHT")
    for hour, count in enumerate(counts):
        x = _bin(hour)
        panel.text(f"{hour:02d}", x, -.568, .065, _PITCH*.83, ticks, align="CENTER")
        # A printed zero has no column. All positive values use one colour
        # and a common baseline, including both sides of any tie.
        panel.text(str(count), x, _BASE + count*height + .078, .07, _PITCH*.85,
                   numbers if count else zero, align="CENTER", bold=bool(count))


def build(ctx, screen):
    """Draw the approved example only. Leave camera and lyric placement to the lead."""
    data = records.validate(ctx.data)
    if not data["demonstration"]:
        raise ValueError("Review observation coverage before replacing the demonstration")
    rows = data["rows"]
    dates = list(dict.fromkeys(row["date"] for row in rows))
    days = {day: 4.*((j+.5)/len(dates) - .5) for j, day in enumerate(dates)}
    clock = _clock(ctx)
    w.group("11 | Hourly visits")
    display.rect(screen, "Hours | Display", 0., 0., .0012, 4.574, 2.856)
    panel = _Panel(screen, 0.)
    panel.text("Demonstration data", -2.02, .739, .062, 1.54,
               display.material("accent"), bold=True)
    coverage = f"{len(rows)} visits   ·   {len(days)} dates   ·   {dates[0]} – {dates[-1]}"
    panel.text(coverage, 2.02, .739, .062, 2.42, display.material("muted"), align="RIGHT")
    panel.text(edit.QUESTION, -2.02, .552, .094, 4.04, display.material("ink"), bold=True)
    panel.rect("Heading rule", 0., .410, 4.04, .004, display.material("rule"))
    # Separate the crossfading surfaces, including coincident row rules.
    focus = _table(panel, data, clock)
    _visits(_Panel(screen, .0004), data, clock, days, focus)
    _axes(_Panel(screen, .0008), data["counts"], clock)
    screen["HH counts"] = data["counts"]
    screen["HH demonstration"] = data["demonstration"]
    screen["HH chart hold"] = clock.hold
    w.scene.frame_set(1)
