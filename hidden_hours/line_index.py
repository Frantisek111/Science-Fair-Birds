"""Find the camera and local frame for a line in the private Blender cut."""
from collections import Counter
from dataclasses import dataclass
import json

import edit
import type_design


INDEX = "The Hidden Hours | Vocal index"


@dataclass(frozen=True)
class Section:
    line: int
    page: int
    first: int  # Zero-based screening offset
    stop: int   # Exclusive
    shot: str
    local: int  # One-based camera frame
    text: str


def read(path, clock, audit):
    """Split at real camera cuts. Leave the earlier proof's markers alone."""
    if clock.get("version") != "MapV2":
        return []
    path = path.with_name("words.json")
    pages = json.loads(path.read_text(encoding="utf-8-sig"))
    phrases = type_design.phrases(path, edit.FPS)
    scenes = [edit.scene(clock, sid) for sid in audit["ids"]]
    start = audit["start"]
    result = []
    previous = number = page = count = 0
    for row, phrase in zip(pages, phrases, strict=True):
        if (row["line"], row["page"]) == (number+1, 1):
            number, page = number+1, 1
        elif number and (row["line"], row["page"]) == (number, page+1):
            page += 1
        else:
            raise ValueError("Check the order of the private text groups")
        if (phrase.first < previous or phrase.stop > clock["frames"]
                or (phrase.first, phrase.stop) != (row["first"], row["stop"])):
            raise ValueError(f"Check the timing of line {number}")
        previous = phrase.stop
        count += len(phrase.words)
        for ctx in scenes:
            for a, b in type_design.sections(ctx, phrase):
                result.append(Section(number, page, ctx.start+a-start, ctx.start+b-start,
                                      ctx.id, a+1, " ".join(phrase.words)))
    if (number, count) != (30, 194):
        raise ValueError("Expected the complete owner line file beside MapV2")
    return result


def ranges(sections):
    """Half-open screening ranges, one per line even across camera changes."""
    spans = {}
    for row in sections:
        first = spans.get(row.line, (row.first,))[0]
        spans[row.line] = first, row.stop
    return spans


def markers(clock, audit, sections):
    """Combine labels that land on the same frame and distinguish repeated taps."""
    labels = {}
    base = audit["start"]
    events = [(frame-base, label) for frame, label in edit.markers(clock)
              if base <= frame < base+audit["pictures"]]
    counts = Counter(name for _, name in events)
    for offset, name in events:
        if counts[name] > 1:
            sid = next(c["id"] for c in clock["scenes"]
                       if c["start"] <= offset+base < c["start"]+c["n"])
            name += " " + sid
        labels.setdefault(offset, []).append(name)
    for number, (a, _) in ranges(sections).items():
        labels.setdefault(a, []).append(f"L{number:02d}")
    return [(i+1, " / ".join(names)) for i, names in sorted(labels.items())]


def reference(sections):
    """Searchable local index, never an image layer or a sound strip."""
    lines = [
        "THE HIDDEN HOURS   /   Voice in the camera",
        "Use L01 through L30 to jump to the beginning of each supplied line.",
        "All frames below start at 1. Each row points to a separate 3D text object.",
        "A continued phrase has one object on each side of the cut.",
        "Edit the object in the camera file and render the revised frames.",
        "",
        "Line    Edit frames   Camera object       Text",
    ]
    for row in sections:
        lines.append(f"L{row.line:02d}.{row.page}   {row.first+1:04d}–{row.stop:04d}     "
                     f"Voice {row.shot} • {row.local:04d}     {row.text}")
    return "\n".join(lines)


def clips(sections, total):
    """Return only line numbers and timing data to the local player."""
    handle = edit.FPS//2
    for n, (a, b) in ranges(sections).items():
        first, stop = max(0, a-handle), min(total, b+handle)
        yield dict(id=f"Line-{n:02d}", label=f"Line {n:02d}", first=first, count=stop-first)
