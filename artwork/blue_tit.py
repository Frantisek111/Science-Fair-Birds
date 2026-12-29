"""Daybreak's blue tit. Render transparent poses with Blender in a new background session.

The perch runs along X. Its top is the origin. Distances below are millimetres.
The camera looks from -Y, so the bird approaches from screen right, facing -X.
"""
import argparse
import math
from math import cos, sin, sqrt, pi, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Euler, Vector as V


def options():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--frames', default='all', help='all, or comma-separated pose numbers from 0 to 63')
    p.add_argument('--size', type=int, default=512)
    p.add_argument('--samples', type=int, default=16)
    p.add_argument('--device', choices=['CPU', 'GPU'], default='CPU')
    a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
    a.frames = list(range(64)) if a.frames == 'all' else [int(f) for f in a.frames.split(',')]
    if not all(0 <= f < 64 for f in a.frames) or a.samples < 1 or a.size < 96:
        p.error('Choose valid frame numbers, sample count and output size.')
    return a


def clamp(a):
    return min(1.0, max(0.0, a))


def smooth(start, stop, t):
    x = clamp((t - start) / (stop - start))
    return x * x * (3 - 2 * x)


def matrix(pitch=0, turn=0, roll=0):
    return Euler((roll, pitch, turn), 'XYZ').to_matrix()


def colour(code):
    return V(tuple((int(code[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)))


CREAM, WHITE, LEMON, OLIVE, INK, COBALT, MARINE, AZURE, STEEL, TAN, CLAW = map(
    colour, ('F5E9CE', 'FFFDF3', 'FFE049', '9AAB5D', '101C36', '3466AD', '243B61',
             '7EB9E6', '596D82', '9B7C6A', '353039'))
Z = V((0, 0, 1))
Y = V((0, 1, 0))
X = V((1, 0, 0))
UNIT = .01
FIELD = 196.0
CENTER = V((9.8, 0, 31.36))  # toe pivot in the texture is (45%, 66%)


class Surface:
    """One indexed mesh per moving part. Vertex tints are in linear light."""

    def __init__(self):
        self.vertices = []
        self.faces = []
        self.tints = []

    def point(self, co, tint):
        self.vertices.append(tuple(co))
        self.tints.extend((*tint, 1.0))
        return len(self.vertices) - 1

    def link(self, a, b, closed=False):
        for i in range(len(a) if closed else len(a) - 1):
            j = (i + 1) % len(a)
            self.faces.append((a[i], a[j], b[j], b[i]))

    def mesh(self, name, material):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.vertices, [], self.faces)
        data.polygons.foreach_set('use_smooth', [True] * len(self.faces))
        tint = data.color_attributes.new(name='Plumage', type='FLOAT_COLOR', domain='POINT')
        tint.data.foreach_set('color', self.tints)
        data.materials.append(material)
        data.update()
        return data

    def oval(self, centre, radii, tint, slices=32, rings=20):
        def spot(u, z):
            r = sqrt(max(0, 1 - z * z))
            return V(centre) + V((radii[0] * r * cos(u), radii[1] * r * sin(u), radii[2] * z))
        self.skin(spot, lambda _: tint, slices, rings)

    def skin(self, spot, pigment, slices, rings):
        last = []
        for j in range(rings + 1):
            z = sin(pi * ((j + .001) / (rings + .002) - .5))
            ring = []
            for k in range(slices):
                pt = spot(tau * k / slices, z)
                ring.append(self.point(pt, pigment(pt)))
            if last:
                self.link(last, ring, True)
            last = ring

    def tube(self, path, radii, tint, sides=9):
        """Sweep a tapered shaft or toe, transporting the local axes around a bend."""
        last = []
        lateral = Y.copy()
        for i, p in enumerate(path):
            tangent = (path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]).normalized()
            if abs(lateral.dot(tangent)) > .97:
                lateral = X if abs(tangent.x) < .9 else Z
            normal = tangent.cross(lateral).normalized()
            lateral = normal.cross(tangent).normalized()
            ring = []
            for k in range(sides):
                angle = tau * k / sides
                ray = cos(angle) * lateral + sin(angle) * normal
                ring.append(self.point(p + radii[i] * ray, tint))
            if last:
                self.link(last, ring, True)
            last = ring


