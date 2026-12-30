"""Lens and lighting presets. Units in metres apart from the focal length in mm."""
from math import cos, exp, isclose, pi, radians, sin, sqrt
from typing import NamedTuple

import bpy
from mathutils import Vector as V

from .contract import CONTACT, LENS_TIP, OUTDOOR, TAKEOFF

BOUNCE_DROP = .465
_EAVE = "Snow return | Open side of the eave"

# Diffuse white sky value, sun diameter in degrees, direct energy. Keep the
# total on sunlit, level snow fairly close as the sky becomes more directional.
SKIES = {"cloud": (.70, 3.2, 1.56),
         "veil": (.475, 1.18, 4.55),
         "frost": (.406, .96, 5.53),
         # For this clear sky set total horizontal return. Both parts
         # are measured from one original panorama in weather._sunrise.
         "ridge": (.83, .535, None),
         "break": (.345, .84, 7.65)}

_FROST_SKY = (.776, .938, 1.122)
_FROST_SUN = (1., .858, .731)
_FORWARD = .61


class Setup(NamedTuple):
    position: V
    target: V
    focus: V
    mm: float
    stop: float


def fixed(position, target, focus, mm, stop):
    return Setup(V(position), V(target), V(focus), mm, stop)


def _smooth(a, b, x):
    u = min(1., max(0., (x-a)/(b-a)))
    return u*u*(3.-2.*u)


def _eye(ctx, frame):
    return V(ctx.bird.eye_world(frame, 0))


def _position(ctx, frame):
    return V(ctx.bird.pose(frame).position)


def _trace(ctx, frame):
    # Smooth bird shoulder travel independently of feather tip velocity.
    first, last = 465, 754
    return sum((_position(ctx, min(last, max(first, frame+k)))*w
                for k, w in ((-4, 1), (-2, 4), (0, 6), (2, 4), (4, 1))), V()) / 16


def recoil(age, amplitude):
    """Small damped response in metres after a point of contact."""
    return amplitude*exp(-.56*age)*sin(2.46*age) if age > 0 else 0.


def _dawn(ctx, frame):
    """Three prime lenses. Keep the low winter light fixed across the cut."""
    if ctx.kind == "garden":
        # Glide below the willow towards the pole. At the middle of the
        # move the bright opening in the HDRI falls in the upper left.
        u = _smooth(-23, 227, frame)
        p = (-2.97+1.06*u, -1.31+.47*u+.12*sin(pi*u),
             -.367+.134*u)
        return fixed(p, (.092, .504-.146*u, .142+.074*u), (.10, 0., .102), 32., 7.1)
    if ctx.kind == "product":
        # Carry the move across the front of the product. Start high
        # enough to see the snow and leave the right third for the voice.
        # Drop onto the fascia as the camera passes the optical axis.
        u = _smooth(190, 362, frame)
        phi = radians(28.-52.*u)
        radial = V((-cos(phi), sin(phi), 0.))
        right = V((-sin(phi), -cos(phi), 0.))
        pivot = V((.143, 0., .142))
        p = pivot + radial*(2.36-.162*u) + V((0., 0., .352-.122*u))
        aim = pivot + right*(.143-.273*u) - V((0., 0., .009*(1.-u)))
        return Setup(p, aim, V(LENS_TIP), 76., 16.)
    if ctx.kind == "portrait":
        # Approach the near eye from just below it. A small fraction of
        # the head turn affects the aim. Keep the focus on the actual eye.
        u = _smooth(337, 475, frame)
        eye = _eye(ctx, frame)
        rest = V(TAKEOFF) + V((.021, -.009, .050))
        aim = rest + V((-.012, 0., -.002)) + .32*(eye-rest)
        axis = V((.435-.252*u, -1., -.168+.136*u)).normalized()
        return Setup(aim + axis*(.504-.073*u), aim, eye, 159., 18.)
    raise ValueError("The dawn route ends after the portrait")


