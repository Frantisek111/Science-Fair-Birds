"""Native geometry and light for the Daybreak miniature. Z up, camera on -Y."""
from math import sin, cos, pi, tau, radians
from random import Random

import bpy
from mathutils import Vector as V

scene = bpy.context.scene
palette = {}


def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def obj(name, data=None, parent=None, pos=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.parent = parent
    o.location = pos
    if data is None:
        o.empty_display_size = .08
    return o


def rgb(code):
    return tuple((v / 255)**2.2 for v in bytes.fromhex(code))


def paint(name, code, metal=0, rough=.45, texture=0, glow=0):
    m = bpy.data.materials.new(name)
    palette[name] = m
    m.use_nodes = True
    c = (*rgb(code), 1)
    m.diffuse_color = c
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    p = nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = c
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Emission Color"].default_value = c
    p.inputs["Emission Strength"].default_value = glow
    if texture:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = (-600, 0)
        noise.inputs["Scale"].default_value = texture
        if name == "Cedar":
            mapping = nodes.new("ShaderNodeMapping")
            mapping.location = (-900, 0)
            mapping.inputs["Scale"].default_value = (1, 16, 5)
            coord = nodes.new("ShaderNodeTexCoord")
            coord.location = (-1100, 0)
            link(coord.outputs["Object"], mapping.inputs[0])
            link(mapping.outputs[0], noise.inputs[0])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.location = (-330, 300)
        for e, value, factor in zip(ramp.color_ramp.elements, (.29, .71),
                                    (.36 if name == "Cedar" else .70, 1.15)):
            e.position = value
            e.color = (*[v * factor for v in c[:3]], 1)
        link(noise.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], p.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.location = (-310, -200)
        bump.inputs["Strength"].default_value = .24
        bump.inputs["Distance"].default_value = .008
        link(noise.outputs[0], bump.inputs["Height"])
        link(bump.outputs[0], p.inputs["Normal"])
    return m


def mesh(name, vs, fs, mat, parent=None, pos=(0, 0, 0), bevel=0, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vs, [], fs)
    data.update()
    data.materials.append(palette[mat])
    o = obj(name, data, parent, pos)
    if smooth:
        data.polygons.foreach_set('use_smooth', [True]*len(fs))
    if bevel:
        b = o.modifiers.new("Polished edges", 'BEVEL')
        b.width, b.segments = bevel, 3
        o.modifiers.new("Face normals", 'WEIGHTED_NORMAL')
    return o


def surface(name, rings, mat, parent=None, pos=(0, 0, 0), loop=False, **kwargs):
    n, m = len(rings[0]), len(rings)
    faces = []
    for i in range(m if loop else m-1):
        for j in range(n):
            a, b = i*n, ((i+1) % m)*n
            k = (j+1) % n
            faces.append((a+j, a+k, b+k, b+j))
    if not loop:
        faces.extend([tuple(reversed(range(n))), tuple(range((m-1)*n, m*n))])
    return mesh(name, sum(rings, []), faces, mat, parent, pos, **kwargs)


def angles(n):
    return [tau*i/n for i in range(n)]


def oval(name, pos, size, mat, parent=None, taper=0, n=24):
    x, y, z = size
    rings = []
    for i in range(n//2+1):
        a = (2*i/(n//2)-1)*1.565
        r = cos(a)*(1 + taper*sin(a))
        rings.append([(x*r*cos(t), y*r*sin(t), z*sin(a)) for t in angles(n)])
    return surface(name, rings, mat, parent, pos)


def box(name, pos, size, mat, parent=None, bevel=.01):
    x, y, z = (s/2 for s in size)
    return surface(name, [[(-x,-y,h), (x,-y,h), (x,y,h), (-x,y,h)]
                          for h in (-z,z)], mat, parent, pos, bevel=bevel, smooth=False)


def strand(name, points, width, mat, parent=None, radii=None):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = '3D'
    data.bevel_depth = width
    data.bevel_resolution = 2
    data.resolution_u = 4
    s = data.splines.new('BEZIER')
    s.bezier_points.add(len(points)-1)
    for i, (p, v) in enumerate(zip(s.bezier_points, points)):
        p.co = v
        p.handle_left_type = p.handle_right_type = 'AUTO'
        if radii:
            p.radius = radii[i]
    data.materials.append(palette[mat])
    return obj(name, data, parent)


def ring(parent, radius, width, depth, y, mat):
    rings = [[(r*sin(t), h+y, r*cos(t)) for t in angles(192)]
             for r,h in [(radius-width/2,-depth/2), (radius+width/2,-depth/2),
                         (radius+width/2,depth/2), (radius-width/2,depth/2)]]
    return surface("Turned "+mat, rings, mat, parent, loop=True,
                   bevel=min(width,depth)*.24)


def dial():
    group("03 | Horology")
    axis = obj("24 hours")
    paint("Enamel","104846",.38,.22,46)
    paint("Brass","e6a543",.85,.26,130)
    paint("Gilt","ffdf83",.72,.24,100,.12)
    paint("Ivory","fff3c9",.2,.33,0,.54)
    ring(axis, 2, .53, .24, 0, "Brass")
    ring(axis, 2, .44, .06, -.118, "Enamel")
    for r in (1.755, 1.80, 2.094, 2.225):
        ring(axis, r, .023, .034, -.153, "Gilt")
    for i,t in enumerate(angles(240)):
        def mark(r, y, w, d, h, m):
            o = box("Division", (r*sin(t), y, r*cos(t)), (w,d,h), m, axis, .004)
            o.rotation_euler.y = t
        mark(2.267, 0, .023, .197, .024, "Brass")
        if i%2 == 0:
            mark(2.16,-.152,.016,.018,.104 if i%10==0 else .045,"Gilt")
        if i%10:
            continue
        if i%60:
            mark(1.97,-.158,.039,.034,.174,"Ivory" if i%30==0 else "Gilt")
            continue
        data = bpy.data.curves.new("Hour", "FONT")
        data.body = f"{i//10:02d}"
        data.align_x = data.align_y = 'CENTER'
        data.size, data.extrude, data.bevel_depth = .31, .007, .003
        data.materials.append(palette["Ivory"])
        o = obj(data.body, data, axis, (1.95*sin(t),-.16,1.95*cos(t)))
        o.rotation_euler.x = pi/2
    return axis


def woods():
    group("05 | Forest layers")
    rng = Random(954)
    paint("Sky","ffdfa3",glow=1.5)
    paint("Mist","87b9ae",glow=.56)
    paint("Firs","326e67",glow=.31)
    paint("Pine","103c3b",glow=.19)
    paint("Bark","432b23",texture=5)
    paint("Leaf","6b983c",texture=12)
    paint("Sunspots","ffda76",glow=3)
    box("Dawn", (0,24,1), (160,1,100), "Sky", bevel=0)
    for y,mat in [(19,"Mist"),(14,"Firs"),(10,"Pine")]:
        for i in range(-29,30):
            x = i*1.35
            z = (y-16)*.64+2*sin(.34*x+y)+rng.uniform(-1.6,1.6)
            rings = []
            for k in reversed(range(10)):
                r = .18+.14*k
                for factor,h in [(1,-.65),(.58,.13)]:
                    rings.append([(r*factor*cos(t),r*factor*sin(t),-k*.52+h+rng.uniform(-.17,.17))
                                  for t in angles(15)])
            surface("Fir", rings, mat, pos=(x,y,z), smooth=False)
        for x in range(-32,33,4):
            h = (y-16)*.54+1.6*sin(.4*x+y)-2
            oval("Wooded ridge",(x,y-.3,h-10),(rng.uniform(6,10),1.3,10),mat,n=24)
            for _ in range(9):
                oval("Canopy",(x+rng.uniform(-2,2),y-.6,h-1.24+rng.uniform(-.5,.5)),
                     (rng.uniform(.6,1.3),.8,rng.uniform(.7,1.4)),mat,n=10)
    for i in range(120):
        x,y,z = rng.uniform(-17,17),rng.uniform(6,9),rng.uniform(-7,6)
        r = rng.uniform(.025,.107)
        oval("Glint", (x,y,z), (r,r,r), "Sunspots", n=8)
    for x,y,z in [(-7,4,0),(7,5,-1),(-4.4,6,3),(5.5,4,3),(-5,-2,3),(-9,-2,-1)]:
        strand("Sapling", [(x-.7,y,-12),(x,y,z),(x+1,y,9)],.18,"Bark")
        for s in (-1,1):
            strand("Bough", [(x,y,z),(x+s,y,z+.5),(x+2*s,y,z+.6)],
                   .077,"Bark",radii=[1,.72,.08])
            for i in range(25):
                a = rng.uniform(.1,2.1)
                leaf = oval("Leaf",(x+s*a,y+rng.uniform(-.3,.3),z+.36*a),
                            (.12,.05,.33),rng.choice(["Pine","Leaf","Firs"]),n=10)
                leaf.rotation_euler = (rng.random(),rng.uniform(-2,2),rng.random())


def light(name, pos, target, power, size, color):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.shape, data.size, data.color = power, 'DISK', size, rgb(color)
    o = obj(name, data, pos=pos)
    o.rotation_euler = (V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    return o


def studio():
    group("06 | Dawn light")
    scene.world = bpy.data.worlds.new("Sky bounce")
    scene.world.color = (.19,.29,.38)
    light("Canopy opening", (-11,-3,6), (-10,0,1), 1210,5,"fff1cb")
    light("Sunbreak", (-10,2,4), (-11,0,1), 1130,3,"ffca7b")
    light("Morning", (4,-5,7), (0,0,0), 1150,5,"ffe1af")
    light("Skylight", (-4,-4,3), (0,0,0), 630,5,"aadfff")
    light("Sun edge", (-2,3,4), (0,0,0), 1600,3,"ffca7d")
    light("Flight bounce", (2,-10,3), (0,-3,0), 630,5,"fff3d6")
    return light("Sweep", (3,-4,0), (0,0,0), 340,1.5,"fff3cc")


def feeder():
    group("03 | Timber and husks")
    paint("Cedar","be7142",texture=2.8)
    paint("Husk","362526",texture=38)
    paint("Straw","eed19a",texture=36)
    paint("Oat","dea152",texture=26)
    paint("Bronze","b77732",.65,.3)
    box("Seed tray",(.82,0,-.17),(2.28,2.4,.285),"Cedar",bevel=.045)
    box("Landing rail",(0,0,-.09),(.38,2.52,.18),"Cedar",bevel=.024)
    box("Dovetail",(.82,0,-.37),(2.33,2.43,.13),"Cedar",bevel=.027)
    box("Inlay",(.82,0,-.31),(2.31,2.42,.022),"Bronze",bevel=.005)
    for x in (-.11,1.76):
        oval("Rivet",(x,-1.2,-.18),(.072,.026,.072),"Bronze")
    box("Post",(.85,0,-2.6),(.6,.64,4.39),"Cedar",bevel=.064)
    group("04 | Sunflower")
    seed = oval("Striped seed",(0,0,0),(.049,.046,.111),"Husk",taper=-.39,n=48)
    seed.data.materials.append(palette["Straw"])
    for p in seed.data.polygons[:-2]:
        if p.index%12 in (1,2,4):
            p.material_index = 1
    rng = Random(26)
    oats = []
    for i in range(125):
        x,y = rng.uniform(.32,1.82),rng.uniform(-1.07,1.07)
        if abs(y)<.27 or (x<1.3 and -.6<y<0):
            continue
        if i%5:
            o = oval("Grain",(x,y,.003),(.06,.029,.03),"Oat",taper=.24,n=12)
        else:
            o = obj("Husk",seed.data,pos=(x,y,.023))
            o.rotation_euler.y = pi/2
        o.rotation_euler.z = rng.uniform(0,tau)
        oats.append(o)
    return seed,oats
