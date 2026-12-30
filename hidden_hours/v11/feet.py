"""A plantar cushion, hock and four independently rolling digits per foot."""
from math import atan2, ceil, cos, exp, hypot, pi, sin, tau
from random import Random

from mathutils import Euler, Vector

from .anatomy import Shell, _section, animate, hook, keratin_finish, material, rgb, shape
from .contract import CONTACT, LAUNCH, RAIL_RADIUS, RAIL_TOP, SECOND_CONTACT, TAKEOFF
from .motion import ease


_PIVOT = Vector((0., 0., .00132))
_TARSUS = .0184
_HOCK = _TARSUS-.00075  # joint centre along the tarsus from the ankle pivot
_BLUE, _SCALE, _FOLD = rgb("495664"), rgb("909fae"), rgb("413e44")
_SOLE, _DUST = rgb("987c6d"), rgb("765d4a")
_HORN, _EDGE, _QUICK = rgb("353437"), rgb("838077"), rgb("927b71")
_STEPS = 4
_PAD = (
    # Height, anterior and lateral radii, centre X in mm.
    (0., .055, .105, 0.), (.026, .625, 1.28, .013),
    (.19, 1.34, 1.775, .052), (.49, 1.727, 2.04, .052),
    (.93, 1.81, 2.08, .09), (1.38, 1.686, 2.026, .111), (1.7, 1.51, 1.94, .09),
    (2.18, 1.15, 1.48, -.08), (2.94, .988, 1.12, -.046),
    (4.38, .824, .86, -.039), (7.5, .732, .742, -.073),
    (10.4, .715, .701, -.042), (14.2, .765, .79, .017),
    (16.88, .884, .915, -.026), (18.31, .986, .948, -.082),
    # Roll the tendon over the joint and bury the closing face inside
    # the tibial cuff. Its former full-width end protruded in Grasp.
    (18.94, 1.023, .997, -.102), (19.24, .931, .897, -.083),
    (19.54, .613, .584, -.034), (19.72, .138, .128, 0.),
)


# Position, rise in mm, forward displacement as a fraction of the interval,
# and pigment. The same row positions keep every unroll key and talon index.
# A shallow rolled edge avoids the deep undercut shadow on every W03 scale.
_LIP = (
    (0., -.006, 0., .28), (.044, -.002, 0., .37), (.136, .005, 0., .56),
    (.42, .012, .002, .63), (.73, .021, .005, .73), (.873, .031, .010, .84),
    (.933, .033, .012, .91), (.958, .022, .008, .69),
    (.98, .003, .001, .36), (1., -.006, 0., .28),
)


def _plates(stations, step):
    """Spend extra rows on each turned edge, even on the short terminal scales."""
    for k, (start, end) in enumerate(zip(stations, stations[1:])):
        span = end-start
        for p, q in zip(_LIP, _LIP[1:]):
            n = ceil(abs(span)*(q[0]-p[0])/step)
            for j in range(n):
                f, height, advance, tone = (a+(b-a)*j/n for a, b in zip(p, q))
                yield start+span*f, height, span*advance, tone, k
    yield stations[-1], _LIP[-1][1], 0., _LIP[-1][3], len(stations)-2


def _cells(mm, a, phase):
    """Interleaved oval reticula. Blend over a row boundary without a step."""
    v = 2.67*mm+.224*sin(3.*a+.83*mm+phase)+.124*cos(7.*a-.91*mm)
    u = 13.*a/tau+.26*sin(2.*a+1.6*mm+phase)+.12*cos(5.*a-.92*mm)
    x, y = abs(u-round(u)), abs(v-2.*round(.5*v))
    radius = min(3.63*x*x+2.54*y*y, 3.63*(.5-x)**2+2.54*(1.-y)**2)
    return 1.-ease(.065, 1.09, radius)


def _lip_polish(plate, tone, a, phase):
    """Short worn arcs on the turned lip, fading into the small side scales."""
    # Use the unmodulated course tone. It falls to .28 on both sides of
    # the row boundary, so the next shield can have its own wear pattern.
    lip = plate*plate*ease(.63, .90, tone)
    if not lip:
        return 0.
    patch = .65*sin(3.*a+phase)+.35*cos(5.*a-1.3*phase)
    return lip*ease(-.28, .75, patch)


