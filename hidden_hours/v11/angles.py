"""Five independent camera tracks. Absolute MapV2 pictures, stop exclusive."""
from dataclasses import dataclass

from mathutils import Vector as V

from . import cinema
from .contract import CONTACT, PROOF, SECOND_CONTACT


@dataclass(frozen=True)
class Angle:
    name: str
    kind: str
    first: int
    stop: int
    focal: float
    sample: int

    def includes(self, frame):
        return self.first <= frame < self.stop


# The original wide-to-macro cut interrupts a page. Keep the two physical
# cameras separate so an exposure never interpolates across the cut.
CUTS = (
    Angle("release", "flight", 480, 538, 98., 489),
    Angle("pass", "flight", 538, 609, 128., 574),
    Angle("reach", "feet", 609, 668, 100., 640),
    Angle("grasp", "feet", 668, 693, 100., 683),
    Angle("rest", "flight", 693, 720, 132., 701),
)
BY_NAME = {cut.name: cut for cut in CUTS}
# Numeric intervals from the checked Windows edit. The private file alone
# owns the content. Use a page's own first picture for the reveal age.
PAGES = ((6, 2, 467, 518), (7, 1, 538, 567), (7, 2, 567, 590),
         (8, 1, 590, 601), (8, 2, 601, 621),
         (9, 1, 668, 693), (9, 2, 693, 734))


def check_pages(pages):
    records = tuple((p.line, p.part, p.first, p.stop) for p in pages
                    if p.first <= PROOF[1] and p.stop > PROOF[0])
    if records != PAGES:
        raise ValueError("Check the verified landing page numbers and timings")


def choose(name, kind, picture):
    cut = BY_NAME[name]
    if kind != cut.kind or not cut.includes(picture):
        raise ValueError(f"{name} requires {cut.kind} and pictures {cut.first} to {cut.stop-1}")
    return cut


def _gate(cut, subject, direction, width, focus, stop):
    """Specify the visible width in metres at the aim, keeping the prime lens fixed."""
    position = subject + V(direction).normalized() * (width*cut.focal/36.)
    return cinema.Setup(position, subject, focus, cut.focal, stop)


def _release(ctx, frame, cut):
    # At push-off the primaries climb out past the belly. Move the lens away
    # before the first full extension. Let the bill lead as the stem clears.
    unfold = cinema._smooth(475, 502, frame)
    follow = cinema._smooth(474, 544, frame)
    centre = cinema._trace(ctx, frame)
    aim = centre + V((-.038+.111*follow, -.005, .005+.0009*unfold))
    return _gate(cut, aim, (.88-.46*follow, -1., .042+.10*follow),
                 .390+.263*unfold, cinema._eye(ctx, frame), 12.)


def _pass(ctx, frame, cut):
    # A shallower, side-on tracking line. The animal crosses the centre
    # under its own power while the camera slows to meet the approaching rail.
    pan = cinema._smooth(531, 612, frame)
    follow = cinema._smooth(540, 591, frame)
    aim = cinema._trace(ctx, frame) + V((.084-.141*follow, 0., .003+.004*pan))
    return _gate(cut, aim, (.064+.413*pan, -1., -.071+.145*pan),
                 .657-.050*pan, cinema._eye(ctx, frame), 11.)


def _reach(ctx, frame, cut):
    # Lead the unfurling toes. A slight move around the rear of the rail
    # brings the first grains up into the shot as the action decelerates.
    pad = V(ctx.bird.foot_world(frame, 0))
    travel = cinema._smooth(600, 672, frame)
    settle = cinema._smooth(645, 674, frame)
    aim = V((pad.x+.010-.006*travel, -.003, pad.z+.002))
    aim = aim.lerp(V((.001, -.003, .001)), .47*settle)
    focus = pad+V((.0015, 0., -.001))
    return _gate(cut, aim, (-.44-.54*travel, -1., -.10+.29*travel),
                 .117-.033*travel, focus, 18.)


def _grasp(ctx, frame, cut):
    # Look diagonally down the rail. At 689 this side separates all six
    # forward claws and the backs of both feet. Allow room for the low tips.
    pad = V(ctx.bird.foot_world(frame, 0))
    dolly = cinema._smooth(663, 695, frame)
    land = cinema._smooth(668, CONTACT+2, frame)
    curl = cinema._smooth(CONTACT, 692, frame)
    aim = V((.55*pad.x-.003, -.0017, .52*pad.z+.0011-.0017*land))
    # A camera reaction, not a displacement of the contact surface.
    for event, amplitude in ((CONTACT, .000164), (SECOND_CONTACT, .000069)):
        aim.z += cinema.recoil(frame-event, amplitude)
    focus = pad+V((.001+.004*curl, -.0003, -.0004-.0026*curl))
    return _gate(cut, aim, (.403-.10*dolly, -1., .416+.128*dolly),
                 .109-.023*dolly, focus, 22.)


def _rest(ctx, frame, cut):
    # Breathe back in as the wing folds. Start the focus travel on the
    # weighted feet and follow it up toward the cheek and the active eye.
    fold = cinema._smooth(696, 723, frame)
    rise = cinema._smooth(691, 706, frame)
    centre = cinema._trace(ctx, frame)
    aim = centre + V((-.013-.011*fold, 0., -.009+.007*rise))
    pad = V(ctx.bird.foot_world(frame, 0))
    focus = pad.lerp(cinema._eye(ctx, frame), .18+.82*rise)
    return _gate(cut, aim, (-.278+.324*fold, -1., .211-.114*fold),
                 .589-.30*fold, focus, 14.)


_MOVES = {"release": _release, "pass": _pass, "reach": _reach,
          "grasp": _grasp, "rest": _rest}


def optics(ctx, frame, name):
    """A handle uses the same camera as the take, even across a hard cut."""
    cut = choose(name, ctx.kind, ctx.frame)
    if ctx.bird is None:
        raise ValueError("The chosen camera needs the actual bird")
    return _MOVES[name](ctx, frame, cut)
