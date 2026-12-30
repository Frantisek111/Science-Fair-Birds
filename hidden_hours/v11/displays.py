"""Editable OLED surfaces for the V11 props. Use the clean local sensor image."""
from math import cos, sin, pi
from os import environ
from pathlib import Path

import bpy

from . import interaction, logbook


_PALETTE = {
    "off": "030407", "base": "101316", "group": "1B2024", "rule": "384047",
    "muted": "B0BEC6", "ink": "F0F4F3", "active": "72E7BD", "selection": "163831",
    "event": "1D2529", "teal": "42DCD0",
}
_MM = .001


def _linear(h):
    x = int(h, 16)/255
    return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4


def _face(bold):
    path = Path(environ.get("WINDIR", "C:/Windows"))/"Fonts"/(
        "seguisb.ttf" if bold else "segoeui.ttf")
    if not path.is_file() or bpy.data.use_autopack:
        raise RuntimeError("Display fonts must remain external on the PC")
    face = bpy.data.fonts.load(str(path), check_existing=True)
    if face.packed_file:
        raise ValueError("Keep the installed Windows font external")
    return face


def _box(w, h, r):
    a, b = w/2, h/2
    if r < 0 or r > min(a, b) or min(a, b) <= 0:
        raise ValueError("Invalid screen or ink bounds")
    if not r:
        return [(-a, -b), (a, -b), (a, b), (-a, b)]
    rim = []
    for i, (x, y) in enumerate(((a-r, b-r), (r-a, b-r), (r-a, r-b), (a-r, r-b))):
        for j in range(13):
            t = (i+j/12)*pi/2
            rim.append((x+r*cos(t), y+r*sin(t)))
    return rim


def _reveal(ctx, obj, intervals):
    # Keep both the image and the native viewport seekable after re-opening.
    if intervals == [(ctx.first, ctx.last+1)]:
        return
    # The hourly drawing carries its complete phase keys even in a still.
    # A study in the middle must not introduce a hidden key at its first handle.
    absolute = intervals[0][0] < ctx.first or intervals[-1][1] > ctx.last+1
    changes = {intervals[0][0]-1 if absolute else ctx.first: True}
    for lo, hi in intervals:
        changes[lo] = False
        if absolute or hi <= ctx.last:
            changes[hi] = True
    for frame, hidden in sorted(changes.items()):
        obj.hide_render = obj.hide_viewport = hidden
        for key in ("hide_render", "hide_viewport"):
            obj.keyframe_insert(data_path=key, frame=frame)


