"""One deterministic pose per edit frame, keyed into Blender actions."""
from math import cos, sin, pi
from mathutils import Vector as V, Euler

from timing import shot, tween
from world import scene, obj, group, bpy


def key(o, *paths):
    for path in paths:
        o.keyframe_insert(data_path=path, frame=frame)


def camera():
    group("02 | Photography")
    data = bpy.data.cameras.new("Portrait lens")
    data.dof.use_dof = True
    data.sensor_fit = "HORIZONTAL"
    data.clip_start = .016
    scene.camera = obj("Tracking camera",data)
    return scene.camera


def look(pos, center, width, focus=None, roll=0, stop=.42):
    cam = scene.camera
    if scene.render.resolution_y > scene.render.resolution_x:
        # Keep the action on the vertical axis and move closer to the flight path.
        pos = V(pos)
        center = V(center)
        if focus is not None:
            center = center.lerp(V(focus), .14)
        pos.x += .16*(pos.y-center.y)
        pos.z += .14*width
        width *= .81 if width<7 else .65
        roll *= .5
    cam.location = pos
    ray = V(center)-V(pos)
    rot = ray.to_track_quat('-Z','Y')
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = rot @ Euler((0,0,roll)).to_quaternion()
    cam.data.lens = 36*ray.length/width
    cam.data.dof.focus_distance = (V(focus if focus is not None else center)-V(pos)).dot(ray.normalized())
    cam.data.dof.aperture_fstop = stop
    key(cam,'location','rotation_quaternion')
    key(cam.data,'lens','dof.focus_distance','dof.aperture_fstop')


def pose(b, f, pos, yaw, flap, fold=0, bank=0, pitch=0, nod=0, turn=0, gape=0, reach=0):
    b.root.location = pos
    b.root.rotation_euler.z = yaw
    key(b.root,'location','rotation_euler')
    b.body.location.z = .64+.042*flap*(1-reach)+.04*reach-.12*max(0,pitch/.68)*reach
    b.body.rotation_euler = (bank,pitch,0)
    key(b.body,'location','rotation_euler')
    b.head.location = (.48,0,.287)
    b.head.rotation_euler = (-bank,nod-.75*pitch,turn)
    key(b.head,'location','rotation_euler')
    for eye in b.eyes:
        eye.scale.z = min(1,.08+abs(f-158)*.52)
        key(eye,'scale')
    for i,o in enumerate(b.bill):
        o.rotation_euler.y = (i*2-1)*gape
        key(o,'rotation_euler')
    for n,(elbow,wrist,fingers) in enumerate(b.wings):
        elbow.location.y = .18*fold
        elbow.location.z = .04*fold
        elbow.scale = (1-.46*fold,1-.34*fold,1-.34*fold)
        key(elbow,"scale")
        elbow.rotation_euler = (flap*(1-fold),-.26-1.08*fold,.07+fold*1.36)
        if n==1:
            elbow.rotation_euler.z += .52*max(0,flap)*(1-fold)
        key(elbow,'location')
        wrist.rotation_euler = (.35*flap*(1-fold)-.14*fold,0,.04*fold)
        key(elbow,'rotation_euler')
        key(wrist,'rotation_euler')
        for i,o in enumerate(fingers):
            o.rotation_euler.z = .013+i*(.106-.079*fold)+.13*max(0,-flap)
            key(o,'rotation_euler')
    b.tail.rotation_euler.x = .33*(1-fold)
    b.tail.rotation_euler.y = .096*sin(.41*f-.7)-.11*flap+.08*fold
    key(b.tail,'rotation_euler')
    for i,o in enumerate(b.fan):
        o.rotation_euler.z = pi/2+(i-4)*(.035+.055*max(flap,0))
        key(o,'rotation_euler')
    for foot in b.feet:
        foot.location.z = .26*(1-reach)
        foot.rotation_euler.y = 1.07*(1-reach)
        foot.location.x = -.35*(1-reach)
        key(foot,'location','rotation_euler')
    head = b.root.matrix_basis @ b.body.matrix_basis @ b.head.matrix_basis
    return head


def clockwork(b,f,i,t,axis):
    axis.rotation_euler.y = -1.32*(1-tween(f,0,56,"softInOut"))
    key(axis,"rotation_euler")
    y = (112-f)*.094
    x = -.29*y
    flap = .81*cos((f-112)*.34)
    z = .08*sin(f*.27)-.62
    head = pose(b,f,(x,y,z),-1.24+.82*tween(f,78,115,"softInOut"),flap,
                bank=.21*sin(f*.066),turn=.14)
    eye = head @ V((.23,-.32,.06))
    if i==0:
        a = -.93+.98*t
        center = V((1.99*sin(a),-.14,1.99*cos(a)))
        look(center+V((1.3,-1.34,.51)),center,1.36+.6*t,roll=.41-.37*t,stop=.72)
    elif i==1:
        u = tween(f,28,58)
        look((2.7*(1-u),-10+t,1.6*(1-u)),(0,0,0),
             5.3+4.6*u-.85*t,roll=.47*(1-u),stop=2.4)
    elif i==2:
        look((-.6+6.6*t,-7.2+y*.42,1.5-2.7*t),
             (x*.83,y*.83,.22),6.1-.83*t,eye,stop=.41)
    else:
        u = tween(f,144,179)
        look((4+u,-11-2*u,.63),(x*.51,y*.6,.08),8.6+2*u,eye,stop=1.6)


