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
        pos.x += .11*(pos.y-center.y)
        pos.z += .14*width
        if center.x>25:
            # Leave enough screen width to recognize the app and each column.
            width = max(2.21,width*.84) if center.z>1 else max(4.79,width*.78)
        else:
            width *= .86 if width<7 else .73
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
        elbow.location.y = .23*fold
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


def visit(b,prop,f,version,i,t):
    # The rail is the origin. Both ankle controls reach z=0 on the accent.
    x = -7.3*(1-tween(f,25,56,"whip"))
    z = 2.56*(1-tween(f,24,56,"softInOut"))
    reach = tween(f,41,54,"softInOut")
    fold = tween(f,57,79,"softInOut")
    brake = tween(f,39,50,"softInOut")
    flap = .82*cos(.55*(f-30))*(1-brake)+brake*(1.02-.21*sin(.44*(f-54)))
    shock = max(0,1-abs(f-59)/4)
    head = pose(b,f,(x,0,z),0,flap,fold,.18*sin(f*.27)*(1-brake),
                -.31*brake+.34*fold+.21*shock,.22*tween(f,71,81),-.29*fold,.005,reach)
    seed,oats = prop
    seed.location = (.86,0,.022)
    seed.rotation_euler.x = pi/2
    for k,o in enumerate(oats[:12]):
        u = max(0,min(1,(f-56-.14*k)/(10+k%5)))
        if not hasattr(b,"grains"):
            b.grains = [p.location.copy() for p in oats[:12]]
        o.location.x = b.grains[k].x + .083*u
        o.location.y = b.grains[k].y + (.084 if k%2 else -.084)*u
        o.location.z = (.023 if o.name.startswith("Husk") else .003)+(.16+.064*(k%4))*4*u*(1-u)
        key(o,"location")
    if i==0:
        b.root.location.x -= 20
        key(b.root,"location")
        u = tween(f,0,45)
        x0 = (-4.2,-6.2,-3.3)[version]
        position = (x0+1.4*t,-7.2,2.77-.91*t)
        focus = (.68-.51*t,0,1.13+.25*t)
        width = (6.6,5.45,7.1)[version]-.77*u+1.38*t**4
        look(position,focus,width,(1.22,0,1.04),roll=.052*(1-t),stop=.91)
    elif i==1:
        u = tween(f,56,89,"softInOut")
        kick = sin(.96*(f-56))*max(0,1-(f-56)/11) if f>=56 else 0
        center = (x*.75+.12-.48*u,0,1.23+.83*min(1,z)-.46*u+.105*kick)
        width = 6.33+1.55*min(1,z)-1.77*u-.28*shock
        if version==1:
            width -= .37*u
        if version==2:
            width -= .25
        look((-1.14+1.21*t+.48*version,-7,(1.60 if version==0 else 2.61)-.88*t),
             center,width,head @ V((.22,-.31,.06)),roll=.039*kick,stop=.84)


def desk_action(b,d,carrier,f,version,i,t):
    # Turn the same keyed bird into a shallow live relief on the handset.
    down = tween(f,137,183,"softInOut")
    sway = sin(.085*f)
    d.phone.location = (29.67-1.42*down+.049*sway,.68-.56*down,3.54-2.53*down)
    d.phone.rotation_euler = (.205-.17*down,.061*sway,-.068+.21*down+.024*sway)
    key(d.phone,"location","rotation_euler")
    carrier.location = d.phone.location
    carrier.rotation_euler = d.phone.rotation_euler
    key(carrier,"location","rotation_euler")
    b.root.parent.location = (.203,.012,.23)
    b.root.parent.rotation_euler.x = -pi/2
    b.root.parent.scale = (.47,.048,.47)
    key(b.root.parent,"location","rotation_euler","scale")
    moving = tween(t,0,.21,"softInOut")
    pose(b,f,(0,0,0),0,0,1,pitch=.03+.16*sin(f*.157)*moving,
         nod=.22+.29*sin(f*.157)*moving,turn=-.29+.25*sway*moving,reach=1)

    lower = tween(f,167,201,"softInOut")
    press = 205 if version==2 else 201
    first = tween(f,press,209,"cruise")
    last = tween(f,209,221,"softLand")
    lift = tween(f,222,239,"softInOut")
    a,bend,end = d.points
    pos = a.lerp(bend,first).lerp(end,last)
    d.pen.location = pos + V((1.63,.65,1.52))*(1-lower)+V((.47,.16,.29))*lift
    d.pen.rotation_euler.z = -.12+.16*first-.14*last
    key(d.pen,"location","rotation_euler")
    for stroke,u in zip(d.strokes,(first,last)):
        stroke.data.bevel_factor_end = u
        key(stroke.data,"bevel_factor_end")
    if i==2:
        u = tween(t,0,.54,"softInOut")
        live = d.phone.matrix_basis @ V((.016,.372+.036*u,.184))
        center = live.lerp(V((30.02,.46,.71)),down*.87)
        center.y += (1.25 if scene.render.resolution_y>scene.render.resolution_x else .61)*u*(1-down)
        view = (2.4,2.09,2.93)[version]+3.71*u+3.83*down
        look(center+V((.54-.68*t,-2.33,6.81)),center,view,center,
             roll=.038*sway,stop=1.38)
    else:
        point = d.page.matrix_basis @ V((.16,.917,.24))
        center = point.lerp(V((30.59,.48,.42)),.31*lift)
        width = (4.72,5.32,3.94)[version]-.78*lower+2.55*lift
        look(center+V((-.35+.76*t,-3.5,8.52)),center,width,point,stop=1.44)