class _Glass:
    def __init__(self, ctx, mount, label, size, brightness):
        self.ctx, self.mount, self.label = ctx, mount, label
        self.width, self.height = (d/_MM for d in size)
        self.brightness = brightness
        self.inks, self.objects, self.spans = {}, {}, {}
        self.measures = []
        self.carets = {}
        self.interval = None
        self.photo = None

    def _material(self, key):
        if key in self.inks:
            return self.inks[key]
        m = bpy.data.materials.new(self.label + " | " + key)
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        light = t.nodes.new("ShaderNodeEmission")
        light.inputs["Strength"].default_value = self.brightness
        out = t.nodes.new("ShaderNodeOutputMaterial")
        out.location.x = 280
        t.links.new(light.outputs[0], out.inputs["Surface"])
        if key == "camera":
            tex = t.nodes.new("ShaderNodeTexImage")
            tex.location.x = -340
            tex.image = self.photo
            tex.extension = 'EXTEND'
            t.links.new(tex.outputs["Color"], light.inputs["Color"])
        elif key == "wallpaper":
            # Gentle lift behind the clock. The software drawing stays in
            # the same physical OLED layer, below the reflecting glass.
            coords = t.nodes.new("ShaderNodeTexCoord")
            parts = t.nodes.new("ShaderNodeSeparateXYZ")
            gradient = t.nodes.new("ShaderNodeValToRGB")
            coords.location, parts.location, gradient.location = (-780, 0), (-580, 0), (-360, 0)
            for stop, code in zip(gradient.color_ramp.elements, ("080E13", "273B44")):
                stop.color = tuple(_linear(code[i:i+2]) for i in (0, 2, 4))+(1.,)
            t.links.new(coords.outputs["Generated"], parts.inputs[0])
            t.links.new(parts.outputs["Y"], gradient.inputs[0])
            t.links.new(gradient.outputs[0], light.inputs["Color"])
        else:
            code = _PALETTE[key]
            rgba = tuple(_linear(code[i:i+2]) for i in (0, 2, 4))+(1.,)
            light.inputs["Color"].default_value = m.diffuse_color = rgba
        self.inks[key] = m
        return m

    def _remember(self, key):
        runs = self.spans.setdefault(key, [])
        lo, hi = self.interval
        if runs and runs[-1][1] == lo:
            runs[-1] = (runs[-1][0], hi)
        elif not runs or runs[-1] != self.interval:
            runs.append(self.interval)
        return key in self.objects

    def _new(self, key, data, x, y, level, colour):
        if not 0 <= level <= 6:
            raise ValueError("Artwork beyond the gap under the device glass")
        obj = bpy.data.objects.new(self.label+" | "+key[0], data)
        self.mount.users_collection[0].objects.link(obj)
        obj.parent = self.mount
        obj.location = (x*_MM, y*_MM, (-.77+.04*level)*_MM)
        obj.visible_diffuse = obj.visible_volume_scatter = obj.visible_shadow = False
        obj.data.materials.append(self._material(colour))
        self.objects[key] = obj
        return obj

    def box(self, name, x, y, w, h, level, colour, radius=0.):
        key = (name, x, y, w, h, level, colour, radius)
        if self._remember(key):
            return self.objects[key]
        if abs(x)+w/2 > self.width/2+.0001 or abs(y)+h/2 > self.height/2+.0001:
            raise ValueError("Drawing outside the display in "+name)
        pts = _box(w, h, radius)
        data = bpy.data.meshes.new(name)
        data.from_pydata([(u*_MM, v*_MM, 0.) for u, v in pts], [],
                         [tuple(range(len(pts)))])
        data.update()
        if colour == "camera":
            uv = data.uv_layers.new(name="Capture")
            # Full height for the thumbnail, full width and height in the viewer.
            aspect = self.photo.size[0]/self.photo.size[1]
            scale = min(1., (w/h)/aspect)
            for loop in data.loops:
                u, v = pts[loop.vertex_index]
                uv.data[loop.index].uv = (.5+scale*u/w, .5+v/h)
        return self._new(key, data, x, y, level, colour)

    def label_at(self, name, value, x, y, w, h, colour="ink", bold=False,
                 align="LEFT", level=4):
        if not value:
            return
        key = (name, value, x, y, w, h, colour, bold, align, level)
        if self._remember(key):
            return self.objects[key]
        curve = bpy.data.curves.new(name, "FONT")
        curve.body, curve.font, curve.size = value, _face(bold), 1.
        curve.align_x, curve.align_y = align, 'CENTER'
        curve.resolution_u = 8
        obj = self._new(key, curve, x, y, level, colour)
        self.measures.append((obj, w, h, bold, align))
        return obj

    def caret(self, text):
        x, y = text.location.x/_MM, text.location.y/_MM
        name = "Caret | " + text.name
        self.box(name, x, y, .43, 7.2, 6, "active")
        self.carets[text] = self.objects[(name, x, y, .43, 7.2, 6, "active", 0.)]

    def finish(self):
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        bounds, groups = [], {}
        for obj, w, h, bold, align in self.measures:
            xs, ys, _ = zip(*obj.evaluated_get(graph).bound_box)
            dx, dy = max(xs)-min(xs), max(ys)-min(ys)
            if min(dx, dy) <= 0:
                raise ValueError("Unmeasurable display text at "+obj.name)
            group = (h, bold)
            size = _MM*min(w/dx, h/dy)
            groups[group] = min(size, groups.get(group, size))
            anchor = {"LEFT": min(xs), "RIGHT": max(xs), "CENTER": (min(xs)+max(xs))/2}
            bounds.append((obj, group, anchor[align], (min(ys)+max(ys))/2, dx, dy))
        for obj, group, x, y, dx, dy in bounds:
            size = groups[group]
            obj.data.size = size
            obj.delta_location = (-size*x, -size*y, 0.)
            obj["ink_mm"] = [dx*size/_MM, dy*size/_MM]
            if obj in self.carets:
                # The input is left aligned. Keep the insertion point next
                # to its true outline through every partial word.
                self.carets[obj].location.x = obj.location.x+dx*size+1.15*_MM
        for key, obj in self.objects.items():
            _reveal(self.ctx, obj, self.spans[key])