def exterior(ctx, frame):
    if ctx.scene.get("Opening route") == "dawn":
        return _dawn(ctx, frame)
    if "Angle" in ctx.scene:
        from . import angles
        return angles.optics(ctx, frame, ctx.scene["Angle"])
    kind = ctx.kind
    if kind == "feeding":
        from . import feeding
        return feeding.optics(ctx, frame)
    if kind in ("lens", "record"):
        from . import detection
        return detection.optics(ctx, frame)
    if kind in ("visits", "dusk"):
        from . import visits
        return visits.optics(ctx, frame)
    if kind in ("departure", "titles"):
        from . import ending
        return ending.optics(ctx, frame)
    if kind == "garden":
        t = _smooth(-35, 235, frame) - .5
        # Look across the clearing at feeder height. The branch crosses
        # one side of the frame faster than the distant planting.
        target = V((.07, .36-.11*t, .158+.026*t))
        return fixed((-2.62+.96*t, -.87+.52*t, .11+.063*t),
                     target, (.08, 0, .13), 35, 6.3)
    if kind == "product":
        u = _smooth(184, 302, frame)-.5
        phi = radians(17.3-19.*u)
        aim = V((.13, .004+.069*u, .137-.019*u))
        delta = V((-cos(phi), sin(phi), .0517-.045*u))
        pos = aim + delta*(1.80-.165*u)
        return Setup(pos, aim, V(LENS_TIP), 64, 13)
    if kind == "portrait":
        u = _smooth(338, 472, frame)
        face = _eye(ctx, frame)
        rest = V(TAKEOFF) + V((.021, -.009, .050))
        # A controlled drift across the bird's profile. Focus can move
        # independently with the eye while the head turns in the frame.
        aim = rest + V((-.014, 0., -.0006)) + .29*(face-rest)
        direction = V((.305-.18*u, -1., .068)).normalized()
        return Setup(aim + direction*(.464-.052*u), aim, face, 148, 14)
    if kind == "flight":
        center = _trace(ctx, frame)
        u = _smooth(478, 619, frame)
        brake = _smooth(558, 628, frame)
        offset = V((.665-.54*brake, -1., .31-.17*u)).normalized()
        aim = center + V((.025-.057*u, 0., .013+.005*u))
        # Include the fan in the vertical gate, with lead room at release.
        return Setup(aim + offset*(1.94-.12*u), aim, _eye(ctx, frame), 108, 11)
    if kind == "feet":
        pad = V(ctx.bird.foot_world(frame, 0))
        v = _smooth(610, 700, frame)
        lock = _smooth(659, CONTACT-2, frame)
        travel = V((pad.x, 0., pad.z))
        centre = travel.lerp(V((0., 0., -.0006)), lock)
        centre += V((.001, -.0017, .0017))
        centre.z += recoil(frame-CONTACT, .00022)
        direction = V((-.73-.14*v, -1., .23-.152*v)).normalized()
        focal_plane = pad.lerp(V((-.0006, -.0099, 0.)), .76*lock)
        return Setup(centre + direction*(.239-.056*v), centre, focal_plane, 100, 19)
    if kind == "capture":
        camera = V(LENS_TIP) - V((.001, 0, 0))
        # Wide real viewpoint, no additional flash or artificial overlay.
        return Setup(camera, V((-.008, 0., .035)), _eye(ctx, frame), 13, 9.5)
    raise ValueError(f"No exterior camera for {kind}")


def interior(ctx, frame):
    # Keep the older neutral fixture for the isolated anatomical comparisons.
    if ctx.room is not None:
        from .desk_lens import optics
        return optics(ctx, frame)
    if ctx.kind == "phone":
        t = _smooth(1100, 1235, frame)
        return fixed((-.13+.05*t, -.883+.044*t, .785-.045*t),
                     (-.186, -.104, .185), (-.1996, -.107, .188), 75, 12)
    return fixed((.120, -.962, .602), (.054, .093, .103),
                 (.035, .147, .1135), 60, 14)


def _key(obj, frame, props):
    for prop in props:
        obj.keyframe_insert(data_path=prop, frame=frame)


def camera(ctx, override=None, sharp=False):
    angle = ctx.scene.get("Angle")
    if angle and override:
        raise ValueError("Choose either a moving angle or a fixed diagnostic camera")
    data = bpy.data.cameras.new("36 mm horizontal film gate")
    data.sensor_fit = "HORIZONTAL"
    data.sensor_width = 36.
    data.clip_start, data.clip_end = .00045, 180.
    data.dof.use_dof = not sharp
    data.dof.aperture_blades = 9
    data.dof.aperture_ratio = 1.
    cam = bpy.data.objects.new("Camera | " + (angle or ctx.kind).title(), data)
    ctx.scene.collection.objects.link(cam)
    cam.rotation_mode = 'QUATERNION'
    ctx.scene.camera = cam
    marker = bpy.data.objects.new("Plane of focus", None)
    marker.empty_display_size = .002
    marker.empty_display_type = 'SPHERE'
    ctx.scene.collection.objects.link(marker)
    shot = exterior if ctx.kind in OUTDOOR else interior
    for frame in ctx.frames:
        position, target, focus, focal, stop = override or shot(ctx, frame)
        axis = (target-position).normalized()
        distance = (focus-position).dot(axis)
        if min(distance, focal, stop) <= data.clip_start:
            raise ValueError(f"Incorrect optics in {ctx.kind} at picture {frame}")
        direction = axis.to_track_quat('-Z', 'Y')
        if direction.dot(cam.rotation_quaternion) < 0:
            direction.negate()
        cam.location, cam.rotation_quaternion = position, direction
        marker.location = focus
        data.lens = focal
        data.dof.focus_distance = distance
        data.dof.aperture_fstop = stop
        _key(cam, frame, ("location", "rotation_quaternion"))
        _key(data, frame, ("lens", "dof.focus_distance", "dof.aperture_fstop"))
        _key(marker, frame, ("location",))
    return cam


