"""Layered blue tit puppet. Distances are in miniature stage units."""
from math import sin, cos, pi
from types import SimpleNamespace
from world import group, obj, oval, strand, surface, paint, palette, angles


def feather(parent, name, start, length, width, sweep, mat, trim):
    # Closed, cambered vane, with the rachis offset towards its leading edge.
    rings, shaft, edge = [], [], []
    for j in range(15):
        u = j/14
        r = width*(.015+sin(pi*u**1.4)**.48)
        x, y, z = -length*.14*u*u, length*u, .043*sin(pi*u)-.062*u*u
        rings.append([(x+r*cos(a), y, z-.013*sin(a)-.026*cos(a)**2)
                      for a in angles(10)])
        shaft.append((x+.08*r,y,z+.014))
        edge.append((x-.92*r,y,z-.014))
    o = surface(name,rings,mat,parent,start)
    o.rotation_euler.z = sweep
    strand("Shaft",shaft[::2],.004,"Ink",o,[1-i/9 for i in range(8)])
    strand("Fringe",edge[::2],.006,trim,o)
    return o


def wing(body, side):
    mirror = obj("Port" if side<0 else "Starboard", parent=body, pos=(.12,.22*side,.11))
    mirror.scale.y = side
    elbow = obj("Shoulder", parent=mirror)
    wrist = obj("Wrist", parent=elbow, pos=(.025,.61,0))
    oval("Leading edge", (0,.29,0), (.19,.42,.125), "Cobalt", elbow)
    for i in range(9):
        feather(elbow,"Secondary",(-.02,i*.073,.012-i*.003),
                .77-.016*i,.128,1.52-i*.088,"Slate","Ice")
    fingers = []
    for i in range(10):
        f = feather(wrist,"Primary",(.09-.028*i,.014*i,-i*.006),
                    1.24-.006*(i-3)**2,.109,.013+i*.106,
                    "Marine" if i%3 else "Slate","Ice")
        fingers.append(f)
    for pivot,count,length,base in [(wrist,9,.62,.06),(elbow,8,.53,1.45)]:
        for i in range(count):
            angle = base+i*.114*(1 if pivot==wrist else -1)
            p = (.08-i*.024,i*.016,.083-i*.005) if pivot==wrist else (0,i*.077,.08)
            feather(pivot,"Greater covert",p,length,.102,angle,"Cobalt","Ice")
            feather(pivot,"Wing bar",(p[0],p[1],p[2]+.025),length*.77,
                    .099,angle,"Snow","Snow")
            feather(pivot,"Lesser covert",(p[0]+.023,p[1],p[2]+.06),length*.64,
                    .098,angle,"Azure","Ice")
    for i in range(10):
        p = (.08-i*.024,i*.016,-.05-.006*i)
        feather(wrist,"Underwing",p,.52,.094,.045+i*.117,"Cobalt","Ice")
        feather(wrist,"Pale band",(p[0],p[1],p[2]-.033),.37,.078,.045+i*.117,"Snow","Ice")
        feather(wrist,"Underwing tip",(p[0],p[1],p[2]-.065),.29,.078,.045+i*.117,"Azure","Ice")
    for i in range(7):
        feather(elbow,"Axillary",(.066,.082*i,-.102),.41,.108,1.34-.094*i,"Cobalt","Ice")
    return elbow,wrist,fingers