def _status(p):
    for i, h in enumerate((.71, 1.21, 1.72, 2.26)):
        p.box("Signal", 17.76+1.08*i, 65.7+h/2, .73, h, 1, "ink", .18)
    p.box("Battery", 25.6, 66.92, 5.57, 2.72, 1, "muted", .67)
    p.box("Terminal", 28.78, 66.92, .54, 1.14, 1, "muted", .26)
    p.box("Inset", 25.6, 66.92, 5., 2.19, 2, "base", .42)
    p.box("Charge", 25.12, 66.92, 3.64, 1.82, 3, "ink", .33)


def _phone(p, state, tab):
    ground = "base" if state == "photo" else "wallpaper"
    p.box("OLED", 0., 0., p.width, p.height, 0,
          "off" if state == "asleep" else ground, interaction.DISPLAY_RADIUS/_MM)
    if state == "asleep":
        return
    _status(p)
    row = tab["rows"][tab["focus"]["later" if state == "reminder" else "first"]]
    say = p.label_at
    # One curve across both sides of the tap. W02 loses the lower screen
    # to the supporting hand on both the way up and the way down.
    # The notice ends at +38 mm and the clock starts at +45.5.
    say("Disclosure", "Demonstration data", 0., 41.75, 54., 4.2,
        "ink", True, "CENTER")
    if state == "photo":
        say("Phone time", row["time"], -26.6, 66.9, 20., 2.92, bold=True)
        say("Back", "‹", -27.8, 55, 5, 5.2, "teal", True)
        say("Event source", "Birdfy", -20., 55., 18., 4.5, bold=True)
        say("Section", "Moments", 27.8, 55., 27.8, 5.4, bold=True, align="RIGHT")
        say("Station", "Garden feeder", -28.2, 30.4, 42., 3.7, "muted")
        # Keep the date, time and identification below the fingertip.
        p.box("Event", 0., -3.2, 61.6, 52.3, 1, "event", 3.1)
        w = 59.4
        p.box("Detection", 0., 9.3, w, w*p.photo.size[1]/p.photo.size[0],
              2, "camera", 1.65)
        say("Species", row["species"], -26.2, -11.2, 46., 5.1, bold=True)
        say("Day", row["date"], -26.2, -21.4, 22., 3.65, "muted")
        say("Event time", row["time"], 26.2, -21.4, 20., 3.65, "muted", align="RIGHT")
        p.box("Visit marker", -26.3, -39.6, 2.2, 2.2, 2, "teal", 1.08)
        say("Activity", "Bird detected", -22.1, -39.6, 47., 3.6)
    else:
        say("Phone time", row["time"], 0., 52., 49, 13., bold=True, align="CENTER")
        x, y = (v/_MM for v in interaction.ALERT_CENTER[:2])
        w, h = (v/_MM for v in interaction.ALERT_SIZE)
        p.box("Notice", x, y, w, h, 1, "event", 4.6)
        say("App", "Birdfy", -26., 31.7, 17., 3.9, "teal", True)
        say("Arrival", "now", -6., 31.7, 9.5, 2.7, "muted")
        say("Alert title", "Bird detected", -26., 23.2, 34., 4.4, bold=True)
        if state == "alert":
            p.box("Thumbnail", -16.7, 7.6, 18.6, 18.6, 2, "camera", 2.)
            left = -4.5
        else:
            left = -26.
        # Reserve the approach to (+16,+13). The date ends by X +9 mm
        # and the longer station name stays below Y +4.15 mm.
        say("Date", row["date"], left, 11.4, 13.5, 3.45, "muted")
        say("Device", "Garden feeder", left, 2.4, 25.5, 3.5, "muted")
    p.box("Home", 0., -68., 22., .98, 1, "ink", .48)


