"""Metres and absolute MapV2 pictures shared by the Windows Cycles studies."""
from dataclasses import dataclass
from pathlib import Path
from typing import Any


FPS = 24
NATIVE = (3840, 1608)
RAIL_RADIUS = .006
RAIL_TOP = (0., 0., 0.)
LENS_TIP = (.105, 0., .050)
GROUND = -1.65
SUPPORT = (.300, 0., GROUND)
TAKEOFF = (-1.52, .12, .085)
LAUNCH = 489
CONTACT = 682
SECOND_CONTACT = CONTACT + 2
CAPTURE = 1068
# Last picture INCLUSIVE. Motion and lens keys use these same frame numbers.
PROOF = (480, 719)
STUDIES = {
    "garden": ("01", 100), "product": ("02", 243),
    "portrait": ("03", 411), "flight": ("04", 574),
    "feet": ("05", CONTACT+1), "feeding": ("06", 834),
    "lens": ("07", 971), "record": ("07", CAPTURE), "capture": ("07", CAPTURE),
    "phone": ("08", 1212), "desk": ("09", 1396),
    "visits": ("10a", 1575), "dusk": ("10f", 1922),
    "departure": ("12", 2490), "titles": ("12", 2761),
}
OUTDOOR = frozenset(STUDIES) - {"phone", "desk"}
WILDLIFE = frozenset({"portrait", "flight", "feet", "feeding", "lens", "record",
                      "capture", "visits", "departure"})


@dataclass
class Study:
    """One camera setup. Builders key the inclusive range, never reset the scene."""

    scene: Any
    library: Path
    kind: str
    frame: int
    first: int
    last: int
    timeline: dict
    detail: str = "hero"
    capture: Path | None = None
    product: Any = None
    garden: Any = None
    bird: Any = None
    plumage: Any = None
    room: Any = None
    hands: Any = None
    camera: Any = None

    def __post_init__(self):
        if self.kind not in STUDIES or self.detail not in ("draft", "hero"):
            raise ValueError("Choose a supported camera and detail level")
        if not 0 <= self.first <= self.frame <= self.last < 2880:
            raise ValueError("Check the study range in absolute pictures")
        if (self.timeline["fps"], self.timeline["frames"], self.timeline["rate"],
                self.timeline["start_sample"]) != (FPS, 2880, 48000, 800):
            raise ValueError("Load the preserved 120 second MapV2 edit")
        for sid, event, expected in (("04", "launch", LAUNCH), ("05", "contact", CONTACT),
                                     ("07", "capture", CAPTURE)):
            if self.event(sid, event) != expected:
                raise ValueError(f"Check the original {event} cue")
        if not self.library.is_dir():
            raise FileNotFoundError("Set the path to the private V11 Library")

    @property
    def frames(self):
        return range(self.first, self.last + 1)

    def event(self, sid, name):
        row = next(item for item in self.timeline["scenes"] if item["id"] == sid)
        return row["start"] + row["events"][name]

    def asset(self, relative):
        root = self.library.resolve()
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise FileNotFoundError(f"Missing library file {relative}")
        return path