def _skin(plate, tone, cell, soft, stain, mottling, *, polish, sole=1.):
    """Warm, compliant skin beneath a colder, weathered shield."""
    colour = _BLUE.lerp(_SCALE, .18+.42*plate*tone+.19*cell)
    colour = colour.lerp(_SOLE, (.51+.34*cell)*soft*sole).lerp(_DUST, .43*stain)
    crease = plate*(1.-ease(.26, .59, tone))+(1.-plate)*.62*(1.-cell)
    colour = colour.lerp(_FOLD, (.32+.19*soft)*crease)*mottling
    hard = plate*tone
    finish = (.65-.136*hard+.053*crease-.103*polish,
              .091+.134*soft-.063*hard, .228+.093*hard+.032*polish)
    return colour, finish


def _worn_scale(ink, finish, wear):
    """Cooler, smoother keratin. Keep the scattering of the underlying tissue."""
    rough, scatter, specular = finish
    return ink.lerp(_SCALE, .098*wear), (rough-.104*wear, scatter, specular+.063*wear)


def _shank(bird, parent, side, label, mat):
    shell, rows, weights, finish = Shell(), [], [], []
    # Long front plates give way to short, tightly stacked scales above
    # the metatarsal pad. Keep the low anchor and its cap exactly at zero.
    stops = (19.72, 17.45, 14.19, 11.46, 8.29, 5.79, 4.26, 3.38,
             2.81, 2.32, 1.91, 1.59, 1.30)
    heights = [(1.3*(i/26.)**1.72, 0., 0., 0., 0) for i in range(26)]
    heights.extend(reversed(list(_plates(stops, .078))))
    for z, lip, advance, tone, index in heights:
        width, depth, offset = _section(_PAD, z)
        shaft = ease(2.11, 4.38, z)*ease(19.72, 17.76, z)
        joint = ease(1.34, 2.12, z)*ease(5.35, 3.06, z)
        heel = ease(.026, .43, z)*ease(2.32, 1.17, z)
        wall = ease(.12, .52, z)*ease(2.68, 1.82, z)
        spread = .31+.69*ease(3.84, 1.61, z)
        bridge = ease(.92, 1.34, z)*ease(4.58, 3.14, z)
        slide = .13*sin(1.26*z+side)+.12*sin(2.13*index+side)
        bias = .32*cos(1.79*index+.7*side)
        # A slim bow under the tendon, fading to zero at both joint centres.
        bow = sin(pi*ease(2.1, 18.4, z))
        offset -= bow*(.146+.086*side)
        width *= 1.-.048*bow
        row = []
        for j in range(56):
            a = tau*j/56.
            x, y = cos(a), sin(a)
            roll = .18*sin(1.91*z+side*y)+.115*side*y
            plate = ease(-.18, .51, x+roll)*ease(1.47, 2.53, z)
            plate += (1.-plate)*joint*(.22+.16*y)
            skew = (.33*side*y+.148*sin(3.*a-.51*z)+.115*cos(2.*a+side))*(shaft+.32*joint)
            # Redistribute existing rows on the broad lower shields. Warp
            # the finished height so even a swept corner at the hinge stays
            # fixed. The displacement fades out before the upper tendon.
            level = z+skew+advance*plate
            exposed = ease(3.38, 4.5, level)*ease(11.46, 7.88, level)
            shift = .164*sin(1.58*(level-5.)+.42*side)+.057*sin(2.7*level+.3*side)
            relief_bias = .26*sin(2.61*index+side)+.21*cos(3.*a-.81*index+side)
            cell = _cells(z-.66*max(0., z-4.1)+.094*sin(2.*a+side), a, side)
            tendon = exp(-((x+.84+.038*sin(.7*z))/.132)**2)
            trough = ease(-.91, -.998, x)
            # The ventral cushion runs into three toe roots at the front
            # and a single off-centre one at the back. Keep the sole fixed.
            valley = heel*exp(-((x+.17+.085*side*y)/.32)**2)
            webs = heel*ease(.24, .81, x)*exp(-((abs(y)-.34)/.125)**2)
            lobe = heel*ease(-.42, -.85, x)*exp(-((y-.14*side)/.44)**2)
            wear = .73+.17*sin(2.*a+1.47*z)+.11*sin(5.*a-.37*z+side)
            relief = lip*plate*wear+.067*shaft*tendon-.089*valley
            # At either end of a plate the relief returns to the same bed.
            relief += (lip-_LIP[0][1])*plate*wear*exposed*relief_bias
            relief += .061*(cell-.46)*(1.-plate)*ease(.035, .21, z)*(1.-.67*shaft)
            relief += heel*(.071*sin(3.*a+side*.4)+.04*cos(5.*a-.41))+.119*lobe-.105*webs
            stain = exp(-((z-6.1-side*1.3)/1.13)**2-((y-.7*side)/.32)**2)
            stain += .6*exp(-((z-13.25+side*.63)/.72)**2-((x-.51)/.32)**2)
            # Keep the actual cell relief and both lobes. Compress the
            # colour range across the exposed wall and tuck the warm skin
            # under its rounded edge independently of tissue softness.
            tint = cell+.72*wall*(1.-plate)*(.48-cell)
            mottling = 1.+.078*sin(3.*a+2.7*z)+.073*sin(2.61*index+side)*plate
            mottling += heel*(.21*(tint-.5)+.086*sin(3.*a+side+3.1*z))
            fold = sin(3.*a+side)
            soft = ease(2.12, .12, z+.19*fold*heel)
            sole = ease(.83, .19, z+.09*fold*heel)
            # Small scales break up the dark seams at the flexing heel.
            contrast = 1.+(.53*relief_bias-.20)*ease(1.59, 2.61, z)*ease(9., 5., z)
            polish = _lip_polish(plate, tone, a, side+2.37*index)
            # Two unequal paths of wear along each long shield. The offset
            # can change between plates because both lips end at tone .28.
            ridge = 0.
            if shaft and plate:
                across = side*y+slide
                split = max((.68+bias)*exp(-((across+.36)/.24)**2),
                            (.68-bias)*exp(-((across-.38)/.31)**2))
                polish *= 1.-.67*shaft*(1.-split)
                ridge = shaft*plate*ease(.34, .82, tone)*split
            pigment, surface = _skin(plate, .61+(tone-.61)*wear*contrast, tint,
                                     soft, stain, mottling, polish=polish, sole=sole)
            pigment = pigment.lerp(_FOLD, .37*shaft*trough+.28*valley+.32*webs)
            pigment = pigment.lerp(_SCALE, .52*shaft*tendon)
            # Keep the relieved cushion, both pivots and the loading keys.
            # The slender unfeathered shaft bows inward under the tendon.
            free = bow*ease(3.38, 6.8, level)
            inward = free*(.263-.056*side+.042*cos(.33*z))
            p = .001*Vector((offset+x*(width+relief)-.152*free,
                             y*(depth+relief)-side*inward, level+exposed*shift))
            # Follow the tendons over the front of the joint. Break the
            # finish over the existing small scales and leave the sole bare.
            if bridge and x > .18:
                front = bridge*ease(.18, .64, x)
                across = side*p.y*1000.+.058*sin(3.3*z+side)
                ridge = max(ridge, front*_root_wear(across, spread)*(.46+.54*cell))
            if ridge:
                pigment, surface = _worn_scale(pigment, surface, ridge)
            if z > 16.:
                root = ease(16.74, 19.44, z+.28*sin(3.*a+side)-.21*x)
                pigment = pigment.lerp(_FOLD, .76*root)
            row.append((p, pigment))
            weights.append(ease(.00132, .00318, p.z))
            finish.append(surface)
        rows.append(row)
    shell.strip(rows, caps=True)
    obj = bird.mesh(label+" | Plantar pad and tarsus", shell, mat, parent)
    keratin_finish(obj, finish)
    pivot = bird.empty(label+" | Tarsal hinge", parent, _PIVOT)
    hook(obj, pivot, _PIVOT, weights, "Tarsal rotation")
    return obj, pivot


