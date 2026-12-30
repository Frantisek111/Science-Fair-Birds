"""Sky radiometry and sparse snow, all keyed on absolute study pictures."""
from math import atan2, cos, exp, floor, pi, sin, tau
from random import Random

import bpy
import numpy as np
from mathutils import Vector

from .branch import Batch, UP
from .contract import GROUND


def _measure(image):
    """Average a 1.4° patch, avoiding hot pixels and the edited lower hemisphere."""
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
    bins = y.reshape(height//32, 16, width//16, 16).mean(axis=(1, 3))
    j, i = np.unravel_index(bins.argmax(), bins.shape)
    # Cycles looks up u = .5 - atan2(y, x)/tau and v = .5 + elevation/pi.
    azimuth = pi - tau*(i+.5)/bins.shape[1]
    elevation = .5*pi*(j+.5)/bins.shape[0]
    # Cosine-weighted horizontal irradiance divided by pi, in radiance units.
    angles = (np.arange(height//2)+.5)*pi/height
    diffuse = np.average(y.mean(axis=1), weights=np.sin(angles)*np.cos(angles))
    if diffuse <= 0:
        raise ValueError("No diffuse light in " + image.name)
    return float(azimuth), float(elevation), float(diffuse)


def world(g):
    path = g.lib.find("snow_field_puresky", (".exr",))
    image = bpy.data.images.load(str(path), check_existing=True)
    source, elevation, diffuse = _measure(image)
    heading = atan2(.64, .75)
    sun = Vector((cos(heading)*cos(elevation), sin(heading)*cos(elevation), sin(elevation)))
    sky = bpy.data.worlds.new("Winter  •  Snow field, morning break")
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
    tree.links.new(env.outputs["Color"], light.inputs["Color"])
    tree.links.new(light.outputs[0], output.inputs["Surface"])
    # An unoccluded horizontal white diffuse swatch receives 0.70 from sky alone.
    light.inputs["Strength"].default_value = .70/diffuse
    sky["Source azimuth rad"] = source
    sky["Source elevation rad"] = elevation
    sky["Diffuse radiance"] = diffuse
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


def _showers(g, group, shapes, rng, samples):
    # One world-space population for all cameras. Leave room at the feeder,
    # through the flight corridor and in front of the moving front lens.
    regions = ((39, -3.4, -1.78, -2.0, 1.65), (98, -1.78, 2.8, -2.5, 3.2),
               (191, -8.8, 9.4, -5.3, 10.2))
    low, high = GROUND-.48, 4.7
    span = high-low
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
            first = floor((low-z+speed*samples[0][1])/span)+1
            last = floor((high-z+speed*samples[-1][1])/span)
            for cycle in range(first, last+1):
                obj = _particle(group, shapes[i % len(shapes)], f"Snow  •  Drift {band+1}", r, phase)
                for frame, t in samples:
                    drift = .059*sin(1.3*t) + .032*sin(3.2*t+phase)
                    slip = .049*cos(1.1*t+phase) - .019*sin(2.4*t)
                    obj.location = (x+drift, y+slip, z+cycle*span-speed*t)
                    obj.rotation_euler.x = phase + 2.9*t + .39*sin(2.1*t+phase)
                    obj.keyframe_insert("location", frame=frame)
                    obj.keyframe_insert("rotation_euler", index=0, frame=frame)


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
