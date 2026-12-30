"""Sky radiometry and sparse snow, all keyed on absolute study pictures."""
from math import atan2, cos, exp, floor, pi, sin, tau
from random import Random

import bpy
import numpy as np
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils import Vector

from .branch import Batch, UP
from .contract import GROUND, PROOF


def _upper(image):
    """Linear RGB and luminance above the horizon, excluding the edited lower half."""
    width, height = image.size
    if (width, height) != (4096, 2048) or not image.is_float:
        raise ValueError(f"Expected a linear 4K equirectangular EXR, got {image.name}")
    raw = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(raw)
    # Blender pixels start at the lower left. Work in scene-linear Rec.709.
    rgb = raw.reshape(height, width, -1)[height//2:, :, :3]
    y = np.einsum("ijk,k->ij", rgb, np.array((.2126, .7152, .0722), dtype=np.float32))
    if not np.isfinite(y).all() or y.max() <= 0:
        raise ValueError("Invalid sky radiance in " + image.name)
    return rgb, y


def _measure(image):
    """Average a 1.4° patch, avoiding hot pixels in the overcast sky."""
    width, height = image.size
    rgb, y = _upper(image)
    bins = y.reshape(height//32, 16, width//16, 16).mean(axis=(1, 3))
    j, i = np.unravel_index(bins.argmax(), bins.shape)
    # Cycles looks up u = .5 - atan2(y, x)/tau and v = .5 + elevation/pi.
    azimuth = pi - tau*(i+.5)/bins.shape[1]
    elevation = .5*pi*(j+.5)/bins.shape[0]
    # Cosine-weighted horizontal irradiance divided by pi, in radiance units.
    angles = (np.arange(height//2)+.5)*pi/height
    weights = np.sin(angles)*np.cos(angles)
    diffuse = np.average(y.mean(axis=1), weights=weights)
    # Keep a colour measurement as well. A change to the diffuse sky
    # chromaticity needs the luminance of the filtered hemisphere.
    channels = np.average(rgb.mean(axis=1, dtype=np.float64), axis=0, weights=weights)
    if diffuse <= 0 or not np.isfinite(channels).all():
        raise ValueError("No diffuse light in " + image.name)
    return float(azimuth), float(elevation), float(diffuse), tuple(map(float, channels))


def _sunrise(image):
    """Transfer the measured bright core to one editable low sun, once."""
    rgb, y = _upper(image)
    rows, w = y.shape
    step = tau/w
    j, i = np.unravel_index(y.argmax(), y.shape)
    # Estimate the cloud radiance just outside the disk. Use a local
    # patch with horizontal wrap so a seam never cuts the measurement.
    dy, dx = np.mgrid[-26:27, -26:27]
    d = (dx*cos((j+.5)*step))**2+dy**2
    annulus = (d >= (1.2*pi/180./step)**2) & (d < (1.9*pi/180./step)**2)
    annulus &= (j+dy >= 0) & (j+dy < rows)
    ring = rgb[j+dy[annulus], (i+dx[annulus]) % w].max(axis=1)
    cap = float(np.float32(2.*np.percentile(ring, 95)))
    if not 0. < cap < y[j, i]:
        raise ValueError("Check the original unclipped Rocky Ridge sun")

    # The world shader takes the component-wise minimum with this same
    # ceiling. Only integrate what it removes. At this resolution one
    # pixel spans 0.08789 degrees along the equator.
    jj, ii = np.nonzero(np.any(rgb > cap, axis=2))
    if not 4 <= len(jj) < 4096:
        raise ValueError("Check the extent of the low sun in the 4K environment")
    excess = np.maximum(0., rgb[jj, ii].astype(np.float64)-cap)
    a, e = pi-(ii+.5)*step, (jj+.5)*step
    rays = np.column_stack((np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)))
    flux = (excess @ np.array((.2126, .7152, .0722)))*np.cos(e)
    axis = flux @ rays
    axis /= np.linalg.norm(axis)
    share = float(flux[(rays @ axis) >= cos(pi/90.)].sum()/flux.sum())
    source = atan2(axis[1], axis[0])
    elevation = atan2(axis[2], np.hypot(*axis[:2]))
    if not (share > .99 and 0. < elevation < pi/12.):
        raise ValueError(f"Check the isolated low sun, {share=}, {elevation=}")

    # For equal angular pixels, horizontal response weights the sky
    # by its solid angle and angle of incidence. A matte white surface
    # returns this weighted mean. Store what the disk alone contributed.
    lat = (np.arange(rows)+.5)*step
    weights = np.sin(lat)*np.cos(lat)
    total = np.average(rgb.mean(axis=1, dtype=np.float64), axis=0, weights=weights)
    disk = (weights[jj] @ excess)/(w*weights.sum())
    channels = total-disk
    if not (np.all(channels > 0) and np.all(disk >= 0) and disk.max() > 0):
        raise ValueError("Invalid sunrise separation")
    diffuse = float(channels @ np.array((.2126, .7152, .0722)))
    return ((source, elevation, diffuse, tuple(map(float, channels))),
            {"Disk horizontal RGB": tuple(map(float, disk)),
             "Disk pixels": len(jj), "Disk fraction": share, "Sky ceiling": cap})


def world(g, *, ridge=False):
    slug = "rocky_ridge_puresky" if ridge else "snow_field_puresky"
    path = g.lib.find(slug, (".exr",))
    image = bpy.data.images.load(str(path), check_existing=True)
    readings, disk = _sunrise(image) if ridge else (_measure(image), None)
    source, elevation, diffuse, channels = readings
    heading = atan2(.64, .75)
    sun = Vector((cos(heading)*cos(elevation), sin(heading)*cos(elevation), sin(elevation)))
    title = "Rocky Ridge" if ridge else "Snow field, morning break"
    sky = bpy.data.worlds.new("Winter  •  "+title)
    sky.use_nodes = True
    g.ctx.scene.world = sky
    tree = sky.node_tree
    tree.nodes.clear()
    coords = tree.nodes.new("ShaderNodeTexCoord")
    rotate = tree.nodes.new("ShaderNodeVectorRotate")
    env = tree.nodes.new("ShaderNodeTexEnvironment")
    light = tree.nodes.new("ShaderNodeBackground")
    output = tree.nodes.new("ShaderNodeOutputWorld")
    for i, node in enumerate((coords, rotate, env, light, output)):
        node.location = (290*(i-3), 0)
    rotate.rotation_type = 'Z_AXIS'
    rotate.inputs["Angle"].default_value = source-heading
    env.image = image
    env.projection = 'EQUIRECTANGULAR'
    tree.links.new(coords.outputs["Generated"], rotate.inputs["Vector"])
    tree.links.new(rotate.outputs["Vector"], env.inputs["Vector"])
    colour = env.outputs["Color"]
    if disk:
        for key, value in disk.items():
            sky[key] = value
        ceiling = tree.nodes.new("ShaderNodeVectorMath")
        ceiling.operation = 'MINIMUM'
        ceiling.label = "Separate measured solar disk"
        ceiling.inputs[1].default_value = (disk["Sky ceiling"],)*3
        ceiling.location = light.location.copy()
        light.location.x += 220.
        output.location.x += 220.
        tree.links.new(colour, ceiling.inputs[0])
        colour = ceiling.outputs[0]
    tree.links.new(colour, light.inputs["Color"])
    tree.links.new(light.outputs[0], output.inputs["Surface"])
    # An unoccluded horizontal white diffuse swatch receives 0.70 from sky alone.
    light.inputs["Strength"].default_value = .70/diffuse
    sky["Source azimuth rad"] = source
    sky["Source elevation rad"] = elevation
    sky["Diffuse radiance"] = diffuse
    sky["Diffuse radiance RGB"] = channels
    sky["Opening direction"] = tuple(sun)
    print("V11 sky", image.name, "toward", tuple(sun), "strength", .70/diffuse)
    return sun


def _crystal(material, aspect):
    shape = Batch()
    shape.oval(Vector((0, 0, 0)), (1., .86, aspect), sides=6, rings=3, rough=.22)
    if aspect > .5:
        shape.oval(Vector((.46, -.24, .24)), (.62, .53, .42), sides=6, rings=2, rough=.18)
    data = bpy.data.meshes.new("Snow  •  Broken plate")
    data.from_pydata(shape.verts, [], shape.faces)
    data.materials.append(material)
    return data


def _particle(group, mesh, name, radius, phase):
    obj = bpy.data.objects.new(name, mesh)
    group.objects.link(obj)
    obj.scale = (radius,)*3
    obj.rotation_euler = (phase, phase*.83, phase*.41)
    return obj


def _linear_air(obj):
    # Auto handles can depend on keys beyond a still's shutter handles.
    anim = obj.animation_data
    bag = action_get_channelbag_for_slot(anim.action, anim.action_slot)
    for curve in bag.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'LINEAR'


def _air_interval(g, samples):
    """Keep the same passes even above the frame in every landing study."""
    start, stop = samples[0][1], samples[-1][1]
    if g.ctx.first <= PROOF[1] and g.ctx.last >= PROOF[0]:
        # Enclose one picture of camera handles, two of shutter protection
        # and the surrounding absolute eight-picture sampling intervals.
        start = min(start, g.seconds((PROOF[0]-3)//8*8))
        stop = max(stop, g.seconds((PROOF[1]+3+7)//8*8))
    return start, stop


def _showers(g, group, shapes, rng, samples):
    # One world-space population for all cameras. Leave room at the feeder,
    # through the flight corridor and in front of the moving front lens.
    regions = ((39, -3.4, -1.78, -2.0, 1.65), (98, -1.78, 2.8, -2.5, 3.2),
               (191, -8.8, 9.4, -5.3, 10.2))
    low, high = GROUND-.48, 4.7
    span = high-low
    start, stop = _air_interval(g, samples)
    for band, (count, left, right, near, far) in enumerate(regions):
        for i in range(count):
            x, y = rng.uniform(left, right), rng.uniform(near, far)
            if (-2.03 < x < .70 and -.59 < y < .56 or
                    -3.18 < x < -1.52 and -1.6 < y < -.49):
                continue
            phase = rng.random()*tau
            z = rng.uniform(low, high)
            r = rng.uniform(.00052, .0019)
            speed = rng.uniform(.31, .75)
            # Each crossing has a separate object. No single-frame wrap
            # across the camera or long motion vector during the shutter.
            first = floor((low-z+speed*start)/span)+1
            last = floor((high-z+speed*stop)/span)
            for cycle in range(first, last+1):
                obj = _particle(group, shapes[i % len(shapes)], f"Snow  •  Drift {band+1}", r, phase)
                for frame, t in samples:
                    drift = .059*sin(1.3*t) + .032*sin(3.2*t+phase)
                    slip = .049*cos(1.1*t+phase) - .019*sin(2.4*t)
                    obj.location = (x+drift, y+slip, z+cycle*span-speed*t)
                    obj.rotation_euler.x = phase + 2.9*t + .39*sin(2.1*t+phase)
                    obj.keyframe_insert("location", frame=frame)
                    obj.keyframe_insert("rotation_euler", index=0, frame=frame)
                _linear_air(obj)


def _air_samples(g):
    """Split whole eight-picture intervals on the global clock before cropping."""
    first, last = g.ctx.first-2, g.ctx.last+2
    knots = {}

    def split(a, b):
        ta, tb = g.seconds(a), g.seconds(b)
        m = (a+b)//2
        # Refine for flutter at speed and for curvature in the time ramps.
        if b-a > 1 and (tb-ta > .125 or abs(g.seconds(m)-.5*(ta+tb)) > .0002):
            split(a, m)
            split(m, b)
        elif b > first and a < last:
            knots[a], knots[b] = ta, tb

    for frame in range(first//8*8, last, 8):
        split(frame, frame+8)
    return sorted(knots.items())


def _snow_mesh(material, seed, large):
    """One broken aggregate or six fine plates sharing a small pocket of air."""
    rng = Random(seed)
    mesh = Batch()
    if large:
        # Overlap the three lobes, exposing different, chipped rims.
        plates = [(Vector((0., 0., 0.)), .00195)]
        for sign in (-1, 1):
            p = Vector((sign*.00165, rng.uniform(-.0009, .0009), sign*.00035))
            plates.append((p, rng.uniform(.00108, .00148)))
    else:
        plates = []
        for _ in range(6):
            angle, r = rng.random()*tau, .17*rng.random()**.5
            p = Vector((r*cos(angle), r*sin(angle), rng.uniform(-.41, .41)))
            plates.append((p, rng.uniform(.00108, .00152)))
    for p, r in plates:
        axis = Vector((rng.uniform(-.79, .79), rng.uniform(-.79, .79), 1.))
        mesh.oval(p, (r, .84*r, rng.uniform(.34, .62)*r), axis,
                  sides=6, rings=2, rough=.26)
    data = bpy.data.meshes.new("Snow  •  Loose aggregate" if large else "Snow  •  Fine plates")
    data.from_pydata(mesh.verts, [], mesh.faces)
    data.materials.append(material)
    return data


def _crossing(group, shapes, seed, large, bank, scale, z, speed, samples):
    """A distinct pass from above the canopy to below the ground."""
    rng = Random(seed)
    u = rng.uniform(-1., 1.)
    v = rng.triangular(-1., 1.)*(.72+.28*cos(5.*u))
    # Allow for 0.21 m of rotated mesh and the entire gust. The first
    # band stays at Y > .72 m and X > -.55 m, the second at X > .82 m.
    if bank:
        x, y = .38+.53*u+.09*v, 1.40-.26*u+.13*v
    else:
        x, y = 1.52-.26*u-.14*v, -.31+.92*u+.11*v
    phase = rng.random()*tau
    spin = rng.choice((-1., 1.))*rng.uniform(.86, 2.45)
    obj = _particle(group, rng.choice(shapes), "Snow  •  "+seed, scale, 0.)
    for frame, t in samples:
        wind = 1.03*t+.7*x-.46*y
        drift = .067*sin(wind)+.021*cos(2.4*t+phase)
        slip = .056*sin(.9*wind-.48)+.018*sin(3.2*t+phase)
        obj.location = (x+drift, y+slip, z-speed*t)
        obj.keyframe_insert("location", frame=frame)
        if large:
            obj.rotation_euler.x = .44*sin(4.1*t+phase)+.17*cos(wind)
            obj.rotation_euler.z = phase+spin*t
            obj.keyframe_insert("rotation_euler", index=0, frame=frame)
        else:
            obj.rotation_euler.z = phase+.16*sin(1.7*t+phase)
        obj.keyframe_insert("rotation_euler", index=2, frame=frame)
    _linear_air(obj)


def _flurries(g):
    group = g.group("06b  •  Passing snow")
    samples = _air_samples(g)
    start, stop = _air_interval(g, samples)
    low, high = GROUND-.80, 5.1
    span = high-low
    channels = 0
    for large, label, variants, rate, count in (
            (False, "Plates", 9, .54, (48, 40)),
            (True, "Cluster", 5, .92, (26, 20))):
        shapes = [_snow_mesh(g.ice, f"{label} {i}", large) for i in range(variants)]
        for side, n in zip(("Bank", "Fir"), count, strict=True):
            for i in range(n):
                name = f"{side} {label} {i+1:02d}"
                rng = Random(name)
                scale = rng.uniform(.86, 1.17)
                speed = rate*scale + rng.uniform(-.09, .11)
                z = rng.uniform(low, high)
                first = floor((low-z+speed*start)/span)+1
                last = floor((high-z+speed*stop)/span)
                for cycle in range(first, last+1):
                    _crossing(group, shapes, f"{name} {cycle:+d}", large, side == "Bank",
                              scale, z+cycle*span, speed, samples)
                    channels += 5 if large else 4
    group["Air samples per pass"] = len(samples)
    group["Passes"] = len(group.objects)
    group["Scalar keys"] = channels*len(samples)


def flakes(g):
    group = g.group("06  •  Snow in still air")
    shapes = [_crystal(g.ice, aspect) for aspect in (.28, .54, .74)]
    # Exact picture keys plus two shutter handles even on isolated stills.
    samples = [(f, g.seconds(f)) for f in range(g.ctx.first-2, g.ctx.last+3)]
    _showers(g, group, shapes, Random(5029), samples)

    # Start on the distal crust at release. Linear drag limits terminal
    # speed and the grains separate from the springing tip under gravity.
    rng = Random(231)
    times = [(f, max(0., t)) for f, t in samples]
    for i in range(13):
        position = g.shed + Vector((rng.uniform(-.0014, .0014), rng.uniform(-.001, .001), .001))
        velocity = Vector((rng.uniform(-.17, .01), rng.uniform(-.09, .04), rng.uniform(.08, .27)))
        terminal = rng.uniform(.55, 1.32)
        drag = terminal/9.81
        obj = _particle(group, shapes[i % len(shapes)], "Willow  •  Released ice",
                        rng.uniform(.00022, .00063), rng.random()*tau)
        for frame, t in times:
            response = drag*(1-exp(-t/drag))
            obj.location = position + (velocity+UP*terminal)*response - UP*(terminal*t)
            obj.keyframe_insert("location", frame=frame)

    _flurries(g)