def _cuff_surface(t, a):
    """Local tibia from hock to knee. The rear opens out first."""
    plume = sin(17.*a+3.*t)+.44*sin(11.*a-5.3*t)
    fan = ease(.039*cos(a), .69+.076*sin(a), t)
    radius = (.00072+.00282*fan)*(1.+.037*plume)
    z = .012*t+.00012*plume*(1.-t)
    return Vector((radius*cos(a), .92*radius*sin(a), z)), plume


def _cuff(bird, parent, label, mat):
    """Overlap the hock and disappear under the feathered thigh."""
    shell, rows = Shell(), []
    low, high = rgb("716f69"), rgb("d3cbaa")
    for i in range(23):
        t, row = i/22., []
        for j in range(44):
            a = tau*j/44.
            p, plume = _cuff_surface(t, a)
            ink = low.lerp(high, ease(.016, .39, t))*(.944+.054*plume)
            row.append((p, ink))
        rows.append(row)
    shell.strip(rows, caps=True)
    return bird.mesh(label+" | Tibial cuff", shell, mat, parent)


def _fringe(bird, cover, pivot, label, side, mat):
    """Grow from the tibial surface and comb the ends over the turning joint."""
    rng, shell, weights = Random(55642+side), Shell(), []
    shadow, straw, cream = rgb("716b5c"), rgb("b5ae8a"), rgb("dfdcc9")
    for i in range(88):
        a = tau*(i+rng.random())/88.
        n = Vector((cos(a), sin(a), 0.))
        along = Vector((-sin(a), cos(a), 0.))
        rear = .5*(1.-n.x)
        outside = .5*(1.+side*n.y)
        p, _ = _cuff_surface(rng.uniform(.18, .38), a)
        root = p-.00021*n
        # A short layer lies over the bend. An irregular longer row turns
        # back onto the shank, with more cover on the outside of each leg.
        reach = .00043+.00104*rear+.00074*outside+.00034*sin(3.*a+side)
        reach *= rng.uniform(.29, 1.31)
        radius = rng.uniform(.00101, .00139)+.00015*outside
        twist = .00045*n.y+rng.uniform(-.00023, .00023)
        colour = straw.lerp(cream, rng.uniform(.08, .51)).lerp(shadow, .12+.21*rear)
        for strand in range(5):
            spread = rng.uniform(-.00018, .00018) if strand else 0.
            tip = n*radius + along*(twist+spread)
            tip.x -= .00023*rear
            tip.z -= reach*rng.uniform(.78, 1.19)
            width = rng.uniform(.000017, .000042) if strand else .000107
            tint = colour*rng.uniform(.83, 1.08)
            rows = []
            for j in range(7):
                t = j/6.
                spine = root.lerp(tip, t)+sin(pi*t)*(.00039*n+.61*spread*along)
                ink = shadow.lerp(tint, ease(.02, .76, t))
                r = width*(.36+.64*ease(0., .31, t))*(1.-.98*ease(.32, 1., t))
                rows.append([(spine-r*along, ink*.88), (spine+.37*r*n, ink),
                             (spine+r*along, ink*.94)])
                weights.extend([ease(.16, .87, t)]*3)
            shell.strip(rows, loop=False, reverse=True)
    obj = bird.mesh(label+" | Hock fringe", shell, mat, cover)
    # In the aligned cuff frame the ankle lies below the hock. A full
    # hook weight maps each tip into the rigid tarsus, cancelling the
    # cuff's changing Z scale. The buried roots follow the cuff exactly.
    hook(obj, pivot, Vector((0., 0., -_HOCK)), weights, "Hock overlap")
    return obj