def _area(ctx, name, centre, vector, size, watts, tint):
    light = bpy.data.lights.new(name, 'AREA')
    light.energy, light.color = watts, tint
    light.shape = 'RECTANGLE'
    light.size, light.size_y = size
    obj = bpy.data.objects.new(name, light)
    ctx.scene.collection.objects.link(obj)
    obj.location = V(centre) + V(vector)
    obj.rotation_euler = (-V(vector)).to_track_quat('-Z', 'Y').to_euler()
    return obj


def _opening(ctx, name, centre, vector, size, watts, tint):
    """A patch of sky or snow with a soft boundary in both glass and cornea."""
    obj = _area(ctx, name, centre, vector, size, watts, tint)
    light = obj.data
    light.shape = 'ELLIPSE'
    # Cycles gives an area lamp its own 0..1 UVs, including for rays which
    # see its reflection. This survives repositioning or resizing the lamp.
    tree = light.node_tree
    tree.nodes.clear()

    def node(code, x):
        n = tree.nodes.new("ShaderNode"+code)
        n.location = (x, 0)
        return n

    uv = node("TexCoord", -930)
    dist = node("VectorMath", -720)
    dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (.5, .5, 0.)
    tree.links.new(uv.outputs["UV"], dist.inputs[0])
    square = node("Math", -500)
    square.operation = "MULTIPLY"
    for channel in (0, 1):
        tree.links.new(dist.outputs["Value"], square.inputs[channel])
    # Squared radius is uniform over the disk. Keep the centre 4% at
    # full brightness and taper the other 96% with mean 1/2. Normalising
    # by 0.52 preserves integrated power, including in the broad return.
    fade = node("MapRange", -290)
    fade.label = "Soft edge at the cloud"
    fade.interpolation_type = "SMOOTHSTEP"
    fade.clamp = True
    fade.inputs["From Min"].default_value = .01
    fade.inputs["From Max"].default_value = .25
    fade.inputs["To Min"].default_value = 1./.52
    fade.inputs["To Max"].default_value = 0.
    tree.links.new(square.outputs[0], fade.inputs["Value"])
    emitter = node("Emission", -70)
    tree.links.new(fade.outputs["Result"], emitter.inputs["Strength"])
    tree.links.new(emitter.outputs[0], node("OutputLight", 150).inputs["Surface"])
    light["Winter opening"] = "Elliptical UV taper"
    return obj


def tray_return(ctx, scale):
    """Test a fixed soft bounce seen through the wire deck from above the lip."""
    name = "Snow return | Through the wire"
    if not 0. < scale <= 2. or ctx.scene.objects.get(name) is not None:
        raise ValueError("Use a single return under the tray at a strength in (0, 2]")
    # From the nominal throat at (15, 0, 33) mm the centre line passes
    # through the deck at (46.13, -17.77, 4) mm. The actual wires, seeds,
    # post, wing and tray sides cast their own shadows over the light.
    return _opening(ctx, name, (.015, 0., .033), (.219, -.125, -.204),
                    (.214, .136), .36*scale, (.935, .971, 1.))


def openings_in(scene):
    """Report the actual editable daylight sources on disk and after reload."""
    lamps = {}
    for obj in scene.objects:
        if obj.type != 'LIGHT' or not obj.data.get("Winter opening"):
            continue
        data = obj.data
        tree = data.node_tree
        outputs = [n for n in tree.nodes if n.bl_idname == "ShaderNodeOutputLight"]
        if (obj.hide_render or data.shape != 'ELLIPSE' or len(tree.links) != 6
                or len(outputs) != 1 or not outputs[0].inputs["Surface"].is_linked):
            raise ValueError(f"Check the daylight falloff on {obj.name}")
        lamps[obj.name] = dict(origin_m=list(obj.location), extent_m=[data.size, data.size_y],
                               orientation_rad=list(obj.rotation_euler),
                               watts=data.energy, tint=list(data.color))
    return lamps


