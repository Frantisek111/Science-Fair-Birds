"""Close plumage carried on each of the three articulated leading edges."""
from math import cos, sin, tau
from random import Random

from mathutils import Vector as V

from . import groom, vane
from .anatomy import Shell

# Longitudinal dimension and two ellipse radii of the buried soft tissues.
# Dimensions are in mm in these construction functions.
_ARMS = ((16.65, 3.64, 1.68), (19.42, 3.08, 1.32), (15.88, 1.93, .93))
_UNIT = V((1., 0., 0.))


def _position(index, t, a):
    """Taper at both ends. The remiges supply the longer trailing edge."""
    length, breadth, depth = _ARMS[index]
    f = min(.9997, max(.0003, t))
    arch = sin(f*tau*.5)**.38
    profile = (.13+.87*arch)*(1.-.19*f)
    b = breadth*profile
    h = depth*profile
    normal = V((-.2*cos(f*tau*.5), h*cos(a), b*sin(a))).normalized()
    p = V((-.77+(length+1.54)*t, b*cos(a), h*sin(a)*(.95+.05*cos(2*a))))
    return p, normal


def _pigment(index, t, a):
    dark = vane.SLATE.lerp(vane.MOSS, .76 if index == 0 else .05)
    dark = dark.lerp(vane.ASH, .132+.079*sin(3.83*t+7.*a))
    light = vane.ASH.lerp(vane.SILVER, .25+.24*t)
    return dark.lerp(light, .44*(1.-sin(a)))*(.85+.07*sin(8*a+11*t))


def _coat(bird, parent, index, label, side, brush, detailed):
    rng = Random(19729+index*300+side)
    field = groom.Fibres()
    attempts = (1900, 1640, 1020)[index]
    # The arm and the hand point towards the rump when folded. The forearm
    # returns toward the face, so its contour tips must point in reverse.
    direction = -1. if index == 1 else 1.
    for i in range(attempts if detailed else int(.47*attempts)):
        t = (i+rng.random())/attempts
        a = rng.uniform(-tau*.5, tau*.5)
        step = direction*rng.uniform(.069, .172)*(1.-.16*index)
        sweep = rng.uniform(-.17, .19) - .31*side*cos(a) + .09*sin(17*t+4*a)
        base, nb = _position(index, t, a)
        mid, nm = _position(index, t+.52*step, a+.61*sweep)
        end, ne = _position(index, t+step, a+sweep)
        tangent = (end-base).cross(nm).normalized()
        if tangent.length_squared < .98:
            tangent = _UNIT.cross(nm).normalized()
        thickness = rng.uniform(.26, .64)*(1.-.133*index)
        normal_end = nm.lerp(ne, .63).normalized()
        width = rng.uniform(.166, .34)
        tint = _pigment(index, t, a)*rng.uniform(.83, 1.12)
        # One loose tip plus several narrow barb ribbons sharing its flow.
        for j in range(6 if detailed else 4):
            q = width*rng.uniform(-1., 1.) if j else 0.
            length = rng.uniform(.88, 1.19) if j else .9
            h = thickness*(rng.uniform(.74, 1.38) if j else .72)
            v = tangent*q
            root = base-.052*nb+.25*v
            crest = mid+.74*h*nm+.87*v
            last = end+(end-mid)*(2.*length-2.)+h*normal_end+v
            weight = width*.64 if not j else rng.uniform(.019, .042)
            field.tuft(root*.001, crest*.001, last*.001, nm, tangent, weight*.001,
                       tint*rng.uniform(.92, 1.11), rng.uniform(.51, .67),
                       (0., 0., 0.), rng.uniform(.92, 1.15))
    return field.publish(bird, label+" | Marginals", brush, joint=parent)


def build(bird, parent, index, label, side, material, brush, detailed):
    """A closed, pigmented core stays just beneath the directional feather layer."""
    parts, rows = Shell(), []
    for i in range(29):
        t = i/28.
        row = []
        for j in range(40):
            a = tau*j/40
            p, normal = _position(index, t, a)
            row.append(((p-.042*normal)*.001, _pigment(index, t, a)))
        rows.append(row)
    parts.strip(rows, caps=True)
    bird.mesh(label+" | Skin", parts, material, parent)
    return _coat(bird, parent, index, label, side, brush, detailed)