def _laptop(p, edit, tab):
    from . import hourly

    say = p.label_at
    p.box("Matrix", 0., 0., p.width, p.height, 0, "base", 3.)
    if isinstance(edit, logbook.Sheet):
        say("Workbook", "Garden visits", -139, 78., 146., 9., bold=True)
    disclosure = say("Disclosure", "Demonstration data", 139., 78., 99., 7.3,
                     "active", True, "RIGHT")
    # The top of the lid leaves the frame during setdown. Keep this one
    # right-aligned object between the tabs and count until Enter stores
    # A017. The chart adds its own later step keys on the same object.
    if p.interval[0] == p.ctx.first:
        enter = interaction.cues(p.ctx).enter
        if p.ctx.first < enter:
            hourly._move(disclosure, (enter-1, 49., -82.), (enter, 139., 78.), step=True)
    if isinstance(edit, logbook.Hours):
        hourly.build(p, tab, edit, disclosure)
        return
    columns = (-134., -80., -19., 41., 140.)
    fields = ("ID", "Date", "Time", "Species")
    p.box("Headers", 3., 57., 274., 16., 1, "group")
    for x, name in zip(columns, fields):
        say("Field", name, x+5., 57., 46., 6., "muted", True)
    pitch = 15.
    first, last = edit.number-6, edit.number
    y0, y1 = 41.5, 41.5-6*pitch
    # The current row stays above the bottom of the window, leaving a blank
    # line for the next field and a sheet name below the grid.
    for i in range(9):
        p.box("Row rule", 3., 49.-pitch*i, 274., .28, 2, "rule")
    for x in columns:
        p.box("Column rule", x, -11., .28, 120., 2, "rule")
    for n in range(first, last+1):
        row = tab["rows"][n]
        y = y0 - pitch*(n-first)
        current = n == last and (edit.column >= 0 or n >= tab["focus"]["first"])
        if current:
            p.box("Edited record", 3., y, 273.8, 14.76, 1, "selection")
            p.box("Active row", -135.6, y, 1.65, 14.76, 3, "active")
        cells = (row["id"], row["date"], row["time"], row["species"])
        if n == last:
            cells = (row["id"], edit.date, edit.time, edit.species)
        for j, (x, value) in enumerate(zip(columns, cells)):
            colour = "active" if (current and j == 0) else ("muted" if j == 0 else "ink")
            label = say(fields[j]+" | "+row["id"], value, x+5, y, columns[j+1]-x-10.,
                        6.4, colour, current, level=5)
            if n == last and j == edit.column:
                if label is not None:
                    p.caret(label)
                else:
                    p.box("Insertion", x+5., y, .43, 7.2, 6, "active")
    if edit.column >= 0:
        l, r = columns[edit.column:edit.column+2]
        p.box("Selection border", (l+r)/2, y1, r-l, pitch, 3, "active")
        p.box("Editing", (l+r)/2, y1, r-l-1.6, pitch-1.6, 4, "base")
    if edit.stored and edit.number >= tab["focus"]["first"]:
        # Small navigator on the next empty ID cell.
        p.box("Next record", -107., y1-pitch, 54., pitch, 3, "active")
        p.box("Cell", -107., y1-pitch, 52.4, pitch-1.6, 4, "base")
        p.box("Handle", -80., y1-pitch*1.5, 2., 2., 5, "active")
    p.box("Tab underline", -118., -90., 42., .8, 1, "active")
    say("Tab", "Visits", -118., -82., 42., 5.3, "ink", True, "CENTER")
    say("Adjacent sheet", "By hour", -84., -82., 30., 5.3, "muted")
    count = edit.number + int(edit.stored)
    say("Sheet size", str(count)+" visits", 139., -82., 76., 5.3, "muted", align="RIGHT")


def build(ctx, phone, screen):
    if ctx.capture is None or ctx.capture.name != "001068.png" or not ctx.capture.is_file():
        raise ValueError("The V11 screens require the original clean sensor capture")
    tab = logbook.example()
    handset = _Glass(ctx, phone, "Phone", interaction.DISPLAY_SIZE, 2.8)
    notebook = _Glass(ctx, screen, "Notebook", interaction.SCREEN_SIZE, 2.)
    for start, end, (state, row) in logbook.moments(ctx, tab):
        handset.interval = notebook.interval = (start, end)
        if state in ("photo", "alert") and handset.photo is None:
            image = bpy.data.images.load(str(ctx.capture), check_existing=True)
            if (image.size[0] < 320 or image.size[1] < 1
                    or abs(image.size[0]/image.size[1]-3840/1608) > .02):
                raise ValueError("Check the original film gate on the screen image")
            handset.photo = image
        _phone(handset, state, tab)
        _laptop(notebook, row, tab)
    handset.finish()
    notebook.finish()
    ctx.scene.frame_set(ctx.frame)
    if "HH chart hold" in screen:
        from . import hourly
        hourly.measure(notebook, tab, logbook.hours(ctx))
    ctx.scene["Visits"] = "Demonstration data"
    return handset, notebook