def eave_in(scene, placement):
    """Measure the real reflector against the bevelled right wall after reopen."""
    lamp = scene.objects[_EAVE]
    light = lamp.data
    matrix = lamp.matrix_world
    expected = V((.035 if placement == "clear" else .063, -.091, .154))
    if (light.shape != 'ELLIPSE' or (matrix.translation-expected).length > .000001
            or abs(light.size-.103) > .000001 or abs(light.size_y-.066) > .000001):
        raise ValueError("Check the fixed eave source and its dimensions")
    # Support of a rotated ellipse along the cabinet's X axis, in metres.
    radius_x = .5*sqrt((matrix[0][0]*light.size)**2+(matrix[0][1]*light.size_y)**2)
    last_x = matrix.translation.x+radius_x
    wall = scene.objects["Right return"].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = wall.data
    front_x = min((wall.matrix_world @ v.co).x for v in mesh.vertices)
    # The control's X ranges can overlap. Intersect the actual bevel with
    # the source plane and find the nearest point in unit-disk coordinates.
    local = matrix.inverted() @ wall.matrix_world
    points = [local @ v.co for v in mesh.vertices]
    nearest = float("inf")
    mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        p, q, r = (points[i] for i in tri.vertices)
        cuts = []
        for a, b in ((p, q), (q, r), (r, p)):
            if a.z == 0. or a.z*b.z < 0.:
                v = a if a.z == 0. else a.lerp(b, a.z/(a.z-b.z))
                cuts.append(V((2.*v.x/light.size, 2.*v.y/light.size_y)))
        for i, a in enumerate(cuts):
            step = cuts[i-1]-a
            s = max(0., min(1., -a.dot(step)/step.length_squared)) if step.length_squared else 0.
            nearest = min(nearest, (a+step*s).length)
    margin = front_x-last_x
    if placement == "clear" and (margin < .004 or nearest <= 1.):
        raise ValueError("Keep the full eave ellipse at least 4 mm forward of the cheek")
    return dict(placement=placement, lamp_max_x_mm=round(last_x*1000., 4),
                side_min_x_mm=round(front_x*1000., 4), x_margin_mm=round(margin*1000., 4),
                side_radius=round(nearest, 6) if nearest < float("inf") else None,
                reaches_side=nearest <= 1.)


def reflected_openings(scene):
    """Direct specular sightlines in the lower 35 mm of both clear slides.

    Sample the flat exterior, avoiding the bevel. Reflect a ray from the
    evaluated lens through each point into the actual lamp's local frame.
    No refraction, surface roughness, vegetation or other blockers here.
    """
    from .cabinet import BIN_EDGES, PANE_X, PANE_BOTTOM

    if scene.get("Study") not in {"garden", "product"}:
        return {}
    lens = scene.camera.matrix_world.translation
    x = PANE_X-.003
    inner, outer = BIN_EDGES
    reflected = {}
    for light in scene.objects:
        if light.type != 'LIGHT' or not light.data.get("Winter opening"):
            continue
        inv = light.matrix_world.inverted()
        rotate = inv.to_3x3()
        width, height = light.data.size, light.data.size_y
        reports = {}
        for side, sign in (("left", 1), ("right", -1)):
            samples = []
            for i in range(13):
                y = sign*(inner+(outer-inner)*i/12)
                for j in range(18):
                    z = PANE_BOTTOM+.001+.002*j
                    p = V((x, y, z))
                    ray = p-lens
                    ray.x = -ray.x
                    origin, axis = inv@p, rotate@ray
                    # The front of a Blender area light points down -Z.
                    if origin.z >= 0. or axis.z <= 1.e-7:
                        continue
                    hit = origin-axis*(origin.z/axis.z)
                    radial = 2.*sqrt((hit.x/width)**2+(hit.y/height)**2)
                    samples.append((radial, y, z))
            if samples:
                nearest, y, z = min(samples)
                reports[side] = dict(radius=round(nearest, 5),
                                     panel_yz_m=[round(y, 5), round(z, 5)],
                                     peak_fraction=round(1.-_smooth(.04, 1., nearest**2), 5),
                                     inside=sum(r < 1. for r, _, _ in samples))
        if reports:
            reflected[light.name] = reports
    return reflected


def _surround(ctx, strength):
    sky = bpy.data.worlds.new("Inspection surround")
    sky.use_nodes = True
    sky.node_tree.nodes["Background"].inputs['Color'].default_value = (.78, .82, .88, 1)
    sky.node_tree.nodes["Background"].inputs['Strength'].default_value = strength
    ctx.scene.world = sky