def _thigh(bird, side, label, mat):
    """Body-rooted down crosses the tarsus even when the hock tucks inside."""
    rng, shell = Random(29107+side), Shell()
    skin, stride = bird.skin.data.vertices, bird.sides
    # This patch stays behind the neck hook. Use the actual rest rings
    # and their colours so it follows the belly through the entire tuck.
    roots = [v.index for v in skin if -.0117 < v.co.x < -.0016
             and .0066 < side*v.co.y < .01154 and v.co.z < -.0091]
    rng.shuffle(roots)
    if not roots:
        raise ValueError("Check the feather tract over the tarsus")
    for i in roots[:164]:
        j = i-stride*rng.randint(4, 9)+side*rng.choice((-1, 0, 0, 1, 1, 2))
        p, q = skin[i], skin[j]
        tangent = (skin[i+1].co-skin[i-1].co).normalized()
        root_normal, tip_normal = p.normal.copy(), q.normal.copy()
        start = p.co-.00012*root_normal
        ink = bird.colors[i].lerp(bird.colors[j], .46)*rng.uniform(.8, 1.04)
        # Loose pale tips overlap the leg. The shorter neighbours vanish
        # among the surrounding breast feathers, breaking up the silhouette.
        reach = rng.uniform(.00052, .00146)
        curl = rng.uniform(-.00024, .00024)
        # A separate, pointed drape at either side of the keel. The
        # leading strands fan out first, then gather towards the shank.
        hem = exp(-((q.co.x+.0068)/.0036)**2-((side*q.co.y-.0092)/.0028)**2)
        drop = hem*(.00397-.00046*side)*rng.uniform(.68, 1.16)
        for strand in range(rng.randint(4, 7)):
            spread = rng.uniform(-.00029, .00029)
            length = rng.uniform(.79, 1.22)
            lift = reach*length
            tip = q.co+tip_normal*lift+spread*tangent
            tip.y += .44*hem*(side*.0094-tip.y)
            tip.z -= lift*(.36+.44*hem)+length*drop
            width = rng.uniform(.000021, .000053) if strand else .000127+.000064*hem
            tone = ink*rng.uniform(.89, 1.13)
            rows = []
            for step in range(5):
                t = step*.25
                normal = root_normal.lerp(tip_normal, t).normalized()
                centre = start.lerp(tip, t)+tangent*(curl*sin(pi*t)+spread*.19*(1.-t))
                centre += normal*((.00026+.00039*hem)*sin(pi*t)-.00012*sin(tau*t))
                radius = width*(1.008-t)**.72
                rows.append([(centre-tangent*radius, tone*.88),
                             (centre+normal*(.42*radius), tone*1.065),
                             (centre+tangent*radius, tone)])
            shell.strip(rows, loop=False, reverse=True)
    return bird.mesh(label+" | Thigh down", shell, mat, bird.body)