def bake(study,b,prop,d,sweep):
    global frame
    from timing import FRAMES, CUTS
    camera()
    for o in bpy.data.collections["07 | Observation desk"].objects:
        for index,state in [(1,True),(CUTS[study][1]+1,False)]:
            o.hide_render = state
            o.keyframe_insert(data_path="hide_render",frame=index)
            o.hide_viewport = state
            o.keyframe_insert(data_path="hide_viewport",frame=index)
    version = ("impact","matchcut","ink").index(study)
    carrier = obj("Display tracking")
    screen = obj("Live view",parent=carrier)
    b.root.parent = screen
    for f in range(FRAMES):
        frame = f+1
        i,j,count = shot(study,f)
        t = j/(count-1)
        if j==0:
            label = ("Feeder","Contact","Live","Field notes")[i]
            scene.timeline_markers.new(label,frame=frame)
        a = .046*f
        sweep.location = (4*cos(a),-4,4*sin(a))
        sweep.rotation_euler = (-sweep.location).to_track_quat('-Z','Y').to_euler()
        key(sweep,'location','rotation_euler')
        if i<2:
            if j==count-1 and i==1:
                key(carrier,"location","rotation_euler")
                key(screen,"location","rotation_euler","scale")
            visit(b,prop,f,version,i,t)
        else:
            desk_action(b,d,carrier,f,version,i,t)


def frame_bird(scene,study):
    """Protect the entire puppet, including primary tips, in both tracking shots.

    The maximum required field of view is spread across adjacent frames so that
    one fast wingtip cannot cause a single-frame lens jump. Never cross an edit.
    """
    from timing import CUTS
    from math import exp
    cam = scene.camera
    aspect = scene.render.resolution_y / scene.render.resolution_x
    scene.frame_set(57)
    bounds = [(o,[V(p) for p in o.bound_box])
              for o in bpy.data.collections["01 | Cyanistes caeruleus"].objects
              if o.type in {"MESH","CURVE"}]
    cuts = CUTS[study]
    for start,end in zip(cuts,cuts[1:]):
        planned,need = {},{}
        for f in range(start,end):
            scene.frame_set(f+1)
            inverse = cam.matrix_world.inverted()
            projected = 0
            for o,points in bounds:
                local = inverse @ o.matrix_world
                for p in points:
                    x,y,z = local @ p
                    if z>=0:
                        raise ValueError(f"Bird behind camera at offset {f}")
                    projected = max(projected,max(abs(x),abs(y)/aspect)/(-z))
            planned[f] = cam.data.lens
            need[f] = max(1,projected*cam.data.lens/(36*.446))
        print("Framing",study,start,end,"largest adjustment",round(max(need.values()),3))
        for f in planned:
            widen = max(1+(ratio-1)*exp(-((f-j)/8)**2) for j,ratio in need.items())
            cam.data.lens = planned[f]/widen
            cam.data.keyframe_insert(data_path="lens",frame=f+1)
    scene.frame_set(57)
