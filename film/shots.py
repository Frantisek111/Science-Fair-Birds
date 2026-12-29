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
            width *= .86-.13*tween(width,6.5,8.5,"softInOut")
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
    if hasattr(b, "place"):
        # Native animation already includes head, tail, toes and wing roll.
        return b.place(frame-1, pos, yaw, bank, key)
    b.root.location = pos
    b.root.rotation_euler.z = yaw
    key(b.root,'location','rotation_euler')
    # The legs fold under the center of mass a few frames after touchdown.
    compress = tween(f,56,59,"softInOut")-tween(f,59,68,"softLand")
    b.body.location.z = .64+.042*flap*(1-reach)+.04*reach-.082*compress
    b.body.location.x = .064*compress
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
        elbow.location.y = .206*fold
        elbow.location.z = .015*fold
        elbow.scale = (1-.57*fold,1-.28*fold,1-.41*fold)
        key(elbow,"scale")
        elbow.rotation_euler = (flap*(1-fold),-.26-.98*fold,.07+fold*1.48)
        if n==1:
            elbow.rotation_euler.z += .52*max(0,flap)*(1-fold)
        key(elbow,'location')
        lag = .14*sin(.55*(f-31))*(1-reach)
        wrist.rotation_euler = ((.35*flap+lag)*(1-fold)-.15*fold,0,-.055*fold)
        # The secondaries sweep rearward as the elbow closes. Leaving them
        # broadside made two tips reappear through the breast on the perch.
        for vane,spread in b.secondaries[n]:
            vane.rotation_euler.z = spread*(1-.44*fold)
            if vane.name.startswith("Secondary"):
                vane.scale.y = 1-.36*fold
                key(vane,"scale")
            key(vane,"rotation_euler")
        key(elbow,'rotation_euler')
        key(wrist,'rotation_euler')
        for i,o in enumerate(fingers):
            o.rotation_euler.z = .013+i*(.106-.079*fold)+.13*max(0,-flap)
            key(o,'rotation_euler')
    b.tail.rotation_euler.x = .32+.26*fold
    b.tail.rotation_euler.y = (.109-.067*fold)*sin(.41*f-.7)-.11*flap*(1-fold)+.16*fold
    key(b.tail,'rotation_euler')
    for i,o in enumerate(b.fan):
        o.rotation_euler.z = pi/2+(i-4)*(.035+.055*max(flap,0)*(1-fold))
        key(o,'rotation_euler')
    for foot in b.feet:
        foot.location.z = .26*(1-reach)
        foot.rotation_euler.y = 1.07*(1-reach)
        foot.location.x = -.35*(1-reach)
        key(foot,'location','rotation_euler')
    head = b.root.matrix_basis @ b.body.matrix_basis @ b.head.matrix_basis
    return head @ V((.22, -.31, .06))


def kernels(b, prop, f):
    """The seed kick follows the physical pose clock, including in Capture."""
    seed,oats = prop
    seed.location = (.86,0,.022)
    seed.rotation_euler.x = pi/2
    for k,o in enumerate(oats[:12]):
        u = max(0,min(1,(f-56-.14*k)/(10+k%5)))
        o.location.x = b.grains[k].x + .083*u
        o.location.y = b.grains[k].y + (.084 if k%2 else -.084)*u
        o.location.z = (.023 if o.name.startswith("Husk") else .003)+(.16+.064*(k%4))*4*u*(1-u)
        key(o,"location")