# Digit I opposes II–IV. Signed lateral positions are relative to the outside
# of this particular foot. Tissue and claw sweeps are angles at the rail axis.
_DIGITS = (
    ("I | Hallux", -1, .14, -.68, 1.54, .665),
    ("II | Medial", 1, -1.18, -3.72, 1.30, .538),
    ("III | Central", 1, .02, .10, 1.65, .617),
    ("IV | Lateral", 1, 1.18, 4.12, 1.408, .559),
)
_SIDES = 40
# Broad dorsal shields narrow around the nail bed. Skin folds on the
# opposite side occur at the joints, independently of these boundaries.
_SHIELDS = (
    (0., .123, .265, .454, .625, .764, .848, .916, .966, 1.),
    (0., .136, .261, .368, .544, .696, .826, .901, .958, 1.),
    (0., .108, .223, .316, .451, .537, .667, .779, .842, .917, .969, 1.),
    (0., .133, .228, .364, .449, .556, .694, .804, .897, .96, 1.),
)
_FOLDS = ((.181, .818), (.169, .478, .823), (.158, .353, .595, .854),
          (.168, .301, .461, .654, .839))


def _root_wear(across, fan):
    """Outward-positive rest millimetres, centred on digits II, III and IV."""
    medial = (across-fan*_DIGITS[1][2])/.29
    centre = (across-fan*_DIGITS[2][2])/.26
    lateral = (across-fan*_DIGITS[3][2])/.31
    return max(.83*exp(-medial**2), .69*fan*exp(-centre**2), exp(-lateral**2))


def _nail(t, a, dorsal, lateral, phase):
    """Crescent in the same polar coordinates as the toe, in millimetres."""
    fibre = a+.16*sin(a+phase)*t+.06*sin(2.*a+phase-1.6*t)
    ridge = .5+.32*sin(7.*fibre+phase)+.18*cos(12.*fibre-.93*t)
    r = .504*(1.-t)**.85+.013
    gap = .026+.092*(1.-t)+.21*sin(pi*t)
    keel = ease(.41, .98, dorsal)*ease(1., .35, t)
    gap += r*(1.+dorsal)*(.962+.042*ridge+.057*keel)
    # A deep dorsal keel and a narrower ventral edge, worn along the sides.
    half = lateral*r*(.728+.132*dorsal+.051*ridge-.049*keel)
    quick = ease(.64+.12*lateral, .01, t)*ease(.96, -.56, dorsal)
    wear = .047+.223*ridge+.28*abs(lateral)-.19*ease(.51, .93, t)
    ink = _HORN.lerp(_EDGE, max(0., wear)).lerp(_QUICK, .68*quick)
    ink *= .92+.12*sin(15.*fibre+.8*t)+.18*ridge
    # Interrupted lengthwise wear follows the dorsal fibres. Keep the
    # translucent root and the last fine point out of the highlight.
    polish = ease(.14, .82, dorsal)*ease(.025, .19, t)*ease(.975, .70, t)
    patch = .68*sin(11.*t+phase+1.3*lateral)+.32*cos(19.*t-2.*phase)
    polish *= (.42+.58*ridge)*ease(-.35, .76, patch)
    finish = (.428+.11*ridge-.06*keel-.076*polish,
              .035+.139*quick, .333-.05*quick+.028*polish)
    return gap, half, ink, finish


