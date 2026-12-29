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
        if name in ("Cedar","Desk"):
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
                                    (.36 if name in ("Cedar","Desk") else .70, 1.15)):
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


def woods():
    group("05 | Forest layers")
    rng = Random(954)
    # A thin band of moonlit haze falls off into the high canopy.
    sky = paint("Sky","072030",glow=.85)
    nodes,link = sky.node_tree.nodes,sky.node_tree.links.new
    geom = nodes.new("ShaderNodeNewGeometry")
    xyz = nodes.new("ShaderNodeSeparateXYZ")
    scale = nodes.new("ShaderNodeMapRange")
    scale.inputs["From Min"].default_value = -10
    scale.inputs["From Max"].default_value = 19
    haze = nodes.new("ShaderNodeValToRGB")
    ramp = haze.color_ramp
    ramp.elements[0].color = (*rgb("061520"),1)
    ramp.elements[1].color = (*rgb("040819"),1)
    ramp.elements.new(.38).color = (*rgb("1b5060"),1)
    ramp.interpolation = 'EASE'
    link(geom.outputs["Position"],xyz.inputs[0])
    link(xyz.outputs["Z"],scale.inputs[0])
    link(scale.outputs[0],haze.inputs[0])
    link(haze.outputs[0],nodes.get("Principled BSDF").inputs["Emission Color"])
    paint("Mist","163e50",glow=.55)
    paint("Firs","0e3542",glow=.41)
    paint("Pine","08202d",glow=.17)
    paint("Bark","432b23",texture=5)
    paint("Leaf","0f3338",texture=12)
    paint("Sunspots","ffb04e",glow=2.2)
    box("Midnight", (0,24,1), (520,1,100), "Sky", bevel=0)
    box("Eastern sky", (42,0,1), (1,70,100), "Sky", bevel=0)
    for y,mat in [(19,"Mist"),(14,"Firs"),(10,"Pine")]:
        for x in range(-32,33,4):
            h = (y-16)*.54+1.6*sin(.4*x+y)-2
            oval("Wooded ridge",(x,y-.3,h-10),(rng.uniform(6,10),1.3,10),mat,n=24)
            for _ in range(9):
                oval("Canopy",(x+rng.uniform(-2,2),y-.6,h-1.24+rng.uniform(-.5,.5)),
                     (rng.uniform(.6,1.3),.8,rng.uniform(.7,1.4)),mat,n=10)
    for i in range(57):
        x,y,z = rng.uniform(-17,17),rng.uniform(6,9),rng.uniform(-7,6)
        r = rng.uniform(.011,.045)
        oval("Glint", (x,y,z), (r,r,r), "Sunspots", n=8)


def light(name, pos, target, power, size, color):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.shape, data.size, data.color = power, 'DISK', size, rgb(color)
    o = obj(name, data, pos=pos)
    o.rotation_euler = (V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    return o


def studio():
    group("06 | Moonlight and tungsten")
    scene.world = bpy.data.worlds.new("Midnight bounce")
    scene.world.color = (.009,.018,.036)
    light("Lantern", (-3.9,-4.3,4.7), (1.25,0,1.52), 385,2.42,"ffad60")
    light("Cool canopy", (1.7,3.8,5.3), (0,0,1.3), 902,2.8,"72c4ff")
    light("Feather rim", (-3,1.48,2.43), (-.75,0,1), 227,1.5,"68cfff")
    light("Lens highlight",(-3.2,-1.1,1.75),(1.84,0,.91),38,.48,"ffdeb3")
    light("Wing fill",(-1,-3.6,2.1),(0,0,.81),83,2.8,"85c4ff")
    light("Roof edge",(3.43,2.54,6.54),(2,0,3.8),440,2.1,"63c3ff")
    light("Desk lamp", (27.5,-1.13,5.81), (30,0,0), 255,2.25,"ffc489")
    light("Window rim", (33,3,4.7), (30,0,1), 244,3,"75c3ff")
    return light("Sweep", (3,-4,0), (0,0,0), 57,1.2,"96caff")


def feeder():
    group("03 | Timber and husks")
    paint("Cedar","be7142",texture=2.8)
    paint("Husk","362526",texture=38)
    paint("Straw","eed19a",texture=36)
    paint("Oat","dea152",texture=26)
    paint("Bronze","b77732",.65,.3)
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


def ring(parent, radius, width, depth, y, mat):
    rings = [[(r*sin(t), h+y, r*cos(t)) for t in angles(192)]
             for r,h in [(radius-width/2,-depth/2), (radius+width/2,-depth/2),
                         (radius+width/2,depth/2), (radius-width/2,depth/2)]]
    return surface("Turned "+mat, rings, mat, parent, loop=True,
                   bevel=min(width,depth)*.24)
