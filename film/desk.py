"""Handheld miniature and field notebook. The desk is 30 units east of the feeder."""
from math import sin, cos, pi
import hands
from types import SimpleNamespace
from random import Random

from world import bpy, V, box, group, obj, oval, paint, palette, strand, surface, angles


def text(parent, words, x, y, z, size, material="Ivory", align="LEFT"):
    data = bpy.data.curves.new(words, "FONT")
    data.body = words
    data.align_x, data.align_y = align, 'CENTER'
    data.size = size
    data.materials.append(palette[material])
    return obj(words, data, parent, (x,y,z))


def slab(parent,name,pos,w,h,d,r,mat):
    rings = []
    for z in (-d*.5,d*.5):
        edge = []
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(10):
                a = (i+j/9)*pi/2
                edge.append(((w/2-r)*sx+r*cos(a),(h/2-r)*sy+r*sin(a),z))
        rings.append(edge)
    return surface(name,rings,mat,parent,pos,bevel=min(d*.29,.015),smooth=False)


def phone_model():
    p = obj("Handheld")
    slab(p,"Case",(0,0,0),2.02,4.01,.22,.28,"Steel")
    slab(p,"Bezel",(0,0,.108),1.984,3.98,.058,.263,"Graphite")
    slab(p,"Display",(0,0,.143),1.858,3.837,.022,.205,"Display")
    slab(p,"Speaker",(0,1.763,.165),.49,.117,.012,.056,"Graphite")
    for y in (.78,.29):
        box("Button",(-1.014,y,0),(.038,.36,.078),"Steel",p)
    text(p,"Birdfy",-.747,1.394,.166,.243)
    text(p,"Live",.727,1.387,.166,.135,"Jade","RIGHT")
    oval("Live indicator",(.403,1.384,.169),(.039,.039,.008),"Jade",p)
    # Native shallow relief. A carrier transforms the original animated bird
    # onto this screen at the shot boundary without a second rig or an input movie.
    slab(p,"Forest view",(0,.501,.16),1.842,1.31,.014,.025,"Haze")
    rng = Random(829)
    for i in range(26):
        x = rng.uniform(-.793,.793)
        h = rng.uniform(.22,.74)
        oval("Fir in live view",(x,-.09+h*.5,.17),(.112,h*.5,.006),"Spruce",p,taper=-.5)
    box("Rail in live view",(0,-.076,.19),(1.83,.148,.016),"Cedar",p)
    for x in (-.68,-.34,.34,.68):
        oval("Grain in live view",(x,.019,.205),(.043,.024,.009),"Oat",p)
    # The controls belong to the handset. No HUD on the film itself.
    text(p,"Moments",-.753,-.49,.166,.178)
    for i in range(3):
        x = -.561+i*.561
        slab(p,"Thumbnail",(x,-.944,.166),.513,.448,.01,.042,"Spruce")
        oval("Canopy",(x-.067,-.97,.176),(.147,.186,.004),"Pine",p)
        oval("Canopy",(x+.082,-.994,.178),(.145,.141,.004),"Firs",p)
        box("Perch",(x,-1.109,.185),(.472,.034,.008),"Cedar",p,bevel=0)
    slab(p,"Home",(0,-1.745,.165),.64,.038,.007,.018,"Ivory")
    hands.left_hand(p)
    return p


def journal(species="Blue tit"):
    page = obj("Field notes",pos=(31.18,0,.08))
    page.rotation_euler.z = -.072
    slab(page,"Binding",(0,0,0),4.6,6,.17,.13,"Pine")
    slab(page,"Pages",(0,0,.14),4.42,5.83,.19,.09,"Paper")
    for i in range(17):
        y = -2.52+.318*i
        strand("Coil",[(-2.18,y,-.05),(-2.43,y,.19),(-2.2,y,.39),(-2.034,y,.233)],
               .023,"Bronze",page)
        oval("Punch",(-2.034,y,.239),(.057,.057,.006),"Graphite",page)
    text(page,"Field notes", -1.72,2.273,.241,.453,"Ivory")
    text(page,"Species", -1.64,1.424,.241,.236,"Jade")
    text(page,"Visit", .555,1.424,.241,.236,"Jade")
    # Keep the full label inside the left column, with the nib in the right.
    text(page,species, -1.64,.791,.241,.236 if len(species)>10 else .27,"Ivory")
    for x in (-1.79,.29,1.799):
        box("Rule",(x,-.26,.24),(.012,4.08,.005),"Rule",page,bevel=0)
    for j in range(8):
        box("Rule",(0,1.78-j*.58,.24),(3.59,.015,.005),"Rule",page,bevel=0)
    return page


def stylus(page):
    pen = obj("Ballpoint contact",parent=page)
    shaft = obj("Nib",parent=pen)
    shaft.rotation_euler.y = .61
    rings = [[(r*cos(t),r*sin(t),z) for t in angles(24)]
             for z,r in ((0,.009),(.081,.028),(.26,.096),(.33,.096))]
    surface("Point",rings,"Steel",shaft)
    strand("Barrel",[(0,0,.32),(0,0,3.43)],.097,"Pine",shaft)
    for z in (.34,.41,2.48,3.41):
        strand("Ferrule",[(0,0,z),(0,0,z+.033)],.101,"Bronze",shaft)
    hands.right_hand(pen)
    return pen


def make(species="Blue tit"):
    group("07 | Observation desk")
    for name,color in dict(Clay="cd825a",Nail="efa980",Knit="30505b",Paper="202932",
                           Rule="748587",Graphite="071118",
                           Leather="382d21").items():
        paint(name,color,rough=.64,texture=85 if name=="Knit" else 0)
    paint("Ivory","ffe4b9",glow=.72)
    paint("Jade","81f7c7",glow=.89)
    paint("Desk","32282a",rough=.63,texture=2.6)
    paint("Steel","afb8bf",.78,.245)
    paint("Display","101c29",rough=.8,glow=.31)
    paint("Haze","183f53",glow=.66)
    paint("Spruce","0b202e",glow=.47)
    box("Worktop",(30,0,-.17),(36,44,.34),"Desk")
    page = journal(species)
    phone = phone_model()
    pen = stylus(page)
    points = [V((.744,.929,.25)),V((.946,.764,.25)),V((1.313,1.115,.25))]
    strokes = [strand("Ink",[a,b],.025,"Jade",page) for a,b in zip(points,points[1:])]
    return SimpleNamespace(page=page,phone=phone,pen=pen,points=points,strokes=strokes)