def _digit_rows(side, number):
    """Shape in millimetres, then hand the solver signed Y and gap in metres."""
    _, direction, root, end, sweep, claw = _DIGITS[number]
    phase = 1.85*number+1.6*side
    stain_at = .41+.175*sin(phase)
    fade_at = _FOLDS[number][0]+(.029, -.006, .061, .019)[number]+.011*side
    courses = list(_plates(_SHIELDS[number], .0093))
    for i in range(len(courses)+44):
        u, lip, advance, tone, index = courses[min(i, len(courses)-1)]
        nail = max(0., (i+1-len(courses))/44.)
        curve = .067+(sweep-.067)*u+claw*nail
        outward = side*(root+(end-root)*ease(0., 1., u)+.31*nail*end/4.)
        outward += .153*sin(pi*u)*sin(2.82*u+side+number)
        joint = min(_FOLDS[number], key=lambda v: abs(v-u))
        radius = .554+.18*ease(0., .139, u)-.204*u+.075*exp(-((u-.905)/.068)**2)
        radius *= 1.-(.032, .086, .011, .073)[number]*ease(.09, .41, u)
        # A long central course and narrower side digits. Bias the apex
        # over each joint and trail the corners back into smaller scales.
        bow = sin(pi*u)
        tilt = .025*sin(7.5*u+phase)
        arc = 6.6*curve
        along = nail+(u-1.)*(sweep-.067)/claw
        root_fade = ease(fade_at+.108, fade_at-.099, u)
        for j in range(_SIDES):
            a = tau*j/_SIDES
            dorsal, lateral = sin(a), cos(a)
            roll = .18*sin(13.*u+phase)*lateral+.083*sin(3.*a+21.*u)
            plate = ease(.031, .63, dorsal+roll)*ease(.034, .183, u)*ease(1.03, .892, u)
            edge = .71+.19*sin(2.16*arc+phase+2.*a)+.15*cos(1.32*arc-3.*a)
            skew = lateral*tilt+.031*(.44-lateral*lateral)+.007*sin(3.*a+8.*u+phase)
            theta = curve+(sweep-.067)*(plate*advance+skew*bow*ease(-.12, .65, dorsal))
            d = u-joint+.009*lateral*side
            crease = exp(-(d/.014)**2)+.48*exp(-((d-.029)/.009)**2)
            knuckle = exp(-((d+.016)/.056)**2)
            soft = ease(.38, -.86, dorsal)
            cell = _cells(arc, a, phase)
            relief = lip*plate*edge+(1.-.86*plate)*(.043*(cell-.46)-.052*crease)
            r = radius+.076*knuckle+.021*bow*sin(2.23*arc+phase)
            half = lateral*(r*(.94+.08*soft)+relief)
            # Compress the under-surface into lobes. Keep the low vertices
            # on the old 4 µm envelope and carve each fold away from it.
            gap = .004+.063*crease+.43*ease(.165, 0., u)
            gap += r*(1.+dorsal)*(1.-.52*ease(-.34, -1., dorsal))
            gap += relief*max(0., dorsal)+.018*(1.-cell)*soft*ease(-1., -.73, dorsal)
            stain = exp(-((u-stain_at)/.105)**2-((lateral+.4*side)/.69)**2)
            mottling = (.95+.092*sin(3.*a+19.*u+phase)+.068*sin(index*3.71+phase)*plate
                        +.055*cos(7.*a-3.1*arc)-.16*crease*(1.-plate))
            # Match the reticula on the pad, fading the first fold's
            # pigment separately on each toe. Keep its relief and flexion.
            blend = root_fade*ease(-.16, .41, dorsal)*(1.-plate)
            tint = cell+.72*blend*(.48-cell)
            mottling += .11*blend*crease
            polish = _lip_polish(plate, tone, a, phase+2.37*index)
            ink, finish = _skin(plate, .61+(tone-.61)*edge, tint, soft,
                                stain, mottling, polish=polish)
            if direction > 0 and root_fade and dorsal > 0.:
                across = root+side*half+.051*sin(17.*u+phase)
                ridge = root_fade*ease(0., .67, dorsal)*_root_wear(across, 1.)
                ink, finish = _worn_scale(ink, finish, ridge*(.46+.54*cell))

            # The nail bed sweeps further down one wall than the other.
            # Let colour show through the thin sheath before the section
            # changes shape. The last scale and claw share one smooth mesh.
            bed = along-.098*dorsal-.099*lateral*side+.044*sin(3.*a+phase)
            mix = ease(-.207, .159, bed)
            horn = ease(-.403, .216, bed+.041*sin(5.*a+phase))
            if mix or horn:
                depth, width, colour, sheen = _nail(nail, a, dorsal, lateral, phase)
                gap += (depth-gap)*mix
                half += (width-half)*mix
                rim = plate*exp(-((bed+.12)/.093)**2)
                gap += .018*rim
                ink = ink.lerp(colour, horn).lerp(_QUICK, .23*rim)
                finish = tuple(b+(e-b)*horn for b, e in zip(finish, sheen))
            # Only the excess 63 µm of gathered skin can relax as the toe
            # straightens. The low envelope, horn and planted pad stay fixed.
            relax = .000042*crease*soft*(1.-mix)
            yield (direction, theta, gap*.001, (outward+direction*half)*.001,
                   ink, finish, relax)