def bake(study,b,prop,sweep):
    global frame
    camera()
    for f in range(180):
        frame = f+1
        i,j,count = shot(study,f)
        t = j/(count-1)
        if j==0:
            scene.timeline_markers.new(f"{i+1} | {study}",frame=frame)
        a = .046*f
        sweep.location = (4*cos(a),-4,4*sin(a))
        sweep.rotation_euler = (-sweep.location).to_track_quat('-Z','Y').to_euler()
        key(sweep,'location','rotation_euler')
        if study == "clockwork":
            clockwork(b,f,i,t,prop)
        elif study == "wingbeat":
            wingbeat(b,f,i,t,prop)
        else:
            seedfall(b,f,i,t,prop)


def wingbeat(b,f,i,t,prop):
    seed,oats = prop
    seed.location = (.86,0,.022)
    seed.rotation_euler.x = pi/2
    # Constant chase velocity, then continuous braking to rest on the rail.
    x = -.119*max(0,94-f)-1.9*(1-tween(f,94,140,"whip"))
    z = (1-tween(f,100,141,"softInOut"))*(.98+.10*sin(.115*f))
    reach = tween(f,107,137,"softInOut")
    fold = tween(f,139,166,"softInOut")
    flap = .72*cos((f-112)*.39)
    brake = tween(f,94,111,"softInOut")
    flap += brake*(.79+.31*cos((f-112)*.22)-flap)
    bank = .35*sin(f*.132)*(1-brake)
    pitch = -.31*brake+.34*fold
    head = pose(b,f,(x,0,z),0,flap,fold,bank,pitch,
                .28*tween(f,153,172,"softInOut"),-.25*fold,.01,reach)
    eye = head @ V((.224,-.32,.059))
    if i==0:
        u = tween(f,0,31,"softInOut")
        focus = V((x-.52,-1.18,z+.67+flap)).lerp(eye,u)
        look(focus+V((.28,-2.62,1.36)),focus,1.33+.67*t,focus,roll=-.16+.2*t,stop=1)
    elif i==1:
        center = V((x-.11,0,z+.71))
        look(center+V((2.35-3.1*t,-5.5,-.4+.88*t)),center,5.44+.16*t,
             eye,roll=bank*.52,stop=.79)
    elif i==2:
        u = tween(f,78,140,"softInOut")
        center = V((x*.68+.03,0,1.75-.69*u))
        look(center+V((3.12,-7.3,1.24-.62*t)),center,8.28-2.84*u,eye,stop=1.05)
    else:
        look((2.3-.94*t,-5.4,1.89-.45*t),(-.11,0,1.03-.39*t),4.66-.75*t,eye,stop=.86)
    for k,o in enumerate(oats[:8]):
        u = (f-141-k*.33)/9
        o.location.z = (.023 if o.name.startswith("Husk") else .003)+.06*max(0,4*u*(1-u))
        key(o,"location")


def seedfall(b,f,i,t,prop):
    from math import asin
    seed,_ = prop
    # Solve the contact pose against the tray. After the catch the very same
    # object follows the local midpoint between the moving mandibles.
    depth = .68
    height = .56-.48*sin(depth)+.287*cos(depth)
    angle = asin((height-.022)/.596)
    catch_x = .48*cos(depth)+.287*sin(depth)+.596*cos(angle)
    dip = .39*tween(f,32,89,"softInOut")+.61*tween(f,90,110,"softInOut")
    dip -= tween(f,114,144,"softInOut")
    pitch = -.086+(depth+.086)*dip
    turn = -.43*tween(f,145,176,"softInOut")
    gape = .37*tween(f,87,105,"softInOut")-.18*tween(f,108,112,"softInOut")
    head = pose(b,f,(0,0,0),0,0,1,0,pitch,
                angle*dip-.25*pitch+.1*(1-dip),turn,gape,1)
    eye = head @ V((.22,-.31,.064))
    tip = head @ V((.596,0,0))
    if f<112:
        remaining = .84*(1-tween(f,0,102,"whip"))
        seed.location = (catch_x+remaining,0,.022)
        seed.rotation_euler = (pi/2,remaining/.049,0)
    else:
        seed.location = tip
        seed.rotation_euler = (pi/2,0,turn)
    key(seed,'location','rotation_euler')
    p = seed.location.copy()
    if i==0:
        look(p+V((.63,-1.75,.59-.28*t)),p+V((-.08,0,.05)),.91-.33*t,p,
             roll=.17*(1-t),stop=.94)
    elif i==1:
        center = p.lerp(eye,.065+.32*t)
        look(center+V((1.45-.59*t,-2.63,.32)),center,.84+1.56*t,p.lerp(eye,t),stop=1.21)
    elif i==2:
        u = tween(f,88,111,"softInOut")
        center = eye.lerp(tip,.46+.27*u)
        look(center+V((1.04+.23*t,-2.45,.29)),center,1.98-.74*u+.43*t,
             eye.lerp(p,u),stop=1.6)
    else:
        center = V((.24-.46*t,0,.64))
        look((2.01,-5.34,1.83),center,3.58+.58*t,eye,stop=.98)
