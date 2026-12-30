"""Edit-time states for the two private device faces. Only fictional visits here."""
from dataclasses import dataclass

import records
from .interaction import cues, sample


def example():
    """Create the species-specific illustration from just the example schedule."""
    source = records.validate(records.example())
    if source["demonstration"] is not True:
        raise ValueError("V11 needs the explicit illustration")
    rows = [dict(id=row["id"], date=row["date"], time=row["time"], species="Great tit")
            for row in source["rows"]]
    counts = records._counts(rows, True)
    focus = source["focus"].copy()
    if (counts != source["counts"] or len(rows) != 20
            or [h for h, n in enumerate(counts) if n == max(counts)] != [8, 12]
            or rows[focus["first"]] != dict(id="A017", date="12 Jan",
                                           time="08:59", species="Great tit")):
        raise ValueError("The illustration schedule no longer matches the edit")
    return dict(rows=rows, counts=counts, focus=focus, demonstration=True)


@dataclass(frozen=True)
class Sheet:
    number: int       # zero-based last visible row
    date: str
    time: str
    species: str
    column: int       # -1 for no active input, otherwise 0-based field
    stored: bool


def _type(value, first, last, frame):
    if frame < first:
        return ""
    if frame >= last or last <= first or len(value) < 2:
        return value
    return value[:1 + int((len(value)-1)*(frame-first)/(last-first))]


def sheet(ctx, tab, frame):
    c = cues(ctx)
    if frame < c.desk_start + 36:
        n = tab["focus"]["first"] - 1
        return Sheet(n, **_fields(tab, n), column=-1, stored=True)
    again = frame >= c.insert_end
    n = tab["focus"]["later" if again else "first"]
    if frame >= (c.repeat if again else c.enter):
        return Sheet(n, **_fields(tab, n), column=-1, stored=True)
    row = tab["rows"][n]
    if again:
        # The second insert begins with the row in edit mode, ready for Enter.
        return Sheet(n, **_fields(tab, n), column=3, stored=False)
    date = _type(row["date"], c.desk_start+42, c.date, frame)
    clock = _type(row["time"], c.date+1, c.date+9, frame)
    name = _type(row["species"], c.date+10, c.species, frame)
    column = 1 if frame <= c.date else 2 if frame < c.date+10 else 3
    return Sheet(n, date, clock, name, column, False)


def _fields(tab, n):
    return {key: tab["rows"][n][key] for key in ("date", "time", "species")}


@dataclass(frozen=True)
class Hours:
    """All marks are absolute V11 pictures. Only stop is exclusive."""
    first: int
    cut: int
    sheet: int
    dates: int
    lift: int
    last: int
    hold: int
    stop: int


def hours(ctx):
    """Apply the original hours.py fractions after the single MapV2 cut."""
    if ctx.kind != "desk":
        return None
    scene = next(row for row in ctx.timeline["scenes"] if row["id"] == "11")
    first = scene["start"]
    stop = first + scene["n"]
    if ctx.last < first or ctx.first >= stop:
        return None
    offset, = scene["cuts"]
    cut = first + offset

    def at(fraction):
        return cut + round((stop-1-cut)*fraction)

    return Hours(first, cut, at(.015), at(.11), at(.27), at(.54), at(.58), stop)


def moments(ctx, tab=None):
    """Emit contiguous intervals only when one piece of displayed content changes."""
    if tab is None:
        tab = example()
    chapter = hours(ctx)
    last = None
    for frame in ctx.frames:
        page = (chapter if chapter and chapter.first <= frame < chapter.stop
                else sheet(ctx, tab, frame))
        state = (sample(ctx, frame).display, page)
        if last != state:
            if last:
                yield start, frame, last
            last, start = state, frame
    yield start, ctx.last + 1, last