def visit(b,prop,f,version,i,t):
    # The rail is the origin. Both ankle controls reach z=0 on the accent.
    x = -7.3*(1-tween(f,31 if version==0 else 25,56,"whip"))
    z = 2.56*(1-tween(f,24,56,"softInOut"))
    reach = tween(f,41,54,"softInOut")
    fold = tween(f,57,79,"softInOut")
    brake = tween(f,39,50,"softInOut")
    flap = .82*cos(.55*(f-30))*(1-brake)+brake*(1.02-.21*sin(.44*(f-54)))
    shock = max(0,1-abs(f-59)/4)
    eye = pose(b,f,(x,0,z),0,flap,fold,.18*sin(f*.27)*(1-brake),
                -.31*brake+.34*fold+.21*shock,.22*tween(f,71,81),-.29*fold,.005,reach)
    kernels(b, prop, f)
    if i==0:
        b.root.location.x -= 20
        key(b.root,"location")
        u = tween(f,0,45,"snapSettle" if version==0 else "softLand")
        x0 = (-9.3,-10.1,-8.7)[version]
        position = (x0+1.61*t,(-3.64,-2.61,-4.06)[version]-2.56*t,3.33-.96*t)
        focus = (1.62-.32*t,0,2.87-.32*t)
        width = (15.91,15.46,16.15)[version]-1.64*u+.71*t**4
        if scene.render.resolution_y>scene.render.resolution_x:
            width = 9.84-1.1*u
        look(position,focus,width,(1.84,0,.91),roll=.037*(1-t),stop=1.36)
    elif i==1:
        u = tween(f,56,89,"softInOut")
        kick = sin(.96*(f-56))*max(0,1-(f-56)/11) if f>=56 else 0
        if version==0:
            kick *= 1.48
        center = (x*.75+.12-.48*u,0,1.23+.83*min(1,z)-.46*u+.105*kick)
        width = 6.33+1.55*min(1,z)-1.77*u-.28*shock
        if version==0:
            width -= .46*tween(f,49,56,"accelExit")*(1-tween(f,57,68))
        if version==1:
            width -= .37*u
        if version==2:
            width -= .25
        look((-1.14+1.21*t+.48*version,-7,(1.60 if version==0 else 2.61)-.88*t),
             center,width,eye,roll=.039*kick,stop=.84)