def _roll(direction, theta, gap, y, reach):
    # Unwind onto a tangent, preserving length along the centre of the toe.
    # Every analytic sample lies outside the rail since its squared radius
    # is (R+gap)^2+extension^2, including the underside of the claw.
    beta = theta*(1.-reach)
    extension = (RAIL_RADIUS+.00055)*(theta-beta)
    radial = RAIL_RADIUS+gap
    x = radial*sin(beta)+extension*cos(beta)
    z = radial*cos(beta)-extension*sin(beta)-RAIL_RADIUS
    return Vector((direction*x, y*(1.+.126*reach*theta), z))


def _digit(bird, parent, side, number, label, skin):
    samples = list(_digit_rows(side, number))
    shell = Shell()
    base = [(_roll(*s[:4], 0.), s[4]) for s in samples]
    shell.strip([base[i:i+_SIDES] for i in range(0, len(base), _SIDES)], caps=True)
    obj = bird.mesh(label+" | "+_DIGITS[number][0], shell, skin, parent)
    keratin_finish(obj, [s[5] for s in samples])
    previous, keys = None, []
    for k in range(1, _STEPS+1):
        reach = k/_STEPS
        points = [_roll(direction, theta, gap-reach*relax, y, reach)
                  for direction, theta, gap, y, _, _, relax in samples]
        key = shape(obj, f"Unroll {k}/{_STEPS}", points)
        if previous is not None:
            key.relative_key = previous
        keys.append(key)
        previous = key
    return obj, keys


def _aim(v):
    return Euler((-atan2(v.y, hypot(v.x, v.z)), atan2(v.x, v.z), 0.))


class Legs:
    def __init__(self, bird):
        skin = material("Scutes to talons | Blue grey", .56, grain=8260., bump=.000024,
                        keratin=True)
        cuff = material("Thigh | Down at hock", .79, grain=5410., bump=.000048)
        bird.feet = tuple(bird.empty(label+" | Load") for label in ("Near", "Far"))
        self.controls, bird.contact_surfaces = [], []
        for side, label, parent in zip((-1, 1), ("Near", "Far"), bird.feet):
            pad, pivot = _shank(bird, parent, side, label, skin)
            cover = _cuff(bird, parent, label, cuff)
            _fringe(bird, cover, pivot, label, side, cuff)
            _thigh(bird, side, label, cuff)
            digits = [_digit(bird, parent, side, j, label, skin) for j in range(4)]
            bird.contact_surfaces.append((pad, *(obj for obj, _ in digits)))
            self.controls.append((parent, side, pivot, cover, [keys for _, keys in digits]))

    def key(self, frame, p):
        for foot, control in zip(p.feet, self.controls):
            parent, side, pivot, cover, digits = control
            animate(parent, "location", foot.position, frame)
            animate(parent, "rotation_euler", foot.rotation, frame)
            inverse = foot.rotation.to_matrix().transposed()
            knee = p.body_world(Vector((-.003, side*.0078, -.006)))
            guide = p.body_world(Vector((-.009, side*.0085, -.008)))
            axis = (inverse @ (guide-foot.position)-_PIVOT).normalized()
            animate(pivot, "rotation_euler", _aim(axis), frame)
            hock = _PIVOT+axis*_HOCK
            bridge = inverse @ (knee-foot.position)-hock
            animate(cover, "location", hock, frame)
            animate(cover, "rotation_euler", _aim(bridge), frame)
            animate(cover, "scale", (1., 1., bridge.length/.012), frame)
            for keys, reach in zip(digits, foot.reach):
                for j, key in enumerate(keys):
                    animate(key, "value", min(1., max(0., _STEPS*reach-j)), frame)