def _mist(ctx, extinction, forward=.23):
    """Finite damp air inside the clearing. No surface or image-space haze."""
    if extinction <= 0.:
        return
    shader = bpy.data.materials.new("Winter air | Homogeneous scattering")
    shader.use_nodes = True
    tree = shader.node_tree
    tree.nodes.clear()
    scatter = tree.nodes.new("ShaderNodeVolumeScatter")
    scatter.inputs["Color"].default_value = (.86, .932, 1., 1.)
    scatter.inputs["Density"].default_value = extinction
    scatter.inputs["Anisotropy"].default_value = forward
    end = tree.nodes.new("ShaderNodeOutputMaterial")
    end.location.x = 320
    tree.links.new(scatter.outputs["Volume"], end.inputs["Volume"])
    points = [(x, y, z) for z in (-3.4, 17.)
              for x, y in ((-31., -31.), (31., -31.), (31., 31.), (-31., 31.))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)]
    faces.extend((i, (i+1)%4, 4+(i+1)%4, 4+i) for i in range(4))
    data = bpy.data.meshes.new("Winter air | Volume boundary")
    data.from_pydata(points, [], faces)
    data.materials.append(shader)
    data.update()
    layer = bpy.data.objects.new("Winter air | Clearing", data)
    layer.display_type = 'BOUNDS'
    ctx.scene.collection.objects.link(layer)
    ctx.scene.cycles.volume_bounces = 1


def _panorama(world):
    backgrounds = [n for n in world.node_tree.nodes if n.bl_idname == "ShaderNodeBackground"]
    if len(backgrounds) != 1 or not backgrounds[0].inputs['Color'].is_linked:
        raise ValueError("Check the measured winter sky connection")
    return backgrounds[0]


def _sky_energy(world):
    """Luminance of the hemisphere after the optional frost balance."""
    if world["Weather"] != "frost":
        return world["Diffuse radiance"]
    rgb = world["Diffuse radiance RGB"]
    energy = sum(a*b*c for a, b, c in zip(rgb, _FROST_SKY, (.2126, .7152, .0722)))
    if not energy > 0.:
        raise ValueError("The winter sky must provide positive diffuse luminance")
    return energy


def _frost_balance(world):
    """Cool the light from the EXR. The direct sun and snow bounce stay separate."""
    tree = world.node_tree
    bg = _panorama(world)
    socket = bg.inputs["Color"]
    source = socket.links[0].from_socket
    for node in tree.nodes:
        if node.location.x < bg.location.x:
            node.location.x -= 196.
    gain = tree.nodes.new("ShaderNodeVectorMath")
    gain.operation = 'MULTIPLY'
    gain.label = "Diffuse winter sky"
    gain.location = (bg.location.x-196., bg.location.y)
    gain.inputs[1].default_value = _FROST_SKY
    tree.links.new(source, gain.inputs[0])
    tree.links.new(gain.outputs[0], socket)


def _winter_energy(world):
    """Horizontal diffuse return, diameter, direct normal energy and tint."""
    name = world["Weather"]
    target, diameter, watts = SKIES[name]
    if name != "ridge":
        return target, diameter, watts, _FROST_SUN if name == "frost" else (1., .914, .808)
    sky = _sky_energy(world)
    disk = world["Disk horizontal RGB"]
    height = sin(world["Source elevation rad"])
    direct = sum(a*b for a, b in zip(disk, (.2126, .7152, .0722), strict=True))
    if not (sky > 0. and direct > 0. and height > 0. and min(disk) >= 0.
            and world["Disk fraction"] > .99 and 4 <= world["Disk pixels"] < 4096):
        raise ValueError("Check the measured sunrise above the winter garden")
    strength = target/(sky+direct)
    # A horizontal Lambertian white face returns E * sin(elevation) / pi.
    # Recover the normal energy and the colour of the separated light.
    peak = max(disk)
    watts = strength*peak*pi/height
    return strength*sky, diameter, watts, tuple(x/peak for x in disk)


