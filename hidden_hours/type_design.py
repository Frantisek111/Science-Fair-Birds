"""Vocal timing and composition for The Hidden Hours, independent of Blender."""
from dataclasses import dataclass, field
import json
from math import ceil, isfinite
from pathlib import Path

MIN_SECONDS = .20


@dataclass(frozen=True)
class Phrase:
    first: int  # global, inclusive
    stop: int   # global, exclusive
    words: tuple[str, ...] = field(repr=False)


def _partition(run, fps):
    """Prefer readable, short groups. Look ahead so a final syllable isn't stranded."""
    # Each entry is one timed row. Never guess word times within a supplied row.
    n = len(run)
    cost = [float("inf")] * n + [0.]
    groups = [None] * n
    for i in reversed(range(n)):
        first, stop = run[i].first, run[i].stop
        words = ()
        for j in range(i, min(n, i + 5)):
            words += run[j].words
            stop = max(stop, run[j].stop)
            # At a handover, only one phrase owns the picture.
            last = min(stop, run[j+1].first) if j+1 < n else stop
            seconds = (last - first) / fps
            length = len(" ".join(words))
            # A brief row should join its neighbours before we consider
            # dropping an isolated flash. Do not bridge a rest to achieve it.
            score = (1000 * (seconds < MIN_SECONDS)
                     + (seconds - 1.55) ** 2 + 15 * max(0, .68 - seconds) ** 2
                     + .09 * max(0, length - 17) ** 2 + max(0, len(words) - 4) ** 2)
            if score + cost[j+1] < cost[i]:
                cost[i] = score + cost[j+1]
                groups[i] = (j+1, Phrase(first, last, words))
    i = 0
    while i < n:
        i, phrase = groups[i]
        yield phrase


def phrases(path, fps):
    """Read only the reviewed UTF-8 array. Never echo user text in an error."""
    try:
        rows = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except OSError:
        raise OSError("Cannot read the private word file") from None
    except ValueError:
        raise ValueError("Check the encoding and JSON of the private word file") from None
    if not isinstance(rows, list):
        raise ValueError("Expected an array of timed words")
    run = []
    previous, end = -float("inf"), -float("inf")
    page_break = False
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not isinstance(row.get("text"), str):
            raise ValueError(f"Check the text field in private row {number}")
        a, b = row.get("startMs"), row.get("endMs")
        if (not all(type(t) in (float, int) and isfinite(t) for t in (a, b))
                or a < previous or b <= a):
            raise ValueError(f"Check order and timing in private row {number}")
        previous = a
        if b <= 0:
            continue
        if any(c == "\x00" or "\ud800" <= c <= "\udfff" for c in row["text"]):
            raise ValueError(f"Check the Unicode in private row {number}")
        words = tuple(row["text"].split())
        first, stop = (ceil(t * fps / 1000) for t in (a, b))
        # A breath longer than three pictures at 24 fps ends the group.
        if run and (a - end > 125 or not words or page_break):
            if first < max(unit.stop for unit in run):
                raise ValueError(f"Overlapping page or silence in private row {number}")
            yield from _partition(run, fps)
            run = []
        if not words:
            continue
        if run and first == run[-1].first:
            other = run.pop()
            words, stop = other.words + words, max(stop, other.stop)
        run.append(Phrase(first, stop, words))
        end = b
        page_break = row.get("pageBreakAfter", False)
    yield from _partition(run, fps)


def sections(ctx, phrase):
    """Local half-open ranges. Keep the original phrase for its global phase."""
    cuts = (0, *ctx.cuts, ctx.n)
    for a, b in zip(cuts, cuts[1:]):
        first = max(a, phrase.first - ctx.start)
        stop = min(b, phrase.stop - ctx.start)
        if first < stop:
            yield first, stop


# Available areas in the camera gate, from the lower left. Keep the chart,
# closing title, screen contents and the eye on the other side of these edges.
_FEEDER = (.070, .685, .462, .895)
_PHONE = (.075, .615, .396, .842)
_LAPTOP = (.080, .812, .505, .940)
_BOXES = {
    "01": (.112, .600, .555, .806),
    "02": (.080, .572, .452, .758),
    "03": (.085, .595, .437, .808),
    "06": (.069, .685, .439, .902),
    "07": (.068, .666, .420, .875),
    "08": _PHONE, "09": _LAPTOP,
    "10a": _FEEDER, "10b": _PHONE, "10c": _FEEDER,
    "10d": _LAPTOP, "10e": _FEEDER, "10f": _FEEDER,
    "11": (.183, .845, .817, .943),
    "12": (.095, .740, .526, .934),
}


def _glide(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2*t)


def box(ctx, i, phrase=None):
    """Optional ctx.type_box(i) gives (left, bottom, right, top) or None."""
    override = getattr(ctx, "type_box", None)
    area = override(i) if override else None
    if area is None:
        if ctx.id == "04":
            # The first stroke takes the shoulder through the trailing letters.
            lift = _glide((i - ctx.event("launch") + 5) / (.95 * ctx.fps))
            area = (.105 - .036*lift, .643 + .094*lift,
                    .525 - .036*lift, .842 + .094*lift)
        elif ctx.id == "05":
            # Settle on the open side of the rail before the claw closes.
            arrive = _glide((i - ctx.contact + ctx.fps) / (.75 * ctx.fps))
            area = (.070, .536 - .114*arrive, .429, .668 - .114*arrive)
        else:
            area = _BOXES[ctx.id]
    if ctx.id == "06" and phrase is not None and ctx.segment(i)[0] == 1:
        bite = ctx.event("bite")
        if phrase.first >= ctx.start + bite + 38:
            # A fresh page arrives after the cheek has cleared the left side.
            area = (.080, .740, .380, .920)
        elif phrase.stop > ctx.start + bite + 19:
            # The opening view carries the reservoir across the right side.
            # Keep one type size and move with its edge as the hull falls.
            drift = .12 * _glide((i-bite-19) / 8.)
            area = (.740-drift, .740, .880-drift, .900)
    if ctx.id == "09" and i < ctx.cuts[1]:
        # Match the wide view to the tighter pass over the Enter key.
        area = (.080, .820, .420, .940) if i < ctx.cuts[0] else (.090, .820, .450, .940)
    left, bottom, right, top = area
    if (ctx.id == "04" and phrase is not None
            and phrase.first == ctx.start + ctx.n - 8 and phrase.stop > ctx.start + ctx.n):
        # MapV2 starts 04 at 468. The measured trailing edge of the supplied
        # phrase needs another .05 of the gate to brush the primary feathers.
        nudge = .080 if ctx.start == 468 else .030
        left, right = left + nudge, right + nudge
        bottom, top = bottom - .151, top - .151
    if not (0 <= left < right <= 1 and 0 <= bottom < top <= 1):
        raise ValueError(f"Invalid type area in {ctx.id} at {i+1}")
    safe = max(.055, left), max(.055, bottom), min(.945, right), min(.945, top)
    if safe[0] >= safe[2] or safe[1] >= safe[3]:
        raise ValueError(f"Type area outside safe gate in {ctx.id} at {i+1}")
    return safe