def _surface_gap(obj, graph, origin):
    """Signed contact against the Y cylinder, including triangle interiors."""
    import numpy as np

    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.data
    points = np.empty(3*len(mesh.vertices), dtype=np.float32)
    mesh.vertices.foreach_get("co", points)
    transform = np.asarray(evaluated.matrix_world, dtype=np.float64)[[0, 2]]
    xz = points.reshape(-1, 3) @ transform[:, :3].T + transform[:, 3]
    xz -= (origin[0], origin[2]-RAIL_RADIUS)
    if not np.isfinite(xz).all():
        raise ValueError(f"{obj.name} has an invalid evaluated position")
    # A quad diagonal can flip as it flexes. Read the actual triangulation.
    mesh.calc_loop_triangles()
    ids = np.empty(3*len(mesh.loop_triangles), dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", ids)
    corners = xz[ids.reshape(-1, 3)]
    edges = np.roll(corners, -1, axis=1)-corners
    cross = corners[:, :, 0]*edges[:, :, 1]-corners[:, :, 1]*edges[:, :, 0]
    if np.any(np.all(cross > 1e-16, axis=1) | np.all(cross < -1e-16, axis=1)):
        return -RAIL_RADIUS
    dd = np.einsum("ijk,ijk->ij", edges, edges)
    t = -np.einsum("ijk,ijk->ij", corners, edges)/np.maximum(dd, 1.e-24)
    closest = corners+np.clip(t, 0., 1.)[:, :, None]*edges
    gap = float(np.sqrt(np.min(np.einsum("ijk,ijk->ij", closest, closest))))-RAIL_RADIUS
    if origin == RAIL_TOP:
        low = xz[:, 1] < RAIL_RADIUS+.013
        if np.any(xz[low, 0] > .016):
            raise ValueError(f"{obj.name} exceeds the feeder clearance envelope")
    return gap


def check_contact(ctx, subdivisions):
    """Inspect native keys and modifiers only within this study's handles."""
    import bpy

    bird = ctx.bird
    bite, depart = bird.pose.bite, bird.pose.depart
    windows = ((LAUNCH-8, LAUNCH+3, TAKEOFF), (CONTACT-16, SECOND_CONTACT+11, RAIL_TOP),
               (bite-3, bite+2, RAIL_TOP), (depart-8, depart+3, RAIL_TOP))
    report = []
    for start, end, origin in windows:
        lo, hi = max(ctx.first, start), min(ctx.last, end)
        if lo > hi:
            continue
        result = dict(first=lo, last=hi, samples=0, min_gap_m=[1., 1.], max_drift_m=0.)
        for tick in range(lo*subdivisions, hi*subdivisions+1):
            frame = tick/subdivisions
            ctx.scene.frame_set(int(frame), subframe=frame-int(frame))
            graph = bpy.context.evaluated_depsgraph_get()
            result["samples"] += 1
            for i, surfaces in enumerate(bird.contact_surfaces):
                touch = (CONTACT, SECOND_CONTACT)[i]
                locked = frame <= LAUNCH or touch <= frame <= depart
                gaps = [_surface_gap(obj, graph, origin) for obj in surfaces]
                least = min(gaps)
                result["min_gap_m"][i] = min(result["min_gap_m"][i], least)
                if least < -.000005 or (locked and abs(gaps[0]) > .000005):
                    raise ValueError(f"Bad grip at {frame} on foot {i}, gaps {gaps}")
                if not locked and least <= 0.:
                    raise ValueError(f"Early or late contact at {frame} on foot {i}")
                if locked:
                    sign = (-1, 1)[i]*(-1 if frame >= bird.pose.return_cut else 1)
                    target = Vector(origin)+Vector((0., sign*.010, 0.))
                    actual = bird.feet[i].evaluated_get(graph).matrix_world.translation
                    drift = (actual-target).length
                    result["max_drift_m"] = max(result["max_drift_m"], drift)
                    if drift > .000002:
                        raise ValueError(f"Pad {i} slid {drift} m at {frame}")
                if frame == CONTACT+1:
                    result.setdefault("gaps_at_683_m", []).append(gaps[0])
                    if abs(gaps[0]-.000925*i) > .000005:
                        raise ValueError(f"Check the visible separation of pad {i} at 683")
        report.append(result)
    return report