def _winter_sources(scene):
    """Follow the actual connections from the background to the measured EXR."""
    world = scene.world
    sky = _panorama(world)
    panorama = sky.inputs['Color'].links[0].from_node
    if world["Weather"] == "frost":
        gain = panorama
        if (gain.bl_idname != "ShaderNodeVectorMath" or gain.operation != 'MULTIPLY'
                or gain.mute or not gain.inputs[0].is_linked or gain.inputs[1].is_linked
                or (V(gain.inputs[1].default_value)-V(_FROST_SKY)).length > 1.e-6):
            raise ValueError("Check the measured winter sky colour balance")
        panorama = gain.inputs[0].links[0].from_node
    elif world["Weather"] == "ridge":
        split = panorama
        cap = world["Sky ceiling"]
        if (split.bl_idname != "ShaderNodeVectorMath" or split.operation != 'MINIMUM'
                or split.mute or not split.inputs[0].is_linked or split.inputs[1].is_linked
                or not cap > 0. or tuple(split.inputs[1].default_value) != (cap,)*3):
            raise ValueError("Check the measured ceiling on the sunrise background")
        panorama = split.inputs[0].links[0].from_node
        if (panorama.bl_idname != "ShaderNodeTexEnvironment" or not panorama.image
                or panorama.image.name != "rocky_ridge_puresky_4k.exr" or panorama.mute
                or not panorama.inputs['Vector'].is_linked or sky.inputs["Strength"].is_linked
                or split.inputs[0].links[0].from_socket.name != "Color"):
            raise ValueError("Use the original 4K Rocky Ridge EXR")
    transform = panorama.inputs['Vector'].links[0].from_node
    if (panorama.bl_idname != "ShaderNodeTexEnvironment" or panorama.projection != 'EQUIRECTANGULAR'
            or transform.bl_idname != "ShaderNodeVectorRotate" or transform.rotation_type != 'Z_AXIS'
            or transform.invert or transform.inputs["Angle"].is_linked
            or transform.inputs["Center"].is_linked or any(transform.inputs["Center"].default_value)):
        raise ValueError("Check the measured equirectangular sky and its Z rotation")
    if world["Weather"] == "ridge":
        outputs = [node for node in world.node_tree.nodes
                   if node.bl_idname == "ShaderNodeOutputWorld" and node.is_active_output]
        source = transform.inputs["Vector"]
        if (len(outputs) != 1 or not outputs[0].inputs["Surface"].is_linked
                or outputs[0].inputs["Surface"].links[0].from_node != sky
                or sky.mute or transform.mute or not source.is_linked
                or source.links[0].from_node.bl_idname != "ShaderNodeTexCoord"
                or source.links[0].from_socket.name != "Generated"):
            raise ValueError("Keep the measured panorama on the active world output")
    lamps = [o for o in scene.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    if len(lamps) != 1 or lamps[0].hide_render:
        raise ValueError("Expected one visible winter sun")
    return sky, panorama, transform.inputs["Angle"], lamps[0]


def _direction(world, heading):
    elevation = world["Source elevation rad"]
    return V((cos(heading)*cos(elevation), sin(heading)*cos(elevation), sin(elevation)))


def aim_daylight(scene, bearing):
    """Turn the morning sky and its direct light together on the horizontal plane."""
    if "Visit cut" in scene:
        raise ValueError("Keep the authored daylight sweep on the outdoor montage")
    if not -180. <= bearing <= 180.:
        raise ValueError("Choose a sun bearing between -180 and 180 degrees from +X")
    world = scene.world
    _, _, angle, sun = _winter_sources(scene)
    heading = radians(bearing)
    source = _direction(world, heading)
    # Vector Rotate turns the lookup ray into the EXR's original coordinates.
    # Turning the apparent sky to the left turns that ray to the right.
    angle.default_value = world["Source azimuth rad"] - heading
    world["Opening direction"] = tuple(source)
    sun.rotation_euler = (-source).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    return source


def sun_in(scene):
    """Check that the measured sky peak and the direct source have one direction."""
    world = scene.world
    sky, panorama, angle, sun = _winter_sources(scene)
    measured = V(world["Opening direction"]).normalized()
    peak = _direction(world, world["Source azimuth rad"]-angle.default_value)
    key = sun.data
    toward = (sun.rotation_euler.to_matrix() @ V((0., 0., 1.))).normalized()
    name = world["Weather"]
    diffuse, diameter, watts, tint = _winter_energy(world)
    strength = sky.inputs["Strength"].default_value
    effective = _sky_energy(world)*strength
    if ((toward-measured).length > .00001 or (toward-peak).length > .00001 or not key.normalize
            or not isclose(effective, diffuse, rel_tol=1.e-5)
            or not isclose(key.angle, radians(diameter), rel_tol=1.e-5)
            or not isclose(key.energy, watts, rel_tol=1.e-5)):
        raise ValueError("Winter sun and recorded sky no longer agree")
    record = dict(weather=name, direction=list(toward), angle_rad=key.angle,
                  sun_w_m2=key.energy, rgb=list(key.color), diffuse=effective,
                  background=strength, rotation=angle.default_value,
                  environment=panorama.image.name)
    if name == "ridge":
        if (V(key.color)-V(tint)).length > 1.e-6:
            raise ValueError("Check the colour measured from the low solar disk")
        record.update(sky_rgb=list(world["Diffuse radiance RGB"]),
                      disk_rgb=list(world["Disk horizontal RGB"]), pixels=world["Disk pixels"],
                      share=world["Disk fraction"], ceiling=world["Sky ceiling"],
                      elevation=world["Source elevation rad"])
    if name == "frost":
        if (V(key.color)-V(_FROST_SUN)).length > 1.e-6:
            raise ValueError("Check the colour of the low direct source")
        record.update(sky_rgb=list(world["Diffuse radiance RGB"]), gain=list(_FROST_SKY))
        layer = scene.objects.get("Winter air | Clearing")
        if layer:
            nodes = layer.active_material.node_tree.nodes
            air, = (n for n in nodes if n.bl_idname == "ShaderNodeVolumeScatter")
            phase = air.inputs["Anisotropy"]
            if phase.is_linked or not isclose(phase.default_value, _FORWARD, abs_tol=1.e-6):
                raise ValueError("Check the forward scattering of the winter air")
            record.update(anisotropy=phase.default_value, density=air.inputs["Density"].default_value)
    return record


_WINDOW_OFFSET = .08025


def _window_direction():
    # Match the elevation measured in the garden plate. In room coordinates
    # the long shadow of the mullion falls just to the side of the handset.
    height = radians(17.58)
    return V((-1., .686, 0.)).normalized()*cos(height)+V((0., 0., sin(height)))


def _sash(ctx):
    """Keep the original pane visible to camera and glossy surfaces."""
    from .desk import WINDOW
    pane = ctx.room.window
    pane.visible_shadow = False
    # Stand the diffuse source behind both timber rails but just inside the
    # glass. Its 1.21 × 1.81 m aperture fits the 1.33 × 1.93 m opening.
    sky = _area(ctx, "Winter window", WINDOW, (-_WINDOW_OFFSET, 0., 0.),
                (1.21, 1.81), 48., (.826, .928, 1.))
    key = bpy.data.lights.new("Low sun through sash", 'SUN')
    key.normalize = True
    key.energy, key.angle, key.color = 6.35, radians(1.09), (1., .879, .778)
    sun = bpy.data.objects.new(key.name, key)
    ctx.scene.collection.objects.link(sun)
    sun.location = sky.location
    sun.rotation_euler = (-_window_direction()).to_track_quat('-Z', 'Y').to_euler()


def sash_in(scene):
    from .desk import WINDOW
    sky = scene.objects["Winter window"]
    sun = scene.objects["Low sun through sash"]
    toward = (sun.matrix_world.to_3x3() @ V((0., 0., 1.))).normalized()
    front = (sky.matrix_world.to_3x3() @ V((0., 0., -1.))).normalized()
    if (scene.objects["Overcast glazing"].visible_shadow
            or (toward-_window_direction()).length > 1.e-5
            or (front-V((1., 0., 0.))).length > 1.e-5
            or (sky.location-V(WINDOW)+V((_WINDOW_OFFSET, 0., 0.))).length > 1.e-6
            or sky.hide_render or sun.hide_render or sun.data.type != 'SUN'
            or sky.data.shape != 'RECTANGLE' or not sun.data.normalize
            or not isclose(sky.data.size, 1.21, abs_tol=1.e-6)
            or not isclose(sky.data.size_y, 1.81, abs_tol=1.e-6)
            or not isclose(sky.data.energy, 48., abs_tol=1.e-5)
            or not isclose(sun.data.energy, 6.35, abs_tol=1.e-5)
            or not isclose(sun.data.angle, radians(1.09), abs_tol=1.e-6)):
        raise ValueError("Check the placement and energy of the two sources behind the sash")
    return dict(direction=list(toward), angle_rad=sun.data.angle, sun_w_m2=sun.data.energy,
                sun_rgb=list(sun.data.color), sky_w=sky.data.energy, sky_rgb=list(sky.data.color),
                sky_m=list(sky.location), size_m=[sky.data.size, sky.data.size_y])


def light(ctx, look, mist=.014, bounce=1., openings=1., drop=BOUNCE_DROP, low_fill=1.,
          room_return="corner", weather="cloud", room_window="soft", eave=None):
    """The winter key must agree with the bright area of the actual HDRI."""
    if ctx.kind in OUTDOOR:
        if ctx.kind == "portrait":
            centre = V(TAKEOFF) + V((0., 0., .041))
        elif ctx.kind == "flight" and ctx.bird is not None:
            centre = _position(ctx, ctx.frame)
        else:
            centre = V((0., 0., .09))
    else:
        centre = V((0., .05, .09))
    if look in {"neutral", "rake"}:
        _surround(ctx, .21)
        delta = (-.51, -.81, .89) if look == "neutral" else (.96, .18, .24)
        _area(ctx, "Texture check", centre, delta, (.82, .44), 33., (1., .98, .96))
        _area(ctx, "Return card", centre, (-.44, .7, .3), (.60, .75), 6., (.94, .97, 1.))
        return
    if ctx.kind not in OUTDOOR:
        _surround(ctx, .043)
        if room_window == "sash":
            _sash(ctx)
        else:
            _area(ctx, "Winter window", centre, (-1.05, .33, .9),
                  (1.23, 1.85), 68., (.89, .946, 1.))
        _area(ctx, "Lamp through linen", centre, (.63, .28, .34),
              (.36, .34), 5., (1., .733, .492))
        if room_return == "wide":
            _area(ctx, "Opposite wall", centre, (.18, -1.15, .55),
                  (1.55, .79), 5.5, (1., .913, .831))
        elif room_return == "corner":
            # One soft patch of bounced daylight, fixed near the window.
            # Keep the clear glass and the actual reflected fingers intact.
            _opening(ctx, "Corner return", centre, (-.586, -1.134, .643),
                     (.877, .708), 2.67, (1., .956, .879))
        return
    if ctx.garden is None or ctx.scene.world is None:
        raise ValueError("Use the winter HDRI or select neutral/rake for an isolated study")
    if look == "sky":
        return
    frost = weather == "frost"
    _mist(ctx, mist, _FORWARD if frost else .23)
    source = V(ctx.garden.sun).normalized()
    if source.z <= 0:
        raise ValueError("Check sky orientation against the ground plane")
    sky = ctx.scene.world
    sky["Weather"] = weather
    if frost:
        _frost_balance(sky)
    diffuse, diameter, direct, tint = _winter_energy(sky)
    _panorama(sky).inputs["Strength"].default_value = diffuse/_sky_energy(sky)
    label = "Low sun over the ridge" if weather == "ridge" else "Soft break in the cloud"
    key = bpy.data.lights.new(label, 'SUN')
    key.normalize = True
    key.angle, key.energy = radians(diameter), direct
    key.color = tint
    sun = bpy.data.objects.new(key.name, key)
    ctx.scene.collection.objects.link(sun)
    sun.rotation_euler = (-source).to_track_quat('-Z', 'Y').to_euler()
    # The W02 rectangular source made a conspicuous edge in the right
    # chamber and a rectangular catchlight in the bird's near eye.
    _opening(ctx, "Skylight off snow", (-.53, 0., .07), (-.34, -1.03, .32),
             (2.79, 1.12), 5.8, (.848, .932, 1.))
    if bounce > 0.:
        # At a 314 mm drop, the 35 mm lens saw the opposite patch of
        # illuminated snow more directly in the bottom left of the slide.
        _opening(ctx, "White return | Below the lip", (.083, 0., .105),
                 (-.869, .499, -drop), (1.24, .647), 11.6*bounce,
                 (.922, .962, 1.))
    if openings > 0.:
        # Stationary, shared by every outdoor angle. No source on the
        # lens, no flash, no light following the actor or camera.
        twig = V(TAKEOFF) + V((.016, -.008, .053))
        _opening(ctx, "Sky through the alder", twig, (.323, -.316, .28),
                 (.132, .080), .86*openings, (1., .974, .948))
        # Below the dark roof, on the garden side of the glazed bins.
        # The opening at the eave lights the bird from above and beside
        # the camera. The rim of the tray can still cast a real shadow.
        x = -.025 if eave == "clear" else .003
        _opening(ctx, _EAVE, (x, 0., .049),
                 (.06, -.091, .105), (.103, .066), .165*openings,
                 (.916, .961, 1.))
        if low_fill > 0.:
            # A broad reflector outside the other cheek. It sees under
            # the bill at a grazing angle and skims the near curve of the
            # rail. Keep the beam independent of the sensing camera.
            _opening(ctx, "Snow return | Across the rail", (.012, 0., .033),
                     (.076, .220, .005), (.147, .124), .205*openings*low_fill,
                     (.927, .966, 1.))