def material(name, roughness, sheen=0, metallic=0, emissive=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    surface = nodes.get('Principled BSDF')
    swatch = nodes.new('ShaderNodeVertexColor')
    swatch.layer_name = 'Plumage'
    mat.node_tree.links.new(swatch.outputs['Color'], surface.inputs['Base Color'])
    surface.inputs['Roughness'].default_value = roughness
    surface.inputs['Sheen Weight'].default_value = sheen
    surface.inputs['Metallic'].default_value = metallic
    if sheen:
        surface.inputs['Specular IOR Level'].default_value = .105
        texture = nodes.new('ShaderNodeTexNoise')
        texture.inputs['Scale'].default_value = 118
        texture.inputs['Detail'].default_value = 2.4
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .26
        bump.inputs['Distance'].default_value = .0026
        mat.node_tree.links.new(texture.outputs['Fac'], bump.inputs['Height'])
        mat.node_tree.links.new(bump.outputs['Normal'], surface.inputs['Normal'])
    if emissive:
        mat.node_tree.links.new(swatch.outputs['Color'], surface.inputs['Emission Color'])
        surface.inputs['Emission Strength'].default_value = emissive
    return mat


def contours(mesh, point, pigment, number, length, seed):
    """Fine tapered barbs overlap in the growth direction, extending the silhouette."""
    random = Random(seed)
    for _ in range(number):
        u, z = random.uniform(0, tau), random.uniform(-.998, .998)
        p = point(u, z)
        normal = V((p.x * (.48 if length > 3 else .92), p.y, p.z)).normalized()
        comb = V((1, 0, -.26 + .32 * normal.z))
        forward = (comb - normal.dot(comb) * normal).normalized()
        side = normal.cross(forward).normalized()
        forward = (forward + side * random.uniform(-.16, .16)).normalized()
        size = length * random.uniform(.45, 1.3)
        tip = p + size * forward + normal * random.uniform(.06, .46)
        colour_here = pigment(p) * random.uniform(.67, 1.19)
        root = p - normal * .24
        half = root.lerp(tip, .54) + .25 * normal
        w = random.uniform(.035, .105) * size
        a = mesh.point(root, colour_here * .78)
        b = mesh.point(half - w * side, colour_here)
        c = mesh.point(tip, colour_here * 1.2)
        d = mesh.point(half + w * side, colour_here)
        mesh.faces.extend([(a, b, d), (b, c, d)])


def breast():
    mesh = Surface()

    def shape(u, z):
        span = sqrt(1 - z * z)
        back = span * cos(u)
        depth = 1 - .24 * back
        return V((31.8 * back, 17.4 * span * sin(u) * depth, 18.5 * z * depth + 2 * back))

    def pattern(p):
        x, y, z = p
        plumage = LEMON.lerp(CREAM, .46 * smooth(2, 25, x))
        plumage = plumage.lerp(OLIVE, smooth(1, 10, z + x * .06))
        if z < -8:
            plumage = plumage.lerp(INK, .72 * smooth(1.9, .8, abs(y)) * smooth(-17, 3, x))
        throat = smooth(-12, -23, x) * smooth(-8, 1, z)
        return plumage.lerp(INK, throat)

    mesh.skin(shape, pattern, 84, 52)
    contours(mesh, shape, pattern, 6400, 3.85, 37)
    return mesh


def head():
    skull, bill, eyes, glints = Surface(), Surface(), Surface(), Surface()

    def shape(u, z):
        span = sqrt(1 - z * z)
        return V((16.45 * span * cos(u) + 1.1 * z, 14.3 * span * sin(u), z * 14.8))

    def markings(p):
        x, y, z = p
        crest = 7.7 - x * .115 + .56 * cos(.24 * x) + .21 * sin(1.7 * x)
        eye_line = 1.7 - .014 * (x + 5.9) ** 2
        if z > crest:
            return COBALT.lerp(AZURE, .26 * smooth(crest, 14.9, z))
        if z > crest - 2.5:
            return WHITE
        if x > 10 or z < -7.5 + .012 * x ** 2 or abs(z - eye_line) < (1.8 + .075 * (x + 7) + .18 * sin(2 * x)):
            return INK.lerp(MARINE, .26 * smooth(-15, 11, x))
        return WHITE.lerp(CREAM, .53 * smooth(2, -10, z))

    skull.skin(shape, markings, 138, 104)
    contours(skull, shape, markings, 6800, 1.9, 91)
    for side in (-1, 1):
        spot = V((-6.15, side * 12.63, 1.86))
        skull.oval(spot, (3.24, 1.73, 3.04), INK)
        eyes.oval(spot + Y * side * .74, (2.51, 1.75, 2.43), colour('110E11'))
        glints.oval(spot + V((.58, side * 2.36, .77)), (.43, .23, .42), WHITE, 16, 10)
        glints.oval(spot + V((-1, side * 2.32, .21)), (.19, .12, .17), AZURE, 12, 8)
    for upper in (True, False):
        last = []
        for step in range(13):
            t = step / 12
            taper = 1 - .98 * t
            ring = []
            for k in range(17):
                along = pi * k / 16
                depth = (2.68 if upper else -1.68) * sin(along) ** .68
                h = -1.2 - t * 1.25 - .45 * t * t + (0 if upper else -.18)
                co = (-14 - t * (11.7 if upper else 11.36), 3.74 * cos(along) * taper, h + taper * depth)
                ring.append(bill.point(co, INK.lerp(STEEL, (.32 if upper else .5) * taper * sin(along))))
            if last:
                bill.link(last, ring)
            last = ring
    return skull, bill, eyes, glints

def vane(mesh, curve, shade, *, width=.76, steps=14):
    """Sweep both asymmetric sides around the centre shaft of a flight feather."""
    last = []
    for j in range(steps + 1):
        v = j / steps
        half = width * min(.3 + v * 3.2, 1, .012 + sqrt(max(0, 1 - v)) * 2.7)
        row = []
        for u in (-1.0, -.87, -.22, -.035, 0, .036, .74, .82):
            arc = (1 - u * u) * .44 + (.072 if u == 0 else 0)
            p = curve(v, u * half, arc * sin(pi * v) ** .68)
            row.append(mesh.point(p, shade(v, u)))
        if last:
            mesh.link(last, row)
        last = row


def tail(frame):
    mesh = Surface()
    spread = .66 + .66 * smooth(23, 38, frame) - .8 * smooth(43, 53, frame)
    for i in range(12):
        def curve(v, du, h):
            side = (i + du) / 5.5 - 1
            return V(((48 - 3.3 * abs(side)) * v, side * (4 + 9 * v * spread),
                      1.95 * sin(pi * v) + h + side * (1.3 + 4.9 * v) - abs(side) * .85))

        def colour_at(v, u):
            base = MARINE.lerp(COBALT, .22 + .44 * v)
            if u == 0:
                return STEEL
            if u == -1 or u == .82:
                return base.lerp(AZURE, .4 if i in (0, 11) else .16)
            return base * (.86 + .15 * u)
        vane(mesh, curve, colour_at, width=.88)
    return mesh


def wing(frame, side):
    """The same primaries, secondaries and coverts move from a fan to the folded wing.

    Distal feathers lag behind the wrist as it reverses. Near the end the wrist
    goes back, and the outer feathers cross behind the short upper coverts.
    """
    mesh = Surface()
    brake = smooth(24, 39, frame)
    open_wing = 1 - smooth(40, 53, frame)
    phase = tau * (frame / 12.35 + .075) + .05 * side
    strength = 1 - smooth(38, 48, frame)
    stroke = .2 + .98 * strength * sin(phase) + .27 * brake
    lift = strength * cos(phase)
    flex = sin(pi * open_wing)
    speckle = Random(260 + side)

    # Root and tip, laid out on the fully extended wing, then on the flank.
    def sample(band, q, v, arch):
        if band == 0:  # ten long, finger-like primaries
            ax, ay = -17 + 13 * q, 46 - 3 * q
            bx, by = -35 + 71 * q, 80 - 20 * q * q + 14 * sin(pi * (q + .09) * .89)
            fx, fz = -8.5 + 6 * q, 7 - 12 * q
            gx, gz = 47 - 14 * q ** 2 + 1.8 * sin(4 * q), 4.6 - 11.2 * q
        elif band == 1:  # secondaries along the forearm
            ax, ay = -4 - 6 * q, 43 - 30 * q
            bx, by = 36 - 12 * q, 65 - 46 * q
            fx, fz = -4.5 - 7 * q, -3 + 15 * q
            gx, gz = 27 + 10 * sin(pi * q * .83) + 2.7 * q, -7 + 16 * q
        else:  # overlapping layers of blue coverts and the pale wing bar
            reach = (1.0, .74, .54)[band - 2]
            ax, ay = -12 - 5 * q, 13 + 28 * (1 - q)
            bx, by = -25 + 46 * q + 14 * sin(pi * q), 63 - 47 * q
            bx, by = ax + reach * (bx - ax), ay + reach * (by - ay)
            fx, fz = -9 - 9 * sin(q * pi), 2 + 6 * q
            gx = -9 + reach * (17 + 14 * sin(q * pi)) + 6 * q
            gz = -8 + 18 * q + 1.2 * sin(q * pi) + (band - 2) * 1.5
        # The folded primaries follow the narrowing back at the tail.
        x = fx + (gx - fx) * v
        z = fz + (gz - fz) * v + 1.6 * sin(pi * v)
        layer = (.0, .44, .96, 1.47, 1.88)[band]
        y = max(5.5, 18.9 - .007 * (x + 3) ** 2 - .04 * (z - 1.3) ** 2)
        y -= (5.4 if band > 1 else 3.1) * (1 - smooth(.02, .38, v))
        folded = V((x, side * (y + arch + layer), z + .34 * arch))
        # Arch over the leading edge and turn the feathers on the recovery stroke.
        reach = ay + (by - ay) * v - 12
        angle = stroke - .31 * lift * (reach / 78) ** 2
        aft = ax + (bx - ax) * v
        sweep = (reach / 78) ** 2 * (13 * lift - 5 * brake)
        camber = 8.6 + arch + layer + 3.6 * sin(v * pi) - 5.3 * v + .17 * aft * lift
        opened = V((aft + sweep, side * (12 + reach * cos(angle)), camber + reach * sin(angle)))
        # The elbow moves away from the torso before it settles against the back.
        return folded.lerp(opened, open_wing) + flex * V((v * 8, side * (2 + 5 * v), 3 * v))

    for band, count in enumerate((10, 11, 15, 16, 16)):
        for i in range(count):
            variance = speckle.uniform(.88, 1.1)
            length = speckle.uniform(.949, 1.016)
            def curve(v, du, h):
                return sample(band, (i + du) / (count - 1), v * length, h)

            def colour_at(v, u):
                if band == 0:
                    base = STEEL.lerp(MARINE, .52 + .27 * v)
                elif band == 1:
                    base = MARINE.lerp(COBALT, .48 - .16 * v)
                else:
                    base = COBALT.lerp(AZURE, .11 * (band - 1) + .04 * u)
                    if band == 2 and i > 2:
                        base = base.lerp(WHITE, smooth(.78, .93, v) * .95)
                if u == 0:
                    return base.lerp(STEEL, .35) * variance
                if u == -1 or u == .82:
                    return base.lerp(AZURE, .28 if band < 2 else .13) * variance
                return base * (variance * (.84 + .14 * u + .08 * v))
            vane(mesh, curve, colour_at, width=.89 if band < 2 else 1.26, steps=20 if band < 2 else 16)
    return mesh


def feet(body_position, torso, frame):
    flesh, nails = Surface(), Surface()
    for side in (-1, 1):
        extension = smooth(26 + side, 41 + side, frame)
        hip = body_position + torso @ V((2.3, side * 7.6, -8.4))
        toe_base = V((5.5 * side, 1.1 * side, .86))
        ankle = (hip + V((14, side * 1.4, -5.3))).lerp(toe_base, extension)
        heel = hip.lerp(ankle, .43) + V((6.1 * extension, 0, 2.3))
        flesh.tube([hip, heel, ankle], [1.76, 1.32, .91], STEEL, 12)
        flesh.oval(ankle, (1.19, 1.18, 1.03), TAN, 12, 8)
        for digit, (dx, dy) in enumerate([(-7.3, 5.4), (-3.7, 6.1), (.24, 5), (4.8, -5.7)]):
            points = []
            for v in (0, .28, .58, .81, 1):
                grip = smooth(39, 44, frame)
                z = -.16 * v + .27 * sin(tau * v) - grip * (3.15 * v ** 2)
                curled = V((v * (4 + .45 * digit), side * .75 * v, -2 * sin(v * pi)))
                toes = V((dx * v, dy * sin(v * 1.42), z))
                points.append(ankle + curled.lerp(toes, extension))
            flesh.tube(points, [.89, .78, .68, .59, .39], TAN)
            tip = points[-1]
            axis = V((dx * .11, dy * .09, -.66)).normalized()
            nails.tube([tip, tip + axis, tip + axis * 1.13 - Z * 1.04,
                        tip + axis * .56 - Z * 1.89], [.45, .34, .24, .038], CLAW)
    return flesh, nails


def pose(frame):
    # The body settles while the feet remain on the stationary perch.
    braking = smooth(18, 41, frame)
    settled = smooth(43, 56, frame)
    turn = smooth(50, 59, frame)
    impact = math.exp(-((frame - 44.6) / 2.65) ** 2)
    beat = sin(tau * frame / 12.35) * (1 - braking)
    chest = V((2.5 * (1 - braking) + 1.43 * impact, 0, 28.5 - 3.2 * impact + 1 * beat))
    yaw = .69 - .52 * braking - .18 * settled
    pitch = .025 + .53 * braking - .13 * settled - .082 * impact
    body = matrix(pitch, yaw, .07 * beat)
    face = matrix(.04 - .09 * braking - .092 * turn + .065 * impact, yaw + .14 - .48 * turn, -.06 * turn)
    rudder = matrix(pitch + .046 + .18 * braking - .31 * settled + .076 * beat, yaw - .055 * settled)
    return chest, body, face, rudder

def new_scene(args):
    scene = bpy.data.scenes.new('Daybreak')
    scene.render.engine = 'CYCLES'
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.resolution_x = args.size
    scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100
    scene.cycles.device = args.device
    scene.cycles.samples = args.samples
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = .14
    scene.world = bpy.data.worlds.new('Open shade')
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get('Background')
    background.inputs['Color'].default_value = (.61, .75, .83, 1)
    background.inputs['Strength'].default_value = .58

    def add(name, data, position):
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = V(position)
        obj.rotation_euler = (CENTER * UNIT - obj.location).to_track_quat('-Z', 'Y').to_euler()
        return obj

    camera = bpy.data.cameras.new('Side view')
    camera.type = 'ORTHO'
    camera.ortho_scale = FIELD * UNIT
    scene.camera = add('Camera', camera, (CENTER.x * UNIT, -6.4, CENTER.z * UNIT))
    # A slightly elevated view shows the crown and back. Keep the dowel
    # tangent at exactly (0.45, 0.66), independent of this camera angle.
    elevation = .148
    forward = V((0, cos(elevation), -sin(elevation)))
    up = V((0, sin(elevation), cos(elevation)))
    scene.camera.location = (X * CENTER.x + up * CENTER.z) * UNIT - forward * 6.4
    scene.camera.rotation_euler = forward.to_track_quat('-Z', 'Y').to_euler()
    lights = [
        ('Sunlight on feather edges', (2.3, 1.8, 2.45), (1, .73, .4), 265, 1.46),
        ('Soft sky', (-1.6, -2.35, 2.88), (.94, .97, 1), 141, 2.9),
        ('Bamboo reflection', (.4, -1.6, -1.42), (1, .8, .57), 19, 2.2)
    ]
    for name, pos, colour_rgb, power, size in lights:
        lamp = bpy.data.lights.new(name, 'AREA')
        lamp.shape = 'DISK'
        lamp.size, lamp.color, lamp.energy = size, colour_rgb, power
        add(name, lamp, pos)
    return scene


def render(args):
    scene = new_scene(args)
    down = material('Down', .72, .048)
    flight = material('Vaned feathers', .6, .025)
    horn = material('Bill and toes', .42)
    iris = material('Eye', .15, metallic=.09)
    bright = material('Catch light', .21, emissive=1.3)
    parts = {}

    def set_part(name, model, mat, origin, rotation):
        if name in parts:
            obj = parts[name]
            if model is not None:
                previous = obj.data
                obj.data = model.mesh(name, mat)
                bpy.data.meshes.remove(previous)
        else:
            obj = bpy.data.objects.new(name, model.mesh(name, mat))
            scene.collection.objects.link(obj)
            obj.scale = (UNIT,) * 3
            parts[name] = obj
        obj.location = origin * UNIT
        obj.rotation_euler = rotation.to_euler()

    args.output.mkdir(parents=True, exist_ok=True)
    still_head = head()
    still_breast = breast()
    for idx, f in enumerate(args.frames):
        chest, torso, face, rudder = pose(f)
        set_part('Body', still_breast if not idx else None, down, chest, torso)
        neck = chest + torso @ V((-19.2, 0, 12.35))
        for name, model, mat in zip(('Head', 'Bill', 'Iris', 'Glints'), still_head, (down, horn, iris, bright)):
            set_part(name, model if not idx else None, mat, neck, face)
        set_part('Tail', tail(f), flight, chest + torso @ V((20, 0, 2)), rudder)
        for side in (-1, 1):
            set_part('Wing ' + str(side), wing(f, side), flight, chest, torso)
        leg, toes = feet(chest, torso, f)
        set_part('Legs', leg, horn, V((0, 0, 0)), matrix())
        set_part('Claws', toes, horn, V((0, 0, 0)), matrix())
        scene.view_layers[0].update()
        if not idx:
            print('Daybreak triangles', sum(len(p.data.loop_triangles) for p in parts.values()), flush=True)
        scene.render.filepath = str((args.output / f'frame-{f:02d}.png').resolve())
        print('Daybreak frame', f, 'of 63', flush=True)
        bpy.ops.render.render(write_still=True, scene=scene.name)


if __name__ == '__main__':
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use a new Blender background session with --factory-startup.')
    render(options())