def desk_action(b,d,carrier,f,version,i,t):
    # Turn the same keyed bird into a shallow live relief on the handset.
    down = tween(f,130,165,"softInOut")
    release = tween(f,151,162,"softInOut")
    rest = tween(f,161,171,"softInOut")
    withdraw = tween(f,162,181,"softInOut")
    sway = sin(.085*f)*(1-down)
    # Slide the supporting fingers out while their pads still clear the desk.
    grip = bpy.data.objects["Phone grip"]
    grip.location = (-2.11*release-3.1*withdraw,-.41*release-1.42*withdraw,1.03*rest)
    key(grip,"location")
    d.phone.location = (29.67-2.52*down+.049*sway,.68-.56*down,3.54-2.40*down-1.03*rest)
    d.phone.rotation_euler = (.205*(1-down),.061*sway,-.068+.122*down+.024*sway)
    key(d.phone,"location","rotation_euler")
    carrier.location = d.phone.location
    carrier.rotation_euler = d.phone.rotation_euler
    key(carrier,"location","rotation_euler")
    b.root.parent.location = (.203,.012,.23)
    b.root.parent.rotation_euler.x = -pi/2
    b.root.parent.scale = (.47,.048,.47)
    key(b.root.parent,"location","rotation_euler","scale")
    moving = tween(t,0,.21,"softInOut")
    pose(b,f,(0,0,0),-.20,0,1,pitch=.03+.16*sin(f*.157)*moving,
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
        u = tween(t,0,.235,"whip")
        live = d.phone.matrix_basis @ V((.016,.372+.036*u,.184))
        center = live.lerp(V((29.59,.18,.27)),down)
        center.y += (.77 if scene.render.resolution_y>scene.render.resolution_x else .86)*u*(1-down)
        view = (2.4,2.09,2.93)[version]+3.81*u+.26*t+4.65*down
        look(center+V((.54-.68*t,-2.33,6.81)),center,view,center,
             roll=.038*sway,stop=1.38)
    else:
        point = d.page.matrix_basis @ V((.025,1.43,.24))
        center = point.lerp(V((30.59,.48,.42)),.31*lift)
        width = (5.72,6.03,6.36)[version]-(.84,.93,1.86)[version]*lower+2.55*lift
        look(center+V((-.35+.76*t,-3.5,8.52)),center,width,point,stop=1.44)


def bake(study,b,prop,d,sweep):
    global frame
    from timing import ACCENT, CAPTURE_LANDING, FRAMES, CUTS, ORIGINALS, SLOW_RATE
    camera()
    if study == "capture":
        import capture
        capture.fixture()
        scene.timeline_markers.new(f"Shutter | {SLOW_RATE:.0%}", frame=ACCENT+1)
        scene.timeline_markers.new("Perch | first contact", frame=CAPTURE_LANDING+1)
    b.grains = [p.location.copy() for p in prop[1][:12]]
    b.secondaries = [[(o,o.rotation_euler.z) for o in elbow.children
                      if o.name.startswith(("Secondary","Axillary"))]
                     for elbow,_,_ in b.wings]
    for o in bpy.data.collections["07 | Observation desk"].objects:
        for index,state in [(1,True),(CUTS[study][1]+1,False)]:
            o.hide_render = state
            o.keyframe_insert(data_path="hide_render",frame=index)
            o.hide_viewport = state
            o.keyframe_insert(data_path="hide_viewport",frame=index)
    # Capture uses the framing of Matchcut for the opening and the desk.
    version = ORIGINALS.index("matchcut" if study == "capture" else study)
    carrier = obj("Display tracking")
    screen = obj("Live view",parent=carrier)
    b.root.parent = screen
    for f in range(FRAMES):
        frame = f+1
        i,j,count = shot(study,f)
        t = j/(count-1)
        if j==0:
            label = ("Feeder","Contact","Live","Field notes")[i]
            if study == "capture" and i == 1:
                label = "Approach"
            scene.timeline_markers.new(label,frame=frame)
        a = .046*f
        sweep.location = (4*cos(a),-4,4*sin(a))
        sweep.rotation_euler = (-sweep.location).to_track_quat('-Z','Y').to_euler()
        key(sweep,'location','rotation_euler')
        if i<2:
            if j==count-1 and i==1:
                key(carrier,"location","rotation_euler")
                key(screen,"location","rotation_euler","scale")
            if study == "capture" and i == 1:
                capture.fly(b, prop, f)
            else:
                visit(b,prop,f,version,i,t)
        else:
            desk_action(b,d,carrier,f,version,i,t)


def eye_position(scene):
    if scene.objects["Flight path"].get("Subject") == "Eurasian robin":
        import robin
        return robin.eye(scene)
    eye = min((o for o in scene.objects if o.name.partition(".")[0]=="Blink"),
              key=lambda o:o.location.y)
    return eye.matrix_world.translation


def match_eye(scene,cut):
    """Match the near eye on both sides of the edit, then release the offset."""
    cam = scene.camera
    scene.frame_set(cut)
    p = cam.matrix_world.inverted() @ eye_position(scene)
    target = p*(cam.data.lens/-p.z)
    scene.frame_set(cut+1)
    q = cam.matrix_world.inverted() @ eye_position(scene)
    delta = q-target*(-q.z/cam.data.lens)
    delta.z = 0
    for j in range(10):
        scene.frame_set(cut+1+j)
        cam.location += (cam.rotation_quaternion @ delta)*(1-tween(j,0,9,"softInOut"))
        cam.keyframe_insert(data_path="location",frame=cut+1+j)


def frame_bird(scene,study):
    """Protect the entire puppet, including primary tips, in both tracking shots.

    The maximum required field of view is spread across adjacent frames so that
    one fast wingtip cannot cause a single-frame lens jump. Never cross an edit.
    """
    from timing import ACCENT, CUTS
    from math import exp
    cam = scene.camera
    aspect = scene.render.resolution_y / scene.render.resolution_x
    scene.frame_set(ACCENT+1)
    bird = scene.objects["Flight path"].users_collection[0]
    bounds = [o for o in bird.all_objects
              if o.type in {"MESH","CURVE"} and not o.hide_render]
    graph = bpy.context.evaluated_depsgraph_get()
    cuts = CUTS[study]
    exposure = []
    if study == "capture":
        exposure = [scene.objects[name] for name in
                    ("Convex front element", "Smoked sensor window", "Silver bezel")]
    for start,end in zip(cuts,cuts[1:]):
        if study in ("matchcut","capture") and start==cuts[1]:
            match_eye(scene,start)
        planned,need = {},{}
        for f in range(start,end):
            scene.frame_set(f+1)
            inverse = cam.matrix_world.inverted()
            projected = 0
            subjects = bounds + exposure if exposure and abs(f-ACCENT) <= 4 else bounds
            for o in subjects:
                if o.get("Imported robin"):
                    import robin
                    projected = max(projected, robin.projected_extent(o, inverse, aspect, graph))
                    continue
                local = inverse @ o.matrix_world
                for point in o.bound_box:
                    p = V(point)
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
    scene.frame_set(ACCENT+1)