def face(body):
    head = obj("Neck", parent=body)
    # Warp the latitude rings to follow the eye stripe and bib continuously.
    rings, bands = [], []
    for j,(count,index) in enumerate([(16,1),(18,0),(6,1),(10,0),(6,2),(18,3)]):
        for k in range(count):
            ring = []
            for a in angles(96):
                x = cos(a)
                stripe = .063+.107*x
                w = .113-.071*x
                lat = [-1.57,-.52-.12*x+.19*sin(a)**2+.34*max(0,-x)**4,stripe-w,stripe+w,
                       .54+.095*x,.65+.12*x,1.57]
                h = lat[j]+(lat[j+1]-lat[j])*k/count
                ring.append((.424*cos(h)*x,.382*cos(h)*sin(a),.398*sin(h)))
            rings.append(ring)
            bands.append(index)
    rings.append([(0,0,.398)]*96)
    mask = surface("Cheek and crown",rings,"Snow",head)
    for mat in ("Ink","Cobalt","Azure"):
        mask.data.materials.append(palette[mat])
    for p in mask.data.polygons[:-2]:
        p.material_index = bands[p.index//96]
    eyes = []
    for s in (-1,1):
        eye = obj("Blink",parent=head,pos=(.224,s*.299,.059))
        eyes.append(eye)
        oval("Orbital ring",(0,0,0),(.095,.064,.092),"Ink",eye)
        oval("Onyx",(.009,s*.017,0),(.076,.064,.077),"Glass",eye,n=40)
        oval("Sky reflection",(.039,s*.070,.027),(.015,.009,.014),"Gleam",eye,n=14)
    bill = []
    for s in (1,-1):
        rings = []
        for u in (0,.26,.56,.81,1):
            rings.append([(.25*u,(.092-.088*u)*cos(a),
                           s*(.008+.019*sin(pi*u)) + (.054-.049*u)*sin(a))
                          for a in angles(20)])
        o = surface("Upper bill" if s>0 else "Lower bill",rings,
                    "Ink" if s>0 else "Horn",head,(.371,0,0))
        bill.append(o)
    return head,eyes,bill


def make():
    group("01 | Cyanistes caeruleus")
    for mat,code in dict(Snow="fcf5dd",Cobalt="1560ad",Azure="368cd0",Slate="25486c",
                         Ink="101f34",Marine="163561",Ice="91c9ef",Olive="899642",
                         Sun="ffcf23",Lemon="ffe659",Horn="57505a",Claw="584443").items():
        paint(mat,code,texture=82)
    paint("Glass","040b14",.13,.105)
    paint("Gleam","fffefa",glow=1.6)
    root = obj("Flight path")
    body = obj("Breast",parent=root)
    o = oval("Lemon down",(0,0,0),(.444,.428,.797),"Sun",body,.26,64)
    o.rotation_euler.y = 1.37
    o = oval("Mantle",(-.135,0,.171),(.343,.411,.746),"Olive",body,.25,56)
    o.rotation_euler.y = 1.39
    for j in range(7):
        x = -.45+.128*j
        u = x/.797
        r = .436*(1+.26*u)*(1-u*u)**.5
        for i in range(-8,9):
            a = (i+.5*(j%2))*.157
            tuft = oval("Breast plumage",(x,r*.95*sin(a),.2*x-r*.953*cos(a)),
                        (.133,.061,.033),"Lemon" if j<2 else "Sun",body,n=12)
            tuft.rotation_euler = (a,-.27+.34*u,0)
    head,eyes,bill = face(body)
    wings = [wing(body,s) for s in (-1,1)]
    tail = obj("Tail pitch",parent=body,pos=(-.565,0,-.015))
    fan = [feather(tail,"Rectrix",(0,i*.022,.003*i),1.32-.021*abs(i),
                   .091,pi/2,"Cobalt","Ice") for i in range(-4,5)]
    feet = []
    for s in (-1,1):
        foot = obj("Ankle",parent=root,pos=(.01,.164*s,0))
        feet.append(foot)
        strand("Tarsus",[(0,0,.03),(-.092,0,.18),(.028,0,.39)],.026,"Horn",foot)
        # Three forward toes and one opposing hallux on a round bamboo perch.
        for i in (-1,0,1,2):
            direction = -1 if i==2 else 1
            arc = (1.43 if i==2 else 1.65-.33*abs(i))*direction
            spread = -.017*s if i==2 else i*.072
            digit = []
            for j in range(7):
                t = j/6
                r = .127+.005*(1-t)
                digit.append((r*sin(arc*t),spread*t,r*cos(arc*t)-.115))
            strand("Toe",digit,.016,"Claw",foot,[1.16,1,.96,.93,.91,.85,.66])
            tip = digit[-1]
            strand("Talon",[tip,(tip[0]+.003*direction,spread,tip[2]-.03),
                             (tip[0]-.016*direction,spread,tip[2]-.068)],
                   .011,"Ink",foot,[1,.68,.045])
    return SimpleNamespace(root=root,body=body,head=head,eyes=eyes,bill=bill,
                           wings=wings,tail=tail,fan=fan,feet=feet)
